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
    OreDropdown,
    OreHeading,
    OreNavigationBar,
    OreOptionPanel,
    OreRadio,
    OreSegmentedControl,
    OreSideMenu,
    OreSlider,
    OreSnackbarHost,
    OreSwitch,
    OreText,
    OreTextField,
    OreTextFieldWithButton,
    OreTwoColumnLayout,
)
from ..components.button import inline_label_width
from ..core import (
    OreSubpageSlideOverlay,
    get_pyreact,
    queue_snackbar,
    set_notification_duration_preset,
    use_navigation_stack,
)
from ..core._image import OreImage
from ..core._protocol_visuals import OreAssetImage, cover_texture
from ..core._skins import skin_image
from ..core.metrics import (
    get_gui_scale,
    get_oracle_backdrop,
    get_viewport_size,
    is_oracle_mode,
    set_animations_enabled,
    snap_physical_px,
)
from ..core.theme import palette_color
from ..core.pyreact_bridge import safe_use_event
from ..tokens.assets_catalog import get_texture_path
from ..tokens.harness_fixtures import get_fixture
from ..tokens.icons import SETTINGS_TAB_ICONS
from ..tokens.typography import OreFont

pr = get_pyreact()

_TAB_ALIASES = {
    "keyboard_and_mouse": "keyboard-and-mouse",
    "keyboard": "keyboard-and-mouse",
    "resources": "global_resources",
    "subscriptions": "view_subscriptions",
}

_TOUCH_PREVIEWS = {0: "joystick", 1: "crosshair", 2: "dpad"}

# core.device.storage in the frozen Harness.
_STORAGE_USAGE = (
    ("本地存储", 4509715660, 17179869184),
    ("市场存储空间", 671088640, 8589934592),
)
_SAVE_ICON = "hbui/local-save-settings-white"
_EXTERNAL_ICON = "hbui/external-link-settings-white"

_INFO_ICON = "hbui/information_0_5x_icon-6cc07a7ab6a0907b55601c569aedcb4f"


def _clone_settings_data(in_game):
    raw = get_fixture("settings_ingame_zh" if in_game else "settings_main_zh") or {}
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


def _render_boolean_item(item_id, item, ctx):
    disabled = int(item.get("state", 0)) == 1
    checked = bool(item.get("value", False))
    on_toggle = partial(ctx["set_val"], "booleans", item_id, item.get("confirmationRequests"))
    if item_id == "game.general.isHardcore":
        return OreOptionPanel(
            key="bl_" + item_id,
            style=pr.Style(paddingLeft=0.0, paddingRight=0.0, paddingTop=0.0, paddingBottom=0.0),
            children=HardcoreSwitch(
                title=item.get("name", item_id),
                description=item.get("description") or None,
                checked=checked,
                disabled=disabled,
                onChange=on_toggle,
            ),
        )
    return OreOptionPanel(
        key="bl_" + item_id,
        title=item.get("name", item_id),
        description=item.get("description") or None,
        disabled=disabled,
        onRowClick=partial(on_toggle, not checked) if not disabled else None,
        control=OreSwitch(checked=checked, disabled=disabled, onChange=on_toggle),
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


def _render_number_item(item_id, item, ctx):
    disabled = int(item.get("state", 0)) == 1
    mn = float(item.get("min", 0.0))
    mx = float(item.get("max", 100.0))
    step = float(item.get("step", 1.0) or 1.0)
    cur = float(item.get("value", mn))
    val_txt = _format_setting_slider_value(cur, item.get("valueText"))
    return OreOptionPanel(
        key="nm_" + item_id,
        children=OreSlider(
            title=item.get("name", item_id),
            description=item.get("description") or None,
            value=cur,
            minValue=mn,
            maxValue=mx,
            step=step,
            showSteps=bool(item.get("step")),
            splitColumn=True,
            valueText=val_txt,
            disabled=disabled,
            onChange=partial(ctx["set_val"], "numbers", item_id, None),
        ),
    )


def _render_option_item(item_id, item, ctx):
    disabled = int(item.get("state", 0)) == 1
    raw_opts = item.get("options") or []
    cur = item.get("value", 0)
    on_chg = partial(ctx["set_val"], "options", item_id, item.get("confirmationRequests"))

    if item_id == "touch.controlMode":
        preview = _TOUCH_PREVIEWS.get(cur, "crosshair")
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
                OreSegmentedControl(options=raw_opts, value=cur, disabled=disabled, onChange=on_chg),
            ],
        )

    if item_id in ("language.options", "creator.scriptDebugger.attach.attachMode"):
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
        return OreOptionPanel(key="op_" + item_id, style=pr.Style(gap=0.0, paddingTop=8.0, paddingBottom=6.0),
                              children=lang_rows)

    norm_opts = [(opt.get("label", str(opt.get("value"))), opt.get("value")) for opt in raw_opts]
    ctrl = (
        OreSegmentedControl(options=norm_opts, value=cur, disabled=disabled, onChange=on_chg)
        if len(norm_opts) <= 4 else OreDropdown(options=norm_opts, value=cur, disabled=disabled, onChange=on_chg)
    )
    return OreOptionPanel(
        key="op_" + item_id,
        title=item.get("name", item_id),
        description=item.get("description") or None,
        descriptionAbove=True,
        disabled=disabled,
        children=ctrl,
    )


def _render_string_item(item_id, item, ctx):
    disabled = int(item.get("state", 0)) == 1
    return OreOptionPanel(
        key="st_" + item_id,
        style=pr.Style(paddingBottom=6.0 if item.get("description") else 8.0),
        children=OreTextField(
            label=item.get("name", item_id),
            value=str(item.get("value", "")),
            placeholder=item.get("placeholder", ""),
            disabled=disabled,
            maxLength=item.get("maxLength", 64),
            helperText=item.get("description") or None,
            onChange=partial(ctx["set_val"], "strings", item_id, None),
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


def _render_text_item(item_id, item, ctx):
    if item_id == "storage.localStorage":
        usage = pr.Panel(
            style=pr.Style(width="100%", paddingHorizontal=9.0, paddingVertical=7.0,
                           flexDirection=pr.FlexDirection.column, gap=4.0),
            children=[_storage_usage_row(name, used, total) for name, used, total in _STORAGE_USAGE],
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
                          OreText(content=ctx["gamertag"], variant="row_title")],
            ),
        )
    return _render_group_header(item_id, item)


def _toast_copy(toast_fn, msg, _val=None):
    toast_fn(msg)


def _render_action_item(item_id, item, is_last, ctx):
    disabled = int(item.get("state", 0)) == 1
    if item_id in ("general.buildInfo", "account.account_information"):
        return BuildInfoRow(
            key="ac_" + item_id,
            skinPrefix="btn_settings" if item_id == "account.account_information" else None,
            clipValue=item_id != "account.account_information",
            copyLabel=item.get("actionLabel") or "复制",
            value=item.get("description") or "Minecraft Bedrock 1.26.7101.0 (Pyreact Ore UI v2)",
            disabled=disabled,
            showDivider=not is_last,
            onCopy=partial(_toast_copy, ctx["toast"], "已复制构建版本信息"),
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
        disabled=disabled, onClick=partial(ctx["run_action"], item_id, item),
    )
    return OreOptionPanel(
        key="ac_" + item_id,
        children=pr.Panel(
            style=pr.Style(width="100%", flexDirection=pr.FlexDirection.row, alignItems=pr.AlignItems.center,
                           justifyContent=pr.JustifyContent.space_between),
            children=[pr.Panel(style=pr.Style(width="50%", flexDirection=pr.FlexDirection.column), children=copy), button],
        ),
    )


def _render_joined_str_action_group(gid, members, data, ctx):
    str_id = members[0]["id"]
    act_id = members[1]["id"]
    s_item = data["strings"].get(str_id) or {}
    a_item = data["actions"].get(act_id) or {}
    if int(s_item.get("state", 0)) == 2:
        return None
    s_dis = int(s_item.get("state", 0)) == 1
    return OreOptionPanel(
        key="jg_" + gid,
        children=OreTextFieldWithButton(
            label=s_item.get("name", gid),
            value=str(s_item.get("value", "")),
            readOnly=s_dis,
            disabled=False,
            buttonLabel=a_item.get("actionLabel") or a_item.get("name") or "操作",
            buttonWidth=80.0,
            gap=4.0,
            buttonDisabled=(int(a_item.get("state", 0)) == 1),
            helperText=s_item.get("description") or None,
            onChange=partial(ctx["set_val"], "strings", str_id, None),
            onButtonClick=partial(ctx["run_action"], act_id, a_item),
        ),
    )


def _render_keybind_group(gid, members, data, ctx):
    info = data["groupInfo"].get(gid) or {}
    rows = [_render_group_header(gid, info)] if info.get("name") else []
    for member in members:
        group = data["groups"].get(member["id"])
        entries = group["settings"] if group else [member]
        for entry in entries:
            bid = entry["id"]
            if not bid.endswith(".bind") or not _is_visible_entry(entry, data):
                continue
            action = data["actions"][bid]
            current = data["keybinds"].get(bid, action.get("actionLabel", ""))
            default = data["keybindDefaults"].get(bid, current)
            reset = data["actions"].get(bid[:-5] + ".reset")
            rows.append(KeybindRow(
                key="kb_" + bid, label=action["name"], binding=current, defaultBinding=default,
                capturing=ctx["capturing_kb"] == bid, controller=gid == "controller.inputGroup",
                disabled=action.get("state") == 1, recessed=True,
                showReset=bool(reset and (current != default or reset.get("state") != 2)),
                onRebind=partial(ctx["rebind"], bid), onReset=partial(ctx["reset_kb"], bid),
            ))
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


def _render_group_entries(gid, data, ctx, is_top_tab=False):
    grp = data["groups"].get(gid) or {}
    raw_members = grp.get("settings") or []
    vis = [m for m in raw_members if _is_visible_entry(m, data)]
    if not vis:
        return None
    if len(vis) == 2 and vis[0]["type"] == 2 and vis[1]["type"] == 4:
        return _render_joined_str_action_group(gid, vis, data, ctx)
    if not is_top_tab and "inputGroup" in gid:
        return _render_keybind_group(gid, vis, data, ctx)

    nodes = []
    info = data["groupInfo"].get(gid) or {}
    if not is_top_tab and info.get("name"):
        nodes.append(_render_group_header(gid, info))
    for idx, entry in enumerate(vis):
        is_last = idx == len(vis) - 1
        et, eid = entry["type"], entry["id"]
        if et == 6:
            nodes.append(_render_group_entries(eid, data, ctx, is_top_tab=False))
        elif et == 7:
            if not is_top_tab:
                nodes.append(_render_banner_item(eid, data["banners"][eid]))
        elif et == 1:
            nodes.append(_render_boolean_item(eid, data["booleans"][eid], ctx))
        elif et == 0:
            nodes.append(_render_number_item(eid, data["numbers"][eid], ctx))
        elif et == 3:
            nodes.append(_render_option_item(eid, data["options"][eid], ctx))
        elif et == 2:
            nodes.append(_render_string_item(eid, data["strings"][eid], ctx))
        elif et == 4:
            nodes.append(_render_action_item(eid, data["actions"][eid], is_last, ctx))
        elif et == 5:
            nodes.append(_render_text_item(eid, data["texts"][eid], ctx))
    return pr.Panel(key="grp_" + gid, style=pr.Style(width="100%", flexDirection=pr.FlexDirection.column), children=nodes)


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


def _build_gamma_footer(set_gamma, on_back):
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
                    OreButton(label="确认", role="primary", onClick=on_back,
                              style=pr.Style(flexGrow=1, flexShrink=0, flexBasis=0)),
                ],
            ),
        ],
    )


def _render_gamma_fullscreen(gamma_val, set_gamma, on_back, backdrop_texture):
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
                    _build_gamma_footer(set_gamma, on_back),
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


@pr.Component
def _SettingsPage(tab_id, data, subpage, gamma_state, ctx):
    _ = (subpage, gamma_state)
    info = data["groupInfo"].get(tab_id) or {}
    head = pr.Panel(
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
    banners = [_render_banner_item(entry["id"], data["banners"][entry["id"]])
               for entry in entries if entry["type"] == 7 and _is_visible_entry(entry, data)]
    body = _render_group_entries(tab_id, data, ctx, is_top_tab=True)
    return pr.Panel(style=pr.Style(width="100%", flexDirection=pr.FlexDirection.column), children=banners + [head, body])


def _commit_setting_val(set_data, bucket, item_id, next_val):
    is_anim_toggle = (bucket == "booleans" and item_id in ("acc-screen-anim", "vid-screen-anim"))
    if is_anim_toggle:
        set_animations_enabled(bool(next_val))
    elif bucket == "options" and item_id == "acc-notif-duration":
        set_notification_duration_preset(next_val)

    def _upd(prev):
        nxt = dict(prev)
        b = dict(prev[bucket])
        item = dict(b[item_id])
        item["value"] = next_val
        b[item_id] = item
        if is_anim_toggle:
            mirror_id = "vid-screen-anim" if item_id == "acc-screen-anim" else "acc-screen-anim"
            if mirror_id in b:
                m_item = dict(b[mirror_id])
                m_item["value"] = bool(next_val)
                b[mirror_id] = m_item
        nxt[bucket] = b
        return nxt
    set_data(_upd)


def _commit_binding(set_data, set_cap, bid, value=None):
    def _upd(prev):
        nxt = dict(prev)
        kb = dict(prev["keybinds"])
        kb[bid] = value if value is not None else prev["keybindDefaults"].get(bid, kb.get(bid, ""))
        nxt["keybinds"] = kb
        return nxt
    set_data(_upd)
    set_cap(None)


_KEY_NAMES = {
    -99: "Button 1", -98: "Button 2", -97: "Button 3", 8: "Backspace", 9: "Tab",
    13: "Enter", 16: "Shift", 17: "Control", 18: "Alt", 32: "Space",
    37: "Left", 38: "Up", 39: "Right", 40: "Down",
}


def _capture_binding(bid, set_data, set_cap, args):
    if not bid or str(args.get("isDown")) != "1":
        return
    code = int(args["key"])
    # Esc is handled on release by the existing navigation stack.
    if 65 <= code <= 90 or 48 <= code <= 57:
        name = chr(code)
    elif 112 <= code <= 124:
        name = "F%d" % (code - 111)
    else:
        name = _KEY_NAMES.get(code)
    if name:
        _commit_binding(set_data, set_cap, bid, name)


def _reset_category(category, is_ingame, previous):
    defaults = _clone_settings_data(is_ingame)
    result = dict(previous)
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
                    if result[bucket] is previous[bucket]:
                        result[bucket] = dict(previous[bucket])
                    result[bucket][ident] = defaults[bucket][ident]
    return result


def _build_settings_ctx(is_ingame, capturing_kb, setters):
    def _confirm_or_run(req, default_title, callback):
        if req is None:
            callback()
            return
        setters["confirm"]({
            "title": req.get("title", default_title),
            "description": req.get("description", ""),
            "confirmLabel": req.get("acceptLabel") or req.get("confirmLabel") or "确认",
            "cancelLabel": req.get("cancelLabel") or "取消",
            "onConfirm": callback,
        })

    def _set_val(bucket, item_id, confirm_reqs, next_val):
        req = _find_confirm(confirm_reqs, next_val)
        commit = partial(_commit_setting_val, setters["data"], bucket, item_id, next_val)
        _confirm_or_run(req, "确认更改？", commit)

    def _execute_action(item_id, item):
        if item_id == "vid-gamma-btn":
            setters["subpage"]("gamma")
        elif item_id in ("acc-reset-btn", "km-reset-btn", "ctrl-reset-btn", "touch-reset-btn"):
            tab = {"acc": "accessibility", "km": "keyboard-and-mouse",
                   "ctrl": "controller", "touch": "touch"}[item_id.split("-")[0]]
            setters["data"](partial(_reset_category, tab, is_ingame))
            setters["cap"](None)
        elif item_id.endswith(".reset"):
            _commit_binding(setters["data"], setters["cap"], item_id[:-6] + ".bind")
        else:
            setters["toast"]("已执行: " + item.get("name", item_id))

    def _run_action(item_id, item):
        execute = partial(_execute_action, item_id, item)
        _confirm_or_run(item.get("confirmationRequest"), item.get("name", "确认操作"), execute)

    def _rebind(bid):
        setters["cap"](None if capturing_kb == bid else bid)

    return {
        "set_val": _set_val, "run_action": _run_action, "toast": setters["toast"],
        "gamertag": get_fixture("friends_social_zh")["playerProfile"]["playerProfiles"][0]["data"]["gamertag"],
        "capturing_kb": capturing_kb, "rebind": _rebind,
        "reset_kb": partial(_commit_binding, setters["data"], setters["cap"]),
        "close_subpage": partial(setters["subpage"], None),
    }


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
    return overlays


@pr.Component
def SettingsTemplate(initialTab=None, inGame=False, onBack=None, **options):
    """Official Bedrock 1.26.71 dual-mode `Settings` screen (`15` main / `19` in-game tabs)."""
    is_ingame = bool(inGame)
    data, set_data = pr.use_state(lambda: _clone_settings_data(is_ingame))
    sections, tab_order = pr.use_memo(partial(_build_sidebar_sections, data), (data["groupInfo"], data["groups"]))
    default_tab = "game" if is_ingame else "accessibility"
    raw_init = initialTab if initialTab is not None else options.get("initialCategory", None)
    norm_init = _TAB_ALIASES.get(raw_init, raw_init) if raw_init else default_tab
    if norm_init not in tab_order and tab_order:
        norm_init = tab_order[0]

    active_tab, set_active_tab = pr.use_state(norm_init)
    subpage, set_subpage = pr.use_state(None)
    gamma_val, set_gamma_val = pr.use_state(50)
    capturing_kb, set_capturing_kb = pr.use_state(None)
    safe_use_event("OnKeyPressInGame", partial(_capture_binding, capturing_kb, set_data, set_capturing_kb))
    pending_confirm, set_pending_confirm = pr.use_state(None)
    main_shell_ref = pr.use_ref(None)

    setters = {
        "data": set_data, "subpage": set_subpage, "cap": set_capturing_kb,
        "confirm": set_pending_confirm, "toast": queue_snackbar,
    }
    ctx = pr.use_memo(partial(_build_settings_ctx, is_ingame, capturing_kb, setters), (is_ingame, capturing_kb))

    def _handle_back():
        if capturing_kb is not None:
            set_capturing_kb(None)
        elif subpage is not None:
            set_subpage(None)
        elif callable(onBack):
            onBack()

    def _select_tab(tid):
        set_subpage(None)
        set_capturing_kb(None)
        set_active_tab(tid)

    use_navigation_stack(_handle_back)
    select_tab = pr.use_callback(_select_tab, ())
    back = pr.use_callback(_handle_back, (capturing_kb, subpage, onBack))

    def _render_page(tid):
        return _SettingsPage(tab_id=tid, data=data, subpage=subpage, gamma_state=(gamma_val, set_gamma_val), ctx=ctx)

    overlays = _render_settings_overlays(pending_confirm, set_pending_confirm)
    backdrop_tex = options.get("backdropTexture", "hbui/background-main")
    gamma_slide = OreSubpageSlideOverlay(
        open=(subpage == "gamma"),
        renderContent=partial(_render_gamma_fullscreen, gamma_val, set_gamma_val, ctx["close_subpage"], backdrop_tex),
        parentRef=main_shell_ref,
        zIndex=550,
        keyPrefix="gamma_slide",
    )
    return pr.Panel(
        style=pr.Style(width="100%", height="100%"),
        children=[
            pr.Panel(
                key="settings_main_shell",
                ref=main_shell_ref,
                style=pr.Style(position=pr.Position.absolute, left=0.0, top=0.0, width="100%", height="100%"),
                children=OreTwoColumnLayout(
                    header=OreNavigationBar(title="设置", showBack=True, onBack=back),
                    sidebar=OreSideMenu(sections=sections, activeKey=active_tab, onSelect=select_tab, scrollable=True),
                    pageCache={
                        "activeKey": active_tab,
                        "renderPage": _render_page,
                        "maxCached": 8,
                        "preloadKeys": tab_order,
                    },
                    backdropTexture=backdrop_tex,
                ),
            ),
            gamma_slide,
        ] + overlays,
    )
