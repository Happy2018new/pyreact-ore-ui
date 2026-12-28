# -*- coding: utf-8 -*-
"""Ore UI v2 dual-weight, dual-tier & multi-family typography layout engine (Python 2.7).

Aligns 1:1 with Bedrock 1.26.71 Official Harness (`1.0 rem == 5.0` logical px):
  - Pixel Latin/Emoji families (`bilinear: false`): `pixel` (`Minecraft Seven v2`),
    `pixel_v4` (`Minecraft-Seven-v4`), `pixel_perfect` (`Minecraft Seven Pixel Perfect`
    Regular & Bold), `ten` (`Minecraft Ten v2`), `heading` (`Minecraft Five v3` & Bold),
    plus `Minecraft Legacy Emoji` (`U+E000..U+E2FF`).
  - Smooth CJK & Sans (`bilinear: true`): Tier-1 `32px` + `64px` (`Regular` + `Bold`)
    auto-selected by target physical glyph height `font_logical * gui_scale`, plus
    lazy-loaded Tier-2 `32px` rare CJK fallback.
  - Supports `§0`..`§f` / `§l` / `§r` formatting codes, CJK punctuation kinshoku
    line-breaking, single-line `ellipsis` (`…`) truncation, and zero-quad whitespace.
"""
from __future__ import unicode_literals

from ._font_atlas import ATLAS_BUNDLE


class OreFont(object):
    pixel = "pixel"
    pixel_v4 = "pixel_v4"
    pixel_perfect = "pixel_perfect"
    ten = "ten"
    heading = "heading"
    body = "body"


CLOSING = frozenset("，。！？；：、）》】」』…,.!?;:%）]")
OPENING = frozenset("（《【「『([")
WHITESPACE = frozenset((" ", "\t", "\u3000"))

# Minecraft `§` Formatting Code RGB palette (0.0 .. 1.0)
MC_FORMAT_COLORS = {
    "0": (0.0, 0.0, 0.0),
    "1": (0.0, 0.0, 0.6667),
    "2": (0.0, 0.6667, 0.0),
    "3": (0.0, 0.6667, 0.6667),
    "4": (0.6667, 0.0, 0.0),
    "5": (0.6667, 0.0, 0.6667),
    "6": (1.0, 0.6667, 0.0),
    "7": (0.6667, 0.6667, 0.6667),
    "8": (0.3333, 0.3333, 0.3333),
    "9": (0.3333, 0.3333, 1.0),
    "a": (0.3333, 1.0, 0.3333),
    "b": (0.3333, 1.0, 1.0),
    "c": (1.0, 0.3333, 0.3333),
    "d": (1.0, 0.3333, 1.0),
    "e": (1.0, 1.0, 0.3333),
    "f": (1.0, 1.0, 1.0),
}

# Exact Bedrock 1.26.71 typography variants verified against `:4173/harness/` live DOM (`rem * 5.0`)
TYPOGRAPHY = {
    "header1": {
        "font_size": 16.0,
        "line_padding": 2.0,
        "line_height": 20.0,
        "letter_spacing": 0.2,
        "bold": False,
        "shadow": False,
        "rem": 3.2,
        "font_family": OreFont.ten,
    },
    "header2": {
        "font_size": 13.0,
        "line_padding": 2.0,
        "line_height": 16.0,
        "letter_spacing": 0.2,
        "bold": False,
        "shadow": False,
        "rem": 2.6,
        "font_family": OreFont.ten,
    },
    "header3": {
        "font_size": 11.0,
        "line_padding": 1.5,
        "line_height": 14.0,
        "letter_spacing": 0.2,
        "bold": False,
        "shadow": False,
        "rem": 2.2,
        "font_family": OreFont.ten,
    },
    "header4": {
        "font_size": 10.0,
        "line_padding": 1.0,
        "line_height": 12.0,
        "letter_spacing": 0.2,
        "bold": False,
        "shadow": False,
        "rem": 2.0,
        "font_family": OreFont.ten,
    },
    "header5": {
        "font_size": 9.0,
        "line_padding": 1.0,
        "line_height": 11.0,
        "letter_spacing": 0.2,
        "bold": False,
        "shadow": False,
        "rem": 1.8,
        "font_family": OreFont.pixel_perfect,
    },
    "title": {
        "font_size": 10.0,
        "line_padding": 1.0,
        "line_height": 12.0,
        "letter_spacing": 0.2,
        "bold": False,
        "shadow": False,
        "rem": 2.0,
        "font_family": OreFont.ten,
    },
    "cta": {
        "font_size": 10.0,
        "line_padding": 1.0,
        "line_height": 12.0,
        "letter_spacing": 0.2,
        "bold": False,
        "shadow": False,
        "rem": 2.0,
        "font_family": OreFont.ten,
    },
    "subtitle": {
        "font_size": 8.0,
        "line_padding": 1.0,
        "line_height": 10.0,
        "letter_spacing": 0.2,
        "bold": False,
        "shadow": False,
        "rem": 1.6,
        "font_family": OreFont.pixel,
    },
    "row_title": {
        "font_size": 8.0,
        "line_padding": 1.0,
        "line_height": 10.0,
        "letter_spacing": 0.2,
        "bold": False,
        "shadow": False,
        "rem": 1.6,
        "font_family": OreFont.pixel,
    },
    "button": {
        "font_size": 8.0,
        "line_padding": 1.0,
        "line_height": 10.0,
        "letter_spacing": 0.2,
        "bold": False,
        "shadow": False,
        "rem": 1.6,
        "font_family": OreFont.pixel,
    },
    "body": {
        "font_size": 7.0,
        "line_padding": 1.5,
        "line_height": 10.0,
        "letter_spacing": 0.175,
        "bold": False,
        "shadow": False,
        "rem": 1.4,
        "font_family": OreFont.pixel,
    },
    "body_sans": {
        "font_size": 7.0,
        "line_padding": 1.5,
        "line_height": 10.0,
        "letter_spacing": 0.1,
        "bold": False,
        "shadow": False,
        "rem": 1.4,
        "font_family": OreFont.body,
    },
    "body_bold": {
        "font_size": 8.0,
        "line_padding": 1.0,
        "line_height": 10.0,
        "letter_spacing": 0.2,
        "bold": True,
        "shadow": False,
        "rem": 1.6,
        "font_family": OreFont.pixel,
    },
    "caption": {
        "font_size": 6.0,
        "line_padding": 1.0,
        "line_height": 8.0,
        "letter_spacing": 0.15,
        "bold": False,
        "shadow": False,
        "rem": 1.2,
        "font_family": OreFont.pixel,
    },
    "caption_short": {
        "font_size": 6.0,
        "line_padding": 0.5,
        "line_height": 7.5,
        "letter_spacing": 0.15,
        "bold": False,
        "shadow": False,
        "rem": 1.2,
        "font_family": OreFont.pixel,
    },
    "tag": {
        "font_size": 6.0,
        "line_padding": 0.0,
        "line_height": 7.5,
        "letter_spacing": 0.15,
        "bold": False,
        "shadow": False,
        "rem": 1.2,
        "font_family": OreFont.pixel,
    },
    "numeric": {
        "font_size": 7.0,
        "line_padding": 0.0,
        "line_height": 9.0,
        "letter_spacing": 0.175,
        "bold": False,
        "shadow": False,
        "rem": 1.4,
        "font_family": OreFont.pixel,
    },
    "item_count": {
        "font_size": 7.0,
        "line_padding": 0.0,
        "line_height": 8.0,
        "letter_spacing": 0.15,
        "bold": False,
        "shadow": True,
        "rem": 1.4,
        "font_family": OreFont.pixel_v4,
    },
}


def get_typography_spec(variant):
    """Return typography dict for `variant`, falling back to `body`."""
    return TYPOGRAPHY.get(variant, TYPOGRAPHY["body"])


def default_spacing_for(font_family, font_size):
    """Official CSS letter-spacing: `0.04rem` = `0.025 * font_size` on 8px pixel fonts."""
    if font_family == OreFont.body:
        return 0.0
    return float(font_size) * 0.025


_UNICODE_TYPE = type("")
_RARE_CACHE = [None]


def _get_rare_glyphs():
    cached = _RARE_CACHE[0]
    if cached is not None:
        return cached
    from . import _rare_font_atlas
    _RARE_CACHE[0] = _rare_font_atlas.RARE_GLYPHS
    return _RARE_CACHE[0]


def text_value(value):
    """Decode text to unicode strictly at the glyph-layout boundary."""
    if isinstance(value, _UNICODE_TYPE):
        return value
    if value is None:
        return ""
    if isinstance(value, bytes):
        return value.decode("utf-8", "replace")
    return ("%s" % (value,)).encode("utf-8").decode("utf-8", "replace")


class OreString(_UNICODE_TYPE):
    """Unicode subtype carrying typography layout metadata across measure_text."""

    _is_ore_string = True

    def __new__(
        cls,
        value,
        fontFamily=OreFont.pixel,
        lineHeight=None,
        bold=False,
        letterSpacing=None,
        singleLine=False,
        ellipsis=False,
        guiScale=2.0,
    ):
        result = _UNICODE_TYPE.__new__(cls, text_value(value))
        result.font_family = fontFamily
        result.line_height = lineHeight
        result.bold = bool(bold)
        result.letter_spacing = letterSpacing
        result.single_line = bool(singleLine)
        result.ellipsis = bool(ellipsis)
        result.gui_scale = float(guiScale)
        return result


def characters(value):
    """Yield full Unicode codepoints cleanly even on narrow Python 2.7 UTF-16 builds."""
    index = 0
    total = len(value)
    while index < total:
        char = value[index]
        index += 1
        code = ord(char)
        if 0xD800 <= code <= 0xDBFF and index < total:
            nxt = ord(value[index])
            if 0xDC00 <= nxt <= 0xDFFF:
                char += value[index]
                index += 1
        yield char


def parse_formatted_tokens(u_val, base_bold=False):
    """Parse Minecraft `§` formatting codes into `(char, color_rgb_or_None, is_bold)` tokens."""
    chars = list(characters(u_val))
    out = []
    cur_color = None
    cur_bold = bool(base_bold)
    idx = 0
    n = len(chars)
    while idx < n:
        ch = chars[idx]
        if ch == "\u00a7" and idx + 1 < n:
            code = chars[idx + 1].lower()
            if code in MC_FORMAT_COLORS:
                cur_color = MC_FORMAT_COLORS[code]
                cur_bold = bool(base_bold)
                idx += 2
                continue
            if code == "l":
                cur_bold = True
                idx += 2
                continue
            if code == "r":
                cur_color = None
                cur_bold = bool(base_bold)
                idx += 2
                continue
            if code in ("o", "n", "m", "k"):
                idx += 2
                continue
        out.append((ch, cur_color, cur_bold))
        idx += 1
    return out


def _select_latin_table(font_family, bold):
    latin = ATLAS_BUNDLE.get("latin") or {}
    if font_family == OreFont.body:
        return latin.get("body_bold" if bold else "body_reg") or {}
    if font_family == OreFont.ten:
        return latin.get("ten") or {}
    if font_family == OreFont.heading:
        return latin.get("five_bold" if bold else "five_v3") or {}
    if font_family == OreFont.pixel_perfect:
        return latin.get("seven_pp_bold" if bold else "seven_pp") or {}
    if font_family == OreFont.pixel_v4:
        return latin.get("seven_pp_bold" if bold else "seven_v4") or {}
    # Default OreFont.pixel (`Minecraft Seven v2`, switching to `seven_pp_bold` when bold)
    return latin.get("seven_pp_bold" if bold else "seven_v2") or {}


def lookup_glyph(char, font_family=OreFont.pixel, bold=False, physical_px=24.0):
    """Resolve 9-tuple `[tex, u, v, w, h, denom, adv, base, is_pixel]` for `char`."""
    code = ord(char[0]) if len(char) == 1 else 0x10000
    latin = ATLAS_BUNDLE.get("latin") or {}

    # 1. Minecraft Legacy Emoji PUA (`U+E000..U+E2FF`)
    if 0xE000 <= code <= 0xF8FF:
        em = (latin.get("emoji") or {}).get(char)
        if em is not None:
            return em

    # 2. ASCII printable (`32..126`) -> selected Latin font family
    if 32 <= code < 0x7F:
        tbl = _select_latin_table(font_family, bold)
        entry = tbl.get(char)
        if entry is not None:
            return entry

    # 3. Tier-1 dual-tier (`32px` vs `64px`) & dual-weight (`reg` vs `bold`) CJK + UI symbols
    use_64 = float(physical_px) > 32.5
    eff_bold = bool(bold)
    if use_64:
        primary_cjk = ATLAS_BUNDLE.get("cjk64_bold" if eff_bold else "cjk64_reg") or {}
    else:
        primary_cjk = ATLAS_BUNDLE.get("cjk32_bold" if eff_bold else "cjk32_reg") or {}

    entry = primary_cjk.get(char)
    if entry is not None:
        return entry

    # Fallback across Tier-1 regular before lazy-loading Tier-2 rare CJK
    reg32 = ATLAS_BUNDLE.get("cjk32_reg") or {}
    entry = reg32.get(char)
    if entry is not None:
        return entry

    rare = _get_rare_glyphs()
    entry = rare.get(char)
    if entry is not None:
        return entry

    return reg32.get("\ufffd") or (latin.get("seven_v2") or {}).get("?") or [
        "cjk32_reg_000", 2, 2, 16, 46, 32, 16.0, 35, 0, 0
    ]


def _glyph_step(data, font_logical, spacing):
    denom = float(data[5] or 64.0)
    return float(data[6]) * (float(font_logical) / denom) + float(spacing)


def _resolve_layout_opts(value, font_f, opts):
    family = opts.get("font_family") or getattr(value, "font_family", None) or OreFont.pixel
    bold_opt = opts.get("bold")
    is_bold = getattr(value, "bold", False) if bold_opt is None else bool(bold_opt)
    gscale = float(opts.get("gui_scale") or getattr(value, "gui_scale", 2.0) or 2.0)
    is_single = bool(opts.get("single_line") or getattr(value, "single_line", False))
    use_ellipsis = bool(opts.get("ellipsis") or getattr(value, "ellipsis", False))
    spacing_opt = opts.get("spacing")
    if spacing_opt is None:
        explicit_ls = getattr(value, "letter_spacing", None)
        spacing = default_spacing_for(family, font_f) if explicit_ls is None else float(explicit_ls)
    else:
        spacing = float(spacing_opt)
    return family, is_bold, gscale, is_single, use_ellipsis, spacing


def _truncate_single_line_ellipsis(row0, widths, max_w, cfg):
    ell_data = lookup_glyph("\u2026", cfg["family"], cfg["bold"], cfg["physical_px"])
    ell_step = _glyph_step(ell_data, cfg["font_f"], 0.0)
    cur_w = widths[0]
    while row0 and cur_w + ell_step > max_w + 0.05:
        removed = row0.pop()
        cur_w = max(0.0, cur_w - removed[3])
    last_col = row0[-1][2] if row0 else None
    row0.append(("\u2026", ell_data, last_col, ell_step))
    widths[0] = cur_w + ell_step


def _emit_line_pieces(lines, spacing):
    pieces = []
    trimmed_widths = []
    for row_idx, line in enumerate(lines):
        x = 0.0
        for ch, data, col_ovr, step in line:
            if data is not None and ch not in WHITESPACE:
                pieces.append((data, row_idx, x, col_ovr))
            x += step
        if line and spacing > 0.0:
            x = max(0.0, x - spacing)
        trimmed_widths.append(x)
    return pieces, trimmed_widths


def layout_text(value, font, width=None, **opts):
    """Lay out `value` at `font` logical px into `(pieces, line_widths)`.

    Keyword options in `opts`: `spacing`, `font_family`, `bold`, `gui_scale`,
    `single_line`, `ellipsis`. Whitespace advances `x` without emitting quads.
    """
    u_val = text_value(value)
    font_f = float(font)
    family, is_bold, gscale, is_single, use_ellipsis, spacing = _resolve_layout_opts(
        value, font_f, opts
    )
    physical_px = font_f * gscale
    tokens = parse_formatted_tokens(u_val, base_bold=is_bold)

    lines = [[]]
    widths = [0.0]
    wrap_limit = None if is_single else width

    for ch, col_ovr, tok_bold in tokens:
        if ch == "\n":
            if not is_single:
                lines.append([])
                widths.append(0.0)
                continue
            ch = " "
        if ch == "\u3000":
            step, data = font_f + spacing, None
        elif ch in (" ", "\t"):
            sp_data = lookup_glyph(" ", family, tok_bold, physical_px)
            step = _glyph_step(sp_data, font_f, spacing) * (4.0 if ch == "\t" else 1.0)
            data = None
        else:
            data = lookup_glyph(ch, family, tok_bold, physical_px)
            step = _glyph_step(data, font_f, spacing)

        if wrap_limit and lines[-1] and widths[-1] + step > wrap_limit + max(0.001, wrap_limit * 0.0001):
            carry = []
            if ch in CLOSING or lines[-1][-1][0] in OPENING:
                popped = lines[-1].pop()
                widths[-1] = max(0.0, widths[-1] - popped[3])
                carry = [popped]
            lines.append(carry)
            widths.append(sum(item[3] for item in carry))

        lines[-1].append((ch, data, col_ovr, step))
        widths[-1] += step

    if is_single and use_ellipsis and width and width > 0.0 and lines and widths[0] > width + 0.05:
        _truncate_single_line_ellipsis(
            lines[0],
            widths,
            width,
            {"family": family, "bold": is_bold, "physical_px": physical_px, "font_f": font_f},
        )

    return _emit_line_pieces(lines, spacing)
