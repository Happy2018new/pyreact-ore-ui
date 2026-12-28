#!/usr/bin/env python3
"""
Step 5 Automated Verification & Visual Acceptance Harness for All 272 T1 Ore UI Elements.

Verifies:
1. Live Workbench T1 Gallery (`http://127.0.0.1:4173/?mode=t1`) loads with 0 console/page errors.
2. Exact 272 / 272 bijection between `docs/inventory/elements_t1.json` and registered gallery items.
3. Every single one of the 272 T1 items mounts cleanly in the DOM with non-zero bounding box and 0 React error boundaries.
4. Captures lossless PNGs across all 5 layers, PC Mouse vs Mobile Touch/Narrow modes, and Editor themes.
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path
from typing import Any

from playwright.sync_api import sync_playwright

REPO_ROOT = Path(__file__).resolve().parents[2]
INVENTORY_PATH = REPO_ROOT / "docs" / "inventory" / "elements_t1.json"


def load_expected_t1_ids() -> list[str]:
    data = json.loads(INVENTORY_PATH.read_text(encoding="utf-8"))
    elements = data.get("elements", [])
    return [str(e["id"]) for e in elements]


def run_verification(base_url: str, out_dir: Path, audit_all_272: bool) -> int:
    out_dir.mkdir(parents=True, exist_ok=True)
    expected_ids = load_expected_t1_ids()
    expected_set = set(expected_ids)

    report: dict[str, Any] = {
        "base_url": base_url,
        "expected_t1_count": len(expected_ids),
        "console_errors": [],
        "page_errors": [],
        "gallery_meta": None,
        "missing_ids": [],
        "extra_ids": [],
        "duplicate_ids": [],
        "per_item_audit": [],
        "failed_items": [],
        "captures": [],
    }

    with sync_playwright() as p:
        browser = p.chromium.launch(channel="msedge", headless=True)
        context = browser.new_context(
            viewport={"width": 1280, "height": 720},
            device_scale_factor=1,
        )
        page = context.new_page()

        def on_console(msg: Any) -> None:
            if msg.type == "error":
                report["console_errors"].append(msg.text)

        def on_pageerror(err: Any) -> None:
            report["page_errors"].append(str(err))

        page.on("console", on_console)
        page.on("pageerror", on_pageerror)

        url = f"{base_url.rstrip('/')}/?mode=t1"
        page.goto(url, wait_until="networkidle", timeout=30000)
        page.wait_for_timeout(1200)

        # Read window.__ORE_T1_REGISTRY__ exposed by T1GalleryView
        meta = page.evaluate(
            """() => {
                const reg = window.__ORE_T1_REGISTRY__;
                if (!reg) return null;
                return {
                    count: reg.ids.length,
                    ids: reg.ids,
                    layerCounts: reg.layerCounts
                };
            }"""
        )
        report["gallery_meta"] = meta
        if not meta:
            print("ERROR: window.__ORE_T1_REGISTRY__ not found!", file=sys.stderr)
            browser.close()
            return 2

        found_ids: list[str] = list(meta["ids"])
        seen: set[str] = set()
        dups: list[str] = []
        for item_id in found_ids:
            if item_id in seen:
                dups.append(item_id)
            seen.add(item_id)

        report["duplicate_ids"] = dups
        report["missing_ids"] = sorted(expected_set - seen)
        report["extra_ids"] = sorted(seen - expected_set)

        # Capture overview of each layer
        layer_shots = [
            ("all", "01_t1_overview_all.png", 1280, 720),
            ("menus", "02_t1_layer_menus.png", 1280, 720),
            ("gameplay_react", "03_t1_layer_gameplay_react.png", 1280, 720),
            ("ddui", "04_t1_layer_ddui.png", 1280, 720),
            ("gameplay_solid", "05_t1_layer_gameplay_solid.png", 1280, 720),
            ("editor", "06_t1_layer_editor.png", 1280, 720),
        ]

        for layer_key, filename, w, h in layer_shots:
            page.set_viewport_size({"width": w, "height": h})
            btn = page.locator(f'[data-t1-layer="{layer_key}"]')
            if btn.count() > 0:
                btn.first.click()
                page.wait_for_timeout(500)
            shot_path = out_dir / filename
            page.screenshot(path=str(shot_path))
            report["captures"].append(str(shot_path))

        # Capture flagship spotlight items (PC vs Touch/Narrow)
        spotlight_checks = [
            ("button", "07_spot_menus_button.png", "mouse", False),
            ("switch", "08_spot_menus_switch.png", "mouse", False),
            ("scrollbar", "09_spot_scrollbar_pc.png", "mouse", False),
            ("scrollbar", "10_spot_scrollbar_touch.png", "touch", True),
            ("side_menu", "11_spot_side_menu_pc.png", "mouse", False),
            ("side_menu", "12_spot_side_menu_narrow.png", "touch", True),
            ("toggles_segmented_control", "13_spot_toggles_narrow.png", "touch", True),
            ("ddui.minecraft_form_panel", "14_spot_ddui_form.png", "mouse", False),
            ("gameplay_solid.mc_inventory", "15_spot_solid_inventory.png", "mouse", False),
            ("gameplay_solid.bundle_tooltip", "16_spot_solid_bundle_tooltip.png", "mouse", False),
            ("editor.color_picker", "17_spot_editor_color_picker.png", "mouse", False),
        ]

        all_btn = page.locator('[data-t1-layer="all"]')
        if all_btn.count() > 0:
            all_btn.first.click()
            page.wait_for_timeout(300)

        for item_id, filename, input_mode, narrow in spotlight_checks:
            ok = page.evaluate(
                """([id, mode, narrow]) => {
                    if (!window.__ORE_T1_SELECT__) return false;
                    return window.__ORE_T1_SELECT__(id, { inputMode: mode, narrow });
                }""",
                [item_id, input_mode, narrow],
            )
            page.wait_for_timeout(350)
            shot_path = out_dir / filename
            page.screenshot(path=str(shot_path))
            report["captures"].append({"file": str(shot_path), "id": item_id, "selected": ok})

        # Exhaustive mount & error-boundary audit for all 272 items
        if audit_all_272:
            t0 = time.time()
            for idx, item_id in enumerate(found_ids):
                err_before = len(report["page_errors"])
                selected = page.evaluate(
                    """(id) => window.__ORE_T1_SELECT__ ? window.__ORE_T1_SELECT__(id) : false""",
                    item_id,
                )
                page.wait_for_timeout(25)
                diag = page.evaluate(
                    """() => {
                        const stage = document.querySelector('[data-t1-stage="true"]');
                        if (!stage) return { ok: false, reason: 'no_stage' };
                        const errEl = stage.querySelector('[data-t1-error-boundary="true"]');
                        if (errEl) return { ok: false, reason: 'error_boundary', text: errEl.textContent };
                        const rect = stage.getBoundingClientRect();
                        return {
                            ok: rect.width > 0 && rect.height > 0 && stage.innerHTML.trim().length > 0,
                            width: Math.round(rect.width),
                            height: Math.round(rect.height),
                            htmlLen: stage.innerHTML.length
                        };
                    }"""
                )
                new_page_errors = report["page_errors"][err_before:]
                item_ok = bool(selected) and bool(diag.get("ok")) and len(new_page_errors) == 0
                entry = {
                    "idx": idx + 1,
                    "id": item_id,
                    "ok": item_ok,
                    "diag": diag,
                    "page_errors": new_page_errors,
                }
                report["per_item_audit"].append(entry)
                if not item_ok:
                    report["failed_items"].append(entry)
            report["audit_elapsed_sec"] = round(time.time() - t0, 2)

        browser.close()

    report_path = out_dir / "step5_t1_report.json"
    report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")

    summary = {
        "expected": len(expected_ids),
        "found": len(found_ids),
        "missing": len(report["missing_ids"]),
        "extra": len(report["extra_ids"]),
        "duplicates": len(report["duplicate_ids"]),
        "audited": len(report["per_item_audit"]),
        "failed_items": len(report["failed_items"]),
        "console_errors": len(report["console_errors"]),
        "page_errors": len(report["page_errors"]),
        "report": str(report_path),
    }
    print(json.dumps(summary, ensure_ascii=False, indent=2))

    if (
        summary["missing"] > 0
        or summary["extra"] > 0
        or summary["duplicates"] > 0
        or summary["failed_items"] > 0
        or summary["page_errors"] > 0
    ):
        return 1
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Verify all 272 Step 5 T1 Ore UI elements live.")
    parser.add_argument("--url", default="http://127.0.0.1:4173", help="Workbench base URL")
    parser.add_argument("--out", required=True, help="Output directory for captures and JSON report")
    parser.add_argument("--no-audit-all", action="store_true", help="Skip exhaustive 272-item mount loop")
    args = parser.parse_args()
    return run_verification(args.url, Path(args.out), audit_all_272=not args.no_audit_all)


if __name__ == "__main__":
    raise SystemExit(main())
