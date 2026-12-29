# -*- coding: utf-8 -*-
"""Background native state-lock regression and optional visual diagnostics.

1. Diagnostic mode captures unscaled Official `/harness/index.html` (`guiScale=4`, `1920x1020`,
   `inputMethod=2`, `animations=0`) pixel crops across `default / hover / pressed / disabled / selected`
   by dynamically querying each control's exact DOM bounding box at `1920x1020`, and composites
   them onto `t1_5state_matrix_4x_im2_harness_ref.png` at the exact `(4*lx, 4*ly)` coordinates
   of `t1_matrix_board.py`.
2. Resizes the pure-background NetEase 3.11 instance via `SWP_NOACTIVATE` to `(1920, 1020)`
   (`logical = 480.0 x 255.0`, exact `guiScale = 4.0000`), switches to `t1_5state_matrix`,
   and verifies visibility and full-frame stability after applying the native input lock.
   A sheet composed from multiple source regions cannot establish Checkpoint A visual parity.
"""
from __future__ import annotations

import argparse
import io
import json
import sys
import time
from pathlib import Path
from typing import Dict, Tuple
from urllib.parse import quote

from PIL import Image, ImageDraw
from playwright.sync_api import Page, sync_playwright

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT / "tools") not in sys.path:
    sys.path.insert(0, str(REPO_ROOT / "tools"))

from verify_pyreact_pixel import (  # noqa: E402
    DEFAULT_HARNESS_BASE,
    calibrate_background_window,
    capture_background_wgc_png,
    check_latest_client_logs,
    compare_strict_same_res,
    finish_report,
    get_instance_status,
    harness_state,
    run_instance_exec,
    switch_and_measure,
)

CLIENT_W, CLIENT_H = 1920, 1020  # Exact 4.0000x (logical 480.0 x 255.0) on NetEase 3.11!


def _harness_url(route: str) -> str:
    return (
        f"{DEFAULT_HARNESS_BASE}/harness/index.html"
        f"?route={quote(route, safe='')}&locale=zh_CN&guiScale=4&inputMethod=2&animations=0&sound=0"
    )


def _shot(page: Page) -> Image.Image:
    raw = page.screenshot(type="png")
    return Image.open(io.BytesIO(raw)).convert("RGB")


def _crop_states(page: Page, box: Tuple[int, int, int, int]) -> Dict[str, Image.Image]:
    x, y, w, h = box
    cx, cy = x + w * 0.5, y + h * 0.5
    out: Dict[str, Image.Image] = {}

    page.mouse.move(CLIENT_W // 2, 4)
    page.wait_for_timeout(50)
    out["default"] = _shot(page).crop((x, y, x + w, y + h))

    page.mouse.move(cx, cy)
    page.wait_for_timeout(70)
    out["hover"] = _shot(page).crop((x, y, x + w, y + h))

    page.mouse.down()
    page.wait_for_timeout(70)
    out["pressed"] = _shot(page).crop((x, y, x + w, y + h))
    page.mouse.move(CLIENT_W // 2, 4)
    page.mouse.up()
    page.wait_for_timeout(50)
    return out


_LOCATE_JS = r"""
() => {
  function leaf(t) {
    return Array.from(document.querySelectorAll('*')).find(
      e => e.children.length === 0 && (e.textContent || '').trim() === t
    );
  }
  function outerBox(el, minH = 72, maxW = 1300) {
    let cur = el, best = el;
    while (cur && cur !== document.body) {
      const b = cur.getBoundingClientRect();
      const cs = getComputedStyle(cur);
      if (b.height >= minH && b.height <= 140 && b.width <= maxW &&
          (cs.borderTopWidth !== '0px' || cs.backgroundColor !== 'rgba(0, 0, 0, 0)')) {
        best = cur;
      }
      cur = cur.parentElement;
    }
    const r = best.getBoundingClientRect();
    return [Math.round(r.x), Math.round(r.y), Math.round(r.width), Math.round(r.height)];
  }
  function switchThumbBox(labelTxt) {
    const lf = leaf(labelTxt);
    if (!lf) return null;
    let row = lf;
    while (row && row.getBoundingClientRect().width < 900) row = row.parentElement;
    const track = row.querySelector('.vanilla-neutral50-border').getBoundingClientRect();
    const thumb = row.querySelector('.vanilla-secondary-border').getBoundingClientRect();
    const left = Math.round(Math.min(track.left, thumb.left));
    const top = Math.round(Math.min(track.top, thumb.top));
    const right = Math.round(Math.max(track.right, thumb.right));
    const bottom = Math.round(Math.max(track.bottom, thumb.bottom));
    if (right-left !== 120 || bottom-top !== 64 || top < 0 || bottom > innerHeight) {
      throw Error('Unexpected switch bounds for ' + labelTxt);
    }
    return [left, top, right-left, bottom-top];
  }
  const smAdvBox = leaf('高级') ? outerBox(leaf('高级'), 88, 660) : null;
  const smGenBox = smAdvBox ? [smAdvBox[0], smAdvBox[1] - 96, 592, 96] : null;
  const smAdvTrim = smAdvBox ? [smAdvBox[0], smAdvBox[1], 592, 96] : null;
  return {
    play: leaf('游戏') ? outerBox(leaf('游戏')) : null,
    realms: leaf('在 Realms 上开始游戏') ? outerBox(leaf('在 Realms 上开始游戏')) : null,
    copy: leaf('复制种子') ? outerBox(leaf('复制种子')) : null,
    smGen: smGenBox,
    smAdv: smAdvTrim,
    inp: document.querySelector('input') ? outerBox(document.querySelector('input')) : null,
    seg1: leaf('生存') ? outerBox(leaf('生存'), 100, 500) : null,
    swOff: switchThumbBox('隐形盔甲'),
    swDis: switchThumbBox('平坦的世界'),
    swOn: switchThumbBox('显示坐标'),
  };
}
"""


def build_official_harness_5state_sheet(out_png: Path) -> list[dict]:
    """Compose `1920x1020` (`4x`) reference sheet exclusively from 1:1 Official `/harness/` renders."""
    canvas = Image.new("RGB", (CLIENT_W, CLIENT_H), (72, 73, 74))
    draw = ImageDraw.Draw(canvas)
    # Left sidebar frame (0, 24, 160, 231) -> (0, 96, 640, 1020)
    draw.rectangle([0, 96, 639, CLIENT_H - 1], fill=(30, 30, 31))
    draw.rectangle([4, 100, 635, CLIENT_H - 5], fill=(49, 50, 51))
    sources = []

    with sync_playwright() as p:
        browser = p.chromium.launch(channel="msedge", headless=True)
        ctx = browser.new_context(viewport={"width": CLIENT_W, "height": CLIENT_H}, device_scale_factor=1)
        page = ctx.new_page()

        def visit(route):
            url = _harness_url(route)
            page.goto(url, wait_until="networkidle")
            page.wait_for_timeout(350)
            sources.append(harness_state(page, url))

        # 1) /edit-world/world-2/advanced @ 1920x1020 (480x255 logical -> 160 / 320 split!)
        visit("/edit-world/world-2/advanced")
        adv_boxes = page.evaluate(_LOCATE_JS)
        base_adv = _shot(page)

        # Header (0, 0, 1920, 96)
        canvas.paste(base_adv.crop((0, 0, CLIENT_W, 96)), (0, 0))
        # Seed + Copy row (`x=172*4=688, w=296*4=1184, h=96`) pasted at `(172*4=688, 30*4=120)`
        sx, sy, _sw, sh = adv_boxes["inp"]
        cx_b, _cy_b, cw_b, _ch_b = adv_boxes["copy"]
        total_seed_w = (cx_b + cw_b) - sx
        canvas.paste(base_adv.crop((sx, sy, sx + total_seed_w, sy + sh)), (688, 30 * 4))
        # SideMenu Selected 高级 default -> pasted at (4, 220*4=880)
        ax, ay, aw, ah = adv_boxes["smAdv"]
        canvas.paste(base_adv.crop((ax, ay, ax + aw, ay + ah)), (4, 220 * 4))

        play_st = _crop_states(page, tuple(adv_boxes["play"]))
        canvas.paste(play_st["default"], (36, 28 * 4))
        canvas.paste(play_st["hover"], (36, 55 * 4))
        canvas.paste(play_st["pressed"], (36, 82 * 4))

        realms_st = _crop_states(page, tuple(adv_boxes["realms"]))
        canvas.paste(realms_st["default"], (36, 110 * 4))
        canvas.paste(realms_st["hover"], (36, 137 * 4))
        canvas.paste(realms_st["pressed"], (36, 164 * 4))

        sm_gen_st = _crop_states(page, tuple(adv_boxes["smGen"]))
        canvas.paste(sm_gen_st["hover"], (4, 194 * 4))

        copy_st = _crop_states(page, tuple(adv_boxes["copy"]))
        canvas.paste(copy_st["default"], (688 + 0, 176 * 4))
        canvas.paste(copy_st["hover"], (688 + 325, 176 * 4))
        canvas.paste(copy_st["pressed"], (688 + 650, 176 * 4))

        sw_off = _crop_states(page, tuple(adv_boxes["swOff"]))
        dx, dy, dw, dh = adv_boxes["swDis"]
        sw_dis = base_adv.crop((dx, dy, dx + dw, dy + dh))
        sw_on = _crop_states(page, tuple(adv_boxes["swOn"]))
        for idx, crop in enumerate((
            sw_off["default"], sw_off["hover"], sw_off["pressed"],
            sw_dis,
            sw_on["default"], sw_on["hover"], sw_on["pressed"],
        )):
            canvas.paste(crop, (688 + idx * 141, 154 * 4))

        # 2) /edit-world/world-2/general @ 1920x1020
        visit("/edit-world/world-2/general")
        gen_boxes = page.evaluate(_LOCATE_JS)
        base_gen = _shot(page)
        ix, iy, iw, ih = gen_boxes["inp"]
        canvas.paste(base_gen.crop((ix, iy, ix + iw, iy + ih)), (688, 59 * 4))

        # Hover over first segment '生存' and crop entire `1184x120` SegmentedControl
        s1x, s1y, s1w, s1h = gen_boxes["seg1"]
        page.mouse.move(s1x + s1w * 0.5, s1y + s1h * 0.5)
        page.wait_for_timeout(70)
        canvas.paste(_shot(page).crop((ix, s1y, ix + iw, s1y + 120)), (688, 88 * 4))

        # 2b) /create-new-world/advanced @ 1920x1020: genuine full-width 1184x100 Dropdown ('8 个区块')
        visit("/create-new-world/advanced")
        dd_box = page.evaluate(
            """() => {
              const lf = Array.from(document.querySelectorAll('*')).find(
                e => e.children.length === 0 && (e.textContent || '').trim() === '8 个区块'
              );
              if (lf) lf.scrollIntoView({block: 'center'});
              let cur = lf, best = lf;
              while (cur && cur !== document.body) {
                const b = cur.getBoundingClientRect();
                if (b.height >= 90 && b.height <= 120 && b.width >= 1140 && b.width <= 1220) {
                  best = cur;
                  break;
                }
                cur = cur.parentElement;
              }
              const r = best.getBoundingClientRect();
              return [Math.round(r.x), Math.round(r.y), Math.round(r.width), Math.round(r.height)];
            }"""
        )
        page.wait_for_timeout(120)
        dd_st = _crop_states(page, tuple(dd_box))
        canvas.paste(dd_st["hover"], (688, 123 * 4))

        # 3) /oreui-settings/accessibility @ 1920x1020 (top): 100% Green Slider + 3D Thumb
        visit("/oreui-settings/accessibility")
        sl_y = page.evaluate(
            """() => {
              const lf = Array.from(document.querySelectorAll('*')).find(
                e => e.children.length === 0 && (e.textContent || '').trim() === '文本转语音'
              );
              let row = lf;
              while (row && row.getBoundingClientRect().height < 140) row = row.parentElement;
              const thumb = Array.from(row.querySelectorAll('*')).find(e => {
                const b = e.getBoundingClientRect();
                return Math.abs(b.width - 64) <= 8 && Math.abs(b.height - 64) <= 8;
              });
              return thumb ? Math.round(thumb.getBoundingClientRect().y) : (Math.round(row.getBoundingClientRect().bottom) - 88);
            }"""
        )
        base_acc = _shot(page)
        canvas.paste(base_acc.crop((688, sl_y, 688 + 1184, sl_y + 64)), (688, 208 * 4))

        ctx.close()
        browser.close()

    out_png.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out_png, format="PNG")
    return sources


def check_preview_lock(args, status: dict, initial_png: Path) -> dict:
    """Reapplying the input lock resets any still-interactive native button to default."""
    probe = args.out_dir / "_check_preview_lock.py"
    probe.write_text(
        """# -*- coding: utf-8 -*-
import pyreact.host as host
screen = host._ACTIVE_HOST[0]
states = ('default', 'hover', 'pressed')
previews = []
for path, record in sorted(screen._ore_press_states.items()):
    target = record['visual_state']
    if target not in states:
        continue
    button = screen.GetBaseUIControl(path).asButton()
    button.SetTouchEnable(False)
    previews.append((path, target))
screen.UpdateScreen(True)
_result = []
for path, target in previews:
    visible = [s for s in states if screen.GetBaseUIControl(path + '/' + s).GetVisible()]
    _result.append(dict(path=path, target=target, visible=visible))
""", encoding="utf-8")
    nodes = json.loads(run_instance_exec(args.session, args.owner, ["mcdk.py", "exec", str(probe)]))
    after = initial_png.with_name(initial_png.stem + "_relock.png")
    capture = capture_background_wgc_png(status, after)
    diff = compare_strict_same_res(after, initial_png)
    counts = {state: sum(node["target"] == state for node in nodes) for state in ("hover", "pressed")}
    stable = all(node["visible"] == [node["target"]] for node in nodes)
    return {
        "nodes": nodes,
        "counts": counts,
        "capture": capture,
        "different_pixels": diff["different_pixels"],
        "passed": counts == {"hover": 8, "pressed": 5} and stable
                  and capture["foreground_unchanged"] and diff["pixel_pass"],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Native fixed-preview lock regression")
    parser.add_argument("--session", required=True)
    parser.add_argument("--owner", default="oreui-v2")
    parser.add_argument("--out-dir", type=Path, default=REPO_ROOT / ".runtime" / "wave2_t1_matrix")
    parser.add_argument("--reload-jsonui", action="store_true", help="Pop UI & reload_game for OreUI.json/skin edits")
    parser.add_argument("--skip-ref", action="store_true", help="Reuse existing reference for diagnostics only")
    parser.add_argument("--diagnostics", action="store_true", help="Also compose a diagnostic contact sheet")
    args = parser.parse_args()

    args.out_dir.mkdir(parents=True, exist_ok=True)
    ref_png = args.out_dir / "t1_5state_matrix_4x_im2_harness_ref.png"
    if args.skip_ref and not ref_png.is_file():
        parser.error("--skip-ref requires an existing reference PNG")
    sources = build_official_harness_5state_sheet(ref_png) if args.diagnostics and not args.skip_ref else []

    if args.reload_jsonui:
        # Cleanly close active Pyreact screen BEFORE reload_game so old ScreenNode never ticks with navigator=None!
        pre_close = args.out_dir / "_pre_close_nav.py"
        pre_close.write_text(
            "import mod.client.extraClientApi as clientApi\n"
            "import pyreact\n"
            "try:\n"
            "    pyreact.navigator.close()\n"
            "except Exception:\n"
            "    pass\n"
            "clientApi.PopTopUI()\n"
            "_result = 'closed'\n",
            encoding="ascii",
        )
        try:
            run_instance_exec(args.session, args.owner, ["mcdk.py", "exec", str(pre_close)])
        except Exception:
            pass
        time.sleep(0.3)
        run_instance_exec(args.session, args.owner, ["mcdk.py", "call", "reload_game"], timeout=60)
        # Wait for AppReady after reload_game
        ready_probe = args.out_dir / "_wait_ready.py"
        ready_probe.write_text(
            "import json\n"
            "from oreui_showcase import client_system\n"
            "_result = json.dumps({'sys': client_system.get_showcase_system() is not None, 'm': client_system.get_screen_metrics()})\n",
            encoding="ascii",
        )
        t_end = time.time() + 35.0
        while time.time() < t_end:
            try:
                raw_r = run_instance_exec(args.session, args.owner, ["mcdk.py", "exec", str(ready_probe)])
                pr_r = json.loads(json.loads(raw_r)) if raw_r.startswith('"') else json.loads(raw_r)
                if pr_r.get("sys") and (pr_r.get("m") or {}).get("safe_size") is not None:
                    break
            except Exception:
                pass
            time.sleep(1.0)
        else:
            raise RuntimeError("Timed out waiting for AppReady after reload_game")

    status = get_instance_status(args.session, args.owner)
    win_cal = calibrate_background_window(status, (CLIENT_W, CLIENT_H))

    marker = f"OREUI_T1_MATRIX_{int(time.time() * 1000)}"
    probe_file = args.out_dir / "_switch_t1_matrix.py"
    probe_file.write_text(
        "import json, sys\n"
        "import mod.client.extraClientApi as clientApi\n"
        "import pyreact\n"
        f"print('[{marker}]')\n"
        "for _k in [k for k in list(sys.modules.keys()) if k == 'oreui' or k.startswith('oreui.') or k.startswith('oreui_showcase.t1_') or k == 'oreui_showcase.boards']:\n"
        "    sys.modules.pop(_k, None)\n"
        "import oreui\n"
        "oreui.configure_pyreact(pyreact)\n"
        "from oreui.core import set_animations_enabled, set_input_mode, set_oracle_mode\n"
        "from oreui_showcase import boards, client_system\n"
        "client_system.build_board = boards.build_board\n"
        "clientApi.HideHudGUI(True)\n"
        "set_input_mode(2)\n"
        "set_animations_enabled(False)\n"
        "set_oracle_mode(True, (49/255.0, 50/255.0, 51/255.0, 1.0))\n"
        "res = client_system.show_board('t1_5state_matrix')\n"
        "metrics = client_system.get_screen_metrics()\n"
        "_result = json.dumps({'switch': res, 'metrics': metrics})\n",
        encoding="ascii",
    )

    metrics, scale = switch_and_measure(
        args.session, args.owner, probe_file, "t1_5state_matrix", (CLIENT_W, CLIENT_H), 4,
    )

    actual_png = args.out_dir / "t1_5state_matrix_4x_im2_netease311.png"
    cap = capture_background_wgc_png(status, actual_png)
    if (cap["width"], cap["height"]) != (CLIENT_W, CLIENT_H):
        raise RuntimeError(f"Unexpected matrix capture size: {cap}")
    preview_lock = check_preview_lock(args, status, actual_png)
    log_audit = check_latest_client_logs(args.session, args.owner, since_marker=marker)
    report = {
        "board": "t1_5state_matrix",
        "scope": "fixed_preview_lock",
        "measured_gui_scale": scale,
        "preview_lock": preview_lock,
        "window_calibration": win_cal,
        "metrics": metrics,
        "log_audit": log_audit,
        "capture": cap,
    }
    if args.diagnostics or args.skip_ref:
        report["diagnostics"] = diagnostic_sheet(args, actual_png, ref_png, sources)
    return finish_report(report, actual_png.with_suffix(".json"))


def diagnostic_sheet(args, actual_png, ref_png, sources):
    diff_png = args.out_dir / "t1_5state_matrix_4x_im2_diff_3up.png"
    diff = compare_strict_same_res(actual_png, ref_png, diff_png)

    # Preserve coordinates and metrics for investigation only.
    import numpy as np
    ref_im = Image.open(ref_png).convert("RGBA")
    act_im = Image.open(actual_png).convert("RGBA")
    ra, aa = np.asarray(ref_im), np.asarray(act_im)
    regions = [
        ("Header Right Social", (1580, 0, 1920, 96)),
        ("Header Title", (800, 0, 1120, 96)),
        ("Play 3-state", (32, 108, 608, 430)),
        ("Realms 3-state", (32, 436, 608, 760)),
        ("Inputs ReadOnly+Editable", (680, 116, 1880, 340)),
        ("Segmented + Dropdown", (680, 348, 1880, 600)),
        ("Switches 7-state + Copy 3-state", (680, 610, 1680, 810)),
        ("Slider 100%", (680, 828, 1880, 900)),
    ]
    for index in range(7):
        left = 688 + index * 141
        regions.append((f"Switch {index + 1}", (left, 616, left + 120, 680)))
    per_region = {}
    for label, (x0, y0, x1, y1) in regions:
        r_s = ra[y0:y1, x0:x1]
        a_s = aa[y0:y1, x0:x1]
        d_s = np.abs(r_s.astype(int) - a_s.astype(int)).max(axis=2)
        per_region[label] = {
            "different_pixels": int(np.count_nonzero(d_s)),
            "exact0_pct": round(100.0 * float((d_s == 0).mean()), 2),
            "tol12_pct": round(100.0 * float((d_s <= 12).mean()), 2),
            "mae": round(float(d_s.mean()), 2),
        }
        w, h = x1 - x0, y1 - y0
        slug = label.lower().replace(" ", "_").replace("+", "_").replace("-", "_")
        z_im = Image.new("RGB", (w, h * 2 + 4), (255, 0, 255))
        z_im.paste(ref_im.crop((x0, y0, x1, y1)), (0, 0))
        z_im.paste(act_im.crop((x0, y0, x1, y1)), (0, h + 4))
        z_im.save(args.out_dir / f"zoom_{slug}.png")

    return {
        "harness_sources": sources,
        "reference_reused": args.skip_ref,
        "different_pixels": diff["different_pixels"],
        "per_region": per_region,
    }


if __name__ == "__main__":
    sys.exit(main())
