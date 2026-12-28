# -*- coding: utf-8 -*-
"""Ore UI v2 Semantic Theme & Editor Theme resolver (Python 2.7, client-side)."""

from ..tokens.assets_catalog import (
    NINE_SLICES,
    TEXTURES,
    THEME_NINE_SLICE_TOKENS,
    get_nineslice_lrtb,
    get_texture_path,
)
from ..tokens.colors import EDITOR_THEMES, PALETTE, SEMANTIC_COLLECTIONS
from .pyreact_bridge import get_pyreact

_ACTIVE_COLLECTION_ID = ["vanilla"]
_ACTIVE_EDITOR_THEME_ID = ["minecraft:editor:theme:dark"]
_COLOR_CACHE = {}

_EMPHASIS_PROPS = frozenset(("text", "icon", "border", "caret"))


def rgba_to_color(rgba_tuple, alpha_override=None):
    """Convert an (r, g, b, a) tuple into a cached PyreactMC Color instance."""
    if rgba_tuple is None:
        rgba_tuple = PALETTE["white"]
    if alpha_override is not None:
        key = (rgba_tuple[0], rgba_tuple[1], rgba_tuple[2], float(alpha_override))
    else:
        key = (
            rgba_tuple[0],
            rgba_tuple[1],
            rgba_tuple[2],
            rgba_tuple[3] if len(rgba_tuple) >= 4 else 1.0,
        )
    cached = _COLOR_CACHE.get(key)
    if cached is not None:
        return cached
    pr = get_pyreact()
    col = pr.Color(key[0], key[1], key[2], key[3])
    _COLOR_CACHE[key] = col
    return col


def palette_color(name, alpha=None):
    """Return a PyreactMC Color from Ore UI core PALETTE."""
    return rgba_to_color(PALETTE.get(name, PALETTE["white"]), alpha)


def set_active_theme(collection_id):
    """Set active global semantic token collection ('vanilla', 'realms', 'marketplace', ...)."""
    if collection_id in SEMANTIC_COLLECTIONS:
        _ACTIVE_COLLECTION_ID[0] = collection_id


def get_active_theme():
    return _ACTIVE_COLLECTION_ID[0]


def set_active_editor_theme(theme_id):
    """Set active Editor theme ID ('minecraft:editor:theme:dark', ':light', ':redstone', ':high_contrast')."""
    if theme_id in EDITOR_THEMES:
        _ACTIVE_EDITOR_THEME_ID[0] = theme_id


def get_active_editor_theme():
    return _ACTIVE_EDITOR_THEME_ID[0]


def _lookup_in_collection(col, role, prop, state, emphasis):
    if col is None:
        return None
    color_map = col.get("color")
    if not color_map:
        return None
    role_map = color_map.get(role)
    if not role_map:
        return None
    prop_node = role_map.get(prop)
    if not prop_node:
        return None
    if prop in _EMPHASIS_PROPS:
        emph_node = prop_node.get(emphasis)
        if emph_node is None:
            emph_node = prop_node.get("regular")
        if emph_node is None:
            return None
        val = emph_node.get(state)
        if val is None:
            val = emph_node.get("default")
        return val
    val = prop_node.get(state)
    if val is None:
        val = prop_node.get("default")
    return val


def resolve_semantic_rgba(role, prop, state="default", emphasis="regular",
                          collection_id=None, fallback=None):
    """Resolve exact RGBA tuple (or bevel dict {top, bottom}) from Bedrock 1.26.71 collections."""
    cid = collection_id if collection_id is not None else _ACTIVE_COLLECTION_ID[0]
    col = SEMANTIC_COLLECTIONS.get(cid)
    val = _lookup_in_collection(col, role, prop, state, emphasis)
    if val is None and cid != "vanilla":
        val = _lookup_in_collection(
            SEMANTIC_COLLECTIONS.get("vanilla"), role, prop, state, emphasis)
    if val is None:
        return fallback
    return val


def resolve_semantic_color(role, prop, state="default", emphasis="regular",
                           collection_id=None, fallback_palette="white"):
    """Resolve a PyreactMC Color from Bedrock 1.26.71 semantic token collections."""
    val = resolve_semantic_rgba(role, prop, state, emphasis, collection_id)
    if isinstance(val, tuple):
        return rgba_to_color(val)
    return palette_color(fallback_palette)


def resolve_bevel_colors(role, prop="bevel", state="default",
                         collection_id=None, reversed_dir=False):
    """Resolve (top_left_color, bottom_right_color) PyreactMC Color pair for Ore UI bevel/specular."""
    val = resolve_semantic_rgba(role, prop, state, "regular", collection_id)
    if isinstance(val, dict):
        top_c = rgba_to_color(val.get("top", PALETTE["transparent"]))
        bot_c = rgba_to_color(val.get("bottom", PALETTE["transparent"]))
        if reversed_dir:
            return (bot_c, top_c)
        return (top_c, bot_c)
    tr = palette_color("transparent")
    return (tr, tr)


def resolve_editor_color(prop_name, theme_id=None, fallback_palette="bg_dark"):
    """Resolve a PyreactMC Color from the active Editor theme (52 tokens)."""
    tid = theme_id if theme_id is not None else _ACTIVE_EDITOR_THEME_ID[0]
    theme = EDITOR_THEMES.get(tid)
    if theme is None:
        theme = EDITOR_THEMES.get("minecraft:editor:theme:dark")
    if theme is not None:
        rgba = theme["colors"].get(prop_name)
        if rgba is not None:
            return rgba_to_color(rgba)
    return palette_color(fallback_palette)


def resolve_nineslice(canonical_id_or_alias):
    """Return (modsdk_src, lrtb_tuple) for a 9-slice asset, or (None, None)."""
    src = get_texture_path(canonical_id_or_alias)
    if src is None:
        return (None, None)
    lrtb = get_nineslice_lrtb(canonical_id_or_alias)
    return (src, lrtb)


def resolve_theme_nineslice(selector, token_prefix):
    """Look up a scoped Bedrock CSS 9-slice token group (e.g. ('.menus', '--button'))."""
    spec = THEME_NINE_SLICE_TOKENS.get((selector, token_prefix))
    if spec is None:
        return (None, None)
    return (spec["src"], spec["slice_lrtb"])


def has_texture(canonical_id):
    return canonical_id in TEXTURES


def has_nineslice(canonical_id):
    return canonical_id in NINE_SLICES
