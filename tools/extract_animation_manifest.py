#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Official Bedrock 1.26.71 + NetEase 3.11 Animation Manifest Extractor (§8 Phase C).

Parses:
  1. ALL `@keyframes` and ALL `transition` rules from official Bedrock 1.26.71
     `D:\\Program\\Minecraft\\data\\gui\\dist\\hbui\\index-*.css`
     (specifically `index-9694a7298a901e20d2f8.css`).
  2. Cross-references class & keyframe hashes in `index-a4f182116a64afbf2657.js`
     to identify owning React components, translation namespaces (`om`/`bx`),
     `data-testid`s, and inline sprite-animation metadata.
  3. Parses `snackbar`/`popup` and JSON UI `anim_type` definitions from
     `D:\\MCStudioDownload\\game\\MinecraftPE_Netease\\3.11.0.499929\\data\\resource_packs\\vanilla\\ui\\toast_screen.json`.

Writes deterministic `docs/animation_manifest.json` where EVERY `checkpoint_a`
rule is bound to a non-null `ch3b_test_id`.

Usage:
  D:\\Program\\Python\\python.exe tools\\extract_animation_manifest.py
  D:\\Program\\Python\\python.exe tools\\extract_animation_manifest.py --check
"""
from __future__ import annotations

import argparse
import hashlib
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
DEFAULT_OUT_PATH = REPO_ROOT / "docs" / "animation_manifest.json"


# ---------------------------------------------------------------------------
# Authoritative Classification Registry (verified against index-*.js & routes)
# ---------------------------------------------------------------------------
# Every single official @keyframes hash and every transition class token in
# Bedrock 1.26.71 `index-9694a7298a901e20d2f8.css` is explicitly audited here.
# Any newly appearing rule in an updated bundle will trigger an unmapped error
# in `--check` mode rather than silently passing.

KEYFRAME_REGISTRY: Dict[str, Dict[str, Any]] = {
    "b1654eb809784a4e33f5": {
        "component": "BaseTextField (eg.HORIZONTAL_SHAKE invalid input shake)",
        "scope": "checkpoint_a",
        "ch3b_test_id": "OreTextField_200ms_shake",
        "rationale": "200ms horizontal invalid-input shake (0 -> +0.4rem -> -0.4rem -> 0) in Settings/EditWorld text fields.",
    },
    "f3c305f9317b1739caed": {
        "component": "ScreenTransition gC (slide forward enter: 100% -> 0%)",
        "scope": "checkpoint_a",
        "ch3b_test_id": "OreSubpageSlide_400ms_Gamma",
        "rationale": "400ms ease subpage forward enter slide (Settings -> Gamma, EditWorld -> Technical Details).",
    },
    "a37329e011e75916a0ee": {
        "component": "ScreenTransition gC (slide forward exit: 0% -> -100%)",
        "scope": "checkpoint_a",
        "ch3b_test_id": "OreSubpageSlide_400ms_Gamma",
        "rationale": "400ms ease subpage forward exit slide.",
    },
    "ae9f567e245aff30a546": {
        "component": "ScreenTransition gC (slide back enter: -100% -> 0%)",
        "scope": "checkpoint_a",
        "ch3b_test_id": "OreSubpageSlide_400ms_Gamma",
        "rationale": "400ms ease subpage back enter slide.",
    },
    "f1263cebdc5de48da926": {
        "component": "ScreenTransition gC (slide back exit: 0% -> 100%)",
        "scope": "checkpoint_a",
        "ch3b_test_id": "OreSubpageSlide_400ms_Gamma",
        "rationale": "400ms ease subpage back exit slide (Gamma -> Settings, TechDetails -> EditWorld).",
    },
    "a105b6f3afff8c19e69f": {
        "component": "OreSwitch (toggleTopOnAnimated switch-toggle-top-animation-on)",
        "scope": "checkpoint_a",
        "ch3b_test_id": "OreSwitch_250ms",
        "rationale": "250ms 5-stop step-start stretch-bounce left/width transition when toggling switch ON.",
    },
    "fb3f380ff3fe1a7abdde": {
        "component": "OreSwitch (toggleTopOffAnimated switch-toggle-top-animation-off)",
        "scope": "checkpoint_a",
        "ch3b_test_id": "OreSwitch_250ms",
        "rationale": "250ms 5-stop step-start stretch-bounce right/width transition when toggling switch OFF.",
    },
    "caa327c01ef79259bfeb": {
        "component": "SpriteSheet qO / OreHighlightIcon eA & HardcoreSwitch smoke",
        "scope": "checkpoint_a",
        "ch3b_test_id": "OreHighlightIcon_500ms_steps8",
        "additional_ch3b_test_ids": ["HardcoreSwitch_800ms_pulse"],
        "default_duration_ms": 500,
        "default_easing": "steps(8)",
        "rationale": "Spritesheet background-position 0%->100% driving sidebar icon glint (500ms steps(8)) and Hardcore smoke (1000ms steps(10)).",
    },
    "aa5514116d943573e5e0": {
        "component": "SocialDrawer InviteItem r$ (data-testid=invite-item bounce)",
        "scope": "checkpoint_a",
        "ch3b_test_id": "SocialInvite_Bounce_2100ms",
        "rationale": "2100ms infinite periodic bounce (2s delay, 0/6/8/12/16% stops) on animated Social Drawer invite item.",
    },
    "a2d3b186c67e8a4ecabb": {
        "component": "NewPlayerPathRoute character doll selection bounce",
        "scope": "out_of_scope_route",
        "ch3b_test_id": None,
        "rationale": "Only mounted on /new-player-path character selection route (outside Checkpoint A).",
    },
    "ebcf1cf4b3087d60b986": {
        "component": "MainMenu route transition Uee (mainMenuFade enter)",
        "scope": "out_of_scope_route",
        "ch3b_test_id": None,
        "rationale": "Only mounted on /main-menu route transition (outside Checkpoint A).",
    },
    "a4dd9da8d33dfca6c5d5": {
        "component": "MainMenu route transition Uee (mainMenuFade exit)",
        "scope": "out_of_scope_route",
        "ch3b_test_id": None,
        "rationale": "Only mounted on /main-menu route transition (outside Checkpoint A).",
    },
    "e32030947eed41ef6218": {
        "component": "PlayerAvatarsOnlineInWorld Qte (world list online avatars fade)",
        "scope": "out_of_scope_route",
        "ch3b_test_id": None,
        "rationale": "Only mounted on Play/Worlds/Realms world cards (outside Checkpoint A).",
    },
    "cc5ff268d8706e7e3d7b": {
        "component": "Settings KeybindCapture Xme (left chevron oscillate)",
        "scope": "checkpoint_a",
        "ch3b_test_id": "KeybindCapture_Chevron_Anim",
        "rationale": "800ms alternate infinite steps(2) (400ms delay) left chevron indicator while listening for keybind in Settings Keyboard & Mouse.",
    },
    "c99acadf06ce73a36fdd": {
        "component": "Settings KeybindCapture Xme (right chevron oscillate)",
        "scope": "checkpoint_a",
        "ch3b_test_id": "KeybindCapture_Chevron_Anim",
        "rationale": "800ms alternate infinite steps(2) (400ms delay) right chevron indicator while listening for keybind in Settings Keyboard & Mouse.",
    },
    "c0e8f968f8879b460b7e": {
        "component": "EditWorld/CreateNewWorld HardcoreSwitch WorldImage _ge (ember border pulse)",
        "scope": "checkpoint_a",
        "ch3b_test_id": "HardcoreSwitch_800ms_pulse",
        "rationale": "800ms linear 4-color ember border flash (#eb572b -> #c3290e -> #600707 -> #1e1e1f) when Hardcore mode toggles ON.",
    },
    "b5c53d4b7fa7e177a520": {
        "component": "PreStartScreen newPlayerPathLanding hero slide-down",
        "scope": "out_of_scope_route",
        "ch3b_test_id": None,
        "rationale": "Only mounted on PreStartScreen / brandMoment route (outside Checkpoint A).",
    },
    "d3350f5821e009cedeb7": {
        "component": "PreStartScreen newPlayerPathLanding hero fade-in",
        "scope": "out_of_scope_route",
        "ch3b_test_id": None,
        "rationale": "Only mounted on PreStartScreen / brandMoment route (outside Checkpoint A).",
    },
    "ac95ea7c5b6de6563ffe": {
        "component": "PreStartScreen splash text pop-in",
        "scope": "out_of_scope_route",
        "ch3b_test_id": None,
        "rationale": "Only mounted on PreStartScreen / brandMoment route (outside Checkpoint A).",
    },
    "f978fb396b06b7bba9a2": {
        "component": "PreStartScreen splash text idle pulse",
        "scope": "out_of_scope_route",
        "ch3b_test_id": None,
        "rationale": "Only mounted on PreStartScreen / brandMoment route (outside Checkpoint A).",
    },
    "cc21c0324e4421e6436b": {
        "component": "PreStartScreen brandMoment content fade-in",
        "scope": "out_of_scope_route",
        "ch3b_test_id": None,
        "rationale": "Only mounted on PreStartScreen / brandMoment route (outside Checkpoint A).",
    },
    "e1a2a8b7b844e0fa2fb8": {
        "component": "PreStartScreen brandMoment content fade-out",
        "scope": "out_of_scope_route",
        "ch3b_test_id": None,
        "rationale": "Only mounted on PreStartScreen / brandMoment route (outside Checkpoint A).",
    },
}


# Transition rule classification keyed by exact normalized selector string.
TRANSITION_REGISTRY: Dict[str, Dict[str, Any]] = {
    # --- Touch Scrollbar nf (Checkpoint A: Touch mode ScrollView) ---
    ".ef189058575a7f01048f .f2bb989b06e886e3e559": {
        "component": "TouchScrollbar nf (vertical thumb opacity transition property)",
        "scope": "checkpoint_a",
        "ch3b_test_id": "TouchScrollbar_2s_FadeOut",
        "resolved_duration_ms": 2000,
        "resolved_easing": "ease",
        "rationale": "Vertical Touch scrollbar thumb opacity transition (0s show via .b190ef7e, 2s fade-out via .c5ead432).",
    },
    ".ff1fe6a65b8a8d609e34 .f2bb989b06e886e3e559": {
        "component": "TouchScrollbar nf (horizontal thumb opacity transition property)",
        "scope": "checkpoint_a",
        "ch3b_test_id": "TouchScrollbar_2s_FadeOut",
        "resolved_duration_ms": 2000,
        "resolved_easing": "ease",
        "rationale": "Horizontal Touch scrollbar thumb opacity transition (0s show / 2s fade-out).",
    },
    ".ff1fe6a65b8a8d609e34 .b190ef7e4fe4244959a5": {
        "component": "TouchScrollbar nf (horizontal active/show 0s)",
        "scope": "checkpoint_a",
        "ch3b_test_id": "TouchScrollbar_2s_FadeOut",
        "rationale": "Horizontal Touch scrollbar instant 0s reveal to opacity 0.9 on touch/scroll.",
    },
    ".ff1fe6a65b8a8d609e34 .c5ead43212c3b0359be9": {
        "component": "TouchScrollbar nf (horizontal idle fade-out 2s)",
        "scope": "checkpoint_a",
        "ch3b_test_id": "TouchScrollbar_2s_FadeOut",
        "rationale": "Horizontal Touch scrollbar 2000ms opacity fade-out from 0.9 to 0.0 when scroll ends.",
    },
    ".ef189058575a7f01048f .b190ef7e4fe4244959a5": {
        "component": "TouchScrollbar nf (vertical active/show 0s)",
        "scope": "checkpoint_a",
        "ch3b_test_id": "TouchScrollbar_2s_FadeOut",
        "rationale": "Vertical Touch scrollbar instant 0s reveal to opacity 0.9 on touch/scroll.",
    },
    ".ef189058575a7f01048f .c5ead43212c3b0359be9": {
        "component": "TouchScrollbar nf (vertical idle fade-out 2s)",
        "scope": "checkpoint_a",
        "ch3b_test_id": "TouchScrollbar_2s_FadeOut",
        "rationale": "Vertical Touch scrollbar 2000ms opacity fade-out from 0.9 to 0.0 when scroll ends.",
    },
    # --- ScrollView hf / Cf first-visit 500ms ease-out fade ---
    ".dce4cdccf7cdebbedc22": {
        "component": "ScrollView hf / Cf (first-visit 500ms ease-out content fade-in / spinner fade-out)",
        "scope": "checkpoint_a",
        "ch3b_test_id": "ScrollView_FirstVisit_500ms_FadeIn",
        "rationale": "First-visit 500ms ease-out opacity transition inside ScrollView (hf + lA); cached subsequent visits render at constant opacity 1.0.",
    },
    # --- OreDrawer (Social Drawer 275ms open/close + scrim + anim-off) ---
    ".a0dc8cbfa12576e4777f": {
        "component": "Drawer scrim overlay (275ms ease-out opacity)",
        "scope": "checkpoint_a",
        "ch3b_test_id": "OreDrawer_275ms_open",
        "additional_ch3b_test_ids": ["OreDrawer_275ms_close"],
        "rationale": "Social Drawer backdrop scrim 275ms ease-out opacity fade on open and close.",
    },
    ".a0dc8cbfa12576e4777f.ce3de3b187108505cd19": {
        "component": "Drawer scrim overlay (skipAnimation / animations disabled -> transition:none)",
        "scope": "checkpoint_a",
        "ch3b_test_id": "OreDrawer_275ms_open",
        "additional_ch3b_test_ids": ["OreDrawer_275ms_close"],
        "rationale": "Disables Drawer scrim transition (0ms instant) when screen animations are disabled.",
    },
    ".a6c4a14704bcbad77a95": {
        "component": "Drawer companion panel (275ms ease-out opacity)",
        "scope": "checkpoint_a",
        "ch3b_test_id": "OreDrawer_275ms_open",
        "additional_ch3b_test_ids": ["OreDrawer_275ms_close"],
        "rationale": "Drawer companion slot 275ms ease-out opacity fade synced with drawer open/close.",
    },
    ".a6c4a14704bcbad77a95.ce3de3b187108505cd19": {
        "component": "Drawer companion panel (animations disabled -> transition:none)",
        "scope": "checkpoint_a",
        "ch3b_test_id": "OreDrawer_275ms_open",
        "rationale": "Disables Drawer companion transition when screen animations are disabled.",
    },
    ".cecbf049509edc3932a7.b44f4784d7458000927b": {
        "component": "Drawer panel open (transform 275ms ease-in-out)",
        "scope": "checkpoint_a",
        "ch3b_test_id": "OreDrawer_275ms_open",
        "rationale": "Social Drawer slide-in X transform over 275ms ease-in-out.",
    },
    ".cecbf049509edc3932a7.f8222d36a063efa1d6c8": {
        "component": "Drawer panel close (transform 275ms ease-in-out, opacity 0ms 275ms)",
        "scope": "checkpoint_a",
        "ch3b_test_id": "OreDrawer_275ms_close",
        "rationale": "Social Drawer slide-out X transform over 275ms ease-in-out followed by delayed 0ms opacity hide.",
    },
    ".cecbf049509edc3932a7.ce3de3b187108505cd19": {
        "component": "Drawer panel (animations disabled -> transition:none)",
        "scope": "checkpoint_a",
        "ch3b_test_id": "OreDrawer_275ms_close",
        "additional_ch3b_test_ids": ["OreDrawer_275ms_open"],
        "rationale": "Disables Drawer panel slide transition (0ms instant) when screen animations are disabled.",
    },
    # --- Accordion RO (EditWorld Resource/Behavior Packs Owned section) ---
    ".dac7904e45a40d8e2340": {
        "component": "Accordion RO collapsible body (collapse height 100ms linear)",
        "scope": "checkpoint_a",
        "ch3b_test_id": "ResourcePackRow_100ms_collapse",
        "rationale": "100ms linear height collapse shared by Accordion and expandable pack rows in EditWorld Resource/Behavior Packs.",
    },
    ".e0da8998fafdf089b881": {
        "component": "Accordion RO expanded body (expand 225ms cubic-bezier(0.34,1.56,0.64,1))",
        "scope": "checkpoint_a",
        "ch3b_test_id": "ResourcePackRow_225ms_expand",
        "rationale": "225ms spring overshoot cubic-bezier(0.34,1.56,0.64,1) height expand in Accordion (EditWorld Resource Packs Available -> Owned).",
    },
    # --- SocialDrawer InviteBanner (height & top reveal) ---
    ".a1bbe33c72b24b702ddc.d8b669df59e6b33c140c": {
        "component": "SocialDrawer InviteBanner collapsed (height 300ms ease-in)",
        "scope": "checkpoint_a",
        "ch3b_test_id": "SocialInvite_Bounce_2100ms",
        "rationale": "Social Drawer invite banner 300ms ease-in collapse transition alongside invite-item periodic bounce.",
    },
    ".a1bbe33c72b24b702ddc.bd8e2a59a97415286665": {
        "component": "SocialDrawer InviteBanner visible (height 300ms ease-out 100ms delay)",
        "scope": "checkpoint_a",
        "ch3b_test_id": "SocialInvite_Bounce_2100ms",
        "rationale": "Social Drawer invite banner 300ms ease-out height expand transition (100ms delay).",
    },
    ".a1bbe33c72b24b702ddc .ebf3b4f764e2652bea2b": {
        "component": "SocialDrawer InviteBanner inner slide (top 300ms ease-out)",
        "scope": "checkpoint_a",
        "ch3b_test_id": "SocialInvite_Bounce_2100ms",
        "rationale": "Social Drawer invite banner inner content 300ms ease-out top slide transition.",
    },
    # --- 50ms Card/Button press transform (explicitly synced to native bevel) ---
    ".ec9b392c07ed5cf6ab91": {
        "component": "Card/Button pressable surface wV (transform 50ms ease-out)",
        "scope": "checkpoint_a",
        "ch3b_test_id": "synced_native_bevel_2px",
        "rationale": "Button/card 2px press depression is synced instantaneously to NetEase native ButtonComponent /pressed bevel texture so label and 3D bevel never desynchronize mid-press; verified by Ch4 pressed-state pixel gate.",
    },
    ".c5ea9c5c22d25fa54165": {
        "component": "Card/Button drop shadow wV (transform 50ms ease-out)",
        "scope": "checkpoint_a",
        "ch3b_test_id": "synced_native_bevel_2px",
        "rationale": "Drop-shadow 50ms transform paired with .ec9b392c07ed5cf6ab91; synced synchronously to native 9-slice /pressed bevel texture to prevent shadow-to-face tearing.",
    },
    # --- Slider Cme (Checkpoint A: Settings Audio/Video/Touch/Accessibility & EditWorld) ---
    ".bc02cfcafc8021de1e33": {
        "component": "BaseSlider Cme track overlay (clip-path 0.3s cubic-bezier(0.39,1.34,0.66,1.02))",
        "scope": "checkpoint_a",
        "ch3b_test_id": "OreSlider_PC_TrackClick",
        "additional_ch3b_test_ids": ["OreSlider_Touch_Drag_300ms"],
        "resolved_duration_ms": 300,
        "rationale": "Slider active track fill clip-path 300ms spring transition (PC track-click & Touch drag).",
    },
    ".b56a0c7a0da1c91dfbf6,.bc02cfcafc8021de1e33": {
        "component": "BaseSlider Cme thumb & track overlay shared duration (0.3s)",
        "scope": "checkpoint_a",
        "ch3b_test_id": "OreSlider_Touch_Drag_300ms",
        "additional_ch3b_test_ids": ["OreSlider_PC_TrackClick"],
        "resolved_easing": "cubic-bezier(0.39,1.34,0.66,1.02)",
        "rationale": "Shared 300ms spring duration for Slider thumb and filled progress bar on PC track-click, stepped release snap, and Touch drag.",
    },
    ".b56a0c7a0da1c91dfbf6": {
        "component": "BaseSlider Cme thumb (left 0.3s cubic-bezier(0.39,1.34,0.66,1.02))",
        "scope": "checkpoint_a",
        "ch3b_test_id": "OreSlider_PC_TrackClick",
        "additional_ch3b_test_ids": ["OreSlider_Touch_Drag_300ms"],
        "resolved_duration_ms": 300,
        "rationale": "Slider thumb left-position 300ms spring transition with overshoot cubic-bezier(0.39,1.34,0.66,1.02).",
    },
    ".a039c6aff207de36af8c .b56a0c7a0da1c91dfbf6,.a039c6aff207de36af8c .bc02cfcafc8021de1e33": {
        "component": "BaseSlider Cme PC mouse drag override (0s linear, class mme=de && isLastInputMouse)",
        "scope": "checkpoint_a",
        "ch3b_test_id": "OreSlider_PC_Drag_0ms",
        "rationale": "Active ONLY when isDragging && isLastInputMouse: forces 0ms linear direct-follow during PC mouse drag while Touch drag retains 300ms spring.",
    },
    # --- HardcoreSwitch WorldImage _ge (EditWorld General thumbnail frame) ---
    ".ea01f37659eeb024aec6:after,.ea01f37659eeb024aec6:before": {
        "component": "HardcoreSwitch WorldImage _ge pseudo-elements (opacity 300ms, box-shadow 0ms 300ms)",
        "scope": "checkpoint_a",
        "ch3b_test_id": "HardcoreSwitch_800ms_pulse",
        "rationale": "Hardcore world thumbnail red overlay fade-out over 300ms when disabling Hardcore.",
    },
    ".e7e811db456f8cd6a36e:after,.e7e811db456f8cd6a36e:before": {
        "component": "HardcoreSwitch WorldImage _ge enabled state (opacity 0ms instant)",
        "scope": "checkpoint_a",
        "ch3b_test_id": "HardcoreSwitch_800ms_pulse",
        "rationale": "Hardcore world thumbnail instant 0ms opacity reveal on enabling Hardcore.",
    },
    ".e771f5b653881f46f3cd:after": {
        "component": "HardcoreSwitch WorldImage _ge animated border base (box-shadow 0ms linear)",
        "scope": "checkpoint_a",
        "ch3b_test_id": "HardcoreSwitch_800ms_pulse",
        "rationale": "Hardcore world thumbnail border box-shadow reset before 800ms pulse.",
    },
    ".e7e811db456f8cd6a36e.e771f5b653881f46f3cd:after": {
        "component": "HardcoreSwitch WorldImage _ge ember pulse + 400ms delayed shadow (800ms linear + box-shadow 400ms linear 400ms)",
        "scope": "checkpoint_a",
        "ch3b_test_id": "HardcoreSwitch_800ms_pulse",
        "rationale": "Combines 800ms border-color keyframe pulse (c0e8f968) with 400ms linear box-shadow transition delayed by 400ms.",
    },
    # --- EditWorld ResourcePackRow expandable details ---
    ".e0ca0eff2869297588cd": {
        "component": "EditWorld ResourcePackRow expandableWrapper (collapse height 100ms linear)",
        "scope": "checkpoint_a",
        "ch3b_test_id": "ResourcePackRow_100ms_collapse",
        "rationale": "EditWorld Resource/Behavior Pack row 100ms linear height collapse.",
    },
    ".ca937db2fafe42d3e545": {
        "component": "EditWorld ResourcePackRow expanded (expand 225ms cubic-bezier(0.34,1.56,0.64,1))",
        "scope": "checkpoint_a",
        "ch3b_test_id": "ResourcePackRow_225ms_expand",
        "rationale": "EditWorld Resource/Behavior Pack row 225ms spring overshoot height expand.",
    },
    # --- Out-of-scope routes (Achievements, Screenshots, MainMenu, Discovery, Play, Realms) ---
    ".fb1cdfcc107a5fef86a8": {
        "component": "AchievementDetails W$/z$ loading spinner overlay (500ms opacity ease-out)",
        "scope": "out_of_scope_route",
        "ch3b_test_id": None,
        "rationale": "Only mounted on /achievements route (outside Checkpoint A).",
    },
    ".ab0fff4b61eabb7130f5": {
        "component": "AchievementsSummary DV spinner overlay (500ms opacity ease-out)",
        "scope": "out_of_scope_route",
        "ch3b_test_id": None,
        "rationale": "Only mounted on /achievements summary route (outside Checkpoint A).",
    },
    ".b7585076afea217609d0": {
        "component": "ScreenshotGalleryItem pressable tile (transform 50ms ease-out)",
        "scope": "out_of_scope_route",
        "ch3b_test_id": None,
        "rationale": "Only mounted on /profile/screenshots route (outside Checkpoint A).",
    },
    ".c8484639bcafb45089bf": {
        "component": "MainMenu D8 Play/Marketplace buttons container (opacity,transform 0.8s var(--easing))",
        "scope": "out_of_scope_route",
        "ch3b_test_id": None,
        "rationale": "Only mounted on /main-menu route (outside Checkpoint A).",
    },
    ".c8484639bcafb45089bf.a035e4426640ea5ef87a": {
        "component": "MainMenu D8 button container variant (--transitionDuration 0.5s)",
        "scope": "out_of_scope_route",
        "ch3b_test_id": None,
        "rationale": "Only mounted on /main-menu route (outside Checkpoint A).",
    },
    ".c8484639bcafb45089bf.d99bdcbc735a2cd9636b": {
        "component": "MainMenu D8 button container variant (--transitionDuration 0.3s)",
        "scope": "out_of_scope_route",
        "ch3b_test_id": None,
        "rationale": "Only mounted on /main-menu route (outside Checkpoint A).",
    },
    ".c8484639bcafb45089bf.e41206926c008e78161a": {
        "component": "MainMenu D8 button container drag/disable override (transition-property:none)",
        "scope": "out_of_scope_route",
        "ch3b_test_id": None,
        "rationale": "Only mounted on /main-menu route (outside Checkpoint A).",
    },
    ".c7c964926dce084375a8": {
        "component": "MainMenu PaperDoll opacity fade (0.3s ease-out)",
        "scope": "out_of_scope_route",
        "ch3b_test_id": None,
        "rationale": "Only mounted on /main-menu PaperDoll widget (outside Checkpoint A).",
    },
    ".dd724f3a322f2bcb379c": {
        "component": "MainMenu DiscoverySection header fade (150ms opacity ease-out)",
        "scope": "out_of_scope_route",
        "ch3b_test_id": None,
        "rationale": "Only mounted on /main-menu Discovery area (outside Checkpoint A).",
    },
    ".dd724f3a322f2bcb379c.e4eb99c5270169f8163e": {
        "component": "MainMenu DiscoverySection header override (transition-property:none)",
        "scope": "out_of_scope_route",
        "ch3b_test_id": None,
        "rationale": "Only mounted on /main-menu Discovery area (outside Checkpoint A).",
    },
    ".b9db9745b546d2caaff8": {
        "component": "MainMenu Discovery content opacity (0.4s var(--discoveryEasing))",
        "scope": "out_of_scope_route",
        "ch3b_test_id": None,
        "rationale": "Only mounted on /main-menu Discovery area (outside Checkpoint A).",
    },
    ".a511c10ec97537284baa": {
        "component": "MainMenu Discovery pointer-events allow-discrete (0.3s delay)",
        "scope": "out_of_scope_route",
        "ch3b_test_id": None,
        "rationale": "Only mounted on /main-menu Discovery area (outside Checkpoint A).",
    },
    ".a511c10ec97537284baa.e78227aa1e748edf62d6": {
        "component": "MainMenu Discovery pointer-events active (0s delay)",
        "scope": "out_of_scope_route",
        "ch3b_test_id": None,
        "rationale": "Only mounted on /main-menu Discovery area (outside Checkpoint A).",
    },
    ".aa1efe0e0bf1e39ae830": {
        "component": "MainMenu Discovery drawer transform (0.3s var(--discoveryEasing))",
        "scope": "out_of_scope_route",
        "ch3b_test_id": None,
        "rationale": "Only mounted on /main-menu Discovery area (outside Checkpoint A).",
    },
    ".aa1efe0e0bf1e39ae830.e78227aa1e748edf62d6": {
        "component": "MainMenu Discovery drawer active (--transitionDuration 0.4s)",
        "scope": "out_of_scope_route",
        "ch3b_test_id": None,
        "rationale": "Only mounted on /main-menu Discovery area (outside Checkpoint A).",
    },
    ".ad5d9fa190f586003d03": {
        "component": "MainMenu Discovery scrim opacity (0.3s var(--discoveryEasing))",
        "scope": "out_of_scope_route",
        "ch3b_test_id": None,
        "rationale": "Only mounted on /main-menu Discovery area (outside Checkpoint A).",
    },
    ".aa1efe0e0bf1e39ae830.e65c25f0613a82599224,.ad5d9fa190f586003d03.e65c25f0613a82599224": {
        "component": "MainMenu Discovery manual drag override (transition-property:none)",
        "scope": "out_of_scope_route",
        "ch3b_test_id": None,
        "rationale": "Only mounted on /main-menu Discovery area (outside Checkpoint A).",
    },
    ".bbafb3072e420249f76e": {
        "component": "MainMenu Discovery scrollbar opacity/visibility (0.2s ease-out)",
        "scope": "out_of_scope_route",
        "ch3b_test_id": None,
        "rationale": "Only mounted on /main-menu Discovery area (outside Checkpoint A).",
    },
    ".e9125ab74ca19f0095e7": {
        "component": "MainMenu top buttons visibility allow-discrete (0.8s delay)",
        "scope": "out_of_scope_route",
        "ch3b_test_id": None,
        "rationale": "Only mounted on /main-menu route (outside Checkpoint A).",
    },
    ".e9125ab74ca19f0095e7.cb3954d874fe2f534e8a": {
        "component": "MainMenu top buttons visibility active (0s delay)",
        "scope": "out_of_scope_route",
        "ch3b_test_id": None,
        "rationale": "Only mounted on /main-menu route (outside Checkpoint A).",
    },
    ".b2b2170eff541dcc4be7": {
        "component": "MainMenu PaperDoll wrapper opacity (0.3s ease-in-out)",
        "scope": "out_of_scope_route",
        "ch3b_test_id": None,
        "rationale": "Only mounted on /main-menu route (outside Checkpoint A).",
    },
    ".b2b2170eff541dcc4be7.ff87fec91d49899e91fe": {
        "component": "MainMenu PaperDoll wrapper drag override (transition-property:none)",
        "scope": "out_of_scope_route",
        "ch3b_test_id": None,
        "rationale": "Only mounted on /main-menu route (outside Checkpoint A).",
    },
    ".c9d2eee29f1f3dff930a": {
        "component": "PlayerAvatarsOnlineInWorld Qte loading opacity (200ms ease-out)",
        "scope": "out_of_scope_route",
        "ch3b_test_id": None,
        "rationale": "Only mounted on Play/Worlds/Realms world cards (outside Checkpoint A).",
    },
    ".d4e38a295ed7a669478b": {
        "component": "Realms SavesScreen SaveListItem collapse (height 100ms linear)",
        "scope": "out_of_scope_route",
        "ch3b_test_id": None,
        "rationale": "Only mounted on Realms SavesScreen route (outside Checkpoint A).",
    },
    ".e38ca5530992b5ef088e": {
        "component": "Realms SavesScreen SaveListItem expand (225ms cubic-bezier(0.34,1.56,0.64,1))",
        "scope": "out_of_scope_route",
        "ch3b_test_id": None,
        "rationale": "Only mounted on Realms SavesScreen route (outside Checkpoint A).",
    },
    ".bd1daca04aaaa3281547": {
        "component": "Realms ChooseRealmRoute loading overlay (500ms opacity ease-out)",
        "scope": "out_of_scope_route",
        "ch3b_test_id": None,
        "rationale": "Only mounted on Realms ChooseRealm route (outside Checkpoint A).",
    },
    ".ba53eb91b386c80c985b": {
        "component": "RealmsStoriesSettings loading overlay (500ms opacity ease-out)",
        "scope": "out_of_scope_route",
        "ch3b_test_id": None,
        "rationale": "Only mounted on Realms Stories Settings route (outside Checkpoint A).",
    },
    ".e393f1dbca4a701f8ab1": {
        "component": "Realms ChooseSlotRoute loading overlay (500ms opacity ease-out)",
        "scope": "out_of_scope_route",
        "ch3b_test_id": None,
        "rationale": "Only mounted on Realms ChooseSlot route (outside Checkpoint A).",
    },
}


# JSON UI `toast_screen.json` animations & snackbar/popup control bindings.
# Durations & easings verified directly against Bedrock 1.26.71 C++ binary (`docs/native_toast_truth.json`):
#   - Popup (`toast_screen.popup`):    500ms enter / 400ms exit linear
#   - Snackbar (`toast_screen.snackbar`): 200ms enter / 150ms exit linear
JSONUI_ANIM_REGISTRY: Dict[str, Dict[str, Any]] = {
    "toast_screen.popup_anim": {
        "component": "vanilla/ui/toast_screen.json popup_anim (offset linear: 500/400ms popup, 200/150ms snackbar)",
        "scope": "checkpoint_a",
        "ch3b_test_id": "OreToast_600ms_top",
        "additional_ch3b_test_ids": ["OreSnackbar_250ms_bottom"],
        "default_duration_ms": 500,
        "rationale": "Shared JSON UI offset animation (`$popup_distance_from -> $popup_distance_to`, linear) instantiated at 500ms enter / 400ms exit for top OreToast (`popup`) and 200ms enter / 150ms exit for bottom OreSnackbar (`snackbar`) per Bedrock 1.26.71 `docs/native_toast_truth.json`.",
    },
    "toast_screen.fade_anim_snackbar": {
        "component": "vanilla/ui/toast_screen.json fade_anim_snackbar (alpha linear 200/150ms for snackbar body/text)",
        "scope": "checkpoint_a",
        "ch3b_test_id": "OreSnackbar_250ms_bottom",
        "default_duration_ms": 200,
        "rationale": "Linear alpha fade-in (200ms, 0->1) / fade-out (150ms, 1->0) on Ore UI JSON UI snackbar background & text (`docs/native_toast_truth.json`).",
    },
    "toast_screen.fade_anim_snackbar_background": {
        "component": "vanilla/ui/toast_screen.json fade_anim_snackbar_background (alpha linear 200/150ms for snackbar 2px shadow @ 0.45)",
        "scope": "checkpoint_a",
        "ch3b_test_id": "OreSnackbar_250ms_bottom",
        "default_duration_ms": 200,
        "rationale": "Linear alpha fade-in (200ms, 0->0.45) / fade-out (150ms, 0.45->0) on Ore UI JSON UI snackbar bottom/right 2px shadow (`docs/native_toast_truth.json`).",
    },
    "toast_screen.snackbar": {
        "component": "vanilla/ui/toast_screen.json snackbar control (bottom_middle, 12px height, 2px black shadow @ 0.45, 200ms/150ms linear)",
        "scope": "checkpoint_a",
        "ch3b_test_id": "OreSnackbar_250ms_bottom",
        "default_duration_ms": 200,
        "default_easing": "linear",
        "rationale": "Official JSON UI Ore UI snackbar binding `@toast_screen.popup_anim` (200ms enter [0,0]->[0,-26] / 150ms exit [0,-26]->[0,-18]), `@toast_screen.fade_anim_snackbar`, and `@toast_screen.fade_anim_snackbar_background` (`docs/native_toast_truth.json`).",
    },
    "toast_screen.popup": {
        "component": "vanilla/ui/toast_screen.json popup control (top_middle system toast notification, 500ms/400ms linear)",
        "scope": "checkpoint_a",
        "ch3b_test_id": "OreToast_600ms_top",
        "default_duration_ms": 500,
        "default_easing": "linear",
        "rationale": "Official JSON UI top-middle system toast popup binding `@toast_screen.popup_anim` (500ms enter [0,0]->[0,32] / 400ms exit [0,32]->[0,0], `textures/ui/greyBorder` 9-slice, `docs/native_toast_truth.json`).",
    },
    "toast_screen.fade_anim_wait": {
        "component": "vanilla/ui/toast_screen.json fade_anim_wait (formfitting_alpha_toast 3.0s wait)",
        "scope": "out_of_scope_route",
        "ch3b_test_id": None,
        "default_duration_ms": 3000,
        "rationale": "Used exclusively by legacy `formfitting_alpha_toast` (not Ore UI snackbar/toast).",
    },
    "toast_screen.fade_anim_end": {
        "component": "vanilla/ui/toast_screen.json fade_anim_end (formfitting_alpha_toast 0.15s alpha fade-out)",
        "scope": "out_of_scope_route",
        "ch3b_test_id": None,
        "default_duration_ms": 150,
        "rationale": "Used exclusively by legacy `formfitting_alpha_toast` (not Ore UI snackbar/toast).",
    },
}


# ---------------------------------------------------------------------------
# Parsers (CSS, JS cross-reference, JSONC toast_screen.json)
# ---------------------------------------------------------------------------
def resolve_official_hbui_files(hbui_dir: Path, css_override: Optional[Path], js_override: Optional[Path]) -> Tuple[Path, Path]:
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


def parse_css_time_ms(token: str) -> Optional[float]:
    m = re.match(r"^\s*([+-]?(?:\d+\.?\d*|\.\d+))(ms|s)\s*$", token.strip(), re.I)
    if not m:
        return None
    val = float(m.group(1))
    unit = m.group(2).lower()
    ms = val if unit == "ms" else val * 1000.0
    return int(round(ms)) if abs(ms - round(ms)) < 1e-6 else round(ms, 3)


def parse_css_declarations(body: str) -> List[Tuple[str, str]]:
    decls: List[Tuple[str, str]] = []
    for chunk in body.split(";"):
        chunk = chunk.strip()
        if not chunk or ":" not in chunk:
            continue
        prop, val = chunk.split(":", 1)
        decls.append((prop.strip(), val.strip()))
    return decls


def parse_css_ast(css_text: str) -> Tuple[List[Tuple[str, str]], List[Tuple[str, str]], Dict[str, str]]:
    """Extract all `@keyframes`, all regular selector rules, and CSS custom property values."""
    keyframes: List[Tuple[str, str]] = []
    rules: List[Tuple[str, str]] = []
    css_vars: Dict[str, str] = {}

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
                if css_text[j] == "{":
                    depth += 1
                elif css_text[j] == "}":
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
        sel = re.sub(r"\s+", " ", css_text[i:brace]).strip()
        end = css_text.find("}", brace)
        if end == -1:
            break
        body = css_text[brace + 1 : end].strip()
        rules.append((sel, body))
        for prop, val in parse_css_declarations(body):
            if prop.startswith("--") and prop not in css_vars:
                css_vars[prop] = val
        i = end + 1

    return keyframes, rules, css_vars


def extract_easing_from_value(val: str, css_vars: Dict[str, str]) -> Optional[str]:
    v = val.strip()
    m_var = re.search(r"var\((--[A-Za-z0-9_-]+)\)", v)
    if m_var:
        resolved = css_vars.get(m_var.group(1))
        if resolved:
            return f"{resolved} (via {m_var.group(0)})"
        return m_var.group(0)
    m_cb = re.search(r"cubic-bezier\([^)]+\)", v)
    if m_cb:
        return m_cb.group(0)
    m_st = re.search(r"steps\([^)]+\)", v)
    if m_st:
        return m_st.group(0)
    for kw in ("step-start", "step-end", "ease-in-out", "ease-out", "ease-in", "ease", "linear"):
        if re.search(rf"(?<![a-zA-Z0-9_-]){re.escape(kw)}(?![a-zA-Z0-9_-])", v):
            return kw
    return None


def parse_transition_timing(
    decls: List[Tuple[str, str]],
    css_vars: Dict[str, str],
) -> Tuple[Optional[Any], Optional[str], Optional[Any], List[str]]:
    """Parse (duration_ms, easing, delay_ms, properties) from CSS transition declarations."""
    dmap = {k: v for k, v in decls}
    local_vars = dict(css_vars)
    for k, v in decls:
        if k.startswith("--"):
            local_vars[k] = v

    duration_ms: Optional[Any] = None
    delay_ms: Optional[Any] = None
    easing: Optional[str] = None
    props: List[str] = []

    if "transition" in dmap:
        raw_t = dmap["transition"].strip()
        if raw_t == "none":
            return 0, "none", 0, ["none"]
        # Split top-level comma clauses (respecting parentheses)
        clauses = re.split(r",(?![^()]*\))", raw_t)
        durs: List[Any] = []
        delays: List[Any] = []
        easings: List[str] = []
        for cl in clauses:
            toks = re.findall(r"cubic-bezier\([^)]+\)|steps\([^)]+\)|var\([^)]+\)|[^\s]+", cl.strip())
            times_here: List[Any] = []
            for tok in toks:
                tm = parse_css_time_ms(tok)
                if tm is not None:
                    times_here.append(tm)
                else:
                    ez = extract_easing_from_value(tok, local_vars)
                    if ez:
                        easings.append(ez)
                    elif tok not in ("forwards", "backwards", "both", "none", "allow-discrete", "normal"):
                        if tok not in props:
                            props.append(tok)
            if len(times_here) >= 1:
                durs.append(times_here[0])
            if len(times_here) >= 2:
                delays.append(times_here[1])
        if durs:
            duration_ms = durs[0] if len(durs) == 1 else max(durs)
        if delays:
            delay_ms = delays[0] if len(delays) == 1 else delays
        if easings:
            easing = easings[0] if len(set(easings)) == 1 else ", ".join(easings)

    if "transition-property" in dmap:
        raw_p = dmap["transition-property"].strip()
        props = [x.strip() for x in raw_p.split(",") if x.strip()]
        if raw_p == "none":
            duration_ms = 0
            easing = "none"

    if "transition-duration" in dmap:
        raw_d = dmap["transition-duration"].strip()
        m_var = re.match(r"^var\((--[A-Za-z0-9_-]+)\)$", raw_d)
        if m_var and m_var.group(1) in local_vars:
            raw_d = local_vars[m_var.group(1)]
        parsed = parse_css_time_ms(raw_d)
        if parsed is not None:
            duration_ms = parsed

    if "--transitionDuration" in dmap and duration_ms is None:
        parsed = parse_css_time_ms(dmap["--transitionDuration"])
        if parsed is not None:
            duration_ms = parsed

    if "transition-delay" in dmap:
        parsed = parse_css_time_ms(dmap["transition-delay"])
        if parsed is not None:
            delay_ms = parsed

    if "transition-timing-function" in dmap:
        ez = extract_easing_from_value(dmap["transition-timing-function"], local_vars)
        if ez:
            easing = ez

    if duration_ms is not None and easing is None:
        easing = "ease"

    return duration_ms, easing, delay_ms, props


def parse_animation_binding_for_keyframe(
    kf_name: str,
    all_rules: List[Tuple[str, str]],
    css_vars: Dict[str, str],
) -> Dict[str, Any]:
    """Find CSS rules binding `kf_name` (and shared sibling class rules) to extract duration/easing/delay."""
    direct_rules: List[Tuple[str, str]] = []
    for sel, body in all_rules:
        if kf_name in body:
            direct_rules.append((sel, body))

    bound_selectors = [s for s, _ in direct_rules]
    bound_classes = set()
    for sel in bound_selectors:
        for c in re.findall(r"\.([a-f0-9]{20})", sel):
            bound_classes.add(c)

    # Also gather companion rules that define animation-duration / animation-timing-function on the same class
    companion_rules: List[Tuple[str, str]] = list(direct_rules)
    for sel, body in all_rules:
        if (sel, body) in direct_rules:
            continue
        if "animation" not in body:
            continue
        sel_classes = set(re.findall(r"\.([a-f0-9]{20})", sel))
        if sel_classes & bound_classes:
            companion_rules.append((sel, body))

    duration_ms: Optional[Any] = None
    delay_ms: Optional[Any] = None
    easing: Optional[str] = None
    iteration_count: Optional[str] = None
    fill_mode: Optional[str] = None
    direction: Optional[str] = None

    for _sel, body in companion_rules:
        decls = parse_css_declarations(body)
        dmap = {k: v for k, v in decls}

        # Determine index if comma-separated multi-animation rule
        kf_idx = 0
        if "animation-name" in dmap:
            names = [x.strip() for x in dmap["animation-name"].split(",")]
            if kf_name in names:
                kf_idx = names.index(kf_name)

        def _pick(raw_val: str) -> str:
            parts = re.split(r",(?![^()]*\))", raw_val)
            return parts[kf_idx].strip() if kf_idx < len(parts) else parts[0].strip()

        if "animation" in dmap and dmap["animation"].strip() != "none":
            raw_a = dmap["animation"].strip()
            toks = re.findall(r"cubic-bezier\([^)]+\)|steps\([^)]+\)|var\([^)]+\)|[^\s]+", raw_a)
            times: List[Any] = []
            for tok in toks:
                tm = parse_css_time_ms(tok)
                if tm is not None:
                    times.append(tm)
                else:
                    ez = extract_easing_from_value(tok, css_vars)
                    if ez and easing is None:
                        easing = ez
                    elif tok in ("forwards", "backwards", "both") and fill_mode is None:
                        fill_mode = tok
                    elif tok in ("infinite",) and iteration_count is None:
                        iteration_count = tok
                    elif tok in ("alternate", "reverse", "alternate-reverse") and direction is None:
                        direction = tok
            if times and duration_ms is None:
                duration_ms = times[0]
            if len(times) >= 2 and delay_ms is None:
                delay_ms = times[1]

        if "animation-duration" in dmap and duration_ms is None:
            duration_ms = parse_css_time_ms(_pick(dmap["animation-duration"]))
        if "animation-delay" in dmap and delay_ms is None:
            delay_ms = parse_css_time_ms(_pick(dmap["animation-delay"]))
        if "animation-timing-function" in dmap and easing is None:
            easing = extract_easing_from_value(_pick(dmap["animation-timing-function"]), css_vars)
        if "animation-iteration-count" in dmap and iteration_count is None:
            iteration_count = _pick(dmap["animation-iteration-count"])
        if "animation-fill-mode" in dmap and fill_mode is None:
            fill_mode = _pick(dmap["animation-fill-mode"])
        if "animation-direction" in dmap and direction is None:
            direction = _pick(dmap["animation-direction"])

    # Special case: KeybindCapture chevrons `.eba88926` / `.a7852df8` inherit timing from `.d9e60f04726fb3cdc116` (Gme)
    if duration_ms is None and kf_name in ("cc5ff268d8706e7e3d7b", "c99acadf06ce73a36fdd"):
        for sel, body in all_rules:
            if ".d9e60f04726fb3cdc116" in sel:
                dmap = {k: v for k, v in parse_css_declarations(body)}
                duration_ms = parse_css_time_ms(dmap.get("animation-duration", ""))
                delay_ms = parse_css_time_ms(dmap.get("animation-delay", ""))
                easing = extract_easing_from_value(dmap.get("animation-timing-function", ""), css_vars)
                iteration_count = dmap.get("animation-iteration-count")
                fill_mode = dmap.get("animation-fill-mode")
                direction = dmap.get("animation-direction")
                bound_selectors.append(sel)
                break

    # Special case: NewPlayerPath doll bounce `.fbba0053 .a394ac9f` inherits timing from `.a394ac9f38a76e8154d8`
    if duration_ms is None and kf_name == "a2d3b186c67e8a4ecabb":
        for sel, body in all_rules:
            if sel.strip() == ".a394ac9f38a76e8154d8":
                dmap = {k: v for k, v in parse_css_declarations(body)}
                duration_ms = parse_css_time_ms(dmap.get("animation-duration", ""))
                easing = extract_easing_from_value(dmap.get("animation-timing-function", ""), css_vars)
                bound_selectors.append(sel)
                break

    if duration_ms is not None and easing is None:
        easing = "ease"

    return {
        "bound_selectors": sorted(set(bound_selectors)),
        "duration_ms": duration_ms,
        "delay_ms": delay_ms,
        "easing": easing,
        "iteration_count": iteration_count,
        "fill_mode": fill_mode,
        "direction": direction,
    }


def cross_reference_js(tokens: List[str], js_text: str) -> Dict[str, Any]:
    """Locate class/keyframe tokens in official `index-*.js` and extract component/namespace hints."""
    matched_tokens: List[str] = []
    first_pos: Optional[int] = None
    oms: List[str] = []
    testids: List[str] = []
    screen_ids: List[str] = []

    for tok in tokens:
        pos = js_text.find(tok)
        if pos == -1:
            continue
        matched_tokens.append(tok)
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
        "matched_js_tokens": matched_tokens,
        "js_first_offset": first_pos,
        "js_namespaces": oms,
        "js_testids": testids,
        "js_screen_ids": screen_ids,
    }


def strip_jsonc_comments(text: str) -> str:
    out: List[str] = []
    in_str = False
    esc = False
    i = 0
    n = len(text)
    while i < n:
        c = text[i]
        if in_str:
            out.append(c)
            if esc:
                esc = False
            elif c == "\\":
                esc = True
            elif c == '"':
                in_str = False
            i += 1
        else:
            if c == '"':
                in_str = True
                out.append(c)
                i += 1
            elif c == "/" and i + 1 < n and text[i + 1] == "/":
                while i < n and text[i] != "\n":
                    i += 1
            elif c == "/" and i + 1 < n and text[i + 1] == "*":
                i += 2
                while i + 1 < n and not (text[i] == "*" and text[i + 1] == "/"):
                    i += 1
                i += 2
            else:
                out.append(c)
                i += 1
    return "".join(out)


def parse_toast_screen_anims(toast_path: Path) -> List[Dict[str, Any]]:
    """Parse all `anim_type` definitions and `snackbar`/`popup` animation bindings from `toast_screen.json`."""
    raw = toast_path.read_text(encoding="utf-8")
    data = json.loads(strip_jsonc_comments(raw))
    ns = str(data.get("namespace") or "toast_screen")
    entries: List[Dict[str, Any]] = []

    # Collect default timing variables from formfitting_alpha_toast for wait/fade resolving
    ff = data.get("formfitting_alpha_toast") or {}
    default_vars = {
        "$display_time": ff.get("$display_time", 3.0),
        "$transition_in_time": ff.get("$transition_in_time", 0.15),
        "$transition_out_time": ff.get("$transition_out_time", 0.15),
    }

    for key, val in data.items():
        if not isinstance(val, dict):
            continue
        base_name = key.split("@", 1)[0]
        full_key = f"{ns}.{base_name}"
        is_anim_def = "anim_type" in val
        is_toast_control = base_name in ("snackbar", "popup")
        if not (is_anim_def or is_toast_control):
            continue

        reg = JSONUI_ANIM_REGISTRY.get(full_key)
        if is_anim_def:
            raw_dur = val.get("duration")
            dur_ms: Optional[Any] = None
            if isinstance(raw_dur, (int, float)):
                dur_ms = int(round(float(raw_dur) * 1000.0))
            elif isinstance(raw_dur, str) and raw_dur in default_vars:
                dur_ms = int(round(float(default_vars[raw_dur]) * 1000.0))
            elif reg and "default_duration_ms" in reg:
                dur_ms = reg["default_duration_ms"]

            easing = str(val.get("easing") or val.get("anim_type") or "linear")
            raw_rule = json.dumps({key: val}, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
            props = [str(val.get("anim_type"))]
        else:
            dur_ms = reg.get("default_duration_ms") if reg else None
            easing = reg.get("default_easing", "linear") if reg else "linear"
            binding_summary = {
                "control": key,
                "anchor_from": val.get("anchor_from") or val.get("$toast_anchor_from|default"),
                "anchor_to": val.get("anchor_to") or val.get("$toast_anchor_to|default"),
                "anims": val.get("anims"),
                "$offset_anims|default": val.get("$offset_anims|default"),
                "$alpha_anims|default": val.get("$alpha_anims|default"),
                "$background_alpha_anims|default": val.get("$background_alpha_anims|default"),
            }
            raw_rule = json.dumps(binding_summary, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
            props = ["offset", "alpha"] if base_name == "snackbar" else ["offset"]

        entries.append({
            "id": f"jsonui_{base_name}",
            "kind": "jsonui_anim",
            "css_name_or_selector": full_key,
            "raw_rule": raw_rule,
            "duration_ms": dur_ms,
            "delay_ms": 0,
            "easing": easing,
            "properties": props,
            "js_component_hint": reg["component"] if reg else f"UNMAPPED JSON UI: {full_key}",
            "scope": reg["scope"] if reg else "checkpoint_a",
            "ch3b_test_id": reg["ch3b_test_id"] if reg else None,
            "additional_ch3b_test_ids": list(reg.get("additional_ch3b_test_ids", [])) if reg else [],
            "rationale": reg.get("rationale", "") if reg else "UNMAPPED_RULE",
            "source_file": toast_path.name,
            "registry_mapped": reg is not None,
        })

    return entries


# ---------------------------------------------------------------------------
# Manifest Builder & Strict `--check` Validator
# ---------------------------------------------------------------------------
def build_manifest(css_path: Path, js_path: Path, toast_path: Path) -> Dict[str, Any]:
    css_text = css_path.read_text(encoding="utf-8")
    js_text = js_path.read_text(encoding="utf-8")
    keyframes, all_rules, css_vars = parse_css_ast(css_text)

    rules_out: List[Dict[str, Any]] = []

    # 1. All @keyframes
    for idx, (kf_name, kf_body) in enumerate(keyframes, 1):
        binding = parse_animation_binding_for_keyframe(kf_name, all_rules, css_vars)
        reg = KEYFRAME_REGISTRY.get(kf_name)
        ref_tokens = [kf_name] + sorted(
            {c for sel in binding["bound_selectors"] for c in re.findall(r"\.([a-f0-9]{20})", sel)}
        )
        js_xref = cross_reference_js(ref_tokens, js_text)

        dur_ms = binding["duration_ms"]
        if dur_ms is None and reg and "default_duration_ms" in reg:
            dur_ms = reg["default_duration_ms"]
        easing = binding["easing"]
        if easing is None and reg and "default_easing" in reg:
            easing = reg["default_easing"]

        hint = reg["component"] if reg else (
            f"UNMAPPED keyframes {kf_name} (ns={js_xref['js_namespaces']}, tid={js_xref['js_testids']})"
        )
        if js_xref["js_namespaces"] or js_xref["js_testids"]:
            hint_meta = []
            if js_xref["js_namespaces"]:
                hint_meta.append("ns=" + ",".join(js_xref["js_namespaces"]))
            if js_xref["js_testids"]:
                hint_meta.append("testid=" + ",".join(js_xref["js_testids"]))
            hint = f"{hint} [{'; '.join(hint_meta)}]"

        props = sorted(
            set(
                re.findall(
                    r"(?<![a-zA-Z0-9_-])(transform|opacity|left|right|width|height|background-position|background-color|border-color)(?=\s*:)",
                    kf_body,
                )
            )
        )

        rules_out.append({
            "id": f"kf_{idx:02d}_{kf_name[:8]}",
            "kind": "keyframes",
            "css_name_or_selector": f"@keyframes {kf_name}",
            "raw_rule": f"@keyframes {kf_name}{{{kf_body}}}",
            "duration_ms": dur_ms,
            "delay_ms": binding["delay_ms"] if binding["delay_ms"] is not None else 0,
            "easing": easing,
            "iteration_count": binding["iteration_count"],
            "fill_mode": binding["fill_mode"],
            "direction": binding["direction"],
            "properties": props,
            "bound_selectors": binding["bound_selectors"],
            "js_component_hint": hint,
            "js_offset": js_xref["js_first_offset"],
            "scope": reg["scope"] if reg else "checkpoint_a",
            "ch3b_test_id": reg["ch3b_test_id"] if reg else None,
            "additional_ch3b_test_ids": list(reg.get("additional_ch3b_test_ids", [])) if reg else [],
            "rationale": reg.get("rationale", "") if reg else "UNMAPPED_RULE",
            "source_file": css_path.name,
            "registry_mapped": reg is not None,
        })

    # 2. All CSS transition rules
    t_idx = 0
    for sel, body in all_rules:
        if not re.search(r"(?:^|;)\s*(?:transition|--transition)", body):
            continue
        t_idx += 1
        decls = parse_css_declarations(body)
        trans_decls = [
            f"{k}:{v}" for k, v in decls if k.startswith("transition") or k.startswith("--transition") or k.startswith("animation")
        ]
        dur_ms, easing, delay_ms, props = parse_transition_timing(decls, css_vars)
        reg = TRANSITION_REGISTRY.get(sel)

        if reg and "resolved_duration_ms" in reg and dur_ms is None:
            dur_ms = reg["resolved_duration_ms"]
        if reg and "resolved_easing" in reg:
            easing = reg["resolved_easing"]
        if dur_ms is None and delay_ms is not None:
            dur_ms = 0
        if easing is None and dur_ms is not None:
            easing = "discrete" if "transition-behavior:allow-discrete" in body else "ease"

        cls_tokens = sorted(set(re.findall(r"\.([a-f0-9]{20})", sel)))
        js_xref = cross_reference_js(cls_tokens, js_text)

        hint = reg["component"] if reg else (
            f"UNMAPPED transition {sel} (ns={js_xref['js_namespaces']}, tid={js_xref['js_testids']})"
        )
        if js_xref["js_namespaces"] or js_xref["js_testids"]:
            hint_meta = []
            if js_xref["js_namespaces"]:
                hint_meta.append("ns=" + ",".join(js_xref["js_namespaces"]))
            if js_xref["js_testids"]:
                hint_meta.append("testid=" + ",".join(js_xref["js_testids"]))
            hint = f"{hint} [{'; '.join(hint_meta)}]"

        sel_hash = hashlib.sha1(sel.encode("utf-8")).hexdigest()[:8]
        rules_out.append({
            "id": f"tr_{t_idx:02d}_{sel_hash}",
            "kind": "transition",
            "css_name_or_selector": sel,
            "raw_rule": f"{sel}{{{';'.join(trans_decls)}}}",
            "duration_ms": dur_ms,
            "delay_ms": delay_ms if delay_ms is not None else 0,
            "easing": easing,
            "properties": props,
            "js_component_hint": hint,
            "js_offset": js_xref["js_first_offset"],
            "scope": reg["scope"] if reg else "checkpoint_a",
            "ch3b_test_id": reg["ch3b_test_id"] if reg else None,
            "additional_ch3b_test_ids": list(reg.get("additional_ch3b_test_ids", [])) if reg else [],
            "rationale": reg.get("rationale", "") if reg else "UNMAPPED_RULE",
            "source_file": css_path.name,
            "registry_mapped": reg is not None,
        })

    # 3. All JSON UI toast_screen.json animation definitions & snackbar/popup bindings
    jsonui_rules = parse_toast_screen_anims(toast_path)
    rules_out.extend(jsonui_rules)

    # Compute deterministic summary stats
    ck_a_rules = [r for r in rules_out if r["scope"] == "checkpoint_a"]
    oos_rules = [r for r in rules_out if r["scope"] == "out_of_scope_route"]
    unique_test_ids = sorted(
        {
            tid
            for r in ck_a_rules
            for tid in ([r["ch3b_test_id"]] + list(r.get("additional_ch3b_test_ids") or []))
            if tid
        }
    )

    return {
        "schema_version": "1.0",
        "bedrock_version": "1.26.71",
        "netease_version": "3.11.0.499929",
        "sources": {
            "hbui_css": css_path.name,
            "hbui_js": js_path.name,
            "toast_screen_json": "vanilla/ui/toast_screen.json",
        },
        "summary": {
            "total_rules": len(rules_out),
            "keyframes_count": sum(1 for r in rules_out if r["kind"] == "keyframes"),
            "transition_count": sum(1 for r in rules_out if r["kind"] == "transition"),
            "jsonui_anim_count": sum(1 for r in rules_out if r["kind"] == "jsonui_anim"),
            "checkpoint_a_count": len(ck_a_rules),
            "checkpoint_a_bound_count": sum(1 for r in ck_a_rules if isinstance(r.get("ch3b_test_id"), str) and r["ch3b_test_id"].strip()),
            "out_of_scope_route_count": len(oos_rules),
            "unmapped_rules_count": sum(1 for r in rules_out if not r.get("registry_mapped")),
            "unique_ch3b_test_ids": unique_test_ids,
        },
        "rules": rules_out,
    }


def validate_manifest(manifest: Dict[str, Any], on_disk_path: Optional[Path] = None) -> List[str]:
    """Return list of hard gate failure messages; empty list means 100% PASS."""
    errors: List[str] = []
    rules = manifest.get("rules") or []
    if not rules:
        errors.append("Manifest contains zero rules.")
        return errors

    required_fields = (
        "id",
        "kind",
        "css_name_or_selector",
        "raw_rule",
        "duration_ms",
        "easing",
        "js_component_hint",
        "scope",
        "ch3b_test_id",
    )

    seen_ids = set()
    for r in rules:
        rid = r.get("id", "<missing-id>")
        if rid in seen_ids:
            errors.append(f"Duplicate rule id: {rid}")
        seen_ids.add(rid)

        for field in required_fields:
            if field not in r:
                errors.append(f"Rule {rid} missing required field '{field}'.")

        if r.get("kind") not in ("keyframes", "transition", "jsonui_anim"):
            errors.append(f"Rule {rid} has invalid kind: {r.get('kind')!r}")

        if r.get("scope") not in ("checkpoint_a", "out_of_scope_route"):
            errors.append(f"Rule {rid} has invalid scope: {r.get('scope')!r}")

        if not r.get("registry_mapped"):
            errors.append(
                f"Unmapped official rule {rid} ({r.get('kind')} {r.get('css_name_or_selector')}) "
                f"— classify it in extract_animation_manifest.py!"
            )

        if r.get("scope") == "checkpoint_a":
            tid = r.get("ch3b_test_id")
            if not isinstance(tid, str) or not tid.strip():
                errors.append(
                    f"Checkpoint A rule {rid} ({r.get('css_name_or_selector')}) is missing non-null ch3b_test_id!"
                )
            elif tid == "synced_native_bevel_2px":
                if not str(r.get("rationale") or "").strip():
                    errors.append(f"Rule {rid} uses synced_native_bevel_2px without explicit rationale!")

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
                        f"On-disk {on_disk_path} is stale / out of sync with live official CSS/JS/toast_screen.json! "
                        f"Re-run tools/extract_animation_manifest.py to regenerate."
                    )

    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--hbui-dir", type=Path, default=DEFAULT_HBUI_DIR)
    parser.add_argument("--css", type=Path, default=None, help="Explicit path to official index-*.css")
    parser.add_argument("--js", type=Path, default=None, help="Explicit path to official index-*.js")
    parser.add_argument("--toast-json", type=Path, default=DEFAULT_TOAST_JSON)
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT_PATH)
    parser.add_argument(
        "--check",
        action="store_true",
        help="Validate live official CSS/JS/toast_screen.json and on-disk manifest; exit non-zero on any unbound Checkpoint A rule or drift.",
    )
    args = parser.parse_args()

    css_path, js_path = resolve_official_hbui_files(args.hbui_dir, args.css, args.js)
    manifest = build_manifest(css_path, js_path, args.toast_json)

    if args.check:
        errors = validate_manifest(manifest, on_disk_path=args.out)
        if errors:
            for err in errors:
                print(f"[FAIL] {err}", file=sys.stderr)
            return 1
        s = manifest["summary"]
        print(
            f"[PASS] animation_manifest.json verified: {s['total_rules']} rules "
            f"(keyframes={s['keyframes_count']}, transition={s['transition_count']}, jsonui_anim={s['jsonui_anim_count']}), "
            f"checkpoint_a={s['checkpoint_a_bound_count']}/{s['checkpoint_a_count']} bound, "
            f"out_of_scope={s['out_of_scope_route_count']}, "
            f"unique_ch3b_test_ids={len(s['unique_ch3b_test_ids'])}"
        )
        return 0

    errors = validate_manifest(manifest, on_disk_path=None)
    if errors:
        for err in errors:
            print(f"[FAIL] {err}", file=sys.stderr)
        return 1

    args.out.parent.mkdir(parents=True, exist_ok=True)
    rendered = json.dumps(manifest, ensure_ascii=False, indent=2) + "\n"
    args.out.write_text(rendered, encoding="utf-8", newline="\n")
    s = manifest["summary"]
    print(
        f"[OK] Wrote {args.out}: {s['total_rules']} rules "
        f"(keyframes={s['keyframes_count']}, transition={s['transition_count']}, jsonui_anim={s['jsonui_anim_count']}), "
        f"checkpoint_a={s['checkpoint_a_bound_count']}/{s['checkpoint_a_count']} bound, "
        f"out_of_scope={s['out_of_scope_route_count']}, "
        f"unique_ch3b_test_ids={len(s['unique_ch3b_test_ids'])}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
