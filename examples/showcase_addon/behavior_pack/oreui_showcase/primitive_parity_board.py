# -*- coding: utf-8 -*-
# pylint: disable=unexpected-keyword-arg,E1123
"""Fixed-geometry 6-primitive parity showcase board for dual-engine testing (Python 2.7)."""

import mod.client.extraClientApi as clientApi
import pyreact

from oreui.components import OreScrollView, OreSlider, OreText, OreTextField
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


def _read_live_input_text(host, input_fiber):
    if host is None or input_fiber is None:
        return _to_utf8(_PARITY["states"].get("input_text", ""))
    ctrl = host.GetBaseUIControl(input_fiber.native_path)
    eb = ctrl.asTextEditBox() if ctrl is not None else None
    if eb is None:
        return _to_utf8(_PARITY["states"].get("input_text", ""))
    raw = eb.GetEditText()
    return _to_utf8(raw)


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


def get_parity_snapshot():
    """Return a JSON-serializable snapshot of all parity events, states, native sliders, and rects."""
    host = _get_active_host()
    root_fiber = host._root_fiber if host is not None else None
    targets = _resolve_target_fibers(root_fiber) if root_fiber is not None else {}

    control_rects = {}
    node_ids = {}
    for name, fiber in targets.iteritems():
        rect = _read_control_rect(host, fiber.native_path)
        if rect is not None:
            control_rects[name] = rect
        if getattr(fiber, "native_name", None):
            node_ids[name] = str(fiber.native_name)

    native_slider_vals = {}
    slider_sync = {}
    for s_key in ("pp_slider", "pp_step_slider", "pp_raw_slider"):
        sf = targets.get(s_key)
        nval, detail = _read_slider_diag(host, sf.native_path if sf is not None else None)
        native_slider_vals[s_key] = nval
        if detail is not None:
            slider_sync[s_key] = detail

    scroll_pos = _read_live_scroll_pos(host, targets.get("pp_scroll"))
    live_input = _read_live_input_text(host, targets.get("pp_input"))
    btn_visual = _read_btn_visual_diag(host, _PARITY["paths"].get("pp_btn"))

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
            "native_input_text": live_input,
            "scroll_pos": scroll_pos,
            "btn_visual": btn_visual,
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
        for idx in range(8)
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
    return [child_btn] + filler_rows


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


def _make_parity_handlers(setters):
    def _on_btn_click():
        nxt = int(_PARITY["states"]["btn_clicks"]) + 1
        _PARITY["states"]["btn_clicks"] = nxt
        _log_event("btn_click", nxt)
        setters["btn_clicks"](nxt)

    def _on_slider_change(val):
        num = round(float(val), 2)
        _PARITY["states"]["slider_val"] = num
        _log_event("slider_change", num)
        setters["slider_val"](num)

    def _on_slider_end(val):
        num = round(float(val), 2)
        _PARITY["states"]["slider_val"] = num
        _log_event("slider_end", num)

    def _on_step_change(val):
        num = round(float(val), 2)
        _PARITY["states"]["step_val"] = num
        _log_event("step_change", num)
        setters["step_val"](num)

    def _on_step_end(val):
        num = round(float(val), 2)
        _PARITY["states"]["step_val"] = num
        _log_event("step_end", num)

    def _on_raw_change(val):
        num = round(float(val), 2)
        _PARITY["states"]["raw_slider_val"] = num
        _log_event("raw_slider_change", num)
        setters["raw_val"](num)

    def _on_input_change(val):
        txt = _to_utf8(val)
        _PARITY["states"]["input_text"] = txt
        _log_event("input_change", txt)
        setters["input_text"](txt)

    def _on_scroll_child_click():
        nxt = int(_PARITY["states"]["scroll_child_clicks"]) + 1
        _PARITY["states"]["scroll_child_clicks"] = nxt
        _log_event("scroll_child_click", nxt)
        setters["scroll_clicks"](nxt)

    return {
        "btn_click": _on_btn_click,
        "slider_change": _on_slider_change,
        "slider_end": _on_slider_end,
        "step_change": _on_step_change,
        "step_end": _on_step_end,
        "raw_slider_change": _on_raw_change,
        "input_change": _on_input_change,
        "scroll_child_click": _on_scroll_child_click,
    }


@pyreact.Component
def PrimitiveParityBoard():
    """Fixed-geometry 640x360 board hosting all 6 native primitives for dual-engine parity."""
    btn_clicks, set_btn_clicks = pyreact.use_state(0)
    scroll_clicks, set_scroll_clicks = pyreact.use_state(0)
    slider_val, set_slider_val = pyreact.use_state(50.0)
    step_val, set_step_val = pyreact.use_state(0.0)
    raw_val, set_raw_val = pyreact.use_state(2.0)
    input_text, set_input_text = pyreact.use_state("")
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

    state_vals = {
        "btn_clicks": btn_clicks,
        "scroll_child_clicks": scroll_clicks,
        "slider_val": slider_val,
        "step_val": step_val,
        "raw_slider_val": raw_val,
        "input_text": input_text,
    }
    handlers = _make_parity_handlers({
        "btn_clicks": set_btn_clicks,
        "scroll_clicks": set_scroll_clicks,
        "slider_val": set_slider_val,
        "step_val": set_step_val,
        "raw_val": set_raw_val,
        "input_text": set_input_text,
    })
    children = [
        pyreact.Image(
            color=palette_color("bg_dark"),
            style=pyreact.Style(position=pyreact.Position.absolute, left=0, top=0, width="100%", height="100%", zIndex=1),
        ),
    ]
    children.extend(_build_panel_and_btn(btn_ref, state_vals, handlers))
    children.extend(_build_sliders(state_vals, handlers))
    children.extend(_build_right_column(scroll_ref, state_vals, handlers))

    return pyreact.Panel(
        key="pp_root",
        style=pyreact.Style(width="100%", height="100%"),
        children=children,
    )
