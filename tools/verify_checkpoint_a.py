"""Capture Checkpoint A pages in an owned background client and a headless official Harness."""
from __future__ import annotations

import argparse
import json
import os
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import urlencode

from playwright.sync_api import sync_playwright

from checkpoint_a_cases import checkpoint_cases
from verify_typography import DOM_TEXT, HIDE_GLYPHS, RESTORE_GLYPHS, glyph_pixels, typography_audit
from verify_pyreact_pixel import (
    DEFAULT_HARNESS_BASE, audit_logs, calibrate_background_window, capture_background_wgc_png,
    compare_strict_same_res, finish_report, get_instance_status, harness_state, validate_metrics,
)
from mcdk import Client, MCDKError, return_value

# Import one revision per batch. Each scene gets a fresh navigator root.
LOAD_BOARDS = """
import sys
import pyreact
import mod.client.extraClientApi as clientApi
for name in list(sys.modules):
    if name == 'oreui' or name.startswith('oreui.') or name == 'oreui_showcase.boards':
        sys.modules.pop(name, None)
import oreui
oreui.configure_pyreact(pyreact)
import oreui_showcase.boards as boards
from oreui_showcase import client_system
client_system.build_board = boards.build_board
from oreui.templates import settings_screen, worlds_edit
from oreui.core import set_animations_enabled, set_oracle_mode
clientApi.HideHudGUI(True)
set_animations_enabled(False)
set_oracle_mode(False)
_result = True
"""
READ_SCREEN = """
import pyreact.host as ph
from oreui_showcase import client_system
from oreui.core.input_mode import get_input_mode
host=ph._ACTIVE_HOST[0]
stack=[host._root_fiber]
pages=[]
inactive_pages=[]
nodes=[]
scroll_paths=[]
while stack:
    fiber=stack.pop()
    path=fiber.native_path
    if path:
        name=path.rsplit('/',1)[-1]
        if name.startswith('ore_cached_page_'):
            if not host.GetBaseUIControl(path).GetVisible():
                inactive_pages.append(path)
                continue
            pages.append(path)
        if name.startswith('sv_'):
            root=host.GetBaseUIControl(path)
            scroll=root.asScrollView()
            content_path=scroll.GetScrollViewContentPath()
            scroll_paths.append(content_path)
            content=host.GetBaseUIControl(content_path)
            nodes.append([name,scroll.GetScrollViewPos(),root.GetGlobalPosition(),content.GetGlobalPosition(),content.GetSize()])
    stack.extend(fiber.child_fibers or [])
_result={'metrics':client_system.get_screen_metrics(),'pages':pages,'inactive_pages':inactive_pages,
         'scrolls':nodes,'scroll_paths':scroll_paths,'mode':get_input_mode()}
"""


def execute(client, source):
    return return_value(client.call("execute_code", {"code": source, "direct_return": True, "is_client": True}))


def game_capture(client, status, case, folder):
    window = calibrate_background_window(status, case["size"])
    marker = f"OREUI_{case['case']}_{time.time_ns()}"
    switch = execute(client, f"""
from oreui.core import set_input_mode
from oreui_showcase import client_system
print('[{marker}]')
set_input_mode({case["mode"]})
_result = client_system.show_board({case["board"]!r}, {case["props"]!r})
""")
    if not switch.get("ok") or switch.get("board_id") != case["board"]:
        raise RuntimeError(f"Switch failed: {switch}")
    time.sleep(0.5)
    native = execute(client, READ_SCREEN)
    metrics = native["metrics"]
    scale = validate_metrics(metrics, case["board"], case["size"], case["scale"])
    expected = "/ore_cached_page_" + case["tab"].replace("-", "_") + "__"
    branch = "/scroll_touch/" if case["mode"] == 1 else "/scroll_mouse/"
    pages = native["pages"]
    in_scroll = any(branch in path and (path.startswith(pages[0] + "/") or pages[0].startswith(path + "/"))
                    for path in native["scroll_paths"]) if pages else False
    if len(pages) != 1 or expected not in pages[0] or not in_scroll or native["mode"] != case["mode"]:
        raise RuntimeError(f"Wrong native page or input branch: {native}")
    cap = capture_background_wgc_png(status, folder / "netease311.png")
    if (cap["width"], cap["height"]) != case["size"]:
        raise RuntimeError(f"Unexpected WGC resolution: {cap}")
    try:
        native["labels"] = execute(client, HIDE_GLYPHS)
        time.sleep(0.15)
        base = capture_background_wgc_png(status, folder / "native_base.png")
    finally:
        execute(client, RESTORE_GLYPHS)
    logs = audit_logs(json.dumps(client.call("get_latest_logs", {})), marker)
    failures = []
    if not native["scrolls"] or any(s[1] != 0 or s[2][1] != s[3][1] for s in native["scrolls"]):
        failures.append("initial scroll offset")
    return {
        "window_calibration": window, "native": native, "measured_gui_scale": scale,
        "capture": cap, "base_capture": base, "log_audit": logs, "failures": failures,
    }


HIDE_WEB_GLYPHS = """new MutationObserver((changes, observer) => {
    if (!document.head) return;
    const style = document.createElement('style');
    style.id = 'ore-audit-no-glyphs';
    style.textContent = '* {-webkit-text-fill-color: transparent !important; text-shadow: none !important}';
    document.head.append(style);
    observer.disconnect();
}).observe(document, {childList:true, subtree:true})"""


def web_capture(page, case, folder):
    width, height = case["size"]
    params = urlencode({
        "route": case["route"], "locale": "zh_CN", "guiScale": case["scale"],
        "inputMethod": case["mode"], "animations": 0, "sound": 0, "inGame": int(case["props"].get("inGame", False)),
    })
    url = f"{DEFAULT_HARNESS_BASE}/harness/index.html?{params}"
    # Inserting CSS after paint invalidates only some compositor tiles. The
    # second page uses identical settings with glyph paint disabled from load.
    base_page = page.context.browser.new_page(device_scale_factor=1)
    try:
        base_page.add_init_script(HIDE_WEB_GLYPHS)
        for target in (page, base_page):
            target.set_viewport_size({"width": width, "height": height})
            target.goto(url, wait_until="domcontentloaded")
        for target in (page, base_page):
            target.wait_for_load_state("networkidle")
            target.wait_for_selector('[data-testid="scroll-view"]', timeout=6000)
            target.evaluate("document.fonts.ready")
        return capture_web_pair(page, base_page, folder, url)
    finally:
        base_page.close()


def capture_web_pair(page, base_page, folder, url):
    state = harness_state(page, url)
    geometry = """() => Array.from(document.querySelectorAll('[data-testid]'), el => {
        const r = el.getBoundingClientRect();
        return [el.dataset.testid, r.x, r.y, r.width, r.height, el.scrollTop, el.scrollHeight];
    })"""
    boxes = page.evaluate(geometry)
    path = folder / "harness.png"
    page.screenshot(path=str(path))
    text_probe = page.evaluate(DOM_TEXT)
    if not base_page.locator("#ore-audit-no-glyphs").count():
        raise RuntimeError("Missing glyph paint suppression")
    # The focus sentinel can appear between the two independently mounted
    # pages while portals settle.  Paint and all visible geometry still match.
    def stable_boxes(values):
        # It has no painted content and does not affect visible layout.
        return sorted(box for box in values if box[0] != "empty-focusable")
    if text_probe != base_page.evaluate(DOM_TEXT) or stable_boxes(boxes) != stable_boxes(base_page.evaluate(geometry)):
        raise RuntimeError("Layout changed between web captures")
    base_page.screenshot(path=str(folder / "web_base.png"))
    return {"state": state, "url": url, "path": str(path), "boxes": boxes, "labels": text_probe}


def run_case(client, status, page, executor, case, folder):
    folder.mkdir(exist_ok=True)
    report = folder / "report.json"
    result = {"request": case, "origin": {"client": [0, 0], "web": [0, 0]}}
    pending = executor.submit(game_capture, client, status, case, folder)
    try:
        result["harness"] = web_capture(page, case, folder)
    except Exception as exc:
        result["web_error"] = str(exc)
    try:
        result.update(pending.result())
        if "web_error" in result:
            raise RuntimeError(result["web_error"])
        result["diff"] = compare_strict_same_res(folder / "netease311.png", folder / "harness.png", folder / "3up.png")
        result["non_text"] = compare_strict_same_res(folder / "native_base.png", folder / "web_base.png")
        result["origin"]["native"] = result["native"]["metrics"]["view_info"][2:4]
        result["typography"] = typography_audit(
            result["native"]["labels"], result["harness"]["labels"], case["scale"],
            glyph_pixels(folder / "netease311.png", folder / "native_base.png"),
            glyph_pixels(folder / "harness.png", folder / "web_base.png"),
        )
        finish_report(result, report, verbose=False)
    except Exception as exc:
        if isinstance(exc, MCDKError) and str(exc).startswith("execute_code returned no value"):
            result["retryable_ipc_error"] = True
        result["status"] = "failed"
        result["failures"] = [str(exc)]
        report.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    return {"case": case["case"], "status": result["status"], "failures": result["failures"],
            "retryable_ipc_error": result.get("retryable_ipc_error", False),
            "pixels": result.get("diff", {}).get("different_pixels"),
            "non_text": result.get("non_text", {}).get("different_pixels"),
            "typography": result.get("typography", {}).get("status")}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--session", required=True)
    parser.add_argument("--owner", required=True)
    parser.add_argument("--out-dir", type=Path, required=True)
    parser.add_argument("--case", action="append", help="Run a named diagnostic subset")
    args = parser.parse_args()
    planned = list(checkpoint_cases())
    ids = {c["case"] for c in planned}
    if len(ids) != 246 or len(planned) != 246:
        raise ValueError("Incomplete or duplicate Checkpoint A cases")
    if args.case and (set(args.case) - ids or len(args.case) != len(set(args.case))):
        parser.error("Unknown or repeated case")
    args.out_dir.mkdir(parents=True, exist_ok=True)
    status = get_instance_status(args.session, args.owner)
    os.environ.update(MCDEV_SESSION_FILE=status["session_file"], MCDEV_OWNER=args.owner, MCDEV_MCP_URL=status["mcp_url"])
    results = []
    started = time.monotonic()
    with Client(timeout=30) as client, sync_playwright() as p, ThreadPoolExecutor(max_workers=1) as executor:
        execute(client, LOAD_BOARDS)
        browser = p.chromium.launch(channel="msedge", headless=True)
        page = browser.new_page(device_scale_factor=1)
        for case in planned:
            if args.case and case["case"] not in args.case:
                continue
            folder = args.out_dir / case["case"]
            row = run_case(client, status, page, executor, case, folder)
            # A lost reply may follow a successful mutation. Recreate the scene
            # and capture both frame pairs instead of replaying HIDE_GLYPHS.
            for attempt in range(1, 3):
                if not row["retryable_ipc_error"]:
                    break
                (folder / "report.json").replace(folder / f"ipc_attempt_{attempt}.json")
                time.sleep(0.5 * attempt)
                row = run_case(client, status, page, executor, case, folder)
                row["retries"] = attempt
            results.append(row)
            print(len(results), round(time.monotonic() - started, 1), row, flush=True)
            summary = {"expected": args.case or sorted(ids), "results": results}
            (args.out_dir / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
        browser.close()
    return int(any(row["status"] != "pixel_pass" for row in results))


if __name__ == "__main__":
    raise SystemExit(main())
