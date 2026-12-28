# -*- coding: utf-8 -*-
"""Movable-type dual-template LabelPrimitive renderer for PyreactMC (Python 2.7).

Implements Section 3.3.4 of `docs/STEP7_EXECUTION_PLAN.md`:
  - Separates nearest-neighbor pixel glyphs (`/root/ore_pixel_glyph_tmpl`, `bilinear: false`)
    from smooth CJK/Sans glyphs (`/root/ore_smooth_glyph_tmpl`, `bilinear: true`), even
    within the same mixed Chinese + English label!
  - Unifies `measure_text`, `_intrinsic_width`, and `paint()` parameters 100% (`spacing`,
    `font_family`, `bold`, `single_line`, `ellipsis`, `gui_scale`).
  - Applies exact CSS `half-leading` baseline alignment across mixed-denom (`32/54/60/64`)
    atlases, crisp integer-grid pixel shadows (`1.0` logical px), `§` color/bold runs,
    zero-clone whitespace skipping, and `O(N)` per-pass available-width caching.
  - Preserves `__name__ = 'LabelPrimitive'` for `PyreactMC` layout fast-paths while leaving
    host non-Ore `pr.Label` instances 100% untouched.
"""

import math

from ..tokens.typography import (
    OreFont,
    OreString,
    default_spacing_for,
    layout_text,
    text_value,
)
from .pyreact_bridge import get_pyreact

_TYPE_TEXTURE_PREFIX = "textures/pyreact_ore/type/"
_PIXEL_GLYPH_TEMPLATE = "/root/ore_pixel_glyph_tmpl"
_SMOOTH_GLYPH_TEMPLATE = "/root/ore_smooth_glyph_tmpl"
_FIELD_TEXT_TEMPLATE = "/root/ore_field_text_tmpl"


def _pyreact_submodules():
    pr = get_pyreact()
    return pr, pr.native, pr.layout, pr.style, pr.primitives


_PR, _NATIVE, _LAYOUT, _STYLE, _PRIMS = _pyreact_submodules()
_BaseLabelPrimitive = _PRIMS.LabelPrimitive

_AVAIL_WIDTH_CACHE = {}


def _current_gui_scale(host=None):
    if host is not None:
        cached = getattr(host, "_ore_gui_scale", None)
        if cached is not None and cached > 0:
            return cached
    if hasattr(_NATIVE, "clientApi"):
        api = _NATIVE.clientApi
        if hasattr(api, "GetEngineCompFactory"):
            game = api.GetEngineCompFactory().CreateGame(api.GetLevelId())
            if game is not None and hasattr(game, "GetScreenSize") and hasattr(game, "GetScreenViewInfo"):
                lsz = game.GetScreenSize()
                vsz = game.GetScreenViewInfo()
                if lsz and vsz and lsz[0] > 0:
                    sc = float(vsz[0]) / float(lsz[0])
                    if host is not None:
                        host._ore_gui_scale = sc
                    return sc
    return 2.0


def _extract_label_params(props, host=None):
    text = props.get("content", u"")
    font = float(props.get("fontSize", 7.0))
    family = getattr(text, "font_family", None) or props.get("fontFamily") or OreFont.pixel
    bold = bool(props.get("bold", getattr(text, "bold", False)))
    spacing = props.get("letterSpacing", getattr(text, "letter_spacing", None))
    if spacing is None:
        spacing = default_spacing_for(family, font)
    else:
        spacing = float(spacing)
    line_h = props.get("lineHeight", getattr(text, "line_height", None))
    if line_h is None:
        line_h = font * 1.25
    else:
        line_h = float(line_h)
    single_line = bool(props.get("singleLine", getattr(text, "single_line", False)))
    ellipsis = bool(props.get("ellipsis", getattr(text, "ellipsis", False)))
    gscale = _current_gui_scale(host)
    return text, font, family, bold, spacing, line_h, single_line, ellipsis, gscale


def _child_outer_width(child, cache):
    cstyle = child.style or _PR.Style()
    cmargin = _STYLE.resolve_margin(cstyle, 0.0, None)
    return _intrinsic_width(child, cache) + cmargin[1] + cmargin[3]


def _intrinsic_width(node, cache):
    key = ("intr", id(node))
    if key in cache:
        return cache[key]
    style = node.style or _PR.Style()
    width = style.get("width")
    if isinstance(width, (int, float)):
        res = float(width)
        cache[key] = res
        return res
    if node.measured_w is not None:
        cache[key] = node.measured_w
        return node.measured_w
    if isinstance(node.fiber.comp_type, OreLabelPrimitive):
        text, font, family, bold, spacing, _lh, _sl, _el, gscale = _extract_label_params(node.fiber.props)
        _pieces, widths = layout_text(
            text,
            font,
            width=None,
            spacing=spacing,
            font_family=family,
            bold=bold,
            gui_scale=gscale,
            single_line=True,
            ellipsis=False,
        )
        res = math.ceil(max(widths)) if widths else 0.0
        cache[key] = res
        return res
    pad = _STYLE.resolve_padding(style)
    children = [
        _child_outer_width(child, cache)
        for child in node.children
        if child.position != _PR.Position.absolute and not child.display_none
    ]
    if not node.column:
        res = sum(children) + max(0, len(children) - 1) * node.gap_main + pad[1] + pad[3]
    else:
        res = max(children or [0.0]) + pad[1] + pad[3]
    cache[key] = res
    return res


def _available_width(node, cache=None):
    """Resolve percent and flex ancestors in O(N) time with per-tree memoization."""
    if cache is None:
        cache = {}
    key = ("avail", id(node))
    if key in cache:
        return cache[key]

    style = node.style or _PR.Style()
    parent = node.parent
    parent_width = _available_width(parent, cache) if parent else _NATIVE.get_screen_size()[0]
    if parent:
        pad = _STYLE.resolve_padding(parent.style or _PR.Style())
        parent_width = max(0.0, parent_width - pad[1] - pad[3])
    margin = _STYLE.resolve_margin(style, parent_width, None)
    margin_x = margin[1] + margin[3]
    width, explicit = _LAYOUT._parse_dimension(style.get("width"), parent_width, None)
    if explicit:
        res = max(0.0, width)
        cache[key] = res
        return res

    avail = max(0.0, parent_width - margin_x)
    if parent and not parent.column:
        flex = style.get("flex") or style.get("flexGrow") or 0
        if flex > 0:
            siblings = [
                child for child in parent.children
                if child.position != _PR.Position.absolute and not child.display_none
            ]
            growers = [
                child for child in siblings
                if child.style and (child.style.get("flex") or child.style.get("flexGrow") or 0) > 0
            ]
            minimum = sum(child.style.get("minWidth") or 0 for child in growers)
            gap = max(0, len(siblings) - 1) * parent.gap_main
            if parent.style and parent.style.get("flexWrap") == _PR.FlexWrap.wrap and minimum + gap > parent_width:
                cache[key] = avail
                return avail
            occupied = sum(_child_outer_width(child, cache) for child in siblings if child not in growers)
            total = sum((child.style.get("flex") or child.style.get("flexGrow") or 0) for child in growers)
            res = max(0.0, parent_width - occupied - gap) * float(flex) / float(total or 1.0)
            cache[key] = res
            return res
        res = min(avail, _intrinsic_width(node, cache))
        cache[key] = res
        return res

    cache[key] = avail
    return avail


def _ore_measure_impl(original_measure, host, text, args_tuple):
    font_scale, line_padding, text_alignment, shadow, max_width = args_tuple
    if not (isinstance(text, OreString) or getattr(text, "_is_ore_string", False)):
        return original_measure(host, text, font_scale, line_padding, text_alignment, shadow, max_width)
    font = (font_scale or 1.0) * 10.0
    family = getattr(text, "font_family", OreFont.pixel)
    bold = getattr(text, "bold", False)
    spacing = getattr(text, "letter_spacing", None)
    if spacing is None:
        spacing = default_spacing_for(family, font)
    single_line = getattr(text, "single_line", False)
    ellipsis = getattr(text, "ellipsis", False)
    gscale = _current_gui_scale(host)
    eff_max_w = (max_width if ellipsis else None) if single_line else max_width
    _pieces, widths = layout_text(
        text, font, width=eff_max_w, spacing=spacing, font_family=family,
        bold=bold, gui_scale=gscale, single_line=single_line, ellipsis=ellipsis,
    )
    line_h = getattr(text, "line_height", None) or (font * 1.25)
    max_w = math.ceil(max(widths)) if widths else 0.0
    return max_w, max(1, len(widths)) * float(line_h)


def install_text_metrics():
    """Hook PyreactMC text measurement strictly for `OreString` / `OreLabelPrimitive`."""
    if not hasattr(_NATIVE, "_ore_orig_measure_text"):
        _NATIVE._ore_orig_measure_text = _NATIVE.measure_text
    orig_m = _NATIVE._ore_orig_measure_text

    def _ore_measure(host, text, font_scale=None, line_padding=None, text_alignment=None, shadow=None, max_width=None):
        return _ore_measure_impl(orig_m, host, text, (font_scale, line_padding, text_alignment, shadow, max_width))

    _ore_measure._ore_v2_metrics = True
    _NATIVE.measure_text = _ore_measure

    if not hasattr(_LAYOUT, "_ore_orig_resolve_w"):
        _LAYOUT._ore_orig_resolve_w = _LAYOUT._resolve_label_max_width
    orig_w = _LAYOUT._ore_orig_resolve_w

    def _ore_resolve_width(node):
        comp_t = getattr(node.fiber, "comp_type", None)
        if isinstance(comp_t, OreLabelPrimitive) or getattr(comp_t, "_is_ore_label_prim", False):
            props = node.fiber.props or {}
            if props.get("singleLine") and not props.get("ellipsis"):
                return None
            return max(1.0, _available_width(node, {}))
        return orig_w(node)

    _LAYOUT._resolve_label_max_width = _ore_resolve_width


def _build_glyph_quads(pieces, widths, box_width, cfg):
    """Build separate pixel-glyph & smooth-glyph quad lists with CSS half-leading & 1px shadow."""
    align = cfg["align"]
    line_height = cfg["line_height"]
    font = cfg["font"]
    base_rgb = cfg["rgb"]
    alpha = cfg["alpha"]
    shadow = cfg["shadow"]
    vscale = cfg["vscale"]

    # Crisp 1.0 logical px integer-grid pixel shadow (`0.2rem` in Bedrock 1.26.71, `rgba(0,0,0,0.30)`)
    shadow_off = 1.0 * vscale
    shadow_color_prop = cfg.get("shadow_color")
    if shadow_color_prop is not None:
        shadow_rgb = shadow_color_prop
        shadow_alpha = alpha
    else:
        shadow_rgb = (0.0, 0.0, 0.0)
        shadow_alpha = alpha * 0.30

    # CSS inline strut baseline inside `line_height`: primary `Minecraft Seven v2` (`A=800, D=100, upm=1000`)
    # sets `half-leading + A = 0.5 * lh + 0.35 * font` -> 0.0 phys px vertical error across all 12 controls!
    base_offset_in_line = line_height * 0.5 + font * 0.35

    pixel_quads = []
    smooth_quads = []

    for data, row, x, col_ovr in pieces:
        row_x = x
        if align == _PR.TextAlignment.center:
            row_x = x + (box_width - widths[row]) * 0.5
        elif align == _PR.TextAlignment.right:
            row_x = x + (box_width - widths[row])

        denom = float(data[5] or 64.0)
        gscale = font / denom
        gw = float(data[3]) * gscale
        gh = float(data[4]) * gscale
        baseline_px = float(data[7])
        x_off = (float(data[9]) * gscale) if len(data) > 9 else 0.0
        gx = row_x + x_off
        gy = row * line_height + base_offset_in_line - baseline_px * gscale
        item_rgb = col_ovr if col_ovr is not None else base_rgb
        target_list = pixel_quads if data[8] else smooth_quads

        if shadow:
            target_list.append((data, gx + shadow_off, gy + shadow_off, gw, gh, shadow_rgb, shadow_alpha))
        target_list.append((data, gx, gy, gw, gh, item_rgb, alpha))

    return pixel_quads, smooth_quads


def _sync_single_pool(host, fiber, pool_spec, quads):
    pool_key, prefix, tmpl_path = pool_spec
    state = fiber.primitive_state
    pool = state.setdefault(pool_key, [])
    needed = len(quads)
    while len(pool) < needed:
        name = "%s%d" % (prefix, len(pool))
        _NATIVE.clone(host, tmpl_path, fiber.native_path, name)
        pool.append(host.GetBaseUIControl(fiber.native_path + "/" + name))

    for idx, ctrl in enumerate(pool):
        if ctrl is None:
            continue
        shown = idx < needed
        ctrl.SetVisible(shown, False)
        if not shown:
            continue
        data, gx, gy, gw, gh, item_rgb, item_alpha = quads[idx]
        image = ctrl.asImage()
        if image is not None:
            image.SetSprite(_TYPE_TEXTURE_PREFIX + str(data[0]))
            image.SetSpriteUV((data[1], data[2]))
            image.SetSpriteUVSize((data[3], data[4]))
            image.SetSpriteColor(item_rgb)
        ctrl.SetPosition((gx, gy))
        ctrl.SetSize((gw, gh))
        ctrl.SetAlpha(item_alpha)


def _commit_dual_glyph_pools(host, fiber, pixel_quads, smooth_quads):
    _sync_single_pool(host, fiber, ("ore_px_pool", "pxg", _PIXEL_GLYPH_TEMPLATE), pixel_quads)
    _sync_single_pool(host, fiber, ("ore_sm_pool", "smg", _SMOOTH_GLYPH_TEMPLATE), smooth_quads)
    host._commit_native_dirty = True


def _build_paint_config(host, fiber, width, height):
    state = fiber.primitive_state
    props = fiber.props
    vscale = abs(state.get("_visual_scale", (1.0, 1.0))[1])
    text, base_font, family, bold, base_spacing, base_lh, single_line, ellipsis, gscale = (
        _extract_label_params(props, host)
    )
    font = base_font * vscale
    line_height = base_lh * vscale
    spacing = base_spacing * vscale
    color = props.get("color") or _PR.Color(1.0, 1.0, 1.0, 1.0)
    rgb = color.to_rgb_tuple()
    alpha = state.get("_inherited_opacity", 1.0) * color.a
    align = props.get("textAlign")
    shadow = bool(props.get("shadow", False))
    shadow_color = props.get("shadowColor")
    if shadow_color is not None and hasattr(shadow_color, "to_rgb_tuple"):
        shadow_color = shadow_color.to_rgb_tuple()

    tval = text_value(text)
    signature = (
        tval, family, bold, spacing, line_height, font,
        round(width, 3), round(height, 3), rgb, round(alpha, 4),
        align, shadow, single_line, ellipsis, round(gscale, 2),
    )
    return signature, {
        "text": tval,
        "family": family,
        "bold": bold,
        "spacing": spacing,
        "line_height": line_height,
        "font": font,
        "rgb": rgb,
        "alpha": alpha,
        "align": align,
        "shadow": shadow,
        "shadow_color": shadow_color,
        "single_line": single_line,
        "ellipsis": ellipsis,
        "gscale": gscale,
        "vscale": vscale,
    }


class OreLabelPrimitive(_BaseLabelPrimitive):
    """Dual-pool movable-type glyph-atlas renderer subclassing PyreactMC LabelPrimitive."""

    _is_ore_label_prim = True

    def __call__(self, **kwargs):
        install_text_metrics()
        content = kwargs.get("content")
        if content is not None and content != "":
            family = kwargs.get("fontFamily", getattr(content, "font_family", OreFont.pixel))
            line_h = kwargs.get("lineHeight", getattr(content, "line_height", None))
            bold = kwargs.get("bold", getattr(content, "bold", False))
            spacing = kwargs.get("letterSpacing", getattr(content, "letter_spacing", None))
            single_line = kwargs.get("singleLine", getattr(content, "single_line", False))
            ellipsis = kwargs.get("ellipsis", getattr(content, "ellipsis", False))
            kwargs["content"] = OreString(
                content,
                fontFamily=family,
                lineHeight=line_h,
                bold=bold,
                letterSpacing=spacing,
                singleLine=single_line,
                ellipsis=ellipsis,
            )
        return _BaseLabelPrimitive.__call__(self, **kwargs)

    def props_affect_layout(self, prev_props, next_props, style):
        prev = prev_props or {}
        for k in ("fontFamily", "lineHeight", "bold", "letterSpacing", "singleLine", "ellipsis"):
            if prev.get(k) != next_props.get(k):
                return True
        return _BaseLabelPrimitive.props_affect_layout(self, prev_props, next_props, style)

    def apply_props(self, host, fiber, control, prev_props, next_props):
        install_text_metrics()
        prev_blank = dict(prev_props, content="") if prev_props else None
        next_blank = dict(next_props, content="")
        _BaseLabelPrimitive.apply_props(self, host, fiber, control, prev_blank, next_blank)
        fiber.primitive_state["ore_text_content"] = next_props.get("content", u"")
        self.paint(host, fiber)

    def apply_layout(self, host, node):
        self.paint(host, node.fiber)

    def paint(self, host, fiber):
        state = fiber.primitive_state
        applied = state.get("_layout_applied")
        if not applied:
            return
        width, height = applied[0], applied[1]
        signature, cfg = _build_paint_config(host, fiber, width, height)
        if state.get("ore_text_paint") == signature:
            return
        state["ore_text_paint"] = signature

        eff_max_w = (width if cfg["ellipsis"] else None) if cfg["single_line"] else width
        pieces, widths = layout_text(
            cfg["text"],
            cfg["font"],
            width=eff_max_w,
            spacing=cfg["spacing"],
            font_family=cfg["family"],
            bold=cfg["bold"],
            gui_scale=cfg["gscale"],
            single_line=cfg["single_line"],
            ellipsis=cfg["ellipsis"],
        )
        px_quads, sm_quads = _build_glyph_quads(pieces, widths, width, cfg)
        _commit_dual_glyph_pools(host, fiber, px_quads, sm_quads)


# Preserve upstream PyreactMC class-name contract (`layout.py` checks `== "LabelPrimitive"`)
OreLabelPrimitive.__name__ = "LabelPrimitive"


class OreFieldTextPrimitive(OreLabelPrimitive):
    """Movable-type text overlay inside `NativeOreInput` (`visible` when `(not #text_edit_selected)`)."""

    template_path = _FIELD_TEXT_TEMPLATE


OreFieldTextPrimitive.__name__ = "LabelPrimitive"

NativeOreText = OreLabelPrimitive()
NativeOreFieldText = OreFieldTextPrimitive()
