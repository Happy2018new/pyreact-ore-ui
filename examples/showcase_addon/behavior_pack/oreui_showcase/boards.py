# -*- coding: utf-8 -*-
# pylint: disable=unexpected-keyword-arg,E1123
"""Showcase boards for pure-background NetEase 3.11 calibration & T1/T2 pixel verification (Python 2.7)."""

import pyreact
from oreui.components import (
    BackButton,
    BevelBox,
    CloseButton,
    HardcoreSwitch,
    LinkButton,
    NineSlicePanel,
    OreAnimatedSprite,
    OreBadge,
    OreBanner,
    OreButton,
    OreCaption,
    OreCheckbox,
    OreDivider,
    OreGradient,
    OreHeading,
    OreIcon,
    OreImage,
    OreLabel,
    OreProgressBar,
    OreRadioGroup,
    OreSpinner,
    OreSwitch,
    OreTag,
    OreText,
    SquareIconButton,
)
from oreui.core import (
    apply_button_state_nineslices,
    palette_color,
    rem,
    resolve_nineslice,
    resolve_semantic_color,
)
from oreui.tokens.icons import SETTINGS_TAB_ICONS


@pyreact.Component
def CalibrationBoard():
    """Phase 1 live NetEase 3.11 coordinate, 9-slice & movable-type typography calibration board."""
    panel_src, panel_lrtb = resolve_nineslice("hbui/neutral-elevated-control-panel")
    btn_src, btn_lrtb = resolve_nineslice("hbui/buttondefault")
    btn_ref = pyreact.use_ref(None)

    def on_mount():
        apply_button_state_nineslices(btn_ref.current, btn_lrtb)

    pyreact.use_effect(on_mount, [])

    return pyreact.Panel(
        style=pyreact.Style(
            width="100%",
            height="100%",
            flexDirection=pyreact.FlexDirection.column,
            padding=0,
        ),
        children=[
            pyreact.Image(
                style=pyreact.Style(
                    position=pyreact.Position.absolute,
                    top=0,
                    left=0,
                    width="100%",
                    height="100%",
                ),
                color=palette_color("bg_dark"),
            ),
            pyreact.Panel(
                style=pyreact.Style(
                    width="100%",
                    height=rem(4.8),
                    flexDirection=pyreact.FlexDirection.row,
                    alignItems=pyreact.AlignItems.center,
                    justifyContent=pyreact.JustifyContent.center,
                ),
                children=[
                    pyreact.Image(
                        style=pyreact.Style(
                            position=pyreact.Position.absolute,
                            top=0,
                            left=0,
                            width="100%",
                            height="100%",
                        ),
                        color=palette_color("bg_header_light"),
                    ),
                    OreText(
                        content="Ore UI v2 活字印刷校准 · 设置",
                        variant="title",
                        color=palette_color("text_dark"),
                        align="center",
                    ),
                ],
            ),
            pyreact.Panel(
                style=pyreact.Style(
                    flex=1,
                    padding=8,
                    gap=8,
                    flexDirection=pyreact.FlexDirection.column,
                ),
                children=[
                    pyreact.Panel(
                        style=pyreact.Style(
                            flexDirection=pyreact.FlexDirection.row,
                            alignItems=pyreact.AlignItems.center,
                            gap=8,
                        ),
                        children=[
                            pyreact.Image(
                                style=pyreact.Style(width=rem(2.4), height=rem(2.4)),
                                src=SETTINGS_TAB_ICONS.get("accessibility"),
                            ),
                            pyreact.Image(
                                style=pyreact.Style(width=rem(2.4), height=rem(2.4)),
                                src=SETTINGS_TAB_ICONS.get("video"),
                            ),
                            pyreact.Image(
                                style=pyreact.Style(width=rem(2.4), height=rem(2.4)),
                                src=SETTINGS_TAB_ICONS.get("game"),
                            ),
                            OreIcon(name="Settings", size=12, color=palette_color("white")),
                            OreIcon(name="Accessibility", size=12, color=palette_color("primary_green")),
                            pyreact.Image(
                                style=pyreact.Style(width=rem(4.0), height=rem(4.0)),
                                color=resolve_semantic_color("primary", "background", "default"),
                            ),
                        ],
                    ),
                    NineSlicePanel(
                        textureId="hbui/neutral-elevated-control-panel",
                        style=pyreact.Style(width=260, height=48, padding=8),
                        children=[
                            OreText(
                                content="《Minecraft》活字中文与符号：100%【】、；：“”‘’…—✓✕",
                                variant="body",
                                color=palette_color("text_light"),
                            ),
                        ],
                    ),
                    pyreact.Button(
                        ref=btn_ref,
                        style=pyreact.Style(width=140, height=rem(4.0)),
                        buttonBuilder=lambda _s: pyreact.Image(src=btn_src),
                        children=[
                            OreText(
                                content="9-Slice 按钮",
                                variant="button",
                                color=palette_color("text_dark"),
                                align="center",
                            ),
                        ],
                    ),
                ],
            ),
        ],
    )


@pyreact.Component
def T1B1Board():
    """Checkpoint #2 live showcase verifying all 26 T1-B1 atomic components & movable-type glyphs."""
    clicks, set_clicks = pyreact.use_state(0)
    sw_on, set_sw = pyreact.use_state(True)
    hc_on, set_hc = pyreact.use_state(False)
    cb_on, set_cb = pyreact.use_state(True)
    radio_val, set_radio = pyreact.use_state("survival")

    def on_primary():
        set_clicks(clicks + 1)

    return pyreact.Panel(
        style=pyreact.Style(
            width="100%",
            height="100%",
            flexDirection=pyreact.FlexDirection.column,
        ),
        children=[
            # Dark backdrop
            pyreact.Image(
                style=pyreact.Style(
                    position=pyreact.Position.absolute,
                    top=0, left=0, width="100%", height="100%",
                ),
                color=palette_color("bg_dark"),
            ),
            # Ore UI light header bar with BackButton + movable-type title + CloseButton
            pyreact.Panel(
                style=pyreact.Style(
                    width="100%",
                    height=rem(4.8),
                    paddingLeft=6,
                    paddingRight=6,
                    flexDirection=pyreact.FlexDirection.row,
                    alignItems=pyreact.AlignItems.center,
                    justifyContent=pyreact.JustifyContent.space_between,
                ),
                children=[
                    pyreact.Image(
                        style=pyreact.Style(
                            position=pyreact.Position.absolute,
                            top=0, left=0, width="100%", height="100%",
                        ),
                        color=palette_color("bg_header_light"),
                    ),
                    BackButton(onClick=on_primary),
                    OreText(
                        content="T1-B1 核心原子组件 · 活字印刷验收",
                        variant="title",
                        color=palette_color("text_dark"),
                        align="center",
                    ),
                    CloseButton(onClick=on_primary),
                ],
            ),
            # Two-column showcase grid fitting comfortably in 640x360 logical px
            pyreact.Panel(
                style=pyreact.Style(
                    flex=1,
                    padding=8,
                    gap=10,
                    flexDirection=pyreact.FlexDirection.row,
                ),
                children=[
                    # Left column: Typography, Buttons, Icons & Media
                    pyreact.Panel(
                        style=pyreact.Style(
                            flex=1,
                            gap=6,
                            flexDirection=pyreact.FlexDirection.column,
                        ),
                        children=[
                            OreHeading(content="标题 Header2 · 1.26.71", level=2),
                            OreText(
                                content="《Minecraft》正文：中文标点，。！？；：（）【】“”‘’…—✓✕ 100%",
                                variant="body",
                            ),
                            OreCaption(content="说明文本：所有汉字与标点由 64px 官方活字图集逐字绘制。"),
                            OreDivider(),
                            # Buttons row
                            pyreact.Panel(
                                style=pyreact.Style(
                                    flexDirection=pyreact.FlexDirection.row,
                                    gap=5,
                                    alignItems=pyreact.AlignItems.center,
                                ),
                                children=[
                                    OreButton(
                                        label="创建世界 (" + str(clicks) + ")",
                                        role="primary",
                                        onClick=on_primary,
                                    ),
                                    OreButton(label="取消", role="secondary", onClick=on_primary),
                                    OreButton(label="删除", role="destructive", onClick=on_primary),
                                    SquareIconButton(icon="Settings", onClick=on_primary),
                                    LinkButton(label="帮助链接", onClick=on_primary),
                                ],
                            ),
                            # Icons & Media strip (whitened MENUS_ICONS + colored SETTINGS_TAB_ICONS + badges)
                            BevelBox(
                                style=pyreact.Style(
                                    padding=6,
                                    gap=6,
                                    flexDirection=pyreact.FlexDirection.row,
                                    alignItems=pyreact.AlignItems.center,
                                ),
                                children=[
                                    OreIcon(name="accessibility", size=14),
                                    OreIcon(name="video", size=14),
                                    OreIcon(name="audio", size=14),
                                    OreIcon(name="game", size=14),
                                    OreIcon(name="Settings", size=12, color=palette_color("white")),
                                    OreIcon(name="World", size=12, color=palette_color("primary_green")),
                                    OreIcon(name="Warning", size=12, color=palette_color("notice_yellow")),
                                    OreIcon(name="Delete", size=12, color=palette_color("destructive_red")),
                                    OreSpinner(size=14),
                                    OreTag(label="正式版", role="primary"),
                                    OreTag(label="实验", role="notice"),
                                    OreBadge(content="9+"),
                                ],
                            ),
                            # NineSlicePanel + Gradient + AnimatedSprite
                            NineSlicePanel(
                                textureId="hbui/neutral-elevated-control-panel",
                                style=pyreact.Style(
                                    width="100%",
                                    height=42,
                                    padding=6,
                                    flexDirection=pyreact.FlexDirection.row,
                                    alignItems=pyreact.AlignItems.center,
                                    gap=8,
                                ),
                                children=[
                                    OreImage(textureId="hbui/accessibility", style=pyreact.Style(width=18, height=18)),
                                    OreAnimatedSprite(
                                        spriteId="hbui/anim/animation",
                                        style=pyreact.Style(width=16, height=16),
                                    ),
                                    OreLabel(content="九宫格面板 (4,4,4,6)", required=True),
                                    OreGradient(gradientId="hero_vignette", style=pyreact.Style(width=36, height=16)),
                                ],
                            ),
                        ],
                    ),
                    # Right column: Selection controls & Feedback
                    pyreact.Panel(
                        style=pyreact.Style(
                            flex=1,
                            gap=6,
                            flexDirection=pyreact.FlexDirection.column,
                        ),
                        children=[
                            OreBanner(
                                message="您可以随时按 Ctrl+B 切换屏幕阅读器，或在右侧调整界面动画。",
                                role="informative",
                            ),
                            OreBanner(
                                message="纯后台无焦点调试已启用（WS_EX_NOACTIVATE）。",
                                role="success",
                            ),
                            # Switch row
                            pyreact.Panel(
                                style=pyreact.Style(
                                    flexDirection=pyreact.FlexDirection.row,
                                    alignItems=pyreact.AlignItems.center,
                                    justifyContent=pyreact.JustifyContent.space_between,
                                ),
                                children=[
                                    OreLabel(content="UI 文本转语音输出"),
                                    OreSwitch(checked=sw_on, onChange=set_sw),
                                ],
                            ),
                            HardcoreSwitch(
                                checked=hc_on,
                                title="极限模式（Hardcore）",
                                description="死亡后无法重生，难度锁定为困难。",
                                onChange=set_hc,
                            ),
                            OreCheckbox(
                                checked=cb_on,
                                label="开启平滑界面过渡动画",
                                onChange=set_cb,
                            ),
                            OreRadioGroup(
                                value=radio_val,
                                options=[
                                    {"value": "survival", "label": "生存模式"},
                                    {"value": "creative", "label": "创造模式"},
                                    {"value": "adventure", "label": "冒险模式"},
                                ],
                                onChange=set_radio,
                            ),
                            OreDivider(),
                            OreLabel(content="本地存储空间占用：68%"),
                            OreProgressBar(value=0.68, style=pyreact.Style(width="100%")),
                        ],
                    ),
                ],
            ),
        ],
    )


@pyreact.Component
def T1B2Board():
    """Live pure-background showcase for T1-B2 (Inputs, Containers, Navigation, Overlays)."""
    import oreui.components as C
    from oreui.core._portal import OrePortalHost
    active_tab, set_tab = pyreact.use_state("worlds")
    side_key, set_side = pyreact.use_state("accessibility")
    dd_val, set_dd = pyreact.use_state("normal")
    slider_val, set_slider = pyreact.use_state(12.0)
    search_val, set_search = pyreact.use_state("")
    acc_open, set_acc = pyreact.use_state(True)
    tog_on, set_tog = pyreact.use_state(True)

    return pyreact.Panel(
        style=pyreact.Style(width="100%", height="100%", flexDirection=pyreact.FlexDirection.column),
        children=[
            pyreact.Image(
                src="textures/ui/white_bg",
                style=pyreact.Style(position=pyreact.Position.absolute, top=0, left=0, width="100%", height="100%"),
                color=palette_color("bg_dark"),
            ),
            C.OreNavigationBar(title="T1-B2 表单、容器与导航实机验收", onBack=lambda: None),
            C.OreTabBar(
                tabs=[
                    {"key": "worlds", "label": "世界 (6)"},
                    {"key": "realms", "label": "Realms"},
                    {"key": "servers", "label": "服务器"},
                ],
                activeKey=active_tab,
                onChange=set_tab,
            ),
            pyreact.Panel(
                style=pyreact.Style(flex=1, flexDirection=pyreact.FlexDirection.row, padding=6, gap=8),
                children=[
                    C.OreSideMenu(
                        width=136.0,
                        activeKey=side_key,
                        onSelect=set_side,
                        sections=[
                            {
                                "title": "通用",
                                "items": [
                                    {"key": "accessibility", "label": "可访问性", "icon": "accessibility"},
                                    {"key": "general", "label": "通用", "icon": "general"},
                                    {"key": "video", "label": "视频", "icon": "video"},
                                    {"key": "audio", "label": "音频", "icon": "audio"},
                                ],
                            },
                            {
                                "title": "控制",
                                "items": [
                                    {"key": "keyboard", "label": "键盘和鼠标", "icon": "keyboard-and-mouse"},
                                    {"key": "controller", "label": "控制器", "icon": "controller"},
                                ],
                            },
                        ],
                    ),
                    pyreact.Panel(
                        style=pyreact.Style(flex=1, flexDirection=pyreact.FlexDirection.column, gap=6),
                        children=[
                            C.OreSearchBar(value=search_val, placeholder="搜索设置项...", onChange=set_search),
                            C.OreToggleRow(
                                title="UI 文本转语音输出",
                                description="听取菜单选项和其他 UI 元素",
                                checked=tog_on,
                                onChange=set_tog,
                            ),
                            C.OreSlider(
                                label="渲染距离",
                                value=slider_val,
                                minValue=4.0,
                                maxValue=32.0,
                                step=2.0,
                                valueText=str(int(slider_val)) + " 区块",
                                onChange=set_slider,
                            ),
                            C.OreDropdown(
                                label="游戏难度",
                                value=dd_val,
                                options=[
                                    {"value": "peaceful", "label": "和平"},
                                    {"value": "easy", "label": "简单"},
                                    {"value": "normal", "label": "普通"},
                                    {"value": "hard", "label": "困难"},
                                ],
                                onChange=set_dd,
                            ),
                            C.OreAccordion(
                                title="高级世界选项",
                                expanded=acc_open,
                                onToggle=set_acc,
                                children=[
                                    C.OreToast(message="已切换至纯后台 WGC 渲染模式", role="success"),
                                ],
                            ),
                            C.OreInputLegend(
                                items=[
                                    {"glyph": "ENTER", "label": "选择"},
                                    {"glyph": "ESC", "label": "返回"},
                                ],
                            ),
                        ],
                    ),
                ],
            ),
            OrePortalHost(),
        ],
    )


@pyreact.Component
def T1B3Board():
    """Live pure-background showcase for T1-B3 (Lists, WorldCards & Settings Special Widgets)."""
    import oreui.components as C
    ctrl_mode, set_ctrl_mode = pyreact.use_state("joystick_aim")
    lang_val, set_lang = pyreact.use_state("zh_CN")

    return pyreact.Panel(
        style=pyreact.Style(width="100%", height="100%", flexDirection=pyreact.FlexDirection.column),
        children=[
            pyreact.Image(
                src="textures/ui/white_bg",
                style=pyreact.Style(position=pyreact.Position.absolute, top=0, left=0, width="100%", height="100%"),
                color=palette_color("bg_dark"),
            ),
            C.OreNavigationBar(title="T1-B3 卡片列表与设置专用组件验收", onBack=lambda: None),
            pyreact.Panel(
                style=pyreact.Style(flex=1, flexDirection=pyreact.FlexDirection.row, padding=8, gap=8),
                children=[
                    pyreact.Panel(
                        style=pyreact.Style(flex=1, flexDirection=pyreact.FlexDirection.column, gap=6),
                        children=[
                            pyreact.Panel(
                                style=pyreact.Style(flexDirection=pyreact.FlexDirection.row, gap=6),
                                children=[
                                    C.WorldCard(
                                        title="翡翠山谷 · 生存冒险",
                                        subtitle="2026年12月28日 · 42 MB",
                                        modeTag="生存",
                                        style=pyreact.Style(flex=1),
                                    ),
                                    C.WorldCard(
                                        title="红石机械工坊",
                                        subtitle="2026年12月27日 · 18 MB",
                                        modeTag="创造",
                                        style=pyreact.Style(flex=1),
                                    ),
                                ],
                            ),
                            C.ResourcePackRow(
                                name="原版高清质感资源包",
                                description="版本 1.26.71 · 24.5 MB",
                                active=True,
                            ),
                            C.FriendRow(
                                gamertag="AlexCrafter",
                                status="正在游玩 · 翡翠山谷",
                                online=True,
                                actionLabel="加入",
                            ),
                            C.GamertagCard(
                                gamertag="SteveBuilder",
                                status="已登录 Microsoft 账户",
                            ),
                        ],
                    ),
                    pyreact.Panel(
                        style=pyreact.Style(flex=1, flexDirection=pyreact.FlexDirection.column, gap=6),
                        children=[
                            C.StorageGauge(
                                totalMb=4096,
                                segments=[
                                    {"key": "worlds", "label": "世界", "sizeMb": 1120},
                                    {"key": "templates", "label": "模板", "sizeMb": 420},
                                    {"key": "resource_packs", "label": "资源包", "sizeMb": 280},
                                    {"key": "cache", "label": "缓存", "sizeMb": 140},
                                ],
                            ),
                            C.ControlModePreview(value=ctrl_mode, onChange=set_ctrl_mode),
                            C.KeybindRow(action="跳跃 / 飞行上升", keyLabel="SPACE"),
                            C.KeybindRow(action="潜行 / 下降", keyLabel="SHIFT"),
                            C.LanguageOptionRow(
                                code="zh_CN",
                                label="简体中文 (中国)",
                                selected=(lang_val == "zh_CN"),
                                onSelect=set_lang,
                            ),
                            C.BuildInfoRow(label="游戏版本", value="1.26.7101.0 (Ore UI v2)"),
                        ],
                    ),
                ],
            ),
        ],
    )


@pyreact.Component
def T1B4Board():
    """Live pure-background showcase for T1-B4 (Gameplay, DDUI & Editor)."""
    import oreui.components as C
    sel_hotbar, set_hotbar = pyreact.use_state(0)
    sel_tool, set_tool = pyreact.use_state("brush")

    return pyreact.Panel(
        style=pyreact.Style(width="100%", height="100%", flexDirection=pyreact.FlexDirection.column),
        children=[
            pyreact.Image(
                src="textures/ui/white_bg",
                style=pyreact.Style(position=pyreact.Position.absolute, top=0, left=0, width="100%", height="100%"),
                color=palette_color("bg_dark"),
            ),
            C.OreNavigationBar(title="T1-B4 玩法容器、DDUI 与编辑器验收", onBack=lambda: None),
            pyreact.Panel(
                style=pyreact.Style(flex=1, flexDirection=pyreact.FlexDirection.row, padding=8, gap=8),
                children=[
                    # Left: Gameplay containers + Furnace + Hearts + Hotbar
                    pyreact.Panel(
                        style=pyreact.Style(flex=1, flexDirection=pyreact.FlexDirection.column, gap=6),
                        children=[
                            C.McPanel(
                                title="熔炉与物品栏容器",
                                children=[
                                    pyreact.Panel(
                                        style=pyreact.Style(flexDirection=pyreact.FlexDirection.row, gap=8, alignItems=pyreact.AlignItems.center),
                                        children=[
                                            C.FurnaceProgress(burnProgress=0.75, cookProgress=0.60),
                                            C.ContainerGrid(
                                                columns=5,
                                                rows=2,
                                                items=[
                                                    {"itemName": "minecraft:diamond_pickaxe", "count": 1, "durability": 0.8},
                                                    {"itemName": "minecraft:oak_planks", "count": 64},
                                                    {"itemName": "minecraft:iron_ingot", "count": 32},
                                                    {"itemName": "minecraft:torch", "count": 16},
                                                    {"itemName": "minecraft:cooked_beef", "count": 24},
                                                ],
                                            ),
                                        ],
                                    ),
                                ],
                            ),
                            C.TradeOfferRow(
                                buyA={"itemName": "minecraft:emerald", "count": 5},
                                sell={"itemName": "minecraft:enchanted_book", "count": 1},
                                active=True,
                            ),
                            C.HealthHeartBar(health=15, maxHealth=20),
                            C.InventoryHotbar(
                                selectedIndex=sel_hotbar,
                                onSelect=set_hotbar,
                                items=[
                                    {"itemName": "minecraft:diamond_sword", "count": 1},
                                    {"itemName": "minecraft:diamond_pickaxe", "count": 1},
                                    {"itemName": "minecraft:cobblestone", "count": 64},
                                ],
                            ),
                        ],
                    ),
                    # Right: DDUI Renderer + Editor Panel & ToolRail
                    pyreact.Panel(
                        style=pyreact.Style(flex=1, flexDirection=pyreact.FlexDirection.column, gap=6),
                        children=[
                            C.DduiRenderer(
                                schema={
                                    "type": "messageBox",
                                    "title": "DDUI 表单渲染 (4,4,4,6)",
                                    "body": "支持国际版 1.26.71 JSON Schema 数据驱动界面。",
                                    "buttons": [
                                        {"label": "确认", "role": "primary"},
                                        {"label": "取消", "role": "secondary"},
                                    ],
                                },
                            ),
                            C.EditorThemeProvider(
                                theme="Dark",
                                children=pyreact.Panel(
                                    style=pyreact.Style(flexDirection=pyreact.FlexDirection.row, gap=6),
                                    children=[
                                        C.EditorToolRail(
                                            activeTool=sel_tool,
                                            onSelect=set_tool,
                                            tools=[
                                                {"id": "cursor", "icon": "cursorFillIcon", "label": "选择"},
                                                {"id": "brush", "icon": "brushIcon", "label": "笔刷"},
                                                {"id": "fill", "icon": "fillIcon", "label": "填充"},
                                                {"id": "move", "icon": "moveIcon", "label": "移动"},
                                            ],
                                        ),
                                        C.EditorPanel(
                                            title="变换属性 (Editor Dark)",
                                            style=pyreact.Style(flex=1),
                                            children=[
                                                C.EditorVector3Input(label="坐标", value=(128, 64, -32)),
                                            ],
                                        ),
                                    ],
                                ),
                            ),
                        ],
                    ),
                ],
            ),
        ],
    )


def build_board(board_id, props=None):
    """Resolve a showcase board ID into a Pyreact Element."""
    props = props or {}
    if board_id == "primitive_parity":
        from .primitive_parity_board import PrimitiveParityBoard
        return PrimitiveParityBoard()
    if board_id == "t1_5state_matrix":
        from .t1_matrix_board import T1FiveStateMatrixBoard
        return T1FiveStateMatrixBoard()
    if board_id == "main_menu":
        from oreui.screens.main_menu import MainMenuScreen
        return MainMenuScreen()
    if board_id == "pre_start_acc":
        from oreui.screens.pre_start import PreStartAccessibilitySettingsScreen
        return PreStartAccessibilitySettingsScreen()
    if board_id == "npp_mode":
        from oreui.screens.new_player_path import NewPlayerPathModeScreen
        return NewPlayerPathModeScreen()
    if board_id == "sign_in_offer":
        from oreui.screens.account_and_errors import SignInAchievementsScreen
        return SignInAchievementsScreen()
    if board_id == "disconnected":
        from oreui.screens.account_and_errors import DisconnectedScreen
        return DisconnectedScreen()
    if board_id == "storage_list":
        from oreui.screens.storage import StorageListScreen
        return StorageListScreen(categoryType=props.get("categoryType", "worlds"))
    if board_id == "storage_manage":
        from oreui.screens.storage import StorageManageWorldScreen
        return StorageManageWorldScreen(worldId=props.get("worldId", "world-2"))
    if board_id in ("play_worlds", "play_realms", "play_servers"):
        from oreui.screens.play import PlayScreen
        tab_map = {"play_worlds": "all", "play_realms": "realms", "play_servers": "servers"}
        return PlayScreen(initialTab=props.get("initialTab", tab_map[board_id]))
    if board_id in ("cnw_general", "cnw_advanced"):
        from oreui.screens.create_new_world import CreateNewWorldScreen
        tab_map = {"cnw_general": "general", "cnw_advanced": "advanced"}
        return CreateNewWorldScreen(initialTab=props.get("initialTab", tab_map[board_id]))
    if board_id in ("edit_world_adv", "edit_world_gen", "edit_world_packs"):
        from oreui.templates.worlds_edit import EditWorldTemplate
        tab_map = {"edit_world_adv": "advanced", "edit_world_gen": "general", "edit_world_packs": "resource_packs"}
        return EditWorldTemplate(initialTab=props.get("initialTab", tab_map[board_id]))
    if board_id in ("settings_acc", "settings_video", "settings_touch", "settings_ingame"):
        from oreui.templates.settings_screen import SettingsTemplate
        cfg = {
            "settings_acc": ("accessibility", False),
            "settings_video": ("video", False),
            "settings_touch": ("touch", False),
            "settings_ingame": ("game", True),
        }[board_id]
        return SettingsTemplate(initialCategory=props.get("initialCategory", cfg[0]), inGame=props.get("inGame", cfg[1]))
    if board_id == "t1_b1":
        return T1B1Board()
    if board_id == "t1_b2":
        return T1B2Board()
    if board_id == "t1_b3":
        return T1B3Board()
    if board_id == "t1_b4":
        return T1B4Board()
    if board_id == "calibration":
        return CalibrationBoard()
    return T1B1Board()
