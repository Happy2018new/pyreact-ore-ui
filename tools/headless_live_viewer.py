# -*- coding: utf-8 -*-
"""200+ FPS WebGL2 GPU + Binary WebSocket v3 interactive live preview server for `pyreact-ore-ui` (Python 2.7).

Implements §10.1(A3) & §10.2(G8a) of `docs/STEP7_HEADLESS_EXECUTION_PLAN.md`:
  - Pure Python 2.7 stdlib RFC 6455 Binary WebSocket (`/ws`, `TCP_NODELAY=1`) + threaded HTTP/1.1 (`/`, `/api/tex/<id>`, `/api/cpu_png`, `/sounds/*.ogg`, `/api/ev` fallback).
  - Rust `mcui_export_display_list` (`MUDL` v2, 28-byte header `<4sIIIIII` with `glyph_atlas_gen` + `static_atlas_gen`, 48-byte `GpuQuad` stream, `< 0.2 ms`) + `StaticAtlas (tex_id=2)` collapsing DrawCalls from `226 -> < 40`!
  - Parallel Rust PNG pre-decode (`prewarm_textures`) + Inline WebSocket `TEXB` texture bundle -> **0 HTTP `/api/tex/` fetches during interaction, 0 pop-in frames, 0 redundant redraws!**
  - In-place `resize` preserving `TextureStore`, `GlyphAtlas`, and `StaticAtlas`, plus real elapsed `dt` animation pacing and `?readback=1` + `/api/cpu_png` for G8a WebGL2-vs-CPU parity.

Usage:
  D:\\Program\\Python27\\python.exe tools/headless_live_viewer.py --port 8765 --board settings_acc --res auto
"""

import argparse
import base64
import BaseHTTPServer
import ctypes
import errno
import gc
import hashlib
import io
import json
import os
import select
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
    ("main_menu", u"主菜单 (Main Menu)"),
    ("pre_start_acc", u"首次启动 · 辅助功能"),
    ("npp_mode", u"新玩家引导 · 游戏模式"),
    ("sign_in_offer", u"登录提示 · 获得成就"),
    ("disconnected", u"断线错误 · 连接已断开"),
    ("storage_list", u"存储管理 · 世界列表"),
    ("storage_manage", u"存储管理 · 世界详情"),
    ("play_worlds", u"游戏 · 世界 (Play)"),
    ("play_realms", u"游戏 · Realms"),
    ("play_servers", u"游戏 · 服务器"),
    ("cnw_general", u"创建新世界 · 通用"),
    ("cnw_advanced", u"创建新世界 · 高级"),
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

_WS_MAGIC = "258EAFA5-E914-47DA-95CA-C5AB0DC85B11"

PREWARM_TEXTURE_DIRS = [
    "textures/pyreact_ore/skin",
    "textures/pyreact_ore/hbui",
    "textures/pyreact_ore/vanilla",
    "textures/pyreact_ore/cover",
    "textures/pyreact_ore/gradients",
    "textures/pyreact_ore/type",
    "textures/pyreact_ore/protocol_fallbacks",
]

_MUDL_U16 = struct.Struct("<H").unpack_from
_TEXB_ENTRY_HDR = struct.Struct("<HHIIII").pack


def _parse_mudl_header(dl):
    """Parse `MUDL` v2 (28-byte `<4sIIIIII`) with `v1` (24-byte `<4sIIIII`) fallback.

    Returns `(version, hdr_bytes, fb_w, fb_h, quad_count, glyph_atlas_gen, static_atlas_gen)` or `None`.
    """
    if not dl or len(dl) < 24 or dl[:4] != "MUDL":
        return None
    _magic, ver = struct.unpack_from("<4sI", dl, 0)
    if ver >= 2 and len(dl) >= 28:
        _magic, ver, fb_w, fb_h, qcnt, ggen, sgen = struct.unpack_from("<4sIIIIII", dl, 0)
        return (int(ver), 28, int(fb_w), int(fb_h), int(qcnt), int(ggen), int(sgen))
    _magic, ver, fb_w, fb_h, qcnt, ggen = struct.unpack_from("<4sIIIII", dl, 0)
    return (int(ver), 24, int(fb_w), int(fb_h), int(qcnt), int(ggen), 0)


def _scan_mudl_tex_ids(dl):
    """Return `(parsed_hdr, set_of_nonzero_tex_ids)` for a `MUDL` v1/v2 buffer."""
    hdr = _parse_mudl_header(dl)
    if hdr is None:
        return None, set()
    _ver, hdr_bytes, _fb_w, _fb_h, qcnt, _ggen, _sgen = hdr
    tids = set()
    off = hdr_bytes + 44
    end = hdr_bytes + qcnt * 48
    dl_len = len(dl)
    if end > dl_len:
        end = dl_len
    unpack_u16 = _MUDL_U16
    while off + 2 <= end:
        tid = unpack_u16(dl, off)[0]
        if tid != 0:
            tids.add(tid)
        off += 48
    return hdr, tids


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
    """Controller owning one live `OreUiHeadlessSession` with Binary DisplayList + RGBA fallback."""

    def __init__(self, initial_board="settings_acc", initial_res="auto",
                 touch_mode=False, animations=True, oracle_bg=False, scale_override="auto",
                 incremental_preload=True):
        self.board_id = str(initial_board)
        self.res_preset = str(initial_res)
        self.scale_override = str(scale_override)
        self.incremental_preload = bool(incremental_preload)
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
        self._last_step_ms = 0.0
        self._last_dirty = 2
        self._last_rect = (0, 0, self.phys_w, self.phys_h)
        self._last_bytes_len = 0
        self._last_quad_count = 0
        self._last_atlas_gen = 0
        self._last_glyph_atlas_gen = 0
        self._last_static_atlas_gen = 0
        self._last_anim_wall = 0.0
        self._last_dl_bytes = None
        self._frame_png_fallback = ""
        self._sound_history = []
        self._last_sound_count = 0
        self._tmp_dir = _to_unicode_path(tempfile.mkdtemp(prefix="oreui_hl_view_"))
        self._frame_path = os.path.join(self._tmp_dir, u"frame.png")

        self._oreui_repo_u = _to_unicode_path(os.path.dirname(_THIS_DIR))
        self.sounds_root_u, self.sound_map = _load_sound_map(self._oreui_repo_u)
        self._fast_rgba_supported = False
        self._tiles_supported = False
        self._dl_supported = False
        self._tex_cache = {}      # immutable static tex_id (>=3) -> (w, h, gen, rgba, http_pkt)
        self._dyn_tex_cache = {}  # dynamic atlas tex_id (1, 2) -> (w, h, gen, rgba)
        self._atlas_slots = {}    # ping-pong ctypes buffers for zero-alloc atlas delta diff
        self._lock = threading.Lock()
        self._overlays_prewarmed = False
        self._last_activity_wall = time.clock()
        self._last_user_wall = self._last_activity_wall
        self._last_prewarm_wall = 0.0
        self._last_gc_wall = self._last_activity_wall
        self._orig_gc_thresh = gc.get_threshold()
        self._bg_stop = threading.Event()
        self._bg_thread = None

        self._start_session()

    def _stop_bg_prewarm_thread(self):
        self._bg_stop.set()
        thr = self._bg_thread
        if thr is not None and thr.is_alive():
            try:
                thr.join(0.5)
            except Exception:
                pass
        self._bg_thread = None

    def _start_bg_prewarm_thread(self):
        self._stop_bg_prewarm_thread()
        self._bg_stop = threading.Event()
        stop_ev = self._bg_stop

        def _bg_loop():
            while not stop_ev.is_set():
                if not self.has_pending_prewarm():
                    now_g = time.clock()
                    if (
                        (now_g - self._last_user_wall) >= 0.400
                        and (now_g - self._last_gc_wall) >= 1.500
                    ):
                        if self._lock.acquire(False):
                            try:
                                if (not stop_ev.is_set()) and (time.clock() - self._last_user_wall >= 0.400):
                                    gc.collect()
                                    self._last_gc_wall = time.clock()
                            finally:
                                self._lock.release()
                    stop_ev.wait(0.08)
                    continue
                idle_s = time.clock() - self._last_user_wall
                if idle_s < 0.150:
                    stop_ev.wait(max(0.010, 0.150 - idle_s))
                    continue
                if self._lock.acquire(False):
                    try:
                        if (not stop_ev.is_set()) and (time.clock() - self._last_user_wall >= 0.150):
                            self.step_idle_prewarm(1)
                    finally:
                        self._lock.release()
                stop_ev.wait(0.015)

        t = threading.Thread(target=_bg_loop, name="oreui_idle_prewarm")
        t.daemon = True
        self._bg_thread = t
        t.start()

    def close(self):
        self._stop_bg_prewarm_thread()
        if getattr(self, "_orig_gc_thresh", None):
            gc.set_threshold(*self._orig_gc_thresh)
        if self._hl is not None:
            try:
                self._hl.__exit__(None, None, None)
            except Exception:
                pass
            self._hl = None
        self._last_dl_bytes = None
        self._last_anim_wall = 0.0
        self._tex_cache = {}
        self._dyn_tex_cache = {}
        self._atlas_slots = {}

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
        # Parallel Rust pre-decode of all resource-pack PNGs so opening drawers, Party tab,
        # modals, or Keybind capture hits 0 ms disk PNG decoding during interaction.
        if hasattr(hl.session, "prewarm_textures"):
            try:
                hl.session.prewarm_textures(PREWARM_TEXTURE_DIRS)
            except Exception:
                pass
        # Enable O(1) incremental idle prewarm when `self.incremental_preload` is True (default for
        # 200+ FPS live preview responsiveness; pass `--no-incremental-preload` to match NetEase 3.11
        # strict `maxCached=8` LRU eviction behavior without hiding eviction regressions).
        try:
            from oreui.core._page_cache import (
                set_page_cache_eager_preload,
                set_page_cache_incremental_preload,
            )
            set_page_cache_eager_preload(False)
            set_page_cache_incremental_preload(bool(self.incremental_preload))
        except Exception:
            pass
        self._hl = hl
        self._fast_rgba_supported = (
            hasattr(hl.session, "render_rgba_fast")
            and getattr(hl.session.bridge, "_fn_render_rgba_fast", None) is not None
        )
        self._tiles_supported = (
            hasattr(hl.session, "render_rgba_tiles")
            and getattr(hl.session.bridge, "_fn_render_rgba_tiles", None) is not None
        )
        self._dl_supported = (
            hasattr(hl.session, "export_display_list")
            and getattr(hl.session.bridge, "_fn_export_display_list", None) is not None
        )
        self._sound_history = []
        self._last_sound_count = 0
        self._last_anim_wall = 0.0
        self._set_viewer_board = None
        self._overlays_prewarmed = False
        self._mount_viewer_host()
        if self._dl_supported:
            try:
                self._hl.session.export_display_list(draw_placeholders=False, no_text=False)
            except Exception:
                pass
        self._last_dl_bytes = None
        hl.clear_sounds()
        now_w = time.clock()
        self._last_activity_wall = now_w
        self._last_user_wall = now_w
        self._last_gc_wall = now_w
        # Raise Python 2.7 cyclic GC thresholds and collect during >=400ms idle windows
        # so foreground board switches avoid stop-the-world Gen-2 spikes without risking 32-bit OOM.
        gc.collect()
        gc.set_threshold(25000, 20, 20)
        self._start_bg_prewarm_thread()

    def _resize_in_place(self, nw, nh, new_sc=None):
        """Resize viewport in-place without restarting Rust session (preserves TextureStore & atlases)."""
        hl = self._hl
        if hl is None or not hasattr(hl.session, "resize"):
            return False
        try:
            self.phys_w = int(nw)
            self.phys_h = int(nh)
            sc = float(new_sc) if new_sc is not None else float(self._effective_scale())
            self.req_scale = sc

            host_mod = getattr(hl.pyreact, "host", None)
            if host_mod is not None:
                if hasattr(host_mod, "_SAFE_AREA_SIZE"):
                    host_mod._SAFE_AREA_SIZE[0] = None
                if hasattr(host_mod, "_SAFE_AREA_INSETS"):
                    host_mod._SAFE_AREA_INSETS[0] = None

            hl.res["phys_width"] = int(nw)
            hl.res["phys_height"] = int(nh)
            hl.res["gui_scale"] = float(sc)
            hl._gui_scale = float(sc)
            try:
                from oreui.core.metrics import invalidate_metrics_cache
                invalidate_metrics_cache()
            except Exception:
                pass

            info = hl.session.resize(int(nw), int(nh), gui_scale=float(sc))
            if isinstance(info, dict) and info.get("gui_scale"):
                hl._gui_scale = float(info["gui_scale"])
                self.req_scale = hl._gui_scale

            if host_mod is not None:
                probe_slot = getattr(host_mod, "_SAFE_AREA_PROBE", None)
                probe = probe_slot[0] if probe_slot else None
                if probe is not None and hasattr(probe, "_capture_size"):
                    probe._capture_size()
                active_slot = getattr(host_mod, "_ACTIVE_HOST", None)
                active_host = active_slot[0] if active_slot else None
                if active_host is not None and hasattr(active_host, "schedule_layout"):
                    active_host.schedule_layout()

            try:
                from oreui.core.metrics import invalidate_metrics_cache
                invalidate_metrics_cache()
            except Exception:
                pass

            hl.step_frames(1)
            self._last_dl_bytes = None
            return True
        except Exception:
            traceback.print_exc()
            return False

    def _prewarm_hidden_textures(self, target_prefixes=None, overlays_only=False):
        """Temporarily show targeted hidden cached tab(s) or keepMounted drawers for 1 DisplayList
        export so PNG textures & glyphs pack into StaticAtlas/GlyphAtlas without blocking board switch."""
        if self._hl is None or not self._dl_supported:
            return
        try:
            top = self._hl.session.context.get_top_screen()
            host = self._hl.pyreact.host._ACTIVE_HOST[0]
            if top is None or host is None or host._root_fiber is None:
                return
            toggled = []
            moved = []
            seen = set()

            def _matches_prefix(base_name):
                if target_prefixes is None:
                    return base_name.startswith("ore_cached_page_")
                for pref in target_prefixes:
                    if base_name == pref or base_name.startswith(pref + "__"):
                        return True
                return False

            def _walk(fiber):
                if fiber is None:
                    return
                npath = getattr(fiber, "native_path", None)
                if npath and npath not in seen:
                    base = npath.rsplit("/", 1)[-1]
                    is_drawer_box = base.startswith("drawer_box_anim__")
                    is_trans_enter = base.startswith("trans_enter_")
                    if target_prefixes is not None:
                        is_target = _matches_prefix(base)
                        is_drawer_box = False
                        is_trans_enter = False
                    elif overlays_only:
                        is_target = is_drawer_box or base.startswith("social_tab_")
                    else:
                        is_target = (
                            base.startswith("ore_cached_page_")
                            or is_drawer_box
                            or base.startswith("social_tab_")
                        )
                    if is_target:
                        target_path = npath.rsplit("/", 1)[0] if is_drawer_box else npath
                        if target_path and target_path not in seen:
                            seen.add(target_path)
                            ctrl = top.GetBaseUIControl(target_path)
                            if ctrl is not None and hasattr(ctrl, "GetVisible") and hasattr(ctrl, "SetVisible"):
                                if not ctrl.GetVisible():
                                    ctrl.SetVisible(True, False)
                                    toggled.append(ctrl)
                    if is_drawer_box or is_trans_enter:
                        seen.add(npath)
                        cbox = top.GetBaseUIControl(npath)
                        if cbox is not None and hasattr(cbox, "GetPosition") and hasattr(cbox, "SetPosition"):
                            old_pos = cbox.GetPosition()
                            if old_pos and (abs(old_pos[0]) > 1.0 or abs(old_pos[1]) > 1.0):
                                cbox.SetPosition((0.0, 0.0))
                                moved.append((cbox, old_pos))
                for ch in getattr(fiber, "child_fibers", None) or ():
                    _walk(ch)

            _walk(host._root_fiber)
            if toggled or moved:
                top.UpdateScreen(False)
                self._hl.session.export_display_list(draw_placeholders=False, no_text=False)
                for cbox, old_pos in reversed(moved):
                    cbox.SetPosition(old_pos)
                for ctrl in reversed(toggled):
                    ctrl.SetVisible(False, False)
                top.UpdateScreen(False)
                self._last_dl_bytes = None
        except Exception:
            pass

    def has_pending_prewarm(self):
        """Return `True` while incremental hidden tabs or overlays remain to be prewarmed."""
        if self._hl is None:
            return False
        try:
            from oreui.core._page_cache import has_pending_page_cache_prewarm
            if has_pending_page_cache_prewarm():
                return True
        except Exception:
            pass
        return not self._overlays_prewarmed

    def _slot_is_actively_animating(self, slot, for_prewarm=False):
        fiber = slot.get("fiber")
        if not (slot.get("active") and fiber is not None and getattr(fiber, "_mounted", False)):
            return False
        cb = slot.get("callback")
        if getattr(cb, "_ore_passive_watcher", False):
            return False
        if for_prewarm and getattr(cb, "_ore_allow_prewarm", False):
            return False
        busy_fn = getattr(cb, "_ore_is_busy", None)
        if callable(busy_fn):
            try:
                return bool(busy_fn())
            except Exception:
                return False
        return True

    def _is_transition_animating(self):
        """Return `True` only when a foreground UI transition animation is running.

        Ignores passive `OreScrollContainer` scrollbar/fade watchers so idle prewarm is
        never starved on scrollable screens while switches/drawers/sliders stay protected.
        """
        if not self.animations or self._hl is None:
            return False
        ctx = getattr(self._hl.session, "context", None)
        top = ctx.get_top_screen() if ctx is not None else None
        frames = getattr(top, "_animation_frames", None) if top is not None else None
        if not frames:
            return False
        for slot in frames.itervalues():
            if self._slot_is_actively_animating(slot, for_prewarm=True):
                return True
        return False

    def step_idle_prewarm(self, max_pages=1):
        """Prewarm at most `max_pages` hidden tabs (or keepMounted overlays) during idle time."""
        if self._hl is None or self._is_transition_animating():
            return False
        try:
            from oreui.core._page_cache import (
                get_last_prewarmed_page_keys,
                step_page_cache_prewarm,
            )
            did = step_page_cache_prewarm(max_pages=max_pages)
            if did:
                self._hl.step_frames(1)
                new_keys = get_last_prewarmed_page_keys()
                if new_keys:
                    self._prewarm_hidden_textures(target_prefixes=tuple(new_keys))
                else:
                    self._prewarm_hidden_textures(overlays_only=True)
                    self._overlays_prewarmed = True
                self._last_prewarm_wall = time.clock()
                return True
            if not self._overlays_prewarmed:
                self._prewarm_hidden_textures(overlays_only=True)
                self._overlays_prewarmed = True
                self._last_prewarm_wall = time.clock()
                return True
        except Exception:
            pass
        return False

    def _mount_viewer_host(self):
        hl = self._hl
        pr = hl.pyreact
        from oreui_showcase import boards
        ctrl = self

        @pr.Component
        def _ViewerRoot():
            st, set_st = pr.use_state((ctrl.board_id, "forward"))
            ctrl._set_viewer_board = set_st
            bid, _direction = st
            return pr.Panel(
                key="viewer_board_" + str(bid),
                style=pr.Style(width="100%", height="100%"),
                children=boards.build_board(bid),
            )

        hl.push_element(_ViewerRoot(), settle_frames=2)

    def _switch_board_fast(self, board_id, direction="forward"):
        self.board_id = str(board_id)
        if self._hl is None:
            self._start_session()
            return
        try:
            if callable(self._set_viewer_board):
                self._set_viewer_board((self.board_id, direction))
                self._hl.step_frames(1)
                self._overlays_prewarmed = False
                self._last_dl_bytes = None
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
            self._hl.step_frames(2)
            self._overlays_prewarmed = False
            self._last_dl_bytes = None
            self._hl.clear_sounds()
            self._sound_history = []
            self._last_sound_count = 0
        except Exception:
            self._start_session()

    def _get_texture_raw_locked(self, tex_id, want_gen=1):
        """Return `(w, h, gen, rgba_bytes)` while `self._lock` is already held.

        `tex_id == 0`: 1x1 white; `1`: dynamic GlyphAtlas; `2`: dynamic StaticAtlas; `>= 3`: immutable static.
        """
        tid = int(tex_id)
        if tid == 0:
            return (1, 1, 1, "\xff\xff\xff\xff")
        if tid >= 3:
            cached = self._tex_cache.get(tid)
            if cached is not None:
                return cached[:4]
        elif tid in (1, 2) and want_gen > 0:
            dyn = self._dyn_tex_cache.get(tid)
            if dyn is not None and dyn[2] == want_gen:
                return dyn
        if self._hl is None or not self._dl_supported:
            return None
        res = self._hl.session.get_texture_rgba(tid)
        if res is None:
            return None
        w, h, gen, rgba = res
        item = (int(w), int(h), int(gen), rgba)
        if tid >= 3:
            self._tex_cache[tid] = (item[0], item[1], item[2], item[3], None)
        elif tid in (1, 2):
            self._dyn_tex_cache[tid] = item
        return item

    def _refresh_atlas_slot_locked(self, tid, want_gen):
        """Fetch dynamic atlas (`tid in (1, 2)`) into ping-pong reusable ctypes buffers (zero 16MB str alloc!).

        Returns slot dict `{"cur_buf", "prev_buf", "w", "h", "gen", "prev_w", "prev_h", "prev_gen",
        "size_bytes", "dirty_bands"}` or `None` if direct C ABI is unavailable.
        """
        if self._hl is None or not self._dl_supported:
            return None
        bridge = getattr(self._hl.session, "bridge", None)
        fn = getattr(bridge, "_fn_get_texture_rgba", None)
        handle = getattr(bridge, "_handle", None)
        if fn is None or not handle:
            return None

        slot = self._atlas_slots.get(tid)
        if slot is not None and want_gen > 0 and slot["gen"] == want_gen:
            return slot

        out_w = ctypes.c_uint32(0)
        out_h = ctypes.c_uint32(0)
        out_gen = ctypes.c_uint32(0)
        out_len = ctypes.c_size_t(0)

        if slot is None:
            rc = fn(handle, int(tid), ctypes.byref(out_w), ctypes.byref(out_h), ctypes.byref(out_gen),
                    None, 0, ctypes.byref(out_len))
            if rc < 0:
                return None
            needed = max(4, int(out_len.value))
            buf_a = ctypes.create_string_buffer(needed)
            buf_b = ctypes.create_string_buffer(needed)
            rc = fn(handle, int(tid), ctypes.byref(out_w), ctypes.byref(out_h), ctypes.byref(out_gen),
                    buf_a, needed, ctypes.byref(out_len))
            if rc != 0:
                return None
            slot = {
                "cur_buf": buf_a,
                "prev_buf": buf_b,
                "cap": needed,
                "w": int(out_w.value),
                "h": int(out_h.value),
                "gen": int(out_gen.value),
                "prev_w": 0,
                "prev_h": 0,
                "prev_gen": -1,
                "size_bytes": int(out_len.value),
                "dirty_bands": None,
            }
            self._atlas_slots[tid] = slot
            return slot

        # Swap cur_buf -> prev_buf and fetch directly into the inactive buffer
        prev_buf = slot["cur_buf"]
        target_buf = slot["prev_buf"]
        cap = slot["cap"]
        rc = fn(handle, int(tid), ctypes.byref(out_w), ctypes.byref(out_h), ctypes.byref(out_gen),
                target_buf, cap, ctypes.byref(out_len))
        if rc == -2:
            needed = max(int(out_len.value), cap * 2)
            target_buf = ctypes.create_string_buffer(needed)
            prev_buf = ctypes.create_string_buffer(needed)
            cap = needed
            rc = fn(handle, int(tid), ctypes.byref(out_w), ctypes.byref(out_h), ctypes.byref(out_gen),
                    target_buf, cap, ctypes.byref(out_len))
            slot["prev_w"] = 0
            slot["prev_h"] = 0
            slot["prev_gen"] = -1
        else:
            slot["prev_w"] = slot["w"]
            slot["prev_h"] = slot["h"]
            slot["prev_gen"] = slot["gen"]

        if rc != 0:
            return None

        w = int(out_w.value)
        h = int(out_h.value)
        gen = int(out_gen.value)
        sz = int(out_len.value)
        slot["cur_buf"] = target_buf
        slot["prev_buf"] = prev_buf
        slot["cap"] = cap
        slot["w"] = w
        slot["h"] = h
        slot["gen"] = gen
        slot["size_bytes"] = sz

        # Compute disjoint dirty horizontal bands directly on the two ctypes buffers (zero allocation!)
        if slot["prev_w"] == w and slot["prev_h"] == h and sz == w * h * 4 and h > 0:
            stride = w * 4
            mega = 256
            sub = 16
            bands = []
            my = 0
            while my < h:
                my_end = my + mega
                if my_end > h:
                    my_end = h
                mo0 = my * stride
                mlen = (my_end - my) * stride
                if buffer(target_buf, mo0, mlen) != buffer(prev_buf, mo0, mlen):
                    sy = my
                    while sy < my_end:
                        sy_end = sy + sub
                        if sy_end > my_end:
                            sy_end = my_end
                        so0 = sy * stride
                        slen = (sy_end - sy) * stride
                        if buffer(target_buf, so0, slen) != buffer(prev_buf, so0, slen):
                            if bands and sy <= bands[-1][1] + sub:
                                bands[-1][1] = sy_end
                            else:
                                bands.append([sy, sy_end])
                        sy = sy_end
                my = my_end
            slot["dirty_bands"] = bands
        else:
            slot["dirty_bands"] = None
        return slot

    def pack_tex_bundle_locked(self, dl_bytes, sent_tex_gens, sent_atlas_state=None):
        """Pack all missing/updated textures referenced by `dl_bytes` into a binary `TEXB` chunk list.

        Format (little-endian): `[u32 count]` followed by `count` entries of
        `[u16 tid, u16 pad_or_sub, u32 w, u32 h, u32 gen, u32 rgba_len][rgba_bytes]`.
        - When `pad_or_sub == 0`: full texture upload (`gl.texImage2D(0, 0, w, h)`).
        - When `pad_or_sub & 0x8000`: sub-row band delta (`y_off = pad_or_sub & 0x7FFF`) for
          same-dimension dynamic atlases (`tid in (1, 2)` -> `gl.texSubImage2D`), using
          zero-allocation ping-pong ctypes buffers (~2.7 ms total vs 25+ ms full upload)!
        Must be called while holding `self._lock`.
        """
        hdr, tids = _scan_mudl_tex_ids(dl_bytes)
        if hdr is None or not tids:
            return 0, 4, [struct.pack("<I", 0)]
        _ver, _hdr_b, _fb_w, _fb_h, _qcnt, ggen, sgen = hdr

        needed = []
        for tid in sorted(tids):
            if tid == 1:
                want_gen = ggen
                prev_gen = sent_tex_gens.get(1, -1)
                if prev_gen < want_gen:
                    needed.append((1, want_gen))
            elif tid == 2:
                want_gen = sgen
                prev_gen = sent_tex_gens.get(2, -1)
                if prev_gen < want_gen:
                    needed.append((2, want_gen))
            else:
                if sent_tex_gens.get(tid, 0) < 1:
                    needed.append((tid, 1))

        if not needed:
            return 0, 4, [struct.pack("<I", 0)]

        entry_chunks = []
        count = 0
        total_bytes = 4
        for tid, want_gen in needed:
            if tid in (1, 2):
                slot = self._refresh_atlas_slot_locked(tid, want_gen)
                if slot is not None:
                    w = slot["w"]
                    h = slot["h"]
                    gen = slot["gen"]
                    cur_buf = slot["cur_buf"]
                    base_addr = ctypes.addressof(cur_buf)
                    client_prev = sent_atlas_state.get(tid) if sent_atlas_state is not None else None
                    # Fast disjoint-band sub-upload when this WS client is at exact prev_gen & same dims
                    if (
                        client_prev is not None
                        and client_prev[0] == w
                        and client_prev[1] == h
                        and client_prev[2] == slot["prev_gen"]
                        and slot["dirty_bands"] is not None
                    ):
                        bands = slot["dirty_bands"]
                        if not bands:
                            entry_chunks.append(_TEXB_ENTRY_HDR(tid, 0x8000, w, 0, gen, 0))
                            total_bytes += 20
                            count += 1
                            sent_tex_gens[tid] = max(gen, want_gen, 1)
                            sent_atlas_state[tid] = (w, h, gen)
                            continue
                        total_band_rows = sum(b[1] - b[0] for b in bands)
                        if total_band_rows < h and bands[-1][0] <= 0x7FFF:
                            stride = w * 4
                            for by0, by1 in bands:
                                bh = by1 - by0
                                blen = bh * stride
                                band_bytes = ctypes.string_at(base_addr + by0 * stride, blen)
                                entry_chunks.append(_TEXB_ENTRY_HDR(tid, 0x8000 | by0, w, bh, gen, blen))
                                entry_chunks.append(band_bytes)
                                total_bytes += 20 + blen
                                count += 1
                            sent_tex_gens[tid] = max(gen, want_gen, 1)
                            sent_atlas_state[tid] = (w, h, gen)
                            continue
                    # Full upload (first connect, atlas growth, or multi-client gen jump)
                    sz = slot["size_bytes"]
                    full_bytes = ctypes.string_at(base_addr, sz) if sz > 0 else ""
                    entry_chunks.append(_TEXB_ENTRY_HDR(tid, 0, w, h, gen, sz))
                    if sz > 0:
                        entry_chunks.append(full_bytes)
                    total_bytes += 20 + sz
                    count += 1
                    sent_tex_gens[tid] = max(gen, want_gen, 1)
                    if sent_atlas_state is not None:
                        sent_atlas_state[tid] = (w, h, gen)
                    continue

            raw = self._get_texture_raw_locked(tid, want_gen=want_gen)
            if raw is None:
                continue
            w, h, gen, rgba = raw
            rgba_len = len(rgba)
            entry_chunks.append(_TEXB_ENTRY_HDR(tid, 0, w, h, gen, rgba_len))
            if rgba_len > 0:
                entry_chunks.append(rgba)
            total_bytes += 20 + rgba_len
            count += 1
            sent_tex_gens[tid] = max(gen, want_gen, 1)
            if tid in (1, 2) and sent_atlas_state is not None:
                sent_atlas_state[tid] = (w, h, gen)

        return count, total_bytes, [struct.pack("<I", count)] + entry_chunks

    def get_texture_packet(self, tex_id):
        """Return `(packed_bytes, is_immutable)` where packed_bytes = `<III(w,h,gen) + rgba8>`.

        Only `tex_id >= 3` are immutable; `tex_id == 1` (GlyphAtlas) and `tex_id == 2` (StaticAtlas)
        are dynamic generation-keyed atlases and are NEVER cached as immutable!
        """
        tid = int(tex_id)
        if tid >= 3:
            cached = self._tex_cache.get(tid)
            if cached is not None and cached[4] is not None:
                return cached[4], True
        with self._lock:
            if tid >= 3:
                cached = self._tex_cache.get(tid)
                if cached is not None and cached[4] is not None:
                    return cached[4], True
                raw = self._get_texture_raw_locked(tid, want_gen=1)
                if raw is None:
                    return None, False
                w, h, gen, rgba = raw
                pkt = struct.pack("<III", w, h, gen) + rgba
                self._tex_cache[tid] = (w, h, gen, rgba, pkt)
                return pkt, True
            if self._hl is None or not self._dl_supported:
                return None, False
            res = self._hl.session.get_texture_rgba(tid)
            if res is None:
                return None, False
            w, h, gen, rgba = res
            if tid in (1, 2):
                self._dyn_tex_cache[tid] = (int(w), int(h), int(gen), rgba)
            pkt = struct.pack("<III", int(w), int(h), int(gen)) + rgba
            return pkt, False

    def render_cpu_png_bytes(self):
        """Render current frame via Rust CPU software rasterizer (`render_png`) for G8a parity."""
        with self._lock:
            if self._hl is None:
                return None
            bg = [49, 50, 51, 255] if self.oracle_bg else [24, 25, 27, 255]
            out_path = os.path.join(self._tmp_dir, u"cpu_parity.png")
            self._hl.session.render_png(out_path, draw_placeholders=False, bg_rgba=bg)
            with open(out_path, "rb") as f:
                return f.read()

    def _render_frame(self, force_full=False, prefer_dl=False):
        t0 = time.clock()
        if prefer_dl and self._dl_supported:
            dl = self._hl.session.export_display_list(draw_placeholders=False, no_text=False)
            dt_ms = round((time.clock() - t0) * 1000.0, 2)
            self._last_render_ms = dt_ms
            hdr = _parse_mudl_header(dl)
            if hdr is not None:
                _ver, _hdr_b, fb_w, fb_h, qcnt, ggen, sgen = hdr
                self._last_quad_count = int(qcnt)
                self._last_atlas_gen = int(ggen)
                self._last_glyph_atlas_gen = int(ggen)
                self._last_static_atlas_gen = int(sgen)
                self._last_rect = (0, 0, int(fb_w), int(fb_h))
            if (not force_full) and (self._last_dl_bytes is not None) and (dl == self._last_dl_bytes):
                self._last_dirty = 0
                self._last_bytes_len = 0
                return "dl", 0, self._last_rect, ""
            self._last_dl_bytes = dl
            self._last_dirty = 2
            self._last_bytes_len = len(dl)
            self._frame_seq += 1
            return "dl", 2, self._last_rect, dl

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
        frames = getattr(top, "_animation_frames", None) if top is not None else None
        if not frames:
            return False
        for slot in frames.itervalues():
            if self._slot_is_actively_animating(slot, for_prewarm=False):
                return True
        return False

    def _meta_payload(self, fmt="dl", dirty=0, rect=None, new_sounds=None, extra=None,
                      include_static=False, include_sounds=False):
        sc = float(self._hl.gui_scale if self._hl else self.req_scale)
        lw = float(self.phys_w) / sc if sc > 0 else float(self.phys_w)
        bg = [49, 50, 51, 255] if self.oracle_bg else [24, 25, 27, 255]
        payload = {
            "ok": True,
            "format": fmt,
            "dl_supported": bool(self._dl_supported),
            "fast_rgba": bool(self._fast_rgba_supported),
            "seq": self._frame_seq,
            "dirty": int(dirty),
            "rect": list(rect if rect is not None else self._last_rect),
            "bytes": self._last_bytes_len,
            "quad_count": self._last_quad_count,
            "atlas_gen": self._last_glyph_atlas_gen,
            "glyph_atlas_gen": self._last_glyph_atlas_gen,
            "static_atlas_gen": self._last_static_atlas_gen,
            "bg_rgba": bg,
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
            "step_ms": self._last_step_ms,
            "render_ms": self._last_render_ms,
            "total_ms": round(self._last_step_ms + self._last_render_ms, 2),
            "new_sounds": new_sounds if new_sounds is not None else [],
        }
        if include_sounds or (new_sounds and len(new_sounds) > 0):
            payload["sounds"] = self._sound_history[-40:]
        if include_static:
            payload["boards"] = [{"id": bid, "label": label} for bid, label in BOARDS]
            payload["res_presets"] = [{"id": rid, "label": label} for rid, label in RES_PRESETS]
        if extra:
            payload.update(extra)
        return payload

    def get_frame_png_fallback(self):
        return self._frame_png_fallback

    def handle_event_binary(self, req, prefer_dl=False):
        """Process one UI event and return `(meta_dict, raw_binary_payload)` in a single RTT."""
        t_step0 = time.clock()
        self._last_activity_wall = t_step0
        action = str(req.get("action") or req.get("type") or "")
        if action != "tick":
            self._last_user_wall = t_step0
        try:
            return self._handle_event_binary_inner(req, prefer_dl, t_step0, action)
        finally:
            if action != "tick":
                now_done = time.clock()
                self._last_activity_wall = now_done
                self._last_user_wall = now_done

    def _handle_event_binary_inner(self, req, prefer_dl, t_step0, action):
        hl = self._hl
        extra = {}
        force_full = bool(req.get("force_full", False))
        use_dl = bool(prefer_dl or req.get("prefer_dl", False)) and self._dl_supported

        if action == "state":
            reset_tex = False
            if self.res_preset == "auto" and req.get("init_phys_w") and req.get("init_phys_h"):
                nw = max(640, min(2560, int(req["init_phys_w"])))
                nh = max(360, min(1440, int(req["init_phys_h"])))
                if abs(nw - self.phys_w) >= 4 or abs(nh - self.phys_h) >= 4:
                    if not self._resize_in_place(nw, nh):
                        self.phys_w = nw
                        self.phys_h = nh
                        self._start_session()
                        reset_tex = True
            self._last_step_ms = round((time.clock() - t_step0) * 1000.0, 2)
            fmt, dirty, rect, payload = self._render_frame(force_full=True, prefer_dl=use_dl)
            return self._meta_payload(fmt=fmt, dirty=dirty, rect=rect, include_static=True, include_sounds=True,
                                      extra={"reset_tex": reset_tex}), payload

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

            old_w, old_h, old_sc = self.phys_w, self.phys_h, float(self.req_scale)
            need_restart = (
                self._hl is None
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

            new_sc = self._effective_scale()
            need_resize = (
                new_w != old_w
                or new_h != old_h
                or abs(new_sc - old_sc) > 1e-3
            )

            did_restart = False
            if need_restart:
                self._start_session()
                did_restart = True
            else:
                if need_resize:
                    if not self._resize_in_place(new_w, new_h, new_sc=new_sc):
                        self._start_session()
                        did_restart = True
                if (not did_restart) and board_changed:
                    self._switch_board_fast(new_board, direction=str(req.get("direction") or "forward"))

            self._last_step_ms = round((time.clock() - t_step0) * 1000.0, 2)
            fmt, dirty, rect, payload = self._render_frame(force_full=True, prefer_dl=use_dl)
            return self._meta_payload(fmt=fmt, dirty=dirty, rect=rect, include_static=True, include_sounds=True,
                                      extra={"reset_tex": bool(did_restart)}), payload

        if action == "resize":
            allow_resize = (self.res_preset == "auto") or bool(req.get("force")) or ("gui_scale" in req)
            if allow_resize and req.get("phys_w") and req.get("phys_h"):
                nw = max(640, min(2560, int(req["phys_w"])))
                nh = max(360, min(1440, int(req["phys_h"])))
                req_sc = req.get("gui_scale")
                new_sc = float(req_sc) if req_sc is not None else None
                sc_changed = (new_sc is not None and abs(new_sc - float(self.req_scale)) > 1e-3)
                if abs(nw - self.phys_w) >= 4 or abs(nh - self.phys_h) >= 4 or sc_changed:
                    if self._resize_in_place(nw, nh, new_sc=new_sc):
                        reset_tex = False
                    else:
                        self.phys_w = nw
                        self.phys_h = nh
                        self._start_session()
                        reset_tex = True
                    self._last_step_ms = round((time.clock() - t_step0) * 1000.0, 2)
                    fmt, dirty, rect, payload = self._render_frame(force_full=True, prefer_dl=use_dl)
                    return self._meta_payload(fmt=fmt, dirty=dirty, rect=rect, include_static=True,
                                              extra={"reset_tex": reset_tex}), payload
            self._last_step_ms = 0.0
            return self._meta_payload(fmt="dl" if use_dl else ("rgba" if self._fast_rgba_supported else "png"), dirty=0), ""

        if action == "reset":
            self._start_session()
            self._last_step_ms = round((time.clock() - t_step0) * 1000.0, 2)
            fmt, dirty, rect, payload = self._render_frame(force_full=True, prefer_dl=use_dl)
            return self._meta_payload(fmt=fmt, dirty=dirty, rect=rect, include_static=True, include_sounds=True,
                                      extra={"reset_tex": True}), payload

        if action == "clear_sounds":
            self._sound_history = []
            hl.clear_sounds()
            self._last_step_ms = 0.0
            return self._meta_payload(fmt="dl" if use_dl else "rgba", dirty=0, include_sounds=True), ""

        if action == "move":
            px = float(req.get("x", 0.0))
            py = float(req.get("y", 0.0))
            evs = hl.session.move_mouse(px, py)
            is_anim = self._is_animating()
            if evs or is_anim:
                now_w = time.clock()
                if is_anim and self._last_anim_wall > 0.0:
                    dt = min(0.05, max(0.002, now_w - self._last_anim_wall))
                else:
                    dt = 1.0 / 60.0
                hl.step_frames(1, dt=dt)
                self._last_anim_wall = now_w if self._is_animating() else 0.0
            else:
                self._last_anim_wall = 0.0
            new_snd = self._collect_new_sounds()
            self._last_step_ms = round((time.clock() - t_step0) * 1000.0, 2)
            fmt, dirty, rect, payload = self._render_frame(force_full=force_full, prefer_dl=use_dl)
            return self._meta_payload(fmt=fmt, dirty=dirty, rect=rect, new_sounds=new_snd), payload

        if action == "down":
            px = float(req.get("x", 0.0))
            py = float(req.get("y", 0.0))
            btn = int(req.get("button", 0))
            hl.session.move_mouse(px, py)
            hl.session.mouse_down(px, py, button=btn)
            hl.step_frames(1)
            self._last_anim_wall = time.clock() if self._is_animating() else 0.0
            new_snd = self._collect_new_sounds()
            self._last_step_ms = round((time.clock() - t_step0) * 1000.0, 2)
            fmt, dirty, rect, payload = self._render_frame(force_full=force_full, prefer_dl=use_dl)
            return self._meta_payload(fmt=fmt, dirty=dirty, rect=rect, new_sounds=new_snd), payload

        if action == "up":
            px = float(req.get("x", 0.0))
            py = float(req.get("y", 0.0))
            btn = int(req.get("button", 0))
            hl.session.move_mouse(px, py)
            hl.session.mouse_up(px, py, button=btn)
            hl.step_frames(1)
            self._last_anim_wall = time.clock() if self._is_animating() else 0.0
            new_snd = self._collect_new_sounds()
            self._last_step_ms = round((time.clock() - t_step0) * 1000.0, 2)
            fmt, dirty, rect, payload = self._render_frame(force_full=force_full, prefer_dl=use_dl)
            return self._meta_payload(fmt=fmt, dirty=dirty, rect=rect, new_sounds=new_snd), payload

        if action == "wheel":
            try:
                from oreui.core._page_cache import has_pending_page_cache_prewarm
                if has_pending_page_cache_prewarm(min_priority=2):
                    self.step_idle_prewarm(1)
            except Exception:
                pass
            px = float(req.get("x", 0.0))
            py = float(req.get("y", 0.0))
            dy = float(req.get("delta_y", 0.0))
            hl.session.move_mouse(px, py)
            hl.session.wheel(px, py, dy)
            hl.step_frames(1)
            self._last_anim_wall = time.clock() if self._is_animating() else 0.0
            new_snd = self._collect_new_sounds()
            self._last_step_ms = round((time.clock() - t_step0) * 1000.0, 2)
            fmt, dirty, rect, payload = self._render_frame(force_full=force_full, prefer_dl=use_dl)
            return self._meta_payload(fmt=fmt, dirty=dirty, rect=rect, new_sounds=new_snd), payload

        if action == "key":
            code = int(req.get("vk") if "vk" in req else req.get("key_code", 0))
            is_down = bool(req.get("down") if "down" in req else req.get("is_down", True))
            txt = req.get("text")
            if isinstance(txt, unicode):
                txt = txt.encode("utf-8")
            hl.session.key_press(code, is_down, text=txt)
            hl.step_frames(1)
            self._last_anim_wall = time.clock() if self._is_animating() else 0.0
            new_snd = self._collect_new_sounds()
            if req.get("sync_clipboard") and hasattr(hl.session, "get_clipboard"):
                extra["clipboard"] = hl.session.get_clipboard()
            self._last_step_ms = round((time.clock() - t_step0) * 1000.0, 2)
            fmt, dirty, rect, payload = self._render_frame(force_full=force_full, prefer_dl=use_dl)
            return self._meta_payload(
                fmt=fmt, dirty=dirty, rect=rect, new_sounds=new_snd, extra=extra or None
            ), payload

        if action == "paste":
            txt = req.get("text")
            if txt is None:
                txt = ""
            if isinstance(txt, unicode):
                txt = txt.encode("utf-8")
            if hasattr(hl.session, "set_clipboard"):
                hl.session.set_clipboard(txt)
            if txt:
                hl.session.key_press(0, True, text=txt)
            hl.step_frames(1)
            self._last_anim_wall = time.clock() if self._is_animating() else 0.0
            new_snd = self._collect_new_sounds()
            self._last_step_ms = round((time.clock() - t_step0) * 1000.0, 2)
            fmt, dirty, rect, payload = self._render_frame(force_full=force_full, prefer_dl=use_dl)
            return self._meta_payload(fmt=fmt, dirty=dirty, rect=rect, new_sounds=new_snd), payload

        if action == "tick":
            frames = max(1, min(10, int(req.get("frames", 1))))
            dt = float(req.get("dt", 1.0 / 60.0))
            hl.step_frames(frames, dt=dt)
            now_t = time.clock()
            if (
                self.has_pending_prewarm()
                and (not self._is_transition_animating())
                and (now_t - self._last_user_wall) >= 0.120
                and (now_t - self._last_prewarm_wall) >= 0.030
            ):
                self.step_idle_prewarm(1)
            self._last_anim_wall = time.clock() if self._is_animating() else 0.0
            new_snd = self._collect_new_sounds()
            self._last_step_ms = round((time.clock() - t_step0) * 1000.0, 2)
            fmt, dirty, rect, payload = self._render_frame(force_full=force_full, prefer_dl=use_dl)
            return self._meta_payload(fmt=fmt, dirty=dirty, rect=rect, new_sounds=new_snd), payload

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
            self._last_step_ms = round((time.clock() - t_step0) * 1000.0, 2)
            return self._meta_payload(fmt="dl" if use_dl else "rgba", dirty=0, extra=extra), ""

        return {"ok": False, "error": "Unknown action: %s" % action}, ""


# ---------------------------------------------------------------------------
# Pure Python 2.7 stdlib RFC 6455 WebSocket Frame Reader / Writer
# ---------------------------------------------------------------------------

def _recv_exact(sock, n):
    chunks = []
    got = 0
    while got < n:
        part = sock.recv(n - got)
        if not part:
            return None
        chunks.append(part)
        got += len(part)
    return "".join(chunks)


def _ws_read_frame(sock):
    hdr = _recv_exact(sock, 2)
    if hdr is None:
        return None, None
    b0, b1 = ord(hdr[0]), ord(hdr[1])
    opcode = b0 & 0x0F
    masked = bool(b1 & 0x80)
    plen = b1 & 0x7F
    if plen == 126:
        ext = _recv_exact(sock, 2)
        if ext is None:
            return None, None
        plen = struct.unpack(">H", ext)[0]
    elif plen == 127:
        ext = _recv_exact(sock, 8)
        if ext is None:
            return None, None
        plen = struct.unpack(">Q", ext)[0]
    mask_key = None
    if masked:
        mask_key = _recv_exact(sock, 4)
        if mask_key is None:
            return None, None
    payload = _recv_exact(sock, plen) if plen > 0 else ""
    if payload is None:
        return None, None
    if masked and plen > 0:
        mk = (ord(mask_key[0]), ord(mask_key[1]), ord(mask_key[2]), ord(mask_key[3]))
        ba = bytearray(payload)
        for i in range(plen):
            ba[i] ^= mk[i & 3]
        payload = bytes(ba)
    return opcode, payload


def _ws_send_frame(sock, opcode, chunks):
    total = sum(len(c) for c in chunks)
    b0 = 0x80 | (opcode & 0x0F)
    if total < 126:
        hdr = struct.pack(">BB", b0, total)
    elif total < 65536:
        hdr = struct.pack(">BBH", b0, 126, total)
    else:
        hdr = struct.pack(">BBQ", b0, 127, total)
    sock.sendall(hdr)
    for c in chunks:
        if c:
            sock.sendall(c)


INDEX_HTML = r"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8" />
<title>Ore UI 无头实时预览 · WebGL2 GPU + Binary WebSocket (200+ FPS)</title>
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
  .stat { color: #8fe87e; font-size: 11.5px; font-family: Consolas, monospace; white-space: nowrap; }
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
    <span class="badge">ORE UI GPU 实时内核</span>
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
    <span class="stat" id="statInfo">连接 WebGL2 + WebSocket...</span>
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
          <span>GPU 引擎性能 (零游戏进程)</span>
          <span id="coordInfo" style="color:#9aa0a8;font-weight:400;">-</span>
        </div>
        <div class="side-body" style="flex:0 0 auto;">
          <div class="kv"><span class="k">渲染管线</span><span id="metaProto">-</span></div>
          <div class="kv"><span class="k">画布 / 缩放</span><span id="metaRes">-</span></div>
          <div class="kv"><span class="k">布局模式</span><span id="metaLayout">-</span></div>
          <div class="kv"><span class="k">帧耗时 / FPS</span><span id="metaMs">-</span></div>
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
  var urlParams = (typeof URLSearchParams !== "undefined") ? new URLSearchParams(window.location.search || "") : null;
  var readbackMode = !!(urlParams && urlParams.get("readback") === "1");
  var gl = canvas.getContext("webgl2", {
    alpha: false, antialias: false, depth: false, stencil: false,
    preserveDrawingBuffer: readbackMode, powerPreference: "high-performance"
  });
  var useWebGL2 = !!gl;
  var ctx2d = useWebGL2 ? null : canvas.getContext("2d", { alpha: false });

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

  // =========================================================================
  // WebGL2 High-Speed Batched 2D Quad Renderer (MUDL v2 + StaticAtlas + TEXB)
  // =========================================================================
  var glProg = null, glVao = null, glVbo = null, glLocRes = null, glLocTex = null;
  var glSamplers = [];
  var texCache = {};       // tex_id -> { tex, gen, w, h }
  var texPending = {};     // tex_id -> gen currently fetching (HTTP fallback only)
  var texRedrawRaf = 0;
  var vertCapQuads = 4096;
  var vertBuf = new Float32Array(vertCapQuads * 6 * 9);
  var lastMudlBuf = null;
  var lastBgRgba = [24, 25, 27, 255];
  var lastFrameDraws = 0;
  var bundledTexTotal = 0;
  var httpTexFetches = 0;

  function initWebGL2() {
    if (!gl) return;
    var vsSrc = "#version 300 es\n" +
      "precision highp float;\n" +
      "layout(location=0) in vec2 a_pos;\n" +
      "layout(location=1) in vec2 a_uv;\n" +
      "layout(location=2) in vec4 a_col;\n" +
      "layout(location=3) in float a_flags;\n" +
      "uniform vec2 u_res;\n" +
      "out vec2 v_uv;\n" +
      "out vec4 v_col;\n" +
      "out float v_flags;\n" +
      "void main() {\n" +
      "  vec2 ndc = vec2((a_pos.x / u_res.x) * 2.0 - 1.0, 1.0 - (a_pos.y / u_res.y) * 2.0);\n" +
      "  gl_Position = vec4(ndc, 0.0, 1.0);\n" +
      "  v_uv = a_uv;\n" +
      "  v_col = a_col;\n" +
      "  v_flags = a_flags;\n" +
      "}\n";
    var fsSrc = "#version 300 es\n" +
      "precision highp float;\n" +
      "uniform sampler2D u_tex;\n" +
      "in vec2 v_uv;\n" +
      "in vec4 v_col;\n" +
      "in float v_flags;\n" +
      "out vec4 outColor;\n" +
      "void main() {\n" +
      "  int fl = int(v_flags + 0.5);\n" +
      "  vec4 t;\n" +
      "  if ((fl & 8) != 0) {\n" +
      "    t = vec4(1.0);\n" +
      "  } else if ((fl & 1) == 0) {\n" +
      "    ivec2 tsz = textureSize(u_tex, 0);\n" +
      "    ivec2 it = ivec2(floor(v_uv * vec2(tsz) + 1e-4));\n" +
      "    if ((fl & 4) != 0) {\n" +
      "      it = ((it % tsz) + tsz) % tsz;\n" +
      "    } else {\n" +
      "      it = clamp(it, ivec2(0), tsz - ivec2(1));\n" +
      "    }\n" +
      "    t = texelFetch(u_tex, it, 0);\n" +
      "  } else {\n" +
      "    t = texture(u_tex, v_uv);\n" +
      "  }\n" +
      "  vec4 c = t * v_col;\n" +
      "  if ((fl & 2) != 0) {\n" +
      "    float g = dot(c.rgb, vec3(0.3, 0.59, 0.11));\n" +
      "    c.rgb = vec3(g);\n" +
      "  }\n" +
      "  outColor = c;\n" +
      "}\n";

    function compile(type, src) {
      var sh = gl.createShader(type);
      gl.shaderSource(sh, src);
      gl.compileShader(sh);
      if (!gl.getShaderParameter(sh, gl.COMPILE_STATUS)) {
        console.error(gl.getShaderInfoLog(sh));
        return null;
      }
      return sh;
    }
    var vs = compile(gl.VERTEX_SHADER, vsSrc);
    var fs = compile(gl.FRAGMENT_SHADER, fsSrc);
    glProg = gl.createProgram();
    gl.attachShader(glProg, vs);
    gl.attachShader(glProg, fs);
    gl.linkProgram(glProg);
    glLocRes = gl.getUniformLocation(glProg, "u_res");
    glLocTex = gl.getUniformLocation(glProg, "u_tex");

    glVao = gl.createVertexArray();
    gl.bindVertexArray(glVao);
    glVbo = gl.createBuffer();
    gl.bindBuffer(gl.ARRAY_BUFFER, glVbo);
    gl.bufferData(gl.ARRAY_BUFFER, vertBuf.byteLength, gl.DYNAMIC_DRAW);
    var stride = 9 * 4;
    gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, stride, 0);
    gl.enableVertexAttribArray(1); gl.vertexAttribPointer(1, 2, gl.FLOAT, false, stride, 8);
    gl.enableVertexAttribArray(2); gl.vertexAttribPointer(2, 4, gl.FLOAT, false, stride, 16);
    gl.enableVertexAttribArray(3); gl.vertexAttribPointer(3, 1, gl.FLOAT, false, stride, 32);

    // 4 pre-built WebGL2 samplers: bit0=bilinear, bit2=repeat -> idx = (bilinear?1:0) | (repeat?2:0)
    for (var s = 0; s < 4; s++) {
      var samp = gl.createSampler();
      var filt = (s & 1) ? gl.LINEAR : gl.NEAREST;
      var wrap = (s & 2) ? gl.REPEAT : gl.CLAMP_TO_EDGE;
      gl.samplerParameteri(samp, gl.TEXTURE_MIN_FILTER, filt);
      gl.samplerParameteri(samp, gl.TEXTURE_MAG_FILTER, filt);
      gl.samplerParameteri(samp, gl.TEXTURE_WRAP_S, wrap);
      gl.samplerParameteri(samp, gl.TEXTURE_WRAP_T, wrap);
      glSamplers.push(samp);
    }

    // tex_id = 0: permanent 1x1 opaque white texture
    var whiteTex = gl.createTexture();
    gl.bindTexture(gl.TEXTURE_2D, whiteTex);
    gl.pixelStorei(gl.UNPACK_ALIGNMENT, 1);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, 1, 1, 0, gl.RGBA, gl.UNSIGNED_BYTE, new Uint8Array([255, 255, 255, 255]));
    texCache[0] = { tex: whiteTex, gen: 1, w: 1, h: 1 };

    gl.enable(gl.BLEND);
    gl.blendFuncSeparate(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA, gl.ONE, gl.ONE_MINUS_SRC_ALPHA);
  }

  function resetGpuTextures() {
    if (!gl) return;
    for (var k in texCache) {
      if (k !== "0" && texCache[k] && texCache[k].tex) {
        gl.deleteTexture(texCache[k].tex);
        delete texCache[k];
      }
    }
    texPending = {};
  }

  function uploadGpuTexture(tid, w, h, gen, pixels) {
    if (!gl || w <= 0 || h <= 0) return null;
    var t = (texCache[tid] && texCache[tid].tex) ? texCache[tid].tex : gl.createTexture();
    gl.bindTexture(gl.TEXTURE_2D, t);
    gl.pixelStorei(gl.UNPACK_ALIGNMENT, 1);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, w, h, 0, gl.RGBA, gl.UNSIGNED_BYTE, pixels);
    texCache[tid] = { tex: t, gen: gen, w: w, h: h };
    delete texPending[tid];
    return t;
  }

  function uploadGpuTextureSub(tid, yOff, w, subH, gen, pixels) {
    var ent = texCache[tid];
    if (!gl || !ent || !ent.tex) return null;
    if (subH > 0 && pixels && pixels.byteLength >= w * subH * 4) {
      gl.bindTexture(gl.TEXTURE_2D, ent.tex);
      gl.pixelStorei(gl.UNPACK_ALIGNMENT, 1);
      gl.texSubImage2D(gl.TEXTURE_2D, 0, 0, yOff, w, subH, gl.RGBA, gl.UNSIGNED_BYTE, pixels);
    }
    ent.gen = gen;
    delete texPending[tid];
    return ent.tex;
  }

  function unpackTexBundle(buf, startOff, byteLen) {
    if (!gl || byteLen < 4) return 0;
    var dv = new DataView(buf, startOff, byteLen);
    var count = dv.getUint32(0, true);
    var pos = 4;
    var uploaded = 0;
    for (var i = 0; i < count; i++) {
      if (pos + 20 > byteLen) break;
      var tid = dv.getUint16(pos, true);
      var pad = dv.getUint16(pos + 2, true);
      var w = dv.getUint32(pos + 4, true);
      var h = dv.getUint32(pos + 8, true);
      var gen = dv.getUint32(pos + 12, true);
      var rgbaLen = dv.getUint32(pos + 16, true);
      pos += 20;
      if (pos + rgbaLen > byteLen) break;
      var pixels = rgbaLen > 0 ? new Uint8Array(buf, startOff + pos, rgbaLen) : null;
      pos += rgbaLen;
      if ((pad & 0x8000) !== 0) {
        var yOff = pad & 0x7FFF;
        uploadGpuTextureSub(tid, yOff, w, h, gen, pixels);
        uploaded++;
      } else if (pixels && w * h * 4 <= rgbaLen) {
        uploadGpuTexture(tid, w, h, gen, pixels);
        uploaded++;
      }
    }
    return uploaded;
  }

  function scheduleTexRedraw() {
    if (!lastMudlBuf || texRedrawRaf) return;
    texRedrawRaf = requestAnimationFrame(function() {
      texRedrawRaf = 0;
      if (lastMudlBuf) lastGpuMs = renderMudl(lastMudlBuf, lastBgRgba);
    });
  }

  function ensureTexture(tid, wantGen) {
    if (tid === 0) return texCache[0].tex;
    var ent = texCache[tid];
    if (ent && (tid >= 3 || ent.gen >= wantGen)) {
      return ent.tex;
    }
    if (texPending[tid] === wantGen) {
      return ent ? ent.tex : null;
    }
    texPending[tid] = wantGen;
    httpTexFetches++;
    var url = "/api/tex/" + tid + (tid <= 2 ? ("?g=" + wantGen) : "");
    fetch(url).then(function(r) {
      if (!r.ok) throw new Error("HTTP " + r.status);
      return r.arrayBuffer();
    }).then(function(ab) {
      if (ab.byteLength < 12) return;
      var dv = new DataView(ab);
      var w = dv.getUint32(0, true);
      var h = dv.getUint32(4, true);
      var gen = dv.getUint32(8, true);
      var pixels = new Uint8Array(ab, 12, w * h * 4);
      uploadGpuTexture(tid, w, h, gen, pixels);
      scheduleTexRedraw();
    }).catch(function() {
      if (texPending[tid] === wantGen) delete texPending[tid];
    });
    return ent ? ent.tex : null;
  }

  var runs = [];
  function renderMudl(buf, bgRgba) {
    if (!gl || !buf || buf.byteLength < 24) return 0;
    var t0 = performance.now();
    var dv = new DataView(buf);
    var ver = dv.getUint32(4, true);
    var fbW = dv.getUint32(8, true);
    var fbH = dv.getUint32(12, true);
    var qCount = dv.getUint32(16, true);
    var glyphAtlasGen = dv.getUint32(20, true);
    var staticAtlasGen = (ver >= 2 && buf.byteLength >= 28) ? dv.getUint32(24, true) : 0;
    var off = (ver >= 2) ? 28 : 24;

    if (canvas.width !== fbW || canvas.height !== fbH) {
      canvas.width = fbW;
      canvas.height = fbH;
    }
    if (qCount > vertCapQuads) {
      while (vertCapQuads < qCount) vertCapQuads *= 2;
      vertBuf = new Float32Array(vertCapQuads * 6 * 9);
      gl.bindBuffer(gl.ARRAY_BUFFER, glVbo);
      gl.bufferData(gl.ARRAY_BUFFER, vertBuf.byteLength, gl.DYNAMIC_DRAW);
    }

    runs.length = 0;
    var vOff = 0;
    var vCount = 0;
    var curTex = -1, curSamp = -1, curCx0 = -9999, curCy0 = -9999, curCx1 = -9999, curCy1 = -9999;
    var curRunStart = 0;
    var inv255 = 1.0 / 255.0;

    for (var i = 0; i < qCount; i++) {
      var x0 = dv.getFloat32(off, true);
      var y0 = dv.getFloat32(off + 4, true);
      var x1 = dv.getFloat32(off + 8, true);
      var y1 = dv.getFloat32(off + 12, true);
      var u0 = dv.getFloat32(off + 16, true);
      var v0 = dv.getFloat32(off + 20, true);
      var u1 = dv.getFloat32(off + 24, true);
      var v1 = dv.getFloat32(off + 28, true);
      var cx0 = dv.getInt16(off + 32, true);
      var cy0 = dv.getInt16(off + 34, true);
      var cx1 = dv.getInt16(off + 36, true);
      var cy1 = dv.getInt16(off + 38, true);
      var rgba = dv.getUint32(off + 40, true);
      var tid = dv.getUint16(off + 44, true);
      var flags = dv.getUint16(off + 46, true);
      off += 48;

      var wantGen = (tid === 1) ? glyphAtlasGen : ((tid === 2) ? staticAtlasGen : 1);
      var glTex = ensureTexture(tid, wantGen);
      if (!glTex) continue;

      // Solid-color quads (tid===0) bypass texture fetch in fragment shader via flag bit 3 (8),
      // and NEAREST quads ((flags & 1)===0) use exact texelFetch in shader -> never break
      // texture or NEAREST/LINEAR sampler batches!
      var effTex = (tid === 0) ? (curTex >= 0 ? curTex : 0) : tid;
      var effSamp = (tid === 0 || (flags & 1) === 0)
        ? (curSamp >= 0 ? curSamp : 1)
        : (1 | ((flags & 4) ? 2 : 0));

      // Unclipped scissor coalescing: if the quad is strictly inside BOTH its own scissor
      // and the active batch scissor, keeping the active scissor is 100% bit-identical.
      var effCx0 = cx0, effCy0 = cy0, effCx1 = cx1, effCy1 = cy1;
      if (curTex >= 0 && (cx0 !== curCx0 || cy0 !== curCy0 || cx1 !== curCx1 || cy1 !== curCy1)) {
        var qx0 = Math.ceil(x0 - 0.5);
        var qy0 = Math.ceil(y0 - 0.5);
        var qx1 = Math.ceil(x1 - 0.5);
        var qy1 = Math.ceil(y1 - 0.5);
        if (cx0 <= qx0 && cy0 <= qy0 && cx1 >= qx1 && cy1 >= qy1 &&
            curCx0 <= qx0 && curCy0 <= qy0 && curCx1 >= qx1 && curCy1 >= qy1) {
          effCx0 = curCx0; effCy0 = curCy0; effCx1 = curCx1; effCy1 = curCy1;
        }
      }

      if (effTex !== curTex || effSamp !== curSamp || effCx0 !== curCx0 || effCy0 !== curCy0 || effCx1 !== curCx1 || effCy1 !== curCy1) {
        if (vCount > curRunStart) {
          runs.push(curRunStart, vCount - curRunStart, curTex, curSamp, curCx0, curCy0, curCx1, curCy1);
        }
        curRunStart = vCount;
        curTex = effTex; curSamp = effSamp;
        curCx0 = effCx0; curCy0 = effCy0; curCx1 = effCx1; curCy1 = effCy1;
      }

      var r = (rgba & 0xFF) * inv255;
      var g = ((rgba >>> 8) & 0xFF) * inv255;
      var b = ((rgba >>> 16) & 0xFF) * inv255;
      var a = ((rgba >>> 24) & 0xFF) * inv255;
      var fl = (tid === 0) ? (flags | 8) : flags;

      // Triangle 1: (x0,y0), (x1,y0), (x0,y1)
      vertBuf[vOff++] = x0; vertBuf[vOff++] = y0; vertBuf[vOff++] = u0; vertBuf[vOff++] = v0;
      vertBuf[vOff++] = r;  vertBuf[vOff++] = g;  vertBuf[vOff++] = b;  vertBuf[vOff++] = a; vertBuf[vOff++] = fl;
      vertBuf[vOff++] = x1; vertBuf[vOff++] = y0; vertBuf[vOff++] = u1; vertBuf[vOff++] = v0;
      vertBuf[vOff++] = r;  vertBuf[vOff++] = g;  vertBuf[vOff++] = b;  vertBuf[vOff++] = a; vertBuf[vOff++] = fl;
      vertBuf[vOff++] = x0; vertBuf[vOff++] = y1; vertBuf[vOff++] = u0; vertBuf[vOff++] = v1;
      vertBuf[vOff++] = r;  vertBuf[vOff++] = g;  vertBuf[vOff++] = b;  vertBuf[vOff++] = a; vertBuf[vOff++] = fl;
      // Triangle 2: (x1,y0), (x1,y1), (x0,y1)
      vertBuf[vOff++] = x1; vertBuf[vOff++] = y0; vertBuf[vOff++] = u1; vertBuf[vOff++] = v0;
      vertBuf[vOff++] = r;  vertBuf[vOff++] = g;  vertBuf[vOff++] = b;  vertBuf[vOff++] = a; vertBuf[vOff++] = fl;
      vertBuf[vOff++] = x1; vertBuf[vOff++] = y1; vertBuf[vOff++] = u1; vertBuf[vOff++] = v1;
      vertBuf[vOff++] = r;  vertBuf[vOff++] = g;  vertBuf[vOff++] = b;  vertBuf[vOff++] = a; vertBuf[vOff++] = fl;
      vertBuf[vOff++] = x0; vertBuf[vOff++] = y1; vertBuf[vOff++] = u0; vertBuf[vOff++] = v1;
      vertBuf[vOff++] = r;  vertBuf[vOff++] = g;  vertBuf[vOff++] = b;  vertBuf[vOff++] = a; vertBuf[vOff++] = fl;
      vCount += 6;
    }
    if (vCount > curRunStart) {
      runs.push(curRunStart, vCount - curRunStart, curTex, curSamp, curCx0, curCy0, curCx1, curCy1);
    }

    gl.viewport(0, 0, fbW, fbH);
    gl.disable(gl.SCISSOR_TEST);
    gl.clearColor(bgRgba[0] * inv255, bgRgba[1] * inv255, bgRgba[2] * inv255, 1.0);
    gl.clear(gl.COLOR_BUFFER_BIT);

    var drawCalls = 0;
    if (vCount > 0) {
      gl.useProgram(glProg);
      gl.uniform2f(glLocRes, fbW, fbH);
      gl.uniform1i(glLocTex, 0);
      gl.bindVertexArray(glVao);
      gl.bindBuffer(gl.ARRAY_BUFFER, glVbo);
      gl.bufferSubData(gl.ARRAY_BUFFER, 0, vertBuf.subarray(0, vOff));
      gl.activeTexture(gl.TEXTURE0);
      gl.enable(gl.SCISSOR_TEST);

      for (var ri = 0; ri < runs.length; ri += 8) {
        var rStart = runs[ri];
        var rCnt = runs[ri + 1];
        var rTid = runs[ri + 2];
        var rSamp = runs[ri + 3];
        var sx0 = runs[ri + 4], sy0 = runs[ri + 5], sx1 = runs[ri + 6], sy1 = runs[ri + 7];
        var sw = sx1 - sx0, sh = sy1 - sy0;
        if (sw <= 0 || sh <= 0) continue;
        gl.scissor(sx0, fbH - sy1, sw, sh);
        gl.bindTexture(gl.TEXTURE_2D, texCache[rTid].tex);
        gl.bindSampler(0, glSamplers[rSamp]);
        gl.drawArrays(gl.TRIANGLES, rStart, rCnt);
        drawCalls++;
      }
      gl.disable(gl.SCISSOR_TEST);
    }
    lastFrameDraws = drawCalls;
    return performance.now() - t0;
  }

  if (useWebGL2) initWebGL2();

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
    boards: [],
    res_presets: [],
    seq: 0
  };
  var fitMode = true;
  var displaySized = false;
  var inspectMode = false;
  var inFlight = false;
  var sendStartedAt = 0;
  var actionQueue = [];
  var pendingMove = null;
  var pendingWheel = null;
  var textDecoder = new TextDecoder("utf-8");
  var isComposing = false;
  var isPointerDown = false;
  var animRafId = 0;
  var lastTickAt = 0;
  var resizeTimer = null;
  var lastGpuMs = 0;
  var lastRttMs = 0;
  var ws = null;
  var wsReady = false;
  var wsConnecting = false;
  var wsConnectFallbackTimer = 0;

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

  function drawRgba2d(buf, byteOffset, rx, ry, rw, rh) {
    if (!ctx2d) return;
    var need = rw * rh * 4;
    if (rw > 0 && rh > 0 && buf.byteLength >= byteOffset + need) {
      var view = new Uint8ClampedArray(buf, byteOffset, need);
      ctx2d.putImageData(new ImageData(view, rw, rh), rx, ry);
    }
  }

  function applyBinaryFrame(data, buf, jsonEnd) {
    if (data.reset_tex) resetGpuTextures();
    if (data.bg_rgba) lastBgRgba = data.bg_rgba;
    var payloadOff = jsonEnd;
    if (data.has_tex_bundle && buf.byteLength >= payloadOff + 4) {
      var tbLen = new DataView(buf, payloadOff, 4).getUint32(0, false);
      payloadOff += 4;
      if (tbLen >= 4 && buf.byteLength >= payloadOff + tbLen) {
        bundledTexTotal += unpackTexBundle(buf, payloadOff, tbLen);
      }
      payloadOff += tbLen;
    }
    if (data.format === "dl" && useWebGL2) {
      if (data.dirty > 0 && buf.byteLength > payloadOff) {
        lastMudlBuf = buf.slice(payloadOff);
        lastGpuMs = renderMudl(lastMudlBuf, lastBgRgba);
      } else {
        lastGpuMs = 0;
      }
      return;
    }
    if (data.dirty === 0 || !ctx2d) return;
    if (data.format === "tiles") {
      if (buf.byteLength < payloadOff + 4) return;
      var tdv = new DataView(buf, payloadOff);
      var tileCount = tdv.getUint32(0, false);
      var off = payloadOff + 4;
      for (var ti = 0; ti < tileCount; ti++) {
        if (off + 8 > buf.byteLength) break;
        var hdv = new DataView(buf, off, 8);
        var tx = hdv.getUint16(0, false), ty = hdv.getUint16(2, false);
        var tw = hdv.getUint16(4, false), th = hdv.getUint16(6, false);
        off += 8;
        drawRgba2d(buf, off, tx, ty, tw, th);
        off += tw * th * 4;
      }
      return;
    }
    var rect = data.rect || [0, 0, data.width, data.height];
    drawRgba2d(buf, payloadOff, rect[0], rect[1], rect[2], rect[3]);
  }

  function syncToolbar(data) {
    var boardsChanged = data.boards && (state.boards.length !== data.boards.length);
    var resChanged = data.res_presets && (state.res_presets.length !== data.res_presets.length);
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
    state.seq = data.seq;
    if (data.boards) state.boards = data.boards;
    if (data.res_presets) state.res_presets = data.res_presets;

    if (boardsChanged) {
      selBoard.innerHTML = "";
      state.boards.forEach(function(b) {
        var opt = document.createElement("option");
        opt.value = b.id; opt.textContent = b.label;
        selBoard.appendChild(opt);
      });
    }
    selBoard.value = state.board;

    if (resChanged) {
      selRes.innerHTML = "";
      state.res_presets.forEach(function(r) {
        var opt = document.createElement("option");
        opt.value = r.id; opt.textContent = r.label;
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
    var totalMs = Math.max(0.1, lastRttMs + lastGpuMs);
    var capFps = Math.min(999, Math.round(1000.0 / totalMs));
    var kb = Math.round((data.bytes || 0) / 102.4) / 10;
    var proto = (wsReady ? "WS" : "HTTP") + " + " + (data.format === "dl" ? "WebGL2 GPU" : "Canvas2D");
    var qInfo = data.format === "dl" ? (data.quad_count + "q " + lastFrameDraws + "dc " + kb + "KB") : (kb + "KB");

    metaProto.textContent = proto;
    metaRes.textContent = state.width + "x" + state.height + " @" + state.gui_scale + "x (" + lw + "x" + lh + ")";
    metaLayout.textContent = state.layout_mode === "wide" ? "宽屏浮动双卡 (>=640)" : "紧凑贴边 (<640)";
    metaMs.textContent = totalMs.toFixed(1) + "ms (~" + capFps + " FPS) | " + qInfo;
    statInfo.textContent = proto + " | " + state.width + "x" + state.height + " @" + state.gui_scale + "x | " +
      totalMs.toFixed(1) + "ms (~" + capFps + " FPS) | " + qInfo;

    window.__oreViewerStats = {
      seq: state.seq,
      board: state.board,
      res: state.res,
      width: state.width,
      height: state.height,
      gui_scale: state.gui_scale,
      animating: !!data.animating,
      inFlight: inFlight,
      wsReady: wsReady,
      lastGpuMs: lastGpuMs,
      lastRttMs: lastRttMs,
      lastFrameDraws: lastFrameDraws,
      quadCount: data.quad_count || 0,
      glyphAtlasGen: data.glyph_atlas_gen || 0,
      staticAtlasGen: data.static_atlas_gen || 0,
      bundledTexTotal: bundledTexTotal,
      httpTexFetches: httpTexFetches,
      readbackMode: readbackMode
    };

    if (!displaySized || sizeChanged || canvas.width !== state.width || canvas.height !== state.height) {
      displaySized = true;
      updateCanvasDisplaySize();
    }
    if (data.new_sounds && data.new_sounds.length) {
      data.new_sounds.forEach(function(s) { playOneSound(s.url, s.volume, s.pitch); });
    }
    if (data.sounds) {
      renderSounds(data.sounds, (data.new_sounds || []).length);
    }
    if (typeof data.clipboard === "string" && navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(data.clipboard).catch(function() {});
    }
    if (typeof data.animating === "boolean") state.animating = data.animating;
    if (data.explain) renderExplain(data.explain);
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

  function handleResponseBuffer(buf) {
    inFlight = false;
    lastRttMs = performance.now() - sendStartedAt;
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
      applyBinaryFrame(data, buf, jsonEnd);
      syncToolbar(data);
    }
    pumpQueue();
  }

  function connectWs() {
    var proto = (location.protocol === "https:") ? "wss://" : "ws://";
    wsConnecting = true;
    clearTimeout(wsConnectFallbackTimer);
    wsConnectFallbackTimer = setTimeout(function() {
      if (!wsReady) {
        wsConnecting = false;
        pumpQueue();
      }
    }, 1200);
    try {
      ws = new WebSocket(proto + location.host + "/ws");
      ws.binaryType = "arraybuffer";
      ws.onopen = function() {
        clearTimeout(wsConnectFallbackTimer);
        wsConnecting = false;
        wsReady = true;
        pumpQueue();
      };
      ws.onmessage = function(ev) {
        if (ev.data instanceof ArrayBuffer) {
          handleResponseBuffer(ev.data);
        }
      };
      ws.onclose = function() {
        clearTimeout(wsConnectFallbackTimer);
        wsConnecting = false;
        wsReady = false;
        inFlight = false;
        setTimeout(connectWs, 500);
      };
      ws.onerror = function() {
        clearTimeout(wsConnectFallbackTimer);
        wsConnecting = false;
        wsReady = false;
        pumpQueue();
      };
    } catch (e) {
      clearTimeout(wsConnectFallbackTimer);
      wsConnecting = false;
      wsReady = false;
    }
  }

  function pumpQueue() {
    if (inFlight) return;
    if (wsConnecting && !wsReady) return;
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
    if (useWebGL2) next.prefer_dl = true;

    inFlight = true;
    if (window.__oreViewerStats) window.__oreViewerStats.inFlight = true;
    sendStartedAt = performance.now();
    if (wsReady && ws && ws.readyState === 1) {
      ws.send(JSON.stringify(next));
      return;
    }
    // HTTP fallback if WS is reconnecting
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
    }).then(handleResponseBuffer).catch(function(err) {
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

  // Uncapped native-refresh-rate rAF loop (supports 144Hz / 165Hz / 240Hz displays smoothly!)
  function animStep(ts) {
    animRafId = 0;
    if (!state.animations || !state.animating) return;
    if (!inFlight && actionQueue.length === 0 && pendingWheel === null && pendingMove === null) {
      var elapsed = ts - lastTickAt;
      if (elapsed >= 2.0) {
        var dtSec = Math.min(0.05, Math.max(0.002, elapsed / 1000.0));
        lastTickAt = ts;
        enqueue({ action: "tick", frames: 1, dt: dtSec });
      }
    }
    animRafId = requestAnimationFrame(animStep);
  }

  function ensureAnimLoop() {
    if (state.animations && state.animating && !animRafId) {
      if (lastTickAt <= 0 || (performance.now() - lastTickAt) > 120) {
        lastTickAt = performance.now() - 8;
      }
      animRafId = requestAnimationFrame(animStep);
    } else if ((!state.animations || !state.animating) && animRafId) {
      cancelAnimationFrame(animRafId);
      animRafId = 0;
    }
  }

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

  var VK_KEY_MAP = {
    "Backspace": 8,
    "Tab": 9,
    "Enter": 13,
    "Shift": 16,
    "Control": 17,
    "Alt": 18,
    "Escape": 27,
    "Esc": 27,
    " ": 32,
    "Spacebar": 32,
    "PageUp": 33,
    "PageDown": 34,
    "End": 35,
    "Home": 36,
    "ArrowLeft": 37,
    "Left": 37,
    "ArrowUp": 38,
    "Up": 38,
    "ArrowRight": 39,
    "Right": 39,
    "ArrowDown": 40,
    "Down": 40,
    "Delete": 46,
    "Del": 46
  };
  var NAV_CONTROL_VKS = {
    8: 1, 9: 1, 13: 1, 27: 1, 33: 1, 34: 1, 35: 1, 36: 1,
    37: 1, 38: 1, 39: 1, 40: 1, 46: 1
  };
  var heldModifiers = { 16: false, 17: false, 18: false };
  var lastPrintableVk = 0;

  function isToolbarInput(el) {
    if (!el || el === imeProxy || el === canvas || el === document.body || el === document.documentElement) {
      return false;
    }
    var tag = (el.tagName || "").toUpperCase();
    return tag === "SELECT" || tag === "INPUT" || tag === "TEXTAREA";
  }

  function mapEventToVk(e) {
    if (e.key && VK_KEY_MAP[e.key]) return VK_KEY_MAP[e.key];
    if (e.key && e.key.length === 1) {
      var up = e.key.toUpperCase().charCodeAt(0);
      if ((up >= 65 && up <= 90) || (up >= 48 && up <= 57)) return up;
    }
    return e.keyCode || 0;
  }

  function enqueueKey(vk, down, text, syncClipboard) {
    var msg = { action: "key", type: "key", vk: vk, key_code: vk, down: !!down, is_down: !!down };
    if (typeof text === "string" && text.length > 0) msg.text = text;
    if (syncClipboard) msg.sync_clipboard = true;
    enqueue(msg);
  }

  imeProxy.addEventListener("compositionstart", function() {
    isComposing = true;
    lastPrintableVk = 0;
  });
  imeProxy.addEventListener("compositionend", function(e) {
    isComposing = false;
    var txt = e.data || imeProxy.value || "";
    imeProxy.value = "";
    lastPrintableVk = 0;
    if (txt) enqueueKey(0, true, txt, false);
  });
  imeProxy.addEventListener("input", function() {
    if (isComposing) return;
    var txt = imeProxy.value || "";
    imeProxy.value = "";
    var vk = lastPrintableVk;
    lastPrintableVk = 0;
    if (txt) enqueueKey(vk, true, txt, false);
  });

  window.addEventListener("paste", function(e) {
    if (isToolbarInput(document.activeElement)) return;
    var cd = e.clipboardData || window.clipboardData;
    var txt = cd ? cd.getData("text/plain") : "";
    e.preventDefault();
    imeProxy.value = "";
    lastPrintableVk = 0;
    if (txt) {
      enqueue({ action: "paste", type: "paste", text: txt });
    }
  });

  window.addEventListener("blur", function() {
    isComposing = false;
    lastPrintableVk = 0;
    for (var mk in heldModifiers) {
      if (heldModifiers[mk]) {
        heldModifiers[mk] = false;
        enqueueKey(parseInt(mk, 10), false, null, false);
      }
    }
  });

  window.addEventListener("keydown", function(e) {
    if (isComposing || e.keyCode === 229 || e.key === "Process") return;
    var ae = document.activeElement;
    if (isToolbarInput(ae)) return;
    var vk = mapEventToVk(e);

    if (vk === 16 || vk === 17 || vk === 18) {
      if (!e.repeat && !heldModifiers[vk]) {
        heldModifiers[vk] = true;
        enqueueKey(vk, true, null, false);
      }
      return;
    }

    if ((e.ctrlKey || e.metaKey) && !e.altKey) {
      if (!heldModifiers[17]) {
        heldModifiers[17] = true;
        enqueueKey(17, true, null, false);
      }
      if (e.shiftKey && !heldModifiers[16]) {
        heldModifiers[16] = true;
        enqueueKey(16, true, null, false);
      }
      if (vk === 86) {
        // Allow native browser `paste` event to fire and forward clipboard text cleanly.
        return;
      }
      if (vk > 0) {
        e.preventDefault();
        enqueueKey(vk, true, null, (vk === 67 || vk === 88));
      }
      return;
    }

    if (NAV_CONTROL_VKS[vk]) {
      if (e.shiftKey && !heldModifiers[16]) {
        heldModifiers[16] = true;
        enqueueKey(16, true, null, false);
      }
      e.preventDefault();
      enqueueKey(vk, true, null, false);
      return;
    }

    if (!e.ctrlKey && !e.altKey && !e.metaKey && e.key && e.key.length === 1) {
      if (ae === imeProxy) {
        lastPrintableVk = vk;
        return;
      }
      e.preventDefault();
      enqueueKey(vk, true, e.key, false);
    }
  });

  window.addEventListener("keyup", function(e) {
    if (isComposing) return;
    var ae = document.activeElement;
    if (isToolbarInput(ae)) return;
    var vk = mapEventToVk(e);
    if (vk === 16 || vk === 17 || vk === 18) {
      heldModifiers[vk] = false;
      enqueueKey(vk, false, null, false);
      return;
    }
    if (vk > 0) {
      enqueueKey(vk, false, null, false);
    }
  });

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
    var val = selBoard.value; selBoard.blur(); ensureAudio();
    enqueue({ action: "switch", board: val });
  });
  selRes.addEventListener("change", function() {
    var val = selRes.value; selRes.blur(); ensureAudio();
    var p = { action: "switch", res: val };
    if (val === "auto") { var d = calcAutoPhysDims(); p.phys_w = d.phys_w; p.phys_h = d.phys_h; }
    enqueue(p);
  });
  selScale.addEventListener("change", function() {
    var val = selScale.value; selScale.blur(); ensureAudio();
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
  volRange.addEventListener("input", function() { masterVolume = (parseInt(volRange.value, 10) || 0) / 100.0; });
  btnFit.addEventListener("click", function() {
    btnFit.blur(); fitMode = !fitMode; btnFit.classList.toggle("active", fitMode);
    updateCanvasDisplaySize();
  });
  btnInspect.addEventListener("click", function() {
    btnInspect.blur(); inspectMode = !inspectMode; btnInspect.classList.toggle("active", inspectMode);
    canvas.classList.toggle("inspect-cursor", inspectMode);
  });
  btnReset.addEventListener("click", function() { btnReset.blur(); ensureAudio(); enqueue({ action: "reset" }); });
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
  btnClearSound.addEventListener("click", function() { btnClearSound.blur(); enqueue({ action: "clear_sounds" }); });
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

  window.__oreEnqueue = enqueue;
  connectWs();
  var initDims = calcAutoPhysDims();
  enqueue({ action: "state", init_phys_w: initDims.phys_w, init_phys_h: initDims.phys_h });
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
                self.request.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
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

        def _handle_websocket(self):
            key = self.headers.get("Sec-WebSocket-Key")
            if not key:
                self._send_bytes(400, "text/plain", "Missing Sec-WebSocket-Key")
                return
            accept = base64.b64encode(hashlib.sha1(key.strip() + _WS_MAGIC).digest())
            resp = (
                "HTTP/1.1 101 Switching Protocols\r\n"
                "Upgrade: websocket\r\n"
                "Connection: Upgrade\r\n"
                "Sec-WebSocket-Accept: %s\r\n\r\n" % accept
            )
            sock = self.connection
            sock.sendall(resp)
            try:
                sock.settimeout(60.0)
            except Exception:
                pass
            sent_tex_gens = {}
            sent_atlas_state = {}
            try:
                while True:
                    if controller.has_pending_prewarm():
                        rlist, _, _ = select.select([sock], [], [], 0.040)
                        if not rlist:
                            if (time.clock() - controller._last_user_wall) >= 0.150:
                                if controller._lock.acquire(False):
                                    try:
                                        controller.step_idle_prewarm(1)
                                    finally:
                                        controller._lock.release()
                            continue
                    controller._last_activity_wall = time.clock()
                    opcode, raw = _ws_read_frame(sock)
                    if opcode is None or opcode == 8:
                        break
                    if opcode == 9:  # ping -> pong
                        _ws_send_frame(sock, 10, (raw or "",))
                        continue
                    if opcode not in (1, 2):
                        continue
                    try:
                        req = json.loads(raw) if raw else {}
                        tb_len = None
                        tb_chunks = None
                        with controller._lock:
                            controller._last_activity_wall = time.clock()
                            meta, payload = controller.handle_event_binary(req, prefer_dl=True)
                            controller._last_activity_wall = time.clock()
                            if meta.get("reset_tex"):
                                sent_tex_gens.clear()
                                sent_atlas_state.clear()
                            if meta.get("format") == "dl" and meta.get("dirty", 0) > 0 and payload:
                                tb_count, tb_len, tb_chunks = controller.pack_tex_bundle_locked(
                                    payload, sent_tex_gens, sent_atlas_state
                                )
                                meta["has_tex_bundle"] = True
                                meta["bundled_tex_count"] = tb_count
                                meta["tex_bundle_bytes"] = tb_len
                        meta_bytes = _safe_json_bytes(meta)
                        hdr = struct.pack(">I", len(meta_bytes))
                        if tb_chunks is not None:
                            chunks = [hdr, meta_bytes, struct.pack(">I", tb_len)] + tb_chunks + [payload]
                            _ws_send_frame(sock, 2, chunks)
                        else:
                            _ws_send_frame(sock, 2, (hdr, meta_bytes, payload or ""))
                    except Exception as exc:
                        tb = traceback.format_exc()
                        sys.stderr.write(tb)
                        meta_bytes = _safe_json_bytes({"ok": False, "error": str(exc)})
                        _ws_send_frame(sock, 2, (struct.pack(">I", len(meta_bytes)), meta_bytes))
            except (socket.error, socket.timeout):
                pass
            self.close_connection = 1

        def do_GET(self):
            parsed = urlparse.urlparse(self.path)
            path = parsed.path
            if path == "/ws" and str(self.headers.get("Upgrade") or "").lower() == "websocket":
                self._handle_websocket()
                return
            if path in ("/", "/index.html"):
                self._send_bytes(200, "text/html; charset=utf-8", INDEX_HTML)
                return
            if path == "/favicon.ico":
                self._send_bytes(204, "image/x-icon", "", cache_ctrl="public, max-age=86400")
                return
            if path == "/api/cpu_png":
                data = controller.render_cpu_png_bytes()
                if data is None:
                    self._send_bytes(503, "text/plain", "Session not ready")
                    return
                self._send_bytes(200, "image/png", data, cache_ctrl="no-store")
                return
            if path.startswith("/api/tex/"):
                try:
                    tid = int(path[len("/api/tex/"):].strip("/"))
                except ValueError:
                    self._send_bytes(400, "text/plain", "Bad tex_id")
                    return
                pkt, immutable = controller.get_texture_packet(tid)
                if pkt is None:
                    self._send_bytes(404, "text/plain", "Texture not found")
                    return
                cc = "public, max-age=3600, immutable" if immutable else "no-store"
                self._send_bytes(200, "application/octet-stream", pkt, cache_ctrl=cc)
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
                    meta, payload = controller.handle_event_binary(req, prefer_dl=bool(req.get("prefer_dl", False)))
                payload = payload or ""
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
    parser = argparse.ArgumentParser(description="200+ FPS WebGL2 + WebSocket live preview server for headless pyreact-ore-ui")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--board", default="settings_acc")
    parser.add_argument("--res", default="auto")
    parser.add_argument("--touch", action="store_true")
    parser.add_argument("--no-animations", action="store_true")
    parser.add_argument("--oracle-bg", action="store_true")
    parser.add_argument(
        "--no-incremental-preload",
        dest="incremental_preload",
        action="store_false",
        default=True,
        help="Disable idle incremental OrePageCache preload (reproduce strict maxCached=8 LRU eviction)",
    )
    parser.add_argument("--verbose", action="store_true")
    args = parser.parse_args()

    controller = HeadlessViewerController(
        initial_board=args.board,
        initial_res=args.res,
        touch_mode=args.touch,
        animations=not args.no_animations,
        oracle_bg=args.oracle_bg,
        incremental_preload=args.incremental_preload,
    )
    server = ReusableHTTPServer((args.host, int(args.port)), make_handler(controller, verbose=args.verbose))
    sys.stdout.write(
        "HEADLESS_VIEWER_READY http://%s:%d/ (board=%s, res=%s, dl_gpu=%s, sounds=%d)\n"
        % (args.host, int(args.port), args.board, args.res,
           controller._dl_supported, len(controller.sound_map))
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
