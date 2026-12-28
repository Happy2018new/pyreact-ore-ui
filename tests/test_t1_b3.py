# -*- coding: utf-8 -*-
"""Layer A Unit Tests for T1-B3 Lists/Social & Official Bedrock 1.26.71 Settings Widgets."""
from __future__ import annotations

import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from tests.pyreact_harness import OfflineRenderSession


def _find_button_with_sprite_substring(sess, sprite_substr, expected_size=None):
    """Locate a mounted Button control containing an Image whose sprite matches substring."""
    for img in sess.find_images():
        if sprite_substr not in img.sprite:
            continue
        parts = img.path.strip("/").split("/")
        for depth in range(len(parts) - 1, 0, -1):
            cand = sess.host.controls.get("/" + "/".join(parts[:depth]))
            if cand is not None and cand.kind == "button":
                if expected_size is None or cand.size == expected_size:
                    return cand
                break
    raise AssertionError(f"No button found containing sprite substring {sprite_substr!r}")


def test_lists_social_all_8_components_and_interactions():
    sess = OfflineRenderSession(720.0, 480.0)
    pr = sess.pyreact
    from oreui.components.lists_social import (
        EmptyStateMessage,
        FriendRow,
        HeroMediaCard,
        MarketplaceTile,
        PlayerAvatar,
        ResourcePackRow,
        SemanticListItem,
        WorldCard,
    )
    from oreui.core import set_sound_hook

    events = []
    sounds = []
    set_sound_hook(lambda sid, vol, pit: sounds.append(sid))

    @pr.Component
    def ListsSocialBoard():
        pack_active, set_pack_active = pr.use_state(False)
        selected_row, set_selected_row = pr.use_state(False)

        def on_list_click():
            events.append("list_item")
            set_selected_row(not selected_row)

        def on_world_play():
            events.append("world_play")

        def on_world_edit():
            events.append("world_edit")

        def on_hero_cta():
            events.append("hero_cta")

        def on_empty_cta():
            events.append("empty_cta")

        def on_pack_toggle():
            next_state = not pack_active
            events.append(("pack_toggle", next_state))
            set_pack_active(next_state)

        def on_pack_up():
            events.append("pack_up")

        def on_pack_down():
            events.append("pack_down")

        def on_pack_settings():
            events.append("pack_settings")

        def on_friend_action():
            events.append("friend_join")

        def on_market_click():
            events.append("market_tile")

        return pr.Panel(
            style=pr.Style(width=700, height=460, padding=8, gap=6),
            children=[
                SemanticListItem(
                    title="高级世界选项",
                    subtitle="实验性玩法与自定义生物群系",
                    meta="1.26.71",
                    icon="Settings",
                    tag="推荐",
                    tagRole="primary",
                    badge=3,
                    showChevron=True,
                    selected=selected_row,
                    onClick=on_list_click,
                ),
                pr.Panel(
                    style=pr.Style(flexDirection=pr.FlexDirection.row, gap=6, alignItems=pr.AlignItems.center),
                    children=[
                        PlayerAvatar(textureId="hbui/steve-thumb", size=24, status="online"),
                        PlayerAvatar(fallback="alex", variant="medium", status="in_game"),
                        PlayerAvatar(textureId="hbui/nonexistent_skin", fallback="ari", size=20, status="away"),
                        PlayerAvatar(fallback="steve", size=16, status="offline", grayscaleOffline=True),
                    ],
                ),
                pr.Panel(
                    style=pr.Style(flexDirection=pr.FlexDirection.row, gap=8),
                    children=[
                        WorldCard(
                            title="主世界生存档案",
                            lastPlayed="2026-12-28",
                            sizeText="184.6 MB",
                            gameMode="生存",
                            statusBadge="云存档",
                            isExperimental=True,
                            onClick=on_world_play,
                            onEdit=on_world_edit,
                        ),
                        WorldCard(
                            title="雪山极限挑战",
                            subtitle="极限 · 96.2 MB",
                            gameMode="极限",
                            isHardcore=True,
                            textureId="hbui/world-preview-default-vv",
                            onClick=on_world_play,
                        ),
                        MarketplaceTile(
                            title="奇幻龙裔冒险包",
                            creator="Noxcrew",
                            price=830,
                            salePrice=660,
                            rating=4.9,
                            badge="新品",
                            isMarketplacePass=True,
                            onClick=on_market_click,
                        ),
                    ],
                ),
                HeroMediaCard(
                    title="Realms Plus 10人服务器",
                    description="畅玩 150+ 市场精选内容与全天候多人专属世界。",
                    badge="精选推荐",
                    badgeRole="realms",
                    ctaLabel="立即体验",
                    onCta=on_hero_cta,
                ),
                ResourcePackRow(
                    name="鲜明视觉光影增强包",
                    version="v2.1.0",
                    sizeText="34.2 MB",
                    description="PBR 材质与水体反射",
                    packType="资源包",
                    active=pack_active,
                    onToggle=on_pack_toggle,
                    onMoveUp=on_pack_up,
                    onMoveDown=on_pack_down,
                    onSettings=on_pack_settings,
                ),
                FriendRow(
                    gamertag="AlexCrafter",
                    status="in_game",
                    presenceText="正在游玩 主世界生存档案",
                    fallbackAvatar="alex",
                    subBadge="Xbox",
                    onAction=on_friend_action,
                ),
                EmptyStateMessage(
                    title="暂无服务器收藏",
                    description="添加外部服务器或探索精选多人游戏世界。",
                    ctaLabel="添加服务器",
                    onCta=on_empty_cta,
                ),
            ],
        )

    try:
        sess.mount(ListsSocialBoard())

        # Verify zero missing sprites in resource_pack/
        missing = sess.assert_all_sprites_exist_in_rp()
        assert missing == [], f"Missing sprites in lists_social: {missing}"

        # Verify all text renders via movable-type glyph atlas (never raw Label)
        assert all(lbl.text == "" for lbl in sess.find_labels())
        glyph_imgs = [img for img in sess.find_images() if img.sprite.startswith("textures/pyreact_ore/type/")]
        assert len(glyph_imgs) >= 60

        # Verify baked OreGradient scrim rendered on HeroMediaCard
        grad_imgs = [img for img in sess.find_images() if img.sprite.startswith("textures/pyreact_ore/gradients/")]
        assert len(grad_imgs) >= 1

        # 1. SemanticListItem click
        sess.click_button_with_label("高级世界选项")
        assert "list_item" in events

        # 2. WorldCard main click + separate Edit pencil button click
        sess.click_button_with_label("主世界生存档案")
        assert "world_play" in events
        edit_btn = _find_button_with_sprite_substring(sess, "edit")
        sess.click_button(edit_btn)
        assert "world_edit" in events

        # 3. HeroMediaCard CTA click
        sess.click_button_with_label("立即体验")
        assert "hero_cta" in events

        # 4. EmptyStateMessage CTA click
        sess.click_button_with_label("添加服务器")
        assert "empty_cta" in events

        # 5. ResourcePackRow activate -> reorder up/down + settings -> deactivate
        sess.click_button_with_label("激活")
        assert ("pack_toggle", True) in events
        assert len(sess.find_labels("停用")) >= 1

        up_btn = _find_button_with_sprite_substring(sess, "chevron-up")
        sess.click_button(up_btn)
        assert "pack_up" in events

        down_btn = _find_button_with_sprite_substring(sess, "chevron-down")
        sess.click_button(down_btn)
        assert "pack_down" in events

        cfg_btn = _find_button_with_sprite_substring(sess, "information", expected_size=(20.0, 20.0))
        sess.click_button(cfg_btn)
        assert "pack_settings" in events

        # 6. FriendRow join action click
        sess.click_button_with_label("加入")
        assert "friend_join" in events

        # 7. MarketplaceTile click
        sess.click_button_with_label("奇幻龙裔冒险包")
        assert "market_tile" in events

        # Verify sound hooks fired
        assert len(sounds) >= 8
    finally:
        set_sound_hook(None)
        sess.unmount()

    print("  [PASS] test_lists_social_all_8_components_and_interactions (8/8 components verified)")


def test_settings_widgets_all_8_components_and_interactions():
    sess = OfflineRenderSession(720.0, 540.0)
    pr = sess.pyreact
    from oreui.components.settings_widgets import (
        BuildInfoRow,
        ControlModePreview,
        GammaCalibrationBar,
        GamertagCard,
        KeybindRow,
        LanguageOptionRow,
        SeedPickerRow,
        StorageGauge,
    )

    events = []

    @pr.Component
    def SettingsWidgetsBoard():
        capturing, set_capturing = pr.use_state(False)
        jump_key, set_jump_key = pr.use_state("J")
        touch_mode, set_touch_mode = pr.use_state("crosshair")
        gamma_val, set_gamma_val = pr.use_state(65)
        active_lang, set_active_lang = pr.use_state("zh_CN")

        def on_rebind():
            events.append("keybind_click")
            set_capturing(not capturing)

        def on_reset_key():
            events.append("keybind_reset")
            set_jump_key("Space")
            set_capturing(False)

        def on_mode_change(mode_id):
            events.append(("control_mode", mode_id))
            set_touch_mode(mode_id)

        def on_build_copy(val):
            events.append(("build_copy", val))

        def on_manage():
            events.append("account_manage")

        def on_sign_out():
            events.append("account_sign_out")

        def on_gamma_change(val):
            events.append(("gamma_change", val))
            set_gamma_val(val)

        def on_gamma_reset():
            events.append("gamma_reset")

        def on_seed_copy(val):
            events.append(("seed_copy", val))

        def on_seed_pick():
            events.append("seed_pick")

        def on_lang_select(code):
            events.append(("lang", code))
            set_active_lang(code)

        return pr.Panel(
            style=pr.Style(width=700, height=520, padding=8, gap=6),
            children=[
                KeybindRow(
                    label="跳跃",
                    binding=jump_key,
                    defaultBinding="Space",
                    capturing=capturing,
                    gamepadIcon="hbui/gameplay-action_button_a_11x12_1db48f71",
                    onRebind=on_rebind,
                    onReset=on_reset_key,
                ),
                StorageGauge(
                    segments={
                        "worlds": 485.0,
                        "templates": 121.6,
                        "resourcePacks": 70.5,
                        "behaviorPacks": 16.0,
                        "cache": 85.2,
                    },
                    totalMB=8192.0,
                ),
                ControlModePreview(
                    value=touch_mode,
                    onChange=on_mode_change,
                ),
                BuildInfoRow(
                    label="游戏版本与协议",
                    value="v1.26.71 · Protocol 800",
                    onCopy=on_build_copy,
                ),
                GamertagCard(
                    gamertag="SteveBuilder",
                    statusText="已连接至 Xbox Live · 云存档同步已开启",
                    signedIn=True,
                    gamerscore=2480,
                    onManage=on_manage,
                    onSignOut=on_sign_out,
                ),
                GammaCalibrationBar(
                    value=gamma_val,
                    onChange=on_gamma_change,
                    onReset=on_gamma_reset,
                ),
                SeedPickerRow(
                    seed="169425801",
                    onCopy=on_seed_copy,
                    onPickTemplate=on_seed_pick,
                ),
                LanguageOptionRow(
                    localeCode="zh_CN",
                    nativeName="简体中文 (中国)",
                    englishName="Simplified Chinese",
                    selected=(active_lang == "zh_CN"),
                    onSelect=on_lang_select,
                ),
                LanguageOptionRow(
                    localeCode="en_US",
                    nativeName="English (US)",
                    englishName="United States",
                    selected=(active_lang == "en_US"),
                    onSelect=on_lang_select,
                ),
            ],
        )

    sess.mount(SettingsWidgetsBoard())

    # Verify zero missing sprites in resource_pack/
    missing = sess.assert_all_sprites_exist_in_rp()
    assert missing == [], f"Missing sprites in settings_widgets: {missing}"

    # Verify all displayed text uses movable-type glyph atlas
    assert all(lbl.text == "" for lbl in sess.find_labels())

    # Verify official Bedrock control_mode_* & creeper_gamma assets mounted
    sprites = [img.sprite for img in sess.find_images()]
    assert any("control_mode_crosshair" in s for s in sprites)
    assert any("control_mode_dpad" in s for s in sprites)
    assert any("control_mode_joystick" in s for s in sprites)
    assert sum(1 for s in sprites if "creeper_gamma" in s) == 3

    # 1. KeybindRow rebind click + reset click
    sess.click_button_with_label("J")
    assert "keybind_click" in events
    sess.click_button_with_label("重置")
    assert "keybind_reset" in events
    assert len(sess.find_labels("Space")) >= 1

    # 2. ControlModePreview selection
    sess.click_button_with_label("轻触")
    assert ("control_mode", "touch") in events
    sess.click_button_with_label("摇杆与按钮")
    assert ("control_mode", "joystick") in events

    # 3. BuildInfoRow copy click
    sess.click_button_with_label("复制")
    assert ("build_copy", "v1.26.71 · Protocol 800") in events
    assert len(sess.find_labels("已复制")) >= 1

    # 4. GamertagCard manage & sign-out clicks
    sess.click_button_with_label("管理账户")
    assert "account_manage" in events
    sess.click_button_with_label("注销")
    assert "account_sign_out" in events

    # 5. GammaCalibrationBar reset click (2nd "重置" button on board)
    reset_btns = [
        cand for lbl in sess.find_labels("重置")
        for depth in range(len(lbl.path.strip("/").split("/")) - 1, 0, -1)
        for cand in [sess.host.controls.get("/" + "/".join(lbl.path.strip("/").split("/")[:depth]))]
        if cand is not None and cand.kind == "button"
    ]
    sess.click_button(reset_btns[-1])
    assert "gamma_reset" in events
    assert ("gamma_change", 50) in events
    assert len(sess.find_labels("Gamma 50%")) >= 1

    # 6. SeedPickerRow template button & copy click
    sess.click_button_with_label("模板")
    assert "seed_pick" in events
    copy_btn = _find_button_with_sprite_substring(sess, "copy")
    sess.click_button(copy_btn)
    assert ("seed_copy", "169425801") in events

    # 7. LanguageOptionRow selection
    sess.click_button_with_label("English (US)")
    assert ("lang", "en_US") in events

    sess.unmount()
    print("  [PASS] test_settings_widgets_all_8_components_and_interactions (8/8 components verified)")


if __name__ == "__main__":
    test_lists_social_all_8_components_and_interactions()
    test_settings_widgets_all_8_components_and_interactions()
    print("=== LAYER A T1-B3 TESTS: ALL PASS ===")
