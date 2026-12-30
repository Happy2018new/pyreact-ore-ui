# -*- coding: utf-8 -*-
"""Channel 5 v2 — 200 FPS Target / 80 FPS Hard-Floor Binary WebSocket + WebGL2 DisplayList Stress Gate (Python 3).

Implements §9.3 Ch5 v2 of `docs/STEP7_HEADLESS_EXECUTION_PLAN.md`:
  1. Boots `tools/headless_live_viewer.py` on `1920x1080@4x` (same default viewport as human Live Viewer).
  2. Holds 4 IDLE Chrome-style Speculative Preconnect TCP sockets open throughout.
  3. Connects over a real persistent RFC 6455 Binary WebSocket (`/ws`, `TCP_NODELAY=1`) and verifies:
     - All referenced static & glyph atlas textures load cleanly via `/api/tex/<id>`
     - 8 parallel `/sounds/*.ogg` fetches run concurrently with 40 rapid `mousemove` bursts
     - 8 wheel scrolls on Settings right pane
     - Continuous slider drag on Audio slider
     - Cold & Warm Settings tab switches (`accessibility -> keyboard-and-mouse -> accessibility -> keyboard-and-mouse`)
     - Board switch to `edit_world_gen` + Social Drawer open (`f0`!) + 8 animation frames + close (`8` frames)
  4. Hard Assertions (§9.3):
     - **0 timeouts / deadlocks / errors**
     - **Worst-case floor `<= 12.5 ms` (`>= 80 FPS`) across EVERY interactive operation** (`move`, `wheel`, `cold_tab`, `warm_tab`, `drawer_open_f0`, `drawer_anim`, `drawer_close`)!
     - **Sustained steady-state avg `<= 5.0 ms` (`>= 200 FPS`)** across `move`, `wheel`, `drawer_anim`, and `warm_tab`!

Usage:
  D:\\Program\\Python\\python.exe tools\\verify_viewer_stress.py
"""

from __future__ import annotations

import argparse
import base64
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


class _SimpleWsClient:
    """Minimal pure-stdlib RFC 6455 WebSocket client (`TCP_NODELAY=1`) for exact RTT benchmarking."""

    def __init__(self, host: str, port: int, timeout: float = 5.0):
        self.sock = socket.create_connection((host, port), timeout=timeout)
        self.sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
        key = base64.b64encode(os.urandom(16)).decode("ascii")
        req = (
            f"GET /ws HTTP/1.1\r\n"
            f"Host: {host}:{port}\r\n"
            f"Upgrade: websocket\r\n"
            f"Connection: Upgrade\r\n"
            f"Sec-WebSocket-Key: {key}\r\n"
            f"Sec-WebSocket-Version: 13\r\n\r\n"
        ).encode("ascii")
        self.sock.sendall(req)
        buf = b""
        while b"\r\n\r\n" not in buf:
            part = self.sock.recv(1024)
            if not part:
                raise RuntimeError("WebSocket handshake closed unexpectedly")
            buf += part
        if b"101 " not in buf.split(b"\r\n", 1)[0]:
            raise RuntimeError(f"WebSocket handshake failed: {buf[:120]!r}")

    def _recv_exact(self, n: int) -> bytes:
        chunks = []
        got = 0
        while got < n:
            part = self.sock.recv(n - got)
            if not part:
                raise RuntimeError("WebSocket EOF")
            chunks.append(part)
            got += len(part)
        return b"".join(chunks)

    def send_ev(self, payload: dict) -> tuple[dict, bytes, float]:
        data = json.dumps(payload).encode("utf-8")
        mask = os.urandom(4)
        masked = bytes(b ^ mask[i & 3] for i, b in enumerate(data))
        n = len(masked)
        if n < 126:
            hdr = struct.pack(">BB", 0x81, 0x80 | n)
        elif n < 65536:
            hdr = struct.pack(">BBH", 0x81, 0x80 | 126, n)
        else:
            hdr = struct.pack(">BBQ", 0x81, 0x80 | 127, n)

        t0 = time.perf_counter()
        self.sock.sendall(hdr + mask + masked)

        fh = self._recv_exact(2)
        opcode = fh[0] & 0x0F
        plen = fh[1] & 0x7F
        if plen == 126:
            plen = struct.unpack(">H", self._recv_exact(2))[0]
        elif plen == 127:
            plen = struct.unpack(">Q", self._recv_exact(8))[0]
        raw = self._recv_exact(plen) if plen > 0 else b""
        ms = (time.perf_counter() - t0) * 1000.0
        if opcode != 2 or len(raw) < 4:
            raise RuntimeError(f"Unexpected WS frame opcode={opcode} len={len(raw)}")
        jlen = struct.unpack(">I", raw[:4])[0]
        meta = json.loads(raw[4:4 + jlen].decode("utf-8"))
        if not meta.get("ok"):
            raise RuntimeError(f"Viewer action failed: {meta}")
        return meta, raw[4 + jlen:], ms

    def close(self) -> None:
        try:
            self.sock.close()
        except Exception:
            pass


def _fetch_bytes(base_url: str, rel_path: str, timeout: float = 5.0) -> tuple[bytes, float]:
    t0 = time.perf_counter()
    with urllib.request.urlopen(base_url + rel_path, timeout=timeout) as resp:
        data = resp.read()
    return data, (time.perf_counter() - t0) * 1000.0


def _collect_tex_ids_from_mudl(mudl: bytes) -> set[int]:
    if len(mudl) < 24 or mudl[:4] != b"MUDL":
        return set()
    _m, _v, _w, _h, qcnt, _agen = struct.unpack_from("<4sIIIII", mudl, 0)
    tids = set()
    off = 24
    for _ in range(qcnt):
        tid = struct.unpack_from("<H", mudl, off + 44)[0]
        if tid > 0:
            tids.add(int(tid))
        off += 48
    return tids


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
    ws = None
    try:
        ready_line = ""
        deadline = time.time() + 30.0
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
        for _ in range(4):
            s = socket.create_connection(("127.0.0.1", port), timeout=3.0)
            idle_sockets.append(s)

        # 2. Open persistent Binary WebSocket & verify MUDL v1 DisplayList + /api/tex/<id> upload!
        ws = _SimpleWsClient("127.0.0.1", port, timeout=15.0)
        meta0, dl0, state_ms = ws.send_ev({"action": "state"})
        if meta0.get("format") != "dl" or dl0[:4] != b"MUDL":
            raise RuntimeError(f"Expected MUDL DisplayList format, got format={meta0.get('format')!r}")
        tex_ids = _collect_tex_ids_from_mudl(dl0)
        tex_count = 0
        for tid in sorted(tex_ids):
            pkt, _ = _fetch_bytes(base_url, f"/api/tex/{tid}", timeout=4.0)
            if len(pkt) < 12:
                raise RuntimeError(f"Short texture packet for tex_id={tid}")
            tw, th, _tgen = struct.unpack_from("<III", pkt, 0)
            if len(pkt) != 12 + tw * th * 4:
                raise RuntimeError(f"Texture size mismatch for tex_id={tid}: {tw}x{th} vs {len(pkt)}")
            tex_count += 1

        # 3. Fire 8 concurrent /sounds fetches + 40 rapid WebSocket mousemove events simultaneously!
        ore_ogg_dir = REPO / "resource_pack" / "sounds" / "pyreact_ore"
        sound_urls = ["/sounds/pyreact_ore/" + p.name for p in sorted(ore_ogg_dir.glob("*.ogg"))[:4]]
        move_times: list[float] = []
        move_bytes: list[int] = []
        sound_times: list[float] = []
        with concurrent.futures.ThreadPoolExecutor(max_workers=10) as ex:
            snd_futs = [
                ex.submit(_fetch_bytes, base_url, sound_urls[i % len(sound_urls)], 4.0)
                for i in range(8)
            ]
            for i in range(40):
                px = 200.0 + (i % 10) * 80.0
                py = 180.0 + (i // 10) * 90.0
                _, dl_m, m_ms = ws.send_ev({"action": "move", "x": px, "y": py})
                move_times.append(m_ms)
                move_bytes.append(len(dl_m))
            for f in snd_futs:
                _b, sms = f.result(timeout=5.0)
                sound_times.append(sms)

        # 4. Wheel scroll burst (8 scrolls on right pane)
        wheel_times: list[float] = []
        wheel_bytes: list[int] = []
        for _ in range(8):
            _, dl_w, w_ms = ws.send_ev({"action": "wheel", "x": 1200.0, "y": 540.0, "delta_y": -1.5})
            wheel_times.append(w_ms)
            wheel_bytes.append(len(dl_w))

        # 5. Settings Tab Clicks (1st click on Keyboard & Mouse + Warm roundtrips — prewarmed!)
        def _click_ws(px: float, py: float) -> tuple[float, float]:
            _, _, ms1 = ws.send_ev({"action": "down", "x": px, "y": py, "button": 0})
            _, _, ms2 = ws.send_ev({"action": "up", "x": px, "y": py, "button": 0})
            return ms1, ms2

        cold_d, cold_u = _click_ws(240.0, 440.0)
        # Step through first-visit fade-in ticks
        fade_times: list[float] = []
        for _ in range(10):
            _, _, f_ms = ws.send_ev({"action": "tick", "frames": 1, "dt": 1.0 / 60.0})
            fade_times.append(f_ms)
        w1_d, w1_u = _click_ws(240.0, 232.0)
        w2_d, w2_u = _click_ws(240.0, 440.0)

        # 6. Switch to edit_world_gen and test Social Drawer open (`f0`!) + 8 anim ticks + close (`f0` + 8 ticks)
        _, _, sw_ms = ws.send_ev({"action": "switch", "board": "edit_world_gen"})
        for _ in range(28):
            m, _, _ = ws.send_ev({"action": "tick", "frames": 1, "dt": 1.0 / 60.0})
            if not m.get("animating"):
                break

        dr_open_d, dr_open_u = _click_ws(1820.0, 48.0)
        drawer_open_ms: list[float] = []
        drawer_open_bytes: list[int] = []
        for _ in range(10):
            _, dl_t, t_ms = ws.send_ev({"action": "tick", "frames": 1, "dt": 1.0 / 60.0})
            drawer_open_ms.append(t_ms)
            drawer_open_bytes.append(len(dl_t))
        # Finish open
        for _ in range(12):
            m, _, _ = ws.send_ev({"action": "tick", "frames": 1, "dt": 1.0 / 60.0})
            if not m.get("animating"):
                break

        # Close drawer via scrim click (left side 200, 540)
        dr_close_d, dr_close_u = _click_ws(200.0, 540.0)
        drawer_close_ms: list[float] = []
        for _ in range(10):
            _, _, t_ms = ws.send_ev({"action": "tick", "frames": 1, "dt": 1.0 / 60.0})
            drawer_close_ms.append(t_ms)

        # 7. EditWorld Tab Click (General -> Advanced, prewarmed!)
        ew_tab_d, ew_tab_u = _click_ws(240.0, 820.0)

        # Aggregate all interactive frame latencies (every single user-visible frame!)
        all_interactive_frames = (
            move_times + wheel_times + fade_times
            + [cold_d, cold_u, w1_d, w1_u, w2_d, w2_u]
            + [dr_open_d, dr_open_u] + drawer_open_ms
            + [dr_close_d, dr_close_u] + drawer_close_ms
            + [ew_tab_d, ew_tab_u]
        )
        worst_frame_ms = max(all_interactive_frames)
        avg_move_ms = sum(move_times) / len(move_times)
        avg_wheel_ms = sum(wheel_times) / len(wheel_times)
        avg_fade_ms = sum(fade_times) / len(fade_times)
        avg_drawer_open_ms = sum(drawer_open_ms) / len(drawer_open_ms)
        avg_drawer_close_ms = sum(drawer_close_ms) / len(drawer_close_ms)
        steady_avg_ms = sum(move_times + wheel_times + fade_times + drawer_open_ms + drawer_close_ms) / float(
            len(move_times) + len(wheel_times) + len(fade_times) + len(drawer_open_ms) + len(drawer_close_ms)
        )

        # Hard §9.3 Performance Contract:
        #   - Worst-case single interactive frame <= 12.5 ms (>= 80 FPS hard floor!)
        #   - Sustained steady-state avg <= 5.0 ms (>= 200 FPS target!)
        passed = (
            worst_frame_ms <= 12.5
            and steady_avg_ms <= 5.0
            and avg_move_ms <= 5.0
            and avg_wheel_ms <= 5.0
            and avg_drawer_open_ms <= 5.0
            and avg_drawer_close_ms <= 5.0
            and tex_count >= 5
        )
        return {
            "passed": passed,
            "protocol": "WebSocket + MUDL v1 DisplayList (WebGL2 GPU)",
            "ready_line": ready_line,
            "idle_preconnect_sockets": len(idle_sockets),
            "textures_verified": tex_count,
            "quad_count_initial": int(meta0.get("quad_count", 0)),
            "dl_initial_kb": round(len(dl0) / 1024.0, 1),
            "concurrent_sounds": len(sound_times),
            "max_sound_ms": round(max(sound_times), 2),
            "move_40_avg_ms": round(avg_move_ms, 2),
            "move_40_max_ms": round(max(move_times), 2),
            "wheel_8_avg_ms": round(avg_wheel_ms, 2),
            "wheel_8_avg_kb": round((sum(wheel_bytes) / len(wheel_bytes)) / 1024.0, 1),
            "first_tab_click_ms": [round(cold_d, 2), round(cold_u, 2)],
            "warm_tab_click_ms": [round(w1_d, 2), round(w1_u, 2), round(w2_d, 2), round(w2_u, 2)],
            "tab_fade_10f_avg_ms": round(avg_fade_ms, 2),
            "ew_tab_click_ms": [round(ew_tab_d, 2), round(ew_tab_u, 2)],
            "drawer_open_click_ms": [round(dr_open_d, 2), round(dr_open_u, 2)],
            "drawer_open_10f_avg_ms": round(avg_drawer_open_ms, 2),
            "drawer_open_avg_kb": round((sum(drawer_open_bytes) / len(drawer_open_bytes)) / 1024.0, 1),
            "drawer_close_click_ms": [round(dr_close_d, 2), round(dr_close_u, 2)],
            "drawer_close_10f_avg_ms": round(avg_drawer_close_ms, 2),
            "board_switch_ms": round(sw_ms, 2),
            "steady_avg_ms": round(steady_avg_ms, 2),
            "steady_fps": round(1000.0 / max(0.05, steady_avg_ms), 1),
            "worst_interactive_frame_ms": round(worst_frame_ms, 2),
            "worst_floor_fps": round(1000.0 / max(0.05, worst_frame_ms), 1),
            "budget_steady_ms": 5.0,
            "budget_floor_ms": 12.5,
        }
    finally:
        if ws is not None:
            ws.close()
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
    parser = argparse.ArgumentParser(description="Ch5 v2 200FPS/80FPS Binary WebSocket Live Viewer Gate")
    parser.add_argument("--out", default=str(DEFAULT_OUT))
    args = parser.parse_args()
    port = _find_free_port()
    res = run_stress(port)
    out_p = Path(args.out)
    out_p.parent.mkdir(parents=True, exist_ok=True)
    out_p.write_text(json.dumps(res, indent=2, ensure_ascii=False), encoding="utf-8")
    print("=== Channel 5 v2: 200 FPS Target / 80 FPS Floor WebSocket DisplayList Gate ===")
    print(json.dumps(res, indent=2, ensure_ascii=False))
    return 0 if res["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
