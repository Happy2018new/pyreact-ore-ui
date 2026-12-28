#!/usr/bin/env python3
"""
Pre-Step-7 Official hbui Harness Regression Auditor.
Verifies all flagship official Bedrock 1.26.71 routes through `/harness/<entry>.html` after
the Cohtml `*PX` polyfill & native-scrollbar suppression fixes:
  - 0 page_errors
  - 0 visible native browser scrollbars (including open ShadowRoots)
  - All visible MouseScrollbar thumbs have valid proportional height (> 16px when track > 100px)
  - Captures lossless 1280x720 screenshots for direct visual inspection against Step 6 T2 templates.
"""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path
from typing import Any

from playwright.sync_api import sync_playwright

HARNESS_ROUTES = [
    ("01_play_all.png", "index.html", "/play/all"),
    ("02_play_realms.png", "index.html", "/play/realms"),
    ("03_settings_accessibility.png", "index.html", "/oreui-settings/accessibility"),
    ("04_edit_world.png", "index.html", "/edit-world/world-1/general"),
    ("05_storage_worlds.png", "index.html", "/storage/list/worlds"),
    ("06_achievements.png", "index.html", "/achievements"),
    ("07_chest.png", "gameplay-solid.html", "/gameplay/block-actors/chest"),
    ("08_furnace.png", "gameplay-solid.html", "/gameplay/block-actors/furnace"),
    ("09_anvil.png", "gameplay-solid.html", "/gameplay/block-actors/anvil"),
    ("10_loom.png", "gameplay-solid.html", "/gameplay/block-actors/loom"),
    ("11_shulker_box.png", "gameplay-solid.html", "/gameplay/block-actors/shulker-box"),
    ("12_inventory.png", "gameplay-solid.html", "/gameplay/inventory"),
    ("13_ddui_custom_form.png", "gameplay.html", "/gameplay/data-driven?screenId=minecraft:custom_form"),
    ("14_editor_project.png", "editor-project.html", "/editor"),
]


def main() -> int:
    out_dir = Path(
        sys.argv[1]
        if len(sys.argv) > 1
        else r"C:\Users\Happy2018new\.gemini\antigravity\brain\b88543f8-2321-4824-adf0-64c431b59501\scratch\pre_step7\harness_audit"
    )
    out_dir.mkdir(parents=True, exist_ok=True)
    results: list[dict[str, Any]] = []
    t0 = time.time()

    with sync_playwright() as p:
        browser = p.chromium.launch(channel="msedge", headless=True)
        for fname, entry, route in HARNESS_ROUTES:
            context = browser.new_context(viewport={"width": 1280, "height": 720}, device_scale_factor=1)
            page = context.new_page()
            page_errors: list[str] = []
            console_errors: list[str] = []
            page.on("pageerror", lambda err: page_errors.append(str(err)))
            page.on("console", lambda m: console_errors.append(m.text) if m.type == "error" else None)

            url = f"http://127.0.0.1:4173/harness/{entry}?route={route}&locale=zh_CN&guiScale=2&inputMethod=2"
            page.goto(url, wait_until="networkidle", timeout=30000)
            page.wait_for_timeout(1600)

            diag = page.evaluate(
                """() => {
                    let nativeBars = 0;
                    const thumbs = [];
                    function walk(root) {
                        const stack = root instanceof Element ? [root] : Array.from(root.children || []);
                        while (stack.length) {
                            const el = stack.pop();
                            const cs = getComputedStyle(el);
                            if ((cs.overflowY === 'auto' || cs.overflowY === 'scroll') && cs.scrollbarWidth !== 'none') {
                                nativeBars++;
                            }
                            if (el.getAttribute && el.getAttribute('data-testid') === 'mouse-scrollbar') {
                                const r = el.getBoundingClientRect();
                                if (r.height > 100) {
                                    const rail = el.querySelector('.cfdbe0e22ac8e4c12a1f');
                                    const thumb = el.querySelector('.c2111d6c73db18cc62d4');
                                    thumbs.push({
                                        trackH: Math.round(r.height),
                                        thumbH: thumb ? Math.round(thumb.getBoundingClientRect().height) : 0,
                                        railStyle: rail ? rail.getAttribute('style') : null
                                    });
                                }
                            }
                            if (el.shadowRoot) walk(el.shadowRoot);
                            for (let i = 0; i < el.children.length; i++) stack.push(el.children[i]);
                        }
                    }
                    walk(document.body);
                    return { nativeBars, thumbs, htmlLen: document.body.innerHTML.length };
                }"""
            )
            shot = out_dir / fname
            page.screenshot(path=str(shot), animations="disabled")
            context.close()

            results.append(
                {
                    "file": fname,
                    "entry": entry,
                    "route": route,
                    "page_errors": page_errors,
                    "console_errors": console_errors,
                    "native_scrollbars": diag["nativeBars"],
                    "mouse_scrollbar_thumbs": diag["thumbs"],
                    "html_len": diag["htmlLen"],
                }
            )
        browser.close()

    report = {
        "total_routes": len(results),
        "total_page_errors": sum(len(r["page_errors"]) for r in results),
        "total_native_scrollbars": sum(r["native_scrollbars"] for r in results),
        "collapsed_thumbs": [
            r["file"]
            for r in results
            for t in r["mouse_scrollbar_thumbs"]
            if t["trackH"] > 100 and t["thumbH"] <= 16
        ],
        "elapsed_sec": round(time.time() - t0, 2),
        "routes": results,
    }
    report_path = out_dir / "harness_regression_report.json"
    report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(
        json.dumps(
            {
                "total_routes": report["total_routes"],
                "total_page_errors": report["total_page_errors"],
                "total_native_scrollbars": report["total_native_scrollbars"],
                "collapsed_thumbs": report["collapsed_thumbs"],
                "elapsed_sec": report["elapsed_sec"],
                "report": str(report_path),
            },
            ensure_ascii=False,
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
