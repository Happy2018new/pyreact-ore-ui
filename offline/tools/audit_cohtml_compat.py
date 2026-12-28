#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Cohtml (Coherent Gameface / Renoir) -> Chromium Compatibility Auditor.

Exhaustively scans ALL official Bedrock 1.26.71 Ore UI CSS & JS bundles under
`D:\\Program\\Minecraft\\data\\gui\\dist\\hbui\\` (plus embedded Shadow DOM CSS
inside `gameplay-solid-*.js`) AND validates `offline/harness/cohtml_compat.css`:

  1. All `coh-*` properties, filter functions, and HTML attributes (`coh-font-sdf`,
     `coh-simple-opacity`, `coh-color-matrix`, `[cohinline]`, CSSOM `*PX`).
  2. All custom tags (`fast-*`, `mc-*`), the official `div{...}` reset across
     bundles (and its absence in `gameplay-solid-*.css`), and Cohtml UA defaults
     missing in Chromium (`box-sizing: border-box`, `flex-shrink: 0`,
     `border-style: solid; border-width: 0`).
  3. Dynamic theme CSS generator (`Hl / yL / Cl` & equivalents in `index`,
     `gameplay`, `gameplay-react`, `editor-menu`, `editor-project`) — extracts
     every `bevel` and `specular` rule, resolves palette constants, separates
     safe `<Fm>` overlay children from same-node `opaque background + 0.2rem
     semi-transparent bevel` elements where Renoir centerline compositing
     diverges from Chromium `border-box`.
  4. Native browser control leaks (`<input type="number">` spin buttons,
     `<input>/<textarea>/<button>/<select>` font inheritance, `<textarea>`
     resize gripper, focus outlines, native OS scrollbars).
  5. Gameplay-specific quirks (`Trade.Offer` inline icon positioning, DDUI
     `data-driven-style.css` 41-token isolation, `border-image` vs `border-style`).
  6. Static verification of `offline/harness/cohtml_compat.css` coverage & safety.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

DEFAULT_HBUI_ROOT = Path(r"D:\Program\Minecraft\data\gui\dist\hbui")
OFFLINE_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_COMPAT_CSS = OFFLINE_ROOT / "harness" / "cohtml_compat.css"


def parse_css_rules(css_text: str) -> list[tuple[str, str]]:
    """Extract (selector, declaration_block) tuples from minified or formatted CSS."""
    clean = re.sub(r"/\*.*?\*/", "", css_text, flags=re.S)
    rules: list[tuple[str, str]] = []
    for m in re.finditer(r"([^{};@]+)\{([^{}]+)\}", clean):
        sel = m.group(1).strip()
        body = m.group(2).strip()
        if sel and body:
            rules.append((sel, body))
    return rules


def parse_declarations(body: str) -> dict[str, str]:
    decls: dict[str, str] = {}
    for item in body.split(";"):
        item = item.strip()
        if ":" not in item:
            continue
        prop, val = item.split(":", 1)
        decls[prop.strip().lower()] = val.strip()
    return decls


def extract_balanced(text: str, start: int, open_ch: str = "{", close_ch: str = "}") -> str:
    depth = 0
    in_str: str | None = None
    esc = False
    for i in range(start, min(len(text), start + 80000)):
        c = text[i]
        if in_str:
            if esc:
                esc = False
            elif c == "\\":
                esc = True
            elif c == in_str:
                in_str = None
            continue
        if c in ("'", '"', "`"):
            in_str = c
            continue
        if c == open_ch:
            depth += 1
        elif c == close_ch:
            depth -= 1
            if depth == 0:
                return text[start : i + 1]
    return text[start : start + 4000]


def extract_solid_shadow_css(solid_js: str) -> list[dict[str, Any]]:
    """Extract webpack css-loader Shadow DOM CSS strings from gameplay-solid-*.js."""
    modules: list[dict[str, Any]] = []
    for idx, m in enumerate(re.finditer(r'\.push\(\[e\.id,("(?:[^"\\]|\\.)*")', solid_js), 1):
        try:
            css_str = json.loads(m.group(1))
        except Exception:
            css_str = m.group(1)
        modules.append({"index": idx, "offset": m.start(), "css": css_str})
    return modules


def audit_coh_extensions(css_files: list[Path], js_files: list[Path]) -> dict[str, Any]:
    """Catalog all coh-* CSS properties, filter functions, HTML attributes, and *PX CSSOM props."""
    css_props: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for f in css_files:
        txt = f.read_text(encoding="utf-8", errors="replace")
        for sel, body in parse_css_rules(txt):
            for prop, val in parse_declarations(body).items():
                if prop.startswith("coh-") or prop.startswith("-coh-") or "coh-" in val.lower():
                    css_props[prop].append({"file": f.name, "selector": sel[:90], "value": val})

    js_coh_filters: list[dict[str, Any]] = []
    js_cohinline: dict[str, int] = {}
    js_cohtml_px_props: dict[str, list[str]] = {}
    px_re = re.compile(r"\b(?:top|right|bottom|left|width|height|minWidth|minHeight|maxWidth|maxHeight|fontSize)PX\b")

    for f in js_files:
        txt = f.read_text(encoding="utf-8", errors="replace")
        for m in re.finditer(r"coh-[a-z-]+\([^)]*\)", txt):
            js_coh_filters.append({
                "file": f.name,
                "offset": m.start(),
                "expression": m.group(0)[:120],
            })
        ci_cnt = len(re.findall(r'setAttribute\(["\']cohinline["\']', txt))
        if ci_cnt:
            js_cohinline[f.name] = ci_cnt
        px_hits = sorted(set(px_re.findall(txt)))
        if px_hits:
            js_cohtml_px_props[f.name] = px_hits

    return {
        "css_coh_properties": {
            prop: {
                "count": len(items),
                "files": sorted({it["file"] for it in items}),
                "values": sorted({it["value"] for it in items}),
                "chromium_action": (
                    "Ignored harmlessly in @font-face; Chromium uses Skia/DirectWrite instead of Cohtml SDF (residual glyph-hinting delta)."
                    if prop == "coh-font-sdf"
                    else "No-op needed: tells Cohtml to use standard CSS group opacity, which Chromium already uses by default."
                    if prop == "coh-simple-opacity"
                    else "Review manually."
                ),
            }
            for prop, items in sorted(css_props.items())
        },
        "js_coh_filter_functions": js_coh_filters,
        "js_cohinline_setAttribute_counts": js_cohinline,
        "js_cohtml_px_style_properties": js_cohtml_px_props,
    }


def audit_tags_and_ua_defaults(css_files: list[Path], js_files: list[Path]) -> dict[str, Any]:
    """Verify exact div{...} reset, box-sizing/flex-shrink usage, custom fast-*/mc-* tags."""
    div_resets: dict[str, str | None] = {}
    body_resets: dict[str, str | None] = {}
    box_sizing_counts: dict[str, int] = {}
    flex_shrink_counts: dict[str, dict[str, int]] = {}
    border_image_summary: dict[str, dict[str, int]] = {}

    for f in css_files:
        txt = f.read_text(encoding="utf-8", errors="replace")
        div_resets[f.name] = None
        body_resets[f.name] = None
        box_sizing_counts[f.name] = len(re.findall(r"box-sizing\s*:", txt))
        fs_cnt = Counter(re.findall(r"flex-shrink\s*:\s*([^;}\s]+)", txt))
        if fs_cnt:
            flex_shrink_counts[f.name] = dict(fs_cnt)

        bi_total = 0
        bi_with_bs = 0
        bi_len_width = 0
        bi_num_width = 0

        for sel, body in parse_css_rules(txt):
            if sel == "div":
                div_resets[f.name] = body
            elif sel == "body":
                body_resets[f.name] = body
            decls = parse_declarations(body)
            src = decls.get("border-image-source") or decls.get("border-image")
            if src and src != "none":
                bi_total += 1
                has_bs = "border-style" in decls or any(
                    k in decls and "solid" in decls[k]
                    for k in ("border", "border-top", "border-right", "border-bottom", "border-left")
                )
                if has_bs:
                    bi_with_bs += 1
                biw = decls.get("border-image-width", "")
                if "rem" in biw or "px" in biw or "var(" in biw:
                    bi_len_width += 1
                elif biw:
                    bi_num_width += 1

        if bi_total:
            border_image_summary[f.name] = {
                "total_non_none": bi_total,
                "with_explicit_border_style": bi_with_bs,
                "without_explicit_border_style": bi_total - bi_with_bs,
                "using_length_or_var_width": bi_len_width,
                "using_number_width": bi_num_width,
            }

    # Scan JS custom tags + reconciler map + SolidJS Shadow DOM CSS modules
    reconciler_fast_map: dict[str, str] = {}
    fast_tag_usage: dict[str, dict[str, int]] = {}
    mc_custom_elements: list[str] = []
    solid_shadow_border_image_count = 0
    solid_shadow_host_positions: dict[str, list[str]] = {}

    for f in js_files:
        txt = f.read_text(encoding="utf-8", errors="replace")
        fast_hits = Counter(re.findall(r'createElement\(["\'](fast-[a-z-]+)["\']', txt))
        if fast_hits:
            fast_tag_usage[f.name] = dict(fast_hits.most_common())
        if not reconciler_fast_map:
            m = re.search(r'\{\s*"fast-a"\s*:\s*"a"[^}]+\}', txt)
            if m:
                for kv in re.finditer(r'["\']?(fast-[a-z-]+)["\']?\s*:\s*"([a-z]+)"', m.group(0)):
                    reconciler_fast_map[kv.group(1)] = kv.group(2)
        if f.name.startswith("gameplay-solid-"):
            # Custom elements registered via solid-element
            mc_custom_elements = sorted(
                set(re.findall(r'\b(mc-(?:panel|layout|container|inventory|recipebook|loom|paperdoll|label|scrollable|virtual-container|focus-grid|input-legend|primitive)[a-z-]*)\b', txt))
            )
            for mod in extract_solid_shadow_css(txt):
                for sel, body in parse_css_rules(mod["css"]):
                    decls = parse_declarations(body)
                    if "border-image-source" in decls and decls["border-image-source"] != "none":
                        solid_shadow_border_image_count += 1
                    if sel.startswith(":host") and "position" in decls:
                        solid_shadow_host_positions.setdefault(sel, []).append(decls["position"])

    return {
        "div_reset_per_css": div_resets,
        "body_reset_per_css": body_resets,
        "box_sizing_occurrences_per_css": box_sizing_counts,
        "total_box_sizing_in_official_css": sum(box_sizing_counts.values()),
        "flex_shrink_occurrences_per_css": flex_shrink_counts,
        "border_image_per_css": border_image_summary,
        "reconciler_fast_tag_map": reconciler_fast_map,
        "fast_tag_createElement_counts": fast_tag_usage,
        "gameplay_solid_mc_elements": mc_custom_elements,
        "gameplay_solid_shadow_border_image_rules": solid_shadow_border_image_count,
        "gameplay_solid_shadow_host_positions": solid_shadow_host_positions,
    }


def _resolve_color_constants(js_text: str, around_pos: int) -> dict[str, str]:
    """Parse minified color string constants (`const OA="#a0e081",...`) preceding `vanilla` theme."""
    pre = js_text[max(0, around_pos - 4500) : around_pos]
    consts: dict[str, str] = {}
    for m in re.finditer(r'\b([A-Za-z_$][A-Za-z0-9_$]{0,2})="(#[0-9a-fA-F]{3,8}|rgba?\([^"]+\))"', pre):
        consts[m.group(1)] = m.group(2)
    return consts


def _parse_js_color_expr(expr: str, consts: dict[str, str]) -> str:
    expr = expr.strip()
    if (expr.startswith('"') and expr.endswith('"')) or (expr.startswith("'") and expr.endswith("'")):
        return expr[1:-1]
    return consts.get(expr, expr)


def audit_dynamic_themes_and_bevels(css_files: list[Path], js_files: list[Path]) -> dict[str, Any]:
    """Analyze Hl/yL/Cl dynamic theme generators and catalog EVERY bevel/specular rule & DOM site."""
    generator_bundles: list[str] = []
    themes_parsed: dict[str, dict[str, Any]] = {}

    index_js_path = next((f for f in js_files if f.name.startswith("index-")), None)
    index_css_path = next((f for f in css_files if f.name.startswith("index-")), None)
    editor_proj_css_path = next((f for f in css_files if f.name.startswith("editor-project-")), None)

    for f in js_files:
        txt = f.read_text(encoding="utf-8", errors="replace")
        if 'case"specular":case"bevel":' in txt:
            generator_bundles.append(f.name)

    # Extract canonical theme definitions from index-*.js (shared with gameplay / editor-menu / editor-project)
    if index_js_path is not None:
        idx_js = index_js_path.read_text(encoding="utf-8", errors="replace")
        vanilla_pos = idx_js.find('Hl({id:"vanilla"')
        consts = _resolve_color_constants(idx_js, vanilla_pos) if vanilla_pos != -1 else {}

        for m in re.finditer(r'Hl\(\{id:"([^"]+)"', idx_js):
            tid = m.group(1)
            if tid == "example":
                continue
            obj = extract_balanced(idx_js, m.start() + 3, "{", "}")
            color_pos = obj.find("color:{")
            if color_pos == -1:
                continue
            color_obj = extract_balanced(obj, color_pos + 6, "{", "}")

            # Parse each top-level role inside color:{...}
            roles_info: dict[str, Any] = {}
            pos = 1
            while pos < len(color_obj) - 1:
                rm = re.match(r",?([A-Za-z0-9_]+):\{", color_obj[pos:])
                if not rm:
                    pos += 1
                    continue
                role_name = rm.group(1)
                r_start = pos + rm.end() - 1
                r_body = extract_balanced(color_obj, r_start, "{", "}")
                pos = r_start + len(r_body)

                entry: dict[str, Any] = {}
                for kind in ("background", "bevel", "specular"):
                    km = re.search(r"\b" + kind + r":\{", r_body)
                    if not km:
                        continue
                    k_body = extract_balanced(r_body, km.end() - 1, "{", "}")
                    if kind == "background":
                        states: dict[str, str] = {}
                        for sm in re.finditer(r'([a-zA-Z]+):("[^"]+"|[A-Za-z0-9_$]+)', k_body):
                            states[sm.group(1)] = _parse_js_color_expr(sm.group(2), consts)
                        entry["background"] = states
                    else:
                        states_bs: dict[str, dict[str, str]] = {}
                        for sm in re.finditer(
                            r'([a-zA-Z]+):\{top:("[^"]+"|[A-Za-z0-9_$]+),bottom:("[^"]+"|[A-Za-z0-9_$]+)\}',
                            k_body,
                        ):
                            states_bs[sm.group(1)] = {
                                "top": _parse_js_color_expr(sm.group(2), consts),
                                "bottom": _parse_js_color_expr(sm.group(3), consts),
                            }
                        entry[kind] = states_bs
                if "bevel" in entry or "specular" in entry:
                    roles_info[role_name] = entry

            # Simulate Hl() neutral inheritance for bevel/specular across roles that omit them
            neutral_bevel = roles_info.get("neutral", {}).get("bevel")
            neutral_specular = roles_info.get("neutral", {}).get("specular")
            themes_parsed[tid] = {
                "explicit_bevel_specular_roles": roles_info,
                "inherits_neutral_bevel": bool(neutral_bevel),
                "inherits_neutral_specular": bool(neutral_specular),
            }

    # Scan EVERY direct `.bevel.` / `.specular.` usage across all JS bundles + static rgba borders in CSS
    direct_js_sites: list[dict[str, Any]] = []
    overlay_fm_sites_count: dict[str, int] = {}
    for f in js_files:
        txt = f.read_text(encoding="utf-8", errors="replace")
        fm_cnt = len(re.findall(r'effect:["\'](?:bevel|specular)["\']', txt))
        if fm_cnt:
            overlay_fm_sites_count[f.name] = fm_cnt
        for m in re.finditer(r"([A-Za-z0-9_$]+)\.(bevel|specular)\.(base|interactive|select|hover|press)", txt):
            ctx = txt[max(0, m.start() - 180) : min(len(txt), m.end() + 260)]
            has_same_node_bg = bool(re.search(r"\.background\.(base|interactive|select)", ctx))
            hashes = sorted(set(re.findall(r"\b[a-f0-9]{20}\b", ctx)))
            direct_js_sites.append({
                "file": f.name,
                "offset": m.start(),
                "token": m.group(0),
                "has_same_node_background_in_context": has_same_node_bg,
                "nearby_css_hashes": hashes[:8],
            })

    # Static semi-transparent border + opaque background combos in CSS
    static_semitrans_bg_combos: list[dict[str, Any]] = []
    if editor_proj_css_path is not None:
        ep_txt = editor_proj_css_path.read_text(encoding="utf-8", errors="replace")
        # Map class -> merged declarations
        cls_decls: dict[str, dict[str, str]] = defaultdict(dict)
        for sel, body in parse_css_rules(ep_txt):
            decls = parse_declarations(body)
            for part in sel.split(","):
                p = part.strip()
                if re.fullmatch(r"\.[a-f0-9]{20}", p):
                    cls_decls[p].update(decls)
        for cls, decls in sorted(cls_decls.items()):
            has_bg = "background-color" in decls and decls["background-color"] not in ("transparent", "none")
            has_rgba_b = any(
                "rgba(" in v and ",1)" not in v.replace(" ", "")
                for k, v in decls.items()
                if "border" in k and "color" in k
            )
            if has_bg and has_rgba_b:
                static_semitrans_bg_combos.append({
                    "file": editor_proj_css_path.name,
                    "selector": cls,
                    "background": decls.get("background-color"),
                    "border_top": f"{decls.get('border-top-width', '')} {decls.get('border-top-color', '')}".strip(),
                    "border_bottom": f"{decls.get('border-bottom-width', '')} {decls.get('border-bottom-color', '')}".strip(),
                })

    # Verified catalog of all 5 divergent same-node Renoir centerline cases
    verified_divergent_targets = [
        {
            "component": "SideMenu.ListItem (selected & hovered)",
            "entries": ["index.html", "editor-menu.html"],
            "selectors": [".a9a2aa9391ba4148dad6", ".aed28ff95c5f041a25dd"],
            "themes_roles": ["vanilla-neutral80", "vanilla-neutralAlpha60", "realms-neutral80"],
            "bevel_edges": "top+bottom 0.2rem",
            "background_colors": {"selected/hovered": "#48494a", "pressed": "#242425"},
            "centerline_css_geometry": "background-position: center; background-size: 100% calc(100% - 0.2rem)",
        },
        {
            "component": "ServerForm action footer (Kce / TD)",
            "entries": ["index.html", "editor-menu.html"],
            "selectors": [".b632b0969f9ddc017b4b.eaa54b2e246f7b68995f"],
            "themes_roles": ["vanilla-neutral", "realms-neutral"],
            "bevel_edges": "top+bottom 0.2rem",
            "background_colors": {"default": "#48494a"},
            "centerline_css_geometry": "background-position: center; background-size: 100% calc(100% - 0.2rem)",
        },
        {
            "component": "ScreenshotShowcase pagination bar",
            "entries": ["index.html"],
            "selectors": [".a6d8659604d29bf723cd"],
            "themes_roles": ["vanilla-neutral80", "realms-neutral80"],
            "bevel_edges": "top-only 0.2rem",
            "background_colors": {"default": "#313233"},
            "centerline_css_geometry": "background-position: bottom; background-size: 100% calc(100% - 0.1rem)",
        },
        {
            "component": "RealmsFeedModeration footer cells (IIe)",
            "entries": ["index.html"],
            "selectors": [".abd147bf39cba2712e40"],
            "themes_roles": ["vanilla-neutral", "realms-neutral"],
            "bevel_edges": "all 4 sides 0.2rem",
            "background_colors": {"default": "#48494a"},
            "centerline_css_geometry": "background-position: center; background-size: calc(100% - 0.2rem) calc(100% - 0.2rem)",
        },
        {
            "component": "EditorProject pane/inspector header bar",
            "entries": ["editor-project.html"],
            "selectors": [".ac10f6d2ad1c253895ec"],
            "themes_roles": ["static var(--titleBarBackground)"],
            "bevel_edges": "top+bottom 0.2rem",
            "background_colors": {"default": "var(--titleBarBackground)"},
            "centerline_css_geometry": "background-position: center; background-size: 100% calc(100% - 0.2rem)",
        },
    ]

    return {
        "theme_generator_present_in": generator_bundles,
        "themes_with_bevel_or_specular": {k: v for k, v in themes_parsed.items() if v["explicit_bevel_specular_roles"]},
        "safe_separate_overlay_fm_counts": overlay_fm_sites_count,
        "direct_bevel_specular_js_sites_count": len(direct_js_sites),
        "direct_bevel_specular_js_sites": direct_js_sites,
        "static_semitransparent_border_with_bg": static_semitrans_bg_combos,
        "verified_renoir_centerline_targets": verified_divergent_targets,
    }


def audit_native_controls_and_gameplay(css_files: list[Path], js_files: list[Path]) -> dict[str, Any]:
    """Audit native browser control leaks, scrollbars, Trade.Offer, and DDUI styling."""
    overflow_scroll_rules: dict[str, list[str]] = {}
    has_scrollbar_none_in_css: dict[str, bool] = {}
    has_textarea_resize_none: dict[str, bool] = {}
    has_spin_button_reset: dict[str, bool] = {}
    trade_offer_present_in: list[str] = []
    ddui_style_refs: list[str] = []

    for f in css_files:
        txt = f.read_text(encoding="utf-8", errors="replace")
        has_scrollbar_none_in_css[f.name] = "scrollbar-width" in txt or "-webkit-scrollbar" in txt
        has_textarea_resize_none[f.name] = "resize:none" in txt.replace(" ", "")
        has_spin_button_reset[f.name] = "inner-spin-button" in txt
        ov_rules = [
            f"{sel} {{ {body} }}"
            for sel, body in parse_css_rules(txt)
            if re.search(r"overflow(?:-[xy])?\s*:\s*(?:auto|scroll)", body)
        ]
        if ov_rules:
            overflow_scroll_rules[f.name] = ov_rules
        if ".a3b49c773d5f4f7f1f29" in txt and ".e96d2bbd1477d4e72350" in txt:
            trade_offer_present_in.append(f.name)

    for f in js_files:
        txt = f.read_text(encoding="utf-8", errors="replace")
        if "data-driven-style.css" in txt:
            ddui_style_refs.append(f.name)

    return {
        "overflow_scroll_or_auto_rules": overflow_scroll_rules,
        "official_css_hides_native_scrollbars": any(has_scrollbar_none_in_css.values()),
        "official_css_disables_textarea_resize": any(has_textarea_resize_none.values()),
        "official_css_hides_number_spin_buttons": any(has_spin_button_reset.values()),
        "trade_offer_overlap_present_in_css": trade_offer_present_in,
        "ddui_data_driven_style_refs_in_js": ddui_style_refs,
    }


def verify_compat_css(compat_css_path: Path) -> dict[str, Any]:
    """Validate `offline/harness/cohtml_compat.css` coverage and non-destructive safety invariants."""
    if not compat_css_path.is_file():
        return {"exists": False, "passed": False, "errors": [f"Missing {compat_css_path}"]}

    txt = compat_css_path.read_text(encoding="utf-8", errors="replace")
    clean = re.sub(r"/\*.*?\*/", "", txt, flags=re.S)
    errors: list[str] = []
    checks: dict[str, bool] = {}

    required_tokens = {
        "entry_index_scope": '[data-ore-entry="index.html"]',
        "entry_gameplay_scope": '[data-ore-entry="gameplay.html"]',
        "entry_gameplay_react_scope": '[data-ore-entry="gameplay-react.html"]',
        "entry_gameplay_solid_scope": '[data-ore-entry="gameplay-solid.html"]',
        "entry_editor_menu_scope": '[data-ore-entry="editor-menu.html"]',
        "entry_editor_project_scope": '[data-ore-entry="editor-project.html"]',
        "universal_border_box": "box-sizing: border-box",
        "div_fast_div_reset": ":where(div, fast-div)",
        "fast_text_span_reset": ":where(fast-text, fast-span)",
        "fast_img_reset": ":where(img, fast-img)",
        "mc_panel_reset": ":where(mc-panel)",
        "mc_layout_reset": ":where(mc-layout)",
        "cohinline_support": "div[cohinline]",
        "native_font_inherit": ":where(input, textarea, button, select)",
        "textarea_resize_none": "resize: none",
        "number_spin_hidden": "::-webkit-inner-spin-button",
        "scrollbar_width_none": "scrollbar-width: none !important",
        "webkit_scrollbar_hidden": "*::-webkit-scrollbar",
        "renoir_sidemenu_neutral80": ".a9a2aa9391ba4148dad6.vanilla-neutral80-background-select",
        "renoir_sidemenu_neutralAlpha60": ".a9a2aa9391ba4148dad6.vanilla-neutralAlpha60-background-select",
        "renoir_sidemenu_realms": ".a9a2aa9391ba4148dad6.realms-neutral80-background-select",
        "renoir_server_form_footer": ".b632b0969f9ddc017b4b.eaa54b2e246f7b68995f",
        "renoir_screenshot_pagination": ".a6d8659604d29bf723cd.vanilla-neutral80-background",
        "renoir_moderation_footer": ".abd147bf39cba2712e40.vanilla-neutral-background",
        "renoir_editor_pane_bar": ".ac10f6d2ad1c253895ec",
        "gameplay_trade_offer": ".a3b49c773d5f4f7f1f29 .e96d2bbd1477d4e72350:not(.e6f8da07baecace64c9b)",
        "ddui_fallback_tokens": ".ddui-style-id-minecraft_default",
    }

    for key, needle in required_tokens.items():
        ok = needle in clean
        checks[key] = ok
        if not ok:
            errors.append(f"Missing required rule/token '{key}': {needle}")

    # Safety invariants (must NOT exist!)
    # 1. No global `* { flex-shrink: 0 }` (would break Shadow DOM :host flex-shrink: 1 on mc-scrollable)
    for sel, body in parse_css_rules(clean):
        if re.search(r"(^|,)\s*(?::where\(\s*)?\*\s*(?:\)|,|$)", sel) and "flex-shrink" in body:
            errors.append(f"UNSAFE: wildcard rule sets flex-shrink: {sel}")
        # 2. No `position: relative` on defined `mc-layout` (would beat Shadow DOM `:host { position: fixed }`)
        if "mc-layout" in sel and ":not(:defined)" not in sel and "position:" in body.replace(" ", ""):
            errors.append(f"UNSAFE: outer rule sets position on defined mc-layout: {sel}")
        # 3. No broad wildcard bevel/specular override that could clobber buttons/border-image
        if re.search(r'\[class\*=["\'](?:bevel|specular)["\']', sel):
            errors.append(f"UNSAFE: broad attribute selector on bevel/specular: {sel}")
        # 4. DDUI fallback must NOT target bare `.gameplay`
        if "--panelBorderImageSource" in body and re.search(r"(^|,|\s)\.gameplay\s*(,|\{|$)", sel):
            errors.append(f"UNSAFE: DDUI token leaks onto bare .gameplay: {sel}")
        # 5. Balanced braces sanity checked below

    if clean.count("{") != clean.count("}"):
        errors.append(f"Unbalanced braces: {{={clean.count('{')} vs }}={clean.count('}')}")

    return {
        "exists": True,
        "path": str(compat_css_path),
        "bytes": compat_css_path.stat().st_size,
        "rules_count": len(parse_css_rules(clean)),
        "checks": checks,
        "errors": errors,
        "passed": len(errors) == 0,
    }


def run_audit(hbui_root: Path, compat_css_path: Path) -> dict[str, Any]:
    css_files = sorted(hbui_root.glob("*.css"))
    js_files = sorted(hbui_root.glob("*.js"))
    if not css_files or not js_files:
        raise FileNotFoundError(f"No hbui *.css / *.js bundles found in {hbui_root}")

    report: dict[str, Any] = {
        "hbui_root": str(hbui_root),
        "scanned_css_bundles": [f.name for f in css_files],
        "scanned_js_bundles": [f.name for f in js_files],
        "coh_extensions": audit_coh_extensions(css_files, js_files),
        "tags_and_ua_defaults": audit_tags_and_ua_defaults(css_files, js_files),
        "dynamic_themes_and_bevels": audit_dynamic_themes_and_bevels(css_files, js_files),
        "native_controls_and_gameplay": audit_native_controls_and_gameplay(css_files, js_files),
        "compat_css_verification": verify_compat_css(compat_css_path),
        "residual_engine_limits": [
            {
                "id": "sdf_glyph_hinting",
                "summary": "Cohtml uses Signed Distance Field (SDF) text rendering for Minecraft Ten/Seven/Five v2 and Noto Sans (disabled via `coh-font-sdf: off` on Pixel Perfect/Five v3/Emoji), whereas Chromium uses Skia/DirectWrite rasterization & subpixel hinting.",
                "css_solvable": False,
            },
            {
                "id": "coh_color_matrix_filter",
                "summary": "Legacy JSON-UI resource-pack `$border_color` tint overrides in `gameplay-*.js` / `gameplay-react-*.js` emit `filter: coh-color-matrix(r,0,0,0,0, 0,g,0,0,0, 0,0,b,0,0, 0,0,0,1,0)`. Chromium drops unknown CSS filter functions; requires an inline SVG `<feColorMatrix>` JS shim if resource-pack button tint overrides are active.",
                "css_solvable": False,
            },
            {
                "id": "shadow_dom_scrollbar_isolation",
                "summary": "Document-level CSS cannot pierce ShadowRoot boundaries in `gameplay-solid.html`; Shadow DOM scrollbar suppression must remain in `cohtml_mock_engine.js` `attachShadow` hook.",
                "css_solvable": False,
            },
            {
                "id": "cohtml_cssom_px_shorthands",
                "summary": "Official scrollbars and editor selection overlays write Cohtml CSSOM shorthands (`topPX`, `heightPX`, `bottomPX`, `widthPX`, `leftPX`, `rightPX`); handled in JS by `cohtml_mock_engine.js`.",
                "css_solvable": False,
            },
            {
                "id": "solid_slot_layout_model",
                "summary": "Cohtml Gameface lays out `<slot>` as a real flex box rather than `display: contents`; Mojang already declares explicit `slot { display: flex; ... }` in SolidJS Shadow DOM CSS, so Chromium matches layout parity.",
                "css_solvable": True,
            },
        ],
    }
    return report


def print_human_summary(report: dict[str, Any]) -> None:
    print("=== Cohtml -> Chromium Compatibility Audit ===")
    print(f"HBUI Root : {report['hbui_root']}")
    print(f"CSS Files : {len(report['scanned_css_bundles'])} ({', '.join(report['scanned_css_bundles'])})")
    print(f"JS Files  : {len(report['scanned_js_bundles'])} ({', '.join(report['scanned_js_bundles'])})")

    coh = report["coh_extensions"]
    print("\n[1] Cohtml-Specific CSS/DOM Extensions:")
    for prop, info in coh["css_coh_properties"].items():
        print(f"  - {prop}: {info['count']}x across {len(info['files'])} files, values={info['values']} -> {info['chromium_action']}")
    print(f"  - JS filter coh-color-matrix(): {len(coh['js_coh_filter_functions'])} sites")
    print(f"  - JS setAttribute('cohinline'): {coh['js_cohinline_setAttribute_counts']}")
    print(f"  - JS *PX CSSOM properties: {coh['js_cohtml_px_style_properties']}")

    ua = report["tags_and_ua_defaults"]
    print("\n[2] Custom Tags & UA Defaults:")
    print(f"  - Official CSS `box-sizing` occurrences: {ua['total_box_sizing_in_official_css']} (Cohtml defaults to border-box everywhere)")
    print(f"  - Official CSS files WITH `div{{...}}` reset: {[k for k, v in ua['div_reset_per_css'].items() if v]}")
    print(f"  - Official CSS files WITHOUT `div{{...}}` reset: {[k for k, v in ua['div_reset_per_css'].items() if not v]}")
    print(f"  - Reconciler fast-* map: {ua['reconciler_fast_tag_map']}")
    print(f"  - SolidJS mc-* custom elements ({len(ua['gameplay_solid_mc_elements'])}): {', '.join(ua['gameplay_solid_mc_elements'][:10])} ...")
    print(f"  - SolidJS Shadow DOM border-image rules: {ua['gameplay_solid_shadow_border_image_rules']}")

    th = report["dynamic_themes_and_bevels"]
    print("\n[3] Dynamic Theme Generator (Hl / yL / Cl) & Renoir Bevel Centerline:")
    print(f"  - Theme generator bundles: {th['theme_generator_present_in']}")
    print(f"  - Theme IDs with explicit bevel/specular: {list(th['themes_with_bevel_or_specular'].keys())}")
    print(f"  - Safe separate-node <Fm> overlays: {th['safe_separate_overlay_fm_counts']}")
    print(f"  - Direct JS .bevel/.specular sites: {th['direct_bevel_specular_js_sites_count']}")
    print(f"  - Static CSS opaque-bg + rgba-border combos: {len(th['static_semitransparent_border_with_bg'])}")
    print(f"  - Verified Renoir centerline targets ({len(th['verified_renoir_centerline_targets'])}):")
    for t in th["verified_renoir_centerline_targets"]:
        print(f"      * {t['component']} [{', '.join(t['entries'])}] {t['selectors']} ({t['bevel_edges']})")

    nc = report["native_controls_and_gameplay"]
    print("\n[4] Native Controls & Gameplay Quirks:")
    print(f"  - Official CSS hides scrollbars: {nc['official_css_hides_native_scrollbars']} (overflow scroll/auto in {len(nc['overflow_scroll_or_auto_rules'])} files)")
    print(f"  - Official CSS disables textarea resize: {nc['official_css_disables_textarea_resize']}")
    print(f"  - Official CSS hides number spin buttons: {nc['official_css_hides_number_spin_buttons']}")
    print(f"  - Trade.Offer inline-icon overlap CSS present in: {nc['trade_offer_overlap_present_in_css']}")
    print(f"  - DDUI data-driven-style.css refs in JS: {nc['ddui_data_driven_style_refs_in_js']}")

    ver = report["compat_css_verification"]
    print("\n[5] cohtml_compat.css Verification:")
    print(f"  - Path  : {ver.get('path')}")
    print(f"  - Status: {'PASS' if ver.get('passed') else 'FAIL'} ({ver.get('rules_count', 0)} rules, {ver.get('bytes', 0)} bytes)")
    if ver.get("errors"):
        for err in ver["errors"]:
            print(f"  - ERROR : {err}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Audit Cohtml -> Chromium CSS/DOM compatibility across official hbui bundles.")
    parser.add_argument("--hbui-root", type=Path, default=DEFAULT_HBUI_ROOT)
    parser.add_argument("--compat-css", type=Path, default=DEFAULT_COMPAT_CSS)
    parser.add_argument("--out", type=Path, default=None, help="Optional path to write full JSON report.")
    parser.add_argument("--json", action="store_true", help="Print full JSON report to stdout.")
    args = parser.parse_args()

    report = run_audit(args.hbui_root, args.compat_css)
    if args.out is not None:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")

    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print_human_summary(report)
        if args.out is not None:
            print(f"\nFull JSON report written to: {args.out}")

    return 0 if report["compat_css_verification"]["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
