# -*- coding: utf-8 -*-
# pylint: disable=unexpected-keyword-arg,E1123
"""Official Bedrock 1.26.71 Idle Route & Global Overlays (`_global_overlays.py`, Python 2.7).

Implements reusable Layer 2 templates and global chrome overlays:
  - `IdleOverlayTemplate` (`/idle-route`, `M4`): dimmed panorama, animated/still
    sleeping Steve/Alex + dream sprite bubble, wake-on-click / wake-on-key.
  - `GlobalModalManager` (`um`): top-level declarative & imperative modal stack.
  - `GlobalErrorModal` (`JS`): global ErrorBoundary fallback modal with safe back.
  - `GlobalServerJoinOverlay` (`U3` / `F3`): party eligibility check, server joining
    progress, capacity/ineligible warnings, and experience join error modal.
  - `GlobalInputLegendHost` (`LE`): bottom input-legend host (auto-hides on touch).
  - `GlobalTexturePreloader` (`BDe`): first-frame offscreen texture & skin preloader.
  - `resolve_default_root_redirect` (`Dy`): `/` -> `/create-new-world/general` helper.
"""

from functools import partial

from ..components import (
    NineSlicePanel,
    OreAnimatedSprite,
    OreButton,
    OreIcon,
    OreImage,
    OreInputLegend,
    OreModal,
    OreProgressBar,
    OreSpinner,
    OreTag,
    OreText,
    PlayerAvatar,
)
from ..components.containers import _split_background
from ..components._utils import normalize_children_list
from ..core import (
    NativeOrePressable,
    OreSkinPreloader,
    get_pyreact,
    palette_color,
    pop_route,
    rgba_to_color,
    use_input_mode,
    use_navigation_stack,
    use_viewport,
)
from ..core._page_cache import coerce_utf8_bytes
from ..core.input_mode import is_touch_mode
from ..core.pyreact_bridge import (
    is_runtime_event_ready,
    safe_use_event,
    use_list_subscription,
)
from ..template_services import resolve_template_services
from ..tokens.assets_catalog import get_texture_path
from ..tokens.spacing import LAYERS

pr = get_pyreact()

DEFAULT_ROOT_REDIRECT_ROUTE = "/create-new-world/general"
DEFAULT_IDLE_MESSAGE = "你已经离开了一会儿。按下任意按钮即可返回游戏"

IDLE_CHARACTER_ASSETS = (
    ("steve", "hbui/anim/sleep_steve", "hbui/sleep_steve_still"),
    ("alex", "hbui/anim/sleep_alex", "hbui/sleep_alex_still"),
)

IDLE_DREAM_ASSETS = (
    ("pickaxe", "hbui/anim/sleep_dream_pickaxe", "hbui/sleep_dream_pickaxe_still"),
    ("apple", "hbui/anim/sleep_dream_apple", "hbui/sleep_dream_apple_still"),
    ("poppy", "hbui/anim/sleep_dream_poppy", "hbui/sleep_dream_poppy_still"),
    ("creeper", "hbui/anim/sleep_dream_creeper", "hbui/sleep_dream_creeper_still"),
    ("diamond", "hbui/anim/sleep_dream_diamond", "hbui/sleep_dream_diamond_still"),
    ("dirthut", "hbui/anim/sleep_dream_dirthut", "hbui/sleep_dream_dirthut_still"),
)

DEFAULT_PRELOAD_TEXTURE_IDS = (
    "hbui/background-main",
    "hbui/friends_0_5x_icon-3f6fe3212da9db606129da5cb6ed9c69",
    "hbui/hanger_0_5x_icon-71bd0a5b5024f387a0d98307a58e4aab",
    "hbui/invite_0_5x_icon-226b39a108322f1dac90cc8509b9410a",
    "hbui/settings_0_5x_icon-768deb134ddeae9ce37ab53735e95ac7",
    "hbui/shop_0_5x_icon-6758b62ca664d6c1b35d4e8b234336c8",
)

_JOIN_ERROR_CATALOG = {
    "ExperienceClientVersionMismatchError": (
        "更新 Minecraft",
        "你的 Minecraft 版本与服务器版本不匹配。",
    ),
    "ExperienceDestinationUnavailableError": (
        "世界不可用",
        "你要加入的世界当前不可用。请稍后再试。",
    ),
    "ExperiencePartyInvalidError": (
        "无法与你的队伍一起加入",
        "你的队伍无法加入该服务器。请退出队伍后重试。",
    ),
    "NoInternetError": (
        "无法访问互联网",
        "当前未连接至互联网。请重新连接以在服务器上游玩。",
    ),
    "ThirdPartyBadIPError": (
        "服务器地址错误",
        "服务器地址的格式不正确。请确保输入正确，然后重试。",
    ),
}

_TRANSPARENT_SKINS = {
    "default": "transparent",
    "hover": "transparent",
    "pressed": "transparent",
    "disabled": "transparent",
}

_GLOBAL_MODAL_STACK = []
_GLOBAL_MODAL_LISTENERS = []
_GLOBAL_MODAL_SEQ = [0]


def resolve_default_root_redirect(route, default_route=DEFAULT_ROOT_REDIRECT_ROUTE):
    """Resolve root path `/` to Bedrock's default redirect route (`/create-new-world/general`)."""
    raw = coerce_utf8_bytes(route or "").strip()
    if raw in ("", "/"):
        return coerce_utf8_bytes(default_route or DEFAULT_ROOT_REDIRECT_ROUTE)
    return raw


# ---------------------------------------------------------------------------
# Imperative Global Modal Stack (`um` / `sm.Provider` equivalent)
# ---------------------------------------------------------------------------

def _notify_global_modals():
    snap = list(_GLOBAL_MODAL_STACK)
    for cb in list(_GLOBAL_MODAL_LISTENERS):
        cb(snap)


def push_global_modal(modal_spec, modal_id=None):
    """Push a modal spec or element onto the global imperative modal stack (`um`)."""
    if modal_id is None:
        _GLOBAL_MODAL_SEQ[0] += 1
        mid = "global_modal_%d" % _GLOBAL_MODAL_SEQ[0]
    else:
        mid = coerce_utf8_bytes(modal_id)
    _GLOBAL_MODAL_STACK.append((mid, modal_spec))
    _notify_global_modals()
    return mid


def update_global_modal(modal_id, modal_spec):
    """Replace an existing modal entry in-place by `modal_id`."""
    mid = coerce_utf8_bytes(modal_id)
    for idx, item in enumerate(_GLOBAL_MODAL_STACK):
        if item[0] == mid:
            _GLOBAL_MODAL_STACK[idx] = (mid, modal_spec)
            _notify_global_modals()
            return True
    return False


def pop_global_modal(modal_id=None):
    """Pop the specified `modal_id` or the topmost modal from the global stack."""
    if not _GLOBAL_MODAL_STACK:
        return None
    if modal_id is None:
        removed = _GLOBAL_MODAL_STACK.pop()
        _notify_global_modals()
        return removed
    mid = coerce_utf8_bytes(modal_id)
    for idx in xrange(len(_GLOBAL_MODAL_STACK) - 1, -1, -1):
        if _GLOBAL_MODAL_STACK[idx][0] == mid:
            removed = _GLOBAL_MODAL_STACK.pop(idx)
            _notify_global_modals()
            return removed
    return None


def clear_global_modals():
    """Remove all modals from the imperative global stack."""
    if not _GLOBAL_MODAL_STACK:
        return
    del _GLOBAL_MODAL_STACK[:]
    _notify_global_modals()


def get_global_modal_stack():
    """Return a shallow snapshot list of `(modal_id, modal_spec)` entries."""
    return list(_GLOBAL_MODAL_STACK)


# ---------------------------------------------------------------------------
# 1. IdleOverlayTemplate (`/idle-route`, Mojang `M4`)
# ---------------------------------------------------------------------------

def _pick_idle_asset(catalog, key_name):
    wanted = coerce_utf8_bytes(key_name or "").lower()
    if wanted:
        for entry in catalog:
            if entry[0] == wanted or entry[1] == wanted or entry[2] == wanted:
                return entry
    return catalog[0]


@pr.Component
def IdleOverlayTemplate(message=None, onWake=None, backgroundTexture=None,
                        services=None, **options):
    """Official Bedrock 1.26.71 `/idle-route` (`M4`) dimmed idle bubble overlay."""
    services = resolve_template_services(services)
    vp = use_viewport()
    woke_ref = pr.use_ref(False)
    sync_route = bool(options.get("syncRoute", True))
    return_route = coerce_utf8_bytes(options.get("returnRoute") or "/main-menu")

    def _on_mount():
        if sync_route:
            services.navigate("/idle-route", replace=True)
        return None

    pr.use_effect(_on_mount, ())

    def _handle_wake():
        if woke_ref.current:
            return
        woke_ref.current = True
        if callable(onWake):
            onWake()
            return
        if services.is_showcase:
            restored = pop_route()
            if restored and restored != "/idle-route":
                return
        services.navigate(return_route, replace=True)

    use_navigation_stack(_handle_wake)

    def _on_any_key(args):
        if not isinstance(args, dict):
            return
        if str(args.get("key")) == "27":
            return
        if str(args.get("isDown")) == "0":
            _handle_wake()

    safe_use_event("OnKeyPressInGame", _on_any_key)

    eff_msg = coerce_utf8_bytes(message if message is not None else DEFAULT_IDLE_MESSAGE)
    char_entry = _pick_idle_asset(IDLE_CHARACTER_ASSETS, options.get("character"))
    dream_entry = _pick_idle_asset(IDLE_DREAM_ASSETS, options.get("dream") or "poppy")
    bubble_w = min(204.0, max(160.0, float(vp["safe_w"]) - 24.0))
    bubble_bottom = max(16.0, round(float(vp["safe_h"]) * 39.0 / 360.0))

    sprite_cluster = pr.Panel(
        key="idle_sprite_cluster",
        style=pr.Style(width=58.0, height=20.0, flexShrink=0),
        children=[
            OreAnimatedSprite(
                key="idle_sleeper_sprite",
                spriteId=char_entry[1],
                playing=True,
                loop=True,
                style=pr.Style(
                    position=pr.Position.absolute,
                    left=1.0,
                    bottom=-5.0,
                    width=64.0,
                    height=72.0,
                    zIndex=2,
                ),
            ),
            OreAnimatedSprite(
                key="idle_dream_sprite",
                spriteId=dream_entry[1],
                playing=True,
                loop=True,
                style=pr.Style(
                    position=pr.Position.absolute,
                    left=1.0,
                    bottom=3.0,
                    width=64.0,
                    height=72.0,
                    zIndex=3,
                ),
            ),
        ],
    )

    bubble = NineSlicePanel(
        textureId="hbui/bubble_action_default",
        style=pr.Style(
            width=bubble_w,
            minHeight=36.0,
            paddingLeft=8.0,
            paddingRight=14.0,
            paddingTop=8.0,
            paddingBottom=8.0,
            flexDirection=pr.FlexDirection.row,
            alignItems=pr.AlignItems.center,
            gap=2.0,
        ),
        children=[
            sprite_cluster,
            OreText(
                key="idle_route_message",
                content=eff_msg,
                variant="row_title",
                color=palette_color("white"),
                align=pr.TextAlignment.left,
                style=pr.Style(flexGrow=1, flexShrink=1),
            ),
        ],
    )

    legend_items = options.get("inputLegendItems")
    legend_el = (
        GlobalInputLegendHost(items=legend_items, inputMode=options.get("inputMode"))
        if legend_items else None
    )

    return pr.Panel(
        key="idle_route_screen",
        style=pr.Style(width="100%", height="100%"),
        children=_split_background(backgroundTexture or "hbui/background-main", vp) + [
            NativeOrePressable(
                key="idle-route-wake-surface",
                skins=_TRANSPARENT_SKINS,
                pressOffset=0.0,
                sound=None,
                onClick=_handle_wake,
                style=pr.Style(
                    position=pr.Position.absolute,
                    left=0.0,
                    top=0.0,
                    right=0.0,
                    bottom=0.0,
                    zIndex=4,
                ),
            ),
            pr.Panel(
                style=pr.Style(
                    position=pr.Position.absolute,
                    left=0.0,
                    right=0.0,
                    bottom=bubble_bottom,
                    alignItems=pr.AlignItems.center,
                    zIndex=5,
                ),
                children=bubble,
            ),
            legend_el,
        ],
    )


# ---------------------------------------------------------------------------
# 2. GlobalModalManager (Mojang `um`)
# ---------------------------------------------------------------------------

def _modal_action_click(btn_cb, dismiss_cb, auto_dismiss):
    if callable(btn_cb):
        btn_cb()
    if auto_dismiss and callable(dismiss_cb):
        dismiss_cb()


def _build_modal_spec_buttons(buttons_cfg, dismiss_cb):
    out = []
    for idx, entry in enumerate(buttons_cfg or ()):
        if not isinstance(entry, dict):
            out.append(entry)
            continue
        btn_cb = entry.get("onClick")
        auto_dismiss = bool(entry.get("dismissOnClick", btn_cb is None))
        btn_kwargs = {
            "key": entry.get("testId") or ("global_modal_btn_%d" % idx),
            "label": coerce_utf8_bytes(entry.get("label") or ""),
            "role": entry.get("role", "secondary"),
            "size": entry.get("size", "md"),
            "fullWidth": bool(entry.get("fullWidth", False)),
            "disabled": bool(entry.get("disabled", False)),
            "onClick": partial(_modal_action_click, btn_cb, dismiss_cb, auto_dismiss),
        }
        if entry.get("testId"):
            btn_kwargs["testId"] = entry["testId"]
        if entry.get("style") is not None:
            btn_kwargs["style"] = entry["style"]
        out.append(OreButton(**btn_kwargs))
    return out


def _render_modal_stack_entry(modal_id, spec, depth, dismiss_cb):
    if callable(spec):
        return spec(dismiss_cb)
    if not isinstance(spec, dict):
        return spec

    body_items = []
    msg = spec.get("message")
    if msg:
        align = pr.TextAlignment.center if spec.get("centerMessage") else pr.TextAlignment.left
        body_items.append(
            OreText(
                content=coerce_utf8_bytes(msg),
                variant="body",
                color=palette_color("white"),
                align=align,
            )
        )
    if spec.get("content") is not None:
        body_items.extend(normalize_children_list(spec.get("content")))
    if spec.get("children") is not None:
        body_items.extend(normalize_children_list(spec.get("children")))

    footer_items = spec.get("footer")
    if footer_items is None and spec.get("buttons"):
        footer_items = _build_modal_spec_buttons(spec.get("buttons"), dismiss_cb)

    z_val = int(spec.get("zIndex", LAYERS["modal_base"] + max(0, depth - 1) * LAYERS["modal_step"]))
    return OreModal(
        key="global_modal_entry_" + coerce_utf8_bytes(modal_id),
        open=True,
        title=coerce_utf8_bytes(spec.get("title") or ""),
        role=spec.get("role", "neutral"),
        width=float(spec.get("width", 238.0)),
        hideCloseButton=bool(spec.get("hideCloseButton", False)),
        closeOnScrim=bool(spec.get("closeOnScrim", True)),
        horizontalFooter=bool(spec.get("horizontalFooter", True)),
        inline=bool(spec.get("inline", True)),
        usePortal=bool(spec.get("usePortal", False)),
        zIndex=z_val,
        onClose=dismiss_cb,
        footer=footer_items,
        children=body_items,
    )


@pr.Component
def GlobalModalManager(modals=None, onDismiss=None, services=None, **options):
    """Top-level modal stack manager (`um`) supporting controlled and imperative modals."""
    _ = resolve_template_services(services)
    imperative_stack = use_list_subscription(_GLOBAL_MODAL_LISTENERS, get_global_modal_stack)

    using_controlled = modals is not None
    if using_controlled:
        entries = []
        for idx, item in enumerate(modals or ()):
            mid = item.get("id", "modal_%d" % idx) if isinstance(item, dict) else ("modal_%d" % idx)
            entries.append((coerce_utf8_bytes(mid), item))
    else:
        entries = list(imperative_stack or ())

    top_el = None
    if entries:
        top_id, top_spec = entries[-1]

        def _dismiss_top():
            if isinstance(top_spec, dict) and callable(top_spec.get("onClose")):
                top_spec["onClose"]()
            if callable(onDismiss):
                onDismiss(top_id, top_spec)
            if not using_controlled:
                pop_global_modal(top_id)

        top_el = _render_modal_stack_entry(top_id, top_spec, len(entries), _dismiss_top)

    children = options.get("children")
    if children is None:
        return top_el
    return pr.Panel(
        key="global_modal_manager_root",
        style=pr.Style(width="100%", height="100%"),
        children=normalize_children_list(children) + ([top_el] if top_el is not None else []),
    )


# ---------------------------------------------------------------------------
# 3. GlobalErrorModal (Mojang `JS`)
# ---------------------------------------------------------------------------

@pr.Component
def GlobalErrorModal(open=False, title=None, message=None, errorCode=None,
                     onDismiss=None, onBack=None, services=None, **options):
    """Global ErrorBoundary fallback modal (`JS`) with safe navigation recovery."""
    services = resolve_template_services(services)
    if not bool(open):
        return None

    eff_title = coerce_utf8_bytes(title if title is not None else "出错了")
    eff_msg = coerce_utf8_bytes(
        message if message is not None else "发生意外错误，请返回上一个界面重试。"
    )
    eff_code = coerce_utf8_bytes(errorCode) if errorCode else ""
    eff_detail = coerce_utf8_bytes(options.get("detail") or "")
    fallback_route = coerce_utf8_bytes(options.get("fallbackRoute") or "/main-menu")

    def _handle_back():
        if callable(onBack):
            onBack()
            return
        if callable(onDismiss):
            onDismiss()
            return
        if services.is_showcase:
            restored = pop_route()
            if restored:
                return
        services.navigate(fallback_route, replace=True)

    def _handle_dismiss():
        if callable(onDismiss):
            onDismiss()
            return
        _handle_back()

    body = []
    if bool(options.get("showArt", True)):
        body.append(
            pr.Panel(
                style=pr.Style(width="100%", alignItems=pr.AlignItems.center),
                children=OreImage(
                    textureId="hbui/genericerror_128x48_08187564",
                    style=pr.Style(width=96.0, height=36.0, flexShrink=0),
                ),
            )
        )
    body.append(
        OreText(
            key="global_error_message",
            content=eff_msg,
            variant="body",
            color=palette_color("white"),
            align=pr.TextAlignment.center,
        )
    )
    if eff_code:
        body.append(
            OreText(
                key="global_error_code",
                content="错误代码: " + eff_code,
                variant="caption",
                color=palette_color("secondary_grey"),
                align=pr.TextAlignment.center,
            )
        )
    if eff_detail:
        body.append(
            OreText(
                key="global_error_detail",
                content=eff_detail,
                variant="caption",
                color=palette_color("text_dim"),
                align=pr.TextAlignment.center,
            )
        )

    footer = [
        OreButton(
            key="global-error-back-button",
            testId="global-error-back-button",
            label=coerce_utf8_bytes(options.get("backLabel") or "返回"),
            role="primary",
            fullWidth=True,
            onClick=_handle_back,
            style=pr.Style(flexGrow=1, flexBasis=0),
        ),
    ]
    if callable(onBack) and callable(onDismiss) and (onBack is not onDismiss):
        footer.append(
            OreButton(
                key="global-error-dismiss-button",
                testId="global-error-dismiss-button",
                label=coerce_utf8_bytes(options.get("dismissLabel") or "关闭"),
                role="secondary",
                fullWidth=True,
                onClick=_handle_dismiss,
                style=pr.Style(flexGrow=1, flexBasis=0),
            )
        )

    return OreModal(
        key="global_error_modal",
        open=True,
        title=eff_title,
        role="destructive",
        width=float(options.get("width", 248.0)),
        hideCloseButton=bool(options.get("hideCloseButton", False)),
        closeOnScrim=bool(options.get("closeOnScrim", False)),
        horizontalFooter=len(footer) > 1,
        inline=bool(options.get("inline", True)),
        usePortal=bool(options.get("usePortal", False)),
        onClose=_handle_dismiss,
        footer=footer,
        children=body,
    )


# ---------------------------------------------------------------------------
# 4. GlobalServerJoinOverlay (Mojang `U3` / `j3` / `H3` & `F3`)
# ---------------------------------------------------------------------------

def _build_party_member_rows(members):
    rows = []
    for idx, member in enumerate(members or ()):
        if not isinstance(member, dict):
            continue
        name = coerce_utf8_bytes(member.get("gamertag") or member.get("name") or "Player")
        eligible = bool(member.get("eligible", True))
        av_tid = member.get("avatarTextureId") or "hbui/player-head-128"
        rows.append(
            pr.Panel(
                key="join_member_%d" % idx,
                style=pr.Style(
                    width="100%",
                    height=22.0,
                    paddingHorizontal=4.0,
                    flexDirection=pr.FlexDirection.row,
                    alignItems=pr.AlignItems.center,
                    justifyContent=pr.JustifyContent.space_between,
                    gap=6.0,
                ),
                children=[
                    pr.Panel(
                        style=pr.Style(
                            flexDirection=pr.FlexDirection.row,
                            alignItems=pr.AlignItems.center,
                            gap=4.0,
                            flexGrow=1,
                            flexShrink=1,
                        ),
                        children=[
                            PlayerAvatar(textureId=av_tid, size=16.0, showStatusDot=False),
                            OreText(content=name, variant="body", color=palette_color("white"), singleLine=True),
                        ],
                    ),
                    OreTag(
                        text="符合条件" if eligible else "受限",
                        role="successTint" if eligible else "destructiveTint",
                        compact=True,
                    ),
                ],
            )
        )
    return rows


def _resolve_join_error_copy(error_title, error_message, error_code):
    cat_title, cat_msg = _JOIN_ERROR_CATALOG.get(
        coerce_utf8_bytes(error_code or ""),
        ("无法加入服务器", "无法连接到目标服务器，请稍后再试。"),
    )
    eff_title = coerce_utf8_bytes(error_title) if error_title else cat_title
    eff_msg = coerce_utf8_bytes(error_message) if error_message else cat_msg
    return eff_title, eff_msg


def _build_join_modal_for_status(status, cfg):
    server_name = cfg["server_name"]
    on_cancel = cfg["on_cancel"]
    on_retry = cfg["on_retry"]
    on_dismiss = cfg["on_dismiss"]
    on_continue = cfg["on_continue"]
    options = cfg["options"]

    if status in ("eligibility", "checking"):
        body = []
        if server_name:
            body.append(
                OreText(
                    content=server_name,
                    variant="row_title",
                    color=palette_color("white"),
                    align=pr.TextAlignment.center,
                )
            )
        member_rows = _build_party_member_rows(options.get("partyMembers"))
        if member_rows:
            body.extend(member_rows)
        body.append(
            pr.Panel(
                style=pr.Style(
                    width="100%",
                    flexDirection=pr.FlexDirection.column,
                    alignItems=pr.AlignItems.center,
                    gap=6.0,
                ),
                children=[
                    OreSpinner(size=16.0),
                    OreText(
                        content=coerce_utf8_bytes(
                            options.get("statusMessage") or "正在检查队伍成员的多人游戏联机资格..."
                        ),
                        variant="body",
                        color=palette_color("secondary_grey"),
                        align=pr.TextAlignment.center,
                    ),
                ],
            )
        )
        return OreModal(
            key="global_server_join_eligibility",
            open=True,
            title=coerce_utf8_bytes(options.get("title") or "正在检查队伍资格"),
            width=float(options.get("width", 244.0)),
            hideCloseButton=bool(options.get("hideCloseButton", True)),
            closeOnScrim=False,
            onClose=on_cancel,
            footer=[
                OreButton(
                    key="server-join-cancel-button",
                    testId="server-join-cancel-button",
                    label="取消",
                    role="secondary",
                    fullWidth=True,
                    onClick=on_cancel,
                ),
            ],
            children=body,
        )

    if status in ("joining", "connecting"):
        body = []
        if server_name:
            body.append(
                OreText(
                    content=server_name,
                    variant="row_title",
                    color=palette_color("white"),
                    align=pr.TextAlignment.center,
                )
            )
        progress = options.get("progress")
        body.append(
            pr.Panel(
                style=pr.Style(
                    width="100%",
                    flexDirection=pr.FlexDirection.column,
                    alignItems=pr.AlignItems.center,
                    gap=6.0,
                ),
                children=[
                    OreSpinner(size=16.0),
                    OreProgressBar(value=float(progress), maxValue=100.0, role="primary")
                    if progress is not None else None,
                    OreText(
                        content=coerce_utf8_bytes(
                            options.get("statusMessage") or "正在连接至服务器..."
                        ),
                        variant="body",
                        color=palette_color("secondary_grey"),
                        align=pr.TextAlignment.center,
                    ),
                ],
            )
        )
        return OreModal(
            key="global_server_join_joining",
            open=True,
            title=coerce_utf8_bytes(options.get("title") or "正在加入服务器"),
            width=float(options.get("width", 244.0)),
            closeOnScrim=False,
            onClose=on_cancel,
            footer=[
                OreButton(
                    key="server-join-cancel-button",
                    testId="server-join-cancel-button",
                    label="取消",
                    role="secondary",
                    fullWidth=True,
                    onClick=on_cancel,
                ),
            ],
            children=body,
        )

    if status == "partially_eligible":
        body = [
            OreText(
                content=coerce_utf8_bytes(
                    options.get("statusMessage")
                    or "部分队伍成员当前不符合目标服务器加入条件，你可以仅携带符合条件的成员继续。"
                ),
                variant="body",
                color=palette_color("white"),
            ),
        ]
        body.extend(_build_party_member_rows(options.get("partyMembers")))
        return OreModal(
            key="global_server_join_partial",
            open=True,
            title=coerce_utf8_bytes(options.get("title") or "部分队伍成员无法加入"),
            role="notice",
            width=float(options.get("width", 248.0)),
            onClose=on_cancel,
            footer=[
                OreButton(
                    key="server-join-cancel-button",
                    testId="server-join-cancel-button",
                    label="返回",
                    role="secondary",
                    onClick=on_cancel,
                    style=pr.Style(flexGrow=1, flexBasis=0),
                ),
                OreButton(
                    key="server-join-continue-button",
                    testId="server-join-continue-button",
                    label="继续加入",
                    role="primary",
                    onClick=on_continue,
                    style=pr.Style(flexGrow=1, flexBasis=0),
                ),
            ],
            children=body,
        )

    if status in ("not_eligible", "world_capacity"):
        is_cap = (status == "world_capacity")
        default_title = "世界剩余空位不足" if is_cap else "你的队伍无法加入此世界"
        default_msg = (
            "目标服务器当前剩余空位不足，无法容纳你的完整队伍。"
            if is_cap else
            "你的队伍无法在此世界中游玩。请检查全员的账户多人游戏权限设置。"
        )
        return OreModal(
            key="global_server_join_blocked",
            open=True,
            title=coerce_utf8_bytes(options.get("title") or default_title),
            role="notice" if is_cap else "destructive",
            width=float(options.get("width", 244.0)),
            onClose=on_dismiss,
            footer=[
                OreButton(
                    key="server-join-dismiss-button",
                    testId="server-join-dismiss-button",
                    label="返回",
                    role="secondary",
                    fullWidth=True,
                    onClick=on_dismiss,
                ),
            ],
            children=[
                pr.Panel(
                    style=pr.Style(width="100%", alignItems=pr.AlignItems.center),
                    children=OreIcon(name="Warning", size=16.0, color=rgba_to_color((1.0, 0.5, 0.5, 1.0))),
                ),
                OreText(
                    content=coerce_utf8_bytes(options.get("statusMessage") or default_msg),
                    variant="body",
                    color=palette_color("white"),
                    align=pr.TextAlignment.center,
                ),
            ],
        )

    eff_title, eff_msg = _resolve_join_error_copy(
        cfg["error_title"], cfg["error_message"], options.get("errorCode"),
    )
    err_body = [
        pr.Panel(
            style=pr.Style(width="100%", alignItems=pr.AlignItems.center),
            children=OreIcon(name="Warning", size=16.0, color=rgba_to_color((1.0, 0.5, 0.5, 1.0))),
        ),
    ]
    if server_name:
        err_body.append(
            OreText(
                content=server_name,
                variant="row_title",
                color=palette_color("white"),
                align=pr.TextAlignment.center,
            )
        )
    err_body.append(
        OreText(
            content=eff_msg,
            variant="body",
            color=palette_color("white"),
            align=pr.TextAlignment.center,
        )
    )
    err_code = coerce_utf8_bytes(options.get("errorCode") or "")
    if err_code:
        err_body.append(
            OreText(
                content=err_code,
                variant="caption",
                color=palette_color("secondary_grey"),
                align=pr.TextAlignment.center,
            )
        )

    err_footer = []
    if callable(on_retry):
        err_footer.append(
            OreButton(
                key="server-join-dismiss-button",
                testId="server-join-dismiss-button",
                label="关闭",
                role="secondary",
                onClick=on_dismiss,
                style=pr.Style(flexGrow=1, flexBasis=0),
            )
        )
        err_footer.append(
            OreButton(
                key="server-join-retry-button",
                testId="server-join-retry-button",
                label="重试",
                role="primary",
                onClick=on_retry,
                style=pr.Style(flexGrow=1, flexBasis=0),
            )
        )
    else:
        err_footer.append(
            OreButton(
                key="server-join-dismiss-button",
                testId="server-join-dismiss-button",
                label="关闭",
                role="primary",
                fullWidth=True,
                onClick=on_dismiss,
            )
        )

    return OreModal(
        key="global_server_join_error",
        open=True,
        title=eff_title,
        role="destructive",
        width=float(options.get("width", 244.0)),
        horizontalFooter=len(err_footer) > 1,
        onClose=on_dismiss,
        footer=err_footer,
        children=err_body,
    )


@pr.Component
def GlobalServerJoinOverlay(open=False, status="idle", serverName="",
                            errorTitle="", errorMessage="", onCancel=None,
                            onRetry=None, onDismiss=None, services=None,
                            **options):
    """Server join flow (`U3`) & experience join error (`F3`) overlay controller."""
    services = resolve_template_services(services)
    eff_status = coerce_utf8_bytes(status or "idle").lower()
    active = bool(open) and eff_status != "idle"
    children = options.get("children")

    modal_el = None
    if active:
        def _clear_join_task():
            if services.handles("vanilla.networkWorldJoiner", "clearJoinThirdPartyServerTaskState"):
                services.call("vanilla.networkWorldJoiner", "clearJoinThirdPartyServerTaskState")

        def _handle_dismiss():
            _clear_join_task()
            if callable(onDismiss):
                onDismiss()
            elif callable(onCancel):
                onCancel()

        def _handle_cancel():
            _clear_join_task()
            if callable(onCancel):
                onCancel()
            elif callable(onDismiss):
                onDismiss()

        on_continue = options.get("onContinue") or onRetry or _handle_dismiss
        modal_el = _build_join_modal_for_status(
            eff_status,
            {
                "server_name": coerce_utf8_bytes(serverName or ""),
                "error_title": errorTitle,
                "error_message": errorMessage,
                "on_cancel": _handle_cancel,
                "on_retry": onRetry,
                "on_dismiss": _handle_dismiss,
                "on_continue": on_continue,
                "options": options,
            },
        )

    if children is None:
        return modal_el
    return pr.Panel(
        key="global_server_join_provider",
        style=pr.Style(width="100%", height="100%"),
        children=normalize_children_list(children) + ([modal_el] if modal_el is not None else []),
    )


# ---------------------------------------------------------------------------
# 5. GlobalInputLegendHost (Mojang `LE`)
# ---------------------------------------------------------------------------

@pr.Component
def GlobalInputLegendHost(items=None, inputMode=None, visible=True, **options):
    """Global bottom input-legend host (`LE`) honoring touch auto-hide & empty collapse."""
    live_mode = use_input_mode()
    eff_mode = inputMode if inputMode is not None else live_mode
    hide_on_touch = bool(options.get("hideOnTouch", True))
    if (not bool(visible)) or (hide_on_touch and is_touch_mode(eff_mode)):
        return None

    left_items = options.get("left")
    if left_items is None:
        left_items = items
    right_items = options.get("right")
    if (not left_items) and (not right_items):
        return None

    legend_el = OreInputLegend(
        left=left_items,
        right=right_items,
        inputMode=eff_mode,
        hideOnTouch=hide_on_touch,
        style=options.get("style"),
    )
    if not bool(options.get("floating", True)):
        return legend_el
    return pr.Panel(
        key="global_input_legend_host",
        style=pr.Style(
            position=pr.Position.absolute,
            left=0.0,
            right=0.0,
            bottom=0.0,
            zIndex=int(options.get("zIndex", LAYERS["sticky"])),
        ),
        children=legend_el,
    )


# ---------------------------------------------------------------------------
# 6. GlobalTexturePreloader (Mojang `BDe`)
# ---------------------------------------------------------------------------

def _resolve_preload_paths(textures):
    source_list = DEFAULT_PRELOAD_TEXTURE_IDS if textures is None else textures
    seen = set()
    resolved = []
    for raw in source_list or ():
        if not raw:
            continue
        key = coerce_utf8_bytes(raw)
        path = key if key.startswith("textures/") else get_texture_path(key)
        if path and path not in seen:
            seen.add(path)
            resolved.append(path)
    return tuple(resolved)


@pr.Component
def GlobalTexturePreloader(textures=None, keepFrames=2, includeSkins=True):
    """Offscreen first-frame texture & skin preloader (`BDe`) with zero steady-state cost."""
    done, set_done = pr.use_state(False)
    ticks_ref = pr.use_ref(0)
    limit = max(1, int(keepFrames))
    extra_paths = _resolve_preload_paths(textures)
    active = (not done) and bool(extra_paths) and is_runtime_event_ready()

    def _on_tick(_now):
        if done:
            return
        ticks_ref.current += 1
        if ticks_ref.current >= limit:
            set_done(True)

    fn = getattr(pr, "use_animation_frame", None)
    if fn is None:
        fn = getattr(getattr(pr, "hooks", None), "use_animation_frame", None)
    if callable(fn):
        fn(_on_tick, active=active)

    skin_el = OreSkinPreloader(keepFrames=limit) if bool(includeSkins) else None
    if done or (not extra_paths):
        return skin_el

    probe_style = pr.Style(
        position=pr.Position.absolute,
        left=0.0,
        top=0.0,
        width=1.0,
        height=1.0,
    )
    probes = [
        pr.Image(key="gpre_%d" % idx, src=src, style=probe_style)
        for idx, src in enumerate(extra_paths)
    ]
    probe_host = pr.Panel(
        key="global_texture_preloader",
        style=pr.Style(
            position=pr.Position.absolute,
            left=0.0,
            top=0.0,
            width=1.0,
            height=1.0,
            opacity=0.001,
            zIndex=-10,
        ),
        children=probes,
    )
    if skin_el is None:
        return probe_host
    return pr.Panel(
        key="global_preloader_group",
        style=pr.Style(
            position=pr.Position.absolute,
            left=0.0,
            top=0.0,
            width=1.0,
            height=1.0,
            zIndex=-10,
        ),
        children=[skin_el, probe_host],
    )


__all__ = [
    "DEFAULT_IDLE_MESSAGE",
    "DEFAULT_PRELOAD_TEXTURE_IDS",
    "DEFAULT_ROOT_REDIRECT_ROUTE",
    "IDLE_CHARACTER_ASSETS",
    "IDLE_DREAM_ASSETS",
    "GlobalErrorModal",
    "GlobalInputLegendHost",
    "GlobalModalManager",
    "GlobalServerJoinOverlay",
    "GlobalTexturePreloader",
    "IdleOverlayTemplate",
    "clear_global_modals",
    "get_global_modal_stack",
    "pop_global_modal",
    "push_global_modal",
    "resolve_default_root_redirect",
    "update_global_modal",
]
