# -*- coding: utf-8 -*-
# pylint: disable=unexpected-keyword-arg,E1123
"""Official Bedrock 1.26.71 Play Servers (`/play/servers`) & Add Server (`/play/servers/add`, Python 2.7).

Preserves 100% default-fixture pixel parity with Batch 1 while implementing all official
conditional states (`offline`, `trial`, `signed_out`, `empty_layout`, `legacy_servers`,
`manual_off`, `no_saved`), linked experience navigation, port blur clamping, dirty-back
confirmation modal, and exact `addExternalServerWorld` host calls.
"""

from functools import partial

from ..components import (
    MediaTileCard,
    OreButton,
    OreModal,
    OreNavigationBar,
    OreScrollView,
    OreSnackbarHost,
    OreText,
    OreTextField,
    OreToastHost,
)
from ..components.button import inline_label_width
from ..components.containers import _split_background
from ..core import (
    get_pyreact,
    palette_color,
    rgba_to_color,
    snap_physical_px,
    use_navigation_stack,
    use_viewport,
)
from ..core._page_cache import coerce_utf8_bytes
from ..template_services import resolve_template_services
from ..tokens.spacing import LAYERS
from ._play_subpages import clamp_server_port

pr = get_pyreact()

_BEVEL_TOP = (1.0, 1.0, 1.0, 0.10)
_BEVEL_BOT = (0.0, 0.0, 0.0, 0.30)
_SHELF_PILL_BG = (0.0, 0.0, 0.0, 0.50)
_SHELF_RULE_BG = (1.0, 1.0, 1.0, 0.30)


def _load_servers_fab(services=None, fab_data=None, shelf_patches=None):
    services = resolve_template_services(services)
    fab = fab_data if fab_data is not None else services.fixture("play_servers_fab_zh", {})
    fab = fab or {}
    hero_exp = ((fab.get("hero") or {}).get("fab") or {}).get("experience") or {}
    shelf_fab = (fab.get("shelf") or {}).get("fab") or {}
    raw_exps = ((shelf_fab.get("pagedExperiences") or {}).get("experiences")) or ()
    exps = [dict(e) for e in raw_exps]

    # Apply any runtime shelf overrides (e.g. `linked` fixture adding `linksTo.id` to experience[1])
    shelf_patches = shelf_patches if shelf_patches is not None else services.context("serverShelfPatches", {})
    shelf_patches = shelf_patches or {}
    for pk, pv in shelf_patches.items():
        if "experiences[" in pk and isinstance(pv, dict):
            idx_s = pk.split("experiences[", 1)[1].split("]", 1)[0]
            if idx_s.isdigit():
                eidx = int(idx_s)
                if 0 <= eidx < len(exps):
                    exps[eidx].update(pv)
    return hero_exp, shelf_fab, exps


def _build_servers_status_card(title, subtitle):
    return pr.Panel(
        key="servers_status_view",
        style=pr.Style(
            width="100%", flexGrow=1, flexShrink=1, padding=16.0,
            flexDirection=pr.FlexDirection.column, alignItems=pr.AlignItems.center,
            justifyContent=pr.JustifyContent.center,
        ),
        children=pr.Panel(
            style=pr.Style(width=320.0, maxWidth="92%", padding=14.0, flexDirection=pr.FlexDirection.column, alignItems=pr.AlignItems.center, gap=6.0),
            children=[
                pr.Image(color=palette_color("border_dark"), style=pr.Style(position=pr.Position.absolute, left=0, top=0, right=0, bottom=0, zIndex=1)),
                pr.Image(color=palette_color("bg_surface"), style=pr.Style(position=pr.Position.absolute, left=1, top=1, right=1, bottom=1, zIndex=2)),
                pr.Panel(
                    style=pr.Style(width="100%", flexDirection=pr.FlexDirection.column, alignItems=pr.AlignItems.center, gap=6.0, zIndex=3),
                    children=[
                        OreText(content=title, variant="title", color=palette_color("white"), align=pr.TextAlignment.center),
                        OreText(content=subtitle, variant="body", color=palette_color("secondary_grey"), align=pr.TextAlignment.center),
                    ],
                ),
            ],
        ),
    )


def _fire_hero_play(cb, exp_id, services):
    if not exp_id:
        return
    if callable(cb):
        cb(exp_id)
    else:
        services.navigate("/online-play-warning/third-party/" + exp_id, replace=False)


def _fire_card_click(on_open_pdp, exp, services=None):
    services = resolve_template_services(services)
    exp_id = coerce_utf8_bytes(exp.get("experienceId", ""))
    links_to = exp.get("linksTo") or {}
    layout_id = coerce_utf8_bytes(links_to.get("id", "")) if isinstance(links_to, dict) else ""
    if exp_id and layout_id:
        if callable(on_open_pdp):
            on_open_pdp(exp_id, layout_id)
        else:
            services.navigate("/play/servers/experience/%s/%s" % (exp_id, layout_id), replace=False)


def _build_servers_hero(hero_exp, content_w, on_hero_play, services=None):
    services = resolve_template_services(services)
    fallback_id = ("00000000-0000-4000-8000-000000000001"
                   if services.is_showcase else "")
    exp_id = coerce_utf8_bytes(hero_exp.get("experienceId", fallback_id))
    title_fallback = "SNOWBALL SHOWDOWN" if services.is_showcase else ""
    hero_title = coerce_utf8_bytes((hero_exp.get("title") or {}).get("value", title_fallback))
    hero_motd = coerce_utf8_bytes(((hero_exp.get("listing") or {}).get("motd") or {}).get("value", ""))
    hero_desc = coerce_utf8_bytes((hero_exp.get("description") or {}).get("value", ""))
    return pr.Panel(
        style=pr.Style(width=min(212.0, content_w), marginTop=16.0, flexDirection=pr.FlexDirection.column, gap=4.0, flexShrink=0),
        children=[
            OreText(content=hero_title, variant="header1", color=palette_color("white"), shadow=True, singleLine=True),
            OreText(content=hero_motd, variant="row_title", color=palette_color("white"), shadow=True, singleLine=True),
            OreText(content=hero_desc, variant="row_title", color=palette_color("white"), shadow=True),
            OreButton(
                key="btn_hero_play",
                label="游戏",
                role="primary",
                size="lg",
                disabled=(not exp_id or
                          (not callable(on_hero_play) and
                           not services.handles("oreui.navigation", "navigate"))),
                onClick=partial(_fire_hero_play, on_hero_play, exp_id, services),
                style=pr.Style(width=115.0, height=24.0),
            ),
        ],
    )


def _build_servers_shelf(shelf_fab, exps, content_w, on_open_pdp, services=None):
    services = resolve_template_services(services)
    shelf_fallback = "冬日仙境" if services.is_showcase else ""
    shelf_title = coerce_utf8_bytes((shelf_fab.get("title") or {}).get("value", shelf_fallback))
    pill_w = snap_physical_px(inline_label_width(shelf_title, "shelf_title") + 8.0)
    shelf_header = pr.Panel(
        style=pr.Style(
            width="100%", height=16.0, marginTop=16.0,
            flexDirection=pr.FlexDirection.row, alignItems=pr.AlignItems.center, gap=4.0, flexShrink=0,
        ),
        children=[
            pr.Panel(
                style=pr.Style(width=pill_w, height=16.0, flexShrink=0),
                children=[
                    pr.Image(color=rgba_to_color(_SHELF_PILL_BG), style=pr.Style(position=pr.Position.absolute, left=0, top=0, right=0, bottom=0, zIndex=1)),
                    pr.Panel(
                        style=pr.Style(width="100%", height="100%", paddingHorizontal=4.0, justifyContent=pr.JustifyContent.center, zIndex=2),
                        children=OreText(content=shelf_title, variant="shelf_title", color=palette_color("white"), singleLine=True),
                    ),
                ],
            ),
            pr.Image(color=rgba_to_color(_SHELF_RULE_BG), style=pr.Style(flexGrow=1, flexShrink=1, flexBasis=0, height=2.0)),
        ],
    )
    gap = 8.0
    card_w = (content_w - gap * (max(1, len(exps)) - 1)) / float(max(1, len(exps)))
    cards = []
    for idx, exp in enumerate(exps):
        etitle = coerce_utf8_bytes((exp.get("title") or {}).get("value", ""))
        image_fallback = "id://world-1" if getattr(services, "is_showcase", False) else ""
        eimg = coerce_utf8_bytes(
            (exp.get("featuredDisplayImage") or {}).get("url", image_fallback)
        )
        cards.append(
            MediaTileCard(
                key="srv_card_" + str(idx),
                title=etitle,
                width=card_w,
                src=eimg,
                thumbBottomBorder=True,
                disabled=(not exp.get("experienceId") or
                          not isinstance(exp.get("linksTo"), dict) or
                          not exp.get("linksTo", {}).get("id") or
                          (not callable(on_open_pdp) and
                           not services.handles("oreui.navigation", "navigate"))),
                onClick=partial(_fire_card_click, on_open_pdp, exp, services),
                style=pr.Style(marginLeft=gap if idx > 0 else 0.0),
            )
        )
    cards_row = pr.Panel(
        style=pr.Style(width="100%", marginTop=4.0, flexDirection=pr.FlexDirection.row, alignItems=pr.AlignItems.flex_start, flexShrink=0),
        children=cards,
    )
    return shelf_header, cards_row


def _build_servers_footer(on_add_server, on_saved_servers, servers,
                          services=None, runtime_state=None):
    services = resolve_template_services(services)
    ctx = runtime_state if runtime_state is not None else services.context()
    ctx = ctx or {}
    if ctx.get("supportsManualAddedServers") is False:
        return None
    if servers is None:
        servers = (services.fixture("external_servers_zh", {}) or {}).get("externalServerWorlds") or []
    add_action = on_add_server or partial(
        services.navigate, "/play/servers/add", False
    )
    saved_action = on_saved_servers or partial(
        services.navigate, "/play/servers/saved", False
    )
    plus_icon = pr.Panel(
        style=pr.Style(width=6.0, height=6.0, flexShrink=0),
        children=[
            pr.Image(color=palette_color("text_dark"), style=pr.Style(position=pr.Position.absolute, left=0.0, top=2.5, width=6.0, height=1.0)),
            pr.Image(color=palette_color("text_dark"), style=pr.Style(position=pr.Position.absolute, left=2.5, top=0.0, width=1.0, height=6.0)),
        ],
    )
    btns = [
        OreButton(
            key="btn_add_server",
            label="",
            role="secondary",
            size="md",
            onClick=add_action,
            style=pr.Style(width=120.0, height=24.0),
            children=[
                plus_icon,
                OreText(content="添加服务器", variant="button", color=palette_color("text_dark"), singleLine=True),
            ],
        ),
    ]
    if servers:
        btns.append(
            OreButton(
                key="btn_my_servers",
                label="我的服务器",
                role="secondary",
                size="md",
                onClick=saved_action,
                style=pr.Style(width=90.0, height=24.0),
            )
        )
    return pr.Panel(
        style=pr.Style(
            width="100%", height=24.0, marginTop=24.0,
            flexDirection=pr.FlexDirection.row, alignItems=pr.AlignItems.center,
            justifyContent=pr.JustifyContent.flex_end, gap=4.0, flexShrink=0,
        ),
        children=btns,
    )


@pr.Component
def _LegacyServersView(services=None, runtime_state=None):
    """Official legacy servers list (`mc-servers-tab-v2=false`) calling `loadNetworkWorldDetails(id, 0)`."""
    services = resolve_template_services(services)
    tp = runtime_state if runtime_state is not None else services.context("vanilla.thirdPartyWorldList", {})
    tp = tp or {}
    featured = list(tp.get("featuredExperiences") or ())
    loaded_ref = pr.use_ref(False)
    first_id = coerce_utf8_bytes(featured[0].get("id", "1")) if featured else "1"

    def _on_mount():
        if (not loaded_ref.current) and featured:
            loaded_ref.current = True
            services.call("vanilla.networkWorldDetails", "loadNetworkWorldDetails", first_id, 0)
        return None

    pr.use_effect(_on_mount, (first_id,))

    rows = [
        OreButton(
            key="legacy_srv_%d" % i,
            label=coerce_utf8_bytes(s.get("name", "Server")),
            role="secondary",
            fullWidth=True,
        )
        for i, s in enumerate(featured)
    ]
    return pr.Panel(
        key="legacy_servers_view",
        style=pr.Style(width="100%", flexGrow=1, flexShrink=1, padding=12.0, flexDirection=pr.FlexDirection.column, gap=6.0),
        children=rows or [OreText(content="暂无特色服务器", variant="body", color=palette_color("secondary_grey"))],
    )


@pr.Component
def PlayServersTab(vpW=630.0, onAddServer=None, onSavedServers=None,
                   onPlayServer=None, onOpenExperience=None, servers=None,
                   fabData=None, services=None, runtimeState=None):
    """Official Bedrock 1.26.71 `/play/servers` hero + 4-card featured shelf + status views."""
    services = resolve_template_services(services)
    ctx = runtimeState if runtimeState is not None else services.context()
    ctx = ctx or {}
    if ctx.get("isOnline") is False:
        return _build_servers_status_card("您处于离线状态", "请检查网络连接以浏览精选服务器。")
    if bool(ctx.get("isTrial", False)):
        return _build_servers_status_card("解锁完整体验", "升级至 Minecraft 完整版以加入在线多人服务器。")
    if ctx.get("isLoggedIn") is False:
        return _build_servers_status_card("登录或注册", "登录免费的 Microsoft 账户以加入精选服务器。")
    flighting = ctx.get("flightingToggles") or {}
    if flighting.get("mc-servers-tab-v2") is False:
        return _LegacyServersView(services=services,
                                  runtime_state=ctx.get("vanilla.thirdPartyWorldList"))
    layout_q = ctx.get("vanilla.menus.layoutQuery")
    if isinstance(layout_q, dict) and ("fabIds" in layout_q) and not (layout_q.get("fabIds")):
        return _build_servers_status_card("服务器无法加载", "无法获取精选服务器布局，请稍后再试。")

    hero_exp, shelf_fab, exps = _load_servers_fab(
        services=services, fab_data=fabData,
        shelf_patches=ctx.get("serverShelfPatches"))
    content_w = min(516.0, max(260.0, float(vpW) - 20.0))
    left_pad = max(10.0, (float(vpW) - content_w) * 0.5)
    hero_block = _build_servers_hero(hero_exp, content_w, onPlayServer, services)
    shelf_header, cards_row = _build_servers_shelf(
        shelf_fab, exps, content_w, onOpenExperience, services
    )
    footer_actions = _build_servers_footer(onAddServer, onSavedServers, servers,
                                           services=services, runtime_state=ctx)
    inner = pr.Panel(
        style=pr.Style(width=content_w, marginLeft=left_pad, paddingBottom=12.0, flexDirection=pr.FlexDirection.column, flexShrink=0),
        children=[hero_block, shelf_header, cards_row, footer_actions],
    )
    return OreScrollView(
        key="play_servers_sv",
        alwaysShowScrollbar=False,
        contentStyle=pr.Style(width="100%", flexDirection=pr.FlexDirection.column),
        style=pr.Style(width="100%", flexGrow=1, flexShrink=1, flexBasis=0),
        children=inner,
    )


def _form_bevel_row(children, height=50.0, pad_x=12.0, pad_y=6.0, inset_bg=0.0, right_edge_shade=False):
    bg_style = pr.Style(position=pr.Position.absolute, left=0, top=inset_bg, right=0, bottom=inset_bg, zIndex=1)
    layers = [
        pr.Image(color=palette_color("bg_surface"), style=bg_style),
        pr.Image(color=rgba_to_color(_BEVEL_TOP), style=pr.Style(position=pr.Position.absolute, left=0, top=0, right=0, height=1.0, zIndex=2)),
        pr.Image(color=rgba_to_color(_BEVEL_BOT), style=pr.Style(position=pr.Position.absolute, left=0, bottom=0, right=0, height=1.0, zIndex=2)),
    ]
    if right_edge_shade:
        layers.append(
            pr.Image(
                color=rgba_to_color((30.0 / 255.0, 30.0 / 255.0, 31.0 / 255.0, 0.28)),
                style=pr.Style(position=pr.Position.absolute, right=0, top=1.0, bottom=1.0, width=0.5, zIndex=2),
            )
        )
    layers.append(
        pr.Panel(
            style=pr.Style(width="100%", height="100%", paddingHorizontal=pad_x, paddingVertical=pad_y, flexDirection=pr.FlexDirection.column, justifyContent=pr.JustifyContent.flex_start, zIndex=3),
            children=children,
        )
    )
    return pr.Panel(style=pr.Style(width="100%", height=height, flexShrink=0), children=layers)


def preview_add_server(payload, services=None):
    services = resolve_template_services(services)
    facet, method = "vanilla.externalServerWorldList", "addExternalServerWorld"
    if not services.handles(facet, method):
        return False
    result = services.call(facet, method, payload["name"], payload["address"], payload["port"])
    if result is False:
        return False
    if not services.is_showcase:
        return result
    fixture = services.fixture("external_servers_zh", {}) or {}
    return fixture.get("addedServerId")


@pr.Component
def AddServerFormTemplate(onBack=None, onAdd=None, onAddAndPlay=None,
                          draft=None, services=None, runtimeState=None, **options):
    """Official Bedrock 1.26.71 `/play/servers/add` centered Add External Server screen."""
    services = resolve_template_services(services)
    can_add_through_service = services.handles(
        "vanilla.externalServerWorldList", "addExternalServerWorld"
    )
    if draft is None:
        draft = runtimeState if runtimeState is not None else services.context(
            "vanilla.menus.externalServerForm", {}
        )
    draft = draft or {}
    init_name = coerce_utf8_bytes(draft.get("name", ""))
    init_addr = coerce_utf8_bytes(draft.get("address", ""))
    init_port = coerce_utf8_bytes(str(draft.get("port", "19132")))

    name_val, set_name = pr.use_state(init_name)
    addr_val, set_addr = pr.use_state(init_addr)
    port_val, set_port = pr.use_state(init_port)
    discard_open, set_discard_open = pr.use_state(False)

    is_dirty = bool(name_val or addr_val or (port_val != "19132"))

    def _sync_route():
        services.navigate("/play/servers/add", replace=True)
        return None

    pr.use_effect(_sync_route, ())

    def _leave_cleanly():
        set_discard_open(False)
        if callable(onBack):
            onBack()

    def _back():
        if discard_open:
            set_discard_open(False)
            return
        if is_dirty:
            set_discard_open(True)
            return
        _leave_cleanly()

    use_navigation_stack(_back)

    def _on_port_blur(val):
        set_port(clamp_server_port(val))

    def _submit(and_play):
        n_str = coerce_utf8_bytes(name_val)
        a_str = coerce_utf8_bytes(addr_val)
        clamped_p = int(clamp_server_port(port_val))
        payload = {"name": n_str, "address": a_str, "port": clamped_p, "addedServerId": None}
        cb = onAddAndPlay if and_play else onAdd
        if callable(cb):
            return cb(payload)
        if can_add_through_service:
            added_id = preview_add_server(payload, services=services)
            if added_id is False:
                return
            if and_play and added_id and services.handles(
                    "vanilla.networkWorldJoiner", "joinExternalServer"):
                joined = services.call("vanilla.networkWorldJoiner",
                                       "joinExternalServer", added_id)
                if joined is not False:
                    services.notify("正在加入服务器: " + (n_str or a_str or "新服务器"))
                return
            services.notify("已添加服务器: " + (n_str or a_str or "新服务器"))

    card_inner = [
        _form_bevel_row(
            OreTextField(label="服务器名称", value=name_val, placeholder="示例服务器名称", onChange=set_name),
            height=50.0, pad_x=12.0, pad_y=6.0,
        ),
        _form_bevel_row(
            OreTextField(label="服务器地址", value=addr_val, placeholder="IP (1.0.0.1) 或 URL (www.exmare.com)", onChange=set_addr),
            height=50.0, pad_x=12.0, pad_y=6.0,
        ),
        _form_bevel_row(
            OreTextField(label="端口", value=port_val, placeholder="19132", maxLength=5, onChange=set_port, onBlur=_on_port_blur),
            height=50.0, pad_x=12.0, pad_y=6.0,
        ),
        _form_bevel_row(
            pr.Panel(
                style=pr.Style(width="100%", height=24.0, flexDirection=pr.FlexDirection.row, gap=4.0, alignItems=pr.AlignItems.center),
                children=[
            OreButton(label="添加服务器", role="secondary", disabled=not (can_add_through_service or callable(onAdd)),
                              onClick=partial(_submit, False), style=pr.Style(flexGrow=1, flexShrink=0, flexBasis=0, height=24.0)),
            OreButton(label="添加并开始", role="primary", disabled=not (can_add_through_service or callable(onAddAndPlay)),
                              onClick=partial(_submit, True), style=pr.Style(flexGrow=1, flexShrink=0, flexBasis=0, height=24.0)),
                ],
            ),
            height=42.0, pad_x=8.0, pad_y=9.0, inset_bg=0.5, right_edge_shade=True,
        ),
    ]

    card = pr.Panel(
        style=pr.Style(width=508.0, maxWidth="94%", marginTop=4.0, flexShrink=0),
        children=[
            pr.Panel(style=pr.Style(width="100%", padding=1.0, flexDirection=pr.FlexDirection.column, zIndex=1), children=card_inner),
            pr.Image(color=palette_color("border_dark"), style=pr.Style(position=pr.Position.absolute, left=0, top=0, right=0, height=1.0, zIndex=2)),
            pr.Image(color=palette_color("border_dark"), style=pr.Style(position=pr.Position.absolute, left=0, bottom=0, right=0, height=1.0, zIndex=2)),
            pr.Image(color=palette_color("border_dark"), style=pr.Style(position=pr.Position.absolute, left=0, top=0, bottom=0, width=1.0, zIndex=2)),
            pr.Image(color=palette_color("border_dark"), style=pr.Style(position=pr.Position.absolute, right=0, top=0, bottom=0, width=1.0, zIndex=2)),
        ],
    )

    discard_modal = OreModal(
        open=True,
        title="你确定吗？",
        width=244.0,
        onClose=partial(set_discard_open, False),
        horizontalFooter=False,
        footer=[
            OreButton(label="呆在这里", role="primary", fullWidth=True, onClick=partial(set_discard_open, False)),
            OreButton(label="返回而不保存", role="secondary", fullWidth=True, onClick=_leave_cleanly),
        ],
        children=OreText(content="你尚未保存此服务器的更改，确定要放弃更改吗？", variant="body", color=palette_color("white")),
    ) if discard_open else None

    vp = use_viewport()
    bg_tex = options.get("backdropTexture", "hbui/background-main")
    return pr.Panel(
        style=pr.Style(width="100%", height="100%"),
        children=_split_background(bg_tex, vp) + [
            pr.Panel(
                style=pr.Style(position=pr.Position.absolute, left=0, top=0, right=0, bottom=0, flexDirection=pr.FlexDirection.column, zIndex=4),
                children=[
                    OreNavigationBar(title="添加新服务器", showBack=True, onBack=_back),
                    pr.Panel(
                        style=pr.Style(width="100%", flexGrow=1, flexShrink=1, flexBasis=0),
                        children=[
                            OreScrollView(
                                key="add_srv_sv",
                                alwaysShowScrollbar=False,
                                contentStyle=pr.Style(width="100%", alignItems=pr.AlignItems.center, paddingBottom=12.0),
                                style=pr.Style(width="100%", height="100%"),
                                children=card,
                            ),
                            pr.Image(
                                color=palette_color("black", 77.0 / 255.0),
                                style=pr.Style(position=pr.Position.absolute, left=0, right=0, top=0, height=1.0, zIndex=LAYERS["top_shadow"]),
                            ),
                        ],
                    ),
                ],
            ),
            discard_modal,
            OreSnackbarHost(),
            OreToastHost(),
        ],
    )
