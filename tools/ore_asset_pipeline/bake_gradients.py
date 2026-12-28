"""Offline pixel-accurate RGBA PNG baker for Ore UI CSS gradients.

NetEase Bedrock ModSDK JsonUI does not support native CSS `linear-gradient()`
or `radial-gradient()`. This module parses all 13 verified CSS gradient rules
across `hbui/*.css` (plus the 1 static JS rainbow hue spectrum in
`editor-project-*.js`) and bakes deterministic lossless RGBA PNG textures using
W3C CSS Images Level 3 semantics:
  - Full CSS Color Stop Fixup (§3.4.3): default 0%/100%, monotonic clamping for
    hard steps (e.g., `#e5c317 0` after `25%` -> `25%`), and even spacing.
  - Premultiplied-alpha sRGB linear interpolation (matching Chromium/Cohtml so
    `rgba(255,255,255,0) -> black` stays pure black without gray washout).
"""
from __future__ import annotations

import io
import math
import re
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from PIL import Image

from .extract_textures import DEFAULT_MODSDK_PREFIX, encode_deterministic_png, sha256_bytes

NAMED_COLORS: Dict[str, Tuple[float, float, float, float]] = {
    "black": (0.0, 0.0, 0.0, 1.0),
    "white": (255.0, 255.0, 255.0, 1.0),
    "transparent": (0.0, 0.0, 0.0, 0.0),
    "red": (255.0, 0.0, 0.0, 1.0),
    "lime": (0.0, 255.0, 0.0, 1.0),
    "blue": (0.0, 0.0, 255.0, 1.0),
    "yellow": (255.0, 255.0, 0.0, 1.0),
    "cyan": (0.0, 255.0, 255.0, 1.0),
    "magenta": (255.0, 0.0, 255.0, 1.0),
    "gray": (128.0, 128.0, 128.0, 1.0),
    "grey": (128.0, 128.0, 128.0, 1.0),
}

# Verified semantic names for Bedrock 1.26.71 CSS gradient selectors
SELECTOR_SEMANTIC_NAMES: Dict[str, Tuple[str, str]] = {
    ".dc6d710fb718a8a648d1": ("menus_sidebar_bg_linear", "Menus / Editor-Menu sidebar subtle light gradient"),
    ".aa88759216e5214649fc": ("editor_colorpicker_value_overlay", "Editor ColorPicker saturation-value vertical black overlay"),
    ".cb089adfab168048f403": ("editor_colorpicker_alpha_linear", "Editor ColorPicker alpha slider black-to-white gradient"),
    ".c6e21790728c594bd7ee": ("gameplay_death_vignette_radial", "Gameplay DeathScreen crimson radial vignette"),
    ".eaa8aa334c916ff9b40e": ("gameplay_bedtime_top_curtain", "Gameplay BedtimeScreen top eyelid fade gradient"),
    ".e44574feb869bea82389": ("gameplay_bedtime_bottom_curtain", "Gameplay BedtimeScreen bottom eyelid fade gradient"),
    ".a88022c7d0e4d7072bad": ("menus_gold_shimmer_bar", "Menus golden stepped accent bar"),
    ".bf740253a695fa2f7da0": ("menus_fade_mask_10_40", "Menus horizontal alpha fade mask (10% -> 40%)"),
    ".b9171e3b03ac18986cc8": ("menus_fade_mask_36_70", "Menus horizontal alpha fade mask (36% -> 70%)"),
    ".e1e5d39c5e4a33727d3b": ("menus_fade_mask_60_79", "Menus horizontal alpha fade mask (60% -> 79%)"),
    ".ea01f37659eeb024aec6:before": ("menus_border_red_stepped", "Menus crimson stepped border-image gradient"),
    ".e2f18f8269b80e2352e8:before": ("menus_border_gray_stepped", "Menus neutral gray stepped border-image gradient"),
}

_RULE_RE = re.compile(r"([^{}@;][^{}]*?)\{([^{}]+)\}")
_HEX_RE = re.compile(r"^#([0-9a-f]{3}|[0-9a-f]{4}|[0-9a-f]{6}|[0-9a-f]{8})$", re.IGNORECASE)
_RGBA_RE = re.compile(r"^rgba?\(\s*([^)]+)\s*\)$", re.IGNORECASE)


def _split_top_level_commas(text: str) -> List[str]:
    """Split a CSS argument list by top-level commas (respecting nested parens)."""
    parts: List[str] = []
    depth = 0
    buf: List[str] = []
    for ch in text:
        if ch == "(":
            depth += 1
            buf.append(ch)
        elif ch == ")":
            depth -= 1
            buf.append(ch)
        elif ch == "," and depth == 0:
            parts.append("".join(buf).strip())
            buf = []
        else:
            buf.append(ch)
    tail = "".join(buf).strip()
    if tail:
        parts.append(tail)
    return parts


def parse_css_color(token: str) -> Tuple[float, float, float, float]:
    """Parse a CSS color token into `(R, G, B, A)` with RGB in `[0, 255]` and A in `[0, 1]`."""
    s = token.strip().lower()
    if s in NAMED_COLORS:
        return NAMED_COLORS[s]
    hm = _HEX_RE.match(s)
    if hm:
        h = hm.group(1)
        if len(h) == 3:
            return (float(int(h[0] * 2, 16)), float(int(h[1] * 2, 16)), float(int(h[2] * 2, 16)), 1.0)
        if len(h) == 4:
            return (
                float(int(h[0] * 2, 16)),
                float(int(h[1] * 2, 16)),
                float(int(h[2] * 2, 16)),
                int(h[3] * 2, 16) / 255.0,
            )
        if len(h) == 6:
            return (float(int(h[0:2], 16)), float(int(h[2:4], 16)), float(int(h[4:6], 16)), 1.0)
        if len(h) == 8:
            return (
                float(int(h[0:2], 16)),
                float(int(h[2:4], 16)),
                float(int(h[4:6], 16)),
                int(h[6:8], 16) / 255.0,
            )
    rm = _RGBA_RE.match(s)
    if rm:
        args = [a.strip() for a in rm.group(1).split(",")]
        if len(args) not in (3, 4):
            raise ValueError(f"Invalid rgb/rgba color: {token!r}")
        r, g, b = float(args[0]), float(args[1]), float(args[2])
        a = float(args[3]) if len(args) == 4 else 1.0
        return (max(0.0, min(255.0, r)), max(0.0, min(255.0, g)), max(0.0, min(255.0, b)), max(0.0, min(1.0, a)))
    raise ValueError(f"Unsupported CSS color token: {token!r}")


def _parse_color_stop(raw_stop: str) -> Tuple[Tuple[float, float, float, float], Optional[float]]:
    """Parse `<color> [<percentage|0>]` into `((R, G, B, A), pos_0_to_1_or_None)`."""
    s = raw_stop.strip()
    # Match trailing position if present (outside parens)
    depth = 0
    split_idx = -1
    for i, ch in enumerate(s):
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
        elif ch.isspace() and depth == 0:
            split_idx = i
    if split_idx != -1:
        color_part = s[:split_idx].strip()
        pos_part = s[split_idx:].strip()
        pm = re.match(r"^([+-]?[0-9]+(?:\.[0-9]+)?)(%|px)?$", pos_part)
        if pm:
            val = float(pm.group(1))
            unit = pm.group(2) or ""
            pos = (val / 100.0) if unit == "%" else val
            return parse_css_color(color_part), pos
    return parse_css_color(s), None


def fixup_color_stops(
    raw_stops: List[Tuple[Tuple[float, float, float, float], Optional[float]]],
) -> List[Tuple[Tuple[float, float, float, float], float]]:
    """Apply W3C CSS Images Level 3 §3.4.3 color stop position fixup."""
    if len(raw_stops) < 2:
        raise ValueError(f"Gradient requires at least 2 color stops, got {len(raw_stops)}")

    colors = [c for c, _ in raw_stops]
    positions: List[Optional[float]] = [p for _, p in raw_stops]

    # Step 1: default endpoints
    if positions[0] is None:
        positions[0] = 0.0
    if positions[-1] is None:
        positions[-1] = 1.0

    # Step 2: monotonic non-decreasing clamping for all specified stops
    max_pos = positions[0]
    for i in range(1, len(positions)):
        p = positions[i]
        if p is not None:
            if p < max_pos:
                positions[i] = max_pos
            else:
                max_pos = p

    # Step 3: evenly space any remaining None runs
    i = 0
    while i < len(positions):
        if positions[i] is None:
            start_idx = i - 1
            end_idx = i
            while positions[end_idx] is None:
                end_idx += 1
            p0 = positions[start_idx]
            p1 = positions[end_idx]
            assert p0 is not None and p1 is not None
            span = end_idx - start_idx
            for k in range(1, span):
                positions[start_idx + k] = p0 + (p1 - p0) * (k / float(span))
            i = end_idx
        else:
            i += 1

    return [(colors[idx], float(positions[idx])) for idx in range(len(colors))]  # type: ignore[arg-type]


def _clamp_u8(val: float) -> int:
    iv = int(math.floor(val + 0.5))
    return 0 if iv < 0 else (255 if iv > 255 else iv)


def _rgba_to_u8(r: float, g: float, b: float, a: float) -> Tuple[int, int, int, int]:
    au8 = _clamp_u8(a * 255.0)
    if au8 == 0:
        # Zero out RGB on fully transparent pixels to prevent bilinear halo bleed on GPU samplers
        return (0, 0, 0, 0)
    return (_clamp_u8(r), _clamp_u8(g), _clamp_u8(b), au8)


def evaluate_gradient_stops(
    stops: List[Tuple[Tuple[float, float, float, float], float]],
    t: float,
) -> Tuple[int, int, int, int]:
    """Evaluate fixed-up CSS stops at normalized `t` using premultiplied-alpha sRGB."""
    if t <= stops[0][1]:
        return _rgba_to_u8(*stops[0][0])
    if t >= stops[-1][1]:
        return _rgba_to_u8(*stops[-1][0])

    # Find enclosing stop interval [i, i+1] where pos[i] <= t <= pos[i+1]
    for i in range(len(stops) - 1):
        c0, p0 = stops[i]
        c1, p1 = stops[i + 1]
        if p0 <= t <= p1:
            if p1 <= p0 + 1e-12:
                # Hard step: exact boundary resolves to right-hand stop if t == p1
                return _rgba_to_u8(*(c1 if t >= p1 else c0))
            frac = (t - p0) / (p1 - p0)
            # CSS Images L3 premultiplied-alpha linear interpolation
            a0, a1 = c0[3], c1[3]
            pr0, pg0, pb0 = c0[0] * a0, c0[1] * a0, c0[2] * a0
            pr1, pg1, pb1 = c1[0] * a1, c1[1] * a1, c1[2] * a1
            a = a0 + (a1 - a0) * frac
            pr = pr0 + (pr1 - pr0) * frac
            pg = pg0 + (pg1 - pg0) * frac
            pb = pb0 + (pb1 - pb0) * frac
            if a > 1e-9:
                r, g, b = pr / a, pg / a, pb / a
            else:
                r, g, b = 0.0, 0.0, 0.0
            return _rgba_to_u8(r, g, b, a)

    return _rgba_to_u8(*stops[-1][0])


def parse_css_gradient(expr: str) -> Dict[str, Any]:
    """Parse a CSS `linear-gradient(...)` or `radial-gradient(...)` expression."""
    s = expr.strip()
    m = re.match(r"^(linear-gradient|radial-gradient)\((.*)\)$", s, re.IGNORECASE | re.DOTALL)
    if not m:
        raise ValueError(f"Unsupported gradient expression: {expr!r}")

    fn_name = m.group(1).lower()
    args = _split_top_level_commas(m.group(2))
    if len(args) < 2:
        raise ValueError(f"Not enough gradient arguments: {expr!r}")

    if fn_name == "linear-gradient":
        angle_deg = 180.0
        stop_args = args
        first = args[0].strip().lower()
        ang_m = re.match(r"^([+-]?[0-9]+(?:\.[0-9]+)?)deg$", first)
        dir_map = {
            "to top": 0.0,
            "to right": 90.0,
            "to bottom": 180.0,
            "to left": 270.0,
            "to top right": 45.0,
            "to right top": 45.0,
            "to bottom right": 135.0,
            "to right bottom": 135.0,
            "to bottom left": 225.0,
            "to left bottom": 225.0,
            "to top left": 315.0,
            "to left top": 315.0,
        }
        if ang_m:
            angle_deg = float(ang_m.group(1)) % 360.0
            stop_args = args[1:]
        elif first in dir_map:
            angle_deg = dir_map[first]
            stop_args = args[1:]

        fixed_stops = fixup_color_stops([_parse_color_stop(st) for st in stop_args])
        has_hard_step = any(
            abs(fixed_stops[i + 1][1] - fixed_stops[i][1]) < 1e-9
            for i in range(len(fixed_stops) - 1)
        )
        return {
            "kind": "linear",
            "angle_deg": angle_deg,
            "has_hard_step": has_hard_step,
            "stops": fixed_stops,
            "expression": s,
        }

    # radial-gradient
    rx_pct, ry_pct, cx_pct, cy_pct = 0.5, 0.5, 0.5, 0.5
    stop_args = args
    first = args[0].strip().lower()
    rad_m = re.match(
        r"^([0-9]+(?:\.[0-9]+)?)%\s+([0-9]+(?:\.[0-9]+)?)%\s+at\s+"
        r"([0-9]+(?:\.[0-9]+)?)%\s+([0-9]+(?:\.[0-9]+)?)%$",
        first,
    )
    if rad_m:
        rx_pct = float(rad_m.group(1)) / 100.0
        ry_pct = float(rad_m.group(2)) / 100.0
        cx_pct = float(rad_m.group(3)) / 100.0
        cy_pct = float(rad_m.group(4)) / 100.0
        stop_args = args[1:]
    fixed_stops = fixup_color_stops([_parse_color_stop(st) for st in stop_args])
    return {
        "kind": "radial",
        "rx_pct": rx_pct,
        "ry_pct": ry_pct,
        "cx_pct": cx_pct,
        "cy_pct": cy_pct,
        "has_hard_step": False,
        "stops": fixed_stops,
        "expression": s,
    }


def render_gradient_image(parsed: Dict[str, Any]) -> Image.Image:
    """Render a parsed CSS gradient into an exact RGBA Pillow image."""
    stops = parsed["stops"]

    if parsed["kind"] == "linear":
        angle = parsed["angle_deg"] % 360.0
        has_hard_step = parsed["has_hard_step"]

        if abs(angle - 90.0) < 1e-6 or abs(angle - 270.0) < 1e-6:
            w = 400 if has_hard_step else 256
            h = 4
            im = Image.new("RGBA", (w, h))
            row_pixels: List[Tuple[int, int, int, int]] = []
            for x in range(w):
                t = ((x + 0.5) / float(w)) if has_hard_step else (x / float(w - 1))
                if abs(angle - 270.0) < 1e-6:
                    t = 1.0 - t
                row_pixels.append(evaluate_gradient_stops(stops, t))
            im.putdata(row_pixels * h)
            return im

        if abs(angle - 0.0) < 1e-6 or abs(angle - 180.0) < 1e-6:
            w = 4
            h = 400 if has_hard_step else 256
            im = Image.new("RGBA", (w, h))
            pixels: List[Tuple[int, int, int, int]] = []
            for y in range(h):
                t = ((y + 0.5) / float(h)) if has_hard_step else (y / float(h - 1))
                if abs(angle - 0.0) < 1e-6:
                    # 0deg == to top (bottom is 0%, top is 100%)
                    t = 1.0 - t
                px = evaluate_gradient_stops(stops, t)
                pixels.extend([px] * w)
            im.putdata(pixels)
            return im

        # General angled linear gradient (256x256)
        w, h = 256, 256
        rad = math.radians(angle)
        dx, dy = math.sin(rad), -math.cos(rad)
        grad_len = abs(w * dx) + abs(h * dy)
        im = Image.new("RGBA", (w, h))
        pixels = []
        hw, hh = w * 0.5, h * 0.5
        for y in range(h):
            oy = (y + 0.5) - hh
            for x in range(w):
                ox = (x + 0.5) - hw
                t = (ox * dx + oy * dy) / grad_len + 0.5
                pixels.append(evaluate_gradient_stops(stops, t))
        im.putdata(pixels)
        return im

    # Radial elliptical gradient (256x256)
    w, h = 256, 256
    cx = parsed["cx_pct"] * w
    cy = parsed["cy_pct"] * h
    rx = max(1e-6, parsed["rx_pct"] * w)
    ry = max(1e-6, parsed["ry_pct"] * h)
    im = Image.new("RGBA", (w, h))
    pixels = []
    for y in range(h):
        ny = ((y + 0.5) - cy) / ry
        ny2 = ny * ny
        for x in range(w):
            nx = ((x + 0.5) - cx) / rx
            t = math.sqrt(nx * nx + ny2)
            pixels.append(evaluate_gradient_stops(stops, t))
    im.putdata(pixels)
    return im


def _extract_balanced_gradient(txt: str, start_idx: int) -> str:
    open_paren = txt.find("(", start_idx)
    depth = 0
    for i in range(open_paren, len(txt)):
        ch = txt[i]
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
            if depth == 0:
                return txt[start_idx : i + 1]
    raise ValueError(f"Unbalanced gradient parentheses at offset {start_idx}")


def _extract_editor_hue_gradient(hbui: Path) -> Optional[Dict[str, Any]]:
    """Extract the static 13-stop rainbow hue spectrum from `editor-project-*.js`."""
    js_files = sorted(hbui.glob("editor-project-*.js"))
    if not js_files:
        return None
    txt = js_files[0].read_text(encoding="utf-8", errors="replace")
    m = re.search(r"\bID\s*=\s*\[(\{red:[^\]]+)\]", txt)
    if not m:
        return None
    rgb_tuples = re.findall(
        r"\{red:([0-9.]+),green:([0-9.]+),blue:([0-9.]+)\}",
        m.group(1),
    )
    if len(rgb_tuples) < 2:
        return None
    css_stops = [
        f"rgb({int(round(float(r) * 255))},{int(round(float(g) * 255))},{int(round(float(b) * 255))})"
        for r, g, b in rgb_tuples
    ]
    expr = "linear-gradient(90deg," + ",".join(css_stops) + ")"
    return {
        "gradient_id": "editor_colorpicker_hue_spectrum",
        "source_kind": "js_static",
        "source_file": js_files[0].name,
        "selector": "ColorPicker.hueGradient (ID array)",
        "css_property": "background",
        "description": "Editor ColorPicker 13-stop RGB rainbow hue spectrum",
        "expression": expr,
    }


def bake_all_gradients(
    mc_root: Path,
    out_dir: Path,
    modsdk_prefix: str = DEFAULT_MODSDK_PREFIX,
    dry_run: bool = False,
) -> Dict[str, Any]:
    """Scan all `hbui/*.css` (+ static JS hue bar) and bake pixel-accurate RGBA PNGs."""
    hbui = mc_root.resolve() / "data" / "gui" / "dist" / "hbui"
    out_dir = out_dir.resolve()
    modsdk_prefix = modsdk_prefix.strip("/")

    css_declarations: List[Dict[str, Any]] = []
    grad_fn_re = re.compile(r"(?:linear|radial)-gradient\(", re.IGNORECASE)

    for cf in sorted(hbui.glob("*.css")):
        txt = cf.read_text(encoding="utf-8", errors="replace")
        for rm in _RULE_RE.finditer(txt):
            sel = rm.group(1).strip()
            decls = rm.group(2)
            if "gradient(" not in decls.lower():
                continue
            for gm in grad_fn_re.finditer(decls):
                expr = _extract_balanced_gradient(decls, gm.start())
                # Identify CSS property name immediately preceding the gradient
                prop_start = max(0, decls.rfind(";", 0, gm.start()) + 1)
                prop_part = decls[prop_start : gm.start()].split(":")[0].strip()
                sem_name, sem_desc = SELECTOR_SEMANTIC_NAMES.get(
                    sel,
                    (f"css_grad_{sha256_bytes(expr.encode('utf-8'))[:10]}", f"CSS gradient from {sel}"),
                )
                css_declarations.append(
                    {
                        "gradient_id": sem_name,
                        "source_kind": "css",
                        "source_file": cf.name,
                        "selector": sel,
                        "css_property": prop_part,
                        "description": sem_desc,
                        "expression": expr,
                    }
                )

    js_static_list: List[Dict[str, Any]] = []
    hue_grad = _extract_editor_hue_gradient(hbui)
    if hue_grad is not None:
        js_static_list.append(hue_grad)

    # Deduplicate by normalized expression so shared CSS modules share 1 baked PNG
    baked_by_expr: Dict[str, Dict[str, Any]] = {}
    baked_pngs: Dict[str, Dict[str, Any]] = {}
    all_records: List[Dict[str, Any]] = []
    errors: List[Dict[str, Any]] = []
    written_files_count = 0

    for item in css_declarations + js_static_list:
        expr = item["expression"]
        try:
            if expr not in baked_by_expr:
                parsed = parse_css_gradient(expr)
                im = render_gradient_image(parsed)
                png_bytes = encode_deterministic_png(im, compress_level=6)
                # Verify round-trip decoding as valid RGBA PNG
                with Image.open(io.BytesIO(png_bytes)) as check_im:
                    check_im.load()
                    if check_im.mode != "RGBA" or check_im.size != im.size:
                        raise ValueError(f"Baked PNG failed RGBA verification: {check_im.mode} {check_im.size}")

                gid = item["gradient_id"]
                while gid in baked_pngs:
                    gid = f"{gid}_{sha256_bytes(png_bytes)[:6]}"

                rel_path = f"gradients/{gid}.png"
                modsdk_path = f"{modsdk_prefix}/gradients/{gid}"
                if not dry_run:
                    dst = out_dir / rel_path
                    dst.parent.mkdir(parents=True, exist_ok=True)
                    dst.write_bytes(png_bytes)
                    written_files_count += 1

                baked_entry = {
                    "gradient_id": gid,
                    "source_kind": item["source_kind"],
                    "description": item["description"],
                    "kind": parsed["kind"],
                    "angle_deg": parsed.get("angle_deg"),
                    "has_hard_step": parsed["has_hard_step"],
                    "expression": expr,
                    "stops": [
                        {
                            "rgba": [round(c[0], 3), round(c[1], 3), round(c[2], 3), round(c[3], 4)],
                            "position": round(pos, 6),
                        }
                        for c, pos in parsed["stops"]
                    ],
                    "rel_path": rel_path,
                    "modsdk_path": modsdk_path,
                    "width": im.size[0],
                    "height": im.size[1],
                    "mode": "RGBA",
                    "size_bytes": len(png_bytes),
                    "sha256": sha256_bytes(png_bytes),
                    "sample_start_rgba": list(im.getpixel((0, 0))),
                    "sample_end_rgba": list(im.getpixel((im.size[0] - 1, im.size[1] - 1))),
                    "css_occurrences": [],
                }
                baked_by_expr[expr] = baked_entry
                baked_pngs[gid] = baked_entry

            target = baked_by_expr[expr]
            target["css_occurrences"].append(
                {
                    "source_kind": item["source_kind"],
                    "source_file": item["source_file"],
                    "selector": item["selector"],
                    "css_property": item["css_property"],
                }
            )
            all_records.append(
                {
                    **item,
                    "canonical_gradient_id": target["gradient_id"],
                    "rel_path": target["rel_path"],
                    "modsdk_path": target["modsdk_path"],
                    "width": target["width"],
                    "height": target["height"],
                    "sha256": target["sha256"],
                }
            )
        except Exception as exc:
            errors.append({"gradient_id": item["gradient_id"], "expression": expr, "error": str(exc)})

    summary = {
        "css_gradient_declarations_count": len(css_declarations),
        "unique_css_gradients_count": sum(1 for g in baked_pngs.values() if g["source_kind"] == "css"),
        "js_static_gradients_count": len(js_static_list),
        "total_baked_pngs_count": len(baked_pngs),
        "written_files_count": written_files_count,
        "error_count": len(errors),
    }

    return {
        "summary": summary,
        "baked_gradients": dict(sorted(baked_pngs.items())),
        "declarations": all_records,
        "errors": errors,
    }
