# -*- coding: utf-8 -*-
# pylint: disable=unexpected-keyword-arg,E1123
"""Official Bedrock 1.26.71 Storage Management & Reusable Multi-Select Browser Templates (Python 2.7).

Implements Layer 2 reusable templates decoupled strictly via `TemplateServices`:
  - `BatchSelectionListTemplate`: generic multi-select list / batch-delete browser
    usable for storage categories, save selectors, asset managers, or custom file browsers.
  - `StorageListTemplate` (`/storage/list/:type`, all 9 Bedrock storage types)
  - `StorageManageWorldTemplate` (`/storage/manage/world/:worldId?`)
  - `StorageManageOldWorldTemplate` (`/storage/manage/:type?/:worldId?`)
  - `StorageConversionResultTemplate` (`/storage/conversion-result/:type?/:worldId?`)
"""

from functools import partial
import math

from ..components import (
    OreButton,
    OreEllipsisText,
    OreModal,
    OreNavigationBar,
    OrePagination,
    OreScrollView,
    OreSnackbarHost,
    OreSpinner,
    OreTag,
    OreText,
    OreToastHost,
    StorageGauge,
)
from ..components.containers import _split_background
from ..core import (
    get_pyreact,
    palette_color,
    rgba_to_color,
    use_navigation_stack,
    use_viewport,
)
from ..core._button import NativeOrePressable
from ..core._clip import NativeOreClipPanel
from ..core._image import OreImage as CoreImage
from ..core._page_cache import coerce_utf8_bytes
from ..core._protocol_visuals import OreAssetImage, is_protocol_uri
from ..core._skins import skin_image
from ..core.theme import has_texture
from ..template_services import resolve_template_services
from ..tokens.spacing import LAYERS

pr = get_pyreact()

__all__ = [
    "STORAGE_CATEGORY_TITLES",
    "LEGACY_STORAGE_TYPES",
    "PACK_STORAGE_TYPES",
    "resolve_storage_category_meta",
    "BatchSelectionListTemplate",
    "StorageListTemplate",
    "StorageManageWorldTemplate",
    "StorageManageOldWorldTemplate",
    "StorageConversionResultTemplate",
]

STORAGE_CATEGORY_TITLES = {
    "worlds": "世界",
    "worldTemplates": "世界模板",
    "resourcePacks": "资源包",
    "behaviorPacks": "行为包",
    "music": "音乐",
    "cachedData": "缓存数据",
    "legacyWorlds": "旧世界",
    "retailLegacyToPreviewWorlds": "旧零售世界",
    "retailLocalToPreviewWorlds": "零售世界",
    "unknownType": "未知类型",
}

LEGACY_STORAGE_TYPES = frozenset((
    "legacyWorlds",
    "retailLegacyToPreviewWorlds",
    "retailLocalToPreviewWorlds",
))

PACK_STORAGE_TYPES = frozenset((
    "resourcePacks",
    "behaviorPacks",
    "music",
    "cachedData",
))

_GAME_MODE_LABELS = {
    0: "生存",
    1: "创造",
    2: "冒险",
    3: "旁观",
}

_TEXT_DIMMER = (208.0 / 255.0, 209.0 / 255.0, 212.0 / 255.0, 1.0)
_TEXT_DIMMEST = (177.0 / 255.0, 178.0 / 255.0, 181.0 / 255.0, 1.0)
_FOOTER_SPECULAR = (90.0 / 255.0, 91.0 / 255.0, 92.0 / 255.0, 1.0)
_DESTRUCTIVE_RED = (202.0 / 255.0, 54.0 / 255.0, 54.0 / 255.0, 1.0)

_EMPTY_STATE_ART = "hbui/generic-empty_128x48"
_DEFAULT_WORLD_THUMB = "hbui/world-preview-default-fancy"
_CLOUD_ONLY_THUMB = "hbui/cloud-sync-default"
_MISSING_PACK_ICON = "hbui/missing-pack-icon"
_INFO_ICON_SRC = "hbui/information_0_5x_icon-6cc07a7ab6a0907b55601c569aedcb4f"
_WARN_ICON_SRC = "hbui/warning_0_5x_icon-92a9d874d72e753304a5d2435b46d2ac"

_PROGRESS_FILL_BLUE = (140.0 / 255.0, 179.0 / 255.0, 255.0 / 255.0, 1.0)
_PROGRESS_BEVEL_TOP = (34.0 / 255.0, 35.0 / 255.0, 36.0 / 255.0, 1.0)
_PROGRESS_BEVEL_LEFT = (57.0 / 255.0, 57.0 / 255.0, 58.0 / 255.0, 1.0)
_PROGRESS_BEVEL_LIGHT = (70.0 / 255.0, 71.0 / 255.0, 72.0 / 255.0, 1.0)
_PROGRESS_BEVEL_BL = (77.0 / 255.0, 77.0 / 255.0, 78.0 / 255.0, 1.0)

_CONVERT_NOTICE_LEGACY = "可以将任何旧世界转换为可游玩的版本。你的世界列表中会新增一个副本。"
_CONVERT_NOTICE_RETAIL = "可以将任何零售世界转换为可游玩的版本。你的世界列表中会新增一个副本。"


def _u(value, default=""):
    if value is None:
        return default
    return coerce_utf8_bytes(value)


def resolve_storage_category_meta(category_type):
    """Resolve official Bedrock 1.26.71 category metadata for any `:type` route param."""
    ctype = _u(category_type, "worlds") or "worlds"
    known = ctype in STORAGE_CATEGORY_TITLES and ctype != "unknownType"
    title = STORAGE_CATEGORY_TITLES.get(ctype if known else "unknownType", "未知类型")
    is_legacy = ctype in LEGACY_STORAGE_TYPES
    if is_legacy:
        item_kind = "oldWorld"
        main_testid = "old-world-storage-list-item-main-action"
        add_testid = None
        show_add = False
        notice = (
            _CONVERT_NOTICE_RETAIL
            if ctype == "retailLocalToPreviewWorlds"
            else _CONVERT_NOTICE_LEGACY
        )
    elif ctype == "cachedData":
        item_kind = "cachedPack"
        main_testid = "pack-storage-list-item-main-action"
        add_testid = None
        show_add = False
        notice = None
    elif ctype in PACK_STORAGE_TYPES:
        item_kind = "pack"
        main_testid = "pack-storage-list-item-main-action"
        add_testid = "pack-storage-list-item-additional-action"
        show_add = True
        notice = None
    else:
        item_kind = "world"
        main_testid = "storage-list-item-main-action"
        add_testid = "world-storage-list-item-additional-action"
        show_add = False
        notice = None

    return {
        "type": ctype,
        "title": title,
        "emptyTitle": "未找到%s" % title,
        "isLegacy": is_legacy,
        "canMultiSelect": not is_legacy,
        "itemKind": item_kind,
        "mainActionTestId": main_testid,
        "additionalActionTestId": add_testid,
        "showAdditionalAction": show_add,
        "noticeText": notice,
    }


def _format_bytes_text(num_bytes):
    val = max(0.0, float(num_bytes))
    gb = 1024.0 * 1024.0 * 1024.0
    mb = 1024.0 * 1024.0
    kb = 1024.0
    if val >= gb:
        return "%.2f GB" % (val / gb)
    if val >= mb:
        return "%.1f MB" % (val / mb)
    if val >= kb:
        return "%.1f KB" % (val / kb)
    return "%d 字节" % int(round(val))


def _resolve_size_text(raw, default=""):
    file_size = raw.get("fileSize")
    if isinstance(file_size, basestring) and _u(file_size).strip():
        return _u(file_size).strip()
    size_val = raw.get("size")
    if isinstance(size_val, basestring) and _u(size_val).strip():
        return _u(size_val).strip()
    if isinstance(size_val, (int, long, float)) and not isinstance(size_val, bool):
        return _format_bytes_text(size_val)
    size_bytes = raw.get("sizeBytes")
    if isinstance(size_bytes, (int, long, float)) and not isinstance(size_bytes, bool):
        return _format_bytes_text(size_bytes)
    return default


def _parse_size_mb(item):
    raw_bytes = item.get("sizeBytes")
    if isinstance(raw_bytes, (int, long, float)) and not isinstance(raw_bytes, bool) and raw_bytes >= 0:
        return float(raw_bytes) / (1024.0 * 1024.0)
    raw_size = item.get("size")
    if isinstance(raw_size, (int, long, float)) and not isinstance(raw_size, bool) and raw_size >= 0:
        return float(raw_size) / (1024.0 * 1024.0)
    size_str = _resolve_size_text(item, "").upper()
    if not size_str:
        return 0.0
    parts = size_str.split()
    num_str = parts[0] if parts else ""
    unit = parts[1] if len(parts) > 1 else "MB"
    if not num_str:
        return 0.0
    digits_ok = True
    dot_count = 0
    for ch in num_str:
        if ch == ".":
            dot_count += 1
            if dot_count > 1:
                digits_ok = False
                break
        elif ch < "0" or ch > "9":
            digits_ok = False
            break
    if not digits_ok or num_str == ".":
        return 0.0
    val = float(num_str)
    if unit == "GB":
        return val * 1024.0
    if unit == "KB":
        return val / 1024.0
    if unit in ("B", "BYTES"):
        return val / (1024.0 * 1024.0)
    return val


def _normalize_storage_item(raw, idx):
    if not isinstance(raw, dict):
        label = _u(raw, "Item %d" % (idx + 1))
        return {
            "id": "item-%d" % idx,
            "contentId": "item-%d" % idx,
            "name": label,
            "subtitle": "",
            "size": "",
            "sizeMB": 0.0,
            "version": "",
            "date": "",
            "imagePath": "",
            "hasErrors": False,
            "isSelected": False,
            "cloudSyncState": None,
            "raw": raw,
        }
    item_id = _u(raw.get("id", raw.get("contentId", "item-%d" % idx)))
    content_id = _u(raw.get("contentId", item_id))
    subtitle = raw.get("subtitle")
    if subtitle is None:
        subtitle = raw.get("description")
    if subtitle is None:
        subtitle = raw.get("gameType", "")
    return {
        "id": item_id,
        "contentId": content_id,
        "name": _u(raw.get("name", raw.get("title", item_id))),
        "subtitle": _u(subtitle),
        "size": _resolve_size_text(raw, ""),
        "sizeMB": _parse_size_mb(raw),
        "version": _u(raw.get("version", "")),
        "date": _u(raw.get("date", raw.get("lastPlayed", ""))),
        "imagePath": _u(raw.get("imagePath", raw.get("iconPath", raw.get("image", "")))),
        "hasErrors": bool(raw.get("hasErrors", False)),
        "isSelected": bool(raw.get("isSelected", raw.get("selected", False))),
        "cloudSyncState": raw.get("cloudSyncState"),
        "raw": raw,
    }


def _build_storage_segments_from_items(items, category_type, title):
    total_mb = 0.0
    for it in items:
        total_mb += float(it.get("sizeMB", 0.0))
    seg_key = "templates" if category_type == "worldTemplates" else (
        "cache" if category_type == "cachedData" else category_type
    )
    return [{"key": seg_key, "label": title or "已使用", "sizeMB": total_mb}]


def _render_storage_cover(src, fallback_tid, width, height):
    if src and is_protocol_uri(src):
        return OreAssetImage(src=src, width=width, height=height, fit="cover", smooth=True)
    if src and has_texture(src):
        return OreAssetImage(src=src, width=width, height=height, fit="cover", smooth=True)
    tid = fallback_tid if has_texture(fallback_tid) else _DEFAULT_WORLD_THUMB
    return OreAssetImage(src=tid, width=width, height=height, fit="cover", smooth=True)


def _format_world_storage_dict(raw):
    if not isinstance(raw, dict):
        return None
    wid = _u(raw.get("worldId", raw.get("id", "")))
    name = _u(raw.get("name", raw.get("worldName", "")))
    if not wid and not name:
        return None
    game_type = raw.get("gameType")
    if game_type is None or game_type == "":
        gm = raw.get("gameMode")
        if isinstance(gm, (int, long)):
            game_type = _GAME_MODE_LABELS.get(int(gm), "生存")
        else:
            game_type = _u(gm, "生存")
    else:
        game_type = _u(game_type)

    locs = raw.get("storageLocations")
    if isinstance(locs, (list, tuple)):
        loc_text = ", ".join([_u(x) for x in locs if _u(x)]) or "-"
    elif isinstance(locs, basestring) and _u(locs).strip():
        loc_text = _u(locs).strip()
    else:
        loc_text = "-"

    last_date = raw.get("lastSaveDate")
    if last_date is None:
        last_date = raw.get("lastSaved")
    if last_date is None or last_date == "":
        last_date_text = "-"
    else:
        last_date_text = _u(str(last_date))

    return {
        "worldId": wid,
        "name": name or "未知世界",
        "gameType": game_type,
        "size": _resolve_size_text(raw, "0 MB"),
        "imagePath": _u(raw.get("imagePath", raw.get("previewImgPath", raw.get("iconPath", "")))),
        "cloudSyncState": raw.get("cloudSyncState"),
        "storageLocationsText": loc_text,
        "lastSaveDateText": last_date_text,
    }


def _resolve_world_storage_info(world_id, explicit_world, services, strict_lookup=False):
    """Resolve world storage info via explicit dict, runtime context, or `TemplateServices` fixtures.

    In default showcase mode (`services.is_showcase` and `not strict_lookup`), matches
    official `:4173/harness/` `worldStorageInfoQuery` behavior while preserving strict
    ID lookup whenever explicit `world` dict, `strictWorldId=True`, or non-showcase
    `TemplateServices` is used.
    """
    if explicit_world is not None:
        return _format_world_storage_dict(explicit_world)

    ctx_info = services.context("worldStorageInfo")
    if isinstance(ctx_info, dict):
        return _format_world_storage_dict(ctx_info)

    if world_id == "":
        return None

    worlds = services.fixture("worlds_list_zh", []) or []
    storage_state = services.fixture("storage_state_zh", {}) or {}
    storage_worlds = storage_state.get("worlds") or []
    candidates = list(worlds) if worlds else list(storage_worlds)
    if not candidates:
        return None

    wid = _u(world_id) if world_id is not None else ""
    if services.is_showcase and (not strict_lookup):
        if wid in ("missing", "not-found"):
            return None
        return _format_world_storage_dict(candidates[0])

    if not wid:
        return _format_world_storage_dict(candidates[0])

    for entry in candidates:
        if isinstance(entry, dict):
            eid = _u(entry.get("id", entry.get("worldId", "")))
            if eid == wid:
                return _format_world_storage_dict(entry)
    return None


def _build_storage_screen_shell(title, on_back, body_el, backdrop_tex, vp, overlays=None, screen_key="storage_screen"):
    overlay_list = [o for o in (overlays or ()) if o is not None]
    return pr.Panel(
        key=screen_key,
        style=pr.Style(width="100%", height="100%"),
        children=_split_background(backdrop_tex, vp) + [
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
                        style=pr.Style(width="100%", zIndex=LAYERS["sticky"], flexShrink=0),
                        children=OreNavigationBar(title=title, showBack=True, onBack=on_back),
                    ),
                    pr.Panel(
                        style=pr.Style(width="100%", flexGrow=1, flexShrink=1, flexBasis=0),
                        children=[
                            body_el,
                            pr.Image(
                                color=palette_color("black", 77.0 / 255.0),
                                style=pr.Style(
                                    position=pr.Position.absolute,
                                    left=0.0,
                                    right=0.0,
                                    top=0.0,
                                    height=1.0,
                                    zIndex=LAYERS["top_shadow"],
                                ),
                            ),
                        ],
                    ),
                ],
            ),
        ] + overlay_list + [
            OreSnackbarHost(),
            OreToastHost(),
        ],
    )


def _build_centered_card(body_children, footer_children, card_width, min_body_height=None, body_padding_x=8.0):
    """Exact Bedrock `iZ.Root` (`#313233` card + `1px` `#1e1e1f` border + specular footer seam)."""
    body_style = pr.Style(
        width="100%",
        minHeight=min_body_height,
        paddingHorizontal=float(body_padding_x),
        paddingVertical=8.0,
        flexDirection=pr.FlexDirection.column,
        flexShrink=0,
    )
    sections = [
        pr.Panel(
            style=body_style,
            children=body_children,
        ),
    ]
    if footer_children:
        sections.append(
            pr.Image(
                color=palette_color("border_dark"),
                style=pr.Style(width="100%", height=1.0, flexShrink=0),
            )
        )
        sections.append(
            pr.Image(
                color=rgba_to_color(_FOOTER_SPECULAR),
                style=pr.Style(width="100%", height=1.0, flexShrink=0),
            )
        )
        sections.append(
            pr.Panel(
                style=pr.Style(
                    width="100%",
                    paddingHorizontal=8.0,
                    paddingVertical=4.0,
                    flexDirection=pr.FlexDirection.row,
                    alignItems=pr.AlignItems.center,
                    gap=6.0,
                    flexShrink=0,
                ),
                children=footer_children,
            )
        )

    return pr.Panel(
        style=pr.Style(width=card_width, flexDirection=pr.FlexDirection.column, flexShrink=0),
        children=[
            pr.Image(
                color=palette_color("border_dark"),
                style=pr.Style(position=pr.Position.absolute, left=0, top=0, right=0, bottom=0, zIndex=1),
            ),
            pr.Image(
                color=palette_color("bg_dark"),
                style=pr.Style(position=pr.Position.absolute, left=1.0, top=1.0, right=1.0, bottom=1.0, zIndex=1),
            ),
            pr.Panel(
                style=pr.Style(width="100%", padding=1.0, flexDirection=pr.FlexDirection.column, zIndex=2),
                children=sections,
            ),
        ],
    )


def _build_storage_empty_card(title, description, on_back, borderless=False):
    """Exact Bedrock `LAe` (`StorageEmptyMessage`) empty state panel."""
    content_items = [
        OreText(
            content=title,
            variant="row_title",
            color=palette_color("white"),
            align=pr.TextAlignment.center,
        ),
        pr.Panel(
            style=pr.Style(
                width="100%",
                marginTop=15.0,
                alignItems=pr.AlignItems.center,
                justifyContent=pr.JustifyContent.center,
            ),
            children=OreAssetImage(
                src=_EMPTY_STATE_ART,
                width=128.0,
                height=48.0,
                fit="contain",
                smooth=False,
            ),
        ),
    ]
    if description:
        content_items.append(
            OreText(
                content=description,
                variant="body_sans",
                letterSpacing=0.2,
                color=palette_color("white"),
                align=pr.TextAlignment.center,
                style=pr.Style(marginTop=6.0),
            )
        )
    content_items.append(
        pr.Panel(
            style=pr.Style(
                width="100%",
                marginTop=10.0 if description else 12.0,
                alignItems=pr.AlignItems.center,
                justifyContent=pr.JustifyContent.center,
            ),
            children=OreButton(
                key="storage-empty-message-go-back-button",
                testId="storage-empty-message-go-back-button",
                label="返回",
                role="secondary",
                onClick=on_back,
                style=pr.Style(width=160.0),
            ),
        )
    )

    inner = pr.Panel(
        style=pr.Style(
            width="100%",
            paddingHorizontal=12.0,
            paddingTop=9.0,
            paddingBottom=8.0,
            flexDirection=pr.FlexDirection.column,
            alignItems=pr.AlignItems.center,
            zIndex=2,
        ),
        children=content_items,
    )
    if borderless:
        return pr.Panel(style=pr.Style(width="100%", flexShrink=0), children=inner)

    return pr.Panel(
        style=pr.Style(width="100%", flexShrink=0),
        children=[
            pr.Image(
                color=palette_color("border_dark"),
                style=pr.Style(position=pr.Position.absolute, left=0, top=0, right=0, bottom=0, zIndex=1),
            ),
            pr.Image(
                color=palette_color("bg_dark"),
                style=pr.Style(position=pr.Position.absolute, left=1.0, top=1.0, right=1.0, bottom=1.0, zIndex=1),
            ),
            pr.Panel(style=pr.Style(width="100%", padding=1.0, zIndex=2), children=inner),
        ],
    )


def _build_inline_notice_box(notice_text):
    """Exact Bedrock `Dme` (`InlineMessage`, `role='neutral80'`) bordered notice bar."""
    return pr.Panel(
        style=pr.Style(width="100%", minHeight=26.0, flexShrink=0),
        children=[
            pr.Image(
                color=palette_color("border_dark"),
                style=pr.Style(position=pr.Position.absolute, left=0, top=0, right=0, bottom=0, zIndex=1),
            ),
            pr.Image(
                color=palette_color("bg_dark"),
                style=pr.Style(position=pr.Position.absolute, left=1.0, top=1.0, right=1.0, bottom=1.0, zIndex=1),
            ),
            pr.Panel(
                style=pr.Style(
                    width="100%",
                    paddingHorizontal=9.0,
                    paddingVertical=7.0,
                    flexDirection=pr.FlexDirection.row,
                    alignItems=pr.AlignItems.center,
                    gap=8.0,
                    zIndex=2,
                ),
                children=[
                    pr.Panel(
                        style=pr.Style(
                            width=12.0,
                            height=12.0,
                            alignItems=pr.AlignItems.center,
                            justifyContent=pr.JustifyContent.center,
                            flexShrink=0,
                        ),
                        children=CoreImage(
                            src=_INFO_ICON_SRC,
                            width=11.0,
                            height=11.0,
                            color=palette_color("white"),
                        ),
                    ),
                    OreText(
                        content=notice_text,
                        variant="row_title",
                        color=palette_color("white"),
                        style=pr.Style(flexGrow=1, flexShrink=1),
                    ),
                ],
            ),
        ],
    )


def _build_list_item_thumb(item, item_kind):
    is_square = item_kind in ("pack", "cachedPack")
    if is_square:
        return pr.Panel(
            style=pr.Style(width=26.0, height=26.0, marginRight=4.0, flexShrink=0),
            children=[
                pr.Image(
                    color=palette_color("border_dark"),
                    style=pr.Style(position=pr.Position.absolute, left=0, top=0, right=0, bottom=0, zIndex=1),
                ),
                NativeOreClipPanel(
                    style=pr.Style(position=pr.Position.absolute, left=1.0, top=1.0, width=24.0, height=24.0, zIndex=2),
                    children=_render_storage_cover(item["imagePath"], _MISSING_PACK_ICON, 24.0, 24.0),
                ),
            ],
        )

    fallback = _CLOUD_ONLY_THUMB if item.get("cloudSyncState") == 2 else _DEFAULT_WORLD_THUMB
    return pr.Panel(
        style=pr.Style(width=42.0, height=24.5, marginTop=0.5, marginRight=4.0, flexShrink=0),
        children=[
            pr.Image(
                color=palette_color("border_dark"),
                style=pr.Style(position=pr.Position.absolute, left=0, top=0, right=0, bottom=0, zIndex=1),
            ),
            NativeOreClipPanel(
                style=pr.Style(position=pr.Position.absolute, left=1.0, top=1.0, width=40.0, height=22.5, zIndex=2),
                children=_render_storage_cover(item["imagePath"], fallback, 40.0, 22.5),
            ),
        ],
    )


@pr.Component
def _StorageListRow(item, idx, isSelected, rowCfg):
    """Exact Bedrock `QAe` (`StorageListItem`) `40px` bordered row (`38px` `pack_cell` inner)."""
    hovered, set_hovered = pr.use_state(False)
    pressed, set_pressed = pr.use_state(False)

    can_multi = rowCfg["can_multi"]
    item_kind = rowCfg["item_kind"]
    main_testid = "%s_%d" % (rowCfg["main_testid"], idx)
    add_testid = (
        "%s_%d" % (rowCfg["additional_testid"], idx)
        if rowCfg["show_additional"] and rowCfg["additional_testid"]
        else None
    )

    leading_cells = []
    if can_multi:
        cb_state = "pressed" if pressed else ("hover" if hovered else "default")
        cb_skin = ("checkbox_on_" if isSelected else "checkbox_off_") + cb_state
        leading_cells.append(
            skin_image(
                cb_skin,
                style=pr.Style(width=12.0, height=12.0, marginRight=4.0, flexShrink=0),
            )
        )
    leading_cells.append(_build_list_item_thumb(item, item_kind))

    dimmer_col = rgba_to_color(_TEXT_DIMMER)
    dimmest_col = rgba_to_color(_TEXT_DIMMEST)

    text_lines = [
        OreEllipsisText(content=item["name"], variant="row_title", color=palette_color("white")),
    ]
    if item["subtitle"]:
        text_lines.append(
            OreEllipsisText(
                content=item["subtitle"],
                variant="body",
                color=dimmer_col,
                style=pr.Style(marginTop=1.0),
            )
        )

    meta_lines = []
    if item["size"]:
        meta_lines.append(
            OreText(content=item["size"], variant="body", color=dimmest_col, align=pr.TextAlignment.right, singleLine=True)
        )
    if item["version"]:
        meta_lines.append(
            OreText(content=item["version"], variant="body", color=dimmest_col, align=pr.TextAlignment.right, singleLine=True)
        )
    if item["date"]:
        meta_lines.append(
            OreText(content=item["date"], variant="body", color=dimmest_col, align=pr.TextAlignment.right, singleLine=True)
        )

    main_btn = NativeOrePressable(
        key=main_testid,
        skinPrefix="pack_cell",
        pressOffset=0.0,
        sound="random.click",
        onHoverChange=set_hovered,
        onPressIn=partial(set_pressed, True),
        onPressOut=partial(set_pressed, False),
        onClick=partial(rowCfg["on_main_click"], item, isSelected),
        style=pr.Style(flexGrow=1, flexShrink=1, flexBasis=0, height=38.0),
        children=pr.Panel(
            style=pr.Style(
                width="100%",
                height="100%",
                paddingLeft=5.0,
                paddingRight=4.0,
                flexDirection=pr.FlexDirection.row,
                alignItems=pr.AlignItems.center,
            ),
            children=leading_cells + [
                pr.Panel(
                    style=pr.Style(
                        flexGrow=1,
                        flexShrink=1,
                        flexBasis=0,
                        flexDirection=pr.FlexDirection.column,
                        justifyContent=pr.JustifyContent.center,
                    ),
                    children=text_lines,
                ),
                pr.Panel(
                    style=pr.Style(
                        paddingLeft=4.0,
                        flexDirection=pr.FlexDirection.column,
                        alignItems=pr.AlignItems.flex_end,
                        justifyContent=pr.JustifyContent.center,
                        flexShrink=0,
                    ),
                    children=meta_lines,
                ) if meta_lines else None,
            ],
        ),
    )

    cells = [main_btn]
    if add_testid is not None:
        has_err = bool(item.get("hasErrors", False))
        icon_el = (
            CoreImage(
                src=_WARN_ICON_SRC,
                width=9.0,
                height=10.0,
                color=rgba_to_color(_DESTRUCTIVE_RED),
            )
            if has_err else CoreImage(
                src=_INFO_ICON_SRC,
                width=11.0,
                height=11.0,
                color=palette_color("white"),
            )
        )
        cells.append(
            NativeOrePressable(
                key=add_testid,
                skinPrefix="pack_cell",
                pressOffset=0.0,
                sound="random.click",
                onClick=partial(rowCfg["on_info_click"], item),
                style=pr.Style(width=34.0, height=38.0, flexShrink=0),
                children=pr.Panel(
                    style=pr.Style(
                        width="100%",
                        height="100%",
                        alignItems=pr.AlignItems.center,
                        justifyContent=pr.JustifyContent.center,
                    ),
                    children=icon_el,
                ),
            )
        )

    return pr.Panel(
        key="storage_row_%s" % item["id"],
        style=pr.Style(width="100%", height=40.0, marginTop=-1.0 if idx > 0 else 0.0, flexShrink=0),
        children=[
            pr.Image(
                color=palette_color("border_dark"),
                style=pr.Style(position=pr.Position.absolute, left=0, top=0, right=0, bottom=0, zIndex=1),
            ),
            pr.Panel(
                style=pr.Style(
                    width="100%",
                    height=40.0,
                    padding=1.0,
                    flexDirection=pr.FlexDirection.row,
                    zIndex=2,
                ),
                children=cells,
            ),
        ],
    )


def _build_storage_list_row(item, idx, is_selected, row_cfg):
    return _StorageListRow(
        key="storage_row_comp_%s" % item["id"],
        item=item,
        idx=idx,
        isSelected=is_selected,
        rowCfg=row_cfg,
    )


def _build_delete_items_modal(is_open, selected_count, category_type, affected_worlds, on_confirm, on_cancel):
    if not is_open:
        return None
    title = "永久删除 %d 物品？" % int(selected_count)
    paragraphs = [
        OreText(
            content="确定要删除选中的物品吗？这些物品将永远丢失（很长一段时间！）",
            variant="body_sans",
            letterSpacing=0.2,
            color=palette_color("white"),
        ),
    ]
    if category_type == "worldTemplates":
        paragraphs.append(
            OreText(
                content="删除模板可能会导致使用这些模板的世界无法再按照预期使用。",
                variant="body_sans",
                letterSpacing=0.2,
                color=palette_color("white"),
            )
        )
    if affected_worlds:
        paragraphs.append(
            OreText(
                content="下列世界可能无法再按预期运行：",
                variant="body_sans",
                letterSpacing=0.2,
                color=palette_color("white"),
            )
        )
        for idx, wname in enumerate(affected_worlds):
            paragraphs.append(
                OreText(
                    key="aff_w_%d" % idx,
                    content="• %s" % _u(wname),
                    variant="body",
                    color=rgba_to_color(_TEXT_DIMMER),
                )
            )
    paragraphs.append(
        OreText(
            content="你可以从市场重新下载已购买的内容。",
            variant="body_sans",
            letterSpacing=0.2,
            color=palette_color("white"),
        )
    )

    return OreModal(
        key="delete_list_items_confirmation_modal",
        open=True,
        title=title,
        onClose=on_cancel,
        width=238.0,
        horizontalFooter=False,
        footer=[
            OreButton(
                key="delete-list-items-confirmation-modal-confirm-button",
                testId="delete-list-items-confirmation-modal-confirm-button",
                label="删除",
                role="destructive",
                fullWidth=True,
                onClick=on_confirm,
            ),
            OreButton(
                key="delete-list-items-confirmation-modal-cancel-button",
                testId="delete-list-items-confirmation-modal-cancel-button",
                label="取消",
                role="secondary",
                fullWidth=True,
                onClick=on_cancel,
            ),
        ],
        children=pr.Panel(
            style=pr.Style(width="100%", flexDirection=pr.FlexDirection.column, gap=6.0),
            children=paragraphs,
        ),
    )


def _build_pack_info_modal(item, on_close):
    if item is None:
        return None
    lines = [
        OreText(content=item["name"], variant="row_title", color=palette_color("white")),
    ]
    if item["subtitle"]:
        lines.append(OreText(content=item["subtitle"], variant="body_sans", letterSpacing=0.2, color=rgba_to_color(_TEXT_DIMMER)))
    meta_parts = []
    if item["size"]:
        meta_parts.append("文件大小：%s" % item["size"])
    if item["version"]:
        meta_parts.append("版本：%s" % item["version"])
    if item["date"]:
        meta_parts.append("日期：%s" % item["date"])
    if item["contentId"]:
        meta_parts.append("ID：%s" % item["contentId"])
    for idx, line in enumerate(meta_parts):
        lines.append(OreText(key="pi_meta_%d" % idx, content=line, variant="body", color=rgba_to_color(_TEXT_DIMMEST)))
    if item.get("hasErrors"):
        lines.append(OreText(content="此内容包存在清单校验警告或错误。", variant="body", color=rgba_to_color(_DESTRUCTIVE_RED)))

    return OreModal(
        key="storage_pack_info_modal",
        open=True,
        title="技术详细信息",
        onClose=on_close,
        width=238.0,
        horizontalFooter=False,
        footer=[
            OreButton(
                key="storage-pack-info-close-button",
                testId="storage-pack-info-close-button",
                label="关闭",
                role="secondary",
                fullWidth=True,
                onClick=on_close,
            ),
        ],
        children=pr.Panel(
            style=pr.Style(width="100%", flexDirection=pr.FlexDirection.column, gap=4.0),
            children=lines,
        ),
    )


@pr.Component
def BatchSelectionListTemplate(
    items=None,
    title="",
    categoryType="worlds",
    selectedIds=None,
    emptyTitle=None,
    emptyDescription=None,
    noticeText=None,
    canMultiSelect=True,
    itemsPerPage=14,
    showStorageGauge=False,
    storageSegments=None,
    storageTotalMB=8192.0,
    affectedWorlds=None,
    itemKind=None,
    mainActionTestId=None,
    additionalActionTestId=None,
    showAdditionalAction=None,
    onToggleItem=None,
    onSelectAll=None,
    onDeleteSelected=None,
    onItemAction=None,
    onItemInfo=None,
    onBack=None,
    services=None,
    **options
):
    """Reusable Layer 2 multi-select browser template (storage, saves, packs, custom assets)."""
    services = resolve_template_services(services)
    vp = use_viewport()
    meta = resolve_storage_category_meta(categoryType)
    eff_type = meta["type"]
    eff_title = _u(title) if title else meta["title"]
    eff_empty_title = _u(emptyTitle) if emptyTitle is not None else ("未找到%s" % eff_title)
    eff_can_multi = bool(canMultiSelect)
    eff_notice = noticeText if noticeText is not None else (meta["noticeText"] if not eff_can_multi else None)
    eff_item_kind = itemKind or meta["itemKind"]
    eff_main_tid = mainActionTestId or meta["mainActionTestId"]
    eff_add_tid = additionalActionTestId if additionalActionTestId is not None else meta["additionalActionTestId"]
    eff_show_add = meta["showAdditionalAction"] if showAdditionalAction is None else bool(showAdditionalAction)
    per_page = max(1, int(itemsPerPage or 14))

    local_selected, set_local_selected = pr.use_state([])
    deleted_ids, set_deleted_ids = pr.use_state([])
    current_page, set_current_page = pr.use_state(1)
    delete_modal_open, set_delete_modal_open = pr.use_state(False)
    info_item, set_info_item = pr.use_state(None)

    def _reset_on_category():
        set_local_selected([])
        set_deleted_ids([])
        set_current_page(1)
        set_delete_modal_open(False)
        set_info_item(None)
        return None

    pr.use_effect(_reset_on_category, (eff_type,))

    raw_items = list(items or ())
    deleted_set = frozenset(deleted_ids)
    live_items = []
    for idx, raw in enumerate(raw_items):
        norm = _normalize_storage_item(raw, idx)
        if norm["id"] not in deleted_set:
            live_items.append(norm)

    live_id_set = frozenset([it["id"] for it in live_items])
    is_controlled_selection = selectedIds is not None
    if is_controlled_selection:
        effective_selected = frozenset([_u(x) for x in selectedIds if _u(x) in live_id_set])
    else:
        effective_selected = frozenset([x for x in local_selected if x in live_id_set])

    total_items = len(live_items)
    selected_count = len(effective_selected)
    is_all_selected = total_items > 0 and selected_count == total_items
    is_empty = total_items == 0
    total_pages = max(1, int(math.ceil(float(total_items) / float(per_page))))
    safe_page = max(1, min(total_pages, int(current_page)))

    def _handle_back():
        if callable(onBack):
            onBack()
            return
        services.navigate("/oreui-settings/storage", replace=False)

    use_navigation_stack(_handle_back)

    def _handle_toggle_all():
        if is_empty:
            return
        next_all = not is_all_selected
        if callable(onSelectAll):
            onSelectAll(next_all)
        if services.handles("vanillaStorageManagerCommandGroup", "setAllSelected"):
            services.call("vanillaStorageManagerCommandGroup", "setAllSelected", eff_type, bool(next_all))
        if not is_controlled_selection:
            set_local_selected([it["id"] for it in live_items] if next_all else [])

    def _handle_main_click(item, was_selected):
        if not eff_can_multi:
            if callable(onItemAction):
                onItemAction(item["raw"] if isinstance(item["raw"], dict) else item)
                return
            services.navigate("/storage/manage/%s/%s" % (eff_type, item["id"]), replace=False)
            return

        next_sel = not bool(was_selected)
        if callable(onToggleItem):
            onToggleItem(item["id"], next_sel)
        if services.handles("vanillaStorageManagerCommandGroup", "setSelected"):
            services.call("vanillaStorageManagerCommandGroup", "setSelected", eff_type, item["id"], bool(next_sel))
        if not is_controlled_selection:
            nxt = [x for x in local_selected if x in live_id_set and x != item["id"]]
            if next_sel:
                nxt.append(item["id"])
            set_local_selected(nxt)

    def _handle_info_click(item):
        if callable(onItemInfo):
            onItemInfo(item["raw"] if isinstance(item["raw"], dict) else item)
            return
        if eff_item_kind == "world":
            services.navigate("/storage/manage/world/%s" % item["contentId"], replace=False)
            return
        set_info_item(item)

    def _handle_confirm_delete():
        sel_ids = [it["id"] for it in live_items if it["id"] in effective_selected]
        set_delete_modal_open(False)
        if not sel_ids:
            return
        should_mutate_local = True
        if callable(onDeleteSelected):
            res = onDeleteSelected(sel_ids, eff_type)
            if res is False:
                should_mutate_local = False
        if services.handles("vanillaStorageManagerCommandGroup", "deleteSelectedItems"):
            services.call("vanillaStorageManagerCommandGroup", "deleteSelectedItems", eff_type)
        if should_mutate_local and (not callable(onDeleteSelected) or services.is_showcase):
            next_deleted = list(deleted_ids) + [x for x in sel_ids if x not in deleted_set]
            set_deleted_ids(next_deleted)
            remaining = total_items - len(sel_ids)
            next_pages = max(1, int(math.ceil(float(remaining) / float(per_page))))
            if safe_page > next_pages:
                set_current_page(next_pages)
        if not is_controlled_selection:
            set_local_selected([])

    # Exact Bedrock wide column width (`508.0` on 630px wide viewport)
    col_w = min(max(240.0, float(vp["safe_w"]) - 16.0), 508.0)

    top_blocks = []
    if showStorageGauge:
        eff_segments = (
            storageSegments
            if storageSegments is not None
            else _build_storage_segments_from_items(live_items, eff_type, eff_title)
        )
        top_blocks.append(
            pr.Panel(
                style=pr.Style(width="100%", marginBottom=4.0, flexShrink=0),
                children=StorageGauge(segments=eff_segments, totalMB=float(storageTotalMB)),
            )
        )

    if eff_can_multi:
        select_label = "取消全选" if is_all_selected else "全选"
        delete_label = ("删除 (%d)" % selected_count) if selected_count > 0 else "删除"
        top_blocks.append(
            pr.Panel(
                key="storage_list_toolbar",
                style=pr.Style(
                    width=min(220.0, col_w),
                    flexDirection=pr.FlexDirection.row,
                    alignItems=pr.AlignItems.center,
                    gap=2.0,
                    flexShrink=0,
                ),
                children=[
                    OreButton(
                        key="select-all-button",
                        testId="select-all-button",
                        label=select_label,
                        role="secondary",
                        disabled=is_empty,
                        onClick=_handle_toggle_all,
                        style=pr.Style(flexGrow=1, flexShrink=1, flexBasis=0),
                    ),
                    OreButton(
                        key="delete-button",
                        testId="delete-button",
                        label=delete_label,
                        role="destructive",
                        disabled=(is_empty or selected_count == 0),
                        onClick=partial(set_delete_modal_open, True),
                        style=pr.Style(flexGrow=1, flexShrink=1, flexBasis=0),
                    ),
                ],
            )
        )
    elif eff_notice:
        top_blocks.append(_build_inline_notice_box(eff_notice))

    if is_empty:
        list_area = pr.Panel(
            style=pr.Style(width="100%", marginTop=4.0, flexShrink=0),
            children=_build_storage_empty_card(eff_empty_title, emptyDescription, _handle_back),
        )
    else:
        start_idx = (safe_page - 1) * per_page
        page_items = live_items[start_idx:start_idx + per_page]
        row_cfg = {
            "can_multi": eff_can_multi,
            "item_kind": eff_item_kind,
            "main_testid": eff_main_tid,
            "additional_testid": eff_add_tid,
            "show_additional": eff_show_add,
            "on_main_click": _handle_main_click,
            "on_info_click": _handle_info_click,
        }
        row_els = [
            _build_storage_list_row(it, idx, it["id"] in effective_selected, row_cfg)
            for idx, it in enumerate(page_items)
        ]
        scroll_children = list(row_els)
        if total_pages > 1:
            scroll_children.append(
                pr.Panel(
                    style=pr.Style(
                        width="100%",
                        paddingTop=6.0,
                        alignItems=pr.AlignItems.center,
                        flexShrink=0,
                    ),
                    children=OrePagination(
                        currentPage=safe_page,
                        totalPages=total_pages,
                        onChange=set_current_page,
                    ),
                )
            )
        list_area = pr.Panel(
            style=pr.Style(
                width="100%",
                marginTop=3.0,
                flexGrow=1,
                flexShrink=1,
                flexBasis=0,
                flexDirection=pr.FlexDirection.column,
            ),
            children=[
                pr.Panel(
                    style=pr.Style(
                        width="100%",
                        height=2.0,
                        flexDirection=pr.FlexDirection.column,
                        flexShrink=0,
                    ),
                    children=[
                        pr.Image(
                            color=palette_color("white", 0.10),
                            style=pr.Style(width="100%", height=1.0, flexShrink=0),
                        ),
                        pr.Image(
                            color=palette_color("black", 0.40),
                            style=pr.Style(width="100%", height=1.0, flexShrink=0),
                        ),
                    ],
                ),
                OreScrollView(
                    key="storage_list_sv",
                    scrollResetKey="%s_%d" % (eff_type, safe_page),
                    style=pr.Style(width="100%", flexGrow=1, flexShrink=1, flexBasis=0),
                    contentStyle=pr.Style(
                        width="100%",
                        paddingTop=4.0,
                        paddingBottom=8.0,
                        flexDirection=pr.FlexDirection.column,
                    ),
                    children=scroll_children,
                ),
            ],
        )

    body_el = pr.Panel(
        style=pr.Style(
            width="100%",
            height="100%",
            paddingTop=4.0,
            alignItems=pr.AlignItems.center,
            flexDirection=pr.FlexDirection.column,
        ),
        children=pr.Panel(
            style=pr.Style(
                width=col_w,
                flexGrow=1,
                flexShrink=1,
                flexBasis=0,
                flexDirection=pr.FlexDirection.column,
            ),
            children=top_blocks + [list_area],
        ),
    )

    overlays = [
        _build_delete_items_modal(
            delete_modal_open,
            selected_count,
            eff_type,
            affectedWorlds or (),
            _handle_confirm_delete,
            partial(set_delete_modal_open, False),
        ),
        _build_pack_info_modal(info_item, partial(set_info_item, None)),
    ]

    return _build_storage_screen_shell(
        title=eff_title,
        on_back=_handle_back,
        body_el=body_el,
        backdrop_tex=options.get("backdropTexture", "hbui/background-main"),
        vp=vp,
        overlays=overlays,
        screen_key="storage_list_screen",
    )


@pr.Component
def StorageListTemplate(
    categoryType="worlds",
    items=None,
    onBack=None,
    services=None,
    **options
):
    """Official Bedrock 1.26.71 `/storage/list/:type` screen template (`rLe`)."""
    services = resolve_template_services(services)
    eff_type = _u(categoryType, "worlds") or "worlds"
    meta = resolve_storage_category_meta(eff_type)

    def _sync_route():
        services.navigate("/storage/list/" + eff_type, replace=True)
        return None

    pr.use_effect(_sync_route, (eff_type,))

    resolved_items = items
    if resolved_items is None:
        state_map = services.fixture("storage_state_zh", {}) or {}
        if meta["isLegacy"]:
            resolved_items = list(state_map.get(eff_type) or ())
        elif eff_type in state_map:
            resolved_items = list(state_map.get(eff_type) or ())
        elif services.is_showcase and eff_type not in STORAGE_CATEGORY_TITLES:
            resolved_items = list(state_map.get("worlds") or ())
        else:
            resolved_items = []

    cloud_supported = bool(options.get("cloudSyncSupported", False))
    show_add = options.get("showAdditionalAction", None)
    if show_add is None:
        show_add = meta["showAdditionalAction"] or (eff_type == "worlds" and cloud_supported)

    pass_opts = dict(options)
    pass_opts.pop("cloudSyncSupported", None)
    pass_opts.pop("showAdditionalAction", None)

    return BatchSelectionListTemplate(
        items=resolved_items,
        title=pass_opts.pop("title", meta["title"]),
        categoryType=eff_type,
        emptyTitle=pass_opts.pop("emptyTitle", meta["emptyTitle"]),
        noticeText=pass_opts.pop("noticeText", meta["noticeText"]),
        canMultiSelect=pass_opts.pop("canMultiSelect", meta["canMultiSelect"]),
        itemKind=pass_opts.pop("itemKind", meta["itemKind"]),
        mainActionTestId=pass_opts.pop("mainActionTestId", meta["mainActionTestId"]),
        additionalActionTestId=pass_opts.pop("additionalActionTestId", meta["additionalActionTestId"]),
        showAdditionalAction=show_add,
        onBack=onBack,
        services=services,
        **pass_opts
    )


def _resolve_manage_world_button_labels(cloud_sync_state, cloud_supported):
    if cloud_sync_state in (1, 2):
        cloud_lbl = "从云端下载"
    elif cloud_sync_state == 4:
        cloud_lbl = "上传到云端"
    else:
        cloud_lbl = "从云端移除"

    if not cloud_supported:
        return (cloud_lbl, "删除世界")
    if cloud_sync_state == 2:
        return (cloud_lbl, "删除云端世界")
    if cloud_sync_state == 4:
        return (cloud_lbl, "删除本地世界")
    return (cloud_lbl, "删除本地和云端世界")


@pr.Component
def StorageManageWorldTemplate(
    worldId=None,
    world=None,
    onBack=None,
    onDeleteWorld=None,
    onCloudAction=None,
    cloudSyncSupported=False,
    services=None,
    **options
):
    """Official Bedrock 1.26.71 `/storage/manage/world/:worldId?` screen template (`GAe`)."""
    services = resolve_template_services(services)
    vp = use_viewport()
    strict_lookup = bool(options.get("strictWorldId", False))
    delete_open, set_delete_open = pr.use_state(False)
    deleted_locally, set_deleted_locally = pr.use_state(False)

    route_wid = _u(worldId) if worldId is not None else ""

    def _sync_route():
        suffix = ("/" + route_wid) if route_wid else ""
        services.navigate("/storage/manage/world" + suffix, replace=True)
        return None

    pr.use_effect(_sync_route, (route_wid,))

    world_info = None if deleted_locally else _resolve_world_storage_info(
        worldId, world, services, strict_lookup=strict_lookup,
    )
    header_title = world_info["name"] if world_info else "未知世界"

    def _handle_back():
        if callable(onBack):
            onBack()
            return
        services.navigate("/storage/list/worlds", replace=False)

    use_navigation_stack(_handle_back)

    def _handle_cloud_click():
        if not world_info:
            return
        if callable(onCloudAction):
            onCloudAction(world_info["worldId"], world_info.get("cloudSyncState"))
            return
        if services.handles("vanilla.worldCloudSyncFacet", "syncWorld"):
            services.call("vanilla.worldCloudSyncFacet", "syncWorld", world_info["worldId"])

    def _handle_confirm_delete():
        set_delete_open(False)
        if not world_info:
            return
        wid = world_info["worldId"]
        handled = False
        if callable(onDeleteWorld):
            onDeleteWorld(wid)
            handled = True
        if services.handles("vanillaWorldStorageCommandGroup", "deleteWorld"):
            services.call("vanillaWorldStorageCommandGroup", "deleteWorld", wid)
            handled = True
        if handled or services.is_showcase:
            set_deleted_locally(True)
            services.notify("世界已删除")
            if callable(onBack):
                onBack()
            elif services.handles("oreui.navigation", "navigate"):
                services.navigate("/storage/list/worlds", replace=True)

    card_w = min(max(240.0, float(vp["safe_w"]) - 20.0), 450.0)
    dimmer_col = rgba_to_color(_TEXT_DIMMER)

    if world_info is None:
        card_el = _build_centered_card(
            body_children=[
                _build_storage_empty_card(
                    "未找到世界",
                    "我们找不到所要查找的世界。",
                    _handle_back,
                    borderless=True,
                ),
            ],
            footer_children=None,
            card_width=card_w,
            body_padding_x=10.0,
        )
    else:
        cloud_state = world_info.get("cloudSyncState")
        show_cloud_btn = bool(cloudSyncSupported) and (cloud_state is not None)
        cloud_lbl, delete_lbl = _resolve_manage_world_button_labels(cloud_state, show_cloud_btn)
        thumb_fallback = _CLOUD_ONLY_THUMB if cloud_state == 2 else _DEFAULT_WORLD_THUMB

        info_body = [
            pr.Panel(
                style=pr.Style(width="100%", flexDirection=pr.FlexDirection.row, alignItems=pr.AlignItems.center),
                children=[
                    pr.Panel(
                        style=pr.Style(width=70.0, height=40.5, marginRight=8.0, flexShrink=0),
                        children=[
                            pr.Image(
                                color=palette_color("border_dark"),
                                style=pr.Style(position=pr.Position.absolute, left=0, top=0, right=0, bottom=0, zIndex=1),
                            ),
                            NativeOreClipPanel(
                                style=pr.Style(position=pr.Position.absolute, left=1.0, top=1.0, width=68.0, height=38.5, zIndex=2),
                                children=_render_storage_cover(world_info["imagePath"], thumb_fallback, 68.0, 38.5),
                            ),
                        ],
                    ),
                    pr.Panel(
                        style=pr.Style(
                            flexGrow=1,
                            flexShrink=1,
                            flexDirection=pr.FlexDirection.column,
                            justifyContent=pr.JustifyContent.center,
                        ),
                        children=[
                            OreEllipsisText(content=world_info["name"], variant="row_title", color=palette_color("white")),
                            pr.Panel(
                                style=pr.Style(marginTop=4.0, flexDirection=pr.FlexDirection.row),
                                children=OreTag(text=world_info["gameType"], role="neutral100", compact=True),
                            ),
                        ],
                    ),
                ],
            ),
            pr.Panel(
                style=pr.Style(width="100%", marginTop=8.0, flexDirection=pr.FlexDirection.row),
                children=[
                    pr.Panel(
                        style=pr.Style(flexGrow=1, flexShrink=1, flexBasis=0, flexDirection=pr.FlexDirection.column),
                        children=[
                            OreText(content="文件大小", variant="row_title", color=palette_color("white"), singleLine=True),
                            OreText(
                                content=world_info["size"],
                                variant="body",
                                color=dimmer_col,
                                singleLine=True,
                            ),
                        ],
                    ),
                    pr.Panel(
                        style=pr.Style(
                            flexGrow=1,
                            flexShrink=1,
                            flexBasis=0,
                            paddingLeft=6.0,
                            flexDirection=pr.FlexDirection.column,
                        ),
                        children=[
                            OreText(content="存储", variant="row_title", color=palette_color("white"), singleLine=True),
                            OreText(
                                content=world_info["storageLocationsText"],
                                variant="body",
                                color=dimmer_col,
                                singleLine=True,
                            ),
                        ],
                    ),
                ],
            ),
            pr.Panel(
                style=pr.Style(width="100%", marginTop=8.0, flexDirection=pr.FlexDirection.column),
                children=[
                    OreText(content="上次游玩日期", variant="row_title", color=palette_color("white"), singleLine=True),
                    OreText(
                        content=world_info["lastSaveDateText"],
                        variant="body",
                        color=dimmer_col,
                        singleLine=True,
                    ),
                ],
            ),
        ]

        footer_btns = []
        if show_cloud_btn:
            footer_btns.append(
                OreButton(
                    key="manage-world-storage-cloud-sync-button",
                    testId="manage-world-storage-cloud-sync-button",
                    label=cloud_lbl,
                    role="secondary",
                    onClick=_handle_cloud_click,
                    style=pr.Style(flexGrow=1, flexShrink=1, flexBasis=0),
                )
            )
        footer_btns.append(
            OreButton(
                key="manage-world-storage-delete-button",
                testId="manage-world-storage-delete-button",
                label=delete_lbl,
                role="destructive",
                onClick=partial(set_delete_open, True),
                style=pr.Style(flexGrow=1, flexShrink=1, flexBasis=0),
            )
        )

        card_el = _build_centered_card(
            body_children=info_body,
            footer_children=footer_btns,
            card_width=card_w,
            body_padding_x=10.0,
        )

    delete_modal = None
    if delete_open and world_info is not None:
        delete_modal = OreModal(
            key="delete_world_confirmation_modal",
            open=True,
            title="删除世界",
            onClose=partial(set_delete_open, False),
            width=238.0,
            horizontalFooter=False,
            footer=[
                OreButton(
                    key="delete-world-confirmation-modal-primary-button",
                    testId="delete-world-confirmation-modal-primary-button",
                    label="永久删除",
                    role="destructive",
                    fullWidth=True,
                    onClick=_handle_confirm_delete,
                ),
                OreButton(
                    key="delete-world-confirmation-modal-secondary-button",
                    testId="delete-world-confirmation-modal-secondary-button",
                    label="取消",
                    role="secondary",
                    fullWidth=True,
                    onClick=partial(set_delete_open, False),
                ),
            ],
            children=pr.Panel(
                style=pr.Style(width="100%", flexDirection=pr.FlexDirection.column, gap=8.0),
                children=[
                    OreText(
                        content="是否确定要删除 %s？" % world_info["name"],
                        variant="body_sans",
                        letterSpacing=0.2,
                        color=palette_color("white"),
                    ),
                    OreText(
                        content="如果删除，此世界将会永远消失...而且无法恢复！",
                        variant="body_sans",
                        letterSpacing=0.2,
                        color=palette_color("white"),
                    ),
                ],
            ),
        )

    body_el = pr.Panel(
        style=pr.Style(
            width="100%",
            height="100%",
            paddingTop=4.0,
            alignItems=pr.AlignItems.center,
            flexDirection=pr.FlexDirection.column,
        ),
        children=card_el,
    )

    return _build_storage_screen_shell(
        title=header_title,
        on_back=_handle_back,
        body_el=body_el,
        backdrop_tex=options.get("backdropTexture", "hbui/background-main"),
        vp=vp,
        overlays=[delete_modal],
        screen_key="storage_manage_world_screen",
    )


@pr.Component
def StorageConversionResultTemplate(
    categoryType="legacyWorlds",
    worldId=None,
    errorCode=None,
    onClose=None,
    onPlayNow=None,
    onBack=None,
    services=None,
    **options
):
    """Official Bedrock 1.26.71 `/storage/conversion-result/:type?/:worldId?` screen (`cLe`)."""
    services = resolve_template_services(services)
    vp = use_viewport()
    meta = resolve_storage_category_meta(categoryType or "legacyWorlds")
    eff_type = meta["type"]
    route_wid = _u(worldId) if worldId is not None else ""

    def _sync_route():
        suffix = ("/" + route_wid) if route_wid else ""
        services.navigate("/storage/conversion-result/%s%s" % (eff_type, suffix), replace=True)
        return None

    pr.use_effect(_sync_route, (eff_type, route_wid))

    has_error = errorCode is not None
    if not has_error:
        heading = "成功！"
        description = "你的世界已转换为副本。准备好开始游戏了吗？"
        primary_label = "立即游玩"
    elif errorCode == 1 or _u(errorCode) == "1" or _u(errorCode) == "insufficientDiskSpace":
        heading = "转换失败"
        description = "存储空间不足！请返回存储页面，删除未使用的内容（如世界模板或资源包）来释放空间。"
        primary_label = "好的"
    else:
        heading = "转换失败"
        description = "这个旧世界像一头倔强的骡子一样难搞。请稍后再试。"
        primary_label = "好的"

    def _handle_back():
        if callable(onClose):
            onClose()
            return
        if callable(onBack):
            onBack()
            return
        services.navigate("/storage/list/" + eff_type, replace=False)

    def _handle_primary():
        if has_error:
            _handle_back()
            return
        if callable(onPlayNow):
            onPlayNow()
            return
        services.navigate("/play/all", replace=False)

    use_navigation_stack(_handle_back)

    card_w = max(240.0, float(vp["safe_w"]) - 20.0)
    footer_btns = []
    if not has_error:
        footer_btns.append(
            OreButton(
                key="old-world-conversion-result-secondary-action",
                testId="old-world-conversion-result-secondary-action",
                label="关闭",
                role="secondary",
                onClick=_handle_back,
                style=pr.Style(flexGrow=1, flexShrink=1, flexBasis=0),
            )
        )
    footer_btns.append(
        OreButton(
            key="old-world-conversion-result-primary-action",
            testId="old-world-conversion-result-primary-action",
            label=primary_label,
            role="primary",
            onClick=_handle_primary,
            style=pr.Style(flexGrow=1, flexShrink=1, flexBasis=0),
        )
    )

    card_el = _build_centered_card(
        body_children=[
            OreText(content=heading, variant="row_title", color=palette_color("white")),
            OreText(
                content=description,
                variant="body_sans",
                letterSpacing=0.2,
                color=palette_color("white"),
                style=pr.Style(marginTop=8.0),
            ),
        ],
        footer_children=footer_btns,
        card_width=card_w,
        min_body_height=100.0,
        body_padding_x=8.0,
    )

    body_el = pr.Panel(
        style=pr.Style(
            width="100%",
            height="100%",
            paddingTop=4.0,
            alignItems=pr.AlignItems.center,
            flexDirection=pr.FlexDirection.column,
        ),
        children=card_el,
    )

    return _build_storage_screen_shell(
        title=options.get("title") or meta["title"],
        on_back=_handle_back,
        body_el=body_el,
        backdrop_tex=options.get("backdropTexture", "hbui/background-main"),
        vp=vp,
        screen_key="storage_conversion_result_screen",
    )


@pr.Component
def StorageManageOldWorldTemplate(
    categoryType="legacyWorlds",
    worldId=None,
    world=None,
    onBack=None,
    onConvert=None,
    converting=False,
    conversionProgress=0.0,
    services=None,
    **options
):
    """Official Bedrock 1.26.71 `/storage/manage/:type?/:worldId?` conversion prompt (`iLe`)."""
    services = resolve_template_services(services)
    vp = use_viewport()
    meta = resolve_storage_category_meta(categoryType or "legacyWorlds")
    eff_type = meta["type"]
    route_wid = _u(worldId) if worldId is not None else ""
    strict_lookup = bool(options.get("strictWorldId", False))

    converted_error, set_converted_error = pr.use_state(None)
    show_result, set_show_result = pr.use_state(False)
    local_converting, set_local_converting = pr.use_state(False)

    def _sync_route():
        if not show_result:
            suffix = ("/" + route_wid) if route_wid else ""
            services.navigate("/storage/manage/%s%s" % (eff_type, suffix), replace=True)
        return None

    pr.use_effect(_sync_route, (eff_type, route_wid, show_result))

    if show_result:
        return StorageConversionResultTemplate(
            categoryType=eff_type,
            worldId=route_wid,
            errorCode=converted_error,
            onClose=onBack if callable(onBack) else partial(set_show_result, False),
            onBack=onBack if callable(onBack) else partial(set_show_result, False),
            services=services,
            backdropTexture=options.get("backdropTexture", "hbui/background-main"),
        )

    world_info = _resolve_world_storage_info(
        worldId, world, services, strict_lookup=strict_lookup,
    )
    world_name = world_info["name"] if world_info else (route_wid or "未知世界")
    if eff_type == "retailLocalToPreviewWorlds":
        desc1 = "你需要将“%s”转换为预览版《Minecraft》才可以玩。" % world_name
    else:
        desc1 = "你需要将“%s”转换为最新版本的《Minecraft》才可以玩。" % world_name

    def _handle_back():
        if callable(onBack):
            onBack()
            return
        services.navigate("/storage/list/" + eff_type, replace=False)

    use_navigation_stack(_handle_back)

    def _handle_convert():
        if callable(onConvert):
            res = onConvert(eff_type, route_wid)
            if isinstance(res, dict) and res.get("finished"):
                set_converted_error(res.get("error"))
                set_show_result(True)
            else:
                set_local_converting(True)
            return
        if services.handles("vanillaStorageManagerCommandGroup", "convertWorld"):
            services.call("vanillaStorageManagerCommandGroup", "convertWorld", eff_type, route_wid)
        set_local_converting(True)

    card_w = max(240.0, float(vp["safe_w"]) - 20.0)
    card_el = _build_centered_card(
        body_children=[
            OreText(content="转换你的世界", variant="row_title", color=palette_color("white")),
            OreText(
                content=desc1,
                variant="body_sans",
                letterSpacing=0.2,
                color=palette_color("white"),
                style=pr.Style(marginTop=8.0),
            ),
            OreText(
                content="你的世界列表中会新增一个副本。",
                variant="body_sans",
                letterSpacing=0.2,
                color=palette_color("white"),
                style=pr.Style(marginTop=8.0),
            ),
        ],
        footer_children=[
            OreButton(
                key="manage-old-world-storage-secondary-action",
                testId="manage-old-world-storage-secondary-action",
                label="取消",
                role="secondary",
                onClick=_handle_back,
                style=pr.Style(flexGrow=1, flexShrink=1, flexBasis=0),
            ),
            OreButton(
                key="manage-old-world-storage-primary-action",
                testId="manage-old-world-storage-primary-action",
                label="转换",
                role="primary",
                onClick=_handle_convert,
                style=pr.Style(flexGrow=1, flexShrink=1, flexBasis=0),
            ),
        ],
        card_width=card_w,
        min_body_height=100.0,
        body_padding_x=8.0,
    )

    progress_modal = None
    if bool(converting) or local_converting:
        use_spinner = eff_type == "retailLocalToPreviewWorlds"
        pct_ratio = max(0.0, min(1.0, float(conversionProgress)))
        pct_int = int(round(pct_ratio * 100.0))
        if use_spinner:
            progress_section = pr.Panel(
                style=pr.Style(
                    width="100%",
                    paddingVertical=20.0,
                    alignItems=pr.AlignItems.center,
                    justifyContent=pr.JustifyContent.center,
                    flexShrink=0,
                ),
                children=OreSpinner(size=16.0),
            )
        else:
            bar_children = [
                pr.Image(
                    color=rgba_to_color(_PROGRESS_BEVEL_TOP),
                    style=pr.Style(position=pr.Position.absolute, left=0.5, right=0.5, top=0.0, height=0.5, zIndex=1),
                ),
                pr.Image(
                    color=rgba_to_color(_PROGRESS_BEVEL_LIGHT),
                    style=pr.Style(position=pr.Position.absolute, left=0.5, right=0.0, bottom=0.0, height=0.5, zIndex=1),
                ),
                pr.Image(
                    color=rgba_to_color(_PROGRESS_BEVEL_LEFT),
                    style=pr.Style(position=pr.Position.absolute, left=0.0, top=0.0, width=0.5, height=1.5, zIndex=1),
                ),
                pr.Image(
                    color=rgba_to_color(_PROGRESS_BEVEL_BL),
                    style=pr.Style(position=pr.Position.absolute, left=0.0, bottom=0.0, width=0.5, height=0.5, zIndex=1),
                ),
                pr.Image(
                    color=rgba_to_color(_PROGRESS_BEVEL_LEFT),
                    style=pr.Style(position=pr.Position.absolute, right=0.0, top=0.0, width=0.5, height=0.5, zIndex=1),
                ),
                pr.Image(
                    color=rgba_to_color(_PROGRESS_BEVEL_LIGHT),
                    style=pr.Style(position=pr.Position.absolute, right=0.0, top=0.5, bottom=0.5, width=0.5, zIndex=1),
                ),
            ]
            if pct_int > 0:
                bar_children.append(
                    pr.Image(
                        color=rgba_to_color(_PROGRESS_FILL_BLUE),
                        style=pr.Style(
                            position=pr.Position.absolute,
                            left=0.0,
                            top=0.0,
                            bottom=0.0,
                            width="%d%%" % pct_int,
                            zIndex=2,
                        ),
                    )
                )
            progress_section = pr.Panel(
                style=pr.Style(
                    width="100%",
                    paddingHorizontal=12.0,
                    paddingTop=12.0,
                    paddingBottom=12.0,
                    flexDirection=pr.FlexDirection.column,
                    alignItems=pr.AlignItems.center,
                    flexShrink=0,
                ),
                children=[
                    pr.Panel(
                        style=pr.Style(width="100%", height=2.0, flexShrink=0),
                        children=bar_children,
                    ),
                    OreText(
                        content="%d%%" % pct_int,
                        variant="body_sans",
                        letterSpacing=0.2,
                        color=palette_color("white"),
                        align=pr.TextAlignment.center,
                        style=pr.Style(marginTop=4.0),
                    ),
                ],
            )
        progress_modal = OreModal(
            key="old_world_conversion_modal",
            open=True,
            title="正在转换世界",
            hideCloseButton=True,
            closeOnScrim=False,
            width=238.0,
            bodyPadding=(0.0, 0.0, 0.0),
            children=pr.Panel(
                style=pr.Style(width="100%", flexDirection=pr.FlexDirection.column, alignItems=pr.AlignItems.center),
                children=[
                    pr.Panel(
                        style=pr.Style(
                            width="100%",
                            paddingHorizontal=8.0,
                            paddingTop=9.0,
                            paddingBottom=8.0,
                            alignItems=pr.AlignItems.center,
                            flexShrink=0,
                        ),
                        children=OreText(
                            content="请稍等……",
                            variant="body_sans",
                            letterSpacing=0.2,
                            color=palette_color("white"),
                            align=pr.TextAlignment.center,
                        ),
                    ),
                    progress_section,
                ],
            ),
        )

    body_el = pr.Panel(
        style=pr.Style(
            width="100%",
            height="100%",
            paddingTop=4.0,
            alignItems=pr.AlignItems.center,
            flexDirection=pr.FlexDirection.column,
        ),
        children=card_el,
    )

    return _build_storage_screen_shell(
        title=options.get("title") or meta["title"],
        on_back=_handle_back,
        body_el=body_el,
        backdrop_tex=options.get("backdropTexture", "hbui/background-main"),
        vp=vp,
        overlays=[progress_modal],
        screen_key="storage_manage_old_world_screen",
    )
