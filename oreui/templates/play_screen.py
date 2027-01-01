# -*- coding: utf-8 -*-
# pylint: disable=unexpected-keyword-arg,E1123
"""Official Bedrock 1.26.71 `Play` Screen Template (`oreui/templates/play_screen.py`, Python 2.7).

Implements `/play/all` (Worlds grid & list), `/play/realms` (owned + joined Realms
2-column view), `/play/servers` (SNOWBALL SHOWDOWN hero + featured shelf), plus
`/play/servers/add` subpage and the shared Social Drawer overlay.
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
    queue_snackbar,
    rgba_to_color,
    use_input_mode,
    use_navigation_stack,
    use_viewport,
)
from ..tokens.spacing import LAYERS
from ._play_realms import PlayRealmsTab
from ._play_servers import AddServerFormTemplate, PlayServersTab
from ._play_worlds import PlayWorldsTab, load_play_worlds_entries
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
            "label": "世界 (%d)" % int(world_count),
            "iconSrc": "textures/pyreact_ore/hbui/ui_menu_worldstab",
            "highlightIcon": True,
        },
        {
            "key": "realms",
            "label": "Realms",
            "iconSrc": "textures/pyreact_ore/hbui/ui_menu_realmstab",
            "highlightIcon": True,
        },
        {
            "key": "servers",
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


def _play_social_mut(key, val):
    if key == "_toast" and val:
        from ..core import queue_snackbar
        queue_snackbar(val)


def _build_world_modal(world_modal, on_close, on_confirm):
    if world_modal is None:
        return None
    if world_modal.get("isExperimental"):
        return OreModal(
            open=True,
            title="是否加载实验世界？",
            width=240.0,
            onClose=on_close,
            children=pr.Panel(
                style=pr.Style(width="100%", flexDirection=pr.FlexDirection.column, gap=6.0),
                children=[
                    OreText(content="这个世界使用的功能仍在开发中。这些功能可能随时会崩溃、中断或停止工作。", variant="body", color=palette_color("white")),
                    OreText(content="小心！你可能会失去你在这个世界中建造的任何东西。", variant="body", color=palette_color("white")),
                ],
            ),
            actions=[
                OreButton(label="返回", role="secondary", size="md", onClick=on_close, style=pr.Style(flexGrow=1, flexBasis=0)),
                OreButton(label="继续加载世界", role="primary", size="md", onClick=on_confirm, style=pr.Style(flexGrow=1, flexBasis=0)),
            ],
        )
    return OreModal(
        open=True,
        title="线上游戏未分级",
        width=240.0,
        onClose=on_close,
        children=OreText(
            content="线上游戏可能会含有聊天消息或其他用户创作的内容，这些内容未经评级，可能并不适合所有年龄段。",
            variant="body",
            color=palette_color("white"),
        ),
        actions=[
            OreButton(label="返回", role="secondary", size="md", onClick=on_close, style=pr.Style(flexGrow=1, flexBasis=0)),
            OreButton(label="继续", role="primary", size="md", onClick=on_confirm, style=pr.Style(flexGrow=1, flexBasis=0)),
        ],
    )


def _render_play_tab_body(active_tab, ctx):
    options = ctx["options"]
    if active_tab == "realms":
        return PlayRealmsTab(
            vpW=ctx["vp_w"],
            initialRealmId=options.get("initialRealmId"),
            onPlayRealm=options.get("onPlayRealm"),
            onRealmHub=options.get("onRealmHub"),
            onInvites=options.get("onRealmInvites"),
            onAddJoin=options.get("onAddJoinRealm"),
        )
    if active_tab == "servers":
        return PlayServersTab(
            vpW=ctx["vp_w"],
            onAddServer=options.get("onAddServer") or ctx["open_add_server"],
            onSavedServers=options.get("onSavedServers"),
            onPlayServer=options.get("onPlayServer"),
        )
    return PlayWorldsTab(
        entries=ctx["world_entries"],
        viewMode=ctx["view_mode"],
        onToggleView=ctx["toggle_view"],
        vpW=ctx["vp_w"],
        vpH=ctx["vp_h"],
        inputMode=ctx["in_mode"],
        onPlayWorld=options.get("onPlayWorld"),
        onWorldModal=ctx["set_world_modal"],
        onEditWorld=options.get("onEditWorld") or ctx["set_edit_world_id"],
        onCreateWorld=options.get("onCreateWorld") or ctx["open_create_world"],
        onImportWorld=options.get("onImportWorld"),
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


@pr.Component
def PlayTemplate(initialTab="all", initialViewMode="grid", onBack=None, **options):
    """Official Bedrock 1.26.71 `Play` full-screen template (`世界` / `Realms` / `服务器`)."""
    init_tab = _TAB_ALIASES.get(initialTab, "all")
    active_tab, set_active_tab = pr.use_state(init_tab)
    view_mode, set_view_mode = pr.use_state(initialViewMode or "grid")
    add_server_open, set_add_server_open = pr.use_state(False)
    edit_world_id, set_edit_world_id = pr.use_state(None)
    create_world_open, set_create_world_open = pr.use_state(False)
    world_modal, set_world_modal = pr.use_state(None)
    social_bus = pr.use_ref({})
    main_shell_ref = pr.use_ref(None)
    social_mounted, inner_social_bus = _use_deferred_social_bus(social_bus)

    world_entries = pr.use_memo(load_play_worlds_entries, ())
    tabs = pr.use_memo(partial(_build_play_tabs, len(world_entries)), (len(world_entries),))
    vp = use_viewport()
    in_mode = use_input_mode()

    def _handle_back():
        if world_modal is not None:
            set_world_modal(None)
        elif add_server_open:
            set_add_server_open(False)
        elif edit_world_id is not None:
            set_edit_world_id(None)
        elif create_world_open:
            set_create_world_open(False)
        elif callable(onBack):
            onBack()

    use_navigation_stack(_handle_back)
    open_social = pr.use_callback(partial(_call_bus, social_bus, "set_open", True), ())

    def _confirm_world_modal():
        item = world_modal
        set_world_modal(None)
        if item is not None:
            queue_snackbar("正在进入世界: %s" % item["title"])

    tab_body = _render_play_tab_body(active_tab, {
        "options": options,
        "vp_w": float(vp["safe_w"]),
        "vp_h": float(vp["safe_h"]),
        "world_entries": world_entries,
        "view_mode": view_mode,
        "toggle_view": partial(set_view_mode, "list" if view_mode == "grid" else "grid"),
        "in_mode": in_mode,
        "set_world_modal": set_world_modal,
        "set_edit_world_id": set_edit_world_id,
        "open_add_server": partial(set_add_server_open, True),
        "open_create_world": partial(set_create_world_open, True),
    })

    subpage_open = add_server_open or (edit_world_id is not None) or create_world_open

    def _render_subpage():
        if add_server_open:
            return AddServerFormTemplate(onBack=partial(set_add_server_open, False))
        if edit_world_id is not None:
            return EditWorldTemplate(worldId=edit_world_id, initialTab="general", onBack=partial(set_edit_world_id, None))
        if create_world_open:
            return CreateNewWorldTemplate(initialTab="general", onBack=partial(set_create_world_open, False))
        return None

    tab_bar_wrap = pr.Panel(
        style=pr.Style(width="100%", paddingHorizontal=10.0, marginTop=4.0, flexShrink=0),
        children=OreTabBar(
            tabs=tabs, activeKey=active_tab, onChange=set_active_tab,
            showKeyHints=True, overlayHints=True, highlightIcons=True, iconSize=12.0, inputMode=in_mode,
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
                hasOuterModal=(subpage_open or world_modal is not None), mut=_play_social_mut,
            ) if social_mounted else None,
            modal_el,
            OreSnackbarHost(),
            OreToastHost(),
        ],
    )
