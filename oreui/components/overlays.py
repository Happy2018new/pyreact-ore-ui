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
import math
import time

from ..core._button import NativeOrePressable
from ..core._motion import (
    DRAWER_DURATION_MS,
    EASE_IN_OUT,
    EASE_OUT,
    LINEAR,
    SNACKBAR_IN_MS,
    SNACKBAR_OUT_MS,
    TOAST_IN_MS,
    TOAST_OUT_MS,
    TOOLTIP_POP_MS,
    mark_native_dirty,
    use_mount_transition,
    use_presence_transition,
)
from ..core._notifications import (
    DEFAULT_SNACKBAR_DURATION_MS,
    DEFAULT_TOAST_DURATION_MS,
    use_snackbar_queue,
    use_toast_queue,
)
from ..core._portal import (
    OrePortal,
    get_modal_depth,
    pop_modal_dismiss,
    push_modal_dismiss,
)
from ..core._shield import OreTouchShield
from ..core._skins import skin_image
from ..core._text import NativeOreText
from ..core.input_mode import is_touch_mode
from ..core.metrics import are_animations_enabled, get_gui_scale, get_screen_size
from ..core.pyreact_bridge import get_pyreact
from ..core.sound import play_sound
from ..core.theme import palette_color, rgba_to_color
from ..tokens.spacing import LAYERS, LAYOUT
from ..tokens.typography import OreFont, layout_text
from ._utils import coerce_color, merge_style, normalize_children_list
from .button import CloseButton, OreButton
from .containers import OreScrollView
from .feedback import OreDivider
from .media import NineSlicePanel, OreIcon
from .typography import OreText

pr = get_pyreact()
_OVERLAY_SEQ = [0]

_TRANSPARENT_SHIELD_SKINS = {
    "default": "transparent",
    "hover": "transparent",
    "pressed": "transparent",
    "disabled": "transparent",
}

_MODAL_HEADER_PALETTES = {
    "neutral": (None, "white", False),
    "destructive": (None, "white", False),
    "primary": (None, "white", False),
    "informative": (None, "white", False),
    "notice": (None, "white", False),
    "light": ("header_bar", "text_dark", True),
}

_SNACKBAR_FONT_SIZE = 6.8
_SNACKBAR_LINE_HEIGHT = 10.0
_SNACKBAR_PAD_LEFT = 4.0
_SNACKBAR_PAD_RIGHT = 3.0
_SNACKBAR_SHADOW_ALPHA = 0.45
_SNACKBAR_BG_RGBA = (31.0 / 255.0, 31.0 / 255.0, 31.0 / 255.0, 1.0)
_TOAST_SUBTITLE_RGBA = (170.0 / 255.0, 170.0 / 255.0, 170.0 / 255.0, 1.0)


def _next_overlay_id(prefix):
    _OVERLAY_SEQ[0] += 1
    return "%s_%d" % (prefix, _OVERLAY_SEQ[0])


def _build_modal_header(title, role, on_close, hide_close, title_variant="row_title"):
    skin_name, ink_name, is_light = _MODAL_HEADER_PALETTES.get(role, _MODAL_HEADER_PALETTES["neutral"])
    ink_col = palette_color(ink_name)
    right_el = []
    if not hide_close and callable(on_close):
        right_el.append(CloseButton(
            key="closeModalTestId",
            testId="closeModalTestId",
            onClick=on_close, light=is_light, size=20.0,
            style=pr.Style(position=pr.Position.absolute, left=1.0, top=1.0),
        ))

    bg_el = (
        [skin_image(skin_name, style=pr.Style(position=pr.Position.absolute, left=0, top=0, right=0, bottom=0, zIndex=1))]
        if skin_name else []
    )
    return pr.Panel(
        style=pr.Style(width="100%", height=24.0, flexShrink=0),
        children=bg_el + [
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
                        variant=title_variant,
                        color=ink_col,
                        align=pr.TextAlignment.center,
                        singleLine=True,
                        style=pr.Style(flexGrow=1, flexShrink=1),
                    ),
                    pr.Panel(
                        style=pr.Style(width=20.0, height=20.0, alignItems=pr.AlignItems.center, justifyContent=pr.JustifyContent.center),
                        children=right_el,
                    ),
                ],
            ),
        ],
    )


def _build_modal_body(children, scrollable, body_height, body_padding=None, has_footer=True):
    body_children = normalize_children_list(children)
    if isinstance(body_padding, (tuple, list)) and len(body_padding) == 3:
        pad_x, pad_top, pad_bot = float(body_padding[0]), float(body_padding[1]), float(body_padding[2])
        is_flush = False
        inner_style = pr.Style(
            paddingHorizontal=pad_x,
            paddingTop=pad_top,
            paddingBottom=pad_bot,
            flexDirection=pr.FlexDirection.column,
            justifyContent=pr.JustifyContent.center,
            gap=0.0,
        )
    elif body_padding is not None:
        pad = float(body_padding)
        is_flush = (pad <= 0.0)
        inner_style = pr.Style(
            paddingHorizontal=pad,
            paddingTop=pad,
            paddingBottom=pad,
            flexDirection=pr.FlexDirection.column,
            justifyContent=pr.JustifyContent.center,
            gap=0.0 if pad <= 0.0 else 6.0,
        )
    else:
        is_flush = False
        inner_style = pr.Style(
            paddingHorizontal=8.0,
            paddingTop=8.0,
            paddingBottom=9.0,
            flexDirection=pr.FlexDirection.column,
            justifyContent=pr.JustifyContent.center,
            gap=6.0,
        )
    content = (
        OreScrollView(
            style=pr.Style(width="100%", height=float(body_height)),
            contentStyle=inner_style,
            children=body_children,
        )
        if scrollable else pr.Panel(style=merge_style(pr.Style(width="100%"), inner_style), children=body_children)
    )
    if is_flush:
        return pr.Panel(
            style=pr.Style(width="100%", paddingHorizontal=1.0, paddingBottom=1.0, flexShrink=0),
            children=pr.Panel(
                style=pr.Style(width="100%", flexShrink=0),
                children=[
                    pr.Image(color=rgba_to_color((91.0 / 255.0, 92.0 / 255.0, 92.0 / 255.0, 1.0)),
                             style=pr.Style(position=pr.Position.absolute, left=1.0, right=0, top=0, height=1.0, zIndex=1)),
                    pr.Image(color=rgba_to_color((124.0 / 255.0, 124.0 / 255.0, 125.0 / 255.0, 1.0)),
                             style=pr.Style(position=pr.Position.absolute, left=0, top=0, width=1.0, height=1.0, zIndex=1)),
                    pr.Image(color=palette_color("border_dark"),
                             style=pr.Style(position=pr.Position.absolute, left=0, right=0, top=1.0, height=1.0, zIndex=1)),
                    pr.Panel(style=pr.Style(width="100%", paddingTop=2.0, zIndex=2), children=content),
                ],
            ),
        )
    if not has_footer:
        return pr.Panel(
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
                    pr.Panel(style=pr.Style(width="100%", paddingTop=1.0, zIndex=2), children=content),
                ],
            ),
        )
    return pr.Panel(
        style=pr.Style(width="100%", paddingHorizontal=1.0, flexShrink=0),
        children=pr.Panel(
            style=pr.Style(width="100%", flexShrink=0),
            children=[
                pr.Image(color=rgba_to_color((91.0 / 255.0, 92.0 / 255.0, 92.0 / 255.0, 1.0)),
                         style=pr.Style(position=pr.Position.absolute, left=1.0, right=0, top=0, height=1.0, zIndex=1)),
                pr.Image(color=rgba_to_color((124.0 / 255.0, 124.0 / 255.0, 125.0 / 255.0, 1.0)),
                         style=pr.Style(position=pr.Position.absolute, left=0, top=0, width=1.0, height=1.0, zIndex=1)),
                pr.Image(color=palette_color("bg_dark"),
                         style=pr.Style(position=pr.Position.absolute, left=0, right=0, top=1.0, bottom=1.0, zIndex=1)),
                pr.Image(color=rgba_to_color((91.0 / 255.0, 92.0 / 255.0, 92.0 / 255.0, 1.0)),
                         style=pr.Style(position=pr.Position.absolute, left=0, right=0, bottom=0, height=1.0, zIndex=1)),
                pr.Panel(style=pr.Style(width="100%", paddingVertical=1.0, zIndex=2), children=content),
            ],
        ),
    )


def _build_modal_footer(footer_items, horizontal):
    direction = pr.FlexDirection.row if horizontal else pr.FlexDirection.column
    return pr.Panel(
        style=pr.Style(
            width="100%",
            paddingHorizontal=9.0,
            paddingTop=7.0,
            paddingBottom=9.0,
            flexDirection=direction,
            alignItems=pr.AlignItems.stretch if not horizontal else pr.AlignItems.center,
            justifyContent=pr.JustifyContent.flex_end,
            gap=4.0 if horizontal else 2.0,
            flexShrink=0,
        ),
        children=footer_items,
    )


def _build_modal_overlay_tree(dialog, modal_layer, close_on_scrim, on_close, input_holes):
    sw, sh = get_screen_size()
    return pr.Panel(
        style=pr.Style(
            position=pr.Position.absolute, left=0.0, top=0.0, width="100%", height="100%",
            alignItems=pr.AlignItems.center, justifyContent=pr.JustifyContent.center, zIndex=modal_layer,
        ),
        children=[
            pr.Image(color=palette_color("black", 0.70), style=pr.Style(position=pr.Position.absolute, left=0, top=0, right=0, bottom=0, zIndex=1)),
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

    dialog_w = float(options.get("width", min(LAYOUT["modal_max_width"], 238.0)))
    footer_items = normalize_children_list(options.get("footer", None))
    sections = [
        _build_modal_header(
            title,
            options.get("role", "neutral"),
            onClose,
            bool(options.get("hideCloseButton", False)),
            title_variant=options.get("titleVariant", "row_title"),
        ),
        _build_modal_body(
            children,
            bool(options.get("scrollable", False)),
            options.get("bodyHeight", 100.0),
            body_padding=options.get("bodyPadding", None),
            has_footer=bool(footer_items),
        ),
    ]
    if footer_items:
        sections.append(_build_modal_footer(footer_items, bool(options.get("horizontalFooter", True))))

    dialog = pr.Panel(
        style=merge_style(pr.Style(width=dialog_w, flexDirection=pr.FlexDirection.column, zIndex=4), style),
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
            pr.Panel(style=pr.Style(width="100%", flexDirection=pr.FlexDirection.column, zIndex=2), children=sections),
        ],
    )
    modal_layer = int(options.get("zIndex", LAYERS["modal_base"] + max(0, get_modal_depth() - 1) * LAYERS["modal_step"]))
    overlay_tree = _build_modal_overlay_tree(dialog, modal_layer, bool(options.get("closeOnScrim", True)), onClose, options.get("inputHoles", None))
    if options.get("inline", True) and not options.get("usePortal", False):
        return overlay_tree
    return OrePortal(portalId=pid_ref.current, layer=modal_layer, children=overlay_tree)


@pr.Component
def OreConfirmModal(open=True, title="", message="", onConfirm=None, onCancel=None, **options):
    """Pre-wired official vertical-stack confirmation dialog (`248px` dark modal)."""
    destructive = bool(options.get("destructive", False))
    confirm_role = "destructive" if destructive else "primary"
    header_role = options.get("role", "neutral")
    horizontal_footer = bool(options.get("horizontalFooter", False))
    cancel_first = bool(options.get("cancelFirst", destructive))

    body_items = []
    if message:
        msg_align = pr.TextAlignment.center if bool(options.get("centerMessage", False)) else pr.TextAlignment.left
        body_items.append(OreText(content=message, variant="body", align=msg_align))
    body_items.extend(normalize_children_list(options.get("children", None)))

    btn_style = pr.Style(flexGrow=1, flexShrink=0, flexBasis=0) if horizontal_footer else pr.Style(width="100%")
    cancel_btn = OreButton(
        label=options.get("cancelLabel", "取消"),
        role="secondary",
        fullWidth=not horizontal_footer,
        onClick=onCancel,
        style=btn_style,
    )
    confirm_btn = OreButton(
        label=options.get("confirmLabel", "确认"),
        role=confirm_role,
        fullWidth=not horizontal_footer,
        disabled=bool(options.get("confirmDisabled", False)),
        onClick=onConfirm,
        style=btn_style,
    )
    footer_btns = [cancel_btn, confirm_btn] if (cancel_first or horizontal_footer) else [confirm_btn, cancel_btn]
    return OreModal(
        open=open,
        title=title,
        role=header_role,
        onClose=onCancel,
        closeOnScrim=bool(options.get("closeOnScrim", True)),
        width=options.get("width", 238.0),
        footer=footer_btns,
        horizontalFooter=horizontal_footer,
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


def _build_drawer_header(title, close_cb, options):
    custom_hdr = options.get("headerContent", None)
    if custom_hdr is not None:
        close_el = None
        if close_cb is not None and not bool(options.get("hideCloseButton", False)):
            if options.get("closeButtonBox", False):
                close_el = NativeOrePressable(
                    skinPrefix="btn_flat_neutral", pressOffset=0.0, sound="random.click", onClick=close_cb,
                    style=pr.Style(width=24.0, height=24.0, flexShrink=0),
                    children=pr.Panel(
                        style=pr.Style(width="100%", height="100%", alignItems=pr.AlignItems.center, justifyContent=pr.JustifyContent.center),
                        children=OreIcon(name="hbui/crosswhite", size=7.0),
                    ),
                )
            else:
                close_el = CloseButton(onClick=close_cb, light=False, size=20.0)
        return pr.Panel(
            style=pr.Style(
                width="100%", height=float(options.get("headerHeight", 32.0)), paddingHorizontal=4.0,
                flexDirection=pr.FlexDirection.row, alignItems=pr.AlignItems.center,
                justifyContent=pr.JustifyContent.space_between, gap=4.0, flexShrink=0,
            ),
            children=[custom_hdr, close_el],
        )
    header_items = [OreText(content=title, variant="title", color=palette_color("white"), singleLine=True, style=pr.Style(flexGrow=1, flexShrink=1))]
    if close_cb is not None and not bool(options.get("hideCloseButton", False)):
        header_items.append(CloseButton(onClick=close_cb, light=False, size=18.0))
    return pr.Panel(
        style=pr.Style(
            width="100%", height=24.0, paddingHorizontal=8.0,
            flexDirection=pr.FlexDirection.row, alignItems=pr.AlignItems.center,
            justifyContent=pr.JustifyContent.space_between, flexShrink=0,
        ),
        children=header_items,
    )


def _build_drawer_body(children, options):
    body_pad = float(options.get("bodyPadding", 8.0))
    body_children = normalize_children_list(children)
    body_el = (
        OreScrollView(style=pr.Style(flexGrow=1, flexShrink=1, flexBasis=0, width="100%"), contentStyle=pr.Style(padding=body_pad, flexDirection=pr.FlexDirection.column, gap=4.0), children=body_children)
        if bool(options.get("scrollable", True)) else pr.Panel(style=pr.Style(flexGrow=1, flexShrink=1, width="100%", padding=body_pad, flexDirection=pr.FlexDirection.column, gap=0.0 if body_pad <= 0.0 else 4.0), children=body_children)
    )
    if not options.get("darkBody", False):
        return body_el
    dark_bottom = 4.0 if options.get("bottomStrip", False) else 0.0
    return pr.Panel(
        style=pr.Style(flexGrow=1, flexShrink=1, flexBasis=0, width="100%", paddingHorizontal=4.0, paddingBottom=dark_bottom),
        children=pr.Panel(
            style=pr.Style(width="100%", height="100%"),
            children=[
                pr.Image(color=palette_color("border_dark"), style=pr.Style(position=pr.Position.absolute, left=0, top=0, right=0, bottom=0, zIndex=1)),
                pr.Image(color=palette_color("bg_dark"), style=pr.Style(position=pr.Position.absolute, left=1.0, top=0.0, right=1.0, bottom=1.0 if dark_bottom > 0.0 else 0.0, zIndex=1)),
                pr.Panel(style=pr.Style(position=pr.Position.absolute, left=1.0, top=0.0, right=1.0, bottom=1.0 if dark_bottom > 0.0 else 0.0, zIndex=2), children=body_el),
            ],
        ),
    )


def _build_drawer_box(title, close_cb, children, style, options, **geom):
    slide_progress = float(geom.get("slide_progress", 1.0))
    box_ref = geom.get("box_ref", None)
    anchor = options.get("anchor", "right")
    drawer_w = float(options.get("width", LAYOUT["drawer_width"]))
    panel_parts = [_build_drawer_header(title, close_cb, options)]
    if options.get("subHeader", None) is not None:
        if bool(options.get("subHeaderDivider", True)):
            panel_parts.append(pr.Image(color=palette_color("border_dark"), style=pr.Style(width="100%", height=1.0, flexShrink=0)))
        sub_pad = float(options.get("subHeaderPadding", 0.0))
        if sub_pad > 0.0:
            panel_parts.append(pr.Panel(style=pr.Style(width="100%", paddingHorizontal=sub_pad, flexShrink=0), children=options["subHeader"]))
        else:
            panel_parts.append(options["subHeader"])
    else:
        panel_parts.append(OreDivider())
    panel_parts.append(_build_drawer_body(children, options))
    footer_items = normalize_children_list(options.get("footer", None))
    if footer_items:
        panel_parts.append(_build_modal_footer(footer_items, True))
    elif options.get("bottomStrip", False) and not options.get("darkBody", False):
        panel_parts.append(pr.Image(color=palette_color("border_dark"), style=pr.Style(width="100%", height=1.0, flexShrink=0)))
        panel_parts.append(pr.Image(color=palette_color("bg_surface"), style=pr.Style(width="100%", height=4.0, flexShrink=0)))

    pos_kwargs = {"position": pr.Position.absolute, "top": 0.0, "bottom": 0.0, "width": drawer_w, "flexDirection": pr.FlexDirection.column, "zIndex": 4}
    if options.get("keepMounted", False):
        pos_kwargs["left" if anchor == "left" else "right"] = 0.0
    else:
        pos_kwargs["left" if anchor == "left" else "right"] = -drawer_w * (1.0 - max(0.0, min(1.0, slide_progress)))
    box_shield = NativeOrePressable(
        key="shield_shard_drawer_box",
        skins=_TRANSPARENT_SHIELD_SKINS,
        pressOffset=0.0,
        sound=None,
        onClick=None,
        style=pr.Style(position=pr.Position.absolute, left=0, top=0, right=0, bottom=0, zIndex=1),
    )
    if options.get("flatShell", False):
        shell = pr.Panel(
            key="drawer_box_anim", ref=box_ref, style=merge_style(pr.Style(**pos_kwargs), style),
            children=[
                pr.Image(color=palette_color("border_dark"), style=pr.Style(position=pr.Position.absolute, left=0, top=0, right=0, bottom=0, zIndex=1)),
                pr.Image(color=palette_color("bg_surface"), style=pr.Style(position=pr.Position.absolute, left=1.0, top=1.0, right=1.0, bottom=1.0, zIndex=1)),
                box_shield,
                pr.Panel(style=pr.Style(position=pr.Position.absolute, left=1.0, top=1.0, right=1.0, bottom=1.0, flexDirection=pr.FlexDirection.column, zIndex=2), children=panel_parts),
            ],
        )
        return anchor, drawer_w, shell
    return anchor, drawer_w, pr.Panel(
        key="drawer_box_anim", ref=box_ref, style=merge_style(pr.Style(**pos_kwargs), style),
        children=[
            box_shield,
            NineSlicePanel(textureId="modal_dialog_dark", style=pr.Style(width="100%", height="100%", flexDirection=pr.FlexDirection.column, zIndex=2), children=panel_parts),
        ],
    )


@pr.Component
def OreDrawer(open=True, title="", onClose=None, children=None, style=None, **options):
    """Slide-over Ore UI side drawer (`layer=800`) with zero-relayout 275ms motion & audio."""
    pid_ref = pr.use_ref(None)
    if pid_ref.current is None:
        pid_ref.current = _next_overlay_id("drawer")
    is_open = bool(open)
    keep_mounted = bool(options.get("keepMounted", False))
    disable_sound = bool(options.get("disableSound", False))
    close_cb = partial(_close_drawer_cb, onClose, disable_sound) if callable(onClose) else None

    sw, sh = get_screen_size()
    anchor = options.get("anchor", "right")
    drawer_w = float(options.get("width", LAYOUT["drawer_width"]))
    box_ref = pr.use_ref(None)
    scrim_ref = pr.use_ref(None)
    comp_ref = pr.use_ref(None)

    def _apply_drawer_frame(slide_p, scrim_p):
        sp = max(0.0, min(1.0, float(slide_p)))
        ap = max(0.0, min(1.0, float(scrim_p)))
        bctrl = box_ref.current
        if bctrl is not None and hasattr(bctrl, "SetPosition"):
            if anchor == "left":
                bx = -drawer_w * (1.0 - sp)
            else:
                bx = (sw - drawer_w) + drawer_w * (1.0 - sp)
            bctrl.SetPosition((bx, 0.0))
        sctrl = scrim_ref.current
        if sctrl is not None and hasattr(sctrl, "SetAlpha"):
            sctrl.SetAlpha(0.70 * ap)
        cctrl = comp_ref.current
        if cctrl is not None and hasattr(cctrl, "SetAlpha"):
            cctrl.SetAlpha(ap)
        mark_native_dirty()

    mounted, slide_p, scrim_p, _is_anim = use_presence_transition(
        is_open, DRAWER_DURATION_MS, DRAWER_DURATION_MS,
        enter_easing=EASE_IN_OUT, exit_easing=EASE_IN_OUT, secondary_easing=EASE_OUT,
        on_frame=_apply_drawer_frame,
    )

    def _sync_drawer():
        if keep_mounted and mounted:
            _apply_drawer_frame(slide_p, scrim_p)
        if not is_open:
            return None
        if not disable_sound:
            play_sound("ui.drawer_open")
        return partial(pop_modal_dismiss, push_modal_dismiss(close_cb))

    pr.use_effect(_sync_drawer, (is_open, mounted, disable_sound, keep_mounted, sw))
    if (not mounted) and (not keep_mounted):
        if options.get("inline", True) and not options.get("usePortal", False):
            return None
        return OrePortal(portalId=pid_ref.current, layer=LAYERS["drawer"], children=None)

    anchor, drawer_w, drawer_box = _build_drawer_box(title, close_cb, children, style, options, slide_progress=slide_p, box_ref=box_ref)
    scrim_bounds = (0.0, 0.0, sw, sh)
    drawer_layer = int(options.get("zIndex", LAYERS["drawer"]))
    comp_h = float(options.get("companionBarHeight", 0.0) or 0.0)
    comp_bar = None
    if comp_h > 0.0:
        comp_kwargs = {"position": pr.Position.absolute, "bottom": 0.0, "height": comp_h, "zIndex": 3}
        if not keep_mounted:
            comp_kwargs["opacity"] = max(0.0, min(1.0, float(scrim_p)))
        if anchor == "left":
            comp_kwargs["left"] = drawer_w
            comp_kwargs["right"] = 0.0
        else:
            comp_kwargs["left"] = 0.0
            comp_kwargs["right"] = drawer_w
        comp_bar = pr.Image(ref=comp_ref, color=palette_color("border_dark"), style=pr.Style(**comp_kwargs))
    scrim_col = palette_color("black", 0.70) if keep_mounted else palette_color("black", 0.70 * max(0.0, min(1.0, float(scrim_p))))
    tree_kwargs = {
        "style": pr.Style(position=pr.Position.absolute, left=0, top=0, width="100%", height="100%", zIndex=drawer_layer, visible=bool(mounted)),
        "children": [
            pr.Image(
                key="drawer_scrim_anim",
                ref=scrim_ref,
                color=scrim_col,
                style=pr.Style(position=pr.Position.absolute, left=0, top=0, right=0, bottom=0, zIndex=1),
            ),
            OreTouchShield(bounds=scrim_bounds, onPress=close_cb if (is_open and bool(options.get("closeOnScrim", True))) else None, zIndex=2),
            comp_bar,
            drawer_box,
        ],
    }
    if keep_mounted:
        tree_kwargs["_oreStaticShell"] = True
    tree = pr.Panel(**tree_kwargs)
    if options.get("inline", True) and not options.get("usePortal", False):
        return tree
    return OrePortal(portalId=pid_ref.current, layer=drawer_layer, children=tree)


def _use_auto_dismiss_timer(active, item_key, duration_ms, on_expire):
    """Main-thread deterministic auto-dismiss timer (`use_animation_frame` + `time.time()`)."""
    dur_s = max(0.0, float(duration_ms or 0.0) / 1000.0)
    should_run = bool(active) and dur_s > 0.0 and callable(on_expire)
    st_ref = pr.use_ref(None)
    if st_ref.current is None:
        st_ref.current = {"key": None, "start": 0.0, "fired": False, "cb": on_expire}
    st = st_ref.current
    st["cb"] = on_expire
    if should_run:
        if st["key"] != item_key:
            st["key"] = item_key
            st["start"] = time.time()
            st["fired"] = False
    else:
        st["key"] = None
        st["fired"] = False

    def _on_tick(now):
        if not should_run or st["fired"]:
            return
        if (float(now) - st["start"]) >= dur_s:
            st["fired"] = True
            cb = st["cb"]
            if callable(cb):
                cb()

    fn = getattr(pr, "use_animation_frame", None)
    if fn is None:
        fn = getattr(getattr(pr, "hooks", None), "use_animation_frame", None)
    if callable(fn):
        fn(_on_tick, active=(should_run and not st["fired"]))


@pr.Component
def OreTooltip(text="", visible=True, style=None, **options):
    """Dark Bedrock Ore UI tooltip bubble (`layer=520`) with 200ms zero-relayout pop-in."""
    tip_ref = pr.use_ref(None)

    def _apply_tip_frame(p):
        ctrl = tip_ref.current
        if ctrl is not None and hasattr(ctrl, "SetAlpha"):
            ctrl.SetAlpha(max(0.0, min(1.0, float(p))))
            mark_native_dirty()

    pop_p, _is_anim = use_mount_transition(
        TOOLTIP_POP_MS,
        easing=EASE_OUT,
        enabled=bool(visible) and bool(options.get("animate", True)),
        on_frame=_apply_tip_frame,
    )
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
            opacity=max(0.0, min(1.0, float(pop_p))),
            zIndex=int(options.get("zIndex", LAYERS["tooltip"])),
        ),
        style,
    )
    return pr.Panel(
        key="tooltip_anim_wrap",
        ref=tip_ref,
        style=pr.Style(opacity=max(0.0, min(1.0, float(pop_p))), zIndex=int(options.get("zIndex", LAYERS["tooltip"]))),
        children=NineSlicePanel(textureId="hbui/tooltip", style=box_style, children=body_items),
    )


_BaseImagePrimitive = pr.primitives.ImagePrimitive
_BasePanelPrimitive = pr.primitives.PanelPrimitive


class _OrePropAlphaPanelBase(_BasePanelPrimitive):
    """`propagate_alpha: true` panel cloning `/root/ore_prop_alpha_panel_tmpl`."""

    template_path = "/root/ore_prop_alpha_panel_tmpl"


_OrePropAlphaPanelPrimitive = type("PanelPrimitive", (_OrePropAlphaPanelBase,), {})
_NativePropAlphaPanel = _OrePropAlphaPanelPrimitive()


class _OreToastGreyBorderBase(_BaseImagePrimitive):
    """Vanilla Mojang `textures/ui/greyBorder` 9-slice (`nineslice_size: 4`, `base_size: [16, 16]`)."""

    template_path = "/root/ore_toast_grey_border_tmpl"

    def apply_props(self, host, fiber, control, prev_props, next_props):
        if control is None:
            return
        if next_props.get("src") is None:
            return
        _BaseImagePrimitive.apply_props(self, host, fiber, control, prev_props, next_props)


_OreToastGreyBorderPrimitive = type("ImagePrimitive", (_OreToastGreyBorderBase,), {})
_NativeToastGreyBorder = _OreToastGreyBorderPrimitive()


class _OreSnackbarBoxBase(_BaseImagePrimitive):
    """Zero-relayout native-sized fill/shadow box for persistent `OreSnackbar` shell."""

    def props_affect_layout(self, prev_props, next_props, style):
        return False

    def _apply_bar_rect(self, control, rect):
        if control is None or rect is None:
            return
        bx, by, bw, bh = rect
        control.SetPosition((float(bx), float(by)))
        pr.native.set_size(control, (max(0.0, float(bw)), max(0.0, float(bh))))

    def apply_props(self, host, fiber, control, prev_props, next_props):
        _BaseImagePrimitive.apply_props(self, host, fiber, control, prev_props, next_props)
        rect = next_props.get("barRect")
        if prev_props is None or prev_props.get("barRect") != rect:
            self._apply_bar_rect(control, rect)
            host._commit_native_dirty = True

    def apply_layout(self, host, node):
        rect = node.fiber.props.get("barRect") if node.fiber.props else None
        if rect is not None:
            ctrl = pr.native.get_control(host, node.fiber.native_path)
            self._apply_bar_rect(ctrl, rect)


_OreSnackbarBoxPrimitive = type("ImagePrimitive", (_OreSnackbarBoxBase,), {})
_NativeSnackbarBox = _OreSnackbarBoxPrimitive()


def _measure_snackbar_bar_width(message):
    if not message:
        return 0.0
    _pieces, widths = layout_text(
        message,
        _SNACKBAR_FONT_SIZE,
        width=None,
        spacing=0.0,
        font_family=OreFont.body,
        bold=False,
        gui_scale=get_gui_scale(),
        single_line=True,
        ellipsis=False,
    )
    text_w = math.ceil(max(widths)) if widths else 0.0
    return text_w + _SNACKBAR_PAD_LEFT + _SNACKBAR_PAD_RIGHT


def _set_snackbar_text_alpha(text_ctrl, alpha):
    if text_ctrl is None:
        return
    a = float(alpha)
    if hasattr(text_ctrl, "SetAlpha"):
        text_ctrl.SetAlpha(a)
    if not hasattr(text_ctrl, "GetChildByPath"):
        return
    for prefix in ("pxg", "smg"):
        idx = 0
        while True:
            child = text_ctrl.GetChildByPath("/%s%d" % (prefix, idx))
            if child is None:
                break
            if hasattr(child, "SetAlpha"):
                child.SetAlpha(a)
            idx += 1


def _build_inline_snackbar(eff_msg, style):
    sh_col = palette_color("black", _SNACKBAR_SHADOW_ALPHA)
    return pr.Panel(
        style=merge_style(pr.Style(minHeight=12.0, height=12.0, flexShrink=0), style),
        children=[
            pr.Image(
                color=sh_col,
                style=pr.Style(position=pr.Position.absolute, left=2.0, right=-2.0, bottom=-2.0, height=2.0, zIndex=1),
            ),
            pr.Image(
                color=sh_col,
                style=pr.Style(position=pr.Position.absolute, right=-2.0, top=2.0, width=2.0, height=10.0, zIndex=1),
            ),
            pr.Image(
                color=rgba_to_color(_SNACKBAR_BG_RGBA),
                style=pr.Style(position=pr.Position.absolute, left=0.0, top=0.0, right=0.0, bottom=0.0, zIndex=2),
            ),
            pr.Panel(
                style=pr.Style(
                    height=12.0, paddingLeft=_SNACKBAR_PAD_LEFT, paddingRight=_SNACKBAR_PAD_RIGHT, paddingTop=1.0,
                    alignItems=pr.AlignItems.center, justifyContent=pr.JustifyContent.center, zIndex=3,
                ),
                children=NativeOreText(
                    content=eff_msg,
                    color=palette_color("white"),
                    fontSize=_SNACKBAR_FONT_SIZE,
                    fontFamily=OreFont.body,
                    letterSpacing=0.0,
                    lineHeight=_SNACKBAR_LINE_HEIGHT,
                    shadow=False,
                    textAlign=pr.TextAlignment.center,
                    singleLine=True,
                ),
            ),
        ],
    )


def _build_floating_snackbar(eff_msg, mounted, sw, refs, cfg):
    bar_w = _measure_snackbar_bar_width(eff_msg) if (mounted and eff_msg) else 0.0
    bar_x = (sw - bar_w) * 0.5 - 2.0
    return pr.Panel(
        key="snackbar_anim_wrap",
        ref=refs["wrap"],
        style=pr.Style(
            position=pr.Position.absolute,
            left=0.0, right=0.0, bottom=cfg["target_bottom"], height=12.0,
            zIndex=cfg["z_index"],
        ),
        children=[
            _NativeSnackbarBox(
                key="sb_shadow", ref=refs["shadow"], color=palette_color("black", 1.0),
                barRect=(bar_x + 2.0, 12.0, bar_w, 2.0),
                style=pr.Style(position=pr.Position.absolute, left=0.0, top=12.0, width=0.0, height=2.0, zIndex=1),
            ),
            _NativeSnackbarBox(
                key="sb_right_shadow", ref=refs["right_shadow"], color=palette_color("black", 1.0),
                barRect=(bar_x + bar_w, 2.0, 2.0, 10.0),
                style=pr.Style(position=pr.Position.absolute, left=0.0, top=2.0, width=0.0, height=10.0, zIndex=1),
            ),
            _NativeSnackbarBox(
                key="sb_bg", ref=refs["bg"],
                color=rgba_to_color(_SNACKBAR_BG_RGBA),
                barRect=(bar_x, 0.0, bar_w, 12.0),
                style=pr.Style(position=pr.Position.absolute, left=0.0, top=0.0, width=0.0, height=12.0, zIndex=2),
            ),
            _NativePropAlphaPanel(
                key="sb_text_wrap",
                ref=refs["text_wrap"],
                style=pr.Style(
                    position=pr.Position.absolute, left=0.0, right=3.0, top=0.0, height=12.0,
                    paddingTop=1.0, alignItems=pr.AlignItems.center, justifyContent=pr.JustifyContent.center, zIndex=3,
                ),
                children=NativeOreText(
                    key="sb_text",
                    ref=refs["text"],
                    content=eff_msg,
                    color=palette_color("white"),
                    fontSize=_SNACKBAR_FONT_SIZE,
                    fontFamily=OreFont.body,
                    letterSpacing=0.0,
                    lineHeight=_SNACKBAR_LINE_HEIGHT,
                    shadow=False,
                    textAlign=pr.TextAlignment.center,
                    singleLine=True,
                    fixedLayout=True,
                    style=pr.Style(width="100%", height=_SNACKBAR_LINE_HEIGHT),
                ),
            ),
        ],
    )


def _use_notification_sound(active, item_key, sound_name):
    played_ref = pr.use_ref(None)

    def _play():
        if active and sound_name and played_ref.current != item_key:
            played_ref.current = item_key
            play_sound(sound_name)

    pr.use_effect(_play, (active, item_key, sound_name))


def _use_dismiss_notify(state_tuple, on_dismiss):
    mounted, want_open, dismissed_key, item_key = state_tuple
    notified_ref = pr.use_ref(None)

    def _notify():
        if (not mounted) and (not want_open) and dismissed_key == item_key and notified_ref.current != item_key:
            notified_ref.current = item_key
            if callable(on_dismiss):
                on_dismiss()

    pr.use_effect(_notify, (mounted, want_open, dismissed_key, item_key))


def _apply_snackbar_visual_frame(refs, geom, want_open_ref, p):
    ctrl = refs["wrap"].current
    if ctrl is None:
        return
    prog = max(0.0, min(1.0, float(p)))
    rest_y, enter_start_y, exit_end_y = geom
    from_y = enter_start_y if want_open_ref.current else exit_end_y
    if hasattr(ctrl, "SetPosition"):
        ctrl.SetPosition((0.0, from_y + (rest_y - from_y) * prog))
    if hasattr(ctrl, "SetAlpha"):
        ctrl.SetAlpha(prog)
    bg_ctrl = refs["bg"].current
    if bg_ctrl is not None and hasattr(bg_ctrl, "SetAlpha"):
        bg_ctrl.SetAlpha(prog)
    sh_alpha = _SNACKBAR_SHADOW_ALPHA * prog
    for sh_key in ("shadow", "right_shadow"):
        sh_ctrl = refs[sh_key].current
        if sh_ctrl is not None and hasattr(sh_ctrl, "SetAlpha"):
            sh_ctrl.SetAlpha(sh_alpha)
    _set_snackbar_text_alpha(refs["text"].current, prog)
    mark_native_dirty()


@pr.Component
def OreSnackbar(message="", visible=True, style=None, **options):
    """Mojang Bedrock `toast_screen.json#snackbar` (`200ms`/`150ms` linear, `0.45` L-shadow)."""
    duration_ms = options.get("durationMs", DEFAULT_SNACKBAR_DURATION_MS)
    is_inline = bool(options.get("inline", False))
    target_bottom = float(options.get("offset", 15.0))
    refs = {
        "wrap": pr.use_ref(None),
        "bg": pr.use_ref(None),
        "shadow": pr.use_ref(None),
        "right_shadow": pr.use_ref(None),
        "text_wrap": pr.use_ref(None),
        "text": pr.use_ref(None),
    }
    sw, sh = get_screen_size()
    rest_y = sh - 12.0 - target_bottom
    geom = (rest_y, sh - 1.0, rest_y + 8.0)

    item_key = (options.get("itemId", None), message)
    dismissed_key, set_dismissed_key = pr.use_state(None)
    want_open = bool(visible) and bool(message) and (dismissed_key != item_key)
    want_open_ref = pr.use_ref(want_open)
    want_open_ref.current = want_open
    cached_msg_ref = pr.use_ref(message)
    if want_open and message:
        cached_msg_ref.current = message

    _use_auto_dismiss_timer(
        want_open and (not is_inline) and float(duration_ms or 0.0) > 0.0,
        item_key,
        (SNACKBAR_IN_MS if are_animations_enabled() else 0.0) + float(duration_ms or 0.0),
        partial(set_dismissed_key, item_key),
    )
    _use_notification_sound(want_open and (not is_inline), item_key, options.get("sound", "random.toast"))

    def _on_sb_frame(p, _p2):
        _apply_snackbar_visual_frame(refs, geom, want_open_ref, p)

    mounted, enter_p, _p2, _is_anim = use_presence_transition(
        want_open, SNACKBAR_IN_MS, SNACKBAR_OUT_MS,
        enter_easing=LINEAR, exit_easing=LINEAR,
        enabled=(not is_inline), on_frame=_on_sb_frame, initial_from_zero=True,
    )
    _use_dismiss_notify((mounted, want_open, dismissed_key, item_key), options.get("onDismiss", None))

    eff_msg = (message if want_open else cached_msg_ref.current) if mounted else ""

    def _sync_sb_native():
        if not is_inline:
            wctrl = refs["wrap"].current
            shown = bool(mounted and eff_msg)
            if wctrl is not None and hasattr(wctrl, "SetVisible"):
                wctrl.SetVisible(shown, False)
            if shown:
                _apply_snackbar_visual_frame(refs, geom, want_open_ref, enter_p)
            else:
                mark_native_dirty()
        return None

    pr.use_effect(_sync_sb_native, (is_inline, mounted, want_open, item_key, eff_msg, sh))

    if is_inline:
        return _build_inline_snackbar(eff_msg, style) if (mounted and eff_msg) else None
    return _build_floating_snackbar(
        eff_msg, mounted, sw, refs,
        {"target_bottom": target_bottom, "z_index": int(options.get("zIndex", LAYERS["toast"]))},
    )


@pr.Component
def OreSnackbarHost(item=None, onDismiss=None, style=None):
    """FIFO snackbar overlay renderer (uses explicit `item` or global `use_snackbar_queue()`)."""
    q_item, q_dismiss = use_snackbar_queue()
    eff_item = item if item is not None else q_item
    if eff_item is None:
        return OreSnackbar(message="", visible=False, style=style)
    cb = (partial(onDismiss, eff_item["id"]) if callable(onDismiss) else partial(q_dismiss, eff_item["id"]))
    return OreSnackbar(
        message=eff_item.get("message", ""),
        visible=True,
        itemId=eff_item.get("id"),
        durationMs=eff_item.get("duration_ms", DEFAULT_SNACKBAR_DURATION_MS),
        sound=eff_item.get("sound", "random.toast"),
        onDismiss=cb,
        style=style,
    )


def _build_toast_subtitle_row(eff_msg, is_achievement):
    sub_items = []
    if is_achievement:
        sub_items.append(
            pr.Panel(
                style=pr.Style(
                    width=9.0, height=7.0, flexShrink=0,
                    alignItems=pr.AlignItems.flex_start, justifyContent=pr.JustifyContent.center,
                ),
                children=pr.Image(
                    src="textures/ui/gamerscore",
                    style=pr.Style(width=7.0, height=7.0),
                ),
            )
        )
    if eff_msg:
        sub_items.append(
            OreText(
                content=eff_msg,
                variant="body",
                color=rgba_to_color(_TOAST_SUBTITLE_RGBA),
                singleLine=True,
                ellipsis=True,
                style=pr.Style(flexGrow=1, flexShrink=1),
            )
        )
    if not sub_items:
        return None
    if len(sub_items) == 1:
        return sub_items[0]
    return pr.Panel(
        style=pr.Style(
            width="100%", flexDirection=pr.FlexDirection.row,
            alignItems=pr.AlignItems.center,
        ),
        children=sub_items,
    )


def _build_toast_row_items(eff_title, eff_msg, options):
    icon_name = options.get("icon", None)
    icon_col = coerce_color(options.get("iconColor", None))
    on_click = options.get("onClick", None)
    button_text = options.get("buttonText", None)

    copy_items = []
    if eff_title:
        copy_items.append(
            OreText(content=eff_title, variant="row_title", color=palette_color("white"), singleLine=True, ellipsis=True)
        )
    sub_row = _build_toast_subtitle_row(eff_msg, bool(options.get("isAchievement", False)))
    if sub_row is not None:
        copy_items.append(sub_row)

    row_items = []
    if icon_name:
        row_items.append(OreIcon(name=icon_name, size=13.0, color=icon_col))
        row_items.append(pr.Panel(style=pr.Style(width=2.0, height=1.0, flexShrink=0)))
    row_items.append(
        pr.Panel(
            style=pr.Style(
                flexGrow=1, flexShrink=1, flexDirection=pr.FlexDirection.column,
                justifyContent=pr.JustifyContent.center, gap=1.0,
            ),
            children=copy_items,
        )
    )
    if button_text:
        row_items.append(
            OreButton(
                label=button_text,
                role="secondary",
                onClick=options.get("onButtonClick", on_click),
                style=pr.Style(width=40.0, height=16.0, marginRight=7.0, flexShrink=0, zIndex=4),
            )
        )
    return row_items


def _build_toast_card(eff_title, eff_msg, card_w, style, options):
    on_click = options.get("onClick", None)
    block_input = bool(options.get("blockInput", True)) or callable(on_click)
    layers = [
        _NativeToastGreyBorder(
            key="toast_grey_border",
            style=pr.Style(position=pr.Position.absolute, left=0.0, top=0.0, right=0.0, bottom=0.0, zIndex=1),
        ),
    ]
    if block_input:
        layers.append(
            NativeOrePressable(
                key="toast_hit_panel",
                skins=_TRANSPARENT_SHIELD_SKINS,
                pressOffset=0.0,
                sound=None,
                onClick=on_click,
                style=pr.Style(position=pr.Position.absolute, left=0.0, top=0.0, right=0.0, bottom=0.0, zIndex=2),
            )
        )
    layers.append(
        pr.Panel(
            key="toast_popup_content",
            style=pr.Style(
                position=pr.Position.absolute, left=0.0, top=0.0, right=0.0, bottom=0.0,
                paddingLeft=6.0, paddingRight=6.0,
                flexDirection=pr.FlexDirection.row, alignItems=pr.AlignItems.center, zIndex=3,
            ),
            children=_build_toast_row_items(eff_title, eff_msg, options),
        )
    )
    return pr.Panel(
        style=merge_style(pr.Style(width=card_w, height=32.0, flexShrink=0), style),
        children=layers,
    )


def _resolve_toast_target_offset(options):
    explicit_off = options.get("offset", None)
    if explicit_off is not None:
        return float(explicit_off)
    pocket_in_game = bool(options.get("pocketInGame", False)) or (
        bool(options.get("inGame", False)) and is_touch_mode()
    )
    return 12.0 if pocket_in_game else 0.0


def _apply_toast_position(wrap_ref, geom, p):
    ctrl = wrap_ref.current
    if ctrl is None or not hasattr(ctrl, "SetPosition"):
        return
    start_off, target_off, is_bottom, sh = geom
    cur_off = start_off + (target_off - start_off) * max(0.0, min(1.0, float(p)))
    if is_bottom:
        h = float(ctrl.GetSize()[1]) if hasattr(ctrl, "GetSize") and ctrl.GetSize() else 32.0
        ctrl.SetPosition((0.0, sh - h - cur_off))
    else:
        ctrl.SetPosition((0.0, cur_off))
    mark_native_dirty()


@pr.Component
def OreToast(message="", visible=True, role="informative", style=None, **options):
    """Top-center Bedrock system notification `popup` (`greyBorder`, `500ms`/`400ms` linear)."""
    _ = role
    is_inline = bool(options.get("inline", False))
    is_bottom = options.get("position", "top") == "bottom"
    sw, sh = get_screen_size()
    target_off = _resolve_toast_target_offset(options)
    start_off = -32.0
    geom = (start_off, target_off, is_bottom, sh)
    duration_ms = float(options.get("durationMs", DEFAULT_TOAST_DURATION_MS))
    auto_dismiss = bool(options.get("autoDismiss", duration_ms > 0.0))
    item_key = (options.get("itemId", None), options.get("title", None), message)
    wrap_ref = pr.use_ref(None)

    dismissed_key, set_dismissed_key = pr.use_state(None)
    want_open = bool(visible) and (dismissed_key != item_key)
    cached_copy_ref = pr.use_ref((options.get("title", None), message))
    if want_open:
        cached_copy_ref.current = (options.get("title", None), message)

    _use_auto_dismiss_timer(
        want_open and (not is_inline) and auto_dismiss and duration_ms > 0.0,
        item_key,
        (TOAST_IN_MS if are_animations_enabled() else 0.0) + duration_ms,
        partial(set_dismissed_key, item_key),
    )
    _use_notification_sound(want_open and (not is_inline), item_key, options.get("sound", "random.toast"))

    def _on_toast_frame(p, _p2):
        _apply_toast_position(wrap_ref, geom, p)

    mounted, enter_p, _p2, _is_anim = use_presence_transition(
        want_open, TOAST_IN_MS, TOAST_OUT_MS,
        enter_easing=LINEAR, exit_easing=LINEAR,
        enabled=(not is_inline), on_frame=_on_toast_frame, initial_from_zero=True,
    )
    _use_dismiss_notify(
        (mounted, want_open, dismissed_key, item_key),
        options.get("onDismiss", options.get("onClose", None)),
    )

    if not mounted:
        return None
    eff_title, eff_msg = (options.get("title", None), message) if want_open else cached_copy_ref.current
    card = _build_toast_card(eff_title, eff_msg, max(140.0, sw - 50.0), style, options)
    if is_inline:
        return card

    cur_off = start_off + (target_off - start_off) * max(0.0, min(1.0, float(enter_p)))
    anchor_kwargs = {
        "position": pr.Position.absolute, "left": 0.0, "right": 0.0,
        "alignItems": pr.AlignItems.center, "zIndex": int(options.get("zIndex", LAYERS["toast"])),
    }
    anchor_kwargs["bottom" if is_bottom else "top"] = cur_off
    return pr.Panel(key="toast_anim_wrap", ref=wrap_ref, style=pr.Style(**anchor_kwargs), children=card)


@pr.Component
def OreToastHost(item=None, onDismiss=None, style=None, **options):
    """FIFO top system toast renderer subscribing to `use_toast_queue()`."""
    q_item, q_dismiss = use_toast_queue()
    eff_item = item if item is not None else q_item
    if eff_item is None:
        return OreToast(message="", visible=False, style=style)
    cb = (partial(onDismiss, eff_item["id"]) if callable(onDismiss) else partial(q_dismiss, eff_item["id"]))
    toast_kwargs = {
        "title": eff_item.get("title", ""),
        "message": eff_item.get("subtitle", ""),
        "icon": eff_item.get("icon", None),
        "role": eff_item.get("role", "informative"),
        "sound": eff_item.get("sound", "random.toast"),
        "visible": True,
        "itemId": eff_item.get("id"),
        "durationMs": eff_item.get("duration_ms", DEFAULT_TOAST_DURATION_MS),
        "onDismiss": cb,
        "style": style,
    }
    for key in ("isAchievement", "buttonText", "onButtonClick", "onClick", "blockInput", "pocketInGame", "inGame"):
        if key in eff_item:
            toast_kwargs[key] = eff_item[key]
        elif key in options:
            toast_kwargs[key] = options[key]
    return OreToast(**toast_kwargs)
