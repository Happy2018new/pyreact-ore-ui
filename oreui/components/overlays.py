# -*- coding: utf-8 -*-
# pylint: disable=unexpected-keyword-arg,E1123
"""Ore UI v2 Portal-Backed Overlays (Modal, ConfirmModal, Drawer, Tooltip, Toast) (Python 2.7).

Implements Section 3.5 of `docs/STEP7_EXECUTION_PLAN.md`:
  - Mounts Modals (`layer=1000+`), Drawers (`layer=800`), Tooltips (`layer=520`), and
    Toasts (`layer=2000`) through `OrePortal` when `inline=False`, obeying the global
    JsonUI Layering Budget so `layer:100` scrollbars never pierce floating overlays!
  - Uses `OreTouchShield` (`subtract_rectangles`) to block background clicks while
    cutting exact holes for live `Input` boxes inside Modals.
  - Registers `push_modal_dismiss` to suppress 3D `PaperDoll` bleed and integrate with
    the 5-tier `Esc`/Back return stack.
"""

from functools import partial

from ..core._portal import (
    OrePortal,
    get_modal_depth,
    pop_modal_dismiss,
    push_modal_dismiss,
)
from ..core._shield import OreTouchShield
from ..core._skins import skin_image
from ..core.metrics import get_screen_size
from ..core.pyreact_bridge import get_pyreact
from ..core.sound import play_sound
from ..core.theme import palette_color, rgba_to_color
from ..tokens.spacing import LAYERS, LAYOUT
from ._utils import coerce_color, merge_style, normalize_children_list
from .button import CloseButton, OreButton
from .containers import OreScrollView
from .feedback import OreDivider
from .media import BevelBox, NineSlicePanel, OreIcon
from .typography import OreText

pr = get_pyreact()
_OVERLAY_SEQ = [0]

_MODAL_HEADER_PALETTES = {
    "neutral": ("header_bar", "text_dark", True),
    "destructive": ("btn_destructive_default", "white", False),
    "primary": ("btn_primary_default", "white", False),
    "informative": ("header_bar", "text_dark", True),
    "notice": ("header_bar", "text_dark", True),
}

_TOAST_ROLES = {
    "informative": ("informationIconMedium", (0.1804, 0.4196, 0.8980, 1.0)),
    "info": ("informationIconMedium", (0.1804, 0.4196, 0.8980, 1.0)),
    "success": ("checkmarkIconMedium", (0.2353, 0.5216, 0.1529, 1.0)),
    "warning": ("warningIcon", (1.0, 0.9412, 0.4000, 1.0)),
    "notice": ("warningIcon", (1.0, 0.9412, 0.4000, 1.0)),
    "destructive": ("warningIcon", (0.7922, 0.2118, 0.2118, 1.0)),
    "error": ("warningIcon", (0.7922, 0.2118, 0.2118, 1.0)),
    "neutral": ("bellIcon", (0.5490, 0.5529, 0.5647, 1.0)),
}


def _next_overlay_id(prefix):
    _OVERLAY_SEQ[0] += 1
    return "%s_%d" % (prefix, _OVERLAY_SEQ[0])


def _build_modal_header(title, role, on_close, hide_close):
    skin_name, ink_name, is_light = _MODAL_HEADER_PALETTES.get(role, _MODAL_HEADER_PALETTES["neutral"])
    ink_col = palette_color(ink_name)
    right_el = []
    if not hide_close and callable(on_close):
        right_el.append(CloseButton(onClick=on_close, light=is_light, size=18.0))

    return pr.Panel(
        style=pr.Style(width="100%", height=24.0, flexShrink=0),
        children=[
            skin_image(
                skin_name,
                style=pr.Style(position=pr.Position.absolute, left=0, top=0, right=0, bottom=0, zIndex=1),
            ),
            pr.Panel(
                style=pr.Style(
                    width="100%",
                    height=22.0,
                    paddingHorizontal=6.0,
                    flexDirection=pr.FlexDirection.row,
                    alignItems=pr.AlignItems.center,
                    justifyContent=pr.JustifyContent.space_between,
                    zIndex=2,
                ),
                children=[
                    pr.Panel(style=pr.Style(width=18.0, height=18.0)),
                    OreText(
                        content=title,
                        variant="title",
                        color=ink_col,
                        align=pr.TextAlignment.center,
                        singleLine=True,
                        style=pr.Style(flexGrow=1, flexShrink=1),
                    ),
                    pr.Panel(
                        style=pr.Style(width=18.0, height=18.0, alignItems=pr.AlignItems.center, justifyContent=pr.JustifyContent.center),
                        children=right_el,
                    ),
                ],
            ),
        ],
    )


def _build_modal_body(children, scrollable, body_height):
    body_children = normalize_children_list(children)
    inner_style = pr.Style(padding=10.0, flexDirection=pr.FlexDirection.column, gap=6.0)
    if scrollable:
        return OreScrollView(
            style=pr.Style(width="100%", height=float(body_height)),
            contentStyle=inner_style,
            children=body_children,
        )
    return pr.Panel(style=merge_style(pr.Style(width="100%"), inner_style), children=body_children)


def _build_modal_footer(footer_items, horizontal):
    direction = pr.FlexDirection.row if horizontal else pr.FlexDirection.column
    return pr.Panel(
        style=pr.Style(width="100%", flexDirection=pr.FlexDirection.column, flexShrink=0),
        children=[
            OreDivider(),
            pr.Panel(
                style=pr.Style(
                    width="100%",
                    paddingHorizontal=10.0,
                    paddingVertical=8.0,
                    flexDirection=direction,
                    alignItems=pr.AlignItems.center,
                    justifyContent=pr.JustifyContent.flex_end,
                    gap=6.0,
                ),
                children=footer_items,
            ),
        ],
    )


def _build_modal_overlay_tree(dialog, modal_layer, close_on_scrim, on_close, input_holes):
    sw, sh = get_screen_size()
    return pr.Panel(
        style=pr.Style(
            position=pr.Position.absolute, left=0.0, top=0.0, width="100%", height="100%",
            alignItems=pr.AlignItems.center, justifyContent=pr.JustifyContent.center, zIndex=modal_layer,
        ),
        children=[
            pr.Image(color=palette_color("scrim"), style=pr.Style(position=pr.Position.absolute, left=0, top=0, right=0, bottom=0, zIndex=1)),
            OreTouchShield(bounds=(0.0, 0.0, sw, sh), holes=input_holes, onPress=on_close if close_on_scrim else None, zIndex=2),
            dialog,
        ],
    )


@pr.Component
def OreModal(open=True, title="", onClose=None, children=None, style=None, **options):
    """Centered Bedrock 1.26.71 `modal_dialog_dark` dialog with hole-cut `OreTouchShield`."""
    pid_ref = pr.use_ref(None)
    if pid_ref.current is None:
        pid_ref.current = _next_overlay_id("modal")
    is_open = bool(open)

    def _sync_stack():
        if not is_open:
            return None
        return partial(pop_modal_dismiss, push_modal_dismiss(onClose))

    pr.use_effect(_sync_stack, (is_open, onClose))
    if not is_open:
        return None if options.get("inline", False) else OrePortal(portalId=pid_ref.current, layer=LAYERS["modal_base"], children=None)

    dialog_w = float(options.get("width", min(LAYOUT["modal_max_width"], 240.0)))
    sections = [
        _build_modal_header(title, options.get("role", "neutral"), onClose, bool(options.get("hideCloseButton", False))),
        _build_modal_body(children, bool(options.get("scrollable", False)), options.get("bodyHeight", 100.0)),
    ]
    footer_items = normalize_children_list(options.get("footer", None))
    if footer_items:
        sections.append(_build_modal_footer(footer_items, bool(options.get("horizontalFooter", True))))

    dialog = NineSlicePanel(
        textureId="modal_dialog_dark",
        style=merge_style(pr.Style(width=dialog_w, flexDirection=pr.FlexDirection.column, zIndex=4), style),
        children=sections,
    )
    modal_layer = int(options.get("zIndex", LAYERS["modal_base"] + max(0, get_modal_depth() - 1) * LAYERS["modal_step"]))
    overlay_tree = _build_modal_overlay_tree(dialog, modal_layer, bool(options.get("closeOnScrim", True)), onClose, options.get("inputHoles", None))
    if options.get("inline", True) and not options.get("usePortal", False):
        return overlay_tree
    return OrePortal(portalId=pid_ref.current, layer=modal_layer, children=overlay_tree)


@pr.Component
def OreConfirmModal(open=True, title="", message="", onConfirm=None, onCancel=None, **options):
    """Pre-wired confirmation dialog with primary/destructive confirm & secondary cancel."""
    destructive = bool(options.get("destructive", False))
    confirm_role = "destructive" if destructive else "primary"
    header_role = options.get("role", "destructive" if destructive else "neutral")

    body_items = []
    if message:
        body_items.append(OreText(content=message, variant="body"))
    body_items.extend(normalize_children_list(options.get("children", None)))

    footer_btns = [
        OreButton(
            label=options.get("cancelLabel", "取消"),
            role="secondary",
            onClick=onCancel,
            style=pr.Style(flexGrow=1, flexShrink=0, flexBasis=0),
        ),
        OreButton(
            label=options.get("confirmLabel", "确认"),
            role=confirm_role,
            disabled=bool(options.get("confirmDisabled", False)),
            onClick=onConfirm,
            style=pr.Style(flexGrow=1, flexShrink=0, flexBasis=0),
        ),
    ]
    return OreModal(
        open=open,
        title=title,
        role=header_role,
        onClose=onCancel,
        closeOnScrim=bool(options.get("closeOnScrim", True)),
        width=options.get("width", 224.0),
        footer=footer_btns,
        horizontalFooter=True,
        inline=options.get("inline", True),
        usePortal=options.get("usePortal", False),
        inputHoles=options.get("inputHoles", None),
        style=options.get("style", None),
        children=body_items,
    )


def _close_drawer_cb(on_close, disable_sound=False):
    if not disable_sound:
        play_sound("ui.drawer_close")
    if callable(on_close):
        on_close()


def _build_drawer_box(title, close_cb, children, style, options):
    anchor = options.get("anchor", "right")
    drawer_w = float(options.get("width", LAYOUT["drawer_width"]))
    header_items = [OreText(content=title, variant="title", color=palette_color("white"), singleLine=True, style=pr.Style(flexGrow=1, flexShrink=1))]
    if close_cb is not None and not bool(options.get("hideCloseButton", False)):
        header_items.append(CloseButton(onClick=close_cb, light=False, size=18.0))

    body_children = normalize_children_list(children)
    body_el = (
        OreScrollView(style=pr.Style(flexGrow=1, flexShrink=1, flexBasis=0, width="100%"), contentStyle=pr.Style(padding=8.0, flexDirection=pr.FlexDirection.column, gap=4.0), children=body_children)
        if bool(options.get("scrollable", True)) else pr.Panel(style=pr.Style(flexGrow=1, flexShrink=1, width="100%", padding=8.0, flexDirection=pr.FlexDirection.column, gap=4.0), children=body_children)
    )
    panel_parts = [
        pr.Panel(style=pr.Style(width="100%", height=24.0, paddingHorizontal=8.0, flexDirection=pr.FlexDirection.row, alignItems=pr.AlignItems.center, justifyContent=pr.JustifyContent.space_between, flexShrink=0), children=header_items),
        OreDivider(),
        body_el,
    ]
    footer_items = normalize_children_list(options.get("footer", None))
    if footer_items:
        panel_parts.append(_build_modal_footer(footer_items, True))

    pos_kwargs = {"position": pr.Position.absolute, "top": 0.0, "bottom": 0.0, "width": drawer_w, "flexDirection": pr.FlexDirection.column, "zIndex": 4}
    pos_kwargs["left" if anchor == "left" else "right"] = 0.0
    return anchor, drawer_w, NineSlicePanel(textureId="modal_dialog_dark", style=merge_style(pr.Style(**pos_kwargs), style), children=panel_parts)


@pr.Component
def OreDrawer(open=True, title="", onClose=None, children=None, style=None, **options):
    """Slide-over Ore UI side drawer (`layer=800`) with `ui.drawer_open/close` audio."""
    pid_ref = pr.use_ref(None)
    if pid_ref.current is None:
        pid_ref.current = _next_overlay_id("drawer")
    is_open = bool(open)
    disable_sound = bool(options.get("disableSound", False))
    close_cb = partial(_close_drawer_cb, onClose, disable_sound) if callable(onClose) else None

    def _sync_drawer():
        if not is_open:
            return None
        if not disable_sound:
            play_sound("ui.drawer_open")
        return partial(pop_modal_dismiss, push_modal_dismiss(close_cb))

    pr.use_effect(_sync_drawer, (is_open, disable_sound))
    if not is_open:
        if options.get("inline", True) and not options.get("usePortal", False):
            return None
        return OrePortal(portalId=pid_ref.current, layer=LAYERS["drawer"], children=None)

    sw, sh = get_screen_size()
    anchor, drawer_w, drawer_box = _build_drawer_box(title, close_cb, children, style, options)
    scrim_bounds = (drawer_w, 0.0, max(0.0, sw - drawer_w), sh) if anchor == "left" else (0.0, 0.0, max(0.0, sw - drawer_w), sh)
    drawer_layer = int(options.get("zIndex", LAYERS["drawer"]))
    tree = pr.Panel(
        style=pr.Style(position=pr.Position.absolute, left=0, top=0, width="100%", height="100%", zIndex=drawer_layer),
        children=[
            pr.Image(color=palette_color("scrim"), style=pr.Style(position=pr.Position.absolute, left=0, top=0, right=0, bottom=0, zIndex=1)),
            OreTouchShield(bounds=scrim_bounds, onPress=close_cb if bool(options.get("closeOnScrim", True)) else None, zIndex=2),
            drawer_box,
        ],
    )
    if options.get("inline", True) and not options.get("usePortal", False):
        return tree
    return OrePortal(portalId=pid_ref.current, layer=drawer_layer, children=tree)


@pr.Component
def OreTooltip(text="", visible=True, style=None, **options):
    """Dark Bedrock Ore UI tooltip bubble (`layer=520`)."""
    if not visible:
        return None
    title = options.get("title", None)
    body_items = []
    if title:
        body_items.append(OreText(content=title, variant="row_title", color=palette_color("white")))
    if text:
        body_items.append(OreText(content=text, variant="caption", color=palette_color("white")))
    body_items.extend(normalize_children_list(options.get("children", None)))

    box_style = merge_style(
        pr.Style(
            maxWidth=float(options.get("maxWidth", 160.0)),
            paddingHorizontal=6.0,
            paddingVertical=4.0,
            flexDirection=pr.FlexDirection.column,
            gap=2.0,
            zIndex=int(options.get("zIndex", LAYERS["tooltip"])),
        ),
        style,
    )
    return NineSlicePanel(textureId="hbui/tooltip", style=box_style, children=body_items)


@pr.Component
def OreToast(message="", visible=True, role="informative", style=None, **options):
    """Top/bottom floating Ore UI status notification toast (`layer=2000`)."""
    if not visible:
        return None
    default_icon, accent_rgba = _TOAST_ROLES.get(role, _TOAST_ROLES["informative"])
    icon_name = options.get("icon", default_icon)
    accent_col = coerce_color(options.get("accentColor", None)) or rgba_to_color(accent_rgba)
    title = options.get("title", None)
    on_close = options.get("onClose", None)

    copy_items = []
    if title:
        copy_items.append(OreText(content=title, variant="row_title", color=palette_color("white")))
    if message:
        copy_items.append(OreText(content=message, variant="body", color=palette_color("secondary_grey")))

    row_items = [pr.Image(color=accent_col, style=pr.Style(width=3.0, height=18.0, flexShrink=0))]
    if icon_name:
        row_items.append(OreIcon(name=icon_name, size=12.0, color=accent_col))
    row_items.append(
        pr.Panel(style=pr.Style(flexGrow=1, flexShrink=1, flexDirection=pr.FlexDirection.column, gap=1.0), children=copy_items)
    )
    if callable(on_close):
        row_items.append(CloseButton(onClick=on_close, light=False, size=16.0))

    card = BevelBox(
        role="neutral90",
        borderWidth=1.0,
        bevelWidth=1.0,
        bottomLip=1.0,
        backgroundColor=palette_color("bg_darker"),
        borderColor=palette_color("border_dark"),
        style=merge_style(
            pr.Style(
                minWidth=140.0,
                maxWidth=260.0,
                paddingHorizontal=6.0,
                paddingVertical=5.0,
                flexDirection=pr.FlexDirection.row,
                alignItems=pr.AlignItems.center,
                gap=6.0,
            ),
            style,
        ),
        children=row_items,
    )
    if bool(options.get("inline", False)):
        return card

    anchor_kwargs = {
        "position": pr.Position.absolute,
        "left": 0.0,
        "right": 0.0,
        "alignItems": pr.AlignItems.center,
        "zIndex": int(options.get("zIndex", LAYERS["toast"])),
    }
    pos_key = "bottom" if options.get("position", "top") == "bottom" else "top"
    anchor_kwargs[pos_key] = float(options.get("offset", 10.0))
    return pr.Panel(style=pr.Style(**anchor_kwargs), children=card)
