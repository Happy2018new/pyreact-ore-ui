"""End-to-end deterministic Ore UI ModSDK asset, 9-slice, gradient & font pipeline CLI.

Usage:
  python -X utf8 -m tools.ore_asset_pipeline.cli --out-dir <target_dir> [--dry-run]
"""
from __future__ import annotations

import argparse
import ast
import json
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from PIL import Image

from .bake_gradients import bake_all_gradients
from .extract_textures import (
    DEFAULT_MODSDK_PREFIX,
    MAX_SPRITESHEET_DIM,
    extract_all_textures,
    extract_fonts_metadata,
)
from .nineslice import build_nineslice_catalog

REPO_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_MC_ROOT = Path(r"D:\Program\Minecraft")
DEFAULT_INVENTORY_DIR = REPO_ROOT / "docs" / "inventory"

_NUMERIC_UNDERSCORE_RE = re.compile(r"\b[0-9][0-9a-fA-F]*_[0-9a-fA-F]+\b")


def read_appx_version(mc_root: Path) -> str:
    manifest = mc_root / "appxmanifest.xml"
    if not manifest.is_file():
        return "unknown"
    txt = manifest.read_text(encoding="utf-8", errors="replace")
    m = re.search(r'<Identity\b[^>]*\bVersion="([^"]+)"', txt)
    return m.group(1) if m else "unknown"


def _py27_repr(obj: Any) -> str:
    """Serialize Python primitives into deterministic, strictly Python 2.7-safe ASCII literals."""
    if obj is None or isinstance(obj, (bool, int, float)):
        return repr(obj)
    if isinstance(obj, str):
        # Ensure pure ASCII escaped literal compatible with Python 2.7 `str`
        return repr(obj.encode("ascii", "backslashreplace").decode("ascii"))
    if isinstance(obj, tuple):
        if len(obj) == 1:
            return "(" + _py27_repr(obj[0]) + ",)"
        return "(" + ", ".join(_py27_repr(x) for x in obj) + ")"
    if isinstance(obj, list):
        return "[" + ", ".join(_py27_repr(x) for x in obj) + "]"
    if isinstance(obj, dict):
        items = ", ".join(f"{_py27_repr(k)}: {_py27_repr(v)}" for k, v in obj.items())
        return "{" + items + "}"
    raise TypeError(f"Unsupported type for Py2.7 literal emission: {type(obj).__name__}")


def emit_py27_catalog(
    mc_version: str,
    modsdk_prefix: str,
    textures_res: Dict[str, Any],
    nineslice_res: Dict[str, Any],
    gradients_res: Dict[str, Any],
    fonts_res: Dict[str, Any],
) -> str:
    """Emit a strictly Python 2.7-compatible ModSDK / PyreactMC asset & 9-slice catalog."""
    lines: List[str] = [
        "# -*- coding: utf-8 -*-",
        '"""Auto-generated Ore UI asset, 9-slice, gradient & font catalog for NetEase ModSDK (Python 2.7).',
        "",
        "DO NOT EDIT MANUALLY. Regenerate via:",
        "    python -X utf8 -m tools.ore_asset_pipeline.cli --out-dir <target_dir>",
        "",
        "Nine-slice coordinates are strictly in ModSDK `originNineSlice` / PyreactMC",
        "`nineSliceData` order: (left, right, top, bottom).",
        '"""',
        "",
        f"MINECRAFT_VERSION = {_py27_repr(mc_version)}",
        f"MODSDK_TEXTURE_PREFIX = {_py27_repr(modsdk_prefix)}",
        "",
    ]

    # 1. TEXTURES: canonical_id -> (modsdk_path, width, height)
    lines.append("# Canonical static raster PNGs: canonical_id -> (modsdk_path, width, height)")
    lines.append("TEXTURES = {")
    for cid, blob in sorted(textures_res["canonical_blobs"].items()):
        if blob["asset_type"] == "raster_png":
            val = (blob["modsdk_path"], int(blob["width"]), int(blob["height"]))
            lines.append(f"    {_py27_repr(cid)}: {_py27_repr(val)},")
    lines.append("}")
    lines.append("")

    # 2. TEXTURE_ALIASES: original webpack filename -> canonical_id
    lines.append("# Webpack filename / pack filename -> canonical_id lookup table")
    lines.append("TEXTURE_ALIASES = {")
    for fname, cid in sorted(textures_res["aliases_by_filename"].items()):
        lines.append(f"    {_py27_repr(fname)}: {_py27_repr(cid)},")
    lines.append("}")
    lines.append("")

    # 3. NINE_SLICES: canonical_id -> (left, right, top, bottom)
    lines.append("# ModSDK originNineSlice tuples: canonical_id -> (left, right, top, bottom)")
    lines.append("NINE_SLICES = {")
    for cid, ns in sorted(nineslice_res["nineslice_by_texture"].items()):
        lrtb = tuple(ns["modsdk_lrtb"])
        lines.append(f"    {_py27_repr(cid)}: {_py27_repr(lrtb)},")
    lines.append("}")
    lines.append("")

    # 4. THEME_NINE_SLICE_TOKENS: (selector, token_prefix) -> dict
    lines.append("# Scoped CSS theme 9-slice tokens: (selector, token_prefix) -> spec dict")
    lines.append("THEME_NINE_SLICE_TOKENS = {")
    seen_theme_keys = set()
    for grp in sorted(
        nineslice_res["theme_token_groups"],
        key=lambda g: (g["css_file"], g["selector"], g["token_prefix"]),
    ):
        cid = grp.get("canonical_id")
        sl = grp.get("slice") or {}
        if not cid or sl.get("kind") != "literal" or sl.get("is_percentage"):
            continue
        tkey = (grp["selector"], grp["token_prefix"])
        if tkey in seen_theme_keys:
            continue
        seen_theme_keys.add(tkey)
        w_lrtb = grp.get("width", {}).get("modsdk_lrtb_rem")
        o_lrtb = grp.get("outset", {}).get("modsdk_lrtb_rem")
        spec = {
            "canonical_id": cid,
            "src": grp["modsdk_path"],
            "slice_lrtb": tuple(sl["modsdk_lrtb"]),
            "fill": bool(sl.get("fill", False)),
            "repeat": grp.get("repeat") or "stretch",
            "width_rem_lrtb": tuple(w_lrtb) if w_lrtb is not None else None,
            "outset_rem_lrtb": tuple(o_lrtb) if o_lrtb is not None else None,
        }
        lines.append(f"    {_py27_repr(tkey)}: {_py27_repr(spec)},")
    lines.append("}")
    lines.append("")

    # 5. DDUI_DEFAULT_TOKENS (41 verified C++ default tokens)
    ddui_panel = nineslice_res["ddui_defaults"]["panel_nineslice"]
    ddui_lrtb = tuple(ddui_panel["slice"]["modsdk_lrtb"])
    lines.append("# C++ DDUI default panel 9-slice in ModSDK (left, right, top, bottom) order")
    lines.append(f"DDUI_PANEL_NINE_SLICE_LRTB = {_py27_repr(ddui_lrtb)}")
    lines.append("DDUI_DEFAULT_TOKENS = {")
    for k, v in sorted(nineslice_res["ddui_defaults"]["tokens_41"].items()):
        lines.append(f"    {_py27_repr(k)}: {_py27_repr(v)},")
    lines.append("}")
    lines.append("")

    # 6. GIF_SPRITE_SHEETS: canonical_id -> PyreactMC sprite_sheet_frames compatible spec
    lines.append("# Converted GIF sprite sheets compatible with PyreactMC sprite_sheet_frames")
    lines.append("GIF_SPRITE_SHEETS = {")
    for cid, blob in sorted(textures_res["canonical_blobs"].items()):
        if blob["asset_type"] != "gif_spritesheet":
            continue
        gm = blob["gif_meta"]
        sheets_tuple = tuple(
            (s["modsdk_path"], int(s["columns"]), int(s["rows"]), int(s["count"]))
            for s in gm["sheets"]
        )
        spec = {
            "frame_size": (int(gm["frame_size"][0]), int(gm["frame_size"][1])),
            "frame_count": int(gm["frame_count"]),
            "frame_duration": float(gm["frame_duration_sec"]),
            "variable_timing": bool(gm["variable_timing"]),
            "zero_duration_fallback": bool(gm["zero_duration_fallback_applied"]),
            "loop_count": int(gm["loop_count"]),
            "sheets": sheets_tuple,
        }
        lines.append(f"    {_py27_repr(cid)}: {_py27_repr(spec)},")
    lines.append("}")
    lines.append("")

    # 7. GRADIENTS: gradient_id -> baked RGBA PNG spec
    lines.append("# Baked Ore UI CSS & Editor gradients (lossless RGBA PNGs)")
    lines.append("GRADIENTS = {")
    for gid, g in sorted(gradients_res["baked_gradients"].items()):
        spec = {
            "src": g["modsdk_path"],
            "width": int(g["width"]),
            "height": int(g["height"]),
            "kind": g["kind"],
            "has_hard_step": bool(g["has_hard_step"]),
        }
        lines.append(f"    {_py27_repr(gid)}: {_py27_repr(spec)},")
    lines.append("}")
    lines.append("")

    # 8. FONTS: logical_name -> font metadata
    lines.append("# Cohtml pre-registered hbui/fonts metadata (DefaultStyleFontFamily='Noto Sans')")
    lines.append("FONTS = {")
    for f in sorted(fonts_res["font_files"], key=lambda x: x["logical_name"]):
        spec = {
            "file": f["name"],
            "ui_url": f["ui_url"],
            "families": tuple(f["font_families"]),
        }
        lines.append(f"    {_py27_repr(f['logical_name'])}: {_py27_repr(spec)},")
    lines.append("}")
    lines.append("")

    # 9. Pure Python 2.7 runtime lookup helpers (no type annotations, no f-strings)
    lines.extend(
        [
            "def resolve_canonical_id(name_or_id):",
            '    """Resolve a canonical_id or original webpack filename to canonical_id."""',
            "    if name_or_id in TEXTURES or name_or_id in GIF_SPRITE_SHEETS:",
            "        return name_or_id",
            "    return TEXTURE_ALIASES.get(name_or_id)",
            "",
            "",
            "def get_texture_path(name_or_id):",
            '    """Return ModSDK texture path (without .png) for a texture or alias."""',
            "    cid = resolve_canonical_id(name_or_id)",
            "    if cid is None:",
            "        return None",
            "    entry = TEXTURES.get(cid)",
            "    if entry is not None:",
            "        return entry[0]",
            "    gif_entry = GIF_SPRITE_SHEETS.get(cid)",
            "    if gif_entry is not None and gif_entry['sheets']:",
            "        return gif_entry['sheets'][0][0]",
            "    return None",
            "",
            "",
            "def get_nineslice_lrtb(name_or_id):",
            '    """Return ModSDK originNineSlice tuple (left, right, top, bottom) or None."""',
            "    cid = resolve_canonical_id(name_or_id)",
            "    if cid is None:",
            "        return None",
            "    return NINE_SLICES.get(cid)",
            "",
            "",
            "def get_gradient_path(gradient_id):",
            '    """Return ModSDK texture path for a baked gradient PNG or None."""',
            "    entry = GRADIENTS.get(gradient_id)",
            "    return entry['src'] if entry is not None else None",
            "",
        ]
    )

    return "\n".join(lines)


def validate_py27_syntax(source: str, filename: str = "ore_assets_catalog.py") -> List[str]:
    """Verify source parses cleanly and contains ZERO Python 3-only syntax constructs."""
    issues: List[str] = []

    if not source.startswith("# -*- coding: utf-8 -*-"):
        issues.append("Missing PEP-263 '# -*- coding: utf-8 -*-' header")

    # Parse with earliest supported feature_version (3.4) to reject 3.5+ syntax immediately
    try:
        tree = ast.parse(source, filename=filename, feature_version=(3, 4))
    except SyntaxError as exc:
        return [f"SyntaxError under feature_version=(3, 4): {exc}"]

    # Reject Python 3-only AST node types and attributes
    forbidden_node_names = {
        "AnnAssign",
        "JoinedStr",
        "FormattedValue",
        "AsyncFunctionDef",
        "AsyncFor",
        "AsyncWith",
        "Await",
        "NamedExpr",
        "Match",
        "TypeAlias",
        "Starred",
        "Nonlocal",
        "YieldFrom",
    }

    for node in ast.walk(tree):
        cls_name = type(node).__name__
        if cls_name in forbidden_node_names:
            issues.append(f"Forbidden Python 3 AST node {cls_name} at line {getattr(node, 'lineno', '?')}")
        elif isinstance(node, ast.FunctionDef):
            if node.returns is not None:
                issues.append(f"Python 3 return annotation on {node.name} at line {node.lineno}")
            if node.args.kwonlyargs:
                issues.append(f"Python 3 keyword-only args on {node.name} at line {node.lineno}")
            if getattr(node.args, "posonlyargs", []):
                issues.append(f"Python 3 positional-only args on {node.name} at line {node.lineno}")
            for arg in node.args.args:
                if arg.annotation is not None:
                    issues.append(f"Python 3 arg annotation on {arg.arg} at line {node.lineno}")
        elif isinstance(node, ast.Raise) and node.cause is not None:
            issues.append(f"Python 3 'raise ... from ...' at line {node.lineno}")
        elif isinstance(node, ast.Call):
            if (
                isinstance(node.func, ast.Name)
                and node.func.id == "super"
                and len(node.args) == 0
            ):
                issues.append(f"Python 3 zero-arg super() at line {node.lineno}")
        elif isinstance(node, ast.Constant) and isinstance(node.value, bytes):
            issues.append(f"Bytes literal at line {getattr(node, 'lineno', '?')}")

    # Also check raw code for PEP 515 numeric underscores (not caught by 3.4 AST on some versions)
    for lineno, line in enumerate(source.splitlines(), 1):
        code_part = line.split("#", 1)[0]
        # Skip string lines conservatively by checking outside quotes
        if "'" not in code_part and '"' not in code_part and _NUMERIC_UNDERSCORE_RE.search(code_part):
            issues.append(f"Numeric literal underscore at line {lineno}")

    # Verify non-ASCII absence (pure ASCII guarantees zero Py2 str/unicode pitfalls)
    try:
        source.encode("ascii")
    except UnicodeEncodeError as exc:
        issues.append(f"Non-ASCII character in Py2.7 catalog: {exc}")

    # Verify runtime compilation & execution in an isolated namespace
    if not issues:
        try:
            ns: Dict[str, Any] = {}
            exec(compile(tree, filename, "exec"), ns)
            for req_sym in (
                "TEXTURES",
                "TEXTURE_ALIASES",
                "NINE_SLICES",
                "THEME_NINE_SLICE_TOKENS",
                "DDUI_DEFAULT_TOKENS",
                "GIF_SPRITE_SHEETS",
                "GRADIENTS",
                "FONTS",
                "get_texture_path",
                "get_nineslice_lrtb",
                "get_gradient_path",
            ):
                if req_sym not in ns:
                    issues.append(f"Missing expected catalog symbol: {req_sym}")
        except Exception as exc:
            issues.append(f"Catalog exec failed: {exc}")

    return issues


def run_pipeline(
    mc_root: Path = DEFAULT_MC_ROOT,
    out_dir: Optional[Path] = None,
    inventory_dir: Optional[Path] = DEFAULT_INVENTORY_DIR,
    modsdk_prefix: str = DEFAULT_MODSDK_PREFIX,
    dry_run: bool = False,
    max_sheet_dim: int = MAX_SPRITESHEET_DIM,
) -> Dict[str, Any]:
    """Run the complete deterministic Ore UI ModSDK asset pipeline end-to-end."""
    mc_root = mc_root.resolve()
    if out_dir is None:
        raise ValueError("out_dir must be specified")
    out_dir = out_dir.resolve()
    if not dry_run:
        out_dir.mkdir(parents=True, exist_ok=True)

    mc_version = read_appx_version(mc_root)

    # 1. Extract & deduplicate textures, atlas sprites, GIF sprite sheets, non-raster media
    textures_res = extract_all_textures(
        mc_root=mc_root,
        out_dir=out_dir,
        modsdk_prefix=modsdk_prefix,
        dry_run=dry_run,
        max_sheet_dim=max_sheet_dim,
    )

    # 2. Extract font metadata
    fonts_res = extract_fonts_metadata(mc_root=mc_root)

    # 3. Parse & validate all 9-slice rules, theme tokens & DDUI defaults
    nineslice_res = build_nineslice_catalog(
        mc_root=mc_root,
        texture_result=textures_res,
        inventory_dir=inventory_dir,
    )

    # 4. Cross-link validated ModSDK (L, R, T, B) onto canonical texture entries & source items
    ns_by_tex = nineslice_res["nineslice_by_texture"]
    for cid, blob in textures_res["canonical_blobs"].items():
        if cid in ns_by_tex:
            blob["nineslice_lrtb"] = ns_by_tex[cid]["modsdk_lrtb"]
            blob["nineslice_css_trbl"] = ns_by_tex[cid]["css_trbl"]
    for src_item in textures_res["source_items"]:
        cid = src_item["canonical_id"]
        if cid in ns_by_tex:
            src_item["nineslice_lrtb"] = ns_by_tex[cid]["modsdk_lrtb"]

    # 5. Bake all CSS & static JS gradients to lossless RGBA PNGs
    gradients_res = bake_all_gradients(
        mc_root=mc_root,
        out_dir=out_dir,
        modsdk_prefix=modsdk_prefix,
        dry_run=dry_run,
    )

    # 6. Emit Python 2.7 catalog and verify AST + zero Python 3 syntax
    py27_source = emit_py27_catalog(
        mc_version=mc_version,
        modsdk_prefix=modsdk_prefix,
        textures_res=textures_res,
        nineslice_res=nineslice_res,
        gradients_res=gradients_res,
        fonts_res=fonts_res,
    )
    py27_issues = validate_py27_syntax(py27_source)

    # 7. Disk round-trip verification of baked gradient PNGs when not dry-run
    disk_gradient_pngs_verified = 0
    disk_gradient_errors: List[str] = []
    if not dry_run:
        for gid, g in sorted(gradients_res["baked_gradients"].items()):
            gp = out_dir / g["rel_path"]
            if not gp.is_file():
                disk_gradient_errors.append(f"Missing gradient PNG on disk: {gp}")
                continue
            try:
                with Image.open(gp) as im:
                    im.load()
                    if im.mode != "RGBA" or im.size != (g["width"], g["height"]):
                        disk_gradient_errors.append(
                            f"Gradient PNG mismatch {gid}: got {im.mode} {im.size}"
                        )
                    else:
                        disk_gradient_pngs_verified += 1
            except Exception as exc:
                disk_gradient_errors.append(f"Failed to open gradient PNG {gp}: {exc}")

    ts = textures_res["summary"]
    ns = nineslice_res["summary"]
    gs = gradients_res["summary"]

    verification = {
        "dry_run": dry_run,
        "textures_ok": (
            ts["hbui_total_count"] == 1293
            and ts["hbui_disk_count"] == 631
            and ts["hbui_atlas_count"] == 662
            and ts["editor_count"] == 156
            and ts["vanilla_count"] == 50
            and ts["error_count"] == 0
        ),
        "gradients_ok": (
            gs["css_gradient_declarations_count"] == 13
            and gs["total_baked_pngs_count"] == 13
            and gs["error_count"] == 0
            and len(disk_gradient_errors) == 0
            and (dry_run or disk_gradient_pngs_verified == gs["total_baked_pngs_count"])
        ),
        "nineslice_hard_bounds_ok": (
            ns["hard_bounds_error_count"] == 0 and ns["ddui_02rem_formula_verified"]
        ),
        "nineslice_center_overlap_warnings": ns["center_overlap_warning_count"],
        "py27_catalog_ok": len(py27_issues) == 0,
        "py27_issues": py27_issues,
        "disk_gradient_pngs_verified": disk_gradient_pngs_verified,
        "disk_gradient_errors": disk_gradient_errors,
    }
    verification["all_passed"] = (
        verification["textures_ok"]
        and verification["gradients_ok"]
        and verification["nineslice_hard_bounds_ok"]
        and verification["py27_catalog_ok"]
    )

    manifest: Dict[str, Any] = {
        "schema_version": 1,
        "pipeline": "ore_asset_pipeline",
        "minecraft_version": mc_version,
        "minecraft_root": str(mc_root),
        "modsdk_prefix": modsdk_prefix,
        "dry_run": dry_run,
        "summary": {
            "textures": ts,
            "nineslices": ns,
            "gradients": gs,
            "fonts": {
                "font_files_count": fonts_res["font_files_count"],
                "font_face_rules_count": fonts_res["font_face_rules_count"],
            },
        },
        "verification": verification,
        "textures": {
            "canonical_blobs": textures_res["canonical_blobs"],
            "source_items": textures_res["source_items"],
            "aliases_by_filename": textures_res["aliases_by_filename"],
            "aliases_by_source_key": textures_res["aliases_by_source_key"],
            "errors": textures_res["errors"],
        },
        "nineslices": nineslice_res,
        "gradients": gradients_res,
        "fonts": fonts_res,
    }

    outputs: Dict[str, str] = {}
    if not dry_run:
        manifest_path = out_dir / "manifest.json"
        ns_json_path = out_dir / "nineslice_catalog.json"
        py27_path = out_dir / "ore_assets_catalog.py"

        manifest_path.write_text(
            json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
        )
        ns_json_path.write_text(
            json.dumps(nineslice_res, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
        )
        py27_path.write_text(py27_source, encoding="utf-8")

        outputs = {
            "out_dir": str(out_dir),
            "manifest_json": str(manifest_path),
            "nineslice_catalog_json": str(ns_json_path),
            "py27_catalog": str(py27_path),
        }

    return {
        "outputs": outputs,
        "summary": manifest["summary"],
        "verification": verification,
        "nineslice_anomalies": nineslice_res["anomalies"],
    }


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        description="Deterministic Bedrock 1.26.71 Ore UI -> ModSDK asset, 9-slice, gradient & font pipeline."
    )
    parser.add_argument("--mc-root", type=Path, default=DEFAULT_MC_ROOT)
    parser.add_argument("--out-dir", type=Path, required=True)
    parser.add_argument("--inventory-dir", type=Path, default=DEFAULT_INVENTORY_DIR)
    parser.add_argument("--modsdk-prefix", type=str, default=DEFAULT_MODSDK_PREFIX)
    parser.add_argument("--max-sheet-dim", type=int, default=MAX_SPRITESHEET_DIM)
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Run full decode, hash, 9-slice validation & gradient baking without writing files.",
    )
    args = parser.parse_args(argv)

    report = run_pipeline(
        mc_root=args.mc_root,
        out_dir=args.out_dir,
        inventory_dir=args.inventory_dir if args.inventory_dir.is_dir() else None,
        modsdk_prefix=args.modsdk_prefix,
        dry_run=args.dry_run,
        max_sheet_dim=args.max_sheet_dim,
    )
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0 if report["verification"]["all_passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
