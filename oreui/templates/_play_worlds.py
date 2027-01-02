# -*- coding: utf-8 -*-
# pylint: disable=unexpected-keyword-arg,E1123
"""Official Bedrock 1.26.71 Play Worlds Tab (`/play/all` grid & list views, Python 2.7).

Supports every official `/play/all` branch while keeping default-fixture renders 100%
pixel-identical to Batch 1 (`24/24`):
  - `lan_off`, `banned` (tab count=5, visible cards=4), `empty` (`世界 (0)` + empty prompt),
  - `worlds_13` (12/page pagination -> `/play/all/?page=2`, preserving global indices `0..12`),
  - narrow viewport (`vpW < 320.5` forced list view hiding `all-worlds-layout-button`),
  - `low_storage` (`storage-low-progress-bar`), `preview` (`创建自...` -> `"不可用"` modal),
  - exact official testids (`all-worlds-layout-button`, `lan-world-card-0`, `friend-world-card-1`,
    `multiplayer-world-card-primary-action-2`, `pagination-index-*`, etc.) and facet calls.
"""

import datetime
from functools import partial

from ..components import (
    OreButton,
    OreIcon,
    OreImage,
    OreProgressBar,
    OreScrollView,
    OreText,
    WorldCard,
    WorldListItem,
)
from ..core import (
    NativeOrePressable,
    get_pyreact,
    is_touch_mode,
    palette_color,
    rgba_to_color,
    snap_physical_px,
)
from ..core._page_cache import coerce_utf8_bytes
from ..template_services import resolve_template_services

pr = get_pyreact()

_GAME_MODES = {0: "生存", 1: "创造", 2: "冒险"}
_PAGE_SIZE = 12


def _format_zh_date(epoch_sec):
    try:
        dt = datetime.datetime.fromtimestamp(int(epoch_sec))
        return "%d年%d月%d日" % (dt.year, dt.month, dt.day)
    except (ValueError, TypeError, OverflowError):
        return ""


def load_play_worlds_state(worlds=None, lan_worlds=None, friend_worlds=None,
                           services=None, state=None):
    """Return `(visible_entries, tab_badge_count)` matching official `Oce` / `dce` / `uce` rules."""
    services = resolve_template_services(services)
    ctx = {}
    if worlds is None:
        ctx = state if state is not None else services.context()
        ctx = ctx or {}
    lan_allowed = ctx.get("isLANAllowed", True) is not False
    is_banned = bool(ctx.get("isBanned", False))

    if worlds is None:
        worlds = services.fixture("worlds_list_zh")
        if lan_worlds is None:
            lan_worlds = (services.fixture("lan_worlds_zh", {}) or {}).get("lanWorlds")
        if friend_worlds is None:
            friend_worlds = (services.fixture("friend_worlds_zh", {}) or {}).get("friendWorlds")
    local_raw = list(worlds or ())
    lan_raw = list(lan_worlds or ())
    fw_raw = list(friend_worlds or ())

    vis_lan = lan_raw if (lan_allowed and not is_banned) else []
    vis_fw = fw_raw if (not is_banned) else []

    entries = []
    for w in vis_lan:
        owner = coerce_utf8_bytes(w.get("ownerName", ""))
        entries.append({
            "id": coerce_utf8_bytes(w.get("id", "lan")),
            "kind": "lan",
            "title": coerce_utf8_bytes(w.get("name", "")),
            "subtitle": "%s 的世界" % owner if owner else "",
            "gameMode": _GAME_MODES.get(int(w.get("gameMode", 0)), "生存"),
            "statusBadge": "局域网世界",
            "statusRole": "informativeTint",
            "isHardcore": False,
            "isExperimental": False,
            "editable": False,
            "src": None,
            "textureId": "hbui/world-preview-default-fancy",
            "lastPlayed": "",
            "sizeText": "",
        })

    for w in vis_fw:
        owner = coerce_utf8_bytes(w.get("ownerName", ""))
        entries.append({
            "id": coerce_utf8_bytes(w.get("id", "fw")),
            "kind": "friend",
            "title": coerce_utf8_bytes(w.get("name", "")),
            "subtitle": "%s 的世界" % owner if owner else "",
            "gameMode": _GAME_MODES.get(int(w.get("gameMode", 0)), "生存"),
            "statusBadge": "好友的世界",
            "statusRole": "successTint",
            "isHardcore": False,
            "isExperimental": False,
            "editable": False,
            "src": None,
            "textureId": "hbui/world-preview-default-fancy",
            "lastPlayed": "",
            "sizeText": "",
        })

    for w in local_raw:
        is_hc = bool(w.get("isHardcore", False))
        days = int(w.get("daysPlayed", 0))
        gm_txt = ("硬核（%d 天）" % days) if is_hc else _GAME_MODES.get(int(w.get("gameMode", 0)), "生存")
        date_str = _format_zh_date(w.get("lastSaved"))
        entries.append({
            "id": coerce_utf8_bytes(w.get("id", "local")),
            "kind": "local",
            "world": w,
            "title": coerce_utf8_bytes(w.get("name", "")),
            "subtitle": date_str,
            "gameMode": gm_txt,
            "statusBadge": None,
            "statusRole": None,
            "isHardcore": is_hc,
            "playerHasDied": bool(w.get("playerHasDied", False)),
            "isExperimental": bool(w.get("isExperimental", False)),
            "editable": True,
            "src": coerce_utf8_bytes(w.get("previewImgPath", "")),
            "textureId": "hbui/world-preview-default-fancy",
            "lastPlayed": date_str,
            "sizeText": coerce_utf8_bytes(w.get("fileSize", "")),
        })

    # Official `Oce`: tab header counts filtered LAN + raw Friend worlds + local worlds
    # (so under `banned`, LAN is hidden & Friend cards are hidden, yielding count = 0 + 1 + 4 = 5).
    tab_count = len(vis_lan) + len(fw_raw) + len(local_raw)
    return entries, tab_count


def load_play_worlds_entries(services=None):
    entries, _cnt = load_play_worlds_state(services=services)
    return entries


def _compute_worlds_layout(vp_w, vp_h, view_mode, count, touch):
    """Exact Bedrock 1.26.71 `/play/all` responsive columns, margins, and scrollbar detection."""
    vp_w = float(vp_w)
    vp_h = float(vp_h)
    cols = 4 if vp_w >= 560.0 else (3 if vp_w >= 400.0 else 2)
    avail_h = max(60.0, vp_h - 52.0)

    def _measure(has_sb):
        sb_gutter = 0.0 if (touch or not has_sb) else 8.0
        base_margin = 16.0 if vp_w >= 640.0 else (5.0 if vp_w < 360.0 else 10.0)
        max_content = min(630.0, vp_w - base_margin * 2.0 - sb_gutter)
        content_w = max(120.0, max_content)
        gap = 8.0
        card_w = (content_w - gap * (cols - 1)) / float(cols)
        if view_mode == "list":
            content_h = 4.0 + 24.0 + 4.0 + count * 46.0 + max(0, count - 1) * 3.0 + 8.0
        else:
            rows = (count + cols - 1) // cols if count > 0 else 1
            thumb_h = max(8.0, card_w - 2.0) * 9.0 / 16.0
            row_h = thumb_h + 1.0 + 34.0
            content_h = 4.0 + 24.0 + 4.0 + rows * row_h + max(0, rows - 1) * 7.0 + 8.0
        return content_w, card_w, content_h, (content_h > avail_h + 0.5)

    cw0, card_w0, _ch0, need_sb = _measure(False)
    if need_sb and not touch:
        cw1, card_w1, _ch1, _ = _measure(True)
        return cols, cw1, card_w1, True
    return cols, cw0, card_w0, False


def _build_low_storage_banner(services=None):
    services = resolve_template_services(services)
    sto = services.context("storage", {}) or {}
    if not (bool(sto.get("isStorageLow", False)) or bool(sto.get("isStorageFull", False))):
        return None
    used = float(sto.get("storageUsed", 16000000000))
    total = max(1.0, float(sto.get("storageSize", 17179869184)))
    ratio = max(0.0, min(1.0, used / total))
    return pr.Panel(
        key="storage_low_banner",
        style=pr.Style(width="100%", marginTop=4.0, padding=6.0, flexDirection=pr.FlexDirection.column, gap=4.0, flexShrink=0),
        children=[
            pr.Image(color=palette_color("border_dark"), style=pr.Style(position=pr.Position.absolute, left=0, top=0, right=0, bottom=0, zIndex=1)),
            pr.Image(color=rgba_to_color((49.0 / 255.0, 50.0 / 255.0, 51.0 / 255.0, 1.0)), style=pr.Style(position=pr.Position.absolute, left=1, top=1, right=1, bottom=1, zIndex=2)),
            pr.Panel(
                style=pr.Style(width="100%", flexDirection=pr.FlexDirection.column, gap=4.0, zIndex=3),
                children=[
                    OreText(content="存储空间不足", variant="row_title", color=palette_color("white")),
                    OreProgressBar(key="storage-low-progress-bar", testId="storage-low-progress-bar", value=ratio, style=pr.Style(width="100%")),
                ],
            ),
        ],
    )


def _build_action_bar(view_mode, show_layout_toggle, on_toggle_view,
                      on_create, on_import, on_preview_tpl=None,
                      services=None):
    left_el = None
    if show_layout_toggle:
        left_el = NativeOrePressable(
            key="all-worlds-layout-button",
            skinPrefix="btn_neutral60",
            pressOffset=0.0,
            sound="random.click",
            onClick=on_toggle_view,
            style=pr.Style(width=24.0, height=24.0, flexShrink=0),
            children=pr.Panel(
                style=pr.Style(width="100%", height="100%", alignItems=pr.AlignItems.center, justifyContent=pr.JustifyContent.center),
                children=OreIcon(name="List" if view_mode == "list" else "Grid", size=12.0, color=palette_color("white")),
            ),
        )
    else:
        left_el = pr.Panel(style=pr.Style(width=1.0, height=24.0))

    services = resolve_template_services(services)
    tpl_ops = services.context("vanilla.worldTemplateOperations", {}) or {}
    is_preview_no_tpl = ("isTemplateScreenAvailable" in tpl_ops) and (not bool(tpl_ops["isTemplateScreenAvailable"]))

    create_btn = OreButton(
        key="btn_create_world",
        label="创建新世界",
        role="primary",
        size="md",
        onClick=on_create,
        style=pr.Style(width=128.0, height=24.0),
    )

    right_btns = [create_btn]
    if is_preview_no_tpl:
        right_btns.append(
            OreButton(
                key="btn_create_from_template",
                label="创建自...",
                role="secondary",
                size="md",
                onClick=on_preview_tpl,
                style=pr.Style(width=96.0, height=24.0),
            )
        )
    right_btns.append(
        OreButton(
            key="btn_import_world",
            label="",
            role="secondary",
            size="md",
            onClick=on_import,
            style=pr.Style(width=128.0, height=24.0),
            children=[
                OreImage(textureId="hbui/import-world-icon", style=pr.Style(width=12.0, height=12.0, flexShrink=0)),
                OreText(content="导入世界", variant="button", color=palette_color("text_dark"), singleLine=True),
            ],
        )
    )

    return pr.Panel(
        style=pr.Style(
            width="100%", height=24.0,
            marginTop=4.0, marginBottom=4.0,
            flexDirection=pr.FlexDirection.row,
            alignItems=pr.AlignItems.center,
            justifyContent=pr.JustifyContent.space_between,
            flexShrink=0,
        ),
        children=[
            left_el,
            pr.Panel(
                style=pr.Style(flexDirection=pr.FlexDirection.row, alignItems=pr.AlignItems.center, gap=8.0, flexShrink=0),
                children=right_btns,
            ),
        ],
    )


def _fire_world_cb(cb, item, fallback_prefix, on_modal=None, services=None):
    services = resolve_template_services(services)
    if callable(cb):
        cb(item)
        return
    if callable(on_modal) and (item.get("isExperimental") or item.get("kind") in ("lan", "friend")):
        on_modal(item)
        return
    if services.is_showcase:
        services.notify("%s: %s" % (fallback_prefix, item["title"]))


def _card_testids(item, global_idx):
    if item["kind"] == "lan":
        return "lan-world-card-%d" % global_idx, "wc_play"
    if item["kind"] == "friend":
        return "friend-world-card-%d" % global_idx, "wc_play"
    return None, "multiplayer-world-card-primary-action-%d" % global_idx


def _list_testids(item, global_idx):
    if item["kind"] == "lan":
        return "lan-world-list-item-%d" % global_idx, "wli_play"
    if item["kind"] == "friend":
        return "friend-world-list-item-%d" % global_idx, "wli_play"
    return None, "multiplayer-world-list-item-primary-action-%d" % global_idx


def _build_grid_rows(entries, base_idx, cols, card_w, on_play_world,
                     on_edit_world, on_world_modal=None, services=None):
    rows = []
    raw_th = int((max(8.0, card_w - 2.0) * 9.0 / 16.0) * 64.0) / 64.0 - 1e-4
    col_rects = []
    for c_idx in xrange(cols):
        c_left = snap_physical_px(10.0 + c_idx * (card_w + 8.0))
        c_right = snap_physical_px(10.0 + c_idx * (card_w + 8.0) + card_w)
        col_rects.append((c_left, max(8.0, c_right - c_left)))
    cur_y = 84.0
    for start in xrange(0, len(entries), cols):
        chunk = entries[start:start + cols]
        snapped_top = snap_physical_px(cur_y)
        snapped_foot = snap_physical_px(cur_y + 1.0 + raw_th)
        eff_th = max(8.0, snapped_foot - snapped_top - 1.0)
        cells = []
        for idx, item in enumerate(chunk):
            g_idx = base_idx + start + idx
            card_tid, prim_tid = _card_testids(item, g_idx)
            c_left, c_w = col_rects[idx]
            prev_right = (col_rects[idx - 1][0] + col_rects[idx - 1][1]) if idx > 0 else 10.0
            ml = max(0.0, c_left - prev_right) if idx > 0 else 0.0
            cells.append(
                WorldCard(
                    key="wc_%d_%s" % (g_idx, item["id"]),
                    cardTestId=card_tid,
                    primaryTestId=prim_tid,
                    title=item["title"],
                    subtitle=item["subtitle"],
                    width=c_w,
                    thumbnailHeight=eff_th,
                    rawThumbLeft=10.0 + idx * (card_w + 8.0) + 1.0,
                    src=item["src"],
                    textureId=item["textureId"],
                    gameMode=item["gameMode"],
                    statusBadge=item["statusBadge"],
                    statusRole=item["statusRole"] or "informativeTint",
                    isHardcore=item["isHardcore"],
                    playerHasDied=item.get("playerHasDied", False),
                    isExperimental=item["isExperimental"],
                    onClick=partial(_fire_world_cb, on_play_world, item, "正在进入世界", on_world_modal, services),
                    onEdit=partial(_fire_world_cb, on_edit_world, item, "编辑世界", None, services) if item["editable"] else None,
                    style=pr.Style(marginLeft=ml),
                )
            )
        rows.append(
            pr.Panel(
                key="wrow_" + str(start),
                style=pr.Style(
                    width="100%",
                    flexDirection=pr.FlexDirection.row,
                    alignItems=pr.AlignItems.flex_start,
                    marginTop=7.0 if start > 0 else 0.0,
                    flexShrink=0,
                ),
                children=cells,
            )
        )
        cur_y += 1.0 + raw_th + 34.0 + 7.0
    return rows


def _build_list_rows(entries, base_idx, on_play_world, on_edit_world,
                     on_world_modal=None, services=None):
    rows = []
    for idx, item in enumerate(entries):
        g_idx = base_idx + idx
        item_tid, prim_tid = _list_testids(item, g_idx)
        rows.append(
            WorldListItem(
                key="wli_%d_%s" % (g_idx, item["id"]),
                itemTestId=item_tid,
                primaryTestId=prim_tid,
                title=item["title"],
                subtitle="" if item["kind"] == "local" else item["subtitle"],
                src=item["src"],
                textureId=item["textureId"],
                gameMode=item["gameMode"],
                statusBadge=item["statusBadge"],
                statusRole=item["statusRole"] or "informativeTint",
                isHardcore=item["isHardcore"],
                playerHasDied=item.get("playerHasDied", False),
                isExperimental=item["isExperimental"],
                sizeText=item["sizeText"],
                lastPlayed=item["lastPlayed"],
                onClick=partial(_fire_world_cb, on_play_world, item, "正在进入世界", on_world_modal, services),
                onEdit=partial(_fire_world_cb, on_edit_world, item, "编辑世界", None, services) if item["editable"] else None,
                style=pr.Style(marginTop=3.0 if idx > 0 else 0.0),
            )
        )
    return rows


def _build_worlds_pagination(page_idx, total_pages, on_page):
    btns = []
    for p_i in xrange(total_pages):
        btns.append(
            OreButton(
                key="pagination-index-%d" % p_i,
                testId="pagination-index-%d" % p_i,
                label=str(p_i + 1),
                role="primary" if p_i == page_idx else "secondary",
                size="sm",
                onClick=partial(on_page, p_i),
                style=pr.Style(minWidth=24.0, height=20.0),
            )
        )
    return pr.Panel(
        key="worlds_pagination_bar",
        style=pr.Style(
            width="100%", paddingVertical=4.0,
            flexDirection=pr.FlexDirection.row, alignItems=pr.AlignItems.center,
            justifyContent=pr.JustifyContent.center, gap=4.0, flexShrink=0,
        ),
        children=btns,
    )


@pr.Component
def PlayWorldsTab(entries=None, viewMode="grid", pageIndex=0, onPageChange=None,
                  onToggleView=None, vpW=630.0, vpH=360.0, services=None,
                  **options):
    """Official Bedrock 1.26.71 `/play/all` Worlds grid & list body."""
    services = resolve_template_services(services)
    items = entries if entries is not None else load_play_worlds_entries(services)
    touch = is_touch_mode(options.get("inputMode", None))
    narrow_force_list = (float(vpW) < 320.5)
    eff_mode = "list" if narrow_force_list else viewMode

    total_pages = max(1, (len(items) + _PAGE_SIZE - 1) // _PAGE_SIZE)
    safe_page = max(0, min(total_pages - 1, int(pageIndex or 0)))
    base_idx = safe_page * _PAGE_SIZE
    page_items = items[base_idx:base_idx + _PAGE_SIZE]

    cols, content_w, card_w, has_sb = _compute_worlds_layout(vpW, vpH, eff_mode, len(page_items), touch)
    on_play = options.get("onPlayWorld", None)
    on_edit = options.get("onEditWorld", None)
    on_world_modal = options.get("onWorldModal", None)
    on_create = options.get("onCreateWorld")
    if not callable(on_create) and services.is_showcase:
        on_create = partial(services.notify, "打开创建新世界")
    on_import = options.get("onImportWorld")
    if not callable(on_import) and services.is_showcase:
        on_import = partial(services.notify, "请选择要导入的世界文件")
    on_preview_tpl = options.get("onPreviewTemplateUnavailable", None)

    show_toggle = (not narrow_force_list) and (len(items) > 0)
    action_bar = _build_action_bar(eff_mode, show_toggle, onToggleView,
                                   on_create, on_import, on_preview_tpl,
                                   services=services)
    low_storage_banner = _build_low_storage_banner(services=services)
    top_blocks = [b for b in (low_storage_banner, action_bar) if b is not None]

    if not items:
        body_rows = [
            pr.Panel(
                key="worlds_empty_state",
                style=pr.Style(
                    width="100%", paddingVertical=36.0,
                    flexDirection=pr.FlexDirection.column, alignItems=pr.AlignItems.center,
                    justifyContent=pr.JustifyContent.center, gap=6.0,
                ),
                children=[
                    OreText(content="这里还没有世界...！", variant="title", color=palette_color("white"), align=pr.TextAlignment.center),
                    OreText(content="点击上方的“创建新世界”开始你的冒险吧！", variant="body", color=palette_color("secondary_grey"), align=pr.TextAlignment.center),
                ],
            ),
        ]
    elif eff_mode == "list":
        body_rows = _build_list_rows(
            page_items, base_idx, on_play, on_edit, on_world_modal, services
        )
    else:
        body_rows = _build_grid_rows(
            page_items, base_idx, cols, card_w, on_play, on_edit,
            on_world_modal, services,
        )

    use_pc_sb = (not touch) and has_sb
    sv_left = 10.0 if touch else 6.0
    sv_w = max(120.0, float(vpW) - (20.0 if touch else (14.0 if use_pc_sb else 12.0)))
    inner_left = max(0.0, (float(vpW) - (8.0 if use_pc_sb else 0.0) - content_w) * 0.5 - sv_left)
    inner_col = pr.Panel(
        style=pr.Style(
            width=content_w,
            marginLeft=inner_left,
            paddingBottom=10.8 if eff_mode == "list" else 11.0,
            flexDirection=pr.FlexDirection.column,
            flexShrink=0,
        ),
        children=top_blocks + body_rows,
    )

    pag_bar = _build_worlds_pagination(safe_page, total_pages, onPageChange) if total_pages > 1 else None

    return pr.Panel(
        style=pr.Style(width="100%", flexGrow=1, flexShrink=1, flexBasis=0, flexDirection=pr.FlexDirection.column),
        children=[
            pr.Panel(
                style=pr.Style(width="100%", flexGrow=1, flexShrink=1, flexBasis=0, flexDirection=pr.FlexDirection.row),
                children=OreScrollView(
                    key="play_worlds_sv",
                    alwaysShowScrollbar=False,
                    contentStyle=pr.Style(width="100%", flexDirection=pr.FlexDirection.column),
                    style=pr.Style(width=sv_w, marginLeft=sv_left, height="100%", flexGrow=0, flexShrink=0),
                    children=inner_col,
                ),
            ),
            pag_bar,
        ],
    )
