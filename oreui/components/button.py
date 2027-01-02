# -*- coding: utf-8 -*-
"""Ore UI v2 60fps Pre-Composited 9-Slice Button & Header Action components (Python 2.7).

Implements Section 3.2 & 3.4.2 of `docs/STEP7_EXECUTION_PLAN.md`:
  - Uses `NativeOrePressable` with 0-error pre-composited 9-slice skins (`btn_primary`,
    `btn_secondary`, `btn_neutral`, `btn_destructive`, `btn_realms`, `btn_header`).
  - Standard Ore UI action / CTA button height is `24.0` logical px (`4.8rem`), sinking
    `/content` by `2.0` logical px (`0.4rem`) on press, with integer-grid icons!
  - Supports real child-node `visualState="default"|"hover"|"pressed"` for live 5-state audit.
"""

from ..core._button import NativeOrePressable
from ..core._clip import NativeOreClipPanel
from ..core._image import OreImage
from ..core._skins import skin_image
from ..core.metrics import get_gui_scale, snap_physical_px
from ..core.pyreact_bridge import get_pyreact
from ..core.theme import palette_color, rgba_to_color
from ..tokens.spacing import LAYOUT
from ..tokens.typography import get_typography_spec, layout_text
from ._utils import coerce_color, merge_style, normalize_children_list, split_container_style
from .media import OreIcon
from .typography import OreText

pr = get_pyreact()

_ROLE_TO_SKIN = {
    "primary": "btn_primary",
    "secondary": "btn_secondary",
    "tertiary": "btn_neutral",
    "neutral": "btn_neutral",
    "destructive": "btn_destructive",
    "realms": "btn_realms",
    "header": "btn_header",
    "notice": "btn_secondary",
}

_ROLE_TEXT_COLOR = {
    "primary": "white",
    "secondary": "text_dark",
    "tertiary": "white",
    "neutral": "white",
    "destructive": "white",
    "realms": "white",
    "header": "text_dark",
    "notice": "text_dark",
}

_SIZE_PRESETS = {
    "sm": {
        "height": LAYOUT["button_height_sm"],
        "min_width": 32.0,
        "pad_x": 6.0,
        "icon_size": 8.0,
        "text_variant": "caption",
    },
    "md": {
        "height": LAYOUT["button_height_lg"],
        "min_width": 48.0,
        "pad_x": 8.0,
        "icon_size": 12.0,
        "text_variant": "button",
    },
    "compact": {
        "height": LAYOUT["button_height_md"],
        "min_width": 40.0,
        "pad_x": 6.0,
        "icon_size": 10.0,
        "text_variant": "button",
    },
    "lg": {
        "height": LAYOUT["button_height_lg"],
        "min_width": 64.0,
        "pad_x": 10.0,
        "icon_size": 12.0,
        "text_variant": "cta",
    },
}

_TRANSPARENT_SKINS = {
    "default": "transparent",
    "hover": "btn_header_hover",
    "pressed": "btn_header_pressed",
    "disabled": "transparent",
}


def _integer_icon_for_box(box_size):
    sz = int(round(float(box_size)))
    if sz >= 24:
        return 12.0
    if sz >= 18:
        return 10.0
    return 8.0


def inline_label_width(label, variant):
    spec = get_typography_spec(variant)
    spacing = spec["letter_spacing"]
    _, widths = layout_text(
        label, spec["font_size"], spacing=spacing, font_family=spec["font_family"],
        bold=spec["bold"], single_line=True, gui_scale=get_gui_scale(),
    )
    # Inline CSS boxes include the final letter spacing, unlike the ink run.
    return widths[0] + spacing if label and widths else 0.0


def _label_box(label, variant):
    spec = get_typography_spec(variant)
    width = inline_label_width(label, variant)
    return pr.Style(width=snap_physical_px(width), height=spec["line_height"], flexShrink=1)


def _build_button_inner(label, preset, ink_col, role, options):
    children = options.get("children", None)
    if children is not None:
        return normalize_children_list(children)

    disabled = bool(options.get("disabled", False))
    variant = options.get("textVariant", preset["text_variant"])
    # Verified on `edit_world_adv_4x_pc.png`: green primary CTA uses `4px` (1.0 logical px) shadow;
    # purple Realms button (`button` variant, 8.0px) and secondary buttons have `textShadow: none`!
    default_shadow = (role == "primary" and variant in ("cta", "title") and not disabled)
    use_shadow = bool(options.get("shadow", default_shadow))

    items = []
    icon = options.get("icon", None)
    trailing_icon = options.get("trailingIcon", None)
    icon_style = options.get("iconStyle", None)
    icon_col = coerce_color(options.get("iconColor", None)) or ink_col
    icon_sz = float(int(round(float(options.get("iconSize", preset["icon_size"])))))
    if icon:
        items.append(OreIcon(name=icon, size=icon_sz, color=icon_col, style=icon_style))
    if label is not None and label != "":
        text = OreText(
            content=label, variant=variant, color=ink_col, align=pr.TextAlignment.center,
            shadow=use_shadow, singleLine=True,
        )
        if use_shadow:
            text = NativeOreClipPanel(style=_label_box(label, variant), children=text)
        items.append(text)
    if trailing_icon:
        items.append(OreIcon(name=trailing_icon, size=icon_sz, color=ink_col))
    return items


@pr.Component
def OreButton(label="", onClick=None, role="secondary", style=None, **options):
    """Bedrock 1.26.71 3D Ore UI button backed by `NativeOrePressable` & pre-composited skins."""
    disabled = bool(options.get("disabled", False))
    selected = bool(options.get("selected", False))
    vstate = options.get("visualState", "pressed" if selected else None)
    size_key = options.get("size", "md")
    preset = _SIZE_PRESETS.get(size_key, _SIZE_PRESETS["md"])
    skin_prefix = options.get("skinPrefix") or _ROLE_TO_SKIN.get(role, "btn_secondary")
    is_header = skin_prefix == "btn_header"
    lip = 0.0 if is_header else float(options.get("bottomLip", LAYOUT["button_bevel_bottom"]))
    press_offset = float(options.get("pressOffset", lip))

    ink_col = coerce_color(options.get("textColor", None))
    if ink_col is None:
        if disabled:
            ink_col = rgba_to_color((88.0 / 255.0, 88.0 / 255.0, 90.0 / 255.0, 1.0))
        else:
            ink_col = palette_color(_ROLE_TEXT_COLOR.get(role, "text_dark"))

    user_outer, user_inner = split_container_style(style)
    base_outer = pr.Style(
        height=preset["height"],
        minWidth=preset["min_width"],
        flexShrink=0,
    )
    if options.get("fullWidth", False):
        base_outer = base_outer.merge(pr.Style(width="100%"))

    inner_items = _build_button_inner(label, preset, ink_col, role, options)
    face_style = merge_style(
        pr.Style(
            width="100%",
            height="100%",
            paddingLeft=preset["pad_x"],
            paddingRight=preset["pad_x"],
            paddingBottom=lip,
            flexDirection=pr.FlexDirection.row,
            alignItems=pr.AlignItems.center,
            justifyContent=pr.JustifyContent.center,
            gap=4.0,
        ),
        user_inner,
    )

    if "soundEffectPressed" in options:
        sound_id = options["soundEffectPressed"]
    elif "sound" in options:
        sound_id = options["sound"]
    elif "soundKey" in options and options["soundKey"] is None:
        sound_id = None
    else:
        sound_id = "random.click"
    hover_sound = options.get("hoverSound", options.get("soundEffectHovered", None))
    press_kwargs = {
        "skinPrefix": skin_prefix,
        "skins": options.get("skins", None),
        "disabled": disabled,
        "visualState": vstate,
        "pressOffset": press_offset,
        "sound": sound_id,
        "hoverSound": hover_sound,
        "onHoverChange": options.get("onHoverChange", None),
        "onPressIn": options.get("onPressIn", None),
        "onPressOut": options.get("onPressOut", None),
        "onClick": onClick,
        "style": merge_style(base_outer, user_outer),
        "children": pr.Panel(style=face_style, children=inner_items),
    }
    if options.get("testId"):
        press_kwargs["key"] = options["testId"]
    return NativeOrePressable(**press_kwargs)


@pr.Component
def SquareIconButton(icon=None, onClick=None, role="secondary", style=None, **options):
    """Square Ore UI icon button with strict integer-pixel icon sizing (`0` fractional tear)."""
    size = float(int(round(float(options.get("size", 20.0)))))
    icon_sz = float(int(round(float(options.get("iconSize", _integer_icon_for_box(size))))))
    effective_role = "primary" if (options.get("selected") and role == "secondary") else role
    sq_style = merge_style(
        pr.Style(width=size, height=size, minWidth=size, paddingLeft=0.0, paddingRight=0.0),
        style,
    )
    return OreButton(
        label="",
        onClick=onClick,
        role=effective_role,
        skinPrefix=options.get("skinPrefix"),
        testId=options.get("testId"),
        disabled=bool(options.get("disabled", False)),
        visualState=options.get("visualState", None),
        onHoverChange=options.get("onHoverChange", None),
        onPressIn=options.get("onPressIn", None),
        onPressOut=options.get("onPressOut", None),
        icon=icon,
        iconSize=icon_sz,
        bottomLip=options.get("bottomLip", 2.0),
        style=sq_style,
    )


def _header_icon_button(icon_name, on_click, style, options):
    disabled = bool(options.get("disabled", False))
    light = bool(options.get("light", True))
    size = float(int(round(float(options.get("size", 20.0)))))
    icon_col = (
        palette_color("text_muted") if disabled
        else palette_color("text_dark" if light else "white")
    )
    if icon_name == "ChevronLeft" and light and not disabled:
        # The 8x16 asset includes a transparent row pair below the arrow.
        icon = OreImage(src="hbui/arrowback", width=4.0, height=8.0, style=pr.Style(
            position=pr.Position.absolute, left=(size - 4.0) / 2.0,
            top=snap_physical_px((size - 7.0) / 2.0),
        ))
    elif icon_name == "Cross" and not light and not disabled:
        off = snap_physical_px((size - 7.0) / 2.0)
        icon = OreImage(
            src="hbui/cross_0_5x_icon-a30f9556f5895c0d6996af977c6fbb91",
            width=7.0, height=7.0,
            style=pr.Style(position=pr.Position.absolute, left=off, top=off),
        )
    else:
        icon = OreIcon(name=icon_name, size=12.0, color=icon_col)
    skins = options.get("skins", None)
    if skins is None:
        skins = (
            {"default": "btn_header_default", "hover": "btn_header_hover", "pressed": "btn_header_pressed", "disabled": "btn_header_disabled"}
            if light else {"default": "btn_header_dark_default", "hover": "btn_header_dark_hover", "pressed": "btn_header_dark_pressed", "disabled": "btn_header_dark_disabled"}
        )
    btn_kwargs = {
        "skins": skins,
        "disabled": disabled,
        "visualState": options.get("visualState", None),
        "visualOutset": options.get("visualOutset", 0.0),
        "pressOffset": 0.0,
        "sound": "random.click",
        "onClick": on_click,
        "style": merge_style(pr.Style(width=size, height=size, flexShrink=0), style),
        "children": pr.Panel(
            style=pr.Style(
                width="100%",
                height="100%",
                alignItems=pr.AlignItems.center,
                justifyContent=pr.JustifyContent.center,
            ),
            children=icon,
        ),
    }
    if options.get("testId"):
        btn_kwargs["key"] = options["testId"]
    return NativeOrePressable(**btn_kwargs)


@pr.Component
def BackButton(onClick=None, style=None, **options):
    """Top-left `20x20` `<` back button inside `22px` header face (`y=1`, `4x7` pixel chevron)."""
    return _header_icon_button("ChevronLeft", onClick, style, options)


@pr.Component
def CloseButton(onClick=None, style=None, **options):
    """Top-right `20x20` `X` close button inside header / modal bar (`7x7` pixel cross)."""
    return _header_icon_button("Cross", onClick, style, options)


@pr.Component
def HeaderActionButton(label="社交 (2)", icon="Friends", onClick=None, style=None, **options):
    """Right-side header action button (`h=20` at `y=1`) preceded by `2px` `header_divider`."""
    disabled = bool(options.get("disabled", False))
    ink = palette_color("text_muted" if disabled else "text_dark")
    show_divider = bool(options.get("showDivider", True))
    btn_kwargs = {
        "skinPrefix": "btn_header",
        "disabled": disabled,
        "visualState": options.get("visualState", None),
        "pressOffset": 0.0,
        "sound": "random.click",
        "onClick": onClick,
        "style": merge_style(pr.Style(height=20.0, flexShrink=0), style),
        "children": pr.Panel(
            style=pr.Style(
                height="100%",
                paddingHorizontal=10.0,
                flexDirection=pr.FlexDirection.row,
                alignItems=pr.AlignItems.center,
                justifyContent=pr.JustifyContent.center,
                gap=2.0,
            ),
            children=[
                OreIcon(name=icon, size=12.0, color=ink) if icon else None,
                OreText(content=label, variant="button", color=ink, singleLine=True,
                        style=_label_box(label, "button")),
            ],
        ),
    }
    if options.get("testId"):
        btn_kwargs["key"] = options["testId"]
    btn = NativeOrePressable(**btn_kwargs)
    if not show_divider:
        return btn
    return pr.Panel(
        style=pr.Style(height=22.0, flexDirection=pr.FlexDirection.row, alignItems=pr.AlignItems.center, flexShrink=0),
        children=[
            skin_image("header_divider", style=pr.Style(width=2.0, height=22.0)),
            btn,
        ],
    )


@pr.Component
def LinkButton(label="", onClick=None, icon="externalLinkIcon", style=None, **options):
    """Inline external-link Ore UI button with exact intrinsic width & crisp 1px underline."""
    disabled = bool(options.get("disabled", False))
    ink_col = coerce_color(options.get("color", None))
    if ink_col is None:
        ink_col = palette_color("text_dim") if disabled else rgba_to_color((0.5490, 0.7020, 1.0, 1.0))

    lbl_w = snap_physical_px(inline_label_width(label, "body")) if label else 0.0
    content_w = lbl_w + (11.0 if icon else 0.0)
    row_items = [
        OreText(
            content=label, variant="body", color=ink_col, singleLine=True,
            style=pr.Style(width=lbl_w, flexShrink=0),
        ),
    ]
    if icon:
        row_items.append(OreIcon(name=icon, size=8.0, color=ink_col))

    inner = [
        pr.Panel(
            style=pr.Style(width=content_w, marginTop=2.0, flexDirection=pr.FlexDirection.row, alignItems=pr.AlignItems.center, gap=3.0),
            children=row_items,
        ),
    ]
    if options.get("underline", True) and content_w > 0.0:
        inner.append(pr.Image(color=ink_col, style=pr.Style(width=content_w, height=1.0, marginTop=-1.0)))

    return NativeOrePressable(
        skins=_TRANSPARENT_SKINS,
        disabled=disabled,
        visualState=options.get("visualState", None),
        pressOffset=0.0,
        sound="random.click",
        onClick=onClick,
        style=merge_style(pr.Style(width=content_w + 4.0, paddingHorizontal=2.0, paddingVertical=2.0, flexShrink=0), style),
        children=pr.Panel(style=pr.Style(width=content_w, flexDirection=pr.FlexDirection.column), children=inner),
    )
