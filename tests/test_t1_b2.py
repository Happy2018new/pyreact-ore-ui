# -*- coding: utf-8 -*-
"""Layer A Unit Tests for all 25 T1-B2 Ore UI v2 components (inputs/containers/navigation/overlays)."""
from __future__ import annotations

import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from tests.pyreact_harness import OfflineRenderSession


def _assert_movable_type_clean(sess, min_glyphs=10):
    missing = sess.assert_all_sprites_exist_in_rp()
    assert missing == [], f"Missing sprites in resource_pack: {missing}"
    glyph_imgs = [
        img for img in sess.find_images()
        if img.sprite.startswith("textures/pyreact_ore/type/")
    ]
    assert len(glyph_imgs) >= min_glyphs, (
        f"Expected >= {min_glyphs} movable-type glyphs, got {len(glyph_imgs)}"
    )
    assert all(img.uv is not None and img.uv_size is not None for img in glyph_imgs)
    assert all(lbl.text == "" for lbl in sess.find_labels()), (
        "Native Label.text must stay empty so movable-type glyphs never double-render"
    )
    return len(glyph_imgs)


def test_inputs_components_and_interactions():
    sess = OfflineRenderSession(640.0, 420.0)
    pr = sess.pyreact
    from oreui.components.inputs import (
        OreDropdown,
        OreSearchBar,
        OreSlider,
        OreStepSlider,
        OreTextField,
        OreTextFieldWithButton,
        OreToggleRow,
    )
    from oreui.core.sound import set_sound_hook

    heard = []
    events = []
    set_sound_hook(lambda sid, vol, pit: heard.append(sid))

    @pr.Component
    def InputsBoard():
        slider_v, set_slider_v = pr.use_state(40.0)
        diff_v, set_diff_v = pr.use_state("normal")
        dd_v, set_dd_v = pr.use_state("zh")
        name_v, set_name_v = pr.use_state("我的世界")
        seed_v, set_seed_v = pr.use_state("12345")
        search_v, set_search_v = pr.use_state("红石")
        toggle_on, set_toggle_on = pr.use_state(False)

        def on_slider(v):
            events.append(("slider", v))
            set_slider_v(v)

        def on_step(v):
            events.append(("step", v))
            set_diff_v(v)

        def on_dd(v):
            events.append(("dd", v))
            set_dd_v(v)

        def on_seed_btn():
            events.append(("seed_btn", seed_v))

        def on_search(v):
            events.append(("search", v))
            set_search_v(v)

        def on_search_clear():
            events.append(("search_clear", True))

        def on_toggle(v):
            events.append(("toggle", v))
            set_toggle_on(v)

        return pr.Panel(
            style=pr.Style(width=600, height=400, padding=8, gap=6),
            children=[
                OreSlider(
                    title="主音量",
                    value=slider_v,
                    minValue=0.0,
                    maxValue=100.0,
                    step=10.0,
                    showSteps=True,
                    unit="%",
                    minLabel="静音",
                    maxLabel="最大",
                    onChange=on_slider,
                ),
                OreStepSlider(
                    title="难度等级",
                    options=[
                        {"value": "peaceful", "label": "和平"},
                        {"value": "easy", "label": "简单"},
                        {"value": "normal", "label": "普通"},
                        {"value": "hard", "label": "困难"},
                    ],
                    value=diff_v,
                    onChange=on_step,
                ),
                OreDropdown(
                    title="界面语言",
                    options=[
                        {"value": "zh", "label": "简体中文"},
                        {"value": "en", "label": "English"},
                        {"value": "jp", "label": "日本語", "disabled": True},
                    ],
                    value=dd_v,
                    onChange=on_dd,
                ),
                OreDropdown(
                    options=[("long_%02d" % i, "长选项 %02d" % i) for i in range(12)],
                    value="long_00",
                    defaultOpen=True,
                ),
                OreTextField(
                    label="世界名称",
                    value=name_v,
                    onChange=set_name_v,
                    placeholder="输入名称...",
                    helperText="仅支持常规字符",
                    required=True,
                ),
                OreTextField(
                    label="校验失败示例",
                    value="bad!",
                    errorText="包含非法字符",
                    readOnly=True,
                ),
                OreTextField(
                    label="禁用输入框",
                    value="锁定内容",
                    disabled=True,
                ),
                OreTextFieldWithButton(
                    label="世界种子",
                    value=seed_v,
                    onChange=set_seed_v,
                    buttonLabel="随机生成",
                    onButtonClick=on_seed_btn,
                ),
                OreSearchBar(
                    value=search_v,
                    onChange=on_search,
                    onClear=on_search_clear,
                    placeholder="搜索设置...",
                ),
                OreToggleRow(
                    title="屏幕阅读器",
                    caption="开启界面语音播报。",
                    checked=toggle_on,
                    onChange=on_toggle,
                ),
                OreToggleRow(
                    title="锁定选项",
                    caption="仅房主可修改。",
                    checked=True,
                    disabled=True,
                    locked=True,
                ),
            ],
        )

    try:
        sess.mount(InputsBoard())
        glyph_count = _assert_movable_type_clean(sess, min_glyphs=50)

        # Verify native Slider controls exist & respond to slider dispatch
        sliders = [c for c in sess.all_controls() if c.kind == "slider"]
        assert len(sliders) == 2
        sliders[0].SetSliderValue(7.0)
        sess.host._pyreact_dispatch_slider_change(None)
        sess.flush()
        assert any(ev[0] == "slider" for ev in events), f"Expected slider change event, got {events}"

        # Verify Dropdown open -> option list appears -> select "English" -> closes & updates
        assert len(sess.find_labels("English")) == 0
        long_options = [c for c in sess.find_buttons() if "/dd_opt_" in c.path]
        assert len(long_options) == 12
        assert all(c.size[1] == 24.0 for c in long_options)
        long_scroll_views = [c for c in sess.all_controls() if c.kind == "scroll_view"]
        assert long_scroll_views
        assert any(0.0 < c.size[1] <= 148.0 for c in long_scroll_views)
        trigger = sess.click_button_with_label("简体中文")
        assert len(sess.find_labels("English")) == 1
        assert len(sess.find_labels("日本語")) == 1

        sess.click_button(trigger)
        assert not sess.find_labels("English"), "An open dropdown must still accept a second click"
        sess.click_button(trigger)
        assert len(sess.find_labels("English")) == 1
        sess.click_button_with_label("English")
        assert ("dd", "en") in events
        assert len(sess.find_labels("日本語")) == 0
        assert len(sess.find_labels("English")) == 1

        # Verify OreTextFieldWithButton click
        sess.click_button_with_label("随机生成")
        assert ("seed_btn", "12345") in events

        # Verify OreSearchBar clear Cross button
        assert len(sess.find_labels("红石")) == 1
        clear_btns = [b for b in sess.find_buttons() if b.size == (16.0, 16.0)]
        assert len(clear_btns) == 1
        sess.click_button(clear_btns[0])
        assert ("search", "") in events
        assert ("search_clear", True) in events
        assert len(sess.find_labels("搜索设置...")) == 1

        # Verify OreToggleRow 30x16 switch toggle & silent disabled row (Section 3.7.3: disabled clicks silent)
        sw_btns = [b for b in sess.find_buttons() if b.size == (30.0, 16.0)]
        assert len(sw_btns) == 2
        sess.click_button(sw_btns[0])
        assert ("toggle", True) in events
        heard_before_dis = len(heard)
        sess.click_button(sw_btns[1])
        assert len(heard) == heard_before_dis, "Disabled switch click must remain silent"
        assert any(s.startswith("pyreact_ore.") for s in heard)
        assert sess.assert_all_sprites_exist_in_rp() == []
    finally:
        set_sound_hook(None)
        sess.unmount()

    print(f"  [PASS] test_inputs_components_and_interactions ({glyph_count} glyphs)")


def test_containers_components_and_scrollview_modes():
    sess = OfflineRenderSession(640.0, 420.0)
    pr = sess.pyreact
    from oreui.components.button import OreButton
    from oreui.components.containers import (
        OreAccordion,
        OreCard,
        OreOptionPanel,
        OrePanelWithAction,
        OreScrollView,
        OreSectionHeader,
        OreSurface,
    )
    from oreui.components.selection import OreSwitch
    from oreui.components.typography import OreText
    from oreui.core.input_mode import InputMode, set_input_mode

    events = []

    @pr.Component
    def ContainersBoard():
        acc_open, set_acc_open = pr.use_state(False)
        touch_mode, set_touch_mode = pr.use_state(False)

        def on_acc(v):
            events.append(("acc", v))
            set_acc_open(v)

        def on_action():
            events.append("panel_action")
            set_touch_mode(not touch_mode)

        def on_card():
            events.append("card_click")

        return pr.Panel(
            style=pr.Style(width=600, height=400, padding=8, gap=6),
            children=[
                OreSurface(
                    role="neutral80",
                    bordered=True,
                    beveled=True,
                    style=pr.Style(width="100%", padding=6, gap=4),
                    children=[
                        OreSectionHeader(
                            title="图形与显示",
                            description="调整渲染距离与界面缩放。",
                        ),
                        OreOptionPanel(
                            title="精美图像",
                            description="开启透明树叶与云层细节。",
                            control=OreSwitch(checked=True),
                        ),
                        OreOptionPanel(
                            title="光追选项",
                            description="当前硬件不支持。",
                            disabled=True,
                            showLockIcon=True,
                            control=OreSwitch(checked=False, disabled=True),
                        ),
                        OrePanelWithAction(
                            title="切换滚动条模式",
                            description="在桌面端与触屏端滚动条之间切换。",
                            actionLabel="切换输入模式",
                            onAction=on_action,
                        ),
                        OreCard(
                            title="生存冒险世界",
                            subtitle="1.26.71 · 生存",
                            description="包含自定义数据包与光影。",
                            mediaTextureId="hbui/accessibility",
                            mediaHeight=24.0,
                            footer=[OreButton(label="进入世界", role="primary", size="sm")],
                            onClick=on_card,
                        ),
                        OreAccordion(
                            title="高级实验性功能",
                            count=2,
                            expanded=acc_open,
                            onChange=on_acc,
                            children=[OreText(content="隐藏的实验性选项已展开！")],
                        ),
                        OreScrollView(
                            inputMode=InputMode.touch if touch_mode else InputMode.mouse,
                            showBorder=True,
                            style=pr.Style(width=240, height=60),
                            contentStyle=pr.Style(padding=4, gap=2),
                            children=[
                                OreText(content="滚动内容行 1"),
                                OreText(content="滚动内容行 2"),
                            ],
                        ),
                    ],
                ),
            ],
        )

    set_input_mode(InputMode.mouse)
    sess.mount(ContainersBoard())
    glyph_count = _assert_movable_type_clean(sess, min_glyphs=40)

    # Desktop mode scrollbar uses pre-composited skin/scroll_track & skin/scroll_thumb_default
    sprites_pc = [img.sprite for img in sess.find_images()]
    assert any("scroll_track" in s for s in sprites_pc), "PC OreScrollView missing scroll_track"
    assert any("scroll_thumb" in s for s in sprites_pc), "PC OreScrollView missing scroll_thumb"

    # Accordion collapsed initially -> click to expand -> click to collapse
    assert len(sess.find_labels("隐藏的实验性选项已展开！")) == 0
    sess.click_button_with_label("高级实验性功能")
    assert ("acc", True) in events
    assert len(sess.find_labels("隐藏的实验性选项已展开！")) == 1
    sess.click_button_with_label("高级实验性功能")
    assert ("acc", False) in events
    assert len(sess.find_labels("隐藏的实验性选项已展开！")) == 0

    # Click OrePanelWithAction button -> switches OreScrollView to Touch mode
    sess.click_button_with_label("切换输入模式")
    assert "panel_action" in events
    sprites_touch = [img.sprite for img in sess.find_images()]
    assert not any("scroll_track" in s for s in sprites_touch), "Touch OreScrollView must not render PC track"
    assert sess.assert_all_sprites_exist_in_rp() == []
    sess.unmount()
    print(f"  [PASS] test_containers_components_and_scrollview_modes ({glyph_count} glyphs)")


def test_navigation_components_and_interactions():
    sess = OfflineRenderSession(640.0, 380.0)
    pr = sess.pyreact
    from oreui.components.navigation import (
        OreBreadcrumb,
        OreInputLegend,
        OreNavigationBar,
        OrePagination,
        OreSideMenu,
        OreTabBar,
    )
    from oreui.core.input_mode import InputMode, set_input_mode

    events = []

    @pr.Component
    def NavBoard():
        tab_key, set_tab_key = pr.use_state("worlds")
        side_key, set_side_key = pr.use_state("accessibility")
        page, set_page = pr.use_state(1)

        def on_back():
            events.append("nav_back")

        def on_tab(k):
            events.append(("tab", k))
            set_tab_key(k)

        def on_side(k):
            events.append(("side", k))
            set_side_key(k)

        def on_page(p):
            events.append(("page", p))
            set_page(p)

        def on_crumb(k, idx):
            events.append(("crumb", k, idx))

        return pr.Panel(
            style=pr.Style(width=620, height=360, flexDirection=pr.FlexDirection.column, gap=6),
            children=[
                OreNavigationBar(
                    title="系统设置",
                    onBack=on_back,
                    light=True,
                ),
                OreTabBar(
                    activeKey=tab_key,
                    onChange=on_tab,
                    tabs=[
                        {"key": "worlds", "label": "世界", "icon": "World", "count": 3},
                        {"key": "friends", "label": "好友", "icon": "Friends", "count": 5},
                        {"key": "servers", "label": "服务器", "icon": "Settings"},
                    ],
                ),
                OreBreadcrumb(
                    items=[
                        {"key": "home", "label": "主菜单"},
                        {"key": "settings", "label": "设置"},
                        {"key": "audio", "label": "音频"},
                    ],
                    onNavigate=on_crumb,
                ),
                pr.Panel(
                    style=pr.Style(flex=1, flexDirection=pr.FlexDirection.row, gap=8),
                    children=[
                        OreSideMenu(
                            activeKey=side_key,
                            onSelect=on_side,
                            sections=[
                                {
                                    "title": "常规",
                                    "items": [
                                        {"key": "accessibility", "label": "可访问性", "icon": "accessibility"},
                                        {"key": "audio", "label": "音频", "icon": "audio"},
                                        {"key": "video", "label": "视频", "icon": "video"},
                                    ],
                                },
                                {
                                    "title": "控制",
                                    "items": [
                                        {"key": "controller", "label": "控制器", "icon": "controller"},
                                        {"key": "general", "label": "常规设置", "icon": "Settings"},
                                    ],
                                },
                            ],
                        ),
                        pr.Panel(
                            style=pr.Style(flex=1, gap=8),
                            children=[
                                OrePagination(
                                    currentPage=page,
                                    totalPages=3,
                                    onChange=on_page,
                                ),
                            ],
                        ),
                    ],
                ),
                OreInputLegend(
                    left=[
                        {"button": "A", "label": "选择"},
                        {"button": "B", "label": "返回"},
                        {"button": "Ctrl+B", "label": "朗读器"},
                    ],
                    right=[
                        {"button": "ENTER", "label": "确认"},
                        {"button": "ESCAPE", "label": "关闭"},
                    ],
                ),
            ],
        )

    set_input_mode(InputMode.mouse)
    sess.mount(NavBoard())
    glyph_count = _assert_movable_type_clean(sess, min_glyphs=45)

    # Verify TabBar switch
    sess.click_button_with_label("好友")
    assert ("tab", "friends") in events

    # Verify SideMenu select (SETTINGS_TAB_ICONS + MENUS_ICONS)
    sess.click_button_with_label("视频")
    assert ("side", "video") in events

    # Verify Breadcrumb click
    sess.click_button_with_label("主菜单")
    assert ("crumb", "home", 0) in events

    # Verify Pagination controls (page 1 -> page 2)
    assert len(sess.find_labels("1 / 3")) == 1
    sq_btns = [b for b in sess.find_buttons() if b.size == (20.0, 20.0)]
    # sq_btns includes BackButton (20x20) + pagination prev/next (20x20)
    assert len(sq_btns) >= 3
    sess.click_button(sq_btns[0])
    assert "nav_back" in events
    sess.click_button(sq_btns[-1])
    assert ("page", 2) in events
    assert len(sess.find_labels("2 / 3")) == 1

    # Verify InputLegend glyphs exist in RP
    assert sess.assert_all_sprites_exist_in_rp() == []
    sess.unmount()
    print(f"  [PASS] test_navigation_components_and_interactions ({glyph_count} glyphs)")


def test_overlays_components_and_interactions():
    sess = OfflineRenderSession(640.0, 360.0)
    pr = sess.pyreact
    from oreui.components.button import OreButton
    from oreui.components.overlays import (
        OreConfirmModal,
        OreDrawer,
        OreModal,
        OreToast,
        OreTooltip,
    )
    from oreui.components.typography import OreText

    events = []

    @pr.Component
    def OverlaysBoard():
        confirm_open, set_confirm_open = pr.use_state(True)
        info_open, set_info_open = pr.use_state(False)
        drawer_open, set_drawer_open = pr.use_state(True)
        toast_vis, set_toast_vis = pr.use_state(True)

        def on_confirm():
            events.append("confirm")
            set_confirm_open(False)
            set_info_open(True)

        def on_cancel():
            events.append("cancel")
            set_confirm_open(False)

        def on_info_close():
            events.append("info_close")
            set_info_open(False)

        def on_drawer_close():
            events.append("drawer_close")
            set_drawer_open(False)

        def on_toast_close():
            events.append("toast_close")
            set_toast_vis(False)

        return pr.Panel(
            style=pr.Style(width=640, height=360),
            children=[
                OreTooltip(
                    title="提示标题",
                    text="按 Ctrl+B 切换朗读器。",
                    visible=True,
                ),
                OreToast(
                    title="保存成功",
                    message="世界配置已更新。",
                    role="success",
                    visible=toast_vis,
                    onClose=on_toast_close,
                ),
                OreDrawer(
                    open=drawer_open,
                    anchor="right",
                    title="好友列表",
                    onClose=on_drawer_close,
                    children=[OreText(content="Steve 在线")],
                ),
                OreConfirmModal(
                    open=confirm_open,
                    title="删除世界？",
                    message="此操作不可撤销，确定删除吗？",
                    confirmLabel="确认删除",
                    cancelLabel="保留世界",
                    destructive=True,
                    onConfirm=on_confirm,
                    onCancel=on_cancel,
                ),
                OreModal(
                    open=info_open,
                    title="详情弹窗",
                    scrollable=True,
                    onClose=on_info_close,
                    footer=[OreButton(label="知道了", role="primary", onClick=on_info_close)],
                    children=[OreText(content="已删除完成。")],
                ),
            ],
        )

    sess.mount(OverlaysBoard())
    glyph_count = _assert_movable_type_clean(sess, min_glyphs=35)

    assert len(sess.find_labels("删除世界？")) == 1
    assert len(sess.find_labels("好友列表")) == 1
    assert len(sess.find_labels("保存成功")) == 1
    assert len(sess.find_labels("提示标题")) == 1

    # Click confirm -> closes ConfirmModal, opens OreModal
    sess.click_button_with_label("确认删除")
    assert "confirm" in events
    assert len(sess.find_labels("删除世界？")) == 0
    assert len(sess.find_labels("详情弹窗")) == 1

    # Close OreModal via footer button
    sess.click_button_with_label("知道了")
    assert "info_close" in events
    assert len(sess.find_labels("详情弹窗")) == 0

    # Test Cancel flow on a fresh ConfirmModal
    sess.unmount()

    sess2 = OfflineRenderSession(480.0, 270.0)
    cancel_events = []

    @pr.Component
    def CancelBoard():
        opened, set_opened = pr.use_state(True)

        def do_cancel():
            cancel_events.append("cancelled")
            set_opened(False)

        return pr.Panel(
            style=pr.Style(width=480, height=270),
            children=[
                OreConfirmModal(
                    open=opened,
                    title="重置配置",
                    message="是否恢复默认设置？",
                    confirmLabel="重置",
                    cancelLabel="取消操作",
                    onConfirm=lambda: cancel_events.append("ok"),
                    onCancel=do_cancel,
                ),
                OreTooltip(text="9-slice 提示", useNineSlice=True, visible=True),
            ],
        )

    sess2.mount(CancelBoard())
    assert sess2.assert_all_sprites_exist_in_rp() == []
    sess2.click_button_with_label("取消操作")
    assert "cancelled" in cancel_events
    assert len(sess2.find_labels("重置配置")) == 0
    sess2.unmount()

    print(f"  [PASS] test_overlays_components_and_interactions ({glyph_count} glyphs)")


if __name__ == "__main__":
    test_inputs_components_and_interactions()
    test_containers_components_and_scrollview_modes()
    test_navigation_components_and_interactions()
    test_overlays_components_and_interactions()
    print("=== LAYER A T1-B2 TESTS: ALL PASS ===")
