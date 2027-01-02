# -*- coding: utf-8 -*-
"""Aspect-preserving (`contain`/`cover`/`fill`) & animated sprite-sheet OreImage (Python 2.7).

Implements Section 3.4 & 3.7.1 of `docs/STEP7_EXECUTION_PLAN.md`:
  - Resolves canonical texture IDs, webpack filenames, baked gradients, and GIF/WebM
    sprite sheets from `oreui.tokens.assets_catalog`.
  - Computes exact integer/aspect-locked `contain` frames so pixel icons never stretch!
  - Respects `are_animations_enabled() == False` (`?animations=0`) by locking animated
    sprite sheets deterministically to frame `0`.
"""

from ..tokens.assets_catalog import (
    GIF_SPRITE_SHEETS,
    GRADIENTS,
    TEXTURES,
    resolve_canonical_id,
)
from ._clip import NativeOreClipPanel
from .metrics import are_animations_enabled
from .pyreact_bridge import get_pyreact

_PR = get_pyreact()
_SmoothImage = type("ImagePrimitive", (_PR.primitives.ImagePrimitive,), {
    "template_path": "/root/ore_smooth_image_tmpl",
})()


def resolve_asset_meta(src_or_id):
    """Resolve `src_or_id` into `{'kind', 'src', 'width', 'height', 'anim'}`."""
    if not src_or_id:
        return {"kind": "raw", "src": "textures/pyreact_ore/skin/transparent", "width": 1, "height": 1, "anim": None}
    s = str(src_or_id)
    if s in GRADIENTS:
        g = GRADIENTS[s]
        return {"kind": "gradient", "src": g["src"], "width": g["width"], "height": g["height"], "anim": None}

    cid = resolve_canonical_id(s)
    if cid is not None:
        if cid in GIF_SPRITE_SHEETS:
            anim = GIF_SPRITE_SHEETS[cid]
            fw, fh = anim["frame_size"]
            sheet_src = anim["sheets"][0][0]
            return {"kind": "anim", "src": sheet_src, "width": fw, "height": fh, "anim": anim}
        if cid in TEXTURES:
            tex_src, tw, th = TEXTURES[cid]
            return {"kind": "texture", "src": tex_src, "width": tw, "height": th, "anim": None}

    return {"kind": "raw", "src": s, "width": None, "height": None, "anim": None}


def _build_anim_frames(anim):
    fw, fh = anim["frame_size"]
    frames = []
    for sheet_src, cols, rows, count in anim["sheets"]:
        for idx in range(count):
            col = idx % cols
            row = idx // cols
            frames.append({
                "src": sheet_src,
                "uv": (col * fw, row * fh),
                "uvSize": (fw, fh),
            })
    return frames


def compute_fit_box(box_w, box_h, nat_w, nat_h, fit="fill"):
    """Compute `(x, y, w, h)` for `'fill'`, `'contain'`, or `'cover'` inside `(box_w, box_h)`."""
    if not box_w or not box_h or not nat_w or not nat_h or fit == "fill":
        return (0.0, 0.0, float(box_w or nat_w or 0.0), float(box_h or nat_h or 0.0))
    bw, bh = float(box_w), float(box_h)
    nw, nh = float(nat_w), float(nat_h)
    scale = min(bw / nw, bh / nh) if fit == "contain" else max(bw / nw, bh / nh)
    rw = nw * scale
    rh = nh * scale
    return ((bw - rw) * 0.5, (bh - rh) * 0.5, rw, rh)


@_PR.Component
def OreImage(src, **props):
    """Unified Ore UI image & animated sprite renderer with `?animations=0` static lock."""
    width = props.get("width")
    height = props.get("height")
    fit = props.get("fit", "fill")
    color = props.get("color")
    uv = props.get("uv")
    uvSize = props.get("uvSize")
    nineSlice = props.get("nineSlice")
    playing = props.get("playing", True)
    loop = props.get("loop", True)
    style = props.get("style")
    meta = resolve_asset_meta(src)
    nat_w, nat_h = props.get("naturalSize") or (meta["width"], meta["height"])
    image = _SmoothImage if props.get("smooth") else _PR.Image
    eff_w = width if width is not None else (style.get("width") if style else None)
    eff_h = height if height is not None else (style.get("height") if style else None)
    base_style = _PR.Style(
        width=eff_w if eff_w is not None else (nat_w or 12.0),
        height=eff_h if eff_h is not None else (nat_h or 12.0),
        flexShrink=0,
    ).merge(style)

    img_kwargs = {"src": meta["src"], "color": color}
    for name in ("grayscale", "clipRatio", "imageAdaption", "nineSliceData", "children"):
        if props.get(name) is not None:
            img_kwargs[name] = props[name]
    if nineSlice is not None:
        img_kwargs["imageAdaption"] = _PR.ImageAdaptionType.origin_nine_slice
        img_kwargs["nineSliceData"] = nineSlice

    anim = meta["anim"]
    if anim is not None:
        frames = _build_anim_frames(anim)
        if are_animations_enabled() and playing and len(frames) > 1:
            img_kwargs["frames"] = frames
            img_kwargs["frameDuration"] = max(0.02, float(anim.get("frame_duration", 0.1)))
            img_kwargs["playing"] = True
            img_kwargs["loop"] = bool(loop)
        elif frames:
            f0 = frames[0]
            img_kwargs["src"] = f0["src"]
            img_kwargs["uv"] = f0["uv"]
            img_kwargs["uvSize"] = f0["uvSize"]
    else:
        if uv is not None:
            img_kwargs["uv"] = uv
        if uvSize is not None:
            img_kwargs["uvSize"] = uvSize

    if fit in ("contain", "cover") and isinstance(eff_w, (int, float)) and isinstance(eff_h, (int, float)) and nat_w and nat_h:
        ix, iy, iw, ih = compute_fit_box(eff_w, eff_h, nat_w, nat_h, fit=fit)
        # JsonUI adds parent and child layers. The fit wrapper already owns
        # the image's layer, so clipping must not raise it above its siblings.
        inner = image(
            style=_PR.Style(position=_PR.Position.absolute, left=ix, top=iy, width=iw, height=ih, zIndex=0),
            **img_kwargs
        )
        wrapper = NativeOreClipPanel if fit == "cover" else _PR.Panel
        return wrapper(style=base_style, children=inner)

    return image(style=base_style, **img_kwargs)
