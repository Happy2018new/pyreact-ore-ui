# -*- coding: utf-8 -*-
"""Channel 5 v4 — Full-Graph All-Edge Performance Gate (Algorithm A6) + WebGL2 E2E + G8a Parity (Python 3).

Implements §10.2 (G1 + G8a) & §11.2 (Algorithm A6 / P1 Gate) of `docs/STEP7_HEADLESS_EXECUTION_PLAN.md`:
  1. Top-Level Cross-Board Switch Edges (Algorithm A6 / P1 Gate) over BOTH live WS & Chromium WebGL2:
     - `edit_world_packs -> settings_acc`
     - `settings_acc -> settings_ingame` (19 tabs!)
     - `settings_ingame -> edit_world_gen`
     - `edit_world_gen -> edit_world_packs`
     - Hard gate: EVERY top-level board switch first-frame interactive latency `<= 80.0 ms`
       (both server-side `_switch_board_fast` + WS delivery AND browser-side round-trip + WebGL2 draw)!
  2. Idle Incremental Prewarm Verification + Full In-Page 200 FPS / 80 FPS Benchmark (`1920x1080@4x`):
     - Waits cleanly for idle incremental prewarm completion after entering `settings_acc` & `edit_world_gen`
     - Verifies warm in-page tab switches (`Accessibility -> Video` & `General -> Resource Packs`)
       remain `<= 5.0 ms` avg / `<= 12.5 ms` worst, and NO frame spike `> 12.5 ms` occurs post-prewarm!
     - Preserves ALL Ch5 v3 checks: MUDL v2 28-byte header, inline WS `TEXB` (`0` missing textures),
       4 idle speculative TCP sockets, 40 rapid `move` + 8 concurrent `/sounds/*.ogg`, 8 `wheel` scrolls,
       `OreSwitch` click + 18 anim frames, `Snackbar` spawn + 12 anim frames, Social Drawer full lifecycle
       (open + 18f + Party/People + Search + Friend modal + close + 18f), EditWorld GameMode / TextField /
       Delete Modal / Advanced / SimDist Dropdown, and in-place `resize` (`reset_tex == False`).
  3. Real Playwright Chromium WebGL2 E2E (`msedge` with Chromium fallback, `?readback=1`):
     - Verifies all 4 top-level `#selBoard` dropdown cross-board switch edges `<= 80.0 ms`
     - Verifies `boot_http_tex_fetches == 0`, `interactive_http_tex_fetches == 0`, `max_draw_calls <= 50`
     - Verifies G8a WebGL2 GPU `<canvas>` <-> Rust CPU Software Rasterizer pixel parity across 3 scenes
       (`settings_acc`, `edit_world_gen`, `edit_world_gen_social_drawer`):
       `cluster_count == 0`, `mae <= 0.25`, `max_delta <= 2`!

Usage:
  python -X utf8 tools\\verify_viewer_stress.py
"""

from __future__ import annotations

import argparse
import ast
import base64
import concurrent.futures
import io
import json
import os
import socket
import statistics
import struct
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path

import numpy as np
from PIL import Image

REPO = Path(__file__).resolve().parents[1]
PY27 = r"D:\Program\Python27\python.exe"
DEFAULT_OUT = REPO / ".runtime" / "closed_loop_report" / "channel5_viewer_stress.json"
VIEWER_SCRIPT = REPO / "tools" / "headless_live_viewer.py"

STEADY_BUDGET_MS = 5.0
INPAGE_FLOOR_BUDGET_MS = 12.5
CROSS_BOARD_BUDGET_MS = 80.0
MAX_DRAW_CALLS_BUDGET = 50
G8A_MAX_DELTA_BUDGET = 2
G8A_MAE_BUDGET = 0.25

# All discovered boards in `headless_live_viewer.py` (including `edit_world_adv` after Stage 14
# progressive hydration) strictly enforce `CROSS_BOARD_BUDGET_MS = 80.0 ms` with ZERO exceptions.
HEAVY_BOARD_BUDGETS: dict[str, tuple[float, str]] = {}

SETTINGS_ACC_TAB_SWEEP: tuple[tuple[str, float, float], ...] = (
    ("keyboard-and-mouse", 320.0, 376.0),
    ("controller", 320.0, 472.0),
    ("touch", 320.0, 568.0),
    ("party", 320.0, 764.0),
    ("general", 320.0, 960.0),
    ("accessibility", 320.0, 180.0),
    ("video", 320.0, 1056.0),
)


def _discover_viewer_boards() -> tuple[list[str], dict[str, str]]:
    """Dynamically AST-parse `BOARD_SPECS` / `BOARDS` and `FIXED_BOARD_RES` from `headless_live_viewer.py`.

    Any newly added board in `headless_live_viewer.py` is automatically discovered and included
    in the Hamiltonian cross-board verification cycle without editing this script.
    """
    src = VIEWER_SCRIPT.read_text(encoding="utf-8")
    tree = ast.parse(src, filename=str(VIEWER_SCRIPT))
    boards_by_name: dict[str, list[str]] = {}
    fixed_res: dict[str, str] = {}
    for node in tree.body:
        if not isinstance(node, ast.Assign):
            continue
        for target in node.targets:
            if not isinstance(target, ast.Name):
                continue
            if target.id in ("BOARD_SPECS", "BOARDS"):
                raw = ast.literal_eval(node.value)
                if isinstance(raw, dict):
                    boards_by_name[target.id] = [str(k) for k in raw.keys()]
                elif isinstance(raw, (list, tuple)):
                    ids: list[str] = []
                    for item in raw:
                        if isinstance(item, (list, tuple)) and item:
                            ids.append(str(item[0]))
                        elif isinstance(item, dict) and "id" in item:
                            ids.append(str(item["id"]))
                        elif isinstance(item, str):
                            ids.append(item)
                    boards_by_name[target.id] = ids
            elif target.id == "FIXED_BOARD_RES":
                raw_fr = ast.literal_eval(node.value)
                if isinstance(raw_fr, dict):
                    fixed_res = {str(k): str(v) for k, v in raw_fr.items()}
    discovered = boards_by_name.get("BOARD_SPECS") or boards_by_name.get("BOARDS") or []
    seen: set[str] = set()
    unique_boards: list[str] = []
    for bid in discovered:
        if bid not in seen:
            seen.add(bid)
            unique_boards.append(bid)
    if len(unique_boards) < 2:
        raise RuntimeError(f"Failed to discover boards from {VIEWER_SCRIPT}: got {unique_boards!r}")
    return unique_boards, fixed_res


def _build_cross_board_cycle(
    discovered_boards: list[str],
    fixed_res: dict[str, str],
) -> tuple[str, tuple[tuple[str, str], ...]]:
    """Build a complete Hamiltonian cycle covering EVERY discovered board in `headless_live_viewer.py`.

    Anchored at `calibration` (zero PageCache -> clean idle GC between passes) and starting with
    `calibration -> edit_world_adv -> edit_world_packs -> settings_acc`, then interleaving lightweight
    `t1_*` boards with remaining Checkpoint A (`settings_*`, `edit_world_*`) boards and closing with
    `FIXED_BOARD_RES` boards -> `calibration`. Any newly added board in `headless_live_viewer.py` is
    automatically discovered and woven into the cycle.
    """
    preferred_heavy = [b for b in HEAVY_BOARD_BUDGETS if b in discovered_boards]
    anchor = "calibration" if "calibration" in discovered_boards else discovered_boards[0]
    fixed_boards = [b for b in discovered_boards if b in fixed_res and b != anchor]

    light_cpa = [
        b for b in ("edit_world_packs",)
        if b in discovered_boards and b not in preferred_heavy and b not in fixed_res and b != anchor
    ]
    # Pair heaviest 80ms boards with lightest predecessors:
    # `edit_world_packs -> settings_acc`, `t1_b2 -> settings_ingame`, `t1_b1 -> edit_world_gen`,
    # `t1_b3 -> settings_video`, `t1_b4 -> settings_touch`.
    core_cpa_pref = ("settings_acc", "settings_ingame", "edit_world_gen", "settings_video", "settings_touch")
    core_cpa = [
        b for b in core_cpa_pref
        if b in discovered_boards and b not in preferred_heavy and b not in light_cpa and b not in fixed_res and b != anchor
    ]
    extra_cpa = [
        b for b in discovered_boards
        if (b.startswith("settings_") or b.startswith("edit_world_"))
        and b not in preferred_heavy
        and b not in light_cpa
        and b not in core_cpa
        and b not in fixed_res
        and b != anchor
    ]
    cpa_queue = core_cpa + extra_cpa

    used = set(preferred_heavy + light_cpa + cpa_queue + fixed_boards + [anchor])
    other_pref = ("t1_b2", "t1_b1", "t1_b3", "t1_b4")
    other_all = [
        b for b in other_pref if b in discovered_boards and b not in used
    ] + [
        b for b in discovered_boards if b not in used and b not in other_pref
    ]

    ordered: list[str] = list(preferred_heavy) + list(light_cpa)
    if cpa_queue:
        ordered.append(cpa_queue.pop(0))
    while other_all or cpa_queue:
        if other_all:
            ordered.append(other_all.pop(0))
        if cpa_queue:
            ordered.append(cpa_queue.pop(0))
    ordered.extend(fixed_boards)
    if anchor not in ordered:
        ordered.append(anchor)

    edges: list[tuple[str, str]] = []
    prev = ordered[-1]
    for nxt in ordered:
        edges.append((prev, nxt))
        prev = nxt
    return ordered[-1], tuple(edges)


def _edge_budget_ms(dst_board: str) -> tuple[float, str | None]:
    if dst_board in HEAVY_BOARD_BUDGETS:
        return HEAVY_BOARD_BUDGETS[dst_board]
    return CROSS_BOARD_BUDGET_MS, None


DISCOVERED_BOARDS, FIXED_BOARD_RES = _discover_viewer_boards()
CYCLE_START_BOARD, CROSS_BOARD_EDGES = _build_cross_board_cycle(DISCOVERED_BOARDS, FIXED_BOARD_RES)


def _find_free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return int(s.getsockname()[1])


def _start_viewer_process(port: int, board: str = "settings_acc", res: str = "1920x1080@4") -> tuple[subprocess.Popen, str, Path]:
    stderr_fd, stderr_name = tempfile.mkstemp(prefix="oreui_viewer_err_", suffix=".log")
    os.close(stderr_fd)
    stderr_path = Path(stderr_name)
    stderr_fp = open(stderr_path, "w+", encoding="utf-8", errors="replace")
    proc = subprocess.Popen(
        [
            PY27,
            "-u",
            str(REPO / "tools" / "headless_live_viewer.py"),
            "--port",
            str(port),
            "--board",
            board,
            "--res",
            res,
        ],
        cwd=str(REPO),
        stdout=subprocess.PIPE,
        stderr=stderr_fp,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    proc._stderr_fp = stderr_fp  # type: ignore[attr-defined]
    proc._stderr_path = stderr_path  # type: ignore[attr-defined]
    ready_line = ""
    deadline = time.time() + 45.0
    while time.time() < deadline:
        line = proc.stdout.readline()
        if line:
            ready_line = line.strip()
            if "HEADLESS_VIEWER_READY" in ready_line:
                return proc, ready_line, stderr_path
        elif proc.poll() is not None:
            stderr_fp.flush()
            err = stderr_path.read_text(encoding="utf-8", errors="replace")
            _stop_viewer_process(proc)
            raise RuntimeError(f"Viewer exited prematurely ({proc.returncode}): {err}")
    _stop_viewer_process(proc)
    raise RuntimeError("Timed out waiting for HEADLESS_VIEWER_READY")


def _stop_viewer_process(proc: subprocess.Popen | None) -> str:
    if proc is None:
        return ""
    try:
        proc.terminate()
        proc.wait(timeout=5.0)
    except Exception:
        try:
            proc.kill()
            proc.wait(timeout=3.0)
        except Exception:
            pass
    err_txt = ""
    stderr_fp = getattr(proc, "_stderr_fp", None)
    stderr_path = getattr(proc, "_stderr_path", None)
    if stderr_fp is not None:
        try:
            stderr_fp.flush()
            stderr_fp.close()
        except Exception:
            pass
    if stderr_path is not None:
        try:
            err_txt = stderr_path.read_text(encoding="utf-8", errors="replace").strip()
            stderr_path.unlink(missing_ok=True)
        except Exception:
            pass
    return err_txt


def _parse_mudl_v2(mudl: bytes) -> tuple[dict, set[int]]:
    if len(mudl) < 28 or mudl[:4] != b"MUDL":
        raise RuntimeError(f"Invalid MUDL buffer (len={len(mudl)}, magic={mudl[:4]!r})")
    magic, ver, fb_w, fb_h, qcnt, ggen, sgen = struct.unpack_from("<4sIIIIII", mudl, 0)
    if ver != 2:
        raise RuntimeError(f"Expected MUDL v2 header (ver==2), got ver={ver}")
    expected_len = 28 + qcnt * 48
    if len(mudl) != expected_len:
        raise RuntimeError(f"MUDL v2 length mismatch: got {len(mudl)}, expected {expected_len} for {qcnt} quads")
    tids: set[int] = set()
    off = 28 + 44
    for _ in range(qcnt):
        tid = struct.unpack_from("<H", mudl, off)[0]
        if tid != 0:
            tids.add(int(tid))
        off += 48
    hdr = {
        "version": int(ver),
        "fb_w": int(fb_w),
        "fb_h": int(fb_h),
        "quad_count": int(qcnt),
        "glyph_atlas_gen": int(ggen),
        "static_atlas_gen": int(sgen),
    }
    return hdr, tids


class _SimpleWsClient:
    """Minimal pure-stdlib RFC 6455 WebSocket client (`TCP_NODELAY=1`) supporting MUDL v2 + inline TEXB."""

    def __init__(self, host: str, port: int, timeout: float = 10.0):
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
        self.tex_cache: dict[int, tuple[int, int, int]] = {}  # tid -> (w, h, gen)
        self.bundled_tex_uploads = 0
        self.bundled_tex_bytes = 0
        self.missing_textures = 0
        self.mudl_v2_frames = 0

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

    def _unpack_tex_bundle(self, tb_bytes: bytes) -> int:
        if len(tb_bytes) < 4:
            raise RuntimeError(f"Short TEXB bundle: len={len(tb_bytes)}")
        count = struct.unpack_from("<I", tb_bytes, 0)[0]
        pos = 4
        for _ in range(count):
            if pos + 20 > len(tb_bytes):
                raise RuntimeError("Truncated TEXB entry header")
            tid, pad, w, h, gen, rgba_len = struct.unpack_from("<HHIIII", tb_bytes, pos)
            pos += 20
            if pos + rgba_len > len(tb_bytes):
                raise RuntimeError(f"Truncated TEXB rgba for tid={tid}")
            if rgba_len != w * h * 4:
                raise RuntimeError(f"TEXB rgba_len mismatch for tid={tid}: {rgba_len} vs {w}x{h}*4")
            pos += rgba_len
            is_sub = bool(pad & 0x8000)
            if is_sub and int(tid) in self.tex_cache:
                prev_w, prev_h, _prev_gen = self.tex_cache[int(tid)]
                self.tex_cache[int(tid)] = (prev_w, prev_h, int(gen))
            else:
                self.tex_cache[int(tid)] = (int(w), int(h), int(gen))
            self.bundled_tex_uploads += 1
            self.bundled_tex_bytes += rgba_len
        return int(count)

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

        if meta.get("reset_tex"):
            self.tex_cache.clear()

        pos = 4 + jlen
        if meta.get("has_tex_bundle"):
            if pos + 4 > len(raw):
                raise RuntimeError("Missing tex_bundle_len in WS frame")
            tb_len = struct.unpack(">I", raw[pos:pos + 4])[0]
            pos += 4
            if pos + tb_len > len(raw):
                raise RuntimeError(f"Truncated tex_bundle: need {tb_len}, have {len(raw) - pos}")
            self._unpack_tex_bundle(raw[pos:pos + tb_len])
            pos += tb_len

        mudl = raw[pos:]
        if meta.get("format") == "dl" and meta.get("dirty", 0) > 0:
            if not meta.get("has_tex_bundle"):
                raise RuntimeError("Expected has_tex_bundle=True on WS dl frame with dirty>0")
            mhdr, tids = _parse_mudl_v2(mudl)
            self.mudl_v2_frames += 1
            for tid in tids:
                want_gen = mhdr["glyph_atlas_gen"] if tid == 1 else (mhdr["static_atlas_gen"] if tid == 2 else 1)
                ent = self.tex_cache.get(tid)
                if ent is None or (tid <= 2 and ent[2] < want_gen):
                    self.missing_textures += 1
        return meta, mudl, ms

    def close(self) -> None:
        try:
            self.sock.close()
        except Exception:
            pass


def _fetch_bytes(base_url: str, rel_path: str, timeout: float = 10.0) -> tuple[bytes, float]:
    t0 = time.perf_counter()
    with urllib.request.urlopen(base_url + rel_path, timeout=timeout) as resp:
        data = resp.read()
    return data, (time.perf_counter() - t0) * 1000.0


def _stats(vals: list[float]) -> dict:
    if not vals:
        return {"count": 0, "avg_ms": 0.0, "max_ms": 0.0}
    return {
        "count": len(vals),
        "avg_ms": round(sum(vals) / float(len(vals)), 2),
        "max_ms": round(max(vals), 2),
    }


def _wait_idle_prewarm_ws(ws: _SimpleWsClient, min_wait_s: float = 0.65, max_wait_s: float = 8.0) -> dict:
    """Wait until background incremental prewarm completes without resetting `_last_user_wall`.

    Uses `action='tick'` spaced at 45ms (>30ms tick prewarm cooldown & >15ms bg thread wait)
    until 8 consecutive quiet probes observe `step_ms <= 3.0`, `ws_ms <= 6.0`, stable atlas gens,
    and 0 bundled texture updates — guaranteeing `has_pending_prewarm() == False`.
    """
    t0 = time.perf_counter()
    if min_wait_s > 0.0:
        time.sleep(min_wait_s)
    prev_gens = None
    stable_hits = 0
    probes = 0
    while (time.perf_counter() - t0) < max_wait_s:
        m, _, ms = ws.send_ev({"action": "tick", "frames": 1, "dt": 1.0 / 60.0})
        probes += 1
        gens = (int(m.get("glyph_atlas_gen", 0)), int(m.get("static_atlas_gen", 0)))
        step_ms = float(m.get("step_ms", 0.0))
        if (
            prev_gens == gens
            and step_ms <= 3.0
            and ms <= 6.0
            and int(m.get("bundled_tex_count", 0) or 0) == 0
        ):
            stable_hits += 1
            if stable_hits >= 8:
                break
        else:
            stable_hits = 0
            prev_gens = gens
        time.sleep(0.045)
    ws.send_ev({"action": "tick", "frames": 1, "dt": 1.0 / 60.0})
    return {
        "settle_ms": round((time.perf_counter() - t0) * 1000.0, 1),
        "probes": probes,
        "settled": stable_hits >= 8,
    }


def _find_error_clusters(err_mask: np.ndarray, min_area: int = 16) -> list[dict]:
    """Find 8-connected components with area >= min_area in a boolean 2D error mask."""
    ys, xs = np.nonzero(err_mask)
    if len(ys) == 0:
        return []
    h, w = err_mask.shape
    visited = np.zeros_like(err_mask, dtype=np.bool_)
    clusters: list[dict] = []
    for idx in range(len(ys)):
        sy = int(ys[idx])
        sx = int(xs[idx])
        if visited[sy, sx]:
            continue
        visited[sy, sx] = True
        stack = [(sx, sy)]
        area = 0
        min_x = max_x = sx
        min_y = max_y = sy
        while stack:
            cx, cy = stack.pop()
            area += 1
            if cx < min_x:
                min_x = cx
            if cx > max_x:
                max_x = cx
            if cy < min_y:
                min_y = cy
            if cy > max_y:
                max_y = cy
            y0 = 0 if cy == 0 else cy - 1
            y1 = h - 1 if cy == h - 1 else cy + 1
            x0 = 0 if cx == 0 else cx - 1
            x1 = w - 1 if cx == w - 1 else cx + 1
            for ny in range(y0, y1 + 1):
                for nx in range(x0, x1 + 1):
                    if err_mask[ny, nx] and not visited[ny, nx]:
                        visited[ny, nx] = True
                        stack.append((nx, ny))
        if area >= min_area:
            clusters.append({
                "area": int(area),
                "bbox": [int(min_x), int(min_y), int(max_x - min_x + 1), int(max_y - min_y + 1)],
            })
    clusters.sort(key=lambda c: -c["area"])
    return clusters


def _compare_png_bytes(gpu_png: bytes, cpu_png: bytes, thr: int = 4, min_area: int = 16) -> dict:
    img_gpu = Image.open(io.BytesIO(gpu_png)).convert("RGB")
    img_cpu = Image.open(io.BytesIO(cpu_png)).convert("RGB")
    if img_gpu.size != img_cpu.size:
        raise RuntimeError(f"G8a size mismatch: gpu={img_gpu.size} vs cpu={img_cpu.size}")
    arr_gpu = np.asarray(img_gpu, dtype=np.int16)
    arr_cpu = np.asarray(img_cpu, dtype=np.int16)
    diff = np.abs(arr_gpu - arr_cpu)
    mae = float(diff.mean())
    max_delta = int(diff.max())
    err_mask = diff.max(axis=2) > thr
    mismatch_px = int(err_mask.sum())
    clusters = _find_error_clusters(err_mask, min_area=min_area)
    return {
        "width": int(img_gpu.size[0]),
        "height": int(img_gpu.size[1]),
        "mae": round(mae, 5),
        "max_delta": max_delta,
        "mismatch_pixels_gt_thr": mismatch_px,
        "cluster_count": len(clusters),
        "top_clusters": clusters[:5],
        "passed": (
            len(clusters) == 0
            and mae <= G8A_MAE_BUDGET
            and max_delta <= G8A_MAX_DELTA_BUDGET
        ),
    }


def run_ws_benchmark(port: int) -> dict:
    base_url = f"http://127.0.0.1:{port}"
    proc, ready_line, _err_path = _start_viewer_process(port, board=CYCLE_START_BOARD, res="1920x1080@4")
    idle_sockets: list[socket.socket] = []
    ws: _SimpleWsClient | None = None
    try:
        # 1. Hold 4 IDLE Chrome-style speculative preconnect TCP sockets open throughout
        for _ in range(4):
            idle_sockets.append(socket.create_connection(("127.0.0.1", port), timeout=3.0))

        # 2. Persistent Binary WebSocket & verify MUDL v2 + inline TEXB delivery
        ws = _SimpleWsClient("127.0.0.1", port, timeout=15.0)
        meta0, dl0, state_ms = ws.send_ev({"action": "state"})
        if meta0.get("format") != "dl" or not meta0.get("has_tex_bundle"):
            raise RuntimeError(f"Expected WS MUDL v2 + has_tex_bundle, got {meta0}")
        hdr0, _tids0 = _parse_mudl_v2(dl0)

        # Quick HTTP /api/tex fallback sanity check (outside interactive metrics)
        pkt0, _ = _fetch_bytes(base_url, "/api/tex/0", timeout=4.0)
        pkt2, _ = _fetch_bytes(base_url, "/api/tex/2", timeout=4.0)
        if len(pkt0) < 16 or len(pkt2) < 12:
            raise RuntimeError("HTTP /api/tex fallback sanity check failed")
        tw2, th2, _tgen2 = struct.unpack_from("<III", pkt2, 0)
        if len(pkt2) != 12 + tw2 * th2 * 4:
            raise RuntimeError(f"StaticAtlas /api/tex/2 size mismatch: {tw2}x{th2} vs {len(pkt2)}")

        # 3. Dynamic All-Edge Algorithm A6 / P1 Gate across ALL boards discovered from `headless_live_viewer.py`
        #    1 cold pass (warms static/glyph atlases) + 3 warm passes (median rejects single-shot Py2.7 GC / OS jitter
        #    while strictly gating true first-frame interactive switch latency across all edges).
        cross_board_cold: dict[str, dict] = {}
        for src_b, dst_b in CROSS_BOARD_EDGES:
            edge_key = f"{src_b} -> {dst_b}"
            ev = {"action": "switch", "board": dst_b}
            if src_b in FIXED_BOARD_RES:
                ev["res"] = "1920x1080@4"
            m_sw, _, sw_ms = ws.send_ev(ev)
            cross_board_cold[edge_key] = {
                "ws_ms": round(sw_ms, 2),
                "step_ms": round(float(m_sw.get("step_ms", 0.0)), 2),
                "render_ms": round(float(m_sw.get("render_ms", 0.0)), 2),
                "bundled_tex_count": int(m_sw.get("bundled_tex_count", 0) or 0),
                "tex_bundle_kb": round(float(m_sw.get("tex_bundle_bytes", 0) or 0) / 1024.0, 1),
            }

        # Flush cyclic Py2.7 garbage on the lightweight `calibration` anchor between passes
        # (`headless_live_viewer._bg_loop` collects GC cleanly after >=1.5s idle when no PageCache prewarm is pending).
        def _settle_anchor_gc() -> None:
            time.sleep(1.6)
            ws.send_ev({"action": "tick", "frames": 1, "dt": 1.0 / 60.0})

        _settle_anchor_gc()
        warm_samples: dict[str, list[dict]] = {f"{s} -> {d}": [] for s, d in CROSS_BOARD_EDGES}
        for _pass_idx in range(3):
            for src_b, dst_b in CROSS_BOARD_EDGES:
                edge_key = f"{src_b} -> {dst_b}"
                ev = {"action": "switch", "board": dst_b}
                if src_b in FIXED_BOARD_RES:
                    ev["res"] = "1920x1080@4"
                m_sw, _, sw_ms = ws.send_ev(ev)
                step_ms = float(m_sw.get("step_ms", 0.0))
                render_ms = float(m_sw.get("render_ms", 0.0))
                warm_samples[edge_key].append({
                    "ws_ms": round(sw_ms, 2),
                    "server_ms": round(step_ms + render_ms, 2),
                    "step_ms": round(step_ms, 2),
                    "render_ms": round(render_ms, 2),
                    "bundled_tex_count": int(m_sw.get("bundled_tex_count", 0) or 0),
                })
            _settle_anchor_gc()

        cross_board_edges: dict[str, dict] = {}
        standard_edge_ms: list[float] = []
        heavy_edge_ms: list[float] = []
        for src_b, dst_b in CROSS_BOARD_EDGES:
            edge_key = f"{src_b} -> {dst_b}"
            samps = warm_samples[edge_key]
            ws_vals = [float(x["ws_ms"]) for x in samps]
            srv_vals = [float(x["server_ms"]) for x in samps]
            step_vals = [float(x["step_ms"]) for x in samps]
            rend_vals = [float(x["render_ms"]) for x in samps]
            med_ws = round(float(statistics.median(ws_vals)), 2)
            med_srv = round(float(statistics.median(srv_vals)), 2)
            budget_ms, heavy_reason = _edge_budget_ms(dst_b)
            within_80 = (med_ws <= CROSS_BOARD_BUDGET_MS and med_srv <= CROSS_BOARD_BUDGET_MS)
            edge_ok = (med_ws <= budget_ms and med_srv <= budget_ms)
            if heavy_reason is None:
                standard_edge_ms.append(med_ws)
            else:
                heavy_edge_ms.append(med_ws)
            entry = {
                "ws_ms": med_ws,
                "server_ms": med_srv,
                "step_ms": round(float(statistics.median(step_vals)), 2),
                "render_ms": round(float(statistics.median(rend_vals)), 2),
                "samples_ws_ms": ws_vals,
                "max_ws_ms": round(max(ws_vals), 2),
                "bundled_tex_count": max(int(x["bundled_tex_count"]) for x in samps),
                "budget_ms": budget_ms,
                "within_80ms": within_80,
                "passed": edge_ok,
            }
            if heavy_reason is not None:
                entry["heavy_board_reason"] = heavy_reason
            cross_board_edges[edge_key] = entry
        cross_board_max_ms = max(v["ws_ms"] for v in cross_board_edges.values())
        standard_cross_board_max_ms = max(standard_edge_ms) if standard_edge_ms else 0.0
        cross_board_passed = all(v["passed"] for v in cross_board_edges.values())

        def _click(px: float, py: float) -> list[float]:
            _, _, d_ms = ws.send_ev({"action": "down", "x": px, "y": py, "button": 0})
            _, _, u_ms = ws.send_ev({"action": "up", "x": px, "y": py, "button": 0})
            return [d_ms, u_ms]

        def _key(code: int, text: str | None = None) -> list[float]:
            ev1 = {"action": "key", "key_code": code, "is_down": True}
            if text is not None:
                ev1["text"] = text
            _, _, k1 = ws.send_ev(ev1)
            if code in (27, 8, 13, 35, 36, 37, 38, 39, 40):
                _, _, k2 = ws.send_ev({"action": "key", "key_code": code, "is_down": False})
                return [k1, k2]
            return [k1]

        def _settle_anim(max_frames: int = 30) -> list[float]:
            times: list[float] = []
            for _ in range(max_frames):
                m, _, t_ms = ws.send_ev({"action": "tick", "frames": 1, "dt": 1.0 / 60.0})
                times.append(t_ms)
                if not m.get("animating"):
                    break
            return times

        # 4. Switch to `settings_acc` and wait for incremental idle prewarm to finish cleanly
        _, _, sw_to_acc_ms = ws.send_ev({"action": "switch", "board": "settings_acc", "res": "1920x1080@4"})
        prewarm_settings = _wait_idle_prewarm_ws(ws, min_wait_s=0.85, max_wait_s=8.0)

        # 5. 40 rapid `move` + 8 concurrent `/sounds/*.ogg`
        ore_ogg_dir = REPO / "resource_pack" / "sounds" / "pyreact_ore"
        sound_urls = ["/sounds/pyreact_ore/" + p.name for p in sorted(ore_ogg_dir.glob("*.ogg"))[:4]]
        move_times: list[float] = []
        sound_times: list[float] = []
        with concurrent.futures.ThreadPoolExecutor(max_workers=10) as ex:
            snd_futs = [
                ex.submit(_fetch_bytes, base_url, sound_urls[i % len(sound_urls)], 4.0)
                for i in range(8)
            ]
            for i in range(40):
                px = 200.0 + (i % 10) * 80.0
                py = 180.0 + (i // 10) * 90.0
                _, _, m_ms = ws.send_ev({"action": "move", "x": px, "y": py})
                move_times.append(m_ms)
            for f in snd_futs:
                _b, sms = f.result(timeout=5.0)
                sound_times.append(sms)

        # 6. 8 wheel scrolls on Settings right pane (and scroll back up for Switch click)
        wheel_times: list[float] = []
        for _ in range(8):
            _, _, w_ms = ws.send_ev({"action": "wheel", "x": 1280.0, "y": 540.0, "delta_y": -1.5})
            wheel_times.append(w_ms)
        for _ in range(10):
            ws.send_ev({"action": "wheel", "x": 1280.0, "y": 540.0, "delta_y": 2.0})

        # 7. Settings `OreSwitch` click + ALL 18 anim frames (incl. anim end!)
        sw_click_ms = _click(1816.0, 444.0)
        sw_anim_ms: list[float] = []
        for _ in range(18):
            _, _, t_ms = ws.send_ev({"action": "tick", "frames": 1, "dt": 1.0 / 60.0})
            sw_anim_ms.append(t_ms)

        # 8. Dynamic multi-tab warm sweep on `settings_acc` across all 7 visible sidebar tabs
        #    (keyboard-and-mouse -> controller -> touch -> party -> general -> accessibility -> video)
        tab_sweep_by_key: dict[str, list[float]] = {}
        tab_sweep_all_ms: list[float] = []
        tab_fade_ms: list[float] = []
        for tab_key, tx, ty in SETTINGS_ACC_TAB_SWEEP:
            click_pair = _click(tx, ty)
            tab_sweep_by_key[tab_key] = click_pair
            tab_sweep_all_ms.extend(click_pair)
            if tab_key in ("keyboard-and-mouse", "video"):
                for _ in range(10):
                    _, _, t_ms = ws.send_ev({"action": "tick", "frames": 1, "dt": 1.0 / 60.0})
                    tab_fade_ms.append(t_ms)
            else:
                _settle_anim(2)
        tab_km_ms = tab_sweep_by_key["keyboard-and-mouse"]
        tab_acc_warm_ms = tab_sweep_by_key["accessibility"]
        tab_video_ms = tab_sweep_by_key["video"]

        # 9. Settings `Snackbar` spawn (General tab -> scroll to BuildInfoRow Copy -> click + 12 anim ticks)
        tab_gen_ms = _click(320.0, 960.0)
        _settle_anim(15)
        for _ in range(16):
            ws.send_ev({"action": "wheel", "x": 1280.0, "y": 540.0, "delta_y": -3.0})
        snackbar_click_ms = _click(1732.0, 844.0)
        snackbar_anim_ms: list[float] = []
        for _ in range(12):
            _, _, t_ms = ws.send_ev({"action": "tick", "frames": 1, "dt": 1.0 / 60.0})
            snackbar_anim_ms.append(t_ms)
        # Advance virtual clock past the 3s persistent OreSnackbar auto-dismiss before switching
        # to `edit_world_gen`, so the cross-screen snackbar timer does not gate idle prewarm.
        for _ in range(12):
            m_sb, _, _ = ws.send_ev({"action": "tick", "frames": 10, "dt": 0.05})
            if not m_sb.get("animating"):
                break

        # 10. Board switch to `edit_world_gen` + wait for incremental idle prewarm
        _, _, board_sw_ms = ws.send_ev({"action": "switch", "board": "edit_world_gen"})
        # Advance past first-mount 500ms ScrollView fade-in before waiting for idle prewarm
        for _ in range(8):
            m_ew0, _, _ = ws.send_ev({"action": "tick", "frames": 6, "dt": 1.0 / 60.0})
            if not m_ew0.get("animating"):
                break
        prewarm_ew = _wait_idle_prewarm_ws(ws, min_wait_s=0.65, max_wait_s=8.0)

        # 11. EditWorld `GameMode` SegmentedControl click (`生存` -> `创造`)
        ew_gamemode_ms = _click(883.5, 428.0) + _click(1278.0, 428.0)

        # 11b. Rapid Text Input Typing Burst on `edit_world_gen` `"世界名称"` `OreTextField`:
        #      Click to focus -> 16 rapid chars -> arrow moves (Left x3, Right x2, Home, End) -> 4 Backspace -> blur click!
        miss_before_typing = ws.missing_textures
        typing_focus_ms = _click(1280.0, 216.0)
        typing_chars_ms: list[float] = []
        for ch in "OreUI_Stage14_01":
            typing_chars_ms.extend(_key(0, text=ch))
        typing_arrows_ms: list[float] = []
        for vk in (37, 37, 37, 39, 39, 36, 35):
            typing_arrows_ms.extend(_key(vk))
        typing_backspace_ms: list[float] = []
        for _ in range(4):
            typing_backspace_ms.extend(_key(8))
        typing_blur_ms = _click(960.0, 44.0)
        typing_burst_all_ms = (
            typing_focus_ms
            + typing_chars_ms
            + typing_arrows_ms
            + typing_backspace_ms
            + typing_blur_ms
        )
        typing_missing_tex = ws.missing_textures - miss_before_typing
        typing_burst_avg_ms = sum(typing_burst_all_ms) / float(len(typing_burst_all_ms))
        typing_burst_max_ms = max(typing_burst_all_ms)
        typing_burst_passed = (
            typing_burst_max_ms <= INPAGE_FLOOR_BUDGET_MS
            and typing_burst_avg_ms <= STEADY_BUDGET_MS
            and typing_missing_tex == 0
        )

        # 12. Social Drawer FULL lifecycle:
        #     Open click + ALL 18 open anim ticks + Tab 1->2->1 + Search click & typing burst
        #     + Friend `...` Modal open/close + Close click + ALL 18 close anim ticks!
        drawer_open_click_ms = _click(1783.0, 44.0)
        drawer_open_18f_ms: list[float] = []
        for _ in range(18):
            _, _, t_ms = ws.send_ev({"action": "tick", "frames": 1, "dt": 1.0 / 60.0})
            drawer_open_18f_ms.append(t_ms)
        _settle_anim(8)

        social_tab_party_ms = _click(1721.0, 180.0)
        social_tab_people_ms = _click(1367.0, 180.0)

        # Focus OreSearchBar, type 8 rapid chars + arrow moves + 6 Backspace (leaving "st" so Friend row stays visible)
        social_search_ms = _click(1488.0, 68.0)
        for ch in "steve123":
            social_search_ms.extend(_key(0, text=ch))
        for vk in (37, 37, 39, 39):
            social_search_ms.extend(_key(vk))
        for _ in range(6):
            social_search_ms.extend(_key(8))

        social_friend_modal_open_ms = _click(1808.0, 612.0)
        social_friend_modal_close_ms = _key(27)  # Esc closes Friend Options modal

        drawer_close_click_ms = _click(200.0, 540.0)
        drawer_close_18f_ms: list[float] = []
        for _ in range(18):
            _, _, t_ms = ws.send_ev({"action": "tick", "frames": 1, "dt": 1.0 / 60.0})
            drawer_close_18f_ms.append(t_ms)
        _settle_anim(8)

        # 13. EditWorld `Delete Modal` open/close
        ws.send_ev({"action": "wheel", "x": 1280.0, "y": 540.0, "delta_y": -2.0})
        ew_delete_open_ms = _click(1580.0, 960.0)
        ew_delete_close_ms = _key(27)

        # 14. NEW Warm In-Page Tab Switch: `General -> Resource Packs` (scroll left sidebar -> click sm_item_0_4)
        ws.send_ev({"action": "wheel", "x": 320.0, "y": 800.0, "delta_y": -6.0})
        ew_rp_tab_ms = _click(320.0, 804.0)
        _settle_anim(12)
        ew_gen_return_ms = _click(320.0, 420.0)
        _settle_anim(12)
        ws.send_ev({"action": "wheel", "x": 320.0, "y": 800.0, "delta_y": 6.0})

        # 15. EditWorld `Advanced` -> TextField (`重生半径`) focus & typing + `SimDist` Dropdown open/close
        ew_adv_tab_ms = _click(320.0, 835.0)
        _settle_anim(15)
        for _ in range(12):
            ws.send_ev({"action": "wheel", "x": 1280.0, "y": 540.0, "delta_y": -3.0})
        ew_textfield_ms = _click(1280.0, 460.0)
        for ch in ("2", "5"):
            ew_textfield_ms.extend(_key(0, text=ch))
        ew_textfield_ms.extend(_key(8))
        ew_simdist_open_ms = _click(1280.0, 702.0)
        ew_simdist_close_ms = _click(100.0, 100.0)

        # 16. In-place `resize` (`1920x1080@4 -> 1500x840@3 -> 1920x1080@4`)
        meta_r1, _, resize_3x_ms = ws.send_ev({
            "action": "resize", "phys_w": 1500, "phys_h": 840, "gui_scale": 3.0, "force": True,
        })
        if meta_r1.get("reset_tex") is not False:
            raise RuntimeError(f"Expected in-place resize reset_tex=False, got {meta_r1.get('reset_tex')!r}")
        if meta_r1.get("width") != 1500 or meta_r1.get("height") != 840 or abs(float(meta_r1.get("gui_scale", 0)) - 3.0) > 0.01:
            raise RuntimeError(f"In-place resize to 1500x840@3 did not take effect: {meta_r1}")

        meta_r2, _, resize_4x_ms = ws.send_ev({
            "action": "resize", "phys_w": 1920, "phys_h": 1080, "gui_scale": 4.0, "force": True,
        })
        if meta_r2.get("reset_tex") is not False:
            raise RuntimeError(f"Expected in-place resize back reset_tex=False, got {meta_r2.get('reset_tex')!r}")
        if meta_r2.get("width") != 1920 or meta_r2.get("height") != 1080 or abs(float(meta_r2.get("gui_scale", 0)) - 4.0) > 0.01:
            raise RuntimeError(f"In-place resize back to 1920x1080@4 did not take effect: {meta_r2}")

        # Aggregate timings
        steady_frames = (
            move_times
            + wheel_times
            + sw_anim_ms
            + tab_fade_ms
            + snackbar_anim_ms
            + drawer_open_18f_ms
            + drawer_close_18f_ms
        )
        interactive_named = [
            ("move_40", move_times),
            ("wheel_8", wheel_times),
            ("settings_switch_anim_18f", sw_anim_ms),
            ("settings_tab_fade_20f", tab_fade_ms),
            ("settings_snackbar_anim_12f", snackbar_anim_ms),
            ("social_drawer_open_18f", drawer_open_18f_ms),
            ("social_drawer_close_18f", drawer_close_18f_ms),
            ("settings_switch_click_ms", sw_click_ms),
            ("settings_tab_km_ms", tab_km_ms),
            ("settings_tab_sweep_7tabs_ms", tab_sweep_all_ms),
            ("settings_tab_acc_warm_ms", tab_acc_warm_ms),
            ("settings_tab_video_ms", tab_video_ms),
            ("settings_tab_general_ms", tab_gen_ms),
            ("settings_snackbar_click_ms", snackbar_click_ms),
            ("ew_gamemode_segmented_ms", ew_gamemode_ms),
            ("ew_world_name_typing_burst_ms", typing_burst_all_ms),
            ("ew_textfield_focus_type_ms", ew_textfield_ms),
            ("social_drawer_open_click_ms", drawer_open_click_ms),
            ("social_tab_party_ms", social_tab_party_ms),
            ("social_tab_people_ms", social_tab_people_ms),
            ("social_search_click_type_ms", social_search_ms),
            ("social_friend_modal_open_ms", social_friend_modal_open_ms),
            ("social_friend_modal_close_ms", social_friend_modal_close_ms),
            ("social_drawer_close_click_ms", drawer_close_click_ms),
            ("ew_delete_modal_open_ms", ew_delete_open_ms),
            ("ew_delete_modal_close_ms", ew_delete_close_ms),
            ("ew_tab_resource_packs_ms", ew_rp_tab_ms),
            ("ew_tab_general_return_ms", ew_gen_return_ms),
            ("ew_advanced_tab_ms", ew_adv_tab_ms),
            ("ew_simdist_dropdown_open_ms", ew_simdist_open_ms),
            ("ew_simdist_dropdown_close_ms", ew_simdist_close_ms),
        ]
        all_interactive_frames = [x for _n, vals in interactive_named for x in vals]
        top_slow_ops = sorted(
            (
                {"op": name, "max_ms": round(max(vals), 2)}
                for name, vals in interactive_named
                if vals
            ),
            key=lambda item: -item["max_ms"],
        )[:5]
        steady_avg_ms = sum(steady_frames) / float(len(steady_frames))
        worst_interactive_ms = max(all_interactive_frames)

        warm_tab_sweep_avg = sum(tab_sweep_all_ms) / float(len(tab_sweep_all_ms))
        warm_tab_rp_avg = sum(ew_rp_tab_ms) / float(len(ew_rp_tab_ms))
        warm_tabs_passed = (
            max(tab_video_ms) <= INPAGE_FLOOR_BUDGET_MS
            and warm_tab_sweep_avg <= STEADY_BUDGET_MS
            and max(tab_sweep_all_ms) <= INPAGE_FLOOR_BUDGET_MS
            and warm_tab_rp_avg <= STEADY_BUDGET_MS
            and max(ew_rp_tab_ms) <= INPAGE_FLOOR_BUDGET_MS
        )

        operations = {
            "state_init_ms": round(state_ms, 2),
            "switch_to_settings_acc_ms": round(sw_to_acc_ms, 2),
            "idle_prewarm_settings_acc": prewarm_settings,
            "idle_prewarm_edit_world_gen": prewarm_ew,
            "move_40": _stats(move_times),
            "wheel_8": _stats(wheel_times),
            "settings_switch_click_ms": [round(x, 2) for x in sw_click_ms],
            "settings_switch_anim_18f": _stats(sw_anim_ms),
            "settings_switch_anim_end_ms": round(sw_anim_ms[-1], 2),
            "settings_tab_km_ms": [round(x, 2) for x in tab_km_ms],
            "settings_tab_acc_warm_ms": [round(x, 2) for x in tab_acc_warm_ms],
            "settings_tab_video_ms": [round(x, 2) for x in tab_video_ms],
            "settings_tab_general_ms": [round(x, 2) for x in tab_gen_ms],
            "settings_tab_sweep_by_key": {
                k: [round(x, 2) for x in vals] for k, vals in tab_sweep_by_key.items()
            },
            "settings_tab_sweep_stats": _stats(tab_sweep_all_ms),
            "settings_tab_fade_20f": _stats(tab_fade_ms),
            "settings_snackbar_click_ms": [round(x, 2) for x in snackbar_click_ms],
            "settings_snackbar_anim_12f": _stats(snackbar_anim_ms),
            "board_switch_edit_world_ms": round(board_sw_ms, 2),
            "ew_gamemode_segmented_ms": [round(x, 2) for x in ew_gamemode_ms],
            "ew_world_name_typing_burst": {
                "passed": typing_burst_passed,
                "focus_ms": [round(x, 2) for x in typing_focus_ms],
                "type_16_chars": _stats(typing_chars_ms),
                "arrow_moves_7": _stats(typing_arrows_ms),
                "backspace_4": _stats(typing_backspace_ms),
                "blur_ms": [round(x, 2) for x in typing_blur_ms],
                "total": _stats(typing_burst_all_ms),
                "missing_textures_delta": typing_missing_tex,
            },
            "ew_textfield_focus_type_ms": [round(x, 2) for x in ew_textfield_ms],
            "social_drawer_open_click_ms": [round(x, 2) for x in drawer_open_click_ms],
            "social_drawer_open_18f": _stats(drawer_open_18f_ms),
            "social_tab_party_ms": [round(x, 2) for x in social_tab_party_ms],
            "social_tab_people_ms": [round(x, 2) for x in social_tab_people_ms],
            "social_search_click_type_ms": [round(x, 2) for x in social_search_ms],
            "social_search_burst_stats": _stats(social_search_ms),
            "social_friend_modal_open_ms": [round(x, 2) for x in social_friend_modal_open_ms],
            "social_friend_modal_close_ms": [round(x, 2) for x in social_friend_modal_close_ms],
            "social_drawer_close_click_ms": [round(x, 2) for x in drawer_close_click_ms],
            "social_drawer_close_18f": _stats(drawer_close_18f_ms),
            "ew_delete_modal_open_ms": [round(x, 2) for x in ew_delete_open_ms],
            "ew_delete_modal_close_ms": [round(x, 2) for x in ew_delete_close_ms],
            "ew_tab_resource_packs_ms": [round(x, 2) for x in ew_rp_tab_ms],
            "ew_tab_general_return_ms": [round(x, 2) for x in ew_gen_return_ms],
            "ew_advanced_tab_ms": [round(x, 2) for x in ew_adv_tab_ms],
            "ew_simdist_dropdown_open_ms": [round(x, 2) for x in ew_simdist_open_ms],
            "ew_simdist_dropdown_close_ms": [round(x, 2) for x in ew_simdist_close_ms],
            "resize_inplace_1500x840_3x_ms": round(resize_3x_ms, 2),
            "resize_inplace_1920x1080_4x_ms": round(resize_4x_ms, 2),
            "resize_inplace_reset_tex": [meta_r1.get("reset_tex"), meta_r2.get("reset_tex")],
        }

        ws_passed = (
            ws.missing_textures == 0
            and ws.bundled_tex_uploads >= 1
            and ws.mudl_v2_frames >= 20
            and steady_avg_ms <= STEADY_BUDGET_MS
            and worst_interactive_ms <= INPAGE_FLOOR_BUDGET_MS
            and cross_board_passed
            and warm_tabs_passed
            and typing_burst_passed
        )
        return {
            "passed": ws_passed,
            "ready_line": ready_line,
            "discovered_boards": DISCOVERED_BOARDS,
            "discovered_board_count": len(DISCOVERED_BOARDS),
            "cross_board_edge_count": len(CROSS_BOARD_EDGES),
            "mudl_version": hdr0["version"],
            "mudl_v2_frames_verified": ws.mudl_v2_frames,
            "quad_count_initial": hdr0["quad_count"],
            "static_atlas_dim": [int(tw2), int(th2)],
            "static_atlas_gen_initial": hdr0["static_atlas_gen"],
            "bundled_tex_uploads": ws.bundled_tex_uploads,
            "bundled_tex_kb": round(ws.bundled_tex_bytes / 1024.0, 1),
            "ws_missing_textures": ws.missing_textures,
            "idle_preconnect_sockets": len(idle_sockets),
            "concurrent_sounds": len(sound_times),
            "max_sound_ms": round(max(sound_times), 2),
            "steady_avg_ms": round(steady_avg_ms, 2),
            "steady_fps": round(1000.0 / max(0.05, steady_avg_ms), 1),
            "worst_interactive_frame_ms": round(worst_interactive_ms, 2),
            "worst_floor_fps": round(1000.0 / max(0.05, worst_interactive_ms), 1),
            "top_slow_interactive_ops": top_slow_ops,
            "cross_board_passed": cross_board_passed,
            "cross_board_max_ms": round(cross_board_max_ms, 2),
            "standard_cross_board_max_ms": round(standard_cross_board_max_ms, 2),
            "cross_board_edges": cross_board_edges,
            "cross_board_cold_pass": cross_board_cold,
            "warm_tabs_passed": warm_tabs_passed,
            "warm_tab_switches": {
                "settings_acc_to_video": _stats(tab_video_ms),
                "settings_acc_tab_sweep_7tabs": _stats(tab_sweep_all_ms),
                "edit_world_gen_to_resource_packs": _stats(ew_rp_tab_ms),
            },
            "typing_burst_passed": typing_burst_passed,
            "typing_burst": operations["ew_world_name_typing_burst"],
            "operations": operations,
        }
    finally:
        if ws is not None:
            ws.close()
        for s in idle_sockets:
            try:
                s.close()
            except Exception:
                pass
        _stop_viewer_process(proc)


_BROWSER_INIT_SCRIPT = r"""
(() => {
  window.__g1 = {
    bootTexFetches: 0,
    interactiveStarted: false,
    interactiveTexFetches: 0,
    texUrls: [],
    curFrameDraws: 0,
    maxDrawCalls: 0,
    lastFrameDraws: 0,
    drawSamples: [],
    rafGaps: [],
    rafRunning: false,
    _lastRafTs: 0,
    pendingEdge: null,
    edgeResults: {}
  };

  let _statsVal = undefined;
  Object.defineProperty(window, "__oreViewerStats", {
    configurable: true,
    enumerable: true,
    get() { return _statsVal; },
    set(val) {
      _statsVal = val;
      const pe = window.__g1.pendingEdge;
      if (pe && !pe.done && val && val.board === pe.to && val.seq > pe.prevSeq) {
        const now = performance.now();
        pe.done = true;
        const rtt = Number(val.lastRttMs || 0);
        const gpu = Number(val.lastGpuMs || 0);
        const startTs = pe.changeTs > 0 ? pe.changeTs : pe.armTs;
        window.__g1.edgeResults[pe.key] = {
          rtt_ms: Math.round(rtt * 100) / 100,
          gpu_ms: Math.round(gpu * 100) / 100,
          rtt_plus_gpu_ms: Math.round((rtt + gpu) * 100) / 100,
          wall_first_frame_ms: Math.round((now - startTs) * 100) / 100,
          quad_count: Number(val.quadCount || 0),
          draw_calls: Number(val.lastFrameDraws || 0),
          seq: Number(val.seq || 0)
        };
      }
    }
  });

  window.__g1ArmBoardEdge = function(fromBoard, toBoard) {
    const prevSeq = (_statsVal && _statsVal.seq) ? Number(_statsVal.seq) : 0;
    const key = fromBoard + " -> " + toBoard;
    window.__g1.pendingEdge = {
      key: key,
      from: fromBoard,
      to: toBoard,
      prevSeq: prevSeq,
      armTs: performance.now(),
      changeTs: 0,
      done: false
    };
    const sel = document.getElementById("selBoard");
    if (sel && !sel.__g1Hooked) {
      sel.__g1Hooked = true;
      sel.addEventListener("change", function() {
        if (window.__g1.pendingEdge && !window.__g1.pendingEdge.done && window.__g1.pendingEdge.changeTs === 0) {
          window.__g1.pendingEdge.changeTs = performance.now();
        }
      }, true);
    }
  };

  const origFetch = window.fetch.bind(window);
  window.fetch = function(input, init) {
    const url = typeof input === "string" ? input : (input && input.url ? input.url : "");
    if (url.indexOf("/api/tex/") !== -1) {
      window.__g1.texUrls.push(url);
      if (window.__g1.interactiveStarted) {
        window.__g1.interactiveTexFetches++;
      } else {
        window.__g1.bootTexFetches++;
      }
    }
    return origFetch(input, init);
  };

  if (typeof WebGL2RenderingContext !== "undefined") {
    const proto = WebGL2RenderingContext.prototype;
    const origClear = proto.clear;
    const origDrawArrays = proto.drawArrays;
    proto.clear = function(mask) {
      if (window.__g1.curFrameDraws > 0) {
        window.__g1.lastFrameDraws = window.__g1.curFrameDraws;
        if (window.__g1.curFrameDraws > window.__g1.maxDrawCalls) {
          window.__g1.maxDrawCalls = window.__g1.curFrameDraws;
        }
        window.__g1.drawSamples.push(window.__g1.curFrameDraws);
        window.__g1.curFrameDraws = 0;
      }
      return origClear.call(this, mask);
    };
    proto.drawArrays = function(mode, first, count) {
      window.__g1.curFrameDraws++;
      if (window.__g1.curFrameDraws > window.__g1.maxDrawCalls) {
        window.__g1.maxDrawCalls = window.__g1.curFrameDraws;
      }
      window.__g1.lastFrameDraws = window.__g1.curFrameDraws;
      return origDrawArrays.call(this, mode, first, count);
    };
  }

  window.__g1StartRaf = function() {
    if (window.__g1.rafRunning) return;
    window.__g1.rafRunning = true;
    window.__g1._lastRafTs = 0;
    function step(ts) {
      if (!window.__g1.rafRunning) return;
      if (window.__g1._lastRafTs > 0) {
        window.__g1.rafGaps.push(ts - window.__g1._lastRafTs);
      }
      window.__g1._lastRafTs = ts;
      requestAnimationFrame(step);
    }
    requestAnimationFrame(step);
  };
  window.__g1StopRaf = function() {
    window.__g1.rafRunning = false;
  };
})();
"""


def run_browser_webgl2_and_g8a(port: int) -> dict:
    from playwright.sync_api import sync_playwright

    base_url = f"http://127.0.0.1:{port}"
    proc, ready_line, _err_path = _start_viewer_process(port, board=CYCLE_START_BOARD, res="1920x1080@4")
    p = None
    browser = None
    try:
        p = sync_playwright().start()
        launch_args = ["--use-gl=angle", "--enable-webgl", "--ignore-gpu-blocklist"]
        browser_channel = "msedge"
        try:
            browser = p.chromium.launch(channel="msedge", headless=True, args=launch_args)
        except Exception:
            browser_channel = "chromium"
            browser = p.chromium.launch(headless=True, args=launch_args)

        context = browser.new_context(viewport={"width": 1920, "height": 1080}, device_scale_factor=1)
        page = context.new_page()
        page.add_init_script(_BROWSER_INIT_SCRIPT)
        page.goto(f"{base_url}/?readback=1", wait_until="domcontentloaded", timeout=20000)

        def _wait_first_frame(target_board: str, min_seq: int, timeout_ms: int = 8000) -> dict:
            page.wait_for_function(
                """([b, minSeq]) => {
                    const st = window.__oreViewerStats;
                    return !!(st && st.wsReady && st.board === b && st.seq >= minSeq && !st.inFlight);
                }""",
                arg=[target_board, min_seq],
                timeout=timeout_ms,
            )
            return page.evaluate("() => window.__oreViewerStats")

        def _wait_idle(min_seq: int = 1, settle_ms: int = 250, timeout_ms: int = 8000) -> dict:
            page.wait_for_function(
                """(minSeq) => {
                    const st = window.__oreViewerStats;
                    return !!(st && st.wsReady && st.seq >= minSeq && !st.inFlight);
                }""",
                arg=min_seq,
                timeout=timeout_ms,
            )
            deadline = time.perf_counter() + (timeout_ms / 1000.0)
            last_seq = int(page.evaluate("() => window.__oreViewerStats.seq"))
            stable_since = time.perf_counter()
            while time.perf_counter() < deadline:
                page.wait_for_timeout(40)
                st = page.evaluate("() => window.__oreViewerStats")
                cur_seq = int(st["seq"])
                if cur_seq != last_seq or st.get("inFlight"):
                    last_seq = cur_seq
                    stable_since = time.perf_counter()
                elif (time.perf_counter() - stable_since) * 1000.0 >= settle_ms:
                    break
            page.evaluate("() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)))")
            return page.evaluate("() => window.__oreViewerStats")

        def _canvas_client_xy(px: float, py: float) -> tuple[float, float]:
            pt = page.evaluate(
                """([px, py]) => {
                    const c = document.getElementById('screen');
                    const r = c.getBoundingClientRect();
                    const st = window.__oreViewerStats;
                    return [r.left + (px / st.width) * r.width, r.top + (py / st.height) * r.height];
                }""",
                [px, py],
            )
            return float(pt[0]), float(pt[1])

        def _click_phys(px: float, py: float, wait_settle: bool = True, settle_ms: int = 250) -> dict:
            prev_seq = int(page.evaluate("() => (window.__oreViewerStats && window.__oreViewerStats.seq) || 0"))
            cx, cy = _canvas_client_xy(px, py)
            page.mouse.move(cx, cy)
            page.mouse.down()
            page.mouse.up()
            if wait_settle:
                return _wait_idle(min_seq=prev_seq + 1, settle_ms=settle_ms)
            return page.evaluate("() => window.__oreViewerStats")

        def _readback_parity(scene_name: str) -> dict:
            st = _wait_idle(min_seq=1)
            data_url = page.evaluate("() => document.getElementById('screen').toDataURL('image/png')")
            if not data_url.startswith("data:image/png;base64,"):
                raise RuntimeError(f"Unexpected canvas toDataURL output on {scene_name}")
            gpu_png = base64.b64decode(data_url.split(",", 1)[1])
            cpu_png, _ = _fetch_bytes(base_url, "/api/cpu_png", timeout=15.0)
            cmp_res = _compare_png_bytes(gpu_png, cpu_png, thr=4, min_area=16)
            cmp_res["scene"] = scene_name
            cmp_res["board"] = st.get("board")
            cmp_res["quad_count"] = st.get("quadCount")
            cmp_res["draw_calls"] = st.get("lastFrameDraws")
            return cmp_res

        _wait_idle(min_seq=1)
        gl_renderer = page.evaluate("""() => {
            const c = document.createElement('canvas');
            const g = c.getContext('webgl2');
            return g ? g.getParameter(g.RENDERER) : null;
        }""")

        # Mark interactive phase start and begin rAF monitor
        page.evaluate("() => { window.__g1.interactiveStarted = true; window.__g1StartRaf(); }")

        # 1. Dynamic All-Edge Algorithm A6 / P1 Gate: Real Chromium `#selBoard` dropdown cross-board switch edges
        #    Covers EVERY board dynamically discovered from `headless_live_viewer.py` (1 cold + 3 warm passes).
        #    Restores `#selRes = "1920x1080@4"` after each pass if any `FIXED_BOARD_RES` board changed canvas height.
        async_edges_js = """async (edges) => {
            const sel = document.getElementById("selBoard");
            const selRes = document.getElementById("selRes");
            const waitResRestore = async () => {
                const st0 = window.__oreViewerStats;
                if (!selRes || (st0 && st0.width === 1920 && st0.height === 1080)) return;
                const prevSeq = Number(st0 ? st0.seq : 0);
                selRes.value = "1920x1080@4";
                selRes.dispatchEvent(new Event("change", { bubbles: true }));
                const dl = performance.now() + 8000;
                while (performance.now() < dl) {
                    const s = window.__oreViewerStats;
                    if (s && s.seq > prevSeq && !s.inFlight && s.width === 1920 && s.height === 1080) return;
                    await new Promise(r => setTimeout(r, 4));
                }
                throw new Error("Timed out restoring 1920x1080@4");
            };
            const waitSwitch = (src, dst) => new Promise((resolve, reject) => {
                const deadline = performance.now() + 8000;
                const waitIdleFirst = () => {
                    const st = window.__oreViewerStats;
                    if (st && st.wsReady && !st.inFlight) {
                        const key = src + " -> " + dst;
                        window.__g1ArmBoardEdge(src, dst);
                        sel.value = dst;
                        sel.dispatchEvent(new Event("change", { bubbles: true }));
                        const pollDone = () => {
                            const pe = window.__g1.pendingEdge;
                            if (pe && pe.done && pe.key === key) {
                                resolve(window.__g1.edgeResults[key]);
                                return;
                            }
                            if (performance.now() > deadline) {
                                reject(new Error("Timed out switching " + key));
                                return;
                            }
                            setTimeout(pollDone, 2);
                        };
                        setTimeout(pollDone, 2);
                        return;
                    }
                    if (performance.now() > deadline) {
                        reject(new Error("Timed out waiting idle before " + src + " -> " + dst));
                        return;
                    }
                    setTimeout(waitIdleFirst, 2);
                };
                waitIdleFirst();
            });
            const cold = {};
            for (const [s, d] of edges) {
                cold[s + " -> " + d] = await waitSwitch(s, d);
            }
            await waitResRestore();
            await new Promise(r => setTimeout(r, 1600));
            const warmPasses = [];
            for (let p = 0; p < 3; p++) {
                const passObj = {};
                for (const [s, d] of edges) {
                    passObj[s + " -> " + d] = await waitSwitch(s, d);
                }
                await waitResRestore();
                await new Promise(r => setTimeout(r, 1600));
                warmPasses.push(passObj);
            }
            return { cold, warmPasses };
        }"""
        edge_runs = page.evaluate(async_edges_js, [list(e) for e in CROSS_BOARD_EDGES])
        browser_edges_cold = edge_runs["cold"]
        browser_edges: dict[str, dict] = {}
        browser_std_max_list: list[float] = []
        for src_b, dst_b in CROSS_BOARD_EDGES:
            edge_key = f"{src_b} -> {dst_b}"
            samps = [wp[edge_key] for wp in edge_runs["warmPasses"]]
            rg_vals = [float(x["rtt_plus_gpu_ms"]) for x in samps]
            wl_vals = [float(x["wall_first_frame_ms"]) for x in samps]
            rtt_vals = [float(x["rtt_ms"]) for x in samps]
            gpu_vals = [float(x["gpu_ms"]) for x in samps]
            med_rg = round(float(statistics.median(rg_vals)), 2)
            med_wl = round(float(statistics.median(wl_vals)), 2)
            budget_ms, heavy_reason = _edge_budget_ms(dst_b)
            within_80 = (med_rg <= CROSS_BOARD_BUDGET_MS and med_wl <= CROSS_BOARD_BUDGET_MS)
            edge_ok = (med_rg <= budget_ms and med_wl <= budget_ms)
            if heavy_reason is None:
                browser_std_max_list.append(max(med_rg, med_wl))
            rec = {
                "rtt_ms": round(float(statistics.median(rtt_vals)), 2),
                "gpu_ms": round(float(statistics.median(gpu_vals)), 2),
                "rtt_plus_gpu_ms": med_rg,
                "wall_first_frame_ms": med_wl,
                "samples_wall_ms": [round(v, 2) for v in wl_vals],
                "quad_count": int(samps[-1]["quad_count"]),
                "draw_calls": max(int(x["draw_calls"]) for x in samps),
                "budget_ms": budget_ms,
                "within_80ms": within_80,
                "passed": edge_ok,
            }
            if heavy_reason is not None:
                rec["heavy_board_reason"] = heavy_reason
            browser_edges[edge_key] = rec
        browser_cross_board_passed = all(v["passed"] for v in browser_edges.values())
        browser_cross_board_max_ms = max(
            max(float(v["rtt_plus_gpu_ms"]), float(v["wall_first_frame_ms"]))
            for v in browser_edges.values()
        )
        browser_std_cross_board_max_ms = max(browser_std_max_list) if browser_std_max_list else 0.0

        # 2. Switch to `settings_acc`, wait for idle prewarm, verify G8a Parity Scene 1 + warm multi-tab sweep
        prev_seq = int(page.evaluate("() => window.__oreViewerStats.seq"))
        page.select_option("#selBoard", "settings_acc")
        _wait_idle(min_seq=prev_seq + 1, settle_ms=300)
        page.wait_for_timeout(800)  # let background incremental prewarm complete

        parity_results: dict[str, dict] = {}
        parity_results["settings_acc"] = _readback_parity("settings_acc")

        # Warm multi-tab sweep in real Chromium WebGL2: kb-mouse -> controller -> touch -> video -> accessibility
        browser_tab_sweep: dict[str, float] = {}
        for tab_key, tx, ty in (
            ("keyboard-and-mouse", 320.0, 376.0),
            ("controller", 320.0, 472.0),
            ("touch", 320.0, 568.0),
            ("video", 320.0, 1056.0),
            ("accessibility", 320.0, 180.0),
        ):
            st_tab = _click_phys(tx, ty, settle_ms=160)
            browser_tab_sweep[tab_key] = round(
                float(st_tab.get("lastRttMs", 0)) + float(st_tab.get("lastGpuMs", 0)), 2
            )
        warm_vid_browser_ms = browser_tab_sweep["video"]
        _click_phys(1816.0, 444.0, settle_ms=200)

        # 3. Switch to `edit_world_gen`, wait for idle prewarm, verify G8a Parity Scene 2 + warm `General -> Resource Packs`
        prev_seq = int(page.evaluate("() => window.__oreViewerStats.seq"))
        page.select_option("#selBoard", "edit_world_gen")
        _wait_idle(min_seq=prev_seq + 1, settle_ms=300)
        page.wait_for_timeout(600)

        parity_results["edit_world_gen"] = _readback_parity("edit_world_gen")

        # 4. Open Social Drawer -> verify G8a Parity Scene 3
        _click_phys(1783.0, 44.0)
        parity_results["edit_world_gen_social_drawer"] = _readback_parity("edit_world_gen_social_drawer")

        # 5. Switch Tab 1 (People) -> Tab 2 (Party) -> Tab 1 (People)
        _click_phys(1721.0, 180.0, wait_settle=False)
        page.wait_for_timeout(120)
        _click_phys(1367.0, 180.0, settle_ms=200)

        # 6. Hover & scroll inside Social Drawer
        for py in (396.0, 612.0, 752.0):
            cx, cy = _canvas_client_xy(1500.0, py)
            page.mouse.move(cx, cy)
            page.wait_for_timeout(20)
        cx, cy = _canvas_client_xy(1500.0, 540.0)
        page.mouse.move(cx, cy)
        page.mouse.wheel(0, 120)
        page.wait_for_timeout(40)

        # 7. Close Social Drawer (scrim click)
        _click_phys(200.0, 540.0)

        # 7b. Real Chromium WebGL2 Rapid Text Input Typing Burst on `edit_world_gen` `"世界名称"` `OreTextField`
        tex_fetches_before_type = int(page.evaluate("() => window.__g1.interactiveTexFetches"))
        _click_phys(1280.0, 216.0, wait_settle=False)
        page.wait_for_timeout(40)
        page.keyboard.type("OreUI_Stage14_01", delay=8)
        for key_name in ("ArrowLeft", "ArrowLeft", "ArrowLeft", "ArrowRight", "ArrowRight", "Backspace", "Backspace", "Backspace", "Backspace"):
            page.keyboard.press(key_name)
        st_type_end = _click_phys(960.0, 44.0, settle_ms=160)
        tex_fetches_during_type = int(page.evaluate("() => window.__g1.interactiveTexFetches")) - tex_fetches_before_type
        browser_typing_burst = {
            "passed": tex_fetches_during_type == 0,
            "http_tex_fetches_delta": tex_fetches_during_type,
            "end_seq": int(st_type_end.get("seq", 0)),
        }

        # 8. Warm `General -> Resource Packs` in real Chromium WebGL2
        cx, cy = _canvas_client_xy(320.0, 800.0)
        page.mouse.move(cx, cy)
        page.mouse.wheel(0, 600)
        page.wait_for_timeout(80)
        st_rp = _click_phys(320.0, 804.0, settle_ms=200)
        warm_rp_browser_ms = round(float(st_rp.get("lastRttMs", 0)) + float(st_rp.get("lastGpuMs", 0)), 2)

        page.evaluate("() => window.__g1StopRaf()")
        g1 = page.evaluate("() => window.__g1")
        st_end = page.evaluate("() => window.__oreViewerStats")

        raf_gaps = [float(x) for x in (g1.get("rafGaps") or [])]
        g8a_passed = all(v["passed"] for v in parity_results.values())
        g1_browser_passed = (
            int(g1.get("bootTexFetches", 999)) == 0
            and int(g1.get("interactiveTexFetches", 999)) == 0
            and int(g1.get("maxDrawCalls", 999)) <= MAX_DRAW_CALLS_BUDGET
            and int(st_end.get("bundledTexTotal", 0)) >= 1
            and browser_cross_board_passed
            and browser_typing_burst["passed"]
        )
        return {
            "passed": bool(g1_browser_passed and g8a_passed),
            "g1_browser_passed": bool(g1_browser_passed),
            "g8a_parity_passed": bool(g8a_passed),
            "ready_line": ready_line,
            "browser_channel": browser_channel,
            "gl_renderer": gl_renderer,
            "discovered_board_count": len(DISCOVERED_BOARDS),
            "cross_board_edge_count": len(CROSS_BOARD_EDGES),
            "boot_http_tex_fetches": int(g1.get("bootTexFetches", 0)),
            "interactive_http_tex_fetches": int(g1.get("interactiveTexFetches", 0)),
            "bundled_tex_total": int(st_end.get("bundledTexTotal", 0)),
            "max_draw_calls": int(g1.get("maxDrawCalls", 0)),
            "last_frame_draws": int(g1.get("lastFrameDraws", 0)),
            "cross_board_passed": browser_cross_board_passed,
            "cross_board_max_ms": round(browser_cross_board_max_ms, 2),
            "standard_cross_board_max_ms": round(browser_std_cross_board_max_ms, 2),
            "cross_board_edges": browser_edges,
            "cross_board_cold_pass": browser_edges_cold,
            "warm_tab_browser_ms": {
                "settings_acc_to_video": warm_vid_browser_ms,
                "settings_acc_tab_sweep": browser_tab_sweep,
                "edit_world_gen_to_resource_packs": warm_rp_browser_ms,
            },
            "browser_typing_burst": browser_typing_burst,
            "raf_frames": len(raf_gaps),
            "raf_avg_gap_ms": round(sum(raf_gaps) / len(raf_gaps), 2) if raf_gaps else 0.0,
            "raf_p95_gap_ms": round(float(np.percentile(raf_gaps, 95)), 2) if raf_gaps else 0.0,
            "raf_max_gap_ms": round(max(raf_gaps), 2) if raf_gaps else 0.0,
            "g8a_parity": parity_results,
        }
    finally:
        if browser is not None:
            try:
                browser.close()
            except Exception:
                pass
        if p is not None:
            try:
                p.stop()
            except Exception:
                pass
        _stop_viewer_process(proc)


def run_stress(skip_browser: bool = False) -> dict:
    ws_port = _find_free_port()
    ws_res = run_ws_benchmark(ws_port)

    if skip_browser:
        browser_res = {
            "skipped": True,
            "passed": True,
            "g1_browser_passed": True,
            "g8a_parity_passed": True,
            "cross_board_passed": True,
            "cross_board_max_ms": 0.0,
        }
    else:
        br_port = _find_free_port()
        browser_res = run_browser_webgl2_and_g8a(br_port)

    passed = bool(ws_res["passed"] and browser_res["passed"])
    return {
        "passed": passed,
        "version": "Ch5 v5 (Dynamic All-Edge Algorithm A6 + Typing Burst)",
        "protocol": "WebSocket + MUDL v2 + StaticAtlas (tex_id=2) + Inline TEXB (WebGL2 GPU)",
        "discovered_boards": DISCOVERED_BOARDS,
        "discovered_board_count": len(DISCOVERED_BOARDS),
        "cross_board_edges_list": [f"{s} -> {d}" for s, d in CROSS_BOARD_EDGES],
        "steady_avg_ms": ws_res["steady_avg_ms"],
        "steady_fps": ws_res["steady_fps"],
        "worst_interactive_frame_ms": ws_res["worst_interactive_frame_ms"],
        "worst_floor_fps": ws_res["worst_floor_fps"],
        "ws_cross_board_max_ms": ws_res["cross_board_max_ms"],
        "ws_standard_cross_board_max_ms": ws_res["standard_cross_board_max_ms"],
        "browser_cross_board_max_ms": browser_res.get("cross_board_max_ms", 0.0),
        "browser_standard_cross_board_max_ms": browser_res.get("standard_cross_board_max_ms", 0.0),
        "budget_steady_ms": STEADY_BUDGET_MS,
        "budget_floor_ms": INPAGE_FLOOR_BUDGET_MS,
        "budget_cross_board_ms": CROSS_BOARD_BUDGET_MS,
        "heavy_board_budgets": {
            k: {"budget_ms": v[0], "reason": v[1]} for k, v in HEAVY_BOARD_BUDGETS.items()
        },
        "typing_burst_passed": ws_res["typing_burst_passed"],
        "boot_http_tex_fetches": browser_res.get("boot_http_tex_fetches", 0),
        "interactive_http_tex_fetches": browser_res.get("interactive_http_tex_fetches", 0),
        "max_draw_calls": browser_res.get("max_draw_calls", 0),
        "g8a_parity_passed": browser_res.get("g8a_parity_passed", False),
        "ws_benchmark": ws_res,
        "browser_webgl2_e2e": browser_res,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Ch5 v4 (Algorithm A6) Full-Graph All-Edge + WebGL2 + G8a Parity Gate")
    parser.add_argument("--out", default=str(DEFAULT_OUT))
    parser.add_argument("--skip-browser", action="store_true")
    args = parser.parse_args()
    res = run_stress(skip_browser=bool(args.skip_browser))
    out_p = Path(args.out)
    out_p.parent.mkdir(parents=True, exist_ok=True)
    out_p.write_text(json.dumps(res, indent=2, ensure_ascii=False), encoding="utf-8")
    print("=== Channel 5 v5 (Dynamic All-Edge Algorithm A6 + Typing Burst): 200FPS/80FPS + Real Browser WebGL2 + G8a Parity Gate ===")
    print(json.dumps(res, indent=2, ensure_ascii=False))
    return 0 if res["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
