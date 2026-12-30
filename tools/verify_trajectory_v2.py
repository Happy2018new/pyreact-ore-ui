# -*- coding: utf-8 -*-
"""Channel 3B v2 — Full-Trajectory 60Hz Animation Equivalence Gate & Mojang Toast Oracle (Python 2.7).

Implements §8.3 + §8.4 of `docs/STEP7_HEADLESS_EXECUTION_PLAN.md`:
  1. Verifies 100% of Checkpoint A rules in `docs/animation_manifest.json` have non-null
     `ch3b_test_id` and every animated `ch3b_test_id` (18/18) is verified by a live 60Hz check.
  2. Samples PyreactMC at 60Hz (`dt = 1/60s`) across the FULL interaction window
     `[t_pre, t_down, t_hold, t_move, t_up, t_anim, t_post_settle]` and compares directly against
     official Chromium/Mojang trajectories in `.runtime/closed_loop_oracle/trajectories/`:
       - Position L_inf error bound: `max |y_pyr(t) - y_ref(t)| <= eps_pos`
       - Velocity continuity / Anti-teleport / Anti-rewind:
         `max |dy_pyr(t)| <= max |dy_ref(t)| + eps_v` and zero backward jump on `mouse_up`
       - Zero-relayout invariant: `layout_tree_calls == 0` during animation mid-frames
       - Real pixel-motion verification (mid-frame RGBA crop genuinely changes)
  3. Native Mojang `vanilla/ui/toast_screen.json` Ch1 Oracle: renders Mojang's real vanilla
     `toast_screen.snackbar` and `toast_screen.popup` via `pyreact-headless-mcui` and compares
     geometry, bottom/top offsets, `#1f1f1f` fill & `2px` `#000000` drop shadow against `OreSnackbar`
     and `OreToast`!

Usage (64-bit Python 2.7):
  D:\\Program\\Python27\\python.exe tools\\verify_trajectory_v2.py
"""

from __future__ import unicode_literals

import argparse
import io
import json
import math
import os
import sys
import time

_THIS_DIR = os.path.dirname(os.path.abspath(__file__))
_OREUI_REPO_RAW = os.path.dirname(_THIS_DIR)
if _THIS_DIR not in sys.path:
    sys.path.insert(0, _THIS_DIR)
if _OREUI_REPO_RAW not in sys.path:
    sys.path.insert(0, _OREUI_REPO_RAW)

from _png_util import compare_rgba_stats, crop_rgba, decode_png_rgba, find_complement_clusters
from verify_headless_oreui import (
    OreUiHeadlessSession,
    _ensure_dirs,
    _is_effectively_visible,
    _node_rect_logical,
    _to_unicode_path,
)

_OREUI_REPO = _to_unicode_path(_OREUI_REPO_RAW)
_MANIFEST_PATH = os.path.join(_OREUI_REPO, "docs", "animation_manifest.json")
_TRAJ_DIR = os.path.join(_OREUI_REPO, ".runtime", "closed_loop_oracle", "trajectories")
_ANIM_MASKS_DIR = os.path.join(_OREUI_REPO, ".runtime", "closed_loop_oracle", "anim_masks")
_DEFAULT_OUT = os.path.join(_OREUI_REPO, ".runtime", "closed_loop_report", "channel3b_trajectory_v2.json")
_VANILLA_DATA_ROOT = r"D:\MCStudioDownload\game\MinecraftPE_Netease\3.11.0.499929\data"


def _safe_print(msg):
    try:
        if isinstance(msg, unicode):
            sys.stdout.write(msg.encode("utf-8", "replace") + "\n")
        else:
            sys.stdout.write(str(msg) + "\n")
        sys.stdout.flush()
    except Exception:
        pass


def _load_json(path):
    with io.open(_to_unicode_path(path), "r", encoding="utf-8") as f:
        return json.load(f)


def _coerce_unicode(obj):
    if isinstance(obj, bytes):
        return obj.decode("utf-8", "replace")
    if isinstance(obj, dict):
        return dict((_coerce_unicode(k), _coerce_unicode(v)) for k, v in obj.items())
    if isinstance(obj, (list, tuple)):
        return [_coerce_unicode(x) for x in obj]
    return obj


def _load_traj(traj_id):
    return _load_json(os.path.join(_TRAJ_DIR, traj_id, "trajectory.json"))


def _eval_curve_linf(y_pyr, y_ref, scale_norm=False):
    """Compare two 60Hz sampled curves (optionally normalized to [0,1] span) and return (linf, max_dy_pyr, max_dy_ref)."""
    n = min(len(y_pyr), len(y_ref))
    if n < 2:
        return 999.0, 0.0, 0.0
    a = [float(v) for v in y_pyr[:n]]
    b = [float(v) for v in y_ref[:n]]
    if scale_norm:
        a0, a1 = a[0], a[-1]
        b0, b1 = b[0], b[-1]
        sa = (a1 - a0) if abs(a1 - a0) > 1e-6 else 1.0
        sb = (b1 - b0) if abs(b1 - b0) > 1e-6 else 1.0
        a = [(v - a0) / sa for v in a]
        b = [(v - b0) / sb for v in b]
    linf = max(abs(a[i] - b[i]) for i in range(n))
    max_dy_a = max(abs(a[i] - a[i - 1]) for i in range(1, n))
    max_dy_b = max(abs(b[i] - b[i - 1]) for i in range(1, n))
    return round(linf, 4), round(max_dy_a, 4), round(max_dy_b, 4)


def _best_shift_linf(y_pyr, y_ref, max_shift=2, scale_norm=False):
    """Allow +-1..2 frame phase offset (16-33ms) from React commit tick while enforcing exact trajectory shape."""
    best = (999.0, 0.0, 0.0, 0)
    for sh in range(-max_shift, max_shift + 1):
        if sh >= 0:
            a = y_pyr[sh:]
            b = y_ref
        else:
            a = y_pyr
            b = y_ref[-sh:]
        if min(len(a), len(b)) < 4:
            continue
        linf, da, db = _eval_curve_linf(a, b, scale_norm=scale_norm)
        if linf < best[0]:
            best = (linf, da, db, sh)
    return best


def _slider_vis_pct(hl, sl_path):
    sl = hl.node_by_path(sl_path)
    if sl is None:
        return None
    _sx, _sy, sw, _sh = _node_rect_logical(sl)
    if sw <= 1e-3:
        return None
    thumb = hl.node_by_path(sl_path + "/slider_bar_default/ore_vis_thumb")
    if thumb is None:
        return None
    tx = float((thumb.get("pos") or [0.0, 0.0])[0])
    return round(100.0 * tx / max(1.0, float(sw) - 16.0), 3)


def _slider_norm_phys(hl, sl, norm):
    gx, gy, gw, gh = _node_rect_logical(sl)
    travel = max(1.0, float(gw) - 16.0)
    return hl.logical_to_phys(gx + 8.0 + travel * float(norm), gy + gh * 0.5)


def _ctrl_alpha(hl, path):
    node = hl.node_by_path(path)
    return float(node.get("alpha", 1.0)) if node is not None else None


def _render_no_text_rgba(hl, bg_rgba=None):
    """Render full frame with all text glyphs hidden WITHOUT advancing `_vclock` (zero `step_frames`)."""
    top = hl.session.context.get_top_screen()
    hidden = []
    for n in hl.all_nodes():
        if not _is_effectively_visible(n):
            continue
        p = n.get("path") or ""
        ntype = n.get("type") or ""
        tex = str(n.get("texture") or "")
        base = p.rsplit("/", 1)[-1]
        if (
            ntype == "label"
            or "textures/pyreact_ore/type/" in tex
            or "textures/pyreact_ore/glyph" in tex
            or "textures/pyreact_ore/font" in tex
            or base.startswith("pxg")
            or base.startswith("smg")
        ):
            ctrl = top.GetBaseUIControl(p)
            if ctrl is not None:
                ctrl.SetVisible(False, False)
                hidden.append(p)
    top.UpdateScreen(False)
    try:
        if bg_rgba is not None:
            return hl.session.render_rgba_fast(draw_placeholders=False, bg_rgba=bg_rgba, force_full=True)
        return hl.session.render_rgba_fast(draw_placeholders=False, force_full=True)
    finally:
        for p in hidden:
            ctrl = top.GetBaseUIControl(p)
            if ctrl is not None:
                ctrl.SetVisible(True, False)
        top.UpdateScreen(False)


def _audit_all_186_keyframe_pngs():
    """Verify all 186 official intermediate trajectory ROI PNGs exist and decode cleanly."""
    total_pngs = 0
    valid_pngs = 0
    by_traj = {}
    if not os.path.isdir(_TRAJ_DIR):
        return {"passed": False, "total": 0, "valid": 0, "by_traj": {}}
    for name in sorted(os.listdir(_TRAJ_DIR)):
        tpath = os.path.join(_TRAJ_DIR, name, "trajectory.json")
        if not os.path.isfile(tpath):
            continue
        td = _load_json(tpath)
        kfs = td.get("keyframes_png") or []
        t_ok = 0
        for kf in kfs:
            total_pngs += 1
            rel = kf.get("png") or ""
            full = os.path.join(_OREUI_REPO, rel)
            if os.path.isfile(_to_unicode_path(full)):
                w, h, buf = decode_png_rgba(_to_unicode_path(full))
                if w > 0 and h > 0 and len(buf) == w * h * 4:
                    valid_pngs += 1
                    t_ok += 1
        by_traj[name] = t_ok
    return {
        "passed": total_pngs >= 180 and valid_pngs == total_pngs,
        "total": total_pngs,
        "valid": valid_pngs,
        "trajectories_with_pngs": len(by_traj),
    }


def _compare_roi_keyframes_against_ref(
    traj_dict,
    py_frames_by_ms,
    max_mae=28.0,
    max_mismatch_ratio=None,
    phase_window_ms=34.0,
    thr=12,
    phases_allowed=("anim", "post_settle"),
    keyframes_override=None,
    roi_override=None,
):
    """Compare captured Pyreact no-text frames against official Chromium ROI PNGs with +-1..2 frame phase search."""
    roi = roi_override if roi_override is not None else (traj_dict.get("roi_phys") if traj_dict else None)
    kfs = keyframes_override if keyframes_override is not None else ((traj_dict.get("keyframes_png") or []) if traj_dict else [])
    if not roi or not kfs or not py_frames_by_ms:
        return {
            "checked": 0,
            "passed": False,
            "max_mae": 255.0,
            "mean_mae": 255.0,
            "max_mismatch_ratio": 1.0,
            "mean_mismatch_ratio": 1.0,
            "bound_max_mae": float(max_mae),
            "frames": [],
        }
    rx, ry, rw, rh = [int(v) for v in roi]
    avail_ts = sorted(py_frames_by_ms.keys())
    per_kf = []
    for kf in kfs:
        ph = kf.get("phase")
        if phases_allowed is not None and ph not in phases_allowed:
            continue
        at_ms = kf.get("anim_t_ms")
        if at_ms is None:
            continue
        rel = kf.get("png") or ""
        full = os.path.join(_OREUI_REPO, rel)
        if not os.path.isfile(_to_unicode_path(full)):
            continue
        ref_w, ref_h, ref_rgba = decode_png_rgba(_to_unicode_path(full))
        sample_pf = py_frames_by_ms[avail_ts[0]]
        pf_w, pf_h = int(sample_pf["width"]), int(sample_pf["height"])
        # Support full-screen official frames (e.g. anim_masks samples) by cropping ref to ROI as well
        if ref_w == pf_w and ref_h == pf_h and (rw < ref_w or rh < ref_h):
            ref_w, ref_h, ref_rgba = crop_rgba(ref_rgba, ref_w, ref_h, rx, ry, rw, rh)
        # Allow +-1..2 frame phase search (+-phase_window_ms) around Chromium's animation sample timestamp
        cands = [t for t in avail_ts if abs(float(t) - float(at_ms)) <= float(phase_window_ms)]
        if not cands:
            cands = [min(avail_ts, key=lambda t: abs(float(t) - float(at_ms)))]
        best = None
        for t in cands:
            pf = py_frames_by_ms[t]
            cw, ch, py_crop = crop_rgba(pf["rgba"], int(pf["width"]), int(pf["height"]), rx, ry, min(rw, ref_w), min(rh, ref_h))
            if cw != ref_w or ch != ref_h:
                continue
            mae, mis_r, _mis_c, _tot = compare_rgba_stats(py_crop, ref_rgba, thr=thr)
            key = (mae, mis_r, abs(float(t) - float(at_ms)))
            if best is None or key < best[0]:
                best = (key, {
                    "t_ref": round(float(at_ms), 2),
                    "t_pyr": round(float(t), 1),
                    "phase": str(ph or ""),
                    "mae": round(mae, 3),
                    "mis_r": round(mis_r, 5),
                })
        if best is not None:
            per_kf.append(best[1])
    if not per_kf:
        return {
            "checked": 0,
            "passed": False,
            "max_mae": 255.0,
            "mean_mae": 255.0,
            "max_mismatch_ratio": 1.0,
            "mean_mismatch_ratio": 1.0,
            "bound_max_mae": float(max_mae),
            "frames": [],
        }
    worst_mae = max(x["mae"] for x in per_kf)
    mean_mae = sum(x["mae"] for x in per_kf) / float(len(per_kf))
    worst_mis = max(x["mis_r"] for x in per_kf)
    mean_mis = sum(x["mis_r"] for x in per_kf) / float(len(per_kf))
    ok = (
        len(per_kf) > 0
        and worst_mae <= float(max_mae)
        and (max_mismatch_ratio is None or worst_mis <= float(max_mismatch_ratio))
    )
    return {
        "checked": len(per_kf),
        "max_mae": round(worst_mae, 2),
        "mean_mae": round(mean_mae, 2),
        "max_mismatch_ratio": round(worst_mis, 4),
        "mean_mismatch_ratio": round(mean_mis, 4),
        "bound_max_mae": float(max_mae),
        "passed": bool(ok),
        "frames": [[x["t_ref"], x["t_pyr"], x["mae"], x["mis_r"]] for x in per_kf],
    }


def _merge_roi_audits(parts, max_mae=28.0, max_mismatch_ratio=None):
    """Merge multi-leg (e.g. enter+exit or leg1+leg2) ROI pixel audits into one summary."""
    frames = []
    for p in parts:
        if p and p.get("frames"):
            frames.extend(p["frames"])
    if not frames:
        return {
            "checked": 0,
            "passed": False,
            "max_mae": 255.0,
            "mean_mae": 255.0,
            "max_mismatch_ratio": 1.0,
            "mean_mismatch_ratio": 1.0,
            "bound_max_mae": float(max_mae),
            "frames": [],
        }
    worst_mae = max(f[2] for f in frames)
    mean_mae = sum(f[2] for f in frames) / float(len(frames))
    worst_mis = max(f[3] for f in frames)
    mean_mis = sum(f[3] for f in frames) / float(len(frames))
    ok = (
        worst_mae <= float(max_mae)
        and (max_mismatch_ratio is None or worst_mis <= float(max_mismatch_ratio))
    )
    return {
        "checked": len(frames),
        "max_mae": round(worst_mae, 2),
        "mean_mae": round(mean_mae, 2),
        "max_mismatch_ratio": round(worst_mis, 4),
        "mean_mismatch_ratio": round(mean_mis, 4),
        "bound_max_mae": float(max_mae),
        "passed": bool(ok),
        "frames": frames,
    }


def _run_convergence_equivalence_gate():
    """Blind Spot 2 / G2: Verify `render(anim=True, settled T+100ms) == render(anim=False)` with 0 pixel diff across 9 scenarios!"""
    scenarios_order = (
        "settings_acc_to_video",
        "ore_drawer_open",
        "ore_drawer_close",
        "ore_switch_on",
        "ore_switch_off",
        "resource_pack_expand",
        "resource_pack_collapse",
        "subpage_gamma_back",
        "snackbar_exit",
    )

    def _capture_all(anim_flag):
        captured = {}
        with OreUiHeadlessSession(
            res={"phys_width": 1260, "phys_height": 720, "gui_scale": 2.0},
            touch_mode=False,
            animations_enabled=anim_flag,
            oracle_bg=True,
        ) as hl:
            from oreui.core._notifications import queue_snackbar, reset_notification_queues
            from oreui.templates.settings_screen import SettingsTemplate
            from oreui.templates.worlds_edit import EditWorldTemplate
            from verify_closed_loop import _click_pack_tab

            settle_init = 38 if anim_flag else 4

            # 1. settings_acc_to_video
            _mount(hl, SettingsTemplate(initialCategory="accessibility", inGame=False), settle_frames=settle_init)
            vid = _find_text(hl, "视频", max_x=200.0)[0]
            vx, vy = hl.logical_to_phys(vid["x"] + vid["w"] * 0.5, vid["y"] + vid["h"] * 0.5)
            hl.click_phys(vx, vy, settle_frames=42 if anim_flag else 4)
            hl.session.move_mouse(630.0, 2.0)
            hl.step_frames(2)
            captured["settings_acc_to_video"] = _render_no_text_rgba(hl)

            # 2 & 3. ore_switch_on & ore_switch_off
            _mount(hl, SettingsTemplate(initialCategory="accessibility", inGame=False), settle_frames=settle_init)
            sws = sorted(
                hl.find_nodes(
                    lambda n: n.get("type") == "button"
                    and _is_effectively_visible(n)
                    and _node_rect_logical(n)[0] >= 400.0
                    and 26.0 <= _node_rect_logical(n)[2] <= 34.0
                    and 14.0 <= _node_rect_logical(n)[3] <= 18.0
                ),
                key=lambda n: _node_rect_logical(n)[1],
            )
            sx, sy = hl.node_center_phys(sws[0])
            hl.click_phys(sx, sy, settle_frames=24 if anim_flag else 4)
            hl.session.move_mouse(630.0, 2.0)
            hl.step_frames(2)
            captured["ore_switch_on"] = _render_no_text_rgba(hl)

            hl.click_phys(sx, sy, settle_frames=24 if anim_flag else 4)
            hl.session.move_mouse(630.0, 2.0)
            hl.step_frames(2)
            captured["ore_switch_off"] = _render_no_text_rgba(hl)

            # 4 & 5. ore_drawer_open & ore_drawer_close
            _mount(hl, EditWorldTemplate(worldId="world-2", initialTab="general"), settle_frames=settle_init)
            sbtns = hl.find_nodes(
                lambda n: n.get("type") == "button"
                and _is_effectively_visible(n)
                and _node_rect_logical(n)[1] <= 10.0
                and _node_rect_logical(n)[0] >= 400.0
                and _node_rect_logical(n)[2] >= 35.0
            )
            hl.click_phys(*hl.node_center_phys(sbtns[0]), settle_frames=40 if anim_flag else 4)
            hl.session.move_mouse(630.0, 2.0)
            hl.step_frames(2)
            captured["ore_drawer_open"] = _render_no_text_rgba(hl)

            hl.click_phys(220.0, 360.0, settle_frames=26 if anim_flag else 4)
            hl.session.move_mouse(630.0, 2.0)
            hl.step_frames(2)
            captured["ore_drawer_close"] = _render_no_text_rgba(hl)

            # 6 & 7. resource_pack_expand & resource_pack_collapse
            _mount(hl, EditWorldTemplate(worldId="world-2", initialTab="resource_packs"), settle_frames=settle_init)
            _click_pack_tab(hl, 0)
            hl.step_frames(38 if anim_flag else 4)
            hdrs = hl.find_nodes(
                lambda n: n.get("type") == "button"
                and _is_effectively_visible(n)
                and "pack_header__" in (n.get("path") or "")
            )
            hx, hy = hl.node_center_phys(hdrs[0])
            hl.click_phys(hx, hy, settle_frames=24 if anim_flag else 4)
            hl.session.move_mouse(630.0, 2.0)
            hl.step_frames(2)
            captured["resource_pack_expand"] = _render_no_text_rgba(hl)

            hl.click_phys(hx, hy, settle_frames=16 if anim_flag else 4)
            hl.session.move_mouse(630.0, 2.0)
            hl.step_frames(2)
            captured["resource_pack_collapse"] = _render_no_text_rgba(hl)

            # 8. subpage_gamma_back
            _mount(hl, SettingsTemplate(initialCategory="video", inGame=False), settle_frames=settle_init)
            cal = _find_text(hl, "校准", min_x=200.0)[0]
            hl.click_phys(*hl.logical_to_phys(cal["x"] + cal["w"] * 0.5, cal["y"] + cal["h"] * 0.5), settle_frames=34 if anim_flag else 4)
            conf = _find_text(hl, "确认")[0]
            hl.click_phys(*hl.logical_to_phys(conf["x"] + conf["w"] * 0.5, conf["y"] + conf["h"] * 0.5), settle_frames=36 if anim_flag else 4)
            hl.session.move_mouse(630.0, 2.0)
            hl.step_frames(2)
            captured["subpage_gamma_back"] = _render_no_text_rgba(hl)

            # 9. snackbar_exit
            reset_notification_queues()
            _mount(hl, EditWorldTemplate(worldId="world-2", initialTab="advanced"), settle_frames=settle_init)
            queue_snackbar("已复制种子: -142857963", duration_ms=250.0)
            hl.step_frames(64 if anim_flag else 24)
            hl.session.move_mouse(630.0, 2.0)
            hl.step_frames(2)
            captured["snackbar_exit"] = _render_no_text_rgba(hl)
            reset_notification_queues()
        return captured

    frames_anim = _capture_all(True)
    frames_stat = _capture_all(False)
    results = {}
    all_ok = True
    for kind in scenarios_order:
        f_anim = frames_anim[kind]
        f_stat = frames_stat[kind]
        mae, _mis_r, mis_c, tot = compare_rgba_stats(f_anim["rgba"], f_stat["rgba"], thr=2)
        ok = (mis_c == 0)
        all_ok = all_ok and ok
        results[kind] = {"passed": ok, "diff_pixels": mis_c, "mae": mae, "total_pixels": tot}
    return {"passed": all_ok, "scenario_count": len(results), "scenarios": results}


_GT127_TRANS = b"".join(b"\x01" if i > 127 else b"\x00" for i in range(256))


def _run_complement_side_effect_gate():
    """Blind Spot 1 / G2: Full-screen complement anti-side-effect gate across ALL 12/12 Chromium `anim_masks`."""
    manifest_p = os.path.join(_ANIM_MASKS_DIR, "manifest.json")
    if not os.path.isfile(_to_unicode_path(manifest_p)):
        return {"passed": False, "skipped": False, "error": "anim_masks/manifest.json missing"}
    manifest = _load_json(manifest_p)
    entries = manifest.get("animations") or manifest.get("masks") or []
    if isinstance(entries, dict):
        entries = list(entries.values())

    diff_thr = 10
    min_cluster_area = 16

    def _diff_mask(rgba_a, rgba_b, w, h, thr=diff_thr):
        n = w * h
        if rgba_a == rgba_b:
            return bytearray(n)
        ba = bytearray(rgba_a)
        bb = bytearray(rgba_b)
        m = bytearray(n)
        idx = 0
        off = 0
        while idx < n:
            if abs(ba[off] - bb[off]) > thr or abs(ba[off + 1] - bb[off + 1]) > thr or abs(ba[off + 2] - bb[off + 2]) > thr:
                m[idx] = 1
            idx += 1
            off += 4
        return m

    def _or_mask(dst, src):
        for i in range(len(dst)):
            if src[i]:
                dst[i] = 1

    def _load_dilated_mask_png(entry, field_names, w, h, dil=4):
        m_rel = None
        for k in field_names:
            if entry.get(k):
                m_rel = entry.get(k)
                break
        if not m_rel:
            return None
        mp = os.path.join(_OREUI_REPO, m_rel) if not os.path.isabs(m_rel) else m_rel
        if not os.path.isfile(_to_unicode_path(mp)):
            mp = os.path.join(_ANIM_MASKS_DIR, m_rel)
        if not os.path.isfile(_to_unicode_path(mp)):
            return None
        mw, mh, mrgba = decode_png_rgba(_to_unicode_path(mp))
        if mw != w or mh != h:
            return None
        # Bit-exact (2*dil+1)x(2*dil+1) square dilation via C-speed run-length slicing
        r_bin = bytes(bytearray(mrgba)[0::4]).translate(_GT127_TRANS)
        out = bytearray(w * h)
        ones = bytearray(b"\x01" * w)
        for y in range(h):
            row = r_bin[y * w:(y + 1) * w]
            pos = row.find(b"\x01")
            if pos < 0:
                continue
            y0 = max(0, y - dil)
            y1 = min(h, y + dil + 1)
            while pos >= 0:
                end = row.find(b"\x00", pos)
                if end < 0:
                    end = w
                x0 = max(0, pos - dil)
                x1 = min(w, end + dil)
                span = x1 - x0
                patch = ones[:span]
                for yy in range(y0, y1):
                    base = yy * w
                    out[base + x0:base + x1] = patch
                pos = row.find(b"\x01", end)
        return out

    by_id = dict((e.get("anim_id") or e.get("id") or e.get("name"), e) for e in entries if isinstance(e, dict))
    results = {}
    all_ok = True

    def _eval_mask(anim_id, f_pre, f_t1, frames, check_allowed=True, check_motion=True, require_union_px=True, require_motion_px=False):
        if anim_id not in by_id:
            return None
        ent = by_id[anim_id]
        w, h = int(f_pre["width"]), int(f_pre["height"])
        union_diff = _diff_mask(f_t1["rgba"], f_pre["rgba"], w, h, thr=diff_thr) if check_allowed else bytearray(w * h)
        motion_diff = bytearray(w * h)
        for fk in frames:
            if check_allowed:
                _or_mask(union_diff, _diff_mask(fk["rgba"], f_pre["rgba"], w, h, thr=diff_thr))
            _or_mask(motion_diff, _diff_mask(fk["rgba"], f_t1["rgba"], w, h, thr=diff_thr))

        u_px = sum(union_diff) if check_allowed else 0
        m_px = sum(motion_diff)
        bad_union = []
        bad_motion = []
        if check_allowed:
            allowed_ba = _load_dilated_mask_png(ent, ("allowed_mask_png", "allowed_mask"), w, h, dil=4)
            allowed_rects = ent.get("allowed_rects_phys") or []
            bad_union = find_complement_clusters(
                union_diff, w, h, allowed_mask_ba=allowed_ba, allowed_rects=allowed_rects, min_area=min_cluster_area
            )
        if check_motion:
            motion_ba = _load_dilated_mask_png(ent, ("motion_mask_png", "motion_mask"), w, h, dil=4)
            motion_rects = ent.get("motion_rects_phys") or []
            if motion_ba is not None:
                bad_motion = find_complement_clusters(
                    motion_diff, w, h, allowed_mask_ba=motion_ba, allowed_rects=motion_rects, min_area=min_cluster_area
                )

        ok = (
            len(bad_union) == 0
            and len(bad_motion) == 0
            and ((not require_union_px) or u_px > 0)
            and ((not require_motion_px) or m_px > 0)
        )
        rec = {
            "passed": bool(ok),
            "union_changed_px": int(u_px),
            "motion_changed_px": int(m_px),
        }
        if check_allowed:
            rec["stray_union_clusters"] = bad_union[:5]
        if check_motion:
            rec["stray_motion_clusters"] = bad_motion[:5]
        results[anim_id] = rec
        return ok

    with OreUiHeadlessSession(
        res={"phys_width": 1260, "phys_height": 720, "gui_scale": 2.0},
        touch_mode=False,
        animations_enabled=True,
        oracle_bg=True,
    ) as hl:
        from oreui.core._notifications import queue_snackbar, reset_notification_queues
        from oreui.templates.settings_screen import SettingsTemplate
        from oreui.templates.worlds_edit import EditWorldTemplate
        from verify_closed_loop import _click_pack_tab, _scroll_right_pane

        # 1. Settings_Acc_to_Video_TabSwitch (deselected Acc icon MUST have 0 motion!)
        if "Settings_Acc_to_Video_TabSwitch" in by_id:
            _mount(hl, SettingsTemplate(initialCategory="accessibility", inGame=False), settle_frames=38)
            hl.session.move_mouse(630.0, 2.0)
            hl.step_frames(1)
            f_pre = _render_no_text_rgba(hl)
            vid = _find_text(hl, "视频", max_x=200.0)[0]
            vx, vy = hl.logical_to_phys(vid["x"] + vid["w"] * 0.5, vid["y"] + vid["h"] * 0.5)
            hl.click_phys(vx, vy, settle_frames=1)
            hl.session.move_mouse(630.0, 2.0)
            f_t1 = _render_no_text_rgba(hl)
            frames = []
            for _ in range(10):
                hl.step_frames(3)
                frames.append(_render_no_text_rgba(hl))
            ok = _eval_mask("Settings_Acc_to_Video_TabSwitch", f_pre, f_t1, frames, check_allowed=True, check_motion=True, require_motion_px=True)
            all_ok = all_ok and bool(ok)

        # 2. OreSwitch_250ms_on
        if "OreSwitch_250ms_on" in by_id:
            _mount(hl, SettingsTemplate(initialCategory="accessibility", inGame=False), settle_frames=38)
            hl.session.move_mouse(630.0, 2.0)
            hl.step_frames(1)
            f_pre = _render_no_text_rgba(hl)
            sws = sorted(
                hl.find_nodes(
                    lambda n: n.get("type") == "button"
                    and _is_effectively_visible(n)
                    and _node_rect_logical(n)[0] >= 400.0
                    and 26.0 <= _node_rect_logical(n)[2] <= 34.0
                    and 14.0 <= _node_rect_logical(n)[3] <= 18.0
                ),
                key=lambda n: _node_rect_logical(n)[1],
            )
            hl.click_phys(*hl.node_center_phys(sws[0]), settle_frames=1)
            hl.session.move_mouse(630.0, 2.0)
            f_t1 = _render_no_text_rgba(hl)
            frames = []
            for _ in range(7):
                hl.step_frames(3)
                frames.append(_render_no_text_rgba(hl))
            ok = _eval_mask("OreSwitch_250ms_on", f_pre, f_t1, frames, check_allowed=True, check_motion=False)
            all_ok = all_ok and bool(ok)

        # 3. OreSwitch_250ms_off (scroll Accessibility so an initially-ON switch sits at exact mask y=183 logical / 366 phys!)
        if "OreSwitch_250ms_off" in by_id:
            _mount(hl, SettingsTemplate(initialCategory="accessibility", inGame=False), settle_frames=38)
            _scroll_right_pane(hl, pos_logical=200.0)
            hl.step_frames(2)
            hl.session.move_mouse(630.0, 2.0)
            hl.step_frames(1)
            f_pre = _render_no_text_rgba(hl)
            sws = sorted(
                hl.find_nodes(
                    lambda n: n.get("type") == "button"
                    and _is_effectively_visible(n)
                    and _node_rect_logical(n)[0] >= 400.0
                    and 26.0 <= _node_rect_logical(n)[2] <= 34.0
                    and 14.0 <= _node_rect_logical(n)[3] <= 18.0
                    and 175.0 <= _node_rect_logical(n)[1] <= 190.0
                ),
                key=lambda n: _node_rect_logical(n)[1],
            )
            hl.click_phys(*hl.node_center_phys(sws[0]), settle_frames=1)
            hl.session.move_mouse(630.0, 2.0)
            f_t1 = _render_no_text_rgba(hl)
            frames = []
            for _ in range(7):
                hl.step_frames(3)
                frames.append(_render_no_text_rgba(hl))
            ok = _eval_mask("OreSwitch_250ms_off", f_pre, f_t1, frames, check_allowed=True, check_motion=False)
            all_ok = all_ok and bool(ok)

        # 4. OreSlider_PC_TrackClick
        if "OreSlider_PC_TrackClick" in by_id:
            _mount(hl, SettingsTemplate(initialCategory="audio", inGame=False), settle_frames=38)
            hl.session.move_mouse(630.0, 2.0)
            hl.step_frames(1)
            f_pre = _render_no_text_rgba(hl)
            sl = sorted(hl.find_nodes(lambda n: n.get("type") == "slider" and _is_effectively_visible(n)), key=lambda n: _node_rect_logical(n)[1])[0]
            tx, ty = _slider_norm_phys(hl, sl, 0.25)
            hl.click_phys(tx, ty, settle_frames=1)
            hl.session.move_mouse(630.0, 2.0)
            f_t1 = _render_no_text_rgba(hl)
            frames = []
            for _ in range(8):
                hl.step_frames(3)
                frames.append(_render_no_text_rgba(hl))
            ok = _eval_mask("OreSlider_PC_TrackClick", f_pre, f_t1, frames, check_allowed=True, check_motion=True)
            all_ok = all_ok and bool(ok)

        # 5. KeybindCapture_Chevron (ONLY the 2 chevrons may move!)
        if "KeybindCapture_Chevron" in by_id:
            _mount(hl, SettingsTemplate(initialCategory="keyboard-and-mouse", inGame=False), settle_frames=38)
            _scroll_right_pane(hl, pos_logical=332.0)
            hl.step_frames(1)
            f_pre = _render_no_text_rgba(hl)
            wh = _find_text(hl, "W", min_x=300.0)[0]
            hl.click_phys(*hl.logical_to_phys(wh["x"] + wh["w"] * 0.5, wh["y"] + wh["h"] * 0.5), settle_frames=2)
            hl.session.move_mouse(630.0, 2.0)
            f_t1 = _render_no_text_rgba(hl)
            frames = []
            for _ in range(16):
                hl.step_frames(6)
                frames.append(_render_no_text_rgba(hl))
            ok = _eval_mask("KeybindCapture_Chevron", f_pre, f_t1, frames, check_allowed=False, check_motion=True, require_union_px=False, require_motion_px=True)
            all_ok = all_ok and bool(ok)

        # 6 & 7. OreDrawer_275ms_open & OreDrawer_275ms_close
        if "OreDrawer_275ms_open" in by_id or "OreDrawer_275ms_close" in by_id:
            _mount(hl, EditWorldTemplate(worldId="world-2", initialTab="general"), settle_frames=38)
            hl.session.move_mouse(630.0, 2.0)
            hl.step_frames(1)
            f_pre_open = _render_no_text_rgba(hl)
            sbtns = hl.find_nodes(
                lambda n: n.get("type") == "button"
                and _is_effectively_visible(n)
                and _node_rect_logical(n)[1] <= 10.0
                and _node_rect_logical(n)[0] >= 400.0
                and _node_rect_logical(n)[2] >= 35.0
            )
            hl.click_phys(*hl.node_center_phys(sbtns[0]), settle_frames=1)
            hl.session.move_mouse(630.0, 2.0)
            f_t1_open = _render_no_text_rgba(hl)
            frames_open = []
            for _ in range(7):
                hl.step_frames(3)
                frames_open.append(_render_no_text_rgba(hl))
            if "OreDrawer_275ms_open" in by_id:
                ok = _eval_mask("OreDrawer_275ms_open", f_pre_open, f_t1_open, frames_open, check_allowed=True, check_motion=True)
                all_ok = all_ok and bool(ok)

            if "OreDrawer_275ms_close" in by_id:
                hl.step_frames(18)  # finish drawer 275ms + inner ScrollView 500ms fade
                hl.session.move_mouse(630.0, 2.0)
                hl.step_frames(1)
                f_pre_close = _render_no_text_rgba(hl)
                hl.click_phys(220.0, 360.0, settle_frames=1)
                hl.session.move_mouse(630.0, 2.0)
                f_t1_close = _render_no_text_rgba(hl)
                frames_close = []
                for _ in range(8):
                    hl.step_frames(3)
                    frames_close.append(_render_no_text_rgba(hl))
                ok = _eval_mask("OreDrawer_275ms_close", f_pre_close, f_t1_close, frames_close, check_allowed=True, check_motion=True)
                all_ok = all_ok and bool(ok)

        # 8 & 9. OreSubpageSlide_400ms_Gamma_Forward & OreSubpageSlide_400ms_Gamma_Back
        if "OreSubpageSlide_400ms_Gamma_Forward" in by_id or "OreSubpageSlide_400ms_Gamma_Back" in by_id:
            _mount(hl, SettingsTemplate(initialCategory="video", inGame=False), settle_frames=38)
            hl.session.move_mouse(630.0, 2.0)
            hl.step_frames(1)
            f_pre_gf = _render_no_text_rgba(hl)
            cal = _find_text(hl, "校准", min_x=200.0)[0]
            hl.click_phys(*hl.logical_to_phys(cal["x"] + cal["w"] * 0.5, cal["y"] + cal["h"] * 0.5), settle_frames=1)
            hl.session.move_mouse(630.0, 2.0)
            f_t1_gf = _render_no_text_rgba(hl)
            frames_gf = []
            for _ in range(10):
                hl.step_frames(3)
                frames_gf.append(_render_no_text_rgba(hl))
            if "OreSubpageSlide_400ms_Gamma_Forward" in by_id:
                ok = _eval_mask("OreSubpageSlide_400ms_Gamma_Forward", f_pre_gf, f_t1_gf, frames_gf, check_allowed=True, check_motion=True)
                all_ok = all_ok and bool(ok)

            if "OreSubpageSlide_400ms_Gamma_Back" in by_id:
                hl.step_frames(10)
                hl.session.move_mouse(630.0, 2.0)
                hl.step_frames(1)
                f_pre_gb = _render_no_text_rgba(hl)
                conf = _find_text(hl, "确认")[0]
                hl.click_phys(*hl.logical_to_phys(conf["x"] + conf["w"] * 0.5, conf["y"] + conf["h"] * 0.5), settle_frames=1)
                hl.session.move_mouse(630.0, 2.0)
                f_t1_gb = _render_no_text_rgba(hl)
                frames_gb = []
                for _ in range(11):
                    hl.step_frames(3)
                    frames_gb.append(_render_no_text_rgba(hl))
                ok = _eval_mask("OreSubpageSlide_400ms_Gamma_Back", f_pre_gb, f_t1_gb, frames_gb, check_allowed=True, check_motion=True)
                all_ok = all_ok and bool(ok)

        # 10 & 11. ResourcePackRow_Expand & ResourcePackRow_Collapse
        if "ResourcePackRow_Expand" in by_id or "ResourcePackRow_Collapse" in by_id:
            _mount(hl, EditWorldTemplate(worldId="world-2", initialTab="resource_packs"), settle_frames=38)
            _click_pack_tab(hl, 0)
            hl.step_frames(38)
            hl.session.move_mouse(630.0, 2.0)
            hl.step_frames(1)
            f_pre_pe = _render_no_text_rgba(hl)
            hdrs = hl.find_nodes(
                lambda n: n.get("type") == "button"
                and _is_effectively_visible(n)
                and "pack_header__" in (n.get("path") or "")
            )
            hx, hy = hl.node_center_phys(hdrs[0])
            hl.click_phys(hx, hy, settle_frames=1)
            hl.session.move_mouse(630.0, 2.0)
            f_t1_pe = _render_no_text_rgba(hl)
            frames_pe = []
            for _ in range(7):
                hl.step_frames(3)
                frames_pe.append(_render_no_text_rgba(hl))
            if "ResourcePackRow_Expand" in by_id:
                ok = _eval_mask("ResourcePackRow_Expand", f_pre_pe, f_t1_pe, frames_pe, check_allowed=True, check_motion=True)
                all_ok = all_ok and bool(ok)

            if "ResourcePackRow_Collapse" in by_id:
                hl.step_frames(8)
                hl.session.move_mouse(630.0, 2.0)
                hl.step_frames(1)
                f_pre_pc = _render_no_text_rgba(hl)
                hl.click_phys(hx, hy, settle_frames=1)
                hl.session.move_mouse(630.0, 2.0)
                f_t1_pc = _render_no_text_rgba(hl)
                frames_pc = []
                for _ in range(6):
                    hl.step_frames(2)
                    frames_pc.append(_render_no_text_rgba(hl))
                ok = _eval_mask("ResourcePackRow_Collapse", f_pre_pc, f_t1_pc, frames_pc, check_allowed=True, check_motion=True)
                all_ok = all_ok and bool(ok)

        # 12. OreSnackbar_Enter_Exit
        if "OreSnackbar_Enter_Exit" in by_id:
            reset_notification_queues()
            _mount(hl, EditWorldTemplate(worldId="world-2", initialTab="advanced"), settle_frames=38)
            hl.session.move_mouse(630.0, 2.0)
            hl.step_frames(1)
            f_pre_sb = _render_no_text_rgba(hl)
            queue_snackbar("已复制种子: -142857963", duration_ms=250.0)
            hl.step_frames(1)
            f_t1_sb = _render_no_text_rgba(hl)
            frames_sb = []
            for _ in range(20):
                hl.step_frames(3)
                frames_sb.append(_render_no_text_rgba(hl))
            ok = _eval_mask("OreSnackbar_Enter_Exit", f_pre_sb, f_t1_sb, frames_sb, check_allowed=True, check_motion=True)
            all_ok = all_ok and bool(ok)
            reset_notification_queues()

    expected_count = len(by_id)
    return {
        "passed": bool(all_ok and len(results) == expected_count and expected_count >= 12),
        "checked_masks": len(results),
        "total_manifest_masks": expected_count,
        "diff_threshold": diff_thr,
        "min_cluster_area": min_cluster_area,
        "results": results,
    }


def _run_compact_4x_dynamic_check():
    """Blind Spot 5: Verify core dynamic animations at 1920x1080@4x (480x270 logical Compact layout)."""
    with OreUiHeadlessSession(
        res={"phys_width": 1920, "phys_height": 1080, "gui_scale": 4.0},
        touch_mode=False,
        animations_enabled=True,
        oracle_bg=False,
    ) as hl:
        from oreui.templates.settings_screen import SettingsTemplate
        from oreui.templates.worlds_edit import EditWorldTemplate
        import pyreact.layout as layout_mod
        lt_cnt = [0]
        orig_lt = layout_mod.layout_tree

        def _cnt(*a, **kw):
            lt_cnt[0] += 1
            return orig_lt(*a, **kw)

        layout_mod.layout_tree = _cnt
        try:
            # 1. Settings Compact 4x: Acc -> KB switch has strictly 1 glint (NOT 2!) + 1st-visit fade + 0 layout_tree
            _mount(hl, SettingsTemplate(initialCategory="accessibility", inGame=False), settle_frames=36)
            kb = _find_text(hl, "键盘和鼠标", max_x=165.0)[0]
            hl.click_phys(*hl.logical_to_phys(kb["x"] + kb["w"] * 0.5, kb["y"] + kb["h"] * 0.5), settle_frames=1)
            lt_cnt[0] = 0
            max_glints = 0
            veil_alphas = []
            for _ in range(30):
                gs = hl.find_nodes(lambda n: "icon-highlight-spritesheet" in str(n.get("texture") or "") and _is_effectively_visible(n))
                if len(gs) > max_glints:
                    max_glints = len(gs)
                vs = hl.find_nodes(lambda n: "ore_cached_page_keyboard_and_mouse__" in (n.get("path") or "") and "sv_fade_veil__" in (n.get("path") or ""))
                if vs:
                    a = _ctrl_alpha(hl, vs[0]["path"])
                    if a is not None:
                        veil_alphas.append(round(a, 3))
                hl.step_frames(1)
            tab_lt = lt_cnt[0]

            # 2. EditWorld Compact 4x: Social Drawer 275ms open + close with 0 layout_tree
            _mount(hl, EditWorldTemplate(worldId="world-2", initialTab="general"), settle_frames=36)
            sbtns = hl.find_nodes(
                lambda n: n.get("type") == "button"
                and _is_effectively_visible(n)
                and _node_rect_logical(n)[1] <= 10.0
                and _node_rect_logical(n)[0] >= 380.0
            )
            hl.click_phys(*hl.node_center_phys(sbtns[0]), settle_frames=1)
            lt_cnt[0] = 0
            dr_xs = []
            for _ in range(16):
                dbs = hl.find_nodes(lambda n: "drawer_box_anim__" in (n.get("path") or "") and _is_effectively_visible(n))
                if dbs:
                    dr_xs.append(round(_node_rect_logical(dbs[0])[0], 1))
                hl.step_frames(1)
            dr_lt = lt_cnt[0]

            ok = (
                max_glints == 1
                and len(veil_alphas) >= 15
                and veil_alphas[0] > 0.4
                and veil_alphas[-1] <= 0.02
                and tab_lt == 0
                and len(set(dr_xs)) >= 6
                and dr_lt == 0
            )
            return {
                "passed": ok,
                "viewport": "1920x1080@4x",
                "max_simultaneous_glints": max_glints,
                "tab_fade_frames": len(veil_alphas),
                "tab_layout_tree": tab_lt,
                "drawer_distinct_x": len(set(dr_xs)),
                "drawer_layout_tree": dr_lt,
            }
        finally:
            layout_mod.layout_tree = orig_lt


def _crop_hash(hl, rect_logical):
    f = hl.session.render_rgba_fast(draw_placeholders=False, force_full=True)
    w, h = int(f["width"]), int(f["height"])
    s = float(hl.gui_scale)
    x0 = max(0, min(w, int(rect_logical[0] * s)))
    y0 = max(0, min(h, int(rect_logical[1] * s)))
    x1 = max(x0, min(w, int((rect_logical[0] + rect_logical[2]) * s)))
    y1 = max(y0, min(h, int((rect_logical[1] + rect_logical[3]) * s)))
    rgba = f["rgba"]
    stride = w * 4
    crop = b"".join(rgba[r * stride + x0 * 4:r * stride + x1 * 4] for r in range(y0, y1))
    return hash(crop)


def _find_text(hl, text, min_x=None, max_x=None):
    from verify_closed_loop import _collect_ore_text_nodes
    out = []
    for t in _collect_ore_text_nodes(hl):
        if t.get("occluded"):
            continue
        if t.get("text") != text:
            continue
        if min_x is not None and float(t.get("x", 0.0)) < float(min_x):
            continue
        if max_x is not None and float(t.get("x", 0.0)) > float(max_x):
            continue
        out.append(t)
    return out


# ---------------------------------------------------------------------------
# Manifest Coverage Audit
# ---------------------------------------------------------------------------

def check_animation_manifest():
    m = _load_json(_MANIFEST_PATH)
    rules = m.get("rules") or []
    cpa_rules = [r for r in rules if r.get("scope") == "checkpoint_a"]
    unbound = [r.get("id") for r in cpa_rules if not r.get("ch3b_test_id")]
    unique_ids = sorted(set(r.get("ch3b_test_id") for r in cpa_rules if r.get("ch3b_test_id")))
    animated_ids = [tid for tid in unique_ids if tid != "synced_native_bevel_2px"]
    return {
        "passed": len(unbound) == 0 and len(cpa_rules) >= 40,
        "total_rules": len(rules),
        "checkpoint_a_rules": len(cpa_rules),
        "unbound_rules": unbound,
        "unique_ch3b_ids": unique_ids,
        "animated_ch3b_ids": animated_ids,
    }


# ---------------------------------------------------------------------------
# Native Mojang `vanilla/ui/toast_screen.json` Ch1 Oracle Comparison
# ---------------------------------------------------------------------------

def _mount(hl, el, settle_frames=6):
    """Mount element while keeping PyreactMC navigator stack depth strictly 1 (avoids 16-screen cap)."""
    nav = hl.pyreact.navigator
    if getattr(nav, "depth", 0) > 0:
        nav.reset(el)
    else:
        nav.push(el)
    hl.step_frames(settle_frames)


def verify_native_toast_oracle():
    """Render real Mojang `vanilla/ui/toast_screen.json` snackbar & popup and compare against OreSnackbar / OreToast."""
    import shutil
    import tempfile

    with OreUiHeadlessSession(
        res={"phys_width": 1260, "phys_height": 720, "gui_scale": 2.0},
        animations_enabled=False,
        oracle_bg=True,
    ) as hl:
        from mcui_headless import HeadlessSession
        from oreui.components.overlays import OreSnackbar, OreToast

        pr = hl.pyreact

        @pr.Component
        def _SbOnly():
            return pr.Panel(
                style=pr.Style(width="100%", height="100%"),
                children=OreSnackbar(message="已复制构建版本信息", visible=True, durationMs=0),
            )

        _mount(hl, _SbOnly(), settle_frames=4)
        f_pyr_sb = hl.session.render_rgba_fast(draw_placeholders=False, bg_rgba=[49, 50, 51, 255], force_full=True)
        pyr_sb_metrics = _measure_non_bg_box(f_pyr_sb, (49, 50, 51), (31, 31, 31), (0, 0, 0), gui_scale=2.0)

        @pr.Component
        def _ToastOnly():
            return pr.Panel(
                style=pr.Style(width="100%", height="100%"),
                children=OreToast(title="成就解锁", message="获取木头", visible=True, durationMs=0),
            )

        _mount(hl, _ToastOnly(), settle_frames=4)
        f_pyr_pop = hl.session.render_rgba_fast(draw_placeholders=False, bg_rgba=[49, 50, 51, 255], force_full=True)
        pyr_pop_metrics = _measure_non_bg_box(f_pyr_pop, (49, 50, 51), (33, 33, 33), (0, 0, 0), gui_scale=2.0)

    # Render Mojang vanilla toast_screen.snackbar & popup via Rust headless engine
    tmp_pack = tempfile.mkdtemp(prefix="mcui_toast_oracle_")
    try:
        ui_dir = os.path.join(tmp_pack, "ui")
        os.makedirs(ui_dir)
        with io.open(os.path.join(ui_dir, "_ui_defs.json"), "w", encoding="utf-8") as f:
            f.write(unicode(json.dumps({"ui_defs": ["ui/toast_probe.json"]})))
        probe_ui = {
            "namespace": "toast_probe",
            "snackbar_scr": {
                "type": "screen",
                "controls": [{
                    "sb@toast_screen.snackbar": {
                        "$offset_anims": [],
                        "$alpha_anims": [],
                        "$background_alpha_anims": [],
                        "anchor_from": "bottom_middle",
                        "anchor_to": "bottom_middle",
                        "offset": [0, -24],
                    }
                }],
            },
            "popup_scr": {
                "type": "screen",
                "controls": [{
                    "pp@toast_screen.popup": {
                        "$popup_size": [160, 26],
                        "$offset_anims": [],
                        "$alpha_anims": [],
                        "$toast_anchor_from": "top_middle",
                        "$toast_anchor_to": "top_middle",
                        "$toast_offset": [0, 10],
                    }
                }],
            },
        }
        with io.open(os.path.join(ui_dir, "toast_probe.json"), "w", encoding="utf-8") as f:
            f.write(unicode(json.dumps(probe_ui)))

        cfg = {
            "game_data_root": _VANILLA_DATA_ROOT,
            "extra_packs": [tmp_pack],
            "phys_width": 1260,
            "phys_height": 720,
            "gui_scale": 2.0,
            "locale": "zh_CN",
        }
        with HeadlessSession(config=cfg, auto_install=False) as vs:
            vs.bridge.call("set_global_bindings", bindings={
                "#toast_title": "Copied to clipboard!",
                "#toast_subtitle": "Achievement unlocked",
                "#toast_subtitle_visible": True,
                "#text_padding_visible": False,
                "#button_visible": False,
                "#is_achievement": False,
                "#toast_font_type": "smooth",
            })
            vs.bridge.call("create_screen", screen_id="sb", screen_def="toast_probe.snackbar_scr", is_hud=False, push=True)
            vs.bridge.call("tick", dt=1.0 / 60.0)
            f_sb = vs.render_rgba_fast(draw_placeholders=False, bg_rgba=[49, 50, 51, 255], force_full=True)
            vanilla_sb_metrics = _measure_non_bg_box(f_sb, (49, 50, 51), (31, 31, 31), (0, 0, 0), gui_scale=2.0)

            vs.bridge.call("pop_screen", screen_id="sb")
            vs.bridge.call("create_screen", screen_id="pp", screen_def="toast_probe.popup_scr", is_hud=False, push=True)
            vs.bridge.call("tick", dt=1.0 / 60.0)
            f_pop = vs.render_rgba_fast(draw_placeholders=False, bg_rgba=[49, 50, 51, 255], force_full=True)
            vanilla_pop_metrics = _measure_non_bg_box(f_pop, (49, 50, 51), (33, 33, 33), (0, 0, 0), gui_scale=2.0)
    finally:
        shutil.rmtree(tmp_pack, ignore_errors=True)

    # Compare geometry & colors directly against live Mojang vanilla renders!
    sb_h_diff = abs(pyr_sb_metrics["logical_h"] - vanilla_sb_metrics["logical_h"])
    sb_bot_diff = abs(pyr_sb_metrics["bottom_margin"] - vanilla_sb_metrics["bottom_margin"])
    sb_ok = (
        sb_h_diff <= 2.5
        and sb_bot_diff <= 3.0
        and pyr_sb_metrics["primary_px"] >= 500
        and pyr_sb_metrics["shadow_px"] >= 100
        and vanilla_sb_metrics["primary_px"] >= 500
    )
    pop_top_diff = abs(pyr_pop_metrics["top_margin"] - vanilla_pop_metrics["top_margin"])
    pop_ok = (
        pop_top_diff <= 4.0
        and pyr_pop_metrics["logical_h"] >= 20.0
        and pyr_pop_metrics["primary_px"] >= 500
        and vanilla_pop_metrics["primary_px"] >= 500
    )
    return {
        "passed": bool(sb_ok and pop_ok),
        "snackbar": {
            "passed": sb_ok,
            "vanilla": vanilla_sb_metrics,
            "pyreact": pyr_sb_metrics,
            "height_diff_logical": round(sb_h_diff, 2),
            "bottom_margin_diff_logical": round(sb_bot_diff, 2),
        },
        "toast_popup": {
            "passed": pop_ok,
            "vanilla": vanilla_pop_metrics,
            "pyreact": pyr_pop_metrics,
            "top_margin_diff_logical": round(pop_top_diff, 2),
        },
    }


def _measure_non_bg_box(frame, bg_rgb, primary_rgb, shadow_rgb, gui_scale=2.0):
    w = int(frame["width"])
    h = int(frame["height"])
    rgba = frame["rgba"]
    br, bg, bb = bg_rgb
    pr, pg, pb = primary_rgb
    sr, sg, sb = shadow_rgb
    min_x, min_y = w, h
    max_x, max_y = -1, -1
    prim_cnt = 0
    shad_cnt = 0
    stride = w * 4
    # Scan every 2nd pixel in X & Y for speed (<15ms in Py2.7)
    for y in range(0, h, 2):
        row_off = y * stride
        for x in range(0, w, 2):
            off = row_off + x * 4
            r = ord(rgba[off])
            g = ord(rgba[off + 1])
            b = ord(rgba[off + 2])
            if abs(r - br) > 3 or abs(g - bg) > 3 or abs(b - bb) > 3:
                if x < min_x:
                    min_x = x
                if x > max_x:
                    max_x = x
                if y < min_y:
                    min_y = y
                if y > max_y:
                    max_y = y
                if abs(r - pr) <= 8 and abs(g - pg) <= 8 and abs(b - pb) <= 8:
                    prim_cnt += 4
                elif abs(r - sr) <= 6 and abs(g - sg) <= 6 and abs(b - sb) <= 6:
                    shad_cnt += 4
    if max_x < min_x:
        return {"logical_w": 0.0, "logical_h": 0.0, "top_margin": 0.0, "bottom_margin": 0.0, "primary_px": 0, "shadow_px": 0}
    s = float(gui_scale)
    return {
        "logical_w": round((max_x - min_x + 2) / s, 1),
        "logical_h": round((max_y - min_y + 2) / s, 1),
        "top_margin": round(min_y / s, 1),
        "bottom_margin": round((h - (max_y + 2)) / s, 1),
        "primary_px": prim_cnt,
        "shadow_px": shad_cnt,
    }


# ---------------------------------------------------------------------------
# Stage 14 Generalized M1 Gate: All Checkpoint A OrePageCache Eviction Invariance
# ---------------------------------------------------------------------------

def _verify_all_page_cache_evictions(hl, lt_cnt, _rec):
    """Generalized M1 OrePageCache Eviction Invariance Gate across ALL Checkpoint A templates.

    Covers:
      1. `SettingsTemplate(initialTab="accessibility", inGame=True, maxCached=8)`
         (1st-visit fade + store mutation `vid-hide-hand` + K=10 LRU eviction + revisit 0-fade &
         frame-0 visibility & store preservation & <=maxCached zero-zombie + fresh-session remount)
      2. `SettingsTemplate(initialTab="accessibility", inGame=False, maxCached=6)`
         (1st-visit fade + store mutation `vid-hide-hand` + K=8 main-menu LRU eviction + revisit
         0-fade & frame-0 visibility & store preservation & <=maxCached zero-zombie + fresh remount)
      3. `EditWorldTemplate(worldId="world-2", initialTab="general")`
         (hardcoded maxCached=8 over 7 tabs; verifies 1st-visit fade on `cheats`, store mutations
         `gameMode` & `cheatsEnabled`, full 7-tab sweep, revisit 0-fade & frame-0 visibility &
         store preservation & <=8 zero-zombie pages + fresh-session remount)
    """
    from oreui.core._page_cache import (
        is_page_cache_eager_preload,
        is_page_cache_incremental_preload,
        set_page_cache_eager_preload,
        set_page_cache_incremental_preload,
    )
    from oreui.templates.settings_screen import SettingsTemplate
    from oreui.templates.worlds_edit import EditWorldTemplate
    from verify_closed_loop import _scroll_right_pane

    def _inspect_cached_pages():
        containers = []
        page_keys = []
        vis_keys = []
        for n in hl.all_nodes():
            p = n.get("path") or ""
            base = p.rsplit("/", 1)[-1]
            if base.startswith("ore_cached_page_"):
                containers.append(n)
                pk = base.split("__", 1)[0]
                page_keys.append(pk)
                if _is_effectively_visible(n):
                    vis_keys.append(pk)
        return {
            "count": len(containers),
            "unique_keys": len(set(page_keys)),
            "keys": sorted(set(page_keys)),
            "visible_count": len(vis_keys),
            "visible_keys": vis_keys,
            "zero_zombies": bool(len(containers) == len(set(page_keys)) and len(vis_keys) == 1),
        }

    def _click_sidebar_tab(tab_label, settle_frames=3):
        lsvs = [
            n for n in hl.find_nodes(lambda x: x.get("type") == "scroll_view" and _is_effectively_visible(x))
            if _node_rect_logical(n)[0] < 80.0 and _node_rect_logical(n)[2] < 240.0
        ]
        lsv_ctrl = (
            hl.session.context.get_top_screen().GetBaseUIControl(lsvs[0]["path"]).asScrollView()
            if lsvs else None
        )
        hit = None
        for sp_y in (0.0, 70.0, 140.0, 210.0, 280.0, 350.0, 420.0):
            all_cands = [
                t for t in _find_text(hl, tab_label, max_x=200.0)
                if 28.0 <= float(t.get("y", 0.0)) <= 338.0
            ]
            # Prefer real OreSideMenu item buttons (`sm_item_*`) so section headers like "通用" are never clicked!
            sm_cands = [t for t in all_cands if "/sm_item_" in (t.get("native_path") or "")]
            if sm_cands:
                hit = sm_cands[0]
                break
            if lsv_ctrl is not None and hasattr(lsv_ctrl, "SetScrollViewPos"):
                lsv_ctrl.SetScrollViewPos(sp_y)
                hl.step_frames(1)
        if hit is None:
            raise AssertionError("Could not locate sidebar tab %r" % (tab_label,))
        tx, ty = hl.logical_to_phys(hit["x"] + hit["w"] * 0.5, hit["y"] + hit["h"] * 0.5)
        hl.click_phys(tx, ty, settle_frames=settle_frames)
        hl.session.move_mouse(630.0, 2.0)

    def _sample_page_first_visit_fade(page_key):
        page_token = "ore_cached_page_%s__" % page_key
        lt_cnt[0] = 0
        alphas = []
        last_vis = True
        for _fi in range(34):
            vs = hl.find_nodes(
                lambda n: page_token in (n.get("path") or "")
                and "sv_fade_veil__" in (n.get("path") or "")
            )
            if vs:
                vp = vs[0]["path"]
                a = _ctrl_alpha(hl, vp)
                if a is not None:
                    alphas.append(round(a, 3))
                last_vis = _is_effectively_visible(vs[0])
            hl.step_frames(1)
        return alphas, last_vis, lt_cnt[0]

    def _is_valid_fade_in(alphas, end_vis, lt_calls):
        return bool(
            len(alphas) >= 20
            and alphas[0] > 0.50
            and alphas[-1] <= 0.01
            and (not end_vis)
            and len(set(alphas)) >= 10
            and lt_calls == 0
        )

    def _sample_revisit_no_fade(page_key, expected_text, min_x=200.0, require_unmounted_veil=True):
        page_token = "ore_cached_page_%s__" % page_key
        revisit_veil_max = 0
        revisit_active_veil_max = 0
        revisit_max_veil_alpha = 0.0
        revisit_page_mounted = False
        revisit_content_visible = False
        for _fi in range(6):
            rv = hl.find_nodes(
                lambda n: page_token in (n.get("path") or "")
                and "sv_fade_veil__" in (n.get("path") or "")
            )
            if len(rv) > revisit_veil_max:
                revisit_veil_max = len(rv)
            active_cnt = 0
            for vn in rv:
                va = float(_ctrl_alpha(hl, vn["path"]) or 0.0)
                if va > revisit_max_veil_alpha:
                    revisit_max_veil_alpha = va
                if _is_effectively_visible(vn) or va > 0.01:
                    active_cnt += 1
            if active_cnt > revisit_active_veil_max:
                revisit_active_veil_max = active_cnt
            if _fi == 0:
                revisit_page_mounted = len(
                    hl.find_nodes(lambda n: page_token in (n.get("path") or "") and _is_effectively_visible(n))
                ) > 0
                revisit_content_visible = bool(_find_text(hl, expected_text, min_x=min_x))
            hl.step_frames(1)
        no_replay = (revisit_veil_max == 0) if require_unmounted_veil else (
            revisit_active_veil_max == 0 and revisit_max_veil_alpha <= 0.01
        )
        return {
            "veil_max": revisit_veil_max,
            "active_veil_max": revisit_active_veil_max,
            "max_veil_alpha": round(revisit_max_veil_alpha, 4),
            "page_mounted_f0": revisit_page_mounted,
            "content_visible_f0": revisit_content_visible,
            "ok": bool(no_replay and revisit_page_mounted and revisit_content_visible),
        }

    def _find_switch_state(path_substr, max_y=None):
        btns = []
        for n in hl.find_nodes(lambda x: path_substr in (x.get("path") or "") and _is_effectively_visible(x)):
            if n.get("type") != "button":
                continue
            r = _node_rect_logical(n)
            if 24.0 <= r[2] <= 36.0 and 12.0 <= r[3] <= 20.0:
                if max_y is None or r[1] <= float(max_y):
                    btns.append((r[1], n))
        if not btns:
            return None, None
        btns.sort(key=lambda pair: pair[0])
        btn = btns[0][1]
        prefix = (btn.get("path") or "") + "/"
        is_on = None
        for n in hl.find_nodes(lambda x: (x.get("path") or "").startswith(prefix) and _is_effectively_visible(x)):
            tex = str(n.get("texture") or "")
            if "switch_on" in tex:
                is_on = True
                break
            if "switch_off" in tex:
                is_on = False
                break
        return is_on, btn

    def _run_settings_eviction_case(in_game, max_cached, evict_tabs):
        # 1. Mount SettingsTemplate(initialTab="accessibility", inGame=..., maxCached=...)
        hl.push_element(hl.pyreact.Panel(style=hl.pyreact.Style(width="100%", height="100%")), settle_frames=2)
        hl.push_element(
            SettingsTemplate(initialTab="accessibility", inGame=in_game, maxCached=max_cached),
            settle_frames=38,
        )

        # 2. 1st visit to "video" -> MUST play 500ms fade-in once with 0 layout_tree
        _click_sidebar_tab("视频", settle_frames=1)
        v1_alphas, v1_end_vis, v1_lt = _sample_page_first_visit_fade("video")
        v1_ok = _is_valid_fade_in(v1_alphas, v1_end_vis, v1_lt)

        # 3. Mutate store setting `vid-hide-hand` (False -> True) on "video"
        _scroll_right_pane(hl, pos_logical=120.0)
        sw_before, sw_btn = _find_switch_state("cw_bl_vid_hide_hand__")
        mutated_ok = False
        if sw_before is False and sw_btn is not None:
            hl.click_phys(*hl.node_center_phys(sw_btn), settle_frames=20)
            hl.session.move_mouse(630.0, 2.0)
            sw_after, _ = _find_switch_state("cw_bl_vid_hide_hand__")
            mutated_ok = (sw_after is True)

        # 4. Visit K = maxCached + 2 distinct tabs so "video" is strictly evicted from LRU
        max_live_pages = 0
        all_zero_zombies = True
        for tlbl in evict_tabs:
            _click_sidebar_tab(tlbl, settle_frames=3)
            pg = _inspect_cached_pages()
            if pg["count"] > max_live_pages:
                max_live_pages = pg["count"]
            if (not pg["zero_zombies"]) or (pg["count"] > max_cached):
                all_zero_zombies = False

        video_nodes_before_revisit = hl.find_nodes(
            lambda n: "ore_cached_page_video__" in (n.get("path") or "")
        )
        evicted_ok = (len(video_nodes_before_revisit) == 0)

        # 5. Revisit "video" after eviction -> assert 0 fade replay, f0 visible, store preserved, <= maxCached
        _click_sidebar_tab("视频", settle_frames=1)
        rev = _sample_revisit_no_fade("video", "校准", min_x=200.0)
        pg_revisit = _inspect_cached_pages()
        if pg_revisit["count"] > max_live_pages:
            max_live_pages = pg_revisit["count"]
        cache_bound_ok = bool(
            all_zero_zombies
            and pg_revisit["zero_zombies"]
            and pg_revisit["count"] <= max_cached
            and max_live_pages <= max_cached
        )
        _scroll_right_pane(hl, pos_logical=120.0)
        sw_revisit, _ = _find_switch_state("cw_bl_vid_hide_hand__")
        store_preserved = bool(mutated_ok and sw_revisit is True)

        # 6. Remount fresh SettingsTemplate -> new session MUST fade-in once & start with clean default store
        hl.push_element(hl.pyreact.Panel(style=hl.pyreact.Style(width="100%", height="100%")), settle_frames=2)
        hl.push_element(
            SettingsTemplate(initialTab="accessibility", inGame=in_game, maxCached=max_cached),
            settle_frames=38,
        )
        _click_sidebar_tab("视频", settle_frames=1)
        fresh_alphas, fresh_end_vis, fresh_lt = _sample_page_first_visit_fade("video")
        fresh_ok = _is_valid_fade_in(fresh_alphas, fresh_end_vis, fresh_lt)
        _scroll_right_pane(hl, pos_logical=120.0)
        sw_fresh, _ = _find_switch_state("cw_bl_vid_hide_hand__")
        fresh_store_isolated = (sw_fresh is False)

        passed = bool(
            v1_ok
            and evicted_ok
            and rev["ok"]
            and store_preserved
            and cache_bound_ok
            and fresh_ok
            and fresh_store_isolated
        )
        return {
            "passed": passed,
            "in_game": bool(in_game),
            "max_cached": int(max_cached),
            "visited_k_tabs": len(evict_tabs),
            "v1_start": v1_alphas[0] if v1_alphas else None,
            "v1_end": v1_alphas[-1] if v1_alphas else None,
            "v1_ok": v1_ok,
            "evicted_video_nodes": len(video_nodes_before_revisit),
            "revisit_veil_nodes": rev["veil_max"],
            "revisit_content_f0": rev["content_visible_f0"],
            "store_mutated_before_evict": mutated_ok,
            "store_state_preserved": store_preserved,
            "cached_page_count": pg_revisit["count"],
            "max_live_page_count": max_live_pages,
            "zero_zombie_pages": cache_bound_ok,
            "fresh_start": fresh_alphas[0] if fresh_alphas else None,
            "fresh_end": fresh_alphas[-1] if fresh_alphas else None,
            "fresh_ok": fresh_ok,
            "fresh_store_isolated": fresh_store_isolated,
        }

    def _run_edit_world_page_cache_case():
        ew_max_cached = 8  # EditWorldTemplate configures OrePageCache(maxCached=8) across 7 tabs
        survival_desc = "探索自己建造、收集、制作的神秘世界，与怪物战斗。"

        hl.push_element(hl.pyreact.Panel(style=hl.pyreact.Style(width="100%", height="100%")), settle_frames=2)
        hl.push_element(EditWorldTemplate(worldId="world-2", initialTab="general"), settle_frames=38)

        # 1. Mutate `gameMode` on "general" (Creative=1 -> Survival=0)
        gm_before_survival = bool(_find_text(hl, survival_desc, min_x=200.0))
        surv_hits = _find_text(hl, "生存", min_x=200.0)
        assert surv_hits, "Could not locate 生存 segmented button on EditWorld general tab"
        sh = surv_hits[0]
        hl.click_phys(*hl.logical_to_phys(sh["x"] + sh["w"] * 0.5, sh["y"] + sh["h"] * 0.5), settle_frames=6)
        hl.session.move_mouse(630.0, 2.0)
        gm_mutated = (not gm_before_survival) and bool(_find_text(hl, survival_desc, min_x=200.0))

        # 2. 1st visit to "cheats" -> MUST play 500ms fade-in once with 0 layout_tree
        _click_sidebar_tab("无敌模式", settle_frames=1)
        ch_v1_alphas, ch_v1_end_vis, ch_v1_lt = _sample_page_first_visit_fade("cheats")
        ch_v1_ok = _is_valid_fade_in(ch_v1_alphas, ch_v1_end_vis, ch_v1_lt)

        # 3. Mutate `cheatsEnabled` on "cheats" (False -> True)
        ch_before, ch_btn = _find_switch_state("ore_cached_page_cheats__", max_y=80.0)
        ch_mutated = False
        if ch_before is False and ch_btn is not None:
            hl.click_phys(*hl.node_center_phys(ch_btn), settle_frames=20)
            hl.session.move_mouse(630.0, 2.0)
            ch_after, _ = _find_switch_state("ore_cached_page_cheats__", max_y=80.0)
            ch_mutated = (ch_after is True)

        # 4. Sweep ALL remaining 5 EditWorld tabs (all 7 tabs visited) & verify <= maxCached + zero zombies
        remaining_tabs = ("高级", "多人游戏", "资源包", "行为包", "实验性游戏内容")
        max_live_pages = 0
        all_zero_zombies = True
        for tlbl in remaining_tabs:
            _click_sidebar_tab(tlbl, settle_frames=3)
            pg = _inspect_cached_pages()
            if pg["count"] > max_live_pages:
                max_live_pages = pg["count"]
            if (not pg["zero_zombies"]) or (pg["count"] > ew_max_cached):
                all_zero_zombies = False

        # 5. Revisit "general" -> 0 active fade replay, f0 visible, `gameMode==0` preserved, <=8 zero zombies
        _click_sidebar_tab("通用", settle_frames=1)
        rev_gen = _sample_revisit_no_fade("general", "世界名称", min_x=200.0, require_unmounted_veil=False)
        gm_preserved = bool(gm_mutated and _find_text(hl, survival_desc, min_x=200.0))
        pg_gen = _inspect_cached_pages()

        # 6. Revisit "cheats" -> 0 active fade replay, f0 visible, `cheatsEnabled==True` preserved, <=8 zero zombies
        _click_sidebar_tab("无敌模式", settle_frames=1)
        rev_ch = _sample_revisit_no_fade("cheats", "无敌模式", min_x=200.0, require_unmounted_veil=False)
        ch_revisit, _ = _find_switch_state("ore_cached_page_cheats__", max_y=80.0)
        ch_preserved = bool(ch_mutated and ch_revisit is True)
        pg_ch = _inspect_cached_pages()
        if pg_ch["count"] > max_live_pages:
            max_live_pages = pg_ch["count"]
        cache_bound_ok = bool(
            all_zero_zombies
            and pg_gen["zero_zombies"]
            and pg_ch["zero_zombies"]
            and pg_ch["count"] == 7
            and max_live_pages <= ew_max_cached
        )

        # 7. Remount fresh EditWorldTemplate -> new session plays 1st-visit fade on "cheats" & clean store
        hl.push_element(hl.pyreact.Panel(style=hl.pyreact.Style(width="100%", height="100%")), settle_frames=2)
        hl.push_element(EditWorldTemplate(worldId="world-2", initialTab="general"), settle_frames=38)
        _click_sidebar_tab("无敌模式", settle_frames=1)
        ch_fresh_alphas, ch_fresh_end_vis, ch_fresh_lt = _sample_page_first_visit_fade("cheats")
        ch_fresh_ok = _is_valid_fade_in(ch_fresh_alphas, ch_fresh_end_vis, ch_fresh_lt)
        ch_fresh_sw, _ = _find_switch_state("ore_cached_page_cheats__", max_y=80.0)
        fresh_store_isolated = (ch_fresh_sw is False)

        passed = bool(
            ch_v1_ok
            and rev_gen["ok"]
            and rev_ch["ok"]
            and gm_preserved
            and ch_preserved
            and cache_bound_ok
            and ch_fresh_ok
            and fresh_store_isolated
        )
        return {
            "passed": passed,
            "max_cached": ew_max_cached,
            "total_tabs_visited": 7,
            "supports_max_cached_prop": False,
            "cheats_v1_start": ch_v1_alphas[0] if ch_v1_alphas else None,
            "cheats_v1_end": ch_v1_alphas[-1] if ch_v1_alphas else None,
            "cheats_v1_ok": ch_v1_ok,
            "revisit_general_active_veils": rev_gen["active_veil_max"],
            "revisit_general_veil_alpha": rev_gen["max_veil_alpha"],
            "revisit_general_content_f0": rev_gen["content_visible_f0"],
            "revisit_cheats_active_veils": rev_ch["active_veil_max"],
            "revisit_cheats_veil_alpha": rev_ch["max_veil_alpha"],
            "revisit_cheats_content_f0": rev_ch["content_visible_f0"],
            "game_mode_preserved": gm_preserved,
            "cheats_enabled_preserved": ch_preserved,
            "cached_page_count": pg_ch["count"],
            "max_live_page_count": max_live_pages,
            "zero_zombie_pages": cache_bound_ok,
            "fresh_cheats_start": ch_fresh_alphas[0] if ch_fresh_alphas else None,
            "fresh_cheats_end": ch_fresh_alphas[-1] if ch_fresh_alphas else None,
            "fresh_ok": ch_fresh_ok,
            "fresh_store_isolated": fresh_store_isolated,
        }

    prev_inc = is_page_cache_incremental_preload()
    prev_eager = is_page_cache_eager_preload()
    set_page_cache_incremental_preload(False)
    set_page_cache_eager_preload(False)
    try:
        ingame_res = _run_settings_eviction_case(
            in_game=True,
            max_cached=8,
            evict_tabs=("键盘和鼠标", "控制器", "轻触", "队伍", "通用", "音频", "全局资源", "语言", "存储", "账户"),
        )
        main_res = _run_settings_eviction_case(
            in_game=False,
            max_cached=6,
            evict_tabs=("键盘和鼠标", "控制器", "轻触", "队伍", "通用", "音频", "全局资源", "语言"),
        )
        ew_res = _run_edit_world_page_cache_case()

        all_passed = bool(ingame_res["passed"] and main_res["passed"] and ew_res["passed"])

        # Preserve exact legacy check name `SettingsTab_EvictionRevisit_NoFadeReplay` + existing fields
        # alongside generalized per-template fields so downstream parsers stay 100% compatible.
        _rec("SettingsTab_EvictionRevisit_NoFadeReplay", "ScrollView_FirstVisit_500ms_FadeIn", ingame_res["passed"], {
            "v1_start": ingame_res["v1_start"],
            "v1_end": ingame_res["v1_end"],
            "evicted_video_nodes": ingame_res["evicted_video_nodes"],
            "revisit_veil_nodes": ingame_res["revisit_veil_nodes"],
            "revisit_content_f0": ingame_res["revisit_content_f0"],
            "fresh_start": ingame_res["fresh_start"],
            "fresh_end": ingame_res["fresh_end"],
            "visited_k_tabs": ingame_res["visited_k_tabs"],
            "max_cached": ingame_res["max_cached"],
            "cached_page_count": ingame_res["cached_page_count"],
            "max_live_page_count": ingame_res["max_live_page_count"],
            "zero_zombie_pages": ingame_res["zero_zombie_pages"],
            "store_state_preserved": ingame_res["store_state_preserved"],
            "fresh_store_isolated": ingame_res["fresh_store_isolated"],
            "templates_verified": 3,
            "all_templates_passed": all_passed,
        })
        _rec("SettingsMainMenu_EvictionRevisit_NoFadeReplay", "ScrollView_FirstVisit_500ms_FadeIn", main_res["passed"], main_res)
        _rec("EditWorld_PageCache_Revisit_Invariance", "ScrollView_FirstVisit_500ms_FadeIn", ew_res["passed"], ew_res)

        return {
            "passed": all_passed,
            "templates_verified": 3,
            "settings_ingame_max8": ingame_res,
            "settings_main_max6": main_res,
            "edit_world_max8": ew_res,
        }
    finally:
        set_page_cache_incremental_preload(prev_inc)
        set_page_cache_eager_preload(prev_eager)


# ---------------------------------------------------------------------------
# Full-Trajectory 60Hz Equivalence Suite (ALL 18 Animated ch3b_test_ids!)
# ---------------------------------------------------------------------------

def run_channel3b_trajectory_v2():
    """Run manifest completeness, 26 full-trajectory 60Hz checks, 12/12 masks, 9 steady-state & G3 ROI pixel audit."""
    manifest_res = check_animation_manifest()
    checks = []
    covered_ch3b = set()
    roi_pixel_audits = {}

    am_manifest_p = os.path.join(_ANIM_MASKS_DIR, "manifest.json")
    am_by_id = {}
    if os.path.isfile(_to_unicode_path(am_manifest_p)):
        am_doc = _load_json(am_manifest_p)
        for ent in (am_doc.get("animations") or []):
            if isinstance(ent, dict) and ent.get("anim_id"):
                am_by_id[ent["anim_id"]] = ent

    def _rec(traj_id, ch3b_id, ok, detail):
        covered_ch3b.add(ch3b_id)
        entry = {"trajectory_id": traj_id, "ch3b_test_id": ch3b_id, "passed": bool(ok)}
        entry.update(detail)
        checks.append(entry)
        _safe_print("  [%s] %-38s | %s" % (
            "PASS" if ok else "FAIL",
            traj_id,
            json.dumps(detail, ensure_ascii=True)[:110],
        ))

    def _rec_roi_audit(audit_id, res):
        roi_pixel_audits[audit_id] = {
            "passed": bool(res["passed"]),
            "checked": int(res["checked"]),
            "max_mae": float(res["max_mae"]),
            "mean_mae": float(res["mean_mae"]),
            "max_mismatch_ratio": float(res["max_mismatch_ratio"]),
            "mean_mismatch_ratio": float(res["mean_mismatch_ratio"]),
            "bound_max_mae": float(res["bound_max_mae"]),
            "frames": res.get("frames") or [],
        }

    with OreUiHeadlessSession(
        res={"phys_width": 1260, "phys_height": 720, "gui_scale": 2.0},
        touch_mode=False,
        animations_enabled=True,
        oracle_bg=False,
    ) as hl:
        import pyreact.layout as layout_mod
        from oreui.components.inputs import OreTextField
        from oreui.components.overlays import OreSnackbarHost, OreToastHost
        from oreui.components.selection import HardcoreSwitch
        from oreui.core._notifications import queue_snackbar, queue_toast, reset_notification_queues
        from oreui.templates.settings_screen import SettingsTemplate
        from oreui.templates.worlds_edit import EditWorldTemplate
        from verify_closed_loop import _click_pack_tab, _scroll_right_pane

        lt_cnt = [0]
        orig_lt = layout_mod.layout_tree

        def _cnt_lt(*a, **kw):
            lt_cnt[0] += 1
            return orig_lt(*a, **kw)

        layout_mod.layout_tree = _cnt_lt
        try:
            hl.push_element = lambda el, settle_frames=6: _mount(hl, el, settle_frames=settle_frames)
            # --- 1. OreSwitch_250ms (ON & OFF) — real 60Hz thumb X L_inf + full 60Hz ROI pixel audit! ---
            for tid, click_twice in (("OreSwitch_250ms", False), ("OreSwitch_250ms_off", True)):
                ref = _load_traj(tid)
                ref_anim_xs = [float(y) for p, y in zip(ref["phases"], ref["y_ref"]) if p in ("pointer_down", "anim", "post_settle")]
                hl.push_element(SettingsTemplate(initialCategory="accessibility", inGame=False), settle_frames=38)
                sws = hl.find_nodes(
                    lambda n: n.get("type") == "button"
                    and _is_effectively_visible(n)
                    and _node_rect_logical(n)[0] >= 400.0
                    and 26.0 <= _node_rect_logical(n)[2] <= 34.0
                    and 14.0 <= _node_rect_logical(n)[3] <= 18.0
                )
                sws.sort(key=lambda n: _node_rect_logical(n)[1])
                sw = sws[0]
                sw_prefix = (sw.get("path") or "") + "/"
                sx, sy = hl.node_center_phys(sw)
                if click_twice:
                    hl.click_phys(sx, sy, settle_frames=22)
                hl.session.move_mouse(630.0, 2.0)
                hl.step_frames(1)
                hl.click_phys(sx, sy, settle_frames=1)
                hl.session.move_mouse(630.0, 2.0)
                lt_cnt[0] = 0
                thumb_xs = []
                py_frames_ms = {}
                end_x = 0.0 if click_twice else 14.0
                for fi in range(13):  # strictly mid-animation frames (<233ms, before rerender_on_end!)
                    th = hl.find_nodes(
                        lambda n: (n.get("path") or "").startswith(sw_prefix)
                        and "sw_anim_thumb__" in (n.get("path") or "")
                        and _is_effectively_visible(n)
                    )
                    thumb_xs.append(round(float((th[0].get("pos") or [end_x, 0.0])[0]), 2) if th else end_x)
                    py_frames_ms[round(fi * 1000.0 / 60.0, 1)] = _render_no_text_rgba(hl)
                    hl.step_frames(1)
                sw_lt = lt_cnt[0]
                for fi in range(13, 18):
                    py_frames_ms[round(fi * 1000.0 / 60.0, 1)] = _render_no_text_rgba(hl)
                    hl.step_frames(1)
                thumb_xs.append(end_x)
                # Compare relative displacement from final resting position (handles Chromium's -1/-2px border-box origin)
                pyr_dx = [round(v - end_x, 2) for v in thumb_xs]
                ref_end = float(ref_anim_xs[-1])
                ref_dx = [round(v - ref_end, 2) for v in ref_anim_xs[:len(pyr_dx)]]
                linf_sw, _, _, _ = _best_shift_linf(pyr_dx, ref_dx, max_shift=2)
                kf_cmp = _compare_roi_keyframes_against_ref(ref, py_frames_ms, max_mae=16.0)
                _rec_roi_audit(tid, kf_cmp)
                ok = (len(set(thumb_xs)) >= 3 and linf_sw <= 1.5 and sw_lt == 0 and kf_cmp["passed"])
                _rec(tid, "OreSwitch_250ms", ok, {
                    "linf_x_px": linf_sw,
                    "unique_x": sorted(set(thumb_xs)),
                    "roi_png_mae": kf_cmp["max_mae"],
                    "roi_png_checked": kf_cmp["checked"],
                    "layout_tree_calls": sw_lt,
                })

            # --- 2. OreSlider_PC_TrackClick_0msHold (Full 60Hz curve L_inf + ROI pixel audit!) ---
            ref_sl0 = _load_traj("OreSlider_PC_TrackClick_0msHold")
            ref_curve0 = ref_sl0["secondary_metrics"]["anim_curve_samples_pct"]
            hl.push_element(SettingsTemplate(initialCategory="audio", inGame=False), settle_frames=38)
            sls = hl.find_nodes(lambda n: n.get("type") == "slider" and _is_effectively_visible(n))
            sls.sort(key=lambda n: _node_rect_logical(n)[1])
            sl = sls[0]
            sl_path = sl["path"]
            tx24, ty24 = _slider_norm_phys(hl, sl, 0.24)
            v_pre = _slider_vis_pct(hl, sl_path)
            hl.session.move_mouse(630.0, 2.0)
            sl0_frames_ms = {0.0: _render_no_text_rgba(hl)}
            hl.session.move_mouse(tx24, ty24)
            hl.session.mouse_down(tx24, ty24, button=0)
            v_down = _slider_vis_pct(hl, sl_path)
            hl.session.mouse_up(tx24, ty24, button=0)
            hl.session.move_mouse(630.0, 2.0)
            # Frame 1 flushes the user's React onChange("24%") text update; all subsequent spring frames MUST have 0 layout_tree!
            hl.step_frames(1)
            lt_cnt[0] = 0
            pyr0 = [v_down, _slider_vis_pct(hl, sl_path)]
            sl0_frames_ms[round(1000.0 / 60.0, 1)] = _render_no_text_rgba(hl)
            for fi in range(len(ref_curve0) - 2):
                hl.step_frames(1)
                pyr0.append(_slider_vis_pct(hl, sl_path))
                sl0_frames_ms[round((fi + 2) * 1000.0 / 60.0, 1)] = _render_no_text_rgba(hl)
            sl0_lt = lt_cnt[0]
            post0 = []
            for _ in range(8):
                hl.step_frames(1)
                post0.append(_slider_vis_pct(hl, sl_path))
            sl0_frames_ms[300.0] = _render_no_text_rgba(hl)
            linf0, dy_pyr0, dy_ref0, sh0 = _best_shift_linf(pyr0, ref_curve0, max_shift=1)
            kf0_cmp = _compare_roi_keyframes_against_ref(ref_sl0, sl0_frames_ms, max_mae=6.0)
            _rec_roi_audit("OreSlider_PC_TrackClick_0msHold", kf0_cmp)
            no_tele0 = abs(v_down - v_pre) <= 2.0
            no_rew0 = (pyr0[1] <= pyr0[0] + 0.5)
            overshoot0 = min(pyr0) < pyr0[-1] - 0.5
            post_drift0 = max(post0) - min(post0)
            ok0 = (no_tele0 and no_rew0 and overshoot0 and linf0 <= 3.5 and dy_pyr0 <= dy_ref0 + 4.0 and post_drift0 <= 0.5 and sl0_lt == 0 and kf0_cmp["passed"])
            _rec("OreSlider_PC_TrackClick_0msHold", "OreSlider_PC_TrackClick", ok0, {
                "linf_pct": linf0, "max_dy_pyr": dy_pyr0, "max_dy_ref": dy_ref0,
                "shift": sh0, "no_teleport": no_tele0, "no_rewind": no_rew0,
                "overshoot": overshoot0, "post_drift": round(post_drift0, 3),
                "roi_png_mae": kf0_cmp["max_mae"], "roi_png_checked": kf0_cmp["checked"],
                "layout_tree_calls": sl0_lt,
            })

            # --- 3. OreSlider_PC_TrackClick_150msHold (Zero rewind across 150ms hold + release + ROI audit!) ---
            ref_sl150 = _load_traj("OreSlider_PC_TrackClick_150msHold")
            hl.push_element(SettingsTemplate(initialCategory="audio", inGame=False), settle_frames=38)
            sl = sorted(hl.find_nodes(lambda n: n.get("type") == "slider" and _is_effectively_visible(n)), key=lambda n: _node_rect_logical(n)[1])[0]
            sl_path = sl["path"]
            tx24, ty24 = _slider_norm_phys(hl, sl, 0.24)
            hl.session.move_mouse(630.0, 2.0)
            sl150_frames_ms = {0.0: _render_no_text_rgba(hl)}
            hl.session.move_mouse(tx24, ty24)
            hl.session.mouse_down(tx24, ty24, button=0)
            v_d150 = _slider_vis_pct(hl, sl_path)
            hl.step_frames(1)  # flush React onChange label commit
            lt_cnt[0] = 0
            pyr150 = [v_d150, _slider_vis_pct(hl, sl_path)]
            sl150_frames_ms[round(1000.0 / 60.0, 1)] = _render_no_text_rgba(hl)
            for fi in range(8):  # complete 150ms hold (9 frames total)
                hl.step_frames(1)
                pyr150.append(_slider_vis_pct(hl, sl_path))
                sl150_frames_ms[round((fi + 2) * 1000.0 / 60.0, 1)] = _render_no_text_rgba(hl)
            v_before_up = pyr150[-1]
            hl.session.mouse_up(tx24, ty24, button=0)
            hl.session.move_mouse(630.0, 2.0)
            for fi in range(18):
                hl.step_frames(1)
                pyr150.append(_slider_vis_pct(hl, sl_path))
                if fi < 12:
                    sl150_frames_ms[round((fi + 10) * 1000.0 / 60.0, 1)] = _render_no_text_rgba(hl)
            v_after_up = pyr150[10]
            sl150_lt = lt_cnt[0]
            sl150_frames_ms[300.0] = _render_no_text_rgba(hl)
            # Compare entire spring curve (0..18) directly against official 300ms spring curve!
            linf150, dy_pyr150, dy_ref150, _ = _best_shift_linf(pyr150[:len(ref_curve0)], ref_curve0, max_shift=1)
            kf150_cmp = _compare_roi_keyframes_against_ref(ref_sl150, sl150_frames_ms, max_mae=6.0)
            _rec_roi_audit("OreSlider_PC_TrackClick_150msHold", kf150_cmp)
            no_rew150 = (v_after_up <= v_before_up + 1.5)  # Moving down 100->24; never rewinds upward toward 100!
            ok150 = (no_rew150 and linf150 <= 3.5 and abs(pyr150[-1] - 24.0) <= 2.0 and sl150_lt == 0 and kf150_cmp["passed"])
            _rec("OreSlider_PC_TrackClick_150msHold", "OreSlider_PC_TrackClick", ok150, {
                "linf_pct": linf150, "v_before_up": v_before_up, "v_after_up": v_after_up,
                "no_rewind": no_rew150, "end_pct": pyr150[-1],
                "roi_png_mae": kf150_cmp["max_mae"], "roi_png_checked": kf150_cmp["checked"],
                "layout_tree_calls": sl150_lt,
            })

            # --- 4. OreSlider_PC_Drag_0ms (0ms linear tracking, zero post-release bounce + ROI audit!) ---
            ref_drag = _load_traj("OreSlider_PC_Drag_0ms")
            hl.push_element(SettingsTemplate(initialCategory="audio", inGame=False), settle_frames=38)
            sl = sorted(hl.find_nodes(lambda n: n.get("type") == "slider" and _is_effectively_visible(n)), key=lambda n: _node_rect_logical(n)[1])[0]
            sl_path = sl["path"]
            x99, ymid = _slider_norm_phys(hl, sl, 0.99)
            hl.session.move_mouse(x99, ymid)
            hl.session.mouse_down(x99, ymid, button=0)
            hl.step_frames(1)
            lt_cnt[0] = 0
            drag_steps = [1.0 - (0.75 * i / 12.0) for i in range(1, 13)]
            drag_frames_ms = {0.0: _render_no_text_rgba(hl)}
            max_lag = 0.0
            for idx_d, frac in enumerate(drag_steps, 1):
                px, _ = _slider_norm_phys(hl, sl, frac)
                hl.session.move_mouse(px, ymid)
                hl.step_frames(1)
                vp = _slider_vis_pct(hl, sl_path)
                sp = float(hl.session.context.get_top_screen().GetBaseUIControl(sl_path).asSlider().GetSliderValue()) * 100.0
                max_lag = max(max_lag, abs(vp - sp))
                drag_frames_ms[round(idx_d * 1000.0 / 60.0, 1)] = _render_no_text_rgba(hl)
            hl.session.mouse_up(*_slider_norm_phys(hl, sl, 0.25), button=0)
            hl.session.move_mouse(630.0, 2.0)
            hl.step_frames(1)
            lt_cnt[0] = 0
            post_drag = []
            for _ in range(12):
                hl.step_frames(1)
                post_drag.append(_slider_vis_pct(hl, sl_path))
            drag_lt = lt_cnt[0]
            post_delta = max(post_drag) - min(post_drag)
            kf_drag_cmp = _compare_roi_keyframes_against_ref(ref_drag, drag_frames_ms, max_mae=6.0, phases_allowed=("move",))
            _rec_roi_audit("OreSlider_PC_Drag_0ms", kf_drag_cmp)
            ok_drag = (max_lag <= 3.0 and post_delta <= 1.0 and drag_lt == 0 and kf_drag_cmp["passed"])
            _rec("OreSlider_PC_Drag_0ms", "OreSlider_PC_Drag_0ms", ok_drag, {
                "max_lag_pct": round(max_lag, 3), "post_release_delta_pct": round(post_delta, 3),
                "ref_samples": len(ref_drag["y_ref"]),
                "roi_png_mae": kf_drag_cmp["max_mae"], "roi_png_checked": kf_drag_cmp["checked"],
                "layout_tree_calls": drag_lt,
            })

            # --- 5. OreSlider_PC_SteppedDrag_ReleaseSnap (+ ROI pixel audit!) ---
            ref_step = _load_traj("OreSlider_PC_SteppedDrag_ReleaseSnap")
            hl.push_element(SettingsTemplate(initialCategory="touch", inGame=False), settle_frames=38)
            tsls = sorted(hl.find_nodes(lambda n: n.get("type") == "slider" and _is_effectively_visible(n)), key=lambda n: _node_rect_logical(n)[1])
            step_sl = tsls[1]
            sp_path = step_sl["path"]
            stx, sty = _slider_norm_phys(hl, step_sl, 0.746)
            hl.session.move_mouse(stx, sty)
            hl.session.mouse_down(stx, sty, button=0)
            v_st0 = _slider_vis_pct(hl, sp_path)
            hl.session.mouse_up(stx, sty, button=0)
            hl.session.move_mouse(630.0, 2.0)
            hl.step_frames(1)  # flush React onChange label commit
            lt_cnt[0] = 0
            step_traj = [v_st0, _slider_vis_pct(hl, sp_path)]
            step_frames_ms = {0.0: _render_no_text_rgba(hl)}
            for fi in range(19):
                hl.step_frames(1)
                step_traj.append(_slider_vis_pct(hl, sp_path))
                step_frames_ms[round((fi + 1) * 1000.0 / 60.0, 1)] = _render_no_text_rgba(hl)
            step_lt = lt_cnt[0]
            step_overshoot = max(step_traj) > step_traj[-1] + 0.5
            kf_step_cmp = _compare_roi_keyframes_against_ref(ref_step, step_frames_ms, max_mae=10.0)
            _rec_roi_audit("OreSlider_PC_SteppedDrag_ReleaseSnap", kf_step_cmp)
            ok_step = (len(set(step_traj)) >= 6 and step_overshoot and step_lt == 0 and kf_step_cmp["passed"])
            _rec("OreSlider_PC_SteppedDrag_ReleaseSnap", "OreSlider_PC_TrackClick", ok_step, {
                "start_pct": step_traj[0], "peak_pct": max(step_traj), "end_pct": step_traj[-1],
                "overshoot": step_overshoot,
                "roi_png_mae": kf_step_cmp["max_mae"], "roi_png_checked": kf_step_cmp["checked"],
                "layout_tree_calls": step_lt,
            })

            # --- 6. OreSlider_MidAnim_Interrupt_Redirect (Leg1 + Leg2 ROI pixel audit!) ---
            ref_int = _load_traj("OreSlider_MidAnim_Interrupt_Redirect")
            hl.push_element(SettingsTemplate(initialCategory="audio", inGame=False), settle_frames=38)
            sl = sorted(hl.find_nodes(lambda n: n.get("type") == "slider" and _is_effectively_visible(n)), key=lambda n: _node_rect_logical(n)[1])[0]
            sl_path = sl["path"]
            x20, ymid = _slider_norm_phys(hl, sl, 0.20)
            x75, _ = _slider_norm_phys(hl, sl, 0.75)
            hl.session.move_mouse(630.0, 2.0)
            leg1_frames_ms = {0.0: _render_no_text_rgba(hl)}
            hl.click_phys(x20, ymid, settle_frames=1)
            hl.session.move_mouse(630.0, 2.0)
            leg1_frames_ms[round(1000.0 / 60.0, 1)] = _render_no_text_rgba(hl)
            for fi in range(6):  # ~116.7ms mid-flight!
                hl.step_frames(1)
                leg1_frames_ms[round((fi + 2) * 1000.0 / 60.0, 1)] = _render_no_text_rgba(hl)
            v_mid = _slider_vis_pct(hl, sl_path)
            leg2_frames_ms = {0.0: _render_no_text_rgba(hl)}
            hl.session.move_mouse(x75, ymid)
            hl.session.mouse_down(x75, ymid, button=0)
            v_redir0 = _slider_vis_pct(hl, sl_path)
            hl.session.mouse_up(x75, ymid, button=0)
            hl.session.move_mouse(630.0, 2.0)
            hl.step_frames(1)  # flush React onChange label commit
            lt_cnt[0] = 0
            redir_curve = [v_redir0, _slider_vis_pct(hl, sl_path)]
            leg2_frames_ms[round(1000.0 / 60.0, 1)] = _render_no_text_rgba(hl)
            for fi in range(19):
                hl.step_frames(1)
                redir_curve.append(_slider_vis_pct(hl, sl_path))
                leg2_frames_ms[round((fi + 2) * 1000.0 / 60.0, 1)] = _render_no_text_rgba(hl)
            int_lt = lt_cnt[0]
            leg1_kfs = [kf for kf in (ref_int.get("keyframes_png") or []) if "leg1_" in (kf.get("png") or "")]
            leg2_kfs = [kf for kf in (ref_int.get("keyframes_png") or []) if "leg2_" in (kf.get("png") or "") or kf.get("phase") == "post_settle"]
            kf_int_cmp = _merge_roi_audits([
                _compare_roi_keyframes_against_ref(ref_int, leg1_frames_ms, max_mae=10.0, keyframes_override=leg1_kfs),
                _compare_roi_keyframes_against_ref(ref_int, leg2_frames_ms, max_mae=10.0, keyframes_override=leg2_kfs),
            ], max_mae=10.0)
            _rec_roi_audit("OreSlider_MidAnim_Interrupt_Redirect", kf_int_cmp)
            jump_pct = abs(v_redir0 - v_mid)
            ok_int = (20.0 <= v_mid <= 65.0 and jump_pct <= 2.0 and max(redir_curve) > 75.5 and abs(redir_curve[-1] - 75.0) <= 2.0 and int_lt == 0 and kf_int_cmp["passed"])
            _rec("OreSlider_MidAnim_Interrupt_Redirect", "OreSlider_PC_TrackClick", ok_int, {
                "v_mid_pct": v_mid, "interrupt_jump_pct": round(jump_pct, 3),
                "peak_pct": max(redir_curve), "end_pct": redir_curve[-1],
                "roi_png_mae": kf_int_cmp["max_mae"], "roi_png_checked": kf_int_cmp["checked"],
                "layout_tree_calls": int_lt,
            })

            # --- 7. OreDrawer_275ms_open & close (Full 60Hz X trajectory L_inf + ROI pixel audit!) ---
            ref_do = _load_traj("OreDrawer_275ms_open")
            ref_dc = _load_traj("OreDrawer_275ms_close")
            hl.push_element(EditWorldTemplate(worldId="world-2", initialTab="general"), settle_frames=38)
            sbtns = hl.find_nodes(
                lambda n: n.get("type") == "button"
                and _is_effectively_visible(n)
                and _node_rect_logical(n)[1] <= 10.0
                and _node_rect_logical(n)[0] >= 400.0
                and _node_rect_logical(n)[2] >= 35.0
            )
            sx, sy = hl.node_center_phys(sbtns[0])
            hl.click_phys(sx, sy, settle_frames=1)
            hl.session.move_mouse(630.0, 2.0)
            lt_cnt[0] = 0
            dr_open = []
            do_frames_ms = {}
            for fi in range(15):  # pure mid-animation frames (<275ms)
                dboxes = hl.find_nodes(lambda n: "drawer_box_anim__" in (n.get("path") or ""))
                if dboxes:
                    dr_open.append(round(_node_rect_logical(dboxes[0])[0], 2))
                do_frames_ms[round(fi * 1000.0 / 60.0, 1)] = _render_no_text_rgba(hl)
                hl.step_frames(1)
            do_lt = lt_cnt[0]
            for fi in range(15, 20):
                do_frames_ms[round(fi * 1000.0 / 60.0, 1)] = _render_no_text_rgba(hl)
                hl.step_frames(1)
            dboxes_end = hl.find_nodes(lambda n: "drawer_box_anim__" in (n.get("path") or ""))
            if dboxes_end:
                dr_open.append(round(_node_rect_logical(dboxes_end[0])[0], 2))
            ref_do_anim = [y for p, y in zip(ref_do["phases"], ref_do["y_ref"]) if p in ("anim", "post_settle")][:len(dr_open)]
            linf_do, dy_do, dy_ref_do, _ = _best_shift_linf(dr_open, ref_do_anim, max_shift=2, scale_norm=True)
            kf_do_cmp = _compare_roi_keyframes_against_ref(ref_do, do_frames_ms, max_mae=14.0)
            _rec_roi_audit("OreDrawer_275ms_open", kf_do_cmp)
            ok_do = (len(set(dr_open)) >= 6 and linf_do <= 0.12 and do_lt == 0 and kf_do_cmp["passed"])
            _rec("OreDrawer_275ms_open", "OreDrawer_275ms_open", ok_do, {
                "norm_linf": linf_do, "start_x": dr_open[0] if dr_open else None,
                "end_x": dr_open[-1] if dr_open else None,
                "roi_png_mae": kf_do_cmp["max_mae"], "roi_png_checked": kf_do_cmp["checked"],
                "layout_tree_calls": do_lt,
            })

            # Close via scrim click at left side (220, 360 phys) after inner drawer ScrollView fade settles
            hl.step_frames(18)
            hl.click_phys(220.0, 360.0, settle_frames=1)
            hl.session.move_mouse(630.0, 2.0)
            lt_cnt[0] = 0
            dr_close = []
            dc_frames_ms = {}
            for fi in range(15):  # pure mid-animation frames (<275ms)
                dboxes = hl.find_nodes(lambda n: "drawer_box_anim__" in (n.get("path") or ""))
                if dboxes:
                    dr_close.append(round(_node_rect_logical(dboxes[0])[0], 2))
                dc_frames_ms[round(fi * 1000.0 / 60.0, 1)] = _render_no_text_rgba(hl)
                hl.step_frames(1)
            dc_lt = lt_cnt[0]
            for fi in range(15, 20):
                dc_frames_ms[round(fi * 1000.0 / 60.0, 1)] = _render_no_text_rgba(hl)
                hl.step_frames(1)
            ref_dc_anim = [y for p, y in zip(ref_dc["phases"], ref_dc["y_ref"]) if p in ("anim", "post_settle")][:len(dr_close)]
            linf_dc, _, _, _ = _best_shift_linf(dr_close, ref_dc_anim, max_shift=2, scale_norm=True)
            kf_dc_cmp = _compare_roi_keyframes_against_ref(ref_dc, dc_frames_ms, max_mae=14.0)
            _rec_roi_audit("OreDrawer_275ms_close", kf_dc_cmp)
            ok_dc = (len(set(dr_close)) >= 6 and linf_dc <= 0.15 and dc_lt == 0 and kf_dc_cmp["passed"])
            _rec("OreDrawer_275ms_close", "OreDrawer_275ms_close", ok_dc, {
                "norm_linf": linf_dc, "start_x": dr_close[0] if dr_close else None,
                "end_x": dr_close[-1] if dr_close else None,
                "roi_png_mae": kf_dc_cmp["max_mae"], "roi_png_checked": kf_dc_cmp["checked"],
                "layout_tree_calls": dc_lt,
            })

            # --- 8. ResourcePackRow_225ms_expand & 100ms_collapse (real 60Hz norm L_inf + ROI pixel audit!) ---
            ref_pe = _load_traj("ResourcePackRow_225ms_expand")
            ref_pc = _load_traj("ResourcePackRow_100ms_collapse")
            ref_pe_anim = [float(y) for p, y in zip(ref_pe["phases"], ref_pe["y_ref"]) if p in ("anim", "post_settle")]
            ref_pc_anim = [float(y) for p, y in zip(ref_pc["phases"], ref_pc["y_ref"]) if p in ("pointer_down", "anim", "post_settle")]
            hl.push_element(EditWorldTemplate(worldId="world-2", initialTab="resource_packs"), settle_frames=38)
            _click_pack_tab(hl, 0)
            hl.step_frames(36)
            hdrs = hl.find_nodes(lambda n: n.get("type") == "button" and _is_effectively_visible(n) and "pack_header__" in (n.get("path") or ""))
            hx, hy = hl.node_center_phys(hdrs[0])
            hl.click_phys(hx, hy, settle_frames=1)
            hl.session.move_mouse(630.0, 2.0)
            pe_hs = []
            pe_frames_ms = {}
            for fi in range(18):
                clips = hl.find_nodes(lambda n: "pack_details_anim__" in (n.get("path") or "") and _is_effectively_visible(n))
                if fi < 16:
                    pe_hs.append(round(_node_rect_logical(clips[0])[3], 2) if clips else 0.0)
                pe_frames_ms[round(fi * 1000.0 / 60.0, 1)] = _render_no_text_rgba(hl)
                hl.step_frames(1)
            pe_overshoot = (max(pe_hs) > pe_hs[-1] + 0.3) if pe_hs else False
            linf_pe, _, _, _ = _best_shift_linf(pe_hs, ref_pe_anim[:len(pe_hs)], max_shift=2, scale_norm=True)
            kf_pe_cmp = _compare_roi_keyframes_against_ref(ref_pe, pe_frames_ms, max_mae=10.0)
            _rec_roi_audit("ResourcePackRow_225ms_expand", kf_pe_cmp)
            ok_pe = (len(set(pe_hs)) >= 5 and pe_overshoot and linf_pe <= 0.16 and kf_pe_cmp["passed"])
            _rec("ResourcePackRow_225ms_expand", "ResourcePackRow_225ms_expand", ok_pe, {
                "norm_linf": linf_pe, "peak_h": max(pe_hs), "end_h": pe_hs[-1], "overshoot": pe_overshoot,
                "roi_png_mae": kf_pe_cmp["max_mae"], "roi_png_checked": kf_pe_cmp["checked"],
            })

            hl.step_frames(6)
            hl.click_phys(hx, hy, settle_frames=1)
            hl.session.move_mouse(630.0, 2.0)
            pc_hs = []
            pc_frames_ms = {}
            for fi in range(10):
                clips = hl.find_nodes(lambda n: "pack_details_anim__" in (n.get("path") or "") and _is_effectively_visible(n))
                if fi < 8:
                    pc_hs.append(round(_node_rect_logical(clips[0])[3], 2) if clips else 0.0)
                pc_frames_ms[round(fi * 1000.0 / 60.0, 1)] = _render_no_text_rgba(hl)
                hl.step_frames(1)
            linf_pc, _, _, _ = _best_shift_linf(pc_hs, ref_pc_anim[:len(pc_hs)], max_shift=2, scale_norm=True)
            kf_pc_cmp = _compare_roi_keyframes_against_ref(ref_pc, pc_frames_ms, max_mae=12.0)
            _rec_roi_audit("ResourcePackRow_100ms_collapse", kf_pc_cmp)
            ok_pc = (len(set(pc_hs)) >= 3 and pc_hs[-1] <= 0.5 and linf_pc <= 0.18 and kf_pc_cmp["passed"])
            _rec("ResourcePackRow_100ms_collapse", "ResourcePackRow_100ms_collapse", ok_pc, {
                "norm_linf": linf_pc, "start_h": pc_hs[0], "end_h": pc_hs[-1], "distinct_h": len(set(pc_hs)),
                "roi_png_mae": kf_pc_cmp["max_mae"], "roi_png_checked": kf_pc_cmp["checked"], "curve": pc_hs,
            })

            # --- 9. ScrollView_FirstVisit_500ms_FadeIn (1st visit curve + ROI audit + 2nd visit no-replay!) ---
            ref_fv = _load_traj("ScrollView_FirstVisit_500ms_FadeIn")
            ref_fv_anim = [y for p, y in zip(ref_fv["phases"], ref_fv["y_ref"]) if p in ("anim", "post_settle")]
            hl.push_element(SettingsTemplate(initialCategory="accessibility", inGame=False), settle_frames=38)
            vid = _find_text(hl, "视频", max_x=200.0)[0]
            aud = _find_text(hl, "音频", max_x=200.0)[0]
            vxy = hl.logical_to_phys(vid["x"] + vid["w"] * 0.5, vid["y"] + vid["h"] * 0.5)
            axy = hl.logical_to_phys(aud["x"] + aud["w"] * 0.5, aud["y"] + aud["h"] * 0.5)
            hl.click_phys(vxy[0], vxy[1], settle_frames=1)
            hl.session.move_mouse(630.0, 2.0)
            lt_cnt[0] = 0
            eff_alphas = []
            fv_frames_ms = {}
            veil_path = None
            for fi in range(34):
                veils = hl.find_nodes(lambda n: "ore_cached_page_video__" in (n.get("path") or "") and "sv_fade_veil__" in (n.get("path") or ""))
                if veils:
                    veil_path = veils[0]["path"]
                    if fi < 32:
                        eff_alphas.append(round(1.0 - (_ctrl_alpha(hl, veil_path) or 0.0), 4))
                if (fi % 2) == 0:
                    fv_frames_ms[round(fi * 1000.0 / 60.0, 1)] = _render_no_text_rgba(hl)
                hl.step_frames(1)
            fv_lt = lt_cnt[0]
            linf_fv, _, _, _ = _best_shift_linf(eff_alphas, ref_fv_anim, max_shift=2)
            kf_fv_cmp = _compare_roi_keyframes_against_ref(ref_fv, fv_frames_ms, max_mae=35.0)
            _rec_roi_audit("ScrollView_FirstVisit_500ms_FadeIn", kf_fv_cmp)
            hl.click_phys(axy[0], axy[1], settle_frames=5)
            hl.click_phys(vxy[0], vxy[1], settle_frames=1)
            a_2nd = round(1.0 - (_ctrl_alpha(hl, veil_path) or 0.0), 4)
            ok_fv = (linf_fv <= 0.08 and a_2nd >= 0.99 and fv_lt == 0 and kf_fv_cmp["passed"])
            _rec("ScrollView_FirstVisit_500ms_FadeIn", "ScrollView_FirstVisit_500ms_FadeIn", ok_fv, {
                "linf_alpha": linf_fv, "visit1_start": eff_alphas[0], "visit1_end": eff_alphas[-1],
                "visit2_alpha": a_2nd,
                "roi_png_mae": kf_fv_cmp["max_mae"], "roi_png_checked": kf_fv_cmp["checked"],
                "layout_tree_calls": fv_lt,
            })

            # --- 9b. Generalized M1 Gate: OrePageCache Eviction Invariance across ALL Checkpoint A Templates ---
            m1_page_cache_res = _verify_all_page_cache_evictions(hl, lt_cnt, _rec)

            # --- 10. OreHighlightIcon_500ms_steps8 + OreHighlightIcon_Deselect_ZeroGlint! ---
            ref_gl = _load_traj("OreHighlightIcon_500ms_steps8")
            ref_gl_anim = [float(y) for p, y in zip(ref_gl["phases"], ref_gl["y_ref"]) if p in ("anim", "post_settle")]
            hl.push_element(SettingsTemplate(initialCategory="accessibility", inGame=False), settle_frames=38)
            acc_lbl = _find_text(hl, "可访问性", max_x=200.0)[0]
            vid = _find_text(hl, "视频", max_x=200.0)[0]
            acc_icon_roi = (4.0, max(0.0, acc_lbl["y"] - 4.0), 22.0, 22.0)
            vid_icon_roi = (4.0, max(0.0, vid["y"] - 4.0), 22.0, 22.0)
            last_glint_u = [0.0]
            orig_set_uv = hl.session.bridge.set_sprite_uv

            def _spy_set_uv(screen_id, path, u, v):
                last_glint_u[0] = float(u)
                return orig_set_uv(screen_id, path, u, v)

            hl.session.bridge.set_sprite_uv = _spy_set_uv
            gl_frames_ms = {}
            try:
                hl.click_phys(*hl.logical_to_phys(vid["x"] + vid["w"] * 0.5, vid["y"] + vid["h"] * 0.5), settle_frames=1)
                hl.session.move_mouse(630.0, 2.0)
                acc_hash_t1 = _crop_hash(hl, acc_icon_roi)
                lt_cnt[0] = 0
                glint_pcts = []
                vid_hashes = set()
                max_simultaneous_glints = 0
                acc_glint_leaks = 0
                acc_roi_changes = 0
                for fi in range(32):
                    gs = hl.find_nodes(lambda n: "icon-highlight-spritesheet" in str(n.get("texture") or "") and _is_effectively_visible(n))
                    if len(gs) > max_simultaneous_glints:
                        max_simultaneous_glints = len(gs)
                    for gn in gs:
                        if _node_rect_logical(gn)[1] < acc_lbl["y"] + 16.0:
                            acc_glint_leaks += 1
                    if fi < 30:
                        if gs:
                            glint_pcts.append(round(100.0 * last_glint_u[0] / 192.0, 2))
                        else:
                            glint_pcts.append(100.0)
                        vid_hashes.add(_crop_hash(hl, vid_icon_roi))
                        if _crop_hash(hl, acc_icon_roi) != acc_hash_t1:
                            acc_roi_changes += 1
                    if (fi % 2) == 0:
                        gl_frames_ms[round(fi * 1000.0 / 60.0, 1)] = _render_no_text_rgba(hl)
                    hl.step_frames(1)
                gl_lt = lt_cnt[0]
            finally:
                hl.session.bridge.set_sprite_uv = orig_set_uv
            linf_gl, _, _, _ = _best_shift_linf(glint_pcts, ref_gl_anim[:len(glint_pcts)], max_shift=2)
            kf_gl_cmp = _compare_roi_keyframes_against_ref(ref_gl, gl_frames_ms, max_mae=2.0)
            _rec_roi_audit("OreHighlightIcon_500ms_steps8", kf_gl_cmp)
            ok_gl = (len(set(glint_pcts)) >= 5 and len(vid_hashes) >= 5 and linf_gl <= 15.0 and gl_lt == 0 and kf_gl_cmp["passed"])
            _rec("OreHighlightIcon_500ms_steps8", "OreHighlightIcon_500ms_steps8", ok_gl, {
                "linf_pct": linf_gl, "distinct_steps": len(set(glint_pcts)),
                "distinct_vid_crops": len(vid_hashes),
                "roi_png_mae": kf_gl_cmp["max_mae"], "roi_png_checked": kf_gl_cmp["checked"],
                "layout_tree_calls": gl_lt,
            })
            ok_desel = (max_simultaneous_glints <= 1 and acc_glint_leaks == 0 and acc_roi_changes == 0)
            _rec("OreHighlightIcon_Deselect_ZeroGlint", "OreHighlightIcon_500ms_steps8", ok_desel, {
                "max_simultaneous_glints": max_simultaneous_glints,
                "acc_glint_leaks": acc_glint_leaks,
                "acc_roi_mid_changes": acc_roi_changes,
            })

            # --- 11. OreSubpageSlide_400ms_Gamma (Forward & Paired Back + ROI pixel audit!) ---
            ref_gm = _load_traj("OreSubpageSlide_400ms_Gamma")
            ref_gm_anim = [y for p, y in zip(ref_gm["phases"], ref_gm["y_ref"]) if p in ("anim", "post_settle")]
            hl.push_element(SettingsTemplate(initialCategory="video", inGame=False), settle_frames=38)
            cal = _find_text(hl, "校准", min_x=200.0)[0]
            hl.click_phys(*hl.logical_to_phys(cal["x"] + cal["w"] * 0.5, cal["y"] + cal["h"] * 0.5), settle_frames=1)
            hl.session.move_mouse(630.0, 2.0)
            lt_cnt[0] = 0
            gm_xs = []
            gm_frames_ms = {}
            for fi in range(22):  # pure mid-animation frames (<400ms)
                gms = hl.find_nodes(lambda n: "gamma_slide_wrap__" in (n.get("path") or ""))
                if gms:
                    gm_xs.append(round(_node_rect_logical(gms[0])[0], 2))
                if (fi % 2) == 0:
                    gm_frames_ms[round(fi * 1000.0 / 60.0, 1)] = _render_no_text_rgba(hl)
                hl.step_frames(1)
            gm_lt = lt_cnt[0]
            for fi in range(22, 28):
                if (fi % 2) == 0:
                    gm_frames_ms[round(fi * 1000.0 / 60.0, 1)] = _render_no_text_rgba(hl)
                hl.step_frames(1)
            gms_end = hl.find_nodes(lambda n: "gamma_slide_wrap__" in (n.get("path") or ""))
            if gms_end:
                gm_xs.append(round(_node_rect_logical(gms_end[0])[0], 2))
            linf_gm, _, _, _ = _best_shift_linf(gm_xs, ref_gm_anim, max_shift=2, scale_norm=True)
            kf_gm_cmp = _compare_roi_keyframes_against_ref(ref_gm, gm_frames_ms, max_mae=28.0)
            _rec_roi_audit("OreSubpageSlide_400ms_Gamma", kf_gm_cmp)
            ok_gm = (len(set(gm_xs)) >= 8 and linf_gm <= 0.12 and gm_lt == 0 and kf_gm_cmp["passed"])
            _rec("OreSubpageSlide_400ms_Gamma", "OreSubpageSlide_400ms_Gamma", ok_gm, {
                "norm_linf": linf_gm, "start_x": gm_xs[0] if gm_xs else None,
                "end_x": gm_xs[-1] if gm_xs else None,
                "roi_png_mae": kf_gm_cmp["max_mae"], "roi_png_checked": kf_gm_cmp["checked"],
                "layout_tree_calls": gm_lt,
            })

            # Paired reverse: Click "确认" on Gamma subpage -> slides out 0 -> +630 with 0 layout_tree!
            confirm_lbls = _find_text(hl, "确认")
            assert confirm_lbls, "Missing 确认 button on Gamma subpage"
            c0 = confirm_lbls[0]
            hl.click_phys(*hl.logical_to_phys(c0["x"] + c0["w"] * 0.5, c0["y"] + c0["h"] * 0.5), settle_frames=1)
            hl.session.move_mouse(630.0, 2.0)
            lt_cnt[0] = 0
            gm_back_xs = []
            gmb_frames_ms = {}
            for fi in range(22):
                gms = hl.find_nodes(lambda n: "gamma_slide_wrap__" in (n.get("path") or ""))
                if gms:
                    gm_back_xs.append(round(_node_rect_logical(gms[0])[0], 2))
                if (fi % 2) == 0:
                    gmb_frames_ms[round(fi * 1000.0 / 60.0, 1)] = _render_no_text_rgba(hl)
                hl.step_frames(1)
            gmb_lt = lt_cnt[0]
            for fi in range(22, 31):
                if (fi % 2) == 0:
                    gmb_frames_ms[round(fi * 1000.0 / 60.0, 1)] = _render_no_text_rgba(hl)
                hl.step_frames(1)
            gm_unmounted = len(hl.find_nodes(lambda n: "gamma_slide_wrap__" in (n.get("path") or "") and _is_effectively_visible(n))) == 0
            # Both forward (630->0) and back (0->630) use identical ease-out easing; scale_norm maps both to [0..1]!
            linf_gmb, _, _, _ = _best_shift_linf(gm_back_xs, ref_gm_anim[:len(gm_back_xs)], max_shift=2, scale_norm=True)
            gb_ent = am_by_id.get("OreSubpageSlide_400ms_Gamma_Back")
            kf_gmb_cmp = None
            if gb_ent and gb_ent.get("samples"):
                gb_kfs = [{"phase": "anim", "anim_t_ms": s["t_ms"], "png": s["png"]} for s in gb_ent["samples"]]
                kf_gmb_cmp = _compare_roi_keyframes_against_ref(
                    None, gmb_frames_ms, max_mae=28.0, keyframes_override=gb_kfs, roi_override=[0, 0, 1260, 720]
                )
                _rec_roi_audit("OreSubpageSlide_400ms_Gamma_Back", kf_gmb_cmp)
            ok_gmb = (
                len(set(gm_back_xs)) >= 8
                and linf_gmb <= 0.14
                and gm_unmounted
                and gmb_lt == 0
                and (kf_gmb_cmp is None or kf_gmb_cmp["passed"])
            )
            gmb_det = {
                "norm_linf": linf_gmb, "start_x": gm_back_xs[0] if gm_back_xs else None,
                "end_x": gm_back_xs[-1] if gm_back_xs else None, "unmounted": gm_unmounted, "layout_tree_calls": gmb_lt,
            }
            if kf_gmb_cmp is not None:
                gmb_det["roi_png_mae"] = kf_gmb_cmp["max_mae"]
                gmb_det["roi_png_checked"] = kf_gmb_cmp["checked"]
            _rec("OreSubpageSlide_400ms_Gamma_Back", "OreSubpageSlide_400ms_Gamma", ok_gmb, gmb_det)

            # --- 12. OreTextField_200ms_shake (real 60Hz dx L_inf vs y_ref!) ---
            ref_sh = _load_traj("OreTextField_200ms_shake")
            ref_sh_anim = [float(y) for p, y in zip(ref_sh["phases"], ref_sh["y_ref"]) if p in ("anim", "post_settle")]
            pr = hl.pyreact

            @pr.Component
            def _ShakeDemo():
                trig, set_trig = pr.use_state(0)
                return pr.Panel(
                    style=pr.Style(width="100%", height="100%", padding=20.0),
                    children=[
                        OreTextField(label="测试", value="abc", shakeTrigger=trig),
                        pr.Panel(style=pr.Style(height=10.0)),
                        hl.oreui.components.OreButton(label="触发", onClick=lambda: set_trig(trig + 1)),
                    ],
                )

            hl.push_element(_ShakeDemo(), settle_frames=6)
            ebs0 = hl.find_nodes(
                lambda n: n.get("type") == "button"
                and (n.get("path") or "").endswith("/ore_input_sensor")
                and _is_effectively_visible(n)
            )
            base_sh_x = round(_node_rect_logical(ebs0[0])[0], 2)
            tb = _find_text(hl, "触发")[0]
            hl.click_phys(*hl.logical_to_phys(tb["x"] + tb["w"] * 0.5, tb["y"] + tb["h"] * 0.5), settle_frames=1)
            lt_cnt[0] = 0
            sh_dxs = []
            for _ in range(14):
                ebs = hl.find_nodes(
                    lambda n: n.get("type") == "button"
                    and (n.get("path") or "").endswith("/ore_input_sensor")
                    and _is_effectively_visible(n)
                )
                if ebs:
                    sh_dxs.append(round(_node_rect_logical(ebs[0])[0] - base_sh_x, 2))
                hl.step_frames(1)
            sh_lt = lt_cnt[0]
            linf_sh, _, _, _ = _best_shift_linf(sh_dxs, ref_sh_anim[:len(sh_dxs)], max_shift=2)
            ok_sh = (len(set(sh_dxs)) >= 3 and linf_sh <= 0.65 and sh_lt == 0 and abs(sh_dxs[-1]) <= 0.2)
            _rec("OreTextField_200ms_shake", "OreTextField_200ms_shake", ok_sh, {
                "linf_dx_px": linf_sh, "span_px": round(max(sh_dxs) - min(sh_dxs), 2), "layout_tree_calls": sh_lt,
            })

            # --- 13. HardcoreSwitch_800ms_pulse (real 60Hz Red-channel L_inf vs y_ref!) ---
            ref_hc = _load_traj("HardcoreSwitch_800ms_pulse")
            ref_hc_anim = [float(y) for p, y in zip(ref_hc["phases"], ref_hc["y_ref"]) if p in ("pointer_down", "anim", "post_settle")]

            @pr.Component
            def _HcDemo():
                on, set_on = pr.use_state(False)
                return pr.Panel(
                    style=pr.Style(width="100%", height="100%", padding=20.0),
                    children=HardcoreSwitch(title="极限", checked=on, onChange=set_on),
                )

            hl.push_element(_HcDemo(), settle_frames=5)
            hc_btn = hl.find_nodes(lambda n: n.get("type") == "button" and _is_effectively_visible(n))[0]
            hl.click_phys(*hl.node_center_phys(hc_btn), settle_frames=1)
            hc_reds = []
            hc_mid_lt = 0
            for fi in range(48):
                if fi == 18:  # after OreSwitch 250ms rerender_on_end settles; pure 800ms pulse mid-frames
                    lt_cnt[0] = 0
                if fi == 46:  # before pulse 800ms clean unmount
                    hc_mid_lt = lt_cnt[0]
                pnodes = hl.find_nodes(lambda n: "hc_pulse_" in (n.get("path") or "") and _is_effectively_visible(n))
                if pnodes:
                    px, py, pw, ph = _node_rect_logical(pnodes[0])
                    fr = hl.session.render_rgba_fast(draw_placeholders=False, force_full=True)
                    sx = min(int(fr["width"]) - 1, max(0, int((px + pw * 0.5) * hl.gui_scale)))
                    sy = min(int(fr["height"]) - 1, max(0, int((py + ph * 0.5) * hl.gui_scale)))
                    hc_reds.append(float(ord(fr["rgba"][(sy * int(fr["width"]) + sx) * 4])))
                else:
                    hc_reds.append(30.0)
                hl.step_frames(1)
            hl.step_frames(10)
            rem_hc = hl.find_nodes(lambda n: "hc_pulse_" in (n.get("path") or "") and _is_effectively_visible(n))
            linf_hc, _, _, _ = _best_shift_linf(hc_reds, ref_hc_anim[:len(hc_reds)], max_shift=2)
            ok_hc = (len(set(hc_reds)) >= 3 and linf_hc <= 25.0 and len(rem_hc) == 0 and hc_mid_lt == 0)
            _rec("HardcoreSwitch_800ms_pulse", "HardcoreSwitch_800ms_pulse", ok_hc, {
                "linf_red_u8": linf_hc, "unique_reds": sorted(set(hc_reds)),
                "clean_unmount": len(rem_hc) == 0, "layout_tree_calls": hc_mid_lt,
            })

            # --- 14. KeybindCapture_Chevron_Anim (real 60Hz lx L_inf + ROI pixel audit!) ---
            ref_kb = _load_traj("KeybindCapture_Chevron_Anim")
            ref_kb_anim = [float(y) for p, y in zip(ref_kb["phases"], ref_kb["y_ref"]) if p in ("pointer_down", "anim", "post_settle")]
            hl.push_element(SettingsTemplate(initialCategory="keyboard-and-mouse", inGame=False), settle_frames=38)
            _scroll_right_pane(hl, pos_logical=332.0)
            wh = _find_text(hl, "W", min_x=300.0)[0]
            hl.click_phys(*hl.logical_to_phys(wh["x"] + wh["w"] * 0.5, wh["y"] + wh["h"] * 0.5), settle_frames=1)
            hl.session.move_mouse(630.0, 2.0)
            lt_cnt[0] = 0
            kb_l = []
            kb_frames_ms = {}
            for fi in range(125):
                if fi < 96:
                    cl = hl.find_nodes(lambda n: "kb_chev_l__" in (n.get("path") or "") and _is_effectively_visible(n))
                    if cl:
                        kb_l.append(round(float((cl[0].get("pos") or [0.0, 0.0])[0]), 2))
                if (fi % 3) == 0:
                    kb_frames_ms[round(fi * 1000.0 / 60.0, 1)] = _render_no_text_rgba(hl)
                hl.step_frames(1)
            kb_lt = lt_cnt[0]
            linf_kb, _, _, _ = _best_shift_linf(kb_l, ref_kb_anim[:len(kb_l)], max_shift=3)
            kf_kb_cmp = _compare_roi_keyframes_against_ref(ref_kb, kb_frames_ms, max_mae=3.0, phase_window_ms=55.0)
            _rec_roi_audit("KeybindCapture_Chevron_Anim", kf_kb_cmp)
            ok_kb = (sorted(set(kb_l)) == [-1.5, 1.0] and linf_kb <= 0.1 and kb_lt == 0 and kf_kb_cmp["passed"])
            _rec("KeybindCapture_Chevron_Anim", "KeybindCapture_Chevron_Anim", ok_kb, {
                "linf_lx_px": linf_kb, "unique_dx": sorted(set(kb_l)),
                "roi_png_mae": kf_kb_cmp["max_mae"], "roi_png_checked": kf_kb_cmp["checked"],
                "layout_tree_calls": kb_lt,
            })

            # --- 15. SocialInvite_Bounce_2100ms ---
            ref_inv = _load_traj("SocialInvite_Bounce_2100ms")
            hl.push_element(EditWorldTemplate(worldId="world-2", initialTab="general"), settle_frames=10)
            sbtns = hl.find_nodes(
                lambda n: n.get("type") == "button"
                and _is_effectively_visible(n)
                and _node_rect_logical(n)[1] <= 10.0
                and _node_rect_logical(n)[0] >= 400.0
                and _node_rect_logical(n)[2] >= 35.0
            )
            hl.click_phys(*hl.node_center_phys(sbtns[0]), settle_frames=22)
            t2 = hl.find_nodes(lambda n: n.get("type") == "button" and _is_effectively_visible(n) and "/tab_1__" in (n.get("path") or "") and _node_rect_logical(n)[0] >= 440.0)[0]
            hl.click_phys(*hl.node_center_phys(t2), settle_frames=3)
            hl.step_frames(122)  # past 2000ms delay
            lt_cnt[0] = 0
            inv_ys = []
            for _ in range(45):
                ws = hl.find_nodes(lambda n: "invite_bounce_wrap__" in (n.get("path") or "") and _is_effectively_visible(n))
                if ws:
                    inv_ys.append(round(float((ws[0].get("pos") or [0.0, 0.0])[1]), 2))
                hl.step_frames(1)
            inv_lt = lt_cnt[0]
            # Convert inv_ys (height_px=12) to percent_height and compare against ref_inv["y_ref"]!
            inv_pct = [round(100.0 * y / 12.0, 2) for y in inv_ys]
            linf_inv, _, _, _ = _best_shift_linf(inv_pct, ref_inv["y_ref"][:len(inv_pct)], max_shift=4)
            ok_inv = (len(set(inv_ys)) >= 6 and min(inv_ys) <= -1.5 and linf_inv <= 6.0 and inv_lt == 0)
            _rec("SocialInvite_Bounce_2100ms", "SocialInvite_Bounce_2100ms", ok_inv, {
                "linf_pct_h": linf_inv, "min_y": min(inv_ys), "max_y": max(inv_ys), "layout_tree_calls": inv_lt,
            })

            # --- 16. OreSnackbar_250ms_bottom (Enter + Paired Exit + ROI pixel audit!) ---
            ref_sb = _load_traj("OreSnackbar_250ms_bottom")
            reset_notification_queues()
            hl.push_element(EditWorldTemplate(worldId="world-2", initialTab="advanced"), settle_frames=38)
            hl.session.move_mouse(630.0, 2.0)
            queue_snackbar("已复制种子: -142857963", duration_ms=300.0)
            sb_am_frames = {0.0: _render_no_text_rgba(hl)}
            hl.step_frames(2)
            lt_cnt[0] = 0
            sb_ys = []
            for fi in range(12):  # pure mid-animation enter frames (<250ms)
                sbs = hl.find_nodes(lambda n: "snackbar_anim_wrap__" in (n.get("path") or ""))
                if sbs:
                    sb_ys.append(round(_node_rect_logical(sbs[0])[1], 2))
                sb_am_frames[round((fi + 2) * 1000.0 / 60.0, 1)] = _render_no_text_rgba(hl)
                hl.step_frames(1)
            sb_lt = lt_cnt[0]
            for fi in range(12, 18):
                sb_am_frames[round((fi + 2) * 1000.0 / 60.0, 1)] = _render_no_text_rgba(hl)
                hl.step_frames(1)
            sbs_end = hl.find_nodes(lambda n: "snackbar_anim_wrap__" in (n.get("path") or ""))
            if sbs_end:
                sb_ys.append(round(_node_rect_logical(sbs_end[0])[1], 2))
            # Sample exit frames (auto-dismiss after 300ms hold -> 250ms exit slide/fade!)
            sb_exit_ys = []
            for fi in range(60):
                sbs = hl.find_nodes(lambda n: "snackbar_anim_wrap__" in (n.get("path") or "") and _is_effectively_visible(n))
                if sbs:
                    y_now = round(_node_rect_logical(sbs[0])[1], 2)
                    if sb_ys and y_now > sb_ys[-1] + 0.1:
                        sb_exit_ys.append(y_now)
                if fi < 40 and (fi % 2) == 0:
                    sb_am_frames[round((fi + 20) * 1000.0 / 60.0, 1)] = _render_no_text_rgba(hl)
                hl.step_frames(1)
            sb_gone = len(hl.find_nodes(lambda n: "snackbar_anim_wrap__" in (n.get("path") or "") and _is_effectively_visible(n))) == 0
            ref_sb_enter = [y for p, y in zip(ref_sb["phases"], ref_sb["y_ref"]) if p == "enter_anim"][:len(sb_ys)]
            linf_sb, _, _, _ = _best_shift_linf(sb_ys, ref_sb_enter, max_shift=2, scale_norm=True)

            # Audit OreSnackbar against BOTH trajectory #313233 PNGs (enter+hold+exit) AND anim_masks overlay PNGs!
            @pr.Component
            def _SbHostOnly():
                return pr.Panel(style=pr.Style(width="100%", height="100%"), children=OreSnackbarHost())

            reset_notification_queues()
            hl.push_element(_SbHostOnly(), settle_frames=4)
            queue_snackbar("已复制种子: -142857963", duration_ms=300.0)
            sb_enter_px = {}
            for fi in range(20):
                sb_enter_px[round(fi * 1000.0 / 60.0, 1)] = _render_no_text_rgba(hl, bg_rgba=[49, 50, 51, 255])
                hl.step_frames(1)
            sb_exit_px = {}
            exit_idx = -1
            for _ in range(42):
                sbs = hl.find_nodes(lambda n: "snackbar_anim_wrap__" in (n.get("path") or "") and _is_effectively_visible(n))
                if sbs and sb_ys and round(_node_rect_logical(sbs[0])[1], 2) > sb_ys[-1] + 0.1 and exit_idx < 0:
                    exit_idx = 0
                if exit_idx >= 0 and exit_idx <= 20:
                    sb_exit_px[round(exit_idx * 1000.0 / 60.0, 1)] = _render_no_text_rgba(hl, bg_rgba=[49, 50, 51, 255])
                    exit_idx += 1
                hl.step_frames(1)
            sb_exit_px[250.0] = _render_no_text_rgba(hl, bg_rgba=[49, 50, 51, 255])
            kf_sb_cmp = _merge_roi_audits([
                _compare_roi_keyframes_against_ref(ref_sb, sb_enter_px, max_mae=8.0, phases_allowed=("enter_anim", "hold")),
                _compare_roi_keyframes_against_ref(ref_sb, sb_exit_px, max_mae=8.0, phases_allowed=("exit_anim", "post_settle")),
            ], max_mae=8.0)
            _rec_roi_audit("OreSnackbar_250ms_bottom", kf_sb_cmp)
            sb_ent = am_by_id.get("OreSnackbar_Enter_Exit")
            if sb_ent and sb_ent.get("samples"):
                sb_kfs = [{"phase": "anim", "anim_t_ms": s["t_ms"], "png": s["png"]} for s in sb_ent["samples"]]
                kf_sb_am = _compare_roi_keyframes_against_ref(
                    None, sb_am_frames, max_mae=14.0, phase_window_ms=55.0,
                    keyframes_override=sb_kfs, roi_override=[380, 620, 500, 100],
                )
                _rec_roi_audit("OreSnackbar_Enter_Exit", kf_sb_am)

            ok_sb = (len(set(sb_ys)) >= 6 and linf_sb <= 0.15 and sb_gone and sb_lt == 0 and kf_sb_cmp["passed"])
            _rec("OreSnackbar_250ms_bottom", "OreSnackbar_250ms_bottom", ok_sb, {
                "norm_linf": linf_sb, "start_y": sb_ys[0] if sb_ys else None,
                "end_y": sb_ys[-1] if sb_ys else None, "auto_dismiss": sb_gone,
                "roi_png_mae": kf_sb_cmp["max_mae"], "roi_png_checked": kf_sb_cmp["checked"],
                "layout_tree_calls": sb_lt,
            })
            ok_sb_ex = (len(set(sb_exit_ys)) >= 4 and sb_gone and sb_exit_ys[-1] > sb_exit_ys[0]) if sb_exit_ys else False
            _rec("OreSnackbar_250ms_exit", "OreSnackbar_250ms_bottom", ok_sb_ex, {
                "exit_frames": len(sb_exit_ys), "start_y": sb_exit_ys[0] if sb_exit_ys else None,
                "end_y": sb_exit_ys[-1] if sb_exit_ys else None, "auto_dismiss": sb_gone,
            })

            # --- 17. OreToast_600ms_top (Enter + Paired Exit + ROI pixel audit!) ---
            ref_tt = _load_traj("OreToast_600ms_top")

            @pr.Component
            def _ToastHostOnly():
                return pr.Panel(style=pr.Style(width="100%", height="100%"), children=OreToastHost())

            reset_notification_queues()
            hl.push_element(_ToastHostOnly(), settle_frames=4)
            queue_toast(title="成就解锁", subtitle="获取木头", duration_ms=300.0)
            tt_enter_px = {0.0: _render_no_text_rgba(hl, bg_rgba=[49, 50, 51, 255])}
            hl.step_frames(2)
            lt_cnt[0] = 0
            tt_ys = []
            for fi in range(32):  # pure mid-animation enter frames (<600ms)
                tts = hl.find_nodes(lambda n: "toast_anim_wrap__" in (n.get("path") or ""))
                if tts:
                    tt_ys.append(round(_node_rect_logical(tts[0])[1], 2))
                if (fi % 2) == 0:
                    tt_enter_px[round((fi + 2) * 1000.0 / 60.0, 1)] = _render_no_text_rgba(hl, bg_rgba=[49, 50, 51, 255])
                hl.step_frames(1)
            tt_lt = lt_cnt[0]
            for fi in range(32, 40):
                if (fi % 2) == 0:
                    tt_enter_px[round((fi + 2) * 1000.0 / 60.0, 1)] = _render_no_text_rgba(hl, bg_rgba=[49, 50, 51, 255])
                hl.step_frames(1)
            tts_end = hl.find_nodes(lambda n: "toast_anim_wrap__" in (n.get("path") or ""))
            if tts_end:
                tt_ys.append(round(_node_rect_logical(tts_end[0])[1], 2))
            tt_exit_ys = []
            tt_exit_px = {}
            tt_ex_idx = -1
            for _ in range(110):
                tts = hl.find_nodes(lambda n: "toast_anim_wrap__" in (n.get("path") or "") and _is_effectively_visible(n))
                if tts:
                    y_now = round(_node_rect_logical(tts[0])[1], 2)
                    if tt_ys and y_now < tt_ys[-1] - 0.1:
                        tt_exit_ys.append(y_now)
                        if tt_ex_idx < 0:
                            tt_ex_idx = 0
                if tt_ex_idx >= 0 and tt_ex_idx <= 40:
                    if (tt_ex_idx % 2) == 0:
                        tt_exit_px[round(tt_ex_idx * 1000.0 / 60.0, 1)] = _render_no_text_rgba(hl, bg_rgba=[49, 50, 51, 255])
                    tt_ex_idx += 1
                hl.step_frames(1)
            tt_exit_px[600.0] = _render_no_text_rgba(hl, bg_rgba=[49, 50, 51, 255])
            tt_gone = len(hl.find_nodes(lambda n: "toast_anim_wrap__" in (n.get("path") or "") and _is_effectively_visible(n))) == 0
            ref_tt_enter = [y for p, y in zip(ref_tt["phases"], ref_tt["y_ref"]) if p == "enter_anim"][:len(tt_ys)]
            linf_tt, _, _, _ = _best_shift_linf(tt_ys, ref_tt_enter, max_shift=2, scale_norm=True)
            kf_tt_cmp = _merge_roi_audits([
                _compare_roi_keyframes_against_ref(ref_tt, tt_enter_px, max_mae=20.0, phase_window_ms=50.0, phases_allowed=("enter_anim", "hold")),
                _compare_roi_keyframes_against_ref(ref_tt, tt_exit_px, max_mae=20.0, phase_window_ms=50.0, phases_allowed=("exit_anim", "post_settle")),
            ], max_mae=20.0)
            _rec_roi_audit("OreToast_600ms_top", kf_tt_cmp)
            ok_tt = (len(set(tt_ys)) >= 12 and linf_tt <= 0.15 and tt_gone and tt_lt == 0 and kf_tt_cmp["passed"])
            _rec("OreToast_600ms_top", "OreToast_600ms_top", ok_tt, {
                "norm_linf": linf_tt, "start_y": tt_ys[0] if tt_ys else None,
                "end_y": tt_ys[-1] if tt_ys else None, "auto_dismiss": tt_gone,
                "roi_png_mae": kf_tt_cmp["max_mae"], "roi_png_checked": kf_tt_cmp["checked"],
                "layout_tree_calls": tt_lt,
            })
            ok_tt_ex = (len(set(tt_exit_ys)) >= 8 and tt_gone and tt_exit_ys[-1] < tt_exit_ys[0]) if tt_exit_ys else False
            _rec("OreToast_600ms_exit", "OreToast_600ms_top", ok_tt_ex, {
                "exit_frames": len(tt_exit_ys), "start_y": tt_exit_ys[0] if tt_exit_ys else None,
                "end_y": tt_exit_ys[-1] if tt_exit_ys else None, "auto_dismiss": tt_gone,
            })
            reset_notification_queues()
        finally:
            layout_mod.layout_tree = orig_lt

    # --- 18 & 19. Touch-Mode Trajectories (OreSlider_Touch_Drag_300ms + TouchScrollbar_2s_FadeOut) ---
    with OreUiHeadlessSession(
        res={"phys_width": 1260, "phys_height": 720, "gui_scale": 2.0},
        touch_mode=True,
        animations_enabled=True,
        oracle_bg=False,
    ) as hl_t:
        import pyreact.layout as layout_mod
        from oreui.templates.settings_screen import SettingsTemplate

        lt_cnt = [0]
        orig_lt = layout_mod.layout_tree

        def _cnt_lt_t(*a, **kw):
            lt_cnt[0] += 1
            return orig_lt(*a, **kw)

        layout_mod.layout_tree = _cnt_lt_t
        try:
            # 18. OreSlider_Touch_Drag_300ms (300ms spring chase on Touch drag + ROI pixel audit!)
            ref_td = _load_traj("OreSlider_Touch_Drag_300ms")
            ref_td_anim = [y for p, y in zip(ref_td["phases"], ref_td["y_ref"]) if p in ("move", "anim", "post_settle")]
            hl_t.push_element(SettingsTemplate(initialCategory="audio", inGame=False), settle_frames=38)
            sl = sorted(hl_t.find_nodes(lambda n: n.get("type") == "slider" and _is_effectively_visible(n)), key=lambda n: _node_rect_logical(n)[1])[0]
            sl_path = sl["path"]
            x99, ymid = _slider_norm_phys(hl_t, sl, 0.99)
            x35, _ = _slider_norm_phys(hl_t, sl, 0.35)
            hl_t.session.move_mouse(x99, ymid)
            hl_t.session.mouse_down(x99, ymid, button=0)
            hl_t.step_frames(1)
            hl_t.session.move_mouse(x35, ymid)
            v_td0 = _slider_vis_pct(hl_t, sl_path)
            td_frames_ms = {0.0: _render_no_text_rgba(hl_t)}
            hl_t.step_frames(1)  # flush React onChange label commit
            lt_cnt[0] = 0
            td_curve = [v_td0, _slider_vis_pct(hl_t, sl_path)]
            td_frames_ms[round(1000.0 / 60.0, 1)] = _render_no_text_rgba(hl_t)
            for fi in range(19):
                hl_t.step_frames(1)
                td_curve.append(_slider_vis_pct(hl_t, sl_path))
                td_frames_ms[round((fi + 2) * 1000.0 / 60.0, 1)] = _render_no_text_rgba(hl_t)
            hl_t.session.mouse_up(x35, ymid, button=0)
            td_lt = lt_cnt[0]
            linf_td, _, _, _ = _best_shift_linf(td_curve, ref_td_anim[:len(td_curve)], max_shift=2, scale_norm=True)
            kf_td_cmp = _compare_roi_keyframes_against_ref(
                ref_td, td_frames_ms, max_mae=6.0, phases_allowed=("move", "anim", "post_settle")
            )
            _rec_roi_audit("OreSlider_Touch_Drag_300ms", kf_td_cmp)
            lag_frame1 = td_curve[1] - 35.0
            ok_td = (lag_frame1 > 10.0 and min(td_curve) < 34.5 and abs(td_curve[-1] - 35.0) <= 2.0 and linf_td <= 0.10 and td_lt == 0 and kf_td_cmp["passed"])
            _rec("OreSlider_Touch_Drag_300ms", "OreSlider_Touch_Drag_300ms", ok_td, {
                "norm_linf": linf_td, "frame1_lag_pct": round(lag_frame1, 2),
                "min_pct": min(td_curve), "end_pct": td_curve[-1],
                "roi_png_mae": kf_td_cmp["max_mae"], "roi_png_checked": kf_td_cmp["checked"],
                "layout_tree_calls": td_lt,
            })

            # 19. TouchScrollbar_2s_FadeOut (0s snap to 0.9 -> 2000ms linear fade to 0.0 + ROI pixel audit!)
            ref_ts = _load_traj("TouchScrollbar_2s_FadeOut")
            ref_ts_fade = [y for p, y in zip(ref_ts["phases"], ref_ts["y_ref"]) if p in ("anim", "post_settle")]
            hl_t.push_element(SettingsTemplate(initialCategory="accessibility", inGame=False), settle_frames=38)
            svs = [n for n in hl_t.find_nodes(lambda x: x.get("type") == "scroll_view" and _is_effectively_visible(x)) if _node_rect_logical(n)[2] >= 250.0]
            assert svs, "Missing Touch scroll_view on Settings right pane"
            sv_container_prefix = svs[0]["path"].split("/sv_touch__")[0] + "/"
            bars = [n for n in hl_t.find_nodes(lambda x: "ore_touch_scrollbar__" in (x.get("path") or "")) if (n.get("path") or "").startswith(sv_container_prefix)]
            assert bars, "Missing matching ore_touch_scrollbar under %s" % sv_container_prefix
            bar_path = bars[0]["path"]
            a_rest = _ctrl_alpha(hl_t, bar_path)
            hl_t.session.context.get_top_screen().GetBaseUIControl(svs[0]["path"]).asScrollView().SetScrollViewPos(70.0)
            hl_t.step_frames(1)
            lt_cnt[0] = 0
            ts_alphas = []
            ts_frames_ms = {}
            for fi in range(126):
                if fi < 125:
                    ts_alphas.append(round(_ctrl_alpha(hl_t, bar_path) or 0.0, 4))
                if (fi % 5) == 0:
                    ts_frames_ms[round(fi * 1000.0 / 60.0, 1)] = _render_no_text_rgba(hl_t)
                hl_t.step_frames(1)
            ts_lt = lt_cnt[0]
            linf_ts, _, _, _ = _best_shift_linf(ts_alphas, ref_ts_fade[:len(ts_alphas)], max_shift=4)
            kf_ts_cmp = _compare_roi_keyframes_against_ref(
                ref_ts, ts_frames_ms, max_mae=10.0, phase_window_ms=90.0, phases_allowed=("anim",)
            )
            _rec_roi_audit("TouchScrollbar_2s_FadeOut", kf_ts_cmp)
            ok_ts = (a_rest <= 0.01 and max(ts_alphas[:3]) >= 0.85 and ts_alphas[-1] <= 0.01 and linf_ts <= 0.08 and ts_lt == 0 and kf_ts_cmp["passed"])
            _rec("TouchScrollbar_2s_FadeOut", "TouchScrollbar_2s_FadeOut", ok_ts, {
                "linf_alpha": linf_ts, "rest": a_rest, "peak": max(ts_alphas[:3]),
                "end": ts_alphas[-1],
                "roi_png_mae": kf_ts_cmp["max_mae"], "roi_png_checked": kf_ts_cmp["checked"],
                "layout_tree_calls": ts_lt,
            })
        finally:
            layout_mod.layout_tree = orig_lt

    # Native Mojang toast_screen.json Ch1 Oracle check
    toast_oracle = verify_native_toast_oracle()
    _safe_print("  [%s] %-38s | sb_h=%.1f vs %.1f, bot=%.1f vs %.1f" % (
        "PASS" if toast_oracle["passed"] else "FAIL",
        "Native_Mojang_ToastScreen_Ch1_Oracle",
        toast_oracle["snackbar"]["pyreact"]["logical_h"],
        toast_oracle["snackbar"]["vanilla"]["logical_h"],
        toast_oracle["snackbar"]["pyreact"]["bottom_margin"],
        toast_oracle["snackbar"]["vanilla"]["bottom_margin"],
    ))

    # G3: 186 Official Intermediate PNG integrity + Real Mid-Frame ROI Pixel Audit summary
    roi_audit_ok = bool(len(roi_pixel_audits) >= 18 and all(v["passed"] for v in roi_pixel_audits.values()))
    total_roi_frames = sum(v["checked"] for v in roi_pixel_audits.values())
    mid_frame_roi_audit = {
        "passed": roi_audit_ok,
        "trajectories_audited": len(roi_pixel_audits),
        "trajectories_passed": sum(1 for v in roi_pixel_audits.values() if v["passed"]),
        "total_frames_compared": total_roi_frames,
        "worst_mae": round(max(v["max_mae"] for v in roi_pixel_audits.values()), 2) if roi_pixel_audits else 0.0,
        "trajectories": roi_pixel_audits,
    }
    png186_res = _audit_all_186_keyframe_pngs()
    png186_res["mid_frame_roi_pixel_audit_summary"] = {
        "passed": mid_frame_roi_audit["passed"],
        "trajectories_audited": mid_frame_roi_audit["trajectories_audited"],
        "trajectories_passed": mid_frame_roi_audit["trajectories_passed"],
        "total_frames_compared": mid_frame_roi_audit["total_frames_compared"],
    }
    _safe_print("  [%s] %-38s | %d/%d PNGs valid | ROI pixel audit: %d/%d trajs (%d mid-frames)" % (
        "PASS" if (png186_res["passed"] and mid_frame_roi_audit["passed"]) else "FAIL",
        "Official_186_Keyframe_PNGs_Audit",
        png186_res["valid"], png186_res["total"],
        mid_frame_roi_audit["trajectories_passed"], mid_frame_roi_audit["trajectories_audited"],
        mid_frame_roi_audit["total_frames_compared"],
    ))

    # G2: Full-Screen Complement Anti-Side-Effect Gate (ALL 12/12 official masks!)
    complement_res = _run_complement_side_effect_gate()
    _safe_print("  [%s] %-38s | %d/%d masks | %s" % (
        "PASS" if complement_res["passed"] else "FAIL",
        "Complement_Anti_SideEffect_Gate",
        complement_res.get("checked_masks", 0),
        complement_res.get("total_manifest_masks", 0),
        json.dumps(dict((k, v.get("passed")) for k, v in (complement_res.get("results") or {}).items()), ensure_ascii=True)[:110],
    ))

    # G2: Animation Steady-State Convergence Gate (anim=True settled == anim=False, 0px diff across 9 scenarios!)
    conv_res = _run_convergence_equivalence_gate()
    _safe_print("  [%s] %-38s | %d scenarios | %s" % (
        "PASS" if conv_res["passed"] else "FAIL",
        "SteadyState_Convergence_Equivalence",
        conv_res.get("scenario_count", len(conv_res.get("scenarios") or {})),
        json.dumps(dict((k, v.get("diff_pixels")) for k, v in conv_res["scenarios"].items()), ensure_ascii=True)[:110],
    ))

    # Blind Spot 5: 1920x1080@4x Compact Layout Dynamic Verification
    compact_res = _run_compact_4x_dynamic_check()
    _safe_print("  [%s] %-38s | %s" % (
        "PASS" if compact_res["passed"] else "FAIL",
        "Compact_1920x1080_4x_Dynamic_Gate",
        json.dumps(compact_res, ensure_ascii=True)[:110],
    ))

    missing_animated = sorted(set(manifest_res["animated_ch3b_ids"]) - covered_ch3b)
    all_traj_ok = all(c["passed"] for c in checks)
    passed = bool(
        manifest_res["passed"]
        and len(missing_animated) == 0
        and all_traj_ok
        and toast_oracle["passed"]
        and png186_res["passed"]
        and mid_frame_roi_audit["passed"]
        and complement_res["passed"]
        and conv_res["passed"]
        and compact_res["passed"]
    )
    return {
        "passed": passed,
        "manifest": manifest_res,
        "missing_animated_ch3b_ids": missing_animated,
        "trajectory_pass_count": sum(1 for c in checks if c["passed"]),
        "trajectory_total_count": len(checks),
        "checks": checks,
        "native_toast_oracle": toast_oracle,
        "official_186_pngs": png186_res,
        "mid_frame_roi_pixel_audit": mid_frame_roi_audit,
        "complement_anti_side_effect": complement_res,
        "steady_state_convergence": conv_res,
        "compact_4x_dynamic": compact_res,
        "page_cache_eviction_gate": m1_page_cache_res,
    }


def main():
    parser = argparse.ArgumentParser(description="Channel 3B v2 Full-Trajectory Equivalence Gate + Mojang Toast Oracle")
    parser.add_argument("--out", default=_DEFAULT_OUT)
    args = parser.parse_args()
    _safe_print("=== Channel 3B v2: Full-Trajectory 60Hz Equivalence Gate + Mojang Toast Oracle ===")
    res = run_channel3b_trajectory_v2()
    _ensure_dirs(os.path.dirname(os.path.abspath(args.out)))
    with io.open(_to_unicode_path(args.out), "w", encoding="utf-8") as f:
        f.write(unicode(json.dumps(_coerce_unicode(res), indent=2, ensure_ascii=False)))
    _safe_print("=== Channel 3B v2 Summary: Manifest=%s | Trajectories=%d/%d | Masks=%d/%d | Conv=%d/%d | RoiAudit=%d/%d (%d frames) | ToastOracle=%s | Missing=%r ===" % (
        "PASS" if res["manifest"]["passed"] else "FAIL",
        res["trajectory_pass_count"],
        res["trajectory_total_count"],
        res["complement_anti_side_effect"].get("checked_masks", 0),
        res["complement_anti_side_effect"].get("total_manifest_masks", 0),
        sum(1 for v in res["steady_state_convergence"]["scenarios"].values() if v.get("passed")),
        len(res["steady_state_convergence"]["scenarios"]),
        res["mid_frame_roi_pixel_audit"]["trajectories_passed"],
        res["mid_frame_roi_pixel_audit"]["trajectories_audited"],
        res["mid_frame_roi_pixel_audit"]["total_frames_compared"],
        "PASS" if res["native_toast_oracle"]["passed"] else "FAIL",
        res["missing_animated_ch3b_ids"],
    ))
    return 0 if res["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
