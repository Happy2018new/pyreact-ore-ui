# -*- coding: utf-8 -*-
# pylint: disable=unexpected-keyword-arg,E1123
"""Official Bedrock 1.26.71 Play Realms Tab (`/play/realms[/:id]`, Python 2.7).

Supports every official `/play/realms` state while preserving 100% Batch 1 default-fixture
pixel parity:
  - `offline`, `trial`, `banned`, `signed_out`/`no_account` (marketing + 6 FAQ `OreAccordion`s
    firing `RealmsTabPDPScreen_FAQItemButton_OreUI`), `realm_error`, unknown ID (`/play/realms/missing`),
    `no_realms` (`pdp-header-join-realm-button`), `no_inbox` (hiding `realm-invitations-button`);
  - Owned/joined selection canonicalizing `/play/realms` -> `/play/realms/realm-1` and updating
    route on switch (`realm-list-item-your-realm`, `realm-list-item-joined-realm`);
  - `realm_expired` (`更新`), `realm_closed` (`重新开放`), `closed_joined` (disabled `play-realm-button`),
    `realm_full` (owned playable), Add/Join 3-option modal, Hub & Learn More routes.
"""

from functools import partial

from ..components import (
    OreAccordion,
    OreButton,
    OreIcon,
    OreImage,
    OreScrollView,
    OreTag,
    OreText,
    RealmListItem,
)
from ..components.button import inline_label_width
from ..components.inputs import build_modal_menu_header
from ..core import (
    NativeOrePressable,
    OreAssetImage,
    get_gui_scale,
    get_pyreact,
    palette_color,
    resolve_semantic_color,
    rgba_to_color,
    skin_image,
    snap_physical_px,
)
from ..core._page_cache import coerce_utf8_bytes
from ..core._portal import pop_dropdown_dismiss, push_dropdown_dismiss
from ..core._shield import OreTouchShield
from ..core.metrics import get_screen_size
from ..template_services import resolve_template_services
from ..tokens.spacing import LAYERS

pr = get_pyreact()

_GAME_MODES = {0: "生存", 1: "创造", 2: "冒险"}
_REALMS_PURPLE = (115.0 / 255.0, 69.0 / 255.0, 229.0 / 255.0, 1.0)
_DARK_BADGE_BG = (72.0 / 255.0, 73.0 / 255.0, 74.0 / 255.0, 1.0)
_TEXT_DIMMER = (208.0 / 255.0, 209.0 / 255.0, 212.0 / 255.0, 1.0)
_BEVEL_TOP = (1.0, 1.0, 1.0, 0.10)
_BEVEL_BOT = (0.0, 0.0, 0.0, 0.30)
_DIV_BOT = (0.0, 0.0, 0.0, 0.40)

_REALMS_FAQS = (
    ("什么是 Minecraft Realms？", "Realms 是始终在线的私人服务器，方便你与受邀好友随时跨平台联机。"),
    ("Realms Plus 包含什么？", "Realms Plus 支持最多 10 名好友同时在线，并附带精选市场内容目录。"),
    ("好友需要订阅吗？", "不需要，只有 Realm 拥有者需要订阅，受邀好友可以免费加入游玩。"),
    ("支持哪些平台联机？", "所有运行 Minecraft 基岩版的受支持主机、PC 和移动设备均可跨平台联机。"),
    ("我可以上传自己的世界吗？", "可以，你可以将现有本地世界上传到 Realm 槽位并随时备份下载。"),
    ("如何取消或管理订阅？", "你可以随时在购买平台账户的订阅设置中查看、续订或取消订阅。"),
)


def _load_realms_state(services=None, realms_data=None):
    services = resolve_template_services(services)
    data = realms_data if realms_data is not None else services.fixture("realms_list_zh", {})
    data = data or {}
    load_state = int(data.get("state", 2))
    out = []
    for idx, entry in enumerate(data.get("realms") or ()):
        w = entry.get("world") or {}
        is_owner = bool(entry.get("isOwner", False))
        realm_id = coerce_utf8_bytes(w.get("id", ""))
        if not realm_id:
            if services.is_showcase:
                realm_id = "realm-" + str(idx + 1)
            else:
                raise ValueError("Realms data entries require a non-empty world.id")
        online_raw = list(w.get("onlinePlayers") or ())
        avatars = []
        for player in online_raw:
            if isinstance(player, dict):
                name = player.get("gamertag", player.get("gamerTag", player.get("name", "")))
            else:
                name = player
            name = coerce_utf8_bytes(name or "")
            if name:
                avatars.append(name)
        if services.is_showcase and not avatars and online_raw:
            avatars = ["SteveBuilder", "AlexCrafter"][:max(1, min(2, len(online_raw)))]
        out.append({
            "id": realm_id,
            "isOwner": is_owner,
            "unreadCount": int(entry.get("unreadStoryCount", 0)),
            "name": coerce_utf8_bytes(w.get("realmName", w.get("name", ""))),
            "slotName": coerce_utf8_bytes(w.get("slotName", "")),
            "description": coerce_utf8_bytes(w.get("description", "")),
            "ownerName": coerce_utf8_bytes(w.get(
                "ownerName", "SteveBuilder" if services.is_showcase else ""
            )),
            "gameMode": _GAME_MODES.get(int(w.get("gameMode", 0)), "生存"),
            "onlineCount": max(0, len(online_raw) - 1),
            "maxPlayers": int(w.get("maxPlayers", 10)),
            "avatars": avatars,
            "expired": bool(w.get("expired", False)),
            "closed": bool(w.get("closed", False)),
            "full": bool(w.get("full", False)),
            "lastPlayedText": (
                "5 分钟前" if is_owner else "30 分钟前"
            ) if services.is_showcase else coerce_utf8_bytes(w.get("lastPlayedText", "")),
        })
    return load_state, out


def _normalize_realm_records(realms):
    normalized = []
    seen_ids = set()
    for realm in realms:
        if not isinstance(realm, dict):
            raise TypeError("PlayRealmsTab realm records must be dictionaries")
        record = dict(realm)
        realm_id = coerce_utf8_bytes(record.get("id", ""))
        if not realm_id:
            raise ValueError("PlayRealmsTab realm records require non-empty ids")
        if realm_id in seen_ids:
            raise ValueError("PlayRealmsTab realm ids must be unique")
        seen_ids.add(realm_id)
        record["id"] = realm_id
        record.setdefault("isOwner", False)
        record.setdefault("unreadCount", 0)
        record.setdefault("name", "")
        record.setdefault("slotName", record.get("name", ""))
        record.setdefault("description", "")
        record.setdefault("ownerName", "")
        record.setdefault("gameMode", "生存")
        record.setdefault("onlineCount", 0)
        record.setdefault("maxPlayers", 10)
        record.setdefault("avatars", [])
        record.setdefault("expired", False)
        record.setdefault("closed", False)
        record.setdefault("full", False)
        record.setdefault("lastPlayedText", "")
        record["avatars"] = list(record.get("avatars") or ())
        normalized.append(record)
    return normalized


def _has_realm_invites(services=None, invite_data=None):
    services = resolve_template_services(services)
    inbox = invite_data if invite_data is not None else services.context("vanilla.inbox")
    if isinstance(inbox, dict) and "categoryData" in inbox:
        return bool(inbox.get("categoryData"))
    return bool(services.is_showcase)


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


def _build_realms_status_card(title, subtitle, cta_label=None, cta_testid=None, on_cta=None):
    children = [
        OreText(content=title, variant="title", color=palette_color("white"), align=pr.TextAlignment.center),
    ]
    if subtitle:
        children.append(OreText(content=subtitle, variant="body", color=palette_color("secondary_grey"), align=pr.TextAlignment.center))
    if cta_label:
        children.append(
            OreButton(
                key=cta_testid or "realms_status_cta",
                label=cta_label,
                role="realms",
                size="md",
                onClick=on_cta,
                style=pr.Style(marginTop=6.0, minWidth=120.0),
            )
        )
    return pr.Panel(
        key="realms_status_view",
        style=pr.Style(
            width="100%", flexGrow=1, flexShrink=1, padding=16.0,
            flexDirection=pr.FlexDirection.column, alignItems=pr.AlignItems.center,
            justifyContent=pr.JustifyContent.center, gap=6.0,
        ),
        children=pr.Panel(
            style=pr.Style(width=320.0, maxWidth="92%", padding=14.0, flexDirection=pr.FlexDirection.column, alignItems=pr.AlignItems.center, gap=6.0),
            children=[
                pr.Image(color=palette_color("border_dark"), style=pr.Style(position=pr.Position.absolute, left=0, top=0, right=0, bottom=0, zIndex=1)),
                pr.Image(color=palette_color("bg_surface"), style=pr.Style(position=pr.Position.absolute, left=1, top=1, right=1, bottom=1, zIndex=2)),
                pr.Panel(style=pr.Style(width="100%", flexDirection=pr.FlexDirection.column, alignItems=pr.AlignItems.center, gap=6.0, zIndex=3), children=children),
            ],
        ),
    )


def _on_faq_toggle(_is_open, services=None):
    services = resolve_template_services(services)
    services.call("vanilla.telemetry", "fireEventButtonPressed",
                  "RealmsTabPDPScreen_FAQItemButton_OreUI")


def _build_realms_marketing_view(vp_w, show_join_btn=False, services=None,
                                on_join=None, on_subscribe=None):
    services = resolve_template_services(services)
    content_w = min(520.0, max(260.0, float(vp_w) - 20.0))
    faqs = [
        OreAccordion(
            key="realms_faq_%d" % idx,
            headerTestId="accordion-pressable_%d" % idx,
            contentTestId="accordion-content_%d" % idx,
            title=q,
            dark=True,
            onToggle=partial(_on_faq_toggle, services=services),
            style=pr.Style(marginTop=2.0 if idx > 0 else 0.0),
            children=pr.Panel(
                style=pr.Style(width="100%", paddingHorizontal=10.0, paddingVertical=6.0),
                children=OreText(content=a, variant="body", color=palette_color("secondary_grey")),
            ),
        )
        for idx, (q, a) in enumerate(_REALMS_FAQS)
    ]

    header_actions = []
    if show_join_btn:
        header_actions.append(
            OreButton(
                key="pdp-header-join-realm-button",
                testId="pdp-header-join-realm-button",
                label="加入 Realm",
                role="secondary",
                size="md",
                disabled=(not callable(on_join) and
                          not services.handles("oreui.navigation", "navigate")),
                onClick=(on_join if callable(on_join) else
                         partial(services.navigate, "/join-realms-server", False)),
                style=pr.Style(width=120.0),
            )
        )
    header_actions.append(
        OreButton(
            key="pdp-header-subscribe-button",
            label="立即开始",
            role="realms",
            size="md",
            disabled=(not callable(on_subscribe) and
                      not services.handles("oreui.navigation", "navigate")),
            onClick=(on_subscribe if callable(on_subscribe) else
                     partial(services.navigate, "/realms-plan-picker", False)),
            style=pr.Style(width=120.0),
        )
    )

    inner = pr.Panel(
        style=pr.Style(width=content_w, paddingVertical=10.0, flexDirection=pr.FlexDirection.column, gap=6.0),
        children=[
            OreText(content="Realms", variant="header1", color=palette_color("white"), shadow=True),
            OreText(content="创建你的私人常驻世界，与好友随时随地联机游玩。", variant="row_title", color=palette_color("secondary_grey")),
            pr.Panel(style=pr.Style(flexDirection=pr.FlexDirection.row, gap=6.0, marginVertical=4.0), children=header_actions),
            OreText(content="常见问题", variant="title", color=palette_color("white"), style=pr.Style(marginTop=6.0)),
        ] + faqs,
    )
    return OreScrollView(
        key="realms_marketing_sv",
        alwaysShowScrollbar=False,
        style=pr.Style(width="100%", flexGrow=1, flexShrink=1, flexBasis=0),
        contentStyle=pr.Style(width="100%", alignItems=pr.AlignItems.center, paddingBottom=12.0),
        children=inner,
    )


def _build_left_rail(realms, selected_id, on_select, on_invites,
                     on_add_join, left_w, services=None, invite_data=None):
    owned = [r for r in realms if r["isOwner"]]
    joined = [r for r in realms if not r["isOwner"]]
    row_w = max(80.0, float(left_w) - 10.0)

    items = []
    if _has_realm_invites(services=services, invite_data=invite_data):
        items.append(
            pr.Panel(
                style=pr.Style(width="100%", paddingHorizontal=8.0, marginTop=8.0, flexShrink=0),
                children=OreButton(
                    key="realm-invitations-button",
                    testId="realm-invitations-button",
                    label="",
                    role="secondary",
                    size="md",
                    fullWidth=True,
                    disabled=(not callable(on_invites) and
                              not resolve_template_services(services).handles(
                                  "oreui.navigation", "navigate")),
                    onClick=on_invites,
                    style=pr.Style(height=24.0),
                    children=[
                        OreText(content="邀请", variant="button", color=palette_color("text_dark"), align=pr.TextAlignment.center, singleLine=True),
                        _count_badge(1),
                    ],
                ),
            )
        )

    if owned:
        items.append(_section_header("你的 Realms (%d)" % len(owned)))
        for idx, r in enumerate(owned):
            items.append(
                RealmListItem(
                    key="rl_" + r["id"],
                    rowTestId="realm-list-item-your-realm" if idx == 0 else ("realm-list-item-your-realm_%d" % idx),
                    title=r["name"],
                    ownerName=r["ownerName"],
                    avatarSrc=("profile-img://" + r["ownerName"]
                               if r["ownerName"] else ""),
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
        for idx, r in enumerate(joined):
            items.append(
                RealmListItem(
                    key="rl_" + r["id"],
                    rowTestId="realm-list-item-joined-realm" if idx == 0 else ("realm-list-item-joined-realm_%d" % idx),
                    title=r["name"],
                    ownerName=r["ownerName"],
                    avatarSrc=("profile-img://" + r["ownerName"]
                               if r["ownerName"] else ""),
                    fallbackAvatar="alex",
                    selected=(r["id"] == selected_id),
                    hasUnread=(r["unreadCount"] > 0),
                    onClick=partial(on_select, r["id"]),
                    style=pr.Style(width=row_w),
                )
            )

    items.append(
        pr.Panel(
            style=pr.Style(width="100%", paddingHorizontal=8.0, marginTop=4.0, marginBottom=8.0, flexShrink=0),
            children=OreButton(
                key="realm-add-join-button",
                testId="realm-add-join-button",
                label="",
                role="secondary",
                size="md",
                fullWidth=True,
                disabled=(not callable(on_add_join) and
                          not resolve_template_services(services).handles(
                              "oreui.navigation", "navigate")),
                onClick=on_add_join,
                style=pr.Style(height=24.0),
                children=[
                    _crisp_plus_6x6(palette_color("text_dark")),
                    OreText(content="添加/加入 Realm", variant="button", color=palette_color("text_dark"), singleLine=True),
                ],
            ),
        )
    )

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
    status_label = "在线" if realm["isOwner"] else (
        ("%s 的 Realm" % realm["ownerName"]) if realm["ownerName"] else "已加入 Realm"
    )
    count_label = "%d/%d" % (realm["onlineCount"], realm["maxPlayers"])
    avatars = [_mini_online_avatar(nm) for nm in realm["avatars"]]

    overlay_bar = pr.Panel(
        style=pr.Style(position=pr.Position.absolute, left=0.0, right=0.0, bottom=0.0, height=30.0, zIndex=2),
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
                    pr.Panel(style=pr.Style(flexDirection=pr.FlexDirection.row, alignItems=pr.AlignItems.center, gap=2.0), children=avatars),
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
            pr.Panel(style=pr.Style(width="100%", paddingHorizontal=12.0, paddingVertical=6.0, flexDirection=pr.FlexDirection.column, zIndex=3), children=children),
        ],
    )


def _build_detail_actions(realm, detail_inner_w, on_hub, on_play,
                          services=None, can_hub=False, can_play=False,
                          on_reopen=None, on_renew=None):
    services = resolve_template_services(services)
    role_tag = "您的 Realm" if realm["isOwner"] else "已加入 Realm"
    avail_w = float(detail_inner_w) - 24.0
    hub_w = snap_physical_px((avail_w - 4.0) * 0.5 - 1e-4)
    play_w = max(48.0, avail_w - 4.0 - hub_w)
    half_px = 0.5 / get_gui_scale()

    hub_btn = pr.Panel(
        style=pr.Style(width=hub_w, height=24.0, flexShrink=0),
        children=[
            OreButton(
                key="realms-hub-entry-button",
                testId="realms-hub-entry-button",
                label="",
                role="secondary",
                size="md",
                fullWidth=True,
                disabled=not can_hub,
                onClick=partial(on_hub, realm["id"]),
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

    play_disabled = False
    if realm["expired"]:
        play_label = "更新"
        play_cb = (partial(on_renew, realm["id"]) if callable(on_renew) else
                   partial(services.navigate, "/realms-plan-picker", False))
        play_disabled = (not callable(on_renew) and
                         not services.handles("oreui.navigation", "navigate"))
    elif realm["closed"] and realm["isOwner"]:
        play_label = "重新开放"
        play_cb = partial(on_reopen, realm["id"]) if callable(on_reopen) else None
        play_disabled = not callable(on_reopen)
    elif realm["closed"] and (not realm["isOwner"]):
        play_label = "游戏"
        play_disabled = True
        play_cb = None
    else:
        play_label = "游戏"
        play_cb = partial(on_play, realm["id"])
        play_disabled = not can_play

    play_btn = OreButton(
        key="play-realm-button",
        testId="play-realm-button",
        label=play_label,
        role="realms",
        size="lg",
        shadow=(not play_disabled),
        disabled=play_disabled,
        onClick=play_cb,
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
            pr.Panel(style=pr.Style(width="100%", height=24.0, marginTop=6.0, flexDirection=pr.FlexDirection.row, gap=4.0), children=[hub_btn, play_btn]),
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


def _build_detail_about(realm, on_learn_more, can_learn_more=True):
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
                disabled=not can_learn_more,
                onClick=partial(on_learn_more, realm["id"]),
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
            (_about_row("上次游戏时间：" + realm["lastPlayedText"],
                        rgba_to_color(_TEXT_DIMMER), margin_top=-1.0)
             if realm["lastPlayedText"] else None),
            learn_more,
        ],
        height=(102.0 if realm["isOwner"] and realm["lastPlayedText"] else
                78.0 if realm["isOwner"] else
                72.0 if realm["lastPlayedText"] else 48.0),
    )


_REALM_ADD_JOIN_ITEMS = (
    ("realm-add-subscription-button", "hbui/plus", "添加一项 Realms 订阅服务", "/realms-plan-picker"),
    ("realm-join-existing-button", "hbui/enter-icon", "加入现有的 Realm", "/join-realms-server"),
    ("realm-learn-more-button", "hbui/icon-info", "了解更多", "/realms-pdp"),
)


@pr.Component
def RealmsAddJoinModal(open=False, onClose=None, onPickRoute=None,
                       runtimeState=None, services=None):
    """Official Bedrock 1.26.71 `Rae -> XU` Add/Join Realm dark ModalMenu (`选项`)."""
    is_open = bool(open)

    def _sync_esc():
        if is_open and callable(onClose):
            return partial(pop_dropdown_dismiss, push_dropdown_dismiss(onClose))
        return None

    pr.use_effect(_sync_esc, (is_open, onClose))
    if not is_open:
        return None

    services = resolve_template_services(services)
    ctx = runtimeState if runtimeState is not None else services.context()
    ctx = ctx or {}
    is_preview = bool(ctx.get("isPreview", False))
    items = _REALM_ADD_JOIN_ITEMS[1:] if is_preview else _REALM_ADD_JOIN_ITEMS

    def _pick(target_route):
        if callable(onPickRoute):
            if onPickRoute(target_route) is False:
                return
        elif not services.navigate(target_route):
            return
        if callable(onClose):
            onClose()

    rows = []
    for tid, icon_id, lbl, target_route in items:
        rows.append(
            NativeOrePressable(
                key=tid,
                skinPrefix="modal_option",
                pressOffset=0.0,
                sound="random.click",
                disabled=(not callable(onPickRoute) and
                          not services.handles("oreui.navigation", "navigate")),
                onClick=partial(_pick, target_route),
                style=pr.Style(width="100%", height=24.0, flexShrink=0),
                children=pr.Panel(
                    style=pr.Style(
                        width="100%",
                        height="100%",
                        paddingHorizontal=9.0,
                        paddingTop=1.0,
                        flexDirection=pr.FlexDirection.row,
                        alignItems=pr.AlignItems.center,
                        gap=4.0,
                    ),
                    children=[
                        OreImage(
                            textureId=icon_id,
                            style=pr.Style(width=12.0, height=12.0, flexShrink=0),
                        ),
                        OreText(
                            content=lbl,
                            variant="row_title",
                            color=palette_color("white"),
                            singleLine=True,
                            style=pr.Style(flexGrow=1, flexShrink=1),
                        ),
                    ],
                ),
            )
        )
    rows.append(
        pr.Image(
            color=rgba_to_color((140.0 / 255.0, 141.0 / 255.0, 144.0 / 255.0, 1.0)),
            style=pr.Style(width="100%", height=1.0, flexShrink=0),
        )
    )

    sw, sh = get_screen_size()
    width = min(238.0, sw)
    height = min(28.0 + 24.0 * len(items), sh)
    return pr.Panel(
        key="play_realms_add_join_modal",
        style=pr.Style(position=pr.Position.absolute, left=0.0, top=0.0, width="100%", height="100%", zIndex=LAYERS["dropdown"]),
        children=[
            pr.Image(
                color=resolve_semantic_color("neutral", "overlay"),
                style=pr.Style(position=pr.Position.absolute, left=0, top=0, right=0, bottom=0, zIndex=1),
            ),
            OreTouchShield(bounds=(0, 0, sw, sh), onPress=onClose, zIndex=2),
            pr.Panel(
                key="dd_modal",
                style=pr.Style(position=pr.Position.absolute, left=(sw - width) * 0.5, top=(sh - height) * 0.5, width=width, height=height, zIndex=3),
                children=[
                    pr.Image(color=palette_color("border_dark"), style=pr.Style(position=pr.Position.absolute, left=0, top=0, right=0, bottom=0)),
                    pr.Panel(
                        style=pr.Style(width="100%", height="100%", padding=1),
                        children=[
                            build_modal_menu_header("选项", onClose, closeTestId="closeModalTestId"),
                            pr.Panel(style=pr.Style(height=1, flexShrink=0)),
                            pr.Panel(style=pr.Style(width="100%", flexShrink=0), children=rows),
                        ],
                    ),
                ],
            ),
        ],
    )


@pr.Component
def PlayRealmsTab(vpW=630.0, initialRealmId=None, realms=None,
                  loadState=None, inviteData=None, runtimeState=None,
                  services=None, **options):
    """Official Bedrock 1.26.71 `/play/realms` two-column Realms detail & status views."""
    services = resolve_template_services(services)
    ctx = runtimeState if runtimeState is not None else services.context()
    ctx = ctx or {}
    if realms is None:
        loaded_state, loaded_realms = _load_realms_state(
            services=services, realms_data=options.get("realmsData"))
    else:
        loaded_state = int(loadState if loadState is not None else
                           ctx.get("realmsLoadState", 2))
        loaded_realms = []
    load_state = loaded_state if loadState is None else int(loadState)
    realms = loaded_realms if realms is None else list(realms)
    realms = _normalize_realm_records(realms)
    req_id = coerce_utf8_bytes(initialRealmId or "") or None
    default_id = req_id or (realms[0]["id"] if realms else None)
    selected_id, set_selected_id = pr.use_state(default_id)
    add_modal_open, set_add_modal_open = pr.use_state(False)

    is_offline = (ctx.get("isOnline") is False)
    is_trial = bool(ctx.get("isTrial", False))
    is_banned = bool(ctx.get("isBanned", False))
    is_signed_out = (ctx.get("isLoggedIn") is False)
    has_load_error = (load_state == 3)
    matched = next((r for r in realms if r["id"] == selected_id), None)
    unknown_id = bool(req_id and (matched is None) and realms)
    is_normal_ready = (not is_offline) and (not is_trial) and (not is_banned) and (not is_signed_out) and (not has_load_error) and (not unknown_id) and bool(realms)

    def _sync_realm_route():
        if is_normal_ready and matched is not None:
            services.navigate("/play/realms/" + matched["id"], replace=True)
        elif unknown_id:
            services.navigate("/play/realms/" + req_id, replace=True)
        else:
            services.navigate("/play/realms", replace=True)
        return None

    pr.use_effect(_sync_realm_route, (is_normal_ready, matched["id"] if matched else None, unknown_id, req_id))

    if is_offline:
        return _build_realms_status_card("您处于离线状态", "连接网络以访问并游玩您的 Realms。")
    if is_trial:
        return _build_realms_status_card("解锁完整体验", "升级至 Minecraft 完整版以创建并加入 Realms。")
    if is_banned:
        return _build_realms_status_card("您已被永久封禁", "您的账户已被禁止访问线上多人游戏和 Realms。")
    if is_signed_out:
        return _build_realms_marketing_view(vpW, show_join_btn=False,
                                            services=services,
                                            on_subscribe=options.get("onSubscribe"))
    if has_load_error:
        return _build_realms_status_card("Realms 无法加载", "无法连接到 Realms 服务，请稍后再试。")
    if unknown_id:
        return _build_realms_status_card("Realm 无法加载", "找不到指定的 Realm，它可能已被删除或您不再拥有访问权限。")
    if not realms:
        return _build_realms_marketing_view(vpW, show_join_btn=True,
                                            services=services,
                                            on_join=options.get("onJoinRealm"),
                                            on_subscribe=options.get("onSubscribe"))

    selected = matched or realms[0]

    def _select_realm(rid):
        if rid != selected_id:
            set_selected_id(rid)
            services.navigate("/play/realms/" + rid, replace=True)

    def _open_invites():
        cb = options.get("onInvites")
        if callable(cb):
            cb()
        else:
            services.navigate("/inbox/invites", replace=False)

    def _open_hub(rid):
        cb = options.get("onRealmHub")
        if callable(cb):
            cb(rid)
        else:
            services.navigate("/realms/%s/hub" % rid, replace=False)

    def _open_learn_more(rid):
        cb = options.get("onLearnMore")
        if callable(cb):
            cb(rid)
        else:
            services.navigate("/realms/%s/hub?tab=Settings&item=Learn+More" % rid, replace=False)

    def _play_realm(rid):
        cb = options.get("onPlayRealm")
        if callable(cb):
            cb(rid)
        else:
            services.navigate("/online-play-warning/realm/" + rid, replace=False)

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
    invite_action = _open_invites if (
        callable(options.get("onInvites")) or
        services.handles("oreui.navigation", "navigate")
    ) else None
    left_rail = _build_left_rail(realms, selected["id"], _select_realm,
                                 invite_action, on_add_join, left_w,
                                 services=services, invite_data=inviteData)

    detail_inner_w = max(120.0, right_w - 2.0)
    detail_card = pr.Panel(
        style=pr.Style(width=right_w, flexDirection=pr.FlexDirection.column, flexShrink=0),
        children=[
            pr.Image(color=palette_color("border_dark"), style=pr.Style(position=pr.Position.absolute, left=0, top=0, right=0, bottom=0, zIndex=1)),
            pr.Panel(
                style=pr.Style(width="100%", padding=1.0, flexDirection=pr.FlexDirection.column, zIndex=2),
                children=[
                    _build_detail_hero(selected, detail_inner_w),
                    _build_detail_actions(
                        selected, detail_inner_w, _open_hub, _play_realm,
                        services=services,
                        can_hub=(callable(options.get("onRealmHub")) or
                                 services.handles("oreui.navigation", "navigate")),
                        can_play=(callable(options.get("onPlayRealm")) or
                                  services.handles("oreui.navigation", "navigate")),
                        on_reopen=options.get("onReopenRealm"),
                        on_renew=options.get("onRenewRealm"),
                    ),
                    _build_detail_about(
                        selected, _open_learn_more,
                        can_learn_more=(callable(options.get("onLearnMore")) or
                                        services.handles("oreui.navigation", "navigate")),
                    ),
                ],
            ),
        ],
    )

    add_modal = (
        RealmsAddJoinModal(open=True, onClose=partial(set_add_modal_open, False),
                           runtimeState=ctx,
                           onPickRoute=options.get("onPickRoute"),
                           services=services)
        if (add_modal_open and options.get("onAddJoin") is None)
        else None
    )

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
