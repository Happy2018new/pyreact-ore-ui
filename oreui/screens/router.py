# -*- coding: utf-8 -*-
# pylint: disable=unexpected-keyword-arg,E1123
"""Centralized Ore UI Route Dispatcher & Reactive Router Shell (`oreui/screens/router.py`, Python 2.7).

Maps official Bedrock 1.26.71 routes across all delivered module groups
(`play`, `create_world`, `edit_world`, `settings`, `main_menu`, `misc_and_overlays`,
`pre_start`, `new_player_path`, `sign_in_and_account`, `disconnected_and_errors`,
`storage`) to their real Layer 3 / Layer 2 Pyreact elements and canonicalizes
redirect routes via `set_current_route`.
"""

from ..core._page_cache import coerce_utf8_bytes
from ..core._route import (
    set_current_route,
    subscribe_route_changes,
    unsubscribe_route_changes,
)
from ..core.pyreact_bridge import get_pyreact
from ..templates._global_overlays import DEFAULT_ROOT_REDIRECT_ROUTE
from ..templates._play_prompts import (
    JoinExperienceTemplate,
    MobileDataBlockedTemplate,
    OnlinePlayWarningTemplate,
    RenderDistanceWarningTemplate,
    TouchControlSelectionTemplate,
)
from ..templates._play_subpages import ServerExperienceDetailsTemplate
from ..templates._world_companions import (
    EditRealmWorldTemplate,
    EditWorldThumbnailTemplate,
    ExportWorldTemplate,
    StartFromTemplateTemplate,
)
from ..templates.create_new_world import CreateNewWorldTemplate, SeedTemplatesTemplate
from ..templates.play_screen import PlayTemplate
from ..templates.settings_screen import SettingsTemplate
from ..templates.worlds_edit import EditWorldTemplate
from .account_and_errors import (
    AccountUnlinkScreen,
    DisconnectedDetailsScreen,
    DisconnectedScreen,
    FirstTimeSignInScreen,
    MsaProfileScreen,
    PlayerBannedModalScreen,
    PlayerReportScreen,
    SignInAchievementsScreen,
    SignInAddFriendScreen,
    SignInDressingRoomScreen,
    SignInMarketplaceScreen,
    SignInWorldsFriendsServersScreen,
)
from .main_menu import IdleRouteScreen, MainMenuScreen
from .new_player_path import (
    NewPlayerPathCharacterSelectorScreen,
    NewPlayerPathModeScreen,
    NewPlayerPathRedirectScreen,
    NewPlayerPathSignInScreen,
    NewPlayerPathSummaryScreen,
    NewPlayerPathSurvivalDifficultyScreen,
    NewPlayerPathTouchControlSelectionScreen,
    NewPlayerPathTutorialScreen,
)
from .pre_start import (
    CloudSyncScreen,
    PreStartAccessibilitySettingsScreen,
    PreStartAutoSaveScreen,
    PreStartBrandMomentScreen,
    PreStartFirstTimeSignInScreen,
    PreStartMsaProfileScreen,
    PreStartPlatformSignInScreen,
    PreStartScreen,
    PreStartScreenSizeScreen,
)
from .storage import (
    StorageConversionResultScreen,
    StorageListScreen,
    StorageManageOldWorldScreen,
    StorageManageWorldScreen,
)

pr = get_pyreact()


def _split_route(raw_route):
    r = coerce_utf8_bytes(raw_route or "").strip()
    if "?" in r:
        path, qs = r.split("?", 1)
    else:
        path, qs = r, ""
    if len(path) > 1 and path.endswith("/"):
        path = path.rstrip("/")
    params = {}
    if qs:
        for pair in qs.split("&"):
            if "=" in pair:
                k, v = pair.split("=", 1)
                params[k] = v
            elif pair:
                params[pair] = ""
    return path, params


def _parse_int(val, default_val):
    if val is None or val == "":
        return default_val
    s = coerce_utf8_bytes(val).strip()
    if s.startswith("-"):
        return int(s) if s[1:].isdigit() else default_val
    return int(s) if s.isdigit() else default_val


def _dispatch_main_and_misc_routes(path):
    if path == "/":
        set_current_route(DEFAULT_ROOT_REDIRECT_ROUTE, replace=True)
        return CreateNewWorldTemplate(initialTab="general")
    if path == "/main-menu":
        return MainMenuScreen()
    if path == "/idle-route":
        return IdleRouteScreen()
    return None


def _dispatch_pre_start_routes(path):
    if path == "/pre-start":
        return PreStartScreen()
    if path == "/pre-start/accessibility-settings":
        return PreStartAccessibilitySettingsScreen()
    if path == "/pre-start/screen-size":
        return PreStartScreenSizeScreen()
    if path == "/pre-start/platform-sign-in":
        return PreStartPlatformSignInScreen()
    if path == "/pre-start/brand-moment":
        return PreStartBrandMomentScreen()
    if path.startswith("/pre-start/brand-moment/"):
        phase = path[len("/pre-start/brand-moment/"):]
        return PreStartBrandMomentScreen(phase=phase)
    if path == "/pre-start/auto-save":
        return PreStartAutoSaveScreen()
    if path == "/pre-start/msa-profile":
        return PreStartMsaProfileScreen()
    if path == "/pre-start/first-time-sign-in":
        return PreStartFirstTimeSignInScreen()
    if path == "/cloud-sync":
        return CloudSyncScreen()
    return None


def _dispatch_new_player_path_routes(path):
    if path == "/new-player-path":
        return NewPlayerPathRedirectScreen()
    if path == "/new-player-path/mode":
        return NewPlayerPathModeScreen()
    if path == "/new-player-path/tutorial":
        return NewPlayerPathTutorialScreen()
    if path == "/new-player-path/survival/difficulty":
        return NewPlayerPathSurvivalDifficultyScreen()
    if path.startswith("/new-player-path/character-selector/"):
        parts = path[len("/new-player-path/character-selector/"):].split("/")
        mode = _parse_int(parts[0] if len(parts) > 0 else None, 0)
        diff = _parse_int(parts[1] if len(parts) > 1 else None, 2)
        return NewPlayerPathCharacterSelectorScreen(mode=mode, difficulty=diff)
    if path.startswith("/new-player-path/sign-in/"):
        parts = path[len("/new-player-path/sign-in/"):].split("/")
        mode = _parse_int(parts[0] if len(parts) > 0 else None, 0)
        diff = _parse_int(parts[1] if len(parts) > 1 else None, 2)
        return NewPlayerPathSignInScreen(mode=mode, difficulty=diff)
    if path.startswith("/new-player-path/summary/"):
        parts = path[len("/new-player-path/summary/"):].split("/")
        mode = _parse_int(parts[0] if len(parts) > 0 else None, 0)
        diff = _parse_int(parts[1] if len(parts) > 1 else None, 2)
        return NewPlayerPathSummaryScreen(mode=mode, difficulty=diff)
    if path.startswith("/new-player-path/") and path.endswith("/touch-control-selection"):
        mid = path[len("/new-player-path/"):-len("/touch-control-selection")].strip("/")
        parts = mid.split("/")
        mode = _parse_int(parts[0] if len(parts) > 0 else None, 0)
        diff = _parse_int(parts[1] if len(parts) > 1 else None, 2)
        return NewPlayerPathTouchControlSelectionScreen(mode=mode, difficulty=diff)
    return None


def _dispatch_account_and_error_routes(path, params):
    if path == "/msa-profile":
        return MsaProfileScreen()
    if path == "/sign-in-achievements":
        return SignInAchievementsScreen()
    if path == "/sign-in-add-friend":
        return SignInAddFriendScreen()
    if path == "/sign-in-dressing-room":
        return SignInDressingRoomScreen()
    if path == "/sign-in-marketplace":
        return SignInMarketplaceScreen()
    if path == "/sign-in-worlds-friends-servers":
        return SignInWorldsFriendsServersScreen()
    if path == "/first-time-sign-in":
        return FirstTimeSignInScreen()
    if path == "/account-unlink":
        return AccountUnlinkScreen()
    if path == "/player-banned-modal":
        return PlayerBannedModalScreen()
    if path == "/player-report":
        gtag = params.get("gamertag", "AlexCrafter")
        xuid = params.get("xuid", "2535498765432100")
        is_friend = params.get("isFriend", "true").lower() == "true"
        return PlayerReportScreen(gamertag=gtag, xuid=xuid, isFriend=is_friend)
    if path == "/disconnected":
        return DisconnectedScreen()
    if path == "/disconnected/details":
        return DisconnectedDetailsScreen()
    return None


def _dispatch_storage_routes(path, params):
    if path == "/storage/manage/world" or path.startswith("/storage/manage/world/"):
        wid = path[len("/storage/manage/world/"):] if path.startswith("/storage/manage/world/") else None
        return StorageManageWorldScreen(worldId=wid or None)
    if path.startswith("/storage/list/"):
        stype = path[len("/storage/list/"):] or "worlds"
        return StorageListScreen(categoryType=stype)
    if path == "/storage/manage" or path.startswith("/storage/manage/"):
        rest = path[len("/storage/manage/"):] if path.startswith("/storage/manage/") else ""
        parts = [p for p in rest.split("/") if p]
        stype = parts[0] if len(parts) > 0 else "legacyWorlds"
        wid = parts[1] if len(parts) > 1 else None
        return StorageManageOldWorldScreen(categoryType=stype, worldId=wid)
    if path == "/storage/conversion-result" or path.startswith("/storage/conversion-result/"):
        rest = path[len("/storage/conversion-result/"):] if path.startswith("/storage/conversion-result/") else ""
        parts = [p for p in rest.split("/") if p]
        stype = parts[0] if len(parts) > 0 else "legacyWorlds"
        wid = parts[1] if len(parts) > 1 else None
        err = params.get("error")
        err_code = _parse_int(err, None) if err is not None else None
        return StorageConversionResultScreen(categoryType=stype, worldId=wid, errorCode=err_code)
    return None


def _dispatch_play_routes(path, params):
    if path == "/play":
        set_current_route("/play/all", replace=True)
        return PlayTemplate(initialTab="all")
    if path == "/play/all":
        return PlayTemplate(initialTab="all")
    if path == "/play/realms":
        return PlayTemplate(initialTab="realms")
    if path.startswith("/play/realms/"):
        rid = path[len("/play/realms/"):]
        return PlayTemplate(initialTab="realms", initialRealmId=rid)
    if path == "/play/servers":
        return PlayTemplate(initialTab="servers")
    if path == "/play/servers/add":
        return PlayTemplate(initialSubpage={"kind": "add_server"})
    if path == "/play/servers/saved":
        return PlayTemplate(initialSubpage={"kind": "saved_servers"})
    if path.startswith("/play/servers/experience/"):
        parts = path[len("/play/servers/experience/"):].split("/", 1)
        exp_id = parts[0]
        layout_id = parts[1] if len(parts) > 1 else "ExampleLayout"
        return ServerExperienceDetailsTemplate(experienceId=exp_id, layoutId=layout_id)
    if path.startswith("/play/servers/") and path.endswith("/external/edit"):
        sid = path[len("/play/servers/"):-len("/external/edit")]
        return PlayTemplate(initialSubpage={"kind": "edit_server", "server_id": sid})
    if path.startswith("/play/touch-control-selection/"):
        wid = path[len("/play/touch-control-selection/"):]
        return TouchControlSelectionTemplate(worldId=wid)
    if path == "/touch-control-selection":
        return TouchControlSelectionTemplate(worldId=None)
    if path.startswith("/online-play-warning/"):
        parts = path[len("/online-play-warning/"):].split("/", 1)
        wkind = parts[0]
        tid = parts[1] if len(parts) > 1 else ""
        return OnlinePlayWarningTemplate(
            kind=wkind,
            targetId=tid,
            isFriendWorld=(params.get("isFriendWorld") == "true"),
            returnRoute="/main-menu",
        )
    if path.startswith("/join-experience/"):
        eid = path[len("/join-experience/"):]
        return JoinExperienceTemplate(experienceId=eid)
    if path.startswith("/mobile-data-blocked-modal"):
        return MobileDataBlockedTemplate()
    if path == "/render-distance-warning-modal":
        return RenderDistanceWarningTemplate()
    return None


def _dispatch_world_routes(path):
    if path == "/create-new-world":
        set_current_route("/create-new-world/general", replace=True)
        return CreateNewWorldTemplate(initialTab="general")
    if path == "/create-new-world/seed-templates":
        return SeedTemplatesTemplate()
    if path.startswith("/create-new-world/"):
        tab = path[len("/create-new-world/"):]
        return CreateNewWorldTemplate(initialTab=tab)
    if path == "/start-from-template":
        set_current_route("/start-from-template/marketplace-pass", replace=True)
        return StartFromTemplateTemplate(initialTab="marketplace-pass")
    if path.startswith("/start-from-template/"):
        tab = path[len("/start-from-template/"):]
        return StartFromTemplateTemplate(initialTab=tab)
    if path.startswith("/edit-world/"):
        parts = path[len("/edit-world/"):].split("/", 1)
        wid = parts[0] or "world-2"
        tab = parts[1] if len(parts) > 1 and parts[1] else "general"
        if len(parts) == 1:
            set_current_route("/edit-world/%s/general" % wid, replace=True)
        return EditWorldTemplate(worldId=wid, initialTab=tab)
    if path.startswith("/edit-realm-world/"):
        parts = path[len("/edit-realm-world/"):].split("/", 1)
        rid = parts[0] or "realm-1"
        tab = parts[1] if len(parts) > 1 and parts[1] else "general"
        if len(parts) == 1:
            set_current_route("/edit-realm-world/%s/general" % rid, replace=True)
        return EditRealmWorldTemplate(realmId=rid, initialTab=tab)
    if path.startswith("/edit-world-thumbnail/"):
        wid = path[len("/edit-world-thumbnail/"):]
        return EditWorldThumbnailTemplate(worldId=wid)
    if path.startswith("/export-world/"):
        parts = path[len("/export-world/"):].split("/", 1)
        wid = parts[0] or "world-2"
        mode = parts[1] if len(parts) > 1 else "regular"
        return ExportWorldTemplate(worldId=wid, mode=mode)
    return None


def _dispatch_settings_routes(path, in_game):
    if path in ("/oreui-settings", "/settings"):
        tab = "game" if in_game else "general"
        set_current_route("/oreui-settings/" + tab, replace=True)
        return SettingsTemplate(initialCategory=tab, inGame=bool(in_game))
    if path == "/oreui-settings/gamma":
        return SettingsTemplate(initialCategory="video", inGame=bool(in_game), initialSubpage="gamma")
    if path.startswith("/oreui-settings/"):
        rest = path[len("/oreui-settings/"):]
        if "/modal/" in rest:
            tab, mid = rest.split("/modal/", 1)
            return SettingsTemplate(initialCategory=tab, inGame=bool(in_game), initialModalId=mid)
        return SettingsTemplate(initialCategory=rest, inGame=bool(in_game))
    if path.startswith("/settings/"):
        tab = path[len("/settings/"):]
        return SettingsTemplate(initialCategory=tab, inGame=bool(in_game))
    return None


def build_route_element(route, in_game=False):
    """Build the live Pyreact element for `route`, or `None` if outside delivered groups."""
    path, params = _split_route(route)
    el = _dispatch_main_and_misc_routes(path)
    if el is not None:
        return el
    el = _dispatch_pre_start_routes(path)
    if el is not None:
        return el
    el = _dispatch_new_player_path_routes(path)
    if el is not None:
        return el
    el = _dispatch_account_and_error_routes(path, params)
    if el is not None:
        return el
    el = _dispatch_storage_routes(path, params)
    if el is not None:
        return el
    el = _dispatch_play_routes(path, params)
    if el is not None:
        return el
    el = _dispatch_world_routes(path)
    if el is not None:
        return el
    return _dispatch_settings_routes(path, in_game=in_game)


def _route_family_key(raw_route):
    """Identify top-level screen family so internal tab/subpage changes don't remount."""
    path, _params = _split_route(raw_route)
    if path == "/play" or (
        path.startswith("/play/")
        and not path.startswith("/play/touch-control-selection/")
        and not path.startswith("/play/servers/experience/")
    ):
        return "play"
    if path == "/create-new-world" or path.startswith("/create-new-world/"):
        return "create_new_world"
    if path.startswith("/edit-world/"):
        parts = path[len("/edit-world/"):].split("/", 1)
        return "edit_world:" + (parts[0] or "world-2")
    if path.startswith("/edit-realm-world/"):
        parts = path[len("/edit-realm-world/"):].split("/", 1)
        return "edit_realm_world:" + (parts[0] or "realm-1")
    if path.startswith("/oreui-settings") or path.startswith("/settings"):
        return "settings"
    if path == "/start-from-template" or path.startswith("/start-from-template/"):
        return "start_from_template"
    if path.startswith("/mobile-data-blocked-modal"):
        return "mobile_data_blocked"
    if path.startswith("/online-play-warning/"):
        return "online_play_warning"
    if path == "/main-menu":
        return "main_menu"
    return path


@pr.Component
def OreRouterShell(initialRoute="/main-menu", inGame=False):
    """Reactive top-level route host swapping delivered screens on cross-family `set_current_route`."""
    init_r = coerce_utf8_bytes(initialRoute or "/main-menu")
    active_route, set_active_route = pr.use_state(init_r)
    active_ref = pr.use_ref(init_r)
    active_ref.current = active_route

    def _subscribe():
        def _on_route(next_route, _replace):
            nr = coerce_utf8_bytes(next_route or "")
            if not nr:
                return
            cur_r = active_ref.current
            cur_fam = _route_family_key(cur_r)
            next_fam = _route_family_key(nr)
            if next_fam == cur_fam:
                return
            # MainMenuTemplate and PlayTemplate manage their own subpage transitions cleanly
            # when navigating into Play/Settings/CNW/EditWorld overlays, EXCEPT when a leaf
            # screen (sign-in, pre-start, npp, error, report, storage) navigates to another screen!
            if cur_fam in ("play", "edit_world:world-1", "edit_world:world-2", "settings", "create_new_world"):
                return
            if cur_fam == "main_menu" and next_fam in ("play", "settings"):
                return
            if build_route_element(nr, in_game=bool(inGame)) is not None:
                active_ref.current = nr
                set_active_route(nr)

        subscribe_route_changes(_on_route)
        return lambda: unsubscribe_route_changes(_on_route)

    pr.use_effect(_subscribe, (bool(inGame),))

    el = build_route_element(active_route, in_game=bool(inGame))
    if el is None:
        return pr.Panel(style=pr.Style(width="100%", height="100%"))
    return pr.Panel(
        key="ore_route_" + _route_family_key(active_route),
        style=pr.Style(width="100%", height="100%"),
        children=el,
    )
