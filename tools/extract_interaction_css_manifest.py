#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Official Bedrock 1.26.71 CSS Interaction & Animation Static Coverage Guard (Stage 14 — S2).

Parses READ-ONLY official Bedrock 1.26.71 sources:
  1. `D:\\Program\\Minecraft\\data\\gui\\dist\\hbui\\index-*.css`
     (linear O(N) brace/block scan — ZERO backtracking regexes!)
  2. `D:\\Program\\Minecraft\\data\\gui\\dist\\hbui\\index-*.js`
     - Verifies `Qd` runtime state classes (`Il.hovered`, `Il.pressed`, `Il.focused`, `Il.disabled`, `Il.selected`).
     - Dynamically resolves EVERY 20-hex CSS-module class hash passed to `classNameHovered`,
       `classNamePressed`, and `classNameElevatedAndPressed` in `index-*.js`.
     - Extracts JS component/namespace/data-testid context hints for every CSS rule.
  3. Cross-checks every Checkpoint A verifier binding live against:
     - `docs/animation_manifest.json` (`ch3b_test_id`)
     - `.runtime/closed_loop_oracle/hover_pressed/manifest.json` (`hover_pressed_cid`)
     - `.runtime/closed_loop_oracle/hover_field/manifest.json` (`hover_field_id`)

Extracts EVERY CSS rule in `hbui/index-*.css` containing:
  - `:hover` / `.hovered` / dynamically resolved `Qd` hover class hashes
  - `:active` / `.pressed` / dynamically resolved `Qd` pressed class hashes
  - `transition` / `transition-property` / `--transition*`
  - `animation` / `animation-*`
  - `@keyframes`

Writes deterministic `docs/interaction_css_manifest.json` and enforces zero unmapped rules
and zero unbound Checkpoint A rules in `--check` mode.

Usage:
  python -X utf8 tools/extract_interaction_css_manifest.py
  python -X utf8 tools/extract_interaction_css_manifest.py --check
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple

REPO_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_HBUI_DIR = Path(r"D:\Program\Minecraft\data\gui\dist\hbui")
DEFAULT_ANIM_MANIFEST = REPO_ROOT / "docs" / "animation_manifest.json"
DEFAULT_HOVER_PRESSED_MANIFEST = REPO_ROOT / ".runtime" / "closed_loop_oracle" / "hover_pressed" / "manifest.json"
DEFAULT_HOVER_FIELD_MANIFEST = REPO_ROOT / ".runtime" / "closed_loop_oracle" / "hover_field" / "manifest.json"
DEFAULT_OUT_PATH = REPO_ROOT / "docs" / "interaction_css_manifest.json"

ALLOWED_EXPLICIT_RATIONALES = (
    "synced_native_bevel",
    "cohtml_native_focus_only",
    "modal_static_fill_mode_no_keyframes",
)


# ---------------------------------------------------------------------------
# Authoritative Interaction / Animation Classification Registries
# ---------------------------------------------------------------------------
# Every CSS hover / active / Qd-hover-hash / Qd-pressed-hash rule in
# Bedrock 1.26.71 `index-9694a7298a901e20d2f8.css` is explicitly audited below.
# Any newly appearing rule in a future Bedrock bundle fails `--check` explicitly.

INTERACTION_RULE_REGISTRY: Dict[str, Dict[str, Any]] = {
    # --- 1. BaseTextField & ClearButton (Checkpoint A: EditWorld / Settings / Social Search) ---
    ".e522c712a9f1ad2cd632.a3a3e4cd30cffc521dee": {
        "component": "BaseTextField hovered border-image (menus-theme maps hovered == default)",
        "scope": "checkpoint_a",
        "hover_pressed_cid": "ore_textfield_default_hover_focused",
        "hover_field_id": "textfield_row",
        "additional_hover_field_ids": ["searchbar_row"],
        "rationale": "Verified 0px visual hover diff on both OreTextField and OreSearchBar because official menus-theme sets --baseTextFieldHoveredBorderImageSource identical to default.",
    },
    ".a30be7cf93c8325fc9ee:hover,.e74df34bbe84aa7bb133:hover": {
        "component": "BaseTextField/SearchBar Clear Button (:hover background-color)",
        "scope": "checkpoint_a",
        "hover_pressed_cid": "ore_searchbar_clear",
        "rationale": "SearchBar clear (X) button hover fill (--baseTextFieldClearButtonHoverBackgroundColor = #48494a).",
    },
    ".a30be7cf93c8325fc9ee:active,.e74df34bbe84aa7bb133:active": {
        "component": "BaseTextField/SearchBar Clear Button (:active background-color)",
        "scope": "checkpoint_a",
        "hover_pressed_cid": "ore_searchbar_clear",
        "rationale": "SearchBar clear (X) button pressed fill (--baseTextFieldClearButtonPressedBackgroundColor = #242425).",
    },
    # --- 2. Elevated Pressable Buttons Lg / Mg (_g, Checkpoint A: Primary/Destructive/Realms/Dropdown/CloseDark) ---
    ".d82e5d78a22cf3c330e3": {
        "component": "Elevated Pressable Button Lg.elevatedAndPressed (2px press sink margin-top:0.4rem)",
        "scope": "checkpoint_a",
        "hover_pressed_cid": "btn_primary",
        "explicit_rationale": "synced_native_bevel",
        "rationale": "2px button face depression on press across Primary/Destructive/Realms/Dropdown/CloseDark buttons, verified by Ch4 hover_pressed ROI oracle.",
    },
    ".d82e5d78a22cf3c330e3.eda16dccc59b819e5216:before": {
        "component": "Elevated Pressable Button Lg.elevatedAndPressed focus ring :before top:-0.6rem",
        "scope": "checkpoint_a",
        "hover_pressed_cid": "btn_primary",
        "explicit_rationale": "cohtml_native_focus_only",
        "rationale": "CoHTML keyboard/gamepad focus outline pseudo-element vertical offset when elevated button is pressed.",
    },
    ".f788ea777bcda202844a.d0af48e73c5124b65356": {
        "component": "Elevated Pressable Box Mg.box.elevatedAndPressed (margin-top:0;padding-bottom:0)",
        "scope": "checkpoint_a",
        "hover_pressed_cid": "btn_primary",
        "explicit_rationale": "synced_native_bevel",
        "rationale": "Collapses bottom 2px shadow padding when elevated pressable button is depressed.",
    },
    # --- 3. TabBar FN (Checkpoint A: EditWorld Resource/Behavior Packs & Social Drawer People/Party) ---
    ".caa7713b620a56fca5ba": {
        "component": "TabBar FN pressed/selected tab geometry (height:4.4rem;margin-top:0.4rem)",
        "scope": "checkpoint_a",
        "hover_pressed_cid": "ore_tab_unselected",
        "rationale": "Depressed geometry for pressed/active tabs in Resource Packs (活跃/可用) and Social Drawer (People/Party).",
    },
    ".caa7713b620a56fca5ba:before": {
        "component": "TabBar FN pressed tab focus ring :before top:-0.6rem",
        "scope": "checkpoint_a",
        "hover_pressed_cid": "ore_tab_unselected",
        "explicit_rationale": "cohtml_native_focus_only",
        "rationale": "CoHTML keyboard/gamepad focus ring offset on pressed TabBar tab.",
    },
    ".caa7713b620a56fca5ba .cba4a8c02e1eb1bb379d": {
        "component": "TabBar FN pressed tab bottom bevel shadow collapse (height:0)",
        "scope": "checkpoint_a",
        "hover_pressed_cid": "ore_tab_unselected",
        "explicit_rationale": "synced_native_bevel",
        "rationale": "Collapses bottom shadow strip when TabBar tab is pressed or selected.",
    },
    ".caa7713b620a56fca5ba.ce00fc8d9ffe2e7c81a7": {
        "component": "TabBar FN condensed pressed tab height (--tabBarTabPressedCondensedHeight)",
        "scope": "checkpoint_a",
        "hover_pressed_cid": "ore_tab_social_unselected",
        "rationale": "Condensed tab bar pressed height used in Social Drawer sub-tabs.",
    },
    # --- 4. ListItem pW.Action & pW.AdditionalAction (Checkpoint A: Social Drawer PlayerListItem & Settings Storage) ---
    ".b99e3e2641b6ec1d1b97": {
        "component": "ListItem pW.Action hovered border-image (Social Drawer PlayerListItem & Settings StorageListItem)",
        "scope": "checkpoint_a",
        "hover_field_id": "social_player_row",
        "rationale": "Hover border-image on Social Drawer player rows (main_card_area) and Storage list rows.",
    },
    ".fb5a7e49fd3999ea4689": {
        "component": "ListItem pW.Action pressed border-image (Social Drawer PlayerListItem & Settings StorageListItem)",
        "scope": "checkpoint_a",
        "hover_field_id": "social_player_row",
        "explicit_rationale": "synced_native_bevel",
        "rationale": "Pressed border-image on Social Drawer player rows & Storage list rows (pack_cell / listItemAction pressed skin).",
    },
    ".fb5a7e49fd3999ea4689.e4aea6f276b14dbd815a": {
        "component": "ListItem pW.Action pressed+focused border-image",
        "scope": "checkpoint_a",
        "hover_field_id": "social_player_row",
        "explicit_rationale": "cohtml_native_focus_only",
        "rationale": "Combined pressed+focused border-image for keyboard/gamepad focus on ListItem.Action.",
    },
    ".a46c9c508fa10b5f4b3a": {
        "component": "ListItem pW.AdditionalAction hovered border-image (Social Drawer '...' options & Storage info btn)",
        "scope": "checkpoint_a",
        "hover_field_id": "social_player_row",
        "rationale": "Independent hover border-image on trailing ListItem.AdditionalAction button (options_btn_area).",
    },
    ".b7e39eb98ff9a554de72": {
        "component": "ListItem pW.AdditionalAction pressed border-image",
        "scope": "checkpoint_a",
        "hover_field_id": "social_player_row",
        "explicit_rationale": "synced_native_bevel",
        "rationale": "Pressed border-image on trailing ListItem.AdditionalAction button (Social Drawer '...' options & Storage info).",
    },
    ".b7e39eb98ff9a554de72.d5e5c62108db80f870ee": {
        "component": "ListItem pW.AdditionalAction pressed+focused border-image",
        "scope": "checkpoint_a",
        "hover_field_id": "social_player_row",
        "explicit_rationale": "cohtml_native_focus_only",
        "rationale": "Combined pressed+focused border-image for keyboard/gamepad focus on ListItem.AdditionalAction.",
    },
    # --- 5. SegmentedControl / Toggle GX (Checkpoint A: Gamemode, Difficulty, Camera, SimDist) ---
    ".f14f117a42c5071db91e.cb9a650d07add0199a8e,.f14f117a42c5071db91e.cb9a650d07add0199a8e.a6ef07179d77c13d8638": {
        "component": "Toggle / SegmentedControl GX pressed/selected margin-top:0.4rem",
        "scope": "checkpoint_a",
        "hover_pressed_cid": "ore_segmented_unselected",
        "rationale": "2px pressed/selected face depression in OreSegmentedControl (生存/创造, Difficulty, Camera, etc.).",
    },
    ".f14f117a42c5071db91e.cb9a650d07add0199a8e:before": {
        "component": "Toggle / SegmentedControl GX pressed focus ring :before top:-0.6rem",
        "scope": "checkpoint_a",
        "hover_pressed_cid": "ore_segmented_unselected",
        "explicit_rationale": "cohtml_native_focus_only",
        "rationale": "CoHTML keyboard/gamepad focus ring vertical offset on pressed/selected segment.",
    },
    ".cb9a650d07add0199a8e .da157b4b552e316102c4,.f8d18fda1c6266b97b7d .da157b4b552e316102c4": {
        "component": "Toggle / SegmentedControl GX pressed/disabled bottom shadow collapse (height:0)",
        "scope": "checkpoint_a",
        "hover_pressed_cid": "ore_segmented_unselected",
        "explicit_rationale": "synced_native_bevel",
        "rationale": "Collapses segment bottom shadow lip when pressed, selected, or disabled.",
    },
    # --- 6. Settings Elevated / Flat Pressable rme & AsyncModal (Checkpoint A: Settings panel buttons) ---
    ".ea177ddf9570a0b9e479.a07f74aeedffd32d6036.aa774b05edc36b6b9cad": {
        "component": "Settings Pressable rme elevated pressed margin-top:0",
        "scope": "checkpoint_a",
        "hover_pressed_cid": "btn_secondary",
        "explicit_rationale": "synced_native_bevel",
        "rationale": "Settings panel button (校准 / 重置为默认) elevated pressed margin reset synced to native bevel.",
    },
    ".a90d04dbb91482f6457f.f6ba3f4896db233fd003": {
        "component": "Settings Pressable rme neutral flat hovered border-image",
        "scope": "checkpoint_a",
        "hover_pressed_cid": "btn_secondary",
        "rationale": "Settings rme neutral flat hover border-image variant (shared OreButton neutral hover skin).",
    },
    ".a90d04dbb91482f6457f.aa774b05edc36b6b9cad": {
        "component": "Settings Pressable rme neutral flat pressed border-image",
        "scope": "checkpoint_a",
        "hover_pressed_cid": "btn_secondary",
        "rationale": "Settings rme neutral flat pressed border-image variant (shared OreButton neutral pressed skin).",
    },
    ".a90d04dbb91482f6457f.a07f74aeedffd32d6036.f6ba3f4896db233fd003": {
        "component": "Settings Pressable rme neutral elevated hovered border-image",
        "scope": "checkpoint_a",
        "hover_pressed_cid": "btn_secondary",
        "rationale": "Settings rme neutral elevated hover border-image variant.",
    },
    ".a90d04dbb91482f6457f.a07f74aeedffd32d6036.aa774b05edc36b6b9cad": {
        "component": "Settings Pressable rme neutral elevated pressed border-image",
        "scope": "checkpoint_a",
        "hover_pressed_cid": "btn_secondary",
        "rationale": "Settings rme neutral elevated pressed border-image variant.",
    },
    ".f53db75c249a35c47258.f6ba3f4896db233fd003": {
        "component": "Settings Pressable rme primary flat hovered border-image",
        "scope": "checkpoint_a",
        "hover_pressed_cid": "btn_primary",
        "rationale": "Settings rme primary flat hover border-image variant (shared OreButton primary hover skin).",
    },
    ".f53db75c249a35c47258.aa774b05edc36b6b9cad": {
        "component": "Settings Pressable rme primary flat pressed border-image",
        "scope": "checkpoint_a",
        "hover_pressed_cid": "btn_primary",
        "rationale": "Settings rme primary flat pressed border-image variant.",
    },
    ".f53db75c249a35c47258.a07f74aeedffd32d6036.f6ba3f4896db233fd003": {
        "component": "Settings Pressable rme primary elevated hovered border-image",
        "scope": "checkpoint_a",
        "hover_pressed_cid": "btn_primary",
        "rationale": "Settings rme primary elevated hover border-image variant.",
    },
    ".f53db75c249a35c47258.a07f74aeedffd32d6036.aa774b05edc36b6b9cad": {
        "component": "Settings Pressable rme primary elevated pressed border-image",
        "scope": "checkpoint_a",
        "hover_pressed_cid": "btn_primary",
        "rationale": "Settings rme primary elevated pressed border-image variant.",
    },
    ".ebc4cea261e004d136e0.f6ba3f4896db233fd003": {
        "component": "Settings Pressable rme secondary flat hovered border-image",
        "scope": "checkpoint_a",
        "hover_pressed_cid": "btn_secondary",
        "rationale": "Settings rme secondary flat hover border-image variant.",
    },
    ".ebc4cea261e004d136e0.aa774b05edc36b6b9cad": {
        "component": "Settings Pressable rme secondary flat pressed border-image",
        "scope": "checkpoint_a",
        "hover_pressed_cid": "btn_secondary",
        "rationale": "Settings rme secondary flat pressed border-image variant.",
    },
    ".ebc4cea261e004d136e0.a07f74aeedffd32d6036.f6ba3f4896db233fd003": {
        "component": "Settings Pressable rme secondary elevated hovered border-image (校准 / 重置为默认)",
        "scope": "checkpoint_a",
        "hover_pressed_cid": "btn_secondary",
        "rationale": "Directly observed on Settings Video `校准` (btn_secondary) hover_pressed ROI oracle.",
    },
    ".ebc4cea261e004d136e0.a07f74aeedffd32d6036.aa774b05edc36b6b9cad": {
        "component": "Settings Pressable rme secondary elevated pressed border-image (校准 / 重置为默认)",
        "scope": "checkpoint_a",
        "hover_pressed_cid": "btn_secondary",
        "rationale": "Directly observed on Settings Video `校准` (btn_secondary) hover_pressed ROI oracle.",
    },
    ".c7015fa149236aafd1d4.f6ba3f4896db233fd003": {
        "component": "Settings Pressable rme destructive flat hovered border-image",
        "scope": "checkpoint_a",
        "hover_pressed_cid": "btn_destructive",
        "rationale": "Settings rme destructive flat hover border-image variant.",
    },
    ".c7015fa149236aafd1d4.aa774b05edc36b6b9cad": {
        "component": "Settings Pressable rme destructive flat pressed border-image",
        "scope": "checkpoint_a",
        "hover_pressed_cid": "btn_destructive",
        "rationale": "Settings rme destructive flat pressed border-image variant.",
    },
    ".c7015fa149236aafd1d4.a07f74aeedffd32d6036.f6ba3f4896db233fd003": {
        "component": "Settings Pressable rme destructive elevated hovered border-image",
        "scope": "checkpoint_a",
        "hover_pressed_cid": "btn_destructive",
        "rationale": "Settings rme destructive elevated hover border-image variant.",
    },
    ".c7015fa149236aafd1d4.a07f74aeedffd32d6036.aa774b05edc36b6b9cad": {
        "component": "Settings Pressable rme destructive elevated pressed border-image",
        "scope": "checkpoint_a",
        "hover_pressed_cid": "btn_destructive",
        "rationale": "Settings rme destructive elevated pressed border-image variant.",
    },
    ".fd8049c9b3a9b9388402": {
        "component": "Settings rme button wrapper pressed height:4.4rem (fe33d705 / async-modal-cancel-button)",
        "scope": "checkpoint_a",
        "hover_pressed_cid": "btn_secondary",
        "explicit_rationale": "synced_native_bevel",
        "rationale": "Collapses 4.8rem elevated Settings/AsyncModal button height to 4.4rem (-2px) on press.",
    },
    # --- 7. Out-of-Scope Components (explicit JS evidence) ---
    ".af6ad01c65ecda6576cd.dcb274811c2195fa6287>.f57ec2e97674c0e073c4": {
        "component": "ButtonIcon.Keyboard OE clickable input-legend glyph hover (top:-0.4rem)",
        "scope": "out_of_scope",
        "rationale": "Clickable bottom keyboard/gamepad input legend bar (LE) — not rendered in Checkpoint A PC mouse UI.",
    },
    ".af6ad01c65ecda6576cd.c88a1db8c444e2b461d6>.f57ec2e97674c0e073c4": {
        "component": "ButtonIcon.Keyboard OE clickable input-legend glyph pressed (top:0.2rem)",
        "scope": "out_of_scope",
        "rationale": "Clickable bottom keyboard/gamepad input legend bar (LE) — not rendered in Checkpoint A PC mouse UI.",
    },
    ".f480724ed45949a793b8": {
        "component": "SocialDrawerChat ChatRail TabBar kB/IB hovered border-image",
        "scope": "out_of_scope",
        "rationale": "Party/Realm ChatRail tab bar (SocialDrawerChat) — disabled/unmounted in Checkpoint A Social Drawer.",
    },
    ".e2ef666410de8f4c5ef5": {
        "component": "SocialDrawerChat ChatRail TabBar kB/IB pressed border-image",
        "scope": "out_of_scope",
        "rationale": "Party/Realm ChatRail tab bar (SocialDrawerChat) — disabled/unmounted in Checkpoint A Social Drawer.",
    },
    ".e2ef666410de8f4c5ef5.c7d53cc2e61eee28ceec": {
        "component": "SocialDrawerChat ChatRail TabBar kB/IB pressed+focused border-image",
        "scope": "out_of_scope",
        "rationale": "Party/Realm ChatRail tab bar (SocialDrawerChat) — disabled/unmounted in Checkpoint A Social Drawer.",
    },
    ".e2ef666410de8f4c5ef5.c7d53cc2e61eee28ceec .e4243f56d98d2451f320": {
        "component": "SocialDrawerChat ChatRail TabBar kB/IB pressed+focused indicator offset",
        "scope": "out_of_scope",
        "rationale": "Party/Realm ChatRail tab bar (SocialDrawerChat) — disabled/unmounted in Checkpoint A Social Drawer.",
    },
    ".ec9b392c07ed5cf6ab91.a7ae4600c828be4684d8": {
        "component": "Card wV pressed transform:translate(0) (Achievements/Screenshots/MainMenu/Servers/Realms/Marketplace/SeedTemplates)",
        "scope": "out_of_scope",
        "rationale": "Card wV is never mounted on any Checkpoint A route (only Achievements, Profile Screenshots, MainMenu, Servers, Realms, Marketplace, SeedTemplates).",
    },
    ".ec9b392c07ed5cf6ab91.a7ae4600c828be4684d8.ec1b636e23f3e7fd590d": {
        "component": "Card wV elevated pressed margin-top:0.4rem",
        "scope": "out_of_scope",
        "rationale": "Card wV is outside Checkpoint A routes.",
    },
    ".ec9b392c07ed5cf6ab91.a7ae4600c828be4684d8.ec1b636e23f3e7fd590d~.c5ea9c5c22d25fa54165": {
        "component": "Card wV elevated pressed sibling drop-shadow top:0.4rem",
        "scope": "out_of_scope",
        "rationale": "Card wV is outside Checkpoint A routes.",
    },
    ".a7ae4600c828be4684d8 .d78224c3fee2aec8ab8f": {
        "component": "Card wV pressed inner shadow collapse (height:0rem)",
        "scope": "out_of_scope",
        "rationale": "Card wV is outside Checkpoint A routes.",
    },
    ".a7ae4600c828be4684d8 .ea49ef6ae9d367b4b0ca": {
        "component": "Card wV pressed bottom spacer (height:0.4rem)",
        "scope": "out_of_scope",
        "rationale": "Card wV is outside Checkpoint A routes.",
    },
    ".a7ae4600c828be4684d8.ec1b636e23f3e7fd590d .ea49ef6ae9d367b4b0ca": {
        "component": "Card wV elevated pressed bottom spacer collapse (height:0rem)",
        "scope": "out_of_scope",
        "rationale": "Card wV is outside Checkpoint A routes.",
    },
    ".bbb1d9190cfcad51d50c": {
        "component": "Patchnote narration focusable block hovered (cursor:default)",
        "scope": "out_of_scope",
        "rationale": "Only mounted on /patch-notes route (outside Checkpoint A).",
    },
    "div.e6f8bca39fecc4a0f88e.b3ace28413bf3b73306b": {
        "component": "NewPlayerPathRoute.CharacterSelector zZ.thumbnail pressed",
        "scope": "out_of_scope",
        "rationale": "Only mounted on /new-player-path CharacterSelector route (outside Checkpoint A).",
    },
    ".b3ace28413bf3b73306b .cfec8334ec7613f05e1d": {
        "component": "NewPlayerPathRoute.CharacterSelector zZ pressed edge collapse",
        "scope": "out_of_scope",
        "rationale": "Only mounted on /new-player-path CharacterSelector route (outside Checkpoint A).",
    },
    ".b3ace28413bf3b73306b .a3cc8b73898d799088f0": {
        "component": "NewPlayerPathRoute.CharacterSelector zZ pressed reflection border",
        "scope": "out_of_scope",
        "rationale": "Only mounted on /new-player-path CharacterSelector route (outside Checkpoint A).",
    },
    ".f829fe742a82bfafedb3": {
        "component": "Play Screen TabBar Lte/Fte hovered border-image (play-screen-tab-bar-all/realms/servers)",
        "scope": "out_of_scope",
        "rationale": "Only mounted on /play Worlds/Realms/Servers screen (outside Checkpoint A).",
    },
    ".bf34fed5b5baf36da417": {
        "component": "Play Screen TabBar Lte/Fte pressed border-image",
        "scope": "out_of_scope",
        "rationale": "Only mounted on /play Worlds/Realms/Servers screen (outside Checkpoint A).",
    },
    ".bf34fed5b5baf36da417.edad1e6828925bfd551b": {
        "component": "Play Screen TabBar Lte/Fte pressed+focused border-image",
        "scope": "out_of_scope",
        "rationale": "Only mounted on /play Worlds/Realms/Servers screen (outside Checkpoint A).",
    },
    ".bf34fed5b5baf36da417.edad1e6828925bfd551b .f4dcc17cf5bbf89c982f": {
        "component": "Play Screen TabBar Lte/Fte pressed+focused active underline offset",
        "scope": "out_of_scope",
        "rationale": "Only mounted on /play Worlds/Realms/Servers screen (outside Checkpoint A).",
    },
    ".bf34fed5b5baf36da417.c6d539f79d54bd07ac6f": {
        "component": "Play Screen TabBar Lte/Fte condensed pressed height",
        "scope": "out_of_scope",
        "rationale": "Only mounted on /play Worlds/Realms/Servers screen (outside Checkpoint A).",
    },
    ".cd7d17c9fc3d7f0fe172 .df6d6ef948c2dadb865e,.cd7d17c9fc3d7f0fe172.f3b5444ec79ac82f5ef7": {
        "component": "DetailedCard / TemplateCard kse pressed background #313233",
        "scope": "out_of_scope",
        "rationale": "Only mounted on StartFromTemplateRoute / TemplateCard (outside Checkpoint A).",
    },
    ".d01bd84b4838bfb9d7de.e5eaf3b38009873582d6": {
        "component": "DetailedCard / TemplateCard kse.Action hovered border-image",
        "scope": "out_of_scope",
        "rationale": "Only mounted on StartFromTemplateRoute / TemplateCard (outside Checkpoint A).",
    },
    ".d01bd84b4838bfb9d7de.cd7d17c9fc3d7f0fe172": {
        "component": "DetailedCard / TemplateCard kse.Action pressed border-image",
        "scope": "out_of_scope",
        "rationale": "Only mounted on StartFromTemplateRoute / TemplateCard (outside Checkpoint A).",
    },
    ".d01bd84b4838bfb9d7de.cd7d17c9fc3d7f0fe172.b16d6bbf79d611e217b5": {
        "component": "DetailedCard / TemplateCard kse.Action pressed+focused border-image",
        "scope": "out_of_scope",
        "rationale": "Only mounted on StartFromTemplateRoute / TemplateCard (outside Checkpoint A).",
    },
    ".f3b5444ec79ac82f5ef7.e5eaf3b38009873582d6": {
        "component": "DetailedCard / TemplateCard kse.AdditionalAction hovered border-image",
        "scope": "out_of_scope",
        "rationale": "Only mounted on StartFromTemplateRoute / TemplateCard (outside Checkpoint A).",
    },
    ".f3b5444ec79ac82f5ef7.cd7d17c9fc3d7f0fe172": {
        "component": "DetailedCard / TemplateCard kse.AdditionalAction pressed border-image",
        "scope": "out_of_scope",
        "rationale": "Only mounted on StartFromTemplateRoute / TemplateCard (outside Checkpoint A).",
    },
    ".f3b5444ec79ac82f5ef7.cd7d17c9fc3d7f0fe172.b16d6bbf79d611e217b5": {
        "component": "DetailedCard / TemplateCard kse.AdditionalAction pressed+focused border-image",
        "scope": "out_of_scope",
        "rationale": "Only mounted on StartFromTemplateRoute / TemplateCard (outside Checkpoint A).",
    },
    # --- 8. Internal Mojang Dev Debug Overlay (settingsUiDebugQuery.isUiDebugModeEnabled) ---
    ".a59967ed887660e248f0.d7ef52eeb20654e9f680:hover .c57140f454442b24deed": {
        "component": "Settings internal UI debug wrapper cue.infoOnHover (:hover -> visibility:visible)",
        "scope": "out_of_scope",
        "rationale": "Gated by vanilla.menus.settingsUiDebugQuery.isUiDebugModeEnabled (developer debug inspector, inactive in retail Checkpoint A).",
    },
    ".e9764c098d500252f372:hover:after": {
        "component": "Settings internal UI debug depth-0 tint (:hover:after rgba(0,255,255,0.15))",
        "scope": "out_of_scope",
        "rationale": "Gated by settingsUiDebugQuery.isUiDebugModeEnabled (internal debug overlay).",
    },
    ".a0a009a3d6c05544c0df:hover:after": {
        "component": "Settings internal UI debug depth-1 tint (:hover:after rgba(0,204,204,0.15))",
        "scope": "out_of_scope",
        "rationale": "Gated by settingsUiDebugQuery.isUiDebugModeEnabled (internal debug overlay).",
    },
    ".ec0d1efb7c8fe3d63434:hover:after": {
        "component": "Settings internal UI debug depth-2 tint (:hover:after rgba(0,153,153,0.15))",
        "scope": "out_of_scope",
        "rationale": "Gated by settingsUiDebugQuery.isUiDebugModeEnabled (internal debug overlay).",
    },
    ".f9c2b39c3f6e22688f97:hover:after": {
        "component": "Settings internal UI debug depth-3 tint (:hover:after rgba(0,102,102,0.15))",
        "scope": "out_of_scope",
        "rationale": "Gated by settingsUiDebugQuery.isUiDebugModeEnabled (internal debug overlay).",
    },
    ".a8b8aad9e97c28d0cdb2:hover:after": {
        "component": "Settings internal UI debug depth-4 tint (:hover:after rgba(0,51,51,0.15))",
        "scope": "out_of_scope",
        "rationale": "Gated by settingsUiDebugQuery.isUiDebugModeEnabled (internal debug overlay).",
    },
    ".ebbdc47a2dc3822f7c65:after,.ebbdc47a2dc3822f7c65:hover:after": {
        "component": "Settings internal UI debug disableBackground (:hover:after display:none)",
        "scope": "out_of_scope",
        "rationale": "Gated by settingsUiDebugQuery.isUiDebugModeEnabled (internal debug overlay).",
    },
}

# Structural `animation-*` CSS rules whose selector does not directly name a `@keyframes` hash
# (all other `animation:` rules automatically inherit scope & ch3b_test_id from their keyframe in `docs/animation_manifest.json`).
ANIMATION_HELPER_REGISTRY: Dict[str, Dict[str, Any]] = {
    ".d53c2a2f4574a8294e3a,.fcc45c954c024f0f0edc": {
        "component": "Modal overlay/wrapper base class (animation-fill-mode:both, no @keyframes bound)",
        "scope": "checkpoint_a",
        "hover_pressed_cid": "btn_close",
        "explicit_rationale": "modal_static_fill_mode_no_keyframes",
        "rationale": "Modal wrapper/overlay specifies animation-fill-mode:both only; Bedrock 1.26.71 binds zero @keyframes to Checkpoint A modal open/close.",
    },
    ".ae3534ec5c54f25dca8f,.db00f48fecb12aa0056f": {
        "component": "OreSwitch toggleTopOnAnimated/OffAnimated shared timing (250ms step-start forwards)",
        "scope": "checkpoint_a",
        "ch3b_test_id": "OreSwitch_250ms",
        "rationale": "Shared 250ms step-start animation timing for OreSwitch ON/OFF stretch-bounce keyframes.",
    },
    ".f1cf63a33a644e24eafe": {
        "component": "SpriteSheet qO / OreHighlightIcon (animation-fill-mode:forwards)",
        "scope": "checkpoint_a",
        "ch3b_test_id": "OreHighlightIcon_500ms_steps8",
        "rationale": "Holds final spritesheet frame after 500ms steps(8) sidebar glint or Hardcore smoke animation.",
    },
    ".d9e60f04726fb3cdc116": {
        "component": "Settings KeybindCapture Xme chevron shared timing (800ms 400ms alternate infinite steps(2))",
        "scope": "checkpoint_a",
        "ch3b_test_id": "KeybindCapture_Chevron_Anim",
        "rationale": "Shared chevron oscillation timing inherited by .eba88926 and .a7852df8 during keybind capture.",
    },
    ".f50997f179e48cf61853": {
        "component": "WideAnnouncementModal container (animation-fill-mode:both)",
        "scope": "out_of_scope",
        "rationale": "Only mounted on WideAnnouncementModal (marketing/announcement route outside Checkpoint A).",
    },
    ".a8eb62ba271a579c0cb1": {
        "component": "WideAnnouncementModal inner layout (animation-fill-mode:both)",
        "scope": "out_of_scope",
        "rationale": "Only mounted on WideAnnouncementModal (outside Checkpoint A).",
    },
    ".a394ac9f38a76e8154d8": {
        "component": "NewPlayerPathRoute character doll bounce shared timing (0.25s ease-out)",
        "scope": "out_of_scope",
        "rationale": "Only mounted on /new-player-path character selection route (outside Checkpoint A).",
    },
    ".a5cd7cebe15b66ff4ea8,.db27406151565e5eff65": {
        "component": "ScreenshotDetailsLayout modal overlay/wrapper (animation-fill-mode:both)",
        "scope": "out_of_scope",
        "rationale": "Only mounted on /profile/screenshots route (outside Checkpoint A).",
    },
    ".b7ab232359a983721dd8 .c262913581262c3d8b41,.b7ab232359a983721dd8 .f2d81cbd9e844c11c587": {
        "component": "PreStartScreen brandMoment skip-animation override (animation:none)",
        "scope": "out_of_scope",
        "rationale": "Only mounted on PreStartScreen brandMoment route (outside Checkpoint A).",
    },
}


# ---------------------------------------------------------------------------
# O(N) Safe CSS Parser & Dynamic JS Hash/Context Resolvers
# ---------------------------------------------------------------------------
def resolve_official_hbui_files(
    hbui_dir: Path,
    css_override: Optional[Path],
    js_override: Optional[Path],
) -> Tuple[Path, Path]:
    if css_override is not None:
        css_path = css_override
    else:
        cands = sorted(hbui_dir.glob("index-*.css"))
        if not cands:
            raise FileNotFoundError(f"No index-*.css found under {hbui_dir}")
        css_path = cands[0]

    if js_override is not None:
        js_path = js_override
    else:
        cands = sorted(p for p in hbui_dir.glob("index-*.js") if not p.name.endswith(".LICENSE.txt"))
        if not cands:
            raise FileNotFoundError(f"No index-*.js found under {hbui_dir}")
        js_path = cands[0]

    return css_path, js_path


def parse_css_blocks_linear(css_text: str) -> Tuple[List[Tuple[str, str]], List[Tuple[str, str]]]:
    """O(N) linear scan splitting official minified CSS into `@keyframes` and selector rules.

    Never uses backtracking regexes across `}` boundaries.
    """
    keyframes: List[Tuple[str, str]] = []
    rules: List[Tuple[str, str]] = []
    i = 0
    n = len(css_text)
    while i < n:
        while i < n and css_text[i].isspace():
            i += 1
        if i >= n:
            break
        if css_text[i : i + 2] == "/*":
            end_c = css_text.find("*/", i + 2)
            i = n if end_c == -1 else end_c + 2
            continue
        if css_text[i] == "@":
            brace = css_text.find("{", i)
            semi = css_text.find(";", i)
            if semi != -1 and (brace == -1 or semi < brace):
                i = semi + 1
                continue
            if brace == -1:
                break
            header = css_text[i:brace].strip()
            depth = 1
            j = brace + 1
            while j < n and depth > 0:
                ch = css_text[j]
                if ch == "{":
                    depth += 1
                elif ch == "}":
                    depth -= 1
                j += 1
            inner = css_text[brace + 1 : j - 1].strip()
            m_kf = re.match(r"^@(?:-[a-z]+-)?keyframes\s+([^\s{]+)\s*$", header, re.I)
            if m_kf:
                keyframes.append((m_kf.group(1).strip(), inner))
            i = j
            continue

        brace = css_text.find("{", i)
        if brace == -1:
            break
        sel = " ".join(css_text[i:brace].split())
        end = css_text.find("}", brace)
        if end == -1:
            break
        body = css_text[brace + 1 : end].strip()
        rules.append((sel, body))
        i = end + 1

    return keyframes, rules


def _is_destructuring_prop(js_text: str, match_start: int) -> bool:
    depth = 0
    j = match_start
    n = len(js_text)
    while j < n:
        ch = js_text[j]
        if ch == "{":
            depth += 1
        elif ch == "}":
            if depth == 0:
                after = js_text[j + 1 : j + 10].lstrip()
                return after.startswith("=")
            depth -= 1
        j += 1
    return False


def discover_qd_state_metadata(js_text: str) -> Dict[str, Any]:
    """Verify `Qd` runtime state class names (`Il`) and dynamically resolve all CSS-module hover/pressed hashes."""
    # 1. Verify runtime state class constants (`Vr="hovered"`, `Xr="pressed"`, `Qr=[Yr,qr,Vr,Xr,Kr]`, `Il=...`)
    runtime_classes: Dict[str, str] = {}
    m_qr = re.search(
        r'([A-Za-z_$][A-Za-z0-9_$]*)="hovered",([A-Za-z_$][A-Za-z0-9_$]*)="pressed",'
        r'([A-Za-z_$][A-Za-z0-9_$]*)="disabled",([A-Za-z_$][A-Za-z0-9_$]*)="selected",'
        r'([A-Za-z_$][A-Za-z0-9_$]*)="focused",Qr=\[',
        js_text,
    )
    if m_qr and "Il.hovered" in js_text and "Il.pressed" in js_text:
        runtime_classes = {
            "hovered": "hovered",
            "pressed": "pressed",
            "disabled": "disabled",
            "selected": "selected",
            "focused": "focused",
        }

    # 2. Index simple `IDENT="20hex"` and `OBJ={key:"20hex",...}` maps in JS
    str_vars: Dict[str, Set[str]] = {}
    for m in re.finditer(r'(?:const |let |var |,|;)\s*([A-Za-z_$][A-Za-z0-9_$]*)\s*=\s*"([a-f0-9]{20})"', js_text):
        str_vars.setdefault(m.group(1), set()).add(m.group(2))

    obj_maps: Dict[str, Dict[str, str]] = {}
    for m in re.finditer(r'(?:const |let |var |,|;)\s*([A-Za-z_$][A-Za-z0-9_$]*)\s*=\s*\{([^}]{1,1500})\}', js_text):
        pairs = re.findall(r'([A-Za-z0-9_$-]+)\s*:\s*"([a-f0-9]{20})"', m.group(2))
        if pairs:
            d = obj_maps.setdefault(m.group(1), {})
            for k, v in pairs:
                d[k] = v

    hover_hashes: Dict[str, List[str]] = {}
    pressed_hashes: Dict[str, List[str]] = {}

    def _resolve_prop(prop_name: str, target: Dict[str, List[str]]) -> None:
        for m in re.finditer(rf"\b{prop_name}\s*:\s*([^,\}}]+)", js_text):
            if _is_destructuring_prop(js_text, m.start()):
                continue
            expr = m.group(1).strip()
            pos = m.start()
            for h in re.findall(r'"([a-f0-9]{20})"', expr):
                target.setdefault(h, []).append(f"{prop_name}@literal@{pos}")
            for om in re.finditer(r"\b([A-Za-z_$][A-Za-z0-9_$]*)\.([A-Za-z_$][A-Za-z0-9_$]*)\b", expr):
                o, k = om.group(1), om.group(2)
                if o in obj_maps and k in obj_maps[o]:
                    target.setdefault(obj_maps[o][k], []).append(f"{prop_name}@{o}.{k}@{pos}")
            if re.match(r"^[A-Za-z_$][A-Za-z0-9_$]*$", expr):
                local_win = js_text[max(0, pos - 2000) : pos]
                local_hits = list(
                    re.finditer(
                        rf'(?:const |let |var |,|;)\s*{re.escape(expr)}\s*=\s*(?:fd|yo\(\))?\(?["\']([a-f0-9]{{20}})["\']',
                        local_win,
                    )
                )
                if local_hits:
                    target.setdefault(local_hits[-1].group(1), []).append(f"{prop_name}@{expr}(local)@{pos}")
                elif expr in str_vars and len(str_vars[expr]) == 1:
                    target.setdefault(next(iter(str_vars[expr])), []).append(f"{prop_name}@{expr}@{pos}")

    _resolve_prop("classNameHovered", hover_hashes)
    _resolve_prop("classNamePressed", pressed_hashes)
    _resolve_prop("classNameElevatedAndPressed", pressed_hashes)
    if "Mg" in obj_maps and "elevatedAndPressed" in obj_maps["Mg"]:
        pressed_hashes.setdefault(obj_maps["Mg"]["elevatedAndPressed"], []).append("Mg.elevatedAndPressed")

    return {
        "runtime_state_classes": runtime_classes,
        "qd_verified_in_js": ("function Qd(e)" in js_text and "Il.hovered" in js_text and "Il.pressed" in js_text),
        "hover_class_hashes": {k: sorted(set(v)) for k, v in sorted(hover_hashes.items())},
        "pressed_class_hashes": {k: sorted(set(v)) for k, v in sorted(pressed_hashes.items())},
    }


def cross_reference_js(tokens: List[str], js_text: str) -> Dict[str, Any]:
    """Locate 20-hex CSS class/keyframe hashes in `index-*.js` and extract namespace/testid/screen hints."""
    first_pos: Optional[int] = None
    oms: List[str] = []
    testids: List[str] = []
    screen_ids: List[str] = []
    for tok in tokens:
        pos = js_text.find(tok)
        if pos == -1:
            continue
        if first_pos is None or pos < first_pos:
            first_pos = pos
        win = js_text[max(0, pos - 2200) : min(len(js_text), pos + 2200)]
        for m in re.findall(r'(?:om|bx)\("([^"]+)"\)', win):
            if m not in oms and len(oms) < 3:
                oms.append(m)
        for m in re.findall(r'"data-testid":"([^"]+)"', win):
            if m not in testids and len(testids) < 3:
                testids.append(m)
        for m in re.findall(r'screenAnalyticsId:"([^"]+)"', win):
            if m not in screen_ids and len(screen_ids) < 2:
                screen_ids.append(m)
    return {
        "js_offset": first_pos,
        "js_namespaces": oms,
        "js_testids": testids,
        "js_screen_ids": screen_ids,
    }


def _format_hint(base_hint: str, xref: Dict[str, Any]) -> str:
    meta: List[str] = []
    if xref["js_namespaces"]:
        meta.append("ns=" + ",".join(xref["js_namespaces"]))
    if xref["js_testids"]:
        meta.append("testid=" + ",".join(xref["js_testids"]))
    if xref["js_screen_ids"]:
        meta.append("screen=" + ",".join(xref["js_screen_ids"]))
    return f"{base_hint} [{'; '.join(meta)}]" if meta else base_hint


def _normalize_scope(raw_scope: str) -> str:
    if raw_scope == "checkpoint_a":
        return "checkpoint_a"
    return "out_of_scope"


# ---------------------------------------------------------------------------
# Manifest Builder & Strict `--check` Validator
# ---------------------------------------------------------------------------
def load_cross_check_refs(
    anim_manifest_path: Path,
    hp_manifest_path: Path,
    hf_manifest_path: Path,
) -> Dict[str, Any]:
    if not anim_manifest_path.is_file():
        raise FileNotFoundError(f"Missing animation manifest: {anim_manifest_path}")
    anim_data = json.loads(anim_manifest_path.read_text(encoding="utf-8"))
    anim_kf_by_name: Dict[str, Dict[str, Any]] = {}
    anim_tr_by_sel: Dict[str, Dict[str, Any]] = {}
    valid_ch3b_ids: Set[str] = set()
    for r in anim_data.get("rules") or []:
        tid = r.get("ch3b_test_id")
        if isinstance(tid, str) and tid.strip():
            valid_ch3b_ids.add(tid.strip())
        for extra in r.get("additional_ch3b_test_ids") or []:
            if isinstance(extra, str) and extra.strip():
                valid_ch3b_ids.add(extra.strip())
        if r.get("kind") == "keyframes":
            kf_name = str(r.get("css_name_or_selector", "")).replace("@keyframes ", "").strip()
            anim_kf_by_name[kf_name] = r
        elif r.get("kind") == "transition":
            anim_tr_by_sel[str(r.get("css_name_or_selector", ""))] = r

    if not hp_manifest_path.is_file():
        raise FileNotFoundError(f"Missing hover_pressed manifest: {hp_manifest_path}")
    hp_data = json.loads(hp_manifest_path.read_text(encoding="utf-8"))
    valid_hp_cids: Set[str] = {
        str(c["control_id"]) for c in (hp_data.get("controls") or []) if isinstance(c, dict) and c.get("control_id")
    }

    if not hf_manifest_path.is_file():
        raise FileNotFoundError(f"Missing hover_field manifest: {hf_manifest_path}")
    hf_data = json.loads(hf_manifest_path.read_text(encoding="utf-8"))
    valid_hf_ids: Set[str] = {
        str(f["field_id"]) for f in (hf_data.get("fields") or []) if isinstance(f, dict) and f.get("field_id")
    }

    return {
        "anim_kf_by_name": anim_kf_by_name,
        "anim_tr_by_sel": anim_tr_by_sel,
        "valid_ch3b_ids": valid_ch3b_ids,
        "valid_hp_cids": valid_hp_cids,
        "valid_hf_ids": valid_hf_ids,
    }


def _extract_animation_keyframe_names(body: str, known_kf_names: Set[str]) -> List[str]:
    found: List[str] = []
    for tok in re.findall(r"[a-f0-9]{20}", body):
        if tok in known_kf_names and tok not in found:
            found.append(tok)
    return found


def build_manifest(
    css_path: Path,
    js_path: Path,
    anim_manifest_path: Path,
    hp_manifest_path: Path,
    hf_manifest_path: Path,
) -> Dict[str, Any]:
    css_text = css_path.read_text(encoding="utf-8")
    js_text = js_path.read_text(encoding="utf-8")
    refs = load_cross_check_refs(anim_manifest_path, hp_manifest_path, hf_manifest_path)

    qd_meta = discover_qd_state_metadata(js_text)
    hover_hash_set = set(qd_meta["hover_class_hashes"].keys())
    pressed_hash_set = set(qd_meta["pressed_class_hashes"].keys())

    keyframes, all_rules = parse_css_blocks_linear(css_text)
    known_kf_names = {name for name, _ in keyframes}

    rules_out: List[Dict[str, Any]] = []

    # 1. All @keyframes rules (cross-checked directly against docs/animation_manifest.json)
    for idx, (kf_name, kf_body) in enumerate(keyframes, 1):
        am = refs["anim_kf_by_name"].get(kf_name)
        xref = cross_reference_js([kf_name], js_text)
        mapped = am is not None
        scope = _normalize_scope(am["scope"]) if mapped else "checkpoint_a"
        ch3b_tid = am.get("ch3b_test_id") if mapped else None
        base_hint = str(am.get("js_component_hint")) if mapped else f"UNMAPPED @keyframes {kf_name}"
        rules_out.append({
            "id": f"kf_{idx:02d}_{kf_name[:8]}",
            "categories": ["keyframes"],
            "css_name_or_selector": f"@keyframes {kf_name}",
            "raw_rule": f"@keyframes {kf_name}{{{kf_body}}}",
            "js_component_hint": base_hint if mapped else _format_hint(base_hint, xref),
            "js_offset": am.get("js_offset") if mapped else xref["js_offset"],
            "scope": scope,
            "ch3b_test_id": ch3b_tid,
            "hover_pressed_cid": None,
            "hover_field_id": None,
            "explicit_rationale": None,
            "rationale": am.get("rationale", "") if mapped else "UNMAPPED_KEYFRAME",
            "source_file": css_path.name,
            "registry_mapped": mapped,
        })

    # 2. All CSS selector rules matching hover / active / pressed / transition / animation
    r_idx = 0
    for sel, body in all_rules:
        sel_hashes = set(re.findall(r"\.([a-f0-9]{20})", sel))
        categories: List[str] = []
        if ":hover" in sel or ".hovered" in sel or bool(sel_hashes & hover_hash_set):
            categories.append("hover")
        if ":active" in sel or ".pressed" in sel or bool(sel_hashes & pressed_hash_set):
            categories.append("active_pressed")
        if re.search(r"(?:^|;)\s*(?:transition(?::|-)|--transition)", body):
            categories.append("transition")
        if re.search(r"(?:^|;)\s*animation(?::|-)", body):
            categories.append("animation")

        if not categories:
            continue

        r_idx += 1
        xref = cross_reference_js(sorted(sel_hashes), js_text)
        sel_hash = hashlib.sha1(sel.encode("utf-8")).hexdigest()[:8]

        # Resolve classification from registries / animation_manifest cross-check
        reg_int = INTERACTION_RULE_REGISTRY.get(sel)
        am_tr = refs["anim_tr_by_sel"].get(sel)
        reg_anim_helper = ANIMATION_HELPER_REGISTRY.get(sel)

        # If this is an `animation:` rule referencing one or more @keyframes, inherit its keyframe mapping
        kf_refs = _extract_animation_keyframe_names(body, known_kf_names) if "animation" in categories else []
        am_kf = refs["anim_kf_by_name"].get(kf_refs[0]) if kf_refs else None

        mapped = False
        scope = "checkpoint_a"
        ch3b_tid: Optional[str] = None
        hp_cid: Optional[str] = None
        hf_id: Optional[str] = None
        exp_rat: Optional[str] = None
        rationale = "UNMAPPED_RULE"
        hint = f"UNMAPPED rule {sel}"

        if reg_int is not None:
            mapped = True
            scope = _normalize_scope(reg_int["scope"])
            ch3b_tid = reg_int.get("ch3b_test_id")
            hp_cid = reg_int.get("hover_pressed_cid")
            hf_id = reg_int.get("hover_field_id")
            exp_rat = reg_int.get("explicit_rationale")
            rationale = reg_int.get("rationale", "")
            hint = _format_hint(reg_int["component"], xref)
        elif am_tr is not None:
            mapped = True
            scope = _normalize_scope(am_tr["scope"])
            ch3b_tid = am_tr.get("ch3b_test_id")
            if ch3b_tid == "synced_native_bevel_2px":
                exp_rat = "synced_native_bevel"
            rationale = am_tr.get("rationale", "")
            hint = str(am_tr.get("js_component_hint") or _format_hint(sel, xref))
        elif am_kf is not None:
            mapped = True
            scope = _normalize_scope(am_kf["scope"])
            ch3b_tid = am_kf.get("ch3b_test_id")
            rationale = f"Binds @keyframes {', '.join(kf_refs)}: {am_kf.get('rationale', '')}"
            hint = _format_hint(f"Animation binding -> {am_kf.get('js_component_hint', kf_refs[0])}", xref)
        elif reg_anim_helper is not None:
            mapped = True
            scope = _normalize_scope(reg_anim_helper["scope"])
            ch3b_tid = reg_anim_helper.get("ch3b_test_id")
            hp_cid = reg_anim_helper.get("hover_pressed_cid")
            hf_id = reg_anim_helper.get("hover_field_id")
            exp_rat = reg_anim_helper.get("explicit_rationale")
            rationale = reg_anim_helper.get("rationale", "")
            hint = _format_hint(reg_anim_helper["component"], xref)
        else:
            hint = _format_hint(hint, xref)

        # If rule has BOTH transition and animation (e.g. HardcoreSwitch ember pulse), ensure ch3b_test_id is populated
        if mapped and ch3b_tid is None and am_tr is not None:
            ch3b_tid = am_tr.get("ch3b_test_id")
        if mapped and ch3b_tid is None and am_kf is not None:
            ch3b_tid = am_kf.get("ch3b_test_id")

        rules_out.append({
            "id": f"css_{r_idx:03d}_{sel_hash}",
            "categories": categories,
            "css_name_or_selector": sel,
            "raw_rule": f"{sel}{{{body}}}",
            "js_component_hint": hint,
            "js_offset": xref["js_offset"],
            "scope": scope,
            "ch3b_test_id": ch3b_tid,
            "hover_pressed_cid": hp_cid,
            "hover_field_id": hf_id,
            "explicit_rationale": exp_rat,
            "rationale": rationale,
            "source_file": css_path.name,
            "registry_mapped": mapped,
        })

    ck_a = [r for r in rules_out if r["scope"] == "checkpoint_a"]
    oos = [r for r in rules_out if r["scope"] == "out_of_scope"]
    unmapped = [r for r in rules_out if not r["registry_mapped"]]

    def _has_binding(r: Dict[str, Any]) -> bool:
        return bool(
            (isinstance(r.get("ch3b_test_id"), str) and r["ch3b_test_id"].strip())
            or (isinstance(r.get("hover_pressed_cid"), str) and r["hover_pressed_cid"].strip())
            or (isinstance(r.get("hover_field_id"), str) and r["hover_field_id"].strip())
            or (r.get("explicit_rationale") in ALLOWED_EXPLICIT_RATIONALES)
        )

    unbound_ck_a = [r for r in ck_a if not _has_binding(r)]

    return {
        "schema_version": "1.0",
        "bedrock_version": "1.26.71",
        "sources": {
            "hbui_css": css_path.name,
            "hbui_js": js_path.name,
            "animation_manifest": "docs/animation_manifest.json",
            "hover_pressed_manifest": ".runtime/closed_loop_oracle/hover_pressed/manifest.json",
            "hover_field_manifest": ".runtime/closed_loop_oracle/hover_field/manifest.json",
        },
        "qd_state_discovery": qd_meta,
        "cross_check_inventory": {
            "animation_ch3b_test_ids_count": len(refs["valid_ch3b_ids"]),
            "hover_pressed_controls_count": len(refs["valid_hp_cids"]),
            "hover_field_families_count": len(refs["valid_hf_ids"]),
        },
        "summary": {
            "total_rules": len(rules_out),
            "hover_rules_count": sum(1 for r in rules_out if "hover" in r["categories"]),
            "active_pressed_rules_count": sum(1 for r in rules_out if "active_pressed" in r["categories"]),
            "transition_rules_count": sum(1 for r in rules_out if "transition" in r["categories"]),
            "animation_rules_count": sum(1 for r in rules_out if "animation" in r["categories"]),
            "keyframes_rules_count": sum(1 for r in rules_out if "keyframes" in r["categories"]),
            "checkpoint_a_rules": len(ck_a),
            "checkpoint_a_bound_rules": len(ck_a) - len(unbound_ck_a),
            "out_of_scope_rules": len(oos),
            "unmapped_count": len(unmapped),
            "unbound_checkpoint_a_count": len(unbound_ck_a),
        },
        "rules": rules_out,
    }


def validate_manifest(
    manifest: Dict[str, Any],
    refs: Dict[str, Any],
    on_disk_path: Optional[Path] = None,
) -> List[str]:
    """Hard gate validator. Returns empty list on 100% PASS."""
    errors: List[str] = []
    rules = manifest.get("rules") or []
    if not rules:
        errors.append("Manifest contains zero CSS rules.")
        return errors

    qd = manifest.get("qd_state_discovery") or {}
    if not qd.get("qd_verified_in_js"):
        errors.append("Failed to verify Qd runtime state classes (Il.hovered / Il.pressed) in official index-*.js!")

    s = manifest.get("summary") or {}
    if int(s.get("unmapped_count", -1)) != 0:
        errors.append(f"unmapped_count={s.get('unmapped_count')} != 0!")
    if int(s.get("unbound_checkpoint_a_count", -1)) != 0:
        errors.append(f"unbound_checkpoint_a_count={s.get('unbound_checkpoint_a_count')} != 0!")

    seen_ids: Set[str] = set()
    for r in rules:
        rid = r.get("id", "<missing>")
        if rid in seen_ids:
            errors.append(f"Duplicate rule id: {rid}")
        seen_ids.add(rid)

        if not r.get("registry_mapped"):
            errors.append(
                f"Unmapped CSS rule {rid} ({r.get('categories')} {r.get('css_name_or_selector')}) "
                f"— classify it in tools/extract_interaction_css_manifest.py!"
            )

        scope = r.get("scope")
        if scope not in ("checkpoint_a", "out_of_scope"):
            errors.append(f"Rule {rid} has invalid scope {scope!r}")

        if not str(r.get("js_component_hint") or "").strip():
            errors.append(f"Rule {rid} missing js_component_hint!")

        ch3b_tid = r.get("ch3b_test_id")
        hp_cid = r.get("hover_pressed_cid")
        hf_id = r.get("hover_field_id")
        exp_rat = r.get("explicit_rationale")

        if ch3b_tid is not None and ch3b_tid not in refs["valid_ch3b_ids"]:
            errors.append(f"Rule {rid} references unknown ch3b_test_id {ch3b_tid!r} not in docs/animation_manifest.json!")
        if hp_cid is not None and hp_cid not in refs["valid_hp_cids"]:
            errors.append(f"Rule {rid} references unknown hover_pressed_cid {hp_cid!r} not in hover_pressed/manifest.json!")
        if hf_id is not None and hf_id not in refs["valid_hf_ids"]:
            errors.append(f"Rule {rid} references unknown hover_field_id {hf_id!r} not in hover_field/manifest.json!")
        if exp_rat is not None and exp_rat not in ALLOWED_EXPLICIT_RATIONALES:
            errors.append(f"Rule {rid} uses invalid explicit_rationale {exp_rat!r}!")

        if scope == "checkpoint_a":
            if not (ch3b_tid or hp_cid or hf_id or exp_rat):
                errors.append(f"Checkpoint A rule {rid} ({r.get('css_name_or_selector')}) lacks any verifier binding!")
            if not str(r.get("rationale") or "").strip():
                errors.append(f"Checkpoint A rule {rid} missing rationale!")

    if on_disk_path is not None:
        if not on_disk_path.is_file():
            errors.append(f"Expected manifest file does not exist on disk: {on_disk_path}")
        else:
            try:
                disk_data = json.loads(on_disk_path.read_text(encoding="utf-8"))
            except Exception as exc:
                errors.append(f"Failed to parse on-disk manifest {on_disk_path}: {exc}")
            else:
                if disk_data != manifest:
                    errors.append(
                        f"On-disk {on_disk_path} is stale / out of sync with live official CSS/JS & oracle manifests! "
                        f"Re-run tools/extract_interaction_css_manifest.py to regenerate."
                    )

    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--hbui-dir", type=Path, default=DEFAULT_HBUI_DIR)
    parser.add_argument("--css", type=Path, default=None, help="Explicit path to official index-*.css")
    parser.add_argument("--js", type=Path, default=None, help="Explicit path to official index-*.js")
    parser.add_argument("--anim-manifest", type=Path, default=DEFAULT_ANIM_MANIFEST)
    parser.add_argument("--hover-pressed-manifest", type=Path, default=DEFAULT_HOVER_PRESSED_MANIFEST)
    parser.add_argument("--hover-field-manifest", type=Path, default=DEFAULT_HOVER_FIELD_MANIFEST)
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT_PATH)
    parser.add_argument(
        "--check",
        action="store_true",
        help="Validate live official CSS/JS and cross-checked manifests; exit non-zero on any unmapped or unbound rule or drift.",
    )
    args = parser.parse_args()

    css_path, js_path = resolve_official_hbui_files(args.hbui_dir, args.css, args.js)
    refs = load_cross_check_refs(args.anim_manifest, args.hover_pressed_manifest, args.hover_field_manifest)
    manifest = build_manifest(
        css_path,
        js_path,
        args.anim_manifest,
        args.hover_pressed_manifest,
        args.hover_field_manifest,
    )

    if args.check:
        errors = validate_manifest(manifest, refs, on_disk_path=args.out)
        if errors:
            for err in errors:
                print(f"[FAIL] {err}", file=sys.stderr)
            return 1
        s = manifest["summary"]
        print(
            f"[PASS] interaction_css_manifest.json verified: total_rules={s['total_rules']} "
            f"(hover={s['hover_rules_count']}, active_pressed={s['active_pressed_rules_count']}, "
            f"transition={s['transition_rules_count']}, animation={s['animation_rules_count']}, "
            f"keyframes={s['keyframes_rules_count']}), "
            f"checkpoint_a={s['checkpoint_a_bound_rules']}/{s['checkpoint_a_rules']} bound, "
            f"out_of_scope={s['out_of_scope_rules']}, "
            f"unmapped={s['unmapped_count']}, unbound_checkpoint_a={s['unbound_checkpoint_a_count']}"
        )
        return 0

    errors = validate_manifest(manifest, refs, on_disk_path=None)
    if errors:
        for err in errors:
            print(f"[FAIL] {err}", file=sys.stderr)
        return 1

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    s = manifest["summary"]
    print(
        f"[OK] Wrote {args.out}: total_rules={s['total_rules']} "
        f"(hover={s['hover_rules_count']}, active_pressed={s['active_pressed_rules_count']}, "
        f"transition={s['transition_rules_count']}, animation={s['animation_rules_count']}, "
        f"keyframes={s['keyframes_rules_count']}), "
        f"checkpoint_a={s['checkpoint_a_bound_rules']}/{s['checkpoint_a_rules']} bound, "
        f"out_of_scope={s['out_of_scope_rules']}, "
        f"unmapped={s['unmapped_count']}, unbound_checkpoint_a={s['unbound_checkpoint_a_count']}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
