# -*- coding: utf-8 -*-
# pylint: disable=unexpected-keyword-arg,E1123
"""Official Bedrock 1.26.71 `EditWorld` Screen Template (`oreui/templates/worlds_edit.py`, Python 2.7).

Implements all 7 sub-tabs (`general`, `advanced`, `multiplayer`, `cheats`, `resource_packs`,
`behavior_packs`, `experimental`) + full Pack Technical Details sub-view (`显示详细技术信息`) +
Social Drawer + World Thumbnail Picker + Delete/Experimental Confirm Modals, calibrated
against `:4173/harness/index.html?route=/edit-world/world-2/<tab>`.
"""

from functools import partial
from math import floor

from ..core._page_cache import (
    coerce_utf8_bytes,
    is_page_cache_incremental_preload,
    register_page_cache_prewarm_hook,
    wrap_cached_row,
)
from ..core.metrics import get_gui_scale, get_viewport_size, snap_physical_px

from ..components import (
    HardcoreSwitch,
    OreAccordion,
    OreButton,
    OreCaption,
    OreConfirmModal,
    OreDragAndDrop,
    OreImage,
    OreModal,
    OreNavigationBar,
    OreOptionPanel,
    OreResponsiveChoice,
    OreScrollView,
    OreSegmentedControl,
    OreSideMenu,
    OreSlider,
    OreSnackbarHost,
    OreSwitch,
    OreTabBar,
    OreText,
    OreTextField,
    OreTextFieldWithButton,
    OreToastHost,
    OreTwoColumnLayout,
    ResourcePackRow,
    SemanticListItem,
    SquareIconButton,
)
from ..core import (
    NativeOrePressable,
    OreAssetImage,
    OreSubpageSlideOverlay,
    get_pyreact,
    is_touch_mode,
    palette_color,
    use_input_mode,
    use_navigation_stack,
    use_viewport,
)
from ..template_services import resolve_template_services
from ..tokens.spacing import BREAKPOINTS, rem_to_px
from ._worlds_edit_social import (
    _SIMDIST_COUNTS,
    _EditWorldSocialHost,
    _KeepMountedSimDistModal,
    _build_simdist_trigger,
    _build_thumb_modal,
)

pr = get_pyreact()

_TAB_ALIASES = {
    "resource-packs": "resource_packs",
    "behavior-packs": "behavior_packs",
    "behaviour-packs": "behavior_packs",
    "behaviour_packs": "behavior_packs",
}

_EDIT_WORLD_TABS = (
    {"key": "general", "label": "通用", "icon": "hbui/general-icon"},
    {"key": "advanced", "label": "高级", "icon": "hbui/advanced-icon"},
    {"key": "multiplayer", "label": "多人游戏", "icon": "hbui/multiplayer-icon"},
    {"key": "cheats", "label": "无敌模式", "icon": "hbui/cheats-icon"},
    {"key": "resource_packs", "label": "资源包", "icon": "hbui/resource-packs-icon"},
    {"key": "behavior_packs", "label": "行为包", "icon": "hbui/behaviour-packs-icon"},
    {"key": "experimental", "label": "实验性游戏内容", "icon": "hbui/experimental-features-icon"},
)

_MODE_DESCS = {
    0: "探索自己建造、收集、制作的神秘世界，与怪物战斗。",
    1: "没有限制地创建、建造和探索。您可以飞行，拥有无穷的材料，并且不会被怪物伤害。",
    2: "通过游戏内命令设置自己的规则，以便和其他人与游戏进行交互。",
}

_DIFF_DESCS = {
    0: "没有敌对生物，只会生成一些中立生物。饥饿条不会消耗，且生命值会随时间回复。",
    1: "会生成敌对生物，但其造成的伤害较少。饥饿条会消耗，且生命值降低至 5 颗心。",
    2: "会生成敌对生物，造成正常伤害。饥饿条会消耗，且生命值降低至一半颗心。",
    3: "会生成敌对生物，且其造成的伤害增加。饥饿条会消耗，且生命值降低为零。",
}

_ADV_TOGGLE_ROWS = (
    ("invisibleArmor", "隐形盔甲", "允许玩家在物品栏界面中隐藏已装备的盔甲", False),
    ("flatWorld", "平坦的世界", "一个可向上建造或向下挖掘的平坦世界", True),
    ("showCoordinates", "显示坐标", "显示您当前的位置", False),
    ("showDaysPlayed", "显示游玩的天数", "显示游戏内游玩的天数", False),
    ("recipesUnlock", "配方解锁", "收集材料以解锁配方书中的配方", False),
    ("firesSpreads", "火焰蔓延", "火焰可以在实体之间蔓延", False),
    ("tntExplodes", "TNT 爆炸", "红盒子会爆炸", False),
    ("mobLoot", "生物战利品", "生物在被杀时会掉落物品", False),
    ("naturalRegeneration", "自然生命恢复", "根据饥饿程度增加或减少生命值", False),
    ("tileDrops", "方块掉落", "方块被破坏时会掉落战利品", False),
    ("sleepSkipNight", "通过睡觉跳过夜晚", "晚上在床上睡觉会跳到早上", False),
)

_CHEAT_TOGGLE_ROWS = (
    ("keepInventory", "保留物品栏", "在您死后保留物品栏内的所有物品"),
    ("mobSpawning", "生物生成", "生物自然生成"),
    ("mobGriefing", "生物破坏", "生物可以移动并摧毁您的世界中的方块"),
    ("entitiesDropLoot", "实体掉落战利品", "非生物实体，如图画，在被摧毁时会掉落物品"),
    ("weatherCycle", "天气更替", "有可能下雨、下雪和出现雷暴"),
    ("commandBlocks", "命令方块", "使用命令对这些方块进行编程"),
    ("educationEdition", "Minecraft Education 功能", "启用化学工具包等教育项目"),
)

_BUS_NO_ARG = object()


def _call_bus(bus_ref, fn_key, arg=_BUS_NO_ARG):
    fn = (bus_ref.current or {}).get(fn_key)
    if not callable(fn):
        return None
    if arg is _BUS_NO_ARG:
        return fn()
    return fn(arg)


def _load_initial_world_state(world_id, world=None, services=None):
    services = resolve_template_services(services)
    if world is None:
        worlds = services.fixture("worlds_list_zh", []) or []
        world = next((w for w in worlds if coerce_utf8_bytes(w.get("id")) == world_id), None)
        if world is not None:
            world = dict(world)
            world.setdefault("worldData", (services.fixture("world_editor_zh", {}) or {}).get("worldData"))
            world.setdefault("resourcePacks", services.fixture("resource_packs_zh"))
    w_meta = world or {}
    packs = w_meta.get("resourcePacks") or {}
    w_data = w_meta.get("worldData") or {}
    adv = dict(w_data.get("advanced") or {})
    mp = dict(w_data.get("multiplayer") or {})
    ch = dict(w_data.get("cheats") or {})
    return {
        "worldId": world_id,
        "worldName": coerce_utf8_bytes(w_meta.get("name", world_id)),
        "preview": coerce_utf8_bytes(w_meta.get("previewImgPath") or "hbui/world-preview-default-fancy"),
        "fileSize": coerce_utf8_bytes(w_meta.get("fileSize", "")),
        "gameMode": int(w_meta.get("gameMode", 1)),
        "difficulty": int(w_meta.get("difficulty", 0)),
        "isHardcore": bool(w_meta.get("isHardcore", False)),
        "worldSeed": coerce_utf8_bytes(adv.get("worldSeed", "")),
        "resourcePacks": packs,
        "betaFeatures": w_data.get("betaFeatures") or (),
        "adv": adv,
        "mp": mp,
        "cheats": ch,
        "sharedPacks": False,
        "packTabs": {"resource": None, "behavior": None},
        "activeRp": [p["id"] for p in (packs.get("activeTexturePacks") or ())],
        "activeBp": [p["id"] for p in (packs.get("activeBehaviorPacks") or ())],
        "exp": dict((b["id"], bool(b.get("isEnabled", False))) for b in (w_data.get("betaFeatures") or ())),
    }


def _set_nested(mut, group_name, field_key, val):
    mut((group_name, field_key), val)


class _EditWorldStore(object):
    """Per-screen mutable store isolating EditWorld field updates to the affected leaf row."""

    def __init__(self, world_id, overlay_bus, social_bus, on_marketplace=None,
                 world=None, services=None):
        services = resolve_template_services(services)
        self.world_id = world_id
        self.source_id = world.get("id", world_id) if world is not None else world_id
        self.preview_mode = world is None and services.is_showcase
        self.overlay_bus = overlay_bus
        self.social_bus = social_bus
        self.on_marketplace = on_marketplace
        self.services = resolve_template_services(services)
        self.state = _load_initial_world_state(world_id, world, services=services)
        self.on_change = None
        self.on_delete = None
        self.on_duplicate = None
        self._subs = {}
        self.mut = self.mutate

    def subscribe(self, sub_key, callback):
        lst = self._subs.get(sub_key)
        if lst is None:
            lst = []
            self._subs[sub_key] = lst
        lst.append(callback)
        return partial(self._unsubscribe, sub_key, callback)

    def _unsubscribe(self, sub_key, callback):
        lst = self._subs.get(sub_key)
        if lst is not None and callback in lst:
            lst.remove(callback)
            if not lst:
                self._subs.pop(sub_key, None)

    def _notify(self, sub_key):
        lst = self._subs.get(sub_key)
        if lst:
            for cb in list(lst):
                cb()

    def open_thumb_modal(self):
        _call_bus(self.overlay_bus, "set_thumb", True)

    def open_simdist_modal(self):
        _call_bus(self.overlay_bus, "set_simdist", True)

    def toggle_exp(self, fid, next_val):
        val = bool(next_val)
        if val and (not any(self.state["exp"].values())):
            _call_bus(self.overlay_bus, "set_exp_confirm", fid)
            return
        self.mutate(("exp", fid), val)

    def _open_marketplace(self, pack_id):
        if callable(self.on_marketplace):
            self.on_marketplace(pack_id)
        else:
            route = "/marketplace?packId=" + coerce_utf8_bytes(pack_id) if pack_id else "/marketplace?title=&pageId="
            _call_bus(self.overlay_bus, "set_market", route)

    def duplicate_world(self):
        if callable(self.on_duplicate):
            return self.on_duplicate(self.source_id)
        if self.services.handles("oreui.worlds", "duplicate"):
            res = self.services.call("oreui.worlds", "duplicate", self.source_id)
            if self.services.is_showcase and res is not False:
                wname = coerce_utf8_bytes(self.state.get("worldName", ""))
                self.services.notify('"%s" 已复制' % wname)
            return res
        return False

    def run_host_action(self, method, *args):
        if not self.services.handles("oreui.worlds", method):
            return False
        res = self.services.call("oreui.worlds", method, self.source_id, *args)
        if self.services.is_showcase and res is not False:
            wname = coerce_utf8_bytes(self.state.get("worldName", ""))
            if method == "delete":
                self.services.notify('"%s" 已删除' % wname)
            elif method == "export":
                self.services.notify("世界导出成功")
            elif method == "startLocalWorld":
                self.services.notify("正在启动世界: " + wname)
            elif method == "startRealm":
                self.services.notify("正在连接 Realms...")
        return res

    def copy_text(self, value):
        if not self.services.handles("oreui.clipboard", "copy"):
            return False
        res = self.services.call("oreui.clipboard", "copy", value)
        if res is not False:
            self.services.notify("已复制到剪贴板")
        return True

    def _mutate_pack_list(self, op_key, val):
        if op_key == "_toggle_pack":
            kind, pid = val
            list_key = "activeBp" if kind == "behavior" else "activeRp"
            cur = list(self.state[list_key])
            pack_name = _lookup_pack_name(kind, pid, self.state["resourcePacks"])
            if pid in cur:
                cur.remove(pid)
                msg = "%s 已停用" % pack_name
            else:
                cur.insert(0, pid)
                msg = "%s 已激活" % pack_name
            self.state[list_key] = cur
            self._notify("tab_packs_" + kind)
            self.services.notify(msg)
            return
        kind, pid, target = val
        list_key = "activeBp" if kind == "behavior" else "activeRp"
        cur = list(self.state[list_key])
        if pid in cur and target in cur and pid != target:
            index = cur.index(target)
            cur.remove(pid)
            cur.insert(index, pid)
            self.state[list_key] = cur
            self._notify("tab_packs_" + kind)
            wname = coerce_utf8_bytes(self.state.get("worldName", ""))
            self.services.notify('"%s" 已保存' % wname)

    def mutate(self, key_or_tuple, val):
        if key_or_tuple == "_toast":
            self.services.notify(coerce_utf8_bytes(val))
            return
        if key_or_tuple == "_confirm_del":
            _call_bus(self.overlay_bus, "set_del", bool(val))
            return
        if key_or_tuple == "_tech_pack":
            _call_bus(self.overlay_bus, "set_tech", val)
            return
        if key_or_tuple == "_marketplace":
            self._open_marketplace(val)
            return
        if key_or_tuple == "_friend_menu":
            _call_bus(self.social_bus, "set_friend_menu", val)
            return
        if key_or_tuple in ("_toggle_pack", "_move_pack"):
            self._mutate_pack_list(key_or_tuple, val)
            if callable(self.on_change):
                self.on_change(self.source_id, key_or_tuple, val)
            return
        if isinstance(key_or_tuple, tuple):
            grp, sub = key_or_tuple
            if (grp, sub) in (("adv", "respawnRadius"), ("cheats", "randomTickSpeed")):
                val = coerce_utf8_bytes(val)
            prev_val = self.state[grp].get(sub)
            self.state[grp][sub] = val
            if grp == "adv":
                self._notify(("adv", sub))
                if sub == "sleepSkipNight":
                    self._notify(("adv", "sleepSkipNightPercent"))
            elif grp == "mp":
                self._notify("tab_mp")
                if sub == "multiplayerGame":
                    self._notify(("mp", "multiplayerGame"))
            elif grp == "cheats":
                self._notify("tab_cheats")
            elif grp == "packTabs":
                if prev_val != val:
                    self._notify("tab_packs_" + str(sub))
            elif grp == "exp":
                self._notify(("exp", sub))
            if grp != "packTabs" and prev_val != val and callable(self.on_change):
                self.on_change(self.source_id, key_or_tuple, val)
            return
        if key_or_tuple in ("worldName", "worldSeed", "preview", "fileSize"):
            val = coerce_utf8_bytes(val)
        prev_shared = bool(self.state.get("sharedPacks", False)) if key_or_tuple == "sharedPacks" else False
        changed = self.state.get(key_or_tuple) != val
        self.state[key_or_tuple] = val
        if changed and callable(self.on_change):
            self.on_change(self.source_id, key_or_tuple, val)
        if key_or_tuple == "sharedPacks":
            self._notify("tab_packs_resource")
            if (not prev_shared) and bool(val):
                self.services.notify("全局包已停用")
        else:
            self._notify(key_or_tuple)


def _use_store_value(store, sub_key, reader):
    val, set_val = pr.use_state(reader)

    def _sub():
        return store.subscribe(sub_key, lambda: set_val(reader()))

    pr.use_effect(_sub, (store, sub_key))
    return val


def _use_store_tick(store, sub_key):
    _tick, set_tick = pr.use_state(0)

    def _sub():
        return store.subscribe(sub_key, lambda: set_tick(lambda n: n + 1))

    pr.use_effect(_sub, (store, sub_key))


def _compute_sidebar_thumb_metrics(vp_w, touch):
    col_w = vp_w * 0.3333333
    if vp_w >= BREAKPOINTS["desktop"]:
        grid_w = min(BREAKPOINTS["desktop"], vp_w - 24.0)
        col_w = grid_w / 3.0 - 8.0 - (0.0 if touch else 8.0)
    # Blink stores the column and percentage height in 1/64 physical pixels.
    units = get_gui_scale() * 64.0
    thumb_w = max(72.0, floor(col_w * units) / units - 18.0)
    css_height = floor(thumb_w * units * 9.0 / 16.0) / units
    thumb_h = snap_physical_px(css_height)
    thumb_w = snap_physical_px(thumb_w)
    remainder = (css_height - thumb_h) * get_gui_scale()
    return thumb_w, thumb_h, units, remainder


@pr.Component
def _SidebarPreviewHeader(store=None, vpW=480.0, touch=False, onPlay=None):
    preview_src = _use_store_value(store, "preview", lambda: store.state["preview"])
    mp_on = _use_store_value(
        store,
        ("mp", "multiplayerGame"),
        lambda: bool((store.state.get("mp") or {}).get("multiplayerGame", True)),
    )
    thumb_w, thumb_h, units, _rem = _compute_sidebar_thumb_metrics(vpW, touch)

    def _handle_play():
        if callable(onPlay):
            onPlay()
        else:
            store.run_host_action("startLocalWorld")

    return pr.Panel(
        style=pr.Style(width="100%", paddingHorizontal=8.0, paddingTop=8.0, flexDirection=pr.FlexDirection.column, flexShrink=0),
        children=[
            pr.Panel(
                style=pr.Style(width=thumb_w, height=thumb_h + 2.0, flexShrink=0),
                children=[
                    pr.Image(
                        color=palette_color("border_dark"),
                        style=pr.Style(position=pr.Position.absolute, left=0, right=0, top=0, bottom=0),
                    ),
                    OreAssetImage(
                        src=preview_src, width=thumb_w - 2.0, height=thumb_h, fit="cover", smooth=True,
                        style=pr.Style(position=pr.Position.absolute, left=1.0, top=1.0, zIndex=2),
                    ),
                    SquareIconButton(
                        key="edit-thumbnail-button",
                        testId="edit-thumbnail-button",
                        icon="EditImage", role="neutral", size=22.0, iconSize=12.0, bottomLip=0.0,
                        skinPrefix="btn_flat_neutral",
                        onClick=store.open_thumb_modal,
                        style=pr.Style(position=pr.Position.absolute, left=4.0, bottom=4.0, zIndex=4),
                    ),
                ],
            ),
            pr.Panel(style=pr.Style(height=4.0)),
            OreButton(label="游戏", role="primary", size="lg", fullWidth=True, onClick=_handle_play),
            pr.Panel(style=pr.Style(height=2.0)),
            OreButton(
                label="在 Realms 上开始游戏", role="realms", size="md", fullWidth=True,
                disabled=((not mp_on) or
                          not store.services.handles("oreui.worlds", "startRealm")),
                skinPrefix="btn_settings" if (not mp_on) else None,
                onClick=partial(store.run_host_action, "startRealm"),
                style=pr.Style(top=1.0 / units),
            ),
        ],
    )


def _world_choice(vp_w, title, options, value, on_change, **extra):
    # Official Bedrock 1.26.71 `que + IK` responsive choice in the 66.66666% pane.
    pane_width = min(float(vp_w), BREAKPOINTS["desktop"]) * 0.6666666
    return OreResponsiveChoice(
        options=options,
        value=value,
        onChange=on_change,
        title=title,
        disabled=bool(extra.get("disabled", False)),
        paneWidth=pane_width,
        wrapToggleText=True,
    )


@pr.Component
def _WorldNameRow(store=None):
    wname = _use_store_value(store, "worldName", lambda: store.state["worldName"])
    return OreOptionPanel(
        style=pr.Style(paddingBottom=8.0),
        children=OreTextField(label="世界名称", value=coerce_utf8_bytes(wname), onChange=partial(store.mut, "worldName")),
    )


@pr.Component
def _GameModeRow(store=None, vpW=480.0):
    mode = _use_store_value(store, "gameMode", lambda: store.state["gameMode"])
    return OreOptionPanel(
        title="游戏模式",
        description=_MODE_DESCS.get(mode, _MODE_DESCS[0]),
        children=wrap_cached_row(
            "cw_gm_seg",
            _world_choice(
                vpW, "游戏模式", [("生存", 0), ("创造", 1), ("冒险", 2)],
                mode, partial(store.mut, "gameMode"),
            ),
        ),
    )


@pr.Component
def _DifficultyRow(store=None, vpW=480.0):
    diff = _use_store_value(store, "difficulty", lambda: store.state["difficulty"])
    diff_opts = [("和平", 0), ("简单", 1), ("一般", 2), ("困难", 3)]
    return OreOptionPanel(
        title="难度",
        description=_DIFF_DESCS.get(diff, _DIFF_DESCS[0]),
        children=_world_choice(vpW, "难度", diff_opts, diff, partial(store.mut, "difficulty")),
    )


@pr.Component
def _GeneralTab(store=None, vpW=480.0):
    st = store.state
    mut = store.mut
    return pr.Panel(
        style=pr.Style(width="100%", flexDirection=pr.FlexDirection.column),
        children=[
            wrap_cached_row("cw_gen_name", _WorldNameRow(store=store)),
            wrap_cached_row("cw_gen_mode", _GameModeRow(store=store, vpW=vpW)),
            wrap_cached_row("cw_gen_diff", _DifficultyRow(store=store, vpW=vpW)),
            wrap_cached_row(
                "cw_gen_hc",
                OreOptionPanel(
                    title="极限", description="如果死了，就不能重生。祝你好运！你会需要它。", disabled=True,
                    control=HardcoreSwitch(checked=st["isHardcore"], disabled=True),
                ),
            ),
            wrap_cached_row(
                "cw_gen_files",
                OreOptionPanel(
                    title="文件管理",
                    description="大小：%s - 上次保存时间：-" % coerce_utf8_bytes(st["fileSize"]),
                    showDivider=False,
                    children=pr.Panel(
                        style=pr.Style(width="100%", flexDirection=pr.FlexDirection.column, gap=2.0),
                        children=[
                            pr.Panel(
                                style=pr.Style(width="100%", flexDirection=pr.FlexDirection.row, gap=4.0),
                                children=[
                                    OreButton(label="复制世界", role="secondary", onClick=store.duplicate_world,
                                              disabled=not (
                                                  store.preview_mode or callable(store.on_duplicate) or
                                                  store.services.handles("oreui.worlds", "duplicate")
                                              ),
                                              style=pr.Style(flexGrow=1, flexShrink=0, flexBasis=0)),
                                    OreButton(label="删除世界", role="destructive", onClick=partial(mut, "_confirm_del", True),
                                              disabled=not (
                                                  store.preview_mode or callable(store.on_delete) or
                                                  store.services.handles("oreui.worlds", "delete")
                                              ),
                                              style=pr.Style(flexGrow=1, flexShrink=0, flexBasis=0)),
                                ],
                            ),
                            OreButton(
                                label="导出世界", role="secondary", fullWidth=True,
                                disabled=not store.services.handles("oreui.worlds", "export"),
                                onClick=partial(store.run_host_action, "export"),
                            ),
                        ],
                    ),
                ),
            ),
        ],
    )


@pr.Component
def _AdvSwitchRow(store=None, spec=None, last=False):
    field_key, title, desc, locked = spec
    checked = bool(_use_store_value(store, ("adv", field_key), lambda: store.state["adv"].get(field_key, False)))
    on_chg = partial(_set_nested, store.mut, "adv", field_key)
    return OreOptionPanel(
        key="adv_" + field_key, title=title, description=desc, disabled=locked,
        showDivider=not last,
        onRowClick=partial(on_chg, not checked) if not locked else None,
        control=OreSwitch(checked=checked, disabled=locked, onChange=on_chg),
    )


def _sleep_percent_text(value):
    if value > 100:
        return "已禁用"
    if value == 0:
        return "一"
    label = "所有" if value == 100 else "大部分"
    if value <= 50:
        label = "半数" if value == 50 else "部分"
    return "%s(%d%%)" % (label, value)


@pr.Component
def _SleepPercentRow(store=None):
    def _read():
        adv = store.state["adv"]
        return (int(adv.get("sleepSkipNightPercent", 100)), bool(adv.get("sleepSkipNight", False)))

    percent, skip_on = _use_store_value(store, ("adv", "sleepSkipNightPercent"), _read)
    return OreOptionPanel(
        key="adv_sleep_percent",
        children=OreSlider(
            title="需要睡觉的玩家", value=min(percent, 100),
            minValue=0, maxValue=100, step=1, showSteps=False,
            disabled=(not skip_on),
            valueText=_sleep_percent_text(percent),
            description="必须有多少名玩家躺在床上才能跳过夜晚？",
            onChange=partial(_set_nested, store.mut, "adv", "sleepSkipNightPercent"),
        ),
    )


@pr.Component
def _RespawnRadiusRow(store=None):
    raw_val = _use_store_value(store, ("adv", "respawnRadius"), lambda: store.state["adv"].get("respawnRadius", 10))
    return OreOptionPanel(
        key="adv_respawn_radius",
        children=OreTextField(
            label="重生半径",
            value=coerce_utf8_bytes(raw_val),
            maxLength=8, placeholder="5",
            helperText="当您死亡且未设置自定义生成点时，在此方块的半径范围内重生（最大值为 128）",
            onChange=partial(_set_nested, store.mut, "adv", "respawnRadius"),
        ),
    )


@pr.Component
def _SimDistRow(store=None, vpW=480.0):
    distance = int(_use_store_value(store, ("adv", "simulationDistance"), lambda: store.state["adv"].get("simulationDistance", 8)))
    options = [("%d 个区块" % count, count) for count in _SIMDIST_COUNTS]
    pane_width = min(float(vpW), BREAKPOINTS["desktop"]) * 0.6666666
    if pane_width < rem_to_px(15 * len(options)):
        ctrl = _build_simdist_trigger(distance, store.open_simdist_modal)
    else:
        ctrl = OreSegmentedControl(options=options, value=distance,
                                   onChange=partial(_set_nested, store.mut, "adv", "simulationDistance"))
    return OreOptionPanel(
        key="adv_sim_dist", title="模拟距离",
        description="游戏加载并应用玩家 %dx%d 方块范围内的更改" % (distance * 16, distance * 16),
        children=ctrl,
    )


def _adv_total_height(vp_w):
    pane_width = min(float(vp_w), BREAKPOINTS["desktop"]) * 0.6666666
    simdist_h = 61.0 if pane_width < rem_to_px(15 * len(_SIMDIST_COUNTS)) else 66.0
    return 652.0 + simdist_h


def _use_progressive_hydration(tab_key, total_est_h, fold_px, is_initial_active):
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

    pr.use_effect(_reg, (tab_key, need_defer))
    return hydrated


def _build_adv_tail_rows(store, vp_w, hydrated, cum_h, fold_px, total_h):
    tail_specs = (
        (52.0, lambda: wrap_cached_row("cw_adv_sleep_pct", _SleepPercentRow(store=store))),
        (32.0, lambda: wrap_cached_row(
            "cw_adv_imm",
            _AdvSwitchRow(key="adv_immediateRespawn", store=store,
                          spec=("immediateRespawn", "立即重生", "跳过“你死了！”菜单并立即重生", False)),
        )),
        (32.0, lambda: wrap_cached_row(
            "cw_adv_explode",
            _AdvSwitchRow(key="adv_respawnBlocksExplode", store=store,
                          spec=("respawnBlocksExplode", "重生方块爆炸", "重生锚和床会爆炸", False)),
        )),
        (60.0, lambda: wrap_cached_row("cw_adv_radius", _RespawnRadiusRow(store=store))),
        (66.0, lambda: wrap_cached_row("cw_adv_simdist", _SimDistRow(store=store, vpW=vp_w))),
        (32.0, lambda: wrap_cached_row(
            "cw_adv_map",
            _AdvSwitchRow(key="adv_startWithMap", store=store,
                          spec=("startWithMap", "初始地图", "用空地图生成以探索您的世界", True)),
        )),
        (32.0, lambda: wrap_cached_row(
            "cw_adv_bonus",
            _AdvSwitchRow(key="adv_bonusChest", store=store,
                          spec=("bonusChest", "奖励箱子", "在包含物品的箱子附近生成以开始冒险", True)),
        )),
    )
    out = []
    for row_h, builder in tail_specs:
        if (not hydrated) and cum_h >= fold_px:
            break
        out.append(builder())
        cum_h += row_h
    if not hydrated:
        rem_h = max(0.0, total_h - cum_h)
        if rem_h > 0.0:
            out.append(pr.Panel(key="deferred_tail_advanced", style=pr.Style(width="100%", height=rem_h, flexShrink=0)))
    return out


@pr.Component
def _AdvancedTab(store=None, vpW=480.0, initialActive=False):
    vp_h = float(get_viewport_size()[1])
    fold_px = max(210.0, vp_h - 28.0)
    total_h = _adv_total_height(vpW)
    hydrated = _use_progressive_hydration("advanced", total_h, fold_px, initialActive)
    seed_str = coerce_utf8_bytes(store.state["worldSeed"])
    rows = [
        wrap_cached_row(
            "cw_adv_seed",
            OreOptionPanel(
                children=OreTextFieldWithButton(
                    label="世界种子",
                    value=seed_str,
                    readOnly=True,
                    buttonLabel="复制种子",
                    buttonWidth=80.0,
                    gap=4.0,
                    helperText="为魔法般创造您的世界的算法提供指引",
                    onButtonClick=partial(store.copy_text, seed_str),
                ),
            ),
        ),
    ]
    cum_h = 74.0
    for spec in _ADV_TOGGLE_ROWS:
        if (not hydrated) and cum_h >= fold_px:
            break
        key = spec[0]
        rows.append(wrap_cached_row("cw_adv_" + key, _AdvSwitchRow(key="adv_" + key, store=store, spec=spec)))
        cum_h += 38.0
    rows.extend(_build_adv_tail_rows(store, vpW, hydrated, cum_h, fold_px, total_h))
    return pr.Panel(style=pr.Style(width="100%", flexDirection=pr.FlexDirection.column), children=rows)


def _world_section(title, caption=None):
    return pr.Panel(
        style=pr.Style(width="100%", paddingLeft=12.0, paddingTop=12.0, paddingBottom=2.0, flexShrink=0),
        children=[
            OreText(content=title, variant="section_heading", style=pr.Style(height=12.0)),
            OreCaption(content=caption) if caption else None,
        ],
    )


_ACCESS_OPTIONS = [("受邀玩家", 1), ("好友", 2), ("好友的好友", 3)]
_ACCESS_HINTS = {
    1: "任何您发送直接邀请的人都可以加入",
    2: "你已添加为 Minecraft 好友的任何人都可以加入",
    3: "你的 Minecraft 好友的好友可以加入",
}
_PERMISSION_OPTIONS = (
    {"label": "游客", "value": 0, "icon": "hbui/visitor_0_5x_icon-e83f3b367fe53cc2a9c67e87ab59d883", "iconHeight": 11.0},
    {"label": "成员", "value": 1, "icon": "hbui/member_0_5x_icon-a358584e5d61dc44c0d36068d8011e95"},
    {"label": "操作员", "value": 2, "icon": "hbui/operator_0_5x_icon-1ecc8a75ac3bcdea5c214cb190b9a2da"},
)
_PERMISSION_HINTS = {
    0: "游客只能观察您的世界，无法进行互动",
    1: "成员可以建造、挖掘、攻击玩家和生物，并与物品和实体进行互动",
    2: "除成员拥有的权利之外，操作员还可以传送和使用命令",
}


@pr.Component
def _MultiplayerTab(store=None, vpW=480.0):
    _use_store_tick(store, "tab_mp")
    mp = store.state["mp"]
    mut = store.mut
    enabled = bool(mp.get("multiplayerGame", True)) and mp.get("multiplayerSupported", True)
    access = mp.get("playerAccess")
    permission = mp.get("playerPermissions")

    def toggle(field, title, caption, disabled):
        checked = bool(mp.get(field))
        on_chg = partial(_set_nested, mut, "mp", field)
        return OreOptionPanel(
            title=title, description=caption, disabled=disabled,
            onRowClick=partial(on_chg, not checked) if not disabled else None,
            control=OreSwitch(checked=checked, disabled=disabled, onChange=on_chg),
        )

    def choice(field, title, choices, caption=None, above=False):
        disabled = not enabled or (field == "platformPlayerAccess" and not mp.get("platformPlayerAccessEnabled"))
        return OreOptionPanel(
            title=title, description=caption, descriptionAbove=above, disabled=disabled,
            children=_world_choice(vpW, title, choices, mp.get(field), partial(_set_nested, mut, "mp", field), disabled=disabled),
        )

    rows = [
        toggle("multiplayerGame", "多人游戏", "其他玩家可以加入你的世界", not mp.get("multiplayerSupported", True)),
        _world_section("设置"),
    ]
    if mp.get("platformPlayerAccessSupported"):
        choices = _ACCESS_OPTIONS if mp.get("platformPlayerInviteAccessSupported") else _ACCESS_OPTIONS[1:]
        rows.append(choice("platformPlayerAccess", "玩家访问", choices))
    rows.extend([
        choice("playerAccess", "Microsoft 玩家访问权限", _ACCESS_OPTIONS, _ACCESS_HINTS.get(access)),
        choice("playerPermissions", "默认玩家权限", _PERMISSION_OPTIONS,
               _PERMISSION_HINTS.get(permission)),
        toggle("visibleToLanPlayers", "对局域网内玩家可见", "本地网络上的玩家可以加入您的世界", not enabled),
        toggle("friendlyFire", "误伤", "玩家可以互相伤害", not enabled),
        choice("playerWaypointsMode", "玩家航点", [("关", 0), ("所有人", 1)],
               "选择在定位栏上显示为航点的玩家", True),
    ])
    return pr.Panel(style=pr.Style(width="100%", flexDirection=pr.FlexDirection.column), children=rows)


@pr.Component
def _CheatsTab(store=None, vpW=480.0, daylightOptions=None):
    _use_store_tick(store, "tab_cheats")
    ch = store.state["cheats"]
    mut = store.mut
    enabled = bool(ch.get("cheatsEnabled", False))
    daylight = int(ch.get("daylightCycle", 0))
    hints = {0: "游戏内以正常时间流逝，从白天到晚上", 1: "游戏内时间锁定为中午", 2: "游戏内时间锁定为当前时间"}
    dl_opts = daylightOptions if daylightOptions is not None else [("普通", 0), ("终为白日", 1), ("锁定时间", 2)]
    rows = [
        OreOptionPanel(
            title="无敌模式",
            description="使用作弊设置自定义游戏",
            onRowClick=partial(_set_nested, mut, "cheats", "cheatsEnabled", not enabled),
            control=OreSwitch(checked=enabled, onChange=partial(_set_nested, mut, "cheats", "cheatsEnabled")),
        ),
        _world_section("作弊设置"),
        OreOptionPanel(
            title="日照时长",
            description=hints.get(daylight),
            disabled=not enabled,
            children=_world_choice(
                vpW,
                "日照时长",
                dl_opts,
                daylight,
                partial(_set_nested, mut, "cheats", "daylightCycle"),
                disabled=not enabled,
            ),
        ),
    ]
    for f_key, title, desc in _CHEAT_TOGGLE_ROWS:
        checked = bool(ch.get(f_key, False))
        on_chg = partial(_set_nested, mut, "cheats", f_key)
        rows.append(
            OreOptionPanel(
                key="ch_" + f_key,
                title=title,
                description=desc,
                disabled=not enabled,
                onRowClick=partial(on_chg, not checked) if enabled else None,
                control=OreSwitch(checked=checked, disabled=not enabled, onChange=on_chg),
            )
        )
    rows.append(
        OreOptionPanel(
            key="ch_tick",
            disabled=not enabled,
            children=OreTextFieldWithButton(
                label="随机刻速度",
                value=coerce_utf8_bytes(ch.get("randomTickSpeed", ch.get("tickSpeed", 1))),
                disabled=not enabled,
                buttonLabel="重置",
                buttonWidth=80.0,
                helperText="影响某些方块的行为，如植被生长和腐烂的速度（最多 4096）",
                onChange=partial(_set_nested, mut, "cheats", "randomTickSpeed"),
                onButtonClick=partial(_set_nested, mut, "cheats", "randomTickSpeed", "1"),
            ),
        )
    )
    return pr.Panel(style=pr.Style(width="100%", flexDirection=pr.FlexDirection.column), children=rows)


def _collect_pack_pool(kind, raw):
    if kind == "behavior":
        return list(raw.get("activeBehaviorPacks") or ()) + list(raw.get("availableBehaviorPacks") or ())
    return list(raw.get("activeTexturePacks") or ()) + list(raw.get("availableTexturePacks") or ())


def _lookup_pack_name(kind, pid, raw):
    for pack in _collect_pack_pool(kind, raw):
        if pack.get("id") == pid:
            name = pack.get("name")
            if name:
                return coerce_utf8_bytes(name)
    return "Pack"


def _render_pack_tech_details(info, on_back):
    # Match the offline manifest-validation bridge for the sample world's packs.
    pack, kind = info
    pid = coerce_utf8_bytes(pack.get("contentId") or pack["id"])
    suffix = "".join(ch for ch in pid.lower() if ch in "0123456789abcdef")
    kind_label = {"resource": "资源包（当前世界已激活）", "behavior": "行为包（当前世界已激活）", "global": "全局资源包"}
    fields = (
        ("内容 ID (Content ID)", pid),
        ("包 UUID", "f47ac10b-58cc-4372-a567-" + suffix.ljust(12, "0")[:12]),
        ("清单格式版本", "2"),
        ("包版本", "1.26.71"),
        ("最低引擎版本", "1.26.0"),
        ("模块类型", "data / script" if kind == "behavior" else "resources"),
        ("能力声明", "script_eval" if kind == "behavior" else "pbr, raytraced"),
        ("依赖检查", "全部依赖已满足，无缺失项"),
    )
    rows = [
        SemanticListItem(title=pack["name"], subtitle=pack.get("description", ""),
                         src=pack.get("imagePath"), thumbnailSize=32.0, meta=kind_label[kind]),
        OreText(content="✓ 清单校验通过 · 0 错误 · 0 警告"),
        OreCaption(content=pack.get("size", "")),
        OreText(content="Manifest 清单元数据 (manifest.json)", variant="row_title"),
    ]
    for title, value in fields:
        rows.append(pr.Panel(
            style=pr.Style(width="100%", flexDirection=pr.FlexDirection.row),
            children=[
                OreCaption(content=title, style=pr.Style(width="30%")),
                OreText(content=value, style=pr.Style(flexGrow=1, flexShrink=1)),
            ],
        ))
    rows.extend([
        OreCaption(content="路由 /manifest-validation/%s 由原生 JSON UI 界面接管。" % pid),
        OreButton(label="返回上一页", onClick=on_back),
    ])
    return pr.Panel(
        key="pack_technical_details",
        style=pr.Style(position=pr.Position.absolute, left=0, top=0, right=0, bottom=0, zIndex=200),
        children=[
            pr.Image(color=palette_color("bg_dark"),
                     style=pr.Style(position=pr.Position.absolute, left=0, top=0, right=0, bottom=0)),
            OreNavigationBar(title="技术详细信息", onBack=on_back),
            OreScrollView(
                style=pr.Style(width="100%", flexBasis=0, flexGrow=1, flexShrink=1),
                contentStyle=pr.Style(alignItems=pr.AlignItems.center),
                children=pr.Panel(style=pr.Style(width="100%", maxWidth=420.0, padding=10.0, gap=4.0), children=rows),
            ),
        ],
    )


def _render_marketplace_bridge(route, on_back):
    return pr.Panel(
        key="marketplace_bridge",
        style=pr.Style(position=pr.Position.absolute, left=0, top=0, right=0, bottom=0, zIndex=200),
        children=[
            pr.Image(color=palette_color("bg_dark"),
                     style=pr.Style(position=pr.Position.absolute, left=0, top=0, right=0, bottom=0)),
            OreNavigationBar(title="原生 JSON UI 桥接页面", onBack=on_back),
            pr.Panel(
                style=pr.Style(width="100%", maxWidth=420.0, alignSelf=pr.AlignSelf.center, padding=10.0, gap=4.0),
                children=[
                    OreText(content="此页面由原生 JSON UI 引擎接管", variant="row_title"),
                    OreCaption(content="国际基岩版 1.26.71 在导航至路由 %s 时打开传统 JSON UI 界面。" % coerce_utf8_bytes(route)),
                    OreButton(label="返回上一页", onClick=on_back),
                ],
            ),
        ],
    )


def _pack_row(kind, active, mut, pack, handle=None, disabled=False, style=None):
    pid = pack["id"]
    details = active and pid != "minecraft"
    marketplace = pack.get("isMarketplaceItem")
    return ResourcePackRow(
        key="pack_" + pid,
        name=pack["name"], description=pack.get("description", ""), sizeText=pack.get("size", ""),
        src=pack.get("imagePath"), active=active, expandable=True, handle=handle, disabled=disabled,
        marketplace=marketplace, style=style,
        onMarketplace=partial(mut, "_marketplace", pid) if marketplace else None,
        onDetails=partial(mut, "_tech_pack", (pack, kind)) if details else None,
        onToggle=partial(mut, "_toggle_pack", (kind, pid)) if kind != "global" else None,
    )


def _pack_empty(title, description):
    return pr.Panel(
        style=pr.Style(width="100%", flexShrink=0),
        children=[
            pr.Image(color=palette_color("border_dark"), style=pr.Style(position=pr.Position.absolute, left=0, top=0, right=0, bottom=0)),
            pr.Image(color=palette_color("bg_dark"), style=pr.Style(position=pr.Position.absolute, left=1, top=1, right=1, bottom=1)),
            pr.Panel(
                style=pr.Style(width="100%", padding=9.0, alignItems=pr.AlignItems.center),
                children=[
                    OreText(content=title, variant="row_title", align=pr.TextAlignment.center),
                    OreText(content=description, variant="body", color=palette_color("text_dim"), align=pr.TextAlignment.center),
                ],
            ),
        ],
    )


def _pack_group_title(title, gap=0.0):
    return pr.Panel(
        style=pr.Style(width="100%", height=14.0, marginTop=gap, flexShrink=0),
        children=[
            pr.Image(color=palette_color("border_dark"),
                     style=pr.Style(position=pr.Position.absolute, left=0, right=0, bottom=0, height=4.0, zIndex=1)),
            pr.Image(color=palette_color("bg_surface"),
                     style=pr.Style(position=pr.Position.absolute, left=1.0, right=1.0, bottom=0, height=3.0, zIndex=1)),
            pr.Panel(
                style=pr.Style(paddingLeft=4.0, paddingRight=5.5, paddingTop=1.0, height=11.0, alignSelf=pr.AlignSelf.flex_start, zIndex=2),
                children=[
                    pr.Image(color=palette_color("border_dark"),
                             style=pr.Style(position=pr.Position.absolute, left=-4, top=-1, right=-5.5, bottom=0)),
                    pr.Image(color=palette_color("bg_surface"),
                             style=pr.Style(position=pr.Position.absolute, left=-3, top=0, right=-4.5, bottom=0)),
                    OreText(content=title, style=pr.Style(zIndex=2)),
                ],
            ),
        ],
    )


def _active_pack_rows(kind, packs, shared, mut, pack_data):
    rows = []
    if kind == "resource":
        rows.append(_pack_group_title("本地"))
    if packs:
        def _move(source, target):
            mut("_move_pack", (kind, source, target))

        rows.append(OreDragAndDrop(items=packs, renderItem=partial(_pack_row, kind, True, mut), onDrop=_move))
        if len(packs) > 1:
            rows.append(OreCaption(content="如果多个包对同一资产进行了更改，则将应用最高排名包所做的更改。", style=pr.Style(marginTop=2.0)))
    elif kind == "behavior":
        rows.append(_pack_empty("无活跃行为包", "改变世界中的物品和生物的行为方式。在“可用”下开始操作"))
    else:
        rows.append(_pack_empty("无活跃的资源包", "是否想改变世界的外观？请尝试激活“可用”下的资源包。"))
    if kind == "resource":
        rows.append(_pack_group_title("全局", gap=11.0))
        global_packs = list(pack_data.get("globalTexturePacks", ()))
        global_packs.append({
            "id": "minecraft", "name": "Minecraft 材质包", "imagePath": "hbui/minecraft-texture-pack",
            "description": "默认的《我的世界》图形，现已新增了时尚的新材质！",
        })
        for index, pack in enumerate(global_packs):
            rows.append(_pack_row("global", True, mut, pack, disabled=shared and pack["id"] != "minecraft",
                                  style=pr.Style(marginTop=-1.0 if index else 0.0)))
        rows.append(pr.Panel(style=pr.Style(height=1.0, flexShrink=0)))
        rows.append(OreCaption(content="全局包适用于你的所有世界。当“共享的本地包”处于打开状态时，全局包被停用。"))
    return rows


def _available_pack_rows(kind, packs, mut):
    owned = [
        _pack_row(kind, False, mut, p, style=pr.Style(marginTop=-1.0 if idx else 0.0))
        for idx, p in enumerate(packs)
    ]
    if kind == "behavior":
        if owned:
            return [pr.Panel(style=pr.Style(width="100%", marginBottom=-1.0, flexShrink=0), children=owned)]
        return [_pack_empty("无更多可用的行为包", "前往市场或在线查找包，以不同的方式玩您的世界！")]
    empty = _pack_empty("无更多可用的资源包", "前往市场或在线查找包，以不同的方式玩您的世界！")
    get_more_row = pr.Panel(
        style=pr.Style(width="100%", height=34.0, marginTop=2.0, flexShrink=0),
        children=[
            pr.Image(color=palette_color("border_dark"),
                     style=pr.Style(position=pr.Position.absolute, left=0, top=0, right=0, bottom=0, zIndex=1)),
            pr.Panel(
                style=pr.Style(position=pr.Position.absolute, left=1.0, top=1.0, right=1.0, bottom=1.0, zIndex=2),
                children=NativeOrePressable(
                    skinPrefix="pack_cell", pressOffset=0.0, sound="random.click",
                    onClick=partial(mut, "_marketplace", None),
                    style=pr.Style(width="100%", height="100%"),
                    children=pr.Panel(
                        style=pr.Style(width="100%", height="100%", paddingLeft=4.0, paddingRight=6.0,
                                       flexDirection=pr.FlexDirection.row, alignItems=pr.AlignItems.center, gap=6.0),
                        children=[
                            pr.Panel(
                                style=pr.Style(width=24.0, height=24.0, alignItems=pr.AlignItems.center, justifyContent=pr.JustifyContent.center, flexShrink=0),
                                children=OreImage(textureId="hbui/marketplace-icon", style=pr.Style(width=24.0, height=24.0)),
                            ),
                            pr.Panel(
                                style=pr.Style(flexGrow=1, flexShrink=1, flexDirection=pr.FlexDirection.column, gap=1.0),
                                children=[
                                    OreText(content="获取更多包", variant="row_title", singleLine=True),
                                    OreCaption(content="市场中有数百种包可用", singleLine=True),
                                ],
                            ),
                        ],
                    ),
                ),
            ),
        ],
    )
    return [
        OreAccordion(title="已拥有", count=len(owned), children=owned or [empty], dark=True),
        OreAccordion(title="Marketplace Pass", count=0, children=empty, dark=True, style=pr.Style(marginTop=2.0)),
        get_more_row,
    ]


@pr.Component
def _PacksTab(store=None, kind="resource"):
    _use_store_tick(store, "tab_packs_" + kind)
    st = store.state
    mut = store.mut
    selected = st["packTabs"][kind]
    active_ids = st["activeBp"] if kind == "behavior" else st["activeRp"]
    rows = []
    if kind == "resource":
        shared_on = bool(st["sharedPacks"])
        rows.append(OreOptionPanel(
            title="共享包", description="系统要求玩家下载所有本地包，才能加入游戏。",
            onRowClick=partial(mut, "sharedPacks", not shared_on),
            control=OreSwitch(checked=shared_on, onChange=partial(mut, "sharedPacks")),
        ))
    tabs = OreTabBar(
        tabs=[("active", "活跃"), ("available", "可用")], activeKey=selected,
        onChange=partial(_set_nested, mut, "packTabs", kind), showKeyHints=bool(selected),
        overlayHints=True,
        seamRemainder=-1.0 / 64.0,
        style=pr.Style(height=24.0),
    )
    content = [tabs, pr.Panel(style=pr.Style(height=4.0, flexShrink=0))]
    if selected:
        pool = _collect_pack_pool(kind, st["resourcePacks"])
        if selected == "active":
            by_id = dict((p["id"], p) for p in pool)
            active = [by_id[pid] for pid in active_ids if pid in by_id]
            content.extend(_active_pack_rows(kind, active, st["sharedPacks"], mut, st["resourcePacks"]))
        else:
            available = [p for p in pool if p["id"] not in active_ids]
            content.extend(_available_pack_rows(kind, available, mut))
    rows.append(pr.Panel(
        style=pr.Style(width="100%", paddingHorizontal=6.0, paddingTop=4.0, paddingBottom=8.0, flexShrink=0),
        children=content,
    ))
    return pr.Panel(style=pr.Style(width="100%", flexShrink=0), children=rows)


def _experiment_category(feature):
    return feature.get("category", 0)


@pr.Component
def _ExpSwitchRow(store=None, fid="", title="", desc="", locked=False):
    checked = bool(_use_store_value(store, ("exp", fid), lambda: store.state["exp"].get(fid, False)))
    on_chg = partial(store.toggle_exp, fid)
    return OreOptionPanel(
        key="exp_" + fid,
        title=title,
        description=desc,
        disabled=locked,
        onRowClick=partial(on_chg, not checked) if not locked else None,
        control=OreSwitch(checked=checked, disabled=locked, onChange=on_chg),
    )


@pr.Component
def _ExperimentalTab(store=None):
    betas = store.state["betaFeatures"]
    rows = [
        pr.Panel(
            style=pr.Style(width="100%", paddingHorizontal=12.0, paddingVertical=6.0),
            children=pr.Panel(
                style=pr.Style(width="100%", paddingVertical=2.0, alignItems=pr.AlignItems.center),
                children=[
                    pr.Image(color=pr.Color(46 / 255.0, 107 / 255.0, 229 / 255.0),
                             style=pr.Style(position=pr.Position.absolute, left=0, right=0, top=-2.0, bottom=-2.0)),
                    OreText(content="实验性游戏内容是潜在的新功能。可能会发生错误，请小心。",
                            variant="row_title", align=pr.TextAlignment.center, style=pr.Style(zIndex=2)),
                ],
            ),
        ),
    ]
    sections = {0: ("游戏", "能更改您的世界的运行方式"), 1: ("图形", "更改你的世界外观")}
    previous = None
    for feat in sorted(betas, key=_experiment_category):
        category = _experiment_category(feat)
        if category != previous and category in sections:
            title, caption = sections[category]
            rows.append(_world_section(title, caption))
        previous = category
        fid = feat["id"]
        locked = bool(feat.get("isTogglePermanentlyDisabled", False))
        rows.append(
            _ExpSwitchRow(
                key="exp_" + fid,
                store=store,
                fid=fid,
                title=feat.get("title", fid),
                desc=feat.get("description", ""),
                locked=locked,
            )
        )
    return pr.Panel(style=pr.Style(width="100%", flexDirection=pr.FlexDirection.column), children=rows)


def _use_deferred_social_bus(social_bus):
    """Defer mounting `_EditWorldSocialHost` to idle prewarm tick 1 when incremental preload is active."""
    inc_mode = is_page_cache_incremental_preload()
    social_mounted, set_social_mounted = pr.use_state(not inc_mode)
    social_mounted_ref = pr.use_ref(social_mounted)
    social_mounted_ref.current = social_mounted
    inner_bus = pr.use_ref({})
    pending = pr.use_ref([])

    def _proxy_social(method, val):
        fn = (inner_bus.current or {}).get(method)
        if callable(fn):
            fn(val)
            return
        pending.current.append((method, val))
        if not social_mounted_ref.current:
            social_mounted_ref.current = True
            set_social_mounted(True)

    if social_bus is not None:
        social_bus.current = {
            "set_open": partial(_proxy_social, "set_open"),
            "set_tab": partial(_proxy_social, "set_tab"),
            "set_friend_menu": partial(_proxy_social, "set_friend_menu"),
        }

    def _flush_pending():
        if social_mounted and pending.current:
            queued = list(pending.current)
            del pending.current[:]
            bus = inner_bus.current or {}
            for method, val in queued:
                fn = bus.get(method)
                if callable(fn):
                    fn(val)
        return None

    pr.use_effect(_flush_pending, (social_mounted,))

    def _reg_prewarm():
        if (not inc_mode) or social_mounted_ref.current:
            return None

        def _has_pending():
            return not social_mounted_ref.current

        def _step(budget):
            if budget <= 0 or social_mounted_ref.current:
                return 0
            social_mounted_ref.current = True
            set_social_mounted(True)
            return 1

        return register_page_cache_prewarm_hook(_has_pending, _step, priority=1)

    pr.use_effect(_reg_prewarm, (inc_mode,))
    return social_mounted, inner_bus


def _build_exp_confirm_modal(on_confirm, on_cancel):
    """Official Bedrock 1.26.71 `qhe` experimental features confirmation modal."""
    body = pr.Panel(
        style=pr.Style(width="100%", flexDirection=pr.FlexDirection.column, gap=10.0),
        children=[
            OreText(content="创建世界后，您无法关闭实验性游戏内容。", variant="body"),
            OreText(
                content="实验性游戏内容随时可能破坏游戏，所以不要建造任何重要的东西，因为您可能会失去它。",
                variant="body",
            ),
        ],
    )
    footer_btns = [
        OreButton(
            label="取消并返回",
            role="primary",
            fullWidth=True,
            onClick=on_cancel,
            style=pr.Style(width="100%"),
        ),
        OreButton(
            label="依然打开实验性游戏内容",
            role="secondary",
            fullWidth=True,
            onClick=on_confirm,
            style=pr.Style(width="100%"),
        ),
    ]
    return OreModal(
        open=True,
        title="你确定吗？",
        onClose=on_cancel,
        closeOnScrim=True,
        width=238.0,
        horizontalFooter=False,
        inline=True,
        footer=footer_btns,
        children=body,
    )


@pr.Component
def _EditWorldOverlayHost(overlayBus=None, socialBus=None, mainShellRef=None,
                          store=None, services=None, socialData=None,
                          socialRuntimeState=None):
    """Isolated overlay host for Delete/Experimental/Thumbnail modals, Tech Details/Marketplace subpages & Snackbar.

    Decouples overlay state from `EditWorldTemplate` so opening modals or subpages reconciles
    ONLY the overlay (~25 fibers) instead of all 7 preloaded EditWorld tabs.
    """
    thumb_open, set_thumb_open = pr.use_state(False)
    thumb_picker_open, set_thumb_picker_open = pr.use_state(False)
    del_open, set_del_open = pr.use_state(False)
    exp_confirm_fid, set_exp_confirm_fid = pr.use_state(None)
    simdist_open, set_simdist_open = pr.use_state(False)
    tech_pack, set_tech_pack = pr.use_state(None)
    market_route, set_market_route = pr.use_state(None)
    social_mounted, inner_social_bus = _use_deferred_social_bus(socialBus)

    def _close_subpage():
        if thumb_picker_open:
            set_thumb_picker_open(False)
            return True
        if tech_pack is not None:
            set_tech_pack(None)
            return True
        if market_route is not None:
            set_market_route(None)
            return True
        return False

    if overlayBus is not None:
        overlayBus.current = {
            "set_thumb": set_thumb_open,
            "set_del": set_del_open,
            "set_exp_confirm": set_exp_confirm_fid,
            "set_simdist": set_simdist_open,
            "set_tech": set_tech_pack,
            "set_market": set_market_route,
            "close_subpage": _close_subpage,
        }

    close_simdist = pr.use_callback(partial(set_simdist_open, False), ())

    def _on_pick_thumb(uri):
        if store is not None:
            store.mutate("preview", uri)
        set_thumb_open(False)
        set_thumb_picker_open(False)

    def _on_open_thumb_picker():
        set_thumb_open(False)
        wid = coerce_utf8_bytes(store.world_id) if store is not None else ""
        services.navigate("/edit-world-thumbnail/" + wid, replace=False)
        set_thumb_picker_open(True)

    def _do_delete():
        set_del_open(False)
        if store is not None and callable(store.on_delete):
            store.on_delete(store.source_id)
            return
        if store is not None:
            store.run_host_action("delete")

    def _do_confirm_exp():
        fid = exp_confirm_fid
        set_exp_confirm_fid(None)
        if store is not None and fid:
            store.mutate(("exp", fid), True)

    def _render_subpage():
        if thumb_picker_open:
            from ._world_companions import EditWorldThumbnailTemplate
            wid = coerce_utf8_bytes(store.world_id) if store is not None else ""
            return EditWorldThumbnailTemplate(worldId=wid, onBack=_close_subpage, onSelect=_on_pick_thumb)
        if tech_pack is not None:
            return _render_pack_tech_details(tech_pack, _close_subpage)
        if market_route is not None:
            return _render_marketplace_bridge(market_route, _close_subpage)
        return None

    has_outer_modal = bool(thumb_open) or bool(del_open) or (exp_confirm_fid is not None) or bool(simdist_open)
    out = [
        OreSubpageSlideOverlay(
            open=bool(thumb_picker_open) or (tech_pack is not None) or (market_route is not None),
            renderContent=_render_subpage,
            parentRef=mainShellRef,
            zIndex=550,
            keyPrefix="ew_subpage_slide",
        ),
        (
            _EditWorldSocialHost(
                key="ew_social_host",
                socialBus=inner_social_bus,
                hasOuterModal=has_outer_modal,
                mut=store.mut if store is not None else None,
                socialData=socialData,
                runtimeState=socialRuntimeState,
                services=services,
            )
            if social_mounted else None
        ),
        (
            _KeepMountedSimDistModal(
                key="ew_simdist_modal",
                open=simdist_open,
                store=store,
                onClose=close_simdist,
            )
            if (social_mounted or simdist_open) else None
        ),
    ]
    if thumb_open:
        prev_uri = store.state.get("preview", "hbui/world-preview-default-fancy") if store is not None else ""
        out.append(_build_thumb_modal(prev_uri, partial(set_thumb_open, False), _on_pick_thumb, on_open_picker=_on_open_thumb_picker))
    if del_open:
        out.append(
            OreConfirmModal(
                open=True,
                title="你确定吗？",
                message="如果你删除这个世界，它将会永远消失。",
                confirmLabel="删除世界",
                destructive=True,
                cancelLabel="继续编辑",
                cancelFirst=True,
                onConfirm=_do_delete,
                onCancel=partial(set_del_open, False),
            )
        )
    if exp_confirm_fid is not None:
        out.append(_build_exp_confirm_modal(_do_confirm_exp, partial(set_exp_confirm_fid, None)))
    out.append(OreSnackbarHost())
    out.append(OreToastHost())
    return pr.Panel(
        _oreStaticShell=True,
        style=pr.Style(position=pr.Position.absolute, left=0.0, top=0.0, right=0.0, bottom=0.0, zIndex=250),
        children=out,
    )


@pr.Component
def _EditWorldPage(tabKey="general", store=None, vpW=480.0,
                   initialActive=False, services=None):
    if tabKey == "general":
        return _GeneralTab(store=store, vpW=vpW)
    if tabKey == "advanced":
        return _AdvancedTab(store=store, vpW=vpW, initialActive=initialActive)
    if tabKey == "multiplayer":
        return _MultiplayerTab(store=store, vpW=vpW)
    if tabKey == "cheats":
        return _CheatsTab(store=store, vpW=vpW)
    if tabKey == "resource_packs":
        return _PacksTab(store=store, kind="resource")
    if tabKey == "behavior_packs":
        return _PacksTab(store=store, kind="behavior")
    if tabKey == "debug":
        return pr.Panel(
            style=pr.Style(width="100%", padding=12.0, flexDirection=pr.FlexDirection.column, gap=6.0),
            children=[
                OreText(content="调试选项", variant="title", color=palette_color("white")),
                OreText(content="世界编辑器调试配置。", variant="body", color=palette_color("secondary_grey")),
            ],
        )
    if tabKey == "dev-options":
        services = resolve_template_services(services)
        dev_q = services.context("dev.realmsCommitQueriesFacet", {}) or {}
        sel = dev_q.get("selectedCommit") or {}
        return pr.Panel(
            style=pr.Style(width="100%", padding=12.0, flexDirection=pr.FlexDirection.column, gap=6.0),
            children=[
                OreText(content="开发者选项", variant="title", color=palette_color("white")),
                OreText(
                    content="分支: %s (%s)" % (
                        coerce_utf8_bytes(sel.get("branch", "main")),
                        coerce_utf8_bytes(sel.get("reference", "sample")),
                    ),
                    variant="body",
                    color=palette_color("secondary_grey"),
                ),
            ],
        )
    return _ExperimentalTab(store=store)


def _ew_tab_slug(tab_key):
    if tab_key == "resource_packs":
        return "resource-packs"
    if tab_key == "behavior_packs":
        return "behavior-packs"
    return coerce_utf8_bytes(tab_key or "general")


@pr.Component
def EditWorldTemplate(worldId=None, initialTab="advanced", onBack=None,
                      onPlay=None, world=None, services=None, **options):
    """Official Bedrock 1.26.71 `EditWorld` full-screen template (`7` tabs + Pack Tech Details)."""
    if world is not None:
        selected = coerce_utf8_bytes(world.get("id", worldId))
        if not selected or (worldId is not None and selected != coerce_utf8_bytes(worldId)):
            raise ValueError("EditWorldTemplate requires a matching world id")
        worldId = selected
    services = resolve_template_services(services)
    if worldId is None:
        worldId = services.context("selectedWorldId")
    if worldId is None and services.is_showcase:
        worldId = "world-2"
    if worldId is None:
        raise ValueError("EditWorldTemplate requires worldId or a world record")
    worldId = coerce_utf8_bytes(worldId)
    return _WorldEditor(key=worldId, worldId=worldId, initialTab=initialTab,
                        onBack=onBack, onPlay=onPlay, world=world,
                        services=services, **options)


@pr.Component
def _WorldEditor(worldId, initialTab, onBack, onPlay, world, **options):
    services = resolve_template_services(options.get("services"))
    init_tab = _TAB_ALIASES.get(initialTab, initialTab or "advanced")
    active_tab, set_active_tab = pr.use_state(init_tab)
    active_tab_ref = pr.use_ref(active_tab)
    active_tab_ref.current = active_tab
    route_prefix = coerce_utf8_bytes(options.get("routePrefix") or ("/edit-world/" + coerce_utf8_bytes(worldId)))
    social_bus = pr.use_ref({})
    overlay_bus = pr.use_ref({})
    main_shell_ref = pr.use_ref(None)
    store_ref = pr.use_ref(None)
    on_marketplace = options.get("onMarketplace")
    if store_ref.current is None:
        store_ref.current = _EditWorldStore(worldId, overlay_bus, social_bus,
                                           on_marketplace=on_marketplace,
                                           world=world, services=services)
        if is_page_cache_incremental_preload():
            st0 = store_ref.current.state
            if active_tab != "resource_packs" and st0["packTabs"].get("resource") is None:
                st0["packTabs"]["resource"] = "active" if st0["activeRp"] else "available"
            if active_tab != "behavior_packs" and st0["packTabs"].get("behavior") is None:
                st0["packTabs"]["behavior"] = "active" if st0["activeBp"] else "available"
    store = store_ref.current
    store.on_marketplace = on_marketplace
    store.on_change = options.get("onWorldChange")
    store.on_duplicate = options.get("onDuplicateWorld")
    store.on_delete = options.get("onDeleteWorld")
    vp = use_viewport()

    def _sync_ew_route():
        services.navigate("%s/%s" % (route_prefix, _ew_tab_slug(active_tab)), replace=True)
        return None

    pr.use_effect(_sync_ew_route, (route_prefix, active_tab))

    def _select_tab(tab_key):
        tab_key = _TAB_ALIASES.get(tab_key, tab_key)
        _call_bus(overlay_bus, "set_tech", None)
        if tab_key in ("resource_packs", "behavior_packs") and tab_key != active_tab_ref.current:
            kind = "resource" if tab_key == "resource_packs" else "behavior"
            active = store.state["activeRp"] if kind == "resource" else store.state["activeBp"]
            store.mutate(("packTabs", kind), "active" if active else "available")
        set_active_tab(tab_key)
        services.navigate("%s/%s" % (route_prefix, _ew_tab_slug(tab_key)), replace=True)

    def _handle_back():
        if _call_bus(overlay_bus, "close_subpage"):
            return
        if callable(onBack):
            onBack()

    use_navigation_stack(_handle_back)
    vp_w = float(vp["safe_w"])
    touch = is_touch_mode(use_input_mode())
    _tw, _th, _units, remainder = _compute_sidebar_thumb_metrics(vp_w, touch)

    select_tab = pr.use_callback(_select_tab, (store,))
    handle_back = pr.use_callback(_handle_back, (onBack,))
    open_social = pr.use_callback(partial(_call_bus, social_bus, "set_open", True), ())
    sidebar_items = pr.use_memo(lambda: list(_EDIT_WORLD_TABS), ())
    preload_keys = pr.use_memo(lambda: [t["key"] for t in _EDIT_WORLD_TABS], ())
    render_page = pr.use_callback(
        lambda tk: _EditWorldPage(tabKey=tk, store=store, vpW=vp_w,
                                  initialActive=(tk == init_tab), services=services),
        (store, vp_w, init_tab, services),
    )
    preview = pr.use_memo(
        lambda: _SidebarPreviewHeader(store=store, vpW=vp_w, touch=touch, onPlay=onPlay),
        (store, vp_w, touch, onPlay),
    )

    return pr.Panel(
        style=pr.Style(width="100%", height="100%"),
        children=[
            pr.Panel(
                key="ew_main_shell",
                ref=main_shell_ref,
                _oreStaticShell=True,
                style=pr.Style(position=pr.Position.absolute, left=0.0, top=0.0, width="100%", height="100%"),
                children=OreTwoColumnLayout(
                    header=OreNavigationBar(
                        title="编辑世界", showBack=True, onBack=handle_back,
                        socialLabel="社交 (2)", onSocialClick=open_social,
                    ),
                    sidebar=OreSideMenu(items=sidebar_items, activeKey=active_tab, onSelect=select_tab,
                                        header=preview, subpixelY=remainder, scrollable=True),
                    pageCache={
                        "activeKey": active_tab,
                        "renderPage": render_page,
                        "maxCached": 8,
                        "preloadKeys": preload_keys,
                        "scrollBottomGap": 0.0,
                    },
                    backdropTexture=options.get("backdropTexture", "hbui/background-main"),
                ),
            ),
            _EditWorldOverlayHost(
                key="ew_overlay_host",
                overlayBus=overlay_bus,
                socialBus=social_bus,
                mainShellRef=main_shell_ref,
                store=store,
                services=services,
                socialData=options.get("socialData"),
                socialRuntimeState=options.get("socialRuntimeState"),
            ),
        ],
    )
