# -*- coding: utf-8 -*-
# pylint: disable=unexpected-keyword-arg,E1123
"""Fixed-geometry 6-primitive parity showcase board for dual-engine testing (Python 2.7)."""

import mod.client.extraClientApi as clientApi
import pyreact

from oreui.components import (
    OreButton,
    OreModal,
    OreScrollView,
    OreSlider,
    OreText,
    OreTextField,
)
from oreui.core import NativeOrePressable, palette_color

_PARITY = {
    "events": [],
    "states": {
        "btn_clicks": 0,
        "scroll_child_clicks": 0,
        "slider_val": 50.0,
        "step_val": 0.0,
        "raw_slider_val": 2.0,
        "input_text": "",
        "input_focus_count": 0,
        "input_blur_count": 0,
        "caret_visible_on_focus": False,
        "scroll_input_text": "InitText",
        "scroll_input_focus_count": 0,
        "scroll_input_blur_count": 0,
        "scroll_input_submit_count": 0,
        "scroll_caret_visible_on_focus": False,
        "modal_open": False,
        "modal_open_clicks": 0,
        "modal_close_clicks": 0,
        "under_modal_clicks": 0,
    },
    "paths": {},
    "scroll_ctrl": None,
}
_PP_WRAP_VERSION = object()


def _to_utf8(val):
    if val is None:
        return ""
    if isinstance(val, str):
        return val
    if isinstance(val, unicode):
        return val.encode("utf-8")
    return str(val)


def _log_event(ev_type, value=None):
    entry = {"type": str(ev_type)}
    if value is not None:
        entry["value"] = value
    _PARITY["events"].append(entry)


def reset_parity_log():
    """Clear recorded parity events without mutating mounted control refs."""
    del _PARITY["events"][:]
    return {"ok": True, "events": 0}


def _reset_parity_states():
    del _PARITY["events"][:]
    _PARITY["states"] = {
        "btn_clicks": 0,
        "scroll_child_clicks": 0,
        "slider_val": 50.0,
        "step_val": 0.0,
        "raw_slider_val": 2.0,
        "input_text": "",
        "input_focus_count": 0,
        "input_blur_count": 0,
        "caret_visible_on_focus": False,
        "scroll_input_text": "InitText",
        "scroll_input_focus_count": 0,
        "scroll_input_blur_count": 0,
        "scroll_input_submit_count": 0,
        "scroll_caret_visible_on_focus": False,
        "modal_open": False,
        "modal_open_clicks": 0,
        "modal_close_clicks": 0,
        "under_modal_clicks": 0,
    }
    _PARITY["paths"] = {}
    _PARITY["scroll_ctrl"] = None


def _get_active_host():
    host = pyreact.host._ACTIVE_HOST[0]
    if host is None and pyreact.navigator.top is not None:
        host = pyreact.navigator.top._host
    return host


def _is_pp_btn(args):
    btn_path = _PARITY["paths"].get("pp_btn")
    if not btn_path or not isinstance(args, dict):
        return False
    return args.get("ButtonPath") == btn_path


def _pp_btn_hover_in(screen, args):
    if _is_pp_btn(args):
        _log_event("btn_hover_in")
    screen._ore_dispatch_hover_in(args)


def _pp_btn_hover_out(screen, args):
    if _is_pp_btn(args):
        _log_event("btn_hover_out")
    screen._ore_dispatch_hover_out(args)


def _pp_btn_down(screen, args):
    if _is_pp_btn(args):
        _log_event("btn_down")
    screen._ore_dispatch_touch_down(args)


def _pp_btn_move(screen, args):
    if _is_pp_btn(args):
        _log_event("btn_move")
    screen._ore_dispatch_touch_move(args)


def _pp_btn_move_out(screen, args):
    if _is_pp_btn(args):
        _log_event("btn_move_out")
    screen._ore_dispatch_touch_move_out(args)


def _pp_btn_move_in(screen, args):
    if _is_pp_btn(args):
        _log_event("btn_move_in")
    screen._ore_dispatch_touch_move_in(args)


def _pp_btn_up(screen, args):
    if _is_pp_btn(args):
        _log_event("btn_up")
    screen._ore_dispatch_touch_up(args)


def _pp_btn_cancel(screen, args):
    if _is_pp_btn(args):
        _log_event("btn_cancel")
    screen._ore_dispatch_touch_cancel(args)


def _ensure_pp_button_hooks(host):
    cls = host.__class__
    if getattr(cls, "_pp_btn_hook_version", None) is _PP_WRAP_VERSION:
        return
    cls._pp_btn_hover_in = _pp_btn_hover_in
    cls._pp_btn_hover_out = _pp_btn_hover_out
    cls._pp_btn_down = _pp_btn_down
    cls._pp_btn_move = _pp_btn_move
    cls._pp_btn_move_out = _pp_btn_move_out
    cls._pp_btn_move_in = _pp_btn_move_in
    cls._pp_btn_up = _pp_btn_up
    cls._pp_btn_cancel = _pp_btn_cancel
    cls._pp_btn_hook_version = _PP_WRAP_VERSION


def _bind_pp_btn_events(host, ctrl):
    btn = ctrl.asButton() if ctrl is not None else None
    if host is None or btn is None:
        return
    _ensure_pp_button_hooks(host)
    _PARITY["paths"]["pp_btn"] = ctrl.GetPath()
    btn.SetButtonTouchDownCallback(host._pp_btn_down)
    btn.SetButtonTouchMoveCallback(host._pp_btn_move)
    if hasattr(btn, "SetButtonTouchMoveOutCallback"):
        btn.SetButtonTouchMoveOutCallback(host._pp_btn_move_out)
    if hasattr(btn, "SetButtonTouchMoveInCallback"):
        btn.SetButtonTouchMoveInCallback(host._pp_btn_move_in)
    btn.SetButtonTouchUpCallback(host._pp_btn_up)
    if hasattr(btn, "SetButtonTouchCancelCallback"):
        btn.SetButtonTouchCancelCallback(host._pp_btn_cancel)
    if hasattr(btn, "AddHoverEventParams"):
        btn.AddHoverEventParams()
    if hasattr(btn, "SetButtonHoverInCallback"):
        btn.SetButtonHoverInCallback(host._pp_btn_hover_in)
    if hasattr(btn, "SetButtonHoverOutCallback"):
        btn.SetButtonHoverOutCallback(host._pp_btn_hover_out)


def _find_fiber_by_key(fiber, key_name):
    if fiber is None:
        return None
    if getattr(fiber, "key", None) == key_name:
        return fiber
    for ch in getattr(fiber, "child_fibers", None) or ():
        found = _find_fiber_by_key(ch, key_name)
        if found is not None:
            return found
    return None


def _find_descendant_primitive(fiber, cls_name):
    if fiber is None:
        return None
    comp = getattr(fiber, "comp_type", None)
    if comp is not None and comp.__class__.__name__ == cls_name and getattr(fiber, "native_path", None):
        return fiber
    for ch in getattr(fiber, "child_fibers", None) or ():
        found = _find_descendant_primitive(ch, cls_name)
        if found is not None:
            return found
    return None


def _read_control_rect(host, path):
    if host is None or not path:
        return None
    ctrl = host.GetBaseUIControl(path)
    if ctrl is None:
        return None
    pos = ctrl.GetGlobalPosition()
    sz = ctrl.GetSize()
    if not pos or not sz:
        return None
    return {
        "x": round(float(pos[0]), 2),
        "y": round(float(pos[1]), 2),
        "w": round(float(sz[0]), 2),
        "h": round(float(sz[1]), 2),
    }


def _read_ctrl_visible(host, path):
    if host is None or not path:
        return None
    ctrl = host.GetBaseUIControl(path)
    if ctrl is None or (not hasattr(ctrl, "GetVisible")):
        return None
    return bool(ctrl.GetVisible())


def _read_slider_diag(host, path):
    if host is None or not path:
        return None, None
    ctrl = host.GetBaseUIControl(path)
    if ctrl is None:
        return None, None
    sl = ctrl.asSlider()
    native_val = round(float(sl.GetSliderValue()), 4) if sl is not None else None
    bag = ctrl.GetPropertyBag() if hasattr(ctrl, "GetPropertyBag") else {}
    if not isinstance(bag, dict):
        bag = {}
    bag_val = bag.get("#slider_value")
    bag_steps = bag.get("#slider_steps")
    detail = {
        "path": path,
        "native_val": native_val,
        "bag_val": round(float(bag_val), 4) if bag_val is not None else None,
        "bag_steps": int(bag_steps) if bag_steps is not None else None,
    }
    rec = getattr(host, "_ore_slider_records", {}).get(path)
    if isinstance(rec, dict):
        detail["domain_val"] = round(float(rec.get("domain_value", 0.0)), 4)
        detail["vis_norm"] = round(float(rec.get("vis_norm", 0.0)), 4)
        detail["dragging"] = bool(rec.get("dragging", False))
        detail["hovered"] = bool(rec.get("hovered", False))
        detail["bar_hover_visible"] = _read_ctrl_visible(host, path + "/slider_bar_hover")
        detail["bar_default_visible"] = _read_ctrl_visible(host, path + "/slider_bar_default")
        detail["thumb_rect"] = _read_control_rect(host, path + "/ore_thumb_sensor")
    return native_val, detail


def _resolve_target_fibers(root_fiber):
    key_specs = (
        ("pp_panel", None),
        ("pp_img", None),
        ("pp_btn", "ButtonPrimitive"),
        ("pp_slider", "SliderPrimitive"),
        ("pp_step_slider", "SliderPrimitive"),
        ("pp_raw_slider", "SliderPrimitive"),
        ("pp_input", "InputPrimitive"),
        ("pp_scroll", "ScrollViewPrimitive"),
        ("pp_scroll_child_btn", "ButtonPrimitive"),
        ("pp_scroll_input", "InputPrimitive"),
        ("pp_modal_open", "ButtonPrimitive"),
        ("pp_under_modal_btn", "ButtonPrimitive"),
        ("pp_modal_cancel", "ButtonPrimitive"),
    )
    resolved = {}
    for key_name, prim_cls in key_specs:
        base = _find_fiber_by_key(root_fiber, key_name)
        target = _find_descendant_primitive(base, prim_cls) if prim_cls else base
        if target is not None and getattr(target, "native_path", None):
            resolved[key_name] = target
    return resolved


def _read_live_scroll_pos(host, scroll_fiber):
    ctrl = _PARITY.get("scroll_ctrl")
    if ctrl is None and host is not None and scroll_fiber is not None:
        ctrl = host.GetBaseUIControl(scroll_fiber.native_path)
    pos = pyreact.primitives.ScrollViewPrimitive.get_scroll_position(ctrl)
    return round(float(pos), 2) if pos is not None else 0.0


def _read_live_input_text(host, input_fiber, state_key="input_text"):
    if host is None or input_fiber is None:
        return _to_utf8(_PARITY["states"].get(state_key, ""))
    rec = getattr(host, "_ore_input_records", {}).get(input_fiber.native_path)
    if isinstance(rec, dict) and rec.get("editor") is not None:
        return _to_utf8(rec["editor"].value_utf8())
    ctrl = host.GetBaseUIControl(input_fiber.native_path)
    eb = ctrl.asTextEditBox() if ctrl is not None else None
    if eb is None:
        return _to_utf8(_PARITY["states"].get(state_key, ""))
    raw = eb.GetEditText()
    return _to_utf8(raw)


def _classify_guard_kind(guard_str):
    if not guard_str:
        return "empty"
    if u"\ufdd0" in guard_str:
        return "ufdd0"
    if u"\u200b" in guard_str:
        return "u200b"
    if len(guard_str) >= 64:
        return "space64"
    return "mobile_space"


def _read_display_text_alpha(host, disp_path):
    if host is None or not disp_path:
        return None
    bridge = getattr(host, "_bridge", None)
    sid = getattr(host, "_screen_id", None)
    if bridge is not None and sid is not None and hasattr(bridge, "get_alpha"):
        return round(float(bridge.get_alpha(sid, disp_path)), 4)
    # NetEase ModSDK BaseUIControl has SetAlpha() without GetAlpha(); LabelUIControl.GetTextColor()
    # returns TextComponent::color (1,1,1,1), not UIControl::mAlpha (0.0 from OreUI.json).
    return None


def _count_visible_field_glyphs(field_fiber):
    if field_fiber is None:
        return 0
    st = getattr(field_fiber, "primitive_state", None) or {}
    total = 0
    for pool_key in ("ore_px_pool", "ore_sm_pool"):
        for slot in st.get(pool_key) or ():
            if len(slot) >= 3 and slot[2]:
                total += 1
    return total


def _read_input_diag(host, input_fiber, focus_state_key="caret_visible_on_focus"):
    if host is None or input_fiber is None:
        return None
    path = input_fiber.native_path
    rec = getattr(host, "_ore_input_records", {}).get(path)
    if not isinstance(rec, dict):
        return None
    editor = rec.get("editor")
    recv_path = rec.get("recv_path") or (path + "/ore_native_receiver")
    recv_ctrl = host.GetBaseUIControl(recv_path)
    rpos = recv_ctrl.GetPosition() if recv_ctrl is not None else None
    rgpos = recv_ctrl.GetGlobalPosition() if recv_ctrl is not None else None
    eb = recv_ctrl.asTextEditBox() if recv_ctrl is not None else None
    raw_txt = eb.GetEditText() if (eb is not None and hasattr(eb, "GetEditText")) else ""
    caret_path = path + "/centering_panel/clipper_panel/caret"
    caret_ctrl = host.GetBaseUIControl(caret_path)
    cpos = caret_ctrl.GetPosition() if caret_ctrl is not None else None
    field_fiber = _find_descendant_primitive(input_fiber, "LabelPrimitive")
    field_path = field_fiber.native_path if field_fiber is not None else None
    disp_path = recv_path + "/centering_panel/clipper_panel/display_text"
    disp_ctrl = host.GetBaseUIControl(disp_path)
    guard_str = rec.get("guard_str") or u""
    caret_vis = _read_ctrl_visible(host, caret_path)
    if caret_vis:
        _PARITY["states"][focus_state_key] = True
    return {
        "path": path,
        "focused": bool(rec.get("focused", False)),
        "editor_text": _to_utf8(editor.value_utf8()) if editor is not None else "",
        "caret_index": int(editor.caret) if editor is not None else 0,
        "focused_border_visible": _read_ctrl_visible(host, path + "/focused"),
        "caret_visible": caret_vis,
        "caret_visible_on_focus": bool(_PARITY["states"].get(focus_state_key, False)),
        "caret_pos": [round(float(cpos[0]), 2), round(float(cpos[1]), 2)] if cpos else None,
        "caret_blink_lit": bool(rec.get("blink_lit", False)),
        "field_text_path": field_path,
        "field_text_visible": _read_ctrl_visible(host, field_path),
        "field_text_glyph_count": _count_visible_field_glyphs(field_fiber),
        "receiver_path": recv_path,
        "receiver_visible": _read_ctrl_visible(host, recv_path),
        "receiver_pos": [round(float(rpos[0]), 2), round(float(rpos[1]), 2)] if rpos else None,
        "receiver_global_pos": [round(float(rgpos[0]), 2), round(float(rgpos[1]), 2)] if rgpos else None,
        "receiver_display_text_path": disp_path,
        "receiver_display_text_exists": bool(disp_ctrl is not None),
        "receiver_display_text_alpha": _read_display_text_alpha(host, disp_path),
        "guard_kind": _classify_guard_kind(guard_str),
        "guard_len": len(guard_str),
        "guard_buf_len": len(rec.get("guard_buf") or u""),
        "receiver_raw_bytes": len(_to_utf8(raw_txt)),
    }


def _read_hover_audit(host, targets):
    underlying = {}
    for b_key in ("pp_btn", "pp_modal_open", "pp_under_modal_btn", "pp_scroll_child_btn"):
        bf = targets.get(b_key)
        if bf is None:
            continue
        underlying[b_key] = bool(_read_ctrl_visible(host, bf.native_path + "/hover"))
    for s_key in ("pp_slider", "pp_step_slider", "pp_raw_slider"):
        sf = targets.get(s_key)
        if sf is None:
            continue
        vis = _read_ctrl_visible(host, sf.native_path + "/slider_bar_hover")
        underlying[s_key] = bool(vis) if vis is not None else False
    hovered_names = sorted(k for k, v in underlying.iteritems() if v)
    modal_cancel_f = targets.get("pp_modal_cancel")
    modal_cancel_hov = (
        bool(_read_ctrl_visible(host, modal_cancel_f.native_path + "/hover"))
        if modal_cancel_f is not None else False
    )
    return {
        "underlying": underlying,
        "underlying_hovered_controls": hovered_names,
        "underlying_hovered": len(hovered_names),
        "modal_cancel_hovered": modal_cancel_hov,
    }


def _read_btn_visual_diag(host, path):
    if host is None or not path:
        return None
    vis_states = []
    for st in ("default", "hover", "pressed"):
        sc = host.GetBaseUIControl(path + "/" + st)
        if sc is not None and sc.GetVisible():
            vis_states.append(st)
    content = host.GetBaseUIControl(path + "/content")
    cy = None
    if content is not None:
        pos = content.GetPosition()
        if pos and len(pos) >= 2:
            cy = round(float(pos[1]), 2)
    return {"visible_states": vis_states, "content_y": cy}


def _read_screen_size():
    game = clientApi.GetEngineCompFactory().CreateGame(clientApi.GetLevelId())
    sz = game.GetScreenSize() if game is not None else None
    if sz:
        return [round(float(sz[0]), 2), round(float(sz[1]), 2)]
    return [640.0, 360.0]


def _collect_rects_and_sliders(host, targets):
    control_rects = {}
    node_ids = {}
    for name, fiber in targets.iteritems():
        rect = _read_control_rect(host, fiber.native_path)
        if rect is not None:
            control_rects[name] = rect
        if getattr(fiber, "native_name", None):
            node_ids[name] = str(fiber.native_name)
    inp_f = targets.get("pp_input")
    if inp_f is not None:
        sensor_rect = _read_control_rect(host, inp_f.native_path + "/ore_input_sensor")
        if sensor_rect is not None:
            control_rects["pp_input_sensor"] = sensor_rect
    sc_inp_f = targets.get("pp_scroll_input")
    if sc_inp_f is not None:
        sc_sensor_rect = _read_control_rect(host, sc_inp_f.native_path + "/ore_input_sensor")
        if sc_sensor_rect is not None:
            control_rects["pp_scroll_input_sensor"] = sc_sensor_rect
    native_slider_vals = {}
    slider_sync = {}
    for s_key in ("pp_slider", "pp_step_slider", "pp_raw_slider"):
        sf = targets.get(s_key)
        nval, detail = _read_slider_diag(host, sf.native_path if sf is not None else None)
        native_slider_vals[s_key] = nval
        if detail is not None:
            slider_sync[s_key] = detail
    return control_rects, node_ids, native_slider_vals, slider_sync


def get_parity_snapshot():
    """Return a JSON-serializable snapshot of all parity events, states, native sliders, and rects."""
    host = _get_active_host()
    root_fiber = host._root_fiber if host is not None else None
    targets = _resolve_target_fibers(root_fiber) if root_fiber is not None else {}
    control_rects, node_ids, native_slider_vals, slider_sync = _collect_rects_and_sliders(host, targets)
    inp_f = targets.get("pp_input")
    sc_inp_f = targets.get("pp_scroll_input")
    st = _PARITY["states"]
    return {
        "events": list(_PARITY["events"]),
        "states": {
            "btn_clicks": int(st["btn_clicks"]),
            "scroll_child_clicks": int(st["scroll_child_clicks"]),
            "slider_val": round(float(st["slider_val"]), 2),
            "step_val": round(float(st["step_val"]), 2),
            "raw_slider_val": round(float(st["raw_slider_val"]), 2),
            "input_text": _to_utf8(st["input_text"]),
            "native_input_text": _read_live_input_text(host, inp_f, "input_text"),
            "input_diag": _read_input_diag(host, inp_f, "caret_visible_on_focus"),
            "scroll_input_text": _to_utf8(st["scroll_input_text"]),
            "native_scroll_input_text": _read_live_input_text(host, sc_inp_f, "scroll_input_text"),
            "scroll_input_diag": _read_input_diag(host, sc_inp_f, "scroll_caret_visible_on_focus"),
            "scroll_input_focus_count": int(st["scroll_input_focus_count"]),
            "scroll_input_blur_count": int(st["scroll_input_blur_count"]),
            "scroll_input_submit_count": int(st["scroll_input_submit_count"]),
            "modal_open": bool(st["modal_open"]),
            "modal_open_clicks": int(st["modal_open_clicks"]),
            "modal_close_clicks": int(st["modal_close_clicks"]),
            "under_modal_clicks": int(st["under_modal_clicks"]),
            "hover_audit": _read_hover_audit(host, targets),
            "scroll_pos": _read_live_scroll_pos(host, targets.get("pp_scroll")),
            "btn_visual": _read_btn_visual_diag(host, _PARITY["paths"].get("pp_btn")),
            "native_slider_vals": native_slider_vals,
            "slider_sync": slider_sync,
            "control_rects": control_rects,
            "node_ids": node_ids,
            "screen_size": _read_screen_size(),
        },
    }


def _noop_hover(_hovered):
    return None


def _build_panel_and_btn(btn_ref, state_vals, handlers):
    return [
        pyreact.Panel(
            key="pp_panel",
            style=pyreact.Style(
                position=pyreact.Position.absolute,
                left=16.0, top=12.0, width=180.0, height=34.0, zIndex=2,
            ),
            children=[
                pyreact.Image(
                    color=palette_color("bg_surface"),
                    style=pyreact.Style(position=pyreact.Position.absolute, left=0, top=0, right=0, bottom=0),
                ),
                pyreact.Image(
                    key="pp_img",
                    src="textures/pyreact_ore/hbui/accessibility",
                    style=pyreact.Style(position=pyreact.Position.absolute, left=4.0, top=5.0, width=24.0, height=24.0),
                ),
                pyreact.Panel(
                    style=pyreact.Style(position=pyreact.Position.absolute, left=34.0, top=10.0, width=140.0, height=16.0),
                    children=OreText(content="6-Primitive Parity", variant="body", singleLine=True),
                ),
            ],
        ),
        NativeOrePressable(
            key="pp_btn",
            ref=btn_ref,
            skinPrefix="btn_primary",
            pressOffset=2.0,
            sound="random.click",
            onHoverChange=_noop_hover,
            onClick=handlers["btn_click"],
            style=pyreact.Style(position=pyreact.Position.absolute, left=16.0, top=54.0, width=180.0, height=24.0, zIndex=2),
            children=pyreact.Panel(
                style=pyreact.Style(
                    width="100%", height="100%", paddingBottom=2.0,
                    alignItems=pyreact.AlignItems.center, justifyContent=pyreact.JustifyContent.center,
                ),
                children=OreText(content="Button (%d)" % state_vals["btn_clicks"], variant="button", color=palette_color("white"), singleLine=True),
            ),
        ),
    ]


def _build_sliders(state_vals, handlers):
    return [
        pyreact.Panel(
            key="pp_slider",
            style=pyreact.Style(position=pyreact.Position.absolute, left=16.0, top=86.0, width=180.0, height=36.0, zIndex=2),
            children=OreSlider(
                title="ContSlider",
                value=state_vals["slider_val"],
                minValue=0.0, maxValue=100.0, step=0.0, showSteps=False,
                onChange=handlers["slider_change"],
                onChangeEnd=handlers["slider_end"],
            ),
        ),
        pyreact.Panel(
            key="pp_step_slider",
            style=pyreact.Style(position=pyreact.Position.absolute, left=16.0, top=128.0, width=180.0, height=36.0, zIndex=2),
            children=OreSlider(
                title="StepSlider",
                value=state_vals["step_val"],
                minValue=-2.0, maxValue=2.0, step=1.0, showSteps=True,
                onChange=handlers["step_change"],
                onChangeEnd=handlers["step_end"],
            ),
        ),
        pyreact.Slider(
            key="pp_raw_slider",
            steps=5,
            value=state_vals["raw_slider_val"],
            onChange=handlers["raw_slider_change"],
            style=pyreact.Style(position=pyreact.Position.absolute, left=16.0, top=172.0, width=180.0, height=16.0, zIndex=2),
        ),
    ]


def _build_scroll_children(state_vals, handlers):
    filler_rows = [
        pyreact.Panel(
            key="pp_scroll_row_%d" % idx,
            style=pyreact.Style(width="100%", height=26.0, flexShrink=0),
            children=pyreact.Image(
                color=palette_color("bg_surface"),
                style=pyreact.Style(width="100%", height="100%"),
            ),
        )
        for idx in range(6)
    ]
    child_btn = NativeOrePressable(
        key="pp_scroll_child_btn",
        skinPrefix="btn_secondary",
        pressOffset=2.0,
        sound="random.click",
        onClick=handlers["scroll_child_click"],
        style=pyreact.Style(width="100%", height=24.0, flexShrink=0),
        children=pyreact.Panel(
            style=pyreact.Style(
                width="100%", height="100%", paddingBottom=2.0,
                alignItems=pyreact.AlignItems.center, justifyContent=pyreact.JustifyContent.center,
            ),
            children=OreText(
                content="ScrollBtn (%d)" % state_vals["scroll_child_clicks"],
                variant="button", color=palette_color("text_dark"), singleLine=True,
            ),
        ),
    )
    scroll_input = pyreact.Panel(
        key="pp_scroll_input",
        style=pyreact.Style(width="100%", height=40.0, flexShrink=0),
        children=OreTextField(
            label="ScrollEdit",
            value=state_vals["scroll_input_text"],
            placeholder="Scroll text",
            onChange=handlers["scroll_input_change"],
            onFocus=handlers["scroll_input_focus"],
            onBlur=handlers["scroll_input_blur"],
            onSubmit=handlers["scroll_input_submit"],
        ),
    )
    return [child_btn, scroll_input] + filler_rows


def _build_right_column(scroll_ref, state_vals, handlers):
    return [
        pyreact.Panel(
            key="pp_input",
            style=pyreact.Style(position=pyreact.Position.absolute, left=212.0, top=12.0, width=188.0, height=40.0, zIndex=2),
            children=OreTextField(
                label="TextEdit",
                value=state_vals["input_text"],
                placeholder="Enter text",
                onChange=handlers["input_change"],
                onFocus=handlers["input_focus"],
                onBlur=handlers["input_blur"],
            ),
        ),
        pyreact.Panel(
            key="pp_scroll",
            style=pyreact.Style(position=pyreact.Position.absolute, left=212.0, top=60.0, width=188.0, height=128.0, zIndex=2),
            children=OreScrollView(
                scrollRef=scroll_ref,
                style=pyreact.Style(width=188.0, height=128.0),
                contentStyle=pyreact.Style(
                    width="100%", padding=4.0, gap=6.0,
                    flexDirection=pyreact.FlexDirection.column,
                ),
                children=_build_scroll_children(state_vals, handlers),
            ),
        ),
    ]


def _build_secondary_abs_btn(key, label, rect, on_click):
    left, top, width, height = rect
    return NativeOrePressable(
        key=key,
        skinPrefix="btn_secondary",
        pressOffset=2.0,
        sound="random.click",
        onHoverChange=_noop_hover,
        onClick=on_click,
        style=pyreact.Style(
            position=pyreact.Position.absolute,
            left=left, top=top, width=width, height=height, zIndex=2,
        ),
        children=pyreact.Panel(
            style=pyreact.Style(
                width="100%", height="100%", paddingBottom=2.0,
                alignItems=pyreact.AlignItems.center, justifyContent=pyreact.JustifyContent.center,
            ),
            children=OreText(
                content=label, variant="button", color=palette_color("text_dark"), singleLine=True,
            ),
        ),
    )


def _build_modal_controls(state_vals, handlers):
    return [
        _build_secondary_abs_btn(
            "pp_modal_open",
            "Open Modal (%d)" % state_vals["modal_open_clicks"],
            (16.0, 198.0, 180.0, 24.0),
            handlers["modal_open"],
        ),
        _build_secondary_abs_btn(
            "pp_under_modal_btn",
            "Under Modal (%d)" % state_vals["under_modal_clicks"],
            (212.0, 194.0, 188.0, 24.0),
            handlers["under_modal_click"],
        ),
        OreModal(
            open=state_vals["modal_open"],
            title="Parity Modal",
            onClose=handlers["modal_close"],
            inline=True,
            width=238.0,
            horizontalFooter=False,
            style=pyreact.Style(position=pyreact.Position.absolute, left=201.0, top=131.0),
            footer=[
                OreButton(
                    key="pp_modal_cancel",
                    label="取消",
                    role="secondary",
                    fullWidth=True,
                    onClick=handlers["modal_close"],
                ),
            ],
            children=OreText(content="Modal hover occlusion parity check", variant="body"),
        ),
    ]


def _make_counter_handler(state_key, event_name, setter):
    def _cb():
        nxt = int(_PARITY["states"][state_key]) + 1
        _PARITY["states"][state_key] = nxt
        _log_event(event_name, nxt)
        setter(nxt)
    return _cb


def _make_float_handler(state_key, event_name, setter=None):
    def _cb(val):
        num = round(float(val), 2)
        _PARITY["states"][state_key] = num
        _log_event(event_name, num)
        if setter is not None:
            setter(num)
    return _cb


def _make_modal_toggle_handler(is_open, click_key, event_name, setters):
    def _cb():
        nxt = int(_PARITY["states"][click_key]) + 1
        _PARITY["states"][click_key] = nxt
        _PARITY["states"]["modal_open"] = bool(is_open)
        _log_event(event_name, nxt)
        setters[click_key](nxt)
        setters["modal_open"](bool(is_open))
    return _cb


def _make_parity_handlers(setters):
    def _on_input_change(val):
        txt = _to_utf8(val)
        _PARITY["states"]["input_text"] = txt
        _log_event("input_change", txt)
        setters["input_text"](txt)

    def _on_input_focus():
        nxt = int(_PARITY["states"]["input_focus_count"]) + 1
        _PARITY["states"]["input_focus_count"] = nxt
        _PARITY["states"]["caret_visible_on_focus"] = True
        _log_event("input_focus", nxt)

    def _on_input_blur(val):
        nxt = int(_PARITY["states"]["input_blur_count"]) + 1
        _PARITY["states"]["input_blur_count"] = nxt
        _log_event("input_blur", _to_utf8(val))

    def _on_scroll_input_change(val):
        txt = _to_utf8(val)
        _PARITY["states"]["scroll_input_text"] = txt
        _log_event("scroll_input_change", txt)
        setters["scroll_input_text"](txt)

    def _on_scroll_input_focus():
        nxt = int(_PARITY["states"]["scroll_input_focus_count"]) + 1
        _PARITY["states"]["scroll_input_focus_count"] = nxt
        _PARITY["states"]["scroll_caret_visible_on_focus"] = True
        _log_event("scroll_input_focus", nxt)

    def _on_scroll_input_blur(val):
        nxt = int(_PARITY["states"]["scroll_input_blur_count"]) + 1
        _PARITY["states"]["scroll_input_blur_count"] = nxt
        _log_event("scroll_input_blur", _to_utf8(val))

    def _on_scroll_input_submit(val):
        nxt = int(_PARITY["states"]["scroll_input_submit_count"]) + 1
        _PARITY["states"]["scroll_input_submit_count"] = nxt
        _log_event("scroll_input_submit", _to_utf8(val))

    return {
        "btn_click": _make_counter_handler("btn_clicks", "btn_click", setters["btn_clicks"]),
        "slider_change": _make_float_handler("slider_val", "slider_change", setters["slider_val"]),
        "slider_end": _make_float_handler("slider_val", "slider_end", None),
        "step_change": _make_float_handler("step_val", "step_change", setters["step_val"]),
        "step_end": _make_float_handler("step_val", "step_end", None),
        "raw_slider_change": _make_float_handler("raw_slider_val", "raw_slider_change", setters["raw_val"]),
        "input_change": _on_input_change,
        "input_focus": _on_input_focus,
        "input_blur": _on_input_blur,
        "scroll_input_change": _on_scroll_input_change,
        "scroll_input_focus": _on_scroll_input_focus,
        "scroll_input_blur": _on_scroll_input_blur,
        "scroll_input_submit": _on_scroll_input_submit,
        "scroll_child_click": _make_counter_handler("scroll_child_clicks", "scroll_child_click", setters["scroll_clicks"]),
        "modal_open": _make_modal_toggle_handler(True, "modal_open_clicks", "modal_open", setters),
        "modal_close": _make_modal_toggle_handler(False, "modal_close_clicks", "modal_close", setters),
        "under_modal_click": _make_counter_handler("under_modal_clicks", "under_modal_click", setters["under_modal_clicks"]),
    }


def _use_board_states():
    btn_clicks, set_btn_clicks = pyreact.use_state(0)
    scroll_clicks, set_scroll_clicks = pyreact.use_state(0)
    slider_val, set_slider_val = pyreact.use_state(50.0)
    step_val, set_step_val = pyreact.use_state(0.0)
    raw_val, set_raw_val = pyreact.use_state(2.0)
    input_text, set_input_text = pyreact.use_state("")
    scroll_input_text, set_scroll_input_text = pyreact.use_state("InitText")
    modal_open, set_modal_open = pyreact.use_state(False)
    modal_open_clicks, set_modal_open_clicks = pyreact.use_state(0)
    modal_close_clicks, set_modal_close_clicks = pyreact.use_state(0)
    under_modal_clicks, set_under_modal_clicks = pyreact.use_state(0)
    vals = {
        "btn_clicks": btn_clicks, "scroll_child_clicks": scroll_clicks,
        "slider_val": slider_val, "step_val": step_val, "raw_slider_val": raw_val,
        "input_text": input_text, "scroll_input_text": scroll_input_text, "modal_open": modal_open,
        "modal_open_clicks": modal_open_clicks, "modal_close_clicks": modal_close_clicks,
        "under_modal_clicks": under_modal_clicks,
    }
    setters = {
        "btn_clicks": set_btn_clicks, "scroll_clicks": set_scroll_clicks,
        "slider_val": set_slider_val, "step_val": set_step_val, "raw_val": set_raw_val,
        "input_text": set_input_text, "scroll_input_text": set_scroll_input_text, "modal_open": set_modal_open,
        "modal_open_clicks": set_modal_open_clicks, "modal_close_clicks": set_modal_close_clicks,
        "under_modal_clicks": set_under_modal_clicks,
    }
    return vals, setters


@pyreact.Component
def PrimitiveParityBoard():
    """Fixed-geometry 640x360 board hosting all 6 native primitives + M2/M3/M4 parity."""
    state_vals, setters = _use_board_states()
    btn_ref = pyreact.use_ref(None)
    scroll_ref = pyreact.use_ref(None)
    init_ref = pyreact.use_ref(False)
    if not init_ref.current:
        init_ref.current = True
        _reset_parity_states()

    def _on_mount():
        _bind_pp_btn_events(_get_active_host(), btn_ref.current)
        _PARITY["scroll_ctrl"] = scroll_ref.current
        return None

    pyreact.use_effect(_on_mount, [])
    handlers = _make_parity_handlers(setters)
    children = [
        pyreact.Image(
            color=palette_color("bg_dark"),
            style=pyreact.Style(position=pyreact.Position.absolute, left=0, top=0, width="100%", height="100%", zIndex=1),
        ),
    ]
    children.extend(_build_panel_and_btn(btn_ref, state_vals, handlers))
    children.extend(_build_sliders(state_vals, handlers))
    children.extend(_build_right_column(scroll_ref, state_vals, handlers))
    children.extend(_build_modal_controls(state_vals, handlers))
    return pyreact.Panel(key="pp_root", style=pyreact.Style(width="100%", height="100%"), children=children)
