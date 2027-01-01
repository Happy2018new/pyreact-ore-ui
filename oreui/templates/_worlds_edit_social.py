# -*- coding: utf-8 -*-
# pylint: disable=unexpected-keyword-arg,E1123
"""Self-Contained Official Bedrock 1.26.71 Social Drawer & Shared EditWorld Overlays (Python 2.7).

Every host (`Play`, `CreateNewWorld`, `EditWorld`, `ServerExperienceDetails`) mounts
`_EditWorldSocialHost` with ZERO external `_friend_menu` callback dependency:
  - Owns `social_open`, `social_tab`, `friend_menu`, `remove_confirm`, `report_target`,
    `page_idx`, and `ftue_dismissed` internally;
  - Syncs `?socialDrawerTab=<tab>` on open/switch and restores exact base route on close;
  - Supports all 16 official `_j` menu options, `KH` states (`signed_out`, `loading`,
    `error`, `empty`, 15/page pagination), legacy social drawer (`vanilla.parties=false`),
    FTUE coachmark (`在此查看更多玩家选项`), and layered outside-click dismissal.
"""

from functools import partial
import time

from ..components import (
    OreButton,
    OreDrawer,
    OreIcon,
    OreImage,
    OreModal,
    OreScrollView,
    OreTabBar,
    OreText,
    PlayerAvatar,
)
from ..components.inputs import build_modal_menu_header
from ..core import (
    INVITE_BOUNCE_DELAY_MS,
    INVITE_BOUNCE_PERIOD_MS,
    NativeOrePressable,
    OreAssetImage,
    are_animations_enabled,
    eval_invite_bounce,
    get_current_route,
    get_pyreact,
    mark_native_dirty,
    palette_color,
    queue_snackbar,
    rgba_to_color,
    set_current_route,
)
from ..core._page_cache import (
    coerce_utf8_bytes,
    is_page_cache_eager_preload,
    is_page_cache_incremental_preload,
)
from ..core._portal import pop_dropdown_dismiss, push_dropdown_dismiss
from ..core._shield import OreTouchShield
from ..core.metrics import get_gui_scale, get_screen_size, is_oracle_mode
from ..core.pyreact_bridge import is_runtime_event_ready
from ..core.theme import resolve_semantic_color
from ..tokens.assets_catalog import get_texture_path
from ..tokens.harness_fixtures import get_runtime_context, record_host_call
from ..tokens.spacing import LAYERS, LAYOUT
from ._social_menu_logic import (
    compute_friend_menu_groups,
    dispatch_friend_menu_action,
    get_default_social_tab,
    is_legacy_social_drawer,
    load_social_people_state,
)
from ._social_modals import (
    _KeepMountedFriendModal,
    _PlayerReportOverlay,
    _RemovePartyMemberModal,
)

pr = get_pyreact()

_TRANSPARENT_SKINS = {
    "default": "transparent",
    "hover": "transparent",
    "pressed": "transparent",
    "disabled": "transparent",
}


def _strip_social_query(route):
    r = coerce_utf8_bytes(route or "")
    if "?socialDrawerTab=" in r:
        return r.split("?socialDrawerTab=", 1)[0]
    if "&socialDrawerTab=" in r:
        return r.split("&socialDrawerTab=", 1)[0]
    return r


def _build_social_route(base_route, tab_key):
    base = _strip_social_query(base_route)
    if not base:
        return ""
    sep = "&" if "?" in base else "?"
    return "%s%ssocialDrawerTab=%s" % (base, sep, coerce_utf8_bytes(tab_key))


def _build_social_avatar(is_online, is_favorite):
    av_tid = "hbui/player-head-128" if is_online else "hbui/no-player-profile"
    badge_el = None
    if is_online:
        if is_favorite:
            badge_el = OreImage(
                textureId="hbui/online-favorite-badge",
                style=pr.Style(position=pr.Position.absolute, right=0.0, top=0.0, width=7.0, height=8.0, zIndex=4),
            )
        else:
            badge_el = OreImage(
                textureId="hbui/online-badge_12x14",
                style=pr.Style(position=pr.Position.absolute, right=0.0, top=0.0, width=6.0, height=7.0, zIndex=4),
            )
    return pr.Panel(
        style=pr.Style(width=26.0, height=26.0, flexShrink=0),
        children=[
            PlayerAvatar(textureId=av_tid, size=26.0, showStatusDot=False),
            badge_el,
        ],
    )


def _build_social_player_main_btn(info, on_click, main_key, inner_key=None):
    inner_kwargs = {
        "style": pr.Style(
            width="100%", height="100%", paddingHorizontal=4.0,
            flexDirection=pr.FlexDirection.row, alignItems=pr.AlignItems.center, gap=4.0,
        ),
        "children": [
            _build_social_avatar(info["is_online"], info["is_fav"]),
            pr.Panel(
                style=pr.Style(flexGrow=1, flexShrink=1, flexDirection=pr.FlexDirection.column, gap=0.0),
                children=[
                    OreText(content=info["label"], variant="row_title", singleLine=True, ellipsis=True),
                    OreText(content=info["pres_txt"], variant="body", color=palette_color("secondary_grey"), singleLine=True, ellipsis=True),
                ],
            ),
        ],
    }
    if inner_key:
        inner_kwargs["key"] = inner_key
    return NativeOrePressable(
        key=main_key,
        skinPrefix="pack_cell",
        pressOffset=0.0,
        sound="random.click",
        onClick=on_click,
        style=pr.Style(flexGrow=1, flexShrink=1, flexBasis=0, height=34.0),
        children=pr.Panel(**inner_kwargs),
    )


def _build_social_player_card(p, idx, cfg):
    is_self = bool(cfg.get("is_self", False))
    overlap = bool(cfg.get("overlap", False))
    show_options = bool(cfg.get("show_options", True))
    on_profile = cfg.get("on_profile")
    on_open_menu = cfg.get("on_open_menu")
    gtag = coerce_utf8_bytes(p.get("gamertag") or p.get("gamerTag") or "Player")
    is_online = bool(is_self or p.get("isCurrentlyPlaying"))
    opts_src = get_texture_path("hbui/options_0_5x_icon-3d0c4db8bc1a5e6efbeb6d205eb54713")
    info = {
        "is_self": is_self,
        "is_online": is_online,
        "is_fav": (not is_self) and int(p.get("favoriteStatus", 0) or 0) == 1,
        "label": (gtag + " （你）") if is_self else gtag,
        "pres_txt": p.get("presenceMessage") or ("正在游玩 Minecraft" if is_online else "离线"),
    }
    main_key = "copy_gamertag" if is_self else ("friend-list-friend-profile-main-action_%d" % idx)
    inner_key = "own-profile-main-action" if is_self else None
    inner_row = [_build_social_player_main_btn(info, partial(on_profile, p, is_self), main_key, inner_key)]
    if (not is_self) and show_options and bool(compute_friend_menu_groups(p)):
        inner_row.append(
            NativeOrePressable(
                key="fr_opts_%s_%d" % ("on" if is_online else "off", idx),
                skinPrefix="pack_cell", pressOffset=0.0, sound="random.click",
                onClick=partial(on_open_menu, p),
                style=pr.Style(width=34.0, height=34.0, flexShrink=0),
                children=pr.Panel(
                    key="player-list-item-options-button_%d" % idx,
                    style=pr.Style(
                        width="100%", height="100%",
                        alignItems=pr.AlignItems.center, justifyContent=pr.JustifyContent.center,
                    ),
                    children=pr.Image(src=opts_src, style=pr.Style(width=2.0, height=8.0)) if opts_src else None,
                ),
            )
        )
    card_key = "fr_self_%d" % idx if is_self else ("friend-list-friend-profile_%d" % idx)
    return pr.Panel(
        key=card_key,
        style=pr.Style(width="100%", height=36.0, marginTop=-1.0 if overlap else 0.0, flexShrink=0),
        children=[
            pr.Image(color=palette_color("border_dark"), style=pr.Style(position=pr.Position.absolute, left=0, top=0, right=0, bottom=0, zIndex=1)),
            pr.Panel(
                style=pr.Style(position=pr.Position.absolute, left=1.0, top=1.0, right=1.0, bottom=1.0, flexDirection=pr.FlexDirection.row, zIndex=2),
                children=inner_row,
            ),
        ],
    )


def _build_social_sec_bar(title, bar_rgba, text_col, margin_top=4.0):
    bar_col = rgba_to_color(bar_rgba)
    bd_col = palette_color("border_dark")
    return pr.Panel(
        style=pr.Style(width="100%", height=15.0, marginTop=margin_top, marginBottom=-1.0, flexShrink=0),
        children=[
            pr.Image(color=bd_col, style=pr.Style(position=pr.Position.absolute, left=0.0, right=0.0, top=10.0, height=5.0, zIndex=1)),
            pr.Image(color=bar_col, style=pr.Style(position=pr.Position.absolute, left=1.0, right=1.0, top=11.0, height=3.0, zIndex=1)),
            pr.Panel(
                style=pr.Style(height=14.0, alignSelf=pr.AlignSelf.flex_start, zIndex=2),
                children=[
                    pr.Image(color=bd_col, style=pr.Style(position=pr.Position.absolute, left=0.0, top=0.0, right=0.0, height=11.0, zIndex=1)),
                    pr.Image(color=bd_col, style=pr.Style(position=pr.Position.absolute, left=0.0, top=0.0, bottom=0.0, width=1.0, zIndex=1)),
                    pr.Image(color=bar_col, style=pr.Style(position=pr.Position.absolute, left=1.0, top=1.0, right=1.0, height=10.0, zIndex=2)),
                    pr.Image(color=bar_col, style=pr.Style(position=pr.Position.absolute, left=1.0, top=11.0, right=0.0, bottom=0.0, zIndex=2)),
                    pr.Panel(
                        style=pr.Style(height=14.0, paddingLeft=5.0, paddingRight=4.5, paddingTop=2.0, zIndex=3),
                        children=OreText(content=title, variant="body", color=text_col, singleLine=True),
                    ),
                ],
            ),
        ],
    )


def _build_social_search_btn(on_search):
    search_src = get_texture_path("hbui/magnifying-glass_0_5x_icon-941c198c21242dfff5f5885019680016")
    return NativeOrePressable(
        key="social_search_btn",
        skins=_TRANSPARENT_SKINS,
        pressOffset=0.0,
        sound="random.click",
        onClick=on_search,
        style=pr.Style(flexGrow=1, flexShrink=1, height=24.0),
        children=pr.Panel(
            style=pr.Style(width="100%", height="100%"),
            children=[
                pr.Image(color=palette_color("border_dark"), style=pr.Style(position=pr.Position.absolute, left=0, right=0, top=0, bottom=0, zIndex=1)),
                pr.Image(color=rgba_to_color((36.0 / 255.0, 36.0 / 255.0, 37.0 / 255.0, 1.0)), style=pr.Style(position=pr.Position.absolute, left=1.0, right=1.0, top=1.0, height=2.0, zIndex=1)),
                pr.Image(color=palette_color("bg_dark"), style=pr.Style(position=pr.Position.absolute, left=1.0, right=1.0, top=3.0, bottom=1.0, zIndex=1)),
                pr.Panel(
                    style=pr.Style(width="100%", height="100%", paddingHorizontal=7.0, flexDirection=pr.FlexDirection.row, alignItems=pr.AlignItems.center, gap=4.0, zIndex=2),
                    children=[
                        pr.Image(src=search_src, style=pr.Style(width=12.0, height=12.0, marginTop=2.0, flexShrink=0)) if search_src else None,
                        OreText(content="搜索人员", variant="row_title", color=palette_color("text_dim"), singleLine=True),
                    ],
                ),
            ],
        ),
    )


def _build_social_sub_tabs(social_tab, on_tab_change, show_key_hints=True):
    people_src = get_texture_path("hbui/people-tab_0_5x_icon-e7a564b8585f3ed5da56b610d7f9f100")
    party_src = get_texture_path("hbui/party_0_5x_icon-b1cbf28a2e8cf3063a22e47e293c5c99")
    return OreTabBar(
        tabs=[
            {"key": "people", "testid": "tab-peopleTabLabel", "label": "", "iconSrc": people_src, "iconOffsetLeft": 0.5},
            {"key": "party", "testid": "tab-partyTabLabel", "label": "", "iconSrc": party_src, "iconWidth": 10.0, "iconHeight": 9.0},
        ],
        activeKey=social_tab,
        onChange=on_tab_change,
        showKeyHints=bool(show_key_hints),
        overlayHints=True,
        iconSize=10.0,
        style=pr.Style(width="100%", height=24.0),
    )


def _build_ftue_coachmark():
    """Official Bedrock 1.26.71 `uH` blue FTUE tooltip below 1st friend `⋮` button."""
    blue = rgba_to_color((46.0 / 255.0, 107.0 / 255.0, 229.0 / 255.0, 1.0))
    hi = rgba_to_color((100.0 / 255.0, 150.0 / 255.0, 245.0 / 255.0, 1.0))
    bd = palette_color("border_dark")
    # Covers logical (529..611, 175..193) => physical (1058..1222, 350..386), including (1204, 376)
    return pr.Panel(
        key="friends_ftue_coachmark",
        style=pr.Style(position=pr.Position.absolute, left=77.0, top=109.0, width=82.0, height=23.0, zIndex=LAYERS["drawer"] + 15),
        children=[
            # Upward pointer triangle aimed at 1st friend `⋮` center (x=602 => local x=73)
            pr.Image(color=bd, style=pr.Style(position=pr.Position.absolute, left=71.0, top=1.0, width=4.0, height=5.0, zIndex=1)),
            pr.Image(color=blue, style=pr.Style(position=pr.Position.absolute, left=72.0, top=2.0, width=2.0, height=4.0, zIndex=2)),
            NativeOrePressable(
                key="ftue_coachmark_bubble",
                skins=_TRANSPARENT_SKINS,
                pressOffset=0.0,
                sound=None,
                onClick=None,
                style=pr.Style(position=pr.Position.absolute, left=0.0, top=5.0, width=82.0, height=18.0, zIndex=3),
                children=pr.Panel(
                    style=pr.Style(width="100%", height="100%"),
                    children=[
                        pr.Image(color=bd, style=pr.Style(position=pr.Position.absolute, left=0, top=0, right=0, bottom=0, zIndex=1)),
                        pr.Image(color=hi, style=pr.Style(position=pr.Position.absolute, left=1.0, top=1.0, right=1.0, bottom=1.0, zIndex=2)),
                        pr.Image(color=blue, style=pr.Style(position=pr.Position.absolute, left=2.0, top=2.0, right=2.0, bottom=2.0, zIndex=3)),
                        pr.Panel(
                            style=pr.Style(width="100%", height="100%", paddingLeft=5.0, paddingTop=4.0, zIndex=4),
                            children=OreText(content="在此查看更多玩家选项", variant="body", color=palette_color("white"), singleLine=True),
                        ),
                    ],
                ),
            ),
        ],
    )


def _build_people_pagination(page_idx, total_pages, on_page):
    btns = []
    for p_i in xrange(total_pages):
        is_cur = (p_i == page_idx)
        btns.append(
            OreButton(
                key="pagination-index-%d" % p_i,
                testId="pagination-index-%d" % p_i,
                label=str(p_i + 1),
                role="primary" if is_cur else "secondary",
                size="sm",
                onClick=partial(on_page, p_i),
                style=pr.Style(minWidth=22.0, height=18.0),
            )
        )
    return pr.Panel(
        key="social_people_pagination",
        style=pr.Style(
            width="100%", paddingTop=4.0, paddingBottom=2.0,
            flexDirection=pr.FlexDirection.row, alignItems=pr.AlignItems.center,
            justifyContent=pr.JustifyContent.center, gap=4.0, flexShrink=0,
        ),
        children=btns,
    )


def _build_people_status_body(status, on_empty_search):
    if status == "signed_out":
        msg = "你尚未登录"
        sub = "登录 Microsoft 账户以查看好友并与大家联机游玩。"
    elif status == "loading":
        msg = "正在加载..."
        sub = ""
    elif status == "error":
        msg = "好友 无法加载"
        sub = "请检查网络连接后重试。"
    else:
        msg = "让我们添加一些好友吧！"
        sub = "搜索玩家的玩家代号以添加为好友。"
    items = [
        OreText(content=msg, variant="row_title", color=palette_color("white"), align=pr.TextAlignment.center),
    ]
    if sub:
        items.append(OreText(content=sub, variant="body", color=palette_color("secondary_grey"), align=pr.TextAlignment.center))
    if status == "empty":
        items.append(
            OreButton(
                key="empty_search_players_btn",
                label="搜索玩家",
                role="secondary",
                size="md",
                onClick=on_empty_search,
                style=pr.Style(marginTop=6.0, minWidth=88.0),
            )
        )
    return pr.Panel(
        style=pr.Style(
            width="100%", flexGrow=1, flexShrink=1, paddingHorizontal=8.0,
            flexDirection=pr.FlexDirection.column, alignItems=pr.AlignItems.center,
            justifyContent=pr.JustifyContent.center, gap=4.0,
        ),
        children=items,
    )


@pr.Component
def _SocialPeoplePane(
    pageIdx=0,
    onPageChange=None,
    ftueDismissed=False,
    onOpenFriendMenu=None,
    onProfileClick=None,
    onEmptySearch=None,
):
    state = load_social_people_state()
    status = state["status"]
    title_bar = pr.Panel(
        style=pr.Style(
            width="100%", height=16.0, marginBottom=4.0,
            alignItems=pr.AlignItems.center, justifyContent=pr.JustifyContent.center, flexShrink=0,
        ),
        children=[
            pr.Image(color=palette_color("border_dark"), style=pr.Style(position=pr.Position.absolute, left=0, right=0, top=0, bottom=0, zIndex=1)),
            OreText(content="玩家", variant="title", align=pr.TextAlignment.center, style=pr.Style(zIndex=2)),
        ],
    )
    if status != "ready":
        return pr.Panel(
            key="people-tab-test-id",
            style=pr.Style(width="100%", height="100%", paddingHorizontal=4.0, paddingTop=4.0, paddingBottom=8.0, flexDirection=pr.FlexDirection.column),
            children=[title_bar, _build_people_status_body(status, onEmptySearch)],
        )

    all_friends = state["all_friends"]
    total_online = len(state["online"])
    total_offline = len(state["offline"])
    page_size = 15
    total_pages = max(1, (len(all_friends) + page_size - 1) // page_size)
    safe_page = max(0, min(total_pages - 1, int(pageIdx)))
    start_i = safe_page * page_size
    page_slice = all_friends[start_i:start_i + page_size]
    page_online = [f for f in page_slice if f["isCurrentlyPlaying"]]
    page_offline = [f for f in page_slice if not f["isCurrentlyPlaying"]]

    list_rows = [
        _build_social_player_card(
            state["self_profile"], 0,
            {"is_self": True, "overlap": False, "on_profile": onProfileClick},
        ),
    ]
    g_idx = start_i
    if page_online:
        list_rows.append(_build_social_sec_bar(
            "在线 (%d)" % total_online,
            (160.0 / 255.0, 224.0 / 255.0, 129.0 / 255.0, 1.0),
            palette_color("text_dark"),
            margin_top=4.0,
        ))
        for i, p in enumerate(page_online):
            list_rows.append(_build_social_player_card(
                p, g_idx,
                {"is_self": False, "overlap": i > 0, "on_profile": onProfileClick, "on_open_menu": onOpenFriendMenu},
            ))
            g_idx += 1
    if page_offline:
        list_rows.append(_build_social_sec_bar(
            "离线 (%d)" % total_offline,
            (208.0 / 255.0, 209.0 / 255.0, 212.0 / 255.0, 1.0),
            palette_color("text_dark"),
            margin_top=4.0,
        ))
        for i, p in enumerate(page_offline):
            list_rows.append(_build_social_player_card(
                p, g_idx,
                {"is_self": False, "overlap": i > 0, "on_profile": onProfileClick, "on_open_menu": onOpenFriendMenu},
            ))
            g_idx += 1

    notif_opts = get_runtime_context("vanilla.notificationOptions") or {}
    show_ftue = (
        (not ftueDismissed)
        and (not bool(notif_opts.get("doNotShowFriendsListFTUE", False)))
        and safe_page == 0
        and len(page_online) >= 1
        and bool(compute_friend_menu_groups(page_online[0]))
        and len(all_friends) <= 6
    )

    if len(page_slice) > 5:
        rows_container = OreScrollView(
            key="social_people_sv",
            alwaysShowScrollbar=False,
            style=pr.Style(width="100%", flexGrow=1, flexShrink=1, flexBasis=0),
            contentStyle=pr.Style(width="100%", flexDirection=pr.FlexDirection.column),
            children=list_rows,
        )
        body_children = [title_bar, rows_container]
    else:
        body_children = [title_bar] + list_rows
    if total_pages > 1:
        body_children.append(_build_people_pagination(safe_page, total_pages, onPageChange))
    if show_ftue:
        body_children.append(_build_ftue_coachmark())

    return pr.Panel(
        key="people-tab-test-id",
        style=pr.Style(width="100%", height="100%", paddingHorizontal=4.0, paddingTop=4.0, paddingBottom=8.0, flexDirection=pr.FlexDirection.column),
        children=body_children,
    )


@pr.Component
def _BouncingInviteWrap(children=None, visible=True):
    """Official Bedrock 1.26.71 `aa5514` (`invite-item`) 2s-delayed 2100ms infinite subtle bounce."""
    wrap_ref = pr.use_ref(None)
    start_ref = pr.use_ref(time.time())
    last_y_ref = pr.use_ref(0.0)
    prev_active_ref = pr.use_ref(False)
    active = bool(visible) and are_animations_enabled() and is_runtime_event_ready()
    if active and (not prev_active_ref.current):
        start_ref.current = time.time()
    prev_active_ref.current = active

    def _reset_when_hidden():
        if not active:
            ctrl = wrap_ref.current
            if ctrl is not None and hasattr(ctrl, "SetPosition") and abs(last_y_ref.current) > 1e-4:
                last_y_ref.current = 0.0
                ctrl.SetPosition((0.0, 0.0))
                mark_native_dirty()
        return None

    pr.use_effect(_reset_when_hidden, (active,))

    def _on_tick(now):
        ctrl = wrap_ref.current
        if ctrl is None or not hasattr(ctrl, "SetPosition"):
            return
        elapsed_ms = (float(now) - start_ref.current) * 1000.0
        if elapsed_ms < INVITE_BOUNCE_DELAY_MS:
            dy = 0.0
        else:
            frac = ((elapsed_ms - INVITE_BOUNCE_DELAY_MS) % INVITE_BOUNCE_PERIOD_MS) / INVITE_BOUNCE_PERIOD_MS
            dy = eval_invite_bounce(frac, height_px=12.0)
        if abs(dy - last_y_ref.current) > 0.02:
            last_y_ref.current = dy
            ctrl.SetPosition((0.0, float(dy)))
            mark_native_dirty()

    fn = getattr(pr, "use_animation_frame", None)
    if fn is None:
        fn = getattr(getattr(pr, "hooks", None), "use_animation_frame", None)
    if callable(fn):
        fn(_on_tick, active=active)

    return pr.Panel(
        style=pr.Style(width="100%", alignItems=pr.AlignItems.center, flexShrink=0),
        children=pr.Panel(
            key="invite_bounce_wrap",
            ref=wrap_ref,
            style=pr.Style(width="100%", alignItems=pr.AlignItems.center, flexShrink=0),
            children=children,
        ),
    )


@pr.Component
def _SocialPartyPane(onCreateParty=None, bounceActive=True):
    return pr.Panel(
        key="party-tab-test-id",
        style=pr.Style(width="100%", height="100%", flexDirection=pr.FlexDirection.column),
        children=[
            pr.Panel(
                style=pr.Style(width="100%", height=16.0, alignItems=pr.AlignItems.center, justifyContent=pr.JustifyContent.center, flexShrink=0),
                children=[
                    pr.Image(color=palette_color("border_dark"), style=pr.Style(position=pr.Position.absolute, left=0, right=0, top=0, bottom=0, zIndex=1)),
                    OreText(content="派对", variant="title", align=pr.TextAlignment.center, style=pr.Style(zIndex=2)),
                ],
            ),
            pr.Panel(
                style=pr.Style(
                    width="100%", flexGrow=1, flexShrink=1,
                    flexDirection=pr.FlexDirection.column,
                    alignItems=pr.AlignItems.center,
                    justifyContent=pr.JustifyContent.center,
                    gap=8.0,
                ),
                children=[
                    OreText(content="无可加入派对", variant="row_title", align=pr.TextAlignment.center),
                    OreAssetImage(src="hbui/parties_empty", width=130.0, height=45.0, fit="fill", smooth=True, style=pr.Style(flexShrink=0)),
                    _BouncingInviteWrap(
                        visible=bool(bounceActive),
                        children=OreButton(
                            key="party_create_btn",
                            label="创建队伍",
                            role="secondary",
                            icon="hbui/iconpartyinvitewhite",
                            iconColor=palette_color("black"),
                            iconSize=12.0,
                            onClick=onCreateParty,
                            style=pr.Style(minWidth=71.0, paddingLeft=8.0, paddingRight=8.0),
                        ),
                    ),
                ],
            ),
        ],
    )


@pr.Component
def _SocialLegacyBody(onAddFriends=None, onProfileClick=None):
    """Legacy Friends Drawer (`vanilla.parties=false`) without friend options buttons."""
    state = load_social_people_state()
    rows = [
        OreButton(
            key="friends-drawer-add-friends-button",
            testId="friends-drawer-add-friends-button",
            label="添加好友",
            role="secondary",
            fullWidth=True,
            onClick=onAddFriends,
            style=pr.Style(marginBottom=6.0),
        ),
    ]
    for i, p in enumerate(state["all_friends"]):
        rows.append(_build_social_player_card(
            p, i,
            {"is_self": False, "overlap": i > 0, "show_options": False, "on_profile": onProfileClick},
        ))
    return pr.Panel(
        key="legacy_friends_body",
        style=pr.Style(width="100%", height="100%", padding=4.0, flexDirection=pr.FlexDirection.column),
        children=rows,
    )


@pr.Component
def _SocialDrawerBody(
    socialTab="people",
    drawerOpen=True,
    pageIdx=0,
    onPageChange=None,
    ftueDismissed=False,
    onOpenFriendMenu=None,
    onProfileClick=None,
    onEmptySearch=None,
    onCreateParty=None,
):
    is_party = (socialTab == "party")
    return pr.Panel(
        key="social_tab_stack",
        style=pr.Style(width="100%", height="100%"),
        children=[
            pr.Panel(
                key="social_tab_people_pane",
                _oreStaticShell=True,
                _oreFrozenHidden=is_party,
                style=pr.Style(position=pr.Position.absolute, left=0.0, top=0.0, right=0.0, bottom=0.0, visible=(not is_party)),
                children=_SocialPeoplePane(
                    pageIdx=pageIdx,
                    onPageChange=onPageChange,
                    ftueDismissed=ftueDismissed,
                    onOpenFriendMenu=onOpenFriendMenu,
                    onProfileClick=onProfileClick,
                    onEmptySearch=onEmptySearch,
                ),
            ),
            pr.Panel(
                key="social_tab_party_pane",
                _oreStaticShell=True,
                _oreFrozenHidden=(not is_party),
                style=pr.Style(position=pr.Position.absolute, left=0.0, top=0.0, right=0.0, bottom=0.0, visible=is_party),
                children=_SocialPartyPane(onCreateParty=onCreateParty, bounceActive=(bool(drawerOpen) and is_party)),
            ),
        ],
    )


_THUMB_CHOICES = (
    ("id://world-1", "翡翠山谷"),
    ("id://world-2", "红石工坊"),
    ("id://world-3", "下界要塞"),
    ("id://world-4", "局域网建筑"),
)

_SIMDIST_COUNTS = (4, 6, 8, 10, 12)


def _build_modal_option_row(key_id, label, icon_tid, on_click, **opts):
    show_bottom_line = bool(opts.get("showBottomLine", True))
    pad_x = float(opts.get("padX", 6.0))
    gap = float(opts.get("gap", 4.0))
    icon_src = get_texture_path(icon_tid) if icon_tid else None
    row_items = []
    if icon_src:
        row_items.append(pr.Image(src=icon_src, style=pr.Style(width=12.0, height=12.0, flexShrink=0)))
    row_items.append(OreText(content=label, variant="row_title", singleLine=True))
    children = [
        pr.Panel(
            style=pr.Style(
                width="100%", height="100%", paddingHorizontal=pad_x, paddingTop=1.0,
                flexDirection=pr.FlexDirection.row, alignItems=pr.AlignItems.center, gap=gap,
            ),
            children=row_items,
        ),
    ]
    if show_bottom_line:
        children.append(
            pr.Image(
                color=rgba_to_color((140.0 / 255.0, 141.0 / 255.0, 144.0 / 255.0, 1.0)),
                style=pr.Style(position=pr.Position.absolute, left=0, right=0, bottom=0, height=1.0, zIndex=3),
            )
        )
    return NativeOrePressable(
        key=key_id,
        skinPrefix="modal_option",
        pressOffset=0.0,
        sound="random.click",
        onClick=on_click,
        style=pr.Style(width="100%", height=24.0, flexShrink=0),
        children=pr.Panel(style=pr.Style(width="100%", height="100%"), children=children),
    )


def _build_thumb_modal(preview_uri, on_close, on_pick, on_open_picker=None):
    cur_uris = [u for u, _lbl in _THUMB_CHOICES]
    cur_idx = cur_uris.index(preview_uri) if preview_uri in cur_uris else 1
    next_uri = cur_uris[(cur_idx + 1) % len(cur_uris)]
    on_change = on_open_picker if callable(on_open_picker) else partial(on_pick, next_uri)
    return OreModal(
        open=True,
        title="世界缩略图",
        titleVariant="row_title",
        width=238.0,
        bodyPadding=0.0,
        onClose=on_close,
        children=pr.Panel(
            style=pr.Style(width="100%", flexDirection=pr.FlexDirection.column),
            children=[
                _build_modal_option_row(
                    "th_change", "更改缩略图",
                    "hbui/edit-image_0_5x_icon-04c02ff58e0e420d605995520c58ea34",
                    on_change,
                    showBottomLine=False, padX=9.0, gap=4.0,
                ),
                _build_modal_option_row(
                    "th_reset", "重置为默认值",
                    "hbui/reset_0_5x_icon-4fc2a8ff6f440b4d14293bb8e833a1bc",
                    partial(on_pick, "id://world-2"),
                    showBottomLine=False, padX=9.0, gap=4.0,
                ),
                pr.Image(
                    color=rgba_to_color((140.0 / 255.0, 141.0 / 255.0, 144.0 / 255.0, 1.0)),
                    style=pr.Style(width="100%", height=1.0, flexShrink=0),
                ),
            ],
        ),
    )


def _build_simdist_trigger(distance, on_open):
    lip = LAYOUT["button_bevel_bottom"]
    ink = palette_color("text_dark")
    scale_i = int(round(get_gui_scale()))
    pr_right = (9.0 - 1.0 / 3.0) if scale_i == 3 else 9.0
    chev_mt = (2.0 + 2.0 / 3.0) if scale_i == 3 else 2.0
    return NativeOrePressable(
        skinPrefix="btn_secondary",
        disabled=False,
        pressOffset=lip,
        sound="random.click",
        onClick=on_open,
        style=pr.Style(width="100%", height=25.0, flexShrink=0),
        children=pr.Panel(
            style=pr.Style(
                width="100%", height="100%", paddingLeft=8.0, paddingRight=pr_right, paddingBottom=lip,
                flexDirection=pr.FlexDirection.row, alignItems=pr.AlignItems.center,
                justifyContent=pr.JustifyContent.space_between, gap=4.0,
            ),
            children=[
                OreText(content="%d 个区块" % distance, variant="button", color=ink, ellipsis=True, style=pr.Style(flexGrow=1, flexShrink=1)),
                OreIcon(name="ChevronDown", size=12.0, color=ink, style=pr.Style(marginTop=chev_mt)),
            ],
        ),
    )


def _build_simdist_rows(distance, on_pick):
    ink = palette_color("white")
    chk_src = get_texture_path("hbui/checkmark_0_5x_icon-3a1f3dd3866716c7bc33ad20204c68ca")
    chk_top = 0.5 / get_gui_scale()
    rows = []
    for idx, count in enumerate(_SIMDIST_COUNTS):
        rows.append(
            NativeOrePressable(
                key="sd_opt_" + str(idx),
                skinPrefix="modal_option",
                pressOffset=0.0,
                sound="random.click",
                onClick=partial(on_pick, count),
                style=pr.Style(width="100%", height=24.0, flexShrink=0),
                children=pr.Panel(
                    style=pr.Style(
                        width="100%", height="100%", paddingLeft=9.0, paddingRight=9.0, paddingTop=1.0,
                        flexDirection=pr.FlexDirection.row, alignItems=pr.AlignItems.center,
                        justifyContent=pr.JustifyContent.space_between, gap=4.0,
                    ),
                    children=[
                        OreText(content="%d 个区块" % count, variant="button", color=ink, ellipsis=True, style=pr.Style(flexGrow=1, flexShrink=1)),
                        pr.Image(src=chk_src, color=ink, style=pr.Style(width=8.0, height=6.0, top=chk_top, flexShrink=0, visible=(count == distance))),
                    ],
                ),
            )
        )
    rows.append(pr.Image(color=resolve_semantic_color("neutral60", "border", emphasis="dimmest"), style=pr.Style(width="100%", height=1, flexShrink=0)))
    return rows


@pr.Component
def _KeepMountedSimDistModal(open=False, store=None, onClose=None):
    """Persistent zero-relayout ModalMenu for `模拟距离` (`visible` toggle, `0` layout_tree on open!)."""
    is_open = bool(open)
    keep_mounted = (is_page_cache_eager_preload() or is_page_cache_incremental_preload()) and (not is_oracle_mode())
    distance, set_distance = pr.use_state(lambda: int(store.state["adv"].get("simulationDistance", 8)))

    def _sub_dist():
        return store.subscribe(
            ("adv", "simulationDistance"),
            lambda: set_distance(int(store.state["adv"].get("simulationDistance", 8))),
        )

    pr.use_effect(_sub_dist, (store,))

    def _sync_esc():
        if is_open:
            return partial(pop_dropdown_dismiss, push_dropdown_dismiss(onClose))
        return None

    pr.use_effect(_sync_esc, (is_open, onClose))
    if (not is_open) and (not keep_mounted):
        return None

    def _pick(cnt):
        if callable(onClose):
            onClose()
        store.mutate(("adv", "simulationDistance"), cnt)

    sw, sh = get_screen_size()
    width = min(238.0, sw)
    height = min(28.0 + 24.0 * len(_SIMDIST_COUNTS), sh)
    return pr.Panel(
        key="social_tab_simdist_modal",
        _oreStaticShell=True,
        _oreFrozenHidden=(not is_open),
        style=pr.Style(position=pr.Position.absolute, left=0.0, top=0.0, width="100%", height="100%", zIndex=LAYERS["dropdown"], visible=is_open),
        children=[
            pr.Image(color=resolve_semantic_color("neutral", "overlay"), style=pr.Style(position=pr.Position.absolute, left=0, top=0, right=0, bottom=0, zIndex=1)),
            OreTouchShield(bounds=(0, 0, sw, sh), onPress=onClose, zIndex=2),
            pr.Panel(
                key="dd_modal",
                style=pr.Style(position=pr.Position.absolute, left=(sw - width) * 0.5, top=(sh - height) * 0.5, width=width, height=height, zIndex=3),
                children=[
                    pr.Image(color=palette_color("border_dark"), style=pr.Style(position=pr.Position.absolute, left=0, top=0, right=0, bottom=0)),
                    pr.Panel(
                        style=pr.Style(width="100%", height="100%", padding=1),
                        children=[
                            build_modal_menu_header("模拟距离", onClose),
                            pr.Panel(style=pr.Style(height=1, flexShrink=0)),
                            pr.Panel(style=pr.Style(width="100%", flexShrink=0), children=_build_simdist_rows(distance, _pick)),
                        ],
                    ),
                ],
            ),
        ],
    )


def _use_gamertag_copy_throttle(social_open):
    """Official Bedrock `hbui.AddFriendSideMenu.gamertagCopied` 3000ms throttled copy handler."""
    last_ts_ref = pr.use_ref(None)

    def _reset_on_close():
        if not social_open:
            last_ts_ref.current = None
        return None

    pr.use_effect(_reset_on_close, (social_open,))

    def _on_copy():
        now = time.time()
        last_ts = last_ts_ref.current
        if last_ts is not None and (now - last_ts) < 3.0:
            return
        last_ts_ref.current = now
        queue_snackbar("玩家代号已复制")

    return pr.use_callback(_on_copy, ())


@pr.Component
def _EditWorldSocialHost(socialBus=None, hasOuterModal=False, mut=None, onOpenChange=None):
    """Self-contained overlay host for Social Drawer, Friend Options, Remove Confirm & Report."""
    _ = mut
    social_open, set_social_open = pr.use_state(False)
    social_tab, set_social_tab = pr.use_state("people")
    friend_menu, set_friend_menu = pr.use_state(None)
    remove_confirm, set_remove_confirm = pr.use_state(None)
    report_target, set_report_target = pr.use_state(None)
    page_idx, set_page_idx = pr.use_state(0)
    ftue_dismissed, set_ftue_dismissed = pr.use_state(False)
    base_route_ref = pr.use_ref("")
    drawer_route_ref = pr.use_ref("")

    def _set_open_with_route(next_open):
        want = bool(next_open)
        if want:
            base = _strip_social_query(get_current_route())
            base_route_ref.current = base
            def_tab = get_default_social_tab()
            set_social_tab(def_tab)
            set_page_idx(0)
            set_friend_menu(None)
            set_remove_confirm(None)
            set_report_target(None)
            set_social_open(True)
            if callable(onOpenChange):
                onOpenChange(True)
            if not is_legacy_social_drawer():
                dr = _build_social_route(base, def_tab)
                drawer_route_ref.current = dr
                if dr:
                    set_current_route(dr, replace=False)
        else:
            set_social_open(False)
            if callable(onOpenChange):
                onOpenChange(False)
            set_friend_menu(None)
            set_remove_confirm(None)
            set_report_target(None)
            if base_route_ref.current:
                set_current_route(base_route_ref.current, replace=True)

    def _switch_tab(next_tab):
        set_social_tab(next_tab)
        set_page_idx(0)
        if base_route_ref.current and (not is_legacy_social_drawer()):
            dr = _build_social_route(base_route_ref.current, next_tab)
            drawer_route_ref.current = dr
            set_current_route(dr, replace=True)

    if socialBus is not None:
        socialBus.current = {
            "set_open": _set_open_with_route,
            "set_tab": _switch_tab,
            "set_friend_menu": set_friend_menu,
        }

    on_copy_gamertag = _use_gamertag_copy_throttle(social_open)

    def _open_friend_menu(player):
        set_ftue_dismissed(True)
        set_friend_menu(dict(player))

    def _on_friend_item(player, item):
        kind, payload = dispatch_friend_menu_action(player, item)
        if kind == "noop":
            return
        set_friend_menu(None)
        if kind == "close_toast":
            queue_snackbar(coerce_utf8_bytes(payload))
        elif kind == "confirm_remove":
            set_remove_confirm(payload)
        elif kind == "open_report":
            set_report_target(payload)
            set_current_route(payload["route"], replace=False)

    def _on_confirm_remove(player):
        xuid = coerce_utf8_bytes(player.get("xuid", ""))
        gtag = coerce_utf8_bytes(player.get("gamertag") or player.get("gamerTag") or "Player")
        record_host_call("vanilla.partyCommands", "removeMember", xuid, False)
        set_remove_confirm(None)
        queue_snackbar("已从派对中移除: " + gtag)

    def _on_cancel_report():
        set_report_target(None)
        if drawer_route_ref.current:
            set_current_route(drawer_route_ref.current, replace=True)

    def _on_submit_report(player, _comment):
        gtag = coerce_utf8_bytes(player.get("gamertag") or player.get("gamerTag") or "Player")
        set_report_target(None)
        if drawer_route_ref.current:
            set_current_route(drawer_route_ref.current, replace=True)
        queue_snackbar("已提交举报: " + gtag)

    def _on_profile_click(player, is_self):
        if is_self:
            on_copy_gamertag()
        xuid = coerce_utf8_bytes(player.get("xuid", ""))
        pid = coerce_utf8_bytes(player.get("platformId", ""))
        if xuid:
            set_current_route("/profile/overview?xuid=" + xuid, replace=False)
        elif pid:
            set_current_route("/profile/overview?platformId=" + pid, replace=False)
        if not is_self:
            gtag = coerce_utf8_bytes(player.get("gamertag") or player.get("gamerTag") or "Player")
            queue_snackbar("查看玩家: " + gtag)

    def _on_search_people():
        set_current_route("/add-friend/true", replace=False)
        queue_snackbar("搜索人员")

    def _on_empty_search():
        set_current_route("/add-friend", replace=False)
        queue_snackbar("搜索玩家")

    def _on_create_party():
        record_host_call("vanilla.partyCommands", "createParty")
        set_current_route("/create-party", replace=False)
        queue_snackbar("正在创建派对...")

    close_drawer = partial(_set_open_with_route, False)
    close_friend = partial(set_friend_menu, None)
    legacy = is_legacy_social_drawer()
    has_modal = (friend_menu is not None) or (remove_confirm is not None) or (report_target is not None) or bool(hasOuterModal)

    if legacy:
        drawer_el = OreDrawer(
            key="edit_world_social_drawer",
            open=bool(social_open),
            title="好友",
            keepMounted=True,
            width=188.0,
            flatShell=True,
            darkBody=True,
            bottomStrip=True,
            companionBarHeight=22.0,
            scrollable=False,
            bodyPadding=0.0,
            onClose=close_drawer,
            children=_SocialLegacyBody(onAddFriends=_on_empty_search, onProfileClick=_on_profile_click),
        )
    else:
        hdr_search = _build_social_search_btn(_on_search_people)
        sub_tabs = _build_social_sub_tabs(social_tab, _switch_tab, show_key_hints=(not has_modal))
        social_body = _SocialDrawerBody(
            socialTab=social_tab,
            drawerOpen=bool(social_open),
            pageIdx=page_idx,
            onPageChange=set_page_idx,
            ftueDismissed=ftue_dismissed,
            onOpenFriendMenu=_open_friend_menu,
            onProfileClick=_on_profile_click,
            onEmptySearch=_on_empty_search,
            onCreateParty=_on_create_party,
        )
        drawer_el = OreDrawer(
            key="edit_world_social_drawer",
            open=bool(social_open),
            title="搜索人员",
            keepMounted=True,
            width=188.0,
            headerHeight=32.0,
            headerContent=hdr_search,
            closeButtonBox=True,
            subHeader=sub_tabs,
            subHeaderDivider=False,
            subHeaderPadding=4.0,
            flatShell=True,
            darkBody=True,
            bottomStrip=True,
            companionBarHeight=22.0,
            scrollable=False,
            bodyPadding=0.0,
            onClose=close_drawer,
            children=social_body,
        )

    out = [
        drawer_el,
        _KeepMountedFriendModal(key="ew_friend_modal", friendMenu=friend_menu, onClose=close_friend, onAction=_on_friend_item),
        _RemovePartyMemberModal(key="ew_remove_member_modal", player=remove_confirm, onConfirm=_on_confirm_remove, onCancel=partial(set_remove_confirm, None)),
        _PlayerReportOverlay(key="ew_report_overlay", reportTarget=report_target, onCancel=_on_cancel_report, onSubmit=_on_submit_report),
    ]
    return pr.Panel(
        style=pr.Style(position=pr.Position.absolute, left=0.0, top=0.0, right=0.0, bottom=0.0, zIndex=300),
        children=out,
    )
