#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Runtime Proxy Missing-Field & Static Protocol Schema Auditor for Ore UI Official Harness.

Crawls ALL unique Official Harness routes with `?auditSchema=1` so `cohtml_mock_engine.js`
instruments every Facet and Query return object with a deep read-tracking Proxy, catching
100% of missing properties, case-mismatches (e.g. gamertag vs gamerTag), undefined fields,
and unpopulated facets/queries that official Bedrock 1.26.71 JS bundles actually consume!
"""
from __future__ import annotations

import json
import re
import sys
import time
from collections import defaultdict
from pathlib import Path
from urllib.parse import quote

from playwright.sync_api import sync_playwright

BASE = "http://127.0.0.1:4173"
REPO_ROOT = Path(__file__).resolve().parents[2]
SCREENS_JSON = REPO_ROOT / "docs" / "inventory" / "screens_t2.json"
OUT_PATH = Path(
    r"C:\Users\Happy2018new\.gemini\antigravity\brain\b88543f8-2321-4824-adf0-64c431b59501\scratch\pre_step7\runtime_proxy_schema_report.json"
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


def main() -> int:
    t0 = time.time()
    payload = json.loads(SCREENS_JSON.read_text(encoding="utf-8"))
    screens = payload.get("screens", [])

    # Build deduplicated route list (skipping upstream deprecated <routerdefault / /None)
    targets = []
    seen = set()
    extras = [
        ("index.html", "/main-menu"),
        ("index.html", "/play/all"),
        ("index.html", "/play/realms"),
        ("index.html", "/play/servers"),
        ("index.html", "/oreui-settings/accessibility"),
        ("index.html", "/oreui-settings/video"),
        ("index.html", "/oreui-settings/audio"),
        ("index.html", "/edit-world/world-1/general"),
        ("index.html", "/edit-world/world-1/cheats"),
        ("index.html", "/edit-world/world-1/resource-packs"),
        ("index.html", "/edit-world/world-1/behavior-packs"),
        ("index.html", "/edit-world/world-1/experimental"),
        ("index.html", "/inbox"),
        ("index.html", "/message/msg-news-1/inst-news-1"),
        ("index.html", "/realms-pdp"),
        ("index.html", "/realms-plan-picker"),
        ("index.html", "/marketplace-pass-pdp"),
        ("index.html", "/achievements"),
        ("index.html", "/profile/overview"),
        ("index.html", "/storage-management/worlds"),
        ("index.html", "/realms-stories"),
        ("gameplay.html", "/gameplay/death"),
        ("gameplay.html", "/gameplay/trade"),
        ("gameplay.html", "/gameplay/data-driven?screenId=minecraft:custom_form"),
        ("gameplay-solid.html", "/gameplay/block-actors/chest"),
        ("gameplay-solid.html", "/gameplay/block-actors/furnace"),
        ("gameplay-solid.html", "/gameplay/block-actors/anvil"),
        ("gameplay-solid.html", "/gameplay/block-actors/loom"),
        ("gameplay-solid.html", "/gameplay/inventory"),
        ("editor-project.html", "/editor"),
        ("editor-menu.html", "/editor-menu/play/projects"),
    ]
    for e, r in extras:
        if (e, r) not in seen:
            seen.add((e, r))
            targets.append((e, r))

    allowed = {"index.html", "gameplay.html", "gameplay-solid.html", "editor-menu.html", "editor-project.html"}
    for s in screens:
        e = str(s.get("entry_html", "index.html")).replace("/hbui/", "").strip()
        if e not in allowed:
            continue
        pat = str(s.get("route_pattern", ""))
        if not pat or pat.startswith("<") or pat == "None":
            continue
        r = materialize_route(pat)
        if (e, r) not in seen:
            seen.add((e, r))
            targets.append((e, r))

    print(f"Running Runtime Proxy Schema Probe across {len(targets)} routes...", flush=True)

    missing_facets_routes = defaultdict(list)
    missing_fields_routes = defaultdict(list)
    undefined_fields_routes = defaultdict(list)

    with sync_playwright() as p:
        browser = p.chromium.launch(channel="msedge", headless=True)
        context = browser.new_context(viewport={"width": 1280, "height": 720}, device_scale_factor=1)
        page = context.new_page()

        for i, (entry, route) in enumerate(targets, 1):
            gs = 3 if entry == "index.html" else 2
            url = f"{BASE}/harness/{entry}?route={quote(route, safe='')}&locale=zh_CN&guiScale={gs}&inputMethod=2&auditSchema=1"
            try:
                page.goto(url, wait_until="domcontentloaded", timeout=12000)
                page.wait_for_timeout(420)
                # Also open Social Drawer on /play/all to probe social drawer fields!
                if route == "/play/all":
                    btn = page.locator("[data-testid='vanilla-screen-layout-friends-button']")
                    if btn.count() > 0:
                        btn.first.click()
                        page.wait_for_timeout(350)
                aud = page.evaluate("() => window.__OREUI_MOCK_ENGINE__ && window.__OREUI_MOCK_ENGINE__.getSchemaAudit ? window.__OREUI_MOCK_ENGINE__.getSchemaAudit() : null")
                if aud:
                    tag = f"{entry}:{route}"
                    for f in aud.get("missingFacets", []):
                        missing_facets_routes[f].append(tag)
                    for k in aud.get("missingFields", {}).keys():
                        missing_fields_routes[k].append(tag)
                    for k in aud.get("undefinedFields", {}).keys():
                        undefined_fields_routes[k].append(tag)
            except Exception as exc:
                print(f"  [ERR] {entry} {route}: {exc}", flush=True)
            if i % 30 == 0:
                print(f"  [{i}/{len(targets)}] missingFacets={len(missing_facets_routes)}, missingFields={len(missing_fields_routes)}, undefinedFields={len(undefined_fields_routes)}", flush=True)

        browser.close()

    # Group missing fields by root facet/query
    grouped_fields = defaultdict(list)
    for field_path, routes in sorted(missing_fields_routes.items()):
        # Split root facet name (e.g. vanilla.inbox.inboxMessages[].foo -> vanilla.inbox)
        parts = field_path.split(".")
        root = ".".join(parts[:2]) if len(parts) >= 2 else parts[0]
        grouped_fields[root].append({"path": field_path, "route_count": len(routes), "sample_routes": routes[:3]})

    report = {
        "routes_probed": len(targets),
        "elapsed_sec": round(time.time() - t0, 1),
        "missing_facets_count": len(missing_facets_routes),
        "missing_fields_count": len(missing_fields_routes),
        "undefined_fields_count": len(undefined_fields_routes),
        "missing_facets": {k: {"route_count": len(v), "sample_routes": v[:3]} for k, v in sorted(missing_facets_routes.items())},
        "missing_fields_by_root": dict(grouped_fields),
        "undefined_fields": {k: {"route_count": len(v), "sample_routes": v[:3]} for k, v in sorted(undefined_fields_routes.items())},
    }
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\n=== RUNTIME PROXY SCHEMA PROBE DONE in {report['elapsed_sec']}s ===", flush=True)
    print(f"missingFacets={report['missing_facets_count']}, missingFields={report['missing_fields_count']}, undefinedFields={report['undefined_fields_count']}", flush=True)
    print("Top missing facets:", list(report["missing_facets"].keys())[:20], flush=True)
    print(f"Saved: {OUT_PATH}", flush=True)
    return 0 if (report["missing_facets_count"] == 0 and report["missing_fields_count"] == 0) else 1


if __name__ == "__main__":
    sys.exit(main())
