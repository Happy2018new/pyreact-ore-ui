# -*- coding: utf-8 -*-
# pylint: disable=unexpected-keyword-arg,E1123
"""Official Bedrock 1.26.71 `Play` Screen Template (`oreui/templates/play_screen.py`, Python 2.7).

Implements `/play/all` (Worlds grid & list + pagination + experimental/LAN/preview modals),
`/play/realms[/:id]` (owned + joined Realms 2-column view + marketing/FAQ/status branches),
`/play/servers` (hero + featured shelf + legacy/status branches), subpages (`AddServer`,
`SavedServers`, `EditServer`, `ServerExperienceDetails`, `OnlinePlayWarning`,
`StartFromTemplate`, `CreateNewWorld`, `EditWorld`), and self-contained Social Drawer.
"""

from functools import partial

from ..components import (
    OreButton,
    OreModal,
    OreNavigationBar,
    OreSnackbarHost,
    OreTabBar,
    OreText,
    OreToastHost,
)
from ..components.containers import _split_background
from ..core import (
    OreAssetImage,
    OreSubpageSlideOverlay,
    get_pyreact,
    palette_color,
    rgba_to_color,
    use_input_mode,
    use_navigation_stack,
    use_viewport,
)
from ..core._page_cache import coerce_utf8_bytes
from ..template_services import resolve_template_services
from ..tokens.spacing import LAYERS
from ._play_prompts import OnlinePlayWarningTemplate
from ._play_realms import PlayRealmsTab, RealmsAddJoinModal
from ._play_servers import AddServerFormTemplate, PlayServersTab, preview_add_server
from ._play_subpages import (
    EditServerFormTemplate,
    SavedServersTemplate,
    ServerExperienceDetailsTemplate,
)
from ._play_worlds import PlayWorldsTab, load_play_worlds_state
from ._world_companions import StartFromTemplateTemplate
from ._worlds_edit_social import _EditWorldSocialHost
from .create_new_world import CreateNewWorldTemplate
from .worlds_edit import EditWorldTemplate, _call_bus, _use_deferred_social_bus

pr = get_pyreact()

_TAB_ALIASES = {
    "worlds": "all",
    "all": "all",
    "realms": "realms",
    "servers": "servers",
}


def _build_play_tabs(world_count):
    return (
        {
            "key": "all",
            "testid": "play-screen-tab-bar-all",
            "label": "世界 (%d)" % int(world_count),
            "iconSrc": "textures/pyreact_ore/hbui/ui_menu_worldstab",
            "highlightIcon": True,
        },
        {
            "key": "realms",
            "testid": "play-screen-tab-bar-realms",
            "label": "Realms",
            "iconSrc": "textures/pyreact_ore/hbui/ui_menu_realmstab",
            "highlightIcon": True,
        },
        {
            "key": "servers",
            "testid": "play-screen-tab-bar-servers",
            "label": "服务器",
            "iconSrc": "textures/pyreact_ore/hbui/ui_menu_servertab",
            "highlightIcon": True,
        },
    )


@pr.Component
def _PlayBackdrop(activeTab="all", backdropTexture="hbui/background-main", vp=None):
    cur_vp = vp or use_viewport()
    if activeTab == "servers":
        hero_w = float(cur_vp["safe_w"])
        hero_h = hero_w * 9.0 / 16.0
        return pr.Panel(
            style=pr.Style(position=pr.Position.absolute, left=0, top=0, right=0, bottom=0, zIndex=1),
            children=[
                pr.Image(color=rgba_to_color((43.0 / 255.0, 44.0 / 255.0, 46.0 / 255.0, 1.0)), style=pr.Style(position=pr.Position.absolute, left=0, top=0, right=0, bottom=0, zIndex=1)),
                OreAssetImage(src="id://server-snowball-hero", width=hero_w, height=hero_h, fit="cover", smooth=True, style=pr.Style(position=pr.Position.absolute, left=0, top=0, zIndex=2)),
            ],
        )
    return pr.Panel(
        style=pr.Style(position=pr.Position.absolute, left=0, top=0, right=0, bottom=0, zIndex=1),
        children=_split_background(backdropTexture, cur_vp),
    )


def _build_world_modal(world_modal, on_close, on_confirm):
    if world_modal is None:
        return None
    if world_modal.get("kind") == "preview_unavailable":
        return OreModal(
            open=True,
            title="不可用",
            width=240.0,
            onClose=on_close,
            footer=[
                OreButton(label="返回", role="secondary", size="md", fullWidth=True, onClick=on_close),
            ],
            children=OreText(
                content="当前预览版暂不支持从模板创建世界。",
                variant="body",
                color=palette_color("white"),
            ),
        )
    return OreModal(
        open=True,
        title="是否加载实验世界？",
        width=238.0,
        closeOnScrim=True,
        horizontalFooter=False,
        inline=True,
        onClose=on_close,
        footer=[
            OreButton(
                label="返回",
                role="primary",
                fullWidth=True,
                onClick=on_close,
                style=pr.Style(width="100%"),
            ),
            OreButton(
                label="继续加载世界",
                role="secondary",
                fullWidth=True,
                onClick=on_confirm,
                style=pr.Style(width="100%"),
            ),
        ],
        children=pr.Panel(
            style=pr.Style(width="100%", flexDirection=pr.FlexDirection.column, gap=10.0),
            children=[
                OreText(content="这个世界使用的功能仍在开发中。这些功能可能随时会崩溃、中断或停止工作。", variant="body"),
                OreText(content="小心！你可能会失去你在这个世界中建造的任何东西。", variant="body"),
            ],
        ),
    )


def _render_play_tab_body(active_tab, ctx):
    options = ctx["options"]
    if active_tab == "realms":
        return PlayRealmsTab(
            vpW=ctx["vp_w"],
            initialRealmId=options.get("initialRealmId"),
            onPlayRealm=options.get("onPlayRealm") or ctx["on_play_realm"],
            onSubscribe=options.get("onSubscribe"),
            onJoinRealm=options.get("onJoinRealm"),
            onReopenRealm=options.get("onReopenRealm"),
            onRenewRealm=options.get("onRenewRealm"),
            onRealmHub=options.get("onRealmHub"),
            onInvites=options.get("onRealmInvites"),
            onAddJoin=options.get("onAddJoinRealm") or ctx.get("on_add_join_realm"),
            realms=options.get("realms"),
            loadState=options.get("realmsLoadState"),
            inviteData=options.get("realmInviteData"),
            runtimeState=options.get("runtimeState"),
            realmsData=options.get("realmsData"),
            services=ctx["services"],
        )
    if active_tab == "servers":
        return PlayServersTab(
            vpW=ctx["vp_w"],
            servers=options.get("servers"),
            onAddServer=options.get("onAddServer") or ctx["open_add_server"],
            onSavedServers=options.get("onSavedServers") or ctx["open_saved_servers"],
            onPlayServer=options.get("onPlayServer") or ctx["on_play_third_party"],
            onOpenExperience=options.get("onOpenExperience") or ctx["open_experience_pdp"],
            fabData=options.get("serverFabData"),
            runtimeState=options.get("runtimeState"),
            services=ctx["services"],
        )
    return PlayWorldsTab(
        entries=ctx["world_entries"],
        viewMode=ctx["view_mode"],
        pageIndex=ctx["worlds_page"],
        onPageChange=ctx["set_worlds_page"],
        onToggleView=ctx["toggle_view"],
        vpW=ctx["vp_w"],
        vpH=ctx["vp_h"],
        inputMode=ctx["in_mode"],
        onPlayWorld=options.get("onPlayWorld") or ctx["on_click_world"],
        onEditWorld=options.get("onEditWorld") or ctx["on_edit_world"],
        onCreateWorld=options.get("onCreateWorld") or ctx["on_create_world"],
        onImportWorld=options.get("onImportWorld") or ctx["on_import_world"],
        onPreviewTemplateUnavailable=ctx["on_preview_unavailable"],
        services=ctx["services"],
    )


def _build_play_main_shell(main_shell_ref, active_tab, vp, nav_bar, tab_bar_wrap, tab_body, backdrop_tex):
    return pr.Panel(
        key="play_main_shell",
        ref=main_shell_ref,
        _oreStaticShell=True,
        style=pr.Style(position=pr.Position.absolute, left=0, top=0, width="100%", height="100%"),
        children=[
            _PlayBackdrop(activeTab=active_tab, backdropTexture=backdrop_tex, vp=vp),
            pr.Panel(
                style=pr.Style(position=pr.Position.absolute, left=0, top=0, right=0, bottom=0, flexDirection=pr.FlexDirection.column, zIndex=4),
                children=[
                    nav_bar,
                    pr.Panel(
                        style=pr.Style(width="100%", flexGrow=1, flexShrink=1, flexBasis=0, flexDirection=pr.FlexDirection.column),
                        children=[
                            tab_bar_wrap,
                            tab_body,
                            pr.Image(
                                color=palette_color("black", 77.0 / 255.0),
                                style=pr.Style(position=pr.Position.absolute, left=0, right=0, top=0, height=1.0, zIndex=LAYERS["top_shadow"]),
                            ),
                        ],
                    ),
                ],
            ),
        ],
    )


def _play_tab_route(tab_key, worlds_page=0):
    if tab_key == "servers":
        return "/play/servers"
    if tab_key == "realms":
        return "/play/realms"
    if int(worlds_page or 0) > 0:
        return "/play/all/?page=%d" % (int(worlds_page) + 1)
    return "/play/all"


@pr.Component
def PlayTemplate(initialTab="all", initialViewMode="grid", onBack=None,
                 worlds=None, services=None, **options):
    """Bind caller-owned worlds and saved servers, or use the showcase data by default."""
    services = resolve_template_services(services)
    init_tab = _TAB_ALIASES.get(initialTab, "all")
    active_tab, set_active_tab = pr.use_state(init_tab)
    view_mode, set_view_mode = pr.use_state(initialViewMode or "grid")
    worlds_page, set_worlds_page = pr.use_state(0)
    subpage, set_subpage = pr.use_state(options.get("initialSubpage"))
    world_modal, set_world_modal = pr.use_state(None)
    realms_add_open, set_realms_add_open = pr.use_state(False)
    social_open, set_social_open = pr.use_state(False)
    social_bus = pr.use_ref({})
    main_shell_ref = pr.use_ref(None)
    social_mounted, inner_social_bus = _use_deferred_social_bus(social_bus)

    world_entries, world_tab_count = load_play_worlds_state(
        worlds, options.get("lanWorlds"), options.get("friendWorlds"),
        services=services, state=options.get("runtimeState"))
    tabs = _build_play_tabs(world_tab_count)
    vp = use_viewport()
    in_mode = use_input_mode()

    def _sync_base_route():
        if subpage is None and active_tab != "realms":
            services.navigate(_play_tab_route(active_tab, worlds_page), replace=True)
        return None

    pr.use_effect(_sync_base_route, (active_tab, worlds_page, subpage))

    def _switch_tab(next_tab):
        set_active_tab(next_tab)
        if next_tab != "realms":
            services.navigate(_play_tab_route(next_tab, worlds_page), replace=True)

    def _change_worlds_page(p_idx):
        set_worlds_page(int(p_idx))
        services.navigate(_play_tab_route("all", p_idx), replace=True)

    def _close_subpage():
        set_subpage(None)
        if active_tab != "realms":
            services.navigate(_play_tab_route(active_tab, worlds_page), replace=True)

    def _handle_back():
        if realms_add_open:
            set_realms_add_open(False)
        elif world_modal is not None:
            set_world_modal(None)
        elif subpage is not None:
            _close_subpage()
        elif callable(onBack):
            onBack()

    use_navigation_stack(_handle_back)
    open_social = pr.use_callback(partial(_call_bus, social_bus, "set_open", True), ())

    def _on_click_world(item):
        kind = item.get("kind")
        wid = coerce_utf8_bytes(item.get("id", ""))
        if kind in ("lan", "friend"):
            notif = services.context("vanilla.notificationOptions", {}) or {}
            if bool(notif.get("doNotShowMultiplayerOnlineSafetyWarning", False)):
                if kind == "lan":
                    facet, method = "vanilla.networkWorldJoiner", "joinLanServer"
                else:
                    facet, method = "vanilla.networkWorldJoiner", "joinFriendServer"
                if services.handles(facet, method):
                    services.call(facet, method, wid)
                    services.notify("正在加入世界: " + item["title"])
                return
            set_subpage({
                "kind": "warning",
                "warn_kind": "LAN",
                "target_id": wid,
                "is_friend": (kind == "friend"),
                "return_route": _play_tab_route(active_tab, worlds_page),
            })
            return
        if item.get("isExperimental"):
            set_world_modal(item)
            return
        facet, method = "vanilla.worldStartup", "startLocalWorld"
        if services.handles(facet, method):
            services.call(facet, method, wid)
            services.notify("正在进入世界: " + item["title"])

    def _confirm_world_modal():
        item = world_modal
        set_world_modal(None)
        if item is not None and item.get("kind") != "preview_unavailable":
            facet, method = "vanilla.worldStartup", "startLocalWorld"
            if services.handles(facet, method):
                services.call(facet, method,
                              coerce_utf8_bytes(item.get("id", "")))
                services.notify("正在进入世界: " + item["title"])

    def _on_edit_world(item):
        wid = coerce_utf8_bytes(item["id"] if isinstance(item, dict) else item)
        record = item.get("world") if isinstance(item, dict) and worlds is not None else None
        set_subpage({"kind": "edit_world", "world_id": wid,
                     "world": record, "item": item})

    def _on_create_world():
        ctx = services.context() or {}
        tpl_ops = ctx.get("vanilla.worldTemplateOperations") or {}
        tpl_avail = tpl_ops.get("isTemplateScreenAvailable", True) is not False
        if bool(ctx.get("isTrial", False)) or (not tpl_avail):
            services.navigate("/create-new-world/general", replace=False)
            set_subpage({"kind": "create_world"})
        elif ctx.get("isOnline") is False:
            services.navigate("/start-from-template/owned-by-me", replace=False)
            set_subpage({"kind": "start_from_template", "tab": "owned-by-me"})
        else:
            services.navigate("/start-from-template/marketplace-pass", replace=False)
            set_subpage({"kind": "start_from_template", "tab": "marketplace-pass"})

    def _on_import_world():
        facet, method = "vanilla.worldTransfer", "importWorld.run"
        if services.handles(facet, method):
            services.call(facet, method)
            services.notify("请选择要导入的世界文件")

    def _on_play_realm(rid):
        set_subpage({
            "kind": "warning",
            "warn_kind": "realm",
            "target_id": coerce_utf8_bytes(rid),
            "is_friend": False,
            "return_route": "/play/realms/" + coerce_utf8_bytes(rid),
        })

    def _on_play_third_party(exp_id):
        set_subpage({
            "kind": "warning",
            "warn_kind": "third-party",
            "target_id": coerce_utf8_bytes(exp_id),
            "is_friend": False,
            "return_route": "/play/servers",
        })

    tab_body = _render_play_tab_body(active_tab, {
        "options": options,
        "services": services,
        "vp_w": float(vp["safe_w"]),
        "vp_h": float(vp["safe_h"]),
        "world_entries": world_entries,
        "view_mode": view_mode,
        "worlds_page": worlds_page,
        "set_worlds_page": _change_worlds_page,
        "toggle_view": partial(set_view_mode, "list" if view_mode == "grid" else "grid"),
        "in_mode": in_mode,
        "on_click_world": _on_click_world,
        "on_edit_world": _on_edit_world,
        "on_create_world": _on_create_world,
        "on_import_world": _on_import_world,
        "on_preview_unavailable": partial(set_world_modal, {"kind": "preview_unavailable"}),
        "on_play_realm": _on_play_realm,
        "on_play_third_party": _on_play_third_party,
        "on_add_join_realm": partial(set_realms_add_open, True),
        "open_add_server": partial(set_subpage, {"kind": "add_server"}),
        "open_saved_servers": partial(set_subpage, {"kind": "saved_servers"}),
        "open_experience_pdp": lambda eid, lid: set_subpage({"kind": "server_pdp", "exp_id": eid, "layout_id": lid}),
    })

    subpage_open = (subpage is not None)

    def _submit_server(and_play, payload):
        # The owner performs the write and returns the id, or False to keep the draft.
        submit = options.get("onSubmitServer")
        added_id = (submit(payload, and_play) if callable(submit)
                    else preview_add_server(payload, services=services))
        if added_id is False:
            return
        if and_play and added_id is not None and added_id != "":
            set_subpage({"kind": "warning", "warn_kind": "external",
                         "target_id": coerce_utf8_bytes(added_id),
                         "return_route": _play_tab_route(active_tab, worlds_page)})
        else:
            _close_subpage()

    def _render_subpage():
        if subpage is None:
            return None
        sk = subpage.get("kind")
        if sk == "add_server":
            custom = options.get("servers") is not None or options.get("serverDraft") is not None
            writable = (callable(options.get("onSubmitServer")) or
                        services.handles("vanilla.externalServerWorldList",
                                         "addExternalServerWorld"))
            draft = (options.get("serverDraft") or {}) if custom else None
            return AddServerFormTemplate(
                onBack=_close_subpage, draft=draft,
                onAdd=partial(_submit_server, False) if writable else None,
                onAddAndPlay=partial(_submit_server, True) if writable else None,
                runtimeState=options.get("serverDraft"),
                services=services)
        if sk == "saved_servers":
            return SavedServersTemplate(
                onBack=_close_subpage,
                servers=options.get("servers"), onLoadServer=options.get("onLoadServer"),
                onEditServer=options.get("onEditServer"), onSaveServer=options.get("onSaveServer"),
                onDeleteServer=options.get("onDeleteServer"),
                services=services,
            )
        if sk == "edit_server":
            return EditServerFormTemplate(serverId=subpage["server_id"], server=subpage.get("server"),
                                          onBack=_close_subpage, onDone=_close_subpage,
                                          onSave=options.get("onSaveServer"),
                                          onDelete=options.get("onDeleteServer"),
                                          services=services)
        if sk == "server_pdp":
            return ServerExperienceDetailsTemplate(
                experienceId=subpage.get("exp_id", ""),
                layoutId=subpage.get("layout_id", "ExampleLayout"),
                onBack=_close_subpage,
                experienceData=options.get("experienceData"),
                onPlay=options.get("onPlayServer"),
                runtimeState=options.get("runtimeState"),
                services=services,
            )
        if sk == "warning":
            return OnlinePlayWarningTemplate(
                kind=subpage.get("warn_kind", "LAN"),
                targetId=subpage.get("target_id", ""),
                isFriendWorld=bool(subpage.get("is_friend", False)),
                returnRoute=subpage.get("return_route", "/play/all"),
                onBack=_close_subpage,
                onComplete=lambda _tid: _close_subpage(),
                runtimeState=options.get("runtimeState"),
                services=services,
            )
        if sk == "edit_world":
            play = options.get("onPlayWorld")
            return EditWorldTemplate(
                key=subpage["world_id"], worldId=subpage["world_id"], world=subpage.get("world"),
                onPlay=partial(play, subpage["item"]) if callable(play) else None,
                initialTab="general", onBack=_close_subpage, onWorldChange=options.get("onWorldChange"),
                onDuplicateWorld=options.get("onDuplicateWorld"),
                onDeleteWorld=options.get("onDeleteWorld"), services=services)
        if sk == "create_world":
            return CreateNewWorldTemplate(initialTab="general", onBack=_close_subpage,
                                          onCreate=options.get("onCreate"),
                                          onCreateRealm=options.get("onCreateRealm"),
                                          onMarketplace=options.get("onMarketplace"),
                                          initialData=options.get("initialData"),
                                          seedTemplates=options.get("seedTemplates"),
                                          services=services)
        if sk == "start_from_template":
            return StartFromTemplateTemplate(initialTab=subpage.get("tab", "marketplace-pass"),
                                             onBack=_close_subpage,
                                             onCreateNew=options.get("onCreateNewFromTemplate"),
                                             templates=options.get("startFromTemplates"),
                                             runtimeState=options.get("runtimeState"),
                                             services=services)
        return None

    has_overlay_open = bool(social_open or subpage_open or (world_modal is not None) or realms_add_open)
    tab_bar_wrap = pr.Panel(
        style=pr.Style(width="100%", paddingHorizontal=10.0, marginTop=4.0, flexShrink=0),
        children=OreTabBar(
            tabs=tabs, activeKey=active_tab, onChange=_switch_tab,
            showKeyHints=(not has_overlay_open), overlayHints=True, highlightIcons=True, iconSize=12.0, inputMode=in_mode,
        ),
    )
    nav_bar = OreNavigationBar(
        title="游戏", showBack=True, onBack=_handle_back, socialLabel="社交 (2)", onSocialClick=open_social,
    )
    main_shell = _build_play_main_shell(
        main_shell_ref, active_tab, vp, nav_bar, tab_bar_wrap, tab_body,
        options.get("backdropTexture", "hbui/background-main"),
    )
    modal_el = _build_world_modal(world_modal, partial(set_world_modal, None), _confirm_world_modal)
    realms_add_el = (
        RealmsAddJoinModal(
            open=True,
            onClose=partial(set_realms_add_open, False),
            onPickRoute=options.get("onPickRealmRoute"),
            runtimeState=options.get("runtimeState"),
            services=services,
        )
        if realms_add_open
        else None
    )

    return pr.Panel(
        style=pr.Style(width="100%", height="100%"),
        children=[
            main_shell,
            OreSubpageSlideOverlay(
                open=subpage_open, renderContent=_render_subpage,
                parentRef=main_shell_ref, zIndex=550, keyPrefix="play_subpage_slide",
            ),
            _EditWorldSocialHost(
                key="play_social_host", socialBus=inner_social_bus,
                hasOuterModal=(subpage_open or world_modal is not None or realms_add_open),
                onOpenChange=set_social_open,
                socialData=options.get("socialData"),
                runtimeState=options.get("socialRuntimeState", options.get("runtimeState")),
                services=services,
            ) if social_mounted else None,
            modal_el,
            realms_add_el,
            OreSnackbarHost(),
            OreToastHost(),
        ],
    )
