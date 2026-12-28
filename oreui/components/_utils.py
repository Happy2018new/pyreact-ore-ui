# -*- coding: utf-8 -*-
"""Internal layout, color & frame overlay helpers for Ore UI components (Python 2.7)."""

from ..core.pyreact_bridge import get_pyreact
from ..core.theme import palette_color, rgba_to_color
from ..tokens.colors import PALETTE

pr = get_pyreact()

WHITE_BG_SRC = "textures/ui/white_bg"
TRANSPARENT_SRC = "textures/pyreact_ore/skin/transparent"


def build_button_state_image(state_colors, state):
    """Build a PyreactMC Button state Image that never falls back to vanilla button_borderless_light."""
    col = state_colors.get(state, state_colors[pr.ButtonState.default])
    if col is None or col.a <= 0.001:
        return pr.Image(
            src=TRANSPARENT_SRC,
            style=pr.Style(width="100%", height="100%"),
        )
    return pr.Image(
        src=WHITE_BG_SRC,
        style=pr.Style(width="100%", height="100%"),
        color=col,
    )

_HEX_DIGITS = frozenset("0123456789abcdefABCDEF")

_INNER_STYLE_FIELDS = frozenset((
    "padding", "paddingHorizontal", "paddingVertical",
    "paddingTop", "paddingBottom", "paddingLeft", "paddingRight",
    "flexDirection", "alignItems", "justifyContent",
    "flexWrap", "alignContent",
    "gap", "rowGap", "columnGap",
))

_TEXT_ALIGN_MAP = {
    "left": pr.TextAlignment.left,
    "center": pr.TextAlignment.center,
    "right": pr.TextAlignment.right,
}


def _parse_hex_rgba(hex_str):
    body = hex_str[1:]
    if len(body) not in (6, 8):
        return None
    for ch in body:
        if ch not in _HEX_DIGITS:
            return None
    r = int(body[0:2], 16) / 255.0
    g = int(body[2:4], 16) / 255.0
    b = int(body[4:6], 16) / 255.0
    a = int(body[6:8], 16) / 255.0 if len(body) == 8 else 1.0
    return (r, g, b, a)


def coerce_color(value, fallback=None):
    """Convert Color, RGBA tuple, hex string, palette name, or 32-bit int into pr.Color."""
    if value is None:
        return fallback
    if isinstance(value, pr.Color):
        return value
    if isinstance(value, (tuple, list)):
        if len(value) >= 3:
            return rgba_to_color(tuple(value))
        return fallback
    if isinstance(value, (int, long)) and not isinstance(value, bool):
        return pr.Color(value)
    if isinstance(value, basestring):
        if value.startswith("#"):
            rgba = _parse_hex_rgba(value)
            if rgba is not None:
                return rgba_to_color(rgba)
        elif value in PALETTE:
            return palette_color(value)
    return fallback


def coerce_text_align(align):
    """Normalize text alignment to a PyreactMC TextAlignment enum value."""
    if align is None:
        return pr.TextAlignment.left
    return _TEXT_ALIGN_MAP.get(align, pr.TextAlignment.left)


def to_text_str(value):
    """Convert any scalar content to str without calling bare unicode()."""
    if value is None:
        return ""
    if isinstance(value, basestring):
        return value
    return str(value)


def merge_style(base_style, override_style):
    """Merge two optional PyreactMC Style instances safely."""
    if override_style is None:
        return base_style
    if base_style is None:
        return override_style
    return base_style.merge(override_style)


def split_container_style(user_style):
    """Split Style into (outer_frame_style, inner_content_style).

    PyreactMC positions `position: absolute` children relative to the parent's
    padding box, so bordered containers keep outer box sizing/margins/visuals
    on the outer frame (padding=0) and move padding/flex-children props inward.
    """
    if user_style is None:
        return (None, None)
    outer_vals = {}
    inner_vals = {}
    for key in user_style._set_keys:
        val = getattr(user_style, key)
        if key in _INNER_STYLE_FIELDS:
            inner_vals[key] = val
        else:
            outer_vals[key] = val
    outer = pr.Style(**outer_vals) if outer_vals else None
    inner = pr.Style(**inner_vals) if inner_vals else None
    return (outer, inner)


def normalize_children_list(children):
    """Return children as a flat Python list (empty list if None)."""
    if children is None:
        return []
    if isinstance(children, (list, tuple)):
        return list(children)
    return [children]


def _add_border_strips(layers, bw, border_col, z_index):
    layers.append(pr.Image(
        color=border_col,
        style=pr.Style(
            position=pr.Position.absolute,
            top=0.0, left=0.0, right=0.0, height=bw, zIndex=z_index,
        ),
    ))
    layers.append(pr.Image(
        color=border_col,
        style=pr.Style(
            position=pr.Position.absolute,
            bottom=0.0, left=0.0, right=0.0, height=bw, zIndex=z_index,
        ),
    ))
    layers.append(pr.Image(
        color=border_col,
        style=pr.Style(
            position=pr.Position.absolute,
            top=bw, bottom=bw, left=0.0, width=bw, zIndex=z_index,
        ),
    ))
    layers.append(pr.Image(
        color=border_col,
        style=pr.Style(
            position=pr.Position.absolute,
            top=bw, bottom=bw, right=0.0, width=bw, zIndex=z_index,
        ),
    ))


def _add_bevel_strips(layers, metrics, bevel_colors, z_index):
    bw, bv, lip = metrics
    top_col, bot_col = bevel_colors
    face_bottom = bw + lip
    if top_col is not None and top_col.a > 0.0:
        layers.append(pr.Image(
            color=top_col,
            style=pr.Style(
                position=pr.Position.absolute,
                top=bw, left=bw, right=bw, height=bv, zIndex=z_index,
            ),
        ))
        layers.append(pr.Image(
            color=top_col,
            style=pr.Style(
                position=pr.Position.absolute,
                top=bw + bv, bottom=face_bottom + bv, left=bw, width=bv,
                zIndex=z_index,
            ),
        ))
    if bot_col is not None and bot_col.a > 0.0:
        layers.append(pr.Image(
            color=bot_col,
            style=pr.Style(
                position=pr.Position.absolute,
                bottom=face_bottom, left=bw, right=bw, height=bv,
                zIndex=z_index,
            ),
        ))
        layers.append(pr.Image(
            color=bot_col,
            style=pr.Style(
                position=pr.Position.absolute,
                top=bw + bv, bottom=face_bottom + bv, right=bw, width=bv,
                zIndex=z_index,
            ),
        ))


def build_frame_overlays(metrics, colors_cfg, include_bg=True, z_base=1):
    """Build pixel-sharp Ore UI background, border, 3D bottom lip & bevel overlays.

    :param metrics: tuple ``(border_width, bevel_width, bottom_lip)``.
    :param colors_cfg: dict with keys ``bg``, ``border``, ``lip``, ``top_bevel``, ``bot_bevel``.
    :param include_bg: if False, omits the background fill (e.g. Button native states draw it).
    :param z_base: base zIndex for background/lip; borders/bevels use ``z_base + 1``.
    """
    bw, bv, lip = metrics
    layers = []
    bg_col = colors_cfg.get("bg")
    if include_bg and bg_col is not None and bg_col.a > 0.0:
        layers.append(pr.Image(
            color=bg_col,
            style=pr.Style(
                position=pr.Position.absolute,
                top=bw, left=bw, right=bw, bottom=bw + lip, zIndex=z_base,
            ),
        ))
    lip_col = colors_cfg.get("lip")
    if lip > 0.0 and lip_col is not None and lip_col.a > 0.0:
        layers.append(pr.Image(
            color=lip_col,
            style=pr.Style(
                position=pr.Position.absolute,
                bottom=bw, left=bw, right=bw, height=lip, zIndex=z_base,
            ),
        ))
    if bv > 0.0:
        _add_bevel_strips(
            layers,
            metrics,
            (colors_cfg.get("top_bevel"), colors_cfg.get("bot_bevel")),
            z_base + 1,
        )
    bd_col = colors_cfg.get("border")
    if bw > 0.0 and bd_col is not None and bd_col.a > 0.0:
        _add_border_strips(layers, bw, bd_col, z_base + 1)
    return layers
