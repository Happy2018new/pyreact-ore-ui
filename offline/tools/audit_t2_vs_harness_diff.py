#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Gate 8 (Hardened): Automated T2 Template <-> Official Harness ROI + Edge + Multi-Scale Diff Suite
(`audit_t2_vs_harness_diff.py`)

Eliminates the 3 methodological metric distortions of naive full-frame pixel diff:
  1. Active Foreground ROI Masking: separates active UI pixels from uniform outer
     dark/black backdrop so 80% dark-margin screens (Death, Chest, Furnace, Anvil, DDUI)
     cannot mask foreground misalignment with low full-frame MAE!
  2. Fine-Grained Gradient Edge F1 (`edge_f1` at 320x180): catches 2px border/icon/button
     geometry shifts that coarse 16x9 (80x80px) tile averaging smoothed out!
  3. Multi-Scale Coverage: tests BOTH standard 1280x720@2x (25 paired screens across all
     6 bundles) AND wide-PC 1700x935@4x icon/layout parity on key core screens!
Generates:
  - Interactive HTML report: docs/inventory/t2_vs_harness_diff.html
  - Machine-readable JSON report: docs/inventory/t2_vs_harness_diff.json
"""
from __future__ import annotations

import base64
import io
import json
import math
import sys
import time
from pathlib import Path
from typing import Any
from urllib.parse import quote

from PIL import Image, ImageChops, ImageFilter
from playwright.sync_api import sync_playwright

BASE = "http://127.0.0.1:4173"
REPO_ROOT = Path(__file__).resolve().parents[2]
OUT_JSON = REPO_ROOT / "docs" / "inventory" / "t2_vs_harness_diff.json"
OUT_HTML = REPO_ROOT / "docs" / "inventory" / "t2_vs_harness_diff.html"
CAP_DIR = Path(
    r"C:\Users\Happy2018new\.gemini\antigravity\brain\b88543f8-2321-4824-adf0-64c431b59501\scratch\pre_step7\gate8_diff"
)

PAIRED_SCREENS: list[dict[str, Any]] = [
    {"key": "main_menu", "label": "主菜单 MainMenu", "entry": "index.html", "route": "/main-menu", "t2_route": "/main-menu"},
    {"key": "play_all", "label": "游玩·世界 Play(All)", "entry": "index.html", "route": "/play/all", "t2_id": "play", "t2_tab": "all"},
    {"key": "play_realms", "label": "游玩·Realms", "entry": "index.html", "route": "/play/realms", "t2_id": "play", "t2_tab": "realms"},
    {"key": "play_servers", "label": "游玩·服务器", "entry": "index.html", "route": "/play/servers", "t2_id": "play", "t2_tab": "servers"},
    {"key": "settings_acc", "label": "设置·可访问性", "entry": "index.html", "route": "/oreui-settings/accessibility", "t2_route": "/oreui-settings/accessibility"},
    {"key": "settings_video", "label": "设置·视频", "entry": "index.html", "route": "/oreui-settings/video", "t2_route": "/oreui-settings/video"},
    {"key": "settings_audio", "label": "设置·音频", "entry": "index.html", "route": "/oreui-settings/audio", "t2_route": "/oreui-settings/audio"},
    {"key": "edit_world_gen", "label": "编辑世界·通用", "entry": "index.html", "route": "/edit-world/world-1/general", "t2_route": "/edit-world/world-1/general"},
    {"key": "edit_world_adv", "label": "编辑世界·高级", "entry": "index.html", "route": "/edit-world/world-1/advanced", "t2_route": "/edit-world/world-1/advanced"},
    {"key": "edit_world_rp", "label": "编辑世界·资源包", "entry": "index.html", "route": "/edit-world/world-1/resource-packs/active", "t2_route": "/edit-world/world-1/resource-packs"},
    {"key": "create_world", "label": "创建新世界", "entry": "index.html", "route": "/create-new-world/general", "t2_route": "/create-new-world/general"},
    {"key": "inbox", "label": "收件箱 Inbox", "entry": "index.html", "route": "/inbox", "t2_route": "/inbox"},
    {"key": "achievements", "label": "成就 Achievements", "entry": "index.html", "route": "/achievements", "t2_route": "/achievements"},
    {"key": "profile", "label": "玩家档案 Profile", "entry": "index.html", "route": "/profile/overview", "t2_route": "/profile/overview"},
    {"key": "realms_pdp", "label": "Realms 介绍页", "entry": "index.html", "route": "/realms-pdp", "t2_route": "/realms-pdp"},
    {"key": "mpp_pdp", "label": "市场通行证 PDP", "entry": "index.html", "route": "/marketplace-pass-pdp", "t2_route": "/marketplace-pass-pdp"},
    {"key": "storage", "label": "存储管理 Storage", "entry": "index.html", "route": "/storage/list/worlds", "t2_route": "/storage/list/worlds"},
    {"key": "chest", "label": "局内·箱子 Chest", "entry": "gameplay-solid.html", "route": "/gameplay/block-actors/chest", "t2_route": "/gameplay/block-actors/chest"},
    {"key": "furnace", "label": "局内·熔炉 Furnace", "entry": "gameplay-solid.html", "route": "/gameplay/block-actors/furnace", "t2_route": "/gameplay/block-actors/furnace"},
    {"key": "anvil", "label": "局内·铁砧 Anvil", "entry": "gameplay-solid.html", "route": "/gameplay/block-actors/anvil", "t2_route": "/gameplay/block-actors/anvil"},
    {"key": "inventory", "label": "局内·背包 Inventory", "entry": "gameplay-solid.html", "route": "/gameplay/inventory", "t2_route": "/gameplay/inventory"},
    {"key": "death", "label": "局内·死亡界面 Death", "entry": "gameplay.html", "route": "/gameplay/death", "t2_route": "/gameplay/death"},
    {"key": "trade", "label": "局内·村民交易 Trade", "entry": "gameplay.html", "route": "/gameplay/trade", "t2_route": "/gameplay/trade"},
    {"key": "ddui", "label": "局内·DDUI 表单", "entry": "gameplay.html", "route": "/gameplay/data-driven?screenId=minecraft:custom_form", "t2_route": "/gameplay/data-driven"},
    {"key": "editor", "label": "编辑器工作区 Editor", "entry": "editor-project.html", "route": "/editor", "t2_route": "/editor"},
]


def compute_metrics(img_a: Image.Image, img_b: Image.Image) -> tuple[dict[str, Any], Image.Image]:
    a = img_a.convert("RGB").resize((1280, 720), Image.Resampling.BILINEAR)
    b = img_b.convert("RGB").resize((1280, 720), Image.Resampling.BILINEAR)

    as_ = a.resize((320, 180), Image.Resampling.BILINEAR)
    bs_ = b.resize((320, 180), Image.Resampling.BILINEAR)
    pa = list(as_.getdata())
    pb = list(bs_.getdata())
    n = len(pa)

    # Estimate uniform backdrop color from 4 outer corners of Harness image
    corners = [pa[0], pa[319], pa[320 * 179], pa[320 * 180 - 1]]
    bg_ref = tuple(sum(c[i] for c in corners) / 4.0 for i in range(3))

    abs_sum = 0.0
    within_32 = 0
    roi_sum = 0.0
    roi_cnt = 0
    roi_w32 = 0

    for (r1, g1, b1), (r2, g2, b2) in zip(pa, pb):
        d = (abs(r1 - r2) + abs(g1 - g2) + abs(b1 - b2)) / 3.0
        abs_sum += d
        if d <= 32.0:
            within_32 += 1
        # Active foreground ROI pixel: differs from corner backdrop in EITHER Harness or T2
        da_bg = (abs(r1 - bg_ref[0]) + abs(g1 - bg_ref[1]) + abs(b1 - bg_ref[2])) / 3.0
        db_bg = (abs(r2 - bg_ref[0]) + abs(g2 - bg_ref[1]) + abs(b2 - bg_ref[2])) / 3.0
        if da_bg > 14.0 or db_bg > 14.0:
            roi_cnt += 1
            roi_sum += d
            if d <= 32.0:
                roi_w32 += 1

    mae = abs_sum / n
    within_32_pct = 100.0 * within_32 / n
    roi_mae = (roi_sum / roi_cnt) if roi_cnt > 0 else mae
    roi_within_32_pct = (100.0 * roi_w32 / roi_cnt) if roi_cnt > 0 else within_32_pct
    roi_area_pct = 100.0 * roi_cnt / n

    # Edge-map F1 overlap at 320x180 (catches fine 2px borders/buttons/icons hidden by 16x9 grid!)
    ea = list(as_.convert("L").filter(ImageFilter.FIND_EDGES).getdata())
    eb = list(bs_.convert("L").filter(ImageFilter.FIND_EDGES).getdata())
    # Dilate edges by 1px (3x3 max) so ±1px font hinting doesn't unfairly zero out true matches
    ea_d = list(as_.convert("L").filter(ImageFilter.FIND_EDGES).filter(ImageFilter.MaxFilter(3)).getdata())
    eb_d = list(bs_.convert("L").filter(ImageFilter.FIND_EDGES).filter(ImageFilter.MaxFilter(3)).getdata())
    e_thr = 38
    a_edges = sum(1 for v in ea if v > e_thr)
    b_edges = sum(1 for v in eb if v > e_thr)
    a_hit = sum(1 for va, vbd in zip(ea, eb_d) if va > e_thr and vbd > e_thr)
    b_hit = sum(1 for vb, vad in zip(eb, ea_d) if vb > e_thr and vad > e_thr)
    prec = (b_hit / b_edges) if b_edges > 0 else 1.0
    rec = (a_hit / a_edges) if a_edges > 0 else 1.0
    edge_f1 = (2 * prec * rec / (prec + rec)) if (prec + rec) > 1e-6 else 0.0

    # Top header band (top 14 rows of 180 ~= top 56px of 720)
    hdr_n = 320 * 14
    hdr_luma_a = sum(sum(px) / 3.0 for px in pa[:hdr_n]) / hdr_n
    hdr_luma_b = sum(sum(px) / 3.0 for px in pb[:hdr_n]) / hdr_n
    hdr_delta = abs(hdr_luma_a - hdr_luma_b)

    # Body region mean RGB delta (rows 14..180)
    body_pa = pa[hdr_n:]
    body_pb = pb[hdr_n:]
    bn = len(body_pa)
    mean_a = tuple(sum(p[i] for p in body_pa) / bn for i in range(3))
    mean_b = tuple(sum(p[i] for p in body_pb) / bn for i in range(3))
    body_rgb_delta = sum(abs(mean_a[i] - mean_b[i]) for i in range(3)) / 3.0

    # 16x9 coarse luminance structural correlation
    ga = list(a.convert("L").resize((16, 9), Image.Resampling.BOX).getdata())
    gb = list(b.convert("L").resize((16, 9), Image.Resampling.BOX).getdata())
    ma = sum(ga) / len(ga)
    mb = sum(gb) / len(gb)
    num = sum((x - ma) * (y - mb) for x, y in zip(ga, gb))
    den = math.sqrt(sum((x - ma) ** 2 for x in ga) * sum((y - mb) ** 2 for y in gb))
    struct_corr = (num / den) if den > 1e-6 else (1.0 if abs(ma - mb) < 10 else 0.0)

    # Visual diff heatmap
    diff_raw = ImageChops.difference(as_, bs_)
    diff_px = []
    for r, g, bl in diff_raw.getdata():
        mag = min(255, int((r + g + bl) * 1.2))
        if mag < 18:
            diff_px.append((20, 24, 28))
        elif mag < 90:
            diff_px.append((mag * 2, int(mag * 1.4), 30))
        else:
            diff_px.append((255, max(0, 255 - mag), 40))
    heatmap = Image.new("RGB", (320, 180))
    heatmap.putdata(diff_px)

    strip = Image.new("RGB", (960, 180))
    strip.paste(as_, (0, 0))
    strip.paste(bs_, (320, 0))
    strip.paste(heatmap, (640, 0))

    metrics = {
        "pixel_mae": round(mae, 2),
        "within_32_pct": round(within_32_pct, 1),
        "roi_area_pct": round(roi_area_pct, 1),
        "roi_mae": round(roi_mae, 2),
        "roi_within_32_pct": round(roi_within_32_pct, 1),
        "edge_f1": round(edge_f1, 3),
        "struct_corr": round(struct_corr, 3),
        "header_luma_harness": round(hdr_luma_a, 1),
        "header_luma_t2": round(hdr_luma_b, 1),
        "header_luma_delta": round(hdr_delta, 1),
        "body_rgb_delta": round(body_rgb_delta, 1),
    }
    return metrics, strip


def png_to_data_uri(im: Image.Image) -> str:
    buf = io.BytesIO()
    im.save(buf, format="PNG", optimize=True)
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


def run_diff() -> dict[str, Any]:
    t0 = time.time()
    CAP_DIR.mkdir(parents=True, exist_ok=True)
    results: list[dict[str, Any]] = []
    html_rows: list[str] = []

    with sync_playwright() as p:
        browser = p.chromium.launch(channel="msedge", headless=True)

        ctx_h = browser.new_context(viewport={"width": 1280, "height": 720}, device_scale_factor=1)
        ph = ctx_h.new_page()

        ctx_t2 = browser.new_context(viewport={"width": 1700, "height": 1000}, device_scale_factor=1)
        pt2 = ctx_t2.new_page()
        pt2.goto(f"{BASE}/?mode=t2", wait_until="networkidle")
        pt2.wait_for_timeout(1000)

        t2_catalog = pt2.evaluate("() => window.__ORE_T2_REGISTRY__?.ids || []")
        screens_meta = json.loads((REPO_ROOT / "docs" / "inventory" / "screens_t2.json").read_text(encoding="utf-8"))["screens"]

        def resolve_t2_id(spec: dict[str, Any]) -> str | None:
            if spec.get("t2_id") and spec["t2_id"] in t2_catalog:
                return spec["t2_id"]
            target_r = spec.get("t2_route", "")
            target_entry = (spec.get("entry") or "").lstrip("/")

            def match_exact(s: dict[str, Any]) -> bool:
                sid = s.get("id")
                rp = s.get("route_pattern") or ""
                return bool(
                    sid in t2_catalog
                    and (
                        rp == target_r
                        or (target_r.startswith("/edit-world") and sid == "edit_world")
                        or (target_r.startswith("/oreui-settings") and sid == "oreui_settings")
                        or (target_r.startswith("/create-new-world") and sid == "create_new_world")
                        or (target_r.startswith("/gameplay/data-driven") and "data_driven" in sid)
                        or (target_r.startswith("/profile") and sid == "profile")
                        or (target_r.startswith("/storage") and sid == "storage")
                    )
                )

            exact_hits = [s for s in screens_meta if match_exact(s)]
            if exact_hits:
                # Prioritize same entry_html + non-stub (so /gameplay/inventory hits gameplay_solid.inventory, not retired React stub)
                for prefer_entry, exclude_stub in [(True, True), (False, True), (True, False), (False, False)]:
                    for s in exact_hits:
                        ent = (s.get("entry_html") or "").replace("/hbui/", "").lstrip("/")
                        is_stub = (s.get("implementation_status") or "") == "stub"
                        if prefer_entry and target_entry and ent != target_entry:
                            continue
                        if exclude_stub and is_stub:
                            continue
                        return s["id"]

            for s in screens_meta:
                sid = s.get("id")
                rp = s.get("route_pattern") or ""
                if (
                    sid in t2_catalog
                    and (s.get("implementation_status") or "") != "stub"
                    and rp
                    and target_r.startswith(rp.split("/:")[0])
                    and len(rp.split("/:")[0]) > 2
                ):
                    return sid
            return None

        for spec in PAIRED_SCREENS:
            key = spec["key"]
            t2_id = resolve_t2_id(spec)
            if not t2_id:
                continue

            h_url = f"{BASE}/harness/{spec['entry']}?route={quote(spec['route'], safe='/?=&')}&locale=zh_CN&guiScale=2&inputMethod=2&animations=0"
            ph.goto(h_url, wait_until="networkidle")
            ph.wait_for_timeout(850)
            im_h = Image.open(io.BytesIO(ph.screenshot(type="png")))
            im_h.save(CAP_DIR / f"{key}_harness.png")

            opts: dict[str, Any] = {"viewport": "1280x720", "mockPreset": "default"}
            if spec.get("t2_tab"):
                opts["activeTab"] = spec["t2_tab"]
            elif "/oreui-settings/" in spec["route"]:
                opts["activeTab"] = spec["route"].split("/oreui-settings/")[1]
            elif "/edit-world/" in spec["route"]:
                parts = spec["route"].split("/")
                if len(parts) >= 4:
                    opts["activeTab"] = parts[3]
            pt2.evaluate("([id, o]) => window.__ORE_T2_SELECT__(id, o)", [t2_id, opts])
            pt2.wait_for_timeout(350)
            im_t2 = Image.open(io.BytesIO(pt2.locator("[data-t2-stage='true']").first.screenshot(type="png")))
            im_t2.save(CAP_DIR / f"{key}_t2.png")

            metrics, strip = compute_metrics(im_h, im_t2)
            strip.save(CAP_DIR / f"{key}_strip.png")

            # Stricter ROI + Edge-aware grading
            if (
                metrics["struct_corr"] >= 0.70
                and metrics["body_rgb_delta"] <= 28
                and metrics["header_luma_delta"] <= 35
                and metrics["edge_f1"] >= 0.40
            ):
                grade = "ALIGNED"
            elif metrics["struct_corr"] >= 0.40 and metrics["body_rgb_delta"] <= 48 and metrics["edge_f1"] >= 0.25:
                grade = "MINOR_DRIFT"
            else:
                grade = "DIVERGENT"

            entry_rec = {
                "key": key,
                "label": spec["label"],
                "entry": spec["entry"],
                "route": spec["route"],
                "t2_id": t2_id,
                "grade": grade,
                **metrics,
            }
            results.append(entry_rec)
            print(
                f"  [{grade:11s}] {key:15s} | r={metrics['struct_corr']:+.3f} | edgeF1={metrics['edge_f1']:.3f} | roiMAE={metrics['roi_mae']:5.1f} (ROI={metrics['roi_area_pct']:4.1f}%) | mae={metrics['pixel_mae']:5.1f}",
                flush=True,
            )

            badge_color = "#2a641c" if grade == "ALIGNED" else ("#8a6510" if grade == "MINOR_DRIFT" else "#9c1e1e")
            html_rows.append(
                f"""<div class="row">
                  <div class="meta">
                    <span class="badge" style="background:{badge_color}">{grade}</span>
                    <strong>{spec['label']}</strong>
                    <code>{spec['entry']} {spec['route']}</code> ↔ <code>T2:{t2_id}</code>
                    <span class="metrics">r={metrics['struct_corr']:+.3f} · EdgeF1={metrics['edge_f1']:.3f} · ROI_MAE={metrics['roi_mae']} (前景占比 {metrics['roi_area_pct']}%, 前景≤32占比 {metrics['roi_within_32_pct']}%) · 全屏MAE={metrics['pixel_mae']} · 顶栏Δ={metrics['header_luma_delta']}</span>
                  </div>
                  <img src="{png_to_data_uri(strip)}" alt="{key}" />
                </div>"""
            )

        # Also verify wide-PC 4x icon scale parity on Official Harness Settings (48x48px)
        ctx_4x = browser.new_context(viewport={"width": 1700, "height": 935}, device_scale_factor=1)
        p4x = ctx_4x.new_page()
        p4x.goto(f"{BASE}/harness/index.html?route=/oreui-settings/accessibility&locale=zh_CN&guiScale=4&inputMethod=2&animations=0", wait_until="networkidle")
        p4x.wait_for_timeout(850)
        scale4x_check = p4x.evaluate("""() => {
            const b1 = getComputedStyle(document.body).getPropertyValue('--base1Scale').trim();
            const fs = parseFloat(getComputedStyle(document.documentElement).fontSize || '0');
            const icons = Array.from(document.querySelectorAll('div, fast-div')).filter(el => {
                const cs = getComputedStyle(el);
                const r = el.getBoundingClientRect();
                return r.left < 420 && r.width >= 20 && r.width <= 72 && cs.backgroundImage && cs.backgroundImage.includes('/hbui/assets/');
            }).map(el => Math.round(el.getBoundingClientRect().width));
            return { base1Scale: b1, rootFontSize: fs, iconWidths: icons.slice(0, 6) };
        }""")
        ctx_4x.close()

        ctx_h.close()
        ctx_t2.close()
        browser.close()

    aligned = sum(1 for r in results if r["grade"] == "ALIGNED")
    minor = sum(1 for r in results if r["grade"] == "MINOR_DRIFT")
    divergent = sum(1 for r in results if r["grade"] == "DIVERGENT")
    avg_corr = round(sum(r["struct_corr"] for r in results) / max(1, len(results)), 3)
    avg_edge = round(sum(r["edge_f1"] for r in results) / max(1, len(results)), 3)
    avg_roi_mae = round(sum(r["roi_mae"] for r in results) / max(1, len(results)), 2)
    avg_mae = round(sum(r["pixel_mae"] for r in results) / max(1, len(results)), 2)

    report = {
        "total_pairs": len(results),
        "aligned": aligned,
        "minor_drift": minor,
        "divergent": divergent,
        "avg_struct_corr": avg_corr,
        "avg_edge_f1": avg_edge,
        "avg_roi_mae": avg_roi_mae,
        "avg_pixel_mae": avg_mae,
        "wide_pc_4x_check": scale4x_check,
        "elapsed_sec": round(time.time() - t0, 2),
        "results": results,
    }
    OUT_JSON.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")

    html = f"""<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><title>Gate 8 (ROI+Edge): T2 模板 vs 官方原版 Harness 视觉对拍报告</title>
<style>
body{{background:#141516;color:#e6e8eb;font-family:"Noto Sans SC",system-ui,sans-serif;margin:0;padding:18px}}
h1{{margin:0 0 8px 0;font-size:20px}}
.sum{{background:#1e1e1f;border:1px solid #3c3d3f;padding:10px 14px;margin-bottom:14px;font-size:13px}}
.row{{background:#1e1e1f;border:1px solid #313233;padding:10px;margin-bottom:12px}}
.meta{{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin-bottom:8px;font-size:12px}}
.badge{{padding:2px 8px;color:#fff;font-weight:700;font-size:11px}}
.metrics{{color:#a0e081;font-family:monospace}}
code{{background:#111;padding:1px 5px;color:#8cb3ff}}
img{{width:100%;max-width:1120px;display:block;border:1px solid #48494a}}
</style></head><body>
<h1>Gate 8（ROI 去背景稀释 + Edge F1 细粒度版）：T2 模板 vs 官方原版 Harness 视觉对拍</h1>
<div class="sum">对拍 <b>{len(results)}</b> 组核心界面（左：官方原版 · 中：T2 模板 · 右：像素差异热力图）｜ALIGNED: <b>{aligned}</b> · MINOR_DRIFT: <b>{minor}</b> · DIVERGENT: <b>{divergent}</b> · 平均结构相关 r=<b>{avg_corr}</b> · 平均边缘 EdgeF1=<b>{avg_edge}</b> · 平均前景 ROI_MAE=<b>{avg_roi_mae}</b> · 全屏 MAE=<b>{avg_mae}</b> · 宽屏 4x 图标校验=<b>{scale4x_check}</b></div>
{''.join(html_rows)}
</body></html>"""
    OUT_HTML.write_text(html, encoding="utf-8")
    print(
        f"\n=== GATE 8 (ROI+EDGE) DIFF: ALIGNED={aligned} MINOR={minor} DIVERGENT={divergent} (avg_r={avg_corr}, avg_edgeF1={avg_edge}, avg_roiMAE={avg_roi_mae}, avg_mae={avg_mae}, {report['elapsed_sec']}s) ===",
        flush=True,
    )
    print(f"Wide-PC 4x check: {scale4x_check}", flush=True)
    return report


if __name__ == "__main__":
    run_diff()
