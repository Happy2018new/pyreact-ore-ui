# -*- coding: utf-8 -*-
"""Bake complete Tier-1 / Tier-2 dual-weight & pixel-grid Bedrock 1.26.71 glyph atlases.

Implements Section 3.3 of `docs/STEP7_EXECUTION_PLAN.md`:
  1. Pixel-art Latin & Emoji atlases (`bilinear: false` via `ore_pixel_glyph_tmpl`, `fontmode="1"`):
     - `seven_v2`      : `Minecraft-Seven-663*.otf` at exact 10-grid `60px` (6x10, 0 grey bleed)
     - `seven_v4`      : `Minecraft-Seven-v4-*.ttf` at exact 8-grid `64px` (8x8, 0 grey bleed)
     - `seven_pp`      : `Minecraft-Seven-Pixel-Perfect-*.ttf` at exact 9-grid `54px` (6x9)
     - `seven_pp_bold` : `Minecraft-Seven-Pixel-Perfect-Bold-*.ttf` at exact 9-grid `54px` (6x9)
     - `ten`           : `Minecraft-Ten-*.otf` at exact 10-grid `60px` (blocky 3D display titles)
     - `five_v3`       : `MinecraftFiveV3-*.ttf` at exact 5-grid `60px` (12x5, 0 grey bleed)
     - `five_bold`     : `Minecraft-Five-Bold-*.otf` at `60px`
     - `emoji`         : `MinecraftLegacyEmoji-*.ttf` at exact 16-grid `64px` (`U+E000..U+E2FF`)
  2. Smooth Latin & CJK atlases (`bilinear: true` via `ore_smooth_glyph_tmpl`, RGB-bled `(255,255,255,0)`):
     - `body_reg` / `body_bold`: `NotoSansMerged-Regular` & `NotoSans-Bold` ASCII (`64px`)
     - Tier-1 Core CJK & UI Symbols (`~8,425` chars from `.runtime/harness_specs/tier1_ui_chars.json`):
       * `cjk32_reg` & `cjk32_bold` (`32px`, for physical glyph height <= 32px, e.g. 2x/3x/4x body)
       * `cjk64_reg` & `cjk64_bold` (`64px`, for physical glyph height > 32px, e.g. 4x headers/titles)
     - Tier-2 Rare CJK Fallback (`~22,366` remaining `NotoSansSC` codepoints):
       * `cjk32_rare` (`32px` Regular only, emitted to lazy-loaded `_rare_font_atlas.py`)

Each glyph record is a compact 9-element list:
  `[page_tex_name, u, v, cell_w, cell_h, denom_px, advance_px, baseline_px, is_pixel_int]`
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path
from typing import Dict, Iterable, List, Set, Tuple

from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont, PngImagePlugin

REPO_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_MC_ROOT = Path(r"D:\Program\Minecraft")
TIER1_JSON = REPO_ROOT / ".runtime" / "harness_specs" / "tier1_ui_chars.json"
PAGE_SIZE_LARGE = 2048
PAGE_SIZE_SMALL = 1024


def _find_font(fonts_dir: Path, glob_pattern: str) -> Path:
    matches = sorted(fonts_dir.glob(glob_pattern))
    if not matches:
        raise FileNotFoundError(f"Font matching {glob_pattern!r} not found in {fonts_dir}")
    return matches[0]


def _save_clean_page(image: Image.Image, path: Path) -> None:
    """Save RGBA PNG initialized on `(255, 255, 255, 0)` with zero gAMA/iCCP/sRGB chunks."""
    path.parent.mkdir(parents=True, exist_ok=True)
    image.save(
        path,
        format="PNG",
        pnginfo=PngImagePlugin.PngInfo(),
        compress_level=4,
        optimize=False,
    )


def _write_py27_glyph_module(out_py: Path, comment: str, var_name: str, mapping: Dict[str, list]) -> None:
    payload = json.dumps(mapping, ensure_ascii=True, separators=(",", ":"))
    content = (
        "# -*- coding: utf-8 -*-\n"
        f"# {comment}\n"
        "import json\n"
        f"{var_name} = json.loads(r'''" + payload + "''')\n"
    )
    out_py.parent.mkdir(parents=True, exist_ok=True)
    out_py.write_text(content, encoding="utf-8")


def bake_glyph_set(
    font_path: Path,
    fallback_path: Path,
    codepoints: Iterable[int],
    prefix: str,
    out_tex_dir: Path,
    font_px: int,
    cell_h: int,
    baseline_px: int,
    is_pixel: bool,
    synthetic_bold_px: int = 0,
    page_size: int = PAGE_SIZE_LARGE,
    uppercase_fallback: bool = False,
) -> Tuple[Dict[str, list], int]:
    """Bake `codepoints` into `prefix_000..NNN.png` and return `(glyph_map, num_pages)`."""
    for old in out_tex_dir.glob(f"{prefix}_*.png"):
        old.unlink()

    tt = TTFont(str(font_path))
    cmap = tt.getBestCmap() or {}
    font = ImageFont.truetype(str(font_path), font_px)

    fb_tt = TTFont(str(fallback_path))
    fb_cmap = fb_tt.getBestCmap() or {}
    fb_font = ImageFont.truetype(str(fallback_path), font_px)

    row_step = cell_h + 4
    page_idx = 0
    x = 2
    y = 2
    # Crucial: initialize transparent background with white RGB (255,255,255,0) to prevent dark bilinear halos!
    image = Image.new("RGBA", (page_size, page_size), (255, 255, 255, 0))
    draw = ImageDraw.Draw(image)
    if is_pixel:
        draw.fontmode = "1"

    mapping: Dict[str, list] = {}
    pixel_flag = 1 if is_pixel else 0

    for code in sorted(set(codepoints)):
        if code < 32 or (0x7F <= code < 0xA0) or (0xD800 <= code <= 0xDFFF):
            continue
        if code in cmap:
            active_font = font
        elif code in fb_cmap:
            active_font = fb_font
        else:
            continue

        ch = chr(code)
        raw_adv = float(active_font.getlength(ch))
        if prefix in ("ten", "kr") and code in cmap:
            raw_adv = tt["hmtx"][cmap[code]][0] * font_px / tt["head"].unitsPerEm
        # Browser faux-bold slightly widens advance by ~0.5 * stroke dilation
        adv = raw_adv + (synthetic_bold_px * 0.6 if synthetic_bold_px > 0 else 0.0)
        bbox = active_font.getbbox(ch, anchor="ls", stroke_width=synthetic_bold_px)
        if bbox is None:
            bbox = (0, -baseline_px, int(math.ceil(adv)), 0)
        if is_pixel:
            pad_left = max(0, -int(math.floor(bbox[0])))
            pad_right = 0
        else:
            pad_left = max(1, 1 - int(math.floor(bbox[0])))
            pad_right = 1
        right_reach = max(int(math.ceil(adv)), int(math.ceil(bbox[2])))
        cell_w = max(2, pad_left + right_reach + pad_right + 2)
        if cell_w + 4 > page_size:
            continue

        if x + cell_w + 2 > page_size:
            x = 2
            y += row_step
        if y + cell_h + 2 > page_size:
            _save_clean_page(image, out_tex_dir / ("%s_%03d.png" % (prefix, page_idx)))
            page_idx += 1
            x = 2
            y = 2
            image = Image.new("RGBA", (page_size, page_size), (255, 255, 255, 0))
            draw = ImageDraw.Draw(image)
            if is_pixel:
                draw.fontmode = "1"

        draw_x = x + pad_left
        draw_y = y + baseline_px
        if synthetic_bold_px > 0:
            # High-quality Chromium/Skia-equivalent horizontal + stroke faux-bold dilation
            draw.text(
                (draw_x, draw_y),
                ch,
                font=active_font,
                fill=(255, 255, 255, 255),
                anchor="ls",
                stroke_width=synthetic_bold_px,
                stroke_fill=(255, 255, 255, 255),
            )
        else:
            draw.text(
                (draw_x, draw_y),
                ch,
                font=active_font,
                fill=(255, 255, 255, 255),
                anchor="ls",
            )

        # Space glyphs remain metadata-only (renderer skips cloning Image controls for spaces!)
        tex_name = "%s_%03d" % (prefix, page_idx)
        u_start = max(0, draw_x - pad_left)
        x_off_px = int(u_start - draw_x)
        tight_w = max(1, min(page_size - u_start, (draw_x - u_start) + right_reach + pad_right))
        mapping[ch] = [
            tex_name,
            int(u_start),
            int(y),
            int(tight_w),
            int(cell_h),
            int(font_px),
            round(adv, 4),
            int(baseline_px),
            pixel_flag,
            int(x_off_px),
        ]
        x += cell_w + 3

    if uppercase_fallback:
        for code in range(ord("a"), ord("z") + 1):
            lo = chr(code)
            up = lo.upper()
            if lo not in mapping and up in mapping:
                mapping[lo] = list(mapping[up])

    _save_clean_page(image, out_tex_dir / ("%s_%03d.png" % (prefix, page_idx)))
    return mapping, page_idx + 1


def _load_tier1_codes(cjk_cmap: dict, fb_cmap: dict) -> Tuple[Set[int], Set[int]]:
    all_cjk_codes = {c for c in cjk_cmap.keys() if c >= 0x80 and not (0xD800 <= c <= 0xDFFF)}
    if TIER1_JSON.is_file():
        t1_raw = set(json.loads(TIER1_JSON.read_text(encoding="utf-8"))["codepoints"])
    else:
        t1_raw = set(range(0x3000, 0x3040)) | set(range(0xFF01, 0xFF66))
        for lead in range(0xA1, 0xF8):
            for trail in range(0xA1, 0xFF):
                try:
                    ch = bytes([lead, trail]).decode("gb2312")
                    if len(ch) == 1:
                        t1_raw.add(ord(ch))
                except UnicodeDecodeError:
                    pass

    tier1_non_ascii = {
        c for c in t1_raw
        if c >= 0x80 and not (0xE000 <= c <= 0xF8FF) and (c in cjk_cmap or c in fb_cmap)
    }
    tier1_non_ascii.add(0xFFFD)
    tier2_rare = all_cjk_codes - tier1_non_ascii
    return tier1_non_ascii, tier2_rare


def write_kerning(font_path: Path, tokens_dir: Path, family: str) -> None:
    """Extract printable Latin pair positioning in em units."""
    pairs = {}
    with TTFont(font_path) as font:
        cmap = font.getBestCmap()
        chars = {cmap[i]: chr(i) for i in range(32, 127) if i in cmap}
        gpos = font["GPOS"].table
        indices = {i for rec in gpos.FeatureList.FeatureRecord if rec.FeatureTag == "kern"
                   for i in rec.Feature.LookupListIndex}
        for idx in sorted(indices):
            lookup = gpos.LookupList.Lookup[idx]
            for table in lookup.SubTable:
                if lookup.LookupType != 2 or table.ValueFormat1 != 4 or table.ValueFormat2:
                    raise ValueError(f"Unexpected {family} GPOS pair format")
                for n, left in enumerate(table.Coverage.glyphs):
                    if left not in chars:
                        continue
                    if table.Format == 1:
                        records = [(r.SecondGlyph, r.Value1) for r in table.PairSet[n].PairValueRecord]
                    else:
                        row = table.Class1Record[table.ClassDef1.classDefs.get(left, 0)]
                        records = [(right, row.Class2Record[table.ClassDef2.classDefs.get(right, 0)].Value1)
                                   for right in chars]
                    for right, value in records:
                        if right in chars and value.XAdvance:
                            pairs[chars[left] + chars[right]] = value.XAdvance / font["head"].unitsPerEm
    _write_py27_glyph_module(tokens_dir / f"_{family}_kerning.py", f"{family.title()} GPOS kern, in em.", "KERN", pairs)


def build_all_typography(mc_root: Path = DEFAULT_MC_ROOT) -> Dict[str, dict]:
    fonts_dir = mc_root / "data" / "gui" / "dist" / "hbui" / "fonts"
    out_tex_dir = REPO_ROOT / "resource_pack" / "textures" / "pyreact_ore" / "type"
    tokens_dir = REPO_ROOT / "oreui" / "tokens"
    out_tex_dir.mkdir(parents=True, exist_ok=True)

    # Remove legacy 52-page single-tier `atlas_*.png` / `body_*.png` / `heading_*.png`
    for legacy_pat in ("atlas_*.png", "body_*.png", "heading_*.png"):
        for old_f in out_tex_dir.glob(legacy_pat):
            old_f.unlink()

    cjk_reg_path = _find_font(fonts_dir, "NotoSansSC-Regular-*.otf")
    noto_merged_path = _find_font(fonts_dir, "NotoSansMerged-Regular-*.ttf")
    noto_bold_path = _find_font(fonts_dir, "NotoSans-Bold-*.ttf")
    seven_v2_path = _find_font(fonts_dir, "Minecraft-Seven-663*.otf")
    write_kerning(seven_v2_path, tokens_dir, "seven")
    seven_v4_path = _find_font(fonts_dir, "Minecraft-Seven-v4-*.ttf")
    seven_pp_path = _find_font(fonts_dir, "Minecraft-Seven-Pixel-Perfect-c4a*.ttf")
    seven_pp_bold_path = _find_font(fonts_dir, "Minecraft-Seven-Pixel-Perfect-Bold-*.ttf")
    ten_path = _find_font(fonts_dir, "Minecraft-Ten-*.otf")
    write_kerning(ten_path, tokens_dir, "ten")
    five_v3_path = _find_font(fonts_dir, "MinecraftFiveV3-*.ttf")
    five_bold_path = _find_font(fonts_dir, "Minecraft-Five-Bold-*.otf")
    emoji_path = _find_font(fonts_dir, "MinecraftLegacyEmoji-*.ttf")

    cjk_cmap = TTFont(str(cjk_reg_path)).getBestCmap() or {}
    fb_cmap = TTFont(str(noto_merged_path)).getBestCmap() or {}
    emoji_cmap = TTFont(str(emoji_path)).getBestCmap() or {}

    ascii_codes = list(range(32, 0x7F))
    emoji_codes = [c for c in sorted(emoji_cmap.keys()) if c >= 0x80]
    tier1_codes, tier2_rare_codes = _load_tier1_codes(cjk_cmap, fb_cmap)

    summary: Dict[str, dict] = {}
    latin_families: Dict[str, Dict[str, list]] = {}

    # 1. Bake all exact pixel-grid & smooth Latin/Emoji sub-atlases on compact 1024x1024 sheets
    latin_specs = [
        ("seven_v2", seven_v2_path, ascii_codes, 60, 76, 56, True, 0, False),
        ("seven_v4", seven_v4_path, ascii_codes, 64, 80, 60, True, 0, False),
        ("seven_pp", seven_pp_path, ascii_codes, 54, 70, 50, True, 0, False),
        ("seven_pp_bold", seven_pp_bold_path, ascii_codes, 54, 70, 50, True, 0, False),
        ("ten", ten_path, ascii_codes, 60, 82, 62, True, 0, True),
        ("five_v3", five_v3_path, ascii_codes, 60, 76, 60, True, 0, True),
        ("five_bold", five_bold_path, ascii_codes, 60, 82, 62, True, 0, True),
        ("body_reg", noto_merged_path, ascii_codes, 64, 88, 68, False, 0, False),
        ("body_bold", noto_bold_path, ascii_codes, 64, 88, 68, False, 0, False),
        ("emoji", emoji_path, emoji_codes, 64, 80, 60, True, 0, False),
    ]
    for name, fpath, codes, fpx, ch_h, base_px, is_px, sbold, up_fb in latin_specs:
        if name in ("seven_v2", "ten"):
            with TTFont(fpath) as face:
                codes = sorted(set(codes).union(face.getBestCmap()))
        gmap, pages = bake_glyph_set(
            font_path=fpath,
            fallback_path=noto_merged_path,
            codepoints=codes,
            prefix=name,
            out_tex_dir=out_tex_dir,
            font_px=fpx,
            cell_h=ch_h,
            baseline_px=base_px,
            is_pixel=is_px,
            synthetic_bold_px=sbold,
            page_size=PAGE_SIZE_SMALL,
            uppercase_fallback=up_fb,
        )
        latin_families[name] = gmap
        summary[name] = {"glyphs": len(gmap), "pages": pages, "font_px": fpx, "pixel": is_px}

    # Language names can require Hangul even under zh_CN. SC has no syllabic
    # Hangul coverage, so resolve the menu's characters through Noto Sans KR.
    import runpy
    fixtures = runpy.run_path(str(tokens_dir / "harness_fixtures.py"))
    languages = fixtures["get_fixture"]("settings_main_zh")["options"]["language.options"]["options"]
    hangul = {ord(ch) for opt in languages for ch in opt["label"] if 0xAC00 <= ord(ch) <= 0xD7A3}
    latin_families["kr"], pages = bake_glyph_set(
        _find_font(fonts_dir, "NotoSansKR-Regular-*.otf"), noto_merged_path, hangul, "kr", out_tex_dir,
        font_px=32, cell_h=46, baseline_px=35, is_pixel=False, synthetic_bold_px=0, page_size=PAGE_SIZE_SMALL,
    )
    summary["kr"] = {"glyphs": len(latin_families["kr"]), "pages": pages, "font_px": 32, "pixel": False}

    # 2. Tier-1 Smooth CJK & UI Symbols: 32px (Regular + Bold) & 64px (Regular + Bold)
    cjk32_reg, p_32r = bake_glyph_set(
        cjk_reg_path, noto_merged_path, tier1_codes, "cjk32_reg", out_tex_dir,
        font_px=32, cell_h=46, baseline_px=35, is_pixel=False, synthetic_bold_px=0,
    )
    cjk32_bold, p_32b = bake_glyph_set(
        cjk_reg_path, noto_merged_path, tier1_codes, "cjk32_bold", out_tex_dir,
        font_px=32, cell_h=46, baseline_px=35, is_pixel=False, synthetic_bold_px=1,
    )
    cjk64_reg, p_64r = bake_glyph_set(
        cjk_reg_path, noto_merged_path, tier1_codes, "cjk64_reg", out_tex_dir,
        font_px=64, cell_h=90, baseline_px=69, is_pixel=False, synthetic_bold_px=0,
    )
    cjk64_bold, p_64b = bake_glyph_set(
        cjk_reg_path, noto_merged_path, tier1_codes, "cjk64_bold", out_tex_dir,
        font_px=64, cell_h=90, baseline_px=69, is_pixel=False, synthetic_bold_px=2,
    )
    summary["cjk32_reg"] = {"glyphs": len(cjk32_reg), "pages": p_32r}
    summary["cjk32_bold"] = {"glyphs": len(cjk32_bold), "pages": p_32b}
    summary["cjk64_reg"] = {"glyphs": len(cjk64_reg), "pages": p_64r}
    summary["cjk64_bold"] = {"glyphs": len(cjk64_bold), "pages": p_64b}

    # 3. Tier-2 Rare CJK Fallback (32px Regular only, lazy-loaded Python module)
    cjk32_rare, p_rare = bake_glyph_set(
        cjk_reg_path, noto_merged_path, tier2_rare_codes, "cjk32_rare", out_tex_dir,
        font_px=32, cell_h=46, baseline_px=35, is_pixel=False, synthetic_bold_px=0,
    )
    summary["cjk32_rare"] = {"glyphs": len(cjk32_rare), "pages": p_rare}

    # Write Python 2.7 modules
    core_bundle = {
        "latin": latin_families,
        "cjk32_reg": cjk32_reg,
        "cjk32_bold": cjk32_bold,
        "cjk64_reg": cjk64_reg,
        "cjk64_bold": cjk64_bold,
    }
    _write_py27_glyph_module(
        tokens_dir / "_font_atlas.py",
        "Auto-generated Tier-1 dual-weight (32px+64px) + 10-family pixel/smooth Latin/Emoji atlas.",
        "ATLAS_BUNDLE",
        core_bundle,
    )
    _write_py27_glyph_module(
        tokens_dir / "_rare_font_atlas.py",
        "Auto-generated Tier-2 lazy-loaded rare CJK 32px fallback glyph atlas.",
        "RARE_GLYPHS",
        cjk32_rare,
    )
    # Keep tiny backwards-compatible shims in `_body_font.py` & `_heading_font.py`
    _write_py27_glyph_module(
        tokens_dir / "_body_font.py",
        "Backwards-compatible body Latin glyph shim.",
        "GLYPHS",
        latin_families["body_reg"],
    )
    _write_py27_glyph_module(
        tokens_dir / "_heading_font.py",
        "Backwards-compatible heading Latin glyph shim.",
        "GLYPHS",
        latin_families["five_v3"],
    )

    total_pngs = list(out_tex_dir.glob("*.png"))
    summary["totals"] = {
        "png_files": len(total_pngs),
        "disk_mib": round(sum(f.stat().st_size for f in total_pngs) / 1048576.0, 2),
    }
    return summary


def main() -> int:
    parser = argparse.ArgumentParser(description="Bake Tier-1/Tier-2 dual-weight Bedrock 1.26.71 font atlases")
    parser.add_argument("--mc-root", type=Path, default=DEFAULT_MC_ROOT)
    args = parser.parse_args()
    res = build_all_typography(args.mc_root)
    print(json.dumps(res, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
