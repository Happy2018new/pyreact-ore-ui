#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Official Bedrock 1.26.71 Batch 2 Live Oracle Extractor.

100% live Edge `:4173/harness/index.html` extraction (zero synthetic HTML), reusing
`tools/extract_checkpoint_a_oracle.py` primitives and emitting the exact same manifest
schema under `.runtime/batch2_oracle/`:
  - `graph_manifest.json` (33 PC states across all 7 Batch 2 groups: main_menu,
    misc_and_overlays, pre_start, new_player_path, sign_in_and_account,
    disconnected_and_errors, storage)
  - `touch/manifest.json` (10 Touch states at 1260x720@2x `inputMethod=1`)
  - `typography_specs.json`
  - `states/<state_id>/{official_full.png, official_base.png, text_nodes.json, controls_causal.json}`
"""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import sys
import time
from pathlib import Path
from typing import Any, Dict, List, Optional

from playwright.sync_api import sync_playwright

TOOLS_DIR = Path(__file__).resolve().parent
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

import extract_checkpoint_a_oracle as oracle
import extract_hover_and_anim_masks as masks

REPO_ROOT = oracle.REPO_ROOT
OUT_ROOT = REPO_ROOT / ".runtime" / "batch2_oracle"
STATES_DIR = OUT_ROOT / "states"


def build_batch2_pc_plan() -> List[oracle.StateSpec]:
    return [
        # ---- 1. Main Menu & Global Overlays ----
        oracle.StateSpec(
            state_id="main_menu",
            group="main_menu",
            route="/main-menu",
            description="Main Menu (/main-menu @ 1260x720 2x PC)",
            is_chrome_canonical=True,
        ),
        oracle.StateSpec(
            state_id="main_menu_social_drawer",
            group="main_menu",
            route="/main-menu",
            description="Main Menu -> Social Drawer overlay",
            actions=[
                {"op": "click_testid", "testid": "main-menu-social-button", "wait_ms": 340},
                {"op": "park_mouse", "wait_ms": 80},
            ],
            parent_state="main_menu",
            edge_label="click:main-menu-social-button",
        ),
        oracle.StateSpec(
            state_id="idle_route",
            group="misc_and_overlays",
            route="/idle-route",
            description="Idle Route overlay (/idle-route @ 1260x720 2x PC)",
        ),
        # ---- 2. Pre-Start ----
        oracle.StateSpec(
            state_id="pre_start_accessibility",
            group="pre_start",
            route="/pre-start/accessibility-settings",
            description="Pre-Start Accessibility Settings (/pre-start/accessibility-settings)",
        ),
        oracle.StateSpec(
            state_id="pre_start_screen_size",
            group="pre_start",
            route="/pre-start/screen-size",
            description="Pre-Start Screen Safe Zone (/pre-start/screen-size)",
        ),
        oracle.StateSpec(
            state_id="pre_start_platform_sign_in",
            group="pre_start",
            route="/pre-start/platform-sign-in",
            description="Pre-Start Platform Sign-In (/pre-start/platform-sign-in)",
        ),
        oracle.StateSpec(
            state_id="pre_start_msa_profile",
            group="pre_start",
            route="/pre-start/msa-profile",
            description="Pre-Start MSA Profile (/pre-start/msa-profile)",
        ),
        oracle.StateSpec(
            state_id="pre_start_first_time_sign_in",
            group="pre_start",
            route="/pre-start/first-time-sign-in",
            description="Pre-Start First Time Sign-In (/pre-start/first-time-sign-in)",
        ),
        # ---- 3. New Player Path ----
        oracle.StateSpec(
            state_id="npp_mode",
            group="new_player_path",
            route="/new-player-path/mode",
            description="New Player Path Mode selector (/new-player-path/mode)",
            is_chrome_canonical=True,
        ),
        oracle.StateSpec(
            state_id="npp_tutorial",
            group="new_player_path",
            route="/new-player-path/tutorial",
            description="New Player Path Tutorial survey (/new-player-path/tutorial)",
            parent_state="npp_mode",
            edge_label="route:tutorial",
        ),
        oracle.StateSpec(
            state_id="npp_survival_difficulty",
            group="new_player_path",
            route="/new-player-path/survival/difficulty",
            description="New Player Path Survival Difficulty (/new-player-path/survival/difficulty)",
            parent_state="npp_mode",
            edge_label="click:survival",
        ),
        oracle.StateSpec(
            state_id="npp_character_selector",
            group="new_player_path",
            route="/new-player-path/character-selector/0/2",
            description="New Player Path Character Selector (/new-player-path/character-selector/0/2)",
            parent_state="npp_survival_difficulty",
            edge_label="route:character-selector",
        ),
        oracle.StateSpec(
            state_id="npp_touch_control_selection",
            group="new_player_path",
            route="/new-player-path/0/2/touch-control-selection",
            description="New Player Path Touch Control Selection (/new-player-path/0/2/touch-control-selection)",
            parent_state="npp_character_selector",
            edge_label="route:touch-control-selection",
        ),
        oracle.StateSpec(
            state_id="npp_sign_in",
            group="new_player_path",
            route="/new-player-path/sign-in/0/2",
            description="New Player Path Sign-In (/new-player-path/sign-in/0/2)",
            parent_state="npp_survival_difficulty",
            edge_label="route:sign-in",
        ),
        oracle.StateSpec(
            state_id="npp_summary_survival",
            group="new_player_path",
            route="/new-player-path/summary/0/2",
            description="New Player Path Summary Survival (/new-player-path/summary/0/2)",
            parent_state="npp_character_selector",
            edge_label="route:summary/0/2",
        ),
        oracle.StateSpec(
            state_id="npp_summary_creative",
            group="new_player_path",
            route="/new-player-path/summary/1/2",
            description="New Player Path Summary Creative (/new-player-path/summary/1/2)",
            parent_state="npp_mode",
            edge_label="route:summary/1/2",
        ),
        # ---- 4. Sign-In & Account ----
        oracle.StateSpec(
            state_id="msa_profile",
            group="sign_in_and_account",
            route="/msa-profile",
            description="MSA Profile (/msa-profile)",
        ),
        oracle.StateSpec(
            state_id="sign_in_achievements",
            group="sign_in_and_account",
            route="/sign-in-achievements",
            description="Sign-In Achievements offer (/sign-in-achievements)",
        ),
        oracle.StateSpec(
            state_id="sign_in_add_friend",
            group="sign_in_and_account",
            route="/sign-in-add-friend",
            description="Sign-In Add Friend offer (/sign-in-add-friend)",
        ),
        oracle.StateSpec(
            state_id="sign_in_dressing_room",
            group="sign_in_and_account",
            route="/sign-in-dressing-room",
            description="Sign-In Dressing Room offer (/sign-in-dressing-room)",
        ),
        oracle.StateSpec(
            state_id="sign_in_marketplace",
            group="sign_in_and_account",
            route="/sign-in-marketplace",
            description="Sign-In Marketplace offer (/sign-in-marketplace)",
        ),
        oracle.StateSpec(
            state_id="sign_in_worlds_friends_servers",
            group="sign_in_and_account",
            route="/sign-in-worlds-friends-servers",
            description="Sign-In Worlds/Friends/Servers offer (/sign-in-worlds-friends-servers)",
        ),
        oracle.StateSpec(
            state_id="first_time_sign_in",
            group="sign_in_and_account",
            route="/first-time-sign-in",
            description="First Time Sign-In (/first-time-sign-in)",
        ),
        oracle.StateSpec(
            state_id="account_unlink",
            group="sign_in_and_account",
            route="/account-unlink",
            description="Account Unlink modal (/account-unlink)",
        ),
        # ---- 5. Disconnected & Errors ----
        oracle.StateSpec(
            state_id="player_banned_modal",
            group="disconnected_and_errors",
            route="/player-banned-modal",
            description="Player Banned modal (/player-banned-modal)",
        ),
        oracle.StateSpec(
            state_id="player_report",
            group="disconnected_and_errors",
            route="/player-report?gamertag=AlexCrafter&isFriend=true&xuid=2535498765432100",
            description="Player Report screen (/player-report)",
        ),
        oracle.StateSpec(
            state_id="disconnected",
            group="disconnected_and_errors",
            route="/disconnected",
            description="Disconnected error screen (/disconnected)",
        ),
        oracle.StateSpec(
            state_id="disconnected_details",
            group="disconnected_and_errors",
            route="/disconnected/details",
            description="Disconnected Error Details (/disconnected/details)",
            parent_state="disconnected",
            edge_label="route:details",
        ),
        # ---- 6. Storage ----
        oracle.StateSpec(
            state_id="storage_manage_world",
            group="storage",
            route="/storage/manage/world/world-2",
            description="Storage Manage World (/storage/manage/world/world-2)",
        ),
        oracle.StateSpec(
            state_id="storage_manage_world_delete_modal",
            group="storage",
            route="/storage/manage/world/world-2",
            description="Storage Manage World -> Delete confirmation modal",
            actions=[
                {"op": "click_testid", "testid": "manage-world-storage-delete-button", "wait_ms": 320},
                {"op": "park_mouse", "wait_ms": 80},
            ],
            parent_state="storage_manage_world",
            edge_label="click:manage-world-storage-delete-button",
        ),
        oracle.StateSpec(
            state_id="storage_list_worlds",
            group="storage",
            route="/storage/list/worlds",
            description="Storage List Worlds (/storage/list/worlds)",
            is_chrome_canonical=True,
        ),
        oracle.StateSpec(
            state_id="storage_list_worlds_all_selected",
            group="storage",
            route="/storage/list/worlds",
            description="Storage List Worlds -> Select All (/storage/list/worlds)",
            actions=[
                {"op": "click_testid", "testid": "select-all-button", "wait_ms": 280},
                {"op": "park_mouse", "wait_ms": 80},
            ],
            parent_state="storage_list_worlds",
            edge_label="click:select-all-button",
        ),
        oracle.StateSpec(
            state_id="storage_list_resource_packs",
            group="storage",
            route="/storage/list/resourcePacks",
            description="Storage List Resource Packs (/storage/list/resourcePacks)",
            parent_state="storage_list_worlds",
            edge_label="route:resourcePacks",
        ),
        oracle.StateSpec(
            state_id="storage_list_music_empty",
            group="storage",
            route="/storage/list/music",
            description="Storage List Music empty state (/storage/list/music)",
            parent_state="storage_list_worlds",
            edge_label="route:music",
        ),
        oracle.StateSpec(
            state_id="storage_list_legacy_empty",
            group="storage",
            route="/storage/list/legacyWorlds",
            description="Storage List Legacy Worlds empty state (/storage/list/legacyWorlds)",
            parent_state="storage_list_worlds",
            edge_label="route:legacyWorlds",
        ),
        oracle.StateSpec(
            state_id="storage_manage_old_world",
            group="storage",
            route="/storage/manage/legacyWorlds/world-2",
            description="Storage Manage Old World convert (/storage/manage/legacyWorlds/world-2)",
        ),
        oracle.StateSpec(
            state_id="storage_manage_old_world_converting",
            group="storage",
            route="/storage/manage/legacyWorlds/world-2",
            description="Storage Manage Old World -> Converting progress modal",
            actions=[
                {"op": "click_testid", "testid": "manage-old-world-storage-primary-action", "wait_ms": 320},
                {"op": "park_mouse", "wait_ms": 80},
            ],
            parent_state="storage_manage_old_world",
            edge_label="click:manage-old-world-storage-primary-action",
        ),
        oracle.StateSpec(
            state_id="storage_conversion_result",
            group="storage",
            route="/storage/conversion-result/legacyWorlds/world-2",
            description="Storage Conversion Result (/storage/conversion-result/legacyWorlds/world-2)",
        ),
    ]


def build_batch2_touch_plan() -> List[oracle.StateSpec]:
    return [
        oracle.StateSpec(
            state_id="main_menu",
            group="main_menu",
            route="/main-menu",
            description="Touch Main Menu",
            input_method=1,
        ),
        oracle.StateSpec(
            state_id="pre_start_accessibility",
            group="pre_start",
            route="/pre-start/accessibility-settings",
            description="Touch Pre-Start Accessibility",
            input_method=1,
        ),
        oracle.StateSpec(
            state_id="pre_start_screen_size",
            group="pre_start",
            route="/pre-start/screen-size",
            description="Touch Pre-Start Screen Size",
            input_method=1,
        ),
        oracle.StateSpec(
            state_id="npp_mode",
            group="new_player_path",
            route="/new-player-path/mode",
            description="Touch New Player Path Mode",
            input_method=1,
        ),
        oracle.StateSpec(
            state_id="npp_survival_difficulty",
            group="new_player_path",
            route="/new-player-path/survival/difficulty",
            description="Touch New Player Path Difficulty",
            input_method=1,
        ),
        oracle.StateSpec(
            state_id="npp_summary_survival",
            group="new_player_path",
            route="/new-player-path/summary/0/2",
            description="Touch New Player Path Summary",
            input_method=1,
        ),
        oracle.StateSpec(
            state_id="sign_in_achievements",
            group="sign_in_and_account",
            route="/sign-in-achievements",
            description="Touch Sign-In Achievements",
            input_method=1,
        ),
        oracle.StateSpec(
            state_id="disconnected",
            group="disconnected_and_errors",
            route="/disconnected",
            description="Touch Disconnected",
            input_method=1,
        ),
        oracle.StateSpec(
            state_id="storage_list_worlds",
            group="storage",
            route="/storage/list/worlds",
            description="Touch Storage List Worlds",
            input_method=1,
        ),
        oracle.StateSpec(
            state_id="storage_manage_world",
            group="storage",
            route="/storage/manage/world/world-2",
            description="Touch Storage Manage World",
            input_method=1,
        ),
    ]


def _extract_touch_batch(browser, touch_specs: List[oracle.StateSpec]) -> Dict[str, Any]:
    t0 = time.monotonic()
    touch_root = OUT_ROOT / "touch"
    states_dir = touch_root / "states"
    if states_dir.exists():
        shutil.rmtree(states_dir, ignore_errors=True)
    states_dir.mkdir(parents=True, exist_ok=True)

    full_page = browser.new_page(viewport={"width": 1260, "height": 720}, device_scale_factor=1)
    base_page = browser.new_page(viewport={"width": 1260, "height": 720}, device_scale_factor=1)
    full_page.add_init_script(oracle.FROZEN_MOCK_DATE_INIT_SCRIPT)
    base_page.add_init_script(oracle.FROZEN_MOCK_DATE_INIT_SCRIPT)
    full_page.add_init_script(oracle.TOUCH_INPUT_INIT_SCRIPT)
    base_page.add_init_script(oracle.TOUCH_INPUT_INIT_SCRIPT)
    base_page.add_init_script(oracle.HIDE_WEB_GLYPHS)

    nodes: List[Dict[str, Any]] = []
    try:
        for idx, spec in enumerate(touch_specs, 1):
            st_dir = states_dir / spec.state_id
            st_dir.mkdir(parents=True, exist_ok=True)
            oracle.replay_spec_on_page(full_page, spec, animations=0, wait_networkidle=True)
            oracle.replay_spec_on_page(base_page, spec, animations=0, wait_networkidle=True)
            if not base_page.locator("#ore-audit-no-glyphs").count():
                raise RuntimeError(f"Missing #ore-audit-no-glyphs on Touch {spec.state_id}")

            meta = full_page.evaluate(oracle.READ_ROUTER_AND_TOUCH_JS)
            tver = meta["touch_dom_verified"]
            text_nodes = full_page.evaluate(oracle.EXTRACT_TEXT_NODES_JS, spec.gui_scale)
            base_text_nodes = base_page.evaluate(oracle.EXTRACT_TEXT_NODES_JS, spec.gui_scale)
            layout_parity_ok = len(text_nodes) == len(base_text_nodes) and all(
                a["text"] == b["text"] and abs(a["x"] - b["x"]) <= 0.5 and abs(a["y"] - b["y"]) <= 0.5
                for a, b in zip(text_nodes, base_text_nodes)
            )
            full_png = st_dir / "official_full.png"
            base_png = st_dir / "official_base.png"
            text_json = st_dir / "text_nodes.json"
            full_page.screenshot(path=str(full_png))
            base_page.screenshot(path=str(base_png))
            text_json.write_text(json.dumps(text_nodes, ensure_ascii=False, indent=2), encoding="utf-8")

            sig_raw = json.dumps(
                {
                    "env": "Touch",
                    "route": meta["actualRoute"],
                    "texts": [[t["text"], round(t["x"]), round(t["y"])] for t in text_nodes],
                },
                ensure_ascii=False,
                sort_keys=True,
                separators=(",", ":"),
            )
            sig = hashlib.sha256(sig_raw.encode("utf-8")).hexdigest()[:20]
            nodes.append({
                "state_id": spec.state_id,
                "state_sig": sig,
                "env": "Touch",
                "group": spec.group,
                "description": spec.description,
                "route_requested": spec.route,
                "route_actual": meta["actualRoute"],
                "viewport": list(spec.viewport),
                "gui_scale": spec.gui_scale,
                "input_method": 1,
                "in_game": spec.in_game,
                "actions": spec.actions,
                "layout_parity_ok": layout_parity_ok,
                "text_node_count": len(text_nodes),
                "touch_dom_verified": tver,
                "files": {
                    "official_full_png": str(full_png.relative_to(REPO_ROOT)).replace("\\", "/"),
                    "official_base_png": str(base_png.relative_to(REPO_ROOT)).replace("\\", "/"),
                    "text_nodes_json": str(text_json.relative_to(REPO_ROOT)).replace("\\", "/"),
                },
            })
            print(
                f"  [touch {idx:02d}/{len(touch_specs)}] {spec.state_id:<32s} txt={len(text_nodes):<3d} "
                f"parity={'OK' if layout_parity_ok else 'FAIL'}",
                flush=True,
            )

        manifest = {
            "schema_version": "1.0",
            "bedrock_version": "1.26.71",
            "batch": "batch2_core_menus",
            "env": "Touch",
            "viewport": [1260, 720],
            "gui_scale": 2,
            "input_method": 1,
            "locale": "zh_CN",
            "elapsed_seconds": round(time.monotonic() - t0, 2),
            "nodes": nodes,
        }
        mpath = touch_root / "manifest.json"
        mpath.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"[touch] Wrote {mpath} ({len(nodes)} states)", flush=True)
        return manifest
    finally:
        for pg in (full_page, base_page):
            try:
                pg.close()
            except Exception:
                pass


def run_extraction(
    skip_causal: bool = False,
    state_filter: Optional[set[str]] = None,
    touch_only: bool = False,
    merge: bool = False,
) -> Dict[str, Any]:
    t0 = time.monotonic()
    OUT_ROOT.mkdir(parents=True, exist_ok=True)
    if (not touch_only) and state_filter is None and STATES_DIR.exists():
        shutil.rmtree(STATES_DIR, ignore_errors=True)
    STATES_DIR.mkdir(parents=True, exist_ok=True)

    full_plan = build_batch2_pc_plan()
    plan = [] if touch_only else list(full_plan)
    if state_filter is not None and not touch_only:
        plan = [s for s in plan if s.state_id in state_filter]

    with oracle.EphemeralHarnessServer():
        with sync_playwright() as pw:
            browser = masks.launch_browser(pw)
            full_page = browser.new_page(device_scale_factor=1)
            full_page.add_init_script(oracle.FROZEN_MOCK_DATE_INIT_SCRIPT)
            base_page = browser.new_page(device_scale_factor=1)
            base_page.add_init_script(oracle.FROZEN_MOCK_DATE_INIT_SCRIPT)
            base_page.add_init_script(oracle.HIDE_WEB_GLYPHS)
            causal_page = browser.new_page(device_scale_factor=1)
            causal_page.add_init_script(oracle.FROZEN_MOCK_DATE_INIT_SCRIPT)
            try:
                nodes: List[Dict[str, Any]] = []
                edges: List[Dict[str, Any]] = []
                per_state_texts: Dict[str, List[Dict[str, Any]]] = {}
                chrome_causal_cache: Dict[Any, Any] = {}
                layout_parity_failures: List[str] = []

                for idx, spec in enumerate(plan, 1):
                    st_t0 = time.monotonic()
                    state_dir = STATES_DIR / spec.state_id
                    cap = oracle.capture_state_visuals_and_text(full_page, base_page, spec, state_dir)
                    if not cap["layout_parity_ok"]:
                        layout_parity_failures.append(spec.state_id)
                    per_state_texts[spec.state_id] = cap["text_nodes"]

                    if skip_causal:
                        causal_rows: List[Dict[str, Any]] = []
                        (state_dir / "controls_causal.json").write_text("[]", encoding="utf-8")
                    else:
                        causal_rows = oracle.probe_controls_causal(
                            causal_page,
                            spec,
                            cap["discovered_controls"],
                            chrome_causal_cache,
                            state_dir,
                            max_fresh_probes=20 if spec.is_chrome_canonical else 14,
                        )

                    node = {
                        "state_id": spec.state_id,
                        "state_sig": cap["state_sig"],
                        "group": spec.group,
                        "description": spec.description,
                        "route_requested": spec.route,
                        "route_actual": cap["meta"]["actualRoute"],
                        "viewport": list(spec.viewport),
                        "gui_scale": spec.gui_scale,
                        "input_method": spec.input_method,
                        "in_game": spec.in_game,
                        "actions": spec.actions,
                        "layout_parity_ok": cap["layout_parity_ok"],
                        "text_node_count": cap["text_node_count"],
                        "controls_discovered": len(cap["discovered_controls"]),
                        "controls_probed": sum(1 for r in causal_rows if r.get("probed")),
                        "controls_dom_changed": sum(1 for r in causal_rows if r.get("dom_changed")),
                        "files": {
                            **cap["files"],
                            "controls_causal_json": str((state_dir / "controls_causal.json").relative_to(REPO_ROOT)).replace("\\", "/"),
                        },
                    }
                    nodes.append(node)
                    if spec.parent_state:
                        edges.append({
                            "from": spec.parent_state,
                            "to": spec.state_id,
                            "action": spec.edge_label,
                            "deduplicated_cycle": False,
                            "state_sig": cap["state_sig"],
                        })
                    print(
                        f"  [{idx:02d}/{len(plan)}] {spec.state_id:<32s} sig={cap['state_sig'][:10]} "
                        f"txt={node['text_node_count']:<3d} ctrl={node['controls_probed']}/{node['controls_discovered']:<2d} "
                        f"({time.monotonic() - st_t0:.1f}s)",
                        flush=True,
                    )

                manifest: Dict[str, Any] = {}
                if not touch_only:
                    mpath = OUT_ROOT / "graph_manifest.json"
                    if merge and mpath.is_file():
                        old_m = json.loads(mpath.read_text(encoding="utf-8"))
                        by_id = {n["state_id"]: n for n in (old_m.get("nodes") or [])}
                        for n in nodes:
                            by_id[n["state_id"]] = n
                        ordered_ids = [s.state_id for s in full_plan]
                        merged_nodes = [by_id[sid] for sid in ordered_ids if sid in by_id]
                        edge_by_to = {e["to"]: e for e in (old_m.get("edges") or [])}
                        for e in edges:
                            edge_by_to[e["to"]] = e
                        merged_edges = [edge_by_to[s.state_id] for s in full_plan if s.state_id in edge_by_to]
                        nodes = merged_nodes
                        edges = merged_edges
                        for n in nodes:
                            tp = REPO_ROOT / n["files"]["text_nodes_json"]
                            if n["state_id"] not in per_state_texts and tp.is_file():
                                per_state_texts[n["state_id"]] = json.loads(tp.read_text(encoding="utf-8"))
                    typo_specs = oracle.compile_typography_specs(per_state_texts)
                    typo_path = OUT_ROOT / "typography_specs.json"
                    typo_path.write_text(json.dumps(typo_specs, ensure_ascii=False, indent=2), encoding="utf-8")

                    manifest = {
                        "schema_version": "1.0",
                        "bedrock_version": "1.26.71",
                        "batch": "batch2_core_menus",
                        "primary_viewport": [1260, 720],
                        "primary_gui_scale": 2,
                        "primary_input_method": 2,
                        "locale": "zh_CN",
                        "elapsed_seconds": round(time.monotonic() - t0, 2),
                        "stats": {
                            "planned_states": len(full_plan) if merge else len(plan),
                            "unique_states_captured": len(nodes),
                            "layout_parity_failures": layout_parity_failures,
                            "total_text_leaves": typo_specs["total_text_leaves_analyzed"],
                        },
                        "nodes": nodes,
                        "edges": edges,
                    }
                    mpath.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
                    print(f"[done] Wrote {mpath} ({len(nodes)} PC states)", flush=True)

                touch_specs = build_batch2_touch_plan()
                if state_filter is not None:
                    touch_specs = [s for s in touch_specs if s.state_id in state_filter]
                if touch_specs and not merge:
                    _extract_touch_batch(browser, touch_specs)
                return manifest
            finally:
                for pg in (full_page, base_page, causal_page):
                    try:
                        pg.close()
                    except Exception:
                        pass
                browser.close()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--skip-causal", action="store_true")
    parser.add_argument("--touch-only", action="store_true")
    parser.add_argument("--merge", action="store_true")
    parser.add_argument("--states", default="")
    args = parser.parse_args()
    st_filter = {s.strip() for s in args.states.split(",") if s.strip()} if args.states else None
    run_extraction(skip_causal=args.skip_causal, state_filter=st_filter, touch_only=args.touch_only, merge=args.merge)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
