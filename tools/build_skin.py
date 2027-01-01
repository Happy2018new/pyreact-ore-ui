# -*- coding: utf-8 -*-
"""Generate pixel-exact Bedrock 1.26.71 9-slice skins & scoped `resource_pack/ui/OreUI.json`.

Verified directly against `http://127.0.0.1:4173/harness/` live DOM & 4x/2x pixel crops:
  - Enforces `L + R < png_w` and `T + B < png_h` on every 9-slice texture.
  - Pre-composites Cohtml/Renoir half-border centerline bevels & 1x1 double-alpha corners.
  - Fills all `alpha == 0` pixels with neighbor RGB `(R, G, B, 0)` (zero dark bilinear halos).
  - Emits raw sRGB RGBA PNGs with zero `gAMA` / `iCCP` / `sRGB` / `cHRM` metadata chunks.
  - Registers all scoped `OreUI.*` templates on `PyreactBase.rootBase` with `$focus_enabled: false`.
"""
from __future__ import annotations

import base64
import io
import json
from functools import lru_cache
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import numpy as np
from PIL import Image, ImageDraw, PngImagePlugin

REPO_ROOT = Path(__file__).resolve().parents[1]
PYREACT_ROOT = REPO_ROOT.parent / "PyreactMC"
RP_ROOT = REPO_ROOT / "resource_pack"
SKIN_DIR = RP_ROOT / "textures" / "pyreact_ore" / "skin"
TEX_PREFIX = "textures/pyreact_ore/skin/"
NS = "OreUI"


def _hex_rgba(hex_str: str, alpha: int = 255) -> Tuple[int, int, int, int]:
    s = hex_str.lstrip("#")
    if len(s) == 6:
        return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), alpha)
    if len(s) == 8:
        return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), int(s[6:8], 16))
    raise ValueError(f"Invalid hex color: {hex_str}")


def _blend_over(
    dst_rgb: Tuple[int, int, int],
    src_rgb: Tuple[int, int, int],
    src_alpha: float,
) -> Tuple[int, int, int, int]:
    """Exact straight-alpha Porter-Duff `src over opaque dst` matching Cohtml/Chromium."""
    r = int(round(src_rgb[0] * src_alpha + dst_rgb[0] * (1.0 - src_alpha)))
    g = int(round(src_rgb[1] * src_alpha + dst_rgb[1] * (1.0 - src_alpha)))
    b = int(round(src_rgb[2] * src_alpha + dst_rgb[2] * (1.0 - src_alpha)))
    return (max(0, min(255, r)), max(0, min(255, g)), max(0, min(255, b)), 255)


def _alpha_bleed_rgba(im: Image.Image) -> Image.Image:
    """Propagate nearest non-transparent RGB into `alpha == 0` texels to eliminate dark halos."""
    arr = np.asarray(im.convert("RGBA"), dtype=np.uint8).copy()
    alpha = arr[:, :, 3]
    zero_mask = alpha == 0
    if not zero_mask.any():
        return Image.fromarray(arr, mode="RGBA")
    nonzero_mask = ~zero_mask
    if not nonzero_mask.any():
        # Pure transparent utility sprite: fill neutral white RGB with 0 alpha
        arr[:, :, :3] = 255
        return Image.fromarray(arr, mode="RGBA")

    # Iterative 4-neighbor dilation of RGB into transparent border pixels
    rgb = arr[:, :, :3].copy()
    filled = nonzero_mask.copy()
    for _ in range(max(arr.shape[0], arr.shape[1])):
        if filled.all():
            break
        unfilled = ~filled
        for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            shifted_filled = np.zeros_like(filled)
            shifted_rgb = np.zeros_like(rgb)
            sy0, sy1 = max(0, -dy), arr.shape[0] - max(0, dy)
            dy0, dy1 = max(0, dy), arr.shape[0] - max(0, -dy)
            sx0, sx1 = max(0, -dx), arr.shape[1] - max(0, dx)
            dx0, dx1 = max(0, dx), arr.shape[1] - max(0, -dx)
            shifted_filled[dy0:dy1, dx0:dx1] = filled[sy0:sy1, sx0:sx1]
            shifted_rgb[dy0:dy1, dx0:dx1] = rgb[sy0:sy1, sx0:sx1]
            take = unfilled & shifted_filled
            if take.any():
                rgb[take] = shifted_rgb[take]
                filled[take] = True
                unfilled = ~filled
    arr[:, :, :3] = rgb
    return Image.fromarray(arr, mode="RGBA")


# Registry of generated skin 9-slice specs: skin_name -> (w, h, (L, R, T, B))
SKIN_SLICES_MANIFEST: Dict[str, Dict[str, object]] = {}


def _save_skin(
    name: str,
    im: Image.Image,
    slices: Optional[Tuple[int, int, int, int]] = None,
) -> None:
    w, h = im.size
    if slices is not None:
        l, r, t, b = slices
        if l < 0 or r < 0 or t < 0 or b < 0 or (l + r) >= w or (t + b) >= h:
            raise ValueError(
                f"9-slice overflow on skin {name!r}: size=({w},{h}) slices=({l},{r},{t},{b})"
            )
    cleaned = _alpha_bleed_rgba(im)
    # Empty PngInfo strips all optional gAMA / iCCP / sRGB / cHRM color chunks
    pnginfo = PngImagePlugin.PngInfo()
    SKIN_DIR.mkdir(parents=True, exist_ok=True)
    cleaned.save(SKIN_DIR / f"{name}.png", format="PNG", pnginfo=pnginfo, compress_level=6, optimize=False)
    SKIN_SLICES_MANIFEST[name] = {
        "src": TEX_PREFIX + name,
        "width": w,
        "height": h,
        "slices": list(slices) if slices is not None else None,
    }


def _premul_over(dst, src):
    """Quantize the source and destination contributions separately in RGBA8."""
    alpha = int(src[3] * 255 + 0.5)
    return tuple(
        (c * alpha + 127) // 255 + (d * (255 - alpha) + 127) // 255
        for c, d in zip(src[:3], dst[:3])
    ) + (255,)


def _make_3d_button_skin(
    fill_rgb: Tuple[int, int, int],
    spec_top_rgba: Tuple[int, int, int, float],
    spec_bot_rgba: Tuple[int, int, int, float],
    lip_rgb: Tuple[int, int, int],
    border_rgb: Tuple[int, int, int] = (30, 30, 31),
    pressed: bool = False,
    sink_top_px: int = 2,
    size: Tuple[int, int] = (16, 16),
) -> Image.Image:
    """Build pixel-exact Bedrock 1.26.71 raised/pressed button 9-slice skin.

    Matches `btn_primary_green_4x`, `btn_secondary_light_4x`, `btn_realms_purple_4x`:
      - Unpressed (raised):
        row 0:         outer border (`border_rgb`)
        row 1:         top specular (`spec_top` over `fill`), top-right corner double-blended
        rows 2..h-5:   left=`spec_top`, center=`fill`, right=`spec_bot`
        row h-4:       bottom inner specular (`spec_bot` over `fill`), bottom-left corner double-blended
        rows h-3..h-2: 2px 3D bottom shadow lip (`lip_rgb`)
        row h-1:       outer border (`border_rgb`)
        -> slices = (2, 2, 2, 4) on 16x16 (`2+2 < 16`, `2+4 < 16`)
      - Pressed:
        rows 0..sink-1: transparent `(fill_rgb, 0)` so hit box stays constant while face sinks +2px!
        row sink:       outer border
        row sink+1:     top specular
        rows sink+2..h-3: face fill
        row h-2:        bottom specular (lip collapsed!)
        row h-1:        outer border
        -> slices = (2, 2, 4, 2) on 16x16 (`2+2 < 16`, `4+2 < 16`)
    """
    w, h = size
    im = Image.new("RGBA", (w, h), (*fill_rgb, 0))
    draw = ImageDraw.Draw(im)

    top_y = sink_top_px if pressed else 0
    lip_h = 0 if pressed else 2
    bot_border_y = h - 1
    face_bot_y = bot_border_y - lip_h - 1

    top_col = _premul_over(fill_rgb, spec_top_rgba)
    bot_col = _premul_over(fill_rgb, spec_bot_rgba)
    # Exact Cohtml double-border corner intersection: top/left + right/bottom half-alpha overlap
    corner_col = _premul_over(top_col, spec_bot_rgba)

    # Outer border box
    draw.rectangle((0, top_y, w - 1, bot_border_y), fill=(*border_rgb, 255))
    # Main face fill
    draw.rectangle((1, top_y + 1, w - 2, face_bot_y), fill=(*fill_rgb, 255))
    # Top & left specular highlight
    draw.line((1, top_y + 1, w - 2, top_y + 1), fill=top_col)
    draw.line((1, top_y + 1, 1, face_bot_y), fill=top_col)
    # Bottom & right inner specular
    draw.line((1, face_bot_y, w - 2, face_bot_y), fill=bot_col)
    draw.line((w - 2, top_y + 1, w - 2, face_bot_y), fill=bot_col)
    # Exact 1x1 corner intersections
    draw.point((w - 2, top_y + 1), fill=corner_col)
    draw.point((1, face_bot_y), fill=corner_col)
    # 2px bottom 3D shadow lip when unpressed
    if lip_h > 0:
        draw.rectangle((1, face_bot_y + 1, w - 2, bot_border_y - 1), fill=(*lip_rgb, 255))
    return im


def _draw_thumb_16x16(
    canvas: Image.Image,
    ox: int,
    oy: int,
    state: str,
    sink_on_press: bool = True,
) -> None:
    """Draw the exact 16x16 3D protruding thumb used by both OreSwitch and OreSlider."""
    draw = ImageDraw.Draw(canvas)
    disabled = state == "disabled"
    pressed = state == "pressed"
    pressed_touch = state == "pressed_touch"
    hovered = state == "hover"
    sink = (pressed or pressed_touch) and sink_on_press

    border_rgb = (88, 88, 90) if disabled else (30, 30, 31)
    fill_rgb = (177, 178, 181) if (hovered or pressed or pressed_touch or disabled) else (208, 209, 212)
    lip_rgb = (140, 141, 144) if disabled else (88, 88, 90)
    spec_t = (255, 255, 255, 0.0 if disabled else (0.8 if (hovered or pressed) else 0.6))
    spec_b = (255, 255, 255, 0.0 if disabled else (0.6 if (hovered or pressed) else 0.4))

    top_y = oy + (2 if sink else 0)
    bot_y = oy + 15
    lip_h = 0 if sink else 2
    face_bot = bot_y - lip_h - 1

    top_c = _blend_over(fill_rgb, spec_t[:3], spec_t[3])
    bot_c = _blend_over(fill_rgb, spec_b[:3], spec_b[3])
    cor_c = _blend_over(top_c[:3], spec_b[:3], spec_b[3])

    draw.rectangle((ox, top_y, ox + 15, bot_y), fill=(*border_rgb, 255))
    draw.rectangle((ox + 1, top_y + 1, ox + 14, face_bot), fill=(*fill_rgb, 255))
    draw.line((ox + 1, top_y + 1, ox + 14, top_y + 1), fill=top_c)
    draw.line((ox + 1, top_y + 1, ox + 1, face_bot), fill=top_c)
    draw.line((ox + 1, face_bot, ox + 14, face_bot), fill=bot_c)
    draw.line((ox + 14, top_y + 1, ox + 14, face_bot), fill=bot_c)
    draw.point((ox + 14, top_y + 1), fill=cor_c)
    draw.point((ox + 1, face_bot), fill=cor_c)
    if lip_h > 0:
        draw.rectangle((ox + 1, face_bot + 1, ox + 14, bot_y - 1), fill=(*lip_rgb, 255))


@lru_cache(maxsize=2)
def _fractional_heart(path: Path, fill: str) -> Image.Image:
    """Rasterize the source icon in its 3x thumb, retaining the CSS bevel's antialiasing."""
    from playwright.sync_api import sync_playwright

    data = base64.b64encode(path.read_bytes()).decode("ascii")
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel="msedge", headless=True)
        # The fractional 20 -> 30 texel mapping depends on tile coordinates
        # and on the two-tone border in the same raster pass. Use the General
        # tab's 3x source geometry, with no game or reference frames as input.
        page = browser.new_page(viewport={"width": 1500, "height": 840})
        page.set_content(f"""<!DOCTYPE html><style>
            body{{position:absolute;left:1377px;top:639px;margin:0;box-sizing:border-box;
                  width:48px;height:48px;background:{fill};border:3px solid #58585a;
                  border-bottom:9px solid #8c8d90}}
            img{{position:absolute;left:6px;top:3px;width:30px;height:30px;image-rendering:pixelated}}</style>
            <img src="data:image/png;base64,{data}">""")
        png = page.screenshot()
        browser.close()
    return Image.open(io.BytesIO(png)).crop((1386, 645, 1416, 675)).convert("RGBA")


def _make_switch_30x16(checked: bool, state: str, hardcore: bool = False, scale: int = 1, include_thumb: bool = True) -> Image.Image:
    """Build exact 30x16 Bedrock 1.26.71 OreSwitch sprite (14px track at y=2..15 + 16x16 protruding thumb)."""
    im = Image.new("RGBA", (30, 16), (72, 73, 74, 0))
    draw = ImageDraw.Draw(im)
    disabled = state == "disabled"

    border_rgb = (140, 141, 144) if disabled else (30, 30, 31)
    if hardcore:
        on_rgb = (145, 72, 72) if disabled else (202, 54, 54)
    else:
        # Verified 1:1 on Official 1.26.71: ON hover/pressed keeps bright (60,133,39) track; only thumb darkens!
        on_rgb = (177, 178, 181) if disabled else (60, 133, 39)
    # Verified 1:1 on Official 1.26.71: disabled OFF right track is light grey (177,178,181); hover keeps (140,141,144)!
    off_rgb = (177, 178, 181) if disabled else (140, 141, 144)

    # Chromium quantizes the 10% white highlight to 8-bit alpha before
    # compositing, including the second pass at the two bevel corners.
    lower_alpha = 26 / 255
    # Outer 30x14 track border at y = 2..15
    draw.rectangle((0, 2, 29, 15), fill=(*border_rgb, 255))
    # Left half (x = 1..14, y = 3..14): active green / hardcore red
    draw.rectangle((1, 3, 14, 14), fill=(*on_rgb, 255))
    if not disabled:
        on_top = _blend_over(on_rgb, (255, 255, 255), 0.2)
        on_bot = _blend_over(on_rgb, (255, 255, 255), lower_alpha)
        on_cor = _blend_over(on_top[:3], (255, 255, 255), lower_alpha)
        draw.line((1, 3, 14, 3), fill=on_top)
        draw.line((1, 3, 1, 14), fill=on_top)
        draw.line((1, 14, 14, 14), fill=on_bot)
        draw.point((1, 14), fill=on_cor)
    # Right half (x = 15..28, y = 3..14): off grey
    draw.rectangle((15, 3, 28, 14), fill=(*off_rgb, 255))
    if not disabled:
        off_top = _blend_over(off_rgb, (255, 255, 255), 0.2)
        off_bot = _blend_over(off_rgb, (255, 255, 255), lower_alpha)
        off_cor = _blend_over(off_top[:3], (255, 255, 255), lower_alpha)
        draw.line((15, 3, 28, 3), fill=off_top)
        draw.line((28, 3, 28, 14), fill=off_bot)
        draw.line((15, 14, 28, 14), fill=off_bot)
        draw.point((28, 3), fill=off_cor)
    # Exact 6x6 rounded pixel-art hollow 'O' (4 corners omitted, verified 1:1 on Official 1.26.71!)
    o_col = (109, 109, 109, 255) if disabled else (36, 36, 37, 255)
    draw.line((20, 6, 23, 6), fill=o_col)
    draw.line((20, 11, 23, 11), fill=o_col)
    draw.line((19, 7, 19, 10), fill=o_col)
    draw.line((24, 7, 24, 10), fill=o_col)

    # Protruding 16x16 3D thumb at x=14 (ON) or x=0 (OFF), y=0..15 (does NOT sink on press in 1.26.71)
    if include_thumb:
        _draw_thumb_16x16(im, 14 if checked else 0, 0, state, sink_on_press=False)
    if scale > 1:
        im = im.resize((30 * scale, 16 * scale), Image.Resampling.NEAREST)
    assets = SKIN_DIR.parent / "hbui"
    if checked or not include_thumb:
        # onImage is 8x42. Its last scanline includes partial alpha at 4x.
        with Image.open(assets / "gameplay-onimage.png") as src:
            mark = src.convert("RGBA").resize((scale, 6 * scale), Image.Resampling.NEAREST)
        if disabled:
            alpha = np.asarray(mark.getchannel("A"), dtype=np.int32)[:, :, None]
            shade = (102 * alpha + 127) // 255 + (177 * (255 - alpha) + 127) // 255
            mark = Image.fromarray(np.repeat(shade, 3, axis=2).astype(np.uint8)).convert("RGBA")
        im.alpha_composite(mark, (7 * scale, 6 * scale))
    if hardcore and include_thumb:
        heart = "hardcore-heart.png" if checked else "hardcore-heart-engraved.png"
        if scale == 3:
            mark = _fractional_heart(assets / heart, "#d0d1d4" if state == "default" else "#b1b2b5")
        else:
            with Image.open(assets / heart) as src:
                mark = src.convert("RGBA").resize((10 * scale, 10 * scale), Image.Resampling.NEAREST)
        im.alpha_composite(mark, ((17 if checked else 3) * scale, 2 * scale))
    return im


def generate_modal_menu_skins() -> None:
    # ModalMenu uses neutral60 interactive colors, shared 1px horizontal borders.
    for state, rgb in (
        ("default", (88, 88, 90)), ("hover", (72, 73, 74)),
        ("pressed", (49, 50, 51)), ("disabled", (72, 73, 74)),
    ):
        image = Image.new("RGBA", (4, 4), (*rgb, 255))
        draw = ImageDraw.Draw(image)
        draw.line([(0, 3), (0, 0), (3, 0), (3, 3)], fill=(140, 141, 144, 255))
        _save_skin("modal_option_" + state, image, slices=(1, 1, 1, 1))


def _navigation_gradient(fill: Tuple[int, int, int]) -> Image.Image:
    """Bake the ordered rounding of the neutral80 CSS gradient in physical texels.

    Use two periods separated by a raster tile edge. The two-pixel overlap
    advances the phase by six modulo eight. The second half stores the bevels
    at the same physical resolution, including the half-pixel split at 3x.
    """
    pattern = Image.new("RGBA", (1024, 512), (*fill, 255))
    dim = tuple(c - 1 for c in fill)
    draw = ImageDraw.Draw(pattern)
    for start, stop in ((0, 126), (134, 246)):
        for y in range(start, stop, 8):
            draw.point([(x, y) for x in range(0, pattern.width, 4)], fill=(*dim, 255))
    for bottom, colors in enumerate((((29, 30, 31), (43, 44, 44)), ((91, 92, 92), (70, 71, 72)))):
        for split in (1, 2):
            for dim_row in range(-1, 4):
                y = 256 + 64 * bottom + 32 * (split - 1) + 4 * (dim_row + 1)
                draw.rectangle((0, y, pattern.width - 1, y + 3), fill=(*colors[1], 255))
                draw.rectangle((0, y, pattern.width - 1, y + split - 1), fill=(*colors[0], 255))
                if dim_row >= 0 and (dim_row < split) == bool(bottom):
                    shade = (90, 91, 92) if bottom else (43, 43, 44)
                    draw.point([(x, y + dim_row) for x in range(0, pattern.width, 4)], fill=(*shade, 255))
    return pattern


def _radio_markup(scale: int, selected: bool, state: str):
    face = "#3c8527" if selected else "#8c8d90"
    border = "#1e1e1f"
    if state == "hover":
        face = "#2a641c" if selected else "#b1b2b5"
    elif state == "pressed":
        face = "#1d4d13" if selected else "#58585a"
    elif state == "disabled":
        face = "#b1b2b5"
        border = "#58585a" if selected else "#8c8d90"
    marker = "<span><i></i><i></i></span>" if selected else ""
    return f"""<!DOCTYPE html><style>
        html{{font-size:{scale}px}}
        *{{box-sizing:border-box;margin:0}}
        body{{display:grid;place-items:center;width:100vw;height:100vh;background:#48494a}}
        main{{position:relative;display:grid;place-items:center;
              width:10rem;height:10rem;background:{face};border:1rem solid {border};transform:rotate(45deg)}}
        div{{position:absolute;inset:0;border-style:solid;
             border-color:rgba(255,255,255,.2) rgba(255,255,255,.1) rgba(255,255,255,.1) rgba(255,255,255,.2)}}
        div:first-child{{border-width:1rem 0 0 1rem}}
        div:nth-child(2){{border-width:0 1rem 1rem 0}}
        span{{display:flex;position:relative;background:white}}
        i{{width:2rem;height:4rem;border-top:2rem solid white;border-bottom:2rem solid #e6e8eb}}
        i+i{{border-color:#e6e8eb transparent #d0d1d4}}
    </style><main><div></div><div></div>{marker}</main>"""


def _settings_radio_skins():
    """Rasterize the transformed radio and its bevels on the Settings surface."""
    from playwright.sync_api import sync_playwright

    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel="msedge", headless=True)
        page = browser.new_page()
        for scale in (2, 3, 4):
            page.set_viewport_size(dict(width=16 * scale, height=16 * scale))
            for checked, suffix in ((True, "on"), (False, "off")):
                for state in ("default", "hover", "pressed", "disabled"):
                    page.set_content(_radio_markup(scale, checked, state))
                    sprite = Image.open(io.BytesIO(page.screenshot())).convert("RGBA")
                    _save_skin(f"settings_radio_{suffix}_{scale}x_{state}", sprite, slices=None)
        browser.close()


def generate_all_skins() -> Dict[str, Dict[str, object]]:
    SKIN_SLICES_MANIFEST.clear()
    _settings_radio_skins()
    # Chromium rounds the premultiplied foreground and background separately.
    for mode in ("crosshair", "joystick", "dpad"):
        with Image.open(SKIN_DIR.parent / "hbui" / f"control_mode_{mode}.png") as preview:
            pixels = np.asarray(preview.convert("RGBA"), dtype=np.int32)
        alpha = pixels[:, :, 3:]
        foreground = (pixels[:, :, :3] * alpha + 127) // 255
        background = (np.array([72, 73, 74]) * (255 - alpha) + 127) // 255
        image = Image.fromarray((foreground + background).astype(np.uint8)).convert("RGBA")
        _save_skin(f"settings_preview_{mode}", image)

    # 0. Transparent utility sprite
    _save_skin("transparent", Image.new("RGBA", (4, 4), (255, 255, 255, 0)), slices=(1, 1, 1, 1))

    # 1. Semantic 3D Buttons (16x16, unpressed slices=(2,2,2,4), pressed slices=(2,2,4,2))
    button_palettes = {
        "btn_settings": {
            "default": ((208, 209, 212), (255, 255, 255, 0.4), (255, 255, 255, 0.4), (88, 88, 90), (0, 0, 0), False),
            "hover": ((177, 178, 181), (255, 255, 255, 0.6), (255, 255, 255, 0.6), (88, 88, 90), (0, 0, 0), False),
            "pressed": ((177, 178, 181), (255, 255, 255, 0.2), (255, 255, 255, 0.1), (88, 88, 90), (30, 30, 31), True),
            "disabled": ((177, 178, 181), (255, 255, 255, 0), (255, 255, 255, 0), (140, 141, 144), (88, 88, 90), False),
        },
        "btn_primary": {
            "default": ((60, 133, 39), (255, 255, 255, 0.2), (255, 255, 255, 0.1), (29, 77, 19), (30, 30, 31), False),
            "hover": ((42, 100, 28), (255, 255, 255, 0.4), (255, 255, 255, 0.3), (29, 77, 19), (30, 30, 31), False),
            "pressed": ((29, 77, 19), (255, 255, 255, 0.4), (255, 255, 255, 0.3), (29, 77, 19), (30, 30, 31), True),
            "disabled": ((177, 178, 181), (255, 255, 255, 0.0), (255, 255, 255, 0.0), (140, 141, 144), (88, 88, 90), False),
        },
        "btn_secondary": {
            "default": ((208, 209, 212), (255, 255, 255, 0.6), (255, 255, 255, 0.4), (88, 88, 90), (30, 30, 31), False),
            "hover": ((177, 178, 181), (255, 255, 255, 0.8), (255, 255, 255, 0.6), (88, 88, 90), (30, 30, 31), False),
            "pressed": ((177, 178, 181), (255, 255, 255, 0.8), (255, 255, 255, 0.6), (88, 88, 90), (30, 30, 31), True),
            "disabled": ((177, 178, 181), (255, 255, 255, 0.0), (255, 255, 255, 0.0), (140, 141, 144), (88, 88, 90), False),
        },
        "btn_destructive": {
            "default": ((202, 54, 54), (255, 255, 255, 0.2), (255, 255, 255, 0.1), (173, 29, 29), (30, 30, 31), False),
            "hover": ((192, 45, 45), (255, 255, 255, 0.5), (255, 255, 255, 0.4), (173, 29, 29), (30, 30, 31), False),
            "pressed": ((173, 29, 29), (255, 255, 255, 0.5), (255, 255, 255, 0.4), (173, 29, 29), (30, 30, 31), True),
            "disabled": ((177, 178, 181), (255, 255, 255, 0.0), (255, 255, 255, 0.0), (140, 141, 144), (88, 88, 90), False),
        },
        "btn_realms": {
            "default": ((115, 69, 229), (208, 131, 255, 0.5), (182, 81, 245, 0.4), (74, 28, 172), (30, 30, 31), False),
            "hover": ((93, 44, 198), (208, 131, 255, 0.7), (182, 81, 245, 0.6), (74, 28, 172), (30, 30, 31), False),
            "pressed": ((74, 28, 172), (208, 131, 255, 0.7), (182, 81, 245, 0.6), (74, 28, 172), (30, 30, 31), True),
            "disabled": ((177, 178, 181), (255, 255, 255, 0.0), (255, 255, 255, 0.0), (140, 141, 144), (88, 88, 90), False),
        },
        "btn_neutral": {
            "default": ((72, 73, 74), (255, 255, 255, 0.2), (255, 255, 255, 0.1), (49, 50, 51), (30, 30, 31), False),
            "hover": ((88, 88, 90), (255, 255, 255, 0.3), (255, 255, 255, 0.2), (49, 50, 51), (30, 30, 31), False),
            "pressed": ((49, 50, 51), (255, 255, 255, 0.2), (255, 255, 255, 0.1), (49, 50, 51), (30, 30, 31), True),
            "disabled": ((72, 73, 74), (255, 255, 255, 0.08), (255, 255, 255, 0.05), (49, 50, 51), (88, 88, 90), False),
        },
    }
    for prefix, states in button_palettes.items():
        for st_name, (fill_c, st_c, sb_c, lip_c, brd_c, is_pressed) in states.items():
            im = _make_3d_button_skin(fill_c, st_c, sb_c, lip_c, brd_c, pressed=is_pressed)
            sl = (2, 2, 4, 2) if is_pressed else (2, 2, 2, 4)
            _save_skin(f"{prefix}_{st_name}", im, slices=sl)
        # Under Touch, `:hover` is inactive during press, so pressed buttons keep their
        # `default` specular instead of inheriting the PC `:hover` specular boost.
        def_spec = states["default"][1:3]
        hov_spec = states["hover"][1:3]
        prs_cfg = states["pressed"]
        if prs_cfg[1:3] == hov_spec and prs_cfg[1:3] != def_spec:
            im_t = _make_3d_button_skin(
                prs_cfg[0], def_spec[0], def_spec[1], prs_cfg[3], prs_cfg[4], pressed=True,
            )
            _save_skin(f"{prefix}_pressed_touch", im_t, slices=(2, 2, 4, 2))

    for state, (fill, _, _, lip, border, _) in button_palettes["btn_neutral"].items():
        im = _make_3d_button_skin(
            fill, (255, 255, 255, 0.10), (0, 0, 0, 0.30), lip, border,
            pressed=True, sink_top_px=0,
        )
        _save_skin("btn_flat_neutral_" + state, im, slices=(2, 2, 2, 2))

    # Flat pack accordion headers use the neutral-80 face and neutral-100 edge with 4-side bevels.
    # Official `vanilla.color.neutral80.bevel`: default/hovered = (white 10%, black 40%),
    # pressed = (black 80%, white 10%) recessed.
    for name, rgb, hi_c, lo_c in (
        ("default", (49, 50, 51), (255, 255, 255, 0.10), (0, 0, 0, 0.40)),
        ("hover", (72, 73, 74), (255, 255, 255, 0.10), (0, 0, 0, 0.40)),
        ("pressed", (36, 36, 37), (0, 0, 0, 0.80), (255, 255, 255, 0.10)),
    ):
        im = _make_3d_button_skin(
            rgb,
            hi_c,
            lo_c,
            rgb,
            (30, 30, 31),
            pressed=True,
            sink_top_px=0,
            size=(8, 8),
        )
        _save_skin("btn_dark_" + name, im, slices=(2, 2, 2, 2))

    # Header flat feedback buttons (Back `<` & Social `社交 (2)` on `#e6e8eb` bar, plus dark modal `X`)
    for st_name, rgba in (
        ("default", (230, 232, 235, 0)),
        ("hover", (244, 246, 249, 255)),
        ("pressed", (208, 209, 212, 255)),
        ("disabled", (230, 232, 235, 0)),
    ):
        _save_skin(f"btn_header_{st_name}", Image.new("RGBA", (8, 8), rgba), slices=(2, 2, 2, 2))
    for st_name, rgba in (
        ("default", (72, 73, 74, 0)),
        ("hover", (88, 88, 90, 255)),
        ("pressed", (49, 50, 51, 255)),
        ("disabled", (72, 73, 74, 0)),
    ):
        _save_skin(f"btn_header_dark_{st_name}", Image.new("RGBA", (8, 8), rgba), slices=(2, 2, 2, 2))
    # Official BaseTextField clear button (`.e74df34bbe84aa7bb133` on `#313233` recessed field)
    for st_name, rgba in (
        ("default", (49, 50, 51, 0)),
        ("hover", (72, 73, 74, 255)),
        ("pressed", (36, 36, 37, 255)),
        ("disabled", (49, 50, 51, 0)),
    ):
        _save_skin(f"searchbar_clear_{st_name}", Image.new("RGBA", (8, 8), rgba), slices=(2, 2, 2, 2))

    # 2. Segmented control & TabBar skins (selected sunken dark face + unselected 3D light/dark face)
    for st_name, fill_c, st_a, sb_a, is_pressed in (
        ("default", (208, 209, 212), 0.6, 0.4, False),
        ("hover", (177, 178, 181), 0.8, 0.6, False),
        ("pressed", (177, 178, 181), 0.8, 0.6, True),
        ("pressed_touch", (177, 178, 181), 0.6, 0.4, True),
        ("disabled", (177, 178, 181), 0.0, 0.0, False),
    ):
        brd = (88, 88, 90) if st_name == "disabled" else (30, 30, 31)
        lip = (140, 141, 144) if st_name == "disabled" else (88, 88, 90)
        im = _make_3d_button_skin(fill_c, (255, 255, 255, st_a), (255, 255, 255, sb_a), lip, brd, pressed=is_pressed)
        _save_skin(f"segment_{st_name}", im, slices=(2, 2, 4, 2) if is_pressed else (2, 2, 2, 4))

    # Official Bedrock 1.26.71 locks selected segmented button in sunken state (`default == hover == pressed`)
    for st_name, fill_c, st_a, sb_a, brd_c in (
        ("default", (60, 133, 39), 0.20, 0.10, (30, 30, 31)),
        ("hover", (60, 133, 39), 0.20, 0.10, (30, 30, 31)),
        ("pressed", (60, 133, 39), 0.20, 0.10, (30, 30, 31)),
        ("disabled", (177, 178, 181), 0.0, 0.0, (88, 88, 90)),
    ):
        # Selected segment sits at marginTop=2.0 (h=28px) with flat green face & 1px dark border
        im = _make_3d_button_skin(
            fill_c, (255, 255, 255, st_a), (255, 255, 255, sb_a), fill_c, brd_c,
            pressed=True, sink_top_px=0,
        )
        _save_skin(f"segment_selected_{st_name}", im, slices=(2, 2, 2, 2))

    # Top-level TabBar (Play screen `世界 (6)` / `Realms` / `服务器`)
    for st_name, fill_c, raised in (
        ("unselected_default", (72, 73, 74), True),
        ("unselected_hover", (88, 88, 90), True),
        ("unselected_pressed", (49, 50, 51), False),
    ):
        im = _make_3d_button_skin(
            fill_c,
            (255, 255, 255, 0.2),
            (255, 255, 255, 0.1),
            (49, 50, 51),
            (30, 30, 31),
            pressed=not raised,
        )
        _save_skin(f"tab_{st_name}", im, slices=(2, 2, 4, 2) if not raised else (2, 2, 2, 4))

    # Official Bedrock locks active/selected tabs in sunken state (`default == hover == pressed`)
    for st_name in ("selected_default", "selected_hover", "selected_pressed"):
        fill_c = (49, 50, 51)
        im = _make_3d_button_skin(
            fill_c,
            (255, 255, 255, 0.20),
            (255, 255, 255, 0.10),
            fill_c,
            (30, 30, 31),
            pressed=True,
            sink_top_px=0,
            size=(16, 16),
        )
        _save_skin(f"tab_{st_name}", im, slices=(2, 2, 2, 2))

    # Exact Bedrock 1.26.71 Keybind capture `>` and `<` 4x7 non-text chevron icons
    for cname, flip in (("kb_chevron_right", False), ("kb_chevron_left", True)):
        cim = Image.new("RGBA", (4, 7), (255, 255, 255, 0))
        for y, x in ((0, 0), (1, 1), (2, 2), (3, 3), (4, 2), (5, 1), (6, 0)):
            px = (3 - x) if flip else x
            cim.putpixel((px, y), (255, 255, 255, 255))
        _save_skin(cname, cim, slices=None)

    # Flat Resource/Behavior Pack row cells (borderless outer; sits inside 1px #1e1e1f row frame so
    # adjacent handle | header | action cells form exact 1px shadow (50,51,52) | 1px highlight (91,92,92) seams).
    for st_name, fill_c, hi_c, sh_c in (
        ("default", (72, 73, 74), (91, 92, 92, 255), (50, 51, 52, 255)),
        ("hover", (88, 88, 90), (105, 105, 107, 255), (61, 61, 63, 255)),
        ("pressed", (49, 50, 51), (70, 71, 72, 255), (34, 35, 36, 255)),
        ("disabled", (58, 59, 60), (66, 67, 68, 255), (46, 47, 48, 255)),
    ):
        im = Image.new("RGBA", (16, 16), (*fill_c, 255))
        d = ImageDraw.Draw(im)
        d.line((0, 0, 15, 0), fill=hi_c)
        d.line((0, 0, 0, 15), fill=hi_c)
        d.line((0, 15, 15, 15), fill=sh_c)
        d.line((15, 0, 15, 15), fill=sh_c)
        if st_name != "disabled":
            # Exact Cohtml bevel intersection: 30% black shadow composited over 10% white highlight
            cor_c = _premul_over(hi_c, (0, 0, 0, 0.30))
            d.point((15, 0), fill=cor_c)
            d.point((0, 15), fill=cor_c)
        _save_skin(f"pack_cell_{st_name}", im, slices=(2, 2, 2, 2))

    # 3. A center sample belongs to the first half of the bevel. An odd source
    # height keeps this rule at 3x and splits evenly at 2x and 4x.
    parent_dark = (49, 50, 51)     # #313233 sidebar background
    sel_fill = (72, 73, 74)        # #48494a selected/hovered row background
    prs_fill = (36, 36, 37)        # #242425 pressed row background

    def _save_2row_strip(name: str, row0: Tuple[int, int, int, int], row1: Tuple[int, int, int, int]) -> None:
        im = Image.new("RGBA", (4, 9), row1)
        ImageDraw.Draw(im).rectangle((0, 0, 3, 4), fill=row0)
        _save_skin(name, im, slices=None)

    # Selected & Hovered on SideMenu: top bevel = rgba(0,0,0,0.4) (outer on #313233, inner on #48494a)
    # bottom bevel = rgba(255,255,255,0.1) (inner on #48494a, outer on #313233)
    _save_2row_strip(
        "nav_selected_top",
        _blend_over(parent_dark, (0, 0, 0), 0.4),
        _blend_over(sel_fill, (0, 0, 0), 0.4),
    )
    _save_2row_strip(
        "nav_selected_bottom",
        (91, 92, 92, 255),
        (70, 71, 72, 255),
    )
    _save_2row_strip(
        "nav_hover_top",
        _blend_over(parent_dark, (255, 255, 255), 0.1),
        _blend_over(sel_fill, (255, 255, 255), 0.1),
    )
    _save_2row_strip(
        "nav_hover_bottom",
        _blend_over(sel_fill, (0, 0, 0), 0.4),
        _blend_over(parent_dark, (0, 0, 0), 0.4),
    )
    _save_2row_strip(
        "nav_pressed_top",
        _blend_over(parent_dark, (0, 0, 0), 0.8),
        _blend_over(prs_fill, (0, 0, 0), 0.8),
    )
    _save_2row_strip(
        "nav_selected_pressed_top",
        _blend_over(parent_dark, (0, 0, 0), 0.4),
        _blend_over(prs_fill, (0, 0, 0), 0.4),
    )
    _save_2row_strip(
        "nav_pressed_bottom",
        _blend_over(prs_fill, (255, 255, 255), 0.1),
        _blend_over(parent_dark, (255, 255, 255), 0.1),
    )
    _save_skin("nav_fill_default", Image.new("RGBA", (4, 4), (*parent_dark, 0)), slices=None)
    _save_skin("nav_fill_selected", Image.new("RGBA", (4, 4), (*sel_fill, 255)), slices=None)
    _save_skin("nav_gradient", _navigation_gradient(sel_fill), slices=None)
    _save_skin("nav_fill_hover", Image.new("RGBA", (4, 4), (*sel_fill, 255)), slices=None)
    _save_skin("nav_fill_pressed", Image.new("RGBA", (4, 4), (*prs_fill, 255)), slices=None)

    # 4. OreSwitch & HardcoreSwitch (all 8 states each, exact 30x16 protruding 3D thumb)
    for st in ("default", "hover", "pressed", "disabled"):
        _save_skin(f"switch_on_{st}", _make_switch_30x16(True, st, hardcore=False), slices=None)
        _save_skin(f"switch_off_{st}", _make_switch_30x16(False, st, hardcore=False), slices=None)
        _save_skin(f"switch_on_4x_{st}", _make_switch_30x16(True, st, scale=4), slices=None)
        for scale in (2, 3, 4):
            for checked, suffix in ((True, "on"), (False, "off")):
                skin = _make_switch_30x16(checked, st, hardcore=True, scale=scale)
                _save_skin(f"hardcore_switch_{suffix}_{scale}x_{st}", skin, slices=None)
    for scale in (2, 3, 4):
        for checked, suffix in ((True, "on"), (False, "off")):
            skin_t = _make_switch_30x16(checked, "pressed_touch", hardcore=True, scale=scale)
            _save_skin(f"hardcore_switch_{suffix}_{scale}x_pressed_touch", skin_t, slices=None)
    # Track-only switch skins used solely during 250ms active thumb transition (zero static regression)
    _save_skin("switch_track_default", _make_switch_30x16(True, "default", hardcore=False, include_thumb=False), slices=None)
    _save_skin("hardcore_switch_track_default", _make_switch_30x16(True, "default", hardcore=True, include_thumb=False), slices=None)

    # 5. Checkbox (12x12) & Diamond Radio (12x12) — exact Bedrock 1.26.71 neutral50 / primary interactive palette
    for checked in (False, True):
        for st in ("default", "hover", "pressed", "disabled"):
            im = Image.new("RGBA", (12, 12), (72, 73, 74, 0))
            d = ImageDraw.Draw(im)
            if st == "disabled":
                brd = (88, 88, 90, 255) if checked else (140, 141, 144, 255)
                bg = (177, 178, 181)
            elif checked:
                brd = (30, 30, 31, 255)
                bg = (42, 100, 28) if st == "hover" else ((29, 77, 19) if st == "pressed" else (60, 133, 39))
            else:
                brd = (30, 30, 31, 255)
                bg = (177, 178, 181) if st == "hover" else ((88, 88, 90) if st == "pressed" else (140, 141, 144))
            d.rectangle((0, 0, 11, 11), fill=brd)
            d.rectangle((1, 1, 10, 10), fill=(*bg, 255))
            if st != "disabled":
                cb_top = _blend_over(bg, (255, 255, 255), 0.2)
                cb_bot = _blend_over(bg, (255, 255, 255), 26 / 255)
                cb_cor = _blend_over(cb_top[:3], (255, 255, 255), 26 / 255)
                d.line((1, 1, 10, 1), fill=cb_top)
                d.line((1, 1, 1, 10), fill=cb_top)
                d.line((1, 10, 10, 10), fill=cb_bot)
                d.line((10, 1, 10, 10), fill=cb_bot)
                d.point((10, 1), fill=cb_cor)
                d.point((1, 10), fill=cb_cor)
            if checked:
                ck = (220, 222, 226, 255) if st == "disabled" else (255, 255, 255, 255)
                for px, py in ((2, 6), (3, 7), (4, 8), (5, 7), (6, 6), (7, 5), (8, 4), (9, 3)):
                    d.point((px, py), fill=ck)
            _save_skin(f"checkbox_{'on' if checked else 'off'}_{st}", im, slices=None)

            # Diamond Radio (exact pixel diamond silhouette inside 12x12)
            rim = Image.new("RGBA", (12, 12), (255, 255, 255, 0))
            cx_r = 5.5
            for y in range(12):
                for x in range(12):
                    md = abs(x - cx_r) + abs(y - cx_r)
                    if md <= 5.5:
                        if md >= 4.5:
                            rim.putpixel((x, y), brd)
                        elif checked and md <= 2.5:
                            dot = (220, 222, 226, 255) if st == "disabled" else (255, 255, 255, 255)
                            rim.putpixel((x, y), dot)
                        else:
                            rim.putpixel((x, y), (*bg, 255))
            _save_skin(f"radio_{'on' if checked else 'off'}_{st}", rim, slices=None)

    # 6. OreSlider skins (6px tall track & progress + 16x16 protruding 3D thumb + ticks)
    # The neutral and progress layers keep their original fills while the
    # handle is hovered. Two independent highlights overlap at opposite corners.
    for name, fill in (("track", (140, 141, 144)), ("progress", (60, 133, 39))):
        bar = Image.new("RGBA", (12, 6), (30, 30, 31, 255))
        draw = ImageDraw.Draw(bar)
        top = _blend_over(fill, (255, 255, 255), 0.2)
        bottom = _blend_over(fill, (255, 255, 255), 26 / 255)
        corner = _blend_over(top[:3], (255, 255, 255), 26 / 255)
        draw.rectangle((1, 1, 10, 4), fill=(*fill, 255))
        draw.line((1, 1, 10, 1), fill=top)
        draw.line((1, 1, 1, 4), fill=top)
        draw.line((1, 4, 10, 4), fill=bottom)
        draw.line((10, 1, 10, 4), fill=bottom)
        draw.point((1, 4), fill=corner)
        draw.point((10, 1), fill=corner)
        for suffix in ("", "_hover"):
            _save_skin(name + suffix, bar, slices=(2, 2, 2, 2))

    # Official Bedrock 1.26.71 disabled slider rail:
    #   track_disabled:    #b1b2b5 fill, #8c8d90 border, 20%/10% white bevels
    #   progress_disabled: #b1b2b5 fill, #58585a border, 20%/10% white bevels
    dis_fill = (177, 178, 181)
    d_top = _blend_over(dis_fill, (255, 255, 255), 0.2)
    d_bot = _blend_over(dis_fill, (255, 255, 255), 26 / 255)
    d_cor = _blend_over(d_top[:3], (255, 255, 255), 26 / 255)
    for d_name, d_brd in (("track_disabled", (140, 141, 144, 255)), ("progress_disabled", (88, 88, 90, 255))):
        disabled = Image.new("RGBA", (12, 6), d_brd)
        ddraw = ImageDraw.Draw(disabled)
        ddraw.rectangle((1, 1, 10, 4), fill=(*dis_fill, 255))
        ddraw.line((1, 1, 10, 1), fill=d_top)
        ddraw.line((1, 1, 1, 4), fill=d_top)
        ddraw.line((1, 4, 10, 4), fill=d_bot)
        ddraw.line((10, 1, 10, 4), fill=d_bot)
        ddraw.point((1, 4), fill=d_cor)
        ddraw.point((10, 1), fill=d_cor)
        _save_skin(d_name, disabled, slices=(2, 2, 2, 2))
    for st in ("default", "hover", "pressed", "disabled"):
        tim = Image.new("RGBA", (16, 16), (208, 209, 212, 0))
        _draw_thumb_16x16(tim, 0, 0, st)
        _save_skin(f"thumb_{st}", tim, slices=(2, 2, 4, 2) if st == "pressed" else (2, 2, 2, 4))
    # Touch switch pressed thumb darkens fill to #b1b2b5 while keeping default 0.6/0.4 specular (no :hover)
    ttim = Image.new("RGBA", (16, 16), (177, 178, 181, 0))
    ttd = ImageDraw.Draw(ttim)
    tt_top = _blend_over((177, 178, 181), (255, 255, 255), 0.6)
    tt_bot = _blend_over((177, 178, 181), (255, 255, 255), 0.4)
    tt_cor = _blend_over(tt_top[:3], (255, 255, 255), 0.4)
    ttd.rectangle((0, 0, 15, 15), fill=(30, 30, 31, 255))
    ttd.rectangle((1, 1, 14, 12), fill=(177, 178, 181, 255))
    ttd.line((1, 1, 14, 1), fill=tt_top)
    ttd.line((1, 1, 1, 12), fill=tt_top)
    ttd.line((1, 12, 14, 12), fill=tt_bot)
    ttd.line((14, 1, 14, 12), fill=tt_bot)
    ttd.point((14, 1), fill=tt_cor)
    ttd.point((1, 12), fill=tt_cor)
    ttd.rectangle((1, 13, 14, 14), fill=(88, 88, 90, 255))
    _save_skin("thumb_pressed_touch", ttim, slices=(2, 2, 2, 4))
    # Official disabled slider thumb keeps 0.6/0.4 white specular bevel over #b1b2b5 face & #58585a border
    stim = Image.new("RGBA", (16, 16), (177, 178, 181, 0))
    std = ImageDraw.Draw(stim)
    st_top = _blend_over((177, 178, 181), (255, 255, 255), 0.6)
    st_bot = _blend_over((177, 178, 181), (255, 255, 255), 0.4)
    st_cor = _blend_over(st_top[:3], (255, 255, 255), 0.4)
    std.rectangle((0, 0, 15, 15), fill=(88, 88, 90, 255))
    std.rectangle((1, 1, 14, 12), fill=(177, 178, 181, 255))
    std.line((1, 1, 14, 1), fill=st_top)
    std.line((1, 1, 1, 12), fill=st_top)
    std.line((1, 12, 14, 12), fill=st_bot)
    std.line((14, 1, 14, 12), fill=st_bot)
    std.point((14, 1), fill=st_cor)
    std.point((1, 12), fill=st_cor)
    std.rectangle((1, 13, 14, 14), fill=(140, 141, 144, 255))
    _save_skin("slider_thumb_disabled", stim, slices=(2, 2, 2, 4))

    _save_skin("step_active", Image.new("RGBA", (2, 4), (29, 77, 19, 255)), slices=None)
    _save_skin("step_inactive", Image.new("RGBA", (1, 4), (30, 30, 31, 255)), slices=None)
    _save_skin("step_disabled", Image.new("RGBA", (1, 4), (140, 141, 144, 255)), slices=None)
    _save_skin("step_disabled_active", Image.new("RGBA", (1, 4), (88, 88, 90, 255)), slices=None)

    # 7. Recessed Input / SearchBar skins (`baseTextField` 2px top recessed inner shadow;
    # default/hover/disabled are 12x12 (`slices=(2,2,3,2)`), focused is 14x14 (`slices=(2,2,4,2)`)
    # matching official Bedrock 1.26.71 `hbui/basetextfield_focused.png` 1px outer white ring!)
    for st_name, fill_c, brd_c, shadow_c in (
        ("default", (49, 50, 51), (30, 30, 31), (36, 36, 37)),
        ("hover", (49, 50, 51), (30, 30, 31), (36, 36, 37)),
        ("disabled", (177, 178, 181), (88, 88, 90), (140, 141, 144)),
    ):
        fim = Image.new("RGBA", (12, 12), (*brd_c, 255))
        fd = ImageDraw.Draw(fim)
        fd.rectangle((1, 1, 10, 10), fill=(*fill_c, 255))
        # Top 2px recessed inner shadow matching baseTextField_recessed_default
        fd.rectangle((1, 1, 10, 2), fill=(*shadow_c, 255))
        _save_skin(f"field_{st_name}", fim, slices=(2, 2, 3, 2))

    # Official `baseTextField_focused`: 1px white outer focus ring (`outset: 0.2rem = 1px`)
    # wrapping the exact 1px `#1e1e1f` border, 2px `#242425` recessed shadow, and `#313233` fill.
    ff = Image.new("RGBA", (14, 14), (255, 255, 255, 255))
    ffd = ImageDraw.Draw(ff)
    ffd.rectangle((1, 1, 12, 12), fill=(30, 30, 31, 255))
    ffd.rectangle((2, 2, 11, 11), fill=(49, 50, 51, 255))
    ffd.rectangle((2, 2, 11, 3), fill=(36, 36, 37, 255))
    _save_skin("field_focused", ff, slices=(2, 2, 4, 2))

    # Official `neutral90` indented-setting recessed variants (`baseTextField_recessed_default` /
    # `baseTextField_recessed_focused`): 1px `#1e1e1f` border + 2px `#1e1e1f` top recessed shadow
    # over `#242425` `(36, 36, 37)` fill.
    frd = Image.new("RGBA", (12, 12), (30, 30, 31, 255))
    frdd = ImageDraw.Draw(frd)
    frdd.rectangle((1, 3, 10, 10), fill=(36, 36, 37, 255))
    _save_skin("field_recessed_default", frd, slices=(2, 2, 3, 2))

    frf = Image.new("RGBA", (14, 14), (255, 255, 255, 255))
    frfd = ImageDraw.Draw(frf)
    frfd.rectangle((1, 1, 12, 12), fill=(30, 30, 31, 255))
    frfd.rectangle((2, 4, 11, 11), fill=(36, 36, 37, 255))
    _save_skin("field_recessed_focused", frf, slices=(2, 2, 4, 2))

    # 8. Header, Dividers, Scrollbar & Shadows
    # Header surface (21px #e6e8eb + 1px #ebedef subtle edge + 2px #b1b2b5 bottom lip -> slices=(1,1,1,3) on 8x8)
    hdr = Image.new("RGBA", (8, 8), (230, 232, 235, 255))
    hd = ImageDraw.Draw(hdr)
    hd.line((0, 5, 7, 5), fill=(235, 237, 239, 255))
    hd.rectangle((0, 6, 7, 7), fill=(177, 178, 181, 255))
    _save_skin("header_bar", hdr, slices=(1, 1, 1, 3))

    # Header right divider (1px dark #a1a2a4 + 1px white #ffffff — verified 1:1 on Official 1.26.71!)
    hdiv = Image.new("RGBA", (2, 22), (255, 255, 255, 255))
    ImageDraw.Draw(hdiv).line((0, 0, 0, 20), fill=(161, 162, 164, 255))
    hdiv.putpixel((0, 21), (180, 181, 182, 255))
    _save_skin("header_divider", hdiv, slices=None)

    # OptionPanel 2px groove divider (top #333334 dark, bottom #5a5b5c light)
    sdiv = Image.new("RGBA", (4, 2))
    ImageDraw.Draw(sdiv).line((0, 0, 3, 0), fill=(51, 51, 52, 255))
    ImageDraw.Draw(sdiv).line((0, 1, 3, 1), fill=(90, 91, 92, 255))
    _save_skin("section_divider", sdiv, slices=None)

    # Right-pane fixed top 12.5% black shadow strip
    _save_skin("content_top_shadow", Image.new("RGBA", (4, 2), (0, 0, 0, 32)), slices=None)

    # qp uses an opaque neutral60 rail over either column.
    strk = Image.new("RGBA", (6, 12), (255, 255, 255, 0))
    ImageDraw.Draw(strk).rectangle((2, 0, 3, 11), fill=(88, 88, 90, 255))
    _save_skin("scroll_track", strk, slices=(2, 2, 2, 2))

    # Official Bedrock 1.26.71 `.c2111d6c73db18cc62d4` has static #e6e8eb face (0px hover/pressed diff)
    for st_name, fill_c in (
        ("default", (230, 232, 235)),
        ("hover", (230, 232, 235)),
        ("pressed", (230, 232, 235)),
    ):
        sth = Image.new("RGBA", (6, 14), (0, 0, 0, 0))
        sd = ImageDraw.Draw(sth)
        sd.rectangle((0, 0, 5, 12), fill=(0, 0, 0, 255))
        sd.rectangle((1, 1, 4, 9), fill=(*fill_c, 255))
        top_spec = (*_blend_over(fill_c, (255, 255, 255), 0.60)[:3], 255)
        right_spec = (*_blend_over(fill_c, (255, 255, 255), 0.40)[:3], 255)
        sd.line((1, 1, 4, 1), fill=top_spec)
        sd.line((1, 1, 1, 9), fill=top_spec)
        sd.line((4, 2, 4, 9), fill=right_spec)
        sd.line((1, 9, 4, 9), fill=right_spec)
        corner = _blend_over(top_spec[:3], (255, 255, 255), 0.40)
        sd.point((4, 1), fill=corner)
        sd.point((1, 9), fill=corner)
        sd.rectangle((1, 10, 4, 11), fill=(88, 88, 90, 255))
        # Full-width 20% black drop shadow below thumb
        sd.line((0, 13, 5, 13), fill=(0, 0, 0, 51))
        _save_skin(f"scroll_thumb_{st_name}", sth, slices=(2, 2, 2, 5))

    # 9. Cards, Modal, Dropdown Menu & Gameplay / DDUI / Editor Containers
    # Raised Dark Card / Option Card / Dropdown Menu (1px #1e1e1f border + #48494a fill + subtle top highlight)
    card = Image.new("RGBA", (12, 12), (30, 30, 31, 255))
    cd = ImageDraw.Draw(card)
    cd.rectangle((1, 1, 10, 10), fill=(72, 73, 74, 255))
    cd.line((1, 1, 10, 1), fill=_blend_over((72, 73, 74), (255, 255, 255), 0.12))
    cd.line((1, 10, 10, 10), fill=_blend_over((72, 73, 74), (0, 0, 0), 0.25))
    _save_skin("panel_elevated_dark", card, slices=(2, 2, 2, 2))

    mcard = Image.new("RGBA", (16, 16), (30, 30, 31, 255))
    md = ImageDraw.Draw(mcard)
    md.rectangle((1, 1, 14, 12), fill=(49, 50, 51, 255))
    md.line((1, 1, 14, 1), fill=_blend_over((49, 50, 51), (255, 255, 255), 0.15))
    md.rectangle((1, 13, 14, 14), fill=(24, 24, 25, 255))
    _save_skin("modal_dialog_dark", mcard, slices=(3, 3, 3, 4))

    # Classic Gameplay Container Panel (`#c6c6c6` light grey classic Minecraft bevel!)
    mcp = Image.new("RGBA", (16, 16), (0, 0, 0, 255))
    mcd = ImageDraw.Draw(mcp)
    mcd.rectangle((1, 1, 14, 14), fill=(198, 198, 198, 255))
    mcd.rectangle((1, 1, 13, 2), fill=(255, 255, 255, 255))
    mcd.rectangle((1, 1, 2, 13), fill=(255, 255, 255, 255))
    mcd.rectangle((2, 13, 14, 14), fill=(85, 85, 85, 255))
    mcd.rectangle((13, 2, 14, 14), fill=(85, 85, 85, 255))
    _save_skin("mc_panel_classic", mcp, slices=(4, 4, 4, 4))

    # Gameplay ItemSlot (18x18 safe 9-slice `(2, 2, 2, 2)` — mathematically impossible to overflow!)
    for st_name, fill_c, tl_c, br_c, outline_c in (
        ("default", (139, 139, 139, 255), (55, 55, 55, 255), (255, 255, 255, 255), None),
        ("hover", (180, 180, 180, 255), (55, 55, 55, 255), (255, 255, 255, 255), (255, 255, 255, 255)),
        ("pressed", (112, 112, 112, 255), (38, 38, 38, 255), (220, 220, 220, 255), (255, 255, 255, 255)),
        ("selected", (155, 155, 155, 255), (55, 55, 55, 255), (255, 255, 255, 255), (255, 255, 255, 255)),
        ("hotbar_default", (58, 58, 60, 220), (30, 30, 31, 255), (110, 110, 114, 255), None),
        ("hotbar_hover", (92, 92, 96, 235), (30, 30, 31, 255), (255, 255, 255, 255), (255, 255, 255, 255)),
        ("hotbar_selected", (84, 84, 88, 240), (255, 255, 255, 255), (255, 255, 255, 255), (240, 244, 248, 255)),
    ):
        sim = Image.new("RGBA", (18, 18), fill_c)
        sd = ImageDraw.Draw(sim)
        sd.line((0, 0, 16, 0), fill=tl_c)
        sd.line((0, 0, 0, 16), fill=tl_c)
        sd.line((1, 17, 17, 17), fill=br_c)
        sd.line((17, 1, 17, 17), fill=br_c)
        if outline_c is not None:
            sd.rectangle((0, 0, 17, 17), outline=outline_c)
        _save_skin(f"slot_{st_name}", sim, slices=(2, 2, 2, 2))

    # Authentic 14x14 pixel-art Furnace Flame (empty dark pit & lit multi-tone fire) + 22x16 Progress Arrow
    flame_bg = Image.new("RGBA", (14, 14), (198, 198, 198, 0))
    flame_lit = Image.new("RGBA", (14, 14), (255, 160, 0, 0))
    flame_rows = [
        "......1.......",
        ".....12.......",
        "....122..1....",
        "...1232.12....",
        "..123321221...",
        "..123322321...",
        ".12343333321..",
        ".12344334321..",
        ".12344444321..",
        ".12334443321..",
        "..123444321...",
        "..112344321...",
        "...11222211...",
        "....111111....",
    ]
    flame_palette = {
        "1": (214, 72, 14, 255),
        "2": (244, 133, 21, 255),
        "3": (252, 198, 45, 255),
        "4": (255, 245, 157, 255),
    }
    for y, row_s in enumerate(flame_rows):
        for x, ch in enumerate(row_s):
            if ch in flame_palette:
                flame_bg.putpixel((x, y), (85, 85, 85, 255))
                flame_lit.putpixel((x, y), flame_palette[ch])
    _save_skin("furnace_flame_empty", flame_bg, slices=None)
    _save_skin("furnace_flame_full", flame_lit, slices=None)

    arrow_bg = Image.new("RGBA", (22, 16), (85, 85, 85, 0))
    arrow_lit = Image.new("RGBA", (22, 16), (255, 255, 255, 0))
    for y in range(16):
        for x in range(22):
            in_shaft = (6 <= y <= 9) and (0 <= x <= 14)
            head_half = 7 - (x - 14)
            in_head = (14 <= x <= 21) and (abs(y - 7.5) <= head_half + 0.5)
            if in_shaft or in_head:
                arrow_bg.putpixel((x, y), (139, 139, 139, 255))
                arrow_lit.putpixel((x, y), (255, 255, 255, 255))
    _save_skin("furnace_arrow_empty", arrow_bg, slices=None)
    _save_skin("furnace_arrow_full", arrow_lit, slices=None)

    # Editor Dark Inspector Panel & Recessed Coordinate Input
    ep = Image.new("RGBA", (12, 12), (30, 30, 31, 255))
    ImageDraw.Draw(ep).rectangle((1, 1, 10, 10), fill=(49, 50, 51, 255))
    _save_skin("editor_panel_dark", ep, slices=(2, 2, 2, 2))

    # Batch 1 Play & CreateNewWorld exact skins (verified against live :4173/harness/ DOM & atlas)
    # 1) vanilla-neutral60 flat bevelled button (all-worlds-layout-button 24x24: 1px #1e1e1f border + 1px bevel, no lip)
    for st_name, fill_c, brd_c in (
        ("default", (88, 88, 90), (30, 30, 31, 255)),
        ("hover", (72, 73, 74), (30, 30, 31, 255)),
        ("pressed", (49, 50, 51), (30, 30, 31, 255)),
        ("disabled", (72, 73, 74), (140, 141, 144, 255)),
    ):
        im = Image.new("RGBA", (16, 16), brd_c)
        d = ImageDraw.Draw(im)
        d.rectangle((1, 1, 14, 14), fill=(*fill_c, 255))
        hi = _blend_over(fill_c, (255, 255, 255), 0.10)
        sh = _blend_over(fill_c, (0, 0, 0), 0.30)
        cor = _premul_over(hi, (0, 0, 0, 0.30))
        d.line((1, 1, 14, 1), fill=hi)
        d.line((1, 1, 1, 14), fill=hi)
        d.line((1, 14, 14, 14), fill=sh)
        d.line((14, 1, 14, 14), fill=sh)
        d.point((14, 1), fill=cor)
        d.point((1, 14), fill=cor)
        _save_skin(f"btn_neutral60_{st_name}", im, slices=(2, 2, 2, 2))

    # 2) Play Realms translucent left panel (vanilla-neutralAlpha60: 1px #000 border + rgba(0,0,0,0.6) fill)
    rp_im = Image.new("RGBA", (16, 16), (0, 0, 0, 255))
    ImageDraw.Draw(rp_im).rectangle((1, 1, 14, 14), fill=(0, 0, 0, 153))
    _save_skin("realm_panel_alpha60", rp_im, slices=(2, 2, 2, 2))

    # 3) Play Realms left list item (vanilla-neutralAlpha60 interactive rows, 9-slice safe)
    _save_skin("realm_list_item_default", Image.new("RGBA", (16, 16), (0, 0, 0, 0)), slices=(2, 2, 2, 2))
    for st_name, fill_c, top_a, bot_a in (
        ("selected", (72, 73, 74), 0.40, 0.10),
        ("hover", (72, 73, 74), 0.40, 0.10),
        ("pressed", (36, 36, 37), 0.80, 0.10),
    ):
        rim = Image.new("RGBA", (16, 16), (*fill_c, 255))
        rd = ImageDraw.Draw(rim)
        rd.line((0, 0, 15, 0), fill=_blend_over(fill_c, (0, 0, 0), top_a))
        rd.line((0, 15, 15, 15), fill=_blend_over(fill_c, (255, 255, 255), bot_a))
        _save_skin(f"realm_list_item_{st_name}", rim, slices=(2, 2, 2, 2))

    # 4) Official Hardcore World Card 36x11 9-slice border (`slices=(6,6,3,3)`)
    hc_src = RP_ROOT / "textures" / "pyreact_ore" / "hbui" / "hardcore-mode-border.png"
    if hc_src.is_file():
        hc_im = Image.open(hc_src).convert("RGBA")
        _save_skin("hardcore_world_border", hc_im, slices=(6, 6, 3, 3))

    # 5) MediaTileCard footer skins (SeedTemplates & PlayServers cards: 1px #1e1e1f top border + fill + 2px #313233 lip)
    for st_name, fill_c, lip_c in (
        ("default", (72, 73, 74), (49, 50, 51)),
        ("hover", (88, 88, 90), (49, 50, 51)),
        ("pressed", (88, 88, 90), (88, 88, 90)),
        ("pressed_touch", (72, 73, 74), (72, 73, 74)),
        ("disabled", (72, 73, 74), (49, 50, 51)),
    ):
        cim = Image.new("RGBA", (16, 16), (*fill_c, 255))
        cd = ImageDraw.Draw(cim)
        cd.line((0, 0, 15, 0), fill=(30, 30, 31, 255))
        cd.rectangle((0, 14, 15, 15), fill=(*lip_c, 255))
        _save_skin(f"media_tile_footer_{st_name}", cim, slices=(2, 2, 2, 3))

    # 6) Play Servers Snowball Showdown hero backdrop (official experienceBackgroundMask over #2b2c2e)
    hero_src = RP_ROOT / "textures" / "pyreact_ore" / "protocol_fallbacks" / "id_server_snowball_hero_c53af732.png"
    mask_src = RP_ROOT / "textures" / "pyreact_ore" / "hbui" / "experiencebackgroundmask.png"
    if hero_src.is_file() and mask_src.is_file():
        h_im = Image.open(hero_src).convert("RGBA").resize((630, 354), Image.BILINEAR)
        m_im = Image.open(mask_src).convert("RGBA").resize((630, 354), Image.BILINEAR)
        bg_im = Image.new("RGBA", (630, 354), (43, 44, 46, 255))
        h_arr = np.asarray(h_im, dtype=np.float32)
        m_a = (np.asarray(m_im, dtype=np.float32)[:, :, 3:4]) / 255.0
        b_arr = np.asarray(bg_im, dtype=np.float32)
        comp = np.clip(np.round(h_arr[:, :, :3] * m_a + b_arr[:, :, :3] * (1.0 - m_a)), 0, 255).astype(np.uint8)
        out_rgba = np.concatenate([comp, np.full((354, 630, 1), 255, dtype=np.uint8)], axis=2)
        _save_skin("server_snowball_hero_masked", Image.fromarray(out_rgba, mode="RGBA"), slices=None)

    generate_modal_menu_skins()
    return dict(SKIN_SLICES_MANIFEST)


def _patch_img(texture: str, size=("100%", "100%"), slices=(2, 2, 2, 4), visible: Optional[bool] = None) -> dict:
    """Build JSON UI image def; converts `(L, R, T, B)` API slices -> JSON UI `[L, T, R, B]`."""
    d = {
        "type": "image",
        "texture": TEX_PREFIX + texture,
        "size": list(size),
        "keep_ratio": False,
    }
    if slices is not None:
        d["nineslice_size"] = [slices[0], slices[2], slices[1], slices[3]]
    if visible is not None:
        d["visible"] = visible
    return d


def _build_scroll_branch(is_touch: bool) -> dict:
    if is_touch:
        touch = {
            "size": "$pane_size_touch",
            "offset": "$scrolling_pane_offset",
            "$use_touch_mode": True,
            "$scroll_track_image_control": "common.empty_panel",
            "$scroll_box_mouse_image_control": f"{NS}.scroll_thumb_default",
            "$allow_scroll_even_when_content_fits": "$allow_scrolling_even_when_content_fits",
            "variables": [
                {"requires": "$wider_scroll_area", "$pane_size_touch": "$scrolling_pane_size_touch"},
                {"requires": "(not $wider_scroll_area)", "$pane_size_touch": "$scrolling_pane_size"},
            ],
        }
        for name in (
            "scroll_bar_contained",
            "scroll_box_visible",
            "background_size",
            "background_offset",
            "scroll_view_port_size",
            "scroll_view_port_max_size",
            "scroll_view_port_offset",
            "scroll_bar_left_padding_size",
            "scroll_bar_right_padding_size",
            "view_port_size",
            "scroll_size",
        ):
            touch["$" + name] = "$" + name + "_touch"
        return touch
    return {
        "size": "$scrolling_pane_size",
        "offset": "$scrolling_pane_offset",
        "$scroll_size": [6, "100%"],
        "$scroll_bar_left_padding_size": [0, 0],
        "$scroll_bar_right_padding_size": [0, 0],
        "$scroll_track_image_control": f"{NS}.scroll_track",
        "$scroll_box_mouse_image_control": f"{NS}.scroll_thumb_default",
        "controls": [
            {
                "scroll_view@common.scroll_view_control": {
                    "allow_scroll_even_when_content_fits": "$allow_scroll_even_when_content_fits",
                    "scroll_speed": 40,
                }
            }
        ],
    }


def _build_receiver_def(multiline: bool = False) -> dict:
    """Offscreen native `text_edit_box` Post-IME receiver (`visible: False` while idle)."""
    disp = {
        "alpha": 0.0,
        "locked_alpha": 0.0,
        "$text_alpha": 0.0,
        "$locked_text_alpha": 0.0,
        "$disabled_alpha": 0.0,
        "size": [1, 1],
        "anchor_from": "top_left",
        "anchor_to": "top_left",
        "offset": [0, 0],
    }
    return {
        "$focus_enabled": True,
        "focus_enabled": True,
        "hover_enabled": True,
        "default_focus_precedence": 0,
        "$text_box_name": f"%{NS}.ore_input_receiver",
        "$text_edit_box_content_binding_name": f"#{NS}.ore_input_receiver_content",
        "$place_holder_text": "",
        "$text_background_default": f"{NS}.empty_image",
        "$text_background_hover": f"{NS}.empty_image",
        "anchor_from": "top_left",
        "anchor_to": "top_left",
        "offset": [-10000, -10000],
        "size": [1, 1],
        "layer": 0,
        "visible": False,
        "max_length": 32767,
        "enabled_newline": bool(multiline),
        "controls": [
            {"default@OreUI.empty_image": {}},
            {"hover@OreUI.empty_image": {}},
            {"pressed@OreUI.empty_image": {}},
            {"locked@OreUI.empty_image": {}},
            {
                "centering_panel": {
                    "type": "panel",
                    "anchor_from": "top_left",
                    "anchor_to": "top_left",
                    "size": [1, 1],
                    "controls": [
                        {
                            "clipper_panel": {
                                "type": "panel",
                                "anchor_from": "top_left",
                                "anchor_to": "top_left",
                                "size": [1, 1],
                                "clips_children": True,
                                "controls": [
                                    {"display_text@common.text_edit_box_label": disp},
                                    {
                                        "place_holder_control@common.text_edit_box_place_holder_label": {
                                            "visible": False,
                                            "alpha": 0.0,
                                            "size": [1, 1],
                                        }
                                    },
                                ],
                            }
                        }
                    ],
                }
            },
        ],
    }


def _build_input_controls(search: bool = False, multiline: bool = False, readonly: bool = False) -> list:
    if readonly:
        return [
            {"background": _patch_img("field_disabled", slices=(2, 2, 3, 2))},
            {
                "centering_panel": {
                    "type": "panel",
                    "anchor_from": "top_left",
                    "anchor_to": "top_left",
                    "layer": 2,
                    "size": ["100%", "100%"],
                    "controls": [
                        {
                            "clipper_panel": {
                                "type": "panel",
                                "anchor_from": "top_left",
                                "anchor_to": "top_left",
                                "size": ["100% - 26px" if search else "100% - 14px", "100%"],
                                "offset": [7, 0],
                                "clips_children": True,
                                "controls": [],
                            }
                        }
                    ],
                }
            },
        ]

    recv_tmpl = f"{NS}.multiline_input_receiver" if multiline else f"{NS}.input_receiver"
    default_img = dict(
        _patch_img("field_default", slices=(2, 2, 3, 2), visible=True),
        anchor_from="top_left",
        anchor_to="top_left",
        offset=[0, 0],
        layer=1,
    )
    focused_img = dict(
        _patch_img("field_focused", size=("100% + 2px", "100% + 2px"), slices=(2, 2, 4, 2), visible=False),
        anchor_from="top_left",
        anchor_to="top_left",
        offset=[-1, -1],
        layer=2,
    )
    locked_img = dict(
        _patch_img("field_disabled", slices=(2, 2, 3, 2), visible=False),
        anchor_from="top_left",
        anchor_to="top_left",
        offset=[0, 0],
        layer=1,
    )

    return [
        {"default": default_img},
        {"focused": focused_img},
        {"locked": locked_img},
        {
            "centering_panel": {
                "type": "panel",
                "anchor_from": "top_left",
                "anchor_to": "top_left",
                "layer": 3,
                "size": ["100%", "100%"],
                "controls": [
                    {
                        "clipper_panel": {
                            "type": "panel",
                            "anchor_from": "top_left",
                            "anchor_to": "top_left",
                            "size": ["100% - 26px" if search else "100% - 14px", "100%"],
                            "offset": [7, 0],
                            "clips_children": True,
                            "controls": [
                                {
                                    "selection_layer": {
                                        "type": "panel",
                                        "anchor_from": "top_left",
                                        "anchor_to": "top_left",
                                        "offset": [0, 0],
                                        "size": ["100%", "100%"],
                                        "layer": 1,
                                    }
                                },
                                {
                                    "text_layer": {
                                        "type": "panel",
                                        "anchor_from": "top_left",
                                        "anchor_to": "top_left",
                                        "offset": [0, 0],
                                        "size": ["100%", "100%"],
                                        "layer": 2,
                                    }
                                },
                                {
                                    "caret": {
                                        "type": "image",
                                        "anchor_from": "top_left",
                                        "anchor_to": "top_left",
                                        "offset": [0, 0],
                                        "size": [1, 10],
                                        "layer": 4,
                                        "visible": False,
                                        "keep_ratio": False,
                                        "texture": "textures/ui/white_bg",
                                        "color": [108.0 / 255.0, 195.0 / 255.0, 73.0 / 255.0],
                                    }
                                },
                            ],
                        }
                    }
                ],
            }
        },
        {"ore_input_sensor@OreUI.input_sensor": {}},
        {f"ore_native_receiver@{recv_tmpl}": {}},
    ]


def build_oreui_json() -> dict:
    """Build complete `resource_pack/ui/OreUI.json` scoped template definitions."""
    auto_touch = dict(_build_scroll_branch(True), ignored="(not $touch)")
    auto_mouse = dict(_build_scroll_branch(False), ignored="$touch")

    def _nav_state_panel(top_tex: Optional[str], fill_tex: str, bot_tex: Optional[str]) -> dict:
        ctrls = []
        if top_tex:
            ctrls.append(
                {
                    "top_bevel": {
                        "type": "image",
                        "texture": TEX_PREFIX + top_tex,
                        "anchor_from": "top_left",
                        "anchor_to": "top_left",
                        "size": ["100%", 1],
                        "offset": [0, 0],
                        "keep_ratio": False,
                    }
                }
            )
            ctrls.append(
                {
                    "mid_fill": {
                        "type": "image",
                        "texture": TEX_PREFIX + fill_tex,
                        "anchor_from": "top_left",
                        "anchor_to": "top_left",
                        "size": ["100%", "100% - 2px"],
                        "offset": [0, 1],
                        "keep_ratio": False,
                    }
                }
            )
            ctrls.append(
                {
                    "bot_bevel": {
                        "type": "image",
                        "texture": TEX_PREFIX + bot_tex,
                        "anchor_from": "bottom_left",
                        "anchor_to": "bottom_left",
                        "size": ["100%", 1],
                        "offset": [0, 0],
                        "keep_ratio": False,
                    }
                }
            )
        else:
            ctrls.append(
                {
                    "mid_fill": {
                        "type": "image",
                        "texture": TEX_PREFIX + fill_tex,
                        "size": ["100%", "100%"],
                        "keep_ratio": False,
                    }
                }
            )
        return {
            "type": "panel",
            "anchor_from": "top_left",
            "anchor_to": "top_left",
            "layer": 0,
            "size": ["100%", "100%"],
            "controls": ctrls,
        }

    ore_json = {
        "namespace": NS,
        "empty_image": {
            "type": "image",
            "size": [0, 0],
            "alpha": 0.0,
            "texture": TEX_PREFIX + "transparent",
        },
        "pixel_glyph": {
            "type": "image",
            "anchor_from": "top_left",
            "anchor_to": "top_left",
            "offset": [0, 0],
            "size": [0, 0],
            "layer": 1,
            "visible": False,
            "bilinear": False,
            "keep_ratio": False,
            "texture": "textures/pyreact_ore/type/seven_v2_000",
            "uv": [0, 0],
            "uv_size": [1, 1],
        },
        "smooth_glyph": {
            "type": "image",
            "anchor_from": "top_left",
            "anchor_to": "top_left",
            "offset": [0, 0],
            "size": [0, 0],
            "layer": 1,
            "visible": False,
            "bilinear": True,
            "keep_ratio": False,
            "texture": "textures/pyreact_ore/type/cjk32_reg_000",
            "uv": [0, 0],
            "uv_size": [1, 1],
        },
        "glyph@OreUI.smooth_glyph": {},
        "smooth_image@PyreactBase.image": {"bilinear": True},
        "field_text": {
            "type": "panel",
            "anchor_from": "top_left",
            "anchor_to": "top_left",
            "offset": [0, 0],
            "size": [0, 0],
            "layer": 2,
            "visible": True,
        },
        "input_sel_rect": {
            "type": "image",
            "anchor_from": "top_left",
            "anchor_to": "top_left",
            "offset": [0, 0],
            "size": [0, 0],
            "layer": 1,
            "visible": False,
            "keep_ratio": False,
            "texture": "textures/ui/white_bg",
            # Official Bedrock 1.26.71 Cohtml default `selection-background-color = 0x458FF9FF`
            # (`rgba(69, 143, 249, 1.0)` opaque blue behind `#ffffff` text, `sub_1800E3AA4`).
            "color": [69.0 / 255.0, 143.0 / 255.0, 249.0 / 255.0],
            "alpha": 1.0,
        },
        "input_sensor@PyreactBase.button": {
            "$focus_enabled": False,
            "focus_enabled": False,
            "is_handle_button_move_event": True,
            "visible": True,
            "anchor_from": "top_left",
            "anchor_to": "top_left",
            "offset": [0, 0],
            "size": ["100%", "100%"],
            "layer": 6,
            "sound_name": "random.click",
            "sound_volume": 0.0,
            "controls": [
                {"default@OreUI.empty_image": {}},
                {"hover@OreUI.empty_image": {}},
                {"pressed@OreUI.empty_image": {}},
            ],
        },
        "input_receiver@PyreactBase.input": _build_receiver_def(multiline=False),
        "multiline_input_receiver@PyreactBase.input": _build_receiver_def(multiline=True),
        "clip_panel@PyreactBase.panel": {
            "clips_children": True,
        },
        "prop_alpha_panel@PyreactBase.panel": {
            "propagate_alpha": True,
        },
        "toast_grey_border": {
            "type": "image",
            "anchor_from": "top_left",
            "anchor_to": "top_left",
            "offset": [0, 0],
            "size": ["100%", "100%"],
            "layer": 1,
            "visible": False,
            "texture": "textures/ui/greyBorder",
            "nineslice_size": 4,
            "color": [1, 1, 1],
            "keep_ratio": False,
            "is_new_nine_slice": False,
        },
        "pressable@PyreactBase.button": {
            "$focus_enabled": False,
            "focus_enabled": False,
            "is_handle_button_move_event": True,
            "sound_name": "random.click",
            "sound_volume": 0.0,
            "controls": [
                {"default@PyreactBase.image": {"layer": 0, "size": ["100%", "100%"], "texture": TEX_PREFIX + "btn_secondary_default"}},
                {"hover@PyreactBase.image": {"layer": 0, "size": ["100%", "100%"], "texture": TEX_PREFIX + "btn_secondary_hover"}},
                {"pressed@PyreactBase.image": {"layer": 0, "size": ["100%", "100%"], "texture": TEX_PREFIX + "btn_secondary_pressed"}},
                {
                    "content": {
                        "type": "panel",
                        "anchor_from": "top_left",
                        "anchor_to": "top_left",
                        "offset": [0, 0],
                        "size": ["100%", "100%"],
                        "layer": 3,
                    }
                },
            ],
        },
        "navigation_unselected@PyreactBase.button": {
            "$focus_enabled": False,
            "focus_enabled": False,
            "sound_name": "random.click",
            "sound_volume": 0.0,
            "controls": [
                {"default": _nav_state_panel(None, "nav_fill_default", None)},
                {"hover": _nav_state_panel("nav_hover_top", "nav_fill_hover", "nav_hover_bottom")},
                {"pressed": _nav_state_panel("nav_pressed_top", "nav_fill_pressed", "nav_pressed_bottom")},
                {
                    "content": {
                        "type": "panel",
                        "anchor_from": "top_left",
                        "anchor_to": "top_left",
                        "offset": [0, 0],
                        "size": ["100%", "100%"],
                        "layer": 3,
                    }
                },
            ],
        },
        "navigation_selected@PyreactBase.button": {
            "$focus_enabled": False,
            "focus_enabled": False,
            "sound_name": "random.click",
            "sound_volume": 0.0,
            "controls": [
                {"default": _nav_state_panel("nav_selected_top", "nav_fill_selected", "nav_selected_bottom")},
                {"hover": _nav_state_panel("nav_selected_top", "nav_fill_selected", "nav_selected_bottom")},
                {"pressed": _nav_state_panel("nav_pressed_top", "nav_fill_pressed", "nav_pressed_bottom")},
                {
                    "content": {
                        "type": "panel",
                        "anchor_from": "top_left",
                        "anchor_to": "top_left",
                        "offset": [0, 0],
                        "size": ["100%", "100%"],
                        "layer": 3,
                    }
                },
            ],
        },
        "scroll_track": _patch_img("scroll_track", size=("100%", "100% - 8px"), slices=(2, 2, 2, 2)),
        "scroll_thumb_default": dict(
            _patch_img("scroll_thumb_default", size=("100%", "100% - 7px"), slices=(2, 2, 2, 5)),
            anchor_from="top_left", anchor_to="top_left", offset=[0, 4],
        ),
        "scroll@PyreactBase.scrollBase": {
            "controls": [
                {"scroll_touch@common.scrolling_panel_base": auto_touch},
                {"scroll_mouse@common.scrolling_panel_base": auto_mouse},
            ]
        },
        "scroll_mouse_only@PyreactBase.scrollBase": {
            "controls": [
                {"scroll_mouse@common.scrolling_panel_base": _build_scroll_branch(False)},
            ]
        },
        "scroll_touch_only@PyreactBase.scrollBase": {
            "controls": [
                {"scroll_touch@common.scrolling_panel_base": _build_scroll_branch(True)},
            ]
        },
        "slider_track": dict(_patch_img("track", size=("100%", 6), slices=(2, 2, 2, 2)), anchor_from="left_middle", anchor_to="left_middle"),
        "slider_track_hover": dict(_patch_img("track_hover", size=("100%", 6), slices=(2, 2, 2, 2)), anchor_from="left_middle", anchor_to="left_middle"),
        "slider_progress": dict(_patch_img("progress", size=("100%", 6), slices=(2, 2, 2, 2)), anchor_from="left_middle", anchor_to="left_middle"),
        "slider_progress_hover": dict(_patch_img("progress_hover", size=("100%", 6), slices=(2, 2, 2, 2)), anchor_from="left_middle", anchor_to="left_middle"),
        "slider_bar_default": {
            "type": "panel",
            "anchor_from": "center",
            "anchor_to": "center",
            "size": ["100%", 6],
            "controls": [
                {
                    "slider_background@OreUI.slider_track": {
                        "layer": 1,
                    }
                },
                {
                    "slider_progress@OreUI.slider_progress": {
                        "layer": 3,
                        "visible": False,
                        "clip_direction": "left",
                        "clip_pixelperfect": False,
                    }
                },
                {
                    "ore_vis_progress@OreUI.slider_progress": {
                        "layer": 3,
                        "clip_direction": "left",
                        "clip_pixelperfect": False,
                    }
                },
                {
                    "ore_vis_thumb@OreUI.slider_thumb_default": {
                        "layer": 6,
                        "anchor_from": "top_left",
                        "anchor_to": "top_left",
                        "offset": [0, -5],
                    }
                },
            ],
        },
        "slider_bar_hover": {
            "type": "panel",
            "anchor_from": "center",
            "anchor_to": "center",
            "size": ["100%", 6],
            "controls": [
                {
                    "slider_background_hover@OreUI.slider_track_hover": {
                        "layer": 1,
                    }
                },
                {
                    "slider_progress_hover@OreUI.slider_progress_hover": {
                        "layer": 3,
                        "visible": False,
                        "clip_direction": "left",
                        "clip_pixelperfect": False,
                    }
                },
                {
                    "ore_vis_progress_hover@OreUI.slider_progress_hover": {
                        "layer": 3,
                        "clip_direction": "left",
                        "clip_pixelperfect": False,
                    }
                },
                {
                    "ore_vis_thumb_hover@OreUI.slider_thumb_hover": {
                        "layer": 6,
                        "anchor_from": "top_left",
                        "anchor_to": "top_left",
                        "offset": [0, -5],
                    }
                },
            ],
        },
        "slider_sensor@PyreactBase.button": {
            "$focus_enabled": False,
            "focus_enabled": False,
            "is_handle_button_move_event": True,
            "visible": True,
            "anchor_from": "top_left",
            "anchor_to": "top_left",
            "offset": [0, 0],
            "size": ["100%", "100%"],
            "layer": 8,
            "sound_name": "random.click",
            "sound_volume": 0.0,
            "controls": [
                {"default@OreUI.empty_image": {}},
                {"hover@OreUI.empty_image": {}},
                {"pressed@OreUI.empty_image": {}},
            ],
        },
        "slider_thumb_sensor@PyreactBase.button": {
            "$focus_enabled": False,
            "focus_enabled": False,
            "is_handle_button_move_event": True,
            "visible": True,
            "anchor_from": "top_left",
            "anchor_to": "top_left",
            "offset": [0, 0],
            "size": [16, 16],
            "layer": 9,
            "sound_name": "random.click",
            "sound_volume": 0.0,
            "controls": [
                {"default@OreUI.empty_image": {}},
                {"hover@OreUI.empty_image": {}},
                {"pressed@OreUI.empty_image": {}},
            ],
        },
        "slider_thumb_default": _patch_img("thumb_default", size=(16, 16), slices=(2, 2, 2, 4)),
        "slider_thumb_hover": _patch_img("thumb_hover", size=(16, 16), slices=(2, 2, 2, 4)),
        "slider_thumb_pressed": _patch_img("thumb_pressed", size=(16, 16), slices=(2, 2, 4, 2)),
        "slider_thumb_disabled": _patch_img("thumb_disabled", size=(16, 16), slices=(2, 2, 2, 4)),
        "slider_step": {
            "type": "image",
            "anchor_from": "top_left",
            "anchor_to": "top_left",
            "offset": [0, 0],
            "size": [2, 4],
            "layer": 3,
            "visible": False,
            "keep_ratio": False,
            "texture": TEX_PREFIX + "step_inactive",
        },
        "slider@PyreactBase.slider": {
            "$focus_enabled": False,
            "focus_enabled": False,
            "default_control": "slider_native_default",
            "hover_control": "slider_native_hover",
            "$slider_box_size": [16, 16],
            "$slider_box_layout": f"{NS}.empty_image",
            "$slider_box_hover_layout": f"{NS}.empty_image",
            "$slider_box_indent_layout": f"{NS}.empty_image",
            "$slider_box_locked_layout": f"{NS}.empty_image",
            "$slider_step_factory_control_ids": {},
            "controls": [
                {
                    "slider_box@common.slider_box": {
                        "$slider_box_layout": "$slider_box_layout",
                        "$slider_box_size": "$slider_box_size",
                        "$slider_track_button": "$slider_name",
                        "layer": 0,
                        "consume_hover_events": False,
                    }
                },
                {"slider_native_default@OreUI.empty_image": {}},
                {"slider_native_hover@OreUI.empty_image": {"visible": False}},
                {"slider_bar_default@OreUI.slider_bar_default": {}},
                {"slider_bar_hover@OreUI.slider_bar_hover": {"visible": False}},
                {"ore_drag_sensor@OreUI.slider_sensor": {}},
                {"ore_thumb_sensor@OreUI.slider_thumb_sensor": {}},
            ],
        },
        # Three-layer decoupled Ore inputs: host is a Panel containing visual layers,
        # transparent `ore_input_sensor`, and offscreen `ore_native_receiver` (`visible: False`
        # on idle so Bedrock FocusManager never auto-focuses it on screen open).
        "input@PyreactBase.panel": {
            "controls": _build_input_controls(search=False, multiline=False, readonly=False),
        },
        "search_input@PyreactBase.panel": {
            "controls": _build_input_controls(search=True, multiline=False, readonly=False),
        },
        "multiline_input@PyreactBase.panel": {
            "controls": _build_input_controls(search=False, multiline=True, readonly=False),
        },
        "readonly_input@PyreactBase.panel": {
            "controls": _build_input_controls(search=False, multiline=False, readonly=True),
        },
        "readonly_search_input@PyreactBase.panel": {
            "controls": _build_input_controls(search=True, multiline=False, readonly=True),
        },
        "readonly_multiline_input@PyreactBase.panel": {
            "controls": _build_input_controls(search=False, multiline=True, readonly=True),
        },
    }
    return ore_json


ROOT_TEMPLATE_ENTRIES: Tuple[str, ...] = (
    "ore_glyph_tmpl@OreUI.glyph",
    "ore_pixel_glyph_tmpl@OreUI.pixel_glyph",
    "ore_smooth_glyph_tmpl@OreUI.smooth_glyph",
    "ore_smooth_image_tmpl@OreUI.smooth_image",
    "ore_field_text_tmpl@OreUI.field_text",
    "ore_sel_rect_tmpl@OreUI.input_sel_rect",
    "ore_clip_panel_tmpl@OreUI.clip_panel",
    "ore_prop_alpha_panel_tmpl@OreUI.prop_alpha_panel",
    "ore_toast_grey_border_tmpl@OreUI.toast_grey_border",
    "ore_pressable_tmpl@OreUI.pressable",
    "ore_nav_unsel_tmpl@OreUI.navigation_unselected",
    "ore_nav_sel_tmpl@OreUI.navigation_selected",
    "ore_scroll_tmpl@OreUI.scroll",
    "ore_scroll_mouse_tmpl@OreUI.scroll_mouse_only",
    "ore_scroll_touch_tmpl@OreUI.scroll_touch_only",
    "ore_slider_tmpl@OreUI.slider",
    "ore_step_tmpl@OreUI.slider_step",
    "ore_input_tmpl@OreUI.input",
    "ore_search_input_tmpl@OreUI.search_input",
    "ore_multiline_input_tmpl@OreUI.multiline_input",
    "ore_readonly_input_tmpl@OreUI.readonly_input",
    "ore_readonly_search_input_tmpl@OreUI.readonly_search_input",
    "ore_readonly_multiline_input_tmpl@OreUI.readonly_multiline_input",
)


def write_jsonui_files() -> None:
    ui_dir = RP_ROOT / "ui"
    ui_dir.mkdir(parents=True, exist_ok=True)

    ore_json = build_oreui_json()
    (ui_dir / "OreUI.json").write_text(
        json.dumps(ore_json, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )

    src_pyreact_base = PYREACT_ROOT / "jsonui" / "PyreactBase.json"
    base_data = json.loads(src_pyreact_base.read_text(encoding="utf-8-sig"))
    controls: List[dict] = base_data["rootBase"]["controls"]
    for tmpl_key in ROOT_TEMPLATE_ENTRIES:
        if not any(tmpl_key in entry for entry in controls):
            controls.append({tmpl_key: {}})

    btn_def = base_data.get("button@common.button")
    if isinstance(btn_def, dict):
        btn_def["$focus_enabled"] = False
        btn_def["focus_enabled"] = False
        btn_def["sound_name"] = "random.click"
        btn_def["sound_volume"] = 0.0

    input_def = base_data.get("input@common.text_edit_box")
    if isinstance(input_def, dict):
        input_def["$place_holder_text"] = ""

    slider_def = base_data.get("slider@common.slider")
    if isinstance(slider_def, dict):
        slider_def["$focus_enabled"] = False
        for k in (
            "$background_default_control",
            "$background_hover_control",
            "$slider_box_layout",
            "$slider_box_hover_layout",
            "$slider_box_locked_layout",
            "$slider_box_indent_layout",
        ):
            slider_def[k] = "common.empty_panel"
        for k in ("$progress_default_control", "$progress_hover_control"):
            slider_def[k] = "OreUI.empty_image"
        slider_def["$slider_step_factory_control_ids"] = {}

    (ui_dir / "PyreactBase.json").write_text(
        json.dumps(base_data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    (ui_dir / "_ui_defs.json").write_text(
        json.dumps({"ui_defs": ["ui/PyreactBase.json", "ui/OreUI.json"]}, indent=2) + "\n",
        encoding="utf-8",
    )


def write_py27_skin_manifest(skins: Dict[str, Dict[str, object]]) -> None:
    out_py = REPO_ROOT / "oreui" / "tokens" / "skins_manifest.py"
    lines = [
        "# -*- coding: utf-8 -*-",
        '"""Auto-generated pre-composited Ore UI v2 9-slice skin manifest (Python 2.7)."""',
        "",
        "SKINS = {",
    ]
    for name in sorted(skins.keys()):
        info = skins[name]
        sl = tuple(info["slices"]) if info["slices"] is not None else None
        lines.append(
            "    %r: {'src': %r, 'width': %d, 'height': %d, 'slices': %r},"
            % (name, str(info["src"]), int(info["width"]), int(info["height"]), sl)
        )
    lines.append("}")
    lines.append("")
    out_py.write_text("\n".join(lines), encoding="utf-8")


def build_all_skins_and_jsonui() -> dict:
    skins = generate_all_skins()
    write_jsonui_files()
    write_py27_skin_manifest(skins)
    return {
        "skins_generated": len(skins),
        "skin_dir": str(SKIN_DIR),
        "oreui_json": str(RP_ROOT / "ui" / "OreUI.json"),
        "root_templates": len(ROOT_TEMPLATE_ENTRIES),
    }


if __name__ == "__main__":
    res = build_all_skins_and_jsonui()
    print(json.dumps(res, indent=2, ensure_ascii=False))
