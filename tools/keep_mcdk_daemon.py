# -*- coding: utf-8 -*-
"""Keep a single managed MCDK + NetEase 3.11 background no-activate instance alive inside an IsDaemon task.

ALWAYS enforces `native_focus_guard.dll` (`WS_EX_NOACTIVATE` + foreground/focus hooks)
via isolated patched `mcdk.exe`, guaranteeing NetEase 3.11 NEVER steals foreground focus
or interferes with the user's mouse/keyboard!
"""
from __future__ import annotations

import argparse
import ctypes
import json
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = REPO_ROOT / ".agents" / "skills" / "pyreact-debugging" / "scripts"
BG_DIR = REPO_ROOT / ".runtime" / "bg_debug"
SESSION_OUT = REPO_ROOT / ".runtime" / "active_netease311_session.json"

PINNED_GUARD_DLL = BG_DIR / "native_focus_guard.dll"
PINNED_GUARD_SHA256 = "04b073e1aea6fe16a70573e64c6aac31940431409ac90c79f250e02f35a3ec93"
PINNED_MCDK_EXE = BG_DIR / "mcdk.exe"
PINNED_MCDK_SHA256 = "b8eb8959f97a4348006837bb7897d1e5cb957855d1746145974d8f37c00be9f9"


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--project", required=True)
    parser.add_argument("--owner", default="oreui-v2")
    parser.add_argument("--game-exe", required=True)
    parser.add_argument("--preset", default="ui")
    parser.add_argument("--wait", default="120")
    args = parser.parse_args()

    if not PINNED_GUARD_DLL.is_file() or not PINNED_MCDK_EXE.is_file():
        sys.stderr.write(
            f"Missing pinned background focus guard binaries in {BG_DIR}; refusing unguarded launch!\n"
        )
        return 2

    cmd = [
        sys.executable,
        "-X",
        "utf8",
        str(SCRIPTS_DIR / "instances.py"),
        "start",
        "--project",
        args.project,
        "--owner",
        args.owner,
        "--preset",
        args.preset,
        "--mcdk",
        str(PINNED_MCDK_EXE),
        "--noactivate-dll",
        str(PINNED_GUARD_DLL),
        "--noactivate-sha256",
        PINNED_GUARD_SHA256,
        "--noactivate-mcdk-sha256",
        PINNED_MCDK_SHA256,
        "--game-exe",
        args.game_exe,
        "--wait",
        args.wait,
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if proc.returncode != 0:
        sys.stderr.write(proc.stderr or proc.stdout)
        return proc.returncode

    info = json.loads(proc.stdout)
    SESSION_OUT.parent.mkdir(parents=True, exist_ok=True)
    SESSION_OUT.write_text(json.dumps(info, indent=2, ensure_ascii=False), encoding="utf-8")
    noact = info.get("noactivation") or {}
    print(
        json.dumps(
            {
                "state": info.get("state"),
                "session_file": info.get("session_file"),
                "game_pid": info.get("game_pid"),
                "mcdk_pid": info.get("mcdk_pid"),
                "port": info.get("port"),
                "background_safe": noact.get("background_safe"),
                "window_noactivate": noact.get("window_noactivate"),
                "foreground_unchanged": info.get("foreground_unchanged"),
            },
            ensure_ascii=False,
        ),
        flush=True,
    )

    # Hold the Job Object alive cleanly with zero CPU by waiting on the mcdk.exe process handle
    mcdk_pid = int(info.get("mcdk_pid") or 0)
    if mcdk_pid > 0:
        SYNCHRONIZE = 0x00100000
        INFINITE = 0xFFFFFFFF
        k32 = ctypes.windll.kernel32
        h = k32.OpenProcess(SYNCHRONIZE, False, mcdk_pid)
        if h:
            try:
                k32.WaitForSingleObject(h, INFINITE)
            finally:
                k32.CloseHandle(h)
    return 0


if __name__ == "__main__":
    sys.exit(main())
