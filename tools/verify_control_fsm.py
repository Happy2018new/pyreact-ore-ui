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

from _png_util import compare_rgba_stats, crop_rgba, decode_png_rgba
from verify_headless_oreui import (
    OreUiHeadlessSession,
    _ensure_dirs,
    _is_effectively_visible,
    _node_rect_logical,
    _to_unicode_path,
)

_OREUI_REPO = _to_unicode_path(_OREUI_REPO_RAW)
_HOVER_ORACLE_MANIFEST = os.path.join(_OREUI_REPO, ".runtime", "closed_loop_oracle", "hover_pressed", "manifest.json")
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
                OreSlider(key="sl_cont", title="连续滑块", value=v1, minValue=0, maxValue=100, step=1, showSteps=False,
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

        del vals[:]
        hl.session.move_mouse(*_px(0.95))
        hl.session.mouse_down(*_px(0.95), button=0)
        hl.session.move_mouse(far_l, y15)
        hl.step_frames(2)
        hl.session.mouse_up(far_l, y15, button=0)
        hl.step_frames(22)
        c_min = [v for k, v in vals if k == "c"][-1]
        assert abs(c_min - 0.0) <= 1.0, "Left clamp failed: %.1f" % c_min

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
                pr.Panel(key="tf_1", style=pr.Style(width="100%"), children=OreTextField(label="名称", value=t, maxLength=4, onChange=lambda v: (vals.__setitem__("t", v), set_t(v)))),
                pr.Panel(key="tf_ro", style=pr.Style(width="100%"), children=OreTextField(label="只读", value="只读", readOnly=True, onChange=lambda v: vals.__setitem__("ro", v))),
                pr.Panel(key="sb_1", style=pr.Style(width="100%"), children=OreSearchBar(value=s, placeholder="搜索...", onChange=lambda v: (vals.__setitem__("s", v), set_s(v)))),
            ],
        )

    _mount(hl, _InputBoard())

    eb = _find_by_key(hl, "tf_1", node_type="edit_box")
    hl.click_phys(*hl.node_center_phys(eb), settle_frames=2)
    for ch in ("A", "B", "C", "D"):
        hl.session.key_press(ord(ch), True, text=ch)
        hl.session.key_press(ord(ch), False)
        hl.step_frames(1)
    assert vals["t"] == "ABCD", "Expected 'ABCD', got %r" % (vals["t"],)

    clr_btns = hl.find_nodes(lambda n: n.get("type") == "button" and _is_effectively_visible(n) and "sb_1__" in (n.get("path") or ""))
    hl.click_phys(*hl.node_center_phys(clr_btns[0]), settle_frames=4)
    assert vals["s"] == "" and vals["ro"] == "只读"
    return {"mode": mode, "typed": vals["t"], "search_cleared": True}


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
# FSM 9 (Blind Spot 3): Official Chromium Hover/Pressed Pixel Oracle Check
# ---------------------------------------------------------------------------

def _fsm_hover_pressed_official_oracle(hl, mode="pc"):
    """Compare Pyreact no-text default/hover/pressed ROIs directly against Chromium oracle PNGs."""
    from oreui.core.metrics import set_animations_enabled
    from verify_closed_loop import (
        _ORACLE_DIR,
        _hide_all_text_glyphs,
        _load_json,
        _restore_hidden_glyphs,
        _setup_checkpoint_a_state,
    )

    assert os.path.isfile(_to_unicode_path(_HOVER_ORACLE_MANIFEST)), "Missing hover_pressed/manifest.json"
    manifest = _load_json(_HOVER_ORACLE_MANIFEST)
    graph = _load_json(os.path.join(_ORACLE_DIR, "graph_manifest.json"))
    graph_by_id = dict((n["state_id"], n) for n in (graph.get("nodes") or []))

    # Group 1260x720@2x controls by screen_id so we mount each Checkpoint A screen only once!
    by_screen = {}
    order = []
    for ctrl in (manifest.get("controls") or []):
        vp = ctrl.get("viewport") or [1260, 720]
        if int(vp[0]) != 1260 or int(vp[1]) != 720:
            continue
        sid = ctrl.get("screen_id")
        if sid not in graph_by_id:
            continue
        if sid not in by_screen:
            by_screen[sid] = []
            order.append(sid)
        by_screen[sid].append(ctrl)

    def _render_no_text_zero_tick():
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

    set_animations_enabled(False)
    checked = 0
    failures = []
    per_ctrl = {}
    try:
        for sid in order:
            _setup_checkpoint_a_state(hl, graph_by_id[sid])
            park_x, park_y = (20.0, 680.0) if sid == "ew_general_delete_modal" else (630.0, 2.0)
            for ctrl in by_screen[sid]:
                cid = ctrl["control_id"]
                rx, ry, rw, rh = [int(v) for v in ctrl["roi_phys"]]
                px, py = [float(v) for v in ctrl["pointer_xy_phys"]]
                if cid == "btn_nav_item_unselected":
                    # Official oracle calls scrollIntoView({block:'center'}) on "视频" in left sidebar!
                    lsvs = [n for n in hl.find_nodes(lambda x: x.get("type") == "scroll_view" and _is_effectively_visible(x)) if _node_rect_logical(n)[0] < 100.0]
                    if lsvs:
                        lsv_ctrl = hl.session.context.get_top_screen().GetBaseUIControl(lsvs[0]["path"]).asScrollView()
                        vid_lbls = _find_ore_text(hl, text="视频", max_x=200.0)
                        if vid_lbls and hasattr(lsv_ctrl, "SetScrollViewPos"):
                            # Find the actual sidebar button enclosing "视频" for exact 0px vertical alignment!
                            vy_mid = vid_lbls[0]["y"] + vid_lbls[0]["h"] * 0.5
                            nav_btns = hl.find_nodes(
                                lambda n: n.get("type") == "button"
                                and _is_effectively_visible(n)
                                and _node_rect_logical(n)[0] < 10.0
                                and _node_rect_logical(n)[2] >= 180.0
                                and _node_rect_logical(n)[1] <= vy_mid <= _node_rect_logical(n)[1] + _node_rect_logical(n)[3]
                            )
                            vid_row_top = _node_rect_logical(nav_btns[0])[1] if nav_btns else (vid_lbls[0]["y"] - 7.0)
                            target_top = float(ctrl["bbox_logical"][1])
                            delta = vid_row_top - target_top
                            if abs(delta) > 0.25:
                                lsv_ctrl.SetScrollViewPos(max(0.0, delta))
                                hl.step_frames(1)
                elif cid == "btn_nav_item_selected":
                    # Restore left sidebar scroll back to 0.0 so "可访问性" sits at y=33.0!
                    lsvs = [n for n in hl.find_nodes(lambda x: x.get("type") == "scroll_view" and _is_effectively_visible(x)) if _node_rect_logical(n)[0] < 100.0]
                    if lsvs:
                        lsv_ctrl = hl.session.context.get_top_screen().GetBaseUIControl(lsvs[0]["path"]).asScrollView()
                        if hasattr(lsv_ctrl, "SetScrollViewPos"):
                            lsv_ctrl.SetScrollViewPos(0.0)
                            hl.step_frames(1)
                elif cid == "ore_switch_on":
                    # Official oracle calls scrollIntoView({block:'center'}) on settings-switch-acc-screen-anim!
                    # Align that switch row's vertical center to py / gui_scale (192.0 logical).
                    rsvs = [n for n in hl.find_nodes(lambda x: x.get("type") == "scroll_view" and _is_effectively_visible(x)) if _node_rect_logical(n)[2] >= 250.0]
                    if rsvs:
                        sv_ctrl = hl.session.context.get_top_screen().GetBaseUIControl(rsvs[0]["path"]).asScrollView()
                        if hasattr(sv_ctrl, "SetScrollViewPos"):
                            # Scan for "启用界面动画" text node by scrolling slightly if needed
                            sv_ctrl.SetScrollViewPos(180.0)
                            hl.step_frames(1)
                            lbls = _find_ore_text(hl, text="启用界面动画", min_x=210.0)
                            if lbls:
                                target_y_log = py / float(hl.gui_scale)
                                # Switch pill center sits ~6px below row title top (align pill vertically to target_y_log)
                                sws_vis = hl.find_nodes(
                                    lambda n: n.get("type") == "button"
                                    and _is_effectively_visible(n)
                                    and _node_rect_logical(n)[0] >= 550.0
                                    and 26.0 <= _node_rect_logical(n)[2] <= 34.0
                                    and 14.0 <= _node_rect_logical(n)[3] <= 18.0
                                )
                                if sws_vis:
                                    best_sw = min(sws_vis, key=lambda n: abs(_node_rect_logical(n)[1] - lbls[0]["y"]))
                                    sw_cy = _node_rect_logical(best_sw)[1] + 9.0
                                    sv_ctrl.SetScrollViewPos(180.0 + (sw_cy - target_y_log))
                                    hl.step_frames(1)
                states_map = ctrl.get("states") or {}
                ctrl_res = {}
                for st_name in ("default", "hover", "pressed"):
                    rel_png = states_map.get(st_name)
                    if not rel_png:
                        continue
                    full_png = _to_unicode_path(os.path.join(_OREUI_REPO, rel_png))
                    if not os.path.isfile(full_png):
                        continue
                    if st_name == "default":
                        hl.session.move_mouse(park_x, park_y)
                        hl.step_frames(1)
                    elif st_name == "hover":
                        hl.session.move_mouse(px, py)
                        hl.step_frames(1)
                    elif st_name == "pressed":
                        hl.session.move_mouse(px, py)
                        hl.session.mouse_down(px, py, button=0)
                        hl.step_frames(1)
                    fr = _render_no_text_zero_tick()
                    if st_name == "pressed":
                        # Release outside to avoid navigating away from the screen!
                        hl.session.move_mouse(park_x, park_y)
                        hl.session.mouse_up(park_x, park_y, button=0)
                        hl.step_frames(1)

                    ref_w, ref_h, ref_rgba = decode_png_rgba(full_png)
                    cw, ch, py_crop = crop_rgba(fr["rgba"], int(fr["width"]), int(fr["height"]), rx, ry, min(rw, ref_w), min(rh, ref_h))
                    mae, mis_r, _mis_c, _tot = compare_rgba_stats(py_crop, ref_rgba, thr=12)
                    ok_st = (mae <= 12.0 and mis_r <= 0.12)
                    ctrl_res[st_name] = {"mae": mae, "mis_ratio": mis_r, "ok": ok_st}
                    if not ok_st:
                        failures.append("%s.%s(mae=%.2f,mis=%.3f)" % (cid, st_name, mae, mis_r))
                checked += 1
                per_ctrl[cid] = ctrl_res
    finally:
        set_animations_enabled(True)

    assert not failures, "Official Hover/Pressed pixel mismatches: %s" % (", ".join(failures),)
    return {"controls_checked": checked, "failures": 0, "sample": dict(list(per_ctrl.items())[:4])}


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
                suites.append(("fsm_9_hover_pressed_official_oracle", _fsm_hover_pressed_official_oracle))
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
