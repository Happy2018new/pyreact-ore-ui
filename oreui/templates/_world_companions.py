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
    use_navigation_stack,
    use_viewport,
)
from ..core._page_cache import coerce_utf8_bytes
from ..template_services import resolve_template_services
from ._play_prompts import _build_main_menu_stub
from .create_new_world import CreateNewWorldTemplate
from .worlds_edit import EditWorldTemplate

pr = get_pyreact()

_TEMPLATE_TABS = (
    {"key": "marketplace-pass", "label": "Marketplace Pass"},
    {"key": "featured-creators", "label": "精选创作者"},
    {"key": "owned-by-me", "label": "我拥有的"},
)

@pr.Component
def StartFromTemplateTemplate(initialTab="marketplace-pass", onBack=None,
                              onCreateNew=None, templates=None,
                              services=None, runtimeState=None, **options):
    """Official Bedrock 1.26.71 `/start-from-template/:tab` Create-from-Template selector."""
    services = resolve_template_services(services)
    active_tab, set_active_tab = pr.use_state(initialTab or "marketplace-pass")
    open_cnw, set_open_cnw = pr.use_state(False)
    vp = use_viewport()

    def _sync_route():
        if not open_cnw:
            services.navigate("/start-from-template/" + coerce_utf8_bytes(active_tab), replace=True)
        return None

    pr.use_effect(_sync_route, (active_tab, open_cnw))

    if open_cnw:
        return CreateNewWorldTemplate(initialTab="general",
                                      onBack=partial(set_open_cnw, False),
                                      services=services)

    def _on_create(template=None):
        if callable(onCreateNew):
            onCreateNew(template)
        elif template is not None:
            services.notify("创建模板世界需要调用方提供 onCreateNew(template)。")
        else:
            services.navigate("/create-new-world/general", replace=False)
            set_open_cnw(True)

    ctx = runtimeState if runtimeState is not None else services.context()
    ctx = ctx or {}
    feat_ctx = ctx.get("vanilla.featuredWorldTemplateList") or {}
    owned_ctx = ctx.get("vanilla.ownedWorldTemplateList") or {}
    tpl_cards = templates
    if tpl_cards is None:
        tpl_cards = []
        for item in (feat_ctx.get("featuredWorldTemplates") or ()):
            if isinstance(item, dict):
                tpl_cards.append({
                    "title": item.get("title") or item.get("name", ""),
                    "creator": item.get("creatorName", ""),
                    "image": item.get("imageUrl") or item.get("thumbnailPath", ""),
                })
            else:
                tpl_cards.append((item, "", ""))
        for item in (owned_ctx.get("ownedTemplateWorldList") or ()):
            if isinstance(item, dict):
                tpl_cards.append({
                    "title": item.get("title") or item.get("name", ""),
                    "creator": item.get("creatorName", ""),
                    "image": item.get("imageUrl") or item.get("thumbnailPath", ""),
                })
            else:
                tpl_cards.append((item, "", ""))
    normalized_cards = []
    for item in tpl_cards:
        if isinstance(item, dict):
            normalized_cards.append((item.get("title", ""),
                                     item.get("creator", ""),
                                     item.get("image", item.get("src", ""))))
        else:
            normalized_cards.append(item)
    card_els = [
        MediaTileCard(
            key="sft_card_%d" % i,
            title=tname,
            width=120.0,
            src=tsrc,
            onClick=partial(_on_create, item),
        )
        for i, (tname, _creator, tsrc) in enumerate(normalized_cards)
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
def EditRealmWorldTemplate(realmId=None, initialTab="general", onBack=None, **options):
    """Official Bedrock 1.26.71 `/edit-realm-world/<id>/<tab>` reusing `EditWorldTemplate`."""
    services = resolve_template_services(options.get("services"))
    resolved_realm_id = realmId or services.context("selectedRealmId")
    if not resolved_realm_id and services.is_showcase:
        resolved_realm_id = "realm-1"
    rid = coerce_utf8_bytes(resolved_realm_id or "")
    tab = coerce_utf8_bytes(initialTab or "general")
    return EditWorldTemplate(
        worldId=options.get("worldId") or resolved_realm_id,
        initialTab=tab,
        routePrefix="/edit-realm-world/" + rid,
        isRealmEdit=True,
        onBack=onBack,
        **options
    )


@pr.Component
def EditWorldThumbnailTemplate(worldId=None, onBack=None, screenshots=None,
                               onSelect=None, onSort=None, sortOrder="newest",
                               services=None, **options):
    """Official Bedrock 1.26.71 `/edit-world-thumbnail/<id>` screenshot gallery & filter."""
    services = resolve_template_services(services)
    resolved_world_id = worldId or services.context("selectedWorldId")
    if not resolved_world_id and services.is_showcase:
        resolved_world_id = "world-2"
    wid = coerce_utf8_bytes(resolved_world_id or "")
    filter_open, set_filter_open = pr.use_state(False)
    filter_mode, set_filter_mode = pr.use_state("all")
    current_sort = sortOrder or "newest"
    vp = use_viewport()

    def _sync_route():
        services.navigate("/edit-world-thumbnail/" + wid, replace=True)
        return None

    pr.use_effect(_sync_route, (wid,))
    use_navigation_stack(onBack)

    screenshot_items = screenshots
    if screenshot_items is None:
        screenshot_items = services.fixture("thumbnail_screenshots", []) or []
    normalized_items = []
    for index, item in enumerate(screenshot_items):
        if isinstance(item, dict):
            normalized_items.append((
                item.get("id", "thumbnail-%d" % index),
                item.get("title") or item.get("name", ""),
                item.get("src") or item.get("image") or item.get("thumbnail", ""),
                bool(item.get("featured", item.get("isFeatured", False))),
            ))
        else:
            normalized_items.append(item)
    shown_items = [it for it in normalized_items if (filter_mode == "all") or it[3]]

    def _select_screenshot(src, title):
        if callable(onSelect):
            onSelect(src)
        else:
            services.notify("未选择“%s”：需要调用方提供 onSelect(src)。" % title)

    def _request_sort():
        next_sort = "oldest" if current_sort == "newest" else "newest"
        if callable(onSort):
            onSort(next_sort)
        else:
            services.notify("排序未执行：需要调用方提供 onSort(order) 来更新截图列表。")

    cards = [
        MediaTileCard(
            key="thumb_shot_" + sid,
            title=stitle,
            width=128.0,
            src=ssrc,
            onClick=partial(_select_screenshot, ssrc, stitle),
        )
        for sid, stitle, ssrc, _feat in shown_items
    ]
    all_count = len(normalized_items)
    featured_count = len([it for it in normalized_items if it[3]])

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
                    OreButton(label="显示所有 (%d)" % all_count, role="primary" if filter_mode == "all" else "secondary", fullWidth=True, onClick=lambda: (set_filter_mode("all"), set_filter_open(False))),
                    OreButton(label="已展示 (%d)" % featured_count, role="primary" if filter_mode == "featured" else "secondary", fullWidth=True, onClick=lambda: (set_filter_mode("featured"), set_filter_open(False))),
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
                                label="显示所有 (%d)" % all_count if filter_mode == "all" else "已展示 (%d)" % featured_count,
                                role="secondary",
                                onClick=partial(set_filter_open, True),
                                style=pr.Style(width=120.0),
                            ),
                            OreButton(
                                key="sort_dropdown_btn",
                                label="从新到旧" if current_sort == "newest" else "从旧到新",
                                role="secondary",
                                onClick=_request_sort,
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
def ExportWorldTemplate(worldId=None, mode="regular", onBack=None, **options):
    """Official Bedrock 1.26.71 `/export-world/<id>/{regular,template}` export settings screen."""
    services = resolve_template_services(options.get("services"))
    on_export = options.get("onExport")
    resolved_world_id = worldId or services.context("selectedWorldId")
    if not resolved_world_id and services.is_showcase:
        resolved_world_id = "world-2"
    wid = coerce_utf8_bytes(resolved_world_id or "")
    exp_mode = "template" if mode == "template" else "regular"
    clear_players, set_clear_players = pr.use_state(True)
    exited, set_exited = pr.use_state(False)
    vp = use_viewport()

    def _sync_route():
        if not exited:
            services.navigate("/export-world/%s/%s" % (wid, exp_mode), replace=True)
        return None

    pr.use_effect(_sync_route, (wid, exp_mode, exited))

    def _on_cancel():
        if services.handles("vanilla.worldOperations", "clearExportWorldResult"):
            services.call("vanilla.worldOperations", "clearExportWorldResult")
        if callable(onBack):
            onBack()
            set_exited(True)
        elif services.navigate("/main-menu", replace=True):
            set_exited(True)
        else:
            services.notify("关闭导出页面需要调用方提供 onBack 或导航处理器。")

    def _on_export():
        export_options = {}
        if exp_mode == "template":
            export_options["clearPlayerData"] = bool(clear_players)
        if callable(on_export):
            on_export(wid, exp_mode, export_options)
            return
        if services.handles("oreui.exportWorld", "run"):
            services.call("oreui.exportWorld", "run", wid, exp_mode, export_options)
            return
        services.notify("导出世界需要调用方提供 onExport(worldId, mode, options) 或 oreui.exportWorld.run。")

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
                OreButton(label="导出", role="primary", onClick=_on_export, style=pr.Style(flexGrow=1, flexBasis=0)),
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
