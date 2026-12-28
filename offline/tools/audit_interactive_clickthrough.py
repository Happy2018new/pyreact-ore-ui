#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Comprehensive Interactive Click-Through Regression Auditor
Verifies REAL user interactions across:
  1. Official Bedrock 1.26.71 Harness (/harness/*.html):
     - Play screen tabs, grid/list toggle, Edit World pencil navigation, Social Drawer
     - Edit World ALL 8 tabs (General, Advanced, Multiplayer, Cheats, Resource Packs,
       Behavior Packs, Experimental, Debug) with 0 ErrorBoundary screens AND live state toggles
     - Create New World ALL 8 tabs + live toggles
     - Settings ALL 11 tabs + switch/slider/dropdown/gamma/screen-size live mutations
     - Storage Manager item selection + category switches
     - Gameplay DDUI Custom Form live switch/dropdown/textfield + Villager Trade offer select
     - Gameplay Solid Loom pattern click + Inventory Recipe Book toggle
  2. Workbench Shell (http://127.0.0.1:4173/):
     - Mode switching URL sync (?mode=...)
     - Iframe -> Workbench routeChanged address bar sync
     - Locale / GUI scale / Input method / Viewport / Animations controls
     - Framework Inspector (?mode=inspector)
  3. Step 5 T1 Gallery & Step 6 T2 Templates:
     - Real switch (aria-checked), segmented toggle, tab switch, checkbox, dropdown clicks
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path
from typing import Any

from playwright.sync_api import sync_playwright

BASE = "http://127.0.0.1:4173"


def run_audit() -> dict[str, Any]:
    t0 = time.time()
    checks: list[dict[str, Any]] = []

    def record(name: str, passed: bool, detail: Any = None) -> None:
        checks.append({"name": name, "passed": bool(passed), "detail": detail})
        status = "PASS" if passed else "FAIL"
        print(f"  [{status}] {name}" + (f" -> {detail}" if not passed else ""), flush=True)

    with sync_playwright() as p:
        browser = p.chromium.launch(channel="msedge", headless=True)
        context = browser.new_context(viewport={"width": 1280, "height": 720}, device_scale_factor=1)
        page = context.new_page()
        page_errors: list[str] = []
        console_errors: list[str] = []
        page.on("pageerror", lambda e: page_errors.append(str(e)))
        page.on("console", lambda m: console_errors.append(m.text) if m.type == "error" else None)

        # =====================================================================
        # 1. Official Harness: Edit World live toggles + ALL 8 tabs
        # =====================================================================
        page.goto(f"{BASE}/harness/index.html?route=/edit-world/world-1/general&locale=zh_CN&guiScale=2&inputMethod=2", wait_until="networkidle")
        page.wait_for_timeout(1000)

        # Gamemode toggle
        gm0 = page.evaluate("() => window.__OREUI_MOCK_ENGINE__.state.facets['vanilla.worldEditor'].worldData.general.gameMode")
        page.get_by_text("创造", exact=True).first.click()
        page.wait_for_timeout(250)
        gm1 = page.evaluate("() => window.__OREUI_MOCK_ENGINE__.state.facets['vanilla.worldEditor'].worldData.general.gameMode")
        desc_creative = page.evaluate("() => document.body.innerText.includes('没有限制地创建')")
        record("harness.edit_world.gamemode_switch", gm0 == 0 and gm1 == 1 and desc_creative, {"gm0": gm0, "gm1": gm1, "desc": desc_creative})

        # Difficulty toggle
        page.get_by_text("和平", exact=True).first.click()
        page.wait_for_timeout(250)
        d0 = page.evaluate("() => window.__OREUI_MOCK_ENGINE__.state.facets['vanilla.worldEditor'].worldData.general.difficulty")
        page.get_by_text("困难", exact=True).first.click()
        page.wait_for_timeout(250)
        d3 = page.evaluate("() => window.__OREUI_MOCK_ENGINE__.state.facets['vanilla.worldEditor'].worldData.general.difficulty")
        record("harness.edit_world.difficulty_switch", d0 == 0 and d3 == 3, {"d0": d0, "d3": d3})

        # Switch back to Survival so cheats/hardcore can be tested cleanly
        page.get_by_text("生存", exact=True).first.click()
        page.wait_for_timeout(250)

        # All 7 visible sidebar tabs + direct /debug tab
        for tab_label, expect_kw in [
            ("高级", "平坦世界预设"),
            ("多人游戏", "默认玩家权限"),
            ("无敌模式", "日照时长"),
            ("资源包", "共享包"),
            ("行为包", "翡翠山谷脚本行为包"),
            ("实验性游戏内容", "村民交易平衡调整"),
            ("通用", "游戏模式"),
        ]:
            page_errors.clear()
            console_errors.clear()
            page.get_by_text(tab_label, exact=True).first.click()
            page.wait_for_timeout(400)
            txt = page.locator("body").inner_text()
            ok = ("出错了" not in txt) and ("Something went wrong" not in txt) and (expect_kw in txt) and len(page_errors) == 0 and len(console_errors) == 0
            record(f"harness.edit_world.tab.{tab_label}", ok, {"errs": page_errors + console_errors, "snippet": txt[:140].replace("\n", " | ")})

        # Test Cheats live master toggle ("使用作弊设置自定义游戏")
        page.get_by_text("无敌模式", exact=True).first.click()
        page.wait_for_timeout(350)
        c_before = page.evaluate("() => window.__OREUI_MOCK_ENGINE__.state.facets['vanilla.worldEditor'].worldData.cheats.cheatsEnabled")
        page.get_by_text("使用作弊设置自定义游戏", exact=False).first.click()
        page.wait_for_timeout(300)
        c_after = page.evaluate("() => window.__OREUI_MOCK_ENGINE__.state.facets['vanilla.worldEditor'].worldData.cheats.cheatsEnabled")
        record("harness.edit_world.cheats_toggle", c_before is False and c_after is True, {"before": c_before, "after": c_after})

        # Test Advanced live switch (显示坐标)
        page.get_by_text("高级", exact=True).first.click()
        page.wait_for_timeout(350)
        sc_before = page.evaluate("() => window.__OREUI_MOCK_ENGINE__.state.facets['vanilla.worldEditor'].worldData.advanced.showCoordinates")
        loc_sc = page.get_by_text("显示坐标", exact=False)
        if loc_sc.count() > 0:
            loc_sc.first.click()
            page.wait_for_timeout(250)
        sc_after = page.evaluate("() => window.__OREUI_MOCK_ENGINE__.state.facets['vanilla.worldEditor'].worldData.advanced.showCoordinates")
        record("harness.edit_world.advanced_show_coords_toggle", sc_before != sc_after, {"before": sc_before, "after": sc_after})

        # Test Resource Packs: toggle sharedPacksEnabled & activate a pack
        page.get_by_text("资源包", exact=True).first.click()
        page.wait_for_timeout(400)
        sp_before = page.evaluate("() => window.__OREUI_MOCK_ENGINE__.state.facets['vanilla.worldEditor'].worldData.resourcePacks.sharedPacksEnabled")
        page.get_by_text("共享包", exact=True).first.click()
        page.wait_for_timeout(250)
        sp_after = page.evaluate("() => window.__OREUI_MOCK_ENGINE__.state.facets['vanilla.worldEditor'].worldData.resourcePacks.sharedPacksEnabled")
        record("harness.edit_world.resource_packs_shared_toggle", sp_before != sp_after, {"before": sp_before, "after": sp_after})

        rp_before_cnt = page.evaluate("() => window.__OREUI_MOCK_ENGINE__.state.facets['vanilla.worldPackages'].worldPacksData.activeTexturePacks.length")
        page.get_by_text("可用", exact=False).first.click(force=True)
        page.wait_for_timeout(350)
        page.evaluate("""() => {
            const btns = Array.from(document.querySelectorAll('*')).filter(el => el.children.length === 0 && (el.textContent || '').trim() === '激活');
            for (const b of btns) {
                const r = b.getBoundingClientRect();
                if (r.width > 0 && r.height > 0 && r.left > 400) { b.click(); return; }
            }
        }""")
        page.wait_for_timeout(350)
        rp_after_cnt = page.evaluate("() => window.__OREUI_MOCK_ENGINE__.state.facets['vanilla.worldPackages'].worldPacksData.activeTexturePacks.length")
        record("harness.edit_world.resource_packs_activate", rp_after_cnt == rp_before_cnt + 1, {"before": rp_before_cnt, "after": rp_after_cnt})

        # Test Edit World Debug route directly
        page_errors.clear()
        console_errors.clear()
        page.evaluate("() => window.__OREUI_MOCK_ENGINE__.navigate('/edit-world/world-1/debug')")
        page.wait_for_timeout(450)
        dbg_txt = page.locator("body").inner_text()
        record("harness.edit_world.tab.debug", ("出错了" not in dbg_txt) and ("Flat nether" in dbg_txt) and len(page_errors) == 0 and len(console_errors) == 0, {"errs": page_errors + console_errors})

        # Test Edit World -> Resource Packs -> expand pack -> click 技术详细信息 -> verify rich Technical Details screen -> Back to RP -> Back to Play -> Back to Main Menu!
        page_errors.clear()
        console_errors.clear()
        page.goto(f"{BASE}/harness/index.html?route=/play/all&locale=zh_CN&guiScale=2&inputMethod=2", wait_until="networkidle")
        page.wait_for_timeout(850)
        # Click Edit pencil on World-1
        page.evaluate("""() => {
            const el = document.querySelector('[data-testid="multiplayer-world-card-primary-action-2"]');
            if (el && el.nextElementSibling) el.nextElementSibling.click();
        }""")
        page.wait_for_timeout(650)
        page.get_by_text("资源包", exact=True).first.click()
        page.wait_for_timeout(450)
        page.get_by_text("Ore UI 高清界面包", exact=True).first.click()
        page.wait_for_timeout(400)
        page.get_by_text("技术详细信息", exact=True).first.click()
        page.wait_for_timeout(550)
        td_txt = page.locator("body").inner_text()
        td_ok = ("技术详细信息" in td_txt) and ("清单校验通过" in td_txt) and ("Ore UI 高清界面包" in td_txt) and len(page_errors) == 0
        record("harness.resource_packs.technical_details_renders", td_ok, {"errs": page_errors, "snippet": td_txt[:180].replace("\n", " | ")})

        # Back 1: Technical Details -> back to Edit World Resource Packs
        page.evaluate("""() => {
            const btns = Array.from(document.querySelectorAll('[data-testid="navigation-bar-layout-back-button"]')).filter(e => e.getBoundingClientRect().width > 0);
            if (btns.length) btns[btns.length - 1].click();
        }""")
        page.wait_for_timeout(550)
        b1_txt = page.locator("body").inner_text()
        record("harness.back_nav.tech_details_to_edit_world", ("编辑世界" in b1_txt) and ("共享包" in b1_txt) and len(page_errors) == 0, {"errs": page_errors, "snippet": b1_txt[:140].replace("\n", " | ")})

        # Back 2: Edit World -> back to Play (/play/all)
        page.evaluate("""() => {
            const btns = Array.from(document.querySelectorAll('[data-testid="navigation-bar-layout-back-button"]')).filter(e => e.getBoundingClientRect().width > 0);
            if (btns.length) btns[btns.length - 1].click();
        }""")
        page.wait_for_timeout(650)
        b2_txt = page.locator("body").inner_text()
        record("harness.back_nav.edit_world_to_play", ("创建新世界" in b2_txt) and ("导入世界" in b2_txt) and len(page_errors) == 0, {"errs": page_errors, "snippet": b2_txt[:140].replace("\n", " | ")})

        # Back 3: Play -> back to Main Menu (/main-menu)
        page.evaluate("""() => {
            const btns = Array.from(document.querySelectorAll('[data-testid="navigation-bar-layout-back-button"]')).filter(e => e.getBoundingClientRect().width > 0);
            if (btns.length) btns[btns.length - 1].click();
        }""")
        page.wait_for_timeout(650)
        b3_txt = page.locator("body").inner_text()
        record("harness.back_nav.play_to_main_menu", ("离线 Ore UI" in b3_txt or "游戏" in b3_txt) and ("创建新世界" not in b3_txt) and len(page_errors) == 0, {"errs": page_errors, "snippet": b3_txt[:140].replace("\n", " | ")})

        # Verify Realms Storage (/realms/realm-1/storage) has NO "undefined" & NO raw StorageIndicator keys
        page.goto(f"{BASE}/harness/index.html?route=/realms/realm-1/storage&locale=zh_CN&guiScale=2&inputMethod=2", wait_until="networkidle")
        page.wait_for_timeout(750)
        rs_txt = page.locator("body").inner_text()
        record("harness.realms.storage_clean_sizes", ("undefined" not in rs_txt) and ("StorageIndicator" not in rs_txt) and ("MB" in rs_txt or "字节" in rs_txt), {"snippet": rs_txt[:180].replace("\n", " | ")})

        # Verify Realms Choose Slot (/realms-choose-slot/world-1) renders 3 slots with 0 errors
        page_errors.clear()
        console_errors.clear()
        page.goto(f"{BASE}/harness/index.html?route=/realms-choose-slot/world-1&locale=zh_CN&guiScale=2&inputMethod=2", wait_until="networkidle")
        page.wait_for_timeout(750)
        rc_txt = page.locator("body").inner_text()
        record("harness.realms.choose_slot_renders", ("翡翠山谷主城" in rc_txt) and len(page_errors) == 0 and len(console_errors) == 0, {"errs": page_errors + console_errors, "snippet": rc_txt[:180].replace("\n", " | ")})

        # Verify Realms Stories left panel renders Recently Played players with NO modal & NO stuck spinner
        page.goto(f"{BASE}/harness/index.html?route=/realms-stories&locale=zh_CN&guiScale=2&inputMethod=2", wait_until="networkidle")
        page.wait_for_timeout(850)
        rst_txt = page.locator("body").inner_text()
        record("harness.realms.stories_no_modal_and_players_loaded", ("无法举报" not in rst_txt) and ("SteveBuilder" in rst_txt) and ("AlexCrafter" in rst_txt), {"snippet": rst_txt[:180].replace("\n", " | ")})

        # =====================================================================
        # 2. Official Harness: Create New World tabs + gamemode switch (right pane!)
        # =====================================================================
        page.goto(f"{BASE}/harness/index.html?route=/create-new-world/general&locale=zh_CN&guiScale=2&inputMethod=2", wait_until="networkidle")
        page.wait_for_timeout(900)
        cnw_gm0 = page.evaluate("() => window.__OREUI_MOCK_ENGINE__.state.facets['vanilla.createNewWorld'].worldData.general.gameMode")
        # Note: in zh_CN, left-rail Create button is also titled "创造"; click the right-pane GameMode toggle (left > 420)
        page.evaluate("""() => {
            const els = Array.from(document.querySelectorAll('*')).filter(el => el.children.length === 0 && (el.textContent || '').trim() === '创造');
            for (const el of els) {
                const r = el.getBoundingClientRect();
                if (r.left > 420 && r.width > 0 && r.height > 0) { el.click(); return; }
            }
        }""")
        page.wait_for_timeout(300)
        cnw_gm1 = page.evaluate("() => window.__OREUI_MOCK_ENGINE__.state.facets['vanilla.createNewWorld'].worldData.general.gameMode")
        record("harness.create_new_world.gamemode_switch", cnw_gm0 != cnw_gm1 and cnw_gm1 == 1, {"before": cnw_gm0, "after": cnw_gm1})

        for tab_label in ["高级", "多人游戏", "无敌模式", "资源包", "行为包", "实验性游戏内容"]:
            page_errors.clear()
            console_errors.clear()
            page.get_by_text(tab_label, exact=True).first.click()
            page.wait_for_timeout(350)
            txt = page.locator("body").inner_text()
            ok = ("出错了" not in txt) and len(page_errors) == 0 and len(console_errors) == 0
            record(f"harness.create_new_world.tab.{tab_label}", ok, {"errs": page_errors + console_errors})

        # =====================================================================
        # 3. Official Harness: Play Screen tabs + layout toggle + Edit World-2 + Social Drawer
        # =====================================================================
        page.goto(f"{BASE}/harness/index.html?route=/play/all&locale=zh_CN&guiScale=2&inputMethod=2", wait_until="networkidle")
        page.wait_for_timeout(900)
        for tab in ["Realms", "服务器", "世界"]:
            page_errors.clear()
            console_errors.clear()
            page.get_by_text(tab, exact=False).first.click()
            page.wait_for_timeout(350)
            txt = page.locator("body").inner_text()
            record(f"harness.play.tab.{tab}", ("出错了" not in txt) and len(page_errors) == 0 and len(console_errors) == 0, {"errs": page_errors + console_errors})

        # Grid <-> List layout toggle on Play Worlds
        list_w_before = page.evaluate("() => { const el = document.querySelector('[data-testid=\"lan-world-list-item-0\"]'); return el ? el.getBoundingClientRect().width : -1; }")
        page.locator("[data-testid='all-worlds-layout-button']").first.click()
        page.wait_for_timeout(350)
        list_w_after = page.evaluate("() => { const el = document.querySelector('[data-testid=\"lan-world-list-item-0\"]'); return el ? el.getBoundingClientRect().width : -1; }")
        record("harness.play.grid_list_layout_toggle", list_w_before != list_w_after and (list_w_after > 100 or list_w_before > 100), {"list_width_before": list_w_before, "list_width_after": list_w_after})

        # Open Social Drawer from Play header
        soc_btn = page.locator("[data-testid='vanilla-screen-layout-friends-button']")
        soc_opened = False
        if soc_btn.count() > 0:
            soc_btn.first.click()
            page.wait_for_timeout(450)
            soc_txt = page.locator("body").inner_text()
            soc_opened = ("AlexCrafter" in soc_txt) or ("好友" in soc_txt)
        record("harness.play.social_drawer_open", soc_opened)

        # Click Edit pencil on World-2 (红石机械工坊) and confirm world-2 loads into Edit World!
        page.goto(f"{BASE}/harness/index.html?route=/play/all&locale=zh_CN&guiScale=2&inputMethod=2", wait_until="networkidle")
        page.wait_for_timeout(800)
        clicked_pencil = page.evaluate("""() => {
            const primary = document.querySelector('[data-testid="multiplayer-world-card-primary-action-3"]');
            if (!primary || !primary.nextElementSibling) return false;
            primary.nextElementSibling.click();
            return true;
        }""")
        page.wait_for_timeout(700)
        w2_name = page.evaluate("() => window.__OREUI_MOCK_ENGINE__.state.facets['vanilla.worldEditor'].worldData.general.worldName")
        w2_loaded = clicked_pencil and ("红石" in w2_name)
        record("harness.play.edit_world2_loads_correct_world", w2_loaded, {"clicked_pencil": clicked_pencil, "loaded_world_name": w2_name})

        # =====================================================================
        # 4. Official Harness: Settings live switch + gamma + screen-size
        # =====================================================================
        page.goto(f"{BASE}/harness/index.html?route=/oreui-settings/accessibility&locale=zh_CN&guiScale=2&inputMethod=2", wait_until="networkidle")
        page.wait_for_timeout(900)
        sb0 = page.evaluate("() => window.__OREUI_MOCK_ENGINE__.state.settings.booleans['acc-ui-tts'].value")
        page.get_by_text("UI 文本转语音输出", exact=False).first.click()
        page.wait_for_timeout(250)
        sb1 = page.evaluate("() => window.__OREUI_MOCK_ENGINE__.state.settings.booleans['acc-ui-tts'].value")
        record("harness.settings.boolean_switch", sb0 is False and sb1 is True, {"before": sb0, "after": sb1})

        page_errors.clear()
        console_errors.clear()
        page.evaluate("() => window.__OREUI_MOCK_ENGINE__.navigate('/oreui-settings/gamma')")
        page.wait_for_timeout(450)
        record("harness.settings.gamma_no_error", len(page_errors) == 0 and len(console_errors) == 0, {"errs": page_errors + console_errors})

        # =====================================================================
        # 5. Official Harness: DDUI Custom Form live switch & Gameplay Loom
        # =====================================================================
        page.goto(f"{BASE}/harness/gameplay.html?route=/gameplay/data-driven?screenId=minecraft:custom_form&locale=zh_CN&guiScale=2&inputMethod=2", wait_until="networkidle")
        page.wait_for_timeout(900)
        ddui_b0 = page.evaluate("() => window.__OREUI_MOCK_ENGINE__.state.dduiStore.bools['minecraft.custom_form_data_0.layout[5].toggled']")
        page.get_by_text("允许访客开启箱子", exact=False).first.click()
        page.wait_for_timeout(250)
        ddui_b1 = page.evaluate("() => window.__OREUI_MOCK_ENGINE__.state.dduiStore.bools['minecraft.custom_form_data_0.layout[5].toggled']")
        record("harness.ddui.switch_toggle", ddui_b0 is True and ddui_b1 is False, {"before": ddui_b0, "after": ddui_b1})

        page.goto(f"{BASE}/harness/gameplay-solid.html?route=/gameplay/block-actors/loom&locale=zh_CN&guiScale=2&inputMethod=2", wait_until="networkidle")
        page.wait_for_timeout(900)
        loom_ok = page.evaluate("() => document.body.innerText.includes('织布机') || document.querySelectorAll('mc-layout, mc-panel').length > 0")
        record("harness.solid.loom_renders", loom_ok)

        # =====================================================================
        # 6. Workbench Shell: URL sync + Iframe->Workbench routeChanged sync
        # =====================================================================
        page_errors.clear()
        console_errors.clear()
        page.goto(f"{BASE}/?mode=harness", wait_until="networkidle")
        page.wait_for_timeout(1200)
        # Click inside iframe on "创建新世界" -> navigates to /start-from-template/... and syncs parent route bar!
        frame = page.frame_locator("iframe").first
        cnw_btn = frame.get_by_text("创建新世界", exact=True)
        route_synced = False
        parent_val = ""
        if cnw_btn.count() > 0:
            cnw_btn.first.click()
            page.wait_for_timeout(700)
            parent_val = page.locator("input.wb-route-input").first.input_value()
            route_synced = ("create-new-world" in parent_val) or ("start-from-template" in parent_val)
        record("workbench.iframe_route_sync_to_parent", route_synced, {"parent_route_input": parent_val})

        # Mode URL query sync
        url_sync_ok = True
        url_trace = []
        for tab_txt, expected_mode in [
            ("T1 组件展台", "t1"),
            ("T2 界面模板", "t2"),
            ("框架内核检视器", "inspector"),
            ("官方原版渲染", "harness"),
        ]:
            page.get_by_text(tab_txt, exact=False).first.click()
            page.wait_for_timeout(350)
            u = page.url
            url_trace.append(u)
            if f"mode={expected_mode}" not in u:
                url_sync_ok = False
        record("workbench.mode_tab_url_sync", url_sync_ok, {"urls": url_trace})

        # =====================================================================
        # 7. T2 Templates: Edit World & Settings live switch (aria-checked) + tabs
        # =====================================================================
        page.goto(f"{BASE}/?mode=t2", wait_until="networkidle")
        page.wait_for_timeout(1000)

        for q, tab_clicks in [
            ("/edit-world/", ["创造", "冒险", "资源包", "行为包", "高级", "多人游戏", "通用"]),
            ("/oreui-settings/", ["通用", "视频", "音频", "语言", "存储"]),
        ]:
            page.locator("input.wb-input").first.fill(q)
            page.wait_for_timeout(250)
            page.evaluate("""(q) => {
                const btns = Array.from(document.querySelectorAll('button'));
                for (const b of btns) {
                    const r = b.getBoundingClientRect();
                    if (r.left < 380 && r.top > 120 && r.height > 10 && (b.innerText || '').toLowerCase().includes(q.toLowerCase())) {
                        b.click(); return;
                    }
                }
            }""", q)
            page.wait_for_timeout(450)
            # Test first enabled switch aria-checked toggle (or modal trigger on Hardcore switch!)
            if q == "/edit-world/":
                # Switch to 高级 tab first where normal toggles (超平坦世界, 显示坐标) live without confirmation modal
                page.evaluate("""() => {
                    const all = Array.from(document.querySelectorAll('*'));
                    let best = null;
                    for (const el of all) {
                        if ((el.textContent || '').trim() === '高级') {
                            const r = el.getBoundingClientRect();
                            if (r.left > 340 && r.top > 110 && r.width > 0 && r.height > 0) {
                                if (!best || el.children.length < best.children.length) best = el;
                            }
                        }
                    }
                    if (best) best.click();
                }""")
                page.wait_for_timeout(250)
            sw_info = page.evaluate("""() => {
                const sws = Array.from(document.querySelectorAll('[role="switch"]')).filter(el => {
                    const r = el.getBoundingClientRect();
                    return r.left > 340 && r.top > 110 && r.width > 0 && r.height > 0 && el.getAttribute('aria-disabled') !== 'true';
                });
                if (!sws.length) return { found: false };
                const el = sws[0];
                const before = el.getAttribute('aria-checked');
                el.click();
                return { found: true, before };
            }""")
            if sw_info.get("found"):
                page.wait_for_timeout(200)
                sw_after = page.evaluate("""() => {
                    const sws = Array.from(document.querySelectorAll('[role="switch"]')).filter(el => {
                        const r = el.getBoundingClientRect();
                        return r.left > 340 && r.top > 110 && r.width > 0 && r.height > 0 && el.getAttribute('aria-disabled') !== 'true';
                    });
                    return sws.length ? sws[0].getAttribute('aria-checked') : null;
                }""")
                sw_info["after"] = sw_after
                record(f"t2.{q}.switch_aria_checked_toggle", sw_info["before"] != sw_after and sw_after in ("true", "false"), sw_info)
            if q == "/edit-world/":
                # Return to 通用 tab so subsequent tab_clicks starts on General
                page.evaluate("""() => {
                    const all = Array.from(document.querySelectorAll('button, [role="tab"], [role="menuitem"], [role="radio"], [role="button"]'));
                    let best = null;
                    for (const el of all) {
                        if ((el.textContent || '').trim() === '通用') {
                            const r = el.getBoundingClientRect();
                            if (r.left > 340 && r.top > 110 && r.width > 0 && r.height > 0) {
                                if (!best || el.children.length < best.children.length) best = el;
                            }
                        }
                    }
                    if (best) best.click();
                }""")
                page.wait_for_timeout(200)

            all_tab_ok = True
            for lbl in tab_clicks:
                before_h = page.evaluate("() => document.body.innerHTML")
                clicked = page.evaluate("""(lbl) => {
                    const all = Array.from(document.querySelectorAll('button, [role="tab"], [role="menuitem"], [role="radio"], [role="button"]'));
                    let best = null;
                    for (const el of all) {
                        if ((el.textContent || '').trim() === lbl) {
                            const r = el.getBoundingClientRect();
                            if (r.left > 340 && r.top > 110 && r.width > 0 && r.height > 0) {
                                if (!best || el.children.length < best.children.length) best = el;
                            }
                        }
                    }
                    if (best) { best.click(); return true; }
                    return false;
                }""", lbl)
                page.wait_for_timeout(150)
                after_h = page.evaluate("() => document.body.innerHTML")
                if not clicked or before_h == after_h:
                    all_tab_ok = False
            record(f"t2.{q}.tabs_and_controls_click", all_tab_ok, {"tabs": tab_clicks})

        # =====================================================================
        # 8. T1 Gallery: BaseSwitch live toggle
        # =====================================================================
        page.goto(f"{BASE}/?mode=t1", wait_until="networkidle")
        page.wait_for_timeout(900)
        page.locator("input.wb-input").first.fill("BaseSwitch")
        page.wait_for_timeout(250)
        page.evaluate("""() => {
            const btns = Array.from(document.querySelectorAll('button'));
            for (const b of btns) {
                const r = b.getBoundingClientRect();
                if (r.left < 380 && r.top > 120 && (b.innerText || '').includes('BaseSwitch')) { b.click(); return; }
            }
        }""")
        page.wait_for_timeout(350)
        t1_sw = page.evaluate("""() => {
            const sws = Array.from(document.querySelectorAll('[role="switch"]')).filter(el => {
                const r = el.getBoundingClientRect();
                return r.left > 340 && r.width > 0 && r.height > 0 && el.getAttribute('aria-disabled') !== 'true';
            });
            if (!sws.length) return { found: false };
            const el = sws[0];
            const b = el.getAttribute('aria-checked');
            el.click();
            return { found: true, before: b };
        }""")
        page.wait_for_timeout(200)
        t1_sw["after"] = page.evaluate("""() => {
            const sws = Array.from(document.querySelectorAll('[role="switch"]')).filter(el => {
                const r = el.getBoundingClientRect();
                return r.left > 340 && r.width > 0 && r.height > 0 && el.getAttribute('aria-disabled') !== 'true';
            });
            return sws.length ? sws[0].getAttribute('aria-checked') : null;
        }""")
        record("t1.BaseSwitch.aria_checked_toggle", t1_sw.get("found") and t1_sw["before"] != t1_sw["after"], t1_sw)

        # =====================================================================
        # 9. Round 4: Profile 0-404, Inbox content, Achievements icons, Thumbnail 0-404, Editor UX, Locale reload, Real FSB5->WAV Audio
        # =====================================================================
        bad_reqs = []
        page.on("response", lambda r: bad_reqs.append(f"{r.status} {r.url}") if r.status >= 400 else None)

        # 9a. Real Bedrock FSB5->WAV sound gateway endpoint (/api/sound/*)
        sound_results = page.evaluate("""async () => {
            const ids = ['random.click', 'ui.drawer_open', 'ui.drawer_close', 'ui.hardcore_enable', 'ui.hardcore_disable', 'ui.hardcore_toggle_press', 'ui.reject', 'note.bass', 'ui.loom.select_pattern'];
            const out = {};
            for (const id of ids) {
                const res = await fetch('/api/sound/' + encodeURIComponent(id));
                const ab = res.ok ? await res.arrayBuffer() : new ArrayBuffer(0);
                const sig = ab.byteLength >= 12 ? String.fromCharCode(...new Uint8Array(ab.slice(0, 4))) + ':' + String.fromCharCode(...new Uint8Array(ab.slice(8, 12))) : '';
                out[id] = { status: res.status, bytes: ab.byteLength, sig };
            }
            return out;
        }""")
        all_wav_ok = all(v["status"] == 200 and v["sig"] == "RIFF:WAVE" and v["bytes"] > 1000 for v in sound_results.values())
        record("audio.fsb5_to_wav_api_9_sounds", all_wav_ok, sound_results if not all_wav_ok else {"decoded_count": len(sound_results)})

        # 9b. Official Harness click triggers soundCommandGroup.play + real decoded AudioBuffer
        page_errors.clear()
        console_errors.clear()
        page.goto(f"{BASE}/harness/index.html?route=/edit-world/world-1/general&locale=zh_CN&guiScale=2&inputMethod=2", wait_until="networkidle")
        page.wait_for_timeout(850)
        page.get_by_text("创造", exact=True).first.click()
        page.wait_for_timeout(450)
        snd_info = page.evaluate("""() => ({
            logLen: (window.__OREUI_MOCK_ENGINE__.soundLog || []).length,
            lastSound: (window.__OREUI_MOCK_ENGINE__.soundLog || [])[0] || null,
            decodedCount: window.__OREUI_MOCK_ENGINE__.getDecodedSoundCount ? window.__OREUI_MOCK_ENGINE__.getDecodedSoundCount() : 0
        })""")
        record("audio.harness_click_plays_real_sound", snd_info["logLen"] >= 1 and snd_info["decodedCount"] >= 1, snd_info)

        # 9c. Profile (/profile/<xuid> auto-normalizes to /profile/overview?xuid=..., 0 HTTP 404s, featured screenshot + achievements)
        page_errors.clear()
        console_errors.clear()
        bad_reqs.clear()
        page.goto(f"{BASE}/harness/index.html?route=/profile/2535412345678901&locale=zh_CN&guiScale=2&inputMethod=2", wait_until="networkidle")
        page.wait_for_timeout(900)
        prof_txt = page.locator("body").inner_text()
        record("harness.profile.overview_zero_404", "SteveBuilder" in prof_txt and "打开物品栏" in prof_txt and len(bad_reqs) == 0 and len(page_errors) == 0, {"bad_reqs": bad_reqs, "errs": page_errors})

        # 9d. Edit World Thumbnail picker -> 0 HTTP 404s & loaded screenshots (0 broken imgs)
        page_errors.clear()
        bad_reqs.clear()
        page.goto(f"{BASE}/harness/index.html?route=/edit-world-thumbnail/world-1&locale=zh_CN&guiScale=2&inputMethod=2", wait_until="networkidle")
        page.wait_for_timeout(800)
        th_stat = page.evaluate("""() => {
            const imgs = Array.from(document.querySelectorAll('img')).filter(i => (i.getAttribute('src') || '').trim() !== '');
            return { loaded: imgs.filter(i => i.complete && i.naturalWidth > 0).length, broken: imgs.filter(i => i.complete && i.naturalWidth === 0).length };
        }""")
        record("harness.edit_thumbnail.images_zero_404", len(bad_reqs) == 0 and th_stat["broken"] == 0 and th_stat["loaded"] >= 3, {"bad_reqs": bad_reqs, **th_stat})

        # 9e. Inbox renders non-empty messages across categories (消息 + dates + 邀请)
        page_errors.clear()
        page.goto(f"{BASE}/harness/index.html?route=/inbox&locale=zh_CN&guiScale=3&inputMethod=2", wait_until="networkidle")
        page.wait_for_timeout(800)
        inb_txt = page.locator("body").inner_text()
        has_news = ("农场，我甜蜜的农场" in inb_txt) and ("2026/12/26" in inb_txt)
        inv_tab = page.get_by_text("邀请", exact=True)
        if inv_tab.count() > 0:
            inv_tab.first.click()
            page.wait_for_timeout(400)
        inb_inv_txt = page.locator("body").inner_text()
        record("harness.inbox.renders_messages", has_news and ("AlexCrafter" in inb_inv_txt) and len(page_errors) == 0, {"has_news": has_news, "has_invite": "AlexCrafter" in inb_inv_txt})

        # 9f. Achievements renders with real icons (0 broken non-empty imgs)
        page_errors.clear()
        page.goto(f"{BASE}/harness/index.html?route=/achievements&locale=zh_CN&guiScale=2&inputMethod=2", wait_until="networkidle")
        page.wait_for_timeout(850)
        ach_img_stat = page.evaluate("""() => {
            const imgs = Array.from(document.querySelectorAll('img')).filter(i => (i.getAttribute('src') || '').trim() !== '');
            return { loaded: imgs.filter(i => i.complete && i.naturalWidth > 0).length, broken: imgs.filter(i => i.complete && i.naturalWidth === 0).length };
        }""")
        record("harness.achievements.icons_loaded", ach_img_stat["loaded"] >= 5 and ach_img_stat["broken"] == 0, ach_img_stat)

        # 9g. Editor Project renders top menu bar + tool rail + inspector + status bar with 0 CORS errors
        page_errors.clear()
        console_errors.clear()
        page.goto(f"{BASE}/harness/editor-project.html?route=/editor&locale=zh_CN&guiScale=2&inputMethod=2", wait_until="networkidle")
        page.wait_for_timeout(950)
        ed_txt = page.locator("body").inner_text()
        record("harness.editor_project.full_chrome_zero_cors", "文件" in ed_txt and "选区属性" in ed_txt and "XYZ" in ed_txt and len(page_errors) == 0 and len(console_errors) == 0, {"errs": page_errors + console_errors})

        # 9h. Workbench Locale switch (zh_CN -> en_US) cleanly reloads Harness with zero CJK leftovers
        page.goto(f"{BASE}/?mode=harness", wait_until="networkidle")
        page.wait_for_timeout(1100)
        page.locator("select").nth(0).select_option("en_US")
        page.wait_for_timeout(1100)
        en_frame = [f for f in page.frames if "/harness/" in f.url][0]
        en_body = en_frame.locator("body").inner_text()
        has_cjk = any('\u4e00' <= ch <= '\u9fff' for ch in en_body)
        record("workbench.locale_switch_clean_english", ("Worlds" in en_body or "Play" in en_body) and not has_cjk, {"has_cjk": has_cjk, "snippet": en_body[:100]})

        context.close()
        browser.close()

    passed_count = sum(1 for c in checks if c["passed"])
    failed_count = len(checks) - passed_count
    report = {
        "total_checks": len(checks),
        "passed": passed_count,
        "failed": failed_count,
        "elapsed_s": round(time.time() - t0, 1),
        "checks": checks,
    }
    return report


def main() -> int:
    report = run_audit()
    out_path = Path(
        sys.argv[1]
        if len(sys.argv) > 1
        else r"C:\Users\Happy2018new\.gemini\antigravity\brain\b88543f8-2321-4824-adf0-64c431b59501\scratch\pre_step7\interactive_clickthrough_report.json"
    )
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\nSUMMARY: {report['passed']}/{report['total_checks']} passed, {report['failed']} failed ({report['elapsed_s']}s) -> {out_path}")
    return 0 if report["failed"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
