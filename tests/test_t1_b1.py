# -*- coding: utf-8 -*-
"""Layer A Unit Tests for movable-type typography + all 26 T1-B1 Core Atomic Components."""
from __future__ import annotations

import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from tests.pyreact_harness import OfflineRenderSession


def test_movable_type_chinese_and_punctuation():
    sess = OfflineRenderSession(427.0, 240.0)
    pr = sess.pyreact
    from oreui.components import OreCaption, OreHeading, OreLabel, OreText
    from oreui.tokens.typography import layout_text

    # Identical width at measurement and paint must retain the final glyph.
    opts = dict(spacing=0.2, gui_scale=4, single_line=True, ellipsis=True)
    full, widths = layout_text("4 个区块", 8, **opts)
    assert layout_text("4 个区块", 8, width=widths[0], **opts) == (full, widths)
    short, short_widths = layout_text("4 个区块", 8, width=widths[0] - 3, **opts)
    assert short[-1][0] != full[-1][0] and short_widths[0] <= widths[0] - 3

    @pr.Component
    def TypographyDemo():
        return pr.Panel(
            style=pr.Style(width=300, height=180, padding=8, gap=4),
            children=[
                OreHeading(content="Ore UI 设置 · 可访问性", level=2),
                OreText(content="《Minecraft》适合所有人，包括你！100% 匹配。", variant="body"),
                OreText(content="确认并保存（Esc）", variant="button", align="center", style=pr.Style(width=120)),
                OreCaption(content="提示：符号【】、；：“”‘’…—→←✓✕均由活字图集渲染。"),
                OreLabel(content="世界名称", required=True),
            ],
        )

    sess.mount(TypographyDemo())
    glyph_imgs = [img for img in sess.find_images() if img.sprite.startswith("textures/pyreact_ore/type/")]
    assert len(glyph_imgs) >= 40, f"Expected >= 40 movable-type glyph sprites, got {len(glyph_imgs)}"
    assert any("cjk" in img.sprite for img in glyph_imgs), "Missing Tier-1/2 CJK atlas glyphs"
    assert any("seven_v2_" in img.sprite for img in glyph_imgs), "Missing body Seven v2 pixel atlas glyphs"
    assert any("ten_000" in img.sprite for img in glyph_imgs), "Missing heading Ten v2 block atlas glyphs"
    assert all(img.uv is not None and img.uv_size is not None for img in glyph_imgs)
    assert sess.assert_all_sprites_exist_in_rp() == []

    # Native system Label text must stay empty so it never double-renders
    assert all(lbl.text == "" for lbl in sess.find_labels())
    assert len(sess.find_labels("Ore UI 设置 · 可访问性")) == 1
    assert len(sess.find_labels("世界名称")) == 1
    sess.unmount()
    print(f"  [PASS] test_movable_type_chinese_and_punctuation ({len(glyph_imgs)} glyphs rendered)")


def test_t1_b1_all_26_components_and_interactions():
    sess = OfflineRenderSession(640.0, 360.0)
    pr = sess.pyreact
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
        OreRadio,
        OreRadioGroup,
        OreSpinner,
        OreSwitch,
        OreTag,
        OreText,
        SquareIconButton,
    )

    events = []

    @pr.Component
    def B1Board():
        sw_on, set_sw = pr.use_state(False)
        hc_on, set_hc = pr.use_state(False)
        cb_on, set_cb = pr.use_state(False)
        radio_val, set_radio = pr.use_state("a")
        clicks, set_clicks = pr.use_state(0)

        def on_btn():
            events.append("btn")
            set_clicks(clicks + 1)

        def on_sw(v):
            events.append(("sw", v))
            set_sw(v)

        def on_hc(v):
            events.append(("hc", v))
            set_hc(v)

        def on_cb(v):
            events.append(("cb", v))
            set_cb(v)

        def on_radio(v):
            events.append(("radio", v))
            set_radio(v)

        return pr.Panel(
            style=pr.Style(width=620, height=340, padding=8, gap=6),
            children=[
                OreHeading(content="T1-B1 原子组件检验板", level=3),
                pr.Panel(
                    style=pr.Style(flexDirection=pr.FlexDirection.row, gap=4, alignItems=pr.AlignItems.center),
                    children=[
                        BackButton(onClick=on_btn),
                        OreButton(label="主按钮 " + str(clicks), role="primary", onClick=on_btn),
                        OreButton(label="次按钮", role="secondary"),
                        OreButton(label="危险操作", role="destructive"),
                        SquareIconButton(icon="Settings", onClick=on_btn),
                        CloseButton(onClick=on_btn),
                        LinkButton(label="了解更多", onClick=on_btn),
                    ],
                ),
                OreSwitch(key="test_sw", checked=sw_on, onChange=on_sw),
                HardcoreSwitch(checked=hc_on, title="极限模式", description="仅有一条生命。", onChange=on_hc),
                OreCheckbox(checked=cb_on, label="记住此选择", onChange=on_cb),
                OreRadioGroup(
                    value=radio_val,
                    options=[{"value": "a", "label": "生存模式"}, {"value": "b", "label": "创造模式"}],
                    onChange=on_radio,
                ),
                OreRadio(checked=True, label="单独单选框"),
                BevelBox(
                    style=pr.Style(flexDirection=pr.FlexDirection.row, padding=4, gap=4, alignItems=pr.AlignItems.center),
                    children=[
                        OreIcon(name="Accessibility"),
                        OreIcon(name="accessibility"),
                        OreImage(textureId="hbui/accessibility", style=pr.Style(width=16, height=16)),
                        OreAnimatedSprite(spriteId="hbui/anim/animation", style=pr.Style(width=16, height=16)),
                        OreSpinner(size=16),
                        OreBadge(content="5"),
                        OreTag(label="实验性", role="primary"),
                    ],
                ),
                NineSlicePanel(
                    textureId="hbui/neutral-elevated-control-panel",
                    style=pr.Style(width=200, height=24, padding=4),
                    children=[OreGradient(gradientId="hero_vignette", style=pr.Style(width=40, height=12))],
                ),
                OreProgressBar(value=0.65, style=pr.Style(width=180)),
                OreBanner(message="您可以随时按 Ctrl+B 切换屏幕阅读器。", role="informative"),
                OreDivider(),
                OreLabel(content="标签", required=True),
                OreCaption(content="底部说明文字"),
                OreText(content="普通正文"),
            ],
        )

    sess.mount(B1Board())
    missing = sess.assert_all_sprites_exist_in_rp()
    assert missing == [], f"Missing sprites in resource_pack: {missing}"

    sess.click_button_with_label("主按钮 0")
    assert "btn" in events
    assert len(sess.find_labels("主按钮 1")) == 1

    sw_btns = [b for b in sess.find_buttons() if b.size == (30.0, 16.0)]
    assert len(sw_btns) == 2
    sess.click_button(sw_btns[0])
    assert ("sw", True) in events

    sess.click_button(sw_btns[1])
    assert ("hc", True) in events

    sess.click_button_with_label("记住此选择")
    assert ("cb", True) in events

    sess.click_button_with_label("创造模式")
    assert ("radio", "b") in events

    sess.unmount()
    print("  [PASS] test_t1_b1_all_26_components_and_interactions (26/26 components verified)")


if __name__ == "__main__":
    test_movable_type_chinese_and_punctuation()
    test_t1_b1_all_26_components_and_interactions()
    print("=== LAYER A T1-B1 + MOVABLE-TYPE TESTS: ALL PASS ===")
