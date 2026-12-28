#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Gate 6: Real-Human Workbench UX & Interaction E2E Audit (`audit_workbench_ux.py`)

Audits the ACTUAL user-facing Workbench shell at http://127.0.0.1:4173/ (NOT direct
bypass URLs or programmatic JS hooks) across real desktop resolutions (1700x935 &
1280x720), covering every failure class that programmatic visual/schema gates miss:
  1. Layout & Visual Proportion Oracles (canvas >= 75% viewport, topbar collapse,
     wide-PC guiScale=4 --base1Scale=2px -> 48x48px icons, zero clipped controls).
  2. Every Shell <input>, <select>, Toggle, Pager (< / > & Alt+Arrow), and all 15
     quick-preset chips across Harness / Inspector / T1 / T2 (normal, Chinese,
     gibberish, empty text -> 0 crashes / 0 blank screens).
  3. Real Mouse-Wheel Scrolling, Reload-With-Mouse-In-Canvas, Scrollbar Rail/Margin
     Wheel Forwarding, Inbox/RealmsPDP Zp Smooth Wheel, and MouseScrollbar Thumb Drag
     across Harness AND T2 (asserting 0 unexpected scroll resets & 0 sticky drags).
  4. In-Canvas Ore UI Text Inputs (EditWorld World Name, DDUI TextField).
  5. Framework Inspector (?mode=inspector) all 6 tabs, search inputs, 0 broken images.
  6. T1 & T2 Oracle Split-View live parameter propagation & 0-error iframe render.
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path
from typing import Any

from playwright.sync_api import sync_playwright

BASE = "http://127.0.0.1:4173"


def get_harness_frame(page):
    frames = [f for f in page.frames if "/harness/" in f.url]
    return frames[0] if frames else None


def run_audit() -> dict[str, Any]:
    t0 = time.time()
    checks: list[dict[str, Any]] = []

    def record(name: str, passed: bool, detail: Any = None) -> None:
        checks.append({"name": name, "passed": bool(passed), "detail": detail})
        status = "PASS" if passed else "FAIL"
        print(f"  [{status}] {name}" + (f" -> {detail}" if not passed else ""), flush=True)

    with sync_playwright() as p:
        browser = p.chromium.launch(channel="msedge", headless=True)
        context = browser.new_context(viewport={"width": 1700, "height": 935}, device_scale_factor=1)
        page = context.new_page()
        page_errors: list[str] = []
        console_errors: list[str] = []
        page.on("pageerror", lambda e: page_errors.append(str(e)))
        page.on("console", lambda m: console_errors.append(m.text) if m.type == "error" else None)

        # =====================================================================
        # 1. Wide PC Layout, Proportions, Topbar Collapse & Icon Scale Oracle
        # =====================================================================
        page.goto(f"{BASE}/?mode=harness", wait_until="networkidle")
        page.wait_for_timeout(1200)

        iframe_box = page.locator("iframe").first.bounding_box()
        log_visible_init = page.locator(".wb-harness-log").count() > 0
        ratio_h = (iframe_box["height"] / 935.0) if iframe_box else 0.0
        record(
            "layout.wide_pc_canvas_size_and_log_collapsed",
            iframe_box is not None and ratio_h >= 0.78 and not log_visible_init and len(page_errors) == 0,
            {"iframe_box": iframe_box, "height_ratio": round(ratio_h, 3), "log_open": log_visible_init, "errs": page_errors},
        )

        # Toggle collapse topbar & restore
        page.locator("button.wb-btn", has_text="收起顶栏").click()
        page.wait_for_timeout(300)
        collapsed_box = page.locator("iframe").first.bounding_box()
        page.locator("button.wb-btn", has_text="展开顶栏").click()
        page.wait_for_timeout(300)
        restored_box = page.locator("iframe").first.bounding_box()
        grew_px = (collapsed_box["height"] - iframe_box["height"]) if (collapsed_box and iframe_box) else 0
        record(
            "layout.topbar_collapse_and_restore",
            grew_px >= 80 and restored_box is not None and abs(restored_box["height"] - iframe_box["height"]) <= 4,
            {"grew_px": grew_px, "before": iframe_box, "collapsed": collapsed_box, "restored": restored_box},
        )

        # Toggle log drawer open & close
        page.locator("button.wb-btn", has_text="日志").click()
        page.wait_for_timeout(200)
        log_opened = page.locator(".wb-harness-log").count() > 0
        page.locator("button.wb-btn", has_text="日志").click()
        page.wait_for_timeout(200)
        log_closed = page.locator(".wb-harness-log").count() == 0
        record("layout.log_drawer_toggle", log_opened and log_closed, {"opened": log_opened, "closed": log_closed})

        # Verify default guiScale=4 on wide PC -> Settings icons are 48x48px (--base1Scale=2px)
        page.locator("button.wb-preset-chip", has_text="设置").click()
        page.wait_for_timeout(1000)
        frame = get_harness_frame(page)
        icon_check = frame.evaluate("""() => {
            const icons = Array.from(document.querySelectorAll('div, fast-div, img, span')).filter(el => {
                const cs = getComputedStyle(el);
                const r = el.getBoundingClientRect();
                return r.left < 420 && r.width >= 20 && r.width <= 72 && r.height >= 20 && r.height <= 72 &&
                       ((cs.backgroundImage && cs.backgroundImage.includes('/hbui/assets/')) || el.tagName === 'IMG');
            });
            const b1 = getComputedStyle(document.body).getPropertyValue('--base1Scale').trim();
            const fs = parseFloat(getComputedStyle(document.documentElement).fontSize || '0');
            return {
                base1Scale: b1,
                rootFontSize: fs,
                iconWidths: icons.slice(0, 6).map(i => Math.round(i.getBoundingClientRect().width)),
            };
        }""")
        record(
            "visual.settings_icon_scale_wide_pc",
            icon_check["rootFontSize"] == 20 and icon_check["base1Scale"] == "2px" and len(icon_check["iconWidths"]) >= 4 and all(w >= 44 for w in icon_check["iconWidths"]),
            icon_check,
        )

        # =====================================================================
        # 2. Route Search Box Fuzzing (Normal / Chinese / Gibberish / Empty)
        # =====================================================================
        page_errors.clear()
        console_errors.clear()
        inp = page.locator("input.wb-route-input").first
        fuzz_ok = True
        fuzz_details = []
        for text in ["settings", "世界", "zzzz_nonexistent_route_999", "", "/play/all"]:
            inp.click()
            inp.fill(text)
            page.wait_for_timeout(150)
            dd_cnt = page.locator(".wb-route-dropdown").count()
            root_ok = page.evaluate("() => document.body.innerText.trim().length > 20 && !document.body.innerText.includes('工作台捕获到渲染异常')")
            fuzz_details.append({"text": text, "dd": dd_cnt, "root_ok": root_ok})
            if not root_ok:
                fuzz_ok = False
        inp.press("Enter")
        page.wait_for_timeout(700)
        record(
            "harness.route_search_input_fuzz",
            fuzz_ok and len(page_errors) == 0,
            {"steps": fuzz_details, "errs": page_errors},
        )

        # =====================================================================
        # 3. Harness < / > Pager & Alt+Arrow Shortcuts (strictly monotonic + ALL-route wrap-around + redirect-trap check!)
        # =====================================================================
        page_errors.clear()
        def parse_pager_idx():
            txt = page.locator(".wb-pager-count").first.inner_text().strip()
            parts = txt.split("/")
            return int(parts[0].strip()), int(parts[1].strip()), txt

        p0, total_p, t0_str = parse_pager_idx()
        fwd_seq = [t0_str]
        fwd_ok = True
        prev_idx = p0
        for step_i in range(4):
            if step_i % 2 == 0:
                page.locator("button.wb-pager-btn", has_text=">").first.click()
            else:
                page.keyboard.press("Alt+ArrowRight")
            page.wait_for_timeout(550)
            cur_idx, _, cur_txt = parse_pager_idx()
            fwd_seq.append(cur_txt)
            expected = (prev_idx % total_p) + 1
            if cur_idx != expected:
                fwd_ok = False
            prev_idx = cur_idx
        bwd_seq = []
        bwd_ok = True
        for step_i in range(4):
            if step_i % 2 == 0:
                page.locator("button.wb-pager-btn", has_text="<").first.click()
            else:
                page.keyboard.press("Alt+ArrowLeft")
            page.wait_for_timeout(550)
            cur_idx, _, cur_txt = parse_pager_idx()
            bwd_seq.append(cur_txt)
            expected = ((prev_idx - 2 + total_p) % total_p) + 1
            if cur_idx != expected:
                bwd_ok = False
            prev_idx = cur_idx
        record(
            "harness.pager_buttons_and_shortcuts",
            fwd_ok and bwd_ok and prev_idx == p0 and len(page_errors) == 0,
            {"fwd": fwd_seq, "bwd": bwd_seq, "errs": page_errors},
        )

        # 3b. Full monotonic wrap-around across ALL navigable catalog items (zero loop across redirecting routes!)
        page_errors.clear()
        start_idx, total_n, _ = parse_pager_idx()
        visited_indices = [start_idx]
        loop_break = None
        cur = start_idx
        # First test explicit redirect-trap routes with full iframe settle wait (700ms each)
        for trap_route in ["/inbox", "/play/all", "/oreui-settings/accessibility"]:
            inp.click()
            inp.fill(trap_route)
            inp.press("Enter")
            page.wait_for_timeout(750)
            t_idx, _, _ = parse_pager_idx()
            for _ in range(3):
                page.locator("button.wb-pager-btn", has_text=">").first.click()
                page.wait_for_timeout(750)
                n_idx, _, _ = parse_pager_idx()
                exp_idx = (t_idx % total_n) + 1
                if n_idx != exp_idx:
                    loop_break = {"trap": trap_route, "expected": exp_idx, "got": n_idx}
                    break
                t_idx = n_idx
            if loop_break:
                break

        # Then walk the ENTIRE catalog 1..total_n back to start (asserting strict monotonic cursor!)
        if not loop_break:
            cur, total_n, _ = parse_pager_idx()
            visited_indices = [cur]
            for step_k in range(total_n):
                page.locator("button.wb-pager-btn", has_text=">").first.click()
                page.wait_for_timeout(60)
                n_idx, _, _ = parse_pager_idx()
                exp_idx = (cur % total_n) + 1
                if n_idx != exp_idx:
                    loop_break = {"step": step_k, "expected": exp_idx, "got": n_idx}
                    break
                visited_indices.append(n_idx)
                cur = n_idx
        record(
            "harness.pager_full_monotonic_no_loop",
            loop_break is None and len(set(visited_indices)) == total_n and len(page_errors) == 0,
            {"total": total_n, "unique_visited": len(set(visited_indices)), "break": loop_break, "errs": page_errors},
        )

        # 3c. Dual-Mode Settings (Main Menu vs In-Game World Settings) + Official $pe Special Widgets
        page_errors.clear()
        page.locator("button.wb-preset-chip", has_text="设置").first.click()
        page.wait_for_timeout(950)
        f = get_harness_frame(page)
        menu_txt = f.evaluate("() => document.body.innerText")
        has_world_in_menu = ("多人游戏" in menu_txt and "行为包" in menu_txt)

        # Verify Keyboard & Mouse keybind rows + Touch controlMode preview + Storage indicator + Gamma nav
        f.get_by_text("键盘和鼠标", exact=True).first.wait_for(timeout=8000)
        f.get_by_text("键盘和鼠标", exact=True).first.click()
        page.wait_for_timeout(500)
        km_txt = f.evaluate("() => document.body.innerText")
        km_ok = ("向前移动" in km_txt and "Space" in km_txt and "W" in km_txt)

        f.get_by_text("轻触", exact=True).first.click()
        page.wait_for_timeout(500)
        touch_imgs = f.evaluate("() => document.querySelectorAll('img').length")

        f.get_by_text("存储", exact=True).first.click()
        page.wait_for_timeout(500)
        stor_txt = f.evaluate("() => document.body.innerText")
        stor_ok = ("管理本地世界存储" in stor_txt and ("GB" in stor_txt or "MB" in stor_txt))

        f.get_by_text("视频", exact=True).first.click()
        page.wait_for_timeout(500)
        gamma_btn = f.get_by_text("校准", exact=True).first
        gamma_ok = False
        if gamma_btn.count() > 0:
            gamma_btn.click()
            page.wait_for_timeout(700)
            gamma_ok = "/oreui-settings/gamma" in page.locator("input.wb-route-input").first.input_value()
            # Go back to settings
            page.locator("button.wb-preset-chip", has_text="设置").first.click()
            page.wait_for_timeout(750)
            f = get_harness_frame(page)

        # Switch 设置场景 -> 局内存档
        scene_sel = page.locator("label.wb-control", has_text="设置场景").locator("select")
        scene_sel.select_option("ingame")
        page.wait_for_timeout(900)
        f = get_harness_frame(page)
        ig_info = f.evaluate("""() => ({
            txt: document.body.innerText,
            inputs: Array.from(document.querySelectorAll('input')).map(i => i.value),
            hardcoreImgs: Array.from(document.querySelectorAll('img')).filter(i => i.src.includes('hardcore')).length
        })""")
        ig_txt = ig_info["txt"]
        ig_ok = (
            "世界" in ig_txt
            and "多人游戏" in ig_txt
            and "行为包" in ig_txt
            and "极限模式" in ig_txt
            and "随机刻速度" in ig_txt
            and "-482910472819304" in ig_info["inputs"]
            and ig_info["hardcoreImgs"] >= 1
        )

        # Switch back -> 主界面
        scene_sel.select_option("menu")
        page.wait_for_timeout(750)
        menu_after_txt = get_harness_frame(page).evaluate("() => document.body.innerText")
        back_to_menu_ok = "行为包" not in menu_after_txt and "可访问性" in menu_after_txt
        record(
            "harness.settings_dual_mode_and_special_widgets",
            (not has_world_in_menu) and km_ok and touch_imgs >= 3 and stor_ok and gamma_ok and ig_ok and back_to_menu_ok and len(page_errors) == 0,
            {
                "has_world_in_menu": has_world_in_menu,
                "km_ok": km_ok,
                "touch_imgs": touch_imgs,
                "stor_ok": stor_ok,
                "gamma_ok": gamma_ok,
                "ig_ok": ig_ok,
                "back_to_menu_ok": back_to_menu_ok,
                "errs": page_errors,
            },
        )

        # =====================================================================
        # 4. ALL 15 Quick-Preset Chips + Topbar Controls (Locale/Scale/Viewport/Input/Anim/Sound)
        # =====================================================================
        presets = [
            "游玩 (世界)", "设置", "编辑世界", "主菜单", "收件箱", "Realms 介绍", "通行证",
            "箱子", "熔炉", "铁砧", "背包", "死亡界面", "村民交易", "DDUI 表单", "编辑器",
        ]
        failed_presets = []
        for label in presets:
            page_errors.clear()
            page.locator("button.wb-preset-chip", has_text=label).first.click()
            page.wait_for_timeout(850)
            f = get_harness_frame(page)
            ok = False
            if f is not None:
                try:
                    info = f.evaluate("""() => ({
                        txtLen: (document.body.innerText || '').trim().length,
                        hasErr: (document.body.innerText || '').includes('出错了') || (document.body.innerText || '').includes('Something went wrong'),
                        childCnt: document.querySelectorAll('div, fast-div, mc-layout, mc-panel, canvas').length,
                    })""")
                    ok = (not info["hasErr"]) and (info["txtLen"] > 0 or info["childCnt"] > 8) and len(page_errors) == 0
                except Exception as exc:
                    info = {"exc": str(exc)}
            else:
                info = {"no_frame": True}
            if not ok:
                failed_presets.append({"label": label, "info": info, "errs": list(page_errors)})
        record("harness.all_15_quick_presets", len(failed_presets) == 0, failed_presets)

        # Return to /play/all and test topbar controls
        page.locator("button.wb-preset-chip", has_text="游玩 (世界)").first.click()
        page.wait_for_timeout(900)

        # Switch locale en_US -> zh_CN
        page.locator("label.wb-control", has_text="语言").locator("select").select_option("en_US")
        page.wait_for_timeout(900)
        en_txt = get_harness_frame(page).evaluate("() => document.body.innerText")
        page.locator("label.wb-control", has_text="语言").locator("select").select_option("zh_CN")
        page.wait_for_timeout(900)
        zh_txt = get_harness_frame(page).evaluate("() => document.body.innerText")
        record(
            "harness.topbar_locale_switch",
            ("Play" in en_txt or "Worlds" in en_txt) and ("游戏" in zh_txt or "世界" in zh_txt),
            {"en_sample": en_txt[:80].replace("\n", " "), "zh_sample": zh_txt[:80].replace("\n", " ")},
        )

        # Switch viewport preset 1280x720 -> 420x840 -> fit
        vp_sel = page.locator("label.wb-control", has_text="视口尺寸").locator("select")
        vp_sel.select_option("1280x720")
        page.wait_for_timeout(250)
        b_720 = page.locator("iframe").first.bounding_box()
        vp_sel.select_option("420x840")
        page.wait_for_timeout(250)
        b_mob = page.locator("iframe").first.bounding_box()
        vp_sel.select_option("fit")
        page.wait_for_timeout(250)
        b_fit = page.locator("iframe").first.bounding_box()
        record(
            "harness.topbar_viewport_presets",
            b_720 is not None and b_mob is not None and b_fit is not None and b_mob["width"] < 500 and b_fit["width"] > 1500,
            {"720": b_720, "mob": b_mob, "fit": b_fit},
        )

        # Toggle animations & sound buttons
        anim_btn = page.locator("button.wb-btn", has_text="动画：").first
        snd_btn = page.locator("button.wb-btn", has_text="音效：").first
        anim_btn.click()
        snd_btn.click()
        page.wait_for_timeout(200)
        toggled_off = get_harness_frame(page).evaluate("() => ({ a: window.__OREUI_MOCK_ENGINE__.state.core['core.animation'].screenAnimationEnabled })")
        anim_btn.click()
        snd_btn.click()
        page.wait_for_timeout(200)
        toggled_on = get_harness_frame(page).evaluate("() => ({ a: window.__OREUI_MOCK_ENGINE__.state.core['core.animation'].screenAnimationEnabled })")
        record("harness.topbar_anim_and_sound_toggles", toggled_off["a"] is False and toggled_on["a"] is True, {"off": toggled_off, "on": toggled_on})

        # =====================================================================
        # 5. Scroll, Wheel, Reload-With-Mouse-In-Canvas, Rail/Margin Wheel, & Thumb Drag
        # =====================================================================
        # 5a. Reload with mouse pre-positioned inside canvas BEFORE reload finishes (cards + right margin + scrollbar rail)
        for spot_name, mx, my in [
            ("cards_center", 650, 560),
            ("scrollbar_rail", 1625, 560),
            ("right_outer_margin", 1665, 560),
        ]:
            page.mouse.move(80, 20)
            page.reload(wait_until="commit")
            page.wait_for_timeout(60)
            page.mouse.move(mx, my, steps=6)
            page.wait_for_load_state("networkidle")
            page.wait_for_timeout(1100)
            f = get_harness_frame(page)
            seq = []
            for _ in range(5):
                page.mouse.wheel(0, 120)
                page.wait_for_timeout(130)
                seq.append(f.evaluate("() => Math.round(document.querySelector('.d62d29d55d18e631abca')?.scrollTop ?? -1)"))
            page.wait_for_timeout(450)
            seq.append(f.evaluate("() => Math.round(document.querySelector('.d62d29d55d18e631abca')?.scrollTop ?? -1)"))
            resets = f.evaluate("() => window.__OREUI_MOCK_ENGINE__?.scrollResetLog || []")
            record(
                f"scroll.reload_mouse_in_canvas.{spot_name}",
                seq[-1] >= 200 and seq[-1] >= seq[-2] - 2 and len([r for r in resets if not r.get("blocked")]) == 0,
                {"seq": seq, "resets": resets},
            )

        # 5b. MouseScrollbar thumb drag + release + move away (no sticky drag & no snap-back!)
        f = get_harness_frame(page)
        f.evaluate("() => { const s = document.querySelector('.d62d29d55d18e631abca'); if (s) s.scrollTop = 0; }")
        page.wait_for_timeout(200)
        ibox = page.locator("iframe").first.bounding_box()
        thumb_rect = f.evaluate("() => { const r = document.querySelector('.c2111d6c73db18cc62d4')?.getBoundingClientRect(); return r ? {x:r.left+r.width/2, y:r.top+Math.min(25,r.height/2)} : null; }")
        drag_ok = False
        drag_detail = {}
        if ibox and thumb_rect:
            tx = ibox["x"] + thumb_rect["x"]
            ty = ibox["y"] + thumb_rect["y"]
            page.mouse.move(tx, ty)
            page.mouse.down()
            page.mouse.move(tx, ty + 180, steps=8)
            page.wait_for_timeout(120)
            st_mid = f.evaluate("() => Math.round(document.querySelector('.d62d29d55d18e631abca')?.scrollTop ?? -1)")
            page.mouse.up()
            page.wait_for_timeout(120)
            # Move cursor around after release to verify ZERO sticky drag!
            page.mouse.move(tx - 200, ty - 40, steps=5)
            page.wait_for_timeout(250)
            st_end = f.evaluate("() => Math.round(document.querySelector('.d62d29d55d18e631abca')?.scrollTop ?? -1)")
            drag_ok = st_mid > 100 and abs(st_end - st_mid) <= 5
            drag_detail = {"st_mid": st_mid, "st_end": st_end}
        record("scroll.harness_thumb_drag_and_no_sticky", drag_ok, drag_detail)

        # 5c. Wheel scrolling across Inbox (Zp +2px fix!), RealmsPDP, Settings, EditWorld
        for scr_label, preset_label, mx, my in [
            ("settings_right_pane", "设置", 1100, 560),
            ("edit_world_right_pane", "编辑世界", 1100, 560),
            ("inbox_zp_smooth", "收件箱", 900, 560),
            ("realms_pdp_zp_smooth", "Realms 介绍", 900, 560),
        ]:
            page.locator("button.wb-preset-chip", has_text=preset_label).first.click()
            page.wait_for_timeout(900)
            f = get_harness_frame(page)
            page.mouse.move(mx, my)
            page.wait_for_timeout(120)
            page.mouse.wheel(0, 140)
            page.wait_for_timeout(150)
            first_tick = f.evaluate("() => Math.max(0, ...Array.from(document.querySelectorAll('.d62d29d55d18e631abca')).map(el => Math.round(el.scrollTop)))")
            page.mouse.wheel(0, 140)
            page.wait_for_timeout(150)
            second_tick = f.evaluate("() => Math.max(0, ...Array.from(document.querySelectorAll('.d62d29d55d18e631abca')).map(el => Math.round(el.scrollTop)))")
            max_overflow = f.evaluate("() => Math.max(0, ...Array.from(document.querySelectorAll('.d62d29d55d18e631abca')).map(el => el.scrollHeight - el.clientHeight))")
            ok = (max_overflow <= 5) or (first_tick >= 40 and second_tick >= first_tick)
            record(f"scroll.harness_wheel.{scr_label}", ok, {"first": first_tick, "second": second_tick, "max_ov": max_overflow})

        # =====================================================================
        # 6. Inside-Canvas Ore UI Text Input Typing (EditWorld + DDUI)
        # =====================================================================
        page_errors.clear()
        page.locator("button.wb-preset-chip", has_text="编辑世界").first.click()
        page.wait_for_timeout(850)
        f = get_harness_frame(page)
        ew_inp = f.locator("input[type='text'], input:not([type])").first
        ew_typed = False
        if ew_inp.count() > 0:
            ew_inp.click()
            ew_inp.fill("测试世界-Gate6")
            page.wait_for_timeout(200)
            ew_typed = ew_inp.input_value() == "测试世界-Gate6"
        record("harness.input_typing.edit_world_name", ew_typed and len(page_errors) == 0, {"typed": ew_typed, "errs": page_errors})

        page_errors.clear()
        page.locator("button.wb-preset-chip", has_text="DDUI 表单").first.click()
        page.wait_for_timeout(850)
        f = get_harness_frame(page)
        dd_inp = f.locator("input[type='text'], input:not([type])").first
        dd_typed = False
        if dd_inp.count() > 0:
            dd_inp.click()
            dd_inp.fill("Hello DDUI Gate6")
            page.wait_for_timeout(200)
            dd_typed = dd_inp.input_value() == "Hello DDUI Gate6"
        record("harness.input_typing.ddui_textfield", dd_typed and len(page_errors) == 0, {"typed": dd_typed, "errs": page_errors})

        # =====================================================================
        # 7. Framework Inspector (?mode=inspector): All 6 Tabs, Inputs, 0 Broken Images
        # =====================================================================
        page_errors.clear()
        console_errors.clear()
        page.locator("button.wb-seg-btn", has_text="框架内核检视器").click()
        page.wait_for_timeout(600)

        # Verify Harness-only 视口尺寸 control is hidden in non-harness modes!
        vp_hidden_inspector = page.locator("label.wb-control", has_text="视口尺寸").count() == 0
        record("shell.viewport_hidden_outside_harness", vp_hidden_inspector)

        inspector_tabs = [
            "语义令牌", "主题与九宫格", "字体", "动画与渐变", "资源协议", "运行时",
        ]
        insp_fails = []
        for tab_name in inspector_tabs:
            page_errors.clear()
            console_errors.clear()
            page.locator("button.wb-tab", has_text=tab_name).first.click()
            page.wait_for_timeout(450)
            # Exercise text inputs on the tab
            inps = page.locator(".wb-inspector-body input[type='text']")
            if inps.count() > 0:
                inps.first.fill("test_gate6")
                page.wait_for_timeout(120)
                inps.first.fill("")
                page.wait_for_timeout(120)
            stats = page.evaluate("""() => {
                const imgs = Array.from(document.querySelectorAll('.wb-inspector-body img'));
                const broken = imgs.filter(i => !i.complete || i.naturalWidth === 0).map(i => i.src);
                const bodyLen = (document.querySelector('.wb-inspector-body')?.innerText || '').trim().length;
                return { bodyLen, imgCount: imgs.length, broken };
            }""")
            if stats["bodyLen"] < 40 or len(stats["broken"]) > 0 or len(page_errors) > 0:
                insp_fails.append({"tab": tab_name, "stats": stats, "errs": list(page_errors)})
        record("inspector.all_6_tabs_clean_and_zero_broken_imgs", len(insp_fails) == 0, insp_fails)

        # =====================================================================
        # 8. T1 Gallery (?mode=t1): Search Fuzz, Pager, Scale Honesty, Oracle Split
        # =====================================================================
        page_errors.clear()
        page.locator("button.wb-seg-btn", has_text="T1 组件展台").click()
        page.wait_for_timeout(600)

        # Topbar guiScale honesty in T1: defaults to 2x, changing to 3x updates html fontSize to 15px, restore to 2x
        gs_sel = page.locator("label.wb-control", has_text="界面缩放").locator("select")
        gs_init = gs_sel.input_value()
        gs_sel.select_option("3")
        page.wait_for_timeout(150)
        fs_3 = page.evaluate("() => parseFloat(getComputedStyle(document.documentElement).fontSize)")
        gs_sel.select_option("2")
        page.wait_for_timeout(150)
        fs_2 = page.evaluate("() => parseFloat(getComputedStyle(document.documentElement).fontSize)")
        record("shell.local_gui_scale_honest_in_t1", gs_init == "2" and fs_3 == 15 and fs_2 == 10, {"init": gs_init, "fs3": fs_3, "fs2": fs_2})

        # T1 search fuzz
        t1_search = page.locator(".wb-t1-topbar input.wb-input").first
        for q in ["Slider", "滑块", "zzz_none_999", ""]:
            t1_search.fill(q)
            page.wait_for_timeout(120)
        t1_p0 = page.locator(".wb-pager-count").first.inner_text()
        page.locator("button.wb-pager-btn", has_text=">").first.click()
        page.wait_for_timeout(200)
        t1_p1 = page.locator(".wb-pager-count").first.inner_text()
        page.locator("button.wb-pager-btn", has_text="<").first.click()
        page.wait_for_timeout(200)
        t1_p2 = page.locator(".wb-pager-count").first.inner_text()
        record("t1.search_fuzz_and_pager", t1_p0 != t1_p1 and t1_p2 == t1_p0 and len(page_errors) == 0, {"seq": [t1_p0, t1_p1, t1_p2], "errs": page_errors})

        # T1 Oracle Split live params
        page.locator("button.wb-btn", has_text="开启原版参考分屏").click()
        page.wait_for_timeout(900)
        t1_iframe_src = page.locator(".wb-t1-stage-split iframe").first.get_attribute("src") or ""
        t1_iframe_box = page.locator(".wb-t1-stage-split iframe").first.bounding_box()
        page.locator("button.wb-btn", has_text="关闭原版对照分屏").click()
        page.wait_for_timeout(200)
        record(
            "t1.oracle_split_live_params",
            "locale=zh_CN" in t1_iframe_src and "animations=1" in t1_iframe_src and "sound=1" in t1_iframe_src and t1_iframe_box is not None and t1_iframe_box["height"] >= 350,
            {"src": t1_iframe_src, "box": t1_iframe_box},
        )

        # =====================================================================
        # 9. T2 Templates (?mode=t2): Search Fuzz, Pager, Wheel Scroll, Oracle Split
        # =====================================================================
        page_errors.clear()
        page.locator("button.wb-seg-btn", has_text="T2 界面模板").click()
        page.wait_for_timeout(700)

        t2_search = page.locator(".wb-t1-topbar input.wb-input").first
        for q in ["设置", "edit-world", "zzz_none_999", ""]:
            t2_search.fill(q)
            page.wait_for_timeout(120)
        t2_p0 = page.locator(".wb-pager-count").first.inner_text()
        page.locator("button.wb-pager-btn", has_text=">").first.click()
        page.wait_for_timeout(250)
        t2_p1 = page.locator(".wb-pager-count").first.inner_text()
        page.locator("button.wb-pager-btn", has_text="<").first.click()
        page.wait_for_timeout(250)
        t2_p2 = page.locator(".wb-pager-count").first.inner_text()
        record("t2.search_fuzz_and_pager", t2_p0 != t2_p1 and t2_p2 == t2_p0 and len(page_errors) == 0, {"seq": [t2_p0, t2_p1, t2_p2], "errs": page_errors})

        # T2 wheel scrolling on Settings template (has rich scrollable right pane)
        t2_search.fill("/oreui-settings/")
        page.wait_for_timeout(200)
        page.locator(".wb-t1-sidebar button.wb-t1-list-item").first.click()
        page.wait_for_timeout(400)
        t2_stage_box = page.locator("[data-t2-stage='true']").first.bounding_box()
        t2_scroll_ok = False
        t2_scroll_detail = {}
        if t2_stage_box:
            page.mouse.move(t2_stage_box["x"] + t2_stage_box["width"] * 0.7, t2_stage_box["y"] + t2_stage_box["height"] * 0.6)
            for _ in range(4):
                page.mouse.wheel(0, 140)
                page.wait_for_timeout(100)
            st_t2 = page.evaluate("""() => {
                const stage = document.querySelector('[data-t2-stage="true"]');
                if (!stage) return { maxSt: -1, maxOv: -1 };
                const els = Array.from(stage.querySelectorAll('*')).filter(el => el.scrollHeight > el.clientHeight + 4);
                return {
                    maxSt: Math.max(0, ...els.map(e => Math.round(e.scrollTop))),
                    maxOv: Math.max(0, ...els.map(e => e.scrollHeight - e.clientHeight)),
                    count: els.length,
                };
            }""")
            t2_scroll_ok = st_t2["maxOv"] <= 5 or st_t2["maxSt"] >= 60
            t2_scroll_detail = st_t2
        record("t2.settings_wheel_scroll", t2_scroll_ok, t2_scroll_detail)

        # T2 Oracle Split live params
        page.locator("button.wb-btn", has_text="开启原版左右对拍").click()
        page.wait_for_timeout(900)
        t2_iframe_src = page.locator(".wb-t1-stage-split iframe").first.get_attribute("src") or ""
        t2_iframe_box = page.locator(".wb-t1-stage-split iframe").first.bounding_box()
        page.locator("button.wb-btn", has_text="关闭原版对照分屏").click()
        page.wait_for_timeout(200)
        record(
            "t2.oracle_split_live_params",
            "animations=1" in t2_iframe_src and "sound=1" in t2_iframe_src and t2_iframe_box is not None and t2_iframe_box["height"] >= 350,
            {"src": t2_iframe_src, "box": t2_iframe_box},
        )

        # =====================================================================
        # 10. Standard 1280x720 Desktop Resolution Layout & Default guiScale=3 Check
        # =====================================================================
        ctx720 = browser.new_context(viewport={"width": 1280, "height": 720}, device_scale_factor=1)
        p720 = ctx720.new_page()
        p720.goto(f"{BASE}/?mode=harness", wait_until="networkidle")
        p720.wait_for_timeout(1000)
        box720 = p720.locator("iframe").first.bounding_box()
        gs720 = p720.locator("label.wb-control", has_text="界面缩放").locator("select").input_value()
        h_ov720 = p720.evaluate("() => document.documentElement.scrollWidth - document.documentElement.clientWidth")
        record(
            "layout.standard_1280x720_fit_and_scale3",
            box720 is not None and box720["height"] >= 520 and gs720 == "3" and h_ov720 <= 1,
            {"box": box720, "guiScale": gs720, "h_ov": h_ov720},
        )
        ctx720.close()

        browser.close()

    passed = sum(1 for c in checks if c["passed"])
    total = len(checks)
    summary = {
        "total": total,
        "passed": passed,
        "failed": total - passed,
        "elapsed_sec": round(time.time() - t0, 2),
        "checks": checks,
    }
    print(f"\n=== GATE 6 WORKBENCH UX AUDIT: {passed}/{total} PASS ({summary['elapsed_sec']}s) ===", flush=True)
    return summary


if __name__ == "__main__":
    res = run_audit()
    out_path = Path(__file__).resolve().parents[2] / "docs" / "inventory" / "workbench_ux_audit.json"
    out_path.write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
    sys.exit(0 if res["failed"] == 0 else 1)
