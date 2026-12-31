#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Official Bedrock 1.26.71 + NetEase 3.11 Audio Manifest Extractor (G8b).

Parses live official sources (READ-ONLY):
  1. Bedrock 1.26.71 `D:\\Program\\Minecraft\\data\\gui\\dist\\hbui\\index-*.js`:
     - Semantic sound collections (`Hl({id:"vanilla", sound:{...}})`, `realms`, `example`)
     - Pressable `Qd` sound triggers (`soundEffectPressed`, `soundEffectHovered`, `soundEffectFocused`,
       disabled guard, `NoSound` sentinel `react-sound-effect.NoSound`)
     - Drawer `zS` transitions (`ui.drawer_open`, `ui.drawer_close`)
     - Hardcore toggle (`ui.hardcore_toggle_press`, `ui.hardcore_enable`, `ui.hardcore_disable`)
     - Repeat-selection silence guards (NavItem `kX`, Radio `iY`, TabBar, SegmentedControl)
     - Every quoted Bedrock sound ID (`random.*`, `ui.*`, `note.*`) to guarantee zero unmapped sounds.
  2. NetEase/Mojang `vanilla/ui/toast_screen.json` (`popup` vs `snackbar` notification audio).
  3. `offline/server/server.py` `UI_SOUND_FSB_MAP` (official `.fsb` path cross-reference).
  4. `resource_pack/sounds/sound_definitions.json` & `oreui/tokens/sounds_manifest.py`
     (verifies 4-channel `pyreact_ore.*_0..3` round-robin definitions & single-pass calibrated volume/pitch).

Writes deterministic `docs/audio_manifest.json` and supports `--check` for CI regression.

Usage:
  python tools/extract_audio_manifest.py
  python tools/extract_audio_manifest.py --check
"""
from __future__ import annotations

import argparse
import ast
import json
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

REPO_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_HBUI_DIR = Path(r"D:\Program\Minecraft\data\gui\dist\hbui")
DEFAULT_TOAST_JSON = Path(
    r"D:\MCStudioDownload\game\MinecraftPE_Netease\3.11.0.499929\data\resource_packs\vanilla\ui\toast_screen.json"
)
DEFAULT_SOUND_DEFS = REPO_ROOT / "resource_pack" / "sounds" / "sound_definitions.json"
DEFAULT_SOUNDS_MANIFEST_PY = REPO_ROOT / "oreui" / "tokens" / "sounds_manifest.py"
DEFAULT_OFFLINE_SERVER_PY = REPO_ROOT / "offline" / "server" / "server.py"
DEFAULT_OUT_PATH = REPO_ROOT / "docs" / "audio_manifest.json"

VALID_TRIGGER_EDGES = (
    "press_up",
    "press_down",
    "hover_in",
    "open",
    "close",
    "show",
    "toggle_on",
    "toggle_off",
)

# All sound IDs observed in official Bedrock 1.26.71 `index-*.js`, mapped to scope so any newly
# appearing sound ID in a future Bedrock bundle fails `--check` explicitly instead of silently passing.
OFFICIAL_JS_SOUND_SCOPE: Dict[str, str] = {
    "random.click": "checkpoint_a",
    "ui.drawer_open": "checkpoint_a",
    "ui.drawer_close": "checkpoint_a",
    "ui.hardcore_enable": "checkpoint_a",
    "ui.hardcore_disable": "checkpoint_a",
    "ui.hardcore_toggle_press": "checkpoint_a",
    "ui.reject": "checkpoint_a",
    "note.bass": "out_of_scope_example_theme",
}


# ---------------------------------------------------------------------------
# Authoritative Checkpoint A Audio Spec Registry (cross-verified live vs JS/JSON)
# ---------------------------------------------------------------------------
CHECKPOINT_A_AUDIO_RULES: List[Dict[str, Any]] = [
    # --- 1. Buttons (all Ore UI button roles) ---
    {
        "control_id": "btn_primary",
        "control_family": "button",
        "trigger_edge": "press_up",
        "sound_id": "random.click",
        "disabled_silent": True,
        "repeat_select_silent": False,
        "cancel_silent": True,
        "evidence_source": "hbui_js",
        "evidence_symbol": "vanilla.sound.primary.press / Pressable Qd",
        "evidence_needle": 'primary:{press:"random.click"}',
        "rationale": "Primary green action button commits on valid release inside hit bounds; drag-out cancel and disabled are silent.",
    },
    {
        "control_id": "btn_secondary",
        "control_family": "button",
        "trigger_edge": "press_up",
        "sound_id": "random.click",
        "disabled_silent": True,
        "repeat_select_silent": False,
        "cancel_silent": True,
        "evidence_source": "hbui_js",
        "evidence_symbol": "vanilla.sound.neutral.press / Pressable Qd",
        "evidence_needle": 'press:"random.click"',
        "rationale": "Secondary light-grey button plays vanilla press sound (`random.click`) once on valid release.",
    },
    {
        "control_id": "btn_neutral",
        "control_family": "button",
        "trigger_edge": "press_up",
        "sound_id": "random.click",
        "disabled_silent": True,
        "repeat_select_silent": False,
        "cancel_silent": True,
        "evidence_source": "hbui_js",
        "evidence_symbol": "vanilla.sound.neutral.press / Pressable Qd",
        "evidence_needle": 'press:"random.click"',
        "rationale": "Neutral dark-grey button plays `random.click` once on valid release.",
    },
    {
        "control_id": "btn_destructive",
        "control_family": "button",
        "trigger_edge": "press_up",
        "sound_id": "random.click",
        "disabled_silent": True,
        "repeat_select_silent": False,
        "cancel_silent": True,
        "evidence_source": "hbui_js",
        "evidence_symbol": "vanilla.sound.neutral.press / Yg(variant='destructive')",
        "evidence_needle": 'variant:"destructive"',
        "rationale": "Destructive red button inherits vanilla `press` sound (`random.click`) on valid release.",
    },
    {
        "control_id": "btn_realms",
        "control_family": "button",
        "trigger_edge": "press_up",
        "sound_id": "random.click",
        "disabled_silent": True,
        "repeat_select_silent": False,
        "cancel_silent": True,
        "evidence_source": "hbui_js",
        "evidence_symbol": "CL realms collection / play-on-realm",
        "evidence_needle": 'id:"realms",sound:{secondary:{press:"random.click"}}',
        "rationale": "Realms purple primary button plays `random.click` once on valid release; silent when disabled (Multiplayer OFF).",
    },
    {
        "control_id": "btn_back",
        "control_family": "button",
        "trigger_edge": "press_up",
        "sound_id": "random.click",
        "disabled_silent": True,
        "repeat_select_silent": False,
        "cancel_silent": True,
        "evidence_source": "hbui_js",
        "evidence_symbol": "NavigationBar BackButton (Im -> Qd soundEffectPressed:g.press)",
        "evidence_needle": "soundEffectPressed:null!=s?s:g.press",
        "rationale": "Header Back button (`<`) uses `Im` with `g.press` (`random.click`) on valid release.",
    },
    {
        "control_id": "btn_header_social",
        "control_family": "button",
        "trigger_edge": "press_up",
        "sound_id": "random.click",
        "disabled_silent": True,
        "repeat_select_silent": False,
        "cancel_silent": True,
        "evidence_source": "hbui_js",
        "evidence_symbol": "vanilla-screen-layout-friends-button (Im -> g.press)",
        "evidence_needle": "vanilla-screen-layout-friends-button",
        "rationale": "Header Social button (`社交 (2)`) plays `random.click` on button press-up (followed by Drawer `ui.drawer_open` on open).",
    },
    {
        "control_id": "btn_close",
        "control_family": "button",
        "trigger_edge": "press_up",
        "sound_id": "random.click",
        "disabled_silent": True,
        "repeat_select_silent": False,
        "cancel_silent": True,
        "evidence_source": "hbui_js",
        "evidence_symbol": "Modal Header CloseButton (closeModalTestId -> Im -> g.press)",
        "evidence_needle": 'testId:"closeModalTestId"',
        "rationale": "Modal Close button (`X`) plays `random.click` once on valid release.",
    },
    {
        "control_id": "btn_close_dark",
        "control_family": "button",
        "trigger_edge": "press_up",
        "sound_id": "random.click",
        "disabled_silent": True,
        "repeat_select_silent": False,
        "cancel_silent": True,
        "evidence_source": "hbui_js",
        "evidence_symbol": "SocialDrawer CloseButton C_ (a9374dfadbf2d6911c9b)",
        "evidence_needle": "a9374dfadbf2d6911c9b",
        "rationale": "Social Drawer top-right dark close button plays `random.click` on press-up (plus Drawer `ui.drawer_close` on close).",
    },
    {
        "control_id": "btn_square_icon",
        "control_family": "button",
        "trigger_edge": "press_up",
        "sound_id": "random.click",
        "disabled_silent": True,
        "repeat_select_silent": False,
        "cancel_silent": True,
        "evidence_source": "hbui_js",
        "evidence_symbol": "edit-thumbnail-button / SquareIconButton",
        "evidence_needle": "edit-thumbnail-button",
        "rationale": "Square icon action button (e.g., EditWorld thumbnail edit button) plays `random.click` on valid release.",
    },
    {
        "control_id": "btn_link",
        "control_family": "button",
        "trigger_edge": "press_up",
        "sound_id": "random.click",
        "disabled_silent": True,
        "repeat_select_silent": False,
        "cancel_silent": True,
        "evidence_source": "hbui_js",
        "evidence_symbol": "Link qf (soundEffectPressed:h.click -> vanilla.sound.neutral.click)",
        "evidence_needle": "soundEffectPressed:null!=o?o:h.click",
        "rationale": "Underlined Link button (e.g., `技术详细信息`) uses `vanilla.sound.neutral.click` (`random.click`).",
    },
    {
        "control_id": "modal_option_row",
        "control_family": "button",
        "trigger_edge": "press_up",
        "sound_id": "random.click",
        "disabled_silent": True,
        "repeat_select_silent": False,
        "cancel_silent": True,
        "evidence_source": "hbui_js",
        "evidence_symbol": "ModalMenu option row (HU -> soundEffectPressed:ue.press)",
        "evidence_needle": "soundEffectPressed:null!=f?f:ue.press",
        "rationale": "Modal menu option rows (Thumbnail Modal / SimDist ModalMenu) play `random.click` on valid selection.",
    },
    # --- 2. Navigation (Sidebar Nav & TabBar) ---
    {
        "control_id": "btn_nav_item",
        "control_family": "navigation",
        "trigger_edge": "press_up",
        "sound_id": "random.click",
        "disabled_silent": True,
        "repeat_select_silent": True,
        "cancel_silent": True,
        "evidence_source": "hbui_js",
        "evidence_symbol": "SideMenu NavItem kX (P=T((e,t)=>t?void 0:null!=e?e:y.toggle))",
        "evidence_needle": "P=T((e,t)=>t?void 0:null!=e?e:y.toggle",
        "rationale": "Selecting an unselected sidebar nav tab plays `random.click`; re-clicking the already-selected tab is strictly silent (`t ? void 0 : y.toggle`).",
    },
    {
        "control_id": "ore_tab_bar",
        "control_family": "navigation",
        "trigger_edge": "press_up",
        "sound_id": "random.click",
        "disabled_silent": True,
        "repeat_select_silent": True,
        "cancel_silent": True,
        "evidence_source": "hbui_js",
        "evidence_symbol": "TabBar (e2f6aa3d9859af25ebc1, active tab non-retriggering)",
        "evidence_needle": "e2f6aa3d9859af25ebc1",
        "rationale": "Switching to an unselected tab (Resource Packs Active/Available, Social Drawer People/Party) plays `random.click`; clicking the already-active tab is silent.",
    },
    # --- 3. Switches & Hardcore Switch ---
    {
        "control_id": "ore_switch",
        "control_family": "switch",
        "trigger_edge": "press_up",
        "sound_id": "random.click",
        "disabled_silent": True,
        "repeat_select_silent": False,
        "cancel_silent": True,
        "evidence_source": "hbui_js",
        "evidence_symbol": "BaseSwitch (soundEffectPressed:P.toggle -> vanilla.sound.neutral.toggle)",
        "evidence_needle": "soundEffectPressed:null!=d?d:P.toggle",
        "rationale": "Toggling an enabled OreSwitch (either via thumb or full OptionPanel row) plays strictly 1 `random.click`; disabled switch is silent.",
    },
    {
        "control_id": "hardcore_switch_enable",
        "control_family": "switch",
        "trigger_edge": "toggle_on",
        "sound_id": "ui.hardcore_enable",
        "disabled_silent": True,
        "repeat_select_silent": False,
        "cancel_silent": True,
        "evidence_source": "hbui_js",
        "evidence_symbol": 'HardcoreModeToggle PO (onChange: a => o(a ? "ui.hardcore_enable" : "ui.hardcore_disable"); press: "ui.hardcore_toggle_press")',
        "evidence_needle": 'a?"ui.hardcore_enable":"ui.hardcore_disable"',
        "rationale": "Enabling Hardcore mode plays `ui.hardcore_enable` (official PO also binds `ui.hardcore_toggle_press` on press); silent when disabled (existing EditWorld).",
    },
    {
        "control_id": "hardcore_switch_disable",
        "control_family": "switch",
        "trigger_edge": "toggle_off",
        "sound_id": "ui.hardcore_disable",
        "disabled_silent": True,
        "repeat_select_silent": False,
        "cancel_silent": True,
        "evidence_source": "hbui_js",
        "evidence_symbol": 'HardcoreModeToggle PO (onChange: a => o(a ? "ui.hardcore_enable" : "ui.hardcore_disable"))',
        "evidence_needle": 'a?"ui.hardcore_enable":"ui.hardcore_disable"',
        "rationale": "Disabling Hardcore mode plays `ui.hardcore_disable`; silent when disabled.",
    },
    {
        "control_id": "hardcore_switch_press",
        "control_family": "switch",
        "trigger_edge": "press_down",
        "sound_id": "ui.hardcore_toggle_press",
        "disabled_silent": True,
        "repeat_select_silent": False,
        "cancel_silent": True,
        "evidence_source": "hbui_js",
        "evidence_symbol": 'HardcoreModeToggle PO (soundEffectPressed:"ui.hardcore_toggle_press")',
        "evidence_needle": 'soundEffectPressed:"ui.hardcore_toggle_press"',
        "rationale": "Official Bedrock HardcoreModeToggle specifies `ui.hardcore_toggle_press` (ignite sound) on press when enabled.",
    },
    # --- 4. Selection Controls (Checkbox, Radio, SegmentedControl) ---
    {
        "control_id": "ore_checkbox",
        "control_family": "selection",
        "trigger_edge": "press_up",
        "sound_id": "random.click",
        "disabled_silent": True,
        "repeat_select_silent": False,
        "cancel_silent": True,
        "evidence_source": "hbui_js",
        "evidence_symbol": "Checkbox _f / $f (soundEffectPressed:m.toggle -> vanilla.sound.neutral.toggle)",
        "evidence_needle": "soundEffectPressed:null!=c?c:m.toggle",
        "rationale": "Toggling Checkbox OFF<->ON plays `random.click` (`vanilla.sound.neutral.toggle`) once on valid release.",
    },
    {
        "control_id": "ore_radio",
        "control_family": "selection",
        "trigger_edge": "press_up",
        "sound_id": "random.click",
        "disabled_silent": True,
        "repeat_select_silent": True,
        "cancel_silent": True,
        "evidence_source": "hbui_js",
        "evidence_symbol": "RadioGroup (onClick:()=>{n!==r.value&&a(r.value)}, soundEffectPressed:S.toggle)",
        "evidence_needle": "soundEffectPressed:null!=u?u:S.toggle",
        "rationale": "Selecting an unselected Radio option plays `random.click`; re-clicking the already-selected option does not change value and should not double-fire.",
    },
    {
        "control_id": "ore_segmented_control",
        "control_family": "selection",
        "trigger_edge": "press_up",
        "sound_id": "random.click",
        "disabled_silent": True,
        "repeat_select_silent": True,
        "cancel_silent": True,
        "evidence_source": "hbui_js",
        "evidence_symbol": "Toggle / SegmentedControl xK (soundEffectPressed:h.toggle)",
        "evidence_needle": "soundEffectPressed:null!=s?s:h.toggle",
        "rationale": "Selecting an unselected segment (Gamemode, Difficulty, Camera, SimDist) plays `random.click`; clicking the already-selected segment is silent.",
    },
    # --- 5. Sliders (Continuous & Stepped) ---
    {
        "control_id": "ore_slider",
        "control_family": "slider",
        "trigger_edge": "press_up",
        "sound_id": "random.click",
        "disabled_silent": True,
        "repeat_select_silent": False,
        "cancel_silent": True,
        "evidence_source": "hbui_js",
        "evidence_symbol": "BaseSlider Cme (a039c6aff207de36af8c) + ModSDK Slider release commit",
        "evidence_needle": "a039c6aff207de36af8c",
        "rationale": "Continuous & stepped OreSlider commits with a single `random.click` on release (`is_finish=True`), never firing per drag tick; disabled slider is silent.",
    },
    # --- 6. Dropdown ---
    {
        "control_id": "ore_dropdown_trigger",
        "control_family": "dropdown",
        "trigger_edge": "press_up",
        "sound_id": "random.click",
        "disabled_silent": True,
        "repeat_select_silent": False,
        "cancel_silent": True,
        "evidence_source": "hbui_js",
        "evidence_symbol": "Dropdown trigger CK (soundEffectPressed:ue.press)",
        "evidence_needle": "soundEffectPressed:null!=f?f:ue.press",
        "rationale": "Clicking an enabled Dropdown trigger button plays `random.click` once on valid release; disabled dropdown is silent.",
    },
    {
        "control_id": "ore_dropdown_option",
        "control_family": "dropdown",
        "trigger_edge": "press_up",
        "sound_id": "random.click",
        "disabled_silent": True,
        "repeat_select_silent": False,
        "cancel_silent": True,
        "evidence_source": "hbui_js",
        "evidence_symbol": "Dropdown option HU (soundEffectPressed:ue.press)",
        "evidence_needle": "soundEffectPressed:null!=f?f:ue.press",
        "rationale": "Clicking a dropdown option commits selection and plays `random.click` once.",
    },
    {
        "control_id": "ore_dropdown_scrim",
        "control_family": "dropdown",
        "trigger_edge": "press_up",
        "sound_id": None,
        "disabled_silent": True,
        "repeat_select_silent": False,
        "cancel_silent": True,
        "evidence_source": "hbui_js",
        "evidence_symbol": "Dropdown backdrop scrim dismiss (no soundEffectPressed)",
        "evidence_needle": "soundEffectPressed:null!=f?f:ue.press",
        "rationale": "Clicking outside an open Dropdown menu dismisses it silently (`sound_id=null`).",
    },
    # --- 7. Containers & Resource/Behavior Pack Lists ---
    {
        "control_id": "ore_accordion",
        "control_family": "container",
        "trigger_edge": "press_up",
        "sound_id": "random.click",
        "disabled_silent": True,
        "repeat_select_silent": False,
        "cancel_silent": True,
        "evidence_source": "hbui_js",
        "evidence_symbol": "Accordion RO / NO (vanilla.sound.neutral.expand / contract = random.click)",
        "evidence_needle": 'contract:"random.click",expand:"random.click"',
        "rationale": "Expanding or collapsing an Accordion header (`已拥有`) plays `random.click` (`expand`/`contract`).",
    },
    {
        "control_id": "pack_row_header",
        "control_family": "container",
        "trigger_edge": "press_up",
        "sound_id": "random.click",
        "disabled_silent": True,
        "repeat_select_silent": False,
        "cancel_silent": True,
        "evidence_source": "hbui_js",
        "evidence_symbol": "ResourcePackRow QV.Action (soundEffectPressed:Ne -> random.click)",
        "evidence_needle": "soundEffectPressed:Ne",
        "rationale": "Clicking a Resource/Behavior pack row header to expand/collapse details plays `random.click`.",
    },
    {
        "control_id": "pack_reorder_handle",
        "control_family": "container",
        "trigger_edge": "press_up",
        "sound_id": "random.click",
        "disabled_silent": True,
        "repeat_select_silent": False,
        "cancel_silent": True,
        "evidence_source": "hbui_js",
        "evidence_symbol": "ResourcePackRow reorder button (soundEffectPressed:xe.lift -> vanilla.sound.neutral.lift)",
        "evidence_needle": "soundEffectPressed:xe.lift",
        "rationale": "Pack priority reorder handle (`pack-reorder-*`) uses `vanilla.sound.neutral.lift` (`random.click`).",
    },
    # --- 8. Inputs & SearchBar ---
    {
        "control_id": "ore_searchbar_clear",
        "control_family": "input",
        "trigger_edge": "press_up",
        "sound_id": "random.click",
        "disabled_silent": True,
        "repeat_select_silent": False,
        "cancel_silent": True,
        "evidence_source": "hbui_js",
        "evidence_symbol": "BaseTextField clear button (e74df34bbe84aa7bb133 / CloseButton)",
        "evidence_needle": "e74df34bbe84aa7bb133",
        "rationale": "Clicking the SearchBar clear (`X`) button clears query and plays `random.click` once.",
    },
    {
        "control_id": "ore_textfield_reject",
        "control_family": "input",
        "trigger_edge": "press_down",
        "sound_id": "ui.reject",
        "disabled_silent": True,
        "repeat_select_silent": False,
        "cancel_silent": True,
        "evidence_source": "hbui_js",
        "evidence_symbol": 'vanilla.sound.neutral.reject = "ui.reject"',
        "evidence_needle": 'reject:"ui.reject"',
        "rationale": "Official vanilla theme binds invalid/rejected input feedback to `ui.reject` (`note.bass` FSB).",
    },
    # --- 9. Overlays (Drawer & Modal) ---
    {
        "control_id": "ore_drawer_open",
        "control_family": "overlay",
        "trigger_edge": "open",
        "sound_id": "ui.drawer_open",
        "disabled_silent": True,
        "repeat_select_silent": True,
        "cancel_silent": True,
        "evidence_source": "hbui_js",
        "evidence_symbol": 'Drawer zS (<zS eventName="ui.drawer_open" autoplay={p}/>)',
        "evidence_needle": 'eventName:"ui.drawer_open"',
        "rationale": "Opening the Social Drawer plays `ui.drawer_open` once on open edge (`disabled: b` suppresses when disabled/muted).",
    },
    {
        "control_id": "ore_drawer_close",
        "control_family": "overlay",
        "trigger_edge": "close",
        "sound_id": "ui.drawer_close",
        "disabled_silent": True,
        "repeat_select_silent": True,
        "cancel_silent": True,
        "evidence_source": "hbui_js",
        "evidence_symbol": 'Drawer zS (<zS eventName="ui.drawer_close" autoplay={!p}/>)',
        "evidence_needle": 'eventName:"ui.drawer_close"',
        "rationale": "Closing the Social Drawer (via close button, scrim click, or Esc) plays `ui.drawer_close` once on close edge.",
    },
    {
        "control_id": "ore_modal_scrim",
        "control_family": "overlay",
        "trigger_edge": "press_up",
        "sound_id": None,
        "disabled_silent": True,
        "repeat_select_silent": False,
        "cancel_silent": True,
        "evidence_source": "hbui_js",
        "evidence_symbol": "Modal overlay scrim (OreTouchShield sound=None)",
        "evidence_needle": 'testId:"closeModalTestId"',
        "rationale": "Clicking a Modal's darkened scrim dismisses the modal silently without playing a duplicate button click.",
    },
    # --- 10. Notifications (Toast & Snackbar) ---
    {
        "control_id": "ore_toast",
        "control_family": "notification",
        "trigger_edge": "show",
        "sound_id": "random.toast",
        "disabled_silent": True,
        "repeat_select_silent": False,
        "cancel_silent": True,
        "evidence_source": "toast_screen_json",
        "evidence_symbol": "vanilla/ui/toast_screen.json#popup + UI_SOUND_FSB_MAP['random.toast']",
        "evidence_needle": '"popup@common.input_panel"',
        "rationale": "Top-middle Bedrock system notification popup (`toast_screen.json#popup`) plays `random.toast` once when shown.",
    },
    {
        "control_id": "ore_snackbar",
        "control_family": "notification",
        "trigger_edge": "show",
        "sound_id": "random.toast",
        "disabled_silent": True,
        "repeat_select_silent": False,
        "cancel_silent": True,
        "evidence_source": "toast_screen_json",
        "evidence_symbol": "ToastManager::_showNewToast @ 0x184dd90..0x184e229 + vanilla/ui/toast_screen.json#snackbar",
        "evidence_needle": '"snackbar":',
        "rationale": "Bedrock 1.26.71 ToastManager::_showNewToast (0x184e186) plays `random.toast` (1.0, 1.0) for all non-RecipeUnlock toasts including bottom-center snackbar (type 0xe).",
    },
    # --- 11. Hover Edge Policy ---
    {
        "control_id": "vanilla_control_hover",
        "control_family": "button",
        "trigger_edge": "hover_in",
        "sound_id": None,
        "disabled_silent": True,
        "repeat_select_silent": True,
        "cancel_silent": True,
        "evidence_source": "hbui_js",
        "evidence_symbol": "yL vanilla sound collection (no hover sound defined; soundEffectHovered undefined)",
        "evidence_needle": 'id:"vanilla",sound:{neutral:{reject:"ui.reject"',
        "rationale": "Official Bedrock 1.26.71 `vanilla` theme defines zero hover sounds (`soundEffectHovered` unset); pointer hover-in is strictly silent across all Checkpoint A controls.",
    },
]


# ---------------------------------------------------------------------------
# Source Parsers
# ---------------------------------------------------------------------------
def resolve_official_hbui_js(hbui_dir: Path, js_override: Optional[Path]) -> Path:
    if js_override is not None:
        return js_override
    cands = sorted(p for p in hbui_dir.glob("index-*.js") if not p.name.endswith(".LICENSE.txt"))
    if not cands:
        raise FileNotFoundError(f"No index-*.js found under {hbui_dir}")
    return cands[0]


def parse_js_sound_collections(js_text: str) -> Dict[str, Any]:
    """Extract live `Hl({id:"...", sound:{...}})` sound maps from official `index-*.js`."""
    collections: Dict[str, Any] = {}
    for m in re.finditer(r'Hl\(\{id:"([^"]+)",sound:\{', js_text):
        cid = m.group(1)
        brace_start = m.end() - 1
        depth = 0
        pos = brace_start
        n = len(js_text)
        while pos < n:
            ch = js_text[pos]
            if ch == "{":
                depth += 1
            elif ch == "}":
                depth -= 1
                if depth == 0:
                    break
            pos += 1
        raw_obj = js_text[brace_start : pos + 1]
        # Convert JS unquoted keys to valid JSON keys
        json_like = re.sub(r'([{\s,])([A-Za-z_][A-Za-z0-9_]*)\s*:', r'\1"\2":', raw_obj)
        collections[cid] = json.loads(json_like)
    return collections


def extract_all_js_sound_ids(js_text: str) -> List[str]:
    found = set(re.findall(r'["\']((?:random|ui|note)\.[a-z0-9_.]+)["\']', js_text))
    return sorted(found)


def parse_offline_fsb_map(server_py_path: Path) -> Dict[str, str]:
    if not server_py_path.is_file():
        return {}
    text = server_py_path.read_text(encoding="utf-8")
    m = re.search(r"UI_SOUND_FSB_MAP\s*=\s*(\{[\s\S]*?\n\})", text)
    if not m:
        return {}
    return dict(ast.literal_eval(m.group(1)))


def parse_oreui_sounds_manifest(manifest_py_path: Path) -> Dict[str, Dict[str, Any]]:
    text = manifest_py_path.read_text(encoding="utf-8")
    m = re.search(r"UI_SOUNDS\s*=\s*(\{[\s\S]*?\n\})", text)
    if not m:
        raise RuntimeError(f"Could not parse UI_SOUNDS dict from {manifest_py_path}")
    return dict(ast.literal_eval(m.group(1)))


def parse_sound_definitions(sound_defs_path: Path) -> Dict[str, Any]:
    data = json.loads(sound_defs_path.read_text(encoding="utf-8"))
    return dict(data.get("sound_definitions") or {})


def extract_evidence_snippet(text: str, needle: str, source_name: str, symbol: str, rationale: str) -> Dict[str, Any]:
    pos = text.find(needle)
    if pos == -1:
        raise RuntimeError(f"Official source evidence needle {needle!r} not found in {source_name}!")
    snippet = text[max(0, pos - 40) : min(len(text), pos + len(needle) + 80)].replace("\r", "").replace("\n", " ")
    return {
        "source_file": source_name,
        "symbol": symbol,
        "offset": pos,
        "needle": needle,
        "snippet": snippet,
        "rationale": rationale,
    }


# ---------------------------------------------------------------------------
# Manifest Builder & Strict `--check` Validator
# ---------------------------------------------------------------------------
def build_manifest(
    js_path: Path,
    toast_path: Path,
    sound_defs_path: Path,
    sounds_manifest_py: Path,
    offline_server_py: Path,
) -> Dict[str, Any]:
    js_text = js_path.read_text(encoding="utf-8")
    toast_text = toast_path.read_text(encoding="utf-8")
    collections = parse_js_sound_collections(js_text)
    js_sound_ids = extract_all_js_sound_ids(js_text)
    sound_defs = parse_sound_definitions(sound_defs_path)
    ui_sounds = parse_oreui_sounds_manifest(sounds_manifest_py)
    fsb_map = parse_offline_fsb_map(offline_server_py)

    # Verify every sound ID in official `index-*.js` is classified
    unmapped_js_ids = [sid for sid in js_sound_ids if sid not in OFFICIAL_JS_SOUND_SCOPE]

    # Build verified sound_registry for all Checkpoint A sound IDs
    referenced_sound_ids = sorted(
        {r["sound_id"] for r in CHECKPOINT_A_AUDIO_RULES if r["sound_id"] is not None}
    )
    sound_registry: Dict[str, Dict[str, Any]] = {}
    for sid in referenced_sound_ids:
        spec = ui_sounds.get(sid)
        if spec is None:
            raise RuntimeError(f"Sound ID {sid!r} missing from {sounds_manifest_py}")
        base_key = str(spec["base"])
        channels = list(spec["channels"])
        defs_ok = base_key in sound_defs and all(ch in sound_defs for ch in channels)
        single_pass_ok = defs_ok and all(
            float((sound_defs[ch].get("sounds") or [{}])[0].get("volume", 0.0)) == 1.0
            and (sound_defs[ch].get("sounds") or [{}])[0].get("stream") is False
            for ch in [base_key] + channels
        )
        sound_registry[sid] = {
            "sound_id": sid,
            "resource_pack_base": base_key,
            "channels": channels,
            "channel_count": len(channels),
            "calibrated_volume": float(spec["volume"]),
            "calibrated_pitch": float(spec["pitch"]),
            "fallback": str(spec["fallback"]),
            "official_fsb_path": fsb_map.get(sid),
            "verified_in_sound_definitions": defs_ok,
            "verified_single_pass_json": single_pass_ok,
        }

    rules_out: List[Dict[str, Any]] = []
    for raw in CHECKPOINT_A_AUDIO_RULES:
        sid = raw["sound_id"]
        reg = sound_registry.get(sid) if sid is not None else None
        if raw["evidence_source"] == "hbui_js":
            ev = extract_evidence_snippet(
                js_text, raw["evidence_needle"], js_path.name, raw["evidence_symbol"], raw["rationale"]
            )
        elif raw["evidence_source"] == "toast_screen_json":
            ev = extract_evidence_snippet(
                toast_text, raw["evidence_needle"], "vanilla/ui/toast_screen.json", raw["evidence_symbol"], raw["rationale"]
            )
        else:
            raise ValueError(f"Unknown evidence_source: {raw['evidence_source']!r}")

        rules_out.append({
            "control_id": raw["control_id"],
            "control_family": raw["control_family"],
            "trigger_edge": raw["trigger_edge"],
            "sound_id": sid,
            "expected_count_per_trigger": 0 if sid is None else 1,
            "calibrated_volume": reg["calibrated_volume"] if reg else None,
            "calibrated_pitch": reg["calibrated_pitch"] if reg else None,
            "resource_pack_base": reg["resource_pack_base"] if reg else None,
            "disabled_silent": bool(raw["disabled_silent"]),
            "repeat_select_silent": bool(raw["repeat_select_silent"]),
            "cancel_silent": bool(raw["cancel_silent"]),
            "source_evidence": ev,
        })

    audible_count = sum(1 for r in rules_out if r["sound_id"] is not None)
    silent_count = sum(1 for r in rules_out if r["sound_id"] is None)

    return {
        "schema_version": "1.0",
        "bedrock_version": "1.26.71",
        "netease_version": "3.11.0.499929",
        "sources": {
            "hbui_js": js_path.name,
            "toast_screen_json": "vanilla/ui/toast_screen.json",
            "sound_definitions_json": "resource_pack/sounds/sound_definitions.json",
            "sounds_manifest_py": "oreui/tokens/sounds_manifest.py",
            "offline_server_py": "offline/server/server.py",
        },
        "official_sound_collections": {
            k: collections[k] for k in sorted(collections.keys()) if k in ("vanilla", "realms")
        },
        "official_js_sound_ids": js_sound_ids,
        "official_js_sound_scope": {sid: OFFICIAL_JS_SOUND_SCOPE.get(sid, "UNMAPPED") for sid in js_sound_ids},
        "sound_registry": sound_registry,
        "summary": {
            "total_rules": len(rules_out),
            "audible_rules_count": audible_count,
            "silent_rules_count": silent_count,
            "unique_sound_ids": referenced_sound_ids,
            "official_js_sound_ids_count": len(js_sound_ids),
            "unmapped_js_sound_ids_count": len(unmapped_js_ids),
            "all_sound_definitions_verified": all(
                v["verified_in_sound_definitions"] and v["verified_single_pass_json"]
                for v in sound_registry.values()
            ),
        },
        "rules": rules_out,
    }


def validate_manifest(manifest: Dict[str, Any], on_disk_path: Optional[Path] = None) -> List[str]:
    """Return list of hard gate errors; empty list means 100% PASS."""
    errors: List[str] = []
    rules = manifest.get("rules") or []
    if not rules:
        errors.append("Audio manifest contains zero rules.")
        return errors

    # 1. Verify all official JS sound IDs are mapped
    for sid, scope in (manifest.get("official_js_sound_scope") or {}).items():
        if scope == "UNMAPPED":
            errors.append(f"Unmapped official JS sound ID: {sid!r} — classify it in extract_audio_manifest.py!")
        elif scope == "checkpoint_a":
            if sid not in (manifest.get("sound_registry") or {}):
                errors.append(f"Checkpoint A official JS sound ID {sid!r} is missing from sound_registry/rules!")

    # 2. Verify sound_registry backing
    sreg = manifest.get("sound_registry") or {}
    for sid, meta in sreg.items():
        if not meta.get("verified_in_sound_definitions"):
            errors.append(f"Sound ID {sid!r} missing base or _0.._3 channels in resource_pack/sounds/sound_definitions.json!")
        if not meta.get("verified_single_pass_json"):
            errors.append(f"Sound ID {sid!r} violates single-pass JSON contract (volume=1.0, stream=false)!")
        if int(meta.get("channel_count", 0)) < 4:
            errors.append(f"Sound ID {sid!r} has <4 round-robin channels!")

    # 3. Verify every rule's schema & invariants
    required_fields = (
        "control_id",
        "control_family",
        "trigger_edge",
        "sound_id",
        "disabled_silent",
        "repeat_select_silent",
        "cancel_silent",
        "source_evidence",
    )
    seen_ids = set()
    for r in rules:
        cid = r.get("control_id", "<missing>")
        if cid in seen_ids:
            errors.append(f"Duplicate control_id: {cid}")
        seen_ids.add(cid)
        for field in required_fields:
            if field not in r:
                errors.append(f"Rule {cid} missing required field {field!r}")
        if r.get("trigger_edge") not in VALID_TRIGGER_EDGES:
            errors.append(f"Rule {cid} has invalid trigger_edge: {r.get('trigger_edge')!r}")
        if r.get("disabled_silent") is not True:
            errors.append(f"Rule {cid} must enforce disabled_silent=true")
        if r.get("cancel_silent") is not True:
            errors.append(f"Rule {cid} must enforce cancel_silent=true")
        sid = r.get("sound_id")
        if sid is not None and sid not in sreg:
            errors.append(f"Rule {cid} references unverified sound_id {sid!r}")
        ev = r.get("source_evidence") or {}
        if not ev.get("source_file") or not ev.get("snippet"):
            errors.append(f"Rule {cid} missing source_evidence snippet!")

    # 4. Verify on-disk parity in --check mode
    if on_disk_path is not None:
        if not on_disk_path.is_file():
            errors.append(f"Expected audio manifest file does not exist on disk: {on_disk_path}")
        else:
            try:
                disk_data = json.loads(on_disk_path.read_text(encoding="utf-8"))
            except Exception as exc:
                errors.append(f"Failed to parse on-disk audio manifest {on_disk_path}: {exc}")
            else:
                if disk_data != manifest:
                    errors.append(
                        f"On-disk {on_disk_path} is stale / out of sync with live official sources! "
                        f"Re-run tools/extract_audio_manifest.py to regenerate."
                    )

    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--hbui-dir", type=Path, default=DEFAULT_HBUI_DIR)
    parser.add_argument("--js", type=Path, default=None, help="Explicit path to official index-*.js")
    parser.add_argument("--toast-json", type=Path, default=DEFAULT_TOAST_JSON)
    parser.add_argument("--sound-defs", type=Path, default=DEFAULT_SOUND_DEFS)
    parser.add_argument("--sounds-manifest-py", type=Path, default=DEFAULT_SOUNDS_MANIFEST_PY)
    parser.add_argument("--offline-server-py", type=Path, default=DEFAULT_OFFLINE_SERVER_PY)
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT_PATH)
    parser.add_argument(
        "--check",
        action="store_true",
        help="Validate live official JS/JSON/sound_definitions and on-disk docs/audio_manifest.json; exit non-zero on drift or error.",
    )
    args = parser.parse_args()

    js_path = resolve_official_hbui_js(args.hbui_dir, args.js)
    manifest = build_manifest(
        js_path,
        args.toast_json,
        args.sound_defs,
        args.sounds_manifest_py,
        args.offline_server_py,
    )

    if args.check:
        errors = validate_manifest(manifest, on_disk_path=args.out)
        if errors:
            for err in errors:
                print(f"[FAIL] {err}", file=sys.stderr)
            return 1
        s = manifest["summary"]
        print(
            f"[PASS] audio_manifest.json verified: {s['total_rules']} rules "
            f"(audible={s['audible_rules_count']}, silent={s['silent_rules_count']}), "
            f"unique_sound_ids={len(s['unique_sound_ids'])}, "
            f"official_js_sound_ids={s['official_js_sound_ids_count']} (unmapped={s['unmapped_js_sound_ids_count']}), "
            f"sound_definitions_verified={s['all_sound_definitions_verified']}"
        )
        return 0

    errors = validate_manifest(manifest, on_disk_path=None)
    if errors:
        for err in errors:
            print(f"[FAIL] {err}", file=sys.stderr)
        return 1

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    s = manifest["summary"]
    print(
        f"[OK] Wrote {args.out}: {s['total_rules']} rules "
        f"(audible={s['audible_rules_count']}, silent={s['silent_rules_count']}), "
        f"unique_sound_ids={len(s['unique_sound_ids'])}, "
        f"official_js_sound_ids={s['official_js_sound_ids_count']} (unmapped={s['unmapped_js_sound_ids_count']})"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
