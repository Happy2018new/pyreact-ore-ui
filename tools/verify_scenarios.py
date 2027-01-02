# -*- coding: utf-8 -*-
"""Unified Living-Baseline Scenario Runner & 4-Bucket Denominator Gate (Python 2.7).

Consumes the 3 living scenario corpora directly:
  1. `docs/inventory/web_scenarios.json`  (510 baseline regular/boundary scenarios)
  2. `docs/inventory/play.json`           (176 Play-specific multi-step scenarios)
  3. `docs/inventory/extended_scenarios.json` (living additions from source analysis,
     Graph Closure Audit, and manual bug discoveries)

Enforces strict 4-bucket accounting (`passed`, `deferred`, `failed`, `unwired`) both
globally and per `module_group` (all 25 T2 groups), plus `stale_deferred` detection
(any deferred entry whose `depends_on_group` is already delivered automatically fails).
Every delivered scenario is verified against source-backed behavioral assertions
(route, route_after_each_action, required/absent visible texts, modal title, exact
ordered menu groups, testid presence/counts/disabled state, live input values, and
exact host/facet call arguments) — never shallow "something changed" heuristics.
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

_INV_DIR = os.path.join(_OREUI_REPO, "docs", "inventory")


def _u(v):
    if v is None:
        return ""
    if str is bytes and type(v).__name__ == "unicode":
        return v.encode("utf-8")
    return str(v)


def _uni(v):
    if v is None:
        return u""
    if str is bytes and type(v).__name__ == "str":
        return v.decode("utf-8", "replace")
    return v


def _load_json(path):
    with open(_to_unicode_path(path), "rb") as f:
        return json.loads(f.read().decode("utf-8"))


def _write_json(path, data):
    p = _to_unicode_path(path)
    d = os.path.dirname(p)
    if d and not os.path.isdir(d):
        os.makedirs(d)
    with open(p, "wb") as f:
        f.write(json.dumps(data, ensure_ascii=False, indent=2, sort_keys=True).encode("utf-8"))


def _safe_print(msg):
    try:
        sys.stdout.write(_u(msg) + "\n")
    except Exception:
        sys.stdout.write(repr(msg) + "\n")
    sys.stdout.flush()


# ---------------------------------------------------------------------------
# Fixture Translation (Official play.json / web_scenarios.json -> Pyreact runtime)
# ---------------------------------------------------------------------------

def _apply_named_fixture(fixture_name, play_fixtures, web_fixtures):
    """Translate an official named fixture into `set_fixture_overrides(sections, ctx)`."""
    from oreui.tokens.harness_fixtures import (
        clear_host_calls,
        get_fixture,
        reset_fixture_overrides,
        set_fixture_overrides,
    )
    reset_fixture_overrides()
    clear_host_calls()
    if not fixture_name:
        return

    raw = None
    if fixture_name in play_fixtures:
        raw = play_fixtures[fixture_name]
    elif fixture_name in web_fixtures:
        raw = web_fixtures[fixture_name]
    if not isinstance(raw, dict):
        return

    sections = {}
    ctx = {"fixture_name": fixture_name}
    ctx["raw_fixture"] = raw

    # Copy common runtime flags cleanly from official facet paths
    acc = raw.get("vanilla.userAccount") or {}
    if "isLoggedInWithMicrosoftAccount" in acc:
        ctx["isLoggedIn"] = bool(acc["isLoggedInWithMicrosoftAccount"])
    if "isTrialAccount" in acc:
        ctx["isTrial"] = bool(acc["isTrialAccount"])
    if "isBanned" in acc:
        ctx["isBanned"] = bool(acc["isBanned"])

    net = raw.get("core.device.network") or {}
    if "isOnline" in net:
        ctx["isOnline"] = bool(net["isOnline"])
    if "isLANAllowed" in net:
        ctx["isLANAllowed"] = bool(net["isLANAllowed"])
    if "supportsManualAddedServers" in net:
        ctx["supportsManualAddedServers"] = bool(net["supportsManualAddedServers"])
    if "isUsingMobileData" in net or "isOnCellular" in net or fixture_name == "cellular":
        ctx["isCellular"] = True

    sto = raw.get("core.device.storage") or {}
    if sto:
        ctx["storage"] = dict(sto)

    # Check feature flags / flighting toggles
    for fk, fv in raw.items():
        if fk.startswith("core.staticFeatureFlag(") and isinstance(fv, dict):
            flag_name = fk[len("core.staticFeatureFlag("):-1]
            ctx.setdefault("featureFlags", {})[flag_name] = bool(fv.get("enabled", True))
        elif fk.startswith("core.featureToggle(") and isinstance(fv, dict):
            flag_name = fk[len("core.featureToggle("):-1]
            ctx.setdefault("featureFlags", {})[flag_name] = bool(fv.get("enabled", True))
        elif fk.startswith("core.flightingToggle(") and isinstance(fv, dict):
            flag_name = fk[len("core.flightingToggle("):-1]
            ctx.setdefault("flightingToggles", {})[flag_name] = bool(fv.get("enabled", True))

    # Pass through notification options, party queries, world templates, inbox, etc.
    for key_name in (
        "vanilla.menus.externalServerForm",
        "vanilla.notificationOptions",
        "vanilla.currentParty.dataQuery",
        "vanilla.currentParty.membersQuery",
        "vanilla.joinablePartyList",
        "vanilla.worldTemplateOperations",
        "vanilla.inbox",
        "vanilla.networkWorldDetails",
        "vanilla.pendingExternalServer",
        "vanilla.thirdPartyWorldList",
        "vanilla.menus.layoutQuery",
        "vanilla.menus.fabQuery",
        "vanilla.featuredWorldTemplateList",
        "vanilla.ownedWorldTemplateList",
        "dev.realmsCommitQueriesFacet",
        "vanilla.multiplayerAccess",
        "vanilla.playerBanned",
        "vanilla.realmsPermissions",
    ):
        if key_name in raw:
            ctx[key_name] = raw[key_name]

    # Direct overrides on synchronized fixture sections (merge so partial keys like `addedServerId` preserve list)
    if "vanilla.externalServerWorldList" in raw:
        base_ext = json.loads(json.dumps(get_fixture("external_servers_zh") or {}))
        base_ext.update(raw["vanilla.externalServerWorldList"])
        sections["external_servers_zh"] = base_ext
    # Map a recorded response to the row that requested it. The web fixture
    # uses an opaque request id and a numeric edit id for the same server.
    response = raw.get("vanilla.networkWorldDetails") or {}
    details = response.get("networkDetails")
    if response.get("hasLoadedDetails") and details:
        ext = sections.get("external_servers_zh") or get_fixture("external_servers_zh") or {}
        rows = ext.get("externalServerWorlds") or []
        request_id = response.get("requestedId", details.get("id"))
        sections["external_servers_zh"] = dict(ext, externalServerWorlds=[
            dict(row, details=details) if _u(row["id"]) == _u(request_id) else row
            for row in rows
        ])

    if "vanilla.realmsListFacet" in raw:
        base_rlm = json.loads(json.dumps(get_fixture("realms_list_zh") or {}))
        base_rlm.update(raw["vanilla.realmsListFacet"])
        sections["realms_list_zh"] = base_rlm

    # Indexed realm patches like `vanilla.realmsListFacet.realms[0].world`
    for fk, fv in raw.items():
        if fk.startswith("vanilla.realmsListFacet.realms["):
            idx_s = fk.split("[", 1)[1].split("]", 1)[0]
            ridx = int(idx_s)
            base_r = json.loads(json.dumps(sections.get("realms_list_zh") or get_fixture("realms_list_zh") or {}))
            rlist = base_r.get("realms") or []
            if 0 <= ridx < len(rlist) and isinstance(fv, dict):
                if fk.endswith(".world"):
                    rlist[ridx].setdefault("world", {}).update(fv)
                else:
                    rlist[ridx].update(fv)
                sections["realms_list_zh"] = base_r

    # Friends list overrides (`vanilla.social.friendsList`, `...xblFriends`, `...xblFriends[0]`)
    if "vanilla.social.friendsList" in raw:
        ctx["friendsListOverride"] = dict(raw["vanilla.social.friendsList"])
    if "vanilla.social.friendsList.xblFriends" in raw:
        ov = dict(ctx.get("friendsListOverride") or {})
        ov["xblFriends"] = raw["vanilla.social.friendsList.xblFriends"]
        ctx["friendsListOverride"] = ov
    for fk, fv in raw.items():
        if fk.startswith("vanilla.social.friendsList.xblFriends["):
            idx_s = fk.split("[", 1)[1].split("]", 1)[0]
            ctx.setdefault("friendPatches", {})[int(idx_s)] = dict(fv)

    # World list overrides (`worlds_13`, `empty`, etc.)
    if "vanilla.menus.localWorldListQuery.worlds" in raw:
        patch = raw["vanilla.menus.localWorldListQuery.worlds"]
        if isinstance(patch, list):
            sections["worlds_list_zh"] = patch
        else:
            source = get_fixture("worlds_list_zh")[int(patch["copy_index"])]
            worlds = []
            for idx, overrides in enumerate(patch["rows"]):
                world = dict(source, id="world-gen-%d" % idx, name="%s %d" % (source["name"], idx + 1))
                world.update(overrides or {})
                worlds.append(world)
            sections["worlds_list_zh"] = worlds
    if "vanilla.menus.localWorldListQuery" in raw:
        query = raw["vanilla.menus.localWorldListQuery"]
        if "worlds" in query:
            sections["worlds_list_zh"] = query["worlds"]
    if "vanilla.lanWorldList" in raw:
        sections["lan_worlds_zh"] = raw["vanilla.lanWorldList"]
    if "vanilla.friendWorldList" in raw:
        sections["friend_worlds_zh"] = raw["vanilla.friendWorldList"]
    if "vanilla.friendworldlist" in raw:
        sections["friend_worlds_zh"] = raw["vanilla.friendworldlist"]

    # Linked server card override
    for fk, fv in raw.items():
        if fk.startswith("vanilla.menus.fabQuery(server-shelf-winter)"):
            ctx.setdefault("serverShelfPatches", {})[fk] = fv

    set_fixture_overrides(section_overrides=sections, runtime_context=ctx)


# ---------------------------------------------------------------------------
# Route Mounting & Live Action Execution
# ---------------------------------------------------------------------------

def _mount_route(hl, route, in_game=False):
    """Mount the real Pyreact Layer 3 / Layer 2 component for `route` inside `OreRouterShell`."""
    from verify_closed_loop import _mount_fresh_screen
    from oreui.core._route import reset_route_tracker
    from oreui.screens.router import OreRouterShell, build_route_element

    reset_route_tracker(route)
    if build_route_element(route, in_game=bool(in_game)) is None:
        return False, "No route handler registered for %r" % (route,)
    reset_route_tracker(route)
    _mount_fresh_screen(hl, OreRouterShell(initialRoute=route, inGame=bool(in_game)), settle_frames=8)
    return True, None


def _seg_matches_testid(seg, tid_u):
    base = seg.split("__", 1)[0]
    tid_norm = tid_u.replace("-", "_").replace("/", "_")
    if base == tid_u or base == tid_norm:
        return True
    for pref in (tid_u + "_", tid_norm + "_"):
        if base.startswith(pref):
            tail = base[len(pref):]
            if tail.isdigit():
                return True
    return False


def _find_visible_by_testid(hl, testid, index=0):
    """Locate visible control matching official `testid` on the node's OWN path segment."""
    from verify_closed_loop import _index_tree_with_parents, _detect_overlay_scrim_layer
    tree = hl.dump_tree()
    by_path, parent_of, _clip_of, layer_of = _index_tree_with_parents(tree)
    scale = float(hl.gui_scale)
    vp_w = float(hl.res["phys_width"]) / scale
    vp_h = float(hl.res["phys_height"]) / scale
    scrim_layer = _detect_overlay_scrim_layer(by_path, layer_of, vp_w, vp_h)

    tid_u = _u(testid)
    matches = []
    for path, n in by_path.items():
        if not _is_effectively_visible(n):
            continue
        if scrim_layer is not None and layer_of.get(path, 0) < scrim_layer:
            continue
        segs = path.split("/")
        own_seg = segs[-1] if segs else ""
        if not _seg_matches_testid(own_seg, tid_u):
            continue
        gx, gy, gw, gh = _node_rect_logical(n)
        if gw < 2.0 or gh < 2.0:
            continue
        eff_node = n
        if n.get("type") not in ("button", "slider", "edit_box"):
            # Resolve inner label/panel testids inside a NativeOrePressable (e.g. `tab_0/content/play_screen_tab_bar_all`)
            # back to their enclosing `button` so `enabled` & click targets reflect the real button.
            p1 = parent_of.get(path)
            if p1 and p1 in by_path and by_path[p1].get("type") == "button":
                eff_node = by_path[p1]
            elif p1 and p1.endswith("/content"):
                p2 = parent_of.get(p1)
                if p2 and p2 in by_path and by_path[p2].get("type") == "button":
                    eff_node = by_path[p2]
        matches.append((gy, gx, path, eff_node))

    if not matches:
        return []
    matches.sort(key=lambda it: (it[0], it[1], it[2]))
    return [it[3] for it in matches]


def _find_visible_inputs(hl):
    """Locate visible editable `NativeOreInput` records ordered top-to-bottom, left-to-right."""
    from verify_closed_loop import _index_tree_with_parents, _detect_overlay_scrim_layer
    tree = hl.dump_tree()
    by_path, _parent_of, _clip_of, layer_of = _index_tree_with_parents(tree)
    scale = float(hl.gui_scale)
    vp_w = float(hl.res["phys_width"]) / scale
    vp_h = float(hl.res["phys_height"]) / scale
    scrim_layer = _detect_overlay_scrim_layer(by_path, layer_of, vp_w, vp_h)

    top = hl.session.context.get_top_screen()
    recs = getattr(top, "_ore_input_records", None) or {}
    inputs = []
    for input_path, rec in recs.items():
        if rec.get("disabled"):
            continue
        sensor_path = input_path + "/ore_input_sensor"
        s_node = by_path.get(sensor_path) or by_path.get(input_path)
        if s_node is None or not _is_effectively_visible(s_node):
            continue
        if scrim_layer is not None and layer_of.get(s_node["path"], 0) < scrim_layer:
            continue
        gx, gy, gw, gh = _node_rect_logical(s_node)
        if gw < 2.0 or gh < 2.0:
            continue
        inputs.append((gy, gx, input_path, s_node, rec))
    inputs.sort(key=lambda it: (it[0], it[1], it[2]))
    return inputs


def _input_action(hl, act, next_action):
    """Deliver text through the focused Rust edit box and the normal ModSDK event path."""
    index = int(act.get("input_index", 0))
    inputs = _find_visible_inputs(hl)
    if not 0 <= index < len(inputs):
        return False, "input_index=%d not found (found=%d)" % (index, len(inputs))
    _gy, _gx, path, sensor, rec = inputs[index]
    before = _uni(rec["editor"].value_utf8())
    if act["op"] == "fill":
        cx, cy = hl.node_center_phys(sensor)
        hl.click_phys(cx, cy, settle_frames=3)
    if getattr(hl.session.context.get_top_screen(), "_ore_focused_input_path", None) != path:
        return False, "input %d did not acquire focus" % index
    if act["op"] == "keyboard_changed":
        payload = act["payload"]
        start = int(payload["index"])
        removed = _uni(payload.get("removedChars", ""))
        if not 0 <= start <= len(before) or before[start:start + len(removed)] != removed:
            return False, "keyboard edit does not match the focused field"
        value = before[:start] + _uni(payload["addedChars"]) + before[start + len(removed):]
    else:
        value = _uni(act.get("value", ""))
        # Web records the input and its change notification as two steps.
        # Type once, when we consume the corresponding committed IME text.
        if next_action and next_action.get("op") == "keyboard_changed":
            if int(next_action.get("input_index", 0)) != index:
                return False, "keyboard change targets a different input"
            if _uni(next_action["payload"]["addedChars"]) != value:
                return False, "fill and keyboard payload disagree"
            return True, None
    if before:
        for code, down in ((17, True), (65, True), (65, False), (17, False)):
            hl.session.key_press(code, down)
        hl.step_frames(1)
    if value or before:
        code = 0 if value else 8
        hl.session.key_press(code, True, text=value or None)
        hl.session.key_press(code, False)
        hl.step_frames(3)
    actual = _uni(rec["editor"].value_utf8())
    if actual != value:
        return False, "input[%d] expected=%r actual=%r" % (index, value, actual)
    return True, None


def _execute_action(hl, act, next_action=None):
    """Execute one scenario action on live Pyreact headless runtime."""
    from verify_closed_loop import _click_text, _park_mouse

    op = act.get("op")
    if op is None:
        if "testid" in act:
            op = "click_testid"
        elif "text" in act:
            op = "click_text"
        elif "point" in act:
            op = "point"

    if op == "click_testid":
        tid = act["testid"]
        idx = int(act.get("index", act.get("nth", 0)) or 0)
        nodes = _find_visible_by_testid(hl, tid)
        if len(nodes) <= idx:
            return False, "testid %r[%d] not found (found=%d)" % (tid, idx, len(nodes))
        cx, cy = hl.node_center_phys(nodes[idx])
        hl.click_phys(cx, cy, settle_frames=6)
        _park_mouse(hl)
        return True, None

    if op == "click_text":
        txt = _uni(act["text"])
        idx = int(act.get("index", act.get("nth", 0)) or 0)
        try:
            _click_text(hl, txt, exact=True, min_x_logical=0.0, index=idx, settle_frames=6)
        except AssertionError:
            try:
                _click_text(hl, txt, exact=False, min_x_logical=0.0, index=idx, settle_frames=6)
            except AssertionError as exc:
                return False, _u(exc)
        return True, None

    if op in ("point", "click_point"):
        if "point" in act:
            px, py = float(act["point"][0]), float(act["point"][1])
        else:
            px, py = float(act["x"]), float(act["y"])
        hl.click_phys(px, py, settle_frames=6)
        _park_mouse(hl)
        return True, None

    if op in ("fill", "keyboard_changed"):
        return _input_action(hl, act, next_action)

    if op == "back":
        if hl.touch_mode:
            hl.session.fire_event("OnBackButtonReleaseClientEvent", {})
        else:
            hl.session.key_press(27, True)
            hl.session.key_press(27, False)
        hl.step_frames(6)
        return True, None

    return False, "Unsupported action op: %r" % (act,)


def _check_expectations(hl, expect, route_trace=None, expected_route_steps=None):
    """Verify strict source-backed behavioral assertions on live Pyreact state."""
    from verify_closed_loop import _collect_ore_text_nodes
    from oreui.core._route import get_current_route
    from oreui.tokens.harness_fixtures import get_host_calls

    failures = []
    cur_route = _u(get_current_route())
    vis_nodes = [t for t in _collect_ore_text_nodes(hl) if not t["occluded"]]
    vis_texts = [_u(t["text"]) for t in vis_nodes]

    # 1. Exact final route
    exp_route = expect.get("route") or expect.get("expected_route")
    if exp_route is not None:
        exp_r = _u(exp_route)
        if cur_route != exp_r:
            failures.append("route mismatch: expected=%r actual=%r" % (exp_r, cur_route))

    # 2. Per-step route trace
    if expected_route_steps and route_trace is not None:
        if len(route_trace) != len(expected_route_steps):
            failures.append("route trace length mismatch: expected=%d actual=%d" %
                            (len(expected_route_steps), len(route_trace)))
        else:
            for i, er in enumerate(expected_route_steps):
                if _u(route_trace[i]) != _u(er):
                    failures.append("step[%d] route mismatch: expected=%r actual=%r" % (i, _u(er), _u(route_trace[i])))

    # 3. Required visible texts
    req_texts = expect.get("text") or expect.get("required_texts") or ()
    for rt in req_texts:
        rt_u = _u(rt)
        if not any(rt_u == vt or rt_u in vt for vt in vis_texts):
            failures.append("missing visible text: %r (visible sample=%r)" % (rt_u, vis_texts[:8]))

    # 4. Absent visible texts
    for at in (expect.get("absent_text") or expect.get("absent_texts") or ()):
        at_u = _u(at)
        if any(at_u == vt or at_u in vt for vt in vis_texts):
            failures.append("forbidden visible text present: %r" % (at_u,))

    # 5. Exact modal/menu title
    if "title" in expect:
        t_exp = _u(expect["title"])
        if not any(t_exp == vt for vt in vis_texts):
            failures.append("missing exact title: %r (visible=%r)" % (t_exp, vis_texts[:10]))

    # 6. Exact ordered_menu_groups (by testid group containers + vertical ordering)
    if "ordered_menu_groups" in expect:
        exp_groups = [[_u(x) for x in grp] for grp in expect["ordered_menu_groups"]]
        grp_nodes = _find_visible_by_testid(hl, "modal-menu-group")
        if len(grp_nodes) != len(exp_groups):
            failures.append("ordered_menu_groups count mismatch: expected=%d actual=%d" % (len(exp_groups), len(grp_nodes)))
        else:
            for g_idx, (g_node, exp_items) in enumerate(zip(grp_nodes, exp_groups)):
                g_path = g_node["path"]
                found_items = []
                for it_tid in exp_items:
                    inodes = [n for n in _find_visible_by_testid(hl, it_tid) if n["path"].startswith(g_path + "/")]
                    if not inodes:
                        failures.append("group[%d] missing item testid %r" % (g_idx, it_tid))
                    else:
                        found_items.append((_node_rect_logical(inodes[0])[1], it_tid))
                if len(found_items) == len(exp_items):
                    actual_order = [x[1] for x in sorted(found_items)]
                    if actual_order != exp_items:
                        failures.append("group[%d] order mismatch: expected=%r actual=%r" % (g_idx, exp_items, actual_order))

    # 7. Required / absent / counted testids
    for tid in (expect.get("testids") or expect.get("required_testids") or ()):
        if not _find_visible_by_testid(hl, tid):
            failures.append("missing required testid: %r" % (_u(tid),))

    for tid in (expect.get("absent_testids") or ()):
        if _find_visible_by_testid(hl, tid):
            failures.append("forbidden testid visible: %r" % (_u(tid),))

    for tid, cnt in (expect.get("testid_counts") or {}).items():
        actual_cnt = len(_find_visible_by_testid(hl, tid))
        if actual_cnt != int(cnt):
            failures.append("testid_counts[%r] mismatch: expected=%d actual=%d" % (_u(tid), int(cnt), actual_cnt))

    # 8. Disabled control check
    if "disabled" in expect:
        dtid = expect["disabled"]
        dnodes = _find_visible_by_testid(hl, dtid)
        if not dnodes:
            failures.append("disabled check testid %r not found" % (_u(dtid),))
        elif dnodes[0].get("enabled") is not False:
            failures.append("testid %r expected disabled (enabled=False), got enabled=%r" % (_u(dtid), dnodes[0].get("enabled")))

    # 9. Live input values readback
    if "input_focused" in expect:
        focused = bool(getattr(hl.session.context.get_top_screen(), "_ore_focused_input_path", None))
        if focused != expect["input_focused"]:
            failures.append("input_focused mismatch: expected=%r actual=%r" % (expect["input_focused"], focused))
    if "input_values" in expect:
        exp_vals = [_u(v) for v in expect["input_values"]]
        inputs = _find_visible_inputs(hl)
        act_vals = [_u(rec["editor"].value_utf8()) for _gy, _gx, _ip, _sn, rec in inputs]
        if act_vals[:len(exp_vals)] != exp_vals:
            failures.append("input_values mismatch: expected=%r actual=%r" % (exp_vals, act_vals))

    # 10. Exact host/facet call checks
    calls = get_host_calls()
    if "facet_call_once" in expect:
        want = [_u(x) if isinstance(x, (str, bytes)) or type(x).__name__ == "unicode" else x for x in expect["facet_call_once"]]
        matched = [c for c in calls if c[:2] == want[:2]]
        if matched != [want]:
            failures.append("facet_call_once mismatch: expected 1x %r, got %d (all_calls=%r)" % (want, len(matched), calls))

    if "no_facet_method" in expect:
        forb = _u(expect["no_facet_method"])
        bad = [c for c in calls if len(c) >= 2 and _u(c[1]) == forb]
        if bad:
            failures.append("no_facet_method violated: %r was called (%r)" % (forb, bad))

    return failures


# ---------------------------------------------------------------------------
# Main Runner & 4-Bucket Living Baseline Accounting
# ---------------------------------------------------------------------------

def run_scenario_gate(groups_filter=None, corpora=("web", "play", "extended"), out_path=None):
    t0 = time.time()
    ws = _load_json(os.path.join(_INV_DIR, "web_scenarios.json"))
    pj = _load_json(os.path.join(_INV_DIR, "play.json"))
    ext = _load_json(os.path.join(_INV_DIR, "extended_scenarios.json"))
    t2 = _load_json(os.path.join(_INV_DIR, "screens_t2.json"))
    cfg = _load_json(os.path.join(_INV_DIR, "scenario_assertions.json"))

    t2_by_id = dict((_u(x["id"]), x) for x in (t2.get("screens") or ()))
    delivered_groups = set(_u(g) for g in (cfg.get("delivered_groups") or ()))
    ws_assertions = cfg.get("web_scenario_assertions") or {}
    destinations = cfg.get("play_destination_groups") or {}
    play_deferred = cfg.get("play_scenario_deferred") or {}
    ext_deferred = cfg.get("extended_scenario_deferred") or {}
    play_fixtures = dict(pj.get("fixtures") or {})
    for name, fixture in (ext.get("fixtures") or {}).items():
        if name in play_fixtures or name in (ws.get("fixtures") or {}):
            raise ValueError("Extended fixture shadows official fixture: %s" % name)
        play_fixtures[name] = fixture
    web_fixtures = ws.get("fixtures") or {}
    for name, corpus, minimum in (("web", ws, 510), ("play", pj, 176), ("extended", ext, 0)):
        records = corpus["scenarios"]
        ids = list(records) if isinstance(records, dict) else [item["id"] for item in records]
        if len(set(ids)) != len(ids) or len(ids) < minimum:
            raise ValueError("Duplicate or missing scenario IDs in %s (%d unique)" % (name, len(set(ids))))

    # Build unified runnable + denominator inventory across all 3 corpora
    all_records = []
    # 1. 510 web_scenarios.json
    for sid, sc in sorted((ws.get("scenarios") or {}).items()):
        pg = _u(sc.get("page"))
        mg = _u((t2_by_id.get(pg) or {}).get("module_group") or "unknown")
        a_spec = ws_assertions.get(sid)
        all_records.append({
            "corpus": "web_510",
            "id": _u(sid),
            "module_group": mg,
            "page": pg,
            "route": _u(sc.get("route")),
            "fixture": sc.get("fixture"),
            "in_game": bool(sc.get("in_game", False)),
            "viewport": [1260, 720],
            "input_method": 2,
            "actions": list(sc.get("steps") or ()),
            "route_after_each_action": None,
            "assertion": a_spec,
        })

    # 2. 176 play.json
    for sc in (pj.get("scenarios") or ()):
        sc_id = _u(sc["id"])
        pg = _u(sc.get("screen_id") or "play")
        mg = _u((t2_by_id.get(pg) or {}).get("module_group") or "play")
        def_spec = play_deferred.get(sc_id)
        all_records.append({
            "corpus": "play_176",
            "id": sc_id,
            "destination_group": destinations.get(sc_id),
            "module_group": mg,
            "page": pg,
            "route": _u(sc.get("route")),
            "fixture": sc.get("fixture"),
            "in_game": bool(sc.get("in_game", False)),
            "viewport": list(sc.get("viewport") or [1260, 720]),
            "input_method": int(sc.get("input_method", 2)),
            "actions": list(sc.get("actions") or ()),
            "route_after_each_action": sc.get("route_after_each_action"),
            "assertion": def_spec if def_spec else {"status": "active", "expect": sc.get("expect") or {}},
        })

    # 3. Extended living scenarios
    for sc in (ext.get("scenarios") or ()):
        sc_id = _u(sc["id"])
        mg = _u(sc.get("module_group") or "play")
        def_spec = ext_deferred.get(sc_id)
        all_records.append({
            "corpus": "extended",
            "id": sc_id,
            "module_group": mg,
            "page": _u(sc.get("page") or ""),
            "route": _u(sc.get("route")),
            "fixture": sc.get("fixture"),
            "in_game": bool(sc.get("in_game", False)),
            "viewport": list(sc.get("viewport") or [1260, 720]),
            "input_method": 1 if sc.get("input") == "touch" else 2,
            "actions": list(sc.get("actions") or ()),
            "route_after_each_action": sc.get("route_after_each_action"),
            "assertion": def_spec if def_spec else {"status": "active", "expect": sc.get("expect") or {}},
        })

    # Classify into to-run vs deferred vs unwired BEFORE launching sessions
    run_queue = []
    outcomes = []
    stale_deferred = []

    for rec in all_records:
        corpus_short = {"web_510": "web", "play_176": "play", "extended": "extended"}[rec["corpus"]]
        if corpus_short not in corpora:
            continue
        if groups_filter and rec["module_group"] not in groups_filter:
            continue
        a_spec = rec["assertion"]
        if a_spec is None:
            outcomes.append({
                "corpus": rec["corpus"],
                "id": rec["id"],
                "module_group": rec["module_group"],
                "bucket": "unwired",
                "reason": "no_assertion_wired",
            })
            continue
        st = _u(a_spec.get("status") or "active")
        if st in ("deferred", "platform_only", "official_anomaly"):
            dep = _u(a_spec.get("depends_on_group") or "")
            if dep and dep in delivered_groups:
                entry = {
                    "corpus": rec["corpus"],
                    "id": rec["id"],
                    "module_group": rec["module_group"],
                    "bucket": "failed",
                    "reason": "STALE_DEFERRED(depends_on_group=%s is already delivered!)" % dep,
                }
                outcomes.append(entry)
                stale_deferred.append(entry)
            else:
                outcomes.append({
                    "corpus": rec["corpus"],
                    "id": rec["id"],
                    "module_group": rec["module_group"],
                    "bucket": "deferred",
                    "reason": _u(a_spec.get("reason") or st),
                    "depends_on_group": dep or None,
                })
            continue
        run_queue.append(rec)

    # Group runnable scenarios by (w, h, touch) to reuse Rust DLL sessions efficiently
    buckets = {}
    b_order = []
    for rec in run_queue:
        vw, vh = int(rec["viewport"][0]), int(rec["viewport"][1])
        is_touch = (int(rec["input_method"]) == 1)
        bkey = (vw, vh, is_touch)
        if bkey not in buckets:
            buckets[bkey] = []
            b_order.append(bkey)
        buckets[bkey].append(rec)

    for bkey in b_order:
        vw, vh, is_touch = bkey
        with OreUiHeadlessSession(
            res={"phys_width": vw, "phys_height": vh, "gui_scale": 2.0},
            touch_mode=is_touch,
            animations_enabled=False,
            oracle_bg=False,
        ) as hl:
            from oreui.core._route import get_current_route
            for rec in buckets[bkey]:
                try:
                    _apply_named_fixture(rec["fixture"], play_fixtures, web_fixtures)
                    ok_m, m_err = _mount_route(hl, rec["route"], in_game=rec["in_game"])
                    if not ok_m:
                        outcomes.append({
                            "corpus": rec["corpus"],
                            "id": rec["id"],
                            "module_group": rec["module_group"],
                            "bucket": "failed",
                            "errors": [m_err],
                        })
                        continue
                    route_trace = []
                    act_err = None
                    actions = rec["actions"]
                    for idx, act in enumerate(actions):
                        next_act = actions[idx + 1] if idx + 1 < len(actions) else None
                        ok_a, a_err = _execute_action(hl, act, next_act)
                        if not ok_a:
                            act_err = a_err
                            break
                        route_trace.append(_u(get_current_route()))
                        if act.get("expect"):
                            step_errors = _check_expectations(hl, act["expect"])
                            if step_errors:
                                act_err = "step[%d]: %s" % (idx, "; ".join(step_errors))
                                break
                    if act_err:
                        outcomes.append({
                            "corpus": rec["corpus"],
                            "id": rec["id"],
                            "module_group": rec["module_group"],
                            "bucket": "failed",
                            "errors": [act_err],
                        })
                        continue
                    exp_obj = rec["assertion"].get("expect", rec["assertion"])
                    errs = _check_expectations(
                        hl, exp_obj,
                        route_trace=route_trace,
                        expected_route_steps=rec["route_after_each_action"],
                    )
                    dep = rec.get("destination_group")
                    if dep and not exp_obj.get("route"):
                        errs.append("missing expected destination route")
                    if dep and dep in delivered_groups:
                        errs.append("destination %s is delivered, require visible assertions" % dep)
                    if not dep and "input_focused" not in exp_obj and not any(exp_obj.get(key) for key in (
                            "text", "required_texts", "title", "testids", "required_testids",
                            "testid_counts", "ordered_menu_groups", "disabled", "input_values",
                            "facet_call_once")):
                        errs.append("missing behavioral assertion beyond route")
                    if errs:
                        outcomes.append({
                            "corpus": rec["corpus"],
                            "id": rec["id"],
                            "module_group": rec["module_group"],
                            "bucket": "failed",
                            "errors": errs,
                        })
                    elif dep:
                        # Exercise every source action and check the complete route trace first.
                        outcomes.append({
                            "corpus": rec["corpus"], "id": rec["id"],
                            "module_group": rec["module_group"], "bucket": "deferred",
                            "reason": ("native settings handoff, route verified" if dep == "platform_only"
                                       else "route verified, destination UI pending"),
                            "depends_on_group": dep,
                        })
                    else:
                        outcomes.append({
                            "corpus": rec["corpus"],
                            "id": rec["id"],
                            "module_group": rec["module_group"],
                            "bucket": "passed",
                        })
                except Exception as exc:
                    import traceback
                    outcomes.append({
                        "corpus": rec["corpus"],
                        "id": rec["id"],
                        "module_group": rec["module_group"],
                        "bucket": "failed",
                        "errors": [traceback.format_exc().splitlines()[-1]],
                    })

    # Compute exact 4-bucket summaries (global, by corpus, by module_group)
    def _tally(items):
        d = {"total": len(items), "passed": 0, "deferred": 0, "failed": 0, "unwired": 0}
        for it in items:
            d[it["bucket"]] += 1
        return d

    by_corpus = {}
    for c_name in ("web_510", "play_176", "extended"):
        c_items = [o for o in outcomes if o["corpus"] == c_name]
        if c_items:
            by_corpus[c_name] = _tally(c_items)

    by_group = {}
    for o in outcomes:
        by_group.setdefault(o["module_group"], []).append(o)
    by_group_summary = dict((g, _tally(lst)) for g, lst in sorted(by_group.items()))

    delivered_outcomes = [o for o in outcomes if o["module_group"] in delivered_groups]
    delivered_summary = _tally(delivered_outcomes)
    overall_summary = _tally(outcomes)

    gate_passed = (
        delivered_summary["failed"] == 0
        and delivered_summary["unwired"] == 0
        and len(stale_deferred) == 0
        and overall_summary["failed"] == 0
    )

    report = {
        "passed": gate_passed,
        "elapsed_seconds": round(time.time() - t0, 2),
        "delivered_groups": sorted(list(delivered_groups)),
        "overall": overall_summary,
        "delivered_groups_summary": delivered_summary,
        "by_corpus": by_corpus,
        "by_group": by_group_summary,
        "stale_deferred_count": len(stale_deferred),
        "failures": [o for o in outcomes if o["bucket"] == "failed"],
        "deferred_items": [o for o in outcomes if o["bucket"] == "deferred"],
    }
    if out_path:
        _write_json(out_path, report)
    return report


def main():
    parser = argparse.ArgumentParser(description="Living-Baseline Scenario Gate (510 web + 176 play + extended)")
    parser.add_argument("--groups", default="", help="Comma-separated module_groups filter (empty = all 25 groups)")
    parser.add_argument("--corpora", default="web,play,extended", help="Comma-separated: web,play,extended")
    parser.add_argument("--out", default=os.path.join(_OREUI_REPO, ".runtime", "closed_loop_report", "scenario_gate.json"))
    args = parser.parse_args()

    g_filter = set(g.strip() for g in args.groups.split(",") if g.strip()) if args.groups else None
    c_filter = tuple(c.strip() for c in args.corpora.split(",") if c.strip())
    rep = run_scenario_gate(groups_filter=g_filter, corpora=c_filter, out_path=args.out)

    _safe_print("=== Living-Baseline Scenario Gate (%s, %.1fs) ===" % (
        "PASS" if rep["passed"] else "FAIL", rep["elapsed_seconds"],
    ))
    ov = rep["overall"]
    _safe_print("  Overall  : total=%d | passed=%d | deferred=%d | failed=%d | unwired=%d" % (
        ov["total"], ov["passed"], ov["deferred"], ov["failed"], ov["unwired"],
    ))
    dv = rep["delivered_groups_summary"]
    _safe_print("  Delivered: total=%d | passed=%d | deferred=%d | failed=%d | unwired=%d (groups=%s)" % (
        dv["total"], dv["passed"], dv["deferred"], dv["failed"], dv["unwired"], ",".join(rep["delivered_groups"]),
    ))
    for cname, cs in sorted(rep["by_corpus"].items()):
        _safe_print("    corpus %-10s: total=%3d | passed=%3d | deferred=%2d | failed=%3d | unwired=%3d" % (
            cname, cs["total"], cs["passed"], cs["deferred"], cs["failed"], cs["unwired"],
        ))
    if rep["failures"]:
        _safe_print("  Sample failures (%d total):" % len(rep["failures"]))
        for f in rep["failures"][:12]:
            _safe_print("    [FAIL] %s/%s (%s): %s" % (f["corpus"], f["id"], f["module_group"], (f.get("errors") or [f.get("reason")])[0]))
    return 0 if rep["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
