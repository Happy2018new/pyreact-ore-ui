# -*- coding: utf-8 -*-
"""Ore UI v2 Media, Integer-Grid Pixel Icons, 9-Slice, Gradient & Protocol Media (Python 2.7)."""

from ..core._clip import NativeOreClipPanel
from ..core._image import OreImage as CoreImage
from ..core._motion import ICON_GLINT_DURATION_MS, mark_native_dirty, use_keyframe_timeline
from ..core._protocol_visuals import is_protocol_uri, resolve_protocol_fallback
from ..core._skins import get_skin, skin_image
from ..core.metrics import are_animations_enabled
from ..core.pyreact_bridge import get_pyreact
from ..core.theme import (
    palette_color,
    resolve_bevel_colors,
    resolve_nineslice,
    resolve_semantic_color,
)
from ..tokens.assets_catalog import (
    GIF_SPRITE_SHEETS,
    TEXTURES,
    get_gradient_path,
    get_texture_path,
    resolve_canonical_id,
)
from ..tokens.icons import (
    MENUS_ICONS,
    SETTINGS_TAB_ICONS,
    get_editor_icon,
    get_menu_icon,
)
from ..tokens.skins_manifest import SKINS
from ..tokens.spacing import LAYOUT
from ._utils import (
    build_frame_overlays,
    coerce_color,
    merge_style,
    normalize_children_list,
    split_container_style,
)

pr = get_pyreact()
_SPRITE_FRAMES_CACHE = {}

_MENUS_ICON_ALIASES = {
    "chevronUpIconSmall": "ChevronUp",
    "chevronUpIconMedium": "ChevronUp",
    "chevronDownIconSmall": "ChevronDown",
    "chevronDownIconMedium": "ChevronDown",
    "chevronLeftIconSmall": "ChevronLeft",
    "chevronLeftIconMedium": "ChevronLeft",
    "chevronRightIconSmall": "ChevronRight",
    "chevronRightIconMedium": "ChevronRight",
    "closeIcon": "Cross",
    "closeIconMedium": "Cross",
    "checkmarkIconMedium": "Checkmark",
    "informationIconMedium": "Information",
    "warningIcon": "Warning",
    "bellIcon": "Bell",
    "lockIcon": "Locked",
    "editIcon": "Edit",
    "externalLinkIcon": "ExternalLink",
    "Worlds": "World",
}


def _resolve_icon_asset(name, small, explicit_src):
    default_sz = int(LAYOUT["icon_sm"] if small else LAYOUT["icon_md"])
    if explicit_src is not None:
        return (explicit_src, default_sz, default_sz, default_sz, default_sz)
    if not name:
        return (None, default_sz, default_sz, default_sz, default_sz)

    tab_src = SETTINGS_TAB_ICONS.get(name)
    if tab_src is not None:
        return (tab_src, 12, 12, 12, 12)

    menu_key = _MENUS_ICON_ALIASES.get(name, name)
    menu_src, mw, mh = get_menu_icon(menu_key, small=small)
    if menu_src is not None:
        entry = MENUS_ICONS.get(menu_key)
        scale = float(entry["scale"]) if entry is not None else 0.5
        divisor = 2.0 * scale if scale > 0.0 else 1.0
        lw = max(1, int(round(float(mw) / divisor)))
        lh = max(1, int(round(float(mh) / divisor)))
        cw = max(lw, int(round(float(entry["canvas_w"]) if entry is not None else 12.0)))
        ch = max(lh, int(round(float(entry["canvas_h"]) if entry is not None else 12.0)))
        return (menu_src, lw, lh, cw, ch)

    editor_src = get_editor_icon(name)
    if editor_src is not None:
        return (editor_src, default_sz, default_sz, default_sz, default_sz)

    cid = resolve_canonical_id(name)
    if cid is not None and cid in TEXTURES:
        tex_src, tw, th = TEXTURES[cid]
        iw = max(1, int(round(float(tw) * 0.5))) if tw >= 20 else int(tw)
        ih = max(1, int(round(float(th) * 0.5))) if th >= 20 else int(th)
        return (tex_src, iw, ih, max(iw, ih), max(iw, ih))

    return (None, default_sz, default_sz, default_sz, default_sz)


def _compute_integer_icon_size(box_size, dims, trim_canvas):
    """Snap icon draw dimensions to crisp integer logical pixels (never fractional `* 0.55`)."""
    lw, lh, cw, ch = dims
    ibox = max(1, int(round(float(box_size))))
    if lw <= 0 or lh <= 0:
        return (float(ibox), float(ibox))
    denom = float(max(lw, lh) if trim_canvas else max(cw, ch, lw, lh))
    if denom <= 0.0:
        return (float(ibox), float(ibox))
    scale = float(ibox) / denom
    dw = max(1, int(round(float(lw) * scale)))
    dh = max(1, int(round(float(lh) * scale)))
    return (float(dw), float(dh))


def _resolve_bevel_box_colors(role, state, lip, options):
    collection_id = options.get("collectionId", None)
    bg_col = coerce_color(options.get("backgroundColor", None)) or resolve_semantic_color(
        role, "background", state, collection_id=collection_id, fallback_palette="bg_surface",
    )
    bd_col = coerce_color(options.get("borderColor", None)) or resolve_semantic_color(
        role, "border", state, collection_id=collection_id, fallback_palette="border_dark",
    )
    lip_col = coerce_color(options.get("bottomLipColor", None))
    if lip_col is None and lip > 0.0:
        lip_col = resolve_semantic_color(
            role, "shadow", state, collection_id=collection_id, fallback_palette="bg_dark",
        )
    top_bv, bot_bv = resolve_bevel_colors(
        role,
        prop=options.get("bevelProp", "bevel"),
        state=state,
        collection_id=collection_id,
        reversed_dir=bool(options.get("reversedBevel", False)),
    )
    return {"bg": bg_col, "border": bd_col, "lip": lip_col, "top_bevel": top_bv, "bot_bevel": bot_bv}


@pr.Component
def BevelBox(role="neutral", state="default", style=None, children=None, **options):
    """Layered Ore UI surface box (prefer `NineSlicePanel` / `skin_image` for standard controls)."""
    bw = max(0.0, float(options.get("borderWidth", 1.0)))
    bv = max(0.0, float(options.get("bevelWidth", 1.0)))
    lip = max(0.0, float(options.get("bottomLip", 0.0)))

    colors_cfg = _resolve_bevel_box_colors(role, state, lip, options)
    outer_style, inner_style = split_container_style(style)
    layers = build_frame_overlays((bw, bv, lip), colors_cfg, include_bg=True, z_base=1)

    child_list = normalize_children_list(children)
    if child_list or inner_style is not None:
        inset = bw + bv
        content_base = pr.Style(
            marginTop=inset,
            marginLeft=inset,
            marginRight=inset,
            marginBottom=inset + lip,
            flexGrow=1,
            flexShrink=0,
            zIndex=3,
        )
        layers.append(pr.Panel(style=merge_style(content_base, inner_style), children=child_list))
    return pr.Panel(style=outer_style, children=layers)


@pr.Component
def NineSlicePanel(textureId="", sliceLrtb=None, color=None, style=None, children=None):
    """Ore UI 9-slice container supporting both `SKINS` keys and `assets_catalog` IDs."""
    src = None
    default_lrtb = None
    if textureId in SKINS:
        sk = get_skin(textureId)
        src = sk["src"]
        default_lrtb = sk["slices"]
    else:
        src, default_lrtb = resolve_nineslice(textureId)
        if src is None and isinstance(textureId, basestring) and textureId.startswith("textures/"):
            src = textureId
    lrtb = sliceLrtb if sliceLrtb is not None else default_lrtb

    outer_style, inner_style = split_container_style(style)
    img_kwargs = {
        "style": pr.Style(
            position=pr.Position.absolute,
            top=0.0, left=0.0, right=0.0, bottom=0.0, zIndex=1,
        ),
    }
    if src is not None:
        img_kwargs["src"] = src
    resolved_col = coerce_color(color)
    if resolved_col is not None:
        img_kwargs["color"] = resolved_col
    if lrtb is not None:
        img_kwargs["imageAdaption"] = pr.ImageAdaptionType.origin_nine_slice
        img_kwargs["nineSliceData"] = (
            float(lrtb[0]), float(lrtb[1]), float(lrtb[2]), float(lrtb[3])
        )

    layers = [pr.Image(**img_kwargs)]
    child_list = normalize_children_list(children)
    if child_list or inner_style is not None:
        content_style = merge_style(pr.Style(flexGrow=1, flexShrink=0, zIndex=2), inner_style)
        layers.append(pr.Panel(style=content_style, children=child_list))
    return pr.Panel(style=outer_style, children=layers)


@pr.Component
def OreIcon(name=None, size=None, small=False, style=None, **options):
    """Render an Ore UI icon at exact integer logical pixel dimensions (`0` sampling shear)."""
    explicit_src = options.get("src", None)
    color_arg = options.get("color", None)
    role = options.get("role", None)
    trim_canvas = bool(options.get("trimCanvas", False))

    src, lw, lh, cw, ch = _resolve_icon_asset(name, bool(small), explicit_src)
    default_sz = LAYOUT["icon_sm"] if small else LAYOUT["icon_md"]
    box_size = float(int(round(float(size) if size is not None else default_sz)))
    draw_w, draw_h = _compute_integer_icon_size(box_size, (lw, lh, cw, ch), trim_canvas)

    resolved_col = coerce_color(color_arg)
    if resolved_col is None and role is not None:
        resolved_col = resolve_semantic_color(
            role, "icon", "default", "regular", fallback_palette="white",
        )

    img_props = {}
    if src is not None:
        img_props["src"] = src
    if resolved_col is not None:
        img_props["color"] = resolved_col

    if abs(draw_w - box_size) < 0.05 and abs(draw_h - box_size) < 0.05:
        img_style = merge_style(pr.Style(width=box_size, height=box_size, flexShrink=0), style)
        return pr.Image(style=img_style, **img_props)

    box_style = merge_style(
        pr.Style(
            width=box_size,
            height=box_size,
            flexShrink=0,
            alignItems=pr.AlignItems.center,
            justifyContent=pr.JustifyContent.center,
        ),
        style,
    )
    return pr.Panel(
        style=box_style,
        children=pr.Image(style=pr.Style(width=draw_w, height=draw_h), **img_props),
    )


@pr.Component
def OreHighlightIcon(name=None, size=12.0, selected=False, style=None, **options):
    """SideMenu / Tab icon with zero-relayout official 500ms `steps(8)` one-shot glint.

    Strictly rising-edge triggered (`False -> True` ONLY): deselecting (`True -> False`)
    immediately hides the glint layer without playing the highlight animation.
    """
    box_sz = float(int(round(float(size))))
    is_sel = bool(selected)
    glint_ref = pr.use_ref(None)
    last_frame_ref = pr.use_ref(-1)
    is_sel_ref = pr.use_ref(is_sel)
    is_sel_ref.current = is_sel
    prev_sel_ref = pr.use_ref(is_sel)
    play_gen_ref = pr.use_ref(0)
    if (not prev_sel_ref.current) and is_sel:
        play_gen_ref.current += 1
    prev_sel_ref.current = is_sel

    def _apply_glint_frame(frac):
        ctrl = glint_ref.current
        if ctrl is None:
            return
        if (not is_sel_ref.current) or float(frac) >= 1.0 - 1e-6:
            last_frame_ref.current = -1
            if hasattr(ctrl, "SetVisible"):
                ctrl.SetVisible(False, False)
            mark_native_dirty()
            return
        idx = min(7, int(float(frac) * 8.0))
        if idx != last_frame_ref.current:
            last_frame_ref.current = idx
            if hasattr(ctrl, "SetVisible"):
                ctrl.SetVisible(True, False)
            img = ctrl.asImage()
            if img is not None:
                if hasattr(img, "SetSpriteUVSize"):
                    img.SetSpriteUVSize((24.0, 24.0))
                if hasattr(img, "SetSpriteUV"):
                    img.SetSpriteUV((float(idx * 24), 0.0))
                mark_native_dirty()

    glint_active, glint_frac = use_keyframe_timeline(
        play_gen_ref.current,
        ICON_GLINT_DURATION_MS,
        enabled=is_sel,
        on_frame=_apply_glint_frame,
        rerender_on_end=False,
    )
    show_glint = glint_active and is_sel and are_animations_enabled()

    def _init_glint_uv():
        ctrl = glint_ref.current
        if ctrl is None:
            return None
        if not show_glint:
            last_frame_ref.current = -1
            if hasattr(ctrl, "SetVisible"):
                ctrl.SetVisible(False, False)
            return None
        img = ctrl.asImage()
        if img is not None:
            if hasattr(img, "SetSpriteUVSize"):
                img.SetSpriteUVSize((24.0, 24.0))
            if hasattr(img, "SetSpriteUV"):
                img.SetSpriteUV((0.0, 0.0))
        if hasattr(ctrl, "SetVisible"):
            ctrl.SetVisible(True, False)
        mark_native_dirty()
        return None

    pr.use_effect(_init_glint_uv, (show_glint,))
    icon_el = OreIcon(
        name=name,
        size=box_sz,
        src=options.get("src", None),
        color=options.get("color", None),
    )
    frame_idx = min(7, int(float(glint_frac) * 8.0)) if show_glint else 0
    if show_glint:
        last_frame_ref.current = frame_idx
    else:
        last_frame_ref.current = -1
    glint_src = get_texture_path("hbui/icon-highlight-spritesheet") or "textures/pyreact_ore/hbui/icon-highlight-spritesheet"
    glint = pr.Image(
        ref=glint_ref,
        src=glint_src,
        uv=(float(frame_idx * 24), 0.0),
        uvSize=(24.0, 24.0),
        style=pr.Style(
            position=pr.Position.absolute,
            left=0.0, top=0.0, width=box_sz, height=box_sz, zIndex=2,
            visible=show_glint,
        ),
    )
    return NativeOreClipPanel(
        style=merge_style(pr.Style(width=box_sz, height=box_sz, flexShrink=0), style),
        children=[icon_el, glint],
    )


@pr.Component
def OreGradient(gradientId="", style=None, children=None):
    """Render a baked Bedrock Ore UI CSS/Editor gradient PNG."""
    src = get_gradient_path(gradientId)
    grad_style = merge_style(pr.Style(width="100%", height="100%"), style)
    if src is None:
        return pr.Panel(style=grad_style, children=children)
    return pr.Image(src=src, style=grad_style, children=children)


@pr.Component
def OreImage(src=None, textureId=None, style=None, children=None, **options):
    """Render a static Ore UI texture, `SKINS` key, or any of the 9 custom protocol URIs."""
    resolved_src = src
    if resolved_src is not None and is_protocol_uri(resolved_src):
        fb = resolve_protocol_fallback(resolved_src)
        if fb is not None:
            resolved_src = fb[0]
            options.setdefault("naturalSize", fb[1:3])
    if resolved_src is None and textureId is not None:
        if textureId in SKINS:
            if "width" in options or "height" in options:
                style = pr.Style(width=options.get("width"), height=options.get("height")).merge(style)
            return skin_image(textureId, style=style, children=children)
        resolved_src = get_texture_path(textureId)
    if any(k in options for k in ("width", "height", "fit", "smooth", "uv", "uvSize", "nineSlice")):
        if options.get("color") is not None:
            options["color"] = coerce_color(options["color"])
        image_id = resolved_src if src is not None else textureId
        return CoreImage(src=image_id, style=style, children=children, **options)

    img_kwargs = {"style": style, "children": children}
    if resolved_src is not None:
        img_kwargs["src"] = resolved_src
    resolved_col = coerce_color(options.get("color", None))
    if resolved_col is not None:
        img_kwargs["color"] = resolved_col
    if options.get("grayscale", False):
        img_kwargs["grayscale"] = True
    clip_ratio = options.get("clipRatio", None)
    if clip_ratio is not None:
        img_kwargs["clipRatio"] = float(clip_ratio)
    adaption = options.get("imageAdaption", None)
    if adaption is not None:
        img_kwargs["imageAdaption"] = adaption
    nine_slice = options.get("nineSliceData", None)
    if nine_slice is not None:
        img_kwargs["nineSliceData"] = nine_slice
    return pr.Image(**img_kwargs)


def _build_sprite_sheet_data(sprite_id, options):
    cached = _SPRITE_FRAMES_CACHE.get(sprite_id)
    if cached is not None and not options.get("frameSize"):
        return cached

    spec = GIF_SPRITE_SHEETS.get(sprite_id)
    if spec is not None:
        frame_size = spec["frame_size"]
        sheets = spec["sheets"]
        if len(sheets) == 1:
            sheet_src, cols, rows, count = sheets[0]
            frames = tuple(pr.sprite_sheet_frames(frame_size, cols, rows, count=count))
            data = (sheet_src, frames, float(spec["frame_duration"]), frame_size)
        else:
            all_frames = []
            for sheet_src, cols, rows, count in sheets:
                for fr in pr.sprite_sheet_frames(frame_size, cols, rows, count=count):
                    entry = dict(fr)
                    entry["src"] = sheet_src
                    all_frames.append(entry)
            base_src = sheets[0][0] if sheets else None
            data = (base_src, tuple(all_frames), float(spec["frame_duration"]), frame_size)
        _SPRITE_FRAMES_CACHE[sprite_id] = data
        return data

    cid = resolve_canonical_id(sprite_id)
    if cid is not None and cid in TEXTURES:
        tex_src, tw, th = TEXTURES[cid]
        fsize = options.get("frameSize")
        if fsize is None and th > 0 and tw >= th and (tw % th) == 0:
            fsize = (th, th)
        if fsize is not None:
            cols = int(options.get("columns", max(1, tw // fsize[0])))
            rows = int(options.get("rows", max(1, th // fsize[1])))
            frames = tuple(pr.sprite_sheet_frames(fsize, cols, rows))
            data = (tex_src, frames, 0.1, fsize)
            if not options.get("frameSize"):
                _SPRITE_FRAMES_CACHE[sprite_id] = data
            return data
        return (tex_src, (), 0.1, (tw, th))
    return (None, (), 0.1, (16, 16))


@pr.Component
def OreAnimatedSprite(spriteId="", playing=True, loop=True, style=None, **options):
    """Play a GIF/WebM sprite sheet with deterministic frame-0 lock when `animations=0`."""
    resolved_id = spriteId or options.get("gifId", "")
    base_src, frames, default_dur, fsize = _build_sprite_sheet_data(resolved_id, options)
    frame_duration = options.get("frameDuration", None)
    duration = float(frame_duration) if frame_duration is not None else default_dur
    if duration <= 0.0:
        duration = 0.1

    default_style = pr.Style(
        width=max(8.0, float(int(round(float(fsize[0]) * 0.5)))),
        height=max(8.0, float(int(round(float(fsize[1]) * 0.5)))),
        flexShrink=0,
    )
    img_style = merge_style(default_style, style)
    eff_playing = bool(playing) and are_animations_enabled()

    img_kwargs = {
        "style": img_style,
        "playing": eff_playing,
        "loop": bool(loop),
        "frameDuration": duration,
    }
    if base_src is not None:
        img_kwargs["src"] = base_src
    if frames and eff_playing:
        img_kwargs["frames"] = frames
    elif frames:
        f0 = frames[0]
        if f0.get("src"):
            img_kwargs["src"] = f0["src"]
        if f0.get("uv") is not None:
            img_kwargs["uv"] = f0["uv"]
        if f0.get("uvSize") is not None:
            img_kwargs["uvSize"] = f0["uvSize"]
    resolved_col = coerce_color(options.get("color", None))
    if resolved_col is not None:
        img_kwargs["color"] = resolved_col
    return pr.Image(**img_kwargs)
