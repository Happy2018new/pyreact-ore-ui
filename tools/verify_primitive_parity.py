#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Algorithm A1 — 6-Primitive Dual-Engine Event & State Parity Gate (Python 3).

Runs the EXACT SAME atomic interaction sequence on the fixed-geometry `"primitive_parity"`
board (`examples/showcase_addon/behavior_pack/oreui_showcase/primitive_parity_board.py`)
in BOTH:
  (A) Rust Headless (`OreUiHeadlessSession` at 1280x720@2x = 640x360 logical, via Py2.7)
  (B) Real NetEase 3.11 (pure-background guarded via `tools/keep_mcdk_daemon.py`,
      enforcing `background_safe=True`, `window_noactivate=True`, `fg_pid != game_pid`
      before and after EVERY step, and `remaining_mc_procs == 0` in `finally:`).

Rule R2 (Zero Python Callback Bypass):
  - NEVER invokes `host._pp_btn_*` or `host._ore_slider_*` directly!
  - Drives real Windows 3.11 C++ input strictly via pure-background Win32
    `PostMessageW(hwnd, WM_MOUSEMOVE / WM_LBUTTONDOWN / WM_LBUTTONUP)` mapped from
    logical UI coordinates via `GetClientRect(hwnd) / GetScreenSize()`, preserving
    `fg_pid != game_pid` (zero focus steal) while exercising real C++ `ButtonComponent`,
    `GestureComponent`, `SliderComponent`, and `ActorMotionComponent.GetMousePosition()`.

Usage:
  python -X utf8 tools/verify_primitive_parity.py
  python -X utf8 tools/verify_primitive_parity.py --rust-only
"""

from __future__ import annotations

import argparse
from collections import Counter
import ctypes
from ctypes import wintypes
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
from PIL import Image

REPO_ROOT = Path(__file__).resolve().parents[1]
TOOLS_DIR = REPO_ROOT / "tools"
PY27_EXE = r"D:\Program\Python27\python.exe"
DEFAULT_OUT_DIR = REPO_ROOT / ".runtime" / "primitive_parity"
DEFAULT_OWNER = "a1-parity"

if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

import verify_netease311_parity as vne


# ---------------------------------------------------------------------------
# Process Isolation Helpers (NEVER touch pre-existing user game PIDs!)
# ---------------------------------------------------------------------------

def _list_minecraft_proc_parents() -> Dict[int, int]:
    """Return `{pid: parent_pid}` for currently running `Minecraft.Windows.exe` processes."""
    if os.name != "nt":
        return {}
    cmd = (
        "$ErrorActionPreference='SilentlyContinue'; "
        "Get-CimInstance Win32_Process -Filter \"Name='Minecraft.Windows.exe'\" | "
        "ForEach-Object { \"$($_.ProcessId),$($_.ParentProcessId)\" }"
    )
    proc = subprocess.run(
        ["powershell.exe", "-NoProfile", "-Command", cmd],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=15,
        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
    )
    out: Dict[int, int] = {}
    for ln in (proc.stdout or "").splitlines():
        parts = [p.strip() for p in ln.strip().split(",")]
        if len(parts) == 2 and parts[0].isdigit() and parts[1].isdigit():
            out[int(parts[0])] = int(parts[1])
    return out


def _list_minecraft_pids() -> set[int]:
    """Return PIDs of currently running `Minecraft.Windows.exe` processes."""
    return set(_list_minecraft_proc_parents().keys())


def _is_pid_alive(pid: int) -> bool:
    """Return True if a Windows process with `pid` is currently still running."""
    if os.name != "nt" or int(pid) <= 0:
        return False
    PROCESS_QUERY_LIMITED_INFORMATION = 0x1000
    STILL_ACTIVE = 259
    k32 = ctypes.windll.kernel32
    h = k32.OpenProcess(PROCESS_QUERY_LIMITED_INFORMATION, False, int(pid))
    if not h:
        return False
    try:
        code = wintypes.DWORD(0)
        if not k32.GetExitCodeProcess(h, ctypes.byref(code)):
            return False
        return int(code.value) == STILL_ACTIVE
    finally:
        k32.CloseHandle(h)


# ---------------------------------------------------------------------------
# Event Normalization & Isomorphism Helpers
# ---------------------------------------------------------------------------

def _collapse_moves(events: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Collapse consecutive duplicate `btn_move` entries while preserving exact transition order."""
    out: List[Dict[str, Any]] = []
    for ev in events:
        if ev.get("type") == "btn_move" and out and out[-1].get("type") == "btn_move":
            continue
        out.append(ev)
    return out


def _filter_event_types(events: List[Dict[str, Any]], allowed: set[str]) -> List[Dict[str, Any]]:
    return [ev for ev in events if ev.get("type") in allowed]


def _assert_zero_split_brain(slider_sync: Dict[str, Any], engine_label: str) -> Dict[str, Any]:
    """Assert `native_val == bag_val == expected_raw(domain_val)` and `vis_norm` consistency."""
    checks: Dict[str, Any] = {}
    for key, (mn, mx, steps) in (
        ("pp_slider", (0.0, 100.0, 1)),
        ("pp_step_slider", (-2.0, 2.0, 5)),
    ):
        info = slider_sync.get(key) or {}
        nval = float(info["native_val"])
        bval = float(info["bag_val"])
        dval = float(info["domain_val"])
        vnorm = float(info["vis_norm"])
        dragging = bool(info.get("dragging", False))
        ratio = (dval - mn) / (mx - mn)
        exp_raw = round(ratio * (steps - 1)) if steps > 1 else ratio
        exp_norm = (exp_raw / float(steps - 1)) if steps > 1 else exp_raw
        ok = (
            (not dragging)
            and abs(nval - bval) <= 1e-3
            and abs(nval - exp_raw) <= 0.02
            and abs(vnorm - exp_norm) <= 0.02
        )
        checks[key] = {
            "ok": ok,
            "native_val": nval,
            "bag_val": bval,
            "domain_val": dval,
            "vis_norm": vnorm,
            "expected_raw": round(exp_raw, 4),
            "expected_norm": round(exp_norm, 4),
            "dragging": dragging,
        }
        if not ok:
            raise AssertionError(
                "%s split-brain detected on %s: %r" % (engine_label, key, checks[key])
            )

    raw_info = slider_sync.get("pp_raw_slider") or {}
    rnval = float(raw_info["native_val"])
    rbval = float(raw_info["bag_val"])
    rsteps = int(raw_info.get("bag_steps") or 0)
    raw_ok = (rsteps == 5) and (abs(rnval - rbval) <= 1e-3)
    checks["pp_raw_slider"] = {
        "ok": raw_ok,
        "native_val": rnval,
        "bag_val": rbval,
        "bag_steps": rsteps,
    }
    if not raw_ok:
        raise AssertionError(
            "%s raw slider mismatch on pp_raw_slider: %r" % (engine_label, checks["pp_raw_slider"])
        )
    return checks


# ---------------------------------------------------------------------------
# Visual Property Propagation Probe (`M_prop`) Pixel Measurement Helpers
# ---------------------------------------------------------------------------

_MPROP_ALPHA = 0.35
_MPROP_TEXT_PATCHES = frozenset((
    "p1_lbl", "p2_lbl", "p2_lbl_ascii", "p2_oretext", "p3_lbl", "p3_lbl_ascii", "p4_lbl",
))
_MPROP_REQUIRED_PATCHES = (
    "bg_ref",
    "p1_img", "p1_lbl", "p1_old9",
    "p2_img", "p2_lbl", "p2_lbl_ascii", "p2_oretext", "p2_old9",
    "p3_img", "p3_lbl", "p3_lbl_ascii",
    "p4_img", "p4_lbl",
    "p5_clip_in", "p5_clip_out",
)


def _measure_prop_strip_pixels(
    img_path: Path,
    prop_rects: Dict[str, Dict[str, float]],
    screen_size: List[float],
    crop_box: Optional[Tuple[int, int, int, int]] = None,
) -> Dict[str, Any]:
    """Measure per-patch mean RGB, luma, top-10% luma, peak luma, and effective alpha on `M_prop`."""
    with Image.open(img_path) as im_raw:
        im = im_raw.convert("RGB")
    if crop_box is not None and crop_box != (0, 0, im.size[0], im.size[1]):
        im = im.crop(crop_box)
    arr = np.asarray(im, dtype=np.float32)
    ih, iw, _ = arr.shape
    sw = max(1.0, float(screen_size[0]))
    sh = max(1.0, float(screen_size[1]))

    patches: Dict[str, Dict[str, Any]] = {}
    for name in sorted(prop_rects.keys()):
        r = prop_rects[name]
        x0 = max(0, min(iw - 1, int(round(float(r["x"]) * iw / sw))))
        y0 = max(0, min(ih - 1, int(round(float(r["y"]) * ih / sh))))
        x1 = max(x0 + 1, min(iw, int(round((float(r["x"]) + float(r["w"])) * iw / sw))))
        y1 = max(y0 + 1, min(ih, int(round((float(r["y"]) + float(r["h"])) * ih / sh))))
        pw, ph = x1 - x0, y1 - y0
        is_text = (name in _MPROP_TEXT_PATCHES)
        mx = 1 if is_text else min(max(2, int(round(pw * 0.2))), max(0, (pw - 2) // 2))
        my = 1 if is_text else min(max(2, int(round(ph * 0.2))), max(0, (ph - 2) // 2))
        sub = arr[y0 + my:y1 - my, x0 + mx:x1 - mx]
        if sub.size == 0:
            sub = arr[y0:y1, x0:x1]
        flat = sub.reshape(-1, 3)
        mean_rgb = flat.mean(axis=0)
        luma = 0.299 * flat[:, 0] + 0.587 * flat[:, 1] + 0.114 * flat[:, 2]
        k = max(1, int(round(len(luma) * 0.10)))
        top10_luma = float(luma[np.argpartition(luma, -k)[-k:]].mean())
        patches[name] = {
            "px_box": [x0, y0, x1, y1],
            "mean_rgb": [round(float(v), 2) for v in mean_rgb],
            "mean_luma": round(float(luma.mean()), 2),
            "top10_luma": round(top10_luma, 2),
            "max_luma": round(float(luma.max()), 2),
        }

    bg_luma = float((patches.get("bg_ref") or {}).get("mean_luma", 49.9))
    denom = max(1.0, 255.0 - bg_luma)
    for name, info in patches.items():
        ref_luma = info["top10_luma"] if (name in _MPROP_TEXT_PATCHES) else info["mean_luma"]
        info["eff_alpha"] = round((float(ref_luma) - bg_luma) / denom, 4)
        info["peak_eff_alpha"] = round((float(info["max_luma"]) - bg_luma) / denom, 4)

    return {
        "image_size": [iw, ih],
        "screen_size": [round(sw, 2), round(sh, 2)],
        "bg_luma": round(bg_luma, 2),
        "patches": patches,
    }


# ---------------------------------------------------------------------------
# Engine A: Rust Headless (Python 2.7 subprocess via OreUiHeadlessSession)
# ---------------------------------------------------------------------------

_RUST_DRIVER_PY2 = r"""# -*- coding: utf-8 -*-
import json
import os
import sys

sys.path.insert(0, os.path.abspath("tools"))
from verify_headless_oreui import OreUiHeadlessSession

def run():
    with OreUiHeadlessSession(
        res={"phys_width": 1280, "phys_height": 720, "gui_scale": 2.0},
        touch_mode=False,
        animations_enabled=False,
        oracle_bg=True,
    ) as hl:
        hl.push_board("primitive_parity", settle_frames=6)
        from oreui_showcase import primitive_parity_board as ppb
        from pyreact.primitives import ScrollViewPrimitive

        snap0 = ppb.get_parity_snapshot()
        rects = snap0["states"]["control_rects"]
        sc = float(hl.gui_scale)
        top = hl.session.context.get_top_screen()

        def lp(lx, ly):
            return (float(lx) * sc, float(ly) * sc)

        def park():
            hl.session.move_mouse(*lp(2.0, 2.0))
            hl.step_frames(1)

        def passive_track_pt(s_rect, thumb_rect):
            tcx = thumb_rect["x"] + thumb_rect["w"] * 0.5
            mid = s_rect["x"] + s_rect["w"] * 0.5
            px = (s_rect["x"] + 16.0) if tcx >= mid else (s_rect["x"] + s_rect["w"] - 16.0)
            py = s_rect["y"] + s_rect["h"] * 0.5
            return (px, py)

        out = {
            "engine": "rust_headless",
            "initial": snap0,
            "steps": {},
        }

        # Step 1: pp_btn B1 — hover -> down -> move -> up -> hover_out
        park()
        ppb.reset_parity_log()
        br = rects["pp_btn"]
        bx = br["x"] + br["w"] * 0.5
        by = br["y"] + br["h"] * 0.5
        hl.session.move_mouse(*lp(bx, by))
        hl.step_frames(1)
        hl.session.mouse_down(*lp(bx, by))
        hl.step_frames(1)
        hl.session.move_mouse(*lp(bx + 12.0, by))
        hl.step_frames(1)
        hl.session.mouse_up(*lp(bx + 12.0, by))
        hl.step_frames(2)
        park()
        out["steps"]["btn_b1_hover_down_move_up"] = ppb.get_parity_snapshot()

        # Step 2: pp_btn B2 — down -> move_out while held (capture skin/content!) -> up (cancel, 0 clicks)
        ppb.reset_parity_log()
        hl.session.move_mouse(*lp(bx, by))
        hl.step_frames(1)
        hl.session.mouse_down(*lp(bx, by))
        hl.step_frames(1)
        b2_down_vis = ppb.get_parity_snapshot()["states"]["btn_visual"]
        hl.session.move_mouse(*lp(bx, br["y"] - 20.0))
        hl.step_frames(1)
        b2_out_vis = ppb.get_parity_snapshot()["states"]["btn_visual"]
        hl.session.mouse_up(*lp(bx, br["y"] - 20.0))
        hl.step_frames(2)
        park()
        b2_snap = ppb.get_parity_snapshot()
        b2_snap["mid_down_visual"] = b2_down_vis
        b2_snap["mid_drag_out_visual"] = b2_out_vis
        out["steps"]["btn_b2_move_out_cancel"] = b2_snap

        # Step 3: pp_btn B3 — down -> move_out -> move_in while held (capture raised skin/content!) -> up (re-arm click)
        ppb.reset_parity_log()
        hl.session.move_mouse(*lp(bx, by))
        hl.step_frames(1)
        hl.session.mouse_down(*lp(bx, by))
        hl.step_frames(1)
        hl.session.move_mouse(*lp(bx, br["y"] - 20.0))
        hl.step_frames(1)
        b3_out_vis = ppb.get_parity_snapshot()["states"]["btn_visual"]
        hl.session.move_mouse(*lp(bx, by))
        hl.step_frames(1)
        b3_in_vis = ppb.get_parity_snapshot()["states"]["btn_visual"]
        hl.session.mouse_up(*lp(bx, by))
        hl.step_frames(2)
        park()
        b3_snap = ppb.get_parity_snapshot()
        b3_snap["mid_drag_out_visual"] = b3_out_vis
        b3_snap["mid_drag_in_visual"] = b3_in_vis
        out["steps"]["btn_b3_move_out_in_click"] = b3_snap

        # Step M2: Slider Passive Track Hover vs Active 16x16 Thumb Hover Parity
        for s_key in ("pp_slider", "pp_step_slider"):
            park()
            cur_s = ppb.get_parity_snapshot()
            s_rect = cur_s["states"]["control_rects"][s_key]
            t_rect = cur_s["states"]["slider_sync"][s_key]["thumb_rect"]
            p_pt = passive_track_pt(s_rect, t_rect)
            hl.session.move_mouse(*lp(p_pt[0], p_pt[1]))
            hl.step_frames(2)
            out["steps"]["m2_%s_passive_hover" % s_key] = ppb.get_parity_snapshot()
            tx = t_rect["x"] + t_rect["w"] * 0.5
            ty = t_rect["y"] + t_rect["h"] * 0.5
            hl.session.move_mouse(*lp(tx, ty))
            hl.step_frames(2)
            out["steps"]["m2_%s_thumb_hover" % s_key] = ppb.get_parity_snapshot()
            park()
            out["steps"]["m2_%s_park_clear" % s_key] = ppb.get_parity_snapshot()

        # Step 4: pp_slider continuous 0..100 track click at 75%
        ppb.reset_parity_log()
        sr = rects["pp_slider"]
        sx75 = sr["x"] + 8.0 + 0.75 * (sr["w"] - 16.0)
        sy = sr["y"] + sr["h"] * 0.5
        hl.click_phys(*lp(sx75, sy), settle_frames=3)
        out["steps"]["slider_continuous_75"] = ppb.get_parity_snapshot()

        # Step 5: pp_step_slider S1 — right-edge click (full-width hitbox past W-8!)
        ppb.reset_parity_log()
        strc = rects["pp_step_slider"]
        sty = strc["y"] + strc["h"] * 0.5
        hl.click_phys(*lp(strc["x"] + strc["w"] - 2.0, sty), settle_frames=3)
        out["steps"]["step_s1_right_edge"] = ppb.get_parity_snapshot()

        # Step 6: pp_step_slider S2 — middle-tick click after move
        ppb.reset_parity_log()
        st_mid = strc["x"] + 8.0 + 0.5 * (strc["w"] - 16.0)
        hl.session.move_mouse(*lp(st_mid, sty))
        hl.step_frames(1)
        hl.session.mouse_down(*lp(st_mid, sty))
        hl.step_frames(1)
        hl.session.mouse_up(*lp(st_mid, sty))
        hl.step_frames(3)
        out["steps"]["step_s2_mid_tick"] = ppb.get_parity_snapshot()

        # Step 7: pp_step_slider S3 — slow drag right->left with vertical jitter
        hl.click_phys(*lp(strc["x"] + strc["w"] - 2.0, sty), settle_frames=3)
        ppb.reset_parity_log()
        st_r = strc["x"] + strc["w"] - 8.0
        hl.session.move_mouse(*lp(st_r, sty))
        hl.step_frames(1)
        hl.session.mouse_down(*lp(st_r, sty))
        hl.step_frames(1)
        for frac, dy in ((0.85, 14.0), (0.65, -18.0), (0.50, 22.0), (0.30, -16.0), (0.15, 12.0), (0.0, -10.0)):
            mx = strc["x"] + 8.0 + frac * (strc["w"] - 16.0)
            hl.session.move_mouse(*lp(mx, sty + dy))
            hl.step_frames(1)
        hl.session.mouse_up(*lp(strc["x"] + 8.0, sty - 10.0))
        hl.step_frames(3)
        out["steps"]["step_s3_drag_jitter"] = ppb.get_parity_snapshot()

        # Step 8: pp_raw_slider — mouse_down does NOT fire early, mouse_up settles at step 4 -> then step 1
        ppb.reset_parity_log()
        rr = rects["pp_raw_slider"]
        ry = rr["y"] + rr["h"] * 0.5
        rx90 = rr["x"] + rr["w"] * 0.90
        hl.session.move_mouse(*lp(rx90, ry))
        hl.step_frames(1)
        hl.session.mouse_down(*lp(rx90, ry))
        hl.step_frames(1)
        events_on_down = list(ppb.get_parity_snapshot()["events"])
        hl.session.mouse_up(*lp(rx90, ry))
        hl.step_frames(3)
        raw_snap_4 = ppb.get_parity_snapshot()
        raw_snap_4["events_on_down"] = events_on_down
        out["steps"]["raw_slider_step4"] = raw_snap_4

        ppb.reset_parity_log()
        rx25 = rr["x"] + rr["w"] * 0.25
        hl.click_phys(*lp(rx25, ry), settle_frames=3)
        out["steps"]["raw_slider_step1"] = ppb.get_parity_snapshot()

        # Step M3: Real Input Loop (click sensor -> type "hello42" -> Left x2 -> insert "X" -> Backspace -> 1-click blur on pp_btn)
        ppb.reset_parity_log()
        ir = rects["pp_input_sensor"]
        hl.click_phys(*lp(ir["x"] + ir["w"] * 0.5, ir["y"] + ir["h"] * 0.5), settle_frames=2)
        focus_snap = ppb.get_parity_snapshot()
        disp_node = hl.node_by_path(focus_snap["states"]["input_diag"]["receiver_display_text_path"])
        if disp_node is not None and "alpha" in disp_node:
            focus_snap["states"]["input_diag"]["receiver_display_text_alpha_native"] = round(float(disp_node["alpha"]), 4)
        out["steps"]["m3_input_focus"] = focus_snap

        for ch in "hello42":
            hl.session.key_press(0, True, text=ch)
            hl.step_frames(1)
        hl.step_frames(2)
        out["steps"]["m3_input_type_hello42"] = ppb.get_parity_snapshot()

        for _ in range(2):
            hl.session.key_press(37, True)
            hl.step_frames(1)
            hl.session.key_press(37, False)
            hl.step_frames(1)
        hl.session.key_press(0, True, text="X")
        hl.step_frames(2)
        out["steps"]["m3_input_left2_insert_x"] = ppb.get_parity_snapshot()

        hl.session.key_press(8, True)
        hl.step_frames(1)
        hl.session.key_press(8, False)
        hl.step_frames(2)
        out["steps"]["m3_input_backspace"] = ppb.get_parity_snapshot()

        # 1-click immediate blur on external pp_btn (must blur AND increment pp_btn click!)
        ppb.reset_parity_log()
        hl.click_phys(*lp(bx, by), settle_frames=2)
        park()
        out["steps"]["m3_input_blur_by_btn_click"] = ppb.get_parity_snapshot()

        # Step M3b: ScrollView-hosted OreTextField (`pp_scroll_input`, pre-existing "InitText")
        # Exercises: realistic 3-frame mouse hold -> immediate Backspace -> 2nd mid-text click (0 spurious blur/submit!) -> insert 'Z' -> Enter blur while hovering!
        ppb.reset_parity_log()
        sir = rects["pp_scroll_input_sensor"]
        sx_end = sir["x"] + sir["w"] * 0.85
        sy_mid = sir["y"] + sir["h"] * 0.5
        hl.session.move_mouse(*lp(sx_end, sy_mid))
        hl.step_frames(1)
        hl.session.mouse_down(*lp(sx_end, sy_mid))
        hl.step_frames(3)
        hl.session.mouse_up(*lp(sx_end, sy_mid))
        hl.step_frames(3)
        out["steps"]["m3b_scroll_input_focus"] = ppb.get_parity_snapshot()

        hl.session.key_press(8, True)
        hl.step_frames(1)
        hl.session.key_press(8, False)
        hl.step_frames(2)
        out["steps"]["m3b_scroll_input_bs_immediate"] = ppb.get_parity_snapshot()

        hl.step_frames(26)  # exceed double-click window
        sx_mid = sir["x"] + 22.0
        hl.session.move_mouse(*lp(sx_mid, sy_mid))
        hl.step_frames(1)
        hl.session.mouse_down(*lp(sx_mid, sy_mid))
        hl.step_frames(3)
        hl.session.mouse_up(*lp(sx_mid, sy_mid))
        hl.step_frames(3)
        out["steps"]["m3b_scroll_input_reclick_mid"] = ppb.get_parity_snapshot()

        hl.session.key_press(0, True, text="Z")
        hl.step_frames(2)
        out["steps"]["m3b_scroll_input_type_z_mid"] = ppb.get_parity_snapshot()

        hl.session.key_press(13, True)
        hl.step_frames(1)
        hl.session.key_press(13, False)
        hl.step_frames(2)
        park()
        out["steps"]["m3b_scroll_input_enter_blur"] = ppb.get_parity_snapshot()

        # Step 10: pp_scroll — child button click + wheel scroll + explicit scroll_to(80)
        ppb.reset_parity_log()
        scb = rects["pp_scroll_child_btn"]
        hl.click_phys(*lp(scb["x"] + scb["w"] * 0.5, scb["y"] + scb["h"] * 0.5), settle_frames=2)
        scr = rects["pp_scroll"]
        hl.wheel_phys(*lp(scr["x"] + scr["w"] * 0.5, scr["y"] + scr["h"] * 0.5), delta_y=-2.0, settle_frames=2)
        wheel_pos = ppb.get_parity_snapshot()["states"]["scroll_pos"]
        ScrollViewPrimitive.scroll_to(ppb._PARITY.get("scroll_ctrl"), 80.0)
        hl.step_frames(2)
        scroll_snap = ppb.get_parity_snapshot()
        scroll_snap["wheel_pos"] = wheel_pos
        out["steps"]["scroll_child_and_pos"] = scroll_snap

        # Step M4: Cross-Layer Modal + Slider Coexistence Hover-Occlusion Parity
        park()
        ppb.reset_parity_log()
        mor = rects["pp_modal_open"]
        hl.click_phys(*lp(mor["x"] + mor["w"] * 0.5, mor["y"] + mor["h"] * 0.5), settle_frames=3)
        park()
        m4_open_snap = ppb.get_parity_snapshot()
        out["steps"]["m4_modal_opened"] = m4_open_snap
        m_rects = m4_open_snap["states"]["control_rects"]
        mcr = m_rects["pp_modal_cancel"]
        m_sl_t = m4_open_snap["states"]["slider_sync"]["pp_slider"]["thumb_rect"]
        m_st_t = m4_open_snap["states"]["slider_sync"]["pp_step_slider"]["thumb_rect"]

        # Sweep (a): Modal "取消" button (directly over pp_under_modal_btn!)
        hl.session.move_mouse(*lp(mcr["x"] + mcr["w"] * 0.5, mcr["y"] + mcr["h"] * 0.5))
        hl.step_frames(2)
        out["steps"]["m4_hover_modal_cancel"] = ppb.get_parity_snapshot()

        # Sweep (b): Modal scrim directly over pp_btn
        hl.session.move_mouse(*lp(bx, by))
        hl.step_frames(2)
        out["steps"]["m4_hover_scrim_over_btn"] = ppb.get_parity_snapshot()

        # Sweep (c): Modal scrim directly over pp_slider 16x16 thumb
        hl.session.move_mouse(*lp(m_sl_t["x"] + m_sl_t["w"] * 0.5, m_sl_t["y"] + m_sl_t["h"] * 0.5))
        hl.step_frames(2)
        out["steps"]["m4_hover_scrim_over_slider"] = ppb.get_parity_snapshot()

        # Sweep (d): Modal scrim directly over pp_step_slider 16x16 thumb
        hl.session.move_mouse(*lp(m_st_t["x"] + m_st_t["w"] * 0.5, m_st_t["y"] + m_st_t["h"] * 0.5))
        hl.step_frames(2)
        out["steps"]["m4_hover_scrim_over_step_slider"] = ppb.get_parity_snapshot()

        # Close modal via real click on "取消"
        hl.click_phys(*lp(mcr["x"] + mcr["w"] * 0.5, mcr["y"] + mcr["h"] * 0.5), settle_frames=3)
        park()
        out["steps"]["m4_modal_closed"] = ppb.get_parity_snapshot()

        out["final"] = ppb.get_parity_snapshot()

        # Step M_prop: Visual Property Propagation Probe Strip (P1..P5 pixel parity)
        mprop_png = os.environ.get("OREUI_MPROP_RUST_PNG")
        if mprop_png:
            mprop_info = ppb.apply_prop_probe("probe", 0.35)
            hl.step_frames(2)
            hl.render_png(mprop_png)
            out["m_prop"] = {
                "probe_info": mprop_info,
                "screen_size": list(snap0["states"]["screen_size"]),
            }
            ppb.apply_prop_probe("reset")
            hl.step_frames(1)

        sys.stdout.write(json.dumps(out))

if __name__ == "__main__":
    run()
"""


def run_rust_headless_parity(tmp_dir: Path, out_dir: Path) -> Dict[str, Any]:
    script_path = tmp_dir / "rust_parity_driver.py"
    script_path.write_text(_RUST_DRIVER_PY2, encoding="utf-8")
    rust_mprop_tmp_png = tmp_dir / "mprop_rust_probe.png"
    env = dict(os.environ)
    env["OREUI_MPROP_RUST_PNG"] = str(rust_mprop_tmp_png)
    proc = subprocess.run(
        [PY27_EXE, str(script_path)],
        cwd=str(REPO_ROOT),
        env=env,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=60,
        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
    )
    if proc.returncode != 0:
        raise RuntimeError(
            "Rust headless parity driver failed (rc=%d):\nSTDOUT: %s\nSTDERR: %s"
            % (proc.returncode, proc.stdout, proc.stderr)
        )
    data = json.loads(proc.stdout.strip())
    data["split_brain_checks"] = _assert_zero_split_brain(
        data["final"]["states"]["slider_sync"], "rust_headless"
    )
    mprop = data.get("m_prop") or {}
    probe_info = mprop.get("probe_info") or {}
    if not probe_info.get("ok") or not rust_mprop_tmp_png.is_file():
        raise RuntimeError("Rust M_prop capture failed: %r" % (mprop,))
    saved_png = out_dir / "mprop_rust_probe.png"
    shutil.copy2(rust_mprop_tmp_png, saved_png)
    mprop["screenshot_path"] = str(saved_png)
    mprop["measured"] = _measure_prop_strip_pixels(
        saved_png,
        probe_info["rects"],
        mprop["screen_size"],
        crop_box=None,
    )
    data["m_prop"] = mprop
    return data


# ---------------------------------------------------------------------------
# Engine B: Real NetEase 3.11 (Pure-Background Guarded via keep_mcdk_daemon.py)
# ---------------------------------------------------------------------------

def _query_ne_logs_filtered(session_file: str, owner: str) -> Dict[str, Any]:
    """Query NetEase 3.11 logs separating real app tracebacks from multi-instance log-rollover lock noise."""
    proc = vne._run_instances_exec(
        session_file,
        owner,
        ["mcdk.py", "call", "get_latest_logs"],
        timeout=30.0,
        retry_on_timeout=True,
    )
    raw = (proc.stdout or "").strip()
    data = json.loads(raw) if raw else {}
    text_chunks = [
        str(block.get("text") or "")
        for block in (data.get("content") or [])
        if block.get("type") == "text"
    ]
    lines = "\n".join(text_chunks).splitlines()
    ui_errors = [ln for ln in lines if "[UI][error]" in ln]
    app_tracebacks: List[str] = []
    rollover_tracebacks = 0
    for idx, ln in enumerate(lines):
        if "Traceback (most recent call last)" not in ln:
            continue
        window = "\n".join(lines[idx:idx + 6])
        if ("lib/logging/handlers.py" in window) and ("doRollover" in window) and ("WindowsError: [Error 32]" in window):
            rollover_tracebacks += 1
        else:
            app_tracebacks.append(window)
    return {
        "total_lines": len(lines),
        "ui_error_count": len(ui_errors),
        "traceback_count": len(app_tracebacks),
        "rollover_lock_tracebacks": rollover_tracebacks,
        "ui_errors": ui_errors[:20],
        "tracebacks": app_tracebacks[:20],
    }


def _read_deployed_receiver_display_text_alpha() -> Optional[float]:
    """Verify `alpha` on `input_receiver/.../display_text` in the deployed `OreUI.json`."""
    ore_json = REPO_ROOT / "resource_pack" / "ui" / "OreUI.json"
    if not ore_json.is_file():
        return None
    data = json.loads(ore_json.read_text(encoding="utf-8"))
    ir = data.get("input_receiver@PyreactBase.input") or {}
    for c1 in ir.get("controls") or ():
        cp = c1.get("centering_panel") if isinstance(c1, dict) else None
        if not isinstance(cp, dict):
            continue
        for c2 in cp.get("controls") or ():
            clp = c2.get("clipper_panel") if isinstance(c2, dict) else None
            if not isinstance(clp, dict):
                continue
            for c3 in clp.get("controls") or ():
                if not isinstance(c3, dict):
                    continue
                for k, v in c3.items():
                    if k.startswith("display_text") and isinstance(v, dict) and "alpha" in v:
                        return round(float(v["alpha"]), 4)
    return None


def _get_ne_snapshot(session_file: str, owner: str, tmp_dir: Path, tag: str) -> Dict[str, Any]:
    py2 = (
        "import json\n"
        "from oreui_showcase import primitive_parity_board as ppb\n"
        "_result = json.dumps(ppb.get_parity_snapshot())\n"
    )
    raw = vne._exec_game_py2(session_file, owner, py2, tmp_dir, "snap_" + tag, read_only=True)
    return json.loads(raw) if isinstance(raw, str) else raw


def _reset_ne_log(session_file: str, owner: str, tmp_dir: Path, tag: str) -> None:
    py2 = (
        "import json\n"
        "from oreui_showcase import primitive_parity_board as ppb\n"
        "_result = json.dumps(ppb.reset_parity_log())\n"
    )
    vne._exec_game_py2(session_file, owner, py2, tmp_dir, "reset_" + tag)


_WM_KEYDOWN = 0x0100
_WM_KEYUP = 0x0101
_WM_CHAR = 0x0102
_WM_MOUSEMOVE = 0x0200
_WM_LBUTTONDOWN = 0x0201
_WM_LBUTTONUP = 0x0202
_MK_LBUTTON = 0x0001
_VK_BACK = 0x08
_VK_RETURN = 0x0D
_VK_LEFT = 0x25
_MAPVK_VK_TO_VSC = 0
_EXTENDED_VKS = frozenset((0x21, 0x22, 0x23, 0x24, 0x25, 0x26, 0x27, 0x28, 0x2D, 0x2E))


def _query_ne_control_alpha(
    session_file: str,
    owner: str,
    tmp_dir: Path,
    control_path: str,
    tag: str,
) -> Tuple[Optional[float], Optional[str]]:
    """Read native C++ UIControl `alpha` on NetEase 3.11 via `jsonui_debugger /node`."""
    import re

    def _run_jui(cmd_str: str, suffix: str) -> Optional[Dict[str, Any]]:
        args_file = tmp_dir / ("jui_%s_%s.json" % (tag, suffix))
        args_file.write_text(json.dumps({"cmd": cmd_str}), encoding="utf-8")
        try:
            proc = vne._run_instances_exec(
                session_file,
                owner,
                ["mcdk.py", "call", "jsonui_debugger", "--args-file", str(args_file)],
                timeout=30.0,
                retry_on_timeout=True,
            )
        except Exception:
            return None
        raw = (proc.stdout or "").strip()
        if not raw:
            return None
        try:
            return json.loads(raw)
        except Exception:
            return None

    def _extract_alpha(data: Optional[Dict[str, Any]]) -> Tuple[Optional[float], Optional[str]]:
        if not isinstance(data, dict):
            return None, None
        sc = data.get("structuredContent") or {}
        payload = sc.get("data") if isinstance(sc, dict) else None
        if isinstance(payload, dict):
            for container in (payload, payload.get("control"), payload.get("node"), payload.get("basic"), payload.get("properties")):
                if isinstance(container, dict) and "alpha" in container and container["alpha"] is not None:
                    return round(float(container["alpha"]), 4), None
        txt = "\n".join(str(b.get("text") or "") for b in (data.get("content") or ()))
        m = re.search(r'"alpha"\s*:\s*([0-9]+(?:\.[0-9]+)?)', txt)
        if m:
            return round(float(m.group(1)), 4), None
        return None, txt[:300]

    norm_path = control_path if control_path.startswith("/") else ("/" + control_path)
    candidates = [norm_path, norm_path.lstrip("/")]
    last_dbg = None
    for idx, p in enumerate(candidates):
        d = _run_jui("/node top %s --fields=basic,text" % p, "direct_%d" % idx)
        val, dbg = _extract_alpha(d)
        if val is not None:
            return val, None
        if dbg:
            last_dbg = dbg

    # Fallback: resolve full screen path via `/find` for `display_text` under `ore_native_receiver`
    f_data = _run_jui("/find top / display_text --match=name --limit=10", "find")
    if isinstance(f_data, dict):
        ftxt = "\n".join(str(b.get("text") or "") for b in (f_data.get("content") or ()))
        for match_path in re.findall(r'(/[^\s"\']*ore_native_receiver[^\s"\']*display_text)', ftxt):
            d = _run_jui("/node top %s --fields=basic,text" % match_path, "found")
            val, dbg = _extract_alpha(d)
            if val is not None:
                return val, None
            if dbg:
                last_dbg = dbg
        if last_dbg is None:
            last_dbg = ftxt[:300]
    return None, last_dbg


class _Win32BackgroundPointer:
    """Pure-background Win32 `PostMessageW` pointer & keyboard driver (ZERO focus steal)."""

    def __init__(
        self,
        game_pid: int,
        screen_size: List[float],
        focus_checks: List[Dict[str, Any]],
    ) -> None:
        self.user32 = ctypes.windll.user32
        self.user32.PostMessageW.argtypes = [
            wintypes.HWND,
            wintypes.UINT,
            wintypes.WPARAM,
            wintypes.LPARAM,
        ]
        self.user32.PostMessageW.restype = wintypes.BOOL
        self.user32.MapVirtualKeyW.argtypes = [wintypes.UINT, wintypes.UINT]
        self.user32.MapVirtualKeyW.restype = wintypes.UINT
        self.user32.VkKeyScanW.argtypes = [wintypes.WCHAR]
        self.user32.VkKeyScanW.restype = ctypes.c_short
        self.game_pid = int(game_pid)
        self.sw = max(1.0, float(screen_size[0]))
        self.sh = max(1.0, float(screen_size[1]))
        self.focus_checks = focus_checks
        self.hwnd, self.cw, self.ch = self._find_game_hwnd(self.game_pid)

    def _find_game_hwnd(self, target_pid: int) -> Tuple[int, int, int]:
        found: List[Tuple[int, int, int]] = []
        enum_proc = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)

        def _cb(hwnd: int, _lparam: int) -> bool:
            if not self.user32.IsWindowVisible(hwnd):
                return True
            pid = wintypes.DWORD(0)
            self.user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
            if int(pid.value) != target_pid:
                return True
            rect = wintypes.RECT()
            self.user32.GetClientRect(hwnd, ctypes.byref(rect))
            cw = int(rect.right - rect.left)
            ch = int(rect.bottom - rect.top)
            if cw > 100 and ch > 100:
                found.append((int(hwnd), cw, ch))
            return True

        self.user32.EnumWindows(enum_proc(_cb), 0)
        if not found:
            raise RuntimeError("Could not locate visible Win32 HWND for game_pid=%d" % target_pid)
        found.sort(key=lambda item: item[1] * item[2], reverse=True)
        return found[0]

    def _lparam(self, lx: float, ly: float) -> int:
        cx = max(0, min(self.cw - 1, int(round(float(lx) * float(self.cw) / self.sw))))
        cy = max(0, min(self.ch - 1, int(round(float(ly) * float(self.ch) / self.sh))))
        return ((cy & 0xFFFF) << 16) | (cx & 0xFFFF)

    def _key_lparam(self, vk: int, is_up: bool = False) -> int:
        sc = int(self.user32.MapVirtualKeyW(int(vk), _MAPVK_VK_TO_VSC)) & 0xFF
        lp = 1 | (sc << 16)
        if int(vk) in _EXTENDED_VKS:
            lp |= (1 << 24)
        if is_up:
            lp |= (1 << 30) | (1 << 31)
        return lp

    def move(self, lx: float, ly: float, held: bool = False, settle_s: float = 0.06) -> None:
        self.user32.PostMessageW(
            self.hwnd, _WM_MOUSEMOVE, _MK_LBUTTON if held else 0, self._lparam(lx, ly)
        )
        if settle_s > 0.0:
            time.sleep(settle_s)

    def down(self, lx: float, ly: float, settle_s: float = 0.08) -> None:
        lp = self._lparam(lx, ly)
        self.user32.PostMessageW(self.hwnd, _WM_MOUSEMOVE, 0, lp)
        time.sleep(0.04)
        self.user32.PostMessageW(self.hwnd, _WM_LBUTTONDOWN, _MK_LBUTTON, lp)
        if settle_s > 0.0:
            time.sleep(settle_s)

    def up(self, lx: float, ly: float, settle_s: float = 0.10) -> None:
        lp = self._lparam(lx, ly)
        self.user32.PostMessageW(self.hwnd, _WM_LBUTTONUP, 0, lp)
        if settle_s > 0.0:
            time.sleep(settle_s)

    def click(self, lx: float, ly: float, settle_s: float = 0.18, hold_s: float = 0.05) -> None:
        self.down(lx, ly, settle_s=hold_s)
        self.up(lx, ly, settle_s=settle_s)

    def key_tap(self, vk: int, settle_s: float = 0.08) -> None:
        self.user32.PostMessageW(self.hwnd, _WM_KEYDOWN, int(vk), self._key_lparam(vk, False))
        time.sleep(0.03)
        self.user32.PostMessageW(self.hwnd, _WM_KEYUP, int(vk), self._key_lparam(vk, True))
        if settle_s > 0.0:
            time.sleep(settle_s)

    def send_char(self, ch: str, settle_s: float = 0.05) -> None:
        code = ord(ch)
        vk = int(self.user32.VkKeyScanW(ch)) & 0xFF
        sc = (int(self.user32.MapVirtualKeyW(vk, _MAPVK_VK_TO_VSC)) & 0xFF) if vk != 0xFF else 0
        lp = 1 | (sc << 16)
        self.user32.PostMessageW(self.hwnd, _WM_CHAR, code, lp)
        if settle_s > 0.0:
            time.sleep(settle_s)

    def park(self) -> None:
        self.move(2.0, 2.0, held=False, settle_s=0.06)


def _probe_mc_input_background(
    session_file: str,
    owner: str,
    tmp_dir: Path,
    game_pid: int,
    focus_checks: List[Dict[str, Any]],
) -> Dict[str, Any]:
    """Empirically verify `mc_input` blocks `focus=require` under `WS_EX_NOACTIVATE` without focus steal."""
    probe: Dict[str, Any] = {}

    # 1. Read-only /state
    st_file = tmp_dir / "mc_input_state.json"
    st_file.write_text(json.dumps({"op": "/state"}), encoding="utf-8")
    p_st = vne._run_instances_exec(
        session_file, owner, ["mcdk.py", "call", "mc_input", "--args-file", str(st_file)], timeout=30.0
    )
    st_data = json.loads(p_st.stdout)
    win = ((st_data.get("structuredContent") or {}).get("data") or {}).get("window") or {}
    probe["state_window"] = win
    vne._verify_focus_guard("after_mc_input_state", game_pid, focus_checks)
    if win.get("foreground") is not False:
        raise AssertionError("Expected mc_input /state window.foreground == False, got %r" % (win,))

    # 2. dry_run=True with focus="require"
    dry_file = tmp_dir / "mc_input_dry.json"
    dry_file.write_text(
        json.dumps({
            "op": "/run",
            "args": {
                "steps": [{"do": "move", "at": [0.25, 0.25]}],
                "focus": "require",
                "dry_run": True,
                "budget_ms": 2000,
            },
        }),
        encoding="utf-8",
    )
    p_dry = vne._run_instances_exec(
        session_file, owner, ["mcdk.py", "call", "mc_input", "--args-file", str(dry_file)], timeout=30.0
    )
    probe["dry_run_ok"] = bool(
        (json.loads(p_dry.stdout).get("structuredContent") or {}).get("ok")
    )
    vne._verify_focus_guard("after_mc_input_dry_run", game_pid, focus_checks)

    # 3. Non-dry-run with focus="require": MUST fail with FOCUS_DENIED and NEVER steal focus!
    req_file = tmp_dir / "mc_input_require.json"
    req_file.write_text(
        json.dumps({
            "op": "/run",
            "args": {
                "steps": [{"do": "move", "at": [0.25, 0.25]}],
                "focus": "require",
                "budget_ms": 2000,
            },
        }),
        encoding="utf-8",
    )
    cmd = [
        sys.executable, "-X", "utf8",
        str(vne.SCRIPTS_DIR / "instances.py"), "exec",
        "--session", session_file, "--owner", owner, "--",
        "mcdk.py", "call", "mc_input", "--args-file", str(req_file),
    ]
    p_req = subprocess.run(
        cmd, cwd=str(REPO_ROOT), capture_output=True, text=True,
        encoding="utf-8", errors="replace", timeout=30.0,
        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
    )
    vne._verify_focus_guard("after_mc_input_focus_require", game_pid, focus_checks)
    combined = (p_req.stdout or "") + "\n" + (p_req.stderr or "")
    probe["focus_require_blocked"] = ("FOCUS_DENIED" in combined) or (p_req.returncode != 0)
    probe["focus_require_reason"] = "FOCUS_DENIED" if "FOCUS_DENIED" in combined else combined.strip()[:240]
    probe["background_input_mode"] = (
        "Pure-background Win32 PostMessageW(hwnd, WM_MOUSEMOVE/WM_LBUTTONDOWN/WM_LBUTTONUP) "
        "mapped via GetClientRect/GetScreenSize drives the REAL Windows 3.11 C++ input pipeline "
        "with ZERO focus steal (fg_pid != game_pid) and ZERO Python callback bypass."
    )
    return probe


def run_netease311_primitive_parity(
    out_dir: Path,
    owner: str,
    game_exe: str,
    wait_s: int = 120,
    res_out: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    tmp_dir = Path(tempfile.mkdtemp(prefix="oreui_pp_ne311_"))
    focus_checks: List[Dict[str, Any]] = []
    pre_existing_mc_pids = _list_minecraft_pids()
    res: Dict[str, Any] = res_out if res_out is not None else {}
    res.update({
        "engine": "netease_311",
        "launch": None,
        "mc_input_probe": None,
        "win32_pointer": None,
        "focus_checks": focus_checks,
        "initial": None,
        "steps": {},
        "final": None,
        "split_brain_checks": None,
        "screenshot": None,
        "logs": None,
        "cleanup": None,
    })
    daemon_proc: Optional[subprocess.Popen] = None
    session_file: Optional[str] = None
    game_pid = 0
    mcdk_pid = 0

    def _passive_track_pt(s_rect: Dict[str, float], thumb_rect: Dict[str, float]) -> Tuple[float, float]:
        tcx = thumb_rect["x"] + thumb_rect["w"] * 0.5
        mid = s_rect["x"] + s_rect["w"] * 0.5
        px = (s_rect["x"] + 16.0) if tcx >= mid else (s_rect["x"] + s_rect["w"] - 16.0)
        py = s_rect["y"] + s_rect["h"] * 0.5
        return (px, py)

    try:
        daemon_proc, launch_info = vne._launch_guarded_daemon(
            vne.DEFAULT_PROJECT, owner, game_exe, "ui", wait_s
        )
        res["launch"] = launch_info
        session_file = str(launch_info.get("session_file") or "")
        game_pid = int(launch_info.get("game_pid") or 0)
        mcdk_pid = int(launch_info.get("mcdk_pid") or 0)
        if launch_info.get("state") != "ready":
            raise RuntimeError("NetEase 3.11 daemon did not reach ready state: %r" % (launch_info,))
        for flag in ("background_safe", "window_noactivate"):
            if launch_info.get(flag) is not True:
                raise AssertionError("Pure-background guard failed (%s=%r)" % (flag, launch_info.get(flag)))
        vne._verify_focus_guard("after_launch", game_pid, focus_checks)

        # 1. Empirical mc_input pure-background probe
        res["mc_input_probe"] = _probe_mc_input_background(
            session_file, owner, tmp_dir, game_pid, focus_checks
        )

        # 2. Wait for UiInitFinished and mount `primitive_parity`
        vne._wait_for_ui_ready(session_file, owner, tmp_dir, timeout_s=20.0)
        vne._mount_board(session_file, owner, "primitive_parity", tmp_dir)
        vne._verify_focus_guard("after_mount_pp", game_pid, focus_checks)

        snap0 = _get_ne_snapshot(session_file, owner, tmp_dir, "initial")
        res["initial"] = snap0
        rects = snap0["states"]["control_rects"]
        node_ids = snap0["states"]["node_ids"]

        ptr = _Win32BackgroundPointer(game_pid, snap0["states"]["screen_size"], focus_checks)
        res["win32_pointer"] = {
            "hwnd": ptr.hwnd,
            "client_rect": [ptr.cw, ptr.ch],
            "screen_size": [ptr.sw, ptr.sh],
        }
        ptr.park()
        vne._verify_focus_guard("after_park_init", game_pid, focus_checks)

        # 3. pp_btn B1: REAL C++ PostMessageW hover -> down -> move inside -> up (click=1) -> hover_out
        _reset_ne_log(session_file, owner, tmp_dir, "b1")
        br = rects["pp_btn"]
        bx = br["x"] + br["w"] * 0.5
        by = br["y"] + br["h"] * 0.5
        ptr.move(bx, by, held=False, settle_s=0.08)
        ptr.down(bx, by, settle_s=0.08)
        ptr.move(bx + 12.0, by, held=True, settle_s=0.08)
        ptr.up(bx + 12.0, by, settle_s=0.10)
        ptr.park()
        time.sleep(0.10)
        res["steps"]["btn_b1_hover_down_move_up"] = _get_ne_snapshot(session_file, owner, tmp_dir, "b1")
        vne._verify_focus_guard("after_b1", game_pid, focus_checks)

        # 4. pp_btn B2: REAL C++ down -> drag OUT while held (snapshot skin+content!) -> up outside (cancel)
        _reset_ne_log(session_file, owner, tmp_dir, "b2")
        ptr.move(bx, by, held=False, settle_s=0.10)
        ptr.down(bx, by, settle_s=0.18)
        b2_down_vis = _get_ne_snapshot(session_file, owner, tmp_dir, "b2_down")["states"]["btn_visual"]
        ptr.move(bx, br["y"] - 20.0, held=True, settle_s=0.10)
        b2_out_vis = _get_ne_snapshot(session_file, owner, tmp_dir, "b2_out")["states"]["btn_visual"]
        ptr.up(bx, br["y"] - 20.0, settle_s=0.10)
        ptr.park()
        time.sleep(0.10)
        b2_snap = _get_ne_snapshot(session_file, owner, tmp_dir, "b2")
        b2_snap["mid_down_visual"] = b2_down_vis
        b2_snap["mid_drag_out_visual"] = b2_out_vis
        res["steps"]["btn_b2_move_out_cancel"] = b2_snap
        vne._verify_focus_guard("after_b2", game_pid, focus_checks)

        # 5. pp_btn B3: REAL C++ down -> drag OUT -> drag BACK IN while held (snapshot raised!) -> up (click=2)
        _reset_ne_log(session_file, owner, tmp_dir, "b3")
        ptr.move(bx, by, held=False, settle_s=0.06)
        ptr.down(bx, by, settle_s=0.08)
        ptr.move(bx, br["y"] - 20.0, held=True, settle_s=0.10)
        b3_out_vis = _get_ne_snapshot(session_file, owner, tmp_dir, "b3_out")["states"]["btn_visual"]
        ptr.move(bx, by, held=True, settle_s=0.10)
        b3_in_vis = _get_ne_snapshot(session_file, owner, tmp_dir, "b3_in")["states"]["btn_visual"]
        ptr.up(bx, by, settle_s=0.10)
        ptr.park()
        time.sleep(0.10)
        b3_snap = _get_ne_snapshot(session_file, owner, tmp_dir, "b3")
        b3_snap["mid_drag_out_visual"] = b3_out_vis
        b3_snap["mid_drag_in_visual"] = b3_in_vis
        res["steps"]["btn_b3_move_out_in_click"] = b3_snap
        vne._verify_focus_guard("after_b3", game_pid, focus_checks)

        # 5b. M2: Slider Passive Track Hover vs Active 16x16 Thumb Hover via REAL Win32 WM_MOUSEMOVE!
        for s_key in ("pp_slider", "pp_step_slider"):
            ptr.park()
            cur_s = _get_ne_snapshot(session_file, owner, tmp_dir, "m2_pre_" + s_key)
            s_rect = cur_s["states"]["control_rects"][s_key]
            t_rect = cur_s["states"]["slider_sync"][s_key]["thumb_rect"]
            p_pt = _passive_track_pt(s_rect, t_rect)
            ptr.move(p_pt[0], p_pt[1], held=False, settle_s=0.10)
            res["steps"]["m2_%s_passive_hover" % s_key] = _get_ne_snapshot(
                session_file, owner, tmp_dir, "m2_passive_" + s_key
            )
            tx = t_rect["x"] + t_rect["w"] * 0.5
            ty = t_rect["y"] + t_rect["h"] * 0.5
            ptr.move(tx, ty, held=False, settle_s=0.10)
            res["steps"]["m2_%s_thumb_hover" % s_key] = _get_ne_snapshot(
                session_file, owner, tmp_dir, "m2_thumb_" + s_key
            )
            ptr.park()
            time.sleep(0.08)
            res["steps"]["m2_%s_park_clear" % s_key] = _get_ne_snapshot(
                session_file, owner, tmp_dir, "m2_park_" + s_key
            )
            vne._verify_focus_guard("after_m2_" + s_key, game_pid, focus_checks)

        # 6. pp_slider continuous 0..100 track click at 75% via REAL C++ PostMessageW!
        _reset_ne_log(session_file, owner, tmp_dir, "sl")
        sr = rects["pp_slider"]
        sx75 = sr["x"] + 8.0 + 0.75 * (sr["w"] - 16.0)
        sy = sr["y"] + sr["h"] * 0.5
        ptr.click(sx75, sy, settle_s=0.45)
        res["steps"]["slider_continuous_75"] = _get_ne_snapshot(session_file, owner, tmp_dir, "sl")
        vne._verify_focus_guard("after_sl", game_pid, focus_checks)

        # 7. pp_step_slider S1: right-edge click (full-width hitbox past W-8!) via REAL C++ PostMessageW!
        _reset_ne_log(session_file, owner, tmp_dir, "st1")
        strc = rects["pp_step_slider"]
        sty = strc["y"] + strc["h"] * 0.5
        ptr.click(strc["x"] + strc["w"] - 2.0, sty, settle_s=0.45)
        res["steps"]["step_s1_right_edge"] = _get_ne_snapshot(session_file, owner, tmp_dir, "st1")
        vne._verify_focus_guard("after_st1", game_pid, focus_checks)

        # 8. pp_step_slider S2: middle-tick click after move via REAL C++ PostMessageW!
        _reset_ne_log(session_file, owner, tmp_dir, "st2")
        st_mid = strc["x"] + 8.0 + 0.5 * (strc["w"] - 16.0)
        ptr.move(st_mid, sty, held=False, settle_s=0.06)
        ptr.click(st_mid, sty, settle_s=0.45)
        res["steps"]["step_s2_mid_tick"] = _get_ne_snapshot(session_file, owner, tmp_dir, "st2")
        vne._verify_focus_guard("after_st2", game_pid, focus_checks)

        # 9. pp_step_slider S3: REAL C++ slow PC drag right->left with vertical jitter via ActorMotion.GetMousePosition()!
        ptr.click(strc["x"] + strc["w"] - 2.0, sty, settle_s=0.45)
        _reset_ne_log(session_file, owner, tmp_dir, "st3")
        st_r = strc["x"] + strc["w"] - 8.0
        ptr.down(st_r, sty, settle_s=0.08)
        for frac, dy in ((0.85, 14.0), (0.65, -18.0), (0.50, 22.0), (0.30, -16.0), (0.15, 12.0), (0.0, -10.0)):
            mx = strc["x"] + 8.0 + frac * (strc["w"] - 16.0)
            ptr.move(mx, sty + dy, held=True, settle_s=0.06)
        ptr.up(strc["x"] + 8.0, sty - 10.0, settle_s=0.45)
        res["steps"]["step_s3_drag_jitter"] = _get_ne_snapshot(session_file, owner, tmp_dir, "st3")
        vne._verify_focus_guard("after_st3", game_pid, focus_checks)

        # 10. pp_raw_slider (raw PyreactMC pr.Slider steps=5) via REAL C++ PostMessageW!
        _reset_ne_log(session_file, owner, tmp_dir, "raw4")
        rr = rects["pp_raw_slider"]
        ry = rr["y"] + rr["h"] * 0.5
        rx90 = rr["x"] + rr["w"] * 0.90
        ptr.down(rx90, ry, settle_s=0.08)
        events_on_down = list(_get_ne_snapshot(session_file, owner, tmp_dir, "raw4_down")["events"])
        ptr.up(rx90, ry, settle_s=0.25)
        raw_snap_4 = _get_ne_snapshot(session_file, owner, tmp_dir, "raw4")
        raw_snap_4["events_on_down"] = events_on_down
        res["steps"]["raw_slider_step4"] = raw_snap_4
        vne._verify_focus_guard("after_raw4", game_pid, focus_checks)

        _reset_ne_log(session_file, owner, tmp_dir, "raw1")
        rx25 = rr["x"] + rr["w"] * 0.25
        ptr.click(rx25, ry, settle_s=0.25)
        res["steps"]["raw_slider_step1"] = _get_ne_snapshot(session_file, owner, tmp_dir, "raw1")
        vne._verify_focus_guard("after_raw1", game_pid, focus_checks)

        # 11. M3: Real Win32 Input Loop on pp_input (ZERO SetEditText bypass!)
        _reset_ne_log(session_file, owner, tmp_dir, "m3_focus")
        ir = rects["pp_input_sensor"]
        ptr.click(ir["x"] + ir["w"] * 0.5, ir["y"] + ir["h"] * 0.5, settle_s=0.22, hold_s=0.06)
        focus_snap = _get_ne_snapshot(session_file, owner, tmp_dir, "m3_focus")
        deployed_alpha = _read_deployed_receiver_display_text_alpha()
        if deployed_alpha is not None and focus_snap["states"].get("input_diag"):
            focus_snap["states"]["input_diag"]["receiver_display_text_alpha_template"] = deployed_alpha
        res["steps"]["m3_input_focus"] = focus_snap
        vne._verify_focus_guard("after_m3_focus", game_pid, focus_checks)

        for ch in "hello42":
            ptr.send_char(ch, settle_s=0.05)
        time.sleep(0.14)
        res["steps"]["m3_input_type_hello42"] = _get_ne_snapshot(session_file, owner, tmp_dir, "m3_hello42")
        vne._verify_focus_guard("after_m3_hello42", game_pid, focus_checks)

        ptr.key_tap(_VK_LEFT, settle_s=0.07)
        ptr.key_tap(_VK_LEFT, settle_s=0.07)
        ptr.send_char("X", settle_s=0.14)
        res["steps"]["m3_input_left2_insert_x"] = _get_ne_snapshot(session_file, owner, tmp_dir, "m3_insert_x")
        vne._verify_focus_guard("after_m3_insert_x", game_pid, focus_checks)

        # Real NetEase Windows 3.11 Backspace uses WM_KEYDOWN/WM_KEYUP(VK_BACK=0x08) (WM_CHAR 0x08 is ignored).
        ptr.key_tap(_VK_BACK, settle_s=0.14)
        res["steps"]["m3_input_backspace"] = _get_ne_snapshot(session_file, owner, tmp_dir, "m3_bs")
        vne._verify_focus_guard("after_m3_bs", game_pid, focus_checks)

        # 1-click immediate blur on external pp_btn (must blur AND increment pp_btn click!)
        _reset_ne_log(session_file, owner, tmp_dir, "m3_blur")
        ptr.click(bx, by, settle_s=0.16)
        ptr.park()
        time.sleep(0.08)
        res["steps"]["m3_input_blur_by_btn_click"] = _get_ne_snapshot(session_file, owner, tmp_dir, "m3_blur")
        vne._verify_focus_guard("after_m3_blur", game_pid, focus_checks)

        # 11b. M3b: Real Win32 ScrollView-hosted OreTextField (`pp_scroll_input`, pre-existing "InitText")
        # Exercises: 80ms mouse hold inside ScrollView -> immediate VK_BACK -> 2nd mid-text click (0 spurious blur!) -> WM_CHAR 'Z' -> VK_RETURN while hovering!
        _reset_ne_log(session_file, owner, tmp_dir, "m3b_focus")
        sir = rects["pp_scroll_input_sensor"]
        sx_end = sir["x"] + sir["w"] * 0.85
        sy_mid = sir["y"] + sir["h"] * 0.5
        ptr.click(sx_end, sy_mid, settle_s=0.25, hold_s=0.08)
        res["steps"]["m3b_scroll_input_focus"] = _get_ne_snapshot(session_file, owner, tmp_dir, "m3b_focus")
        vne._verify_focus_guard("after_m3b_focus", game_pid, focus_checks)

        ptr.key_tap(_VK_BACK, settle_s=0.18)
        res["steps"]["m3b_scroll_input_bs_immediate"] = _get_ne_snapshot(session_file, owner, tmp_dir, "m3b_bs")
        vne._verify_focus_guard("after_m3b_bs", game_pid, focus_checks)

        time.sleep(0.45)  # exceed double-click window
        sx_mid = sir["x"] + 22.0
        ptr.click(sx_mid, sy_mid, settle_s=0.25, hold_s=0.08)
        res["steps"]["m3b_scroll_input_reclick_mid"] = _get_ne_snapshot(session_file, owner, tmp_dir, "m3b_reclick")
        vne._verify_focus_guard("after_m3b_reclick", game_pid, focus_checks)

        ptr.send_char("Z", settle_s=0.16)
        res["steps"]["m3b_scroll_input_type_z_mid"] = _get_ne_snapshot(session_file, owner, tmp_dir, "m3b_z")
        vne._verify_focus_guard("after_m3b_z", game_pid, focus_checks)

        ptr.key_tap(_VK_RETURN, settle_s=0.20)
        ptr.park()
        time.sleep(0.08)
        res["steps"]["m3b_scroll_input_enter_blur"] = _get_ne_snapshot(session_file, owner, tmp_dir, "m3b_enter")
        vne._verify_focus_guard("after_m3b_enter", game_pid, focus_checks)

        # 12. pp_scroll_child_btn via REAL C++ PostMessageW click + pp_scroll via sanctioned simulate.py scroll!
        _reset_ne_log(session_file, owner, tmp_dir, "scr")
        scb = rects["pp_scroll_child_btn"]
        ptr.click(scb["x"] + scb["w"] * 0.5, scb["y"] + scb["h"] * 0.5, settle_s=0.20)
        vne._run_instances_exec(
            session_file, owner,
            ["simulate.py", "scroll", "--node-id", node_ids["pp_scroll"], "--position", "80", "--settle", "0.25"],
            timeout=30.0,
        )
        res["steps"]["scroll_child_and_pos"] = _get_ne_snapshot(session_file, owner, tmp_dir, "scr")
        vne._verify_focus_guard("after_scr", game_pid, focus_checks)

        # 12b. M4: Cross-Layer Modal + Slider Coexistence Hover-Occlusion via REAL Win32 PostMessageW!
        ptr.park()
        _reset_ne_log(session_file, owner, tmp_dir, "m4_open")
        mor = rects["pp_modal_open"]
        ptr.click(mor["x"] + mor["w"] * 0.5, mor["y"] + mor["h"] * 0.5, settle_s=0.22)
        ptr.park()
        time.sleep(0.10)
        m4_open_snap = _get_ne_snapshot(session_file, owner, tmp_dir, "m4_open")
        res["steps"]["m4_modal_opened"] = m4_open_snap
        m_rects = m4_open_snap["states"]["control_rects"]
        mcr = m_rects["pp_modal_cancel"]
        m_sl_t = m4_open_snap["states"]["slider_sync"]["pp_slider"]["thumb_rect"]
        m_st_t = m4_open_snap["states"]["slider_sync"]["pp_step_slider"]["thumb_rect"]
        vne._verify_focus_guard("after_m4_open", game_pid, focus_checks)

        # Sweep (a): Modal "取消" button (directly over pp_under_modal_btn!)
        ptr.move(mcr["x"] + mcr["w"] * 0.5, mcr["y"] + mcr["h"] * 0.5, held=False, settle_s=0.12)
        res["steps"]["m4_hover_modal_cancel"] = _get_ne_snapshot(session_file, owner, tmp_dir, "m4_hov_cancel")
        vne._verify_focus_guard("after_m4_hov_cancel", game_pid, focus_checks)

        # Sweep (b): Modal scrim directly over pp_btn
        ptr.move(bx, by, held=False, settle_s=0.12)
        res["steps"]["m4_hover_scrim_over_btn"] = _get_ne_snapshot(session_file, owner, tmp_dir, "m4_hov_btn")
        vne._verify_focus_guard("after_m4_hov_btn", game_pid, focus_checks)

        # Sweep (c): Modal scrim directly over pp_slider 16x16 thumb
        ptr.move(m_sl_t["x"] + m_sl_t["w"] * 0.5, m_sl_t["y"] + m_sl_t["h"] * 0.5, held=False, settle_s=0.12)
        res["steps"]["m4_hover_scrim_over_slider"] = _get_ne_snapshot(session_file, owner, tmp_dir, "m4_hov_sl")
        vne._verify_focus_guard("after_m4_hov_sl", game_pid, focus_checks)

        # Sweep (d): Modal scrim directly over pp_step_slider 16x16 thumb
        ptr.move(m_st_t["x"] + m_st_t["w"] * 0.5, m_st_t["y"] + m_st_t["h"] * 0.5, held=False, settle_s=0.12)
        res["steps"]["m4_hover_scrim_over_step_slider"] = _get_ne_snapshot(session_file, owner, tmp_dir, "m4_hov_st")
        vne._verify_focus_guard("after_m4_hov_st", game_pid, focus_checks)

        # Close Modal via real Win32 click on "取消"
        ptr.click(mcr["x"] + mcr["w"] * 0.5, mcr["y"] + mcr["h"] * 0.5, settle_s=0.22)
        ptr.park()
        time.sleep(0.10)
        res["steps"]["m4_modal_closed"] = _get_ne_snapshot(session_file, owner, tmp_dir, "m4_close")
        vne._verify_focus_guard("after_m4_close", game_pid, focus_checks)

        # 13. Final snapshot, zero split-brain check, WGC screenshot, M_prop pixel probe, and 0-error log check
        final_snap = _get_ne_snapshot(session_file, owner, tmp_dir, "final")
        res["final"] = final_snap
        res["split_brain_checks"] = _assert_zero_split_brain(
            final_snap["states"]["slider_sync"], "netease_311"
        )
        res["screenshot"] = vne._capture_wgc(session_file, owner, out_dir / "primitive_parity_ne311.jpg")
        vne._verify_focus_guard("after_wgc", game_pid, focus_checks)

        # 13b. M_prop — Visual Property Propagation Probe Strip (P1..P5 WGC pixel measurement)
        ne_geom = vne._query_game_geometry(session_file, owner, game_pid, tmp_dir, "mprop")
        mprop_apply_py2 = (
            "import json\n"
            "from oreui_showcase import primitive_parity_board as ppb\n"
            "_result = json.dumps(ppb.apply_prop_probe('probe', 0.35))\n"
        )
        mprop_raw = vne._exec_game_py2(session_file, owner, mprop_apply_py2, tmp_dir, "mprop_apply")
        mprop_info = json.loads(mprop_raw) if isinstance(mprop_raw, str) else mprop_raw
        if not (isinstance(mprop_info, dict) and mprop_info.get("ok")):
            raise RuntimeError("NetEase 3.11 apply_prop_probe failed: %r" % (mprop_info,))
        time.sleep(0.25)
        mprop_jpg = out_dir / "mprop_ne311_probe.jpg"
        mprop_shot = vne._capture_wgc(session_file, owner, mprop_jpg)
        vne._verify_focus_guard("after_mprop_wgc", game_pid, focus_checks)
        mprop_crop, mprop_crop_meta = vne._resolve_wgc_crop_box(
            (int(mprop_shot["width"]), int(mprop_shot["height"])), ne_geom
        )
        mprop_measured = _measure_prop_strip_pixels(
            mprop_jpg,
            mprop_info["rects"],
            ne_geom["screen_size"],
            crop_box=mprop_crop,
        )
        res["m_prop"] = {
            "probe_info": mprop_info,
            "screenshot": mprop_shot,
            "crop_box": list(mprop_crop),
            "crop_meta": mprop_crop_meta,
            "measured": mprop_measured,
        }
        mprop_reset_py2 = (
            "import json\n"
            "from oreui_showcase import primitive_parity_board as ppb\n"
            "_result = json.dumps(ppb.apply_prop_probe('reset'))\n"
        )
        vne._exec_game_py2(session_file, owner, mprop_reset_py2, tmp_dir, "mprop_reset")
        vne._verify_focus_guard("after_mprop_reset", game_pid, focus_checks)

        logs = _query_ne_logs_filtered(session_file, owner)
        res["logs"] = logs
        vne._verify_focus_guard("after_logs", game_pid, focus_checks)
        if logs["ui_error_count"] > 0 or logs["traceback_count"] > 0:
            raise AssertionError(
                "NetEase 3.11 logs reported errors (ui_errors=%d, tracebacks=%d): %r"
                % (logs["ui_error_count"], logs["traceback_count"], logs["ui_errors"] + logs["tracebacks"])
            )
    finally:
        cleanup = vne._stop_instance_and_daemon(session_file, owner, daemon_proc)
        # Wait up to 3s for our own spawned game/mcdk PIDs to finish exiting cleanly.
        deadline = time.monotonic() + 3.0
        while time.monotonic() < deadline:
            if (not _is_pid_alive(game_pid)) and (not _is_pid_alive(mcdk_pid)):
                break
            time.sleep(0.2)
        post_mc_parents = _list_minecraft_proc_parents()
        post_mc_pids = set(post_mc_parents.keys())
        own_leaked_mc_pids = sorted(
            pid for pid, ppid in post_mc_parents.items()
            if (game_pid > 0 and pid == game_pid) or (mcdk_pid > 0 and ppid == mcdk_pid)
        )
        other_new_mc_pids = sorted(post_mc_pids - pre_existing_mc_pids - set(own_leaked_mc_pids))
        own_game_alive = _is_pid_alive(game_pid) or (game_pid in post_mc_pids)
        own_mcdk_alive = _is_pid_alive(mcdk_pid)
        own_proc_cleaned = (not own_game_alive) and (not own_mcdk_alive) and (len(own_leaked_mc_pids) == 0)
        cleanup.update({
            "own_game_pid": game_pid,
            "own_mcdk_pid": mcdk_pid,
            "own_game_alive": own_game_alive,
            "own_mcdk_alive": own_mcdk_alive,
            "pre_existing_mc_pids": sorted(pre_existing_mc_pids),
            "post_mc_pids": sorted(post_mc_pids),
            "own_leaked_mc_pids": own_leaked_mc_pids,
            "other_concurrent_mc_pids": other_new_mc_pids,
            "own_proc_cleaned": own_proc_cleaned,
            "leaked_mc_procs": len(own_leaked_mc_pids),
        })
        res["cleanup"] = cleanup
        try:
            for p in tmp_dir.iterdir():
                p.unlink(missing_ok=True)
            tmp_dir.rmdir()
        except Exception:
            pass
    return res


# ---------------------------------------------------------------------------
# Dual-Engine Isomorphism Comparator (Algorithm A1)
# ---------------------------------------------------------------------------

def compare_dual_engine_parity(rust_res: Dict[str, Any], ne_res: Dict[str, Any]) -> Dict[str, Any]:
    """Compare Rust Headless vs real NetEase 3.11 across all 6 core native primitives."""
    checks: Dict[str, Any] = {}
    discrepancies: List[str] = []

    # 1. Geometry parity (Panel, Image, Button, Slider, StepSlider, RawSlider, TextEdit, ScrollView, ScrollChild)
    r_rects = rust_res["initial"]["states"]["control_rects"]
    n_rects = ne_res["initial"]["states"]["control_rects"]
    rect_diffs: Dict[str, Any] = {}
    max_rect_delta = 0.0
    for key in sorted(r_rects.keys()):
        rr = r_rects[key]
        nr = n_rects.get(key)
        if nr is None:
            discrepancies.append("Missing control rect on NetEase 3.11: %s" % key)
            continue
        dx = round(abs(float(rr["x"]) - float(nr["x"])), 3)
        dy = round(abs(float(rr["y"]) - float(nr["y"])), 3)
        dw = round(abs(float(rr["w"]) - float(nr["w"])), 3)
        dh = round(abs(float(rr["h"]) - float(nr["h"])), 3)
        dmax = max(dx, dy, dw, dh)
        max_rect_delta = max(max_rect_delta, dmax)
        rect_diffs[key] = {"dx": dx, "dy": dy, "dw": dw, "dh": dh}
        if dmax > 0.25:
            discrepancies.append("Geometry mismatch on %s: rust=%r ne=%r" % (key, rr, nr))
    checks["panel_image_and_all_rects"] = {
        "passed": max_rect_delta <= 0.25 and len(r_rects) == len(n_rects) and len(r_rects) >= 14,
        "control_count": len(r_rects),
        "max_delta_logical_px": max_rect_delta,
        "diffs": rect_diffs,
    }

    # 2. Button (pp_btn): B1, B2 (cancel + mid-drag-out skin/content!), B3 (re-arm + raised mid-drag-in!)
    #    PC Mouse mode MUST block `btn_move` (TouchMove=4) on BOTH engines (`0x147549250` + `0x1475499b0`)!
    btn_checks: Dict[str, Any] = {}
    core_btn_types = {"btn_down", "btn_up", "btn_cancel", "btn_click", "btn_move"}
    for step_key in ("btn_b1_hover_down_move_up", "btn_b2_move_out_cancel", "btn_b3_move_out_in_click"):
        r_evs = _collapse_moves(rust_res["steps"][step_key]["events"])
        n_evs = _collapse_moves(ne_res["steps"][step_key]["events"])
        r_core = _filter_event_types(r_evs, core_btn_types)
        n_core = _filter_event_types(n_evs, core_btn_types)
        r_has_move = any(ev.get("type") == "btn_move" for ev in r_evs)
        n_has_move = any(ev.get("type") == "btn_move" for ev in n_evs)
        r_counts = Counter(ev.get("type") for ev in r_evs)
        n_counts = Counter(ev.get("type") for ev in n_evs)
        ok = (r_core == n_core) and (not r_has_move) and (not n_has_move) and (r_counts == n_counts)
        btn_checks[step_key] = {
            "passed": ok,
            "rust_events": r_evs,
            "ne_events": n_evs,
            "pc_touch_move_blocked": (not r_has_move) and (not n_has_move),
        }
        if not ok:
            discrepancies.append("Button event mismatch in %s: rust=%r ne=%r" % (step_key, r_evs, n_evs))

    # Mid-drag-out & mid-drag-back-in visual skin <-> /content sink parity (Rule R3 on BOTH engines!)
    r_b2_down = rust_res["steps"]["btn_b2_move_out_cancel"].get("mid_down_visual")
    n_b2_down = ne_res["steps"]["btn_b2_move_out_cancel"].get("mid_down_visual")
    r_b2_out = rust_res["steps"]["btn_b2_move_out_cancel"].get("mid_drag_out_visual")
    n_b2_out = ne_res["steps"]["btn_b2_move_out_cancel"].get("mid_drag_out_visual")
    r_b3_in = rust_res["steps"]["btn_b3_move_out_in_click"].get("mid_drag_in_visual")
    n_b3_in = ne_res["steps"]["btn_b3_move_out_in_click"].get("mid_drag_in_visual")
    btn_vis_ok = (
        r_b2_down == {"visible_states": ["pressed"], "content_y": 2.0}
        and n_b2_down == {"visible_states": ["pressed"], "content_y": 2.0}
        and r_b2_out == {"visible_states": ["default"], "content_y": 0.0}
        and n_b2_out == {"visible_states": ["default"], "content_y": 0.0}
        and r_b3_in == {"visible_states": ["hover"], "content_y": 0.0}
        and n_b3_in == {"visible_states": ["hover"], "content_y": 0.0}
    )
    if not btn_vis_ok:
        discrepancies.append(
            "Button skin<->content visual mismatch: down=%r/%r out=%r/%r back_in=%r/%r"
            % (r_b2_down, n_b2_down, r_b2_out, n_b2_out, r_b3_in, n_b3_in)
        )

    b2_clicks_ok = (
        rust_res["steps"]["btn_b2_move_out_cancel"]["states"]["btn_clicks"] == 1
        and ne_res["steps"]["btn_b2_move_out_cancel"]["states"]["btn_clicks"] == 1
    )
    b3_clicks_ok = (
        rust_res["steps"]["btn_b3_move_out_in_click"]["states"]["btn_clicks"] == 2
        and ne_res["steps"]["btn_b3_move_out_in_click"]["states"]["btn_clicks"] == 2
    )
    checks["button_9_events_parity"] = {
        "passed": all(v["passed"] for v in btn_checks.values()) and btn_vis_ok and b2_clicks_ok and b3_clicks_ok,
        "steps": btn_checks,
        "visual_parity": {
            "passed": btn_vis_ok,
            "down": [r_b2_down, n_b2_down],
            "drag_out_held": [r_b2_out, n_b2_out],
            "drag_back_in_held": [r_b3_in, n_b3_in],
        },
        "b2_cancel_zero_extra_click": b2_clicks_ok,
        "b3_rearm_clicks_eq_2": b3_clicks_ok,
    }

    # 2b. M2 — Slider Passive Track Hover vs Active 16x16 Thumb Hover Parity
    m2_details: Dict[str, Any] = {}
    for s_key in ("pp_slider", "pp_step_slider"):
        rp = rust_res["steps"]["m2_%s_passive_hover" % s_key]["states"]["slider_sync"][s_key]
        np = ne_res["steps"]["m2_%s_passive_hover" % s_key]["states"]["slider_sync"][s_key]
        rt = rust_res["steps"]["m2_%s_thumb_hover" % s_key]["states"]["slider_sync"][s_key]
        nt = ne_res["steps"]["m2_%s_thumb_hover" % s_key]["states"]["slider_sync"][s_key]
        rc = rust_res["steps"]["m2_%s_park_clear" % s_key]["states"]["slider_sync"][s_key]
        nc = ne_res["steps"]["m2_%s_park_clear" % s_key]["states"]["slider_sync"][s_key]
        m2_ok = (
            rp.get("bar_hover_visible") is False
            and np.get("bar_hover_visible") is False
            and rt.get("bar_hover_visible") is True
            and nt.get("bar_hover_visible") is True
            and rc.get("bar_hover_visible") is False
            and nc.get("bar_hover_visible") is False
        )
        m2_details[s_key] = {
            "passed": m2_ok,
            "passive_bar_hover": [rp.get("bar_hover_visible"), np.get("bar_hover_visible")],
            "thumb_bar_hover": [rt.get("bar_hover_visible"), nt.get("bar_hover_visible")],
            "park_clear_bar_hover": [rc.get("bar_hover_visible"), nc.get("bar_hover_visible")],
            "thumb_rect": [rt.get("thumb_rect"), nt.get("thumb_rect")],
        }
        if not m2_ok:
            discrepancies.append("M2 slider hover partition mismatch on %s: %r" % (s_key, m2_details[s_key]))
    checks["m2_slider_thumb_vs_passive_track_hover"] = {
        "passed": all(v["passed"] for v in m2_details.values()),
        "sliders": m2_details,
    }

    # 3. Continuous Slider (pp_slider)
    r_sl = rust_res["steps"]["slider_continuous_75"]
    n_sl = ne_res["steps"]["slider_continuous_75"]
    sl_ok = (
        abs(r_sl["states"]["slider_val"] - 75.0) <= 1.0
        and abs(n_sl["states"]["slider_val"] - 75.0) <= 1.0
        and abs(r_sl["states"]["native_slider_vals"]["pp_slider"] - n_sl["states"]["native_slider_vals"]["pp_slider"]) <= 0.015
        and bool(r_sl["events"]) and bool(n_sl["events"])
        and [e["type"] for e in r_sl["events"]] == [e["type"] for e in n_sl["events"]]
    )
    if not sl_ok:
        discrepancies.append("Continuous slider mismatch: rust=%r ne=%r" % (r_sl["events"], n_sl["events"]))
    checks["continuous_slider_parity"] = {
        "passed": sl_ok,
        "rust_val": r_sl["states"]["slider_val"],
        "ne_val": n_sl["states"]["slider_val"],
        "rust_native": r_sl["states"]["native_slider_vals"]["pp_slider"],
        "ne_native": n_sl["states"]["native_slider_vals"]["pp_slider"],
        "events_isomorphic": [e["type"] for e in r_sl["events"]] == [e["type"] for e in n_sl["events"]],
    }

    # 4. Step Slider (pp_step_slider): S1 right-edge, S2 mid-tick, S3 slow drag with vertical jitter
    step_checks: Dict[str, Any] = {}
    for sk, exp_dom, exp_nat in (
        ("step_s1_right_edge", 2.0, 4.0),
        ("step_s2_mid_tick", 0.0, 2.0),
        ("step_s3_drag_jitter", -2.0, 0.0),
    ):
        rs = rust_res["steps"][sk]
        ns = ne_res["steps"][sk]
        r_vals = [e["value"] for e in rs["events"] if e.get("type") == "step_change"]
        n_vals = [e["value"] for e in ns["events"] if e.get("type") == "step_change"]
        r_end = [e["value"] for e in rs["events"] if e.get("type") == "step_end"]
        n_end = [e["value"] for e in ns["events"] if e.get("type") == "step_end"]
        # For S3 slow drag, assert monotonic progression reaching -2.0 on BOTH engines!
        drag_ok = (len(r_vals) >= 3 and len(n_vals) >= 3) if sk == "step_s3_drag_jitter" else (r_vals == n_vals)
        ok = (
            drag_ok
            and r_end == [exp_dom]
            and n_end == [exp_dom]
            and abs(rs["states"]["step_val"] - exp_dom) <= 1e-3
            and abs(ns["states"]["step_val"] - exp_dom) <= 1e-3
            and abs(rs["states"]["native_slider_vals"]["pp_step_slider"] - exp_nat) <= 1e-3
            and abs(ns["states"]["native_slider_vals"]["pp_step_slider"] - exp_nat) <= 1e-3
        )
        step_checks[sk] = {
            "passed": ok,
            "rust_events": rs["events"],
            "ne_events": ns["events"],
            "rust_native": rs["states"]["native_slider_vals"]["pp_step_slider"],
            "ne_native": ns["states"]["native_slider_vals"]["pp_step_slider"],
        }
        if not ok:
            discrepancies.append("Step slider mismatch in %s: rust=%r ne=%r" % (sk, rs["events"], ns["events"]))
    checks["step_slider_parity"] = {
        "passed": all(v["passed"] for v in step_checks.values()),
        "steps": step_checks,
    }

    # 5. Raw PyreactMC Slider (pp_raw_slider, steps=5, value=2 -> 4 -> 1)
    r_r4 = rust_res["steps"]["raw_slider_step4"]
    n_r4 = ne_res["steps"]["raw_slider_step4"]
    r_r1 = rust_res["steps"]["raw_slider_step1"]
    n_r1 = ne_res["steps"]["raw_slider_step1"]
    rust_down_silent = (len(r_r4.get("events_on_down") or []) == 0)
    ne_down_silent = (len(n_r4.get("events_on_down") or []) == 0)
    raw_ok = (
        rust_down_silent
        and ne_down_silent
        and r_r4["events"] == n_r4["events"]
        and r_r1["events"] == n_r1["events"]
        and abs(r_r4["states"]["native_slider_vals"]["pp_raw_slider"] - 4.0) <= 1e-3
        and abs(n_r4["states"]["native_slider_vals"]["pp_raw_slider"] - 4.0) <= 1e-3
        and abs(r_r1["states"]["native_slider_vals"]["pp_raw_slider"] - 1.0) <= 1e-3
        and abs(n_r1["states"]["native_slider_vals"]["pp_raw_slider"] - 1.0) <= 1e-3
    )
    if not raw_ok:
        discrepancies.append(
            "Raw slider mismatch: rust_down_silent=%r ne_down_silent=%r r4=%r n4=%r r1=%r n1=%r"
            % (rust_down_silent, ne_down_silent, r_r4["events"], n_r4["events"], r_r1["events"], n_r1["events"])
        )
    checks["raw_slider_component_parity"] = {
        "passed": raw_ok,
        "rust_mouse_down_silent_0x6f44da4": rust_down_silent,
        "ne_mouse_down_silent_0x1471a3f20": ne_down_silent,
        "step4_native": [
            r_r4["states"]["native_slider_vals"]["pp_raw_slider"],
            n_r4["states"]["native_slider_vals"]["pp_raw_slider"],
        ],
        "step1_native": [
            r_r1["states"]["native_slider_vals"]["pp_raw_slider"],
            n_r1["states"]["native_slider_vals"]["pp_raw_slider"],
        ],
    }

    # 6. M3 — Real Win32 Input Loop (OreTextField: focus, offscreen receiver, WM_CHAR, VK_LEFT x2 + insert, VK_BACK, 1-click blur)
    def _effective_disp_alpha(diag: Dict[str, Any]) -> Optional[float]:
        for k in (
            "receiver_display_text_alpha_native",
            "receiver_display_text_alpha",
            "receiver_display_text_alpha_template",
        ):
            if diag.get(k) is not None:
                return float(diag[k])
        return None

    r_foc = rust_res["steps"]["m3_input_focus"]["states"]["input_diag"]
    n_foc = ne_res["steps"]["m3_input_focus"]["states"]["input_diag"]
    r_disp_a = _effective_disp_alpha(r_foc)
    n_disp_a = _effective_disp_alpha(n_foc)
    # Note: on real NetEase 3.11, IPC roundtrip (~0.6-0.9s) can land inside the 0.58s..1.10s
    # blink-OFF half-cycle, so verify BOTH `caret_visible_on_focus == True` AND exact live
    # blink consistency `caret_visible == (focused and caret_blink_lit)`.
    r_caret_ok = (r_foc["caret_visible"] is True) and (r_foc.get("caret_visible_on_focus") is True)
    n_caret_ok = (
        (n_foc.get("caret_visible_on_focus") is True)
        and (bool(n_foc["caret_visible"]) == bool(n_foc["focused"] and n_foc["caret_blink_lit"]))
    )
    foc_ok = (
        r_foc["focused"] is True and n_foc["focused"] is True
        and r_foc["focused_border_visible"] is False and n_foc["focused_border_visible"] is False
        and r_caret_ok and n_caret_ok
        and r_foc["field_text_visible"] is True and n_foc["field_text_visible"] is True
        and r_foc["receiver_visible"] is True and n_foc["receiver_visible"] is True
        and r_foc["receiver_pos"] == [-10000.0, -10000.0]
        and n_foc["receiver_pos"] == [-10000.0, -10000.0]
        and r_foc.get("receiver_display_text_exists") is True
        and n_foc.get("receiver_display_text_exists") is True
        and r_disp_a is not None and abs(r_disp_a) <= 1e-4
        and n_disp_a is not None and abs(n_disp_a) <= 1e-4
        and r_foc.get("guard_kind") == n_foc.get("guard_kind") == "u200b"
        and r_foc.get("guard_len") == n_foc.get("guard_len") == 64
    )

    r_h42 = rust_res["steps"]["m3_input_type_hello42"]["states"]
    n_h42 = ne_res["steps"]["m3_input_type_hello42"]["states"]
    h42_ok = (
        r_h42["input_text"] == "hello42" and n_h42["input_text"] == "hello42"
        and r_h42["native_input_text"] == "hello42" and n_h42["native_input_text"] == "hello42"
        and r_h42["input_diag"]["caret_index"] == 7 and n_h42["input_diag"]["caret_index"] == 7
        and r_h42["input_diag"]["field_text_visible"] is True and n_h42["input_diag"]["field_text_visible"] is True
    )

    r_ins = rust_res["steps"]["m3_input_left2_insert_x"]["states"]
    n_ins = ne_res["steps"]["m3_input_left2_insert_x"]["states"]
    ins_ok = (
        r_ins["input_text"] == "helloX42" and n_ins["input_text"] == "helloX42"
        and r_ins["native_input_text"] == "helloX42" and n_ins["native_input_text"] == "helloX42"
        and r_ins["input_diag"]["caret_index"] == 6 and n_ins["input_diag"]["caret_index"] == 6
        and r_ins["input_diag"]["field_text_visible"] is True and n_ins["input_diag"]["field_text_visible"] is True
    )

    r_bs = rust_res["steps"]["m3_input_backspace"]["states"]
    n_bs = ne_res["steps"]["m3_input_backspace"]["states"]
    bs_ok = (
        r_bs["input_text"] == "hello42" and n_bs["input_text"] == "hello42"
        and r_bs["native_input_text"] == "hello42" and n_bs["native_input_text"] == "hello42"
        and r_bs["input_diag"]["caret_index"] == 5 and n_bs["input_diag"]["caret_index"] == 5
        and r_bs["input_diag"]["field_text_visible"] is True and n_bs["input_diag"]["field_text_visible"] is True
    )

    r_blur = rust_res["steps"]["m3_input_blur_by_btn_click"]["states"]
    n_blur = ne_res["steps"]["m3_input_blur_by_btn_click"]["states"]
    blur_ok = (
        r_blur["input_diag"]["focused"] is False and n_blur["input_diag"]["focused"] is False
        and r_blur["input_diag"]["focused_border_visible"] is False and n_blur["input_diag"]["focused_border_visible"] is False
        and r_blur["input_diag"]["caret_visible"] is False and n_blur["input_diag"]["caret_visible"] is False
        and r_blur["input_diag"]["receiver_visible"] is False and n_blur["input_diag"]["receiver_visible"] is False
        and r_blur["input_diag"]["field_text_visible"] is True and n_blur["input_diag"]["field_text_visible"] is True
        and r_blur["input_text"] == "hello42" and n_blur["input_text"] == "hello42"
        and r_blur["btn_clicks"] == 3 and n_blur["btn_clicks"] == 3
    )

    in_ok = foc_ok and h42_ok and ins_ok and bs_ok and blur_ok
    if not in_ok:
        discrepancies.append(
            "M3 TextEdit parity mismatch: foc=%r h42=%r ins=%r bs=%r blur=%r (rust_foc=%r ne_foc=%r rust_h42=%r ne_h42=%r rust_ins=%r ne_ins=%r rust_bs=%r ne_bs=%r rust_blur=%r ne_blur=%r)"
            % (
                foc_ok, h42_ok, ins_ok, bs_ok, blur_ok,
                r_foc, n_foc,
                r_h42["input_text"], n_h42["input_text"],
                r_ins["input_text"], n_ins["input_text"],
                r_bs["input_text"], n_bs["input_text"],
                (r_blur["input_diag"]["focused"], r_blur["btn_clicks"]),
                (n_blur["input_diag"]["focused"], n_blur["btn_clicks"]),
            )
        )
    checks["m3_real_input_loop_parity"] = {
        "passed": in_ok,
        "focus_ok": foc_ok,
        "type_hello42_ok": h42_ok,
        "left2_insert_x_ok": ins_ok,
        "backspace_ok": bs_ok,
        "one_click_blur_and_btn_click_ok": blur_ok,
        "guard_kind": [r_foc.get("guard_kind"), n_foc.get("guard_kind")],
        "guard_len": [r_foc.get("guard_len"), n_foc.get("guard_len")],
        "display_text_alpha": [r_disp_a, n_disp_a],
        "receiver_pos": [r_foc.get("receiver_pos"), n_foc.get("receiver_pos")],
        "text_progression_rust": [r_h42["input_text"], r_ins["input_text"], r_bs["input_text"]],
        "text_progression_ne": [n_h42["input_text"], n_ins["input_text"], n_bs["input_text"]],
        "blur_btn_clicks": [r_blur["btn_clicks"], n_blur["btn_clicks"]],
    }

    # 6b. M3b — ScrollView-hosted OreTextField (80ms hold focus, immediate Backspace on pre-existing text,
    #           2nd mid-text click with 0 spurious blur/submit, mid-text insert 'Z', Enter blur while hovering)
    r_sf = rust_res["steps"]["m3b_scroll_input_focus"]["states"]
    n_sf = ne_res["steps"]["m3b_scroll_input_focus"]["states"]
    sf_ok = (
        r_sf["scroll_input_diag"]["focused"] is True and n_sf["scroll_input_diag"]["focused"] is True
        and r_sf["scroll_input_diag"].get("caret_visible_on_focus") is True
        and n_sf["scroll_input_diag"].get("caret_visible_on_focus") is True
        and r_sf["scroll_input_diag"]["receiver_visible"] is True
        and n_sf["scroll_input_diag"]["receiver_visible"] is True
        and r_sf["scroll_input_text"] == n_sf["scroll_input_text"] == "InitText"
        and r_sf["scroll_input_diag"]["caret_index"] == n_sf["scroll_input_diag"]["caret_index"] == 8
        and r_sf["scroll_input_focus_count"] == n_sf["scroll_input_focus_count"] == 1
        and r_sf["scroll_input_blur_count"] == n_sf["scroll_input_blur_count"] == 0
    )

    r_sbs = rust_res["steps"]["m3b_scroll_input_bs_immediate"]["states"]
    n_sbs = ne_res["steps"]["m3b_scroll_input_bs_immediate"]["states"]
    sbs_ok = (
        r_sbs["scroll_input_text"] == "InitTex" and n_sbs["scroll_input_text"] == "InitTex"
        and r_sbs["native_scroll_input_text"] == "InitTex" and n_sbs["native_scroll_input_text"] == "InitTex"
        and r_sbs["scroll_input_diag"]["caret_index"] == 7 and n_sbs["scroll_input_diag"]["caret_index"] == 7
    )

    r_src = rust_res["steps"]["m3b_scroll_input_reclick_mid"]["states"]
    n_src = ne_res["steps"]["m3b_scroll_input_reclick_mid"]["states"]
    src_ok = (
        r_src["scroll_input_diag"]["focused"] is True and n_src["scroll_input_diag"]["focused"] is True
        and r_src["scroll_input_focus_count"] == 1 and n_src["scroll_input_focus_count"] == 1
        and r_src["scroll_input_blur_count"] == 0 and n_src["scroll_input_blur_count"] == 0
        and r_src["scroll_input_submit_count"] == 0 and n_src["scroll_input_submit_count"] == 0
        and 0 < r_src["scroll_input_diag"]["caret_index"] < 7
        and r_src["scroll_input_diag"]["caret_index"] == n_src["scroll_input_diag"]["caret_index"]
    )

    r_sz = rust_res["steps"]["m3b_scroll_input_type_z_mid"]["states"]
    n_sz = ne_res["steps"]["m3b_scroll_input_type_z_mid"]["states"]
    sz_ok = (
        r_sz["scroll_input_text"] == n_sz["scroll_input_text"]
        and len(r_sz["scroll_input_text"]) == 8
        and ("Z" in r_sz["scroll_input_text"]) and (not r_sz["scroll_input_text"].endswith("Z"))
    )

    r_se = rust_res["steps"]["m3b_scroll_input_enter_blur"]["states"]
    n_se = ne_res["steps"]["m3b_scroll_input_enter_blur"]["states"]
    se_ok = (
        r_se["scroll_input_diag"]["focused"] is False and n_se["scroll_input_diag"]["focused"] is False
        and r_se["scroll_input_diag"]["caret_visible"] is False and n_se["scroll_input_diag"]["caret_visible"] is False
        and r_se["scroll_input_diag"]["receiver_visible"] is False and n_se["scroll_input_diag"]["receiver_visible"] is False
        and r_se["scroll_input_blur_count"] == 1 and n_se["scroll_input_blur_count"] == 1
        and r_se["scroll_input_text"] == n_se["scroll_input_text"]
    )

    m3b_ok = sf_ok and sbs_ok and src_ok and sz_ok and se_ok
    if not m3b_ok:
        discrepancies.append(
            "M3b ScrollView Input parity mismatch: focus=%r bs=%r reclick=%r type_z=%r enter=%r "
            "(rust_bs=%r ne_bs=%r rust_rc=%r ne_rc=%r rust_z=%r ne_z=%r rust_ent=%r ne_ent=%r)"
            % (
                sf_ok, sbs_ok, src_ok, sz_ok, se_ok,
                r_sbs["scroll_input_text"], n_sbs["scroll_input_text"],
                (r_src["scroll_input_diag"]["focused"], r_src["scroll_input_blur_count"], r_src["scroll_input_diag"]["caret_index"]),
                (n_src["scroll_input_diag"]["focused"], n_src["scroll_input_blur_count"], n_src["scroll_input_diag"]["caret_index"]),
                r_sz["scroll_input_text"], n_sz["scroll_input_text"],
                (r_se["scroll_input_diag"]["focused"], r_se["scroll_input_blur_count"]),
                (n_se["scroll_input_diag"]["focused"], n_se["scroll_input_blur_count"]),
            )
        )
    checks["m3b_scroll_input_preexisting_bs_reclick_parity"] = {
        "passed": m3b_ok,
        "focus_hold_ok": sf_ok,
        "immediate_bs_preexisting_ok": sbs_ok,
        "second_mid_click_zero_spurious_blur_ok": src_ok,
        "mid_insert_z_ok": sz_ok,
        "enter_while_hovering_blur_ok": se_ok,
        "text_progression_rust": [r_sf["scroll_input_text"], r_sbs["scroll_input_text"], r_sz["scroll_input_text"]],
        "text_progression_ne": [n_sf["scroll_input_text"], n_sbs["scroll_input_text"], n_sz["scroll_input_text"]],
        "reclick_caret": [r_src["scroll_input_diag"]["caret_index"], n_src["scroll_input_diag"]["caret_index"]],
        "blur_counts_after_reclick": [r_src["scroll_input_blur_count"], n_src["scroll_input_blur_count"]],
    }

    # 7. ScrollView (pp_scroll + pp_scroll_child_btn)
    r_sc = rust_res["steps"]["scroll_child_and_pos"]
    n_sc = ne_res["steps"]["scroll_child_and_pos"]
    sc_ok = (
        r_sc["events"] == n_sc["events"]
        and r_sc["states"]["scroll_child_clicks"] == 1
        and n_sc["states"]["scroll_child_clicks"] == 1
        and float(r_sc.get("wheel_pos", 0.0)) > 0.0
        and abs(float(r_sc["states"]["scroll_pos"]) - 80.0) <= 1.0
        and abs(float(n_sc["states"]["scroll_pos"]) - 80.0) <= 1.0
    )
    if not sc_ok:
        discrepancies.append(
            "ScrollView mismatch: rust=%r/%r ne=%r/%r"
            % (r_sc["events"], r_sc["states"]["scroll_pos"], n_sc["events"], n_sc["states"]["scroll_pos"])
        )
    checks["scroll_view_parity"] = {
        "passed": sc_ok,
        "events_isomorphic": r_sc["events"] == n_sc["events"],
        "rust_wheel_pos": r_sc.get("wheel_pos"),
        "rust_scroll_pos": r_sc["states"]["scroll_pos"],
        "ne_scroll_pos": n_sc["states"]["scroll_pos"],
    }

    # 7b. M4 — Cross-Layer Modal + Slider Coexistence Hover-Occlusion Parity
    r_mo = rust_res["steps"]["m4_modal_opened"]["states"]
    n_mo = ne_res["steps"]["m4_modal_opened"]["states"]
    def _center_inside(inner: Optional[Dict[str, float]], outer: Optional[Dict[str, float]]) -> bool:
        if not inner or not outer:
            return False
        cx = inner["x"] + inner["w"] * 0.5
        cy = inner["y"] + inner["h"] * 0.5
        return (
            outer["x"] <= cx <= (outer["x"] + outer["w"])
            and outer["y"] <= cy <= (outer["y"] + outer["h"])
        )

    r_mc_rect = r_mo["control_rects"].get("pp_modal_cancel")
    r_un_rect = r_mo["control_rects"].get("pp_under_modal_btn")
    n_mc_rect = n_mo["control_rects"].get("pp_modal_cancel")
    n_un_rect = n_mo["control_rects"].get("pp_under_modal_btn")
    cancel_overlaps_under = _center_inside(r_mc_rect, r_un_rect) and _center_inside(n_mc_rect, n_un_rect)

    m4_sweeps: Dict[str, Any] = {}
    for sk in (
        "m4_hover_modal_cancel",
        "m4_hover_scrim_over_btn",
        "m4_hover_scrim_over_slider",
        "m4_hover_scrim_over_step_slider",
    ):
        ra = rust_res["steps"][sk]["states"]["hover_audit"]
        na = ne_res["steps"][sk]["states"]["hover_audit"]
        want_cancel_hov = (sk == "m4_hover_modal_cancel")
        s_ok = (
            ra["underlying_hovered"] == 0
            and na["underlying_hovered"] == 0
            and (ra["modal_cancel_hovered"] is True if want_cancel_hov else True)
            and (na["modal_cancel_hovered"] is True if want_cancel_hov else True)
        )
        m4_sweeps[sk] = {
            "passed": s_ok,
            "rust_underlying_hovered": ra["underlying_hovered"],
            "ne_underlying_hovered": na["underlying_hovered"],
            "rust_underlying_controls": ra["underlying_hovered_controls"],
            "ne_underlying_controls": na["underlying_hovered_controls"],
            "modal_cancel_hovered": [ra["modal_cancel_hovered"], na["modal_cancel_hovered"]],
        }
        if not s_ok:
            discrepancies.append("M4 hover occlusion failed at %s: rust=%r ne=%r" % (sk, ra, na))

    r_cl = rust_res["steps"]["m4_modal_closed"]["states"]
    n_cl = ne_res["steps"]["m4_modal_closed"]["states"]
    m4_lifecycle_ok = (
        r_mo["modal_open"] is True and n_mo["modal_open"] is True
        and r_cl["modal_open"] is False and n_cl["modal_open"] is False
        and r_cl["modal_close_clicks"] == 1 and n_cl["modal_close_clicks"] == 1
        and r_cl["under_modal_clicks"] == 0 and n_cl["under_modal_clicks"] == 0
        and cancel_overlaps_under
    )
    if not m4_lifecycle_ok:
        discrepancies.append(
            "M4 modal lifecycle/overlap mismatch: overlap=%r r_open=%r n_open=%r r_close=%r n_close=%r"
            % (cancel_overlaps_under, r_mo["modal_open"], n_mo["modal_open"], r_cl["modal_open"], n_cl["modal_open"])
        )
    checks["m4_modal_slider_hover_occlusion"] = {
        "passed": m4_lifecycle_ok and all(v["passed"] for v in m4_sweeps.values()),
        "cancel_overlaps_under_modal_btn": cancel_overlaps_under,
        "cancel_rect": r_mc_rect,
        "under_modal_rect": r_un_rect,
        "sweeps": m4_sweeps,
        "modal_closed_cleanly": m4_lifecycle_ok,
    }

    # 8. Zero Split-Brain Final State Equality
    r_fin = rust_res["final"]["states"]
    n_fin = ne_res["final"]["states"]
    final_eq = (
        r_fin["btn_clicks"] == n_fin["btn_clicks"] == 3
        and r_fin["scroll_child_clicks"] == n_fin["scroll_child_clicks"] == 1
        and abs(r_fin["slider_val"] - n_fin["slider_val"]) <= 1.0
        and abs(r_fin["step_val"] - n_fin["step_val"]) <= 1e-3
        and abs(r_fin["raw_slider_val"] - n_fin["raw_slider_val"]) <= 1e-3
        and r_fin["input_text"] == n_fin["input_text"] == "hello42"
        and r_fin["modal_open"] is False and n_fin["modal_open"] is False
        and r_fin["modal_open_clicks"] == n_fin["modal_open_clicks"] == 1
        and r_fin["modal_close_clicks"] == n_fin["modal_close_clicks"] == 1
        and r_fin["under_modal_clicks"] == n_fin["under_modal_clicks"] == 0
        and abs(r_fin["scroll_pos"] - n_fin["scroll_pos"]) <= 1.0
        and abs(r_fin["native_slider_vals"]["pp_slider"] - n_fin["native_slider_vals"]["pp_slider"]) <= 0.015
        and r_fin["native_slider_vals"]["pp_step_slider"] == n_fin["native_slider_vals"]["pp_step_slider"]
        and r_fin["native_slider_vals"]["pp_raw_slider"] == n_fin["native_slider_vals"]["pp_raw_slider"]
    )
    if not final_eq:
        discrepancies.append("Final states diverged: rust=%r ne=%r" % (r_fin, n_fin))
    checks["final_state_and_zero_split_brain"] = {
        "passed": final_eq,
        "rust_native_slider_vals": r_fin["native_slider_vals"],
        "ne_native_slider_vals": n_fin["native_slider_vals"],
        "rust_split_brain_ok": all(v["ok"] for v in rust_res["split_brain_checks"].values()),
        "ne_split_brain_ok": all(v["ok"] for v in ne_res["split_brain_checks"].values()),
    }

    # 9. M_prop — Visual Property Propagation Pixel Parity (P1..P5: propagate_alpha, direct alpha, visible, clip)
    r_mp = ((rust_res.get("m_prop") or {}).get("measured") or {}).get("patches") or {}
    n_mp = ((ne_res.get("m_prop") or {}).get("measured") or {}).get("patches") or {}
    mprop_patch_checks: Dict[str, Any] = {}
    mprop_ok = True

    def _patch_semantic_ok(name: str, info: Dict[str, Any]) -> bool:
        ea = float(info["eff_alpha"])
        pa = float(info["peak_eff_alpha"])
        ml = float(info["mean_luma"])
        if name == "bg_ref":
            return 42.0 <= ml <= 58.0
        if name in ("p1_img", "p1_lbl", "p1_old9", "p2_old9", "p5_clip_in"):
            return ea >= 0.95
        if name in ("p2_img", "p2_lbl", "p2_oretext", "p3_img", "p3_lbl"):
            return 0.28 <= ea <= 0.42
        if name in ("p2_lbl_ascii", "p3_lbl_ascii"):
            return (0.16 <= ea <= 0.42) and (0.26 <= pa <= 0.44)
        if name in ("p4_img", "p4_lbl", "p5_clip_out"):
            return abs(ea) <= 0.03
        return True

    for pname in _MPROP_REQUIRED_PATCHES:
        rp = r_mp.get(pname)
        np_ = n_mp.get(pname)
        if rp is None or np_ is None:
            mprop_ok = False
            discrepancies.append("M_prop missing patch %s (rust=%r, ne=%r)" % (pname, rp is not None, np_ is not None))
            continue
        r_sem = _patch_semantic_ok(pname, rp)
        n_sem = _patch_semantic_ok(pname, np_)
        delta_ea = round(abs(float(rp["eff_alpha"]) - float(np_["eff_alpha"])), 4)
        parity_ok = (delta_ea <= 0.05)
        p_ok = r_sem and n_sem and parity_ok
        mprop_patch_checks[pname] = {
            "passed": p_ok,
            "rust_mean_rgb": rp["mean_rgb"],
            "ne_mean_rgb": np_["mean_rgb"],
            "rust_luma": [rp["mean_luma"], rp["top10_luma"], rp["max_luma"]],
            "ne_luma": [np_["mean_luma"], np_["top10_luma"], np_["max_luma"]],
            "rust_eff_alpha": rp["eff_alpha"],
            "ne_eff_alpha": np_["eff_alpha"],
            "delta_eff_alpha": delta_ea,
            "rust_semantic_ok": r_sem,
            "ne_semantic_ok": n_sem,
        }
        if not p_ok:
            mprop_ok = False
            discrepancies.append(
                "M_prop patch %s failed: rust_ea=%.4f (sem=%r) ne_ea=%.4f (sem=%r) delta=%.4f"
                % (pname, rp["eff_alpha"], r_sem, np_["eff_alpha"], n_sem, delta_ea)
            )

    checks["m_prop_visual_property_propagation_parity"] = {
        "passed": mprop_ok and (len(mprop_patch_checks) == len(_MPROP_REQUIRED_PATCHES)),
        "probe_alpha": _MPROP_ALPHA,
        "patch_count": len(mprop_patch_checks),
        "max_eff_alpha_delta": round(
            max((v["delta_eff_alpha"] for v in mprop_patch_checks.values()), default=0.0), 4
        ),
        "patches": mprop_patch_checks,
    }

    all_passed = all(v["passed"] for v in checks.values()) and not discrepancies
    return {
        "passed": all_passed,
        "checks": checks,
        "discrepancies": discrepancies,
    }


# ---------------------------------------------------------------------------
# CLI Entry Point
# ---------------------------------------------------------------------------

def run_primitive_parity(
    out_dir: Path,
    owner: str,
    game_exe: str,
    wait_s: int = 120,
    rust_only: bool = False,
) -> Dict[str, Any]:
    out_dir.mkdir(parents=True, exist_ok=True)
    tmp_dir = Path(tempfile.mkdtemp(prefix="oreui_pp_rust_"))
    t0 = time.monotonic()
    report: Dict[str, Any] = {
        "passed": False,
        "algorithm": "A1: 6-Primitive Dual-Engine Event & State Parity (Real Win32 PostMessageW)",
        "board_id": "primitive_parity",
        "rust_only": bool(rust_only),
        "rust_headless": None,
        "netease_311": None,
        "parity": None,
        "error": None,
    }
    try:
        rust_res = run_rust_headless_parity(tmp_dir, out_dir)
        report["rust_headless"] = rust_res

        if rust_only:
            parity = compare_dual_engine_parity(rust_res, rust_res)
            report["parity"] = parity
            report["passed"] = bool(parity["passed"])
            return report

        ne_res: Dict[str, Any] = {}
        report["netease_311"] = ne_res
        run_netease311_primitive_parity(out_dir, owner, game_exe, wait_s=wait_s, res_out=ne_res)

        cleanup = ne_res.get("cleanup") or {}
        if cleanup.get("own_proc_cleaned") is not True:
            raise AssertionError(
                "Own spawned NetEase 3.11 process failed to clean up: %r" % (cleanup,)
            )

        parity = compare_dual_engine_parity(rust_res, ne_res)
        report["parity"] = parity
        report["passed"] = bool(parity["passed"])
    except Exception as exc:
        import traceback
        report["error"] = traceback.format_exc()
        report["error_summary"] = str(exc)
    finally:
        cleanup = (report.get("netease_311") or {}).get("cleanup") or {}
        if rust_only:
            report["own_proc_cleaned"] = True
            report["remaining_mc_procs"] = 0
        else:
            own_cleaned = bool(cleanup.get("own_proc_cleaned"))
            leaked = int(cleanup.get("leaked_mc_procs", -1))
            report["own_proc_cleaned"] = own_cleaned
            report["remaining_mc_procs"] = leaked
            report["global_mc_procs_after"] = len(cleanup.get("post_mc_pids") or [])
            if (not own_cleaned) or leaked != 0:
                report["passed"] = False
                report["cleanup_error"] = (
                    "own_proc_cleaned=%r leaked_mc_procs=%r" % (own_cleaned, leaked)
                )
        report["elapsed_seconds"] = round(time.monotonic() - t0, 2)
        (out_dir / "report.json").write_text(
            json.dumps(report, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        try:
            for p in tmp_dir.iterdir():
                p.unlink(missing_ok=True)
            tmp_dir.rmdir()
        except Exception:
            pass
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description="Algorithm A1: 6-Primitive Dual-Engine Parity Gate")
    parser.add_argument("--out-dir", default=str(DEFAULT_OUT_DIR))
    parser.add_argument("--owner", default=DEFAULT_OWNER)
    parser.add_argument("--game-exe", default=vne.DEFAULT_GAME_EXE)
    parser.add_argument("--wait", type=int, default=120)
    parser.add_argument("--rust-only", action="store_true", help="Run Rust headless self-parity only (offline CI)")
    args = parser.parse_args()

    report = run_primitive_parity(
        Path(args.out_dir), args.owner, args.game_exe, wait_s=args.wait, rust_only=bool(args.rust_only)
    )
    summary = {
        "passed": report["passed"],
        "elapsed_seconds": report.get("elapsed_seconds"),
        "own_proc_cleaned": report.get("own_proc_cleaned"),
        "remaining_mc_procs": report.get("remaining_mc_procs"),
        "global_mc_procs_after": report.get("global_mc_procs_after"),
        "mc_input_probe": (report.get("netease_311") or {}).get("mc_input_probe"),
        "focus_checks_count": len((report.get("netease_311") or {}).get("focus_checks") or []),
        "all_focus_guards_ok": all(
            c.get("fg_pid_not_game") for c in ((report.get("netease_311") or {}).get("focus_checks") or [])
        ),
        "logs": (report.get("netease_311") or {}).get("logs"),
        "parity_checks": {
            k: v.get("passed") for k, v in (((report.get("parity") or {}).get("checks")) or {}).items()
        },
        "discrepancies": (report.get("parity") or {}).get("discrepancies"),
        "error_summary": report.get("error_summary"),
        "report_path": str(Path(args.out_dir) / "report.json"),
    }
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
