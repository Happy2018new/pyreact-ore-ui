# -*- coding: utf-8 -*-
"""Deterministically generate strictly Python 2.7 `oreui/tokens/colors.py` and `oreui/tokens/icons.py`
directly from Bedrock 1.26.71 verified generated TS token tables and `ore_assets_catalog.py`.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from typing import Any, Dict

REPO_ROOT = Path(__file__).resolve().parents[1]
OFFLINE_GEN = REPO_ROOT / "offline" / "src" / "generated"
TOKENS_DIR = REPO_ROOT / "oreui" / "tokens"


def extract_ts_json_const(ts_text: str, const_name: str) -> Any:
    """Extract a JSON-compatible object/array assigned to `export const <const_name>... = <JSON>`."""
    m = re.search(rf"export\s+const\s+{re.escape(const_name)}\b[^=]*=\s*", ts_text)
    if not m:
        raise ValueError(f"Constant {const_name} not found")
    start = m.end()
    # Find matching balanced brace/bracket
    opener = ts_text[start]
    if opener not in ("{", "["):
        raise ValueError(f"Unexpected token {opener!r} for {const_name}")
    closer = "}" if opener == "{" else "]"
    depth = 0
    in_str = False
    esc = False
    end = start
    for i in range(start, len(ts_text)):
        ch = ts_text[i]
        if in_str:
            if esc:
                esc = False
            elif ch == "\\":
                esc = True
            elif ch == '"':
                in_str = False
            continue
        if ch == '"':
            in_str = True
        elif ch == opener:
            depth += 1
        elif ch == closer:
            depth -= 1
            if depth == 0:
                end = i + 1
                break
    raw = ts_text[start:end]
    # Remove trailing commas before } or ] if any
    raw = re.sub(r",\s*([}\]])", r"\1", raw)
    return json.loads(raw)


def hex_or_rgba_to_tuple(css_val: str):
    """Convert `#rrggbb`, `#rrggbbaa`, `rgb(...)`, `rgba(...)` -> `(r, g, b, a)` floats 0..1."""
    s = str(css_val or "").strip()
    if s == "transparent":
        return (0.0, 0.0, 0.0, 0.0)
    if s.startswith("#"):
        h = s[1:]
        if len(h) == 3:
            h = "".join(c * 2 for c in h)
        if len(h) == 6:
            return (
                round(int(h[0:2], 16) / 255.0, 4),
                round(int(h[2:4], 16) / 255.0, 4),
                round(int(h[4:6], 16) / 255.0, 4),
                1.0,
            )
        if len(h) == 8:
            return (
                round(int(h[0:2], 16) / 255.0, 4),
                round(int(h[2:4], 16) / 255.0, 4),
                round(int(h[4:6], 16) / 255.0, 4),
                round(int(h[6:8], 16) / 255.0, 4),
            )
    m = re.match(r"rgba?\(\s*([0-9.]+)\s*,\s*([0-9.]+)\s*,\s*([0-9.]+)(?:\s*,\s*([0-9.]+))?\s*\)", s)
    if m:
        r, g, b = float(m.group(1)) / 255.0, float(m.group(2)) / 255.0, float(m.group(3)) / 255.0
        a = float(m.group(4)) if m.group(4) is not None else 1.0
        return (round(r, 4), round(g, 4), round(b, 4), round(a, 4))
    return None


def convert_color_tree(obj: Any) -> Any:
    if isinstance(obj, str):
        t = hex_or_rgba_to_tuple(obj)
        return t if t is not None else obj
    if isinstance(obj, dict):
        return {k: convert_color_tree(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [convert_color_tree(v) for v in obj]
    return obj


def py27_repr(obj: Any) -> str:
    if obj is None or isinstance(obj, (bool, int, float)):
        return repr(obj)
    if isinstance(obj, str):
        return repr(obj.encode("ascii", "backslashreplace").decode("ascii"))
    if isinstance(obj, tuple):
        if len(obj) == 1:
            return "(" + py27_repr(obj[0]) + ",)"
        return "(" + ", ".join(py27_repr(x) for x in obj) + ")"
    if isinstance(obj, list):
        return "[" + ", ".join(py27_repr(x) for x in obj) + "]"
    if isinstance(obj, dict):
        items = ", ".join(f"{py27_repr(k)}: {py27_repr(v)}" for k, v in obj.items())
        return "{" + items + "}"
    raise TypeError(type(obj))


def resolve_url_to_modsdk(url: str, aliases: Dict[str, str], textures: Dict[str, Any]) -> str:
    if not url:
        return ""
    clean = str(url).split("?")[0].split("#")[0]
    fname = Path(clean).name
    cid = aliases.get(fname)
    if cid and cid in textures:
        return textures[cid][0]
    # Try matching pack://textures/editor/...
    if "/pack/" in clean:
        rel = clean.split("/pack/", 1)[1]
        if rel.startswith("textures/editor/"):
            stem = Path(rel).stem.lower()
            for k, v in textures.items():
                if k.startswith("editor/") and k.endswith("/" + stem):
                    return v[0]
    return ""


def check_py27_module(source: str, filename: str, required_syms: tuple) -> list:
    import ast
    issues = []
    if not source.startswith("# -*- coding: utf-8 -*-"):
        issues.append("Missing PEP-263 header")
    try:
        tree = ast.parse(source, filename=filename, feature_version=(3, 4))
    except SyntaxError as exc:
        return [f"SyntaxError: {exc}"]
    try:
        source.encode("ascii")
    except UnicodeEncodeError as exc:
        issues.append(f"Non-ASCII: {exc}")
    if not issues:
        ns: Dict[str, Any] = {}
        exec(compile(tree, filename, "exec"), ns)
        for s in required_syms:
            if s not in ns:
                issues.append(f"Missing symbol {s}")
    return issues


def generate() -> dict:
    sys.path.insert(0, str(REPO_ROOT))
    # Load generated assets_catalog.py directly
    cat_path = TOKENS_DIR / "assets_catalog.py"
    if not cat_path.is_file():
        raise FileNotFoundError(f"Run tools/build_resource_pack.py first to emit {cat_path}")
    cat_ns: Dict[str, Any] = {}
    exec(compile(cat_path.read_text(encoding="utf-8"), str(cat_path), "exec"), cat_ns)
    aliases = cat_ns["TEXTURE_ALIASES"]
    textures = cat_ns["TEXTURES"]

    # 1. Generate oreui/tokens/colors.py
    sem_ts = (OFFLINE_GEN / "semantic_tokens.ts").read_text(encoding="utf-8")
    ed_ts = (OFFLINE_GEN / "editor_themes.ts").read_text(encoding="utf-8")

    sem_roles = tuple(extract_ts_json_const(sem_ts, "SEMANTIC_ROLES"))
    sem_states = tuple(extract_ts_json_const(sem_ts, "SEMANTIC_STATES"))
    sem_collections_raw = extract_ts_json_const(sem_ts, "SEMANTIC_TOKEN_COLLECTIONS")
    ed_themes_raw = extract_ts_json_const(ed_ts, "EDITOR_THEMES")

    # Convert CSS color strings inside collections & editor themes into RGBA 0..1 tuples
    sem_collections = {}
    for cid, col in sem_collections_raw.items():
        sem_collections[cid] = {
            "id": col["id"],
            "sound": col.get("sound", {}),
            "color": convert_color_tree(col.get("color", {})),
        }

    editor_themes = {}
    for tid, tdef in ed_themes_raw.items():
        editor_themes[tid] = {
            "id": tdef["id"],
            "key": tdef["key"],
            "displayName": tdef["displayName"],
            "colors": convert_color_tree(tdef["colors"]),
        }

    colors_lines = [
        "# -*- coding: utf-8 -*-",
        '"""Auto-generated Bedrock 1.26.71 Ore UI semantic & editor color tokens (Python 2.7).',
        "",
        "DO NOT EDIT MANUALLY. Regenerate via:",
        "    python -X utf8 tools/generate_py27_tokens.py",
        "",
        "All colors are exact (r, g, b, a) float tuples in 0.0..1.0 ready for PyreactMC Color(*rgba).",
        '"""',
        "",
        f"SEMANTIC_ROLES = {py27_repr(sem_roles)}",
        f"SEMANTIC_STATES = {py27_repr(sem_states)}",
        "",
        "# Bedrock 1.26.71 Core Palette Shortcuts (exact RGBA 0..1)",
        "PALETTE = {",
        "    'white': (1.0, 1.0, 1.0, 1.0),",
        "    'black': (0.0, 0.0, 0.0, 1.0),",
        "    'transparent': (0.0, 0.0, 0.0, 0.0),",
        "    'text_dark': (0.1176, 0.1176, 0.1216, 1.0),",      # #1e1e1f
        "    'text_light': (1.0, 1.0, 1.0, 1.0),",
        "    'text_muted': (0.8157, 0.8196, 0.8314, 1.0),",     # #d0d1d4
        "    'text_dim': (0.6941, 0.6980, 0.7098, 1.0),",       # #b1b2b5
        "    'bg_dark': (0.1922, 0.1961, 0.2000, 1.0),",        # #313233
        "    'bg_darker': (0.1176, 0.1176, 0.1216, 1.0),",      # #1e1e1f
        "    'bg_surface': (0.2824, 0.2863, 0.2902, 1.0),",     # #48494a
        "    'bg_surface_elevated': (0.3451, 0.3451, 0.3529, 1.0),",  # #58585a
        "    'bg_header_light': (0.9020, 0.9098, 0.9216, 1.0),",# #e6e8eb
        "    'border_dark': (0.1176, 0.1176, 0.1216, 1.0),",    # #1e1e1f
        "    'border_light': (1.0, 1.0, 1.0, 0.2),",
        "    'primary_green': (0.2353, 0.5216, 0.1529, 1.0),",  # #3c8527
        "    'primary_green_hover': (0.1647, 0.3922, 0.1098, 1.0),",  # #2a641c
        "    'primary_green_border': (0.1137, 0.3020, 0.0745, 1.0),", # #1d4d13
        "    'secondary_grey': (0.8157, 0.8196, 0.8314, 1.0),", # #d0d1d4
        "    'destructive_red': (0.7922, 0.2118, 0.2118, 1.0),",# #ca3636
        "    'notice_yellow': (1.0, 0.9412, 0.4000, 1.0),",     # #fff066
        "    'info_blue': (0.1804, 0.4196, 0.8980, 1.0),",      # #2e6be5
        "    'realms_purple': (0.4510, 0.2706, 0.6784, 1.0),",  # #7345ad
        "    'focus_white': (1.0, 1.0, 1.0, 1.0),",
        "    'scrim': (0.0, 0.0, 0.0, 0.65),",
        "}",
        "",
        f"SEMANTIC_COLLECTIONS = {py27_repr(sem_collections)}",
        "",
        f"EDITOR_THEMES = {py27_repr(editor_themes)}",
        "",
    ]
    colors_src = "\n".join(colors_lines)
    issues = check_py27_module(colors_src, "colors.py", ("SEMANTIC_ROLES", "PALETTE", "SEMANTIC_COLLECTIONS", "EDITOR_THEMES"))
    if issues:
        raise RuntimeError(f"Py2.7 validation failed for colors.py: {issues}")
    (TOKENS_DIR / "colors.py").write_text(colors_src, encoding="utf-8")

    # 2. Generate oreui/tokens/icons.py
    im_ts = (OFFLINE_GEN / "icons_menus.ts").read_text(encoding="utf-8")
    ie_ts = (OFFLINE_GEN / "icons_editor.ts").read_text(encoding="utf-8")

    menus_icons_raw = extract_ts_json_const(im_ts, "MENUS_ICONS")
    editor_icons_raw = extract_ts_json_const(ie_ts, "EDITOR_ICONS")

    menus_icons_py = {}
    for name, entry in sorted(menus_icons_raw.items()):
        def_path = resolve_url_to_modsdk(entry.get("default", ""), aliases, textures)
        sm_path = resolve_url_to_modsdk(entry.get("small", ""), aliases, textures) if entry.get("small") else None
        dm = entry.get("defaultMeta") or {}
        menus_icons_py[name] = {
            "src": def_path,
            "small_src": sm_path,
            "w": int(dm.get("width", 12)),
            "h": int(dm.get("height", 12)),
            "scale": float(dm.get("scale", 0.5)),
            "canvas_w": int(dm.get("canvasWidth", dm.get("width", 12))),
            "canvas_h": int(dm.get("canvasHeight", dm.get("height", 12))),
        }

    editor_icons_py = {}
    for name, url in sorted(editor_icons_raw.items()):
        p = resolve_url_to_modsdk(url, aliases, textures)
        editor_icons_py[name] = p

    # Official Settings 21 tab icons (exact webpack filenames from Bedrock 1.26.71 index.js `Fue` map)
    settings_tab_icon_files = {
        "accessibility": "accessibility-41a033eee6f8f8726f5e.png",
        "account": "account-46c198f87391d9c79cf7.png",
        "addon": "shulker-box-7aa5f90cf52e83c1c791.png",
        "audio": "sound-block-0abbefc33b0871e358ac.png",
        "controller": "controls-5b4a0c8bc7ac0539b349.png",
        "creator": "command-block-0c312a997f65ebda04a3.png",
        "game": "worlds-5cf5b3281ea7fc4921c0.png",
        "general": "work-bench-e18a3804944464e2d854.png",
        "global_resources": "chest-67b965a3181be3553287.png",
        "joycon-mouse": "joycon-mouse-09ca45c46ff3df268edb.png",
        "keyboard-and-mouse": "keyboard-mouse-58d767999df54b704830.png",
        "language": "language-47127a2e274f540f09de.png",
        "level_texture_pack": "chest-67b965a3181be3553287.png",
        "multiplayer": "multiplayer-2a7ba73cd7e4b7dc1663.png",
        "party": "party-cc4b74f40b6ecac45aaf.png",
        "preview": "preview-d2fbc4328576b6fc2544.png",
        "server": "server-e7b82ebf94658506bb91.png",
        "storage": "storage-101411b344fe42108e57.png",
        "touch": "touch-e5c085e0d79f26deb0c9.png",
        "video": "painting-c9fe53a4df86136c1e14.png",
        "view_subscriptions": "subscriptions-ad5676c80eb176fff46a.png",
    }
    settings_tab_icons = {}
    for tab_id, fname in sorted(settings_tab_icon_files.items()):
        cid = aliases.get(fname)
        settings_tab_icons[tab_id] = textures[cid][0] if (cid and cid in textures) else ""

    icons_lines = [
        "# -*- coding: utf-8 -*-",
        '"""Auto-generated Bedrock 1.26.71 Ore UI Menus & Editor icon catalog (Python 2.7).',
        "",
        "DO NOT EDIT MANUALLY. Regenerate via:",
        "    python -X utf8 tools/generate_py27_tokens.py",
        '"""',
        "",
        f"MENUS_ICONS = {py27_repr(menus_icons_py)}",
        "",
        f"EDITOR_ICONS = {py27_repr(editor_icons_py)}",
        "",
        f"SETTINGS_TAB_ICONS = {py27_repr(settings_tab_icons)}",
        "",
        "def get_menu_icon(name, small=False):",
        '    """Return (modsdk_src, width, height) for a Menus icon name, or (None, 0, 0)."""',
        "    entry = MENUS_ICONS.get(name)",
        "    if entry is None:",
        "        return (None, 0, 0)",
        "    src = entry['small_src'] if (small and entry['small_src']) else entry['src']",
        "    return (src, entry['w'], entry['h'])",
        "",
        "def get_editor_icon(name):",
        '    """Return ModSDK texture path for an Editor icon name or None."""',
        "    return EDITOR_ICONS.get(name)",
        "",
    ]
    icons_src = "\n".join(icons_lines)
    issues2 = check_py27_module(icons_src, "icons.py", ("MENUS_ICONS", "EDITOR_ICONS", "SETTINGS_TAB_ICONS", "get_menu_icon", "get_editor_icon"))
    if issues2:
        raise RuntimeError(f"Py2.7 validation failed for icons.py: {issues2}")
    (TOKENS_DIR / "icons.py").write_text(icons_src, encoding="utf-8")

    return {
        "colors_py": str(TOKENS_DIR / "colors.py"),
        "icons_py": str(TOKENS_DIR / "icons.py"),
        "semantic_collections": len(sem_collections),
        "editor_themes": len(editor_themes),
        "menus_icons": len(menus_icons_py),
        "menus_icons_resolved": sum(1 for v in menus_icons_py.values() if v["src"]),
        "editor_icons": len(editor_icons_py),
        "editor_icons_resolved": sum(1 for v in editor_icons_py.values() if v),
    }


if __name__ == "__main__":
    print(json.dumps(generate(), indent=2, ensure_ascii=False))
