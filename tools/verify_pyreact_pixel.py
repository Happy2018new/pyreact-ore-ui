# -*- coding: utf-8 -*-
"""Layer B Pure-Background 7-Gate NetEase 3.11 WGC Capture & Pixel Oracle Comparator.

Implements Section 3.10 of `docs/STEP7_EXECUTION_PLAN.md`:
  Gate 1: Pure-background `SWP_NOACTIVATE | SWP_NOZORDER` client resize + Win11
          `DwmSetWindowAttribute(DWMWCP_DONOTROUND)` square-corner calibration.
  Gate 2: `HideHudGUI(True)`, `safe_size` readiness, and exact integer `S = view_w / screen_w`.
  Gate 3: Client log audit (`[UI][error] == 0` and new Python `Traceback == 0`).
  Gate 4: `native_wgc_capture.exe` lossless background capture + `missing_magenta_pixels == 0`.
  Gate 5: Official `/harness/` capture at identical `(W, H)` with `guiScale=S`,
          `inputMethod=2|1`, `animations=0|1`, `inGame=0|1`, plus optional Playwright actions
          and optional uniform solid backdrop parity override.
  Gate 6: Zero-cheat 3-Up diff (`Harness Truth | NetEase 3.11 | 4x Diff`) + `exact_tol0_pct`.
"""
from __future__ import annotations

import argparse
import ctypes
from ctypes import wintypes
import hashlib
import json
import math
import subprocess
import sys
import time
from pathlib import Path
from typing import Any, Dict, Optional, Tuple
from urllib.parse import quote

import numpy as np
from PIL import Image, ImageStat

REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = REPO_ROOT / ".agents" / "skills" / "pyreact-debugging" / "scripts"
BG_DIR = REPO_ROOT / ".runtime" / "bg_debug"
WGC_EXE = BG_DIR / "native_wgc_capture.exe"
WGC_SHA256 = "cb9122a6713e9c627ee9ea7658e7610e7f72d7b451412b0c6331a5bb1fbcb5a8"
DEFAULT_HARNESS_BASE = "http://127.0.0.1:4173"

SWP_NOZORDER = 0x0004
SWP_NOACTIVATE = 0x0010
SWP_NOOWNERZORDER = 0x0200
DWMWA_WINDOW_CORNER_PREFERENCE = 33
DWMWCP_DONOTROUND = 1

if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))


def _enable_per_monitor_v2_dpi() -> None:
    try:
        ctypes.windll.user32.SetProcessDpiAwarenessContext(ctypes.c_void_p(-4))
    except Exception:
        try:
            ctypes.windll.shcore.SetProcessDpiAwareness(2)
        except Exception:
            pass


def run_instance_exec(session_file: str, owner: str, script_args: list[str], timeout: int = 60) -> str:
    cmd = [
        sys.executable, "-X", "utf8",
        str(SCRIPTS_DIR / "instances.py"),
        "exec", "--session", session_file, "--owner", owner, "--",
    ] + script_args
    proc = subprocess.run(
        cmd,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=timeout,
        creationflags=subprocess.CREATE_NO_WINDOW,
    )
    if proc.returncode != 0:
        raise RuntimeError(
            f"instances.py exec failed ({proc.returncode}):\nSTDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}"
        )
    return proc.stdout.strip()


def get_instance_status(session_file: str, owner: str) -> Dict[str, Any]:
    cmd = [
        sys.executable, "-X", "utf8",
        str(SCRIPTS_DIR / "instances.py"),
        "status", "--session", session_file, "--owner", owner,
    ]
    proc = subprocess.run(
        cmd,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=30,
        creationflags=subprocess.CREATE_NO_WINDOW,
    )
    if proc.returncode != 0:
        raise RuntimeError(f"instances.py status failed: {proc.stderr or proc.stdout}")
    return json.loads(proc.stdout)


def calibrate_background_window(
    status: Dict[str, Any],
    target_client_size: Optional[Tuple[int, int]] = None,
) -> Dict[str, Any]:
    """Gate 1: Disable Win11 DWM corner rounding & optionally resize client area without activating."""
    _enable_per_monitor_v2_dpi()
    from _window import _find_game_window, _list_windows_windows, background_guard_state, foreground_snapshot

    pid = int(status["game_pid"])
    exe_name = Path(status["game_executable"]).name
    guard = background_guard_state(pid, exe_name)
    window = _find_game_window(_list_windows_windows(), pid=pid, process_name=exe_name)
    if window is None:
        raise RuntimeError(f"Owned game PID {pid} has no visible window")
    if not guard.get("background_safe") or not guard.get("window_noactivate"):
        raise RuntimeError(f"Unsafe background state before window calibration: {guard}")

    hwnd = int(window["hwnd"])
    fg_before = foreground_snapshot()

    # Disable Win11 rounded corners (eliminates 6~8px corner shadow false positives)
    pref = ctypes.c_int(DWMWCP_DONOTROUND)
    try:
        ctypes.windll.dwmapi.DwmSetWindowAttribute(
            wintypes.HWND(hwnd),
            ctypes.c_uint(DWMWA_WINDOW_CORNER_PREFERENCE),
            ctypes.byref(pref),
            ctypes.sizeof(pref),
        )
    except Exception:
        pass

    user32 = ctypes.WinDLL("user32", use_last_error=True)
    w_rect = wintypes.RECT()
    c_rect = wintypes.RECT()
    user32.GetWindowRect(wintypes.HWND(hwnd), ctypes.byref(w_rect))
    user32.GetClientRect(wintypes.HWND(hwnd), ctypes.byref(c_rect))
    cur_cw = int(c_rect.right - c_rect.left)
    cur_ch = int(c_rect.bottom - c_rect.top)

    if target_client_size is not None and (cur_cw, cur_ch) != target_client_size:
        tw, th = int(target_client_size[0]), int(target_client_size[1])
        border_w = (w_rect.right - w_rect.left) - cur_cw
        border_h = (w_rect.bottom - w_rect.top) - cur_ch
        outer_w = tw + border_w
        outer_h = th + border_h
        # Keep window inside primary work area without touching Z-order or focus
        work = wintypes.RECT()
        user32.SystemParametersInfoW(0x0030, 0, ctypes.byref(work), 0)  # SPI_GETWORKAREA
        nx = max(int(work.left), min(int(w_rect.left), int(work.right) - outer_w))
        ny = max(int(work.top), min(int(w_rect.top), int(work.bottom) - outer_h))
        user32.SetWindowPos(
            wintypes.HWND(hwnd),
            wintypes.HWND(0),
            nx,
            ny,
            outer_w,
            outer_h,
            SWP_NOACTIVATE | SWP_NOZORDER | SWP_NOOWNERZORDER,
        )
        time.sleep(0.4)
        user32.GetClientRect(wintypes.HWND(hwnd), ctypes.byref(c_rect))
        cur_cw = int(c_rect.right - c_rect.left)
        cur_ch = int(c_rect.bottom - c_rect.top)

    fg_after = foreground_snapshot()
    if fg_after.get("pid") == pid:
        raise RuntimeError("Owned game became foreground during background calibration!")

    return {
        "hwnd": hwnd,
        "client_width": cur_cw,
        "client_height": cur_ch,
        "dwm_donotround": True,
        "foreground_unchanged": (fg_before.get("hwnd") == fg_after.get("hwnd")),
    }


def check_latest_client_logs(
    session_file: str,
    owner: str,
    since_marker: Optional[str] = None,
) -> Dict[str, Any]:
    """Gate 3: Verify 0 new `[UI][error]` and 0 Python `Traceback` since `since_marker`."""
    raw = run_instance_exec(session_file, owner, ["mcdk.py", "call", "get_latest_logs"])
    lines = raw.splitlines()
    if since_marker:
        marker_idx = -1
        for idx, ln in enumerate(lines):
            if since_marker in ln:
                marker_idx = idx
        if marker_idx >= 0:
            lines = lines[marker_idx + 1 :]
    ui_errors = [ln for ln in lines if "[UI][error]" in ln or "[UI][Error]" in ln]
    tracebacks = [ln for ln in lines if "Traceback (most recent call last)" in ln]
    return {
        "since_marker": since_marker,
        "marker_found": (not since_marker) or (len(lines) < len(raw.splitlines())),
        "ui_error_count": len(ui_errors),
        "traceback_count": len(tracebacks),
        "ui_errors_sample": ui_errors[:5],
        "tracebacks_sample": tracebacks[:5],
    }


def capture_background_wgc_png(status: Dict[str, Any], out_path: Path) -> Dict[str, Any]:
    """Gate 4: Capture 1:1 physical-pixel compositor PNG purely in background via WGC."""
    _enable_per_monitor_v2_dpi()
    from _window import _find_game_window, _list_windows_windows, background_guard_state, foreground_snapshot

    if not WGC_EXE.is_file():
        raise FileNotFoundError(f"Missing pinned WGC helper: {WGC_EXE}")
    actual_sha = hashlib.sha256(WGC_EXE.read_bytes()).hexdigest()
    if actual_sha != WGC_SHA256:
        raise RuntimeError(f"WGC helper SHA256 mismatch: {actual_sha}")

    pid = int(status["game_pid"])
    identity = str(status["game_identity"])
    exe_name = Path(status["game_executable"]).name

    guard_before = background_guard_state(pid, exe_name)
    window = _find_game_window(_list_windows_windows(), pid=pid, process_name=exe_name)
    if window is None:
        raise RuntimeError(f"Owned game PID {pid} has no visible window")
    if window.get("minimized"):
        raise RuntimeError("Owned game is minimized; activation/restoration is disabled")
    if not guard_before.get("background_safe") or not guard_before.get("window_noactivate"):
        raise RuntimeError(f"Unsafe background window guard state: {guard_before}")

    out_path.parent.mkdir(parents=True, exist_ok=True)
    if out_path.exists():
        out_path.unlink()

    fg_before = foreground_snapshot()
    proc = subprocess.run(
        [str(WGC_EXE), str(window["hwnd"]), str(pid), identity, str(out_path.resolve())],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=15,
        creationflags=subprocess.CREATE_NO_WINDOW,
    )
    fg_after = foreground_snapshot()
    if proc.returncode != 0:
        raise RuntimeError(f"native_wgc_capture.exe failed ({proc.returncode}): {proc.stderr.strip()}")

    frame = json.loads(proc.stdout)
    if not frame.get("ok"):
        raise RuntimeError(f"WGC frame failed: {frame}")
    if fg_after.get("pid") == pid:
        raise RuntimeError("Owned game became foreground during WGC capture!")

    with Image.open(out_path) as im:
        rgb_im = im.convert("RGB")
        w, h = rgb_im.size
        var = ImageStat.Stat(rgb_im).var
        arr = np.asarray(rgb_im, dtype=np.uint8)
        mean_luma = float(arr.mean())
        magenta_mask = (arr[:, :, 0] >= 240) & (arr[:, :, 1] <= 15) & (arr[:, :, 2] >= 240)
        missing_magenta_pixels = int(magenta_mask.sum())

    if max(var) <= 1.0:
        raise RuntimeError("WGC background capture returned a blank/uniform frame")
    if missing_magenta_pixels > 0:
        raise RuntimeError(
            f"Missing-texture magenta checkerboard detected ({missing_magenta_pixels} pixels) in {out_path}! "
            "Cold-restart the background NetEase 3.11 instance to index newly added PNGs."
        )

    return {
        "capture_method": "windows_graphics_capture_background",
        "ok": True,
        "background_safe": True,
        "window_noactivate": True,
        "foreground_unchanged": (fg_before.get("hwnd") == fg_after.get("hwnd") and fg_before.get("pid") == fg_after.get("pid")),
        "hwnd": window["hwnd"],
        "pid": pid,
        "width": w,
        "height": h,
        "mean_luma": round(mean_luma, 2),
        "missing_magenta_pixels": missing_magenta_pixels,
        "path": str(out_path),
    }


def capture_harness_png(
    harness_url: str,
    width: int,
    height: int,
    out_path: Path,
    wait_ms: int = 1000,
    solid_backdrop_hex: Optional[str] = None,
    eval_js: Optional[str] = None,
) -> Dict[str, Any]:
    """Gate 5: Capture Official `/harness/` at identical `(W, H)` & full query parameters."""
    from playwright.sync_api import sync_playwright

    out_path.parent.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="msedge", headless=True)
        ctx = browser.new_context(viewport={"width": width, "height": height}, device_scale_factor=1)
        page = ctx.new_page()
        page.goto(harness_url, wait_until="networkidle")
        if solid_backdrop_hex:
            page.add_style_tag(
                content=(
                    f"html, body {{ background: {solid_backdrop_hex} !important; background-image: none !important; }} "
                    f"canvas#panorama, .panorama, [data-testid='panorama'] {{ display: none !important; }}"
                )
            )
        if eval_js:
            page.evaluate(eval_js)
        page.wait_for_timeout(wait_ms)
        page.screenshot(path=str(out_path))
        browser.close()
    return {"path": str(out_path), "width": width, "height": height, "url": harness_url}


def _sobel_edges(gray: np.ndarray) -> np.ndarray:
    gx = (
        -gray[:-2, :-2] + gray[:-2, 2:]
        - 2.0 * gray[1:-1, :-2] + 2.0 * gray[1:-1, 2:]
        - gray[2:, :-2] + gray[2:, 2:]
    )
    gy = (
        -gray[:-2, :-2] - 2.0 * gray[:-2, 1:-1] - gray[:-2, 2:]
        + gray[2:, :-2] + 2.0 * gray[2:, 1:-1] + gray[2:, 2:]
    )
    return np.hypot(gx, gy)


def compare_strict_same_res(
    actual_png: Path,
    reference_png: Path,
    diff_out_png: Optional[Path] = None,
) -> Dict[str, Any]:
    """Gate 6: Strict same-resolution 3-Up diff + `exact_tol0_pct` (zero resize/mask/crop/offset)."""
    im_a = Image.open(actual_png).convert("RGB")
    im_b = Image.open(reference_png).convert("RGB")
    if im_a.size != im_b.size:
        raise ValueError(
            f"Strict resolution mismatch (resizing forbidden by AGENTS.md): "
            f"actual={im_a.size} vs reference={im_b.size}"
        )

    a = np.asarray(im_a, dtype=np.float32)
    b = np.asarray(im_b, dtype=np.float32)
    diff = np.abs(a - b)
    max_ch = diff.max(axis=2)
    mae = float(diff.mean())
    rmse = float(math.sqrt(float(((a - b) ** 2).mean())))
    exact_tol0_pct = float((max_ch == 0.0).mean() * 100.0)
    exact_tol2_pct = float((max_ch <= 2.0).mean() * 100.0)
    near_tol12_pct = float((max_ch <= 12.0).mean() * 100.0)

    max_idx = np.unravel_index(int(np.argmax(max_ch)), max_ch.shape)
    my, mx = int(max_idx[0]), int(max_idx[1])
    max_err_val = float(max_ch[my, mx])

    a_flat = a.reshape(-1)
    b_flat = b.reshape(-1)
    a_std = float(a_flat.std())
    b_std = float(b_flat.std())
    pearson_r = float(np.corrcoef(a_flat, b_flat)[0, 1]) if (a_std > 1e-4 and b_std > 1e-4) else 0.0

    ga = a.mean(axis=2)
    gb = b.mean(axis=2)
    ea = _sobel_edges(ga) > 35.0
    eb = _sobel_edges(gb) > 35.0
    tp = int(np.logical_and(ea, eb).sum())
    fp = int(np.logical_and(ea, np.logical_not(eb)).sum())
    fn = int(np.logical_and(np.logical_not(ea), eb).sum())
    edge_f1 = (2.0 * tp / (2.0 * tp + fp + fn)) if (2 * tp + fp + fn) > 0 else 1.0

    if diff_out_png is not None:
        w, h = im_a.size
        amp = np.clip(diff * 4.0, 0, 255).astype(np.uint8)
        canvas = Image.new("RGB", (w * 3, h))
        canvas.paste(im_b, (0, 0))
        canvas.paste(im_a, (w, 0))
        canvas.paste(Image.fromarray(amp, mode="RGB"), (w * 2, 0))
        diff_out_png.parent.mkdir(parents=True, exist_ok=True)
        canvas.save(diff_out_png, format="PNG")

    return {
        "width": im_a.size[0],
        "height": im_a.size[1],
        "mae": round(mae, 3),
        "rmse": round(rmse, 3),
        "pearson_r": round(pearson_r, 4),
        "edge_f1": round(edge_f1, 4),
        "exact_tol0_pct": round(exact_tol0_pct, 2),
        "exact_match_pct_tol2": round(exact_tol2_pct, 2),
        "near_match_pct_tol12": round(near_tol12_pct, 2),
        "max_channel_diff": round(max_err_val, 1),
        "max_diff_coord": {
            "x": mx,
            "y": my,
            "actual_rgb": [int(v) for v in a[my, mx]],
            "ref_rgb": [int(v) for v in b[my, mx]],
        },
        "actual_png": str(actual_png),
        "reference_png": str(reference_png),
        "diff_png": str(diff_out_png) if diff_out_png else None,
    }


def _parse_client_size(raw: str) -> Optional[Tuple[int, int]]:
    if not raw:
        return None
    parts = raw.lower().split("x")
    if len(parts) != 2:
        raise ValueError(f"Expected WxH client size, got {raw!r}")
    return (int(parts[0]), int(parts[1]))


def main() -> int:
    parser = argparse.ArgumentParser(description="7-Gate Pure-Background NetEase 3.11 WGC Pixel Comparator")
    parser.add_argument("--session", required=True)
    parser.add_argument("--owner", default="oreui-v2")
    parser.add_argument("--board", required=True)
    parser.add_argument("--out-dir", type=Path, required=True)
    parser.add_argument("--client-size", default="", help="Optional WxH e.g. 1280x720, 1284x720, 1600x900")
    parser.add_argument("--harness-route", default="")
    parser.add_argument("--harness-entry", default="index.html")
    parser.add_argument("--gui-scale", type=int, default=0, help="0 = auto-lock to exact NetEase integer S")
    parser.add_argument("--input-method", type=int, default=2, choices=(1, 2))
    parser.add_argument("--animations", type=int, default=0, choices=(0, 1))
    parser.add_argument("--in-game", type=int, default=0, choices=(0, 1))
    parser.add_argument("--solid-backdrop", default="#313233", help="Hex backdrop for non-fullscreen parity ('' to disable)")
    parser.add_argument("--harness-eval", default="", help="Optional JS snippet to trigger hover/pressed/modal in Harness")
    parser.add_argument("--strict-logs", action="store_true", help="Fail if any [UI][error] or Traceback is present")
    args = parser.parse_args()

    args.out_dir.mkdir(parents=True, exist_ok=True)
    status = get_instance_status(args.session, args.owner)
    target_sz = _parse_client_size(args.client_size)
    win_cal = calibrate_background_window(status, target_sz)

    backdrop_rgba = None
    if args.solid_backdrop and args.solid_backdrop.startswith("#") and len(args.solid_backdrop) == 7:
        hx = args.solid_backdrop[1:]
        backdrop_rgba = (int(hx[0:2], 16) / 255.0, int(hx[2:4], 16) / 255.0, int(hx[4:6], 16) / 255.0, 1.0)

    marker = f"OREUI_GATE3_{args.board}_{int(time.time() * 1000)}"
    py_code = (
        "import json, sys\n"
        "import mod.client.extraClientApi as clientApi\n"
        "import pyreact\n"
        f"print('[{marker}]')\n"
        "for _k in [k for k in list(sys.modules.keys()) if k == 'oreui' or k.startswith('oreui.') or k.startswith('oreui_showcase.t1_') or k == 'oreui_showcase.boards']:\n"
        "    sys.modules.pop(_k, None)\n"
        "import oreui\n"
        "oreui.configure_pyreact(pyreact)\n"
        "from oreui.core import set_animations_enabled, set_input_mode, set_oracle_mode\n"
        "from oreui_showcase import boards, client_system\n"
        "client_system.build_board = boards.build_board\n"
        "clientApi.HideHudGUI(True)\n"
        f"set_input_mode({int(args.input_method)})\n"
        f"set_animations_enabled({bool(args.animations)!r})\n"
        f"set_oracle_mode(True, {backdrop_rgba!r})\n"
        f"res = client_system.show_board({args.board!r})\n"
        "metrics = client_system.get_screen_metrics()\n"
        "_result = json.dumps({'switch': res, 'metrics': metrics})\n"
    )
    probe_file = args.out_dir / f"_switch_{args.board}.py"
    probe_file.write_text(py_code, encoding="ascii")

    parsed_out: Dict[str, Any] = {}
    raw_out = ""
    deadline = time.time() + 20.0
    while True:
        raw_out = run_instance_exec(args.session, args.owner, ["mcdk.py", "exec", str(probe_file)])
        try:
            parsed_out = json.loads(json.loads(raw_out)) if raw_out.startswith('"') else json.loads(raw_out)
        except Exception:
            parsed_out = {}
        metrics = parsed_out.get("metrics") or {}
        vinfo = metrics.get("view_info")
        size_matched = (
            target_sz is None
            or (vinfo is not None and int(vinfo[0]) == target_sz[0] and int(vinfo[1]) == target_sz[1])
        )
        if metrics.get("safe_size") is not None and size_matched:
            break
        if time.time() >= deadline:
            break
        time.sleep(0.6)
    time.sleep(0.5)

    metrics = parsed_out.get("metrics") or {}
    screen_sz = metrics.get("screen_size") or [0.0, 0.0]
    view_info = metrics.get("view_info") or [win_cal["client_width"], win_cal["client_height"]]
    measured_scale = (float(view_info[0]) / float(screen_sz[0])) if screen_sz[0] > 0 else 2.0
    locked_scale = int(round(measured_scale))
    if abs(measured_scale - locked_scale) > 0.02:
        raise RuntimeError(
            f"Non-integer GUI scale ratio view={view_info} / logical={screen_sz} -> {measured_scale:.4f}! "
            "Use a client width divisible by S (e.g. 1280x720 for 2x, 1284x720 for 3x, 1600x900 for 4x)."
        )
    if args.gui_scale > 0 and locked_scale != args.gui_scale:
        raise RuntimeError(
            f"NetEase live guiScale={locked_scale} (view={view_info}, logical={screen_sz}) != requested --gui-scale={args.gui_scale}!"
        )

    log_audit = check_latest_client_logs(args.session, args.owner, since_marker=marker)
    if args.strict_logs and (log_audit["ui_error_count"] > 0 or log_audit["traceback_count"] > 0):
        raise RuntimeError(f"Gate 3 failed — UI/Python errors in logs: {log_audit}")

    actual_png = args.out_dir / f"{args.board}_{locked_scale}x_im{args.input_method}_netease311.png"
    cap = capture_background_wgc_png(status, actual_png)
    if int(view_info[0]) != cap["width"] or int(view_info[1]) != cap["height"]:
        raise RuntimeError(f"Gate 2 failed — WGC size {(cap['width'], cap['height'])} != GetScreenViewInfo {view_info[:2]}")

    result: Dict[str, Any] = {
        "board": args.board,
        "window_calibration": win_cal,
        "measured_gui_scale": locked_scale,
        "metrics": metrics,
        "log_audit": log_audit,
        "capture": cap,
    }

    if args.harness_route:
        encoded_route = quote(args.harness_route, safe="")
        url = (
            f"{DEFAULT_HARNESS_BASE}/harness/{args.harness_entry}"
            f"?route={encoded_route}&locale=zh_CN&guiScale={locked_scale}"
            f"&inputMethod={args.input_method}&animations={args.animations}&sound=0&inGame={args.in_game}"
        )
        ref_png = args.out_dir / f"{args.board}_{locked_scale}x_im{args.input_method}_harness_ref.png"
        diff_png = args.out_dir / f"{args.board}_{locked_scale}x_im{args.input_method}_diff_3up.png"
        capture_harness_png(
            url,
            cap["width"],
            cap["height"],
            ref_png,
            solid_backdrop_hex=args.solid_backdrop or None,
            eval_js=args.harness_eval or None,
        )
        result["diff"] = compare_strict_same_res(actual_png, ref_png, diff_png)

    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
