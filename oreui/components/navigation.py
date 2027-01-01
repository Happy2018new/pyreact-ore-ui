# -*- coding: utf-8 -*-
# pylint: disable=unexpected-keyword-arg,E1123
"""Ore UI v2 Navigation components (NavigationBar, Renoir SideMenu, Joined TabBar, Pagination, Legend).

Implements Sections 3.2, 3.4.2, 3.6.2 of `docs/STEP7_EXECUTION_PLAN.md`:
  - `OreNavigationBar`: `24.0`px `header_bar` (`22px` `#e6e8eb` face + `2px` `#b1b2b5` lip),
    `20x20` `<` BackButton at `(1, 1)`, centered `10px` `Minecraft Ten v2` title at `y=5`,
    and optional right `HeaderActionButton` (`社交 (2)` + `2px` `header_divider`).
  - `OreSideMenu`: Uses a stable native button with switchable 2-row bevel skins, `24px` row height, `8px`
    horizontal padding, `12x12` integer icon + `4px` gap, and full-width `2px` `section_divider`
    directly BELOW each `24px` section header!
  - `OreTabBar`: `NativeOreJoinedRow` with `-1px` shared-border overlap, `tab_selected` (`h=22px`,
    `marginTop=2px`) + **short centered `#ffffff` white bottom indicator** (NOT full-width green!),
    and `[` / `]` PC bracket hints.
"""

from functools import partial

from ..core._button import (
    NativeOreNavSelected,
    NativeOrePressable,
)
from ..core import OreAssetImage
from ..core._joined import NativeOreJoinedRow
from ..core._skins import skin_image
from ..core.input_mode import is_touch_mode, use_input_mode
from ..core.metrics import get_gui_scale, use_viewport
from ..core.pyreact_bridge import get_pyreact
from ..core.theme import palette_color
from ..tokens.spacing import BREAKPOINTS, LAYOUT
from ._utils import coerce_color, merge_style, normalize_children_list, to_text_str
from .button import BackButton, CloseButton, HeaderActionButton, SquareIconButton
from .containers import OreScrollView
from .feedback import OreBadge
from .media import BevelBox, OreHighlightIcon, OreIcon, OreImage
from .typography import OreCaption, OreEllipsisText, OreText

pr = get_pyreact()

_GLYPH_TEXTURES = {
    "ENTER": ("hbui/enter", 18.0, 10.0),
    "ESCAPE": ("hbui/escape", 14.0, 10.0),
    "ESC": ("hbui/escape", 14.0, 10.0),
    "SPACE": ("hbui/space", 18.0, 10.0),
    "BRACKET_OPEN": ("hbui/bracketopen", 12.0, 12.0),
    "[": ("hbui/bracketopen", 12.0, 12.0),
    "BRACKET_CLOSE": ("hbui/bracketclose", 12.0, 12.0),
    "]": ("hbui/bracketclose", 12.0, 12.0),
    "MOUSE_LEFT": ("hbui/mouseleftclick", 11.0, 14.0),
    "MOUSE_RIGHT": ("hbui/mouserightclick", 11.0, 14.0),
    "MOUSE_WHEEL": ("hbui/mousescrollwheel", 11.0, 14.0),
}

_TRANSPARENT_SKINS = {
    "default": "transparent",
    "hover": "btn_header_hover",
    "pressed": "btn_header_pressed",
    "disabled": "transparent",
}


def _normalize_tab_item(item, idx):
    if isinstance(item, dict):
        key_val = item.get("key", item.get("value", "tab_" + str(idx)))
        return {
            "key": key_val,
            "label": to_text_str(item.get("label", key_val)),
            "testid": item.get("testid", None),
            "icon": item.get("icon", None),
            "iconSrc": item.get("iconSrc", None),
            "iconWidth": item.get("iconWidth", None),
            "iconHeight": item.get("iconHeight", None),
            "iconOffsetLeft": item.get("iconOffsetLeft", 0.0),
            "highlightIcon": bool(item.get("highlightIcon", False)),
            "count": item.get("count", item.get("badgeCount", None)),
            "disabled": bool(item.get("disabled", False)),
        }
    if isinstance(item, (list, tuple)) and len(item) >= 2:
        return {"key": item[0], "label": to_text_str(item[1]), "icon": None, "iconSrc": None, "count": None, "disabled": False}
    txt = to_text_str(item)
    return {"key": txt, "label": txt, "icon": None, "iconSrc": None, "count": None, "disabled": False}


def _emit_key(key_val, on_change):
    if callable(on_change):
        on_change(key_val)


def _build_tab_inner(tab, is_active, ink, ind_col, options):
    label_row = []
    if tab["icon"] or tab["iconSrc"]:
        iw = tab.get("iconWidth")
        ih = tab.get("iconHeight")
        ioff = float(tab.get("iconOffsetLeft") or 0.0)
        off_style = pr.Style(marginLeft=ioff) if ioff else None
        if tab.get("highlightIcon") or options.get("highlightIcons"):
            sz = float(options.get("iconSize", 12.0))
            label_row.append(
                OreHighlightIcon(
                    name=tab["icon"],
                    src=tab["iconSrc"],
                    size=sz,
                    selected=is_active,
                    style=off_style,
                )
            )
        elif tab["iconSrc"] and (iw is not None or ih is not None):
            sz = float(options.get("iconSize", 10.0))
            base_icon_style = pr.Style(
                width=float(iw or sz),
                height=float(ih or sz),
                left=(0.5 / get_gui_scale()) if not ioff else None,
                flexShrink=0,
            )
            label_row.append(pr.Image(src=tab["iconSrc"], color=ink, style=merge_style(base_icon_style, off_style)))
        else:
            label_row.append(OreIcon(name=tab["icon"], src=tab["iconSrc"], size=float(options.get("iconSize", 10.0)), color=ink, style=off_style))
    if tab["label"]:
        lbl_style = None
        if tab.get("highlightIcon") or options.get("highlightIcons"):
            from .button import inline_label_width
            lbl_style = pr.Style(width=inline_label_width(tab["label"], "button"))
        label_row.append(OreText(content=tab["label"], variant="button", color=ink, align=pr.TextAlignment.center, singleLine=True, style=lbl_style))
    if tab["count"] is not None:
        label_row.append(OreBadge(count=tab["count"], role=options.get("badgeRole", "primary")))

    row_shift = None
    inner_children = [
        pr.Panel(
            style=pr.Style(
                flexDirection=pr.FlexDirection.row, alignItems=pr.AlignItems.center,
                justifyContent=pr.JustifyContent.center, gap=4.0, left=row_shift,
            ),
            children=label_row,
        ),
        pr.Panel(
            key="tab_ind",
            style=pr.Style(
                position=pr.Position.absolute,
                left=0.0,
                right=0.0,
                bottom=1.0,
                height=1.0,
                alignItems=pr.AlignItems.center,
                visible=is_active,
            ),
            children=pr.Image(color=ind_col, style=pr.Style(width=24.0, height=1.0)),
        ),
    ]
    return inner_children


def _build_single_tab(tab, is_active, idx, on_change, options):
    disabled = tab["disabled"]
    base_h = 20.0 if options.get("condensed") else 24.0
    face_h = base_h - 2.0
    lip = 0.0 if is_active else 2.0
    ink = palette_color("secondary_grey" if disabled else "white")
    ind_col = coerce_color(options.get("indicatorColor", None), palette_color("white"))

    inner_kwargs = {
        "style": pr.Style(width="100%", height=face_h, paddingHorizontal=6.0, alignItems=pr.AlignItems.center, justifyContent=pr.JustifyContent.center),
        "children": _build_tab_inner(tab, is_active, ink, ind_col, options),
    }
    if tab.get("testid"):
        inner_kwargs["key"] = tab["testid"]
    return NativeOrePressable(
        key="tab_" + str(idx),
        skinPrefix="tab_selected" if is_active else "tab_unselected",
        disabled=disabled,
        visualState=options.get("visualState", None),
        pressOffset=lip,
        topInset=2.0 if is_active else 0.0,
        sound=None if is_active else "random.click",
        onClick=None if is_active else partial(_emit_key, tab["key"], on_change),
        style=pr.Style(
            flexGrow=1, flexShrink=0, flexBasis=0, height=base_h,
            marginLeft=-1.0 if idx > 0 else 0.0,
            justifyContent=pr.JustifyContent.flex_start,
            zIndex=2 if is_active else 1,
        ),
        children=pr.Panel(**inner_kwargs),
    )


@pr.Component
def OreTabBar(tabs=None, activeKey=None, onChange=None, style=None, **options):
    """Joined 3D Bedrock TabBar with `-1px` shared borders, short white active bar & `[` `]` hints."""
    tab_els = []
    for idx, raw_tab in enumerate(tabs or ()):
        norm = _normalize_tab_item(raw_tab, idx)
        tab_els.append(_build_single_tab(norm, norm["key"] == activeKey, idx, onChange, options))

    joined = NativeOreJoinedRow(
        seamRemainder=options.get("seamRemainder", 0.0),
        snapCenter=bool(options.get("highlightIcons", False)),
        style=pr.Style(
            flexGrow=1,
            flexShrink=1,
            flexBasis=0,
            flexDirection=pr.FlexDirection.row,
            alignItems=pr.AlignItems.flex_end,
        ),
        children=tab_els,
    )

    is_touch = is_touch_mode(options.get("inputMode", None))
    show_brackets = bool(options.get("showKeyHints", False)) and not is_touch
    if options.get("overlayHints") and not is_touch:
        return pr.Panel(
            style=merge_style(pr.Style(width="100%", flexDirection=pr.FlexDirection.row, flexShrink=0), style),
            children=[
                joined,
                OreAssetImage(src="hbui/bracketopen", width=12.0, height=12.0, fit="fill", smooth=True, style=pr.Style(
                    position=pr.Position.absolute, left=-5.0, top=6.0, zIndex=3, visible=show_brackets)),
                OreAssetImage(src="hbui/bracketclose", width=12.0, height=12.0, fit="fill", smooth=True, style=pr.Style(
                    position=pr.Position.absolute, right=-5.0, top=6.0, zIndex=3, visible=show_brackets)),
            ],
        )
    if not show_brackets:
        return pr.Panel(
            style=merge_style(pr.Style(width="100%", flexDirection=pr.FlexDirection.row, flexShrink=0), style),
            children=joined,
        )

    return pr.Panel(
        style=merge_style(
            pr.Style(
                width="100%",
                flexDirection=pr.FlexDirection.row,
                alignItems=pr.AlignItems.center,
                flexShrink=0,
                gap=2.0,
            ),
            style,
        ),
        children=[
            OreImage(textureId="hbui/bracketopen", style=pr.Style(width=12.0, height=12.0, flexShrink=0)),
            joined,
            OreImage(textureId="hbui/bracketclose", style=pr.Style(width=12.0, height=12.0, flexShrink=0)),
        ],
    )


def _resolve_navbar_slots(on_back, right, is_light, options):
    left_slot = options.get("left", None)
    if left_slot is None and (on_back is not None or bool(options.get("showBack", False))):
        left_slot = BackButton(
            key="navigation-bar-layout-back-button",
            testId="navigation-bar-layout-back-button",
            onClick=on_back, light=is_light, disabled=bool(options.get("backDisabled", False)), size=20.0,
        )
    right_items = normalize_children_list(right)
    if options.get("socialLabel", None):
        right_items.append(
            HeaderActionButton(
                key="vanilla-screen-layout-friends-button",
                testId="vanilla-screen-layout-friends-button",
                label=options["socialLabel"], icon=options.get("socialIcon", "Friends"), onClick=options.get("onSocialClick", None),
            )
        )
    if options.get("onClose", None) is not None:
        right_items.append(CloseButton(key="closeModalTestId", testId="closeModalTestId", onClick=options["onClose"], light=is_light, size=20.0))
    return normalize_children_list(left_slot), right_items


@pr.Component
def OreNavigationBar(title="", onBack=None, right=None, style=None, **options):
    """Exact `24px` (`22px` `#e6e8eb` face + `2px` `#b1b2b5` lip) Bedrock NavigationBar."""
    is_light = bool(options.get("light", options.get("theme", "light") != "dark"))
    bar_h = float(options.get("height", LAYOUT["header_height"]))
    face_h = max(16.0, bar_h - LAYOUT["header_lip_height"])
    ink_col = coerce_color(options.get("color", None)) or palette_color("text_dark" if is_light else "white")

    left_items, right_items = _resolve_navbar_slots(onBack, right, is_light, options)
    center_el = options.get("center", None) or OreText(
        content=title, variant="title", color=ink_col, align=pr.TextAlignment.center, singleLine=True,
    )
    bg_el = (
        skin_image("header_bar", style=pr.Style(position=pr.Position.absolute, left=0, top=0, right=0, bottom=0, zIndex=1))
        if is_light else pr.Image(color=palette_color("bg_surface"), style=pr.Style(position=pr.Position.absolute, left=0, top=0, right=0, bottom=0, zIndex=1))
    )
    face_row = pr.Panel(
        style=pr.Style(
            width="100%", height=face_h, paddingHorizontal=1.0, flexDirection=pr.FlexDirection.row,
            alignItems=pr.AlignItems.center, justifyContent=pr.JustifyContent.space_between, zIndex=2,
        ),
        children=[
            pr.Panel(style=pr.Style(height=face_h, flexDirection=pr.FlexDirection.row, alignItems=pr.AlignItems.center), children=left_items),
            pr.Panel(style=pr.Style(height=face_h, flexDirection=pr.FlexDirection.row, alignItems=pr.AlignItems.center), children=right_items),
        ],
    )
    true_center = (not right_items) or bool(options.get("trueCenterTitle", True))
    center_overlay = pr.Panel(
        style=pr.Style(
            position=pr.Position.absolute,
            left=0.0 if true_center else 24.0,
            right=0.0 if true_center else 72.0,
            top=0.0, height=face_h,
            alignItems=pr.AlignItems.center, justifyContent=pr.JustifyContent.center, zIndex=2,
        ),
        children=center_el,
    )
    return pr.Panel(style=merge_style(pr.Style(width="100%", height=bar_h, flexShrink=0), style), children=[bg_el, center_overlay, face_row])


def _normalize_sidemenu_sections(sections, items):
    if sections:
        return list(sections)
    if items:
        return [{"title": None, "items": list(items)}]
    return []


@pr.Component
def _SideMenuItem(item, is_active, on_select, key_id, icon_size, subpixel_y):
    item_key = item.get("key", item.get("id", key_id))
    label = to_text_str(item.get("label", item_key))
    icon_name = item.get("icon", None)
    icon_src = item.get("iconSrc", None)
    badge_count = item.get("badgeCount", item.get("count", None))
    disabled = bool(item.get("disabled", False))
    vstate = item.get("visualState", None)

    row_items = []
    if icon_name or icon_src:
        row_items.append(OreHighlightIcon(name=icon_name, src=icon_src, size=icon_size, selected=is_active))
    row_items.append(
        OreEllipsisText(
            content=label,
            variant="row_title",
            color=palette_color("secondary_grey" if disabled else "white"),
            style=pr.Style(flexGrow=1, flexShrink=1),
        )
    )
    if badge_count is not None and int(badge_count) > 0:
        row_items.append(OreBadge(count=badge_count, role="primary"))

    return NativeOreNavSelected(
        key=key_id,
        selected=is_active,
        subpixelY=subpixel_y,
        disabled=disabled,
        visualState=vstate,
        pressOffset=0.0,
        sound=None if is_active else "random.click",
        onClick=partial(_emit_key, item_key, on_select),
        style=pr.Style(width="100%", height=LAYOUT["side_menu_row_height"], flexShrink=0),
        children=pr.Panel(
            style=pr.Style(
                width="100%",
                height="100%",
                paddingHorizontal=8.0,
                flexDirection=pr.FlexDirection.row,
                alignItems=pr.AlignItems.center,
                gap=4.0,
            ),
            children=row_items,
        ),
    )


def _build_sidemenu_rows(sec_list, active_key, on_select, gui_scale, subpixel_y):
    # Official .e17f6a4a953c3cf5fe2b uses 24 * --base1Scale in physical pixels.
    icon_size = 24.0 * max(gui_scale // 2, 0.5) / gui_scale
    rows = []
    for s_idx, sec in enumerate(sec_list):
        sec_title = sec.get("title", None)
        if sec_title:
            # The 40% black edge overlaps the last pixel of the heading.
            rows.append(
                pr.Panel(
                    key="sm_hdr_" + str(s_idx),
                    style=pr.Style(
                        width="100%",
                        height=23.0,
                        paddingHorizontal=8.0,
                        paddingBottom=3.0,
                        justifyContent=pr.JustifyContent.flex_end,
                        flexShrink=0,
                    ),
                    children=OreText(
                        content=sec_title,
                        variant="body",
                        color=palette_color("secondary_grey"),
                        singleLine=True,
                    ),
                )
            )
            rows.append(
                pr.Panel(
                    key="sm_div_" + str(s_idx),
                    style=pr.Style(width="100%", height=2.0, flexShrink=0),
                    children=[
                        pr.Image(color=pr.Color(29 / 255.0, 30 / 255.0, 31 / 255.0),
                                 style=pr.Style(width="100%", height=1.0)),
                        pr.Image(color=pr.Color(70 / 255.0, 71 / 255.0, 72 / 255.0),
                                 style=pr.Style(width="100%", height=1.0)),
                    ],
                )
            )
        for i_idx, item in enumerate(sec.get("items") or ()):
            item_key = item.get("key", item.get("id", "i_%d_%d" % (s_idx, i_idx)))
            key_id = "sm_item_%d_%d" % (s_idx, i_idx)
            rows.append(_SideMenuItem(
                key=key_id, key_id=key_id, item=item, is_active=item_key == active_key,
                on_select=on_select, icon_size=icon_size, subpixel_y=subpixel_y,
            ))
    return rows


def _wrap_sidemenu_scroll(inner_parts, options):
    if bool(options.get("scrollable", True)):
        return OreScrollView(
            style=pr.Style(width="100%", flexGrow=1, flexShrink=1, flexBasis=0),
            inputMode=options.get("inputMode", None),
            showScrollbar=bool(options.get("showScrollbar", True)),
            children=inner_parts,
        )
    return pr.Panel(style=pr.Style(width="100%", flexDirection=pr.FlexDirection.column), children=inner_parts)


def _build_sidemenu_card(inner_parts, min_h=None, margin_top=0.0, margin_right=0.0):
    card_style = pr.Style(
        width="100%",
        minHeight=min_h,
        marginTop=margin_top,
        flexDirection=pr.FlexDirection.column,
        flexShrink=0,
    )
    card = pr.Panel(
        style=card_style,
        children=[
            pr.Image(color=palette_color("border_dark"), style=pr.Style(position=pr.Position.absolute, left=0, top=0, right=0, bottom=0, zIndex=1)),
            pr.Image(color=palette_color("bg_dark"), style=pr.Style(position=pr.Position.absolute, left=1.0, top=1.0, right=1.0, bottom=1.0, zIndex=1)),
            pr.Panel(style=pr.Style(width="100%", padding=1.0, flexDirection=pr.FlexDirection.column, zIndex=2), children=inner_parts),
        ],
    )
    if margin_right > 0.0:
        return pr.Panel(style=pr.Style(width="100%", paddingRight=margin_right, flexShrink=0), children=card)
    return card


@pr.Component
def OreSideMenu(sections=None, items=None, activeKey=None, onSelect=None, style=None, **options):
    """Official Bedrock 1.26.71 `#313233` SideMenu (flush compact & floating wide-desktop card)."""
    vp = use_viewport()
    live_mode = use_input_mode()
    touch = is_touch_mode(options.get("inputMode", live_mode))
    wide_card = bool(options.get("wideCard", vp["safe_w"] >= BREAKPOINTS["desktop"]))

    sec_list = _normalize_sidemenu_sections(sections, items)
    width = options.get("width", "100%")
    top_pad = float(options.get("paddingTop", 8.0 if options.get("header") is None else 4.0))
    list_panel = pr.Panel(
        style=pr.Style(width="100%", paddingTop=top_pad, paddingBottom=8.0, flexDirection=pr.FlexDirection.column, flexShrink=0),
        children=_build_sidemenu_rows(sec_list, activeKey, onSelect, vp["gui_scale"],
                                      options.get("subpixelY", 0.0)),
    )
    inner_parts = [options["header"]] if options.get("header") is not None else []
    inner_parts.append(list_panel)
    if options.get("footer") is not None:
        inner_parts.append(options["footer"])

    if wide_card and bool(options.get("scrollable", True)):
        ext_gutter = 0.0 if touch else 8.0
        min_card_h = max(60.0, float(vp["safe_h"]) - LAYOUT["header_height"] - 4.0)
        return pr.Panel(
            style=merge_style(pr.Style(width=width, height="100%", flexShrink=0), style),
            children=OreScrollView(
                style=pr.Style(width="100%", height="100%"),
                inputMode=options.get("inputMode", None),
                showScrollbar=bool(options.get("showScrollbar", True)),
                children=_build_sidemenu_card(inner_parts, min_h=min_card_h, margin_top=4.0, margin_right=ext_gutter),
            ),
        )

    # The border belongs to the scrolling card. The scrollbar spans the whole column.
    card = _build_sidemenu_card(inner_parts, min_h=vp["safe_h"] - LAYOUT["header_height"])
    return pr.Panel(
        style=merge_style(pr.Style(width=width, height="100%", flexShrink=0), style),
        children=_wrap_sidemenu_scroll(card, options),
    )


def _step_page(target_page, on_change):
    if callable(on_change):
        on_change(target_page)


@pr.Component
def OrePagination(currentPage=1, totalPages=1, onChange=None, style=None, **options):
    """Bedrock Ore UI `<` page `>` pagination bar with disabled boundary ends."""
    safe_total = max(1, int(totalPages))
    safe_page = max(1, min(safe_total, int(currentPage)))
    btn_role = options.get("buttonRole", "secondary")

    return pr.Panel(
        style=merge_style(
            pr.Style(
                flexDirection=pr.FlexDirection.row,
                alignItems=pr.AlignItems.center,
                justifyContent=pr.JustifyContent.center,
                flexShrink=0,
                gap=4.0,
            ),
            style,
        ),
        children=[
            SquareIconButton(
                icon="chevronLeftIconMedium",
                role=btn_role,
                disabled=safe_page <= 1,
                onClick=partial(_step_page, max(1, safe_page - 1), onChange),
            ),
            skin_image(
                "field_default",
                style=pr.Style(
                    minWidth=36.0,
                    height=20.0,
                    paddingHorizontal=6.0,
                    alignItems=pr.AlignItems.center,
                    justifyContent=pr.JustifyContent.center,
                ),
                children=OreText(
                    content="%d / %d" % (safe_page, safe_total),
                    variant="numeric",
                    align=pr.TextAlignment.center,
                    singleLine=True,
                ),
            ),
            SquareIconButton(
                icon="chevronRightIconMedium",
                role=btn_role,
                disabled=safe_page >= safe_total,
                onClick=partial(_step_page, min(safe_total, safe_page + 1), onChange),
            ),
        ],
    )


def _build_legend_glyph(key_code):
    tex_spec = _GLYPH_TEXTURES.get(to_text_str(key_code).upper())
    if tex_spec is not None:
        return OreImage(textureId=tex_spec[0], style=pr.Style(width=tex_spec[1], height=tex_spec[2], flexShrink=0))
    return BevelBox(
        role="secondary", borderWidth=1.0, bevelWidth=0.0, bottomLip=1.0,
        backgroundColor=palette_color("secondary_grey"),
        style=pr.Style(
            minWidth=12.0, height=12.0, paddingHorizontal=3.0, flexShrink=0,
            alignItems=pr.AlignItems.center, justifyContent=pr.JustifyContent.center,
        ),
        children=OreText(
            content=to_text_str(key_code), variant="tag",
            color=palette_color("text_dark"), align=pr.TextAlignment.center, singleLine=True,
        ),
    )


def _build_legend_hint(item, key_id):
    if isinstance(item, dict):
        btn_code = item.get("glyph", item.get("button", item.get("key", "ENTER")))
        lbl = to_text_str(item.get("label", ""))
        on_click = item.get("onClick", None)
    elif isinstance(item, (list, tuple)) and len(item) >= 2:
        btn_code, lbl, on_click = item[0], to_text_str(item[1]), None
    else:
        btn_code, lbl, on_click = "ENTER", to_text_str(item), None

    content = [
        _build_legend_glyph(btn_code),
        OreText(content=lbl, variant="caption", color=palette_color("white"), singleLine=True),
    ]
    row = pr.Panel(
        style=pr.Style(flexDirection=pr.FlexDirection.row, alignItems=pr.AlignItems.center, gap=4.0),
        children=content,
    )
    if callable(on_click):
        return NativeOrePressable(
            key=key_id, skins=_TRANSPARENT_SKINS, pressOffset=0.0,
            sound="random.click", onClick=on_click, children=row,
        )
    return pr.Panel(key=key_id, children=row)


@pr.Component
def OreInputLegend(items=None, left=None, right=None, style=None, **options):
    """PC keyboard/mouse bottom-bar InputLegend (auto-hidden in Touch mode)."""
    if bool(options.get("hideOnTouch", True)) and is_touch_mode(options.get("inputMode", None)):
        return pr.Panel(style=pr.Style(width=0, height=0, display=pr.Display.none))
    left_list = list(left) if left is not None else list(items or ())
    left_els = [_build_legend_hint(it, "leg_l_" + str(i)) for i, it in enumerate(left_list)]
    right_els = [_build_legend_hint(it, "leg_r_" + str(i)) for i, it in enumerate(right or ())]
    side_style = pr.Style(flexDirection=pr.FlexDirection.row, alignItems=pr.AlignItems.center, gap=10.0)

    return pr.Panel(
        style=merge_style(pr.Style(width="100%", height=20.0, flexShrink=0), style),
        children=[
            pr.Image(
                color=palette_color("bg_darker"),
                style=pr.Style(position=pr.Position.absolute, top=1.0, bottom=0.0, left=0.0, right=0.0, zIndex=1),
            ),
            pr.Image(
                color=palette_color("border_light"),
                style=pr.Style(position=pr.Position.absolute, top=0.0, left=0.0, right=0.0, height=1.0, zIndex=2),
            ),
            pr.Panel(
                style=pr.Style(
                    width="100%", height="100%", paddingHorizontal=10.0,
                    flexDirection=pr.FlexDirection.row, alignItems=pr.AlignItems.center,
                    justifyContent=pr.JustifyContent.space_between, zIndex=2,
                ),
                children=[
                    pr.Panel(style=side_style, children=left_els),
                    pr.Panel(style=side_style, children=right_els),
                ],
            ),
        ],
    )


def _crumb_click(item_click, on_navigate, item_key, idx):
    if callable(item_click):
        item_click()
    if callable(on_navigate):
        on_navigate(item_key, idx)


@pr.Component
def OreBreadcrumb(items=None, onNavigate=None, style=None, **options):
    """Chevron-separated Bedrock Ore UI path breadcrumbs."""
    _ = options
    raw_items = list(items or ())
    last_idx = len(raw_items) - 1
    row_els = []
    for idx, entry in enumerate(raw_items):
        if isinstance(entry, dict):
            c_key = entry.get("key", idx)
            c_lbl = to_text_str(entry.get("label", c_key))
            c_click = entry.get("onClick", None)
        else:
            c_key = to_text_str(entry)
            c_lbl, c_click = c_key, None
        if idx == last_idx:
            row_els.append(
                OreText(
                    key="crumb_" + str(idx),
                    content=c_lbl,
                    variant="row_title",
                    color=palette_color("white"),
                    singleLine=True,
                )
            )
        else:
            row_els.append(
                NativeOrePressable(
                    key="crumb_" + str(idx),
                    skins=_TRANSPARENT_SKINS,
                    pressOffset=0.0,
                    sound="random.click",
                    onClick=partial(_crumb_click, c_click, onNavigate, c_key, idx),
                    style=pr.Style(paddingHorizontal=2.0, paddingVertical=1.0),
                    children=OreText(content=c_lbl, variant="body", color=palette_color("secondary_grey"), singleLine=True),
                )
            )
            row_els.append(
                OreIcon(
                    key="crumb_sep_" + str(idx),
                    name="chevronRightIconSmall",
                    size=8.0,
                    small=True,
                    color=palette_color("secondary_grey"),
                )
            )
    return pr.Panel(
        style=merge_style(pr.Style(flexDirection=pr.FlexDirection.row, alignItems=pr.AlignItems.center, flexShrink=0, gap=3.0), style),
        children=row_els,
    )
