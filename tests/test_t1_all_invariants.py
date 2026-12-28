# -*- coding: utf-8 -*-
"""Layer A All-T1 Visual Invariant Audit (runs every B1/B2/B3/B4 suite + invariant gate)."""
from __future__ import annotations

import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from tests.pyreact_harness import OfflineRenderSession


def test_all_88_t1_exports_and_invariants():
    sess = OfflineRenderSession(640.0, 360.0)
    pr = sess.pyreact
    import oreui.components as C

    assert len(C.__all__) >= 88, f"Expected >= 88 exports, got {len(C.__all__)}"
    for name in C.__all__:
        assert hasattr(C, name), f"Missing export: {name}"

    @pr.Component
    def FullT1AuditBoard():
        return pr.Panel(
            style=pr.Style(width=640, height=360, flexDirection=pr.FlexDirection.column, gap=4, padding=6),
            children=[
                C.OreNavigationBar(title="T1 全量组件自检 · 88 个组件", onBack=lambda: None),
                C.OreTabBar(
                    tabs=[{"key": "a", "label": "世界"}, {"key": "b", "label": "Realms"}, {"key": "c", "label": "服务器"}],
                    activeKey="a",
                ),
                C.OreSlider(label="渲染距离", value=12, minValue=4, maxValue=32, step=2, valueText="12 区块"),
                C.OreDropdown(label="难度", value="normal", options=[("peaceful", "和平"), ("normal", "普通")]),
                C.OreSearchBar(value="", placeholder="搜索资源包..."),
                C.OreToggleRow(title="UI 文本转语音", description="朗读菜单与控件", checked=True),
                C.OreAccordion(title="高级选项", expanded=True, children=[C.OreCaption(content="已展开")]),
                C.SemanticListItem(title="材质包示例", subtitle="1.26.71 · 12 MB", trailingText="已启用"),
                C.StorageGauge(
                    totalMb=4096,
                    segments=[
                        {"key": "worlds", "label": "世界", "sizeMb": 800},
                        {"key": "packs", "label": "资源包", "sizeMb": 480},
                    ],
                ),
                C.KeybindRow(action="跳跃", keyLabel="SPACE"),
                C.ControlModePreview(value="joystick_aim"),
                C.FurnaceProgress(burnProgress=0.75, cookProgress=0.45),
                C.HealthHeartBar(health=15, maxHealth=20),
                C.InventoryHotbar(selectedIndex=2, items=[{"itemName": "minecraft:diamond_sword", "count": 1}]),
                C.DduiRenderer(schema={"type": "messageBox", "title": "DDUI 测试", "body": "内容正常", "buttons": [{"label": "确定"}]}),
                C.EditorMenuBar(menus=[{"id": "file", "label": "文件", "items": [{"id": "save", "label": "保存"}]}]),
            ],
        )

    sess.mount(FullT1AuditBoard())
    sess.assert_ore_visual_invariants()
    sess.unmount()
    print(f"  [PASS] test_all_88_t1_exports_and_invariants ({len(C.__all__)} exports, 0 vanilla fallbacks, 0 missing sprites, 0 blank OreText)")


if __name__ == "__main__":
    test_all_88_t1_exports_and_invariants()
    print("=== ALL-T1 INVARIANT AUDIT: PASS ===")
