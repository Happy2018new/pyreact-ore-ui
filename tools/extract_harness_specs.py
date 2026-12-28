# -*- coding: utf-8 -*-
"""Extract pixel-exact live DOM specs, state skins & reference PNGs from Official Harness.

Drives `http://127.0.0.1:4173/harness/<entry>` via headless Playwright (`device_scale_factor=1`,
`animations=0`, `sound=0`) across:
  - Input modes: PC (`inputMethod=2`) and Touch (`inputMethod=1`)
  - GUI scales: `2` (1280x720), `3` (1284x720), `4` (1600x900)
  - Control states: `default`, `hover`, `pressed`, `disabled`, `selected` + open `Dropdown`
  - Entries: `index.html`, `gameplay.html`, `gameplay-solid.html`, `editor-project.html`

Note: Mojang's Cohtml React/Solid bundles render interactive controls as `<div tabindex="0">` /
`<div data-testid="...">` / `<mc-*>` custom elements rather than HTML `<button>` / ARIA roles.
This extractor inspects actual `data-testid`, `[tabindex]`, text-matched ancestor interactive
boxes, `border-image` / bevel overlays, and Shadow DOM trees.
"""
from __future__ import annotations

import json
import sys
import urllib.parse
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from PIL import Image
from playwright.sync_api import Page, sync_playwright

REPO_ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = REPO_ROOT / ".runtime" / "harness_specs"
CROPS_DIR = OUT_DIR / "crops"
SCREENS_DIR = OUT_DIR / "screens"
HARNESS_BASE = "http://127.0.0.1:4173"

DOM_EXTRACTOR_JS = r"""
(guiScale) => {
  const pxPerLogical = guiScale;
  const pxPerRem = 5.0 * guiScale;

  function styleSummary(el, includeChildren = false) {
    const cs = getComputedStyle(el);
    const r = el.getBoundingClientRect();
    const out = {
      tag: el.tagName.toLowerCase(),
      testid: el.getAttribute("data-testid") || "",
      tabindex: el.getAttribute("tabindex") || "",
      className: String(el.className || "").slice(0, 140),
      text: (el.innerText || el.textContent || "").trim().replace(/\s+/g, " ").slice(0, 70),
      rect_px: {
        x: Math.round(r.x * 100) / 100,
        y: Math.round(r.y * 100) / 100,
        w: Math.round(r.width * 100) / 100,
        h: Math.round(r.height * 100) / 100
      },
      rect_logical: {
        x: Math.round((r.x / pxPerLogical) * 1000) / 1000,
        y: Math.round((r.y / pxPerLogical) * 1000) / 1000,
        w: Math.round((r.width / pxPerLogical) * 1000) / 1000,
        h: Math.round((r.height / pxPerLogical) * 1000) / 1000
      },
      bg: cs.backgroundColor,
      bgImage: cs.backgroundImage !== "none" ? cs.backgroundImage.slice(0, 200) : "none",
      color: cs.color,
      opacity: cs.opacity,
      borderWidth: `${cs.borderTopWidth} ${cs.borderRightWidth} ${cs.borderBottomWidth} ${cs.borderLeftWidth}`,
      borderColor: `${cs.borderTopColor} | ${cs.borderRightColor} | ${cs.borderBottomColor} | ${cs.borderLeftColor}`,
      borderImageSource: cs.borderImageSource !== "none" ? cs.borderImageSource : "none",
      borderImageSlice: cs.borderImageSlice,
      borderImageWidth: cs.borderImageWidth,
      boxShadow: cs.boxShadow !== "none" ? cs.boxShadow : "none",
      padding: `${cs.paddingTop} ${cs.paddingRight} ${cs.paddingBottom} ${cs.paddingLeft}`,
      gap: cs.gap,
      fontFamily: cs.fontFamily,
      fontSize_px: cs.fontSize,
      fontWeight: cs.fontWeight,
      lineHeight: cs.lineHeight,
      letterSpacing: cs.letterSpacing,
      textShadow: cs.textShadow !== "none" ? cs.textShadow : "none",
      maskImage: (cs.maskImage && cs.maskImage !== "none") ? cs.maskImage : ((cs.webkitMaskImage && cs.webkitMaskImage !== "none") ? cs.webkitMaskImage : "none")
    };
    if (includeChildren) {
      const childList = [];
      const kids = el.shadowRoot ? el.shadowRoot.children : el.children;
      for (let i = 0; i < Math.min(kids.length, 10); i++) {
        const kr = kids[i].getBoundingClientRect();
        if (kr.width > 0 || kr.height > 0) {
          childList.push(styleSummary(kids[i], kids[i].children.length <= 4));
        }
      }
      out.children = childList;
    }
    return out;
  }

  function walkAll(root, acc = []) {
    const children = root.children || [];
    for (let i = 0; i < children.length; i++) {
      const el = children[i];
      acc.push(el);
      if (el.shadowRoot) {
        walkAll(el.shadowRoot, acc);
      }
      walkAll(el, acc);
    }
    return acc;
  }

  const all = walkAll(document);
  const visible = all.filter((el) => {
    const r = el.getBoundingClientRect();
    if (r.width < 1 || r.height < 1) return false;
    const cs = getComputedStyle(el);
    return cs.display !== "none" && cs.visibility !== "hidden" && parseFloat(cs.opacity || "1") > 0.01;
  });

  function nearestInteractive(el) {
    let cur = el;
    while (cur && cur !== document.body && cur !== document.documentElement) {
      if (cur.hasAttribute && (cur.hasAttribute("tabindex") || (cur.getAttribute("data-testid") || "").length > 0)) {
        const r = cur.getBoundingClientRect();
        if (r.width > 12 && r.height > 12 && r.width < window.innerWidth * 0.92 && r.height < 120 * guiScale) {
          return cur;
        }
      }
      cur = cur.parentElement || (cur.getRootNode && cur.getRootNode().host) || null;
    }
    return el;
  }

  function findByExactLeafText(txt) {
    for (const el of visible) {
      if (el.children.length === 0 && (el.textContent || "").trim() === txt) {
        const box = nearestInteractive(el);
        return {
          leaf: styleSummary(el, false),
          interactive: styleSummary(box, true)
        };
      }
    }
    return null;
  }

  const testIdNodes = [];
  const seenTid = new Set();
  for (const el of visible) {
    const tid = el.getAttribute("data-testid");
    if (tid && !seenTid.has(tid + ":" + Math.round(el.getBoundingClientRect().y))) {
      seenTid.add(tid + ":" + Math.round(el.getBoundingClientRect().y));
      testIdNodes.push(styleSummary(el, true));
      if (testIdNodes.length >= 45) break;
    }
  }

  const tabIndexNodes = [];
  for (const el of visible) {
    if (el.hasAttribute("tabindex")) {
      tabIndexNodes.push(styleSummary(el, true));
      if (tabIndexNodes.length >= 35) break;
    }
  }

  const borderImageNodes = [];
  for (const el of visible) {
    if (getComputedStyle(el).borderImageSource !== "none") {
      borderImageNodes.push(styleSummary(el, false));
      if (borderImageNodes.length >= 30) break;
    }
  }

  const mcCustomElements = [];
  for (const el of all) {
    if (el.tagName.indexOf("-") !== -1) {
      mcCustomElements.push(styleSummary(el, true));
      if (mcCustomElements.length >= 30) break;
    }
  }

  const probeLabels = [
    "编辑世界", "游戏", "在 Realms 上开始游戏", "复制种子",
    "通用", "高级", "多人游戏", "无敌模式", "资源包", "行为包", "实验性游戏内容",
    "世界种子", "隐形盔甲", "平坦的世界", "显示坐标",
    "社交 (2)", "世界 (6)", "Realms", "服务器", "创建新世界", "导入世界",
    "可访问性", "键盘和鼠标", "轻触", "视频", "音频",
    "UI 文本转语音输出", "界面屏幕阅读器",
    "创造", "生存", "和平", "普通"
  ];
  const byLabel = {};
  for (const lbl of probeLabels) {
    const hit = findByExactLeafText(lbl);
    if (hit) byLabel[lbl] = hit;
  }

  return {
    pxPerLogical,
    pxPerRem,
    totalDomNodes: all.length,
    totalVisibleNodes: visible.length,
    byLabel,
    testIdNodes,
    tabIndexNodes,
    borderImageNodes,
    mcCustomElements
  };
}
"""


def _build_url(
    entry: str,
    route: str,
    gui_scale: int = 4,
    input_method: int = 2,
    in_game: int = 0,
    animations: int = 0,
) -> str:
    enc_route = urllib.parse.quote(route, safe="")
    return (
        f"{HARNESS_BASE}/harness/{entry}"
        f"?route={enc_route}&locale=zh_CN&guiScale={gui_scale}"
        f"&inputMethod={input_method}&animations={animations}&sound=0&inGame={in_game}"
    )


def _crop_box(full_png: Path, rect_px: dict, out_png: Path, pad: int = 0) -> Optional[dict]:
    with Image.open(full_png) as im:
        W, H = im.size
        x0 = max(0, int(round(rect_px["x"])) - pad)
        y0 = max(0, int(round(rect_px["y"])) - pad)
        x1 = min(W, int(round(rect_px["x"] + rect_px["w"])) + pad)
        y1 = min(H, int(round(rect_px["y"] + rect_px["h"])) + pad)
        if x1 <= x0 or y1 <= y0:
            return None
        crop = im.crop((x0, y0, x1, y1))
        out_png.parent.mkdir(parents=True, exist_ok=True)
        crop.save(out_png, format="PNG")
        return {"x": x0, "y": y0, "w": x1 - x0, "h": y1 - y0, "path": str(out_png)}


def _capture_control_states(
    page: Page,
    rect_px: dict,
    prefix: str,
    temp_screen: Path,
    pad: int = 2,
) -> Dict[str, Any]:
    cx = rect_px["x"] + rect_px["w"] * 0.5
    cy = rect_px["y"] + rect_px["h"] * 0.5
    states: Dict[str, Any] = {}

    # Neutral mouse parking at center of header bar
    page.mouse.move(page.viewport_size["width"] * 0.5, 4)
    page.wait_for_timeout(60)
    page.screenshot(path=str(temp_screen))
    states["default"] = _crop_box(temp_screen, rect_px, CROPS_DIR / f"{prefix}_default.png", pad=pad)

    # Hover
    page.mouse.move(cx, cy)
    page.wait_for_timeout(80)
    page.screenshot(path=str(temp_screen))
    states["hover"] = _crop_box(temp_screen, rect_px, CROPS_DIR / f"{prefix}_hover.png", pad=pad)

    # Pressed (hold mouse down inside control, then move out before release so click doesn't navigate!)
    page.mouse.down()
    page.wait_for_timeout(80)
    page.screenshot(path=str(temp_screen))
    states["pressed"] = _crop_box(temp_screen, rect_px, CROPS_DIR / f"{prefix}_pressed.png", pad=pad)
    page.mouse.move(page.viewport_size["width"] * 0.5, 4)
    page.mouse.up()
    page.wait_for_timeout(60)
    return states


def run_extraction() -> Dict[str, Any]:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    CROPS_DIR.mkdir(parents=True, exist_ok=True)
    SCREENS_DIR.mkdir(parents=True, exist_ok=True)

    routes_plan: List[Tuple[str, str, str, int, int, Tuple[int, int], int]] = [
        ("edit_world_adv_4x_pc", "index.html", "/edit-world/world-2/advanced", 4, 2, (1600, 900), 0),
        ("edit_world_adv_2x_pc", "index.html", "/edit-world/world-2/advanced", 2, 2, (1280, 720), 0),
        ("edit_world_adv_3x_pc", "index.html", "/edit-world/world-2/advanced", 3, 2, (1284, 720), 0),
        ("edit_world_gen_4x_pc", "index.html", "/edit-world/world-2/general", 4, 2, (1600, 900), 0),
        ("settings_acc_4x_pc", "index.html", "/oreui-settings/accessibility", 4, 2, (1600, 900), 0),
        ("settings_acc_2x_pc", "index.html", "/oreui-settings/accessibility", 2, 2, (1280, 720), 0),
        ("settings_acc_2x_touch", "index.html", "/oreui-settings/accessibility", 2, 1, (1280, 720), 0),
        ("settings_ingame_2x_pc", "index.html", "/oreui-settings/game", 2, 2, (1280, 720), 1),
        ("settings_video_4x_pc", "index.html", "/oreui-settings/video", 4, 2, (1600, 900), 0),
        ("play_worlds_3x_pc", "index.html", "/play/all", 3, 2, (1284, 720), 0),
        ("friends_drawer_4x_pc", "index.html", "/friends-drawer/friends", 4, 2, (1600, 900), 0),
        ("furnace_solid_2x_pc", "gameplay-solid.html", "/gameplay/block-actors/furnace", 2, 2, (1280, 720), 1),
        ("inventory_solid_2x_pc", "gameplay-solid.html", "/gameplay/inventory", 2, 2, (1280, 720), 1),
        ("trade_2x_pc", "gameplay.html", "/gameplay/trade", 2, 2, (1280, 720), 1),
        ("ddui_form_2x_pc", "gameplay.html", "/gameplay/data-driven?screenId=minecraft:custom_form", 2, 2, (1280, 720), 1),
        ("editor_2x_pc", "editor-project.html", "/editor", 2, 2, (1280, 720), 0),
    ]

    extracted: Dict[str, Any] = {"screens": {}, "state_crops": {}}
    temp_screen = OUT_DIR / "_tmp_state.png"

    with sync_playwright() as p:
        browser = p.chromium.launch(channel="msedge", headless=True)
        for name, entry, route, scale, imode, (vw, vh), ingame in routes_plan:
            ctx = browser.new_context(viewport={"width": vw, "height": vh}, device_scale_factor=1)
            page = ctx.new_page()
            url = _build_url(entry, route, gui_scale=scale, input_method=imode, in_game=ingame, animations=0)
            page.goto(url, wait_until="networkidle")
            page.wait_for_timeout(550)

            screen_png = SCREENS_DIR / f"{name}.png"
            page.screenshot(path=str(screen_png))
            dom_info = page.evaluate(DOM_EXTRACTOR_JS, scale)
            dom_info["url"] = url
            dom_info["viewport"] = [vw, vh]
            dom_info["guiScale"] = scale
            dom_info["inputMethod"] = imode
            dom_info["inGame"] = ingame
            dom_info["screenshot"] = str(screen_png)
            extracted["screens"][name] = dom_info

            if name == "edit_world_adv_4x_pc":
                lbls = dom_info["byLabel"]
                for lbl_key, crop_name in (
                    ("游戏", "btn_primary_green_4x"),
                    ("在 Realms 上开始游戏", "btn_realms_purple_4x"),
                    ("复制种子", "btn_secondary_light_4x"),
                    ("通用", "sidemenu_unselected_4x"),
                    ("高级", "sidemenu_selected_4x"),
                    ("社交 (2)", "header_social_4x"),
                ):
                    if lbl_key in lbls:
                        extracted["state_crops"][crop_name] = _capture_control_states(
                            page, lbls[lbl_key]["interactive"]["rect_px"], crop_name, temp_screen
                        )
                # Top-left Back button is the first tabindex node in top bar (y < 24 logical)
                for node in dom_info["tabIndexNodes"]:
                    if node["rect_logical"]["x"] < 30 and node["rect_logical"]["y"] < 24:
                        extracted["state_crops"]["header_back_4x"] = _capture_control_states(
                            page, node["rect_px"], "header_back_4x", temp_screen
                        )
                        break
                # Switch rows: 隐形盔甲 (off), 平坦的世界 (disabled off), 显示坐标 (on)
                for row_lbl, sw_name, interactive in (
                    ("隐形盔甲", "switch_row_off_4x", True),
                    ("平坦的世界", "switch_row_disabled_4x", False),
                    ("显示坐标", "switch_row_on_4x", True),
                ):
                    if row_lbl in lbls:
                        row_rect = lbls[row_lbl]["interactive"]["rect_px"]
                        # Crop right-end switch control region (last 160px of the setting row)
                        sw_rect = {
                            "x": row_rect["x"] + row_rect["w"] - 150,
                            "y": row_rect["y"],
                            "w": 150,
                            "h": row_rect["h"],
                        }
                        if interactive:
                            extracted["state_crops"][sw_name] = _capture_control_states(
                                page, sw_rect, sw_name, temp_screen, pad=4
                            )
                        else:
                            extracted["state_crops"][sw_name] = {
                                "disabled": _crop_box(screen_png, sw_rect, CROPS_DIR / f"{sw_name}_disabled.png", pad=4)
                            }

            elif name == "edit_world_gen_4x_pc":
                for node in dom_info["testIdNodes"]:
                    tid = node["testid"].lower()
                    if "dropdown" in tid or "select" in tid:
                        extracted["state_crops"]["dropdown_4x"] = _capture_control_states(
                            page, node["rect_px"], "dropdown_4x", temp_screen
                        )
                        break
                lbls = dom_info["byLabel"]
                if "创造" in lbls:
                    extracted["state_crops"]["segment_unselected_4x"] = _capture_control_states(
                        page, lbls["创造"]["interactive"]["rect_px"], "segment_unselected_4x", temp_screen
                    )
                if "生存" in lbls:
                    extracted["state_crops"]["segment_selected_4x"] = _capture_control_states(
                        page, lbls["生存"]["interactive"]["rect_px"], "segment_selected_4x", temp_screen
                    )

            elif name == "settings_video_4x_pc":
                for node in dom_info["testIdNodes"]:
                    if "slider" in node["testid"].lower():
                        extracted["state_crops"]["slider_4x"] = _capture_control_states(
                            page, node["rect_px"], "slider_4x", temp_screen, pad=6
                        )
                        break

            elif name == "play_worlds_3x_pc":
                lbls = dom_info["byLabel"]
                if "世界 (6)" in lbls:
                    extracted["state_crops"]["tab_selected_3x"] = _capture_control_states(
                        page, lbls["世界 (6)"]["interactive"]["rect_px"], "tab_selected_3x", temp_screen
                    )
                if "Realms" in lbls:
                    extracted["state_crops"]["tab_unselected_3x"] = _capture_control_states(
                        page, lbls["Realms"]["interactive"]["rect_px"], "tab_unselected_3x", temp_screen
                    )

            ctx.close()
        browser.close()

    if temp_screen.exists():
        temp_screen.unlink()

    out_json = OUT_DIR / "extracted_specs.json"
    out_json.write_text(json.dumps(extracted, indent=2, ensure_ascii=False), encoding="utf-8")
    return {
        "out_json": str(out_json),
        "screens_captured": len(extracted["screens"]),
        "state_crop_groups": sorted(extracted["state_crops"].keys()),
        "crop_png_count": sum(1 for _ in CROPS_DIR.glob("*.png")),
    }


if __name__ == "__main__":
    summary = run_extraction()
    print(json.dumps(summary, indent=2, ensure_ascii=False))
    sys.exit(0)
