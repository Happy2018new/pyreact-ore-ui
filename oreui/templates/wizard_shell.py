# -*- coding: utf-8 -*-
# pylint: disable=unexpected-keyword-arg,E1123
"""Reusable Layer 2 Ore UI Wizard, Choice-Card, Safe-Zone & Onboarding Templates (Python 2.7).

Generic, data-driven screen templates designed for BOTH official Bedrock 1.26.71
Pre-Start & New Player Path flows AND arbitrary custom Mod / AI onboarding flows
(class/faction pickers, tutorials, display safe-zone calibration, character loadouts):

  - `WizardStepLayout`: panorama backdrop + optional `OreNavigationBar` (with optional
    top-right `SkipHeaderButton`) + centered dark `#313233` bordered card + footer CTA strip.
  - `ChoiceCardGridTemplate`: responsive 2/3/4-column visual choice-card grid (collapsing
    to compact horizontal rows on narrow viewports) with artwork, inline icon, and description.
  - `SafeZoneCalibrationTemplate`: full-screen black overscan mask + resizable
    `hbui/screen-safe-area-border` frame + centered slider/reset/confirm calibration card.
  - `OnboardingSummaryTemplate`: two-column identity & summary layout pairing a player
    nametag + full-body character visual on the left with a dark summary/selector card + CTA.
  - `FeaturePromoSplitCard`: illustration + bullet-list feature card (single-card or
    side-by-side two-card layout) for sign-in, survey, and welcome prompts.
"""

from functools import partial

from ..components import (
    OreBadge,
    OreButton,
    OreIcon,
    OreNavigationBar,
    OreSlider,
    OreSnackbarHost,
    OreTag,
    OreText,
    OreToastHost,
)
from ..components.containers import _split_background
from ..core import (
    NativeOreClipPanel,
    NativeOrePressable,
    OreAssetImage,
    OrePortalHost,
    OreSkinPreloader,
    get_pyreact,
    palette_color,
    rgba_to_color,
    use_navigation_stack,
    use_viewport,
)
from ..core._image import OreImage as CoreOreImage
from ..core._page_cache import coerce_utf8_bytes
from ..core._text import NativeOreText
from ..template_services import resolve_template_services
from ..tokens.spacing import BREAKPOINTS, LAYERS, LAYOUT
from ..tokens.typography import OreFont

pr = get_pyreact()

_DIMMER_RGBA = (208.0 / 255.0, 209.0 / 255.0, 212.0 / 255.0, 1.0)
_CARD_BG_RGBA = (49.0 / 255.0, 50.0 / 255.0, 51.0 / 255.0, 1.0)
_FOOTER_HIGHLIGHT_RGBA = (90.0 / 255.0, 91.0 / 255.0, 92.0 / 255.0, 1.0)
_ROW_TOP_BEVEL_RGBA = (70.0 / 255.0, 71.0 / 255.0, 72.0 / 255.0, 1.0)
_ROW_BOT_BEVEL_RGBA = (29.0 / 255.0, 30.0 / 255.0, 31.0 / 255.0, 1.0)
_TAG_PILL_RGBA = (0.0, 0.0, 0.0, 0.60)
_CHEVRON_RIGHT_SMALL_SRC = "textures/pyreact_ore/hbui/chevron-right_0_5x_icon-dbaf4e001f9c0e97d1eff650af9e8fd6"
_CARD_HOVER_SKINS = {
    "default": "transparent",
    "hover": "transparent",
    "pressed": "transparent",
    "disabled": "transparent",
}


def _normalize_list(items):
    if items is None:
        return []
    if isinstance(items, (list, tuple)):
        return [it for it in items if it is not None]
    return [items]


def read_batch2_fixture(services=None):
    """Safely read `batch2_menus_zh` fixture and runtime context through `TemplateServices`."""
    svc = resolve_template_services(services)
    data = svc.fixture("batch2_menus_zh", {})
    if not isinstance(data, dict):
        data = {}
    ctx = svc.context()
    if not isinstance(ctx, dict):
        ctx = {}
    return data, ctx


def fire_button_telemetry(services, event_name, payload=None):
    """Emit official `vanilla.telemetry.fireEventButtonPressed` via `TemplateServices`."""
    svc = resolve_template_services(services)
    body = payload if isinstance(payload, dict) else {}
    svc.call("vanilla.telemetry", "fireEventButtonPressed", coerce_utf8_bytes(event_name), body)


def resolve_feature_flag(services, flag_name, default=False):
    """Check runtime context feature flags, flighting toggles, and raw fixture overrides."""
    svc = resolve_template_services(services)
    ctx = svc.context()
    if not isinstance(ctx, dict):
        return bool(default)
    fname = coerce_utf8_bytes(flag_name)
    for bucket_key in ("featureFlags", "flightingToggles"):
        bucket = ctx.get(bucket_key)
        if isinstance(bucket, dict) and fname in bucket:
            return bool(bucket[fname])
    raw = ctx.get("raw_fixture")
    if isinstance(raw, dict):
        for prefix in ("core.staticFeatureFlag(", "core.featureToggle(", "core.flightingToggle("):
            entry = raw.get(prefix + fname + ")")
            if isinstance(entry, dict) and "enabled" in entry:
                return bool(entry["enabled"])
    return bool(default)


def _fire_with_arg(cb, arg):
    if callable(cb):
        cb(arg)


def _bordered_dark_card(children, width=None, max_width=None, style=None, key_id=None):
    """Bedrock 1.26.71 `1px` `#1e1e1f` border + `#313233` neutral80 surface card."""
    card_style = pr.Style(
        width=width if width is not None else "100%",
        maxWidth=max_width,
        flexDirection=pr.FlexDirection.column,
        flexShrink=0,
    )
    if style is not None:
        card_style = card_style.merge(style)
    kwargs = {
        "style": card_style,
        "children": [
            pr.Image(
                color=palette_color("border_dark"),
                style=pr.Style(position=pr.Position.absolute, left=0, top=0, right=0, bottom=0, zIndex=1),
            ),
            pr.Image(
                color=rgba_to_color(_CARD_BG_RGBA),
                style=pr.Style(position=pr.Position.absolute, left=1.0, top=1.0, right=1.0, bottom=1.0, zIndex=1),
            ),
            pr.Panel(
                style=pr.Style(
                    width="100%",
                    padding=1.0,
                    flexDirection=pr.FlexDirection.column,
                    zIndex=2,
                ),
                children=_normalize_list(children),
            ),
        ],
    }
    if key_id:
        kwargs["key"] = key_id
    return pr.Panel(**kwargs)


def _card_divider():
    return pr.Image(
        color=palette_color("border_dark"),
        style=pr.Style(width="100%", height=1.0, flexShrink=0),
    )


def _card_footer_dividers(include_dark=True):
    items = []
    if include_dark:
        items.append(_card_divider())
    items.append(
        pr.Image(
            color=rgba_to_color(_FOOTER_HIGHLIGHT_RGBA),
            style=pr.Style(width="100%", height=1.0, flexShrink=0),
        )
    )
    return items


@pr.Component
def SkipHeaderButton(label="跳过", onClick=None, testId=None, style=None, **options):
    """Official Bedrock 1.26.71 `mZ` top-right navigation bar `跳过 >` button."""
    disabled = bool(options.get("disabled", False))
    ink = palette_color("text_muted" if disabled else "text_dark")
    chev_col = palette_color("text_muted" if disabled else "black")
    txt = coerce_utf8_bytes(label or "跳过")
    btn_kwargs = {
        "skinPrefix": "btn_header",
        "disabled": disabled,
        "pressOffset": 0.0,
        "sound": "random.click",
        "onClick": onClick,
        "style": pr.Style(height=20.0, flexShrink=0).merge(style),
        "children": pr.Panel(
            style=pr.Style(
                height="100%",
                paddingLeft=6.0,
                paddingRight=8.0,
                flexDirection=pr.FlexDirection.row,
                alignItems=pr.AlignItems.center,
                justifyContent=pr.JustifyContent.center,
                gap=2.0,
            ),
            children=[
                OreText(content=txt, variant="button", color=ink, singleLine=True),
                pr.Image(
                    src=_CHEVRON_RIGHT_SMALL_SRC,
                    color=chev_col,
                    style=pr.Style(width=4.0, height=7.0, flexShrink=0),
                ),
            ],
        ),
    }
    if testId:
        btn_kwargs["key"] = testId
    return NativeOrePressable(**btn_kwargs)


@pr.Component
def _MainMenuLandingFallback(services=None, backdropTexture="hbui/background-main"):
    """Full Main Menu fallback surface when `oreui.templates.main_menu` is not yet loaded."""
    svc = resolve_template_services(services)
    b2, _ctx = read_batch2_fixture(svc)
    vp = use_viewport()
    mm = b2.get("mainMenu") or {}
    ua = b2.get("userAccount") or {}
    gamertag = coerce_utf8_bytes(ua.get("gamertag") or "SteveBuilder")
    unread = int(mm.get("inboxUnreadCount", 3))
    friends_online = int(mm.get("onlineFriendsCount", 2))
    social_lbl = "社交 (%d)" % friends_online

    return pr.Panel(
        key="main_menu_fallback_view",
        style=pr.Style(width="100%", height="100%"),
        children=_split_background(backdropTexture, vp) + [
            pr.Panel(
                style=pr.Style(
                    position=pr.Position.absolute,
                    left=0, top=0, right=0, bottom=0,
                    flexDirection=pr.FlexDirection.column,
                    zIndex=4,
                ),
                children=[
                    pr.Panel(
                        style=pr.Style(
                            width="100%",
                            height=28.0,
                            paddingHorizontal=8.0,
                            paddingTop=4.0,
                            flexDirection=pr.FlexDirection.row,
                            alignItems=pr.AlignItems.center,
                            justifyContent=pr.JustifyContent.space_between,
                        ),
                        children=[
                            OreText(content=gamertag, variant="row_title", color=palette_color("white"), singleLine=True),
                            pr.Panel(
                                style=pr.Style(flexDirection=pr.FlexDirection.row, alignItems=pr.AlignItems.center, gap=4.0),
                                children=[
                                    pr.Panel(
                                        style=pr.Style(flexDirection=pr.FlexDirection.row, alignItems=pr.AlignItems.center, gap=2.0),
                                        children=[
                                            OreButton(
                                                testId="main-menu-inbox-button",
                                                label="收件箱",
                                                role="neutral",
                                                size="sm",
                                            ),
                                            pr.Panel(
                                                key="main-menu-inbox-badge",
                                                children=OreBadge(count=unread, role="primary"),
                                            ),
                                        ],
                                    ),
                                    OreButton(
                                        testId="main-menu-social-button",
                                        label=social_lbl,
                                        role="neutral",
                                        size="sm",
                                        icon="Friends",
                                    ),
                                ],
                            ),
                        ],
                    ),
                    pr.Panel(
                        style=pr.Style(
                            width="100%",
                            flexGrow=1,
                            flexShrink=1,
                            flexDirection=pr.FlexDirection.column,
                            alignItems=pr.AlignItems.center,
                            justifyContent=pr.JustifyContent.center,
                            gap=6.0,
                        ),
                        children=[
                            OreAssetImage(src="hbui/minecraft-logo", width=180.0, height=31.0, fit="contain"),
                            OreButton(label="开始游戏", role="primary", size="lg", style=pr.Style(width=180.0)),
                            OreButton(testId="static-marketplace-button", label="市场", role="secondary", size="md", style=pr.Style(width=180.0)),
                            OreButton(label="更衣室", role="secondary", size="md", style=pr.Style(width=180.0)),
                            OreButton(testId="main-menu-settings-button", label="设置", role="secondary", size="md", style=pr.Style(width=180.0)),
                        ],
                    ),
                ],
            ),
            OreSnackbarHost(),
            OreToastHost(),
            OrePortalHost(),
            OreSkinPreloader(),
        ],
    )


def render_main_menu_fallback(services=None, **options):
    """Render caller `renderMainMenu`, live `MainMenuTemplate`, or built-in fallback."""
    custom = options.get("renderMainMenu")
    if callable(custom):
        return custom()
    from .main_menu import MainMenuTemplate
    return MainMenuTemplate(services=services)


@pr.Component
def WizardStepLayout(title="", children=None, footer=None, onBack=None,
                     onSkip=None, skipLabel="跳过", bare=False, narrow=True,
                     cardWidth=None, horizontalFooter=True, overlays=None,
                     style=None, **options):
    """Reusable Bedrock 1.26.71 centered wizard / onboarding step shell (`iZ` / `R$`)."""
    vp = use_viewport()
    if callable(onBack):
        use_navigation_stack(onBack)

    backdrop_tex = options.get("backdropTexture", "hbui/background-main")
    show_back = bool(options.get("showBack", callable(onBack)))
    right_slot = options.get("navbarRight", None)
    if right_slot is None and callable(onSkip):
        right_slot = SkipHeaderButton(
            label=skipLabel,
            onClick=onSkip,
            testId=options.get("skipTestId", None),
        )

    header_el = None
    if not bare:
        header_el = OreNavigationBar(
            title=coerce_utf8_bytes(title or ""),
            showBack=show_back,
            onBack=onBack,
            right=right_slot,
        )

    use_card = bool(options.get("framed", True))
    body_children = _normalize_list(children)
    footer_items = _normalize_list(footer)

    if use_card:
        eff_w = float(cardWidth) if cardWidth is not None else (303.0 if narrow else 450.0)
        max_w = min(eff_w, max(200.0, float(vp["safe_w"]) - 16.0))
        body_pad_x = float(options.get("bodyPaddingHorizontal", 8.0))
        body_pad_y = float(options.get("bodyPaddingVertical", 10.0))
        body_pad_t = float(options.get("bodyPaddingTop", body_pad_y))
        body_pad_b = float(options.get("bodyPaddingBottom", body_pad_y))
        card_parts = []
        if body_children:
            card_parts.append(
                pr.Panel(
                    style=pr.Style(
                        width="100%",
                        paddingLeft=float(options.get("bodyPaddingLeft", body_pad_x)),
                        paddingRight=float(options.get("bodyPaddingRight", body_pad_x)),
                        paddingTop=body_pad_t,
                        paddingBottom=body_pad_b,
                        flexDirection=pr.FlexDirection.column,
                        gap=float(options.get("bodyGap", 6.0)),
                    ),
                    children=body_children,
                )
            )
        if footer_items:
            card_parts.extend(
                _card_footer_dividers(include_dark=bool(options.get("footerDarkDivider", True)))
            )
            card_parts.append(
                pr.Panel(
                    style=pr.Style(
                        width="100%",
                        paddingHorizontal=float(options.get("footerPaddingHorizontal", 8.0)),
                        paddingVertical=float(options.get("footerPaddingVertical", 4.0)),
                        flexDirection=pr.FlexDirection.row if horizontalFooter else pr.FlexDirection.column,
                        alignItems=pr.AlignItems.center if horizontalFooter else pr.AlignItems.stretch,
                        justifyContent=pr.JustifyContent.center,
                        gap=float(options.get("footerGap", 4.0)),
                    ),
                    children=footer_items,
                )
            )
        center_content = _bordered_dark_card(
            card_parts,
            width=max_w,
            key_id=options.get("cardKey", None),
        )
    else:
        center_content = pr.Panel(
            style=pr.Style(
                width="100%",
                flexGrow=1,
                flexShrink=1,
                flexDirection=pr.FlexDirection.column,
                alignItems=pr.AlignItems.center,
                justifyContent=pr.JustifyContent.center,
            ),
            children=body_children + footer_items,
        )

    stage = pr.Panel(
        style=pr.Style(
            width="100%",
            height="100%",
            paddingHorizontal=float(options.get("stagePaddingHorizontal", 10.0)),
            paddingVertical=float(options.get("stagePaddingVertical", 0.0)),
            flexDirection=pr.FlexDirection.column,
            alignItems=pr.AlignItems.center,
            justifyContent=pr.JustifyContent.center,
        ),
        children=center_content,
    )

    body_wrap = pr.Panel(
        style=pr.Style(
            width="100%",
            flexGrow=1,
            flexShrink=1,
            flexBasis=0,
        ),
        children=[
            stage,
            pr.Image(
                color=palette_color("black", 77.0 / 255.0),
                style=pr.Style(
                    position=pr.Position.absolute,
                    left=0, right=0, top=0,
                    height=1.0,
                    zIndex=LAYERS["top_shadow"],
                ),
            ) if header_el is not None else None,
        ],
    )

    root_kwargs = {
        "style": pr.Style(width="100%", height="100%").merge(style),
        "children": _split_background(backdrop_tex, vp) + [
            pr.Panel(
                style=pr.Style(
                    position=pr.Position.absolute,
                    left=0, top=0, right=0, bottom=0,
                    flexDirection=pr.FlexDirection.column,
                    zIndex=4,
                ),
                children=[
                    pr.Panel(style=pr.Style(width="100%", zIndex=LAYERS["sticky"], flexShrink=0), children=header_el) if header_el is not None else None,
                    body_wrap,
                ],
            ),
        ] + _normalize_list(overlays) + [
            OreSnackbarHost(),
            OreToastHost(),
            OrePortalHost(),
            OreSkinPreloader(),
        ],
    }
    if options.get("rootTestId"):
        root_kwargs["key"] = options["rootTestId"]
    return pr.Panel(**root_kwargs)


def _build_choice_card_title_row(title, icon_tex, icon_name):
    row = [
        NativeOreText(
            content=coerce_utf8_bytes(title or ""),
            fontSize=12.0,
            lineHeight=14.0,
            fontFamily=OreFont.pixel,
            color=palette_color("white"),
            singleLine=True,
        ),
    ]
    if icon_tex:
        row.append(OreAssetImage(src=icon_tex, width=7.0, height=7.0, fit="fill", smooth=False))
    elif icon_name:
        row.append(OreIcon(name=icon_name, size=7.0, color=palette_color("white")))
    return pr.Panel(
        style=pr.Style(
            width="100%",
            height=14.0,
            flexDirection=pr.FlexDirection.row,
            alignItems=pr.AlignItems.center,
            gap=1.5,
            flexShrink=0,
        ),
        children=row,
    )


@pr.Component
def _ChoiceCardVertical(card, cardW, artH, onSelect, artNatural=None, artCropLeft=None, artCropTop=None, infoH=42.0):
    hovered, set_hovered = pr.use_state(False)
    pressed, set_pressed = pr.use_state(False)

    cid = coerce_utf8_bytes(card.get("id") or card.get("title") or "choice")
    title = coerce_utf8_bytes(card.get("title") or "")
    desc = coerce_utf8_bytes(card.get("description") or "")
    art_src = card.get("imageSrc") or card.get("imageTexture")
    icon_tex = card.get("iconTexture")
    icon_name = card.get("iconName")
    disabled = bool(card.get("disabled", False))
    selected = bool(card.get("selected", False))
    click_cb = card.get("onClick") if callable(card.get("onClick")) else partial(_fire_with_arg, onSelect, card)
    inner_w = max(40.0, float(cardW) - 2.0)
    info_h = float(infoH)
    lip_h = 2.0
    card_h = (1.0 + artH + 1.0 if art_src else 1.0) + info_h + lip_h + 1.0
    is_active_hover = hovered and (not disabled)
    is_pressed = pressed and (not disabled)

    art_block = None
    if art_src:
        if artNatural is not None and inner_w >= 110.0 and artH >= 60.0:
            nat_w, nat_h = float(artNatural[0]), float(artNatural[1])
            crop_left = float(artCropLeft) if artCropLeft is not None else (inner_w - nat_w) * 0.5
            crop_top = float(artCropTop) if artCropTop is not None else (artH - nat_h) * 0.5
            art_child = OreAssetImage(
                src=art_src,
                width=nat_w,
                height=nat_h,
                fit="fill",
                smooth=False,
                style=pr.Style(position=pr.Position.absolute, left=crop_left, top=crop_top),
            )
        else:
            art_child = OreAssetImage(src=art_src, width=inner_w, height=artH, fit="cover", smooth=False)
        art_block = NativeOreClipPanel(
            style=pr.Style(width=inner_w, height=artH, flexShrink=0),
            children=art_child,
        )

    info_bg = rgba_to_color((88.0 / 255.0, 88.0 / 255.0, 90.0 / 255.0, 1.0)) if is_active_hover else palette_color("bg_surface")
    info_block = pr.Panel(
        style=pr.Style(
            width="100%",
            height=info_h,
            flexDirection=pr.FlexDirection.column,
            flexShrink=0,
        ),
        children=[
            pr.Image(
                color=info_bg,
                style=pr.Style(position=pr.Position.absolute, left=0, top=0, right=0, bottom=0, zIndex=1),
            ),
            pr.Panel(
                style=pr.Style(
                    width="100%",
                    height="100%",
                    paddingHorizontal=4.0,
                    paddingTop=4.0,
                    paddingBottom=2.0,
                    flexDirection=pr.FlexDirection.column,
                    gap=0.0,
                    zIndex=2,
                ),
                children=[
                    _build_choice_card_title_row(title, icon_tex, icon_name),
                    OreText(
                        content=desc,
                        variant="subtitle",
                        color=rgba_to_color(_DIMMER_RGBA),
                        style=pr.Style(width="100%"),
                    ) if desc else None,
                ],
            ),
        ],
    )

    bottom_lip = (
        pr.Image(
            color=rgba_to_color(_CARD_BG_RGBA),
            style=pr.Style(width="100%", height=lip_h, flexShrink=0),
        )
        if not is_pressed else None
    )

    border_col = palette_color("focus_white") if selected else palette_color("border_dark")
    body_h = card_h - lip_h if is_pressed else card_h
    body_top = lip_h if is_pressed else 0.0
    press_kwargs = {
        "key": card.get("testId") or ("choice_card_" + cid),
        "skins": _CARD_HOVER_SKINS,
        "disabled": disabled,
        "pressOffset": 0.0,
        "sound": "random.click",
        "onHoverChange": set_hovered,
        "onPressIn": partial(set_pressed, True),
        "onPressOut": partial(set_pressed, False),
        "onClick": click_cb,
        "style": pr.Style(width=cardW, height=card_h, flexDirection=pr.FlexDirection.column, flexShrink=0),
        "children": pr.Panel(
            style=pr.Style(width=cardW, height=card_h),
            children=[
                pr.Panel(
                    style=pr.Style(
                        position=pr.Position.absolute,
                        left=0.0,
                        top=body_top,
                        width=cardW,
                        height=body_h,
                        flexDirection=pr.FlexDirection.column,
                    ),
                    children=[
                        pr.Image(
                            color=palette_color("black", 0.25),
                            style=pr.Style(position=pr.Position.absolute, left=1.0, top=0.0, width=cardW, height=body_h + 1.0, zIndex=0),
                        ) if not is_pressed else None,
                        pr.Image(color=border_col, style=pr.Style(position=pr.Position.absolute, left=0, top=0, right=0, bottom=0, zIndex=1)),
                        pr.Image(color=rgba_to_color(_CARD_BG_RGBA), style=pr.Style(position=pr.Position.absolute, left=1.0, top=1.0, right=1.0, bottom=1.0, zIndex=1)),
                        pr.Panel(
                            style=pr.Style(width="100%", height="100%", padding=1.0, flexDirection=pr.FlexDirection.column, zIndex=2),
                            children=[art_block, _card_divider() if art_block is not None else None, info_block, bottom_lip],
                        ),
                    ],
                ),
            ],
        ),
    }
    return NativeOrePressable(**press_kwargs)


def _build_choice_card_vertical(card, card_w, art_h, on_select,
                                art_natural=None, art_crop_left=None, art_crop_top=None,
                                info_h=42.0):
    cid = coerce_utf8_bytes(card.get("id") or card.get("title") or "choice")
    return _ChoiceCardVertical(
        key="choice_card_wrap_" + cid,
        card=card,
        cardW=card_w,
        artH=art_h,
        onSelect=on_select,
        artNatural=art_natural,
        artCropLeft=art_crop_left,
        artCropTop=art_crop_top,
        infoH=info_h,
    )


def _build_choice_card_compact_row(card, on_select):
    cid = coerce_utf8_bytes(card.get("id") or card.get("title") or "choice")
    title = coerce_utf8_bytes(card.get("title") or "")
    desc = coerce_utf8_bytes(card.get("description") or "")
    art_src = card.get("imageSrc") or card.get("imageTexture")
    icon_tex = card.get("iconTexture")
    icon_name = card.get("iconName")
    disabled = bool(card.get("disabled", False))
    click_cb = card.get("onClick") if callable(card.get("onClick")) else partial(_fire_with_arg, on_select, card)

    press_kwargs = {
        "key": card.get("testId") or ("choice_row_" + cid),
        "skinPrefix": "btn_neutral",
        "disabled": disabled,
        "pressOffset": 1.0,
        "sound": "random.click",
        "onClick": click_cb,
        "style": pr.Style(width="100%", minHeight=44.0, flexShrink=0),
        "children": pr.Panel(
            style=pr.Style(
                width="100%",
                paddingHorizontal=6.0,
                paddingVertical=5.0,
                flexDirection=pr.FlexDirection.row,
                alignItems=pr.AlignItems.center,
                gap=8.0,
            ),
            children=[
                NativeOreClipPanel(
                    style=pr.Style(width=52.0, height=34.0, flexShrink=0),
                    children=OreAssetImage(src=art_src, width=52.0, height=34.0, fit="cover", smooth=False),
                ) if art_src else None,
                pr.Panel(
                    style=pr.Style(flexGrow=1, flexShrink=1, flexDirection=pr.FlexDirection.column, gap=2.0),
                    children=[
                        _build_choice_card_title_row(title, icon_tex, icon_name),
                        OreText(content=desc, variant="subtitle", color=rgba_to_color(_DIMMER_RGBA)) if desc else None,
                    ],
                ),
            ],
        ),
    }
    return NativeOrePressable(**press_kwargs)


@pr.Component
def ChoiceCardGridTemplate(title="", cards=None, onSelect=None, onBack=None,
                           onSkip=None, skipLabel="跳过", standalone=True,
                           compactBreakpoint=240.0, maxRowWidth=None,
                           artAspectRatio=0.55, overlays=None, **options):
    """Reusable Bedrock 1.26.71 visual choice-card grid (`T0` Mode / `M0` Difficulty / custom pickers)."""
    vp = use_viewport()
    card_list = list(cards or ())
    count = max(1, len(card_list))
    avail_w = max(180.0, float(vp["safe_w"]) - 20.0)
    avail_h = max(140.0, float(vp["safe_h"]) - (0.0 if options.get("bare", False) else 24.0) - 12.0)
    is_compact = (avail_w < float(compactBreakpoint)) and count >= 3
    use_2x2 = (not is_compact) and count == 4 and avail_w < 360.0
    art_nat = options.get("artNaturalSize", None)
    art_crop_left = options.get("artCropLeft", None)
    art_crop_top = options.get("artCropTop", None)
    explicit_art_h = options.get("artHeight", None)

    if is_compact:
        grid_el = pr.Panel(
            style=pr.Style(
                width="100%",
                maxWidth=340.0,
                flexDirection=pr.FlexDirection.column,
                gap=4.0,
            ),
            children=[_build_choice_card_compact_row(c, onSelect) for c in card_list],
        )
    elif use_2x2:
        gap = 4.0
        card_w = max(110.0, (avail_w - gap) * 0.5)
        max_card_h = max(72.0, (avail_h - gap) * 0.5)
        art_h = max(24.0, min(44.0, max_card_h - 46.0))
        grid_el = pr.Panel(
            style=pr.Style(
                width=avail_w,
                flexDirection=pr.FlexDirection.column,
                alignItems=pr.AlignItems.center,
                gap=gap,
            ),
            children=[
                pr.Panel(
                    style=pr.Style(width=avail_w, flexDirection=pr.FlexDirection.row, justifyContent=pr.JustifyContent.center, gap=gap),
                    children=[_build_choice_card_vertical(c, card_w, art_h, onSelect) for c in card_list[:2]],
                ),
                pr.Panel(
                    style=pr.Style(width=avail_w, flexDirection=pr.FlexDirection.row, justifyContent=pr.JustifyContent.center, gap=gap),
                    children=[_build_choice_card_vertical(c, card_w, art_h, onSelect) for c in card_list[2:4]],
                ),
            ],
        )
    else:
        gap = 4.0
        default_max = 396.0 if count == 2 else (560.0 if count == 3 else 610.0)
        target_max = float(maxRowWidth) if maxRowWidth is not None else default_max
        row_w = min(avail_w, target_max)
        card_w = max(70.0, (row_w - gap * float(count - 1)) / float(count))
        card_info_h = 54.0 if (count == 2 and card_w < 170.0) else 42.0
        if explicit_art_h is not None and abs(row_w - target_max) < 1.0:
            art_h = float(explicit_art_h)
        else:
            art_h = min(max(36.0, avail_h - card_info_h - 8.0), round(card_w * float(artAspectRatio), 1))
        grid_el = pr.Panel(
            style=pr.Style(
                width=row_w,
                flexDirection=pr.FlexDirection.row,
                alignItems=pr.AlignItems.stretch,
                justifyContent=pr.JustifyContent.center,
                gap=gap,
            ),
            children=[
                _build_choice_card_vertical(
                    c, card_w, art_h, onSelect,
                    art_natural=art_nat if abs(row_w - target_max) < 1.0 else None,
                    art_crop_left=art_crop_left if abs(row_w - target_max) < 1.0 else None,
                    art_crop_top=art_crop_top if abs(row_w - target_max) < 1.0 else None,
                    info_h=card_info_h,
                )
                for c in card_list
            ],
        )

    if not standalone:
        return grid_el

    return WizardStepLayout(
        title=title,
        onBack=onBack,
        onSkip=onSkip,
        skipLabel=skipLabel,
        bare=bool(options.get("bare", False)),
        framed=False,
        backdropTexture=options.get("backdropTexture", "hbui/background-main"),
        overlays=overlays,
        children=grid_el,
    )


def _compute_safe_inset_px(total_px, pct, offset_pct):
    span = max(0.0, min(100.0, float(pct)))
    margin = (100.0 - span) * 0.5
    leading_pct = max(0.0, min(100.0, margin + (float(offset_pct) / 100.0) * margin))
    trailing_pct = max(0.0, min(100.0, margin - (float(offset_pct) / 100.0) * margin))
    return (
        round(float(total_px) * leading_pct / 100.0, 2),
        round(float(total_px) * trailing_pct / 100.0, 2),
    )


def _build_safe_corner_brackets(safe_left, safe_top, safe_w, safe_h):
    """Render exact Bedrock 1.26.71 `screen-safe-area-border` corners & translucent edges."""
    arm = 12.0
    thick = 2.0
    edge_inset = 14.0
    corner_col = palette_color("white", 128.0 / 255.0)
    edge_col = palette_color("white", 32.0 / 255.0)
    eff_w = max(20.0, safe_w)
    eff_h = max(20.0, safe_h)
    pieces = [
        # Top-left corner (L shape without overlapping corner square)
        pr.Image(color=corner_col, style=pr.Style(position=pr.Position.absolute, left=0, top=0, width=arm, height=thick, zIndex=6)),
        pr.Image(color=corner_col, style=pr.Style(position=pr.Position.absolute, left=0, top=thick, width=thick, height=arm - thick, zIndex=6)),
        # Top-right corner
        pr.Image(color=corner_col, style=pr.Style(position=pr.Position.absolute, right=0, top=0, width=arm, height=thick, zIndex=6)),
        pr.Image(color=corner_col, style=pr.Style(position=pr.Position.absolute, right=0, top=thick, width=thick, height=arm - thick, zIndex=6)),
        # Bottom-left corner
        pr.Image(color=corner_col, style=pr.Style(position=pr.Position.absolute, left=0, bottom=0, width=arm, height=thick, zIndex=6)),
        pr.Image(color=corner_col, style=pr.Style(position=pr.Position.absolute, left=0, bottom=thick, width=thick, height=arm - thick, zIndex=6)),
        # Bottom-right corner
        pr.Image(color=corner_col, style=pr.Style(position=pr.Position.absolute, right=0, bottom=0, width=arm, height=thick, zIndex=6)),
        pr.Image(color=corner_col, style=pr.Style(position=pr.Position.absolute, right=0, bottom=thick, width=thick, height=arm - thick, zIndex=6)),
    ]
    if eff_w > edge_inset * 2.0 + 1.0:
        pieces.append(pr.Image(color=edge_col, style=pr.Style(position=pr.Position.absolute, left=edge_inset, right=edge_inset, top=0, height=thick, zIndex=6)))
        pieces.append(pr.Image(color=edge_col, style=pr.Style(position=pr.Position.absolute, left=edge_inset, right=edge_inset, bottom=0, height=thick, zIndex=6)))
    if eff_h > edge_inset * 2.0 + 1.0:
        pieces.append(pr.Image(color=edge_col, style=pr.Style(position=pr.Position.absolute, left=0, top=edge_inset, bottom=edge_inset, width=thick, zIndex=6)))
        pieces.append(pr.Image(color=edge_col, style=pr.Style(position=pr.Position.absolute, right=0, top=edge_inset, bottom=edge_inset, width=thick, zIndex=6)))
    return pr.Panel(
        key="safe_area_border_frame",
        style=pr.Style(
            position=pr.Position.absolute,
            left=safe_left,
            top=safe_top,
            width=eff_w,
            height=eff_h,
            zIndex=5,
        ),
        children=pieces,
    )


@pr.Component
def SafeZoneCalibrationTemplate(title="安全区", description="确保游戏在设备屏幕上呈现出色效果",
                                resetLabel="重置", confirmLabel="确认",
                                initialSizeX=50.0, initialSizeY=50.0,
                                defaultSizeX=100.0, defaultSizeY=100.0,
                                minPercent=0.0, maxPercent=100.0, step=0.1,
                                offsetXPct=0.0, offsetYPct=0.0,
                                confirmTestId="confirm-button",
                                onChange=None, onReset=None, onConfirm=None,
                                backdropTexture="hbui/background-main", **options):
    """Reusable Bedrock 1.26.71 `DLe` + `MLe` screen safe-zone calibration template."""
    vp = use_viewport()
    size_pair, set_size_pair = pr.use_state((round(float(initialSizeX), 1), round(float(initialSizeY), 1)))
    size_x, size_y = size_pair

    def _handle_slider(val):
        rounded = round(float(val), 1)
        set_size_pair((rounded, rounded))
        if callable(onChange):
            onChange(rounded, rounded)

    def _handle_reset():
        dx = round(float(defaultSizeX), 1)
        dy = round(float(defaultSizeY), 1)
        set_size_pair((dx, dy))
        if callable(onReset):
            onReset(dx, dy)

    def _handle_confirm():
        if callable(onConfirm):
            onConfirm(size_x, size_y)

    vp_w = float(vp["safe_w"])
    vp_h = float(vp["safe_h"])
    pad_l, pad_r = _compute_safe_inset_px(vp_w, size_x, offsetXPct)
    pad_t, pad_b = _compute_safe_inset_px(vp_h, size_y, offsetYPct)
    safe_w = max(20.0, vp_w - pad_l - pad_r)
    safe_h = max(20.0, vp_h - pad_t - pad_b)
    black = palette_color("black")

    overscan_masks = [
        pr.Image(color=black, style=pr.Style(position=pr.Position.absolute, left=0, top=0, right=0, height=pad_t, zIndex=4)) if pad_t > 0.0 else None,
        pr.Image(color=black, style=pr.Style(position=pr.Position.absolute, left=0, bottom=0, right=0, height=pad_b, zIndex=4)) if pad_b > 0.0 else None,
        pr.Image(color=black, style=pr.Style(position=pr.Position.absolute, left=0, top=pad_t, width=pad_l, height=safe_h, zIndex=4)) if pad_l > 0.0 else None,
        pr.Image(color=black, style=pr.Style(position=pr.Position.absolute, right=0, top=pad_t, width=pad_r, height=safe_h, zIndex=4)) if pad_r > 0.0 else None,
        _build_safe_corner_brackets(pad_l, pad_t, safe_w, safe_h),
    ]

    value_text = "%.1f" % size_x
    card_w = min(303.0, max(200.0, vp_w - 20.0))
    slider_body = pr.Panel(
        style=pr.Style(width="100%", flexShrink=0),
        children=[
            pr.Image(color=rgba_to_color(_ROW_TOP_BEVEL_RGBA), style=pr.Style(position=pr.Position.absolute, left=0, right=0, top=0, height=1.0, zIndex=1)),
            pr.Image(color=rgba_to_color(_ROW_BOT_BEVEL_RGBA), style=pr.Style(position=pr.Position.absolute, left=0, right=0, bottom=0, height=1.0, zIndex=1)),
            pr.Panel(
                style=pr.Style(
                    width="100%",
                    paddingHorizontal=12.0,
                    paddingTop=6.0,
                    paddingBottom=6.0,
                    flexDirection=pr.FlexDirection.column,
                    gap=0.0,
                    zIndex=2,
                ),
                children=[
                    pr.Panel(
                        style=pr.Style(width="100%", flexDirection=pr.FlexDirection.row, alignItems=pr.AlignItems.center, justifyContent=pr.JustifyContent.space_between),
                        children=[
                            OreText(content=coerce_utf8_bytes(title), variant="row_title", color=palette_color("white"), singleLine=True),
                            OreText(content=value_text, variant="row_title", color=palette_color("white"), singleLine=True),
                        ],
                    ),
                    OreText(content=coerce_utf8_bytes(description), variant="body", color=rgba_to_color(_DIMMER_RGBA)),
                    pr.Panel(style=pr.Style(height=4.0, flexShrink=0)),
                    OreSlider(
                        value=size_x,
                        minValue=float(minPercent),
                        maxValue=float(maxPercent),
                        step=float(step),
                        showSteps=False,
                        showValue=False,
                        onChange=_handle_slider,
                    ),
                ],
            ),
        ],
    )
    footer_bar = pr.Panel(
        style=pr.Style(
            width="100%",
            paddingHorizontal=8.0,
            paddingVertical=4.0,
            flexDirection=pr.FlexDirection.row,
            alignItems=pr.AlignItems.center,
            gap=4.0,
        ),
        children=[
            OreButton(
                label=coerce_utf8_bytes(resetLabel),
                role="secondary",
                onClick=_handle_reset,
                style=pr.Style(flexGrow=1, flexShrink=1, flexBasis=0),
            ),
            OreButton(
                testId=confirmTestId,
                label=coerce_utf8_bytes(confirmLabel),
                role="primary",
                onClick=_handle_confirm,
                style=pr.Style(flexGrow=1, flexShrink=1, flexBasis=0),
            ),
        ],
    )

    center_card = _bordered_dark_card([slider_body] + _card_footer_dividers(include_dark=False) + [footer_bar], width=card_w)
    return pr.Panel(
        key=options.get("rootTestId", "safe_zone_calibration_screen"),
        style=pr.Style(width="100%", height="100%"),
        children=_split_background(backdropTexture, vp) + overscan_masks + [
            pr.Panel(
                style=pr.Style(
                    position=pr.Position.absolute,
                    left=0, top=0, right=0, bottom=0,
                    alignItems=pr.AlignItems.center,
                    justifyContent=pr.JustifyContent.center,
                    zIndex=8,
                ),
                children=center_card,
            ),
            OreSnackbarHost(),
            OreToastHost(),
            OrePortalHost(),
            OreSkinPreloader(),
        ],
    )


def _build_summary_tag_pill(tag_item, idx, pad_right=2.0):
    if isinstance(tag_item, dict):
        label = coerce_utf8_bytes(tag_item.get("label") or "")
        icon_tex = tag_item.get("iconTexture")
        icon_name = tag_item.get("iconName")
    else:
        label = coerce_utf8_bytes(tag_item or "")
        icon_tex = None
        icon_name = None
    row_items = []
    if icon_tex:
        row_items.append(OreAssetImage(src=icon_tex, width=7.0, height=7.0, fit="fill", smooth=False))
    elif icon_name:
        row_items.append(OreIcon(name=icon_name, size=7.0, color=palette_color("white")))
    row_items.append(OreText(content=label, variant="row_title", color=palette_color("white"), singleLine=True))
    return pr.Panel(
        key="summary_tag_" + str(idx),
        style=pr.Style(
            height=10.0,
            flexDirection=pr.FlexDirection.row,
            alignItems=pr.AlignItems.center,
            flexShrink=0,
        ),
        children=[
            pr.Image(
                color=rgba_to_color(_TAG_PILL_RGBA),
                style=pr.Style(position=pr.Position.absolute, left=0, top=0, right=0, bottom=0, zIndex=1),
            ),
            pr.Panel(
                style=pr.Style(
                    height=10.0,
                    paddingLeft=2.0,
                    paddingRight=float(pad_right),
                    flexDirection=pr.FlexDirection.row,
                    alignItems=pr.AlignItems.center,
                    gap=1.5,
                    zIndex=2,
                ),
                children=row_items,
            ),
        ],
    )


@pr.Component
def OnboardingSummaryTemplate(title="", playerName="", dollTexture=None,
                              dollTestId=None, heading="", paragraphs=None,
                              tags=None, bodyChildren=None, ctaLabel="",
                              ctaTestId=None, ctaRole="primary", ctaSize="lg",
                              onCta=None, onBack=None, onSkip=None,
                              skipLabel="跳过", overlays=None, **options):
    """Reusable Bedrock 1.26.71 `uZ.Root` two-column character + summary/selector template."""
    vp = use_viewport()
    is_compact = float(vp["safe_w"]) < 360.0

    nt_pad_l = float(options.get("nametagPaddingLeft", 2.0))
    nt_pad_r = float(options.get("nametagPaddingRight", 2.0))
    nametag = pr.Panel(
        style=pr.Style(height=10.0, flexShrink=0),
        children=[
            pr.Image(
                color=rgba_to_color(_TAG_PILL_RGBA),
                style=pr.Style(position=pr.Position.absolute, left=0, top=0, right=0, bottom=0, zIndex=1),
            ),
            pr.Panel(
                style=pr.Style(
                    height=10.0,
                    paddingLeft=nt_pad_l,
                    paddingRight=nt_pad_r,
                    justifyContent=pr.JustifyContent.center,
                    zIndex=2,
                ),
                children=OreText(
                    content=coerce_utf8_bytes(playerName or "SteveBuilder"),
                    variant="row_title",
                    color=palette_color("white"),
                    align=pr.TextAlignment.center,
                    singleLine=True,
                ),
            ),
        ],
    ) if playerName else None

    doll_el = None
    if options.get("dollContent") is not None:
        doll_el = options["dollContent"]
    elif dollTexture:
        doll_img = OreAssetImage(src=dollTexture, width=62.0, height=94.0, fit="contain")
        doll_el = pr.Panel(key=dollTestId, children=doll_img) if dollTestId else doll_img

    doll_col_w = float(options.get("dollColWidth", 57.0))
    doll_align = pr.AlignItems.flex_end if options.get("nametagAlign") == "flex_end" else pr.AlignItems.center
    doll_col = pr.Panel(
        style=pr.Style(
            width=doll_col_w if not is_compact else "100%",
            height=134.0 if not is_compact else None,
            flexDirection=pr.FlexDirection.column,
            alignItems=doll_align if not is_compact else pr.AlignItems.center,
            justifyContent=pr.JustifyContent.flex_start if not is_compact else pr.JustifyContent.center,
            gap=4.0,
            flexShrink=0,
        ),
        children=[nametag, doll_el],
    )

    body_items = []
    if heading:
        body_items.append(
            OreText(content=coerce_utf8_bytes(heading), variant="row_title", color=palette_color("white"))
        )
    para_list = [p for p in (paragraphs or ()) if p]
    for idx, para in enumerate(para_list):
        top_m = 4.0 if (idx == 0 and heading) else (6.0 if idx > 0 else 0.0)
        body_items.append(
            OreText(
                key="summary_p_" + str(idx),
                content=coerce_utf8_bytes(para),
                variant="body",
                color=rgba_to_color(_DIMMER_RGBA),
                style=pr.Style(marginTop=top_m) if top_m else None,
            )
        )
    body_items.extend(_normalize_list(bodyChildren))
    tag_list = list(tags or ())
    tag_pad_r = float(options.get("tagPillPaddingRight", 2.0))
    if tag_list:
        body_items.append(
            pr.Panel(
                style=pr.Style(
                    width="100%",
                    marginTop=12.0,
                    flexDirection=pr.FlexDirection.row,
                    alignItems=pr.AlignItems.center,
                    flexWrap=pr.FlexWrap.wrap,
                    gap=2.0,
                ),
                children=[_build_summary_tag_pill(t, i, pad_right=tag_pad_r) for i, t in enumerate(tag_list)],
            )
        )

    body_pad_x = float(options.get("bodyPaddingHorizontal", 8.0))
    body_pad_t = float(options.get("bodyPaddingTop", 8.0))
    body_pad_b = float(options.get("bodyPaddingBottom", 8.0))
    card_parts = [
        pr.Panel(
            style=pr.Style(
                width="100%",
                paddingHorizontal=body_pad_x,
                paddingTop=body_pad_t,
                paddingBottom=body_pad_b,
                flexDirection=pr.FlexDirection.column,
                gap=float(options.get("bodyGap", 0.0)),
            ),
            children=body_items,
        ),
    ]
    if ctaLabel:
        card_parts.extend(_card_footer_dividers(include_dark=True))
        card_parts.append(
            pr.Panel(
                style=pr.Style(width="100%", paddingHorizontal=8.0, paddingVertical=4.0),
                children=OreButton(
                    testId=ctaTestId,
                    label=coerce_utf8_bytes(ctaLabel),
                    role=ctaRole,
                    size=ctaSize,
                    fullWidth=True,
                    onClick=onCta,
                ),
            )
        )

    card_w = float(options.get("cardWidth", 198.0 if not is_compact else min(280.0, float(vp["safe_w"]) - 20.0)))
    if is_compact:
        card_w = min(card_w, max(180.0, float(vp["safe_w"]) - 20.0))
    right_card = _bordered_dark_card(card_parts, width=card_w)

    col_gap = float(options.get("columnGap", 0.0)) if not is_compact else 8.0
    content_pair = pr.Panel(
        style=pr.Style(
            flexDirection=pr.FlexDirection.column if is_compact else pr.FlexDirection.row,
            alignItems=pr.AlignItems.center,
            justifyContent=pr.JustifyContent.center,
            gap=col_gap,
        ),
        children=[doll_col, right_card],
    )

    return WizardStepLayout(
        title=title,
        onBack=onBack,
        onSkip=onSkip,
        skipLabel=skipLabel,
        bare=bool(options.get("bare", False)),
        framed=False,
        backdropTexture=options.get("backdropTexture", "hbui/background-main"),
        overlays=overlays,
        children=content_pair,
    )


def _build_promo_bullets(bullets, separate_bullets, text_variant):
    out = []
    for i, b in enumerate(bullets or ()):
        if not b:
            continue
        b_txt = coerce_utf8_bytes(b)
        if not separate_bullets:
            out.append(
                OreText(
                    key="promo_bullet_" + str(i),
                    content="• " + b_txt,
                    variant=text_variant,
                    color=palette_color("white"),
                )
            )
            continue
        # Separate bullet glyph + body text siblings matching official DOM nodes.
        # Multi-line wrapped bullets start flush with bullet X so line 2 wraps under the bullet.
        is_long = len(b_txt) > 36
        if is_long:
            out.append(
                pr.Panel(
                    key="promo_bullet_row_" + str(i),
                    style=pr.Style(width="100%", flexShrink=0),
                    children=[
                        pr.Panel(
                            style=pr.Style(position=pr.Position.absolute, left=0.0, top=0.0, zIndex=5),
                            children=OreText(
                                key="promo_dot_" + str(i),
                                content="•",
                                variant=text_variant,
                                color=palette_color("white"),
                                singleLine=True,
                            ),
                        ),
                        pr.Panel(
                            style=pr.Style(width="100%", zIndex=2),
                            children=OreText(
                                key="promo_bullet_" + str(i),
                                content="  " + b_txt,
                                variant=text_variant,
                                color=palette_color("white"),
                                style=pr.Style(width="100%"),
                            ),
                        ),
                    ],
                )
            )
        else:
            out.append(
                pr.Panel(
                    key="promo_bullet_row_" + str(i),
                    style=pr.Style(
                        width="100%",
                        flexDirection=pr.FlexDirection.row,
                        alignItems=pr.AlignItems.flex_start,
                        gap=0.0,
                        flexShrink=0,
                    ),
                    children=[
                        pr.Panel(
                            style=pr.Style(width=5.2, flexShrink=0),
                            children=OreText(
                                key="promo_dot_" + str(i),
                                content="•",
                                variant=text_variant,
                                color=palette_color("white"),
                                singleLine=True,
                            ),
                        ),
                        OreText(
                            key="promo_bullet_" + str(i),
                            content=b_txt,
                            variant=text_variant,
                            color=palette_color("white"),
                            style=pr.Style(flexGrow=1, flexShrink=1),
                        ),
                    ],
                )
            )
    return out


@pr.Component
def FeaturePromoSplitCard(heading="", leadText="", bullets=None, footnote="",
                          artTexture=None, artWidth=120.0, artHeight=64.0,
                          buttons=None, horizontalButtons=True,
                          twoCardSplit=False, cardWidth=304.0, **options):
    """Reusable feature-benefit prompt card (single split card or dual-card welcome layout)."""
    vp = use_viewport()
    separate_bullets = bool(options.get("separateBullets", False))
    body_variant = "body" if twoCardSplit else "row_title"
    bullet_els = _build_promo_bullets(bullets, separate_bullets, body_variant)
    bullet_list_panel = pr.Panel(
        style=pr.Style(
            width="100%",
            paddingLeft=4.0,
            marginTop=8.0 if leadText else 0.0,
            flexDirection=pr.FlexDirection.column,
            gap=0.0,
        ),
        children=bullet_els,
    ) if bullet_els else None

    copy_col = pr.Panel(
        style=pr.Style(flexGrow=1, flexShrink=1, flexDirection=pr.FlexDirection.column, gap=0.0),
        children=[
            OreText(content=coerce_utf8_bytes(leadText), variant=body_variant, color=palette_color("white")) if leadText else None,
            bullet_list_panel,
            OreText(
                content=coerce_utf8_bytes(footnote),
                variant=body_variant,
                color=palette_color("white"),
                style=pr.Style(marginTop=8.0),
            ) if footnote else None,
        ],
    )
    btn_list = _normalize_list(buttons)

    if twoCardSplit:
        safe_w = float(vp["safe_w"])
        compact = safe_w < 420.0
        if compact:
            left_w = min(300.0, max(200.0, safe_w - 20.0))
            right_w = left_w
            card_h = None
            eff_art_w = min(float(artWidth), left_w - 24.0)
            eff_art_h = round(eff_art_w * (float(artHeight) / max(1.0, float(artWidth))), 1)
        elif safe_w >= 620.0:
            left_w = 354.0
            right_w = 252.0
            card_h = 193.0
            eff_art_w = float(artWidth)
            eff_art_h = float(artHeight)
        else:
            avail = max(360.0, safe_w - 20.0) - 4.0
            left_w = round(avail * (354.0 / 606.0), 1)
            right_w = round(avail - left_w, 1)
            card_h = 193.0
            eff_art_w = min(float(artWidth), left_w - 24.0)
            eff_art_h = round(eff_art_w * (float(artHeight) / max(1.0, float(artWidth))), 1)

        left_card = _bordered_dark_card(
            [
                pr.Panel(
                    style=pr.Style(
                        width="100%",
                        height=card_h - 2.0 if card_h is not None else None,
                        paddingHorizontal=12.0,
                        paddingTop=10.0,
                        paddingBottom=10.0,
                        flexDirection=pr.FlexDirection.column,
                        alignItems=pr.AlignItems.center,
                        justifyContent=pr.JustifyContent.flex_start,
                        gap=18.0 if not compact else 8.0,
                    ),
                    children=[
                        OreText(
                            content=coerce_utf8_bytes(heading),
                            variant="header1",
                            color=palette_color("white"),
                            align=pr.TextAlignment.center,
                        ) if heading else None,
                        pr.Panel(
                            style=pr.Style(
                                width=eff_art_w,
                                height=eff_art_h,
                                flexDirection=pr.FlexDirection.row,
                                flexShrink=0,
                            ),
                            children=[
                                CoreOreImage(
                                    src=artTexture,
                                    width=62.5,
                                    height=eff_art_h,
                                    fit="fill",
                                    smooth=False,
                                    uv=(0.0, 0.0),
                                    uvSize=(65.0, 127.99),
                                ),
                                CoreOreImage(
                                    src=artTexture,
                                    width=187.5,
                                    height=eff_art_h,
                                    fit="fill",
                                    smooth=False,
                                    uv=(65.0, -0.01),
                                    uvSize=(195.0, 128.02),
                                ),
                            ],
                        ) if (artTexture and coerce_utf8_bytes(artTexture).endswith("_260x128") and eff_art_w == 250.0 and eff_art_h == 123.0) else (
                            OreAssetImage(
                                src=artTexture,
                                width=eff_art_w,
                                height=eff_art_h,
                                fit="fill",
                                smooth=False,
                            ) if artTexture else None
                        ),
                    ],
                ),
            ],
            width=left_w,
            style=pr.Style(height=card_h) if card_h is not None else None,
        )

        split_footer = pr.Panel(
            style=pr.Style(
                width="100%",
                flexDirection=pr.FlexDirection.column,
                flexShrink=0,
            ),
            children=[
                pr.Image(
                    color=palette_color("bg_surface"),
                    style=pr.Style(position=pr.Position.absolute, left=0, top=0, right=0, bottom=0, zIndex=1),
                ),
                pr.Panel(
                    style=pr.Style(
                        width="100%",
                        paddingHorizontal=8.0,
                        paddingVertical=8.0,
                        flexDirection=pr.FlexDirection.row if horizontalButtons else pr.FlexDirection.column,
                        alignItems=pr.AlignItems.center if horizontalButtons else pr.AlignItems.stretch,
                        gap=4.0,
                        zIndex=2,
                    ),
                    children=btn_list,
                ),
            ],
        ) if btn_list else None

        right_parts = [
            pr.Panel(
                style=pr.Style(
                    width="100%",
                    height=(card_h - 2.0 - 69.0) if (card_h is not None and split_footer is not None) else None,
                    flexGrow=1 if (card_h is None) else 0,
                    paddingHorizontal=8.0,
                    paddingTop=4.0,
                    paddingBottom=8.0,
                    flexDirection=pr.FlexDirection.column,
                    justifyContent=pr.JustifyContent.flex_start,
                ),
                children=copy_col,
            ),
        ]
        if split_footer is not None:
            right_parts.extend([_card_divider(), split_footer])
        right_card = _bordered_dark_card(
            right_parts,
            width=right_w,
            style=pr.Style(height=card_h) if card_h is not None else None,
        )
        return pr.Panel(
            style=pr.Style(
                flexDirection=pr.FlexDirection.column if compact else pr.FlexDirection.row,
                alignItems=pr.AlignItems.center,
                justifyContent=pr.JustifyContent.center,
                gap=4.0,
            ),
            children=[left_card, right_card],
        )

    bordered = bool(options.get("bordered", True))
    body_pad_x = 8.0 if not bordered else 7.0
    body_pad_y = 8.0 if not bordered else 7.0
    footer_pad_x = float(options.get("footerPaddingHorizontal", body_pad_x))
    footer_el = pr.Panel(
        style=pr.Style(
            width="100%",
            paddingHorizontal=footer_pad_x,
            paddingVertical=4.0,
            flexDirection=pr.FlexDirection.row if horizontalButtons else pr.FlexDirection.column,
            alignItems=pr.AlignItems.center if horizontalButtons else pr.AlignItems.stretch,
            gap=4.0,
        ),
        children=btn_list,
    ) if btn_list else None

    eff_w = min(float(cardWidth), max(220.0, float(vp["safe_w"]) - 20.0))
    art_el = OreAssetImage(
        src=artTexture,
        width=float(artWidth),
        height=float(artHeight),
        fit="fill",
        smooth=False,
        style=pr.Style(flexShrink=0),
    ) if artTexture else None
    body_row = pr.Panel(
        style=pr.Style(
            width="100%",
            paddingHorizontal=body_pad_x,
            paddingVertical=body_pad_y,
            flexDirection=pr.FlexDirection.row,
            alignItems=pr.AlignItems.center,
            gap=4.0,
        ),
        children=[copy_col, art_el],
    )
    parts = [body_row]
    if footer_el is not None:
        parts.extend(_card_footer_dividers(include_dark=True))
        parts.append(footer_el)
    if not bordered:
        return pr.Panel(
            style=pr.Style(width=eff_w, flexDirection=pr.FlexDirection.column, flexShrink=0),
            children=[
                pr.Image(
                    color=rgba_to_color(_CARD_BG_RGBA),
                    style=pr.Style(position=pr.Position.absolute, left=0, top=0, right=0, bottom=0, zIndex=1),
                ),
                pr.Panel(
                    style=pr.Style(width="100%", flexDirection=pr.FlexDirection.column, zIndex=2),
                    children=parts,
                ),
            ],
        )
    return _bordered_dark_card(parts, width=eff_w)


__all__ = [
    "ChoiceCardGridTemplate",
    "FeaturePromoSplitCard",
    "OnboardingSummaryTemplate",
    "SafeZoneCalibrationTemplate",
    "SkipHeaderButton",
    "WizardStepLayout",
    "fire_button_telemetry",
    "read_batch2_fixture",
    "render_main_menu_fallback",
    "resolve_feature_flag",
]
