# -*- coding: utf-8 -*-
"""Layer A Offline PyreactMC Unit Tests for Batch T1-B4 (Gameplay, DDUI, Editor)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from tests.pyreact_harness import OfflineRenderSession


def test_gameplay_all_10_components_and_interactions():
    sess = OfflineRenderSession(640.0, 360.0)
    pr = sess.pyreact
    from oreui.components.gameplay import (
        AnvilPanel,
        ContainerGrid,
        FurnaceProgress,
        HealthHeartBar,
        InventoryHotbar,
        ItemSlot,
        McPanel,
        OrePaperDoll,
        RecipeBookPanel,
        TradeOfferRow,
    )

    events = []

    @pr.Component
    def GameplayBoard():
        sel_slot, set_sel_slot = pr.use_state(0)
        hotbar_idx, set_hotbar_idx = pr.use_state(2)
        slot_clicks, set_slot_clicks = pr.use_state(0)
        picked_recipe, set_picked_recipe = pr.use_state("")

        def on_single_slot():
            events.append("single_slot")
            set_slot_clicks(slot_clicks + 1)

        def on_grid_click(idx):
            events.append(("grid", idx))
            set_sel_slot(idx)

        def on_trade_ok():
            events.append("trade_ok")

        def on_trade_oos():
            events.append("trade_oos")

        def on_recipe(spec):
            name = spec.get("name", spec.get("itemName", ""))
            events.append(("recipe", name))
            set_picked_recipe(name)

        def on_hotbar(idx):
            events.append(("hotbar", idx))
            set_hotbar_idx(idx)

        def on_anvil_slot(idx):
            events.append(("anvil", idx))

        recipes = [
            {"name": "Wooden Pickaxe", "itemName": "minecraft:wooden_pickaxe", "category": "equipment", "count": 1, "craftable": True},
            {"name": "Oak Planks", "itemName": "minecraft:planks", "category": "construction", "count": 44, "craftable": True},
            {"name": "Diamond Sword", "itemName": "minecraft:diamond_sword", "category": "equipment", "count": 1, "craftable": False},
        ]

        return pr.Panel(
            style=pr.Style(width=620, height=350, padding=4, gap=4),
            children=[
                McPanel(
                    title="箱子与熔炉",
                    variant="chest",
                    onClose=lambda: events.append("panel_close"),
                    style=pr.Style(width=220),
                    children=[
                        pr.Panel(
                            style=pr.Style(flexDirection=pr.FlexDirection.row, gap=6, alignItems=pr.AlignItems.center),
                            children=[
                                ItemSlot(
                                    key="hero_slot",
                                    itemName="minecraft:diamond_sword",
                                    count=16,
                                    durability=0.4,
                                    selected=True,
                                    onClick=on_single_slot,
                                ),
                                ItemSlot(
                                    key="fallback_slot",
                                    textureId="hbui/anvil",
                                    count=2,
                                ),
                                FurnaceProgress(burnProgress=0.75, cookProgress=0.5, showPercent=True),
                            ],
                        ),
                        ContainerGrid(
                            columns=3,
                            rows=2,
                            selectedIndex=sel_slot,
                            items=[
                                {"itemName": "minecraft:iron_ingot", "count": 32},
                                {"itemName": "minecraft:coal", "count": 64},
                                {"itemName": "minecraft:gold_ingot", "count": 8},
                            ],
                            onSlotClick=on_grid_click,
                        ),
                    ],
                ),
                AnvilPanel(
                    title="铁砧修复",
                    inputA={"itemName": "minecraft:diamond_pickaxe", "durability": 0.3},
                    inputB={"itemName": "minecraft:diamond", "count": 19},
                    output={"itemName": "minecraft:diamond_pickaxe", "enchant": True},
                    repairCost=7,
                    canAfford=True,
                    renameValue="Fortune Pick",
                    onSlotClick=on_anvil_slot,
                    style=pr.Style(width=180),
                ),
                AnvilPanel(
                    title="过于昂贵",
                    repairCost=45,
                    canAfford=False,
                    tooExpensive=True,
                    style=pr.Style(width=180),
                ),
                RecipeBookPanel(
                    title="配方书 " + picked_recipe,
                    recipes=recipes,
                    columns=3,
                    gridHeight=48.0,
                    onSelectRecipe=on_recipe,
                    style=pr.Style(width=180),
                ),
                TradeOfferRow(
                    buyA={"itemName": "minecraft:emerald", "count": 5},
                    buyB={"itemName": "minecraft:book", "count": 1},
                    sell={"itemName": "minecraft:enchanted_book", "enchant": True},
                    emeraldCost=5,
                    label="经验修补",
                    selected=True,
                    onClick=on_trade_ok,
                    style=pr.Style(width=180),
                ),
                TradeOfferRow(
                    buyA={"itemName": "minecraft:emerald", "count": 12},
                    sell={"itemName": "minecraft:diamond_chestplate"},
                    emeraldCost=12,
                    label="已售罄",
                    outOfStock=True,
                    onClick=on_trade_oos,
                    style=pr.Style(width=180),
                ),
                OrePaperDoll(
                    entityIdentifier="minecraft:player",
                    scale=0.8,
                    title="玩家预览",
                    caption="Entity PaperDoll",
                    width=54.0,
                    height=64.0,
                ),
                HealthHeartBar(health=15, maxHealth=20, hardcore=False, absorption=3),
                HealthHeartBar(health=11, maxHealth=20, hardcore=True),
                InventoryHotbar(
                    items=[{"itemName": "minecraft:stone_sword"}, {"itemName": "minecraft:bread", "count": 27}],
                    selectedIndex=hotbar_idx,
                    onSelect=on_hotbar,
                ),
            ],
        )

    sess.mount(GameplayBoard())
    assert sess.assert_all_sprites_exist_in_rp() == []
    assert all(lbl.text == "" for lbl in sess.find_labels())

    # Verify pr.Item received SetUiItem (PyreactMC encodes unicode -> utf-8 bytes in Py3 harness)
    item_ctrls = [c for c in sess.all_controls() if c.kind == "item"]
    assert len(item_ctrls) >= 8
    item_ids = [
        c.item_args[0].decode("utf-8") if isinstance(c.item_args[0], bytes) else c.item_args[0]
        for c in item_ctrls if c.item_args
    ]
    assert "minecraft:diamond_sword" in item_ids
    assert "minecraft:diamond_pickaxe" in item_ids

    # Verify pr.PaperDoll received RenderEntity
    doll_ctrls = [c for c in sess.all_controls() if c.kind == "paper_doll"]
    assert len(doll_ctrls) == 1
    assert doll_ctrls[0].paper_doll_params is not None
    assert doll_ctrls[0].paper_doll_params.get("entity_identifier") == "minecraft:player"

    # Verify authentic vanilla heart textures rendered (full, half, empty bg, hardcore, absorption)
    sprites = {img.sprite for img in sess.find_images()}
    assert "textures/pyreact_ore/vanilla/heart_background" in sprites
    assert "textures/pyreact_ore/vanilla/heart" in sprites
    assert "textures/pyreact_ore/vanilla/heart_half" in sprites
    assert "textures/pyreact_ore/vanilla/hardcore/heart" in sprites
    assert "textures/pyreact_ore/vanilla/hardcore/heart_half" in sprites
    assert "textures/pyreact_ore/vanilla/absorption_heart" in sprites
    assert "textures/pyreact_ore/hbui/disabled_cross" in sprites

    # Test ItemSlot click (the first 18x18 slot with "16" stack count label)
    sess.click_button_with_label("16")
    assert "single_slot" in events

    # Test TradeOfferRow active click & out-of-stock rejection
    sess.click_button_with_label("经验修补")
    assert "trade_ok" in events
    sess.click_button_with_label("已售罄")
    assert "trade_oos" not in events

    # Test ContainerGrid slot click ("32" is in slot 0)
    sess.click_button_with_label("32")
    assert ("grid", 0) in events

    # Test AnvilPanel input B slot click ("19" is diamonds count)
    sess.click_button_with_label("19")
    assert ("anvil", 1) in events

    # Test InventoryHotbar slot click ("27" is in hotbar slot 1)
    sess.click_button_with_label("27")
    assert ("hotbar", 1) in events

    # Test RecipeBookPanel recipe selection ("44" is Oak Planks count)
    sess.click_button_with_label("44")
    assert ("recipe", "Oak Planks") in events

    assert sess.assert_all_sprites_exist_in_rp() == []
    sess.unmount()
    print("  [PASS] test_gameplay_all_10_components_and_interactions (10/10 gameplay components)")


def test_ddui_components_and_renderer():
    sess = OfflineRenderSession(640.0, 360.0)
    pr = sess.pyreact
    from oreui.components.ddui import (
        DduiCustomForm,
        DduiFormPanel,
        DduiMessageBox,
        DduiRenderer,
    )
    from oreui.tokens.assets_catalog import DDUI_PANEL_NINE_SLICE_LRTB

    events = []

    msg_schema = {
        "type": "messageBox",
        "title": "确认删除世界",
        "body": "此操作无法撤销，确定要永久删除该世界吗？",
        "buttons": [
            {"id": "delete", "label": "确认删除", "role": "destructive"},
            {"id": "cancel", "label": "取消操作", "role": "secondary"},
        ],
    }

    form_schema = json.dumps({
        "type": "customForm",
        "title": "服务器规则配置",
        "submitLabel": "应用配置",
        "controls": [
            {"id": "hdr", "type": "header", "text": "基础选项"},
            {"id": "lbl", "type": "label", "text": "调整以下实时参数："},
            {"id": "div1", "type": "divider"},
            {"id": "motd", "type": "textField", "label": "服务器标语", "defaultValue": "Welcome", "placeholder": "输入标语"},
            {"id": "pvp", "type": "toggle", "label": "允许 PVP", "description": "玩家间伤害开关", "defaultValue": False},
            {"id": "difficulty", "type": "slider", "label": "难度等级", "min": 0, "max": 10, "step": 1, "defaultValue": 3},
            {
                "id": "gamemode",
                "type": "dropdown",
                "label": "默认模式",
                "defaultValue": "survival",
                "options": [
                    {"value": "survival", "label": "生存模式"},
                    {"value": "creative", "label": "创造模式"},
                    {"value": "adventure", "label": "冒险模式"},
                ],
            },
            {"id": "sp1", "type": "spacer", "height": 4},
            {"id": "ping_btn", "type": "button", "label": "测试连接", "role": "secondary"},
        ],
    })

    @pr.Component
    def DduiBoard():
        return pr.Panel(
            style=pr.Style(width=620, height=350, flexDirection=pr.FlexDirection.row, gap=6, padding=4),
            children=[
                DduiRenderer(
                    schema=msg_schema,
                    onAction=lambda aid: events.append(("msg_action", aid)),
                    onClose=lambda: events.append("msg_close"),
                    style=pr.Style(width=180),
                ),
                DduiRenderer(
                    schema=form_schema,
                    onChange=lambda k, v: events.append(("field", k, v)),
                    onAction=lambda aid: events.append(("form_action", aid)),
                    onSubmit=lambda vals: events.append(("submit", vals)),
                    onClose=lambda: events.append("form_close"),
                    style=pr.Style(width=220),
                ),
                DduiFormPanel(
                    title="独立表单框",
                    scrollable=True,
                    bodyHeight=60.0,
                    children=DduiMessageBox(
                        title="内嵌消息",
                        body="测试独立调用",
                        button1="好的",
                        onButton1=lambda: events.append("direct_msg"),
                        style=pr.Style(width=160),
                    ),
                    style=pr.Style(width=180),
                ),
            ],
        )

    sess.mount(DduiBoard())
    assert sess.assert_all_sprites_exist_in_rp() == []
    assert all(lbl.text == "" for lbl in sess.find_labels())

    # Verify exact DDUI_PANEL_NINE_SLICE_LRTB (4, 4, 4, 6) applied to panel background sprites
    ddui_panel_imgs = [
        img for img in sess.find_images()
        if img.sprite == "textures/pyreact_ore/hbui/neutral-elevated-control-panel"
    ]
    assert len(ddui_panel_imgs) >= 3
    expected_slice = tuple(float(x) for x in DDUI_PANEL_NINE_SLICE_LRTB)
    assert all(img.nine_slice_data == expected_slice for img in ddui_panel_imgs)

    # Test DduiRenderer messageBox button click
    sess.click_button_with_label("确认删除")
    assert ("msg_action", "delete") in events

    # Test DduiRenderer customForm toggle interaction
    sw_btns = [
        b for b in sess.find_buttons()
        if b.GetChildByPath("/default").sprite.endswith("/switch_off_default")
    ]
    assert len(sw_btns) == 1
    assert sw_btns[0].size == (30.0, 16.0)
    sess.click_button(sw_btns[0])
    assert ("field", "pvp", True) in events
    assert sw_btns[0].GetChildByPath("/default").sprite.endswith("/switch_on_default")

    # Test dropdown open + option selection
    sess.click_button_with_label("生存模式")
    sess.click_button_with_label("创造模式")
    assert ("field", "gamemode", "creative") in events

    # Test customForm action button + submit button
    sess.click_button_with_label("测试连接")
    assert ("form_action", "ping_btn") in events

    sess.click_button_with_label("应用配置")
    submit_events = [e for e in events if isinstance(e, tuple) and e[0] == "submit"]
    assert len(submit_events) == 1
    assert submit_events[0][1]["pvp"] is True
    assert submit_events[0][1]["gamemode"] == "creative"

    # Verify DduiCustomForm direct mount + invalid schema fallback
    sess.unmount()

    sess2 = OfflineRenderSession(427.0, 240.0)
    sess2.mount(pr.Panel(
        style=pr.Style(width=400, height=220, gap=4),
        children=[
            DduiCustomForm(title="DirectForm", controls=[{"id": "a", "type": "label", "text": "Hello"}]),
            DduiRenderer(schema="{invalid json"),
            DduiRenderer(schema={"type": "unknownType", "title": "Oops"}),
        ],
    ))
    assert sess2.assert_all_sprites_exist_in_rp() == []
    assert len(sess2.find_labels("Invalid DDUI schema payload.")) == 1
    assert len(sess2.find_labels("Unsupported DDUI schema type: unknowntype")) == 1
    sess2.unmount()
    print("  [PASS] test_ddui_components_and_renderer (4/4 DDUI components + 9 controls)")


def test_editor_components_and_theme_switching():
    sess = OfflineRenderSession(640.0, 360.0)
    pr = sess.pyreact
    from oreui.components.button import OreButton
    from oreui.components.editor import (
        EditorDrawer,
        EditorMenuBar,
        EditorPanel,
        EditorPropertyRow,
        EditorThemeProvider,
        EditorToolRail,
        EditorVector3Input,
        resolve_editor_theme_id,
    )
    from oreui.core.theme import get_active_editor_theme
    from oreui.components.typography import OreText

    events = []

    @pr.Component
    def EditorWorkspace():
        theme_name, set_theme_name = pr.use_state("Dark")
        tool_id, set_tool_id = pr.use_state("select")
        vec_val, set_vec_val = pr.use_state({"x": 10, "y": 64, "z": -12})

        def cycle_theme():
            order = ("Dark", "Light", "HighContrast", "Redstone", "Bedrock")
            nxt = order[(order.index(theme_name) + 1) % len(order)]
            set_theme_name(nxt)
            events.append(("theme", nxt))

        def on_tool(tid):
            set_tool_id(tid)
            events.append(("tool", tid))

        def on_menu_item(item):
            events.append(("menu", item.get("id")))

        def on_vec(nxt):
            set_vec_val(nxt)
            events.append(("vec", nxt))

        return EditorThemeProvider(
            theme=theme_name,
            bordered=True,
            style=pr.Style(width=620, height=340, padding=4, gap=4),
            children=[
                EditorMenuBar(
                    onItemClick=on_menu_item,
                ),
                pr.Panel(
                    style=pr.Style(flex=1, flexDirection=pr.FlexDirection.row, gap=4),
                    children=[
                        EditorToolRail(
                            selectedId=tool_id,
                            onSelect=on_tool,
                        ),
                        EditorPanel(
                            title="属性检查器 " + tool_id,
                            icon="settingsIcon",
                            onClose=lambda: events.append("panel_close"),
                            style=pr.Style(flex=1),
                            children=[
                                EditorPropertyRow(
                                    label="当前主题",
                                    control=OreButton(
                                        label="切换主题:" + theme_name,
                                        role="primary",
                                        size="sm",
                                        onClick=cycle_theme,
                                    ),
                                ),
                                EditorPropertyRow(
                                    label="坐标位置",
                                    description="世界坐标",
                                    inline=False,
                                    control=EditorVector3Input(
                                        label="Position",
                                        value=vec_val,
                                        isInteger=True,
                                        showReset=True,
                                        onChange=on_vec,
                                    ),
                                ),
                            ],
                        ),
                    ],
                ),
                EditorDrawer(
                    tabs=[
                        {"id": "output", "label": "输出日志", "icon": "documentIcon", "content": OreText(content="Build succeeded.")},
                        {"id": "assets", "label": "资源浏览", "icon": "folderOpenIcon", "content": OreText(content="1442 assets loaded.")},
                    ],
                    onSelectTab=lambda tid: events.append(("tab", tid)),
                    onClose=lambda: events.append("drawer_close"),
                ),
            ],
        )

    sess.mount(EditorWorkspace())
    assert sess.assert_all_sprites_exist_in_rp() == []
    assert all(lbl.text == "" for lbl in sess.find_labels())
    assert get_active_editor_theme() == "minecraft:editor:theme:dark"

    # Verify EditorThemeProvider switches active theme through Light -> HighContrast -> Redstone -> Bedrock
    sess.click_button_with_label("切换主题:Dark")
    assert get_active_editor_theme() == "minecraft:editor:theme:light"
    sess.click_button_with_label("切换主题:Light")
    assert get_active_editor_theme() == "minecraft:editor:theme:high_contrast"
    sess.click_button_with_label("切换主题:HighContrast")
    assert get_active_editor_theme() == "minecraft:editor:theme:redstone"
    sess.click_button_with_label("切换主题:Redstone")
    assert get_active_editor_theme() == resolve_editor_theme_id("Bedrock")

    # Verify EditorMenuBar dropdown open & item click
    sess.click_button_with_label("File")
    assert len(sess.find_labels("New Project")) == 1
    sess.click_button_with_label("New Project")
    assert ("menu", "file.new") in events

    # Verify EditorToolRail selection (default 5 tools are 20x20 buttons; index 1 is 'brush')
    tool_btns = [b for b in sess.find_buttons() if b.size == (20.0, 20.0)]
    assert len(tool_btns) == 5
    sess.click_button(tool_btns[1])
    assert ("tool", "brush") in events
    assert len(sess.find_labels("属性检查器 brush")) == 1

    # Verify EditorDrawer tab switching
    assert len(sess.find_labels("Build succeeded.")) == 1
    sess.click_button_with_label("资源浏览")
    assert ("tab", "assets") in events
    assert len(sess.find_labels("1442 assets loaded.")) == 1

    # Verify EditorVector3Input X/Y/Z axis badges present
    assert len(sess.find_labels("X")) >= 1
    assert len(sess.find_labels("Y")) >= 1
    assert len(sess.find_labels("Z")) >= 1

    assert sess.assert_all_sprites_exist_in_rp() == []
    sess.unmount()
    print("  [PASS] test_editor_components_and_theme_switching (7/7 Editor components)")


if __name__ == "__main__":
    test_gameplay_all_10_components_and_interactions()
    test_ddui_components_and_renderer()
    test_editor_components_and_theme_switching()
    print("=== LAYER A T1-B4 (GAMEPLAY + DDUI + EDITOR) TESTS: ALL PASS ===")
