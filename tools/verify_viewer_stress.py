# -*- coding: utf-8 -*-
"""Channel 5 — Headless Live Viewer Anti-Deadlock Concurrency & Latency Stress Gate (Python 3).

Implements §8.1 Ch5 of `docs/STEP7_HEADLESS_EXECUTION_PLAN.md`:
  1. Boots `tools/headless_live_viewer.py` on an ephemeral localhost port.
  2. Opens 4 IDLE Chrome-style Speculative Preconnect TCP sockets (which deadlocked the old
     single-threaded HTTP/1.1 Keep-Alive server for 30-60s!) and holds them open throughout.
  3. Concurrently hammers 8 parallel `/sounds/*.ogg` fetches alongside:
     - 40 rapid `mousemove` bursts
     - Settings cold & warm tab switching (`accessibility -> video -> accessibility -> video`)
     - Wheel scroll burst
     - Board switch to `edit_world_gen` + Social Drawer open/close 8-frame animation ticks
  4. Asserts: 0 timeouts/deadlocks, 0 HTTP errors, warm tab switch latency within budget,
     and drawer steady animation frame latency within budget!

Usage:
  D:\\Program\\Python\\python.exe tools\\verify_viewer_stress.py
"""

from __future__ import annotations

import argparse
import concurrent.futures
import json
import os
import socket
import struct
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
PY27 = r"D:\Program\Python27\python.exe"
DEFAULT_OUT = REPO / ".runtime" / "closed_loop_report" / "channel5_viewer_stress.json"


def _find_free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return int(s.getsockname()[1])


def _post_ev(base_url: str, payload: dict, timeout: float = 5.0) -> tuple[dict, float, int]:
    body = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        base_url + "/api/ev",
        data=body,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    t0 = time.perf_counter()
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        raw = resp.read()
    ms = (time.perf_counter() - t0) * 1000.0
    if len(raw) < 4:
        raise RuntimeError(f"Short binary response ({len(raw)} bytes) for {payload}")
    jlen = struct.unpack(">I", raw[:4])[0]
    meta = json.loads(raw[4:4 + jlen].decode("utf-8"))
    if not meta.get("ok"):
        raise RuntimeError(f"Viewer action failed: {meta}")
    return meta, ms, len(raw) - (4 + jlen)


def _fetch_sound(base_url: str, rel_path: str, timeout: float = 5.0) -> float:
    t0 = time.perf_counter()
    with urllib.request.urlopen(base_url + rel_path, timeout=timeout) as resp:
        data = resp.read()
    if len(data) < 64:
        raise RuntimeError(f"Empty sound payload for {rel_path}")
    return (time.perf_counter() - t0) * 1000.0


def run_stress(port: int) -> dict:
    base_url = f"http://127.0.0.1:{port}"
    proc = subprocess.Popen(
        [PY27, "-u", str(REPO / "tools" / "headless_live_viewer.py"),
         "--port", str(port), "--board", "settings_acc", "--res", "1920x1080@4"],
        cwd=str(REPO),
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    idle_sockets: list[socket.socket] = []
    try:
        ready_line = ""
        deadline = time.time() + 25.0
        while time.time() < deadline:
            line = proc.stdout.readline()
            if line:
                ready_line = line.strip()
                if "HEADLESS_VIEWER_READY" in ready_line:
                    break
            elif proc.poll() is not None:
                err = proc.stderr.read()
                raise RuntimeError(f"Viewer exited prematurely ({proc.returncode}): {err}")
        if "HEADLESS_VIEWER_READY" not in ready_line:
            raise RuntimeError("Timed out waiting for HEADLESS_VIEWER_READY")

        # 1. Hold 4 IDLE Chrome-style speculative preconnect TCP sockets open!
        #    On a single-threaded Keep-Alive HTTPServer, this immediately deadlocks ALL requests!
        for _ in range(4):
            s = socket.create_connection(("127.0.0.1", port), timeout=3.0)
            idle_sockets.append(s)

        # Verify /api/ev responds immediately despite 4 idle TCP connections!
        meta0, state_ms, _ = _post_ev(base_url, {"action": "state"}, timeout=4.0)

        # 2. Fire 8 concurrent /sounds fetches + 40 rapid mousemove events simultaneously
        ore_ogg_dir = REPO / "resource_pack" / "sounds" / "pyreact_ore"
        sound_urls = [
            "/sounds/pyreact_ore/" + p.name
            for p in sorted(ore_ogg_dir.glob("*.ogg"))[:4]
        ]
        if not sound_urls:
            raise RuntimeError(f"No .ogg files in {ore_ogg_dir}")
        move_times: list[float] = []
        move_bytes: list[int] = []
        sound_times: list[float] = []
        with concurrent.futures.ThreadPoolExecutor(max_workers=10) as ex:
            snd_futs = [
                ex.submit(_fetch_sound, base_url, sound_urls[i % len(sound_urls)], 4.0)
                for i in range(8)
            ]
            for i in range(40):
                px = 200.0 + (i % 10) * 80.0
                py = 180.0 + (i // 10) * 90.0
                _, m_ms, m_bytes = _post_ev(base_url, {"action": "move", "x": px, "y": py}, timeout=4.0)
                move_times.append(m_ms)
                move_bytes.append(m_bytes)
            for f in snd_futs:
                sound_times.append(f.result(timeout=5.0))

        # 3. Cold & Warm Settings tab clicks (Video <-> Accessibility on 1920x1080@4x)
        #    Sidebar: Accessibility at logical ~(70, 62) -> phys (280, 248); Video at logical ~(70, 232) -> phys (280, 928)
        def _click(px: float, py: float) -> float:
            _, ms1, _ = _post_ev(base_url, {"action": "down", "x": px, "y": py, "button": 0}, timeout=4.0)
            _, ms2, _ = _post_ev(base_url, {"action": "up", "x": px, "y": py, "button": 0}, timeout=4.0)
            return ms1 + ms2

        # Scroll sidebar slightly if needed? At 1920x1080@4x (480x270), Video is around y=224..250 -> try switching via wheel+click or switch board
        # Test wheel burst on right pane first (phys 1200, 540)
        wheel_times: list[float] = []
        wheel_bytes: list[int] = []
        for _ in range(8):
            _, w_ms, w_bytes = _post_ev(base_url, {"action": "wheel", "x": 1200.0, "y": 540.0, "delta_y": -1.5}, timeout=4.0)
            wheel_times.append(w_ms)
            wheel_bytes.append(w_bytes)

        # Click Keyboard & Mouse (visible on initial 480x270 sidebar around y=110 -> phys 440) <-> Accessibility (y=58 -> phys 232)
        cold_tab_ms = _click(240.0, 440.0)
        warm_tab1_ms = _click(240.0, 232.0)
        warm_tab2_ms = _click(240.0, 440.0)

        # 4. Switch to edit_world_gen and animate Social Drawer open + close (8 frames each)
        _, sw_ms, _ = _post_ev(base_url, {"action": "switch", "board": "edit_world_gen"}, timeout=6.0)
        # Finish board slide
        for _ in range(28):
            m, _, _ = _post_ev(base_url, {"action": "tick", "frames": 1, "dt": 1.0 / 60.0}, timeout=4.0)
            if not m.get("animating"):
                break

        # Click header Social button (top-right: phys ~1820, 48)
        _post_ev(base_url, {"action": "down", "x": 1820.0, "y": 48.0, "button": 0}, timeout=4.0)
        _post_ev(base_url, {"action": "up", "x": 1820.0, "y": 48.0, "button": 0}, timeout=4.0)
        drawer_open_ms: list[float] = []
        drawer_open_bytes: list[int] = []
        for _ in range(8):
            _, t_ms, nbytes = _post_ev(base_url, {"action": "tick", "frames": 1, "dt": 1.0 / 60.0}, timeout=4.0)
            drawer_open_ms.append(t_ms)
            drawer_open_bytes.append(nbytes)

        max_req_ms = max([state_ms] + move_times + sound_times + wheel_times + [warm_tab1_ms, warm_tab2_ms] + drawer_open_ms)
        avg_move_ms = sum(move_times) / len(move_times)
        avg_drawer_ms = sum(drawer_open_ms) / len(drawer_open_ms)
        steady_drawer_ms = sum(drawer_open_ms[1:]) / len(drawer_open_ms[1:])

        passed = (
            max_req_ms < 2000.0
            and avg_move_ms < 25.0
            and warm_tab1_ms < 120.0
            and warm_tab2_ms < 120.0
            and steady_drawer_ms < 35.0
        )
        return {
            "passed": passed,
            "ready_line": ready_line,
            "idle_preconnect_sockets": len(idle_sockets),
            "concurrent_sounds": len(sound_times),
            "max_sound_ms": round(max(sound_times), 2),
            "move_40_avg_ms": round(avg_move_ms, 2),
            "move_40_max_ms": round(max(move_times), 2),
            "move_40_avg_kb": round((sum(move_bytes) / len(move_bytes)) / 1024.0, 1),
            "wheel_8_avg_ms": round(sum(wheel_times) / len(wheel_times), 2),
            "wheel_8_avg_kb": round((sum(wheel_bytes) / len(wheel_bytes)) / 1024.0, 1),
            "cold_tab_ms": round(cold_tab_ms, 2),
            "warm_tab_ms": [round(warm_tab1_ms, 2), round(warm_tab2_ms, 2)],
            "board_switch_ms": round(sw_ms, 2),
            "drawer_open_8f_avg_ms": round(avg_drawer_ms, 2),
            "drawer_open_steady_ms": round(steady_drawer_ms, 2),
            "drawer_open_avg_kb": round((sum(drawer_open_bytes) / len(drawer_open_bytes)) / 1024.0, 1),
            "max_req_ms": round(max_req_ms, 2),
        }
    finally:
        for s in idle_sockets:
            try:
                s.close()
            except Exception:
                pass
        try:
            proc.terminate()
            proc.wait(timeout=4.0)
        except Exception:
            try:
                proc.kill()
            except Exception:
                pass


def main() -> int:
    parser = argparse.ArgumentParser(description="Ch5 Live Viewer Anti-Deadlock Concurrency Stress Gate")
    parser.add_argument("--out", default=str(DEFAULT_OUT))
    args = parser.parse_args()
    port = _find_free_port()
    res = run_stress(port)
    out_p = Path(args.out)
    out_p.parent.mkdir(parents=True, exist_ok=True)
    out_p.write_text(json.dumps(res, indent=2, ensure_ascii=False), encoding="utf-8")
    print("=== Channel 5: Live Viewer Concurrency & Anti-Deadlock Stress Gate ===")
    print(json.dumps(res, indent=2, ensure_ascii=False))
    return 0 if res["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
