# -*- coding: utf-8 -*-
# pylint: disable=unexpected-keyword-arg,E1123
"""Official Bedrock 1.26.71 `EditWorld` Screen Template (`oreui/templates/worlds_edit.py`, Python 2.7).

Implements all 7 sub-tabs (`general`, `advanced`, `multiplayer`, `cheats`, `resource_packs`,
`behavior_packs`, `experimental`) + full Pack Technical Details sub-view (`显示详细技术信息`) +
Social Drawer + World Thumbnail Picker + Delete/Experimental Confirm Modals, calibrated
against `:4173/harness/index.html?route=/edit-world/world-2/<tab>`.
"""

from functools import partial

from ..components import (
    FriendRow,
    HardcoreSwitch,
    OreBanner,
    OreButton,
    OreCaption,
    OreConfirmModal,
    OreDrawer,
    OreDropdown,
    OreHeading,
    OreModal,
    OreNavigationBar,
    OreOptionPanel,
    OreSectionHeader,
    OreSegmentedControl,
    OreSideMenu,
    OreSlider,
    OreSwitch,
    OreTextField,
    OreTextFieldWithButton,
    OreToast,
    OreTwoColumnLayout,
    ResourcePackRow,
    SquareIconButton,
)
from ..core import (
    NativeOreClipPanel,
    OreAssetImage,
    OrePageCache,
    get_pyreact,
    use_navigation_stack,
    use_viewport,
)
from ..tokens.harness_fixtures import get_fixture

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
    0: "探索世界、收集资源、合成道具、提高等级、补充体力和生命值。",
    1: "没有限制地创建、建造和探索。您可以飞行，拥有无穷的材料，并且不会被怪物伤害。",
    2: "在自定义地图中按创建者设定的规则游玩，方块仅能使用指定工具破坏。",
}

_DIFF_DESCS = {
    0: "没有敌对生物，只会生成一些中立生物。饥饿条不会消耗，且生命值会随时间回复。",
    1: "敌对生物会生成，但造成的伤害较低。饥饿条耗尽不会导致死亡。",
    2: "敌对生物按标准频率生成并造成标准伤害。饥饿条耗尽会使生命值降至半颗心。",
    3: "敌对生物造成更高伤害，僵尸可破门，饥饿耗尽会导致死亡。",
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
    ("respawnBlocksExplode", "重生方块爆炸", "床和重生锚在错误的维度中使用时会爆炸", False),
    ("immediateRespawn", "立即重生", "死亡后跳过确认界面立即重生", False),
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
        "activeRp": [p["id"] for p in (packs.get("activeTexturePacks") or ())],
        "activeBp": [p["id"] for p in (packs.get("activeBehaviorPacks") or ())],
        "exp": dict((b["id"], bool(b.get("isEnabled", False))) for b in (w_data.get("betaFeatures") or ())),
    }


def _set_nested(mut, group_name, field_key, val):
    mut((group_name, field_key), val)


def _build_sidebar_preview_header(state, vp_w, actions):
    wide = float(vp_w) >= 500.0
    col_w = (min(616.0, float(vp_w) - 24.0) / 3.0 - 16.0) if wide else (float(vp_w) / 3.0)
    thumb_w = max(72.0, round(col_w - 18.0, 2))
    thumb_h = round(thumb_w * 9.0 / 16.0, 2)
    return pr.Panel(
        style=pr.Style(width="100%", paddingHorizontal=8.0, paddingTop=8.0, flexDirection=pr.FlexDirection.column, flexShrink=0),
        children=[
            pr.Panel(
                style=pr.Style(width=thumb_w, height=thumb_h, flexShrink=0),
                children=[
                    NativeOreClipPanel(
                        style=pr.Style(width=thumb_w, height=thumb_h),
                        children=OreAssetImage(src=state["preview"], width=thumb_w, height=thumb_h, fit="cover"),
                    ),
                    SquareIconButton(
                        icon="EditImage", role="neutral", size=20.0, iconSize=12.0,
                        onClick=actions["open_thumb_modal"],
                        style=pr.Style(position=pr.Position.absolute, left=4.0, bottom=4.0, zIndex=4),
                    ),
                ],
            ),
            pr.Panel(style=pr.Style(height=6.0)),
            OreButton(label="游戏", role="primary", size="lg", fullWidth=True, onClick=actions["on_play"]),
            pr.Panel(style=pr.Style(height=2.0)),
            OreButton(label="在 Realms 上开始游戏", role="realms", size="md", fullWidth=True, onClick=actions["on_realms"]),
        ],
    )


def _render_general_tab(state, mut, vp_w):
    diff_opts = [("和平", 0), ("简单", 1), ("一般", 2), ("困难", 3)]
    diff_ctrl = (
        OreDropdown(options=diff_opts, value=state["difficulty"], onChange=partial(mut, "difficulty"))
        if float(vp_w) < 420.0 else OreSegmentedControl(options=diff_opts, value=state["difficulty"], onChange=partial(mut, "difficulty"))
    )
    return pr.Panel(
        style=pr.Style(width="100%", flexDirection=pr.FlexDirection.column),
        children=[
            OreOptionPanel(children=OreTextField(label="世界名称", value=state["worldName"], onChange=partial(mut, "worldName"))),
            OreOptionPanel(
                title="游戏模式",
                description=_MODE_DESCS.get(state["gameMode"], _MODE_DESCS[0]),
                children=OreSegmentedControl(
                    options=[("生存", 0), ("创造", 1), ("冒险", 2)],
                    value=state["gameMode"],
                    onChange=partial(mut, "gameMode"),
                ),
            ),
            OreOptionPanel(title="难度", description=_DIFF_DESCS.get(state["difficulty"], _DIFF_DESCS[0]), children=diff_ctrl),
            OreOptionPanel(
                showDivider=True,
                style=pr.Style(paddingLeft=0.0, paddingRight=0.0, paddingTop=0.0, paddingBottom=0.0),
                children=HardcoreSwitch(title="极限", description="如果死了，就不能重生。祝你好运！你会需要它。", checked=state["isHardcore"], disabled=True),
            ),
            OreOptionPanel(
                title="文件管理",
                description="大小：%s - 上次保存时间：今天" % state["fileSize"],
                showDivider=False,
                children=pr.Panel(
                    style=pr.Style(width="100%", flexDirection=pr.FlexDirection.column, gap=4.0),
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


def _render_advanced_tab(state, mut):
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
    for f_key, title, desc, locked in _ADV_TOGGLE_ROWS:
        cur_v = bool(adv.get(f_key, False))
        rows.append(
            OreOptionPanel(
                key="adv_" + f_key,
                title=title,
                description=desc,
                disabled=locked,
                control=OreSwitch(
                    checked=cur_v,
                    disabled=locked,
                    onChange=partial(_set_nested, mut, "adv", f_key),
                ),
            )
        )
    rows.append(
        OreOptionPanel(
            key="adv_respawn_radius",
            children=OreTextField(
                label="重生半径",
                value=str(adv.get("respawnRadius", 10)),
                helperText="玩家将在世界重生点周围的此距离内随机重生",
                onChange=partial(_set_nested, mut, "adv", "respawnRadius"),
            ),
        )
    )
    rows.append(
        OreOptionPanel(
            key="adv_sim_dist",
            showDivider=False,
            children=OreSlider(
                title="模拟距离",
                value=float(adv.get("simulationDistance", 8)),
                minValue=4.0,
                maxValue=12.0,
                step=2.0,
                unit=" 个区块",
                description="世界将在玩家周围的此距离内更新",
                onChange=partial(_set_nested, mut, "adv", "simulationDistance"),
            ),
        )
    )
    return pr.Panel(style=pr.Style(width="100%", flexDirection=pr.FlexDirection.column), children=rows)


def _render_multiplayer_tab(state, mut):
    mp = state["mp"]
    mp_on = bool(mp.get("multiplayerGame", True))
    return pr.Panel(
        style=pr.Style(width="100%", flexDirection=pr.FlexDirection.column),
        children=[
            OreOptionPanel(
                title="多人游戏",
                description="开启后，其他玩家可通过邀请或局域网加入您的世界",
                control=OreSwitch(checked=mp_on, onChange=partial(_set_nested, mut, "mp", "multiplayerGame")),
            ),
            OreOptionPanel(
                title="Microsoft 账户设置",
                description="选择谁可以加入此世界",
                disabled=not mp_on,
                children=OreSegmentedControl(
                    options=[("仅限受邀者", 1), ("仅限好友", 2), ("好友的好友", 3)],
                    value=int(mp.get("playerAccess", 3)),
                    disabled=not mp_on,
                    onChange=partial(_set_nested, mut, "mp", "playerAccess"),
                ),
            ),
            OreOptionPanel(
                title="对局域网玩家可见",
                description="同一网络中的玩家可在局域网世界列表看到此世界",
                disabled=not mp_on,
                control=OreSwitch(checked=bool(mp.get("lanBroadcast", True)), disabled=not mp_on, onChange=partial(_set_nested, mut, "mp", "lanBroadcast")),
            ),
            OreOptionPanel(
                title="玩家权限",
                description="从邀请加入的新玩家的默认权限等级",
                disabled=not mp_on,
                children=OreSegmentedControl(
                    options=[("游客", 0), ("成员", 1), ("操作员", 2)],
                    value=int(mp.get("playerPermissions", 1)),
                    disabled=not mp_on,
                    onChange=partial(_set_nested, mut, "mp", "playerPermissions"),
                ),
            ),
            OreOptionPanel(
                title="友军伤害",
                description="允许玩家在联机时相互造成伤害",
                disabled=not mp_on,
                showDivider=False,
                control=OreSwitch(checked=bool(mp.get("friendlyFire", True)), disabled=not mp_on, onChange=partial(_set_nested, mut, "mp", "friendlyFire")),
            ),
        ],
    )


def _render_cheats_tab(state, mut):
    ch = state["cheats"]
    enabled = bool(ch.get("cheatsEnabled", False))
    rows = [
        OreOptionPanel(
            title="作弊",
            description="开启后将永久禁用此世界的成就解锁",
            control=OreSwitch(checked=enabled, onChange=partial(_set_nested, mut, "cheats", "cheatsEnabled")),
        ),
        OreOptionPanel(
            title="昼夜更替",
            description="选择世界的时间流逝规则",
            disabled=not enabled,
            children=OreSegmentedControl(
                options=[("正常", 0), ("始终白昼", 1), ("暂停", 2)],
                value=int(ch.get("daylightCycle", 0)),
                disabled=not enabled,
                onChange=partial(_set_nested, mut, "cheats", "daylightCycle"),
            ),
        ),
    ]
    for f_key, title, desc in _CHEAT_TOGGLE_ROWS:
        rows.append(
            OreOptionPanel(
                key="ch_" + f_key,
                title=title,
                description=desc,
                disabled=not enabled,
                control=OreSwitch(checked=bool(ch.get(f_key, False)), disabled=not enabled, onChange=partial(_set_nested, mut, "cheats", f_key)),
            )
        )
    rows.append(
        OreOptionPanel(
            key="ch_tick",
            showDivider=False,
            disabled=not enabled,
            children=OreTextFieldWithButton(
                label="随机刻速度",
                value=str(ch.get("randomTickSpeed", ch.get("tickSpeed", 1))),
                disabled=not enabled,
                buttonLabel="重置",
                buttonWidth=56.0,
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


def _render_pack_tech_details(pack, is_active, kind, mut):
    kind_label = "行为包 (Behavior Pack)" if kind == "behavior" else "资源包 (Resource Pack)"
    rows = [
        OreOptionPanel(
            children=pr.Panel(
                style=pr.Style(width="100%", flexDirection=pr.FlexDirection.row, alignItems=pr.AlignItems.center, gap=8.0),
                children=[
                    OreButton(label="返回包列表", role="secondary", size="compact", onClick=partial(mut, "_tech_pack", None)),
                    OreHeading(content=pack.get("name", "包详情"), level=4, singleLine=True),
                ],
            ),
        ),
        OreOptionPanel(title="包名称", description=pack.get("name", "")),
        OreOptionPanel(title="内容标识 (Content ID)", description=pack.get("contentId", pack.get("id", ""))),
        OreOptionPanel(title="包类型", description=kind_label),
        OreOptionPanel(title="占用大小", description=pack.get("size", "未知")),
        OreOptionPanel(title="激活状态", description="当前已在世界激活" if is_active else "尚未激活（可点击下方按钮启用）"),
        OreOptionPanel(title="技术描述", description=pack.get("description", "无附加技术说明。")),
        OreOptionPanel(
            showDivider=False,
            children=OreButton(
                label="停用此包" if is_active else "激活此包",
                role="destructive" if is_active else "primary",
                fullWidth=True,
                onClick=partial(mut, "_toggle_pack", (kind, pack["id"])),
            ),
        ),
    ]
    return pr.Panel(style=pr.Style(width="100%", flexDirection=pr.FlexDirection.column), children=rows)


def _build_pack_section_rows(packs, is_active, kind, mut):
    prefix = "act" if is_active else "avl"
    out = []
    for idx, pk in enumerate(packs):
        out.append(
            pr.Panel(
                key="%s_%s_%d" % (prefix, kind, idx),
                style=pr.Style(width="100%", paddingHorizontal=12.0, paddingVertical=2.0),
                children=ResourcePackRow(
                    name=pk["name"], description=pk.get("description", ""), sizeText=pk.get("size", ""),
                    src=pk.get("imagePath", None), active=is_active,
                    onMoveUp=partial(mut, "_move_pack", (kind, pk["id"], -1)) if (is_active and idx > 0) else None,
                    onMoveDown=partial(mut, "_move_pack", (kind, pk["id"], 1)) if (is_active and idx < len(packs) - 1) else None,
                    onDetails=partial(mut, "_tech_pack", pk["id"]),
                    onToggle=partial(mut, "_toggle_pack", (kind, pk["id"])),
                ),
            )
        )
    return out


def _render_packs_tab(state, kind, tech_pack_id, mut):
    pool = _collect_pack_pool(kind)
    active_ids = state["activeBp"] if kind == "behavior" else state["activeRp"]
    by_id = dict((p["id"], p) for p in pool)
    if tech_pack_id and tech_pack_id in by_id:
        return _render_pack_tech_details(by_id[tech_pack_id], tech_pack_id in active_ids, kind, mut)

    active_packs = [by_id[pid] for pid in active_ids if pid in by_id]
    avail_packs = [p for p in pool if p["id"] not in active_ids]
    rows = []
    if kind == "resource":
        rows.append(
            OreOptionPanel(
                title="共享包",
                description="要求加入多人游戏的玩家下载并应用这些资源包",
                control=OreSwitch(checked=state["sharedPacks"], onChange=partial(mut, "sharedPacks")),
            )
        )
    rows.append(OreSectionHeader(title="已激活 (%d)" % len(active_packs), style=pr.Style(paddingHorizontal=12.0, paddingTop=8.0)))
    rows.extend(_build_pack_section_rows(active_packs, True, kind, mut))
    rows.append(OreSectionHeader(title="可用 (%d)" % len(avail_packs), style=pr.Style(paddingHorizontal=12.0, paddingTop=8.0)))
    rows.extend(_build_pack_section_rows(avail_packs, False, kind, mut))
    first_pk = active_packs[0] if active_packs else (avail_packs[0] if avail_packs else None)
    if first_pk is not None:
        rows.append(
            OreOptionPanel(
                showDivider=False,
                children=OreButton(label="显示详细技术信息", role="secondary", fullWidth=True, onClick=partial(mut, "_tech_pack", first_pk["id"])),
            )
        )
    return pr.Panel(style=pr.Style(width="100%", flexDirection=pr.FlexDirection.column, paddingBottom=8.0), children=rows)


def _render_experimental_tab(state, mut):
    editor = get_fixture("world_editor_zh") or {}
    betas = (editor.get("worldData") or {}).get("betaFeatures") or []
    rows = [
        pr.Panel(
            style=pr.Style(width="100%", paddingHorizontal=12.0, paddingTop=8.0, paddingBottom=4.0),
            children=OreBanner(
                role="warning",
                title="实验性功能警告",
                description="启用实验性功能可能会使世界在未来版本中变得不稳定，建议先备份世界。",
            ),
        ),
    ]
    for idx, feat in enumerate(betas):
        fid = feat["id"]
        locked = bool(feat.get("isTogglePermanentlyDisabled", False))
        rows.append(
            OreOptionPanel(
                key="exp_" + fid,
                title=feat.get("title", fid),
                description=feat.get("description", ""),
                disabled=locked,
                showDivider=(idx < len(betas) - 1),
                control=OreSwitch(
                    checked=bool(state["exp"].get(fid, False)),
                    disabled=locked,
                    onChange=partial(_set_nested, mut, "exp", fid),
                ),
            )
        )
    return pr.Panel(style=pr.Style(width="100%", flexDirection=pr.FlexDirection.column), children=rows)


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
        kind, pid, delta = val
        list_key = "activeBp" if kind == "behavior" else "activeRp"
        cur = list(nxt[list_key])
        if pid in cur:
            i = cur.index(pid)
            j = max(0, min(len(cur) - 1, i + int(delta)))
            cur[i], cur[j] = cur[j], cur[i]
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


def _render_edit_world_overlays(state, overlays, ui_cbs, mut):
    out = []
    if overlays["social"]:
        social = get_fixture("social_zh") or {}
        friends = social.get("friends") or []
        f_rows = [
            FriendRow(
                key="fr_%d" % i,
                gamertag=f.get("gamertag", "Player"),
                statusText=f.get("presenceText", "在线"),
                status=f.get("presence", "online"),
                fallbackAvatar="alex" if i % 2 == 0 else "steve",
                actionLabel="邀请",
                onAction=partial(mut, "_toast", "已向 %s 发送邀请" % f.get("gamertag", "")),
            )
            for i, f in enumerate(friends[:6])
        ]
        out.append(
            OreDrawer(
                isOpen=True, title="社交 (%d)" % len(friends),
                onClose=partial(ui_cbs["social"], False),
                children=pr.Panel(style=pr.Style(width="100%", flexDirection=pr.FlexDirection.column, gap=4.0), children=f_rows),
            )
        )
    if overlays["thumb"]:
        picks = [
            OreButton(
                key="th_%d" % i,
                label=lbl,
                role="primary" if state["preview"] == uri else "secondary",
                onClick=partial(ui_cbs["pick_thumb"], uri),
            )
            for i, (uri, lbl) in enumerate(_THUMB_CHOICES)
        ]
        out.append(
            OreModal(
                isOpen=True, title="选择世界缩略图",
                onClose=partial(ui_cbs["thumb"], False),
                children=pr.Panel(style=pr.Style(width="100%", flexDirection=pr.FlexDirection.column, gap=6.0), children=picks),
            )
        )
    if overlays["del"]:
        out.append(
            OreConfirmModal(
                isOpen=True,
                title="删除世界？",
                description="确定要永久删除「%s」吗？此操作无法撤销。" % state["worldName"],
                confirmLabel="删除世界",
                confirmRole="destructive",
                cancelLabel="取消",
                onConfirm=ui_cbs["do_delete"],
                onCancel=partial(ui_cbs["confirm_del"], False),
            )
        )
    if overlays["toast"]:
        out.append(OreToast(message=overlays["toast"], visible=True))
    return out


def _render_tab_body(tab_key, state, vp_w, tech_pack_id, mut):
    if tab_key == "general":
        return _render_general_tab(state, mut, vp_w)
    if tab_key == "advanced":
        return _render_advanced_tab(state, mut)
    if tab_key == "multiplayer":
        return _render_multiplayer_tab(state, mut)
    if tab_key == "cheats":
        return _render_cheats_tab(state, mut)
    if tab_key == "resource_packs":
        return _render_packs_tab(state, "resource", tech_pack_id, mut)
    if tab_key == "behavior_packs":
        return _render_packs_tab(state, "behavior", tech_pack_id, mut)
    return _render_experimental_tab(state, mut)


def _build_edit_world_callbacks(state, setters):
    def _on_pick_thumb(uri):
        setters["state"](dict(state, preview=uri))
        setters["thumb"](False)

    def _do_delete():
        setters["del"](False)
        setters["toast"]("已删除世界: " + state["worldName"])

    ui_cbs = {
        "toast": setters["toast"], "confirm_del": setters["del"], "tech_pack": setters["tech"],
        "social": setters["social"], "thumb": setters["thumb"],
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
    tech_pack_id, set_tech_pack_id = pr.use_state(None)
    social_open, set_social_open = pr.use_state(False)
    thumb_open, set_thumb_open = pr.use_state(False)
    del_open, set_del_open = pr.use_state(False)
    toast_msg, set_toast_msg = pr.use_state(None)
    vp = use_viewport()

    ui_cbs, _mut = _build_edit_world_callbacks(state, {
        "state": set_state, "toast": set_toast_msg, "del": set_del_open,
        "tech": set_tech_pack_id, "social": set_social_open, "thumb": set_thumb_open,
    })

    def _select_tab(tab_key):
        set_tech_pack_id(None)
        set_active_tab(_TAB_ALIASES.get(tab_key, tab_key))

    def _handle_back():
        if tech_pack_id is not None:
            set_tech_pack_id(None)
        elif callable(onBack):
            onBack()

    use_navigation_stack(_handle_back)
    sidebar_actions = {
        "open_thumb_modal": partial(set_thumb_open, True),
        "on_play": onPlay if callable(onPlay) else partial(_mut, "_toast", "正在启动世界: " + state["worldName"]),
        "on_realms": partial(_mut, "_toast", "正在连接 Realms..."),
    }
    vp_w = float(vp.get("safe_width", vp.get("screen_width", 480.0)))

    def _render_page(tab_key):
        return _render_tab_body(tab_key, state, vp_w, tech_pack_id, _mut)

    overlays = _render_edit_world_overlays(state, {"social": social_open, "thumb": thumb_open, "del": del_open, "toast": toast_msg}, ui_cbs, _mut)
    return pr.Panel(
        style=pr.Style(width="100%", height="100%"),
        children=[
            OreTwoColumnLayout(
                header=OreNavigationBar(title="编辑世界", showBack=True, onBack=_handle_back, socialLabel="社交 (2)", onSocialClick=partial(set_social_open, True)),
                sidebar=OreSideMenu(items=list(_EDIT_WORLD_TABS), activeKey=active_tab, onSelect=_select_tab, header=_build_sidebar_preview_header(state, vp_w, sidebar_actions), scrollable=True),
                content=OrePageCache(activeKey=active_tab, renderPage=_render_page, maxCached=7),
                rightScrollable=True,
                scrollResetKey=active_tab,
                backdropTexture=options.get("backdropTexture", None),
            ),
        ] + overlays,
    )
