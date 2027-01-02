# -*- coding: utf-8 -*-
# pylint: disable=unexpected-keyword-arg,E1123
"""Official Bedrock 1.26.71 Pre-Start & Cloud Sync Templates (Python 2.7, client-side).

Implements all 9 official Pre-Start routes & templates:
  1. `PreStartTemplate` (`/pre-start`, Mojang `KLe`)
  2. `PreStartAccessibilitySettingsTemplate` (`/pre-start/accessibility-settings`, Mojang `BLe`)
  3. `PreStartScreenSizeTemplate` (`/pre-start/screen-size`, Mojang `DLe` + `MLe`)
  4. `PreStartPlatformSignInTemplate` (`/pre-start/platform-sign-in`, Mojang `JLe`)
  5. `PreStartBrandMomentTemplate` (`/pre-start/brand-moment/:phase?`, Mojang `xMe`)
  6. `PreStartAutoSaveTemplate` (`/pre-start/auto-save`, Mojang `pLe`)
  7. `PreStartMsaProfileTemplate` (`/pre-start/msa-profile`, Mojang `CLe` / `gLe`)
  8. `PreStartFirstTimeSignInTemplate` (`/pre-start/first-time-sign-in`, Mojang `LLe` + `ALe` + `ILe`)
  9. `CloudSyncTemplate` (`/cloud-sync`, Mojang `XLe` + `$Le`)
"""

from functools import partial

from ..components import (
    OreBanner,
    OreButton,
    OreIcon,
    OreModal,
    OreOptionPanel,
    OreSnackbarHost,
    OreSpinner,
    OreSwitch,
    OreText,
    OreToastHost,
    PlayerAvatar,
)
from ..components.containers import _split_background
from ..core import (
    NativeOreClipPanel,
    OreAssetImage,
    OrePortalHost,
    OreSkinPreloader,
    get_pyreact,
    palette_color,
    rgba_to_color,
    use_viewport,
)
from ..core._image import OreImage as CoreOreImage
from ..core._page_cache import coerce_utf8_bytes
from ..core._protocol_visuals import is_protocol_uri, resolve_protocol_fallback
from ..template_services import resolve_template_services
from .wizard_shell import (
    FeaturePromoSplitCard,
    SafeZoneCalibrationTemplate,
    WizardStepLayout,
    fire_button_telemetry,
    read_batch2_fixture,
    render_main_menu_fallback,
)

pr = get_pyreact()

CLOUD_SYNC_WAITING = 0
CLOUD_SYNC_ERROR = 1
CLOUD_SYNC_DONE = 2
CLOUD_SYNC_IDLE = 3
CLOUD_SYNC_RESOLVING = 4

_DIMMER_RGBA = (208.0 / 255.0, 209.0 / 255.0, 212.0 / 255.0, 1.0)
_DARK_BOX_RGBA = (30.0 / 255.0, 30.0 / 255.0, 31.0 / 255.0, 1.0)
_CARD_BG_RGBA = (49.0 / 255.0, 50.0 / 255.0, 51.0 / 255.0, 1.0)
_ROW_TOP_BEVEL_RGBA = (70.0 / 255.0, 71.0 / 255.0, 72.0 / 255.0, 1.0)
_ROW_BOT_BEVEL_RGBA = (29.0 / 255.0, 30.0 / 255.0, 31.0 / 255.0, 1.0)
_GAMERSCORE_SMALL_SRC = "textures/pyreact_ore/hbui/gamerscore_small_0_5x_icon-fc08f171a9b6331cf8ef256488aadfba"

_FIRST_TIME_SIGNIN_BULLETS = (
    "解锁成就并跟踪进度",
    "与多个平台的好友或在 Realm 上进行交流和玩游戏",
    "加入数百名其他玩家，享受独特的服务器体验",
    "在多个平台上访问你的市场内容和角色",
)

_FIRST_TIME_SIGNIN_BULLETS_PS = (
    "在多个平台上访问你的市场内容和角色",
    "与多个平台的好友或在你的 Realm 上进行交流和玩游戏",
    "加入数百名其他玩家，享受独特的特色服务器体验",
)


def _merge_dict(base, override):
    out = dict(base) if isinstance(base, dict) else {}
    if isinstance(override, dict):
        out.update(override)
    return out


def _resolve_pre_start_state(services, prop_flow=None, prop_cloud=None):
    b2, ctx = read_batch2_fixture(services)
    raw = ctx.get("raw_fixture") if isinstance(ctx.get("raw_fixture"), dict) else {}
    flow = _merge_dict(b2.get("preStartFlow"), raw.get("vanilla.menus.preStartFlow"))
    flow = _merge_dict(flow, ctx.get("vanilla.menus.preStartFlow"))
    flow = _merge_dict(flow, prop_flow)

    cloud = _merge_dict(b2.get("cloudSyncFlow"), raw.get("vanilla.menus.cloudSyncFlow"))
    cloud = _merge_dict(cloud, ctx.get("vanilla.menus.cloudSyncFlow"))
    cloud = _merge_dict(cloud, prop_cloud)
    return flow, cloud, b2, ctx


def resolve_pre_start_target(pre_start_flow, cloud_sync_flow):
    """Evaluate Mojang `KLe` Pre-Start priority state machine and return target route."""
    flow = pre_start_flow if isinstance(pre_start_flow, dict) else {}
    cloud = cloud_sync_flow if isinstance(cloud_sync_flow, dict) else {}
    if not flow.get("isPrimaryUserReady", True):
        return None
    if cloud.get("isBlocking", False):
        return "/cloud-sync?redirectTo=%2Fpre-start"
    if flow.get("shouldShowAccessibilitySettings", False):
        return "/pre-start/accessibility-settings"
    if flow.get("shouldShowSafeAreaWarning", False):
        return "/pre-start/screen-size"
    if flow.get("shouldShowAutoSaveWarning", False):
        return "/pre-start/auto-save"
    if flow.get("shouldShowPlatformSignInScreen", False):
        return "/pre-start/platform-sign-in"
    if flow.get("shouldShowXblFirstLaunchScreen", False):
        return "/pre-start/first-time-sign-in"
    if flow.get("shouldShowBrandMoment", False):
        return "/pre-start/brand-moment"
    if flow.get("shouldShowNewPlayerPathLanding", False):
        return "/pre-start/brand-moment/new-player-path"
    return "/main-menu"


def _finish_to_main_menu(services, set_exited, on_done=None, render_route="/main-menu"):
    target = coerce_utf8_bytes(render_route or "/main-menu")
    if target == "/main-menu":
        services.call("coreApplicationCommandGroup", "notifyStartupScreenReady")
    services.navigate(target, replace=True)
    if callable(on_done):
        on_done(target)
        return
    set_exited(target)


# =============================================================================
# 1. PreStartTemplate (`/pre-start`, Mojang `KLe`)
# =============================================================================

@pr.Component
def PreStartTemplate(preStartFlow=None, cloudSyncFlow=None, onRedirect=None,
                     services=None, **options):
    """Official Bedrock 1.26.71 `KLe` `/pre-start` startup router & transition background."""
    svc = resolve_template_services(services)
    vp = use_viewport()
    flow, cloud, _b2, _ctx = _resolve_pre_start_state(svc, preStartFlow, cloudSyncFlow)
    target = resolve_pre_start_target(flow, cloud)
    notified_ref = pr.use_ref(None)

    def _sync_redirect():
        if not target or notified_ref.current == target:
            return None
        notified_ref.current = target
        if target == "/main-menu":
            svc.call("coreApplicationCommandGroup", "notifyStartupScreenReady")
        svc.navigate(target, replace=True)
        if callable(onRedirect):
            onRedirect(target)
        return None

    pr.use_effect(_sync_redirect, (target,))

    if target is None:
        return pr.Panel(
            key="pre-start-background",
            style=pr.Style(width="100%", height="100%"),
            children=_split_background(options.get("backdropTexture", "hbui/background-main"), vp) + [
                OrePortalHost(),
                OreSkinPreloader(),
            ],
        )
    if target == "/main-menu":
        return render_main_menu_fallback(services=svc, **options)
    if target.startswith("/cloud-sync"):
        return CloudSyncTemplate(redirectTo="/pre-start", cloudSyncFlow=cloud, services=svc, **options)
    if target == "/pre-start/accessibility-settings":
        return PreStartAccessibilitySettingsTemplate(services=svc, **options)
    if target == "/pre-start/screen-size":
        return PreStartScreenSizeTemplate(services=svc, **options)
    if target == "/pre-start/auto-save":
        return PreStartAutoSaveTemplate(services=svc, **options)
    if target == "/pre-start/platform-sign-in":
        return PreStartPlatformSignInTemplate(services=svc, **options)
    if target == "/pre-start/first-time-sign-in":
        return PreStartFirstTimeSignInTemplate(services=svc, **options)
    if target == "/pre-start/brand-moment/new-player-path":
        return PreStartBrandMomentTemplate(phase="new-player-path", forceShow=True, services=svc, **options)
    return PreStartBrandMomentTemplate(phase=None, forceShow=True, services=svc, **options)


# =============================================================================
# 2. PreStartAccessibilitySettingsTemplate (`/pre-start/accessibility-settings`, `BLe`)
# =============================================================================

@pr.Component
def PreStartAccessibilitySettingsTemplate(initialTtsEnabled=None, initialExtraLargeUI=None,
                                          isLanguageSupported=None, onTtsChange=None,
                                          onExtraLargeUiChange=None, onProceed=None,
                                          services=None, **options):
    """Official Bedrock 1.26.71 `BLe` `/pre-start/accessibility-settings`."""
    svc = resolve_template_services(services)
    b2, ctx = read_batch2_fixture(svc)
    raw = ctx.get("raw_fixture") if isinstance(ctx.get("raw_fixture"), dict) else {}
    acc = _merge_dict(b2.get("accessibilityScreen"), raw.get("vanilla.menus.accessibilityScreen"))
    acc = _merge_dict(acc, ctx.get("vanilla.menus.accessibilityScreen"))
    xl_raw = _merge_dict({}, raw.get("vanilla.menus.extraLargeUI"))
    xl_raw = _merge_dict(xl_raw, ctx.get("vanilla.menus.extraLargeUI"))

    # Mojang JS `BLe`: `!1 === e.isCurrentLanguageSupported` (strict boolean False; 0 is NOT unsupported!)
    if isLanguageSupported is not None:
        tts_unsupported = (isLanguageSupported is False)
    else:
        tts_unsupported = (acc.get("isCurrentLanguageSupported") is False)

    init_tts = bool(acc.get("ttsEnabled", False)) if initialTtsEnabled is None else bool(initialTtsEnabled)
    init_xl = (
        bool(xl_raw.get("enabled", acc.get("extraLargeUI", False)))
        if initialExtraLargeUI is None else bool(initialExtraLargeUI)
    )
    tts_on, set_tts_on = pr.use_state(init_tts)
    xl_on, set_xl_on = pr.use_state(init_xl)
    exited_route, set_exited_route = pr.use_state(None)

    def _mount_route():
        svc.navigate("/pre-start/accessibility-settings", replace=True)
        return None

    pr.use_effect(_mount_route, ())

    def _toggle_tts(next_val):
        val = bool(next_val)
        set_tts_on(val)
        svc.call("vanillaTtsCommandGroup", "setTtsEnabled", val)
        if callable(onTtsChange):
            onTtsChange(val)

    def _toggle_xl(next_val):
        val = bool(next_val)
        set_xl_on(val)
        svc.call("vanillaExtraLargeUICommandGroup", "setExtraLargeUIEnabled", val)
        if callable(onExtraLargeUiChange):
            onExtraLargeUiChange(val)

    def _proceed():
        svc.call("coreOptionsCommandGroup", "setBoolOption", "TEXT_TO_SPEECH_DISCOVERED", True)
        if callable(onProceed):
            onProceed({"textToSpeech": tts_on, "extraLargeUI": xl_on})
            return
        _finish_to_main_menu(svc, set_exited_route)

    if exited_route == "/main-menu":
        return render_main_menu_fallback(services=svc, **options)

    def _wrap_dark_option_row(row_key, option_el):
        return pr.Panel(
            key=row_key,
            style=pr.Style(width="100%", flexShrink=0),
            children=[
                pr.Image(color=rgba_to_color(_ROW_TOP_BEVEL_RGBA), style=pr.Style(position=pr.Position.absolute, left=0, right=0, top=0, height=1.0, zIndex=1)),
                pr.Image(color=rgba_to_color(_ROW_BOT_BEVEL_RGBA), style=pr.Style(position=pr.Position.absolute, left=0, right=0, bottom=0, height=1.0, zIndex=1)),
                pr.Panel(style=pr.Style(width="100%", zIndex=2), children=option_el),
            ],
        )

    body_rows = [
        pr.Panel(
            style=pr.Style(width="100%", height=26.0, paddingHorizontal=8.0, justifyContent=pr.JustifyContent.center, flexShrink=0),
            children=OreText(content="默认辅助功能设置", variant="body_bold", color=palette_color("white")),
        ),
    ]
    if tts_unsupported:
        body_rows.append(
            pr.Panel(
                key="tts-not-supported-banner",
                style=pr.Style(width="100%", paddingHorizontal=10.0, paddingBottom=6.0),
                children=OreBanner(
                    role="neutral",
                    icon="Information",
                    text="文字转语音输出不支持所选语言。请前往主菜单的设置中更改语言。",
                ),
            )
        )
    body_rows.append(
        _wrap_dark_option_row(
            "row_tts_switch",
            OreOptionPanel(
                title="屏幕阅读器",
                description="语音旁白功能，可朗读并说明屏幕内容",
                disabled=tts_unsupported,
                showDivider=False,
                paddingLeft=12.0,
                paddingRight=12.0,
                control=OreSwitch(
                    testId="tts-switch",
                    checked=tts_on,
                    disabled=tts_unsupported,
                    onChange=_toggle_tts,
                ),
            ),
        )
    )
    body_rows.append(
        _wrap_dark_option_row(
            "row_extra_large_ui_switch",
            OreOptionPanel(
                title="超大用户界面",
                description="放大用户界面，便于查看和阅读",
                showDivider=False,
                paddingLeft=12.0,
                paddingRight=12.0,
                control=OreSwitch(
                    testId="extra-large-ui-switch",
                    checked=xl_on,
                    onChange=_toggle_xl,
                ),
            ),
        )
    )

    return WizardStepLayout(
        bare=True,
        narrow=True,
        cardWidth=303.0,
        bodyPaddingHorizontal=0.0,
        bodyPaddingVertical=0.0,
        bodyGap=0.0,
        backdropTexture=options.get("backdropTexture", "hbui/background-main"),
        children=body_rows,
        footer=[
            OreButton(
                testId="accessibility-proceed-button",
                label="继续",
                role="primary",
                fullWidth=True,
                onClick=_proceed,
            ),
        ],
    )


# =============================================================================
# 3. PreStartScreenSizeTemplate (`/pre-start/screen-size`, Mojang `DLe` + `MLe`)
# =============================================================================

@pr.Component
def PreStartScreenSizeTemplate(initialSafeZoneX=None, initialSafeZoneY=None,
                               defaultSafeZone=1.0, onConfirm=None, onReset=None,
                               services=None, **options):
    """Official Bedrock 1.26.71 `DLe` `/pre-start/screen-size` safe-zone calibration."""
    svc = resolve_template_services(services)
    b2, ctx = read_batch2_fixture(svc)
    sz_data = _merge_dict(b2.get("safeZone"), ctx.get("safeZone"))
    init_x = float(sz_data.get("x", 0.5)) * 100.0 if initialSafeZoneX is None else float(initialSafeZoneX) * 100.0
    init_y = float(sz_data.get("y", 0.5)) * 100.0 if initialSafeZoneY is None else float(initialSafeZoneY) * 100.0
    def_pct = float(defaultSafeZone) * 100.0
    exited_route, set_exited_route = pr.use_state(None)

    def _mount_route():
        svc.navigate("/pre-start/screen-size", replace=True)
        return None

    pr.use_effect(_mount_route, ())

    def _emit_safe_zone(sx_pct, sy_pct):
        x_val = round(float(sx_pct) / 100.0, 4)
        y_val = round(float(sy_pct) / 100.0, 4)
        all_val = round(min(float(sx_pct), float(sy_pct)) / 100.0, 4)
        svc.call("coreOptionsCommandGroup", "setFloatOption", "SAFE_ZONE_X", x_val)
        svc.call("coreOptionsCommandGroup", "setFloatOption", "SAFE_ZONE_Y", y_val)
        svc.call("coreOptionsCommandGroup", "setFloatOption", "SAFE_ZONE_ALL", all_val)

    def _handle_reset(dx_pct, dy_pct):
        _emit_safe_zone(dx_pct, dy_pct)
        if callable(onReset):
            onReset(dx_pct, dy_pct)

    def _handle_confirm(sx_pct, sy_pct):
        _emit_safe_zone(sx_pct, sy_pct)
        svc.call("coreOptionsCommandGroup", "setBoolOption", "HAS_SET_SAFE_ZONE", True)
        if callable(onConfirm):
            onConfirm(sx_pct, sy_pct)
            return
        _finish_to_main_menu(svc, set_exited_route)

    if exited_route == "/main-menu":
        return render_main_menu_fallback(services=svc, **options)

    return SafeZoneCalibrationTemplate(
        title="安全区",
        description="确保游戏在设备屏幕上呈现出色效果",
        resetLabel="重置",
        confirmLabel="确认",
        initialSizeX=init_x,
        initialSizeY=init_y,
        defaultSizeX=def_pct,
        defaultSizeY=def_pct,
        minPercent=0.0,
        maxPercent=100.0,
        step=0.1,
        confirmTestId="confirm-button",
        onChange=_emit_safe_zone,
        onReset=_handle_reset,
        onConfirm=_handle_confirm,
        backdropTexture=options.get("backdropTexture", "hbui/background-main"),
    )


# =============================================================================
# 4. PreStartPlatformSignInTemplate (`/pre-start/platform-sign-in`, Mojang `JLe`)
# =============================================================================

@pr.Component
def PreStartPlatformSignInTemplate(platform=None, onSignIn=None, onPlayOffline=None,
                                   services=None, **options):
    """Official Bedrock 1.26.71 `JLe` `/pre-start/platform-sign-in`."""
    svc = resolve_template_services(services)
    _b2, ctx = read_batch2_fixture(svc)
    signing_in, set_signing_in = pr.use_state(False)
    exited_route, set_exited_route = pr.use_state(None)

    def _mount_route():
        svc.navigate("/pre-start/platform-sign-in", replace=True)
        return None

    pr.use_effect(_mount_route, ())

    plat = coerce_utf8_bytes(platform or ctx.get("platform") or "").lower()
    if plat in ("nsa", "switch", "nintendo"):
        title_txt = "Nintendo 账号"
        body_txt = "登录 Nintendo 账号以关联此主机、访问在线服务并领取 My Nintendo 积分。"
    elif plat in ("psn", "playstation", "ps4", "ps5"):
        title_txt = "PlayStation™Network"
        body_txt = "登录 PlayStation™Network，与好友在线游玩，体验社交功能，并在商店发现新游戏。"
    else:
        title_txt = ""
        body_txt = ""

    def _handle_sign_in():
        set_signing_in(True)
        svc.call("vanillaAccountCommandGroup", "signInToPlatformNetwork")
        if callable(onSignIn):
            onSignIn()

    def _handle_offline():
        svc.call("coreOptionsCommandGroup", "setBoolOption", "SHOWN_PLATFORM_NETWORK_CONNECT_CONFIRMATION", True)
        if callable(onPlayOffline):
            onPlayOffline()
            return
        _finish_to_main_menu(svc, set_exited_route)

    if exited_route == "/main-menu":
        return render_main_menu_fallback(services=svc, **options)

    body_items = []
    if title_txt:
        body_items.append(OreText(content=title_txt, variant="body_bold", color=palette_color("white")))
    if body_txt:
        body_items.append(OreText(content=body_txt, variant="body", color=rgba_to_color(_DIMMER_RGBA)))
    if not body_items:
        body_items.append(pr.Panel(style=pr.Style(width="100%", height=0.0)))

    overlays = []
    if signing_in:
        overlays.append(
            OreModal(
                open=True,
                title="正在登录",
                hideCloseButton=True,
                closeOnScrim=False,
                width=220.0,
                children=pr.Panel(
                    style=pr.Style(width="100%", alignItems=pr.AlignItems.center, justifyContent=pr.JustifyContent.center, paddingVertical=8.0),
                    children=OreSpinner(size=18.0),
                ),
            )
        )

    return WizardStepLayout(
        bare=True,
        narrow=True,
        cardWidth=303.0,
        horizontalFooter=True,
        backdropTexture=options.get("backdropTexture", "hbui/background-main"),
        overlays=overlays,
        children=body_items,
        footer=[
            OreButton(
                label="登录",
                role="primary",
                onClick=_handle_sign_in,
                style=pr.Style(flexGrow=1, flexShrink=1, flexBasis=0),
            ),
            OreButton(
                label="离线游玩",
                role="secondary",
                onClick=_handle_offline,
                style=pr.Style(flexGrow=1, flexShrink=1, flexBasis=0),
            ),
        ],
    )


# =============================================================================
# 5. PreStartBrandMomentTemplate (`/pre-start/brand-moment/:phase?`, Mojang `xMe`)
# =============================================================================

@pr.Component
def PreStartBrandMomentTemplate(phase=None, forceShow=False, splashText=None,
                                onGetStarted=None, onMoreOptions=None,
                                services=None, **options):
    """Official Bedrock 1.26.71 `xMe` `/pre-start/brand-moment/:phase?`."""
    svc = resolve_template_services(services)
    vp = use_viewport()
    flow, _cloud, b2, _ctx = _resolve_pre_start_state(svc)
    dest_route, set_dest_route = pr.use_state(None)

    phase_s = coerce_utf8_bytes(phase or "")
    is_npp_landing = (phase_s == "new-player-path") or bool(flow.get("shouldShowNewPlayerPathLanding", False))
    should_show = bool(forceShow) or is_npp_landing or bool(flow.get("shouldShowBrandMoment", False))

    def _sync_route():
        if not should_show:
            svc.call("coreApplicationCommandGroup", "notifyStartupScreenReady")
            svc.navigate("/main-menu", replace=True)
            return None
        own = "/pre-start/brand-moment/new-player-path" if is_npp_landing else "/pre-start/brand-moment"
        svc.navigate(own, replace=True)
        return None

    pr.use_effect(_sync_route, (should_show, is_npp_landing))

    if (not should_show) or dest_route == "/main-menu":
        return render_main_menu_fallback(services=svc, **options)

    if dest_route == "/new-player-path/mode":
        from .new_player_path import NewPlayerPathModeTemplate
        return NewPlayerPathModeTemplate(services=svc)

    mm = b2.get("mainMenu") or {}
    splash = coerce_utf8_bytes(splashText if splashText is not None else (mm.get("splashText") or "离线 Ore UI 1.26.71!"))

    def _handle_get_started():
        svc.call("newPlayerPathLandingTelemetryCommandGroup", "recordGetStartedPressed")
        svc.navigate("/new-player-path/mode", replace=False)
        if callable(onGetStarted):
            onGetStarted()
            return
        set_dest_route("/new-player-path/mode")

    def _handle_more_options():
        svc.call("newPlayerPathLandingTelemetryCommandGroup", "recordMoreOptionsPressed")
        svc.call("coreOptionsCommandGroup", "setBoolOption", "HAS_DISMISSED_NEW_PLAYER_FLOW", True)
        if callable(onMoreOptions):
            onMoreOptions()
            return
        _finish_to_main_menu(svc, set_dest_route)

    if is_npp_landing:
        center_block = pr.Panel(
            key="new-player-path-landing",
            style=pr.Style(
                width=220.0,
                flexDirection=pr.FlexDirection.column,
                alignItems=pr.AlignItems.stretch,
                gap=6.0,
                marginTop=10.0,
            ),
            children=[
                OreButton(
                    testId="new-player-path-landing-get-started",
                    label="开始",
                    role="primary",
                    size="lg",
                    fullWidth=True,
                    onClick=_handle_get_started,
                ),
                OreButton(
                    testId="new-player-path-landing-more-options",
                    label="更多选项",
                    role="secondary",
                    size="md",
                    fullWidth=True,
                    onClick=_handle_more_options,
                ),
            ],
        )
    else:
        center_block = pr.Panel(
            key="brand-moment-loading",
            style=pr.Style(
                flexDirection=pr.FlexDirection.column,
                alignItems=pr.AlignItems.center,
                gap=6.0,
                marginTop=12.0,
            ),
            children=[
                OreSpinner(size=20.0),
                OreText(content="正在加载…", variant="row_title", color=palette_color("white"), align=pr.TextAlignment.center),
            ],
        )

    return pr.Panel(
        key="brand-moment",
        style=pr.Style(width="100%", height="100%"),
        children=_split_background(options.get("backdropTexture", "hbui/background-main"), vp) + [
            pr.Panel(
                style=pr.Style(
                    position=pr.Position.absolute,
                    left=0, top=0, right=0, bottom=0,
                    padding=16.0,
                    flexDirection=pr.FlexDirection.column,
                    alignItems=pr.AlignItems.center,
                    justifyContent=pr.JustifyContent.center,
                    gap=4.0,
                    zIndex=4,
                ),
                children=[
                    OreAssetImage(src="hbui/minecraft-logo", width=224.0, height=38.0, fit="contain"),
                    OreText(content=splash, variant="row_title", color=palette_color("notice_yellow"), align=pr.TextAlignment.center) if splash else None,
                    center_block,
                ],
            ),
            pr.Panel(
                style=pr.Style(position=pr.Position.absolute, right=6.0, bottom=4.0, zIndex=5),
                children=OreText(content="© Mojang AB v1.26.71", variant="caption", color=palette_color("white"), singleLine=True),
            ),
            OrePortalHost(),
            OreSkinPreloader(),
        ],
    )


# =============================================================================
# 6. PreStartAutoSaveTemplate (`/pre-start/auto-save`, Mojang `pLe`)
# =============================================================================

@pr.Component
def PreStartAutoSaveTemplate(onContinue=None, services=None, **options):
    """Official Bedrock 1.26.71 `pLe` `/pre-start/auto-save` chest notice screen."""
    svc = resolve_template_services(services)
    exited_route, set_exited_route = pr.use_state(None)

    def _mount_route():
        svc.navigate("/pre-start/auto-save", replace=True)
        return None

    pr.use_effect(_mount_route, ())

    def _acknowledge():
        svc.call("coreOptionsCommandGroup", "setBoolOption", "ACK_AUTO_SAVE", True)
        if callable(onContinue):
            onContinue()
            return
        _finish_to_main_menu(svc, set_exited_route)

    if exited_route == "/main-menu":
        return render_main_menu_fallback(services=svc, **options)

    show_btn = bool(options.get("showContinueButton", False))
    footer_els = [
        OreButton(label="继续", role="primary", fullWidth=True, onClick=_acknowledge),
    ] if show_btn else None

    return WizardStepLayout(
        bare=True,
        narrow=True,
        cardWidth=260.0,
        backdropTexture=options.get("backdropTexture", "hbui/background-main"),
        children=[
            pr.Panel(
                key="auto-save-bubble",
                style=pr.Style(
                    width="100%",
                    paddingVertical=8.0,
                    flexDirection=pr.FlexDirection.column,
                    alignItems=pr.AlignItems.center,
                    gap=8.0,
                ),
                children=[
                    OreAssetImage(src="hbui/auto_save_single", width=24.0, height=40.0, fit="contain"),
                    OreText(
                        content="当你看到此图标时，我们正在保存你的游戏。当屏幕上出现此图标时，请不要关闭你的设备。",
                        variant="body",
                        color=palette_color("white"),
                        align=pr.TextAlignment.center,
                    ),
                ],
            ),
        ],
        footer=footer_els,
    )


# =============================================================================
# 7. PreStartMsaProfileTemplate (`/pre-start/msa-profile`, Mojang `CLe` / `gLe`)
# =============================================================================

@pr.Component
def PreStartMsaProfileTemplate(profile=None, loading=False, error=False,
                               returnTo="/main-menu", isPreStart=True,
                               onConfirm=None, services=None, **options):
    """Official Bedrock 1.26.71 `CLe` / `gLe` `/pre-start/msa-profile` account confirmation."""
    svc = resolve_template_services(services)
    vp = use_viewport()
    b2, ctx = read_batch2_fixture(svc)
    prof = _merge_dict(b2.get("xblPlayerProfile"), ctx.get("vanilla.menus.xblPlayerProfile"))
    prof = _merge_dict(prof, profile)
    exited_route, set_exited_route = pr.use_state(None)

    def _mount_route():
        own = coerce_utf8_bytes(options.get("route") or "/pre-start/msa-profile")
        svc.navigate(own, replace=True)
        return None

    pr.use_effect(_mount_route, ())

    def _handle_confirm():
        if isPreStart:
            fire_button_telemetry(svc, "PreStartMsaLinkedProfileScreen_LetsPlayButton_OreUI", {})
        if callable(onConfirm):
            onConfirm()
            return
        _finish_to_main_menu(svc, set_exited_route, render_route=returnTo)

    if exited_route == "/main-menu":
        return render_main_menu_fallback(services=svc, **options)

    if bool(loading):
        return pr.Panel(
            key="msa_profile_loading",
            style=pr.Style(width="100%", height="100%"),
            children=_split_background(options.get("backdropTexture", "hbui/background-main"), vp) + [
                pr.Panel(
                    style=pr.Style(
                        position=pr.Position.absolute,
                        left=0, top=0, right=0, bottom=0,
                        alignItems=pr.AlignItems.center,
                        justifyContent=pr.JustifyContent.center,
                        zIndex=4,
                    ),
                    children=OreSpinner(size=22.0),
                ),
            ],
        )

    name = coerce_utf8_bytes(prof.get("name") or "")
    gamerscore = prof.get("gamerscore", 0)
    avatar_url = coerce_utf8_bytes(prof.get("xboxAvatarUrl") or "")
    show_error = bool(error) or (not name)

    heading_text = "出错了" if show_error else ("欢迎，%s！" % name)
    body_text = (
        "无法访问 MSA 个人资料信息。"
        if show_error else
        "你已使用 Xbox 简介连接到《Minecraft》。请在 http://aka.ms/accountsettings 更改你的 Xbox 设置并了解更多内容。Microsoft 服务协议和隐私声明将适用于此处。"
    )

    avatar_src = avatar_url if (not show_error and avatar_url) else "hbui/steve-thumb"
    avatar_fb = resolve_protocol_fallback(avatar_src) if is_protocol_uri(avatar_src) else None
    if avatar_fb is not None and avatar_fb[1] and avatar_fb[2]:
        avatar_img = CoreOreImage(
            src=avatar_fb[0],
            width=49.0,
            height=49.0,
            fit="fill",
            smooth=False,
            uv=(0.0, 0.0),
            uvSize=(float(avatar_fb[1]) - 0.01, float(avatar_fb[2]) - 0.01),
        )
    else:
        avatar_img = OreAssetImage(
            src=avatar_src,
            width=49.0,
            height=49.0,
            fit="fill",
            smooth=False,
        )

    profile_children = [
        OreText(
            content=heading_text,
            variant="title",
            color=palette_color("white"),
            align=pr.TextAlignment.center,
        ),
        pr.Panel(
            style=pr.Style(
                width="100%",
                marginTop=4.0,
                flexDirection=pr.FlexDirection.column,
                alignItems=pr.AlignItems.center,
                gap=4.0,
            ),
            children=[
                pr.Panel(
                    key="player-avatar-profile",
                    style=pr.Style(width=51.0, height=51.0, flexShrink=0),
                    children=[
                        pr.Image(
                            color=palette_color("border_dark"),
                            style=pr.Style(position=pr.Position.absolute, left=0, top=0, right=0, bottom=0, zIndex=1),
                        ),
                        pr.Panel(
                            style=pr.Style(position=pr.Position.absolute, left=1.0, top=1.0, width=49.0, height=49.0, zIndex=2),
                            children=avatar_img,
                        ),
                    ],
                ),
                pr.Panel(
                    style=pr.Style(height=10.0, paddingLeft=2.0, flexDirection=pr.FlexDirection.row, alignItems=pr.AlignItems.center, gap=3.0),
                    children=[
                        pr.Image(
                            src=_GAMERSCORE_SMALL_SRC,
                            color=palette_color("white"),
                            style=pr.Style(width=7.0, height=7.0, flexShrink=0),
                        ),
                        OreText(content=str(gamerscore), variant="body_sans", color=palette_color("white"), singleLine=True),
                    ],
                ) if not show_error else None,
            ],
        ),
        OreText(content=body_text, variant="body", color=palette_color("white"), style=pr.Style(marginTop=6.0)),
    ]

    return WizardStepLayout(
        bare=True,
        narrow=True,
        cardWidth=303.0,
        bodyPaddingHorizontal=8.0,
        bodyPaddingTop=8.0,
        bodyPaddingBottom=8.0,
        bodyGap=0.0,
        backdropTexture=options.get("backdropTexture", "hbui/background-main"),
        children=profile_children,
        footer=[
            OreButton(
                label="开始游戏",
                role="primary",
                fullWidth=True,
                onClick=_handle_confirm,
            ),
        ],
    )


# =============================================================================
# 8. PreStartFirstTimeSignInTemplate (`/pre-start/first-time-sign-in`, `LLe`)
# =============================================================================

@pr.Component
def PreStartFirstTimeSignInTemplate(platform=None, showExternalDevice=False,
                                    externalCode="M7X4-9K2P",
                                    verificationUrl="https://microsoft.com/link",
                                    onSignIn=None, onLater=None, onClose=None,
                                    services=None, **options):
    """Official Bedrock 1.26.71 `LLe` / `ALe` `/pre-start/first-time-sign-in`."""
    svc = resolve_template_services(services)
    _b2, ctx = read_batch2_fixture(svc)
    ext_open, set_ext_open = pr.use_state(bool(showExternalDevice))
    exited_route, set_exited_route = pr.use_state(None)

    def _on_mount():
        svc.navigate("/pre-start/first-time-sign-in", replace=True)
        return None

    pr.use_effect(_on_mount, ())

    plat = coerce_utf8_bytes(platform or ctx.get("platform") or "").lower()
    bullets = _FIRST_TIME_SIGNIN_BULLETS_PS if plat in ("psn", "playstation", "ps4", "ps5") else _FIRST_TIME_SIGNIN_BULLETS

    def _handle_sign_in():
        fire_button_telemetry(svc, "FirstTimeSignInScreen_SignInButton_OreUI", {})
        svc.call("vanillaAccountCommandGroup", "signInToXboxLive")
        if callable(onSignIn):
            onSignIn()

    def _handle_later():
        fire_button_telemetry(svc, "FirstTimeSignInScreen_MaybeLaterButton_OreUI", {})
        if callable(onLater):
            onLater()
            return
        _finish_to_main_menu(svc, set_exited_route)

    if exited_route == "/main-menu":
        return render_main_menu_fallback(services=svc, **options)

    if ext_open:
        return WizardStepLayout(
            bare=True,
            narrow=True,
            cardWidth=320.0,
            backdropTexture=options.get("backdropTexture", "hbui/background-main"),
            children=[
                OreText(content="登录", variant="title", color=palette_color("white"), align=pr.TextAlignment.center),
                OreText(content="使用免费 Microsoft 账户登录，体验 Minecraft 的完整世界。", variant="body", color=rgba_to_color(_DIMMER_RGBA), align=pr.TextAlignment.center),
                OreText(content="1. 请在其他设备上访问该网站：", variant="body", color=palette_color("white")),
                pr.Panel(
                    style=pr.Style(width="100%", paddingHorizontal=8.0, paddingVertical=4.0),
                    children=[
                        pr.Image(color=rgba_to_color(_DARK_BOX_RGBA), style=pr.Style(position=pr.Position.absolute, left=0, top=0, right=0, bottom=0, zIndex=1)),
                        pr.Panel(style=pr.Style(zIndex=2), children=OreText(content=coerce_utf8_bytes(verificationUrl), variant="row_title", color=palette_color("white"))),
                    ],
                ),
                OreText(content="2. 出现提示时，请输入以下代码：", variant="body", color=palette_color("white")),
                pr.Panel(
                    style=pr.Style(width="100%", paddingHorizontal=8.0, paddingVertical=4.0),
                    children=[
                        pr.Image(color=rgba_to_color(_DARK_BOX_RGBA), style=pr.Style(position=pr.Position.absolute, left=0, top=0, right=0, bottom=0, zIndex=1)),
                        pr.Panel(style=pr.Style(zIndex=2), children=OreText(content=coerce_utf8_bytes(externalCode), variant="row_title", color=palette_color("white"))),
                    ],
                ),
            ],
            footer=[
                OreButton(label="返回", role="secondary", fullWidth=True, onClick=partial(set_ext_open, False)),
            ],
        )

    split_card = FeaturePromoSplitCard(
        heading="欢迎来到《我的世界》！",
        leadText="立即使用您的 Microsoft 帐户登录以解锁各种功能，包括：",
        bullets=bullets,
        footnote="没有 Microsoft 帐户？立即免费创建一个！",
        artTexture="hbui/sign-in_prompts_launch_260x128",
        artWidth=250.0,
        artHeight=123.0,
        twoCardSplit=True,
        horizontalButtons=False,
        buttons=[
            OreButton(
                testId="first-time-sign-in-button",
                label="立即登录",
                role="primary",
                fullWidth=True,
                onClick=_handle_sign_in,
            ),
            OreButton(
                testId="first-time-sign-in-later-button",
                label="以后再说",
                role="secondary",
                fullWidth=True,
                onClick=_handle_later,
            ),
        ],
    )

    return WizardStepLayout(
        bare=True,
        framed=False,
        backdropTexture=options.get("backdropTexture", "hbui/background-main"),
        children=split_card,
    )


# =============================================================================
# 9. CloudSyncTemplate (`/cloud-sync`, Mojang `XLe` + `$Le`)
# =============================================================================

@pr.Component
def CloudSyncTemplate(status=None, isBlocking=None, showCancelButton=None,
                      redirectTo=None, cloudSyncFlow=None, onCancel=None,
                      onComplete=None, services=None, **options):
    """Official Bedrock 1.26.71 `XLe` + `$Le` `/cloud-sync` 5-state sync modal/screen."""
    svc = resolve_template_services(services)
    vp = use_viewport()
    _flow, cloud, _b2, _ctx = _resolve_pre_start_state(svc, prop_cloud=cloudSyncFlow)

    eff_status = int(cloud.get("status", CLOUD_SYNC_IDLE)) if status is None else int(status)
    eff_blocking = bool(cloud.get("isBlocking", eff_status != CLOUD_SYNC_IDLE)) if isBlocking is None else bool(isBlocking)
    eff_cancel = bool(cloud.get("showCancelButton", False)) if showCancelButton is None else bool(showCancelButton)
    target_after = coerce_utf8_bytes(redirectTo or "/main-menu")
    if target_after == "/pre-start":
        target_after = "/main-menu"

    ack_ref = pr.use_ref(False)
    cancelled, set_cancelled = pr.use_state(False)
    should_redirect = (not eff_blocking) and (eff_status == CLOUD_SYNC_IDLE)

    def _sync_idle():
        if should_redirect and not ack_ref.current:
            ack_ref.current = True
            svc.call("vanillaCloudSyncFlowCommandGroup", "acknowledge")
            if target_after == "/main-menu":
                svc.call("coreApplicationCommandGroup", "notifyStartupScreenReady")
            svc.navigate(target_after, replace=True)
            if callable(onComplete):
                onComplete(target_after)
            return None
        if not should_redirect:
            svc.navigate("/cloud-sync", replace=True)
        return None

    pr.use_effect(_sync_idle, (should_redirect, target_after))

    def _handle_cancel():
        fire_button_telemetry(svc, "CloudSyncScreen_Cancel_OreUI", {})
        svc.call("vanillaCloudSyncFlowCommandGroup", "cancel")
        if callable(onCancel):
            onCancel()
            return
        set_cancelled(True)
        svc.call("coreApplicationCommandGroup", "notifyStartupScreenReady")
        svc.navigate(target_after, replace=True)

    if should_redirect or cancelled:
        return render_main_menu_fallback(services=svc, **options)

    if eff_status == CLOUD_SYNC_RESOLVING:
        return pr.Panel(
            key="cloud-sync-resolving",
            style=pr.Style(width="100%", height="100%"),
            children=_split_background(options.get("backdropTexture", "hbui/background-main"), vp) + [
                pr.Panel(
                    style=pr.Style(
                        position=pr.Position.absolute,
                        left=0, top=0, right=0, bottom=0,
                        flexDirection=pr.FlexDirection.column,
                        alignItems=pr.AlignItems.center,
                        justifyContent=pr.JustifyContent.center,
                        gap=8.0,
                        zIndex=4,
                    ),
                    children=[
                        OreSpinner(size=22.0),
                        OreText(content="正在为你登录……", variant="row_title", color=palette_color("white"), align=pr.TextAlignment.center),
                    ],
                ),
                OrePortalHost(),
                OreSkinPreloader(),
            ],
        )

    if eff_status == CLOUD_SYNC_ERROR:
        msg = "用户数据同步失败。"
    elif eff_status == CLOUD_SYNC_DONE:
        msg = "完成！"
    else:
        msg = "这可能需要一点时间……"

    modal_body = [
        OreText(content=msg, variant="body", color=palette_color("white"), align=pr.TextAlignment.center),
    ]
    if eff_status == CLOUD_SYNC_WAITING:
        modal_body.append(
            pr.Panel(
                style=pr.Style(width="100%", alignItems=pr.AlignItems.center, paddingTop=4.0),
                children=OreSpinner(size=18.0),
            )
        )

    footer_btns = [
        OreButton(
            testId="cloud-sync-cancel-button",
            label="取消",
            role="secondary",
            fullWidth=True,
            onClick=_handle_cancel,
        ),
    ] if eff_cancel else None

    return pr.Panel(
        key="cloud_sync_screen",
        style=pr.Style(width="100%", height="100%"),
        children=_split_background(options.get("backdropTexture", "hbui/background-main"), vp) + [
            OreModal(
                open=True,
                title="正在同步用户数据",
                hideCloseButton=True,
                closeOnScrim=False,
                width=240.0,
                footer=footer_btns,
                horizontalFooter=False,
                children=pr.Panel(
                    style=pr.Style(width="100%", flexDirection=pr.FlexDirection.column, alignItems=pr.AlignItems.center, gap=6.0),
                    children=modal_body,
                ),
            ),
            OreSnackbarHost(),
            OreToastHost(),
            OrePortalHost(),
            OreSkinPreloader(),
        ],
    )


__all__ = [
    "CLOUD_SYNC_DONE",
    "CLOUD_SYNC_ERROR",
    "CLOUD_SYNC_IDLE",
    "CLOUD_SYNC_RESOLVING",
    "CLOUD_SYNC_WAITING",
    "CloudSyncTemplate",
    "PreStartAccessibilitySettingsTemplate",
    "PreStartAutoSaveTemplate",
    "PreStartBrandMomentTemplate",
    "PreStartFirstTimeSignInTemplate",
    "PreStartMsaProfileTemplate",
    "PreStartPlatformSignInTemplate",
    "PreStartScreenSizeTemplate",
    "PreStartTemplate",
    "resolve_pre_start_target",
]
