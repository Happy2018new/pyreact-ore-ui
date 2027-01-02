# -*- coding: utf-8 -*-
"""Closed-loop verification for Checkpoint A (Python 2.7 + Rust Headless).

Implements §6 (Stage A & B) of `docs/STEP7_HEADLESS_EXECUTION_PLAN.md`:
  Channel 1 — Zero-Tolerance Textless Connected-Component Pixel Gate:
    Hides all movable-type glyph quads (`textures/pyreact_ore/type/`, `/pxg*`, `/smg*`, `label`)
    without altering layout, renders `headless_base.png`, and runs Rust 8-connected component
    analysis (`diff_png(..., min_component_area=16)`) against `.runtime/closed_loop_oracle/states/<id>/official_base.png`.
    HARD FAIL on any non-allowlisted connected error cluster with area >= 16 physical px (2x2 logical px at 2x),
    saving a 4x zoomed Rust diff montage PNG for every failure!

  Channel 2 — 5 Automatic Text Geometry & Property Assertions:
    Extracts every mounted `OreLabelPrimitive` / `OreFieldTextPrimitive` text node directly from
    PyreactMC's live Fiber tree (`ore_text_paint`) + Rust `dump_tree()`, and validates against
    Official Harness `text_nodes.json`:
      1. 1:1 visible non-occluded text content match
      2. Zero same-layer text-to-text overlap collision (`overlap_w > 2.0 and overlap_h > 2.0`)
      3. Zero parent container clip/overflow (`ink_w > avail_w + 1.5` when not ellipsized)
      4. Position `(x, y)` & `line_count` alignment (`|dx| <= 3.0, |dy| <= 2.5`)
      5. Typography property match (`font_family` class, `font_size`, `bold`, `shadow`, RGB color)

  Channel 3 — Causal Dead-Control Detector & Full Checkpoint A Animation Audit:
    3A. Replays interactive controls from `controls_causal.json` where Official Harness recorded
        `dom_changed == True`; HARD FAIL (`DEAD_CONTROL`) if Pyreact produces zero tree/text/pixel/callback change!
    3B. Audits every Checkpoint A animation (`OreSwitch` 250ms, continuous & stepped `OreSlider`
        mouse track-click 300ms spring with overshoot, `OreDrawer` 275ms open/close, `_ExpandablePackRow`
        225ms/100ms, `OreToast` 600ms slide-in/out, `OreHighlightIcon` 500ms `steps(8)`, `OreTextField`
        200ms shake), verifying intermediate motion, zero-relayout direct native mutation (`layout_tree == 0`),
        and `< 16ms` per animation frame!

  Interactions — discover official DOM targets and replay their pointer states,
    reporting actual Pyreact owners, evidence gaps and visual differences.

Usage (64-bit Python 2.7):
  D:\\Program\\Python27\\python.exe tools\\verify_closed_loop.py
  D:\\Program\\Python27\\python.exe tools\\verify_closed_loop.py --channels pixel,text --states social_drawer
  D:\\Program\\Python27\\python.exe tools\\verify_closed_loop.py --channels anim
  D:\\Program\\Python27\\python.exe tools\\verify_closed_loop.py --channels interactions --states ew_resource_packs_available
"""

from __future__ import unicode_literals

import argparse
import io
import json
import math
import os
import re
import subprocess
import sys
import tempfile
import time

_THIS_DIR = os.path.dirname(os.path.abspath(__file__))
_OREUI_REPO_RAW = os.path.dirname(_THIS_DIR)
if _THIS_DIR not in sys.path:
    sys.path.insert(0, _THIS_DIR)

from verify_headless_oreui import (
    OreUiHeadlessSession,
    _ensure_dirs,
    _is_effectively_visible,
    _node_rect_logical,
    _to_unicode_path,
)

_OREUI_REPO = _to_unicode_path(_OREUI_REPO_RAW)
_ORACLE_DIR = os.path.join(_OREUI_REPO, ".runtime", "closed_loop_oracle")
_DEFAULT_OUT_DIR = os.path.join(_OREUI_REPO, ".runtime", "closed_loop_report")
_PYTHON3 = r"D:\Program\Python\python.exe"

# Only the dynamic canvas *inside* each avatar may differ. Keep the
# outline, tutorial, player names and every other control in the comparison.
_ALLOWLISTED_TEXTS_BY_STATE = {
    "settings_kb_mouse_keybind_clicked": set(["> _ <", ">", "_", "<"]),
}
_PROFILE_CANVAS_STATES = frozenset((
    "social_drawer_tab1_people", "ew_advanced_social_drawer", "ew_resource_packs_social_drawer",
    "play_worlds_social_drawer", "cnw_general_social_drawer",
    "social_drawer_friend_options_menu", "play_worlds_social_friend_menu",
    "main_menu_social_drawer",
))


def _profile_canvas_masks(sid, viewport, gui_scale):
    if sid not in _PROFILE_CANVAS_STATES or tuple(viewport) != (1260, 720) or gui_scale != 2:
        return []
    return [{"control_path": "profile_img_" + name, "renderer": "ProfileImgCanvas",
             "rect_phys": [916, top, 48, 48]}
            for name, top in (("self", 174), ("friend0", 282), ("friend1", 352), ("offline0", 460))]


def _safe_print(msg):
    try:
        if isinstance(msg, unicode):
            sys.stdout.write(msg.encode("utf-8", "replace") + b"\n")
        else:
            sys.stdout.write(str(msg) + b"\n")
        sys.stdout.flush()
    except Exception:
        pass


def _load_json(path):
    with io.open(_to_unicode_path(path), "r", encoding="utf-8") as f:
        return json.load(f)


def _coerce_unicode_obj(obj):
    if isinstance(obj, bytes):
        return obj.decode("utf-8", "replace")
    if isinstance(obj, dict):
        return dict((_coerce_unicode_obj(k), _coerce_unicode_obj(v)) for k, v in obj.items())
    if isinstance(obj, (list, tuple)):
        return [_coerce_unicode_obj(x) for x in obj]
    return obj


def _write_json(path, data):
    _ensure_dirs(os.path.dirname(os.path.abspath(path)))
    clean = _coerce_unicode_obj(data)
    with io.open(_to_unicode_path(path), "w", encoding="utf-8") as f:
        f.write(unicode(json.dumps(clean, ensure_ascii=False, indent=2)))


# ---------------------------------------------------------------------------
# Tree & Live Pyreact Fiber Introspection Helpers
# ---------------------------------------------------------------------------

def _index_tree_with_parents(root):
    """Return `(by_path, parent_of, clip_rect_of, eff_layer_of)` for every node in `dump_tree()`."""
    by_path = {}
    parent_of = {}
    clip_rect_of = {}
    eff_layer_of = {}

    def _intersect(a, b):
        if a is None:
            return b
        if b is None:
            return a
        x0 = max(a[0], b[0])
        y0 = max(a[1], b[1])
        x1 = min(a[0] + a[2], b[0] + b[2])
        y1 = min(a[1] + a[3], b[1] + b[3])
        return (x0, y0, max(0.0, x1 - x0), max(0.0, y1 - y0))

    def _walk(node, parent_path, cur_clip, cur_layer):
        if not isinstance(node, dict):
            return
        path = node.get("path") or ""
        by_path[path] = node
        parent_of[path] = parent_path
        n_layer = int(node.get("layer") or 0)
        eff_layer = max(cur_layer, n_layer)
        eff_layer_of[path] = eff_layer
        clip_rect_of[path] = cur_clip
        next_clip = cur_clip
        if bool(node.get("clips_children", False)):
            gx, gy, gw, gh = _node_rect_logical(node)
            if gw > 0.0 and gh > 0.0:
                next_clip = _intersect(cur_clip, (gx, gy, gw, gh))
        for ch in node.get("children") or ():
            _walk(ch, path, next_clip, eff_layer)

    _walk(root, None, None, 0)
    return by_path, parent_of, clip_rect_of, eff_layer_of


def _detect_overlay_scrim_layer(by_path, eff_layer_of, vp_w, vp_h):
    """Return the highest fullscreen overlay scrim layer if a Modal/Drawer is open, else None."""
    best_layer = None
    for path, node in by_path.items():
        if not _is_effectively_visible(node):
            continue
        if node.get("type") != "image":
            continue
        gx, gy, gw, gh = _node_rect_logical(node)
        if gw < vp_w * 0.85 or gh < vp_h * 0.85:
            continue
        alpha = float(node.get("alpha", 1.0))
        layer = eff_layer_of.get(path, 0)
        if 0.30 <= alpha <= 0.95 and layer >= 100:
            if best_layer is None or layer > best_layer:
                best_layer = layer
    return best_layer


def _collect_ore_text_nodes(hl, tree=None):
    """Extract all visible mounted OreLabelPrimitive text nodes from PyreactMC live Fiber tree."""
    from oreui.tokens.typography import layout_text

    if tree is None:
        tree = hl.dump_tree()
    by_path, parent_of, clip_rect_of, eff_layer_of = _index_tree_with_parents(tree)
    vp_w = float(hl.res["phys_width"]) / float(hl.gui_scale)
    vp_h = float(hl.res["phys_height"]) / float(hl.gui_scale)
    scrim_layer = _detect_overlay_scrim_layer(by_path, eff_layer_of, vp_w, vp_h)

    host = hl.pyreact.host._ACTIVE_HOST[0]
    if host is None and hl.pyreact.navigator.top is not None:
        host = hl.pyreact.navigator.top._host
    if host is None or host._root_fiber is None:
        return []

    out = []

    def _walk_fiber(fiber):
        if fiber is None or not getattr(fiber, "_mounted", False):
            return
        pstate = getattr(fiber, "primitive_state", None) or {}
        sig = pstate.get("ore_text_paint")
        npath = getattr(fiber, "native_path", None)
        if sig is not None and npath and npath in by_path:
            node = by_path[npath]
            if _is_effectively_visible(node):
                (
                    tval, family, bold, spacing, line_h, font_sz,
                    box_w, box_h, rgb, alpha, align, shadow,
                    single_line, ellipsis, gscale,
                ) = sig[:15]
                text_str = tval.strip()
                if text_str and alpha > 0.01:
                    gx, gy, gw, gh = _node_rect_logical(node)
                    clip = clip_rect_of.get(npath) or (0.0, 0.0, vp_w, vp_h)
                    # Intersect with viewport
                    cx0 = max(0.0, clip[0])
                    cy0 = max(0.0, clip[1])
                    cx1 = min(vp_w, clip[0] + clip[2])
                    cy1 = min(vp_h, clip[1] + clip[3])
                    eff_max_w = (gw if ellipsis else None) if single_line else gw
                    _pieces, widths = layout_text(
                        tval, font_sz, width=eff_max_w, spacing=spacing,
                        font_family=family, bold=bold, gui_scale=gscale,
                        single_line=single_line, ellipsis=ellipsis,
                    )
                    ink_w = max(widths) if widths else 0.0
                    line_count = max(1, len(widths))
                    ink_h = line_count * float(line_h)
                    draw_x = gx
                    if align == hl.pyreact.TextAlignment.center:
                        draw_x = gx + (gw - ink_w) * 0.5
                    elif align == hl.pyreact.TextAlignment.right:
                        draw_x = gx + (gw - ink_w)
                    # Visible inside clip?
                    vis_w = min(draw_x + ink_w, cx1) - max(draw_x, cx0)
                    vis_h = min(gy + ink_h, cy1) - max(gy, cy0)
                    if vis_w > 1.0 and vis_h > 1.0:
                        layer = eff_layer_of.get(npath, 0)
                        occluded = (scrim_layer is not None and layer < scrim_layer)
                        # Check parent box for overflow detection
                        ppath = parent_of.get(npath)
                        pnode = by_path.get(ppath) if ppath else None
                        p_rect = _node_rect_logical(pnode) if pnode else (0.0, 0.0, vp_w, vp_h)
                        out.append({
                            "text": text_str,
                            "raw_text": tval,
                            "x": round(draw_x, 3),
                            "y": round(gy, 3),
                            "w": round(ink_w, 3),
                            "h": round(ink_h, 3),
                            "box_x": round(gx, 3),
                            "box_y": round(gy, 3),
                            "box_w": round(gw, 3),
                            "box_h": round(gh, 3),
                            "parent_rect": [round(v, 3) for v in p_rect],
                            "clip_rect": [round(cx0, 3), round(cy0, 3), round(max(0.0, cx1 - cx0), 3), round(max(0.0, cy1 - cy0), 3)],
                            "font_family": str(family),
                            "font_size": round(float(font_sz), 3),
                            "line_height": round(float(line_h), 3),
                            "line_count": int(line_count),
                            "bold": bool(bold),
                            "shadow": bool(shadow),
                            "single_line": bool(single_line),
                            "ellipsis": bool(ellipsis),
                            "rgb": [int(round(float(c) * 255.0)) for c in rgb[:3]],
                            "alpha": round(float(alpha), 4),
                            "layer": int(layer),
                            "occluded": bool(occluded),
                            "native_path": npath,
                            "is_field_text": ("OreFieldTextPrimitive" in type(fiber.comp_type).__name__),
                        })
        for ch in getattr(fiber, "child_fibers", None) or ():
            _walk_fiber(ch)

    _walk_fiber(host._root_fiber)
    return out


def _hide_all_text_glyphs(hl):
    """Hide all movable-type glyph quads (`textures/pyreact_ore/type/`, `/pxg*`, `/smg*`, `label`) without relayout."""
    top = hl.session.context.get_top_screen()
    hidden = []
    for n in hl.all_nodes():
        if not _is_effectively_visible(n):
            continue
        p = n.get("path") or ""
        ntype = n.get("type") or ""
        tex = str(n.get("texture") or "")
        base = p.rsplit("/", 1)[-1]
        is_glyph = (
            ntype == "label"
            or "textures/pyreact_ore/type/" in tex
            or "textures/pyreact_ore/glyph" in tex
            or "textures/pyreact_ore/font" in tex
            or base.startswith("pxg")
            or base.startswith("smg")
        )
        if is_glyph:
            ctrl = top.GetBaseUIControl(p)
            if ctrl is not None:
                ctrl.SetVisible(False, False)
                hidden.append(p)
    hl.step_frames(1)
    return hidden


def _restore_hidden_glyphs(hl, paths):
    top = hl.session.context.get_top_screen()
    for p in paths:
        ctrl = top.GetBaseUIControl(p)
        if ctrl is not None:
            ctrl.SetVisible(True, False)
    hl.step_frames(1)


# ---------------------------------------------------------------------------
# UI Interaction Helpers for Deterministic State Replay
# ---------------------------------------------------------------------------

def _park_mouse(hl):
    hl.hover_phys(0.0, 0.0, settle_frames=2)


def _find_visible_buttons(hl, predicate=None):
    return hl.find_nodes(
        lambda n: n.get("type") == "button"
        and _is_effectively_visible(n)
        and _node_rect_logical(n)[2] >= 4.0
        and _node_rect_logical(n)[3] >= 4.0
        and (predicate is None or predicate(n))
    )


def _click_node(hl, node, settle_frames=6):
    cx, cy = hl.node_center_phys(node)
    hl.click_phys(cx, cy, settle_frames=settle_frames)
    _park_mouse(hl)


def _click_text(hl, text, exact=True, min_x_logical=0.0, index=0, settle_frames=6):
    nodes = [
        t for t in _collect_ore_text_nodes(hl)
        if not t["occluded"]
        and t["x"] >= float(min_x_logical)
        and ((t["text"] == text) if exact else (text in t["text"]))
    ]
    nodes.sort(key=lambda t: (t["y"], t["x"]))
    if len(nodes) <= index:
        raise AssertionError("Could not find visible text %r (exact=%s, min_x=%.1f, found=%d)" % (
            text, exact, min_x_logical, len(nodes),
        ))
    t = nodes[index]
    cx, cy = hl.logical_to_phys(t["x"] + t["w"] * 0.5, t["y"] + t["h"] * 0.5)
    hl.click_phys(cx, cy, settle_frames=settle_frames)
    _park_mouse(hl)


def _scroll_right_pane(hl, pct=100.0, pos_logical=None, min_width=200.0):
    svs = hl.find_nodes(
        lambda n: n.get("type") == "scroll_view"
        and _is_effectively_visible(n)
        and _node_rect_logical(n)[2] >= float(min_width)
    )
    if not svs:
        raise AssertionError("No visible right scroll_view found")
    right_sv = sorted(svs, key=lambda n: -_node_rect_logical(n)[2])[0]
    top = hl.session.context.get_top_screen()
    sv = top.GetBaseUIControl(right_sv["path"]).asScrollView()
    if pos_logical is not None and hasattr(sv, "SetScrollViewPos"):
        sv.SetScrollViewPos(float(pos_logical))
    else:
        sv.SetScrollViewPercentValue(float(pct))
    hl.step_frames(3)
    return right_sv["path"]


def _scroll_all_panes(hl, pct=100.0):
    """Scroll every visible scrollable scroll_view to `pct` (mirrors `scroll_all_bottom` in oracle)."""
    svs = hl.find_nodes(
        lambda n: n.get("type") == "scroll_view"
        and _is_effectively_visible(n)
        and _node_rect_logical(n)[2] >= 20.0
        and _node_rect_logical(n)[3] >= 20.0
    )
    top = hl.session.context.get_top_screen()
    scrolled = []
    for n in svs:
        ctrl = top.GetBaseUIControl(n["path"])
        if ctrl is None:
            continue
        sv = ctrl.asScrollView()
        if sv is None:
            continue
        sv.SetScrollViewPercentValue(float(pct))
        scrolled.append(n["path"])
    hl.step_frames(3)
    return scrolled


def _click_pack_tab(hl, tab_idx):
    tabs = _find_visible_buttons(
        hl,
        lambda n: ("/tab_0__" in (n.get("path") or "") or "/tab_1__" in (n.get("path") or ""))
        and _node_rect_logical(n)[0] >= 100.0,
    )
    tabs.sort(key=lambda n: _node_rect_logical(n)[0])
    if len(tabs) <= tab_idx:
        raise AssertionError("Expected >=2 pack tabs, found %d" % len(tabs))
    _click_node(hl, tabs[tab_idx], settle_frames=6)


def _click_switch_near_y(hl, target_y, min_x=200.0):
    btns = _find_visible_buttons(
        hl,
        lambda n: _node_rect_logical(n)[0] >= min_x
        and 24.0 <= _node_rect_logical(n)[2] <= 38.0
        and 12.0 <= _node_rect_logical(n)[3] <= 22.0
        and abs((_node_rect_logical(n)[1] + _node_rect_logical(n)[3] * 0.5) - target_y) <= 20.0,
    )
    btns.sort(key=lambda n: abs((_node_rect_logical(n)[1] + _node_rect_logical(n)[3] * 0.5) - target_y))
    if not btns:
        raise AssertionError("No switch button found near y=%.1f" % target_y)
    _click_node(hl, btns[0], settle_frames=6)


def _click_header_social_button(hl):
    btns = _find_visible_buttons(
        hl,
        lambda n: _node_rect_logical(n)[1] <= 10.0
        and _node_rect_logical(n)[0] >= 400.0
        and _node_rect_logical(n)[2] >= 35.0,
    )
    if not btns:
        raise AssertionError("Could not find header Social button")
    _click_node(hl, btns[0], settle_frames=8)


def _mount_fresh_screen(hl, element, settle_frames=8):
    from oreui.core._notifications import reset_notification_queues
    from oreui.core.metrics import set_animations_frozen
    reset_notification_queues()
    set_animations_frozen(not bool(getattr(hl, "animations_enabled", False)))
    if hl.pyreact.navigator.depth > 0:
        hl.pyreact.navigator.replace(element)
        hl.step_frames(settle_frames)
    else:
        hl.push_element(element, settle_frames=settle_frames)
    _park_mouse(hl)


def _setup_checkpoint_a_state(hl, node_meta, callback_log=None):
    """Mount and transition PyreactMC into the exact Checkpoint A state described by `node_meta`."""
    from oreui.templates.settings_screen import SettingsTemplate
    from oreui.templates.worlds_edit import EditWorldTemplate

    sid = node_meta.get("base_state_id") or node_meta["state_id"]
    group = node_meta["group"]
    route = node_meta.get("route_actual") or node_meta.get("route_requested") or ""
    in_game = bool(node_meta.get("in_game", 0))

    on_back = (lambda: callback_log.append("back")) if callback_log is not None else (lambda: None)
    on_play = (lambda: callback_log.append("play")) if callback_log is not None else None

    if group in (
        "main_menu", "misc_and_overlays", "pre_start", "new_player_path",
        "sign_in_and_account", "disconnected_and_errors", "storage",
    ):
        from oreui.core._route import reset_route_tracker
        from oreui.screens.router import OreRouterShell
        from oreui.tokens.harness_fixtures import clear_host_calls, reset_fixture_overrides
        from verify_scenarios import _execute_action

        reset_fixture_overrides()
        clear_host_calls()
        req_route = node_meta.get("route_requested") or route
        reset_route_tracker(req_route)
        _mount_fresh_screen(hl, OreRouterShell(initialRoute=req_route, inGame=in_game), settle_frames=8)
        for act in (node_meta.get("actions") or ()):
            op = act.get("op")
            if op == "park_mouse":
                _park_mouse(hl)
                continue
            ok_a, err_a = _execute_action(hl, act)
            if not ok_a:
                raise AssertionError("Batch 2 replay action failed on %s (%r): %s" % (sid, act, err_a))
        _park_mouse(hl)
        return

    if group == "play":
        from oreui.screens.play import AddServerScreen, PlayScreen
        if sid == "play_servers_add" or "/servers/add" in route:
            def _to_play_all(_payload=None):
                if callback_log is not None:
                    callback_log.append("back")
                hl.pyreact.navigator.replace(PlayScreen(initialTab="all", onBack=on_back))

            _mount_fresh_screen(hl, AddServerScreen(onBack=_to_play_all, onAdd=_to_play_all))
            return
        ptab = "all"
        if "/realms" in route or sid.startswith("play_realms"):
            ptab = "realms"
        elif "/servers" in route or sid.startswith("play_servers"):
            ptab = "servers"
        init_realm = "realm-2" if sid == "play_realms_joined" else None
        init_view = "list" if sid == "play_worlds_list" else "grid"
        _mount_fresh_screen(
            hl,
            PlayScreen(initialTab=ptab, initialViewMode=init_view, initialRealmId=init_realm, onBack=on_back),
        )
        if sid == "play_worlds_social_drawer":
            _click_header_social_button(hl)
        elif sid == "play_worlds_social_friend_menu":
            _click_header_social_button(hl)
            opts = _find_visible_buttons(hl, lambda n: "fr_opts_" in (n.get("path") or ""))
            opts.sort(key=lambda n: _node_rect_logical(n)[1])
            assert opts, "Could not find FriendRow trailing options button on Play"
            _click_node(hl, opts[0], settle_frames=6)
        elif sid == "play_worlds_exp_modal":
            _click_text(hl, u"失落神殿", exact=False, min_x_logical=0.0)
        elif sid == "play_realms_add_join_modal":
            _click_text(hl, u"添加/加入 Realm", exact=False, min_x_logical=0.0)
        return

    if group == "create_new_world":
        from oreui.screens.create_new_world import CreateNewWorldScreen, SeedTemplatesScreen
        from oreui.screens.play import PlayScreen

        def _cnw_back():
            if callback_log is not None:
                callback_log.append("back")
            hl.pyreact.navigator.replace(PlayScreen(initialTab="all", onBack=on_back))

        if sid == "cnw_seed_templates" or "/seed-templates" in route:
            _mount_fresh_screen(hl, SeedTemplatesScreen(onBack=_cnw_back))
            return
        ctab = "general"
        if "/advanced" in route or sid.startswith("cnw_advanced"):
            ctab = "advanced"
        elif "/multiplayer" in route or sid == "cnw_multiplayer":
            ctab = "multiplayer"
        elif "/cheats" in route or sid == "cnw_cheats":
            ctab = "cheats"
        elif "/resource-packs" in route or sid == "cnw_resource_packs":
            ctab = "resource_packs"
        elif "/behavior-packs" in route or sid == "cnw_behavior_packs":
            ctab = "behavior_packs"
        elif "/experimental" in route or sid == "cnw_experimental":
            ctab = "experimental"
        _mount_fresh_screen(hl, CreateNewWorldScreen(initialTab=ctab, onBack=_cnw_back))
        if sid in ("cnw_resource_packs", "cnw_behavior_packs"):
            _click_pack_tab(hl, 0)
        elif sid == "cnw_advanced_bottom":
            _scroll_right_pane(hl, 100.0)
            _park_mouse(hl)
        elif sid == "cnw_general_social_drawer":
            _click_header_social_button(hl)
        elif sid == "cnw_experimental_confirm_modal":
            _click_text(hl, u"村民交易平衡调整", exact=True, min_x_logical=200.0)
        return

    if group in ("edit_world", "edit_world_responsive", "social_drawer"):
        # Infer EditWorld initial tab from route
        tab = "general"
        if "/advanced" in route:
            tab = "advanced"
        elif "/multiplayer" in route:
            tab = "multiplayer"
        elif "/cheats" in route:
            tab = "cheats"
        elif "/resource-packs" in route or "/manifest-validation" in route:
            tab = "resource_packs"
        elif "/behavior-packs" in route:
            tab = "behavior_packs"
        elif "/experimental" in route:
            tab = "experimental"
        _mount_fresh_screen(hl, EditWorldTemplate(worldId="world-2", initialTab=tab, onBack=on_back, onPlay=on_play))

        if sid == "ew_resource_packs":
            _click_pack_tab(hl, 0)
        elif sid == "ew_behavior_packs":
            _click_pack_tab(hl, 0)
        elif sid == "ew_general_delete_modal":
            _scroll_right_pane(hl, 100.0)
            _click_text(hl, "删除世界", exact=True, min_x_logical=200.0)
        elif sid == "ew_general_thumbnail_modal":
            # Edit thumbnail button is 22x22 inside left sidebar preview
            btns = _find_visible_buttons(
                hl,
                lambda n: _node_rect_logical(n)[0] <= 40.0
                and 90.0 <= _node_rect_logical(n)[1] <= 155.0
                and 18.0 <= _node_rect_logical(n)[2] <= 26.0,
            )
            assert btns, "Could not find edit-thumbnail-button"
            _click_node(hl, btns[0], settle_frames=6)
        elif sid == "ew_general_bottom":
            _scroll_all_panes(hl, 100.0)
            _park_mouse(hl)
        elif sid == "ew_advanced_bottom_2x_1260x720":
            _scroll_right_pane(hl, 100.0)
            _park_mouse(hl)
        elif sid == "ew_advanced_social_drawer":
            _click_header_social_button(hl)
        elif sid == "ew_resource_packs_social_drawer":
            _click_pack_tab(hl, 0)
            _click_header_social_button(hl)
        elif sid.startswith("ew_advanced_simdist_dropdown_"):
            _scroll_right_pane(hl, 100.0)
            _click_text(hl, "8 个区块", exact=True, min_x_logical=150.0)
        elif sid == "ew_multiplayer_off":
            # First switch at top of multiplayer tab
            _click_switch_near_y(hl, 44.0, min_x=200.0)
        elif sid == "ew_cheats_on":
            # Top cheats switch
            _click_switch_near_y(hl, 44.0, min_x=200.0)
        elif sid == "ew_resource_packs_expand_local":
            _click_pack_tab(hl, 0)
            _click_text(hl, "Ore UI 高清界面包", exact=True, min_x_logical=200.0)
        elif sid == "ew_resource_packs_expand_global":
            _click_pack_tab(hl, 0)
            _click_text(hl, "原版基础材质 (全局)", exact=True, min_x_logical=200.0)
        elif sid == "ew_resource_packs_tech_details":
            _click_pack_tab(hl, 0)
            _click_text(hl, "Ore UI 高清界面包", exact=True, min_x_logical=200.0)
            _click_text(hl, "技术详细信息", exact=True, min_x_logical=200.0)
        elif sid == "ew_resource_packs_available":
            _click_pack_tab(hl, 1)
        elif sid == "ew_resource_packs_available_owned":
            _click_pack_tab(hl, 1)
            _click_text(hl, "已拥有", exact=False)
        elif sid == "ew_resource_packs_active_two_local":
            from oreui.core._notifications import reset_notification_queues
            _click_pack_tab(hl, 1)
            _click_text(hl, "已拥有", exact=False)
            act_btns = _find_visible_buttons(hl, lambda n: "pack_action__" in (n.get("path") or ""))
            act_btns.sort(key=lambda n: _node_rect_logical(n)[1])
            assert act_btns, "Could not find pack activate button"
            _click_node(hl, act_btns[0], settle_frames=6)
            _click_pack_tab(hl, 0)
            # Offline Chromium harness does not render native C++ toast_screen.json#snackbar;
            # snackbar activation trigger & visuals are verified separately by Ch3B & Ch4 Mealy gates.
            reset_notification_queues()
            hl.step_frames(2)
        elif sid == "ew_behavior_packs_available":
            _click_pack_tab(hl, 1)
        elif sid == "ew_experimental_confirm_modal":
            _click_text(hl, "村民交易平衡调整", exact=True, min_x_logical=200.0)
        elif sid == "social_drawer_tab1_people":
            _click_header_social_button(hl)
        elif sid == "social_drawer_tab2_party":
            _click_header_social_button(hl)
            tabs = _find_visible_buttons(
                hl,
                lambda n: "/tab_1__" in (n.get("path") or "") and _node_rect_logical(n)[0] >= 440.0,
            )
            assert tabs, "Could not find Social Drawer Tab 2 (party)"
            _click_node(hl, tabs[0], settle_frames=6)
        elif sid == "social_drawer_friend_options_menu":
            _click_header_social_button(hl)
            opts = _find_visible_buttons(hl, lambda n: "fr_opts_" in (n.get("path") or ""))
            opts.sort(key=lambda n: _node_rect_logical(n)[1])
            assert opts, "Could not find FriendRow trailing options button"
            _click_node(hl, opts[0], settle_frames=6)
        return

    # SettingsTemplate (main or in-game)
    cat = "accessibility"
    if "/oreui-settings/" in route:
        cat = route.split("/oreui-settings/", 1)[1].split("?", 1)[0].strip("/")
    if sid == "settings_video_gamma":
        cat = "video"
    _mount_fresh_screen(hl, SettingsTemplate(initialCategory=cat, inGame=in_game, onBack=on_back))

    if sid == "settings_accessibility_reset_modal":
        _scroll_right_pane(hl, 100.0)
        _click_text(hl, "重置为默认", exact=True, min_x_logical=200.0)
    elif sid == "settings_video_gamma":
        _click_text(hl, "校准", exact=True, min_x_logical=400.0)
    elif sid == "settings_touch_mode_joystick":
        _click_text(hl, "摇杆与点按交互", exact=True, min_x_logical=200.0)
    elif sid == "settings_touch_mode_dpad":
        _click_text(hl, "方向键与点按", exact=True, min_x_logical=200.0)
    elif sid == "settings_kb_mouse_keybinds":
        _scroll_right_pane(hl, pos_logical=375.0)
    elif sid == "settings_kb_mouse_keybind_clicked":
        _scroll_right_pane(hl, pos_logical=331.0)
        _click_text(hl, "W", exact=True, min_x_logical=300.0)
    elif sid == "settings_ingame_game_cheats_section":
        _scroll_right_pane(hl, 100.0)
        _park_mouse(hl)
    elif sid == "settings_ingame_creative_modal":
        _click_text(hl, "创造", exact=True, min_x_logical=200.0)
    elif sid == "settings_ingame_cheats_modal":
        _scroll_right_pane(hl, 100.0)
        _click_text(hl, "激活作弊", exact=True, min_x_logical=200.0)
    elif sid in ("settings_main_accessibility_bottom", "settings_main_video_bottom"):
        _scroll_right_pane(hl, 100.0)
        _park_mouse(hl)


# ---------------------------------------------------------------------------
# Channel 1: Zero-Tolerance Textless 8-Connected Component Pixel Gate
# ---------------------------------------------------------------------------

def _run_channel1_pixel_gate(hl, node_meta, out_dir, threshold, min_area, use_allowlist):
    sid = node_meta["state_id"]
    base_sid = node_meta.get("base_state_id") or sid
    ref_base_rel = node_meta["files"]["official_base_png"]
    ref_base_path = os.path.join(_OREUI_REPO, ref_base_rel)
    actual_dir = os.path.join(out_dir, "renders")
    _ensure_dirs(actual_dir)
    actual_base_path = os.path.join(actual_dir, "%s_base.png" % sid)
    actual_full_path = os.path.join(actual_dir, "%s_full.png" % sid)
    ref_full_path = os.path.join(_OREUI_REPO, node_meta["files"]["official_full_png"])
    hl.render_png(actual_full_path)
    full = hl.session.diff_png(
        ref_full_path, actual_png_path=actual_full_path, threshold=0, min_component_area=1,
        use_excluded_masks=False,
    )["global"]

    hidden = _hide_all_text_glyphs(hl)
    try:
        hl.render_png(actual_base_path)
    finally:
        _restore_hidden_glyphs(hl, hidden)

    masks = _profile_canvas_masks(base_sid, node_meta["viewport"], node_meta["gui_scale"]) if use_allowlist else []
    if use_allowlist and base_sid == "ew_resource_packs_tech_details":
        # External non-OreUI legacy native C++ JSON UI route (`/manifest-validation/...`),
        # matching Ch2 & Ch3A where offline Chromium renders cohtml_mock_engine.js's HTML stub.
        masks = list(masks) + [{
            "control_path": "/manifest-validation",
            "renderer": "LegacyJsonUiBridgeStub",
            "rect_phys": [0, 0, int(node_meta["viewport"][0]), int(node_meta["viewport"][1])],
        }]
    raw = hl.session.diff_png(
        ref_base_path, actual_png_path=actual_base_path, threshold=0, min_component_area=1,
        use_excluded_masks=False,
    )["global"]
    diff = hl.session.diff_png(
        ref_base_path,
        actual_png_path=actual_base_path,
        threshold=threshold,
        max_clusters=8,
        max_components=64,
        min_component_area=min_area,
        use_excluded_masks=bool(masks),
        excluded_masks=masks if masks else None,
    )
    comps = (diff or {}).get("components") or []
    glob = (diff or {}).get("global") or {}
    failed_comps = [c for c in comps if int(c.get("area", 0)) >= int(min_area)]

    montage_path = None
    if failed_comps:
        fail_dir = os.path.join(out_dir, "failures")
        _ensure_dirs(fail_dir)
        montage_path = os.path.join(fail_dir, "%s_ch1_diff.png" % sid)
        hl.session.diff_png(
            ref_base_path,
            actual_png_path=actual_base_path,
            montage_out_path=montage_path,
            threshold=threshold,
            max_clusters=6,
            max_components=64,
            min_component_area=min_area,
            use_excluded_masks=bool(masks),
            excluded_masks=masks if masks else None,
        )

    return {
        "passed": len(failed_comps) == 0,
        "full": {"reference_png": ref_full_path, "actual_png": actual_full_path,
                 "mismatch_pixels": int(full["mismatch_pixels"])},
        "reference_base_png": ref_base_path,
        "actual_base_png": actual_base_path,
        "raw_mismatch_pixels": int(raw["mismatch_pixels"]),
        "raw_exact": raw["mismatch_pixels"] == 0,
        "excluded_masks": masks,
        "hidden_glyphs": len(hidden),
        "mismatch_pixels": int(glob.get("mismatch_pixels", 0)),
        "mismatch_ratio": round(float(glob.get("mismatch_ratio", 0.0)), 6),
        "max_channel_delta": int(glob.get("max_channel_delta", 0)),
        "component_count": len(failed_comps),
        "largest_area": int(failed_comps[0]["area"]) if failed_comps else 0,
        "components": failed_comps[:16],
        "montage_path": montage_path,
    }


# ---------------------------------------------------------------------------
# Channel 2: 5 Automatic Text Geometry & Property Assertions
# ---------------------------------------------------------------------------

def _family_class(name):
    s = (name or "").lower()
    if "ten" in s:
        return "ten"
    if "five" in s or "heading" in s:
        return "heading"
    if "seven" in s or "pixel" in s:
        return "pixel"
    if "noto" in s or "body" in s or "sans" in s or "mono" in s:
        return "sans"
    return "pixel"


def _parse_rgb_css(css_rgb):
    if not css_rgb:
        return [255, 255, 255]
    s = str(css_rgb).strip()
    if "(" in s and ")" in s:
        parts = s.split("(", 1)[1].split(")", 1)[0].split(",")
        if len(parts) >= 3:
            return [int(round(float(parts[0]))), int(round(float(parts[1]))), int(round(float(parts[2])))]
    return [255, 255, 255]


def _normalize_text_for_match(s):
    return " ".join((s or "").strip().split())


def _run_channel2_text_gate(hl, node_meta, use_allowlist):
    sid = node_meta["state_id"]
    base_sid = node_meta.get("base_state_id") or sid
    off_path = os.path.join(_OREUI_REPO, node_meta["files"]["text_nodes_json"])
    off_raw = _load_json(off_path)
    allow_texts = _ALLOWLISTED_TEXTS_BY_STATE.get(base_sid, set()) if use_allowlist else set()

    tree = hl.dump_tree()
    py_all = _collect_ore_text_nodes(hl, tree)
    py_nodes = [p for p in py_all if not p["occluded"]]
    has_overlay = any(p["occluded"] for p in py_all)

    # Official non-occluded text nodes inside viewport
    vp_w = float(node_meta["viewport"][0]) / float(node_meta["gui_scale"])
    vp_h = float(node_meta["viewport"][1]) / float(node_meta["gui_scale"])
    off_nodes = []
    # elementFromPoint sees the tutorial's transparent positioning container.
    # Where two labels in the same foreground scroll view partially overlap, check BOTH
    # against their measured DOM boxes instead of dropping the lower label (never un-occluding
    # background screen nodes outside the contiguous foreground overlay DOM span).
    vis_indices = [idx for idx, item in enumerate(off_raw) if not item.get("occluded_by_overlay")]
    first_vis_idx = vis_indices[0] if vis_indices else 0
    last_vis_idx = vis_indices[-1] if vis_indices else -1
    visible_in_scroll = [o for o in off_raw if not o.get("occluded_by_overlay") and o.get("testid") == "scroll-view"]
    partial_pairs = set()
    for idx_o, o in enumerate(off_raw):
        if o.get("occluded_by_overlay"):
            if not (first_vis_idx <= idx_o <= last_vis_idx):
                continue
            for front in visible_in_scroll:
                x, y, w, h = front["clip_rect"]
                if (x <= o["x"] < front["x"] < o["x"] + o["w"] <= x + w
                        and y <= o["y"] < front["y"] + front["h"]
                        and front["y"] < o["y"] + o["h"] <= y + h):
                    partial_pairs.add((_normalize_text_for_match(o["text"]), _normalize_text_for_match(front["text"])))
                    break
            else:
                continue
        # Playwright extractor doesn't flag background <input> text under overlay scrims;
        # exclude background <input> values when an overlay modal/drawer scrim is active.
        if has_overlay and o.get("is_input"):
            continue
        txt = _normalize_text_for_match(o.get("text"))
        if not txt or txt in allow_texts:
            continue
        ox, oy, ow, oh = float(o["x"]), float(o["y"]), float(o["w"]), float(o["h"])
        if ox + ow <= 0.5 or oy + oh <= 0.5 or ox >= vp_w - 0.5 or oy >= vp_h - 0.5:
            continue
        off_nodes.append(o)

    violations = {
        "missing_texts": [],
        "extra_texts": [],
        "text_overlaps": [],
        "container_overflows": [],
        "geometry_mismatches": [],
        "property_mismatches": [],
    }

    if partial_pairs:
        by_path, parent_of, _, _ = _index_tree_with_parents(tree)
        for p in py_nodes:
            path = p["native_path"]
            p["draw_layer"] = 0
            while path:
                p["draw_layer"] += int(by_path[path].get("layer") or 0)
                path = parent_of.get(path)

    # Assertion 2: Zero same-layer text-to-text overlap collision (catches Fig 1!)
    for i in range(len(py_nodes)):
        a = py_nodes[i]
        for j in range(i + 1, len(py_nodes)):
            b = py_nodes[j]
            if a["layer"] != b["layer"]:
                continue
            ov_w = min(a["x"] + a["w"], b["x"] + b["w"]) - max(a["x"], b["x"])
            ov_h = min(a["y"] + a["h"], b["y"] + b["h"]) - max(a["y"], b["y"])
            if ov_w > 2.0 and ov_h > 2.0:
                if partial_pairs:
                    back, front = sorted((a, b), key=lambda item: item["draw_layer"])
                    pair = (_normalize_text_for_match(back["text"]), _normalize_text_for_match(front["text"]))
                    if pair in partial_pairs and back["draw_layer"] < front["draw_layer"]:
                        continue
                violations["text_overlaps"].append({
                    "text_a": a["text"],
                    "rect_a": [a["x"], a["y"], a["w"], a["h"]],
                    "text_b": b["text"],
                    "rect_b": [b["x"], b["y"], b["w"], b["h"]],
                    "overlap": [round(ov_w, 2), round(ov_h, 2)],
                })

    # Assertion 3: Zero container overflow / clipping beyond parent box (catches Fig 5!)
    for p in py_nodes:
        if p["ellipsis"] or p["is_field_text"]:
            continue
        px, py, pw, ph = p["parent_rect"]
        # Only flag if ink exceeds BOTH its own box AND its immediate parent box significantly
        if pw > 0.0 and p["w"] > pw + 2.5 and p["x"] + p["w"] > px + pw + 2.5:
            violations["container_overflows"].append({
                "text": p["text"],
                "ink_w": p["w"],
                "parent_w": pw,
                "overflow_x": round((p["x"] + p["w"]) - (px + pw), 2),
                "native_path": p["native_path"],
            })

    # External non-OreUI legacy native JSON UI route (`/manifest-validation/...`):
    # enforce zero overlaps & zero container overflows on our bridge UI, while skipping
    # text pairing against the offline Chromium harness's placeholder HTML stub.
    if use_allowlist and base_sid == "ew_resource_packs_tech_details":
        passed = (not violations["text_overlaps"]) and (not violations["container_overflows"])
        return {
            "passed": passed,
            "official_count": len(off_nodes),
            "pyreact_count": len(py_nodes),
            "matched_count": 0,
            "external_legacy_bridge": True,
            "counts": dict((k, len(v)) for k, v in violations.items()),
            "violations": dict((k, v[:12]) for k, v in violations.items()),
        }

    # Greedy 1:1 pairing between official and Pyreact text nodes by text + nearest position
    used_py = set()
    matched_pairs = []
    for o in off_nodes:
        otxt = _normalize_text_for_match(o.get("text"))
        ox, oy = float(o["x"]), float(o["y"])
        best_idx = None
        best_dist = 1e9
        for idx, p in enumerate(py_nodes):
            if idx in used_py:
                continue
            ptxt = _normalize_text_for_match(p["text"])
            if ptxt == otxt:
                dist = abs(p["x"] - ox) + abs(p["y"] - oy)
                if dist < best_dist:
                    best_dist = dist
                    best_idx = idx
        if best_idx is not None:
            used_py.add(best_idx)
            matched_pairs.append((o, py_nodes[best_idx]))
        else:
            violations["missing_texts"].append({
                "text": otxt,
                "official_xy": [round(ox, 2), round(oy, 2)],
            })

    for idx, p in enumerate(py_nodes):
        if idx not in used_py:
            ptxt = _normalize_text_for_match(p["text"])
            if ptxt in allow_texts:
                continue
            violations["extra_texts"].append({
                "text": ptxt,
                "pyreact_xy": [p["x"], p["y"]],
            })

    # Assertions 4 & 5: Geometry + line_count + typography properties on matched pairs
    # G6 tightened tolerance: compare X edge (`|dx| <= 1.5`) and vertical line-box center
    # (`dy_center = (py_y + py_h*0.5) - (off_y + off_h*0.5)`, eliminating the constant
    # 1.0..2.0px CSS Range glyph-box vs line-box half-leading offset) at `|dy_center| <= 1.5`!
    max_abs_dx = 0.0
    max_abs_dy = 0.0
    for o, p in matched_pairs:
        ox, oy, oh = float(o["x"]), float(o["y"]), float(o["h"])
        dx = p["x"] - ox
        dy_box = p["y"] - oy
        dy = (p["y"] + p["h"] * 0.5) - (oy + oh * 0.5)
        if abs(dx) > max_abs_dx:
            max_abs_dx = abs(dx)
        if abs(dy) > max_abs_dy:
            max_abs_dy = abs(dy)
        off_lines = int(o.get("line_count", 1) or 1)
        if abs(dx) > 1.5 or abs(dy) > 1.5 or p["line_count"] != off_lines:
            violations["geometry_mismatches"].append({
                "text": p["text"],
                "off_xy": [round(ox, 2), round(oy, 2)],
                "py_xy": [p["x"], p["y"]],
                "dx": round(dx, 2),
                "dy": round(dy, 2),
                "dy_box": round(dy_box, 2),
                "off_lines": off_lines,
                "py_lines": p["line_count"],
            })

        off_fam = _family_class(o.get("font_family_primary"))
        py_fam = _family_class(p["font_family"])
        off_sz = float(o.get("font_size_logical", 8.0))
        off_bold = bool(o.get("bold", False))
        off_shadow = str(o.get("shadow", "none")).lower() not in ("", "none")
        off_rgb = _parse_rgb_css(o.get("color"))
        rgb_diff = max(abs(off_rgb[k] - p["rgb"][k]) for k in range(3))

        prop_diffs = []
        # Noto Sans SC / monospace are mapped onto pixel/body in Bedrock movable type; compare Ten vs non-Ten strictly
        if (off_fam == "ten") != (py_fam == "ten"):
            prop_diffs.append("family:%s!=%s" % (py_fam, off_fam))
        if abs(p["font_size"] - off_sz) > 0.6:
            prop_diffs.append("size:%.1f!=%.1f" % (p["font_size"], off_sz))
        if p["bold"] != off_bold:
            prop_diffs.append("bold:%s!=%s" % (p["bold"], off_bold))
        if p["shadow"] != off_shadow:
            prop_diffs.append("shadow:%s!=%s" % (p["shadow"], off_shadow))
        if rgb_diff > 28:
            prop_diffs.append("rgb:%s!=%s" % (p["rgb"], off_rgb))
        if prop_diffs:
            violations["property_mismatches"].append({
                "text": p["text"],
                "diffs": prop_diffs,
            })

    total_issues = sum(len(v) for v in violations.values())
    return {
        "passed": total_issues == 0,
        "official_count": len(off_nodes),
        "pyreact_count": len(py_nodes),
        "matched_count": len(matched_pairs),
        "max_abs_dx": round(max_abs_dx, 3),
        "max_abs_dy": round(max_abs_dy, 3),
        "issue_count": total_issues,
        "violations": violations,
    }


# ---------------------------------------------------------------------------
# Channel 3A: Causal Dead-Control Detector
# ---------------------------------------------------------------------------

def _collect_causal_text_sets(hl, tree=None):
    """Return `(texts_sig, vis_texts, mounted_texts)` in a single Fiber walk for Ch3A edge checks."""
    from oreui.tokens.typography import layout_text

    if tree is None:
        tree = hl.dump_tree()
    by_path, _parent_of, clip_rect_of, eff_layer_of = _index_tree_with_parents(tree)
    vp_w = float(hl.res["phys_width"]) / float(hl.gui_scale)
    vp_h = float(hl.res["phys_height"]) / float(hl.gui_scale)
    scrim_layer = _detect_overlay_scrim_layer(by_path, eff_layer_of, vp_w, vp_h)

    host = hl.pyreact.host._ACTIVE_HOST[0]
    if host is None and hl.pyreact.navigator.top is not None:
        host = hl.pyreact.navigator.top._host
    if host is None or host._root_fiber is None:
        return ((), set(), {})

    texts_sig = []
    vis_texts = set()
    mounted_counts = {}

    def _walk_fiber(fiber):
        if fiber is None or not getattr(fiber, "_mounted", False):
            return
        pstate = getattr(fiber, "primitive_state", None) or {}
        sig = pstate.get("ore_text_paint")
        npath = getattr(fiber, "native_path", None)
        if sig is not None and npath and npath in by_path:
            node = by_path[npath]
            if _is_effectively_visible(node):
                (
                    tval, family, bold, spacing, line_h, font_sz,
                    _box_w, _box_h, _rgb, alpha, align, _shadow,
                    single_line, ellipsis, gscale,
                ) = sig[:15]
                text_str = tval.strip()
                if text_str and alpha > 0.01:
                    layer = eff_layer_of.get(npath, 0)
                    occluded = (scrim_layer is not None and layer < scrim_layer)
                    norm_txt = _normalize_text_for_match(text_str)
                    if not occluded and norm_txt:
                        mounted_counts[norm_txt] = mounted_counts.get(norm_txt, 0) + 1
                    gx, gy, gw, gh = _node_rect_logical(node)
                    clip = clip_rect_of.get(npath) or (0.0, 0.0, vp_w, vp_h)
                    cx0 = max(0.0, clip[0])
                    cy0 = max(0.0, clip[1])
                    cx1 = min(vp_w, clip[0] + clip[2])
                    cy1 = min(vp_h, clip[1] + clip[3])
                    eff_max_w = (gw if ellipsis else None) if single_line else gw
                    _pieces, widths = layout_text(
                        tval, font_sz, width=eff_max_w, spacing=spacing,
                        font_family=family, bold=bold, gui_scale=gscale,
                        single_line=single_line, ellipsis=ellipsis,
                    )
                    ink_w = max(widths) if widths else 0.0
                    line_count = max(1, len(widths))
                    ink_h = line_count * float(line_h)
                    draw_x = gx
                    if align == hl.pyreact.TextAlignment.center:
                        draw_x = gx + (gw - ink_w) * 0.5
                    elif align == hl.pyreact.TextAlignment.right:
                        draw_x = gx + (gw - ink_w)
                    vis_w = min(draw_x + ink_w, cx1) - max(draw_x, cx0)
                    vis_h = min(gy + ink_h, cy1) - max(gy, cy0)
                    if vis_w > 1.0 and vis_h > 1.0:
                        texts_sig.append((text_str, round(draw_x, 1), round(gy, 1), bool(occluded)))
                        if not occluded and norm_txt:
                            vis_texts.add(norm_txt)
        for ch in getattr(fiber, "child_fibers", None) or ():
            _walk_fiber(ch)

    _walk_fiber(host._root_fiber)
    return (tuple(texts_sig), vis_texts, mounted_counts)


def _snapshot_causal_sig(hl, callback_log, sound_count, need_pixels=True, tree=None):
    """Structured structural + full-frame pixel + sound signature for Ch3A edge-target verification."""
    from oreui.core._route import get_current_route
    texts_sig, vis_texts, mounted_counts = _collect_causal_text_sets(hl, tree=tree)
    pix_hash = None
    if need_pixels:
        frame = hl.session.render_rgba_fast(draw_placeholders=False, force_full=True)
        rgba = frame["rgba"]
        # Hash full RGBA buffer (no ::16 stride!) so 1-2px text carets & thin borders never slip between samples.
        pix_hash = hash(rgba) if isinstance(rgba, (str, bytes)) else hash(bytes(rgba))
    return {
        "cb_count": len(callback_log),
        "callbacks": list(callback_log),
        "sound_count": int(sound_count),
        "route": get_current_route(),
        "texts_sig": texts_sig,
        "vis_texts": vis_texts,
        "mounted_counts": mounted_counts,
        "pix_hash": pix_hash,
    }


def _hit_interactive_at_phys(hl, px, py, tree_index=None):
    """Return top-most visible interactive Pyreact node ('button'/'slider'/'edit_box') covering (px, py)."""
    scale = float(hl.gui_scale)
    lx = float(px) / scale
    ly = float(py) / scale
    ht = hl.session.hit_test(lx, ly)
    if isinstance(ht, dict) and ht.get("path"):
        hit_node = tree_index[0].get(ht["path"]) if tree_index is not None else hl.node_by_path(ht["path"])
        if hit_node is not None and hit_node.get("type") in ("button", "slider", "edit_box") and _is_effectively_visible(hit_node):
            return hit_node
    if tree_index is not None:
        by_path, _parent_of, _clip_of, layer_of = tree_index
    else:
        tree = hl.dump_tree()
        by_path, _parent_of, _clip_of, layer_of = _index_tree_with_parents(tree)
    hits = []
    for path, n in by_path.items():
        if n.get("type") not in ("button", "slider", "edit_box") or not _is_effectively_visible(n):
            continue
        x, y, w, h = _node_rect_logical(n)
        if w <= 0.5 or h <= 0.5:
            continue
        if x <= lx <= x + w and y <= ly <= y + h:
            hits.append((int(layer_of.get(path, n.get("layer", 0))), w * h, n))
    if not hits:
        return None
    # Prefer highest cumulative layer, then smallest area (most specific control)
    hits.sort(key=lambda item: (-item[0], item[1]))
    return hits[0][2]


def _find_disabled_control_in_bbox(hl, bx, by, bw, bh, tree_index=None):
    """Return a visible disabled interactive control whose center falls inside official `bbox_px`."""
    scale = float(hl.gui_scale)
    lx0 = float(bx) / scale - 2.0
    ly0 = float(by) / scale - 2.0
    lx1 = float(bx + bw) / scale + 2.0
    ly1 = float(by + bh) / scale + 2.0
    if tree_index is not None:
        by_path, _parent_of, _clip_of, layer_of = tree_index
    else:
        by_path, _parent_of, _clip_of, layer_of = _index_tree_with_parents(hl.dump_tree())
    vp_w = float(hl.res["phys_width"]) / scale
    vp_h = float(hl.res["phys_height"]) / scale
    scrim_layer = _detect_overlay_scrim_layer(by_path, layer_of, vp_w, vp_h)
    for path, n in by_path.items():
        if n.get("type") not in ("button", "slider", "edit_box"):
            continue
        if not _is_effectively_visible(n) or n.get("enabled") is not False:
            continue
        if scrim_layer is not None and layer_of.get(path, 0) < scrim_layer:
            continue
        x, y, w, h = _node_rect_logical(n)
        if w <= 0.5 or h <= 0.5:
            continue
        ncx = x + w * 0.5
        ncy = y + h * 0.5
        if lx0 <= ncx <= lx1 and ly0 <= ncy <= ly1:
            return n
    return None


def _is_static_focus_wrapper(ctrl, scale):
    """Return True strictly for non-interactive static focus wrappers (plain labels/headings with 0 functional DOM delta)."""
    kind = ctrl.get("kind") or ""
    testid = (ctrl.get("testid") or "").strip()
    text = (ctrl.get("text") or "").strip()
    route_before = ctrl.get("route_before") or ""
    route_after = ctrl.get("route_after") or ""
    route_changed = bool(ctrl.get("route_changed") or (route_after and route_before and route_after != route_before))
    if testid or route_changed or (not text):
        return False
    if ctrl.get("new_texts") or ctrl.get("removed_texts"):
        return False
    if abs(int(ctrl.get("dom_count_delta") or 0)) > 3:
        return False
    if kind == "interactive":
        return True
    # Chromium's `r.left < 405` sidebar_tab heuristic can misfire on centered fullscreen slider captions (e.g. Gamma)
    # whose logical box is far right of the sidebar (x > 100) and wider than any sidebar (> 230 logical px).
    if kind == "sidebar_tab":
        bbox = ctrl.get("bbox_px") or [0, 0, 0, 0]
        lx = float(bbox[0]) / float(scale)
        lw = float(bbox[2]) / float(scale)
        if lx > 100.0 and lw > 230.0:
            return True
    return False


def _build_in_scope_route_prefixes(pc_manifest):
    """Derive dynamic in-scope route prefixes from active manifest + Checkpoint A base routes."""
    prefixes = set(["/edit-world/world-2/", "/oreui-settings/"])
    for n in (pc_manifest or {}).get("nodes") or ():
        r = str(n.get("route_actual") or n.get("route") or "").strip()
        if not r:
            continue
        base = r.split("?", 1)[0].strip()
        if not base.startswith("/"):
            continue
        segs = [s for s in base.split("/") if s]
        if segs:
            prefixes.add("/" + segs[0] + "/")
            prefixes.add("/" + segs[0])
        if len(segs) >= 2:
            prefixes.add("/" + segs[0] + "/" + segs[1])
            prefixes.add("/" + segs[0] + "/" + segs[1] + "/")
    return sorted(prefixes)


def _is_in_scope_route(route, in_scope_prefixes=None):
    r = str(route or "").strip()
    if not r:
        return False
    if "?socialDrawerTab=" in r or "&socialDrawerTab=" in r:
        return True
    base = r.split("?", 1)[0].rstrip("/")
    prefixes = in_scope_prefixes or ("/edit-world/world-2/", "/oreui-settings/")
    for p in prefixes:
        p_clean = str(p).rstrip("/")
        if not p_clean:
            continue
        if base == p_clean or base.startswith(p_clean + "/"):
            return True
    return False


def _is_already_selected_sidebar_tab(hl, cx, cy, kind, text, hit=None, tree_index=None):
    by_path = tree_index[0] if tree_index is not None else None
    if hit is None:
        hit = _hit_interactive_at_phys(hl, cx, cy, tree_index=tree_index)
    if kind == "tab":
        # Active OreTabBar tab renders `tab_selected` skin and intentionally has onClick=None, sound=None
        if hit is not None:
            def_path = (hit.get("path") or "") + "/default"
            def_node = by_path.get(def_path) if by_path is not None else hl.node_by_path(def_path)
            if def_node is not None and "tab_selected" in str(def_node.get("texture") or ""):
                return True
        return False
    if kind not in ("sidebar_tab", "interactive"):
        return False
    # NativeOreNavSelected sets `/default/mid_fill` visible=True strictly on the active sidebar tab
    if hit is not None:
        mid_path = (hit.get("path") or "") + "/default/mid_fill"
        mid = by_path.get(mid_path) if by_path is not None else hl.node_by_path(mid_path)
        if mid is not None and _is_effectively_visible(mid):
            return True
        # Already-selected OreRadio intentionally has repeat_select_silent=True (G8b audio manifest)
        def_path = (hit.get("path") or "") + "/default"
        def_node = by_path.get(def_path) if by_path is not None else hl.node_by_path(def_path)
        if def_node is not None and "radio_on" in str(def_node.get("texture") or ""):
            return True
        # Already-selected RealmListItem paints sibling `realm_row_sel_bg` visible=True
        parent_of = tree_index[1] if tree_index is not None else None
        p_path = parent_of.get(hit.get("path") or "") if parent_of is not None else None
        if p_path and by_path is not None:
            p_node = by_path.get(p_path)
            for sib in (p_node.get("children") or ()) if isinstance(p_node, dict) else ():
                if "realm_row_sel_bg__" in (sib.get("path") or "") and _is_effectively_visible(sib):
                    return True
    if kind != "sidebar_tab":
        return False
    # Fallback: check if right pane top heading (y < 60, x > 200) already matches this exact sidebar tab label
    lbl = _normalize_text_for_match(text)
    if lbl:
        for t in _collect_ore_text_nodes(hl):
            if not t["occluded"] and t["x"] >= 200.0 and t["y"] <= 60.0 and _normalize_text_for_match(t["text"]) == lbl:
                return True
    return False


def _is_esc_dismissible_state(base_sid):
    return (
        "_modal" in base_sid
        or "social_drawer" in base_sid
        or "_dropdown" in base_sid
        or "gamma" in base_sid
    )


def _probe_esc_dismissal(hl, node_meta):
    """G7: Verify Esc (`key_press(27, True)`) visually/structurally dismisses modal / drawer / dropdown / gamma subpage."""
    base_sid = node_meta.get("base_state_id") or node_meta["state_id"]
    if not _is_esc_dismissible_state(base_sid):
        return None
    cb_log = []
    _setup_checkpoint_a_state(hl, node_meta, callback_log=cb_log)
    hl.clear_sounds()
    before = _snapshot_causal_sig(hl, cb_log, 0, need_pixels=True)
    hl.session.key_press(27, True)
    hl.session.key_press(27, False)
    hl.step_frames(6)
    _park_mouse(hl)
    snd_cnt = len(hl.sounds())
    after = _snapshot_causal_sig(hl, cb_log, snd_cnt, need_pixels=True)
    texts_changed = (after["texts_sig"] != before["texts_sig"])
    pix_changed = (after["pix_hash"] != before["pix_hash"])
    dismissed = bool(texts_changed or pix_changed)
    return {
        "tested": True,
        "dismissed": dismissed,
        "texts_changed": texts_changed,
        "pix_changed": pix_changed,
        "sounds": snd_cnt,
    }


def _probe_pc_wheel_scrollability(hl, node_meta):
    """G7: For PC scrollable states (visible `scroll_mouse/scroll_view` with content > viewport),
    verify a real mouse wheel event changes scroll position (`scroll_pos > 0` or `< max`)."""
    if int(node_meta.get("input_method", 2)) == 1:
        return None
    base_sid = node_meta.get("base_state_id") or node_meta["state_id"]
    if _is_esc_dismissible_state(base_sid):
        return None
    _setup_checkpoint_a_state(hl, node_meta)
    top = hl.session.context.get_top_screen()
    svs = hl.find_nodes(
        lambda n: n.get("type") == "scroll_view"
        and "scroll_mouse/scroll_view" in (n.get("path") or "")
        and _is_effectively_visible(n)
    )
    scrollable = []
    for sv in svs:
        gx, gy, gw, gh = _node_rect_logical(sv)
        if gw < 40.0 or gh < 40.0:
            continue
        ctrl_base = top.GetBaseUIControl(sv["path"])
        if ctrl_base is None:
            continue
        ctrl = ctrl_base.asScrollView()
        if ctrl is None or not hasattr(ctrl, "GetScrollViewContentControl"):
            continue
        content = ctrl.GetScrollViewContentControl()
        if content is None:
            continue
        c_sz = content.GetSize()
        v_sz = ctrl.GetSize()
        max_scroll = float(c_sz[1]) - float(v_sz[1])
        if max_scroll > 2.0:
            scrollable.append((gw, sv, ctrl, max_scroll))
    if not scrollable:
        return None
    # Prefer the widest scrollable pane (typically right content pane, else left sidebar)
    scrollable.sort(key=lambda item: -item[0])
    _gw, sv_node, sv_ctrl, max_scroll = scrollable[0]
    p0 = float(sv_ctrl.GetScrollViewPos())
    # Scroll down if near top, scroll up if already at bottom (`_bottom` states)!
    delta_y = 3.0 if p0 > max_scroll * 0.5 else -3.0
    cx, cy = hl.node_center_phys(sv_node)
    hl.wheel_phys(cx, cy, delta_y, settle_frames=3)
    p1 = float(sv_ctrl.GetScrollViewPos())
    moved = (p1 > p0 + 0.5) if delta_y < 0.0 else (p1 < p0 - 0.5)
    return {
        "tested": True,
        "moved": moved,
        "path": sv_node["path"],
        "delta_y": delta_y,
        "pos_before": round(p0, 2),
        "pos_after": round(p1, 2),
        "max_scroll": round(max_scroll, 2),
    }


_STATEFUL_VISUAL_KINDS = set([
    "switch", "checkbox", "radio", "slider", "segmented_toggle",
    "dropdown", "accordion", "modal_trigger", "drawer_trigger",
    "menu_trigger", "modal_or_subpage_trigger", "tab", "sidebar_tab",
])


def _run_channel3_causal_probe(hl, node_meta, use_allowlist=True, in_scope_prefixes=None):
    """Edge-target coherent causal probe for every live Official-mutating control, plus G7 Esc & wheel checks."""
    causal_rel = (node_meta.get("files") or {}).get("controls_causal_json")
    controls = _load_json(os.path.join(_OREUI_REPO, causal_rel)) if causal_rel else []
    vp_px_w = float(node_meta["viewport"][0])
    vp_px_h = float(node_meta["viewport"][1])
    scale = float(hl.gui_scale)
    base_sid = node_meta.get("base_state_id") or node_meta["state_id"]

    tested = []
    dead_controls = []
    hit_misses = []
    skipped_controls = []
    skipped_by_reason = {}
    seen_targets = set()

    def _record_skip(reason, ctrl, bbox_px):
        skipped_by_reason[reason] = skipped_by_reason.get(reason, 0) + 1
        skipped_controls.append({
            "reason": reason,
            "kind": ctrl.get("kind") or "",
            "testid": ctrl.get("testid") or "",
            "text": ctrl.get("text") or "",
            "bbox_px": bbox_px,
        })

    needs_setup = True
    cb_log = []
    base_tree_index = None
    base_before = None

    for ctrl in controls:
        if not ctrl.get("probed") or not ctrl.get("dom_changed") or ctrl.get("disabled"):
            continue
        bbox = ctrl.get("bbox_px") or [0, 0, 0, 0]
        bx, by, bw, bh = float(bbox[0]), float(bbox[1]), float(bbox[2]), float(bbox[3])
        cx = bx + bw * 0.5
        cy = by + bh * 0.5
        if bw < 4.0 or bh < 4.0 or cx <= 2.0 or cy <= 2.0 or cx >= vp_px_w - 2.0 or cy >= vp_px_h - 2.0:
            continue
        # Deduplicate overlapping outer wrapper & inner button (e.g. own-profile + own-profile-main-action)
        coord_key = (int(round(cx / 6.0)), int(round(cy / 6.0)))
        if coord_key in seen_targets:
            continue
        seen_targets.add(coord_key)

        if needs_setup:
            cb_log = []
            _setup_checkpoint_a_state(hl, node_meta, callback_log=cb_log)
            base_tree = hl.dump_tree()
            base_tree_index = _index_tree_with_parents(base_tree)
            if base_before is None:
                base_before = _snapshot_causal_sig(hl, cb_log, 0, need_pixels=True, tree=base_tree)
            needs_setup = False

        kind = ctrl.get("kind") or ""
        bbox_r = [round(bx, 1), round(by, 1), round(bw, 1), round(bh, 1)]
        hit = _hit_interactive_at_phys(hl, cx, cy, tree_index=base_tree_index)
        if hit is None:
            if _find_disabled_control_in_bbox(hl, bx, by, bw, bh, tree_index=base_tree_index) is not None:
                _record_skip("disabled_in_bbox", ctrl, bbox_r)
                continue
            if use_allowlist and base_sid == "ew_resource_packs_tech_details":
                _record_skip("external_legacy_bridge", ctrl, bbox_r)
                continue
            if _is_static_focus_wrapper(ctrl, scale):
                _record_skip("static_focus_wrapper", ctrl, bbox_r)
                continue
            miss_entry = {
                "testid": ctrl.get("testid") or "",
                "text": ctrl.get("text") or "",
                "kind": kind,
                "bbox_px": bbox_r,
                "click_px": [round(cx, 1), round(cy, 1)],
                "mutated": False,
                "reason": "hit_miss",
            }
            tested.append(miss_entry)
            hit_misses.append(miss_entry)
            dead_controls.append(miss_entry)
            continue

        if hit.get("enabled") is False:
            _record_skip("disabled_hit", ctrl, bbox_r)
            continue
        # Clicking an already-selected sidebar tab/radio/tab is intentionally a silent no-op
        if _is_already_selected_sidebar_tab(
            hl, cx, cy, kind, ctrl.get("text") or "", hit=hit, tree_index=base_tree_index,
        ):
            _record_skip("already_selected", ctrl, bbox_r)
            continue

        hit_name = hit.get("name") or ""
        hit_path = hit.get("path") or ""
        is_slider = (
            kind == "slider"
            or hit.get("type") == "slider"
            or hit_name in ("ore_thumb_sensor", "ore_drag_sensor")
        )
        # When hitting the slider thumb directly (50%-default slider), click 25% along the track so it actually moves!
        click_x, click_y = cx, cy
        if hit.get("type") == "slider" or hit_name == "ore_thumb_sensor":
            click_x = bx + bw * 0.25

        hl.clear_sounds()
        before = base_before
        hl.click_phys(click_x, click_y, settle_frames=6)
        _park_mouse(hl)
        needs_setup = True
        snd_cnt = len(hl.sounds())
        # First inspect texts & callbacks; only rasterize pixels when visible text sig didn't already mutate.
        after = _snapshot_causal_sig(hl, cb_log, snd_cnt, need_pixels=False)
        vis_texts_changed = (after["texts_sig"] != before["texts_sig"])
        if not vis_texts_changed:
            frame = hl.session.render_rgba_fast(draw_placeholders=False, force_full=True)
            rgba = frame["rgba"]
            after["pix_hash"] = hash(rgba) if isinstance(rgba, (str, bytes)) else hash(bytes(rgba))

        cb_changed = (after["cb_count"] != before["cb_count"])
        b_cnt = before["mounted_counts"]
        a_cnt = after["mounted_counts"]
        py_added = set(t for t, c in a_cnt.items() if c > b_cnt.get(t, 0)) | (after["vis_texts"] - before["vis_texts"])
        py_removed = set(t for t, c in b_cnt.items() if c > a_cnt.get(t, 0)) | (before["vis_texts"] - after["vis_texts"])
        mounted_texts_changed = bool(py_added or py_removed)
        texts_changed = bool(vis_texts_changed or mounted_texts_changed)
        pix_changed = True if vis_texts_changed else (after["pix_hash"] != before["pix_hash"])

        off_route_before = ctrl.get("route_before") or ""
        off_route_after = ctrl.get("route_after") or ""
        off_route_changed = bool(
            ctrl.get("route_changed")
            or (off_route_after and off_route_before and off_route_after != off_route_before)
        )
        off_dom_delta = int(ctrl.get("dom_count_delta") or 0)
        off_new = set(
            _normalize_text_for_match(x)
            for x in (ctrl.get("new_texts") or [])
            if _normalize_text_for_match(x)
        )
        off_rem = set(
            _normalize_text_for_match(x)
            for x in (ctrl.get("removed_texts") or [])
            if _normalize_text_for_match(x)
        )
        text_overlap = bool((py_added & off_new) or (py_removed & off_rem))

        py_route_before = before.get("route") or ""
        py_route_after = after.get("route") or ""
        py_route_exact = bool(
            py_route_after
            and py_route_after != py_route_before
            and off_route_after
            and (py_route_after == off_route_after)
        )
        fail_reason = None
        if off_route_changed:
            if not (texts_changed or cb_changed or py_route_exact):
                fail_reason = "route_change_no_target_mutation"
            elif _is_in_scope_route(off_route_after, in_scope_prefixes) and (off_new or off_rem) and (not text_overlap):
                fail_reason = "route_target_text_mismatch"
        elif off_new or off_rem:
            is_single_locale_lang_radio = (
                use_allowlist
                and base_sid == "settings_main_language"
                and abs(off_dom_delta) <= 5
                and "cw_op_language_options" in hit_path
            )
            if is_single_locale_lang_radio:
                if not pix_changed:
                    fail_reason = "language_radio_no_visual_mutation"
            else:
                if not texts_changed:
                    fail_reason = "expected_modal_or_text_delta_missing"
                elif not text_overlap:
                    fail_reason = "text_delta_target_mismatch"
        elif (kind in _STATEFUL_VISUAL_KINDS) or is_slider or hit_name == "ore_input_sensor" or hit.get("type") == "edit_box":
            if not (pix_changed or texts_changed):
                fail_reason = "sound_only_no_visual_mutation" if snd_cnt > 0 else "no_visual_mutation"
        elif abs(off_dom_delta) > 3:
            if not (pix_changed or texts_changed or cb_changed):
                fail_reason = "sound_only_no_dom_mutation" if snd_cnt > 0 else "no_dom_mutation"
        else:
            if not (pix_changed or texts_changed or cb_changed or snd_cnt > 0):
                fail_reason = "no_mutation"

        mutated = (fail_reason is None)
        entry = {
            "testid": ctrl.get("testid") or "",
            "text": ctrl.get("text") or "",
            "kind": kind,
            "bbox_px": bbox_r,
            "click_px": [round(click_x, 1), round(click_y, 1)],
            "mutated": mutated,
            "texts_changed": texts_changed,
            "pix_changed": pix_changed,
            "cb_changed": cb_changed,
            "sounds": snd_cnt,
        }
        if fail_reason is not None:
            entry["reason"] = fail_reason
            entry["route_before"] = off_route_before
            entry["route_after"] = off_route_after
            entry["off_dom_delta"] = off_dom_delta
            entry["off_new_texts"] = (ctrl.get("new_texts") or [])[:6]
            entry["off_rem_texts"] = (ctrl.get("removed_texts") or [])[:6]
            entry["py_added_texts"] = sorted(list(py_added))[:6]
            entry["py_removed_texts"] = sorted(list(py_removed))[:6]
        tested.append(entry)
        if not mutated:
            dead_controls.append(entry)

    esc_res = _probe_esc_dismissal(hl, node_meta)
    wheel_res = _probe_pc_wheel_scrollability(hl, node_meta)
    esc_ok = (esc_res is None or bool(esc_res.get("dismissed")))
    wheel_ok = (wheel_res is None or bool(wheel_res.get("moved")))
    if not esc_ok:
        dead_controls.append({
            "testid": "esc_dismiss", "text": "ESC", "kind": "keyboard",
            "mutated": False, "reason": "esc_no_visual_dismissal", "esc": esc_res,
        })
    if not wheel_ok:
        dead_controls.append({
            "testid": "wheel_scroll", "text": "WHEEL", "kind": "scroll",
            "mutated": False, "reason": "wheel_no_scroll", "wheel": wheel_res,
        })

    return {
        "passed": (len(dead_controls) == 0),
        "probed_count": len(tested),
        "dead_count": len(dead_controls),
        "hit_miss_count": len(hit_misses),
        "skipped_count": len(skipped_controls),
        "skipped_by_reason": skipped_by_reason,
        "hit_misses": hit_misses,
        "dead_controls": dead_controls,
        "esc_dismiss": esc_res,
        "wheel_scroll": wheel_res,
    }


# ---------------------------------------------------------------------------
# Channel 3B: Full Checkpoint A Animation & Zero-Relayout Direct Native Audit
# ---------------------------------------------------------------------------

def _run_channel3_animation_audit():
    """Audit all Checkpoint A animations for mid-frame motion, overshoot, zero-relayout & <16ms/frame."""
    results = []
    with OreUiHeadlessSession(
        res={"phys_width": 1260, "phys_height": 720, "gui_scale": 2.0},
        animations_enabled=True,
        oracle_bg=False,
    ) as hl:
        import pyreact.layout as layout_mod
        from oreui.components.inputs import OreTextField
        from oreui.templates.settings_screen import SettingsTemplate
        from oreui.templates.worlds_edit import EditWorldTemplate

        layout_calls = [0]
        orig_layout_tree = layout_mod.layout_tree

        def _counting_layout_tree(*args, **kwargs):
            layout_calls[0] += 1
            return orig_layout_tree(*args, **kwargs)

        layout_mod.layout_tree = _counting_layout_tree
        try:
            # 1. OreSwitch 250ms zero-relayout
            _mount_fresh_screen(hl, SettingsTemplate(initialCategory="accessibility", inGame=False))
            # Warm render cache so dirty-rect rasterizer is active
            hl.session.render_rgba_fast(draw_placeholders=False)
            sw_btns = _find_visible_buttons(
                hl,
                lambda n: _node_rect_logical(n)[0] >= 400.0
                and 26.0 <= _node_rect_logical(n)[2] <= 34.0
                and 14.0 <= _node_rect_logical(n)[3] <= 18.0,
            )
            sw_btns.sort(key=lambda n: _node_rect_logical(n)[1])
            assert sw_btns, "No OreSwitch found on settings_acc"
            sx, sy = hl.node_center_phys(sw_btns[0])
            hl.clear_sounds()
            hl.click_phys(sx, sy, settle_frames=1)
            hl.session.render_rgba_fast(draw_placeholders=False)
            layout_calls[0] = 0
            frames_hashes = []
            render_total_s = 0.0
            for _ in range(10):
                rt0 = hl._real_time()
                hl.step_frames(1)
                f = hl.session.render_rgba_fast(draw_placeholders=False)
                render_total_s += (hl._real_time() - rt0)
                frames_hashes.append((f.get("dirty"), hash(f["rgba"][::128])))
            ms_per_frame = render_total_s * 1000.0 / 10.0
            sw_layouts = layout_calls[0]
            hl.step_frames(12)
            snds = hl.sounds()
            ok_sw = (len(set(frames_hashes)) >= 3 and sw_layouts == 0 and ms_per_frame < 16.0 and len(snds) == 1)
            results.append({
                "name": "OreSwitch_250ms",
                "passed": ok_sw,
                "distinct_mid_frames": len(set(frames_hashes)),
                "layout_tree_calls": sw_layouts,
                "avg_ms_per_frame": round(ms_per_frame, 2),
                "sounds": len(snds),
            })

            # 2. Continuous OreSlider mouse track-click 300ms spring (with overshoot!)
            sliders = hl.find_nodes(lambda n: n.get("type") == "slider" and _is_effectively_visible(n))
            assert sliders, "No continuous slider found on settings_acc"
            sl = sliders[0]
            gx, gy, gw, gh = _node_rect_logical(sl)
            tx, ty = hl.logical_to_phys(gx + gw * 0.25, gy + gh * 0.5)
            hl.click_phys(tx, ty, settle_frames=1)
            layout_calls[0] = 0
            rt0 = hl._real_time()
            vals = []
            for _ in range(18):
                hl.step_frames(1)
                ctrl = hl.session.context.get_top_screen().GetBaseUIControl(sl["path"]).asSlider()
                vals.append(round(float(ctrl.GetSliderValue()), 4))
            ms_sl = (hl._real_time() - rt0) * 1000.0 / 18.0
            sl_layouts = layout_calls[0]
            overshoot = min(vals) < vals[-1] - 0.005 if vals else False
            results.append({
                "name": "OreSlider_continuous_300ms_spring",
                "passed": (len(set(vals)) >= 5 and overshoot and sl_layouts == 0 and ms_sl < 16.0),
                "min_val": min(vals) if vals else None,
                "end_val": vals[-1] if vals else None,
                "overshoot": overshoot,
                "layout_tree_calls": sl_layouts,
                "avg_ms_per_frame": round(ms_sl, 2),
            })

            # 3. Stepped OreSlider (`按钮大小` on Touch tab) mouse track-click 300ms spring!
            _mount_fresh_screen(hl, SettingsTemplate(initialCategory="touch", inGame=False))
            t_sliders = hl.find_nodes(lambda n: n.get("type") == "slider" and _is_effectively_visible(n))
            t_sliders.sort(key=lambda n: _node_rect_logical(n)[1])
            assert len(t_sliders) >= 2, "Expected >=2 sliders on Touch tab"
            step_sl = t_sliders[1]
            sgx, sgy, sgw, sgh = _node_rect_logical(step_sl)
            stx, sty = hl.logical_to_phys(sgx + sgw * 0.80, sgy + sgh * 0.5)
            hl.click_phys(stx, sty, settle_frames=1)
            layout_calls[0] = 0
            box_path = step_sl["path"] + "/slider_box"
            xs = []
            for _ in range(20):
                hl.step_frames(1)
                n = hl.node_by_path(box_path)
                if n is not None:
                    xs.append(round(float((n.get("pos") or [0.0, 0.0])[0]), 2))
            step_layouts = layout_calls[0]
            step_overshoot = (max(xs) > xs[-1] + 0.5) if len(xs) >= 3 else False
            results.append({
                "name": "OreStepSlider_300ms_spring",
                "passed": (len(set(xs)) >= 5 and step_overshoot and step_layouts == 0),
                "distinct_x": len(set(xs)),
                "max_x": max(xs) if xs else None,
                "end_x": xs[-1] if xs else None,
                "overshoot": step_overshoot,
                "layout_tree_calls": step_layouts,
            })

            # 4. OreDrawer 275ms open & close zero-relayout + sounds
            _mount_fresh_screen(hl, EditWorldTemplate(worldId="world-2", initialTab="general"))
            hl.clear_sounds()
            _click_header_social_button(hl)
            # Re-open from closed state to sample mid-frames immediately after click
            _mount_fresh_screen(hl, EditWorldTemplate(worldId="world-2", initialTab="general"))
            hl.clear_sounds()
            sbtns = _find_visible_buttons(
                hl,
                lambda n: _node_rect_logical(n)[1] <= 10.0 and _node_rect_logical(n)[0] >= 400.0 and _node_rect_logical(n)[2] >= 35.0,
            )
            sx, sy = hl.node_center_phys(sbtns[0])
            hl.click_phys(sx, sy, settle_frames=1)
            layout_calls[0] = 0
            dr_xs = []
            for _ in range(16):
                hl.step_frames(1)
                dboxes = hl.find_nodes(lambda n: "drawer_box_anim__" in (n.get("path") or ""))
                if dboxes:
                    dr_xs.append(round(_node_rect_logical(dboxes[0])[0], 2))
            dr_layouts = layout_calls[0]
            open_snds = [str(s.get("sound_name") or "") for s in hl.sounds(clear=True)]
            has_drawer_snd = any("drawer_open" in sn for sn in open_snds)
            results.append({
                "name": "OreDrawer_275ms_open",
                "passed": (len(set(dr_xs)) >= 5 and dr_layouts == 0 and has_drawer_snd),
                "distinct_x": len(set(dr_xs)),
                "start_x": dr_xs[0] if dr_xs else None,
                "end_x": dr_xs[-1] if dr_xs else None,
                "layout_tree_calls": dr_layouts,
                "sounds": open_snds,
            })

            # 5. _ExpandablePackRow 225ms expand + 100ms collapse
            _mount_fresh_screen(hl, EditWorldTemplate(worldId="world-2", initialTab="resource_packs"))
            _click_pack_tab(hl, 0)
            hdrs = _find_visible_buttons(hl, lambda n: "pack_header__" in (n.get("path") or ""))
            assert hdrs, "No pack_header found"
            hx, hy = hl.node_center_phys(hdrs[0])
            hl.click_phys(hx, hy, settle_frames=1)
            exp_hashes = []
            for _ in range(14):
                hl.step_frames(1)
                f = hl.session.render_rgba_fast(draw_placeholders=False)
                exp_hashes.append(hash(f["rgba"][::32]))
            results.append({
                "name": "ResourcePackRow_225ms_expand",
                "passed": (len(set(exp_hashes)) >= 4),
                "distinct_mid_frames": len(set(exp_hashes)),
            })

            # 6. OreSnackbar 250ms bottom-center slide-in + auto-dismiss (0 layout_tree mid-anim!)
            _mount_fresh_screen(hl, EditWorldTemplate(worldId="world-2", initialTab="general"))
            _scroll_right_pane(hl, 100.0)
            _click_text(hl, "复制世界", exact=True, min_x_logical=200.0, settle_frames=1)
            layout_calls[0] = 0
            sb_ys = []
            for _ in range(10):
                hl.step_frames(1)
                sbs = hl.find_nodes(lambda n: "snackbar_anim_wrap__" in (n.get("path") or ""))
                if sbs:
                    sb_ys.append(round(_node_rect_logical(sbs[0])[1], 2))
            sb_layouts = layout_calls[0]
            # Settle enter end and record final resting bottom Y, then advance past 2800ms hold + 250ms exit
            hl.step_frames(8)
            sbs_end = hl.find_nodes(lambda n: "snackbar_anim_wrap__" in (n.get("path") or ""))
            if sbs_end:
                sb_ys.append(round(_node_rect_logical(sbs_end[0])[1], 2))
            hl.step_frames(210)
            sb_remaining = hl.find_nodes(lambda n: "snackbar_anim_wrap__" in (n.get("path") or "") and _is_effectively_visible(n))
            results.append({
                "name": "OreSnackbar_250ms_bottom_autodismiss",
                "passed": (len(set(sb_ys)) >= 5 and sb_layouts == 0 and (sb_ys[-1] > 260.0 if sb_ys else False) and len(sb_remaining) == 0),
                "distinct_y": len(set(sb_ys)),
                "end_y": sb_ys[-1] if sb_ys else None,
                "auto_dismissed": len(sb_remaining) == 0,
                "layout_tree_calls": sb_layouts,
            })

            # 6b. OreSubpageSlideOverlay 400ms slide (Settings -> Gamma) + zero-relayout
            _mount_fresh_screen(hl, SettingsTemplate(initialCategory="video", inGame=False))
            _click_text(hl, "校准", exact=True, min_x_logical=400.0, settle_frames=1)
            layout_calls[0] = 0
            gm_xs = []
            for _ in range(20):
                hl.step_frames(1)
                gms = hl.find_nodes(lambda n: "gamma_slide_wrap__" in (n.get("path") or ""))
                if gms:
                    gm_xs.append(round(_node_rect_logical(gms[0])[0], 1))
            gm_layouts = layout_calls[0]
            hl.step_frames(15)
            results.append({
                "name": "OreSubpageSlide_400ms_Gamma",
                "passed": (len(set(gm_xs)) >= 6 and gm_layouts == 0),
                "distinct_x": len(set(gm_xs)),
                "start_x": gm_xs[0] if gm_xs else None,
                "end_x": gm_xs[-1] if gm_xs else None,
                "layout_tree_calls": gm_layouts,
            })

            # 6c. Settings -> Accessibility -> "启用界面动画" toggle linkage
            from oreui.core.metrics import are_animations_enabled, set_animations_enabled
            _mount_fresh_screen(hl, SettingsTemplate(initialCategory="accessibility", inGame=False))
            _scroll_right_pane(hl, pos_logical=200.0)
            _click_text(hl, "启用界面动画", exact=True, min_x_logical=200.0, settle_frames=4)
            toggled_off = (are_animations_enabled() is False)
            set_animations_enabled(True)
            results.append({
                "name": "Settings_ScreenAnimToggle_Linkage",
                "passed": toggled_off,
                "disabled_via_ui": toggled_off,
            })

            # 7. OreHighlightIcon 500ms steps(8) zero-relayout UV step
            _mount_fresh_screen(hl, SettingsTemplate(initialCategory="accessibility", inGame=False))
            vid_t = [t for t in _collect_ore_text_nodes(hl) if t["text"] == "视频" and t["x"] < 200.0]
            assert vid_t, "Could not find 视频 sidebar tab"
            vx, vy = hl.logical_to_phys(vid_t[0]["x"] + vid_t[0]["w"] * 0.5, vid_t[0]["y"] + vid_t[0]["h"] * 0.5)
            hl.click_phys(vx, vy, settle_frames=1)
            layout_calls[0] = 0
            glint_hashes = []
            for _ in range(28):
                hl.step_frames(1)
                glints = hl.find_nodes(lambda n: "icon-highlight-spritesheet" in str(n.get("texture") or ""))
                if glints:
                    f = hl.session.render_rgba_fast(draw_placeholders=False, force_full=True)
                    gx0, gy0, gw0, gh0 = _node_rect_logical(glints[0])
                    px0, py0 = int(gx0 * 2), int(gy0 * 2)
                    px1, py1 = int((gx0 + gw0) * 2), int((gy0 + gh0) * 2)
                    rgba = f["rgba"]
                    stride = int(f["width"]) * 4
                    crop = b"".join(rgba[r * stride + px0 * 4:r * stride + px1 * 4] for r in range(max(0, py0), min(int(f["height"]), py1)))
                    glint_hashes.append(hash(crop))
            glint_layouts = layout_calls[0]
            results.append({
                "name": "OreHighlightIcon_500ms_steps8",
                "passed": (len(set(glint_hashes)) >= 4 and glint_layouts == 0),
                "distinct_glint_frames": len(set(glint_hashes)),
                "layout_tree_calls": glint_layouts,
            })

            # 8. OreTextField 200ms horizontal shake zero-relayout
            pr = hl.pyreact

            @pr.Component
            def _ShakeDemo():
                trig, set_trig = pr.use_state(0)
                return pr.Panel(
                    style=pr.Style(width="100%", height="100%", padding=20.0),
                    children=[
                        OreTextField(label="测试输入", value="abc", shakeTrigger=trig),
                        pr.Panel(style=pr.Style(height=10.0)),
                        hl.oreui.components.OreButton(label="触发抖动", onClick=lambda: set_trig(trig + 1)),
                    ],
                )

            _mount_fresh_screen(hl, _ShakeDemo())
            _click_text(hl, "触发抖动", exact=True, settle_frames=1)
            layout_calls[0] = 0
            sh_xs = []
            for _ in range(12):
                hl.step_frames(1)
                ebs = hl.find_nodes(lambda n: n.get("type") == "edit_box" and _is_effectively_visible(n))
                if ebs:
                    sh_xs.append(round(_node_rect_logical(ebs[0])[0], 2))
            sh_layouts = layout_calls[0]
            results.append({
                "name": "OreTextField_200ms_shake",
                "passed": (len(set(sh_xs)) >= 3 and sh_layouts == 0),
                "distinct_x": len(set(sh_xs)),
                "xs": sh_xs[:8],
                "layout_tree_calls": sh_layouts,
            })
        finally:
            layout_mod.layout_tree = orig_layout_tree

    all_pass = all(r["passed"] for r in results)
    return {"passed": all_pass, "checks": results}


# ---------------------------------------------------------------------------
# Channel 2B (Algorithm A4): Multi-Viewport Pure-Layout Geometric Conflict Detector
# ---------------------------------------------------------------------------

_CH2B_VIEWPORTS = (
    (320, 240, 2.0),
    (442, 267, 2.0),
    (480, 270, 4.0),
    (640, 360, 2.0),
    (427, 240, 3.0),
    (960, 540, 2.0),
)

_CH2B_SETTINGS_MAIN_TABS = (
    "accessibility", "keyboard-and-mouse", "controller", "touch", "party",
    "general", "video", "audio", "global_resources", "language",
    "storage", "account", "view_subscriptions", "creator", "preview",
)

_CH2B_SETTINGS_INGAME_TABS = (
    "game", "multiplayer", "level_texture_pack", "addon",
) + _CH2B_SETTINGS_MAIN_TABS

_CH2B_EDIT_WORLD_TABS = (
    "general", "advanced", "multiplayer", "cheats",
    "resource_packs", "behavior_packs", "experimental",
)

_CH2B_OVERLAY_PAGES = (
    "ew_delete_modal",
    "ew_social_drawer",
    "ew_simdist_dropdown",
    "settings_reset_modal",
)

_CH2B_PLAY_PAGES = (
    "worlds_grid",
    "worlds_list",
    "realms",
    "servers",
    "servers_add",
)

_CH2B_CNW_PAGES = (
    "general", "advanced", "multiplayer", "cheats",
    "resource_packs", "behavior_packs", "experimental",
    "seed_templates",
)

_CH2B_BATCH2_PAGES = (
    ("/main-menu", "main_menu"),
    ("/pre-start/accessibility-settings", "pre_start_accessibility"),
    ("/pre-start/screen-size", "pre_start_screen_size"),
    ("/pre-start/first-time-sign-in", "pre_start_first_time_sign_in"),
    ("/new-player-path/mode", "npp_mode"),
    ("/new-player-path/survival/difficulty", "npp_survival_difficulty"),
    ("/new-player-path/summary/0/2", "npp_summary_survival"),
    ("/sign-in-achievements", "sign_in_achievements"),
    ("/player-banned-modal", "player_banned_modal"),
    ("/player-report?gamertag=AlexCrafter&isFriend=true&xuid=2535498765432100", "player_report"),
    ("/disconnected", "disconnected"),
    ("/disconnected/details", "disconnected_details"),
    ("/storage/list/worlds", "storage_list_worlds"),
    ("/storage/manage/world/world-2", "storage_manage_world"),
)


def _geom_layer_band(layer):
    lv = int(layer)
    if lv < 35:
        return "flow"
    if lv < 200:
        return "chrome"
    if lv < 500:
        return "sticky"
    if lv < 800:
        return "dropdown"
    if lv < 1000:
        return "drawer"
    return "modal_%d" % (lv // 200)


def _find_scroll_owner(path, by_path, parent_of):
    cur = parent_of.get(path)
    while cur:
        node = by_path.get(cur)
        if node is not None and node.get("type") == "scroll_view":
            return cur
        cur = parent_of.get(cur)
    return None


def _collect_all_layout_text_nodes(hl, tree, by_path, parent_of, clip_rect_of, eff_layer_of, vp_w, vp_h, scrim_layer, styles):
    """Extract ALL mounted effectively-visible OreText nodes (including scrolled-below-fold rows inside ScrollViews)."""
    from oreui.tokens.typography import layout_text

    host = hl.pyreact.host._ACTIVE_HOST[0]
    if host is None and hl.pyreact.navigator.top is not None:
        host = hl.pyreact.navigator.top._host
    if host is None or host._root_fiber is None:
        return []

    out = []

    def _walk_fiber(fiber):
        if fiber is None or not getattr(fiber, "_mounted", False):
            return
        pstate = getattr(fiber, "primitive_state", None) or {}
        sig = pstate.get("ore_text_paint")
        npath = getattr(fiber, "native_path", None)
        if npath and fiber.style is not None:
            styles[npath] = fiber.style
        if sig is not None and npath and npath in by_path:
            node = by_path[npath]
            if _is_effectively_visible(node):
                (
                    tval, family, bold, spacing, line_h, font_sz,
                    box_w, box_h, rgb, alpha, align, shadow,
                    single_line, ellipsis, gscale,
                ) = sig[:15]
                text_str = tval.strip()
                if text_str and alpha > 0.01:
                    gx, gy, gw, gh = _node_rect_logical(node)
                    eff_max_w = (gw if ellipsis else None) if single_line else gw
                    _pieces, widths = layout_text(
                        tval, font_sz, width=eff_max_w, spacing=spacing,
                        font_family=family, bold=bold, gui_scale=gscale,
                        single_line=single_line, ellipsis=ellipsis,
                    )
                    ink_w = max(widths) if widths else 0.0
                    line_count = max(1, len(widths))
                    ink_h = line_count * float(line_h)
                    draw_x = gx
                    if align == hl.pyreact.TextAlignment.center:
                        draw_x = gx + (gw - ink_w) * 0.5
                    elif align == hl.pyreact.TextAlignment.right:
                        draw_x = gx + (gw - ink_w)
                    layer = eff_layer_of.get(npath, 0)
                    occluded = (scrim_layer is not None and layer < scrim_layer)
                    ppath = parent_of.get(npath)
                    pnode = by_path.get(ppath) if ppath else None
                    p_rect = _node_rect_logical(pnode) if pnode else (0.0, 0.0, vp_w, vp_h)
                    out.append({
                        "text": text_str,
                        "x": round(draw_x, 3),
                        "y": round(gy, 3),
                        "w": round(ink_w, 3),
                        "h": round(ink_h, 3),
                        "box_rect": [round(gx, 3), round(gy, 3), round(gw, 3), round(gh, 3)],
                        "parent_path": ppath,
                        "parent_rect": [round(v, 3) for v in p_rect],
                        "clip_rect": clip_rect_of.get(npath),
                        "line_count": int(line_count),
                        "single_line": bool(single_line),
                        "ellipsis": bool(ellipsis),
                        "layer": int(layer),
                        "occluded": bool(occluded),
                        "native_path": npath,
                        "scroll_owner": _find_scroll_owner(npath, by_path, parent_of),
                        "is_field_text": ("OreFieldTextPrimitive" in type(fiber.comp_type).__name__),
                    })
        for ch in getattr(fiber, "child_fibers", None) or ():
            _walk_fiber(ch)

    _walk_fiber(host._root_fiber)
    return out


def _is_transparent_backdrop_button(node, by_path):
    path = node.get("path") or ""
    if "shield_shard_" in path or "ore_drag_sensor" in path or "dd_scrim" in path:
        return True
    if "/bar_and_track/" in path or "/scroll_box/" in path:
        return True
    def_child = by_path.get(path + "/default")
    if def_child is not None:
        tex = str(def_child.get("texture") or "")
        if tex == "transparent" or tex.endswith("/transparent"):
            return True
    return False


def _flow_overflow(path, rect, styles, by_path, parent_of):
    """Only compare normal-flow children to their immediate layout container."""
    style = styles.get(path)
    parent = parent_of.get(path)
    if not style or parent not in styles or by_path[parent].get("type") != "panel":
        return None
    if style.get("position") == "absolute" or any(style.get(k) for k in ("left", "right", "top", "bottom")):
        return None
    for name in ("margin", "marginLeft", "marginRight", "marginHorizontal", "marginTop", "marginBottom", "marginVertical"):
        if str(style.get(name) or "").startswith("-"):
            return None
    x, y, w, h = rect
    px, py, pw, ph = _node_rect_logical(by_path[parent])
    if pw <= 0 or ph <= 0:
        return None
    return max(px - x, py - y, x + w - px - pw, y + h - py - ph)


def _covered_button_skins(rendered, vp_w, vp_h):
    """Use actual draw order, clips and texture alpha. A label can survive a hidden skin."""
    from _png_util import decode_png_rgba
    covers = []
    opaque = {}
    for draw in reversed(rendered):
        path = draw.get("path") or ""
        if draw.get("kind") != "sprite" or not path:
            continue
        x, y, w, h = draw["rect"]
        if path.endswith(("/default", "/hover", "/pressed")):
            button = path.rsplit("/", 1)[0]
            for cover in covers:
                if cover["path"].startswith(button + "/"):
                    continue
                boxes = [cover["rect"], cover.get("clip")]
                if not all(not box or (box[0] <= x and box[1] <= y and box[0] + box[2] >= x + w
                                       and box[1] + box[3] >= y + h) for box in boxes):
                    continue
                texture = cover["texture"]
                if texture not in opaque:
                    filename = os.path.join(_OREUI_REPO, "resource_pack", texture + ".png")
                    opaque[texture] = False
                    if os.path.isfile(filename):
                        _, _, rgba = decode_png_rgba(filename)
                        opaque[texture] = rgba[3::4].count(b"\xff") == len(rgba) // 4
                if opaque[texture]:
                    yield button, cover["path"]
                    break
        elif w >= vp_w * 0.8 and h >= vp_h * 0.8 and draw.get("alpha") == 1.0:
            texture = draw.get("texture") or ""
            if texture.startswith("textures/pyreact_ore/"):
                covers.append(draw)


def _audit_page_geometry(hl, page_id, vp_label, tol=1.5):
    """Audit layout and actual drawing order on the currently mounted page."""
    tree = hl.dump_tree()
    by_path, parent_of, clip_rect_of, eff_layer_of = _index_tree_with_parents(tree)
    vp_w = float(hl.res["phys_width"]) / float(hl.gui_scale)
    vp_h = float(hl.res["phys_height"]) / float(hl.gui_scale)
    scrim_layer = _detect_overlay_scrim_layer(by_path, eff_layer_of, vp_w, vp_h)
    rendered = hl.session.get_rendered_rects() or []
    styles = {}
    all_texts = _collect_all_layout_text_nodes(
        hl, tree, by_path, parent_of, clip_rect_of, eff_layer_of, vp_w, vp_h, scrim_layer, styles,
    )
    vis_texts = [t for t in all_texts if not t["occluded"]]
    violations = []

    # --- Invariant 1: Text Containment (不出框) ---
    for t in vis_texts:
        if t["is_field_text"]:
            continue
        tx, ty, tw, th = t["x"], t["y"], t["w"], t["h"]
        npath = t["native_path"]
        # Walk up to find constraining container(s): button, non-scroll clips_children panel, or immediate parent
        containers = []
        cur = parent_of.get(npath)
        found_button = False
        found_clip = False
        depth = 0
        while cur and depth < 12:
            cnode = by_path.get(cur)
            if cnode is None:
                break
            ctype = cnode.get("type") or ""
            cname = cnode.get("name") or ""
            if ctype == "scroll_view" or cname in ("scrolling_view_port", "scrolling_content", "background_and_viewport"):
                break
            cx, cy, cw, ch = _node_rect_logical(cnode)
            if depth == 0 and cw > 0.5 and ch > 0.5:
                containers.append(("parent", cur, (cx, cy, cw, ch), False))
            if (not found_clip) and bool(cnode.get("clips_children", False)) and cname != "clipper_panel" and cw > 0.5 and ch > 0.5:
                containers.append(("clipped_container", cur, (cx, cy, cw, ch), True))
                found_clip = True
            if (not found_button) and ctype == "button" and cw > 0.5 and ch > 0.5:
                containers.append(("button", cur, (cx, cy, cw, ch), True))
                found_button = True
                break
            cur = parent_of.get(cur)
            depth += 1

        worst_ov = None
        for ckind, cpath, (bx, by, bw, bh), check_y in containers:
            ov_l = bx - tx
            ov_r = (tx + tw) - (bx + bw)
            ov_t = (by - ty) if check_y else 0.0
            ov_b = ((ty + th) - (by + bh)) if check_y else 0.0
            max_ov = max(ov_l, ov_r, ov_t, ov_b)
            if max_ov > tol:
                if worst_ov is None or max_ov > worst_ov[0]:
                    worst_ov = (max_ov, ckind, cpath, [round(bx, 2), round(by, 2), round(bw, 2), round(bh, 2)])
        # Also ensure text stays horizontally within viewport [0, vp_w]
        vp_ov = max(-tx, (tx + tw) - vp_w)
        if vp_ov > tol and (worst_ov is None or vp_ov > worst_ov[0]):
            worst_ov = (vp_ov, "viewport", "/", [0.0, 0.0, round(vp_w, 2), round(vp_h, 2)])

        if worst_ov is not None:
            violations.append({
                "page": page_id,
                "viewport": vp_label,
                "rule": "text_containment",
                "container_kind": worst_ov[1],
                "container_path": worst_ov[2],
                "node_path": npath,
                "rect": [round(tx, 2), round(ty, 2), round(tw, 2), round(th, 2)],
                "parent_rect": worst_ov[3],
                "overflow_px": round(worst_ov[0], 2),
                "text": t["text"],
            })

    # --- Invariant 2a: Sibling Text Non-Overlap (不重叠) ---
    def _effective_text_box(t):
        x0, y0, x1, y1 = t["x"], t["y"], t["x"] + t["w"], t["y"] + t["h"]
        # Clip horizontally to any non-scroll clipping ancestor (e.g. NativeOreClipPanel)
        # so physically clipped text is reported under text_containment without false sibling overlap.
        cur = parent_of.get(t["native_path"])
        depth = 0
        while cur and depth < 12:
            cnode = by_path.get(cur)
            if cnode is None:
                break
            ctype = cnode.get("type") or ""
            cname = cnode.get("name") or ""
            if ctype == "scroll_view" or cname in ("scrolling_view_port", "scrolling_content", "background_and_viewport"):
                break
            if bool(cnode.get("clips_children", False)):
                cx, cy, cw, ch = _node_rect_logical(cnode)
                x0 = max(x0, cx)
                x1 = min(x1, cx + cw)
                y0 = max(y0, cy)
                y1 = min(y1, cy + ch)
            cur = parent_of.get(cur)
            depth += 1
        return (x0, y0, x1, y1)

    def _cum_draw_layer(npath):
        total = 0
        cur = npath
        while cur:
            cnode = by_path.get(cur)
            if cnode is not None:
                total += int(cnode.get("layer") or 0)
            cur = parent_of.get(cur)
        return total

    def _is_ftue_coachmark(npath):
        return ("friends_ftue_coachmark__" in npath) or ("party_ftue_coachmark__" in npath)

    text_boxes = [_effective_text_box(t) for t in vis_texts]
    text_draw_layers = [_cum_draw_layer(t["native_path"]) for t in vis_texts]
    text_is_ftue = [_is_ftue_coachmark(t["native_path"]) for t in vis_texts]
    for i in range(len(vis_texts)):
        a = vis_texts[i]
        ax0, ay0, ax1, ay1 = text_boxes[i]
        if ax1 <= ax0 or ay1 <= ay0:
            continue
        band_a = _geom_layer_band(a["layer"])
        for j in range(i + 1, len(vis_texts)):
            b = vis_texts[j]
            if a["scroll_owner"] != b["scroll_owner"]:
                continue
            if band_a != _geom_layer_band(b["layer"]):
                continue
            if text_is_ftue[i] != text_is_ftue[j]:
                ftue_dl = text_draw_layers[i] if text_is_ftue[i] else text_draw_layers[j]
                row_dl = text_draw_layers[j] if text_is_ftue[i] else text_draw_layers[i]
                if ftue_dl > row_dl:
                    continue
            bx0, by0, bx1, by1 = text_boxes[j]
            if bx1 <= bx0 or by1 <= by0:
                continue
            ov_w = min(ax1, bx1) - max(ax0, bx0)
            ov_h = min(ay1, by1) - max(ay0, by0)
            if ov_w > tol and ov_h > tol:
                violations.append({
                    "page": page_id,
                    "viewport": vp_label,
                    "rule": "sibling_text_overlap",
                    "node_path": a["native_path"],
                    "other_path": b["native_path"],
                    "rect": [round(a["x"], 2), round(a["y"], 2), round(a["w"], 2), round(a["h"], 2)],
                    "parent_rect": [round(b["x"], 2), round(b["y"], 2), round(b["w"], 2), round(b["h"], 2)],
                    "overlap": [round(ov_w, 2), round(ov_h, 2)],
                    "text": "%s <-> %s" % (a["text"], b["text"]),
                })

    # --- Invariant 2b: Sibling Interactive Control Non-Overlap & Invariant 4: Non-Degeneracy ---
    inter_nodes = []
    covered = dict(_covered_button_skins(rendered, vp_w, vp_h))
    for path, node in by_path.items():
        ntype = node.get("type") or ""
        if ntype not in ("button", "slider", "edit_box"):
            continue
        if not _is_effectively_visible(node):
            continue
        layer = eff_layer_of.get(path, 0)
        if scrim_layer is not None and layer < scrim_layer:
            continue
        if _is_transparent_backdrop_button(node, by_path):
            continue
        gx, gy, gw, gh = _node_rect_logical(node)
        enabled = (node.get("enabled", True) is not False)
        rect = [gx, gy, gw, gh]
        overflow = _flow_overflow(path, rect, styles, by_path, parent_of)
        if overflow is not None and overflow > tol:
            parent = parent_of[path]
            violations.append({
                "page": page_id, "viewport": vp_label, "rule": "control_containment",
                "node_path": path, "container_path": parent, "rect": rect,
                "parent_rect": list(_node_rect_logical(by_path[parent])),
                "overflow_px": round(overflow, 2), "text": "",
            })
        if path in covered:
            violations.append({
                "page": page_id, "viewport": vp_label, "rule": "button_skin_occluded",
                "node_path": path, "other_path": covered[path], "rect": rect,
                "parent_rect": list(_node_rect_logical(by_path[covered[path]])), "text": "",
            })
        # Invariant 4: Interactive Non-Degeneracy (w >= 8.0 and h >= 8.0)
        if enabled and (gw < 8.0 or gh < 8.0):
            pp = parent_of.get(path)
            pr_rect = [round(v, 2) for v in _node_rect_logical(by_path[pp])] if (pp and pp in by_path) else [0.0, 0.0, round(vp_w, 2), round(vp_h, 2)]
            violations.append({
                "page": page_id,
                "viewport": vp_label,
                "rule": "interactive_non_degeneracy",
                "node_path": path,
                "kind": ntype,
                "rect": [round(gx, 2), round(gy, 2), round(gw, 2), round(gh, 2)],
                "parent_rect": pr_rect,
                "text": "",
            })
        if gw > 0.5 and gh > 0.5:
            inter_nodes.append({
                "path": path,
                "type": ntype,
                "rect": (gx, gy, gw, gh),
                "band": _geom_layer_band(layer),
                "scroll_owner": _find_scroll_owner(path, by_path, parent_of),
            })

    for i in range(len(inter_nodes)):
        a = inter_nodes[i]
        ap = a["path"]
        ax, ay, aw, ah = a["rect"]
        for j in range(i + 1, len(inter_nodes)):
            b = inter_nodes[j]
            if a["scroll_owner"] != b["scroll_owner"] or a["band"] != b["band"]:
                continue
            bp = b["path"]
            if ap.startswith(bp + "/") or bp.startswith(ap + "/"):
                continue
            bx, by, bw, bh = b["rect"]
            ov_w = min(ax + aw, bx + bw) - max(ax, bx)
            ov_h = min(ay + ah, by + bh) - max(ay, by)
            if ov_w > tol and ov_h > tol:
                violations.append({
                    "page": page_id,
                    "viewport": vp_label,
                    "rule": "sibling_control_overlap",
                    "node_path": ap,
                    "other_path": bp,
                    "rect": [round(ax, 2), round(ay, 2), round(aw, 2), round(ah, 2)],
                    "parent_rect": [round(bx, 2), round(by, 2), round(bw, 2), round(bh, 2)],
                    "overlap": [round(ov_w, 2), round(ov_h, 2)],
                    "text": "",
                })

    # --- Invariant 3: Overlay Screen Containment (不出屏) ---
    overlay_boxes = []
    seen_ov = set()
    for path, node in by_path.items():
        if not _is_effectively_visible(node):
            continue
        base_name = path.rsplit("/", 1)[-1]
        is_named_ov = (
            base_name.startswith("drawer_box_anim__")
            or base_name.startswith("dd_box__")
            or base_name.startswith("snackbar_anim_wrap__")
            or base_name.startswith("toast_anim_wrap__")
        )
        if is_named_ov and path not in seen_ov:
            gx, gy, gw, gh = _node_rect_logical(node)
            if gw > 1.0 and gh > 1.0:
                seen_ov.add(path)
                overlay_boxes.append((path, (gx, gy, gw, gh)))
        # Detect OreModal dialog boxes (non-fullscreen panel sitting on layer >= 1000 inside modal overlay)
        elif eff_layer_of.get(path, 0) >= 1000 and node.get("type") == "panel":
            pp = parent_of.get(path)
            pnode = by_path.get(pp) if pp else None
            if pnode is not None and eff_layer_of.get(pp, 0) >= 1000:
                pgx, pgy, pgw, pgh = _node_rect_logical(pnode)
                gx, gy, gw, gh = _node_rect_logical(node)
                if pgw >= vp_w * 0.95 and pgh >= vp_h * 0.95 and gw > 20.0 and gh > 20.0 and (gw < vp_w * 0.95 or gh < vp_h * 0.95):
                    if "shield_shard_" not in path and path not in seen_ov:
                        seen_ov.add(path)
                        overlay_boxes.append((path, (gx, gy, gw, gh)))

    for ov_path, (ox, oy, ow, oh) in overlay_boxes:
        if ox < -tol or oy < -tol or (ox + ow) > (vp_w + tol) or (oy + oh) > (vp_h + tol):
            violations.append({
                "page": page_id,
                "viewport": vp_label,
                "rule": "overlay_containment",
                "node_path": ov_path,
                "rect": [round(ox, 2), round(oy, 2), round(ow, 2), round(oh, 2)],
                "parent_rect": [0.0, 0.0, round(vp_w, 2), round(vp_h, 2)],
                "text": "",
            })

    return {
        "passed": len(violations) == 0,
        "text_count": len(vis_texts),
        "interactive_count": len(inter_nodes),
        "rendered_rect_count": len(rendered),
        "overlay_count": len(overlay_boxes),
        "violation_count": len(violations),
        "violations": violations,
    }


def _mount_ch2b_page(hl, page_kind, page_arg):
    from oreui.templates.settings_screen import SettingsTemplate
    from oreui.templates.worlds_edit import EditWorldTemplate

    vp_w = float(hl.res["phys_width"]) / float(hl.gui_scale)
    if page_kind == "settings_main":
        _mount_fresh_screen(hl, SettingsTemplate(initialCategory=page_arg, inGame=False), settle_frames=4)
        return
    if page_kind == "settings_ingame":
        _mount_fresh_screen(hl, SettingsTemplate(initialCategory=page_arg, inGame=True), settle_frames=4)
        return
    if page_kind == "edit_world":
        _mount_fresh_screen(hl, EditWorldTemplate(worldId="world-2", initialTab=page_arg), settle_frames=4)
        if page_arg in ("resource_packs", "behavior_packs"):
            tabs = _find_visible_buttons(
                hl,
                lambda n: ("/tab_0__" in (n.get("path") or "") or "/tab_1__" in (n.get("path") or ""))
                and _node_rect_logical(n)[0] >= vp_w * 0.25,
            )
            tabs.sort(key=lambda n: _node_rect_logical(n)[0])
            if tabs:
                _click_node(hl, tabs[0], settle_frames=4)
        return
    if page_kind == "overlay":
        min_sv_w = max(80.0, vp_w * 0.40)
        min_x_right = vp_w * 0.25
        if page_arg == "ew_delete_modal":
            _mount_fresh_screen(hl, EditWorldTemplate(worldId="world-2", initialTab="general"), settle_frames=4)
            _scroll_right_pane(hl, 100.0, min_width=min_sv_w)
            _click_text(hl, "删除世界", exact=True, min_x_logical=min_x_right, settle_frames=4)
        elif page_arg == "ew_social_drawer":
            _mount_fresh_screen(hl, EditWorldTemplate(worldId="world-2", initialTab="general"), settle_frames=4)
            btns = _find_visible_buttons(
                hl,
                lambda n: _node_rect_logical(n)[1] <= 12.0
                and _node_rect_logical(n)[0] >= vp_w * 0.45
                and _node_rect_logical(n)[2] >= 20.0,
            )
            btns.sort(key=lambda n: -_node_rect_logical(n)[0])
            assert btns, "Could not find header Social button at vp_w=%.1f" % vp_w
            _click_node(hl, btns[0], settle_frames=6)
        elif page_arg == "ew_simdist_dropdown":
            _mount_fresh_screen(hl, EditWorldTemplate(worldId="world-2", initialTab="advanced"), settle_frames=4)
            _scroll_right_pane(hl, 100.0, min_width=min_sv_w)
            _click_text(hl, "8 个区块", exact=True, min_x_logical=min_x_right, settle_frames=4)
        elif page_arg == "settings_reset_modal":
            _mount_fresh_screen(hl, SettingsTemplate(initialCategory="accessibility", inGame=False), settle_frames=4)
            _scroll_right_pane(hl, 100.0, min_width=min_sv_w)
            _click_text(hl, "重置为默认", exact=True, min_x_logical=min_x_right, settle_frames=4)
        return
    if page_kind == "play":
        from oreui.screens.play import PlayScreen
        from oreui.templates._play_servers import AddServerFormTemplate
        if page_arg == "servers_add":
            _mount_fresh_screen(hl, AddServerFormTemplate(), settle_frames=4)
        elif page_arg == "worlds_list":
            _mount_fresh_screen(hl, PlayScreen(initialTab="all", initialViewMode="list"), settle_frames=4)
        elif page_arg == "realms":
            _mount_fresh_screen(hl, PlayScreen(initialTab="realms"), settle_frames=4)
        elif page_arg == "servers":
            _mount_fresh_screen(hl, PlayScreen(initialTab="servers"), settle_frames=4)
        else:
            _mount_fresh_screen(hl, PlayScreen(initialTab="all", initialViewMode="grid"), settle_frames=4)
        return
    if page_kind == "cnw":
        from oreui.screens.create_new_world import CreateNewWorldScreen
        from oreui.templates.create_new_world import SeedTemplatesTemplate
        if page_arg == "seed_templates":
            _mount_fresh_screen(hl, SeedTemplatesTemplate(), settle_frames=4)
        else:
            _mount_fresh_screen(hl, CreateNewWorldScreen(initialTab=page_arg), settle_frames=4)
        return
    if page_kind == "batch2":
        from oreui.core._route import reset_route_tracker
        from oreui.screens.router import OreRouterShell
        reset_route_tracker(page_arg)
        _mount_fresh_screen(hl, OreRouterShell(initialRoute=page_arg, inGame=False), settle_frames=4)
        return


def run_channel2b_geom_gate(viewports=_CH2B_VIEWPORTS, envs=("pc", "touch")):
    """Run Algorithm A4 across all 45 reachable pages x 6 viewports x envs (PC + Touch) in pure layout mode."""
    pages = []
    for tab in _CH2B_SETTINGS_MAIN_TABS:
        pages.append(("settings_main", tab, "settings_main__%s" % tab))
    for tab in _CH2B_SETTINGS_INGAME_TABS:
        pages.append(("settings_ingame", tab, "settings_ingame__%s" % tab))
    for tab in _CH2B_EDIT_WORLD_TABS:
        pages.append(("edit_world", tab, "edit_world__%s" % tab))
    for ov in _CH2B_OVERLAY_PAGES:
        pages.append(("overlay", ov, "overlay__%s" % ov))
    for pp in _CH2B_PLAY_PAGES:
        pages.append(("play", pp, "play__%s" % pp))
    for cp in _CH2B_CNW_PAGES:
        pages.append(("cnw", cp, "cnw__%s" % cp))
    for b2_route, b2_slug in _CH2B_BATCH2_PAGES:
        pages.append(("batch2", b2_route, "batch2__%s" % b2_slug))

    t0 = time.time()
    all_violations = []
    by_rule = {}
    errors = []
    checks_total = 0
    checks_passed = 0
    per_viewport = {}
    per_env = {}

    for env_name in envs:
        is_touch = (str(env_name).lower() == "touch")
        env_pass = 0
        env_fail = 0
        env_err = 0
        env_viols = 0
        for (lw, lh, scale) in viewports:
            phys_w = int(round(float(lw) * float(scale)))
            phys_h = int(round(float(lh) * float(scale)))
            vp_label = "%dx%d@%.0fx" % (lw, lh, scale)
            env_vp_label = "%s[%s]" % (vp_label, env_name)
            env_vp_key = "%s:%s" % (env_name, vp_label)
            vp_pass = 0
            vp_fail = 0
            vp_err = 0
            with OreUiHeadlessSession(
                res={"phys_width": phys_w, "phys_height": phys_h, "gui_scale": float(scale)},
                touch_mode=is_touch,
                animations_enabled=False,
                oracle_bg=False,
            ) as hl:
                for (pkind, parg, pid) in pages:
                    checks_total += 1
                    try:
                        _mount_ch2b_page(hl, pkind, parg)
                        res = _audit_page_geometry(hl, pid, env_vp_label)
                        if res["passed"]:
                            checks_passed += 1
                            vp_pass += 1
                            env_pass += 1
                        else:
                            vp_fail += 1
                            env_fail += 1
                            for v in res["violations"]:
                                v["env"] = env_name
                                all_violations.append(v)
                                env_viols += 1
                                rname = v["rule"]
                                by_rule[rname] = by_rule.get(rname, 0) + 1
                    except Exception:
                        import traceback
                        vp_err += 1
                        env_err += 1
                        errors.append({
                            "env": env_name,
                            "page": pid,
                            "viewport": vp_label,
                            "error": traceback.format_exc(),
                        })
            per_viewport[env_vp_key] = {
                "env": env_name,
                "viewport": vp_label,
                "passed": vp_pass,
                "failed": vp_fail,
                "errors": vp_err,
                "total": len(pages),
            }
            _safe_print("  [Ch2B] %-5s %-14s | %d / %d PASS (fail=%d, err=%d)" % (
                env_name, vp_label, vp_pass, len(pages), vp_fail, vp_err,
            ))
        per_env[env_name] = {
            "passed": env_pass,
            "failed": env_fail,
            "errors": env_err,
            "violation_count": env_viols,
            "total": len(pages) * len(viewports),
        }

    if all_violations:
        _safe_print("  [Ch2B] Violations by rule: %s (total=%d)" % (
            json.dumps(by_rule, ensure_ascii=True), len(all_violations),
        ))
        for v in all_violations[:20]:
            _safe_print("    - [%s] %s @ %s | %s | rect=%s parent=%s text=%r" % (
                v["rule"], v["page"], v["viewport"], v["node_path"],
                v["rect"], v["parent_rect"], v.get("text", ""),
            ))

    return {
        "passed": (len(all_violations) == 0 and len(errors) == 0),
        "elapsed_seconds": round(time.time() - t0, 2),
        "envs": list(envs),
        "page_count": len(pages),
        "viewport_count": len(viewports),
        "checks_passed": checks_passed,
        "checks_total": checks_total,
        "violation_count": len(all_violations),
        "error_count": len(errors),
        "by_rule": by_rule,
        "per_env": per_env,
        "per_viewport": per_viewport,
        "violations": all_violations,
        "errors": errors,
    }


# ---------------------------------------------------------------------------
# Main Orchestrator
# ---------------------------------------------------------------------------

def _interaction_mode(mode, screens, directory, pattern, oracle_dir=None):
    """Run the Python 3 oracle outside the active PyreactMC process."""
    output = os.path.join(directory, mode)
    report_path = os.path.join(output, "report.json")
    cmd = [
        _PYTHON3, "-B", "-X", "utf8",
        os.path.join(_OREUI_REPO, "tools", "interaction_audit.py"), "verify",
        "--mode", mode, "--out", output, "--py27", _to_unicode_path(sys.executable),
        "--oracle-dir", _to_unicode_path(oracle_dir or _ORACLE_DIR),
        "--screen", "^(?:%s)$" % "|".join(re.escape(s) for s in screens),
    ]
    if pattern:
        cmd.extend(["--match", _to_unicode_path(pattern)])
    enc = sys.getfilesystemencoding() or "mbcs"
    code = subprocess.call([arg.encode(enc) for arg in cmd])
    if not os.path.isfile(report_path):
        return {"passed": False, "exit_code": code, "error": "No interaction report", "output": output}
    audit = _load_json(report_path)
    totals = audit["summary"]
    return {
        "passed": code == 0 and audit["passed"] and totals["expected_states"] > 0,
        "exit_code": code, "report": report_path, "summary": totals,
        "discovery": audit["discovery"], "errors": audit["errors"],
    }


def _run_interactions(args, nodes, pc_nodes):
    # Each invocation owns its output. A failed child cannot reuse an earlier pass.
    directory = tempfile.mkdtemp(prefix="interactions_", dir=os.path.abspath(_to_unicode_path(args.out_dir)))
    runs = {}
    for mode, method in (("pc", 2), ("touch", 1)):
        if args.env not in ("all", mode):
            continue
        screens = [n["base_state_id"] for n in nodes if n.get("input_method", 2) == method]
        if mode == "touch" and args.states:
            # Explicit touch probes can open a route outside the smaller touch
            # graph. The browser still discovers and captures it in touch mode.
            pats = [s.strip() for s in args.states.split(",") if s.strip()]
            for node in pc_nodes:
                sid = node["state_id"]
                if args.group and args.group != node["group"]:
                    continue
                if sid not in screens and any(p in "touch__" + sid for p in pats):
                    screens.append(sid)
        if not screens:
            if args.env == mode or not (args.group or args.states):
                runs[mode] = {"passed": False, "error": "No matching graph states"}
            continue
        try:
            runs[mode] = _interaction_mode(mode, screens, directory, args.interaction_match, oracle_dir=args.oracle_dir)
        except (OSError, ValueError, KeyError, TypeError) as exc:
            runs[mode] = {"passed": False, "error": repr(exc)}
    return {
        "passed": bool(runs) and all(r["passed"] for r in runs.values()),
        "modes": runs, "states": args.states, "group": args.group,
        "match": _to_unicode_path(args.interaction_match),
        "error": None if runs else "No matching graph states",
    }


def main():
    parser = argparse.ArgumentParser(description="Closed-Loop Checkpoint A Verifier (PC + Touch)")
    parser.add_argument("--channels", default="all", help="Comma-separated: pixel,text,geom,causal,closure,anim,fsm,interactions,viewer or all")
    parser.add_argument("--interaction-match", default="", help="Restrict interactions to matching Web control attributes (regex)")
    parser.add_argument("--env", default="all", choices=["all", "pc", "touch"], help="Environment matrix: all (PC+Touch), pc, or touch")
    parser.add_argument("--states", default="", help="Optional comma-separated state_id substrings to run")
    parser.add_argument("--group", default="", help="Optional group filter (edit_world, social_drawer, settings_main, settings_ingame, edit_world_responsive)")
    parser.add_argument("--oracle-dir", default=_ORACLE_DIR, help="Oracle manifest directory (default: .runtime/closed_loop_oracle)")
    parser.add_argument("--out-dir", default=_DEFAULT_OUT_DIR)
    parser.add_argument("--pixel-threshold", type=int, default=10)
    parser.add_argument(
        "--min-area",
        type=int,
        default=None,
        help="Min 8-connected component area in physical px (default: scale-adaptive int(round(scale*scale)) = 1x1 logical px)",
    )
    parser.add_argument("--no-allowlist", action="store_true")
    parser.add_argument("--causal-states", default="", help="Optional comma-separated subset for causal probe (default: all selected states)")
    args = parser.parse_args()

    defaults = {"pixel", "text", "geom", "causal", "closure", "anim", "fsm", "interactions"}
    ch_set = defaults if args.channels == "all" else {c.strip() for c in args.channels.split(",") if c.strip()}
    if not ch_set or ch_set.difference(defaults, {"viewer"}):
        parser.error("Empty or unknown channel selection: %s" % args.channels)
    use_allowlist = not args.no_allowlist
    _ensure_dirs(args.out_dir)

    oracle_dir = _to_unicode_path(args.oracle_dir)
    nodes = []
    pc_files_by_id = {}
    pc_manifest = _load_json(os.path.join(oracle_dir, "graph_manifest.json"))
    in_scope_route_prefixes = _build_in_scope_route_prefixes(pc_manifest)
    for n in (pc_manifest.get("nodes") or []):
        pc_files_by_id[n["state_id"]] = dict(n.get("files") or {})
        if args.env in ("all", "pc"):
            nc = dict(n)
            nc.setdefault("base_state_id", nc["state_id"])
            nc.setdefault("env", "PC")
            nodes.append(nc)
    if args.env in ("all", "touch"):
        touch_manifest_path = os.path.join(oracle_dir, "touch", "manifest.json")
        if os.path.isfile(_to_unicode_path(touch_manifest_path)):
            tmanifest = _load_json(touch_manifest_path)
            for n in (tmanifest.get("nodes") or []):
                nc = dict(n)
                base_id = nc["state_id"]
                nc["base_state_id"] = base_id
                nc["state_id"] = "touch__" + base_id
                nc["env"] = "Touch"
                # Inherit PC causal control targets so Touch states ALSO run Ch3A dead-control probing (Blind Spot 4).
                files_d = dict(nc.get("files") or {})
                if not files_d.get("controls_causal_json") and base_id in pc_files_by_id:
                    if pc_files_by_id[base_id].get("controls_causal_json"):
                        files_d["controls_causal_json"] = pc_files_by_id[base_id]["controls_causal_json"]
                nc["files"] = files_d
                nodes.append(nc)

    if args.group:
        nodes = [n for n in nodes if n.get("group") == args.group]
    if args.states:
        pats = [p.strip() for p in args.states.split(",") if p.strip()]
        nodes = [n for n in nodes if any(p in n["state_id"] for p in pats)]

    state_channels = ch_set.intersection({"pixel", "text", "causal"})
    causal_filter = set(p.strip() for p in args.causal_states.split(",") if p.strip()) if args.causal_states else None

    t_start = time.time()
    report = {
        "channels": sorted(list(ch_set)),
        "env": args.env,
        "pixel_threshold": args.pixel_threshold,
        "min_component_area": args.min_area if args.min_area is not None else "adaptive(scale*scale)",
        "use_allowlist": use_allowlist,
        "states": {},
        "geom_audit": None,
        "closure_audit": None,
        "animation_audit": None,
        "fsm_audit": None,
        "interaction_audit": None,
        "viewer_stress": None,
        "summary": {},
    }

    # Group states by (w, h, scale, touch) to reuse Rust DLL sessions
    buckets = {}
    bucket_order = []
    for n in nodes:
        key = (int(n["viewport"][0]), int(n["viewport"][1]), float(n["gui_scale"]), int(n.get("input_method", 2)) == 1)
        if key not in buckets:
            buckets[key] = []
            bucket_order.append(key)
        buckets[key].append(n)

    if state_channels:
        for bkey in bucket_order:
            w, h, scale, is_touch = bkey
            _safe_print("=== Session %dx%d@%.0fx (touch=%s, states=%d, min_area=%dpx) ===" % (
                w, h, scale, is_touch, len(buckets[bkey]),
                args.min_area if args.min_area is not None else int(round(scale * scale)),
            ))
            eff_min_area = args.min_area if args.min_area is not None else int(round(scale * scale))
            with OreUiHeadlessSession(
                res={"phys_width": w, "phys_height": h, "gui_scale": scale},
                touch_mode=is_touch,
                animations_enabled=False,
                oracle_bg=False,
            ) as hl:
                for n in buckets[bkey]:
                    sid = n["state_id"]
                    st_res = {"group": n["group"], "route": n.get("route_actual"), "min_area": eff_min_area}
                    try:
                        _setup_checkpoint_a_state(hl, n)
                        if "pixel" in ch_set:
                            st_res["channel1_pixel"] = _run_channel1_pixel_gate(
                                hl, n, args.out_dir, args.pixel_threshold, eff_min_area, use_allowlist,
                            )
                        if "text" in ch_set:
                            st_res["channel2_text"] = _run_channel2_text_gate(hl, n, use_allowlist)
                        if "causal" in ch_set and (causal_filter is None or any(p in sid for p in causal_filter)):
                            base_sid_c = n.get("base_state_id") or sid
                            has_causal_work = (
                                bool((n.get("files") or {}).get("controls_causal_json"))
                                or _is_esc_dismissible_state(base_sid_c)
                                or (int(n.get("input_method", 2)) != 1)
                            )
                            if has_causal_work:
                                st_res["channel3_causal"] = _run_channel3_causal_probe(
                                    hl, n, use_allowlist=use_allowlist,
                                    in_scope_prefixes=in_scope_route_prefixes,
                                )
                    except Exception as exc:
                        import traceback
                        st_res["error"] = traceback.format_exc()

                    c1 = st_res.get("channel1_pixel")
                    c2 = st_res.get("channel2_text")
                    c3 = st_res.get("channel3_causal")
                    p1 = ("PASS" if c1["passed"] else "FAIL(n=%d,max=%dpx)" % (c1["component_count"], c1["largest_area"])) if c1 else "-"
                    p2 = ("PASS" if c2["passed"] else "FAIL(miss=%d,ext=%d,ov=%d,clip=%d,geo=%d,prop=%d)" % (
                        len(c2["violations"]["missing_texts"]),
                        len(c2["violations"]["extra_texts"]),
                        len(c2["violations"]["text_overlaps"]),
                        len(c2["violations"]["container_overflows"]),
                        len(c2["violations"]["geometry_mismatches"]),
                        len(c2["violations"]["property_mismatches"]),
                    )) if c2 else "-"
                    if c3:
                        extras = []
                        if c3.get("hit_miss_count"):
                            extras.append("miss=%d" % c3["hit_miss_count"])
                        if c3.get("skipped_count"):
                            extras.append("skip=%d" % c3["skipped_count"])
                        if c3.get("esc_dismiss") is not None:
                            extras.append("esc=%s" % ("OK" if c3["esc_dismiss"]["dismissed"] else "FAIL"))
                        if c3.get("wheel_scroll") is not None:
                            extras.append("whl=%s" % ("OK" if c3["wheel_scroll"]["moved"] else "FAIL"))
                        ext_s = ("," + ",".join(extras)) if extras else ""
                        p3 = ("PASS(%d%s)" % (c3["probed_count"], ext_s)) if c3["passed"] else ("FAIL(dead=%d/%d%s)" % (c3["dead_count"], c3["probed_count"], ext_s))
                    else:
                        p3 = "-"
                    if "error" in st_res:
                        _safe_print("  [ERR ] %-42s | %s" % (sid, st_res["error"].splitlines()[-1]))
                    else:
                        ok_all = all(x["passed"] for x in (c1, c2, c3) if x is not None)
                        _safe_print("  [%s] %-42s | Ch1=%-22s | Ch2=%-36s | Ch3=%s" % (
                            "PASS" if ok_all else "FAIL", sid, p1, p2, p3,
                        ))
                        if c3 and not c3["passed"]:
                            for dc in (c3.get("dead_controls") or [])[:6]:
                                _safe_print("      [Ch3A-FAIL] reason=%s kind=%s tid=%r text=%r bbox=%s" % (
                                    dc.get("reason", "unknown"), dc.get("kind", ""),
                                    dc.get("testid", ""), (dc.get("text") or "")[:40], dc.get("bbox_px"),
                                ))
                    report["states"][sid] = st_res

    if "geom" in ch_set:
        geom_envs = ("pc",) if args.env == "pc" else (("touch",) if args.env == "touch" else ("pc", "touch"))
        _safe_print("=== Channel 2B (A4): Multi-Viewport Pure-Layout Geometric Conflict Gate (envs=%s) ===" % ",".join(geom_envs))
        geom_res = run_channel2b_geom_gate(envs=geom_envs)
        report["geom_audit"] = geom_res

    if "closure" in ch_set:
        _safe_print("=== Graph Closure Audit: Host Overlay-Edge Closure & Live 2-Hop Discovery ===")
        from verify_graph_closure import run_graph_closure_audit
        closure_envs = ("pc",) if args.env == "pc" else (("touch",) if args.env == "touch" else ("pc", "touch"))
        report["closure_audit"] = run_graph_closure_audit(
            oracle_dir=oracle_dir, envs=closure_envs, group_filter=args.group or None,
        )

    if "anim" in ch_set:
        _safe_print("=== Channel 3B v2: Full-Trajectory 60Hz Equivalence Gate + Mojang Toast Oracle ===")
        from verify_trajectory_v2 import run_channel3b_trajectory_v2
        anim_res = run_channel3b_trajectory_v2()
        report["animation_audit"] = anim_res

    if "fsm" in ch_set:
        _safe_print("=== Channel 4: Multi-Env (PC + Touch + Compact 4x) Atomic Control Full-FSM Gate ===")
        from verify_control_fsm import run_channel4_fsm_suite
        fsm_modes = ("pc",) if args.env == "pc" else (("touch",) if args.env == "touch" else ("pc", "touch", "compact_4x"))
        fsm_res = run_channel4_fsm_suite(modes=fsm_modes)
        report["fsm_audit"] = fsm_res

    if "interactions" in ch_set:
        _safe_print("=== Interactions: official controls, Pyreact ownership and state coverage ===")
        report["interaction_audit"] = _run_interactions(args, nodes, pc_manifest["nodes"])

    if "viewer" in ch_set:
        _safe_print("=== Channel 5: Live Viewer Concurrency & Anti-Deadlock Stress Gate ===")
        stress_script = os.path.join(_OREUI_REPO, "tools", "verify_viewer_stress.py")
        stress_out = os.path.join(_OREUI_REPO, ".runtime", "closed_loop_report", "channel5_viewer_stress.json")
        fs_enc = sys.getfilesystemencoding() or "mbcs"
        rc = subprocess.call([
            _PYTHON3.encode(fs_enc),
            stress_script.encode(fs_enc),
            b"--out",
            stress_out.encode(fs_enc),
        ])
        v_res = _load_json(stress_out) if os.path.isfile(stress_out) else {"passed": rc == 0}
        report["viewer_stress"] = v_res

    # Compute summary
    st_vals = report["states"].values()
    c1_list = [s["channel1_pixel"] for s in st_vals if "channel1_pixel" in s]
    c2_list = [s["channel2_text"] for s in st_vals if "channel2_text" in s]
    c3_list = [s["channel3_causal"] for s in st_vals if "channel3_causal" in s]
    err_count = sum(1 for s in st_vals if "error" in s)
    ch3_probed_total = sum(int(x.get("probed_count", 0)) for x in c3_list)
    ch3_dead_total = sum(int(x.get("dead_count", 0)) for x in c3_list)
    ch3_hit_miss_total = sum(int(x.get("hit_miss_count", 0)) for x in c3_list)
    ch3_skipped_total = sum(int(x.get("skipped_count", 0)) for x in c3_list)
    ch3_skipped_by_reason = {}
    for x in c3_list:
        for rk, rv in (x.get("skipped_by_reason") or {}).items():
            ch3_skipped_by_reason[rk] = ch3_skipped_by_reason.get(rk, 0) + int(rv)
    report["summary"] = {
        "elapsed_seconds": round(time.time() - t_start, 2),
        "states_run": len(st_vals),
        "state_errors": err_count,
        "ch1_pass": sum(1 for x in c1_list if x["passed"]),
        "ch1_total": len(c1_list),
        "ch2_pass": sum(1 for x in c2_list if x["passed"]),
        "ch2_total": len(c2_list),
        "ch2b_geom_pass": bool(report["geom_audit"]["passed"]) if report["geom_audit"] else None,
        "closure_pass": bool(report["closure_audit"]["passed"]) if report["closure_audit"] else None,
        "ch3_causal_pass": sum(1 for x in c3_list if x["passed"]),
        "ch3_causal_total": len(c3_list),
        "ch3_causal_probed_total": ch3_probed_total,
        "ch3_causal_dead_total": ch3_dead_total,
        "ch3_causal_hit_miss_total": ch3_hit_miss_total,
        "ch3_causal_skipped_total": ch3_skipped_total,
        "ch3_causal_skipped_by_reason": ch3_skipped_by_reason,
        "ch3_anim_pass": bool(report["animation_audit"]["passed"]) if report["animation_audit"] else None,
        "ch4_fsm_pass": bool(report["fsm_audit"]["passed"]) if report["fsm_audit"] else None,
        "interactions_pass": report["interaction_audit"]["passed"] if report["interaction_audit"] else None,
        "ch5_viewer_pass": bool(report["viewer_stress"]["passed"]) if report["viewer_stress"] else None,
    }
    summary = report["summary"]
    if state_channels and not nodes:
        summary["scope_error"] = "No matching graph states for %s" % ", ".join(sorted(state_channels))
    summary["passed"] = (
        err_count == 0
        and "scope_error" not in summary
        and summary["ch1_pass"] == summary["ch1_total"]
        and summary["ch2_pass"] == summary["ch2_total"]
        and summary["ch3_causal_pass"] == summary["ch3_causal_total"]
        and all(report[key]["passed"] for key in (
            "geom_audit", "closure_audit", "animation_audit", "fsm_audit", "interaction_audit", "viewer_stress",
        ) if report[key] is not None)
    )
    report_path = os.path.join(_to_unicode_path(args.out_dir), "report.json")
    _write_json(report_path, report)
    _safe_print("\n=== SUMMARY (%.1fs) ===" % report["summary"]["elapsed_seconds"])
    if "scope_error" in summary:
        _safe_print("  FAIL: %s" % summary["scope_error"])
    min_area_desc = str(args.min_area) if args.min_area is not None else "scale*scale"
    if c1_list:
        _safe_print("  Ch1 Pixel (area>=%s, thr=%d): %d / %d PASS" % (
            min_area_desc, args.pixel_threshold, report["summary"]["ch1_pass"], report["summary"]["ch1_total"],
        ))
    if c2_list:
        _safe_print("  Ch2 Text (5 assertions):      %d / %d PASS" % (
            report["summary"]["ch2_pass"], report["summary"]["ch2_total"],
        ))
    if report["geom_audit"] is not None:
        ga = report["geom_audit"]
        env_desc = "+".join(ga.get("envs") or ["pc"])
        _safe_print("  Ch2B Geom (%dp x %dvp x %s, A4): %d / %d PASS (violations=%d, errors=%d)" % (
            ga["page_count"],
            ga["viewport_count"],
            env_desc,
            ga["checks_passed"],
            ga["checks_total"],
            ga["violation_count"],
            ga["error_count"],
        ))
    if c3_list:
        _safe_print("  Ch3A Causal Edge-Coherence:   %d / %d PASS (probed=%d, fail=%d, hit_miss=%d, skipped=%d %s)" % (
            report["summary"]["ch3_causal_pass"],
            report["summary"]["ch3_causal_total"],
            ch3_probed_total,
            ch3_dead_total,
            ch3_hit_miss_total,
            ch3_skipped_total,
            json.dumps(ch3_skipped_by_reason, ensure_ascii=True),
        ))
    if report["closure_audit"] is not None:
        ca = report["closure_audit"]
        _safe_print("  Graph Closure Audit:          %s (unclosed_edges=%d, live_dead=%d, live_probed=%d)" % (
            "PASS" if ca["passed"] else "FAIL",
            len(ca.get("unclosed_edges") or ()),
            int(ca.get("live_dead_total", 0)),
            int(ca.get("live_probed_total", 0)),
        ))
    if report["animation_audit"] is not None:
        _safe_print("  Ch3B %s: %d / %d trajectories (ToastOracle=%s, Manifest=%s, Complement=%s)" % (
            "PASS" if summary["ch3_anim_pass"] else "FAIL",
            report["animation_audit"]["trajectory_pass_count"],
            report["animation_audit"]["trajectory_total_count"],
            "PASS" if report["animation_audit"]["native_toast_oracle"]["passed"] else "FAIL",
            "PASS" if report["animation_audit"]["manifest"]["passed"] else "FAIL",
            "PASS" if report["animation_audit"]["complement_anti_side_effect"]["passed"] else "FAIL",
        ))
    if report["fsm_audit"] is not None:
        _safe_print("  Ch4 Atomic Control FSM:       %d / %d PASS" % (
            report["fsm_audit"]["pass_count"], report["fsm_audit"]["total_count"],
        ))
    if report["interaction_audit"] is not None:
        if report["interaction_audit"]["error"]:
            _safe_print("  Interactions FAIL: %s" % report["interaction_audit"]["error"])
        for mode, run in sorted(report["interaction_audit"]["modes"].items()):
            if "error" in run:
                _safe_print("  Interactions %s FAIL: %s" % (mode, run["error"]))
                continue
            totals = run["summary"]
            if not totals["expected_states"] and run["errors"]:
                _safe_print("  Interactions %s FAIL: %s | %s" % (
                    mode, run["errors"][0].get("error", "No interaction states"), run["report"],
                ))
                continue
            _safe_print("  Interactions %s %s: %d / %d passed, %d compared, %d untraced | %s" % (
                mode, "PASS" if run["passed"] else "FAIL", totals["passed_states"], totals["expected_states"],
                totals["compared"], totals["untraced"], run["report"],
            ))
    if report["viewer_stress"] is not None:
        _safe_print("  Ch5 Live Viewer Stress:       %s" % ("PASS" if report["viewer_stress"]["passed"] else "FAIL"))
    _safe_print("  Overall %s | State Errors: %d | Report: %s" % (
        "PASS" if summary["passed"] else "FAIL", err_count, report_path,
    ))
    return 0 if summary["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
