# -*- coding: utf-8 -*-
"""Centralized Ore UI Route Dispatcher (`oreui/screens/router.py`, Python 2.7).

Maps official Bedrock 1.26.71 routes across all delivered module groups (`play`,
`create_world`, `edit_world`, `settings`) to their real Layer 3 / Layer 2 Pyreact
elements and canonicalizes redirect routes via `set_current_route`.
"""

from ..core._page_cache import coerce_utf8_bytes
from ..core._route import set_current_route
from ..templates._play_prompts import (
    JoinExperienceTemplate,
    MobileDataBlockedTemplate,
    OnlinePlayWarningTemplate,
    RenderDistanceWarningTemplate,
    TouchControlSelectionTemplate,
)
from ..templates._play_servers import AddServerFormTemplate
from ..templates._play_subpages import (
    EditServerFormTemplate,
    SavedServersTemplate,
    ServerExperienceDetailsTemplate,
)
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
        return AddServerFormTemplate()
    if path == "/play/servers/saved":
        return SavedServersTemplate()
    if path.startswith("/play/servers/experience/"):
        parts = path[len("/play/servers/experience/"):].split("/", 1)
        exp_id = parts[0]
        layout_id = parts[1] if len(parts) > 1 else "ExampleLayout"
        return ServerExperienceDetailsTemplate(experienceId=exp_id, layoutId=layout_id)
    if path.startswith("/play/servers/") and path.endswith("/external/edit"):
        sid = path[len("/play/servers/"):-len("/external/edit")]
        return EditServerFormTemplate(serverId=sid)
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
    el = _dispatch_play_routes(path, params)
    if el is not None:
        return el
    el = _dispatch_world_routes(path)
    if el is not None:
        return el
    return _dispatch_settings_routes(path, in_game=in_game)
