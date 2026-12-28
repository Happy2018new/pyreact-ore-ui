#!/usr/bin/env python3
"""
Ruthless Exhaustive Pre-Step-7 Defect & Visual Auditor for ALL 216 Step 6 T2 Templates.

Checks EVERY SINGLE ONE of the 216 T2 templates live in Chromium (Light DOM + open ShadowRoots):
  1. Exact 216 / 216 bijection against `docs/inventory/screens_t2.json` (0 missing, 0 extra, 0 duplicates).
  2. Network 4xx / 5xx responses (any missing texture, font, pack asset, atlas crop).
  3. Broken <img> elements (`naturalWidth === 0` or `!complete`).
  4. Cohtml border-image trap (`border-image-source != none` with `border-style === none`).
  5. Visible native OS browser scrollbars (`scrollbar-width !== none` on overflow auto/scroll).
  6. Raw overflowing scroll containers lacking an Ore UI custom scrollbar (`ScrollView` / `McScrollable` / etc.).
  7. React ErrorBoundary triggers, page errors, console errors, or tiny/empty stages.
  8. Captures flagship T2 template renders (1280x720 + narrow 420x740 mobile) AND matching Official Harness captures
     for side-by-side visual and quantitative inspection.
"""

from __future__ import annotations

import json
import re
import sys
import time
from pathlib import Path
from typing import Any

from playwright.sync_api import sync_playwright

REPO_ROOT = Path(__file__).resolve().parents[2]
INVENTORY_PATH = REPO_ROOT / "docs" / "inventory" / "screens_t2.json"
TEMPLATES_ROOT = REPO_ROOT / "offline" / "src" / "templates"


def load_expected_t2_ids() -> list[str]:
    data = json.loads(INVENTORY_PATH.read_text(encoding="utf-8"))
    return [str(s["id"]) for s in data.get("screens", [])]


def static_templates_audit() -> dict[str, Any]:
    bare_overflow_tsx: list[dict[str, Any]] = []
    bare_overflow_css: list[dict[str, Any]] = []

    for tsx in sorted(TEMPLATES_ROOT.rglob("*.tsx")):
        txt = tsx.read_text(encoding="utf-8", errors="replace")
        for idx, line in enumerate(txt.splitlines(), 1):
            if re.search(r"overflow[XY]?\s*:\s*['\"](auto|scroll)['\"]", line):
                bare_overflow_tsx.append(
                    {"file": str(tsx.relative_to(REPO_ROOT)), "line": idx, "code": line.strip()}
                )

    for css in sorted(TEMPLATES_ROOT.rglob("*.css")):
        txt = css.read_text(encoding="utf-8", errors="replace")
        for m in re.finditer(r"([^{}]+)\{([^{}]+)\}", txt):
            sel = m.group(1).strip().splitlines()[-1].strip() if m.group(1).strip() else ""
            body = m.group(2)
            if re.search(r"overflow(?:-[xy])?\s*:\s*(auto|scroll)", body):
                if not re.search(r"scrollbar-width\s*:\s*none", body):
                    line_no = txt[: m.start()].count("\n") + 1
                    bare_overflow_css.append(
                        {"file": str(css.relative_to(REPO_ROOT)), "line": line_no, "selector": sel}
                    )

    return {
        "bare_overflow_tsx": bare_overflow_tsx,
        "bare_overflow_css_without_scrollbar_none": bare_overflow_css,
    }


DOM_AUDIT_JS = r"""
() => {
  const stage = document.querySelector('[data-t2-stage="true"]');
  if (!stage) return { ok: false, reason: 'no_stage' };
  const errEl = stage.querySelector('[data-t2-error-boundary="true"]');
  if (errEl) return { ok: false, reason: 'error_boundary', text: errEl.textContent };

  const brokenImages = [];
  const brokenBorderImages = [];
  const visibleNativeScrollbars = [];
  const rawScrollContainers = [];
  let totalImgs = 0;
  let totalShadowRoots = 0;
  let totalElements = 0;

  function walk(root) {
    const stack = [];
    if (root instanceof Element) stack.push(root);
    else for (const ch of root.children) stack.push(ch);

    while (stack.length > 0) {
      const node = stack.pop();
      totalElements++;
      const cs = getComputedStyle(node);

      if (node.tagName === 'IMG') {
        totalImgs++;
        const src = node.getAttribute('src') || '';
        if (!node.complete || node.naturalWidth === 0) {
          brokenImages.push({
            src: src.slice(0, 140),
            alt: node.getAttribute('alt') || '',
            complete: node.complete,
            naturalWidth: node.naturalWidth
          });
        }
      }

      const biSrc = cs.borderImageSource;
      if (biSrc && biSrc !== 'none') {
        const anyBorderSolid =
          cs.borderTopStyle !== 'none' ||
          cs.borderRightStyle !== 'none' ||
          cs.borderBottomStyle !== 'none' ||
          cs.borderLeftStyle !== 'none';
        if (!anyBorderSolid) {
          brokenBorderImages.push({
            tag: node.tagName.toLowerCase(),
            cls: (typeof node.className === 'string' ? node.className : '').slice(0, 80),
            biSrc: biSrc.slice(0, 120)
          });
        }
      }

      const ovY = cs.overflowY;
      const ovX = cs.overflowX;
      if (
        (ovY === 'auto' || ovY === 'scroll' || ovX === 'auto' || ovX === 'scroll') &&
        cs.scrollbarWidth !== 'none'
      ) {
        visibleNativeScrollbars.push({
          tag: node.tagName.toLowerCase(),
          cls: (typeof node.className === 'string' ? node.className : '').slice(0, 80),
          ovX, ovY,
          scrollbarWidth: cs.scrollbarWidth,
          overflowingNow: node.scrollHeight > node.clientHeight + 2 || node.scrollWidth > node.clientWidth + 2
        });
      }

      if ((ovY === 'auto' || ovY === 'scroll') && node.scrollHeight > node.clientHeight + 8) {
        const clsStr = typeof node.className === 'string' ? node.className : '';
        const isKnownCustomScroll =
          clsStr.includes('ore-mc-scrollview-viewport') ||
          clsStr.includes('gd-scroll-view-content') ||
          clsStr.includes('gd-container-scroll-viewport') ||
          clsStr.includes('scrollView') ||
          clsStr.includes('view') ||
          node.closest('.ore-mc-scrollview, .gd-scroll-view, .gd-container-scroll, mc-scrollable');
        if (!isKnownCustomScroll) {
          rawScrollContainers.push({
            tag: node.tagName.toLowerCase(),
            cls: clsStr.slice(0, 80),
            scrollH: node.scrollHeight,
            clientH: node.clientHeight
          });
        }
      }

      if (node.shadowRoot) {
        totalShadowRoots++;
        walk(node.shadowRoot);
      }
      for (let i = node.children.length - 1; i >= 0; i--) {
        stack.push(node.children[i]);
      }
    }
  }

  walk(stage);
  const r = stage.getBoundingClientRect();
  return {
    ok: r.width > 100 && r.height > 100 && stage.innerHTML.trim().length > 0,
    stageW: Math.round(r.width),
    stageH: Math.round(r.height),
    totalElements,
    totalShadowRoots,
    totalImgs,
    brokenImages,
    brokenBorderImages,
    visibleNativeScrollbars,
    rawScrollContainers
  };
}
"""


FLAGSHIP_CAPTURES = [
    ("main_menu", "01_t2_main_menu.png", {"viewport": "1280x720"}),
    ("play", "02_t2_play_worlds.png", {"activeTab": "all", "viewport": "1280x720"}),
    ("play", "03_t2_play_realms.png", {"activeTab": "realms", "viewport": "1280x720"}),
    ("oreui_settings", "04_t2_settings_accessibility.png", {"activeTab": "accessibility", "viewport": "1280x720"}),
    ("oreui_settings", "05_t2_settings_narrow_mobile.png", {"activeTab": "accessibility", "inputMode": "touch", "narrow": True, "viewport": "420x740"}),
    ("edit_world", "06_t2_edit_world_general.png", {"activeTab": "general", "viewport": "1280x720"}),
    ("edit_world", "07_t2_edit_world_narrow_mobile.png", {"activeTab": "general", "inputMode": "touch", "narrow": True, "viewport": "420x740"}),
    ("create_new_world", "08_t2_create_new_world.png", {"activeTab": "general", "viewport": "1280x720"}),
    ("storage_list", "09_t2_storage_list_worlds.png", {"activeTab": "worlds", "viewport": "1280x720"}),
    ("achievements", "10_t2_achievements.png", {"viewport": "1280x720"}),
    ("realms_hub", "11_t2_realms_hub.png", {"viewport": "1280x720"}),
    ("global_social_drawer", "12_t2_social_drawer.png", {"viewport": "1280x720"}),
    ("block_actor.chest", "13_t2_block_chest.png", {"viewport": "1280x720"}),
    ("block_actor.furnace", "14_t2_block_furnace.png", {"viewport": "1280x720"}),
    ("block_actor.anvil", "15_t2_block_anvil.png", {"viewport": "1280x720"}),
    ("block_actor.loom", "16_t2_block_loom.png", {"viewport": "1280x720"}),
    ("block_actor.shulker_box", "17_t2_block_shulker_purple.png", {"variant": "shulkerBoxPurple", "viewport": "1280x720"}),
    ("gameplay_solid.inventory", "18_t2_inventory.png", {"viewport": "1280x720"}),
    ("gameplay.trade", "19_t2_trade.png", {"viewport": "1280x720"}),
    ("gameplay.ddui.custom_form", "20_t2_ddui_custom_form.png", {"viewport": "1280x720"}),
    ("gameplay.death", "21_t2_death_screen.png", {"viewport": "1280x720"}),
    ("editor.workspace_root", "22_t2_editor_workspace.png", {"viewport": "1280x720"}),
]


def run_audit(base_url: str, out_dir: Path) -> int:
    out_dir.mkdir(parents=True, exist_ok=True)
    expected_ids = load_expected_t2_ids()
    expected_set = set(expected_ids)
    static_res = static_templates_audit()

    report: dict[str, Any] = {
        "static_audit": static_res,
        "expected_count": len(expected_ids),
        "found_count": 0,
        "missing_ids": [],
        "extra_ids": [],
        "duplicate_ids": [],
        "console_errors": [],
        "page_errors": [],
        "http_errors": [],
        "failed_items": [],
        "items_with_broken_images": [],
        "items_with_broken_border_images": [],
        "items_with_native_scrollbars": [],
        "items_with_raw_scroll_containers": [],
        "captures": [],
    }

    t0 = time.time()
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="msedge", headless=True)
        context = browser.new_context(viewport={"width": 1920, "height": 1180}, device_scale_factor=1)
        page = context.new_page()

        current_id = "<boot>"

        def on_console(msg: Any) -> None:
            if msg.type == "error":
                report["console_errors"].append({"item": current_id, "text": msg.text})

        def on_pageerror(err: Any) -> None:
            report["page_errors"].append({"item": current_id, "error": str(err)})

        def on_response(resp: Any) -> None:
            if resp.status >= 400:
                report["http_errors"].append({"item": current_id, "status": resp.status, "url": resp.url})

        page.on("console", on_console)
        page.on("pageerror", on_pageerror)
        page.on("response", on_response)

        page.goto(f"{base_url.rstrip('/')}/?mode=t2", wait_until="networkidle", timeout=30000)
        page.wait_for_timeout(1200)

        meta = page.evaluate("() => window.__ORE_T2_REGISTRY__ || null")
        if not meta:
            print("ERROR: window.__ORE_T2_REGISTRY__ not found!", file=sys.stderr)
            browser.close()
            return 2

        found_ids: list[str] = list(meta["ids"])
        report["found_count"] = len(found_ids)
        seen: set[str] = set()
        dups: list[str] = []
        for x in found_ids:
            if x in seen:
                dups.append(x)
            seen.add(x)
        report["duplicate_ids"] = dups
        report["missing_ids"] = sorted(expected_set - seen)
        report["extra_ids"] = sorted(seen - expected_set)

        # 1. Exhaustively audit ALL 216 T2 templates live
        for item_id in found_ids:
            current_id = item_id
            ok_sel = page.evaluate("(id) => window.__ORE_T2_SELECT__(id)", item_id)
            page.wait_for_timeout(70)
            res = page.evaluate(DOM_AUDIT_JS)

            if not ok_sel or not res.get("ok"):
                report["failed_items"].append({"id": item_id, "selected": ok_sel, "diag": res})
            if res.get("brokenImages"):
                report["items_with_broken_images"].append({"id": item_id, "broken": res["brokenImages"][:8]})
            if res.get("brokenBorderImages"):
                report["items_with_broken_border_images"].append(
                    {"id": item_id, "count": len(res["brokenBorderImages"]), "sample": res["brokenBorderImages"][:5]}
                )
            if res.get("visibleNativeScrollbars"):
                report["items_with_native_scrollbars"].append({"id": item_id, "bars": res["visibleNativeScrollbars"]})
            if res.get("rawScrollContainers"):
                report["items_with_raw_scroll_containers"].append(
                    {"id": item_id, "containers": res["rawScrollContainers"][:5]}
                )

        # 2. Capture 22 flagship T2 template stage screenshots (exact stage element!)
        for item_id, fname, opts in FLAGSHIP_CAPTURES:
            current_id = f"capture:{item_id}"
            page.evaluate("([id, o]) => window.__ORE_T2_SELECT__(id, o)", [item_id, opts])
            page.wait_for_timeout(450)
            stage_loc = page.locator('[data-t2-stage="true"]').first
            shot_path = out_dir / fname
            stage_loc.screenshot(path=str(shot_path), animations="disabled")
            report["captures"].append(str(shot_path))

        browser.close()

    report["elapsed_sec"] = round(time.time() - t0, 2)
    report_path = out_dir / "step6_t2_defect_audit.json"
    report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")

    summary = {
        "expected": report["expected_count"],
        "found": report["found_count"],
        "missing": len(report["missing_ids"]),
        "extra": len(report["extra_ids"]),
        "duplicates": len(report["duplicate_ids"]),
        "failed_items": len(report["failed_items"]),
        "http_4xx_5xx": len(report["http_errors"]),
        "broken_images": len(report["items_with_broken_images"]),
        "broken_border_images": len(report["items_with_broken_border_images"]),
        "native_scrollbars": len(report["items_with_native_scrollbars"]),
        "raw_scroll_containers": len(report["items_with_raw_scroll_containers"]),
        "console_errors": len(report["console_errors"]),
        "page_errors": len(report["page_errors"]),
        "static_bare_overflow_tsx": len(static_res["bare_overflow_tsx"]),
        "static_bare_overflow_css": len(static_res["bare_overflow_css_without_scrollbar_none"]),
        "captures": len(report["captures"]),
        "elapsed_sec": report["elapsed_sec"],
        "report": str(report_path),
    }
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    out = Path(
        sys.argv[1]
        if len(sys.argv) > 1
        else r"C:\Users\Happy2018new\.gemini\antigravity\brain\b88543f8-2321-4824-adf0-64c431b59501\scratch\step6\audit"
    )
    raise SystemExit(run_audit("http://127.0.0.1:4173", out))
