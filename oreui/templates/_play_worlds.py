# -*- coding: utf-8 -*-
# pylint: disable=unexpected-keyword-arg,E1123
"""Official Bedrock 1.26.71 Play Worlds Tab (`/play/all` grid & list views, Python 2.7)."""

import datetime
from functools import partial

from ..components import (
    OreButton,
    OreIcon,
    OreImage,
    OreScrollView,
    WorldCard,
    WorldListItem,
)
from ..core import (
    NativeOrePressable,
    get_pyreact,
    is_touch_mode,
    palette_color,
    queue_snackbar,
    snap_physical_px,
)
from ..core._page_cache import coerce_utf8_bytes
from ..tokens.harness_fixtures import get_fixture

pr = get_pyreact()

_GAME_MODES = {0: "生存", 1: "创造", 2: "冒险"}


def _format_zh_date(epoch_sec):
    try:
        dt = datetime.datetime.fromtimestamp(int(epoch_sec))
        return "%d年%d月%d日" % (dt.year, dt.month, dt.day)
    except (ValueError, TypeError, OverflowError):
        return ""


def load_play_worlds_entries():
    """Return ordered Play Worlds items matching Bedrock 1.26.71 `/play/all` (LAN -> Friend -> Local)."""
    entries = []
    lan_data = get_fixture("lan_worlds_zh") or {}
    for w in (lan_data.get("lanWorlds") or ()):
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

    fw_data = get_fixture("friend_worlds_zh") or {}
    for w in (fw_data.get("friendWorlds") or ()):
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

    for w in (get_fixture("worlds_list_zh") or ()):
        is_hc = bool(w.get("isHardcore", False))
        days = int(w.get("daysPlayed", 0))
        gm_txt = ("硬核（%d 天）" % days) if is_hc else _GAME_MODES.get(int(w.get("gameMode", 0)), "生存")
        date_str = _format_zh_date(w.get("lastSaved"))
        entries.append({
            "id": coerce_utf8_bytes(w.get("id", "local")),
            "kind": "local",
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
            rows = (count + cols - 1) // cols
            thumb_h = max(8.0, card_w - 2.0) * 9.0 / 16.0
            row_h = thumb_h + 1.0 + 34.0
            content_h = 4.0 + 24.0 + 4.0 + rows * row_h + max(0, rows - 1) * 7.0 + 8.0
        return content_w, card_w, content_h, (content_h > avail_h + 0.5)

    cw0, card_w0, _ch0, need_sb = _measure(False)
    if need_sb and not touch:
        cw1, card_w1, _ch1, _ = _measure(True)
        return cols, cw1, card_w1, True
    return cols, cw0, card_w0, False


def _build_action_bar(view_mode, on_toggle_view, on_create, on_import):
    toggle_btn = NativeOrePressable(
        key="worlds_layout_toggle",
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

    from ..components.typography import OreText
    import_btn = OreButton(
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

    create_btn = OreButton(
        key="btn_create_world",
        label="创建新世界",
        role="primary",
        size="md",
        onClick=on_create,
        style=pr.Style(width=128.0, height=24.0),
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
            toggle_btn,
            pr.Panel(
                style=pr.Style(flexDirection=pr.FlexDirection.row, alignItems=pr.AlignItems.center, gap=8.0, flexShrink=0),
                children=[create_btn, import_btn],
            ),
        ],
    )


def _fire_world_cb(cb, item, fallback_prefix, on_modal=None):
    if callable(cb):
        cb(item["id"])
        return
    if callable(on_modal) and (item.get("isExperimental") or item.get("kind") in ("lan", "friend")):
        on_modal(item)
        return
    queue_snackbar("%s: %s" % (fallback_prefix, item["title"]))


def _build_grid_rows(entries, cols, card_w, on_play_world, on_edit_world, on_world_modal=None):
    rows = []
    # Match Blink's 1/64px subpixel layout unit and cumulative edge snapping per row & column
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
            c_left, c_w = col_rects[idx]
            prev_right = (col_rects[idx - 1][0] + col_rects[idx - 1][1]) if idx > 0 else 10.0
            ml = max(0.0, c_left - prev_right) if idx > 0 else 0.0
            cells.append(
                WorldCard(
                    key="wc_" + item["id"],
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
                    onClick=partial(_fire_world_cb, on_play_world, item, "正在进入世界", on_world_modal),
                    onEdit=partial(_fire_world_cb, on_edit_world, item, "编辑世界") if item["editable"] else None,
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


def _build_list_rows(entries, on_play_world, on_edit_world, on_world_modal=None):
    rows = []
    for idx, item in enumerate(entries):
        rows.append(
            WorldListItem(
                key="wli_" + item["id"],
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
                onClick=partial(_fire_world_cb, on_play_world, item, "正在进入世界", on_world_modal),
                onEdit=partial(_fire_world_cb, on_edit_world, item, "编辑世界") if item["editable"] else None,
                style=pr.Style(marginTop=3.0 if idx > 0 else 0.0),
            )
        )
    return rows


@pr.Component
def PlayWorldsTab(entries=None, viewMode="grid", onToggleView=None, vpW=630.0, vpH=360.0, **options):
    """Official Bedrock 1.26.71 `/play/all` Worlds grid & list body."""
    items = entries if entries is not None else load_play_worlds_entries()
    touch = is_touch_mode(options.get("inputMode", None))
    cols, content_w, card_w, has_sb = _compute_worlds_layout(vpW, vpH, viewMode, len(items), touch)
    on_play = options.get("onPlayWorld", None)
    on_edit = options.get("onEditWorld", None)
    on_world_modal = options.get("onWorldModal", None)
    on_create = options.get("onCreateWorld", None) or partial(queue_snackbar, "打开创建新世界")
    on_import = options.get("onImportWorld", None) or partial(queue_snackbar, "请选择要导入的世界文件")

    action_bar = _build_action_bar(viewMode, onToggleView, on_create, on_import)
    if viewMode == "list":
        body_rows = _build_list_rows(items, on_play, on_edit, on_world_modal)
    else:
        body_rows = _build_grid_rows(items, cols, card_w, on_play, on_edit, on_world_modal)

    use_pc_sb = (not touch) and has_sb
    sv_left = 10.0 if touch else 6.0
    sv_w = max(120.0, float(vpW) - (20.0 if touch else (14.0 if use_pc_sb else 12.0)))
    inner_left = max(0.0, (float(vpW) - (8.0 if use_pc_sb else 0.0) - content_w) * 0.5 - sv_left)
    inner_col = pr.Panel(
        style=pr.Style(
            width=content_w,
            marginLeft=inner_left,
            paddingBottom=10.8 if viewMode == "list" else 11.0,
            flexDirection=pr.FlexDirection.column,
            flexShrink=0,
        ),
        children=[action_bar] + body_rows,
    )

    return pr.Panel(
        style=pr.Style(width="100%", flexGrow=1, flexShrink=1, flexBasis=0, flexDirection=pr.FlexDirection.row),
        children=OreScrollView(
            key="play_worlds_sv",
            alwaysShowScrollbar=False,
            contentStyle=pr.Style(width="100%", flexDirection=pr.FlexDirection.column),
            style=pr.Style(width=sv_w, marginLeft=sv_left, height="100%", flexGrow=0, flexShrink=0),
            children=inner_col,
        ),
    )
