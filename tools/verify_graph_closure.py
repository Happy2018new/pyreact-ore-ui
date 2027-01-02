# -*- coding: utf-8 -*-
"""Graph Closure Audit: Independent Overlay-Edge Closure & Live 2-Hop Discovery (Python 2.7).

Closes the 2 structural blind spots exposed by Play -> Social Drawer -> `...` (silent drop):
  1. Pass A (Static Oracle Graph Closure):
     Scans every host group in `graph_manifest.json` + `controls_causal.json`. Whenever a
     probed enabled control triggers an in-scope overlay (drawer / modal / dropdown / menu /
     `?socialDrawerTab=`), asserts that the SAME host group (not merely a different host
     sharing the same component!) has a registered successor state covering that overlay.
  2. Pass B (Live Independent 2-Hop Overlay Discovery in Pyreact Headless):
     Mounts each registered host template in PC (`inputMethod=2`) and Touch (`inputMethod=1`),
     triggers its reachable overlays (Social Drawer on every host, world modals, dropdowns,
     etc.), independently discovers EVERY visible enabled interactive control strictly ABOVE
     the overlay scrim layer, clicks each one, and asserts real observable mutation
     (`texts_changed` OR `pix_changed` OR `overlay_dismissed` OR `host_call_recorded`).
     Sound-only clicks (`sounds > 0` with zero visual/text/host-call effect) immediately FAIL
     as `OVERLAY_INNER_DEAD_CONTROL`!
"""

import argparse
import json
import os
import sys
import time

_TOOLS_DIR = os.path.dirname(os.path.abspath(__file__))
_OREUI_REPO = os.path.dirname(_TOOLS_DIR)
for _p in (_TOOLS_DIR, _OREUI_REPO):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from verify_headless_oreui import (
    OreUiHeadlessSession,
    _is_effectively_visible,
    _node_rect_logical,
    _to_unicode_path,
)

_OVERLAY_KINDS = set([
    "drawer_trigger",
    "modal_trigger",
    "menu_trigger",
    "dropdown",
])


def _load_json(path):
    with open(_to_unicode_path(path), "rb") as f:
        return json.loads(f.read().decode("utf-8"))


def _to_json_safe(obj):
    if isinstance(obj, dict):
        return dict((_to_json_safe(k), _to_json_safe(v)) for k, v in obj.items())
    if isinstance(obj, (list, tuple)):
        return [_to_json_safe(x) for x in obj]
    if str is bytes and isinstance(obj, bytes):
        return obj.decode("utf-8", "replace")
    return obj


def _write_json(path, data):
    p = _to_unicode_path(path)
    d = os.path.dirname(p)
    if d and not os.path.isdir(d):
        os.makedirs(d)
    safe = _to_json_safe(data)
    with open(p, "wb") as f:
        f.write(json.dumps(safe, ensure_ascii=False, indent=2, sort_keys=True).encode("utf-8"))


def _safe_print(msg):
    try:
        sys.stdout.write(str(msg) + "\n")
    except Exception:
        sys.stdout.write(repr(msg) + "\n")
    sys.stdout.flush()


def _u(v):
    if v is None:
        return ""
    if str is bytes and type(v).__name__ == "unicode":
        return v.encode("utf-8")
    return str(v)


def _normalize_host_group(group, route):
    g = _u(group)
    r = _u(route)
    if g == "social_drawer":
        if "/edit-world/" in r:
            return "edit_world"
        if "/create-new-world/" in r:
            return "create_new_world"
        if "/play/" in r:
            return "play"
        return "edit_world"
    if g == "edit_world_responsive":
        return "edit_world"
    return g


def _classify_overlay_edge(ctrl):
    """Return overlay family tag if this causal edge opens an in-scope overlay, else None."""
    kind = _u(ctrl.get("kind"))
    testid = _u(ctrl.get("testid"))
    text = _u(ctrl.get("text"))
    rb = _u(ctrl.get("route_before"))
    ra = _u(ctrl.get("route_after"))
    new_texts = list(ctrl.get("new_texts") or ())
    dom_delta = int(ctrl.get("dom_count_delta") or 0)

    if "?socialDrawerTab=" in ra or "&socialDrawerTab=" in ra or "friends-button" in testid:
        return "social_drawer"
    if kind == "drawer_trigger":
        return "drawer:" + (testid or text or "unnamed")
    if kind == "dropdown" and dom_delta > 0:
        return "dropdown:" + (testid or text or "unnamed")
    if kind in ("modal_trigger", "menu_trigger"):
        return "modal:" + (testid or text or "unnamed")
    # Also catch unnamed modal triggers that inject a modal without changing base route
    if ra == rb and dom_delta >= 25 and new_texts:
        # Exclude simple tab switches or pack list expansions that stay inline
        if kind not in ("tab", "sidebar_tab", "accordion", "button"):
            return "overlay:" + (testid or text or "unnamed")
    return None


def _node_covers_overlay(node, overlay_tag, ctrl):
    """Check whether `node` in the same host group covers the reached `overlay_tag`."""
    sid = _u(node.get("state_id")).lower()
    ra = _u(node.get("route_actual") or node.get("route"))
    edge = _u(node.get("edge_label")).lower()
    desc = _u(node.get("description")).lower()
    actions = _u(json.dumps(node.get("actions") or [], ensure_ascii=False)).lower()

    if overlay_tag == "social_drawer":
        return ("social_drawer" in sid) or ("socialdrawertab=" in ra.lower())
    if overlay_tag.startswith("dropdown:"):
        tid = _u(ctrl.get("testid")).lower()
        txt = _u(ctrl.get("text")).lower()
        return (bool(tid) and (tid in actions or tid in edge)) or (bool(txt) and (txt in actions or txt in edge))
    if overlay_tag.startswith("modal:") or overlay_tag.startswith("drawer:") or overlay_tag.startswith("overlay:"):
        tid = _u(ctrl.get("testid")).lower()
        txt = _u(ctrl.get("text")).lower()
        if tid and (tid in actions or tid in edge or tid in sid):
            return True
        if txt and (txt in actions or txt in desc):
            return True
        joined = " ".join([sid, edge, desc])
        if ("modal" in joined or "warning" in joined or "options" in joined) and ctrl.get("new_texts"):
            for nt in ctrl["new_texts"][:4]:
                nts = _u(nt).strip().lower()
                if len(nts) >= 3 and nts in joined:
                    return True
    return False


def audit_static_oracle_closure(oracle_dir, group_filter=None):
    """Pass A: Verify every host group's causal overlay triggers have a same-host successor node."""
    manifest_path = os.path.join(_to_unicode_path(oracle_dir), "graph_manifest.json")
    if not os.path.isfile(manifest_path):
        return {
            "passed": False,
            "error": "Missing graph_manifest.json: %s" % manifest_path,
            "hosts": {},
            "unclosed_edges": [],
        }
    manifest = _load_json(manifest_path)
    nodes = list(manifest.get("nodes") or ())
    nodes_by_host = {}
    for n in nodes:
        hg = _normalize_host_group(n.get("group"), n.get("route_actual") or n.get("route"))
        nodes_by_host.setdefault(hg, []).append(n)

    unclosed = []
    checked_edges = []
    seen_host_overlay = set()

    for n in nodes:
        if group_filter and n.get("group") != group_filter:
            continue
        hg = _normalize_host_group(n.get("group"), n.get("route_actual") or n.get("route"))
        causal_rel = (n.get("files") or {}).get("controls_causal_json")
        if not causal_rel:
            continue
        cpath = os.path.join(_to_unicode_path(_OREUI_REPO), _to_unicode_path(causal_rel))
        if not os.path.isfile(cpath):
            continue
        controls = _load_json(cpath)
        for ctrl in controls:
            if not ctrl.get("probed") or not ctrl.get("dom_changed") or ctrl.get("disabled"):
                continue
            ov_tag = _classify_overlay_edge(ctrl)
            if ov_tag is None:
                continue
            dedup_key = (hg, ov_tag)
            if dedup_key in seen_host_overlay:
                continue
            seen_host_overlay.add(dedup_key)

            host_nodes = nodes_by_host.get(hg, [])
            covering = [
                hn["state_id"] for hn in host_nodes
                if hn["state_id"] != n["state_id"] and _node_covers_overlay(hn, ov_tag, ctrl)
            ]
            rec = {
                "host_group": hg,
                "source_state": n["state_id"],
                "overlay_tag": ov_tag,
                "testid": ctrl.get("testid") or "",
                "text": ctrl.get("text") or "",
                "route_after": ctrl.get("route_after") or "",
                "covered_by": covering,
                "closed": bool(covering),
            }
            checked_edges.append(rec)
            if not covering:
                rec["reason"] = "UNCLOSED_OVERLAY_EDGE"
                rec["sample_new_texts"] = (ctrl.get("new_texts") or [])[:6]
                unclosed.append(rec)

    return {
        "passed": len(unclosed) == 0,
        "oracle_dir": oracle_dir,
        "checked_edges_count": len(checked_edges),
        "unclosed_count": len(unclosed),
        "checked_edges": checked_edges,
        "unclosed_edges": unclosed,
    }


def _collect_live_host_specs(oracle_dir, group_filter=None):
    """Determine which live Pyreact host templates to audit based on the oracle's groups."""
    manifest_path = os.path.join(_to_unicode_path(oracle_dir), "graph_manifest.json")
    groups = set()
    if os.path.isfile(manifest_path):
        for n in (_load_json(manifest_path).get("nodes") or ()):
            groups.add(_normalize_host_group(n.get("group"), n.get("route_actual") or n.get("route")))
    if group_filter:
        groups = set([_normalize_host_group(group_filter, "")])

    specs = []
    if "play" in groups:
        specs.append(("play_worlds__social_drawer", "play", "play_all", "social_drawer", (1260, 720, 2.0), 4))
        specs.append(("play_realms__social_drawer", "play", "play_realms", "social_drawer", (1260, 720, 2.0), 4))
        specs.append(("play_servers__social_drawer", "play", "play_servers", "social_drawer", (1260, 720, 2.0), 4))
        specs.append(("play_worlds__exp_modal", "play", "play_all", "play_exp_modal", (1260, 720, 2.0), 3))
        specs.append(("play_worlds__lan_modal", "play", "play_all", "play_lan_modal", (1260, 720, 2.0), 3))
    if "create_new_world" in groups:
        specs.append(("cnw_general__social_drawer", "create_new_world", "cnw_general", "social_drawer", (1260, 720, 2.0), 4))
        specs.append(("cnw_advanced__simdist_dropdown", "create_new_world", "cnw_advanced", "simdist_dropdown", (1000, 720, 2.0), 5))
        specs.append(("cnw_experimental__confirm_modal", "create_new_world", "cnw_experimental", "exp_confirm_modal", (1260, 720, 2.0), 3))
    if "edit_world" in groups:
        specs.append(("ew_general__social_drawer", "edit_world", "ew_general", "social_drawer", (1260, 720, 2.0), 4))
        specs.append(("ew_general__delete_modal", "edit_world", "ew_general", "ew_delete_modal", (1260, 720, 2.0), 3))
        specs.append(("ew_advanced__simdist_dropdown", "edit_world", "ew_advanced", "simdist_dropdown", (1000, 720, 2.0), 5))
        specs.append(("ew_experimental__confirm_modal", "edit_world", "ew_experimental", "exp_confirm_modal", (1260, 720, 2.0), 3))
    if "settings_main" in groups:
        specs.append(("settings_acc__reset_modal", "settings_main", "settings_acc", "settings_reset_modal", (1260, 720, 2.0), 3))
    if "settings_ingame" in groups:
        specs.append(("settings_ingame__creative_modal", "settings_ingame", "settings_ingame_game", "settings_creative_modal", (1260, 720, 2.0), 3))
    if "main_menu" in groups:
        specs.append(("main_menu__social_drawer", "main_menu", "main_menu", "main_menu_social_drawer", (1260, 720, 2.0), 4))
    if "storage" in groups:
        specs.append(("storage_manage_world__delete_modal", "storage", "storage_manage_world", "storage_delete_modal", (1260, 720, 2.0), 3))
        specs.append(("storage_list__delete_modal", "storage", "storage_list_worlds", "storage_list_delete_modal", (1260, 720, 2.0), 3))
    if "disconnected_and_errors" in groups:
        specs.append(("player_report__friend_confirm_modal", "disconnected_and_errors", "player_report", "already_open_modal", (1260, 720, 2.0), 3))
    return specs


def _mount_host_for_closure(hl, host_key):
    from verify_closed_loop import _mount_fresh_screen, _scroll_right_pane
    if host_key == "play_all":
        from oreui.templates.play_screen import PlayTemplate
        _mount_fresh_screen(hl, PlayTemplate(initialTab="all", initialViewMode="grid"))
    elif host_key == "play_realms":
        from oreui.templates.play_screen import PlayTemplate
        _mount_fresh_screen(hl, PlayTemplate(initialTab="realms"))
    elif host_key == "play_servers":
        from oreui.templates.play_screen import PlayTemplate
        _mount_fresh_screen(hl, PlayTemplate(initialTab="servers"))
    elif host_key == "cnw_general":
        from oreui.templates.create_new_world import CreateNewWorldTemplate
        _mount_fresh_screen(hl, CreateNewWorldTemplate(initialTab="general"))
    elif host_key == "cnw_advanced":
        from oreui.templates.create_new_world import CreateNewWorldTemplate
        _mount_fresh_screen(hl, CreateNewWorldTemplate(initialTab="advanced"))
        _scroll_right_pane(hl, 100.0)
    elif host_key == "cnw_experimental":
        from oreui.templates.create_new_world import CreateNewWorldTemplate
        _mount_fresh_screen(hl, CreateNewWorldTemplate(initialTab="experimental"))
    elif host_key == "ew_general":
        from oreui.templates.worlds_edit import EditWorldTemplate
        _mount_fresh_screen(hl, EditWorldTemplate(worldId="world-2", initialTab="general"))
    elif host_key == "ew_advanced":
        from oreui.templates.worlds_edit import EditWorldTemplate
        _mount_fresh_screen(hl, EditWorldTemplate(worldId="world-2", initialTab="advanced"))
        _scroll_right_pane(hl, 100.0)
    elif host_key == "ew_experimental":
        from oreui.templates.worlds_edit import EditWorldTemplate
        _mount_fresh_screen(hl, EditWorldTemplate(worldId="world-2", initialTab="experimental"))
    elif host_key == "settings_acc":
        from oreui.templates.settings_screen import SettingsTemplate
        _mount_fresh_screen(hl, SettingsTemplate(initialCategory="accessibility", inGame=False))
        _scroll_right_pane(hl, 100.0)
    elif host_key == "settings_ingame_game":
        from oreui.templates.settings_screen import SettingsTemplate
        _mount_fresh_screen(hl, SettingsTemplate(initialCategory="game", inGame=True))
    elif host_key == "main_menu":
        from oreui.screens.main_menu import MainMenuScreen
        _mount_fresh_screen(hl, MainMenuScreen())
    elif host_key == "storage_manage_world":
        from oreui.screens.storage import StorageManageWorldScreen
        _mount_fresh_screen(hl, StorageManageWorldScreen(worldId="world-2"))
    elif host_key == "storage_list_worlds":
        from oreui.screens.storage import StorageListScreen
        _mount_fresh_screen(hl, StorageListScreen(categoryType="worlds"))
    elif host_key == "player_report":
        from oreui.screens.account_and_errors import PlayerReportScreen
        _mount_fresh_screen(hl, PlayerReportScreen(gamertag="AlexCrafter", xuid="2535498765432100", isFriend=True))
    else:
        raise ValueError("Unknown closure host_key: %s" % host_key)


def _open_overlay_for_closure(hl, overlay_kind):
    from verify_closed_loop import (
        _click_header_social_button,
        _click_text,
        _park_mouse,
    )
    if overlay_kind == "social_drawer":
        _click_header_social_button(hl)
    elif overlay_kind == "main_menu_social_drawer":
        _click_text(hl, u"社交", exact=False, min_x_logical=300.0)
    elif overlay_kind == "play_exp_modal":
        _click_text(hl, u"失落神殿", exact=False, min_x_logical=0.0)
    elif overlay_kind == "play_lan_modal":
        _click_text(hl, u"局域网", exact=False, min_x_logical=0.0)
    elif overlay_kind == "simdist_dropdown":
        _click_text(hl, u"8 个区块", exact=True, min_x_logical=150.0)
    elif overlay_kind == "ew_delete_modal":
        _click_text(hl, u"删除世界", exact=True, min_x_logical=150.0)
    elif overlay_kind == "settings_reset_modal":
        _click_text(hl, u"重置为默认", exact=True, min_x_logical=150.0)
    elif overlay_kind == "exp_confirm_modal":
        _click_text(hl, u"村民交易平衡调整", exact=True, min_x_logical=150.0)
    elif overlay_kind == "settings_creative_modal":
        _click_text(hl, u"创造", exact=True, min_x_logical=150.0)
    elif overlay_kind == "storage_delete_modal":
        _click_text(hl, u"删除世界", exact=True, min_x_logical=0.0)
    elif overlay_kind == "storage_list_delete_modal":
        _click_text(hl, u"全选", exact=True, min_x_logical=0.0)
        _click_text(hl, u"删除 (4)", exact=True, min_x_logical=0.0)
    elif overlay_kind == "already_open_modal":
        pass
    else:
        raise ValueError("Unknown overlay_kind: %s" % overlay_kind)
    _park_mouse(hl)


def _discover_overlay_controls(hl):
    """Independently discover EVERY visible enabled interactive control strictly ABOVE the overlay scrim."""
    from verify_closed_loop import (
        _detect_overlay_scrim_layer,
        _index_tree_with_parents,
        _is_already_selected_sidebar_tab,
    )
    tree = hl.dump_tree()
    by_path, _parent_of, _clip_of, layer_of = _index_tree_with_parents(tree)
    scale = float(hl.gui_scale)
    vp_w = float(hl.res["phys_width"]) / scale
    vp_h = float(hl.res["phys_height"]) / scale
    scrim_layer = _detect_overlay_scrim_layer(by_path, layer_of, vp_w, vp_h)
    if scrim_layer is None:
        return None, []

    controls = []
    seen_coords = set()
    for path, n in sorted(by_path.items()):
        if n.get("type") not in ("button", "slider", "edit_box"):
            continue
        if not _is_effectively_visible(n) or n.get("enabled") is False:
            continue
        if "shield_shard" in path or "ore_touch_shield" in path:
            continue
        lay = int(layer_of.get(path, n.get("layer", 0)))
        if lay < scrim_layer:
            continue
        gx, gy, gw, gh = _node_rect_logical(n)
        if gw < 4.0 or gh < 4.0:
            continue
        cx_l = gx + gw * 0.5
        cy_l = gy + gh * 0.5
        if cx_l < 1.0 or cy_l < 1.0 or cx_l > vp_w - 1.0 or cy_l > vp_h - 1.0:
            continue
        px, py = hl.logical_to_phys(cx_l, cy_l)
        # Skip already-selected active tab (intentionally silent no-op)
        if _is_already_selected_sidebar_tab(hl, px, py, "tab", "", hit=n, tree_index=(by_path, _parent_of, _clip_of, layer_of)):
            continue
        # Ensure this control is actually hit-testable at its center (not occluded by a sibling)
        ht = hl.session.hit_test(cx_l, cy_l)
        if isinstance(ht, dict) and ht.get("path"):
            hp = ht["path"]
            if hp != path and (not hp.startswith(path + "/")) and (not path.startswith(hp + "/")):
                continue
        ck = (int(round(px / 4.0)), int(round(py / 4.0)))
        if ck in seen_coords:
            continue
        seen_coords.add(ck)
        controls.append({
            "path": path,
            "type": n.get("type"),
            # play.json/social_cold: the tutorial consumes the click without
            # activating the player options underneath it.
            "blocks_click": n.get("name", "").startswith("ftue_coachmark_bubble__"),
            "layer": lay,
            "logical_rect": [round(gx, 1), round(gy, 1), round(gw, 1), round(gh, 1)],
            "click_px": [round(px, 1), round(py, 1)],
        })
    return scrim_layer, controls


def audit_live_2hop_overlays(oracle_dir, envs=("pc", "touch"), group_filter=None):
    """Pass B: Independently open each host overlay and probe EVERY inner control for real mutation."""
    from verify_closed_loop import _park_mouse, _snapshot_causal_sig

    host_specs = _collect_live_host_specs(oracle_dir, group_filter=group_filter)
    cases = []
    dead_all = []
    probed_total = 0

    for env in envs:
        is_touch = (env == "touch")
        by_res = {}
        res_order = []
        for sp in host_specs:
            rkey = sp[4]
            if rkey not in by_res:
                by_res[rkey] = []
                res_order.append(rkey)
            by_res[rkey].append(sp)

        for rkey in res_order:
            rw, rh, rsc = rkey
            with OreUiHeadlessSession(
                res={"phys_width": rw, "phys_height": rh, "gui_scale": rsc},
                touch_mode=is_touch,
                animations_enabled=False,
                oracle_bg=False,
            ) as hl:
                from oreui.core._notifications import reset_notification_queues
                from oreui.tokens.harness_fixtures import clear_host_calls, get_host_calls
                for case_id, host_group, host_key, overlay_kind, _res_t, min_ctrls in by_res[rkey]:
                    full_id = "%s__%s" % (env, case_id)
                    _mount_host_for_closure(hl, host_key)
                    _open_overlay_for_closure(hl, overlay_kind)
                    scrim_layer, inner_ctrls = _discover_overlay_controls(hl)
                    if scrim_layer is None or len(inner_ctrls) < int(min_ctrls):
                        rec = {
                            "case_id": full_id,
                            "host_group": host_group,
                            "env": env,
                            "passed": False,
                            "reason": "OVERLAY_MISSING_EXPECTED_CONTROLS(found=%d,min=%d,scrim=%s)" % (
                                len(inner_ctrls), int(min_ctrls), str(scrim_layer),
                            ),
                            "scrim_layer": scrim_layer,
                            "probed": 0,
                            "dead": [],
                        }
                        cases.append(rec)
                        dead_all.append(rec)
                        continue

                    case_dead = []
                    case_probed = 0
                    for idx, ctrl in enumerate(inner_ctrls):
                        if idx > 0:
                            _mount_host_for_closure(hl, host_key)
                            _open_overlay_for_closure(hl, overlay_kind)
                        reset_notification_queues()
                        clear_host_calls()
                        hl.clear_sounds()
                        before = _snapshot_causal_sig(hl, [], 0, need_pixels=False)
                        cx, cy = ctrl["click_px"]
                        hl.click_phys(cx, cy, settle_frames=6)
                        _park_mouse(hl)
                        snd_cnt = len(hl.sounds())
                        host_calls = list(get_host_calls())
                        after = _snapshot_causal_sig(hl, [], snd_cnt, need_pixels=False)
                        # Parked hover, pressed animation, sound and layout shifts
                        # alone cannot establish that the action had a consequence.
                        changed = (after["vis_texts"] != before["vis_texts"]
                                   or after["mounted_counts"] != before["mounted_counts"]
                                   or after["route"] != before["route"])
                        mutated = bool(changed or host_calls)
                        case_probed += 1
                        probed_total += 1
                        if ctrl["blocks_click"]:
                            failed = mutated or snd_cnt > 0
                            reason = "TUTORIAL_CLICK_LEAKED"
                        else:
                            failed = not mutated
                            reason = "OVERLAY_INNER_DEAD_CONTROL_SOUND_ONLY" if snd_cnt > 0 else "OVERLAY_INNER_DEAD_CONTROL"
                        if failed:
                            d_entry = {
                                "case_id": full_id,
                                "host_group": host_group,
                                "env": env,
                                "path": ctrl["path"],
                                "click_px": ctrl["click_px"],
                                "sounds": snd_cnt,
                                "reason": reason,
                            }
                            case_dead.append(d_entry)
                            dead_all.append(d_entry)

                    cases.append({
                        "case_id": full_id,
                        "host_group": host_group,
                        "env": env,
                        "scrim_layer": scrim_layer,
                        "probed": case_probed,
                        "blocking_controls": sum(1 for c in inner_ctrls if c["blocks_click"]),
                        "dead_count": len(case_dead),
                        "dead": case_dead,
                        "passed": (len(case_dead) == 0),
                    })

    return {
        "passed": len(dead_all) == 0,
        "envs": list(envs),
        "cases_total": len(cases),
        "cases_passed": sum(1 for c in cases if c["passed"]),
        "live_probed_total": probed_total,
        "live_dead_total": len(dead_all),
        "cases": cases,
        "dead_controls": dead_all,
    }


def run_graph_closure_audit(oracle_dir=None, envs=("pc", "touch"), group_filter=None, out_path=None):
    t0 = time.time()
    odir = oracle_dir or os.path.join(_OREUI_REPO, ".runtime", "closed_loop_oracle")
    static_res = audit_static_oracle_closure(odir, group_filter=group_filter)
    live_res = audit_live_2hop_overlays(odir, envs=envs, group_filter=group_filter)
    result = {
        "passed": bool(static_res["passed"] and live_res["passed"]),
        "elapsed_seconds": round(time.time() - t0, 2),
        "oracle_dir": odir,
        "static_closure": static_res,
        "live_2hop_closure": live_res,
        "unclosed_edges": static_res.get("unclosed_edges") or [],
        "live_probed_total": live_res.get("live_probed_total", 0),
        "live_dead_total": live_res.get("live_dead_total", 0),
    }
    if out_path:
        _write_json(out_path, result)
    return result


def main():
    parser = argparse.ArgumentParser(description="Graph Closure Audit (Static Overlay Edges + Live 2-Hop Discovery)")
    parser.add_argument("--oracle-dir", default=os.path.join(_OREUI_REPO, ".runtime", "batch1_oracle"))
    parser.add_argument("--env", default="all", choices=["all", "pc", "touch"])
    parser.add_argument("--group", default="")
    parser.add_argument("--out", default="")
    args = parser.parse_args()

    envs = ("pc",) if args.env == "pc" else (("touch",) if args.env == "touch" else ("pc", "touch"))
    res = run_graph_closure_audit(
        oracle_dir=args.oracle_dir,
        envs=envs,
        group_filter=args.group or None,
        out_path=args.out or None,
    )
    sc = res["static_closure"]
    lc = res["live_2hop_closure"]
    _safe_print("=== Graph Closure Audit (%s, %.1fs) ===" % ("PASS" if res["passed"] else "FAIL", res["elapsed_seconds"]))
    _safe_print("  Pass A (Static Oracle Edges): %s (checked=%d, unclosed=%d)" % (
        "PASS" if sc["passed"] else "FAIL", sc.get("checked_edges_count", 0), sc.get("unclosed_count", 0),
    ))
    for ue in sc.get("unclosed_edges") or []:
        _safe_print("    [UNCLOSED] host=%s src=%s tag=%s tid=%r text=%s -> %s" % (
            _u(ue["host_group"]), _u(ue["source_state"]), _u(ue["overlay_tag"]),
            _u(ue["testid"]), _u(ue["text"]), _u(ue["route_after"]),
        ))
    _safe_print("  Pass B (Live 2-Hop Discovery): %s (cases=%d/%d, probed=%d, dead=%d)" % (
        "PASS" if lc["passed"] else "FAIL", lc["cases_passed"], lc["cases_total"], lc["live_probed_total"], lc["live_dead_total"],
    ))
    for dc in lc.get("dead_controls") or []:
        _safe_print("    [DEAD] case=%s reason=%s path=%s sounds=%s" % (
            dc.get("case_id"), dc.get("reason"), dc.get("path", ""), dc.get("sounds", 0),
        ))
    return 0 if res["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
