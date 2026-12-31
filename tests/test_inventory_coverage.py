"""Reconcile source IDs and mount each menu control and Checkpoint A case independently."""
from __future__ import annotations

import json
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from tests.pyreact_harness import OfflineRenderSession
from tools.checkpoint_a_cases import checkpoint_cases, EDIT_WORLD, SETTINGS_INGAME, SETTINGS_MAIN


def inventory(filename, key, expected):
    rows = json.loads((ROOT / "docs/inventory" / filename).read_text(encoding="utf-8"))[key]
    by_id = {row["id"]: row for row in rows}
    assert len(rows) == len(by_id) == expected, (filename, len(rows), len(by_id))
    return by_id


def dependency_index():
    elements = inventory("elements_t1.json", "elements", 272)
    screens = inventory("screens_t2.json", "screens", 216)
    names = defaultdict(list)
    reverse = {}
    for eid, element in elements.items():
        names[element["name"]].append(eid)
        reverse[eid] = {"layer": element["layer"], "screens": [], "name": element["name"]}
    forward = {}
    for sid, screen in screens.items():
        entry = Path(screen["entry_html"]).stem
        refs = screen["t1_components_used"]
        assert len(set(refs)) == len(refs), sid
        links = {}
        for ref in refs:
            candidates = [ref] if ref in elements else names[ref]
            if len(candidates) > 1:
                candidates = [eid for eid in candidates if entry in elements[eid]["bundles"]]
            target = candidates[0] if len(candidates) == 1 else None
            links[ref] = target
            if target:
                assert sid not in reverse[target]["screens"], (sid, ref, target)
                reverse[target]["screens"].append(sid)
        forward[sid] = {
            "entry": screen["entry_html"], "route": screen.get("route_pattern"),
            "variants": screen.get("sub_tabs_or_variants"), "direct": links,
        }
    return forward, reverse


def mount_case(case):
    from oreui.core import set_input_mode
    from oreui.templates.settings_screen import SettingsTemplate
    from oreui.templates.worlds_edit import EditWorldTemplate

    scale = case["scale"]
    width, height = case["size"]
    sess = OfflineRenderSession(width / scale, height / scale, scale)
    set_input_mode(case["mode"])
    try:
        template = EditWorldTemplate if case["board"] == "edit_world_adv" else SettingsTemplate
        sess.mount(template(**case["props"]))
        expected = "/ore_cached_page_" + case["tab"].replace("-", "_") + "__"
        pages = [p for p in sess.host.controls if p.split("/")[-1].startswith("ore_cached_page_")]
        assert len(pages) == 1 and expected in pages[0], (case["case"], pages)
        branch = "/scroll_touch/" if case["mode"] == 1 else "/scroll_mouse/"
        assert branch in pages[0] or any(
            path.startswith(pages[0] + "/") and path.endswith(branch + "scroll_view")
            for path in sess.host.controls
        ), pages[0]
        assert sess.host.controls[pages[0]].visible, pages[0]
        sess.assert_ore_visual_invariants()
        return len(sess.host.controls)
    finally:
        sess.unmount()
        set_input_mode(None)


def test_inventory_coverage():
    OfflineRenderSession().unmount()
    from oreui.components.t1_registry import MENUS_T1_REGISTRY
    from oreui.templates.settings_screen import _build_sidebar_sections, _clone_settings_data
    from oreui.templates.worlds_edit import _EDIT_WORLD_TABS

    forward, reverse = dependency_index()
    menus = {eid for eid, item in reverse.items() if item["layer"] == "menus"}
    assert len(menus) == 106 and menus == set(MENUS_T1_REGISTRY)
    for in_game, expected in ((False, SETTINGS_MAIN), (True, SETTINGS_INGAME)):
        assert tuple(_build_sidebar_sections(_clone_settings_data(in_game))[1]) == expected
    assert tuple(t["key"].replace("_", "-") for t in _EDIT_WORLD_TABS) == EDIT_WORLD
    for eid, (component, props) in MENUS_T1_REGISTRY.items():
        sess = OfflineRenderSession(640, 360)
        try:
            sess.mount(component(**props))
            sess.assert_ore_visual_invariants()
            reverse[eid]["component"] = getattr(component, "__name__", type(component).__name__)
            reverse[eid]["mounted"] = True
        finally:
            sess.unmount()

    cases = list(checkpoint_cases())
    assert len(cases) == len({c["case"] for c in cases}) == 246
    failures = {}
    for case in cases:
        try:
            case["control_count"] = mount_case(case)
        except Exception as exc:
            failures[case["case"]] = repr(exc)
    templates = {"edit_world", "oreui_settings"}
    listed = {eid for eid in menus if templates.intersection(reverse[eid]["screens"])}
    unresolved = [(sid, ref) for sid, page in forward.items() for ref, target in page["direct"].items() if not target]
    report = {
        "sources": ["docs/inventory/elements_t1.json", "docs/inventory/screens_t2.json#t1_components_used"],
        "t2_to_t1": forward, "t1_to_t2": reverse, "unresolved": unresolved,
        "sample_direct_menus": sorted(listed), "other_menus": sorted(menus - listed),
        "layer_a_cases": cases, "failures": failures,
    }
    out = ROOT / ".runtime/reaudit/coverage.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    refs = sum(len(page["direct"]) for page in forward.values())
    print(f"Direct references {refs}, unresolved {unresolved}, sample menus {len(listed)}/{len(menus)}")
    print(f"Layer A: mounted {len(menus)} menus, passed {len(cases) - len(failures)}/{len(cases)} cases")
    assert not failures, list(failures.items())[:3]


def test_settings_switch_positions():
    # Physical top-left of the first 30x16 painted switch in the official Harness.
    for width, height, scale, expected in (
        (480, 255, 4, (1756, 412)), (500, 280, 3, (1377, 309)), (630, 360, 2, (1178, 206)),
        (639, 360, 2, (1196, 206)), (640, 360, 2, (1148, 216)), (800, 360, 2, (1332, 216)),
    ):
        sess = OfflineRenderSession(width, height, scale)
        from oreui.templates.settings_screen import SettingsTemplate
        try:
            sess.mount(SettingsTemplate())
            switch = next(btn for btn in sess.find_buttons() if "/switch_" in btn.GetChildByPath("/default").sprite)
            assert tuple(round(p * scale) for p in switch.GetGlobalPosition()) == expected, width
        finally:
            sess.unmount()


def test_settings_page_cache():
    from oreui.core import set_input_mode
    from oreui.templates.settings_screen import SettingsTemplate

    def cached_pages():
        return {
            path.rsplit("/", 1)[1].split("__")[0][len("ore_cached_page_"):]: ctrl
            for path, ctrl in sess.host.controls.items()
            if path.rsplit("/", 1)[1].startswith("ore_cached_page_")
        }

    def page_scroll(page):
        scroll, = [c for c in sess.all_controls()
                   if c.path.startswith(page.path + "/") and c.path.endswith("/scroll_view")]
        return scroll

    for mode in (1, 2):
        sess = OfflineRenderSession(630, 360, 2)
        set_input_mode(mode)
        try:
            sess.mount(SettingsTemplate())
            original = cached_pages()["accessibility"]
            right = page_scroll(original)
            original_scroll = right
            nav, = [b for b in sess.find_buttons() if "/sm_item_0_0__" in b.path]
            assert nav.GetChildByPath("/default/mid_fill").visible
            right.SetScrollViewPos(42)
            switch = next(b for b in sess.find_buttons() if "/switch_off_" in b.GetChildByPath("/default").sprite)
            sess.click_button(switch)
            assert right.GetScrollViewPos() == 42
            for label, key in (("音频", "audio"), ("可访问性", "accessibility"), ("语言", "language"),
                               ("控制器", "controller"), ("视频", "video"), ("键盘和鼠标", "keyboard_and_mouse"),
                               ("轻触", "touch"), ("队伍", "party"), ("存储", "storage")):
                right.SetScrollViewPos(42)
                sess.click_button_with_label(label)
                pages = cached_pages()
                right = page_scroll(pages[key])
                assert right.GetScrollViewPos() == 0
                assert sess.host.controls[nav.path] is nav
                assert nav.GetChildByPath("/default/mid_fill").visible == (key == "accessibility")
                assert page_scroll(pages["accessibility"]) is original_scroll
                assert [k for k, c in pages.items() if c.visible] == [key]
                assert pages["accessibility"] is original
                assert len(pages) <= 8
            assert len(pages) == 8 and "audio" not in pages
            sess.click_button_with_label("可访问性")
            assert switch is sess.host.controls[switch.path]
            assert switch.GetChildByPath("/default").sprite.endswith("switch_on_default")
        finally:
            sess.unmount()
            set_input_mode(None)


def test_binding_rows_and_capture():
    from oreui.templates import settings_screen as screen
    from oreui.core._portal import dispatch_escape_or_back

    sess = OfflineRenderSession(630, 360, 2)
    events = {}
    subscribe = screen.safe_use_event

    def record(name, handler):
        events[name] = handler
        subscribe(name, handler)

    def key(code, down):
        events["OnKeyPressInGame"]({"key": str(code), "isDown": str(down)})
        sess.flush()

    screen.safe_use_event = record
    try:
        sess.mount(screen.SettingsTemplate(initialTab="keyboard-and-mouse"))
        defaults = screen._clone_settings_data(False)["keybindDefaults"]
        for bid, value in defaults.items():
            if bid.startswith("kb-"):
                assert sess.find_labels(value), (bid, value)
        sess.click_button_with_label("Button 1")
        assert not sess.find_labels("Button 1")
        key(71, 0)
        assert not sess.find_labels("G")
        key(71, 1)
        assert sess.find_labels("G")
        sess.click_button_with_label("重置")
        assert sess.find_labels("Button 1")
        sess.click_button_with_label("Button 1")
        dispatch_escape_or_back()
        sess.flush()
        assert sess.find_labels("Button 1")
        sess.click_button_with_label("控制器")
        from oreui.components.settings_widgets import _PAD_BINDINGS
        sprites = {image.sprite for image in sess.find_images()}
        for bid, binding in defaults.items():
            if bid.startswith("gp-"):
                assert "textures/pyreact_ore/hbui/" + _PAD_BINDINGS[binding][0] in sprites, bid
    finally:
        screen.safe_use_event = subscribe
        sess.unmount()


def test_settings_reset_confirmation():
    sess = OfflineRenderSession(480, 255, 4)
    from oreui.templates.settings_screen import SettingsTemplate
    try:
        sess.mount(SettingsTemplate())
        switch = next(b for b in sess.find_buttons() if "/switch_off_" in b.GetChildByPath("/default").sprite)
        sess.click_button(switch)
        for label, after in (("取消", "switch_on_4x_default"), ("确认重置", "switch_off_default")):
            sess.click_button_with_label("重置为默认")
            assert sess.find_labels("此操作会将文本转语音、字幕和视觉辅助选项恢复为默认值。")
            assert switch.GetChildByPath("/default").sprite.endswith("switch_on_4x_default")
            sess.click_button_with_label(label)
            assert not sess.find_labels("重置可访问性设置？")
            assert switch.GetChildByPath("/default").sprite.endswith(after)
    finally:
        sess.unmount()


def test_advanced_controls():
    for width, options in ((562, 1), (563, 5)):
        sess = OfflineRenderSession(width, 360, 2)
        from oreui.templates.worlds_edit import EditWorldTemplate
        try:
            sess.mount(EditWorldTemplate(initialTab="advanced"))
            assert len(sess.find_labels("个区块")) == options
            assert sess.find_labels("所有(100%)")
            assert sess.find_labels("初始地图") and sess.find_labels("奖励箱子")
            assert sess.find_labels("重生半径")[0].GetGlobalPosition()[1] == 558
            if options == 1:
                sess.click_button_with_label("8 个区块")
                dialog, = [c for c in sess.all_controls() if c.path.split("/")[-1].startswith("dd_modal__")]
                assert dialog.GetSize() == (238, 148)
                assert dialog.GetGlobalPosition() == ((width - 238) / 2, (360 - 148) / 2)
                assert len(sess.find_labels("模拟距离")) == 2
                from oreui.core._portal import dispatch_escape_or_back
                assert dispatch_escape_or_back(False) == "dropdown"
                sess.flush()
                assert len(sess.find_labels("模拟距离")) == 1
                sess.click_button_with_label("8 个区块")
            sess.click_button_with_label("12 个区块")
            assert sess.find_labels("192x192")
            slider, = [c for c in sess.all_controls() if c.kind == "slider"]
            slider.SetSliderValue(0.5)
            sess.host._pyreact_dispatch_slider_change(0.5, True)
            sess.flush()
            assert sess.find_labels("半数(50%)")
        finally:
            sess.unmount()


def test_world_delete_confirmation():
    sess = OfflineRenderSession(480, 255, 4)
    from oreui.templates.worlds_edit import EditWorldTemplate
    try:
        sess.mount(EditWorldTemplate(initialTab="general"))
        sess.click_button_with_label("删除世界")
        assert sess.find_labels("将会永远消失")
        sess.click_button_with_label("继续编辑")
        assert not sess.find_labels("将会永远消失") and not sess.find_labels("已删除")
        sess.click_button_with_label("删除世界")
        # The underlying page and the modal have identically labeled buttons.
        modal_label, = [c for c in sess.find_labels("删除世界") if "/content/" in c.path and "/ore_cached_page_" not in c.path]
        button = sess.host.controls[modal_label.path.split("/content/")[0]]
        assert "destructive" in button.GetChildByPath("/default").sprite
        sess.click_button(button)
        assert not sess.find_labels("将会永远消失") and sess.find_labels('"红石机械工坊" 已删除')
    finally:
        sess.unmount()


def test_edit_world_pack_tabs_and_sort():
    sess = OfflineRenderSession(630, 360, 2)
    from oreui.templates.worlds_edit import EditWorldTemplate
    from oreui.core._portal import dispatch_escape_or_back

    def handles():
        return sorted(
            (c for c in sess.find_buttons() if c.touch_move_cb),
            key=lambda c: c.GetGlobalPosition()[1],
        )

    def drag_from_first(x, y):
        first, second = handles()
        args = {"ButtonPath": first.path, "TouchPosX": x, "TouchPosY": y}
        first.touch_down_cb({"ButtonPath": first.path})
        first.touch_move_out_cb(args)
        first.touch_move_cb(dict(args, TouchEvent=4))
        sess.flush()
        assert handles() == [first, second]
        first.touch_cancel_cb(dict(args, TouchEvent=3))
        sess.flush()

    try:
        sess.mount(EditWorldTemplate(initialTab="resource-packs"))
        assert sess.find_labels("活跃") and sess.find_labels("可用")
        assert not sess.find_labels("Ore UI 高清界面包")
        assert not sess.find_labels("已拥有")
        for label in ("可用", "已拥有", "绚丽视觉光影包"):
            sess.click_button_with_label(label)
        assert sess.find_labels("24.8 MB") and sess.find_labels("更多详情")
        sess.click_button_with_label("激活")
        assert not sess.find_labels("绚丽视觉光影包")
        sess.click_button_with_label("活跃")
        assert sess.find_labels("本地") and sess.find_labels("全局")
        first, second = handles()
        assert "drop_rp_vibrant" in first.path and "drop_rp_ore_hd" in second.path
        drag_from_first(100.0, 300.0)
        assert handles() == [first, second]
        x, y = second.GetGlobalPosition()
        drag_from_first(x + 2.0, y + 10.0)
        assert handles() == [second, first]
        sess.click_button_with_label("Ore UI 高清界面包")
        sess.click_button_with_label("技术详细信息")
        assert sess.find_labels("Manifest 清单元数据")
        assert dispatch_escape_or_back(False) == "subroute"
        sess.flush()
        assert not sess.find_labels("Manifest 清单元数据")
        assert handles() == [second, first]
        sess.click_button_with_label("移除")
        assert len(handles()) == 0
    finally:
        sess.unmount()


if __name__ == "__main__":
    test_settings_switch_positions()
    test_settings_page_cache()
    test_binding_rows_and_capture()
    test_settings_reset_confirmation()
    test_advanced_controls()
    test_world_delete_confirmation()
    test_edit_world_pack_tabs_and_sort()
    test_inventory_coverage()
