# -*- coding: utf-8 -*-
# pylint: disable=unexpected-keyword-arg,E1123
"""Official Bedrock 1.26.71 Play Prompts & System Screens (`_play_prompts.py`, Python 2.7).

Implements:
  - `OnlinePlayWarningTemplate` (`/online-play-warning/<kind>/<id>[?isFriendWorld=true]`)
    covering all 5 official kinds (`LAN`, friend-world, `realm`, `third-party`, `external`),
    automatic `loadNetworkWorldDetails` calls, cellular mobile-data gate (`移动数据被阻止`),
    and exact `joinLanServer` / `joinFriendServer` / `joinRealm` / `joinThirdPartyServer` calls.
  - `JoinExperienceTemplate` (`/join-experience/<experienceId>`) with UUID validation.
  - `MobileDataBlockedTemplate` (`/mobile-data-blocked-modal/show-modal`).
  - `RenderDistanceWarningTemplate` (`/render-distance-warning-modal`).
  - `TouchControlSelectionTemplate` (`/touch-control-selection` & `/play/touch-control-selection/<id>`).
"""

from functools import partial
import re

from ..components import (
    OreButton,
    OreModal,
    OreNavigationBar,
    OreRadio,
    OreSnackbarHost,
    OreText,
    OreToastHost,
)
from ..components.containers import _split_background
from ..core import (
    get_pyreact,
    palette_color,
    queue_snackbar,
    set_current_route,
    use_navigation_stack,
    use_viewport,
)
from ..core._page_cache import coerce_utf8_bytes
from ..tokens.harness_fixtures import get_runtime_context, record_host_call

pr = get_pyreact()

_UUID_RE = re.compile(r"^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}$")

_TOUCH_MODES = (
    ("joystick", "通过摇杆与瞄准十字线", "拖动摇杆进行移动。拖动其他任何位置四处浏览。轻触并按住方块可与它们进行互动。"),
    ("crosshair", "通过摇杆与轻触进行互动", "使用摇杆移动，轻触屏幕上的任意方块即可直接交互。"),
    ("dpad", "通过方向键与轻触进行互动", "使用经典方向键移动，并轻触世界中的方块进行互动。"),
)


def _is_cellular_blocked():
    ctx = get_runtime_context() or {}
    if ctx.get("isCellular"):
        return True
    raw = ctx.get("raw_fixture") or {}
    net = raw.get("core.device.network") or {}
    return bool(net.get("onlyCellularAvailable", False))


def _dispatch_join_target(kind, target_id, is_friend_world):
    tid = coerce_utf8_bytes(target_id or "")
    if kind == "LAN":
        if is_friend_world:
            record_host_call("vanilla.networkWorldJoiner", "joinFriendServer", tid)
        else:
            record_host_call("vanilla.networkWorldJoiner", "joinLanServer", tid)
    elif kind == "realm":
        record_host_call("vanilla.networkWorldJoiner", "joinRealm", tid)
    elif kind == "external":
        record_host_call("vanilla.networkWorldJoiner", "joinExternalServer", tid)
    else:
        record_host_call("vanilla.networkWorldJoiner", "joinThirdPartyServer", tid)


def _build_main_menu_stub():
    """Minimal Main Menu destination surface when standalone system modals exit to `/main-menu`."""
    vp = use_viewport()
    return pr.Panel(
        key="main_menu_return_view",
        style=pr.Style(width="100%", height="100%"),
        children=_split_background("hbui/background-main", vp) + [
            pr.Panel(
                style=pr.Style(
                    position=pr.Position.absolute, left=0, top=0, right=0, bottom=0,
                    flexDirection=pr.FlexDirection.column, zIndex=4,
                ),
                children=[
                    OreNavigationBar(title="Minecraft", showBack=False, socialLabel="社交 (2)"),
                    pr.Panel(
                        style=pr.Style(
                            width="100%", flexGrow=1, flexShrink=1,
                            flexDirection=pr.FlexDirection.column,
                            alignItems=pr.AlignItems.center,
                            justifyContent=pr.JustifyContent.center,
                            gap=6.0,
                        ),
                        children=[
                            OreButton(label="开始游戏", role="primary", size="lg", style=pr.Style(width=180.0)),
                            OreButton(label="市场", role="secondary", size="md", style=pr.Style(width=180.0)),
                            OreButton(label="设置", role="secondary", size="md", style=pr.Style(width=180.0)),
                        ],
                    ),
                ],
            ),
        ],
    )


@pr.Component
def OnlinePlayWarningTemplate(kind="LAN", targetId="", isFriendWorld=False, returnRoute="/main-menu", onBack=None, onComplete=None, **options):
    """Official Bedrock 1.26.71 `TAe` `/online-play-warning/<kind>/<id>` warning & cellular gate."""
    mobile_blocked, set_mobile_blocked = pr.use_state(False)
    exited_to_menu, set_exited_to_menu = pr.use_state(False)
    loaded_ref = pr.use_ref(False)
    vp = use_viewport()

    k = coerce_utf8_bytes(kind or "LAN")
    tid = coerce_utf8_bytes(targetId or "")
    ret_r = coerce_utf8_bytes(returnRoute or "/main-menu")
    is_fw = bool(isFriendWorld)
    route_str = "/online-play-warning/%s/%s%s" % (k, tid, "?isFriendWorld=true" if is_fw else "")

    def _on_mount():
        set_current_route(route_str, replace=True)
        if not loaded_ref.current:
            loaded_ref.current = True
            if k == "external" and tid:
                record_host_call("vanilla.networkWorldDetails", "loadNetworkWorldDetails", tid, 1)
            elif k == "realm" and tid:
                record_host_call("vanilla.networkWorldDetails", "loadNetworkWorldDetails", tid, 2)
        return None

    pr.use_effect(_on_mount, (k, tid, is_fw))

    def _go_back():
        if callable(onBack):
            onBack()
        else:
            set_current_route(ret_r, replace=True)
            set_exited_to_menu(True)

    use_navigation_stack(_go_back)

    def _finish_join():
        _dispatch_join_target(k, tid, is_fw)
        if callable(onComplete):
            onComplete(tid)
        elif callable(onBack):
            onBack()
        else:
            set_current_route(ret_r, replace=True)
            set_exited_to_menu(True)

    def _on_proceed():
        needs_cellular_check = _is_cellular_blocked() and (not (k == "LAN" and (not is_fw)))
        if needs_cellular_check:
            set_mobile_blocked(True)
            return
        _finish_join()

    def _on_mobile_allow_once():
        set_mobile_blocked(False)
        _finish_join()

    def _on_mobile_settings():
        set_mobile_blocked(False)
        set_current_route("/settings/general", replace=False)
        queue_snackbar("打开通用设置")

    if exited_to_menu:
        return _build_main_menu_stub()

    is_ext = (k == "external")
    modal_title = "注意：第三方线上游戏" if is_ext else "线上游戏未分级"
    modal_body = (
        "您将连接到由第三方运营的外部服务器，其内容、规则与隐私政策不受 Mojang 控制。"
        if is_ext else
        "线上游戏可能会含有聊天消息或其他用户创作的内容，这些内容未经评级，可能并不适合所有年龄段。"
    )

    active_modal = (
        OreModal(
            open=True,
            title="移动数据被阻止",
            width=252.0,
            onClose=partial(set_mobile_blocked, False),
            horizontalFooter=False,
            footer=[
                OreButton(label="使用数据玩（仅这一次）", role="primary", fullWidth=True, onClick=_on_mobile_allow_once),
                OreButton(label="更改设置", role="secondary", fullWidth=True, onClick=_on_mobile_settings),
                OreButton(label="取消", role="secondary", fullWidth=True, onClick=partial(set_mobile_blocked, False)),
            ],
            children=pr.Panel(
                style=pr.Style(width="100%", flexDirection=pr.FlexDirection.column, gap=6.0),
                children=[
                    OreText(content="您当前的设置仅允许通过 Wi-Fi 在线玩游戏。您仍然想使用移动数据吗？", variant="body", color=palette_color("white")),
                    OreText(content="使用移动数据可能会产生额外的数据费用。", variant="body", color=palette_color("secondary_grey")),
                ],
            ),
        )
        if mobile_blocked else
        OreModal(
            open=True,
            title=modal_title,
            width=244.0,
            onClose=_go_back,
            footer=[
                OreButton(label="返回", role="secondary", size="md", onClick=_go_back, style=pr.Style(flexGrow=1, flexBasis=0)),
                OreButton(label="继续", role="primary", size="md", onClick=_on_proceed, style=pr.Style(flexGrow=1, flexBasis=0)),
            ],
            children=OreText(content=modal_body, variant="body", color=palette_color("white")),
        )
    )

    return pr.Panel(
        key="online_play_warning_screen",
        style=pr.Style(width="100%", height="100%"),
        children=_split_background(options.get("backdropTexture", "hbui/background-main"), vp) + [
            pr.Panel(
                style=pr.Style(position=pr.Position.absolute, left=0, top=0, right=0, bottom=0, flexDirection=pr.FlexDirection.column, zIndex=4),
                children=[OreNavigationBar(title="游戏", showBack=True, onBack=_go_back)],
            ),
            active_modal,
            OreSnackbarHost(),
            OreToastHost(),
        ],
    )


@pr.Component
def JoinExperienceTemplate(experienceId="", onBack=None, **options):
    """Official Bedrock 1.26.71 `/join-experience/<experienceId>` UUID gate."""
    eid = coerce_utf8_bytes(experienceId or "")
    if _UUID_RE.match(eid):
        return OnlinePlayWarningTemplate(
            kind="third-party",
            targetId=eid,
            returnRoute="/main-menu",
            onBack=onBack,
            **options
        )
    vp = use_viewport()

    def _sync():
        set_current_route("/join-experience/" + eid, replace=True)
        return None

    pr.use_effect(_sync, (eid,))
    return pr.Panel(
        key="join_experience_invalid",
        style=pr.Style(width="100%", height="100%"),
        children=_split_background(options.get("backdropTexture", "hbui/background-main"), vp) + [
            OreModal(
                open=True,
                title="无法加入体验",
                width=240.0,
                onClose=onBack,
                footer=[OreButton(label="返回", role="secondary", fullWidth=True, onClick=onBack)],
                children=OreText(content="请稍后再试。", variant="body", color=palette_color("white")),
            ),
        ],
    )


@pr.Component
def MobileDataBlockedTemplate(onBack=None, **options):
    """Official Bedrock 1.26.71 `/mobile-data-blocked-modal/show-modal` standalone prompt."""
    exited, set_exited = pr.use_state(False)
    vp = use_viewport()

    def _use_once():
        record_host_call("vanilla.mobileData", "setUseMobileDataOnce", True)
        set_current_route("/play/all", replace=True)
        set_exited(True)

    def _open_settings():
        record_host_call("vanilla.telemetry", "fireEventButtonPressed", "MobileDataBlockedModal_Settings_Page_Link")
        set_current_route("/mobile-data-blocked-modal/links/settings-page", replace=False)

    if exited:
        return _build_main_menu_stub()

    return pr.Panel(
        key="mobile_data_blocked_screen",
        style=pr.Style(width="100%", height="100%"),
        children=_split_background(options.get("backdropTexture", "hbui/background-main"), vp) + [
            OreModal(
                open=True,
                title="移动数据被阻止",
                width=256.0,
                onClose=onBack,
                horizontalFooter=False,
                footer=[
                    OreButton(label="使用数据玩（仅这一次）", role="primary", fullWidth=True, onClick=_use_once),
                    OreButton(label="更改设置", role="secondary", fullWidth=True, onClick=_open_settings),
                ],
                children=pr.Panel(
                    style=pr.Style(width="100%", flexDirection=pr.FlexDirection.column, gap=6.0),
                    children=[
                        OreText(content="您当前的设置仅允许通过 Wi-Fi 在线玩游戏。您仍然想使用移动数据吗？", variant="body", color=palette_color("white")),
                        OreText(content="使用移动数据可能会产生额外的数据费用。", variant="body", color=palette_color("secondary_grey")),
                    ],
                ),
            ),
        ],
    )


@pr.Component
def RenderDistanceWarningTemplate(onBack=None, **options):
    """Official Bedrock 1.26.71 `/render-distance-warning-modal` prompt."""
    exited, set_exited = pr.use_state(False)
    vp = use_viewport()

    def _apply_rec():
        record_host_call("vanilla.renderDistanceWarning", "applyRecommendedRenderDistance")
        set_current_route("/main-menu", replace=True)
        set_exited(True)

    def _keep_cur():
        record_host_call("vanilla.renderDistanceWarning", "keepCurrentRenderDistance")
        set_current_route("/main-menu", replace=True)
        set_exited(True)

    if exited:
        return _build_main_menu_stub()

    return pr.Panel(
        key="render_distance_warning_screen",
        style=pr.Style(width="100%", height="100%"),
        children=_split_background(options.get("backdropTexture", "hbui/background-main"), vp) + [
            OreModal(
                open=True,
                title="性能优化",
                width=260.0,
                onClose=onBack,
                horizontalFooter=False,
                footer=[
                    OreButton(label="使用推荐的设置 （12 个区块）", role="primary", fullWidth=True, onClick=_apply_rec),
                    OreButton(label="使用当前设置 （ 个区块）", role="secondary", fullWidth=True, onClick=_keep_cur),
                ],
                children=pr.Panel(
                    style=pr.Style(width="100%", flexDirection=pr.FlexDirection.column, gap=6.0),
                    children=[
                        OreText(content="通过为您的设备优化渲染距离设置，您可以获得更好的性能。", variant="body", color=palette_color("white")),
                        OreText(content="使用这些推荐的设置可缩短您在游戏中的视野范围，确保游戏体验更流畅。", variant="body", color=palette_color("secondary_grey")),
                    ],
                ),
            ),
        ],
    )


@pr.Component
def TouchControlSelectionTemplate(worldId=None, onBack=None, **options):
    """Official Bedrock 1.26.71 `/touch-control-selection` & `/play/touch-control-selection/<id>`."""
    selected, set_selected = pr.use_state("joystick")
    done_mode, set_done_mode = pr.use_state(None)
    vp = use_viewport()
    wid = coerce_utf8_bytes(worldId or "")

    def _apply():
        if wid:
            record_host_call("vanilla.worldStartup", "startLocalWorld", wid)
            set_current_route("/play/all", replace=True)
            set_done_mode("play")
        else:
            record_host_call("coreOptionsCommandGroup", "setTouchControlScheme", selected)
            set_current_route("/main-menu", replace=True)
            set_done_mode("menu")

    if done_mode == "menu":
        return _build_main_menu_stub()
    if done_mode == "play":
        from .play_screen import PlayTemplate
        return PlayTemplate(initialTab="all")

    cur_desc = next((d for k, _l, d in _TOUCH_MODES if k == selected), _TOUCH_MODES[0][2])
    mode_rows = [
        OreRadio(
            key="touch_mode_" + mk,
            label=mlbl,
            selected=(selected == mk),
            onSelect=partial(set_selected, mk),
            style=pr.Style(width="100%", height=24.0),
        )
        for mk, mlbl, _mdesc in _TOUCH_MODES
    ]

    return pr.Panel(
        key="touch_control_selection_screen",
        style=pr.Style(width="100%", height="100%"),
        children=_split_background(options.get("backdropTexture", "hbui/background-main"), vp) + [
            pr.Panel(
                style=pr.Style(position=pr.Position.absolute, left=0, top=0, right=0, bottom=0, flexDirection=pr.FlexDirection.column, zIndex=4),
                children=[
                    OreNavigationBar(title="控制模式", showBack=True, onBack=onBack),
                    pr.Panel(
                        style=pr.Style(
                            width="100%", flexGrow=1, flexShrink=1, padding=16.0,
                            flexDirection=pr.FlexDirection.column, alignItems=pr.AlignItems.center,
                            justifyContent=pr.JustifyContent.center, gap=8.0,
                        ),
                        children=[
                            pr.Panel(
                                style=pr.Style(width=320.0, maxWidth="94%", padding=12.0, flexDirection=pr.FlexDirection.column, gap=6.0),
                                children=[
                                    pr.Image(color=palette_color("border_dark"), style=pr.Style(position=pr.Position.absolute, left=0, top=0, right=0, bottom=0, zIndex=1)),
                                    pr.Image(color=palette_color("bg_surface"), style=pr.Style(position=pr.Position.absolute, left=1, top=1, right=1, bottom=1, zIndex=2)),
                                    pr.Panel(
                                        style=pr.Style(width="100%", flexDirection=pr.FlexDirection.column, gap=6.0, zIndex=3),
                                        children=[
                                            OreText(content="选择控制模式", variant="title", color=palette_color("white")),
                                            OreText(content=cur_desc, variant="body", color=palette_color("secondary_grey")),
                                        ] + mode_rows + [
                                            OreButton(
                                                key="select-touch-control-button",
                                                testId="select-touch-control-button",
                                                label="选择",
                                                role="primary",
                                                fullWidth=True,
                                                onClick=_apply,
                                                style=pr.Style(marginTop=4.0),
                                            ),
                                        ],
                                    ),
                                ],
                            ),
                        ],
                    ),
                ],
            ),
            OreSnackbarHost(),
            OreToastHost(),
        ],
    )
