#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""G8c — Automated Pure-Background NetEase 3.11 Parity & Focus-Guard Regression Gate (Python 3).

Launches NetEase 3.11 EXCLUSIVELY via `tools/keep_mcdk_daemon.py` (pinned `mcdk.exe` +
`native_focus_guard.dll` enforcing `WS_EX_NOACTIVATE`), drives real in-game verification
through `.agents/skills/pyreact-debugging/scripts/{instances.py,mcdk.py,simulate.py,get_ui_tree.py}`,
checks focus invariants BEFORE and AFTER every step, verifies single-glint behavior, non-empty
UI trees, non-black WGC JPEGs, and `0 [UI][error]` / `0 Traceback` logs, and ALWAYS stops the
instance + daemon in `finally:` asserting `remaining_mc_procs == 0`.

Usage (Python 3.12+):
  python tools/verify_netease311_parity.py
  python tools/verify_netease311_parity.py --game-exe "D:\\MCStudioDownload\\game\\MinecraftPE_Netease\\3.11.0.499929\\Minecraft.Windows.exe"
"""

from __future__ import annotations

import argparse
import ctypes
from ctypes import wintypes
import json
import os
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
import time
from typing import Any, Dict, List, Optional, Tuple

REPO_ROOT = Path(__file__).resolve().parents[1]
TOOLS_DIR = REPO_ROOT / "tools"
SCRIPTS_DIR = REPO_ROOT / ".agents" / "skills" / "pyreact-debugging" / "scripts"
KEEP_DAEMON_PY = TOOLS_DIR / "keep_mcdk_daemon.py"
DEFAULT_PROJECT = REPO_ROOT / "examples" / "showcase_addon"
DEFAULT_GAME_EXE = r"D:\MCStudioDownload\game\MinecraftPE_Netease\3.11.0.499929\Minecraft.Windows.exe"
DEFAULT_OWNER = "oreui-v2"
DEFAULT_OUT_DIR = REPO_ROOT / ".runtime" / "netease311_parity"


# ---------------------------------------------------------------------------
# Windows Foreground / Process Helpers (no focus stealing, read-only queries)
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


def _count_minecraft_processes() -> int:
    """Count running `Minecraft.Windows.exe` processes via PowerShell CIM query."""
    if os.name != "nt":
        return 0
    cmd = (
        "$ErrorActionPreference='SilentlyContinue'; "
        "@(Get-CimInstance Win32_Process -Filter \"Name='Minecraft.Windows.exe'\").Count"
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
    raw = (proc.stdout or "").strip()
    try:
        return int(raw)
    except ValueError:
        return -1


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
    tracebacks = [ln for ln in lines if "Traceback (most recent call last)" in ln]
    return {
        "total_lines": len(lines),
        "ui_error_count": len(ui_errors),
        "traceback_count": len(tracebacks),
        "ui_errors": ui_errors[:20],
        "tracebacks": tracebacks[:20],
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

    time.sleep(0.5)
    remaining = _count_minecraft_processes()
    stop_res["remaining_mc_procs"] = remaining
    return stop_res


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
) -> Dict[str, Any]:
    out_dir.mkdir(parents=True, exist_ok=True)
    tmp_dir = Path(tempfile.mkdtemp(prefix="oreui_ne311_"))
    t0 = time.monotonic()

    report: Dict[str, Any] = {
        "passed": False,
        "project": str(project),
        "owner": owner,
        "game_exe": game_exe,
        "preset": preset,
        "out_dir": str(out_dir),
        "launch": None,
        "focus_checks": [],
        "steps": {},
        "logs": None,
        "cleanup": None,
        "error": None,
    }

    daemon_proc: Optional[subprocess.Popen] = None
    session_file: Optional[str] = None
    game_pid = 0

    try:
        # 1. Pure-background guarded launch via keep_mcdk_daemon.py
        daemon_proc, launch_info = _launch_guarded_daemon(project, owner, game_exe, preset, wait_s)
        report["launch"] = launch_info
        session_file = str(launch_info.get("session_file") or "")
        game_pid = int(launch_info.get("game_pid") or 0)
        if launch_info.get("state") != "ready":
            raise RuntimeError("NetEase 3.11 daemon did not reach ready state: %r" % (launch_info,))
        for flag in ("background_safe", "window_noactivate"):
            if launch_info.get(flag) is not True:
                raise AssertionError("Pure-background focus guard contract failed (%s=%r): %r" % (flag, launch_info.get(flag), launch_info))
        _verify_focus_guard("after_launch", game_pid, report["focus_checks"])

        # 2. Wait for initial UiInitFinished, then mount `settings_acc`, verify UI tree & capture WGC JPEG
        _wait_for_ui_ready(session_file, owner, tmp_dir, timeout_s=20.0)
        _verify_focus_guard("before_settings_acc", game_pid, report["focus_checks"])
        m_acc = _mount_board(session_file, owner, "settings_acc", tmp_dir)
        t_acc = _dump_ui_tree(session_file, owner, out_dir / "tree_settings_acc.json")
        jpg_acc = _capture_wgc(session_file, owner, out_dir / "01_settings_acc.jpg")
        _verify_focus_guard("after_settings_acc", game_pid, report["focus_checks"])
        report["steps"]["settings_acc"] = {
            "mount": m_acc,
            "tree_nodes": t_acc["node_count"],
            "screenshot": jpg_acc,
        }

        # 3. Switch Accessibility -> Video via simulate.py & assert single glint (<= 1 active glint, 0 deselect glint)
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
        # Wait past 500ms glint completion and verify clean settle (0 active glints)
        time.sleep(0.65)
        glint_end = _inspect_native_glints(session_file, owner, tmp_dir, "video_end")
        if int(glint_end["active_glint_count"]) != 0:
            raise AssertionError("Glint failed to hide after 500ms: %r" % (glint_end,))
        t_vid = _dump_ui_tree(session_file, owner, out_dir / "tree_settings_video.json")
        # Note: OreHighlightIcon mutates native `ctrl.SetVisible()` directly via fast-path
        # without writing back into Fiber props, so `glint_mid` and `glint_end` above are the
        # authoritative real ModSDK native visibility assertions.
        mounted_glint_nodes, _ = _count_visible_glints_in_tree(t_vid["tree"])
        jpg_vid = _capture_wgc(session_file, owner, out_dir / "02_settings_video.jpg")
        _verify_focus_guard("after_switch_video", game_pid, report["focus_checks"])
        report["steps"]["settings_video_switch"] = {
            "clicked_node_id": vid_btn_id,
            "glint_mid": glint_mid,
            "glint_end": glint_end,
            "mounted_glint_nodes": mounted_glint_nodes,
            "tree_nodes": t_vid["node_count"],
            "screenshot": jpg_vid,
        }

        # 4. Mount `edit_world_gen`, open Social Drawer (`社交 (2)`), capture WGC JPEG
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
        _verify_focus_guard("after_social_drawer_open", game_pid, report["focus_checks"])
        report["steps"]["edit_world_social_tab1"] = {
            "mount": m_ew,
            "social_btn_id": social_btn_id,
            "tree_nodes": t_soc1["node_count"],
            "screenshot": jpg_soc1,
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

        # 6. Remount clean `edit_world_gen`, open Delete World modal (`删除世界`), capture WGC JPEG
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
        _verify_focus_guard("after_delete_modal", game_pid, report["focus_checks"])
        report["steps"]["edit_world_delete_modal"] = {
            "delete_btn_id": del_btn_id,
            "tree_nodes": t_del["node_count"],
            "screenshot": jpg_del,
        }

        # 7. Inspect logs -> assert 0 `[UI][error]` and 0 `Traceback`
        _verify_focus_guard("before_logs", game_pid, report["focus_checks"])
        logs = _query_latest_logs(session_file, owner)
        report["logs"] = logs
        _verify_focus_guard("after_logs", game_pid, report["focus_checks"])
        if logs["ui_error_count"] > 0 or logs["traceback_count"] > 0:
            raise AssertionError(
                "Game logs reported errors (ui_errors=%d, tracebacks=%d): %r"
                % (logs["ui_error_count"], logs["traceback_count"], logs["ui_errors"] + logs["tracebacks"])
            )

        report["passed"] = True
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
        cleanup = _stop_instance_and_daemon(session_file, owner, daemon_proc)
        report["cleanup"] = cleanup
        report["elapsed_seconds"] = round(time.monotonic() - t0, 2)
        if cleanup.get("remaining_mc_procs", -1) != 0:
            report["passed"] = False
            msg = "Expected remaining_mc_procs == 0 after cleanup, got %r" % (cleanup.get("remaining_mc_procs"),)
            report["cleanup_error"] = msg
            if not report.get("error"):
                report["error"] = msg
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
    parser = argparse.ArgumentParser(description="Automated pure-background NetEase 3.11 parity verifier (G8c)")
    parser.add_argument("--project", default=str(DEFAULT_PROJECT))
    parser.add_argument("--owner", default=DEFAULT_OWNER)
    parser.add_argument("--game-exe", default=DEFAULT_GAME_EXE)
    parser.add_argument("--preset", default="ui", choices=["ui"])
    parser.add_argument("--wait", type=int, default=120)
    parser.add_argument("--out-dir", default=str(DEFAULT_OUT_DIR))
    args = parser.parse_args()

    res = run_netease311_parity(
        project=Path(args.project).resolve(),
        owner=args.owner,
        game_exe=args.game_exe,
        preset=args.preset,
        out_dir=Path(args.out_dir).resolve(),
        wait_s=args.wait,
    )
    print(
        json.dumps(
            {
                "passed": res["passed"],
                "elapsed_seconds": res.get("elapsed_seconds"),
                "focus_checks_passed": len(res.get("focus_checks") or []),
                "steps_completed": sorted((res.get("steps") or {}).keys()),
                "ui_errors": (res.get("logs") or {}).get("ui_error_count"),
                "tracebacks": (res.get("logs") or {}).get("traceback_count"),
                "remaining_mc_procs": (res.get("cleanup") or {}).get("remaining_mc_procs"),
                "report": str(Path(args.out_dir).resolve() / "report.json"),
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
