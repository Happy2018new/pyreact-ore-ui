"""CSS `border-image` & DDUI 9-slice parser, CSS->ModSDK converter, and validator.

Parses directly from international Bedrock 1.26.71 `hbui/*.css` + C++ DDUI defaults:
  - All 240 CSS `border-image*` rules (`source`, `slice`, `width`, `outset`, `repeat`, shorthand)
  - All 1,446 `BorderImage*` theme tokens (365 groups across 56 scopes) + 16 SolidJS
    `--mcPrimitiveButton*Image*` tokens (4 groups)
  - All 41 C++ DDUI default CSS tokens (`sub_1479E50D0`) verifying `width[i] == slice[i] * 0.2rem`

Exact coordinate conversion verified via `mcdk-assistant` (`SetImageAdaptionType`
`originNineSlice`) and `PyreactMC` (`Image.nineSliceData`):
  - CSS `border-image-slice` order: `(top, right, bottom, left)`
  - ModSDK `originNineSlice` order: `(left, right, top, bottom)`
"""
from __future__ import annotations

import json
import re
from collections import defaultdict
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple, TypeVar

T = TypeVar("T")

URL_RE = re.compile(r'url\(\s*["\']?([^"\')]+?)["\']?\s*\)')
RULE_RE = re.compile(r"([^{}@;][^{}]*?)\{([^{}]+)\}")
VAR_DECL_RE = re.compile(r"(--[A-Za-z0-9_-]+)\s*:\s*([^;{}]+)")
VAR_REF_RE = re.compile(r"var\(\s*(--[A-Za-z0-9_-]+)\s*(?:,\s*([^)]+))?\)")
BORDER_TOKEN_RE = re.compile(r"^(--.+?)BorderImage(Source|Slice|Width|Outset|Repeat)$")
SOLID_BTN_TOKEN_RE = re.compile(r"^(--mcPrimitiveButton[A-Za-z0-9]+)Image(Slice|Width|Outset|Repeat)?$")
NUM_UNIT_RE = re.compile(r"^([+-]?[0-9]+(?:\.[0-9]+)?)(%|rem|px)?$")

# Known CSS class-level slice inheritance pairs verified in Bedrock 1.26.71 CSS modules
_CSS_CLASS_SLICE_INHERITANCE = {
    ".a7dcd02180d031bd69af": ".b3f9bdd72a8542a94141",  # hardcore-mode-border-dead -> hardcore-mode-border
    ".d5c208b146a7110cbb65": ".d5d23cfd5afd2b868451",  # editor keyboard-key -> keyboard-key base
    ".db1cf3eb0626cff61a70": ".d5d23cfd5afd2b868451",  # editor keyboard-key variant -> keyboard-key base
}

# Verified via IDA Pro (`sub_1479E50D0` in `Minecraft.Windows.exe.i64`)
FALLBACK_DDUI_DEFAULT_TOKENS_41: Dict[str, str] = {
    "panelPaddingLeft": "0.4rem",
    "panelPaddingRight": "0.4rem",
    "panelBorderImageSource": 'url("/hbui/assets/neutral-elevated-control-panel-959f59be1463847c54aa.png")',
    "panelBorderImageSlice": "4 4 6 4 fill",
    "panelBorderTopWidth": "0.8rem",
    "panelBorderRightWidth": "0.8rem",
    "panelBorderBottomWidth": "1.2rem",
    "panelBorderLeftWidth": "0.8rem",
    "panelBorderImageWidth": "0.8rem 0.8rem 1.2rem 0.8rem",
    "panelBorderImageOutset": "0 0 0 0",
    "panelTextPaddingLeft": "1.2rem",
    "panelTextPaddingRight": "1.2rem",
    "panelTextMarginTop": "0",
    "panelClosePaddingTop": "1.8rem",
    "panelClosePaddingLeft": "0.8rem",
    "panelClosePaddingRight": "1.4rem",
    "panelCloseMarginTop": "0",
    "panelCloseMarginBottom": "0",
    "typographyParagraphOverflowWrap": "break-word",
    "typographyColor": "#ffffff",
    "typographyHoverableColor": "#EBEBEB",
    "typographyShadow": "0.2rem 0.2rem rgba(0, 0, 0, 0.4)",
    "typographyOverflowWrap": "break-word",
    "flexPaddingLeft": "2.4rem",
    "flexPaddingRight": "2.4rem",
    "formButtonPaddingLeft": "2.4rem",
    "formButtonPaddingRight": "2.4rem",
    "formButtonPaddingTop": "0.1rem",
    "formButtonPaddingBottom": "0.1rem",
    "formButtonHorizontalPaddingBetweenLeft": "0.1rem",
    "formButtonHorizontalPaddingBetweenRight": "0.1rem",
    "formDividerBorderBottomWidth": "0.2rem",
    "formDividerBorderBottomColor": "rgba(255, 255, 255, 0.1)",
    "formDividerBorderTopWidth": "0.2rem",
    "formDividerBorderTopColor": "rgba(0, 0, 0, 0.3)",
    "formDividerMarginTop": "1.2rem",
    "formDividerMarginBottom": "1.2rem",
    "formImagePaddingLeft": "2.4rem",
    "formImagePaddingRight": "2.4rem",
    "formImagePaddingTop": "0.1rem",
    "formImagePaddingBottom": "0.1rem",
}


def _clean_num(val: float) -> Any:
    """Return `int` when mathematically integral, else rounded `float`."""
    r = round(val, 6)
    if abs(r - round(r)) < 1e-9:
        return int(round(r))
    return r


def expand_css_4_values(values: Sequence[T]) -> Tuple[T, T, T, T]:
    """Expand 1..4 CSS shorthand values into `(top, right, bottom, left)`."""
    n = len(values)
    if n == 1:
        a = values[0]
        return (a, a, a, a)
    if n == 2:
        v, h = values[0], values[1]
        return (v, h, v, h)
    if n == 3:
        t, h, b = values[0], values[1], values[2]
        return (t, h, b, h)
    if n == 4:
        return (values[0], values[1], values[2], values[3])
    raise ValueError(f"Expected 1..4 CSS values, got {n}: {values!r}")


def css_trbl_to_modsdk_lrtb(trbl: Tuple[T, T, T, T]) -> Tuple[T, T, T, T]:
    """Convert CSS `(top, right, bottom, left)` to ModSDK `originNineSlice` `(left, right, top, bottom)`."""
    top, right, bottom, left = trbl
    return (left, right, top, bottom)


def ddui_slice_to_width_rem(slice_trbl: Tuple[float, float, float, float]) -> Tuple[float, float, float, float]:
    """Apply C++ DDUI (`sub_1479D64C0`) formula: `border_image_width[i] = slice[i] * 0.2rem`."""
    return tuple(_clean_num(float(v) * 0.2) for v in slice_trbl)  # type: ignore[return-value]


def parse_border_image_slice(raw: Optional[str]) -> Dict[str, Any]:
    """Parse a CSS `border-image-slice` value into TRBL and ModSDK LRTB tuples."""
    if raw is None:
        return {"raw": None, "kind": "missing"}
    s = raw.strip()
    if s in ("initial", "inherit", "unset", "none"):
        return {"raw": s, "kind": "keyword", "keyword": s}
    vm = VAR_REF_RE.fullmatch(s)
    if vm:
        return {"raw": s, "kind": "var", "var_name": vm.group(1), "fallback": vm.group(2)}

    parts = s.split()
    fill = False
    nums: List[Any] = []
    units: List[str] = []
    for tok in parts:
        if tok.lower() == "fill":
            fill = True
            continue
        m = NUM_UNIT_RE.match(tok)
        if not m:
            return {"raw": s, "kind": "unparsed", "error": f"Unexpected token {tok!r}"}
        nums.append(_clean_num(float(m.group(1))))
        units.append(m.group(2) or "")

    if not nums or len(nums) > 4:
        return {"raw": s, "kind": "unparsed", "error": f"Invalid slice token count ({len(nums)})"}

    trbl = expand_css_4_values(nums)
    units_trbl = expand_css_4_values(units)
    lrtb = css_trbl_to_modsdk_lrtb(trbl)
    return {
        "raw": s,
        "kind": "literal",
        "fill": fill,
        "units_trbl": list(units_trbl),
        "is_percentage": any(u == "%" for u in units_trbl),
        "css_trbl": list(trbl),
        "modsdk_lrtb": list(lrtb),
    }


def parse_css_box_lengths(raw: Optional[str]) -> Dict[str, Any]:
    """Parse CSS `border-image-width` or `border-image-outset` (rem, px, or unitless)."""
    if raw is None:
        return {"raw": None, "kind": "missing"}
    s = raw.strip()
    if s in ("initial", "inherit", "unset", "auto", "none"):
        return {"raw": s, "kind": "keyword", "keyword": s}
    vm = VAR_REF_RE.fullmatch(s)
    if vm:
        return {"raw": s, "kind": "var", "var_name": vm.group(1), "fallback": vm.group(2)}

    parts = s.split()
    vals: List[Any] = []
    units: List[str] = []
    for tok in parts:
        m = NUM_UNIT_RE.match(tok)
        if not m:
            return {"raw": s, "kind": "unparsed", "error": f"Unexpected token {tok!r}"}
        vals.append(_clean_num(float(m.group(1))))
        units.append(m.group(2) or "")

    if not vals or len(vals) > 4:
        return {"raw": s, "kind": "unparsed", "error": f"Invalid length token count ({len(vals)})"}

    trbl = expand_css_4_values(vals)
    units_trbl = expand_css_4_values(units)
    lrtb = css_trbl_to_modsdk_lrtb(trbl)
    result: Dict[str, Any] = {
        "raw": s,
        "kind": "literal",
        "units_trbl": list(units_trbl),
        "css_trbl": list(trbl),
        "modsdk_lrtb": list(lrtb),
    }
    if all(u in ("rem", "") for u in units_trbl) and any(u == "rem" for u in units_trbl):
        # 1 logical px == 0.2rem in Ore UI (html.fontSize = 5 * guiScale)
        result["css_trbl_rem"] = list(trbl)
        result["modsdk_lrtb_rem"] = list(lrtb)
        result["css_trbl_logical_px"] = [_clean_num(float(v) / 0.2) for v in trbl]
        result["modsdk_lrtb_logical_px"] = [_clean_num(float(v) / 0.2) for v in lrtb]
    elif all(v == 0 for v in trbl):
        result["css_trbl_rem"] = [0, 0, 0, 0]
        result["modsdk_lrtb_rem"] = [0, 0, 0, 0]
        result["css_trbl_logical_px"] = [0, 0, 0, 0]
        result["modsdk_lrtb_logical_px"] = [0, 0, 0, 0]
    return result


def validate_nineslice_bounds(
    lrtb: Sequence[float],
    width: Optional[int],
    height: Optional[int],
) -> Dict[str, Any]:
    """Validate ModSDK `(L, R, T, B)` slice coordinates against texture `(width, height)`.

    Enforces:
      - Hard bounds (error if violated): `0 <= L < width`, `0 <= R < width`,
        `0 <= T < height`, `0 <= B < height`.
      - Non-overlapping center (warning if violated): `L + R <= width`, `T + B <= height`.
    """
    left, right, top, bottom = (float(lrtb[0]), float(lrtb[1]), float(lrtb[2]), float(lrtb[3]))
    anomalies: List[Dict[str, Any]] = []
    if width is None or height is None or width <= 0 or height <= 0:
        return {
            "hard_bounds_valid": False,
            "center_non_overlapping": False,
            "anomalies": [{"severity": "error", "code": "missing_texture_dimensions"}],
        }

    hard_ok = True
    if not (0.0 <= left < width):
        hard_ok = False
        anomalies.append(
            {"severity": "error", "code": "left_out_of_bounds", "detail": f"L={left} not in [0, {width})"}
        )
    if not (0.0 <= right < width):
        hard_ok = False
        anomalies.append(
            {"severity": "error", "code": "right_out_of_bounds", "detail": f"R={right} not in [0, {width})"}
        )
    if not (0.0 <= top < height):
        hard_ok = False
        anomalies.append(
            {"severity": "error", "code": "top_out_of_bounds", "detail": f"T={top} not in [0, {height})"}
        )
    if not (0.0 <= bottom < height):
        hard_ok = False
        anomalies.append(
            {"severity": "error", "code": "bottom_out_of_bounds", "detail": f"B={bottom} not in [0, {height})"}
        )

    center_ok = True
    if left + right > width:
        center_ok = False
        anomalies.append(
            {
                "severity": "warning",
                "code": "horizontal_slice_overlap",
                "detail": f"L+R={_clean_num(left + right)} > width={width} (center collapses to 0)",
            }
        )
    if top + bottom > height:
        center_ok = False
        anomalies.append(
            {
                "severity": "warning",
                "code": "vertical_slice_overlap",
                "detail": f"T+B={_clean_num(top + bottom)} > height={height} (center collapses to 0)",
            }
        )

    return {
        "hard_bounds_valid": hard_ok,
        "center_non_overlapping": center_ok,
        "anomalies": anomalies,
    }


def _extract_filename_from_css_source(val: Optional[str]) -> Optional[str]:
    if not val:
        return None
    um = URL_RE.search(val)
    if not um:
        return None
    u = um.group(1).strip()
    if u.startswith("data:"):
        return None
    return Path(u.split("?")[0].split("#")[0]).name


def _load_ddui_default_tokens(inventory_dir: Optional[Path]) -> Dict[str, str]:
    if inventory_dir is not None:
        t1_path = inventory_dir / "elements_t1.json"
        if t1_path.is_file():
            t1 = json.loads(t1_path.read_text(encoding="utf-8"))
            toks = (
                t1.get("design_systems", {})
                .get("cpp_ddui_and_core_bridges", {})
                .get("ddui_default_css_tokens_41")
            )
            if isinstance(toks, dict) and toks:
                return dict(toks)
    return dict(FALLBACK_DDUI_DEFAULT_TOKENS_41)


def build_nineslice_catalog(
    mc_root: Path,
    texture_result: Dict[str, Any],
    inventory_dir: Optional[Path] = None,
) -> Dict[str, Any]:
    """Parse all CSS 9-slice rules, theme tokens & DDUI defaults and validate bounds."""
    hbui = mc_root.resolve() / "data" / "gui" / "dist" / "hbui"
    css_files = sorted(hbui.glob("*.css"))

    aliases_by_filename: Dict[str, str] = texture_result["aliases_by_filename"]
    canonical_blobs: Dict[str, Dict[str, Any]] = texture_result["canonical_blobs"]

    def resolve_tex(fname: Optional[str]) -> Optional[Dict[str, Any]]:
        if not fname:
            return None
        cid = aliases_by_filename.get(fname)
        if not cid:
            return None
        return canonical_blobs.get(cid)

    # Pass 1: Collect all CSS rules and all BorderImage / SolidJS theme token blocks
    css_rules_raw: List[Dict[str, Any]] = []
    theme_blocks_border: List[Dict[str, Any]] = []
    theme_blocks_solid: List[Dict[str, Any]] = []
    border_token_raw_count = 0
    solid_token_raw_count = 0

    for cf in css_files:
        txt = cf.read_text(encoding="utf-8", errors="replace")
        for m in RULE_RE.finditer(txt):
            sel = m.group(1).strip()
            decls = m.group(2)

            b_toks: Dict[str, str] = {}
            s_toks: Dict[str, str] = {}
            for vm in VAR_DECL_RE.finditer(decls):
                vk, vv = vm.group(1), vm.group(2).strip()
                if "BorderImage" in vk or "border-image" in vk.lower():
                    b_toks[vk] = vv
                    border_token_raw_count += 1
                elif SOLID_BTN_TOKEN_RE.match(vk):
                    s_toks[vk] = vv
                    solid_token_raw_count += 1

            if b_toks:
                theme_blocks_border.append({"css_file": cf.name, "selector": sel, "tokens": b_toks})
            if s_toks:
                theme_blocks_solid.append({"css_file": cf.name, "selector": sel, "tokens": s_toks})

            if "border-image" not in decls:
                continue
            bi: Dict[str, str] = {}
            for prop in (
                "border-image-source",
                "border-image-slice",
                "border-image-width",
                "border-image-outset",
                "border-image-repeat",
                "border-image",
            ):
                pm = re.search(rf"(?:^|;)\s*{prop}\s*:\s*([^;]+)", decls)
                if pm:
                    bi[prop] = pm.group(1).strip()
            if bi:
                src_val = bi.get("border-image-source") or bi.get("border-image") or ""
                fname = _extract_filename_from_css_source(src_val)
                um = URL_RE.search(src_val)
                css_rules_raw.append(
                    {
                        "css_file": cf.name,
                        "selector": sel,
                        "asset_url": um.group(1).strip() if um else None,
                        "asset_filename": fname,
                        **bi,
                    }
                )

    # Pass 2: Group theme tokens by (css_file, selector, prefix) and resolve base-scope inheritance
    base_scope_tokens: Dict[Tuple[str, str], str] = {}
    for blk in theme_blocks_border:
        if blk["selector"] in (".gameplay", ".menus"):
            for k, v in blk["tokens"].items():
                base_scope_tokens[(blk["css_file"], k)] = v

    theme_groups: List[Dict[str, Any]] = []
    all_anomalies: List[Dict[str, Any]] = []
    per_texture_records: Dict[str, List[Dict[str, Any]]] = defaultdict(list)

    def _process_token_group(
        source_kind: str,
        css_file: str,
        selector: str,
        prefix: str,
        raw_src: Optional[str],
        raw_slice: Optional[str],
        raw_width: Optional[str],
        raw_outset: Optional[str],
        raw_repeat: Optional[str],
        inherited_from: Optional[str] = None,
    ) -> Dict[str, Any]:
        fname = _extract_filename_from_css_source(raw_src)
        tex = resolve_tex(fname)
        parsed_slice = parse_border_image_slice(raw_slice)
        parsed_width = parse_css_box_lengths(raw_width)
        parsed_outset = parse_css_box_lengths(raw_outset)
        repeat_val = (raw_repeat or "stretch").strip()

        entry: Dict[str, Any] = {
            "source_kind": source_kind,
            "css_file": css_file,
            "selector": selector,
            "token_prefix": prefix,
            "inherited_from": inherited_from,
            "raw_source": raw_src,
            "asset_filename": fname,
            "canonical_id": tex["canonical_id"] if tex else None,
            "modsdk_path": tex["modsdk_path"] if tex else None,
            "texture_width": tex["width"] if tex else None,
            "texture_height": tex["height"] if tex else None,
            "slice": parsed_slice,
            "width": parsed_width,
            "outset": parsed_outset,
            "repeat": repeat_val,
        }

        if tex and parsed_slice.get("kind") == "literal" and not parsed_slice.get("is_percentage"):
            lrtb = parsed_slice["modsdk_lrtb"]
            trbl = parsed_slice["css_trbl"]
            v = validate_nineslice_bounds(lrtb, tex["width"], tex["height"])
            entry["validation"] = v
            # Check C++ DDUI / Ore UI 1x logical pixel formula (width_rem == slice * 0.2rem)
            expected_w_rem = list(ddui_slice_to_width_rem(tuple(trbl)))  # type: ignore[arg-type]
            actual_w_rem = parsed_width.get("css_trbl_rem")
            if actual_w_rem is not None:
                entry["matches_02rem_formula"] = all(
                    abs(float(a) - float(b)) < 1e-6 for a, b in zip(actual_w_rem, expected_w_rem)
                )
            for anom in v["anomalies"]:
                all_anomalies.append(
                    {
                        "origin": f"{source_kind}:{css_file}:{selector}:{prefix}",
                        "canonical_id": tex["canonical_id"],
                        "asset_filename": fname,
                        "texture_size": [tex["width"], tex["height"]],
                        "css_trbl": trbl,
                        "modsdk_lrtb": lrtb,
                        **anom,
                    }
                )
            per_texture_records[tex["canonical_id"]].append(
                {
                    "origin": f"{source_kind}:{selector}:{prefix}",
                    "modsdk_lrtb": lrtb,
                    "css_trbl": trbl,
                    "fill": parsed_slice["fill"],
                    "repeat": repeat_val,
                    "width_rem_lrtb": parsed_width.get("modsdk_lrtb_rem"),
                    "outset_rem_lrtb": parsed_outset.get("modsdk_lrtb_rem"),
                }
            )
        return entry

    # BorderImage* theme tokens (1,446 raw -> 365 groups)
    for blk in theme_blocks_border:
        by_prefix: Dict[str, Dict[str, str]] = defaultdict(dict)
        for vk, vv in blk["tokens"].items():
            bm = BORDER_TOKEN_RE.match(vk)
            if bm:
                by_prefix[bm.group(1)][bm.group(2)] = vv
        for pref in sorted(by_prefix.keys()):
            d = by_prefix[pref]
            inherited = None
            raw_sl = d.get("Slice")
            raw_w = d.get("Width")
            raw_o = d.get("Outset")
            raw_r = d.get("Repeat")
            if raw_sl is None and (blk["css_file"], pref + "BorderImageSlice") in base_scope_tokens:
                raw_sl = base_scope_tokens[(blk["css_file"], pref + "BorderImageSlice")]
                raw_w = raw_w or base_scope_tokens.get((blk["css_file"], pref + "BorderImageWidth"))
                raw_o = raw_o or base_scope_tokens.get((blk["css_file"], pref + "BorderImageOutset"))
                raw_r = raw_r or base_scope_tokens.get((blk["css_file"], pref + "BorderImageRepeat"))
                inherited = ".gameplay" if "gameplay" in blk["css_file"] else ".menus"
            theme_groups.append(
                _process_token_group(
                    source_kind="theme_border_image",
                    css_file=blk["css_file"],
                    selector=blk["selector"],
                    prefix=pref,
                    raw_src=d.get("Source"),
                    raw_slice=raw_sl,
                    raw_width=raw_w,
                    raw_outset=raw_o,
                    raw_repeat=raw_r,
                    inherited_from=inherited,
                )
            )

    # SolidJS --mcPrimitiveButton*Image* theme tokens (16 raw -> 4 groups)
    for blk in theme_blocks_solid:
        by_prefix_s: Dict[str, Dict[str, str]] = defaultdict(dict)
        for vk, vv in blk["tokens"].items():
            sm = SOLID_BTN_TOKEN_RE.match(vk)
            if sm:
                part = sm.group(2) or "Source"
                by_prefix_s[sm.group(1)][part] = vv
        for pref in sorted(by_prefix_s.keys()):
            d = by_prefix_s[pref]
            theme_groups.append(
                _process_token_group(
                    source_kind="theme_solid_button_image",
                    css_file=blk["css_file"],
                    selector=blk["selector"],
                    prefix=pref,
                    raw_src=d.get("Source"),
                    raw_slice=d.get("Slice"),
                    raw_width=d.get("Width"),
                    raw_outset=d.get("Outset"),
                    raw_repeat=d.get("Repeat"),
                )
            )

    # Pass 3: Parse & validate all 240 CSS rules (including class inheritance for literal URLs)
    rules_by_file_sel: Dict[Tuple[str, str], Dict[str, Any]] = {
        (r["css_file"], r["selector"]): r for r in css_rules_raw
    }
    parsed_css_rules: List[Dict[str, Any]] = []

    for r in css_rules_raw:
        raw_sl = r.get("border-image-slice")
        raw_w = r.get("border-image-width")
        raw_o = r.get("border-image-outset")
        raw_rep = r.get("border-image-repeat")
        inherited_sel = None

        if raw_sl is None and r["selector"] in _CSS_CLASS_SLICE_INHERITANCE:
            parent_sel = _CSS_CLASS_SLICE_INHERITANCE[r["selector"]]
            parent_rule = rules_by_file_sel.get((r["css_file"], parent_sel))
            if parent_rule:
                raw_sl = parent_rule.get("border-image-slice")
                raw_w = raw_w or parent_rule.get("border-image-width")
                raw_o = raw_o or parent_rule.get("border-image-outset")
                raw_rep = raw_rep or parent_rule.get("border-image-repeat")
                inherited_sel = parent_sel

        parsed_sl = parse_border_image_slice(raw_sl)
        parsed_w = parse_css_box_lengths(raw_w)
        parsed_o = parse_css_box_lengths(raw_o)
        fname = r.get("asset_filename")
        tex = resolve_tex(fname)

        rule_out: Dict[str, Any] = {
            "css_file": r["css_file"],
            "selector": r["selector"],
            "inherited_from": inherited_sel,
            "border_image_source": r.get("border-image-source"),
            "border_image_shorthand": r.get("border-image"),
            "asset_filename": fname,
            "canonical_id": tex["canonical_id"] if tex else None,
            "modsdk_path": tex["modsdk_path"] if tex else None,
            "slice": parsed_sl,
            "width": parsed_w,
            "outset": parsed_o,
            "repeat": raw_rep,
        }

        if tex and parsed_sl.get("kind") == "literal" and not parsed_sl.get("is_percentage"):
            lrtb = parsed_sl["modsdk_lrtb"]
            trbl = parsed_sl["css_trbl"]
            v = validate_nineslice_bounds(lrtb, tex["width"], tex["height"])
            rule_out["validation"] = v
            for anom in v["anomalies"]:
                all_anomalies.append(
                    {
                        "origin": f"css_rule:{r['css_file']}:{r['selector']}",
                        "canonical_id": tex["canonical_id"],
                        "asset_filename": fname,
                        "texture_size": [tex["width"], tex["height"]],
                        "css_trbl": trbl,
                        "modsdk_lrtb": lrtb,
                        **anom,
                    }
                )
            per_texture_records[tex["canonical_id"]].append(
                {
                    "origin": f"css_rule:{r['css_file']}:{r['selector']}",
                    "modsdk_lrtb": lrtb,
                    "css_trbl": trbl,
                    "fill": parsed_sl["fill"],
                    "repeat": raw_rep or "stretch",
                    "width_rem_lrtb": parsed_w.get("modsdk_lrtb_rem"),
                    "outset_rem_lrtb": parsed_o.get("modsdk_lrtb_rem"),
                }
            )
        parsed_css_rules.append(rule_out)

    # Pass 4: Parse & validate C++ DDUI 41 default CSS tokens (including `slice[i] * 0.2rem`)
    ddui_tokens_41 = _load_ddui_default_tokens(inventory_dir)
    ddui_panel_entry = _process_token_group(
        source_kind="ddui_default",
        css_file="pack://styling/data-driven-style.css",
        selector=":root (DDUI C++ default)",
        prefix="panel",
        raw_src=ddui_tokens_41.get("panelBorderImageSource"),
        raw_slice=ddui_tokens_41.get("panelBorderImageSlice"),
        raw_width=ddui_tokens_41.get("panelBorderImageWidth"),
        raw_outset=ddui_tokens_41.get("panelBorderImageOutset"),
        raw_repeat=ddui_tokens_41.get("panelBorderImageRepeat"),
    )
    # Explicitly assert DDUI `slice[i] * 0.2rem` parity
    ddui_trbl = tuple(ddui_panel_entry["slice"]["css_trbl"])
    ddui_expected_w = list(ddui_slice_to_width_rem(ddui_trbl))
    ddui_actual_w = ddui_panel_entry["width"].get("css_trbl_rem")
    ddui_formula_ok = ddui_actual_w == ddui_expected_w

    # Pass 5: Build canonical per-texture 9-slice lookup table (detecting any multi-slice variants)
    nineslice_by_texture: Dict[str, Dict[str, Any]] = {}
    texture_slice_conflicts: List[Dict[str, Any]] = []

    for cid in sorted(per_texture_records.keys()):
        recs = per_texture_records[cid]
        tex = canonical_blobs[cid]
        unique_lrtb = []
        seen_lrtb = set()
        for rec in recs:
            key = tuple(rec["modsdk_lrtb"])
            if key not in seen_lrtb:
                seen_lrtb.add(key)
                unique_lrtb.append(rec)
        primary = unique_lrtb[0]
        v = validate_nineslice_bounds(primary["modsdk_lrtb"], tex["width"], tex["height"])
        nineslice_by_texture[cid] = {
            "canonical_id": cid,
            "modsdk_path": tex["modsdk_path"],
            "width": tex["width"],
            "height": tex["height"],
            "modsdk_lrtb": primary["modsdk_lrtb"],
            "css_trbl": primary["css_trbl"],
            "fill": primary["fill"],
            "repeat": primary["repeat"],
            "width_rem_lrtb": primary["width_rem_lrtb"],
            "outset_rem_lrtb": primary["outset_rem_lrtb"],
            "hard_bounds_valid": v["hard_bounds_valid"],
            "center_non_overlapping": v["center_non_overlapping"],
            "variant_count": len(unique_lrtb),
            "sources_count": len(recs),
            "sources": [rec["origin"] for rec in recs],
        }
        if len(unique_lrtb) > 1:
            nineslice_by_texture[cid]["alternate_slices_lrtb"] = [
                {"modsdk_lrtb": u["modsdk_lrtb"], "origin": u["origin"]} for u in unique_lrtb[1:]
            ]
            texture_slice_conflicts.append(
                {
                    "canonical_id": cid,
                    "slices": [{"modsdk_lrtb": u["modsdk_lrtb"], "origin": u["origin"]} for u in unique_lrtb],
                }
            )

    # Validation summary
    checked_entries = [
        g for g in theme_groups if "validation" in g
    ] + [
        r for r in parsed_css_rules if "validation" in r
    ] + ([ddui_panel_entry] if "validation" in ddui_panel_entry else [])

    hard_errors = [a for a in all_anomalies if a["severity"] == "error"]
    overlap_warnings = [a for a in all_anomalies if a["severity"] == "warning"]

    summary = {
        "css_rules_count": len(parsed_css_rules),
        "theme_border_image_tokens_raw_count": border_token_raw_count,
        "theme_solid_button_tokens_raw_count": solid_token_raw_count,
        "theme_token_groups_count": len(theme_groups),
        "ddui_default_tokens_count": len(ddui_tokens_41),
        "ddui_02rem_formula_verified": ddui_formula_ok,
        "unique_nineslice_textures_count": len(nineslice_by_texture),
        "total_bounds_checked": len(checked_entries),
        "hard_bounds_valid_count": sum(1 for e in checked_entries if e["validation"]["hard_bounds_valid"]),
        "hard_bounds_error_count": len(hard_errors),
        "center_overlap_warning_count": len(overlap_warnings),
        "texture_multi_slice_variants_count": len(texture_slice_conflicts),
    }

    return {
        "summary": summary,
        "modsdk_order": "left, right, top, bottom",
        "css_order": "top, right, bottom, left",
        "nineslice_by_texture": nineslice_by_texture,
        "theme_token_groups": theme_groups,
        "css_rules": parsed_css_rules,
        "ddui_defaults": {
            "tokens_41": ddui_tokens_41,
            "panel_nineslice": ddui_panel_entry,
            "formula_02rem_verified": ddui_formula_ok,
        },
        "anomalies": all_anomalies,
        "texture_slice_conflicts": texture_slice_conflicts,
    }
