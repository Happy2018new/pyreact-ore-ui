# -*- coding: utf-8 -*-
# pylint: disable=unexpected-keyword-arg,E1123
"""Ore UI v2 Pre-Composited Selection components (30x16 Switch, Checkbox, Diamond Radio, Segmented).

Implements Section 3.2 of `docs/STEP7_EXECUTION_PLAN.md`:
  - `OreSwitch` & `HardcoreSwitch`: exact `30x16` logical px pre-composited skins with
    `16x16` protruding 3D thumb (`2px` above `30x14` track), `I` / `O` glyphs, and zero
    parent group-opacity bleed!
  - `OreCheckbox` (`12x12`) & `OreRadio` (`12x12` pixel-accurate **diamond** silhouette).
  - `OreSegmentedControl`: `NativeOreJoinedRow` with `-1px` shared border & `segment_*` skins.
"""

from functools import partial

from ..core._button import NativeOrePressable
from ..core._clip import NativeOreClipPanel
from ..core._image import OreImage
from ..core._joined import NativeOreJoinedRow
from ..core._motion import (
    HARDCORE_BORDER_KEYFRAMES,
    HARDCORE_PULSE_MS,
    SWITCH_DURATION_MS,
    SWITCH_OFF_KEYFRAMES,
    SWITCH_ON_KEYFRAMES,
    mark_native_dirty,
    step_start_keyframes,
    use_keyframe_timeline,
)
from ..core._skins import apply_skin_to_image_control, resolve_state_skins, skin_image
from ..core.input_mode import is_touch_mode
from ..core.metrics import get_gui_scale, get_viewport_size
from ..core.pyreact_bridge import get_pyreact
from ..core.sound import play_sound
from ..core.theme import palette_color
from ..tokens.spacing import BREAKPOINTS, LAYERS, LAYOUT, rem_to_px
from ..tokens.typography import get_typography_spec, layout_text
from ._utils import merge_style, split_container_style, to_text_str
from .button import inline_label_width
from .typography import OreCaption, OreLabel, OreText

pr = get_pyreact()
_DROPDOWN_CLS_REF = [None]
_SEG_FIT_CACHE = {}


_ROW_TRANSPARENT_SKINS = {
    "default": "transparent",
    "hover": "transparent",
    "pressed": "transparent",
    "disabled": "transparent",
}


def toggle_switch_cb(checked, on_change):
    if callable(on_change):
        on_change(not bool(checked))


_toggle_cb = toggle_switch_cb


def use_switch_row_bridge():
    """Return a stable mutable dict bridging row hover/press events to child OreSwitch."""
    ref = pr.use_ref(None)
    if ref.current is None:
        ref.current = {"set_hover": None, "set_press": None}
    return ref.current


def _bridge_hover(bridge, hovered):
    fn = bridge.get("set_hover") if bridge is not None else None
    if callable(fn):
        fn(bool(hovered))


def _bridge_press_in(bridge, hc_press_sound):
    if hc_press_sound:
        play_sound("ui.hardcore_toggle_press")
    fn = bridge.get("set_press") if bridge is not None else None
    if callable(fn):
        fn(True)


def _bridge_press_out(bridge):
    fn = bridge.get("set_press") if bridge is not None else None
    if callable(fn):
        fn(False)


def build_switch_row_backdrop(on_click, bridge, opts=None):
    """Create a full-row transparent backdrop button forwarding hover/press to OreSwitch."""
    cfg = opts if isinstance(opts, dict) else {}
    hc_press = bool(cfg.get("hc_press_sound", False))
    return NativeOrePressable(
        skins=_ROW_TRANSPARENT_SKINS,
        disabled=False,
        pressOffset=0.0,
        sound=cfg.get("sound", "random.click"),
        hoverSound=cfg.get("hover_sound", None),
        onHoverChange=partial(_bridge_hover, bridge) if bridge is not None else None,
        onPressIn=partial(_bridge_press_in, bridge, hc_press) if (bridge is not None or hc_press) else None,
        onPressOut=partial(_bridge_press_out, bridge) if bridge is not None else None,
        onClick=on_click,
        style=pr.Style(position=pr.Position.absolute, left=0, top=0, right=0, bottom=0, zIndex=1),
    )


def _apply_switch_track_skins(btn_ctrl, prefix_name, is_dis, vstate):
    if btn_ctrl is None or not hasattr(btn_ctrl, "GetChildByPath"):
        return
    skin_map = resolve_state_skins(prefix_name, None)
    for st_name in ("default", "hover", "pressed"):
        sc = btn_ctrl.GetChildByPath("/" + st_name)
        spec = skin_map["disabled"] if (is_dis and vstate is None) else skin_map[st_name]
        apply_skin_to_image_control(sc, spec)


def _effective_switch_hp(hover_press):
    return (bool(hover_press[0] or hover_press[2]), bool(hover_press[1] or hover_press[3]))


def _resolve_switch_rest_thumb_skin(st_cur, hover_press):
    if st_cur["is_dis"] and st_cur["vstate"] is None:
        return "thumb_disabled"
    if st_cur["vstate"] == "hover":
        return "thumb_hover"
    if st_cur["vstate"] == "pressed":
        return "thumb_pressed_touch" if is_touch_mode() else "thumb_hover"
    if st_cur["vstate"] is not None:
        return "thumb_default"
    eff_hov, eff_prs = _effective_switch_hp(hover_press)
    if eff_prs and is_touch_mode():
        return "thumb_pressed_touch"
    if eff_hov or eff_prs:
        return "thumb_hover"
    return "thumb_default"


def _apply_hc_row_default_skin(st_cur, refs):
    if (not st_cur["hardcore"]) or st_cur["hc_anim"] or st_cur["is_dis"] or st_cur["vstate"] is not None:
        return
    btn_ctrl = refs["btn"].current
    if btn_ctrl is None or not hasattr(btn_ctrl, "GetChildByPath"):
        return
    def_ctrl = btn_ctrl.GetChildByPath("/default")
    if def_ctrl is None:
        return
    hp = refs["hp"].current
    if is_touch_mode():
        if hp[3] and (not hp[1]):
            apply_skin_to_image_control(def_ctrl, "%s_pressed_touch" % st_cur["rest_prefix"])
            mark_native_dirty()
            return
        target = "default"
    elif hp[3] and (not hp[1]):
        target = "pressed"
    elif hp[2] and (not hp[0]):
        target = "hover"
    else:
        target = "default"
    skin_map = resolve_state_skins(st_cur["rest_prefix"], None)
    apply_skin_to_image_control(def_ctrl, skin_map[target])
    mark_native_dirty()


def _sync_switch_hover_press(st_cur, refs, idx, val):
    refs["hp"].current[idx] = bool(val)
    if st_cur["is_dis"] or st_cur["vstate"] is not None:
        return
    if st_cur["hardcore"] and (not st_cur["hc_anim"]):
        _apply_hc_row_default_skin(st_cur, refs)
        return
    ctrl = refs["thumb"].current
    if ctrl is None:
        return
    apply_skin_to_image_control(ctrl, _resolve_switch_rest_thumb_skin(st_cur, refs["hp"].current))
    mark_native_dirty()


def _on_hc_switch_press_in(st_cur, refs):
    if (not st_cur["is_on"]) and (not st_cur["is_dis"]) and st_cur["vstate"] is None:
        play_sound("ui.hardcore_toggle_press")
    _sync_switch_hover_press(st_cur, refs, 1, True)


def _use_row_bridge_binding(row_bridge, st_cur, refs):
    cb_ref = pr.use_ref(None)
    if cb_ref.current is None:
        cb_ref.current = (
            partial(_sync_switch_hover_press, st_cur, refs, 2),
            partial(_sync_switch_hover_press, st_cur, refs, 3),
        )
    set_hov, set_prs = cb_ref.current
    if isinstance(row_bridge, dict):
        row_bridge["set_hover"] = set_hov
        row_bridge["set_press"] = set_prs

    def _bind_effect():
        if isinstance(row_bridge, dict):
            row_bridge["set_hover"] = set_hov
            row_bridge["set_press"] = set_prs

        def _unsub():
            if not isinstance(row_bridge, dict):
                return
            if row_bridge.get("set_hover") is set_hov:
                row_bridge["set_hover"] = None
            if row_bridge.get("set_press") is set_prs:
                row_bridge["set_press"] = None

        return _unsub

    pr.use_effect(_bind_effect, (row_bridge,))


def _restore_non_hc_switch_resting(st_cur, refs):
    st_cur["animating"] = False
    refs["last_kf"].current = None
    ctrl = refs["thumb"].current
    if ctrl is not None:
        rest_x = 14.0 if st_cur["is_on"] else 0.0
        ctrl.SetPosition((rest_x, 0.0))
        ctrl.SetSize((float(LAYOUT["switch_thumb"]), float(LAYOUT["switch_thumb"])))
        apply_skin_to_image_control(ctrl, _resolve_switch_rest_thumb_skin(st_cur, refs["hp"].current))
    _apply_switch_track_skins(refs["btn"].current, st_cur["rest_prefix"], st_cur["is_dis"], st_cur["vstate"])
    mark_native_dirty()


def _build_switch_thumb_node(hardcore, anim_active, anim_frac, st_cur, refs):
    eff_skin = _resolve_switch_rest_thumb_skin(st_cur, refs["hp"].current)
    if hardcore:
        if not anim_active:
            refs["last_kf"].current = None
            return st_cur["rest_prefix"], None
        _, kf_x, kf_w = step_start_keyframes(anim_frac, st_cur["stops"])
        refs["last_kf"].current = (kf_x, kf_w)
        thumb = skin_image(
            eff_skin,
            key="sw_anim_thumb",
            ref=refs["thumb"],
            style=pr.Style(
                position=pr.Position.absolute, left=kf_x, top=0.0,
                width=kf_w, height=LAYOUT["switch_thumb"], zIndex=LAYERS["top_shadow"] + 1,
            ),
        )
        return "hardcore_switch_track", thumb

    thumb = skin_image(
        eff_skin,
        key="sw_anim_thumb",
        ref=refs["thumb"],
        style=pr.Style(
            position=pr.Position.absolute, left=0.0, top=0.0,
            width=LAYOUT["switch_thumb"], height=LAYOUT["switch_thumb"],
            transform=[pr.Translate(14.0 if st_cur["is_on"] else 0.0, 0.0)],
            zIndex=LAYERS["top_shadow"] + 1,
        ),
    )
    return st_cur["rest_prefix"], thumb


def resolve_switch_sound(hardcore, is_on, options):
    if hardcore:
        return "ui.hardcore_disable" if is_on else "ui.hardcore_enable"
    if "soundEffectPressed" in options:
        return options["soundEffectPressed"]
    return options.get("sound", "random.click")


_resolve_switch_sound = resolve_switch_sound


def _sync_non_hc_anim_start(st_cur, refs):
    st_cur["animating"] = True
    _, kf_x, kf_w = step_start_keyframes(0.0, st_cur["stops"])
    refs["last_kf"].current = (kf_x, kf_w)
    _apply_switch_track_skins(refs["btn"].current, "switch_track", st_cur["is_dis"], st_cur["vstate"])
    ctrl = refs["thumb"].current
    if ctrl is not None:
        apply_skin_to_image_control(ctrl, _resolve_switch_rest_thumb_skin(st_cur, refs["hp"].current))
        ctrl.SetPosition((float(kf_x), 0.0))
        ctrl.SetSize((float(kf_w), float(LAYOUT["switch_thumb"])))
    mark_native_dirty()


def _sync_switch_post_commit(st_cur, refs, anim_active):
    if st_cur["hardcore"]:
        if (not anim_active) and (not st_cur["is_dis"]) and st_cur["vstate"] is None:
            hp = refs["hp"].current
            if hp[2] or hp[3]:
                _apply_hc_row_default_skin(st_cur, refs)
        return None
    if anim_active:
        _sync_non_hc_anim_start(st_cur, refs)
    elif st_cur["animating"]:
        _restore_non_hc_switch_resting(st_cur, refs)
    elif refs["thumb"].current is not None:
        apply_skin_to_image_control(refs["thumb"].current, _resolve_switch_rest_thumb_skin(st_cur, refs["hp"].current))
        mark_native_dirty()
    return None


def _apply_switch_anim_frame(st_cur, refs, frac):
    ctrl = refs["thumb"].current
    if ctrl is None:
        return
    if (not st_cur["hardcore"]) and float(frac) >= 1.0 - 1e-6:
        _restore_non_hc_switch_resting(st_cur, refs)
        return
    _, x_val, w_val = step_start_keyframes(frac, st_cur["stops"])
    pair = (x_val, w_val)
    if refs["last_kf"].current != pair:
        refs["last_kf"].current = pair
        ctrl.SetPosition((float(x_val), 0.0))
        ctrl.SetSize((float(w_val), float(LAYOUT["switch_thumb"])))
        mark_native_dirty()


@pr.Component
def OreSwitch(checked=False, onChange=None, disabled=False, style=None, **options):
    """Exact `30x16` Bedrock 1.26.71 Ore UI switch with protruding `16x16` 3D thumb."""
    is_on, is_dis = bool(checked), bool(disabled)
    hardcore = bool(options.get("hardcore", False))
    vstate = options.get("visualState", None)
    refs = {
        "btn": pr.use_ref(None), "thumb": pr.use_ref(None),
        "hp": pr.use_ref([False, False, False, False]), "last_kf": pr.use_ref(None),
    }
    if is_dis or vstate is not None:
        refs["hp"].current[:] = [False, False, False, False]
    scale = max(2, min(4, int(round(get_gui_scale()))))
    rest_prefix = "%s_%s" % ("hardcore_switch" if hardcore else "switch", "on" if is_on else "off")
    if hardcore or (is_on and scale == 4):
        rest_prefix += "_%dx" % scale

    state_ref = pr.use_ref(None)
    if state_ref.current is None:
        state_ref.current = {"animating": False}
    st_cur = state_ref.current
    st_cur.update({
        "is_on": is_on, "is_dis": is_dis, "vstate": vstate, "hardcore": hardcore,
        "hc_anim": False, "rest_prefix": rest_prefix,
        "stops": SWITCH_ON_KEYFRAMES if is_on else SWITCH_OFF_KEYFRAMES,
    })
    _use_row_bridge_binding(options.get("rowHoverBridge", None), st_cur, refs)
    anim_active, anim_frac = use_keyframe_timeline(
        is_on, SWITCH_DURATION_MS, enabled=(not is_dis and vstate is None),
        on_frame=partial(_apply_switch_anim_frame, st_cur, refs), rerender_on_end=hardcore,
    )
    st_cur["hc_anim"] = bool(hardcore and anim_active)
    pr.use_effect(partial(_sync_switch_post_commit, st_cur, refs, anim_active), (is_on, anim_active, is_dis, vstate, rest_prefix))
    prefix, anim_children = _build_switch_thumb_node(hardcore, anim_active, anim_frac, st_cur, refs)
    active_inter = (not is_dis) and (vstate is None)
    on_press_in = (
        (partial(_on_hc_switch_press_in, st_cur, refs) if hardcore else partial(_sync_switch_hover_press, st_cur, refs, 1, True))
        if active_inter else None
    )
    sw_kwargs = {
        "ref": refs["btn"],
        "skinPrefix": prefix,
        "disabled": is_dis,
        "visualState": vstate,
        "pressOffset": 0.0,
        "sound": resolve_switch_sound(hardcore, is_on, options),
        "hoverSound": options.get("hoverSound", options.get("soundEffectHovered", None)),
        "onHoverChange": partial(_sync_switch_hover_press, st_cur, refs, 0) if active_inter else None,
        "onPressIn": on_press_in,
        "onPressOut": partial(_sync_switch_hover_press, st_cur, refs, 1, False) if active_inter else None,
        "onClick": partial(toggle_switch_cb, is_on, onChange),
        "style": merge_style(
            pr.Style(
                width=LAYOUT["switch_width"], height=LAYOUT["switch_height"],
                marginTop=LAYOUT["switch_track_height"] - LAYOUT["switch_height"],
                left=0.25 / get_gui_scale(), flexShrink=0,
            ),
            style,
        ),
        "children": anim_children,
    }
    if options.get("testId"):
        sw_kwargs["key"] = options["testId"]
    return NativeOrePressable(**sw_kwargs)


def _build_hardcore_pulse_edges(pulse_frac, pulse_refs, row_mode):
    _, init_rgb = step_start_keyframes(pulse_frac, HARDCORE_BORDER_KEYFRAMES)
    pcol = pr.Color(init_rgb[0], init_rgb[1], init_rgb[2])

    def _bind_edge(idx, ctrl):
        pulse_refs.current[idx] = ctrl

    if row_mode:
        return [
            pr.Image(key="hc_pulse_t", ref=partial(_bind_edge, 0), color=pcol, style=pr.Style(position=pr.Position.absolute, left=0.0, right=0.0, top=0.0, height=1.0, zIndex=6)),
            pr.Image(key="hc_pulse_b", ref=partial(_bind_edge, 1), color=pcol, style=pr.Style(position=pr.Position.absolute, left=0.0, right=0.0, bottom=0.0, height=1.0, zIndex=6)),
        ]
    return [
        pr.Image(key="hc_pulse_t", ref=partial(_bind_edge, 0), color=pcol, style=pr.Style(position=pr.Position.absolute, left=-1.0, right=-1.0, top=-1.0, height=1.0, zIndex=6)),
        pr.Image(key="hc_pulse_b", ref=partial(_bind_edge, 1), color=pcol, style=pr.Style(position=pr.Position.absolute, left=-1.0, right=-1.0, bottom=-1.0, height=1.0, zIndex=6)),
        pr.Image(key="hc_pulse_l", ref=partial(_bind_edge, 2), color=pcol, style=pr.Style(position=pr.Position.absolute, left=-1.0, top=-1.0, bottom=-1.0, width=1.0, zIndex=6)),
        pr.Image(key="hc_pulse_r", ref=partial(_bind_edge, 3), color=pcol, style=pr.Style(position=pr.Position.absolute, right=-1.0, top=-1.0, bottom=-1.0, width=1.0, zIndex=6)),
    ]


def _build_hardcore_row(sw, pulse_edges, row_cfg, style, options):
    copy_col = []
    if row_cfg["title"]:
        copy_col.append(OreLabel(content=row_cfg["title"], disabled=row_cfg["disabled"]))
    if row_cfg["description"]:
        copy_col.append(OreCaption(content=row_cfg["description"]))

    interactive = (not row_cfg["disabled"]) and (row_cfg["vstate"] is None)
    outer_style, inner_style = split_container_style(style)
    wrap_outer = interactive or bool(pulse_edges)
    base_style = pr.Style(
        width="100%", minHeight=LAYOUT["option_row_min_height"],
        paddingHorizontal=12.0, paddingVertical=6.0,
        flexDirection=pr.FlexDirection.row, alignItems=pr.AlignItems.center,
        justifyContent=pr.JustifyContent.space_between, gap=8.0,
        zIndex=2 if interactive else None,
    )
    copy_box = pr.Panel(
        style=pr.Style(flexGrow=1, flexShrink=1, flexDirection=pr.FlexDirection.row, alignItems=pr.AlignItems.center, gap=6.0),
        children=[pr.Panel(style=pr.Style(flexGrow=1, flexShrink=1, flexDirection=pr.FlexDirection.column), children=copy_col)],
    )
    row_panel = pr.Panel(style=merge_style(base_style, inner_style if wrap_outer else style), children=[copy_box, sw])
    if not wrap_outer:
        return row_panel

    layers = []
    if interactive:
        is_on = row_cfg["is_on"]
        layers.append(build_switch_row_backdrop(
            partial(toggle_switch_cb, is_on, row_cfg["on_change"]), row_cfg["bridge"],
            {
                "sound": resolve_switch_sound(True, is_on, options),
                "hover_sound": options.get("hoverSound", options.get("soundEffectHovered", None)),
                "hc_press_sound": not is_on,
            },
        ))
    layers.append(row_panel)
    if pulse_edges:
        layers.extend(pulse_edges)
    return pr.Panel(style=merge_style(pr.Style(width="100%", flexShrink=0), outer_style), children=layers)


@pr.Component
def HardcoreSwitch(checked=False, onChange=None, disabled=False, style=None, **options):
    """Bedrock HardcoreModeSwitch (`30x16` red track + 800ms crimson border pulse + hardcore audio)."""
    is_on = bool(checked)
    is_dis = bool(disabled)
    vstate = options.get("visualState", None)
    title = options.get("title", "")
    description = options.get("description", "")
    has_row = bool(title or description)
    pulse_refs = pr.use_ref([None, None, None, None])
    own_bridge = use_switch_row_bridge()
    row_bridge = options.get("rowHoverBridge", None) or (own_bridge if has_row else None)

    def _apply_pulse_frame(frac):
        _, rgb = step_start_keyframes(frac, HARDCORE_BORDER_KEYFRAMES)
        for ctrl in pulse_refs.current:
            if ctrl is not None and hasattr(ctrl, "asImage"):
                img = ctrl.asImage()
                if img is not None:
                    img.SetSpriteColor(rgb)
        mark_native_dirty()

    pulse_active, pulse_frac = use_keyframe_timeline(
        is_on,
        HARDCORE_PULSE_MS,
        enabled=(is_on and (not is_dis) and vstate is None),
        on_frame=_apply_pulse_frame,
        rerender_on_end=True,
    )

    sw = OreSwitch(
        checked=is_on,
        onChange=onChange,
        disabled=is_dis,
        hardcore=True,
        visualState=vstate,
        rowHoverBridge=row_bridge if ((not is_dis) and vstate is None) else None,
        hoverSound=options.get("hoverSound", options.get("soundEffectHovered", None)),
        style=pr.Style(left=LAYOUT["switch_track_left"]) if has_row else style,
    )
    if not has_row:
        if not pulse_active:
            return sw
        return pr.Panel(
            style=pr.Style(flexShrink=0),
            children=[sw] + _build_hardcore_pulse_edges(pulse_frac, pulse_refs, row_mode=False),
        )

    pulse_edges = _build_hardcore_pulse_edges(pulse_frac, pulse_refs, row_mode=True) if pulse_active else []
    row_cfg = {
        "title": title,
        "description": description,
        "is_on": is_on,
        "disabled": is_dis,
        "vstate": vstate,
        "on_change": onChange,
        "bridge": row_bridge,
    }
    return _build_hardcore_row(sw, pulse_edges, row_cfg, style, options)


@pr.Component
def OreCheckbox(checked=False, onChange=None, label=None, style=None, **options):
    """Bedrock `12x12` checkbox backed by pre-composited `checkbox_{on,off}_*` skins."""
    is_on = bool(checked)
    is_dis = bool(options.get("disabled", False))
    vstate = options.get("visualState", None)
    prefix = "checkbox_on" if is_on else "checkbox_off"

    box_sz = LAYOUT["checkbox_size"]
    snd = options.get("soundEffectPressed", options.get("sound", "random.click"))
    hover_snd = options.get("hoverSound", options.get("soundEffectHovered", None))
    if label is None or label == "":
        box_btn = NativeOrePressable(
            skinPrefix=prefix,
            disabled=is_dis,
            visualState=vstate,
            pressOffset=0.0,
            sound=snd,
            hoverSound=hover_snd,
            onClick=partial(_toggle_cb, is_on, onChange),
            style=pr.Style(width=box_sz, height=box_sz, flexShrink=0),
        )
        return pr.Panel(style=style, children=box_btn) if style is not None else box_btn

    # Use native indicatorSize so the entire labelled row receives pointer input
    # while /default, /hover, /pressed sprites animate natively on the leading checkbox slot.
    return NativeOrePressable(
        skinPrefix=prefix,
        indicatorSize=box_sz,
        disabled=is_dis,
        visualState=vstate,
        pressOffset=0.0,
        sound=snd,
        hoverSound=hover_snd,
        onClick=partial(_toggle_cb, is_on, onChange),
        style=merge_style(pr.Style(minHeight=box_sz, flexShrink=0), style),
        children=pr.Panel(
            style=pr.Style(
                minHeight=box_sz,
                paddingLeft=box_sz + 6.0,
                flexDirection=pr.FlexDirection.row,
                alignItems=pr.AlignItems.center,
            ),
            children=OreText(
                content=label,
                variant="row_title",
                color=palette_color("secondary_grey" if is_dis else "white"),
                singleLine=True,
            ),
        ),
    )


def _select_cb(on_select):
    if callable(on_select):
        on_select()


@pr.Component
def OreRadio(selected=False, onSelect=None, label=None, style=None, **options):
    """Bedrock `12x12` **diamond** radio indicator backed by `radio_{on,off}_*` skins."""
    is_sel = bool(selected or options.get("checked", False))
    sel_cb = onSelect if onSelect is not None else options.get("onChange", None)
    is_dis = bool(options.get("disabled", False))
    vstate = options.get("visualState", None)
    prefix = "radio_on" if is_sel else "radio_off"
    if label and options.get("settingsRow"):
        scale = max(2, min(4, int(round(get_gui_scale()))))
        return NativeOrePressable(
            skinPrefix="settings_%s_%dx" % (prefix, scale), indicatorSize=16.0,
            disabled=is_dis, visualState=vstate, pressOffset=0.0, sound=None if is_sel else "random.click",
            onClick=None if is_sel else partial(_select_cb, sel_cb), style=merge_style(pr.Style(flexShrink=0), style),
            children=pr.Panel(
                style=pr.Style(width="100%", height="100%", paddingLeft=18.0,
                               flexDirection=pr.FlexDirection.column, justifyContent=pr.JustifyContent.center),
                children=OreText(content=label, variant="row_title", singleLine=True,
                                 color=palette_color("secondary_grey" if is_dis else "white")),
            ),
        )

    rad_sz = LAYOUT["radio_size"]
    snd = options.get("soundEffectPressed", options.get("sound", "random.click"))
    hover_snd = options.get("hoverSound", options.get("soundEffectHovered", None))
    if label is None or label == "":
        box_btn = NativeOrePressable(
            skinPrefix=prefix,
            disabled=is_dis,
            visualState=vstate,
            pressOffset=0.0,
            sound=None if is_sel else snd,
            hoverSound=hover_snd,
            onClick=None if is_sel else partial(_select_cb, sel_cb),
            style=pr.Style(width=rad_sz, height=rad_sz, flexShrink=0),
        )
        return pr.Panel(style=style, children=box_btn) if style is not None else box_btn

    return NativeOrePressable(
        skinPrefix=prefix,
        indicatorSize=rad_sz,
        disabled=is_dis,
        visualState=vstate,
        pressOffset=0.0,
        sound=None if is_sel else snd,
        hoverSound=hover_snd,
        onClick=None if is_sel else partial(_select_cb, sel_cb),
        style=merge_style(pr.Style(minHeight=rad_sz, flexShrink=0), style),
        children=pr.Panel(
            style=pr.Style(
                minHeight=rad_sz,
                paddingLeft=rad_sz + 6.0,
                flexDirection=pr.FlexDirection.row,
                alignItems=pr.AlignItems.center,
            ),
            children=OreText(
                content=label,
                variant="row_title",
                color=palette_color("secondary_grey" if is_dis else "white"),
                singleLine=True,
            ),
        ),
    )


def _normalize_choice_option(opt):
    if isinstance(opt, dict):
        val = opt.get("value", opt.get("label"))
        lbl = opt.get("label", to_text_str(val))
        return (val, lbl, bool(opt.get("disabled", False)))
    if isinstance(opt, (list, tuple)) and len(opt) >= 2:
        return (opt[1], opt[0], False)
    return (opt, to_text_str(opt), False)


def _emit_choice(on_change, opt_value):
    if callable(on_change):
        on_change(opt_value)


@pr.Component
def OreRadioGroup(options=None, value=None, onChange=None, style=None, **extra):
    """Vertical group of diamond `OreRadio` items bound via `functools.partial`."""
    group_disabled = bool(extra.get("disabled", False))
    gap = float(extra.get("gap", 4.0))
    items = []
    for idx, raw_opt in enumerate(options or ()):
        opt_val, opt_label, opt_disabled = _normalize_choice_option(raw_opt)
        items.append(
            OreRadio(
                key="radio_" + str(idx),
                selected=(value == opt_val),
                onSelect=partial(_emit_choice, onChange, opt_val),
                label=opt_label,
                disabled=(group_disabled or opt_disabled),
            )
        )

    return pr.Panel(
        style=merge_style(
            pr.Style(
                flexDirection=pr.FlexDirection.column,
                alignItems=pr.AlignItems.flex_start,
                flexShrink=0,
                gap=gap,
            ),
            style,
        ),
        children=items,
    )


def _get_dropdown_component():
    cached = _DROPDOWN_CLS_REF[0]
    if cached is not None:
        return cached
    from .inputs import OreDropdown
    _DROPDOWN_CLS_REF[0] = OreDropdown
    return OreDropdown


def _utf8_char_len(text):
    txt = to_text_str(text)
    if isinstance(txt, bytes):
        return len(txt.decode("utf-8", "replace"))
    return len(txt)


def _default_choice_pane_width():
    vp_w = float(get_viewport_size()[0])
    return min(vp_w, BREAKPOINTS["desktop"]) * 0.6666666


def _estimate_control_width(pane_w):
    gutter = 0.0 if is_touch_mode() else 8.0
    return max(40.0, float(pane_w) - 24.0 - gutter)


def _measure_segmented_fit(raw_opts, ctrl_w):
    n_opts = len(raw_opts)
    if n_opts <= 0:
        return (False, 1, False)
    gscale = get_gui_scale()
    key_items = []
    for raw_opt in raw_opts:
        _val, opt_label, _dis = _normalize_choice_option(raw_opt)
        has_icon = isinstance(raw_opt, dict) and bool(raw_opt.get("icon"))
        key_items.append((to_text_str(opt_label), has_icon))
    cache_key = (tuple(key_items), round(float(ctrl_w), 1), round(float(gscale), 2))
    cached = _SEG_FIT_CACHE.get(cache_key)
    if cached is not None:
        return cached
    seg_w = float(ctrl_w) / float(n_opts)
    spec = get_typography_spec("button")
    needs_wrap = False
    max_lines = 1
    still_overflows = False
    for opt_label, has_icon in key_items:
        seg_inner_w = max(12.0, seg_w - 12.0 - (16.0 if has_icon else 0.0))
        if inline_label_width(opt_label, "button") > seg_inner_w + 0.5:
            needs_wrap = True
            _pieces, widths = layout_text(
                opt_label,
                spec["font_size"],
                width=seg_inner_w,
                spacing=spec["letter_spacing"],
                font_family=spec["font_family"],
                bold=spec["bold"],
                gui_scale=gscale,
                single_line=False,
            )
            n_lines = max(1, len(widths))
            max_lw = max(widths) if widths else 0.0
            if n_lines > max_lines:
                max_lines = n_lines
            if max_lw > seg_inner_w + 1.0:
                still_overflows = True
    res = (needs_wrap, max_lines, still_overflows)
    if len(_SEG_FIT_CACHE) > 256:
        _SEG_FIT_CACHE.clear()
    _SEG_FIT_CACHE[cache_key] = res
    return res


def _build_segment_label(raw_opt, opt_label, ink, wrapped):
    icon = raw_opt.get("icon") if isinstance(raw_opt, dict) else None
    if wrapped:
        lbl_style = pr.Style(flexGrow=1, flexShrink=1) if icon else pr.Style(width="100%", flexShrink=1)
        label = OreText(content=opt_label, variant="button", color=ink, align=pr.TextAlignment.center,
                        singleLine=False, style=lbl_style)
    else:
        label_width = inline_label_width(opt_label, "button") if icon else None
        label = OreText(content=opt_label, variant="button", color=ink, align=pr.TextAlignment.center,
                        singleLine=True, style=pr.Style(width=label_width, marginRight=1.0))
    if not icon:
        return label
    half_pixel = 0.5 / get_gui_scale()
    row_style = pr.Style(
        width="100%" if wrapped else None,
        flexDirection=pr.FlexDirection.row,
        alignItems=pr.AlignItems.center,
        justifyContent=pr.JustifyContent.center if wrapped else None,
        gap=4.0,
    )
    return pr.Panel(
        style=row_style,
        children=[
            OreImage(src=icon, width=12.0, height=raw_opt.get("iconHeight", 12.0), color=ink,
                     style=pr.Style(left=half_pixel, top=half_pixel, flexShrink=0)),
            label,
        ],
    )


def _build_segment_btn(idx, raw_opt, value, cfg):
    opt_val, opt_label, opt_dis = _normalize_choice_option(raw_opt)
    is_sel = value == opt_val
    is_dis = cfg["disabled"] or opt_dis
    base_h = cfg["height"]
    face_h = max(16.0, base_h - 2.0)
    lip = 0.0 if is_sel else 2.0
    ink = palette_color("bg_surface_elevated" if is_dis else ("white" if is_sel else "text_dark"))
    vstate = raw_opt.get("visualState", cfg["vstate"]) if isinstance(raw_opt, dict) else cfg["vstate"]
    face_children = [
        _build_segment_label(raw_opt, opt_label, ink, bool(cfg.get("wrapped", False))),
        pr.Panel(
            key="seg_ind",
            style=pr.Style(
                position=pr.Position.absolute, left=0.0, right=0.0, bottom=1.0, height=1.0,
                alignItems=pr.AlignItems.center, visible=is_sel,
            ),
            children=pr.Image(color=ink, style=pr.Style(width=24.0, height=1.0)),
        ),
    ]
    is_wrapped = bool(cfg.get("wrapped", False))
    face_box = NativeOreClipPanel if is_wrapped else pr.Panel
    return NativeOrePressable(
        key="seg_" + str(idx),
        skinPrefix="segment_selected" if is_sel else "segment",
        disabled=is_dis,
        visualState=vstate,
        pressOffset=lip,
        topInset=2.0 if is_sel else 0.0,
        sound=None if is_sel else "random.click",
        onClick=None if is_sel else partial(_emit_choice, cfg["on_change"], opt_val),
        style=pr.Style(
            flexGrow=1, flexShrink=0, flexBasis=0, height=base_h,
            marginLeft=-1.0, justifyContent=pr.JustifyContent.flex_start,
            zIndex=2 if is_sel else 1,
        ),
        children=face_box(
            style=pr.Style(
                width="100%", height=face_h, paddingHorizontal=6.0,
                alignItems=pr.AlignItems.center, justifyContent=pr.JustifyContent.center,
            ),
            children=face_children,
        ),
    )


@pr.Component
def OreSegmentedControl(options=None, value=None, onChange=None, style=None, **extra):
    """Joined horizontal segmented toggle group (`30px` unselected / `28px` + `24x1` white bar selected)."""
    base_height = float(extra.get("height", 30.0))
    raw_list = list(options or ())
    wrap_toggle = bool(extra.get("wrapToggleText", False))
    wrapped = False
    eff_height = base_height
    if wrap_toggle and raw_list:
        ctrl_w = extra.get("controlWidth", None)
        if ctrl_w is None:
            pw = extra.get("paneWidth", None)
            pane_w = float(pw) if pw is not None else _default_choice_pane_width()
            ctrl_w = _estimate_control_width(pane_w)
        needs_wrap, max_lines, _overflows = _measure_segmented_fit(raw_list, float(ctrl_w))
        if needs_wrap:
            wrapped = True
            line_h = float(get_typography_spec("button").get("line_height", 10.0))
            eff_height = max(base_height, 30.0 + float(max(1, max_lines) - 1) * line_h)

    cfg = {
        "disabled": bool(extra.get("disabled", False)),
        "height": eff_height,
        "on_change": onChange,
        "vstate": extra.get("visualState", None),
        "wrapped": wrapped,
    }
    btns = [_build_segment_btn(idx, raw_opt, value, cfg) for idx, raw_opt in enumerate(raw_list)]
    return NativeOreJoinedRow(
        style=merge_style(
            pr.Style(
                width="100%",
                height=eff_height,
                flexDirection=pr.FlexDirection.row,
                alignItems=pr.AlignItems.flex_end,
                flexShrink=0,
            ),
            style,
        ),
        children=btns,
    )


def _should_use_dropdown(raw_list, pane_w, eff_ctrl_w, wrap_toggle):
    n_opts = len(raw_list)
    max_chars = 0
    for raw_opt in raw_list:
        _val, opt_label, _dis = _normalize_choice_option(raw_opt)
        ch_len = _utf8_char_len(opt_label)
        if ch_len > max_chars:
            max_chars = ch_len
    # Official Bedrock 1.26.71 `que` (`index.js` @ 1609622) & `IK` (`index.js` @ 946680) rules:
    if (
        (n_opts > 5)
        or (max_chars > 40)
        or (pane_w < rem_to_px(70) and max_chars > 26)
        or (pane_w < rem_to_px(15 * n_opts))
    ):
        return True
    if n_opts > 0:
        needs_wrap, max_lines, still_overflows = _measure_segmented_fit(raw_list, eff_ctrl_w)
        if needs_wrap and ((not wrap_toggle) or max_lines > 2 or still_overflows):
            return True
    return False


@pr.Component
def OreResponsiveChoice(options=None, value=None, onChange=None, style=None, **extra):
    """Official Bedrock 1.26.71 `que + IK` responsive choice (`OreSegmentedControl` <-> `OreDropdown`).

    Accepts keyword props `title=""`, `disabled=False`, `paneWidth=None`, `wrapToggleText=True`.
    Switches to `OreDropdown(menuTitle=title)` when options exceed count/length/15rem-per-option
    or wrap budgets; otherwise renders `OreSegmentedControl` with clean auto-wrap and clipping.
    """
    raw_list = list(options or ())
    title = extra.get("title", "")
    disabled = bool(extra.get("disabled", False))
    pw = extra.get("paneWidth", None)
    wrap_toggle = bool(extra.get("wrapToggleText", True))
    pane_w = float(pw) if pw is not None else _default_choice_pane_width()
    ctrl_w = extra.get("controlWidth", None)
    eff_ctrl_w = float(ctrl_w) if ctrl_w is not None else _estimate_control_width(pane_w)

    if _should_use_dropdown(raw_list, pane_w, eff_ctrl_w, wrap_toggle):
        dd_cls = _get_dropdown_component()
        dd_extra = {}
        for k in ("visualState", "role", "placeholder", "defaultValue", "defaultOpen", "isOpen", "onOpenChange", "height"):
            if k in extra:
                dd_extra[k] = extra[k]
        menu_title = extra.get("menuTitle", title if title else None)
        return dd_cls(
            options=raw_list, value=value, onChange=onChange, disabled=disabled,
            menuTitle=menu_title, style=style, **dd_extra
        )

    seg_extra = {}
    for k in ("visualState", "height"):
        if k in extra:
            seg_extra[k] = extra[k]
    return OreSegmentedControl(
        options=raw_list, value=value, onChange=onChange, disabled=disabled,
        wrapToggleText=wrap_toggle, controlWidth=eff_ctrl_w, style=style, **seg_extra
    )
