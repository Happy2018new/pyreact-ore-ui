# -*- coding: utf-8 -*-
"""Human-usable 60fps interactive live preview server for `pyreact-ore-ui` on `pyreact-headless-mcui` (Python 2.7).

Pure Python 2.7 stdlib (`BaseHTTPServer` HTTP/1.1 Keep-Alive) + Rust `mcui_headless.dll` zero-copy RGBA/dirty-rect
streaming + Web Audio API playback of real `resource_pack/sounds/pyreact_ore/*.ogg` assets + Chinese IME input +
native DPR 1:1 resolution + real `hbui/background-main` backdrop + `explain_pixel` & `SoundEventRecorder` inspector.

Usage:
  D:\\Program\\Python27\\python.exe tools/headless_live_viewer.py --port 8765 --board settings_acc
"""

import argparse
import BaseHTTPServer
import errno
import io
import json
import os
import shutil
import socket
import SocketServer
import struct
import sys
import tempfile
import threading
import time
import traceback
import urlparse
import zlib

_THIS_DIR = os.path.dirname(os.path.abspath(__file__))
if _THIS_DIR not in sys.path:
    sys.path.insert(0, _THIS_DIR)

from verify_headless_oreui import OreUiHeadlessSession, _parse_res, _to_unicode_path


BOARDS = [
    ("settings_acc", u"设置 · 主菜单 (可访问性 / 15页)"),
    ("settings_video", u"设置 · 视频"),
    ("settings_touch", u"设置 · 轻触"),
    ("settings_ingame", u"设置 · 游戏内 (19页)"),
    ("edit_world_adv", u"编辑世界 · 高级"),
    ("edit_world_gen", u"编辑世界 · 通用"),
    ("edit_world_packs", u"编辑世界 · 资源包"),
    ("t1_5state_matrix", u"T1 · 5态矩阵 (480x255 标定)"),
    ("t1_b1", u"T1-B1 · 核心原子组件"),
    ("t1_b2", u"T1-B2 · 表单/下拉/搜索/滚动"),
    ("t1_b3", u"T1-B3 · 卡片/弹窗/抽屉"),
    ("t1_b4", u"T1-B4 · 玩法/DDUI/编辑器"),
    ("calibration", u"校准板 · 活字与九宫格"),
]

RES_PRESETS = [
    ("auto", u"跟随窗口 1:1 (原生高清)"),
    ("1920x1080@4", u"1920x1080 @4x (480x270 贴边)"),
    ("1920x1020@4", u"1920x1020 @4x (480x255 标定)"),
    ("1500x840@3", u"1500x840 @3x (500x280 紧凑)"),
    ("1260x720@2", u"1260x720 @2x (630x360 紧凑)"),
    ("1280x720@2", u"1280x720 @2x (640x360 宽屏双卡)"),
]

FIXED_BOARD_RES = {
    "t1_5state_matrix": "1920x1020@4",
}


def _safe_json_bytes(obj):
    return json.dumps(obj, encoding="utf-8", ensure_ascii=True)


def _auto_gui_scale(phys_w, phys_h):
    if phys_w >= 1760 or phys_h >= 960:
        return 4.0
    if phys_w >= 1320 or phys_h >= 760:
        return 3.0
    return 2.0


def _load_sound_map(oreui_repo_u):
    """Parse `resource_pack/sounds/sound_definitions.json` -> {sound_id: '/sounds/...' }."""
    sounds_root = os.path.join(oreui_repo_u, u"resource_pack", u"sounds")
    defs_path = os.path.join(sounds_root, u"sound_definitions.json")
    smap = {}
    if os.path.isfile(defs_path):
        try:
            with io.open(defs_path, "r", encoding="utf-8") as f:
                raw = json.load(f)
            sdefs = raw.get("sound_definitions") or {}
            for sid, entry in sdefs.iteritems():
                items = entry.get("sounds") or []
                if not items:
                    continue
                first = items[0]
                rel = first.get("name") if isinstance(first, dict) else first
                if not rel:
                    continue
                rel = str(rel).replace("\\", "/").lstrip("/")
                if rel.startswith("sounds/"):
                    rel = rel[len("sounds/"):]
                if not rel.endswith(".ogg"):
                    rel = rel + ".ogg"
                smap[str(sid)] = "/sounds/" + rel
        except Exception:
            pass
    ore_dir = os.path.join(sounds_root, u"pyreact_ore")
    if os.path.isdir(ore_dir):
        for fname in os.listdir(ore_dir):
            if not fname.endswith(u".ogg"):
                continue
            stem = fname[:-4].encode("utf-8")
            url = "/sounds/pyreact_ore/" + fname.encode("utf-8")
            smap.setdefault(stem, url)
            if "_" in stem:
                dot_alias = stem.replace("_", ".", 1)
                smap.setdefault(dot_alias, url)
    return sounds_root, smap


class HeadlessViewerController(object):
    """Single-threaded controller owning one live `OreUiHeadlessSession`."""

    def __init__(self, initial_board="settings_acc", initial_res="auto",
                 touch_mode=False, animations=True, oracle_bg=False, scale_override="auto"):
        self.board_id = str(initial_board)
        self.res_preset = str(initial_res)
        self.scale_override = str(scale_override)
        self.phys_w = 1920
        self.phys_h = 1080
        self.req_scale = 4.0
        if self.res_preset != "auto":
            parsed = _parse_res(self.res_preset)
            self.phys_w = int(parsed["phys_width"])
            self.phys_h = int(parsed["phys_height"])
            self.req_scale = float(parsed.get("gui_scale") or _auto_gui_scale(self.phys_w, self.phys_h))
        self.touch_mode = bool(touch_mode)
        self.animations = bool(animations)
        self.oracle_bg = bool(oracle_bg)

        self._hl = None
        self._frame_seq = 0
        self._last_render_ms = 0.0
        self._last_dirty = 2
        self._last_rect = (0, 0, self.phys_w, self.phys_h)
        self._last_bytes_len = 0
        self._frame_png_fallback = ""
        self._sound_history = []
        self._last_sound_count = 0
        self._tmp_dir = _to_unicode_path(tempfile.mkdtemp(prefix="oreui_hl_view_"))
        self._frame_path = os.path.join(self._tmp_dir, u"frame.png")

        self._oreui_repo_u = _to_unicode_path(os.path.dirname(_THIS_DIR))
        self.sounds_root_u, self.sound_map = _load_sound_map(self._oreui_repo_u)
        self._fast_rgba_supported = False
        self._tiles_supported = False
        self._lock = threading.Lock()

        self._start_session()

    def close(self):
        if self._hl is not None:
            try:
                self._hl.__exit__(None, None, None)
            except Exception:
                pass
            self._hl = None

    def cleanup(self):
        self.close()
        if getattr(self, "_tmp_dir", None):
            shutil.rmtree(self._tmp_dir, ignore_errors=True)
            self._tmp_dir = None

    def _effective_scale(self):
        if self.scale_override in ("2", "3", "4"):
            return float(self.scale_override)
        if self.res_preset != "auto":
            parsed = _parse_res(self.res_preset)
            if parsed.get("gui_scale"):
                return float(parsed["gui_scale"])
        return _auto_gui_scale(self.phys_w, self.phys_h)

    def _start_session(self):
        self.close()
        sc = self._effective_scale()
        self.req_scale = sc
        res_cfg = {
            "phys_width": int(self.phys_w),
            "phys_height": int(self.phys_h),
            "gui_scale": float(sc),
        }
        hl = OreUiHeadlessSession(
            res=res_cfg,
            touch_mode=self.touch_mode,
            locale="zh_CN",
            animations_enabled=self.animations,
            oracle_bg=self.oracle_bg,
        )
        hl.__enter__()
        self._hl = hl
        self._fast_rgba_supported = (
            hasattr(hl.session, "render_rgba_fast")
            and getattr(hl.session.bridge, "_fn_render_rgba_fast", None) is not None
        )
        self._tiles_supported = (
            hasattr(hl.session, "render_rgba_tiles")
            and getattr(hl.session.bridge, "_fn_render_rgba_tiles", None) is not None
        )
        self._sound_history = []
        self._last_sound_count = 0
        self._set_viewer_board = None
        self._mount_viewer_host()
        hl.clear_sounds()

    def _mount_viewer_host(self):
        hl = self._hl
        pr = hl.pyreact
        from oreui.core._transitions import OreScreenTransition
        from oreui_showcase import boards
        ctrl = self

        @pr.Component
        def _ViewerRoot():
            st, set_st = pr.use_state((ctrl.board_id, "forward"))
            ctrl._set_viewer_board = set_st
            bid, direction = st
            return OreScreenTransition(
                activeKey=bid,
                renderScreen=boards.build_board,
                mode="slide",
                direction=direction,
            )

        hl.push_element(_ViewerRoot(), settle_frames=8)

    def _switch_board_fast(self, board_id, direction="forward"):
        self.board_id = str(board_id)
        if self._hl is None:
            self._start_session()
            return
        try:
            if callable(self._set_viewer_board):
                self._set_viewer_board((self.board_id, direction))
                self._hl.step_frames(1 if self.animations else 6)
                self._hl.clear_sounds()
                self._sound_history = []
                self._last_sound_count = 0
                return
            from oreui_showcase import boards
            el = boards.build_board(self.board_id)
            ok = self._hl.pyreact.navigator.reset(el)
            if not ok:
                self._start_session()
                return
            self._hl.step_frames(8)
            self._hl.clear_sounds()
            self._sound_history = []
            self._last_sound_count = 0
        except Exception:
            self._start_session()

    def _render_frame(self, force_full=False):
        t0 = time.clock()
        bg = [49, 50, 51, 255] if self.oracle_bg else [24, 25, 27, 255]
        if self._tiles_supported:
            res = self._hl.session.render_rgba_tiles(
                draw_placeholders=False,
                bg_rgba=bg,
                force_full=bool(force_full),
            )
            dt_ms = round((time.clock() - t0) * 1000.0, 2)
            self._last_render_ms = dt_ms
            mode = int(res.get("mode", 0))
            w = int(res.get("width", self.phys_w))
            h = int(res.get("height", self.phys_h))
            rx, ry, rw, rh = res.get("rect", (0, 0, w, h))
            payload = res.get("payload") or ""
            dirty = 0 if mode == 0 else (1 if mode == 3 else 2)
            self._last_dirty = dirty
            self._last_rect = (int(rx), int(ry), int(rw), int(rh))
            self._last_bytes_len = len(payload)
            if dirty > 0:
                self._frame_seq += 1
            fmt = "tiles" if mode == 3 else "rgba"
            return fmt, dirty, (int(rx), int(ry), int(rw), int(rh)), payload

        if self._fast_rgba_supported:
            res = self._hl.session.render_rgba_fast(
                draw_placeholders=False,
                bg_rgba=bg,
                force_full=bool(force_full),
            )
            dt_ms = round((time.clock() - t0) * 1000.0, 2)
            self._last_render_ms = dt_ms
            dirty = int(res.get("dirty", 0))
            w = int(res.get("width", self.phys_w))
            h = int(res.get("height", self.phys_h))
            rx, ry, rw, rh = res.get("rect", (0, 0, w, h))
            rgba = res.get("rgba") or ""
            self._last_dirty = dirty
            self._last_rect = (int(rx), int(ry), int(rw), int(rh))
            self._last_bytes_len = len(rgba)
            if dirty > 0:
                self._frame_seq += 1
            return "rgba", dirty, (int(rx), int(ry), int(rw), int(rh)), rgba

        self._hl.render_png(self._frame_path)
        with open(self._frame_path, "rb") as f:
            self._frame_png_fallback = f.read()
        self._last_render_ms = round((time.clock() - t0) * 1000.0, 2)
        self._last_dirty = 2
        self._last_rect = (0, 0, self.phys_w, self.phys_h)
        self._last_bytes_len = len(self._frame_png_fallback)
        self._frame_seq += 1
        return "png", 2, self._last_rect, ""

    def _collect_new_sounds(self):
        raw = self._hl.sounds(clear=True) or []
        new_items = []
        for s in raw:
            if not isinstance(s, dict):
                continue
            name = str(s.get("sound_name") or s.get("name") or "")
            item = {
                "seq": self._last_sound_count + 1,
                "name": name,
                "url": self.sound_map.get(name, ""),
                "volume": round(float(s.get("volume", 1.0)), 3),
                "pitch": round(float(s.get("pitch", 1.0)), 3),
                "frame": int(s.get("frame", 0)),
                "source": s.get("source") or "",
            }
            self._last_sound_count += 1
            new_items.append(item)
            self._sound_history.append(item)
        if len(self._sound_history) > 120:
            self._sound_history = self._sound_history[-120:]
        return new_items

    def _is_animating(self):
        if not self.animations or self._hl is None:
            return False
        ctx = getattr(self._hl.session, "context", None)
        top = ctx.get_top_screen() if ctx is not None else None
        return bool(top is not None and getattr(top, "_animation_frames", None))

    def _meta_payload(self, fmt="rgba", dirty=0, rect=None, new_sounds=None, extra=None):
        sc = float(self._hl.gui_scale if self._hl else self.req_scale)
        lw = float(self.phys_w) / sc if sc > 0 else float(self.phys_w)
        payload = {
            "ok": True,
            "format": fmt,
            "fast_rgba": bool(self._fast_rgba_supported),
            "seq": self._frame_seq,
            "dirty": int(dirty),
            "rect": list(rect if rect is not None else self._last_rect),
            "bytes": self._last_bytes_len,
            "board": self.board_id,
            "res": self.res_preset,
            "scale_override": self.scale_override,
            "width": int(self.phys_w),
            "height": int(self.phys_h),
            "gui_scale": sc,
            "layout_mode": "wide" if lw >= 640.0 else "compact",
            "touch_mode": bool(self.touch_mode),
            "animations": bool(self.animations),
            "animating": self._is_animating(),
            "oracle_bg": bool(self.oracle_bg),
            "render_ms": self._last_render_ms,
            "sounds": self._sound_history[-40:],
            "new_sounds": new_sounds if new_sounds is not None else [],
            "boards": [{"id": bid, "label": label} for bid, label in BOARDS],
            "res_presets": [{"id": rid, "label": label} for rid, label in RES_PRESETS],
        }
        if extra:
            payload.update(extra)
        return payload

    def get_frame_png_fallback(self):
        return self._frame_png_fallback

    def handle_event_binary(self, req):
        """Process one UI event and return `(meta_dict, raw_rgba_bytes)` in a single RTT."""
        action = str(req.get("action") or "")
        hl = self._hl
        extra = {}
        force_full = bool(req.get("force_full", False))

        if action == "state":
            fmt, dirty, rect, rgba = self._render_frame(force_full=True)
            return self._meta_payload(fmt=fmt, dirty=dirty, rect=rect), rgba

        if action == "switch":
            new_board = str(req.get("board") or self.board_id)
            board_changed = (new_board != self.board_id)
            new_res = str(req.get("res") or self.res_preset)
            new_scale_ovr = str(req.get("scale_override", self.scale_override))
            new_touch = bool(req.get("touch_mode", self.touch_mode))
            new_anim = bool(req.get("animations", self.animations))
            new_oracle = bool(req.get("oracle_bg", self.oracle_bg))

            if board_changed and "res" not in req and new_board in FIXED_BOARD_RES:
                new_res = FIXED_BOARD_RES[new_board]
                new_scale_ovr = "auto"

            new_w = self.phys_w
            new_h = self.phys_h
            if new_res == "auto":
                if req.get("phys_w") and req.get("phys_h"):
                    new_w = max(640, min(2560, int(req["phys_w"])))
                    new_h = max(360, min(1440, int(req["phys_h"])))
            else:
                parsed = _parse_res(new_res)
                new_w = int(parsed["phys_width"])
                new_h = int(parsed["phys_height"])

            need_restart = (
                new_w != self.phys_w
                or new_h != self.phys_h
                or new_res != self.res_preset
                or new_scale_ovr != self.scale_override
                or new_touch != self.touch_mode
                or new_anim != self.animations
                or new_oracle != self.oracle_bg
            )
            self.board_id = new_board
            self.res_preset = new_res
            self.scale_override = new_scale_ovr
            self.phys_w = new_w
            self.phys_h = new_h
            self.touch_mode = new_touch
            self.animations = new_anim
            self.oracle_bg = new_oracle

            if need_restart:
                self._start_session()
            else:
                self._switch_board_fast(new_board, direction=str(req.get("direction") or "forward"))
            fmt, dirty, rect, rgba = self._render_frame(force_full=True)
            return self._meta_payload(fmt=fmt, dirty=dirty, rect=rect), rgba

        if action == "resize":
            if self.res_preset == "auto" and req.get("phys_w") and req.get("phys_h"):
                nw = max(640, min(2560, int(req["phys_w"])))
                nh = max(360, min(1440, int(req["phys_h"])))
                if abs(nw - self.phys_w) >= 4 or abs(nh - self.phys_h) >= 4:
                    self.phys_w = nw
                    self.phys_h = nh
                    self._start_session()
                    fmt, dirty, rect, rgba = self._render_frame(force_full=True)
                    return self._meta_payload(fmt=fmt, dirty=dirty, rect=rect), rgba
            return self._meta_payload(fmt="rgba" if self._fast_rgba_supported else "png", dirty=0), ""

        if action == "reset":
            self._start_session()
            fmt, dirty, rect, rgba = self._render_frame(force_full=True)
            return self._meta_payload(fmt=fmt, dirty=dirty, rect=rect), rgba

        if action == "clear_sounds":
            self._sound_history = []
            hl.clear_sounds()
            return self._meta_payload(fmt="rgba" if self._fast_rgba_supported else "png", dirty=0), ""

        if action == "move":
            px = float(req.get("x", 0.0))
            py = float(req.get("y", 0.0))
            evs = hl.session.move_mouse(px, py)
            if evs or self._is_animating():
                hl.step_frames(1)
            new_snd = self._collect_new_sounds()
            fmt, dirty, rect, rgba = self._render_frame(force_full=force_full)
            return self._meta_payload(fmt=fmt, dirty=dirty, rect=rect, new_sounds=new_snd), rgba

        if action == "down":
            px = float(req.get("x", 0.0))
            py = float(req.get("y", 0.0))
            btn = int(req.get("button", 0))
            hl.session.move_mouse(px, py)
            hl.session.mouse_down(px, py, button=btn)
            hl.step_frames(1)
            new_snd = self._collect_new_sounds()
            fmt, dirty, rect, rgba = self._render_frame(force_full=force_full)
            return self._meta_payload(fmt=fmt, dirty=dirty, rect=rect, new_sounds=new_snd), rgba

        if action == "up":
            px = float(req.get("x", 0.0))
            py = float(req.get("y", 0.0))
            btn = int(req.get("button", 0))
            hl.session.move_mouse(px, py)
            hl.session.mouse_up(px, py, button=btn)
            hl.step_frames(2)
            new_snd = self._collect_new_sounds()
            fmt, dirty, rect, rgba = self._render_frame(force_full=force_full)
            return self._meta_payload(fmt=fmt, dirty=dirty, rect=rect, new_sounds=new_snd), rgba

        if action == "wheel":
            px = float(req.get("x", 0.0))
            py = float(req.get("y", 0.0))
            dy = float(req.get("delta_y", 0.0))
            hl.session.move_mouse(px, py)
            hl.session.wheel(px, py, dy)
            hl.step_frames(1)
            new_snd = self._collect_new_sounds()
            fmt, dirty, rect, rgba = self._render_frame(force_full=force_full)
            return self._meta_payload(fmt=fmt, dirty=dirty, rect=rect, new_sounds=new_snd), rgba

        if action == "key":
            code = int(req.get("key_code", 0))
            is_down = bool(req.get("is_down", True))
            txt = req.get("text")
            if isinstance(txt, unicode):
                txt = txt.encode("utf-8")
            hl.session.key_press(code, is_down, text=txt)
            hl.step_frames(2)
            new_snd = self._collect_new_sounds()
            fmt, dirty, rect, rgba = self._render_frame(force_full=force_full)
            return self._meta_payload(fmt=fmt, dirty=dirty, rect=rect, new_sounds=new_snd), rgba

        if action == "tick":
            frames = max(1, min(10, int(req.get("frames", 1))))
            dt = float(req.get("dt", 1.0 / 60.0))
            hl.step_frames(frames, dt=dt)
            new_snd = self._collect_new_sounds()
            fmt, dirty, rect, rgba = self._render_frame(force_full=force_full)
            return self._meta_payload(fmt=fmt, dirty=dirty, rect=rect, new_sounds=new_snd), rgba

        if action == "explain":
            px = int(round(float(req.get("x", 0.0))))
            py = int(round(float(req.get("y", 0.0))))
            hits = hl.session.explain_pixel(px, py) or []
            sc = float(hl.gui_scale or 2.0)
            extra["explain"] = {
                "phys": [px, py],
                "logical": [round(px / sc, 2), round(py / sc, 2)],
                "hits": hits,
            }
            return self._meta_payload(fmt="rgba" if self._fast_rgba_supported else "png", dirty=0, extra=extra), ""

        return {"ok": False, "error": "Unknown action: %s" % action}, ""


INDEX_HTML = r"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8" />
<title>Ore UI 无头实时预览 · 60fps RGBA + Web Audio</title>
<style>
  :root {
    --bg: #141517;
    --panel: #222428;
    --panel2: #2d3036;
    --border: #3d4048;
    --text: #eceef1;
    --muted: #9aa0a8;
    --accent: #3c8527;
    --danger: #c63939;
  }
  * { box-sizing: border-box; }
  html, body {
    margin: 0; padding: 0; width: 100%; height: 100%;
    background: var(--bg); color: var(--text);
    font-family: "Segoe UI", "Microsoft YaHei", system-ui, sans-serif;
    font-size: 12.5px; overflow: hidden; user-select: none;
  }
  body { display: flex; flex-direction: column; }
  .topbar {
    display: flex; align-items: center; gap: 5px; flex-wrap: wrap;
    padding: 5px 8px; background: var(--panel); border-bottom: 1px solid var(--border);
    flex-shrink: 0; z-index: 10;
  }
  .badge {
    background: #1f4d18; border: 1px solid #3c8527; color: #b8f5a6;
    padding: 2px 6px; font-weight: 600; font-size: 11.5px; letter-spacing: 0.2px;
  }
  .sep { width: 1px; height: 18px; background: var(--border); margin: 0 2px; }
  .btn, select {
    background: var(--panel2); color: var(--text);
    border: 1px solid var(--border); height: 26px; padding: 0 7px;
    font-size: 12px; cursor: pointer; outline: none;
  }
  .btn:hover, select:hover { background: #3b3e46; border-color: #5b6069; }
  .btn.active { background: var(--accent); border-color: #62be47; color: #fff; }
  .btn.icon { width: 26px; padding: 0; font-weight: 700; text-align: center; }
  select { max-width: 225px; }
  .vol-wrap { display: flex; align-items: center; gap: 4px; }
  #volRange { width: 58px; accent-color: #49a130; cursor: pointer; }
  .spacer { flex: 1; }
  .stat { color: var(--muted); font-size: 11.5px; font-family: Consolas, monospace; white-space: nowrap; }
  .main {
    flex: 1; min-height: 0; display: flex; overflow: hidden; position: relative;
  }
  .stage-wrap {
    flex: 1; min-width: 0; min-height: 0;
    display: flex; align-items: center; justify-content: center;
    background: #111214;
    overflow: auto; padding: 4px; position: relative;
  }
  .canvas-frame {
    position: relative; line-height: 0;
    box-shadow: 0 6px 24px rgba(0,0,0,0.6);
    border: 1px solid #3c4048;
    background: #18191b;
  }
  #screen { display: block; outline: none; cursor: default; }
  #screen.pixelated { image-rendering: pixelated; }
  #screen.inspect-cursor { cursor: crosshair; }
  .ime-proxy {
    position: fixed; left: -9999px; top: 0; width: 1px; height: 1px; opacity: 0;
  }
  .sidebar {
    width: 300px; flex-shrink: 0; background: var(--panel);
    border-left: 1px solid var(--border);
    display: flex; flex-direction: column; overflow: hidden;
  }
  .sidebar.hidden { display: none; }
  .side-section { display: flex; flex-direction: column; border-bottom: 1px solid var(--border); min-height: 0; }
  .side-section.grow { flex: 1; }
  .side-header {
    display: flex; align-items: center; justify-content: space-between;
    padding: 5px 9px; background: #1a1c1f; font-weight: 600; font-size: 12px;
    border-bottom: 1px solid #2b2d33;
  }
  .side-body {
    padding: 7px 9px; overflow-y: auto; flex: 1;
    font-family: Consolas, "Microsoft YaHei", monospace; font-size: 11.5px;
    line-height: 1.45; user-select: text;
  }
  .kv { display: flex; justify-content: space-between; margin-bottom: 2px; gap: 6px; }
  .kv .k { color: var(--muted); }
  .sound-row {
    padding: 3px 5px; border-bottom: 1px solid #2b2d31;
    display: flex; justify-content: space-between; gap: 6px;
  }
  .sound-row.burst { background: rgba(198, 57, 57, 0.28); }
  .sound-name { color: #8fe87e; word-break: break-all; }
  .sound-meta { color: var(--muted); white-space: nowrap; }
  .hit-row {
    padding: 4px 5px; margin-bottom: 4px; background: #1a1c1f;
    border-left: 2px solid #4c9be8; word-break: break-all;
  }
  .hit-kind { color: #f0c66c; font-weight: 600; }
  .hit-path { color: #8ec8ff; }
  .hit-tex { color: #b5bcc6; }
  .hint { color: var(--muted); font-size: 11px; padding: 3px 0; }
  .toast-err {
    position: fixed; bottom: 12px; left: 50%; transform: translateX(-50%);
    background: var(--danger); color: #fff; padding: 6px 12px;
    font-size: 12px; display: none; z-index: 99;
  }
</style>
</head>
<body>
  <div class="topbar">
    <span class="badge">ORE UI 无头实时内核</span>
    <button class="btn icon" id="btnPrev" title="上一个面板">&lt;</button>
    <select id="selBoard" title="切换预览面板"></select>
    <button class="btn icon" id="btnNext" title="下一个面板">&gt;</button>
    <div class="sep"></div>
    <select id="selRes" title="物理分辨率"></select>
    <select id="selScale" title="GUI 缩放倍率">
      <option value="auto">缩放: 自动</option>
      <option value="4">缩放: 4x</option>
      <option value="3">缩放: 3x</option>
      <option value="2">缩放: 2x</option>
    </select>
    <button class="btn" id="btnInputMode" title="切换 PC 鼠标 / 触屏">鼠标 (PC)</button>
    <button class="btn" id="btnBg" title="切换真实世界背景 / Oracle纯灰">背景: 实景</button>
    <button class="btn active" id="btnAnim" title="切换 Ore UI 过渡动画">动画: 开</button>
    <div class="sep"></div>
    <div class="vol-wrap">
      <button class="btn active" id="btnMute" title="开启/静音浏览器真实音效">音效: 开</button>
      <input id="volRange" type="range" min="0" max="100" value="85" title="音效音量" />
    </div>
    <button class="btn active" id="btnFit" title="适配窗口 / 1:1 原像素">1:1 原像素</button>
    <button class="btn" id="btnInspect" title="开启像素归属检视 (或按住 Alt+点击)">检视像素</button>
    <button class="btn" id="btnReset" title="重置当前会话">重置</button>
    <div class="spacer"></div>
    <span class="stat" id="statInfo">连接无头内核...</span>
    <button class="btn" id="btnToggleSide" title="展开/收起右侧检视器">检视器</button>
  </div>

  <div class="main">
    <div class="stage-wrap" id="stageWrap">
      <div class="canvas-frame" id="canvasFrame">
        <canvas id="screen" width="1280" height="720" tabindex="0"></canvas>
      </div>
      <input id="imeProxy" class="ime-proxy" type="text" autocomplete="off" />
    </div>

    <div class="sidebar hidden" id="sidebar">
      <div class="side-section">
        <div class="side-header">
          <span>引擎性能 (零游戏进程)</span>
          <span id="coordInfo" style="color:#9aa0a8;font-weight:400;">-</span>
        </div>
        <div class="side-body" style="flex:0 0 auto;">
          <div class="kv"><span class="k">帧流协议</span><span id="metaProto">-</span></div>
          <div class="kv"><span class="k">画布 / 缩放</span><span id="metaRes">-</span></div>
          <div class="kv"><span class="k">布局模式</span><span id="metaLayout">-</span></div>
          <div class="kv"><span class="k">单帧 / 脏区</span><span id="metaMs">-</span></div>
          <div class="hint">直接点击/悬停/拖拽/滚轮/中文输入；Esc 关闭弹窗/抽屉；Alt+点击查像素归属。</div>
        </div>
      </div>

      <div class="side-section" style="max-height: 42%;">
        <div class="side-header">
          <span>像素归属 (explain_pixel)</span>
          <span id="explainCoord" style="color:#9aa0a8;font-weight:400;">Alt+点击画布</span>
        </div>
        <div class="side-body" id="explainBox">
          <div class="hint">按住 Alt 点击任意像素（或点顶部“检视像素”），查看控件路径、贴图与层级。</div>
        </div>
      </div>

      <div class="side-section grow">
        <div class="side-header">
          <span>实时音效 (SoundEventRecorder)</span>
          <button class="btn" id="btnClearSound" style="height:20px;padding:0 6px;font-size:11px;">清空</button>
        </div>
        <div class="side-body" id="soundBox">
          <div class="hint">暂无音效触发</div>
        </div>
      </div>
    </div>
  </div>
  <div class="toast-err" id="toastErr"></div>

<script>
(function() {
  var canvas = document.getElementById("screen");
  var ctx = canvas.getContext("2d", { alpha: false });
  var stageWrap = document.getElementById("stageWrap");
  var imeProxy = document.getElementById("imeProxy");
  var selBoard = document.getElementById("selBoard");
  var selRes = document.getElementById("selRes");
  var selScale = document.getElementById("selScale");
  var btnPrev = document.getElementById("btnPrev");
  var btnNext = document.getElementById("btnNext");
  var btnInputMode = document.getElementById("btnInputMode");
  var btnBg = document.getElementById("btnBg");
  var btnAnim = document.getElementById("btnAnim");
  var btnMute = document.getElementById("btnMute");
  var volRange = document.getElementById("volRange");
  var btnFit = document.getElementById("btnFit");
  var btnInspect = document.getElementById("btnInspect");
  var btnReset = document.getElementById("btnReset");
  var btnToggleSide = document.getElementById("btnToggleSide");
  var btnClearSound = document.getElementById("btnClearSound");
  var sidebar = document.getElementById("sidebar");
  var statInfo = document.getElementById("statInfo");
  var coordInfo = document.getElementById("coordInfo");
  var metaProto = document.getElementById("metaProto");
  var metaRes = document.getElementById("metaRes");
  var metaLayout = document.getElementById("metaLayout");
  var metaMs = document.getElementById("metaMs");
  var explainCoord = document.getElementById("explainCoord");
  var explainBox = document.getElementById("explainBox");
  var soundBox = document.getElementById("soundBox");
  var toastErr = document.getElementById("toastErr");

  if (window.innerWidth >= 1360) {
    sidebar.classList.remove("hidden");
    btnToggleSide.classList.add("active");
  }

  // ---- Web Audio real Ore UI sound player ----
  var audioCtx = null;
  var audioCache = {};
  var audioMuted = false;
  var masterVolume = 0.85;

  function ensureAudio() {
    if (!audioCtx) {
      var AC = window.AudioContext || window.webkitAudioContext;
      if (AC) audioCtx = new AC();
    }
    if (audioCtx && audioCtx.state === "suspended") {
      audioCtx.resume().catch(function() {});
    }
  }

  function playOneSound(url, vol, pitch) {
    if (audioMuted || !url) return;
    ensureAudio();
    if (!audioCtx) return;
    var playBuf = function(buf) {
      if (!buf || audioMuted) return;
      try {
        var src = audioCtx.createBufferSource();
        src.buffer = buf;
        src.playbackRate.value = Math.max(0.25, Math.min(4.0, pitch || 1.0));
        var gain = audioCtx.createGain();
        gain.gain.value = Math.max(0.0, Math.min(1.5, (vol || 0.25) * masterVolume));
        src.connect(gain);
        gain.connect(audioCtx.destination);
        src.start(0);
      } catch (e) {}
    };
    if (audioCache[url] && audioCache[url] !== "loading") {
      playBuf(audioCache[url]);
      return;
    }
    if (audioCache[url] === "loading") return;
    audioCache[url] = "loading";
    fetch(url).then(function(r) { return r.arrayBuffer(); })
      .then(function(ab) { return audioCtx.decodeAudioData(ab); })
      .then(function(buf) { audioCache[url] = buf; playBuf(buf); })
      .catch(function() { delete audioCache[url]; });
  }

  var state = {
    board: "settings_acc",
    res: "auto",
    scale_override: "auto",
    width: 1920,
    height: 1080,
    gui_scale: 4.0,
    layout_mode: "compact",
    touch_mode: false,
    animations: true,
    oracle_bg: false,
    fast_rgba: true,
    boards: [],
    res_presets: [],
    seq: 0
  };
  var fitMode = true;
  var inspectMode = false;
  var inFlight = false;
  var actionQueue = [];
  var pendingMove = null;
  var pendingWheel = null;
  var supportsDeflate = (typeof DecompressionStream !== "undefined");
  var lastDrawnPngSeq = -1;
  var textDecoder = new TextDecoder("utf-8");
  var isComposing = false;
  var isPointerDown = false;
  var animRafId = 0;
  var lastTickAt = 0;
  var resizeTimer = null;

  function showErr(msg) {
    toastErr.textContent = msg;
    toastErr.style.display = "block";
    clearTimeout(showErr._t);
    showErr._t = setTimeout(function() { toastErr.style.display = "none"; }, 3000);
  }

  function calcAutoPhysDims() {
    var dpr = window.devicePixelRatio || 1;
    var availW = Math.max(480, stageWrap.clientWidth - 12);
    var availH = Math.max(300, stageWrap.clientHeight - 12);
    var pw = Math.max(640, Math.min(2560, Math.round(availW * dpr)));
    var ph = Math.max(360, Math.min(1440, Math.round(availH * dpr)));
    pw = pw - (pw % 4);
    ph = ph - (ph % 4);
    return { phys_w: pw, phys_h: ph };
  }

  function updateCanvasDisplaySize() {
    var w = state.width || 1280;
    var h = state.height || 720;
    if (canvas.width !== w || canvas.height !== h) {
      canvas.width = w;
      canvas.height = h;
    }
    var dpr = window.devicePixelRatio || 1;
    var cssNativeW = w / dpr;
    var cssNativeH = h / dpr;
    if (fitMode) {
      var availW = Math.max(200, stageWrap.clientWidth - 12);
      var availH = Math.max(150, stageWrap.clientHeight - 12);
      var scale = Math.min(availW / w, availH / h);
      var dispW = Math.max(1, Math.round(w * scale));
      var dispH = Math.max(1, Math.round(h * scale));
      canvas.style.width = dispW + "px";
      canvas.style.height = dispH + "px";
      var physRatio = (dispW * dpr) / w;
      var nearInt = Math.abs(physRatio - Math.round(physRatio)) < 0.03 && physRatio >= 0.97;
      canvas.classList.toggle("pixelated", nearInt);
      var pct = Math.round(physRatio * 100);
      btnFit.textContent = (pct === 100) ? "1:1 原像素" : ("自适应 (" + pct + "%)");
    } else {
      canvas.style.width = Math.round(cssNativeW) + "px";
      canvas.style.height = Math.round(cssNativeH) + "px";
      canvas.classList.add("pixelated");
      btnFit.textContent = "1:1 原像素";
    }
  }

  function clientToPhys(e) {
    var rect = canvas.getBoundingClientRect();
    var rx = (e.clientX - rect.left) / (rect.width || 1);
    var ry = (e.clientY - rect.top) / (rect.height || 1);
    return {
      x: Math.max(0, Math.min(state.width - 1, rx * state.width)),
      y: Math.max(0, Math.min(state.height - 1, ry * state.height))
    };
  }

  function escHtml(s) {
    return String(s == null ? "" : s)
      .replace(/&/g, "&amp;").replace(/</g, "&lt;")
      .replace(/>/g, "&gt;").replace(/"/g, "&quot;");
  }

  function drawRgbaRect(buf, byteOffset, rx, ry, rw, rh) {
    var need = rw * rh * 4;
    if (rw > 0 && rh > 0 && buf.byteLength >= byteOffset + need) {
      var view = new Uint8ClampedArray(buf, byteOffset, need);
      var imgData = new ImageData(view, rw, rh);
      ctx.putImageData(imgData, rx, ry);
    }
  }

  function applyBinaryFrame(data, buf, jsonEnd) {
    if (data.format === "png") {
      if (data.seq !== lastDrawnPngSeq) {
        var img = new Image();
        var s = data.seq;
        img.onload = function() {
          if (s < lastDrawnPngSeq) return;
          lastDrawnPngSeq = s;
          ctx.drawImage(img, 0, 0, canvas.width, canvas.height);
        };
        img.src = "/frame.png?v=" + s;
      }
      return;
    }
    if (data.dirty === 0) return;
    if (data.format === "tiles") {
      if (buf.byteLength < jsonEnd + 4) return;
      var tdv = new DataView(buf, jsonEnd);
      var tileCount = tdv.getUint32(0, false);
      var off = jsonEnd + 4;
      for (var ti = 0; ti < tileCount; ti++) {
        if (off + 8 > buf.byteLength) break;
        var hdv = new DataView(buf, off, 8);
        var tx = hdv.getUint16(0, false);
        var ty = hdv.getUint16(2, false);
        var tw = hdv.getUint16(4, false);
        var th = hdv.getUint16(6, false);
        off += 8;
        drawRgbaRect(buf, off, tx, ty, tw, th);
        off += tw * th * 4;
      }
      return;
    }
    var rect = data.rect || [0, 0, data.width, data.height];
    var rx = rect[0], ry = rect[1], rw = rect[2], rh = rect[3];
    if (data.compressed === "deflate" && supportsDeflate) {
      var compressedSlice = new Uint8Array(buf, jsonEnd);
      var ds = new DecompressionStream("deflate");
      new Response(new Blob([compressedSlice]).stream().pipeThrough(ds)).arrayBuffer().then(function(rawBuf) {
        drawRgbaRect(rawBuf, 0, rx, ry, rw, rh);
      });
      return;
    }
    drawRgbaRect(buf, jsonEnd, rx, ry, rw, rh);
  }

  function syncToolbar(data) {
    var boardsChanged = state.boards.length !== (data.boards || []).length;
    var resChanged = state.res_presets.length !== (data.res_presets || []).length;
    var sizeChanged = (state.width !== data.width) || (state.height !== data.height);

    state.board = data.board;
    state.res = data.res;
    state.scale_override = data.scale_override || "auto";
    state.width = data.width;
    state.height = data.height;
    state.gui_scale = data.gui_scale;
    state.layout_mode = data.layout_mode || "compact";
    state.touch_mode = !!data.touch_mode;
    state.animations = !!data.animations;
    state.oracle_bg = !!data.oracle_bg;
    state.fast_rgba = !!data.fast_rgba;
    state.seq = data.seq;
    if (data.boards) state.boards = data.boards;
    if (data.res_presets) state.res_presets = data.res_presets;

    if (boardsChanged) {
      selBoard.innerHTML = "";
      state.boards.forEach(function(b) {
        var opt = document.createElement("option");
        opt.value = b.id;
        opt.textContent = b.label;
        selBoard.appendChild(opt);
      });
    }
    selBoard.value = state.board;

    if (resChanged) {
      selRes.innerHTML = "";
      state.res_presets.forEach(function(r) {
        var opt = document.createElement("option");
        opt.value = r.id;
        opt.textContent = r.label;
        selRes.appendChild(opt);
      });
    }
    selRes.value = state.res;
    selScale.value = state.scale_override;

    btnInputMode.textContent = state.touch_mode ? "触屏 (Touch)" : "鼠标 (PC)";
    btnInputMode.classList.toggle("active", state.touch_mode);
    btnBg.textContent = state.oracle_bg ? "背景: Oracle纯灰" : "背景: 实景";
    btnBg.classList.toggle("active", !state.oracle_bg);
    btnAnim.textContent = state.animations ? "动画: 开" : "动画: 关";
    btnAnim.classList.toggle("active", state.animations);

    var lw = Math.round(state.width / (state.gui_scale || 2));
    var lh = Math.round(state.height / (state.gui_scale || 2));
    var dirtyLabel = data.dirty === 0 ? "跳过(0B)" :
      (data.dirty === 1 ? ("局部 " + data.rect[2] + "x" + data.rect[3] + " (" + Math.round((data.bytes || 0) / 1024) + "KB)") :
        ("全帧 (" + Math.round((data.bytes || 0) / 1024) + "KB)"));

    metaProto.textContent = state.fast_rgba ? "HTTP/1.1 内存RGBA+脏矩形" : "PNG 回退";
    metaRes.textContent = state.width + "x" + state.height + " @" + state.gui_scale + "x (" + lw + "x" + lh + ")";
    metaLayout.textContent = state.layout_mode === "wide" ? "宽屏浮动双卡 (>=640)" : "紧凑贴边 (<640)";
    metaMs.textContent = data.render_ms + "ms | " + dirtyLabel;
    statInfo.textContent = state.width + "x" + state.height + " @" + state.gui_scale + "x | " + data.render_ms + "ms | " + dirtyLabel;

    if (sizeChanged || canvas.width !== state.width || canvas.height !== state.height) {
      updateCanvasDisplaySize();
    }
    if (data.new_sounds && data.new_sounds.length) {
      data.new_sounds.forEach(function(s) {
        playOneSound(s.url, s.volume, s.pitch);
      });
    }
    if (data.sounds) {
      renderSounds(data.sounds, (data.new_sounds || []).length);
    }
    if (typeof data.animating === "boolean") state.animating = data.animating;
    if (data.explain) {
      renderExplain(data.explain);
    }
    ensureAnimLoop();
  }

  function renderSounds(list, newCount) {
    if (!list || list.length === 0) {
      soundBox.innerHTML = '<div class="hint">暂无音效触发</div>';
      return;
    }
    var html = [];
    for (var i = list.length - 1; i >= 0; i--) {
      var s = list[i];
      var isBurst = newCount > 1 && i >= list.length - newCount;
      html.push(
        '<div class="sound-row' + (isBurst ? ' burst' : '') + '">' +
          '<span class="sound-name">#' + s.seq + ' ' + escHtml(s.name) + '</span>' +
          '<span class="sound-meta">v=' + s.volume + ' p=' + s.pitch + '</span>' +
        '</div>'
      );
    }
    soundBox.innerHTML = html.join("");
  }

  function renderExplain(ex) {
    explainCoord.textContent = "phys(" + ex.phys[0] + "," + ex.phys[1] + ") log(" + ex.logical[0] + "," + ex.logical[1] + ")";
    var hits = ex.hits || [];
    if (!hits.length) {
      explainBox.innerHTML = '<div class="hint">该像素无命中的绘制命令 (背景色)</div>';
      return;
    }
    var html = [];
    for (var i = hits.length - 1; i >= 0; i--) {
      var h = hits[i];
      var tex = h.texture_or_text || h.texture_path || h.renderer || "";
      html.push(
        '<div class="hit-row">' +
          '<div><span class="hit-kind">[' + escHtml(h.kind || "cmd") + ']</span> layer=' + escHtml(h.layer) + ' a=' + escHtml(h.alpha) + '</div>' +
          '<div class="hit-path">' + escHtml(h.control_path || h.path || "") + '</div>' +
          (tex ? '<div class="hit-tex">' + escHtml(tex) + '</div>' : '') +
        '</div>'
      );
    }
    explainBox.innerHTML = html.join("");
  }

  function pumpQueue() {
    if (inFlight) return;
    var next = null;
    if (actionQueue.length > 0) {
      next = actionQueue.shift();
    } else if (pendingWheel !== null) {
      next = pendingWheel;
      pendingWheel = null;
    } else if (pendingMove !== null) {
      next = pendingMove;
      pendingMove = null;
    }
    if (!next) return;

    inFlight = true;
    var ctrl = (typeof AbortController !== "undefined") ? new AbortController() : null;
    var abortTimer = ctrl ? setTimeout(function() { try { ctrl.abort(); } catch (e) {} }, 8000) : 0;
    fetch("/api/ev", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(next),
      signal: ctrl ? ctrl.signal : undefined
    }).then(function(resp) {
      if (abortTimer) clearTimeout(abortTimer);
      return resp.arrayBuffer();
    }).then(function(buf) {
      inFlight = false;
      if (buf.byteLength < 4) {
        showErr("空响应");
        pumpQueue();
        return;
      }
      var dv = new DataView(buf);
      var jsonLen = dv.getUint32(0, false);
      var jsonEnd = 4 + jsonLen;
      var jsonStr = textDecoder.decode(new Uint8Array(buf, 4, jsonLen));
      var data = JSON.parse(jsonStr);
      if (!data.ok) {
        showErr(data.error || "操作失败");
      } else {
        syncToolbar(data);
        applyBinaryFrame(data, buf, jsonEnd);
      }
      pumpQueue();
    }).catch(function(err) {
      if (abortTimer) clearTimeout(abortTimer);
      inFlight = false;
      isPointerDown = false;
      showErr("请求中断，已自动恢复: " + err);
      setTimeout(pumpQueue, 50);
    });
  }

  var moveRafId = 0;
  function enqueue(payload) {
    actionQueue.push(payload);
    pumpQueue();
  }

  function enqueueMove(x, y) {
    pendingMove = { action: "move", x: x, y: y };
    if (!moveRafId) {
      moveRafId = requestAnimationFrame(function() {
        moveRafId = 0;
        pumpQueue();
      });
    }
  }

  function enqueueWheel(x, y, dy) {
    if (pendingWheel !== null) {
      pendingWheel.x = x;
      pendingWheel.y = y;
      pendingWheel.delta_y = Math.max(-12.0, Math.min(12.0, pendingWheel.delta_y + dy));
    } else {
      pendingWheel = { action: "wheel", x: x, y: y, delta_y: dy };
    }
    pumpQueue();
  }

  function animStep(ts) {
    animRafId = 0;
    if (!state.animations || !state.animating) return;
    if (!inFlight && actionQueue.length === 0 && pendingWheel === null && pendingMove === null) {
      var elapsed = ts - lastTickAt;
      if (elapsed >= 13) {
        var dtSec = Math.min(0.05, Math.max(0.016, elapsed / 1000.0));
        lastTickAt = ts;
        enqueue({ action: "tick", frames: 1, dt: dtSec });
      }
    }
    animRafId = requestAnimationFrame(animStep);
  }

  function ensureAnimLoop() {
    if (state.animations && state.animating && !animRafId) {
      if (lastTickAt <= 0 || (performance.now() - lastTickAt) > 120) {
        lastTickAt = performance.now() - 16;
      }
      animRafId = requestAnimationFrame(animStep);
    } else if ((!state.animations || !state.animating) && animRafId) {
      cancelAnimationFrame(animRafId);
      animRafId = 0;
    }
  }

  // ---- Canvas mouse & wheel events ----
  canvas.addEventListener("mousemove", function(e) {
    var pt = clientToPhys(e);
    var sc = state.gui_scale || 2.0;
    coordInfo.textContent = "phys(" + Math.round(pt.x) + "," + Math.round(pt.y) + ") log(" +
      (pt.x / sc).toFixed(1) + "," + (pt.y / sc).toFixed(1) + ")";
    enqueueMove(pt.x, pt.y);
  });

  canvas.addEventListener("mousedown", function(e) {
    e.preventDefault();
    ensureAudio();
    imeProxy.focus();
    var pt = clientToPhys(e);
    if (inspectMode || e.altKey) {
      enqueue({ action: "explain", x: pt.x, y: pt.y });
      return;
    }
    isPointerDown = true;
    pendingMove = null;
    enqueue({ action: "down", x: pt.x, y: pt.y, button: e.button || 0 });
  });

  window.addEventListener("mouseup", function(e) {
    if (!isPointerDown) return;
    isPointerDown = false;
    if (inspectMode || e.altKey) return;
    var pt = clientToPhys(e);
    pendingMove = null;
    enqueue({ action: "up", x: pt.x, y: pt.y, button: e.button || 0 });
  });

  canvas.addEventListener("wheel", function(e) {
    e.preventDefault();
    ensureAudio();
    var pt = clientToPhys(e);
    var norm = e.deltaY;
    if (e.deltaMode === 1) norm *= 32;
    else if (e.deltaMode === 2) norm *= 240;
    var dy = -Math.max(-3.0, Math.min(3.0, norm / 100.0));
    if (Math.abs(dy) < 0.05) dy = norm > 0 ? -0.5 : 0.5;
    enqueueWheel(pt.x, pt.y, dy);
  }, { passive: false });

  canvas.addEventListener("contextmenu", function(e) { e.preventDefault(); });

  // ---- Keyboard + Chinese IME input via imeProxy ----
  imeProxy.addEventListener("compositionstart", function() { isComposing = true; });
  imeProxy.addEventListener("compositionend", function(e) {
    isComposing = false;
    var txt = e.data || imeProxy.value || "";
    imeProxy.value = "";
    if (txt) {
      enqueue({ action: "key", key_code: 0, is_down: true, text: txt });
    }
  });
  imeProxy.addEventListener("input", function() {
    if (isComposing) return;
    var txt = imeProxy.value || "";
    imeProxy.value = "";
    if (txt) {
      enqueue({ action: "key", key_code: 0, is_down: true, text: txt });
    }
  });

  window.addEventListener("keydown", function(e) {
    if (isComposing) return;
    var ae = document.activeElement;
    if (ae && ae !== imeProxy && ae !== canvas && ae !== document.body) {
      var tag = (ae.tagName || "").toUpperCase();
      if (tag === "SELECT" || tag === "INPUT" || tag === "TEXTAREA") return;
    }
    var code = e.keyCode || 0;
    if (code === 27 || code === 8 || code === 13 || code === 9 || (code >= 37 && code <= 40)) {
      e.preventDefault();
      enqueue({ action: "key", key_code: code, is_down: true });
      return;
    }
    if (ae !== imeProxy && !e.ctrlKey && !e.altKey && !e.metaKey && e.key && e.key.length === 1) {
      e.preventDefault();
      enqueue({ action: "key", key_code: code, is_down: true, text: e.key });
    }
  });

  window.addEventListener("keyup", function(e) {
    if (isComposing) return;
    var code = e.keyCode || 0;
    if (code === 27 || code === 8 || code === 13) {
      enqueue({ action: "key", key_code: code, is_down: false });
    }
  });

  // ---- Toolbar handlers ----
  function switchBoardDelta(delta) {
    if (!state.boards.length) return;
    var idx = -1;
    for (var i = 0; i < state.boards.length; i++) {
      if (state.boards[i].id === state.board) { idx = i; break; }
    }
    var nextIdx = (idx + delta + state.boards.length) % state.boards.length;
    enqueue({ action: "switch", board: state.boards[nextIdx].id, direction: delta < 0 ? "back" : "forward" });
  }

  btnPrev.addEventListener("click", function() { btnPrev.blur(); ensureAudio(); switchBoardDelta(-1); });
  btnNext.addEventListener("click", function() { btnNext.blur(); ensureAudio(); switchBoardDelta(1); });
  selBoard.addEventListener("change", function() {
    var val = selBoard.value;
    selBoard.blur(); ensureAudio();
    enqueue({ action: "switch", board: val });
  });
  selRes.addEventListener("change", function() {
    var val = selRes.value;
    selRes.blur(); ensureAudio();
    var p = { action: "switch", res: val };
    if (val === "auto") {
      var d = calcAutoPhysDims();
      p.phys_w = d.phys_w; p.phys_h = d.phys_h;
    }
    enqueue(p);
  });
  selScale.addEventListener("change", function() {
    var val = selScale.value;
    selScale.blur(); ensureAudio();
    enqueue({ action: "switch", scale_override: val });
  });
  btnInputMode.addEventListener("click", function() {
    btnInputMode.blur(); ensureAudio();
    enqueue({ action: "switch", touch_mode: !state.touch_mode });
  });
  btnBg.addEventListener("click", function() {
    btnBg.blur(); ensureAudio();
    enqueue({ action: "switch", oracle_bg: !state.oracle_bg });
  });
  btnAnim.addEventListener("click", function() {
    btnAnim.blur(); ensureAudio();
    enqueue({ action: "switch", animations: !state.animations });
  });
  btnMute.addEventListener("click", function() {
    btnMute.blur(); ensureAudio();
    audioMuted = !audioMuted;
    btnMute.textContent = audioMuted ? "音效: 静音" : "音效: 开";
    btnMute.classList.toggle("active", !audioMuted);
  });
  volRange.addEventListener("input", function() {
    masterVolume = (parseInt(volRange.value, 10) || 0) / 100.0;
  });
  btnFit.addEventListener("click", function() {
    btnFit.blur();
    fitMode = !fitMode;
    btnFit.classList.toggle("active", fitMode);
    updateCanvasDisplaySize();
  });
  btnInspect.addEventListener("click", function() {
    btnInspect.blur();
    inspectMode = !inspectMode;
    btnInspect.classList.toggle("active", inspectMode);
    canvas.classList.toggle("inspect-cursor", inspectMode);
  });
  btnReset.addEventListener("click", function() {
    btnReset.blur(); ensureAudio();
    enqueue({ action: "reset" });
  });
  btnToggleSide.addEventListener("click", function() {
    btnToggleSide.blur();
    var hidden = sidebar.classList.toggle("hidden");
    btnToggleSide.classList.toggle("active", !hidden);
    updateCanvasDisplaySize();
    if (state.res === "auto") {
      clearTimeout(resizeTimer);
      resizeTimer = setTimeout(function() {
        var d = calcAutoPhysDims();
        enqueue({ action: "resize", phys_w: d.phys_w, phys_h: d.phys_h });
      }, 120);
    }
  });
  btnClearSound.addEventListener("click", function() {
    btnClearSound.blur();
    enqueue({ action: "clear_sounds" });
  });
  window.addEventListener("resize", function() {
    updateCanvasDisplaySize();
    if (state.res === "auto") {
      clearTimeout(resizeTimer);
      resizeTimer = setTimeout(function() {
        var d = calcAutoPhysDims();
        enqueue({ action: "resize", phys_w: d.phys_w, phys_h: d.phys_h });
      }, 220);
    }
  });

  var initDims = calcAutoPhysDims();
  enqueue({ action: "switch", res: "auto", phys_w: initDims.phys_w, phys_h: initDims.phys_h });
})();
</script>
</body>
</html>
"""


class ReusableHTTPServer(SocketServer.ThreadingMixIn, BaseHTTPServer.HTTPServer):
    allow_reuse_address = True
    daemon_threads = True


def make_handler(controller, verbose=False):
    sounds_root_norm = os.path.normcase(os.path.abspath(controller.sounds_root_u))

    class ViewerHandler(BaseHTTPServer.BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"
        disable_nagle_algorithm = True

        def setup(self):
            BaseHTTPServer.BaseHTTPRequestHandler.setup(self)
            try:
                self.request.settimeout(15.0)
            except Exception:
                pass

        def log_message(self, fmt, *args):
            if verbose:
                sys.stderr.write("[viewer] %s\n" % (fmt % args))

        def handle_one_request(self):
            try:
                BaseHTTPServer.BaseHTTPRequestHandler.handle_one_request(self)
            except socket.timeout:
                self.close_connection = 1
            except socket.error as exc:
                err_no = getattr(exc, "errno", None)
                if err_no in (errno.ECONNRESET, errno.ECONNABORTED, errno.EPIPE, 10053, 10054):
                    self.close_connection = 1
                else:
                    raise

        def _send_chunks(self, code, content_type, chunks, cache_ctrl="no-store"):
            total_len = sum(len(c) for c in chunks)
            self.send_response(code)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(total_len))
            self.send_header("Cache-Control", cache_ctrl)
            self.send_header("Connection", "keep-alive")
            self.end_headers()
            try:
                self.wfile.flush()
                sock = self.connection
                for chunk in chunks:
                    if chunk:
                        sock.sendall(chunk)
            except socket.error:
                self.close_connection = 1

        def _send_bytes(self, code, content_type, body, cache_ctrl="no-store"):
            self._send_chunks(code, content_type, (body,), cache_ctrl=cache_ctrl)

        def do_GET(self):
            parsed = urlparse.urlparse(self.path)
            path = parsed.path
            if path in ("/", "/index.html"):
                self._send_bytes(200, "text/html; charset=utf-8", INDEX_HTML)
                return
            if path == "/frame.png":
                self._send_bytes(200, "image/png", controller.get_frame_png_fallback())
                return
            if path.startswith("/sounds/"):
                rel = path[len("/sounds/"):].lstrip("/")
                rel_u = rel.decode("utf-8", "replace").replace(u"/", os.sep)
                target = os.path.abspath(os.path.join(controller.sounds_root_u, rel_u))
                if os.path.normcase(target).startswith(sounds_root_norm) and os.path.isfile(target):
                    with open(target, "rb") as f:
                        data = f.read()
                    self._send_bytes(200, "audio/ogg", data, cache_ctrl="public, max-age=3600")
                    return
                self._send_bytes(404, "text/plain; charset=utf-8", "Sound not found")
                return
            self._send_bytes(404, "text/plain; charset=utf-8", "Not found")

        def do_POST(self):
            parsed = urlparse.urlparse(self.path)
            if parsed.path != "/api/ev":
                self._send_bytes(404, "application/json; charset=utf-8", '{"ok":false,"error":"not found"}')
                return
            try:
                length = int(self.headers.get("Content-Length", "0"))
                raw = self.rfile.read(length) if length > 0 else "{}"
                req = json.loads(raw)
                with controller._lock:
                    meta, rgba = controller.handle_event_binary(req)
                payload = rgba or ""
                if payload and len(payload) > 65536 and req.get("accept_deflate"):
                    comp = zlib.compress(payload, 1)
                    if len(comp) < len(payload):
                        payload = comp
                        meta["compressed"] = "deflate"
                        meta["bytes"] = len(payload)
                meta_bytes = _safe_json_bytes(meta)
                hdr = struct.pack(">I", len(meta_bytes))
                self._send_chunks(200, "application/octet-stream", (hdr, meta_bytes, payload))
            except Exception as exc:
                tb = traceback.format_exc()
                sys.stderr.write(tb)
                meta_bytes = _safe_json_bytes({"ok": False, "error": str(exc)})
                envelope = struct.pack(">I", len(meta_bytes)) + meta_bytes
                self._send_bytes(500, "application/octet-stream", envelope)

    return ViewerHandler


def main():
    parser = argparse.ArgumentParser(description="60fps interactive live preview server for headless pyreact-ore-ui")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--board", default="settings_acc")
    parser.add_argument("--res", default="auto")
    parser.add_argument("--touch", action="store_true")
    parser.add_argument("--no-animations", action="store_true")
    parser.add_argument("--oracle-bg", action="store_true")
    parser.add_argument("--verbose", action="store_true")
    args = parser.parse_args()

    controller = HeadlessViewerController(
        initial_board=args.board,
        initial_res=args.res,
        touch_mode=args.touch,
        animations=not args.no_animations,
        oracle_bg=args.oracle_bg,
    )
    server = ReusableHTTPServer((args.host, int(args.port)), make_handler(controller, verbose=args.verbose))
    sys.stdout.write(
        "HEADLESS_VIEWER_READY http://%s:%d/ (board=%s, res=%s, fast_rgba=%s, sounds=%d)\n"
        % (args.host, int(args.port), args.board, args.res,
           controller._fast_rgba_supported, len(controller.sound_map))
    )
    sys.stdout.flush()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
        controller.cleanup()


if __name__ == "__main__":
    main()
