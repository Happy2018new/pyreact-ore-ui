# -*- coding: utf-8 -*-
"""Ore UI v2 Typography components backed by dual-pool movable-type glyph atlases (Python 2.7)."""

from ..core._text import NativeOreText
from ..core.pyreact_bridge import get_pyreact
from ..core.theme import palette_color, resolve_semantic_color
from ..tokens.typography import OreFont, get_typography_spec
from ._utils import coerce_color, coerce_text_align, merge_style

pr = get_pyreact()


@pr.Component
def OreText(content="", variant="body", role="neutral", style=None, **options):
    """Semantic Bedrock 1.26.71 Ore UI text rendered via Tier-1/Tier-2 glyph atlases."""
    spec = get_typography_spec(variant)
    emphasis = options.get("emphasis", "regular")
    collection_id = options.get("collectionId", None)
    color_override = options.get("color", None)
    align = options.get("align", None)
    shadow = options.get("shadow", None)
    bold = options.get("bold", spec.get("bold", False))
    letter_spacing = options.get("letterSpacing", spec.get("letter_spacing", None))
    font_family = options.get("fontFamily", None) or spec.get("font_family", OreFont.pixel)
    line_height = options.get("lineHeight", None)
    if line_height is None:
        line_height = spec.get("line_height", spec["font_size"] * 1.25)
    single_line = bool(options.get("singleLine", False))
    ellipsis = bool(options.get("ellipsis", False))
    if ellipsis:
        single_line = True

    resolved_color = coerce_color(color_override)
    if resolved_color is None:
        resolved_color = resolve_semantic_color(
            role,
            "text",
            "default",
            emphasis,
            collection_id=collection_id,
            fallback_palette="text_light",
        )

    resolved_shadow = spec["shadow"] if shadow is None else bool(shadow)
    return NativeOreText(
        content=content,
        color=resolved_color,
        fontSize=max(1.0, float(spec["font_size"])),
        textAlign=coerce_text_align(align),
        shadow=resolved_shadow,
        shadowColor=coerce_color(options.get("shadowColor", None)),
        fontFamily=font_family,
        bold=bool(bold),
        letterSpacing=letter_spacing,
        lineHeight=float(line_height),
        singleLine=single_line,
        ellipsis=ellipsis,
        fixedLayout=bool(options.get("fixedLayout", False)),
        style=style,
    )


@pr.Component
def OreEllipsisText(content="", variant="row_title", style=None, **options):
    """Single-line truncated text (`white-space: nowrap; text-overflow: ellipsis`)."""
    opts = dict(options)
    opts["singleLine"] = True
    opts["ellipsis"] = True
    return OreText(content=content, variant=variant, style=style, **opts)


@pr.Component
def OreHeading(content="", level=3, role="neutral", style=None, **options):
    """Bedrock Ore UI heading (`level 1..5 -> 'header1'..'header5'`)."""
    clamped = max(1, min(5, int(level)))
    variant = "header" + str(clamped)
    return OreText(
        content=content,
        variant=variant,
        role=role,
        color=options.get("color", None),
        align=options.get("align", None),
        shadow=options.get("shadow", None),
        bold=options.get("bold", False),
        fontFamily=options.get("fontFamily", None),
        lineHeight=options.get("lineHeight", None),
        singleLine=options.get("singleLine", False),
        ellipsis=options.get("ellipsis", False),
        collectionId=options.get("collectionId", None),
        style=style,
    )


@pr.Component
def OreCaption(content="", role="neutral", emphasis="dimmer", style=None, **options):
    """Secondary/helper text (`7.0` logical px / `10.0` lineHeight, `#d0d1d4` on dark rows)."""
    col = options.get("color", None)
    if col is None and role == "neutral" and emphasis == "dimmer":
        col = palette_color("secondary_grey")
    return OreText(
        content=content,
        variant=options.get("variant", "body"),
        role=role,
        emphasis=emphasis,
        color=col,
        align=options.get("align", None),
        shadow=options.get("shadow", None),
        fontFamily=options.get("fontFamily", None),
        lineHeight=options.get("lineHeight", None),
        singleLine=options.get("singleLine", False),
        ellipsis=options.get("ellipsis", False),
        collectionId=options.get("collectionId", None),
        style=style,
    )


@pr.Component
def OreLabel(content="", required=False, disabled=False, style=None, **options):
    """Row / form field title (`8.0` logical px / `10.0` lineHeight, `#ffffff` or `#d0d1d4` disabled)."""
    color_override = options.get("color", None)
    role = options.get("role", "neutral")
    resolved_color = coerce_color(color_override)
    if resolved_color is None:
        resolved_color = palette_color("secondary_grey" if disabled else "white")

    label_el = OreText(
        content=content,
        variant=options.get("variant", "row_title"),
        role=role,
        color=resolved_color,
        align=options.get("align", None),
        singleLine=options.get("singleLine", False),
        ellipsis=options.get("ellipsis", False),
        style=None if required else style,
    )
    if not required:
        return label_el

    row_style = merge_style(
        pr.Style(
            flexDirection=pr.FlexDirection.row,
            alignItems=pr.AlignItems.center,
            flexShrink=0,
            gap=2.0,
        ),
        style,
    )
    return pr.Panel(
        style=row_style,
        children=[
            label_el,
            OreText(content="*", variant="row_title", color=palette_color("destructive_red")),
        ],
    )
