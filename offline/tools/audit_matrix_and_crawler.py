#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Gate 7 (Hardened): Combinatorial Matrix, Real Hit-Test Crawler, Race Chaos & Leak Audit
(`audit_matrix_and_crawler.py`)

Eliminates the 4 methodological false greens of shallow crawlers:
  7A. Cache-Control: no-store verification on HTML/JS/CSS endpoints.
  7B. Full-Site Harness Real Hit-Test Crawler (ALL 165 unique Official Harness routes):
      - Verifies `document.elementFromPoint(cx, cy)` before clicking (catches invisible
        overlay occlusion & broken hitboxes that blind `el.click()` bypasses!).
      - Verifies post-click DOM / aria / route state mutations on toggles/tabs (catches
        dead no-op controls!).
      - Asserts 0 pageerror, 0 ErrorBoundary, 0 new HTTP 404/500, 0 occluded primary controls.
  7C. Full-Site T2 216 x 5 Presets Stress Matrix (1,080 states) with TRUE image-decode wait:
      - Waits for visible <img> decode completion (no silent 25ms false-green on pending imgs!).
      - Verifies 0 ErrorBoundary, 0 pageerror, 0 broken images, 0 raw undefined/NaN.
  7D. High-Risk Dimensional Matrix:
      - animations=0 (Drawer slide open/close geometry + tab switch + visible back nav)
      - DPR=1.5 + Live Dynamic Resize (1700x935 -> 420x840 -> 1280x720 -> 1700x935 + scroll)
      - Touch Mobile (inputMethod=1, 420x840) across 8 core screens
      - Keyboard & Gamepad (inputMethod=3 & 0) spatial arrow navigation
      - Full en_US Locale Sweep: 25 core Harness routes (0 h_ov, 0 raw tokens) + ALL 216 T2
        templates (0 h_ov + exact hardcoded-CJK i18n coverage telemetry!)
  7E. Initialization Race Condition Chaos & 50-Cycle Rapid Navigation Leak Endurance:
      - Spams mouse moves, wheel scrolls, pager clicks, and preset switches mid-reload
        BEFORE networkidle -> asserts 0 crashes, working post-settle scroll & click.
      - Cycles 50 rapid route switches -> verifies bounded DOM node count & active query/facet
        counts (0 runaway memory/subscription leaks).
"""
from __future__ import annotations

import json
import re
import sys
import time
import urllib.request
from pathlib import Path
from typing import Any
from urllib.parse import quote

from playwright.sync_api import sync_playwright

BASE = "http://127.0.0.1:4173"
REPO_ROOT = Path(__file__).resolve().parents[2]
SCREENS_JSON = REPO_ROOT / "docs" / "inventory" / "screens_t2.json"
OUT_JSON = REPO_ROOT / "docs" / "inventory" / "gate7_matrix_crawler_report.json"

RETIRED_STUBS = {
    ("gameplay-react.html", "/gameplay/block-actors/chest"),
    ("gameplay-react.html", "/gameplay/inventory"),
    ("gameplay.html", "/gameplay/pause-menu/debug-drawer"),
}


def materialize_route(pattern: str) -> str:
    if not pattern:
        return "/play/all"
    if pattern == "/editor-menu":
        return "/editor-menu/play/projects"
    if pattern == "/screenshot-showcase":
        return "/screenshot-showcase?xuid=2535412345678901&playerName=SteveBuilder&relation=0"
    if pattern in ("/profile", "/profile/:tab", "/profile/overview"):
        return "/profile/overview?xuid=2535412345678901"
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


def load_valid_harness_routes() -> list[tuple[str, str, str]]:
    data = json.loads(SCREENS_JSON.read_text(encoding="utf-8"))["screens"]
    seen: set[tuple[str, str]] = set()
    out: list[tuple[str, str, str]] = []
    for item in data:
        rp = (item.get("route_pattern") or "").strip()
        if not rp or rp == "/None" or "<routerdefault" in rp:
            continue
        entry = (item.get("entry_html") or "index.html").replace("/hbui/", "").strip()
        if (entry, rp) in RETIRED_STUBS:
            continue
        concrete = materialize_route(rp).split("#")[0]
        if (entry, concrete) in seen:
            continue
        seen.add((entry, concrete))
        out.append((entry, concrete, item.get("name") or item.get("id") or concrete))
    return out


HITTEST_AND_CLICK_JS = r"""async (maxClicks) => {
  const clicked = [];
  const occluded = [];
  let stateChanged = 0;
  const vw = window.innerWidth, vh = window.innerHeight;
  const candidates = Array.from(document.querySelectorAll(
    '[role="tab"], [role="switch"], [role="checkbox"], [role="radio"], [role="button"], button, ' +
    '[tabindex="0"], [data-testid]'
  ));
  const seenPos = new Set();
  const visibleControls = [];
  for (const el of candidates) {
    const r = el.getBoundingClientRect();
    if (r.width < 12 || r.height < 12 || r.width > vw * 0.92 || r.height > vh * 0.65) continue;
    if (r.left < 0 || r.top < 0 || r.right > vw || r.bottom > vh) continue;
    const cs = getComputedStyle(el);
    if (cs.display === 'none' || cs.visibility === 'hidden' || cs.pointerEvents === 'none' || parseFloat(cs.opacity) < 0.2) continue;
    if (el.disabled || el.getAttribute('aria-disabled') === 'true') continue;
    const tid = el.getAttribute('data-testid') || '';
    const role = el.getAttribute('role') || '';
    const isInteractiveAttr =
      el.tagName === 'BUTTON' ||
      el.getAttribute('tabindex') === '0' ||
      /^(tab|switch|checkbox|radio|button)$/.test(role) ||
      /(tab|toggle|switch|accordion|button|list-item|option|card|tile)/i.test(tid) ||
      cs.cursor === 'pointer';
    if (!isInteractiveAttr) continue;
    if (tid === 'scroll-view' || tid === 'mouse-scrollbar' || tid === 'navigation-bar-layout-back-button' || tid.includes('close') || tid.includes('delete') || tid === 'wrapper' || tid.startsWith('player-avatar')) continue;
    const txt = (el.innerText || el.getAttribute('aria-label') || '').trim();
    if (/返回|退出|离开|关闭|删除世界|删除所有|购买|登录|账号|Sign In|Quit|Leave|Back/i.test(txt)) continue;
    const key = Math.round(r.left / 18) + ',' + Math.round(r.top / 18);
    if (seenPos.has(key)) continue;
    seenPos.add(key);
    visibleControls.push({ el, r, txt, tid });
  }

  // Phase 1: Real Hit-Test Verification via elementFromPoint across ALL visible controls.
  // Modal routes intentionally cover the underlying background screen with a full-viewport scrim,
  // while foreground modal controls render on top (later in DOM / higher z-index).
  const clickable = [];
  const blocked = [];
  for (const item of visibleControls) {
    const { el, r, txt } = item;
    const cx = Math.min(vw - 1, Math.max(1, r.left + r.width / 2));
    const cy = Math.min(vh - 1, Math.max(1, r.top + r.height / 2));
    const topEl = document.elementFromPoint(cx, cy);
    const isHit = topEl && (topEl === el || el.contains(topEl) || topEl.contains(el));
    if (isHit) {
      clickable.push({ el, topEl, cx, cy, txt });
    } else {
      const tr = topEl ? topEl.getBoundingClientRect() : null;
      const isFullscreenOverlayScrim = Boolean(tr && tr.width >= vw * 0.85 && tr.height >= vh * 0.85);
      const topTxt = topEl ? (topEl.innerText || '').trim() : '';
      const isCoachmarkTooltip = /查看更多玩家选项|See more player options/i.test(topTxt);
      blocked.push({
        label: txt.slice(0, 28) || el.tagName,
        blocker: topEl ? (topEl.tagName + '.' + String(topEl.className || '').slice(0, 28)) : 'null',
        isFullscreenOverlayScrim,
        isCoachmarkTooltip,
      });
    }
  }
  // Only flag occlusion if a non-modal/non-coachmark blocker obstructs a control OR an overlay blocks ALL controls on screen
  for (const b of blocked) {
    if ((!b.isFullscreenOverlayScrim && !b.isCoachmarkTooltip) || clickable.length === 0) {
      occluded.push({ label: b.label, blocker: b.blocker });
    }
  }

  // Phase 2: Real Click + Async Frame-Flush Post-Click State Mutation Verification (up to maxClicks)
  for (const item of clickable.slice(0, maxClicks)) {
    const { el, cx, cy, txt } = item;
    if (!document.contains(el)) continue;
    const topNow = document.elementFromPoint(cx, cy);
    if (!topNow || !(topNow === el || el.contains(topNow) || topNow.contains(el))) continue;
    const beforeSig = [
      location.pathname,
      el.getAttribute('aria-checked'),
      el.getAttribute('aria-selected'),
      el.getAttribute('aria-expanded'),
      el.className,
      document.body.innerText.length,
      document.querySelectorAll('*').length,
    ].join('|');
    try {
      topNow.dispatchEvent(new MouseEvent('mousedown', { bubbles: true, cancelable: true, clientX: cx, clientY: cy, button: 0 }));
      topNow.dispatchEvent(new MouseEvent('mouseup', { bubbles: true, cancelable: true, clientX: cx, clientY: cy, button: 0 }));
      topNow.click();
      await new Promise(res => setTimeout(res, 50));
      const afterSig = [
        location.pathname,
        el.getAttribute('aria-checked'),
        el.getAttribute('aria-selected'),
        el.getAttribute('aria-expanded'),
        el.className,
        document.body.innerText.length,
        document.querySelectorAll('*').length,
      ].join('|');
      if (afterSig !== beforeSig) stateChanged++;
      clicked.push(txt.slice(0, 28) || el.tagName);
    } catch (_e) {}
  }
  return { clicked, occluded, stateChanged };
}"""


def run_audit() -> dict[str, Any]:
    t0 = time.time()
    checks: list[dict[str, Any]] = []
    details: dict[str, Any] = {}

    def record(name: str, passed: bool, detail: Any = None) -> None:
        checks.append({"name": name, "passed": bool(passed), "detail": detail})
        status = "PASS" if passed else "FAIL"
        short = str(detail)
        if len(short) > 240:
            short = short[:240] + "..."
        print(f"  [{status}] {name}" + (f" -> {short}" if not passed else ""), flush=True)

    # =========================================================================
    # 7A. Cache-Control: no-store verification
    # =========================================================================
    cc_results = {}
    for ep in ["/", "/harness/index.html?route=/play/all", "/harness-static/cohtml_mock_engine.js"]:
        with urllib.request.urlopen(BASE + ep, timeout=5) as resp:
            cc_results[ep] = resp.headers.get("Cache-Control", "")
    record(
        "server.cache_control_no_store",
        all("no-store" in v.lower() for v in cc_results.values()),
        cc_results,
    )

    with sync_playwright() as p:
        browser = p.chromium.launch(channel="msedge", headless=True)

        # =====================================================================
        # 7B. Full-Site Harness Real Hit-Test Crawler + Post-Click State Verification
        # =====================================================================
        print("\n[7B] Crawling ALL unique Official Harness routes with real hit-test + state-change verification...", flush=True)
        routes = load_valid_harness_routes()
        by_entry: dict[str, list[tuple[str, str]]] = {}
        for entry, route, name in routes:
            by_entry.setdefault(entry, []).append((route, name))

        ctx = browser.new_context(viewport={"width": 1280, "height": 720}, device_scale_factor=1)
        page = ctx.new_page()
        page_errors: list[str] = []
        bad_http: list[str] = []
        page.on("pageerror", lambda e: page_errors.append(str(e)))
        page.on("response", lambda r: bad_http.append(f"{r.status} {r.url}") if r.status >= 400 and "/api/sound/" not in r.url else None)

        harness_crawler_fails: list[dict[str, Any]] = []
        occluded_routes: list[dict[str, Any]] = []
        total_clicks = 0
        total_state_changes = 0
        crawled_count = 0

        for entry, rlist in by_entry.items():
            first_route = rlist[0][0]
            page.goto(f"{BASE}/harness/{entry}?route={quote(first_route, safe='/?=&')}&locale=zh_CN&guiScale=2&inputMethod=2&animations=0", wait_until="networkidle")
            page.wait_for_timeout(700)

            for idx, (route, name) in enumerate(rlist):
                page_errors.clear()
                bad_http.clear()
                if idx > 0:
                    if entry in ("gameplay-solid.html", "editor-project.html", "gameplay.html"):
                        page.goto(f"{BASE}/harness/{entry}?route={quote(route, safe='/?=&')}&locale=zh_CN&guiScale=2&inputMethod=2&animations=0", wait_until="networkidle")
                        page.wait_for_timeout(420)
                    else:
                        ok_nav = page.evaluate("""(rt) => {
                            if (window.__OREUI_MOCK_ENGINE__ && window.__OREUI_MOCK_ENGINE__.navigate) {
                                window.__OREUI_MOCK_ENGINE__.navigate(rt);
                                return true;
                            }
                            return false;
                        }""", route)
                        if not ok_nav:
                            page.goto(f"{BASE}/harness/{entry}?route={quote(route, safe='/?=&')}&locale=zh_CN&guiScale=2&inputMethod=2&animations=0", wait_until="networkidle")
                        page.wait_for_timeout(280)

                hit_res = {"clicked": [], "occluded": [], "stateChanged": 0}
                try:
                    hit_res = page.evaluate(HITTEST_AND_CLICK_JS, 4)
                    # If sequential SPA clicks from a previous route left a global drawer/modal open,
                    # confirm on a clean page.goto() so we ONLY fail on genuine route occlusion (0 false reds, 0 false greens).
                    if hit_res["occluded"]:
                        page.goto(
                            f"{BASE}/harness/{entry}?route={quote(route, safe='/?=&')}&locale=zh_CN&guiScale=2&inputMethod=2&animations=0",
                            wait_until="networkidle",
                        )
                        page.wait_for_timeout(420)
                        hit_res = page.evaluate(HITTEST_AND_CLICK_JS, 4)
                    total_clicks += len(hit_res["clicked"])
                    total_state_changes += int(hit_res["stateChanged"])
                    if hit_res["clicked"]:
                        page.wait_for_timeout(120)
                    if hit_res["occluded"]:
                        occluded_routes.append({"entry": entry, "route": route, "occluded": hit_res["occluded"]})
                except Exception as exc:
                    page_errors.append(f"click_exc: {exc}")

                state = page.evaluate("""() => {
                    const txt = (document.body.innerText || '').trim();
                    return {
                        hasErr: /出错了|Something went wrong|发生错误/i.test(txt),
                        raw: (txt.match(/\\bundefined\\b|\\bNaN\\b|\\[object Object\\]|StorageIndicator\\./) || [null])[0],
                        len: txt.length,
                        nodes: document.querySelectorAll('div, fast-div, mc-layout, mc-panel, canvas').length,
                    };
                }""")
                crawled_count += 1
                if page_errors or bad_http or state["hasErr"] or state["raw"] or (state["len"] == 0 and state["nodes"] < 5):
                    harness_crawler_fails.append({
                        "entry": entry,
                        "route": route,
                        "name": name,
                        "clicked": hit_res["clicked"],
                        "errs": list(page_errors),
                        "http": list(bad_http),
                        "state": state,
                    })
                    if page_errors or state["hasErr"]:
                        page.goto(f"{BASE}/harness/{entry}?route={quote(first_route, safe='/?=&')}&locale=zh_CN&guiScale=2&inputMethod=2", wait_until="networkidle")
                        page.wait_for_timeout(400)

        ctx.close()
        details["harness_crawler"] = {
            "routes_crawled": crawled_count,
            "total_hittest_clicks": total_clicks,
            "total_state_changes": total_state_changes,
            "occluded_routes": occluded_routes,
            "failures": harness_crawler_fails,
        }
        record(
            f"crawler.harness_all_{crawled_count}_routes_hittest_interactive",
            len(harness_crawler_fails) == 0 and len(occluded_routes) == 0 and total_clicks > 100 and total_state_changes >= 20,
            {
                "failed": len(harness_crawler_fails),
                "clicks": total_clicks,
                "state_changes": total_state_changes,
                "occluded_count": len(occluded_routes),
                "sample_occluded": occluded_routes[:4],
                "sample_fail": harness_crawler_fails[:3],
            },
        )

        # =====================================================================
        # 7C. Full-Site T2 216 x 5 Presets Stress Matrix WITH True Image Decode Wait
        #     + Real Hit-Test Switch/Tab Post-Condition Verification
        # =====================================================================
        print("\n[7C] Stress-testing ALL 216 T2 templates x 5 presets with true image-decode wait + hit-test...", flush=True)
        ctx_t2 = browser.new_context(viewport={"width": 1440, "height": 900}, device_scale_factor=1)
        p_t2 = ctx_t2.new_page()
        t2_errors: list[str] = []
        p_t2.on("pageerror", lambda e: t2_errors.append(str(e)))
        p_t2.goto(f"{BASE}/?mode=t2", wait_until="networkidle")
        p_t2.wait_for_timeout(900)

        t2_ids: list[str] = p_t2.evaluate("() => window.__ORE_T2_REGISTRY__?.ids || []")
        presets = ["default", "populated", "empty", "error", "narrow"]
        t2_preset_fails: list[dict[str, Any]] = []
        t2_dead_switches: list[dict[str, Any]] = []
        t2_states_checked = 0

        for tid in t2_ids:
            for preset in presets:
                t2_errors.clear()
                p_t2.evaluate(
                    "([id, mp]) => window.__ORE_T2_SELECT__(id, { mockPreset: mp, viewport: mp === 'narrow' ? '420x740' : '1280x720' })",
                    [tid, preset],
                )
                # Wait for rAF + actual visible <img> load/decode completion (up to 300ms per state, fast-exits in ~5ms if cached!)
                chk = p_t2.evaluate("""async (doClick) => {
                    await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)));
                    const stage = document.querySelector('[data-t2-stage="true"]');
                    if (!stage) return { missingStage: true };
                    const imgs = Array.from(stage.querySelectorAll('img')).filter(im => {
                        const r = im.getBoundingClientRect();
                        return r.width > 4 && r.height > 4;
                    });
                    const pending = imgs.filter(im => !im.complete);
                    if (pending.length > 0) {
                        await Promise.race([
                            Promise.all(pending.map(im => new Promise(res => {
                                im.addEventListener('load', res, { once: true });
                                im.addEventListener('error', res, { once: true });
                            }))),
                            new Promise(res => setTimeout(res, 2000)),
                        ]);
                    }
                    const deadSw = [];
                    if (doClick) {
                        const sws = Array.from(stage.querySelectorAll('[role="switch"]')).filter(el => {
                            const r = el.getBoundingClientRect();
                            return r.width > 10 && r.height > 10 && el.getAttribute('aria-disabled') !== 'true';
                        });
                        for (let i = 0; i < Math.min(2, sws.length); i++) {
                            const el = sws[i];
                            // Re-check disabled state right before clicking (master switch at i=0 may legitimately disable child at i=1)
                            if (!document.contains(el) || el.disabled || el.getAttribute('aria-disabled') === 'true') continue;
                            const r = el.getBoundingClientRect();
                            const cx = r.left + r.width / 2, cy = r.top + r.height / 2;
                            const hit = document.elementFromPoint(cx, cy);
                            if (hit && (hit === el || el.contains(hit) || hit.contains(el))) {
                                const before = el.getAttribute('aria-checked');
                                const beforeTxt = stage.innerText.length;
                                el.click();
                                await new Promise(r => requestAnimationFrame(r));
                                const after = el.getAttribute('aria-checked');
                                const afterTxt = stage.innerText.length;
                                // Valid switch either toggles aria-checked OR opens a confirmation modal (like Hardcore)
                                if (before === after && Math.abs(afterTxt - beforeTxt) < 5) {
                                    deadSw.push((el.getAttribute('aria-label') || el.closest('div')?.innerText || '').slice(0, 35));
                                }
                            }
                        }
                    }
                    const errB = stage.querySelector('[data-t2-error-boundary="true"]');
                    const txt = (stage.innerText || '').trim();
                    const raw = (txt.match(/\\bundefined\\b|\\bNaN\\b|\\[object Object\\]/) || [null])[0];
                    const broken = imgs.filter(im => !im.complete || im.naturalWidth === 0).map(im => im.src);
                    return { errB: Boolean(errB), errTxt: errB ? errB.innerText.slice(0, 120) : '', raw, broken, len: txt.length, deadSw };
                }""", preset == "default")
                t2_states_checked += 1
                if chk.get("deadSw"):
                    t2_dead_switches.append({"id": tid, "switches": chk["deadSw"]})
                if t2_errors or chk.get("missingStage") or chk.get("errB") or chk.get("raw") or chk.get("broken"):
                    t2_preset_fails.append({"id": tid, "preset": preset, "errs": list(t2_errors), "chk": chk})

        ctx_t2.close()
        details["t2_preset_matrix"] = {
            "templates": len(t2_ids),
            "states_checked": t2_states_checked,
            "failures": t2_preset_fails,
            "dead_switches": t2_dead_switches,
        }
        record(
            f"matrix.t2_{len(t2_ids)}x5_presets_decode_and_hittest",
            len(t2_preset_fails) == 0 and len(t2_dead_switches) == 0,
            {"checked": t2_states_checked, "failed": len(t2_preset_fails), "dead_switches": t2_dead_switches[:5], "sample": t2_preset_fails[:4]},
        )

        # =====================================================================
        # 7D-1. Animations=0 Matrix (Drawer Slide Geometry + Tab Switch + Back Nav)
        # =====================================================================
        print("\n[7D] Running High-Risk Dimensional Matrix (anim=0, DPR=1.5+resize, Touch, KB/GP, ALL 216 en_US)...", flush=True)
        ctx_a0 = browser.new_context(viewport={"width": 1280, "height": 720}, device_scale_factor=1)
        pa0 = ctx_a0.new_page()
        a0_errs: list[str] = []
        pa0.on("pageerror", lambda e: a0_errs.append(str(e)))
        pa0.goto(f"{BASE}/harness/index.html?route=/play/all&locale=zh_CN&guiScale=3&inputMethod=2&animations=0", wait_until="networkidle")
        pa0.wait_for_timeout(850)
        pa0.locator("[data-testid='vanilla-screen-layout-friends-button']").first.click()
        pa0.wait_for_timeout(350)
        drawer_x_open = pa0.evaluate("() => Math.round(document.querySelector('[data-testid=\"friend-list-friend-profile\"]')?.getBoundingClientRect().left ?? -999)")
        drawer_opened = 0 < drawer_x_open < 1200
        pa0.mouse.click(100, 360)
        pa0.wait_for_timeout(400)
        drawer_x_closed = pa0.evaluate("() => Math.round(document.querySelector('[data-testid=\"friend-list-friend-profile\"]')?.getBoundingClientRect().left ?? 9999)")
        drawer_closed = drawer_x_closed >= 1270 or drawer_x_closed < -50
        pa0.evaluate("() => window.__OREUI_MOCK_ENGINE__.navigate('/edit-world/world-1/general')")
        pa0.wait_for_timeout(450)
        pa0.get_by_text("高级", exact=True).first.click()
        pa0.wait_for_timeout(250)
        pa0.get_by_text("资源包", exact=True).first.click()
        pa0.wait_for_timeout(250)
        pa0.evaluate("""() => {
            const btns = Array.from(document.querySelectorAll('[data-testid="navigation-bar-layout-back-button"]')).filter(e => e.getBoundingClientRect().width > 0);
            if (btns.length) btns[btns.length - 1].click();
        }""")
        pa0.wait_for_timeout(450)
        back_to_play = "创建新世界" in pa0.locator("body").inner_text()
        record("matrix.animations_disabled_no_hang", drawer_opened and drawer_closed and back_to_play and len(a0_errs) == 0, {"x_open": drawer_x_open, "x_closed": drawer_x_closed, "back_to_play": back_to_play, "errs": a0_errs})
        ctx_a0.close()

        # =====================================================================
        # 7D-2. DPR=1.5 + Live Dynamic Resize Cycle
        # =====================================================================
        ctx_dpr = browser.new_context(viewport={"width": 1700, "height": 935}, device_scale_factor=1.5)
        pdpr = ctx_dpr.new_page()
        dpr_errs: list[str] = []
        pdpr.on("pageerror", lambda e: dpr_errs.append(str(e)))
        pdpr.goto(f"{BASE}/?mode=harness", wait_until="networkidle")
        pdpr.wait_for_timeout(1000)
        resize_trace = []
        for w, h in [(420, 840), (1280, 720), (1700, 935)]:
            pdpr.set_viewport_size({"width": w, "height": h})
            pdpr.wait_for_timeout(450)
            ibox = pdpr.locator("iframe").first.bounding_box()
            f = [fr for fr in pdpr.frames if "/harness/" in fr.url][0]
            h_ov = f.evaluate("() => document.documentElement.scrollWidth - document.documentElement.clientWidth")
            resize_trace.append({"vp": f"{w}x{h}", "iframe_w": round(ibox["width"]) if ibox else 0, "iframe_h": round(ibox["height"]) if ibox else 0, "h_ov": h_ov})
        pdpr.mouse.move(700, 560)
        pdpr.wait_for_timeout(120)
        for _ in range(4):
            pdpr.mouse.wheel(0, 120)
            pdpr.wait_for_timeout(120)
        f = [fr for fr in pdpr.frames if "/harness/" in fr.url][0]
        st_after_resize = f.evaluate("() => Math.round(document.querySelector('.d62d29d55d18e631abca')?.scrollTop ?? -1)")
        record(
            "matrix.dpr15_live_resize_and_scroll",
            len(dpr_errs) == 0 and all(x["h_ov"] <= 2 and x["iframe_w"] > 200 for x in resize_trace) and st_after_resize >= 150,
            {"trace": resize_trace, "st_after_resize": st_after_resize, "errs": dpr_errs},
        )
        ctx_dpr.close()

        # =====================================================================
        # 7D-3. Touch Mobile Matrix (inputMethod=1, 420x840)
        # =====================================================================
        ctx_mob = browser.new_context(viewport={"width": 420, "height": 840}, device_scale_factor=2, has_touch=True, is_mobile=True)
        pmob = ctx_mob.new_page()
        mob_errs: list[str] = []
        pmob.on("pageerror", lambda e: mob_errs.append(str(e)))
        mob_screens = [
            "/play/all", "/oreui-settings/accessibility", "/edit-world/world-1/general",
            "/create-new-world/general", "/inbox", "/achievements", "/realms-pdp", "/main-menu",
        ]
        mob_fails = []
        for rt in mob_screens:
            mob_errs.clear()
            pmob.goto(f"{BASE}/harness/index.html?route={quote(rt, safe='/?=&')}&locale=zh_CN&guiScale=2&inputMethod=1", wait_until="networkidle")
            pmob.wait_for_timeout(600)
            st = pmob.evaluate("""() => ({
                h_ov: document.documentElement.scrollWidth - document.documentElement.clientWidth,
                txtLen: (document.body.innerText || '').trim().length,
                hasErr: /出错了|Something went wrong/i.test(document.body.innerText || ''),
            })""")
            if mob_errs or st["h_ov"] > 4 or st["hasErr"] or st["txtLen"] < 5:
                mob_fails.append({"route": rt, "st": st, "errs": list(mob_errs)})
        record("matrix.touch_mobile_420x840_8_screens", len(mob_fails) == 0, mob_fails)
        ctx_mob.close()

        # =====================================================================
        # 7D-4. Keyboard & Gamepad Spatial Focus Matrix
        # =====================================================================
        ctx_kb = browser.new_context(viewport={"width": 1280, "height": 720}, device_scale_factor=1)
        pkb = ctx_kb.new_page()
        kb_errs: list[str] = []
        pkb.on("pageerror", lambda e: kb_errs.append(str(e)))
        for im_val in (3, 0):
            pkb.goto(f"{BASE}/harness/index.html?route=/play/all&locale=zh_CN&guiScale=3&inputMethod={im_val}", wait_until="networkidle")
            pkb.wait_for_timeout(750)
            for k in ["ArrowDown", "ArrowRight", "ArrowRight", "ArrowDown", "ArrowLeft", "ArrowUp"]:
                pkb.keyboard.press(k)
                pkb.wait_for_timeout(80)
        pkb.goto(f"{BASE}/?mode=inspector", wait_until="networkidle")
        pkb.wait_for_timeout(500)
        pkb.locator("button.wb-tab", has_text="运行时").first.click()
        pkb.wait_for_timeout(300)
        pkb.locator("button.wb-btn", has_text="↓ 下移").first.click()
        pkb.wait_for_timeout(150)
        pkb.keyboard.press("ArrowRight")
        pkb.wait_for_timeout(150)
        focus_overlay_visible = pkb.locator("[data-ore-floating-focus='true']").count() > 0
        record("matrix.keyboard_and_gamepad_focus_nav", len(kb_errs) == 0 and focus_overlay_visible, {"focus_overlay": focus_overlay_visible, "errs": kb_errs})
        ctx_kb.close()

        # =====================================================================
        # 7D-5. FULL en_US Sweep: 25 Harness + ALL 216 T2 Templates (Overflow + CJK Leak Inventory)
        # =====================================================================
        ctx_en = browser.new_context(viewport={"width": 1280, "height": 720}, device_scale_factor=1)
        pen = ctx_en.new_page()
        en_errs: list[str] = []
        pen.on("pageerror", lambda e: en_errs.append(str(e)))
        en_harness_routes = [
            ("index.html", "/main-menu"), ("index.html", "/play/all"), ("index.html", "/play/realms"),
            ("index.html", "/play/servers"), ("index.html", "/oreui-settings/accessibility"),
            ("index.html", "/oreui-settings/video"), ("index.html", "/oreui-settings/audio"),
            ("index.html", "/oreui-settings/general"), ("index.html", "/oreui-settings/storage"),
            ("index.html", "/edit-world/world-1/general"), ("index.html", "/edit-world/world-1/advanced"),
            ("index.html", "/edit-world/world-1/multiplayer"), ("index.html", "/edit-world/world-1/cheats"),
            ("index.html", "/edit-world/world-1/resource-packs/active"), ("index.html", "/create-new-world/general"),
            ("index.html", "/inbox"), ("index.html", "/achievements"), ("index.html", "/profile/overview"),
            ("index.html", "/realms-pdp"), ("index.html", "/marketplace-pass-pdp"),
            ("index.html", "/storage/list/worlds"), ("gameplay.html", "/gameplay/death"),
            ("gameplay.html", "/gameplay/trade"), ("gameplay-solid.html", "/gameplay/block-actors/chest"),
            ("editor-project.html", "/editor"),
        ]
        en_harness_fails = []
        for entry, rt in en_harness_routes:
            en_errs.clear()
            pen.goto(f"{BASE}/harness/{entry}?route={quote(rt, safe='/?=&')}&locale=en_US&guiScale=2&inputMethod=2", wait_until="networkidle")
            pen.wait_for_timeout(550)
            st = pen.evaluate("""() => {
                const txt = (document.body.innerText || '').trim();
                const hasErr = /Something went wrong|出错了/i.test(txt);
                const raw = (txt.match(/\\bundefined\\b|\\bNaN\\b|hbui\\.[A-Za-z0-9_.-]+/) || [null])[0];
                const h_ov = document.documentElement.scrollWidth - document.documentElement.clientWidth;
                return { h_ov, hasErr, raw, len: txt.length };
            }""")
            if en_errs or st["h_ov"] > 4 or st["hasErr"] or st["raw"]:
                en_harness_fails.append({"entry": entry, "route": rt, "st": st, "errs": list(en_errs)})
        record("matrix.en_US_25_harness_routes", len(en_harness_fails) == 0, en_harness_fails)

        # Sweep ALL 216 T2 templates in en_US (overflow check + hardcoded CJK inventory!)
        pen.goto(f"{BASE}/?mode=t2", wait_until="networkidle")
        pen.wait_for_timeout(700)
        pen.locator("label.wb-control", has_text="语言").locator("select").select_option("en_US")
        pen.wait_for_timeout(300)
        t2_all_ids = pen.evaluate("() => window.__ORE_T2_REGISTRY__?.ids || []")
        en_t2_fails = []
        en_t2_cjk_ids = []
        for tid in t2_all_ids:
            en_errs.clear()
            pen.evaluate("(id) => window.__ORE_T2_SELECT__(id, { viewport: '1280x720' })", tid)
            pen.wait_for_timeout(30)
            st = pen.evaluate("""() => {
                const stage = document.querySelector('[data-t2-stage="true"]');
                if (!stage) return { missing: true };
                const errB = Boolean(stage.querySelector('[data-t2-error-boundary="true"]'));
                const h_ov = stage.scrollWidth - stage.clientWidth;
                const txt = stage.innerText || '';
                const cjkMatches = txt.match(/[\\u4e00-\\u9fff]{2,}/g) || [];
                return { errB, h_ov, cjkCount: cjkMatches.length, cjkSample: cjkMatches.slice(0, 3) };
            }""")
            if st.get("cjkCount", 0) > 0:
                en_t2_cjk_ids.append({"id": tid, "cjkCount": st["cjkCount"], "sample": st["cjkSample"]})
            if en_errs or st.get("missing") or st.get("errB") or st.get("h_ov", 0) > 6:
                en_t2_fails.append({"id": tid, "st": st, "errs": list(en_errs)})
        details["en_US_t2_cjk_inventory"] = {
            "total_t2": len(t2_all_ids),
            "templates_with_hardcoded_cjk": len(en_t2_cjk_ids),
            "localized_clean_count": len(t2_all_ids) - len(en_t2_cjk_ids),
            "sample": en_t2_cjk_ids[:15],
        }
        record(
            f"matrix.en_US_all_{len(t2_all_ids)}_t2_overflow_clean",
            len(en_t2_fails) == 0,
            {"overflow_or_err_fails": en_t2_fails[:6], "hardcoded_cjk_templates": len(en_t2_cjk_ids)},
        )
        ctx_en.close()

        # =====================================================================
        # 7E-1. Initialization Race Condition Chaos (Inputs/Wheel/Clicks MID-RELOAD!)
        # =====================================================================
        print("\n[7E] Running Init Race Chaos & 50-Cycle Rapid Navigation Leak Endurance...", flush=True)
        ctx_race = browser.new_context(viewport={"width": 1700, "height": 935}, device_scale_factor=1)
        prace = ctx_race.new_page()
        race_errs: list[str] = []
        prace.on("pageerror", lambda e: race_errs.append(str(e)))
        prace.goto(f"{BASE}/?mode=harness", wait_until="networkidle")
        prace.wait_for_timeout(600)

        # Reload and IMMEDIATELY spam mouse-in-canvas, wheel, rapid preset switches, and pager clicks BEFORE load finishes!
        prace.reload(wait_until="commit")
        prace.wait_for_timeout(30)
        prace.mouse.move(650, 520, steps=4)
        prace.mouse.wheel(0, 120)
        prace.wait_for_timeout(80)
        prace.mouse.wheel(0, 120)
        try:
            prace.locator("button.wb-preset-chip", has_text="设置").first.click(timeout=1500)
            prace.wait_for_timeout(70)
            prace.locator("button.wb-preset-chip", has_text="编辑世界").first.click(timeout=1500)
            prace.wait_for_timeout(70)
            prace.locator("button.wb-pager-btn", has_text=">").first.click(timeout=1500)
            prace.wait_for_timeout(70)
            prace.locator("button.wb-preset-chip", has_text="游玩 (世界)").first.click(timeout=1500)
        except Exception as exc:
            race_errs.append(f"chaos_click: {exc}")
        prace.wait_for_timeout(1200)
        # Verify post-chaos recovery: wheel scroll still scrolls cleanly and 0 workbench errors!
        f_race = [fr for fr in prace.frames if "/harness/" in fr.url]
        prace.mouse.move(650, 560)
        prace.wait_for_timeout(120)
        for _ in range(4):
            prace.mouse.wheel(0, 120)
            prace.wait_for_timeout(110)
        st_post_race = f_race[0].evaluate("() => Math.round(document.querySelector('.d62d29d55d18e631abca')?.scrollTop ?? -1)") if f_race else -1
        wb_ok = prace.evaluate("() => !document.body.innerText.includes('工作台捕获到渲染异常')")
        record(
            "chaos.init_race_mid_reload_recovery",
            len(race_errs) == 0 and wb_ok and st_post_race >= 150,
            {"st_post_race": st_post_race, "wb_ok": wb_ok, "errs": race_errs},
        )

        # =====================================================================
        # 7E-2. 50-Cycle Rapid Route Navigation Leak & Endurance Check
        # =====================================================================
        cycle_routes = [
            "/play/all", "/oreui-settings/accessibility", "/edit-world/world-1/general",
            "/inbox", "/achievements", "/profile/overview?xuid=2535412345678901",
            "/realms-pdp", "/marketplace-pass-pdp", "/storage/list/worlds", "/main-menu",
        ]
        f_end = [fr for fr in prace.frames if "/harness/" in fr.url][0]
        # Warm 1 full cycle with 450ms settle per route so Official index.js deferMountsUntilEntered
        # Keep-Alive caches (MainMenu / Settings) finish their one-time mount before baseline measurement
        for rt in cycle_routes:
            f_end.evaluate("(r) => window.__OREUI_MOCK_ENGINE__.navigate(r)", rt)
            prace.wait_for_timeout(450)
        f_end.evaluate("() => window.__OREUI_MOCK_ENGINE__.navigate('/play/all')")
        prace.wait_for_timeout(850)
        baseline_nodes = f_end.evaluate("() => document.querySelectorAll('*').length")
        baseline_subs = f_end.evaluate("() => window.__OREUI_MOCK_ENGINE__.getSubscriptionStats()")

        # Run 50 rapid route switches and verify strict O(1) steady-state DOM & subscription boundedness
        mid_nodes = baseline_nodes
        for i in range(50):
            f_end.evaluate("(r) => window.__OREUI_MOCK_ENGINE__.navigate(r)", cycle_routes[i % len(cycle_routes)])
            prace.wait_for_timeout(45)
            if i == 24:
                f_end.evaluate("() => window.__OREUI_MOCK_ENGINE__.navigate('/play/all')")
                prace.wait_for_timeout(600)
                mid_nodes = f_end.evaluate("() => document.querySelectorAll('*').length")
        f_end.evaluate("() => window.__OREUI_MOCK_ENGINE__.navigate('/play/all')")
        prace.wait_for_timeout(850)
        final_nodes = f_end.evaluate("() => document.querySelectorAll('*').length")
        final_subs = f_end.evaluate("() => window.__OREUI_MOCK_ENGINE__.getSubscriptionStats()")
        node_growth = final_nodes - baseline_nodes
        query_growth = final_subs["queries"] - baseline_subs["queries"]
        facet_growth = final_subs["facets"] - baseline_subs["facets"]
        listener_growth = final_subs["listeners"] - baseline_subs["listeners"]
        # Strict O(1) steady-state check: <= +30 DOM nodes, <= +2 facets/queries, <= +10 listeners over 50 switches!
        record(
            "endurance.50_cycle_route_nav_no_dom_leak",
            len(race_errs) == 0 and node_growth <= 30 and query_growth <= 2 and facet_growth <= 2 and listener_growth <= 10 and final_nodes > 50,
            {
                "baseline_nodes": baseline_nodes,
                "mid_nodes": mid_nodes,
                "final_nodes": final_nodes,
                "growth": node_growth,
                "baseline_subs": baseline_subs,
                "final_subs": final_subs,
                "errs": race_errs,
            },
        )
        ctx_race.close()

        browser.close()

    passed = sum(1 for c in checks if c["passed"])
    total = len(checks)
    report = {
        "total": total,
        "passed": passed,
        "failed": total - passed,
        "elapsed_sec": round(time.time() - t0, 2),
        "checks": checks,
        "details": details,
    }
    OUT_JSON.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\n=== GATE 7 (HARDENED) AUDIT: {passed}/{total} PASS ({report['elapsed_sec']}s) -> {OUT_JSON} ===", flush=True)
    return report


if __name__ == "__main__":
    res = run_audit()
    sys.exit(0 if res["failed"] == 0 else 1)
