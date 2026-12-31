# -*- coding: utf-8 -*-
# pylint: disable=unexpected-keyword-arg,E1123
"""Isolated Social Drawer & Friend Options overlay host for `EditWorldTemplate` (Python 2.7).

Extracted from `worlds_edit.py` so Social Drawer state transitions remain strictly decoupled
from the 7 preloaded EditWorld pages and keep module sizes compact.
"""

from functools import partial
import time

from ..components import (
    BevelBox,
    OreButton,
    OreDrawer,
    OreIcon,
    OreImage,
    OreModal,
    OreTabBar,
    OreText,
    PlayerAvatar,
)
from ..components.button import CloseButton
from ..core import (
    INVITE_BOUNCE_DELAY_MS,
    INVITE_BOUNCE_PERIOD_MS,
    NativeOrePressable,
    OreAssetImage,
    are_animations_enabled,
    eval_invite_bounce,
    get_pyreact,
    mark_native_dirty,
    palette_color,
    queue_snackbar,
    rgba_to_color,
)
from ..core._page_cache import (
    coerce_utf8_bytes,
    is_page_cache_eager_preload,
    is_page_cache_incremental_preload,
)
from ..core._portal import (
    pop_dropdown_dismiss,
    pop_modal_dismiss,
    push_dropdown_dismiss,
    push_modal_dismiss,
)
from ..core._shield import OreTouchShield
from ..core.metrics import get_gui_scale, get_screen_size, is_oracle_mode
from ..core.pyreact_bridge import is_runtime_event_ready
from ..core.theme import resolve_semantic_color
from ..tokens.assets_catalog import get_texture_path
from ..tokens.harness_fixtures import get_fixture
from ..tokens.spacing import LAYERS, LAYOUT
from ..tokens.typography import get_typography_spec

pr = get_pyreact()

_FRIEND_OPTION_GROUPS = (
    (("add_friend", "添加好友"),),
    (("invite_party", "邀请加入派对"),),
    (("mute", "静音"), ("block", "拉黑"), ("report", "举报")),
)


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


def _build_social_player_main_btn(info, on_click):
    btn_kwargs = {
        "skinPrefix": "pack_cell",
        "pressOffset": 0.0,
        "sound": "random.click",
        "onClick": on_click,
        "style": pr.Style(flexGrow=1, flexShrink=1, flexBasis=0, height=34.0),
    }
    if info["is_self"]:
        btn_kwargs["key"] = "copy_gamertag"
    return NativeOrePressable(
        children=pr.Panel(
            style=pr.Style(width="100%", height="100%", paddingHorizontal=4.0,
                           flexDirection=pr.FlexDirection.row, alignItems=pr.AlignItems.center, gap=4.0),
            children=[
                _build_social_avatar(info["is_online"], info["is_fav"]),
                pr.Panel(
                    style=pr.Style(flexGrow=1, flexShrink=1, flexDirection=pr.FlexDirection.column, gap=0.0),
                    children=[
                        OreText(content=info["label"], variant="row_title", singleLine=True, ellipsis=True),
                        OreText(content=info["pres_txt"], variant="body", color=palette_color("secondary_grey"), singleLine=True, ellipsis=True),
                    ],
                ),
            ],
        ),
        **btn_kwargs
    )


def _build_social_player_card(p, idx, mut, cfg=None):
    cfg = cfg or {}
    is_self = bool(cfg.get("is_self", False))
    overlap = bool(cfg.get("overlap", False))
    on_copy = cfg.get("on_copy")
    gtag = coerce_utf8_bytes(p.get("gamertag", "Player"))
    is_online = bool(is_self or p.get("isCurrentlyPlaying"))
    opts_src = get_texture_path("hbui/options_0_5x_icon-3d0c4db8bc1a5e6efbeb6d205eb54713")
    info = {
        "is_self": is_self,
        "is_online": is_online,
        "is_fav": (not is_self) and int(p.get("favoriteStatus", 0) or 0) == 1,
        "label": (gtag + " （你）") if is_self else gtag,
        "pres_txt": p.get("presenceMessage") or ("正在游玩 Minecraft" if is_online else "离线"),
    }
    on_click = on_copy if (is_self and callable(on_copy)) else partial(mut, "_toast", "查看玩家: " + gtag)
    inner_row = [_build_social_player_main_btn(info, on_click)]
    if not is_self:
        inner_row.append(
            NativeOrePressable(
                key="fr_opts_%s_%d" % ("on" if is_online else "off", idx),
                skinPrefix="pack_cell", pressOffset=0.0, sound="random.click",
                onClick=partial(mut, "_friend_menu", p),
                style=pr.Style(width=34.0, height=34.0, flexShrink=0),
                children=pr.Panel(
                    style=pr.Style(width="100%", height="100%", alignItems=pr.AlignItems.center, justifyContent=pr.JustifyContent.center),
                    children=pr.Image(src=opts_src, style=pr.Style(width=2.0, height=8.0)) if opts_src else None,
                ),
            )
        )
    return pr.Panel(
        key="fr_%s_%d" % ("self" if is_self else ("on" if is_online else "off"), idx),
        style=pr.Style(width="100%", height=36.0, marginTop=-1.0 if overlap else 0.0, flexShrink=0),
        children=[
            pr.Image(color=palette_color("border_dark"),
                     style=pr.Style(position=pr.Position.absolute, left=0, top=0, right=0, bottom=0, zIndex=1)),
            pr.Panel(
                style=pr.Style(position=pr.Position.absolute, left=1.0, top=1.0, right=1.0, bottom=1.0,
                               flexDirection=pr.FlexDirection.row, zIndex=2),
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
            pr.Image(color=bd_col,
                     style=pr.Style(position=pr.Position.absolute, left=0.0, right=0.0, top=10.0, height=5.0, zIndex=1)),
            pr.Image(color=bar_col,
                     style=pr.Style(position=pr.Position.absolute, left=1.0, right=1.0, top=11.0, height=3.0, zIndex=1)),
            pr.Panel(
                style=pr.Style(height=14.0, alignSelf=pr.AlignSelf.flex_start, zIndex=2),
                children=[
                    pr.Image(color=bd_col,
                             style=pr.Style(position=pr.Position.absolute, left=0.0, top=0.0, right=0.0, height=11.0, zIndex=1)),
                    pr.Image(color=bd_col,
                             style=pr.Style(position=pr.Position.absolute, left=0.0, top=0.0, bottom=0.0, width=1.0, zIndex=1)),
                    pr.Image(color=bar_col,
                             style=pr.Style(position=pr.Position.absolute, left=1.0, top=1.0, right=1.0, height=10.0, zIndex=2)),
                    pr.Image(color=bar_col,
                             style=pr.Style(position=pr.Position.absolute, left=1.0, top=11.0, right=0.0, bottom=0.0, zIndex=2)),
                    pr.Panel(
                        style=pr.Style(height=14.0, paddingLeft=5.0, paddingRight=4.5, paddingTop=2.0, zIndex=3),
                        children=OreText(content=title, variant="body", color=text_col, singleLine=True),
                    ),
                ],
            ),
        ],
    )


def _build_social_search_btn(mut):
    search_src = get_texture_path("hbui/magnifying-glass_0_5x_icon-941c198c21242dfff5f5885019680016")
    return NativeOrePressable(
        skins={"default": "transparent", "hover": "transparent", "pressed": "transparent", "disabled": "transparent"},
        pressOffset=0.0,
        sound="random.click",
        onClick=partial(mut, "_toast", "搜索玩家"),
        style=pr.Style(flexGrow=1, flexShrink=1, height=24.0),
        children=pr.Panel(
            style=pr.Style(width="100%", height="100%"),
            children=[
                pr.Image(color=palette_color("border_dark"),
                         style=pr.Style(position=pr.Position.absolute, left=0, right=0, top=0, bottom=0, zIndex=1)),
                pr.Image(color=rgba_to_color((36.0 / 255.0, 36.0 / 255.0, 37.0 / 255.0, 1.0)),
                         style=pr.Style(position=pr.Position.absolute, left=1.0, right=1.0, top=1.0, height=2.0, zIndex=1)),
                pr.Image(color=palette_color("bg_dark"),
                         style=pr.Style(position=pr.Position.absolute, left=1.0, right=1.0, top=3.0, bottom=1.0, zIndex=1)),
                pr.Panel(
                    style=pr.Style(width="100%", height="100%", paddingHorizontal=7.0,
                                   flexDirection=pr.FlexDirection.row, alignItems=pr.AlignItems.center, gap=4.0, zIndex=2),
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
            {"key": "people", "label": "", "iconSrc": people_src, "iconOffsetLeft": 0.5},
            {"key": "party", "label": "", "iconSrc": party_src, "iconWidth": 10.0, "iconHeight": 9.0},
        ],
        activeKey=social_tab,
        onChange=on_tab_change,
        showKeyHints=bool(show_key_hints),
        overlayHints=True,
        iconSize=10.0,
        style=pr.Style(width="100%", height=24.0),
    )


@pr.Component
def _SocialPeoplePane(mut=None, onCopyGamertag=None):
    social = get_fixture("friends_social_zh") or {}
    raw_profiles = ((social.get("playerProfile") or {}).get("playerProfiles") or [])
    profiles = [p.get("data") or {} for p in raw_profiles if isinstance(p, dict) and p.get("data")]
    self_prof = [p for p in profiles if not p.get("isFriend")]
    online_friends = [p for p in profiles if p.get("isFriend") and p.get("isCurrentlyPlaying")]
    offline_friends = [p for p in profiles if p.get("isFriend") and not p.get("isCurrentlyPlaying")]

    list_rows = []
    for i, p in enumerate(self_prof[:1]):
        list_rows.append(_build_social_player_card(p, i, mut, {"is_self": True, "overlap": False, "on_copy": onCopyGamertag}))
    if online_friends:
        list_rows.append(_build_social_sec_bar(
            "在线 (%d)" % len(online_friends),
            (160.0 / 255.0, 224.0 / 255.0, 129.0 / 255.0, 1.0),
            palette_color("text_dark"),
            margin_top=4.0,
        ))
        for i, p in enumerate(online_friends):
            list_rows.append(_build_social_player_card(p, i, mut, {"is_self": False, "overlap": i > 0}))
    if offline_friends:
        list_rows.append(_build_social_sec_bar(
            "离线 (%d)" % len(offline_friends),
            (208.0 / 255.0, 209.0 / 255.0, 212.0 / 255.0, 1.0),
            palette_color("text_dark"),
            margin_top=4.0,
        ))
        for i, p in enumerate(offline_friends):
            list_rows.append(_build_social_player_card(p, i, mut, {"is_self": False, "overlap": i > 0}))
    return pr.Panel(
        style=pr.Style(width="100%", height="100%", paddingHorizontal=4.0, paddingTop=4.0, paddingBottom=8.0,
                       flexDirection=pr.FlexDirection.column),
        children=[
            pr.Panel(
                style=pr.Style(width="100%", height=16.0, marginBottom=4.0,
                               alignItems=pr.AlignItems.center, justifyContent=pr.JustifyContent.center, flexShrink=0),
                children=[
                    pr.Image(color=palette_color("border_dark"),
                             style=pr.Style(position=pr.Position.absolute, left=0, right=0, top=0, bottom=0, zIndex=1)),
                    OreText(content="玩家", variant="title", align=pr.TextAlignment.center, style=pr.Style(zIndex=2)),
                ],
            ),
        ] + list_rows,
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
def _SocialPartyPane(mut=None, bounceActive=True):
    return pr.Panel(
        style=pr.Style(width="100%", height="100%", flexDirection=pr.FlexDirection.column),
        children=[
            pr.Panel(
                style=pr.Style(width="100%", height=16.0,
                               alignItems=pr.AlignItems.center, justifyContent=pr.JustifyContent.center, flexShrink=0),
                children=[
                    pr.Image(color=palette_color("border_dark"),
                             style=pr.Style(position=pr.Position.absolute, left=0, right=0, top=0, bottom=0, zIndex=1)),
                    OreText(content="派对", variant="title", align=pr.TextAlignment.center, style=pr.Style(zIndex=2)),
                ],
            ),
            pr.Panel(
                style=pr.Style(width="100%", flexGrow=1, flexShrink=1,
                               flexDirection=pr.FlexDirection.column,
                               alignItems=pr.AlignItems.center,
                               justifyContent=pr.JustifyContent.center,
                               gap=8.0),
                children=[
                    OreText(content="无可加入派对", variant="row_title", align=pr.TextAlignment.center),
                    OreAssetImage(src="hbui/parties_empty", width=130.0, height=45.0, fit="fill", smooth=True, style=pr.Style(flexShrink=0)),
                    _BouncingInviteWrap(
                        visible=bool(bounceActive),
                        children=OreButton(
                            label="创建队伍",
                            role="secondary",
                            icon="hbui/iconpartyinvitewhite",
                            iconColor=palette_color("black"),
                            iconSize=12.0,
                            onClick=partial(mut, "_toast", "正在创建派对..."),
                            style=pr.Style(minWidth=71.0, paddingLeft=8.0, paddingRight=8.0),
                        )
                    ),
                ],
            ),
        ],
    )


@pr.Component
def _SocialDrawerBody(socialTab="people", drawerOpen=True, mut=None, onCopyGamertag=None):
    is_party = (socialTab == "party")
    # Keep BOTH People & Party tab panes permanently mounted and toggle via native `visible`
    # so People <-> Party switches trigger ZERO `layout_tree()` passes!
    return pr.Panel(
        key="social_tab_stack",
        style=pr.Style(width="100%", height="100%"),
        children=[
            pr.Panel(
                key="social_tab_people_pane",
                _oreStaticShell=True,
                _oreFrozenHidden=is_party,
                style=pr.Style(
                    position=pr.Position.absolute,
                    left=0.0,
                    top=0.0,
                    right=0.0,
                    bottom=0.0,
                    visible=(not is_party),
                ),
                children=_SocialPeoplePane(mut=mut, onCopyGamertag=onCopyGamertag),
            ),
            pr.Panel(
                key="social_tab_party_pane",
                _oreStaticShell=True,
                _oreFrozenHidden=(not is_party),
                style=pr.Style(
                    position=pr.Position.absolute,
                    left=0.0,
                    top=0.0,
                    right=0.0,
                    bottom=0.0,
                    visible=is_party,
                ),
                children=_SocialPartyPane(mut=mut, bounceActive=(bool(drawerOpen) and is_party)),
            ),
        ],
    )


def _build_friend_option_group(group_idx, entries, on_action):
    rows = []
    for act_k, act_lbl in entries:
        rows.append(
            NativeOrePressable(
                key="fopt_" + act_k,
                skinPrefix="modal_option",
                pressOffset=0.0,
                sound="random.click",
                onClick=partial(on_action, act_lbl),
                style=pr.Style(width="100%", height=24.0, flexShrink=0),
                children=pr.Panel(
                    style=pr.Style(width="100%", height="100%", paddingHorizontal=9.0,
                                   flexDirection=pr.FlexDirection.row, alignItems=pr.AlignItems.center),
                    children=OreText(content=act_lbl, variant="row_title", singleLine=True),
                ),
            )
        )
    rows.append(
        pr.Image(
            color=rgba_to_color((140.0 / 255.0, 141.0 / 255.0, 144.0 / 255.0, 1.0)),
            style=pr.Style(width="100%", height=1.0, flexShrink=0),
        )
    )
    return pr.Panel(
        key="fgrp_%d" % group_idx,
        style=pr.Style(width="100%", padding=1.0, flexDirection=pr.FlexDirection.column, flexShrink=0),
        children=[
            pr.Image(color=palette_color("border_dark"),
                     style=pr.Style(position=pr.Position.absolute, left=-1.0, top=-1.0, right=-1.0, bottom=-1.0, zIndex=1)),
            pr.Panel(style=pr.Style(width="100%", flexDirection=pr.FlexDirection.column, zIndex=2), children=rows),
        ],
    )


def _build_friend_modal_header(title_str, on_close):
    title_lh = float(get_typography_spec("row_title")["line_height"])
    return pr.Panel(
        style=pr.Style(width="100%", height=24.0, flexShrink=0),
        children=[
            pr.Panel(
                style=pr.Style(
                    width="100%",
                    height=24.0,
                    paddingHorizontal=4.0,
                    flexDirection=pr.FlexDirection.row,
                    alignItems=pr.AlignItems.center,
                    justifyContent=pr.JustifyContent.space_between,
                    zIndex=2,
                ),
                children=[
                    pr.Panel(style=pr.Style(width=20.0, height=20.0)),
                    OreText(
                        content=title_str,
                        variant="row_title",
                        color=palette_color("white"),
                        align=pr.TextAlignment.center,
                        singleLine=True,
                        style=pr.Style(width=190.0, height=title_lh),
                    ),
                    pr.Panel(
                        style=pr.Style(width=20.0, height=20.0, alignItems=pr.AlignItems.center, justifyContent=pr.JustifyContent.center),
                        children=CloseButton(
                            onClick=on_close, light=False, size=20.0,
                            style=pr.Style(position=pr.Position.absolute, left=1.0, top=1.0),
                        ),
                    ),
                ],
            ),
        ],
    )


def _build_friend_modal_dialog(title_str, on_close, f_groups):
    body = pr.Panel(
        style=pr.Style(width="100%", paddingHorizontal=1.0, paddingBottom=1.0, flexShrink=0),
        children=pr.Panel(
            style=pr.Style(width="100%", flexShrink=0),
            children=[
                pr.Image(color=rgba_to_color((91.0 / 255.0, 92.0 / 255.0, 92.0 / 255.0, 1.0)),
                         style=pr.Style(position=pr.Position.absolute, left=1.0, right=0, top=0, height=1.0, zIndex=1)),
                pr.Image(color=rgba_to_color((124.0 / 255.0, 124.0 / 255.0, 125.0 / 255.0, 1.0)),
                         style=pr.Style(position=pr.Position.absolute, left=0, top=0, width=1.0, height=1.0, zIndex=1)),
                pr.Image(color=palette_color("bg_dark"),
                         style=pr.Style(position=pr.Position.absolute, left=0, right=0, top=1.0, bottom=0.0, zIndex=1)),
                pr.Panel(
                    style=pr.Style(width="100%", paddingTop=1.0, zIndex=2),
                    children=pr.Panel(
                        style=pr.Style(
                            width="100%", paddingHorizontal=4.0, paddingTop=5.0, paddingBottom=6.0,
                            flexDirection=pr.FlexDirection.column, justifyContent=pr.JustifyContent.center, gap=0.0,
                        ),
                        children=pr.Panel(
                            style=pr.Style(width="100%", flexDirection=pr.FlexDirection.column, gap=2.0),
                            children=f_groups,
                        ),
                    ),
                ),
            ],
        ),
    )
    return pr.Panel(
        style=pr.Style(width=238.0, flexDirection=pr.FlexDirection.column, zIndex=4),
        children=[
            pr.Image(color=palette_color("border_dark"),
                     style=pr.Style(position=pr.Position.absolute, left=0, top=0, right=0, bottom=0, zIndex=1)),
            pr.Image(color=palette_color("bg_surface"),
                     style=pr.Style(position=pr.Position.absolute, left=1.0, top=2.0, right=1.0, bottom=2.0, zIndex=1)),
            pr.Image(color=rgba_to_color((109.0 / 255.0, 109.0 / 255.0, 110.0 / 255.0, 1.0)),
                     style=pr.Style(position=pr.Position.absolute, left=1.0, top=1.0, right=2.0, height=1.0, zIndex=1)),
            pr.Image(color=rgba_to_color((109.0 / 255.0, 109.0 / 255.0, 110.0 / 255.0, 1.0)),
                     style=pr.Style(position=pr.Position.absolute, left=1.0, top=2.0, width=1.0, height=23.0, zIndex=1)),
            pr.Image(color=rgba_to_color((91.0 / 255.0, 92.0 / 255.0, 92.0 / 255.0, 1.0)),
                     style=pr.Style(position=pr.Position.absolute, right=1.0, top=2.0, width=1.0, height=22.0, zIndex=1)),
            pr.Image(color=rgba_to_color((124.0 / 255.0, 124.0 / 255.0, 125.0 / 255.0, 1.0)),
                     style=pr.Style(position=pr.Position.absolute, right=1.0, top=1.0, width=1.0, height=1.0, zIndex=1)),
            pr.Image(color=rgba_to_color((50.0 / 255.0, 51.0 / 255.0, 52.0 / 255.0, 1.0)),
                     style=pr.Style(position=pr.Position.absolute, left=1.0, right=1.0, bottom=1.0, height=1.0, zIndex=1)),
            pr.Panel(
                style=pr.Style(width="100%", flexDirection=pr.FlexDirection.column, zIndex=2),
                children=[_build_friend_modal_header(title_str, on_close), body],
            ),
        ],
    )


@pr.Component
def _KeepMountedFriendModal(friendMenu=None, onClose=None, onAction=None):
    """Persistent zero-relayout Friend Options modal (`visible` toggle, `0` layout_tree on open!)."""
    is_open = friendMenu is not None
    keep_mounted = (is_page_cache_eager_preload() or is_page_cache_incremental_preload()) and (not is_oracle_mode())
    gtag_ref = pr.use_ref("Player")
    if is_open:
        gtag_ref.current = coerce_utf8_bytes(friendMenu.get("gamertag", "Player"))

    def _sync_stack():
        if not is_open:
            return None
        return partial(pop_modal_dismiss, push_modal_dismiss(onClose))

    pr.use_effect(_sync_stack, (is_open, onClose))

    def _dispatch_action(act_lbl):
        if callable(onAction):
            onAction(gtag_ref.current, act_lbl)

    dispatch_cb = pr.use_callback(_dispatch_action, (onAction,))
    f_groups = pr.use_memo(
        lambda: [_build_friend_option_group(g_idx, grp, dispatch_cb) for g_idx, grp in enumerate(_FRIEND_OPTION_GROUPS)],
        (dispatch_cb,),
    )
    if (not is_open) and (not keep_mounted):
        return None
    sw, sh = get_screen_size()
    dialog = _build_friend_modal_dialog("%s 的选项" % gtag_ref.current, onClose, f_groups)
    return pr.Panel(
        key="social_tab_friend_modal",
        _oreStaticShell=True,
        _oreFrozenHidden=(not is_open),
        style=pr.Style(
            position=pr.Position.absolute, left=0.0, top=0.0, width="100%", height="100%",
            alignItems=pr.AlignItems.center, justifyContent=pr.JustifyContent.center,
            zIndex=LAYERS["modal_base"], visible=is_open,
        ),
        children=[
            pr.Image(color=palette_color("black", 0.70),
                     style=pr.Style(position=pr.Position.absolute, left=0, top=0, right=0, bottom=0, zIndex=1)),
            OreTouchShield(bounds=(0.0, 0.0, sw, sh), onPress=onClose, zIndex=2),
            dialog,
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
            style=pr.Style(width="100%", height="100%", paddingHorizontal=pad_x, paddingTop=1.0,
                           flexDirection=pr.FlexDirection.row, alignItems=pr.AlignItems.center, gap=gap),
            children=row_items,
        ),
    ]
    if show_bottom_line:
        children.append(
            pr.Image(color=rgba_to_color((140.0 / 255.0, 141.0 / 255.0, 144.0 / 255.0, 1.0)),
                     style=pr.Style(position=pr.Position.absolute, left=0, right=0, bottom=0, height=1.0, zIndex=3))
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


def _build_thumb_modal(preview_uri, on_close, on_pick):
    cur_uris = [u for u, _lbl in _THUMB_CHOICES]
    cur_idx = cur_uris.index(preview_uri) if preview_uri in cur_uris else 1
    next_uri = cur_uris[(cur_idx + 1) % len(cur_uris)]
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
                    partial(on_pick, next_uri),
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
                OreText(content="%d 个区块" % distance, variant="button", color=ink, ellipsis=True,
                        style=pr.Style(flexGrow=1, flexShrink=1)),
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
                        OreText(content="%d 个区块" % count, variant="button", color=ink, ellipsis=True,
                                style=pr.Style(flexGrow=1, flexShrink=1)),
                        pr.Image(src=chk_src, color=ink,
                                 style=pr.Style(width=8.0, height=6.0, top=chk_top, flexShrink=0,
                                                visible=(count == distance))),
                    ],
                ),
            )
        )
    rows.append(pr.Image(color=resolve_semantic_color("neutral60", "border", emphasis="dimmest"),
                         style=pr.Style(width="100%", height=1, flexShrink=0)))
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
    header = pr.Panel(
        style=pr.Style(width="100%", height=24, flexShrink=0, justifyContent=pr.JustifyContent.center),
        children=[
            BevelBox(role="neutral", borderWidth=0, bevelProp="specular",
                     style=pr.Style(position=pr.Position.absolute, left=0, top=0, right=0, bottom=0)),
            OreText(content="模拟距离", variant="row_title", align=pr.TextAlignment.center, singleLine=True,
                    style=pr.Style(width="100%", paddingHorizontal=24)),
            CloseButton(light=False, size=24, onClick=onClose,
                        style=pr.Style(position=pr.Position.absolute, right=0, top=0)),
        ],
    )
    return pr.Panel(
        key="social_tab_simdist_modal",
        _oreStaticShell=True,
        _oreFrozenHidden=(not is_open),
        style=pr.Style(
            position=pr.Position.absolute, left=0.0, top=0.0, width="100%", height="100%",
            zIndex=LAYERS["dropdown"], visible=is_open,
        ),
        children=[
            pr.Image(color=resolve_semantic_color("neutral", "overlay"),
                     style=pr.Style(position=pr.Position.absolute, left=0, top=0, right=0, bottom=0, zIndex=1)),
            OreTouchShield(bounds=(0, 0, sw, sh), onPress=onClose, zIndex=2),
            pr.Panel(
                key="dd_modal",
                style=pr.Style(position=pr.Position.absolute, left=(sw - width) * 0.5, top=(sh - height) * 0.5,
                               width=width, height=height, zIndex=3),
                children=[
                    pr.Image(color=palette_color("border_dark"),
                             style=pr.Style(position=pr.Position.absolute, left=0, top=0, right=0, bottom=0)),
                    pr.Panel(
                        style=pr.Style(width="100%", height="100%", padding=1),
                        children=[
                            header,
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
def _EditWorldSocialHost(socialBus=None, hasOuterModal=False, mut=None):
    """Isolated overlay host for Social Drawer & Friend Options modal."""
    social_open, set_social_open = pr.use_state(False)
    social_tab, set_social_tab = pr.use_state("people")
    friend_menu, set_friend_menu = pr.use_state(None)

    if socialBus is not None:
        socialBus.current = {
            "set_open": set_social_open,
            "set_tab": set_social_tab,
            "set_friend_menu": set_friend_menu,
        }

    def _on_friend_action(gtag, action_label):
        set_friend_menu(None)
        queue_snackbar("%s: %s" % (coerce_utf8_bytes(action_label), coerce_utf8_bytes(gtag)))

    close_drawer = pr.use_callback(partial(set_social_open, False), ())
    close_friend = pr.use_callback(partial(set_friend_menu, None), ())
    on_copy_gamertag = _use_gamertag_copy_throttle(social_open)
    on_friend_action = pr.use_callback(_on_friend_action, ())

    has_modal = (friend_menu is not None) or bool(hasOuterModal)
    hdr_search = pr.use_memo(lambda: _build_social_search_btn(mut), (mut,))
    sub_tabs = pr.use_memo(
        lambda: _build_social_sub_tabs(social_tab, set_social_tab, show_key_hints=(not has_modal)),
        (social_tab, has_modal),
    )
    social_body = pr.use_memo(
        lambda: _SocialDrawerBody(
            socialTab=social_tab, drawerOpen=bool(social_open), mut=mut, onCopyGamertag=on_copy_gamertag,
        ),
        (social_tab, bool(social_open), mut, on_copy_gamertag),
    )
    out = [
        OreDrawer(
            key="edit_world_social_drawer", open=bool(social_open), title="搜索人员", keepMounted=True,
            width=188.0, headerHeight=32.0, headerContent=hdr_search, closeButtonBox=True,
            subHeader=sub_tabs, subHeaderDivider=False, subHeaderPadding=4.0, flatShell=True,
            darkBody=True, bottomStrip=True, companionBarHeight=22.0, scrollable=False,
            bodyPadding=0.0, onClose=close_drawer, children=social_body,
        ),
        _KeepMountedFriendModal(
            key="ew_friend_modal", friendMenu=friend_menu, onClose=close_friend, onAction=on_friend_action,
        ),
    ]
    return pr.Panel(
        style=pr.Style(position=pr.Position.absolute, left=0.0, top=0.0, right=0.0, bottom=0.0, zIndex=300),
        children=out,
    )
