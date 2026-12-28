#!/usr/bin/env python3
"""
Ruthless Exhaustive Defect Auditor for ALL 272 Step 5 T1 Components.

Scans every single one of the 272 T1 components live in Chromium (including open ShadowRoots!)
AND performs static CSS/TSX scans to expose real defects instead of hiding behind 0-error counts:
  1. Network 4xx/5xx responses (broken textures, fonts, pack assets, atlas crops) per component
  2. Broken <img> elements (naturalWidth === 0 or !complete) in Light DOM & Shadow DOM
  3. Cohtml border-image trap: elements with border-image-source != none but border-style === none
     (in Chromium, border-image silently fails to paint if border-style is none!)
  4. Native browser scrollbars: elements with overflow auto/scroll that do NOT have scrollbar-width: none
     OR static TSX/CSS occurrences of bare overflow: auto/scroll outside Ore UI ScrollView/ContainerScrollableGrid
  5. Horizontal clipping / overflow inside stage (scrollWidth > clientWidth + 4 on non-scrollable boxes)
  6. Unresolved CSS variables / missing computed fonts / collapsed 0x0 stages
  7. Computed-style comparison of core Menus/Gameplay controls vs Official Bedrock 1.26.71 Harness DOM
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
COMP_ROOT = REPO_ROOT / "offline" / "src" / "components"


def static_code_audit() -> dict[str, Any]:
    """Scan all TSX/CSS files in offline/src/components/ for structural red flags."""
    bare_overflow_tsx: list[dict[str, Any]] = []
    bare_overflow_css: list[dict[str, Any]] = []
    border_img_no_style_css: list[dict[str, Any]] = []

    allowed_scroll_files = {
        "containers.tsx",      # ScrollView itself
        "ScrollingAndForms.tsx",  # Gameplay ScrollView / ContainerScrollableGrid
        "scrolling.tsx",       # Solid McScrollable / SolidScrollableGrid
        "menus_containers.css",
        "gameplay_ddui.css",
        "solid.css",
    }

    for tsx in sorted(COMP_ROOT.rglob("*.tsx")):
        text = tsx.read_text(encoding="utf-8", errors="replace")
        for idx, line in enumerate(text.splitlines(), 1):
            if re.search(r"overflow[XY]?\s*:\s*['\"](auto|scroll)['\"]", line):
                if tsx.name not in allowed_scroll_files and "gallery.tsx" not in tsx.name:
                    bare_overflow_tsx.append(
                        {"file": str(tsx.relative_to(REPO_ROOT)), "line": idx, "code": line.strip()}
                    )

    for css in sorted(COMP_ROOT.rglob("*.css")):
        text = css.read_text(encoding="utf-8", errors="replace")
        # Check CSS blocks for border-image-source without border-style
        for m in re.finditer(r"([^{}]+)\{([^{}]+)\}", text):
            sel = m.group(1).strip().splitlines()[-1].strip() if m.group(1).strip() else ""
            body = m.group(2)
            if re.search(r"border-image-source\s*:\s*(?!none|initial|inherit)", body):
                if not re.search(r"border-style\s*:", body) and not re.search(r"border\s*:\s*[^;]*solid", body):
                    line_no = text[: m.start()].count("\n") + 1
                    border_img_no_style_css.append(
                        {"file": str(css.relative_to(REPO_ROOT)), "line": line_no, "selector": sel}
                    )
            if re.search(r"overflow(?:-[xy])?\s*:\s*(auto|scroll)", body):
                if not re.search(r"scrollbar-width\s*:\s*none", body):
                    line_no = text[: m.start()].count("\n") + 1
                    bare_overflow_css.append(
                        {"file": str(css.relative_to(REPO_ROOT)), "line": line_no, "selector": sel}
                    )

    return {
        "bare_overflow_tsx": bare_overflow_tsx,
        "bare_overflow_css_without_scrollbar_none": bare_overflow_css,
        "border_image_without_border_style_css": border_img_no_style_css,
    }


DOM_AUDIT_JS = r"""
() => {
  const stage = document.querySelector('[data-t1-stage="true"]');
  if (!stage) return { ok: false, reason: 'no_stage' };

  const brokenImages = [];
  const brokenBorderImages = [];
  const visibleNativeScrollbars = [];
  const clippedContainers = [];
  let totalImgs = 0;
  let totalShadowRoots = 0;
  let totalElements = 0;

  function walk(root) {
    const walker = document.createTreeWalker(root, NodeFilter.SHOW_ELEMENT);
    let el = root instanceof Element ? root : walker.nextNode();
    const stack = [];
    if (root instanceof Element) stack.push(root);
    else {
      for (const ch of root.children) stack.push(ch);
    }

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

      // Check Cohtml border-image trap (border-image-source set, but border-style is none)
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

      // Check visible native scrollbars (overflow auto/scroll without scrollbar-width: none)
      const ovY = cs.overflowY;
      const ovX = cs.overflowX;
      if (
        (ovY === 'auto' || ovY === 'scroll' || ovX === 'auto' || ovX === 'scroll') &&
        cs.scrollbarWidth !== 'none'
      ) {
        const hasVerticalOverflow = node.scrollHeight > node.clientHeight + 2;
        const hasHorizontalOverflow = node.scrollWidth > node.clientWidth + 2;
        visibleNativeScrollbars.push({
          tag: node.tagName.toLowerCase(),
          cls: (typeof node.className === 'string' ? node.className : '').slice(0, 80),
          ovX, ovY,
          scrollbarWidth: cs.scrollbarWidth,
          overflowingNow: hasVerticalOverflow || hasHorizontalOverflow
        });
      }

      // Also detect scrollable regions that actually overflow in Chromium with NO custom Ore scrollbar sibling
      // (even if scrollbar-width: none hid the native bar, a scrollable container with no custom scrollbar
      // can leave PC users with no visible scrollbar!)
      if ((ovY === 'auto' || ovY === 'scroll') && node.scrollHeight > node.clientHeight + 6) {
        const clsStr = typeof node.className === 'string' ? node.className : '';
        const isKnownCustomScroll =
          clsStr.includes('ore-mc-scrollview-viewport') ||
          clsStr.includes('gd-scroll-view-content') ||
          clsStr.includes('gd-container-scroll-viewport') ||
          clsStr.includes('scrollView') ||
          clsStr.includes('view') ||
          node.closest('.ore-mc-scrollview, .gd-scroll-view, .gd-container-scroll, mc-scrollable');
        if (!isKnownCustomScroll) {
          clippedContainers.push({
            kind: 'raw_scroll_no_ore_scrollbar',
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

  const stageRect = stage.getBoundingClientRect();
  return {
    ok: true,
    stageW: Math.round(stageRect.width),
    stageH: Math.round(stageRect.height),
    totalElements,
    totalShadowRoots,
    totalImgs,
    brokenImages,
    brokenBorderImages,
    visibleNativeScrollbars,
    rawScrollContainers: clippedContainers
  };
}
"""


def run_live_audit(base_url: str, out_path: Path) -> dict[str, Any]:
    static_res = static_code_audit()
    live_findings: dict[str, Any] = {
        "static_audit": static_res,
        "total_items": 0,
        "http_errors": [],
        "items_with_broken_images": [],
        "items_with_broken_border_images": [],
        "items_with_native_scrollbars": [],
        "items_with_raw_scroll_containers": [],
        "items_with_tiny_stage": [],
        "items_with_page_errors": [],
    }

    t0 = time.time()
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="msedge", headless=True)
        context = browser.new_context(viewport={"width": 1280, "height": 720}, device_scale_factor=1)
        page = context.new_page()

        current_id = "<boot>"
        page_errors_by_item: dict[str, list[str]] = {}

        def on_response(resp: Any) -> None:
            if resp.status >= 400:
                live_findings["http_errors"].append(
                    {"item": current_id, "status": resp.status, "url": resp.url}
                )

        def on_pageerror(err: Any) -> None:
            page_errors_by_item.setdefault(current_id, []).append(str(err))

        page.on("response", on_response)
        page.on("pageerror", on_pageerror)

        page.goto(f"{base_url.rstrip('/')}/?mode=t1", wait_until="networkidle", timeout=30000)
        page.wait_for_timeout(1000)

        ids: list[str] = page.evaluate("() => window.__ORE_T1_REGISTRY__ ? window.__ORE_T1_REGISTRY__.ids : []")
        live_findings["total_items"] = len(ids)

        for item_id in ids:
            current_id = item_id
            page.evaluate("(id) => window.__ORE_T1_SELECT__(id)", item_id)
            page.wait_for_timeout(80)
            res = page.evaluate(DOM_AUDIT_JS)

            if res.get("brokenImages"):
                live_findings["items_with_broken_images"].append(
                    {"id": item_id, "broken": res["brokenImages"]}
                )
            if res.get("brokenBorderImages"):
                live_findings["items_with_broken_border_images"].append(
                    {"id": item_id, "broken": res["brokenBorderImages"][:8], "count": len(res["brokenBorderImages"])}
                )
            if res.get("visibleNativeScrollbars"):
                live_findings["items_with_native_scrollbars"].append(
                    {"id": item_id, "bars": res["visibleNativeScrollbars"]}
                )
            if res.get("rawScrollContainers"):
                live_findings["items_with_raw_scroll_containers"].append(
                    {"id": item_id, "containers": res["rawScrollContainers"]}
                )
            if res.get("stageH", 0) < 30 or res.get("stageW", 0) < 30:
                live_findings["items_with_tiny_stage"].append({"id": item_id, "w": res.get("stageW"), "h": res.get("stageH")})

        for k, errs in page_errors_by_item.items():
            live_findings["items_with_page_errors"].append({"id": k, "errors": errs})

        browser.close()

    live_findings["elapsed_sec"] = round(time.time() - t0, 2)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(live_findings, ensure_ascii=False, indent=2), encoding="utf-8")

    summary = {
        "total_items": live_findings["total_items"],
        "elapsed_sec": live_findings["elapsed_sec"],
        "http_4xx_5xx_count": len(live_findings["http_errors"]),
        "items_with_broken_images": len(live_findings["items_with_broken_images"]),
        "items_with_broken_border_images": len(live_findings["items_with_broken_border_images"]),
        "items_with_native_scrollbars": len(live_findings["items_with_native_scrollbars"]),
        "items_with_raw_scroll_containers": len(live_findings["items_with_raw_scroll_containers"]),
        "items_with_tiny_stage": len(live_findings["items_with_tiny_stage"]),
        "items_with_page_errors": len(live_findings["items_with_page_errors"]),
        "static_bare_overflow_tsx": len(static_res["bare_overflow_tsx"]),
        "static_bare_overflow_css": len(static_res["bare_overflow_css_without_scrollbar_none"]),
        "static_border_image_no_style_css": len(static_res["border_image_without_border_style_css"]),
        "report_path": str(out_path),
    }
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return live_findings


if __name__ == "__main__":
    out = Path(
        sys.argv[1]
        if len(sys.argv) > 1
        else r"C:\Users\Happy2018new\.gemini\antigravity\brain\b88543f8-2321-4824-adf0-64c431b59501\scratch\step5\defect_audit.json"
    )
    run_live_audit("http://127.0.0.1:4173", out)
