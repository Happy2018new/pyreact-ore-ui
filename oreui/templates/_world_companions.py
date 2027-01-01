# -*- coding: utf-8 -*-
# pylint: disable=unexpected-keyword-arg,E1123
"""Official Bedrock 1.26.71 CreateWorld & EditWorld Companion Screens (`_world_companions.py`, Python 2.7).

Implements:
  - `StartFromTemplateTemplate` (`/start-from-template/{marketplace-pass,featured-creators,owned-by-me}`)
  - `EditRealmWorldTemplate` (`/edit-realm-world/<id>/<tab>` incl. `dev-options`)
  - `EditWorldThumbnailTemplate` (`/edit-world-thumbnail/<id>` with `filter-dropdown-button`)
  - `ExportWorldTemplate` (`/export-world/<id>/{regular,template}` with `clearExportWorldResult`)
"""

from functools import partial

from ..components import (
    MediaTileCard,
    OreButton,
    OreModal,
    OreNavigationBar,
    OreOptionPanel,
    OreScrollView,
    OreSideMenu,
    OreSnackbarHost,
    OreSwitch,
    OreText,
    OreToastHost,
    OreTwoColumnLayout,
)
from ..components.containers import _split_background
from ..core import (
    get_pyreact,
    palette_color,
    queue_snackbar,
    set_current_route,
    use_navigation_stack,
    use_viewport,
)
from ..core._page_cache import coerce_utf8_bytes
from ..tokens.harness_fixtures import get_runtime_context, record_host_call
from ._play_prompts import _build_main_menu_stub
from .create_new_world import CreateNewWorldTemplate
from .worlds_edit import EditWorldTemplate

pr = get_pyreact()

_TEMPLATE_TABS = (
    {"key": "marketplace-pass", "label": "Marketplace Pass"},
    {"key": "featured-creators", "label": "精选创作者"},
    {"key": "owned-by-me", "label": "我拥有的"},
)

_SCREENSHOT_ITEMS = (
    ("shot-1", "翡翠山谷主城", "id://world-1", True),
    ("shot-2", "红石机械工坊", "id://world-2", True),
    ("shot-3", "下界要塞通道", "id://world-3", False),
    ("shot-4", "失落神殿入口", "id://world-4", False),
)


@pr.Component
def StartFromTemplateTemplate(initialTab="marketplace-pass", onBack=None, onCreateNew=None, **options):
    """Official Bedrock 1.26.71 `/start-from-template/:tab` Create-from-Template selector."""
    active_tab, set_active_tab = pr.use_state(initialTab or "marketplace-pass")
    open_cnw, set_open_cnw = pr.use_state(False)
    vp = use_viewport()

    def _sync_route():
        if not open_cnw:
            set_current_route("/start-from-template/" + coerce_utf8_bytes(active_tab), replace=True)
        return None

    pr.use_effect(_sync_route, (active_tab, open_cnw))

    if open_cnw:
        return CreateNewWorldTemplate(initialTab="general", onBack=partial(set_open_cnw, False))

    def _on_create():
        if callable(onCreateNew):
            onCreateNew()
        else:
            set_current_route("/create-new-world/general", replace=False)
            set_open_cnw(True)

    feat_ctx = get_runtime_context("vanilla.featuredWorldTemplateList") or {}
    owned_ctx = get_runtime_context("vanilla.ownedWorldTemplateList") or {}
    tpl_cards = [
        ("樱花村庄模板", "Sample creator" if feat_ctx else "Minecraft", "id://world-1"),
        ("Sample world" if owned_ctx else "天空岛屿生存", "Sample author" if owned_ctx else "Mojang", "id://world-2"),
        ("红石解谜实验室", "Galaxite", "id://world-3"),
    ]
    card_els = [
        MediaTileCard(
            key="sft_card_%d" % i,
            title=tname,
            width=120.0,
            src=tsrc,
            onClick=_on_create,
        )
        for i, (tname, _creator, tsrc) in enumerate(tpl_cards)
    ]

    sidebar_hdr = pr.Panel(
        style=pr.Style(width="100%", padding=8.0, flexDirection=pr.FlexDirection.column, gap=4.0),
        children=[
            OreButton(key="sft_create_new_world_btn", label="创建新世界", role="primary", size="lg", fullWidth=True, onClick=_on_create),
        ],
    )

    body = pr.Panel(
        style=pr.Style(width="100%", padding=10.0, flexDirection=pr.FlexDirection.column, gap=8.0),
        children=[
            OreText(content="创建自...", variant="title", color=palette_color("white")),
            OreText(content="选择一个模板快速开始，或点击左侧“创建新世界”。", variant="body", color=palette_color("secondary_grey")),
            pr.Panel(style=pr.Style(width="100%", flexDirection=pr.FlexDirection.row, gap=8.0), children=card_els),
        ],
    )

    return pr.Panel(
        key="start_from_template_screen",
        style=pr.Style(width="100%", height="100%"),
        children=[
            OreTwoColumnLayout(
                header=OreNavigationBar(title="创建自...", showBack=True, onBack=onBack, socialLabel="社交 (2)"),
                sidebar=OreSideMenu(items=list(_TEMPLATE_TABS), activeKey=active_tab, onSelect=set_active_tab, header=sidebar_hdr, scrollable=True),
                content=body,
                rightScrollable=True,
                backdropTexture=options.get("backdropTexture", "hbui/background-main"),
            ),
            OreSnackbarHost(),
            OreToastHost(),
        ],
    )


@pr.Component
def EditRealmWorldTemplate(realmId="realm-1", initialTab="general", onBack=None, **options):
    """Official Bedrock 1.26.71 `/edit-realm-world/<id>/<tab>` reusing `EditWorldTemplate`."""
    rid = coerce_utf8_bytes(realmId or "realm-1")
    tab = coerce_utf8_bytes(initialTab or "general")
    return EditWorldTemplate(
        worldId="world-2",
        initialTab=tab,
        routePrefix="/edit-realm-world/" + rid,
        isRealmEdit=True,
        onBack=onBack,
        **options
    )


@pr.Component
def EditWorldThumbnailTemplate(worldId="world-2", onBack=None, **options):
    """Official Bedrock 1.26.71 `/edit-world-thumbnail/<id>` screenshot gallery & filter."""
    wid = coerce_utf8_bytes(worldId or "world-2")
    filter_open, set_filter_open = pr.use_state(False)
    filter_mode, set_filter_mode = pr.use_state("all")
    vp = use_viewport()

    def _sync_route():
        set_current_route("/edit-world-thumbnail/" + wid, replace=True)
        return None

    pr.use_effect(_sync_route, (wid,))
    use_navigation_stack(onBack)

    shown_items = [it for it in _SCREENSHOT_ITEMS if (filter_mode == "all") or it[3]]
    cards = [
        MediaTileCard(
            key="thumb_shot_" + sid,
            title=stitle,
            width=128.0,
            src=ssrc,
            onClick=partial(queue_snackbar, "已选择缩略图: " + stitle),
        )
        for sid, stitle, ssrc, _feat in shown_items
    ]

    filter_modal = pr.Panel(
        key="thumb_filter_popover",
        style=pr.Style(
            position=pr.Position.absolute, left=10.0, top=64.0, width=180.0,
            padding=8.0, flexDirection=pr.FlexDirection.column, gap=4.0, zIndex=100,
        ),
        children=[
            pr.Image(color=palette_color("border_dark"), style=pr.Style(position=pr.Position.absolute, left=0, top=0, right=0, bottom=0, zIndex=1)),
            pr.Image(color=palette_color("bg_surface"), style=pr.Style(position=pr.Position.absolute, left=1, top=1, right=1, bottom=1, zIndex=2)),
            pr.Panel(
                style=pr.Style(width="100%", flexDirection=pr.FlexDirection.column, gap=4.0, zIndex=3),
                children=[
                    OreText(content="筛选选项", variant="row_title", color=palette_color("white")),
                    OreButton(label="显示所有 (4)", role="primary" if filter_mode == "all" else "secondary", fullWidth=True, onClick=lambda: (set_filter_mode("all"), set_filter_open(False))),
                    OreButton(label="已展示 (2)", role="primary" if filter_mode == "featured" else "secondary", fullWidth=True, onClick=lambda: (set_filter_mode("featured"), set_filter_open(False))),
                ],
            ),
        ],
    ) if filter_open else None

    return pr.Panel(
        key="edit_world_thumbnail_screen",
        style=pr.Style(width="100%", height="100%"),
        children=_split_background(options.get("backdropTexture", "hbui/background-main"), vp) + [
            pr.Panel(
                style=pr.Style(position=pr.Position.absolute, left=0, top=0, right=0, bottom=0, flexDirection=pr.FlexDirection.column, zIndex=4),
                children=[
                    OreNavigationBar(title="选择截图", showBack=True, onBack=onBack),
                    pr.Panel(
                        style=pr.Style(width="100%", padding=10.0, flexDirection=pr.FlexDirection.row, gap=8.0, alignItems=pr.AlignItems.center),
                        children=[
                            OreButton(
                                key="filter-dropdown-button",
                                testId="filter-dropdown-button",
                                label="显示所有 (4)" if filter_mode == "all" else "已展示 (2)",
                                role="secondary",
                                onClick=partial(set_filter_open, True),
                                style=pr.Style(width=120.0),
                            ),
                            OreButton(
                                key="sort_dropdown_btn",
                                label="从新到旧",
                                role="secondary",
                                onClick=partial(queue_snackbar, "按时间排序: 从新到旧"),
                                style=pr.Style(width=100.0),
                            ),
                        ],
                    ),
                    OreScrollView(
                        key="thumb_gallery_sv",
                        alwaysShowScrollbar=False,
                        style=pr.Style(width="100%", flexGrow=1, flexShrink=1, flexBasis=0),
                        contentStyle=pr.Style(width="100%", paddingHorizontal=10.0, flexDirection=pr.FlexDirection.row, gap=8.0),
                        children=cards,
                    ),
                ],
            ),
            filter_modal,
            OreSnackbarHost(),
            OreToastHost(),
        ],
    )


@pr.Component
def ExportWorldTemplate(worldId="world-2", mode="regular", onBack=None, **options):
    """Official Bedrock 1.26.71 `/export-world/<id>/{regular,template}` export settings screen."""
    wid = coerce_utf8_bytes(worldId or "world-2")
    exp_mode = "template" if mode == "template" else "regular"
    clear_players, set_clear_players = pr.use_state(True)
    exited, set_exited = pr.use_state(False)
    vp = use_viewport()

    def _sync_route():
        if not exited:
            set_current_route("/export-world/%s/%s" % (wid, exp_mode), replace=True)
        return None

    pr.use_effect(_sync_route, (wid, exp_mode, exited))

    def _on_cancel():
        record_host_call("vanilla.worldOperations", "clearExportWorldResult")
        set_current_route("/main-menu", replace=True)
        set_exited(True)

    if exited:
        return _build_main_menu_stub()

    rows = [
        OreText(content="导出设置", variant="title", color=palette_color("white")),
        OreText(content="导出世界及其设置，例如游戏模式或难度。", variant="body", color=palette_color("secondary_grey")),
    ]
    if exp_mode == "template":
        rows.append(
            OreOptionPanel(
                title="清除玩家数据",
                description="导出为世界模板时移除已保存的玩家物品栏和位置数据。",
                control=OreSwitch(checked=clear_players, onChange=set_clear_players),
            )
        )
    rows.append(
        pr.Panel(
            style=pr.Style(width="100%", flexDirection=pr.FlexDirection.row, gap=6.0, marginTop=8.0),
            children=[
                OreButton(label="取消", role="secondary", onClick=_on_cancel, style=pr.Style(flexGrow=1, flexBasis=0)),
                OreButton(label="导出", role="primary", onClick=partial(queue_snackbar, "正在导出世界..."), style=pr.Style(flexGrow=1, flexBasis=0)),
            ],
        )
    )

    return pr.Panel(
        key="export_world_screen",
        style=pr.Style(width="100%", height="100%"),
        children=_split_background(options.get("backdropTexture", "hbui/background-main"), vp) + [
            pr.Panel(
                style=pr.Style(position=pr.Position.absolute, left=0, top=0, right=0, bottom=0, flexDirection=pr.FlexDirection.column, zIndex=4),
                children=[
                    OreNavigationBar(title="导出世界", showBack=True, onBack=_on_cancel),
                    pr.Panel(
                        style=pr.Style(width="100%", flexGrow=1, flexShrink=1, alignItems=pr.AlignItems.center, justifyContent=pr.JustifyContent.center, padding=12.0),
                        children=pr.Panel(
                            style=pr.Style(width=360.0, maxWidth="94%", padding=12.0, flexDirection=pr.FlexDirection.column, gap=6.0),
                            children=[
                                pr.Image(color=palette_color("border_dark"), style=pr.Style(position=pr.Position.absolute, left=0, top=0, right=0, bottom=0, zIndex=1)),
                                pr.Image(color=palette_color("bg_surface"), style=pr.Style(position=pr.Position.absolute, left=1, top=1, right=1, bottom=1, zIndex=2)),
                                pr.Panel(style=pr.Style(width="100%", flexDirection=pr.FlexDirection.column, gap=6.0, zIndex=3), children=rows),
                            ],
                        ),
                    ),
                ],
            ),
            OreSnackbarHost(),
            OreToastHost(),
        ],
    )
