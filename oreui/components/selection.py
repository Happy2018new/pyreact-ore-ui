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
from ..core._skins import apply_skin_to_image_control, skin_image
from ..core.metrics import get_gui_scale
from ..core.pyreact_bridge import get_pyreact
from ..core.theme import palette_color
from ..tokens.spacing import LAYERS, LAYOUT
from ._utils import merge_style, to_text_str
from .button import inline_label_width
from .typography import OreCaption, OreLabel, OreText

pr = get_pyreact()


def _toggle_cb(checked, on_change):
    if callable(on_change):
        on_change(not bool(checked))


@pr.Component
def OreSwitch(checked=False, onChange=None, disabled=False, style=None, **options):
    """Exact `30x16` Bedrock 1.26.71 Ore UI switch with protruding `16x16` 3D thumb."""
    is_on = bool(checked)
    is_dis = bool(disabled)
    hardcore = bool(options.get("hardcore", False))
    vstate = options.get("visualState", None)
    thumb_ref = pr.use_ref(None)
    rest_thumb_ref = pr.use_ref(None)
    hover_press_ref = pr.use_ref([False, False])
    last_kf_ref = pr.use_ref(None)
    stops = SWITCH_ON_KEYFRAMES if is_on else SWITCH_OFF_KEYFRAMES

    def _sync_rest_thumb():
        ctrl = rest_thumb_ref.current
        if ctrl is None or is_dis or vstate is not None:
            return
        hov, prs = hover_press_ref.current
        apply_skin_to_image_control(ctrl, "thumb_hover" if (hov or prs) else "thumb_default")
        mark_native_dirty()

    def _on_hover_chg(hovered):
        hover_press_ref.current[0] = bool(hovered)
        _sync_rest_thumb()

    def _on_press_in():
        hover_press_ref.current[1] = True
        _sync_rest_thumb()

    def _on_press_out():
        hover_press_ref.current[1] = False
        _sync_rest_thumb()

    def _apply_switch_frame(frac):
        ctrl = thumb_ref.current
        if ctrl is None:
            return
        _, x_val, w_val = step_start_keyframes(frac, stops)
        pair = (x_val, w_val)
        if last_kf_ref.current != pair:
            last_kf_ref.current = pair
            ctrl.SetPosition((float(x_val), 0.0))
            ctrl.SetSize((float(w_val), float(LAYOUT["switch_thumb"])))
            mark_native_dirty()

    anim_active, anim_frac = use_keyframe_timeline(
        is_on, SWITCH_DURATION_MS, enabled=(not is_dis and vstate is None),
        on_frame=_apply_switch_frame, rerender_on_end=True,
    )

    if anim_active:
        prefix = "hardcore_switch_track" if hardcore else "switch_track"
        _, kf_x, kf_w = step_start_keyframes(anim_frac, stops)
        last_kf_ref.current = (kf_x, kf_w)
        anim_children = skin_image(
            "thumb_default",
            key="sw_anim_thumb",
            ref=thumb_ref,
            style=pr.Style(
                position=pr.Position.absolute,
                left=kf_x,
                top=0.0,
                width=kf_w,
                height=LAYOUT["switch_thumb"],
                zIndex=LAYERS["top_shadow"] + 1,
            ),
        )
    else:
        last_kf_ref.current = None
        base = "hardcore_switch" if hardcore else "switch"
        prefix = "%s_%s" % (base, "on" if is_on else "off")
        scale = max(2, min(4, int(round(get_gui_scale()))))
        if hardcore or (is_on and scale == 4):
            prefix += "_%dx" % scale
        if hardcore:
            anim_children = None
        else:
            if is_dis and vstate is None:
                rest_skin = "thumb_disabled"
            elif vstate in ("hover", "pressed"):
                rest_skin = "thumb_hover"
            elif vstate is None and (hover_press_ref.current[0] or hover_press_ref.current[1]):
                rest_skin = "thumb_hover"
            else:
                rest_skin = "thumb_default"
            anim_children = skin_image(
                rest_skin,
                key="sw_rest_thumb",
                ref=rest_thumb_ref,
                style=pr.Style(
                    position=pr.Position.absolute,
                    left=14.0 if is_on else 0.0,
                    top=0.0,
                    width=LAYOUT["switch_thumb"],
                    height=LAYOUT["switch_thumb"],
                    zIndex=LAYERS["top_shadow"] + 1,
                ),
            )

    if hardcore:
        snd = "ui.hardcore_disable" if is_on else "ui.hardcore_enable"
    elif "soundEffectPressed" in options:
        snd = options["soundEffectPressed"]
    else:
        snd = options.get("sound", "random.click")
    hover_snd = options.get("hoverSound", options.get("soundEffectHovered", None))

    return NativeOrePressable(
        skinPrefix=prefix,
        disabled=is_dis,
        visualState=vstate,
        pressOffset=0.0,
        sound=snd,
        hoverSound=hover_snd,
        onHoverChange=None if (hardcore or is_dis or vstate is not None) else _on_hover_chg,
        onPressIn=None if (hardcore or is_dis or vstate is not None) else _on_press_in,
        onPressOut=None if (hardcore or is_dis or vstate is not None) else _on_press_out,
        onClick=partial(_toggle_cb, is_on, onChange),
        style=merge_style(
            pr.Style(
                width=LAYOUT["switch_width"],
                height=LAYOUT["switch_height"],
                # The 14px track participates in flex layout. Its 16px thumb
                # protrudes above it and the whole painting stays clickable.
                marginTop=LAYOUT["switch_track_height"] - LAYOUT["switch_height"],
                left=LAYOUT["switch_track_left"],
                flexShrink=0,
            ),
            style,
        ),
        children=anim_children,
    )


@pr.Component
def HardcoreSwitch(checked=False, onChange=None, disabled=False, style=None, **options):
    """Bedrock HardcoreModeSwitch (`30x16` red track + 800ms crimson border pulse + hardcore audio)."""
    is_on = bool(checked)
    title = options.get("title", "")
    description = options.get("description", "")
    pulse_refs = pr.use_ref([None, None, None, None])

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
        enabled=(is_on and (not bool(disabled)) and options.get("visualState", None) is None),
        on_frame=_apply_pulse_frame,
        rerender_on_end=True,
    )

    sw = OreSwitch(
        checked=is_on,
        onChange=onChange,
        disabled=disabled,
        hardcore=True,
        visualState=options.get("visualState", None),
        style=None if (title or description) else style,
    )
    if not title and not description:
        if not pulse_active:
            return sw
        _, init_rgb = step_start_keyframes(pulse_frac, HARDCORE_BORDER_KEYFRAMES)
        pcol = pr.Color(init_rgb[0], init_rgb[1], init_rgb[2])
        def _bind_edge(idx, ctrl):
            pulse_refs.current[idx] = ctrl
        return pr.Panel(
            style=pr.Style(flexShrink=0),
            children=[
                sw,
                pr.Image(key="hc_pulse_t", ref=partial(_bind_edge, 0), color=pcol, style=pr.Style(position=pr.Position.absolute, left=-1.0, right=-1.0, top=-1.0, height=1.0, zIndex=6)),
                pr.Image(key="hc_pulse_b", ref=partial(_bind_edge, 1), color=pcol, style=pr.Style(position=pr.Position.absolute, left=-1.0, right=-1.0, bottom=-1.0, height=1.0, zIndex=6)),
                pr.Image(key="hc_pulse_l", ref=partial(_bind_edge, 2), color=pcol, style=pr.Style(position=pr.Position.absolute, left=-1.0, top=-1.0, bottom=-1.0, width=1.0, zIndex=6)),
                pr.Image(key="hc_pulse_r", ref=partial(_bind_edge, 3), color=pcol, style=pr.Style(position=pr.Position.absolute, right=-1.0, top=-1.0, bottom=-1.0, width=1.0, zIndex=6)),
            ],
        )

    copy_col = []
    if title:
        copy_col.append(OreLabel(content=title, disabled=disabled))
    if description:
        copy_col.append(OreCaption(content=description))

    pulse_edges = []
    if pulse_active:
        _, init_rgb = step_start_keyframes(pulse_frac, HARDCORE_BORDER_KEYFRAMES)
        pcol = pr.Color(init_rgb[0], init_rgb[1], init_rgb[2])
        def _bind_row_edge(idx, ctrl):
            pulse_refs.current[idx] = ctrl
        pulse_edges = [
            pr.Image(key="hc_pulse_t", ref=partial(_bind_row_edge, 0), color=pcol, style=pr.Style(position=pr.Position.absolute, left=0.0, right=0.0, top=0.0, height=1.0, zIndex=6)),
            pr.Image(key="hc_pulse_b", ref=partial(_bind_row_edge, 1), color=pcol, style=pr.Style(position=pr.Position.absolute, left=0.0, right=0.0, bottom=0.0, height=1.0, zIndex=6)),
        ]

    return pr.Panel(
        style=merge_style(
            pr.Style(
                width="100%",
                minHeight=LAYOUT["option_row_min_height"],
                paddingHorizontal=12.0,
                paddingVertical=6.0,
                flexDirection=pr.FlexDirection.row,
                alignItems=pr.AlignItems.center,
                justifyContent=pr.JustifyContent.space_between,
                gap=8.0,
            ),
            style,
        ),
        children=[
            pr.Panel(
                style=pr.Style(
                    flexGrow=1,
                    flexShrink=1,
                    flexDirection=pr.FlexDirection.row,
                    alignItems=pr.AlignItems.center,
                    gap=6.0,
                ),
                children=[
                    pr.Panel(
                        style=pr.Style(flexGrow=1, flexShrink=1, flexDirection=pr.FlexDirection.column),
                        children=copy_col,
                    ),
                ],
            ),
            sw,
        ] + pulse_edges,
    )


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
            disabled=is_dis, visualState=vstate, pressOffset=0.0, sound="random.click",
            onClick=partial(_select_cb, sel_cb), style=merge_style(pr.Style(flexShrink=0), style),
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
            sound=snd,
            hoverSound=hover_snd,
            onClick=partial(_select_cb, sel_cb),
            style=pr.Style(width=rad_sz, height=rad_sz, flexShrink=0),
        )
        return pr.Panel(style=style, children=box_btn) if style is not None else box_btn

    return NativeOrePressable(
        skinPrefix=prefix,
        indicatorSize=rad_sz,
        disabled=is_dis,
        visualState=vstate,
        pressOffset=0.0,
        sound=snd,
        hoverSound=hover_snd,
        onClick=partial(_select_cb, sel_cb),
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


def _build_segment_btn(idx, raw_opt, value, cfg):
    opt_val, opt_label, opt_dis = _normalize_choice_option(raw_opt)
    is_sel = value == opt_val
    is_dis = cfg["disabled"] or opt_dis
    base_h = cfg["height"]
    seg_h = max(16.0, base_h - 2.0) if is_sel else base_h
    lip = 0.0 if is_sel else 2.0
    ink = palette_color("bg_surface_elevated" if is_dis else ("white" if is_sel else "text_dark"))
    vstate = raw_opt.get("visualState", cfg["vstate"]) if isinstance(raw_opt, dict) else cfg["vstate"]

    icon = raw_opt.get("icon") if isinstance(raw_opt, dict) else None
    label_width = inline_label_width(opt_label, "button") if icon else None
    label = OreText(content=opt_label, variant="button", color=ink, align=pr.TextAlignment.center,
                    singleLine=True, style=pr.Style(width=label_width, marginRight=1.0))
    if icon:
        half_pixel = 0.5 / get_gui_scale()
        label = pr.Panel(
            style=pr.Style(flexDirection=pr.FlexDirection.row, alignItems=pr.AlignItems.center, gap=4.0),
            children=[
                OreImage(src=icon, width=12.0, height=raw_opt.get("iconHeight", 12.0), color=ink,
                         style=pr.Style(left=half_pixel, top=half_pixel)),
                label,
            ],
        )
    face_children = [label]
    if is_sel:
        face_children.append(
            pr.Panel(
                style=pr.Style(
                    position=pr.Position.absolute,
                    left=0.0,
                    right=0.0,
                    bottom=1.0,
                    height=1.0,
                    alignItems=pr.AlignItems.center,
                ),
                children=pr.Image(color=ink, style=pr.Style(width=24.0, height=1.0)),
            )
        )

    return NativeOrePressable(
        key="seg_" + str(idx),
        skinPrefix="segment_selected" if is_sel else "segment",
        disabled=is_dis,
        visualState=vstate,
        pressOffset=lip,
        sound=None if is_sel else "random.click",
        onClick=None if is_sel else partial(_emit_choice, cfg["on_change"], opt_val),
        style=pr.Style(
            flexGrow=1, flexShrink=0, flexBasis=0, height=seg_h,
            marginTop=2.0 if is_sel else 0.0,
            marginLeft=-1.0,
            zIndex=2 if is_sel else 1,
        ),
        children=pr.Panel(
            style=pr.Style(
                width="100%", height="100%", paddingBottom=lip, paddingHorizontal=6.0,
                alignItems=pr.AlignItems.center, justifyContent=pr.JustifyContent.center,
            ),
            children=face_children,
        ),
    )


@pr.Component
def OreSegmentedControl(options=None, value=None, onChange=None, style=None, **extra):
    """Joined horizontal segmented toggle group (`30px` unselected / `28px` + `24x1` white bar selected)."""
    height = float(extra.get("height", 30.0))
    cfg = {
        "disabled": bool(extra.get("disabled", False)),
        "height": height,
        "on_change": onChange,
        "vstate": extra.get("visualState", None),
    }
    btns = [_build_segment_btn(idx, raw_opt, value, cfg) for idx, raw_opt in enumerate(options or ())]
    return NativeOreJoinedRow(
        style=merge_style(
            pr.Style(
                width="100%",
                height=height,
                flexDirection=pr.FlexDirection.row,
                alignItems=pr.AlignItems.flex_end,
                flexShrink=0,
            ),
            style,
        ),
        children=btns,
    )
