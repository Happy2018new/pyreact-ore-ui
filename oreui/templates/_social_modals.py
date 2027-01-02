# -*- coding: utf-8 -*-
# pylint: disable=unexpected-keyword-arg,E1123
"""Official Bedrock 1.26.71 Social Drawer Modals (Friend Options, Remove Confirm, Report, Python 2.7).

Split out from `_worlds_edit_social.py` so modal rendering and social drawer panes stay
single-responsibility and compact.
"""

from functools import partial

from ..components import (
    OreButton,
    OreModal,
    OreText,
    OreTextArea,
)
from ..components.button import CloseButton
from ..core import (
    NativeOrePressable,
    get_pyreact,
    palette_color,
    rgba_to_color,
)
from ..core._page_cache import (
    coerce_utf8_bytes,
    is_page_cache_eager_preload,
    is_page_cache_incremental_preload,
)
from ..core._portal import pop_modal_dismiss, push_modal_dismiss
from ..core._shield import OreTouchShield
from ..core.metrics import get_screen_size, is_oracle_mode
from ..tokens.spacing import LAYERS
from ..tokens.typography import get_typography_spec
from ._social_menu_logic import compute_friend_menu_groups

pr = get_pyreact()


def _build_friend_option_group(group_idx, entries, on_action):
    rows = []
    for item in entries:
        tid = item["testid"]
        lbl = item["label"]
        disabled = bool(item.get("disabled", False))
        badge = item.get("badge")
        row_children = [
            OreText(
                content=lbl,
                variant="row_title",
                color=palette_color("text_dim" if disabled else "white"),
                singleLine=True,
                style=pr.Style(flexGrow=1, flexShrink=1),
            ),
        ]
        if badge:
            row_children.append(
                OreText(
                    content=badge,
                    variant="body",
                    color=palette_color("text_dim"),
                    singleLine=True,
                    style=pr.Style(flexShrink=0),
                )
            )
        rows.append(
            NativeOrePressable(
                key=tid,
                skinPrefix="modal_option",
                disabled=disabled,
                pressOffset=0.0,
                sound=None if disabled else "random.click",
                onClick=None if disabled else partial(on_action, item),
                style=pr.Style(width="100%", height=24.0, flexShrink=0),
                children=pr.Panel(
                    style=pr.Style(
                        width="100%",
                        height="100%",
                        paddingHorizontal=9.0,
                        flexDirection=pr.FlexDirection.row,
                        alignItems=pr.AlignItems.center,
                        justifyContent=pr.JustifyContent.space_between,
                        gap=4.0,
                    ),
                    children=row_children,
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
        key="modal-menu-group_%d" % group_idx,
        style=pr.Style(width="100%", padding=1.0, flexDirection=pr.FlexDirection.column, flexShrink=0),
        children=[
            pr.Image(
                color=palette_color("border_dark"),
                style=pr.Style(position=pr.Position.absolute, left=-1.0, top=-1.0, right=-1.0, bottom=-1.0, zIndex=1),
            ),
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
                        style=pr.Style(
                            width=20.0, height=20.0,
                            alignItems=pr.AlignItems.center, justifyContent=pr.JustifyContent.center,
                        ),
                        children=CloseButton(
                            key="closeModalTestId",
                            testId="closeModalTestId",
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
                pr.Image(
                    color=rgba_to_color((91.0 / 255.0, 92.0 / 255.0, 92.0 / 255.0, 1.0)),
                    style=pr.Style(position=pr.Position.absolute, left=1.0, right=0, top=0, height=1.0, zIndex=1),
                ),
                pr.Image(
                    color=rgba_to_color((124.0 / 255.0, 124.0 / 255.0, 125.0 / 255.0, 1.0)),
                    style=pr.Style(position=pr.Position.absolute, left=0, top=0, width=1.0, height=1.0, zIndex=1),
                ),
                pr.Image(
                    color=palette_color("bg_dark"),
                    style=pr.Style(position=pr.Position.absolute, left=0, right=0, top=1.0, bottom=0.0, zIndex=1),
                ),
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
            pr.Image(color=palette_color("border_dark"), style=pr.Style(position=pr.Position.absolute, left=0, top=0, right=0, bottom=0, zIndex=1)),
            pr.Image(color=palette_color("bg_surface"), style=pr.Style(position=pr.Position.absolute, left=1.0, top=2.0, right=1.0, bottom=2.0, zIndex=1)),
            pr.Image(color=rgba_to_color((109.0 / 255.0, 109.0 / 255.0, 110.0 / 255.0, 1.0)), style=pr.Style(position=pr.Position.absolute, left=1.0, top=1.0, right=2.0, height=1.0, zIndex=1)),
            pr.Image(color=rgba_to_color((109.0 / 255.0, 109.0 / 255.0, 110.0 / 255.0, 1.0)), style=pr.Style(position=pr.Position.absolute, left=1.0, top=2.0, width=1.0, height=23.0, zIndex=1)),
            pr.Image(color=rgba_to_color((91.0 / 255.0, 92.0 / 255.0, 92.0 / 255.0, 1.0)), style=pr.Style(position=pr.Position.absolute, right=1.0, top=2.0, width=1.0, height=22.0, zIndex=1)),
            pr.Image(color=rgba_to_color((124.0 / 255.0, 124.0 / 255.0, 125.0 / 255.0, 1.0)), style=pr.Style(position=pr.Position.absolute, right=1.0, top=1.0, width=1.0, height=1.0, zIndex=1)),
            pr.Image(color=rgba_to_color((50.0 / 255.0, 51.0 / 255.0, 52.0 / 255.0, 1.0)), style=pr.Style(position=pr.Position.absolute, left=1.0, right=1.0, bottom=1.0, height=1.0, zIndex=1)),
            pr.Panel(
                style=pr.Style(width="100%", flexDirection=pr.FlexDirection.column, zIndex=2),
                children=[_build_friend_modal_header(title_str, on_close), body],
            ),
        ],
    )


@pr.Component
def _KeepMountedFriendModal(friendMenu=None, onClose=None, onAction=None,
                            services=None):
    """Dynamic official `_j` Friend Options modal (`0` stale target, zero-relayout when cached)."""
    is_open = friendMenu is not None
    keep_mounted = (is_page_cache_eager_preload() or is_page_cache_incremental_preload()) and (not is_oracle_mode())
    player_ref = pr.use_ref(None)
    if is_open:
        player_ref.current = friendMenu
    active_player = player_ref.current or {"gamertag": "Player", "xuid": ""}
    gtag = coerce_utf8_bytes(active_player.get("gamertag") or active_player.get("gamerTag") or "Player")

    def _sync_stack():
        if not is_open:
            return None
        return partial(pop_modal_dismiss, push_modal_dismiss(onClose))

    pr.use_effect(_sync_stack, (is_open, onClose))

    def _dispatch_item(item):
        if callable(onAction) and player_ref.current is not None:
            onAction(player_ref.current, item)

    if (not is_open) and (not keep_mounted):
        return None
    groups = compute_friend_menu_groups(active_player, services=services) if is_open else []
    f_groups = [_build_friend_option_group(g_idx, grp, _dispatch_item) for g_idx, grp in enumerate(groups)]
    sw, sh = get_screen_size()
    dialog = _build_friend_modal_dialog("%s 的选项" % gtag, onClose, f_groups)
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
            pr.Image(color=palette_color("black", 0.70), style=pr.Style(position=pr.Position.absolute, left=0, top=0, right=0, bottom=0, zIndex=1)),
            OreTouchShield(bounds=(0.0, 0.0, sw, sh), onPress=onClose, zIndex=2),
            dialog,
        ],
    )


@pr.Component
def _RemovePartyMemberModal(player=None, onConfirm=None, onCancel=None):
    """Official confirmation dialog for `party-remove` (`移除 <name>？`)."""
    if player is None:
        return None
    gtag = coerce_utf8_bytes(player.get("gamertag") or player.get("gamerTag") or "Player")
    return OreModal(
        open=True,
        title="移除 %s？" % gtag,
        width=238.0,
        zIndex=LAYERS["modal_base"] + 10,
        onClose=onCancel,
        footer=[
            OreButton(label="取消", role="secondary", size="md", onClick=onCancel, style=pr.Style(flexGrow=1, flexBasis=0)),
            OreButton(label="移除", role="destructive", size="md", onClick=partial(onConfirm, player), style=pr.Style(flexGrow=1, flexBasis=0)),
        ],
        children=OreText(
            content="确定要将 %s 从当前派对中移除吗？" % gtag,
            variant="body",
            color=palette_color("white"),
        ),
    )


@pr.Component
def _PlayerReportOverlay(reportTarget=None, onCancel=None, onSubmit=None):
    """Official `/player-report` modal overlay reachable from Friend Options -> `report-option`."""
    comment, set_comment = pr.use_state("")
    if reportTarget is None:
        return None
    player = reportTarget.get("player") or {}
    gtag = coerce_utf8_bytes(player.get("gamertag") or player.get("gamerTag") or "Player")
    return OreModal(
        open=True,
        title="举报 %s" % gtag,
        width=250.0,
        zIndex=LAYERS["modal_base"] + 20,
        onClose=onCancel,
        footer=[
            OreButton(label="取消", role="secondary", size="md", onClick=onCancel, style=pr.Style(flexGrow=1, flexBasis=0)),
            OreButton(label="举报", role="destructive", size="md", onClick=partial(onSubmit, player, comment), style=pr.Style(flexGrow=1, flexBasis=0)),
        ],
        children=pr.Panel(
            style=pr.Style(width="100%", flexDirection=pr.FlexDirection.column, gap=6.0),
            children=[
                OreText(content="请提供有关此玩家行为的详细信息。", variant="body", color=palette_color("white")),
                OreTextArea(
                    label="评论（可选）",
                    value=comment,
                    placeholder="评论（可选）",
                    height=48.0,
                    onChange=set_comment,
                ),
            ],
        ),
    )
