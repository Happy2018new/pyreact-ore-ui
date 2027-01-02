# -*- coding: utf-8 -*-
"""Deterministic Step 7 NetEase ModSDK Complete Resource Pack Builder.

Builds & verifies:
  1. `resource_pack/manifest.json`, `ui/_ui_defs.json`, `ui/PyreactBase.json`, `ui/OreUI.json`
  2. `resource_pack/textures/pyreact_ore/skin/*.png` (via `tools/build_skin.py`, 0 color chunks,
     RGB alpha-bleed, `L+R<w & T+B<h` mathematical 9-slice gate)
  3. `resource_pack/textures/pyreact_ore/{hbui,editor,vanilla,gradients}/*.png` (all PNG, JPG,
     TGA, BMP, GIF sprite sheets, plus SVG & WebM frame PNGs)
  4. `resource_pack/textures/pyreact_ore/protocol_fallbacks/*.png` + `oreui/tokens/protocol_fallbacks.py`
     (exact deterministic 2D textures matching `:4173` for `id://`, `qr://`, `profile-img://`,
     `structure://`, `minimap://`, `geo-item://`, `paperdoll://`)
  5. `resource_pack/sounds/pyreact_ore/*.ogg` + `resource_pack/sounds/sound_definitions.json`
     (FSB5 -> WAV -> Vorbis `.ogg` via `ffmpeg`, isolated under `pyreact_ore.*` namespace with
     `"stream": false, "volume": 1.0` and 4 round-robin aliases `_0.._3` for rapid-fire clicks)
"""
from __future__ import annotations

import argparse
import base64
import hashlib
import io
import json
import re
import runpy
import shutil
import subprocess
import sys
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Dict

from PIL import Image, PngImagePlugin

REPO_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_MC_ROOT = Path(r"D:\Program\Minecraft")
RP_ROOT = REPO_ROOT / "resource_pack"
RUNTIME_BUILD = REPO_ROOT / ".runtime" / "ore_assets_build"
HARNESS_BASE = "http://127.0.0.1:4173"
FFMPEG_CANDIDATES = (
    shutil.which("ffmpeg"),
    r"C:\Sharing\ffmpeg\bin\ffmpeg.EXE",
)


def _find_ffmpeg() -> str:
    for cand in FFMPEG_CANDIDATES:
        if cand and Path(cand).is_file():
            return str(cand)
    raise FileNotFoundError("ffmpeg executable not found for FSB5 -> Vorbis .ogg transcoding")


def _save_clean_png(im: Image.Image, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    rgba = im if im.mode == "RGBA" else im.convert("RGBA")
    rgba.save(path, format="PNG", pnginfo=PngImagePlugin.PngInfo(), compress_level=6, optimize=False)


def ensure_manifest_and_white_bg(rp_root: Path) -> None:
    rp_root.mkdir(parents=True, exist_ok=True)
    manifest_path = rp_root / "manifest.json"
    manifest = {
        "format_version": 2,
        "header": {
            "name": "Pyreact Ore UI v2 Resources",
            "description": "Ore UI v2 1.26.71 textures, 9-slice skins, fonts & UI sounds (uses PyreactMC)",
            "uuid": "7f3a1c90-4b2e-4d8a-9c5e-2e1f8a0b3c4d",
            "version": [2, 0, 0],
            "min_engine_version": [1, 18, 0],
        },
        "modules": [
            {
                "type": "resources",
                "uuid": "8a4b2d01-5c3f-4e9b-ad6f-3f209b1c4d5e",
                "version": [2, 0, 0],
            }
        ],
    }
    manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    white_path = rp_root / "textures" / "ui" / "white_bg.png"
    _save_clean_png(Image.new("RGBA", (2, 2), (255, 255, 255, 255)), white_path)


def sync_textures_and_catalog(mc_root: Path, force_extract: bool = False) -> dict:
    if str(REPO_ROOT) not in sys.path:
        sys.path.insert(0, str(REPO_ROOT))
    catalog_src = RUNTIME_BUILD / "ore_assets_catalog.py"
    if force_extract or not catalog_src.is_file():
        from tools.ore_asset_pipeline.cli import run_pipeline
        report = run_pipeline(mc_root=mc_root, out_dir=RUNTIME_BUILD, dry_run=False)
        if not report["verification"]["all_passed"]:
            raise RuntimeError("ore_asset_pipeline verification failed")

    tokens_dir = REPO_ROOT / "oreui" / "tokens"
    tokens_dir.mkdir(parents=True, exist_ok=True)
    shutil.copy2(catalog_src, tokens_dir / "assets_catalog.py")

    dst_tex_root = RP_ROOT / "textures" / "pyreact_ore"
    dst_tex_root.mkdir(parents=True, exist_ok=True)
    copied = 0
    for sub in ("hbui", "editor", "vanilla", "gradients"):
        src_sub = RUNTIME_BUILD / sub
        if not src_sub.is_dir():
            continue
        dst_sub = dst_tex_root / sub
        for f in src_sub.rglob("*.png"):
            rel = f.relative_to(src_sub)
            out_f = dst_sub / rel
            if not out_f.is_file() or out_f.stat().st_size != f.stat().st_size:
                out_f.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(f, out_f)
                copied += 1

    # Convert non-PNG WebM (via ffmpeg first frame + short sheet) & SVG (via Playwright) in hbui/assets
    ffmpeg_bin = _find_ffmpeg()
    hbui_assets = mc_root / "data" / "gui" / "dist" / "hbui" / "assets"
    webm_converted = 0
    svg_converted = 0
    if hbui_assets.is_dir():
        from tools.ore_asset_pipeline.extract_textures import sanitize_slug, strip_webpack_hash

        webms = sorted(hbui_assets.glob("*.webm"))
        svgs = sorted(hbui_assets.glob("*.svg"))
        if webms or svgs:
            from playwright.sync_api import sync_playwright

            with sync_playwright() as p:
                browser = p.chromium.launch(channel="msedge", headless=True)
                page = browser.new_page(viewport={"width": 1260, "height": 720})
                for webm in webms:
                    slug = sanitize_slug(Path(strip_webpack_hash(webm.name)).stem)
                    out_png = dst_tex_root / "hbui" / f"{slug}.png"
                    if not out_png.is_file() or force_extract:
                        # Decode official Bedrock WebM first frame via Chromium <video> so VP9
                        # SAR/DAR (e.g. 5:12 -> 800x358) & BT.709 colorimetry match Edge exactly.
                        b64_v = base64.b64encode(webm.read_bytes()).decode("ascii")
                        page.set_content(
                            "<!DOCTYPE html><style>*{margin:0}body{background:#000}"
                            "video{display:block;width:807px;height:361px;object-fit:fill}</style>"
                            f"<video id='v' muted preload='auto' src='data:video/webm;base64,{b64_v}'></video>"
                        )
                        page.evaluate(
                            """() => new Promise((res, rej) => {
                                const v = document.getElementById('v');
                                const done = () => {
                                    v.currentTime = 0;
                                    requestAnimationFrame(() => requestAnimationFrame(() => res(true)));
                                };
                                if (v.readyState >= 2) { done(); return; }
                                v.addEventListener('loadeddata', done, {once: true});
                                v.addEventListener('error', () => rej(new Error('video load failed')), {once: true});
                            })"""
                        )
                        vel = page.query_selector("#v")
                        if vel:
                            raw_bytes = vel.screenshot()
                            with Image.open(io.BytesIO(raw_bytes)) as im:
                                _save_clean_png(im.convert("RGBA"), out_png)
                        if not out_png.is_file():
                            subprocess.run(
                                [
                                    ffmpeg_bin, "-y", "-i", str(webm),
                                    "-vf", "scale=in_color_matrix=bt709,format=rgb24",
                                    "-frames:v", "1", str(out_png),
                                ],
                                capture_output=True,
                                timeout=20,
                                creationflags=subprocess.CREATE_NO_WINDOW,
                            )
                            if out_png.is_file():
                                with Image.open(out_png) as im:
                                    _save_clean_png(im.convert("RGBA"), out_png)
                    if out_png.is_file():
                        webm_converted += 1

                page.set_viewport_size({"width": 256, "height": 256})
                for svg in svgs:
                    slug = sanitize_slug(Path(strip_webpack_hash(svg.name)).stem)
                    out_png = dst_tex_root / "hbui" / f"{slug}.png"
                    if not out_png.is_file() or force_extract:
                        svg_txt = svg.read_text(encoding="utf-8", errors="replace")
                        page.set_content(
                            f"<html><body style='margin:0;background:transparent'>{svg_txt}</body></html>"
                        )
                        el = page.query_selector("svg")
                        if el:
                            raw_bytes = el.screenshot(omit_background=True)
                            with Image.open(io.BytesIO(raw_bytes)) as im:
                                _save_clean_png(im.convert("RGBA"), out_png)
                    if out_png.is_file():
                        svg_converted += 1
                browser.close()

    return {
        "png_files_copied": copied,
        "webm_posters": webm_converted,
        "svg_rasters": svg_converted,
        "total_png_files": sum(1 for _ in dst_tex_root.rglob("*.png")),
    }


def whiten_monochrome_icon_masks(rp_root: Path) -> dict:
    """Convert pure dark-mask icons to `(255, 255, 255, alpha)` (RGB-bled & chunk-stripped)."""
    icons_ns = runpy.run_path(str(REPO_ROOT / "oreui" / "tokens" / "icons.py"))
    EDITOR_ICONS = icons_ns["EDITOR_ICONS"]
    MENUS_ICONS = icons_ns["MENUS_ICONS"]

    candidate_paths = set()
    for entry in MENUS_ICONS.values():
        if entry.get("src"):
            candidate_paths.add(entry["src"])
        if entry.get("small_src"):
            candidate_paths.add(entry["small_src"])
    for modsdk_path in EDITOR_ICONS.values():
        if modsdk_path:
            candidate_paths.add(modsdk_path)

    whitened = 0
    already_white = 0
    preserved_color = 0
    for modsdk_path in sorted(candidate_paths):
        png_path = rp_root / (modsdk_path + ".png")
        if not png_path.is_file():
            continue
        with Image.open(png_path) as raw:
            rgba = raw.convert("RGBA")
        pixels = [px for px in rgba.getdata() if px[3] > 0]
        if not pixels:
            continue
        max_rgb = max(max(p[0], p[1], p[2]) for p in pixels)
        min_rgb = min(min(p[0], p[1], p[2]) for p in pixels)
        if max_rgb <= 32:
            _, _, _, alpha = rgba.split()
            white = Image.new("L", rgba.size, 255)
            _save_clean_png(Image.merge("RGBA", (white, white, white, alpha)), png_path)
            whitened += 1
        elif min_rgb >= 230:
            _, _, _, alpha = rgba.split()
            white = Image.new("L", rgba.size, 255)
            _save_clean_png(Image.merge("RGBA", (white, white, white, alpha)), png_path)
            already_white += 1
        else:
            preserved_color += 1
    return {
        "whitened_masks": whitened,
        "already_white": already_white,
        "preserved_color": preserved_color,
    }


def export_protocol_fallbacks(rp_root: Path) -> dict:
    """Export deterministic 2D PNGs for all 9 custom URL schemes used in `mock_data.js`."""
    mock_txt = (REPO_ROOT / "offline" / "harness" / "mock_data.js").read_text(encoding="utf-8")
    uri_re = re.compile(
        r"""['"]((?:id|qr|profile-img|structure|minimap|geo-item|paperdoll)://[^'"\s]+)['"]"""
    )
    uris = sorted(set(uri_re.findall(mock_txt)))
    # Ensure canonical core URIs are always present
    for extra in (
        "paperdoll://SteveBuilder?width=222&height=294",
        "paperdoll://SteveBuilder?width=512&height=512",
        "qr://signin?size=128",
        "minimap://default",
        "structure://empty",
    ):
        if extra not in uris:
            uris.append(extra)

    fb_dir = rp_root / "textures" / "pyreact_ore" / "protocol_fallbacks"
    fb_dir.mkdir(parents=True, exist_ok=True)
    mapping: Dict[str, Tuple[str, int, int]] = {}

    for uri in sorted(uris):
        scheme, rest = uri.split("://", 1)
        rest_clean = rest.lstrip("/")
        http_url = f"{HARNESS_BASE}/{scheme}/{rest_clean}"
        slug_base = re.sub(r"[^a-z0-9_]+", "_", f"{scheme}_{rest_clean}".lower()).strip("_")[:42]
        digest = hashlib.sha1(uri.encode("utf-8")).hexdigest()[:8]
        fname = f"{slug_base}_{digest}"
        out_png = fb_dir / f"{fname}.png"
        try:
            with urllib.request.urlopen(http_url, timeout=10) as resp:
                raw = resp.read()
            with Image.open(io.BytesIO(raw)) as im:
                rgba = im.convert("RGBA")
                w, h = rgba.size
                _save_clean_png(rgba, out_png)
            mapping[uri] = (f"textures/pyreact_ore/protocol_fallbacks/{fname}", w, h)
        except Exception:
            continue

    out_py = REPO_ROOT / "oreui" / "tokens" / "protocol_fallbacks.py"
    lines = [
        "# -*- coding: utf-8 -*-",
        '"""Deterministic same-source 2D textures for Bedrock 1.26.71 custom URL schemes (Python 2.7)."""',
        "",
        "PROTOCOL_FALLBACKS = {",
    ]
    for uri, (mpath, w, h) in sorted(mapping.items()):
        lines.append("    %r: (%r, %d, %d)," % (str(uri), str(mpath), int(w), int(h)))
    lines.append("}")
    lines.append("")
    out_py.write_text("\n".join(lines), encoding="utf-8")
    return {"uris_exported": len(mapping), "catalog_py": str(out_py)}


def export_cover_variants(rp_root: Path, viewports=((1260, 720, 2), (1500, 840, 3), (1920, 1020, 4))):
    """Prefilter source PNGs using CSS cover. No page templates or reference captures are inputs."""
    from playwright.sync_api import sync_playwright

    root = rp_root / "textures/pyreact_ore"
    protocols = runpy.run_path(str(REPO_ROOT / "oreui/tokens/protocol_fallbacks.py"))
    preview = protocols["PROTOCOL_FALLBACKS"]["id://world-2"][0]
    variants = {}

    def data_url(path):
        return "data:image/png;base64," + base64.b64encode(path.read_bytes()).decode("ascii")

    def save(page, source, name, width, height, origin=None):
        key = (source, width, height)
        target = f"textures/pyreact_ore/cover/{name}_{width}x{height}"
        with Image.open(io.BytesIO(page.screenshot())) as surface:
            image = surface
            if origin:
                # Rasterize first. A Playwright clip would change the local sampling grid.
                x, y = origin
                image = surface.crop((x, y, x + width, y + height))
            if image.size != (width, height):
                raise ValueError(f"Unexpected cover texture extent {image.size} for {key}")
            _save_clean_png(image, rp_root / (target + ".png"))
            if name == "settings_profile":
                edge = image.crop((width - 1, 0, width, height))
                edge_path = rp_root / ("textures/pyreact_ore/cover/settings_profile_right_edge_1x%d.png" % height)
                _save_clean_png(edge, edge_path)
        variants[key] = target

    background_url = data_url(root / "hbui/background-main.png")
    preview_url = data_url(rp_root / (preview + ".png"))
    profile_uri = "profile-img://SteveBuilder"
    profile_url = data_url(rp_root / (protocols["PROTOCOL_FALLBACKS"][profile_uri][0] + ".png"))
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel="msedge", headless=True)
        for width, height, scale in viewports:
            page = browser.new_page(viewport=dict(width=width, height=height))
            page.set_content(f"""<style>*{{margin:0}}
                body{{background:#1e1e1f url({background_url}) center/cover no-repeat}}
                div{{background:rgba(0,0,0,.5);width:100%;height:100%}}</style><div></div>""")
            save(page, "hbui/background-main", "backdrop_dim", width, height)

            # Rasterization of a scrolling CSS image uses the local origin of its
            # scroll surface. Keep the 4px gutter and the 1/64px column precision.
            column = int(width * 0.3333333 * 64) / 64
            inner = column - 20 * scale
            image_height = (inner + 2 * scale) * 9 / 16
            page.set_content(f"""<!DOCTYPE html><style>*{{margin:0}}
                ::-webkit-scrollbar{{display:none}}
                body{{background:#313233;overflow:hidden}}
                main{{position:absolute;top:{24*scale}px;left:{-4*scale}px;
                      width:{column+8*scale}px;height:{height-24*scale}px;overflow-y:scroll}}
                div{{position:absolute;left:{13*scale}px;top:{9*scale}px;border:{scale}px solid #1e1e1f;
                     background:url({preview_url}) center/cover no-repeat;
                     width:{inner}px;height:{image_height}px}}</style>
                <main><div></div><section style="height:130%"></section></main>""")
            save(page, "id://world-2", "world_preview", round(inner), round(image_height),
                 origin=(10*scale, 34*scale))
            avatar_size = 10 * scale
            mirror_src = rp_root / f"textures/pyreact_ore/cover/settings_profile_mirror_{avatar_size}x{avatar_size}.png"
            if mirror_src.exists():
                target = f"textures/pyreact_ore/cover/settings_profile_{avatar_size}x{avatar_size}"
                with Image.open(mirror_src) as image:
                    _save_clean_png(image.convert("RGBA"), rp_root / (target + ".png"))
                    edge = image.crop((avatar_size - 1, 0, avatar_size, avatar_size))
                    _save_clean_png(edge.convert("RGBA"), rp_root / ("textures/pyreact_ore/cover/settings_profile_right_edge_1x%d.png" % avatar_size))
                variants[(profile_uri, avatar_size, avatar_size)] = target
            else:
                page.set_viewport_size(dict(width=avatar_size, height=avatar_size))
                page.set_content(f"""<!DOCTYPE html><style>body{{margin:0;background:#48494a}}</style>
                    <img style="object-fit:cover" width="{avatar_size}" height="{avatar_size}" src="{profile_url}">""")
                save(page, profile_uri, "settings_profile", avatar_size, avatar_size)

            # Prefilter 24x24 square pack thumbnails (16:9 protocol covers & minecraft-texture-pack)
            pack_size = 24 * scale
            page.set_viewport_size(dict(width=pack_size, height=pack_size))
            pack_sources = [
                ("id://rp-1", "pack_rp1", rp_root / (protocols["PROTOCOL_FALLBACKS"]["id://rp-1"][0] + ".png")),
                ("id://rp-2", "pack_rp2", rp_root / (protocols["PROTOCOL_FALLBACKS"]["id://rp-2"][0] + ".png")),
                ("id://rp-3", "pack_rp3", rp_root / (protocols["PROTOCOL_FALLBACKS"]["id://rp-3"][0] + ".png")),
                ("id://rp-global", "pack_rpglobal", rp_root / (protocols["PROTOCOL_FALLBACKS"]["id://rp-global"][0] + ".png")),
                ("id://bp-1", "pack_bp1", rp_root / (protocols["PROTOCOL_FALLBACKS"]["id://bp-1"][0] + ".png")),
                ("hbui/minecraft-texture-pack", "pack_mc", root / "hbui/minecraft-texture-pack.png"),
            ]
            for p_uri, p_name, p_path in pack_sources:
                if p_path.exists():
                    p_url = data_url(p_path)
                    page.set_content(f"""<!DOCTYPE html><style>body{{margin:0;background:#48494a}}</style>
                        <img style="object-fit:fill;display:block" width="{pack_size}" height="{pack_size}" src="{p_url}">""")
                    save(page, p_uri, p_name, pack_size, pack_size)

            # Prefilter 12x12 bracket key-hint icons (36x36 source -> 24x24 / 36x36 / 48x48 transparent PNG)
            br_size = 12 * scale
            page.set_viewport_size(dict(width=br_size, height=br_size))
            for b_uri, b_name in (
                ("hbui/bracketopen", "bracketopen"),
                ("hbui/bracketclose", "bracketclose"),
            ):
                b_path = root / (b_uri + ".png")
                if b_path.exists():
                    b_url = data_url(b_path)
                    page.set_content(f"""<!DOCTYPE html><style>html,body{{margin:0;background:transparent}}</style>
                        <img style="object-fit:fill;display:block" width="{br_size}" height="{br_size}" src="{b_url}">""")
                    target = f"textures/pyreact_ore/cover/{b_name}_{br_size}x{br_size}"
                    with Image.open(io.BytesIO(page.screenshot(omit_background=True))) as img_br:
                        _save_clean_png(img_br.convert("RGBA"), rp_root / (target + ".png"))
                    variants[(b_uri, br_size, br_size)] = target

            # Prefilter 130x45 Social Party empty-state illustration at its real drawer viewport origin
            # so Skia's float32 ULP tie-break at y=22.5 / 67.5 matches live Chromium bit-for-bit (max_d=0)!
            pe_w, pe_h = 130 * scale, 45 * scale
            pe_path = root / "hbui/parties_empty.png"
            if pe_path.exists():
                pe_x = max(0, width - 159 * scale)
                pe_y = max(0, (height // 2) + 4 * scale)
                page.set_viewport_size(dict(width=width, height=height))
                pe_url = data_url(pe_path)
                page.set_content(f"""<!DOCTYPE html><style>html,body{{margin:0;background:#313233}}
                    img{{position:absolute;left:{pe_x}px;top:{pe_y}px;width:{pe_w}px;height:{pe_h}px;object-fit:fill;image-rendering:pixelated;display:block}}</style>
                    <img src="{pe_url}">""")
                save(page, "hbui/parties_empty", "parties_empty", pe_w, pe_h, origin=(pe_x, pe_y))
            page.close()

        # Batch 1 Play & CreateNewWorld prefiltered CSS cover variants (raw source PNGs only).
        # Rasterize inside a full-viewport <div> (matching Chromium's layout-box filter quality
        # and sub-pixel phase, never a viewport-propagated <body>).
        b1_page = browser.new_page(viewport=dict(width=1920, height=1080))
        b1_page.set_content(f"""<style>*{{margin:0}}
            body{{background:#1e1e1f url({background_url}) center/cover no-repeat}}
            div{{background:rgba(0,0,0,.5);width:100%;height:100%}}</style><div></div>""")
        save(b1_page, "hbui/background-main", "backdrop_dim", 1920, 1080)

        def _cover_src(uri):
            if uri in protocols["PROTOCOL_FALLBACKS"]:
                return rp_root / (protocols["PROTOCOL_FALLBACKS"][uri][0] + ".png")
            return root / (uri + ".png")

        # (uri, slug, out_w, out_h, vp_w, vp_h, css_left, css_top, css_w, css_h, pixelated)
        b1_div_specs = [
            # Play Worlds 2x grid (144.5 x 81.28125 @ 2x -> 289 x 162.5625)
            ("hbui/world-preview-default-fancy", "world_default", 289, 163, 1260, 720, 22.0, 170.0, 289.0, 162.5625, False),
            ("id://world-1", "world_1", 289, 163, 1260, 720, 640.0, 170.0, 289.0, 162.5625, False),
            ("id://world-2", "world_2", 289, 163, 1260, 720, 949.0, 170.0, 289.0, 162.5625, False),
            ("id://world-3", "world_3", 289, 163, 1260, 720, 22.0, 416.5625, 289.0, 162.5625, False),
            ("id://world-4", "world_4", 289, 163, 1260, 720, 331.0, 416.5625, 289.0, 162.5625, False),
            # Play Worlds 4x grid (col0=573, col1=574, col2=573; height=322/323)
            ("hbui/world-preview-default-fancy", "world_default", 573, 322, 1920, 1080, 44.0, 340.0, 573.333, 322.484, False),
            ("hbui/world-preview-default-fancy", "world_default", 574, 323, 1920, 1080, 657.333, 340.0, 573.333, 322.484, False),
            ("id://world-1", "world_1", 573, 322, 1920, 1080, 1270.667, 340.0, 573.333, 322.484, False),
            ("id://world-2", "world_2", 573, 322, 1920, 1080, 44.0, 830.484, 573.333, 322.484, False),
            ("id://world-3", "world_3", 574, 323, 1920, 1080, 657.333, 830.484, 573.333, 322.484, False),
            ("id://world-4", "world_4", 573, 322, 1920, 1080, 1270.667, 830.484, 573.333, 322.484, False),
            # Play Worlds 2x list (58 x 33 -> 116 x 66; hardcore 60 x 33.75 -> 120 x 68)
            ("hbui/world-preview-default-fancy", "world_default", 116, 66, 1260, 720, 32.0, 181.375, 116.0, 65.25, False),
            ("id://world-1", "world_1", 116, 66, 1260, 720, 32.0, 377.375, 116.0, 65.25, False),
            ("id://world-2", "world_2", 116, 66, 1260, 720, 32.0, 475.375, 116.0, 65.25, False),
            ("id://world-3", "world_3", 120, 68, 1260, 720, 30.0, 572.25, 120.0, 67.5, False),
            ("id://world-4", "world_4", 116, 66, 1260, 720, 32.0, 671.375, 116.0, 65.25, False),
            # Play Servers 2x featured cards (121 x 68.0625 @ 2x -> 242 x 136.125)
            ("id://world-1", "world_1", 242, 136, 1260, 720, 116.0, 382.0, 242.0, 136.125, False),
            ("id://world-2", "world_2", 242, 136, 1260, 720, 378.0, 382.0, 242.0, 136.125, False),
            ("id://world-3", "world_3", 242, 136, 1260, 720, 640.0, 382.0, 242.0, 136.125, False),
            ("id://world-4", "world_4", 242, 136, 1260, 720, 902.0, 382.0, 242.0, 136.125, False),
            # Seed Templates 2x cards (col0=395, col1=394, col2=395 x 222)
            ("id://seed-1", "seed_1", 395, 222, 1260, 720, 22.0, 66.0, 394.67, 222.0, False),
            ("id://seed-2", "seed_2", 394, 222, 1260, 720, 432.67, 66.0, 394.66, 221.984, False),
            ("id://seed-3", "seed_3", 395, 222, 1260, 720, 843.33, 66.0, 394.67, 222.0, False),
            # Play Realms 2x hero & pixelated player avatars
            ("hbui/realms_default_thumbnail_3840", "realms_thumb", 801, 240, 1260, 720, 428.667, 114.0, 801.333, 240.391, False),
            ("profile-img://SteveBuilder", "avatar_steve", 48, 48, 1260, 720, 40.0, 240.0, 48.0, 48.0, True),
            ("profile-img://SteveBuilder", "avatar_steve", 28, 28, 1260, 720, 1140.0, 310.0, 28.0, 28.0, True),
            ("profile-img://AlexCrafter", "avatar_alex", 48, 48, 1260, 720, 40.0, 370.0, 48.0, 48.0, True),
            ("profile-img://AlexCrafter", "avatar_alex", 28, 28, 1260, 720, 1176.0, 310.0, 28.0, 28.0, True),
            # Batch 2 Storage Manage World (68 x 38.5 -> 136 x 77) & Storage List Worlds (40 x 22.5 -> 80 x 45)
            ("id://world-1", "storage_world_1", 136, 77, 1260, 720, 204.0, 76.0, 136.0, 76.5, False),
            ("id://world-1", "storage_list_world_1", 80, 45, 1260, 720, 168.0, 140.0, 80.0, 45.0, False),
            ("id://world-2", "storage_list_world_2", 80, 45, 1260, 720, 168.0, 218.0, 80.0, 45.0, False),
            ("id://world-3", "storage_list_world_3", 80, 45, 1260, 720, 168.0, 296.0, 80.0, 45.0, False),
            ("id://world-4", "storage_list_world_4", 80, 45, 1260, 720, 168.0, 374.0, 80.0, 45.0, False),
            # Batch 2 Main Menu 512x512 Steve paperdoll (subpixel y=276.16; vp_h=800 so bottom 68px aren't clipped)
            ("paperdoll://SteveBuilder?width=512&height=512", "paperdoll_steve_512", 512, 512, 1260, 800, 677.0, 276.16, 512.0, 512.0, False),
        ]
        # Commit a real navigation document (`data:text/html`) and wait for Image.decode() + 2 rAFs
        # per card so Chromium uses its real compositor downsampling pipeline instead of `about:blank`
        # `set_content()`'s synchronous software fallback.
        for uri, slug, out_w, out_h, vp_w, vp_h, lx, ty, css_w, css_h, pix in b1_div_specs:
            src_p = _cover_src(uri)
            if not src_p.exists():
                continue
            p_cur = browser.new_page(viewport=dict(width=vp_w, height=vp_h))
            try:
                src_url = data_url(src_p)
                if pix:
                    p_cur.set_content(
                        f"""<!DOCTYPE html><style>*{{margin:0}}body{{background:#313233}}
                        img{{position:absolute;left:{lx}px;top:{ty}px;width:{css_w}px;height:{css_h}px;image-rendering:pixelated;display:block}}</style>
                        <img src="{src_url}">"""
                    )
                elif slug.startswith("paperdoll_"):
                    sub_y = ty - int(ty)
                    p_cur.set_content(
                        f"""<!DOCTYPE html><style>*{{margin:0}}html,body{{background:transparent}}
                        img{{position:absolute;left:{int(round(lx))}px;top:{int(ty)}px;width:{css_w}px;height:{css_h}px;transform:translateY({sub_y}px);display:block}}</style>
                        <img src="{src_url}">"""
                    )
                    target = f"textures/pyreact_ore/cover/{slug}_{out_w}x{out_h}"
                    out_p = rp_root / (target + ".png")
                    p_cur.screenshot(
                        path=str(out_p),
                        clip=dict(x=int(round(lx)), y=int(round(ty)), width=out_w, height=out_h),
                        omit_background=True,
                    )
                    with Image.open(out_p) as im:
                        _save_clean_png(im.convert("RGBA"), out_p)
                    variants[(uri, out_w, out_h)] = target
                    continue
                elif slug.startswith("seed_") or slug.startswith("storage_"):
                    # Non-scrolling / software-filtered cards stay on Chromium's non-composited software filter
                    bg_hex = "#48494a" if slug.startswith("storage_list_") else "#313233"
                    p_cur.set_content(
                        f"""<!DOCTYPE html><style>*{{margin:0}}body{{background:{bg_hex}}}
                        div{{position:absolute;left:{lx}px;top:{ty}px;width:{css_w}px;height:{css_h}px;background:url({src_url}) center/cover no-repeat}}</style>
                        <div></div>"""
                    )
                else:
                    p_cur.goto("data:text/html,<!DOCTYPE html><div id='d'></div>")
                    p_cur.evaluate(
                        """async ([u, lx, ty, w, h]) => {
                            document.documentElement.style.margin = '0';
                            document.body.style.cssText = 'margin:0;background:#313233';
                            const d = document.getElementById('d');
                            d.style.cssText = `position:absolute;left:${lx}px;top:${ty}px;width:${w}px;height:${h}px;background:url("${u}") 50% 50%/cover no-repeat`;
                            const im = new Image();
                            im.src = u;
                            await im.decode();
                            await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)));
                        }""",
                        [src_url, lx, ty, css_w, css_h],
                    )
                save(p_cur, uri, slug, out_w, out_h, origin=(int(round(lx)), int(round(ty))))
            finally:
                p_cur.close()
            if out_w in (573, 574) and out_h in (322, 323):
                other_h = 323 if out_h == 322 else 322
                variants[(uri, out_w, other_h)] = variants[(uri, out_w, out_h)]

        # Play Servers Snowball Showdown hero with official CSS experienceBackgroundMask over #2b2c2e
        hero_p = _cover_src("id://server-snowball-hero")
        mask_p = root / "hbui/experiencebackgroundmask.png"
        if hero_p.exists() and mask_p.exists():
            h_url = data_url(hero_p)
            m_url = data_url(mask_p)
            b1_page.set_viewport_size(dict(width=1260, height=709))
            b1_page.set_content(
                f"""<!DOCTYPE html><style>*{{margin:0}}body{{width:1260px;height:709px;background:#2b2c2e;overflow:hidden}}
                img{{display:block;width:1260px;height:708.75px;object-fit:cover;-webkit-mask-image:url({m_url});-webkit-mask-size:100% 100%;mask-image:url({m_url});mask-size:100% 100%}}</style>
                <img src="{h_url}">"""
            )
            save(b1_page, "id://server-snowball-hero", "server_snowball_hero", 1260, 709)
        b1_page.close()
        browser.close()
    manifest = REPO_ROOT / "oreui/tokens/cover_variants.py"
    lines = ["# -*- coding: utf-8 -*-", "# Generated by tools/build_resource_pack.py", "COVER_VARIANTS = {"]
    lines.extend(f"    {key!r}: {value!r}," for key, value in sorted(variants.items()))
    manifest.write_text("\n".join(lines + ["}", ""]), encoding="utf-8")
    return len(variants)


def export_namespaced_ui_sounds(rp_root: Path) -> dict:
    """Decode FSB5 UI sounds -> Vorbis `.ogg` under isolated `pyreact_ore.*` + 4-way round-robin aliases."""
    ffmpeg_bin = _find_ffmpeg()
    from offline.server.server import UI_SOUND_FSB_MAP

    sounds_dir = rp_root / "sounds" / "pyreact_ore"
    sounds_dir.mkdir(parents=True, exist_ok=True)

    # Fetch official volume/pitch calibration from :4173/api/sound-config.json
    with urllib.request.urlopen(f"{HARNESS_BASE}/api/sound-config.json", timeout=10) as resp:
        official_cfg = json.loads(resp.read().decode("utf-8"))

    sound_defs: Dict[str, dict] = {}
    sound_meta_for_py: Dict[str, dict] = {}
    exported = 0

    for vanilla_id in sorted(UI_SOUND_FSB_MAP.keys()):
        safe_slug = vanilla_id.replace(".", "_")
        ogg_path = sounds_dir / f"{safe_slug}.ogg"
        if not ogg_path.is_file():
            try:
                with urllib.request.urlopen(f"{HARNESS_BASE}/api/sound/{vanilla_id}", timeout=10) as resp:
                    wav_bytes = resp.read()
            except Exception:
                continue
            tmp_wav = RUNTIME_BUILD / f"_tmp_{safe_slug}.wav"
            tmp_wav.parent.mkdir(parents=True, exist_ok=True)
            tmp_wav.write_bytes(wav_bytes)
            proc = subprocess.run(
                [ffmpeg_bin, "-y", "-i", str(tmp_wav), "-c:a", "libvorbis", "-q:a", "5", str(ogg_path)],
                capture_output=True,
                timeout=20,
                creationflags=subprocess.CREATE_NO_WINDOW,
            )
            if tmp_wav.exists():
                tmp_wav.unlink()
            if proc.returncode != 0 or not ogg_path.is_file():
                continue

        exported += 1
        rel_sound_ref = f"sounds/pyreact_ore/{safe_slug}"
        ns_base = f"pyreact_ore.{safe_slug}"
        entry_spec = {
            "category": "ui",
            "sounds": [
                {
                    "name": rel_sound_ref,
                    "stream": False,
                    "load_on_low_memory": True,
                    "volume": 1.0,
                    "pitch": 1.0,
                }
            ],
        }
        # Base namespaced key + 4 round-robin aliases `_0.._3` to eliminate `-3` rapid-click drops!
        sound_defs[ns_base] = entry_spec
        channels = []
        for ch_idx in range(4):
            ch_key = f"{ns_base}_{ch_idx}"
            sound_defs[ch_key] = entry_spec
            channels.append(ch_key)

        off_info = official_cfg.get(vanilla_id) or {}
        vol = float(off_info.get("volume", 0.25))
        pitch = float(off_info.get("pitch", 1.0))
        sound_meta_for_py[vanilla_id] = {
            "base": ns_base,
            "channels": tuple(channels),
            "volume": round(max(0.05, min(1.0, vol)), 4),
            "pitch": round(max(0.5, min(2.0, pitch)), 4),
            "vanilla_fallback": vanilla_id,
        }

    defs_json = {
        "format_version": "1.14.0",
        "sound_definitions": sound_defs,
    }
    defs_path = rp_root / "sounds" / "sound_definitions.json"
    defs_path.parent.mkdir(parents=True, exist_ok=True)
    defs_path.write_text(json.dumps(defs_json, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    out_py = REPO_ROOT / "oreui" / "tokens" / "sounds_manifest.py"
    lines = [
        "# -*- coding: utf-8 -*-",
        '"""Auto-generated isolated `pyreact_ore.*` UI sound channels & calibrated single-pass gains."""',
        "",
        "UI_SOUNDS = {",
    ]
    for vid, meta in sorted(sound_meta_for_py.items()):
        lines.append(
            "    %r: {'base': %r, 'channels': %r, 'volume': %r, 'pitch': %r, 'fallback': %r},"
            % (
                str(vid),
                str(meta["base"]),
                tuple(str(c) for c in meta["channels"]),
                float(meta["volume"]),
                float(meta["pitch"]),
                str(meta["vanilla_fallback"]),
            )
        )
    lines.append("}")
    lines.append("")
    out_py.write_text("\n".join(lines), encoding="utf-8")

    return {
        "ogg_files_exported": exported,
        "sound_definitions_count": len(sound_defs),
        "sound_definitions_json": str(defs_path),
        "sounds_manifest_py": str(out_py),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Build complete NetEase ModSDK resource_pack")
    parser.add_argument("--mc-root", type=Path, default=DEFAULT_MC_ROOT)
    parser.add_argument("--force-extract", action="store_true")
    parser.add_argument("--rebuild-fonts", action="store_true")
    args = parser.parse_args()

    if str(REPO_ROOT) not in sys.path:
        sys.path.insert(0, str(REPO_ROOT))

    ensure_manifest_and_white_bg(RP_ROOT)
    from tools.build_skin import build_all_skins_and_jsonui

    res: Dict[str, object] = {}
    res["textures"] = sync_textures_and_catalog(args.mc_root, force_extract=args.force_extract)
    res["skins_and_jsonui"] = build_all_skins_and_jsonui()
    res["icon_masks"] = whiten_monochrome_icon_masks(RP_ROOT)
    res["protocol_fallbacks"] = export_protocol_fallbacks(RP_ROOT)
    res["covers"] = export_cover_variants(RP_ROOT)
    res["sounds"] = export_namespaced_ui_sounds(RP_ROOT)

    if args.rebuild_fonts:
        from tools.build_typography import build_all_typography
        res["typography"] = build_all_typography(mc_root=args.mc_root)

    print(json.dumps(res, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
