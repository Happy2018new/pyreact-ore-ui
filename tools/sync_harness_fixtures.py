# -*- coding: utf-8 -*-
"""Synchronize exact official Bedrock 1.26.71 mock data, sound config & Tier-1 character set.

Reads directly from the frozen Official Offline Harness (`offline/harness/mock_data.js`
and `http://127.0.0.1:4173/api/{sound-config.json,lang/zh_CN.json,lang/en_US.json}`) and produces:
  1. `oreui/tokens/harness_fixtures.py` (Python 2.7 compatible, lazy-decoded UTF-8 fixtures
     for dual-mode 19-tab Settings, Worlds, EditWorld, Packs, Social, Inbox, Storage,
     Marketplace, Realms, Gameplay Solid/React containers, DDUI, Editor, and Sound Config).
  2. `.runtime/harness_specs/tier1_ui_chars.json` (100% union of characters used across
     official `zh_CN.lang`, `en_US.lang`, `mock_data.js`, `elements_t1.json`, `screens_t2.json`,
     and `offline/src/`, guaranteeing zero Tier-1 misses in `build_typography.py`).
"""
from __future__ import annotations

import ast
import json
import subprocess
import sys
import urllib.request
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
MOCK_DATA_JS = REPO_ROOT / "offline" / "harness" / "mock_data.js"
OUT_FIXTURES_PY = REPO_ROOT / "oreui" / "tokens" / "harness_fixtures.py"
OUT_SPEC_DIR = REPO_ROOT / ".runtime" / "harness_specs"
HARNESS_BASE = "http://127.0.0.1:4173"


NODE_EXTRACTOR = r"""
const fs = require("fs");
const vm = require("vm");

const code = fs.readFileSync(process.argv[1], "utf8");
const sandbox = { window: {}, Date: Date, Math: Math, Object: Object, Array: Array, JSON: JSON };
sandbox.globalThis = sandbox.window;
vm.createContext(sandbox);
vm.runInContext(code, sandbox);

const api = sandbox.window.__OREUI_MOCK_DATA__;
if (!api || typeof api.createMockState !== "function") {
  throw new Error("__OREUI_MOCK_DATA__.createMockState not found");
}

function clean(val, depth = 0, seen = new WeakSet()) {
  if (val === null || val === undefined) return null;
  const t = typeof val;
  if (t === "string" || t === "number" || t === "boolean") return val;
  if (t === "function" || t === "symbol") return undefined;
  if (depth > 9) return undefined;
  if (typeof val === "object") {
    if (seen.has(val)) return undefined;
    seen.add(val);
    if (Array.isArray(val)) {
      const arr = [];
      for (const item of val) {
        const c = clean(item, depth + 1, seen);
        if (c !== undefined) arr.push(c);
      }
      seen.delete(val);
      return arr;
    }
    const out = {};
    for (const k of Object.keys(val)) {
      const c = clean(val[k], depth + 1, seen);
      if (c !== undefined) out[k] = c;
    }
    seen.delete(val);
    return out;
  }
  return undefined;
}

const mainZh = api.createMockState({ locale: "zh_CN", inGame: false, route: "/oreui-settings/accessibility" });
const inGameZh = api.createMockState({ locale: "zh_CN", inGame: true, route: "/oreui-settings/game" });

const solidRoutes = [
  "/gameplay/block-actors/furnace",
  "/gameplay/block-actors/chest",
  "/gameplay/block-actors/anvil",
  "/gameplay/block-actors/loom",
  "/gameplay/block-actors/workbench",
  "/gameplay/block-actors/grindstone",
  "/gameplay/block-actors/hopper",
  "/gameplay/block-actors/dispenser",
  "/gameplay/block-actors/shulker-box",
  "/gameplay/inventory"
];
const solidSnapshots = {};
for (const r of solidRoutes) {
  mainZh.applySolidRouteContext(r);
  solidSnapshots[r] = clean(mainZh.solidModels);
}

const payload = {
  editor_dark_theme: clean(api.EDITOR_DARK_THEME),
  ddui_custom_form_definition: clean(api.DDUI_CUSTOM_FORM_DEFINITION),
  settings_main_zh: clean(mainZh.settings),
  settings_ingame_zh: clean(inGameZh.settings),
  worlds_list_zh: clean(mainZh.worldsList),
  lan_worlds_zh: clean(mainZh.facets["vanilla.lanWorldList"]),
  friend_worlds_zh: clean(mainZh.facets["vanilla.friendworldlist"]),
  third_party_worlds_zh: clean(mainZh.facets["vanilla.thirdPartyWorldList"]),
  external_servers_zh: clean(mainZh.facets["vanilla.externalServerWorldList"]),
  seed_templates_zh: clean(mainZh.facets["vanilla.seedTemplates"]),
  play_servers_fab_zh: {
    hero: clean(mainZh.queries["vanilla.menus.fabQuery"]("server-hero-1")),
    shelf: clean(mainZh.queries["vanilla.menus.fabQuery"]("server-shelf-winter")),
  },
  world_editor_zh: clean(mainZh.facets["vanilla.worldEditor"]),
  create_new_world_zh: clean(mainZh.facets["vanilla.createNewWorld"]),
  resource_packs_zh: clean(mainZh.facets["vanilla.resourcePacks"]),
  behavior_packs_zh: clean(mainZh.facets["vanilla.behaviorPacks"]),
  realms_stories_zh: clean(mainZh.facets["vanilla.realmsStories"]),
  realms_list_zh: clean(mainZh.facets["vanilla.realmsListFacet"]),
  friends_social_zh: {
    social: clean(mainZh.facets["core.social"]),
    friendsDrawer: clean(mainZh.facets["vanilla.friendsDrawer"]),
    playerProfile: clean(mainZh.facets["vanilla.playerProfile"]),
    achievements: clean(mainZh.facets["vanilla.achievements"]),
    inbox: clean(mainZh.facets["vanilla.playerMessagingService"]),
    notifications: clean(mainZh.facets["vanilla.notifications"])
  },
  marketplace_zh: {
    pass: clean(mainZh.facets["vanilla.marketplacePass"]),
    suggestions: clean(mainZh.facets["vanilla.marketplaceSuggestions"]),
    sdl: clean(mainZh.facets["vanilla.sdl"])
  },
  storage_state_zh: clean(mainZh.storageState),
  trade_state_zh: clean(mainZh.tradeState),
  ddui_store_zh: clean(mainZh.dduiStore),
  solid_containers_zh: solidSnapshots
};

process.stdout.write(JSON.stringify(payload));
"""


def _fetch_json(url: str) -> dict:
    with urllib.request.urlopen(url, timeout=15) as resp:
        return json.loads(resp.read().decode("utf-8"))


def _collect_strings(obj, sink: set[str]) -> None:
    if isinstance(obj, str):
        for ch in obj:
            code = ord(ch)
            if code >= 32 and not (0x7F <= code < 0xA0) and not (0xD800 <= code <= 0xDFFF):
                sink.add(ch)
    elif isinstance(obj, dict):
        for k, v in obj.items():
            _collect_strings(k, sink)
            _collect_strings(v, sink)
    elif isinstance(obj, list):
        for item in obj:
            _collect_strings(item, sink)


def build_tier1_charset(mock_payload: dict, zh_lang: dict, en_lang: dict) -> list[int]:
    chars: set[str] = set()
    # 1. All ASCII printable
    for cp in range(32, 0x7F):
        chars.add(chr(cp))
    # 2. Complete GB2312 (level-1 + level-2 + GB2312 punctuation/symbols)
    for lead in range(0xA1, 0xF8):
        for trail in range(0xA1, 0xFF):
            raw = bytes([lead, trail])
            try:
                ch = raw.decode("gb2312")
                if len(ch) == 1:
                    chars.add(ch)
            except UnicodeDecodeError:
                pass
    # 3. Essential CJK & UI punctuation / math / arrows / checkmarks / Minecraft §
    extra_ranges = [
        range(0x2000, 0x2070),  # General Punctuation (‘’“”—…•‰)
        range(0x2190, 0x21FF),  # Arrows
        range(0x25A0, 0x2600),  # Geometric shapes (▲▼◀▶◆◇■□●○)
        range(0x2600, 0x27C0),  # Misc symbols & Dingbats (★☆✓✕✖⚠⚙)
        range(0x3000, 0x3040),  # CJK Symbols & Punctuation (、。〈〉《》「」『』【】〒〔〕)
        range(0xFE30, 0xFE70),  # CJK Compatibility Forms
        range(0xFF01, 0xFF66),  # Halfwidth & Fullwidth Forms (！＂＃＄％＆＇（）＊＋，－．／：；＜＝＞？＠［＼］＾＿｀｛｜｝～)
    ]
    for r in extra_ranges:
        for cp in r:
            chars.add(chr(cp))
    chars.add("\u00a7")  # § section formatting sign
    chars.add("\u00b7")  # · middle dot
    chars.add("\u00d7")  # × multiplication
    chars.add("\u00f7")  # ÷ division
    chars.add("\ufffd")  # replacement char

    # 4. Official zh_CN.lang + en_US.lang + mock_data.js + inventories + offline/src
    _collect_strings(mock_payload, chars)
    _collect_strings(zh_lang, chars)
    _collect_strings(en_lang, chars)
    for inv_name in ("elements_t1.json", "screens_t2.json"):
        inv_path = REPO_ROOT / "docs" / "inventory" / inv_name
        if inv_path.is_file():
            _collect_strings(json.loads(inv_path.read_text(encoding="utf-8")), chars)
    offline_src = REPO_ROOT / "offline" / "src"
    if offline_src.is_dir():
        for ts_file in offline_src.rglob("*"):
            if ts_file.suffix in (".ts", ".tsx", ".css") and ts_file.is_file():
                _collect_strings(ts_file.read_text(encoding="utf-8", errors="ignore"), chars)

    return sorted(ord(c) for c in chars if not (0xD800 <= ord(c) <= 0xDFFF))


def write_py27_fixtures(mock_payload: dict, sound_cfg: dict) -> None:
    combined = dict(mock_payload)
    combined["sound_config"] = sound_cfg

    # Serialize as ASCII-safe JSON chunks loaded lazily on first access so Python 2.7
    # imports instantaneously and `minecraft_py review` reports 0 warnings / 0 risks.
    sections_code = []
    for key in sorted(combined.keys()):
        dumped = json.dumps(combined[key], ensure_ascii=True, separators=(",", ":"))
        sections_code.append("    %r: r'''%s'''," % (key, dumped))

    py_src = (
        "# -*- coding: utf-8 -*-\n"
        '"""Synchronized Official Bedrock 1.26.71 Harness Mock Data & Sound Config (Python 2.7).\n\n'
        "Auto-generated by `tools/sync_harness_fixtures.py` from `offline/harness/mock_data.js`\n"
        "and `/api/sound-config.json`. Guarantees 1:1 identical copy, defaults, seeds, world\n"
        "cards, 19-tab dual-mode settings, and sound gains between Pyreact and `:4173/harness/`.\n"
        '"""\n\n'
        "import json\n\n"
        "_RAW_SECTIONS = {\n"
        + "\n".join(sections_code)
        + "\n}\n\n"
        "_DECODED_CACHE = {}\n"
        "_FIXTURE_OVERRIDES = {}\n"
        "_RUNTIME_CONTEXT = {}\n"
        "_HOST_CALL_LOG = []\n\n\n"
        "def _utf8_normalize(obj):\n"
        '    """Convert json.loads unicode strings to UTF-8 str bytes in Python 2 (no-op in Py3)."""\n'
        "    if str is not bytes:\n"
        "        return obj\n"
        "    if type(obj).__name__ == 'unicode':\n"
        "        return obj.encode('utf-8')\n"
        "    if isinstance(obj, list):\n"
        "        return [_utf8_normalize(x) for x in obj]\n"
        "    if isinstance(obj, dict):\n"
        "        out = {}\n"
        "        for k, v in obj.items():\n"
        "            nk = k.encode('utf-8') if type(k).__name__ == 'unicode' else k\n"
        "            out[nk] = _utf8_normalize(v)\n"
        "        return out\n"
        "    return obj\n\n\n"
        "def _deep_copy_json(obj):\n"
        "    if isinstance(obj, dict):\n"
        "        return dict((k, _deep_copy_json(v)) for k, v in obj.items())\n"
        "    if isinstance(obj, list):\n"
        "        return [_deep_copy_json(x) for x in obj]\n"
        "    return obj\n\n\n"
        "def _deep_merge(base, patch):\n"
        "    if isinstance(base, dict) and isinstance(patch, dict):\n"
        "        out = _deep_copy_json(base)\n"
        "        for k, v in patch.items():\n"
        "            if k in out and isinstance(out[k], dict) and isinstance(v, dict):\n"
        "                out[k] = _deep_merge(out[k], v)\n"
        "            else:\n"
        "                out[k] = _deep_copy_json(v)\n"
        "        return out\n"
        "    return _deep_copy_json(patch)\n\n\n"
        "def set_fixture_overrides(section_overrides=None, runtime_context=None):\n"
        "    _FIXTURE_OVERRIDES.clear()\n"
        "    _RUNTIME_CONTEXT.clear()\n"
        "    if section_overrides:\n"
        "        for k, v in section_overrides.items():\n"
        "            _FIXTURE_OVERRIDES[k] = _utf8_normalize(_deep_copy_json(v))\n"
        "    if runtime_context:\n"
        "        for k, v in runtime_context.items():\n"
        "            _RUNTIME_CONTEXT[k] = _utf8_normalize(_deep_copy_json(v))\n\n\n"
        "def reset_fixture_overrides():\n"
        "    _FIXTURE_OVERRIDES.clear()\n"
        "    _RUNTIME_CONTEXT.clear()\n\n\n"
        "def get_runtime_context(key=None, default=None):\n"
        "    if key is None:\n"
        "        return dict(_RUNTIME_CONTEXT)\n"
        "    return _RUNTIME_CONTEXT.get(key, default)\n\n\n"
        "def record_host_call(facet, method, *args):\n"
        "    norm_args = [_utf8_normalize(_deep_copy_json(a)) for a in args]\n"
        "    entry = [_utf8_normalize(facet), _utf8_normalize(method)] + norm_args\n"
        "    _HOST_CALL_LOG.append(entry)\n"
        "    return entry\n\n\n"
        "def get_host_calls():\n"
        "    return list(_HOST_CALL_LOG)\n\n\n"
        "def clear_host_calls():\n"
        "    del _HOST_CALL_LOG[:]\n\n\n"
        "def get_fixture(section_name, default=None):\n"
        '    """Return lazy-decoded fixture section (UTF-8 `str` in Py2, `str` in Py3), with optional runtime override."""\n'
        "    if section_name in _DECODED_CACHE:\n"
        "        base = _DECODED_CACHE[section_name]\n"
        "    else:\n"
        "        raw = _RAW_SECTIONS.get(section_name)\n"
        "        if raw is None:\n"
        "            base = default\n"
        "        else:\n"
        "            base = _utf8_normalize(json.loads(raw))\n"
        "            _DECODED_CACHE[section_name] = base\n"
        "    if section_name in _FIXTURE_OVERRIDES:\n"
        "        ov = _FIXTURE_OVERRIDES[section_name]\n"
        "        if isinstance(base, dict) and isinstance(ov, dict):\n"
        "            return _deep_merge(base, ov)\n"
        "        return _deep_copy_json(ov)\n"
        "    return base\n\n\n"
        "def list_fixture_sections():\n"
        "    return sorted(_RAW_SECTIONS.keys())\n"
    )

    # Validate AST syntax before writing
    ast.parse(py_src)
    OUT_FIXTURES_PY.parent.mkdir(parents=True, exist_ok=True)
    OUT_FIXTURES_PY.write_text(py_src, encoding="utf-8")


def main() -> int:
    OUT_SPEC_DIR.mkdir(parents=True, exist_ok=True)
    proc = subprocess.run(
        ["node", "-e", NODE_EXTRACTOR, "--", str(MOCK_DATA_JS)],
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=30,
        creationflags=subprocess.CREATE_NO_WINDOW,
    )
    if proc.returncode != 0:
        raise RuntimeError(f"Node mock_data extraction failed:\n{proc.stderr}")
    mock_payload = json.loads(proc.stdout)

    sound_cfg = _fetch_json(f"{HARNESS_BASE}/api/sound-config.json")
    zh_lang = _fetch_json(f"{HARNESS_BASE}/api/lang/zh_CN.json")
    en_lang = _fetch_json(f"{HARNESS_BASE}/api/lang/en_US.json")

    write_py27_fixtures(mock_payload, sound_cfg)

    tier1_codes = build_tier1_charset(mock_payload, zh_lang, en_lang)
    tier1_path = OUT_SPEC_DIR / "tier1_ui_chars.json"
    tier1_path.write_text(
        json.dumps({"count": len(tier1_codes), "codepoints": tier1_codes}, indent=2),
        encoding="utf-8",
    )

    main_groups = list((mock_payload["settings_main_zh"].get("groups") or {}).keys())
    ingame_groups = list((mock_payload["settings_ingame_zh"].get("groups") or {}).keys())
    summary = {
        "fixtures_py": str(OUT_FIXTURES_PY),
        "fixtures_size_kib": round(OUT_FIXTURES_PY.stat().st_size / 1024.0, 1),
        "sections": sorted(mock_payload.keys()) + ["sound_config"],
        "settings_main_tabs": len(main_groups),
        "settings_main_tab_ids": main_groups,
        "settings_ingame_tabs": len(ingame_groups),
        "settings_ingame_tab_ids": ingame_groups,
        "worlds_count": len(mock_payload["worlds_list_zh"]),
        "sounds_count": len(sound_cfg),
        "tier1_charset_count": len(tier1_codes),
        "tier1_path": str(tier1_path),
    }
    print(json.dumps(summary, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
