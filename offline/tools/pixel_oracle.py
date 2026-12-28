"""Headless browser pixel-perfect oracle & 0-tolerance RGBA diff verifier.

Captures lossless PNG screenshots from:
  1) Official Bedrock 1.26.71 hbui Harness (/harness/<entry>.html?route=...)
  2) Clean Standalone Ore UI Framework & T1/T2 Galleries
and computes exact pixel-by-pixel RGBA equality (zero tolerance, no silent resizing).
"""
import argparse
import json
from pathlib import Path
import numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright


def capture_url(url: str, output_png: Path, width: int, height: int, wait_ms: int = 1200,
                selector: str = None, browser_channel: str = "msedge"):
    output_png.parent.mkdir(parents=True, exist_ok=True)
    console_errors = []
    page_errors = []
    with sync_playwright() as p:
        launch_kwargs = {"headless": True, "args": ["--disable-gpu-vsync", "--font-render-hinting=none"]}
        try:
            browser = p.chromium.launch(channel=browser_channel, **launch_kwargs)
        except Exception:
            browser = p.chromium.launch(**launch_kwargs)
        context = browser.new_context(viewport={"width": width, "height": height}, device_scale_factor=1)
        page = context.new_page()
        page.on("console", lambda msg: console_errors.append(msg.text) if msg.type == "error" else None)
        page.on("pageerror", lambda err: page_errors.append(str(err)))
        page.goto(url, wait_until="networkidle", timeout=30000)
        page.evaluate("document.fonts && document.fonts.ready")
        page.wait_for_timeout(wait_ms)
        if selector:
            page.locator(selector).first.screenshot(path=str(output_png), animations="disabled")
        else:
            page.screenshot(path=str(output_png), animations="disabled")
        title = page.title()
        root_html_len = page.evaluate("document.getElementById('root') ? document.getElementById('root').innerHTML.length : document.body.innerHTML.length")
        browser.close()
    return {
        "url": url,
        "output": str(output_png),
        "viewport": [width, height],
        "title": title,
        "root_html_len": root_html_len,
        "console_errors": console_errors,
        "page_errors": page_errors,
    }


def compare_pngs(ref_png: Path, actual_png: Path, diff_out: Path = None) -> dict:
    ref = Image.open(ref_png).convert("RGBA")
    act = Image.open(actual_png).convert("RGBA")
    if ref.size != act.size:
        return {
            "pass": False,
            "reason": "dimension_mismatch",
            "ref_size": list(ref.size),
            "actual_size": list(act.size),
        }
    a = np.asarray(ref, dtype=np.int16)
    b = np.asarray(act, dtype=np.int16)
    delta = np.abs(a - b)
    diff_mask = np.any(delta > 0, axis=2)
    diff_pixels = int(np.count_nonzero(diff_mask))
    total_pixels = int(diff_mask.size)
    max_channel_err = int(delta.max()) if total_pixels else 0
    mean_abs_err = float(delta.mean()) if total_pixels else 0.0

    if diff_out is not None:
        diff_out.parent.mkdir(parents=True, exist_ok=True)
        vis = np.asarray(ref, dtype=np.uint8).copy()
        vis[~diff_mask] = (vis[~diff_mask] * 0.25).astype(np.uint8)
        vis[diff_mask] = np.array([255, 0, 128, 255], dtype=np.uint8)
        Image.fromarray(vis, mode="RGBA").save(diff_out)

    return {
        "pass": diff_pixels == 0,
        "size": list(ref.size),
        "total_pixels": total_pixels,
        "diff_pixels": diff_pixels,
        "diff_fraction": diff_pixels / total_pixels if total_pixels else 0.0,
        "max_channel_err": max_channel_err,
        "mean_abs_err": mean_abs_err,
        "diff_image": str(diff_out) if diff_out else None,
    }


def main():
    parser = argparse.ArgumentParser(description="Ore UI Pixel-Perfect Oracle & Diff Tool")
    sub = parser.add_subparsers(dest="cmd", required=True)

    cap = sub.add_parser("capture")
    cap.add_argument("--url", required=True)
    cap.add_argument("--output", type=Path, required=True)
    cap.add_argument("--width", type=int, default=1280)
    cap.add_argument("--height", type=int, default=720)
    cap.add_argument("--wait-ms", type=int, default=1200)
    cap.add_argument("--selector", default=None)

    cmp_p = sub.add_parser("compare")
    cmp_p.add_argument("--ref", type=Path, required=True)
    cmp_p.add_argument("--actual", type=Path, required=True)
    cmp_p.add_argument("--diff-out", type=Path, default=None)

    args = parser.parse_args()
    if args.cmd == "capture":
        res = capture_url(args.url, args.output, args.width, args.height, args.wait_ms, args.selector)
        print(json.dumps(res, indent=2, ensure_ascii=False))
    elif args.cmd == "compare":
        res = compare_pngs(args.ref, args.actual, args.diff_out)
        print(json.dumps(res, indent=2, ensure_ascii=False))
        raise SystemExit(0 if res["pass"] else 1)


if __name__ == "__main__":
    main()
