# -*- coding: utf-8 -*-
# pylint: disable=unexpected-keyword-arg,E1123
"""Ore UI v2 Native-Backed Inputs (Slider, StepSlider, Portal Dropdown, TextField, TextArea, SearchBar).

Implements Sections 3.4.3, 3.4.4, 3.5.1 of `docs/STEP7_EXECUTION_PLAN.md`:
  - `OreSlider`: backed by `NativeOreSlider` (`6px` bar + `16x16` protruding 3D thumb +
    `[8, width-8]` inset travel & discrete ticks + drag lock).
  - `OreDropdown`: backed by `NativeOrePressable` (`btn_secondary` / `btn_neutral`, `h=24px`)
    and `OrePortal` (`LAYERS["dropdown"] = 500`) so expanded menus NEVER clip inside
    `ScrollView` and NEVER get pierced by `layer:100` scrollbars!
  - `OreTextField` / `OreSearchBar` / `OreTextArea`: backed by `NativeOreInput` /
    `NativeOreSearchInput` / `NativeOreMultilineInput` when editable, and isolated
    `NativeOreReadOnly*` (`PanelPrimitive`, zero `text_edit_box`) when disabled or readOnly!
"""

from functools import partial

from ..core._button import NativeOrePressable
from ..core._input import (
    NativeOreInput,
    NativeOreMultilineInput,
    NativeOreReadOnlyInput,
    NativeOreReadOnlyMultilineInput,
    NativeOreReadOnlySearchInput,
    NativeOreSearchInput,
)
from ..core._joined import NativeOreJoinedRow
from ..core._motion import use_horizontal_shake
from ..core._portal import (
    OrePortal,
    blur_focused_input,
    has_portal_host,
    measure_control_global_rect,
    pop_dropdown_dismiss,
    push_dropdown_dismiss,
    use_portal_host_ready,
)
from ..core._scroll import OreScrollContainer
from ..core._shield import OreTouchShield
from ..core._skins import skin_image
from ..core._slider import NativeOreSlider
from ..core._text import NativeOreFieldText, NativeOreText
from ..core.metrics import get_gui_scale, get_screen_size
from ..core.pyreact_bridge import get_pyreact
from ..core.sound import play_sound
from ..core.theme import palette_color, resolve_semantic_color, rgba_to_color
from ..tokens.assets_catalog import get_texture_path
from ..tokens.spacing import LAYERS, LAYOUT
from ..tokens.typography import OreFont
from ._utils import merge_style, split_container_style, to_text_str
from .button import CloseButton, OreButton
from .media import BevelBox, OreIcon, OreImage
from .selection import (
    OreSwitch,
    build_switch_row_backdrop,
    resolve_switch_sound,
    toggle_switch_cb,
    use_switch_row_bridge,
)
from .typography import OreCaption, OreLabel, OreText

pr = get_pyreact()

_DROPDOWN_SEQ = [0]
_SCRIM_SKINS = {
    "default": "transparent",
    "hover": "transparent",
    "pressed": "transparent",
    "disabled": "transparent",
}


def _clamp_slider_val(raw, min_v, max_v, step):
    clamped = max(min_v, min(max_v, float(raw)))
    if step and step > 0.0:
        clamped = max(min_v, min(max_v, min_v + round((clamped - min_v) / step) * step))
    return round(clamped, 4)


def _format_slider_text(val, options):
    explicit = options.get("valueText", options.get("valueLabel", None))
    if explicit is not None and explicit != "":
        return to_text_str(explicit)
    digits = options.get("fixedDigits", None)
    unit = to_text_str(options.get("unit", ""))
    if digits is not None:
        num_str = ("%." + str(int(digits)) + "f") % float(val)
    elif abs(val - round(val)) < 0.0005:
        num_str = str(int(round(val)))
    else:
        num_str = "%.2f" % float(val)
    return num_str + unit


def _on_slider_val(uncontrolled, set_internal, user_cb, next_v):
    if uncontrolled:
        set_internal(next_v)
    if callable(user_cb):
        user_cb(next_v)


def _build_slider_title_row(heading, show_val, cur_val, disabled, options):
    if not heading and not show_val:
        return None
    hdr_items = []
    if heading:
        hdr_items.append(OreLabel(content=heading, disabled=disabled))
    if show_val:
        hdr_items.append(
            OreText(
                content=_format_slider_text(cur_val, options),
                variant="row_title",
                color=palette_color("secondary_grey" if disabled else "white"),
                singleLine=True,
            )
        )
    return pr.Panel(
        style=pr.Style(
            width="100%",
            flexDirection=pr.FlexDirection.row,
            justifyContent=pr.JustifyContent.space_between,
            alignItems=pr.AlignItems.center,
            gap=4.0,
        ),
        children=hdr_items,
    )


@pr.Component
def OreSlider(value=None, minValue=0.0, maxValue=100.0, onChange=None, style=None, **options):
    """Bedrock 1.26.71 `NativeOreSlider` (`16px` thumb height, `6px` track, inset ticks)."""
    min_v = float(minValue)
    max_v = float(maxValue) if float(maxValue) > min_v else min_v + 1.0
    internal_v, set_internal_v = pr.use_state(float(options.get("defaultValue", min_v)))

    uncontrolled = value is None
    raw_val = internal_v if uncontrolled else float(value)
    step = float(options.get("step", 0.0) or 0.0)
    steps = options.get("steps", None)
    if steps is not None and int(steps) > 1 and step <= 0.0:
        step = (max_v - min_v) / float(int(steps) - 1)
    cur_val = _clamp_slider_val(raw_val, min_v, max_v, step)
    disabled = bool(options.get("disabled", False))

    heading = options.get("title", options.get("label", None))
    has_val = bool(heading or options.get("valueText") or options.get("valueLabel"))
    hdr = _build_slider_title_row(heading, bool(options.get("showValue", has_val)), cur_val, disabled, options)

    rows = [hdr] if hdr is not None else []
    if options.get("description", None):
        rows.append(OreCaption(content=options["description"]))
    if rows:
        rows.append(pr.Panel(style=pr.Style(height=4.0, flexShrink=0)))
    default_ticks = bool(steps is not None or (step > 0.0 and (max_v - min_v) / step <= 20.0))
    show_ticks = bool(options["showSteps"]) if "showSteps" in options else default_ticks
    rows.append(
        pr.Panel(
            style=pr.Style(
                width="100%",
                height=LAYOUT["slider_thumb_height"],
                flexShrink=0,
            ),
            children=NativeOreSlider(
                min=min_v, max=max_v, step=step, steps=steps, value=cur_val,
                disabled=disabled, showTicks=show_ticks,
                splitColumn=bool(options.get("splitColumn")),
                sound="random.click",
                onChange=partial(_on_slider_val, uncontrolled, set_internal_v, onChange),
                onChangeEnd=options.get("onChangeEnd", None),
                # JsonUI floors the thumb's interpolated left edge. Offset the
                # origin half a physical pixel to match CSS edge rounding.
                style=pr.Style(width="100%", height=LAYOUT["slider_thumb_height"], flexShrink=0,
                               left=0.5 / get_gui_scale()),
            ),
        )
    )

    return pr.Panel(
        style=merge_style(pr.Style(width="100%", flexDirection=pr.FlexDirection.column, flexShrink=0, gap=0.0), style),
        children=rows,
    )


def _normalize_step_opts(options):
    result = []
    for idx, item in enumerate(options or ()):
        if isinstance(item, dict):
            val = item.get("value", idx)
            result.append((val, to_text_str(item.get("label", val))))
        elif isinstance(item, (list, tuple)) and len(item) >= 2:
            result.append((item[1], to_text_str(item[0])))
        else:
            result.append((item, to_text_str(item)))
    return result


def _on_step_idx(norm_opts, uncontrolled, set_idx, on_change, raw_idx):
    if not norm_opts:
        return
    idx = max(0, min(len(norm_opts) - 1, int(round(raw_idx))))
    if uncontrolled:
        set_idx(idx)
    if callable(on_change):
        on_change(norm_opts[idx][0])


def _on_step_end(norm_opts, on_change_end, raw_idx):
    if not norm_opts or not callable(on_change_end):
        return
    idx = max(0, min(len(norm_opts) - 1, int(round(raw_idx))))
    on_change_end(norm_opts[idx][0])


@pr.Component
def OreStepSlider(options=None, value=None, onChange=None, style=None, **extra):
    """Discrete labeled step slider wrapping `OreSlider`."""
    norm_opts = _normalize_step_opts(options)
    internal_idx, set_internal_idx = pr.use_state(0)
    uncontrolled = value is None

    selected_idx = internal_idx
    if not uncontrolled:
        for idx, pair in enumerate(norm_opts):
            if pair[0] == value:
                selected_idx = idx
                break
        else:
            if isinstance(value, (int, long, float)):
                selected_idx = int(round(value))

    count = len(norm_opts)
    selected_idx = max(0, min(count - 1, selected_idx)) if count > 0 else 0
    cur_label = norm_opts[selected_idx][1] if count > 0 else ""
    on_end = extra.get("onChangeEnd", None)

    return OreSlider(
        value=float(selected_idx),
        minValue=0.0,
        maxValue=float(max(1, count - 1)),
        steps=max(2, count),
        showSteps=bool(extra.get("showSteps", True)),
        valueText=cur_label,
        showValue=extra.get("showValue", True),
        title=extra.get("title", extra.get("label", None)),
        description=extra.get("description", None),
        disabled=bool(extra.get("disabled", False)),
        onChange=partial(_on_step_idx, norm_opts, uncontrolled, set_internal_idx, onChange),
        onChangeEnd=partial(_on_step_end, norm_opts, on_end) if callable(on_end) else None,
        style=style,
    )


def _normalize_dropdown_opts(options):
    out = []
    for item in options or ():
        if isinstance(item, dict):
            val = item.get("value", item.get("label"))
            out.append({
                "value": val,
                "label": to_text_str(item.get("label", val)),
                "icon": item.get("icon", None),
                "disabled": bool(item.get("disabled", False)),
            })
        elif isinstance(item, (list, tuple)) and len(item) >= 2:
            out.append({"value": item[1], "label": to_text_str(item[0]), "icon": None, "disabled": False})
        else:
            out.append({"value": item, "label": to_text_str(item), "icon": None, "disabled": False})
    return out


def _select_dd_item(cfg, opt_val):
    if cfg["uncontrolled"]:
        cfg["set_val"](opt_val)
    cfg["close_fn"]()
    if callable(cfg["on_change"]):
        cfg["on_change"](opt_val)


def _build_dd_option_btn(idx, opt, is_sel, row_h, cfg):
    opt_dis = opt["disabled"]
    modal = cfg.get("menu_title") is not None
    ink = palette_color("text_dim" if opt_dis else "white")
    skin = "btn_primary" if is_sel else "btn_neutral"
    return NativeOrePressable(
        key="dd_opt_" + str(idx),
        skinPrefix="modal_option" if modal else skin,
        disabled=opt_dis,
        pressOffset=0.0,
        sound="random.click",
        onClick=partial(_select_dd_item, cfg, opt["value"]),
        style=pr.Style(width="100%", height=row_h, marginTop=-1.0 if idx > 0 and not modal else 0.0, flexShrink=0),
        children=pr.Panel(
            style=pr.Style(
                width="100%", height="100%",
                paddingLeft=9.0 if modal else 8.0,
                paddingRight=9.0 if modal else 8.0,
                paddingTop=1.0 if modal else 0.0,
                flexDirection=pr.FlexDirection.row, alignItems=pr.AlignItems.center,
                justifyContent=pr.JustifyContent.space_between, gap=4.0,
            ),
            children=[
                OreText(content=opt["label"], variant="button", color=ink, ellipsis=True,
                        style=pr.Style(flexGrow=1, flexShrink=1)),
                (
                    pr.Image(src=get_texture_path("hbui/checkmark_0_5x_icon-3a1f3dd3866716c7bc33ad20204c68ca"),
                             color=ink, style=pr.Style(width=8.0, height=6.0, top=0.6 / get_gui_scale(), flexShrink=0))
                    if modal else OreIcon(name="checkmarkIconMedium", size=10.0, color=ink)
                ) if is_sel else None,
            ],
        ),
    )


def build_modal_menu_header(title, on_close, closeTestId=None):
    """Shared TitleBar for dropdown menus and the cached simulation distance modal."""
    return pr.Panel(
        style=pr.Style(width="100%", height=24, flexShrink=0, justifyContent=pr.JustifyContent.center),
        children=[
            BevelBox(role="neutral", borderWidth=0, bevelProp="specular", style=pr.Style(
                position=pr.Position.absolute, left=0, top=0, right=0, bottom=0, zIndex=1,
            )),
            OreText(content=title, variant="row_title", align=pr.TextAlignment.center, singleLine=True,
                    style=pr.Style(width="100%", paddingHorizontal=24)),
            # The native state skins sit at the button's own layer. BevelBox
            # paints its fill and bevel at header-relative layers 2 and 3.
            CloseButton(light=False, size=20, testId=closeTestId, onClick=on_close, style=pr.Style(
                position=pr.Position.absolute, right=2, top=2, zIndex=4,
            )),
        ],
    )


def _build_modal_menu(norm_opts, selected_val, cfg):
    # index vK -> XU uses a centered ModalMenu, even inside a scrolled page.
    sw, sh = get_screen_size()
    width = min(238.0, sw)
    height = min(28.0 + 24.0 * len(norm_opts), sh)
    close = cfg["close_fn"]
    rows = [_build_dd_option_btn(i, opt, opt["value"] == selected_val, 24.0, cfg)
            for i, opt in enumerate(norm_opts)]
    rows.append(pr.Image(color=resolve_semantic_color("neutral60", "border", emphasis="dimmest"),
                         style=pr.Style(width="100%", height=1, flexShrink=0)))
    body = pr.Panel(style=pr.Style(width="100%", flexShrink=0), children=rows)
    if height < 28.0 + 24.0 * len(norm_opts):
        body = OreScrollContainer(style=pr.Style(height=max(0, height - 27)), children=body)
    return [
        pr.Image(color=resolve_semantic_color("neutral", "overlay"), style=pr.Style(
            position=pr.Position.absolute, left=0, top=0, right=0, bottom=0, zIndex=1,
        )),
        OreTouchShield(bounds=(0, 0, sw, sh), onPress=close, zIndex=2),
        pr.Panel(
            key="dd_modal",
            style=pr.Style(position=pr.Position.absolute, left=(sw - width) * 0.5, top=(sh - height) * 0.5,
                           width=width, height=height, zIndex=3),
            children=[
                pr.Image(color=palette_color("border_dark"), style=pr.Style(
                    position=pr.Position.absolute, left=0, top=0, right=0, bottom=0,
                )),
                pr.Panel(style=pr.Style(width="100%", height="100%", padding=1), children=[
                    build_modal_menu_header(cfg["menu_title"], close),
                    pr.Panel(style=pr.Style(height=1, flexShrink=0)),
                    body,
                ]),
            ],
        ),
    ]


def _build_portal_dd_menu(norm_opts, selected_val, rect, cfg):
    if cfg["menu_title"] is not None:
        return _build_modal_menu(norm_opts, selected_val, cfg)
    gx, gy, gw, gh = rect
    sw, sh = get_screen_size()
    row_h = 24.0
    content_h = len(norm_opts) * row_h + 2.0
    desired_h = min(150.0, max(row_h, content_h))
    menu_w = min(max(96.0, gw if gw > 0 else 140.0), max(1.0, sw - 8.0))
    if cfg.get("hosted", True):
        left_x = min(max(4.0, gx), max(4.0, sw - menu_w - 4.0))
        below_y = gy + gh + 1.0
        above_y = gy - 1.0
        below_h = max(0.0, sh - 4.0 - below_y)
        above_h = max(0.0, above_y - 4.0)
        if below_h >= desired_h:
            top_y, menu_h = below_y, desired_h
        elif above_h >= desired_h:
            top_y, menu_h = above_y - desired_h, desired_h
        elif below_h >= above_h:
            top_y, menu_h = below_y, min(desired_h, below_h)
        else:
            menu_h = min(desired_h, above_h)
            top_y = above_y - menu_h
    else:
        left_x = 0.0
        top_y = gh + 1.0
        menu_h = desired_h

    rows = [_build_dd_option_btn(idx, opt, opt["value"] == selected_val, row_h, cfg) for idx, opt in enumerate(norm_opts)]
    if content_h > menu_h:
        rows = OreScrollContainer(
            style=pr.Style(width="100%", height=max(0.0, menu_h - 2.0), flexShrink=0),
            children=pr.Panel(
                style=pr.Style(width="100%", height=len(norm_opts) * row_h, flexDirection=pr.FlexDirection.column),
                children=rows,
            ),
        )
    hosted = cfg.get("hosted", True)
    if hosted:
        scrim = NativeOrePressable(
            key="dd_scrim", skins=_SCRIM_SKINS, pressOffset=0.0, sound=None, onClick=cfg["close_fn"],
            style=pr.Style(position=pr.Position.absolute, left=0, top=0, width="100%", height="100%", zIndex=1),
        )
    else:
        # Unhosted inline fallback still renders a screen-sized transparent scrim offset to (0, 0)
        # so outside clicks always dismiss the menu even without a root OrePortalHost.
        scrim = NativeOrePressable(
            key="dd_scrim", skins=_SCRIM_SKINS, pressOffset=0.0, sound=None, onClick=cfg["close_fn"],
            style=pr.Style(position=pr.Position.absolute, left=-gx, top=-gy, width=sw, height=sh, zIndex=1),
        )
    menu_box = pr.Panel(
        key="dd_box",
        style=pr.Style(position=pr.Position.absolute, left=left_x, top=top_y, width=menu_w, height=menu_h,
                       flexDirection=pr.FlexDirection.column, zIndex=2),
        children=[
            skin_image("panel_elevated_dark", style=pr.Style(position=pr.Position.absolute, left=0, top=0, right=0, bottom=0)),
            pr.Panel(style=pr.Style(width="100%", height="100%", padding=1.0, flexDirection=pr.FlexDirection.column), children=rows),
        ],
    )
    return [scrim, menu_box]


def build_dropdown_trigger(display_text, on_toggle, trig_ref=None, disabled=False, **extra):
    """Shared face for inline dropdowns and modal pickers."""
    role = extra.get("role", "secondary")
    skin_prefix = "btn_neutral" if role == "neutral" else "btn_secondary"
    ink = palette_color("border_light" if disabled else ("white" if role == "neutral" else "text_dark"))
    lip = LAYOUT["button_bevel_bottom"]
    dd_h = float(extra.get("height", 25.0))
    scale_i = int(round(get_gui_scale()))
    pr_right = (9.0 - 1.0 / 3.0) if scale_i == 3 else 9.0
    chev_mt = (2.0 + 2.0 / 3.0) if scale_i == 3 else 2.0
    return NativeOrePressable(
        ref=trig_ref,
        skinPrefix=skin_prefix,
        disabled=disabled,
        visualState=extra.get("visualState"),
        pressOffset=lip,
        sound="random.click",
        onClick=on_toggle,
        style=pr.Style(width="100%", height=dd_h, flexShrink=0),
        children=pr.Panel(
            style=pr.Style(
                width="100%", height="100%", paddingLeft=8.0, paddingRight=pr_right, paddingBottom=lip,
                flexDirection=pr.FlexDirection.row, alignItems=pr.AlignItems.center,
                justifyContent=pr.JustifyContent.space_between, gap=4.0,
            ),
            children=[
                OreText(content=display_text, variant="button", color=ink, ellipsis=True, style=pr.Style(flexGrow=1, flexShrink=1)),
                OreIcon(name="ChevronDown", size=12.0, color=ink, style=pr.Style(marginTop=chev_mt)),
            ],
        ),
    )


@pr.Component
def OreDropdown(options=None, value=None, onChange=None, style=None, **extra):
    """Bedrock 1.26.71 3D Dropdown trigger (`h=24px`) + top-level `OrePortal` menu (`layer=500`)."""
    norm_opts = _normalize_dropdown_opts(options)
    internal_val, set_internal_val = pr.use_state(extra.get("defaultValue", None))
    internal_open, set_internal_open = pr.use_state(bool(extra.get("defaultOpen", False)))
    rect_state, set_rect_state = pr.use_state((0.0, 0.0, 140.0, LAYOUT["input_height"]))
    trig_ref = pr.use_ref(None)
    pid_ref = pr.use_ref(None)
    if pid_ref.current is None:
        _DROPDOWN_SEQ[0] += 1
        pid_ref.current = "dd_portal_%d" % _DROPDOWN_SEQ[0]

    uncontrolled = value is None
    selected_val = internal_val if uncontrolled else value
    disabled = bool(extra.get("disabled", False))
    ctrl_open = extra.get("isOpen", None)
    is_open = False if disabled else (internal_open if ctrl_open is None else bool(ctrl_open))
    on_open_change = extra.get("onOpenChange", None)
    host_ready = use_portal_host_ready()
    hosted = has_portal_host() or host_ready

    def _close_menu():
        set_internal_open(False)
        if callable(on_open_change):
            on_open_change(False)

    def _sync_esc():
        if is_open:
            return partial(pop_dropdown_dismiss, push_dropdown_dismiss(_close_menu))
        return None

    pr.use_effect(_sync_esc, (is_open,))

    def _sync_trigger_rect():
        if is_open and trig_ref.current is not None:
            measured = measure_control_global_rect(trig_ref.current)
            if measured != rect_state:
                set_rect_state(measured)

    pr.use_effect(_sync_trigger_rect, (is_open,))

    def _toggle_open():
        nxt = not is_open
        if nxt and trig_ref.current is not None:
            set_rect_state(measure_control_global_rect(trig_ref.current))
        set_internal_open(nxt)
        if callable(on_open_change):
            on_open_change(nxt)

    sel_opt = next((o for o in norm_opts if o["value"] == selected_val), None)
    disp = sel_opt["label"] if sel_opt is not None else to_text_str(extra.get("placeholder", "请选择..."))
    trigger = build_dropdown_trigger(disp, _toggle_open, trig_ref, **extra)
    p_children = _build_portal_dd_menu(
        norm_opts, selected_val, rect_state,
        {"uncontrolled": uncontrolled, "set_val": set_internal_val, "close_fn": _close_menu,
         "on_change": onChange, "hosted": hosted, "menu_title": extra.get("menuTitle")},
    ) if is_open else None
    portal_el = OrePortal(portalId=pid_ref.current, layer=LAYERS["dropdown"], children=p_children)
    return _wrap_field_chrome(pr.Panel(style=pr.Style(width="100%"), children=[trigger, portal_el]), disabled, extra, style)


def _coerce_field_str(raw_val):
    if raw_val is None:
        return ""
    if isinstance(raw_val, bytes):
        return raw_val.decode("utf-8", "replace")
    return to_text_str(raw_val)


def _on_text_change(uncontrolled, set_val, on_change, _max_len, new_val):
    txt = _coerce_field_str(new_val)
    if uncontrolled:
        set_val(txt)
    if callable(on_change):
        on_change(txt)


def _wrap_field_chrome(field_el, disabled, options, style, field_ref=None):
    label = options.get("label", options.get("title", None))
    error_text = options.get("errorText", None)
    helper_text = options.get("helperText", options.get("description", None))
    if not label and not error_text and not helper_text:
        return pr.Panel(ref=field_ref, style=merge_style(pr.Style(width="100%", flexShrink=0), style), children=field_el)

    rows = []
    if label:
        rows.append(OreLabel(content=label, required=bool(options.get("required", False)), disabled=disabled))
    rows.append(pr.Panel(ref=field_ref, style=pr.Style(width="100%", flexShrink=0), children=field_el) if field_ref is not None else field_el)
    if error_text:
        rows.append(OreCaption(content=error_text, color=palette_color("destructive_red")))
    if helper_text:
        rows.append(OreCaption(content=helper_text))
    return pr.Panel(
        style=merge_style(
            pr.Style(width="100%", flexDirection=pr.FlexDirection.column, flexShrink=0, gap=2.0),
            style,
        ),
        children=rows,
    )


def _on_field_reject(set_reject_seq, user_reject):
    set_reject_seq(lambda n: n + 1)
    if callable(user_reject):
        user_reject()


@pr.Component
def OreTextField(value=None, onChange=None, placeholder="", style=None, **options):
    """Bedrock `24px` recessed `NativeOreInput` / `NativeOreReadOnlyInput` (`0` focus bug)."""
    internal_val, set_internal_val = pr.use_state(to_text_str(options.get("defaultValue", "")))
    reject_seq, set_reject_seq = pr.use_state(0)
    uncontrolled = value is None
    cur_text = internal_val if uncontrolled else _coerce_field_str(value)
    disabled = bool(options.get("disabled", False))
    read_only = bool(options.get("readOnly", False))
    editable = (not disabled) and (not read_only)
    height = float(options.get("height", LAYOUT["input_height"]))
    shake_ref = pr.use_ref(None)
    shake_sig = (bool(options.get("errorText")), options.get("shakeTrigger", 0), reject_seq)
    use_horizontal_shake(
        shake_sig,
        shake_ref,
        enabled=bool(options.get("errorText") or options.get("shakeTrigger") or reject_seq),
    )

    has_text = bool(cur_text)
    ph_str = to_text_str(placeholder)
    display_str = cur_text if has_text else ph_str
    if not editable:
        # Verified on `edit_world_adv_4x_pc.png`: disabled/readonly seed text on `#b1b2b5` is `#58585a` (88, 88, 90)!
        ink_col = rgba_to_color((88.0 / 255.0, 88.0 / 255.0, 90.0 / 255.0, 1.0))
        field_el = NativeOreReadOnlyInput(
            style=pr.Style(width="100%", height=height, justifyContent=pr.JustifyContent.center),
            children=NativeOreText(
                content=display_str,
                color=ink_col,
                fontSize=8.0,
                lineHeight=14.0,
                letterSpacing=0.0,
                fontFamily=OreFont.pixel,
                singleLine=True,
                ellipsis=True,
                style=pr.Style(width="100%", height=14.0),
            ),
        )
    else:
        ink_col = palette_color("white" if has_text else "text_dim")
        field_el = NativeOreInput(
            value=cur_text,
            placeholder=ph_str,
            maxLength=options.get("maxLength", None),
            role=options.get("role", "neutral80"),
            fontSize=8.0,
            lineHeight=14.0,
            letterSpacing=0.0,
            fontFamily=OreFont.pixel,
            textColor=palette_color("white"),
            placeholderColor=palette_color("text_dim"),
            onChange=partial(
                _on_text_change, uncontrolled, set_internal_val, onChange, options.get("maxLength", None),
            ),
            onFocus=options.get("onFocus", None),
            onBlur=options.get("onBlur", None),
            onSubmit=options.get("onSubmit", None),
            onReject=partial(_on_field_reject, set_reject_seq, options.get("onReject", None)),
            style=pr.Style(width="100%", height=height, justifyContent=pr.JustifyContent.center),
            children=NativeOreFieldText(
                content=display_str,
                color=ink_col,
                fontSize=8.0,
                lineHeight=14.0,
                letterSpacing=0.0,
                fontFamily=OreFont.pixel,
                singleLine=True,
                ellipsis=True,
                style=pr.Style(width="100%", height=14.0),
            ),
        )

    return _wrap_field_chrome(field_el, disabled, options, style, field_ref=shake_ref)


@pr.Component
def OreTextArea(value=None, onChange=None, placeholder="", style=None, **options):
    """Multi-line `<textarea>` backed by `NativeOreMultilineInput` / `NativeOreReadOnlyMultilineInput`."""
    internal_val, set_internal_val = pr.use_state(to_text_str(options.get("defaultValue", "")))
    reject_seq, set_reject_seq = pr.use_state(0)
    uncontrolled = value is None
    cur_text = internal_val if uncontrolled else _coerce_field_str(value)
    disabled = bool(options.get("disabled", False))
    read_only = bool(options.get("readOnly", False))
    editable = (not disabled) and (not read_only)
    height = float(options.get("height", 56.0))
    shake_ref = pr.use_ref(None)
    shake_sig = (bool(options.get("errorText")), options.get("shakeTrigger", 0), reject_seq)
    use_horizontal_shake(
        shake_sig,
        shake_ref,
        enabled=bool(options.get("errorText") or options.get("shakeTrigger") or reject_seq),
    )

    has_text = bool(cur_text)
    ph_str = to_text_str(placeholder)
    display_str = cur_text if has_text else ph_str
    if not editable:
        field_el = NativeOreReadOnlyMultilineInput(
            style=pr.Style(width="100%", height=height, paddingTop=5.0),
            children=NativeOreText(
                content=display_str,
                color=palette_color("border_light"),
                fontSize=8.0,
                lineHeight=8.0,
                letterSpacing=0.0,
                fontFamily=OreFont.pixel,
                singleLine=False,
                style=pr.Style(width="100%"),
            ),
        )
    else:
        field_el = NativeOreMultilineInput(
            value=cur_text,
            placeholder=ph_str,
            maxLength=options.get("maxLength", None),
            role=options.get("role", "neutral80"),
            fontSize=8.0,
            lineHeight=8.0,
            letterSpacing=0.0,
            fontFamily=OreFont.pixel,
            textColor=palette_color("white"),
            placeholderColor=palette_color("text_dim"),
            onChange=partial(
                _on_text_change, uncontrolled, set_internal_val, onChange, options.get("maxLength", None),
            ),
            onFocus=options.get("onFocus", None),
            onBlur=options.get("onBlur", None),
            onSubmit=options.get("onSubmit", None),
            onReject=partial(_on_field_reject, set_reject_seq, options.get("onReject", None)),
            style=pr.Style(width="100%", height=height, paddingTop=5.0),
            children=NativeOreFieldText(
                content=display_str,
                color=palette_color("white" if has_text else "text_dim"),
                fontSize=8.0,
                lineHeight=8.0,
                letterSpacing=0.0,
                fontFamily=OreFont.pixel,
                singleLine=False,
                style=pr.Style(width="100%"),
            ),
        )

    return _wrap_field_chrome(field_el, disabled, options, style, field_ref=shake_ref)


@pr.Component
def OreTextFieldWithButton(value=None, onChange=None, buttonLabel="", onButtonClick=None, style=None, **options):
    """Joined `OreTextField` + action `OreButton` row (e.g. `World Seed + 复制种子`)."""
    disabled = bool(options.get("disabled", False))
    btn_disabled = disabled or bool(options.get("buttonDisabled", False))
    height = float(options.get("height", LAYOUT["input_height"]))
    gap = float(options.get("gap", 4.0))

    btn_w = options.get("buttonWidth", None)
    btn_style = pr.Style(
        height=height,
        width=float(btn_w) if btn_w is not None else None,
        minWidth=float(btn_w) if btn_w is not None else None,
        flexShrink=0,
    )
    row = NativeOreJoinedRow(
        style=pr.Style(
            width="100%",
            height=height,
            flexDirection=pr.FlexDirection.row,
            alignItems=pr.AlignItems.center,
            gap=gap,
        ),
        children=[
            OreTextField(
                value=value,
                defaultValue=options.get("defaultValue", ""),
                onChange=onChange,
                placeholder=options.get("placeholder", ""),
                disabled=disabled,
                readOnly=bool(options.get("readOnly", False)),
                maxLength=options.get("maxLength", None),
                height=height,
                style=pr.Style(flexGrow=1, flexShrink=1, flexBasis=0, width=None),
            ),
            OreButton(
                label=buttonLabel,
                onClick=onButtonClick,
                role=options.get("buttonRole", "secondary"),
                icon=options.get("buttonIcon", None),
                disabled=btn_disabled,
                style=btn_style,
            ),
        ],
    )
    wrap_opts = {
        "label": options.get("label", options.get("title", None)),
        "required": options.get("required", False),
        "helperText": options.get("helperText", options.get("description", None)),
    }
    return _wrap_field_chrome(row, disabled, wrap_opts, style)


def _clear_search(uncontrolled, set_val, set_focused, on_change, on_clear):
    set_focused(False)
    blur_focused_input()
    if uncontrolled:
        set_val("")
    if callable(on_change):
        on_change("")
    if callable(on_clear):
        on_clear()


def _on_search_focus(set_focused, user_cb):
    set_focused(True)
    if callable(user_cb):
        user_cb()


def _on_search_blur(set_focused, user_cb, val):
    set_focused(False)
    if callable(user_cb):
        user_cb(val)


def _build_search_input_prim(cur_text, ph_str, disabled, height, change_cb, cfg):
    display_str = cur_text if cur_text else ph_str
    pad_left = 23.0 if cfg.get("show_ph_icon") else 7.0
    pad_right = 19.0 if cfg.get("has_clear") else 7.0
    if disabled:
        return NativeOreReadOnlySearchInput(
            padLeft=pad_left,
            padRight=pad_right,
            style=pr.Style(flexGrow=1, flexShrink=1, height=height, justifyContent=pr.JustifyContent.center),
            children=NativeOreText(
                content=display_str, color=palette_color("border_light"),
                fontSize=8.0, lineHeight=14.0, letterSpacing=0.0, fontFamily=OreFont.pixel,
                singleLine=True, ellipsis=True, style=pr.Style(width="100%", height=14.0),
            ),
        )
    return NativeOreSearchInput(
        value=cur_text,
        placeholder=ph_str,
        maxLength=cfg.get("max_len"),
        role=cfg.get("role", "neutral80"),
        padLeft=pad_left,
        padRight=pad_right,
        fontSize=8.0,
        lineHeight=14.0,
        letterSpacing=0.0,
        fontFamily=OreFont.pixel,
        textColor=palette_color("white"),
        placeholderColor=palette_color("text_dim"),
        onChange=change_cb,
        onFocus=cfg.get("on_focus"),
        onBlur=cfg.get("on_blur"),
        onSubmit=cfg.get("on_submit"),
        onReject=cfg.get("on_reject"),
        style=pr.Style(flexGrow=1, flexShrink=1, height=height, justifyContent=pr.JustifyContent.center),
        children=NativeOreFieldText(
            content=display_str, color=palette_color("white" if cur_text else "text_dim"),
            fontSize=8.0, lineHeight=14.0, letterSpacing=0.0, fontFamily=OreFont.pixel,
            singleLine=True, ellipsis=True, style=pr.Style(width="100%", height=14.0),
        ),
    )


@pr.Component
def OreSearchBar(value=None, onChange=None, placeholder="搜索...", style=None, **options):
    """Bedrock `24px` recessed `NativeOreSearchInput` with optional magnifying glass & clear button."""
    internal_val, set_internal_val = pr.use_state(to_text_str(options.get("defaultValue", "")))
    is_focused, set_is_focused = pr.use_state(False)
    reject_seq, set_reject_seq = pr.use_state(0)
    uncontrolled = value is None
    cur_text = internal_val if uncontrolled else _coerce_field_str(value)
    disabled = bool(options.get("disabled", False))
    height = float(options.get("height", LAYOUT["input_height"]))
    ph_str = to_text_str(placeholder)
    show_icon = bool(options.get("showIcon", False))
    # Official Bedrock 1.26.71 `BaseTextField` (`vg`): placeholderIcon hides together with
    # placeholder whenever `value != ""` or actively editing (`is_focused`), restoring `padLeft=7`.
    show_ph_icon = show_icon and (not cur_text) and (not is_focused)
    has_clear = (not disabled) and bool(options.get("showClear", True)) and bool(cur_text)
    shake_ref = pr.use_ref(None)
    use_horizontal_shake(reject_seq, shake_ref, enabled=bool(reject_seq))

    max_len = options.get("maxLength", None)
    input_el = _build_search_input_prim(
        cur_text, ph_str, disabled, height,
        partial(_on_text_change, uncontrolled, set_internal_val, onChange, max_len),
        {
            "max_len": max_len,
            "role": options.get("role", "neutral80"),
            "show_ph_icon": show_ph_icon,
            "has_clear": has_clear,
            "on_focus": partial(_on_search_focus, set_is_focused, options.get("onFocus", None)),
            "on_blur": partial(_on_search_blur, set_is_focused, options.get("onBlur", None)),
            "on_submit": options.get("onSubmit", None),
            "on_reject": partial(_on_field_reject, set_reject_seq, options.get("onReject", None)),
        },
    )
    children = [input_el]
    if show_icon:
        search_src = get_texture_path("hbui/magnifying-glass_0_5x_icon-941c198c21242dfff5f5885019680016")
        if search_src:
            children.append(
                pr.Image(
                    key="sb_search_icon",
                    src=search_src,
                    style=pr.Style(
                        position=pr.Position.absolute,
                        left=7.0,
                        top=(height - 12.0) * 0.5 + 1.0,
                        width=12.0,
                        height=12.0,
                        zIndex=8,
                        visible=show_ph_icon,
                    ),
                )
            )
    if (not disabled) and bool(options.get("showClear", True)):
        children.append(
            CloseButton(
                key="sb_clear_btn",
                light=False, size=16.0,
                visualOutset=1.0,
                skins={
                    "default": "searchbar_clear_default",
                    "hover": "searchbar_clear_hover",
                    "pressed": "searchbar_clear_pressed",
                    "disabled": "searchbar_clear_disabled",
                },
                onClick=partial(
                    _clear_search, uncontrolled, set_internal_val, set_is_focused, onChange, options.get("onClear", None),
                ),
                style=pr.Style(
                    position=pr.Position.absolute,
                    right=7.0 - 0.5 / get_gui_scale(),
                    top=(height - 16.0) * 0.5,
                    zIndex=LAYERS["flow_raised"],
                    visible=bool(cur_text),
                ),
            )
        )
    return pr.Panel(
        ref=shake_ref,
        style=merge_style(pr.Style(width="100%", height=height, flexDirection=pr.FlexDirection.row, alignItems=pr.AlignItems.center, flexShrink=0), style),
        children=children,
    )


@pr.Component
def OreToggleRow(title="", checked=False, onChange=None, style=None, **options):
    """Seamless `OptionPanel` toggle row (`minHeight=32px`, `paddingHorizontal=12px`, `OreSwitch`)."""
    row_bridge = use_switch_row_bridge()
    is_on, disabled = bool(checked), bool(options.get("disabled", False))
    vstate = options.get("visualState", None)
    interactive = (not disabled) and (vstate is None)
    description = options.get("description", options.get("subtitle", None))
    snd = resolve_switch_sound(False, is_on, options)
    hover_snd = options.get("hoverSound", options.get("soundEffectHovered", None))
    copy_items = [OreLabel(content=title, disabled=disabled)]
    if description:
        copy_items.append(OreCaption(content=description))

    outer_style, inner_style = split_container_style(style)
    base_style = pr.Style(
        width="100%", minHeight=30.0, paddingHorizontal=12.0, paddingVertical=5.0,
        flexDirection=pr.FlexDirection.row, alignItems=pr.AlignItems.center,
        justifyContent=pr.JustifyContent.space_between, flexShrink=0, gap=8.0,
        zIndex=2 if interactive else None,
    )
    row_panel = pr.Panel(
        style=merge_style(base_style, inner_style if interactive else style),
        children=[
            pr.Panel(style=pr.Style(flexGrow=1, flexShrink=1, flexDirection=pr.FlexDirection.column), children=copy_items),
            OreSwitch(
                checked=is_on, onChange=onChange, disabled=disabled, visualState=vstate,
                rowHoverBridge=row_bridge if interactive else None,
                sound=snd, hoverSound=hover_snd, style=pr.Style(left=LAYOUT["switch_track_left"]),
            ),
        ],
    )
    if not interactive:
        return row_panel
    row_bg_btn = build_switch_row_backdrop(
        partial(toggle_switch_cb, is_on, onChange), row_bridge,
        {"sound": snd, "hover_sound": hover_snd},
    )
    return pr.Panel(style=merge_style(pr.Style(width="100%", flexShrink=0), outer_style), children=[row_bg_btn, row_panel])
