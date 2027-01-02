# -*- coding: utf-8 -*-
# pylint: disable=unexpected-keyword-arg,E1123
"""Official Bedrock 1.26.71 Sign-In & Account Templates (`account_sign_in.py`, Python 2.7).

Reusable Layer 2 templates cleanly decoupled from showcase fixtures via `TemplateServices`:
  - `AccountSummaryTemplate` / `MsaProfileTemplate` (`/msa-profile`, official `vLe` -> `gLe`)
  - `SignInOfferTemplate` (`/sign-in-achievements`, `/sign-in-add-friend`,
    `/sign-in-dressing-room`, `/sign-in-marketplace`, `/sign-in-worlds-friends-servers`)
  - `FirstTimeSignInTemplate` (`/first-time-sign-in`, official `_J` -> `BJ`)
  - `AccountUnlinkTemplate` (`/account-unlink`, official `IY` + `xY`)
"""

from functools import partial

from ..components import (
    CloseButton,
    OreAnimatedSprite,
    OreButton,
    OreHeading,
    OreIcon,
    OreImage,
    OreModal,
    OreSnackbarHost,
    OreSpinner,
    OreText,
    OreToastHost,
    PlayerAvatar,
)
from ..components.containers import _split_background
from ..core import (
    get_pyreact,
    palette_color,
    use_navigation_stack,
    use_viewport,
)
from ..core._page_cache import coerce_utf8_bytes
from ..core._portal import get_modal_depth, pop_modal_dismiss, push_modal_dismiss
from ..core._protocol_visuals import OreAssetImage
from ..core._shield import OreTouchShield
from ..core.metrics import are_animations_enabled, get_screen_size
from ..core.theme import rgba_to_color
from ..template_services import resolve_template_services
from ..tokens.spacing import LAYERS
from ._play_prompts import _build_main_menu_stub

pr = get_pyreact()

__all__ = [
    "SIGN_IN_OFFER_VARIANTS",
    "AccountSummaryTemplate",
    "MsaProfileTemplate",
    "SignInOfferTemplate",
    "FirstTimeSignInTemplate",
    "AccountUnlinkTemplate",
]

_DEFAULT_XBOX_DISCLAIMER = (
    "你已使用 Xbox 简介连接到《Minecraft》。请在 http://aka.ms/accountsettings "
    "更改你的 Xbox 设置并了解更多内容。Microsoft 服务协议和隐私声明将适用于此处。"
)

_DEFAULT_SIGN_IN_BULLETS = (
    "• 解锁成就并跟踪进度",
    "• 与多个平台的好友或在 Realm 上进行交流和玩游戏",
    "• 加入数百名其他玩家，享受独特的服务器体验",
    "• 在多个平台上访问你的市场内容和角色",
)

_DEFAULT_CREATE_ACCOUNT_PROMPT = "没有 Microsoft 帐户？立即免费创建一个！"

SIGN_IN_OFFER_VARIANTS = {
    "achievements": {
        "route": "/sign-in-achievements",
        "screen": "SignInAchievements",
        "title": "获得成就",
        "description": "登录或免费注册以开始获取成就。",
        "bullets": (),
        "footer_note": "",
        "illustration": "hbui/sign-in_prompts_achievements",
        "animated_sprite": "hbui/anim/sign-in_prompts_achievements_animated",
        "illustration_size": (130.0, 64.0),
        "body_padding_bottom": 16.0,
        "primary_label": "立即登录",
        "secondary_label": "过一会吧",
        "respect_redirect_on_close": False,
    },
    "add_friend": {
        "route": "/sign-in-add-friend",
        "screen": "SignInAddFriend",
        "title": "在其他平台上查找好友",
        "description": "登录或免费注册以与其他平台上的好友联机。",
        "bullets": (),
        "footer_note": "",
        "illustration": "hbui/sign-in_prompts_friends",
        "animated_sprite": "hbui/anim/sign-in_prompts_friends_animated",
        "illustration_size": (130.0, 64.0),
        "body_padding_bottom": 16.0,
        "primary_label": "立即登录",
        "secondary_label": "以后再说",
        "respect_redirect_on_close": False,
    },
    "dressing_room": {
        "route": "/sign-in-dressing-room",
        "screen": "SignInDressingRoom",
        "title": "酷炫角色！",
        "description": "登录或免费注册以保存跨设备和平台创建的角色。",
        "bullets": (),
        "footer_note": "",
        "illustration": "hbui/sign-in_prompts_launch_256x96",
        "animated_sprite": "hbui/anim/sign-in_prompts_launch_animated_256x96",
        "illustration_size": (128.0, 48.0),
        "body_padding_bottom": 8.0,
        "primary_label": "立即登录",
        "secondary_label": "过一会吧",
        "respect_redirect_on_close": False,
    },
    "marketplace": {
        "route": "/sign-in-marketplace",
        "screen": "SignInMarketplace",
        "title": "欢迎来到市场！",
        "description": "登录或免费注册以将购买物品保存到您的账号中，方便随时使用。",
        "bullets": (),
        "footer_note": "",
        "illustration": "hbui/sign-in_prompts_save_purchases",
        "animated_sprite": "hbui/anim/sign-in_prompts_save_purchases_animated",
        "illustration_size": (130.0, 64.0),
        "body_padding_bottom": 16.0,
        "primary_label": "立即登录",
        "secondary_label": "以后再说",
        "respect_redirect_on_close": False,
    },
    "worlds_friends_servers": {
        "route": "/sign-in-worlds-friends-servers",
        "screen": "SignInWorldsFriendsServers",
        "title": "欢迎来到《我的世界》！",
        "description": "立即使用您的 Microsoft 帐户登录以解锁各种功能，包括：",
        "bullets": _DEFAULT_SIGN_IN_BULLETS,
        "footer_note": _DEFAULT_CREATE_ACCOUNT_PROMPT,
        "illustration": "hbui/sign-in_prompts_launch_260x128",
        "animated_sprite": "hbui/anim/sign-in_prompts_launch_animated_260x128",
        "illustration_size": (130.0, 64.0),
        "body_padding_bottom": 8.0,
        "primary_label": "立即登录",
        "secondary_label": "过一会吧",
        "respect_redirect_on_close": True,
    },
}

_UNLINK_STATE_NAMES = {
    0: "confirm",
    1: "in_progress",
    2: "success",
    3: "error",
    "idle": "confirm",
    "confirm": "confirm",
    "running": "in_progress",
    "in_progress": "in_progress",
    "done": "success",
    "success": "success",
    "failed": "error",
    "error": "error",
    "cancel": "cancelled",
    "cancelled": "cancelled",
}

_SAFE_QUERY_CHARS = (
    "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_.~"
)


def _encode_query_value(value):
    raw = coerce_utf8_bytes(value or "")
    out = []
    for ch in raw:
        if ch in _SAFE_QUERY_CHARS:
            out.append(ch)
        else:
            out.append("%%%02X" % ord(ch))
    return "".join(out)


def _fire_button_telemetry(services, event_name):
    if not event_name:
        return
    services.call(
        "vanilla.telemetry",
        "fireEventButtonPressed",
        coerce_utf8_bytes(event_name),
        {},
    )


def _resolve_telemetry_event(screen_name, button_name, telemetry_override=None):
    if telemetry_override:
        ov = coerce_utf8_bytes(telemetry_override)
        if button_name == "Close" and ("Button_" in ov or ov.endswith("_OreUI")):
            return ov
        if ("Button_" not in ov) and (not ov.endswith("_OreUI")):
            return "%sScreen_%sButton_OreUI" % (ov, button_name)
    return "%sScreen_%sButton_OreUI" % (coerce_utf8_bytes(screen_name), button_name)


def _resolve_profile_data(profile, services):
    menus = services.fixture("batch2_menus_zh") or {}
    xbl = menus.get("xblPlayerProfile") or {}
    acct = menus.get("userAccount") or {}
    src = profile if isinstance(profile, dict) else {}

    name = (
        src.get("name")
        or src.get("gamertag")
        or src.get("gamerTag")
        or src.get("xblName")
        or xbl.get("name")
        or acct.get("gamertag")
        or "SteveBuilder"
    )
    raw_score = src.get("gamerscore")
    if raw_score is None:
        raw_score = src.get("gamerScore")
    if raw_score is None:
        raw_score = xbl.get("gamerscore")
    if raw_score is None:
        raw_score = acct.get("gamerScore")
    if raw_score is None:
        raw_score = 0

    avatar_url = (
        src.get("xboxAvatarUrl")
        or src.get("gamerpic")
        or src.get("avatarUrl")
        or xbl.get("xboxAvatarUrl")
        or acct.get("gamerpic")
        or ("profile-img://" + coerce_utf8_bytes(name))
    )
    return {
        "name": coerce_utf8_bytes(name),
        "gamerscore": coerce_utf8_bytes(str(raw_score)),
        "avatar_url": coerce_utf8_bytes(avatar_url),
        "xuid": coerce_utf8_bytes(src.get("xuid") or acct.get("xuid") or ""),
    }


def _normalize_unlink_status(raw_status):
    if raw_status is None:
        return "confirm"
    if raw_status in _UNLINK_STATE_NAMES:
        return _UNLINK_STATE_NAMES[raw_status]
    key = coerce_utf8_bytes(raw_status).strip().lower()
    return _UNLINK_STATE_NAMES.get(key, "confirm")


def _build_fts_hero_illustration(texture_id, animated_sprite, size_pair):
    width, height = float(size_pair[0]), float(size_pair[1])
    if (
        (not (animated_sprite and are_animations_enabled()))
        and texture_id == "hbui/sign-in_prompts_launch_260x128"
        and abs(width - 250.0) < 0.05
        and abs(height - 123.0) < 0.05
    ):
        return pr.Panel(
            style=pr.Style(
                width=250.0,
                height=123.0,
                flexDirection=pr.FlexDirection.column,
                flexShrink=0,
            ),
            children=[
                OreImage(
                    textureId=texture_id,
                    width=250.0,
                    height=61.5,
                    uv=(0.0, 0.0),
                    uvSize=(260.0, 63.99),
                ),
                pr.Panel(
                    style=pr.Style(
                        width=250.0,
                        height=61.5,
                        flexDirection=pr.FlexDirection.row,
                        flexShrink=0,
                    ),
                    children=[
                        OreImage(
                            textureId=texture_id,
                            width=62.5,
                            height=61.5,
                            uv=(0.0, 64.0),
                            uvSize=(65.0, 63.99),
                        ),
                        OreImage(
                            textureId=texture_id,
                            width=187.5,
                            height=61.5,
                            uv=(65.0, 64.0),
                            uvSize=(195.0, 64.0),
                        ),
                    ],
                ),
            ],
        )
    return _build_illustration(texture_id, animated_sprite, size_pair)


def _build_illustration(texture_id, animated_sprite, size_pair):
    width, height = float(size_pair[0]), float(size_pair[1])
    if animated_sprite and are_animations_enabled():
        return OreAnimatedSprite(
            spriteId=animated_sprite,
            style=pr.Style(width=width, height=height, flexShrink=0),
        )
    return OreImage(
        textureId=texture_id,
        style=pr.Style(width=width, height=height, flexShrink=0),
    )


def _build_bullet_rows(bullets, gap=2.0):
    rows = []
    for idx, line in enumerate(bullets or ()):
        text_str = coerce_utf8_bytes(line)
        if not text_str:
            continue
        if not text_str.startswith("•"):
            text_str = "• " + text_str
        rows.append(
            OreText(
                key="sign_in_bullet_%d" % idx,
                content=text_str,
                variant="body",
                color=palette_color("white"),
                align=pr.TextAlignment.left,
                style=pr.Style(width="100%"),
            )
        )
    if not rows:
        return None
    return pr.Panel(
        style=pr.Style(
            width="100%",
            paddingLeft=4.0,
            flexDirection=pr.FlexDirection.column,
            gap=float(gap),
        ),
        children=rows,
    )


def _normalize_child_list(items):
    if items is None:
        return []
    if isinstance(items, (list, tuple)):
        return [it for it in items if it is not None]
    return [items]


@pr.Component
def _StandaloneModal(open=True, title="", onClose=None, children=None,
                     footer=None, width=238.0, horizontalFooter=True,
                     bodyPadding=(8.0, 9.0, 8.0), bodyGap=8.0,
                     hideCloseButton=False, closeOnScrim=True,
                     scrimAlpha=0.40, zIndex=None):
    """Bedrock 1.26.71 standalone route modal over pre-dimmed `_split_background` (`0.5 * 0.6 = 0.30`)."""
    is_open = bool(open)

    def _sync_stack():
        if not is_open:
            return None
        return partial(pop_modal_dismiss, push_modal_dismiss(onClose))

    pr.use_effect(_sync_stack, (is_open, onClose))
    if not is_open:
        return None

    sw, sh = get_screen_size()
    pad_x, pad_top, pad_bot = (
        float(bodyPadding[0]), float(bodyPadding[1]), float(bodyPadding[2])
    )
    footer_items = _normalize_child_list(footer)
    body_children = _normalize_child_list(children)

    close_slot = []
    if (not hideCloseButton) and callable(onClose):
        close_slot.append(
            CloseButton(
                key="closeModalTestId",
                testId="closeModalTestId",
                onClick=onClose,
                light=False,
                size=20.0,
                style=pr.Style(position=pr.Position.absolute, left=1.0, top=1.0),
            )
        )

    header_el = pr.Panel(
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
                        content=title,
                        variant="row_title",
                        color=palette_color("white"),
                        align=pr.TextAlignment.center,
                        singleLine=True,
                        style=pr.Style(flexGrow=1, flexShrink=1),
                    ),
                    pr.Panel(
                        style=pr.Style(
                            width=20.0,
                            height=20.0,
                            alignItems=pr.AlignItems.center,
                            justifyContent=pr.JustifyContent.center,
                        ),
                        children=close_slot,
                    ),
                ],
            ),
        ],
    )

    body_content = pr.Panel(
        style=pr.Style(
            width="100%",
            paddingHorizontal=pad_x,
            paddingTop=pad_top,
            paddingBottom=pad_bot,
            flexDirection=pr.FlexDirection.column,
            justifyContent=pr.JustifyContent.center,
            gap=float(bodyGap),
        ),
        children=body_children,
    )

    if footer_items:
        body_el = pr.Panel(
            style=pr.Style(width="100%", paddingHorizontal=1.0, flexShrink=0),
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
                        style=pr.Style(position=pr.Position.absolute, left=0, right=0, top=1.0, bottom=1.0, zIndex=1),
                    ),
                    pr.Image(
                        color=rgba_to_color((91.0 / 255.0, 92.0 / 255.0, 92.0 / 255.0, 1.0)),
                        style=pr.Style(position=pr.Position.absolute, left=0, right=0, bottom=0, height=1.0, zIndex=1),
                    ),
                    pr.Panel(style=pr.Style(width="100%", paddingVertical=1.0, zIndex=2), children=body_content),
                ],
            ),
        )
    else:
        body_el = pr.Panel(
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
                    pr.Panel(style=pr.Style(width="100%", paddingTop=1.0, zIndex=2), children=body_content),
                ],
            ),
        )

    sections = [header_el, body_el]
    if footer_items:
        direction = pr.FlexDirection.row if horizontalFooter else pr.FlexDirection.column
        sections.append(
            pr.Panel(
                style=pr.Style(
                    width="100%",
                    paddingHorizontal=9.0,
                    paddingTop=7.0,
                    paddingBottom=9.0,
                    flexDirection=direction,
                    alignItems=pr.AlignItems.center if horizontalFooter else pr.AlignItems.stretch,
                    justifyContent=pr.JustifyContent.flex_end,
                    gap=8.0 if horizontalFooter else 2.0,
                    flexShrink=0,
                ),
                children=footer_items,
            )
        )

    dialog = pr.Panel(
        style=pr.Style(width=float(width), flexDirection=pr.FlexDirection.column, zIndex=4),
        children=[
            pr.Image(
                color=palette_color("border_dark"),
                style=pr.Style(position=pr.Position.absolute, left=0, top=0, right=0, bottom=0, zIndex=1),
            ),
            pr.Image(
                color=palette_color("bg_surface"),
                style=pr.Style(position=pr.Position.absolute, left=1.0, top=2.0, right=1.0, bottom=2.0, zIndex=1),
            ),
            pr.Image(
                color=rgba_to_color((109.0 / 255.0, 109.0 / 255.0, 110.0 / 255.0, 1.0)),
                style=pr.Style(position=pr.Position.absolute, left=1.0, top=1.0, right=2.0, height=1.0, zIndex=1),
            ),
            pr.Image(
                color=rgba_to_color((109.0 / 255.0, 109.0 / 255.0, 110.0 / 255.0, 1.0)),
                style=pr.Style(position=pr.Position.absolute, left=1.0, top=2.0, width=1.0, height=23.0, zIndex=1),
            ),
            pr.Image(
                color=rgba_to_color((91.0 / 255.0, 92.0 / 255.0, 92.0 / 255.0, 1.0)),
                style=pr.Style(position=pr.Position.absolute, right=1.0, top=2.0, width=1.0, height=22.0, zIndex=1),
            ),
            pr.Image(
                color=rgba_to_color((124.0 / 255.0, 124.0 / 255.0, 125.0 / 255.0, 1.0)),
                style=pr.Style(position=pr.Position.absolute, right=1.0, top=1.0, width=1.0, height=1.0, zIndex=1),
            ),
            pr.Image(
                color=rgba_to_color((50.0 / 255.0, 51.0 / 255.0, 52.0 / 255.0, 1.0)),
                style=pr.Style(position=pr.Position.absolute, left=1.0, right=1.0, bottom=1.0, height=1.0, zIndex=1),
            ),
            pr.Panel(
                style=pr.Style(width="100%", flexDirection=pr.FlexDirection.column, zIndex=2),
                children=sections,
            ),
        ],
    )
    modal_layer = int(
        zIndex
        if zIndex is not None
        else (LAYERS["modal_base"] + max(0, get_modal_depth() - 1) * LAYERS["modal_step"])
    )
    return pr.Panel(
        style=pr.Style(
            position=pr.Position.absolute,
            left=0.0,
            top=0.0,
            width="100%",
            height="100%",
            alignItems=pr.AlignItems.center,
            justifyContent=pr.JustifyContent.center,
            zIndex=modal_layer,
        ),
        children=[
            pr.Image(
                color=palette_color("black", float(scrimAlpha)),
                style=pr.Style(position=pr.Position.absolute, left=0, top=0, right=0, bottom=0, zIndex=1),
            ),
            OreTouchShield(
                bounds=(0.0, 0.0, sw, sh),
                onPress=onClose if closeOnScrim else None,
                zIndex=2,
            ),
            dialog,
        ],
    )


def _build_bordered_dark_card(children, width=None, max_width=None, style=None):
    base_style = pr.Style(
        width=width,
        maxWidth=max_width,
        flexDirection=pr.FlexDirection.column,
        flexShrink=0,
    )
    if style is not None:
        base_style = base_style.merge(style)
    return pr.Panel(
        style=base_style,
        children=[
            pr.Image(
                color=palette_color("border_dark"),
                style=pr.Style(
                    position=pr.Position.absolute,
                    left=0, top=0, right=0, bottom=0, zIndex=1,
                ),
            ),
            pr.Image(
                color=palette_color("bg_dark"),
                style=pr.Style(
                    position=pr.Position.absolute,
                    left=1.0, top=1.0, right=1.0, bottom=1.0, zIndex=1,
                ),
            ),
            pr.Panel(
                style=pr.Style(
                    width="100%",
                    height="100%" if (style is not None and style.get("height") is not None) else None,
                    padding=1.0,
                    flexDirection=pr.FlexDirection.column,
                    zIndex=2,
                ),
                children=children,
            ),
        ],
    )


# =============================================================================
# 1. AccountSummaryTemplate / MsaProfileTemplate (`/msa-profile`)
# =============================================================================

@pr.Component
def AccountSummaryTemplate(profile=None, onContinue=None, onSignOut=None,
                           returnRoute="/main-menu", services=None, **options):
    """Official Bedrock 1.26.71 `/msa-profile` (`vLe` -> `gLe`) account summary card."""
    services = resolve_template_services(services)
    exited_to_menu, set_exited_to_menu = pr.use_state(False)
    vp = use_viewport()

    route_str = coerce_utf8_bytes(options.get("route") or "/msa-profile")
    ret_route = coerce_utf8_bytes(returnRoute or "/main-menu")
    sync_route = bool(options.get("syncRoute", True))
    info = _resolve_profile_data(profile, services)

    def _on_mount():
        if sync_route:
            services.navigate(route_str, replace=True)
        return None

    pr.use_effect(_on_mount, (route_str, sync_route))

    def _handle_continue():
        tel_prefix = options.get("telemetryPrefix")
        if tel_prefix:
            _fire_button_telemetry(
                services,
                "PreStart%sScreen_LetsPlayButton_OreUI" % coerce_utf8_bytes(tel_prefix),
            )
        if callable(onContinue):
            onContinue()
            return
        services.navigate(ret_route, replace=True)
        set_exited_to_menu(True)

    def _handle_sign_out():
        services.call("vanilla.userAccount", "signOutOfMicrosoftAccount")
        if callable(onSignOut):
            onSignOut()

    use_navigation_stack(_handle_continue)

    if exited_to_menu:
        return _build_main_menu_stub()

    greeting = coerce_utf8_bytes(
        options.get("greeting") or ("欢迎，%s！" % info["name"])
    )
    disclaimer = coerce_utf8_bytes(
        options.get("disclaimer") or _DEFAULT_XBOX_DISCLAIMER
    )
    confirm_label = coerce_utf8_bytes(options.get("confirmLabel") or "开始游戏")
    sign_out_label = coerce_utf8_bytes(options.get("signOutLabel") or "退出登录")

    action_buttons = [
        OreButton(
            key=options.get("confirmTestId") or "msa-profile-continue-button",
            testId=options.get("confirmTestId"),
            label=confirm_label,
            role="primary",
            size="md",
            fullWidth=True,
            onClick=_handle_continue,
        ),
    ]
    if callable(onSignOut):
        action_buttons.append(
            OreButton(
                key="msa-profile-sign-out-button",
                testId="msa-profile-sign-out-button",
                label=sign_out_label,
                role="secondary",
                size="md",
                fullWidth=True,
                onClick=_handle_sign_out,
            )
        )

    avatar_box = pr.Panel(
        key="player-avatar-profile",
        style=pr.Style(
            width=51.0,
            height=51.0,
            marginTop=4.5,
            flexShrink=0,
        ),
        children=[
            pr.Image(
                color=palette_color("border_dark"),
                style=pr.Style(
                    position=pr.Position.absolute,
                    left=0.0, top=0.0, right=0.0, bottom=0.0, zIndex=1,
                ),
            ),
            pr.Panel(
                style=pr.Style(
                    position=pr.Position.absolute,
                    left=1.0, top=1.0, width=49.0, height=49.0, zIndex=2,
                ),
                children=OreImage(
                    src=info["avatar_url"],
                    width=49.0,
                    height=49.0,
                    uv=(0.0, 0.0),
                    uvSize=(63.99, 63.99),
                ),
            ),
        ],
    )

    card_body = pr.Panel(
        style=pr.Style(
            width="100%",
            flexDirection=pr.FlexDirection.column,
        ),
        children=[
            pr.Panel(
                style=pr.Style(
                    width="100%",
                    paddingHorizontal=8.0,
                    paddingTop=7.5,
                    paddingBottom=8.0,
                    flexDirection=pr.FlexDirection.column,
                    alignItems=pr.AlignItems.center,
                ),
                children=[
                    OreText(
                        content=greeting,
                        variant="title",
                        color=palette_color("white"),
                        align=pr.TextAlignment.center,
                        singleLine=True,
                        style=pr.Style(width="100%"),
                    ),
                    avatar_box,
                    pr.Panel(
                        style=pr.Style(
                            marginTop=4.0,
                            marginLeft=3.0,
                            height=10.0,
                            flexDirection=pr.FlexDirection.row,
                            alignItems=pr.AlignItems.center,
                            justifyContent=pr.JustifyContent.center,
                            gap=3.0,
                            flexShrink=0,
                        ),
                        children=[
                            OreIcon(
                                name="Gamerscore",
                                size=7.0,
                                small=True,
                                color=palette_color("white"),
                                style=pr.Style(marginTop=0.5),
                            ),
                            OreText(
                                content=info["gamerscore"],
                                variant="body",
                                color=palette_color("white"),
                                singleLine=True,
                            ),
                        ],
                    ),
                    OreText(
                        content=disclaimer,
                        variant="body",
                        color=palette_color("white"),
                        align=pr.TextAlignment.left,
                        style=pr.Style(width="100%", marginTop=6.0),
                    ),
                ],
            ),
            pr.Image(
                color=palette_color("border_dark"),
                style=pr.Style(width="100%", height=1.0, flexShrink=0),
            ),
            pr.Image(
                color=rgba_to_color((90.0 / 255.0, 91.0 / 255.0, 92.0 / 255.0, 1.0)),
                style=pr.Style(width="100%", height=1.0, flexShrink=0),
            ),
            pr.Panel(
                style=pr.Style(
                    width="100%",
                    paddingHorizontal=8.0,
                    paddingTop=4.0,
                    paddingBottom=4.0,
                    flexDirection=pr.FlexDirection.column,
                    gap=4.0,
                ),
                children=action_buttons,
            ),
        ],
    )

    card_w = min(303.0, max(220.0, float(vp["safe_w"]) - 24.0))
    return pr.Panel(
        key="msa_profile_screen",
        style=pr.Style(width="100%", height="100%"),
        children=_split_background(
            options.get("backdropTexture", "hbui/background-main"), vp
        ) + [
            pr.Panel(
                style=pr.Style(
                    position=pr.Position.absolute,
                    left=0.0, top=0.0, right=0.0, bottom=0.0,
                    alignItems=pr.AlignItems.center,
                    justifyContent=pr.JustifyContent.center,
                    paddingHorizontal=12.0,
                    zIndex=4,
                ),
                children=_build_bordered_dark_card(
                    card_body,
                    width=card_w,
                    max_width="94%",
                ),
            ),
            OreSnackbarHost(),
            OreToastHost(),
        ],
    )


@pr.Component
def MsaProfileTemplate(profile=None, onContinue=None, onSignOut=None,
                       returnRoute="/main-menu", services=None, **options):
    """Official `/msa-profile` route wrapper around `AccountSummaryTemplate`."""
    return AccountSummaryTemplate(
        profile=profile,
        onContinue=onContinue,
        onSignOut=onSignOut,
        returnRoute=returnRoute,
        services=services,
        **options
    )


# =============================================================================
# 2. SignInOfferTemplate (5 Official Feature-Gated Sign-In Offer Modals)
# =============================================================================

@pr.Component
def SignInOfferTemplate(variant="achievements", title=None, description=None,
                        bullets=None, illustration=None, primaryLabel=None,
                        secondaryLabel=None, telemetryId=None,
                        onSignIn=None, onLater=None, onClose=None,
                        returnRoute="/main-menu", services=None, **options):
    """Reusable feature-gated Bedrock 1.26.71 Sign-In offer modal (`jJ`/`GJ`/`XJ`/`qJ`/`eZ`)."""
    services = resolve_template_services(services)
    exited_to_menu, set_exited_to_menu = pr.use_state(False)
    vp = use_viewport()

    preset = SIGN_IN_OFFER_VARIANTS.get(
        coerce_utf8_bytes(variant or "achievements"),
        SIGN_IN_OFFER_VARIANTS["achievements"],
    )
    route_str = coerce_utf8_bytes(options.get("route") or preset["route"])
    ret_route = coerce_utf8_bytes(returnRoute or "/main-menu")
    redirect_to = coerce_utf8_bytes(options.get("redirectTo") or "")
    sync_route = bool(options.get("syncRoute", True))
    screen_name = preset["screen"]

    def _on_mount():
        if sync_route:
            services.navigate(route_str, replace=True)
        return None

    pr.use_effect(_on_mount, (route_str, sync_route))

    def _exit_destination():
        if preset.get("respect_redirect_on_close") and redirect_to:
            return redirect_to
        return ret_route

    def _handle_close():
        _fire_button_telemetry(
            services,
            _resolve_telemetry_event(screen_name, "Close", telemetryId),
        )
        if callable(onClose):
            onClose()
            return
        services.navigate(_exit_destination(), replace=True)
        set_exited_to_menu(True)

    def _handle_later():
        _fire_button_telemetry(
            services,
            _resolve_telemetry_event(screen_name, "MaybeLater", telemetryId),
        )
        if callable(onLater):
            onLater()
            return
        services.navigate(_exit_destination(), replace=True)
        set_exited_to_menu(True)

    def _handle_sign_in():
        _fire_button_telemetry(
            services,
            _resolve_telemetry_event(screen_name, "SignIn", telemetryId),
        )
        target = "/sign-in?signInSource=%sScreen_OreUI" % screen_name
        if redirect_to:
            target = target + "&redirectTo=" + _encode_query_value(redirect_to)
        if callable(onSignIn):
            onSignIn()
            return
        services.navigate(target, replace=True)

    use_navigation_stack(_handle_close)

    if exited_to_menu:
        return _build_main_menu_stub()

    eff_title = coerce_utf8_bytes(title if title is not None else preset["title"])
    eff_desc = coerce_utf8_bytes(
        description if description is not None else preset["description"]
    )
    eff_bullets = preset["bullets"] if bullets is None else tuple(bullets)
    eff_footer_note = coerce_utf8_bytes(
        options["footerNote"] if "footerNote" in options else preset["footer_note"]
    )
    eff_illus = coerce_utf8_bytes(
        illustration if illustration is not None else preset["illustration"]
    )
    eff_anim = None if illustration is not None else preset.get("animated_sprite")
    eff_size = options.get("illustrationSize") or preset["illustration_size"]
    eff_primary = coerce_utf8_bytes(
        primaryLabel if primaryLabel is not None else preset["primary_label"]
    )
    eff_secondary = coerce_utf8_bytes(
        secondaryLabel if secondaryLabel is not None else preset["secondary_label"]
    )

    body_items = [
        pr.Panel(
            style=pr.Style(
                width="100%",
                alignItems=pr.AlignItems.center,
                justifyContent=pr.JustifyContent.center,
            ),
            children=_build_illustration(eff_illus, eff_anim, eff_size),
        ),
    ]
    if eff_desc:
        body_items.append(
            OreText(
                content=eff_desc,
                variant="body",
                color=palette_color("white"),
                align=pr.TextAlignment.left,
                style=pr.Style(width="100%"),
            )
        )
    bullet_panel = _build_bullet_rows(eff_bullets, gap=4.0)
    if bullet_panel is not None:
        body_items.append(bullet_panel)
    if eff_footer_note:
        body_items.append(
            OreText(
                content=eff_footer_note,
                variant="body",
                color=palette_color("white"),
                align=pr.TextAlignment.left,
                style=pr.Style(width="100%"),
            )
        )

    body_pad_bot = float(
        options.get("bodyPaddingBottom", preset.get("body_padding_bottom", 8.0))
    )
    return pr.Panel(
        key="sign_in_offer_" + coerce_utf8_bytes(variant or "achievements"),
        style=pr.Style(width="100%", height="100%"),
        children=_split_background(
            options.get("backdropTexture", "hbui/background-main"), vp
        ) + [
            _StandaloneModal(
                open=True,
                title=eff_title,
                width=float(options.get("width", 238.0)),
                onClose=_handle_close,
                horizontalFooter=True,
                bodyPadding=(8.0, 9.0, body_pad_bot),
                bodyGap=8.0,
                footer=[
                    OreButton(
                        key="sign-in-offer-later-button",
                        label=eff_secondary,
                        role="secondary",
                        size="md",
                        onClick=_handle_later,
                        style=pr.Style(flexGrow=1, flexBasis=0),
                    ),
                    OreButton(
                        key="sign-in-offer-primary-button",
                        label=eff_primary,
                        role="primary",
                        size="md",
                        onClick=_handle_sign_in,
                        style=pr.Style(flexGrow=1, flexBasis=0),
                    ),
                ],
                children=body_items,
            ),
            OreSnackbarHost(),
            OreToastHost(),
        ],
    )


# =============================================================================
# 3. FirstTimeSignInTemplate (`/first-time-sign-in`, official `_J` -> `BJ`)
# =============================================================================

@pr.Component
def FirstTimeSignInTemplate(onSignIn=None, onLater=None,
                            returnRoute="/main-menu", services=None, **options):
    """Official Bedrock 1.26.71 `/first-time-sign-in` two-panel full-page welcome sign-in."""
    services = resolve_template_services(services)
    exited_to_menu, set_exited_to_menu = pr.use_state(False)
    vp = use_viewport()

    route_str = coerce_utf8_bytes(options.get("route") or "/first-time-sign-in")
    ret_route = coerce_utf8_bytes(returnRoute or "/main-menu")
    sync_route = bool(options.get("syncRoute", True))

    def _on_mount():
        if sync_route:
            services.navigate(route_str, replace=True)
        return None

    pr.use_effect(_on_mount, (route_str, sync_route))

    def _handle_sign_in():
        _fire_button_telemetry(services, "FirstTimeSignInScreen_SignInButton_OreUI")
        if callable(onSignIn):
            onSignIn()
            return
        services.navigate(
            "/sign-in?signInSource=FirstTimeSignInScreen_OreUI", replace=True
        )

    def _handle_later():
        _fire_button_telemetry(services, "FirstTimeSignInScreen_MaybeLaterButton_OreUI")
        if callable(onLater):
            onLater()
            return
        services.navigate(ret_route, replace=True)
        set_exited_to_menu(True)

    def _handle_back():
        _fire_button_telemetry(services, "FirstTimeSignInScreen_CloseButton_OreUI")
        if callable(onLater):
            onLater()
            return
        services.navigate(ret_route, replace=True)
        set_exited_to_menu(True)

    use_navigation_stack(_handle_back)

    if exited_to_menu:
        return _build_main_menu_stub()

    eff_title = coerce_utf8_bytes(options.get("title") or "欢迎来到《我的世界》！")
    eff_prompt = coerce_utf8_bytes(
        options.get("description")
        or "立即使用您的 Microsoft 帐户登录以解锁各种功能，包括："
    )
    eff_bullets = options.get("bullets")
    if eff_bullets is None:
        eff_bullets = _DEFAULT_SIGN_IN_BULLETS
    eff_footer_note = coerce_utf8_bytes(
        options.get("footerNote") or _DEFAULT_CREATE_ACCOUNT_PROMPT
    )
    primary_label = coerce_utf8_bytes(options.get("primaryLabel") or "立即登录")
    secondary_label = coerce_utf8_bytes(options.get("secondaryLabel") or "以后再说")
    illus_tex = coerce_utf8_bytes(
        options.get("illustration") or "hbui/sign-in_prompts_launch_260x128"
    )
    anim_sprite = (
        None
        if options.get("illustration")
        else "hbui/anim/sign-in_prompts_launch_animated_260x128"
    )

    wide = float(vp["safe_w"]) >= 420.0
    avail_w = min(610.0, max(240.0, float(vp["safe_w"]) - 20.0))
    if wide:
        hero_w = 354.0 if avail_w >= 609.0 else round((avail_w - 4.0) * 354.0 / 606.0)
        info_w = avail_w - 4.0 - hero_w
        illus_w = min(250.0, max(160.0, hero_w - 24.0))
        illus_h = round(illus_w * 123.0 / 250.0)
        illus_sz = (illus_w, illus_h)
    else:
        hero_w = "100%"
        info_w = "100%"
        illus_sz = (156.0, 76.0)

    hero_card = _build_bordered_dark_card(
        pr.Panel(
            style=pr.Style(
                width="100%",
                height=191.0 if wide else None,
                paddingHorizontal=12.0,
                paddingTop=10.0 if wide else 14.0,
                paddingBottom=14.0,
                flexDirection=pr.FlexDirection.column,
                alignItems=pr.AlignItems.center,
                justifyContent=pr.JustifyContent.flex_start if wide else pr.JustifyContent.center,
            ),
            children=[
                OreHeading(
                    content=eff_title,
                    level=1 if wide else 3,
                    color=palette_color("white"),
                    align=pr.TextAlignment.center,
                    style=pr.Style(width="100%"),
                ),
                pr.Panel(
                    style=pr.Style(
                        marginTop=18.0 if wide else 8.0,
                        alignItems=pr.AlignItems.center,
                        justifyContent=pr.JustifyContent.center,
                    ),
                    children=_build_fts_hero_illustration(illus_tex, anim_sprite, illus_sz),
                ),
            ],
        ),
        width=hero_w,
        style=pr.Style(height=193.0 if wide else None),
    )

    bullet_el = _build_bullet_rows(eff_bullets, gap=0.0)
    right_top_items = [
        OreText(
            content=eff_prompt,
            variant="body",
            color=palette_color("white"),
            align=pr.TextAlignment.left,
            style=pr.Style(width="100%"),
        ),
    ]
    if bullet_el is not None:
        right_top_items.append(bullet_el)
    if eff_footer_note:
        right_top_items.append(
            OreText(
                content=eff_footer_note,
                variant="body",
                color=palette_color("white"),
                align=pr.TextAlignment.left,
                style=pr.Style(width="100%"),
            )
        )

    actions_footer = pr.Panel(
        style=pr.Style(
            width="100%",
            flexDirection=pr.FlexDirection.column,
            flexShrink=0,
        ),
        children=[
            pr.Image(
                color=palette_color("border_dark"),
                style=pr.Style(width="100%", height=1.0, flexShrink=0),
            ),
            pr.Panel(
                style=pr.Style(width="100%", flexShrink=0),
                children=[
                    pr.Image(
                        color=palette_color("bg_surface"),
                        style=pr.Style(
                            position=pr.Position.absolute,
                            left=0, top=0, right=0, bottom=0, zIndex=1,
                        ),
                    ),
                    pr.Panel(
                        style=pr.Style(
                            width="100%",
                            paddingHorizontal=8.0,
                            paddingVertical=8.0,
                            flexDirection=pr.FlexDirection.column,
                            gap=4.0,
                            zIndex=2,
                        ),
                        children=[
                            OreButton(
                                key="first-time-sign-in-primary-button",
                                label=primary_label,
                                role="primary",
                                size="md",
                                fullWidth=True,
                                onClick=_handle_sign_in,
                            ),
                            OreButton(
                                key="first-time-sign-in-later-button",
                                label=secondary_label,
                                role="secondary",
                                size="md",
                                fullWidth=True,
                                onClick=_handle_later,
                            ),
                        ],
                    ),
                ],
            ),
        ],
    )

    info_card = _build_bordered_dark_card(
        pr.Panel(
            style=pr.Style(
                width="100%",
                height=191.0 if wide else None,
                flexDirection=pr.FlexDirection.column,
                justifyContent=pr.JustifyContent.space_between,
            ),
            children=[
                pr.Panel(
                    style=pr.Style(
                        width="100%",
                        flexGrow=1 if wide else 0,
                        paddingHorizontal=8.0,
                        paddingTop=4.0,
                        paddingBottom=8.0,
                        flexDirection=pr.FlexDirection.column,
                        gap=8.0,
                    ),
                    children=right_top_items,
                ),
                actions_footer,
            ],
        ),
        width=info_w,
        style=pr.Style(height=193.0 if wide else None),
    )

    layout_box = pr.Panel(
        style=pr.Style(
            width=avail_w if wide else "100%",
            maxWidth=610.0,
            flexDirection=pr.FlexDirection.row if wide else pr.FlexDirection.column,
            alignItems=pr.AlignItems.center,
            justifyContent=pr.JustifyContent.center,
            gap=4.0,
        ),
        children=[hero_card, info_card],
    )

    return pr.Panel(
        key="first_time_sign_in_screen",
        style=pr.Style(width="100%", height="100%"),
        children=_split_background(
            options.get("backdropTexture", "hbui/background-main"), vp
        ) + [
            pr.Panel(
                style=pr.Style(
                    position=pr.Position.absolute,
                    left=0.0, top=0.0, right=0.0, bottom=0.0,
                    paddingHorizontal=10.0,
                    paddingVertical=8.0,
                    alignItems=pr.AlignItems.center,
                    justifyContent=pr.JustifyContent.center,
                    zIndex=4,
                ),
                children=layout_box,
            ),
            OreSnackbarHost(),
            OreToastHost(),
        ],
    )


# =============================================================================
# 4. AccountUnlinkTemplate (`/account-unlink`, official `IY` + `xY`)
# =============================================================================

@pr.Component
def AccountUnlinkTemplate(profile=None, status=None, onConfirmUnlink=None,
                          onCancel=None, returnRoute="/main-menu",
                          services=None, **options):
    """Official Bedrock 1.26.71 `/account-unlink` confirmation, progress, and result flow."""
    services = resolve_template_services(services)
    menus = services.fixture("batch2_menus_zh") or {}
    acct = menus.get("userAccount") or {}
    initial_state = _normalize_unlink_status(acct.get("accountUnlinkState", 0))
    local_status, set_local_status = pr.use_state(initial_state)
    exited_to_menu, set_exited_to_menu = pr.use_state(False)
    vp = use_viewport()

    route_str = coerce_utf8_bytes(options.get("route") or "/account-unlink")
    ret_route = coerce_utf8_bytes(returnRoute or "/main-menu")
    sync_route = bool(options.get("syncRoute", True))
    _ = _resolve_profile_data(profile, services)

    eff_status = (
        _normalize_unlink_status(status) if status is not None else local_status
    )

    def _on_mount():
        if sync_route:
            services.navigate(route_str, replace=True)
        return None

    pr.use_effect(_on_mount, (route_str, sync_route))

    def _exit_to_caller(button_key):
        _fire_button_telemetry(
            services,
            "AccountUnlinkScreen_%sButton_OreUI" % button_key,
        )
        if callable(onCancel):
            onCancel()
            return
        services.navigate(ret_route, replace=True)
        set_exited_to_menu(True)

    def _handle_close():
        _exit_to_caller("Close")

    def _handle_cancel():
        _exit_to_caller("Cancel")

    def _handle_unlink():
        services.call("vanilla.userAccount", "unlinkMicrosoftAccount")
        _fire_button_telemetry(services, "AccountUnlinkScreen_UnlinkButton_OreUI")
        if callable(onConfirmUnlink):
            onConfirmUnlink()
            return
        if status is None:
            if options.get("holdInProgress", False):
                set_local_status("in_progress")
            else:
                set_local_status("success")

    def _handle_close_results():
        services.call("vanilla.userAccount", "clearAccountUnlinkState")
        _exit_to_caller("CloseResults")

    use_navigation_stack(
        _handle_close_results if eff_status in ("success", "error") else _handle_close
    )

    if exited_to_menu or eff_status == "cancelled":
        return _build_main_menu_stub()

    line1 = coerce_utf8_bytes(options.get("warningLine1") or "账号取消关联警告")
    line2 = coerce_utf8_bytes(options.get("warningLine2") or "账号关联详细信息")
    line3 = coerce_utf8_bytes(
        options.get("warningLine3")
        or "如果您了解上述内容，但仍想取消关联您的账号，请选择下面的“取消关联”。"
    )
    confirm_modal = _StandaloneModal(
        open=True,
        title=coerce_utf8_bytes(options.get("title") or "你确定吗？"),
        width=238.0,
        onClose=_handle_close,
        horizontalFooter=False,
        bodyPadding=(8.0, 9.0, 8.0),
        bodyGap=16.0,
        footer=[
            OreButton(
                key="account-unlink-confirm-button",
                label=coerce_utf8_bytes(options.get("unlinkLabel") or "取消链接"),
                role="destructive",
                size="md",
                fullWidth=True,
                onClick=_handle_unlink,
            ),
            OreButton(
                key="account-unlink-cancel-button",
                label=coerce_utf8_bytes(options.get("cancelLabel") or "取消"),
                role="secondary",
                size="md",
                fullWidth=True,
                onClick=_handle_cancel,
            ),
        ],
        children=[
            OreText(content=line1, variant="body", color=palette_color("white")),
            OreText(content=line2, variant="body", color=palette_color("white")),
            OreText(content=line3, variant="body", color=palette_color("white")),
        ],
    )

    overlays = []
    if eff_status == "in_progress":
        overlays.append(confirm_modal)
        overlays.append(
            _StandaloneModal(
                open=True,
                title=coerce_utf8_bytes(
                    options.get("progressTitle") or "正在取消关联账号..."
                ),
                width=220.0,
                hideCloseButton=True,
                closeOnScrim=False,
                scrimAlpha=0.50,
                zIndex=LAYERS["modal_base"] + LAYERS["modal_step"],
                children=pr.Panel(
                    style=pr.Style(
                        width="100%",
                        paddingVertical=10.0,
                        flexDirection=pr.FlexDirection.column,
                        alignItems=pr.AlignItems.center,
                        gap=6.0,
                    ),
                    children=[
                        OreSpinner(size=20.0),
                        OreText(
                            content="请稍候，正在取消关联您的 Microsoft 账号。",
                            variant="body",
                            color=palette_color("white"),
                            align=pr.TextAlignment.center,
                        ),
                    ],
                ),
            )
        )
    elif eff_status in ("success", "error"):
        is_ok = (eff_status == "success")
        res_title = coerce_utf8_bytes(
            options.get("successTitle" if is_ok else "errorTitle")
            or ("账号已取消关联" if is_ok else "取消关联失败")
        )
        res_body = coerce_utf8_bytes(
            options.get("successBody" if is_ok else "errorBody")
            or (
                "您的 Microsoft 账号已成功取消关联。"
                if is_ok else
                "无法取消关联您的 Microsoft 账号，请稍后再试。"
            )
        )
        overlays.append(
            _StandaloneModal(
                open=True,
                title=res_title,
                width=238.0,
                onClose=_handle_close_results,
                horizontalFooter=False,
                bodyPadding=(8.0, 9.0, 8.0),
                bodyGap=8.0,
                footer=[
                    OreButton(
                        key="account-unlink-close-results-button",
                        label=coerce_utf8_bytes(options.get("closeResultsLabel") or "关闭"),
                        role="primary",
                        size="md",
                        fullWidth=True,
                        onClick=_handle_close_results,
                    ),
                ],
                children=OreText(
                    content=res_body,
                    variant="body",
                    color=palette_color("white"),
                ),
            )
        )
    else:
        overlays.append(confirm_modal)

    return pr.Panel(
        key="account_unlink_screen",
        style=pr.Style(width="100%", height="100%"),
        children=_split_background(
            options.get("backdropTexture", "hbui/background-main"), vp
        ) + overlays + [
            OreSnackbarHost(),
            OreToastHost(),
        ],
    )
