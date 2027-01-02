# -*- coding: utf-8 -*-
"""Ore UI v2 Feedback components (2px Groove Divider, Tag, Badge, Clipped ProgressBar, Spinner, Banner)."""

from ..core._clip import NativeOreClipPanel
from ..core._skins import skin_image
from ..core.pyreact_bridge import get_pyreact
from ..core.theme import palette_color, resolve_semantic_color, rgba_to_color
from ..tokens.assets_catalog import GIF_SPRITE_SHEETS, TEXTURES
from ..tokens.spacing import LAYOUT
from ._utils import coerce_color, merge_style, to_text_str
from .button import CloseButton, OreButton
from .media import BevelBox, NineSlicePanel, OreAnimatedSprite, OreIcon
from .typography import OreText

pr = get_pyreact()

_TAG_ROLE_STYLES = {
    "neutral": {
        "bg": (0.1176, 0.1176, 0.1216, 0.88),
        "text": (1.0, 1.0, 1.0, 1.0),
        "border": (0.1176, 0.1176, 0.1216, 1.0),
    },
    "primary": {
        "bg": (0.2353, 0.5216, 0.1529, 1.0),
        "text": (1.0, 1.0, 1.0, 1.0),
        "border": (0.1176, 0.1176, 0.1216, 1.0),
    },
    "success": {
        "bg": (0.5255, 0.8392, 0.4549, 1.0),
        "text": (0.1176, 0.1176, 0.1216, 1.0),
        "border": (0.1176, 0.1176, 0.1216, 1.0),
    },
    "destructive": {
        "bg": (0.7922, 0.2118, 0.2118, 1.0),
        "text": (1.0, 1.0, 1.0, 1.0),
        "border": (0.1176, 0.1176, 0.1216, 1.0),
    },
    "notice": {
        "bg": (1.0, 0.9412, 0.4000, 1.0),
        "text": (0.1176, 0.1176, 0.1216, 1.0),
        "border": (0.1176, 0.1176, 0.1216, 1.0),
    },
    "informative": {
        "bg": (0.5373, 0.7686, 0.9608, 1.0),
        "text": (0.1176, 0.1176, 0.1216, 1.0),
        "border": (0.1176, 0.1176, 0.1216, 1.0),
    },
    "realms": {
        "bg": (0.4510, 0.2706, 0.6784, 1.0),
        "text": (1.0, 1.0, 1.0, 1.0),
        "border": (0.1176, 0.1176, 0.1216, 1.0),
    },
    "neutral80": {
        "bg": (49.0 / 255.0, 50.0 / 255.0, 51.0 / 255.0, 1.0),
        "text": (1.0, 1.0, 1.0, 1.0),
        "border": (30.0 / 255.0, 30.0 / 255.0, 31.0 / 255.0, 1.0),
    },
    "neutral100": {
        "bg": (30.0 / 255.0, 30.0 / 255.0, 31.0 / 255.0, 1.0),
        "text": (1.0, 1.0, 1.0, 1.0),
        "border": (30.0 / 255.0, 30.0 / 255.0, 31.0 / 255.0, 1.0),
    },
    "informativeTint": {
        "bg": (140.0 / 255.0, 179.0 / 255.0, 255.0 / 255.0, 1.0),
        "text": (30.0 / 255.0, 30.0 / 255.0, 31.0 / 255.0, 1.0),
        "border": (30.0 / 255.0, 30.0 / 255.0, 31.0 / 255.0, 1.0),
    },
    "successTint": {
        "bg": (160.0 / 255.0, 224.0 / 255.0, 129.0 / 255.0, 1.0),
        "text": (30.0 / 255.0, 30.0 / 255.0, 31.0 / 255.0, 1.0),
        "border": (30.0 / 255.0, 30.0 / 255.0, 31.0 / 255.0, 1.0),
    },
    "destructiveTint": {
        "bg": (255.0 / 255.0, 128.0 / 255.0, 128.0 / 255.0, 1.0),
        "text": (30.0 / 255.0, 30.0 / 255.0, 31.0 / 255.0, 1.0),
        "border": (30.0 / 255.0, 30.0 / 255.0, 31.0 / 255.0, 1.0),
    },
    "noticeTint": {
        "bg": (255.0 / 255.0, 232.0 / 255.0, 102.0 / 255.0, 1.0),
        "text": (30.0 / 255.0, 30.0 / 255.0, 31.0 / 255.0, 1.0),
        "border": (30.0 / 255.0, 30.0 / 255.0, 31.0 / 255.0, 1.0),
    },
    "realmsTint": {
        "bg": (172.0 / 255.0, 144.0 / 255.0, 243.0 / 255.0, 1.0),
        "text": (30.0 / 255.0, 30.0 / 255.0, 31.0 / 255.0, 1.0),
        "border": (30.0 / 255.0, 30.0 / 255.0, 31.0 / 255.0, 1.0),
    },
}

_BANNER_ROLES = {
    "notice": {
        "bg": (1.0, 0.9412, 0.4000, 1.0),
        "text": (0.1176, 0.1176, 0.1216, 1.0),
        "lip": (0.7098, 0.6039, 0.1176, 1.0),
        "icon": "warningIcon",
        "light": True,
    },
    "warning": {
        "bg": (1.0, 0.9412, 0.4000, 1.0),
        "text": (0.1176, 0.1176, 0.1216, 1.0),
        "lip": (0.7098, 0.6039, 0.1176, 1.0),
        "icon": "warningIcon",
        "light": True,
    },
    "destructive": {
        "bg": (0.7922, 0.2118, 0.2118, 1.0),
        "text": (1.0, 1.0, 1.0, 1.0),
        "lip": (0.4863, 0.0784, 0.0784, 1.0),
        "icon": "warningIcon",
        "light": False,
    },
    "informative": {
        "bg": (0.1804, 0.4196, 0.8980, 1.0),
        "text": (1.0, 1.0, 1.0, 1.0),
        "lip": (0.0784, 0.3216, 0.8000, 1.0),
        "icon": "informationIconMedium",
        "light": False,
    },
    "success": {
        "bg": (0.2353, 0.5216, 0.1529, 1.0),
        "text": (1.0, 1.0, 1.0, 1.0),
        "lip": (0.1137, 0.3020, 0.0745, 1.0),
        "icon": "checkmarkIconMedium",
        "light": False,
    },
    "neutral": {
        "bg": (0.2824, 0.2863, 0.2902, 1.0),
        "text": (1.0, 1.0, 1.0, 1.0),
        "lip": (0.1922, 0.1961, 0.2000, 1.0),
        "icon": "informationIconMedium",
        "light": False,
    },
}


def _resolve_pill_colors(role):
    preset = _TAG_ROLE_STYLES.get(role)
    if preset is not None:
        return (
            rgba_to_color(preset["bg"]),
            rgba_to_color(preset["text"]),
            rgba_to_color(preset["border"]),
        )
    return (
        resolve_semantic_color(role, "background", "default", fallback_palette="bg_darker"),
        resolve_semantic_color(role, "text", "default", fallback_palette="text_light"),
        resolve_semantic_color(role, "border", "default", fallback_palette="border_dark"),
    )


@pr.Component
def OreDivider(vertical=False, style=None):
    """Exact 2px Bedrock groove divider (`#333334` top + `#5a5b5c` bottom via `section_divider`)."""
    if vertical:
        return skin_image(
            "header_divider",
            style=merge_style(pr.Style(width=LAYOUT["divider_height"], height="100%", flexShrink=0), style),
        )
    return skin_image(
        "section_divider",
        style=merge_style(pr.Style(width="100%", height=LAYOUT["divider_height"], flexShrink=0), style),
    )


@pr.Component
def OreTag(text="", role="neutral", style=None, **options):
    """Crisp flat/bordered Bedrock Ore UI tag (`创造`, `生存`, `局域网世界`, `好友的世界`)."""
    bg_col, text_col, border_col = _resolve_pill_colors(role)
    icon = options.get("icon", None)
    bordered = bool(options.get("bordered", False))
    tag_text = text if text != "" else options.get("label", "")

    items = []
    if icon:
        items.append(OreIcon(name=icon, size=8.0, color=text_col))
    items.append(OreText(content=tag_text, variant="button", color=text_col, singleLine=True))

    compact = bool(options.get("compact", False))
    if compact and (not icon) and (not bordered):
        from .button import inline_label_width
        from ..core.metrics import snap_physical_px
        tag_w = snap_physical_px(inline_label_width(tag_text, "button") + 4.0)
        return pr.Panel(
            style=merge_style(
                pr.Style(
                    width=tag_w,
                    height=10.0,
                    alignSelf=pr.AlignSelf.flex_start,
                    flexShrink=0,
                ),
                style,
            ),
            children=[
                pr.Image(color=bg_col, style=pr.Style(position=pr.Position.absolute, left=0, top=0, right=0, bottom=0, zIndex=1)),
                pr.Panel(
                    style=pr.Style(
                        width="100%", height="100%",
                        paddingHorizontal=2.0,
                        flexDirection=pr.FlexDirection.row,
                        alignItems=pr.AlignItems.center,
                        justifyContent=pr.JustifyContent.center,
                        zIndex=2,
                    ),
                    children=items,
                ),
            ],
        )

    tag_style = merge_style(
        pr.Style(
            height=10.0 if compact else 13.0,
            alignSelf=pr.AlignSelf.flex_start,
            paddingHorizontal=2.0 if compact else 4.0,
            flexDirection=pr.FlexDirection.row,
            alignItems=pr.AlignItems.center,
            justifyContent=pr.JustifyContent.center,
            flexShrink=0,
            gap=3.0,
        ),
        style,
    )
    return BevelBox(
        role=role,
        borderWidth=1.0 if bordered else 0.0,
        bevelWidth=0.0,
        backgroundColor=bg_col,
        borderColor=border_col,
        style=tag_style,
        children=items,
    )


@pr.Component
def OreBadge(count=None, text=None, role="destructive", style=None, **options):
    """Bedrock Ore UI numeric count badge or compact notification dot."""
    bg_col, text_col, border_col = _resolve_pill_colors(role)
    if text is None and "content" in options:
        text = options.get("content")
    if count is None and text is None:
        dot_style = merge_style(pr.Style(width=6.0, height=6.0, flexShrink=0), style)
        return BevelBox(
            role=role, borderWidth=1.0, bevelWidth=0.0,
            backgroundColor=bg_col, borderColor=border_col, style=dot_style,
        )

    if text is not None:
        display_text = to_text_str(text)
    else:
        max_count = int(options.get("maxCount", 99))
        num = int(count)
        display_text = ("+" + str(max_count)) if num > max_count else str(num)

    badge_style = merge_style(
        pr.Style(
            minWidth=12.0,
            height=11.0,
            paddingHorizontal=3.0,
            flexShrink=0,
            alignItems=pr.AlignItems.center,
            justifyContent=pr.JustifyContent.center,
        ),
        style,
    )
    return BevelBox(
        role=role, borderWidth=1.0, bevelWidth=0.0, bottomLip=1.0,
        backgroundColor=bg_col, borderColor=border_col, style=badge_style,
        children=OreText(
            content=display_text, variant="tag", color=text_col,
            align=pr.TextAlignment.center, singleLine=True,
        ),
    )


@pr.Component
def OreProgressBar(value=0.0, maxValue=1.0, role="primary", style=None, **options):
    """Clipped Bedrock Ore UI progress bar backed by `NativeOreClipPanel`."""
    height = float(options.get("height", 6.0))
    negative = bool(options.get("negative", False)) or role == "destructive"
    denom = float(maxValue)
    ratio = 0.0 if denom <= 0.0 else max(0.0, min(1.0, float(value) / denom))

    bg_tex = "hbui/progress_bar_negative_bg" if negative else "hbui/progress_bar_bg"
    fill_tex = "hbui/progress_bar_negative_active_fill" if negative else "hbui/progress_bar_active_fill"

    children = []
    if ratio > 0.0:
        pct_str = "%.2f%%" % (ratio * 100.0)
        children.append(
            NativeOreClipPanel(
                style=pr.Style(
                    position=pr.Position.absolute,
                    top=0.0, left=0.0, bottom=0.0, width=pct_str, zIndex=2,
                ),
                children=NineSlicePanel(
                    textureId=fill_tex,
                    style=pr.Style(width="100%", height="100%"),
                ),
            )
        )

    bar_el = NineSlicePanel(
        textureId=bg_tex,
        style=merge_style(pr.Style(width="100%", height=height, flexShrink=0), style),
        children=children,
    )
    if options.get("testId"):
        return pr.Panel(
            key=options["testId"],
            style=merge_style(pr.Style(width="100%", height=height, flexShrink=0), style),
            children=NineSlicePanel(textureId=bg_tex, style=pr.Style(width="100%", height="100%"), children=children),
        )
    return bar_el


@pr.Component
def OreSpinner(size=16.0, style=None, **options):
    """Official Ore UI animated loading spinner (respects `?animations=0` static frame lock)."""
    sz = float(int(round(float(size))))
    spin_style = merge_style(pr.Style(width=sz, height=sz, flexShrink=0), style)
    playing = bool(options.get("playing", True))
    frame_dur = options.get("frameDuration", None)

    if "hbui/anim/animation" in GIF_SPRITE_SHEETS:
        return OreAnimatedSprite(
            spriteId="hbui/anim/animation", playing=playing, loop=True,
            frameDuration=frame_dur, style=spin_style,
        )
    if "hbui/spinner_sprite_sheet" in TEXTURES:
        return OreAnimatedSprite(
            spriteId="hbui/spinner_sprite_sheet", playing=playing, loop=True,
            frameDuration=frame_dur, style=spin_style,
        )
    return BevelBox(
        role="neutral", backgroundColor=palette_color("bg_surface_elevated"), style=spin_style,
    )


@pr.Component
def OreBanner(text="", role="notice", style=None, **options):
    """Bedrock Settings/Storage notice, warning, destructive, informative, or neutral banner."""
    cfg = _BANNER_ROLES.get(role, _BANNER_ROLES["notice"])
    bg_col = rgba_to_color(cfg["bg"])
    ink_col = rgba_to_color(cfg["text"])
    lip_col = rgba_to_color(cfg["lip"])
    icon_name = options.get("icon", cfg["icon"])
    cta_text = options.get("ctaText", None)
    on_cta = options.get("onCta", None)
    on_close = options.get("onClose", None)
    banner_text = text if text != "" else options.get("message", "")

    row_children = []
    if icon_name:
        row_children.append(OreIcon(name=icon_name, size=12.0, color=ink_col))
    row_children.append(
        OreText(
            content=banner_text, variant="body", color=ink_col,
            style=pr.Style(flexGrow=1, flexShrink=1),
        )
    )
    if cta_text:
        row_children.append(OreButton(label=cta_text, onClick=on_cta, role="secondary", size="compact"))
    if on_close is not None:
        row_children.append(CloseButton(onClick=on_close, light=cfg["light"], size=16.0))

    banner_style = merge_style(
        pr.Style(
            width="100%",
            paddingHorizontal=8.0,
            paddingVertical=6.0,
            flexDirection=pr.FlexDirection.row,
            alignItems=pr.AlignItems.center,
            flexShrink=0,
            gap=6.0,
        ),
        style,
    )
    return BevelBox(
        role=role,
        borderWidth=1.0,
        bevelWidth=1.0,
        bottomLip=1.0,
        backgroundColor=bg_col,
        borderColor=palette_color("border_dark"),
        bottomLipColor=lip_col,
        style=banner_style,
        children=row_children,
    )


@pr.Component
def OreInlineMessage(text="", role="informative", style=None, **options):
    """Compact Bedrock Ore UI inline notice/warning/error message row."""
    cfg = _BANNER_ROLES.get(role, _BANNER_ROLES["informative"])
    icon_name = options.get("icon", cfg["icon"])
    ink_col = coerce_color(options.get("textColor", None), palette_color("text_light"))
    icon_col = coerce_color(options.get("iconColor", None), rgba_to_color(cfg["bg"]))
    msg = text if text != "" else options.get("message", "")
    row_children = []
    if icon_name:
        row_children.append(OreIcon(name=icon_name, size=float(options.get("iconSize", 10.0)), color=icon_col))
    row_children.append(
        OreText(
            content=msg,
            variant=options.get("textVariant", "caption"),
            color=ink_col,
            style=pr.Style(flexGrow=1, flexShrink=1),
        )
    )
    return pr.Panel(
        style=merge_style(
            pr.Style(
                width="100%",
                paddingVertical=4.0,
                paddingHorizontal=6.0,
                flexDirection=pr.FlexDirection.row,
                alignItems=pr.AlignItems.center,
                gap=6.0,
                flexShrink=0,
            ),
            style,
        ),
        children=row_children,
    )
