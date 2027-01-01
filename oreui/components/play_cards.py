# -*- coding: utf-8 -*-
# pylint: disable=unexpected-keyword-arg,E1123
"""Official Bedrock 1.26.71 Play & CreateNewWorld Layer 1 Cards & Rows (Python 2.7).

Every box metric, border, color, and asset path is extracted directly from live
`:4173/harness/index.html` DOM dumps (`/play/all`, `/play/realms`, `/play/servers`,
`/create-new-world/seed-templates`):
  - `WorldListItem`: Full-width Play Worlds list-mode row (`46px` height, `60x34.63`
    16:9 thumb, hardcore frame & bottom-centered heart, `pack_cell` primary & `44x44`
    edit cells).
  - `MediaTileCard`: Shared 16:9 tile card used by Play Servers featured grid and
    CreateNewWorld Seed Templates (`1px #1e1e1f` border, `19px` `#48494a` footer +
    `2px #313233` bottom lip + `1px rgba(0,0,0,0.25)` drop shadow).
  - `RealmListItem`: Play Realms left-rail selectable row (`36px` height, `26x26`
    avatar + `6x8` online badge + `4x5` `#ff8080` unread dot + `realm_list_item`
    bevel skins).
"""

from ..core._button import NativeOrePressable
from ..core._clip import NativeOreClipPanel
from ..core._protocol_visuals import OreAssetImage, is_protocol_uri
from ..core._skins import apply_skin_to_image_control, skin_image
from ..core._motion import mark_native_dirty
from ..core.input_mode import is_touch_mode
from ..core.metrics import snap_physical_px
from ..core.pyreact_bridge import get_pyreact
from ..core.theme import has_texture, palette_color, rgba_to_color
from ._utils import merge_style
from .feedback import OreTag
from .media import NineSlicePanel, OreIcon, OreImage
from .typography import OreEllipsisText, OreText

pr = get_pyreact()

__all__ = [
    "WorldListItem",
    "MediaTileCard",
    "RealmListItem",
]

_DEFAULT_WORLD_THUMB = "hbui/world-preview-default-fancy"
_TEXT_DIMMER = (208.0 / 255.0, 209.0 / 255.0, 212.0 / 255.0, 1.0)
_TEXT_DIMMEST = (177.0 / 255.0, 178.0 / 255.0, 181.0 / 255.0, 1.0)
_DROP_SHADOW = (0.0, 0.0, 0.0, 0.25)
_UNREAD_PINK = (255.0 / 255.0, 128.0 / 255.0, 128.0 / 255.0, 1.0)


def _render_cover(src, texture_id, width, height, grayscale=False):
    if src and is_protocol_uri(src):
        return OreAssetImage(src=src, width=width, height=height, fit="cover", smooth=True)
    tid = None if src else (texture_id if (texture_id and has_texture(texture_id)) else _DEFAULT_WORLD_THUMB)
    if not grayscale:
        return OreAssetImage(src=src or tid, width=width, height=height, fit="cover", smooth=True)
    return OreImage(
        src=src,
        textureId=tid,
        grayscale=grayscale,
        style=pr.Style(width=width, height=height),
    )


def _build_list_thumb(src, texture_id, is_hardcore, player_has_died, disabled):
    if is_hardcore:
        return pr.Panel(
            style=pr.Style(width=60.0, height=33.75, flexShrink=0),
            children=[
                NativeOreClipPanel(
                    style=pr.Style(width=60.0, height=33.75, zIndex=1),
                    children=_render_cover(src, texture_id, 60.0, 33.75, grayscale=disabled),
                ),
                skin_image(
                    "hardcore_world_border",
                    style=pr.Style(position=pr.Position.absolute, left=0, top=0, right=0, bottom=0, zIndex=2),
                ),
                OreImage(
                    textureId="hbui/hardcore-heart-dead" if player_has_died else "hbui/hardcore-heart",
                    style=pr.Style(position=pr.Position.absolute, left=25.0, top=20.0, width=10.0, height=10.0, zIndex=3),
                ),
            ],
        )
    return pr.Panel(
        style=pr.Style(width=60.0, height=34.625, flexShrink=0),
        children=[
            pr.Image(color=palette_color("border_dark"), style=pr.Style(position=pr.Position.absolute, left=0, top=0, right=0, bottom=0, zIndex=1)),
            NativeOreClipPanel(
                style=pr.Style(position=pr.Position.absolute, left=1.0, top=1.0, width=58.0, height=33.0, zIndex=2),
                children=_render_cover(src, texture_id, 58.0, 33.0, grayscale=disabled),
            ),
        ],
    )


def _build_list_tags(options, is_hardcore):
    tags = []
    gm = options.get("gameMode", None)
    if gm:
        role = "destructiveTint" if is_hardcore else "neutral80"
        tags.append(OreTag(text=gm, role=role, compact=True))
    if options.get("statusBadge", None):
        tags.append(OreTag(text=options["statusBadge"], role=options.get("statusRole", "informativeTint"), compact=True))
    if options.get("isExperimental", False):
        tags.append(OreTag(text="实验", role="noticeTint", compact=True))
    if not tags:
        return None
    return pr.Panel(
        style=pr.Style(flexDirection=pr.FlexDirection.row, alignItems=pr.AlignItems.center, gap=2.0, marginTop=2.0),
        children=tags,
    )


def _build_list_edit_btn(on_edit, disabled):
    return NativeOrePressable(
        key="wli_edit",
        skinPrefix="pack_cell",
        disabled=disabled,
        pressOffset=0.0,
        sound="random.click",
        onClick=on_edit,
        style=pr.Style(width=44.0, height=44.0, flexShrink=0),
        children=pr.Panel(
            style=pr.Style(
                width="100%", height="100%",
                flexDirection=pr.FlexDirection.column,
                alignItems=pr.AlignItems.center,
                justifyContent=pr.JustifyContent.center,
                gap=4.0,
            ),
            children=[
                OreIcon(name="Edit", size=12.0, color=palette_color("white")),
                OreText(content="编辑", variant="body", color=palette_color("white"), singleLine=True),
            ],
        ),
    )


@pr.Component
def WorldListItem(title="", subtitle="", onClick=None, onEdit=None, style=None, **options):
    """Official Bedrock 1.26.71 Play Worlds list-mode row (`46px` tall)."""
    disabled = bool(options.get("disabled", False))
    is_hardcore = bool(options.get("isHardcore", False))
    thumb = _build_list_thumb(
        options.get("src", None),
        options.get("textureId", None),
        is_hardcore,
        bool(options.get("playerHasDied", False)),
        disabled,
    )
    mid_children = [OreEllipsisText(content=title, variant="row_title", color=palette_color("white"))]
    if subtitle:
        mid_children.append(OreEllipsisText(content=subtitle, variant="row_title", color=rgba_to_color(_TEXT_DIMMER)))
    tag_row = _build_list_tags(options, is_hardcore)
    if tag_row is not None:
        mid_children.append(tag_row)

    right_meta = None
    size_txt = options.get("sizeText", "")
    date_txt = options.get("lastPlayed", "")
    if size_txt or date_txt:
        meta_lines = []
        if size_txt:
            meta_lines.append(OreText(content=size_txt, variant="body", color=rgba_to_color(_TEXT_DIMMEST), align=pr.TextAlignment.right, singleLine=True))
        if date_txt:
            meta_lines.append(OreText(content=date_txt, variant="body", color=rgba_to_color(_TEXT_DIMMEST), align=pr.TextAlignment.right, singleLine=True))
        right_meta = pr.Panel(
            style=pr.Style(flexDirection=pr.FlexDirection.column, alignItems=pr.AlignItems.flex_end, justifyContent=pr.JustifyContent.center, flexShrink=0),
            children=meta_lines,
        )

    primary = NativeOrePressable(
        key=options.get("primaryTestId") or "wli_play",
        skinPrefix="pack_cell",
        disabled=disabled,
        pressOffset=0.0,
        sound="random.click",
        onClick=onClick,
        style=pr.Style(flexGrow=1, flexShrink=1, flexBasis=0, height=44.0),
        children=pr.Panel(
            style=pr.Style(
                width="100%", height="100%",
                paddingLeft=4.0, paddingRight=6.0, paddingVertical=3.0,
                flexDirection=pr.FlexDirection.row,
                alignItems=pr.AlignItems.center,
                gap=4.0,
            ),
            children=[
                thumb,
                pr.Panel(
                    style=pr.Style(flexGrow=1, flexShrink=1, flexBasis=0, flexDirection=pr.FlexDirection.column, justifyContent=pr.JustifyContent.center, gap=0.0),
                    children=mid_children,
                ),
                right_meta,
            ],
        ),
    )

    row_cells = [primary]
    if onEdit is not None:
        row_cells.append(_build_list_edit_btn(onEdit, disabled))

    outer_kwargs = {
        "style": merge_style(pr.Style(width="100%", height=46.0, flexShrink=0), style),
        "children": [
            pr.Image(color=palette_color("border_dark"), style=pr.Style(position=pr.Position.absolute, left=0, top=0, right=0, bottom=0, zIndex=1)),
            pr.Panel(
                style=pr.Style(width="100%", height=46.0, padding=1.0, flexDirection=pr.FlexDirection.row, zIndex=2),
                children=row_cells,
            ),
        ],
    }
    if options.get("itemTestId"):
        outer_kwargs["key"] = options["itemTestId"]
    return pr.Panel(**outer_kwargs)


@pr.Component
def MediaTileCard(title="", width=123.0, onClick=None, style=None, **options):
    """Official Bedrock 1.26.71 16:9 media card (`PlayServers` grid & `SeedTemplates`)."""
    card_w = float(width)
    inner_w = max(8.0, card_w - 2.0)
    thumb_img_h = float(options.get("thumbnailHeight", snap_physical_px(inner_w * 9.0 / 16.0)))
    extra_sep = 1.0 if bool(options.get("thumbBottomBorder", False)) else 0.0
    thumb_h = thumb_img_h + extra_sep
    footer_face_h = float(options.get("footerHeight", 19.0))
    lip_h = 2.0
    footer_total_h = footer_face_h + lip_h
    card_h = 1.0 + thumb_h + footer_total_h + 1.0

    cover_children = [
        _render_cover(options.get("src", None), options.get("textureId", None), inner_w, thumb_img_h),
    ]
    if extra_sep > 0.0:
        cover_children.append(
            pr.Image(
                color=palette_color("border_dark"),
                style=pr.Style(position=pr.Position.absolute, left=0, right=0, bottom=0, height=extra_sep, zIndex=2),
            )
        )
    cover = NativeOreClipPanel(
        style=pr.Style(width=inner_w, height=thumb_h, flexShrink=0),
        children=cover_children,
    )
    footer_ref = pr.use_ref(None)
    hp_ref = pr.use_ref([False, False])

    def _sync_tile_footer():
        ctrl = footer_ref.current
        if ctrl is None:
            return
        hov, prs = hp_ref.current[0], hp_ref.current[1]
        if prs:
            spec = "media_tile_footer_pressed_touch" if is_touch_mode() else "media_tile_footer_pressed"
        elif hov and (not is_touch_mode()):
            spec = "media_tile_footer_hover"
        else:
            spec = "media_tile_footer_default"
        apply_skin_to_image_control(ctrl, spec)
        mark_native_dirty()

    def _on_tile_hover(val):
        hp_ref.current[0] = bool(val)
        _sync_tile_footer()

    def _on_tile_press_in():
        hp_ref.current[1] = True
        _sync_tile_footer()

    def _on_tile_press_out():
        hp_ref.current[1] = False
        _sync_tile_footer()

    footer = pr.Panel(
        style=pr.Style(width=inner_w, height=footer_total_h, flexShrink=0),
        children=[
            skin_image(
                "media_tile_footer_default",
                ref=footer_ref,
                style=pr.Style(position=pr.Position.absolute, left=0, top=0, right=0, bottom=0, zIndex=1),
            ),
            pr.Panel(
                style=pr.Style(
                    width="100%", height=footer_face_h,
                    paddingHorizontal=4.0,
                    justifyContent=pr.JustifyContent.center,
                    zIndex=2,
                ),
                children=OreEllipsisText(content=title, variant="row_title", color=palette_color("white")),
            ),
        ],
    )

    body = pr.Panel(
        style=pr.Style(width=card_w, height=card_h, flexDirection=pr.FlexDirection.column, zIndex=2),
        children=[
            pr.Image(color=palette_color("border_dark"), style=pr.Style(position=pr.Position.absolute, left=0, top=0, right=0, bottom=0, zIndex=1)),
            pr.Panel(
                style=pr.Style(position=pr.Position.absolute, left=1.0, top=1.0, width=inner_w, height=thumb_h + footer_total_h, flexDirection=pr.FlexDirection.column, zIndex=2),
                children=[cover, footer],
            ),
        ],
    )

    drop_shadow = pr.Image(
        color=rgba_to_color(_DROP_SHADOW),
        style=pr.Style(position=pr.Position.absolute, left=1.0, top=0.0, width=card_w, height=card_h + 1.0, zIndex=1),
    )

    if onClick is None:
        return pr.Panel(
            style=merge_style(pr.Style(width=card_w, height=card_h, flexShrink=0), style),
            children=[drop_shadow, body],
        )

    return pr.Panel(
        style=merge_style(pr.Style(width=card_w, height=card_h, flexShrink=0), style),
        children=[
            drop_shadow,
            NativeOrePressable(
                key="mtc_btn",
                skinPrefix="transparent",
                skins={"default": "transparent", "hover": "transparent", "pressed": "transparent", "disabled": "transparent"},
                pressOffset=0.0,
                sound="random.click",
                onHoverChange=_on_tile_hover,
                onPressIn=_on_tile_press_in,
                onPressOut=_on_tile_press_out,
                onClick=onClick,
                style=pr.Style(width=card_w, height=card_h, zIndex=2),
                children=body,
            ),
        ],
    )


def _realm_avatar(avatar_src, fallback_key, online):
    layers = [
        pr.Image(color=palette_color("border_dark"), style=pr.Style(position=pr.Position.absolute, left=0, top=0, right=0, bottom=0, zIndex=1)),
        pr.Panel(
            style=pr.Style(position=pr.Position.absolute, left=1.0, top=1.0, width=24.0, height=24.0, zIndex=2),
            children=_render_cover(avatar_src, "hbui/" + fallback_key + "-thumb", 24.0, 24.0),
        ),
    ]
    if online:
        layers.append(
            OreImage(
                textureId="hbui/online-badge_12x16",
                style=pr.Style(position=pr.Position.absolute, left=20.0, top=0.0, width=6.0, height=8.0, zIndex=5),
            )
        )
    return pr.Panel(style=pr.Style(width=26.0, height=26.0, flexShrink=0), children=layers)


_REALM_BG_PALETTES = {
    "selected_rest": (
        (0.0, 0.0, 0.0, 0.40),
        (43.0 / 255.0, 44.0 / 255.0, 44.0 / 255.0, 1.0),
        (72.0 / 255.0, 73.0 / 255.0, 74.0 / 255.0, 1.0),
        (90.0 / 255.0, 91.0 / 255.0, 92.0 / 255.0, 1.0),
        (1.0, 1.0, 1.0, 0.10),
    ),
    "selected_pressed": (
        (0.0, 0.0, 0.0, 0.40),
        (22.0 / 255.0, 22.0 / 255.0, 22.0 / 255.0, 1.0),
        (36.0 / 255.0, 36.0 / 255.0, 37.0 / 255.0, 1.0),
        (58.0 / 255.0, 58.0 / 255.0, 59.0 / 255.0, 1.0),
        (1.0, 1.0, 1.0, 0.10),
    ),
    "unselected_pressed": (
        (0.0, 0.0, 0.0, 0.80),
        (7.0 / 255.0, 7.0 / 255.0, 7.0 / 255.0, 1.0),
        (36.0 / 255.0, 36.0 / 255.0, 37.0 / 255.0, 1.0),
        (58.0 / 255.0, 58.0 / 255.0, 59.0 / 255.0, 1.0),
        (1.0, 1.0, 1.0, 0.10),
    ),
}
_TRANSPARENT_SKINS = {
    "default": "transparent",
    "hover": "transparent",
    "pressed": "transparent",
    "disabled": "transparent",
}


def _resolve_realm_row_palette(is_sel, hovered, pressed, touch):
    if pressed:
        if is_sel:
            return _REALM_BG_PALETTES["selected_pressed"]
        return None if touch else _REALM_BG_PALETTES["unselected_pressed"]
    if is_sel or (hovered and (not touch)):
        return _REALM_BG_PALETTES["selected_rest"]
    return None


def _apply_realm_row_layers(layer_refs, pal):
    vis = pal is not None
    for idx, ref_box in enumerate(layer_refs):
        ctrl = ref_box.current
        if ctrl is None:
            continue
        if hasattr(ctrl, "SetVisible"):
            ctrl.SetVisible(vis, False)
        if vis:
            rgba = pal[idx]
            img = ctrl.asImage() if hasattr(ctrl, "asImage") else None
            if img is not None and hasattr(img, "SetSpriteColor"):
                img.SetSpriteColor((rgba[0], rgba[1], rgba[2]))
            if hasattr(ctrl, "SetAlpha"):
                ctrl.SetAlpha(rgba[3])
    mark_native_dirty()


@pr.Component
def RealmListItem(title="", ownerName="", selected=False, onClick=None, style=None, **options):
    """Official Bedrock 1.26.71 Play Realms left-rail selectable row (`36px` tall)."""
    unread = bool(options.get("hasUnread", False))
    online = bool(options.get("online", True))
    is_sel = bool(selected)
    avatar = _realm_avatar(options.get("avatarSrc", None), options.get("fallbackAvatar", "steve"), online)

    dot = None
    if unread:
        dot = pr.Panel(
            style=pr.Style(width=4.0, height=5.0, flexShrink=0),
            children=[
                pr.Image(color=palette_color("border_dark"), style=pr.Style(position=pr.Position.absolute, left=0, top=0, right=0, bottom=0, zIndex=1)),
                pr.Image(color=rgba_to_color(_UNREAD_PINK), style=pr.Style(position=pr.Position.absolute, left=0, top=0, right=0, bottom=1.0, zIndex=2)),
            ],
        )

    layer_refs = (pr.use_ref(None), pr.use_ref(None), pr.use_ref(None), pr.use_ref(None), pr.use_ref(None))
    hp_ref = pr.use_ref([False, False])
    sel_ref = pr.use_ref(is_sel)
    sel_ref.current = is_sel

    def _sync_layers():
        pal = _resolve_realm_row_palette(sel_ref.current, hp_ref.current[0], hp_ref.current[1], is_touch_mode())
        _apply_realm_row_layers(layer_refs, pal)

    def _on_hover(val):
        hp_ref.current[0] = bool(val)
        _sync_layers()

    def _on_press_in():
        hp_ref.current[1] = True
        _sync_layers()

    def _on_press_out():
        hp_ref.current[1] = False
        _sync_layers()

    init_pal = _REALM_BG_PALETTES["selected_rest"]
    bg_layers = [
        pr.Image(ref=layer_refs[0], color=rgba_to_color(init_pal[0]), style=pr.Style(position=pr.Position.absolute, left=0, top=0.0, right=0, height=0.5, zIndex=1, visible=is_sel)),
        pr.Image(ref=layer_refs[1], color=rgba_to_color(init_pal[1]), style=pr.Style(position=pr.Position.absolute, left=0, top=0.5, right=0, height=0.5, zIndex=1, visible=is_sel)),
        pr.Image(key="realm_row_sel_bg", ref=layer_refs[2], color=rgba_to_color(init_pal[2]), style=pr.Style(position=pr.Position.absolute, left=0, top=1.0, right=0, bottom=1.0, zIndex=1, visible=is_sel)),
        pr.Image(ref=layer_refs[3], color=rgba_to_color(init_pal[3]), style=pr.Style(position=pr.Position.absolute, left=0, bottom=0.5, right=0, height=0.5, zIndex=1, visible=is_sel)),
        pr.Image(ref=layer_refs[4], color=rgba_to_color(init_pal[4]), style=pr.Style(position=pr.Position.absolute, left=0, bottom=0.0, right=0, height=0.5, zIndex=1, visible=is_sel)),
    ]

    row_inner = pr.Panel(
        style=pr.Style(
            width="100%", height="100%",
            paddingLeft=8.0, paddingRight=12.0,
            flexDirection=pr.FlexDirection.row,
            alignItems=pr.AlignItems.center,
            gap=4.0,
        ),
        children=[
            avatar,
            pr.Panel(
                style=pr.Style(flexGrow=1, flexShrink=1, flexBasis=0, flexDirection=pr.FlexDirection.column, justifyContent=pr.JustifyContent.center),
                children=[
                    OreEllipsisText(content=title, variant="row_title", color=palette_color("white")),
                    OreEllipsisText(content=ownerName, variant="body", color=rgba_to_color(_TEXT_DIMMER)),
                ],
            ),
            dot,
        ],
    )
    row_btn = NativeOrePressable(
        key=options.get("rowTestId") or "realm_row",
        skins=_TRANSPARENT_SKINS,
        pressOffset=0.0,
        sound=None if is_sel else "random.click",
        onHoverChange=_on_hover,
        onPressIn=_on_press_in,
        onPressOut=_on_press_out,
        onClick=onClick,
        style=pr.Style(width="100%", height=36.0, zIndex=2),
        children=row_inner,
    )
    return pr.Panel(
        style=merge_style(pr.Style(width="100%", height=36.0, flexShrink=0), style),
        children=bg_layers + [row_btn],
    )
