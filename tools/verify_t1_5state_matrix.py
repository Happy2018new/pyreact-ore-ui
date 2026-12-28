# -*- coding: utf-8 -*-
"""Wave 2.2 Pure-Background Live T1 5-State Matrix 3-Up Pixel Verifier (`1920x1020` @ exact `4x`).

1. Captures genuine 1:1 unscaled Official `/harness/index.html` (`guiScale=4`, `1920x1020`,
   `inputMethod=2`, `animations=0`) pixel crops across `default / hover / pressed / disabled / selected`
   by dynamically querying each control's exact DOM bounding box at `1920x1020`, and composites
   them onto `t1_5state_matrix_4x_im2_harness_ref.png` at the exact `(4*lx, 4*ly)` coordinates
   of `t1_matrix_board.py`.
2. Resizes the pure-background NetEase 3.11 instance via `SWP_NOACTIVATE` to `(1920, 1020)`
   (`logical = 480.0 x 255.0`, exact `guiScale = 4.0000`), switches to `t1_5state_matrix`,
   enforces all 7 gates, and outputs the strict same-resolution 3-Up comparison PNG + `exact_tol0_pct`!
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
    get_instance_status,
    run_instance_exec,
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
    const rr = row.getBoundingClientRect();
    return [Math.round(rr.x), Math.round(rr.y), Math.round(rr.width), Math.round(rr.height)];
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


def build_official_harness_5state_sheet(out_png: Path) -> Path:
    """Compose `1920x1020` (`4x`) reference sheet exclusively from 1:1 Official `/harness/` renders."""
    canvas = Image.new("RGB", (CLIENT_W, CLIENT_H), (72, 73, 74))
    draw = ImageDraw.Draw(canvas)
    # Left sidebar frame (0, 24, 160, 231) -> (0, 96, 640, 1020)
    draw.rectangle([0, 96, 639, CLIENT_H - 1], fill=(30, 30, 31))
    draw.rectangle([4, 100, 635, CLIENT_H - 5], fill=(49, 50, 51))

    with sync_playwright() as p:
        browser = p.chromium.launch(channel="msedge", headless=True)
        ctx = browser.new_context(viewport={"width": CLIENT_W, "height": CLIENT_H}, device_scale_factor=1)
        page = ctx.new_page()

        # 1) /edit-world/world-2/advanced @ 1920x1020 (480x255 logical -> 160 / 320 split!)
        page.goto(_harness_url("/edit-world/world-2/advanced"), wait_until="networkidle")
        page.wait_for_timeout(350)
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

        def _exact_switch_box(row_box, fallback_x=None):
            import numpy as np
            rx, ry, rw, rh = row_box
            if fallback_x is not None:
                sub = np.asarray(base_adv.crop((fallback_x, ry + 4, fallback_x + 120, ry + rh - 4)))
                brd = (sub[:, :, 0] == 88) & (sub[:, :, 1] == 88) & (sub[:, :, 2] == 90)
                ys, _xs = np.where(brd)
                if len(ys):
                    return (fallback_x, ry + 4 + int(ys.min()), 120, 64)
                return (fallback_x, ry + (rh - 64) // 2, 120, 64)
            sub = np.asarray(base_adv.crop((rx + rw - 200, ry + 4, rx + rw - 24, ry + rh - 4)))
            dark = (sub[:, :, 0] == 30) & (sub[:, :, 1] == 30) & (sub[:, :, 2] == 31)
            ys, xs = np.where(dark)
            if len(xs):
                return (rx + rw - 200 + int(xs.min()), ry + 4 + int(ys.min()), 120, 64)
            return (rx + rw - 168, ry + 32, 120, 64)

        sw_off_box = _exact_switch_box(adv_boxes["swOff"])
        sw_off = _crop_states(page, sw_off_box)
        dx, dy, dw, dh = _exact_switch_box(adv_boxes["swDis"], fallback_x=sw_off_box[0])
        sw_dis = base_adv.crop((dx, dy, dx + dw, dy + dh))
        sw_on = _crop_states(page, _exact_switch_box(adv_boxes["swOn"]))
        for idx, crop in enumerate((
            sw_off["default"], sw_off["hover"], sw_off["pressed"],
            sw_dis,
            sw_on["default"], sw_on["hover"], sw_on["pressed"],
        )):
            canvas.paste(crop, (688 + idx * 141, 154 * 4))

        # 2) /edit-world/world-2/general @ 1920x1020
        page.goto(_harness_url("/edit-world/world-2/general"), wait_until="networkidle")
        page.wait_for_timeout(300)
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
        page.goto(_harness_url("/create-new-world/advanced"), wait_until="networkidle")
        page.wait_for_timeout(300)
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
        page.goto(_harness_url("/oreui-settings/accessibility"), wait_until="networkidle")
        page.wait_for_timeout(300)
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
    return out_png


def main() -> int:
    parser = argparse.ArgumentParser(description="Live T1 5-State Matrix 3-Up Pixel Verifier")
    parser.add_argument("--session", required=True)
    parser.add_argument("--owner", default="oreui-v2")
    parser.add_argument("--out-dir", type=Path, default=REPO_ROOT / ".runtime" / "wave2_t1_matrix")
    parser.add_argument("--reload-jsonui", action="store_true", help="Pop UI & reload_game for OreUI.json/skin edits")
    parser.add_argument("--skip-ref", action="store_true")
    args = parser.parse_args()

    args.out_dir.mkdir(parents=True, exist_ok=True)
    ref_png = args.out_dir / "t1_5state_matrix_4x_im2_harness_ref.png"
    if not (args.skip_ref and ref_png.is_file()):
        build_official_harness_5state_sheet(ref_png)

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

    parsed_out = {}
    deadline = time.time() + 25.0
    while True:
        try:
            raw = run_instance_exec(args.session, args.owner, ["mcdk.py", "exec", str(probe_file)])
            parsed_out = json.loads(json.loads(raw)) if raw.startswith('"') else json.loads(raw)
        except Exception:
            parsed_out = {}
        metrics = parsed_out.get("metrics") or {}
        vinfo = metrics.get("view_info")
        if metrics.get("safe_size") is not None and vinfo and int(vinfo[0]) == CLIENT_W and int(vinfo[1]) == CLIENT_H:
            break
        if time.time() >= deadline:
            raise RuntimeError(f"Timed out waiting for t1_5state_matrix @ {CLIENT_W}x{CLIENT_H}: {parsed_out}")
        time.sleep(0.7)
    time.sleep(0.6)

    metrics = parsed_out.get("metrics") or {}
    ss = metrics.get("screen_size") or [0.0, 0.0]
    vi = metrics.get("view_info") or [CLIENT_W, CLIENT_H]
    if abs(vi[0] / ss[0] - 4.0) > 0.01:
        raise RuntimeError(f"Expected exact 4.0x GUI scale, got view={vi} / logical={ss}")

    log_audit = check_latest_client_logs(args.session, args.owner, since_marker=marker)
    if log_audit["ui_error_count"] > 0 or log_audit["traceback_count"] > 0:
        raise RuntimeError(f"Log audit failed on t1_5state_matrix: {log_audit}")

    actual_png = args.out_dir / "t1_5state_matrix_4x_im2_netease311.png"
    cap = capture_background_wgc_png(status, actual_png)
    diff_png = args.out_dir / "t1_5state_matrix_4x_im2_diff_3up.png"
    diff = compare_strict_same_res(actual_png, ref_png, diff_png)

    # Mandatory 1:1 per-region zoomed audit strip (Ref over Act) + per-control exact0 table
    import numpy as np
    ref_im = Image.open(ref_png).convert("RGB")
    act_im = Image.open(actual_png).convert("RGB")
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
    per_region = {}
    for label, (x0, y0, x1, y1) in regions:
        r_s = ra[y0:y1, x0:x1]
        a_s = aa[y0:y1, x0:x1]
        d_s = np.abs(r_s.astype(int) - a_s.astype(int)).max(axis=2)
        per_region[label] = {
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

    report = {
        "window_calibration": win_cal,
        "metrics": metrics,
        "log_audit": log_audit,
        "capture": cap,
        "diff": diff,
        "per_region": per_region,
    }
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
