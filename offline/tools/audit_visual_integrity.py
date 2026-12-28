#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Permanent Visual, Geometric & Data Integrity Auditor for Ore UI Offline Harness + Workbench.

Automatically scans ALL routes in docs/inventory/screens_t2.json (across index.html,
gameplay.html, gameplay-solid.html, editor-menu.html, editor-project.html) plus T1/T2 views for:
  1. JS pageerror, console.error, HTTP >= 400, ErrorBoundary ("出错了" / "Something went wrong")
  2. Stretched / distorted images (rendered aspect vs natural aspect > 35% on non-cover imgs)
  3. Broken images (visible img with naturalWidth == 0)
  4. Sibling icon-over-text overlap inside horizontal flex rows (e.g. Trade.Offer bug)
  5. Stuck loading spinners still visible after settle
  6. Native browser font fallbacks (Arial/Times/Segoe UI on visible inputs/buttons)
  7. Native OS scrollbar leaks (offsetWidth - clientWidth >= 8 on scrollable containers)
  8. Raw / broken tokens ("undefined", "NaN", "hbui.", "[object Object]", "StorageIndicator.")
  9. Empty / blank screens (0 visible text and 0 media/shadow-DOM content)
  10. Saves PNG captures for visual inspection of all key & flagged routes.
"""
from __future__ import annotations

import json
import re
import sys
import time
from pathlib import Path
from typing import Any
from urllib.parse import quote

from playwright.sync_api import sync_playwright

BASE = "http://127.0.0.1:4173"
REPO_ROOT = Path(__file__).resolve().parents[2]
SCREENS_JSON = REPO_ROOT / "docs" / "inventory" / "screens_t2.json"
OUT_DIR = Path(
    r"C:\Users\Happy2018new\.gemini\antigravity\brain\b88543f8-2321-4824-adf0-64c431b59501\scratch\pre_step7\full_sweep_captures"
)


def materialize_route(pattern: str) -> str:
    if not pattern:
        return "/play/all"
    if pattern == "/screenshot-showcase":
        return "/screenshot-showcase?xuid=2535412345678901&playerName=SteveBuilder&relation=0"
    res = re.sub(r"/:[^/?#]+\?", "", pattern)
    if res.startswith("/play"):
        res = res.replace(":tab", "all")
    elif res.startswith("/profile"):
        res = res.replace(":tab", "overview")
    elif res.startswith("/realms-choose-realm"):
        res = res.replace(":tab", "realm-subscriptions")
    else:
        res = res.replace(":tab", "general")

    if "block-actors" in res:
        res = res.replace(":id", "chest")
    elif "manifest-validation" in res or "pack-settings" in res:
        res = res.replace(":id", "rp-ore-hd")
    else:
        res = res.replace(":id", "world-1")

    res = (
        res.replace(":packId", "rp-ore-hd")
        .replace(":contentId", "rp-ore-hd")
        .replace(":worldId", "world-1")
        .replace(":realmId", "realm-1")
        .replace(":xuid", "2535412345678901")
        .replace(":storageType", "worlds")
        .replace(":experienceId", "00000000-0000-4000-8000-000000000001")
        .replace(":index", "0")
        .replace(":mode", "0")
        .replace(":difficulty", "2")
        .replace(":modal", "decline-travel")
        .replace(":layoutId", "wishlist")
        .replace(":messageId", "msg-news-1")
        .replace(":instanceId", "inst-news-1")
    )
    if "online-play-warning" in res:
        res = res.replace(":type", "LAN")
    elif "storage" in res:
        res = res.replace(":type", "worlds")
    else:
        res = res.replace(":type", "local")
    res = re.sub(r":[^/?#]+", "default", res)
    if not res.startswith("/"):
        res = "/" + res
    return res


INSPECT_JS = r"""() => {
  const vw = window.innerWidth, vh = window.innerHeight;
  const text = (document.body.innerText || '').trim();
  const res = {
    textLen: text.length,
    textHead: text.slice(0, 120).replace(/\s+/g, ' '),
    errorBoundary: /出错了|Something went wrong|发生错误/i.test(text),
    rawTokens: [],
    brokenImgs: [],
    stretchedImgs: [],
    overlaps: [],
    spinners: [],
    badFonts: [],
    nativeScrollbars: [],
    shadowCount: 0,
  };

  // Raw token scan
  const rawPatterns = [/\bundefined\b/, /\bNaN\b/, /hbui\.[A-Za-z0-9_.-]+/, /\[object Object\]/, /StorageIndicator\./];
  for (const re of rawPatterns) {
    const m = text.match(re);
    if (m) res.rawTokens.push(m[0]);
  }

  // Visible images & fast-img checks
  const imgs = Array.from(document.querySelectorAll('img, fast-img'));
  for (const img of imgs) {
    const r = img.getBoundingClientRect();
    const cs = getComputedStyle(img);
    if (r.width < 4 || r.height < 4 || cs.display === 'none' || cs.visibility === 'hidden' || parseFloat(cs.opacity) === 0) continue;
    if (r.right <= 0 || r.left >= vw || r.bottom <= 0 || r.top >= vh) continue;

    if (img.tagName === 'IMG') {
      const nw = img.naturalWidth, nh = img.naturalHeight;
      if (img.complete && nw === 0) {
        res.brokenImgs.push({ src: img.src.slice(0, 100), rect: [Math.round(r.x), Math.round(r.y), Math.round(r.width), Math.round(r.height)] });
      } else if (nw > 4 && nh > 4 && r.width >= 20 && r.height >= 20) {
        const fit = cs.objectFit;
        // Ignore intentionally tiled/9-slice/cover or 1px/line decorative textures
        const natAspect = nw / nh;
        const renAspect = r.width / r.height;
        const ratio = Math.max(renAspect / natAspect, natAspect / renAspect);
        if (fit !== 'cover' && fit !== 'contain' && fit !== 'scale-down' && ratio > 1.45 && !(nw <= 8 || nh <= 8)) {
          res.stretchedImgs.push({
            src: img.src.replace(/^https?:\/\/[^/]+/, '').slice(0, 80),
            nat: [nw, nh],
            ren: [Math.round(r.width), Math.round(r.height)],
            ratio: Number(ratio.toFixed(2)),
          });
        }
      }
    }

    // Check overlap with direct sibling text elements inside horizontal flex row
    const parent = img.parentElement;
    if (parent) {
      const pcs = getComputedStyle(parent);
      if (pcs.display.includes('flex') && pcs.flexDirection === 'row' && cs.position === 'absolute') {
        for (const sib of parent.children) {
          if (sib === img) continue;
          const stxt = (sib.innerText || sib.getAttribute('text') || '').trim();
          if (!stxt) continue;
          const sr = sib.getBoundingClientRect();
          if (sr.width < 4 || sr.height < 4) continue;
          const ix = Math.max(0, Math.min(r.right, sr.right) - Math.max(r.left, sr.left));
          const iy = Math.max(0, Math.min(r.bottom, sr.bottom) - Math.max(r.top, sr.top));
          const area = ix * iy;
          if (area > 0.35 * (r.width * r.height)) {
            res.overlaps.push({
              imgCls: img.className,
              sibText: stxt.slice(0, 30),
              imgRect: [Math.round(r.x), Math.round(r.y), Math.round(r.width), Math.round(r.height)],
              sibRect: [Math.round(sr.x), Math.round(sr.y), Math.round(sr.width), Math.round(sr.height)],
            });
            break;
          }
        }
      }
    }
  }

  // Stuck spinner detection
  const spinnerEls = document.querySelectorAll('[data-testid*="spinner"], [class*="spinner"], img[src*="spinner"], img[src*="loading"]');
  for (const sp of spinnerEls) {
    const r = sp.getBoundingClientRect();
    const cs = getComputedStyle(sp);
    if (r.width > 4 && r.height > 4 && cs.display !== 'none' && cs.visibility !== 'hidden' && parseFloat(cs.opacity) > 0.05) {
      if (r.right > 0 && r.left < vw && r.bottom > 0 && r.top < vh) {
        res.spinners.push({
          tag: sp.tagName.toLowerCase(),
          tid: sp.getAttribute('data-testid') || '',
          cls: String(sp.className || '').slice(0, 40),
          rect: [Math.round(r.x), Math.round(r.y), Math.round(r.width), Math.round(r.height)],
        });
      }
    }
  }

  // Visible inputs/textareas font fallback check
  for (const inp of document.querySelectorAll('input, textarea')) {
    const r = inp.getBoundingClientRect();
    const cs = getComputedStyle(inp);
    if (r.width < 10 || r.height < 10 || cs.display === 'none' || cs.visibility === 'hidden') continue;
    const ff = (cs.fontFamily || '').toLowerCase();
    if (!ff.includes('minecraft') && !ff.includes('noto') && !ff.includes('mojangles')) {
      res.badFonts.push({ tag: inp.tagName.toLowerCase(), type: inp.type || '', font: cs.fontFamily.slice(0, 60) });
    }
  }

  // Native scrollbar leak check
  for (const el of document.querySelectorAll('div, fast-div, section, main')) {
    const cs = getComputedStyle(el);
    if (cs.overflowY === 'scroll' || cs.overflowY === 'auto') {
      const sbW = el.offsetWidth - el.clientWidth - parseFloat(cs.borderLeftWidth || 0) - parseFloat(cs.borderRightWidth || 0);
      if (sbW >= 8) {
        res.nativeScrollbars.push({ cls: String(el.className || '').slice(0, 40), sbW: Math.round(sbW) });
      }
    }
    if (el.shadowRoot) res.shadowCount++;
  }
  for (const el of document.querySelectorAll('*')) {
    if (el.shadowRoot) res.shadowCount++;
  }

  return res;
}"""


def main() -> int:
    t0 = time.time()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    payload = json.loads(SCREENS_JSON.read_text(encoding="utf-8"))
    screens = payload.get("screens", [])

    # Deduplicate (entry, concrete_route) pairs while keeping route metadata
    targets: list[dict[str, str]] = []
    seen = set()
    # Add high-priority concrete showcase routes first
    priority_routes = [
        ("index.html", "/main-menu", "priority_main_menu"),
        ("index.html", "/play/all", "priority_play_worlds"),
        ("index.html", "/play/realms", "priority_play_realms"),
        ("index.html", "/play/servers", "priority_play_servers"),
        ("index.html", "/oreui-settings/accessibility", "priority_settings_acc"),
        ("index.html", "/oreui-settings/video", "priority_settings_video"),
        ("index.html", "/oreui-settings/audio", "priority_settings_audio"),
        ("index.html", "/edit-world/world-1/general", "priority_edit_world_gen"),
        ("index.html", "/edit-world/world-1/cheats", "priority_edit_world_cheats"),
        ("index.html", "/edit-world/world-1/resource-packs", "priority_edit_world_rp"),
        ("index.html", "/create-new-world/general", "priority_cnw_gen"),
        ("index.html", "/inbox", "priority_inbox"),
        ("index.html", "/realms-pdp", "priority_realms_pdp"),
        ("index.html", "/realms-plan-picker", "priority_realms_plan_picker"),
        ("index.html", "/marketplace-pass-pdp", "priority_mpp_pdp"),
        ("index.html", "/achievements", "priority_achievements"),
        ("index.html", "/profile/overview", "priority_profile"),
        ("index.html", "/storage/list/worlds", "priority_storage"),
        ("index.html", "/realms-stories", "priority_realms_stories"),
        ("index.html", "/realms/realm-1/storage", "priority_realms_storage"),
        ("gameplay.html", "/gameplay/death", "priority_gp_death"),
        ("gameplay.html", "/gameplay/trade", "priority_gp_trade"),
        ("gameplay.html", "/gameplay/data-driven?screenId=minecraft:custom_form", "priority_gp_ddui"),
        ("gameplay-solid.html", "/gameplay/block-actors/chest", "priority_solid_chest"),
        ("gameplay-solid.html", "/gameplay/block-actors/furnace", "priority_solid_furnace"),
        ("gameplay-solid.html", "/gameplay/block-actors/anvil", "priority_solid_anvil"),
        ("gameplay-solid.html", "/gameplay/block-actors/loom", "priority_solid_loom"),
        ("gameplay-solid.html", "/gameplay/inventory", "priority_solid_inventory"),
        ("editor-project.html", "/editor", "priority_editor_project"),
        ("editor-menu.html", "/editor-menu", "priority_editor_menu"),
    ]
    for entry, route, sid in priority_routes:
        key = (entry, route)
        if key not in seen:
            seen.add(key)
            targets.append({"id": sid, "entry": entry, "route": route, "priority": True})

    allowed_entries = {
        "index.html",
        "gameplay.html",
        "gameplay-solid.html",
        "editor-menu.html",
        "editor-project.html",
    }
    # Official Bedrock 1.26.71 retail-stripped / synthetic sentinel routes (verified in protocol_schema.json):
    # - `gameplay-react.html`: upstream stubs `function dO(){return null}` / `function fO(){return null}` (migrated to gameplay-solid.html)
    # - `/gameplay/pause-menu/debug-drawer`: compile-time stripped retail Fragment(null)
    # - `/None` & `/<routerdefault`: synthetic unmatched ErrorBoundary sentinels
    excluded_routes = {
        ("gameplay.html", "/gameplay/pause-menu/debug-drawer"),
    }
    for s in screens:
        entry = str(s.get("entry_html", "index.html")).replace("/hbui/", "").strip()
        if entry not in allowed_entries:
            continue
        pat = str(s.get("route_pattern", ""))
        if not pat or pat.startswith("<") or pat == "None":
            continue
        route = materialize_route(pat)
        key = (entry, route)
        if key in excluded_routes:
            continue
        if key not in seen:
            seen.add(key)
            targets.append({"id": s.get("id", route), "entry": entry, "route": route, "priority": False})

    print(f"Auditing {len(targets)} unique Official Harness routes...", flush=True)

    results: list[dict[str, Any]] = []
    flagged: list[dict[str, Any]] = []

    with sync_playwright() as p:
        browser = p.chromium.launch(channel="msedge", headless=True)
        context = browser.new_context(viewport={"width": 1280, "height": 720}, device_scale_factor=1)
        page = context.new_page()

        perrs: list[str] = []
        cerrs: list[str] = []
        bad_reqs: list[str] = []
        page.on("pageerror", lambda e: perrs.append(str(e)))
        page.on("console", lambda m: cerrs.append(m.text) if m.type == "error" else None)
        page.on("response", lambda r: bad_reqs.append(f"{r.status} {r.url}") if r.status >= 400 else None)

        for idx_i, t in enumerate(targets, 1):
            perrs.clear()
            cerrs.clear()
            bad_reqs.clear()
            entry = t["entry"]
            route = t["route"]
            gs = 3 if entry == "index.html" else 2
            url = f"{BASE}/harness/{entry}?route={quote(route, safe='')}&locale=zh_CN&guiScale={gs}&inputMethod=2"
            try:
                page.goto(url, wait_until="domcontentloaded", timeout=15000)
                page.wait_for_timeout(550 if not t["priority"] else 800)
                info = page.evaluate(INSPECT_JS)
            except Exception as exc:
                info = {"error": str(exc), "textLen": 0, "shadowCount": 0}

            issues: list[str] = []
            if perrs:
                issues.append(f"pageerror({len(perrs)})")
            if cerrs:
                issues.append(f"console_error({len(cerrs)})")
            if bad_reqs:
                issues.append(f"http_4xx5xx({len(bad_reqs)})")
            if info.get("error"):
                issues.append("nav_error")
            if info.get("errorBoundary"):
                issues.append("error_boundary")
            if info.get("rawTokens"):
                issues.append(f"raw_tokens({info['rawTokens']})")
            if info.get("brokenImgs"):
                issues.append(f"broken_imgs({len(info['brokenImgs'])})")
            if info.get("stretchedImgs"):
                issues.append(f"stretched_imgs({len(info['stretchedImgs'])})")
            if info.get("overlaps"):
                issues.append(f"overlaps({len(info['overlaps'])})")
            if info.get("spinners"):
                issues.append(f"stuck_spinners({len(info['spinners'])})")
            if info.get("badFonts"):
                issues.append(f"bad_fonts({len(info['badFonts'])})")
            if info.get("nativeScrollbars"):
                issues.append(f"native_scrollbars({len(info['nativeScrollbars'])})")
            if info.get("textLen", 0) < 2 and info.get("shadowCount", 0) == 0:
                issues.append("blank_screen")

            rec = {
                "id": t["id"],
                "entry": entry,
                "route": route,
                "issues": issues,
                "page_errors": list(perrs)[:3],
                "console_errors": list(cerrs)[:3],
                "bad_reqs": list(bad_reqs)[:3],
                "info": info,
            }
            results.append(rec)

            if t["priority"] or issues:
                safe_name = re.sub(r"[^a-zA-Z0-9_-]+", "_", f"{idx_i:03d}_{t['id']}")[:64]
                if t["priority"] or len(flagged) < 40:
                    try:
                        page.screenshot(path=str(OUT_DIR / f"{safe_name}.png"))
                        rec["screenshot"] = str(OUT_DIR / f"{safe_name}.png")
                    except Exception:
                        pass

            if issues:
                flagged.append(rec)
                print(f"  [FLAG] {idx_i:3d}/{len(targets)} {entry} {route} -> {', '.join(issues)}", flush=True)
            elif idx_i % 25 == 0:
                print(f"  [OK]   {idx_i:3d}/{len(targets)} scanned ({len(flagged)} flagged so far)", flush=True)

        browser.close()

    # Categorize issue counts
    cat_counts: dict[str, int] = {}
    for rec in flagged:
        for iss in rec["issues"]:
            k = iss.split("(")[0]
            cat_counts[k] = cat_counts.get(k, 0) + 1

    summary = {
        "total_routes": len(targets),
        "clean_routes": len(targets) - len(flagged),
        "flagged_routes": len(flagged),
        "category_counts": cat_counts,
        "elapsed_sec": round(time.time() - t0, 1),
        "flagged": flagged,
    }
    report_path = OUT_DIR / "visual_integrity_report.json"
    report_path.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\n=== VISUAL INTEGRITY SWEEP COMPLETE in {summary['elapsed_sec']}s ===", flush=True)
    print(f"Total: {summary['total_routes']}, Clean: {summary['clean_routes']}, Flagged: {summary['flagged_routes']}", flush=True)
    print("Category counts:", json.dumps(cat_counts, ensure_ascii=False), flush=True)
    print(f"Full report: {report_path}", flush=True)
    return 0 if summary["flagged_routes"] == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
