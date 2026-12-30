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

from ..core.metrics import get_gui_scale, snap_physical_px

from ..components import (
    FriendRow,
    HardcoreSwitch,
    OreAccordion,
    OreButton,
    OreCaption,
    OreConfirmModal,
    OreDragAndDrop,
    OreDrawer,
    OreDropdown,
    OreImage,
    OreModal,
    OreNavigationBar,
    OreOptionPanel,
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
    OreTwoColumnLayout,
    PlayerAvatar,
    ResourcePackRow,
    SemanticListItem,
    SquareIconButton,
)
from ..core import (
    INVITE_BOUNCE_DELAY_MS,
    INVITE_BOUNCE_PERIOD_MS,
    NativeOrePressable,
    OreAssetImage,
    OrePageCache,
    OreSubpageSlideOverlay,
    are_animations_enabled,
    eval_invite_bounce,
    get_pyreact,
    is_touch_mode,
    mark_native_dirty,
    palette_color,
    queue_snackbar,
    rgba_to_color,
    use_input_mode,
    use_navigation_stack,
    use_viewport,
)
from ..core.pyreact_bridge import is_runtime_event_ready
import time
from ..tokens.assets_catalog import get_texture_path
from ..tokens.harness_fixtures import get_fixture
from ..tokens.spacing import BREAKPOINTS, rem_to_px
from ..tokens.typography import OreFont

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

_THUMB_CHOICES = (
    ("id://world-1", "翡翠山谷"),
    ("id://world-2", "红石工坊"),
    ("id://world-3", "下界要塞"),
    ("id://world-4", "局域网建筑"),
)


def _load_initial_world_state(world_id):
    worlds = get_fixture("worlds_list_zh") or []
    editor = get_fixture("world_editor_zh") or {}
    packs = get_fixture("resource_packs_zh") or {}
    w_meta = next((w for w in worlds if w.get("id") == world_id), None) or (worlds[1] if len(worlds) > 1 else {})
    w_data = editor.get("worldData") or {}
    adv = dict(w_data.get("advanced") or {})
    mp = dict(w_data.get("multiplayer") or {})
    ch = dict(w_data.get("cheats") or {})
    return {
        "worldId": w_meta.get("id", world_id),
        "worldName": w_meta.get("name", "红石机械工坊"),
        "preview": w_meta.get("previewImgPath", "id://world-2"),
        "fileSize": w_meta.get("fileSize", "112.3 MB"),
        "gameMode": int(w_meta.get("gameMode", 1)),
        "difficulty": int(w_meta.get("difficulty", 0)),
        "isHardcore": bool(w_meta.get("isHardcore", False)),
        "worldSeed": str(adv.get("worldSeed", "-142857963")),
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


def _build_sidebar_preview_header(state, vp_w, actions, touch):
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
    header = pr.Panel(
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
                        src=state["preview"], width=thumb_w - 2.0, height=thumb_h, fit="cover", smooth=True,
                        style=pr.Style(position=pr.Position.absolute, left=1.0, top=1.0, zIndex=2),
                    ),
                    SquareIconButton(
                        icon="EditImage", role="neutral", size=22.0, iconSize=12.0, bottomLip=0.0,
                        skinPrefix="btn_flat_neutral",
                        onClick=actions["open_thumb_modal"],
                        style=pr.Style(position=pr.Position.absolute, left=4.0, bottom=4.0, zIndex=4),
                    ),
                ],
            ),
            pr.Panel(style=pr.Style(height=4.0)),
            OreButton(label="游戏", role="primary", size="lg", fullWidth=True, onClick=actions["on_play"]),
            pr.Panel(style=pr.Style(height=2.0)),
            OreButton(
                label="在 Realms 上开始游戏", role="realms", size="md", fullWidth=True,
                disabled=not bool((state.get("mp") or {}).get("multiplayerGame", True)),
                skinPrefix="btn_settings" if not bool((state.get("mp") or {}).get("multiplayerGame", True)) else None,
                onClick=actions["on_realms"],
                style=pr.Style(top=1.0 / units),
            ),
        ],
    )
    return header, (css_height - thumb_h) * get_gui_scale()


def _world_choice(vp_w, title, options, value, on_change):
    # hbui index IK/Os: Toggles need 15rem per option in the 66.66666% pane.
    pane_width = min(float(vp_w), BREAKPOINTS["desktop"]) * 0.6666666
    if pane_width < rem_to_px(15 * len(options)):
        return OreDropdown(menuTitle=title, options=options, value=value, onChange=on_change)
    return OreSegmentedControl(options=options, value=value, onChange=on_change)


def _render_general_tab(state, mut, vp_w):
    diff_opts = [("和平", 0), ("简单", 1), ("一般", 2), ("困难", 3)]
    diff_ctrl = _world_choice(vp_w, "难度", diff_opts, state["difficulty"], partial(mut, "difficulty"))
    return pr.Panel(
        style=pr.Style(width="100%", flexDirection=pr.FlexDirection.column),
        children=[
            OreOptionPanel(
                style=pr.Style(paddingBottom=8.0),
                children=OreTextField(label="世界名称", value=state["worldName"], onChange=partial(mut, "worldName")),
            ),
            OreOptionPanel(
                title="游戏模式",
                description=_MODE_DESCS.get(state["gameMode"], _MODE_DESCS[0]),
                children=_world_choice(
                    vp_w, "游戏模式", [("生存", 0), ("创造", 1), ("冒险", 2)],
                    state["gameMode"], partial(mut, "gameMode"),
                ),
            ),
            OreOptionPanel(title="难度", description=_DIFF_DESCS.get(state["difficulty"], _DIFF_DESCS[0]), children=diff_ctrl),
            OreOptionPanel(
                title="极限", description="如果死了，就不能重生。祝你好运！你会需要它。", disabled=True,
                control=HardcoreSwitch(checked=state["isHardcore"], disabled=True),
            ),
            OreOptionPanel(
                title="文件管理",
                description="大小：%s - 上次保存时间：-" % state["fileSize"],
                showDivider=False,
                children=pr.Panel(
                    style=pr.Style(width="100%", flexDirection=pr.FlexDirection.column, gap=2.0),
                    children=[
                        pr.Panel(
                            style=pr.Style(width="100%", flexDirection=pr.FlexDirection.row, gap=4.0),
                            children=[
                                OreButton(label="复制世界", role="secondary", onClick=partial(mut, "_toast", "已创建世界副本"), style=pr.Style(flexGrow=1, flexShrink=0, flexBasis=0)),
                                OreButton(label="删除世界", role="destructive", onClick=partial(mut, "_confirm_del", True), style=pr.Style(flexGrow=1, flexShrink=0, flexBasis=0)),
                            ],
                        ),
                        OreButton(label="导出世界", role="secondary", fullWidth=True, onClick=partial(mut, "_toast", "世界导出已准备就绪")),
                    ],
                ),
            ),
        ],
    )


def _advanced_switch(adv, mut, row, last=False):
    key, title, description, locked = row
    checked = bool(adv.get(key, False))
    on_chg = partial(_set_nested, mut, "adv", key)
    return OreOptionPanel(
        key="adv_" + key, title=title, description=description, disabled=locked,
        showDivider=not last,
        onRowClick=partial(on_chg, not checked) if not locked else None,
        control=OreSwitch(
            checked=checked, disabled=locked,
            onChange=on_chg,
        ),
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


def _sleep_percent_panel(adv, mut):
    percent = int(adv.get("sleepSkipNightPercent", 100))
    return OreOptionPanel(
        key="adv_sleep_percent",
        children=OreSlider(
            title="需要睡觉的玩家", value=min(percent, 100),
            minValue=0, maxValue=100, step=1, showSteps=False,
            disabled=not adv.get("sleepSkipNight", False),
            valueText=_sleep_percent_text(percent),
            description="必须有多少名玩家躺在床上才能跳过夜晚？",
            onChange=partial(_set_nested, mut, "adv", "sleepSkipNightPercent"),
        ),
    )


def _simulation_distance_panel(adv, mut, vp_w):
    distance = int(adv.get("simulationDistance", 8))
    options = [("%d 个区块" % count, count) for count in (4, 6, 8, 10, 12)]
    return OreOptionPanel(
        key="adv_sim_dist", title="模拟距离",
        description="游戏加载并应用玩家 %dx%d 方块范围内的更改" % (distance * 16, distance * 16),
        children=_world_choice(vp_w, "模拟距离", options, distance, partial(_set_nested, mut, "adv", "simulationDistance")),
    )


def _render_advanced_tab(state, mut, vp_w):
    adv = state["adv"]
    rows = [
        OreOptionPanel(
            children=OreTextFieldWithButton(
                label="世界种子",
                value=state["worldSeed"],
                readOnly=True,
                buttonLabel="复制种子",
                buttonWidth=80.0,
                gap=4.0,
                helperText="为魔法般创造您的世界的算法提供指引",
                onButtonClick=partial(mut, "_toast", "已复制种子: " + state["worldSeed"]),
            ),
        ),
    ]
    for row in _ADV_TOGGLE_ROWS:
        rows.append(_advanced_switch(adv, mut, row))
    rows.append(_sleep_percent_panel(adv, mut))
    rows.append(_advanced_switch(adv, mut, ("immediateRespawn", "立即重生", "跳过“你死了！”菜单并立即重生", False)))
    rows.append(_advanced_switch(adv, mut, ("respawnBlocksExplode", "重生方块爆炸", "重生锚和床会爆炸", False)))
    rows.append(
        OreOptionPanel(
            key="adv_respawn_radius",
            children=OreTextField(
                label="重生半径",
                value=str(adv.get("respawnRadius", 10)),
                maxLength=8, placeholder="5",
                helperText="当您死亡且未设置自定义生成点时，在此方块的半径范围内重生（最大值为 128）",
                onChange=partial(_set_nested, mut, "adv", "respawnRadius"),
            ),
        )
    )
    rows.append(_simulation_distance_panel(adv, mut, vp_w))
    rows.append(_advanced_switch(adv, mut, ("startWithMap", "初始地图", "用空地图生成以探索您的世界", True)))
    rows.append(_advanced_switch(adv, mut, ("bonusChest", "奖励箱子", "在包含物品的箱子附近生成以开始冒险", True), last=False))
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


def _render_multiplayer_tab(state, mut):
    mp = state["mp"]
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
            children=OreSegmentedControl(options=choices, value=mp.get(field), disabled=disabled,
                                         onChange=partial(_set_nested, mut, "mp", field)),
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


def _render_cheats_tab(state, mut):
    ch = state["cheats"]
    enabled = bool(ch.get("cheatsEnabled", False))
    daylight = int(ch.get("daylightCycle", 0))
    hints = {0: "游戏内以正常时间流逝，从白天到晚上", 1: "游戏内时间锁定为中午", 2: "游戏内时间锁定为当前时间"}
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
            children=OreSegmentedControl(
                options=[("普通", 0), ("终为白日", 1), ("锁定时间", 2)],
                value=daylight,
                disabled=not enabled,
                onChange=partial(_set_nested, mut, "cheats", "daylightCycle"),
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
                value=str(ch.get("randomTickSpeed", ch.get("tickSpeed", 1))),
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


def _collect_pack_pool(kind):
    raw = get_fixture("resource_packs_zh") or {}
    if kind == "behavior":
        return list(raw.get("activeBehaviorPacks") or ()) + list(raw.get("availableBehaviorPacks") or ())
    return list(raw.get("activeTexturePacks") or ()) + list(raw.get("availableTexturePacks") or ())


def _render_pack_tech_details(info, on_back):
    # Match the offline manifest-validation bridge for the sample world's packs.
    pack, kind = info
    pid = pack.get("contentId") or pack["id"]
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
                    OreCaption(content="国际基岩版 1.26.71 在导航至路由 %s 时打开传统 JSON UI 界面。" % route),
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


def _active_pack_rows(kind, packs, shared, mut):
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
        global_packs = list(get_fixture("resource_packs_zh").get("globalTexturePacks", ()))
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


def _render_packs_tab(state, kind, mut):
    selected = state["packTabs"][kind]
    active_ids = state["activeBp"] if kind == "behavior" else state["activeRp"]
    rows = []
    if kind == "resource":
        shared_on = bool(state["sharedPacks"])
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
        pool = _collect_pack_pool(kind)
        if selected == "active":
            by_id = dict((p["id"], p) for p in pool)
            active = [by_id[pid] for pid in active_ids if pid in by_id]
            content.extend(_active_pack_rows(kind, active, state["sharedPacks"], mut))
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


def _render_experimental_tab(state, mut):
    editor = get_fixture("world_editor_zh") or {}
    betas = (editor.get("worldData") or {}).get("betaFeatures") or []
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
        checked = bool(state["exp"].get(fid, False))
        on_chg = partial(_set_nested, mut, "exp", fid)
        rows.append(
            OreOptionPanel(
                key="exp_" + fid,
                title=feat.get("title", fid),
                description=feat.get("description", ""),
                disabled=locked,
                onRowClick=partial(on_chg, not checked) if not locked else None,
                control=OreSwitch(
                    checked=checked,
                    disabled=locked,
                    onChange=on_chg,
                ),
            )
        )
    return pr.Panel(style=pr.Style(width="100%", flexDirection=pr.FlexDirection.column), children=rows)


_FRIEND_OPTION_GROUPS = (
    (("add_friend", "添加好友"),),
    (("invite_party", "邀请加入派对"),),
    (("mute", "静音"), ("block", "拉黑"), ("report", "举报")),
)


def _apply_world_mutation(state, key_or_tuple, val, ui_cbs):
    if key_or_tuple == "_toast":
        ui_cbs["toast"](val)
        return state
    if key_or_tuple == "_confirm_del":
        ui_cbs["confirm_del"](bool(val))
        return state
    if key_or_tuple == "_tech_pack":
        ui_cbs["tech_pack"](val)
        return state
    if key_or_tuple == "_marketplace":
        ui_cbs["marketplace"](val)
        return state
    if key_or_tuple == "_friend_menu":
        ui_cbs["friend_menu"](val)
        return state
    nxt = dict(state)
    if key_or_tuple == "_toggle_pack":
        kind, pid = val
        list_key = "activeBp" if kind == "behavior" else "activeRp"
        cur = list(nxt[list_key])
        if pid in cur:
            cur.remove(pid)
        else:
            cur.insert(0, pid)
        nxt[list_key] = cur
        return nxt
    if key_or_tuple == "_move_pack":
        kind, pid, target = val
        list_key = "activeBp" if kind == "behavior" else "activeRp"
        cur = list(nxt[list_key])
        if pid in cur and target in cur and pid != target:
            index = cur.index(target)
            cur.remove(pid)
            cur.insert(index, pid)
            nxt[list_key] = cur
        return nxt
    if isinstance(key_or_tuple, tuple):
        grp, sub = key_or_tuple
        sub_d = dict(nxt[grp])
        sub_d[sub] = val
        nxt[grp] = sub_d
        return nxt
    nxt[key_or_tuple] = val
    return nxt


def _build_social_avatar(is_online, is_favorite):
    av_tid = "hbui/player-head-128" if is_online else "hbui/no-player-profile"
    badge_el = None
    if is_online:
        if is_favorite:
            badge_el = OreImage(
                textureId="hbui/online-favorite-badge",
                style=pr.Style(position=pr.Position.absolute, right=0.0, top=0.0, width=7.0, height=8.0, zIndex=4),
            )
        else:
            badge_el = OreImage(
                textureId="hbui/online-badge_12x14",
                style=pr.Style(position=pr.Position.absolute, right=0.0, top=0.0, width=6.0, height=7.0, zIndex=4),
            )
    return pr.Panel(
        style=pr.Style(width=26.0, height=26.0, flexShrink=0),
        children=[
            PlayerAvatar(textureId=av_tid, size=26.0, showStatusDot=False),
            badge_el,
        ],
    )


def _build_social_player_card(p, idx, mut, is_self=False, overlap=False):
    gtag = p.get("gamertag", "Player")
    label = (gtag + " （你）") if is_self else gtag
    is_online = bool(is_self or p.get("isCurrentlyPlaying"))
    is_fav = (not is_self) and int(p.get("favoriteStatus", 0) or 0) == 1
    pres_txt = p.get("presenceMessage") or ("正在游玩 Minecraft" if is_online else "离线")
    opts_src = get_texture_path("hbui/options_0_5x_icon-3d0c4db8bc1a5e6efbeb6d205eb54713")

    main_btn = NativeOrePressable(
        skinPrefix="pack_cell", pressOffset=0.0, sound="random.click",
        onClick=partial(mut, "_toast", "查看玩家: " + gtag),
        style=pr.Style(flexGrow=1, flexShrink=1, flexBasis=0, height=34.0),
        children=pr.Panel(
            style=pr.Style(width="100%", height="100%", paddingHorizontal=4.0,
                           flexDirection=pr.FlexDirection.row, alignItems=pr.AlignItems.center, gap=4.0),
            children=[
                _build_social_avatar(is_online, is_fav),
                pr.Panel(
                    style=pr.Style(flexGrow=1, flexShrink=1, flexDirection=pr.FlexDirection.column, gap=0.0),
                    children=[
                        OreText(content=label, variant="row_title", singleLine=True, ellipsis=True),
                        OreText(content=pres_txt, variant="body", color=palette_color("secondary_grey"), singleLine=True, ellipsis=True),
                    ],
                ),
            ],
        ),
    )
    inner_row = [main_btn]
    if not is_self:
        inner_row.append(
            NativeOrePressable(
                key="fr_opts_%s_%d" % ("on" if is_online else "off", idx),
                skinPrefix="pack_cell", pressOffset=0.0, sound="random.click",
                onClick=partial(mut, "_friend_menu", p),
                style=pr.Style(width=34.0, height=34.0, flexShrink=0),
                children=pr.Panel(
                    style=pr.Style(width="100%", height="100%", alignItems=pr.AlignItems.center, justifyContent=pr.JustifyContent.center),
                    children=pr.Image(src=opts_src, style=pr.Style(width=2.0, height=8.0)) if opts_src else None,
                ),
            )
        )
    return pr.Panel(
        key="fr_%s_%d" % ("self" if is_self else ("on" if is_online else "off"), idx),
        style=pr.Style(width="100%", height=36.0, marginTop=-1.0 if overlap else 0.0, flexShrink=0),
        children=[
            pr.Image(color=palette_color("border_dark"),
                     style=pr.Style(position=pr.Position.absolute, left=0, top=0, right=0, bottom=0, zIndex=1)),
            pr.Panel(
                style=pr.Style(position=pr.Position.absolute, left=1.0, top=1.0, right=1.0, bottom=1.0,
                               flexDirection=pr.FlexDirection.row, zIndex=2),
                children=inner_row,
            ),
        ],
    )


def _build_social_sec_bar(title, bar_rgba, text_col, margin_top=4.0):
    bar_col = rgba_to_color(bar_rgba)
    bd_col = palette_color("border_dark")
    return pr.Panel(
        style=pr.Style(width="100%", height=15.0, marginTop=margin_top, marginBottom=-1.0, flexShrink=0),
        children=[
            pr.Image(color=bd_col,
                     style=pr.Style(position=pr.Position.absolute, left=0.0, right=0.0, top=10.0, height=5.0, zIndex=1)),
            pr.Image(color=bar_col,
                     style=pr.Style(position=pr.Position.absolute, left=1.0, right=1.0, top=11.0, height=3.0, zIndex=1)),
            pr.Panel(
                style=pr.Style(height=14.0, alignSelf=pr.AlignSelf.flex_start, zIndex=2),
                children=[
                    pr.Image(color=bd_col,
                             style=pr.Style(position=pr.Position.absolute, left=0.0, top=0.0, right=0.0, height=11.0, zIndex=1)),
                    pr.Image(color=bd_col,
                             style=pr.Style(position=pr.Position.absolute, left=0.0, top=0.0, bottom=0.0, width=1.0, zIndex=1)),
                    pr.Image(color=bar_col,
                             style=pr.Style(position=pr.Position.absolute, left=1.0, top=1.0, right=1.0, height=10.0, zIndex=2)),
                    pr.Image(color=bar_col,
                             style=pr.Style(position=pr.Position.absolute, left=1.0, top=11.0, right=0.0, bottom=0.0, zIndex=2)),
                    pr.Panel(
                        style=pr.Style(height=14.0, paddingLeft=5.0, paddingRight=4.5, paddingTop=2.0, zIndex=3),
                        children=OreText(content=title, variant="body", color=text_col, singleLine=True),
                    ),
                ],
            ),
        ],
    )


def _build_social_header_chrome(social_tab, on_tab_change, mut, show_key_hints=True):
    search_src = get_texture_path("hbui/magnifying-glass_0_5x_icon-941c198c21242dfff5f5885019680016")
    people_src = get_texture_path("hbui/people-tab_0_5x_icon-e7a564b8585f3ed5da56b610d7f9f100")
    party_src = get_texture_path("hbui/party_0_5x_icon-b1cbf28a2e8cf3063a22e47e293c5c99")
    header_search = NativeOrePressable(
        skins={"default": "transparent", "hover": "transparent", "pressed": "transparent", "disabled": "transparent"},
        pressOffset=0.0,
        sound="random.click",
        onClick=partial(mut, "_toast", "搜索玩家"),
        style=pr.Style(flexGrow=1, flexShrink=1, height=24.0),
        children=pr.Panel(
            style=pr.Style(width="100%", height="100%"),
            children=[
                pr.Image(color=palette_color("border_dark"),
                         style=pr.Style(position=pr.Position.absolute, left=0, right=0, top=0, bottom=0, zIndex=1)),
                pr.Image(color=rgba_to_color((36.0 / 255.0, 36.0 / 255.0, 37.0 / 255.0, 1.0)),
                         style=pr.Style(position=pr.Position.absolute, left=1.0, right=1.0, top=1.0, height=2.0, zIndex=1)),
                pr.Image(color=palette_color("bg_dark"),
                         style=pr.Style(position=pr.Position.absolute, left=1.0, right=1.0, top=3.0, bottom=1.0, zIndex=1)),
                pr.Panel(
                    style=pr.Style(width="100%", height="100%", paddingHorizontal=7.0,
                                   flexDirection=pr.FlexDirection.row, alignItems=pr.AlignItems.center, gap=4.0, zIndex=2),
                    children=[
                        pr.Image(src=search_src, style=pr.Style(width=12.0, height=12.0, marginTop=2.0, flexShrink=0)) if search_src else None,
                        OreText(content="搜索人员", variant="row_title", color=palette_color("text_dim"), singleLine=True),
                    ],
                ),
            ],
        ),
    )
    sub_tabs = OreTabBar(
        tabs=[
            {"key": "people", "label": "", "iconSrc": people_src, "iconOffsetLeft": 0.5},
            {"key": "party", "label": "", "iconSrc": party_src, "iconWidth": 10.0, "iconHeight": 9.0},
        ],
        activeKey=social_tab,
        onChange=on_tab_change,
        showKeyHints=bool(show_key_hints),
        overlayHints=True,
        iconSize=10.0,
        style=pr.Style(width="100%", height=24.0),
    )
    return header_search, sub_tabs


def _build_social_people_body(mut):
    social = get_fixture("friends_social_zh") or {}
    raw_profiles = ((social.get("playerProfile") or {}).get("playerProfiles") or [])
    profiles = [p.get("data") or {} for p in raw_profiles if isinstance(p, dict) and p.get("data")]
    self_prof = [p for p in profiles if not p.get("isFriend")]
    online_friends = [p for p in profiles if p.get("isFriend") and p.get("isCurrentlyPlaying")]
    offline_friends = [p for p in profiles if p.get("isFriend") and not p.get("isCurrentlyPlaying")]

    list_rows = []
    for i, p in enumerate(self_prof[:1]):
        list_rows.append(_build_social_player_card(p, i, mut, is_self=True, overlap=False))
    if online_friends:
        list_rows.append(_build_social_sec_bar(
            "在线 (%d)" % len(online_friends),
            (160.0 / 255.0, 224.0 / 255.0, 129.0 / 255.0, 1.0),
            palette_color("text_dark"),
            margin_top=4.0,
        ))
        for i, p in enumerate(online_friends):
            list_rows.append(_build_social_player_card(p, i, mut, is_self=False, overlap=(i > 0)))
    if offline_friends:
        list_rows.append(_build_social_sec_bar(
            "离线 (%d)" % len(offline_friends),
            (208.0 / 255.0, 209.0 / 255.0, 212.0 / 255.0, 1.0),
            palette_color("text_dark"),
            margin_top=4.0,
        ))
        for i, p in enumerate(offline_friends):
            list_rows.append(_build_social_player_card(p, i, mut, is_self=False, overlap=(i > 0)))
    return pr.Panel(
        style=pr.Style(width="100%", height="100%", paddingHorizontal=4.0, paddingTop=4.0, paddingBottom=8.0,
                       flexDirection=pr.FlexDirection.column),
        children=[
            pr.Panel(
                style=pr.Style(width="100%", height=16.0, marginBottom=4.0,
                               alignItems=pr.AlignItems.center, justifyContent=pr.JustifyContent.center, flexShrink=0),
                children=[
                    pr.Image(color=palette_color("border_dark"),
                             style=pr.Style(position=pr.Position.absolute, left=0, right=0, top=0, bottom=0, zIndex=1)),
                    OreText(content="玩家", variant="title", align=pr.TextAlignment.center, style=pr.Style(zIndex=2)),
                ],
            ),
        ] + list_rows,
    )


@pr.Component
def _BouncingInviteWrap(children=None, visible=True):
    """Official Bedrock 1.26.71 `aa5514` (`invite-item`) 2s-delayed 2100ms infinite subtle bounce."""
    wrap_ref = pr.use_ref(None)
    start_ref = pr.use_ref(time.time())
    last_y_ref = pr.use_ref(0.0)
    active = bool(visible) and are_animations_enabled() and is_runtime_event_ready()

    def _on_tick(now):
        ctrl = wrap_ref.current
        if ctrl is None or not hasattr(ctrl, "SetPosition"):
            return
        elapsed_ms = (float(now) - start_ref.current) * 1000.0
        if elapsed_ms < INVITE_BOUNCE_DELAY_MS:
            dy = 0.0
        else:
            frac = ((elapsed_ms - INVITE_BOUNCE_DELAY_MS) % INVITE_BOUNCE_PERIOD_MS) / INVITE_BOUNCE_PERIOD_MS
            dy = eval_invite_bounce(frac, height_px=12.0)
        if abs(dy - last_y_ref.current) > 0.02:
            last_y_ref.current = dy
            ctrl.SetPosition((0.0, float(dy)))
            mark_native_dirty()

    fn = getattr(pr, "use_animation_frame", None)
    if fn is None:
        fn = getattr(getattr(pr, "hooks", None), "use_animation_frame", None)
    if callable(fn):
        fn(_on_tick, active=active)

    return pr.Panel(
        style=pr.Style(width="100%", alignItems=pr.AlignItems.center, flexShrink=0),
        children=pr.Panel(
            key="invite_bounce_wrap",
            ref=wrap_ref,
            style=pr.Style(width="100%", alignItems=pr.AlignItems.center, flexShrink=0),
            children=children,
        ),
    )


def _build_social_party_body(mut, drawer_open=True):
    return pr.Panel(
        style=pr.Style(width="100%", height="100%", flexDirection=pr.FlexDirection.column),
        children=[
            pr.Panel(
                style=pr.Style(width="100%", height=16.0,
                               alignItems=pr.AlignItems.center, justifyContent=pr.JustifyContent.center, flexShrink=0),
                children=[
                    pr.Image(color=palette_color("border_dark"),
                             style=pr.Style(position=pr.Position.absolute, left=0, right=0, top=0, bottom=0, zIndex=1)),
                    OreText(content="派对", variant="title", align=pr.TextAlignment.center, style=pr.Style(zIndex=2)),
                ],
            ),
            pr.Panel(
                style=pr.Style(width="100%", flexGrow=1, flexShrink=1,
                               flexDirection=pr.FlexDirection.column,
                               alignItems=pr.AlignItems.center,
                               justifyContent=pr.JustifyContent.center,
                               gap=8.0),
                children=[
                    OreText(content="无可加入派对", variant="row_title", align=pr.TextAlignment.center),
                    OreAssetImage(src="hbui/parties_empty", width=130.0, height=45.0, fit="fill", smooth=True, style=pr.Style(flexShrink=0)),
                    _BouncingInviteWrap(
                        visible=bool(drawer_open),
                        children=OreButton(
                            label="创建队伍",
                            role="secondary",
                            icon="hbui/iconpartyinvitewhite",
                            iconColor=palette_color("black"),
                            iconSize=12.0,
                            onClick=partial(mut, "_toast", "正在创建派对..."),
                            style=pr.Style(minWidth=71.0, paddingLeft=8.0, paddingRight=8.0),
                        )
                    ),
                ],
            ),
        ],
    )


def _build_social_drawer_parts(social_tab, on_tab_change, mut, show_key_hints=True, drawer_open=True):
    header_search, sub_tabs = _build_social_header_chrome(social_tab, on_tab_change, mut, show_key_hints=show_key_hints)
    body = _build_social_party_body(mut, drawer_open=drawer_open) if social_tab == "party" else _build_social_people_body(mut)
    return header_search, sub_tabs, body


def _build_modal_option_row(key_id, label, icon_tid, on_click, show_bottom_line=True, pad_x=6.0):
    icon_src = get_texture_path(icon_tid) if icon_tid else None
    row_items = []
    if icon_src:
        row_items.append(pr.Image(src=icon_src, style=pr.Style(width=12.0, height=12.0, flexShrink=0)))
    row_items.append(OreText(content=label, variant="row_title", singleLine=True))
    children = [
        pr.Panel(
            style=pr.Style(width="100%", height="100%", paddingHorizontal=pad_x, paddingTop=1.0,
                           flexDirection=pr.FlexDirection.row, alignItems=pr.AlignItems.center, gap=6.0),
            children=row_items,
        ),
    ]
    if show_bottom_line:
        children.append(
            pr.Image(color=rgba_to_color((140.0 / 255.0, 141.0 / 255.0, 144.0 / 255.0, 1.0)),
                     style=pr.Style(position=pr.Position.absolute, left=0, right=0, bottom=0, height=1.0, zIndex=3))
        )
    return NativeOrePressable(
        key=key_id,
        skinPrefix="modal_option",
        pressOffset=0.0,
        sound="random.click",
        onClick=on_click,
        style=pr.Style(width="100%", height=24.0, flexShrink=0),
        children=pr.Panel(style=pr.Style(width="100%", height="100%"), children=children),
    )


def _build_friend_option_group(group_idx, entries, gtag, on_action):
    rows = []
    for idx, (act_k, act_lbl) in enumerate(entries):
        rows.append(
            NativeOrePressable(
                key="fopt_" + act_k,
                skinPrefix="modal_option",
                pressOffset=0.0,
                sound="random.click",
                onClick=partial(on_action, gtag, act_lbl),
                style=pr.Style(width="100%", height=24.0, flexShrink=0),
                children=pr.Panel(
                    style=pr.Style(width="100%", height="100%", paddingHorizontal=9.0,
                                   flexDirection=pr.FlexDirection.row, alignItems=pr.AlignItems.center),
                    children=OreText(content=act_lbl, variant="row_title", singleLine=True),
                ),
            )
        )
    rows.append(
        pr.Image(
            color=rgba_to_color((140.0 / 255.0, 141.0 / 255.0, 144.0 / 255.0, 1.0)),
            style=pr.Style(width="100%", height=1.0, flexShrink=0),
        )
    )
    return pr.Panel(
        key="fgrp_%d" % group_idx,
        style=pr.Style(width="100%", padding=1.0, flexDirection=pr.FlexDirection.column, flexShrink=0),
        children=[
            pr.Image(color=palette_color("border_dark"),
                     style=pr.Style(position=pr.Position.absolute, left=-1.0, top=-1.0, right=-1.0, bottom=-1.0, zIndex=1)),
            pr.Panel(style=pr.Style(width="100%", flexDirection=pr.FlexDirection.column, zIndex=2), children=rows),
        ],
    )


@pr.Component
def _EditWorldSocialHost(socialBus=None, hasOuterModal=False, mut=None):
    """Isolated overlay host for Social Drawer & Friend Options modal.

    Keeps `social_open` / `social_tab` / `friend_menu` state transitions decoupled from
    `EditWorldTemplate` so opening/closing the drawer or switching tabs reconciles ONLY
    the drawer (~90 fibers) instead of all 7 preloaded EditWorld pages (~1,800 fibers).
    """
    social_open, set_social_open = pr.use_state(False)
    social_tab, set_social_tab = pr.use_state("people")
    friend_menu, set_friend_menu = pr.use_state(None)

    if socialBus is not None:
        socialBus.current = {
            "set_open": set_social_open,
            "set_tab": set_social_tab,
            "set_friend_menu": set_friend_menu,
        }

    def _on_friend_action(gtag, action_label):
        set_friend_menu(None)
        queue_snackbar("%s: %s" % (action_label, gtag))

    has_modal = (friend_menu is not None) or bool(hasOuterModal)
    hdr_search, sub_tabs, social_body = _build_social_drawer_parts(
        social_tab, set_social_tab, mut,
        show_key_hints=(not has_modal),
        drawer_open=bool(social_open),
    )
    out = [
        OreDrawer(
            key="edit_world_social_drawer",
            open=bool(social_open), title="搜索人员",
            keepMounted=True,
            width=188.0,
            headerHeight=32.0,
            headerContent=hdr_search,
            closeButtonBox=True,
            subHeader=sub_tabs,
            subHeaderDivider=False,
            subHeaderPadding=4.0,
            flatShell=True,
            darkBody=True,
            bottomStrip=True,
            companionBarHeight=22.0,
            scrollable=False,
            bodyPadding=0.0,
            onClose=partial(set_social_open, False),
            children=social_body,
        ),
    ]
    if friend_menu is not None:
        gtag = friend_menu.get("gamertag", "Player")
        f_groups = [
            _build_friend_option_group(g_idx, grp, gtag, _on_friend_action)
            for g_idx, grp in enumerate(_FRIEND_OPTION_GROUPS)
        ]
        out.append(
            OreModal(
                open=True,
                title="%s 的选项" % gtag,
                titleVariant="row_title",
                width=238.0,
                bodyPadding=(4.0, 5.0, 6.0),
                onClose=partial(set_friend_menu, None),
                children=pr.Panel(style=pr.Style(width="100%", flexDirection=pr.FlexDirection.column, gap=2.0), children=f_groups),
            )
        )
    return pr.Panel(
        style=pr.Style(position=pr.Position.absolute, left=0.0, top=0.0, right=0.0, bottom=0.0, zIndex=300),
        children=out,
    )


def _render_edit_world_overlays(state, overlays, ui_cbs, mut, social_bus=None):
    has_outer_modal = bool(overlays.get("thumb")) or bool(overlays.get("del"))
    out = [
        _EditWorldSocialHost(
            key="ew_social_host",
            socialBus=social_bus,
            hasOuterModal=has_outer_modal,
            mut=mut,
        ),
    ]
    if overlays["thumb"]:
        cur_uris = [u for u, _lbl in _THUMB_CHOICES]
        cur_idx = cur_uris.index(state["preview"]) if state["preview"] in cur_uris else 1
        next_uri = cur_uris[(cur_idx + 1) % len(cur_uris)]
        out.append(
            OreModal(
                open=True,
                title="世界缩略图",
                titleVariant="row_title",
                width=238.0,
                bodyPadding=0.0,
                onClose=partial(ui_cbs["thumb"], False),
                children=pr.Panel(
                    style=pr.Style(width="100%", flexDirection=pr.FlexDirection.column),
                    children=[
                        _build_modal_option_row(
                            "th_change", "更改缩略图",
                            "hbui/edit-image_0_5x_icon-04c02ff58e0e420d605995520c58ea34",
                            partial(ui_cbs["pick_thumb"], next_uri),
                            show_bottom_line=False, pad_x=9.0,
                        ),
                        _build_modal_option_row(
                            "th_reset", "重置为默认值",
                            "hbui/reset_0_5x_icon-4fc2a8ff6f440b4d14293bb8e833a1bc",
                            partial(ui_cbs["pick_thumb"], "id://world-2"),
                            show_bottom_line=False, pad_x=9.0,
                        ),
                        pr.Image(
                            color=rgba_to_color((140.0 / 255.0, 141.0 / 255.0, 144.0 / 255.0, 1.0)),
                            style=pr.Style(width="100%", height=1.0, flexShrink=0),
                        ),
                    ],
                ),
            )
        )
    if overlays["del"]:
        out.append(
            OreConfirmModal(
                open=True,
                title="你确定吗？",
                message="如果你删除这个世界，它将会永远消失。",
                confirmLabel="删除世界",
                destructive=True,
                cancelLabel="继续编辑",
                cancelFirst=True,
                onConfirm=ui_cbs["do_delete"],
                onCancel=partial(ui_cbs["confirm_del"], False),
            )
        )
    out.append(OreSnackbarHost())
    return out


def _render_tab_body(tab_key, state, vp_w, mut):
    if tab_key == "general":
        return _render_general_tab(state, mut, vp_w)
    if tab_key == "advanced":
        return _render_advanced_tab(state, mut, vp_w)
    if tab_key == "multiplayer":
        return _render_multiplayer_tab(state, mut)
    if tab_key == "cheats":
        return _render_cheats_tab(state, mut)
    if tab_key == "resource_packs":
        return _render_packs_tab(state, "resource", mut)
    if tab_key == "behavior_packs":
        return _render_packs_tab(state, "behavior", mut)
    return _render_experimental_tab(state, mut)


def _build_edit_world_callbacks(state, setters):
    def _on_pick_thumb(uri):
        setters["state"](dict(state, preview=uri))
        setters["thumb"](False)

    def _on_friend_action(gtag, action_label):
        setters["friend_menu"](None)
        setters["toast"]("%s: %s" % (action_label, gtag))

    def _do_delete():
        setters["del"](False)
        setters["toast"]("已删除世界: " + state["worldName"])

    ui_cbs = {
        "toast": setters["toast"],
        "confirm_del": setters["del"], "tech_pack": setters["tech"],
        "marketplace": setters["marketplace"],
        "social": setters["social"], "social_tab": setters["social_tab"],
        "friend_menu": setters["friend_menu"], "friend_action": _on_friend_action,
        "thumb": setters["thumb"],
        "pick_thumb": _on_pick_thumb, "do_delete": _do_delete,
    }

    def _mut(key_or_tuple, val):
        setters["state"](lambda prev: _apply_world_mutation(prev, key_or_tuple, val, ui_cbs))

    return ui_cbs, _mut


@pr.Component
def EditWorldTemplate(worldId="world-2", initialTab="advanced", onBack=None, onPlay=None, **options):
    """Official Bedrock 1.26.71 `EditWorld` full-screen template (`7` tabs + Pack Tech Details)."""
    state, set_state = pr.use_state(lambda: _load_initial_world_state(worldId))
    active_tab, set_active_tab = pr.use_state(_TAB_ALIASES.get(initialTab, initialTab or "advanced"))
    tech_pack, set_tech_pack = pr.use_state(None)
    market_route, set_market_route = pr.use_state(None)
    thumb_open, set_thumb_open = pr.use_state(False)
    del_open, set_del_open = pr.use_state(False)
    social_bus = pr.use_ref({})
    main_shell_ref = pr.use_ref(None)
    vp = use_viewport()

    def _set_social_open(flag):
        fn = (social_bus.current or {}).get("set_open")
        if callable(fn):
            fn(flag)

    def _set_social_tab(tab_name):
        fn = (social_bus.current or {}).get("set_tab")
        if callable(fn):
            fn(tab_name)

    def _set_friend_menu(target):
        fn = (social_bus.current or {}).get("set_friend_menu")
        if callable(fn):
            fn(target)

    def _open_marketplace(pack_id):
        callback = options.get("onMarketplace")
        if callable(callback):
            callback(pack_id)
        else:
            set_market_route("/marketplace?packId=" + pack_id if pack_id else "/marketplace?title=&pageId=")

    ui_cbs, _mut = _build_edit_world_callbacks(state, {
        "state": set_state, "toast": queue_snackbar,
        "del": set_del_open,
        "tech": set_tech_pack, "social": _set_social_open, "social_tab": _set_social_tab,
        "friend_menu": _set_friend_menu, "thumb": set_thumb_open,
        "marketplace": _open_marketplace,
    })

    def _select_tab(tab_key):
        tab_key = _TAB_ALIASES.get(tab_key, tab_key)
        set_tech_pack(None)
        if tab_key in ("resource_packs", "behavior_packs") and tab_key != active_tab:
            kind = "resource" if tab_key == "resource_packs" else "behavior"
            active = state["activeRp"] if kind == "resource" else state["activeBp"]
            _mut(("packTabs", kind), "active" if active else "available")
        set_active_tab(tab_key)

    def _handle_back():
        if tech_pack is not None:
            set_tech_pack(None)
        elif market_route is not None:
            set_market_route(None)
        elif callable(onBack):
            onBack()

    use_navigation_stack(_handle_back)
    sidebar_actions = {
        "open_thumb_modal": partial(set_thumb_open, True),
        "on_play": onPlay if callable(onPlay) else partial(_mut, "_toast", "正在启动世界: " + state["worldName"]),
        "on_realms": partial(_mut, "_toast", "正在连接 Realms..."),
    }
    vp_w = float(vp["safe_w"])
    touch = is_touch_mode(use_input_mode())

    def _render_page(tab_key):
        return _render_tab_body(tab_key, state, vp_w, _mut)

    preview, remainder = _build_sidebar_preview_header(state, vp_w, sidebar_actions, touch)
    overlays = _render_edit_world_overlays(
        state,
        {
            "thumb": thumb_open,
            "del": del_open,
        },
        ui_cbs,
        _mut,
        social_bus=social_bus,
    )
    subpage_open = (tech_pack is not None) or (market_route is not None)

    def _render_ew_subpage():
        if tech_pack is not None:
            return _render_pack_tech_details(tech_pack, _handle_back)
        if market_route is not None:
            return _render_marketplace_bridge(market_route, _handle_back)
        return None

    ew_subpage_slide = OreSubpageSlideOverlay(
        open=subpage_open,
        renderContent=_render_ew_subpage,
        parentRef=main_shell_ref,
        zIndex=550,
        keyPrefix="ew_subpage_slide",
    )
    return pr.Panel(
        style=pr.Style(width="100%", height="100%"),
        children=[
            pr.Panel(
                key="ew_main_shell",
                ref=main_shell_ref,
                style=pr.Style(position=pr.Position.absolute, left=0.0, top=0.0, width="100%", height="100%"),
                children=OreTwoColumnLayout(
                    header=OreNavigationBar(title="编辑世界", showBack=True, onBack=_handle_back, socialLabel="社交 (2)", onSocialClick=partial(_set_social_open, True)),
                    sidebar=OreSideMenu(items=list(_EDIT_WORLD_TABS), activeKey=active_tab, onSelect=_select_tab,
                                        header=preview, subpixelY=remainder, scrollable=True),
                    pageCache={
                        "activeKey": active_tab,
                        "renderPage": _render_page,
                        "maxCached": 8,
                        "preloadKeys": [t["key"] for t in _EDIT_WORLD_TABS],
                        "scrollBottomGap": 0.0,
                    },
                    backdropTexture=options.get("backdropTexture", "hbui/background-main"),
                ),
            ),
            ew_subpage_slide,
        ] + overlays,
    )
