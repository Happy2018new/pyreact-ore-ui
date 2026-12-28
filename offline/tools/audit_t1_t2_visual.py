#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Comprehensive Visual & Interactive Auditor for ALL 272 T1 Components & ALL 216 T2 Templates.

Runs against the live offline workbench server at http://127.0.0.1:4173 using
Playwright (channel="msedge", headless=True).

Audits:
  1. ALL 272 T1 components in /?mode=t1 (1280x720):
     - pageerror, console.error, HTTP >= 400
     - broken images (naturalWidth === 0 or !complete) across Light + Shadow DOM
     - stretched images (aspect ratio > 1.45 on visible non-cover/contain imgs)
     - ErrorBoundary / crash cards
     - empty stage renders
     - raw tokens (undefined, NaN, hbui.*, [object Object], StorageIndicator.*)
     - Arial / Times / system font fallback on visible inputs/textareas
     - native OS scrollbar leaks & Cohtml border-image trap
     - Interactive T1 Slider sticky-drag release test (buttons === 0 mousemove)
  2. ALL 216 T2 screen templates in /?mode=t2 (1280x720):
     - 216/216 bijection vs docs/inventory/screens_t2.json
     - pageerror, console.error, HTTP >= 400
     - broken images, stretched images
     - ErrorBoundary / crash cards, empty renders
     - raw tokens (undefined, NaN, hbui.*, [object Object], StorageIndicator.*)
     - horizontal overflow clipping
     - native OS scrollbar leaks
     - Arial / Times font fallback on visible inputs, Cohtml border-image trap
  3. High-res 1280x720 PNG captures of 18 core T2 screens for side-by-side visual
     comparison against Official Harness Oracle captures.
"""

from __future__ import annotations

import json
import re
import sys
import time
from pathlib import Path
from typing import Any

from playwright.sync_api import Page, sync_playwright

BASE_URL = "http://127.0.0.1:4173"
REPO_ROOT = Path(__file__).resolve().parents[2]
INVENTORY_PATH = REPO_ROOT / "docs" / "inventory" / "screens_t2.json"
OUT_ROOT = Path(
    r"C:\Users\Happy2018new\.gemini\antigravity\brain\b88543f8-2321-4824-adf0-64c431b59501\scratch\pre_step7\t1_t2_audit"
)
ORACLE_DIR = Path(
    r"C:\Users\Happy2018new\.gemini\antigravity\brain\b88543f8-2321-4824-adf0-64c431b59501\scratch\pre_step7\full_sweep_captures"
)

# Intentional error modal templates whose normal UI contains "出错了" / "Something went wrong"
INTENTIONAL_ERROR_TEMPLATES = {
    "global_error_modal_index",
    "global_error_modal_editor_menu",
    "gameplay.error_modal",
    "gameplay_react.error_modal",
    "editor.modal.error",
    "global_experience_join_error_modal",
    "disconnected",
    "disconnected_details",
}

CORE_18_CAPTURES: list[dict[str, Any]] = [
    {
        "key": "01_main_menu",
        "label": "MainMenu",
        "id": "main_menu",
        "opts": {"viewport": "1280x720"},
        "oracle": "001_priority_main_menu.png",
    },
    {
        "key": "02_play_worlds",
        "label": "Play Worlds",
        "id": "play",
        "opts": {"activeTab": "all", "viewport": "1280x720"},
        "oracle": "002_priority_play_worlds.png",
    },
    {
        "key": "03_play_servers",
        "label": "Play Servers",
        "id": "play",
        "opts": {"activeTab": "servers", "viewport": "1280x720"},
        "oracle": "004_priority_play_servers.png",
    },
    {
        "key": "04_settings_accessibility",
        "label": "Settings Accessibility",
        "id": "oreui_settings",
        "opts": {"activeTab": "accessibility", "viewport": "1280x720"},
        "oracle": "005_priority_settings_acc.png",
    },
    {
        "key": "05_edit_world_general",
        "label": "Edit World General",
        "id": "edit_world",
        "opts": {"activeTab": "general", "viewport": "1280x720"},
        "oracle": "008_priority_edit_world_gen.png",
    },
    {
        "key": "06_edit_world_cheats",
        "label": "Edit World Cheats",
        "id": "edit_world",
        "opts": {"activeTab": "cheats", "viewport": "1280x720"},
        "oracle": "009_priority_edit_world_cheats.png",
    },
    {
        "key": "07_create_new_world",
        "label": "Create New World",
        "id": "create_new_world",
        "opts": {"activeTab": "general", "viewport": "1280x720"},
        "oracle": "011_priority_cnw_gen.png",
    },
    {
        "key": "08_inbox",
        "label": "Inbox",
        "id": "inbox",
        "opts": {"activeTab": "news", "viewport": "1280x720"},
        "oracle": "012_priority_inbox.png",
    },
    {
        "key": "09_realms_pdp",
        "label": "Realms PDP",
        "id": "realms_pdp",
        "opts": {"viewport": "1280x720"},
        "oracle": "013_priority_realms_pdp.png",
    },
    {
        "key": "10_marketplace_pass_pdp",
        "label": "Marketplace Pass PDP",
        "id": "marketplace_pass_pdp",
        "opts": {"viewport": "1280x720"},
        "oracle": "015_priority_mpp_pdp.png",
    },
    {
        "key": "11_achievements",
        "label": "Achievements",
        "id": "achievements",
        "opts": {"viewport": "1280x720"},
        "oracle": "016_priority_achievements.png",
    },
    {
        "key": "12_profile",
        "label": "Profile",
        "id": "profile",
        "opts": {"activeTab": "overview", "viewport": "1280x720"},
        "oracle": "017_priority_profile.png",
    },
    {
        "key": "13_storage",
        "label": "Storage",
        "id": "storage_list",
        "opts": {"activeTab": "worlds", "viewport": "1280x720"},
        "oracle": "018_priority_storage.png",
    },
    {
        "key": "13b_settings_storage",
        "label": "Settings Storage",
        "id": "oreui_settings",
        "opts": {"activeTab": "storage", "viewport": "1280x720"},
        "oracle": "018_priority_storage.png",
    },
    {
        "key": "14_chest",
        "label": "Chest",
        "id": "block_actor.chest",
        "opts": {"viewport": "1280x720"},
        "oracle": "024_priority_solid_chest.png",
    },
    {
        "key": "15_furnace",
        "label": "Furnace",
        "id": "block_actor.furnace",
        "opts": {"viewport": "1280x720"},
        "oracle": "025_priority_solid_furnace.png",
    },
    {
        "key": "16_trade",
        "label": "Trade",
        "id": "gameplay.trade",
        "opts": {"viewport": "1280x720"},
        "oracle": "022_priority_gp_trade.png",
    },
    {
        "key": "17_ddui_custom_form",
        "label": "DDUI Custom Form",
        "id": "gameplay.ddui.custom_form",
        "opts": {"viewport": "1280x720"},
        "oracle": "023_priority_gp_ddui.png",
    },
    {
        "key": "18_editor_project",
        "label": "Editor Project",
        "id": "editor.workspace_root",
        "opts": {"viewport": "1280x720"},
        "oracle": "029_priority_editor_project.png",
    },
]


STAGE_INSPECT_JS = r"""
({ stageSelector, boundarySelector, checkOverflow }) => {
  const stage = document.querySelector(stageSelector);
  if (!stage) return { ok: false, reason: 'no_stage' };

  const boundaryEl = stage.querySelector(boundarySelector);
  const stageRect = stage.getBoundingClientRect();

  const brokenImgs = [];
  const stretchedImgs = [];
  const badFonts = [];
  const nativeScrollbars = [];
  const brokenBorderImgs = [];
  const hOverflows = [];
  const collapsedModals = [];
  const invisibleHeaders = [];
  const rawTokens = [];
  const textChunks = [];

  let totalElements = 0;
  let totalShadowRoots = 0;
  let totalImgs = 0;
  let visibleVisualEls = 0;

  function collectTextFromNode(el) {
    for (const child of el.childNodes) {
      if (child.nodeType === Node.TEXT_NODE) {
        const t = (child.nodeValue || '').trim();
        if (t) textChunks.push(t);
      }
    }
  }

  function walk(root, inShadow) {
    const stack = [];
    if (root instanceof Element) stack.push(root);
    else {
      for (const ch of root.children) stack.push(ch);
    }

    while (stack.length > 0) {
      const node = stack.pop();
      totalElements++;
      const tag = node.tagName;
      if (tag === 'STYLE' || tag === 'SCRIPT' || tag === 'NOSCRIPT') continue;

      const cs = getComputedStyle(node);
      const isHidden = cs.display === 'none' || cs.visibility === 'hidden' || parseFloat(cs.opacity || '1') === 0;
      const r = node.getBoundingClientRect();

      if (!isHidden) {
        collectTextFromNode(node);
        if (
          (tag === 'IMG' || tag === 'SVG' || tag === 'CANVAS' || tag === 'VIDEO' || tag === 'INPUT' || tag === 'BUTTON' || tag === 'TEXTAREA') &&
          r.width >= 4 && r.height >= 4
        ) {
          visibleVisualEls++;
        } else if (
          node !== stage &&
          r.width >= 8 && r.height >= 8 &&
          (cs.backgroundColor !== 'rgba(0, 0, 0, 0)' || cs.backgroundImage !== 'none' || cs.borderImageSource !== 'none')
        ) {
          visibleVisualEls++;
        }
      }

      // 1. Images: broken + stretched
      if (tag === 'IMG') {
        totalImgs++;
        const src = node.getAttribute('src') || node.src || '';
        const nw = node.naturalWidth;
        const nh = node.naturalHeight;
        if (!node.complete || nw === 0) {
          brokenImgs.push({
            src: src.slice(0, 140),
            alt: node.getAttribute('alt') || '',
            complete: node.complete,
            naturalWidth: nw,
            visible: !isHidden && r.width > 0 && r.height > 0,
          });
        } else if (!isHidden && nw > 8 && nh > 8 && r.width >= 20 && r.height >= 20) {
          const fit = cs.objectFit;
          const natAspect = nw / nh;
          const renAspect = r.width / r.height;
          const ratio = Math.max(renAspect / natAspect, natAspect / renAspect);
          if (fit !== 'cover' && fit !== 'contain' && fit !== 'scale-down' && ratio > 1.45) {
            stretchedImgs.push({
              src: src.replace(/^https?:\/\/[^/]+/, '').slice(0, 100),
              nat: [nw, nh],
              ren: [Math.round(r.width), Math.round(r.height)],
              ratio: Number(ratio.toFixed(2)),
              cls: String(node.className || '').slice(0, 60),
            });
          }
        }
      }

      // 2. Visible input/textarea font check
      if (!isHidden && (tag === 'INPUT' || tag === 'TEXTAREA')) {
        const inputType = (node.getAttribute('type') || 'text').toLowerCase();
        if (inputType !== 'hidden' && inputType !== 'checkbox' && inputType !== 'radio' && inputType !== 'range' && r.width >= 10 && r.height >= 10) {
          const ff = (cs.fontFamily || '').toLowerCase();
          const hasBadFallback =
            /(^|,)\s*["']?(arial|times new roman|times|helvetica|segoe ui|sans-serif|serif)\b/.test(ff) &&
            !ff.includes('minecraft') &&
            !ff.includes('noto') &&
            !ff.includes('mojangles') &&
            !ff.includes('mineten');
          const missingMcFont =
            !ff.includes('minecraft') &&
            !ff.includes('noto') &&
            !ff.includes('mojangles') &&
            !ff.includes('mineten') &&
            !ff.includes('monospace') &&
            !ff.includes('consolas');
          if (hasBadFallback || missingMcFont) {
            badFonts.push({
              tag: tag.toLowerCase(),
              type: inputType,
              font: cs.fontFamily.slice(0, 80),
              cls: String(node.className || '').slice(0, 60),
              placeholder: (node.getAttribute('placeholder') || '').slice(0, 30),
            });
          }
        }
      }

      // 3. Cohtml border-image trap
      const biSrc = cs.borderImageSource;
      if (!isHidden && biSrc && biSrc !== 'none') {
        const anyBorderSolid =
          cs.borderTopStyle !== 'none' ||
          cs.borderRightStyle !== 'none' ||
          cs.borderBottomStyle !== 'none' ||
          cs.borderLeftStyle !== 'none';
        if (!anyBorderSolid) {
          brokenBorderImgs.push({
            tag: tag.toLowerCase(),
            cls: String(node.className || '').slice(0, 60),
            biSrc: biSrc.slice(0, 100),
          });
        }
      }

      // 4. Native OS scrollbar leak check
      if (!isHidden) {
        const ovY = cs.overflowY;
        const ovX = cs.overflowX;
        const scrollable = ovY === 'auto' || ovY === 'scroll' || ovX === 'auto' || ovX === 'scroll';
        if (scrollable) {
          const sbW = node.offsetWidth - node.clientWidth - parseFloat(cs.borderLeftWidth || '0') - parseFloat(cs.borderRightWidth || '0');
          const sbH = node.offsetHeight - node.clientHeight - parseFloat(cs.borderTopWidth || '0') - parseFloat(cs.borderBottomWidth || '0');
          const overflowingNow = node.scrollHeight > node.clientHeight + 2 || node.scrollWidth > node.clientWidth + 2;
          if (sbW >= 8 || sbH >= 8 || (cs.scrollbarWidth !== 'none' && overflowingNow)) {
            nativeScrollbars.push({
              tag: tag.toLowerCase(),
              cls: String(node.className || '').slice(0, 60),
              ovX,
              ovY,
              scrollbarWidth: cs.scrollbarWidth,
              sbW: Math.round(sbW),
              sbH: Math.round(sbH),
              overflowingNow,
            });
          }
        }
      }

      // 5. Horizontal overflow clipping check (mainly for T2 full screens)
      if (!isHidden) {
        const clsStr = String(node.className || '');
        if (clsStr.includes('ore-mc-modal-card') && (r.width < 180 || r.height < 60)) {
          collapsedModals.push({
            cls: clsStr.slice(0, 60),
            rect: [Math.round(r.x), Math.round(r.y), Math.round(r.width), Math.round(r.height)],
            parentW: node.parentElement ? Math.round(node.parentElement.getBoundingClientRect().width) : 0,
          });
        }
        if (clsStr.includes('ore-mc-titlebar-center') && (node.innerText || '').trim().length > 0) {
          const headerEl = node.closest('.ore-mc-titlebar');
          if (headerEl) {
            const hcs = getComputedStyle(headerEl);
            if (cs.color === hcs.backgroundColor) {
              invisibleHeaders.push({
                text: (node.innerText || '').trim().slice(0, 40),
                color: cs.color,
                bg: hcs.backgroundColor,
              });
            }
          }
        }
      }

      if (checkOverflow && !isHidden && r.width >= 40 && r.height >= 16) {
        const ovX = cs.overflowX;
        const isEllipsis = cs.textOverflow === 'ellipsis' && cs.whiteSpace === 'nowrap';
        if (
          (ovX === 'hidden' || ovX === 'clip') &&
          !isEllipsis &&
          node.scrollWidth > node.clientWidth + 6 &&
          tag !== 'SVG' &&
          tag !== 'CANVAS'
        ) {
          const cls = String(node.className || '');
          // Ignore known intentional decorative clip masks (slider fill clip-path, marquee, panorama bg)
          const isDecorative =
            cls.includes('panorama') ||
            cls.includes('ore-slider') ||
            cls.includes('marquee') ||
            cls.includes('ore-bg') ||
            cls.includes('progress');
          if (!isDecorative) {
            hOverflows.push({
              tag: tag.toLowerCase(),
              cls: cls.slice(0, 70),
              clientW: node.clientWidth,
              scrollW: node.scrollWidth,
              delta: node.scrollWidth - node.clientWidth,
              isStage: node === stage,
              textHead: (node.innerText || '').trim().replace(/\s+/g, ' ').slice(0, 40),
            });
          }
        }
      }

      if (node.shadowRoot) {
        totalShadowRoots++;
        walk(node.shadowRoot, true);
      }
      for (let i = node.children.length - 1; i >= 0; i--) {
        stack.push(node.children[i]);
      }
    }
  }

  walk(stage, false);

  const joinedText = textChunks.join(' ');
  const rawRegexes = [
    { name: 'undefined', re: /\bundefined\b/ },
    { name: 'NaN', re: /\bNaN\b/ },
    { name: 'hbui.*', re: /hbui\.[A-Za-z0-9_.-]+/ },
    { name: '[object Object]', re: /\[object Object\]/ },
    { name: 'StorageIndicator.*', re: /StorageIndicator\.[A-Za-z0-9_.-]*/ },
  ];
  for (const item of rawRegexes) {
    const m = joinedText.match(item.re);
    if (m) {
      const idx = m.index || 0;
      const snippet = joinedText.slice(Math.max(0, idx - 25), Math.min(joinedText.length, idx + m[0].length + 25));
      rawTokens.push({ token: m[0], snippet });
    }
  }

  // Stage-level check: does any visible child poke outside stage right boundary?
  const stageOverflowDelta = stage.scrollWidth - stage.clientWidth;

  const isEmpty =
    stageRect.width < 30 ||
    stageRect.height < 30 ||
    (joinedText.trim().length === 0 && visibleVisualEls === 0 && totalShadowRoots === 0);

  return {
    ok: !boundaryEl && !isEmpty,
    errorBoundary: Boolean(boundaryEl),
    errorBoundaryText: boundaryEl ? (boundaryEl.textContent || '').trim().slice(0, 200) : '',
    errorTextMatch: /组件渲染异常|模板渲染异常|出错了|Something went wrong/i.test(joinedText),
    isEmpty,
    stageW: Math.round(stageRect.width),
    stageH: Math.round(stageRect.height),
    stageOverflowDelta,
    totalElements,
    totalShadowRoots,
    totalImgs,
    textLen: joinedText.trim().length,
    visibleVisualEls,
    brokenImgs,
    stretchedImgs,
    badFonts,
    nativeScrollbars,
    brokenBorderImgs,
    collapsedModals,
    invisibleHeaders,
    hOverflows: hOverflows.slice(0, 8),
    hOverflowTotal: hOverflows.length,
    rawTokens,
  };
}
"""


WAIT_IMAGES_JS = r"""
async (stageSelector) => {
  const stage = document.querySelector(stageSelector);
  if (!stage) return;
  const imgs = [];
  function collect(root) {
    for (const el of root.querySelectorAll('img')) imgs.push(el);
    for (const el of root.querySelectorAll('*')) {
      if (el.shadowRoot) collect(el.shadowRoot);
    }
  }
  collect(stage);
  const pending = imgs.filter((img) => !img.complete);
  if (pending.length === 0) return;
  await Promise.race([
    Promise.all(
      pending.map(
        (img) =>
          new Promise((resolve) => {
            img.addEventListener('load', resolve, { once: true });
            img.addEventListener('error', resolve, { once: true });
          })
      )
    ),
    new Promise((resolve) => setTimeout(resolve, 400)),
  ]);
}
"""


def test_slider_sticky_drag(page: Page) -> list[dict[str, Any]]:
    """
    Test T1 Slider sticky-drag release (`buttons === 0` mousemove) across all slider components:
      - menus_core `slider`
      - gameplay_react `gameplay_react.base_slider`
      - ddui `ddui.minecraft_form_slider`
      - editor `editor.number_input_and_slider`
    """
    slider_targets = [
        ("slider", '[role="slider"]'),
        ("gameplay_react.base_slider", '[role="slider"]'),
        ("ddui.minecraft_form_slider", '[role="slider"]'),
        ("editor.number_input_and_slider", '[role="slider"], .ed-slider-track, input[type="range"]'),
    ]
    results: list[dict[str, Any]] = []

    for comp_id, selector in slider_targets:
        selected = page.evaluate("(id) => window.__ORE_T1_SELECT__(id)", comp_id)
        page.wait_for_timeout(150)
        if not selected:
            results.append({"id": comp_id, "status": "not_found"})
            continue

        # Locate slider inside stage
        diag = page.evaluate(
            r"""({ selector }) => {
              const stage = document.querySelector('[data-t1-stage="true"]');
              if (!stage) return { found: false, reason: 'no_stage' };
              const el = stage.querySelector(selector);
              if (!el) return { found: false, reason: 'no_slider_el', html: stage.innerHTML.slice(0, 200) };
              const r = el.getBoundingClientRect();
              return {
                found: true,
                tag: el.tagName.toLowerCase(),
                cls: String(el.className || ''),
                role: el.getAttribute('role') || '',
                val: el.getAttribute('aria-valuenow') ?? el.value ?? null,
                min: el.getAttribute('aria-valuemin') ?? el.min ?? null,
                max: el.getAttribute('aria-valuemax') ?? el.max ?? null,
                rect: { x: r.x, y: r.y, w: r.width, h: r.height },
              };
            }""",
            {"selector": selector},
        )
        if not diag.get("found"):
            results.append({"id": comp_id, "status": "no_slider_element", "diag": diag})
            continue

        rect = diag["rect"]
        y = rect["y"] + rect["h"] / 2.0
        x_start = rect["x"] + rect["w"] * 0.25
        x_drag = rect["x"] + rect["w"] * 0.80
        x_after_release = rect["x"] + rect["w"] * 0.10

        # Test 1: Normal Playwright mouse drag & release, then move mouse without button pressed
        page.mouse.move(x_start, y)
        page.mouse.down()
        page.mouse.move(x_drag, y, steps=5)
        val_after_drag = page.evaluate(
            """(sel) => {
              const el = document.querySelector('[data-t1-stage="true"]').querySelector(sel);
              return el ? (el.getAttribute('aria-valuenow') ?? el.value ?? null) : null;
            }""",
            selector,
        )
        page.mouse.up()
        page.wait_for_timeout(40)
        page.mouse.move(x_after_release, y, steps=4)
        page.wait_for_timeout(40)
        val_after_normal_up = page.evaluate(
            """(sel) => {
              const el = document.querySelector('[data-t1-stage="true"]').querySelector(sel);
              return {
                val: el ? (el.getAttribute('aria-valuenow') ?? el.value ?? null) : null,
                cls: el ? String(el.className || '') : '',
              };
            }""",
            selector,
        )

        # Test 2: Missed pointerup/mouseup -> async pointermove/mousemove with buttons === 0
        # Wait for React to commit dragging=true after pointerdown before probing buttons===0!
        x_press = rect["x"] + rect["w"] * 0.75
        x_sticky_probe = rect["x"] + rect["w"] * 0.15
        sticky_res = page.evaluate(
            r"""async ({ sel, xPress, xProbe, y }) => {
              const stage = document.querySelector('[data-t1-stage="true"]');
              const el = stage.querySelector(sel);
              if (!el) return { error: 'missing' };

              // Press down at xPress
              el.dispatchEvent(new PointerEvent('pointerdown', {
                bubbles: true, cancelable: true, pointerId: 1, pointerType: 'mouse',
                button: 0, buttons: 1, clientX: xPress, clientY: y
              }));
              el.dispatchEvent(new MouseEvent('mousedown', {
                bubbles: true, cancelable: true, button: 0, buttons: 1, clientX: xPress, clientY: y
              }));

              // Wait 2 animation frames + 30ms so React commits setDragging(true)
              await new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(() => setTimeout(r, 30))));

              const valAtPress = el.getAttribute('aria-valuenow') ?? el.value ?? null;
              const clsAtPress = String(el.className || '');

              // Now simulate mouse moving back over slider with buttons === 0 (missed pointerup outside window!)
              el.dispatchEvent(new PointerEvent('pointermove', {
                bubbles: true, cancelable: true, pointerId: 1, pointerType: 'mouse',
                button: 0, buttons: 0, clientX: xProbe, clientY: y
              }));
              window.dispatchEvent(new PointerEvent('pointermove', {
                bubbles: true, cancelable: true, pointerId: 1, pointerType: 'mouse',
                button: 0, buttons: 0, clientX: xProbe, clientY: y
              }));
              el.dispatchEvent(new MouseEvent('mousemove', {
                bubbles: true, cancelable: true, button: 0, buttons: 0, clientX: xProbe, clientY: y
              }));

              await new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(() => setTimeout(r, 30))));

              const valAfterButtons0 = el.getAttribute('aria-valuenow') ?? el.value ?? null;
              const clsAfterButtons0 = String(el.className || '');

              // Clean up any lingering drag state
              window.dispatchEvent(new PointerEvent('pointerup', { bubbles: true, pointerId: 1, pointerType: 'mouse' }));
              window.dispatchEvent(new MouseEvent('mouseup', { bubbles: true }));

              return {
                valAtPress,
                clsAtPress,
                valAfterButtons0,
                clsAfterButtons0,
                stickyBug: valAtPress !== valAfterButtons0 || clsAfterButtons0.includes('dragging'),
              };
            }""",
            {"sel": selector, "xPress": x_press, "xProbe": x_sticky_probe, "y": y},
        )

        normal_sticky = (
            val_after_drag != val_after_normal_up["val"]
            or "dragging" in val_after_normal_up["cls"]
        )
        passed = (
            not normal_sticky
            and not sticky_res.get("stickyBug", True)
            and val_after_drag != diag["val"]
        )
        results.append(
            {
                "id": comp_id,
                "initial_val": diag["val"],
                "val_after_drag": val_after_drag,
                "val_after_normal_up": val_after_normal_up,
                "normal_sticky_bug": normal_sticky,
                "buttons0_probe": sticky_res,
                "passed": passed,
            }
        )
    return results


def audit_t1(page: Page, flagged_dir: Path) -> dict[str, Any]:
    print("\n=== PHASE 1: Auditing ALL 272 T1 Components (?mode=t1 @ 1280x720) ===", flush=True)
    t0 = time.time()
    page.set_viewport_size({"width": 1280, "height": 720})

    cur_id = "<t1:boot>"
    perrs: dict[str, list[str]] = {}
    cerrs: dict[str, list[str]] = {}
    http_errs: dict[str, list[str]] = {}

    def on_pageerror(err: Any) -> None:
        perrs.setdefault(cur_id, []).append(str(err))

    def on_console(msg: Any) -> None:
        if msg.type == "error":
            cerrs.setdefault(cur_id, []).append(msg.text)

    def on_response(resp: Any) -> None:
        if resp.status >= 400:
            http_errs.setdefault(cur_id, []).append(f"{resp.status} {resp.url}")

    page.on("pageerror", on_pageerror)
    page.on("console", on_console)
    page.on("response", on_response)

    page.goto(f"{BASE_URL}/?mode=t1", wait_until="networkidle", timeout=30000)
    page.wait_for_timeout(800)

    reg = page.evaluate("() => window.__ORE_T1_REGISTRY__ || null")
    if not reg:
        raise RuntimeError("window.__ORE_T1_REGISTRY__ missing on /?mode=t1")

    ids: list[str] = list(reg["ids"])
    print(f"Found {len(ids)} T1 components. Layer counts: {reg['layerCounts']}", flush=True)

    flagged: list[dict[str, Any]] = []
    category_counts: dict[str, int] = {}
    clean_count = 0
    captured_flagged = 0

    for idx, comp_id in enumerate(ids, 1):
        cur_id = comp_id
        ok_sel = page.evaluate("(id) => window.__ORE_T1_SELECT__(id)", comp_id)
        page.wait_for_timeout(45)
        page.evaluate(WAIT_IMAGES_JS, '[data-t1-stage="true"]')
        info = page.evaluate(
            STAGE_INSPECT_JS,
            {
                "stageSelector": '[data-t1-stage="true"]',
                "boundarySelector": '[data-t1-error-boundary="true"]',
                "checkOverflow": False,
            },
        )

        issues: list[str] = []
        if not ok_sel:
            issues.append("select_failed")
        if perrs.get(comp_id):
            issues.append(f"pageerror({len(perrs[comp_id])})")
        if cerrs.get(comp_id):
            issues.append(f"console_error({len(cerrs[comp_id])})")
        if http_errs.get(comp_id):
            issues.append(f"http_4xx5xx({len(http_errs[comp_id])})")
        if info.get("errorBoundary"):
            issues.append("error_boundary")
        if info.get("isEmpty"):
            issues.append("empty_stage")
        if info.get("brokenImgs"):
            issues.append(f"broken_imgs({len(info['brokenImgs'])})")
        if info.get("stretchedImgs"):
            issues.append(f"stretched_imgs({len(info['stretchedImgs'])})")
        if info.get("rawTokens"):
            issues.append(f"raw_tokens({len(info['rawTokens'])})")
        if info.get("badFonts"):
            issues.append(f"bad_fonts({len(info['badFonts'])})")
        if info.get("nativeScrollbars"):
            issues.append(f"native_scrollbars({len(info['nativeScrollbars'])})")
        if info.get("brokenBorderImgs"):
            issues.append(f"broken_border_imgs({len(info['brokenBorderImgs'])})")
        if info.get("collapsedModals"):
            issues.append(f"collapsed_modals({len(info['collapsedModals'])})")
        if info.get("invisibleHeaders"):
            issues.append(f"invisible_headers({len(info['invisibleHeaders'])})")

        if issues:
            for iss in issues:
                k = iss.split("(")[0]
                category_counts[k] = category_counts.get(k, 0) + 1
            rec = {
                "id": comp_id,
                "issues": issues,
                "page_errors": perrs.get(comp_id, [])[:3],
                "console_errors": cerrs.get(comp_id, [])[:3],
                "http_errors": http_errs.get(comp_id, [])[:5],
                "info": info,
            }
            if captured_flagged < 15:
                safe = re.sub(r"[^a-zA-Z0-9_-]+", "_", comp_id)[:50]
                shot = flagged_dir / f"t1_{idx:03d}_{safe}.png"
                try:
                    page.locator('[data-t1-stage="true"]').first.screenshot(path=str(shot), animations="disabled")
                    rec["screenshot"] = str(shot)
                    captured_flagged += 1
                except Exception:
                    pass
            flagged.append(rec)
            print(f"  [T1 FLAG] {idx:3d}/{len(ids)} {comp_id} -> {', '.join(issues)}", flush=True)
        else:
            clean_count += 1
            if idx % 50 == 0 or idx == len(ids):
                print(f"  [T1 OK]   {idx:3d}/{len(ids)} scanned (clean={clean_count}, flagged={len(flagged)})", flush=True)

    # Interactive Slider sticky-drag release test
    cur_id = "<t1:slider_sticky_test>"
    slider_tests = test_slider_sticky_drag(page)
    print("Slider sticky-drag release results:", json.dumps(slider_tests, ensure_ascii=False), flush=True)

    page.remove_listener("pageerror", on_pageerror)
    page.remove_listener("console", on_console)
    page.remove_listener("response", on_response)

    boot_issues = {
        "page_errors": perrs.get("<t1:boot>", []),
        "console_errors": cerrs.get("<t1:boot>", []),
        "http_errors": http_errs.get("<t1:boot>", []),
    }

    return {
        "total": len(ids),
        "clean": clean_count,
        "flagged_count": len(flagged),
        "layer_counts": reg["layerCounts"],
        "category_counts": category_counts,
        "boot_issues": boot_issues,
        "slider_sticky_drag_tests": slider_tests,
        "flagged": flagged,
        "elapsed_sec": round(time.time() - t0, 2),
    }


def audit_t2(page: Page, captures_dir: Path, flagged_dir: Path) -> dict[str, Any]:
    print("\n=== PHASE 2: Auditing ALL 216 T2 Templates (?mode=t2 @ 1280x720) ===", flush=True)
    t0 = time.time()
    page.set_viewport_size({"width": 1280, "height": 720})

    expected_data = json.loads(INVENTORY_PATH.read_text(encoding="utf-8"))
    expected_ids = [str(s["id"]) for s in expected_data.get("screens", [])]
    expected_set = set(expected_ids)

    cur_id = "<t2:boot>"
    perrs: dict[str, list[str]] = {}
    cerrs: dict[str, list[str]] = {}
    http_errs: dict[str, list[str]] = {}

    def on_pageerror(err: Any) -> None:
        perrs.setdefault(cur_id, []).append(str(err))

    def on_console(msg: Any) -> None:
        if msg.type == "error":
            cerrs.setdefault(cur_id, []).append(msg.text)

    def on_response(resp: Any) -> None:
        if resp.status >= 400:
            http_errs.setdefault(cur_id, []).append(f"{resp.status} {resp.url}")

    page.on("pageerror", on_pageerror)
    page.on("console", on_console)
    page.on("response", on_response)

    page.goto(f"{BASE_URL}/?mode=t2", wait_until="networkidle", timeout=30000)
    page.wait_for_timeout(800)

    reg = page.evaluate("() => window.__ORE_T2_REGISTRY__ || null")
    if not reg:
        raise RuntimeError("window.__ORE_T2_REGISTRY__ missing on /?mode=t2")

    ids: list[str] = list(reg["ids"])
    seen_set = set(ids)
    missing_ids = sorted(expected_set - seen_set)
    extra_ids = sorted(seen_set - expected_set)
    print(
        f"Found {len(ids)}/{len(expected_ids)} T2 templates (missing={len(missing_ids)}, extra={len(extra_ids)})",
        flush=True,
    )

    flagged: list[dict[str, Any]] = []
    category_counts: dict[str, int] = {}
    clean_count = 0
    captured_flagged = 0

    for idx, tpl_id in enumerate(ids, 1):
        cur_id = tpl_id
        ok_sel = page.evaluate("(id) => window.__ORE_T2_SELECT__(id)", tpl_id)
        page.wait_for_timeout(55)
        page.evaluate(WAIT_IMAGES_JS, '[data-t2-stage="true"]')
        info = page.evaluate(
            STAGE_INSPECT_JS,
            {
                "stageSelector": '[data-t2-stage="true"]',
                "boundarySelector": '[data-t2-error-boundary="true"]',
                "checkOverflow": True,
            },
        )

        issues: list[str] = []
        if not ok_sel:
            issues.append("select_failed")
        if perrs.get(tpl_id):
            issues.append(f"pageerror({len(perrs[tpl_id])})")
        if cerrs.get(tpl_id):
            issues.append(f"console_error({len(cerrs[tpl_id])})")
        if http_errs.get(tpl_id):
            issues.append(f"http_4xx5xx({len(http_errs[tpl_id])})")
        if info.get("errorBoundary"):
            issues.append("error_boundary")
        if info.get("errorTextMatch") and tpl_id not in INTENTIONAL_ERROR_TEMPLATES:
            issues.append("unexpected_error_text")
        if info.get("isEmpty"):
            issues.append("empty_stage")
        if info.get("brokenImgs"):
            issues.append(f"broken_imgs({len(info['brokenImgs'])})")
        if info.get("stretchedImgs"):
            issues.append(f"stretched_imgs({len(info['stretchedImgs'])})")
        if info.get("rawTokens"):
            issues.append(f"raw_tokens({len(info['rawTokens'])})")
        if info.get("badFonts"):
            issues.append(f"bad_fonts({len(info['badFonts'])})")
        if info.get("nativeScrollbars"):
            issues.append(f"native_scrollbars({len(info['nativeScrollbars'])})")
        if info.get("brokenBorderImgs"):
            issues.append(f"broken_border_imgs({len(info['brokenBorderImgs'])})")
        if info.get("collapsedModals"):
            issues.append(f"collapsed_modals({len(info['collapsedModals'])})")
        if info.get("invisibleHeaders"):
            issues.append(f"invisible_headers({len(info['invisibleHeaders'])})")
        if info.get("hOverflowTotal", 0) > 0 or info.get("stageOverflowDelta", 0) > 6:
            issues.append(f"h_overflow({info.get('hOverflowTotal', 0)},stage={info.get('stageOverflowDelta', 0)})")

        if issues:
            for iss in issues:
                k = iss.split("(")[0]
                category_counts[k] = category_counts.get(k, 0) + 1
            rec = {
                "id": tpl_id,
                "issues": issues,
                "page_errors": perrs.get(tpl_id, [])[:3],
                "console_errors": cerrs.get(tpl_id, [])[:3],
                "http_errors": http_errs.get(tpl_id, [])[:5],
                "info": info,
            }
            if captured_flagged < 15:
                safe = re.sub(r"[^a-zA-Z0-9_-]+", "_", tpl_id)[:50]
                shot = flagged_dir / f"t2_{idx:03d}_{safe}.png"
                try:
                    page.locator('[data-t2-stage="true"]').first.screenshot(path=str(shot), animations="disabled")
                    rec["screenshot"] = str(shot)
                    captured_flagged += 1
                except Exception:
                    pass
            flagged.append(rec)
            print(f"  [T2 FLAG] {idx:3d}/{len(ids)} {tpl_id} -> {', '.join(issues)}", flush=True)
        else:
            clean_count += 1
            if idx % 40 == 0 or idx == len(ids):
                print(f"  [T2 OK]   {idx:3d}/{len(ids)} scanned (clean={clean_count}, flagged={len(flagged)})", flush=True)

    # PHASE 3: High-res 1280x720 captures of 18 core T2 screens (enlarge browser viewport so 1280x720 stage is unclipped!)
    print("\n=== PHASE 3: Capturing 18 Core T2 Screens at exact 1280x720 ===", flush=True)
    page.set_viewport_size({"width": 1760, "height": 1120})
    page.wait_for_timeout(200)

    capture_records: list[dict[str, Any]] = []
    for item in CORE_18_CAPTURES:
        cur_id = f"capture:{item['key']}"
        ok_sel = page.evaluate(
            "([id, opts]) => window.__ORE_T2_SELECT__(id, opts)",
            [item["id"], item["opts"]],
        )
        page.wait_for_timeout(300)
        page.evaluate(WAIT_IMAGES_JS, '[data-t2-stage="true"]')
        page.wait_for_timeout(150)

        stage_loc = page.locator('[data-t2-stage="true"]').first
        out_png = captures_dir / f"{item['key']}.png"
        stage_loc.screenshot(path=str(out_png), animations="disabled")

        # Also inspect DOM health at exact 1280x720
        info_1280 = page.evaluate(
            STAGE_INSPECT_JS,
            {
                "stageSelector": '[data-t2-stage="true"]',
                "boundarySelector": '[data-t2-error-boundary="true"]',
                "checkOverflow": True,
            },
        )
        oracle_path = ORACLE_DIR / item["oracle"]
        capture_records.append(
            {
                "key": item["key"],
                "label": item["label"],
                "id": item["id"],
                "opts": item["opts"],
                "selected": ok_sel,
                "t2_png": str(out_png),
                "oracle_png": str(oracle_path),
                "oracle_exists": oracle_path.exists(),
                "stage_size": [info_1280.get("stageW"), info_1280.get("stageH")],
                "h_overflow_1280": info_1280.get("hOverflowTotal", 0),
                "stage_overflow_1280": info_1280.get("stageOverflowDelta", 0),
                "broken_imgs": len(info_1280.get("brokenImgs", [])),
                "stretched_imgs": len(info_1280.get("stretchedImgs", [])),
            }
        )
        print(
            f"  [SHOT] {item['key']}.png ({info_1280.get('stageW')}x{info_1280.get('stageH')}) "
            f"oracle={item['oracle']} h_ov={info_1280.get('hOverflowTotal', 0)}",
            flush=True,
        )

    page.remove_listener("pageerror", on_pageerror)
    page.remove_listener("console", on_console)
    page.remove_listener("response", on_response)

    boot_issues = {
        "page_errors": perrs.get("<t2:boot>", []),
        "console_errors": cerrs.get("<t2:boot>", []),
        "http_errors": http_errs.get("<t2:boot>", []),
    }

    return {
        "expected": len(expected_ids),
        "total": len(ids),
        "missing_ids": missing_ids,
        "extra_ids": extra_ids,
        "clean": clean_count,
        "flagged_count": len(flagged),
        "group_counts": reg["groupCounts"],
        "entry_counts": reg["entryCounts"],
        "category_counts": category_counts,
        "boot_issues": boot_issues,
        "flagged": flagged,
        "captures_18": capture_records,
        "elapsed_sec": round(time.time() - t0, 2),
    }


def main() -> int:
    t_start = time.time()
    captures_dir = OUT_ROOT / "t2_vs_harness"
    flagged_dir = OUT_ROOT / "flagged"
    captures_dir.mkdir(parents=True, exist_ok=True)
    flagged_dir.mkdir(parents=True, exist_ok=True)

    with sync_playwright() as p:
        browser = p.chromium.launch(channel="msedge", headless=True)
        context = browser.new_context(viewport={"width": 1280, "height": 720}, device_scale_factor=1)
        page = context.new_page()

        t1_report = audit_t1(page, flagged_dir)
        t2_report = audit_t2(page, captures_dir, flagged_dir)

        browser.close()

    full_report = {
        "base_url": BASE_URL,
        "elapsed_total_sec": round(time.time() - t_start, 2),
        "t1": t1_report,
        "t2": t2_report,
    }
    report_path = OUT_ROOT / "t1_t2_visual_audit_report.json"
    report_path.write_text(json.dumps(full_report, ensure_ascii=False, indent=2), encoding="utf-8")

    summary = {
        "elapsed_total_sec": full_report["elapsed_total_sec"],
        "t1_total": t1_report["total"],
        "t1_clean": t1_report["clean"],
        "t1_flagged": t1_report["flagged_count"],
        "t1_categories": t1_report["category_counts"],
        "t1_boot_issues": t1_report["boot_issues"],
        "t1_slider_tests": [
            {"id": s["id"], "passed": s.get("passed"), "sticky": s.get("buttons0_probe", {}).get("stickyBug")}
            for s in t1_report["slider_sticky_drag_tests"]
        ],
        "t2_expected": t2_report["expected"],
        "t2_total": t2_report["total"],
        "t2_clean": t2_report["clean"],
        "t2_flagged": t2_report["flagged_count"],
        "t2_categories": t2_report["category_counts"],
        "t2_boot_issues": t2_report["boot_issues"],
        "captures_count": len(t2_report["captures_18"]),
        "report_path": str(report_path),
    }
    print("\n=== FULL AUDIT SUMMARY ===", flush=True)
    print(json.dumps(summary, ensure_ascii=False, indent=2), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
