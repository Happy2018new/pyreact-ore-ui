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

from ..components import (
    BuildInfoRow,
    ControlModePreview,
    GammaCalibrationBar,
    GamertagCard,
    HardcoreSwitch,
    KeybindRow,
    LanguageOptionRow,
    OreBanner,
    OreButton,
    OreCaption,
    OreConfirmModal,
    OreDivider,
    OreDropdown,
    OreHeading,
    OreNavigationBar,
    OreOptionPanel,
    OreSectionHeader,
    OreSegmentedControl,
    OreSideMenu,
    OreSlider,
    OreSwitch,
    OreText,
    OreTextField,
    OreTextFieldWithButton,
    OreToast,
    OreTwoColumnLayout,
    StorageGauge,
)
from ..core import (
    OrePageCache,
    get_pyreact,
    use_navigation_stack,
)
from ..tokens.harness_fixtures import get_fixture
from ..tokens.icons import SETTINGS_TAB_ICONS

pr = get_pyreact()

_TAB_ALIASES = {
    "keyboard_and_mouse": "keyboard-and-mouse",
    "keyboard": "keyboard-and-mouse",
    "resources": "global_resources",
    "subscriptions": "view_subscriptions",
}

_TOUCH_MODE_MAP = {0: "crosshair", 1: "touch", 2: "joystick"}
_TOUCH_MODE_REV = {"crosshair": 0, "touch": 1, "joystick": 2}

_STORAGE_SEGMENTS = {
    "worlds": 342.5,
    "templates": 128.0,
    "resourcePacks": 84.2,
    "behaviorPacks": 16.4,
    "cache": 48.9,
}

_BANNER_ROLE = {0: "info", 1: "info", 2: "warning", 3: "error"}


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


def _render_banner_item(item_id, item):
    return pr.Panel(
        key="bn_" + item_id,
        style=pr.Style(width="100%", paddingHorizontal=12.0, paddingTop=6.0, paddingBottom=4.0),
        children=OreBanner(
            role=_BANNER_ROLE.get(int(item.get("type", 1)), "info"),
            title=item.get("name", ""),
            description=item.get("description") or None,
        ),
    )


def _render_boolean_item(item_id, item, is_last, ctx):
    disabled = int(item.get("state", 0)) == 1
    checked = bool(item.get("value", False))
    on_toggle = partial(ctx["set_val"], "booleans", item_id, item.get("confirmationRequests"))
    if item_id == "game.general.isHardcore":
        return OreOptionPanel(
            key="bl_" + item_id,
            showDivider=not is_last,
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
        showDivider=not is_last,
        control=OreSwitch(checked=checked, disabled=disabled, onChange=on_toggle),
    )


def _render_number_item(item_id, item, is_last, ctx):
    disabled = int(item.get("state", 0)) == 1
    mn = float(item.get("min", 0.0))
    mx = float(item.get("max", 100.0))
    step = float(item.get("step", 1.0) or 1.0)
    cur = float(item.get("value", mn))
    val_txt = item.get("valueText")
    if val_txt and str(int(round(cur))) not in str(val_txt):
        val_txt = None
    return OreOptionPanel(
        key="nm_" + item_id,
        showDivider=not is_last,
        children=OreSlider(
            title=item.get("name", item_id),
            description=item.get("description") or None,
            value=cur,
            minValue=mn,
            maxValue=mx,
            step=step,
            valueText=val_txt,
            disabled=disabled,
            onChange=partial(ctx["set_val"], "numbers", item_id, None),
        ),
    )


def _on_touch_mode_pick(ctx, mode_str):
    ctx["set_val"]("options", "touch.controlMode", None, _TOUCH_MODE_REV.get(mode_str, 0))


def _render_option_item(item_id, item, is_last, ctx):
    disabled = int(item.get("state", 0)) == 1
    raw_opts = item.get("options") or []
    cur = item.get("value", 0)
    on_chg = partial(ctx["set_val"], "options", item_id, item.get("confirmationRequests"))

    if item_id == "touch.controlMode":
        return OreOptionPanel(
            key="op_" + item_id,
            title=item.get("name", "控制模式"),
            description=item.get("description") or None,
            disabled=disabled,
            showDivider=not is_last,
            children=ControlModePreview(
                value=_TOUCH_MODE_MAP.get(int(cur), "crosshair"),
                disabled=disabled,
                onChange=partial(_on_touch_mode_pick, ctx),
            ),
        )

    if item_id == "language.options":
        lang_rows = [
            LanguageOptionRow(
                key="lang_%d" % idx,
                label=opt.get("label", str(opt.get("value", idx))),
                code=str(opt.get("value", idx)),
                selected=(opt.get("value") == cur),
                disabled=disabled,
                showDivider=(idx < len(raw_opts) - 1),
                onSelect=partial(ctx["set_val"], "options", item_id, None, opt.get("value")),
            )
            for idx, opt in enumerate(raw_opts)
        ]
        return pr.Panel(key="op_" + item_id, style=pr.Style(width="100%", flexDirection=pr.FlexDirection.column), children=lang_rows)

    norm_opts = [(opt.get("label", str(opt.get("value"))), opt.get("value")) for opt in raw_opts]
    ctrl = (
        OreSegmentedControl(options=norm_opts, value=cur, disabled=disabled, onChange=on_chg)
        if len(norm_opts) <= 4 else OreDropdown(options=norm_opts, value=cur, disabled=disabled, onChange=on_chg)
    )
    return OreOptionPanel(
        key="op_" + item_id,
        title=item.get("name", item_id),
        description=item.get("description") or None,
        disabled=disabled,
        showDivider=not is_last,
        children=ctrl,
    )


def _render_string_item(item_id, item, is_last, ctx):
    disabled = int(item.get("state", 0)) == 1
    return OreOptionPanel(
        key="st_" + item_id,
        showDivider=not is_last,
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


def _render_text_item(item_id, item, is_last, ctx):
    if item_id == "storage.localStorage":
        return pr.Panel(
            key="tx_" + item_id,
            style=pr.Style(width="100%", paddingHorizontal=12.0, paddingVertical=6.0),
            children=StorageGauge(segments=_STORAGE_SEGMENTS, totalMB=8192.0, title=item.get("name", "本地存储")),
        )
    if item_id == "account.gamertag":
        return pr.Panel(
            key="tx_" + item_id,
            style=pr.Style(width="100%", paddingHorizontal=12.0, paddingVertical=6.0),
            children=GamertagCard(
                gamertag=item.get("description", "AlexCrafter"),
                statusText=item.get("name", "已登录 Microsoft 账户"),
                signedIn=True,
                onManage=partial(ctx["toast"], "正在打开账户管理..."),
            ),
        )
    return OreOptionPanel(
        key="tx_" + item_id,
        title=item.get("name", item_id),
        description=item.get("description") or None,
        showDivider=not is_last,
    )


def _render_action_item(item_id, item, is_last, ctx):
    disabled = int(item.get("state", 0)) == 1
    if item_id == "general.buildInfo":
        return BuildInfoRow(
            key="ac_" + item_id,
            label=item.get("name", "构建版本"),
            value=item.get("description") or "Minecraft Bedrock 1.26.7101.0 (Pyreact Ore UI v2)",
            disabled=disabled,
            showDivider=not is_last,
            onCopy=partial(ctx["toast"], "已复制构建版本信息"),
        )
    role = "destructive" if int(item.get("actionType", 1)) == 2 else "secondary"
    btn_label = item.get("actionLabel") or item.get("name") or "执行"
    return OreOptionPanel(
        key="ac_" + item_id,
        title=item.get("name", item_id),
        description=item.get("description") or None,
        disabled=disabled,
        showDivider=not is_last,
        control=OreButton(
            label=btn_label,
            role=role,
            disabled=disabled,
            onClick=partial(ctx["run_action"], item_id, item),
        ),
    )


def _render_joined_str_action_group(gid, members, data, is_last, ctx):
    str_id = members[0]["id"]
    act_id = members[1]["id"]
    s_item = data["strings"].get(str_id) or {}
    a_item = data["actions"].get(act_id) or {}
    if int(s_item.get("state", 0)) == 2:
        return None
    s_dis = int(s_item.get("state", 0)) == 1
    return OreOptionPanel(
        key="jg_" + gid,
        showDivider=not is_last,
        children=OreTextFieldWithButton(
            label=s_item.get("name", gid),
            value=str(s_item.get("value", "")),
            readOnly=s_dis,
            disabled=False,
            buttonLabel=a_item.get("actionLabel") or a_item.get("name") or "操作",
            buttonDisabled=(int(a_item.get("state", 0)) == 1),
            helperText=s_item.get("description") or None,
            onChange=partial(ctx["set_val"], "strings", str_id, None),
            onButtonClick=partial(ctx["run_action"], act_id, a_item),
        ),
    )


def _render_keybind_group(gid, members, data, ctx):
    rows = []
    idx = 0
    while idx < len(members):
        m_bind = members[idx]
        bid = m_bind["id"]
        act_obj = data["actions"].get(bid)
        if act_obj is None or int(act_obj.get("state", 0)) == 2:
            idx += 1
            continue
        has_reset = (idx + 1 < len(members)) and members[idx + 1]["id"].endswith(".reset")
        cur_key = data["keybinds"].get(bid, act_obj.get("actionLabel", ""))
        def_key = data["keybindDefaults"].get(bid, cur_key)
        rows.append(
            KeybindRow(
                key="kb_" + bid,
                label=act_obj.get("name", bid),
                binding=cur_key,
                defaultBinding=def_key,
                capturing=(ctx["capturing_kb"] == bid),
                disabled=(int(act_obj.get("state", 0)) == 1),
                showDivider=(idx + (2 if has_reset else 1) < len(members)),
                onRebind=partial(ctx["rebind"], bid),
                onReset=partial(ctx["reset_kb"], bid) if has_reset else None,
            )
        )
        idx += 2 if has_reset else 1
    return pr.Panel(key="kbg_" + gid, style=pr.Style(width="100%", flexDirection=pr.FlexDirection.column), children=rows)


def _is_visible_entry(entry, data):
    etype = entry["type"]
    eid = entry["id"]
    if etype == 6:
        return int((data["groupInfo"].get(eid) or {}).get("state", 0)) != 2
    bucket_map = {0: "numbers", 1: "booleans", 2: "strings", 3: "options", 4: "actions", 5: "texts", 7: "banners"}
    obj = (data.get(bucket_map.get(etype, "")) or {}).get(eid)
    return obj is not None and int(obj.get("state", 0)) != 2


def _render_group_entries(gid, data, ctx, is_top_tab=False):
    grp = data["groups"].get(gid) or {}
    raw_members = grp.get("settings") or []
    vis = [m for m in raw_members if _is_visible_entry(m, data)]
    if not vis:
        return None
    if len(vis) == 2 and vis[0]["type"] == 2 and vis[1]["type"] == 4:
        return _render_joined_str_action_group(gid, vis, data, False, ctx)
    if (not is_top_tab) and ("inputGroup" in gid):
        info = data["groupInfo"].get(gid) or {}
        hdr = OreSectionHeader(title=info.get("name", ""), style=pr.Style(paddingHorizontal=12.0, paddingTop=8.0)) if info.get("name") else None
        return pr.Panel(
            key="grp_" + gid,
            style=pr.Style(width="100%", flexDirection=pr.FlexDirection.column),
            children=[hdr, _render_keybind_group(gid, vis, data, ctx)],
        )

    nodes = []
    info = data["groupInfo"].get(gid) or {}
    if not is_top_tab and info.get("name"):
        nodes.append(
            pr.Panel(
                key="gh_" + gid,
                style=pr.Style(width="100%", flexDirection=pr.FlexDirection.column, flexShrink=0),
                children=[
                    pr.Panel(
                        style=pr.Style(
                            width="100%", minHeight=34.0, paddingHorizontal=12.0,
                            paddingTop=12.0, paddingBottom=2.0,
                            flexDirection=pr.FlexDirection.column, gap=0.0,
                        ),
                        children=[
                            OreText(content=info["name"], variant="row_title"),
                            OreCaption(content=info["description"]) if info.get("description") else None,
                        ],
                    ),
                    OreDivider(),
                ],
            )
        )
    for idx, entry in enumerate(vis):
        is_last = idx == len(vis) - 1
        et, eid = entry["type"], entry["id"]
        if et == 6:
            nodes.append(_render_group_entries(eid, data, ctx, is_top_tab=False))
        elif et == 7:
            nodes.append(_render_banner_item(eid, data["banners"][eid]))
        elif et == 1:
            nodes.append(_render_boolean_item(eid, data["booleans"][eid], is_last, ctx))
        elif et == 0:
            nodes.append(_render_number_item(eid, data["numbers"][eid], is_last, ctx))
        elif et == 3:
            nodes.append(_render_option_item(eid, data["options"][eid], is_last, ctx))
        elif et == 2:
            nodes.append(_render_string_item(eid, data["strings"][eid], is_last, ctx))
        elif et == 4:
            nodes.append(_render_action_item(eid, data["actions"][eid], is_last, ctx))
        elif et == 5:
            nodes.append(_render_text_item(eid, data["texts"][eid], is_last, ctx))
    return pr.Panel(key="grp_" + gid, style=pr.Style(width="100%", flexDirection=pr.FlexDirection.column), children=nodes)


def _render_gamma_subpage(gamma_val, set_gamma, on_back):
    return pr.Panel(
        style=pr.Style(width="100%", padding=12.0, flexDirection=pr.FlexDirection.column, gap=8.0),
        children=[
            pr.Panel(
                style=pr.Style(width="100%", flexDirection=pr.FlexDirection.row, alignItems=pr.AlignItems.center, gap=8.0),
                children=[
                    OreButton(label="返回视频设置", role="secondary", size="compact", onClick=on_back),
                    OreHeading(content="亮度校准", level=3),
                ],
            ),
            GammaCalibrationBar(
                value=gamma_val, minValue=0, maxValue=100, step=1,
                onChange=set_gamma, onReset=partial(set_gamma, 50),
            ),
        ],
    )


def _render_tab_page(tab_id, data, subpage, gamma_state, ctx):
    if subpage == "gamma" and tab_id == "video":
        return _render_gamma_subpage(gamma_state[0], gamma_state[1], ctx["close_subpage"])
    info = data["groupInfo"].get(tab_id) or {}
    head = pr.Panel(
        style=pr.Style(
            width="100%", minHeight=36.0, paddingHorizontal=12.0,
            paddingTop=12.0, paddingBottom=4.0,
            flexDirection=pr.FlexDirection.column, gap=0.0, flexShrink=0,
        ),
        children=[
            OreText(content=info.get("name", tab_id), variant="row_title"),
            OreCaption(content=info["description"]) if info.get("description") else None,
        ],
    )
    body = _render_group_entries(tab_id, data, ctx, is_top_tab=True)
    return pr.Panel(style=pr.Style(width="100%", flexDirection=pr.FlexDirection.column, paddingBottom=12.0), children=[head, body])


def _commit_setting_val(set_data, bucket, item_id, next_val):
    def _upd(prev):
        nxt = dict(prev)
        b = dict(prev[bucket])
        item = dict(b[item_id])
        item["value"] = next_val
        b[item_id] = item
        nxt[bucket] = b
        return nxt
    set_data(_upd)


def _reset_keybind_val(set_data, set_cap, bid):
    def _upd(prev):
        nxt = dict(prev)
        kb = dict(prev["keybinds"])
        kb[bid] = prev["keybindDefaults"].get(bid, kb.get(bid, ""))
        nxt["keybinds"] = kb
        return nxt
    set_data(_upd)
    set_cap(None)


def _build_settings_ctx(is_ingame, capturing_kb, setters):
    def _set_val(bucket, item_id, confirm_reqs, next_val):
        req = _find_confirm(confirm_reqs, next_val)
        if req is not None:
            setters["confirm"]({
                "title": req.get("title", "确认更改？"),
                "description": req.get("description", ""),
                "confirmLabel": req.get("confirmLabel", "确认"),
                "onConfirm": partial(_commit_setting_val, setters["data"], bucket, item_id, next_val),
            })
            return
        _commit_setting_val(setters["data"], bucket, item_id, next_val)

    def _run_action(item_id, item):
        if "gamma" in item_id or "brightness" in item_id:
            setters["subpage"]("gamma")
        elif "reset" in item_id:
            setters["data"](_clone_settings_data(is_ingame))
            setters["toast"]("已恢复默认设置")
        elif item.get("confirmationRequest") is not None:
            req = item["confirmationRequest"]
            setters["confirm"]({
                "title": req.get("title", item.get("name", "确认操作")),
                "description": req.get("description", ""),
                "confirmLabel": req.get("confirmLabel", "确认"),
                "onConfirm": partial(setters["toast"], "已执行: " + item.get("name", item_id)),
            })
        else:
            setters["toast"]("已执行: " + item.get("name", item_id))

    def _rebind(bid):
        if capturing_kb == bid:
            setters["cap"](None)
            setters["toast"]("已更新按键绑定")
        else:
            setters["cap"](bid)

    return {
        "set_val": _set_val, "run_action": _run_action, "toast": setters["toast"],
        "capturing_kb": capturing_kb, "rebind": _rebind,
        "reset_kb": partial(_reset_keybind_val, setters["data"], setters["cap"]),
        "close_subpage": partial(setters["subpage"], None),
    }


def _render_settings_overlays(pending_confirm, set_pending_confirm, toast_msg):
    overlays = []
    if pending_confirm is not None:
        def _confirm_now():
            cb = pending_confirm["onConfirm"]
            set_pending_confirm(None)
            cb()
        overlays.append(
            OreConfirmModal(
                isOpen=True, title=pending_confirm["title"], description=pending_confirm["description"],
                confirmLabel=pending_confirm["confirmLabel"], cancelLabel="取消",
                onConfirm=_confirm_now, onCancel=partial(set_pending_confirm, None),
            )
        )
    if toast_msg:
        overlays.append(OreToast(message=toast_msg, visible=True))
    return overlays


@pr.Component
def SettingsTemplate(initialTab=None, inGame=False, onBack=None, **options):
    """Official Bedrock 1.26.71 dual-mode `Settings` screen (`15` main / `19` in-game tabs)."""
    is_ingame = bool(inGame)
    data, set_data = pr.use_state(lambda: _clone_settings_data(is_ingame))
    sections, tab_order = _build_sidebar_sections(data)
    default_tab = "game" if is_ingame else "accessibility"
    raw_init = initialTab if initialTab is not None else options.get("initialCategory", None)
    norm_init = _TAB_ALIASES.get(raw_init, raw_init) if raw_init else default_tab
    if norm_init not in tab_order and tab_order:
        norm_init = tab_order[0]

    active_tab, set_active_tab = pr.use_state(norm_init)
    subpage, set_subpage = pr.use_state(None)
    gamma_val, set_gamma_val = pr.use_state(50)
    capturing_kb, set_capturing_kb = pr.use_state(None)
    pending_confirm, set_pending_confirm = pr.use_state(None)
    toast_msg, set_toast_msg = pr.use_state(None)

    ctx = _build_settings_ctx(is_ingame, capturing_kb, {
        "data": set_data, "subpage": set_subpage, "cap": set_capturing_kb,
        "confirm": set_pending_confirm, "toast": set_toast_msg,
    })

    def _handle_back():
        if subpage is not None:
            set_subpage(None)
        elif callable(onBack):
            onBack()

    def _select_tab(tid):
        set_subpage(None)
        set_capturing_kb(None)
        set_active_tab(tid)

    use_navigation_stack(_handle_back)

    def _render_page(tid):
        return _render_tab_page(tid, data, subpage, (gamma_val, set_gamma_val), ctx)

    overlays = _render_settings_overlays(pending_confirm, set_pending_confirm, toast_msg)
    return pr.Panel(
        style=pr.Style(width="100%", height="100%"),
        children=[
            OreTwoColumnLayout(
                header=OreNavigationBar(title="设置", showBack=True, onBack=_handle_back),
                sidebar=OreSideMenu(sections=sections, activeKey=active_tab, onSelect=_select_tab, scrollable=True),
                content=OrePageCache(activeKey=active_tab, renderPage=_render_page, maxCached=8),
                rightScrollable=True,
                scrollResetKey=active_tab,
                backdropTexture=options.get("backdropTexture", None),
            ),
        ] + overlays,
    )
