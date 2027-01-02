# -*- coding: utf-8 -*-
# pylint: disable=unexpected-keyword-arg,E1123
"""Official Bedrock 1.26.71 Dual-Mode 19-Tab `Settings` Screen (`oreui/templates/settings_screen.py`, Python 2.7).

Data-driven over `settings_main_zh` (`inGame=False`, 15 tabs) & `settings_ingame_zh` (`inGame=True`,
4 World tabs + 15 tabs), honoring exact Official item states (`0=enabled, 1=disabled, 2=hidden`),
`confirmationRequests` modals, `KeybindRow` pairs, `ControlModePreview`, `StorageGauge`,
`GamertagCard`, `BuildInfoRow`, `GammaCalibrationBar` sub-page, `LanguageOptionRow`, and
`OrePageCache` (`maxCached=8`, `< 30ms` cached tab switch).
"""

from functools import partial
import re

from ..components import (
    BuildInfoRow,
    GammaCalibrationBar,
    HardcoreSwitch,
    KeybindRow,
    OreButton,
    OreCaption,
    OreConfirmModal,
    OreHeading,
    OreNavigationBar,
    OreOptionPanel,
    OreRadio,
    OreResponsiveChoice,
    OreSegmentedControl,
    OreSideMenu,
    OreSlider,
    OreSnackbarHost,
    OreSwitch,
    OreText,
    OreTextField,
    OreTextFieldWithButton,
    OreToastHost,
    OreTwoColumnLayout,
)
from ..components.button import inline_label_width
from ..core import (
    OreSubpageSlideOverlay,
    get_notification_duration_preset,
    get_pyreact,
    set_notification_duration_preset,
    use_navigation_stack,
)
from ..core._image import OreImage
from ..core._page_cache import (
    coerce_utf8_bytes,
    is_page_cache_incremental_preload,
    register_page_cache_prewarm_hook,
    wrap_cached_row,
)
from ..core._protocol_visuals import OreAssetImage, cover_texture
from ..core._skins import skin_image
from ..core.metrics import (
    get_gui_scale,
    get_oracle_backdrop,
    get_screen_animations_preference,
    get_viewport_size,
    is_oracle_mode,
    set_animations_enabled,
    snap_physical_px,
    use_viewport,
)
from ..core.theme import palette_color
from ..core.pyreact_bridge import safe_use_event
from ..tokens.assets_catalog import get_texture_path
from ..template_services import resolve_template_services
from ..tokens.icons import SETTINGS_TAB_ICONS
from ..tokens.spacing import BREAKPOINTS
from ..tokens.typography import OreFont

pr = get_pyreact()

_TAB_ALIASES = {
    "keyboard_and_mouse": "keyboard-and-mouse",
    "keyboard": "keyboard-and-mouse",
    "resources": "global_resources",
    "subscriptions": "view_subscriptions",
}

_TOUCH_PREVIEWS = {0: "joystick", 1: "crosshair", 2: "dpad"}

_SAVE_ICON = "hbui/local-save-settings-white"
_EXTERNAL_ICON = "hbui/external-link-settings-white"

_INFO_ICON = "hbui/information_0_5x_icon-6cc07a7ab6a0907b55601c569aedcb4f"


def _clone_settings_data(in_game, settings_data=None, services=None):
    services = resolve_template_services(services)
    if settings_data is None:
        fixture_name = "settings_ingame_zh" if in_game else "settings_main_zh"
        raw = services.fixture(fixture_name, {}) or {}
    else:
        raw = settings_data or {}
    return {
        "groupInfo": raw.get("groupInfo") or {},
        "groups": raw.get("groups") or {},
        "booleans": dict((k, dict(v)) for k, v in (raw.get("booleans") or {}).items()),
        "numbers": dict((k, dict(v)) for k, v in (raw.get("numbers") or {}).items()),
        "options": dict((k, dict(v)) for k, v in (raw.get("options") or {}).items()),
        "strings": dict((k, dict(v)) for k, v in (raw.get("strings") or {}).items()),
        "actions": dict((k, dict(v)) for k, v in (raw.get("actions") or {}).items()),
        "texts": dict((k, dict(v)) for k, v in (raw.get("texts") or {}).items()),
        "banners": dict((k, dict(v)) for k, v in (raw.get("banners") or {}).items()),
        "keybinds": dict(raw.get("keybindDefaults") or {}),
        "keybindDefaults": dict(raw.get("keybindDefaults") or {}),
    }


def _build_sidebar_sections(data):
    gi = data["groupInfo"]
    grps = data["groups"]
    root_entries = (grps.get("settings-tabs-groups") or {}).get("settings") or []
    sections = []
    tab_order = []
    for sec in root_entries:
        sid = sec["id"]
        s_info = gi.get(sid) or {}
        if int(s_info.get("state", 0)) == 2:
            continue
        sec_items = []
        for tab in (grps.get(sid) or {}).get("settings") or []:
            tid = tab["id"]
            t_info = gi.get(tid) or {}
            if int(t_info.get("state", 0)) == 2:
                continue
            sec_items.append({
                "key": tid,
                "label": t_info.get("name", tid),
                "iconSrc": SETTINGS_TAB_ICONS.get(tid, SETTINGS_TAB_ICONS.get("general")),
                "disabled": int(t_info.get("state", 0)) == 1,
            })
            tab_order.append(tid)
        if sec_items:
            sections.append({"title": s_info.get("name") or None, "items": sec_items})
    return sections, tab_order


def _find_confirm(req_list, next_val):
    for req in req_list or ():
        if req.get("value") == next_val:
            return req
    return None


def _inset_notice(content):
    return pr.Panel(
        style=pr.Style(width="100%", flexShrink=0),
        children=[
            pr.Image(color=palette_color("border_dark"),
                     style=pr.Style(position=pr.Position.absolute, left=0, right=0, top=0, bottom=0)),
            pr.Image(color=palette_color("bg_dark"),
                     style=pr.Style(position=pr.Position.absolute, left=1, right=1, top=1, bottom=1)),
            content,
        ],
    )


def _render_banner_item(item_id, item):
    items = []
    if item.get("type") == 1:
        inset = snap_physical_px(0.5)
        items.append(OreImage(src=_INFO_ICON, width=11.0, height=11.0, color=pr.Color(1.0, 232/255.0, 102/255.0),
                              style=pr.Style(marginLeft=inset, marginRight=1.0-inset,
                                             marginTop=inset, marginBottom=1.0-inset)))
    items.append(OreText(content=item["name"], variant="row_title", style=pr.Style(flexGrow=1, flexShrink=1)))
    content = pr.Panel(
        style=pr.Style(width="100%", paddingVertical=7.0, paddingHorizontal=9.0,
                       flexDirection=pr.FlexDirection.row, alignItems=pr.AlignItems.center, gap=8.0),
        children=items,
    )
    return OreOptionPanel(
        key="bn_" + item_id,
        style=pr.Style(paddingTop=4.0, paddingBottom=4.0, paddingLeft=4.0, paddingRight=4.0),
        children=_inset_notice(content),
    )


def _use_setting_value(store, bucket, item_id):
    def _read():
        return (store.data[bucket].get(item_id) or {}).get("value")

    val, set_val = pr.use_state(_read)

    def _sub():
        return store.subscribe(bucket, item_id, lambda: set_val(_read()))

    pr.use_effect(_sub, (store, bucket, item_id))
    return val


def _use_keybind_state(store, bid):
    def _read():
        action = store.data["actions"][bid]
        cur = store.data["keybinds"].get(bid, action.get("actionLabel", ""))
        return (cur, store.capturing_kb == bid)

    state, set_state = pr.use_state(_read)

    def _sub():
        return store.subscribe("keybinds", bid, lambda: set_state(_read()))

    pr.use_effect(_sub, (store, bid))
    return state


@pr.Component
def _BooleanSettingRow(itemId, store):
    item = store.data["booleans"][itemId]
    disabled = int(item.get("state", 0)) == 1
    checked = bool(_use_setting_value(store, "booleans", itemId))
    on_toggle = partial(store.set_val, "booleans", itemId, item.get("confirmationRequests"))
    if itemId == "game.general.isHardcore":
        return OreOptionPanel(
            key="bl_" + itemId,
            style=pr.Style(paddingLeft=0.0, paddingRight=0.0, paddingTop=0.0, paddingBottom=0.0),
            children=HardcoreSwitch(
                title=item.get("name", itemId),
                description=item.get("description") or None,
                checked=checked,
                disabled=disabled,
                onChange=on_toggle,
            ),
        )
    return OreOptionPanel(
        key="bl_" + itemId,
        title=item.get("name", itemId),
        description=item.get("description") or None,
        disabled=disabled,
        onRowClick=partial(on_toggle, not checked) if not disabled else None,
        control=OreSwitch(key="settings-switch-" + itemId, testId="settings-switch-" + itemId, checked=checked, disabled=disabled, onChange=on_toggle),
    )


def _format_setting_slider_value(cur, raw_val_txt):
    if not raw_val_txt:
        return None
    txt = str(raw_val_txt)
    num_str = str(int(round(cur))) if abs(cur - round(cur)) < 0.0005 else ("%.2f" % cur).rstrip("0").rstrip(".")
    if num_str in txt:
        return txt
    replaced = re.sub(r"-?\d+(?:\.\d+)?", num_str, txt, count=1)
    return replaced if replaced != txt else None


@pr.Component
def _NumberSettingRow(itemId, store):
    item = store.data["numbers"][itemId]
    disabled = int(item.get("state", 0)) == 1
    mn = float(item.get("min", 0.0))
    mx = float(item.get("max", 100.0))
    step = float(item.get("step", 1.0) or 1.0)
    raw_cur = _use_setting_value(store, "numbers", itemId)
    cur = float(mn if raw_cur is None else raw_cur)
    val_txt = _format_setting_slider_value(cur, item.get("valueText"))
    return OreOptionPanel(
        key="nm_" + itemId,
        children=OreSlider(
            title=item.get("name", itemId),
            description=item.get("description") or None,
            value=cur,
            minValue=mn,
            maxValue=mx,
            step=step,
            showSteps=bool(item.get("step")),
            splitColumn=True,
            valueText=val_txt,
            disabled=disabled,
            onChange=partial(store.set_val, "numbers", itemId, None),
        ),
    )


def _render_touch_control_mode_row(item_id, item, cfg):
    preview = _TOUCH_PREVIEWS.get(cfg["cur"], "crosshair")
    scale = get_gui_scale()
    unit = max(0.5, scale // 2) / scale
    return OreOptionPanel(
        key="op_" + item_id,
        style=pr.Style(gap=6.0),
        children=[
            pr.Panel(
                style=pr.Style(width="100%", flexDirection=pr.FlexDirection.row, gap=6.0),
                children=[
                    pr.Panel(style=pr.Style(flexGrow=1, flexShrink=1, flexBasis=0,
                                            flexDirection=pr.FlexDirection.column),
                             children=[OreText(content=item["name"], variant="row_title"),
                                       OreCaption(content=item["description"])]),
                    skin_image("settings_preview_" + preview,
                               style=pr.Style(width=291 * unit, height=156 * unit, flexShrink=0)),
                ],
            ),
            OreSegmentedControl(
                options=cfg["raw_opts"], value=cfg["cur"], disabled=cfg["disabled"],
                onChange=cfg["on_chg"], wrapToggleText=True, paneWidth=cfg["pane_w"],
            ),
        ],
    )


@pr.Component
def _OptionSettingRow(itemId, store, vpW=None):
    item = store.data["options"][itemId]
    disabled = int(item.get("state", 0)) == 1
    raw_opts = item.get("options") or []
    raw_cur = _use_setting_value(store, "options", itemId)
    cur = 0 if raw_cur is None else raw_cur
    on_chg = partial(store.set_val, "options", itemId, item.get("confirmationRequests"))
    eff_vp_w = float(vpW) if vpW is not None else float(get_viewport_size()[0])
    pane_w = min(eff_vp_w, BREAKPOINTS["desktop"]) * 0.6666666

    if itemId == "touch.controlMode":
        return _render_touch_control_mode_row(
            itemId, item,
            {"raw_opts": raw_opts, "cur": cur, "disabled": disabled, "on_chg": on_chg, "pane_w": pane_w},
        )

    if itemId in ("language.options", "creator.scriptDebugger.attach.attachMode"):
        lang_rows = [
            OreRadio(
                key="lang_%d" % idx,
                settingsRow=True,
                label=opt.get("label", str(opt.get("value", idx))),
                selected=(opt.get("value") == cur),
                disabled=disabled,
                style=pr.Style(width="100%", height=28.0, justifyContent=pr.JustifyContent.center),
                onSelect=partial(on_chg, opt.get("value")),
            )
            for idx, opt in enumerate(raw_opts)
        ]
        return OreOptionPanel(key="op_" + itemId, style=pr.Style(gap=0.0, paddingTop=8.0, paddingBottom=6.0),
                              children=lang_rows)

    ctrl = OreResponsiveChoice(
        options=raw_opts, value=cur, onChange=on_chg,
        title=item.get("name", itemId), disabled=disabled,
        paneWidth=pane_w, wrapToggleText=True,
    )
    return OreOptionPanel(
        key="op_" + itemId,
        title=item.get("name", itemId),
        description=item.get("description") or None,
        descriptionAbove=True,
        disabled=disabled,
        children=ctrl,
    )


@pr.Component
def _StringSettingRow(itemId, store):
    item = store.data["strings"][itemId]
    disabled = int(item.get("state", 0)) == 1
    raw_val = _use_setting_value(store, "strings", itemId)
    return OreOptionPanel(
        key="st_" + itemId,
        style=pr.Style(paddingBottom=6.0 if item.get("description") else 8.0),
        children=OreTextField(
            label=item.get("name", itemId),
            value=coerce_utf8_bytes(raw_val),
            placeholder=item.get("placeholder", ""),
            disabled=disabled,
            maxLength=item.get("maxLength", 64),
            helperText=item.get("description") or None,
            onChange=partial(store.set_val, "strings", itemId, None),
        ),
    )


def _storage_amount(value):
    if value >= 1073741824:
        return "%.2g GB" % (value / 1073741824.0)
    return "%d MB" % (value // 1048576)


def _storage_usage_row(title, used, total):
    usage = "已使用 %s 个，共 %s 个" % (_storage_amount(used), _storage_amount(total))
    percent = int(100.0 * used / total + 0.5) if total else 0
    scale = get_gui_scale()
    stroke = max(1, int(scale // 2)) / scale
    highlight = palette_color("white", 26/255.0)
    shade = palette_color("black", 77/255.0)
    absolute = pr.Position.absolute
    view_width = get_viewport_size()[0]
    show_icon = view_width > 500
    # The two column insets consume 4 + 9 units per side. At wide widths
    # the save icon and its gap take another 12 + 6 units from the rail.
    rail_width = min(view_width, 640.0) * 2 / 3 - 2 * (4 + 9)
    if show_icon:
        rail_width -= 12 + 6
    fill_width = snap_physical_px(max(0, rail_width) * percent / 100.0)
    fill = pr.Panel(
        style=pr.Style(width=fill_width, height=2.0),
        children=[
            pr.Image(color=pr.Color(140/255.0, 179/255.0, 1.0), style=pr.Style(width="100%", height=2.0)),
            pr.Image(color=highlight, style=pr.Style(position=absolute, left=0, right=0, top=0, height=stroke)),
            pr.Image(color=highlight, style=pr.Style(position=absolute, left=0, top=stroke, bottom=0, width=stroke)),
            pr.Image(color=shade, style=pr.Style(position=absolute, left=0, right=0, bottom=0, height=stroke)),
        ],
    )
    bar = pr.Panel(
        style=pr.Style(width="100%", height=2.0, marginTop=2.0),
        children=[
            pr.Image(color=shade, style=pr.Style(position=absolute, left=0, right=0, top=0, height=stroke)),
            pr.Image(color=highlight, style=pr.Style(position=absolute, left=0, right=0, bottom=0, height=stroke)),
            pr.Image(color=highlight, style=pr.Style(position=absolute, right=0, top=0, bottom=stroke, width=stroke)),
            fill,
        ],
    )
    labels = pr.Panel(
        style=pr.Style(width="100%", flexDirection=pr.FlexDirection.row, justifyContent=pr.JustifyContent.space_between),
        children=[OreText(content=title, variant="row_title"),
                  OreCaption(content=usage, style=pr.Style(width=inline_label_width(usage, "body")))],
    )
    return pr.Panel(
        key=title, style=pr.Style(width="100%", flexDirection=pr.FlexDirection.row, gap=6.0,
                                  alignItems=pr.AlignItems.center),
        children=[
            OreImage(src=_SAVE_ICON, width=12.0, height=9.0) if show_icon else None,
            pr.Panel(style=pr.Style(flexGrow=1, flexBasis=0, flexDirection=pr.FlexDirection.column), children=[labels, bar]),
        ],
    )


def _render_text_item(item_id, item, store):
    if item_id == "storage.localStorage":
        usage = pr.Panel(
            style=pr.Style(width="100%", paddingHorizontal=9.0, paddingVertical=7.0,
                           flexDirection=pr.FlexDirection.column, gap=4.0),
            children=[_storage_usage_row(name, used, total)
                      for name, used, total in store.storage_data],
        )
        return OreOptionPanel(
            key="tx_" + item_id,
            style=pr.Style(paddingLeft=4.0, paddingRight=4.0, paddingTop=4.0, paddingBottom=4.0),
            children=_inset_notice(usage),
        )
    if item_id == "account.gamertag":
        title = item["name"] + ":"
        return OreOptionPanel(
            key="tx_" + item_id,
            style=pr.Style(minHeight=22.0),
            children=pr.Panel(
                style=pr.Style(width="100%", flexDirection=pr.FlexDirection.row, gap=2.0),
                children=[OreText(content=title, variant="row_title",
                                  style=pr.Style(width=inline_label_width(title, "row_title"))),
                          pr.Panel(
                              style=pr.Style(width=10.0, height=10.0, position=pr.Position.relative),
                              children=[OreImage(
                                  src="settings-profile-cover-%d" % int(round(10 * get_gui_scale())),
                                  width=10.0, height=10.0,
                                  style=pr.Style(position=pr.Position.absolute, left=0, top=0),
                              ), OreImage(
                                  src="settings-profile-edge-30",
                                  width=1.0 / get_gui_scale(), height=10.0,
                                  style=pr.Style(position=pr.Position.absolute, left=10.0, top=0),
                              ) if get_gui_scale() == 3 else None],
                          ),
                          OreText(content=store.gamertag, variant="row_title")],
            ),
        )
    return _render_group_header(item_id, item)


def _render_action_item(item_id, item, is_last, store):
    disabled = int(item.get("state", 0)) == 1
    if item_id in ("general.buildInfo", "account.account_information"):
        return BuildInfoRow(
            key="ac_" + item_id,
            skinPrefix="btn_settings" if item_id == "account.account_information" else None,
            clipValue=item_id != "account.account_information",
            copyLabel=item.get("actionLabel") or "复制",
            copied=False,
            value=item.get("description") or "Minecraft Bedrock 1.26.7101.0 (Pyreact Ore UI v2)",
            disabled=(disabled or not store.can_copy_build_info()),
            showDivider=not is_last,
            onCopy=store.copy_build_info,
        )
    action_type = int(item.get("actionType", 1))
    role = "destructive" if action_type == 2 else "secondary"
    btn_label = item.get("actionLabel") or item.get("name") or "执行"
    icon = _EXTERNAL_ICON if action_type == 0 else None
    width = max(70.0, inline_label_width(btn_label, "button") + (40.0 if icon else 24.0))
    copy = [OreText(content=item["name"], variant="row_title")]
    if item.get("description"):
        copy.append(OreCaption(content=item["description"]))
    button = OreButton(
        label=btn_label, icon=icon, style=pr.Style(width=snap_physical_px(width)), role=role,
        iconStyle=(pr.Style(transform=[{"translateX": 1.0 / get_gui_scale()}])
                   if icon and get_gui_scale() > 2.5 else None),
        skinPrefix="btn_settings" if role == "secondary" else None,
        disabled=disabled, onClick=partial(store.run_action, item_id, item),
    )
    return OreOptionPanel(
        key="ac_" + item_id,
        children=pr.Panel(
            style=pr.Style(width="100%", flexDirection=pr.FlexDirection.row, alignItems=pr.AlignItems.center,
                           justifyContent=pr.JustifyContent.space_between),
            children=[pr.Panel(style=pr.Style(width="50%", flexDirection=pr.FlexDirection.column), children=copy), button],
        ),
    )


@pr.Component
def _JoinedStrActionRow(gid, strId, actId, store):
    s_item = store.data["strings"].get(strId) or {}
    a_item = store.data["actions"].get(actId) or {}
    raw_val = _use_setting_value(store, "strings", strId)
    s_dis = int(s_item.get("state", 0)) == 1
    return OreOptionPanel(
        key="jg_" + gid,
        children=OreTextFieldWithButton(
            label=s_item.get("name", gid),
            value=coerce_utf8_bytes(raw_val),
            readOnly=s_dis,
            disabled=False,
            buttonLabel=a_item.get("actionLabel") or a_item.get("name") or "操作",
            buttonWidth=80.0,
            gap=4.0,
            buttonDisabled=(int(a_item.get("state", 0)) == 1),
            helperText=s_item.get("description") or None,
            onChange=partial(store.set_val, "strings", strId, None),
            onButtonClick=partial(store.run_action, actId, a_item),
        ),
    )


def _render_joined_str_action_group(gid, members, data, store):
    str_id = members[0]["id"]
    act_id = members[1]["id"]
    s_item = data["strings"].get(str_id) or {}
    if int(s_item.get("state", 0)) == 2:
        return None
    return _JoinedStrActionRow(key="jg_" + gid, gid=gid, strId=str_id, actId=act_id, store=store)


@pr.Component
def _KeybindSettingRow(bid, controller, store):
    action = store.data["actions"][bid]
    current, is_capturing = _use_keybind_state(store, bid)
    default = store.data["keybindDefaults"].get(bid, current)
    reset = store.data["actions"].get(bid[:-5] + ".reset")
    return KeybindRow(
        key="kb_" + bid, label=action["name"], binding=current, defaultBinding=default,
        capturing=is_capturing, controller=controller,
        disabled=action.get("state") == 1, recessed=True,
        showReset=bool(reset and (current != default or reset.get("state") != 2)),
        onRebind=partial(store.rebind, bid), onReset=partial(store.commit_binding, bid),
    )


def _render_keybind_group(gid, members, data, store):
    info = data["groupInfo"].get(gid) or {}
    rows = [_render_group_header(gid, info)] if info.get("name") else []
    is_ctrl = (gid == "controller.inputGroup")
    for member in members:
        group = data["groups"].get(member["id"])
        entries = group["settings"] if group else [member]
        for entry in entries:
            bid = entry["id"]
            if not bid.endswith(".bind") or not _is_visible_entry(entry, data):
                continue
            rows.append(_KeybindSettingRow(key="kb_" + bid, bid=bid, controller=is_ctrl, store=store))
    return pr.Panel(key="kbg_" + gid, style=pr.Style(width="100%", flexDirection=pr.FlexDirection.column), children=rows)


def _is_visible_entry(entry, data):
    etype = entry["type"]
    eid = entry["id"]
    if etype == 6:
        return int((data["groupInfo"].get(eid) or {}).get("state", 0)) != 2
    bucket_map = {0: "numbers", 1: "booleans", 2: "strings", 3: "options", 4: "actions", 5: "texts", 7: "banners"}
    obj = (data.get(bucket_map.get(etype, "")) or {}).get(eid)
    return obj is not None and int(obj.get("state", 0)) != 2


def _render_group_header(gid, info):
    return pr.Panel(
        key="gh_" + gid,
        style=pr.Style(width="100%", flexDirection=pr.FlexDirection.column, flexShrink=0),
        children=[
            pr.Panel(
                style=pr.Style(
                    width="100%", paddingHorizontal=12.0,
                    paddingTop=12.0, paddingBottom=4.0,
                    flexDirection=pr.FlexDirection.column, gap=0.0,
                ),
                children=[
                    OreText(content=info["name"], variant="row_title", fontFamily=OreFont.ten),
                    OreCaption(content=" ".join(info["description"].splitlines())) if info.get("description") else None,
                ],
            ),
        ],
    )


_ROW_HEIGHT_EST = {0: 50.0, 1: 42.0, 2: 54.0, 3: 64.0, 4: 42.0, 5: 32.0, 7: 36.0}


def _render_group_entries(gid, data, store, is_top_tab=False, ctx=None):
    grp = data["groups"].get(gid) or {}
    raw_members = grp.get("settings") or []
    vis = [m for m in raw_members if _is_visible_entry(m, data)]
    if not vis:
        return None
    vp_w = ctx.get("vp_w") if ctx else None
    px_budget = ctx.get("px_budget") if ctx else None
    if px_budget is not None and px_budget[0] <= 0.0:
        return None
    if len(vis) == 2 and vis[0]["type"] == 2 and vis[1]["type"] == 4:
        if px_budget is not None:
            px_budget[0] -= 56.0
        return wrap_cached_row("cw_jg_" + gid, _render_joined_str_action_group(gid, vis, data, store))
    if not is_top_tab and "inputGroup" in gid:
        if px_budget is not None:
            px_budget[0] -= 180.0
        return wrap_cached_row("cw_kbg_" + gid, _render_keybind_group(gid, vis, data, store))

    nodes = []
    info = data["groupInfo"].get(gid) or {}
    if not is_top_tab and info.get("name"):
        if px_budget is not None:
            px_budget[0] -= 26.0
        nodes.append(wrap_cached_row("cw_gh_" + gid, _render_group_header(gid, info)))
    for idx, entry in enumerate(vis):
        if px_budget is not None and px_budget[0] <= 0.0:
            break
        is_last = idx == len(vis) - 1
        et, eid = entry["type"], entry["id"]
        if et == 6:
            nodes.append(_render_group_entries(eid, data, store, is_top_tab=False, ctx=ctx))
            continue
        if px_budget is not None:
            px_budget[0] -= _ROW_HEIGHT_EST.get(et, 42.0)
        if et == 7:
            if not is_top_tab:
                nodes.append(wrap_cached_row("cw_bn_" + eid, _render_banner_item(eid, data["banners"][eid])))
        elif et == 1:
            nodes.append(wrap_cached_row("cw_bl_" + eid, _BooleanSettingRow(key="bl_" + eid, itemId=eid, store=store)))
        elif et == 0:
            nodes.append(wrap_cached_row("cw_nm_" + eid, _NumberSettingRow(key="nm_" + eid, itemId=eid, store=store)))
        elif et == 3:
            nodes.append(wrap_cached_row("cw_op_" + eid, _OptionSettingRow(key="op_" + eid, itemId=eid, store=store, vpW=vp_w)))
        elif et == 2:
            nodes.append(wrap_cached_row("cw_st_" + eid, _StringSettingRow(key="st_" + eid, itemId=eid, store=store)))
        elif et == 4:
            nodes.append(wrap_cached_row("cw_ac_" + eid, _render_action_item(eid, data["actions"][eid], is_last, store)))
        elif et == 5:
            nodes.append(wrap_cached_row("cw_tx_" + eid, _render_text_item(eid, data["texts"][eid], store)))
    return pr.Panel(
        key="grp_" + gid,
        _oreCacheSubtree=True,
        style=pr.Style(width="100%", flexDirection=pr.FlexDirection.column),
        children=nodes,
    )


def _build_gamma_backdrop_layers(vp, backdrop_texture):
    bg_style = pr.Style(position=pr.Position.absolute, left=0, right=0, top=0, bottom=0, zIndex=1)
    tex = backdrop_texture or "hbui/background-main"
    flat_color = get_oracle_backdrop() if is_oracle_mode() else None
    if flat_color is not None:
        return [pr.Image(color=palette_color("bg_dark"), style=bg_style)]
    dimmed = cover_texture(tex, vp[0], vp[1])
    if dimmed:
        return [OreAssetImage(src=dimmed, width=vp[0], height=vp[1], style=bg_style)]
    return [
        OreAssetImage(src=tex, width=vp[0], height=vp[1], fit="cover", smooth=True, style=bg_style),
        pr.Image(color=palette_color("black", 0.5), style=bg_style.merge(pr.Style(zIndex=2))),
    ]


def _build_gamma_footer(gamma_val, set_gamma, on_confirm, services=None):
    services = resolve_template_services(services)
    def _do_confirm():
        services.call("coreOptionsCommandGroup", "setFloatOption",
                      "GAMMA_STRENGTH", round(float(gamma_val) / 100.0, 2))
        if callable(on_confirm):
            on_confirm()

    return pr.Panel(
        style=pr.Style(width="100%"),
        children=[
            pr.Image(color=palette_color("bg_dark"),
                     style=pr.Style(position=pr.Position.absolute, left=0, right=0, top=0, bottom=0, zIndex=1)),
            pr.Panel(
                style=pr.Style(
                    width="100%", paddingHorizontal=8.0, paddingVertical=4.0,
                    flexDirection=pr.FlexDirection.row,
                    alignItems=pr.AlignItems.center, gap=6.0, zIndex=2,
                ),
                children=[
                    OreButton(label="重置", role="secondary", onClick=partial(set_gamma, 50),
                              style=pr.Style(flexGrow=1, flexShrink=0, flexBasis=0)),
                    OreButton(key="gamma-settings-confirm-button", testId="gamma-settings-confirm-button", label="确认", role="primary", onClick=_do_confirm,
                              disabled=not services.handles("coreOptionsCommandGroup", "setFloatOption"),
                              style=pr.Style(flexGrow=1, flexShrink=0, flexBasis=0)),
                ],
            ),
        ],
    )


def _render_gamma_fullscreen(gamma_val, set_gamma, on_back,
                             backdrop_texture, services=None):
    vp = get_viewport_size()
    norm = max(0.0, min(1.0, float(gamma_val) / 100.0))
    creeper_brightness = max(0.15, min(1.0, 0.20 + 0.70 * norm))
    creeper_src = get_texture_path("hbui/creeper_gamma") or "textures/pyreact_ore/hbui/creeper_gamma"
    card = pr.Panel(
        style=pr.Style(width=303.0, flexDirection=pr.FlexDirection.column, zIndex=4),
        children=[
            pr.Image(color=palette_color("border_dark"),
                     style=pr.Style(position=pr.Position.absolute, left=0, right=0, top=0, bottom=0, zIndex=1)),
            pr.Panel(
                style=pr.Style(width="100%", padding=1.0, flexDirection=pr.FlexDirection.column, zIndex=2),
                children=[
                    pr.Panel(
                        style=pr.Style(width="100%", height=80.0, alignItems=pr.AlignItems.center, justifyContent=pr.JustifyContent.center),
                        children=[
                            pr.Image(color=palette_color("black"),
                                     style=pr.Style(position=pr.Position.absolute, left=0, right=0, top=0, bottom=0, zIndex=1)),
                            pr.Image(src=creeper_src, color=pr.Color(creeper_brightness, creeper_brightness, creeper_brightness),
                                     style=pr.Style(width=224.0, height=64.0, zIndex=2)),
                        ],
                    ),
                    pr.Image(color=pr.Color(70.0 / 255.0, 71.0 / 255.0, 72.0 / 255.0), style=pr.Style(width="100%", height=1.0)),
                    pr.Panel(
                        style=pr.Style(width="100%", height=50.0),
                        children=[
                            pr.Image(color=palette_color("bg_dark"),
                                     style=pr.Style(position=pr.Position.absolute, left=0, right=0, top=0, bottom=0, zIndex=1)),
                            pr.Panel(
                                style=pr.Style(width="100%", paddingHorizontal=12.0, paddingTop=5.0, paddingBottom=4.0, zIndex=2),
                                children=OreSlider(
                                    title="调整亮度", description="使用滑块调整亮度，直到图像清晰可见。",
                                    value=gamma_val, minValue=0, maxValue=100, step=1, showSteps=False,
                                    valueText="%d%%" % int(round(gamma_val)), onChange=set_gamma,
                                ),
                            ),
                        ],
                    ),
                    pr.Image(color=palette_color("border_dark"), style=pr.Style(width="100%", height=1.0)),
                    pr.Image(color=pr.Color(90.0 / 255.0, 91.0 / 255.0, 92.0 / 255.0), style=pr.Style(width="100%", height=1.0)),
                    _build_gamma_footer(gamma_val, set_gamma, on_back,
                                        services=services),
                ],
            ),
        ],
    )
    return pr.Panel(
        key="gamma_fullscreen",
        style=pr.Style(
            position=pr.Position.absolute, left=0, right=0, top=0, bottom=0,
            alignItems=pr.AlignItems.center, justifyContent=pr.JustifyContent.center, zIndex=200,
        ),
        children=_build_gamma_backdrop_layers(vp, backdrop_texture) + [card],
    )


def _estimate_group_height(gid, data):
    total = 0.0
    for entry in (data["groups"].get(gid) or {}).get("settings") or ():
        if not _is_visible_entry(entry, data):
            continue
        if entry["type"] == 6:
            total += _estimate_group_height(entry["id"], data)
        else:
            total += _ROW_HEIGHT_EST.get(entry["type"], 42.0)
    return total


def _use_progressive_page_hydration(tab_id, total_est_h, fold_px, is_initial_active):
    need_defer = bool(is_page_cache_incremental_preload() and is_initial_active and total_est_h > fold_px + 60.0)
    hydrated, set_hydrated = pr.use_state(not need_defer)
    hydrated_ref = pr.use_ref(hydrated)
    hydrated_ref.current = hydrated

    def _reg():
        if (not need_defer) or hydrated_ref.current:
            return None

        def _has_pending():
            return not hydrated_ref.current

        def _step(budget):
            if budget <= 0 or hydrated_ref.current:
                return 0
            hydrated_ref.current = True
            set_hydrated(True)
            return 1

        return register_page_cache_prewarm_hook(_has_pending, _step, priority=2)

    pr.use_effect(_reg, (tab_id, need_defer))
    return hydrated


@pr.Component
def _SettingsPage(tab_id, store, vpW=None, initialActive=False):
    data = store.data
    info = data["groupInfo"].get(tab_id) or {}
    vp_h = float(get_viewport_size()[1])
    fold_px = max(240.0, vp_h)
    total_est_h = _estimate_group_height(tab_id, data) if initialActive else 0.0
    hydrated = _use_progressive_page_hydration(tab_id, total_est_h, fold_px, initialActive)
    head = pr.Panel(
        key="tab_head_" + tab_id,
        _oreCacheSubtree=True,
        style=pr.Style(
            width="100%", paddingHorizontal=12.0,
            paddingTop=12.0, paddingBottom=4.0,
            flexDirection=pr.FlexDirection.column, gap=0.0, flexShrink=0,
        ),
        children=[
            OreText(content=info.get("name", tab_id), variant="row_title", fontFamily=OreFont.ten),
            OreCaption(content=info["description"]) if info.get("description") else None,
        ],
    )
    entries = data["groups"].get(tab_id, {}).get("settings", [])
    banners = [wrap_cached_row("cw_top_bn_" + entry["id"], _render_banner_item(entry["id"], data["banners"][entry["id"]]))
               for entry in entries if entry["type"] == 7 and _is_visible_entry(entry, data)]
    px_budget = [max(160.0, fold_px - 36.0 * len(banners) - 24.0)] if not hydrated else None
    body = _render_group_entries(tab_id, data, store, is_top_tab=True, ctx={"vp_w": vpW, "px_budget": px_budget})
    tail_spacer = (
        pr.Panel(key="deferred_tail_" + tab_id, style=pr.Style(width="100%", height=max(0.0, total_est_h - fold_px), flexShrink=0))
        if not hydrated else None
    )
    return pr.Panel(style=pr.Style(width="100%", flexDirection=pr.FlexDirection.column), children=banners + [head, body, tail_spacer])


_KEY_NAMES = {
    -99: "Button 1", -98: "Button 2", -97: "Button 3", 8: "Backspace", 9: "Tab",
    13: "Enter", 16: "Shift", 17: "Control", 18: "Alt", 32: "Space",
    37: "Left", 38: "Up", 39: "Right", 40: "Down",
}


class _SettingsStore(object):
    """Per-screen mutable store isolating setting updates to the affected row component."""

    def __init__(self, is_ingame, overlay_bus, settings_data=None,
                 profile=None, storage_data=None, services=None, on_setting_change=None,
                 on_action=None, action_handlers=None, world_id=None,
                 on_open_world_packs=None, settings_defaults=None,
                 on_copy_build_info=None):
        self.is_ingame = bool(is_ingame)
        self.overlay_bus = overlay_bus
        self.services = resolve_template_services(services)
        self.settings_data = settings_data
        self.storage_data = (self.services.fixture("settings_storage_usage", [])
                             if storage_data is None else storage_data)
        self.on_setting_change = on_setting_change
        self.on_action = on_action
        self.action_handlers = dict(action_handlers or {})
        self.world_id = (world_id if world_id is not None else
                         self.services.context("settingsWorldId"))
        self.on_open_world_packs = on_open_world_packs
        self.settings_defaults = settings_defaults
        self.on_copy_build_info = on_copy_build_info
        self.data = _clone_settings_data(self.is_ingame, settings_data,
                                         self.services)
        anim_on = get_screen_animations_preference()
        booleans = self.data.get("booleans") or {}
        if "acc-screen-anim" in booleans:
            booleans["acc-screen-anim"]["value"] = anim_on
        if "vid-screen-anim" in booleans:
            booleans["vid-screen-anim"]["value"] = anim_on
        options = self.data.get("options") or {}
        if "acc-notif-duration" in options:
            options["acc-notif-duration"]["value"] = get_notification_duration_preset()
        self.capturing_kb = None
        self.visited_tabs = set()
        if profile is None:
            social = self.services.fixture("friends_social_zh", {}) or {}
            players = (social.get("playerProfile") or {}).get("playerProfiles") or ()
            profile = (players[0].get("data") or {}) if players else {}
        self.gamertag = profile.get("gamertag", "") if isinstance(profile, dict) else profile
        self._subs = {}

    def subscribe(self, bucket, item_id, callback):
        key = (bucket, item_id)
        lst = self._subs.get(key)
        if lst is None:
            lst = []
            self._subs[key] = lst
        lst.append(callback)
        return partial(self._unsubscribe, key, callback)

    def _unsubscribe(self, key, callback):
        lst = self._subs.get(key)
        if lst is not None and callback in lst:
            lst.remove(callback)
            if not lst:
                self._subs.pop(key, None)

    def _notify(self, bucket, item_id):
        lst = self._subs.get((bucket, item_id))
        if lst:
            for cb in list(lst):
                cb()

    def _sync_side_effects(self, bucket, item_id, next_val):
        is_anim_toggle = (bucket == "booleans" and item_id in ("acc-screen-anim", "vid-screen-anim"))
        if is_anim_toggle:
            val = bool(next_val)
            set_animations_enabled(val)
            mirror = "vid-screen-anim" if item_id == "acc-screen-anim" else "acc-screen-anim"
            if mirror in self.data[bucket]:
                self.data[bucket][mirror]["value"] = val
                self._notify(bucket, mirror)
        elif bucket == "options" and item_id == "acc-notif-duration":
            set_notification_duration_preset(next_val)

    def _persist_setting(self, bucket, item_id, next_val):
        if callable(self.on_setting_change):
            self.on_setting_change(bucket, item_id, next_val)
        elif self.services.handles("oreui.settings", "setValue"):
            self.services.call("oreui.settings", "setValue",
                               bucket, item_id, next_val)
        elif bucket == "booleans":
            self.services.call("vanilla_menus_update_settings", "updateBoolean",
                               item_id, bool(next_val))

    def commit_val(self, bucket, item_id, next_val):
        if bucket == "strings":
            next_val = coerce_utf8_bytes(next_val)
        elif bucket == "booleans":
            next_val = bool(next_val)
        elif bucket == "keybinds":
            self.data["keybinds"][item_id] = next_val
            self._persist_setting(bucket, item_id, next_val)
            self._notify(bucket, item_id)
            return
        self.data[bucket][item_id]["value"] = next_val
        self._persist_setting(bucket, item_id, next_val)
        self._notify(bucket, item_id)
        self._sync_side_effects(bucket, item_id, next_val)

    def can_copy_build_info(self):
        return callable(self.on_copy_build_info) or self.services.handles(
            "oreui.clipboard", "copy")

    def copy_build_info(self, value):
        if callable(self.on_copy_build_info):
            result = self.on_copy_build_info(value)
            if result is False:
                return False
        elif self.services.handles("oreui.clipboard", "copy"):
            result = self.services.call("oreui.clipboard", "copy", value)
            if result is False:
                return False
        else:
            return False
        self.services.notify("已复制数据到剪贴板")
        return True

    def _confirm_or_run(self, req, default_title, callback):
        if req is None:
            callback()
            return
        fn = (self.overlay_bus.current or {}).get("set_confirm")
        if callable(fn):
            fn({
                "title": req.get("title", default_title),
                "description": req.get("description", ""),
                "confirmLabel": req.get("acceptLabel") or req.get("confirmLabel") or "确认",
                "cancelLabel": req.get("cancelLabel") or "取消",
                "onConfirm": callback,
            })

    def set_val(self, bucket, item_id, confirm_reqs, next_val):
        req = _find_confirm(confirm_reqs, next_val)
        self._confirm_or_run(req, "确认更改？", partial(self.commit_val, bucket, item_id, next_val))

    def set_capturing(self, bid):
        old = self.capturing_kb
        if old == bid:
            return
        self.capturing_kb = bid
        if old is not None:
            self._notify("keybinds", old)
        if bid is not None:
            self._notify("keybinds", bid)

    def rebind(self, bid):
        self.set_capturing(None if self.capturing_kb == bid else bid)

    def commit_binding(self, bid, value=None):
        kb = self.data["keybinds"]
        next_value = value if value is not None else self.data["keybindDefaults"].get(bid, kb.get(bid, ""))
        old = self.capturing_kb
        self.capturing_kb = None
        if old is not None and old != bid:
            self._notify("keybinds", old)
        self.commit_val("keybinds", bid, next_value)

    def handle_key_press(self, args):
        bid = self.capturing_kb
        if not bid or str(args.get("isDown")) != "1":
            return
        code = int(args["key"])
        if 65 <= code <= 90 or 48 <= code <= 57:
            name = chr(code)
        elif 112 <= code <= 124:
            name = "F%d" % (code - 111)
        else:
            name = _KEY_NAMES.get(code)
        if name:
            self.commit_binding(bid, name)

    def reset_category(self, category):
        defaults = self.settings_defaults
        if defaults is None and self.services.is_showcase:
            defaults = _clone_settings_data(self.is_ingame, services=self.services)
        if defaults is None:
            return False
        defaults = _clone_settings_data(self.is_ingame, defaults, self.services)
        reset_values = []
        pending = [category]
        visited = set()
        while pending:
            gid = pending.pop()
            if gid in visited:
                continue
            visited.add(gid)
            for item in defaults["groups"].get(gid, {}).get("settings", ()):
                ident = item["id"]
                if item["type"] == 6:
                    pending.append(ident)
                for bucket in ("numbers", "booleans", "options", "strings", "keybinds"):
                    if ident in defaults[bucket]:
                        value = defaults[bucket][ident]
                        if bucket == "keybinds":
                            reset_values.append((bucket, ident, value))
                        else:
                            reset_values.append((bucket, ident, value.get("value")))
        self.set_capturing(None)
        for bucket, ident, value in reset_values:
            self.commit_val(bucket, ident, value)
        return True

    def _execute_action(self, item_id, item):
        specific_handler = self.action_handlers.get(item_id)
        if callable(specific_handler):
            specific_handler(item_id, item)
            return
        specific_service = "action." + coerce_utf8_bytes(item_id)
        if self.services.handles("oreui.settings", specific_service):
            self.services.call("oreui.settings", specific_service, item)
            return
        if callable(self.on_action):
            self.on_action(item_id, item)
            return
        if self.services.handles("oreui.settings", "runAction"):
            self.services.call("oreui.settings", "runAction", item_id, item)
            return
        if item_id == "vid-gamma-btn":
            fn = (self.overlay_bus.current or {}).get("set_subpage")
            if callable(fn):
                fn("gamma")
        elif item_id == "world-rp-manage":
            self._open_world_packs("resource_packs")
        elif item_id == "world-bp-manage":
            self._open_world_packs("behavior_packs")
        elif item_id in ("acc-reset-btn", "km-reset-btn", "ctrl-reset-btn", "touch-reset-btn"):
            tab = {"acc": "accessibility", "km": "keyboard-and-mouse",
                   "ctrl": "controller", "touch": "touch"}[item_id.split("-")[0]]
            self.reset_category(tab)
        elif item_id.endswith(".reset"):
            self.commit_binding(item_id[:-6] + ".bind")

    def _open_world_packs(self, pack_type):
        if callable(self.on_open_world_packs):
            self.on_open_world_packs(self.world_id, pack_type)
            return
        if self.services.handles("oreui.settings", "openWorldPacks"):
            self.services.call("oreui.settings", "openWorldPacks",
                               self.world_id, pack_type)
            return
        if self.world_id is None:
            return
        fn = (self.overlay_bus.current or {}).get("set_subpage")
        if not callable(fn):
            return
        route = "/edit-world/%s/%s/active" % (
            coerce_utf8_bytes(self.world_id),
            "resource-packs" if pack_type == "resource_packs" else "behavior-packs",
        )
        self.services.navigate(route, replace=False)
        fn("edit_world_rp" if pack_type == "resource_packs" else "edit_world_bp")

    def run_action(self, item_id, item):
        self._confirm_or_run(
            item.get("confirmationRequest"),
            item.get("name", "确认操作"),
            partial(self._execute_action, item_id, item),
        )


def _render_settings_overlays(pending_confirm, set_pending_confirm):
    overlays = []
    if pending_confirm is not None:
        def _confirm_now():
            cb = pending_confirm["onConfirm"]
            set_pending_confirm(None)
            cb()
        overlays.append(
            OreConfirmModal(
                open=True, title=pending_confirm["title"], message=pending_confirm["description"],
                confirmLabel=pending_confirm["confirmLabel"], cancelLabel=pending_confirm["cancelLabel"],
                centerMessage=True,
                onConfirm=_confirm_now, onCancel=partial(set_pending_confirm, None),
            )
        )
    overlays.append(OreSnackbarHost())
    overlays.append(OreToastHost())
    return overlays


@pr.Component
def _SettingsOverlayHost(overlayBus=None, mainShellRef=None,
                         backdropTexture=None, initialSubpage=None,
                         onGammaDone=None, services=None, worldId=None):
    """Isolated overlay host for Gamma subpage, confirmation modals & snackbars."""
    subpage, set_subpage = pr.use_state(initialSubpage)
    gamma_val, set_gamma_val = pr.use_state(50)
    pending_confirm, set_pending_confirm = pr.use_state(None)

    if overlayBus is not None:
        overlayBus.current = {
            "set_subpage": set_subpage,
            "set_confirm": set_pending_confirm,
            "has_subpage": lambda: subpage is not None,
        }

    def _close_subpage():
        was_gamma = (subpage == "gamma")
        set_subpage(None)
        if was_gamma and callable(onGammaDone):
            onGammaDone()

    def _render_subpage_content():
        if subpage == "gamma":
            return _render_gamma_fullscreen(gamma_val, set_gamma_val,
                                            _close_subpage, backdropTexture,
                                            services=services)
        if subpage in ("edit_world_rp", "edit_world_bp"):
            from .worlds_edit import EditWorldTemplate
            ew_tab = "resource_packs" if subpage == "edit_world_rp" else "behavior_packs"
            return EditWorldTemplate(worldId=worldId, initialTab=ew_tab,
                                     onBack=_close_subpage, services=services)
        return None

    overlays = _render_settings_overlays(pending_confirm, set_pending_confirm)
    gamma_slide = OreSubpageSlideOverlay(
        open=(subpage in ("gamma", "edit_world_rp", "edit_world_bp")),
        renderContent=_render_subpage_content,
        parentRef=mainShellRef,
        zIndex=550,
        keyPrefix="gamma_slide",
    )
    return pr.Panel(
        _oreStaticShell=True,
        style=pr.Style(position=pr.Position.absolute, left=0.0, top=0.0, right=0.0, bottom=0.0, zIndex=300),
        children=[gamma_slide] + overlays,
    )


@pr.Component
def SettingsTemplate(initialTab=None, inGame=False, onBack=None,
                     settingsData=None, profile=None, storageData=None,
                     services=None,
                     onSettingChange=None, onAction=None,
                     actionHandlers=None, worldId=None,
                     onOpenWorldPacks=None, settingsDefaults=None,
                     onCopyBuildInfo=None, **options):
    """Official Bedrock 1.26.71 dual-mode `Settings` screen (`15` main / `19` in-game tabs)."""
    is_ingame = bool(inGame)
    services = resolve_template_services(services)
    init_sub = options.get("initialSubpage", None)
    init_modal_id = options.get("initialModalId", None)
    main_shell_ref = pr.use_ref(None)
    overlay_bus = pr.use_ref({})
    store_ref = pr.use_ref(None)
    if store_ref.current is None:
        store_ref.current = _SettingsStore(is_ingame, overlay_bus,
                                           settings_data=settingsData,
                                           profile=profile,
                                           storage_data=storageData,
                                           services=services,
                                           on_setting_change=onSettingChange,
                                           on_action=onAction,
                                           action_handlers=actionHandlers,
                                           world_id=worldId,
                                           on_open_world_packs=onOpenWorldPacks,
                                           settings_defaults=settingsDefaults,
                                           on_copy_build_info=onCopyBuildInfo)
    store = store_ref.current
    store.services = services
    store.on_setting_change = onSettingChange
    store.on_action = onAction
    store.action_handlers = dict(actionHandlers or {})
    store.on_open_world_packs = onOpenWorldPacks
    store.on_copy_build_info = onCopyBuildInfo
    store.settings_defaults = settingsDefaults
    store.storage_data = (services.fixture("settings_storage_usage", [])
                          if storageData is None else storageData)
    store.world_id = (worldId if worldId is not None else
                      services.context("settingsWorldId"))
    data = store.data

    sections, tab_order = pr.use_memo(partial(_build_sidebar_sections, data), (data["groupInfo"], data["groups"]))
    default_tab = "game" if is_ingame else "accessibility"
    raw_init = initialTab if initialTab is not None else options.get("initialCategory", None)
    norm_init = _TAB_ALIASES.get(raw_init, raw_init) if raw_init else default_tab
    if norm_init not in tab_order and tab_order:
        norm_init = tab_order[0]

    active_tab, set_active_tab = pr.use_state(norm_init)
    safe_use_event("OnKeyPressInGame", store.handle_key_press)

    def _set_subpage(val):
        fn = (overlay_bus.current or {}).get("set_subpage")
        if callable(fn):
            fn(val)

    def _on_gamma_done():
        set_active_tab("video")
        store.services.navigate("/oreui-settings/video", replace=True)

    def _handle_back():
        has_sub = (overlay_bus.current or {}).get("has_subpage")
        if store.capturing_kb is not None:
            store.set_capturing(None)
        elif callable(has_sub) and has_sub():
            _set_subpage(None)
        elif callable(onBack):
            onBack()

    def _select_tab(tid):
        _set_subpage(None)
        store.set_capturing(None)
        set_active_tab(tid)
        store.services.navigate("/oreui-settings/" + coerce_utf8_bytes(tid), replace=True)

    def _sync_init_route():
        if init_sub == "gamma":
            services.navigate("/oreui-settings/gamma", replace=True)
        elif init_modal_id is not None:
            services.navigate("/oreui-settings/%s/modal/%s" % (coerce_utf8_bytes(active_tab), coerce_utf8_bytes(init_modal_id)), replace=True)
        else:
            services.navigate("/oreui-settings/" + coerce_utf8_bytes(active_tab), replace=True)
        return None

    pr.use_effect(_sync_init_route, ())

    use_navigation_stack(_handle_back)
    vp = use_viewport()
    vp_w = float(vp["safe_w"])
    select_tab = pr.use_callback(_select_tab, ())
    back = pr.use_callback(_handle_back, (onBack,))
    render_page = pr.use_callback(
        lambda tid: _SettingsPage(tab_id=tid, store=store, vpW=vp_w, initialActive=(tid == norm_init)),
        (store, vp_w, norm_init),
    )

    backdrop_tex = options.get("backdropTexture", "hbui/background-main")
    return pr.Panel(
        style=pr.Style(width="100%", height="100%"),
        children=[
            pr.Panel(
                key="settings_main_shell",
                ref=main_shell_ref,
                _oreStaticShell=True,
                style=pr.Style(position=pr.Position.absolute, left=0.0, top=0.0, width="100%", height="100%"),
                children=OreTwoColumnLayout(
                    header=OreNavigationBar(title="设置", showBack=True, onBack=back),
                    sidebar=OreSideMenu(sections=sections, activeKey=active_tab, onSelect=select_tab, scrollable=True),
                    pageCache={
                        "activeKey": active_tab,
                        "renderPage": render_page,
                        "maxCached": int(options.get("maxCached", 8)),
                        "preloadKeys": tab_order,
                        "visitedKeys": store.visited_tabs,
                        "strictMaxCached": bool(options.get("strictMaxCached", False)),
                    },
                    backdropTexture=backdrop_tex,
                ),
            ),
            _SettingsOverlayHost(
                key="settings_overlay_host",
                overlayBus=overlay_bus,
                mainShellRef=main_shell_ref,
                backdropTexture=backdrop_tex,
                initialSubpage=init_sub,
                onGammaDone=_on_gamma_done,
                services=services,
                worldId=store.world_id,
            ),
        ],
    )
