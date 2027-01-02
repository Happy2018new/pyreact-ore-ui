# -*- coding: utf-8 -*-
# pylint: disable=unexpected-keyword-arg,E1123
"""Official Bedrock 1.26.71 Error, Ban & Player Report Templates (`errors_and_reports.py`, Python 2.7).

Reusable Layer 2 templates cleanly decoupled from showcase fixtures via `TemplateServices`:
  - `ErrorDecisionTemplate` / `DisconnectedTemplate` (`/disconnected`, official `Ite`)
  - `ErrorDetailsTemplate` / `DisconnectedDetailsTemplate` (`/disconnected/details`, official `Nte`)
  - `PlayerBannedModalTemplate` (`/player-banned-modal`, official `yAe`)
  - `PlayerReportTemplate` (`/player-report`, official `yY` -> `SY`)
"""

from functools import partial

from ..components import (
    CloseButton,
    OreButton,
    OreCheckbox,
    OreDropdown,
    OreIcon,
    OreImage,
    OreModal,
    OreNavigationBar,
    OreOptionPanel,
    OreScrollView,
    OreSnackbarHost,
    OreSwitch,
    OreTag,
    OreText,
    OreTextArea,
    OreToastHost,
    OreTwoColumnLayout,
)
from ..components.containers import _split_background, _surface_edge
from ..core import (
    get_pyreact,
    palette_color,
    use_navigation_stack,
    use_viewport,
)
from ..core._page_cache import coerce_utf8_bytes
from ..core._portal import (
    OrePortalHost,
    get_modal_depth,
    pop_modal_dismiss,
    push_modal_dismiss,
)
from ..core._preloader import OreSkinPreloader
from ..core._shield import OreTouchShield
from ..core.metrics import get_screen_size
from ..core.theme import rgba_to_color
from ..template_services import resolve_template_services
from ..tokens.spacing import LAYERS
from ._play_prompts import _build_main_menu_stub

pr = get_pyreact()

__all__ = [
    "ErrorDecisionTemplate",
    "DisconnectedTemplate",
    "ErrorDetailsTemplate",
    "DisconnectedDetailsTemplate",
    "PlayerBannedModalTemplate",
    "PlayerReportTemplate",
]

_DEFAULT_REPORT_AREAS = (
    "聊天",
    "皮肤或玩家代号",
    "真实世界威胁",
    "作弊",
    "其他",
)

_DEFAULT_REPORT_REASONS = (
    "骚扰或霸凌",
    "仇恨言论",
    "粗俗语言",
    "垃圾信息",
    "作弊或利用漏洞",
    "其他",
)

_DEFAULT_ERROR_DETAILS_HELP = (
    "如需进一步帮助，请提交支持凭证，并附上这些详细信息的截图。"
)

_BAN_REASON_LABELS = {
    "": "未知",
    "unknownReportArea": "未知",
    "chat": "聊天",
    "skin": "皮肤或玩家代号",
    "cheating": "作弊",
    "harassment": "骚扰或霸凌",
    "hateSpeech": "仇恨言论",
}


def _normalize_child_list(items):
    if items is None:
        return []
    if isinstance(items, (list, tuple)):
        return [it for it in items if it is not None]
    return [items]


@pr.Component
def _StandaloneModal(open=True, title="", onClose=None, children=None,
                     footer=None, width=238.0, horizontalFooter=False,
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


def _build_dark_card(children, style=None, bg_name="bg_dark"):
    base_style = pr.Style(
        flexDirection=pr.FlexDirection.column,
        flexShrink=0,
    )
    if style is not None:
        base_style = base_style.merge(style)
    has_h = (style is not None and style.get("height") is not None)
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
                color=palette_color(bg_name),
                style=pr.Style(
                    position=pr.Position.absolute,
                    left=1.0, top=1.0, right=1.0, bottom=1.0, zIndex=1,
                ),
            ),
            pr.Panel(
                style=pr.Style(
                    width="100%",
                    height="100%" if has_h else None,
                    padding=1.0,
                    flexDirection=pr.FlexDirection.column,
                    zIndex=2,
                ),
                children=children,
            ),
        ],
    )


def _normalize_report_options(items):
    out = []
    for idx, entry in enumerate(items or ()):
        if isinstance(entry, dict):
            val = entry.get("value", idx)
            lbl = coerce_utf8_bytes(entry.get("label", val))
            out.append({"value": val, "label": lbl})
        elif isinstance(entry, (list, tuple)) and len(entry) >= 2:
            out.append({"value": entry[1], "label": coerce_utf8_bytes(entry[0])})
        else:
            lbl = coerce_utf8_bytes(entry)
            out.append({"value": idx, "label": lbl})
    return out


def _resolve_connection_error(error_info, services):
    menus = services.fixture("batch2_menus_zh") or {}
    base = menus.get("connectionError") or {}
    ctx = services.context() if hasattr(services, "context") else {}
    raw_fix = ctx.get("raw_fixture") if isinstance(ctx, dict) else {}
    facet_ov = (
        raw_fix.get("vanilla.connectionErrorInfoFacet")
        if isinstance(raw_fix, dict) else None
    )
    facet_ov = facet_ov if isinstance(facet_ov, dict) else {}
    src = error_info if isinstance(error_info, dict) else {}

    def _pick_explicit(key, default_val):
        if key in src and src[key] is not None:
            return src[key]
        if key in facet_ov and facet_ov[key] is not None:
            return facet_ov[key]
        return default_val

    def _pick_flag(key, default_val):
        if key in src and src[key] is not None:
            return src[key]
        if key in facet_ov and facet_ov[key] is not None:
            return facet_ov[key]
        if key in base and base[key] is not None:
            return base[key]
        return default_val

    return {
        "title": coerce_utf8_bytes(_pick_explicit("title", "")),
        "message": coerce_utf8_bytes(
            _pick_explicit("message", _pick_explicit("description", ""))
        ),
        "hasLearnMoreLink": bool(_pick_flag("hasLearnMoreLink", True)),
        "showReconnectButton": bool(_pick_flag("showReconnectButton", True)),
        "code": coerce_utf8_bytes(
            _pick_explicit("code", _pick_explicit("errorCode", ""))
        ),
        "codeword": coerce_utf8_bytes(_pick_explicit("codeword", "")),
        "serverName": coerce_utf8_bytes(_pick_explicit("serverName", "")),
        "serverMessage": coerce_utf8_bytes(_pick_explicit("serverMessage", "")),
        "correlationId": coerce_utf8_bytes(_pick_explicit("correlationId", "")),
        "errorDetails": coerce_utf8_bytes(_pick_explicit("errorDetails", "")),
        "learnMoreIndex": int(_pick_flag("learnMoreIndex", 0)),
    }


def _resolve_ban_info(ban_info, services):
    menus = services.fixture("batch2_menus_zh") or {}
    base = menus.get("playerBanned") or {}
    src = ban_info if isinstance(ban_info, dict) else {}

    def _pick(key, default_val):
        if key in src and src[key] is not None:
            return src[key]
        if key in base and base[key] is not None:
            return base[key]
        return default_val

    is_permanent = bool(_pick("isPermanent", False))
    ban_type_raw = _pick("banType", 0)
    is_xbox_live = (str(ban_type_raw) == "1") or bool(_pick("isXboxLive", False))
    raw_reason = coerce_utf8_bytes(
        _pick("banReason", _pick("reason", ""))
    )
    reason_label = _BAN_REASON_LABELS.get(raw_reason, raw_reason or "未知")
    raw_remaining = _pick("timeRemaining", _pick("daysRemaining", 0))
    remaining_num = int(raw_remaining) if raw_remaining else 0
    is_hours = bool(_pick("isHours", False))

    return {
        "isPermanent": is_permanent,
        "isXboxLive": is_xbox_live,
        "reason": reason_label,
        "timeRemaining": remaining_num,
        "isHours": is_hours,
    }


# =============================================================================
# 1. ErrorDecisionTemplate & DisconnectedTemplate (`/disconnected`, official `Ite`)
# =============================================================================

@pr.Component
def ErrorDecisionTemplate(title="", message="", imageTexture="hbui/connection_error",
                          imageTestId="standard-error-image-test-id",
                          actions=None, badgeText=None, codeword=None,
                          onBack=None, returnRoute="/main-menu",
                          services=None, **options):
    """Generic reusable Ore UI centered error/retry/learn-more decision screen."""
    services = resolve_template_services(services)
    exited_to_menu, set_exited_to_menu = pr.use_state(False)
    vp = use_viewport()

    ret_route = coerce_utf8_bytes(returnRoute or "/main-menu")

    def _handle_back():
        if callable(onBack):
            onBack()
            return
        services.navigate(ret_route, replace=True)
        set_exited_to_menu(True)

    use_navigation_stack(_handle_back)

    if exited_to_menu:
        return _build_main_menu_stub()

    eff_title = coerce_utf8_bytes(title or "")
    eff_msg = coerce_utf8_bytes(message or "")
    eff_badge = coerce_utf8_bytes(badgeText or "")
    eff_code = coerce_utf8_bytes(codeword or "")
    img_w = float(options.get("imageWidth", 260.0))
    img_h = float(options.get("imageHeight", 90.0))
    wide = float(vp["safe_w"]) >= 420.0
    if not wide:
        img_w = min(img_w, float(vp["safe_w"]) - 48.0)
        img_h = round(img_w * 90.0 / 260.0)

    body_items = []
    if eff_badge:
        body_items.append(
            OreTag(text=eff_badge, role=options.get("badgeRole", "informativeTint"))
        )
    if imageTexture:
        tex_id = coerce_utf8_bytes(imageTexture)
        if tex_id == "hbui/connection_error" and abs(img_w - 260.0) < 0.05 and abs(img_h - 90.0) < 0.05:
            img_node = pr.Panel(
                style=pr.Style(
                    width=260.0,
                    height=90.0,
                    flexDirection=pr.FlexDirection.column,
                    flexShrink=0,
                ),
                children=[
                    OreImage(
                        textureId=tex_id,
                        width=260.0,
                        height=52.5,
                        uv=(0.0, 0.0),
                        uvSize=(255.99, 55.99),
                    ),
                    pr.Panel(
                        style=pr.Style(
                            width=260.0,
                            height=7.5,
                            flexDirection=pr.FlexDirection.row,
                            flexShrink=0,
                        ),
                        children=[
                            OreImage(
                                textureId=tex_id,
                                width=97.5,
                                height=7.5,
                                uv=(0.0, 56.0),
                                uvSize=(95.99, 7.99),
                            ),
                            OreImage(
                                textureId=tex_id,
                                width=162.5,
                                height=7.5,
                                uv=(96.0, 56.0),
                                uvSize=(159.99, 8.0),
                            ),
                        ],
                    ),
                    OreImage(
                        textureId=tex_id,
                        width=260.0,
                        height=15.0,
                        uv=(0.0, 64.0),
                        uvSize=(255.99, 15.99),
                    ),
                    pr.Panel(
                        style=pr.Style(
                            width=260.0,
                            height=7.5,
                            flexDirection=pr.FlexDirection.row,
                            flexShrink=0,
                        ),
                        children=[
                            OreImage(
                                textureId=tex_id,
                                width=32.5,
                                height=7.5,
                                uv=(0.0, 80.0),
                                uvSize=(31.99, 7.99),
                            ),
                            OreImage(
                                textureId=tex_id,
                                width=227.5,
                                height=7.5,
                                uv=(32.0, 80.0),
                                uvSize=(223.99, 8.0),
                            ),
                        ],
                    ),
                    OreImage(
                        textureId=tex_id,
                        width=260.0,
                        height=7.5,
                        uv=(0.0, 88.0),
                        uvSize=(255.99, 7.99),
                    ),
                ],
            )
        else:
            img_node = OreImage(
                textureId=tex_id,
                style=pr.Style(width=img_w, height=img_h, flexShrink=0),
            )
        body_items.append(
            pr.Panel(
                key=coerce_utf8_bytes(imageTestId) if imageTestId else "error-image",
                style=pr.Style(
                    width=img_w,
                    height=img_h + 16.0,
                    paddingVertical=8.0,
                    alignItems=pr.AlignItems.center,
                    justifyContent=pr.JustifyContent.center,
                    flexShrink=0,
                ),
                children=img_node,
            )
        )
    if eff_title:
        body_items.append(
            OreText(
                content=eff_title,
                variant="title",
                color=palette_color("white"),
                align=pr.TextAlignment.center,
                style=pr.Style(width="100%"),
            )
        )
    if eff_msg:
        body_items.append(
            OreText(
                content=eff_msg,
                variant="body",
                color=palette_color("secondary_grey"),
                align=pr.TextAlignment.center,
                style=pr.Style(width="100%"),
            )
        )
    if eff_code:
        body_items.append(
            OreTag(text=eff_code, role="neutral100", bordered=True)
        )

    card_w = min(508.0, max(240.0, float(vp["safe_w"]) - 24.0))
    act_list = [a for a in (actions or ()) if isinstance(a, dict)]
    use_exact_3 = wide and len(act_list) == 3 and abs(card_w - 508.0) < 0.05
    exact_3_widths = (141.5, 141.0, 141.5)
    btn_els = []
    for idx, act in enumerate(act_list):
        if use_exact_3:
            b_style = pr.Style(width=exact_3_widths[idx], flexShrink=0)
        elif wide:
            b_style = pr.Style(flexGrow=1, flexBasis=0)
        else:
            b_style = pr.Style(width="100%")
        btn_els.append(
            OreButton(
                key=act.get("testId") or ("error-decision-action-%d" % idx),
                testId=act.get("testId"),
                label=coerce_utf8_bytes(act.get("label") or ""),
                role=act.get("role", "secondary"),
                icon=act.get("icon"),
                iconStyle=act.get("iconStyle"),
                size="md",
                disabled=bool(act.get("disabled", False)),
                onClick=act.get("onClick"),
                style=b_style,
            )
        )
    if btn_els:
        body_items.append(
            pr.Panel(
                style=pr.Style(
                    width="100%",
                    flexDirection=pr.FlexDirection.row if wide else pr.FlexDirection.column,
                    alignItems=pr.AlignItems.center if wide else pr.AlignItems.stretch,
                    justifyContent=pr.JustifyContent.center,
                    gap=6.0,
                ),
                children=btn_els,
            )
        )

    return pr.Panel(
        key=coerce_utf8_bytes(options.get("screenKey") or "error_decision_screen"),
        style=pr.Style(width="100%", height="100%"),
        children=_split_background(
            options.get("backdropTexture", "hbui/background-main"), vp
        ) + [
            pr.Panel(
                style=pr.Style(
                    position=pr.Position.absolute,
                    left=0.0, top=0.0, right=0.0, bottom=0.0,
                    paddingHorizontal=12.0,
                    alignItems=pr.AlignItems.center,
                    justifyContent=pr.JustifyContent.center,
                    zIndex=4,
                ),
                children=_build_dark_card(
                    pr.Panel(
                        style=pr.Style(
                            width="100%",
                            paddingHorizontal=35.0 if wide else 12.0,
                            paddingVertical=8.0,
                            flexDirection=pr.FlexDirection.column,
                            alignItems=pr.AlignItems.center,
                            gap=4.0,
                        ),
                        children=body_items,
                    ),
                    style=pr.Style(width=card_w, maxWidth="94%"),
                ),
            ),
            OreSnackbarHost(),
            OreToastHost(),
        ],
    )


@pr.Component
def DisconnectedTemplate(errorInfo=None, onReturnMenu=None, onReconnect=None,
                         onLearnMore=None, onDetails=None,
                         returnRoute="/main-menu", services=None, **options):
    """Official Bedrock 1.26.71 `/disconnected` (`Ite`) network error & retry screen."""
    services = resolve_template_services(services)
    exited_to_menu, set_exited_to_menu = pr.use_state(False)
    route_str = coerce_utf8_bytes(options.get("route") or "/disconnected")
    ret_route = coerce_utf8_bytes(returnRoute or "/main-menu")
    sync_route = bool(options.get("syncRoute", True))
    info = _resolve_connection_error(errorInfo, services)

    def _on_mount():
        if sync_route:
            services.navigate(route_str, replace=True)
        return None

    pr.use_effect(_on_mount, (route_str, sync_route))

    def _handle_return_menu():
        if callable(onReturnMenu):
            onReturnMenu()
            return
        services.navigate(ret_route, replace=True)
        set_exited_to_menu(True)

    def _handle_reconnect():
        services.call("vanilla.connectionErrorInfoFacet", "tryReconnect")
        if callable(onReconnect):
            onReconnect()

    def _handle_learn_more():
        services.call(
            "vanilla.connectionErrorInfoFacet",
            "openLearnMoreLink",
            int(info["learnMoreIndex"]),
        )
        if callable(onLearnMore):
            onLearnMore()

    def _handle_details():
        if callable(onDetails):
            onDetails()
            return
        services.navigate("/disconnected/details", replace=False)

    if exited_to_menu:
        return _build_main_menu_stub()

    actions = [
        {
            "testId": "disconnected-return-menu-button",
            "label": "返回菜单",
            "role": "secondary",
            "onClick": _handle_return_menu,
        },
    ]
    if info["showReconnectButton"]:
        actions.append(
            {
                "testId": "disconnected-reconnect-button",
                "label": "重新连接",
                "role": "secondary",
                "onClick": _handle_reconnect,
            }
        )
    if info["hasLearnMoreLink"]:
        actions.append(
            {
                "testId": "disconnected-learn-more-button",
                "label": "了解更多",
                "role": "primary",
                "icon": "ExternalLink",
                "iconStyle": pr.Style(left=0.5),
                "onClick": _handle_learn_more,
            }
        )
    if callable(onDetails) or bool(options.get("showDetailsButton", False)):
        actions.append(
            {
                "testId": "disconnected-details-button",
                "label": "错误详情",
                "role": "secondary",
                "onClick": _handle_details,
            }
        )

    eff_msg = info["serverMessage"] if info["serverMessage"] else info["message"]
    badge_text = ""
    if info["serverMessage"]:
        badge_text = (
            "来自服务器：%s" % info["serverName"]
            if info["serverName"] else "来自服务器"
        )

    return ErrorDecisionTemplate(
        title=info["title"],
        message=eff_msg,
        imageTexture=options.get("imageTexture", "hbui/connection_error"),
        imageTestId="standard-error-image-test-id",
        actions=actions,
        badgeText=badge_text,
        codeword=info["codeword"],
        onBack=_handle_return_menu,
        returnRoute=ret_route,
        services=services,
        screenKey="disconnected_screen",
        backdropTexture=options.get("backdropTexture", "hbui/background-main"),
    )


# =============================================================================
# 2. ErrorDetailsTemplate & DisconnectedDetailsTemplate (`/disconnected/details`)
# =============================================================================

def _build_detail_rows(details, error_details_text):
    rows = []
    if isinstance(details, dict):
        items = list(details.items())
    else:
        items = list(details or ())
    for idx, entry in enumerate(items):
        if isinstance(entry, dict):
            k_lbl = coerce_utf8_bytes(entry.get("label") or entry.get("key") or "")
            v_lbl = coerce_utf8_bytes(entry.get("value") or "")
        elif isinstance(entry, (list, tuple)) and len(entry) >= 2:
            k_lbl = coerce_utf8_bytes(entry[0])
            v_lbl = coerce_utf8_bytes(entry[1])
        else:
            k_lbl = ""
            v_lbl = coerce_utf8_bytes(entry)
        if not k_lbl and not v_lbl:
            continue
        rows.append(
            pr.Panel(
                key="error_detail_row_%d" % idx,
                style=pr.Style(
                    width="100%",
                    paddingBottom=4.0,
                    flexDirection=pr.FlexDirection.column,
                    gap=1.0,
                ),
                children=[
                    OreText(
                        content=k_lbl,
                        variant="row_title",
                        color=palette_color("secondary_grey"),
                    ) if k_lbl else None,
                    OreText(
                        content=v_lbl,
                        variant="body",
                        color=palette_color("white"),
                    ) if v_lbl else None,
                ],
            )
        )
    if error_details_text:
        rows.append(
            OreText(
                key="error_details_raw",
                content=coerce_utf8_bytes(error_details_text),
                variant="body",
                color=palette_color("white"),
                style=pr.Style(width="100%"),
            )
        )
    return rows


@pr.Component
def ErrorDetailsTemplate(title="错误详情", helpText=_DEFAULT_ERROR_DETAILS_HELP,
                         codeword="", serverName="", serverMessage="",
                         details=None, errorDetails="", onBack=None,
                         returnRoute="/main-menu", services=None, **options):
    """Generic reusable diagnostic key-value details screen (`Nte`)."""
    services = resolve_template_services(services)
    exited_to_menu, set_exited_to_menu = pr.use_state(False)
    vp = use_viewport()

    ret_route = coerce_utf8_bytes(returnRoute or "/main-menu")

    def _handle_back():
        if callable(onBack):
            onBack()
            return
        services.navigate(ret_route, replace=True)
        set_exited_to_menu(True)

    use_navigation_stack(_handle_back)

    if exited_to_menu:
        return _build_main_menu_stub()

    eff_title = coerce_utf8_bytes(title or "错误详情")
    eff_help = coerce_utf8_bytes(helpText or _DEFAULT_ERROR_DETAILS_HELP)
    eff_codeword = coerce_utf8_bytes(codeword or "")
    eff_srv_name = coerce_utf8_bytes(serverName or "")
    eff_srv_msg = coerce_utf8_bytes(serverMessage or "")
    eff_raw_details = coerce_utf8_bytes(errorDetails or "")

    wide = float(vp["safe_w"]) >= 360.0
    card_h = 144.0 if wide else 110.0

    left_items = []
    if eff_srv_msg:
        srv_lbl = (
            "来自服务器：%s" % eff_srv_name
            if eff_srv_name else "来自服务器"
        )
        left_items.append(
            OreTag(text=srv_lbl, role="informativeTint")
        )
    if eff_codeword and (not eff_srv_msg):
        left_items.append(
            pr.Panel(
                style=pr.Style(
                    width="100%",
                    paddingVertical=4.0,
                    paddingHorizontal=6.0,
                    alignItems=pr.AlignItems.center,
                ),
                children=[
                    pr.Image(
                        color=palette_color("bg_surface"),
                        style=pr.Style(
                            position=pr.Position.absolute,
                            left=0, top=0, right=0, bottom=0, zIndex=1,
                        ),
                    ),
                    OreText(
                        content=eff_codeword,
                        variant="row_title",
                        color=palette_color("white"),
                        align=pr.TextAlignment.center,
                        style=pr.Style(zIndex=2),
                    ),
                ],
            )
        )
    left_body_text = eff_srv_msg if eff_srv_msg else eff_help
    left_items.append(
        OreText(
            content=left_body_text,
            variant="row_title",
            color=palette_color("text_dim"),
            letterSpacing=0.4,
            align=pr.TextAlignment.left,
            style=pr.Style(width="100%"),
        )
    )

    left_inner_style = pr.Style(
        width="100%",
        paddingLeft=8.0,
        paddingRight=8.0,
        paddingTop=15.0,
        paddingBottom=12.0,
        flexDirection=pr.FlexDirection.column,
        gap=6.0,
    )
    left_content = (
        OreScrollView(
            style=pr.Style(width="100%", height="100%"),
            contentStyle=left_inner_style,
            children=left_items,
        )
        if (eff_srv_msg or eff_codeword) else
        pr.Panel(style=left_inner_style, children=left_items)
    )
    left_card = _build_dark_card(
        left_content,
        style=pr.Style(
            width=116.0 if wide else "100%",
            height=card_h if wide else None,
            minHeight=84.0,
            flexShrink=0,
        ),
    )

    right_rows = _build_detail_rows(details, eff_raw_details)
    right_content = (
        OreScrollView(
            style=pr.Style(width="100%", height="100%"),
            contentStyle=pr.Style(
                paddingHorizontal=10.0,
                paddingVertical=12.0,
                flexDirection=pr.FlexDirection.column,
                gap=4.0,
            ),
            children=right_rows,
        )
        if right_rows else
        pr.Panel(style=pr.Style(width="100%", height="100%"))
    )
    right_card = _build_dark_card(
        right_content,
        style=pr.Style(
            width=163.5 if wide else "100%",
            height=card_h if wide else None,
            minHeight=84.0,
            flexShrink=0,
        ),
    )

    return pr.Panel(
        key=coerce_utf8_bytes(options.get("screenKey") or "error_details_screen"),
        style=pr.Style(width="100%", height="100%"),
        children=_split_background(
            options.get("backdropTexture", "hbui/background-main"), vp
        ) + [
            pr.Panel(
                style=pr.Style(
                    position=pr.Position.absolute,
                    left=0.0, top=0.0, right=0.0, bottom=0.0,
                    flexDirection=pr.FlexDirection.column,
                    zIndex=4,
                ),
                children=[
                    OreNavigationBar(
                        title=eff_title,
                        showBack=True,
                        onBack=_handle_back,
                    ),
                    pr.Panel(
                        style=pr.Style(
                            width="100%",
                            flexGrow=1,
                            flexShrink=1,
                            flexBasis=0,
                        ),
                        children=[
                            pr.Panel(
                                style=pr.Style(
                                    width="100%",
                                    height="100%",
                                    paddingHorizontal=10.0,
                                    paddingVertical=10.0,
                                    flexDirection=pr.FlexDirection.row if wide else pr.FlexDirection.column,
                                    alignItems=pr.AlignItems.center if wide else pr.AlignItems.stretch,
                                    justifyContent=pr.JustifyContent.flex_start,
                                    gap=4.0,
                                ),
                                children=[left_card, right_card],
                            ),
                            pr.Image(
                                color=palette_color("black", 77.0 / 255.0),
                                style=pr.Style(
                                    position=pr.Position.absolute,
                                    left=0, right=0, top=0,
                                    height=1.0,
                                    zIndex=LAYERS["top_shadow"],
                                ),
                            ),
                        ],
                    ),
                ],
            ),
            OreSnackbarHost(),
            OreToastHost(),
        ],
    )


@pr.Component
def DisconnectedDetailsTemplate(errorInfo=None, details=None, onBack=None,
                                returnRoute="/main-menu", services=None, **options):
    """Official Bedrock 1.26.71 `/disconnected/details` (`Nte`) diagnostic screen."""
    services = resolve_template_services(services)
    route_str = coerce_utf8_bytes(options.get("route") or "/disconnected/details")
    sync_route = bool(options.get("syncRoute", True))
    info = _resolve_connection_error(errorInfo, services)

    def _on_mount():
        if sync_route:
            services.navigate(route_str, replace=True)
        return None

    pr.use_effect(_on_mount, (route_str, sync_route))

    eff_details = details
    if eff_details is None:
        auto_rows = []
        if info["code"]:
            auto_rows.append(("错误代码", info["code"]))
        if info["correlationId"]:
            auto_rows.append(("关联 ID", info["correlationId"]))
        eff_details = auto_rows

    return ErrorDetailsTemplate(
        title=coerce_utf8_bytes(options.get("title") or "错误详情"),
        helpText=coerce_utf8_bytes(
            options.get("helpText") or _DEFAULT_ERROR_DETAILS_HELP
        ),
        codeword=info["codeword"],
        serverName=info["serverName"],
        serverMessage=info["serverMessage"],
        details=eff_details,
        errorDetails=info["errorDetails"],
        onBack=onBack,
        returnRoute=returnRoute,
        services=services,
        screenKey="disconnected_details_screen",
        backdropTexture=options.get("backdropTexture", "hbui/background-main"),
    )


# =============================================================================
# 3. PlayerBannedModalTemplate (`/player-banned-modal`, official `yAe`)
# =============================================================================

@pr.Component
def PlayerBannedModalTemplate(banInfo=None, onLearnMore=None, onClose=None,
                              returnRoute="/main-menu", services=None, **options):
    """Official Bedrock 1.26.71 `/player-banned-modal` (`yAe`) suspension & permanent ban modal."""
    services = resolve_template_services(services)
    exited_to_menu, set_exited_to_menu = pr.use_state(False)
    vp = use_viewport()

    route_str = coerce_utf8_bytes(options.get("route") or "/player-banned-modal")
    ret_route = coerce_utf8_bytes(returnRoute or "/main-menu")
    sync_route = bool(options.get("syncRoute", True))
    info = _resolve_ban_info(banInfo, services)

    def _on_mount():
        if sync_route:
            services.navigate(route_str, replace=True)
        return None

    pr.use_effect(_on_mount, (route_str, sync_route))

    def _handle_close():
        if callable(onClose):
            onClose()
            return
        services.navigate(ret_route, replace=True)
        set_exited_to_menu(True)

    def _handle_learn_more():
        method = (
            "openXboxLiveBannedInfoPage"
            if info["isXboxLive"] else "openBannedInfoPage"
        )
        services.call("vanilla.playerBanned", method)
        if callable(onLearnMore):
            onLearnMore()

    use_navigation_stack(_handle_close)

    if exited_to_menu:
        return _build_main_menu_stub()

    is_perm = info["isPermanent"] or info["isXboxLive"]
    status_word = "永久禁止" if info["isPermanent"] else "暂停"
    modal_title = "你已被永久禁止" if is_perm else "你已被暂停"
    learn_more_label = coerce_utf8_bytes(options.get("learnMoreLabel") or "了解更多")

    if info["isXboxLive"]:
        primary_body = "由于 Xbox Live 强制措施，你无法玩 Minecraft 多人游戏。"
        secondary_body = (
            "点击下方的 '%s' 查看 Xbox Live 强制措施与申诉详情。" % learn_more_label
        )
    else:
        primary_body = (
            "由于“%s”，你已被%s玩 Minecraft 多人游戏。"
            "你将无法在服务器上游玩、加入 Realms、主持或加入多人游戏，或者使用市场。"
            % (info["reason"], status_word)
        )
        secondary_body = (
            "点击下方的 '%s' 查看社群规则以及当您认为自己遇到 %s 错误时该如何提交案例审核请求。"
            % (learn_more_label, status_word)
        )

    time_text = ""
    if info["isPermanent"]:
        time_text = "此禁止为永久性禁止。"
    elif info["timeRemaining"] > 0:
        if info["isHours"]:
            time_text = "剩余时间：%d 小时" % info["timeRemaining"]
        else:
            time_text = "剩余时间：%d 天" % info["timeRemaining"]

    body_items = [
        pr.Panel(
            key="player-banned-primary-body",
            style=pr.Style(width="100%"),
            children=OreText(
                content=primary_body,
                variant="body",
                color=palette_color("white"),
            ),
        ),
        pr.Panel(
            key="player-banned-secondary-body",
            style=pr.Style(width="100%"),
            children=OreText(
                content=secondary_body,
                variant="body",
                color=palette_color("white"),
            ),
        ),
    ]
    if time_text:
        body_items.append(
            pr.Panel(
                key="player-banned-time-remaining",
                style=pr.Style(width="100%"),
                children=OreText(
                    content=time_text,
                    variant="body",
                    color=palette_color("white"),
                ),
            )
        )

    return pr.Panel(
        key="player_banned_modal_screen",
        style=pr.Style(width="100%", height="100%"),
        children=_split_background(
            options.get("backdropTexture", "hbui/background-main"), vp
        ) + [
            _StandaloneModal(
                open=True,
                title=modal_title,
                width=238.0,
                onClose=_handle_close,
                horizontalFooter=False,
                bodyPadding=(8.0, 9.0, 8.0 if time_text else 16.0),
                bodyGap=8.0,
                footer=[
                    OreButton(
                        key="player-banned-learn-more",
                        testId="player-banned-learn-more",
                        label=learn_more_label,
                        role="primary",
                        icon="ExternalLink",
                        size="md",
                        fullWidth=True,
                        onClick=_handle_learn_more,
                    ),
                ],
                children=body_items,
            ),
            OreSnackbarHost(),
            OreToastHost(),
        ],
    )


# =============================================================================
# 4. PlayerReportTemplate (`/player-report`, official `yY` -> `SY`)
# =============================================================================

@pr.Component
def PlayerReportTemplate(gamertag=None, xuid="", isFriend=False,
                         areas=None, reasons=None,
                         onSubmit=None, onCancel=None, onBack=None,
                         returnRoute="/main-menu", services=None, **options):
    """Official Bedrock 1.26.71 `/player-report` (`yY` -> `SY`) player report workflow."""
    services = resolve_template_services(services)
    menus = services.fixture("batch2_menus_zh") or {}
    report_fix = menus.get("playerReport") or {}

    target_tag = coerce_utf8_bytes(gamertag or "AlexCrafter")
    target_xuid = coerce_utf8_bytes(xuid or "")
    platform_id = coerce_utf8_bytes(options.get("platformId") or "")
    gallery_id = coerce_utf8_bytes(options.get("galleryScreenshotId") or "")
    ret_route = coerce_utf8_bytes(returnRoute or "/main-menu")
    sync_route = bool(options.get("syncRoute", True))
    is_friend_flag = bool(isFriend)

    show_friend_modal, set_show_friend_modal = pr.use_state(is_friend_flag)
    show_threshold_modal, set_show_threshold_modal = pr.use_state(
        bool(options.get("hasWarningThreshold", False))
    )
    submitted, set_submitted = pr.use_state(False)
    hide_content, set_hide_content = pr.use_state(False)
    selected_area, set_selected_area = pr.use_state(None)
    selected_reason, set_selected_reason = pr.use_state(None)
    comment, set_comment = pr.use_state("")
    confirmed, set_confirmed = pr.use_state(False)
    exited_to_menu, set_exited_to_menu = pr.use_state(False)
    started_ref = pr.use_ref(False)

    route_str = coerce_utf8_bytes(
        options.get("route")
        or (
            "/player-report?gamertag=%s&isFriend=%s&xuid=%s"
            % (target_tag, "true" if is_friend_flag else "false", target_xuid)
        )
    )

    def _on_mount():
        if sync_route:
            services.navigate(route_str, replace=True)
        if not started_ref.current:
            started_ref.current = True
            if services.handles("vanilla.playerReport", "startReport"):
                services.call(
                    "vanilla.playerReport",
                    "startReport",
                    target_xuid,
                    platform_id,
                    gallery_id,
                )
        return None

    pr.use_effect(_on_mount, (route_str, target_xuid, platform_id, gallery_id))

    def _handle_back():
        set_show_friend_modal(False)
        set_show_threshold_modal(False)
        if callable(onBack):
            onBack()
            return
        if callable(onCancel):
            onCancel()
            return
        services.navigate(ret_route, replace=True)
        set_exited_to_menu(True)

    def _handle_cancel():
        set_show_friend_modal(False)
        set_show_threshold_modal(False)
        if callable(onCancel):
            onCancel()
            return
        if callable(onBack):
            onBack()
            return
        services.navigate(ret_route, replace=True)
        set_exited_to_menu(True)

    def _handle_done():
        set_submitted(False)
        _handle_back()

    use_navigation_stack(_handle_done if submitted else _handle_back)

    if exited_to_menu:
        return _build_main_menu_stub()

    raw_areas = areas if areas is not None else (
        report_fix.get("areas") or _DEFAULT_REPORT_AREAS
    )
    reasons_by_area = options.get("reasonsByArea")
    if isinstance(reasons_by_area, dict) and selected_area in reasons_by_area:
        raw_reasons = reasons_by_area[selected_area]
    else:
        raw_reasons = reasons if reasons is not None else (
            report_fix.get("reasons") or _DEFAULT_REPORT_REASONS
        )
    area_opts = _normalize_report_options(raw_areas)
    reason_opts = _normalize_report_options(raw_reasons)

    def _on_area_change(val):
        set_selected_area(val)
        set_selected_reason(None)

    can_submit = bool(
        confirmed and (selected_area is not None) and (selected_reason is not None)
    )

    def _handle_submit():
        if not can_submit:
            return
        payload = {
            "gamertag": target_tag,
            "xuid": target_xuid,
            "platformId": platform_id,
            "reportArea": selected_area,
            "reportReason": selected_reason,
            "reportMessage": coerce_utf8_bytes(comment),
            "isFriend": is_friend_flag,
        }
        services.call("vanilla.playerReport", "finishReport", payload)
        if callable(onSubmit):
            onSubmit(payload)
        set_submitted(True)

    vp = use_viewport()
    wide = float(vp["safe_w"]) >= 420.0
    area_prompt = "您在哪里观察到了不好的行为？"
    reason_prompt = "您为什么要举报 %s？" % target_tag

    has_shot = bool(options.get("screenshotSrc") and (not hide_content))
    sidebar_rows = [
        OreOptionPanel(
            title="隐藏内容",
            showDivider=True,
            control=OreSwitch(
                key="player-report-hide-content-switch",
                checked=hide_content,
                onChange=set_hide_content,
            ),
        ),
        pr.Image(
            color=palette_color("border_dark"),
            style=pr.Style(width="100%", height=1.0, flexShrink=0),
        ),
        pr.Panel(
            style=pr.Style(width="100%", flexShrink=0),
            children=[
                _surface_edge(True),
                _surface_edge(False),
                pr.Panel(
                    style=pr.Style(
                        width="100%",
                        minHeight=22.0,
                        paddingHorizontal=12.0,
                        paddingVertical=6.0,
                        flexDirection=pr.FlexDirection.column,
                        justifyContent=pr.JustifyContent.center,
                        gap=6.0,
                    ),
                    children=[
                        OreText(
                            content="正在举报 %s" % target_tag,
                            variant="body",
                            color=palette_color("white"),
                        ),
                        OreImage(
                            src=options.get("screenshotSrc"),
                            style=pr.Style(width="100%", height=72.0),
                        ) if has_shot else None,
                    ],
                ),
            ],
        ),
    ]
    sidebar_card = _build_dark_card(
        sidebar_rows,
        style=pr.Style(width=200.5 if wide else "100%"),
        bg_name="bg_surface",
    )

    dropdown_disabled = bool(show_friend_modal or show_threshold_modal)
    dis_chev_col = rgba_to_color((88.0 / 255.0, 88.0 / 255.0, 90.0 / 255.0, 1.0))

    def _disabled_dd_chev():
        if not dropdown_disabled:
            return None
        return OreIcon(
            name="ChevronDown",
            size=12.0,
            color=dis_chev_col,
            style=pr.Style(
                position=pr.Position.absolute,
                right=9.0,
                top=6.5,
                zIndex=3,
            ),
        )

    form_rows = [
        OreOptionPanel(
            title=area_prompt,
            description="请告知我们事件发生的地方。这能帮我们研究您的案例。",
            descriptionAbove=True,
            showDivider=True,
            style=pr.Style(gap=0.0),
            children=pr.Panel(
                key="area-input-dropdown-button",
                style=pr.Style(width="100%", marginTop=2.0),
                children=[
                    OreDropdown(
                        options=area_opts,
                        value=selected_area,
                        placeholder=area_prompt,
                        menuTitle=area_prompt,
                        disabled=dropdown_disabled,
                        height=25.0,
                        onChange=_on_area_change,
                    ),
                    _disabled_dd_chev(),
                ],
            ),
        ),
        OreOptionPanel(
            title=reason_prompt,
            description="如果有人处于紧急危险之中，请致电当地紧急服务部门。不要等待。",
            descriptionAbove=True,
            showDivider=True,
            style=pr.Style(gap=0.0),
            children=pr.Panel(
                key="reason-input-dropdown-button",
                style=pr.Style(width="100%", marginTop=2.0),
                children=[
                    OreDropdown(
                        options=reason_opts,
                        value=selected_reason,
                        placeholder=reason_prompt,
                        menuTitle=reason_prompt,
                        disabled=dropdown_disabled,
                        height=25.0,
                        onChange=set_selected_reason,
                    ),
                    _disabled_dd_chev(),
                ],
            ),
        ),
        OreOptionPanel(
            title="评论（可选）",
            description="您即将举报此人。请添加评论，描述所发生的情况。",
            showDivider=True,
            style=pr.Style(gap=2.0),
            children=OreTextArea(
                key="player-report-comment-textarea",
                value=comment,
                placeholder="告诉我们更多详情",
                height=58.0,
                onChange=set_comment,
            ),
        ),
        OreOptionPanel(
            showDivider=True,
            children=OreCheckbox(
                key="player-report-confirm-checkbox",
                checked=confirmed,
                onChange=set_confirmed,
                label="据我所知，这些信息是准确和完整的。",
                style=pr.Style(alignSelf=pr.AlignSelf.flex_start),
            ),
        ),
        OreOptionPanel(
            showDivider=True,
            style=pr.Style(paddingTop=10.0, paddingBottom=6.0, gap=4.0),
            children=[
                OreButton(
                    key="player-report-submit-button",
                    testId="player-report-submit-button",
                    label="举报",
                    role="primary",
                    size="md",
                    fullWidth=True,
                    disabled=(not can_submit),
                    onClick=_handle_submit,
                ),
                OreButton(
                    key="player-report-cancel-button",
                    testId="player-report-cancel-button",
                    label="取消",
                    role="secondary",
                    size="md",
                    fullWidth=True,
                    onClick=_handle_cancel,
                ),
            ],
        ),
    ]
    form_card = _build_dark_card(
        form_rows,
        style=pr.Style(
            flexGrow=1 if wide else 0,
            flexShrink=1,
            flexBasis=0 if wide else None,
            width=None if wide else "100%",
        ),
        bg_name="bg_surface",
    )

    active_modal = None
    if show_friend_modal:
        active_modal = OreModal(
            open=True,
            inline=True,
            title="是否举报 %s？" % target_tag,
            width=238.0,
            onClose=_handle_cancel,
            horizontalFooter=False,
            bodyPadding=(8.0, 9.0, 8.0),
            zIndex=LAYERS["modal_base"],
            footer=[
                OreButton(
                    key="player-report-friend-confirm-button",
                    label="仍然举报",
                    role="primary",
                    size="md",
                    fullWidth=True,
                    onClick=partial(set_show_friend_modal, False),
                ),
                OreButton(
                    key="player-report-friend-cancel-button",
                    label="取消",
                    role="secondary",
                    size="md",
                    fullWidth=True,
                    onClick=_handle_cancel,
                ),
            ],
            children=OreText(
                content=(
                    "确定要举报您的好友 %s 吗？提交虚假举报会违反我们的社区标准。"
                    % target_tag
                ),
                variant="body",
                color=palette_color("white"),
            ),
        )
    elif show_threshold_modal:
        active_modal = OreModal(
            open=True,
            inline=True,
            title="是否举报 %s？" % target_tag,
            width=238.0,
            onClose=_handle_cancel,
            horizontalFooter=False,
            bodyPadding=(8.0, 9.0, 8.0),
            zIndex=LAYERS["modal_base"],
            footer=[
                OreButton(
                    key="player-report-threshold-confirm-button",
                    label="仍然举报",
                    role="primary",
                    size="md",
                    fullWidth=True,
                    onClick=partial(set_show_threshold_modal, False),
                ),
                OreButton(
                    key="player-report-threshold-cancel-button",
                    label="取消",
                    role="secondary",
                    size="md",
                    fullWidth=True,
                    onClick=_handle_cancel,
                ),
            ],
            children=OreText(
                content="您近期提交的举报较多。提交虚假举报会违反我们的社区标准。",
                variant="body",
                color=palette_color("white"),
            ),
        )
    elif submitted:
        active_modal = OreModal(
            open=True,
            inline=True,
            title="感谢你的举报",
            width=238.0,
            onClose=_handle_done,
            horizontalFooter=False,
            bodyPadding=(8.0, 9.0, 8.0),
            zIndex=LAYERS["modal_base"],
            footer=[
                OreButton(
                    key="player-report-submitted-done-button",
                    label="完成",
                    role="primary",
                    size="md",
                    fullWidth=True,
                    onClick=_handle_done,
                ),
            ],
            children=OreText(
                content=(
                    "我们已收到您关于 %s 的举报，感谢您帮助维护社区安全。"
                    % target_tag
                ),
                variant="body",
                color=palette_color("white"),
            ),
        )

    body_content = pr.Panel(
        style=pr.Style(
            width="100%",
            paddingHorizontal=10.0,
            paddingTop=8.0,
            paddingBottom=8.0,
            flexDirection=pr.FlexDirection.row if wide else pr.FlexDirection.column,
            alignItems=pr.AlignItems.flex_start if wide else pr.AlignItems.stretch,
            gap=4.0,
        ),
        children=[sidebar_card, form_card],
    )
    if not wide:
        body_content = OreScrollView(
            style=pr.Style(width="100%", height="100%"),
            children=body_content,
        )

    body_children = [
        body_content,
        pr.Image(
            color=palette_color("black", 77.0 / 255.0),
            style=pr.Style(
                position=pr.Position.absolute,
                left=0, right=0, top=0,
                height=1.0,
                zIndex=LAYERS["top_shadow"],
            ),
        ),
    ]
    if active_modal is not None:
        body_children.append(active_modal)

    return pr.Panel(
        key="player_report_screen",
        style=pr.Style(width="100%", height="100%"),
        children=_split_background(
            options.get("backdropTexture", "hbui/background-main"), vp
        ) + [
            pr.Panel(
                style=pr.Style(
                    position=pr.Position.absolute,
                    left=0.0,
                    top=0.0,
                    width="100%",
                    height="100%",
                    flexDirection=pr.FlexDirection.column,
                    zIndex=4,
                ),
                children=[
                    pr.Panel(
                        style=pr.Style(
                            width="100%",
                            zIndex=LAYERS["modal_base"] + 10,
                            flexShrink=0,
                        ),
                        children=OreNavigationBar(
                            title="举报不良行为",
                            showBack=True,
                            onBack=_handle_back,
                        ),
                    ),
                    pr.Panel(
                        style=pr.Style(
                            width="100%",
                            flexGrow=1,
                            flexShrink=1,
                            flexBasis=0,
                        ),
                        children=body_children,
                    ),
                ],
            ),
            OreSnackbarHost(),
            OreToastHost(),
            OrePortalHost(),
            OreSkinPreloader(),
        ],
    )
