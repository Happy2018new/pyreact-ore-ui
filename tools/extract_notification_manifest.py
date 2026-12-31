#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Official Bedrock 1.26.71 Mealy Side-Effect Notification Manifest Extractor (Stage 15 — §15.1 Stage 2.2).

Parses READ-ONLY official Bedrock 1.26.71 sources:
  1. `D:\\Program\\Minecraft\\data\\gui\\dist\\hbui\\index-a4f182116a64afbf2657.js`
     - Automatically scans EVERY `queueSnackbar(` call site in the entire bundle
       (recording exact byte offset, raw argument, enclosing `om`/`bx` namespaces,
       and short code context) with ZERO unmapped sites permitted in `--check` mode.
     - Dynamically locates Settings `general.buildInfo` (`vanilla.menus.settingsActionQuery`)
       C++ notification bridge offset.
  2. `D:\\Program\\Minecraft\\data\\resource_packs\\oreui\\texts\\zh_CN.lang`
  3. `D:\\Program\\Minecraft\\data\\resource_packs\\vanilla\\texts\\zh_CN.lang`
     - Dynamically resolves EVERY `official_zh_cn_template` straight from official
       `.lang` files (never hand-coded guesses!).
  4. `docs/native_toast_truth.json`
     - Pulls verified Bedrock 1.26.71 C++ `ToastManager` duration presets (`0x22b`:
       preset 0 -> 3.0s + min(3.0s, byte_len * 0.05s); preset 1 -> 10.0s; preset 2 -> 30.0s),
       FIFO queue semantics, and `random.toast` sound rules.

Writes deterministic `docs/notification_manifest.json` for Ch4 Mealy side-effect verification
(asserting `Lambda(s, a) = o`: trigger vs silence, exact `zh_CN` text template, throttle,
display duration formula, and FIFO queue behavior across all Checkpoint A screens).

Usage:
  python -X utf8 tools/extract_notification_manifest.py
  python -X utf8 tools/extract_notification_manifest.py --check
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

REPO_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_HBUI_DIR = Path(r"D:\Program\Minecraft\data\gui\dist\hbui")
DEFAULT_OREUI_LANG = Path(r"D:\Program\Minecraft\data\resource_packs\oreui\texts\zh_CN.lang")
DEFAULT_VANILLA_LANG = Path(r"D:\Program\Minecraft\data\resource_packs\vanilla\texts\zh_CN.lang")
DEFAULT_TOAST_TRUTH = REPO_ROOT / "docs" / "native_toast_truth.json"
DEFAULT_OUT_PATH = REPO_ROOT / "docs" / "notification_manifest.json"


# ---------------------------------------------------------------------------
# Authoritative Audit Rules for ALL 58 `queueSnackbar(` Sites in index-*.js
# ---------------------------------------------------------------------------
# Each rule matches a unique context substring around `queueSnackbar(`.
# Any new/unmatched `queueSnackbar(` call in an updated bundle immediately FAILS `--check`.
SITE_AUDIT_RULES: List[Dict[str, Any]] = [
    # --- Out-of-scope: Social Matchmaking ExitQueueModal ---
    {
        "match": 'om("ExitQueueModal"),a=vB(),r=Wo(Ix),l=J(t=>()=>{a(),t.queueSnackbar(n(".success"))',
        "scope": "out_of_scope_route",
        "i18n_key": "hbui.ExitQueueModal.success",
        "reason": "Multiplayer matchmaking queue exit modal (outside Checkpoint A).",
    },
    {
        "match": 'e?c.show():(o(),t.queueSnackbar(n(".success")))',
        "scope": "out_of_scope_route",
        "i18n_key": "hbui.ExitQueueModal.success",
        "reason": "Multiplayer matchmaking queue direct exit button (outside Checkpoint A).",
    },
    # --- Out-of-scope: Achievements ---
    {
        "match": 'emoveInProgressSnackBar":".setInProgressSnackBar"),i=J(e=>()=>{e.queueSnackbar(o)',
        "scope": "out_of_scope_route",
        "i18n_key": "hbui.AchievementDetails.setInProgressSnackBar|removeInProgressSnackBar",
        "reason": "Only mounted on /achievements details route (outside Checkpoint A).",
    },
    # --- Out-of-scope: In-game Player Permissions / Kick ---
    {
        "match": 'l.queueSnackbar(e(".notification.selectedPlayerPermissionsChangedFlag"))',
        "scope": "out_of_scope_route",
        "i18n_key": "hbui.PlayerPermissions.notification.selectedPlayerPermissionsChangedFlag",
        "reason": "In-game player permissions screen (outside Checkpoint A).",
    },
    {
        "match": 'l.queueSnackbar(e(".notification.kickCommandFailedFlag"))',
        "scope": "out_of_scope_route",
        "i18n_key": "hbui.PlayerPermissions.notification.kickCommandFailedFlag",
        "reason": "In-game player kick command failure toast (outside Checkpoint A).",
    },
    {
        "match": 'l.queueSnackbar(e(".notification.kickCommandSuccess"))',
        "scope": "out_of_scope_route",
        "i18n_key": "hbui.PlayerPermissions.notification.kickCommandSuccess",
        "reason": "In-game player kick command success toast (outside Checkpoint A).",
    },
    # --- Out-of-scope: Inbox Gift Details ---
    {
        "match": 't&&e.queueSnackbar(n(".giftAccepted"))',
        "scope": "out_of_scope_route",
        "i18n_key": "hbui.InboxGiftDetails.giftAccepted",
        "reason": "Only mounted on Inbox Gift Details route (outside Checkpoint A).",
    },
    {
        "match": 't&&e.queueSnackbar(n(".giftDeclined"))',
        "scope": "out_of_scope_route",
        "i18n_key": "hbui.InboxGiftDetails.giftDeclined",
        "reason": "Only mounted on Inbox Gift Details route (outside Checkpoint A).",
    },
    # --- Out-of-scope: Profile Screenshots & SetWorldThumbnailRoute ---
    {
        "match": 'e.deleteScreenshots([n.id]),t.queueSnackbar(i(".screenshotDeleted"))',
        "scope": "out_of_scope_route",
        "i18n_key": "hbui.ScreenshotDetailsSideMenu.screenshotDeleted",
        "reason": "Only mounted on /profile/screenshots details route (outside Checkpoint A).",
    },
    {
        "match": 't.deleteScreenshots(a),n.queueSnackbar(e(1===a.length?".deleteScreenshotSnack":".deleteScreenshotSnackPlural"',
        "scope": "out_of_scope_route",
        "i18n_key": "hbui.ScreenshotGalleryRoute.deleteScreenshotSnack",
        "reason": "Only mounted on /profile/screenshots gallery route (outside Checkpoint A).",
    },
    {
        "match": 'n.saveScreenshotAsWorldIcon(r,a.filePath,a.id),t.queueSnackbar(i(".successSnackbarMessage",[l]))',
        "scope": "out_of_scope_route",
        "i18n_key": "hbui.SetWorldThumbnailRoute.successSnackbarMessage",
        "reason": "Only mounted on /set-world-thumbnail gallery route (outside Checkpoint A).",
    },
    # --- Out-of-scope: PlayScreen & StartFromTemplateRoute ---
    {
        "match": 'A(encodeURI(t),()=>{a.queueSnackbar(e(".missingDependenciesModal.downloadComplete"))})',
        "scope": "out_of_scope_route",
        "i18n_key": "hbui.PlayScreen.missingDependenciesModal.downloadComplete",
        "reason": "Only mounted on /play screen world launch modal (outside Checkpoint A).",
    },
    {
        "match": 'X=J(e=>t=>{e.queueSnackbar(t)},[],[d]),K=J((t,n,a,r)=>()=>{const l=t.addExternalServerWorld',
        "scope": "out_of_scope_route",
        "i18n_key": "hbui.PlayScreen.serverTab.serverForm.serverAddedNotification",
        "reason": "Only mounted on /play external server form (outside Checkpoint A).",
    },
    {
        "match": 't.importWorldTemplate(),yield l,n.queueSnackbar(e(".importNotification"))',
        "scope": "out_of_scope_route",
        "i18n_key": "hbui.StartFromTemplateRoute.useTemplateOperations.importNotification",
        "reason": "Only mounted on StartFromTemplate route (outside Checkpoint A).",
    },
    {
        "match": 'n===tN.Cancelled&&(t.queueSnackbar(e(".importCancelled")),Y())',
        "scope": "out_of_scope_route",
        "i18n_key": "hbui.StartFromTemplateRoute.importCancelled",
        "reason": "Only mounted on StartFromTemplate route (outside Checkpoint A).",
    },
    {
        "match": 't===eN.Importing&&n.queueSnackbar(e(".notification.downloadComplete"))',
        "scope": "out_of_scope_route",
        "i18n_key": "hbui.StartFromTemplateRoute.notification.downloadComplete",
        "reason": "Only mounted on StartFromTemplate route (outside Checkpoint A).",
    },
    # --- Checkpoint A: EditWorld Advanced & Resource Packs (shared CNW/EW components) ---
    {
        "match": 'n.copyToClipboard(t),a.queueSnackbar(e(".copyToClipboard"))',
        "scope": "checkpoint_a",
        "trigger_id": "ew_advanced_copy_seed",
        "i18n_key": "hbui.CreateNewWorld.advanced.copyToClipboard",
    },
    {
        "match": 'e&&!N.current&&t.queueSnackbar(y(".globalPacksDeactivatedSnackbarMessage"))',
        "scope": "checkpoint_a",
        "trigger_id": "ew_resource_packs_shared_packs_on",
        "i18n_key": "hbui.CreateNewWorld.resourcePacks.globalPacksDeactivatedSnackbarMessage",
    },
    {
        "match": 't.copyToClipboard(e),n.queueSnackbar(o(".copyToClipboard"))',
        "scope": "checkpoint_a",
        "trigger_id": "ew_advanced_copy_seed",
        "i18n_key": "hbui.CreateNewWorld.advanced.copyToClipboard",
    },
    {
        "match": 'e&&!k.current&&t.queueSnackbar(s(".globalPacksDeactivatedSnackbarMessage"))',
        "scope": "checkpoint_a",
        "trigger_id": "ew_resource_packs_shared_packs_on",
        "i18n_key": "hbui.CreateNewWorld.resourcePacks.globalPacksDeactivatedSnackbarMessage",
    },
    # --- Out-of-scope: CreateNewWorld-only pack activation hook ---
    {
        "match": 'const n=v(e.lastActivatedPackId,!0);t.queueSnackbar(p(".notificationToasts.addonPackActivated"',
        "scope": "out_of_scope_route",
        "i18n_key": "hbui.EditWorld.notificationToasts.addonPackActivated",
        "reason": "CreateNewWorld route pack activation controller (EditWorld equivalent is covered in Checkpoint A).",
    },
    {
        "match": 'const a=v(n,!1);t.queueSnackbar(p(".notificationToasts.addonPackDeactivated"',
        "scope": "out_of_scope_route",
        "i18n_key": "hbui.EditWorld.notificationToasts.addonPackDeactivated",
        "reason": "CreateNewWorld route pack deactivation controller (EditWorld equivalent is covered in Checkpoint A).",
    },
    # --- Checkpoint A: EditWorld Main Controller (`SCe`) & ExportWorldFlow ---
    {
        "match": 'N(encodeURI(e),()=>{t.queueSnackbar(n(".missingDependenciesModal.downloadComplete"))})',
        "scope": "checkpoint_a",
        "trigger_id": "ew_missing_deps_download_complete",
        "i18n_key": "hbui.PlayScreen.missingDependenciesModal.downloadComplete",
    },
    {
        "match": 'a.startDuplicateWorld(r),yield ce,a.clearDuplicateWorldTaskState(),t.queueSnackbar(n(o,[`"${l}"`]))',
        "scope": "checkpoint_a",
        "trigger_id": "ew_duplicate_world",
        "i18n_key": "hbui.EditWorld.notificationToasts.duplicated",
    },
    {
        "match": 'else if(null!=c)ue({errorCode:c});else{const e=Se(o);a.queueSnackbar(n(i,[e===l?"Pack":e]))}',
        "scope": "checkpoint_a",
        "trigger_id": "ew_pack_activate",
        "i18n_key": "hbui.EditWorld.notificationToasts.addonPackActivated",
    },
    {
        "match": 'eactivation(t);if(null!=i)ue({errorCode:i});else{const e=Se(r);a.queueSnackbar(n(c,[e===l?"Pack":e])),o&&ye(!1)}',
        "scope": "checkpoint_a",
        "trigger_id": "ew_pack_deactivate",
        "i18n_key": "hbui.EditWorld.notificationToasts.addonPackDeactivated",
    },
    {
        "match": 'else if(null!=d)ue({errorCode:d});else{const e=Se(o);a.queueSnackbar(n(i,[e===l?"Pack":e]))}',
        "scope": "checkpoint_a",
        "trigger_id": "ew_pack_activate",
        "i18n_key": "hbui.EditWorld.notificationToasts.addonPackActivated",
    },
    {
        "match": 'Activation(t);if(null!=r)ue({errorCode:r});else{const e=Se(Ee);a.queueSnackbar(n(i,[e===l?"Pack":e]))}',
        "scope": "checkpoint_a",
        "trigger_id": "ew_pack_activate",
        "i18n_key": "hbui.EditWorld.notificationToasts.addonPackActivated",
    },
    {
        "match": 'fe.show();else if(null!=i)ue({errorCode:i});else{const e=Se(r);a.queueSnackbar(n(c,[e===l?"Pack":e]))}',
        "scope": "checkpoint_a",
        "trigger_id": "ew_pack_deactivate",
        "i18n_key": "hbui.EditWorld.notificationToasts.addonPackDeactivated",
    },
    {
        "match": 'e.changePackPriority(t,o,i,c,s),r.queueSnackbar(n(a,[`"${l}"`]))',
        "scope": "checkpoint_a",
        "trigger_id": "ew_pack_reorder_saved",
        "i18n_key": "hbui.EditWorld.notificationToasts.saved",
    },
    {
        "match": 'e.worldData.isLockedTemplate=!1,e.saveLocalWorld(r),yield ie,a.queueSnackbar(n(d))',
        "scope": "checkpoint_a",
        "trigger_id": "ew_settings_unlocked",
        "i18n_key": "hbui.EditWorld.notificationToasts.settingsUnlocked",
    },
    {
        "match": 'null==e.saveLocalWorldError&&(e.clearSaveLocalWorldTaskState(),t.queueSnackbar(n(a,[`"${l}"`])),g.goBack())',
        "scope": "checkpoint_a",
        "trigger_id": "ew_save_world",
        "i18n_key": "hbui.EditWorld.notificationToasts.saved",
    },
    {
        "match": 't.saveLocalWorld(r),yield ie,l.queueSnackbar(n(a,[`"${o}"`])),t.clearSaveLocalWorldTaskState()',
        "scope": "checkpoint_a",
        "trigger_id": "ew_save_world",
        "i18n_key": "hbui.EditWorld.notificationToasts.saved",
    },
    {
        "match": 't.startDuplicateWorld(a),yield ce,t.clearDuplicateWorldTaskState(),e.queueSnackbar(n(o,[`"${r}"`]))',
        "scope": "checkpoint_a",
        "trigger_id": "ew_duplicate_world",
        "i18n_key": "hbui.EditWorld.notificationToasts.duplicated",
    },
    {
        "match": 't.deleteWorld(l),a.queueSnackbar(n(r,[`"${o}"`])),g.goBack()',
        "scope": "checkpoint_a",
        "trigger_id": "ew_delete_world",
        "i18n_key": "hbui.EditWorld.notificationToasts.deleted",
    },
    {
        "match": 'e.saveLocalWorld(t),yield ie,e.clearSaveLocalWorldTaskState(),r.queueSnackbar(n(a,[`"${l}"`])),Ke(o)',
        "scope": "checkpoint_a",
        "trigger_id": "ew_save_world",
        "i18n_key": "hbui.EditWorld.notificationToasts.saved",
    },
    {
        "match": 'e.makeWorldInfinite(t),yield ut,e.clearMakeWorldInfiniteState(),n.queueSnackbar(s)',
        "scope": "checkpoint_a",
        "trigger_id": "ew_world_converted_infinite",
        "i18n_key": "hbui.EditWorld.notificationToasts.worldConverted",
    },
    {
        "match": 'e.clearPlayerDataTaskState===ND.DONE&&(t.queueSnackbar(n(".clearPlayerDataToast"))',
        "scope": "checkpoint_a",
        "trigger_id": "ew_clear_player_data",
        "i18n_key": "hbui.EditWorld.clearPlayerDataToast",
    },
    {
        "match": 'else{const e=i(a);n.queueSnackbar(o(".notificationToasts.addonPackActivated",[e===l?"Pack":e]))}',
        "scope": "checkpoint_a",
        "trigger_id": "ew_pack_activate",
        "i18n_key": "hbui.EditWorld.notificationToasts.addonPackActivated",
    },
    {
        "match": 'r=c(n?".exportedTemplate":".exportedWorld");a===DR.Ok?(t.queueSnackbar(r),v())',
        "scope": "checkpoint_a",
        "trigger_id": "ew_export_world",
        "additional_trigger_ids": ["ew_export_template"],
        "i18n_key": "hbui.EditWorld.notificationToasts.exportedWorld",
    },
    # --- Out-of-scope: RealmsHub, RealmsStories, RealmsFeedModeration ---
    {
        "match": 'case KM.Unblock:a=".unblock.success"}""!=a&&n.queueSnackbar(i(a,[s.current]))',
        "scope": "out_of_scope_route",
        "i18n_key": "hbui.Realms.RealmsHub.members.remove.success|block.success|unblock.success",
        "reason": "Only mounted on RealmsHub members route (outside Checkpoint A).",
    },
    {
        "match": 't.queueSnackbar(s(a?".options.notify.admin.toast":".options.notify.toast"))',
        "scope": "out_of_scope_route",
        "i18n_key": "hbui.RealmsStories.feedPost.options.notify.toast",
        "reason": "Only mounted on RealmsStories feed route (outside Checkpoint A).",
    },
    {
        "match": 'X.current&&e.state===fr.Done&&(e.result===gr.Success&&t.queueSnackbar(n(".OverwriteSaves.successSnackbar"))',
        "scope": "out_of_scope_route",
        "i18n_key": "hbui.Realms.RealmsHub.SavesScreen.OverwriteSaves.successSnackbar",
        "reason": "Only mounted on RealmsHub SavesScreen route (outside Checkpoint A).",
    },
    {
        "match": 'K.current&&e.state===fr.Done&&(e.result===gr.Success&&t.queueSnackbar(n(".OverwriteSaves.successSnackbar"))',
        "scope": "out_of_scope_route",
        "i18n_key": "hbui.Realms.RealmsHub.SavesScreen.OverwriteSaves.successSnackbar",
        "reason": "Only mounted on RealmsHub SavesScreen route (outside Checkpoint A).",
    },
    {
        "match": 'C(+a,r),t.queueSnackbar(n(".realmReplacedSnackbar"))',
        "scope": "out_of_scope_route",
        "i18n_key": "hbui.Realms.RealmsHub.SavesScreen.realmReplacedSnackbar",
        "reason": "Only mounted on RealmsHub SavesScreen route (outside Checkpoint A).",
    },
    {
        "match": 'e===WM.Done&&t.queueSnackbar(n(".saveDownloadedSnackbar"))',
        "scope": "out_of_scope_route",
        "i18n_key": "hbui.Realms.RealmsHub.SavesScreen.saveDownloadedSnackbar",
        "reason": "Only mounted on RealmsHub SavesScreen route (outside Checkpoint A).",
    },
    {
        "match": 'u=J(e=>t=>{e.addNavigationEffect(t)},[],[s]),m=J(e=>t=>{e.queueSnackbar(t)},[],[d])',
        "scope": "out_of_scope_route",
        "i18n_key": "<dynamic:RealmsNavigationEffectHelper>",
        "reason": "Realms async navigation effect helper `xke` (outside Checkpoint A).",
    },
    {
        "match": 'e&&(t.queueSnackbar(l(".leaveRealmNotification",[n])),E(),r())',
        "scope": "out_of_scope_route",
        "i18n_key": "hbui.PlayScreen.realmsTab.leaveRealmNotification",
        "reason": "Only mounted on Play/RealmsHub leave-realm flow (outside Checkpoint A).",
    },
    {
        "match": 'e.reportToXboxStatus===ER.Success&&(t.queueSnackbar(i(".notify.report.toast"))',
        "scope": "out_of_scope_route",
        "i18n_key": "hbui.RealmsFeedModeration.item.notify.report.toast",
        "reason": "Only mounted on RealmsFeedModeration route (outside Checkpoint A).",
    },
    {
        "match": 'a.hasDeleted==bR.Dismiss&&(t.queueSnackbar(e(".notify.dismiss.toast"))',
        "scope": "out_of_scope_route",
        "i18n_key": "hbui.RealmsFeedModeration.notify.dismiss.toast",
        "reason": "Only mounted on RealmsFeedModeration route (outside Checkpoint A).",
    },
    {
        "match": 'a.hasDeleted==bR.DeleteComment&&(t.queueSnackbar(e(".notify.deleteComment.toast"))',
        "scope": "out_of_scope_route",
        "i18n_key": "hbui.RealmsFeedModeration.notify.deleteComment.toast",
        "reason": "Only mounted on RealmsFeedModeration route (outside Checkpoint A).",
    },
    {
        "match": 'a.hasDeleted==bR.DeletePost&&(t.queueSnackbar(e(".notify.deletePost.toast"))',
        "scope": "out_of_scope_route",
        "i18n_key": "hbui.RealmsFeedModeration.notify.deletePost.toast",
        "reason": "Only mounted on RealmsFeedModeration route (outside Checkpoint A).",
    },
    {
        "match": 't.queueSnackbar(r(a?".options.notify.admin.toast":".options.notify.toast"))',
        "scope": "out_of_scope_route",
        "i18n_key": "hbui.RealmsStories.feedPost.options.notify.toast",
        "reason": "Only mounted on RealmsStories feed post comment route (outside Checkpoint A).",
    },
    {
        "match": 'f=J(t=>(n,a)=>{t.queueSnackbar(e(".successSnackbar",[a])),p(Number(n))}',
        "scope": "out_of_scope_route",
        "i18n_key": "hbui.JoinRealmsServerTransient.successSnackbar",
        "reason": "Only mounted on Realms slot/server join route (outside Checkpoint A).",
    },
    {
        "match": 'a<e.length&&t.queueSnackbar(o(".postedTo",[n.name]))',
        "scope": "out_of_scope_route",
        "i18n_key": "hbui.RealmsNewStoryRoute.postedTo",
        "reason": "Only mounted on /post-to-realm-stories route (outside Checkpoint A).",
    },
    # --- Out-of-scope: ManageWorldStorage (Cloud Sync) ---
    {
        "match": 's(n),t.queueSnackbar(e(".notification.worldDeleted")),u.goBack()',
        "scope": "out_of_scope_route",
        "i18n_key": "hbui.Storage.ManageWorldStorage.notification.worldDeleted",
        "reason": "Only mounted on ManageWorldStorageRoute (outside Checkpoint A).",
    },
    {
        "match": 'a=n(".notification.worldRemovedFromCloud")}a.length>0&&e.queueSnackbar(a)',
        "scope": "out_of_scope_route",
        "i18n_key": "hbui.Storage.ManageWorldStorage.notification.worldUploaded|worldSaved|worldRemovedFromCloud",
        "reason": "Only mounted on ManageWorldStorageRoute cloud sync flow (outside Checkpoint A).",
    },
    # --- Checkpoint A: Friends Drawer / AddFriendSideMenu Copy Gamertag (3s throttle) ---
    {
        "match": 'n.copyToClipboard(o),l.current||(a.queueSnackbar(e(".gamertagCopied")),l.current=setTimeout(()=>{l.current=null},3e3))',
        "scope": "checkpoint_a",
        "trigger_id": "social_copy_gamertag",
        "i18n_key": "hbui.AddFriendSideMenu.gamertagCopied",
    },
]


# ---------------------------------------------------------------------------
# Checkpoint A Canonical Mealy Trigger Definitions
# ---------------------------------------------------------------------------
CHECKPOINT_A_TRIGGER_SPECS: List[Dict[str, Any]] = [
    {
        "trigger_id": "ew_pack_activate",
        "screen": "EditWorld",
        "tab": "Resource Packs / Behavior Packs",
        "route": "/edit-world/world-2/resource-packs",
        "additional_routes": ["/edit-world/world-2/behavior-packs"],
        "action_desc": "Click Activate on an available resource pack or behavior pack (`activatePack`).",
        "notification_type": "snackbar",
        "i18n_key": "hbui.EditWorld.notificationToasts.addonPackActivated",
        "lang_source": "oreui/texts/zh_CN.lang",
        "quote_arg": False,
        "fallback_arg": "Pack",
        "throttle_ms": 0,
        "condition": "activation succeeds without errorCode (or after confirming PackDataWarning modal)",
        "ch4_test_id": "mealy_ew_pack_activate",
    },
    {
        "trigger_id": "ew_pack_deactivate",
        "screen": "EditWorld",
        "tab": "Resource Packs / Behavior Packs",
        "route": "/edit-world/world-2/resource-packs",
        "additional_routes": ["/edit-world/world-2/behavior-packs"],
        "action_desc": "Click Deactivate on an active resource pack or behavior pack (`deactivatePack`).",
        "notification_type": "snackbar",
        "i18n_key": "hbui.EditWorld.notificationToasts.addonPackDeactivated",
        "lang_source": "oreui/texts/zh_CN.lang",
        "quote_arg": False,
        "fallback_arg": "Pack",
        "throttle_ms": 0,
        "condition": "deactivation succeeds without errorCode (or after confirming PackDataWarning modal)",
        "ch4_test_id": "mealy_ew_pack_deactivate",
    },
    {
        "trigger_id": "ew_pack_reorder_saved",
        "screen": "EditWorld",
        "tab": "Resource Packs / Behavior Packs",
        "route": "/edit-world/world-2/resource-packs",
        "additional_routes": ["/edit-world/world-2/behavior-packs"],
        "action_desc": "Reorder active resource/behavior pack priority (`changePackPriority`, move up/down or drag).",
        "notification_type": "snackbar",
        "i18n_key": "hbui.EditWorld.notificationToasts.saved",
        "lang_source": "oreui/texts/zh_CN.lang",
        "quote_arg": True,
        "arg_format": '"%s"',
        "throttle_ms": 0,
        "condition": "pack priority order changes; world name is wrapped in ASCII double quotes",
        "ch4_test_id": "mealy_ew_pack_reorder_saved",
    },
    {
        "trigger_id": "ew_resource_packs_shared_packs_on",
        "screen": "EditWorld",
        "tab": "Resource Packs",
        "route": "/edit-world/world-2/resource-packs",
        "action_desc": "Toggle Shared Packs (`sharedPacks`) switch ON (False -> True).",
        "notification_type": "snackbar",
        "i18n_key": "hbui.CreateNewWorld.resourcePacks.globalPacksDeactivatedSnackbarMessage",
        "lang_source": "oreui/texts/zh_CN.lang",
        "quote_arg": False,
        "throttle_ms": 0,
        "condition": "sharedPacks transitions False -> True (not on initial mount; True -> False emits NO snackbar)",
        "ch4_test_id": "mealy_ew_shared_packs_on",
    },
    {
        "trigger_id": "ew_advanced_copy_seed",
        "screen": "EditWorld",
        "tab": "Advanced",
        "route": "/edit-world/world-2/advanced",
        "action_desc": "Click Copy Seed button (`worldSeedCopyButton`, `复制种子`).",
        "notification_type": "snackbar",
        "i18n_key": "hbui.CreateNewWorld.advanced.copyToClipboard",
        "lang_source": "oreui/texts/zh_CN.lang",
        "quote_arg": False,
        "throttle_ms": 0,
        "condition": "clipboard copy supported on EditWorld Advanced tab",
        "ch4_test_id": "mealy_ew_advanced_copy_seed",
    },
    {
        "trigger_id": "ew_save_world",
        "screen": "EditWorld",
        "tab": "General",
        "route": "/edit-world/world-2/general",
        "action_desc": "Save modified world changes (`saveLocalWorld` on Back/Play/Export).",
        "notification_type": "snackbar",
        "i18n_key": "hbui.EditWorld.notificationToasts.saved",
        "lang_source": "oreui/texts/zh_CN.lang",
        "quote_arg": True,
        "arg_format": '"%s"',
        "throttle_ms": 0,
        "condition": "worldHasBeenModified == True and saveLocalWorldError == null; world name quoted as '\"%s\"'",
        "ch4_test_id": "mealy_ew_save_world",
    },
    {
        "trigger_id": "ew_delete_world",
        "screen": "EditWorld",
        "tab": "General",
        "route": "/edit-world/world-2/general",
        "action_desc": "Confirm Delete World inside Delete World danger modal (`deleteWorld`).",
        "notification_type": "snackbar",
        "i18n_key": "hbui.EditWorld.notificationToasts.deleted",
        "lang_source": "oreui/texts/zh_CN.lang",
        "quote_arg": True,
        "arg_format": '"%s"',
        "throttle_ms": 0,
        "condition": "user confirms delete modal; world name quoted as '\"%s\"'",
        "ch4_test_id": "mealy_ew_delete_world",
    },
    {
        "trigger_id": "ew_duplicate_world",
        "screen": "EditWorld",
        "tab": "General",
        "route": "/edit-world/world-2/general",
        "action_desc": "Click Duplicate World (`startDuplicateWorld`, `复制世界`).",
        "notification_type": "snackbar",
        "i18n_key": "hbui.EditWorld.notificationToasts.duplicated",
        "lang_source": "oreui/texts/zh_CN.lang",
        "quote_arg": True,
        "arg_format": '"%s"',
        "throttle_ms": 0,
        "condition": "duplicate world task finishes; world name quoted as '\"%s\"'",
        "ch4_test_id": "mealy_ew_duplicate_world",
    },
    {
        "trigger_id": "ew_export_world",
        "screen": "EditWorld",
        "tab": "General",
        "route": "/edit-world/world-2/general",
        "action_desc": "Export World completes (`exportWorldResult === DR.Ok`, `导出世界`).",
        "notification_type": "snackbar",
        "i18n_key": "hbui.EditWorld.notificationToasts.exportedWorld",
        "lang_source": "oreui/texts/zh_CN.lang",
        "quote_arg": False,
        "throttle_ms": 0,
        "condition": "export type is Regular and exportWorldResult === DR.Ok",
        "ch4_test_id": "mealy_ew_export_world",
    },
    {
        "trigger_id": "ew_export_template",
        "screen": "EditWorld",
        "tab": "General",
        "route": "/edit-world/world-2/general",
        "action_desc": "Export World as Template completes (`exportWorldResult === DR.Ok`).",
        "notification_type": "snackbar",
        "i18n_key": "hbui.EditWorld.notificationToasts.exportedTemplate",
        "lang_source": "oreui/texts/zh_CN.lang",
        "quote_arg": False,
        "throttle_ms": 0,
        "condition": "export type is Template and exportWorldResult === DR.Ok",
        "ch4_test_id": "mealy_ew_export_template",
    },
    {
        "trigger_id": "ew_settings_unlocked",
        "screen": "EditWorld",
        "tab": "General",
        "route": "/edit-world/world-2/general",
        "action_desc": "Unlock template world settings (`unlockTemplateSettings`).",
        "notification_type": "snackbar",
        "i18n_key": "hbui.EditWorld.notificationToasts.settingsUnlocked",
        "lang_source": "oreui/texts/zh_CN.lang",
        "quote_arg": False,
        "throttle_ms": 0,
        "condition": "isLockedTemplate world unlocked and saved",
        "ch4_test_id": "mealy_ew_settings_unlocked",
    },
    {
        "trigger_id": "ew_world_converted_infinite",
        "screen": "EditWorld",
        "tab": "Advanced",
        "route": "/edit-world/world-2/advanced",
        "action_desc": "Convert legacy limited world to infinite (`makeWorldInfinite`).",
        "notification_type": "snackbar",
        "i18n_key": "hbui.EditWorld.notificationToasts.worldConverted",
        "lang_source": "oreui/texts/zh_CN.lang",
        "quote_arg": False,
        "throttle_ms": 0,
        "condition": "old finite world converted via MakeWorldInfinite",
        "ch4_test_id": "mealy_ew_world_converted_infinite",
    },
    {
        "trigger_id": "ew_clear_player_data",
        "screen": "EditWorld",
        "tab": "Advanced",
        "route": "/edit-world/world-2/advanced",
        "action_desc": "Clear player data finishes (`clearPlayerDataTaskState === ND.DONE`).",
        "notification_type": "snackbar",
        "i18n_key": "hbui.EditWorld.clearPlayerDataToast",
        "lang_source": "oreui/texts/zh_CN.lang",
        "quote_arg": False,
        "throttle_ms": 0,
        "condition": "clearPlayerData task transitions to DONE",
        "ch4_test_id": "mealy_ew_clear_player_data",
    },
    {
        "trigger_id": "ew_missing_deps_download_complete",
        "screen": "EditWorld",
        "tab": "General",
        "route": "/edit-world/world-2/general",
        "action_desc": "Download missing pack dependencies finishes inside EditWorld.",
        "notification_type": "snackbar",
        "i18n_key": "hbui.PlayScreen.missingDependenciesModal.downloadComplete",
        "lang_source": "oreui/texts/zh_CN.lang",
        "quote_arg": False,
        "throttle_ms": 0,
        "condition": "downloadAssetsAndStartWorld callback completes",
        "ch4_test_id": "mealy_ew_missing_deps_download_complete",
    },
    {
        "trigger_id": "social_copy_gamertag",
        "screen": "EditWorld",
        "tab": "Friends Drawer",
        "route": "/edit-world/world-2/general#social-drawer",
        "action_desc": "Click Copy Gamertag inside Friends Drawer / AddFriendSideMenu (`CopyGamertag`).",
        "notification_type": "snackbar",
        "i18n_key": "hbui.AddFriendSideMenu.gamertagCopied",
        "lang_source": "oreui/texts/zh_CN.lang",
        "quote_arg": False,
        "throttle_ms": 3000,
        "condition": "xblState/platformState Loaded; throttled by 3000ms timer ref (`setTimeout(..., 3e3)`)",
        "ch4_test_id": "mealy_social_copy_gamertag",
    },
    {
        "trigger_id": "settings_general_copy_build_info",
        "screen": "Settings",
        "tab": "General",
        "route": "/oreui-settings/general",
        "action_desc": "Click Copy button on Build Info row (`general.buildInfo` -> C++ `vanilla.menus.settingsActionQuery`).",
        "notification_type": "snackbar",
        "i18n_key": "options.buildInfo.notification",
        "lang_source": "vanilla/texts/zh_CN.lang",
        "quote_arg": False,
        "throttle_ms": 0,
        "condition": "JS dispatches `vanilla.menus.settingsActionQuery('general.buildInfo')`; C++ engine copies build info and queues native snackbar with `options.buildInfo.notification`",
        "ch4_test_id": "mealy_settings_copy_build_info",
        "cpp_bridge_anchor": '"general.buildInfo":function(',
    },
]


# Negative / non-emitting state transitions for Mealy Ch4 assertions
SILENT_CONTROL_SPECS: List[Dict[str, Any]] = [
    {
        "control_id": "ew_resource_packs_shared_packs_off",
        "screen": "EditWorld",
        "tab": "Resource Packs",
        "route": "/edit-world/world-2/resource-packs",
        "action_desc": "Toggle Shared Packs (`sharedPacks`) switch OFF (True -> False).",
        "expected_notification_count": 0,
        "condition": "official JS `ee((e,t)=>{e&&!k.current&&t.queueSnackbar(...)})` ONLY fires when `e === true`",
        "ch4_test_id": "mealy_ew_shared_packs_off_silent",
    },
    {
        "control_id": "settings_accessibility_notification_duration",
        "screen": "Settings",
        "tab": "Accessibility",
        "route": "/oreui-settings/accessibility",
        "action_desc": "Change Notification Duration dropdown (`acc-notif-duration`, option 0x22b: preset 0=3s, 1=10s, 2=30s).",
        "expected_notification_count": 0,
        "side_effect": "Updates global notification hold duration preset (`0 -> 3.0 + min(3.0, byte_len * 0.05); 1 -> 10.0; 2 -> 30.0`) without emitting a snackbar.",
        "ch4_test_id": "mealy_settings_acc_notif_duration",
    },
]


def resolve_hbui_js(hbui_dir: Path, js_override: Optional[Path]) -> Path:
    if js_override is not None:
        return js_override
    cands = sorted(p for p in hbui_dir.glob("index-*.js") if not p.name.endswith(".LICENSE.txt"))
    if not cands:
        raise FileNotFoundError(f"No index-*.js found under {hbui_dir}")
    return cands[0]


def parse_lang_file(path: Path) -> Dict[str, str]:
    text = path.read_text(encoding="utf-8-sig")
    out: Dict[str, str] = {}
    for line in text.splitlines():
        s = line.strip()
        if not s or s.startswith("#") or "=" not in s:
            continue
        k, v = s.split("=", 1)
        if "\t#" in v:
            v = v.split("\t#", 1)[0]
        elif " #" in v:
            v = v.split(" #", 1)[0]
        out[k.strip()] = v.rstrip()
    return out


def extract_call_arg(js_text: str, arg_start: int) -> str:
    depth = 0
    in_str: Optional[str] = None
    esc = False
    n = len(js_text)
    i = arg_start
    while i < min(n, arg_start + 320):
        c = js_text[i]
        if in_str is not None:
            if esc:
                esc = False
            elif c == "\\":
                esc = True
            elif c == in_str:
                in_str = None
        else:
            if c in ('"', "'", "`"):
                in_str = c
            elif c == "(":
                depth += 1
            elif c == ")":
                if depth == 0:
                    return js_text[arg_start:i]
                depth -= 1
        i += 1
    return js_text[arg_start : min(n, arg_start + 120)]


def _rule_matches_at_offset(js_text: str, off: int, rule_match: str) -> bool:
    q_idx = rule_match.find("queueSnackbar(")
    if q_idx < 0:
        return False
    start = off - q_idx
    end = start + len(rule_match)
    if start < 0 or end > len(js_text):
        return False
    return js_text[start:end] == rule_match


def scan_all_queue_snackbar_sites(js_text: str) -> List[Dict[str, Any]]:
    sites: List[Dict[str, Any]] = []
    for idx, m in enumerate(re.finditer(r"queueSnackbar\s*\(", js_text), 1):
        off = m.start()
        back_ns = js_text[max(0, off - 3000) : off]
        oms = re.findall(r'(?:om|bx)\("([^"]+)"\)', back_ns)[-3:]
        raw_arg = extract_call_arg(js_text, m.end())

        matched_rules = [r for r in SITE_AUDIT_RULES if _rule_matches_at_offset(js_text, off, r["match"])]
        rule = matched_rules[0] if len(matched_rules) == 1 else None
        ambiguous = len(matched_rules) > 1

        sites.append({
            "site_index": idx,
            "official_js_offset": off,
            "raw_arg": raw_arg,
            "enclosing_namespaces": oms,
            "context_excerpt": js_text[max(0, off - 50) : min(len(js_text), off + 70)],
            "i18n_key": rule["i18n_key"] if rule else None,
            "scope": rule["scope"] if rule else "unmapped",
            "trigger_id": rule.get("trigger_id") if rule else None,
            "additional_trigger_ids": list(rule.get("additional_trigger_ids", [])) if rule else [],
            "out_of_scope_reason": rule.get("reason") if (rule and rule["scope"] == "out_of_scope_route") else None,
            "registry_mapped": rule is not None and not ambiguous,
            "ambiguous_match": ambiguous,
        })
    return sites


def format_duration_rule_summary(truth: Dict[str, Any]) -> str:
    dr = truth["display_duration_rule"]
    presets = dr["presets_sec"]
    per_b = dr["per_byte_sec"]
    sb_max = truth["snackbar"]["extra_display_time_max_sec"]
    return (
        f"preset 0 -> {presets['0']} + min({sb_max}, byte_len * {per_b}); "
        f"preset 1 -> {presets['1']}; preset 2 -> {presets['2']}"
    )


def build_manifest(
    js_path: Path,
    oreui_lang_path: Path,
    vanilla_lang_path: Path,
    toast_truth_path: Path,
) -> Dict[str, Any]:
    js_text = js_path.read_text(encoding="utf-8")
    ore_lang = parse_lang_file(oreui_lang_path)
    van_lang = parse_lang_file(vanilla_lang_path)
    truth = json.loads(toast_truth_path.read_text(encoding="utf-8"))

    sites = scan_all_queue_snackbar_sites(js_text)
    duration_rule_str = format_duration_rule_summary(truth)
    dur_rule_spec = {
        "option_id_hex": truth["display_duration_rule"]["option_id_hex"],
        "presets_sec": truth["display_duration_rule"]["presets_sec"],
        "extra_time_applies_only_when_preset_eq": truth["display_duration_rule"]["extra_time_applies_only_when_preset_eq"],
        "per_byte_sec": truth["display_duration_rule"]["per_byte_sec"],
        "snackbar_extra_max_sec": truth["snackbar"]["extra_display_time_max_sec"],
        "popup_extra_max_sec": truth["popup"]["extra_display_time_max_sec"],
    }

    # Index offsets by trigger_id from scanned JS sites
    offsets_by_trigger: Dict[str, List[int]] = {}
    for s in sites:
        if s["scope"] == "checkpoint_a":
            tids = []
            if s.get("trigger_id"):
                tids.append(s["trigger_id"])
            tids.extend(s.get("additional_trigger_ids") or [])
            for tid in tids:
                offsets_by_trigger.setdefault(tid, []).append(int(s["official_js_offset"]))

    # Resolve Checkpoint A triggers + live zh_CN.lang templates
    triggers_out: List[Dict[str, Any]] = []
    missing_lang_keys: List[str] = []
    missing_js_offsets: List[str] = []

    for spec in CHECKPOINT_A_TRIGGER_SPECS:
        tid = spec["trigger_id"]
        i18n_key = spec["i18n_key"]
        lang_src = spec["lang_source"]
        lang_map = ore_lang if lang_src.startswith("oreui/") else van_lang
        template = lang_map.get(i18n_key)
        if template is None:
            missing_lang_keys.append(f"{tid}:{i18n_key} ({lang_src})")

        offs = sorted(offsets_by_trigger.get(tid, []))
        if not offs and spec.get("cpp_bridge_anchor"):
            idx_anchor = js_text.find(spec["cpp_bridge_anchor"])
            if idx_anchor >= 0:
                offs = [idx_anchor]
        if not offs:
            missing_js_offsets.append(tid)

        entry: Dict[str, Any] = {
            "trigger_id": tid,
            "screen": spec["screen"],
            "tab": spec["tab"],
            "route": spec["route"],
            "additional_routes": list(spec.get("additional_routes", [])),
            "action_desc": spec["action_desc"],
            "notification_type": spec["notification_type"],
            "official_js_offset": offs[0] if offs else None,
            "official_js_offsets": offs,
            "i18n_key": i18n_key,
            "lang_source": lang_src,
            "official_zh_cn_template": template,
            "quote_arg": bool(spec.get("quote_arg", False)),
            "throttle_ms": int(spec.get("throttle_ms", 0)),
            "condition": spec["condition"],
            "duration_rule": duration_rule_str,
            "ch4_test_id": spec["ch4_test_id"],
        }
        if spec.get("arg_format"):
            entry["arg_format"] = spec["arg_format"]
        if spec.get("fallback_arg"):
            entry["fallback_arg"] = spec["fallback_arg"]
        triggers_out.append(entry)

    ck_a_sites = [s for s in sites if s["scope"] == "checkpoint_a"]
    oos_sites = [s for s in sites if s["scope"] == "out_of_scope_route"]
    unmapped_sites = [s for s in sites if not s.get("registry_mapped")]

    return {
        "schema_version": "1.0",
        "bedrock_version": "1.26.71",
        "sources": {
            "hbui_js": js_path.name,
            "oreui_zh_cn_lang": "oreui/texts/zh_CN.lang",
            "vanilla_zh_cn_lang": "vanilla/texts/zh_CN.lang",
            "native_toast_truth": "docs/native_toast_truth.json",
        },
        "duration_rule": {
            "summary": duration_rule_str,
            "spec": dur_rule_spec,
            "accessibility_setting": {
                "screen": "Settings",
                "tab": "Accessibility",
                "route": "/oreui-settings/accessibility",
                "control_id": "acc-notif-duration",
                "option_id_hex": truth["display_duration_rule"]["option_id_hex"],
                "ch4_test_id": "mealy_settings_acc_notif_duration",
            },
        },
        "queue_and_sound_rule": truth["queue_and_sound_rule"],
        "summary": {
            "total_js_queue_snackbar_sites": len(sites),
            "checkpoint_a_js_sites": len(ck_a_sites),
            "out_of_scope_js_sites": len(oos_sites),
            "unmapped_js_sites": len(unmapped_sites),
            "cpp_bridge_triggers": sum(1 for s in CHECKPOINT_A_TRIGGER_SPECS if s.get("cpp_bridge_anchor")),
            "checkpoint_a_triggers_count": len(triggers_out),
            "silent_controls_count": len(SILENT_CONTROL_SPECS),
            "missing_lang_keys": missing_lang_keys,
            "missing_js_offsets": missing_js_offsets,
        },
        "checkpoint_a_triggers": triggers_out,
        "silent_controls": SILENT_CONTROL_SPECS,
        "audited_js_sites": sites,
    }


def validate_manifest(manifest: Dict[str, Any], on_disk_path: Optional[Path] = None) -> List[str]:
    errors: List[str] = []
    summary = manifest.get("summary") or {}
    sites = manifest.get("audited_js_sites") or []
    triggers = manifest.get("checkpoint_a_triggers") or []

    if len(sites) == 0:
        errors.append("Scanned 0 `queueSnackbar(` sites from official index-*.js!")

    for s in sites:
        if not s.get("registry_mapped"):
            errors.append(
                f"Unmapped/ambiguous queueSnackbar site #{s['site_index']} @{s['official_js_offset']} "
                f"arg={s['raw_arg']!r} ns={s['enclosing_namespaces']} — audit it in extract_notification_manifest.py!"
            )

    if summary.get("missing_lang_keys"):
        errors.append(f"Missing official zh_CN.lang keys: {summary['missing_lang_keys']}")
    if summary.get("missing_js_offsets"):
        errors.append(f"Checkpoint A triggers missing official JS offsets: {summary['missing_js_offsets']}")

    seen_tids = set()
    for t in triggers:
        tid = t.get("trigger_id", "<missing>")
        if tid in seen_tids:
            errors.append(f"Duplicate trigger_id: {tid}")
        seen_tids.add(tid)
        for req in (
            "trigger_id",
            "screen",
            "route",
            "action_desc",
            "notification_type",
            "official_js_offset",
            "i18n_key",
            "official_zh_cn_template",
            "throttle_ms",
            "condition",
            "duration_rule",
            "ch4_test_id",
        ):
            if req not in t or t[req] is None or (isinstance(t[req], str) and not t[req].strip()):
                errors.append(f"Trigger {tid} missing/empty required field {req!r}")

    if on_disk_path is not None:
        if not on_disk_path.is_file():
            errors.append(f"Manifest file missing on disk: {on_disk_path}")
        else:
            try:
                disk_data = json.loads(on_disk_path.read_text(encoding="utf-8"))
            except Exception as exc:
                errors.append(f"Failed to parse on-disk manifest {on_disk_path}: {exc}")
            else:
                if disk_data != manifest:
                    errors.append(
                        f"On-disk {on_disk_path} is stale / out of sync with live official index-*.js & zh_CN.lang! "
                        f"Re-run `python -X utf8 tools/extract_notification_manifest.py`."
                    )

    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--hbui-dir", type=Path, default=DEFAULT_HBUI_DIR)
    parser.add_argument("--js", type=Path, default=None)
    parser.add_argument("--oreui-lang", type=Path, default=DEFAULT_OREUI_LANG)
    parser.add_argument("--vanilla-lang", type=Path, default=DEFAULT_VANILLA_LANG)
    parser.add_argument("--toast-truth", type=Path, default=DEFAULT_TOAST_TRUTH)
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT_PATH)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()

    js_path = resolve_hbui_js(args.hbui_dir, args.js)
    manifest = build_manifest(js_path, args.oreui_lang, args.vanilla_lang, args.toast_truth)

    if args.check:
        errors = validate_manifest(manifest, on_disk_path=args.out)
        if errors:
            for e in errors:
                print(f"[FAIL] {e}", file=sys.stderr)
            return 1
        s = manifest["summary"]
        print(
            f"[PASS] notification_manifest.json verified: "
            f"checkpoint_a_triggers={s['checkpoint_a_triggers_count']} "
            f"(silent_controls={s['silent_controls_count']}), "
            f"audited_js_sites={s['total_js_queue_snackbar_sites']} "
            f"(checkpoint_a={s['checkpoint_a_js_sites']}, out_of_scope={s['out_of_scope_js_sites']}, unmapped={s['unmapped_js_sites']})"
        )
        return 0

    errors = validate_manifest(manifest, on_disk_path=None)
    if errors:
        for e in errors:
            print(f"[FAIL] {e}", file=sys.stderr)
        return 1

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    s = manifest["summary"]
    print(
        f"[OK] Wrote {args.out}: "
        f"checkpoint_a_triggers={s['checkpoint_a_triggers_count']} "
        f"(silent_controls={s['silent_controls_count']}), "
        f"audited_js_sites={s['total_js_queue_snackbar_sites']} "
        f"(checkpoint_a={s['checkpoint_a_js_sites']}, out_of_scope={s['out_of_scope_js_sites']}, unmapped={s['unmapped_js_sites']})"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
