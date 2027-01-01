# -*- coding: utf-8 -*-
# pylint: disable=unexpected-keyword-arg,E1123
"""Ore UI v2 Lists, Social, Shared-Border WorldCard, ResourcePackRow & MarketplaceTile (Python 2.7).

Implements Sections 3.2, 3.6.2, 3.7.2 of `docs/STEP7_EXECUTION_PLAN.md`:
  - `WorldCard`: clipped 16:9 thumbnail (`OreAssetImage` supporting `id://world-1..4`),
    crisp mode/LAN tags (`创造`, `生存`, `局域网世界`, `好友的世界`), and shared-border bottom
    row (`NativeOreJoinedRow` pairing the `btn_neutral` title/subtitle box with a flush
    square `btn_neutral` edit-pencil button sharing a single `1px` `#1e1e1f` border!).
  - `SemanticListItem`, `ResourcePackRow`, `FriendRow`: zero group-opacity bleed, shared
    `1px` borders, `OreEllipsisText` truncation, and `NativeOrePressable` 3-state skins.
"""

from functools import partial

from ..core._button import NativeOrePressable
from ..core._clip import NativeOreClipPanel
from ..core._joined import NativeOreJoinedRow
from ..core._scroll import (
    lock_touch_scroll_for_control,
    pin_touch_scroll_lock,
    unlock_touch_scroll_lock,
)
from ..core._motion import (
    ACCORDION_COLLAPSE_MS,
    ACCORDION_EXPAND_MS,
    ACCORDION_SPRING,
    LINEAR,
    use_presence_transition,
)
from ..core._protocol_visuals import OreAssetImage, is_protocol_uri
from ..core._skins import skin_image
from ..core.metrics import snap_physical_px
from ..core.pyreact_bridge import get_pyreact
from ..core.theme import has_texture, palette_color, rgba_to_color
from ..tokens.spacing import LAYOUT
from ._utils import coerce_color, merge_style, normalize_children_list, to_text_str
from .button import LinkButton, OreButton, SquareIconButton
from .feedback import OreBadge, OreTag
from .media import BevelBox, NineSlicePanel, OreGradient, OreIcon, OreImage
from .typography import OreCaption, OreEllipsisText, OreHeading, OreText

pr = get_pyreact()

__all__ = [
    "SemanticListItem",
    "PlayerAvatar",
    "WorldCard",
    "HeroMediaCard",
    "EmptyStateMessage",
    "ResourcePackRow",
    "OreDragAndDrop",
    "FriendRow",
    "MarketplaceTile",
]

_AVATAR_FALLBACKS = {
    "steve": "hbui/steve-thumb",
    "alex": "hbui/alex-thumb",
    "ari": "hbui/ari-thumb",
    "efe": "hbui/efe-thumb",
    "kai": "hbui/kai-thumb",
    "makena": "hbui/makena-thumb",
    "noor": "hbui/noor-thumb",
    "sunny": "hbui/sunny-thumb",
    "zuri": "hbui/zuri-thumb",
}

_AVATAR_SIZES = {"small": 14.0, "medium": 20.0, "large": 28.0, "jumbo": 48.0}

_STATUS_DOT_COLORS = {
    "online": (0.4235, 0.7647, 0.2863, 1.0),
    "in_game": (0.3294, 0.6902, 1.0, 1.0),
    "away": (1.0, 0.9098, 0.4000, 1.0),
    "offline": (0.5490, 0.5529, 0.5647, 1.0),
}

_DEFAULT_WORLD_THUMB = "hbui/world-preview-default-fancy"
_DEFAULT_HERO_IMAGE = "hbui/realms-plus-banner-image"
_DEFAULT_EMPTY_ART = "hbui/no-content-art"
_DEFAULT_PACK_ICON = "hbui/minecraft-texture-pack"
_DEFAULT_MARKET_COVER = "hbui/realms_default_image"
_MINECOIN_GOLD = (1.0, 0.9098, 0.4000, 1.0)


def _resolve_verified_tex(texture_id, fallback_id):
    if texture_id and has_texture(texture_id):
        return texture_id
    return fallback_id


def _join_meta(parts):
    clean = [to_text_str(p).strip() for p in parts if to_text_str(p).strip()]
    return " · ".join(clean)


def _render_media_box(media_spec, box_size, grayscale=False):
    src, texture_id, fallback_tid = media_spec
    width, height = box_size
    if src and is_protocol_uri(src):
        return OreAssetImage(src=src, width=width, height=height, fit="cover", smooth=True)
    tid = None if src else _resolve_verified_tex(texture_id, fallback_tid)
    if (not grayscale) and (src or tid):
        return OreAssetImage(src=src or tid, width=width, height=height, fit="cover", smooth=True)
    return OreImage(
        src=src,
        textureId=tid,
        grayscale=grayscale,
        style=pr.Style(width=width, height=height),
    )


# =============================================================================
# 1. SemanticListItem
# =============================================================================

def _build_list_leading(options, disabled):
    leading = options.get("leading", None)
    if leading is not None:
        return leading
    thumb_id = options.get("thumbnail", None) or options.get("textureId", None)
    thumb_src = options.get("src", None)
    if thumb_src or thumb_id:
        sz = float(options.get("thumbnailSize", 20.0))
        return NativeOreClipPanel(
            style=pr.Style(width=sz, height=sz, flexShrink=0),
            children=_render_media_box((thumb_src, thumb_id, _DEFAULT_PACK_ICON), (sz, sz), grayscale=disabled),
        )
    icon_name = options.get("icon", None)
    if icon_name:
        icon_col = coerce_color(options.get("iconColor", None)) or palette_color("secondary_grey" if disabled else "white")
        return OreIcon(name=icon_name, size=float(options.get("iconSize", LAYOUT["icon_md"])), color=icon_col)
    return None


def _build_list_trailing(options, disabled):
    items = []
    if options.get("metaRight", None):
        items.append(OreCaption(content=options["metaRight"], singleLine=True))
    if options.get("tag", None):
        items.append(OreTag(text=options["tag"], role=options.get("tagRole", "neutral")))
    badge_val = options.get("badge", None)
    if badge_val is not None:
        if isinstance(badge_val, (int, long)) and not isinstance(badge_val, bool):
            items.append(OreBadge(count=badge_val, role=options.get("badgeRole", "primary")))
        elif isinstance(badge_val, basestring):
            items.append(OreBadge(text=badge_val, role=options.get("badgeRole", "primary")))
        else:
            items.append(badge_val)
    if options.get("trailing", None) is not None:
        items.extend(normalize_children_list(options["trailing"]))
    if options.get("showChevron", False) or options.get("chevron", False):
        items.append(
            OreIcon(
                name="chevronRightIconSmall",
                size=8.0,
                small=True,
                color=palette_color("secondary_grey" if disabled else "white"),
            )
        )
    return items


def _build_list_row_children(title, subtitle, options, disabled):
    text_col = palette_color("secondary_grey" if disabled else "white")
    body_items = []
    if title is not None and title != "":
        body_items.append(OreEllipsisText(content=title, variant="row_title", color=text_col))
    if subtitle:
        body_items.append(OreCaption(content=subtitle, ellipsis=bool(options.get("singleLineSubtitle", True))))
    if options.get("meta", None):
        body_items.append(OreCaption(content=options["meta"], ellipsis=True))
    body_items.extend(normalize_children_list(options.get("children", None)))

    row_items = []
    lead = _build_list_leading(options, disabled)
    if lead is not None:
        row_items.append(lead)
    row_items.append(
        pr.Panel(style=pr.Style(flexGrow=1, flexShrink=1, flexDirection=pr.FlexDirection.column, justifyContent=pr.JustifyContent.center, gap=1.0), children=body_items)
    )
    trail = _build_list_trailing(options, disabled)
    if trail:
        row_items.append(pr.Panel(style=pr.Style(flexDirection=pr.FlexDirection.row, alignItems=pr.AlignItems.center, flexShrink=0, gap=4.0), children=trail))
    return row_items


@pr.Component
def SemanticListItem(title="", subtitle=None, onClick=None, style=None, **options):
    """Bedrock 1.26.71 list row with `OreEllipsisText`, trailing badges & `NativeOrePressable`."""
    disabled = bool(options.get("disabled", False))
    selected = bool(options.get("selected", False))
    compact = bool(options.get("compact", False)) or bool(options.get("small", False))
    min_h = 34.0 if options.get("tall") else (22.0 if compact else 28.0)

    inner_panel = pr.Panel(
        style=pr.Style(
            width="100%", minHeight=min_h, paddingHorizontal=8.0, paddingVertical=4.0,
            paddingBottom=4.0 if selected or onClick is None else 6.0,
            flexDirection=pr.FlexDirection.row, alignItems=pr.AlignItems.center,
            justifyContent=pr.JustifyContent.space_between, gap=6.0,
        ),
        children=_build_list_row_children(title, subtitle, options, disabled),
    )
    outer_style = merge_style(pr.Style(width="100%", minHeight=min_h, flexShrink=0), style)
    if onClick is None:
        return NineSlicePanel(textureId="btn_primary_default" if selected else "panel_elevated_dark", style=outer_style, children=inner_panel)
    return NativeOrePressable(
        skinPrefix="btn_primary" if selected else "btn_neutral",
        disabled=disabled, visualState=options.get("visualState", None),
        pressOffset=0.0 if selected else 2.0, sound="random.click",
        onClick=onClick, style=outer_style, children=inner_panel,
    )


# =============================================================================
# 2. PlayerAvatar
# =============================================================================

@pr.Component
def PlayerAvatar(textureId=None, size=None, status=None, style=None, **options):
    """Square Minecraft player portrait tile supporting `profile-img://` & status dot."""
    variant = options.get("variant", "medium")
    box_size = float(int(round(float(size) if size is not None else _AVATAR_SIZES.get(variant, 20.0))))
    explicit_src = options.get("src", None)
    fallback_key = to_text_str(options.get("fallback", "steve")).lower()
    fallback_tid = _AVATAR_FALLBACKS.get(fallback_key, _AVATAR_FALLBACKS["steve"])
    grayscale = bool(options.get("grayscale", False)) or (options.get("grayscaleOffline", False) and status == "offline")

    inner_sz = max(2.0, box_size - 2.0)
    layers = [
        pr.Image(
            color=coerce_color(options.get("borderColor", None), palette_color("border_dark")),
            style=pr.Style(position=pr.Position.absolute, left=0, top=0, right=0, bottom=0, zIndex=1),
        ),
        pr.Panel(
            style=pr.Style(position=pr.Position.absolute, left=1.0, top=1.0, width=inner_sz, height=inner_sz, zIndex=2),
            children=_render_media_box((explicit_src, textureId, fallback_tid), (inner_sz, inner_sz), grayscale=grayscale),
        ),
    ]

    show_dot = bool(options.get("showStatusDot", status is not None))
    if status == "offline" and options.get("hideOfflineStatus", False):
        show_dot = False
    if show_dot and status in _STATUS_DOT_COLORS:
        dot_sz = float(max(4, min(6, int(round(box_size * 0.25)))))
        layers.append(
            pr.Panel(
                style=pr.Style(
                    position=pr.Position.absolute,
                    right=0.0, bottom=0.0, width=dot_sz + 2.0, height=dot_sz + 2.0,
                    padding=1.0, zIndex=3,
                ),
                children=[
                    pr.Image(
                        color=palette_color("border_dark"),
                        style=pr.Style(position=pr.Position.absolute, left=0, top=0, right=0, bottom=0, zIndex=1),
                    ),
                    pr.Image(
                        color=rgba_to_color(_STATUS_DOT_COLORS[status]),
                        style=pr.Style(width=dot_sz, height=dot_sz, zIndex=2),
                    ),
                ],
            )
        )
    return pr.Panel(
        style=merge_style(pr.Style(width=box_size, height=box_size, flexShrink=0), style),
        children=layers,
    )


# =============================================================================
# 3. WorldCard (verified against Official `/play/all` screenshot #5!)
# =============================================================================

def _build_world_thumb_frame(card_w, thumb_h, disabled, is_hardcore, options):
    inner_w = max(8.0, card_w - 2.0)
    raw_th = inner_w * 9.0 / 16.0
    thumb_layers = [
        _render_media_box(
            (options.get("src", None), options.get("textureId", None), _DEFAULT_WORLD_THUMB),
            (inner_w, raw_th),
            grayscale=disabled,
        ),
    ]
    if is_hardcore:
        dead = bool(options.get("playerHasDied", False))
        thumb_layers.append(
            OreImage(
                textureId="hbui/hardcore-heart-dead" if dead else "hbui/hardcore-heart",
                style=pr.Style(position=pr.Position.absolute, top=4.0, right=4.0, width=10.0, height=10.0, zIndex=3),
            )
        )
    if options.get("statusBadge", None):
        thumb_layers.append(
            pr.Panel(
                style=pr.Style(position=pr.Position.absolute, top=0.0, left=0.0, zIndex=3),
                children=[
                    pr.Image(color=palette_color("border_dark"), style=pr.Style(position=pr.Position.absolute, left=0, top=0, right=0, bottom=0, zIndex=1)),
                    pr.Panel(
                        style=pr.Style(marginBottom=1.0, marginRight=1.0, zIndex=2),
                        children=OreTag(text=options["statusBadge"], role=options.get("statusRole", "informativeTint"), compact=True),
                    ),
                ],
            )
        )
    gm = options.get("gameMode", None)
    if gm:
        gm_style = None
        raw_x = options.get("rawThumbLeft", None)
        if raw_x is not None:
            from .button import inline_label_width
            raw_tw = inline_label_width(gm, "button") + 4.0
            gm_w = max(8.0, snap_physical_px(float(raw_x) + raw_tw) - snap_physical_px(float(raw_x)))
            gm_style = pr.Style(width=gm_w)
        tag_items = [OreTag(text=gm, role="destructiveTint" if is_hardcore else "neutral80", compact=True, style=gm_style)]
        if options.get("isExperimental", False):
            tag_items.append(pr.Image(color=palette_color("border_dark"), style=pr.Style(width=1.0, height=10.0, flexShrink=0)))
            tag_items.append(OreTag(text="实验", role="noticeTint", compact=True))
        inset = 2.0 if is_hardcore else 0.0
        thumb_layers.append(
            pr.Panel(
                style=pr.Style(
                    position=pr.Position.absolute, bottom=inset, left=inset,
                    flexDirection=pr.FlexDirection.row, zIndex=3,
                ),
                children=[
                    pr.Image(color=palette_color("border_dark"), style=pr.Style(position=pr.Position.absolute, left=0, top=0, right=0, bottom=0, zIndex=1)),
                    pr.Panel(style=pr.Style(marginTop=1.0, marginRight=1.0, flexDirection=pr.FlexDirection.row, zIndex=2), children=tag_items),
                ],
            )
        )
    frame_children = [
        pr.Image(color=palette_color("border_dark"), style=pr.Style(position=pr.Position.absolute, left=0, top=0, right=0, bottom=0, zIndex=1)),
        NativeOreClipPanel(
            style=pr.Style(position=pr.Position.absolute, left=1.0, top=1.0, width=inner_w, height=thumb_h, zIndex=2),
            children=thumb_layers,
        ),
    ]
    if is_hardcore:
        frame_children.append(
            skin_image(
                "hardcore_world_border",
                style=pr.Style(position=pr.Position.absolute, left=0, top=0, width=card_w, height=thumb_h + 2.0, zIndex=4),
            )
        )
    return pr.Panel(
        style=pr.Style(width=card_w, height=thumb_h + 1.0, flexShrink=0),
        children=frame_children,
    )


@pr.Component
def WorldCard(title="", subtitle="", onClick=None, onEdit=None, style=None, **options):
    """Official Bedrock 1.26.71 `/play/all` WorldCard with 16:9 art, hardcore frame & pack_cell footer."""
    disabled = bool(options.get("disabled", False))
    card_w = float(options.get("width", 146.5))
    inner_w = max(8.0, card_w - 2.0)
    thumb_h = float(options.get("thumbnailHeight", snap_physical_px(inner_w * 9.0 / 16.0)))
    footer_inner_h = float(options.get("footerHeight", 32.0))
    meta_text = subtitle or _join_meta((options.get("lastPlayed", ""), options.get("sizeText", "")))
    thumb_frame = _build_world_thumb_frame(card_w, thumb_h, disabled, bool(options.get("isHardcore", False)), options)
    if onClick is not None and not disabled:
        thumb_frame = NativeOrePressable(
            key="wc_thumb",
            skins={"default": "transparent", "hover": "transparent", "pressed": "transparent", "disabled": "transparent"},
            pressOffset=0.0,
            sound="random.click",
            onClick=onClick,
            style=pr.Style(width=card_w, height=thumb_h + 1.0, flexShrink=0),
            children=thumb_frame,
        )

    dimmer = rgba_to_color((208.0 / 255.0, 209.0 / 255.0, 212.0 / 255.0, 1.0))
    primary_key = options.get("primaryTestId") or "wc_play"
    info_btn = NativeOrePressable(
        key=primary_key, skinPrefix="pack_cell", disabled=disabled, pressOffset=0.0, sound="random.click", onClick=onClick,
        style=pr.Style(flexGrow=1, flexShrink=1, flexBasis=0, height=footer_inner_h),
        children=pr.Panel(
            style=pr.Style(width="100%", height="100%", paddingHorizontal=4.0, flexDirection=pr.FlexDirection.column, justifyContent=pr.JustifyContent.center),
            children=[
                OreEllipsisText(content=title, variant="row_title", color=palette_color("white")),
                OreEllipsisText(content=meta_text, variant="row_title", color=dimmer) if meta_text else None,
            ],
        ),
    )
    bottom_items = [info_btn]
    if onEdit is not None:
        bottom_items.append(
            NativeOrePressable(
                key="wc_edit", skinPrefix="pack_cell", disabled=disabled, pressOffset=0.0, sound="random.click", onClick=onEdit,
                style=pr.Style(width=footer_inner_h, height=footer_inner_h, flexShrink=0),
                children=pr.Panel(
                    style=pr.Style(width="100%", height="100%", alignItems=pr.AlignItems.center, justifyContent=pr.JustifyContent.center),
                    children=OreIcon(name="Edit", size=12.0, color=palette_color("white")),
                ),
            )
        )
    footer_row = pr.Panel(
        style=pr.Style(width="100%", height=footer_inner_h + 2.0, flexShrink=0),
        children=[
            pr.Image(color=palette_color("border_dark"), style=pr.Style(position=pr.Position.absolute, left=0, top=0, right=0, bottom=0, zIndex=1)),
            pr.Panel(style=pr.Style(width="100%", height=footer_inner_h + 2.0, padding=1.0, flexDirection=pr.FlexDirection.row, zIndex=2), children=bottom_items),
        ],
    )
    outer_kwargs = {
        "style": merge_style(pr.Style(width=card_w, flexDirection=pr.FlexDirection.column, flexShrink=0), style),
        "children": [thumb_frame, footer_row],
    }
    if options.get("cardTestId"):
        outer_kwargs["key"] = options["cardTestId"]
    return pr.Panel(**outer_kwargs)


# =============================================================================
# 4. HeroMediaCard & EmptyStateMessage
# =============================================================================

@pr.Component
def HeroMediaCard(title="", description="", ctaLabel="", onCta=None, style=None, **options):
    """Featured promotional media card with baked `OreGradient` scrim, badge & CTA."""
    explicit_src = options.get("src", None)
    bg_tid = None if explicit_src else _resolve_verified_tex(options.get("textureId", None), _DEFAULT_HERO_IMAGE)
    h = float(options.get("height", 96.0))
    fill_abs = pr.Style(position=pr.Position.absolute, top=0.0, left=0.0, right=0.0, bottom=0.0)

    copy_items = []
    badge_text = options.get("badge", None) or options.get("subtitle", None)
    if badge_text:
        copy_items.append(OreTag(text=badge_text, role=options.get("badgeRole", "primary")))
    if title:
        copy_items.append(OreHeading(content=title, level=3, shadow=True))
    if description:
        copy_items.append(OreCaption(content=description))
    if ctaLabel:
        copy_items.append(OreButton(label=ctaLabel, role=options.get("ctaRole", "primary"), onClick=onCta))

    return NineSlicePanel(
        textureId="panel_elevated_dark",
        style=merge_style(pr.Style(width="100%", minHeight=h, flexShrink=0), style),
        children=NativeOreClipPanel(
            style=pr.Style(width="100%", minHeight=h - 2.0, justifyContent=pr.JustifyContent.flex_end),
            children=[
                OreImage(src=explicit_src, textureId=bg_tid, style=fill_abs.merge(pr.Style(zIndex=1))),
                OreGradient(gradientId=options.get("gradientId", "menus_fade_mask_60_79"), style=fill_abs.merge(pr.Style(zIndex=2))),
                pr.Panel(
                    style=pr.Style(width="100%", padding=8.0, flexDirection=pr.FlexDirection.column, alignItems=pr.AlignItems.flex_start, gap=3.0, zIndex=3),
                    children=copy_items,
                ),
            ],
        ),
    )


@pr.Component
def EmptyStateMessage(title="", description="", ctaLabel=None, onCta=None, style=None, **options):
    """Centered Ore UI empty-list state with artwork/icon, heading, copy & CTA."""
    items = []
    if not options.get("hideImage", False):
        if options.get("icon", None):
            items.append(OreIcon(name=options["icon"], size=24.0, color=palette_color("secondary_grey")))
        else:
            tid = _resolve_verified_tex(options.get("textureId", None), _DEFAULT_EMPTY_ART)
            items.append(OreImage(textureId=tid, style=pr.Style(width=96.0, height=36.0)))
    if title:
        items.append(OreHeading(content=title, level=4, align=pr.TextAlignment.center))
    if description:
        items.append(OreCaption(content=description, align=pr.TextAlignment.center))
    if ctaLabel:
        items.append(OreButton(label=ctaLabel, role=options.get("ctaRole", "primary"), onClick=onCta))

    return pr.Panel(
        style=merge_style(
            pr.Style(
                width="100%", padding=16.0, flexDirection=pr.FlexDirection.column,
                alignItems=pr.AlignItems.center, justifyContent=pr.JustifyContent.center, gap=4.0,
            ),
            style,
        ),
        children=items,
    )


# =============================================================================
# 5. ResourcePackRow, FriendRow & MarketplaceTile
# =============================================================================

def _drop_target(row_controls, args):
    if "TouchPosX" not in args or "TouchPosY" not in args:
        return None
    x, y = args["TouchPosX"], args["TouchPosY"]
    for item_id, control in row_controls.items():
        if control is None or not control.GetVisible():
            continue
        left, top = control.GetGlobalPosition()
        width, height = control.GetSize()
        if left <= x < left + width and top <= y < top + height:
            return item_id
    return None


def _bind_drop_row(controls, item_id, control):
    if control is None:
        controls.pop(item_id, None)
    else:
        controls[item_id] = control


def _drag_handle(index, on_drag):
    return NativeOrePressable(
        key="drag_handle",
        skinPrefix="pack_cell", sound="random.click", pressOffset=0.0, onDrag=on_drag,
        style=pr.Style(width=17.5, height=34.0, flexShrink=0),
        children=pr.Panel(
            style=pr.Style(width="100%", height="100%", flexDirection=pr.FlexDirection.row,
                           alignItems=pr.AlignItems.center, justifyContent=pr.JustifyContent.center, gap=2.0),
            children=[
                OreImage(textureId="hbui/draggable-icon", style=pr.Style(width=3.0, height=5.0)),
                OreText(content=str(index + 1), variant="body", singleLine=True),
            ],
        ),
    )


def _drop_indicator(source, target, ids, index):
    if not source or source[0] not in ids or target != ids[index] or source[0] == target:
        return None
    before = ids.index(source[0]) > index
    return pr.Image(
        color=palette_color("white"),
        style=pr.Style(position=pr.Position.absolute, left=0, right=0, height=1.0, zIndex=10,
                       top=0 if before else None, bottom=None if before else 0),
    )


def _release_drag_scroll_lock(lock_ref):
    lock_key = lock_ref.current
    if lock_key is not None:
        lock_ref.current = None
        unlock_touch_scroll_lock(lock_key)


def _handle_drag_event(ctx, item_id, phase, args):
    ids = ctx["ids"]
    source = ctx["source"]
    scroll_lock = ctx["scroll_lock"]
    set_hovered = ctx["set_hovered"]
    if phase == "start":
        _release_drag_scroll_lock(scroll_lock)
        btn_path = args.get("ButtonPath") if isinstance(args, dict) else None
        scroll_lock.current = lock_touch_scroll_for_control(btn_path)
        source.current = (item_id, ids)
        return
    if source.current != (item_id, ids):
        _release_drag_scroll_lock(scroll_lock)
        source.current = None
        set_hovered(None)
        return
    if phase == "move":
        pin_touch_scroll_lock(scroll_lock.current)
        target = _drop_target(ctx["controls"], args)
        if target != ctx["hovered"]:
            set_hovered(target)
        return
    _release_drag_scroll_lock(scroll_lock)
    target = _drop_target(ctx["controls"], args)
    source.current = None
    set_hovered(None)
    if phase == "cancel" or target == item_id or target not in ids:
        return
    on_drop = ctx["on_drop"]
    if callable(on_drop):
        on_drop(item_id, target)
    else:
        order = list(ids)
        order.remove(item_id)
        order.insert(ids.index(target), item_id)
        ctx["set_local_order"](order)


@pr.Component
def OreDragAndDrop(items=None, renderItem=None, onDrop=None, **options):
    """A vertical sortable list. Only the handle captures a drag, leaving the row interactive."""
    items = list(items or ())
    local_order, set_local_order = pr.use_state([])
    if not callable(onDrop) and local_order:
        by_id = dict((item["id"], item) for item in items)
        items = [by_id[pid] for pid in local_order if pid in by_id] + [
            item for item in items if item["id"] not in local_order
        ]
    ids = [item["id"] for item in items]
    controls = pr.use_ref({}).current
    source = pr.use_ref(None)
    scroll_lock = pr.use_ref(None)
    hovered, set_hovered = pr.use_state(None)

    def _cleanup_lock():
        return partial(_release_drag_scroll_lock, scroll_lock)

    pr.use_effect(_cleanup_lock, ())
    drag_ctx = {
        "ids": ids,
        "controls": controls,
        "source": source,
        "scroll_lock": scroll_lock,
        "hovered": hovered,
        "set_hovered": set_hovered,
        "on_drop": onDrop,
        "set_local_order": set_local_order,
    }
    rows = []
    for index, item in enumerate(items):
        item_id = item["id"]
        handle = _drag_handle(index, partial(_handle_drag_event, drag_ctx, item_id)) if len(items) > 1 else None
        if callable(renderItem):
            row = renderItem(item, handle)
        else:
            row = pr.Panel(
                style=pr.Style(width="100%", height=36.0, flexDirection=pr.FlexDirection.row, alignItems=pr.AlignItems.center),
                children=[handle, OreText(content=item["name"], variant="row_title")],
            )
        indicator = _drop_indicator(source.current, hovered, ids, index)
        rows.append(pr.Panel(
            key="drop_" + str(item_id), ref=partial(_bind_drop_row, controls, item_id),
            style=pr.Style(width="100%", flexShrink=0, marginTop=-1.0 if index else 0.0),
            children=[row, indicator],
        ))
    return pr.Panel(style=merge_style(pr.Style(width="100%", flexShrink=0), options.get("style")), children=rows)


def _pack_action(active, on_toggle):
    return NativeOrePressable(
        key="pack_action",
        skinPrefix="pack_cell", pressOffset=0.0, onClick=on_toggle,
        style=pr.Style(width=34.0, height=34.0, flexShrink=0),
        children=pr.Panel(
            style=pr.Style(width="100%", height="100%", paddingBottom=1.0, alignItems=pr.AlignItems.center,
                           justifyContent=pr.JustifyContent.center, gap=1.0),
            children=[
                OreImage(textureId="hbui/remove-icon" if active else "hbui/add-icon",
                         style=pr.Style(width=11.0, height=11.0 if active else 12.0)),
                OreText(content="移除" if active else "激活", variant="pack_action", singleLine=True),
            ],
        ),
    )


def _pack_details(description, options):
    links = []
    if options.get("marketplace") and options.get("sizeText"):
        links.append(OreCaption(content=options["sizeText"], singleLine=True))
    if options.get("onMarketplace"):
        links.append(LinkButton(label="更多详情", icon=None, color=palette_color("white"), onClick=options["onMarketplace"], style=pr.Style(paddingVertical=0.0)))
    if options.get("onDetails"):
        links.append(LinkButton(label="技术详细信息", icon=None, color=palette_color("white"), onClick=options["onDetails"], style=pr.Style(paddingVertical=0.0)))
    right_col = (
        pr.Panel(
            style=pr.Style(flexDirection=pr.FlexDirection.column, alignItems=pr.AlignItems.flex_end, marginTop=4.0, gap=2.0, flexShrink=0),
            children=links,
        )
        if links else None
    )
    return pr.Panel(
        style=pr.Style(width="100%", marginBottom=7.0, flexShrink=0),
        children=[
            pr.Image(color=palette_color("border_dark"), style=pr.Style(position=pr.Position.absolute, left=0, top=0, right=0, bottom=0)),
            pr.Image(color=palette_color("bg_dark"), style=pr.Style(position=pr.Position.absolute, left=1, top=0, right=1, bottom=1)),
            pr.Panel(
                style=pr.Style(
                    width="100%", minHeight=24.0, paddingLeft=7.0, paddingRight=6.0, paddingTop=5.0, paddingBottom=2.0, gap=8.0,
                    flexDirection=pr.FlexDirection.row, alignItems=pr.AlignItems.flex_start,
                    justifyContent=pr.JustifyContent.space_between,
                ),
                children=[
                    OreText(content=description, style=pr.Style(flexGrow=1.0, flexShrink=1.0)),
                    right_col,
                ],
            ),
        ],
    )


@pr.Component
def _ExpandablePackRow(name, description, active, onToggle, options):
    expanded, set_expanded = pr.use_state(False)
    disabled = bool(options.get("disabled"))
    is_open = expanded and not disabled
    mounted, progress, _p2, is_anim = use_presence_transition(
        is_open, ACCORDION_EXPAND_MS, ACCORDION_COLLAPSE_MS,
        enter_easing=ACCORDION_SPRING, exit_easing=LINEAR,
    )
    details_ref = pr.use_ref(None)
    measured_h_ref = pr.use_ref(0.0)
    if details_ref.current is not None and hasattr(details_ref.current, "GetSize"):
        sz = details_ref.current.GetSize()
        if sz and float(sz[1]) > 1.0:
            measured_h_ref.current = float(sz[1])

    thumb = pr.Panel(
        style=pr.Style(width=26.0, height=26.0, flexShrink=0),
        children=[
            pr.Image(color=palette_color("border_dark"), style=pr.Style(position=pr.Position.absolute, left=0, right=0, top=0, bottom=0)),
            OreAssetImage(src=options.get("src") or _DEFAULT_PACK_ICON, width=24.0, height=24.0, fit="fill", smooth=True,
                          style=pr.Style(position=pr.Position.absolute, left=1, top=1, zIndex=2)),
        ],
    )
    header = NativeOrePressable(
        key="pack_header",
        skinPrefix="pack_cell", pressOffset=0.0, disabled=disabled, onClick=partial(set_expanded, not expanded),
        style=pr.Style(flexGrow=1, flexShrink=1, flexBasis=0, height=34.0),
        children=pr.Panel(
            style=pr.Style(width="100%", height="100%", flexDirection=pr.FlexDirection.row, paddingLeft=4.0,
                           paddingRight=12.0, alignItems=pr.AlignItems.center, gap=4.0),
            children=[
                thumb,
                OreText(content=name, variant="row_title", ellipsis=True, style=pr.Style(flexGrow=1, flexShrink=1)),
                OreImage(textureId="hbui/arrowupwhite" if expanded else "hbui/arrow-down_14x8",
                         style=pr.Style(width=8.0, height=4.0, marginRight=-1.0) if expanded else pr.Style(width=7.0, height=4.0)) if not disabled else None,
            ],
        ),
    )
    cells_row = NativeOreJoinedRow(
        style=pr.Style(width="100%", height=34.0, flexDirection=pr.FlexDirection.row, flexShrink=0, zIndex=2),
        children=[options.get("handle"), header, _pack_action(active, onToggle) if onToggle and not disabled else None],
    )
    top = pr.Panel(
        style=pr.Style(width="100%", height=36.0, flexShrink=0),
        children=[
            pr.Image(color=palette_color("border_dark"),
                     style=pr.Style(position=pr.Position.absolute, left=0, top=0, right=0, bottom=0, zIndex=1)),
            pr.Panel(
                style=pr.Style(position=pr.Position.absolute, left=1.0, top=1.0, right=1.0, bottom=1.0, zIndex=2),
                children=cells_row,
            ),
        ],
    )
    details_el = None
    if mounted:
        clip_h = max(0.5, measured_h_ref.current * max(0.0, float(progress))) if is_anim else None
        details_el = NativeOreClipPanel(
            key="pack_details_anim",
            style=pr.Style(width="100%", height=clip_h, flexDirection=pr.FlexDirection.column, flexShrink=0),
            children=pr.Panel(
                ref=details_ref,
                style=pr.Style(width="100%", flexDirection=pr.FlexDirection.column, flexShrink=0),
                children=_pack_details(description, options),
            ),
        )
    return pr.Panel(
        style=merge_style(pr.Style(width="100%", flexShrink=0), options.get("style")),
        children=[top, details_el],
    )


@pr.Component
def ResourcePackRow(name="", description="", active=False, onToggle=None, style=None, **options):
    """Bedrock Resource/Behavior Pack row with pack icon, move arrows & Activate/Deactivate CTA."""
    if options.get("expandable"):
        return _ExpandablePackRow(name=name, description=description, active=active, onToggle=onToggle,
                                  options=dict(options, style=style))
    disabled = bool(options.get("disabled", False))
    size_text = options.get("sizeText", options.get("version", ""))
    meta = _join_meta((options.get("author", ""), size_text))

    actions = []
    if options.get("onMoveUp") is not None:
        actions.append(SquareIconButton(icon="chevronUpIconSmall", size=20.0, onClick=options["onMoveUp"], disabled=disabled))
    if options.get("onMoveDown") is not None:
        actions.append(SquareIconButton(icon="chevronDownIconSmall", size=20.0, onClick=options["onMoveDown"], disabled=disabled))
    details_cb = options.get("onDetails", options.get("onSettings", None))
    if details_cb is not None:
        actions.append(SquareIconButton(icon="informationIconMedium", size=20.0, onClick=details_cb, disabled=disabled))
    if onToggle is not None:
        actions.append(
            OreButton(
                label=options.get("actionLabel", "停用" if active else "激活"),
                role="secondary" if active else "primary",
                size="compact",
                disabled=disabled,
                onClick=onToggle,
            )
        )

    return SemanticListItem(
        title=name,
        subtitle=description,
        meta=meta if meta else None,
        src=options.get("src", None),
        textureId=options.get("textureId", _DEFAULT_PACK_ICON),
        thumbnailSize=24.0,
        trailing=actions,
        disabled=disabled,
        onClick=options.get("onClick", None),
        style=style,
    )


@pr.Component
def FriendRow(gamertag="", statusText="", status="online", onClick=None, style=None, **options):
    """Bedrock Social Drawer / Friends list row with `PlayerAvatar` & Join/Invite action."""
    disabled = bool(options.get("disabled", False))
    eff_status = status
    if options.get("online") is True and status == "online":
        eff_status = "online"
    elif options.get("online") is False and status == "online":
        eff_status = "offline"
    eff_sub = statusText or options.get("presenceText", options.get("status", "") if "presenceText" in options else "")
    if not eff_sub and isinstance(options.get("status"), basestring) and options.get("status") not in _STATUS_DOT_COLORS:
        eff_sub = options.get("status", "")

    avatar = PlayerAvatar(
        src=options.get("avatarSrc", None),
        textureId=options.get("avatarTextureId", None),
        fallback=options.get("fallbackAvatar", "alex"),
        size=20.0,
        status=eff_status,
    )
    trailing = []
    act_cb = options.get("onAction", None)
    act_lbl = options.get("actionLabel", "加入" if act_cb is not None else None)
    if act_lbl and act_cb is not None:
        trailing.append(
            OreButton(
                label=act_lbl,
                role=options.get("actionRole", "primary"),
                size="compact",
                disabled=disabled,
                onClick=act_cb,
            )
        )
    return SemanticListItem(
        title=gamertag,
        subtitle=eff_sub,
        leading=avatar,
        trailing=trailing,
        disabled=disabled,
        onClick=onClick,
        style=style,
    )


@pr.Component
def MarketplaceTile(title="", creator="", price=None, onClick=None, style=None, **options):
    """Marketplace / Realms Plus 16:9 content card with rating & Minecoin price."""
    disabled = bool(options.get("disabled", False))
    tile_w = float(options.get("width", 104.0))
    thumb_h = round(tile_w * 9.0 / 16.0, 1)
    price_text = "免费" if (price in (0, "0", "FREE", None)) else ("%s \ue102" % to_text_str(price))
    rating = options.get("rating", None)

    meta_row = [
        OreText(
            content=price_text,
            variant="button",
            color=palette_color("primary_green") if price_text == "免费" else rgba_to_color(_MINECOIN_GOLD),
            singleLine=True,
        ),
    ]
    if rating is not None:
        meta_row.insert(0, OreCaption(content="★ %s" % to_text_str(rating), singleLine=True))

    body = pr.Panel(
        style=pr.Style(width="100%", paddingBottom=2.0, flexDirection=pr.FlexDirection.column),
        children=[
            NativeOreClipPanel(
                style=pr.Style(width="100%", height=thumb_h),
                children=_render_media_box(
                    (options.get("src", None), options.get("textureId", None), _DEFAULT_MARKET_COVER),
                    (tile_w - 2.0, thumb_h),
                    grayscale=disabled,
                ),
            ),
            pr.Panel(
                style=pr.Style(width="100%", padding=6.0, flexDirection=pr.FlexDirection.column, gap=1.0),
                children=[
                    OreEllipsisText(content=title, variant="row_title", color=palette_color("white")),
                    OreCaption(content=creator, ellipsis=True) if creator else None,
                    pr.Panel(
                        style=pr.Style(
                            width="100%", marginTop=2.0, flexDirection=pr.FlexDirection.row,
                            alignItems=pr.AlignItems.center, justifyContent=pr.JustifyContent.space_between,
                        ),
                        children=meta_row,
                    ),
                ],
            ),
        ],
    )
    return NativeOrePressable(
        skinPrefix="btn_neutral",
        disabled=disabled,
        pressOffset=2.0,
        sound="random.click",
        onClick=onClick,
        style=merge_style(pr.Style(width=tile_w, flexShrink=0), style),
        children=body,
    )
