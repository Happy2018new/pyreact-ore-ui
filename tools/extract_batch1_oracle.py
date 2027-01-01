#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Official Bedrock 1.26.71 Batch 1 (`Play` & `CreateNewWorld`) Live Oracle Extractor.

100% live Edge `:4173/harness/index.html` extraction (zero synthetic HTML), reusing
`tools/extract_checkpoint_a_oracle.py` primitives and emitting the exact same manifest
schema under `.runtime/batch1_oracle/`:
  - `graph_manifest.json` (16 PC states: Play Worlds grid/list/4x, Realms own/joined,
    Servers hero + Add Server, CreateNewWorld all 7 tabs + bottom + Seed Templates)
  - `touch/manifest.json` (8 Touch states at 1260x720@2x `inputMethod=1`)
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
OUT_ROOT = REPO_ROOT / ".runtime" / "batch1_oracle"
STATES_DIR = OUT_ROOT / "states"


def build_batch1_pc_plan() -> List[oracle.StateSpec]:
    return [
        # ---- 1. Play (/play/*) ----
        oracle.StateSpec(
            state_id="play_worlds_grid",
            group="play",
            route="/play/all",
            description="Play Worlds tab (4-col grid @ 1260x720 2x PC)",
            is_chrome_canonical=True,
        ),
        oracle.StateSpec(
            state_id="play_worlds_list",
            group="play",
            route="/play/all",
            description="Play Worlds tab switched to list view (@ 1260x720 2x PC)",
            actions=[
                {"op": "click_testid", "testid": "all-worlds-layout-button", "wait_ms": 280},
                {"op": "park_mouse", "wait_ms": 80},
            ],
            parent_state="play_worlds_grid",
            edge_label="click:all-worlds-layout-button",
        ),
        oracle.StateSpec(
            state_id="play_worlds_grid_4x",
            group="play",
            route="/play/all",
            description="Play Worlds tab (3-col grid @ 1920x1080 4x PC)",
            viewport=(1920, 1080),
            gui_scale=4,
            parent_state="play_worlds_grid",
            edge_label="viewport:4x_1920x1080",
        ),
        oracle.StateSpec(
            state_id="play_worlds_social_drawer",
            group="play",
            route="/play/all",
            description="Play Worlds -> Social Drawer (People tab)",
            actions=[
                {"op": "click_testid", "testid": "vanilla-screen-layout-friends-button", "wait_ms": 320},
                {"op": "park_mouse", "wait_ms": 80},
            ],
            parent_state="play_worlds_grid",
            edge_label="click:vanilla-screen-layout-friends-button",
        ),
        oracle.StateSpec(
            state_id="play_worlds_social_friend_menu",
            group="play",
            route="/play/all",
            description="Play Worlds -> Social Drawer -> Friend Options modal (AlexCrafter 的选项)",
            actions=[
                {"op": "click_testid", "testid": "vanilla-screen-layout-friends-button", "wait_ms": 320},
                {"op": "click_testid", "testid": "player-list-item-options-button", "wait_ms": 320},
                {"op": "park_mouse", "wait_ms": 80},
            ],
            parent_state="play_worlds_social_drawer",
            edge_label="click:player-list-item-options-button",
        ),
        oracle.StateSpec(
            state_id="play_worlds_exp_modal",
            group="play",
            route="/play/all",
            description="Play Worlds -> Experimental World confirm modal (是否加载实验世界？)",
            actions=[
                {"op": "click_testid", "testid": "multiplayer-world-card-primary-action-5", "wait_ms": 320},
                {"op": "park_mouse", "wait_ms": 80},
            ],
            parent_state="play_worlds_grid",
            edge_label="click:multiplayer-world-card-primary-action-5",
        ),
        oracle.StateSpec(
            state_id="play_realms",
            group="play",
            route="/play/realms",
            description="Play Realms tab (owned realm-1 selected @ 1260x720 2x PC)",
            parent_state="play_worlds_grid",
            edge_label="tab:realms",
        ),
        oracle.StateSpec(
            state_id="play_realms_joined",
            group="play",
            route="/play/realms",
            description="Play Realms tab (joined realm-2 selected @ 1260x720 2x PC)",
            actions=[
                {"op": "click_testid", "testid": "realm-list-item-joined-realm", "wait_ms": 280},
                {"op": "park_mouse", "wait_ms": 80},
            ],
            parent_state="play_realms",
            edge_label="click:realm-list-item-joined-realm",
        ),
        oracle.StateSpec(
            state_id="play_realms_add_join_modal",
            group="play",
            route="/play/realms",
            description="Play Realms -> Add/Join Realm modal (选项 添加一项 Realms 订阅服务 加入现有的 Realm)",
            actions=[
                {"op": "click_testid", "testid": "realm-add-join-button", "wait_ms": 320},
                {"op": "park_mouse", "wait_ms": 80},
            ],
            parent_state="play_realms",
            edge_label="click:realm-add-join-button",
        ),
        oracle.StateSpec(
            state_id="play_servers",
            group="play",
            route="/play/servers",
            description="Play Servers tab (SNOWBALL SHOWDOWN hero + 4 featured cards + actions)",
            parent_state="play_worlds_grid",
            edge_label="tab:servers",
        ),
        oracle.StateSpec(
            state_id="play_servers_add",
            group="play",
            route="/play/servers/add",
            description="Play Servers -> Add External Server form (/play/servers/add)",
            parent_state="play_servers",
            edge_label="click:添加服务器",
        ),
        # ---- 2. CreateNewWorld (/create-new-world/*) ----
        oracle.StateSpec(
            state_id="cnw_general",
            group="create_new_world",
            route="/create-new-world/general",
            description="CreateNewWorld General tab",
            is_chrome_canonical=True,
        ),
        oracle.StateSpec(
            state_id="cnw_general_social_drawer",
            group="create_new_world",
            route="/create-new-world/general",
            description="CreateNewWorld General -> Social Drawer (People tab)",
            actions=[
                {"op": "click_testid", "testid": "vanilla-screen-layout-friends-button", "wait_ms": 320},
                {"op": "park_mouse", "wait_ms": 80},
            ],
            parent_state="cnw_general",
            edge_label="click:vanilla-screen-layout-friends-button",
        ),
        oracle.StateSpec(
            state_id="cnw_advanced",
            group="create_new_world",
            route="/create-new-world/advanced",
            description="CreateNewWorld Advanced tab (top: World Seed + Templates + toggles)",
            parent_state="cnw_general",
            edge_label="sidebar:advanced",
        ),
        oracle.StateSpec(
            state_id="cnw_advanced_bottom",
            group="create_new_world",
            route="/create-new-world/advanced",
            description="CreateNewWorld Advanced tab scrolled bottom (Simulation Distance)",
            actions=[
                {"op": "scroll_right_bottom", "wait_ms": 220},
                {"op": "park_mouse", "wait_ms": 80},
            ],
            parent_state="cnw_advanced",
            edge_label="scroll:bottom",
        ),
        oracle.StateSpec(
            state_id="cnw_multiplayer",
            group="create_new_world",
            route="/create-new-world/multiplayer",
            description="CreateNewWorld Multiplayer tab",
            parent_state="cnw_general",
            edge_label="sidebar:multiplayer",
        ),
        oracle.StateSpec(
            state_id="cnw_cheats",
            group="create_new_world",
            route="/create-new-world/cheats",
            description="CreateNewWorld Cheats tab",
            parent_state="cnw_general",
            edge_label="sidebar:cheats",
        ),
        oracle.StateSpec(
            state_id="cnw_resource_packs",
            group="create_new_world",
            route="/create-new-world/resource-packs",
            description="CreateNewWorld Resource Packs tab (Active)",
            actions=[
                {"op": "click_testid", "testid": "tab-active", "wait_ms": 280},
                {"op": "park_mouse", "wait_ms": 80},
            ],
            parent_state="cnw_general",
            edge_label="sidebar:resource-packs",
        ),
        oracle.StateSpec(
            state_id="cnw_behavior_packs",
            group="create_new_world",
            route="/create-new-world/behavior-packs",
            description="CreateNewWorld Behavior Packs tab (Active)",
            actions=[
                {"op": "click_testid", "testid": "tab-active", "wait_ms": 280},
                {"op": "park_mouse", "wait_ms": 80},
            ],
            parent_state="cnw_general",
            edge_label="sidebar:behavior-packs",
        ),
        oracle.StateSpec(
            state_id="cnw_experimental",
            group="create_new_world",
            route="/create-new-world/experimental",
            description="CreateNewWorld Experimental tab",
            parent_state="cnw_general",
            edge_label="sidebar:experimental",
        ),
        oracle.StateSpec(
            state_id="cnw_experimental_confirm_modal",
            group="create_new_world",
            route="/create-new-world/experimental",
            description="CreateNewWorld Experimental -> Confirm modal (你确定吗？ 取消并返回)",
            actions=[
                {"op": "click_text", "text": "村民交易平衡调整", "exact": True, "min_x": 200, "wait_ms": 320},
                {"op": "park_mouse", "wait_ms": 80},
            ],
            parent_state="cnw_experimental",
            edge_label="click:村民交易平衡调整",
        ),
        oracle.StateSpec(
            state_id="cnw_seed_templates",
            group="create_new_world",
            route="/create-new-world/seed-templates",
            description="CreateNewWorld Seed Templates picker (/create-new-world/seed-templates)",
            parent_state="cnw_advanced",
            edge_label="click:范本",
        ),
    ]


def build_batch1_touch_plan() -> List[oracle.StateSpec]:
    return [
        oracle.StateSpec(
            state_id="play_worlds_grid",
            group="play",
            route="/play/all",
            description="Touch Play Worlds grid (no [ ] hints, touch scroll)",
            input_method=1,
        ),
        oracle.StateSpec(
            state_id="play_worlds_list",
            group="play",
            route="/play/all",
            description="Touch Play Worlds list view",
            input_method=1,
            actions=[
                {"op": "click_testid", "testid": "all-worlds-layout-button", "wait_ms": 280},
                {"op": "park_mouse", "wait_ms": 80},
            ],
        ),
        oracle.StateSpec(
            state_id="play_realms",
            group="play",
            route="/play/realms",
            description="Touch Play Realms detail view",
            input_method=1,
        ),
        oracle.StateSpec(
            state_id="play_servers",
            group="play",
            route="/play/servers",
            description="Touch Play Servers view",
            input_method=1,
        ),
        oracle.StateSpec(
            state_id="play_servers_add",
            group="play",
            route="/play/servers/add",
            description="Touch Add External Server form",
            input_method=1,
        ),
        oracle.StateSpec(
            state_id="cnw_general",
            group="create_new_world",
            route="/create-new-world/general",
            description="Touch CreateNewWorld General tab",
            input_method=1,
        ),
        oracle.StateSpec(
            state_id="cnw_advanced",
            group="create_new_world",
            route="/create-new-world/advanced",
            description="Touch CreateNewWorld Advanced tab",
            input_method=1,
        ),
        oracle.StateSpec(
            state_id="cnw_seed_templates",
            group="create_new_world",
            route="/create-new-world/seed-templates",
            description="Touch CreateNewWorld Seed Templates",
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
            if tver["mouse_scrollbar_count"] != 0:
                raise RuntimeError(f"Touch check failed on {spec.state_id}: mouse_scrollbar={tver['mouse_scrollbar_count']}")
            if tver["key_hint_count"] != 0:
                raise RuntimeError(f"Touch check failed on {spec.state_id}: key_hint={tver['key_hint_count']}")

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
                f"  [touch {idx:02d}/{len(touch_specs)}] {spec.state_id:<28s} txt={len(text_nodes):<3d} "
                f"ms=0 kh=0 parity={'OK' if layout_parity_ok else 'FAIL'}",
                flush=True,
            )

        manifest = {
            "schema_version": "1.0",
            "bedrock_version": "1.26.71",
            "batch": "batch1_play_cnw",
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


def run_extraction(skip_causal: bool = False, state_filter: Optional[set[str]] = None, touch_only: bool = False) -> Dict[str, Any]:
    t0 = time.monotonic()
    OUT_ROOT.mkdir(parents=True, exist_ok=True)
    if (not touch_only) and state_filter is None and STATES_DIR.exists():
        shutil.rmtree(STATES_DIR, ignore_errors=True)
    STATES_DIR.mkdir(parents=True, exist_ok=True)

    plan = [] if touch_only else build_batch1_pc_plan()
    if state_filter is not None and not touch_only:
        plan = [s for s in plan if s.state_id in state_filter]

    with oracle.EphemeralHarnessServer():
        with sync_playwright() as pw:
            browser = masks.launch_browser(pw)
            full_page = browser.new_page(device_scale_factor=1)
            base_page = browser.new_page(device_scale_factor=1)
            base_page.add_init_script(oracle.HIDE_WEB_GLYPHS)
            causal_page = browser.new_page(device_scale_factor=1)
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
                            max_fresh_probes=24 if spec.is_chrome_canonical else 16,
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
                        f"  [{idx:02d}/{len(plan)}] {spec.state_id:<28s} sig={cap['state_sig'][:10]} "
                        f"txt={node['text_node_count']:<3d} ctrl={node['controls_probed']}/{node['controls_discovered']:<2d} "
                        f"({time.monotonic() - st_t0:.1f}s)",
                        flush=True,
                    )

                manifest: Dict[str, Any] = {}
                if not touch_only:
                    typo_specs = oracle.compile_typography_specs(per_state_texts)
                    typo_path = OUT_ROOT / "typography_specs.json"
                    typo_path.write_text(json.dumps(typo_specs, ensure_ascii=False, indent=2), encoding="utf-8")

                    manifest = {
                        "schema_version": "1.0",
                        "bedrock_version": "1.26.71",
                        "batch": "batch1_play_cnw",
                        "primary_viewport": [1260, 720],
                        "primary_gui_scale": 2,
                        "primary_input_method": 2,
                        "locale": "zh_CN",
                        "elapsed_seconds": round(time.monotonic() - t0, 2),
                        "stats": {
                            "planned_states": len(plan),
                            "unique_states_captured": len(nodes),
                            "layout_parity_failures": layout_parity_failures,
                            "total_text_leaves": typo_specs["total_text_leaves_analyzed"],
                        },
                        "nodes": nodes,
                        "edges": edges,
                    }
                    mpath = OUT_ROOT / "graph_manifest.json"
                    mpath.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
                    print(f"[done] Wrote {mpath} ({len(nodes)} PC states)", flush=True)

                touch_specs = build_batch1_touch_plan()
                if state_filter is not None:
                    touch_specs = [s for s in touch_specs if s.state_id in state_filter]
                if touch_specs:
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
    parser.add_argument("--states", default="")
    args = parser.parse_args()
    st_filter = {s.strip() for s in args.states.split(",") if s.strip()} if args.states else None
    run_extraction(skip_causal=args.skip_causal, state_filter=st_filter, touch_only=args.touch_only)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
