# -*- coding: utf-8 -*-
"""Channel 4 — Complete Dual-Env (PC + Touch) Atomic Control FSM Verification Gate (Python 2.7 + Rust Headless).

Implements §7.4 + §8.4 of `docs/STEP7_HEADLESS_EXECUTION_PLAN.md`:
Verifies every Checkpoint A control family across BOTH PC (`touch_mode=False`) and Touch
(`touch_mode=True`) environments:
  1. All 12 Button Roles (hover-in/out symmetry on PC, pressed 2px sink, drag-out cancel,
     drag-out re-arm, disabled lock, strict single-sound invariant).
  2. Switches & HardcoreSwitch (thumb click, full-row click, disabled lock, 800ms pulse + sound).
  3. Zero-Rewind Sliders (PC track click 0ms & 150ms hold zero teleport/rewind, PC 0ms drag &
     zero post-release bounce, Touch 300ms spring drag, mid-anim interruption redirect, stepped
     slider, clamp, programmatic reset, `anim=False` snap, disabled lock, 0 layout_tree).
  4. Selection & Dropdown (Checkbox, Radio, SegmentedControl repeat-silent, Dropdown pick & Esc).
  5. TextField & SearchBar (type, readOnly lock, SearchBar clear).
  6. Containers, Overlay Shields & PC/Touch Scrollbar (Accordion mid-reverse, Modal/Drawer
     hover+click shields, PC permanent 3D scrollbar vs Touch 0s-show/2s-fade scrollbar).
  7. Snackbar (`toast_screen.json` 12px geometry, `[A, B, A]` FIFO, direct-hit click pass-through,
     cross-screen Settings->Video->Gamma persistence, `acc-notif-duration` 3s/10s/30s linkage),
     System OreToast (`random.toast` + auto-dismiss), ScreenTransition 400ms zero-relayout,
     and `acc-screen-anim=False` 0ms snap.
  8. Checkpoint A Official Micro-Animations (First-visit `ScrollView` 500ms ease-out fade-in that
     NEVER replays on 2nd visit, Keybind Capture `Xme` dual-chevron horizontal motion, Social
     Drawer `invite-item` `aa5514` 2s-delayed 2100ms vertical bounce — all 0 layout_tree!).

Usage (64-bit Python 2.7):
  D:\\Program\\Python27\\python.exe tools\\verify_control_fsm.py
"""

from __future__ import unicode_literals

import argparse
import io
import json
import os
import sys
import time

_THIS_DIR = os.path.dirname(os.path.abspath(__file__))
_OREUI_REPO_RAW = os.path.dirname(_THIS_DIR)
if _THIS_DIR not in sys.path:
    sys.path.insert(0, _THIS_DIR)

from _png_util import compare_rgba_stats, crop_rgba, decode_png_rgba, find_complement_clusters
from interaction_trace import expected_states
from verify_headless_oreui import (
    OreUiHeadlessSession,
    _ensure_dirs,
    _is_effectively_visible,
    _node_rect_logical,
    _to_unicode_path,
)

_OREUI_REPO = _to_unicode_path(_OREUI_REPO_RAW)
_HOVER_ORACLE_MANIFEST = os.path.join(_OREUI_REPO, ".runtime", "closed_loop_oracle", "hover_pressed", "manifest.json")
_HOVER_ORACLE_4X_MANIFEST = os.path.join(_OREUI_REPO, ".runtime", "closed_loop_oracle", "hover_pressed_4x", "manifest.json")
_HOVER_ORACLE_TOUCH_MANIFEST = os.path.join(_OREUI_REPO, ".runtime", "closed_loop_oracle", "hover_pressed_touch", "manifest.json")
_HOVER_FIELD_MANIFEST = os.path.join(_OREUI_REPO, ".runtime", "closed_loop_oracle", "hover_field", "manifest.json")
_AUDIO_MANIFEST_PATH = os.path.join(_OREUI_REPO, "docs", "audio_manifest.json")
_NOTIFICATION_MANIFEST_PATH = os.path.join(_OREUI_REPO, "docs", "notification_manifest.json")
_NATIVE_TOAST_TRUTH_PATH = os.path.join(_OREUI_REPO, "docs", "native_toast_truth.json")
_DEFAULT_OUT = os.path.join(_OREUI_REPO, ".runtime", "closed_loop_report", "channel4_fsm_report.json")


def _safe_print(msg):
    try:
        if isinstance(msg, unicode):
            sys.stdout.write(msg.encode("utf-8", "replace") + "\n")
        else:
            sys.stdout.write(str(msg) + "\n")
        sys.stdout.flush()
    except Exception:
        pass


def _crop_rgba_bytes(frame, x0, y0, x1, y1):
    w = int(frame["width"])
    h = int(frame["height"])
    rgba = frame["rgba"]
    cx0 = max(0, min(w, int(x0)))
    cy0 = max(0, min(h, int(y0)))
    cx1 = max(cx0, min(w, int(x1)))
    cy1 = max(cy0, min(h, int(y1)))
    stride = w * 4
    return b"".join(rgba[r * stride + cx0 * 4:r * stride + cx1 * 4] for r in range(cy0, cy1))


def _diff_pixel_count(buf_a, buf_b, thr=4):
    if len(buf_a) != len(buf_b):
        return -1
    diff = 0
    n = len(buf_a)
    i = 0
    while i < n:
        if (
            abs(ord(buf_a[i]) - ord(buf_b[i])) > thr
            or abs(ord(buf_a[i + 1]) - ord(buf_b[i + 1])) > thr
            or abs(ord(buf_a[i + 2]) - ord(buf_b[i + 2])) > thr
        ):
            diff += 1
        i += 4
    return diff


def _node_crop(hl, node, pad_phys=2):
    f = hl.session.render_rgba_fast(draw_placeholders=False, force_full=True)
    gx, gy, gw, gh = _node_rect_logical(node)
    s = float(hl.gui_scale)
    return _crop_rgba_bytes(
        f,
        int(gx * s) - pad_phys,
        int(gy * s) - pad_phys,
        int((gx + gw) * s) + pad_phys,
        int((gy + gh) * s) + pad_phys,
    )


def _park(hl):
    hl.session.move_mouse(2.0, 2.0)
    hl.step_frames(1)


def _coerce_unicode(obj):
    if isinstance(obj, bytes):
        return obj.decode("utf-8", "replace")
    if isinstance(obj, dict):
        return dict((_coerce_unicode(k), _coerce_unicode(v)) for k, v in obj.items())
    if isinstance(obj, (list, tuple)):
        return [_coerce_unicode(x) for x in obj]
    return obj


def _wrap(key_name, child):
    """Wrap any @Component in a keyed Panel so its native descendant path contains `<key_name>__`."""
    from oreui.core.pyreact_bridge import get_pyreact
    pr = get_pyreact()
    return pr.Panel(key=key_name, style=pr.Style(flexShrink=0), children=child)


def _find_by_key(hl, key_sub, node_type=None):
    def _pred(n):
        if not _is_effectively_visible(n):
            return False
        if node_type and n.get("type") != node_type:
            return False
        return (key_sub + "__") in (n.get("path") or "")

    hits = hl.find_nodes(_pred)
    hits.sort(key=lambda n: len(n.get("path") or ""))
    return hits[0] if hits else None


def _mount(hl, element, settle=5):
    nav = hl.pyreact.navigator
    if getattr(nav, "depth", 0) > 0:
        nav.reset(element)
    else:
        nav.push(element)
    hl.step_frames(settle)
    _park(hl)
    hl.clear_sounds()


def _ctrl_alpha(hl, path):
    node = hl.node_by_path(path)
    if node is None:
        return None
    return float(node.get("alpha", 1.0))


def _slider_vis_norm(hl, sl_path):
    sl = hl.node_by_path(sl_path)
    if sl is None:
        return None
    _sx, _sy, sw, _sh = _node_rect_logical(sl)
    if sw <= 1e-3:
        return None
    thumb = hl.node_by_path(sl_path + "/slider_bar_default/ore_vis_thumb")
    if thumb is None:
        return None
    tx = float((thumb.get("pos") or [0.0, 0.0])[0])
    return round(tx / max(1.0, float(sw) - 16.0), 4)


def _slider_norm_phys(hl, sl_node, norm):
    gx, gy, gw, gh = _node_rect_logical(sl_node)
    travel = max(1.0, float(gw) - 16.0)
    return hl.logical_to_phys(gx + 8.0 + travel * float(norm), gy + gh * 0.5)


def _to_unicode_str(val):
    if val is None:
        return ""
    if isinstance(val, bytes):
        return val.decode("utf-8", "replace")
    return unicode(val)


def assert_visual_native_parity(hl, label="parity"):
    """Algorithm A2a: Full-tree visual <-> native state parity invariant (ZERO split-brain)."""
    from oreui.core._slider import _raw_to_norm
    from verify_closed_loop import _index_tree_with_parents

    host = hl.pyreact.host._ACTIVE_HOST[0]
    if host is None and hl.pyreact.navigator.top is not None:
        host = hl.pyreact.navigator.top._host
    if host is None:
        return {"sliders": 0, "inputs": 0, "scrolls": 0, "pressables": 0}

    tree = hl.dump_tree()
    by_path, _parent_of, _clip_of, _layer_of = _index_tree_with_parents(tree)
    counts = {"sliders": 0, "inputs": 0, "scrolls": 0, "pressables": 0}

    # 1. Every live NativeOreSlider: visual == native == Pyreact host caches (ZERO split-brain!)
    for path, rec in list(getattr(host, "_ore_slider_records", {}).items()):
        if path not in by_path:
            continue
        if rec.get("dragging") or rec.get("anim") is not None:
            continue
        ctrl = host.GetBaseUIControl(path)
        if ctrl is None:
            continue
        slider = ctrl.asSlider() if hasattr(ctrl, "asSlider") else None
        if slider is None:
            continue
        native_raw = float(slider.GetSliderValue())
        native_norm = _raw_to_norm(native_raw, rec)
        vis_norm = float(rec.get("vis_norm", -1.0))
        assert abs(vis_norm - native_norm) <= 0.02, (
            "%s: slider split-brain on %s (vis_norm=%.4f != native_norm=%.4f, raw=%.4f, steps=%s)"
            % (label, path, vis_norm, native_norm, native_raw, rec.get("steps"))
        )
        sv_vals = getattr(host, "_slider_values", {})
        sv_ctrl = getattr(host, "_slider_controlled_values", {})
        if path in sv_vals and path in sv_ctrl:
            assert abs(float(sv_vals[path]) - float(sv_ctrl[path])) <= 1e-4, (
                "%s: slider host cache split-brain on %s (_slider_values=%.4f != _slider_controlled_values=%.4f)"
                % (label, path, float(sv_vals[path]), float(sv_ctrl[path]))
            )
            assert abs(float(sv_vals[path]) - native_raw) <= 1e-4, (
                "%s: slider host cache != native on %s (cache=%.4f != native=%.4f)"
                % (label, path, float(sv_vals[path]), native_raw)
            )
        node = by_path[path]
        if _is_effectively_visible(node):
            _gx, _gy, sw, _sh = _node_rect_logical(node)
            if sw > 16.5:
                dom_vis = _slider_vis_norm(hl, path)
                if dom_vis is not None:
                    assert abs(dom_vis - vis_norm) <= 0.02, (
                        "%s: slider DOM thumb != rec.vis_norm on %s (dom=%.4f != rec=%.4f)"
                        % (label, path, dom_vis, vis_norm)
                    )
        counts["sliders"] += 1

    # 2. Every live editable NativeOreInput (R4 three-layer): editor <-> displayed OreFieldText & focus parity
    field_text_by_parent = {}
    if getattr(host, "_root_fiber", None) is not None:
        def _collect_field_texts(fiber):
            if fiber is None or not getattr(fiber, "_mounted", False):
                return
            if "OreFieldTextPrimitive" in type(fiber.comp_type).__name__:
                sig = (getattr(fiber, "primitive_state", None) or {}).get("ore_text_paint")
                npath = getattr(fiber, "native_path", None) or ""
                if sig is not None and "/centering_panel/clipper_panel/" in npath:
                    owner_eb = npath.split("/centering_panel/clipper_panel/", 1)[0]
                    field_text_by_parent[owner_eb] = _to_unicode_str(sig[0])
            for ch in getattr(fiber, "child_fibers", None) or ():
                _collect_field_texts(ch)
        _collect_field_texts(host._root_fiber)

    for path, rec in list(getattr(host, "_ore_input_records", {}).items()):
        inp_node = by_path.get(path)
        if inp_node is None or not _is_effectively_visible(inp_node):
            continue
        is_foc = bool(rec.get("focused")) and (not bool(rec.get("disabled")))
        want_ring = bool(rec.get("nav_selected")) and (not is_foc) and (not bool(rec.get("disabled")))
        foc_node = by_path.get(path + "/focused")
        if foc_node is not None:
            assert bool(foc_node.get("visible", False)) == want_ring, (
                "%s: input %s focused border desync (visible=%r != want_ring=%r)"
                % (label, path, foc_node.get("visible"), want_ring)
            )
        recv_node = by_path.get(path + "/ore_native_receiver")
        if recv_node is not None:
            assert bool(recv_node.get("visible", False)) == is_foc, (
                "%s: input %s ore_native_receiver visibility desync (visible=%r != focused=%r)"
                % (label, path, recv_node.get("visible"), is_foc)
            )
        ed = rec.get("editor")
        if ed is not None and path in field_text_by_parent and ed.value != "" and (not rec.get("multiline")):
            disp_txt = field_text_by_parent[path]
            assert disp_txt == ed.value, (
                "%s: input %s displayed OreFieldText split-brain (displayed=%r != editor=%r)"
                % (label, path, disp_txt, ed.value)
            )
        counts["inputs"] += 1

    for path, node in by_path.items():
        if node.get("type") != "edit_box" or not _is_effectively_visible(node):
            continue
        if path.endswith("/ore_native_receiver"):
            continue
        ctrl = host.GetBaseUIControl(path)
        eb = ctrl.asTextEditBox() if (ctrl is not None and hasattr(ctrl, "asTextEditBox")) else None
        if eb is None or not hasattr(eb, "GetEditText"):
            continue
        native_txt = _to_unicode_str(eb.GetEditText())
        if path in field_text_by_parent and native_txt != "":
            disp_txt = field_text_by_parent[path]
            assert disp_txt == native_txt, (
                "%s: input split-brain on %s (displayed=%r != GetEditText=%r)"
                % (label, path, disp_txt, native_txt)
            )
        counts["inputs"] += 1

    # 3. Every visible OreScrollContainer: visual content offset / scrollbar state matches native scroll pos
    for path, node in by_path.items():
        if node.get("type") != "scroll_view" or not _is_effectively_visible(node):
            continue
        ctrl = host.GetBaseUIControl(path)
        sv = ctrl.asScrollView() if (ctrl is not None and hasattr(ctrl, "asScrollView")) else None
        if sv is None or not hasattr(sv, "GetScrollViewPos"):
            continue
        pos = float(sv.GetScrollViewPos() or 0.0)
        content = sv.GetScrollViewContentControl() if hasattr(sv, "GetScrollViewContentControl") else None
        if content is not None and hasattr(content, "GetSize"):
            c_sz = content.GetSize() or (0.0, 0.0)
            v_sz = sv.GetSize() or (0.0, 0.0)
            max_scroll = max(0.0, float(c_sz[1]) - float(v_sz[1]))
            if max_scroll > 1.0:
                pct = float(sv.GetScrollViewPercentValue() or 0.0)
                exp_pct = max(0.0, min(100.0, 100.0 * pos / max_scroll))
                assert abs(pct - exp_pct) <= 3.0, (
                    "%s: scroll_view pct mismatch on %s (pct=%.2f != exp=%.2f, pos=%.2f, max=%.2f)"
                    % (label, path, pct, exp_pct, pos, max_scroll)
                )
        counts["scrolls"] += 1

    # 4. Every visible NativeOrePressable: strictly 1 state child visible and matches logical state!
    for path, rec in list(getattr(host, "_ore_press_states", {}).items()):
        btn_node = by_path.get(path)
        if btn_node is None or not _is_effectively_visible(btn_node):
            continue
        st_nodes = dict((st, by_path.get(path + "/" + st)) for st in ("default", "hover", "pressed"))
        if any(v is None for v in st_nodes.values()):
            continue
        vis_states = [st for st in ("default", "hover", "pressed") if bool(st_nodes[st].get("visible", False))]
        assert len(vis_states) == 1, (
            "%s: pressable %s expected strictly 1 visible state child, got %r"
            % (label, path, vis_states)
        )
        vis_st = vis_states[0]
        vstate = rec.get("visual_state")
        if vstate in ("default", "hover", "pressed"):
            assert vis_st == vstate, (
                "%s: pressable %s visualState=%r mismatch, visible=%r" % (label, path, vstate, vis_states)
            )
        elif rec.get("disabled"):
            assert vis_st == "default", (
                "%s: disabled pressable %s stuck in state %r" % (label, path, vis_states)
            )
        elif rec.get("pressed") and rec.get("sunk"):
            assert vis_st == "pressed", (
                "%s: active pressed+sunk pressable %s visible=%r" % (label, path, vis_states)
            )
        else:
            assert vis_st in ("default", "hover"), (
                "%s: non-sunk pressable %s stuck in pressed state %r" % (label, path, vis_states)
            )
        content_node = by_path.get(path + "/content")
        if content_node is not None and not rec.get("disabled"):
            top_inset = float(rec.get("top_inset", 0.0) or 0.0)
            press_off = float(rec.get("press_offset", 0.0) or 0.0)
            exp_cy = top_inset + (press_off if vis_st == "pressed" else 0.0)
            got_cy = float((content_node.get("pos") or [0.0, 0.0])[1])
            assert abs(got_cy - exp_cy) <= 0.5, (
                "%s: pressable %s skin(%s) <-> /content y desync (got_y=%.2f != exp_y=%.2f, press_off=%.2f)"
                % (label, path, vis_st, got_cy, exp_cy, press_off)
            )
        counts["pressables"] += 1

    return counts


def _slider_sensor_norm(hl, sl_path, steps=1):
    top = hl.session.context.get_top_screen()
    ctrl = top.GetBaseUIControl(sl_path).asSlider()
    raw = float(ctrl.GetSliderValue())
    if steps > 1:
        return round(raw / float(steps - 1), 4)
    return round(raw, 4)


def _assert_dynamic_text_geometry(hl, expected_texts, label="dynamic_text"):
    """G6: Verify dynamic mutated/typed text stays strictly inside parent bounds, has non-zero glyph metrics, and 0 overlaps."""
    from verify_closed_loop import _collect_ore_text_nodes
    nodes = [t for t in _collect_ore_text_nodes(hl) if not t.get("occluded")]
    # 1. Check zero same-layer text-to-text overlap
    for i in range(len(nodes)):
        a = nodes[i]
        for j in range(i + 1, len(nodes)):
            b = nodes[j]
            if a["layer"] != b["layer"]:
                continue
            ov_w = min(a["x"] + a["w"], b["x"] + b["w"]) - max(a["x"], b["x"])
            ov_h = min(a["y"] + a["h"], b["y"] + b["h"]) - max(a["y"], b["y"])
            assert not (ov_w > 2.0 and ov_h > 2.0), "%s: text overlap between %r and %r (%.1fx%.1f)" % (
                label, a["text"], b["text"], ov_w, ov_h,
            )
    # 2. Check every expected text exists with valid non-zero glyph metrics and zero parent overflow
    matched = {}
    for exp in expected_texts:
        hits = [t for t in nodes if t["text"] == exp]
        assert hits, "%s: expected visible dynamic text %r not found (have: %r)" % (
            label, exp, [t["text"] for t in nodes],
        )
        t = hits[0]
        assert float(t["w"]) > 0.5 and float(t["h"]) > 0.5, "%s: zero glyph metrics for %r: %r" % (label, exp, t)
        px, py, pw, ph = t["parent_rect"]
        assert t["x"] >= px - 1.5 and (t["x"] + t["w"]) <= (px + pw + 1.5), (
            "%s: horizontal overflow for %r (text=[%.1f..%.1f], parent=[%.1f..%.1f])"
            % (label, exp, t["x"], t["x"] + t["w"], px, px + pw)
        )
        assert t["y"] >= py - 1.5 and (t["y"] + t["h"]) <= (py + ph + 1.5), (
            "%s: vertical overflow for %r (text=[%.1f..%.1f], parent=[%.1f..%.1f])"
            % (label, exp, t["y"], t["y"] + t["h"], py, py + ph)
        )
        matched[exp] = {"w": t["w"], "h": t["h"], "parent_w": pw, "parent_h": ph}
    return matched


def _find_ore_text(hl, text=None, path_contains=None, min_x=None, max_x=None):
    from verify_closed_loop import _collect_ore_text_nodes
    out = []
    for t in _collect_ore_text_nodes(hl):
        if t.get("occluded"):
            continue
        if text is not None and t.get("text") != text:
            continue
        if path_contains is not None and path_contains not in (t.get("native_path") or t.get("path") or ""):
            continue
        if min_x is not None and float(t.get("x", 0.0)) < float(min_x):
            continue
        if max_x is not None and float(t.get("x", 0.0)) > float(max_x):
            continue
        out.append(t)
    return out


# ---------------------------------------------------------------------------
# FSM 1: All 12 Button Roles (default/hover/pressed/sink/drag-cancel/re-arm/disabled/single-sound)
# ---------------------------------------------------------------------------

def _fsm_buttons(hl, mode="pc"):
    pr = hl.pyreact
    is_touch = (mode == "touch")
    from oreui.components.button import (
        BackButton,
        CloseButton,
        HeaderActionButton,
        LinkButton,
        OreButton,
        SquareIconButton,
    )
    from oreui.core._button import NativeOrePressable

    clicks = []

    def _hit(name):
        clicks.append(name)

    @pr.Component
    def _ButtonBoard():
        return pr.Panel(
            style=pr.Style(width="100%", height="100%", padding=12.0, flexDirection=pr.FlexDirection.column, gap=6.0),
            children=[
                pr.Image(color=pr.Color(0.28, 0.29, 0.30), style=pr.Style(position=pr.Position.absolute, left=0, top=0, right=0, bottom=0)),
                pr.Panel(
                    style=pr.Style(flexDirection=pr.FlexDirection.row, gap=6.0, zIndex=2),
                    children=[
                        _wrap("b_primary", OreButton(label="主按钮", role="primary", onClick=lambda: _hit("primary"))),
                        _wrap("b_secondary", OreButton(label="次按钮", role="secondary", onClick=lambda: _hit("secondary"))),
                        _wrap("b_neutral", OreButton(label="中性", role="neutral", onClick=lambda: _hit("neutral"))),
                        _wrap("b_destructive", OreButton(label="删除", role="destructive", onClick=lambda: _hit("destructive"))),
                        _wrap("b_realms", OreButton(label="Realms", role="realms", onClick=lambda: _hit("realms"))),
                        _wrap("b_disabled", OreButton(label="禁用", role="primary", disabled=True, onClick=lambda: _hit("disabled"))),
                    ],
                ),
                pr.Panel(
                    style=pr.Style(flexDirection=pr.FlexDirection.row, gap=6.0, alignItems=pr.AlignItems.center, zIndex=2),
                    children=[
                        _wrap("b_back", BackButton(onClick=lambda: _hit("back"))),
                        _wrap("b_close", CloseButton(light=True, onClick=lambda: _hit("close"))),
                        _wrap("b_header", HeaderActionButton(label="社交 (2)", showDivider=False, onClick=lambda: _hit("header"))),
                        _wrap("b_sq", SquareIconButton(icon="EditImage", role="neutral", onClick=lambda: _hit("sq"))),
                        _wrap("b_link", LinkButton(label="技术详细信息", icon=None, onClick=lambda: _hit("link"))),
                        NativeOrePressable(
                            key="b_pack_cell", skinPrefix="pack_cell", pressOffset=0.0, sound="random.click",
                            onClick=lambda: _hit("pack_cell"), style=pr.Style(width=64.0, height=24.0),
                        ),
                        NativeOrePressable(
                            key="b_modal_opt", skinPrefix="modal_option", pressOffset=0.0, sound="random.click",
                            onClick=lambda: _hit("modal_opt"), style=pr.Style(width=64.0, height=24.0),
                        ),
                    ],
                ),
            ],
        )

    _mount(hl, _ButtonBoard())

    role_specs = [
        ("b_primary", True, True, True),
        ("b_secondary", True, True, True),
        ("b_neutral", True, True, True),
        ("b_destructive", True, True, True),
        ("b_realms", True, True, True),
        ("b_back", True, True, False),
        ("b_close", True, True, False),
        ("b_header", True, True, False),
        ("b_sq", True, True, True),
        ("b_link", False, False, False),
        ("b_pack_cell", True, True, False),
        ("b_modal_opt", True, True, False),
    ]

    details = {}
    for key, exp_hov, exp_prs, exp_sink in role_specs:
        node = _find_by_key(hl, key, node_type="button")
        assert node is not None, "Missing button node: %s" % key
        cx, cy = hl.node_center_phys(node)

        _park(hl)
        hl.clear_sounds()
        del clicks[:]
        c_def = _node_crop(hl, node)

        d_hov = 0
        c_hov = c_def
        if not is_touch:
            hl.session.move_mouse(cx, cy)
            hl.step_frames(1)
            c_hov = _node_crop(hl, node)
            d_hov = _diff_pixel_count(c_def, c_hov)
            if exp_hov:
                assert d_hov > 0, "%s: hover did not change pixels" % key

            _park(hl)
            c_def2 = _node_crop(hl, node)
            d_restore = _diff_pixel_count(c_def, c_def2)
            assert d_restore == 0, "%s: hover-out left %d stale pixels" % (key, d_restore)

        # Press down -> visual pressed + 2px content sink
        content_node = hl.node_by_path(node["path"] + "/content")
        y_before = _node_rect_logical(content_node)[1] if content_node else None
        hl.session.move_mouse(cx, cy)
        hl.session.mouse_down(cx, cy, button=0)
        hl.step_frames(1)
        c_prs = _node_crop(hl, node)
        d_prs = _diff_pixel_count(c_hov if not is_touch else c_def, c_prs)
        if exp_prs:
            assert d_prs > 0, "%s (%s): pressed did not change pixels" % (key, mode)
        content_after = hl.node_by_path(node["path"] + "/content")
        y_down = _node_rect_logical(content_after)[1] if content_after else None
        sink_dy = round(y_down - y_before, 2) if (y_before is not None and y_down is not None) else 0.0
        if exp_sink:
            assert abs(sink_dy - 2.0) <= 0.5, "%s (%s): expected ~2.0px press sink, got %.2f" % (key, mode, sink_dy)
        assert_visual_native_parity(hl, "fsm1_%s_%s_down" % (mode, key))

        # Drag-out while STILL HELD -> skin pops UP & /content MUST pop UP in lockstep (Rule R3)!
        hl.session.move_mouse(2.0, 2.0)
        hl.step_frames(1)
        assert_visual_native_parity(hl, "fsm1_%s_%s_drag_out_held" % (mode, key))
        if exp_sink and y_before is not None:
            c_out = hl.node_by_path(node["path"] + "/content")
            y_out = _node_rect_logical(c_out)[1] if c_out else y_before
            assert abs(y_out - y_before) <= 0.5, (
                "%s (%s): drag-out while held left /content sunk! before=%.2f out=%.2f"
                % (key, mode, y_before, y_out)
            )

        # Drag-out cancel: release outside -> 0 clicks, 0 sounds, visual back to default!
        hl.session.mouse_up(2.0, 2.0, button=0)
        hl.step_frames(2)
        assert len(clicks) == 0, "%s (%s): drag-out cancel wrongly fired clicks=%r" % (key, mode, clicks)
        assert len(hl.sounds(clear=True)) == 0, "%s (%s): drag-out cancel wrongly fired sounds" % (key, mode)
        assert _diff_pixel_count(c_def, _node_crop(hl, node)) == 0, "%s (%s): drag-out cancel did not restore default" % (key, mode)

        # Drag-out then re-arm inside while held -> skin stays RAISED (/hover or /default), /content stays RAISED,
        # and releasing back inside fires strictly 1 click + 1 sound!
        hl.session.move_mouse(cx, cy)
        hl.session.mouse_down(cx, cy, button=0)
        hl.step_frames(1)
        hl.session.move_mouse(2.0, 2.0)
        hl.step_frames(1)
        assert_visual_native_parity(hl, "fsm1_%s_%s_rearm_out" % (mode, key))
        hl.session.move_mouse(cx, cy)
        hl.step_frames(1)
        assert_visual_native_parity(hl, "fsm1_%s_%s_rearm_in_held" % (mode, key))
        hl.session.mouse_up(cx, cy, button=0)
        hl.step_frames(2)
        rearm_snds = hl.sounds(clear=True)
        assert len(clicks) == 1, "%s (%s): re-arm click expected 1, got %r" % (key, mode, clicks)
        assert len(rearm_snds) == 1, "%s (%s): re-arm click expected 1 sound, got %d" % (key, mode, len(rearm_snds))
        assert_visual_native_parity(hl, "fsm1_%s_%s" % (mode, key))
        details[key] = {"hover_diff": d_hov, "press_diff": d_prs, "sink_dy": sink_dy}

    # Disabled button: 0 hover pixel change, 0 press pixel change, 0 clicks, 0 sounds
    dis = _find_by_key(hl, "b_disabled", node_type="button")
    dx, dy = hl.node_center_phys(dis)
    _park(hl)
    hl.clear_sounds()
    del clicks[:]
    c_dis0 = _node_crop(hl, dis)
    hl.session.move_mouse(dx, dy)
    hl.step_frames(1)
    assert _diff_pixel_count(c_dis0, _node_crop(hl, dis)) == 0, "disabled button changed pixels on hover!"
    hl.session.mouse_down(dx, dy, button=0)
    hl.step_frames(1)
    assert _diff_pixel_count(c_dis0, _node_crop(hl, dis)) == 0, "disabled button changed pixels on press!"
    hl.session.mouse_up(dx, dy, button=0)
    hl.step_frames(2)
    assert len(clicks) == 0 and len(hl.sounds(clear=True)) == 0, "disabled button fired click/sound!"
    assert_visual_native_parity(hl, "fsm1_%s_end" % mode)
    return {"mode": mode, "roles_verified": len(role_specs) + 1}


# ---------------------------------------------------------------------------
# FSM 2: Switches (OreSwitch + Full-Row OptionPanel + HardcoreSwitch 800ms pulse)
# ---------------------------------------------------------------------------

def _fsm_switches(hl, mode="pc"):
    pr = hl.pyreact
    is_touch = (mode == "touch")
    from oreui.components.containers import OreOptionPanel
    from oreui.components.selection import HardcoreSwitch, OreSwitch

    events = []

    @pr.Component
    def _SwitchBoard():
        sw_on, set_sw = pr.use_state(False)
        hc_on, set_hc = pr.use_state(False)

        def _on_sw(v):
            events.append(("sw", bool(v)))
            set_sw(bool(v))

        def _on_hc(v):
            events.append(("hc", bool(v)))
            set_hc(bool(v))

        return pr.Panel(
            style=pr.Style(width="100%", height="100%", padding=12.0, flexDirection=pr.FlexDirection.column, gap=6.0),
            children=[
                pr.Panel(
                    key="row_sw", style=pr.Style(width="100%"),
                    children=OreOptionPanel(
                        title="测试开关行",
                        description="点整行或滑块均应仅切换一次",
                        onRowClick=lambda: _on_sw(not sw_on),
                        control=_wrap("sw_ctrl", OreSwitch(checked=sw_on, onChange=_on_sw)),
                    ),
                ),
                pr.Panel(
                    key="row_dis", style=pr.Style(width="100%"),
                    children=OreOptionPanel(
                        title="禁用开关",
                        disabled=True,
                        control=_wrap("sw_dis", OreSwitch(checked=False, disabled=True, onChange=lambda v: events.append(("dis", v)))),
                    ),
                ),
                pr.Panel(
                    key="hc_row", style=pr.Style(width="100%"),
                    children=HardcoreSwitch(title="极限模式", checked=hc_on, onChange=_on_hc),
                ),
            ],
        )

    _mount(hl, _SwitchBoard())

    sw_btn = _find_by_key(hl, "sw_ctrl", node_type="button")
    sx, sy = hl.node_center_phys(sw_btn)
    c_off = _node_crop(hl, sw_btn)
    d_hov = 0
    if not is_touch:
        hl.session.move_mouse(sx, sy)
        hl.step_frames(1)
        d_hov = _diff_pixel_count(c_off, _node_crop(hl, sw_btn))
        assert d_hov > 0, "OreSwitch hover did not change pixels"

    hl.clear_sounds()
    del events[:]
    hl.click_phys(sx, sy, settle_frames=16)
    _park(hl)
    assert events == [("sw", True)], "Clicking switch thumb expected once, got %r" % (events,)
    assert len(hl.sounds(clear=True)) == 1, "Clicking switch thumb expected 1 sound"
    assert _diff_pixel_count(c_off, _node_crop(hl, _find_by_key(hl, "sw_ctrl", node_type="button"))) > 0

    # Click left side of OreOptionPanel row -> toggles back OFF with strictly 1 toggle + 1 sound!
    row_node = _find_by_key(hl, "row_sw")
    rx, ry, _rw, rh = _node_rect_logical(row_node)
    lpx, lpy = hl.logical_to_phys(rx + 40.0, ry + rh * 0.5)
    del events[:]
    hl.clear_sounds()
    hl.click_phys(lpx, lpy, settle_frames=16)
    _park(hl)
    assert events == [("sw", False)], "Full-row switch click expected [('sw', False)], got %r" % (events,)
    assert len(hl.sounds(clear=True)) == 1, "Full-row switch click expected 1 sound"

    # Disabled switch
    dis_sw = _find_by_key(hl, "sw_dis", node_type="button")
    dx, dy = hl.node_center_phys(dis_sw)
    c_d0 = _node_crop(hl, dis_sw)
    del events[:]
    hl.clear_sounds()
    hl.click_phys(dx, dy, settle_frames=4)
    assert events == [] and len(hl.sounds(clear=True)) == 0
    assert _diff_pixel_count(c_d0, _node_crop(hl, dis_sw)) == 0

    # HardcoreSwitch 800ms pulse + sound
    hc_btns = hl.find_nodes(lambda n: n.get("type") == "button" and _is_effectively_visible(n) and "hc_row__" in (n.get("path") or ""))
    hx, hy = hl.node_center_phys(hc_btns[0])
    del events[:]
    hl.clear_sounds()
    hl.click_phys(hx, hy, settle_frames=2)
    pulse_nodes = hl.find_nodes(lambda n: "hc_pulse_" in (n.get("path") or "") and _is_effectively_visible(n))
    assert len(pulse_nodes) >= 2, "HardcoreSwitch 800ms pulse edges missing during anim"
    hl.step_frames(55)
    pulse_after = hl.find_nodes(lambda n: "hc_pulse_" in (n.get("path") or "") and _is_effectively_visible(n))
    assert len(pulse_after) == 0, "HardcoreSwitch pulse did not cleanly unmount after 800ms"
    hc_snds = [str(s.get("sound_name") or "") for s in hl.sounds(clear=True)]
    assert any("hardcore_enable" in sn for sn in hc_snds), "Missing hardcore_enable sound: %r" % (hc_snds,)
    assert_visual_native_parity(hl, "fsm2_%s_end" % mode)
    return {"mode": mode, "switch_hover_diff": d_hov, "hardcore_pulse_ok": True}


# ---------------------------------------------------------------------------
# FSM 3: Zero-Rewind Sliders (ALL 6 Scenarios: PC 0ms drag vs Touch 300ms spring drag!)
# ---------------------------------------------------------------------------

def _fsm_sliders(hl, mode="pc"):
    pr = hl.pyreact
    is_touch = (mode == "touch")
    import pyreact.layout as layout_mod
    from oreui.components.button import OreButton
    from oreui.components.inputs import OreSlider, OreStepSlider
    from oreui.core.metrics import set_animations_enabled

    vals = []

    @pr.Component
    def _SliderBoard():
        v1, set_v1 = pr.use_state(50.0)
        v2, set_v2 = pr.use_state(1)
        return pr.Panel(
            style=pr.Style(width="100%", height="100%", padding=16.0, flexDirection=pr.FlexDirection.column, gap=10.0),
            children=[
                OreSlider(key="sl_cont", title="连续滑块", value=v1, minValue=0, maxValue=100, step=1, unit="%", showSteps=False,
                          onChange=lambda v: (vals.append(("c", round(float(v), 1))), set_v1(v))),
                OreStepSlider(key="sl_step", title="步进滑块", options=[("低", 0), ("中", 1), ("高", 2), ("极高", 3)], value=v2,
                              onChange=lambda v: (vals.append(("s", v)), set_v2(v))),
                OreSlider(key="sl_dis", title="禁用滑块", value=40.0, minValue=0, maxValue=100, disabled=True,
                          onChange=lambda v: vals.append(("d", v))),
                _wrap("btn_reset_50", OreButton(label="重置50", role="secondary", onClick=lambda: set_v1(50.0))),
            ],
        )

    _mount(hl, _SliderBoard())

    sliders = hl.find_nodes(lambda n: n.get("type") == "slider" and _is_effectively_visible(n))
    sliders.sort(key=lambda n: _node_rect_logical(n)[1])
    assert len(sliders) >= 3, "Expected 3 sliders, got %d" % len(sliders)
    s_cont, s_step, s_dis = sliders[0], sliders[1], sliders[2]
    c_path = s_cont["path"]
    gx, gy, gw, gh = _node_rect_logical(s_cont)
    mid_y_log = gy + gh * 0.5

    def _px(norm_val):
        return _slider_norm_phys(hl, s_cont, norm_val)

    orig_lt = layout_mod.layout_tree
    lt_cnt = [0]

    def _cnt_lt(*a, **kw):
        lt_cnt[0] += 1
        return orig_lt(*a, **kw)

    layout_mod.layout_tree = _cnt_lt
    try:
        # Scenario A: Track Click (0ms release) 0.50 -> 0.15: ZERO mouse_down teleport, ZERO mouse_up rewind!
        x15, y15 = _px(0.15)
        hl.session.move_mouse(x15, y15)
        hl.step_frames(1)
        v_pre = _slider_vis_norm(hl, c_path)
        assert abs(v_pre - 0.50) <= 0.02, "Initial vis_norm expected ~0.50, got %r" % (v_pre,)

        hl.session.mouse_down(x15, y15, button=0)
        hl.step_frames(1)
        v_down = _slider_vis_norm(hl, c_path)
        assert v_down >= 0.38, "%s track-click teleported on mouse_down! v_down=%.4f" % (mode, v_down)
        hl.session.mouse_up(x15, y15, button=0)
        lt_cnt[0] = 0
        traj_a = [v_down]
        commit_layouts = 0
        for step_idx in range(22):
            hl.step_frames(1)
            traj_a.append(_slider_vis_norm(hl, c_path))
            if step_idx == 0:
                commit_layouts = lt_cnt[0]
                lt_cnt[0] = 0
        a_layouts = lt_cnt[0]
        # Post-settle hold 10 frames (check zero phantom rebound!)
        post_a = []
        for _ in range(10):
            hl.step_frames(1)
            post_a.append(_slider_vis_norm(hl, c_path))
        # Verify NO backward rewind right after mouse_up (traj_a[1] must NOT jump back above traj_a[0] + 0.02)
        assert traj_a[1] <= traj_a[0] + 0.02, "%s track-click rewound on mouse_up! traj=%r" % (mode, traj_a[:6])
        assert min(traj_a) < 0.15 - 0.005, "%s track-click missing spring overshoot: min=%.4f" % (mode, min(traj_a))
        assert abs(traj_a[-1] - 0.15) <= 0.02, "%s track-click did not settle to 0.15: %.4f" % (mode, traj_a[-1])
        assert (max(post_a) - min(post_a)) <= 0.005, "%s post-release phantom rebound: %r" % (mode, post_a)
        max_commit_lt = 1
        assert commit_layouts <= max_commit_lt, "%s track-click commit frame triggered %d layout_tree calls (max %d)" % (
            mode, commit_layouts, max_commit_lt
        )
        assert a_layouts == 0, "%s track-click animation frames triggered %d layout_tree calls" % (mode, a_layouts)
        assert_visual_native_parity(hl, "fsm3_%s_A" % mode)

        # Scenario B: Track Click + 150ms Hold + Release (0.15 -> 0.85):
        # Official Cme PC track click stays stationary during hold and springs cleanly on mouseup;
        # Touch track hold commits after 45ms and continues without rewind on release.
        x85, y85 = _px(0.85)
        hl.session.move_mouse(x85, y85)
        hl.session.mouse_down(x85, y85, button=0)
        hold_traj = []
        for _ in range(9):  # 150ms hold
            hl.step_frames(1)
            hold_traj.append(_slider_vis_norm(hl, c_path))
        v_before_up = hold_traj[-1]
        if is_touch:
            assert v_before_up > 0.50, "%s 150ms hold did not advance visual thumb: %r" % (mode, hold_traj)
        else:
            assert abs(v_before_up - 0.15) <= 0.02, "%s 150ms track hold moved prematurely before mouse_up: %r" % (mode, hold_traj)
        hl.session.mouse_up(x85, y85, button=0)
        hl.step_frames(1)
        v_after_up = _slider_vis_norm(hl, c_path)
        assert v_after_up >= v_before_up - 0.03, "%s 150ms hold REWOUND on mouse_up! %.4f -> %.4f" % (mode, v_before_up, v_after_up)
        hl.step_frames(20)
        v_b_end = _slider_vis_norm(hl, c_path)
        assert abs(v_b_end - 0.85) <= 0.02, "%s 150ms hold end off target: %.4f" % (mode, v_b_end)
        assert_visual_native_parity(hl, "fsm3_%s_B" % mode)

        # Scenario C: Thumb Drag (0.85 -> 0.35) — PC=0ms instant follow vs Touch=300ms spring chase!
        hl.session.move_mouse(x85, y85)
        hl.session.mouse_down(x85, y85, button=0)
        hl.step_frames(1)
        drag_targets = [0.83, 0.75, 0.65, 0.55, 0.45, 0.35]
        drag_vis_trace = []
        max_pc_lag = 0.0
        touch_step1_lag = 0.0
        for idx, tgt in enumerate(drag_targets):
            dx, dy = _px(tgt)
            hl.session.move_mouse(dx, dy)
            hl.step_frames(1)
            vn = _slider_vis_norm(hl, c_path)
            sn = _slider_sensor_norm(hl, c_path)
            drag_vis_trace.append(vn)
            lag = abs(vn - sn)
            if not is_touch:
                max_pc_lag = max(max_pc_lag, lag)
            elif idx == len(drag_targets) - 1:
                touch_step1_lag = vn - sn  # In touch mode, visual smoothly lags behind fast finger drag!
        hl.session.mouse_up(*_px(0.35), button=0)
        post_drag = []
        for _ in range(22):
            hl.step_frames(1)
            post_drag.append(_slider_vis_norm(hl, c_path))
        if not is_touch:
            assert drag_vis_trace[-1] < drag_vis_trace[0] - 0.35, (
                "PC thumb drag did not actively follow pointer! trace=%r" % (drag_vis_trace,)
            )
            assert abs(post_drag[-1] - 0.35) <= 0.02, (
                "PC thumb drag did not reach 0.35 target! got %.4f (trace=%r)" % (post_drag[-1], drag_vis_trace)
            )
            assert max_pc_lag <= 0.04, "PC thumb drag should be 0ms linear, got max_lag=%.4f" % max_pc_lag
            assert (max(post_drag) - min(post_drag)) <= 0.015, "PC thumb drag had post-release bounce: %r" % (post_drag[:8],)
        else:
            assert touch_step1_lag > 0.06, "Touch thumb drag should 300ms-spring chase finger, got lag=%.4f" % touch_step1_lag
            assert abs(post_drag[-1] - 0.35) <= 0.02, "Touch thumb drag did not settle to 0.35: %.4f" % post_drag[-1]
        assert_visual_native_parity(hl, "fsm3_%s_C" % mode)

        # Scenario D: Mid-Animation Interruption (0.35 -> click 0.90 -> after 5 frames redirect to 0.10!)
        x90, y90 = _px(0.90)
        x10, y10 = _px(0.10)
        hl.click_phys(x90, y90, settle_frames=1)
        hl.step_frames(4)  # ~83ms mid-flight
        v_mid = _slider_vis_norm(hl, c_path)
        assert 0.42 < v_mid < 0.88, "%s mid-anim expected mid-flight value, got %.4f" % (mode, v_mid)
        hl.session.move_mouse(x10, y10)
        hl.session.mouse_down(x10, y10, button=0)
        hl.step_frames(1)
        v_int0 = _slider_vis_norm(hl, c_path)
        hl.session.mouse_up(x10, y10, button=0)
        assert abs(v_int0 - v_mid) <= 0.15, "%s mid-anim interruption teleported! %.4f -> %.4f" % (mode, v_mid, v_int0)
        hl.step_frames(22)
        assert abs(_slider_vis_norm(hl, c_path) - 0.10) <= 0.02, "%s mid-anim did not settle to 0.10" % mode
        assert_visual_native_parity(hl, "fsm3_%s_D" % mode)

        # Scenario E: Clamp right (100) / left (0), Stepped slider spring, anim=False instant snap, Disabled lock
        far_r, _ = hl.logical_to_phys(gx + gw + 40.0, mid_y_log)
        far_l, _ = hl.logical_to_phys(max(1.0, gx - 40.0), mid_y_log)
        del vals[:]
        hl.session.move_mouse(*_px(0.10))
        hl.session.mouse_down(*_px(0.10), button=0)
        hl.session.move_mouse(far_r, y15)
        hl.step_frames(2)
        hl.session.mouse_up(far_r, y15, button=0)
        hl.step_frames(22)
        c_max = [v for k, v in vals if k == "c"][-1]
        assert abs(c_max - 100.0) <= 1.0, "Right clamp failed: %.1f" % c_max
        _assert_dynamic_text_geometry(hl, ["连续滑块", "100%"], label="fsm3_slider_100pct")

        del vals[:]
        hl.session.move_mouse(*_px(0.95))
        hl.session.mouse_down(*_px(0.95), button=0)
        hl.session.move_mouse(far_l, y15)
        hl.step_frames(2)
        hl.session.mouse_up(far_l, y15, button=0)
        hl.step_frames(22)
        c_min = [v for k, v in vals if k == "c"][-1]
        assert abs(c_min - 0.0) <= 1.0, "Left clamp failed: %.1f" % c_min
        _assert_dynamic_text_geometry(hl, ["连续滑块", "0%"], label="fsm3_slider_0pct")

        # Programmatic reset with animations=False -> 0ms snap
        set_animations_enabled(False)
        hl.click_phys(*hl.node_center_phys(_find_by_key(hl, "btn_reset_50", node_type="button")), settle_frames=2)
        assert abs(_slider_vis_norm(hl, c_path) - 0.50) <= 0.02, "anim=False programmatic reset did not snap 0ms"
        set_animations_enabled(True)

        # Stepped slider track click -> step 3 with spring overshoot
        stx, sty = _slider_norm_phys(hl, s_step, 0.95)
        del vals[:]
        hl.click_phys(stx, sty, settle_frames=22)
        s_vals = [v for k, v in vals if k == "s"]
        assert s_vals and s_vals[-1] == 3, "Stepped slider expected 3, got %r" % (s_vals,)
        assert_visual_native_parity(hl, "fsm3_%s_step" % mode)

        # Scenario F (M2 — Composite Control Sub-Region Partition Oracle for OreSlider & OreStepSlider in PC mode)
        m2_meta = {}
        if not is_touch:
            s_px = float(hl.gui_scale)

            def _verify_slider_partition(sl_path_cur, move_to_norm, tag):
                _park(hl)
                sl_n = hl.node_by_path(sl_path_cur)
                assert sl_n is not None, "%s: slider node missing" % tag
                sgx, sgy, sgw, sgh = _node_rect_logical(sl_n)
                scy = sgy + sgh * 0.5

                def _check_active_vs_passive(phase_tag):
                    ts = hl.node_by_path(sl_path_cur + "/ore_thumb_sensor")
                    vt = hl.node_by_path(sl_path_cur + "/slider_bar_default/ore_vis_thumb")
                    assert ts is not None and vt is not None, "%s.%s: missing ore_thumb_sensor/ore_vis_thumb" % (tag, phase_tag)
                    tx_g, ty_g, tw, th = _node_rect_logical(ts)
                    assert abs(tw - 16.0) <= 0.5 and abs(th - 16.0) <= 0.5, (
                        "%s.%s: thumb sensor expected 16x16, got %.1fx%.1f" % (tag, phase_tag, tw, th)
                    )
                    _park(hl)
                    f_base = hl.session.render_rgba_fast(draw_placeholders=False, force_full=True)
                    c_base = _crop_rgba_bytes(
                        f_base, int(sgx * s_px), int(sgy * s_px), int((sgx + sgw) * s_px), int((sgy + sgh) * s_px)
                    )

                    # 1. Passive non-thumb track points strictly outside [tx_g - 2, tx_g + 18]
                    passive_xs = []
                    if tx_g - 2.0 >= sgx + 6.0:
                        passive_xs.append(sgx + 4.0)
                    if tx_g + 18.0 <= sgx + sgw - 6.0:
                        passive_xs.append(sgx + sgw - 4.0)
                    assert passive_xs, "%s.%s: no passive track point available (tx=%.1f, gx=%.1f, gw=%.1f)" % (
                        tag, phase_tag, tx_g, sgx, sgw,
                    )
                    for plx in passive_xs:
                        hl.session.move_mouse(*hl.logical_to_phys(plx, scy))
                        hl.step_frames(1)
                        hb = hl.node_by_path(sl_path_cur + "/slider_bar_hover")
                        assert hb is None or (not _is_effectively_visible(hb)), (
                            "%s.%s: M2 FAIL passive track hover at x=%.1f lit slider_bar_hover! (thumb=[%.1f..%.1f])"
                            % (tag, phase_tag, plx, tx_g, tx_g + 16.0)
                        )
                        f_p = hl.session.render_rgba_fast(draw_placeholders=False, force_full=True)
                        c_p = _crop_rgba_bytes(
                            f_p, int(sgx * s_px), int(sgy * s_px), int((sgx + sgw) * s_px), int((sgy + sgh) * s_px)
                        )
                        d_p = _diff_pixel_count(c_base, c_p, thr=2)
                        assert d_p == 0, "%s.%s: M2 FAIL passive track point x=%.1f had %d diff px" % (tag, phase_tag, plx, d_p)

                    # 2. Active 16x16 thumb center -> slider_bar_hover visible + thumb_hover sprite + 0 diff outside thumb bbox!
                    tcx, tcy = tx_g + tw * 0.5, ty_g + th * 0.5
                    hl.session.move_mouse(*hl.logical_to_phys(tcx, tcy))
                    hl.step_frames(1)
                    hb = hl.node_by_path(sl_path_cur + "/slider_bar_hover")
                    assert hb is not None and _is_effectively_visible(hb), (
                        "%s.%s: M2 FAIL thumb center (%.1f, %.1f) did not show slider_bar_hover!" % (tag, phase_tag, tcx, tcy)
                    )
                    ht = hl.node_by_path(sl_path_cur + "/slider_bar_hover/ore_vis_thumb_hover")
                    ht_tex = str((ht or {}).get("texture") or "")
                    assert "thumb_hover" in ht_tex, "%s.%s: expected thumb_hover sprite, got %r" % (tag, phase_tag, ht_tex)
                    f_h = hl.session.render_rgba_fast(draw_placeholders=False, force_full=True)
                    thumb_diff = _diff_pixel_count(
                        _crop_rgba_bytes(f_base, int(tx_g * s_px), int(ty_g * s_px), int((tx_g + tw) * s_px), int((ty_g + th) * s_px)),
                        _crop_rgba_bytes(f_h, int(tx_g * s_px), int(ty_g * s_px), int((tx_g + tw) * s_px), int((ty_g + th) * s_px)),
                        thr=2,
                    )
                    assert thumb_diff > 0, "%s.%s: thumb hover did not change thumb pixels!" % (tag, phase_tag)
                    # Check track/progress strictly outside thumb bbox [tx_g - 1, tx_g + 17] has 0 pixel diff!
                    if tx_g - 1.0 > sgx + 1.0:
                        d_left = _diff_pixel_count(
                            _crop_rgba_bytes(f_base, int(sgx * s_px), int(sgy * s_px), int((tx_g - 1.0) * s_px), int((sgy + sgh) * s_px)),
                            _crop_rgba_bytes(f_h, int(sgx * s_px), int(sgy * s_px), int((tx_g - 1.0) * s_px), int((sgy + sgh) * s_px)),
                            thr=2,
                        )
                        assert d_left == 0, "%s.%s: M2 FAIL left track outside thumb changed %d px on thumb hover!" % (tag, phase_tag, d_left)
                    if tx_g + tw + 1.0 < sgx + sgw - 1.0:
                        d_right = _diff_pixel_count(
                            _crop_rgba_bytes(f_base, int((tx_g + tw + 1.0) * s_px), int(sgy * s_px), int((sgx + sgw) * s_px), int((sgy + sgh) * s_px)),
                            _crop_rgba_bytes(f_h, int((tx_g + tw + 1.0) * s_px), int(sgy * s_px), int((sgx + sgw) * s_px), int((sgy + sgh) * s_px)),
                            thr=2,
                        )
                        assert d_right == 0, "%s.%s: M2 FAIL right track outside thumb changed %d px on thumb hover!" % (tag, phase_tag, d_right)
                    _park(hl)
                    return (tcx, tcy, tx_g, thumb_diff)

                old_cx, old_cy, old_tx, td0 = _check_active_vs_passive("before_move")

                # Click track to move thumb to a new distant value -> settle -> old thumb pos MUST now be passive, new thumb active!
                hl.click_phys(*_slider_norm_phys(hl, hl.node_by_path(sl_path_cur), move_to_norm), settle_frames=24)
                _park(hl)
                ts_new = hl.node_by_path(sl_path_cur + "/ore_thumb_sensor")
                ntx, nty, ntw, nth = _node_rect_logical(ts_new)
                assert abs(ntx - old_tx) >= 24.0, "%s: thumb did not move far enough (%.1f -> %.1f)" % (tag, old_tx, ntx)
                f_after_base = hl.session.render_rgba_fast(draw_placeholders=False, force_full=True)
                c_after_base = _crop_rgba_bytes(
                    f_after_base, int(sgx * s_px), int(sgy * s_px), int((sgx + sgw) * s_px), int((sgy + sgh) * s_px)
                )
                # Hover OLD thumb center -> MUST be passive (0 hover, 0 diff!)
                hl.session.move_mouse(*hl.logical_to_phys(old_cx, old_cy))
                hl.step_frames(1)
                hb_old = hl.node_by_path(sl_path_cur + "/slider_bar_hover")
                assert hb_old is None or (not _is_effectively_visible(hb_old)), (
                    "%s: M2 FAIL OLD thumb pos (%.1f, %.1f) still hovered after moving thumb to x=%.1f!" % (tag, old_cx, old_cy, ntx)
                )
                f_old_hov = hl.session.render_rgba_fast(draw_placeholders=False, force_full=True)
                c_old_hov = _crop_rgba_bytes(
                    f_old_hov, int(sgx * s_px), int(sgy * s_px), int((sgx + sgw) * s_px), int((sgy + sgh) * s_px)
                )
                assert _diff_pixel_count(c_after_base, c_old_hov, thr=2) == 0, (
                    "%s: M2 FAIL hovering OLD thumb pos caused pixel diff after move!" % tag
                )
                _ncx, _ncy, _ntx2, td1 = _check_active_vs_passive("after_move")
                return {"before_thumb_diff": td0, "after_thumb_diff": td1}

            m2_meta["cont"] = _verify_slider_partition(c_path, 0.85, "m2_ore_slider")
            m2_meta["step"] = _verify_slider_partition(s_step["path"], 0.33, "m2_ore_step_slider")

        # Disabled slider
        dtx, dty = _slider_norm_phys(hl, s_dis, 0.8)
        del vals[:]
        hl.clear_sounds()
        hl.click_phys(dtx, dty, settle_frames=4)
        assert not [v for k, v in vals if k == "d"] and len(hl.sounds(clear=True)) == 0
        assert_visual_native_parity(hl, "fsm3_%s_end" % mode)
    finally:
        layout_mod.layout_tree = orig_lt
        set_animations_enabled(True)

    return {
        "mode": mode,
        "track_click_zero_rewind": True,
        "hold_150ms_zero_rewind": True,
        "drag_pc_0ms_or_touch_300ms": True,
        "mid_anim_interrupt_ok": True,
        "step_and_disabled_ok": True,
        "dynamic_readout_text_ok": True,
        "m2_subregion_partition": m2_meta if m2_meta else "touch_no_hover",
    }


# ---------------------------------------------------------------------------
# FSM 4: Selection & Dropdown (Radio, Checkbox, SegmentedControl, Dropdown open/pick/Esc)
# ---------------------------------------------------------------------------

def _fsm_selection_dropdown(hl, mode="pc"):
    pr = hl.pyreact
    from oreui.components.inputs import OreDropdown
    from oreui.components.selection import OreCheckbox, OreRadio, OreSegmentedControl
    from oreui.core._portal import OrePortalHost, use_navigation_stack

    log = []

    @pr.Component
    def _SelBoard():
        use_navigation_stack(allow_navigator_pop=False)
        cb, set_cb = pr.use_state(False)
        rad, set_rad = pr.use_state("a")
        seg, set_seg = pr.use_state("s1")
        dd, set_dd = pr.use_state("o1")
        return pr.Panel(
            style=pr.Style(width="100%", height="100%", padding=12.0, flexDirection=pr.FlexDirection.column, gap=8.0),
            children=[
                _wrap("cb_1", OreCheckbox(label="勾选测试", checked=cb, onChange=lambda v: (log.append(("cb", v)), set_cb(v)))),
                pr.Panel(
                    style=pr.Style(flexDirection=pr.FlexDirection.row, gap=12.0),
                    children=[
                        _wrap("rad_a", OreRadio(label="甲", selected=(rad == "a"), onSelect=lambda: (log.append(("rad", "a")), set_rad("a")))),
                        _wrap("rad_b", OreRadio(label="乙", selected=(rad == "b"), onSelect=lambda: (log.append(("rad", "b")), set_rad("b")))),
                    ],
                ),
                pr.Panel(
                    key="seg_1", style=pr.Style(width="100%"),
                    children=OreSegmentedControl(
                        options=[("项1", "s1"), ("项2", "s2"), ("项3", "s3")],
                        value=seg,
                        onChange=lambda v: (log.append(("seg", v)), set_seg(v)),
                    ),
                ),
                pr.Panel(
                    key="dd_1", style=pr.Style(width="100%"),
                    children=OreDropdown(
                        menuTitle="选择项",
                        options=[("选项一", "o1"), ("选项二", "o2"), ("选项三", "o3")],
                        value=dd,
                        onChange=lambda v: (log.append(("dd", v)), set_dd(v)),
                    ),
                ),
                OrePortalHost(),
            ],
        )

    _mount(hl, _SelBoard())

    cb_btn = _find_by_key(hl, "cb_1", node_type="button")
    cx, cy = hl.node_center_phys(cb_btn)
    c0 = _node_crop(hl, cb_btn)
    hl.click_phys(cx, cy, settle_frames=4)
    _park(hl)
    assert ("cb", True) in log
    assert _diff_pixel_count(c0, _node_crop(hl, _find_by_key(hl, "cb_1", node_type="button"))) > 0

    rb = _find_by_key(hl, "rad_b", node_type="button")
    hl.click_phys(*hl.node_center_phys(rb), settle_frames=4)
    assert ("rad", "b") in log

    seg_btns = hl.find_nodes(lambda n: n.get("type") == "button" and _is_effectively_visible(n) and "seg_1__" in (n.get("path") or ""))
    seg_btns.sort(key=lambda n: _node_rect_logical(n)[0])
    assert len(seg_btns) == 3
    hl.clear_sounds()
    hl.click_phys(*hl.node_center_phys(seg_btns[1]), settle_frames=4)
    assert ("seg", "s2") in log and len(hl.sounds(clear=True)) == 1
    hl.click_phys(*hl.node_center_phys(seg_btns[1]), settle_frames=4)
    assert len(hl.sounds(clear=True)) == 0, "Re-clicking selected segment must be silent"

    dd_trig = _find_by_key(hl, "dd_1", node_type="button")
    hl.click_phys(*hl.node_center_phys(dd_trig), settle_frames=4)
    opt1 = hl.find_nodes(lambda n: n.get("type") == "button" and _is_effectively_visible(n) and "dd_opt_1__" in (n.get("path") or ""))
    assert opt1, "Dropdown failed to open"
    hl.click_phys(*hl.node_center_phys(opt1[0]), settle_frames=4)
    assert ("dd", "o2") in log
    assert not hl.find_nodes(lambda n: _is_effectively_visible(n) and "dd_opt_1__" in (n.get("path") or ""))

    hl.click_phys(*hl.node_center_phys(_find_by_key(hl, "dd_1", node_type="button")), settle_frames=4)
    hl.session.key_press(27, True)
    hl.session.key_press(27, False)
    hl.step_frames(4)
    assert not hl.find_nodes(lambda n: _is_effectively_visible(n) and "dd_opt_0__" in (n.get("path") or ""))
    assert_visual_native_parity(hl, "fsm4_%s_end" % mode)
    return {"mode": mode, "checkbox_radio_seg_dd_ok": True}


# ---------------------------------------------------------------------------
# FSM 5 (M3): Full Three-Layer OreTextField / OreSearchBar / OreTextArea Interactive FSM
# ---------------------------------------------------------------------------

def _find_input_sensor(hl, key_sub):
    hits = hl.find_nodes(
        lambda n: n.get("type") == "button"
        and _is_effectively_visible(n)
        and (key_sub + "__") in (n.get("path") or "")
        and (n.get("path") or "").endswith("/ore_input_sensor")
    )
    hits.sort(key=lambda n: len(n.get("path") or ""))
    return hits[0] if hits else None


def _fsm_inputs(hl, mode="pc"):
    pr = hl.pyreact
    from oreui.components.button import OreButton
    from oreui.components.inputs import OreSearchBar, OreTextArea, OreTextField

    vals = {"t": "", "s": "红石", "ro": "只读", "ta": ""}
    ext_clicks = []

    @pr.Component
    def _InputBoard():
        t, set_t = pr.use_state("")
        s, set_s = pr.use_state("红石")
        ta, set_ta = pr.use_state("")
        return pr.Panel(
            style=pr.Style(width="100%", height="100%", padding=8.0, flexDirection=pr.FlexDirection.column, gap=5.0),
            children=[
                pr.Panel(
                    key="tf_1", style=pr.Style(width="100%"),
                    children=OreTextField(
                        label="名称", value=t, maxLength=8,
                        onChange=lambda v: (vals.__setitem__("t", v), set_t(v)),
                    ),
                ),
                pr.Panel(
                    style=pr.Style(width="100%", flexDirection=pr.FlexDirection.row, alignItems=pr.AlignItems.flex_end, gap=6.0),
                    children=[
                        pr.Panel(
                            key="tf_ro", style=pr.Style(flexGrow=1, flexShrink=1, flexBasis=0),
                            children=OreTextField(label="只读", value="只读", readOnly=True, onChange=lambda v: vals.__setitem__("ro", v)),
                        ),
                        _wrap("ext_btn", OreButton(label="外部按钮", role="secondary", onClick=lambda: ext_clicks.append("ext"))),
                    ],
                ),
                pr.Panel(
                    key="sb_1", style=pr.Style(width="100%"),
                    children=OreSearchBar(
                        value=s, placeholder="搜索...", showIcon=True,
                        onChange=lambda v: (vals.__setitem__("s", v), set_s(v)),
                    ),
                ),
                pr.Panel(
                    key="ta_1", style=pr.Style(width="100%"),
                    children=OreTextArea(
                        label="多行", value=ta, height=40.0, role="neutral90",
                        onChange=lambda v: (vals.__setitem__("ta", v), set_ta(v)),
                    ),
                ),
            ],
        )

    _mount(hl, _InputBoard())
    host = hl.pyreact.host._ACTIVE_HOST[0]
    if host is None and hl.pyreact.navigator.top is not None:
        host = hl.pyreact.navigator.top._host

    def _type_chars(seq):
        for ch in seq:
            code = ord(ch) if ord(ch) < 128 else 0
            hl.session.key_press(code, True, text=ch)
            hl.session.key_press(code, False)
            hl.step_frames(1)

    def _tap_vk(vk, text=None):
        if text is not None:
            hl.session.key_press(vk, True, text=text)
        else:
            hl.session.key_press(vk, True)
        hl.session.key_press(vk, False)
        hl.step_frames(1)

    # 1. Click tf_1's ore_input_sensor -> focused border, #6cc349 caret, ore_native_receiver visible & selected, NativeOreFieldText visible!
    sensor1 = _find_input_sensor(hl, "tf_1")
    assert sensor1 is not None, "Missing tf_1 ore_input_sensor!"
    tf_owner = sensor1["path"].rsplit("/ore_input_sensor", 1)[0]
    recv_pre = hl.node_by_path(tf_owner + "/ore_native_receiver")
    assert recv_pre is not None and (not _is_effectively_visible(recv_pre)), "ore_native_receiver must stay hidden while idle!"

    hl.click_phys(*hl.node_center_phys(sensor1), settle_frames=2)
    foc_n = hl.node_by_path(tf_owner + "/focused")
    caret_n = hl.node_by_path(tf_owner + "/centering_panel/clipper_panel/caret")
    recv_n = hl.node_by_path(tf_owner + "/ore_native_receiver")
    txt_layer_n = hl.node_by_path(tf_owner + "/centering_panel/clipper_panel/text_layer")
    # Official Bedrock 1.26.71 BaseTextField (`vg`): clicking to edit shows NO white ring
    # (`--baseTextFieldFocusedBorderImageSource = baseTextField_default`), only the thin tall #6cc349 caret!
    assert foc_n is not None and (not _is_effectively_visible(foc_n)), "tf_1 white focus ring must stay hidden during mouse-click edit!"
    assert caret_n is not None and _is_effectively_visible(caret_n), "tf_1 #6cc349 caret not visible on click!"
    # Verify actual rendered RGBA pixel + official thin (1 phys px) & tall (14 logical px) caret geometry!
    fr_car = hl.session.render_rgba_fast(draw_placeholders=False, force_full=True)
    cgx, cgy, cgw, cgh = _node_rect_logical(caret_n)
    sc_f = float(hl.gui_scale)
    assert abs(cgw * sc_f - 1.0) <= 0.15, "tf_1 caret width expected ~1 physical px, got %.2f phys px (%.3f logical)" % (cgw * sc_f, cgw)
    assert cgh >= 13.5, "tf_1 single-line caret height expected ~14.0 logical px (full line-height), got %.2f" % cgh
    cpx = min(int(fr_car["width"]) - 1, max(0, int((cgx + cgw * 0.5) * sc_f)))
    cpy = min(int(fr_car["height"]) - 1, max(0, int((cgy + cgh * 0.5) * sc_f)))
    coff = (cpy * int(fr_car["width"]) + cpx) * 4
    c_rgb = (ord(fr_car["rgba"][coff]), ord(fr_car["rgba"][coff + 1]), ord(fr_car["rgba"][coff + 2]))
    assert abs(c_rgb[0] - 108) <= 4 and abs(c_rgb[1] - 195) <= 4 and abs(c_rgb[2] - 73) <= 4, (
        "tf_1 rendered caret pixel expected #6cc349 (108,195,73), got %r at (%d,%d)" % (c_rgb, cpx, cpy)
    )
    assert recv_n is not None and _is_effectively_visible(recv_n), "tf_1 ore_native_receiver not visible when focused!"
    assert getattr(host, "_ore_focused_input_path", None) == tf_owner, "tf_1 not registered as active focused input!"
    assert txt_layer_n is not None and _is_effectively_visible(txt_layer_n), "NativeOreFieldText text_layer hidden on focus (font swap regression)!"

    # 2. Type "测试ABC" via key_press -> vals["t"] == "测试ABC" & NativeOreFieldText still visible!
    _type_chars(("测", "试", "A", "B", "C"))
    assert vals["t"] == "测试ABC", "Expected '测试ABC', got %r" % (vals["t"],)
    assert _find_ore_text(hl, text="测试ABC"), "NativeOreFieldText did not render live typed '测试ABC' while focused!"
    assert_visual_native_parity(hl, "fsm5_%s_focused_typed" % mode)

    # 2b. Ctrl+A selection highlight -> renders official Cohtml opaque #458FF9 (69,143,249) and hides caret!
    hl.session.key_press(17, True)   # Ctrl down
    hl.session.key_press(65, True)   # A down
    hl.session.key_press(65, False)
    hl.session.key_press(17, False)
    hl.step_frames(2)
    assert not _is_effectively_visible(hl.node_by_path(tf_owner + "/centering_panel/clipper_panel/caret")), (
        "Caret must hide while text is selected!"
    )
    sel_n = hl.node_by_path(tf_owner + "/centering_panel/clipper_panel/selection_layer/sel0")
    assert sel_n is not None and _is_effectively_visible(sel_n), "Ctrl+A selection rect sel0 not visible!"
    sgx, sgy, sgw, sgh = _node_rect_logical(sel_n)
    assert sgw > 15.0 and sgh >= 13.5, "Selection rect geometry unexpected: %r" % ((sgx, sgy, sgw, sgh),)
    fr_sel = hl.session.render_rgba_fast(draw_placeholders=False, force_full=True)
    # Sample top band of selection rect (above glyph ink) -> exact Cohtml #458FF9 (69, 143, 249)
    spx = min(int(fr_sel["width"]) - 1, max(0, int((sgx + 4.0) * sc_f)))
    spy = min(int(fr_sel["height"]) - 1, max(0, int((sgy + 1.5) * sc_f)))
    soff = (spy * int(fr_sel["width"]) + spx) * 4
    s_rgb = (ord(fr_sel["rgba"][soff]), ord(fr_sel["rgba"][soff + 1]), ord(fr_sel["rgba"][soff + 2]))
    assert abs(s_rgb[0] - 69) <= 4 and abs(s_rgb[1] - 143) <= 4 and abs(s_rgb[2] - 249) <= 4, (
        "Selection highlight pixel expected official Cohtml #458FF9 (69,143,249), got %r at (%d,%d)" % (s_rgb, spx, spy)
    )
    _tap_vk(39)  # ArrowRight collapses selection to end and restores caret
    assert _is_effectively_visible(hl.node_by_path(tf_owner + "/centering_panel/clipper_panel/caret")), (
        "Caret did not restore after collapsing selection!"
    )

    # 3. ArrowLeft (VK 37) x3 + insert "X" -> "测试XABC", then Backspace -> "测试ABC"!
    for _ in range(3):
        _tap_vk(37)
    _type_chars(("X",))
    assert vals["t"] == "测试XABC", "ArrowLeft mid-text insert expected '测试XABC', got %r" % (vals["t"],)
    _tap_vk(8, text="\b")
    assert vals["t"] == "测试ABC", "Backspace after mid-text insert expected '测试ABC', got %r" % (vals["t"],)

    # 4. Direct mid-text click inside clipper_panel (near left edge, between "测" and "试") + type "Z" -> inserts before "ABC"!
    clip_n = hl.node_by_path(tf_owner + "/centering_panel/clipper_panel")
    assert clip_n is not None
    cl_x, cl_y, _cl_w, cl_h = _node_rect_logical(clip_n)
    hl.step_frames(24)  # exceed _DBLCLICK_WINDOW cleanly
    hl.click_phys(*hl.logical_to_phys(cl_x + 9.0, cl_y + cl_h * 0.5), settle_frames=2)
    _type_chars(("Z",))
    assert "Z" in vals["t"] and "ABC" in vals["t"] and vals["t"].index("Z") < vals["t"].index("ABC"), (
        "Mid-text click did not place caret before 'ABC': got %r" % (vals["t"],)
    )
    _tap_vk(8, text="\b")
    assert vals["t"] == "测试ABC", "Backspace after mid-text click expected '测试ABC', got %r" % (vals["t"],)

    # 5. maxLength=8 overflow -> ui.reject sound emitted & text stays clamped at <= 8 codepoints!
    _tap_vk(35)  # End
    _type_chars(("1", "2", "3"))
    assert vals["t"] == "测试ABC123" and len(vals["t"]) == 8, "Expected 8-char '测试ABC123', got %r" % (vals["t"],)
    hl.clear_sounds()
    _type_chars(("9",))
    rej_snds = hl.sounds(clear=True)
    assert any("reject" in str(s.get("sound_name") or "") for s in rej_snds), (
        "maxLength=8 overflow did not emit ui.reject sound! got %r" % (rej_snds,)
    )
    assert vals["t"] == "测试ABC123" and len(vals["t"]) <= 8, "maxLength=8 overflow was not clamped: %r" % (vals["t"],)

    # 6. 1-click external button while tf_1 is focused -> immediate blur AND external button fires on SAME click!
    assert getattr(host, "_ore_focused_input_path", None) == tf_owner, "tf_1 unexpectedly blurred before ext click"
    assert not _is_effectively_visible(hl.node_by_path(tf_owner + "/focused")), "tf_1 white focus ring leaked during edit!"
    del ext_clicks[:]
    ext_btn = _find_by_key(hl, "ext_btn", node_type="button")
    assert ext_btn is not None
    hl.click_phys(*hl.node_center_phys(ext_btn), settle_frames=2)
    assert ext_clicks == ["ext"], "External button did not fire on the SAME click while tf_1 was focused! got %r" % (ext_clicks,)
    assert getattr(host, "_ore_focused_input_path", None) is None, "1-click external button failed to clear focused input!"
    assert not _is_effectively_visible(hl.node_by_path(tf_owner + "/focused")), "1-click external button failed to keep tf_1 white ring hidden!"
    assert not _is_effectively_visible(hl.node_by_path(tf_owner + "/centering_panel/clipper_panel/caret")), "1-click external button failed to hide tf_1 caret!"
    assert not _is_effectively_visible(hl.node_by_path(tf_owner + "/ore_native_receiver")), "1-click external button failed to hide ore_native_receiver!"
    dyn_meta = _assert_dynamic_text_geometry(hl, ["名称", "测试ABC123", "只读"], label="fsm5_inputs_cjk_ascii")

    # 7. OreSearchBar clear 'x' button clears "红石" -> "" cleanly, hides 'x', restores magnifying glass
    #    on idle empty state, and hides magnifying glass + restores padLeft=7 on focus; readOnly tf_ro stays isolated!
    ro_ebs = hl.find_nodes(lambda n: n.get("type") == "edit_box" and "tf_ro__" in (n.get("path") or ""))
    assert len(ro_ebs) == 0, "ReadOnly OreTextField wrongly mounted an edit_box!"
    sb_sensor = _find_input_sensor(hl, "sb_1")
    assert sb_sensor is not None, "Missing sb_1 ore_input_sensor!"
    sb_owner = sb_sensor["path"].rsplit("/ore_input_sensor", 1)[0]
    sb_icons = hl.find_nodes(lambda n: "sb_search_icon__" in (n.get("path") or "") and n.get("type") == "image")
    assert sb_icons and (not _is_effectively_visible(sb_icons[0])), "Magnifying glass must be hidden while search text is non-empty!"
    clr_btns = hl.find_nodes(
        lambda n: n.get("type") == "button"
        and _is_effectively_visible(n)
        and "sb_1__" in (n.get("path") or "")
        and (not (n.get("path") or "").endswith("/ore_input_sensor"))
    )
    assert clr_btns, "Missing OreSearchBar clear button inside sb_1__"
    hl.click_phys(*hl.node_center_phys(clr_btns[0]), settle_frames=4)
    assert vals["s"] == "" and vals["ro"] == "只读", "SearchBar clear failed: vals=%r" % (vals,)
    clr_after = hl.find_nodes(
        lambda n: n.get("type") == "button"
        and _is_effectively_visible(n)
        and "sb_1__" in (n.get("path") or "")
        and (not (n.get("path") or "").endswith("/ore_input_sensor"))
    )
    assert len(clr_after) == 0, "OreSearchBar clear button must hide when empty!"
    sb_icon_idle = hl.node_by_path(sb_icons[0]["path"])
    assert sb_icon_idle is not None and _is_effectively_visible(sb_icon_idle), "Magnifying glass must reappear when empty & idle!"
    sb_clip_idle = hl.node_by_path(sb_owner + "/centering_panel/clipper_panel")
    sb_box = _node_rect_logical(hl.node_by_path(sb_owner))
    assert abs((_node_rect_logical(sb_clip_idle)[0] - sb_box[0]) - 23.0) <= 0.6, "Empty idle SearchBar padLeft expected 23.0"
    # Clicking empty SearchBar to edit must hide magnifying glass & restore padLeft=7.0!
    hl.click_phys(*hl.node_center_phys(sb_sensor), settle_frames=2)
    sb_icon_edit = hl.node_by_path(sb_icons[0]["path"])
    assert sb_icon_edit is not None and (not _is_effectively_visible(sb_icon_edit)), "Magnifying glass must hide when editing!"
    sb_clip_edit = hl.node_by_path(sb_owner + "/centering_panel/clipper_panel")
    assert abs((_node_rect_logical(sb_clip_edit)[0] - sb_box[0]) - 7.0) <= 0.6, "Focused SearchBar padLeft expected 7.0"

    # 8. OreTextArea (role='neutral90') multiline input: check recessed #242425 fill & 8px line-height caret!
    ta_sensor = _find_input_sensor(hl, "ta_1")
    assert ta_sensor is not None, "Missing ta_1 ore_input_sensor!"
    ta_owner = ta_sensor["path"].rsplit("/ore_input_sensor", 1)[0]
    hl.click_phys(*hl.node_center_phys(ta_sensor), settle_frames=2)
    assert not _is_effectively_visible(hl.node_by_path(ta_owner + "/focused")), "ta_1 white focus ring must stay hidden during mouse-click edit!"
    ta_car = hl.node_by_path(ta_owner + "/centering_panel/clipper_panel/caret")
    assert ta_car is not None and _is_effectively_visible(ta_car), "ta_1 caret not visible!"
    _tcx, _tcy, _tcw, tch = _node_rect_logical(ta_car)
    assert abs(tch - 8.0) <= 0.25, "OreTextArea caret height expected official 8.0px (line-height: 100%%), got %.2f" % tch
    ta_box = _node_rect_logical(hl.node_by_path(ta_owner))
    fr_ta = hl.session.render_rgba_fast(draw_placeholders=False, force_full=True)
    tpx = min(int(fr_ta["width"]) - 1, max(0, int((ta_box[0] + ta_box[2] - 12.0) * sc_f)))
    tpy = min(int(fr_ta["height"]) - 1, max(0, int((ta_box[1] + ta_box[3] * 0.5) * sc_f)))
    toff = (tpy * int(fr_ta["width"]) + tpx) * 4
    ta_rgb = (ord(fr_ta["rgba"][toff]), ord(fr_ta["rgba"][toff + 1]), ord(fr_ta["rgba"][toff + 2]))
    assert abs(ta_rgb[0] - 36) <= 3 and abs(ta_rgb[1] - 36) <= 3 and abs(ta_rgb[2] - 37) <= 3, (
        "neutral90 OreTextArea fill expected #242425 (36,36,37), got %r" % (ta_rgb,)
    )
    assert getattr(host, "_ore_focused_input_path", None) == ta_owner, "ta_1 not focused!"
    _type_chars(("行", "1"))
    _tap_vk(13, text="\n")
    _type_chars(("行", "2"))
    assert vals["ta"] == "行1\n行2", "OreTextArea multiline expected '行1\\n行2', got %r" % (vals["ta"],)
    _tap_vk(38)  # ArrowUp
    _type_chars(("!",))
    ta_lines = vals["ta"].split("\n")
    assert len(ta_lines) == 2 and "!" in ta_lines[0] and ta_lines[0] != "行1" and ta_lines[1] == "行2", (
        "OreTextArea ArrowUp + '!' did not modify line 1 cleanly: %r" % (vals["ta"],)
    )
    # Blur ta_1 via external button click
    hl.click_phys(*hl.node_center_phys(_find_by_key(hl, "ext_btn", node_type="button")), settle_frames=2)
    assert getattr(host, "_ore_focused_input_path", None) is None, "ta_1 did not blur on external button click!"
    assert not _is_effectively_visible(hl.node_by_path(ta_owner + "/centering_panel/clipper_panel/caret")), "ta_1 caret stayed visible after blur!"
    assert_visual_native_parity(hl, "fsm5_%s_end" % mode)
    return {
        "mode": mode,
        "typed": vals["t"],
        "mid_click_and_arrow_ok": True,
        "max_len_reject_ok": True,
        "one_click_blur_ok": True,
        "search_cleared": True,
        "textarea_multiline": vals["ta"],
        "dynamic_text_ok": True,
        "typed_w": dyn_meta["测试ABC123"]["w"],
    }


# ---------------------------------------------------------------------------
# FSM 6: Scrollbar (PC permanent vs Touch 0s-show/2s-fade), Accordion, Modal/Drawer Shields
# ---------------------------------------------------------------------------

def _fsm_containers_and_overlays(hl, mode="pc"):
    pr = hl.pyreact
    is_touch = (mode == "touch")
    from oreui.components.button import OreButton
    from oreui.components.containers import OreAccordion
    from oreui.components.overlays import OreDrawer, OreModal, OreTooltip
    from oreui.core._scroll import OreScrollContainer

    bg_log = []

    @pr.Component
    def _OverlayBoard():
        mode_s, set_mode = pr.use_state("none")
        return pr.Panel(
            style=pr.Style(width="100%", height="100%", padding=12.0, flexDirection=pr.FlexDirection.column, gap=6.0),
            children=[
                _wrap("bg_target", OreButton(label="底层按钮", role="primary", onClick=lambda: bg_log.append("bg_click"))),
                _wrap("open_modal", OreButton(label="开弹窗", role="secondary", onClick=lambda: set_mode("modal"))),
                _wrap("open_drawer", OreButton(label="开抽屉", role="secondary", onClick=lambda: set_mode("drawer"))),
                pr.Panel(key="acc_1", style=pr.Style(width="100%"), children=OreAccordion(title="折叠项", count=1, children=OreButton(label="内部按钮", onClick=lambda: None))),
                pr.Panel(
                    key="scroll_probe",
                    style=pr.Style(width="100%", height=80.0, flexShrink=0),
                    children=OreScrollContainer(
                        showScrollbar=True,
                        style=pr.Style(width="100%", height="100%", flexGrow=0, flexShrink=1),
                        children=[pr.Panel(key="sp_row_%d" % i, style=pr.Style(width="100%", height=30.0)) for i in range(10)],
                    ),
                ),
                OreTooltip(text="提示内容", visible=True),
                OreModal(open=(mode_s == "modal"), title="测试弹窗", onClose=lambda: set_mode("none"), children=OreButton(label="弹窗内", onClick=lambda: None)),
                OreDrawer(open=(mode_s == "drawer"), title="测试抽屉", onClose=lambda: set_mode("none"), children=OreButton(label="抽屉内", onClick=lambda: None)),
            ],
        )

    _mount(hl, _OverlayBoard())

    # 1. PC vs Touch Scrollbar verification!
    scroll_meta = {}
    if not is_touch:
        tracks = hl.find_nodes(lambda n: "scroll_probe__" in (n.get("path") or "") and n.get("path", "").endswith("/bar_and_track") and _is_effectively_visible(n))
        touch_bars = hl.find_nodes(lambda n: "ore_touch_scrollbar__" in (n.get("path") or ""))
        assert len(tracks) >= 1, "PC mode missing permanent 3D bar_and_track!"
        assert len(touch_bars) == 0, "PC mode should not mount ore_touch_scrollbar!"
        scroll_meta = {"pc_permanent_scrollbar": True}
    else:
        touch_bars = hl.find_nodes(lambda n: "ore_touch_scrollbar__" in (n.get("path") or ""))
        assert len(touch_bars) == 1, "Touch mode missing ore_touch_scrollbar!"
        tb_path = touch_bars[0]["path"]
        a_rest = _ctrl_alpha(hl, tb_path)
        assert a_rest is not None and a_rest <= 0.02, "Touch scrollbar must be invisible at rest, got alpha=%.3f" % (a_rest or -1.0)
        # Scroll programmatically to trigger 0s show -> alpha=0.9, then wait 2.1s -> fade to 0.0!
        svs = hl.find_nodes(lambda n: n.get("type") == "scroll_view" and "scroll_probe__" in (n.get("path") or ""))
        assert svs, "Missing touch scroll_view"
        sv_ctrl = hl.session.context.get_top_screen().GetBaseUIControl(svs[0]["path"]).asScrollView()
        sv_ctrl.SetScrollViewPos(60.0)
        hl.step_frames(2)
        a_shown = _ctrl_alpha(hl, tb_path)
        assert a_shown >= 0.85, "Touch scrollbar did not snap to alpha=0.9 on scroll, got %.3f" % a_shown
        hl.step_frames(60)  # ~1.0s -> mid-fade
        a_mid = _ctrl_alpha(hl, tb_path)
        assert 0.05 < a_mid < 0.85, "Touch scrollbar did not fade smoothly mid-2s, got %.3f" % a_mid
        hl.step_frames(75)  # > 2.2s -> faded out
        a_end = _ctrl_alpha(hl, tb_path)
        assert a_end <= 0.02, "Touch scrollbar did not fade back to 0.0, got %.3f" % a_end
        scroll_meta = {"touch_alpha_rest": round(a_rest, 2), "touch_alpha_shown": round(a_shown, 2), "touch_alpha_mid": round(a_mid, 2), "touch_alpha_end": round(a_end, 2)}

    # 2. Accordion expand + mid-animation reverse click
    acc_btn = hl.find_nodes(lambda n: n.get("type") == "button" and _is_effectively_visible(n) and "acc_1__" in (n.get("path") or ""))
    ax, ay = hl.node_center_phys(acc_btn[0])
    hl.click_phys(ax, ay, settle_frames=4)
    hl.click_phys(ax, ay, settle_frames=16)

    # 3. Modal & Drawer occlusion shields (hover + click)
    bg_btn = _find_by_key(hl, "bg_target", node_type="button")
    bx, by = hl.node_center_phys(bg_btn)
    hl.click_phys(*hl.node_center_phys(_find_by_key(hl, "open_modal", node_type="button")), settle_frames=4)
    _park(hl)
    del bg_log[:]
    hl.clear_sounds()
    c_under_before = _node_crop(hl, bg_btn)
    hl.session.move_mouse(bx, by)
    hl.step_frames(2)
    assert _diff_pixel_count(c_under_before, _node_crop(hl, bg_btn)) == 0, "Modal scrim leaked HOVER!"
    hl.session.mouse_down(bx, by, button=0)
    hl.session.mouse_up(bx, by, button=0)
    hl.step_frames(4)
    assert bg_log == [], "Modal scrim leaked CLICK!"
    hl.session.key_press(27, True)
    hl.session.key_press(27, False)
    hl.step_frames(4)

    hl.click_phys(*hl.node_center_phys(_find_by_key(hl, "open_drawer", node_type="button")), settle_frames=22)
    _park(hl)
    del bg_log[:]
    c_dr_before = _node_crop(hl, bg_btn)
    hl.session.move_mouse(bx, by)
    hl.step_frames(2)
    assert _diff_pixel_count(c_dr_before, _node_crop(hl, bg_btn)) == 0, "Drawer scrim leaked HOVER!"
    hl.click_phys(bx, by, settle_frames=22)
    assert bg_log == [], "Drawer scrim leaked CLICK!"
    assert_visual_native_parity(hl, "fsm6_%s_end" % mode)
    return dict({"mode": mode, "shields_ok": True}, **scroll_meta)


# ---------------------------------------------------------------------------
# FSM 7: Snackbar (Mojang 12px, [A,B,A] FIFO, Direct-Hit Passthrough, Cross-Screen,
#        acc-notif-duration 3s/10s/30s), OreToast, ScreenTransition & Anim Toggle
# ---------------------------------------------------------------------------

def _fsm_notifications_and_transitions(hl, mode="pc"):
    pr = hl.pyreact
    import pyreact.layout as layout_mod
    from oreui.components.button import OreButton
    from oreui.components.overlays import OreSnackbarHost, OreToastHost
    from oreui.core._notifications import (
        get_notification_duration_ms,
        queue_snackbar,
        queue_toast,
        reset_notification_queues,
        set_notification_duration_preset,
    )
    from oreui.core._transitions import OreScreenTransition
    from oreui.core.metrics import set_animations_enabled
    from oreui.templates.settings_screen import SettingsTemplate

    reset_notification_queues()
    set_notification_duration_preset(0)
    bg_clicks = []

    @pr.Component
    def _NotifBoard():
        page, set_page = pr.use_state("p1")
        return pr.Panel(
            style=pr.Style(width="100%", height="100%"),
            children=[
                OreScreenTransition(
                    activeKey=page,
                    mode="slide",
                    direction="forward" if page == "p2" else "back",
                    renderScreen=lambda k: pr.Panel(
                        style=pr.Style(width="100%", height="100%", padding=12.0, justifyContent=pr.JustifyContent.space_between),
                        children=[
                            _wrap("btn_go_" + k, OreButton(label="切页", onClick=lambda: set_page("p2" if k == "p1" else "p1"))),
                            # Full-width bottom button positioned directly behind snackbar rect for direct-hit passthrough test!
                            _wrap("btn_bottom_" + k, OreButton(label="底层直击按钮", onClick=lambda: bg_clicks.append("hit_" + k), style=pr.Style(width="100%", height=28.0))),
                        ],
                    ),
                ),
                OreSnackbarHost(),
                OreToastHost(),
            ],
        )

    _mount(hl, _NotifBoard())

    vp_w = float(hl.res["phys_width"]) / float(hl.gui_scale)
    vp_h = float(hl.res["phys_height"]) / float(hl.gui_scale)

    # 1. Queue [A, B, A] -> strict FIFO ordering + Mojang 12px geometry + DIRECT-HIT click pass-through!
    queue_snackbar("消息Alpha", duration_ms=250.0)
    queue_snackbar("消息Beta", duration_ms=250.0)
    queue_snackbar("消息Alpha", duration_ms=250.0)
    hl.step_frames(18)  # 300ms -> #1 ("消息Alpha") settled at bottom
    sb_nodes = hl.find_nodes(lambda n: "snackbar_anim_wrap__" in (n.get("path") or "") and _is_effectively_visible(n))
    assert sb_nodes, "Snackbar #1 did not mount"
    sb_x, sb_y, sb_w, sb_h = _node_rect_logical(sb_nodes[0])
    assert sb_y > (vp_h - 40.0), "Mojang snackbar must sit near bottom (12-15px margin), got y=%.1f (vp_h=%.1f)" % (sb_y, vp_h)
    assert 10.0 <= sb_h <= 16.0, "Mojang toast_screen.json snackbar height must be 12px (+2px shadow <=16), got %.1f" % sb_h

    # Direct-hit click right on the snackbar's OWN center pixel passes through to btn_bottom_p1!
    del bg_clicks[:]
    sb_cx, sb_cy = hl.logical_to_phys(sb_x + sb_w * 0.5, sb_y + sb_h * 0.5)
    hl.click_phys(sb_cx, sb_cy, settle_frames=2)
    assert bg_clicks == ["hit_p1"], "Direct click on snackbar rect did NOT pass through to underlying button! got %r" % (bg_clicks,)

    # Observe exact [A, B, A] FIFO sequence without deduplicating the 2nd A!
    seen_seq = []

    def _current_sb_text():
        hits = _find_ore_text(hl, path_contains="snackbar_anim_wrap__")
        return hits[0]["text"] if hits else ""

    t0_txt = _current_sb_text()
    if t0_txt:
        seen_seq.append(t0_txt)
    for _ in range(180):
        t = _current_sb_text()
        if t and (not seen_seq or seen_seq[-1] != t):
            seen_seq.append(t)
        hl.step_frames(1)
    assert seen_seq == ["消息Alpha", "消息Beta", "消息Alpha"], "Snackbar [A,B,A] FIFO violated! saw=%r" % (seen_seq,)
    assert not hl.find_nodes(lambda n: "snackbar_anim_wrap__" in (n.get("path") or "") and _is_effectively_visible(n)), "Snackbar queue did not empty!"

    # 2. System OreToast: top slide-in + random.toast + auto-dismiss
    hl.clear_sounds()
    queue_toast(title="成就解锁", subtitle="获取木头", duration_ms=300.0)
    hl.step_frames(38)
    assert hl.find_nodes(lambda n: "toast_anim_wrap__" in (n.get("path") or "") and _is_effectively_visible(n)), "OreToast did not mount"
    t_snds = [str(s.get("sound_name") or "") for s in hl.sounds(clear=True)]
    assert any("toast" in sn for sn in t_snds), "Missing random.toast sound: %r" % (t_snds,)
    hl.step_frames(90)
    assert not hl.find_nodes(lambda n: "toast_anim_wrap__" in (n.get("path") or "") and _is_effectively_visible(n)), "OreToast did not auto-dismiss!"

    # 3. OreScreenTransition 400ms zero-relayout + anim=False instant snap
    orig_lt = layout_mod.layout_tree
    lt_cnt = [0]

    def _cnt_lt(*a, **kw):
        lt_cnt[0] += 1
        return orig_lt(*a, **kw)

    layout_mod.layout_tree = _cnt_lt
    try:
        hl.click_phys(*hl.node_center_phys(_find_by_key(hl, "btn_go_p1", node_type="button")), settle_frames=1)
        lt_cnt[0] = 0
        xs = []
        for _ in range(18):
            hl.step_frames(1)
            en = hl.find_nodes(lambda n: "trans_enter_p2__" in (n.get("path") or ""))
            if en:
                xs.append(round(_node_rect_logical(en[0])[0], 1))
        mid_lt = lt_cnt[0]
        hl.step_frames(15)
        assert len(set(xs)) >= 6 and mid_lt == 0

        set_animations_enabled(False)
        hl.click_phys(*hl.node_center_phys(_find_by_key(hl, "btn_go_p2", node_type="button")), settle_frames=2)
        en_p1 = hl.find_nodes(lambda n: "trans_enter_p1__" in (n.get("path") or ""))
        assert en_p1 and abs(_node_rect_logical(en_p1[0])[0]) < 1.0
    finally:
        layout_mod.layout_tree = orig_lt
        set_animations_enabled(True)

    # 4. Cross-Screen Persistence + `acc-notif-duration` (3s / 10s / 30s) linkage on SettingsTemplate!
    set_notification_duration_preset(0)
    assert abs(get_notification_duration_ms() - 3000.0) < 1.0
    set_notification_duration_preset(1)
    assert abs(get_notification_duration_ms() - 10000.0) < 1.0
    set_notification_duration_preset(2)
    assert abs(get_notification_duration_ms() - 30000.0) < 1.0
    set_notification_duration_preset(0)

    _mount(hl, SettingsTemplate(initialCategory="accessibility", inGame=False))
    reset_notification_queues()
    queue_snackbar("跨页持久测试", duration_ms=1500.0)
    hl.step_frames(18)
    assert hl.find_nodes(lambda n: "snackbar_anim_wrap__" in (n.get("path") or "") and _is_effectively_visible(n)), "Snackbar missing on Settings Accessibility"

    # Switch Settings tab -> Video: snackbar MUST stay mounted & visible!
    def _find_sidebar_label(txt):
        hits = _find_ore_text(hl, text=txt, max_x=vp_w * 0.36)
        if not hits:
            # Scroll sidebar down on compact 480x270 viewport so lower tabs like 视频/音频 become visible
            lsvs = [n for n in hl.find_nodes(lambda x: x.get("type") == "scroll_view" and _is_effectively_visible(x)) if _node_rect_logical(n)[0] < vp_w * 0.25]
            if lsvs:
                sv = hl.session.context.get_top_screen().GetBaseUIControl(lsvs[0]["path"]).asScrollView()
                if hasattr(sv, "SetScrollViewPos"):
                    sv.SetScrollViewPos(60.0)
                    hl.step_frames(2)
            hits = _find_ore_text(hl, text=txt, max_x=vp_w * 0.36)
        return hits

    vid_lbls = _find_sidebar_label("视频")
    assert vid_lbls, "Missing 视频 sidebar tab"
    vx, vy = hl.logical_to_phys(vid_lbls[0]["x"] + vid_lbls[0]["w"] * 0.5, vid_lbls[0]["y"] + vid_lbls[0]["h"] * 0.5)
    hl.click_phys(vx, vy, settle_frames=4)
    assert hl.find_nodes(lambda n: "snackbar_anim_wrap__" in (n.get("path") or "") and _is_effectively_visible(n)), "Snackbar lost on tab switch!"

    # Open Gamma subpage: snackbar MUST STILL stay mounted & visible!
    cal_lbls = _find_ore_text(hl, text="校准", min_x=vp_w * 0.35)
    assert cal_lbls, "Missing 校准 button on Video tab"
    cx, cy = hl.logical_to_phys(cal_lbls[0]["x"] + cal_lbls[0]["w"] * 0.5, cal_lbls[0]["y"] + cal_lbls[0]["h"] * 0.5)
    hl.click_phys(cx, cy, settle_frames=4)
    assert hl.find_nodes(lambda n: "snackbar_anim_wrap__" in (n.get("path") or "") and _is_effectively_visible(n)), "Snackbar lost when opening Gamma subpage!"

    reset_notification_queues()
    assert_visual_native_parity(hl, "fsm7_%s_end" % mode)
    return {
        "mode": mode,
        "snackbar_h": round(sb_h, 1),
        "fifo_aba_ok": True,
        "direct_hit_passthrough": True,
        "cross_screen_persist": True,
        "notif_duration_presets_ok": True,
    }


# ---------------------------------------------------------------------------
# FSM 8: Newly Discovered Official Checkpoint A Animations
#        (First-Visit ScrollView 500ms Fade-In, Keybind Capture Chevrons, Invite Bounce)
# ---------------------------------------------------------------------------

def _fsm_checkpoint_a_official_anims(hl, mode="pc"):
    import pyreact.layout as layout_mod
    from oreui.templates.settings_screen import SettingsTemplate
    from oreui.templates.worlds_edit import EditWorldTemplate

    orig_lt = layout_mod.layout_tree
    lt_cnt = [0]

    def _cnt_lt(*a, **kw):
        lt_cnt[0] += 1
        return orig_lt(*a, **kw)

    layout_mod.layout_tree = _cnt_lt
    vp_w = float(hl.res["phys_width"]) / float(hl.gui_scale)
    try:
        # 1. Settings ScrollView First-Visit 500ms ease-out Fade-In (replays NEVER on 2nd visit!)
        _mount(hl, SettingsTemplate(initialCategory="accessibility", inGame=False))
        vid_hits = _find_ore_text(hl, text="视频", max_x=vp_w * 0.36)
        aud_hits = _find_ore_text(hl, text="音频", max_x=vp_w * 0.36)
        if not vid_hits or not aud_hits:
            lsvs = [n for n in hl.find_nodes(lambda x: x.get("type") == "scroll_view" and _is_effectively_visible(x)) if _node_rect_logical(n)[0] < vp_w * 0.25]
            if lsvs:
                sv = hl.session.context.get_top_screen().GetBaseUIControl(lsvs[0]["path"]).asScrollView()
                if hasattr(sv, "SetScrollViewPos"):
                    sv.SetScrollViewPos(65.0)
                    hl.step_frames(2)
            vid_hits = _find_ore_text(hl, text="视频", max_x=vp_w * 0.36)
            aud_hits = _find_ore_text(hl, text="音频", max_x=vp_w * 0.36)
        vid_lbl = vid_hits[0]
        aud_lbl = aud_hits[0]
        vid_xy = hl.logical_to_phys(vid_lbl["x"] + vid_lbl["w"] * 0.5, vid_lbl["y"] + vid_lbl["h"] * 0.5)
        aud_xy = hl.logical_to_phys(aud_lbl["x"] + aud_lbl["w"] * 0.5, aud_lbl["y"] + aud_lbl["h"] * 0.5)

        # First visit to Video: sv_fade_veil MUST fade 1.0 -> 0.0 over 500ms ease-out with 0 layout_tree!
        hl.click_phys(vid_xy[0], vid_xy[1], settle_frames=1)
        lt_cnt[0] = 0
        veil_1st = []
        vid_veil_path = None
        for _ in range(32):
            veils = hl.find_nodes(lambda n: "ore_cached_page_video__" in (n.get("path") or "") and "sv_fade_veil__" in (n.get("path") or ""))
            if veils:
                vid_veil_path = veils[0]["path"]
                a = _ctrl_alpha(hl, vid_veil_path)
                if a is not None:
                    veil_1st.append(round(a, 3))
            hl.step_frames(1)
        fade_1st_layouts = lt_cnt[0]
        assert len(veil_1st) >= 20, "Video sv_fade_veil not found on 1st visit"
        assert veil_1st[0] > 0.50 and veil_1st[-1] <= 0.01, "1st visit veil fade failed: start=%.3f end=%.3f" % (veil_1st[0], veil_1st[-1])
        assert len(set(veil_1st)) >= 10, "1st visit veil fade not smooth: %r" % (veil_1st[:10],)
        assert fade_1st_layouts == 0, "1st visit fade-in triggered %d layout_tree calls!" % fade_1st_layouts
        # Verify Video content text IS visible at native alpha=1.0 after fade!
        assert _find_ore_text(hl, text="校准", min_x=vp_w * 0.35), "Video content missing after 1st-visit fade!"

        # Switch to Audio -> back to Video (2nd visit): veil MUST stay alpha <= 0.01 (NO replay!)
        hl.click_phys(aud_xy[0], aud_xy[1], settle_frames=5)
        hl.click_phys(vid_xy[0], vid_xy[1], settle_frames=1)
        a_2nd_frame1 = _ctrl_alpha(hl, vid_veil_path)
        assert a_2nd_frame1 is not None and a_2nd_frame1 <= 0.01, "2nd visit to Video wrongly replayed fade-in! veil_alpha=%.3f" % (a_2nd_frame1 or -1.0)

        # 2. Keybind Capture `Xme` dual-chevron horizontal animation (400ms delay + 800ms steps(2) alternate, 0 layout_tree!)
        from verify_closed_loop import _scroll_right_pane
        _mount(hl, SettingsTemplate(initialCategory="keyboard-and-mouse", inGame=False))
        _scroll_right_pane(hl, pos_logical=331.0, min_width=180.0)
        w_hits = _find_ore_text(hl, text="W", min_x=vp_w * 0.45)
        if not w_hits:
            _scroll_right_pane(hl, pos_logical=410.0, min_width=180.0)
            w_hits = _find_ore_text(hl, text="W", min_x=vp_w * 0.45)
        assert w_hits, "No 'W' keybind button found on keyboard_mouse tab"
        wx, wy = hl.logical_to_phys(w_hits[0]["x"] + w_hits[0]["w"] * 0.5, w_hits[0]["y"] + w_hits[0]["h"] * 0.5)
        hl.click_phys(wx, wy, settle_frames=1)
        lt_cnt[0] = 0
        chev_l_xs = []
        chev_r_xs = []
        for _ in range(96):  # 1600ms covers 400ms delay + full 800ms cycle + alternate step
            hl.step_frames(1)
            cl = hl.find_nodes(lambda n: "kb_chev_l__" in (n.get("path") or "") and _is_effectively_visible(n))
            cr = hl.find_nodes(lambda n: "kb_chev_r__" in (n.get("path") or "") and _is_effectively_visible(n))
            if cl:
                chev_l_xs.append(round(float((cl[0].get("pos") or [0.0, 0.0])[0]), 2))
            if cr:
                chev_r_xs.append(round(float((cr[0].get("pos") or [0.0, 0.0])[0]), 2))
        kb_layouts = lt_cnt[0]
        assert sorted(set(chev_l_xs)) == [-1.5, 1.0] and sorted(set(chev_r_xs)) == [-1.0, 1.5], "Keybind chevrons did not match W3C steps(2,end) alternate {-1.5, 1.0}: L=%r R=%r" % (sorted(set(chev_l_xs)), sorted(set(chev_r_xs)))
        assert kb_layouts == 0, "Keybind chevron animation triggered %d layout_tree calls!" % kb_layouts

        # 3. Social Drawer `invite-item` (`aa5514`) 2s-delayed 2100ms bounce (0 layout_tree!)
        _mount(hl, EditWorldTemplate(worldId="world-2", initialTab="general"))
        sbtns = hl.find_nodes(
            lambda n: n.get("type") == "button"
            and _is_effectively_visible(n)
            and _node_rect_logical(n)[1] <= 10.0
            and _node_rect_logical(n)[0] >= (vp_w - 100.0)
            and _node_rect_logical(n)[2] >= 35.0
        )
        assert sbtns, "Missing Social header button"
        hl.click_phys(*hl.node_center_phys(sbtns[0]), settle_frames=22)
        # Click Party tab (`/tab_1__` inside Social drawer)
        dr_tabs = hl.find_nodes(
            lambda n: n.get("type") == "button"
            and _is_effectively_visible(n)
            and "/tab_1__" in (n.get("path") or "")
            and _node_rect_logical(n)[0] >= (vp_w - 190.0)
        )
        assert dr_tabs, "Could not find Social Drawer Tab 2 (party)"
        hl.click_phys(*hl.node_center_phys(dr_tabs[0]), settle_frames=3)
        # Advance past 2000ms delay (122 frames), then sample during active bounce window (~700ms = 42 frames)
        hl.step_frames(122)
        lt_cnt[0] = 0
        inv_ys = []
        for _ in range(45):
            hl.step_frames(1)
            wraps = hl.find_nodes(lambda n: "invite_bounce_wrap__" in (n.get("path") or "") and _is_effectively_visible(n))
            if wraps:
                inv_ys.append(round(float((wraps[0].get("pos") or [0.0, 0.0])[1]), 2))
        inv_layouts = lt_cnt[0]
        assert len(set(inv_ys)) >= 6 and min(inv_ys) < -0.5, "Invite bounce did not oscillate vertically: %r" % (inv_ys[:12],)
        assert inv_layouts == 0, "Invite bounce triggered %d layout_tree calls!" % inv_layouts
    finally:
        layout_mod.layout_tree = orig_lt

    return {
        "first_visit_veil_start": veil_1st[0],
        "second_visit_veil_alpha": round(a_2nd_frame1, 3),
        "kb_chevron_distinct_x": len(set(chev_l_xs)),
        "invite_bounce_min_y": min(inv_ys),
        "zero_relayout": True,
    }


# ---------------------------------------------------------------------------
# FSM 9 (G4): Complete 43-Control Official Hover/Pressed/Disabled/Focused Oracle
#             with Strict 8-Connected Component Gate & Official Text Ink Color Check
# ---------------------------------------------------------------------------

def _render_no_text_zero_tick(hl):
    top = hl.session.context.get_top_screen()
    hidden = []
    for n in hl.all_nodes():
        if not _is_effectively_visible(n):
            continue
        p = n.get("path") or ""
        ntype = n.get("type") or ""
        tex = str(n.get("texture") or "")
        base = p.rsplit("/", 1)[-1]
        if (
            ntype == "label"
            or "textures/pyreact_ore/type/" in tex
            or "textures/pyreact_ore/glyph" in tex
            or "textures/pyreact_ore/font" in tex
            or base.startswith("pxg")
            or base.startswith("smg")
        ):
            ctrl_n = top.GetBaseUIControl(p)
            if ctrl_n is not None:
                ctrl_n.SetVisible(False, False)
                hidden.append(p)
    top.UpdateScreen(False)
    try:
        return hl.session.render_rgba_fast(draw_placeholders=False, force_full=True)
    finally:
        for p in hidden:
            ctrl_n = top.GetBaseUIControl(p)
            if ctrl_n is not None:
                ctrl_n.SetVisible(True, False)
        top.UpdateScreen(False)


def _roi_connected_components(py_rgba, ref_rgba, w, h, thr=10, min_area=4):
    """Strict 8-connected component diff on ROI crop (`area >= min_area` at RGB channel delta > `thr`)."""
    n = int(w) * int(h)
    if n <= 0 or len(py_rgba) < n * 4 or len(ref_rgba) < n * 4:
        return [{"area": max(1, n), "bbox": [0, 0, int(w), int(h)]}]
    ba = bytearray(py_rgba)
    bb = bytearray(ref_rgba)
    mask = bytearray(n)
    i = 0
    for idx in range(n):
        if (
            abs(ba[i] - bb[i]) > thr
            or abs(ba[i + 1] - bb[i + 1]) > thr
            or abs(ba[i + 2] - bb[i + 2]) > thr
        ):
            mask[idx] = 1
        i += 4
    return find_complement_clusters(mask, int(w), int(h), min_area=int(min_area))


def _probe_live_text_rgb_for_control(hl, ctrl, state_name, roi_logical_override=None):
    """Find the live OreText / OreLabelPrimitive RGB ink inside (or matching) `ctrl`."""
    tc = ctrl.get("text_colors")
    if not tc or state_name not in tc:
        return None
    sample = (tc.get("text_sample") or "").strip()
    if not sample or sample == "<input>":
        return None
    from verify_closed_loop import _collect_ore_text_nodes
    nodes = [t for t in _collect_ore_text_nodes(hl) if not t.get("occluded")]
    if not nodes:
        return None
    # Match exact text nearest to the control's ROI center
    roi_log = roi_logical_override or ctrl.get("bbox_logical") or [0.0, 0.0, 0.0, 0.0]
    cx = float(roi_log[0]) + float(roi_log[2]) * 0.5
    cy = float(roi_log[1]) + float(roi_log[3]) * 0.5
    cands = [t for t in nodes if t["text"] == sample]
    if not cands:
        cands = [t for t in nodes if sample in t["text"] or t["text"] in sample]
    if not cands:
        return None
    best = min(cands, key=lambda t: abs((t["x"] + t["w"] * 0.5) - cx) + abs((t["y"] + t["h"] * 0.5) - cy))
    return best["rgb"]


def _align_scroll_for_oracle_control(hl, cid, ctrl, is_4x=False):
    """Replicate official Playwright `scrollIntoView({block:'center'})` alignment for scrolled controls."""
    scale = float(hl.gui_scale)
    px, py = [float(v) for v in ctrl["pointer_xy_phys"]]
    if cid == "btn_nav_item_unselected":
        lsvs = [n for n in hl.find_nodes(lambda x: x.get("type") == "scroll_view" and _is_effectively_visible(x)) if _node_rect_logical(n)[0] < 100.0]
        if lsvs:
            lsv_ctrl = hl.session.context.get_top_screen().GetBaseUIControl(lsvs[0]["path"]).asScrollView()
            vid_lbls = _find_ore_text(hl, text="视频", max_x=200.0)
            if vid_lbls and hasattr(lsv_ctrl, "SetScrollViewPos"):
                vy_mid = vid_lbls[0]["y"] + vid_lbls[0]["h"] * 0.5
                min_w = 120.0 if is_4x else 180.0
                nav_btns = hl.find_nodes(
                    lambda n: n.get("type") == "button"
                    and _is_effectively_visible(n)
                    and _node_rect_logical(n)[0] < 10.0
                    and _node_rect_logical(n)[2] >= min_w
                    and _node_rect_logical(n)[1] <= vy_mid <= _node_rect_logical(n)[1] + _node_rect_logical(n)[3]
                )
                vid_row_top = _node_rect_logical(nav_btns[0])[1] if nav_btns else (vid_lbls[0]["y"] - 7.0)
                delta = vid_row_top - float(ctrl["bbox_logical"][1])
                if abs(delta) > 0.25:
                    lsv_ctrl.SetScrollViewPos(max(0.0, delta))
                    hl.step_frames(1)
    elif cid == "btn_nav_item_selected":
        lsvs = [n for n in hl.find_nodes(lambda x: x.get("type") == "scroll_view" and _is_effectively_visible(x)) if _node_rect_logical(n)[0] < 100.0]
        if lsvs:
            lsv_ctrl = hl.session.context.get_top_screen().GetBaseUIControl(lsvs[0]["path"]).asScrollView()
            if hasattr(lsv_ctrl, "SetScrollViewPos"):
                lsv_ctrl.SetScrollViewPos(0.0)
                hl.step_frames(1)
    elif cid == "ore_switch_on":
        rsvs = [n for n in hl.find_nodes(lambda x: x.get("type") == "scroll_view" and _is_effectively_visible(x)) if _node_rect_logical(n)[2] >= 200.0]
        rsvs.sort(key=lambda n: -_node_rect_logical(n)[2])
        if rsvs:
            sv_ctrl = hl.session.context.get_top_screen().GetBaseUIControl(rsvs[0]["path"]).asScrollView()
            if hasattr(sv_ctrl, "SetScrollViewPos"):
                sv_ctrl.SetScrollViewPos(180.0)
                hl.step_frames(1)
                lbls = _find_ore_text(hl, text="启用界面动画", min_x=150.0)
                if lbls:
                    target_y_log = py / scale
                    sws_vis = hl.find_nodes(
                        lambda n: n.get("type") == "button"
                        and _is_effectively_visible(n)
                        and _node_rect_logical(n)[0] >= (380.0 if is_4x else 550.0)
                        and 26.0 <= _node_rect_logical(n)[2] <= 34.0
                        and 14.0 <= _node_rect_logical(n)[3] <= 18.0
                    )
                    if sws_vis:
                        best_sw = min(sws_vis, key=lambda n: abs(_node_rect_logical(n)[1] - lbls[0]["y"]))
                        sw_cy = _node_rect_logical(best_sw)[1] + 9.0
                        sv_ctrl.SetScrollViewPos(180.0 + (sw_cy - target_y_log))
                        hl.step_frames(1)
    elif cid == "ore_slider_pc" and is_4x:
        rsvs = [n for n in hl.find_nodes(lambda x: x.get("type") == "scroll_view" and _is_effectively_visible(x)) if _node_rect_logical(n)[2] >= 200.0]
        rsvs.sort(key=lambda n: -_node_rect_logical(n)[2])
        if rsvs:
            sv_ctrl = hl.session.context.get_top_screen().GetBaseUIControl(rsvs[0]["path"]).asScrollView()
            sls = hl.find_nodes(lambda n: n.get("type") == "slider" and _is_effectively_visible(n))
            sls.sort(key=lambda n: _node_rect_logical(n)[1])
            if len(sls) >= 2 and hasattr(sv_ctrl, "SetScrollViewPos"):
                delta = _node_rect_logical(sls[1])[1] - float(ctrl["bbox_logical"][1])
                if abs(delta) > 0.25:
                    sv_ctrl.SetScrollViewPos(max(0.0, delta))
                    hl.step_frames(1)


def _mount_synthetic_hover_control(hl, ctrl, cid):
    """Mount standalone OreCheckbox / HardcoreSwitch / OreSearchBar at exact oracle bbox_logical on #48494a surface."""
    pr = hl.pyreact
    from oreui.components.inputs import OreSearchBar
    from oreui.components.selection import HardcoreSwitch, OreCheckbox
    from verify_closed_loop import _mount_fresh_screen

    bx, by, bw, bh = [float(v) for v in ctrl["bbox_logical"]]
    bg_col = pr.Color(72.0 / 255.0, 73.0 / 255.0, 74.0 / 255.0)
    if cid in ("ore_checkbox_off", "ore_checkbox_on"):
        checked = (cid == "ore_checkbox_on")

        @pr.Component
        def _CbScene():
            return pr.Panel(
                style=pr.Style(width="100%", height="100%"),
                children=[
                    pr.Image(color=bg_col, style=pr.Style(position=pr.Position.absolute, left=0, top=0, right=0, bottom=0)),
                    pr.Panel(
                        style=pr.Style(position=pr.Position.absolute, left=bx, top=by, width=bw, height=bh),
                        children=OreCheckbox(checked=checked, onChange=lambda v: None),
                    ),
                ],
            )

        _mount_fresh_screen(hl, _CbScene(), settle_frames=4)
        return True
    if cid == "hardcore_switch_off":
        @pr.Component
        def _HcScene():
            return pr.Panel(
                style=pr.Style(width="100%", height="100%"),
                children=[
                    pr.Image(color=bg_col, style=pr.Style(position=pr.Position.absolute, left=0, top=0, right=0, bottom=0)),
                    pr.Panel(
                        style=pr.Style(position=pr.Position.absolute, left=bx, top=by, width=bw, height=bh),
                        children=HardcoreSwitch(checked=False, onChange=lambda v: None),
                    ),
                ],
            )

        _mount_fresh_screen(hl, _HcScene(), settle_frames=4)
        return True
    if cid in ("ore_searchbar_input", "ore_searchbar_clear"):
        # For clear button, anchor OreSearchBar at ore_searchbar_input's exact bbox (223.665, 50.0, 387.33, 24.0) with value='Alex'
        sb_x, sb_y, sb_w, sb_h = (bx, by, bw, bh) if cid == "ore_searchbar_input" else (223.665, 50.0, 387.33, 24.0)
        sb_val = "" if cid == "ore_searchbar_input" else "Alex"

        @pr.Component
        def _SbScene():
            return pr.Panel(
                style=pr.Style(width="100%", height="100%"),
                children=[
                    pr.Image(color=bg_col, style=pr.Style(position=pr.Position.absolute, left=0, top=0, right=0, bottom=0)),
                    pr.Panel(
                        style=pr.Style(position=pr.Position.absolute, left=sb_x, top=sb_y, width=sb_w, height=sb_h),
                        children=OreSearchBar(value=sb_val, placeholder="", onChange=lambda v: None),
                    ),
                ],
            )

        _mount_fresh_screen(hl, _SbScene(), settle_frames=4)
        return True
    return False


def _run_hover_pressed_manifest(hl, manifest_path, is_touch=False, is_4x=False,
                                extra_diff_vp_controls=None, return_per_control=False):
    """Run strict 8-connected component + text-ink verification across ALL controls in `manifest_path`."""
    from oreui.core.metrics import are_animations_frozen, set_animations_frozen
    from oreui.templates.settings_screen import SettingsTemplate
    from oreui.templates.worlds_edit import EditWorldTemplate
    from verify_closed_loop import (
        _ORACLE_DIR,
        _load_json,
        _mount_fresh_screen,
        _scroll_right_pane,
        _setup_checkpoint_a_state,
    )

    assert os.path.isfile(_to_unicode_path(manifest_path)), "Missing oracle manifest: %s" % manifest_path
    manifest = _load_json(manifest_path)
    graph = _load_json(os.path.join(_ORACLE_DIR, "graph_manifest.json"))
    graph_by_id = dict((n["state_id"], n) for n in (graph.get("nodes") or []))

    scale = float(hl.gui_scale)
    min_area = max(4, int(round(scale * scale)))
    hl_w = int(hl.res["phys_width"])
    hl_h = int(hl.res["phys_height"])
    thr = 10

    controls = manifest.get("controls") or []
    stats = manifest.get("stats") or {}
    if not controls or len(controls) != stats.get("controls_count", len(controls)):
        raise ValueError("Empty or incomplete interaction manifest: %s" % manifest_path)
    if len(set(c["control_id"] for c in controls)) != len(controls):
        raise ValueError("Duplicate control IDs in %s" % manifest_path)
    counts = {"checked": 0, "states": 0, "ink": 0}
    failures = []
    ink_failures = []
    per_ctrl = {}

    def _eval_one_control(cur_hl, ctrl, cur_min_area):
        cid = ctrl["control_id"]
        sid = ctrl["screen_id"]
        rx, ry, rw, rh = [int(v) for v in ctrl["roi_phys"]]
        px, py = [float(v) for v in ctrl["pointer_xy_phys"]]
        vp_w_p = int(ctrl["viewport"][0])
        vp_h_p = int(ctrl["viewport"][1])
        park_x, park_y = (
            (20.0 * (scale / 2.0), vp_h_p - 40.0 * (scale / 2.0))
            if sid in ("ew_general_delete_modal", "ew_general_thumbnail_modal") or cid == "btn_close_dark"
            else (vp_w_p * 0.5, 2.0 * (scale / 2.0))
        )

        # Mount screen or synthetic harness for non-Checkpoint-A routes
        if cid == "ore_dropdown":
            from oreui.templates.worlds_edit import EditWorldTemplate as _EWT
            _mount_fresh_screen(cur_hl, _EWT(worldId="world-2", initialTab="advanced"))
            _scroll_right_pane(cur_hl, 100.0)
        elif sid in graph_by_id and cid not in ("ore_checkbox_off", "ore_checkbox_on", "hardcore_switch_off", "ore_searchbar_input", "ore_searchbar_clear"):
            _setup_checkpoint_a_state(cur_hl, graph_by_id[sid])
            _align_scroll_for_oracle_control(cur_hl, cid, ctrl, is_4x=is_4x)
        else:
            ok_syn = _mount_synthetic_hover_control(cur_hl, ctrl, cid)
            assert ok_syn, "No screen/harness handler for control %s (screen=%s)" % (cid, sid)

        states_map = ctrl.get("states") or {}
        ctrl_res = {}
        state_order = ("default", "pressed") if is_touch else ("default", "hover", "pressed", "focused")
        slider_default_crop = None
        for st_name in state_order:
            rel_png = states_map.get(st_name)
            if not rel_png:
                continue
            full_png = _to_unicode_path(os.path.join(_OREUI_REPO, rel_png))
            if not os.path.isfile(full_png):
                continue
            if st_name == "default":
                cur_hl.session.move_mouse(park_x, park_y)
                cur_hl.step_frames(1)
            elif st_name == "hover":
                cur_hl.session.move_mouse(px, py)
                cur_hl.step_frames(1)
            elif st_name == "pressed":
                cur_hl.session.move_mouse(px, py)
                cur_hl.session.mouse_down(px, py, button=0)
                cur_hl.step_frames(1)
            elif st_name == "focused":
                from oreui.core._portal import blur_focused_input
                blur_focused_input()
                cur_hl.step_frames(24)  # exceed _DBLCLICK_WINDOW so single-click places caret cleanly
                cur_hl.click_phys(px, py, settle_frames=2)
                cur_hl.session.move_mouse(park_x, park_y)
                cur_hl.step_frames(1)

            # Check official CSS text ink color against live Pyreact OreText color!
            # Note: `_mount_synthetic_hover_control` mounts bare indicator/pill controls without row
            # label text for these 3 off-Checkpoint-A controls (so no live text node exists there;
            # `hardcore_switch_off.disabled` mounts real `ew_general` and IS ink-checked below).
            _SYNTHETIC_NO_LABEL_IDS = ("ore_checkbox_off", "ore_checkbox_on", "hardcore_switch_off")
            tc = ctrl.get("text_colors")
            if tc and st_name in tc and cid not in _SYNTHETIC_NO_LABEL_IDS:
                live_rgb = _probe_live_text_rgb_for_control(cur_hl, ctrl, st_name)
                if live_rgb is not None:
                    counts["ink"] += 1
                    exp_rgb = [int(v) for v in tc[st_name]]
                    d_rgb = max(abs(live_rgb[k] - exp_rgb[k]) for k in range(3))
                    if d_rgb > 16:
                        ink_failures.append("%s.%s(py=%s!=ref=%s)" % (cid, st_name, live_rgb, exp_rgb))

            fr = _render_no_text_zero_tick(cur_hl)

            # R4 Input Edit State Oracle: official Bedrock 1.26.71 BaseTextField (`vg`) keeps
            # `--baseTextFieldFocusedBorderImageSource = baseTextField_default` (ZERO white ring!)
            # during mouse-click editing (`W=true`), rendering ONLY the thin 1-phys-px x 14-logical-px
            # `#6cc349` caret (which headless Chromium hides when the page lacks OS focus).
            is_r4_selected_state = (
                (not is_touch)
                and cid in ("ore_textfield_default_hover_focused", "ore_searchbar_input")
                and st_name in ("pressed", "focused")
                and int(ctrl.get("focused_vs_default_changed_px") or 0) == 0
            )
            r4_foc_box = None
            r4_caret_box = None
            if is_r4_selected_state:
                cur_host = cur_hl.pyreact.host._ACTIVE_HOST[0]
                if cur_host is None and cur_hl.pyreact.navigator.top is not None:
                    cur_host = cur_hl.pyreact.navigator.top._host
                foc_path = getattr(cur_host, "_ore_focused_input_path", None) if cur_host is not None else None
                foc_n = cur_hl.node_by_path(foc_path + "/focused") if foc_path else None
                car_n = cur_hl.node_by_path(foc_path + "/centering_panel/clipper_panel/caret") if foc_path else None
                if foc_n is not None and _is_effectively_visible(foc_n):
                    r4_foc_box = _node_rect_logical(foc_n)
                if car_n is not None and _is_effectively_visible(car_n):
                    r4_caret_box = _node_rect_logical(car_n)

            if st_name == "pressed":
                cur_hl.session.move_mouse(park_x, park_y)
                cur_hl.session.mouse_up(park_x, park_y, button=0)
                cur_hl.step_frames(1)

            ref_w, ref_h, ref_rgba = decode_png_rgba(full_png)
            cw, ch, py_crop = crop_rgba(fr["rgba"], int(fr["width"]), int(fr["height"]), rx, ry, min(rw, ref_w), min(rh, ref_h))

            # M2 Slider Sub-Region Partition Check inside official oracle (`ore_slider_pc`):
            # Verify hover probe hits the live 16x16 thumb AND a non-thumb track point produces 0 hover & 0 diff!
            if (not is_touch) and cid == "ore_slider_pc" and st_name == "default":
                slider_default_crop = py_crop
                sls_cur = cur_hl.find_nodes(lambda n: n.get("type") == "slider" and _is_effectively_visible(n))
                if sls_cur:
                    by_target = float(ctrl["bbox_logical"][1])
                    best_sl = min(sls_cur, key=lambda n: abs(_node_rect_logical(n)[1] - by_target))
                    sl_p = best_sl["path"]
                    sgx, sgy, sgw, sgh = _node_rect_logical(best_sl)
                    ts_n = cur_hl.node_by_path(sl_p + "/ore_thumb_sensor")
                    if ts_n is not None:
                        tx_g, ty_g, tw, th = _node_rect_logical(ts_n)
                        if abs((px / scale) - (tx_g + tw * 0.5)) > 8.5 or abs((py / scale) - (ty_g + th * 0.5)) > 8.5:
                            failures.append(
                                "%s.m2_thumb_probe_miss(ptr=%.1f,%.1f thumb=%.1f,%.1f)"
                                % (cid, px / scale, py / scale, tx_g + tw * 0.5, ty_g + th * 0.5)
                            )
                        plx = (sgx + 4.0) if (tx_g - 2.0 >= sgx + 6.0) else (sgx + sgw - 4.0)
                        ply = sgy + sgh * 0.5
                        cur_hl.session.move_mouse(*cur_hl.logical_to_phys(plx, ply))
                        cur_hl.step_frames(1)
                        hb_p = cur_hl.node_by_path(sl_p + "/slider_bar_hover")
                        fr_p = _render_no_text_zero_tick(cur_hl)
                        _pw, _ph, py_crop_p = crop_rgba(fr_p["rgba"], int(fr_p["width"]), int(fr_p["height"]), rx, ry, min(rw, ref_w), min(rh, ref_h))
                        d_passive = _diff_pixel_count(slider_default_crop, py_crop_p, thr=4)
                        if (hb_p is not None and _is_effectively_visible(hb_p)) or d_passive != 0:
                            failures.append(
                                "%s.m2_passive_track_hover(vis=%r,diff_px=%d)"
                                % (cid, bool(hb_p and _is_effectively_visible(hb_p)), d_passive)
                            )
                        cur_hl.session.move_mouse(park_x, park_y)
                        cur_hl.step_frames(1)

            if is_r4_selected_state:
                # Strictly enforce official Bedrock 1.26.71 `vg`: NO white ring on mouse-click edit
                # (`r4_foc_box is None`), ONLY the crisp 1-phys-px x 14-logical-px `#6cc349` caret
                # with ZERO stray clusters anywhere on border or background!
                ba = bytearray(py_crop)
                bb = bytearray(ref_rgba)
                stray_mask = bytearray(cw * ch)
                caret_px = 0
                if r4_caret_box is not None:
                    cx0 = int(round(r4_caret_box[0] * scale)) - rx - 1
                    cy0 = int(round(r4_caret_box[1] * scale)) - ry - 1
                    cx1 = int(round((r4_caret_box[0] + r4_caret_box[2]) * scale)) - rx + 1
                    cy1 = int(round((r4_caret_box[1] + r4_caret_box[3]) * scale)) - ry + 1
                else:
                    cx0 = cy0 = cx1 = cy1 = -999
                for y_i in range(ch):
                    row_b = y_i * cw
                    for x_i in range(cw):
                        off = (row_b + x_i) * 4
                        r1, g1, b1 = ba[off], ba[off + 1], ba[off + 2]
                        r2, g2, b2 = bb[off], bb[off + 1], bb[off + 2]
                        if abs(r1 - r2) > thr or abs(g1 - g2) > thr or abs(b1 - b2) > thr:
                            in_caret = (
                                cx0 <= x_i <= cx1 and cy0 <= y_i <= cy1
                                and abs(r1 - 108) <= 8 and abs(g1 - 195) <= 8 and abs(b1 - 73) <= 8
                            )
                            if in_caret:
                                caret_px += 1
                            else:
                                stray_mask[row_b + x_i] = 1
                clusters = find_complement_clusters(stray_mask, cw, ch, min_area=cur_min_area)
                ok_st = (
                    r4_foc_box is None
                    and r4_caret_box is not None
                    and abs(r4_caret_box[2] * scale - 1.0) <= 0.15
                    and r4_caret_box[3] >= 13.5
                    and caret_px >= int(round(13.0 * scale * 0.8))
                    and len(clusters) == 0
                )
                mae, mis_r = 0.0, 0.0
                ctrl_res[st_name] = {
                    "mae": mae,
                    "mis_ratio": mis_r,
                    "clusters": len(clusters),
                    "max_area": int(clusters[0]["area"]) if clusters else 0,
                    "r4_ring_visible": (r4_foc_box is not None),
                    "r4_caret_px": caret_px,
                    "ok": ok_st,
                }
                counts["states"] += 1
                if not ok_st:
                    failures.append(
                        "%s.%s(r4_selected:ring=%r,caret_box=%r,caret=%d,stray=%d)"
                        % (cid, st_name, (r4_foc_box is not None), r4_caret_box, caret_px, len(clusters))
                    )
            else:
                clusters = _roi_connected_components(py_crop, ref_rgba, cw, ch, thr=thr, min_area=cur_min_area)
                mae, mis_r, _mis_c, _tot = compare_rgba_stats(py_crop, ref_rgba, thr=thr)
                ok_st = (len(clusters) == 0)
                ctrl_res[st_name] = {
                    "mae": mae,
                    "mis_ratio": mis_r,
                    "clusters": len(clusters),
                    "max_area": int(clusters[0]["area"]) if clusters else 0,
                    "ok": ok_st,
                }
                counts["states"] += 1
                if not ok_st:
                    failures.append("%s.%s(cl=%d,max=%dpx,mae=%.2f)" % (cid, st_name, len(clusters), clusters[0]["area"], mae))

        # Disabled state verification when `disabled` PNG & `disabled_source` exist
        rel_dis = states_map.get("disabled")
        ds = ctrl.get("disabled_source")
        if rel_dis and ds:
            full_dis = _to_unicode_path(os.path.join(_OREUI_REPO, rel_dis))
            if os.path.isfile(full_dis):
                d_route = ds.get("route") or ""
                d_ingame = int(ds.get("in_game", 0))
                if d_route == "/edit-world/world-2/cheats":
                    _setup_checkpoint_a_state(cur_hl, graph_by_id["ew_cheats"])
                    if cid == "ore_switch_on":
                        rsvs = [n for n in cur_hl.find_nodes(lambda x: x.get("type") == "scroll_view" and _is_effectively_visible(x)) if _node_rect_logical(n)[2] >= 250.0]
                        if rsvs:
                            sv_ctrl = cur_hl.session.context.get_top_screen().GetBaseUIControl(rsvs[0]["path"]).asScrollView()
                            sws = cur_hl.find_nodes(lambda n: n.get("type") == "button" and _is_effectively_visible(n) and _node_rect_logical(n)[0] >= 550.0 and 26.0 <= _node_rect_logical(n)[2] <= 34.0)
                            on_sws = [sw for sw in sws if "switch_on" in str((cur_hl.node_by_path(sw["path"] + "/default") or {}).get("texture") or "")]
                            if on_sws and hasattr(sv_ctrl, "SetScrollViewPos"):
                                cur_top = _node_rect_logical(on_sws[0])[1]
                                cur_pos = float(sv_ctrl.GetScrollViewPos())
                                sv_ctrl.SetScrollViewPos(max(0.0, cur_pos + (cur_top - 183.0)))
                                cur_hl.step_frames(1)
                elif d_route == "/oreui-settings/video" and d_ingame == 1:
                    from oreui.templates.settings_screen import SettingsTemplate as _ST
                    _mount_fresh_screen(cur_hl, _ST(initialCategory="video", inGame=True))
                    _scroll_right_pane(cur_hl, 100.0)
                    rsvs = [n for n in cur_hl.find_nodes(lambda x: x.get("type") == "scroll_view" and _is_effectively_visible(x)) if _node_rect_logical(n)[2] >= 250.0]
                    if rsvs:
                        sv_ctrl = cur_hl.session.context.get_top_screen().GetBaseUIControl(rsvs[0]["path"]).asScrollView()
                        dis_sls = [sl for sl in cur_hl.find_nodes(lambda n: n.get("type") == "slider" and _is_effectively_visible(n)) if not sl.get("enabled", True)]
                        if dis_sls and hasattr(sv_ctrl, "SetScrollViewPos"):
                            cur_top = _node_rect_logical(dis_sls[0])[1]
                            cur_pos = float(sv_ctrl.GetScrollViewPos())
                            sv_ctrl.SetScrollViewPos(max(0.0, cur_pos + (cur_top - 184.0)))
                            cur_hl.step_frames(1)
                elif d_route == "/edit-world/world-2/multiplayer":
                    _setup_checkpoint_a_state(cur_hl, graph_by_id["ew_multiplayer_off"])
                elif d_route == "/edit-world/world-2/advanced":
                    if cid == "ore_dropdown":
                        from oreui.templates.worlds_edit import EditWorldTemplate as _EWT2
                        _mount_fresh_screen(cur_hl, _EWT2(worldId="world-2", initialTab="advanced"))
                        _scroll_right_pane(cur_hl, 0.0)
                    else:
                        _setup_checkpoint_a_state(cur_hl, graph_by_id["ew_advanced"])
                elif d_route == "/edit-world/world-2/general":
                    _setup_checkpoint_a_state(cur_hl, graph_by_id["ew_general"])

                cur_hl.session.move_mouse(park_x, park_y)
                cur_hl.step_frames(1)
                tc = ctrl.get("text_colors")
                if tc and "disabled" in tc and cid in ("btn_realms", "hardcore_switch_off"):
                    live_rgb = _probe_live_text_rgb_for_control(cur_hl, ctrl, "disabled", roi_logical_override=ds.get("roi_logical"))
                    if live_rgb is not None:
                        counts["ink"] += 1
                        exp_rgb = [int(v) for v in tc["disabled"]]
                        d_rgb = max(abs(live_rgb[k] - exp_rgb[k]) for k in range(3))
                        if d_rgb > 16:
                            ink_failures.append("%s.disabled(py=%s!=ref=%s)" % (cid, live_rgb, exp_rgb))

                drx, dry, drw, drh = [int(v) for v in ds["roi_phys"]]
                fr_dis = _render_no_text_zero_tick(cur_hl)
                ref_w, ref_h, ref_rgba = decode_png_rgba(full_dis)
                cw, ch, py_crop = crop_rgba(fr_dis["rgba"], int(fr_dis["width"]), int(fr_dis["height"]), drx, dry, min(drw, ref_w), min(drh, ref_h))
                clusters = _roi_connected_components(py_crop, ref_rgba, cw, ch, thr=thr, min_area=cur_min_area)
                mae, mis_r, _mis_c, _tot = compare_rgba_stats(py_crop, ref_rgba, thr=thr)
                ok_dis = (len(clusters) == 0)
                ctrl_res["disabled"] = {
                    "mae": mae,
                    "mis_ratio": mis_r,
                    "clusters": len(clusters),
                    "max_area": int(clusters[0]["area"]) if clusters else 0,
                    "ok": ok_dis,
                }
                counts["states"] += 1
                if not ok_dis:
                    failures.append("%s.disabled(cl=%d,max=%dpx,mae=%.2f)" % (cid, len(clusters), clusters[0]["area"], mae))

        # Reconcile every required state, including optional probes declared by
        # metadata. A missing image or an unhandled state must not count as a pass.
        for state in expected_states(ctrl, 1 if is_touch else 2):
            if state in ctrl_res:
                continue
            path = states_map.get(state)
            reason = "missing_state"
            if path:
                reason = "not_executed" if os.path.isfile(os.path.join(_OREUI_REPO, path)) else "missing_png"
            failures.append("%s.%s(%s)" % (cid, state, reason))
        counts["checked"] += 1
        per_ctrl[cid] = ctrl_res

    prev_hl_anim = bool(getattr(hl, "animations_enabled", True))
    prev_frozen = are_animations_frozen()
    hl.animations_enabled = False
    set_animations_frozen(True)
    try:
        # Evaluate controls matching current viewport inside `hl` without nesting OreUiHeadlessSession!
        # Any mismatched-viewport controls (e.g. `ore_dropdown` @ 1080x720) are collected into
        # `extra_diff_vp_controls` or evaluated directly if `hl` already matches their viewport.
        diff_vp = []
        for ctrl in controls:
            width, height = ctrl["viewport"]
            if (int(width), int(height), float(ctrl["gui_scale"])) != (hl_w, hl_h, scale):
                diff_vp.append(ctrl)
                continue
            _eval_one_control(hl, ctrl, min_area)

        if return_per_control or extra_diff_vp_controls is not None:
            if extra_diff_vp_controls is not None:
                extra_diff_vp_controls.extend(diff_vp)
            return {
                "controls_checked": counts["checked"],
                "states_checked": counts["states"],
                "ink_checks": counts["ink"],
                "min_area": min_area,
                "failures": failures,
                "ink_failures": ink_failures,
                "per_ctrl": per_ctrl,
                "deferred_diff_vp": len(diff_vp),
            }
        if diff_vp:
            raise ValueError("No replay scheduled for viewport of %s" % diff_vp[0]["control_id"])
    finally:
        hl.animations_enabled = prev_hl_anim
        set_animations_frozen(prev_frozen)

    all_fails = failures + ["INK:" + x for x in ink_failures]
    assert not all_fails, (
        "Strict Hover/Pressed Oracle failed (%d issues, %d controls, %d states compared, min_area=%dpx, thr=%d): %s"
        % (
            len(all_fails),
            counts["checked"],
            counts["states"],
            min_area,
            thr,
            "; ".join(all_fails),
        )
    )
    return {
        "controls_checked": counts["checked"],
        "states_checked": counts["states"],
        "ink_checks": counts["ink"],
        "min_area": min_area,
        "failures": 0,
    }


def _eval_deferred_diff_vp_controls(manifest_path, is_touch=False, is_4x=False):
    """Evaluate controls whose viewport differs from 1260x720 (e.g. `ore_dropdown` @ 1080x720) in a clean top-level session."""
    from verify_closed_loop import _load_json
    manifest = _load_json(manifest_path)
    controls = manifest.get("controls") or []
    by_vp = {}
    for c in controls:
        vk = (int(c["viewport"][0]), int(c["viewport"][1]), float(c["gui_scale"]))
        if vk == (1260, 720, 2.0):
            continue
        by_vp.setdefault(vk, []).append(c)
    agg_checked = 0
    agg_states = 0
    agg_ink = 0
    agg_fails = []
    agg_ink_fails = []
    agg_per_ctrl = {}
    for (vw, vh, vsc), _sub in by_vp.items():
        with OreUiHeadlessSession(
            res={"phys_width": vw, "phys_height": vh, "gui_scale": vsc},
            touch_mode=is_touch,
            animations_enabled=False,
            oracle_bg=False,
        ) as sub_hl:
            partial_res = _run_hover_pressed_manifest(
                sub_hl, manifest_path, is_touch=is_touch, is_4x=is_4x, extra_diff_vp_controls=[],
            )
            agg_checked += partial_res["controls_checked"]
            agg_states += partial_res["states_checked"]
            agg_ink += partial_res["ink_checks"]
            agg_fails.extend(partial_res["failures"])
            agg_ink_fails.extend(partial_res["ink_failures"])
            agg_per_ctrl.update(partial_res["per_ctrl"])
    return {
        "controls_checked": agg_checked,
        "states_checked": agg_states,
        "ink_checks": agg_ink,
        "failures": agg_fails,
        "ink_failures": agg_ink_fails,
        "per_ctrl": agg_per_ctrl,
    }


def _fsm_hover_pressed_official_oracle(hl, mode="pc"):
    deferred = []
    res = _run_hover_pressed_manifest(hl, _HOVER_ORACLE_MANIFEST, is_touch=False, is_4x=False, extra_diff_vp_controls=deferred)
    # Note: deferred diff-viewport controls (e.g. ore_dropdown @ 1080x720) are merged by `run_channel4_fsm_suite`
    # after the 1260x720 OreUiHeadlessSession closes (avoiding nested `_purge_modules()`).
    return res


def _fsm_hover_pressed_4x_official_oracle(hl, mode="pc"):
    return _run_hover_pressed_manifest(hl, _HOVER_ORACLE_4X_MANIFEST, is_touch=False, is_4x=True)


def _fsm_pressed_touch_official_oracle(hl, mode="touch"):
    return _run_hover_pressed_manifest(hl, _HOVER_ORACLE_TOUCH_MANIFEST, is_touch=True, is_4x=False)


# ---------------------------------------------------------------------------
# FSM 10 (G8b): Official Audio Manifest Oracle (`docs/audio_manifest.json` — 36 Rules)
# ---------------------------------------------------------------------------

def _fsm_official_audio_oracle(hl, mode="pc"):
    """Verify 100% of the 36 official Bedrock 1.26.71 rules in `docs/audio_manifest.json` against SoundEventRecorder."""
    pr = hl.pyreact
    from oreui.components.button import (
        BackButton,
        CloseButton,
        HeaderActionButton,
        LinkButton,
        OreButton,
        SquareIconButton,
    )
    from oreui.components.containers import OreAccordion
    from oreui.components.inputs import OreDropdown, OreSearchBar, OreSlider, OreTextField
    from oreui.components.lists_social import OreDragAndDrop, ResourcePackRow
    from oreui.components.navigation import OreSideMenu, OreTabBar
    from oreui.components.overlays import OreDrawer, OreModal, OreSnackbarHost, OreToastHost
    from oreui.components.selection import (
        HardcoreSwitch,
        OreCheckbox,
        OreRadioGroup,
        OreSegmentedControl,
        OreSwitch,
    )
    from oreui.core._button import NativeOrePressable
    from oreui.core._notifications import queue_snackbar, queue_toast, reset_notification_queues
    from oreui.core._portal import OrePortalHost, use_navigation_stack
    from oreui.core.sound import play_semantic_sound, play_sound
    from oreui.tokens.sounds_manifest import UI_SOUNDS
    from verify_closed_loop import _load_json

    assert os.path.isfile(_to_unicode_path(_AUDIO_MANIFEST_PATH)), "Missing docs/audio_manifest.json"
    manifest = _load_json(_AUDIO_MANIFEST_PATH)
    rules = manifest.get("rules") or []
    assert len(rules) == 36, "Expected 36 audio manifest rules, got %d" % len(rules)
    by_id = dict((r["control_id"], r) for r in rules)
    sound_registry = manifest.get("sound_registry") or {}

    # 1. Verify sound_registry <-> oreui.tokens.sounds_manifest.UI_SOUNDS parity (all 8 sound IDs, channels, calibrated gain)
    registry_mismatches = []
    for sid, spec in sound_registry.items():
        if sid not in UI_SOUNDS:
            registry_mismatches.append("missing_in_UI_SOUNDS:%s" % sid)
            continue
        u = UI_SOUNDS[sid]
        if u["base"] != spec["resource_pack_base"]:
            registry_mismatches.append("base:%s(%s!=%s)" % (sid, u["base"], spec["resource_pack_base"]))
        if abs(float(u["volume"]) - float(spec["calibrated_volume"])) > 1e-4:
            registry_mismatches.append("vol:%s(%.3f!=%.3f)" % (sid, float(u["volume"]), float(spec["calibrated_volume"])))
        if abs(float(u["pitch"]) - float(spec["calibrated_pitch"])) > 1e-4:
            registry_mismatches.append("pitch:%s" % sid)

    verified_rules = set()
    rule_errors = []

    def _sound_matches(evt, expected_sound_id):
        if expected_sound_id is None:
            return False
        base = sound_registry[expected_sound_id]["resource_pack_base"]
        sn = str(evt.get("sound_name") or "")
        return sn.startswith(base) or sn == expected_sound_id

    def _check_vol(evt, rule):
        exp_vol = rule.get("calibrated_volume")
        if exp_vol is None:
            return True
        got = evt.get("volume")
        if got is None:
            return True
        return abs(float(got) - float(exp_vol)) <= 0.02

    def _record_rule(cid, snds, extra_checks=None):
        rule = by_id[cid]
        verified_rules.add(cid)
        exp_sid = rule["sound_id"]
        exp_cnt = int(rule["expected_count_per_trigger"])
        if exp_sid is None or exp_cnt == 0:
            if len(snds) != 0:
                rule_errors.append("%s: expected 0 sounds, got %r" % (cid, [s.get("sound_name") for s in snds]))
        else:
            matching = [s for s in snds if _sound_matches(s, exp_sid)]
            if len(matching) != exp_cnt or len(snds) != exp_cnt:
                rule_errors.append("%s: expected %dx %s, got %r" % (cid, exp_cnt, exp_sid, [(s.get("sound_name"), s.get("volume")) for s in snds]))
            elif not all(_check_vol(s, rule) for s in matching):
                rule_errors.append("%s: volume mismatch exp=%.2f got=%r" % (cid, float(rule["calibrated_volume"]), [s.get("volume") for s in matching]))
        if extra_checks:
            for msg in extra_checks:
                rule_errors.append("%s: %s" % (cid, msg))

    def _verify_button_edges(cid, node_enabled, node_disabled=None):
        """Verify press_up sound + hover_in silent + drag_out cancel silent + disabled silent."""
        extras = []
        cx, cy = hl.node_center_phys(node_enabled)
        _park(hl)
        # Hover-in silent check
        hl.clear_sounds()
        hl.session.move_mouse(cx, cy)
        hl.step_frames(1)
        h_snds = hl.sounds(clear=True)
        if h_snds:
            extras.append("hover_not_silent:%r" % ([s.get("sound_name") for s in h_snds],))
        # Drag-out cancel silent check
        hl.session.mouse_down(cx, cy, button=0)
        hl.step_frames(1)
        hl.session.move_mouse(2.0, 2.0)
        hl.session.mouse_up(2.0, 2.0, button=0)
        hl.step_frames(2)
        c_snds = hl.sounds(clear=True)
        if c_snds:
            extras.append("drag_cancel_not_silent:%r" % ([s.get("sound_name") for s in c_snds],))
        # Valid press_up sound
        hl.click_phys(cx, cy, settle_frames=2)
        up_snds = hl.sounds(clear=True)
        # Disabled silent check if provided
        if node_disabled is not None:
            dx, dy = hl.node_center_phys(node_disabled)
            hl.clear_sounds()
            hl.click_phys(dx, dy, settle_frames=2)
            d_snds = hl.sounds(clear=True)
            if d_snds:
                extras.append("disabled_not_silent:%r" % ([s.get("sound_name") for s in d_snds],))
        _park(hl)
        _record_rule(cid, up_snds, extras)

    # --- Board 1: All 12 Button Roles + Hover-Silent + Disabled ---
    @pr.Component
    def _AudioButtonsBoard():
        return pr.Panel(
            style=pr.Style(width="100%", height="100%", padding=12.0, flexDirection=pr.FlexDirection.column, gap=6.0),
            children=[
                pr.Panel(
                    style=pr.Style(flexDirection=pr.FlexDirection.row, gap=6.0),
                    children=[
                        _wrap("ab_primary", OreButton(label="主", role="primary", onClick=lambda: None)),
                        _wrap("ab_secondary", OreButton(label="次", role="secondary", onClick=lambda: None)),
                        _wrap("ab_neutral", OreButton(label="中", role="neutral", onClick=lambda: None)),
                        _wrap("ab_destructive", OreButton(label="删", role="destructive", onClick=lambda: None)),
                        _wrap("ab_realms", OreButton(label="R", role="realms", onClick=lambda: None)),
                        _wrap("ab_disabled", OreButton(label="禁", role="primary", disabled=True, onClick=lambda: None)),
                    ],
                ),
                pr.Panel(
                    style=pr.Style(flexDirection=pr.FlexDirection.row, gap=6.0, alignItems=pr.AlignItems.center),
                    children=[
                        _wrap("ab_back", BackButton(onClick=lambda: None)),
                        _wrap("ab_social", HeaderActionButton(label="社交", showDivider=False, onClick=lambda: None)),
                        _wrap("ab_close", CloseButton(light=True, onClick=lambda: None)),
                        _wrap("ab_close_dark", CloseButton(light=False, onClick=lambda: None)),
                        _wrap("ab_sq", SquareIconButton(icon="EditImage", role="neutral", onClick=lambda: None)),
                        _wrap("ab_link", LinkButton(label="技术详情", icon=None, onClick=lambda: None)),
                        NativeOrePressable(key="ab_modal_opt", skinPrefix="modal_option", pressOffset=0.0, sound="random.click", onClick=lambda: None, style=pr.Style(width=60.0, height=24.0)),
                    ],
                ),
            ],
        )

    _mount(hl, _AudioButtonsBoard())
    dis_btn = _find_by_key(hl, "ab_disabled", node_type="button")
    for cid, key_sub in (
        ("btn_primary", "ab_primary"),
        ("btn_secondary", "ab_secondary"),
        ("btn_neutral", "ab_neutral"),
        ("btn_destructive", "ab_destructive"),
        ("btn_realms", "ab_realms"),
        ("btn_back", "ab_back"),
        ("btn_header_social", "ab_social"),
        ("btn_close", "ab_close"),
        ("btn_close_dark", "ab_close_dark"),
        ("btn_square_icon", "ab_sq"),
        ("btn_link", "ab_link"),
        ("modal_option_row", "ab_modal_opt"),
    ):
        _verify_button_edges(cid, _find_by_key(hl, key_sub, node_type="button"), dis_btn if cid == "btn_primary" else None)

    # Record vanilla_control_hover explicitly by sweeping across 3 distinct controls
    hl.clear_sounds()
    for key_sub in ("ab_primary", "ab_secondary", "ab_close_dark"):
        hl.session.move_mouse(*hl.node_center_phys(_find_by_key(hl, key_sub, node_type="button")))
        hl.step_frames(1)
    _record_rule("vanilla_control_hover", hl.sounds(clear=True))

    # --- Board 2: Navigation (SideMenu + TabBar), Switches (OreSwitch + Hardcore), Selection (Checkbox/Radio/Segmented) ---
    @pr.Component
    def _AudioNavSelBoard():
        nav, set_nav = pr.use_state("n1")
        tab, set_tab = pr.use_state("t1")
        sw, set_sw = pr.use_state(False)
        hc, set_hc = pr.use_state(False)
        cb, set_cb = pr.use_state(False)
        rad, set_rad = pr.use_state("r1")
        seg, set_seg = pr.use_state("s1")
        return pr.Panel(
            style=pr.Style(width="100%", height="100%", padding=12.0, flexDirection=pr.FlexDirection.row, gap=12.0),
            children=[
                pr.Panel(
                    key="au_nav", style=pr.Style(width=140.0, height=160.0),
                    children=OreSideMenu(
                        activeKey=nav, onSelect=set_nav, scrollable=False,
                        items=[{"key": "n1", "label": "一"}, {"key": "n2", "label": "二"}],
                    ),
                ),
                pr.Panel(
                    style=pr.Style(flexGrow=1, flexDirection=pr.FlexDirection.column, gap=6.0),
                    children=[
                        pr.Panel(key="au_tab", style=pr.Style(width="100%"), children=OreTabBar(tabs=[("t1", "活跃"), ("t2", "可用")], activeKey=tab, onChange=set_tab)),
                        pr.Panel(
                            style=pr.Style(flexDirection=pr.FlexDirection.row, gap=12.0, alignItems=pr.AlignItems.center),
                            children=[
                                _wrap("au_sw", OreSwitch(checked=sw, onChange=set_sw)),
                                _wrap("au_sw_dis", OreSwitch(checked=False, disabled=True, onChange=lambda v: None)),
                                _wrap("au_hc", HardcoreSwitch(checked=hc, onChange=set_hc)),
                                _wrap("au_cb", OreCheckbox(label="复选", checked=cb, onChange=set_cb)),
                            ],
                        ),
                        pr.Panel(key="au_rad", style=pr.Style(width="100%"), children=OreRadioGroup(options=[("甲", "r1"), ("乙", "r2")], value=rad, onChange=set_rad)),
                        pr.Panel(key="au_seg", style=pr.Style(width="100%"), children=OreSegmentedControl(options=[("段1", "s1"), ("段2", "s2")], value=seg, onChange=set_seg)),
                    ],
                ),
            ],
        )

    _mount(hl, _AudioNavSelBoard())

    # btn_nav_item (unselected -> random.click; repeat click selected -> silent!)
    nav_btns = hl.find_nodes(lambda n: n.get("type") == "button" and _is_effectively_visible(n) and "au_nav__" in (n.get("path") or ""))
    nav_btns.sort(key=lambda n: _node_rect_logical(n)[1])
    hl.clear_sounds()
    hl.click_phys(*hl.node_center_phys(nav_btns[1]), settle_frames=3)
    nav_snds = hl.sounds(clear=True)
    hl.click_phys(*hl.node_center_phys(nav_btns[1]), settle_frames=3)
    nav_rep = hl.sounds(clear=True)
    _record_rule("btn_nav_item", nav_snds, ["repeat_select_not_silent:%r" % (nav_rep,)] if nav_rep else None)

    # ore_tab_bar (unselected -> random.click; repeat click active -> silent!)
    tab_btns = hl.find_nodes(lambda n: n.get("type") == "button" and _is_effectively_visible(n) and "au_tab__" in (n.get("path") or ""))
    tab_btns.sort(key=lambda n: _node_rect_logical(n)[0])
    hl.clear_sounds()
    hl.click_phys(*hl.node_center_phys(tab_btns[1]), settle_frames=3)
    tab_snds = hl.sounds(clear=True)
    hl.click_phys(*hl.node_center_phys(tab_btns[1]), settle_frames=3)
    tab_rep = hl.sounds(clear=True)
    _record_rule("ore_tab_bar", tab_snds, ["repeat_select_not_silent:%r" % (tab_rep,)] if tab_rep else None)

    # ore_switch
    _verify_button_edges("ore_switch", _find_by_key(hl, "au_sw", node_type="button"), _find_by_key(hl, "au_sw_dis", node_type="button"))

    # hardcore_switch_enable, hardcore_switch_disable, hardcore_switch_press
    hc_btn = _find_by_key(hl, "au_hc", node_type="button")
    hcx, hcy = hl.node_center_phys(hc_btn)
    _park(hl)
    hl.clear_sounds()
    hl.session.move_mouse(hcx, hcy)
    hl.session.mouse_down(hcx, hcy, button=0)
    hl.step_frames(1)
    hc_down_snds = hl.sounds(clear=True)
    hl.session.mouse_up(hcx, hcy, button=0)
    hl.step_frames(4)
    hc_en_snds = hl.sounds(clear=True)
    _record_rule("hardcore_switch_press", hc_down_snds)
    _record_rule("hardcore_switch_enable", hc_en_snds)
    hl.step_frames(55)
    hl.clear_sounds()
    hl.click_phys(hcx, hcy, settle_frames=4)
    hc_dis_snds = hl.sounds(clear=True)
    _record_rule("hardcore_switch_disable", hc_dis_snds)

    # ore_checkbox
    _verify_button_edges("ore_checkbox", _find_by_key(hl, "au_cb", node_type="button"))

    # ore_radio (unselected -> random.click; check repeat_select_silent)
    rad_btns = hl.find_nodes(lambda n: n.get("type") == "button" and _is_effectively_visible(n) and "au_rad__" in (n.get("path") or ""))
    rad_btns.sort(key=lambda n: _node_rect_logical(n)[1])
    hl.clear_sounds()
    hl.click_phys(*hl.node_center_phys(rad_btns[1]), settle_frames=3)
    rad_snds = hl.sounds(clear=True)
    hl.click_phys(*hl.node_center_phys(rad_btns[1]), settle_frames=3)
    rad_rep = hl.sounds(clear=True)
    _record_rule("ore_radio", rad_snds, ["repeat_select_not_silent:%r" % ([s.get("sound_name") for s in rad_rep],)] if rad_rep else None)

    # ore_segmented_control (unselected -> random.click; repeat -> silent!)
    seg_btns = hl.find_nodes(lambda n: n.get("type") == "button" and _is_effectively_visible(n) and "au_seg__" in (n.get("path") or ""))
    seg_btns.sort(key=lambda n: _node_rect_logical(n)[0])
    hl.clear_sounds()
    hl.click_phys(*hl.node_center_phys(seg_btns[1]), settle_frames=3)
    seg_snds = hl.sounds(clear=True)
    hl.click_phys(*hl.node_center_phys(seg_btns[1]), settle_frames=3)
    seg_rep = hl.sounds(clear=True)
    _record_rule("ore_segmented_control", seg_snds, ["repeat_select_not_silent:%r" % (seg_rep,)] if seg_rep else None)

    # --- Board 3: Slider, Dropdown (trigger/option/scrim), Accordion, PackRow + Reorder, SearchBar Clear, TextField Reject ---
    @pr.Component
    def _AudioControlsBoard():
        use_navigation_stack(allow_navigator_pop=False)
        sv, set_sv = pr.use_state(50.0)
        dv, set_dv = pr.use_state("o1")
        sb, set_sb = pr.use_state("abc")
        tf, set_tf = pr.use_state("AB")
        return pr.Panel(
            style=pr.Style(width="100%", height="100%", padding=8.0, flexDirection=pr.FlexDirection.column, gap=4.0),
            children=[
                pr.Panel(key="au_sl", style=pr.Style(width="100%"), children=OreSlider(title="音量", value=sv, minValue=0, maxValue=100, step=1, onChange=set_sv)),
                pr.Panel(key="au_dd", style=pr.Style(width="100%"), children=OreDropdown(options=[("项一", "o1"), ("项二", "o2")], value=dv, onChange=set_dv)),
                pr.Panel(key="au_acc", style=pr.Style(width="100%"), children=OreAccordion(title="已拥有", count=1, children=pr.Panel(style=pr.Style(height=16.0)))),
                pr.Panel(
                    key="au_packs", style=pr.Style(width="100%"),
                    children=OreDragAndDrop(
                        items=[{"id": "p1", "name": "包1"}, {"id": "p2", "name": "包2"}],
                        renderItem=lambda it, handle: ResourcePackRow(name=it["name"], description="说明", active=True, expandable=True, handle=handle, onToggle=lambda: None),
                    ),
                ),
                pr.Panel(
                    style=pr.Style(width="100%", flexDirection=pr.FlexDirection.row, alignItems=pr.AlignItems.flex_end, gap=6.0),
                    children=[
                        pr.Panel(key="au_sb", style=pr.Style(flexGrow=1, flexShrink=1, flexBasis=0), children=OreSearchBar(value=sb, onChange=set_sb)),
                        pr.Panel(key="au_tf", style=pr.Style(flexGrow=1, flexShrink=1, flexBasis=0), children=OreTextField(label="限长", value=tf, maxLength=2, onChange=set_tf)),
                    ],
                ),
                OrePortalHost(),
            ],
        )

    _mount(hl, _AudioControlsBoard())

    # ore_slider
    sl_n = _find_by_key(hl, "au_sl", node_type="slider")
    hl.clear_sounds()
    hl.click_phys(*_slider_norm_phys(hl, sl_n, 0.25), settle_frames=6)
    _record_rule("ore_slider", hl.sounds(clear=True))

    # ore_dropdown_trigger + ore_dropdown_option + ore_dropdown_scrim
    dd_trig = _find_by_key(hl, "au_dd", node_type="button")
    hl.clear_sounds()
    hl.click_phys(*hl.node_center_phys(dd_trig), settle_frames=4)
    _record_rule("ore_dropdown_trigger", hl.sounds(clear=True))
    opt1 = hl.find_nodes(lambda n: n.get("type") == "button" and _is_effectively_visible(n) and "dd_opt_1__" in (n.get("path") or ""))
    hl.clear_sounds()
    hl.click_phys(*hl.node_center_phys(opt1[0]), settle_frames=4)
    _record_rule("ore_dropdown_option", hl.sounds(clear=True))
    # Re-open then click scrim outside -> silent!
    hl.click_phys(*hl.node_center_phys(_find_by_key(hl, "au_dd", node_type="button")), settle_frames=4)
    hl.clear_sounds()
    hl.click_phys(4.0, 4.0, settle_frames=4)
    _record_rule("ore_dropdown_scrim", hl.sounds(clear=True))

    # ore_accordion
    acc_btn = hl.find_nodes(lambda n: n.get("type") == "button" and _is_effectively_visible(n) and "au_acc__" in (n.get("path") or ""))
    _verify_button_edges("ore_accordion", acc_btn[0])

    # pack_row_header & pack_reorder_handle
    pack_hdrs = hl.find_nodes(lambda n: n.get("type") == "button" and _is_effectively_visible(n) and "pack_header__" in (n.get("path") or ""))
    _verify_button_edges("pack_row_header", pack_hdrs[0])
    drag_hdls = hl.find_nodes(lambda n: n.get("type") == "button" and _is_effectively_visible(n) and "drag_handle__" in (n.get("path") or ""))
    hl.clear_sounds()
    hl.click_phys(*hl.node_center_phys(drag_hdls[0]), settle_frames=3)
    _record_rule("pack_reorder_handle", hl.sounds(clear=True))

    # ore_searchbar_clear
    sb_clr = hl.find_nodes(
        lambda n: n.get("type") == "button"
        and _is_effectively_visible(n)
        and "au_sb__" in (n.get("path") or "")
        and (not (n.get("path") or "").endswith("/ore_input_sensor"))
    )
    assert sb_clr, "Missing au_sb clear button!"
    hl.clear_sounds()
    hl.click_phys(*hl.node_center_phys(sb_clr[0]), settle_frames=3)
    _record_rule("ore_searchbar_clear", hl.sounds(clear=True))

    # ore_textfield_reject: click R4 ore_input_sensor & type beyond maxLength=2 -> ui.reject
    eb = _find_input_sensor(hl, "au_tf")
    assert eb is not None, "Missing au_tf ore_input_sensor for ore_textfield_reject!"
    hl.click_phys(*hl.node_center_phys(eb), settle_frames=2)
    hl.clear_sounds()
    hl.session.key_press(ord("X"), True, text="X")
    hl.session.key_press(ord("X"), False)
    hl.step_frames(2)
    rej_snds = hl.sounds(clear=True)
    _record_rule("ore_textfield_reject", rej_snds)

    # --- Board 4: Overlays (Drawer open/close, Modal scrim) + Notifications (OreToast, OreSnackbar) ---
    reset_notification_queues()

    @pr.Component
    def _AudioOverlayBoard():
        dr_open, set_dr = pr.use_state(False)
        md_open, set_md = pr.use_state(False)
        return pr.Panel(
            style=pr.Style(width="100%", height="100%", padding=12.0, flexDirection=pr.FlexDirection.column, gap=6.0),
            children=[
                _wrap("au_open_dr", OreButton(label="开抽屉", onClick=lambda: set_dr(True))),
                _wrap("au_open_md", OreButton(label="开弹窗", onClick=lambda: set_md(True))),
                OreDrawer(open=dr_open, title="抽屉", onClose=lambda: set_dr(False), children=pr.Panel(style=pr.Style(height=20.0))),
                OreModal(open=md_open, title="弹窗", onClose=lambda: set_md(False), children=pr.Panel(style=pr.Style(height=20.0))),
                OreSnackbarHost(),
                OreToastHost(),
            ],
        )

    _mount(hl, _AudioOverlayBoard())

    # ore_drawer_open & ore_drawer_close (Note: clicking open button emits random.click + drawer's ui.drawer_open;
    # filter out trigger button's random.click or inspect drawer_open/close sound events directly!)
    hl.clear_sounds()
    hl.click_phys(*hl.node_center_phys(_find_by_key(hl, "au_open_dr", node_type="button")), settle_frames=20)
    dr_open_all = hl.sounds(clear=True)
    dr_open_only = [s for s in dr_open_all if "drawer_open" in str(s.get("sound_name") or "")]
    _record_rule("ore_drawer_open", dr_open_only)

    # Close drawer via scrim click (scrim covers left [0, sw-drawer_w], resolution-independent!)
    vp_h_au = float(hl.res["phys_height"]) / float(hl.gui_scale)
    scrim_px, scrim_py = hl.logical_to_phys(40.0, vp_h_au * 0.5)
    hl.clear_sounds()
    hl.click_phys(scrim_px, scrim_py, settle_frames=20)
    _record_rule("ore_drawer_close", hl.sounds(clear=True))

    # ore_modal_scrim (open modal, then click outside scrim -> strictly 0 sounds!)
    hl.click_phys(*hl.node_center_phys(_find_by_key(hl, "au_open_md", node_type="button")), settle_frames=6)
    hl.clear_sounds()
    hl.click_phys(scrim_px, scrim_py, settle_frames=6)
    _record_rule("ore_modal_scrim", hl.sounds(clear=True))

    # ore_toast -> random.toast
    hl.clear_sounds()
    queue_toast(title="系统通知", subtitle="测试音效", duration_ms=300.0)
    hl.step_frames(6)
    _record_rule("ore_toast", hl.sounds(clear=True))

    # ore_snackbar -> random.toast (verified Bedrock 1.26.71 ToastManager @ 0x184e186)
    hl.clear_sounds()
    queue_snackbar("提示条音效校验", duration_ms=300.0)
    hl.step_frames(6)
    _record_rule("ore_snackbar", hl.sounds(clear=True))
    reset_notification_queues()

    missing_rules = sorted(set(by_id.keys()) - verified_rules)
    assert not missing_rules, "Unverified audio manifest rules: %r" % (missing_rules,)
    assert not registry_mismatches, "Audio registry mismatches: %r" % (registry_mismatches,)
    assert not rule_errors, "Official Audio Manifest Oracle mismatches (%d / %d rules failed): %s" % (
        len(rule_errors), len(rules), "; ".join(rule_errors),
    )
    return {
        "rules_verified": len(verified_rules),
        "rules_total": len(rules),
        "registry_ids_verified": len(sound_registry),
        "mismatches": 0,
    }


# ---------------------------------------------------------------------------
# FSM 11 (Algorithm A2b): Cold-Texture Preload & Zero-Miss Audit
# ---------------------------------------------------------------------------

def _fsm_cold_texture_audit(hl, mode="pc"):
    """Verify OreSkinPreloader warms all interactive skins on Frame 0-1 -> 0 cold skin misses on first-time interactions."""
    from oreui.core._preloader import reset_skin_preloader_cache
    from oreui.templates.settings_screen import SettingsTemplate
    from oreui.templates.worlds_edit import EditWorldTemplate
    from verify_closed_loop import _click_node, _click_text, _find_visible_buttons, _scroll_right_pane

    def _step_and_render(frames=1):
        for _ in range(int(frames)):
            hl.step_frames(1)
            hl.session.export_display_list()

    def _boot_screen_and_flush(el):
        hl.session.reset_warm_textures()
        reset_skin_preloader_cache()
        nav = hl.pyreact.navigator
        if getattr(nav, "depth", 0) > 0:
            nav.reset(el)
        else:
            nav.push(el)
        # Render Frames 0..3 while OreSkinPreloader (keepFrames=2, opacity=0.001) warms all 193 skins!
        _step_and_render(4)
        _park(hl)
        hl.session.export_display_list()
        host = hl.pyreact.host._ACTIVE_HOST[0]
        if host is None and hl.pyreact.navigator.top is not None:
            host = hl.pyreact.navigator.top._host
        preloaded_flag = bool(host is not None and getattr(host, "_ore_skins_preloaded", False))
        preloader_still_vis = hl.find_nodes(
            lambda n: "ore_skin_preloader__" in (n.get("path") or "") and _is_effectively_visible(n)
        )
        warm = hl.session.get_warm_textures() or []
        boot = hl.session.take_cold_misses() or []
        assert preloaded_flag, "OreSkinPreloader did not set host._ore_skins_preloaded = True after 4 frames!"
        assert not preloader_still_vis, "OreSkinPreloader failed to auto-unmount after keepFrames=2!"
        assert len(warm) >= 150, "Expected >=150 warmed textures after OreSkinPreloader boot, got %d" % len(warm)
        return len(warm), len(boot)

    vp_w = float(hl.res["phys_width"]) / float(hl.gui_scale)
    vp_h = float(hl.res["phys_height"]) / float(hl.gui_scale)

    def _find_sidebar_text(txt):
        hits = _find_ore_text(hl, text=txt, max_x=vp_w * 0.36)
        if not hits:
            lsvs = [
                n for n in hl.find_nodes(lambda x: x.get("type") == "scroll_view" and _is_effectively_visible(x))
                if _node_rect_logical(n)[0] < vp_w * 0.25
            ]
            if lsvs:
                sv = hl.session.context.get_top_screen().GetBaseUIControl(lsvs[0]["path"]).asScrollView()
                if hasattr(sv, "SetScrollViewPos"):
                    sv.SetScrollViewPos(65.0)
                    _step_and_render(2)
            hits = _find_ore_text(hl, text=txt, max_x=vp_w * 0.36)
        return hits

    hl.session.set_cold_texture_audit(True)
    try:
        # --- Screen A: SettingsTemplate (`settings_acc`) ---
        warm_s, boot_s = _boot_screen_and_flush(SettingsTemplate(initialCategory="accessibility", inGame=False))

        # 1. Hover + press + click a Switch
        sws = sorted(
            hl.find_nodes(
                lambda n: n.get("type") == "button"
                and _is_effectively_visible(n)
                and _node_rect_logical(n)[0] >= vp_w * 0.65
                and 26.0 <= _node_rect_logical(n)[2] <= 34.0
                and 14.0 <= _node_rect_logical(n)[3] <= 18.0
            ),
            key=lambda n: _node_rect_logical(n)[1],
        )
        if sws:
            sx, sy = hl.node_center_phys(sws[0])
            hl.session.move_mouse(sx, sy)
            _step_and_render(2)
            hl.session.mouse_down(sx, sy, button=0)
            _step_and_render(1)
            hl.session.mouse_up(sx, sy, button=0)
            _step_and_render(18)
            _park(hl)
            hl.session.export_display_list()

        # 2. Hover + drag a Slider
        sls = sorted(
            hl.find_nodes(lambda n: n.get("type") == "slider" and _is_effectively_visible(n)),
            key=lambda n: _node_rect_logical(n)[1],
        )
        if sls:
            x1, y1 = _slider_norm_phys(hl, sls[0], 0.25)
            x2, _ = _slider_norm_phys(hl, sls[0], 0.70)
            hl.session.move_mouse(x1, y1)
            _step_and_render(2)
            hl.session.mouse_down(x1, y1, button=0)
            _step_and_render(1)
            hl.session.move_mouse(x2, y1)
            _step_and_render(2)
            hl.session.mouse_up(x2, y1, button=0)
            _step_and_render(20)
            _park(hl)
            hl.session.export_display_list()

        # 3. Tab switch -> Video, hover + press button
        vid_hits = _find_sidebar_text("视频")
        if vid_hits:
            vx, vy = hl.logical_to_phys(vid_hits[0]["x"] + vid_hits[0]["w"] * 0.5, vid_hits[0]["y"] + vid_hits[0]["h"] * 0.5)
            hl.session.move_mouse(vx, vy)
            _step_and_render(1)
            hl.click_phys(vx, vy, settle_frames=1)
            _step_and_render(10)
            cal_hits = _find_ore_text(hl, text="校准", min_x=vp_w * 0.35)
            if cal_hits:
                cx, cy = hl.logical_to_phys(cal_hits[0]["x"] + cal_hits[0]["w"] * 0.5, cal_hits[0]["y"] + cal_hits[0]["h"] * 0.5)
                hl.session.move_mouse(cx, cy)
                _step_and_render(1)
                hl.session.mouse_down(cx, cy, button=0)
                _step_and_render(1)
                hl.session.move_mouse(2.0, 2.0)
                hl.session.mouse_up(2.0, 2.0, button=0)
                _step_and_render(2)

        settings_misses = hl.session.take_cold_misses() or []

        # --- Screen B: EditWorldTemplate (`edit_world_gen`) ---
        warm_e, boot_e = _boot_screen_and_flush(EditWorldTemplate(worldId="world-2", initialTab="general"))

        # Social Drawer open + Party tab
        sbtns = _find_visible_buttons(
            hl,
            lambda n: _node_rect_logical(n)[1] <= 12.0
            and _node_rect_logical(n)[0] >= (vp_w - 110.0)
            and _node_rect_logical(n)[2] >= 35.0,
        )
        if sbtns:
            scx, scy = hl.node_center_phys(sbtns[0])
            hl.session.move_mouse(scx, scy)
            _step_and_render(1)
            hl.click_phys(scx, scy, settle_frames=1)
            _step_and_render(20)
            dr_tabs = _find_visible_buttons(
                hl,
                lambda n: "/tab_1__" in (n.get("path") or "") and _node_rect_logical(n)[0] >= (vp_w - 190.0),
            )
            if dr_tabs:
                tcx, tcy = hl.node_center_phys(dr_tabs[0])
                hl.session.move_mouse(tcx, tcy)
                _step_and_render(1)
                hl.click_phys(tcx, tcy, settle_frames=1)
                _step_and_render(4)
            hl.click_phys(*hl.logical_to_phys(40.0, vp_h * 0.5), settle_frames=1)
            _step_and_render(20)

        # Delete Modal open + close
        _scroll_right_pane(hl, 100.0, min_width=vp_w * 0.40)
        _step_and_render(2)
        del_hits = _find_ore_text(hl, text="删除世界", min_x=vp_w * 0.30)
        if del_hits:
            dx, dy = hl.logical_to_phys(del_hits[0]["x"] + del_hits[0]["w"] * 0.5, del_hits[0]["y"] + del_hits[0]["h"] * 0.5)
            hl.session.move_mouse(dx, dy)
            _step_and_render(1)
            hl.session.mouse_down(dx, dy, button=0)
            _step_and_render(1)
            hl.session.mouse_up(dx, dy, button=0)
            _step_and_render(4)
            hl.session.key_press(27, True)
            hl.session.key_press(27, False)
            _step_and_render(4)

        # Switch to Advanced tab via sidebar click -> SimDist Dropdown open + close
        adv_hits = _find_sidebar_text("高级")
        if adv_hits:
            ax, ay = hl.logical_to_phys(adv_hits[0]["x"] + adv_hits[0]["w"] * 0.5, adv_hits[0]["y"] + adv_hits[0]["h"] * 0.5)
            hl.session.move_mouse(ax, ay)
            _step_and_render(1)
            hl.click_phys(ax, ay, settle_frames=1)
            _step_and_render(8)
            _scroll_right_pane(hl, 100.0, min_width=vp_w * 0.40)
            _step_and_render(2)
            sd_hits = _find_ore_text(hl, text="8 个区块", min_x=vp_w * 0.25)
            if sd_hits:
                sdx, sdy = hl.logical_to_phys(sd_hits[0]["x"] + sd_hits[0]["w"] * 0.5, sd_hits[0]["y"] + sd_hits[0]["h"] * 0.5)
                hl.session.move_mouse(sdx, sdy)
                _step_and_render(1)
                hl.click_phys(sdx, sdy, settle_frames=1)
                _step_and_render(4)
                hl.session.key_press(27, True)
                hl.session.key_press(27, False)
                _step_and_render(4)

        ew_misses = hl.session.take_cold_misses() or []
        post_misses = settings_misses + [m for m in ew_misses if m not in settings_misses]
        # Exclude 1x1 invisible transparent dummy skin (explicitly excluded in _preloader.py _EXCLUDED_SKINS)
        skin_misses = [
            m for m in post_misses
            if "textures/pyreact_ore/skin/" in str(m) and not str(m).endswith("/transparent")
        ]
        other_misses = [m for m in post_misses if m not in skin_misses]
        assert_visual_native_parity(hl, "fsm11_cold_audit_end")
        assert len(skin_misses) == 0, (
            "Cold-texture audit detected %d unpreloaded interactive skin misses: %r (other_misses=%r)"
            % (len(skin_misses), skin_misses, other_misses)
        )
        return {
            "warm_after_boot": {"settings": warm_s, "edit_world": warm_e},
            "boot_misses": {"settings": boot_s, "edit_world": boot_e},
            "interactive_skin_misses": len(skin_misses),
            "other_misses_count": len(other_misses),
            "other_misses": other_misses,
        }
    finally:
        hl.session.set_cold_texture_audit(False)


# ---------------------------------------------------------------------------
# FSM 12 (Algorithm A3): Universal Continuous Drag + Jitter + Monotonicity + Cme Parity
# ---------------------------------------------------------------------------

def _fsm_universal_drag_fsm(hl, mode="pc"):
    """Verify Button drag cancel/re-enter, StepSlider & Continuous Slider +/-2.5px jitter drag,
    Cme mathematical trajectory + spring snap parity, P2 regression, Touch drag/swipe, and ScrollView drag."""
    pr = hl.pyreact
    is_touch = (mode == "touch")
    from oreui.components.button import OreButton
    from oreui.core._motion import SLIDER_DURATION_MS, SLIDER_SPRING, eval_easing
    from oreui.core._notifications import reset_notification_queues
    from oreui.core._scroll import OreScrollContainer
    from oreui.core.input_mode import get_input_mode, set_input_mode
    from oreui.templates.settings_screen import SettingsTemplate
    from oreui.templates.worlds_edit import EditWorldTemplate
    from verify_closed_loop import _scroll_right_pane

    scale = float(hl.gui_scale)
    vp_w = float(hl.res["phys_width"]) / scale
    vp_h = float(hl.res["phys_height"]) / scale

    def _find_slider_by_spec(steps_eq=None, min_eq=None, max_eq=None):
        host = hl.pyreact.host._ACTIVE_HOST[0]
        if host is None and hl.pyreact.navigator.top is not None:
            host = hl.pyreact.navigator.top._host
        recs = getattr(host, "_ore_slider_records", {}) if host is not None else {}
        for path, rec in recs.items():
            if steps_eq is not None and int(rec.get("steps", 1)) != int(steps_eq):
                continue
            if min_eq is not None and abs(float(rec.get("min", 0.0)) - float(min_eq)) > 1e-4:
                continue
            if max_eq is not None and abs(float(rec.get("max", 0.0)) - float(max_eq)) > 1e-4:
                continue
            node = hl.node_by_path(path)
            if node is not None and _is_effectively_visible(node):
                return node, rec
        return None, None

    def _ensure_in_view(node):
        gx, gy, gw, gh = _node_rect_logical(node)
        if 36.0 <= gy and (gy + gh) <= (vp_h - 36.0):
            return hl.node_by_path(node["path"])
        svs = [
            n for n in hl.find_nodes(lambda x: x.get("type") == "scroll_view" and _is_effectively_visible(x))
            if _node_rect_logical(n)[2] >= vp_w * 0.40
        ]
        if svs:
            svs.sort(key=lambda n: -_node_rect_logical(n)[2])
            sv = hl.session.context.get_top_screen().GetBaseUIControl(svs[0]["path"]).asScrollView()
            cur_pos = float(sv.GetScrollViewPos() or 0.0)
            target_pos = max(0.0, cur_pos + (gy - vp_h * 0.45))
            sv.SetScrollViewPos(target_pos)
            hl.step_frames(3)
        return hl.node_by_path(node["path"])

    # --- Part 1: Real Template Button Drag Cancel / Re-enter (`复制世界`) ---
    reset_notification_queues()
    _mount(hl, EditWorldTemplate(worldId="world-2", initialTab="general"), settle=38)
    _scroll_right_pane(hl, 100.0, min_width=vp_w * 0.40)
    copy_lbls = _find_ore_text(hl, text="复制世界", min_x=vp_w * 0.30)
    assert copy_lbls, "Could not find '复制世界' button label on EditWorld general tab"
    cx_log = copy_lbls[0]["x"] + copy_lbls[0]["w"] * 0.5
    cy_log = copy_lbls[0]["y"] + copy_lbls[0]["h"] * 0.5
    ht_copy = hl.session.hit_test(cx_log, cy_log)
    assert ht_copy is not None, "hit_test missed '复制世界' button"
    copy_btn = hl.node_by_path(ht_copy["path"])
    assert copy_btn is not None
    bcx, bcy = hl.node_center_phys(copy_btn)
    _park(hl)
    hl.clear_sounds()
    c_def_copy = _node_crop(hl, copy_btn)

    # Press -> drag outside (dx=+100 logical px) -> release => MUST NOT fire onClick!
    hl.session.move_mouse(bcx, bcy)
    hl.session.mouse_down(bcx, bcy, button=0)
    hl.step_frames(1)
    out_x = min(float(hl.res["phys_width"]) - 4.0, bcx + 100.0 * scale)
    hl.session.move_mouse(out_x, bcy)
    hl.step_frames(1)
    hl.session.mouse_up(out_x, bcy, button=0)
    hl.step_frames(4)
    _park(hl)
    assert not hl.find_nodes(lambda n: "snackbar_anim_wrap__" in (n.get("path") or "") and _is_effectively_visible(n)), (
        "Button drag-out cancel wrongly fired '复制世界' snackbar!"
    )
    assert len(hl.sounds(clear=True)) == 0, "Button drag-out cancel wrongly played sound!"
    assert _diff_pixel_count(c_def_copy, _node_crop(hl, copy_btn)) == 0, "Button drag-out cancel did not restore default visual!"
    assert_visual_native_parity(hl, "fsm12_btn_cancel")

    # Press -> drag outside -> drag back inside -> release => MUST fire onClick!
    hl.session.move_mouse(bcx, bcy)
    hl.session.mouse_down(bcx, bcy, button=0)
    hl.step_frames(1)
    hl.session.move_mouse(out_x, bcy)
    hl.step_frames(1)
    hl.session.move_mouse(bcx, bcy)
    hl.step_frames(1)
    hl.session.mouse_up(bcx, bcy, button=0)
    hl.step_frames(6)
    _park(hl)
    assert hl.find_nodes(lambda n: "snackbar_anim_wrap__" in (n.get("path") or "") and _is_effectively_visible(n)), (
        "Button drag-out re-enter failed to fire '复制世界' onClick!"
    )
    reenter_snds = hl.sounds(clear=True)
    reenter_clicks = [s for s in reenter_snds if "click" in (s.get("sound_name", "") if isinstance(s, dict) else str(s))]
    assert len(reenter_clicks) == 1, "Button drag-out re-enter expected 1 click sound, got %r!" % (reenter_snds,)
    assert_visual_native_parity(hl, "fsm12_btn_reenter")
    reset_notification_queues()

    # --- Part 2: StepSlider (`GUI 缩放修正`, 5 steps) Continuous Drag + +/-2.5px Jitter + Release Spring Snap + P2 ---
    _mount(hl, SettingsTemplate(initialCategory="general", inGame=False), settle=10)
    step_sl, step_rec = _find_slider_by_spec(steps_eq=5, min_eq=-2.0, max_eq=2.0)
    assert step_sl is not None, "Could not find 5-step 'GUI 缩放修正' slider on Settings -> general"
    step_sl = _ensure_in_view(step_sl)
    step_path = step_sl["path"]

    # Place at rightmost step (1.0 -> value +2)
    hl.click_phys(*_slider_norm_phys(hl, step_sl, 1.0), settle_frames=24)
    assert abs(_slider_vis_norm(hl, step_path) - 1.0) <= 0.015
    assert_visual_native_parity(hl, "fsm12_step_init_right")

    # Press thumb at 1.0, drag slowly to 0.0 over 24 samples with alternating dy = +/-2.5px logical!
    x_start, y_base = _slider_norm_phys(hl, step_sl, 1.0)
    hl.session.move_mouse(x_start, y_base)
    hl.session.mouse_down(x_start, y_base, button=0)
    hl.step_frames(1)
    step_vis_samples = []
    step_exp_samples = []
    for k in range(1, 25):
        exp_n = 1.0 - float(k) / 24.0
        px, _ = _slider_norm_phys(hl, step_sl, exp_n)
        py = y_base + (2.5 if (k % 2 == 1) else -2.5) * scale
        hl.session.move_mouse(px, py)
        hl.step_frames(1)
        step_vis_samples.append(_slider_vis_norm(hl, step_path))
        step_exp_samples.append(round(exp_n, 4))
    x_end, _ = _slider_norm_phys(hl, step_sl, 0.0)
    hl.session.mouse_up(x_end, y_base, button=0)
    hl.step_frames(24)

    step_max_err = max(abs(a - b) for a, b in zip(step_vis_samples, step_exp_samples))
    step_non_discrete = [
        v for v in step_vis_samples
        if min(abs(v - s) for s in (0.0, 0.25, 0.50, 0.75, 1.0)) >= 0.04
    ]
    step_max_backjump = max(
        step_vis_samples[k + 1] - step_vis_samples[k] for k in range(len(step_vis_samples) - 1)
    )
    assert abs(_slider_vis_norm(hl, step_path) - 0.0) <= 0.015, (
        "StepSlider jitter drag aborted before left end: last=%r settled=%r"
        % (step_vis_samples[-1], _slider_vis_norm(hl, step_path))
    )
    assert len(step_non_discrete) >= 8, (
        "StepSlider failed continuous intermediate tracking during hold: samples=%r" % (step_vis_samples,)
    )
    if not is_touch:
        assert step_vis_samples[-1] <= 0.04, (
            "StepSlider PC jitter drag lagged behind left end: last=%r" % (step_vis_samples[-1],)
        )
        assert step_max_err <= 0.04, (
            "StepSlider Cme 0ms tracking error %.4f > 0.04: samples=%r" % (step_max_err, step_vis_samples)
        )
    else:
        assert step_vis_samples[-1] < 0.35, (
            "StepSlider Touch 300ms spring drag barely moved: samples=%r" % (step_vis_samples,)
        )
    assert step_max_backjump <= 0.01, (
        "StepSlider leftward drag violated monotonicity (backjump=%.4f): %r" % (step_max_backjump, step_vis_samples)
    )
    assert_visual_native_parity(hl, "fsm12_step_drag_left_end")

    # Release spring snap: drag from 0.0 -> 0.62 (midway between step 2=0.50 and step 3=0.75), release -> spring to 0.50!
    hl.session.move_mouse(x_end, y_base)
    hl.session.mouse_down(x_end, y_base, button=0)
    hl.step_frames(1)
    for k in range(1, 9):
        px, _ = _slider_norm_phys(hl, step_sl, 0.62 * float(k) / 8.0)
        hl.session.move_mouse(px, y_base)
        hl.step_frames(1)
    if is_touch:
        hl.step_frames(22)  # let Touch 300ms spring catch up to held finger at 0.62
    v_held_62 = _slider_vis_norm(hl, step_path)
    assert abs(v_held_62 - 0.62) <= 0.04, "Expected held vis_norm ~0.62, got %.4f" % v_held_62
    x62, _ = _slider_norm_phys(hl, step_sl, 0.62)
    hl.session.mouse_up(x62, y_base, button=0)
    v_rel0 = _slider_vis_norm(hl, step_path)
    assert abs(v_rel0 - v_held_62) <= 0.04, "Release snap teleported at t=0: %.4f -> %.4f" % (v_held_62, v_rel0)
    snap_curve = [v_rel0]
    for _ in range(22):
        hl.step_frames(1)
        snap_curve.append(_slider_vis_norm(hl, step_path))
    # Compare against exact mathematical Bedrock 1.26.71 Cme SLIDER_SPRING curve!
    dur_s = SLIDER_DURATION_MS / 1000.0
    cme_ref = []
    for fi in range(len(snap_curve)):
        frac = min(1.0, (float(fi) / 60.0) / dur_s)
        eased = 1.0 if frac >= 1.0 else eval_easing(frac, SLIDER_SPRING)
        cme_ref.append(round(v_held_62 + (0.50 - v_held_62) * eased, 4))
    snap_linf = min(
        max(abs(snap_curve[i] - cme_ref[max(0, min(len(cme_ref) - 1, i + sh))]) for i in range(len(snap_curve)))
        for sh in (-1, 0, 1)
    )
    assert snap_linf <= 0.05, "Release spring curve diverged from Cme SLIDER_SPRING (linf=%.4f): pyr=%r ref=%r" % (
        snap_linf, snap_curve[:12], cme_ref[:12],
    )
    assert abs(snap_curve[-1] - 0.50) <= 0.015, "Release spring snap did not settle to 0.50: %.4f" % snap_curve[-1]
    native_snap_val = float(hl.session.context.get_top_screen().GetBaseUIControl(step_path).asSlider().GetSliderValue())
    assert abs(native_snap_val - 2.0) < 1e-3, "Release snap native slider value expected 2.0, got %.3f" % native_snap_val
    assert_visual_native_parity(hl, "fsm12_step_spring_snap")

    # P2 Regression Check: place at step 3 (norm=0.75, value=1), click exact middle tick (step 2, norm=0.50, value=0)!
    hl.click_phys(*_slider_norm_phys(hl, step_sl, 0.75), settle_frames=24)
    assert abs(float(hl.session.context.get_top_screen().GetBaseUIControl(step_path).asSlider().GetSliderValue()) - 3.0) < 1e-3
    assert_visual_native_parity(hl, "fsm12_p2_at_step3")
    hl.click_phys(*_slider_norm_phys(hl, step_sl, 0.50), settle_frames=24)
    native_p2 = float(hl.session.context.get_top_screen().GetBaseUIControl(step_path).asSlider().GetSliderValue())
    assert abs(step_rec["domain_value"] - 0.0) < 1e-3, "P2 regression: clicking middle tick did not set domain=0, got %r" % (step_rec["domain_value"],)
    assert abs(native_p2 - 2.0) < 1e-3, "P2 regression: native slider value expected 2.0, got %.3f" % native_p2
    assert abs(_slider_vis_norm(hl, step_path) - 0.50) <= 0.015
    assert_visual_native_parity(hl, "fsm12_p2_middle_tick")

    # --- Part 3: Continuous Slider (`亮度`, 0..100 on Settings -> video) +/-2.5px Jitter Drag ---
    _mount(hl, SettingsTemplate(initialCategory="video", inGame=False), settle=10)
    cont_sl, cont_rec = _find_slider_by_spec(min_eq=0.0, max_eq=100.0)
    assert cont_sl is not None, "Could not find continuous '亮度' (0..100) slider on Settings -> video"
    cont_sl = _ensure_in_view(cont_sl)
    cont_path = cont_sl["path"]

    hl.click_phys(*_slider_norm_phys(hl, cont_sl, 1.0), settle_frames=24)
    assert abs(_slider_vis_norm(hl, cont_path) - 1.0) <= 0.015
    cx_start, cy_base = _slider_norm_phys(hl, cont_sl, 1.0)
    hl.session.move_mouse(cx_start, cy_base)
    hl.session.mouse_down(cx_start, cy_base, button=0)
    hl.step_frames(1)
    cont_vis = []
    cont_exp = []
    for k in range(1, 25):
        exp_n = 1.0 - float(k) / 24.0
        px, _ = _slider_norm_phys(hl, cont_sl, exp_n)
        py = cy_base + (2.5 if (k % 2 == 1) else -2.5) * scale
        hl.session.move_mouse(px, py)
        hl.step_frames(1)
        cont_vis.append(_slider_vis_norm(hl, cont_path))
        cont_exp.append(round(exp_n, 4))
    cx_end, _ = _slider_norm_phys(hl, cont_sl, 0.0)
    hl.session.mouse_up(cx_end, cy_base, button=0)
    post_cont = []
    for _ in range(24 if is_touch else 10):
        hl.step_frames(1)
        post_cont.append(_slider_vis_norm(hl, cont_path))
    cont_max_err = max(abs(a - b) for a, b in zip(cont_vis, cont_exp))
    cont_max_backjump = max(cont_vis[k + 1] - cont_vis[k] for k in range(len(cont_vis) - 1))
    assert abs(post_cont[-1] - 0.0) <= 0.015, "Continuous slider did not settle to 0.0: %.4f" % post_cont[-1]
    assert cont_max_backjump <= 0.01, "Continuous slider drag backjump %.4f > 0.01" % cont_max_backjump
    if not is_touch:
        assert cont_vis[-1] <= 0.04, "Continuous slider PC jitter drag lagged: last=%.4f" % cont_vis[-1]
        assert cont_max_err <= 0.04, "Continuous slider Cme tracking error %.4f > 0.04" % cont_max_err
        assert (max(post_cont) - min(post_cont)) <= 0.01, "Continuous slider post-release bounce: %r" % (post_cont,)
    else:
        assert cont_vis[-1] < 0.35, "Continuous slider Touch 300ms spring drag barely moved: last=%.4f" % cont_vis[-1]
    assert_visual_native_parity(hl, "fsm12_cont_drag_end")

    # --- Part 4: PC Scrollbar Thumb Drag (PC / compact_4x only; Touch has auto-fade scroll indicator) ---
    pc_scroll_delta = None
    if not is_touch:
        _mount(hl, SettingsTemplate(initialCategory="accessibility", inGame=False), settle=10)
        svs_pc = [
            n for n in hl.find_nodes(lambda x: x.get("type") == "scroll_view" and _is_effectively_visible(x))
            if _node_rect_logical(n)[2] >= vp_w * 0.40
        ]
        assert svs_pc, "Missing right PC scroll_view on Settings accessibility"
        sv_pc_path = svs_pc[0]["path"]
        sv_pc_ctrl = hl.session.context.get_top_screen().GetBaseUIControl(sv_pc_path).asScrollView()
        thumb_path = sv_pc_path + "/stack_panel/bar_and_track/stack_panel/panel/centered_panel/scroll_box/box/mouse_box"
        thumb_node = hl.node_by_path(thumb_path)
        assert thumb_node is not None and _is_effectively_visible(thumb_node), "Missing PC scrollbar mouse_box thumb"
        tx0, ty0 = hl.node_center_phys(thumb_node)
        p0_scroll = float(sv_pc_ctrl.GetScrollViewPos() or 0.0)
        hl.drag_phys(tx0, ty0, tx0, ty0 + 40.0 * scale, steps=6, settle_frames=3)
        p1_scroll = float(sv_pc_ctrl.GetScrollViewPos() or 0.0)
        assert p1_scroll > p0_scroll + 10.0, "PC scrollbar thumb drag failed to move scroll_pos: %.2f -> %.2f" % (p0_scroll, p1_scroll)
        assert_visual_native_parity(hl, "fsm12_pc_scrollbar_drag")
        pc_scroll_delta = round(p1_scroll - p0_scroll, 2)

    # --- Part 5: Touch Mode (Slider 300ms Spring Drag + Vertical Swipe Guard + Touch ScrollView Child Suppression) ---
    touch_swipe_report = {}
    touch_sub_errors = []
    orig_input_mode = get_input_mode()
    if not is_touch:
        hl.session.set_viewport(int(hl.res["phys_width"]), int(hl.res["phys_height"]), gui_scale=scale, touch_mode=True)
        set_input_mode(1)
    try:
        # 5a. Touch Slider 300ms spring chase + vertical swipe on track outside thumb
        _mount(hl, SettingsTemplate(initialCategory="video", inGame=False), settle=10)
        t_sl, _t_rec = _find_slider_by_spec(min_eq=0.0, max_eq=100.0)
        assert t_sl is not None
        t_sl = _ensure_in_view(t_sl)
        t_path = t_sl["path"]
        hl.click_phys(*_slider_norm_phys(hl, t_sl, 1.0), settle_frames=24)
        tx100, ty_t = _slider_norm_phys(hl, t_sl, 1.0)
        tx25, _ = _slider_norm_phys(hl, t_sl, 0.25)
        hl.session.move_mouse(tx100, ty_t)
        hl.session.mouse_down(tx100, ty_t, button=0)
        hl.step_frames(1)
        hl.session.move_mouse(tx25, ty_t)
        hl.step_frames(1)
        touch_lag_1 = _slider_vis_norm(hl, t_path) - 0.25
        hl.step_frames(22)
        hl.session.mouse_up(tx25, ty_t, button=0)
        hl.step_frames(6)
        assert touch_lag_1 > 0.06, "Touch slider drag did not chase finger with 300ms spring (lag=%.4f)" % touch_lag_1
        assert abs(_slider_vis_norm(hl, t_path) - 0.25) <= 0.025
        assert_visual_native_parity(hl, "fsm12_touch_slider_spring")

        # Vertical swipe (dy=+25px logical) on track outside thumb (x_norm=0.80 while thumb at 0.25)
        v_pre_swipe = _slider_vis_norm(hl, t_path)
        tx80, _ = _slider_norm_phys(hl, t_sl, 0.80)
        tx95, _ = _slider_norm_phys(hl, t_sl, 0.95)
        hl.session.move_mouse(tx80, ty_t)
        hl.session.mouse_down(tx80, ty_t, button=0)
        hl.step_frames(1)
        for step_i in range(1, 6):
            hl.session.move_mouse(tx80, ty_t + (25.0 * step_i / 5.0) * scale)
            hl.step_frames(1)
        hl.session.move_mouse(tx95, ty_t + 25.0 * scale)
        hl.step_frames(2)
        hl.session.mouse_up(tx95, ty_t + 25.0 * scale, button=0)
        hl.step_frames(22)
        v_post_swipe = _slider_vis_norm(hl, t_path)
        touch_swipe_report = {"before": v_pre_swipe, "after": v_post_swipe}
        if abs(v_post_swipe - v_pre_swipe) > 0.02:
            touch_sub_errors.append(
                "Touch vertical swipe (+25px) on track outside thumb hijacked slider value: %.4f -> %.4f"
                % (v_pre_swipe, v_post_swipe)
            )

        # 5b. Touch >5px vertical drag over a child button MUST scroll and suppress child onClick!
        t_clicks = []

        @pr.Component
        def _TouchScrollBtnBoard():
            return pr.Panel(
                style=pr.Style(width="100%", height="100%", padding=20.0),
                children=pr.Panel(
                    key="touch_sv_box",
                    style=pr.Style(width=240.0, height=120.0),
                    children=OreScrollContainer(
                        showScrollbar=True,
                        style=pr.Style(width="100%", height="100%"),
                        children=[
                            _wrap("tsv_btn_%d" % i, OreButton(label="项%d" % i, role="secondary", onClick=lambda idx=i: t_clicks.append(idx)))
                            for i in range(12)
                        ],
                    ),
                ),
            )

        _mount(hl, _TouchScrollBtnBoard(), settle=6)
        tsv_nodes = hl.find_nodes(lambda n: n.get("type") == "scroll_view" and "touch_sv_box__" in (n.get("path") or ""))
        assert tsv_nodes, "Missing touch scroll_view"
        tsv_ctrl = hl.session.context.get_top_screen().GetBaseUIControl(tsv_nodes[0]["path"]).asScrollView()
        btn1 = _find_by_key(hl, "tsv_btn_1", node_type="button")
        assert btn1 is not None
        bx, by = hl.node_center_phys(btn1)
        p0_t = float(tsv_ctrl.GetScrollViewPos() or 0.0)
        hl.drag_phys(bx, by, bx, by - 30.0 * scale, steps=6, settle_frames=4)
        p1_t = float(tsv_ctrl.GetScrollViewPos() or 0.0)
        if p1_t <= p0_t + 5.0:
            touch_sub_errors.append(
                "Touch vertical drag over child button did not scroll: %.2f -> %.2f" % (p0_t, p1_t)
            )
        if len(t_clicks) != 0:
            touch_sub_errors.append(
                "Touch >5px vertical scroll drag wrongly fired child button onClick: %r" % (t_clicks,)
            )
        assert_visual_native_parity(hl, "fsm12_touch_scroll_suppress")
    finally:
        if not is_touch:
            hl.session.set_viewport(int(hl.res["phys_width"]), int(hl.res["phys_height"]), gui_scale=scale, touch_mode=False)
            set_input_mode(orig_input_mode)

    assert not touch_sub_errors, "; ".join(touch_sub_errors)

    return {
        "mode": mode,
        "btn_cancel_reenter_ok": True,
        "step_max_err": round(step_max_err, 4),
        "step_non_discrete_samples": len(step_non_discrete),
        "step_spring_linf": round(snap_linf, 4),
        "p2_middle_tick_ok": True,
        "cont_max_err": round(cont_max_err, 4),
        "pc_scrollbar_drag_delta": pc_scroll_delta,
        "touch_swipe": touch_swipe_report,
    }


# ---------------------------------------------------------------------------
# FSM 13 (Algorithm A5 / Ch4B): Visual == Hitbox Parity Gate
# ---------------------------------------------------------------------------

def _fsm_visual_hitbox_parity(hl, mode="pc"):
    """Verify rendered visual bounds == actual hit_test hitbox across 8 Settings & EditWorld scenes + StepSlider edge clicks."""
    from oreui.templates.settings_screen import SettingsTemplate
    from oreui.templates.worlds_edit import EditWorldTemplate
    from verify_closed_loop import (
        _click_node,
        _click_pack_tab,
        _detect_overlay_scrim_layer,
        _find_visible_buttons,
        _index_tree_with_parents,
        _is_transparent_backdrop_button,
    )

    scale = float(hl.gui_scale)
    vp_w = float(hl.res["phys_width"]) / scale
    vp_h = float(hl.res["phys_height"]) / scale

    def _clip_rect(r, c):
        x0, y0 = float(r[0]), float(r[1])
        x1, y1 = x0 + float(r[2]), y0 + float(r[3])
        if c is not None:
            x0 = max(x0, float(c[0]))
            y0 = max(y0, float(c[1]))
            x1 = min(x1, float(c[0]) + float(c[2]))
            y1 = min(y1, float(c[1]) + float(c[3]))
        x0 = max(0.0, x0)
        y0 = max(0.0, y0)
        x1 = min(vp_w, x1)
        y1 = min(vp_h, y1)
        return (x0, y0, max(0.0, x1 - x0), max(0.0, y1 - y0))

    scenes = [
        ("settings_accessibility", lambda: SettingsTemplate(initialCategory="accessibility", inGame=False), None),
        ("settings_general", lambda: SettingsTemplate(initialCategory="general", inGame=False), None),
        ("settings_video", lambda: SettingsTemplate(initialCategory="video", inGame=False), None),
        ("settings_touch", lambda: SettingsTemplate(initialCategory="touch", inGame=False), None),
        ("ew_general", lambda: EditWorldTemplate(worldId="world-2", initialTab="general"), None),
        ("ew_advanced", lambda: EditWorldTemplate(worldId="world-2", initialTab="advanced"), None),
        ("ew_resource_packs", lambda: EditWorldTemplate(worldId="world-2", initialTab="resource_packs"), "pack_tab_0"),
        ("ew_social_drawer", lambda: EditWorldTemplate(worldId="world-2", initialTab="general"), "social_drawer"),
    ]

    total_controls = 0
    total_inner_pts = 0
    total_outer_pts = 0
    mismatches = []

    for scene_name, builder, extra_action in scenes:
        _mount(hl, builder(), settle=10)
        if extra_action == "pack_tab_0":
            _click_pack_tab(hl, 0)
            hl.step_frames(6)
        elif extra_action == "social_drawer":
            sbtns = _find_visible_buttons(
                hl,
                lambda n: _node_rect_logical(n)[1] <= 12.0
                and _node_rect_logical(n)[0] >= (vp_w - 110.0)
                and _node_rect_logical(n)[2] >= 35.0,
            )
            assert sbtns, "Missing Social header button for %s" % scene_name
            _click_node(hl, sbtns[0], settle_frames=22)
        _park(hl)

        tree = hl.dump_tree()
        by_path, parent_of, clip_of, layer_of = _index_tree_with_parents(tree)
        scrim_layer = _detect_overlay_scrim_layer(by_path, layer_of, vp_w, vp_h)
        rendered = hl.session.get_rendered_rects() or []

        draw_layer_of = {}
        for p_item in by_path:
            dl_sum = 0
            cur_p = p_item
            while cur_p:
                nd_p = by_path.get(cur_p)
                if nd_p is not None:
                    dl_sum += int(nd_p.get("layer") or 0)
                cur_p = parent_of.get(cur_p)
            draw_layer_of[p_item] = dl_sum

        # Collect visible enabled non-occluded interactive controls
        interactive = {}
        higher_occluders = []
        for path, node in by_path.items():
            ntype = node.get("type") or ""
            if ntype not in ("button", "slider", "edit_box"):
                continue
            if not _is_effectively_visible(node):
                continue
            if node.get("enabled", True) is False:
                continue
            if scrim_layer is not None and layer_of.get(path, 0) < scrim_layer:
                continue
            gx, gy, gw, gh = _node_rect_logical(node)
            if gw < 4.0 or gh < 4.0:
                continue
            if _is_transparent_backdrop_button(node, by_path):
                if (
                    "shield_shard_" not in path
                    and "dd_scrim" not in path
                    and "ore_drag_sensor" not in path
                    and "/bar_and_track/" not in path
                    and "/scroll_box/" not in path
                ):
                    c_rect = _clip_rect((gx, gy, gw, gh), clip_of.get(path))
                    if c_rect[2] >= 4.0 and c_rect[3] >= 4.0:
                        higher_occluders.append((
                            path,
                            draw_layer_of.get(path, 0),
                            (c_rect[0], c_rect[1], c_rect[0] + c_rect[2], c_rect[1] + c_rect[3]),
                        ))
                continue
            interactive[path] = {
                "path": path,
                "kind": ntype,
                "rect": (gx, gy, gw, gh),
                "clip": clip_of.get(path),
                "layer": layer_of.get(path, 0),
                "draw_layer": draw_layer_of.get(path, 0),
                "sub_rects": [],
            }

        inter_paths_desc = sorted(interactive.keys(), key=lambda p: -len(p))

        # Group rendered visual sub-rects by owning interactive control C
        for r in rendered:
            rp = r.get("path") or ""
            owner = None
            for cp in inter_paths_desc:
                if rp == cp or rp.startswith(cp + "/"):
                    owner = cp
                    break
            if owner is None:
                continue
            cr = _clip_rect(r.get("rect") or [0, 0, 0, 0], r.get("clip"))
            if cr[2] >= 2.0 and cr[3] >= 2.0:
                interactive[owner]["sub_rects"].append((rp, cr))

        # Compute union B_vis(C) for every control that has visible rendered sub-rects
        active_controls = {}
        for cp, info in interactive.items():
            if not info["sub_rects"]:
                continue
            vx0 = min(sr[1][0] for sr in info["sub_rects"])
            vy0 = min(sr[1][1] for sr in info["sub_rects"])
            vx1 = max(sr[1][0] + sr[1][2] for sr in info["sub_rects"])
            vy1 = max(sr[1][1] + sr[1][3] for sr in info["sub_rects"])
            info["b_vis"] = (vx0, vy0, vx1, vy1)
            active_controls[cp] = info

        def _covered_by_higher(px, py, cur_path, cur_draw_layer):
            for op, oinfo in active_controls.items():
                if op == cur_path:
                    continue
                if oinfo["draw_layer"] > cur_draw_layer:
                    ox0, oy0, ox1, oy1 = oinfo["b_vis"]
                    if ox0 <= px <= ox1 and oy0 <= py <= oy1:
                        return True
            for op, olay, (ox0, oy0, ox1, oy1) in higher_occluders:
                if op == cur_path:
                    continue
                if olay > cur_draw_layer and ox0 <= px <= ox1 and oy0 <= py <= oy1:
                    return True
            return False

        def _in_any_other_bvis(px, py, cur_path):
            for op, oinfo in active_controls.items():
                if op == cur_path:
                    continue
                ox0, oy0, ox1, oy1 = oinfo["b_vis"]
                if ox0 - 0.5 <= px <= ox1 + 0.5 and oy0 - 0.5 <= py <= oy1 + 0.5:
                    return True
            return False

        for cp, info in active_controls.items():
            total_controls += 1
            c_draw_layer = info["draw_layer"]
            c_kind = info["kind"]
            gx, gy, gw, gh = info["rect"]

            # 1. Inner boundary sampling along EVERY rendered sub-rect of C
            sampled_pts = []
            for rp, (rx, ry, rw, rh) in info["sub_rects"]:
                if rw < 3.0 or rh < 3.0:
                    continue
                ins = min(1.5, rw * 0.25, rh * 0.25)
                pts = [
                    (rx + ins, ry + rh * 0.5),
                    (rx + rw - ins, ry + rh * 0.5),
                    (rx + rw * 0.5, ry + ins),
                    (rx + rw * 0.5, ry + rh - ins),
                    (rx + rw * 0.5, ry + rh * 0.5),
                ]
                for px, py in pts:
                    sampled_pts.append((rp, px, py))

            # Explicitly sample Slider leftmost 8px (x1 + 1.5, cy) & rightmost 8px red-box (x2 - 1.5, cy)!
            if c_kind == "slider":
                c_clipped = _clip_rect((gx, gy, gw, gh), info["clip"])
                if c_clipped[2] >= 20.0 and c_clipped[3] >= 6.0:
                    cy_s = c_clipped[1] + c_clipped[3] * 0.5
                    sampled_pts.append((cp + "[left_8px]", c_clipped[0] + 1.5, cy_s))
                    sampled_pts.append((cp + "[right_8px]", c_clipped[0] + c_clipped[2] - 1.5, cy_s))

            for tag, px, py in sampled_pts:
                if _covered_by_higher(px, py, cp, c_draw_layer):
                    continue
                total_inner_pts += 1
                ht = hl.session.hit_test(px, py)
                got_path = ht.get("path") if isinstance(ht, dict) else None
                if got_path is None or (got_path != cp and not got_path.startswith(cp + "/")):
                    mismatches.append({
                        "scene": scene_name,
                        "kind": "inner_miss",
                        "control": cp,
                        "control_kind": c_kind,
                        "sub_rect": tag,
                        "point": [round(px, 2), round(py, 2)],
                        "b_vis": [round(v, 2) for v in info["b_vis"]],
                        "control_rect": [round(v, 2) for v in info["rect"]],
                        "got": got_path,
                    })
                    break

            # 2. Outer sampling (outset = 2.5px outside B_vis(C) for opaque-surface controls;
            #    for flat/transparent-at-rest controls like unselected sidebar nav items & flat header
            #    buttons that only paint inner icon/text until hovered, use union(B_vis, clipped_rect)).
            vx0, vy0, vx1, vy1 = info["b_vis"]
            has_surface_rect = any(
                rp == cp + "/default"
                or rp.startswith(cp + "/default/")
                or rp.startswith(cp + "/slider_bar_default/")
                or rp == cp + "/background"
                for rp, _ in info["sub_rects"]
            )
            if not has_surface_rect:
                cc_x, cc_y, cc_w, cc_h = _clip_rect((gx, gy, gw, gh), info["clip"])
                if cc_w > 0.0 and cc_h > 0.0:
                    vx0 = min(vx0, cc_x)
                    vy0 = min(vy0, cc_y)
                    vx1 = max(vx1, cc_x + cc_w)
                    vy1 = max(vy1, cc_y + cc_h)
            vcx, vcy = (vx0 + vx1) * 0.5, (vy0 + vy1) * 0.5
            outer_pts = [
                ("left", vx0 - 2.5, vcy),
                ("right", vx1 + 2.5, vcy),
                ("top", vcx, vy0 - 2.5),
                ("bottom", vcx, vy1 + 2.5),
            ]
            # Check if C is a full-row labelled radio/checkbox (indicatorSize) where right empty row space is intentional
            is_indicator_row = (
                c_kind == "button"
                and (vx1 - vx0) < gw - 8.0
                and ("radio_" in str((by_path.get(cp + "/default") or {}).get("texture") or "") or "checkbox_" in str((by_path.get(cp + "/default") or {}).get("texture") or ""))
            )
            for side, ox, oy in outer_pts:
                if ox < 1.0 or oy < 1.0 or ox > vp_w - 1.0 or oy > vp_h - 1.0:
                    continue
                if side == "right" and is_indicator_row and ox <= gx + gw:
                    continue
                if _in_any_other_bvis(ox, oy, cp):
                    continue
                total_outer_pts += 1
                ht = hl.session.hit_test(ox, oy)
                got_path = ht.get("path") if isinstance(ht, dict) else None
                if got_path is not None and (got_path == cp or got_path.startswith(cp + "/")):
                    mismatches.append({
                        "scene": scene_name,
                        "kind": "outer_bleed",
                        "control": cp,
                        "control_kind": c_kind,
                        "side": side,
                        "point": [round(ox, 2), round(oy, 2)],
                        "b_vis": [round(v, 2) for v in info["b_vis"]],
                        "control_rect": [round(v, 2) for v in info["rect"]],
                        "got": got_path,
                    })
                    break

    # --- Explicit Edge-Click Test on StepSlider (`GUI 缩放修正`): rightmost 3px & leftmost 3px! ---
    _mount(hl, SettingsTemplate(initialCategory="general", inGame=False), settle=10)
    host = hl.pyreact.host._ACTIVE_HOST[0]
    if host is None and hl.pyreact.navigator.top is not None:
        host = hl.pyreact.navigator.top._host
    step_sl = None
    for path, rec in getattr(host, "_ore_slider_records", {}).items():
        if int(rec.get("steps", 1)) == 5 and abs(float(rec.get("min", 0.0)) - (-2.0)) < 1e-4:
            n = hl.node_by_path(path)
            if n is not None and _is_effectively_visible(n):
                step_sl = n
                break
    assert step_sl is not None, "Missing StepSlider 'GUI 缩放修正' for edge-click test"
    sgx, sgy, sgw, sgh = _node_rect_logical(step_sl)
    if sgy < 36.0 or (sgy + sgh) > (vp_h - 36.0):
        svs = [n for n in hl.find_nodes(lambda x: x.get("type") == "scroll_view" and _is_effectively_visible(x)) if _node_rect_logical(n)[2] >= vp_w * 0.40]
        if svs:
            sv = hl.session.context.get_top_screen().GetBaseUIControl(svs[0]["path"]).asScrollView()
            sv.SetScrollViewPos(max(0.0, float(sv.GetScrollViewPos() or 0.0) + (sgy - vp_h * 0.45)))
            hl.step_frames(3)
            step_sl = hl.node_by_path(step_sl["path"])
            sgx, sgy, sgw, sgh = _node_rect_logical(step_sl)
    sp = step_sl["path"]
    cy_log = sgy + sgh * 0.5

    # Click rightmost 3px (x2 - 3.0, cy) -> MUST move slider to 1.0!
    hl.click_phys(*hl.logical_to_phys(sgx + sgw - 3.0, cy_log), settle_frames=24)
    v_right = _slider_vis_norm(hl, sp)
    assert abs(v_right - 1.0) <= 0.015, "Clicking rightmost 3px of StepSlider did not reach 1.0: got %.4f" % v_right
    assert_visual_native_parity(hl, "fsm13_step_right_3px")

    # Click leftmost 3px (x1 + 3.0, cy) -> MUST move slider to 0.0!
    hl.click_phys(*hl.logical_to_phys(sgx + 3.0, cy_log), settle_frames=24)
    v_left = _slider_vis_norm(hl, sp)
    assert abs(v_left - 0.0) <= 0.015, "Clicking leftmost 3px of StepSlider did not reach 0.0: got %.4f" % v_left
    assert_visual_native_parity(hl, "fsm13_step_left_3px")

    assert not mismatches, (
        "Visual == Hitbox parity (Ch4B) failed with %d mismatches across %d controls: %r"
        % (len(mismatches), total_controls, mismatches[:10])
    )
    return {
        "scenes_checked": len(scenes),
        "controls_checked": total_controls,
        "inner_points": total_inner_pts,
        "outer_points": total_outer_pts,
        "step_edge_clicks_ok": True,
        "mismatches": 0,
    }


# ---------------------------------------------------------------------------
# FSM 14 (Rule R4): Registry-Driven Global Runtime State Remount Coherence Gate
# ---------------------------------------------------------------------------

# Declarative registry of ALL global runtime state getters/setters across
# `oreui/core/metrics.py`, `oreui/core/_notifications.py`, `oreui/core/sound.py`,
# and `oreui/core/theme.py` that persist across screen unmount/remount.
# Module/attribute names are resolved dynamically per session because
# `OreUiHeadlessSession` purges `oreui.*` between modes.
_GLOBAL_RUNTIME_STATE_REGISTRY = (
    {
        "id": "screen_animations",
        "module": "oreui.core.metrics",
        "getter": "get_screen_animations_preference",
        "setter": "set_animations_enabled",
        "initial": True,
        "mutated": False,
        "ui_binding": "settings_anim_switch",
    },
    {
        "id": "notification_duration_preset",
        "module": "oreui.core._notifications",
        "getter": "get_notification_duration_preset",
        "setter": "set_notification_duration_preset",
        "initial": 0,
        "mutated": 2,
        "ui_binding": "settings_notif_duration",
    },
    {
        "id": "notification_duration_ms",
        "module": "oreui.core._notifications",
        "getter": "get_notification_duration_ms",
        "setter": "set_notification_duration_ms",
        "initial": 3000.0,
        "mutated": 10000.0,
        "ui_binding": "snackbar_default_duration",
    },
    {
        "id": "animations_frozen",
        "module": "oreui.core.metrics",
        "getter": "are_animations_frozen",
        "setter": "set_animations_frozen",
        "initial": False,
        "mutated": True,
        "ui_binding": "frozen_preserves_user_pref",
    },
    {
        "id": "calibration_scale",
        "module": "oreui.core.metrics",
        "getter": "get_calibration_scale",
        "setter": "set_calibration_scale",
        "initial": 1.0,
        "mutated": 1.25,
        "ui_binding": "rem_calibration",
    },
    {
        "id": "oracle_mode",
        "module": "oreui.core.metrics",
        "getter": "is_oracle_mode",
        "setter": "set_oracle_mode",
        "initial": False,
        "mutated": True,
        "ui_binding": "oracle_backdrop",
    },
    {
        "id": "sound_enabled",
        "module": "oreui.core.sound",
        "getter": "is_sound_enabled",
        "setter": "set_sound_enabled",
        "initial": True,
        "mutated": False,
        "ui_binding": "sound_playback_gate",
    },
    {
        "id": "active_theme",
        "module": "oreui.core.theme",
        "getter": "get_active_theme",
        "setter": "set_active_theme",
        "initial": "vanilla",
        "mutated": "realms",
        "ui_binding": None,
    },
)


def _fsm_remount_global_coherence(hl, mode="pc"):
    """Rule R4: Declarative registry-driven unmount -> remount global state coherence gate."""
    pr = hl.pyreact
    import importlib
    from oreui.core._notifications import (
        get_active_snackbar,
        get_notification_duration_ms,
        get_notification_duration_preset,
        queue_snackbar,
        reset_notification_queues,
    )
    from oreui.core.metrics import (
        are_animations_enabled,
        get_oracle_backdrop,
        get_screen_animations_preference,
        rem,
        set_oracle_backdrop,
    )
    from oreui.core.sound import play_sound
    from oreui.templates.settings_screen import SettingsTemplate

    scale = float(hl.gui_scale)
    vp_w = float(hl.res["phys_width"]) / scale
    vp_h = float(hl.res["phys_height"]) / scale

    def _unmount_to_blank():
        _mount(hl, pr.Panel(style=pr.Style(width="100%", height="100%")), settle=4)

    def _scroll_node_into_view(node):
        gx, gy, _gw, gh = _node_rect_logical(node)
        if gy < 36.0 or (gy + gh) > (vp_h - 24.0):
            svs = [
                n for n in hl.find_nodes(lambda x: x.get("type") == "scroll_view" and _is_effectively_visible(x))
                if _node_rect_logical(n)[2] >= vp_w * 0.40
            ]
            if svs:
                svs.sort(key=lambda n: -_node_rect_logical(n)[2])
                sv = hl.session.context.get_top_screen().GetBaseUIControl(svs[0]["path"]).asScrollView()
                sv.SetScrollViewPos(max(0.0, float(sv.GetScrollViewPos() or 0.0) + (gy - vp_h * 0.45)))
                hl.step_frames(3)
        return hl.node_by_path(node["path"])

    def _find_settings_switch(key_marker):
        def _pick():
            cands = hl.find_nodes(
                lambda n: n.get("type") == "button"
                and _is_effectively_visible(n)
                and key_marker in (n.get("path") or "")
                and 26.0 <= _node_rect_logical(n)[2] <= 34.0
                and 14.0 <= _node_rect_logical(n)[3] <= 18.0
            )
            return cands[0] if cands else None

        sw = _pick()
        if sw is None:
            hl.step_frames(12)  # allow progressive hydration of below-fold settings rows
            sw = _pick()
        assert sw is not None, "Missing OreSwitch %r on Settings" % (key_marker,)
        sw = _scroll_node_into_view(sw) or _pick()
        def_node = hl.node_by_path(sw["path"] + "/default")
        def_tex = str((def_node or {}).get("texture") or "")
        assert ("switch_on" in def_tex) or ("switch_off" in def_tex), (
            "Unexpected OreSwitch /default texture for %s: %r" % (key_marker, def_tex)
        )
        return sw, ("switch_on" in def_tex), def_tex

    def _check_notif_duration_ui(expected_preset, in_game, phase):
        _mount(hl, SettingsTemplate(initialCategory="accessibility", inGame=in_game), settle=12)
        dur_btns = hl.find_nodes(
            lambda x: x.get("type") == "button"
            and "cw_op_acc_notif_duration__" in (x.get("path") or "")
        )
        if not dur_btns:
            hl.step_frames(10)
            dur_btns = hl.find_nodes(
                lambda x: x.get("type") == "button"
                and "cw_op_acc_notif_duration__" in (x.get("path") or "")
            )
        assert dur_btns, "Missing cw_op_acc_notif_duration controls (inGame=%r, phase=%s)" % (in_game, phase)
        sel_segs = [
            b["path"].rsplit("/", 1)[-1].split("__", 1)[0]
            for b in dur_btns
            if "segment_selected" in str((hl.node_by_path(b["path"] + "/default") or {}).get("texture") or "")
        ]
        exp_seg = "seg_%d" % int(expected_preset)
        assert sel_segs == [exp_seg], (
            "R4 FAIL (inGame=%r, %s): acc-notif-duration expected %r, got %r"
            % (in_game, phase, [exp_seg], sel_segs)
        )
        exp_ms = {0: 3000.0, 1: 10000.0, 2: 30000.0}[int(expected_preset)]
        assert abs(get_notification_duration_ms() - exp_ms) < 1.0, (
            "R4 FAIL (%s): notification_duration_ms expected %.1f, got %.1f"
            % (phase, exp_ms, get_notification_duration_ms())
        )

    def _verify_ui_binding(binding, expected_val, phase):
        if binding == "settings_anim_switch":
            # Verify BOTH main-menu (inGame=False) and in-game (inGame=True) Settings hydrate accurately,
            # plus mirrored Video tab (`vid-screen-anim`)!
            for in_game in (False, True):
                _mount(hl, SettingsTemplate(initialCategory="accessibility", inGame=in_game), settle=12)
                _sw, is_on, tex = _find_settings_switch("cw_bl_acc_screen_anim__")
                assert is_on == bool(expected_val), (
                    "R4 FAIL (inGame=%r, %s): acc-screen-anim visual=%r != expected=%r (tex=%r)"
                    % (in_game, phase, is_on, expected_val, tex)
                )
                assert are_animations_enabled() == bool(expected_val), (
                    "R4 FAIL (inGame=%r, %s): are_animations_enabled()=%r != expected=%r"
                    % (in_game, phase, are_animations_enabled(), expected_val)
                )
            _mount(hl, SettingsTemplate(initialCategory="video", inGame=False), settle=12)
            _vsw, vis_on, vtex = _find_settings_switch("cw_bl_vid_screen_anim__")
            assert vis_on == bool(expected_val), (
                "R4 FAIL (%s): mirrored vid-screen-anim visual=%r != expected=%r (tex=%r)"
                % (phase, vis_on, expected_val, vtex)
            )
            assert_visual_native_parity(hl, "fsm14_anim_%s" % phase)
        elif binding == "settings_notif_duration":
            for in_game in (False, True):
                _check_notif_duration_ui(expected_val, in_game=in_game, phase=phase)
            assert_visual_native_parity(hl, "fsm14_notif_%s" % phase)
        elif binding == "snackbar_default_duration":
            reset_notification_queues()
            # Keep duration_ms intact after reset by checking directly on a queued snackbar
            mod_n = importlib.import_module("oreui.core._notifications")
            mod_n.set_notification_duration_ms(expected_val)
            queue_snackbar("r4_dur_probe")
            active = get_active_snackbar()
            exp_dur = mod_n.compute_snackbar_duration_ms("r4_dur_probe")
            assert active is not None and abs(float(active["duration_ms"]) - float(exp_dur)) < 1.0, (
                "R4 FAIL (%s): queued snackbar duration_ms=%r != %.1f" % (phase, active, float(exp_dur))
            )
            exp_preset = 0 if float(expected_val) < 6000.0 else (1 if float(expected_val) < 20000.0 else 2)
            assert get_notification_duration_preset() == exp_preset
            mod_n.clear_snackbars()
        elif binding == "frozen_preserves_user_pref":
            assert get_screen_animations_preference() is True, (
                "R4 FAIL (%s): animations_frozen mutated user preference!" % phase
            )
            assert are_animations_enabled() == (not bool(expected_val)), (
                "R4 FAIL (%s): are_animations_enabled()=%r inconsistent with frozen=%r"
                % (phase, are_animations_enabled(), expected_val)
            )
            _mount(hl, SettingsTemplate(initialCategory="accessibility", inGame=False), settle=12)
            _sw, is_on, tex = _find_settings_switch("cw_bl_acc_screen_anim__")
            assert is_on is True, (
                "R4 FAIL (%s): static animations_frozen=%r wrongly flipped user acc-screen-anim switch OFF (tex=%r)!"
                % (phase, expected_val, tex)
            )
        elif binding == "rem_calibration":
            assert abs(rem(1.0) - 5.0 * float(expected_val)) < 1e-4, (
                "R4 FAIL (%s): rem(1.0)=%.4f != %.4f" % (phase, rem(1.0), 5.0 * float(expected_val))
            )
        elif binding == "oracle_backdrop":
            if expected_val:
                assert get_oracle_backdrop() == (0.2, 0.2, 0.2, 1.0), (
                    "R4 FAIL (%s): oracle backdrop lost across remount: %r" % (phase, get_oracle_backdrop())
                )
        elif binding == "sound_playback_gate":
            hl.clear_sounds()
            play_sound("random.click")
            got_snds = hl.sounds(clear=True)
            if expected_val:
                assert len(got_snds) == 1, "R4 FAIL (%s): sound_enabled=True expected 1 sound, got %d" % (phase, len(got_snds))
            else:
                assert len(got_snds) == 0, "R4 FAIL (%s): sound_enabled=False leaked %d sound(s)" % (phase, len(got_snds))

    def _values_equal(a, b):
        if isinstance(b, float):
            return abs(float(a) - float(b)) < 1e-4
        return a == b

    # Snapshot all original values so `finally` restores everything identically!
    resolved = []
    originals = []
    for spec in _GLOBAL_RUNTIME_STATE_REGISTRY:
        mod = importlib.import_module(spec["module"])
        getter = getattr(mod, spec["getter"])
        setter = getattr(mod, spec["setter"])
        resolved.append((spec, getter, setter))
        originals.append((spec, getter(), get_oracle_backdrop() if spec["id"] == "oracle_mode" else None))

    verified_ids = []
    try:
        # Start from clean defaults for all registered states
        for spec, _getter, setter in resolved:
            if spec["id"] == "oracle_mode":
                setter(spec["initial"], None)
            else:
                setter(spec["initial"])

        for spec, getter, setter in resolved:
            sid = spec["id"]
            init_v = spec["initial"]
            mut_v = spec["mutated"]
            ui_bind = spec.get("ui_binding")

            # Step 1: Initial check (runtime + UI)
            cur0 = getter()
            assert _values_equal(cur0, init_v), "R4 initial mismatch on %s: got %r != %r" % (sid, cur0, init_v)
            _verify_ui_binding(ui_bind, init_v, sid + "_init")

            # Step 2: Mutate (exercise real UI click for `screen_animations` on top of setter path!)
            if sid == "screen_animations":
                _mount(hl, SettingsTemplate(initialCategory="accessibility", inGame=False), settle=12)
                sw_btn, sw_on0, _t0 = _find_settings_switch("cw_bl_acc_screen_anim__")
                assert sw_on0 is True
                hl.click_phys(*hl.node_center_phys(sw_btn), settle_frames=16)
            elif sid == "oracle_mode":
                setter(mut_v, (0.2, 0.2, 0.2, 1.0))
            else:
                setter(mut_v)
            cur_m = getter()
            assert _values_equal(cur_m, mut_v), "R4 mutate mismatch on %s: got %r != %r" % (sid, cur_m, mut_v)

            # Step 3: Full unmount -> remount -> assert mutated runtime & UI coherence!
            _unmount_to_blank()
            cur_after = getter()
            assert _values_equal(cur_after, mut_v), (
                "R4 FAIL: %s reset across unmount/remount (%r != %r)" % (sid, cur_after, mut_v)
            )
            _verify_ui_binding(ui_bind, mut_v, sid + "_remount_mutated")

            # Step 4: Restore -> unmount -> remount -> assert restored runtime & UI coherence!
            if sid == "screen_animations":
                _mount(hl, SettingsTemplate(initialCategory="accessibility", inGame=False), settle=12)
                sw_btn2, sw_on2, _t2 = _find_settings_switch("cw_bl_acc_screen_anim__")
                assert sw_on2 is False
                hl.click_phys(*hl.node_center_phys(sw_btn2), settle_frames=6)
            elif sid == "oracle_mode":
                setter(init_v, None)
            else:
                setter(init_v)
            _unmount_to_blank()
            cur_rest = getter()
            assert _values_equal(cur_rest, init_v), (
                "R4 FAIL: %s failed restore across remount (%r != %r)" % (sid, cur_rest, init_v)
            )
            _verify_ui_binding(ui_bind, init_v, sid + "_remount_restored")
            verified_ids.append(sid)
    finally:
        for (spec, orig_val, orig_bg), (_s2, _g, setter) in zip(originals, resolved):
            if spec["id"] == "oracle_mode":
                setter(orig_val, orig_bg)
                set_oracle_backdrop(orig_bg)
            else:
                setter(orig_val)
        reset_notification_queues()

    return {
        "mode": mode,
        "registry_items_verified": len(verified_ids),
        "registry_ids": verified_ids,
        "ingame_settings_verified": True,
    }


# ---------------------------------------------------------------------------
# FSM 15 (M4): Cross-Layer Hover-Occlusion, Full-Overlay Graph & Pass-Through Gate
# ---------------------------------------------------------------------------

def _collect_hovered_logical_controls(hl):
    """Return `(all_hovered_set, by_path, layer_of)` merging slider sensors into their owning slider."""
    from verify_closed_loop import _index_tree_with_parents

    host = hl.pyreact.host._ACTIVE_HOST[0]
    if host is None and hl.pyreact.navigator.top is not None:
        host = hl.pyreact.navigator.top._host
    tree = hl.dump_tree()
    by_path, _parent_of, _clip_of, layer_of = _index_tree_with_parents(tree)

    hovered = set()
    for path, node in by_path.items():
        if node.get("type") != "button" or not _is_effectively_visible(node):
            continue
        hv = by_path.get(path + "/hover")
        if hv is not None and bool(hv.get("visible", False)):
            if path.endswith("/ore_thumb_sensor") or path.endswith("/ore_drag_sensor"):
                hovered.add(path.rsplit("/", 1)[0])
            else:
                hovered.add(path)

    for spath, rec in list(getattr(host, "_ore_slider_records", {}).items()):
        snode = by_path.get(spath)
        if snode is None or not _is_effectively_visible(snode):
            continue
        hb = by_path.get(spath + "/slider_bar_hover")
        if bool(rec.get("hovered")) or (hb is not None and _is_effectively_visible(hb)):
            hovered.add(spath)

    return hovered, by_path, layer_of


def _audit_oreui_json_overlay_integrity():
    """Static M4 Gate: zero `hover_enabled: false`, intact hover consumption & zero layer inversion."""
    from oreui.tokens.spacing import LAYERS

    oreui_json_path = _to_unicode_path(os.path.join(_OREUI_REPO, "resource_pack", "ui", "OreUI.json"))
    with io.open(oreui_json_path, "r", encoding="utf-8") as fp:
        oreui_doc = json.load(fp)

    bad_hover_disabled = []

    def _walk_json(obj, jpath=""):
        if isinstance(obj, dict):
            if obj.get("hover_enabled") is False:
                bad_hover_disabled.append(jpath)
            for k, v in obj.items():
                _walk_json(v, jpath + "/" + unicode(k))
        elif isinstance(obj, list):
            for idx, v in enumerate(obj):
                _walk_json(v, jpath + ("[%d]" % idx))

    _walk_json(oreui_doc)
    assert len(bad_hover_disabled) == 0, (
        "M4 Static Gate FAIL: OreUI.json contains forbidden 'hover_enabled: false' on %r" % (bad_hover_disabled,)
    )

    def _find_top_template(prefix):
        for k, v in oreui_doc.items():
            if k == prefix or k.startswith(prefix + "@"):
                return k, v
        return None, None

    def _child_map(tmpl_obj):
        out = {}
        for item in (tmpl_obj or {}).get("controls") or ():
            if isinstance(item, dict):
                for ck, cv in item.items():
                    base = ck.split("@", 1)[0]
                    out[base] = cv
        return out

    # Verify all button / shield / scrim / sensor templates preserve hover consumption & valid layer order
    checked_templates = []
    for tname in ("pressable", "navigation_unselected", "navigation_selected", "input_sensor", "slider_sensor", "slider_thumb_sensor"):
        tk, tv = _find_top_template(tname)
        assert tv is not None, "M4 Static Gate FAIL: missing required OreUI.json template %r" % (tname,)
        assert tv.get("consume_hover_events") is not False, (
            "M4 Static Gate FAIL: template %r disables consume_hover_events (scrim/button hover leak!)" % (tk,)
        )
        assert tv.get("hover_enabled") is not False, (
            "M4 Static Gate FAIL: template %r disables hover_enabled!" % (tk,)
        )
        if tname in ("pressable", "navigation_unselected", "navigation_selected"):
            cm = _child_map(tv)
            assert "content" in cm and all(st in cm for st in ("default", "hover", "pressed")), (
                "M4 Static Gate FAIL: template %r missing state/content children: %r" % (tk, sorted(cm.keys()))
            )
            c_layer = int(cm["content"].get("layer", 0))
            for st in ("default", "hover", "pressed"):
                st_layer = int(cm[st].get("layer", 0))
                assert c_layer > st_layer, (
                    "M4 Static Gate FAIL: template %r layer inversion content(%d) <= %s(%d)" % (tk, c_layer, st, st_layer)
                )
        checked_templates.append(tname)

    # Verify slider sensor hierarchy (ore_thumb_sensor > ore_drag_sensor > slider_box)
    _sk, sv = _find_top_template("slider")
    assert sv is not None, "M4 Static Gate FAIL: missing OreUI.json slider template"
    scm = _child_map(sv)
    _tsk, tsv = _find_top_template("slider_thumb_sensor")
    _dsk, dsv = _find_top_template("slider_sensor")
    sb_layer = int((scm.get("slider_box") or {}).get("layer", 0))
    ds_layer = int((scm.get("ore_drag_sensor") or {}).get("layer", dsv.get("layer", 0)))
    ts_layer = int((scm.get("ore_thumb_sensor") or {}).get("layer", tsv.get("layer", 0)))
    assert ts_layer > ds_layer > sb_layer, (
        "M4 Static Gate FAIL: slider layer inversion thumb(%d) / drag(%d) / box(%d)" % (ts_layer, ds_layer, sb_layer)
    )

    # Verify input sensor sits above centering_panel & borders on all editable input templates
    _isk, isv = _find_top_template("input_sensor")
    is_layer = int(isv.get("layer", 0))
    for iname in ("input", "search_input", "multiline_input"):
        _ik, iv = _find_top_template(iname)
        assert iv is not None, "M4 Static Gate FAIL: missing OreUI.json template %r" % (iname,)
        icm = _child_map(iv)
        cp_layer = int((icm.get("centering_panel") or {}).get("layer", 0))
        foc_layer = int((icm.get("focused") or {}).get("layer", 0))
        def_layer = int((icm.get("default") or {}).get("layer", 0))
        eff_is_layer = int((icm.get("ore_input_sensor") or {}).get("layer", is_layer))
        assert eff_is_layer > cp_layer > foc_layer > def_layer, (
            "M4 Static Gate FAIL: %s layer inversion sensor(%d) > center(%d) > focused(%d) > default(%d)"
            % (iname, eff_is_layer, cp_layer, foc_layer, def_layer)
        )

    # Verify global LAYERS budget monotonicity (scrollbars NEVER pierce dropdown/drawer/modal/toast!)
    layer_order = ("flow", "flow_raised", "badge", "top_shadow", "scrollbar", "sticky", "dropdown", "tooltip", "drawer", "modal_base", "toast")
    vals = [int(LAYERS[k]) for k in layer_order]
    for idx in range(len(vals) - 1):
        assert vals[idx] < vals[idx + 1], (
            "M4 Static Gate FAIL: LAYERS inversion %s(%d) >= %s(%d)"
            % (layer_order[idx], vals[idx], layer_order[idx + 1], vals[idx + 1])
        )
    return {"templates_checked": len(checked_templates), "layers_monotonic": True}


_REAL_OVERLAY_SPECS = (
    {"id": "settings_creative_modal", "bg_marker": "settings_main_shell__", "needs_narrow_vp": False, "has_scrim_shield": True},
    {"id": "settings_reset_modal", "bg_marker": "settings_main_shell__", "needs_narrow_vp": False, "has_scrim_shield": True},
    {"id": "ew_delete_modal", "bg_marker": "ew_main_shell__", "needs_narrow_vp": False, "has_scrim_shield": True},
    {"id": "ew_social_drawer", "bg_marker": "ew_main_shell__", "needs_narrow_vp": False, "has_scrim_shield": True},
    {"id": "ew_simdist_dropdown", "bg_marker": "ew_main_shell__", "needs_narrow_vp": True, "has_scrim_shield": True},
    {"id": "settings_gamma_subpage", "bg_marker": "settings_main_shell__", "needs_narrow_vp": False, "has_scrim_shield": False},
)


def _fsm_cross_layer_hover_occlusion(hl, mode="pc"):
    """M4 Gate: Static OreUI.json audit + Synthetic Coexistence Board + 6 Real Checkpoint A Overlays + Snackbar/Toast Pass-Through."""
    pr = hl.pyreact
    is_touch = (mode == "touch")
    from oreui.components.button import OreButton
    from oreui.components.inputs import OreSlider, OreStepSlider, OreTextField
    from oreui.components.overlays import OreDrawer, OreModal, OreSnackbarHost, OreToastHost
    from oreui.core._notifications import queue_snackbar, queue_toast, reset_notification_queues
    from oreui.core._portal import use_navigation_stack
    from oreui.core._scroll import OreScrollContainer
    from oreui.core.metrics import invalidate_metrics_cache
    from oreui.templates.settings_screen import SettingsTemplate
    from oreui.templates.worlds_edit import EditWorldTemplate
    from verify_closed_loop import _find_visible_buttons, _index_tree_with_parents, _scroll_right_pane

    # --- 0. Static OreUI.json + LAYERS Budget Integrity Gate ---
    static_meta = _audit_oreui_json_overlay_integrity()

    scale = float(hl.gui_scale)
    vp_w = float(hl.res["phys_width"]) / scale
    vp_h = float(hl.res["phys_height"]) / scale

    def _assert_overlay_layer_integrity(bg_marker, has_scrim_shield, tag):
        tree = hl.dump_tree()
        by_path, _parent_of, _clip_of, layer_of = _index_tree_with_parents(tree)
        bg_layers = []
        shield_layers = []
        overlay_btn_layers = []
        for path, node in by_path.items():
            if not _is_effectively_visible(node):
                continue
            ntype = node.get("type") or ""
            lay = int(layer_of.get(path, 0))
            if bg_marker in path:
                if ntype in ("button", "slider", "edit_box"):
                    bg_layers.append(lay)
            elif ntype == "button":
                if "shield_shard_" in path or "dd_scrim__" in path:
                    shield_layers.append(lay)
                else:
                    overlay_btn_layers.append(lay)
        if has_scrim_shield:
            assert shield_layers, "%s: M4 FAIL missing active OreTouchShield/scrim guard button!" % tag
            max_shield = max(shield_layers)
            if bg_layers:
                assert max_shield > max(bg_layers), (
                    "%s: M4 FAIL shield layer inversion (shield=%d <= max_bg=%d)" % (tag, max_shield, max(bg_layers))
                )
            if overlay_btn_layers:
                assert min(overlay_btn_layers) >= min(shield_layers), (
                    "%s: M4 FAIL overlay button hidden below shield (min_btn=%d < min_shield=%d)"
                    % (tag, min(overlay_btn_layers), min(shield_layers))
                )
        else:
            # Fullscreen slide subpage (Gamma): underlying shell must be hidden/slid off-screen and subpage layer >= 500
            gamma_nodes = [
                int(layer_of.get(p, 0)) for p, n in by_path.items()
                if _is_effectively_visible(n) and ("gamma_fullscreen__" in p or "gamma_slide_wrap__" in p)
            ]
            assert gamma_nodes and max(gamma_nodes) >= 500, (
                "%s: M4 FAIL gamma subpage overlay missing or layer < 500 (%r)" % (tag, gamma_nodes)
            )
            assert not bg_layers, (
                "%s: M4 FAIL underlying settings_main_shell interactive controls still visible behind settled Gamma subpage!"
                % tag
            )

    def _assert_sweep_zero_leak(sweep_pts, bg_marker, tracked_bg_crops, sweep_tag):
        max_global_hov = 0
        for (lx, ly, ptag) in sweep_pts:
            if not is_touch:
                hl.session.move_mouse(*hl.logical_to_phys(lx, ly))
                hl.step_frames(1)
                hovered, _by_p, _lay = _collect_hovered_logical_controls(hl)
                if len(hovered) > max_global_hov:
                    max_global_hov = len(hovered)
                assert len(hovered) <= 1, (
                    "%s (%s @ %.1f,%.1f): M4 FAIL globally hovered_count=%d > 1: %r"
                    % (sweep_tag, ptag, lx, ly, len(hovered), sorted(hovered))
                )
                bg_leaks = [p for p in hovered if bg_marker in p]
                assert len(bg_leaks) == 0, (
                    "%s (%s @ %.1f,%.1f): M4 FAIL underlying control leaked hover: %r"
                    % (sweep_tag, ptag, lx, ly, bg_leaks)
                )
                if tracked_bg_crops:
                    fr_now = hl.session.render_rgba_fast(draw_placeholders=False, force_full=True)
                    for cname, (x0, y0, x1, y1, base_buf) in tracked_bg_crops.items():
                        now_buf = _crop_rgba_bytes(fr_now, x0, y0, x1, y1)
                        dp = _diff_pixel_count(base_buf, now_buf, thr=2)
                        assert dp == 0, (
                            "%s (%s @ %.1f,%.1f): M4 FAIL underlying crop %r changed %d px!"
                            % (sweep_tag, ptag, lx, ly, cname, dp)
                        )
            # In BOTH PC/compact_4x AND Touch: hit_test MUST NEVER resolve into an underlying bg_marker control!
            ht = hl.session.hit_test(lx, ly)
            ht_path = (ht.get("path") or "") if isinstance(ht, dict) else ""
            assert bg_marker not in ht_path, (
                "%s (%s @ %.1f,%.1f): M4 FAIL hit_test leaked through overlay to underlying %r!"
                % (sweep_tag, ptag, lx, ly, ht_path)
            )
        return max_global_hov

    # --- Part A: Responsive Synthetic Coexistence Board (fits 480x270 compact_4x & 630x360!) ---
    syn_bg_clicks = []
    side_btn_w = min(130.0, max(84.0, vp_w * 0.22))

    @pr.Component
    def _CoexistBoard():
        use_navigation_stack(allow_navigator_pop=False)
        overlay, set_overlay = pr.use_state("none")
        sv, set_sv = pr.use_state(50.0)
        stv, set_stv = pr.use_state(1)
        txt, set_txt = pr.use_state("Coexist")
        return pr.Panel(
            style=pr.Style(width="100%", height="100%"),
            children=[
                pr.Panel(
                    key="m4_bg_root",
                    style=pr.Style(width="100%", height="100%", padding=6.0, flexDirection=pr.FlexDirection.column, gap=4.0),
                    children=[
                        pr.Panel(
                            style=pr.Style(width="100%", flexDirection=pr.FlexDirection.row, gap=6.0),
                            children=[
                                _wrap("m4_bg_btn_left", OreButton(label="底层左", role="primary", onClick=lambda: syn_bg_clicks.append("left"), style=pr.Style(width=side_btn_w))),
                                _wrap("m4_bg_btn_mid", OreButton(label="底层中", role="secondary", onClick=lambda: syn_bg_clicks.append("mid"), style=pr.Style(flexGrow=1))),
                                _wrap("m4_bg_btn_right", OreButton(label="底层右", role="destructive", onClick=lambda: syn_bg_clicks.append("right"), style=pr.Style(width=side_btn_w))),
                            ],
                        ),
                        pr.Panel(
                            style=pr.Style(flexDirection=pr.FlexDirection.row, gap=6.0),
                            children=[
                                _wrap("m4_open_modal", OreButton(label="开弹窗", role="secondary", onClick=lambda: set_overlay("modal"))),
                                _wrap("m4_open_drawer", OreButton(label="开抽屉", role="secondary", onClick=lambda: set_overlay("drawer"))),
                            ],
                        ),
                        pr.Panel(
                            key="m4_bg_slider", style=pr.Style(width="100%"),
                            children=OreSlider(title="底层滑块", value=sv, minValue=0, maxValue=100, step=1, onChange=set_sv),
                        ),
                        pr.Panel(
                            key="m4_bg_step", style=pr.Style(width="100%"),
                            children=OreStepSlider(title="底层步进", options=[("一", 0), ("二", 1), ("三", 2), ("四", 3)], value=stv, onChange=set_stv),
                        ),
                        pr.Panel(
                            key="m4_bg_tf", style=pr.Style(width="100%"),
                            children=OreTextField(label="底层输入", value=txt, onChange=set_txt),
                        ),
                        pr.Panel(
                            key="m4_bg_scroll", style=pr.Style(width="100%", height=44.0, flexShrink=0),
                            children=OreScrollContainer(
                                showScrollbar=True,
                                style=pr.Style(width="100%", height="100%"),
                                children=[
                                    _wrap("m4_sc_btn_%d" % i, OreButton(label="列表项 %d" % i, role="neutral", onClick=lambda idx=i: syn_bg_clicks.append("sc_%d" % idx), style=pr.Style(width="100%")))
                                    for i in range(6)
                                ],
                            ),
                        ),
                    ],
                ),
                pr.Panel(
                    key="m4_overlay_root",
                    style=pr.Style(position=pr.Position.absolute, left=0, top=0, width="100%", height="100%", zIndex=600),
                    children=[
                        OreModal(
                            open=(overlay == "modal"),
                            title="M4 弹窗测试",
                            onClose=lambda: set_overlay("none"),
                            footer=[
                                _wrap("m4_modal_cancel", OreButton(label="取消", role="secondary", onClick=lambda: set_overlay("none"), style=pr.Style(width=90.0))),
                                _wrap("m4_modal_ok", OreButton(label="确认", role="primary", onClick=lambda: set_overlay("none"), style=pr.Style(width=90.0))),
                            ],
                            children=pr.Panel(style=pr.Style(height=36.0)),
                        ),
                        OreDrawer(
                            open=(overlay == "drawer"),
                            title="M4 抽屉测试",
                            onClose=lambda: set_overlay("none"),
                            children=[
                                _wrap("m4_drawer_btn", OreButton(label="抽屉按钮", role="primary", onClick=lambda: None)),
                                pr.Panel(style=pr.Style(height=120.0)),
                            ],
                        ),
                    ],
                ),
            ],
        )

    _mount(hl, _CoexistBoard(), settle=6)

    # A1. Open Synthetic Modal -> layer integrity + hover/hit_test sweep + scrim click non-leak
    hl.click_phys(*hl.node_center_phys(_find_by_key(hl, "m4_open_modal", node_type="button")), settle_frames=4)
    _park(hl)
    _assert_overlay_layer_integrity("m4_bg_root__", True, "m4_synthetic_modal")
    cancel_btn = _find_by_key(hl, "m4_modal_cancel", node_type="button")
    ok_btn = _find_by_key(hl, "m4_modal_ok", node_type="button")
    assert cancel_btn is not None and ok_btn is not None, "M4 Synthetic Modal buttons missing!"
    cbx, cby, cbw, cbh = _node_rect_logical(cancel_btn)
    obx, oby, obw, obh = _node_rect_logical(ok_btn)

    bg_left = _find_by_key(hl, "m4_bg_btn_left", node_type="button")
    bg_right = _find_by_key(hl, "m4_bg_btn_right", node_type="button")
    bg_sl = hl.find_nodes(lambda n: n.get("type") == "slider" and "m4_bg_slider__" in (n.get("path") or ""))[0]
    bg_step = hl.find_nodes(lambda n: n.get("type") == "slider" and "m4_bg_step__" in (n.get("path") or ""))[0]
    modal_crops = {}
    if not is_touch:
        f_m0 = hl.session.render_rgba_fast(draw_placeholders=False, force_full=True)
        modal_lx = (vp_w - 238.0) * 0.5 - 2.0
        modal_rx = (vp_w + 238.0) * 0.5 + 2.0
        for cname, nd, clip_side in (("bg_btn_left", bg_left, "left"), ("bg_btn_right", bg_right, "right")):
            gx, gy, gw, gh = _node_rect_logical(nd)
            x0_l = gx if clip_side == "left" else max(gx, modal_rx)
            x1_l = min(gx + gw, modal_lx) if clip_side == "left" else (gx + gw)
            if x1_l - x0_l >= 8.0:
                x0, y0, x1, y1 = int(x0_l * scale), int(gy * scale), int(x1_l * scale), int((gy + gh) * scale)
                modal_crops[cname] = (x0, y0, x1, y1, _crop_rgba_bytes(f_m0, x0, y0, x1, y1))

    modal_pts = [
        (cbx + cbw * 0.25, cby + cbh * 0.5, "modal_cancel_l"),
        (cbx + cbw * 0.50, cby + cbh * 0.5, "modal_cancel_c"),
        (cbx + cbw * 0.75, cby + cbh * 0.5, "modal_cancel_r"),
        (obx + obw * 0.50, oby + obh * 0.5, "modal_ok_c"),
        (vp_w * 0.5, max(8.0, cby - 30.0), "modal_body"),
    ]
    for cname, nd in (("scrim_bg_left", bg_left), ("scrim_bg_right", bg_right), ("scrim_bg_sl", bg_sl), ("scrim_bg_step", bg_step)):
        gx, gy, gw, gh = _node_rect_logical(nd)
        modal_pts.append((gx + gw * 0.5, gy + gh * 0.5, cname))
    for spath_tag, sl_n in (("sl_thumb", bg_sl), ("step_thumb", bg_step)):
        ts = hl.node_by_path(sl_n["path"] + "/ore_thumb_sensor")
        if ts is not None:
            tx, ty, tw, th = _node_rect_logical(ts)
            modal_pts.append((tx + tw * 0.5, ty + th * 0.5, "scrim_" + spath_tag))
    for gx_p in (24.0, vp_w * 0.16, vp_w * 0.84, vp_w - 24.0):
        for gy_p in (20.0, vp_h * 0.30, vp_h * 0.55, vp_h * 0.80):
            if gy_p < vp_h - 8.0:
                modal_pts.append((gx_p, gy_p, "scrim_grid"))

    max_hov_modal = _assert_sweep_zero_leak(modal_pts, "m4_bg_root__", modal_crops, "m4_synthetic_modal")
    # Click right on underlying bg_btn_left behind Modal scrim -> dismisses modal WITHOUT leaking click to bg_btn_left!
    del syn_bg_clicks[:]
    hl.click_phys(*hl.node_center_phys(bg_left), settle_frames=4)
    assert syn_bg_clicks == [], "m4_synthetic_modal: scrim click leaked to underlying button: %r" % (syn_bg_clicks,)

    # A2. Open Synthetic Drawer -> layer integrity + hover/hit_test sweep + scrim click non-leak
    hl.click_phys(*hl.node_center_phys(_find_by_key(hl, "m4_open_drawer", node_type="button")), settle_frames=22)
    _park(hl)
    _assert_overlay_layer_integrity("m4_bg_root__", True, "m4_synthetic_drawer")
    dr_btn = _find_by_key(hl, "m4_drawer_btn", node_type="button")
    assert dr_btn is not None, "M4 Synthetic Drawer button missing!"
    dbx, dby, dbw, dbh = _node_rect_logical(dr_btn)
    drawer_crops = {}
    if not is_touch:
        f_d0 = hl.session.render_rgba_fast(draw_placeholders=False, force_full=True)
        gx, gy, gw, gh = _node_rect_logical(bg_left)
        x0, y0, x1, y1 = int(gx * scale), int(gy * scale), int((gx + gw) * scale), int((gy + gh) * scale)
        drawer_crops["bg_btn_left"] = (x0, y0, x1, y1, _crop_rgba_bytes(f_d0, x0, y0, x1, y1))

    drawer_pts = [
        (dbx + dbw * 0.5, dby + dbh * 0.5, "drawer_btn"),
        (dbx + dbw * 0.5, min(vp_h - 16.0, dby + dbh + 32.0), "drawer_empty_1"),
        (dbx + dbw * 0.5, min(vp_h - 16.0, dby + dbh + 72.0), "drawer_empty_2"),
    ]
    for cname, nd in (("dr_scrim_left", bg_left), ("dr_scrim_mid", _find_by_key(hl, "m4_bg_btn_mid", node_type="button")), ("dr_scrim_right_under_box", bg_right)):
        gx, gy, gw, gh = _node_rect_logical(nd)
        drawer_pts.append((gx + gw * 0.5, gy + gh * 0.5, cname))
    for sl_n in (bg_sl, bg_step):
        ts = hl.node_by_path(sl_n["path"] + "/ore_thumb_sensor")
        if ts is not None:
            tx, ty, tw, th = _node_rect_logical(ts)
            drawer_pts.append((tx + tw * 0.5, ty + th * 0.5, "dr_scrim_thumb"))

    max_hov_drawer = _assert_sweep_zero_leak(drawer_pts, "m4_bg_root__", drawer_crops, "m4_synthetic_drawer")
    del syn_bg_clicks[:]
    hl.click_phys(*hl.node_center_phys(bg_left), settle_frames=22)
    assert syn_bg_clicks == [], "m4_synthetic_drawer: scrim click leaked to underlying button: %r" % (syn_bg_clicks,)

    # --- Part B: Data-Driven Full Checkpoint A 6-Overlay Sweep ---
    def _collect_bg_controls_snapshot(bg_marker, cur_vp_w, cur_vp_h):
        """Snapshot visible interactive controls in `bg_marker` before opening the overlay."""
        out = []
        for n in hl.all_nodes():
            p = n.get("path") or ""
            if bg_marker not in p or not _is_effectively_visible(n):
                continue
            if n.get("type") not in ("button", "slider", "edit_box"):
                continue
            gx, gy, gw, gh = _node_rect_logical(n)
            if gw < 8.0 or gh < 8.0:
                continue
            if gx + gw <= 2.0 or gy + gh <= 2.0 or gx >= cur_vp_w - 2.0 or gy >= cur_vp_h - 2.0:
                continue
            out.append((p, n.get("type"), (gx, gy, gw, gh)))
        return out

    def _run_one_real_overlay(spec):
        oid = spec["id"]
        bg_marker = spec["bg_marker"]
        has_shield = bool(spec["has_scrim_shield"])
        cb_log = []
        orig_w = int(hl.res["phys_width"])
        orig_h = int(hl.res["phys_height"])
        resized = False

        cur_vp_w = float(orig_w) / scale
        cur_vp_h = float(orig_h) / scale
        # `ew_simdist_dropdown` uses OreDropdown/ModalMenu only when right pane < 375px (i.e. vp_w < 563px);
        # temporarily switch 1260x720@2x -> 1080x720@2x (same as official oracle), step frames so
        # SafeAreaProbeScreen refreshes `_SAFE_AREA_SIZE`, and restore cleanly in `finally`!
        if spec.get("needs_narrow_vp") and cur_vp_w >= 563.0:
            new_w = int(round(540.0 * scale))
            hl.session.set_viewport(new_w, orig_h, gui_scale=scale, touch_mode=is_touch)
            hl.res["phys_width"] = new_w
            invalidate_metrics_cache()
            hl.step_frames(3)
            invalidate_metrics_cache()
            resized = True
            cur_vp_w = float(new_w) / scale

        try:
            # 1. Mount base screen & snapshot underlying interactive controls BEFORE opening overlay
            if oid == "settings_creative_modal":
                _mount(hl, SettingsTemplate(initialTab="game", inGame=True, onBack=lambda: cb_log.append("back")), settle=38)
            elif oid == "settings_reset_modal":
                _mount(hl, SettingsTemplate(initialCategory="accessibility", inGame=False, onBack=lambda: cb_log.append("back")), settle=12)
                _scroll_right_pane(hl, 100.0, min_width=cur_vp_w * 0.40)
            elif oid == "ew_delete_modal":
                _mount(hl, EditWorldTemplate(worldId="world-2", initialTab="general", onBack=lambda: cb_log.append("back"), onPlay=lambda: cb_log.append("play")), settle=38)
                _scroll_right_pane(hl, 100.0, min_width=cur_vp_w * 0.40)
            elif oid == "ew_social_drawer":
                _mount(hl, EditWorldTemplate(worldId="world-2", initialTab="general", onBack=lambda: cb_log.append("back"), onPlay=lambda: cb_log.append("play")), settle=38)
            elif oid == "ew_simdist_dropdown":
                _mount(hl, EditWorldTemplate(worldId="world-2", initialTab="advanced", onBack=lambda: cb_log.append("back"), onPlay=lambda: cb_log.append("play")), settle=38)
                _scroll_right_pane(hl, 100.0, min_width=cur_vp_w * 0.40)
            elif oid == "settings_gamma_subpage":
                _mount(hl, SettingsTemplate(initialCategory="video", inGame=False, onBack=lambda: cb_log.append("back")), settle=12)
            else:
                raise AssertionError("Unknown real overlay spec: %r" % (oid,))

            bg_snap = _collect_bg_controls_snapshot(bg_marker, cur_vp_w, cur_vp_h)
            assert bg_snap, "%s: failed to snapshot underlying interactive controls" % oid
            # Find Back button in top-left header (clicking through scrim onto Back MUST NOT fire `onBack`!)
            back_btns = [
                (p, r) for p, _t, r in bg_snap
                if r[0] <= 12.0 and r[1] <= 12.0 and 16.0 <= r[2] <= 24.0 and 16.0 <= r[3] <= 24.0
            ]
            # Also find a sidebar nav button clearly on the left side
            sidebar_btns = [
                (p, r) for p, t, r in bg_snap
                if t == "button" and r[0] <= 16.0 and r[1] >= 40.0 and r[2] >= 80.0 and (r[1] + r[3]) <= cur_vp_h - 8.0
            ]

            # 2. Trigger the exact real overlay!
            if oid == "settings_creative_modal":
                cr_hits = [h for h in _find_ore_text(hl, text="创造", min_x=cur_vp_w * 0.30) if "game_default_mode" in (h.get("native_path") or "")]
                if cr_hits:
                    hl.click_phys(*hl.logical_to_phys(cr_hits[0]["x"] + cr_hits[0]["w"] * 0.5, cr_hits[0]["y"] + cr_hits[0]["h"] * 0.5), settle_frames=4)
                else:
                    dd_btns = hl.find_nodes(lambda n: n.get("type") == "button" and _is_effectively_visible(n) and "game_default_mode" in (n.get("path") or ""))
                    assert dd_btns, "%s: missing game_default_mode trigger" % oid
                    hl.click_phys(*hl.node_center_phys(dd_btns[0]), settle_frames=4)
                    opt_cr = _find_ore_text(hl, text="创造")
                    assert opt_cr, "%s: missing '创造' option" % oid
                    hl.click_phys(*hl.logical_to_phys(opt_cr[0]["x"] + opt_cr[0]["w"] * 0.5, opt_cr[0]["y"] + opt_cr[0]["h"] * 0.5), settle_frames=4)
                assert _find_ore_text(hl, text="切换到创造模式？"), "%s: Creative modal did not open!" % oid
                overlay_check_text = "切换到创造模式？"
                box_rect = ((cur_vp_w - 238.0) * 0.5, 40.0, 238.0, cur_vp_h - 80.0)
            elif oid == "settings_reset_modal":
                rst_hits = _find_ore_text(hl, text="重置为默认", min_x=cur_vp_w * 0.30)
                assert rst_hits, "%s: missing '重置为默认' button on Accessibility tab" % oid
                hl.click_phys(*hl.logical_to_phys(rst_hits[0]["x"] + rst_hits[0]["w"] * 0.5, rst_hits[0]["y"] + rst_hits[0]["h"] * 0.5), settle_frames=4)
                assert _find_ore_text(hl, text="取消"), "%s: Reset confirmation modal did not open!" % oid
                overlay_check_text = "取消"
                box_rect = ((cur_vp_w - 238.0) * 0.5, 40.0, 238.0, cur_vp_h - 80.0)
            elif oid == "ew_delete_modal":
                del_hits = _find_ore_text(hl, text="删除世界", min_x=cur_vp_w * 0.30)
                assert del_hits, "%s: missing '删除世界' button on EditWorld general tab" % oid
                hl.click_phys(*hl.logical_to_phys(del_hits[0]["x"] + del_hits[0]["w"] * 0.5, del_hits[0]["y"] + del_hits[0]["h"] * 0.5), settle_frames=4)
                assert _find_ore_text(hl, text="你确定吗？"), "%s: Delete confirmation modal did not open!" % oid
                overlay_check_text = "你确定吗？"
                box_rect = ((cur_vp_w - 238.0) * 0.5, 40.0, 238.0, cur_vp_h - 80.0)
            elif oid == "ew_social_drawer":
                sbtns = _find_visible_buttons(
                    hl,
                    lambda n: _node_rect_logical(n)[1] <= 12.0
                    and _node_rect_logical(n)[0] >= (cur_vp_w - 110.0)
                    and _node_rect_logical(n)[2] >= 35.0,
                )
                assert sbtns, "%s: missing Social header button" % oid
                hl.click_phys(*hl.node_center_phys(sbtns[0]), settle_frames=24)
                assert _find_ore_text(hl, text="玩家"), "%s: Social drawer did not open!" % oid
                overlay_check_text = "玩家"
                box_rect = (cur_vp_w - 176.0, 0.0, 176.0, cur_vp_h)
            elif oid == "ew_simdist_dropdown":
                sd_hits = _find_ore_text(hl, text="8 个区块", min_x=cur_vp_w * 0.25)
                assert sd_hits, "%s: missing '8 个区块' dropdown trigger (vp_w=%.1f)" % (oid, cur_vp_w)
                hl.click_phys(*hl.logical_to_phys(sd_hits[0]["x"] + sd_hits[0]["w"] * 0.5, sd_hits[0]["y"] + sd_hits[0]["h"] * 0.5), settle_frames=4)
                assert hl.find_nodes(lambda n: "dd_modal__" in (n.get("path") or "") and _is_effectively_visible(n)), (
                    "%s: SimDist dropdown modal (`dd_modal__`) did not open (vp_w=%.1f)!" % (oid, cur_vp_w)
                )
                assert _find_ore_text(hl, text="4 个区块"), "%s: SimDist dropdown modal options missing!" % oid
                overlay_check_text = "4 个区块"
                box_rect = ((cur_vp_w - 238.0) * 0.5, 40.0, 238.0, cur_vp_h - 80.0)
            elif oid == "settings_gamma_subpage":
                cal_hits = _find_ore_text(hl, text="校准", min_x=cur_vp_w * 0.35)
                assert cal_hits, "%s: missing '校准' button on Video tab" % oid
                hl.click_phys(*hl.logical_to_phys(cal_hits[0]["x"] + cal_hits[0]["w"] * 0.5, cal_hits[0]["y"] + cal_hits[0]["h"] * 0.5), settle_frames=30)
                assert _find_ore_text(hl, text="调整亮度"), "%s: Gamma subpage overlay did not open!" % oid
                overlay_check_text = "调整亮度"
                box_rect = ((cur_vp_w - 303.0) * 0.5, 30.0, 303.0, cur_vp_h - 60.0)

            _park(hl)
            _assert_overlay_layer_integrity(bg_marker, has_shield, "m4_" + oid)

            # 3. Collect overlay buttons (excluding shield/scrim shards) & build grid over BOTH
            #    (a) exposed underlying controls behind scrim AND (b) overlay buttons directly above underlying controls!
            overlay_btns = hl.find_nodes(
                lambda n: n.get("type") == "button"
                and _is_effectively_visible(n)
                and bg_marker not in (n.get("path") or "")
                and "shield_shard_" not in (n.get("path") or "")
                and "dd_scrim__" not in (n.get("path") or "")
                and _node_rect_logical(n)[2] >= 8.0
                and _node_rect_logical(n)[3] >= 8.0
            )
            assert overlay_btns, "%s: expected >=1 visible interactive overlay button" % oid

            bx0, by0, bw, bh = box_rect
            bx1 = bx0 + bw
            sweep_pts = []
            # (b) Overlay interactive buttons (left/center/right across width)
            for idx_ob, ob in enumerate(overlay_btns[:6]):
                ox, oy, ow, oh = _node_rect_logical(ob)
                cy_ob = max(2.0, min(cur_vp_h - 2.0, oy + oh * 0.5))
                for frac, suf in ((0.20, "l"), (0.50, "c"), (0.80, "r")):
                    px_ob = max(2.0, min(cur_vp_w - 2.0, ox + ow * frac))
                    sweep_pts.append((px_ob, cy_ob, "ov_btn_%d_%s" % (idx_ob, suf)))

            # (a) Exposed underlying controls behind the scrim (back button, sidebar buttons, right-pane controls)
            exposed_crops = {}
            f_ov0 = hl.session.render_rgba_fast(draw_placeholders=False, force_full=True) if (not is_touch and has_shield) else None
            sampled_bg = []
            if back_btns:
                sampled_bg.append(("bg_back", back_btns[0][1]))
            for idx_sb, (_sp, srect) in enumerate(sidebar_btns[:4]):
                sampled_bg.append(("bg_sidebar_%d" % idx_sb, srect))
            for idx_rb, (_rp, _rt, rrect) in enumerate(bg_snap):
                if rrect[0] >= cur_vp_w * 0.34 and len(sampled_bg) < 9:
                    sampled_bg.append(("bg_right_%d" % idx_rb, rrect))

            for tag_bg, (gx, gy, gw, gh) in sampled_bg:
                cx_bg = max(2.0, min(cur_vp_w - 2.0, gx + gw * 0.5))
                cy_bg = max(2.0, min(cur_vp_h - 2.0, gy + gh * 0.5))
                sweep_pts.append((cx_bg, cy_bg, "scrim_" + tag_bg))
                # Capture exposed crop strictly outside the overlay box `[bx0 - 2 .. bx1 + 2]`
                if f_ov0 is not None and len(exposed_crops) < 3:
                    if gx + gw <= bx0 - 4.0:
                        cx0_l, cx1_l = gx, gx + gw
                    elif gx < bx0 - 12.0:
                        cx0_l, cx1_l = gx, bx0 - 4.0
                    elif gx >= bx1 + 4.0:
                        cx0_l, cx1_l = gx, gx + gw
                    elif gx + gw > bx1 + 12.0:
                        cx0_l, cx1_l = bx1 + 4.0, gx + gw
                    else:
                        cx0_l, cx1_l = 0.0, 0.0
                    if cx1_l - cx0_l >= 8.0 and gy >= 2.0 and (gy + gh) <= cur_vp_h - 2.0:
                        x0, y0, x1, y1 = int(cx0_l * scale), int(gy * scale), int(cx1_l * scale), int((gy + gh) * scale)
                        exposed_crops[tag_bg] = (x0, y0, x1, y1, _crop_rgba_bytes(f_ov0, x0, y0, x1, y1))

            # Scrim grid across left & right bands
            for gx_p in (16.0, cur_vp_w * 0.15, cur_vp_w * 0.85, cur_vp_w - 16.0):
                for gy_p in (24.0, cur_vp_h * 0.35, cur_vp_h * 0.65, cur_vp_h - 20.0):
                    sweep_pts.append((gx_p, gy_p, "scrim_grid"))

            max_hov_ov = _assert_sweep_zero_leak(sweep_pts, bg_marker, exposed_crops, "m4_" + oid)

            # 4. Click Non-Leak Test (ALL 3 modes including Touch!):
            #    Click directly on the scrim/backdrop over underlying Back button (and sidebar button if exposed):
            #    MUST NOT fire `onBack` or `onPlay` (and for Gamma backdrop, Gamma MUST stay open!).
            del cb_log[:]
            click_target = back_btns[0][1] if back_btns else (sidebar_btns[0][1] if sidebar_btns else (12.0, 12.0, 12.0, 12.0))
            clk_x = max(2.0, min(cur_vp_w - 2.0, click_target[0] + click_target[2] * 0.5))
            clk_y = max(2.0, min(cur_vp_h - 2.0, click_target[1] + click_target[3] * 0.5))
            hl.click_phys(*hl.logical_to_phys(clk_x, clk_y), settle_frames=6)
            assert cb_log == [], (
                "%s: M4 FAIL click on scrim/overlay over underlying Back button leaked callback %r!" % (oid, cb_log)
            )
            if oid == "settings_gamma_subpage":
                assert _find_ore_text(hl, text=overlay_check_text), (
                    "%s: M4 FAIL clicking Gamma backdrop leaked through and dismissed Gamma!" % oid
                )
            return {"pts": len(sweep_pts), "max_hov": max_hov_ov, "crops": len(exposed_crops)}
        finally:
            if resized:
                hl.session.set_viewport(orig_w, orig_h, gui_scale=scale, touch_mode=is_touch)
                hl.res["phys_width"] = orig_w
                invalidate_metrics_cache()
                hl.step_frames(3)
                invalidate_metrics_cache()

    real_overlay_reports = {}
    max_hov_real_all = 0
    for spec in _REAL_OVERLAY_SPECS:
        rep = _run_one_real_overlay(spec)
        real_overlay_reports[spec["id"]] = rep
        if rep["max_hov"] > max_hov_real_all:
            max_hov_real_all = rep["max_hov"]

    # --- Part C: Official Input Semantics for Active `OreSnackbar` (pass-through) & `OreToast` (consume_hover_events + prevent_touch_input) ---
    reset_notification_queues()
    pt_clicks = []
    toast_clicks = []

    @pr.Component
    def _NotifPassThroughBoard():
        return pr.Panel(
            style=pr.Style(width="100%", height="100%"),
            children=[
                pr.Panel(
                    key="pt_top_wrap",
                    style=pr.Style(position=pr.Position.absolute, left=8.0, right=8.0, top=4.0, height=28.0, zIndex=2),
                    children=_wrap("pt_top_btn", OreButton(label="顶部遮挡按钮", role="primary", onClick=lambda: pt_clicks.append("top"), style=pr.Style(width="100%", height=26.0))),
                ),
                pr.Panel(
                    key="pt_mid_wrap",
                    style=pr.Style(position=pr.Position.absolute, left=8.0, right=8.0, top=vp_h * 0.45, height=28.0, zIndex=2),
                    children=_wrap("pt_mid_btn", OreButton(label="中部穿透按钮", role="secondary", onClick=lambda: pt_clicks.append("mid"), style=pr.Style(width="100%", height=24.0))),
                ),
                pr.Panel(
                    key="pt_bot_wrap",
                    style=pr.Style(position=pr.Position.absolute, left=8.0, right=8.0, bottom=12.0, height=28.0, zIndex=2),
                    children=_wrap("pt_bot_btn", OreButton(label="底部穿透按钮", role="destructive", onClick=lambda: pt_clicks.append("bot"), style=pr.Style(width="100%", height=28.0))),
                ),
                OreSnackbarHost(),
                OreToastHost(),
            ],
        )

    try:
        _mount(hl, _NotifPassThroughBoard(), settle=6)
        queue_snackbar("穿透验证提示条", duration_ms=5000.0)
        queue_toast(title="拦截验证通知", subtitle="官方 popup 消耗悬停与点击", duration_ms=5000.0)
        hl.step_frames(36)  # let BOTH 200ms snackbar & 500ms toast settle cleanly!

        sb_wraps = hl.find_nodes(lambda n: "snackbar_anim_wrap__" in (n.get("path") or "") and _is_effectively_visible(n))
        tt_wraps = hl.find_nodes(lambda n: "toast_anim_wrap__" in (n.get("path") or "") and _is_effectively_visible(n))
        assert sb_wraps, "M4 Notification Input FAIL: OreSnackbar did not mount!"
        assert tt_wraps, "M4 Notification Input FAIL: OreToast did not mount!"

        sb_x, sb_y, sb_w, sb_h = _node_rect_logical(sb_wraps[0])
        tt_x, tt_y, tt_w, tt_h = _node_rect_logical(tt_wraps[0])

        # 1. OreToast (`toast_screen.json#popup@common.input_panel`): MUST block underlying `pt_top_btn`!
        top_btn = _find_by_key(hl, "pt_top_btn", node_type="button")
        assert top_btn is not None, "M4 Notification Input missing pt_top_btn"
        tbx, tby, tbw, tbh = _node_rect_logical(top_btn)
        tlx = max(tbx + 2.0, min(tbx + tbw - 2.0, tt_x + tt_w * 0.5))
        tly = max(tby + 2.0, min(tby + tbh - 2.0, tt_y + tt_h * 0.5))
        tpx, tpy = hl.logical_to_phys(tlx, tly)
        _park(hl)
        if not is_touch:
            hl.session.move_mouse(tpx, tpy)
            hl.step_frames(1)
            hov_top, _bp, _lp = _collect_hovered_logical_controls(hl)
            assert not any("pt_top_btn__" in p for p in hov_top), (
                "M4 Toast Input-Consume FAIL: hovering OreToast leaked hover to underlying pt_top_btn! hovered=%r"
                % (sorted(hov_top),)
            )
        prev_n = len(pt_clicks)
        hl.click_phys(tpx, tpy, settle_frames=2)
        assert len(pt_clicks) == prev_n, (
            "M4 Toast Input-Consume FAIL: clicking OreToast leaked click to underlying pt_top_btn! clicks=%r"
            % (pt_clicks,)
        )

        # 2. Unobstructed `mid` and `OreSnackbar`-covered `bot` (`toast_screen.json#snackbar` plain panel): MUST pass through!
        pt_targets = (
            ("mid", "pt_mid_btn", None, None),
            ("bot", "pt_bot_btn", sb_x + sb_w * 0.5, sb_y + sb_h * 0.5),
        )
        for tag_pt, btn_key, probe_lx, probe_ly in pt_targets:
            btn_node = _find_by_key(hl, btn_key, node_type="button")
            assert btn_node is not None, "M4 Pass-Through missing button %s" % btn_key
            bx, by, bw, bh = _node_rect_logical(btn_node)
            lx = (bx + bw * 0.5) if probe_lx is None else max(bx + 2.0, min(bx + bw - 2.0, probe_lx))
            ly = (by + bh * 0.5) if probe_ly is None else max(by + 2.0, min(by + bh - 2.0, probe_ly))
            px_p, py_p = hl.logical_to_phys(lx, ly)
            _park(hl)
            if not is_touch:
                hl.session.move_mouse(px_p, py_p)
                hl.step_frames(1)
                hov_pt, _bp, _lp = _collect_hovered_logical_controls(hl)
                assert any((btn_key + "__") in p for p in hov_pt), (
                    "M4 Reverse Pass-Through FAIL: hovering %s under active Snackbar did not hover %s! hovered=%r"
                    % (tag_pt, btn_key, sorted(hov_pt))
                )
            prev_n = len(pt_clicks)
            hl.click_phys(px_p, py_p, settle_frames=2)
            assert len(pt_clicks) == prev_n + 1 and pt_clicks[-1] == tag_pt, (
                "M4 Reverse Pass-Through FAIL: clicking %s under active Snackbar did not increment onClick! clicks=%r"
                % (tag_pt, pt_clicks)
            )
    finally:
        reset_notification_queues()

    return {
        "mode": mode,
        "oreui_json_hover_disabled": 0,
        "static_templates_checked": static_meta["templates_checked"],
        "synthetic_modal_pts": len(modal_pts),
        "synthetic_drawer_pts": len(drawer_pts),
        "real_overlays_verified": len(real_overlay_reports),
        "real_overlay_ids": [s["id"] for s in _REAL_OVERLAY_SPECS],
        "notif_passthrough_clicks": list(pt_clicks),
        "max_global_hovered": max(max_hov_modal, max_hov_drawer, max_hov_real_all),
        "underlying_hover_leaks": 0,
    }


# ---------------------------------------------------------------------------
# FSM 16 (Upgraded M2): Generalized Bidirectional Hover-Field Official Oracle
#                       (15 Composite Control Families, 55 Probes)
# ---------------------------------------------------------------------------

def _diff_roi_stats(buf_a, buf_b, w, h, thr=4):
    """Return `(changed_px, local_bbox_or_None)` inside an ROI (`local_bbox = [x, y, bw, bh]` in phys px)."""
    iw = int(w)
    ih = int(h)
    n = iw * ih
    if n <= 0 or len(buf_a) < n * 4 or len(buf_b) < n * 4:
        return (-1, None)
    row_stride = iw * 4
    changed = 0
    min_x = iw
    min_y = ih
    max_x = -1
    max_y = -1
    for y in range(ih):
        row_off = y * row_stride
        ra = buf_a[row_off:row_off + row_stride]
        rb = buf_b[row_off:row_off + row_stride]
        if ra == rb:
            continue
        ba = bytearray(ra)
        bb = bytearray(rb)
        off = 0
        for x in range(iw):
            if (
                abs(ba[off] - bb[off]) > thr
                or abs(ba[off + 1] - bb[off + 1]) > thr
                or abs(ba[off + 2] - bb[off + 2]) > thr
            ):
                changed += 1
                if x < min_x:
                    min_x = x
                if x > max_x:
                    max_x = x
                if y < min_y:
                    min_y = y
                if y > max_y:
                    max_y = y
            off += 4
    if changed == 0:
        return (0, None)
    return (changed, [min_x, min_y, max_x - min_x + 1, max_y - min_y + 1])


def _mount_synthetic_hover_field_row(hl, field):
    """Mount clean standalone titled composite row on `#48494a` for out-of-Checkpoint-A hover-field families."""
    pr = hl.pyreact
    from oreui.components.inputs import OreSearchBar
    from oreui.components.selection import HardcoreSwitch, OreCheckbox
    from verify_closed_loop import _mount_fresh_screen

    fid = field["field_id"]
    rx, ry, rw, rh = [float(v) for v in field["row_bbox_logical"]]
    cx, _cy, _cw, _ch = [float(v) for v in field["core_bbox_logical"]]
    bg_col = pr.Color(72.0 / 255.0, 73.0 / 255.0, 74.0 / 255.0)

    if fid == "hardcore_switch_row":
        @pr.Component
        def _HcRowScene():
            return pr.Panel(
                style=pr.Style(width="100%", height="100%"),
                children=[
                    pr.Image(color=bg_col, style=pr.Style(position=pr.Position.absolute, left=0, top=0, right=0, bottom=0)),
                    pr.Panel(
                        style=pr.Style(position=pr.Position.absolute, left=rx, top=ry, width=rw, height=rh),
                        children=HardcoreSwitch(
                            title="极限模式",
                            description="死后无法重生",
                            checked=False,
                            onChange=lambda v: None,
                            style=pr.Style(height=rh, paddingVertical=2.0),
                        ),
                    ),
                ],
            )

        _mount_fresh_screen(hl, _HcRowScene(), settle_frames=4)
        return True

    if fid == "checkbox_row":
        pad_l = max(0.0, cx - rx)

        @pr.Component
        def _CbRowScene():
            return pr.Panel(
                style=pr.Style(width="100%", height="100%"),
                children=[
                    pr.Image(color=bg_col, style=pr.Style(position=pr.Position.absolute, left=0, top=0, right=0, bottom=0)),
                    pr.Panel(
                        style=pr.Style(
                            position=pr.Position.absolute,
                            left=rx, top=ry, width=rw, height=rh,
                            paddingLeft=pad_l, paddingRight=12.0,
                        ),
                        children=OreCheckbox(
                            label="据我所知，这些信息是准确和完整的。",
                            checked=False,
                            onChange=lambda v: None,
                            style=pr.Style(width="100%", height="100%"),
                        ),
                    ),
                ],
            )

        _mount_fresh_screen(hl, _CbRowScene(), settle_frames=4)
        return True

    if fid == "searchbar_row":
        @pr.Component
        def _SbRowScene():
            return pr.Panel(
                style=pr.Style(width="100%", height="100%"),
                children=[
                    pr.Image(color=bg_col, style=pr.Style(position=pr.Position.absolute, left=0, top=0, right=0, bottom=0)),
                    pr.Panel(
                        style=pr.Style(position=pr.Position.absolute, left=rx, top=ry, width=rw, height=rh),
                        children=OreSearchBar(
                            value="",
                            placeholder="搜索玩家",
                            showIcon=True,
                            onChange=lambda v: None,
                        ),
                    ),
                ],
            )

        _mount_fresh_screen(hl, _SbRowScene(), settle_frames=4)
        return True

    return False


def _run_hover_field_manifest(hl, manifest_path, extra_diff_vp_fields=None):
    """Run bidirectional Hover-Field Oracle across all matching-viewport families in `manifest_path`."""
    import pyreact.layout as layout_mod
    from oreui.core.metrics import (
        are_animations_frozen,
        get_screen_animations_preference,
        set_animations_enabled,
        set_animations_frozen,
    )
    from oreui.templates.worlds_edit import EditWorldTemplate
    from verify_closed_loop import (
        _ORACLE_DIR,
        _load_json,
        _mount_fresh_screen,
        _scroll_right_pane,
        _setup_checkpoint_a_state,
    )

    assert os.path.isfile(_to_unicode_path(manifest_path)), "Missing hover-field oracle manifest: %s" % manifest_path
    manifest = _load_json(manifest_path)
    graph = _load_json(os.path.join(_ORACLE_DIR, "graph_manifest.json"))
    graph_by_id = dict((n["state_id"], n) for n in (graph.get("nodes") or []))

    scale = float(hl.gui_scale)
    hl_w = int(hl.res["phys_width"])
    hl_h = int(hl.res["phys_height"])
    fields = manifest.get("fields") or []

    same_vp = [f for f in fields if int(f["viewport"][0]) == hl_w and int(f["viewport"][1]) == hl_h]
    diff_vp = [f for f in fields if int(f["viewport"][0]) != hl_w or int(f["viewport"][1]) != hl_h]

    prev_hl_anim = bool(getattr(hl, "animations_enabled", True))
    prev_frozen = are_animations_frozen()
    prev_anim_pref = get_screen_animations_preference()
    hl.animations_enabled = False
    set_animations_enabled(True)
    set_animations_frozen(True)

    orig_lt = layout_mod.layout_tree
    lt_cnt = [0]

    def _cnt_lt(*a, **kw):
        lt_cnt[0] += 1
        return orig_lt(*a, **kw)

    counts = {"fields": 0, "probes": 0, "pos_probes": 0, "neg_probes": 0, "hover_layout_calls": 0}
    failures = []
    per_field = {}

    try:
        for field in same_vp:
            fid = field["field_id"]
            sid = field["state_id"]
            in_graph = bool(field.get("in_graph_manifest", False))
            setup_action = field.get("setup_action")
            scroll_y = float(field.get("scroll_y") or 0.0)
            thr = int(field.get("diff_threshold", 4))
            min_px = int(field.get("min_changed_px", 16))
            rx, ry, rw, rh = [int(v) for v in field["roi_phys"]]
            park_x, park_y = float(hl_w) * 0.5, 2.0

            # Mount real Checkpoint A route or standalone synthetic titled row
            if in_graph:
                if setup_action == "scroll_right_bottom" and sid.startswith("ew_advanced_simdist_dropdown_"):
                    _mount_fresh_screen(hl, EditWorldTemplate(worldId="world-2", initialTab="advanced"), settle_frames=10)
                    if scroll_y > 0.5:
                        _scroll_right_pane(hl, pos_logical=scroll_y, min_width=180.0)
                    else:
                        _scroll_right_pane(hl, 100.0, min_width=180.0)
                else:
                    assert sid in graph_by_id, "Hover-field %s references missing graph state %r" % (fid, sid)
                    _setup_checkpoint_a_state(hl, graph_by_id[sid])
                    # Ensure below-fold rows (e.g. `switch_row_on` on settings_main_accessibility) finish hydration
                    hl.step_frames(6)
                    if scroll_y > 0.5:
                        _scroll_right_pane(hl, pos_logical=scroll_y, min_width=180.0)
            else:
                ok_syn = _mount_synthetic_hover_field_row(hl, field)
                assert ok_syn, "No standalone hover-field harness for %s (state=%s)" % (fid, sid)

            # Capture textless neutral base frame inside ROI
            hl.session.move_mouse(park_x, park_y)
            hl.step_frames(1)
            fr_base = _render_no_text_zero_tick(hl)
            bw, bh, base_crop = crop_rgba(fr_base["rgba"], int(fr_base["width"]), int(fr_base["height"]), rx, ry, rw, rh)

            field_res = {}
            layout_mod.layout_tree = _cnt_lt
            try:
                for probe in field.get("probes") or ():
                    pname = probe["name"]
                    px_p, py_p = [float(v) for v in probe["point_phys"]]
                    exp_resp = bool(probe["responds_to_hover"])
                    off_bbox_log = probe.get("changed_bbox_logical")

                    lt_cnt[0] = 0
                    hl.session.move_mouse(px_p, py_p)
                    hl.step_frames(1)
                    probe_lt = lt_cnt[0]
                    counts["hover_layout_calls"] += probe_lt

                    fr_hov = _render_no_text_zero_tick(hl)
                    _hw, _hh, hov_crop = crop_rgba(fr_hov["rgba"], int(fr_hov["width"]), int(fr_hov["height"]), rx, ry, bw, bh)
                    py_changed_px, local_bbox = _diff_roi_stats(base_crop, hov_crop, bw, bh, thr=thr)
                    py_bbox_log = (
                        [
                            round((rx + local_bbox[0]) / scale, 2),
                            round((ry + local_bbox[1]) / scale, 2),
                            round(local_bbox[2] / scale, 2),
                            round(local_bbox[3] / scale, 2),
                        ]
                        if local_bbox is not None else None
                    )

                    counts["probes"] += 1
                    probe_errs = []
                    if probe_lt != 0:
                        probe_errs.append("layout_tree=%d" % probe_lt)

                    if exp_resp:
                        counts["pos_probes"] += 1
                        if py_changed_px < min_px:
                            probe_errs.append("expected_hover_missing(changed_px=%d<%d)" % (py_changed_px, min_px))
                        elif off_bbox_log is not None and py_bbox_log is not None:
                            ax, ay, aw, ah = py_bbox_log
                            ox, oy, ow, oh = [float(v) for v in off_bbox_log]
                            ov_w = min(ax + aw, ox + ow) - max(ax, ox)
                            ov_h = min(ay + ah, oy + oh) - max(ay, oy)
                            if ov_w <= 0.0 or ov_h <= 0.0:
                                probe_errs.append("bbox_no_overlap(py=%r,off=%r)" % (py_bbox_log, off_bbox_log))
                            else:
                                # Also guard against random stray pixels bleeding far outside official changed region
                                margin = 6.0
                                if (
                                    ax < ox - margin
                                    or ay < oy - margin
                                    or (ax + aw) > (ox + ow + margin)
                                    or (ay + ah) > (oy + oh + margin)
                                ):
                                    probe_errs.append("bbox_stray_bleed(py=%r,off=%r)" % (py_bbox_log, off_bbox_log))
                    else:
                        counts["neg_probes"] += 1
                        if py_changed_px != 0:
                            probe_errs.append("unexpected_hover_bleed(changed_px=%d,py_bbox=%r)" % (py_changed_px, py_bbox_log))

                    ok_probe = (len(probe_errs) == 0)
                    field_res[pname] = {
                        "responds_expected": exp_resp,
                        "py_changed_px": py_changed_px,
                        "py_bbox_logical": py_bbox_log,
                        "off_bbox_logical": off_bbox_log,
                        "layout_calls": probe_lt,
                        "ok": ok_probe,
                    }
                    if not ok_probe:
                        failures.append("%s.%s(%s)" % (fid, pname, ",".join(probe_errs)))
            finally:
                layout_mod.layout_tree = orig_lt

            counts["fields"] += 1
            per_field[fid] = field_res
    finally:
        layout_mod.layout_tree = orig_lt
        hl.animations_enabled = prev_hl_anim
        set_animations_enabled(prev_anim_pref)
        set_animations_frozen(prev_frozen)

    if extra_diff_vp_fields is not None and diff_vp:
        extra_diff_vp_fields.extend(diff_vp)
        return {
            "fields_checked": counts["fields"],
            "probes_checked": counts["probes"],
            "pos_probes": counts["pos_probes"],
            "neg_probes": counts["neg_probes"],
            "hover_layout_calls": counts["hover_layout_calls"],
            "failures": failures,
            "per_field": per_field,
            "deferred_diff_vp": len(diff_vp),
        }

    assert not failures, (
        "Bidirectional Hover-Field Oracle failed (%d/%d probes across %d fields): %s"
        % (len(failures), counts["probes"], counts["fields"], "; ".join(failures))
    )
    return {
        "fields_checked": counts["fields"],
        "probes_checked": counts["probes"],
        "pos_probes": counts["pos_probes"],
        "neg_probes": counts["neg_probes"],
        "hover_layout_calls": counts["hover_layout_calls"],
        "failures": 0,
    }


def _eval_deferred_hover_field_fields(manifest_path):
    """Evaluate hover-field families whose viewport differs from 1260x720 (e.g. `dropdown_row` @ 1080x720)."""
    from verify_closed_loop import _load_json

    manifest = _load_json(manifest_path)
    fields = manifest.get("fields") or []
    by_vp = {}
    for f in fields:
        vk = (int(f["viewport"][0]), int(f["viewport"][1]), float(f["gui_scale"]))
        if vk[0] == 1260 and vk[1] == 720:
            continue
        by_vp.setdefault(vk, []).append(f)

    agg = {
        "fields_checked": 0,
        "probes_checked": 0,
        "pos_probes": 0,
        "neg_probes": 0,
        "hover_layout_calls": 0,
        "failures": [],
        "per_field": {},
    }
    for (vw, vh, vsc), _sub in by_vp.items():
        with OreUiHeadlessSession(
            res={"phys_width": vw, "phys_height": vh, "gui_scale": vsc},
            touch_mode=False,
            animations_enabled=False,
            oracle_bg=False,
        ) as sub_hl:
            part = _run_hover_field_manifest(sub_hl, manifest_path, extra_diff_vp_fields=[])
            agg["fields_checked"] += part["fields_checked"]
            agg["probes_checked"] += part["probes_checked"]
            agg["pos_probes"] += part["pos_probes"]
            agg["neg_probes"] += part["neg_probes"]
            agg["hover_layout_calls"] += part["hover_layout_calls"]
            agg["failures"].extend(part["failures"])
            agg["per_field"].update(part["per_field"])
    return agg


def _fsm_hover_field_official_oracle(hl, mode="pc"):
    deferred = []
    return _run_hover_field_manifest(hl, _HOVER_FIELD_MANIFEST, extra_diff_vp_fields=deferred)


# ---------------------------------------------------------------------------
# FSM 16 (Stage 15 §15.1 Stage 2.2): Mealy Side-Effect Output Gate
#        Driven 100% by `docs/notification_manifest.json` & `docs/native_toast_truth.json`
# ---------------------------------------------------------------------------

# Non-interactive / async / alternate-fixture Checkpoint A triggers not wired in
# the offline `world-2` harness; EVERY interactive Checkpoint A trigger MUST run live!
_MEALY_DEFERRED_CHECKPOINT_A_TRIGGERS = {
    "ew_save_world": "requires_async_save_on_exit_task",
    "ew_export_template": "requires_template_export_action_not_in_world2_fixture",
    "ew_settings_unlocked": "requires_locked_template_world_fixture",
    "ew_world_converted_infinite": "requires_legacy_finite_world_fixture",
    "ew_clear_player_data": "requires_async_clear_player_data_task",
    "ew_missing_deps_download_complete": "requires_async_missing_dependencies_download_modal",
}


def _to_utf8_bytes(val):
    if val is None:
        return b""
    if isinstance(val, unicode):
        return val.encode("utf-8")
    return bytes(val)


def _sanitize_key_fragment(text):
    out = []
    for ch in _to_unicode_str(text):
        if ("a" <= ch <= "z") or ("A" <= ch <= "Z") or ("0" <= ch <= "9") or ch == "_":
            out.append(ch)
        else:
            out.append("_")
    return "".join(out)


def _format_manifest_copy(entry, arg=None):
    tmpl = _to_unicode_str(entry["official_zh_cn_template"])
    if arg is None:
        return tmpl
    arg_u = _to_unicode_str(arg)
    if entry.get("quote_arg"):
        arg_fmt = _to_unicode_str(entry.get("arg_format") or '"%s"')
        arg_u = arg_fmt % arg_u
    return tmpl.replace("%1$s", arg_u).replace("%s", arg_u)


class _MealyNotifSpy(object):
    """Synchronous listener capturing every enqueued snackbar/toast + audio output per Mealy edge."""

    def __init__(self, notif_mod, hl):
        self._notif = notif_mod
        self._hl = hl
        self._seen_sb_ids = set()
        self._seen_tt_ids = set()
        self.snackbars = []
        self.toasts = []

    def _on_sb(self):
        for item in list(getattr(self._notif, "_SNACKBAR_QUEUE", ())):
            iid = item.get("id")
            if iid not in self._seen_sb_ids:
                self._seen_sb_ids.add(iid)
                self.snackbars.append(dict(item))

    def _on_tt(self):
        for item in list(getattr(self._notif, "_TOAST_QUEUE", ())):
            iid = item.get("id")
            if iid not in self._seen_tt_ids:
                self._seen_tt_ids.add(iid)
                self.toasts.append(dict(item))

    def start(self):
        self._notif._SNACKBAR_LISTENERS.append(self._on_sb)
        self._notif._TOAST_LISTENERS.append(self._on_tt)

    def stop(self):
        if self._on_sb in self._notif._SNACKBAR_LISTENERS:
            self._notif._SNACKBAR_LISTENERS.remove(self._on_sb)
        if self._on_tt in self._notif._TOAST_LISTENERS:
            self._notif._TOAST_LISTENERS.remove(self._on_tt)

    def reset_edge(self, clear_queues=True):
        if clear_queues:
            self._notif.clear_snackbars()
            self._notif.clear_toasts()
        del self.snackbars[:]
        del self.toasts[:]
        self._hl.clear_sounds()


def _fsm_mealy_notification_manifest(hl, mode="pc"):
    """Verify Mealy side-effect outputs Lambda(s, a) = o from `docs/notification_manifest.json` & `docs/native_toast_truth.json`."""
    import oreui.core._notifications as notif_mod
    from oreui.templates.settings_screen import SettingsTemplate
    from oreui.templates.worlds_edit import EditWorldTemplate
    from oreui.tokens.harness_fixtures import get_fixture
    from verify_closed_loop import (
        _click_pack_tab,
        _find_visible_buttons,
        _load_json,
        _scroll_right_pane,
    )

    assert os.path.isfile(_to_unicode_path(_NOTIFICATION_MANIFEST_PATH)), (
        "Missing notification manifest: %s" % _NOTIFICATION_MANIFEST_PATH
    )
    assert os.path.isfile(_to_unicode_path(_NATIVE_TOAST_TRUTH_PATH)), (
        "Missing native toast truth: %s" % _NATIVE_TOAST_TRUTH_PATH
    )

    manifest = _load_json(_NOTIFICATION_MANIFEST_PATH)
    truth = _load_json(_NATIVE_TOAST_TRUTH_PATH)

    summary = manifest.get("summary") or {}
    assert int(summary.get("unmapped_js_sites", -1)) == 0, (
        "notification_manifest.json has unmapped_js_sites=%r" % (summary.get("unmapped_js_sites"),)
    )
    assert not (summary.get("missing_lang_keys") or []), (
        "notification_manifest.json has missing_lang_keys=%r" % (summary.get("missing_lang_keys"),)
    )
    assert not (summary.get("missing_js_offsets") or []), (
        "notification_manifest.json has missing_js_offsets=%r" % (summary.get("missing_js_offsets"),)
    )

    triggers_by_id = dict((t["trigger_id"], t) for t in (manifest.get("checkpoint_a_triggers") or ()))
    silent_by_id = dict((s["control_id"], s) for s in (manifest.get("silent_controls") or ()))

    # Read verified C++ ToastManager sound & duration rules directly from JSON truth
    sound_spec = (truth.get("queue_and_sound_rule") or {}).get("sounds", {}).get("default_show") or {}
    expected_toast_sound = _to_unicode_str(sound_spec.get("sound") or "random.toast")
    toast_sound_applies_to = set(sound_spec.get("applies_to") or ())
    toast_sound_token = expected_toast_sound.replace(".", "_")

    dur_rule = truth.get("display_duration_rule") or {}
    presets_sec = dur_rule.get("presets_sec") or {}
    extra_preset = int(dur_rule.get("extra_time_applies_only_when_preset_eq", 0))
    per_byte_sec = float(dur_rule.get("per_byte_sec", 0.05))
    sb_extra_max_sec = float((truth.get("snackbar") or {}).get("extra_display_time_max_sec", 3.0))
    tt_extra_max_sec = float((truth.get("popup") or {}).get("extra_display_time_max_sec", 7.0))

    # Cross-check manifest duration_rule matches native_toast_truth.json
    m_dur = (manifest.get("duration_rule") or {}).get("spec") or {}
    assert abs(float(m_dur.get("per_byte_sec", -1.0)) - per_byte_sec) < 1e-6
    assert abs(float(m_dur.get("snackbar_extra_max_sec", -1.0)) - sb_extra_max_sec) < 1e-6
    assert abs(float(m_dur.get("popup_extra_max_sec", -1.0)) - tt_extra_max_sec) < 1e-6

    def _expected_snackbar_ms(preset, msg_text):
        base_ms = float(presets_sec[str(int(preset))]) * 1000.0
        if int(preset) == extra_preset:
            b_len = len(_to_utf8_bytes(msg_text))
            return base_ms + min(sb_extra_max_sec * 1000.0, float(b_len) * per_byte_sec * 1000.0)
        return base_ms

    def _expected_toast_ms(preset, title_text, sub_text):
        base_ms = float(presets_sec[str(int(preset))]) * 1000.0
        if int(preset) == extra_preset:
            b_len = len(_to_utf8_bytes(title_text)) + len(_to_utf8_bytes(sub_text))
            return base_ms + min(tt_extra_max_sec * 1000.0, float(b_len) * per_byte_sec * 1000.0)
        return base_ms

    def _has_toast_sound(snd_list):
        for s in snd_list or ():
            sn = _to_unicode_str(s.get("sound_name") or "")
            if expected_toast_sound in sn or toast_sound_token in sn:
                return True
        return False

    scale = float(hl.gui_scale)
    vp_w = float(hl.res["phys_width"]) / scale
    vp_h = float(hl.res["phys_height"]) / scale

    # Read fixture names dynamically (zero hardcoded fixture copy!)
    worlds_fx = get_fixture("worlds_list_zh") or []
    w2_meta = next((w for w in worlds_fx if _to_unicode_str(w.get("id")) == "world-2"), None)
    assert w2_meta is not None, "Missing world-2 in worlds_list_zh fixture"
    world_name = _to_unicode_str(w2_meta.get("name"))

    packs_fx = get_fixture("resource_packs_zh") or {}
    rp_pool = list(packs_fx.get("activeTexturePacks") or ()) + list(packs_fx.get("availableTexturePacks") or ())
    bp_pool = list(packs_fx.get("activeBehaviorPacks") or ()) + list(packs_fx.get("availableBehaviorPacks") or ())
    rp_names = [_to_unicode_str(p["name"]) for p in rp_pool]
    bp_names = [_to_unicode_str(p["name"]) for p in bp_pool]

    def _extract_pack_name(btn_node, pool_names):
        _bx, by, _bw, bh = _node_rect_logical(btn_node)
        row_hits = [
            h for h in _find_ore_text(hl, min_x=vp_w * 0.25)
            if (by - 2.0) <= (h["y"] + h["h"] * 0.5) <= (by + bh + 2.0)
        ]
        for h in row_hits:
            txt = _to_unicode_str(h.get("text") or "").strip()
            if txt in pool_names:
                return txt
        for h in row_hits:
            txt = _to_unicode_str(h.get("text") or "").strip().rstrip(".")
            if len(txt) >= 3:
                for pname in pool_names:
                    if pname.startswith(txt) or txt in pname:
                        return pname
        return None

    def _scroll_node_into_view(node):
        gx, gy, _gw, gh = _node_rect_logical(node)
        if gy < 32.0 or (gy + gh) > (vp_h - 24.0):
            svs = [
                n for n in hl.find_nodes(lambda x: x.get("type") == "scroll_view" and _is_effectively_visible(x))
                if _node_rect_logical(n)[2] >= vp_w * 0.40
            ]
            if svs:
                svs.sort(key=lambda n: -_node_rect_logical(n)[2])
                sv = hl.session.context.get_top_screen().GetBaseUIControl(svs[0]["path"]).asScrollView()
                sv.SetScrollViewPos(max(0.0, float(sv.GetScrollViewPos() or 0.0) + (gy - vp_h * 0.45)))
                hl.step_frames(3)
        return hl.node_by_path(node["path"])

    def _click_text_hit(hit, settle_frames=16):
        px, py = hl.logical_to_phys(hit["x"] + hit["w"] * 0.5, hit["y"] + hit["h"] * 0.5)
        hl.click_phys(px, py, settle_frames=settle_frames)

    failures = []
    live_triggers_executed = set()
    live_silent_executed = set()
    edge_outcomes = {}

    def _record_fail(check_id, detail):
        failures.append("%s: %s" % (check_id, detail))
        edge_outcomes[check_id] = {"ok": False, "detail": detail}

    def _record_pass(check_id, info=None):
        edge_outcomes[check_id] = {"ok": True, "info": info or {}}

    def _fmt_u(val):
        return '"%s"' % _to_unicode_str(val)

    def _check_snackbar_edge(check_id, trigger_id, spy_obj, expected_msg, sounds, check_sound=False):
        live_triggers_executed.add(trigger_id)
        if not spy_obj.snackbars:
            _record_fail(
                check_id,
                "MISSING_TRIGGER (enqueued=0, expected=%s, i18n_key=%s)"
                % (_fmt_u(expected_msg), triggers_by_id[trigger_id]["i18n_key"]),
            )
            return
        got_msgs = [_to_unicode_str(it.get("message")) for it in spy_obj.snackbars]
        errs = []
        if len(got_msgs) != 1:
            errs.append("expected 1 snackbar, got %d ([%s])" % (len(got_msgs), ", ".join(_fmt_u(m) for m in got_msgs)))
        if got_msgs[0] != expected_msg:
            errs.append(
                "COPY_MISMATCH (got=%s != official=%s, i18n_key=%s)"
                % (_fmt_u(got_msgs[0]), _fmt_u(expected_msg), triggers_by_id[trigger_id]["i18n_key"])
            )
        if check_sound and ("snackbar" in toast_sound_applies_to):
            if not _has_toast_sound(sounds):
                snd_names = [_to_unicode_str(s.get("sound_name") or "") for s in sounds]
                errs.append("MISSING_SNACKBAR_SOUND (expected %s, got [%s])" % (_fmt_u(expected_toast_sound), ", ".join(_fmt_u(x) for x in snd_names)))
        if errs:
            _record_fail(check_id, "; ".join(errs))
        else:
            _record_pass(check_id, {"message": got_msgs[0]})

    spy = _MealyNotifSpy(notif_mod, hl)
    notif_mod.reset_notification_queues()
    notif_mod.set_notification_duration_preset(0)
    spy.start()

    try:
        # ------------------------------------------------------------------
        # 1. EditWorld -> Resource Packs (`/edit-world/world-2/resource-packs`)
        # ------------------------------------------------------------------
        _mount(hl, EditWorldTemplate(worldId="world-2", initialTab="resource_packs"), settle=14)

        # 1a. Activate an available resource pack -> addonPackActivated + random.toast
        _click_pack_tab(hl, 1)
        hl.step_frames(6)
        act_btns = sorted(
            _find_visible_buttons(hl, lambda n: "pack_action__" in (n.get("path") or "")),
            key=lambda n: _node_rect_logical(n)[1],
        )
        if not act_btns:
            # Expand collapsed "已拥有" accordion
            owned_hits = _find_ore_text(hl, text="已拥有", min_x=vp_w * 0.25)
            assert owned_hits, "Missing '已拥有' accordion on Resource Packs -> Available"
            _click_text_hit(owned_hits[0], settle_frames=18)
            act_btns = sorted(
                _find_visible_buttons(hl, lambda n: "pack_action__" in (n.get("path") or "")),
                key=lambda n: _node_rect_logical(n)[1],
            )
        assert act_btns, "No available resource pack activate button found"
        act_btn = _scroll_node_into_view(act_btns[0]) or act_btns[0]
        rp_act_name = _extract_pack_name(act_btn, rp_names)
        assert rp_act_name, "Could not resolve resource pack name on row for %r" % (act_btn["path"],)
        spy.reset_edge()
        hl.click_phys(*hl.node_center_phys(act_btn), settle_frames=16)
        rp_act_snds = hl.sounds(clear=True)
        _check_snackbar_edge(
            "ew_rp_activate",
            "ew_pack_activate",
            spy,
            _format_manifest_copy(triggers_by_id["ew_pack_activate"], rp_act_name),
            rp_act_snds,
            check_sound=True,
        )

        # 1b. Reorder active resource packs -> `"<worldName>" 已保存`
        _scroll_right_pane(hl, 0.0, min_width=vp_w * 0.40)
        _click_pack_tab(hl, 0)
        hl.step_frames(6)
        drag_hdls = sorted(
            _find_visible_buttons(hl, lambda n: "drag_handle__" in (n.get("path") or "")),
            key=lambda n: _node_rect_logical(n)[1],
        )
        assert len(drag_hdls) >= 2, "Expected >=2 active resource pack drag handles after activation, got %d" % len(drag_hdls)
        _scroll_node_into_view(drag_hdls[0])
        drag_hdls = sorted(
            _find_visible_buttons(hl, lambda n: "drag_handle__" in (n.get("path") or "")),
            key=lambda n: _node_rect_logical(n)[1],
        )
        h0, h1 = drag_hdls[0], drag_hdls[1]
        order_before = [_extract_pack_name(h, rp_names) for h in drag_hdls]
        x0, y0 = hl.node_center_phys(h0)
        x1, y1 = hl.node_center_phys(h1)
        spy.reset_edge()
        hl.drag_phys(x0, y0, x1, y1, steps=8, settle_frames=16)
        rp_reord_snds = hl.sounds(clear=True)
        drag_hdls_after = sorted(
            _find_visible_buttons(hl, lambda n: "drag_handle__" in (n.get("path") or "")),
            key=lambda n: _node_rect_logical(n)[1],
        )
        order_after = [_extract_pack_name(h, rp_names) for h in drag_hdls_after]
        if order_after == order_before:
            _record_fail(
                "ew_rp_reorder_action",
                "Drag reorder did not change active pack order (before=[%s], after=[%s])"
                % (", ".join(_fmt_u(x) for x in order_before), ", ".join(_fmt_u(x) for x in order_after)),
            )
        _check_snackbar_edge(
            "ew_rp_reorder_saved",
            "ew_pack_reorder_saved",
            spy,
            _format_manifest_copy(triggers_by_id["ew_pack_reorder_saved"], world_name),
            rp_reord_snds,
            check_sound=False,
        )

        # 1c. Deactivate an active resource pack -> addonPackDeactivated
        deact_btns = sorted(
            _find_visible_buttons(hl, lambda n: "pack_action__" in (n.get("path") or "")),
            key=lambda n: _node_rect_logical(n)[1],
        )
        assert deact_btns, "No active resource pack deactivate button found"
        deact_btn = _scroll_node_into_view(deact_btns[0]) or deact_btns[0]
        rp_deact_name = _extract_pack_name(deact_btn, rp_names)
        assert rp_deact_name, "Could not resolve active resource pack name on row for %r" % (deact_btn["path"],)
        spy.reset_edge()
        hl.click_phys(*hl.node_center_phys(deact_btn), settle_frames=16)
        rp_deact_snds = hl.sounds(clear=True)
        _check_snackbar_edge(
            "ew_rp_deactivate",
            "ew_pack_deactivate",
            spy,
            _format_manifest_copy(triggers_by_id["ew_pack_deactivate"], rp_deact_name),
            rp_deact_snds,
            check_sound=False,
        )

        # 1d. Toggle Shared Packs (`sharedPacks`) False -> True (MUST emit globalPacksDeactivatedSnackbarMessage)
        #     and True -> False (MUST stay strictly silent: 0 snackbars!)
        _scroll_right_pane(hl, 0.0, min_width=vp_w * 0.40)
        hl.step_frames(3)
        sp_lbls = _find_ore_text(hl, text="共享包", min_x=vp_w * 0.25)
        assert sp_lbls, "Missing '共享包' switch row on Resource Packs tab"
        sp_y = sp_lbls[0]["y"] + sp_lbls[0]["h"] * 0.5
        sp_sws = _find_visible_buttons(
            hl,
            lambda n: _node_rect_logical(n)[0] >= vp_w * 0.55
            and 26.0 <= _node_rect_logical(n)[2] <= 34.0
            and 14.0 <= _node_rect_logical(n)[3] <= 18.0,
        )
        assert sp_sws, "Missing '共享包' OreSwitch button"
        sp_sw = min(sp_sws, key=lambda n: abs((_node_rect_logical(n)[1] + _node_rect_logical(n)[3] * 0.5) - sp_y))
        sp_cx, sp_cy = hl.node_center_phys(sp_sw)

        spy.reset_edge()
        hl.click_phys(sp_cx, sp_cy, settle_frames=16)
        sp_on_snds = hl.sounds(clear=True)
        _check_snackbar_edge(
            "ew_rp_shared_packs_on",
            "ew_resource_packs_shared_packs_on",
            spy,
            _format_manifest_copy(triggers_by_id["ew_resource_packs_shared_packs_on"]),
            sp_on_snds,
            check_sound=False,
        )

        # 1e. Toggle Shared Packs True -> False: MUST be strictly silent!
        live_silent_executed.add("ew_resource_packs_shared_packs_off")
        spy.reset_edge()
        hl.click_phys(sp_cx, sp_cy, settle_frames=12)
        exp_off_cnt = int(silent_by_id["ew_resource_packs_shared_packs_off"].get("expected_notification_count", 0))
        if len(spy.snackbars) != exp_off_cnt:
            _record_fail(
                "ew_rp_shared_packs_off_silent",
                "Expected %d snackbars on sharedPacks True->False, got %d (%r)"
                % (exp_off_cnt, len(spy.snackbars), [_to_unicode_str(x.get("message")) for x in spy.snackbars]),
            )
        else:
            _record_pass("ew_rp_shared_packs_off_silent", {"count": 0})

        # ------------------------------------------------------------------
        # 2. EditWorld -> Behavior Packs (`/edit-world/world-2/behavior-packs`)
        # ------------------------------------------------------------------
        _mount(hl, EditWorldTemplate(worldId="world-2", initialTab="behavior_packs"), settle=14)
        _click_pack_tab(hl, 1)
        hl.step_frames(6)
        bp_act_btns = sorted(
            _find_visible_buttons(hl, lambda n: "pack_action__" in (n.get("path") or "")),
            key=lambda n: _node_rect_logical(n)[1],
        )
        assert bp_act_btns, "No available behavior pack activate button found"
        bp_act_btn = _scroll_node_into_view(bp_act_btns[0]) or bp_act_btns[0]
        bp_act_name = _extract_pack_name(bp_act_btn, bp_names)
        assert bp_act_name, "Could not resolve behavior pack name on row for %r" % (bp_act_btn["path"],)
        spy.reset_edge()
        hl.click_phys(*hl.node_center_phys(bp_act_btn), settle_frames=16)
        bp_act_snds = hl.sounds(clear=True)
        _check_snackbar_edge(
            "ew_bp_activate",
            "ew_pack_activate",
            spy,
            _format_manifest_copy(triggers_by_id["ew_pack_activate"], bp_act_name),
            bp_act_snds,
            check_sound=False,
        )

        _click_pack_tab(hl, 0)
        hl.step_frames(6)
        bp_deact_btns = sorted(
            _find_visible_buttons(hl, lambda n: "pack_action__" in (n.get("path") or "")),
            key=lambda n: _node_rect_logical(n)[1],
        )
        assert bp_deact_btns, "No active behavior pack deactivate button found"
        bp_deact_btn = _scroll_node_into_view(bp_deact_btns[0]) or bp_deact_btns[0]
        bp_deact_name = _extract_pack_name(bp_deact_btn, bp_names)
        assert bp_deact_name, "Could not resolve active behavior pack name on row for %r" % (bp_deact_btn["path"],)
        spy.reset_edge()
        hl.click_phys(*hl.node_center_phys(bp_deact_btn), settle_frames=16)
        bp_deact_snds = hl.sounds(clear=True)
        _check_snackbar_edge(
            "ew_bp_deactivate",
            "ew_pack_deactivate",
            spy,
            _format_manifest_copy(triggers_by_id["ew_pack_deactivate"], bp_deact_name),
            bp_deact_snds,
            check_sound=False,
        )

        # ------------------------------------------------------------------
        # 3. EditWorld -> Advanced (`/edit-world/world-2/advanced`): Copy Seed
        # ------------------------------------------------------------------
        _mount(hl, EditWorldTemplate(worldId="world-2", initialTab="advanced"), settle=14)
        seed_hits = _find_ore_text(hl, text="复制种子", min_x=vp_w * 0.30)
        assert seed_hits, "Missing '复制种子' button on EditWorld -> Advanced"
        spy.reset_edge()
        _click_text_hit(seed_hits[0], settle_frames=16)
        seed_snds = hl.sounds(clear=True)
        _check_snackbar_edge(
            "ew_advanced_copy_seed",
            "ew_advanced_copy_seed",
            spy,
            _format_manifest_copy(triggers_by_id["ew_advanced_copy_seed"]),
            seed_snds,
            check_sound=False,
        )

        # ------------------------------------------------------------------
        # 4. EditWorld -> General (`/edit-world/world-2/general`):
        #    Duplicate World, Export World, Confirm Delete World
        # ------------------------------------------------------------------
        _mount(hl, EditWorldTemplate(worldId="world-2", initialTab="general"), settle=38)
        _scroll_right_pane(hl, 100.0, min_width=vp_w * 0.40)
        hl.step_frames(3)

        # 4a. Duplicate World (`复制世界`)
        dup_hits = _find_ore_text(hl, text="复制世界", min_x=vp_w * 0.30)
        assert dup_hits, "Missing '复制世界' button on EditWorld -> General"
        spy.reset_edge()
        _click_text_hit(dup_hits[0], settle_frames=16)
        dup_snds = hl.sounds(clear=True)
        _check_snackbar_edge(
            "ew_duplicate_world",
            "ew_duplicate_world",
            spy,
            _format_manifest_copy(triggers_by_id["ew_duplicate_world"], world_name),
            dup_snds,
            check_sound=False,
        )

        # 4b. Export World (`导出世界`)
        exp_hits = _find_ore_text(hl, text="导出世界", min_x=vp_w * 0.30)
        assert exp_hits, "Missing '导出世界' button on EditWorld -> General"
        spy.reset_edge()
        _click_text_hit(exp_hits[0], settle_frames=16)
        exp_snds = hl.sounds(clear=True)
        _check_snackbar_edge(
            "ew_export_world",
            "ew_export_world",
            spy,
            _format_manifest_copy(triggers_by_id["ew_export_world"]),
            exp_snds,
            check_sound=False,
        )

        # 4c. Confirm Delete World (`删除世界` -> modal confirm `删除世界`)
        del_hits = _find_ore_text(hl, text="删除世界", min_x=vp_w * 0.30)
        assert del_hits, "Missing '删除世界' button on EditWorld -> General"
        _click_text_hit(del_hits[0], settle_frames=6)
        assert _find_ore_text(hl, text="你确定吗？"), "Delete World confirmation modal did not open"
        modal_del_hits = [
            h for h in _find_ore_text(hl, text="删除世界")
            if "ew_main_shell__" not in _to_unicode_str(h.get("native_path") or "")
        ]
        assert modal_del_hits, "Missing confirm '删除世界' button inside Delete World modal"
        spy.reset_edge()
        _click_text_hit(modal_del_hits[0], settle_frames=16)
        del_snds = hl.sounds(clear=True)
        _check_snackbar_edge(
            "ew_delete_world",
            "ew_delete_world",
            spy,
            _format_manifest_copy(triggers_by_id["ew_delete_world"], world_name),
            del_snds,
            check_sound=False,
        )

        # ------------------------------------------------------------------
        # 5. Settings -> General (Copy Build Info) & Accessibility (`acc-notif-duration`)
        # ------------------------------------------------------------------
        _mount(hl, SettingsTemplate(initialCategory="general", inGame=False), settle=14)
        hl.step_frames(10)  # allow below-fold progressive hydration
        bi_btns = hl.find_nodes(
            lambda n: n.get("type") == "button"
            and _is_effectively_visible(n)
            and "general_buildInfo__" in (n.get("path") or "")
        )
        if not bi_btns:
            _scroll_right_pane(hl, 100.0, min_width=vp_w * 0.40)
            hl.step_frames(6)
            bi_btns = hl.find_nodes(
                lambda n: n.get("type") == "button"
                and _is_effectively_visible(n)
                and "general_buildInfo__" in (n.get("path") or "")
            )
        assert bi_btns, "Missing Copy Build Info button (`general_buildInfo__`) on Settings -> General"
        bi_btn = _scroll_node_into_view(bi_btns[0]) or bi_btns[0]
        spy.reset_edge()
        hl.click_phys(*hl.node_center_phys(bi_btn), settle_frames=16)
        bi_snds = hl.sounds(clear=True)
        _check_snackbar_edge(
            "settings_general_copy_build_info",
            "settings_general_copy_build_info",
            spy,
            _format_manifest_copy(triggers_by_id["settings_general_copy_build_info"]),
            bi_snds,
            check_sound=False,
        )

        # 5b. Silent control: Settings -> Accessibility -> `acc-notif-duration` (0 -> 1 -> 0, 0 snackbars!)
        _mount(hl, SettingsTemplate(initialCategory="accessibility", inGame=False), settle=14)
        hl.step_frames(10)
        dur_btns = hl.find_nodes(
            lambda n: n.get("type") == "button"
            and _is_effectively_visible(n)
            and "cw_op_acc_notif_duration__" in (n.get("path") or "")
        )
        assert dur_btns, "Missing `acc-notif-duration` control on Settings -> Accessibility"
        live_silent_executed.add("settings_accessibility_notification_duration")
        seg1_cands = [b for b in dur_btns if "/seg_1__" in (b.get("path") or "")]
        spy.reset_edge()
        if seg1_cands:
            t_btn = _scroll_node_into_view(seg1_cands[0]) or seg1_cands[0]
            hl.click_phys(*hl.node_center_phys(t_btn), settle_frames=6)
        else:
            t_btn = _scroll_node_into_view(dur_btns[0]) or dur_btns[0]
            hl.click_phys(*hl.node_center_phys(t_btn), settle_frames=4)
            dd_opt1 = hl.find_nodes(
                lambda n: n.get("type") == "button"
                and _is_effectively_visible(n)
                and "dd_opt_1__" in (n.get("path") or "")
            )
            assert dd_opt1, "Missing dd_opt_1 for acc-notif-duration dropdown"
            hl.click_phys(*hl.node_center_phys(dd_opt1[0]), settle_frames=6)
        exp_dur_silent = int(silent_by_id["settings_accessibility_notification_duration"].get("expected_notification_count", 0))
        dur_errs = []
        if len(spy.snackbars) != exp_dur_silent:
            dur_errs.append("expected %d snackbars, got %d" % (exp_dur_silent, len(spy.snackbars)))
        if notif_mod.get_notification_duration_preset() != 1:
            dur_errs.append("preset did not update to 1 (got %r)" % (notif_mod.get_notification_duration_preset(),))
        if dur_errs:
            _record_fail("settings_acc_notif_duration_silent", "; ".join(dur_errs))
        else:
            _record_pass("settings_acc_notif_duration_silent", {"preset": 1, "snackbars": 0})
        notif_mod.set_notification_duration_preset(0)

        # ------------------------------------------------------------------
        # 6. Friends Drawer (Gamertag Copy + 3000ms Throttle via Virtual Clock)
        # ------------------------------------------------------------------
        _mount(hl, EditWorldTemplate(worldId="world-2", initialTab="general"), settle=38)
        sbtns = _find_visible_buttons(
            hl,
            lambda n: _node_rect_logical(n)[1] <= 12.0
            and _node_rect_logical(n)[0] >= (vp_w - 110.0)
            and _node_rect_logical(n)[2] >= 35.0,
        )
        assert sbtns, "Missing Social header button on EditWorld"
        hl.click_phys(*hl.node_center_phys(sbtns[0]), settle_frames=24)

        def _find_copy_gamertag_target():
            # 1) Explicit copy_gamertag keyed button inside Social Drawer
            keyed = _find_visible_buttons(
                hl,
                lambda n: _node_rect_logical(n)[0] >= (vp_w - 210.0)
                and (
                    "copy_gamertag" in (n.get("path") or "").lower()
                    or "gamertag_copy" in (n.get("path") or "").lower()
                ),
            )
            if keyed:
                return ("dedicated_key", hl.node_center_phys(keyed[0]))
            # 2) Button labeled "复制玩家代号" / "复制代号" / "复制" inside Social Drawer
            for lbl_cand in ("复制玩家代号", "复制游戏代号", "复制代号", "复制"):
                hits = _find_ore_text(hl, text=lbl_cand, min_x=vp_w - 210.0)
                if hits:
                    return ("dedicated_label:" + lbl_cand, hl.logical_to_phys(hits[0]["x"] + hits[0]["w"] * 0.5, hits[0]["y"] + hits[0]["h"] * 0.5))
            return (None, None)

        gt_kind, gt_xy = _find_copy_gamertag_target()
        if gt_xy is None:
            # In official Bedrock, clicking "搜索人员" opens AddFriendSideMenu containing CopyGamertag
            srch_hits = _find_ore_text(hl, text="搜索人员", min_x=vp_w - 210.0)
            if srch_hits:
                _click_text_hit(srch_hits[0], settle_frames=8)
                gt_kind, gt_xy = _find_copy_gamertag_target()
        if gt_xy is None:
            # Fallback to self player card (`fr_self_0__`) on untouched oreui so we prove BOTH missing copy & missing 3s throttle!
            self_btns = _find_visible_buttons(
                hl,
                lambda n: "fr_self_0__" in (n.get("path") or "") and _node_rect_logical(n)[0] >= (vp_w - 210.0),
            )
            assert self_btns, "Missing CopyGamertag button AND self player card (`fr_self_0__`) inside Social Drawer"
            gt_kind = "fallback_fr_self_0"
            gt_xy = hl.node_center_phys(self_btns[0])

        gt_entry = triggers_by_id["social_copy_gamertag"]
        gt_exp_msg = _format_manifest_copy(gt_entry)
        gt_throttle_sec = float(gt_entry.get("throttle_ms", 3000)) / 1000.0
        live_triggers_executed.add("social_copy_gamertag")

        # 6a. First click -> MUST enqueue official `gamertagCopied`
        spy.reset_edge()
        hl.click_phys(gt_xy[0], gt_xy[1], settle_frames=10)
        gt_snds_1 = hl.sounds(clear=True)
        _check_snackbar_edge(
            "social_copy_gamertag_click1",
            "social_copy_gamertag",
            spy,
            gt_exp_msg,
            gt_snds_1,
            check_sound=False,
        )

        # 6b. Second click within `< throttle_ms` (0.5s < 3.0s) -> MUST be throttled (0 snackbars!)
        hl.step_frames(5, dt=0.1)  # +0.5s virtual time (still well inside 3.0s window)
        spy.reset_edge()
        hl.click_phys(gt_xy[0], gt_xy[1], settle_frames=6)
        if len(spy.snackbars) != 0:
            _record_fail(
                "social_copy_gamertag_throttle_within_3s",
                "THROTTLE_MISSING (clicked again within <%.1fs on %s; expected 0 snackbars, got %d: [%s])"
                % (
                    gt_throttle_sec,
                    gt_kind,
                    len(spy.snackbars),
                    ", ".join(_fmt_u(x.get("message")) for x in spy.snackbars),
                ),
            )
        else:
            _record_pass("social_copy_gamertag_throttle_within_3s", {"throttled": True})

        # 6c. Advance virtual clock past `> throttle_ms` (+3.2s) and click again -> MUST emit official copy again!
        hl.step_frames(32, dt=0.1)  # +3.2s virtual time -> elapsed > 3.0s
        spy.reset_edge()
        hl.click_phys(gt_xy[0], gt_xy[1], settle_frames=10)
        gt_snds_3 = hl.sounds(clear=True)
        _check_snackbar_edge(
            "social_copy_gamertag_after_3s",
            "social_copy_gamertag",
            spy,
            gt_exp_msg,
            gt_snds_3,
            check_sound=False,
        )

        # ------------------------------------------------------------------
        # 7. C++ Hold-Duration Formula (`extraDisplayTime`), Strict FIFO,
        #    Host Mounting (`OreToastHost` on Settings & EditWorld),
        #    and Snackbar `"random.toast"` Sound
        # ------------------------------------------------------------------
        # 7a. Hold-duration formula across presets 0, 1, 2 for BOTH Snackbar and Popup (OreToast)
        sb_cases = (
            ("short", "Hi"),
            ("utf8", _format_manifest_copy(triggers_by_id["ew_export_world"])),
            ("long_cap", "A" * 200),
        )
        tt_cases = (
            ("short", "Hi", "OK"),
            ("utf8", "成就解锁", "获取木头"),
            ("long_cap", "T" * 100, "S" * 100),
        )
        for preset in (0, 1, 2):
            notif_mod.set_notification_duration_preset(preset)
            for tag, msg_u in sb_cases:
                notif_mod.clear_snackbars()
                notif_mod.queue_snackbar(_to_utf8_bytes(msg_u))
                act = notif_mod.get_active_snackbar()
                exp_ms = _expected_snackbar_ms(preset, msg_u)
                got_ms = float(act["duration_ms"]) if act else -1.0
                cid = "cpp_duration_snackbar_p%d_%s" % (preset, tag)
                if abs(got_ms - exp_ms) > 1.0:
                    _record_fail(
                        cid,
                        "EXTRA_DISPLAY_TIME_MISMATCH (preset=%d, bytes=%d, got=%.1fms != expected=%.1fms)"
                        % (preset, len(_to_utf8_bytes(msg_u)), got_ms, exp_ms),
                    )
                else:
                    _record_pass(cid, {"ms": got_ms})
            for tag, t_u, s_u in tt_cases:
                notif_mod.clear_toasts()
                notif_mod.queue_toast(title=_to_utf8_bytes(t_u), subtitle=_to_utf8_bytes(s_u))
                act = notif_mod.get_active_toast()
                exp_ms = _expected_toast_ms(preset, t_u, s_u)
                got_ms = float(act["duration_ms"]) if act else -1.0
                cid = "cpp_duration_toast_p%d_%s" % (preset, tag)
                if abs(got_ms - exp_ms) > 1.0:
                    _record_fail(
                        cid,
                        "EXTRA_DISPLAY_TIME_MISMATCH (preset=%d, bytes=%d, got=%.1fms != expected=%.1fms)"
                        % (preset, len(_to_utf8_bytes(t_u)) + len(_to_utf8_bytes(s_u)), got_ms, exp_ms),
                    )
                else:
                    _record_pass(cid, {"ms": got_ms})
        notif_mod.set_notification_duration_preset(0)
        notif_mod.reset_notification_queues()

        # 7b. Strict FIFO queue policy (snackbar_can_merge == False)
        if not bool((truth.get("queue_and_sound_rule") or {}).get("snackbar_can_merge", False)):
            notif_mod.clear_snackbars()
            id1 = notif_mod.queue_snackbar(b"FIFO_A", duration_ms=1000.0)
            id2 = notif_mod.queue_snackbar(b"FIFO_B", duration_ms=1000.0)
            id3 = notif_mod.queue_snackbar(b"FIFO_A", duration_ms=1000.0)
            q_msgs = [_to_unicode_str(x.get("message")) for x in notif_mod._SNACKBAR_QUEUE]
            if q_msgs != ["FIFO_A", "FIFO_B", "FIFO_A"] or not (id1 < id2 < id3):
                _record_fail("cpp_snackbar_strict_fifo", "Expected ['FIFO_A','FIFO_B','FIFO_A'], got %r" % (q_msgs,))
            else:
                _record_pass("cpp_snackbar_strict_fifo", {"order": q_msgs})
            notif_mod.clear_snackbars()

        # 7c. OreToastHost MUST be mounted on BOTH SettingsTemplate AND EditWorldTemplate!
        for host_tag, screen_builder in (
            ("settings_toast_host", lambda: SettingsTemplate(initialCategory="general", inGame=False)),
            ("edit_world_toast_host", lambda: EditWorldTemplate(worldId="world-2", initialTab="general")),
        ):
            _mount(hl, screen_builder(), settle=12)
            notif_mod.reset_notification_queues()
            hl.clear_sounds()
            notif_mod.queue_toast(title=_to_utf8_bytes("成就解锁"), subtitle=_to_utf8_bytes("获取木头"), duration_ms=1500.0)
            hl.step_frames(36)
            t_nodes = hl.find_nodes(
                lambda n: "toast_anim_wrap__" in (n.get("path") or "") and _is_effectively_visible(n)
            )
            t_snds = hl.sounds(clear=True)
            if not t_nodes:
                _record_fail(host_tag, "MISSING_ORE_TOAST_HOST (`toast_anim_wrap__` did not mount on screen!)")
            elif ("popup" in toast_sound_applies_to) and (not _has_toast_sound(t_snds)):
                _record_fail(
                    host_tag,
                    "MISSING_TOAST_SOUND (expected %r, got %r)"
                    % (expected_toast_sound, [_to_unicode_str(s.get("sound_name") or "") for s in t_snds]),
                )
            else:
                _record_pass(host_tag, {"mounted": True, "sound": True})
            notif_mod.reset_notification_queues()

        # 7d. Snackbar show sound MUST emit `random.toast` (per `docs/native_toast_truth.json` ToastType != 0xd)
        if "snackbar" in toast_sound_applies_to:
            notif_mod.reset_notification_queues()
            hl.clear_sounds()
            notif_mod.queue_snackbar(
                _to_utf8_bytes(_format_manifest_copy(triggers_by_id["ew_export_world"])),
                duration_ms=500.0,
            )
            hl.step_frames(16)
            sb_vis = hl.find_nodes(
                lambda n: "snackbar_anim_wrap__" in (n.get("path") or "") and _is_effectively_visible(n)
            )
            sb_snds = hl.sounds(clear=True)
            if not sb_vis:
                _record_fail("cpp_snackbar_show_sound", "OreSnackbar did not mount on EditWorldTemplate!")
            elif not _has_toast_sound(sb_snds):
                _record_fail(
                    "cpp_snackbar_show_sound",
                    "MISSING_SNACKBAR_SOUND (expected %s on snackbar show, got [%s])"
                    % (_fmt_u(expected_toast_sound), ", ".join(_fmt_u(s.get("sound_name") or "") for s in sb_snds)),
                )
            else:
                _record_pass("cpp_snackbar_show_sound", {"sound": expected_toast_sound})
            notif_mod.reset_notification_queues()

        # ------------------------------------------------------------------
        # 8. Manifest Coverage Guard (100% of Checkpoint A triggers + silent controls)
        # ------------------------------------------------------------------
        all_manifest_triggers = set(triggers_by_id.keys())
        covered_triggers = live_triggers_executed | set(_MEALY_DEFERRED_CHECKPOINT_A_TRIGGERS.keys())
        uncovered_triggers = sorted(all_manifest_triggers - covered_triggers)
        unknown_deferred = sorted(set(_MEALY_DEFERRED_CHECKPOINT_A_TRIGGERS.keys()) - all_manifest_triggers)
        overlap_deferred = sorted(live_triggers_executed & set(_MEALY_DEFERRED_CHECKPOINT_A_TRIGGERS.keys()))
        if uncovered_triggers or unknown_deferred or overlap_deferred:
            _record_fail(
                "manifest_trigger_coverage_guard",
                "uncovered=%r unknown_deferred=%r overlap=%r"
                % (uncovered_triggers, unknown_deferred, overlap_deferred),
            )
        else:
            _record_pass(
                "manifest_trigger_coverage_guard",
                {"live": len(live_triggers_executed), "deferred": len(_MEALY_DEFERRED_CHECKPOINT_A_TRIGGERS)},
            )

        all_manifest_silent = set(silent_by_id.keys())
        uncovered_silent = sorted(all_manifest_silent - live_silent_executed)
        if uncovered_silent:
            _record_fail("manifest_silent_coverage_guard", "uncovered_silent=%r" % (uncovered_silent,))
        else:
            _record_pass("manifest_silent_coverage_guard", {"live": len(live_silent_executed)})
    finally:
        spy.stop()
        notif_mod.reset_notification_queues()
        notif_mod.set_notification_duration_preset(0)

    assert not failures, (
        "Mealy Notification Side-Effect Gate failed (%d failures across %d checks in mode=%s):\n  - %s"
        % (len(failures), len(edge_outcomes), mode, "\n  - ".join(failures))
    )
    return {
        "mode": mode,
        "manifest_triggers_total": len(triggers_by_id),
        "live_triggers_executed": len(live_triggers_executed),
        "deferred_triggers_categorized": len(_MEALY_DEFERRED_CHECKPOINT_A_TRIGGERS),
        "silent_controls_verified": len(live_silent_executed),
        "checks_passed": len(edge_outcomes),
        "failures": 0,
    }


def run_channel4_fsm_suite(modes=("pc", "touch", "compact_4x")):
    """Run all atomic FSM suites parameterized across PC, Touch, and Compact 1920x1080@4x modes."""
    per_mode_suites = [
        ("fsm_1_buttons_12_roles", _fsm_buttons),
        ("fsm_2_switches_and_hardcore", _fsm_switches),
        ("fsm_3_sliders_zero_rewind", _fsm_sliders),
        ("fsm_4_selection_and_dropdown", _fsm_selection_dropdown),
        ("fsm_5_inputs_and_searchbar", _fsm_inputs),
        ("fsm_6_containers_scroll_shields", _fsm_containers_and_overlays),
        ("fsm_7_snackbar_toast_transitions", _fsm_notifications_and_transitions),
    ]
    shared_extended_suites = [
        ("fsm_10_official_audio_oracle", _fsm_official_audio_oracle),
        ("fsm_11_cold_texture_audit", _fsm_cold_texture_audit),
        ("fsm_12_universal_drag_fsm", _fsm_universal_drag_fsm),
        ("fsm_13_visual_hitbox_parity", _fsm_visual_hitbox_parity),
        ("fsm_14_remount_global_coherence", _fsm_remount_global_coherence),
        ("fsm_15_cross_layer_hover_occlusion", _fsm_cross_layer_hover_occlusion),
        ("fsm_16_mealy_notifications", _fsm_mealy_notification_manifest),
    ]
    results = []
    for mode in modes:
        is_touch = (mode == "touch")
        res_cfg = (
            {"phys_width": 1920, "phys_height": 1080, "gui_scale": 4.0}
            if mode == "compact_4x"
            else {"phys_width": 1260, "phys_height": 720, "gui_scale": 2.0}
        )
        pc_hp_partial = None
        pc_hp_t0 = None
        pc_hf_partial = None
        pc_hf_t0 = None
        real_clock = time.time
        with OreUiHeadlessSession(
            res=res_cfg,
            touch_mode=is_touch,
            animations_enabled=True,
            oracle_bg=False,
        ) as hl:
            suites = list(per_mode_suites)
            if not is_touch:
                suites.append(("fsm_8_checkpoint_a_official_anims", _fsm_checkpoint_a_official_anims))
            if mode == "compact_4x":
                suites.append(("fsm_9_hover_pressed_official_oracle", _fsm_hover_pressed_4x_official_oracle))
            elif mode == "touch":
                suites.append(("fsm_8_pressed_official_oracle", _fsm_pressed_touch_official_oracle))
            suites.extend(shared_extended_suites)
            for base_name, fn in suites:
                name = "%s_%s" % (mode, base_name)
                t0 = real_clock()
                try:
                    meta = fn(hl, mode="touch" if is_touch else "pc")
                    meta["viewport_mode"] = mode
                    results.append({"name": name, "mode": mode, "passed": True, "ms": round((real_clock() - t0) * 1000.0, 1), "meta": meta})
                    _safe_print("  [PASS] %-44s (%.0f ms) %s" % (name, results[-1]["ms"], json.dumps(meta, ensure_ascii=True)[:115]))
                except Exception as exc:
                    import traceback
                    results.append({"name": name, "mode": mode, "passed": False, "ms": round((real_clock() - t0) * 1000.0, 1), "error": traceback.format_exc()})
                    _safe_print("  [FAIL] %-44s | %r" % (name, exc))
            if mode == "pc":
                pc_hp_t0 = real_clock()
                try:
                    pc_hp_partial = _fsm_hover_pressed_official_oracle(hl, mode="pc")
                except Exception as exc:
                    import traceback
                    results.append({"name": "pc_fsm_9_hover_pressed_official_oracle", "mode": "pc", "passed": False, "ms": round((real_clock() - pc_hp_t0) * 1000.0, 1), "error": traceback.format_exc()})
                    _safe_print("  [FAIL] %-44s | %r" % ("pc_fsm_9_hover_pressed_official_oracle", exc))

                pc_hf_t0 = real_clock()
                try:
                    pc_hf_partial = _fsm_hover_field_official_oracle(hl, mode="pc")
                except Exception as exc:
                    import traceback
                    results.append({"name": "pc_fsm_16_hover_field_official_oracle", "mode": "pc", "passed": False, "ms": round((real_clock() - pc_hf_t0) * 1000.0, 1), "error": traceback.format_exc()})
                    _safe_print("  [FAIL] %-44s | %r" % ("pc_fsm_16_hover_field_official_oracle", exc))

        # Merge deferred diff-viewport controls (e.g. `ore_dropdown` @ 1080x720) in a clean top-level session!
        if mode == "pc" and pc_hp_partial is not None:
            name = "pc_fsm_9_hover_pressed_official_oracle"
            try:
                sub = _eval_deferred_diff_vp_controls(_HOVER_ORACLE_MANIFEST, is_touch=False, is_4x=False)
                tot_checked = pc_hp_partial["controls_checked"] + sub["controls_checked"]
                tot_states = pc_hp_partial["states_checked"] + sub["states_checked"]
                tot_ink = pc_hp_partial["ink_checks"] + sub["ink_checks"]
                all_pix_fails = list(pc_hp_partial["failures"]) + list(sub["failures"])
                all_ink_fails = list(pc_hp_partial["ink_failures"]) + list(sub["ink_failures"])
                all_fails = all_pix_fails + ["INK:" + x for x in all_ink_fails]
                assert not all_fails, (
                    "Strict Hover/Pressed Oracle failed (%d issues, %d controls, %d states compared, min_area=%dpx, thr=10): %s"
                    % (
                        len(all_fails),
                        tot_checked,
                        tot_states,
                        pc_hp_partial["min_area"],
                        "; ".join(all_fails),
                    )
                )
                meta = {
                    "controls_checked": tot_checked,
                    "states_checked": tot_states,
                    "ink_checks": tot_ink,
                    "min_area": pc_hp_partial["min_area"],
                    "failures": 0,
                    "viewport_mode": "pc",
                }
                results.append({"name": name, "mode": "pc", "passed": True, "ms": round((real_clock() - pc_hp_t0) * 1000.0, 1), "meta": meta})
                _safe_print("  [PASS] %-44s (%.0f ms) %s" % (name, results[-1]["ms"], json.dumps(meta, ensure_ascii=True)[:115]))
            except Exception as exc:
                import traceback
                results.append({"name": name, "mode": "pc", "passed": False, "ms": round((real_clock() - pc_hp_t0) * 1000.0, 1), "error": traceback.format_exc()})
                _safe_print("  [FAIL] %-44s | %r" % (name, exc))

        # Merge deferred diff-viewport hover-field families (e.g. `dropdown_row` @ 1080x720) cleanly!
        if mode == "pc" and pc_hf_partial is not None:
            name = "pc_fsm_16_hover_field_official_oracle"
            try:
                sub_hf = _eval_deferred_hover_field_fields(_HOVER_FIELD_MANIFEST)
                tot_fields = pc_hf_partial["fields_checked"] + sub_hf["fields_checked"]
                tot_probes = pc_hf_partial["probes_checked"] + sub_hf["probes_checked"]
                tot_pos = pc_hf_partial["pos_probes"] + sub_hf["pos_probes"]
                tot_neg = pc_hf_partial["neg_probes"] + sub_hf["neg_probes"]
                tot_lt = pc_hf_partial["hover_layout_calls"] + sub_hf["hover_layout_calls"]
                all_hf_fails = list(pc_hf_partial["failures"]) + list(sub_hf["failures"])
                assert not all_hf_fails, (
                    "Bidirectional Hover-Field Oracle failed (%d/%d probes across %d fields): %s"
                    % (len(all_hf_fails), tot_probes, tot_fields, "; ".join(all_hf_fails))
                )
                meta = {
                    "fields_checked": tot_fields,
                    "probes_checked": tot_probes,
                    "pos_probes": tot_pos,
                    "neg_probes": tot_neg,
                    "hover_layout_calls": tot_lt,
                    "failures": 0,
                    "viewport_mode": "pc",
                }
                results.append({"name": name, "mode": "pc", "passed": True, "ms": round((real_clock() - pc_hf_t0) * 1000.0, 1), "meta": meta})
                _safe_print("  [PASS] %-44s (%.0f ms) %s" % (name, results[-1]["ms"], json.dumps(meta, ensure_ascii=True)[:115]))
            except Exception as exc:
                import traceback
                results.append({"name": name, "mode": "pc", "passed": False, "ms": round((real_clock() - pc_hf_t0) * 1000.0, 1), "error": traceback.format_exc()})
                _safe_print("  [FAIL] %-44s | %r" % (name, exc))
    passed = sum(1 for r in results if r["passed"])
    return {"passed": passed == len(results), "pass_count": passed, "total_count": len(results), "checks": results}


def main():
    parser = argparse.ArgumentParser(description="Channel 4 Multi-Env (PC + Touch + Compact 4x) Atomic Control FSM Verification Gate")
    parser.add_argument("--modes", default="pc,touch,compact_4x", help="Comma-separated modes: pc,touch,compact_4x")
    parser.add_argument("--out", default=_DEFAULT_OUT)
    args = parser.parse_args()
    modes = tuple(m.strip() for m in args.modes.split(",") if m.strip())
    _safe_print("=== Channel 4: Multi-Env (PC + Touch + Compact 4x) Atomic Control Full-FSM Gate ===")
    res = run_channel4_fsm_suite(modes=modes)
    _ensure_dirs(os.path.dirname(os.path.abspath(args.out)))
    with io.open(_to_unicode_path(args.out), "w", encoding="utf-8") as f:
        f.write(unicode(json.dumps(_coerce_unicode(res), indent=2, ensure_ascii=False)))
    _safe_print("=== Channel 4 Summary: %d / %d PASS ===" % (res["pass_count"], res["total_count"]))
    sys.exit(0 if res["passed"] else 1)


if __name__ == "__main__":
    main()
