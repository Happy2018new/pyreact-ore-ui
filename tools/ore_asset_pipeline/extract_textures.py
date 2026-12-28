"""Deterministic texture, atlas, GIF sprite-sheet, non-raster & font extractor.

Reads directly from international Bedrock 1.26.71 (`D:\\Program\\Minecraft`):
  - 631 standalone visual assets in `data/gui/dist/hbui/assets/`
  - 662 atlas-cropped RGBA PNGs from `hbui/atlas.json` (`menus-atlas` & `gameplay-atlas`)
    -> 1,293 `hbui` visual assets total
  - 156 `data/resource_packs/editor/textures/` entries (loose + `.brarchive`)
  - 50 C++ hardcoded `data/resource_packs/vanilla` UI textures (from `.brarchive`)
  - 22 `hbui/fonts/` font files + 132 `@font-face` declarations

Key guarantees:
  - Strips webpack content hashes into stable ModSDK-safe lowercase semantic names
    with deterministic collision disambiguation.
  - Deduplicates identical RGBA pixel blobs (static rasters) and identical file
    blobs (GIF/SVG/WebM/JSON) while emitting full alias lookup tables.
  - Converts `.tga` / `.bmp` / `.jpg` / `.jpeg` / `.png` -> lossless RGBA `.png`.
  - Converts `.gif` -> GPU-safe RGBA PNG sprite sheet(s) (`<= 4096x4096`) + JSON
    frame-duration metadata compatible with PyreactMC `sprite_sheet_frames` and
    enforcing the browser/Cohtml `duration == 0 -> 100ms` fallback.
  - Records `.svg` and `.webm` items cleanly for static rasterization / frame conversion.
"""
from __future__ import annotations

import hashlib
import io
import json
import math
import re
import xml.etree.ElementTree as ET
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from PIL import Image

from .brarchive import load_pack_virtual_files

DEFAULT_MODSDK_PREFIX = "textures/pyreact_ore"
MAX_SPRITESHEET_DIM = 4096
GIF_ZERO_DURATION_FALLBACK_MS = 100

RASTER_STATIC_EXTS = frozenset({".png", ".jpg", ".jpeg", ".tga", ".bmp"})
WEBPACK_HASH_RE = re.compile(r"-[0-9a-f]{16,24}$", re.IGNORECASE)
SLUG_BAD_CHARS_RE = re.compile(r"[^a-z0-9_-]+")
MULTI_UNDERSCORE_RE = re.compile(r"_+")

CPP_VANILLA_EXACT_PATHS = frozenset(
    {
        "textures/ui/CreateNewProject.png",
        "textures/ui/CreateNewProject-Flat.png",
        "textures/ui/CreateNewProject-Void.png",
        "textures/ui/marketplace_error_graphic_anim_tree.png",
        "textures/ui/marketplace_error_graphic_anim_water.png",
    }
)

_DOMAIN_PRIORITY = {
    "hbui_disk": 0,
    "hbui_atlas": 1,
    "vanilla": 2,
    "editor": 3,
}


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def strip_webpack_hash(filename: str) -> str:
    """Strip trailing webpack content hash (`-<16..24 hex>`) from a filename."""
    p = Path(filename)
    stem = WEBPACK_HASH_RE.sub("", p.stem)
    return stem + p.suffix.lower()


def sanitize_slug(name: str) -> str:
    """Convert an arbitrary file stem into a ModSDK-safe lowercase ASCII slug."""
    s = name.strip().lower().replace(" ", "_")
    s = SLUG_BAD_CHARS_RE.sub("_", s)
    s = MULTI_UNDERSCORE_RE.sub("_", s).strip("_")
    return s or "asset"


def convert_raster_to_rgba_image(data: bytes, ext: str) -> Image.Image:
    """Decode `.png`, `.jpg`, `.jpeg`, `.tga`, or `.bmp` bytes into lossless RGBA.

    Auto-detects actual container magic first (handling Mojang assets with
    mismatched extensions such as PNG bytes stored in a `.jpg` file), then falls
    back to explicit TGA decoding since TGA has no magic header.
    """
    ext_low = ext.lower()
    if ext_low == ".tga":
        # Check magic-header formats first in case a PNG/JPEG was misnamed `.tga`,
        # then decode as headerless TGA.
        formats_order: Optional[List[str]] = ["PNG", "JPEG", "BMP", "TGA"]
    else:
        formats_order = None

    with Image.open(io.BytesIO(data), formats=formats_order) as im:
        im.load()
        return im.convert("RGBA")


def encode_deterministic_png(im: Image.Image, compress_level: int = 6) -> bytes:
    """Encode an RGBA Pillow image into deterministic, lossless PNG bytes."""
    rgba = im if im.mode == "RGBA" else im.convert("RGBA")
    buf = io.BytesIO()
    rgba.save(buf, format="PNG", compress_level=compress_level, optimize=False)
    return buf.getvalue()


def _choose_grid_for_count(
    frame_w: int,
    frame_h: int,
    count: int,
    max_sheet_dim: int,
) -> Tuple[int, int]:
    """Choose deterministic `(columns, rows)` fitting `count` frames within `max_sheet_dim`."""
    max_cols = max(1, max_sheet_dim // frame_w)
    max_rows = max(1, max_sheet_dim // frame_h)
    if count <= max_cols * max_rows:
        # Aim for compact near-square sheet minimizing total pixel area, then aspect skew
        best: Optional[Tuple[int, int, int, int]] = None
        for cols in range(1, min(count, max_cols) + 1):
            rows = math.ceil(count / cols)
            if rows > max_rows:
                continue
            sw = cols * frame_w
            sh = rows * frame_h
            area = sw * sh
            skew = abs(sw - sh)
            cand = (area, skew, rows, cols)
            if best is None or cand < best:
                best = cand
        if best is not None:
            return best[3], best[2]
    return max_cols, max_rows


def convert_gif_to_spritesheets(
    data: bytes,
    max_sheet_dim: int = MAX_SPRITESHEET_DIM,
) -> Tuple[Dict[str, Any], List[Tuple[int, bytes, int, int, int, int, int]]]:
    """Decode GIF frames into GPU-safe RGBA sprite sheet(s) and PyreactMC metadata.

    Returns `(gif_meta_partial, sheet_blobs)` where each item in `sheet_blobs` is:
      `(sheet_index, png_bytes, sheet_w, sheet_h, columns, rows, frame_count_in_sheet)`
    """
    frames_rgba: List[Image.Image] = []
    raw_durations_ms: List[int] = []
    effective_durations_ms: List[int] = []

    with Image.open(io.BytesIO(data), formats=["GIF"]) as im:
        frame_w, frame_h = im.size
        n_frames = getattr(im, "n_frames", 1)
        loop_count = int(im.info.get("loop", 0))
        for idx in range(n_frames):
            im.seek(idx)
            raw_dur = int(im.info.get("duration", 0))
            eff_dur = GIF_ZERO_DURATION_FALLBACK_MS if raw_dur <= 0 else raw_dur
            raw_durations_ms.append(raw_dur)
            effective_durations_ms.append(eff_dur)
            frames_rgba.append(im.convert("RGBA").copy())

    if not frames_rgba:
        raise ValueError("GIF contains zero frames")

    max_cols = max(1, max_sheet_dim // frame_w)
    max_rows = max(1, max_sheet_dim // frame_h)
    max_per_sheet = max_cols * max_rows

    sheet_blobs: List[Tuple[int, bytes, int, int, int, int, int]] = []
    frame_descriptors: List[Dict[str, Any]] = []

    frame_cursor = 0
    sheet_index = 0
    total_frames = len(frames_rgba)

    while frame_cursor < total_frames:
        chunk_count = min(max_per_sheet, total_frames - frame_cursor)
        cols, rows = _choose_grid_for_count(frame_w, frame_h, chunk_count, max_sheet_dim)
        sheet_w = cols * frame_w
        sheet_h = rows * frame_h
        canvas = Image.new("RGBA", (sheet_w, sheet_h), (0, 0, 0, 0))

        for local_idx in range(chunk_count):
            global_idx = frame_cursor + local_idx
            col = local_idx % cols
            row = local_idx // cols
            u = col * frame_w
            v = row * frame_h
            canvas.paste(frames_rgba[global_idx], (u, v))
            frame_descriptors.append(
                {
                    "index": global_idx,
                    "sheet_index": sheet_index,
                    "uv": [u, v],
                    "uv_size": [frame_w, frame_h],
                    "raw_duration_ms": raw_durations_ms[global_idx],
                    "duration_ms": effective_durations_ms[global_idx],
                }
            )

        compress = 4 if (sheet_w * sheet_h) > 2_000_000 else 6
        png_bytes = encode_deterministic_png(canvas, compress_level=compress)
        sheet_blobs.append((sheet_index, png_bytes, sheet_w, sheet_h, cols, rows, chunk_count))
        frame_cursor += chunk_count
        sheet_index += 1

    unique_eff = sorted(set(effective_durations_ms))
    variable_timing = len(unique_eff) > 1
    uniform_duration_ms = unique_eff[0] if not variable_timing else None
    avg_duration_ms = sum(effective_durations_ms) / float(len(effective_durations_ms))
    frame_duration_sec = round((uniform_duration_ms or avg_duration_ms) / 1000.0, 6)

    gif_meta: Dict[str, Any] = {
        "frame_size": [frame_w, frame_h],
        "frame_count": total_frames,
        "loop_count": loop_count,
        "zero_duration_fallback_ms": GIF_ZERO_DURATION_FALLBACK_MS,
        "zero_duration_fallback_applied": any(d <= 0 for d in raw_durations_ms),
        "raw_durations_ms": raw_durations_ms,
        "effective_durations_ms": effective_durations_ms,
        "variable_timing": variable_timing,
        "uniform_duration_ms": uniform_duration_ms,
        "frame_duration_sec": frame_duration_sec,
        "total_duration_ms": sum(effective_durations_ms),
        "sheet_count": len(sheet_blobs),
        "frames": frame_descriptors,
    }
    return gif_meta, sheet_blobs


def inspect_svg_bytes(data: bytes) -> Dict[str, Any]:
    """Parse basic XML `<svg>` dimensions and `viewBox` cleanly."""
    meta: Dict[str, Any] = {
        "width_attr": None,
        "height_attr": None,
        "viewBox": None,
        "parsed_width": None,
        "parsed_height": None,
        "element_count": 0,
    }
    try:
        root = ET.fromstring(data)
        meta["width_attr"] = root.attrib.get("width")
        meta["height_attr"] = root.attrib.get("height")
        meta["viewBox"] = root.attrib.get("viewBox")
        meta["element_count"] = sum(1 for _ in root.iter())
        if meta["width_attr"]:
            m = re.match(r"^\s*([0-9]+(?:\.[0-9]+)?)", meta["width_attr"])
            if m:
                meta["parsed_width"] = float(m.group(1))
        if meta["height_attr"]:
            m = re.match(r"^\s*([0-9]+(?:\.[0-9]+)?)", meta["height_attr"])
            if m:
                meta["parsed_height"] = float(m.group(1))
    except Exception as exc:
        meta["parse_error"] = str(exc)
    return meta


def inspect_webm_bytes(data: bytes) -> Dict[str, Any]:
    """Validate WebM EBML magic header (`1A 45 DF A3`) and record container info."""
    return {
        "valid_ebml_header": len(data) >= 4 and data[:4] == b"\x1a\x45\xdf\xa3",
        "size_bytes": len(data),
    }


def extract_fonts_metadata(mc_root: Path) -> Dict[str, Any]:
    """Extract metadata for all 22 `hbui/fonts/` files and 132 `@font-face` rules."""
    hbui = mc_root / "data" / "gui" / "dist" / "hbui"
    fonts_dir = hbui / "fonts"
    font_face_re = re.compile(r"@font-face\s*\{([^}]+)\}", re.S)
    url_re = re.compile(r'url\(\s*["\']?([^"\')]+?)["\']?\s*\)')

    font_faces: List[Dict[str, Any]] = []
    families_by_file: Dict[str, set] = defaultdict(set)
    css_refs_by_file: Dict[str, set] = defaultdict(set)

    for cf in sorted(hbui.glob("*.css")):
        txt = cf.read_text(encoding="utf-8", errors="replace")
        for m in font_face_re.finditer(txt):
            body = m.group(1)
            fam_m = re.search(r"font-family\s*:\s*([^;]+)", body)
            wt_m = re.search(r"font-weight\s*:\s*([^;]+)", body)
            st_m = re.search(r"font-style\s*:\s*([^;]+)", body)
            ur_m = re.search(r"unicode-range\s*:\s*([^;]+)", body)
            urls = [u.strip() for u in url_re.findall(body)]
            fam = fam_m.group(1).strip().strip("\"'") if fam_m else None
            for u in urls:
                fname = Path(u.split("?")[0]).name
                if fam:
                    families_by_file[fname].add(fam)
                css_refs_by_file[fname].add(cf.name)
            font_faces.append(
                {
                    "css_file": cf.name,
                    "font_family": fam,
                    "urls": urls,
                    "font_weight": wt_m.group(1).strip() if wt_m else None,
                    "font_style": st_m.group(1).strip() if st_m else None,
                    "unicode_range": ur_m.group(1).strip() if ur_m else None,
                }
            )

    font_files: List[Dict[str, Any]] = []
    if fonts_dir.is_dir():
        for p in sorted(fonts_dir.rglob("*")):
            if not p.is_file():
                continue
            raw = p.read_bytes()
            rel_f = p.relative_to(fonts_dir).as_posix()
            font_files.append(
                {
                    "name": p.name,
                    "logical_name": strip_webpack_hash(p.name),
                    "rel_path": p.relative_to(mc_root).as_posix(),
                    "ui_url": "ui://hbui/fonts/" + rel_f,
                    "ext": p.suffix.lower(),
                    "size": len(raw),
                    "sha256": sha256_bytes(raw),
                    "font_families": sorted(families_by_file.get(p.name, ())),
                    "css_refs": sorted(css_refs_by_file.get(p.name, ())),
                }
            )

    return {
        "cohtml_defaults": {
            "default_style_font_family": "Noto Sans",
            "disable_sdf_on_gpu": True,
            "path_tessellation_threshold_ratio": 2.5,
            "mojangles_ttf_registered": False,
        },
        "font_files_count": len(font_files),
        "font_face_rules_count": len(font_faces),
        "font_files": font_files,
        "font_faces": font_faces,
    }


@dataclass
class _RawSourceItem:
    domain: str
    source_key: str
    original_name: str
    logical_name: str
    ext: str
    subdir_parts: Tuple[str, ...]
    base_slug: str
    origin_detail: str
    raw_bytes: Optional[bytes] = None
    rgba_image: Optional[Image.Image] = None
    atlas_sheet: Optional[str] = None
    atlas_rect: Optional[Dict[str, int]] = None
    extra_urls: Tuple[str, ...] = ()


def _collect_raw_sources(mc_root: Path) -> Tuple[List[_RawSourceItem], List[Dict[str, Any]]]:
    """Collect all 1,293 hbui + 156 editor + 50 vanilla source items."""
    items: List[_RawSourceItem] = []
    errors: List[Dict[str, Any]] = []
    hbui = mc_root / "data" / "gui" / "dist" / "hbui"
    rp_root = mc_root / "data" / "resource_packs"

    # 1. Standalone hbui/assets/ (631)
    hbui_assets_dir = hbui / "assets"
    for p in sorted(hbui_assets_dir.rglob("*")):
        if not p.is_file():
            continue
        rel = p.relative_to(hbui_assets_dir).as_posix()
        ext = p.suffix.lower()
        logical = strip_webpack_hash(p.name)
        subdir = tuple(sanitize_slug(part) for part in Path(rel).parent.parts if part not in ("", "."))
        items.append(
            _RawSourceItem(
                domain="hbui_disk",
                source_key="hbui/assets/" + rel,
                original_name=p.name,
                logical_name=logical,
                ext=ext,
                subdir_parts=subdir,
                base_slug=sanitize_slug(Path(logical).stem),
                origin_detail=p.relative_to(mc_root).as_posix(),
                raw_bytes=p.read_bytes(),
                extra_urls=("ui://hbui/assets/" + rel, "/hbui/assets/" + rel),
            )
        )

    # 2. Atlas-packed sprites from hbui/atlas.json (662)
    atlas_json = hbui / "atlas.json"
    atlas_sheets = json.loads(atlas_json.read_text(encoding="utf-8"))
    for sheet in atlas_sheets:
        sheet_name = sheet["name"]
        sheet_file = hbui / Path(sheet_name).name
        with Image.open(sheet_file) as sheet_im:
            sheet_rgba = sheet_im.convert("RGBA")
            for sp_key, rect in sorted(sheet.get("coordinates", {}).items()):
                x, y, w, h = int(rect["x"]), int(rect["y"]), int(rect["width"]), int(rect["height"])
                crop = sheet_rgba.crop((x, y, x + w, y + h)).copy()
                fname = Path(sp_key).name
                ext = Path(fname).suffix.lower()
                logical = strip_webpack_hash(fname)
                items.append(
                    _RawSourceItem(
                        domain="hbui_atlas",
                        source_key=sp_key,
                        original_name=fname,
                        logical_name=logical,
                        ext=ext,
                        subdir_parts=(),
                        base_slug=sanitize_slug(Path(logical).stem),
                        origin_detail=f"atlas:{sheet_name}@{x},{y},{w},{h}",
                        rgba_image=crop,
                        atlas_sheet=sheet_name,
                        atlas_rect={"x": x, "y": y, "width": w, "height": h},
                        extra_urls=("ui://" + sp_key, "/" + sp_key),
                    )
                )

    # 3. Editor pack textures (156)
    editor_dir = rp_root / "editor"
    editor_vfiles = load_pack_virtual_files(editor_dir, prefix_filter="textures/")
    for vpath, (payload, origin) in sorted(editor_vfiles.items()):
        rel_after_textures = vpath[len("textures/") :] if vpath.startswith("textures/") else vpath
        p_rel = Path(rel_after_textures)
        ext = p_rel.suffix.lower()
        # Strip leading "editor/" if already under editor/ domain to avoid editor/editor/
        raw_parts = [part for part in p_rel.parent.parts if part not in ("", ".")]
        if raw_parts and raw_parts[0].lower() == "editor":
            raw_parts = raw_parts[1:]
        subdir = tuple(sanitize_slug(part) for part in raw_parts)
        items.append(
            _RawSourceItem(
                domain="editor",
                source_key="pack://" + vpath,
                original_name=p_rel.name,
                logical_name=p_rel.name,
                ext=ext,
                subdir_parts=subdir,
                base_slug=sanitize_slug(p_rel.stem),
                origin_detail=f"editor:{origin}",
                raw_bytes=payload,
                extra_urls=(vpath, "editor/" + vpath),
            )
        )

    # 4. C++ hardcoded vanilla UI textures (50)
    vanilla_dir = rp_root / "vanilla"
    vanilla_ui_vfiles = load_pack_virtual_files(vanilla_dir, prefix_filter="textures/ui/")
    for vpath, (payload, origin) in sorted(vanilla_ui_vfiles.items()):
        p_rel = Path(vpath)
        ext = p_rel.suffix.lower()
        is_heart = "heart" in p_rel.name.lower() and ext == ".png"
        if vpath not in CPP_VANILLA_EXACT_PATHS and not is_heart:
            continue
        rel_after_ui = vpath[len("textures/ui/") :] if vpath.startswith("textures/ui/") else vpath
        p_sub = Path(rel_after_ui)
        subdir = tuple(sanitize_slug(part) for part in p_sub.parent.parts if part not in ("", "."))
        items.append(
            _RawSourceItem(
                domain="vanilla",
                source_key="pack://" + vpath,
                original_name=p_sub.name,
                logical_name=p_sub.name,
                ext=ext,
                subdir_parts=subdir,
                base_slug=sanitize_slug(p_sub.stem),
                origin_detail=f"vanilla:{origin}",
                raw_bytes=payload,
                extra_urls=(vpath, "vanilla/" + vpath),
            )
        )

    return items, errors


def _domain_root_dir(domain: str) -> str:
    if domain in ("hbui_disk", "hbui_atlas"):
        return "hbui"
    return domain


def extract_all_textures(
    mc_root: Path,
    out_dir: Path,
    modsdk_prefix: str = DEFAULT_MODSDK_PREFIX,
    dry_run: bool = False,
    max_sheet_dim: int = MAX_SPRITESHEET_DIM,
) -> Dict[str, Any]:
    """Extract, convert, deduplicate, and catalog all Ore UI visual assets."""
    mc_root = mc_root.resolve()
    out_dir = out_dir.resolve()
    modsdk_prefix = modsdk_prefix.strip("/")

    raw_items, errors = _collect_raw_sources(mc_root)

    # Stage 1: Decode / inspect every item and compute its deduplication key
    decoded_records: List[Dict[str, Any]] = []
    # Dedup pools keyed by (asset_type, dedup_sha256)
    blobs_by_key: Dict[Tuple[str, str], Dict[str, Any]] = {}

    for item in raw_items:
        try:
            if item.rgba_image is not None:
                rgba_im = item.rgba_image
                w, h = rgba_im.size
                rgba_sha = sha256_bytes(rgba_im.tobytes())
                src_sha = rgba_sha
                asset_type = "raster_png"
                dedup_key = (asset_type, rgba_sha)
                if dedup_key not in blobs_by_key:
                    png_bytes = encode_deterministic_png(rgba_im)
                    blobs_by_key[dedup_key] = {
                        "asset_type": asset_type,
                        "dedup_sha256": rgba_sha,
                        "rgba_sha256": rgba_sha,
                        "converted_sha256": sha256_bytes(png_bytes),
                        "width": w,
                        "height": h,
                        "payload_bytes": png_bytes,
                        "owners": [],
                    }
                blobs_by_key[dedup_key]["owners"].append(item)
                decoded_records.append(
                    {
                        "item": item,
                        "dedup_key": dedup_key,
                        "asset_type": asset_type,
                        "source_sha256": src_sha,
                        "rgba_sha256": rgba_sha,
                        "width": w,
                        "height": h,
                    }
                )
            elif item.ext in RASTER_STATIC_EXTS:
                assert item.raw_bytes is not None
                src_sha = sha256_bytes(item.raw_bytes)
                rgba_im = convert_raster_to_rgba_image(item.raw_bytes, item.ext)
                w, h = rgba_im.size
                rgba_sha = sha256_bytes(rgba_im.tobytes())
                asset_type = "raster_png"
                dedup_key = (asset_type, rgba_sha)
                if dedup_key not in blobs_by_key:
                    png_bytes = encode_deterministic_png(rgba_im)
                    blobs_by_key[dedup_key] = {
                        "asset_type": asset_type,
                        "dedup_sha256": rgba_sha,
                        "rgba_sha256": rgba_sha,
                        "converted_sha256": sha256_bytes(png_bytes),
                        "width": w,
                        "height": h,
                        "payload_bytes": png_bytes,
                        "owners": [],
                    }
                blobs_by_key[dedup_key]["owners"].append(item)
                decoded_records.append(
                    {
                        "item": item,
                        "dedup_key": dedup_key,
                        "asset_type": asset_type,
                        "source_sha256": src_sha,
                        "rgba_sha256": rgba_sha,
                        "width": w,
                        "height": h,
                    }
                )
            elif item.ext == ".gif":
                assert item.raw_bytes is not None
                src_sha = sha256_bytes(item.raw_bytes)
                asset_type = "gif_spritesheet"
                dedup_key = (asset_type, src_sha)
                if dedup_key not in blobs_by_key:
                    gif_meta, sheet_blobs = convert_gif_to_spritesheets(
                        item.raw_bytes, max_sheet_dim=max_sheet_dim
                    )
                    fw, fh = gif_meta["frame_size"]
                    blobs_by_key[dedup_key] = {
                        "asset_type": asset_type,
                        "dedup_sha256": src_sha,
                        "rgba_sha256": None,
                        "converted_sha256": None,  # set once JSON metadata is serialized
                        "width": fw,
                        "height": fh,
                        "gif_meta": gif_meta,
                        "sheet_blobs": sheet_blobs,
                        "owners": [],
                    }
                blob = blobs_by_key[dedup_key]
                blob["owners"].append(item)
                decoded_records.append(
                    {
                        "item": item,
                        "dedup_key": dedup_key,
                        "asset_type": asset_type,
                        "source_sha256": src_sha,
                        "rgba_sha256": None,
                        "width": blob["width"],
                        "height": blob["height"],
                    }
                )
            elif item.ext == ".svg":
                assert item.raw_bytes is not None
                src_sha = sha256_bytes(item.raw_bytes)
                asset_type = "vector_svg"
                dedup_key = (asset_type, src_sha)
                if dedup_key not in blobs_by_key:
                    svg_meta = inspect_svg_bytes(item.raw_bytes)
                    blobs_by_key[dedup_key] = {
                        "asset_type": asset_type,
                        "dedup_sha256": src_sha,
                        "rgba_sha256": None,
                        "converted_sha256": src_sha,
                        "width": svg_meta.get("parsed_width"),
                        "height": svg_meta.get("parsed_height"),
                        "svg_meta": svg_meta,
                        "conversion_status": "recorded_for_static_rasterization",
                        "payload_bytes": item.raw_bytes,
                        "owners": [],
                    }
                blob = blobs_by_key[dedup_key]
                blob["owners"].append(item)
                decoded_records.append(
                    {
                        "item": item,
                        "dedup_key": dedup_key,
                        "asset_type": asset_type,
                        "source_sha256": src_sha,
                        "rgba_sha256": None,
                        "width": blob["width"],
                        "height": blob["height"],
                    }
                )
            elif item.ext == ".webm":
                assert item.raw_bytes is not None
                src_sha = sha256_bytes(item.raw_bytes)
                asset_type = "video_webm"
                dedup_key = (asset_type, src_sha)
                if dedup_key not in blobs_by_key:
                    webm_meta = inspect_webm_bytes(item.raw_bytes)
                    blobs_by_key[dedup_key] = {
                        "asset_type": asset_type,
                        "dedup_sha256": src_sha,
                        "rgba_sha256": None,
                        "converted_sha256": src_sha,
                        "width": None,
                        "height": None,
                        "webm_meta": webm_meta,
                        "conversion_status": "recorded_for_frame_conversion",
                        "payload_bytes": item.raw_bytes,
                        "owners": [],
                    }
                blob = blobs_by_key[dedup_key]
                blob["owners"].append(item)
                decoded_records.append(
                    {
                        "item": item,
                        "dedup_key": dedup_key,
                        "asset_type": asset_type,
                        "source_sha256": src_sha,
                        "rgba_sha256": None,
                        "width": None,
                        "height": None,
                    }
                )
            elif item.ext == ".json":
                assert item.raw_bytes is not None
                src_sha = sha256_bytes(item.raw_bytes)
                asset_type = "pack_metadata_json"
                dedup_key = (asset_type, src_sha)
                if dedup_key not in blobs_by_key:
                    blobs_by_key[dedup_key] = {
                        "asset_type": asset_type,
                        "dedup_sha256": src_sha,
                        "rgba_sha256": None,
                        "converted_sha256": src_sha,
                        "width": None,
                        "height": None,
                        "payload_bytes": item.raw_bytes,
                        "owners": [],
                    }
                blobs_by_key[dedup_key]["owners"].append(item)
                decoded_records.append(
                    {
                        "item": item,
                        "dedup_key": dedup_key,
                        "asset_type": asset_type,
                        "source_sha256": src_sha,
                        "rgba_sha256": None,
                        "width": None,
                        "height": None,
                    }
                )
            else:
                errors.append(
                    {
                        "source_key": item.source_key,
                        "error": f"Unsupported asset extension: {item.ext}",
                    }
                )
        except Exception as exc:
            errors.append({"source_key": item.source_key, "error": str(exc)})

    # Stage 2: Choose canonical owner per deduplicated blob and resolve name collisions
    # Pick deterministic primary owner for each unique blob
    for blob in blobs_by_key.values():
        blob["owners"].sort(
            key=lambda it: (
                _DOMAIN_PRIORITY.get(it.domain, 99),
                it.subdir_parts,
                it.base_slug,
                it.source_key,
            )
        )
        primary: _RawSourceItem = blob["owners"][0]
        blob["primary_owner"] = primary
        root_dir = _domain_root_dir(primary.domain)
        if blob["asset_type"] == "gif_spritesheet":
            dir_parts = (root_dir, "anim") + primary.subdir_parts
        elif blob["asset_type"] in ("vector_svg", "video_webm"):
            dir_parts = (root_dir, "non_raster") + primary.subdir_parts
        else:
            dir_parts = (root_dir,) + primary.subdir_parts
        blob["dir_parts"] = dir_parts
        blob["base_slug"] = primary.base_slug

    # Group unique blobs by (asset_type, dir_parts, base_slug) to detect collisions
    collision_groups: Dict[Tuple[str, Tuple[str, ...], str], List[Dict[str, Any]]] = defaultdict(list)
    for blob in blobs_by_key.values():
        collision_groups[(blob["asset_type"], blob["dir_parts"], blob["base_slug"])].append(blob)

    used_rel_paths: set = set()
    canonical_blobs: Dict[str, Dict[str, Any]] = {}
    written_files_count = 0

    for group_key in sorted(collision_groups.keys()):
        group = sorted(collision_groups[group_key], key=lambda b: b["dedup_sha256"])
        dim_counts: Dict[Tuple[Any, Any], int] = defaultdict(int)
        for b in group:
            dim_counts[(b["width"], b["height"])] += 1

        for b in group:
            slug = b["base_slug"]
            if len(group) > 1:
                w, h = b["width"], b["height"]
                if w is not None and h is not None:
                    if dim_counts[(w, h)] == 1:
                        slug = f"{slug}_{int(w)}x{int(h)}"
                    else:
                        slug = f"{slug}_{int(w)}x{int(h)}_{b['dedup_sha256'][:8]}"
                else:
                    slug = f"{slug}_{b['dedup_sha256'][:8]}"

            dir_prefix = "/".join(b["dir_parts"])
            canonical_id = f"{dir_prefix}/{slug}"
            # Guarantee absolute uniqueness even across asset types
            while canonical_id in canonical_blobs:
                canonical_id = f"{canonical_id}_{b['dedup_sha256'][:8]}"

            b["canonical_id"] = canonical_id
            atype = b["asset_type"]

            if atype == "raster_png":
                rel_path = f"{dir_prefix}/{slug}.png"
                modsdk_path = f"{modsdk_prefix}/{dir_prefix}/{slug}"
                assert rel_path.lower() not in used_rel_paths, f"Path collision: {rel_path}"
                used_rel_paths.add(rel_path.lower())
                if not dry_run:
                    dst = out_dir / rel_path
                    dst.parent.mkdir(parents=True, exist_ok=True)
                    dst.write_bytes(b["payload_bytes"])
                    written_files_count += 1
                canonical_blobs[canonical_id] = {
                    "canonical_id": canonical_id,
                    "asset_type": atype,
                    "primary_domain": b["primary_owner"].domain,
                    "primary_source_key": b["primary_owner"].source_key,
                    "rel_path": rel_path,
                    "modsdk_path": modsdk_path,
                    "width": b["width"],
                    "height": b["height"],
                    "rgba_sha256": b["rgba_sha256"],
                    "converted_sha256": b["converted_sha256"],
                    "size_bytes": len(b["payload_bytes"]),
                    "source_count": len(b["owners"]),
                    "source_keys": [it.source_key for it in b["owners"]],
                }
            elif atype == "gif_spritesheet":
                sheet_blobs = b["sheet_blobs"]
                gif_meta = dict(b["gif_meta"])
                sheets_meta: List[Dict[str, Any]] = []
                single_sheet = len(sheet_blobs) == 1
                for sheet_idx, png_bytes, sw, sh, cols, rows, cnt in sheet_blobs:
                    suffix = "_sheet.png" if single_sheet else f"_sheet_p{sheet_idx}.png"
                    s_rel = f"{dir_prefix}/{slug}{suffix}"
                    s_modsdk = f"{modsdk_prefix}/{dir_prefix}/{slug}{suffix[:-4]}"
                    assert s_rel.lower() not in used_rel_paths, f"Path collision: {s_rel}"
                    used_rel_paths.add(s_rel.lower())
                    if not dry_run:
                        dst = out_dir / s_rel
                        dst.parent.mkdir(parents=True, exist_ok=True)
                        dst.write_bytes(png_bytes)
                        written_files_count += 1
                    sheets_meta.append(
                        {
                            "sheet_index": sheet_idx,
                            "rel_path": s_rel,
                            "modsdk_path": s_modsdk,
                            "width": sw,
                            "height": sh,
                            "columns": cols,
                            "rows": rows,
                            "count": cnt,
                            "size_bytes": len(png_bytes),
                            "sha256": sha256_bytes(png_bytes),
                        }
                    )

                gif_meta["canonical_id"] = canonical_id
                gif_meta["sheets"] = sheets_meta
                if single_sheet:
                    s0 = sheets_meta[0]
                    gif_meta["pyreact_sprite_sheet"] = {
                        "src": s0["modsdk_path"],
                        "frame_size": gif_meta["frame_size"],
                        "columns": s0["columns"],
                        "rows": s0["rows"],
                        "count": s0["count"],
                        "frameDuration": gif_meta["frame_duration_sec"],
                    }
                else:
                    gif_meta["pyreact_sprite_sheet_pages"] = [
                        {
                            "src": sm["modsdk_path"],
                            "frame_size": gif_meta["frame_size"],
                            "columns": sm["columns"],
                            "rows": sm["rows"],
                            "count": sm["count"],
                        }
                        for sm in sheets_meta
                    ]

                meta_rel = f"{dir_prefix}/{slug}.gif.json"
                meta_bytes = (json.dumps(gif_meta, indent=2, ensure_ascii=False) + "\n").encode("utf-8")
                meta_sha = sha256_bytes(meta_bytes)
                assert meta_rel.lower() not in used_rel_paths, f"Path collision: {meta_rel}"
                used_rel_paths.add(meta_rel.lower())
                if not dry_run:
                    dst = out_dir / meta_rel
                    dst.parent.mkdir(parents=True, exist_ok=True)
                    dst.write_bytes(meta_bytes)
                    written_files_count += 1

                b["converted_sha256"] = meta_sha
                b["final_gif_meta"] = gif_meta
                canonical_blobs[canonical_id] = {
                    "canonical_id": canonical_id,
                    "asset_type": atype,
                    "primary_domain": b["primary_owner"].domain,
                    "primary_source_key": b["primary_owner"].source_key,
                    "rel_path": sheets_meta[0]["rel_path"],
                    "modsdk_path": sheets_meta[0]["modsdk_path"],
                    "metadata_rel_path": meta_rel,
                    "width": b["width"],
                    "height": b["height"],
                    "source_sha256": b["dedup_sha256"],
                    "converted_sha256": meta_sha,
                    "gif_meta": {
                        "frame_size": gif_meta["frame_size"],
                        "frame_count": gif_meta["frame_count"],
                        "loop_count": gif_meta["loop_count"],
                        "zero_duration_fallback_applied": gif_meta["zero_duration_fallback_applied"],
                        "variable_timing": gif_meta["variable_timing"],
                        "uniform_duration_ms": gif_meta["uniform_duration_ms"],
                        "frame_duration_sec": gif_meta["frame_duration_sec"],
                        "total_duration_ms": gif_meta["total_duration_ms"],
                        "effective_durations_ms": gif_meta["effective_durations_ms"],
                        "sheets": sheets_meta,
                    },
                    "source_count": len(b["owners"]),
                    "source_keys": [it.source_key for it in b["owners"]],
                }
            else:
                ext = b["primary_owner"].ext
                rel_path = f"{dir_prefix}/{slug}{ext}"
                assert rel_path.lower() not in used_rel_paths, f"Path collision: {rel_path}"
                used_rel_paths.add(rel_path.lower())
                if not dry_run:
                    dst = out_dir / rel_path
                    dst.parent.mkdir(parents=True, exist_ok=True)
                    dst.write_bytes(b["payload_bytes"])
                    written_files_count += 1
                entry: Dict[str, Any] = {
                    "canonical_id": canonical_id,
                    "asset_type": atype,
                    "primary_domain": b["primary_owner"].domain,
                    "primary_source_key": b["primary_owner"].source_key,
                    "rel_path": rel_path,
                    "modsdk_path": None,
                    "width": b["width"],
                    "height": b["height"],
                    "source_sha256": b["dedup_sha256"],
                    "converted_sha256": b["converted_sha256"],
                    "size_bytes": len(b["payload_bytes"]),
                    "source_count": len(b["owners"]),
                    "source_keys": [it.source_key for it in b["owners"]],
                }
                if "conversion_status" in b:
                    entry["conversion_status"] = b["conversion_status"]
                if "svg_meta" in b:
                    entry["svg_meta"] = b["svg_meta"]
                if "webm_meta" in b:
                    entry["webm_meta"] = b["webm_meta"]
                canonical_blobs[canonical_id] = entry

    # Stage 3: Build per-source item manifest & alias lookup tables
    source_items: List[Dict[str, Any]] = []
    aliases_by_filename: Dict[str, str] = {}
    aliases_by_source_key: Dict[str, str] = {}
    filename_conflicts: Dict[str, List[str]] = defaultdict(list)

    for rec in decoded_records:
        item: _RawSourceItem = rec["item"]
        blob = blobs_by_key[rec["dedup_key"]]
        cid = blob["canonical_id"]
        cinfo = canonical_blobs[cid]
        is_alias = item.source_key != cinfo["primary_source_key"]

        s_entry: Dict[str, Any] = {
            "domain": item.domain,
            "source_key": item.source_key,
            "original_name": item.original_name,
            "logical_name": item.logical_name,
            "ext": item.ext,
            "origin": item.origin_detail,
            "asset_type": rec["asset_type"],
            "canonical_id": cid,
            "deduplicated_alias": is_alias,
            "rel_path": cinfo["rel_path"],
            "modsdk_path": cinfo["modsdk_path"],
            "width": rec["width"],
            "height": rec["height"],
            "source_sha256": rec["source_sha256"],
            "rgba_sha256": rec["rgba_sha256"],
            "converted_sha256": cinfo["converted_sha256"],
        }
        if item.atlas_sheet is not None:
            s_entry["atlas_sheet"] = item.atlas_sheet
            s_entry["atlas_rect"] = item.atlas_rect
        if "metadata_rel_path" in cinfo:
            s_entry["metadata_rel_path"] = cinfo["metadata_rel_path"]
        if "conversion_status" in cinfo:
            s_entry["conversion_status"] = cinfo["conversion_status"]
        source_items.append(s_entry)

        # Register aliases
        aliases_by_source_key[item.source_key] = cid
        for u in item.extra_urls:
            aliases_by_source_key.setdefault(u, cid)

        if item.domain in ("hbui_disk", "hbui_atlas"):
            # Webpack filenames in hbui are globally unique
            aliases_by_filename[item.original_name] = cid
        else:
            if item.original_name not in aliases_by_filename:
                aliases_by_filename[item.original_name] = cid
            elif aliases_by_filename[item.original_name] != cid:
                filename_conflicts[item.original_name].append(cid)

    # Compute summary statistics
    by_domain: Dict[str, int] = defaultdict(int)
    by_type: Dict[str, int] = defaultdict(int)
    for s in source_items:
        by_domain[s["domain"]] += 1
        by_type[s["asset_type"]] += 1

    hbui_total = by_domain["hbui_disk"] + by_domain["hbui_atlas"]
    dedup_saved = len(source_items) - len(canonical_blobs)
    gif_zero_fallback_count = sum(
        1
        for c in canonical_blobs.values()
        if c["asset_type"] == "gif_spritesheet" and c["gif_meta"]["zero_duration_fallback_applied"]
    )

    summary = {
        "hbui_disk_count": by_domain["hbui_disk"],
        "hbui_atlas_count": by_domain["hbui_atlas"],
        "hbui_total_count": hbui_total,
        "editor_count": by_domain["editor"],
        "vanilla_count": by_domain["vanilla"],
        "total_source_items": len(source_items),
        "unique_canonical_blobs": len(canonical_blobs),
        "deduplicated_alias_count": dedup_saved,
        "by_asset_type": dict(sorted(by_type.items())),
        "gif_canonical_count": sum(1 for c in canonical_blobs.values() if c["asset_type"] == "gif_spritesheet"),
        "gif_zero_duration_fallback_count": gif_zero_fallback_count,
        "svg_recorded_count": sum(1 for c in canonical_blobs.values() if c["asset_type"] == "vector_svg"),
        "webm_recorded_count": sum(1 for c in canonical_blobs.values() if c["asset_type"] == "video_webm"),
        "written_files_count": written_files_count,
        "error_count": len(errors),
    }

    return {
        "summary": summary,
        "canonical_blobs": dict(sorted(canonical_blobs.items())),
        "source_items": source_items,
        "aliases_by_filename": dict(sorted(aliases_by_filename.items())),
        "aliases_by_source_key": dict(sorted(aliases_by_source_key.items())),
        "errors": errors,
    }
