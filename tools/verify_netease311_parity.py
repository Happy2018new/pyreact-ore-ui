#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""G8c + S5 — Automated Pure-Background NetEase 3.11 Parity, Process-Isolation & Direct Pixel-Parity Gate (Python 3).

Launches NetEase 3.11 EXCLUSIVELY via `tools/keep_mcdk_daemon.py` (pinned `mcdk.exe` +
`native_focus_guard.dll` enforcing `WS_EX_NOACTIVATE`), drives real in-game verification
through `.agents/skills/pyreact-debugging/scripts/{instances.py,mcdk.py,simulate.py,get_ui_tree.py}`,
checks focus invariants BEFORE and AFTER every step, verifies single-glint behavior, non-empty
UI trees, non-black WGC JPEGs, `0 [UI][error]` / `0 Traceback` logs, and direct textless WGC
screenshot <-> Rust Headless pixel parity across all 4 scenes (`settings_acc`, `settings_video`,
`edit_world_gen_social_tab1`, `edit_world_delete_modal`).

Process-Isolation Guarantee:
  - Captures `pre_mc_pids = _list_minecraft_pids()` BEFORE launch and NEVER touches pre-existing
    user Minecraft processes.
  - Stops ONLY its own `session_file` + `daemon_proc` in `finally:` and asserts
    `own_proc_cleaned == True` and `leaked_mc_procs == len(post_mc_pids - pre_mc_pids) == 0`.

Usage (Python 3.12+):
  python -X utf8 tools/verify_netease311_parity.py
  python -X utf8 tools/verify_netease311_parity.py --skip-pixel-parity
  python -X utf8 tools/verify_netease311_parity.py --self-test-rust
"""

from __future__ import annotations

import argparse
from collections import deque
import ctypes
from ctypes import wintypes
import io
import json
import math
import os
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
import time
from typing import Any, Dict, List, Optional, Set, Tuple

REPO_ROOT = Path(__file__).resolve().parents[1]
TOOLS_DIR = REPO_ROOT / "tools"
SCRIPTS_DIR = REPO_ROOT / ".agents" / "skills" / "pyreact-debugging" / "scripts"
KEEP_DAEMON_PY = TOOLS_DIR / "keep_mcdk_daemon.py"
PY27_EXE = r"D:\Program\Python27\python.exe"
DEFAULT_PROJECT = REPO_ROOT / "examples" / "showcase_addon"
DEFAULT_GAME_EXE = r"D:\MCStudioDownload\game\MinecraftPE_Netease\3.11.0.499929\Minecraft.Windows.exe"
DEFAULT_OWNER = "oreui-v2"
DEFAULT_OUT_DIR = REPO_ROOT / ".runtime" / "netease311_parity"

PIXEL_PARITY_SCENES: Tuple[str, ...] = (
    "settings_acc",
    "settings_video",
    "edit_world_gen_social_tab1",
    "edit_world_delete_modal",
)
_WM_MOUSEMOVE = 0x0200


class _RECT(ctypes.Structure):
    _fields_ = [
        ("left", ctypes.c_long),
        ("top", ctypes.c_long),
        ("right", ctypes.c_long),
        ("bottom", ctypes.c_long),
    ]


class _POINT(ctypes.Structure):
    _fields_ = [("x", ctypes.c_long), ("y", ctypes.c_long)]


# ---------------------------------------------------------------------------
# Windows Foreground / Process Isolation Helpers (read-only, zero interference)
# ---------------------------------------------------------------------------

def _get_foreground_pid() -> int:
    if os.name != "nt":
        return -1
    user32 = ctypes.windll.user32
    hwnd = user32.GetForegroundWindow()
    if not hwnd:
        return 0
    pid = wintypes.DWORD(0)
    user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
    return int(pid.value)


def _list_minecraft_pids() -> Set[int]:
    """Return PIDs of currently running `Minecraft.Windows.exe` processes (NEVER kills anything)."""
    if os.name != "nt":
        return set()
    cmd = (
        "$ErrorActionPreference='SilentlyContinue'; "
        "Get-CimInstance Win32_Process -Filter \"Name='Minecraft.Windows.exe'\" | "
        "ForEach-Object { $_.ProcessId }"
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
    pids: Set[int] = set()
    for ln in (proc.stdout or "").splitlines():
        s = ln.strip()
        if s.isdigit():
            pids.add(int(s))
    return pids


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


def _count_minecraft_processes() -> int:
    """Count running `Minecraft.Windows.exe` processes (backwards-compat helper)."""
    try:
        return len(_list_minecraft_pids())
    except Exception:
        return -1


def _query_win32_window_geometry(game_pid: int) -> Dict[str, Any]:
    """Read exact Win32 window & client rects for `game_pid` (read-only, zero focus steal)."""
    if os.name != "nt" or int(game_pid) <= 0:
        raise RuntimeError("Invalid game_pid=%r for Win32 window query" % (game_pid,))
    user32 = ctypes.windll.user32
    found: List[Tuple[int, Dict[str, Any]]] = []
    enum_proc = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)

    def _cb(hwnd: int, _lparam: int) -> bool:
        if not user32.IsWindowVisible(hwnd):
            return True
        pid = wintypes.DWORD(0)
        user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
        if int(pid.value) != int(game_pid):
            return True
        crect = _RECT()
        wrect = _RECT()
        pt = _POINT(0, 0)
        if not user32.GetClientRect(hwnd, ctypes.byref(crect)):
            return True
        if not user32.GetWindowRect(hwnd, ctypes.byref(wrect)):
            return True
        user32.ClientToScreen(hwnd, ctypes.byref(pt))
        cw = int(crect.right - crect.left)
        ch = int(crect.bottom - crect.top)
        ww = int(wrect.right - wrect.left)
        wh = int(wrect.bottom - wrect.top)
        if cw > 100 and ch > 100:
            found.append((
                cw * ch,
                {
                    "hwnd": int(hwnd),
                    "win_rect": [int(wrect.left), int(wrect.top), ww, wh],
                    "client_rect": [int(pt.x), int(pt.y), cw, ch],
                    "client_offset_in_window": [int(pt.x - wrect.left), int(pt.y - wrect.top)],
                    "win_size": [ww, wh],
                    "client_size": [cw, ch],
                },
            ))
        return True

    user32.EnumWindows(enum_proc(_cb), 0)
    if not found:
        raise RuntimeError("Could not locate visible Win32 HWND for game_pid=%d" % game_pid)
    found.sort(key=lambda item: item[0], reverse=True)
    return found[0][1]


def _park_game_mouse_background(hwnd: int, cx: int = 0, cy: int = 0, settle_s: float = 0.10) -> None:
    """Park mouse cursor via pure-background Win32 `PostMessageW(WM_MOUSEMOVE)` (ZERO focus steal)."""
    if os.name != "nt" or int(hwnd) <= 0:
        return
    user32 = ctypes.windll.user32
    user32.PostMessageW.argtypes = [wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM]
    user32.PostMessageW.restype = wintypes.BOOL
    lparam = ((int(cy) & 0xFFFF) << 16) | (int(cx) & 0xFFFF)
    user32.PostMessageW(int(hwnd), _WM_MOUSEMOVE, 0, lparam)
    if settle_s > 0.0:
        time.sleep(settle_s)


def _verify_focus_guard(step_label: str, game_pid: int, checks: List[Dict[str, Any]]) -> Dict[str, Any]:
    fg_pid = _get_foreground_pid()
    ok = (game_pid > 0) and (fg_pid != game_pid)
    entry = {
        "step": step_label,
        "fg_pid": fg_pid,
        "game_pid": game_pid,
        "fg_pid_not_game": ok,
    }
    checks.append(entry)
    if not ok:
        raise AssertionError(
            "Focus guard violation at %s: foreground pid %d == game_pid %d!"
            % (step_label, fg_pid, game_pid)
        )
    return entry


# ---------------------------------------------------------------------------
# JPEG Image Validation (non-black, valid JPEG dimensions)
# ---------------------------------------------------------------------------

def _validate_wgc_jpeg(path: Path) -> Dict[str, Any]:
    if not path.is_file():
        raise AssertionError("WGC screenshot missing: %s" % path)
    data = path.read_bytes()
    if len(data) < 2048 or data[:2] != b"\xff\xd8" or data[-2:] != b"\xff\xd9":
        raise AssertionError("Invalid or truncated JPEG at %s (bytes=%d)" % (path, len(data)))

    width = 0
    height = 0
    mean_luma = None
    non_black_ratio = None
    try:
        from PIL import Image
        with Image.open(path) as im:
            rgb = im.convert("RGB")
            width, height = rgb.size
            # Downsample for fast luma & non-black fraction check
            small = rgb.resize((min(160, width), min(90, height)))
            pixels = list(small.getdata())
            if pixels:
                lumas = [0.299 * r + 0.587 * g + 0.114 * b for (r, g, b) in pixels]
                mean_luma = round(sum(lumas) / float(len(lumas)), 2)
                non_black = sum(1 for v in lumas if v > 8.0)
                non_black_ratio = round(float(non_black) / float(len(lumas)), 4)
    except ImportError:
        # Pure-stdlib JPEG SOF dimension parser fallback if Pillow is absent
        pos = 2
        n = len(data)
        while pos + 4 < n:
            if data[pos] != 0xFF:
                pos += 1
                continue
            marker = data[pos + 1]
            pos += 2
            if marker in (0xD8, 0xD9, 0x01) or (0xD0 <= marker <= 0xD7):
                continue
            if pos + 2 > n:
                break
            seg_len = struct.unpack(">H", data[pos:pos + 2])[0]
            if marker in (0xC0, 0xC1, 0xC2) and pos + 7 <= n:
                height, width = struct.unpack(">HH", data[pos + 3:pos + 7])
                break
            pos += seg_len

    if width < 100 or height < 100:
        raise AssertionError("WGC screenshot dimensions too small (%dx%d): %s" % (width, height, path))
    if non_black_ratio is not None and non_black_ratio < 0.05:
        raise AssertionError("WGC screenshot appears black (non_black_ratio=%.4f, mean_luma=%s): %s" % (
            non_black_ratio, mean_luma, path,
        ))
    return {
        "path": str(path),
        "bytes": len(data),
        "width": width,
        "height": height,
        "mean_luma": mean_luma,
        "non_black_ratio": non_black_ratio,
    }


# ---------------------------------------------------------------------------
# Subprocess Drivers for keep_mcdk_daemon.py & pyreact-debugging scripts
# ---------------------------------------------------------------------------

def _run_instances_exec(
    session_file: str,
    owner: str,
    script_args: List[str],
    timeout: float = 45.0,
    retry_on_timeout: bool = False,
) -> subprocess.CompletedProcess:
    cmd = [
        sys.executable,
        "-X",
        "utf8",
        str(SCRIPTS_DIR / "instances.py"),
        "exec",
        "--session",
        session_file,
        "--owner",
        owner,
        "--",
    ] + list(script_args)
    last_proc = None
    for attempt in range(4):
        proc = subprocess.run(
            cmd,
            cwd=str(REPO_ROOT),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        )
        if proc.returncode == 0:
            return proc
        last_proc = proc
        err_text = (proc.stderr or "") + "\n" + (proc.stdout or "")
        transient = ("execute_code returned no value" in err_text) or (
            retry_on_timeout and ("IPC JSON request timed out" in err_text or "timed out" in err_text.lower())
        )
        if transient and attempt < 3:
            time.sleep(0.6)
            continue
        break
    raise RuntimeError(
        "instances.py exec %s failed (rc=%d):\nSTDOUT: %s\nSTDERR: %s"
        % (" ".join(script_args), last_proc.returncode, last_proc.stdout, last_proc.stderr)
    )


def _exec_game_py2(
    session_file: str,
    owner: str,
    py2_source: str,
    tmp_dir: Path,
    tag: str,
    read_only: bool = False,
) -> Any:
    code_path = tmp_dir / ("exec_%s.py" % tag)
    code_path.write_text(py2_source, encoding="utf-8")
    proc = _run_instances_exec(
        session_file,
        owner,
        ["mcdk.py", "exec", str(code_path)],
        timeout=45.0,
        retry_on_timeout=read_only,
    )
    raw = (proc.stdout or "").strip()
    return json.loads(raw) if raw else None


def _capture_wgc(session_file: str, owner: str, out_jpg: Path) -> Dict[str, Any]:
    _run_instances_exec(
        session_file,
        owner,
        ["mcdk.py", "capture", "--output", str(out_jpg)],
        timeout=30.0,
        retry_on_timeout=True,
    )
    return _validate_wgc_jpeg(out_jpg)


def _dump_ui_tree(session_file: str, owner: str, out_json: Path) -> Dict[str, Any]:
    _run_instances_exec(
        session_file,
        owner,
        ["get_ui_tree.py", "--output", str(out_json), "--quiet", "--timeout", "15"],
        timeout=40.0,
        retry_on_timeout=True,
    )
    if not out_json.is_file():
        raise AssertionError("UI tree JSON not written: %s" % out_json)
    data = json.loads(out_json.read_text(encoding="utf-8"))
    tree = data.get("tree", data)
    node_count = _count_tree_nodes(tree)
    if node_count < 10:
        raise AssertionError("UI tree unexpectedly empty (%d nodes) in %s" % (node_count, out_json))
    return {"path": str(out_json), "node_count": node_count, "tree": tree}


def _count_tree_nodes(node: Any) -> int:
    if not isinstance(node, dict):
        return 0
    total = 1
    for ch in node.get("children") or ():
        total += _count_tree_nodes(ch)
    return total


def _walk_tree(node: Any):
    if not isinstance(node, dict):
        return
    yield node
    for ch in node.get("children") or ():
        for sub in _walk_tree(ch):
            yield sub


def _find_button_id_by_ore_text(tree: Dict[str, Any], target_text: str) -> str:
    """Resolve the native button node id whose subtree contains an OreText/Label matching `target_text`.

    Works for both native `Label` nodes and Ore UI's movable-type `OreLabelPrimitive`
    (whose props carry `content` containing the UTF-8 string).
    """
    matches: List[str] = []

    def _subtree_has_text(n: Dict[str, Any]) -> bool:
        for sub in _walk_tree(n):
            props = sub.get("props") or {}
            for field in ("content", "label", "title", "text"):
                val = props.get(field)
                if isinstance(val, str) and target_text in val:
                    return True
        return False

    def _walk(n: Dict[str, Any], anc_buttons: List[Dict[str, Any]]):
        if not isinstance(n, dict):
            return
        is_btn = (n.get("type") == "Button")
        props = n.get("props") or {}
        content = props.get("content")
        if isinstance(content, str) and target_text in content and anc_buttons:
            bid = anc_buttons[-1].get("id")
            if bid and bid not in matches:
                matches.append(bid)
        next_anc = anc_buttons + ([n] if is_btn else [])
        for ch in n.get("children") or ():
            _walk(ch, next_anc)

    _walk(tree, [])
    if not matches:
        # Fallback: check Buttons whose subtree contains target_text
        for n in _walk_tree(tree):
            if n.get("type") == "Button" and _subtree_has_text(n):
                bid = n.get("id")
                if bid and bid not in matches:
                    matches.append(bid)
    if not matches:
        raise AssertionError("Could not find clickable Button for text %r in live UI tree" % target_text)
    return matches[0]


def _find_button_id_by_img_src(tree: Dict[str, Any], src_substr: str) -> str:
    """Resolve the native Button node id whose subtree contains an Image with `src` matching `src_substr`."""
    matches: List[str] = []

    def _walk(n: Dict[str, Any], anc_buttons: List[Dict[str, Any]]):
        if not isinstance(n, dict):
            return
        is_btn = (n.get("type") == "Button")
        props = n.get("props") or {}
        src = str(props.get("src") or "")
        if src_substr in src and anc_buttons:
            bid = anc_buttons[-1].get("id")
            if bid and bid not in matches:
                matches.append(bid)
        next_anc = anc_buttons + ([n] if is_btn else [])
        for ch in n.get("children") or ():
            _walk(ch, next_anc)

    _walk(tree, [])
    if not matches:
        raise AssertionError("Could not find clickable Button for image src %r in live UI tree" % src_substr)
    return matches[0]


def _tree_has_text(tree: Dict[str, Any], needle: str) -> bool:
    for n in _walk_tree(tree):
        props = n.get("props") or {}
        for field in ("content", "label", "title", "text"):
            val = props.get(field)
            if isinstance(val, str) and needle in val:
                return True
    return False


def _find_node_visible_by_key(tree: Dict[str, Any], target_key: str) -> Optional[bool]:
    for n in _walk_tree(tree):
        props = n.get("props") or {}
        key = n.get("key", props.get("key"))
        if key == target_key:
            style = n.get("style") or props.get("style") or {}
            if "visible" in style:
                return bool(style["visible"])
            if "visible" in n:
                return bool(n["visible"])
            return True
    return None


def _count_visible_glints_in_tree(tree: Dict[str, Any]) -> Tuple[int, List[str]]:
    """Inspect serialized Pyreact UI tree for visible `icon-highlight-spritesheet` glint Image nodes."""
    active_ids: List[str] = []
    for n in _walk_tree(tree):
        props = n.get("props") or {}
        src = str(props.get("src") or "")
        if "icon-highlight-spritesheet" not in src:
            continue
        style = props.get("style") or {}
        if style.get("visible", True) is False:
            continue
        if n.get("visible", True) is False:
            continue
        active_ids.append(str(n.get("id") or ""))
    return len(active_ids), active_ids


def _wait_for_ui_ready(session_file: str, owner: str, tmp_dir: Path, timeout_s: float = 20.0) -> None:
    """Wait until `OreUiShowcaseClientSystem.on_ui_init_finished` has mounted the initial host."""
    py2 = (
        "import json, pyreact\n"
        "host = pyreact.host._ACTIVE_HOST[0]\n"
        "_result = json.dumps({'ready': bool(host is not None and getattr(host, '_root_fiber', None) is not None), 'depth': int(pyreact.navigator.depth)})\n"
    )
    deadline = time.monotonic() + timeout_s
    last_err = None
    while time.monotonic() < deadline:
        try:
            raw = _exec_game_py2(session_file, owner, py2, tmp_dir, "ui_ready_probe")
            info = json.loads(raw) if isinstance(raw, str) else raw
            if isinstance(info, dict) and info.get("ready"):
                return
        except Exception as exc:
            last_err = exc
        time.sleep(0.6)
    if last_err is not None:
        raise last_err


def _mount_board(session_file: str, owner: str, board_id: str, tmp_dir: Path) -> Dict[str, Any]:
    py2 = (
        "import json\n"
        "from oreui_showcase.client_system import show_board\n"
        "_result = json.dumps(show_board(%r))\n"
    ) % board_id
    last_err = None
    for attempt in range(4):
        try:
            raw = _exec_game_py2(session_file, owner, py2, tmp_dir, "mount_%s_%d" % (board_id, attempt))
            res = json.loads(raw) if isinstance(raw, str) else raw
            if isinstance(res, dict) and res.get("ok"):
                time.sleep(0.9)
                return res
            last_err = AssertionError("show_board(%r) failed: %r" % (board_id, res))
        except Exception as exc:
            last_err = exc
        time.sleep(0.8)
    raise last_err if last_err is not None else AssertionError("show_board(%r) failed" % board_id)


def _inspect_native_glints(session_file: str, owner: str, tmp_dir: Path, tag: str) -> Dict[str, Any]:
    """Query live Pyreact Fiber + native ModSDK GetVisible() on every `icon-highlight-spritesheet` node."""
    py2 = """
import pyreact
host = pyreact.host._ACTIVE_HOST[0]
if host is None and pyreact.navigator.top is not None:
    host = pyreact.navigator.top._host
active = []
total = 0
def walk(f):
    global total
    if f is None or not getattr(f, '_mounted', False):
        return
    props = getattr(f, 'props', None) or {}
    src = str(props.get('src') or '')
    if 'icon-highlight-spritesheet' in src:
        total += 1
        vis = False
        npath = getattr(f, 'native_path', None)
        if npath and host is not None:
            ctrl = host.GetBaseUIControl(npath)
            if ctrl is not None and hasattr(ctrl, 'GetVisible'):
                vis = bool(ctrl.GetVisible())
        if vis:
            active.append(npath or '')
    for ch in getattr(f, 'child_fibers', None) or ():
        walk(ch)
if host is not None and host._root_fiber is not None:
    walk(host._root_fiber)
_result = {'total_glint_nodes': total, 'active_glint_count': len(active), 'active_glint_paths': active}
"""
    return _exec_game_py2(session_file, owner, py2, tmp_dir, "glint_" + tag, read_only=True)


def _query_latest_logs(session_file: str, owner: str) -> Dict[str, Any]:
    """Query NetEase 3.11 logs separating real app tracebacks from multi-instance log-rollover lock noise."""
    proc = _run_instances_exec(
        session_file,
        owner,
        ["mcdk.py", "call", "get_latest_logs"],
        timeout=30.0,
        retry_on_timeout=True,
    )
    raw = (proc.stdout or "").strip()
    data = json.loads(raw) if raw else {}
    text_chunks = []
    for block in (data.get("content") or []):
        if block.get("type") == "text":
            text_chunks.append(str(block.get("text") or ""))
    joined = "\n".join(text_chunks)
    lines = joined.splitlines()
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


# ---------------------------------------------------------------------------
# Direct Real NetEase 3.11 <-> Rust Headless Textless Pixel Parity Helpers
# ---------------------------------------------------------------------------

def _query_game_geometry(
    session_file: str,
    owner: str,
    game_pid: int,
    tmp_dir: Path,
    tag: str = "geom",
) -> Dict[str, Any]:
    """Query exact real NetEase 3.11 logical/physical screen geometry, scale & Win32 rects."""
    py2 = """
import json
import mod.client.extraClientApi as clientApi
from oreui.core.metrics import (
    are_animations_enabled,
    are_animations_frozen,
    get_gui_scale,
    get_safe_insets,
    get_screen_size,
    get_viewport_size,
    is_oracle_mode,
)
game = clientApi.GetEngineCompFactory().CreateGame(clientApi.GetLevelId())
ss = game.GetScreenSize()
vi = game.GetScreenViewInfo()
_result = json.dumps({
    "screen_size": [float(ss[0]), float(ss[1])] if ss else None,
    "view_info": [float(v) for v in vi] if vi else None,
    "ore_screen_size": [float(v) for v in get_screen_size()],
    "ore_viewport_size": [float(v) for v in get_viewport_size()],
    "ore_safe_insets": [float(v) for v in get_safe_insets()],
    "ore_gui_scale": float(get_gui_scale()),
    "animations_enabled": bool(are_animations_enabled()),
    "animations_frozen": bool(are_animations_frozen()),
    "oracle_mode": bool(is_oracle_mode()),
})
"""
    raw = _exec_game_py2(session_file, owner, py2, tmp_dir, "geom_" + tag, read_only=True)
    game_info = json.loads(raw) if isinstance(raw, str) else (raw or {})
    win32 = _query_win32_window_geometry(game_pid)

    ss = game_info.get("screen_size") or game_info.get("ore_screen_size") or [427.0, 240.0]
    screen_w = max(1.0, float(ss[0]))
    screen_h = max(1.0, float(ss[1]))
    vi = game_info.get("view_info")
    cw, ch = int(win32["client_size"][0]), int(win32["client_size"][1])

    # Prefer Minecraft's own DPI-aware framebuffer dimensions (`GetScreenViewInfo()[0..1]`),
    # falling back to Win32 `GetClientRect` if `view_info` is unavailable.
    if isinstance(vi, list) and len(vi) >= 2 and float(vi[0]) >= 100.0 and float(vi[1]) >= 100.0:
        phys_w = int(round(float(vi[0])))
        phys_h = int(round(float(vi[1])))
        phys_source = "GetScreenViewInfo"
    else:
        phys_w = cw
        phys_h = ch
        phys_source = "Win32.GetClientRect"

    gui_scale = float(phys_w) / float(screen_w)
    ore_gs = float(game_info.get("ore_gui_scale") or gui_scale)
    safe_insets = game_info.get("ore_safe_insets") or [0.0, 0.0, 0.0, 0.0]
    return {
        "screen_size": [screen_w, screen_h],
        "view_info": vi,
        "phys_width": phys_w,
        "phys_height": phys_h,
        "phys_source": phys_source,
        "gui_scale": round(gui_scale, 6),
        "gui_scale_rounded": int(round(gui_scale)),
        "ore_gui_scale": round(ore_gs, 6),
        "safe_area_insets": [float(v) for v in safe_insets[:4]],
        "oracle_mode": bool(game_info.get("oracle_mode", False)),
        "animations_enabled": bool(game_info.get("animations_enabled", True)),
        "animations_frozen": bool(game_info.get("animations_frozen", False)),
        "win32": win32,
    }


def _set_game_animations_frozen(
    session_file: str,
    owner: str,
    tmp_dir: Path,
    frozen: bool,
    tag: str,
) -> Dict[str, Any]:
    """Freeze/unfreeze OreUI animation playback without mutating user settings toggles."""
    py2 = (
        "import json\n"
        "from oreui.core.metrics import set_animations_frozen, are_animations_frozen\n"
        "set_animations_frozen(%r)\n"
        "_result = json.dumps({'animations_frozen': bool(are_animations_frozen())})\n"
    ) % (bool(frozen),)
    raw = _exec_game_py2(session_file, owner, py2, tmp_dir, "anim_freeze_" + tag)
    return json.loads(raw) if isinstance(raw, str) else (raw or {})


def _set_game_text_nodes_visible(
    session_file: str,
    owner: str,
    tmp_dir: Path,
    visible: bool,
    tag: str,
) -> Dict[str, Any]:
    """Hide or restore all OreUI text/glyph controls inside NetEase 3.11 WITHOUT altering layout.

    Matches `verify_closed_loop._hide_all_text_glyphs()` bit-for-bit:
      - Hides every currently-visible `OreLabelPrimitive`, `OreFieldTextPrimitive`, native `Label`,
        active `ore_px_pool`/`ore_sm_pool` glyph quad, and `textures/pyreact_ore/{type/,glyph,font}`
        image via `SetVisible(False, False)` (zero layout dirtying).
      - Records ONLY the controls that were previously visible in `host._ore_parity_hidden_text`
        so restoring (`visible=True`) never wakes inactive cached tabs or unused glyph slots.
    """
    py2 = """
import json
import pyreact

def _to_utf8(v):
    if isinstance(v, unicode):
        return v.encode('utf-8')
    if isinstance(v, str):
        return v
    return ''

host = pyreact.host._ACTIVE_HOST[0]
if host is None and pyreact.navigator.top is not None:
    host = pyreact.navigator.top._host

want_visible = %r
changed = 0
if host is not None and host._root_fiber is not None:
    if not want_visible:
        hidden_ctrls = []
        seen_ids = set()

        def _hide_ctrl(ctrl):
            if ctrl is None:
                return
            cid = id(ctrl)
            if cid in seen_ids:
                return
            if hasattr(ctrl, 'GetVisible') and not ctrl.GetVisible():
                return
            ctrl.SetVisible(False, False)
            seen_ids.add(cid)
            hidden_ctrls.append(ctrl)

        def _walk(f):
            if f is None or not getattr(f, '_mounted', False):
                return
            comp = getattr(f, 'comp_type', None)
            cname = type(comp).__name__ if comp is not None else ''
            pstate = getattr(f, 'primitive_state', None) or {}
            props = getattr(f, 'props', None) or {}
            src = _to_utf8(props.get('src') or '')
            npath = getattr(f, 'native_path', None)
            is_text = (
                bool(getattr(comp, '_is_ore_label_prim', False))
                or cname in ('LabelPrimitive', 'OreLabelPrimitive', 'OreFieldTextPrimitive')
                or ('ore_px_pool' in pstate)
                or ('ore_sm_pool' in pstate)
                or ('ore_text_paint' in pstate)
                or ('textures/pyreact_ore/type/' in src)
                or ('textures/pyreact_ore/glyph' in src)
                or ('textures/pyreact_ore/font' in src)
            )
            if is_text and npath:
                _hide_ctrl(host.GetBaseUIControl(npath))
                for pool_key in ('ore_px_pool', 'ore_sm_pool'):
                    for slot in (pstate.get(pool_key) or ()):
                        if slot and slot[0] is not None and slot[2]:
                            _hide_ctrl(slot[0])
            for ch in getattr(f, 'child_fibers', None) or ():
                _walk(ch)

        _walk(host._root_fiber)
        host._ore_parity_hidden_text = hidden_ctrls
        changed = len(hidden_ctrls)
    else:
        hidden_ctrls = getattr(host, '_ore_parity_hidden_text', None) or []
        for ctrl in hidden_ctrls:
            try:
                ctrl.SetVisible(True, False)
                changed += 1
            except Exception:
                pass
        host._ore_parity_hidden_text = []
    host._commit_native_dirty = True
    try:
        pyreact.native.update_screen(host, True)
    except Exception:
        pass

_result = json.dumps({'visible': want_visible, 'changed_controls': changed})
""" % (bool(visible),)
    raw = _exec_game_py2(session_file, owner, py2, tmp_dir, "textvis_%s_%s" % (tag, "on" if visible else "off"))
    return json.loads(raw) if isinstance(raw, str) else (raw or {})


def _capture_textless_wgc(
    session_file: str,
    owner: str,
    game_pid: int,
    hwnd: int,
    tmp_dir: Path,
    out_img: Path,
    scene_id: str,
    focus_checks: List[Dict[str, Any]],
) -> Dict[str, Any]:
    """Park mouse in background, freeze animations, hide text, capture WGC JPEG, and cleanly restore."""
    _verify_focus_guard("before_textless_" + scene_id, game_pid, focus_checks)
    _park_game_mouse_background(hwnd, cx=0, cy=0, settle_s=0.10)
    _set_game_animations_frozen(session_file, owner, tmp_dir, True, scene_id + "_on")
    hide_info: Dict[str, Any] = {}
    restore_info: Dict[str, Any] = {}
    try:
        hide_info = _set_game_text_nodes_visible(session_file, owner, tmp_dir, False, scene_id)
        time.sleep(0.15)
        shot_info = _capture_wgc(session_file, owner, out_img)
    finally:
        try:
            restore_info = _set_game_text_nodes_visible(session_file, owner, tmp_dir, True, scene_id)
        finally:
            try:
                _set_game_animations_frozen(session_file, owner, tmp_dir, False, scene_id + "_off")
            finally:
                time.sleep(0.08)
    _verify_focus_guard("after_textless_" + scene_id, game_pid, focus_checks)
    return {
        "scene": scene_id,
        "hidden_controls": int(hide_info.get("changed_controls", 0)),
        "restored_controls": int(restore_info.get("changed_controls", 0)),
        "screenshot": shot_info,
    }


# ---------------------------------------------------------------------------
# Exact Same-Geometry Rust Headless Reference Renderer (Python 2.7 subprocess)
# ---------------------------------------------------------------------------

_RUST_TEXTLESS_DRIVER_PY2 = r"""# -*- coding: utf-8 -*-
import io
import json
import os
import sys

sys.path.insert(0, os.path.abspath("tools"))
from verify_headless_oreui import OreUiHeadlessSession, _ensure_dirs
from verify_closed_loop import _hide_all_text_glyphs, _restore_hidden_glyphs


def _to_utf8(v):
    if isinstance(v, unicode):
        return v.encode("utf-8")
    if isinstance(v, str):
        return v
    return ""


def _subtree_has_text(fiber, needle_utf8):
    if fiber is None or not getattr(fiber, "_mounted", False):
        return False
    props = getattr(fiber, "props", None) or {}
    for field in ("content", "label", "title", "text"):
        s = _to_utf8(props.get(field))
        if s and needle_utf8 in s:
            return True
    for ch in getattr(fiber, "child_fibers", None) or ():
        if _subtree_has_text(ch, needle_utf8):
            return True
    return False


def _click_button_fiber_by_text(hl, needle_utf8):
    # Mirror simulate.py click on the innermost Button Fiber whose subtree matches needle_utf8.
    host = hl.pyreact.host._ACTIVE_HOST[0]
    if host is None and hl.pyreact.navigator.top is not None:
        host = hl.pyreact.navigator.top._host
    if host is None or host._root_fiber is None:
        raise RuntimeError("No active Pyreact host in Rust headless driver")

    matches = []

    def _walk(f, anc_btns):
        if f is None or not getattr(f, "_mounted", False):
            return
        comp = getattr(f, "comp_type", None)
        cname = type(comp).__name__ if comp is not None else ""
        props = getattr(f, "props", None) or {}
        cb = props.get("onClick") or props.get("onTouchUp")
        is_btn = (cname == "ButtonPrimitive") or (callable(cb) and cname.endswith("Primitive"))
        content = _to_utf8(props.get("content"))
        if content and (needle_utf8 in content) and anc_btns:
            b = anc_btns[-1]
            if b not in matches:
                matches.append(b)
        next_anc = anc_btns + ([f] if is_btn else [])
        for ch in getattr(f, "child_fibers", None) or ():
            _walk(ch, next_anc)

    _walk(host._root_fiber, [])
    if not matches:
        def _walk_fallback(f):
            if f is None or not getattr(f, "_mounted", False):
                return
            props = getattr(f, "props", None) or {}
            cb = props.get("onClick") or props.get("onTouchUp")
            if callable(cb) and _subtree_has_text(f, needle_utf8):
                if f not in matches:
                    matches.append(f)
            for ch in getattr(f, "child_fibers", None) or ():
                _walk_fallback(ch)
        _walk_fallback(host._root_fiber)

    if not matches:
        raise RuntimeError("Could not locate clickable Button Fiber for %r" % (needle_utf8,))
    target = matches[0]
    cb = target.props.get("onClick") or target.props.get("onTouchUp")
    cb()
    hl.step_frames(10)


def _count_visible_native_glints(hl):
    host = hl.pyreact.host._ACTIVE_HOST[0]
    if host is None or host._root_fiber is None:
        return 0
    active = [0]

    def _walk(f):
        if f is None or not getattr(f, "_mounted", False):
            return
        props = getattr(f, "props", None) or {}
        src = _to_utf8(props.get("src") or "")
        if "icon-highlight-spritesheet" in src:
            npath = getattr(f, "native_path", None)
            if npath:
                ctrl = host.GetBaseUIControl(npath)
                if ctrl is not None and hasattr(ctrl, "GetVisible") and ctrl.GetVisible():
                    active[0] += 1
        for ch in getattr(f, "child_fibers", None) or ():
            _walk(ch)

    _walk(host._root_fiber)
    return active[0]


def main():
    cfg_path = sys.argv[1]
    with io.open(cfg_path, "r", encoding="utf-8") as f:
        cfg = json.load(f)

    pw = int(cfg["phys_width"])
    ph = int(cfg["phys_height"])
    gs = float(cfg["gui_scale"])
    safe_insets = cfg.get("safe_area_insets") or [0.0, 0.0, 0.0, 0.0]
    oracle_bg = bool(cfg.get("oracle_bg", False))
    out_dir = str(cfg["out_dir"].encode("utf-8") if isinstance(cfg["out_dir"], unicode) else cfg["out_dir"])
    _ensure_dirs(out_dir)

    res = {"phys_width": pw, "phys_height": ph, "gui_scale": gs}
    results = {}

    def _render_textless(hl, scene_id):
        hl.session.move_mouse(0.0, 0.0)
        hl.step_frames(2)
        out_png = os.path.join(out_dir, "rust_textless_%s.png" % scene_id)
        hidden = _hide_all_text_glyphs(hl)
        try:
            hl.render_png(out_png)
        finally:
            _restore_hidden_glyphs(hl, hidden)
        results[scene_id] = {
            "path": out_png,
            "width": pw,
            "height": ph,
            "gui_scale": gs,
            "hidden_glyphs": len(hidden),
            "active_glints": _count_visible_native_glints(hl),
        }

    with OreUiHeadlessSession(
        res=res,
        touch_mode=False,
        animations_enabled=False,
        oracle_bg=oracle_bg,
    ) as hl:
        if any(abs(float(v)) > 1e-4 for v in safe_insets):
            hl.session.set_viewport(pw, ph, gui_scale=gs, safe_area_insets=safe_insets)
            hl.step_frames(2)

        from oreui_showcase import boards

        # 1. settings_acc
        hl.push_board("settings_acc", settle_frames=8)
        _render_textless(hl, "settings_acc")

        # 2. settings_video (same click transition from settings_acc as real NetEase 3.11)
        _click_button_fiber_by_text(hl, "视频")
        _render_textless(hl, "settings_video")

        # 3. edit_world_gen_social_tab1
        hl.pyreact.navigator.reset(boards.build_board("edit_world_gen"))
        hl.step_frames(8)
        _click_button_fiber_by_text(hl, "社交")
        _render_textless(hl, "edit_world_gen_social_tab1")

        # 4. edit_world_delete_modal (no right-pane scroll, matching simulate.py click in NetEase 3.11)
        hl.pyreact.navigator.reset(boards.build_board("edit_world_gen"))
        hl.step_frames(8)
        _click_button_fiber_by_text(hl, "删除世界")
        _render_textless(hl, "edit_world_delete_modal")

        scr = hl.session.get_screen_info() or {}

    sys.stdout.write(json.dumps({
        "ok": True,
        "screen_info": scr,
        "scenes": results,
    }))


if __name__ == "__main__":
    main()
"""


def _render_rust_textless_references(
    geometry: Dict[str, Any],
    pixel_dir: Path,
    tmp_dir: Path,
) -> Dict[str, Any]:
    """Render all 4 textless reference PNGs in Rust Headless at exact real-game geometry/scale."""
    pixel_dir.mkdir(parents=True, exist_ok=True)
    driver_path = tmp_dir / "rust_textless_driver.py"
    cfg_path = tmp_dir / "rust_textless_cfg.json"
    driver_path.write_text(_RUST_TEXTLESS_DRIVER_PY2, encoding="utf-8")
    cfg = {
        "phys_width": int(geometry["phys_width"]),
        "phys_height": int(geometry["phys_height"]),
        "gui_scale": float(geometry["gui_scale"]),
        "safe_area_insets": list(geometry.get("safe_area_insets") or [0.0, 0.0, 0.0, 0.0]),
        "oracle_bg": bool(geometry.get("oracle_mode", False)),
        "out_dir": str(pixel_dir),
    }
    cfg_path.write_text(json.dumps(cfg, ensure_ascii=False, indent=2), encoding="utf-8")
    proc = subprocess.run(
        [PY27_EXE, str(driver_path), str(cfg_path)],
        cwd=str(REPO_ROOT),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=90,
        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
    )
    if proc.returncode != 0:
        raise RuntimeError(
            "Rust textless reference renderer failed (rc=%d):\nSTDOUT: %s\nSTDERR: %s"
            % (proc.returncode, proc.stdout, proc.stderr)
        )
    return json.loads(proc.stdout.strip())


# ---------------------------------------------------------------------------
# WGC Client-Area Alignment, Connected-Component Comparator & Montage Builder
# ---------------------------------------------------------------------------

def _resolve_wgc_crop_box(
    wgc_size: Tuple[int, int],
    geometry: Dict[str, Any],
) -> Tuple[Tuple[int, int, int, int], bool]:
    """Determine client-area crop box inside a WGC capture.

    MCDK's `capture_game_window` captures the Minecraft client area only (no Win32 titlebar/border)
    and scales to 480p JPEG. If a capture ever matches the full outer Win32 window frame instead,
    proportionally crop out the titlebar/border using `(client_left - win_left, client_top - win_top)`.
    """
    jw, jh = int(wgc_size[0]), int(wgc_size[1])
    win32 = geometry.get("win32") or {}
    wsz = win32.get("win_size")
    csz = win32.get("client_size")
    coff = win32.get("client_offset_in_window")
    if not (wsz and csz and coff):
        return (0, 0, jw, jh), True

    ww, wh = int(wsz[0]), int(wsz[1])
    cw, ch = int(csz[0]), int(csz[1])
    ox, oy = int(coff[0]), int(coff[1])
    if ww <= 0 or wh <= 0 or cw <= 0 or ch <= 0 or (ww == cw and wh == ch):
        return (0, 0, jw, jh), True

    jpg_aspect = float(jw) / float(max(1, jh))
    client_aspect = float(cw) / float(max(1, ch))
    win_aspect = float(ww) / float(max(1, wh))
    exact_win = (jw == ww and jh == wh)
    matches_win_frame = exact_win or (abs(jpg_aspect - win_aspect) + 0.025 < abs(jpg_aspect - client_aspect))
    if not matches_win_frame:
        return (0, 0, jw, jh), True

    x0 = max(0, min(jw - 1, int(round(ox * float(jw) / float(ww)))))
    y0 = max(0, min(jh - 1, int(round(oy * float(jh) / float(wh)))))
    x1 = max(x0 + 1, min(jw, int(round((ox + cw) * float(jw) / float(ww)))))
    y1 = max(y0 + 1, min(jh, int(round((oy + ch) * float(jh) / float(wh)))))
    return (x0, y0, x1, y1), False


def _connected_components_8(mask: Any, diff_map: Any, min_area: int) -> List[Dict[str, Any]]:
    """Find all 8-connected True regions in boolean 2D `mask` with `area >= min_area`."""
    import numpy as np

    h, w = mask.shape
    vis = np.zeros((h, w), dtype=bool)
    ys, xs = np.where(mask)
    clusters: List[Dict[str, Any]] = []
    for y0_n, x0_n in zip(ys.tolist(), xs.tolist()):
        if vis[y0_n, x0_n]:
            continue
        q = deque([(y0_n, x0_n)])
        vis[y0_n, x0_n] = True
        xmin = xmax = x0_n
        ymin = ymax = y0_n
        area = 0
        max_d = 0
        sum_d = 0
        while q:
            y, x = q.popleft()
            area += 1
            dv = int(diff_map[y, x])
            if dv > max_d:
                max_d = dv
            sum_d += dv
            if x < xmin:
                xmin = x
            if x > xmax:
                xmax = x
            if y < ymin:
                ymin = y
            if y > ymax:
                ymax = y
            for ny in (y - 1, y, y + 1):
                if 0 <= ny < h:
                    for nx in (x - 1, x, x + 1):
                        if 0 <= nx < w and mask[ny, nx] and not vis[ny, nx]:
                            vis[ny, nx] = True
                            q.append((ny, nx))
        if area >= min_area:
            clusters.append({
                "area": int(area),
                "bbox": [int(xmin), int(ymin), int(xmax - xmin + 1), int(ymax - ymin + 1)],
                "max_delta": int(max_d),
                "mean_delta": round(float(sum_d) / float(area), 2),
            })
    clusters.sort(key=lambda c: (-c["area"], -c["max_delta"]))
    return clusters


def _compute_symmetric_envelope_diff(
    real_im: Any,
    rust_full_im: Any,
    *,
    is_jpeg: bool,
) -> Tuple[Any, Any, Any]:
    """Compute `(sym_env_diff, raw_max_diff, rust_resized_im)` between WGC capture and native Rust PNG.

    - Exact native PNG (`not is_jpeg` and same dimensions): zero-slack pixel-for-pixel diff!
    - Downscaled / 480p Q=75 4:2:0 WGC JPEG: computes the symmetric resampling-footprint +
      Q=75 4:2:0 chroma envelope so sub-pixel downscale phase on 1px sharp lines and 4:2:0 chroma
      block averaging never trigger false positives, while BOTH extra/shifted/wrong-colored pixels
      AND missing 1px borders/dividers are caught cleanly!
    """
    import numpy as np
    from PIL import Image

    w, h = real_im.size
    pw, ph = rust_full_im.size
    downscaled = (pw != w) or (ph != h)
    rust_resized = rust_full_im.resize((w, h), Image.Resampling.BILINEAR) if downscaled else rust_full_im

    ra = np.asarray(real_im, dtype=np.int16)
    rba = np.asarray(rust_resized, dtype=np.int16)
    raw_max_diff = np.abs(ra - rba).max(axis=2)

    if (not is_jpeg) and (not downscaled):
        return raw_max_diff, raw_max_diff, rust_resized

    # Forward envelope: each real pixel vs the source footprint in native `rust_full_im`
    rf = np.asarray(rust_full_im, dtype=np.int16)
    sx = (np.arange(w, dtype=np.float32) + 0.5) * (float(pw) / float(w))
    sy = (np.arange(h, dtype=np.float32) + 0.5) * (float(ph) / float(h))
    rx = max(1, int(math.ceil(float(pw) / float(w)))) if downscaled else 1
    ry = max(1, int(math.ceil(float(ph) / float(h)))) if downscaled else 1
    ix = np.clip(np.round(sx).astype(np.int32), 0, pw - 1)
    iy = np.clip(np.round(sy).astype(np.int32), 0, ph - 1)

    lo_r = np.full((h, w, 3), 255, dtype=np.int16)
    hi_r = np.full((h, w, 3), 0, dtype=np.int16)
    for dy in range(-ry, ry + 1):
        yy = np.clip(iy + dy, 0, ph - 1)
        for dx in range(-rx, rx + 1):
            xx = np.clip(ix + dx, 0, pw - 1)
            patch = rf[np.ix_(yy, xx)]
            lo_r = np.minimum(lo_r, patch)
            hi_r = np.maximum(hi_r, patch)

    if is_jpeg:
        # Match MCDK's IJG Q=75 4:2:0 JPEG chroma subsampling spread on saturated sharp icons/bars
        buf = io.BytesIO()
        rust_resized.save(buf, format="JPEG", quality=75, subsampling="4:2:0")
        buf.seek(0)
        rj = np.asarray(Image.open(buf).convert("RGB"), dtype=np.int16)
        pad_j = np.pad(rj, ((1, 1), (1, 1), (0, 0)), mode="edge")
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                p = pad_j[1 + dy:1 + dy + h, 1 + dx:1 + dx + w]
                lo_r = np.minimum(lo_r, p)
                hi_r = np.maximum(hi_r, p)
        cmp_rust = rj
    else:
        cmp_rust = rba

    fwd = np.maximum(np.maximum(0, lo_r - ra), np.maximum(0, ra - hi_r)).max(axis=2)

    # Reverse envelope: each `cmp_rust` pixel vs real 3x3 neighborhood (catches missing thin borders!)
    pad_a = np.pad(ra, ((1, 1), (1, 1), (0, 0)), mode="edge")
    lo_a = np.full((h, w, 3), 255, dtype=np.int16)
    hi_a = np.full((h, w, 3), 0, dtype=np.int16)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            p = pad_a[1 + dy:1 + dy + h, 1 + dx:1 + dx + w]
            lo_a = np.minimum(lo_a, p)
            hi_a = np.maximum(hi_a, p)
    rev = np.maximum(np.maximum(0, lo_a - cmp_rust), np.maximum(0, cmp_rust - hi_a)).max(axis=2)
    sym_env = np.maximum(fwd, rev)
    return sym_env, raw_max_diff, rust_resized


def _save_diff_montage(
    scene_id: str,
    real_im: Any,
    rust_im: Any,
    sym_env_diff: Any,
    raw_max_diff: Any,
    clusters: List[Dict[str, Any]],
    summary_text: str,
    passed: bool,
    montage_path: Path,
) -> None:
    """Save 3-panel `[Real NetEase 3.11 | Rust Headless | 4x Amplified Diff + Clusters]` montage PNG."""
    import numpy as np
    from PIL import Image, ImageDraw

    w, h = real_im.size
    header_h = 26
    pad = 4
    canvas = Image.new("RGB", (w * 3 + pad * 2, h + header_h), (24, 25, 28))
    real_panel = real_im.copy()
    rust_panel = rust_im.copy()

    # Diff panel: 4x amplified RGB abs diff tinted with bright magenta where envelope exceeds threshold
    ra = np.asarray(real_im, dtype=np.int16)
    sa = np.asarray(rust_im, dtype=np.int16)
    amp = np.clip(np.abs(ra - sa) * 4, 0, 255).astype(np.uint8)
    diff_panel = Image.fromarray(amp, mode="RGB")

    if clusters:
        draw_r = ImageDraw.Draw(real_panel)
        draw_d = ImageDraw.Draw(diff_panel)
        for c in clusters[:16]:
            bx, by, bw, bh = c["bbox"]
            box = [max(0, bx - 1), max(0, by - 1), min(w - 1, bx + bw), min(h - 1, by + bh)]
            draw_r.rectangle(box, outline=(255, 64, 64), width=2)
            draw_d.rectangle(box, outline=(255, 64, 64), width=2)

    canvas.paste(real_panel, (0, header_h))
    canvas.paste(rust_panel, (w + pad, header_h))
    canvas.paste(diff_panel, (w * 2 + pad * 2, header_h))

    draw = ImageDraw.Draw(canvas)
    badge_color = (60, 170, 75) if passed else (215, 55, 55)
    draw.rectangle([0, 0, 58, header_h - 1], fill=badge_color)
    draw.text((10, 7), "PASS" if passed else "FAIL", fill=(255, 255, 255))
    draw.text((68, 7), "%s | %s" % (scene_id, summary_text), fill=(235, 238, 242))

    montage_path.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(montage_path, format="PNG")


def _compare_real_vs_rust_image(
    scene_id: str,
    real_path: Path,
    rust_full_path: Path,
    montage_path: Path,
    geometry: Dict[str, Any],
    *,
    crop_box: Optional[Tuple[int, int, int, int]] = None,
) -> Dict[str, Any]:
    """Compare real NetEase 3.11 textless WGC capture vs native-res Rust Headless textless PNG."""
    import numpy as np
    from PIL import Image

    if not real_path.is_file():
        raise FileNotFoundError("Missing real capture: %s" % real_path)
    if not rust_full_path.is_file():
        raise FileNotFoundError("Missing Rust reference PNG: %s" % rust_full_path)

    magic = real_path.read_bytes()[:4]
    is_jpeg = magic[:2] == b"\xff\xd8"

    with Image.open(real_path) as im_real_orig:
        real_orig = im_real_orig.convert("RGB")
    with Image.open(rust_full_path) as im_rust_orig:
        rust_full = im_rust_orig.convert("RGB")

    wgc_w, wgc_h = real_orig.size
    if crop_box is None:
        crop_box, client_area_only = _resolve_wgc_crop_box((wgc_w, wgc_h), geometry)
    else:
        client_area_only = (crop_box == (0, 0, wgc_w, wgc_h))

    real_cropped = real_orig if crop_box == (0, 0, wgc_w, wgc_h) else real_orig.crop(crop_box)
    cmp_w, cmp_h = real_cropped.size
    phys_w, phys_h = rust_full.size
    gui_scale = float(geometry.get("gui_scale") or 2.0)

    # Effective pixel scale in the compared image (scales down proportionally if WGC is 480p)
    eff_scale = gui_scale * (float(cmp_h) / float(max(1, phys_h)))
    min_area = max(16, int(round(eff_scale * eff_scale * 4.0)))
    raw_thr = 18 if is_jpeg else 10
    env_thr = 22 if is_jpeg else 10

    sym_env, raw_max, rust_resized = _compute_symmetric_envelope_diff(
        real_cropped, rust_full, is_jpeg=is_jpeg
    )

    ra = np.asarray(real_cropped, dtype=np.int16)
    sa = np.asarray(rust_resized, dtype=np.int16)
    raw_mae = float(np.abs(ra - sa).mean())
    r_luma = 0.299 * ra[:, :, 0] + 0.587 * ra[:, :, 1] + 0.114 * ra[:, :, 2]
    s_luma = 0.299 * sa[:, :, 0] + 0.587 * sa[:, :, 1] + 0.114 * sa[:, :, 2]
    raw_luma_mae = float(np.abs(r_luma - s_luma).mean())
    raw_p95 = float(np.percentile(raw_max, 95))
    raw_p99 = float(np.percentile(raw_max, 99))
    raw_mismatch_ratio = float((raw_max > raw_thr).mean())

    env_mae = float(sym_env.mean())
    env_p99 = float(np.percentile(sym_env, 99))
    env_mask = sym_env > env_thr
    env_mismatch_ratio = float(env_mask.mean())
    clusters = _connected_components_8(env_mask, sym_env, min_area)

    # Strict-but-realistic pass gates accounting for 480p Q=75 4:2:0 WGC JPEG vs lossless PNG
    max_raw_mae = 6.0 if is_jpeg else 3.0
    max_env_mae = 2.5 if is_jpeg else 1.0
    max_env_p99 = 20.0 if is_jpeg else 10.0
    max_env_ratio = 0.005 if is_jpeg else 0.001

    passed = (
        len(clusters) == 0
        and raw_mae <= max_raw_mae
        and env_mae <= max_env_mae
        and env_p99 <= max_env_p99
        and env_mismatch_ratio <= max_env_ratio
    )

    summary_text = (
        "%dx%d (native %dx%d %s) raw_mae=%.2f env_mae=%.2f env_p99=%.1f clusters=%d (thr=%d,minA=%d)"
        % (
            cmp_w, cmp_h, phys_w, phys_h, "JPEG" if is_jpeg else "PNG",
            raw_mae, env_mae, env_p99, len(clusters), env_thr, min_area,
        )
    )
    _save_diff_montage(
        scene_id,
        real_cropped,
        rust_resized,
        sym_env,
        raw_max,
        clusters,
        summary_text,
        passed,
        montage_path,
    )

    return {
        "scene": scene_id,
        "passed": passed,
        "is_jpeg": is_jpeg,
        "wgc_size": [wgc_w, wgc_h],
        "crop_box": list(crop_box),
        "client_area_only": client_area_only,
        "compared_size": [cmp_w, cmp_h],
        "rust_native_size": [phys_w, phys_h],
        "downscaled": (cmp_w != phys_w) or (cmp_h != phys_h),
        "effective_scale": round(eff_scale, 4),
        "raw_threshold": raw_thr,
        "envelope_threshold": env_thr,
        "min_cluster_area": min_area,
        "mae": round(raw_mae, 4),
        "luma_mae": round(raw_luma_mae, 4),
        "p95_delta": round(raw_p95, 2),
        "p99_delta": round(raw_p99, 2),
        "mismatch_ratio": round(raw_mismatch_ratio, 6),
        "envelope_mae": round(env_mae, 4),
        "envelope_p99_delta": round(env_p99, 2),
        "envelope_mismatch_ratio": round(env_mismatch_ratio, 6),
        "cluster_count": len(clusters),
        "largest_cluster_area": int(clusters[0]["area"]) if clusters else 0,
        "clusters": clusters[:16],
        "real_path": str(real_path),
        "rust_path": str(rust_full_path),
        "montage_path": str(montage_path),
        "limits": {
            "max_raw_mae": max_raw_mae,
            "max_envelope_mae": max_env_mae,
            "max_envelope_p99": max_env_p99,
            "max_envelope_mismatch_ratio": max_env_ratio,
            "max_clusters": 0,
        },
    }


def _launch_guarded_daemon(project: Path, owner: str, game_exe: str, preset: str, wait_s: int) -> Tuple[subprocess.Popen, Dict[str, Any]]:
    if not KEEP_DAEMON_PY.is_file():
        raise FileNotFoundError("Missing tools/keep_mcdk_daemon.py")
    cmd = [
        sys.executable,
        "-X",
        "utf8",
        str(KEEP_DAEMON_PY),
        "--project",
        str(project),
        "--owner",
        owner,
        "--game-exe",
        str(game_exe),
        "--preset",
        preset,
        "--wait",
        str(wait_s),
    ]
    proc = subprocess.Popen(
        cmd,
        cwd=str(REPO_ROOT),
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        encoding="utf-8",
        errors="replace",
        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
    )
    assert proc.stdout is not None
    # keep_mcdk_daemon.py prints a single-line JSON readiness summary on stdout and flushes immediately.
    line = proc.stdout.readline()
    if not line:
        err = proc.stderr.read() if proc.stderr else ""
        proc.wait(timeout=10)
        raise RuntimeError("keep_mcdk_daemon.py failed before readiness (rc=%s): %s" % (proc.returncode, err))
    info = json.loads(line.strip())
    return proc, info


def _stop_instance_and_daemon(
    session_file: Optional[str],
    owner: str,
    daemon_proc: Optional[subprocess.Popen],
    *,
    game_pid: int = 0,
    mcdk_pid: int = 0,
    pre_mc_pids: Optional[Set[int]] = None,
) -> Dict[str, Any]:
    stop_res: Dict[str, Any] = {"instances_stop_ok": False, "daemon_terminated": False}
    if session_file:
        for force_flag in (False, True):
            cmd = [
                sys.executable,
                "-X",
                "utf8",
                str(SCRIPTS_DIR / "instances.py"),
                "stop",
                "--session",
                session_file,
                "--owner",
                owner,
            ]
            if force_flag:
                cmd.append("--force")
            proc = subprocess.run(
                cmd,
                cwd=str(REPO_ROOT),
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=30,
                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
            )
            if proc.returncode == 0:
                stop_res["instances_stop_ok"] = True
                stop_res["used_force"] = force_flag
                break
            stop_res["stop_stderr"] = (proc.stderr or proc.stdout or "").strip()

    if daemon_proc is not None:
        try:
            if daemon_proc.poll() is None:
                daemon_proc.terminate()
                daemon_proc.wait(timeout=8.0)
            stop_res["daemon_terminated"] = True
        except Exception:
            try:
                daemon_proc.kill()
                daemon_proc.wait(timeout=5.0)
                stop_res["daemon_terminated"] = True
            except Exception as exc:
                stop_res["daemon_kill_error"] = str(exc)
        finally:
            for st in (daemon_proc.stdout, daemon_proc.stderr):
                if st is not None:
                    try:
                        st.close()
                    except Exception:
                        pass

    if pre_mc_pids is not None:
        # Process-isolated wait: wait up to 3s for OUR spawned PIDs only (NEVER touch pre-existing PIDs!)
        deadline = time.monotonic() + 3.0
        while time.monotonic() < deadline:
            if (not _is_pid_alive(game_pid)) and (not _is_pid_alive(mcdk_pid)):
                break
            time.sleep(0.2)
        post_mc_pids = _list_minecraft_pids()
        new_leaked_mc_pids = sorted(post_mc_pids - pre_mc_pids)
        own_game_alive = _is_pid_alive(game_pid) or (game_pid > 0 and game_pid in post_mc_pids)
        own_mcdk_alive = _is_pid_alive(mcdk_pid)
        own_proc_cleaned = (not own_game_alive) and (not own_mcdk_alive) and (len(new_leaked_mc_pids) == 0)
        stop_res.update({
            "own_game_pid": int(game_pid),
            "own_mcdk_pid": int(mcdk_pid),
            "own_game_alive": own_game_alive,
            "own_mcdk_alive": own_mcdk_alive,
            "pre_existing_mc_pids": sorted(pre_mc_pids),
            "post_mc_pids": sorted(post_mc_pids),
            "new_leaked_mc_pids": new_leaked_mc_pids,
            "own_proc_cleaned": own_proc_cleaned,
            "leaked_mc_procs": len(new_leaked_mc_pids),
            "remaining_mc_procs": len(new_leaked_mc_pids),
            "global_mc_procs_after": len(post_mc_pids),
        })
    else:
        time.sleep(0.5)
        post_mc_pids = _list_minecraft_pids()
        stop_res["remaining_mc_procs"] = len(post_mc_pids)
        stop_res["global_mc_procs_after"] = len(post_mc_pids)
    return stop_res


# ---------------------------------------------------------------------------
# Offline Rust Reference + Pixel Comparator Self-Test (NO Minecraft Launch!)
# ---------------------------------------------------------------------------

def run_self_test_rust(out_dir: Path) -> Dict[str, Any]:
    """Verify Rust textless reference renderer, pixel comparator, JPEG thresholds & process helpers offline."""
    import numpy as np
    from PIL import Image

    out_dir.mkdir(parents=True, exist_ok=True)
    pixel_dir = out_dir / "self_test_rust"
    pixel_dir.mkdir(parents=True, exist_ok=True)
    tmp_dir = Path(tempfile.mkdtemp(prefix="oreui_ne311_selftest_"))
    t0 = time.monotonic()

    # Representative real NetEase 3.11 desktop geometry (1326x801 @ 3x -> 442x267 logical, WGC 795x480)
    geometry: Dict[str, Any] = {
        "screen_size": [442.0, 267.0],
        "view_info": [1326.0, 801.0, 0.0, 0.0],
        "phys_width": 1326,
        "phys_height": 801,
        "phys_source": "synthetic_selftest",
        "gui_scale": 3.0,
        "gui_scale_rounded": 3,
        "ore_gui_scale": 3.0,
        "safe_area_insets": [0.0, 0.0, 0.0, 0.0],
        "oracle_mode": False,
        "win32": {
            "hwnd": 0,
            "win_rect": [0, 0, 1342, 840],
            "client_rect": [8, 31, 1326, 801],
            "client_offset_in_window": [8, 31],
            "win_size": [1342, 840],
            "client_size": [1326, 801],
        },
    }

    report: Dict[str, Any] = {
        "passed": False,
        "mode": "self_test_rust",
        "geometry": geometry,
        "process_helpers": {},
        "rust_render": None,
        "exact_png_parity": {},
        "synthetic_wgc_jpeg_parity": {},
        "negative_defect_detection": {},
        "error": None,
    }
    try:
        # 1. Process-isolation helper sanity (read-only)
        mc_pids = _list_minecraft_pids()
        self_alive = _is_pid_alive(os.getpid())
        zero_alive = _is_pid_alive(0)
        report["process_helpers"] = {
            "existing_mc_pids_count": len(mc_pids),
            "self_pid_alive": self_alive,
            "zero_pid_alive": zero_alive,
            "ok": bool(self_alive and (not zero_alive)),
        }
        if not report["process_helpers"]["ok"]:
            raise AssertionError("Process isolation helper self-check failed: %r" % (report["process_helpers"],))

        # 2. Render all 4 scenes in Rust Headless
        rust_res = _render_rust_textless_references(geometry, pixel_dir, tmp_dir)
        report["rust_render"] = rust_res
        scenes_meta = rust_res.get("scenes") or {}
        for sid in PIXEL_PARITY_SCENES:
            if sid not in scenes_meta:
                raise AssertionError("Rust reference driver omitted scene %r" % sid)
            rust_png = Path(scenes_meta[sid]["path"])
            if not rust_png.is_file():
                raise AssertionError("Missing Rust reference PNG: %s" % rust_png)

            # 2a. Exact lossless PNG self-comparison (must be 0.0 MAE, 0 clusters)
            exact = _compare_real_vs_rust_image(
                sid + "_exact",
                rust_png,
                rust_png,
                pixel_dir / ("diff_exact_%s.png" % sid),
                geometry,
            )
            report["exact_png_parity"][sid] = exact
            if (not exact["passed"]) or exact["mae"] != 0.0 or exact["cluster_count"] != 0:
                raise AssertionError("Exact PNG self-parity failed for %s: %r" % (sid, exact))

            # 2b. Synthetic 480p Q=75 4:2:0 WGC JPEG comparison (exact same size/codec as MCDK!)
            syn_jpg = pixel_dir / ("synthetic_wgc480p_%s.jpg" % sid)
            with Image.open(rust_png) as im_full:
                rgb_full = im_full.convert("RGB")
                w480 = int(round(rgb_full.width * 480.0 / float(rgb_full.height)))
                rgb_full.resize((w480, 480), Image.Resampling.BILINEAR).save(
                    syn_jpg, format="JPEG", quality=75, subsampling="4:2:0"
                )
            syn = _compare_real_vs_rust_image(
                sid + "_wgc480p",
                syn_jpg,
                rust_png,
                pixel_dir / ("diff_wgc480p_%s.png" % sid),
                geometry,
            )
            report["synthetic_wgc_jpeg_parity"][sid] = syn
            if not syn["passed"] or syn["cluster_count"] != 0 or not Path(syn["montage_path"]).is_file():
                raise AssertionError("Synthetic 480p JPEG self-parity failed for %s: %r" % (sid, syn))

        # 3. Negative defect-injection tests (prove comparator HARD FAILS on real rendering bugs!)
        acc_png = Path(scenes_meta["settings_acc"]["path"])
        with Image.open(acc_png) as im_acc:
            arr_acc = np.asarray(im_acc.convert("RGB")).copy()
        w480 = int(round(arr_acc.shape[1] * 480.0 / float(arr_acc.shape[0])))

        # Defect A: 24x20 wrong-color rectangle on switch area
        arr_bug_a = arr_acc.copy()
        arr_bug_a[260:290, 1180:1220] = [190, 50, 50]
        bug_a_jpg = pixel_dir / "synthetic_bug_color.jpg"
        Image.fromarray(arr_bug_a).resize((w480, 480), Image.Resampling.BILINEAR).save(
            bug_a_jpg, format="JPEG", quality=75, subsampling="4:2:0"
        )
        res_bug_a = _compare_real_vs_rust_image(
            "bug_wrong_color",
            bug_a_jpg,
            acc_png,
            pixel_dir / "diff_bug_wrong_color.png",
            geometry,
        )

        # Defect B: 6px vertical shift (layout/offset regression)
        arr_bug_b = np.full_like(arr_acc, 30)
        arr_bug_b[9:, :, :] = arr_acc[:-9, :, :]
        bug_b_jpg = pixel_dir / "synthetic_bug_shift.jpg"
        Image.fromarray(arr_bug_b).resize((w480, 480), Image.Resampling.BILINEAR).save(
            bug_b_jpg, format="JPEG", quality=75, subsampling="4:2:0"
        )
        res_bug_b = _compare_real_vs_rust_image(
            "bug_vertical_shift",
            bug_b_jpg,
            acc_png,
            pixel_dir / "diff_bug_vertical_shift.png",
            geometry,
        )

        report["negative_defect_detection"] = {
            "wrong_color_rejected": (not res_bug_a["passed"]) and (res_bug_a["cluster_count"] >= 1),
            "wrong_color_clusters": res_bug_a["cluster_count"],
            "wrong_color_largest_area": res_bug_a["largest_cluster_area"],
            "vertical_shift_rejected": (not res_bug_b["passed"]) and (res_bug_b["cluster_count"] >= 1),
            "vertical_shift_clusters": res_bug_b["cluster_count"],
            "vertical_shift_largest_area": res_bug_b["largest_cluster_area"],
        }
        if not (
            report["negative_defect_detection"]["wrong_color_rejected"]
            and report["negative_defect_detection"]["vertical_shift_rejected"]
        ):
            raise AssertionError(
                "Negative defect-injection failed to catch synthetic bugs: %r"
                % (report["negative_defect_detection"],)
            )

        report["passed"] = True
    except Exception as exc:
        import traceback
        report["error"] = traceback.format_exc()
        report["error_summary"] = str(exc)
    finally:
        report["elapsed_seconds"] = round(time.monotonic() - t0, 2)
        (pixel_dir / "self_test_report.json").write_text(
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


# ---------------------------------------------------------------------------
# Main Automated NetEase 3.11 Parity Flow
# ---------------------------------------------------------------------------

def run_netease311_parity(
    project: Path,
    owner: str,
    game_exe: str,
    preset: str,
    out_dir: Path,
    wait_s: int = 120,
    skip_pixel_parity: bool = False,
) -> Dict[str, Any]:
    out_dir.mkdir(parents=True, exist_ok=True)
    pixel_dir = out_dir / "pixel_parity"
    tmp_dir = Path(tempfile.mkdtemp(prefix="oreui_ne311_"))
    t0 = time.monotonic()

    pre_mc_pids = _list_minecraft_pids()
    report: Dict[str, Any] = {
        "passed": False,
        "project": str(project),
        "owner": owner,
        "game_exe": game_exe,
        "preset": preset,
        "out_dir": str(out_dir),
        "skip_pixel_parity": bool(skip_pixel_parity),
        "pre_mc_pids": sorted(pre_mc_pids),
        "launch": None,
        "geometry": None,
        "focus_checks": [],
        "steps": {},
        "logs": None,
        "cleanup": None,
        "own_proc_cleaned": False,
        "remaining_mc_procs": -1,
        "global_mc_procs_after": -1,
        "pixel_parity": None,
        "error": None,
    }

    daemon_proc: Optional[subprocess.Popen] = None
    session_file: Optional[str] = None
    game_pid = 0
    mcdk_pid = 0
    live_phase_ok = False
    textless_captures: Dict[str, Path] = {}
    geometry: Optional[Dict[str, Any]] = None

    try:
        try:
            # 1. Pure-background guarded launch via keep_mcdk_daemon.py
            daemon_proc, launch_info = _launch_guarded_daemon(project, owner, game_exe, preset, wait_s)
            report["launch"] = launch_info
            session_file = str(launch_info.get("session_file") or "")
            game_pid = int(launch_info.get("game_pid") or 0)
            mcdk_pid = int(launch_info.get("mcdk_pid") or 0)
            if launch_info.get("state") != "ready":
                raise RuntimeError("NetEase 3.11 daemon did not reach ready state: %r" % (launch_info,))
            for flag in ("background_safe", "window_noactivate"):
                if launch_info.get(flag) is not True:
                    raise AssertionError(
                        "Pure-background focus guard contract failed (%s=%r): %r"
                        % (flag, launch_info.get(flag), launch_info)
                    )
            _verify_focus_guard("after_launch", game_pid, report["focus_checks"])

            # 2. Wait for initial UiInitFinished, mount `settings_acc`, query exact geometry, capture WGC
            _wait_for_ui_ready(session_file, owner, tmp_dir, timeout_s=20.0)
            _verify_focus_guard("before_settings_acc", game_pid, report["focus_checks"])
            m_acc = _mount_board(session_file, owner, "settings_acc", tmp_dir)
            geometry = _query_game_geometry(session_file, owner, game_pid, tmp_dir, "settings_acc")
            report["geometry"] = geometry
            hwnd = int((geometry.get("win32") or {}).get("hwnd") or 0)

            t_acc = _dump_ui_tree(session_file, owner, out_dir / "tree_settings_acc.json")
            jpg_acc = _capture_wgc(session_file, owner, out_dir / "01_settings_acc.jpg")
            tl_acc = None
            if not skip_pixel_parity:
                pixel_dir.mkdir(parents=True, exist_ok=True)
                p_tl = pixel_dir / "ne311_textless_settings_acc.jpg"
                tl_acc = _capture_textless_wgc(
                    session_file, owner, game_pid, hwnd, tmp_dir, p_tl, "settings_acc", report["focus_checks"]
                )
                textless_captures["settings_acc"] = p_tl
            _verify_focus_guard("after_settings_acc", game_pid, report["focus_checks"])
            report["steps"]["settings_acc"] = {
                "mount": m_acc,
                "tree_nodes": t_acc["node_count"],
                "screenshot": jpg_acc,
                "textless_capture": tl_acc,
            }

            # 3. Switch Accessibility -> Video via simulate.py & assert single glint (<= 1 active, 0 after 500ms)
            _verify_focus_guard("before_switch_video", game_pid, report["focus_checks"])
            vid_btn_id = _find_button_id_by_ore_text(t_acc["tree"], "视频")
            _run_instances_exec(
                session_file,
                owner,
                ["simulate.py", "click", "--node-id", vid_btn_id, "--timeout", "15", "--settle", "0.25"],
                timeout=30.0,
            )
            glint_mid = _inspect_native_glints(session_file, owner, tmp_dir, "video_mid")
            if int(glint_mid["active_glint_count"]) > 1:
                raise AssertionError("Dual glint detected on Accessibility -> Video switch: %r" % (glint_mid,))
            time.sleep(0.65)
            glint_end = _inspect_native_glints(session_file, owner, tmp_dir, "video_end")
            if int(glint_end["active_glint_count"]) != 0:
                raise AssertionError("Glint failed to hide after 500ms: %r" % (glint_end,))
            t_vid = _dump_ui_tree(session_file, owner, out_dir / "tree_settings_video.json")
            mounted_glint_nodes, _ = _count_visible_glints_in_tree(t_vid["tree"])
            jpg_vid = _capture_wgc(session_file, owner, out_dir / "02_settings_video.jpg")
            tl_vid = None
            if not skip_pixel_parity:
                p_tl = pixel_dir / "ne311_textless_settings_video.jpg"
                tl_vid = _capture_textless_wgc(
                    session_file, owner, game_pid, hwnd, tmp_dir, p_tl, "settings_video", report["focus_checks"]
                )
                textless_captures["settings_video"] = p_tl
            _verify_focus_guard("after_switch_video", game_pid, report["focus_checks"])
            report["steps"]["settings_video_switch"] = {
                "clicked_node_id": vid_btn_id,
                "glint_mid": glint_mid,
                "glint_end": glint_end,
                "mounted_glint_nodes": mounted_glint_nodes,
                "tree_nodes": t_vid["node_count"],
                "screenshot": jpg_vid,
                "textless_capture": tl_vid,
            }

            # 4. Mount `edit_world_gen`, open Social Drawer (`社交 (2)`), capture WGC + textless WGC
            _verify_focus_guard("before_edit_world_gen", game_pid, report["focus_checks"])
            m_ew = _mount_board(session_file, owner, "edit_world_gen", tmp_dir)
            t_ew = _dump_ui_tree(session_file, owner, out_dir / "tree_edit_world_gen.json")
            social_btn_id = _find_button_id_by_ore_text(t_ew["tree"], "社交")
            _run_instances_exec(
                session_file,
                owner,
                ["simulate.py", "click", "--node-id", social_btn_id, "--timeout", "15", "--settle", "0.45"],
                timeout=30.0,
            )
            t_soc1 = _dump_ui_tree(session_file, owner, out_dir / "tree_social_drawer_tab1.json")
            jpg_soc1 = _capture_wgc(session_file, owner, out_dir / "03_edit_world_social_tab1.jpg")
            tl_soc1 = None
            if not skip_pixel_parity:
                p_tl = pixel_dir / "ne311_textless_edit_world_gen_social_tab1.jpg"
                tl_soc1 = _capture_textless_wgc(
                    session_file,
                    owner,
                    game_pid,
                    hwnd,
                    tmp_dir,
                    p_tl,
                    "edit_world_gen_social_tab1",
                    report["focus_checks"],
                )
                textless_captures["edit_world_gen_social_tab1"] = p_tl
            _verify_focus_guard("after_social_drawer_open", game_pid, report["focus_checks"])
            report["steps"]["edit_world_social_tab1"] = {
                "mount": m_ew,
                "social_btn_id": social_btn_id,
                "tree_nodes": t_soc1["node_count"],
                "screenshot": jpg_soc1,
                "textless_capture": tl_soc1,
            }

            # 5. Switch Social Drawer Tab 1 (People) -> Tab 2 (Party)
            _verify_focus_guard("before_social_tab2", game_pid, report["focus_checks"])
            party_tab_id = _find_button_id_by_img_src(t_soc1["tree"], "party_0_5x_icon")
            _run_instances_exec(
                session_file,
                owner,
                ["simulate.py", "click", "--node-id", party_tab_id, "--settle", "0.35"],
                timeout=30.0,
            )
            t_soc2 = _dump_ui_tree(session_file, owner, out_dir / "tree_social_drawer_tab2.json")
            party_vis = _find_node_visible_by_key(t_soc2["tree"], "social_tab_party_pane")
            people_vis = _find_node_visible_by_key(t_soc2["tree"], "social_tab_people_pane")
            if party_vis is not True or people_vis is not False:
                raise AssertionError(
                    "Social Drawer Tab 2 switch did not flip pane visibility (party=%r, people=%r)"
                    % (party_vis, people_vis)
                )
            _verify_focus_guard("after_social_tab2", game_pid, report["focus_checks"])
            report["steps"]["edit_world_social_tab2"] = {
                "party_tab_node_id": party_tab_id,
                "party_pane_visible": party_vis,
                "people_pane_visible": people_vis,
                "tree_nodes": t_soc2["node_count"],
            }

            # 6. Remount clean `edit_world_gen`, open Delete World modal (`删除世界`), capture WGC + textless
            _verify_focus_guard("before_delete_modal", game_pid, report["focus_checks"])
            _mount_board(session_file, owner, "edit_world_gen", tmp_dir)
            t_ew2 = _dump_ui_tree(session_file, owner, out_dir / "tree_edit_world_before_delete.json")
            del_btn_id = _find_button_id_by_ore_text(t_ew2["tree"], "删除世界")
            _run_instances_exec(
                session_file,
                owner,
                ["simulate.py", "click", "--node-id", del_btn_id, "--timeout", "15", "--settle", "0.35"],
                timeout=30.0,
            )
            t_del = _dump_ui_tree(session_file, owner, out_dir / "tree_delete_modal.json")
            if not _tree_has_text(t_del["tree"], "你确定吗"):
                raise AssertionError("Delete World confirmation modal did not appear in UI tree after click")
            jpg_del = _capture_wgc(session_file, owner, out_dir / "04_edit_world_delete_modal.jpg")
            tl_del = None
            if not skip_pixel_parity:
                p_tl = pixel_dir / "ne311_textless_edit_world_delete_modal.jpg"
                tl_del = _capture_textless_wgc(
                    session_file,
                    owner,
                    game_pid,
                    hwnd,
                    tmp_dir,
                    p_tl,
                    "edit_world_delete_modal",
                    report["focus_checks"],
                )
                textless_captures["edit_world_delete_modal"] = p_tl
            _verify_focus_guard("after_delete_modal", game_pid, report["focus_checks"])
            report["steps"]["edit_world_delete_modal"] = {
                "delete_btn_id": del_btn_id,
                "tree_nodes": t_del["node_count"],
                "screenshot": jpg_del,
                "textless_capture": tl_del,
            }

            # 7. Inspect logs -> assert 0 `[UI][error]` and 0 app `Traceback`
            _verify_focus_guard("before_logs", game_pid, report["focus_checks"])
            logs = _query_latest_logs(session_file, owner)
            report["logs"] = logs
            _verify_focus_guard("after_logs", game_pid, report["focus_checks"])
            if logs["ui_error_count"] > 0 or logs["traceback_count"] > 0:
                raise AssertionError(
                    "Game logs reported errors (ui_errors=%d, tracebacks=%d): %r"
                    % (logs["ui_error_count"], logs["traceback_count"], logs["ui_errors"] + logs["tracebacks"])
                )

            live_phase_ok = True
        except Exception as exc:
            import traceback
            report["error"] = traceback.format_exc()
            report["error_summary"] = str(exc)
            if session_file and report.get("logs") is None:
                try:
                    report["logs"] = _query_latest_logs(session_file, owner)
                except Exception:
                    pass
        finally:
            # Always stop ONLY our own instance + daemon before running offline Rust pixel comparison!
            cleanup = _stop_instance_and_daemon(
                session_file,
                owner,
                daemon_proc,
                game_pid=game_pid,
                mcdk_pid=mcdk_pid,
                pre_mc_pids=pre_mc_pids,
            )
            report["cleanup"] = cleanup
            report["own_proc_cleaned"] = bool(cleanup.get("own_proc_cleaned"))
            report["remaining_mc_procs"] = int(cleanup.get("leaked_mc_procs", -1))
            report["global_mc_procs_after"] = int(cleanup.get("global_mc_procs_after", -1))

        # 8. Direct Real NetEase 3.11 Textless WGC <-> Rust Headless Textless Pixel Parity
        pixel_parity_ok = True
        if live_phase_ok and (not skip_pixel_parity):
            try:
                assert geometry is not None, "Missing captured game geometry"
                rust_ref = _render_rust_textless_references(geometry, pixel_dir, tmp_dir)
                rust_scenes = rust_ref.get("scenes") or {}
                per_scene: Dict[str, Any] = {}
                failed_scenes: List[str] = []
                for sid in PIXEL_PARITY_SCENES:
                    real_p = textless_captures.get(sid)
                    rust_meta = rust_scenes.get(sid) or {}
                    rust_p = Path(rust_meta["path"]) if rust_meta.get("path") else None
                    if real_p is None or rust_p is None:
                        raise AssertionError("Missing textless capture or Rust ref for scene %r" % sid)
                    cmp_res = _compare_real_vs_rust_image(
                        sid,
                        real_p,
                        rust_p,
                        pixel_dir / ("diff_%s.png" % sid),
                        geometry,
                    )
                    per_scene[sid] = cmp_res
                    if not cmp_res["passed"]:
                        failed_scenes.append(sid)

                pixel_parity_ok = len(failed_scenes) == 0
                report["pixel_parity"] = {
                    "passed": pixel_parity_ok,
                    "out_dir": str(pixel_dir),
                    "rust_screen_info": rust_ref.get("screen_info"),
                    "failed_scenes": failed_scenes,
                    "scenes": per_scene,
                }
                if not pixel_parity_ok:
                    msg = "Real NetEase 3.11 <-> Rust Headless textless pixel parity failed on: %s" % (
                        ", ".join(failed_scenes)
                    )
                    report["pixel_parity_error"] = msg
                    if not report.get("error_summary"):
                        report["error_summary"] = msg
                    if not report.get("error"):
                        report["error"] = msg
            except Exception as exc:
                import traceback
                pixel_parity_ok = False
                report["pixel_parity"] = {"passed": False, "error": str(exc)}
                report["error"] = traceback.format_exc()
                report["error_summary"] = str(exc)

        cleanup_ok = bool(report["own_proc_cleaned"]) and (int(report["remaining_mc_procs"]) == 0)
        if not cleanup_ok:
            msg = "Process-isolation cleanup failed: own_proc_cleaned=%r leaked_mc_procs=%r" % (
                report["own_proc_cleaned"],
                report["remaining_mc_procs"],
            )
            report["cleanup_error"] = msg
            if not report.get("error_summary"):
                report["error_summary"] = msg
            if not report.get("error"):
                report["error"] = msg

        report["passed"] = bool(live_phase_ok and pixel_parity_ok and cleanup_ok)
    finally:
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
    parser = argparse.ArgumentParser(
        description="Automated pure-background NetEase 3.11 parity & textless pixel-parity verifier (G8c + S5)"
    )
    parser.add_argument("--project", default=str(DEFAULT_PROJECT))
    parser.add_argument("--owner", default=DEFAULT_OWNER)
    parser.add_argument("--game-exe", default=DEFAULT_GAME_EXE)
    parser.add_argument("--preset", default="ui", choices=["ui"])
    parser.add_argument("--wait", type=int, default=120)
    parser.add_argument("--out-dir", default=str(DEFAULT_OUT_DIR))
    parser.add_argument(
        "--skip-pixel-parity",
        action="store_true",
        help="Skip direct WGC textless <-> Rust Headless pixel comparison (enabled by default)",
    )
    parser.add_argument(
        "--self-test-rust",
        action="store_true",
        help="Run offline Rust Headless renderer + pixel comparator + synthetic JPEG/defect self-test (no game launch)",
    )
    args = parser.parse_args()

    out_dir = Path(args.out_dir).resolve()
    if args.self_test_rust:
        st = run_self_test_rust(out_dir)
        print(
            json.dumps(
                {
                    "passed": st["passed"],
                    "mode": st["mode"],
                    "elapsed_seconds": st.get("elapsed_seconds"),
                    "process_helpers": st.get("process_helpers"),
                    "exact_png_parity": {
                        k: {"passed": v["passed"], "mae": v["mae"], "clusters": v["cluster_count"]}
                        for k, v in (st.get("exact_png_parity") or {}).items()
                    },
                    "synthetic_wgc_jpeg_parity": {
                        k: {
                            "passed": v["passed"],
                            "mae": v["mae"],
                            "envelope_mae": v["envelope_mae"],
                            "envelope_p99": v["envelope_p99_delta"],
                            "clusters": v["cluster_count"],
                            "montage": v["montage_path"],
                        }
                        for k, v in (st.get("synthetic_wgc_jpeg_parity") or {}).items()
                    },
                    "negative_defect_detection": st.get("negative_defect_detection"),
                    "report": str(out_dir / "self_test_rust" / "self_test_report.json"),
                    "error_summary": st.get("error_summary"),
                },
                ensure_ascii=False,
                indent=2,
            ),
            flush=True,
        )
        return 0 if st["passed"] else 1

    res = run_netease311_parity(
        project=Path(args.project).resolve(),
        owner=args.owner,
        game_exe=args.game_exe,
        preset=args.preset,
        out_dir=out_dir,
        wait_s=args.wait,
        skip_pixel_parity=bool(args.skip_pixel_parity),
    )
    pp = res.get("pixel_parity") or {}
    pp_summary = None
    if pp:
        pp_summary = {
            "passed": pp.get("passed"),
            "failed_scenes": pp.get("failed_scenes"),
            "scenes": {
                k: {
                    "passed": v.get("passed"),
                    "mae": v.get("mae"),
                    "envelope_mae": v.get("envelope_mae"),
                    "envelope_p99": v.get("envelope_p99_delta"),
                    "clusters": v.get("cluster_count"),
                    "montage": v.get("montage_path"),
                }
                for k, v in (pp.get("scenes") or {}).items()
            },
        }
    print(
        json.dumps(
            {
                "passed": res["passed"],
                "elapsed_seconds": res.get("elapsed_seconds"),
                "focus_checks_passed": len(res.get("focus_checks") or []),
                "steps_completed": sorted((res.get("steps") or {}).keys()),
                "ui_errors": (res.get("logs") or {}).get("ui_error_count"),
                "tracebacks": (res.get("logs") or {}).get("traceback_count"),
                "rollover_lock_tracebacks": (res.get("logs") or {}).get("rollover_lock_tracebacks"),
                "own_proc_cleaned": res.get("own_proc_cleaned"),
                "remaining_mc_procs": res.get("remaining_mc_procs"),
                "global_mc_procs_after": res.get("global_mc_procs_after"),
                "pixel_parity": pp_summary,
                "report": str(out_dir / "report.json"),
                "error_summary": res.get("error_summary") or res.get("cleanup_error"),
            },
            ensure_ascii=False,
            indent=2,
        ),
        flush=True,
    )
    return 0 if res["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
