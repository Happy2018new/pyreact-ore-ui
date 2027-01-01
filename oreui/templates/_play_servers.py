# -*- coding: utf-8 -*-
# pylint: disable=unexpected-keyword-arg,E1123
"""Official Bedrock 1.26.71 Play Servers (`/play/servers`) & Add Server (`/play/servers/add`, Python 2.7)."""

from functools import partial

from ..components import (
    MediaTileCard,
    OreButton,
    OreIcon,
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
    queue_snackbar,
    rgba_to_color,
    snap_physical_px,
    use_navigation_stack,
    use_viewport,
)
from ..core._page_cache import coerce_utf8_bytes
from ..tokens.harness_fixtures import get_fixture
from ..tokens.spacing import LAYERS

pr = get_pyreact()

_BEVEL_TOP = (1.0, 1.0, 1.0, 0.10)
_BEVEL_BOT = (0.0, 0.0, 0.0, 0.30)
_SHELF_PILL_BG = (0.0, 0.0, 0.0, 0.50)
_SHELF_RULE_BG = (1.0, 1.0, 1.0, 0.30)


def _load_servers_fab():
    fab = get_fixture("play_servers_fab_zh") or {}
    hero_exp = ((fab.get("hero") or {}).get("fab") or {}).get("experience") or {}
    shelf_fab = (fab.get("shelf") or {}).get("fab") or {}
    experiences = ((shelf_fab.get("pagedExperiences") or {}).get("experiences")) or ()
    return hero_exp, shelf_fab, list(experiences)


def _fire_server_play(cb, title):
    if callable(cb):
        cb(title)
    else:
        queue_snackbar("正在连接服务器: %s" % title)


def _build_servers_hero(hero_exp, content_w, on_play_server):
    hero_title = coerce_utf8_bytes((hero_exp.get("title") or {}).get("value", "SNOWBALL SHOWDOWN"))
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
                onClick=partial(_fire_server_play, on_play_server, hero_title),
                style=pr.Style(width=115.0, height=24.0),
            ),
        ],
    )


def _build_servers_shelf(shelf_fab, exps, content_w, on_play_server):
    shelf_title = coerce_utf8_bytes((shelf_fab.get("title") or {}).get("value", "冬日仙境"))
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
        eimg = coerce_utf8_bytes((exp.get("featuredDisplayImage") or {}).get("url", "id://world-1"))
        cards.append(
            MediaTileCard(
                key="srv_card_" + str(idx),
                title=etitle,
                width=card_w,
                src=eimg,
                thumbBottomBorder=True,
                onClick=partial(_fire_server_play, on_play_server, etitle),
                style=pr.Style(marginLeft=gap if idx > 0 else 0.0),
            )
        )
    cards_row = pr.Panel(
        style=pr.Style(width="100%", marginTop=4.0, flexDirection=pr.FlexDirection.row, alignItems=pr.AlignItems.flex_start, flexShrink=0),
        children=cards,
    )
    return shelf_header, cards_row


def _build_servers_footer(on_add_server, on_saved_servers):
    plus_icon = pr.Panel(
        style=pr.Style(width=6.0, height=6.0, flexShrink=0),
        children=[
            pr.Image(color=palette_color("text_dark"), style=pr.Style(position=pr.Position.absolute, left=0.0, top=2.5, width=6.0, height=1.0)),
            pr.Image(color=palette_color("text_dark"), style=pr.Style(position=pr.Position.absolute, left=2.5, top=0.0, width=1.0, height=6.0)),
        ],
    )
    add_btn = OreButton(
        key="btn_add_server",
        label="",
        role="secondary",
        size="md",
        onClick=on_add_server or partial(queue_snackbar, "打开添加新服务器"),
        style=pr.Style(width=120.0, height=24.0),
        children=[
            plus_icon,
            OreText(content="添加服务器", variant="button", color=palette_color("text_dark"), singleLine=True),
        ],
    )
    saved_btn = OreButton(
        key="btn_my_servers",
        label="我的服务器",
        role="secondary",
        size="md",
        onClick=on_saved_servers or partial(queue_snackbar, "我的服务器列表"),
        style=pr.Style(width=90.0, height=24.0),
    )
    return pr.Panel(
        style=pr.Style(
            width="100%", height=24.0, marginTop=24.0,
            flexDirection=pr.FlexDirection.row, alignItems=pr.AlignItems.center,
            justifyContent=pr.JustifyContent.flex_end, gap=4.0, flexShrink=0,
        ),
        children=[add_btn, saved_btn],
    )


@pr.Component
def PlayServersTab(vpW=630.0, onAddServer=None, onSavedServers=None, onPlayServer=None):
    """Official Bedrock 1.26.71 `/play/servers` hero + 4-card featured shelf + actions."""
    hero_exp, shelf_fab, exps = _load_servers_fab()
    content_w = min(516.0, max(260.0, float(vpW) - 20.0))
    left_pad = max(10.0, (float(vpW) - content_w) * 0.5)
    hero_block = _build_servers_hero(hero_exp, content_w, onPlayServer)
    shelf_header, cards_row = _build_servers_shelf(shelf_fab, exps, content_w, onPlayServer)
    footer_actions = _build_servers_footer(onAddServer, onSavedServers)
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
    return pr.Panel(
        style=pr.Style(width="100%", height=height, flexShrink=0),
        children=layers,
    )


@pr.Component
def AddServerFormTemplate(onBack=None, onAdd=None, onAddAndPlay=None, **options):
    """Official Bedrock 1.26.71 `/play/servers/add` centered Add External Server screen."""
    name_val, set_name = pr.use_state("")
    addr_val, set_addr = pr.use_state("")
    port_val, set_port = pr.use_state("19132")

    def _back():
        if callable(onBack):
            onBack()

    use_navigation_stack(_back)

    def _submit(and_play):
        payload = {"name": name_val, "address": addr_val, "port": port_val}
        cb = onAddAndPlay if and_play else onAdd
        if callable(cb):
            cb(payload)
        else:
            queue_snackbar(("正在添加并加入服务器: %s" if and_play else "已添加服务器: %s") % (name_val or addr_val or "新服务器"))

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
            OreTextField(label="端口", value=port_val, placeholder="19132", maxLength=5, onChange=set_port),
            height=50.0, pad_x=12.0, pad_y=6.0,
        ),
        _form_bevel_row(
            pr.Panel(
                style=pr.Style(width="100%", height=24.0, flexDirection=pr.FlexDirection.row, gap=4.0, alignItems=pr.AlignItems.center),
                children=[
                    OreButton(label="添加服务器", role="secondary", size="md", onClick=partial(_submit, False), style=pr.Style(flexGrow=1, flexShrink=0, flexBasis=0, height=24.0)),
                    OreButton(label="添加并开始", role="primary", size="md", onClick=partial(_submit, True), style=pr.Style(flexGrow=1, flexShrink=0, flexBasis=0, height=24.0)),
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
            OreSnackbarHost(),
            OreToastHost(),
        ],
    )
