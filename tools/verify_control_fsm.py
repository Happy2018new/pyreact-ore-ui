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
_AUDIO_MANIFEST_PATH = os.path.join(_OREUI_REPO, "docs", "audio_manifest.json")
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
    hl.push_element(element, settle_frames=settle)
    _park(hl)
    hl.clear_sounds()


def _ctrl_alpha(hl, path):
    top = hl.session.context.get_top_screen()
    ctrl = top.GetBaseUIControl(path) if top is not None else None
    if ctrl is None or not hasattr(ctrl, "GetAlpha"):
        return None
    return float(ctrl.GetAlpha())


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
    return round(tx / float(sw), 4)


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

        # Drag-out cancel: release outside -> 0 clicks, 0 sounds, visual back to default!
        hl.session.move_mouse(2.0, 2.0)
        hl.session.mouse_up(2.0, 2.0, button=0)
        hl.step_frames(2)
        assert len(clicks) == 0, "%s (%s): drag-out cancel wrongly fired clicks=%r" % (key, mode, clicks)
        assert len(hl.sounds(clear=True)) == 0, "%s (%s): drag-out cancel wrongly fired sounds" % (key, mode)
        assert _diff_pixel_count(c_def, _node_crop(hl, node)) == 0, "%s (%s): drag-out cancel did not restore default" % (key, mode)

        # Drag-out then re-arm inside -> fires strictly 1 click + 1 sound!
        hl.session.move_mouse(cx, cy)
        hl.session.mouse_down(cx, cy, button=0)
        hl.step_frames(1)
        hl.session.move_mouse(2.0, 2.0)
        hl.step_frames(1)
        hl.session.move_mouse(cx, cy)
        hl.step_frames(1)
        hl.session.mouse_up(cx, cy, button=0)
        hl.step_frames(2)
        rearm_snds = hl.sounds(clear=True)
        assert len(clicks) == 1, "%s (%s): re-arm click expected 1, got %r" % (key, mode, clicks)
        assert len(rearm_snds) == 1, "%s (%s): re-arm click expected 1 sound, got %d" % (key, mode, len(rearm_snds))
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
        return hl.logical_to_phys(gx + gw * norm_val, mid_y_log)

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
        for _ in range(22):
            hl.step_frames(1)
            traj_a.append(_slider_vis_norm(hl, c_path))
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
        assert a_layouts == 0, "%s track-click triggered %d layout_tree calls" % (mode, a_layouts)

        # Scenario B: Track Click + 150ms Hold + Release (0.15 -> 0.85): advances during hold, ZERO rewind on release!
        x85, y85 = _px(0.85)
        hl.session.move_mouse(x85, y85)
        hl.session.mouse_down(x85, y85, button=0)
        hold_traj = []
        for _ in range(9):  # 150ms hold
            hl.step_frames(1)
            hold_traj.append(_slider_vis_norm(hl, c_path))
        v_before_up = hold_traj[-1]
        assert v_before_up > 0.50, "%s 150ms hold did not advance visual thumb: %r" % (mode, hold_traj)
        hl.session.mouse_up(x85, y85, button=0)
        hl.step_frames(1)
        v_after_up = _slider_vis_norm(hl, c_path)
        assert v_after_up >= v_before_up - 0.03, "%s 150ms hold REWOUND on mouse_up! %.4f -> %.4f" % (mode, v_before_up, v_after_up)
        hl.step_frames(20)
        v_b_end = _slider_vis_norm(hl, c_path)
        assert abs(v_b_end - 0.85) <= 0.02, "%s 150ms hold end off target: %.4f" % (mode, v_b_end)

        # Scenario C: Thumb Drag (0.85 -> 0.35) — PC=0ms instant follow vs Touch=300ms spring chase!
        hl.session.move_mouse(x85, y85)
        hl.session.mouse_down(x85, y85, button=0)
        hl.step_frames(1)
        drag_targets = [0.83, 0.75, 0.65, 0.55, 0.45, 0.35]
        max_pc_lag = 0.0
        touch_step1_lag = 0.0
        for idx, tgt in enumerate(drag_targets):
            dx, dy = _px(tgt)
            hl.session.move_mouse(dx, dy)
            hl.step_frames(1)
            vn = _slider_vis_norm(hl, c_path)
            sn = _slider_sensor_norm(hl, c_path)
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
            assert max_pc_lag <= 0.04, "PC thumb drag should be 0ms linear, got max_lag=%.4f" % max_pc_lag
            assert (max(post_drag) - min(post_drag)) <= 0.015, "PC thumb drag had post-release bounce: %r" % (post_drag[:8],)
        else:
            assert touch_step1_lag > 0.06, "Touch thumb drag should 300ms-spring chase finger, got lag=%.4f" % touch_step1_lag
            assert abs(post_drag[-1] - 0.35) <= 0.02, "Touch thumb drag did not settle to 0.35: %.4f" % post_drag[-1]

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
        sgx, sgy, sgw, sgh = _node_rect_logical(s_step)
        stx, sty = hl.logical_to_phys(sgx + sgw * 0.95, sgy + sgh * 0.5)
        del vals[:]
        hl.click_phys(stx, sty, settle_frames=22)
        s_vals = [v for k, v in vals if k == "s"]
        assert s_vals and s_vals[-1] == 3, "Stepped slider expected 3, got %r" % (s_vals,)

        # Disabled slider
        dgx, dgy, dgw, dgh = _node_rect_logical(s_dis)
        dtx, dty = hl.logical_to_phys(dgx + dgw * 0.8, dgy + dgh * 0.5)
        del vals[:]
        hl.clear_sounds()
        hl.click_phys(dtx, dty, settle_frames=4)
        assert not [v for k, v in vals if k == "d"] and len(hl.sounds(clear=True)) == 0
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
    return {"mode": mode, "checkbox_radio_seg_dd_ok": True}


# ---------------------------------------------------------------------------
# FSM 5: TextField & SearchBar
# ---------------------------------------------------------------------------

def _fsm_inputs(hl, mode="pc"):
    pr = hl.pyreact
    from oreui.components.inputs import OreSearchBar, OreTextField

    vals = {"t": "", "s": "红石", "ro": "只读"}

    @pr.Component
    def _InputBoard():
        t, set_t = pr.use_state("")
        s, set_s = pr.use_state("红石")
        return pr.Panel(
            style=pr.Style(width="100%", height="100%", padding=12.0, flexDirection=pr.FlexDirection.column, gap=8.0),
            children=[
                pr.Panel(key="tf_1", style=pr.Style(width="100%"), children=OreTextField(label="名称", value=t, maxLength=8, onChange=lambda v: (vals.__setitem__("t", v), set_t(v)))),
                pr.Panel(key="tf_ro", style=pr.Style(width="100%"), children=OreTextField(label="只读", value="只读", readOnly=True, onChange=lambda v: vals.__setitem__("ro", v))),
                pr.Panel(key="sb_1", style=pr.Style(width="100%"), children=OreSearchBar(value=s, placeholder="搜索...", onChange=lambda v: (vals.__setitem__("s", v), set_s(v)))),
            ],
        )

    _mount(hl, _InputBoard())

    eb = _find_by_key(hl, "tf_1", node_type="edit_box")
    hl.click_phys(*hl.node_center_phys(eb), settle_frames=2)
    for ch in ("测", "试", "A", "B", "C"):
        code = ord(ch) if ord(ch) < 128 else 0
        hl.session.key_press(code, True, text=ch)
        hl.session.key_press(code, False)
        hl.step_frames(1)
    assert vals["t"] == "测试ABC", "Expected '测试ABC', got %r" % (vals["t"],)
    # Blur input so movable-type OreFieldText renders and verify G6 dynamic text bounds & zero overlap!
    hl.click_phys(2.0, 2.0, settle_frames=2)
    dyn_meta = _assert_dynamic_text_geometry(hl, ["名称", "测试ABC", "只读"], label="fsm5_inputs_cjk_ascii")

    clr_btns = hl.find_nodes(lambda n: n.get("type") == "button" and _is_effectively_visible(n) and "sb_1__" in (n.get("path") or ""))
    hl.click_phys(*hl.node_center_phys(clr_btns[0]), settle_frames=4)
    assert vals["s"] == "" and vals["ro"] == "只读"
    return {"mode": mode, "typed": vals["t"], "search_cleared": True, "dynamic_text_ok": True, "typed_w": dyn_meta["测试ABC"]["w"]}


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
    assert sb_y > (vp_h - 40.0), "Mojang snackbar must sit ~12px from bottom, got y=%.1f (vp_h=%.1f)" % (sb_y, vp_h)
    assert 10.0 <= sb_h <= 16.0, "Mojang toast_screen.json snackbar height must be ~12px (with 2px shadow <=16), got %.1f" % sb_h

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


def _run_hover_pressed_manifest(hl, manifest_path, is_touch=False, is_4x=False, extra_diff_vp_controls=None):
    """Run strict 8-connected component + text-ink verification across ALL controls in `manifest_path`."""
    from oreui.core.metrics import set_animations_enabled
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
                cur_hl.click_phys(px, py, settle_frames=2)
                cur_hl.session.move_mouse(park_x, park_y)
                cur_hl.step_frames(1)

            # Check official CSS text ink color against live Pyreact OreText color!
            tc = ctrl.get("text_colors")
            if tc and st_name in tc and cid not in ("ore_checkbox_off", "ore_checkbox_on", "hardcore_switch_off"):
                live_rgb = _probe_live_text_rgb_for_control(cur_hl, ctrl, st_name)
                if live_rgb is not None:
                    counts["ink"] += 1
                    exp_rgb = [int(v) for v in tc[st_name]]
                    d_rgb = max(abs(live_rgb[k] - exp_rgb[k]) for k in range(3))
                    if d_rgb > 16:
                        ink_failures.append("%s.%s(py=%s!=ref=%s)" % (cid, st_name, live_rgb, exp_rgb))

            fr = _render_no_text_zero_tick(cur_hl)
            if st_name == "pressed":
                cur_hl.session.move_mouse(park_x, park_y)
                cur_hl.session.mouse_up(park_x, park_y, button=0)
                cur_hl.step_frames(1)

            ref_w, ref_h, ref_rgba = decode_png_rgba(full_png)
            cw, ch, py_crop = crop_rgba(fr["rgba"], int(fr["width"]), int(fr["height"]), rx, ry, min(rw, ref_w), min(rh, ref_h))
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

        counts["checked"] += 1
        per_ctrl[cid] = ctrl_res

    set_animations_enabled(False)
    try:
        # Evaluate controls matching current viewport inside `hl` without nesting OreUiHeadlessSession!
        # Any mismatched-viewport controls (e.g. `ore_dropdown` @ 1080x720) are collected into
        # `extra_diff_vp_controls` or evaluated directly if `hl` already matches their viewport.
        same_vp = [c for c in controls if int(c["viewport"][0]) == hl_w and int(c["viewport"][1]) == hl_h]
        diff_vp = [c for c in controls if int(c["viewport"][0]) != hl_w or int(c["viewport"][1]) != hl_h]

        for ctrl in same_vp:
            _eval_one_control(hl, ctrl, min_area)

        if extra_diff_vp_controls is not None and diff_vp:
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
    finally:
        set_animations_enabled(True)

    all_fails = failures + ["INK:" + x for x in ink_failures]
    assert not all_fails, (
        "Strict Hover/Pressed Oracle failed (%d/%d controls, %d/%d states failed, min_area=%dpx, thr=%d): %s"
        % (
            sum(1 for v in per_ctrl.values() if any(not s["ok"] for s in v.values())),
            counts["checked"],
            len(failures),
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
        if vk[0] == 1260 and vk[1] == 720:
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
            style=pr.Style(width="100%", height="100%", padding=12.0, flexDirection=pr.FlexDirection.column, gap=6.0),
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
                pr.Panel(key="au_sb", style=pr.Style(width="100%"), children=OreSearchBar(value=sb, onChange=set_sb)),
                pr.Panel(key="au_tf", style=pr.Style(width="100%"), children=OreTextField(label="限长", value=tf, maxLength=2, onChange=set_tf)),
                OrePortalHost(),
            ],
        )

    _mount(hl, _AudioControlsBoard())

    # ore_slider
    sl_n = _find_by_key(hl, "au_sl", node_type="slider")
    sgx, sgy, sgw, sgh = _node_rect_logical(sl_n)
    hl.clear_sounds()
    hl.click_phys(*hl.logical_to_phys(sgx + sgw * 0.25, sgy + sgh * 0.5), settle_frames=6)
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
    sb_clr = hl.find_nodes(lambda n: n.get("type") == "button" and _is_effectively_visible(n) and "au_sb__" in (n.get("path") or ""))
    hl.clear_sounds()
    hl.click_phys(*hl.node_center_phys(sb_clr[0]), settle_frames=3)
    _record_rule("ore_searchbar_clear", hl.sounds(clear=True))

    # ore_textfield_reject: test typing beyond maxLength=2 (and verify `play_semantic_sound("reject")` resolves `ui.reject`)
    eb = _find_by_key(hl, "au_tf", node_type="edit_box")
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

    # Close drawer via scrim click (scrim covers left [0, sw-drawer_w], so x=200px hits scrim cleanly!)
    hl.clear_sounds()
    hl.click_phys(200.0, 200.0, settle_frames=20)
    _record_rule("ore_drawer_close", hl.sounds(clear=True))

    # ore_modal_scrim (open modal, then click outside scrim -> strictly 0 sounds!)
    hl.click_phys(*hl.node_center_phys(_find_by_key(hl, "au_open_md", node_type="button")), settle_frames=6)
    hl.clear_sounds()
    hl.click_phys(200.0, 200.0, settle_frames=6)
    _record_rule("ore_modal_scrim", hl.sounds(clear=True))

    # ore_toast -> random.toast
    hl.clear_sounds()
    queue_toast(title="系统通知", subtitle="测试音效", duration_ms=300.0)
    hl.step_frames(6)
    _record_rule("ore_toast", hl.sounds(clear=True))

    # ore_snackbar -> silent (0 sounds)
    hl.clear_sounds()
    queue_snackbar("静默提示条", duration_ms=300.0)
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
        with OreUiHeadlessSession(
            res=res_cfg,
            touch_mode=is_touch,
            animations_enabled=True,
            oracle_bg=False,
        ) as hl:
            suites = list(per_mode_suites)
            if not is_touch:
                suites.append(("fsm_8_checkpoint_a_official_anims", _fsm_checkpoint_a_official_anims))
            if mode == "pc":
                suites.append(("fsm_10_official_audio_oracle", _fsm_official_audio_oracle))
            elif mode == "compact_4x":
                suites.append(("fsm_9_hover_pressed_official_oracle", _fsm_hover_pressed_4x_official_oracle))
            elif mode == "touch":
                suites.append(("fsm_8_pressed_official_oracle", _fsm_pressed_touch_official_oracle))
            for base_name, fn in suites:
                name = "%s_%s" % (mode, base_name)
                t0 = time.time()
                try:
                    meta = fn(hl, mode="touch" if is_touch else "pc")
                    meta["viewport_mode"] = mode
                    results.append({"name": name, "mode": mode, "passed": True, "ms": round((time.time() - t0) * 1000.0, 1), "meta": meta})
                    _safe_print("  [PASS] %-44s (%.0f ms) %s" % (name, results[-1]["ms"], json.dumps(meta, ensure_ascii=True)[:115]))
                except Exception as exc:
                    import traceback
                    results.append({"name": name, "mode": mode, "passed": False, "ms": round((time.time() - t0) * 1000.0, 1), "error": traceback.format_exc()})
                    _safe_print("  [FAIL] %-44s | %r" % (name, exc))
            if mode == "pc":
                pc_hp_t0 = time.time()
                try:
                    pc_hp_partial = _fsm_hover_pressed_official_oracle(hl, mode="pc")
                except Exception as exc:
                    import traceback
                    results.append({"name": "pc_fsm_9_hover_pressed_official_oracle", "mode": "pc", "passed": False, "ms": round((time.time() - pc_hp_t0) * 1000.0, 1), "error": traceback.format_exc()})
                    _safe_print("  [FAIL] %-44s | %r" % ("pc_fsm_9_hover_pressed_official_oracle", exc))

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
                per_ctrl_all = dict(pc_hp_partial["per_ctrl"])
                per_ctrl_all.update(sub["per_ctrl"])
                all_fails = all_pix_fails + ["INK:" + x for x in all_ink_fails]
                assert not all_fails, (
                    "Strict Hover/Pressed Oracle failed (%d/%d controls, %d/%d states failed, min_area=%dpx, thr=10): %s"
                    % (
                        sum(1 for v in per_ctrl_all.values() if any(not s["ok"] for s in v.values())),
                        tot_checked,
                        len(all_pix_fails),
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
                results.append({"name": name, "mode": "pc", "passed": True, "ms": round((time.time() - pc_hp_t0) * 1000.0, 1), "meta": meta})
                _safe_print("  [PASS] %-44s (%.0f ms) %s" % (name, results[-1]["ms"], json.dumps(meta, ensure_ascii=True)[:115]))
            except Exception as exc:
                import traceback
                results.append({"name": name, "mode": "pc", "passed": False, "ms": round((time.time() - pc_hp_t0) * 1000.0, 1), "error": traceback.format_exc()})
                _safe_print("  [FAIL] %-44s | %r" % (name, exc))
    passed = sum(1 for r in results if r["passed"])
    return {"passed": passed == len(results), "pass_count": passed, "total_count": len(results), "checks": results}


def main():
    parser = argparse.ArgumentParser(description="Channel 4 Multi-Env (PC + Touch + Compact 4x) Atomic Control FSM Verification Gate")
    parser.add_argument("--modes", default="pc,touch,compact_4x", help="Comma-separated modes: pc,touch,compact_4x")
    parser.add_argument("--out", default=_DEFAULT_OUT)
    args = parser.parse_args()
    modes = tuple(m.strip() for m in args.modes.split(",") if m.strip())
    _safe_print("=== Channel 4: Dual-Env (PC + Touch) Atomic Control Full-FSM Gate ===")
    res = run_channel4_fsm_suite(modes=modes)
    _ensure_dirs(os.path.dirname(os.path.abspath(args.out)))
    with io.open(_to_unicode_path(args.out), "w", encoding="utf-8") as f:
        f.write(unicode(json.dumps(_coerce_unicode(res), indent=2, ensure_ascii=False)))
    _safe_print("=== Channel 4 Summary: %d / %d PASS ===" % (res["pass_count"], res["total_count"]))
    sys.exit(0 if res["passed"] else 1)


if __name__ == "__main__":
    main()
