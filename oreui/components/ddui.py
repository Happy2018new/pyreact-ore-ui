# -*- coding: utf-8 -*-
# pylint: disable=unexpected-keyword-arg,E1123
"""Bedrock 1.26.71 Data-Driven UI (DDUI) runtime components for PyreactMC (Python 2.7)."""

from functools import partial
import json

from ..core.pyreact_bridge import get_pyreact
from ..core.sound import play_semantic_sound
from ..core.theme import palette_color, rgba_to_color
from ..tokens.assets_catalog import (
    DDUI_DEFAULT_TOKENS,
    DDUI_PANEL_NINE_SLICE_LRTB,
)
from ..tokens.spacing import rem_to_px
from ._utils import (
    coerce_color,
    merge_style,
    normalize_children_list,
    to_text_str,
)
from .button import CloseButton, OreButton
from .feedback import OreBanner, OreDivider
from .media import BevelBox, NineSlicePanel, OreImage
from .selection import (
    OreCheckbox,
    OreSwitch,
    build_switch_row_backdrop,
    toggle_switch_cb,
    use_switch_row_bridge,
)
from .typography import OreCaption, OreHeading, OreLabel, OreText

pr = get_pyreact()

_DDUI_PANEL_TEXTURE = "hbui/neutral-elevated-control-panel"


def _ddui_rem_px(token_key, fallback_px):
    raw = DDUI_DEFAULT_TOKENS.get(token_key)
    if isinstance(raw, basestring) and raw.endswith("rem"):
        try:
            return rem_to_px(float(raw[:-3]))
        except ValueError:
            return float(fallback_px)
    return float(fallback_px)


def _ddui_text_color():
    return (
        coerce_color(DDUI_DEFAULT_TOKENS.get("typographyColor"))
        or palette_color("white")
    )


def _normalize_dropdown_options(raw_options):
    out = []
    for idx, opt in enumerate(raw_options or ()):
        if isinstance(opt, dict):
            val = opt.get("value", idx)
            lbl = to_text_str(opt.get("label", val))
            out.append((val, lbl))
        else:
            out.append((idx, to_text_str(opt)))
    return out


def _dropdown_label_for(options_list, current_val):
    for val, lbl in options_list:
        if val == current_val or to_text_str(val) == to_text_str(current_val):
            return lbl
    if isinstance(current_val, (int, long)) and 0 <= current_val < len(options_list):
        return options_list[current_val][1]
    return options_list[0][1] if options_list else ""


def _build_initial_form_values(controls, external_values):
    state = {}
    for idx, ctrl in enumerate(controls or ()):
        if not isinstance(ctrl, dict):
            continue
        key = to_text_str(ctrl.get("id", ctrl.get("key", idx)))
        ctype = to_text_str(ctrl.get("type", "")).lower()
        if ctype in ("toggle", "switch", "checkbox"):
            state[key] = bool(ctrl.get("defaultValue", ctrl.get("value", False)))
        elif ctype == "slider":
            state[key] = float(
                ctrl.get("defaultValue", ctrl.get("value", ctrl.get("min", 0.0)))
            )
        elif ctype == "dropdown":
            opts = _normalize_dropdown_options(ctrl.get("options"))
            default_opt = opts[0][0] if opts else 0
            state[key] = ctrl.get("defaultValue", ctrl.get("value", default_opt))
        elif ctype in ("textfield", "text_field", "input"):
            state[key] = to_text_str(ctrl.get("defaultValue", ctrl.get("value", "")))
    if isinstance(external_values, dict):
        state.update(external_values)
    return state


def _build_ddui_header(title, show_close, on_close):
    if not title and not show_close:
        return None
    header_children = [
        OreHeading(
            content=title, level=4, color=palette_color("white"),
            shadow=False, style=pr.Style(flex=1),
        ),
    ]
    if show_close:
        header_children.append(CloseButton(onClick=on_close, light=False, size=16.0))
    return pr.Panel(
        style=pr.Style(
            width="100%", flexDirection=pr.FlexDirection.row,
            alignItems=pr.AlignItems.center,
            justifyContent=pr.JustifyContent.space_between,
            gap=4.0, marginBottom=4.0,
        ),
        children=header_children,
    )


def _build_ddui_body(children, scrollable, body_height):
    body_nodes = normalize_children_list(children)
    inner = pr.Panel(
        style=pr.Style(width="100%", flexDirection=pr.FlexDirection.column, gap=4.0),
        children=body_nodes,
    )
    if not scrollable:
        return inner
    return pr.ScrollView(
        style=pr.Style(width="100%", height=body_height),
        children=inner,
    )


@pr.Component
def DduiFormPanel(title="", onClose=None, style=None, children=None, **options):
    """Bedrock 1.26.71 framed DDUI panel with exact (4, 4, 4, 6) 9-slice & tokens."""
    show_close = bool(options.get("showClose", onClose is not None))
    pad_x = max(6.0, _ddui_rem_px("panelTextPaddingLeft", 6.0))
    pad_top = max(6.0, _ddui_rem_px("panelBorderTopWidth", 4.0) + 2.0)
    pad_bot = max(8.0, _ddui_rem_px("panelBorderBottomWidth", 6.0) + 2.0)

    sections = []
    header = _build_ddui_header(title, show_close, onClose)
    if header is not None:
        sections.append(header)
    sections.append(_build_ddui_body(
        children,
        bool(options.get("scrollable", False)),
        float(options.get("bodyHeight", 120.0)),
    ))
    footer_nodes = normalize_children_list(options.get("footer", None))
    if footer_nodes:
        sections.append(OreDivider(style=pr.Style(marginVertical=3.0)))
        sections.append(pr.Panel(
            style=pr.Style(width="100%", flexDirection=pr.FlexDirection.column, gap=4.0),
            children=footer_nodes,
        ))

    panel_style = merge_style(
        pr.Style(
            width=220.0, paddingTop=pad_top, paddingBottom=pad_bot,
            paddingHorizontal=pad_x, flexDirection=pr.FlexDirection.column,
        ),
        style,
    )
    return NineSlicePanel(
        textureId=options.get("textureId", _DDUI_PANEL_TEXTURE),
        sliceLrtb=DDUI_PANEL_NINE_SLICE_LRTB,
        style=panel_style,
        children=sections,
    )


def _normalize_msgbox_buttons(options):
    raw_buttons = options.get("buttons", None)
    if raw_buttons is not None:
        out = []
        for idx, entry in enumerate(raw_buttons):
            if isinstance(entry, dict):
                out.append(entry)
            else:
                out.append({"id": "btn_" + str(idx), "label": to_text_str(entry)})
        return out

    btns = []
    b1 = options.get("button1", options.get("confirmLabel", None))
    b2 = options.get("button2", options.get("cancelLabel", None))
    if b1 is not None:
        btns.append({
            "id": "button1",
            "label": to_text_str(b1),
            "role": options.get("button1Role", "primary"),
            "onClick": options.get("onButton1", options.get("onConfirm", None)),
        })
    if b2 is not None:
        btns.append({
            "id": "button2",
            "label": to_text_str(b2),
            "role": options.get("button2Role", "secondary"),
            "onClick": options.get("onButton2", options.get("onCancel", None)),
        })
    if not btns:
        btns.append({
            "id": "ok",
            "label": "OK",
            "role": "secondary",
            "onClick": options.get("onClose", None),
        })
    return btns


def _fire_msgbox_button(spec, idx, callbacks):
    on_btn_click, on_action, on_close = callbacks
    item_cb = spec.get("onClick")
    if callable(item_cb):
        item_cb()
    if callable(on_btn_click):
        on_btn_click(idx, spec)
    if callable(on_action):
        on_action(spec.get("id", "button_" + str(idx)))
    if spec.get("closeOnClick", False) and callable(on_close):
        on_close()


@pr.Component
def DduiMessageBox(title="", body="", style=None, **options):
    """Bedrock DDUI MessageBox dialog (title + scrollable body + 1-2 action buttons)."""
    buttons = _normalize_msgbox_buttons(options)
    layout_dir = options.get("layout", "horizontal")
    on_close = options.get("onClose", None)
    callbacks = (
        options.get("onButtonClick", None),
        options.get("onAction", None),
        on_close,
    )
    is_row = (layout_dir == "horizontal" and len(buttons) <= 2)

    btn_els = []
    for idx, spec in enumerate(buttons):
        role = spec.get("role", "primary" if idx == 0 else "secondary")
        btn_style = pr.Style(flex=1) if is_row else pr.Style(width="100%")
        btn_els.append(OreButton(
            key="msgbtn_" + str(idx),
            label=to_text_str(spec.get("label", "")),
            role=role,
            icon=spec.get("icon", None),
            disabled=bool(spec.get("disabled", False)),
            style=btn_style,
            onClick=partial(_fire_msgbox_button, spec, idx, callbacks),
        ))

    footer_bar = pr.Panel(
        style=pr.Style(
            width="100%",
            flexDirection=(
                pr.FlexDirection.row if is_row else pr.FlexDirection.column
            ),
            gap=4.0,
        ),
        children=btn_els,
    )
    body_el = OreText(
        content=to_text_str(body),
        variant="body",
        color=_ddui_text_color(),
        shadow=True,
    )
    return DduiFormPanel(
        title=title,
        onClose=on_close,
        showClose=bool(options.get("showClose", on_close is not None)),
        scrollable=bool(options.get("scrollable", False)),
        bodyHeight=float(options.get("bodyHeight", 72.0)),
        footer=footer_bar,
        style=style,
        children=body_el,
    )


def _update_form_field(ctx, field_key, ctrl, next_val):
    values, set_values, on_change = ctx
    updated = dict(values)
    updated[field_key] = next_val
    set_values(updated)
    ctrl_cb = ctrl.get("onChange")
    if callable(ctrl_cb):
        ctrl_cb(next_val)
    if callable(on_change):
        on_change(field_key, next_val)


def _handle_slider_raw(ctx, field_key, ctrl, raw_val):
    min_v = float(ctrl.get("min", ctrl.get("minValue", 0.0)))
    max_v = float(ctrl.get("max", ctrl.get("maxValue", 100.0)))
    step = float(ctrl.get("step", 1.0))
    if step > 0.0 and max_v > min_v:
        num_steps = max(1, int(round((max_v - min_v) / step)))
        mapped = min_v + (float(raw_val) * step)
        if raw_val <= 1.0 and num_steps == 1:
            mapped = min_v + float(raw_val) * (max_v - min_v)
    else:
        mapped = min_v + float(raw_val) * (max_v - min_v)
    mapped = max(min_v, min(max_v, mapped))
    _update_form_field(ctx, field_key, ctrl, mapped)


def _toggle_dropdown_open(cur_open, set_open, field_key):
    set_open(None if cur_open == field_key else field_key)


def _select_dropdown_option(ctx, set_open, field_key, ctrl, opt_val):
    play_semantic_sound("click", "neutral")
    set_open(None)
    _update_form_field(ctx, field_key, ctrl, opt_val)


def _fire_control_button(ctrl, field_key, on_action):
    cb = ctrl.get("onClick")
    if callable(cb):
        cb()
    if callable(on_action):
        on_action(field_key)


def _render_textfield_control(field_key, ctrl, val, ctx):
    label = to_text_str(ctrl.get("label", ""))
    placeholder = to_text_str(ctrl.get("placeholder", ""))
    val_str = to_text_str(val)
    desc = ctrl.get("description", None)
    children = []
    if label:
        children.append(OreLabel(content=label))
    field_layers = [
        pr.Input(
            value=val_str,
            onChange=partial(_update_form_field, ctx, field_key, ctrl),
            style=pr.Style(width="100%", height=14.0, zIndex=2),
        ),
    ]
    if not val_str and placeholder:
        field_layers.append(OreCaption(
            content=placeholder,
            style=pr.Style(
                position=pr.Position.absolute,
                left=4.0, top=4.0, zIndex=1,
            ),
        ))
    children.append(NineSlicePanel(
        textureId="hbui/basetextfield_recessed_default",
        style=pr.Style(width="100%", height=18.0, paddingHorizontal=4.0),
        children=field_layers,
    ))
    if desc:
        children.append(OreCaption(content=to_text_str(desc)))
    return pr.Panel(
        key="f_" + field_key,
        style=pr.Style(width="100%", flexDirection=pr.FlexDirection.column, gap=2.0),
        children=children,
    )


def _render_slider_control(field_key, ctrl, val, ctx):
    label = to_text_str(ctrl.get("label", ctrl.get("title", "")))
    min_v = float(ctrl.get("min", ctrl.get("minValue", 0.0)))
    max_v = float(ctrl.get("max", ctrl.get("maxValue", 100.0)))
    step = float(ctrl.get("step", 1.0))
    cur_v = float(val if val is not None else min_v)
    if step > 0.0 and max_v > min_v:
        steps = max(2, int(round((max_v - min_v) / step)) + 1)
        slider_val = int(round((cur_v - min_v) / step))
    else:
        steps = 1
        span = max(1e-6, max_v - min_v)
        slider_val = (cur_v - min_v) / span

    val_str = "%d" % int(round(cur_v)) if step >= 1.0 else "%.1f" % cur_v
    return pr.Panel(
        key="f_" + field_key,
        style=pr.Style(width="100%", flexDirection=pr.FlexDirection.column, gap=2.0),
        children=[
            pr.Panel(
                style=pr.Style(
                    width="100%",
                    flexDirection=pr.FlexDirection.row,
                    alignItems=pr.AlignItems.center,
                    justifyContent=pr.JustifyContent.space_between,
                ),
                children=[
                    OreLabel(content=label),
                    OreText(content=val_str, variant="numeric", shadow=True),
                ],
            ),
            pr.Slider(
                value=slider_val,
                steps=steps,
                onChange=partial(_handle_slider_raw, ctx, field_key, ctrl),
                style=pr.Style(width="100%", height=12.0),
            ),
        ],
    )


def _render_dropdown_control(field_key, ctrl, val, ctx, dd_state):
    open_key, set_open = dd_state
    is_open = (open_key == field_key)
    label = to_text_str(ctrl.get("label", ""))
    disabled = bool(ctrl.get("disabled", False))
    opts = _normalize_dropdown_options(ctrl.get("options"))
    cur_label = _dropdown_label_for(opts, val)

    items = []
    if label:
        items.append(OreLabel(content=label, disabled=disabled))
    items.append(OreButton(
        label=cur_label,
        role="tertiary",
        size="sm",
        fullWidth=True,
        disabled=disabled,
        trailingIcon="chevronUpIconMedium" if is_open else "chevronDownIconMedium",
        onClick=partial(_toggle_dropdown_open, open_key, set_open, field_key),
    ))
    if is_open and opts:
        opt_btns = []
        for idx, (opt_val, opt_lbl) in enumerate(opts):
            opt_btns.append(OreButton(
                key="ddopt_" + field_key + "_" + str(idx),
                label=opt_lbl,
                role="primary" if opt_val == val else "tertiary",
                size="sm",
                fullWidth=True,
                onClick=partial(
                    _select_dropdown_option, ctx, set_open, field_key, ctrl, opt_val
                ),
            ))
        items.append(BevelBox(
            role="neutral80",
            backgroundColor=palette_color("bg_dark"),
            borderColor=palette_color("border_dark"),
            style=pr.Style(
                width="100%",
                padding=2.0,
                flexDirection=pr.FlexDirection.column,
                gap=2.0,
            ),
            children=opt_btns,
        ))
    return pr.Panel(
        key="f_" + field_key,
        style=pr.Style(width="100%", flexDirection=pr.FlexDirection.column, gap=2.0),
        children=items,
    )


@pr.Component
def _DduiToggleRow(label="", description=None, checked=False, disabled=False, onChange=None):
    row_bridge = use_switch_row_bridge()
    is_on = bool(checked)
    is_dis = bool(disabled)
    copy_items = [OreLabel(content=label, disabled=is_dis)]
    if description:
        copy_items.append(OreCaption(content=description))
    row_panel = pr.Panel(
        style=pr.Style(
            width="100%", flexDirection=pr.FlexDirection.row,
            alignItems=pr.AlignItems.center,
            justifyContent=pr.JustifyContent.space_between, gap=6.0,
            zIndex=2 if not is_dis else None,
        ),
        children=[
            pr.Panel(
                style=pr.Style(flex=1, flexDirection=pr.FlexDirection.column, gap=1.0),
                children=copy_items,
            ),
            OreSwitch(
                checked=is_on, disabled=is_dis,
                rowHoverBridge=row_bridge if not is_dis else None,
                onChange=onChange,
            ),
        ],
    )
    if is_dis:
        return row_panel
    row_bg_btn = build_switch_row_backdrop(
        partial(toggle_switch_cb, is_on, onChange),
        row_bridge,
        {"sound": "random.click"},
    )
    return pr.Panel(
        style=pr.Style(width="100%", flexShrink=0),
        children=[row_bg_btn, row_panel],
    )


def _render_toggle_control(field_key, ctrl, val, ctx):
    return _DduiToggleRow(
        key="f_" + field_key,
        label=to_text_str(ctrl.get("label", ctrl.get("title", ""))),
        description=to_text_str(ctrl["description"]) if ctrl.get("description") else None,
        checked=bool(val),
        disabled=bool(ctrl.get("disabled", False)),
        onChange=partial(_update_form_field, ctx, field_key, ctrl),
    )


def _render_static_control(field_key, ctype, ctrl):
    if ctype == "header":
        return OreHeading(
            key="f_" + field_key,
            content=to_text_str(ctrl.get("text", ctrl.get("label", ""))),
            level=4, color=_ddui_text_color(), shadow=True,
        )
    if ctype == "label":
        return OreText(
            key="f_" + field_key,
            content=to_text_str(ctrl.get("text", ctrl.get("label", ""))),
            variant="body", color=_ddui_text_color(), shadow=True,
        )
    if ctype == "divider":
        margin_v = max(2.0, _ddui_rem_px("formDividerMarginTop", 4.0) * 0.5)
        return OreDivider(key="f_" + field_key, style=pr.Style(marginVertical=margin_v))
    if ctype in ("spacer", "spacing"):
        return pr.Panel(
            key="f_" + field_key,
            style=pr.Style(width="100%", height=float(ctrl.get("height", 6.0))),
        )
    if ctype == "image":
        return OreImage(
            key="f_" + field_key,
            textureId=ctrl.get("textureId", None),
            src=ctrl.get("src", None),
            style=pr.Style(
                width=float(ctrl.get("width", 48.0)),
                height=float(ctrl.get("height", 24.0)),
            ),
        )
    return None


def _render_single_control(idx, ctrl, ctx, dd_state, on_action):
    field_key = to_text_str(ctrl.get("id", ctrl.get("key", idx)))
    ctype = to_text_str(ctrl.get("type", "label")).lower()
    static_el = _render_static_control(field_key, ctype, ctrl)
    if static_el is not None:
        return static_el

    val = ctx[0].get(field_key)
    disabled = bool(ctrl.get("disabled", False))
    if ctype in ("textfield", "text_field", "input"):
        return _render_textfield_control(field_key, ctrl, val, ctx)
    if ctype in ("toggle", "switch"):
        return _render_toggle_control(field_key, ctrl, val, ctx)
    if ctype == "checkbox":
        return OreCheckbox(
            key="f_" + field_key, checked=bool(val),
            label=to_text_str(ctrl.get("label", "")), disabled=disabled,
            onChange=partial(_update_form_field, ctx, field_key, ctrl),
        )
    if ctype == "slider":
        return _render_slider_control(field_key, ctrl, val, ctx)
    if ctype == "dropdown":
        return _render_dropdown_control(field_key, ctrl, val, ctx, dd_state)
    if ctype == "button":
        return OreButton(
            key="f_" + field_key,
            label=to_text_str(ctrl.get("label", ctrl.get("text", "Action"))),
            role=ctrl.get("role", "secondary"),
            icon=ctrl.get("icon", None), disabled=disabled, fullWidth=True,
            onClick=partial(_fire_control_button, ctrl, field_key, on_action),
        )
    return OreCaption(key="f_" + field_key, content="Unsupported control: " + ctype)


def _fire_form_submit(on_submit, values):
    if callable(on_submit):
        on_submit(dict(values))


@pr.Component
def DduiCustomForm(title="", controls=None, values=None, style=None, **options):
    """Bedrock DDUI CustomForm supporting all 9 declarative control types."""
    init_vals = _build_initial_form_values(controls, values)
    internal_vals, set_vals = pr.use_state(init_vals)
    open_dd, set_open_dd = pr.use_state(None)

    active_vals = dict(internal_vals)
    if isinstance(values, dict):
        active_vals.update(values)

    on_change = options.get("onChange", None)
    on_submit = options.get("onSubmit", None)
    on_action = options.get("onAction", None)
    on_close = options.get("onClose", None)
    ctx = (active_vals, set_vals, on_change)
    dd_state = (open_dd, set_open_dd)

    rendered = []
    for idx, ctrl in enumerate(controls or ()):
        if not isinstance(ctrl, dict) or ctrl.get("visible", True) is False:
            continue
        rendered.append(_render_single_control(idx, ctrl, ctx, dd_state, on_action))

    footer_el = None
    submit_label = options.get("submitLabel", None)
    if submit_label or callable(on_submit):
        footer_el = OreButton(
            label=to_text_str(submit_label or "Submit"),
            role=options.get("submitRole", "primary"),
            fullWidth=True,
            onClick=partial(_fire_form_submit, on_submit, active_vals),
        )

    return DduiFormPanel(
        title=title,
        onClose=on_close,
        showClose=bool(options.get("showClose", on_close is not None)),
        scrollable=bool(options.get("scrollable", False)),
        bodyHeight=float(options.get("bodyHeight", 130.0)),
        footer=footer_el,
        style=style,
        children=rendered,
    )


def _parse_ddui_schema(schema):
    if isinstance(schema, dict):
        return schema
    if isinstance(schema, basestring):
        try:
            parsed = json.loads(schema)
            if isinstance(parsed, dict):
                return parsed
        except ValueError:
            return None
    return None


@pr.Component
def DduiRenderer(schema=None, values=None, onChange=None, style=None, **options):
    """Render a JSON/dict DDUI schema ('messageBox' | 'customForm') into Ore UI."""
    doc = _parse_ddui_schema(schema)
    if doc is None:
        return DduiFormPanel(
            title="DDUI Error",
            onClose=options.get("onClose", None),
            style=style,
            children=OreBanner(
                text="Invalid DDUI schema payload.",
                role="destructive",
            ),
        )

    schema_type = to_text_str(doc.get("type", "")).strip().lower()
    if schema_type in ("messagebox", "message_box", "minecraft:message_box"):
        msg_opts = {
            "buttons": doc.get("buttons", None),
            "button1": doc.get("button1", None),
            "button2": doc.get("button2", None),
            "layout": doc.get("layout", options.get("layout", "horizontal")),
            "scrollable": bool(doc.get("scrollable", options.get("scrollable", False))),
            "onButtonClick": options.get("onButtonClick", None),
            "onAction": options.get("onAction", None),
            "onClose": options.get("onClose", None),
        }
        return DduiMessageBox(
            title=to_text_str(doc.get("title", "")),
            body=to_text_str(doc.get("body", "")),
            style=style,
            **msg_opts
        )

    if schema_type in ("customform", "custom_form", "minecraft:custom_form"):
        return DduiCustomForm(
            title=to_text_str(doc.get("title", "")),
            controls=doc.get("controls", doc.get("layout", ())),
            values=values,
            onChange=onChange,
            onSubmit=options.get("onSubmit", None),
            onAction=options.get("onAction", None),
            onClose=options.get("onClose", None),
            submitLabel=doc.get("submitLabel", options.get("submitLabel", None)),
            scrollable=bool(doc.get("scrollable", options.get("scrollable", False))),
            style=style,
        )

    return DduiFormPanel(
        title=to_text_str(doc.get("title", "DDUI")),
        onClose=options.get("onClose", None),
        style=style,
        children=OreBanner(
            text="Unsupported DDUI schema type: " + schema_type,
            role="warning",
        ),
    )


__all__ = [
    "DduiFormPanel",
    "DduiMessageBox",
    "DduiCustomForm",
    "DduiRenderer",
]
