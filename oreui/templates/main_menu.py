# -*- coding: utf-8 -*-
# pylint: disable=unexpected-keyword-arg,E1123
"""Official Bedrock 1.26.71 Main Menu Template (`oreui/templates/main_menu.py`, Python 2.7).

Implements `/main-menu` (`_ee`) decoupled via `TemplateServices`:
  - Full-bleed panorama backdrop (`hbui/background-main` with `is_oracle_mode()` support)
  - Top-right utility bar: Settings square icon button (`main-menu-settings-button`),
    Inbox square icon button (`main-menu-inbox-button`) + coral unread dot
    (`main-menu-inbox-badge`), and Social drawer button (`main-menu-social-button`, `"社交 (2)"`)
  - Left-middle vertical action stack (`开始游戏`, `市场` [`static-marketplace-button`], `更衣室`)
    with caller-owned `primaryActions` / `secondaryActions` / `topRightActions` overrides
  - Right-bottom player character showcase (`OrePaperDollVisual`) with floating gamertag nametag
  - Self-contained `_EditWorldSocialHost`, `OreSubpageSlideOverlay` (for default showcase
    transitions to `/play/all` and `/oreui-settings/accessibility`), `OreSnackbarHost`,
    `OreToastHost`, `OrePortalHost`, and `OreSkinPreloader`.
"""

from functools import partial

from ..components import (
    OreButton,
    OreImage,
    OreSnackbarHost,
    OreText,
    OreToastHost,
    SquareIconButton,
)
from ..components._utils import coerce_color, normalize_children_list
from ..core import (
    NativeOrePressable,
    OreAssetImage,
    OrePaperDollVisual,
    OrePortalHost,
    OreSkinPreloader,
    OreSubpageSlideOverlay,
    get_oracle_backdrop,
    get_pyreact,
    is_oracle_mode,
    palette_color,
    rgba_to_color,
    use_navigation_stack,
    use_paperdoll_suppressed,
    use_viewport,
)
from ..core._image import resolve_asset_meta
from ..core._page_cache import coerce_utf8_bytes
from ..template_services import resolve_template_services
from ._worlds_edit_social import _EditWorldSocialHost
from .play_screen import PlayTemplate
from .settings_screen import SettingsTemplate
from .worlds_edit import _call_bus, _use_deferred_social_bus

pr = get_pyreact()

_CORAL_BADGE_RGBA = (1.0, 128.0 / 255.0, 128.0 / 255.0, 1.0)
_NAMETAG_BG_RGBA = (0.0, 0.0, 0.0, 0.6)
_TRANSPARENT_SKINS = {
    "default": "transparent",
    "hover": "transparent",
    "pressed": "transparent",
    "disabled": "transparent",
}


def _resolve_main_menu_data(profile, inbox_unread, online_friends, runtime_state, services):
    """Resolve gamertag, avatar URI, unread count, and online friends via TemplateServices."""
    rt = runtime_state if isinstance(runtime_state, dict) else {}
    batch_fx = services.fixture("batch2_menus_zh", {}) if services.is_showcase else {}
    batch_fx = batch_fx if isinstance(batch_fx, dict) else {}
    menu_fx = batch_fx.get("mainMenu") or {}
    acct_fx = batch_fx.get("userAccount") or {}
    social_fx = services.fixture("social_people_defaults", {}) if services.is_showcase else {}
    social_fx = social_fx if isinstance(social_fx, dict) else {}

    prof = profile if isinstance(profile, dict) else {}
    self_prof = social_fx.get("selfProfile") or {}
    gamertag = coerce_utf8_bytes(
        prof.get("gamertag")
        or prof.get("gamerTag")
        or prof.get("name")
        or rt.get("gamertag")
        or acct_fx.get("gamertag")
        or self_prof.get("gamertag")
        or "SteveBuilder"
    )

    avatar_uri = coerce_utf8_bytes(
        prof.get("avatar")
        or prof.get("paperdollUri")
        or ("paperdoll://%s?width=512&height=512" % gamertag)
    )

    if inbox_unread is not None:
        eff_unread = max(0, int(inbox_unread))
    elif "inboxUnreadCount" in rt:
        eff_unread = max(0, int(rt.get("inboxUnreadCount") or 0))
    else:
        eff_unread = max(0, int(menu_fx.get("inboxUnreadCount", 3 if services.is_showcase else 0)))

    if online_friends is not None:
        eff_friends = max(0, int(online_friends))
    elif "onlineFriendsCount" in rt:
        eff_friends = max(0, int(rt.get("onlineFriendsCount") or 0))
    else:
        eff_friends = max(0, int(menu_fx.get("onlineFriendsCount", 2 if services.is_showcase else 0)))

    return {
        "gamertag": gamertag,
        "avatar_uri": avatar_uri,
        "unread_count": eff_unread,
        "online_friends": eff_friends,
        "marketplace_disabled": bool(
            rt.get("isMarketplaceDisabled", menu_fx.get("isMarketplaceDisabled", False))
        ),
    }


def _build_main_menu_backdrop(bg_texture, vp, scrim_alpha=0.0):
    style = pr.Style(position=pr.Position.absolute, left=0.0, top=0.0, right=0.0, bottom=0.0, zIndex=1)
    flat_color = get_oracle_backdrop() if is_oracle_mode() else None
    if bg_texture and flat_color is None:
        is_tex_path = isinstance(bg_texture, basestring) and bg_texture.startswith("textures/")
        safe_w = float(vp["safe_w"])
        safe_h = float(vp["safe_h"])
        meta = resolve_asset_meta(bg_texture)
        nat_w = meta.get("width")
        nat_h = meta.get("height")
        img_kwargs = {
            "width": safe_w,
            "height": safe_h,
            "smooth": True,
            "style": style,
        }
        if nat_w and nat_h and safe_w > 0.0 and safe_h > 0.0:
            scale = max(safe_w / float(nat_w), safe_h / float(nat_h))
            vis_w = safe_w / scale
            vis_h = safe_h / scale
            img_kwargs["fit"] = "fill"
            img_kwargs["uv"] = ((float(nat_w) - vis_w) * 0.5, (float(nat_h) - vis_h) * 0.5)
            img_kwargs["uvSize"] = (vis_w, vis_h)
        else:
            img_kwargs["fit"] = "cover"
        if is_tex_path:
            img_kwargs["src"] = bg_texture
        else:
            img_kwargs["textureId"] = bg_texture
        layers = [OreImage(**img_kwargs)]
    else:
        layers = [
            pr.Image(
                color=coerce_color(flat_color, palette_color("bg_dark")),
                style=style,
            ),
        ]
    if float(scrim_alpha or 0.0) > 0.0:
        layers.append(
            pr.Image(
                color=palette_color("black", float(scrim_alpha)),
                style=style.merge(pr.Style(zIndex=2)),
            )
        )
    return layers


def _render_action_entry(entry, default_role, default_size, btn_w, key_prefix, idx):
    if not isinstance(entry, dict):
        return entry
    test_id = entry.get("testId")
    btn_key = coerce_utf8_bytes(entry.get("key") or test_id or ("%s_%d" % (key_prefix, idx)))
    btn_kwargs = {
        "key": btn_key,
        "label": coerce_utf8_bytes(entry.get("label") or ""),
        "role": entry.get("role", default_role),
        "size": entry.get("size", default_size),
        "fullWidth": True,
        "disabled": bool(entry.get("disabled", False)),
        "onClick": entry.get("onClick"),
        "style": entry.get("style") or pr.Style(width=btn_w, height=24.0),
    }
    if test_id:
        btn_kwargs["testId"] = coerce_utf8_bytes(test_id)
    if entry.get("icon"):
        btn_kwargs["icon"] = entry["icon"]
    if entry.get("iconSize") is not None:
        btn_kwargs["iconSize"] = entry["iconSize"]
    return OreButton(**btn_kwargs)


@pr.Component
def _MainMenuInboxButton(unreadCount=0, onClick=None):
    pressed, set_pressed = pr.use_state(False)
    badge_top = 1.0 if pressed else -1.0
    inbox_badge = (
        pr.Panel(
            key="main-menu-inbox-badge",
            style=pr.Style(
                position=pr.Position.absolute,
                top=badge_top,
                right=-1.0,
                width=4.0,
                height=5.0,
                zIndex=5,
            ),
            children=[
                pr.Image(
                    color=rgba_to_color(_CORAL_BADGE_RGBA),
                    style=pr.Style(
                        position=pr.Position.absolute,
                        top=0.0,
                        left=0.0,
                        width=4.0,
                        height=4.0,
                        zIndex=2,
                    ),
                ),
                pr.Image(
                    color=palette_color("border_dark"),
                    style=pr.Style(
                        position=pr.Position.absolute,
                        top=4.0,
                        left=0.0,
                        width=4.0,
                        height=1.0,
                        zIndex=1,
                    ),
                ),
            ],
        )
        if int(unreadCount or 0) > 0 else None
    )
    return pr.Panel(
        key="main_menu_inbox_wrap",
        style=pr.Style(width=23.0, height=24.0, flexShrink=0),
        children=[
            SquareIconButton(
                key="main-menu-inbox-button",
                testId="main-menu-inbox-button",
                icon="Invite",
                role="secondary",
                size=24.0,
                iconSize=12.0,
                onPressIn=partial(set_pressed, True),
                onPressOut=partial(set_pressed, False),
                onClick=onClick,
                style=pr.Style(width=23.0, height=24.0, minWidth=23.0),
            ),
            inbox_badge,
        ],
    )


def _build_top_right_cluster(top_right_actions, data, handlers):
    if top_right_actions is not None:
        items = []
        for idx, entry in enumerate(normalize_children_list(top_right_actions)):
            if isinstance(entry, dict):
                if entry.get("icon") and not entry.get("label"):
                    sq_kwargs = {
                        "key": entry.get("key") or entry.get("testId") or ("mm_tr_%d" % idx),
                        "icon": entry["icon"],
                        "role": entry.get("role", "secondary"),
                        "size": float(entry.get("size", 24.0)),
                        "iconSize": float(entry.get("iconSize", 12.0)),
                        "disabled": bool(entry.get("disabled", False)),
                        "onClick": entry.get("onClick"),
                        "style": entry.get("style") or pr.Style(width=23.0, height=24.0, minWidth=23.0),
                    }
                    if entry.get("testId"):
                        sq_kwargs["testId"] = coerce_utf8_bytes(entry["testId"])
                    items.append(SquareIconButton(**sq_kwargs))
                else:
                    btn_kwargs = {
                        "key": entry.get("key") or entry.get("testId") or ("mm_tr_%d" % idx),
                        "label": coerce_utf8_bytes(entry.get("label") or ""),
                        "icon": entry.get("icon"),
                        "role": entry.get("role", "secondary"),
                        "size": entry.get("size", "md"),
                        "disabled": bool(entry.get("disabled", False)),
                        "onClick": entry.get("onClick"),
                        "style": entry.get("style") or pr.Style(height=24.0),
                    }
                    if entry.get("testId"):
                        btn_kwargs["testId"] = coerce_utf8_bytes(entry["testId"])
                    items.append(OreButton(**btn_kwargs))
            else:
                items.append(entry)
        return items

    unread_count = int(data["unread_count"])
    friends_count = int(data["online_friends"])

    return [
        SquareIconButton(
            key="main-menu-settings-button",
            testId="main-menu-settings-button",
            icon="Settings",
            role="secondary",
            size=24.0,
            iconSize=12.0,
            onClick=handlers["settings"],
            style=pr.Style(width=23.0, height=24.0, minWidth=23.0),
        ),
        _MainMenuInboxButton(
            key="main_menu_inbox_btn_comp",
            unreadCount=unread_count,
            onClick=handlers["inbox"],
        ),
        OreButton(
            key="main-menu-social-button",
            testId="main-menu-social-button",
            label="社交 (%d)" % friends_count,
            icon="Friends",
            iconSize=12.0,
            iconStyle=pr.Style(marginLeft=0.5, marginRight=-0.5),
            role="secondary",
            size="md",
            onClick=handlers["social"],
            style=pr.Style(width=90.0, height=24.0, minWidth=90.0, paddingLeft=6.0, paddingRight=6.0),
        ),
    ]


def _build_paperdoll_showcase(paper_doll, data, vp, on_profile, suppressed=False):
    if paper_doll is not None and not isinstance(paper_doll, dict):
        return paper_doll

    doll_cfg = paper_doll if isinstance(paper_doll, dict) else {}
    scale_h = float(vp["safe_h"]) / 360.0
    doll_w = float(doll_cfg.get("width", round(256.0 * scale_h)))
    doll_h = float(doll_cfg.get("height", round(256.0 * scale_h)))
    doll_top = float(doll_cfg.get("top", round(138.0 * scale_h)))
    tag_top = float(doll_cfg.get("nametagTop", 163.5 * scale_h))

    has_live_entity = (
        (doll_cfg.get("entityId") is not None or doll_cfg.get("entityIdentifier") is not None)
        and (not is_oracle_mode())
    )
    if suppressed and has_live_entity:
        doll_visual = None
    elif has_live_entity:
        visual_kwargs = {"width": doll_w, "height": doll_h}
        if doll_cfg.get("entityId") is not None:
            visual_kwargs["entityId"] = doll_cfg["entityId"]
        if doll_cfg.get("entityIdentifier") is not None:
            visual_kwargs["entityIdentifier"] = doll_cfg["entityIdentifier"]
        if doll_cfg.get("scale") is not None:
            visual_kwargs["scale"] = doll_cfg["scale"]
        if doll_cfg.get("initRotY") is not None:
            visual_kwargs["initRotY"] = doll_cfg["initRotY"]
        doll_visual = OrePaperDollVisual(**visual_kwargs)
    else:
        proto_uri = doll_cfg.get("protocolUri") or data["avatar_uri"]
        doll_visual = OreAssetImage(
            src=proto_uri,
            width=doll_w,
            height=doll_h,
            fit="cover",
            smooth=True,
        )

    doll_row = pr.Panel(
        key="main_menu_paperdoll_row",
        style=pr.Style(
            position=pr.Position.absolute,
            left=0.0,
            right=0.0,
            top=doll_top,
            alignItems=pr.AlignItems.center,
            zIndex=1,
        ),
        children=doll_visual,
    )

    gamertag = data["gamertag"]
    nametag_pill = pr.Panel(
        key="main-menu-gamertag",
        style=pr.Style(
            height=12.0,
            alignItems=pr.AlignItems.center,
            justifyContent=pr.JustifyContent.center,
        ),
        children=[
            pr.Image(
                color=rgba_to_color(_NAMETAG_BG_RGBA),
                style=pr.Style(
                    position=pr.Position.absolute,
                    left=0.0,
                    top=0.0,
                    right=0.0,
                    bottom=0.0,
                    zIndex=1,
                ),
            ),
            pr.Panel(
                style=pr.Style(
                    height=12.0,
                    paddingHorizontal=3.0,
                    alignItems=pr.AlignItems.center,
                    justifyContent=pr.JustifyContent.center,
                    zIndex=2,
                ),
                children=OreText(
                    content=gamertag,
                    variant="row_title",
                    color=palette_color("white"),
                    align=pr.TextAlignment.center,
                    singleLine=True,
                ),
            ),
        ],
    )

    if callable(on_profile):
        nametag_inner = NativeOrePressable(
            key="main_menu_profile_trigger",
            skins=_TRANSPARENT_SKINS,
            pressOffset=0.0,
            sound="random.click",
            onClick=on_profile,
            children=nametag_pill,
        )
    else:
        nametag_inner = nametag_pill

    nametag_row = pr.Panel(
        key="main_menu_nametag_row",
        style=pr.Style(
            position=pr.Position.absolute,
            left=0.0,
            right=0.0,
            top=tag_top,
            alignItems=pr.AlignItems.center,
            zIndex=3,
        ),
        children=nametag_inner,
    )

    return pr.Panel(
        key="main_menu_character_stage",
        style=pr.Style(
            width="100%",
            height="100%",
        ),
        children=[
            doll_row,
            nametag_row,
        ],
    )


@pr.Component
def MainMenuTemplate(
    primaryActions=None,
    secondaryActions=None,
    topRightActions=None,
    profile=None,
    backgroundTexture=None,
    paperDoll=None,
    inboxUnreadCount=None,
    onlineFriendsCount=None,
    socialData=None,
    runtimeState=None,
    overlays=None,
    onPlay=None,
    onMarketplace=None,
    onDressingRoom=None,
    onSettings=None,
    onInbox=None,
    onSocial=None,
    onProfile=None,
    services=None,
    **options
):
    """Reusable Bedrock 1.26.71 `/main-menu` template decoupled via `TemplateServices`."""
    services = resolve_template_services(services)
    vp = use_viewport()

    subpage, set_subpage = pr.use_state(options.get("initialSubpage"))
    social_open, set_social_open = pr.use_state(False)
    social_bus = pr.use_ref({})
    main_shell_ref = pr.use_ref(None)
    social_mounted, inner_social_bus = _use_deferred_social_bus(social_bus)

    allow_subpages = bool(options.get("enableSubpages", services.is_showcase))
    sync_route = bool(options.get("syncRoute", True))

    def _init_route():
        if sync_route and subpage is None:
            services.navigate("/main-menu", replace=True)
        return None

    pr.use_effect(_init_route, ())

    def _close_subpage():
        set_subpage(None)
        if sync_route:
            services.navigate("/main-menu", replace=True)

    def _handle_back():
        if subpage is not None:
            _close_subpage()
            return True
        if callable(options.get("onBack")):
            options["onBack"]()
            return True
        return False

    use_navigation_stack(_handle_back)
    open_social = pr.use_callback(partial(_call_bus, social_bus, "set_open", True), ())

    data = _resolve_main_menu_data(
        profile, inboxUnreadCount, onlineFriendsCount, runtimeState, services,
    )

    def _handle_play():
        if callable(onPlay):
            onPlay()
            return
        services.navigate("/play/all", replace=False)
        if allow_subpages:
            set_subpage({"kind": "play"})

    def _handle_marketplace():
        if callable(onMarketplace):
            onMarketplace()
            return
        services.navigate("/marketplace", replace=False)

    def _handle_dressing_room():
        if callable(onDressingRoom):
            onDressingRoom()
            return
        services.navigate("/persona", replace=False)

    def _handle_settings():
        if callable(onSettings):
            onSettings()
            return
        services.navigate("/oreui-settings/accessibility", replace=False)
        if allow_subpages:
            set_subpage({"kind": "settings", "category": "accessibility"})

    def _handle_inbox():
        if services.handles("vanilla_inboxCommandGroup", "refreshInbox"):
            services.call("vanilla_inboxCommandGroup", "refreshInbox")
        if callable(onInbox):
            onInbox()
            return
        services.navigate("/inbox/news", replace=False)

    def _handle_social():
        if callable(onSocial):
            onSocial()
            return
        open_social()

    col_w = max(120.0, (float(vp["safe_w"]) - 24.0) * 0.5)
    btn_w = min(150.0, max(110.0, col_w - 16.0))
    stack_top = max(52.0, round(float(vp["safe_h"]) * 152.0 / 360.0))

    if primaryActions is None:
        primary_els = [
            OreButton(
                key="main_menu_play_button",
                label="开始游戏",
                role="primary",
                size="lg",
                fullWidth=True,
                onClick=_handle_play,
                style=pr.Style(width=btn_w, height=24.0),
            ),
        ]
    else:
        primary_els = [
            _render_action_entry(item, "primary", "lg", btn_w, "mm_prim", idx)
            for idx, item in enumerate(normalize_children_list(primaryActions))
        ]

    if secondaryActions is None:
        secondary_els = [
            OreButton(
                key="static-marketplace-button",
                testId="static-marketplace-button",
                label="市场",
                role="secondary",
                size="md",
                fullWidth=True,
                disabled=data["marketplace_disabled"],
                onClick=_handle_marketplace,
                style=pr.Style(width=btn_w, height=24.0),
            ),
            OreButton(
                key="main_menu_dressing_room_button",
                label="更衣室",
                role="secondary",
                size="md",
                fullWidth=True,
                onClick=_handle_dressing_room,
                style=pr.Style(width=btn_w, height=24.0),
            ),
        ]
    else:
        secondary_els = [
            _render_action_entry(item, "secondary", "md", btn_w, "mm_sec", idx)
            for idx, item in enumerate(normalize_children_list(secondaryActions))
        ]

    top_right_els = _build_top_right_cluster(
        topRightActions,
        data,
        {
            "settings": _handle_settings,
            "inbox": _handle_inbox,
            "social": _handle_social,
        },
    )

    doll_suppressed = use_paperdoll_suppressed()
    doll_el = _build_paperdoll_showcase(
        paperDoll, data, vp, onProfile, suppressed=doll_suppressed,
    )
    bg_layers = _build_main_menu_backdrop(
        backgroundTexture or "hbui/background-main",
        vp,
        scrim_alpha=options.get("scrimAlpha", 0.0),
    )

    main_shell = pr.Panel(
        key="main_menu_shell",
        ref=main_shell_ref,
        _oreStaticShell=True,
        style=pr.Style(position=pr.Position.absolute, left=0.0, top=0.0, width="100%", height="100%"),
        children=bg_layers + [
            pr.Panel(
                key="main_menu_stage",
                style=pr.Style(
                    position=pr.Position.absolute,
                    left=12.0,
                    right=12.0,
                    top=0.0,
                    bottom=0.0,
                    flexDirection=pr.FlexDirection.row,
                    zIndex=4,
                ),
                children=[
                    pr.Panel(
                        key="main_menu_left_col",
                        style=pr.Style(
                            flexGrow=1,
                            flexShrink=1,
                            flexBasis=0,
                            height="100%",
                            alignItems=pr.AlignItems.center,
                        ),
                        children=pr.Panel(
                            key="main_menu_action_stack",
                            style=pr.Style(
                                width=btn_w,
                                marginTop=stack_top,
                                flexDirection=pr.FlexDirection.column,
                                gap=4.0,
                            ),
                            children=primary_els + secondary_els,
                        ),
                    ),
                    pr.Panel(
                        key="main_menu_right_col",
                        style=pr.Style(
                            flexGrow=1,
                            flexShrink=1,
                            flexBasis=0,
                            height="100%",
                            alignItems=pr.AlignItems.center,
                        ),
                        children=doll_el,
                    ),
                ],
            ),
            pr.Panel(
                key="main_menu_top_right_bar",
                style=pr.Style(
                    position=pr.Position.absolute,
                    top=12.0,
                    right=12.0,
                    flexDirection=pr.FlexDirection.row,
                    alignItems=pr.AlignItems.center,
                    gap=4.0,
                    zIndex=10,
                ),
                children=top_right_els,
            ),
        ],
    )

    subpage_open = (subpage is not None)

    def _render_subpage():
        if subpage is None:
            return None
        kind = subpage.get("kind")
        if kind == "play":
            return PlayTemplate(
                initialTab="all",
                onBack=_close_subpage,
                socialData=socialData,
                runtimeState=runtimeState,
                services=services,
            )
        if kind == "settings":
            return SettingsTemplate(
                initialCategory=subpage.get("category", "accessibility"),
                inGame=False,
                onBack=_close_subpage,
                services=services,
            )
        return None

    extra_overlays = normalize_children_list(overlays)
    social_host = (
        _EditWorldSocialHost(
            key="main_menu_social_host",
            socialBus=inner_social_bus,
            hasOuterModal=subpage_open,
            onOpenChange=set_social_open,
            socialData=socialData,
            runtimeState=runtimeState,
            services=services,
        )
        if social_mounted else None
    )

    return pr.Panel(
        key="main_menu_root",
        style=pr.Style(width="100%", height="100%"),
        children=[
            main_shell,
            OreSubpageSlideOverlay(
                open=subpage_open,
                renderContent=_render_subpage,
                parentRef=main_shell_ref,
                zIndex=550,
                keyPrefix="main_menu_subpage",
            ),
            social_host,
        ] + extra_overlays + [
            OreSnackbarHost(),
            OreToastHost(),
            OrePortalHost(),
            OreSkinPreloader(),
        ],
    )


__all__ = [
    "MainMenuTemplate",
]
