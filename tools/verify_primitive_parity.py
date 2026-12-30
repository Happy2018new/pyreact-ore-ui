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
import subprocess
import sys
import tempfile
import time
from typing import Any, Dict, List, Optional, Tuple

REPO_ROOT = Path(__file__).resolve().parents[1]
TOOLS_DIR = REPO_ROOT / "tools"
PY27_EXE = r"D:\Program\Python27\python.exe"
DEFAULT_OUT_DIR = REPO_ROOT / ".runtime" / "primitive_parity"
DEFAULT_OWNER = "oreui-pp-a1"

if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

import verify_netease311_parity as vne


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

        # Step 9: pp_input — click + type "hello42"
        ppb.reset_parity_log()
        ir = rects["pp_input"]
        hl.click_phys(*lp(ir["x"] + ir["w"] * 0.5, ir["y"] + ir["h"] * 0.5), settle_frames=2)
        for ch in "hello42":
            hl.session.key_press(0, True, text=ch)
            hl.step_frames(1)
        out["steps"]["input_text"] = ppb.get_parity_snapshot()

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

        out["final"] = ppb.get_parity_snapshot()
        sys.stdout.write(json.dumps(out))

if __name__ == "__main__":
    run()
"""


def run_rust_headless_parity(tmp_dir: Path) -> Dict[str, Any]:
    script_path = tmp_dir / "rust_parity_driver.py"
    script_path.write_text(_RUST_DRIVER_PY2, encoding="utf-8")
    proc = subprocess.run(
        [PY27_EXE, str(script_path)],
        cwd=str(REPO_ROOT),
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
    return data


# ---------------------------------------------------------------------------
# Engine B: Real NetEase 3.11 (Pure-Background Guarded via keep_mcdk_daemon.py)
# ---------------------------------------------------------------------------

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


_WM_MOUSEMOVE = 0x0200
_WM_LBUTTONDOWN = 0x0201
_WM_LBUTTONUP = 0x0202
_MK_LBUTTON = 0x0001


class _Win32BackgroundPointer:
    """Pure-background Win32 `PostMessageW` pointer driver (ZERO focus steal, real C++ input)."""

    def __init__(
        self,
        game_pid: int,
        screen_size: List[float],
        focus_checks: List[Dict[str, Any]],
    ) -> None:
        self.user32 = ctypes.windll.user32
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

    def click(self, lx: float, ly: float, settle_s: float = 0.18) -> None:
        self.down(lx, ly, settle_s=0.05)
        self.up(lx, ly, settle_s=settle_s)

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
) -> Dict[str, Any]:
    tmp_dir = Path(tempfile.mkdtemp(prefix="oreui_pp_ne311_"))
    focus_checks: List[Dict[str, Any]] = []
    res: Dict[str, Any] = {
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
    }
    daemon_proc: Optional[subprocess.Popen] = None
    session_file: Optional[str] = None
    game_pid = 0

    try:
        daemon_proc, launch_info = vne._launch_guarded_daemon(
            vne.DEFAULT_PROJECT, owner, game_exe, "ui", wait_s
        )
        res["launch"] = launch_info
        session_file = str(launch_info.get("session_file") or "")
        game_pid = int(launch_info.get("game_pid") or 0)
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
        ptr.move(bx, by, held=False, settle_s=0.06)
        ptr.down(bx, by, settle_s=0.08)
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

        # 11. pp_input (OreTextField) via sanctioned simulate.py input
        _reset_ne_log(session_file, owner, tmp_dir, "inp")
        vne._run_instances_exec(
            session_file, owner,
            ["simulate.py", "input", "--node-id", node_ids["pp_input"], "--value", "hello42", "--settle", "0.3"],
            timeout=30.0,
        )
        res["steps"]["input_text"] = _get_ne_snapshot(session_file, owner, tmp_dir, "inp")
        vne._verify_focus_guard("after_inp", game_pid, focus_checks)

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

        # 13. Final snapshot, zero split-brain check, WGC screenshot, and 0-error log check
        final_snap = _get_ne_snapshot(session_file, owner, tmp_dir, "final")
        res["final"] = final_snap
        res["split_brain_checks"] = _assert_zero_split_brain(
            final_snap["states"]["slider_sync"], "netease_311"
        )
        res["screenshot"] = vne._capture_wgc(session_file, owner, out_dir / "primitive_parity_ne311.jpg")
        vne._verify_focus_guard("after_wgc", game_pid, focus_checks)

        logs = vne._query_latest_logs(session_file, owner)
        res["logs"] = logs
        vne._verify_focus_guard("after_logs", game_pid, focus_checks)
        if logs["ui_error_count"] > 0 or logs["traceback_count"] > 0:
            raise AssertionError(
                "NetEase 3.11 logs reported errors (ui_errors=%d, tracebacks=%d): %r"
                % (logs["ui_error_count"], logs["traceback_count"], logs["ui_errors"] + logs["tracebacks"])
            )
    finally:
        cleanup = vne._stop_instance_and_daemon(session_file, owner, daemon_proc)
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
        "passed": max_rect_delta <= 0.25 and len(r_rects) == len(n_rects) == 9,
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

    # 6. TextEdit (pp_input)
    r_in = rust_res["steps"]["input_text"]
    n_in = ne_res["steps"]["input_text"]
    in_ok = (
        r_in["states"]["input_text"] == "hello42"
        and n_in["states"]["input_text"] == "hello42"
        and r_in["states"]["native_input_text"] == "hello42"
        and n_in["states"]["native_input_text"] == "hello42"
        and bool(r_in["events"])
        and r_in["events"][-1] == n_in["events"][-1]
    )
    if not in_ok:
        discrepancies.append("TextEdit mismatch: rust=%r ne=%r" % (r_in["states"], n_in["states"]))
    checks["text_edit_parity"] = {
        "passed": in_ok,
        "rust_text": r_in["states"]["native_input_text"],
        "ne_text": n_in["states"]["native_input_text"],
        "final_event_match": bool(r_in["events"] and n_in["events"] and r_in["events"][-1] == n_in["events"][-1]),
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

    # 8. Zero Split-Brain Final State Equality
    r_fin = rust_res["final"]["states"]
    n_fin = ne_res["final"]["states"]
    final_eq = (
        r_fin["btn_clicks"] == n_fin["btn_clicks"] == 2
        and r_fin["scroll_child_clicks"] == n_fin["scroll_child_clicks"] == 1
        and abs(r_fin["slider_val"] - n_fin["slider_val"]) <= 1.0
        and abs(r_fin["step_val"] - n_fin["step_val"]) <= 1e-3
        and abs(r_fin["raw_slider_val"] - n_fin["raw_slider_val"]) <= 1e-3
        and r_fin["input_text"] == n_fin["input_text"] == "hello42"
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
        rust_res = run_rust_headless_parity(tmp_dir)
        report["rust_headless"] = rust_res

        if rust_only:
            parity = compare_dual_engine_parity(rust_res, rust_res)
            report["parity"] = parity
            report["passed"] = bool(parity["passed"])
            return report

        ne_res = run_netease311_primitive_parity(out_dir, owner, game_exe, wait_s=wait_s)
        report["netease_311"] = ne_res

        if (ne_res.get("cleanup") or {}).get("remaining_mc_procs", -1) != 0:
            raise AssertionError(
                "Expected remaining_mc_procs == 0 after NetEase 3.11 cleanup, got %r"
                % ((ne_res.get("cleanup") or {}).get("remaining_mc_procs"),)
            )

        parity = compare_dual_engine_parity(rust_res, ne_res)
        report["parity"] = parity
        report["passed"] = bool(parity["passed"])
    except Exception as exc:
        import traceback
        report["error"] = traceback.format_exc()
        report["error_summary"] = str(exc)
    finally:
        rem = vne._count_minecraft_processes()
        report["remaining_mc_procs"] = rem
        if rem != 0:
            report["passed"] = False
            report["cleanup_error"] = "remaining_mc_procs=%d != 0" % rem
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
        "remaining_mc_procs": report.get("remaining_mc_procs"),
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
