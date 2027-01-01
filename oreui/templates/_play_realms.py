# -*- coding: utf-8 -*-
# pylint: disable=unexpected-keyword-arg,E1123
"""Official Bedrock 1.26.71 Play Realms Tab (`/play/realms`, Python 2.7)."""

from functools import partial

from ..components import (
    OreButton,
    OreIcon,
    OreImage,
    OreModal,
    OreScrollView,
    OreTag,
    OreText,
    RealmListItem,
)
from ..components.button import inline_label_width
from ..core import (
    OreAssetImage,
    get_gui_scale,
    get_pyreact,
    palette_color,
    queue_snackbar,
    rgba_to_color,
    skin_image,
    snap_physical_px,
)
from ..core._page_cache import coerce_utf8_bytes
from ..tokens.harness_fixtures import get_fixture

pr = get_pyreact()

_GAME_MODES = {0: "生存", 1: "创造", 2: "冒险"}
_REALMS_PURPLE = (115.0 / 255.0, 69.0 / 255.0, 229.0 / 255.0, 1.0)
_DARK_BADGE_BG = (72.0 / 255.0, 73.0 / 255.0, 74.0 / 255.0, 1.0)
_TEXT_DIMMER = (208.0 / 255.0, 209.0 / 255.0, 212.0 / 255.0, 1.0)
_BEVEL_TOP = (1.0, 1.0, 1.0, 0.10)
_BEVEL_BOT = (0.0, 0.0, 0.0, 0.30)
_DIV_BOT = (0.0, 0.0, 0.0, 0.40)

_XUID_TO_NAME = {
    "2535412345678901": "SteveBuilder",
    "2535498765432100": "AlexCrafter",
    "2535498765432101": "NoorArchitect",
    "2535498765432102": "KaiExplorer",
}


def _load_realms():
    data = get_fixture("realms_list_zh") or {}
    out = []
    for idx, entry in enumerate(data.get("realms") or ()):
        w = entry.get("world") or {}
        is_owner = bool(entry.get("isOwner", False))
        online_raw = list(w.get("onlinePlayers") or ())
        # Official vanillaRealmsPlayerListQuery.onlinePlayerProfiles renders SteveBuilder & AlexCrafter
        avatars = ["SteveBuilder", "AlexCrafter"][:max(1, min(2, len(online_raw)))]
        out.append({
            "id": coerce_utf8_bytes(w.get("id", "realm-" + str(idx + 1))),
            "isOwner": is_owner,
            "unreadCount": int(entry.get("unreadStoryCount", 0)),
            "name": coerce_utf8_bytes(w.get("realmName", w.get("name", ""))),
            "slotName": coerce_utf8_bytes(w.get("slotName", "")),
            "description": coerce_utf8_bytes(w.get("description", "")),
            "ownerName": coerce_utf8_bytes(w.get("ownerName", "SteveBuilder")),
            "gameMode": _GAME_MODES.get(int(w.get("gameMode", 0)), "生存"),
            "onlineCount": max(0, len(online_raw) - 1),
            "maxPlayers": int(w.get("maxPlayers", 10)),
            "avatars": avatars,
            "lastPlayedText": "5 分钟前" if is_owner else "30 分钟前",
        })
    return out


def _count_badge(count):
    return pr.Panel(
        style=pr.Style(
            position=pr.Position.absolute, right=-3.0, top=5.5,
            width=10.0, height=11.0,
            alignItems=pr.AlignItems.center, justifyContent=pr.JustifyContent.center,
            zIndex=6,
        ),
        children=[
            pr.Image(color=palette_color("border_dark"), style=pr.Style(position=pr.Position.absolute, left=0, top=0, right=0, bottom=0, zIndex=1)),
            pr.Image(color=rgba_to_color(_DARK_BADGE_BG), style=pr.Style(position=pr.Position.absolute, left=0, top=0, right=0, bottom=1.0, zIndex=2)),
            OreText(content=str(count), variant="button", color=palette_color("white"), singleLine=True, style=pr.Style(zIndex=3)),
        ],
    )


def _section_header(title):
    return pr.Panel(
        style=pr.Style(width="100%", flexDirection=pr.FlexDirection.column, flexShrink=0),
        children=[
            pr.Panel(
                style=pr.Style(width="100%", height=23.0, paddingHorizontal=8.0, paddingBottom=4.0, justifyContent=pr.JustifyContent.flex_end),
                children=OreText(content=title, variant="body", color=palette_color("white"), singleLine=True),
            ),
            pr.Panel(
                style=pr.Style(width="100%", height=2.0, flexShrink=0),
                children=[
                    pr.Image(color=rgba_to_color(_BEVEL_TOP), style=pr.Style(position=pr.Position.absolute, left=0, top=0, right=0, height=1.0)),
                    pr.Image(color=rgba_to_color(_DIV_BOT), style=pr.Style(position=pr.Position.absolute, left=0, bottom=0, right=0, height=1.0)),
                ],
            ),
        ],
    )


def _crisp_plus_6x6(color):
    return pr.Panel(
        style=pr.Style(width=6.0, height=6.0, flexShrink=0),
        children=[
            pr.Image(color=color, style=pr.Style(position=pr.Position.absolute, left=0.0, top=2.5, width=6.0, height=1.0)),
            pr.Image(color=color, style=pr.Style(position=pr.Position.absolute, left=2.5, top=0.0, width=1.0, height=6.0)),
        ],
    )


def _build_left_rail(realms, selected_id, on_select, on_invites, on_add_join, left_w):
    owned = [r for r in realms if r["isOwner"]]
    joined = [r for r in realms if not r["isOwner"]]
    row_w = max(80.0, float(left_w) - 10.0)

    invite_btn = pr.Panel(
        style=pr.Style(width="100%", paddingHorizontal=8.0, marginTop=8.0, flexShrink=0),
        children=OreButton(
            key="btn_realm_invites",
            label="",
            role="secondary",
            size="md",
            fullWidth=True,
            onClick=on_invites or partial(queue_snackbar, "查看 1 条 Realm 邀请"),
            style=pr.Style(height=24.0),
            children=[
                OreText(content="邀请", variant="button", color=palette_color("text_dark"), align=pr.TextAlignment.center, singleLine=True),
                _count_badge(1),
            ],
        ),
    )

    items = [invite_btn]
    if owned:
        items.append(_section_header("你的 Realms (%d)" % len(owned)))
        for r in owned:
            items.append(
                RealmListItem(
                    key="rl_" + r["id"],
                    title=r["name"],
                    ownerName=r["ownerName"],
                    avatarSrc="profile-img://" + r["ownerName"],
                    fallbackAvatar="steve",
                    selected=(r["id"] == selected_id),
                    hasUnread=(r["unreadCount"] > 0),
                    onClick=partial(on_select, r["id"]),
                    style=pr.Style(width=row_w),
                )
            )
    if joined:
        items.append(pr.Panel(style=pr.Style(height=4.0, flexShrink=0)))
        items.append(_section_header("已加入 Realms (%d)" % len(joined)))
        for r in joined:
            items.append(
                RealmListItem(
                    key="rl_" + r["id"],
                    title=r["name"],
                    ownerName=r["ownerName"],
                    avatarSrc="profile-img://" + r["ownerName"],
                    fallbackAvatar="alex",
                    selected=(r["id"] == selected_id),
                    hasUnread=(r["unreadCount"] > 0),
                    onClick=partial(on_select, r["id"]),
                    style=pr.Style(width=row_w),
                )
            )

    add_btn = pr.Panel(
        style=pr.Style(width="100%", paddingHorizontal=8.0, marginTop=4.0, marginBottom=8.0, flexShrink=0),
        children=OreButton(
            key="btn_realm_add_join",
            label="",
            role="secondary",
            size="md",
            fullWidth=True,
            onClick=on_add_join or partial(queue_snackbar, "打开添加/加入 Realm"),
            style=pr.Style(height=24.0),
            children=[
                _crisp_plus_6x6(palette_color("text_dark")),
                OreText(content="添加/加入 Realm", variant="button", color=palette_color("text_dark"), singleLine=True),
            ],
        ),
    )
    items.append(add_btn)

    return pr.Panel(
        style=pr.Style(width=left_w, flexDirection=pr.FlexDirection.column, flexShrink=0),
        children=[
            skin_image("realm_panel_alpha60", style=pr.Style(position=pr.Position.absolute, left=0, top=0, right=0, bottom=0, zIndex=1)),
            pr.Panel(style=pr.Style(width="100%", padding=1.0, flexDirection=pr.FlexDirection.column, zIndex=2), children=items),
        ],
    )


def _mini_online_avatar(name):
    return pr.Panel(
        style=pr.Style(width=16.0, height=16.0, flexShrink=0),
        children=[
            pr.Image(color=palette_color("border_dark"), style=pr.Style(position=pr.Position.absolute, left=0, top=0, right=0, bottom=0, zIndex=1)),
            pr.Panel(
                style=pr.Style(position=pr.Position.absolute, left=1.0, top=1.0, width=14.0, height=14.0, zIndex=2),
                children=OreAssetImage(src="profile-img://" + name, width=14.0, height=14.0, fit="cover", smooth=True),
            ),
            OreImage(textureId="hbui/online-badge_12x16", style=pr.Style(position=pr.Position.absolute, left=10.0, top=0.0, width=6.0, height=8.0, zIndex=5)),
        ],
    )


def _build_detail_hero(realm, inner_w):
    hero_h = snap_physical_px(inner_w * 0.30)
    status_label = "在线" if realm["isOwner"] else ("%s 的 Realm" % realm["ownerName"])
    count_label = "%d/%d" % (realm["onlineCount"], realm["maxPlayers"])
    avatars = [_mini_online_avatar(nm) for nm in realm["avatars"]]

    overlay_bar = pr.Panel(
        style=pr.Style(
            position=pr.Position.absolute, left=0.0, right=0.0, bottom=0.0, height=30.0,
            zIndex=2,
        ),
        children=[
            pr.Image(color=rgba_to_color((0.0, 0.0, 0.0, 0.70)), style=pr.Style(position=pr.Position.absolute, left=0, top=0, right=0, bottom=0, zIndex=1)),
            pr.Image(color=palette_color("border_dark"), style=pr.Style(position=pr.Position.absolute, left=0, top=0, right=0, height=1.0, zIndex=2)),
            pr.Image(color=palette_color("border_dark"), style=pr.Style(position=pr.Position.absolute, left=0, bottom=0, right=0, height=1.0, zIndex=2)),
            pr.Panel(
                style=pr.Style(
                    width="100%", height="100%", paddingHorizontal=12.0,
                    flexDirection=pr.FlexDirection.row, alignItems=pr.AlignItems.center,
                    justifyContent=pr.JustifyContent.space_between, zIndex=3,
                ),
                children=[
                    pr.Panel(
                        style=pr.Style(flexDirection=pr.FlexDirection.row, alignItems=pr.AlignItems.center, gap=6.0),
                        children=[
                            OreText(content=status_label, variant="row_title", color=palette_color("white"), singleLine=True),
                            OreImage(textureId="hbui/player-online-icon-dimmer", style=pr.Style(width=12.0, height=12.0, marginLeft=1.0, marginRight=1.0, flexShrink=0)),
                            OreText(content=count_label, variant="row_title", color=rgba_to_color(_TEXT_DIMMER), singleLine=True),
                        ],
                    ),
                    pr.Panel(
                        style=pr.Style(flexDirection=pr.FlexDirection.row, alignItems=pr.AlignItems.center, gap=2.0),
                        children=avatars,
                    ),
                ],
            ),
        ],
    )

    return pr.Panel(
        style=pr.Style(width="100%", height=hero_h, flexShrink=0),
        children=[
            OreAssetImage(src="hbui/realms_default_thumbnail_3840", width=inner_w, height=hero_h, fit="cover", smooth=True, style=pr.Style(position=pr.Position.absolute, left=0, top=0, zIndex=1)),
            overlay_bar,
        ],
    )


def _bevel_card(children, height=None):
    return pr.Panel(
        style=pr.Style(width="100%", height=height, flexShrink=0),
        children=[
            pr.Image(color=palette_color("bg_surface"), style=pr.Style(position=pr.Position.absolute, left=0, top=0, right=0, bottom=0, zIndex=1)),
            pr.Image(color=rgba_to_color(_BEVEL_TOP), style=pr.Style(position=pr.Position.absolute, left=0, top=0, right=0, height=1.0, zIndex=2)),
            pr.Image(color=rgba_to_color(_BEVEL_BOT), style=pr.Style(position=pr.Position.absolute, left=0, bottom=0, right=0, height=1.0, zIndex=2)),
            pr.Panel(
                style=pr.Style(width="100%", paddingHorizontal=12.0, paddingVertical=6.0, flexDirection=pr.FlexDirection.column, zIndex=3),
                children=children,
            ),
        ],
    )


def _build_detail_actions(realm, detail_inner_w, on_hub, on_play):
    role_tag = "您的 Realm" if realm["isOwner"] else "已加入 Realm"
    avail_w = float(detail_inner_w) - 24.0
    hub_w = snap_physical_px((avail_w - 4.0) * 0.5 - 1e-4)
    play_w = max(48.0, avail_w - 4.0 - hub_w)
    half_px = 0.5 / get_gui_scale()
    hub_btn = pr.Panel(
        style=pr.Style(width=hub_w, height=24.0, flexShrink=0),
        children=[
            OreButton(
                key="btn_realm_hub",
                label="",
                role="secondary",
                size="md",
                fullWidth=True,
                onClick=on_hub or partial(queue_snackbar, "打开 Realm Hub"),
                style=pr.Style(height=24.0, gap=2.0),
                children=[
                    OreIcon(name="RealmsStoriesUnread", size=12.0, color=palette_color("text_dark"), style=pr.Style(left=half_px)),
                    OreText(
                        content="Realm Hub", variant="button", color=palette_color("text_dark"),
                        singleLine=True, style=pr.Style(width=inline_label_width("Realm Hub", "button")),
                    ),
                    _count_badge(realm["unreadCount"]) if realm["unreadCount"] > 0 else None,
                ],
            ),
        ],
    )
    play_btn = OreButton(
        key="btn_realm_play",
        label="游戏",
        role="realms",
        size="lg",
        shadow=True,
        onClick=on_play or partial(queue_snackbar, "正在加入 Realm: " + realm["name"]),
        style=pr.Style(width=play_w, height=24.0),
    )

    return _bevel_card(
        [
            OreText(content=realm["slotName"], variant="row_title", color=palette_color("white"), singleLine=True),
            pr.Panel(
                style=pr.Style(flexDirection=pr.FlexDirection.row, alignItems=pr.AlignItems.center, gap=2.0, marginTop=4.0),
                children=[
                    OreTag(text=realm["gameMode"], role="neutral100", compact=True, style=pr.Style(width=20.0)),
                    OreTag(text=role_tag, role="realmsTint", compact=True, style=pr.Style(width=46.0 if realm["isOwner"] else 54.0)),
                ],
            ),
            pr.Panel(
                style=pr.Style(width="100%", height=24.0, marginTop=6.0, flexDirection=pr.FlexDirection.row, gap=4.0),
                children=[hub_btn, play_btn],
            ),
        ],
        height=66.0,
    )


def _about_row(text, color, margin_top=0.0):
    return pr.Panel(
        style=pr.Style(width="100%", height=24.0, marginTop=margin_top, flexShrink=0),
        children=[
            pr.Image(color=palette_color("border_dark"), style=pr.Style(position=pr.Position.absolute, left=0, top=0, right=0, bottom=0, zIndex=1)),
            pr.Image(color=palette_color("bg_dark"), style=pr.Style(position=pr.Position.absolute, left=1, top=1, right=1, bottom=1, zIndex=2)),
            pr.Panel(
                style=pr.Style(width="100%", height="100%", paddingHorizontal=9.0, justifyContent=pr.JustifyContent.center, zIndex=3),
                children=OreText(content=text, variant="body", color=color, singleLine=True),
            ),
        ],
    )


def _build_detail_about(realm, on_learn_more):
    folder_hdr = pr.Panel(
        style=pr.Style(width="100%", height=14.0, flexDirection=pr.FlexDirection.row, alignItems=pr.AlignItems.flex_end, flexShrink=0),
        children=[
            pr.Panel(
                style=pr.Style(height=14.0, flexShrink=0),
                children=[
                    pr.Image(color=palette_color("border_dark"), style=pr.Style(position=pr.Position.absolute, left=0, top=0, right=0, bottom=0, zIndex=1)),
                    pr.Image(color=rgba_to_color(_REALMS_PURPLE), style=pr.Style(position=pr.Position.absolute, left=1, top=1, right=1, bottom=0, zIndex=2)),
                    pr.Panel(
                        style=pr.Style(height="100%", paddingTop=1.0, paddingLeft=5.0, paddingRight=4.5, justifyContent=pr.JustifyContent.center, zIndex=3),
                        children=OreText(content="关于此 Realm", variant="body", color=palette_color("white"), singleLine=True),
                    ),
                ],
            ),
            pr.Panel(
                style=pr.Style(flexGrow=1, flexShrink=1, flexBasis=0, height=4.0, marginLeft=-1.0),
                children=[
                    pr.Image(color=palette_color("border_dark"), style=pr.Style(position=pr.Position.absolute, left=0, top=0, right=0, bottom=0, zIndex=1)),
                    pr.Image(color=rgba_to_color(_REALMS_PURPLE), style=pr.Style(position=pr.Position.absolute, left=0, top=1, right=1, bottom=0, zIndex=2)),
                ],
            ),
        ],
    )

    learn_more = None
    if realm["isOwner"]:
        half_px = 0.5 / get_gui_scale()
        learn_more = pr.Panel(
            style=pr.Style(width="100%", marginTop=5.0, flexShrink=0),
            children=OreButton(
                key="btn_realm_learn_more",
                label="",
                role="secondary",
                size="md",
                fullWidth=True,
                onClick=on_learn_more or partial(queue_snackbar, "了解更多 Realms Plus 权益"),
                style=pr.Style(height=24.0),
                children=[
                    OreImage(textureId="hbui/icon-info-black", style=pr.Style(width=12.0, height=12.0, left=half_px, flexShrink=0)),
                    OreText(
                        content="了解更多", variant="button", color=palette_color("text_dark"),
                        singleLine=True, style=pr.Style(width=inline_label_width("了解更多", "button")),
                    ),
                ],
            ),
        )

    return _bevel_card(
        [
            folder_hdr,
            _about_row(realm["description"], palette_color("white"), margin_top=0.0),
            _about_row("上次游戏时间：" + realm["lastPlayedText"], rgba_to_color(_TEXT_DIMMER), margin_top=-1.0),
            learn_more,
        ],
        height=102.0 if realm["isOwner"] else 72.0,
    )


@pr.Component
def PlayRealmsTab(vpW=630.0, initialRealmId=None, **options):
    """Official Bedrock 1.26.71 `/play/realms` two-column Realms detail view."""
    realms = pr.use_memo(_load_realms, ())
    default_id = initialRealmId or (realms[0]["id"] if realms else "realm-1")
    selected_id, set_selected_id = pr.use_state(default_id)
    add_modal_open, set_add_modal_open = pr.use_state(False)
    selected = next((r for r in realms if r["id"] == selected_id), None) or (realms[0] if realms else None)

    content_w = min(610.0, max(300.0, float(vpW) - 20.0))
    raw_left_w = (content_w - 12.0) / 3.0
    side_pad = max(10.0, (float(vpW) - content_w) * 0.5)
    left_end = snap_physical_px(side_pad + raw_left_w)
    left_w = max(100.0, left_end - side_pad)
    right_start = snap_physical_px(side_pad + raw_left_w + 4.0)
    right_end = snap_physical_px(side_pad + raw_left_w + 4.0 + raw_left_w * 2.0 + 4.0)
    right_w = max(120.0, right_end - right_start)
    col_gap = max(2.0, right_start - left_end)

    on_add_join = options.get("onAddJoin") or partial(set_add_modal_open, True)
    left_rail = _build_left_rail(
        realms, selected_id, set_selected_id,
        options.get("onInvites"), on_add_join, left_w,
    )

    detail_card = None
    if selected is not None:
        detail_inner_w = max(120.0, right_w - 2.0)
        detail_card = pr.Panel(
            style=pr.Style(width=right_w, flexDirection=pr.FlexDirection.column, flexShrink=0),
            children=[
                pr.Image(color=palette_color("border_dark"), style=pr.Style(position=pr.Position.absolute, left=0, top=0, right=0, bottom=0, zIndex=1)),
                pr.Panel(
                    style=pr.Style(width="100%", padding=1.0, flexDirection=pr.FlexDirection.column, zIndex=2),
                    children=[
                        _build_detail_hero(selected, detail_inner_w),
                        _build_detail_actions(selected, detail_inner_w, options.get("onRealmHub"), options.get("onPlayRealm")),
                        _build_detail_about(selected, options.get("onLearnMore")),
                    ],
                ),
            ],
        )

    def _pick_add_option(msg):
        set_add_modal_open(False)
        queue_snackbar(msg)

    add_modal = OreModal(
        open=add_modal_open,
        title="选项",
        width=220.0,
        onClose=partial(set_add_modal_open, False),
        children=pr.Panel(
            style=pr.Style(width="100%", flexDirection=pr.FlexDirection.column, gap=6.0),
            children=[
                OreButton(label="添加一项 Realms 订阅服务", role="secondary", size="md", fullWidth=True, onClick=partial(_pick_add_option, "打开 Realms 订阅服务")),
                OreButton(label="加入现有的 Realm", role="secondary", size="md", fullWidth=True, onClick=partial(_pick_add_option, "请输入 Realm 邀请码")),
            ],
        ),
    ) if add_modal_open else None

    return pr.Panel(
        style=pr.Style(
            width="100%", flexGrow=1, flexShrink=1, flexBasis=0,
            paddingHorizontal=side_pad, paddingTop=4.0,
            flexDirection=pr.FlexDirection.row, gap=col_gap,
        ),
        children=[
            OreScrollView(
                key="play_realms_left_sv",
                alwaysShowScrollbar=False,
                contentStyle=pr.Style(width="100%", paddingBottom=8.0),
                style=pr.Style(width=left_w, height="100%", flexGrow=0, flexShrink=0),
                children=left_rail,
            ),
            OreScrollView(
                key="play_realms_right_sv",
                alwaysShowScrollbar=False,
                contentStyle=pr.Style(width="100%", paddingBottom=8.0),
                style=pr.Style(width=right_w, height="100%", flexGrow=0, flexShrink=0),
                children=detail_card,
            ),
            add_modal,
        ],
    )
