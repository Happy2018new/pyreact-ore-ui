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
_NATIVE_TOAST_TRUTH_PATH = os.path.join(_OREUI_REPO, "docs", "native_toast_truth.json")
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


def _eval_curve_linf(y_pyr, y_ref):
    """Compare two 60Hz sampled curves in raw physical units and return `(linf, max_dy_pyr, max_dy_ref)`."""
    n = min(len(y_pyr), len(y_ref))
    if n < 2:
        return 999.0, 0.0, 0.0
    a = [float(v) for v in y_pyr[:n]]
    b = [float(v) for v in y_ref[:n]]
    linf = max(abs(a[i] - b[i]) for i in range(n))
    max_dy_a = max(abs(a[i] - a[i - 1]) for i in range(1, n))
    max_dy_b = max(abs(b[i] - b[i - 1]) for i in range(1, n))
    return round(linf, 4), round(max_dy_a, 4), round(max_dy_b, 4)


def _best_shift_linf(y_pyr, y_ref, max_shift=2):
    """Allow +-1..2 frame commit phase offset while enforcing exact raw physical values (zero scale_norm)."""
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
        linf, da, db = _eval_curve_linf(a, b)
        if linf < best[0]:
            best = (linf, da, db, sh)
    return best


def _extract_active_window(vals, tol_ratio=0.0005, strip_leading=True):
    """Extract `(active_vals, dur_frames, i0, i1)` from a 60Hz sampled trajectory.

    - `i0` is the last leading stationary sample immediately before motion starts (`t = 0`),
      or `0` when `strip_leading=False` (for discrete `step-start` / `steps(N)` animations).
    - `i1` is the first trailing settled sample immediately after motion finishes (`t = T`).
    - `dur_frames = i1 - i0` is the true active motion duration in 60Hz frame intervals.
    """
    n = len(vals)
    if n < 2:
        return [float(v) for v in vals], 0, 0, max(0, n - 1)
    a = [float(v) for v in vals]
    v0 = a[0]
    v1 = a[-1]
    peak_span = max(max(a) - min(a), abs(v1 - v0))
    if peak_span <= 1e-6:
        return [v0, v1], 0, 0, 0
    tol = max(1e-4, float(tol_ratio) * peak_span)
    if strip_leading:
        first_move = None
        for i in range(1, n):
            if abs(a[i] - v0) > tol:
                first_move = i
                break
        if first_move is None:
            return [v0, v1], 0, 0, 0
        i0 = max(0, first_move - 1)
    else:
        i0 = 0
    last_move = i0
    for j in range(n - 1, i0, -1):
        if abs(a[j] - v1) > tol:
            last_move = j
            break
    i1 = min(n - 1, last_move + 1)
    return a[i0:i1 + 1], int(i1 - i0), i0, i1


def _resample_curve_u(norm_vals, n_pts=25):
    """Linearly resample a normalized curve onto `n_pts` uniform progress points `u in [0, 1]`."""
    m = len(norm_vals)
    if m == 0:
        return [0.0] * n_pts
    if m == 1:
        return [float(norm_vals[0])] * n_pts
    out = []
    for k in range(n_pts):
        pos = float(k) * float(m - 1) / float(n_pts - 1)
        lo = int(math.floor(pos))
        hi = min(m - 1, lo + 1)
        frac = pos - lo
        out.append(float(norm_vals[lo]) * (1.0 - frac) + float(norm_vals[hi]) * frac)
    return out


def _eval_strict_trajectory(
    pyr_vals,
    ref_vals,
    max_shift=2,
    eps_endpoint_px=1.0,
    eps_shape_linf=0.04,
    eps_dur_frames=2,
    allow_abs_offset=False,
    strip_leading=True,
):
    """Generalized Strict 3-Part Trajectory Equivalence Evaluator (zero `scale_norm` masking!).

    Enforces ALL THREE independent physical invariants:
      1. **Endpoint & Amplitude absolute parity**:
         - `allow_abs_offset=False`: `|pyr_start - ref_start| <= eps_endpoint_px`,
           `|pyr_end - ref_end| <= eps_endpoint_px`, `|pyr_span - ref_span| <= eps_endpoint_px`,
           and peak excursion error `<= eps_endpoint_px`.
         - `allow_abs_offset=True`: compares exact physical delta `(y(t) - y(0))` against
           `(ref(t) - ref(0))` so travel distance and overshoot amplitude are NEVER erased!
      2. **True active motion duration parity**:
         `|dur_pyr_frames - dur_ref_frames| <= eps_dur_frames` (strictly separates 200ms vs 250ms,
         150ms vs 250ms, 500ms vs 600ms, 400ms vs 600ms).
      3. **Tight normalized shape / easing curve parity**:
         Normalizes each active curve by true physical span BEFORE boundary-padded phase search
         (never slicing away edge mismatches!), asserting `shape_linf <= eps_shape_linf`
         (strictly separates `linear` vs `ease-out` vs `ease-in-out` vs spring curves).
    """
    if not pyr_vals or not ref_vals or len(pyr_vals) < 2 or len(ref_vals) < 2:
        return {
            "passed": False,
            "endpoint_ok": False,
            "dur_ok": False,
            "shape_ok": False,
            "pyr_start": None,
            "pyr_end": None,
            "ref_start": None,
            "ref_end": None,
            "start_err": 999.0,
            "end_err": 999.0,
            "span_err": 999.0,
            "peak_err": 999.0,
            "dur_pyr_frames": 0,
            "dur_ref_frames": 0,
            "dur_diff_frames": 999,
            "shape_linf": 999.0,
            "easing_linf_u": 999.0,
            "abs_linf": 999.0,
            "max_dy_pyr": 0.0,
            "max_dy_ref": 0.0,
            "best_shift": 0,
        }

    p_act, dur_p, _pi0, _pi1 = _extract_active_window(pyr_vals, strip_leading=strip_leading)
    r_act, dur_r, _ri0, _ri1 = _extract_active_window(ref_vals, strip_leading=strip_leading)

    p0, p1 = float(p_act[0]), float(p_act[-1])
    r0, r1 = float(r_act[0]), float(r_act[-1])
    p_span = p1 - p0
    r_span = r1 - r0
    start_err = abs(p0 - r0)
    end_err = abs(p1 - r1)
    span_err = abs(p_span - r_span)

    p_dmin = min(v - p0 for v in p_act)
    p_dmax = max(v - p0 for v in p_act)
    r_dmin = min(v - r0 for v in r_act)
    r_dmax = max(v - r0 for v in r_act)
    peak_err = max(abs(p_dmin - r_dmin), abs(p_dmax - r_dmax))

    if allow_abs_offset:
        endpoint_ok = (span_err <= float(eps_endpoint_px)) and (peak_err <= float(eps_endpoint_px))
    else:
        endpoint_ok = (
            start_err <= float(eps_endpoint_px)
            and end_err <= float(eps_endpoint_px)
            and span_err <= float(eps_endpoint_px)
            and peak_err <= float(eps_endpoint_px)
        )

    dur_diff = abs(int(dur_p) - int(dur_r))
    dur_ok = (dur_p > 0 and dur_r > 0 and dur_diff <= int(eps_dur_frames))

    is_osc = (abs(r_span) <= max(1e-3, 0.05 * max(r_dmax - r_dmin, 1e-6)))
    if is_osc:
        r_scale = max(r_dmax - r_dmin, 1e-6)
        p_scale = max(p_dmax - p_dmin, 1e-6)
        r_norm = [(v - r0) / r_scale for v in r_act]
        p_norm = [(v - p0) / p_scale for v in p_act]
        p_left_pad, p_right_pad = 0.0, (p1 - p0) / p_scale
        r_left_pad, r_right_pad = 0.0, (r1 - r0) / r_scale
    else:
        r_scale = r_span
        if (p_span * r_span) < 0.0 or abs(p_span) <= 1e-6:
            p_scale = r_span
        else:
            p_scale = p_span
        r_norm = [(v - r0) / r_scale for v in r_act]
        p_norm = [(v - p0) / p_scale for v in p_act]
        p_left_pad, p_right_pad = 0.0, (p1 - p0) / p_scale
        r_left_pad, r_right_pad = 0.0, 1.0

    L = max(len(p_norm), len(r_norm))
    best_shape = 999.0
    best_abs = 999.0
    best_sh = 0
    for sh in range(-int(max_shift), int(max_shift) + 1):
        cur_shape = 0.0
        cur_abs = 0.0
        for i in range(L):
            pi = i + sh
            if pi < 0:
                pv_n = p_left_pad
                pv_raw = p0
            elif pi >= len(p_norm):
                pv_n = p_right_pad
                pv_raw = p1
            else:
                pv_n = p_norm[pi]
                pv_raw = p_act[pi]
            if i >= len(r_norm):
                rv_n = r_right_pad
                rv_raw = r1
            else:
                rv_n = r_norm[i]
                rv_raw = r_act[i]
            ds = abs(pv_n - rv_n)
            if ds > cur_shape:
                cur_shape = ds
            if allow_abs_offset:
                da = abs((pv_raw - p0) - (rv_raw - r0))
            else:
                da = abs(pv_raw - rv_raw)
            if da > cur_abs:
                cur_abs = da
        if (cur_shape < best_shape - 1e-9) or (abs(cur_shape - best_shape) <= 1e-9 and abs(sh) < abs(best_sh)):
            best_shape = cur_shape
            best_abs = cur_abs
            best_sh = sh

    pu = _resample_curve_u(p_norm, n_pts=25)
    ru = _resample_curve_u(r_norm, n_pts=25)
    easing_linf_u = max(abs(pu[k] - ru[k]) for k in range(len(pu)))
    max_dy_p = max([abs(p_act[i] - p_act[i - 1]) for i in range(1, len(p_act))] or [0.0])
    max_dy_r = max([abs(r_act[i] - r_act[i - 1]) for i in range(1, len(r_act))] or [0.0])

    shape_ok = (best_shape <= float(eps_shape_linf))
    passed = bool(endpoint_ok and dur_ok and shape_ok)
    return {
        "passed": passed,
        "endpoint_ok": bool(endpoint_ok),
        "dur_ok": bool(dur_ok),
        "shape_ok": bool(shape_ok),
        "pyr_start": round(p0, 3),
        "pyr_end": round(p1, 3),
        "ref_start": round(r0, 3),
        "ref_end": round(r1, 3),
        "start_err": round(start_err, 3),
        "end_err": round(end_err, 3),
        "span_err": round(span_err, 3),
        "peak_err": round(peak_err, 3),
        "dur_pyr_frames": int(dur_p),
        "dur_ref_frames": int(dur_r),
        "dur_diff_frames": int(dur_diff),
        "shape_linf": round(best_shape, 4),
        "easing_linf_u": round(easing_linf_u, 4),
        "abs_linf": round(best_abs, 3),
        "max_dy_pyr": round(max_dy_p, 4),
        "max_dy_ref": round(max_dy_r, 4),
        "best_shift": int(best_sh),
    }


def _compare_fg_union_stats(buf_pyr, buf_ref, bg_rgb=None, bg_buf=None, bg_thr=2):
    """Compute foreground-union `(fg_iou, fg_mae, union_px, inter_px, ref_fg_px, pyr_fg_px)`.

    Evaluates pixel diff specifically over foreground union mask `M = (ref != bg) | (pyr != bg)`
    so errors on compact controls (Snackbar / Toast / Switch) CANNOT be diluted by large backgrounds!
    """
    n_bytes = min(len(buf_pyr), len(buf_ref))
    total = n_bytes // 4
    if total <= 0:
        return 0.0, 255.0, 0, 0, 0, 0
    bp = bytearray(buf_pyr)
    br = bytearray(buf_ref)
    thr = int(bg_thr)
    inter = 0
    union = 0
    ref_cnt = 0
    pyr_cnt = 0
    sum_err = 0
    end = total * 4

    if bg_buf is not None and len(bg_buf) >= end:
        bb = bytearray(bg_buf)
        i = 0
        while i < end:
            b0 = bb[i]
            b1 = bb[i + 1]
            b2 = bb[i + 2]
            r0 = br[i]
            r1 = br[i + 1]
            r2 = br[i + 2]
            p0 = bp[i]
            p1 = bp[i + 1]
            p2 = bp[i + 2]
            r_fg = (abs(r0 - b0) > thr or abs(r1 - b1) > thr or abs(r2 - b2) > thr)
            p_fg = (abs(p0 - b0) > thr or abs(p1 - b1) > thr or abs(p2 - b2) > thr)
            if r_fg:
                ref_cnt += 1
            if p_fg:
                pyr_cnt += 1
            if r_fg or p_fg:
                union += 1
                if r_fg and p_fg:
                    inter += 1
                sum_err += abs(p0 - r0) + abs(p1 - r1) + abs(p2 - r2)
            i += 4
    else:
        if bg_rgb is not None:
            b0, b1, b2 = int(bg_rgb[0]), int(bg_rgb[1]), int(bg_rgb[2])
        else:
            b0, b1, b2 = br[0], br[1], br[2]
        i = 0
        while i < end:
            r0 = br[i]
            r1 = br[i + 1]
            r2 = br[i + 2]
            p0 = bp[i]
            p1 = bp[i + 1]
            p2 = bp[i + 2]
            r_fg = (abs(r0 - b0) > thr or abs(r1 - b1) > thr or abs(r2 - b2) > thr)
            p_fg = (abs(p0 - b0) > thr or abs(p1 - b1) > thr or abs(p2 - b2) > thr)
            if r_fg:
                ref_cnt += 1
            if p_fg:
                pyr_cnt += 1
            if r_fg or p_fg:
                union += 1
                if r_fg and p_fg:
                    inter += 1
                sum_err += abs(p0 - r0) + abs(p1 - r1) + abs(p2 - r2)
            i += 4

    if union == 0:
        return 1.0, 0.0, 0, 0, 0, 0
    fg_iou = float(inter) / float(union)
    fg_mae = float(sum_err) / float(union * 3)
    return round(fg_iou, 4), round(fg_mae, 3), union, inter, ref_cnt, pyr_cnt


def _sample_snackbar_text_alpha(hl):
    """Return `(max_leaf_alpha, leaf_count)` across all text leaves (`Label` or glyph `Image`) under Snackbar.

    Checks each text leaf's OWN `alpha` (NOT parent Panel alpha), because real Bedrock/NetEase
    `Panel.SetAlpha` does NOT propagate to child `Label`/`Image` controls!
    """
    alphas = []
    for n in hl.all_nodes():
        p = n.get("path") or ""
        if "snackbar_anim_wrap__" not in p:
            continue
        if not _is_effectively_visible(n):
            continue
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
            alphas.append(float(n.get("alpha", 1.0)))
    if not alphas:
        return None, 0
    return round(max(alphas), 4), len(alphas)


def _measure_text_peak_luma_in_rect(frame, rect_logical, gui_scale=2.0):
    """Measure peak pixel luminance `(0..255)` inside a logical rect (e.g. Snackbar bar) with text visible."""
    w = int(frame["width"])
    h = int(frame["height"])
    s = float(gui_scale)
    x0 = max(0, min(w, int(math.floor(rect_logical[0] * s))))
    y0 = max(0, min(h, int(math.floor(rect_logical[1] * s))))
    x1 = max(x0, min(w, int(math.ceil((rect_logical[0] + rect_logical[2]) * s))))
    y1 = max(y0, min(h, int(math.ceil((rect_logical[1] + rect_logical[3]) * s))))
    if x1 <= x0 or y1 <= y0:
        return 0.0
    ba = bytearray(frame["rgba"])
    stride = w * 4
    peak = 0.0
    for y in range(y0, y1):
        row = y * stride
        for x in range(x0, x1):
            off = row + x * 4
            luma = (ba[off] + ba[off + 1] + ba[off + 2]) / 3.0
            if luma > peak:
                peak = luma
    return round(peak, 2)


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
    """Render full frame with all text glyphs hidden WITHOUT advancing `_vclock` (zero `step_frames`).

    Native `label` nodes are hidden via `SetAlpha(0.0)` (preserving `"100%c"` container layout width),
    while bitmap glyph `Image` nodes (`pxg`/`smg`/`textures/pyreact_ore/type/`) use `SetVisible(False)`.
    """
    top = hl.session.context.get_top_screen()
    hidden_vis = []
    hidden_alpha = []
    for n in hl.all_nodes():
        if not _is_effectively_visible(n):
            continue
        p = n.get("path") or ""
        ntype = n.get("type") or ""
        tex = str(n.get("texture") or "")
        base = p.rsplit("/", 1)[-1]
        if ntype == "label":
            ctrl = top.GetBaseUIControl(p)
            if ctrl is not None and hasattr(ctrl, "SetAlpha"):
                hidden_alpha.append((p, float(n.get("alpha", 1.0))))
                ctrl.SetAlpha(0.0)
        elif (
            "textures/pyreact_ore/type/" in tex
            or "textures/pyreact_ore/glyph" in tex
            or "textures/pyreact_ore/font" in tex
            or base.startswith("pxg")
            or base.startswith("smg")
        ):
            ctrl = top.GetBaseUIControl(p)
            if ctrl is not None:
                ctrl.SetVisible(False, False)
                hidden_vis.append(p)
    top.UpdateScreen(False)
    try:
        if bg_rgba is not None:
            return hl.session.render_rgba_fast(draw_placeholders=False, bg_rgba=bg_rgba, force_full=True)
        return hl.session.render_rgba_fast(draw_placeholders=False, force_full=True)
    finally:
        for p, orig_a in hidden_alpha:
            ctrl = top.GetBaseUIControl(p)
            if ctrl is not None and hasattr(ctrl, "SetAlpha"):
                ctrl.SetAlpha(orig_a)
        for p in hidden_vis:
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
    min_fg_iou=None,
    max_fg_mae=None,
    bg_rgb=None,
    bg_buf=None,
    bg_thr=None,
):
    """Compare captured Pyreact no-text frames against official ROI PNGs with full-ROI + foreground-union metrics."""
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
            "min_fg_iou": 0.0,
            "max_fg_mae": 255.0,
            "mean_fg_mae": 255.0,
            "bound_max_mae": float(max_mae),
            "bound_min_fg_iou": float(min_fg_iou) if min_fg_iou is not None else None,
            "bound_max_fg_mae": float(max_fg_mae) if max_fg_mae is not None else None,
            "frames": [],
        }
    rx, ry, rw, rh = [int(v) for v in roi]
    avail_ts = sorted(py_frames_by_ms.keys())
    sample_pf = py_frames_by_ms[avail_ts[0]]
    pf_w, pf_h = int(sample_pf["width"]), int(sample_pf["height"])

    # Auto-resolve static `pre` ROI buffer as background reference when neither `bg_rgb` nor `bg_buf` is passed
    eff_bg_buf = bg_buf
    if eff_bg_buf is None and bg_rgb is None and traj_dict:
        for pre_kf in (traj_dict.get("keyframes_png") or []):
            if pre_kf.get("phase") == "pre" and pre_kf.get("png"):
                pre_full = os.path.join(_OREUI_REPO, pre_kf["png"])
                if os.path.isfile(_to_unicode_path(pre_full)):
                    pw, ph_i, prgba = decode_png_rgba(_to_unicode_path(pre_full))
                    if pw == pf_w and ph_i == pf_h and (rw < pw or rh < ph_i):
                        pw, ph_i, prgba = crop_rgba(prgba, pw, ph_i, rx, ry, rw, rh)
                    if pw == rw and ph_i == rh:
                        eff_bg_buf = prgba
                break
    eff_bg_thr = int(bg_thr) if bg_thr is not None else (2 if bg_rgb is not None else 4)
    strict_fg = (min_fg_iou is not None) or (max_fg_mae is not None)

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
        if ref_w == pf_w and ref_h == pf_h and (rw < ref_w or rh < ref_h):
            ref_w, ref_h, ref_rgba = crop_rgba(ref_rgba, ref_w, ref_h, rx, ry, rw, rh)
        cands = [t for t in avail_ts if abs(float(t) - float(at_ms)) <= float(phase_window_ms)]
        if not cands:
            cands = [min(avail_ts, key=lambda t: abs(float(t) - float(at_ms)))]
        best = None
        best_crop = None
        for t in cands:
            pf = py_frames_by_ms[t]
            cw, ch, py_crop = crop_rgba(pf["rgba"], int(pf["width"]), int(pf["height"]), rx, ry, min(rw, ref_w), min(rh, ref_h))
            if cw != ref_w or ch != ref_h:
                continue
            mae, mis_r, _mis_c, _tot = compare_rgba_stats(py_crop, ref_rgba, thr=thr)
            if strict_fg:
                fg_iou, fg_mae, u_px, _i_px, _r_px, _p_px = _compare_fg_union_stats(
                    py_crop, ref_rgba, bg_rgb=bg_rgb, bg_buf=eff_bg_buf, bg_thr=eff_bg_thr
                )
                key = (fg_mae, -fg_iou, mae, abs(float(t) - float(at_ms)))
            else:
                fg_iou, fg_mae, u_px = None, None, None
                key = (mae, mis_r, abs(float(t) - float(at_ms)))
            if best is None or key < best[0]:
                best = (key, {
                    "t_ref": round(float(at_ms), 2),
                    "t_pyr": round(float(t), 1),
                    "phase": str(ph or ""),
                    "mae": round(mae, 3),
                    "mis_r": round(mis_r, 5),
                    "fg_iou": fg_iou,
                    "fg_mae": fg_mae,
                    "fg_union_px": u_px,
                })
                best_crop = py_crop
        if best is not None:
            rec = best[1]
            if rec["fg_iou"] is None and best_crop is not None:
                fg_iou, fg_mae, u_px, _i_px, _r_px, _p_px = _compare_fg_union_stats(
                    best_crop, ref_rgba, bg_rgb=bg_rgb, bg_buf=eff_bg_buf, bg_thr=eff_bg_thr
                )
                rec["fg_iou"] = fg_iou
                rec["fg_mae"] = fg_mae
                rec["fg_union_px"] = u_px
            per_kf.append(rec)
    if not per_kf:
        return {
            "checked": 0,
            "passed": False,
            "max_mae": 255.0,
            "mean_mae": 255.0,
            "max_mismatch_ratio": 1.0,
            "mean_mismatch_ratio": 1.0,
            "min_fg_iou": 0.0,
            "max_fg_mae": 255.0,
            "mean_fg_mae": 255.0,
            "bound_max_mae": float(max_mae),
            "bound_min_fg_iou": float(min_fg_iou) if min_fg_iou is not None else None,
            "bound_max_fg_mae": float(max_fg_mae) if max_fg_mae is not None else None,
            "frames": [],
        }
    worst_mae = max(x["mae"] for x in per_kf)
    mean_mae = sum(x["mae"] for x in per_kf) / float(len(per_kf))
    worst_mis = max(x["mis_r"] for x in per_kf)
    mean_mis = sum(x["mis_r"] for x in per_kf) / float(len(per_kf))
    min_iou = min(x["fg_iou"] for x in per_kf)
    worst_fg_mae = max(x["fg_mae"] for x in per_kf)
    mean_fg_mae = sum(x["fg_mae"] for x in per_kf) / float(len(per_kf))
    ok = (
        len(per_kf) > 0
        and worst_mae <= float(max_mae)
        and (max_mismatch_ratio is None or worst_mis <= float(max_mismatch_ratio))
        and (min_fg_iou is None or min_iou >= float(min_fg_iou))
        and (max_fg_mae is None or worst_fg_mae <= float(max_fg_mae))
    )
    return {
        "checked": len(per_kf),
        "max_mae": round(worst_mae, 2),
        "mean_mae": round(mean_mae, 2),
        "max_mismatch_ratio": round(worst_mis, 4),
        "mean_mismatch_ratio": round(mean_mis, 4),
        "min_fg_iou": round(min_iou, 4),
        "max_fg_mae": round(worst_fg_mae, 2),
        "mean_fg_mae": round(mean_fg_mae, 2),
        "bound_max_mae": float(max_mae),
        "bound_min_fg_iou": float(min_fg_iou) if min_fg_iou is not None else None,
        "bound_max_fg_mae": float(max_fg_mae) if max_fg_mae is not None else None,
        "passed": bool(ok),
        "frames": [[x["t_ref"], x["t_pyr"], x["mae"], x["mis_r"], x["fg_iou"], x["fg_mae"]] for x in per_kf],
    }


def _merge_roi_audits(parts, max_mae=28.0, max_mismatch_ratio=None, min_fg_iou=None, max_fg_mae=None):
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
            "min_fg_iou": 0.0,
            "max_fg_mae": 255.0,
            "mean_fg_mae": 255.0,
            "bound_max_mae": float(max_mae),
            "bound_min_fg_iou": float(min_fg_iou) if min_fg_iou is not None else None,
            "bound_max_fg_mae": float(max_fg_mae) if max_fg_mae is not None else None,
            "frames": [],
        }
    worst_mae = max(f[2] for f in frames)
    mean_mae = sum(f[2] for f in frames) / float(len(frames))
    worst_mis = max(f[3] for f in frames)
    mean_mis = sum(f[3] for f in frames) / float(len(frames))
    min_iou = min(f[4] for f in frames if len(f) >= 6) if any(len(f) >= 6 for f in frames) else 1.0
    worst_fg_mae = max(f[5] for f in frames if len(f) >= 6) if any(len(f) >= 6 for f in frames) else worst_mae
    mean_fg_mae = (
        sum(f[5] for f in frames if len(f) >= 6) / float(sum(1 for f in frames if len(f) >= 6))
        if any(len(f) >= 6 for f in frames) else mean_mae
    )
    ok = (
        worst_mae <= float(max_mae)
        and (max_mismatch_ratio is None or worst_mis <= float(max_mismatch_ratio))
        and (min_fg_iou is None or min_iou >= float(min_fg_iou))
        and (max_fg_mae is None or worst_fg_mae <= float(max_fg_mae))
    )
    return {
        "checked": len(frames),
        "max_mae": round(worst_mae, 2),
        "mean_mae": round(mean_mae, 2),
        "max_mismatch_ratio": round(worst_mis, 4),
        "mean_mismatch_ratio": round(mean_mis, 4),
        "min_fg_iou": round(min_iou, 4),
        "max_fg_mae": round(worst_fg_mae, 2),
        "mean_fg_mae": round(mean_fg_mae, 2),
        "bound_max_mae": float(max_mae),
        "bound_min_fg_iou": float(min_fg_iou) if min_fg_iou is not None else None,
        "bound_max_fg_mae": float(max_fg_mae) if max_fg_mae is not None else None,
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
            sb_mask_title = by_id["OreSnackbar_Enter_Exit"].get("sample_toast_title") or u"\u5df2\u590d\u5236\u5230\u526a\u8d34\u677f"
            queue_snackbar(sb_mask_title, duration_ms=250.0)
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


def _walk_vanilla_tree(tree):
    out = []
    stack = [tree]
    while stack:
        n = stack.pop()
        if not isinstance(n, dict):
            continue
        out.append(n)
        for ch in reversed(n.get("children") or ()):
            stack.append(ch)
    return out


def _render_vanilla_no_text_rgba(vs, screen_id, bg_rgba):
    """Render Mojang vanilla screen textlessly by setting `alpha=0.0` ONLY on `label` nodes (preserves `100%c` width!)."""
    tree = vs.bridge.call("dump_tree", screen_id=screen_id)
    saved = []
    for n in _walk_vanilla_tree(tree):
        if n.get("type") == "label":
            p = n.get("path")
            saved.append((p, float(n.get("alpha", 1.0))))
            vs.bridge.call("set_alpha", screen_id=screen_id, path=p, alpha=0.0)
    if saved:
        vs.bridge.call("update_screen", screen_id=screen_id, force_update=False)
    try:
        return vs.render_rgba_fast(draw_placeholders=False, bg_rgba=list(bg_rgba), force_full=True)
    finally:
        for p, orig_a in saved:
            vs.bridge.call("set_alpha", screen_id=screen_id, path=p, alpha=orig_a)
        if saved:
            vs.bridge.call("update_screen", screen_id=screen_id, force_update=False)


def _measure_snackbar_pixels(frame, roi_phys, bg_rgb=(49, 50, 51), expected_shadow_rgb=(27, 28, 28), gui_scale=2.0):
    """Exact full-resolution pixel audit of Snackbar bar, bottom shadow, right shadow (`2x10px`), & shadow alpha RGB."""
    w = int(frame["width"])
    h = int(frame["height"])
    rx, ry, rw, rh = [int(v) for v in roi_phys]
    ba = bytearray(frame["rgba"])
    stride = w * 4
    br, bg, bb = bg_rgb
    esr, esg, esb = expected_shadow_rgb

    min_x, min_y = w, h
    max_x, max_y = -1, -1
    bar_x0, bar_y0 = w, h
    bar_x1, bar_y1 = -1, -1
    bar_px = 0
    non_bg_px = 0

    for y in range(max(0, ry), min(h, ry + rh)):
        row = y * stride
        for x in range(max(0, rx), min(w, rx + rw)):
            off = row + x * 4
            r = ba[off]
            g = ba[off + 1]
            b = ba[off + 2]
            if abs(r - br) > 2 or abs(g - bg) > 2 or abs(b - bb) > 2:
                non_bg_px += 1
                if x < min_x:
                    min_x = x
                if x > max_x:
                    max_x = x
                if y < min_y:
                    min_y = y
                if y > max_y:
                    max_y = y
                if abs(r - 31) <= 2 and abs(g - 31) <= 2 and abs(b - 31) <= 2:
                    bar_px += 1
                    if x < bar_x0:
                        bar_x0 = x
                    if x > bar_x1:
                        bar_x1 = x
                    if y < bar_y0:
                        bar_y0 = y
                    if y > bar_y1:
                        bar_y1 = y

    s = float(gui_scale)
    if max_x < min_x or bar_x1 < bar_x0:
        return {
            "logical_w": 0.0,
            "logical_h": 0.0,
            "top_margin": 0.0,
            "bottom_margin": 0.0,
            "bar_rect_logical": [0.0, 0.0, 0.0, 0.0],
            "bar_bottom_margin": 0.0,
            "bar_px": 0,
            "non_bg_px": non_bg_px,
            "bottom_shadow_px": 0,
            "bottom_shadow_mean_rgb": None,
            "shadow_rgb_err": 255.0,
            "right_shadow_any_nonbg_px": 0,
            "right_shadow_exact_px": 0,
        }

    # Bottom shadow strip: 2px logical (4px phys) immediately below bar (`bar_y1+1 .. bar_y1+4`)
    sh_y0 = bar_y1 + 1
    sh_y1 = min(h, bar_y1 + 1 + int(round(2.0 * s)))
    sh_x0 = max(0, bar_x0)
    sh_x1 = min(w, bar_x1 + 1 + int(round(2.0 * s)))
    bsh_cnt = 0
    bsh_r = bsh_g = bsh_b = 0
    for y in range(sh_y0, sh_y1):
        row = y * stride
        for x in range(sh_x0, sh_x1):
            off = row + x * 4
            r = ba[off]
            g = ba[off + 1]
            b = ba[off + 2]
            if abs(r - br) > 2 or abs(g - bg) > 2 or abs(b - bb) > 2:
                bsh_cnt += 1
                bsh_r += r
                bsh_g += g
                bsh_b += b
    if bsh_cnt > 0:
        mr = float(bsh_r) / float(bsh_cnt)
        mg = float(bsh_g) / float(bsh_cnt)
        mb = float(bsh_b) / float(bsh_cnt)
        bsh_mean_rgb = [round(mr, 2), round(mg, 2), round(mb, 2)]
        shadow_rgb_err = round((abs(mr - esr) + abs(mg - esg) + abs(mb - esb)) / 3.0, 3)
    else:
        bsh_mean_rgb = None
        shadow_rgb_err = 255.0

    # Right shadow strip: exact `2x10px` logical (`4x20px` phys) immediately right of bar, offset +2px down!
    rsh_x0 = bar_x1 + 1
    rsh_x1 = min(w, rsh_x0 + int(round(2.0 * s)))
    rsh_y0 = bar_y0 + int(round(2.0 * s))
    rsh_y1 = min(h, bar_y1 + 1)
    rsh_any = 0
    rsh_exact = 0
    for y in range(rsh_y0, rsh_y1):
        row = y * stride
        for x in range(rsh_x0, rsh_x1):
            off = row + x * 4
            r = ba[off]
            g = ba[off + 1]
            b = ba[off + 2]
            if abs(r - br) > 2 or abs(g - bg) > 2 or abs(b - bb) > 2:
                rsh_any += 1
                if abs(r - esr) <= 5 and abs(g - esg) <= 5 and abs(b - esb) <= 5:
                    rsh_exact += 1

    return {
        "logical_w": round((max_x - min_x + 1) / s, 2),
        "logical_h": round((max_y - min_y + 1) / s, 2),
        "top_margin": round(min_y / s, 2),
        "bottom_margin": round((h - (max_y + 1)) / s, 2),
        "bar_rect_logical": [
            round(bar_x0 / s, 2),
            round(bar_y0 / s, 2),
            round((bar_x1 - bar_x0 + 1) / s, 2),
            round((bar_y1 - bar_y0 + 1) / s, 2),
        ],
        "bar_bottom_margin": round((h - (bar_y1 + 1)) / s, 2),
        "bar_px": bar_px,
        "non_bg_px": non_bg_px,
        "bottom_shadow_px": bsh_cnt,
        "bottom_shadow_mean_rgb": bsh_mean_rgb,
        "shadow_rgb_err": shadow_rgb_err,
        "right_shadow_any_nonbg_px": rsh_any,
        "right_shadow_exact_px": rsh_exact,
    }


def _measure_toast_popup_pixels(frame, roi_phys, bg_rgb=(49, 50, 51), gui_scale=2.0):
    """Exact full-resolution pixel audit of Toast Popup geometry & `textures/ui/greyBorder` signature colors."""
    w = int(frame["width"])
    h = int(frame["height"])
    rx, ry, rw, rh = [int(v) for v in roi_phys]
    ba = bytearray(frame["rgba"])
    stride = w * 4
    br, bg, bb = bg_rgb

    min_x, min_y = w, h
    max_x, max_y = -1, -1
    non_bg_px = 0
    outer_000000_px = 0
    bevel_555555_px = 0
    interior_212121_px = 0

    for y in range(max(0, ry), min(h, ry + rh)):
        row = y * stride
        for x in range(max(0, rx), min(w, rx + rw)):
            off = row + x * 4
            r = ba[off]
            g = ba[off + 1]
            b = ba[off + 2]
            if abs(r - br) > 2 or abs(g - bg) > 2 or abs(b - bb) > 2:
                non_bg_px += 1
                if x < min_x:
                    min_x = x
                if x > max_x:
                    max_x = x
                if y < min_y:
                    min_y = y
                if y > max_y:
                    max_y = y
                if r <= 3 and g <= 3 and b <= 3:
                    outer_000000_px += 1
                elif abs(r - 85) <= 3 and abs(g - 85) <= 3 and abs(b - 85) <= 3:
                    bevel_555555_px += 1
                elif abs(r - 33) <= 3 and abs(g - 33) <= 3 and abs(b - 33) <= 3:
                    interior_212121_px += 1

    s = float(gui_scale)
    if max_x < min_x:
        return {
            "logical_x": 0.0,
            "logical_w": 0.0,
            "logical_h": 0.0,
            "top_margin": 999.0,
            "bottom_margin": 0.0,
            "non_bg_px": 0,
            "outer_000000_px": 0,
            "bevel_555555_px": 0,
            "interior_212121_px": 0,
        }
    return {
        "logical_x": round(min_x / s, 2),
        "logical_w": round((max_x - min_x + 1) / s, 2),
        "logical_h": round((max_y - min_y + 1) / s, 2),
        "top_margin": round(min_y / s, 2),
        "bottom_margin": round((h - (max_y + 1)) / s, 2),
        "non_bg_px": non_bg_px,
        "outer_000000_px": outer_000000_px,
        "bevel_555555_px": bevel_555555_px,
        "interior_212121_px": interior_212121_px,
    }


def verify_native_toast_oracle():
    """Render REAL unmodified Mojang `vanilla/ui/toast_screen.json` using `docs/native_toast_truth.json` C++ vars.

    ZERO fake probe overrides! Compares Mojang vanilla textless render vs PyreactMC textless render
    using foreground-union pixel Diff (`fg_iou >= 0.90`, `fg_mae <= 4.0`), Snackbar `2x10px` right shadow
    & `0.45` shadow alpha (`(27,28,28)` vs solid `(0,0,0)`), and Popup `greyBorder` (`#555555`/`#212121`/`#000000`)
    + exact desktop `580x32` @ `top=0` geometry!
    """
    import shutil
    import tempfile

    truth = _load_json(_NATIVE_TOAST_TRUTH_PATH)
    sb_truth = truth["snackbar"]
    pp_truth = truth["popup"]

    bg_rgb = (49, 50, 51)
    bg_rgba = [49, 50, 51, 255]
    sb_roi = [380, 620, 500, 100]
    pop_roi = [30, 0, 1200, 100]

    sb_sample_title = u"\u5df2\u590d\u5236\u5230\u526a\u8d34\u677f"  # 已复制到剪贴板
    pp_sample_title = u"\u6210\u5c31\u89e3\u9501"                    # 成就解锁
    pp_sample_subtitle = u"\u83b7\u53d6\u6728\u5934"                 # 获取木头

    sh_alpha_expected = float(sb_truth["popup_background_alpha"])
    expected_shadow_rgb = (
        int(round(bg_rgb[0] * (1.0 - sh_alpha_expected))),
        int(round(bg_rgb[1] * (1.0 - sh_alpha_expected))),
        int(round(bg_rgb[2] * (1.0 - sh_alpha_expected))),
    )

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
                children=OreSnackbar(message=sb_sample_title, visible=True, durationMs=0),
            )

        _mount(hl, _SbOnly(), settle_frames=4)
        f_pyr_sb = _render_no_text_rgba(hl, bg_rgba=bg_rgba)

        @pr.Component
        def _ToastOnly():
            return pr.Panel(
                style=pr.Style(width="100%", height="100%"),
                children=OreToast(title=pp_sample_title, message=pp_sample_subtitle, visible=True, durationMs=0),
            )

        _mount(hl, _ToastOnly(), settle_frames=4)
        f_pyr_pop = _render_no_text_rgba(hl, bg_rgba=bg_rgba)

    # Render REAL Mojang `vanilla/ui/toast_screen.json#snackbar` & `#popup` verbatim via Rust HeadlessSession
    tmp_pack = tempfile.mkdtemp(prefix="mcui_toast_oracle_")
    try:
        ui_dir = os.path.join(tmp_pack, "ui")
        os.makedirs(ui_dir)
        with io.open(os.path.join(ui_dir, "_ui_defs.json"), "w", encoding="utf-8") as f:
            f.write(unicode(json.dumps({"ui_defs": ["ui/toast_probe.json"]})))
        # ZERO fake overrides — pure unmodified `toast_screen.snackbar` & `toast_screen.popup`!
        probe_ui = {
            "namespace": "toast_probe",
            "snackbar_scr": {
                "type": "screen",
                "controls": [{"sb@toast_screen.snackbar": {}}],
            },
            "popup_scr": {
                "type": "screen",
                "controls": [{"pp@toast_screen.popup": {}}],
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
            # 1. Snackbar: inject exact Bedrock 1.26.71 C++ vars & tick to exact resting hold frame
            vs.bridge.call("set_global_bindings", bindings={
                "#toast_title": sb_sample_title,
                "#toast_font_type": "smooth",
            })
            sb_in_sec = float(sb_truth["transition_in_sec"])
            vs.bridge.call("create_screen", screen_id="sb", screen_def="toast_probe.snackbar_scr", is_hud=False, push=True, env_vars={
                "$popup_distance_from": sb_truth["offset_enter_from"],
                "$popup_distance_to": sb_truth["offset_rest"],
                "$transition_time": sb_in_sec,
                "$popup_alpha_from": 0.0,
                "$popup_alpha_to": float(sb_truth["popup_alpha"]),
                "$popup_background_alpha_from": 0.0,
                "$popup_background_alpha_to": sh_alpha_expected,
            })
            for _ in range(int(round(sb_in_sec * 60.0))):
                vs.bridge.call("tick", dt=1.0 / 60.0)
            f_van_sb = _render_vanilla_no_text_rgba(vs, "sb", bg_rgba)
            vs.bridge.call("pop_screen", screen_id="sb")

            # 2. Popup: inject exact Bedrock 1.26.71 C++ vars & tick to exact desktop resting hold frame
            vs.bridge.call("set_global_bindings", bindings={
                "#toast_title": pp_sample_title,
                "#toast_subtitle": pp_sample_subtitle,
                "#toast_subtitle_visible": True,
                "#text_padding_visible": False,
                "#button_visible": False,
                "#is_achievement": False,
                "#toast_font_type": "smooth",
            })
            pp_in_sec = float(pp_truth["transition_in_sec"])
            vs.bridge.call("create_screen", screen_id="pp", screen_def="toast_probe.popup_scr", is_hud=False, push=True, env_vars={
                "$popup_size": pp_truth["popup_size"],
                "$popup_distance_from": pp_truth["offset_enter_from"],
                "$popup_distance_to": pp_truth["offset_rest_desktop"],
                "$transition_time": pp_in_sec,
                "$toast_offset": [0, 0],
            })
            for _ in range(int(round(pp_in_sec * 60.0))):
                vs.bridge.call("tick", dt=1.0 / 60.0)
            f_van_pop = _render_vanilla_no_text_rgba(vs, "pp", bg_rgba)
            vs.bridge.call("pop_screen", screen_id="pp")
    finally:
        shutil.rmtree(tmp_pack, ignore_errors=True)

    # Exact pixel & foreground-union comparison for Snackbar
    van_sb_m = _measure_snackbar_pixels(f_van_sb, sb_roi, bg_rgb=bg_rgb, expected_shadow_rgb=expected_shadow_rgb, gui_scale=2.0)
    pyr_sb_m = _measure_snackbar_pixels(f_pyr_sb, sb_roi, bg_rgb=bg_rgb, expected_shadow_rgb=expected_shadow_rgb, gui_scale=2.0)
    _, _, van_sb_crop = crop_rgba(f_van_sb["rgba"], int(f_van_sb["width"]), int(f_van_sb["height"]), *sb_roi)
    _, _, pyr_sb_crop = crop_rgba(f_pyr_sb["rgba"], int(f_pyr_sb["width"]), int(f_pyr_sb["height"]), *sb_roi)
    sb_fg_iou, sb_fg_mae, sb_u_px, sb_i_px, sb_r_px, sb_p_px = _compare_fg_union_stats(
        pyr_sb_crop, van_sb_crop, bg_rgb=bg_rgb, bg_thr=2
    )
    sb_h_diff = abs(pyr_sb_m["logical_h"] - van_sb_m["logical_h"])
    sb_w_diff = abs(pyr_sb_m["logical_w"] - van_sb_m["logical_w"])
    sb_bot_diff = abs(pyr_sb_m["bottom_margin"] - van_sb_m["bottom_margin"])
    exact_right_shadow_present = bool(
        van_sb_m["right_shadow_exact_px"] >= 60
        and pyr_sb_m["right_shadow_exact_px"] >= 60
        and abs(pyr_sb_m["right_shadow_exact_px"] - van_sb_m["right_shadow_exact_px"]) <= 16
    )
    sb_shadow_rgb_ok = bool(pyr_sb_m["shadow_rgb_err"] <= 4.0)
    sb_ok = bool(
        sb_fg_iou >= 0.90
        and sb_fg_mae <= 4.0
        and exact_right_shadow_present
        and sb_shadow_rgb_ok
        and sb_h_diff <= 1.0
        and sb_bot_diff <= 1.0
        and sb_w_diff <= 2.0
    )

    # Exact pixel & foreground-union comparison for Toast Popup
    van_pop_m = _measure_toast_popup_pixels(f_van_pop, pop_roi, bg_rgb=bg_rgb, gui_scale=2.0)
    pyr_pop_m = _measure_toast_popup_pixels(f_pyr_pop, pop_roi, bg_rgb=bg_rgb, gui_scale=2.0)
    _, _, van_pop_crop = crop_rgba(f_van_pop["rgba"], int(f_van_pop["width"]), int(f_van_pop["height"]), *pop_roi)
    _, _, pyr_pop_crop = crop_rgba(f_pyr_pop["rgba"], int(f_pyr_pop["width"]), int(f_pyr_pop["height"]), *pop_roi)
    pop_fg_iou, pop_fg_mae, pop_u_px, pop_i_px, pop_r_px, pop_p_px = _compare_fg_union_stats(
        pyr_pop_crop, van_pop_crop, bg_rgb=bg_rgb, bg_thr=2
    )
    pop_top_diff = abs(pyr_pop_m["top_margin"] - van_pop_m["top_margin"])
    pop_w_diff = abs(pyr_pop_m["logical_w"] - van_pop_m["logical_w"])
    pop_h_diff = abs(pyr_pop_m["logical_h"] - van_pop_m["logical_h"])
    grey_border_bevel_ok = bool(
        van_pop_m["bevel_555555_px"] > 2000
        and pyr_pop_m["bevel_555555_px"] >= int(0.70 * van_pop_m["bevel_555555_px"])
    )
    grey_border_interior_ok = bool(
        van_pop_m["interior_212121_px"] > 20000
        and pyr_pop_m["interior_212121_px"] >= int(0.70 * van_pop_m["interior_212121_px"])
    )
    grey_border_outer_ok = bool(
        van_pop_m["outer_000000_px"] > 1000
        and pyr_pop_m["outer_000000_px"] >= int(0.50 * van_pop_m["outer_000000_px"])
    )
    pop_ok = bool(
        pop_fg_iou >= 0.90
        and pop_fg_mae <= 4.0
        and pyr_pop_m["top_margin"] <= 1.0
        and pop_top_diff <= 1.0
        and pop_w_diff <= 2.0
        and pop_h_diff <= 1.0
        and grey_border_bevel_ok
        and grey_border_interior_ok
        and grey_border_outer_ok
    )

    return {
        "passed": bool(sb_ok and pop_ok),
        "source_truth": "docs/native_toast_truth.json",
        "snackbar": {
            "passed": sb_ok,
            "sample_title": sb_sample_title,
            "vanilla": van_sb_m,
            "pyreact": pyr_sb_m,
            "fg_iou": sb_fg_iou,
            "fg_mae": sb_fg_mae,
            "fg_union_px": sb_u_px,
            "fg_inter_px": sb_i_px,
            "fg_ref_px": sb_r_px,
            "fg_pyr_px": sb_p_px,
            "exact_right_shadow_present": exact_right_shadow_present,
            "expected_shadow_rgb": list(expected_shadow_rgb),
            "shadow_rgb_err": pyr_sb_m["shadow_rgb_err"],
            "shadow_rgb_ok": sb_shadow_rgb_ok,
            "width_diff_logical": round(sb_w_diff, 2),
            "height_diff_logical": round(sb_h_diff, 2),
            "bottom_margin_diff_logical": round(sb_bot_diff, 2),
        },
        "toast_popup": {
            "passed": pop_ok,
            "sample_title": pp_sample_title,
            "sample_subtitle": pp_sample_subtitle,
            "vanilla": van_pop_m,
            "pyreact": pyr_pop_m,
            "fg_iou": pop_fg_iou,
            "fg_mae": pop_fg_mae,
            "fg_union_px": pop_u_px,
            "fg_inter_px": pop_i_px,
            "fg_ref_px": pop_r_px,
            "fg_pyr_px": pop_p_px,
            "top_margin_diff_logical": round(pop_top_diff, 2),
            "width_diff_logical": round(pop_w_diff, 2),
            "height_diff_logical": round(pop_h_diff, 2),
            "grey_border_bevel_ok": grey_border_bevel_ok,
            "grey_border_interior_ok": grey_border_interior_ok,
            "grey_border_outer_ok": grey_border_outer_ok,
        },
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
            "min_fg_iou": float(res.get("min_fg_iou", 1.0)),
            "max_fg_mae": float(res.get("max_fg_mae", 0.0)),
            "mean_fg_mae": float(res.get("mean_fg_mae", 0.0)),
            "bound_max_mae": float(res["bound_max_mae"]),
            "bound_min_fg_iou": res.get("bound_min_fg_iou"),
            "bound_max_fg_mae": res.get("bound_max_fg_mae"),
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
            # --- 1. OreSwitch_250ms (ON & OFF) — strict 3-part trajectory (physical delta) + ROI audit! ---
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
                sw_lt = 0
                end_x = 0.0 if click_twice else 14.0
                for fi in range(18):
                    if fi == 13:  # snapshot mid-animation layout_tree strictly before rerender_on_end
                        sw_lt = lt_cnt[0]
                    th = hl.find_nodes(
                        lambda n: (n.get("path") or "").startswith(sw_prefix)
                        and "sw_anim_thumb__" in (n.get("path") or "")
                        and _is_effectively_visible(n)
                    )
                    thumb_xs.append(round(float((th[0].get("pos") or [end_x, 0.0])[0]), 2) if th else end_x)
                    py_frames_ms[round(fi * 1000.0 / 60.0, 1)] = _render_no_text_rgba(hl)
                    hl.step_frames(1)
                sw_eval = _eval_strict_trajectory(
                    thumb_xs, ref_anim_xs, max_shift=2,
                    eps_endpoint_px=1.0, eps_shape_linf=0.04, eps_dur_frames=2,
                    allow_abs_offset=True, strip_leading=False,
                )
                kf_cmp = _compare_roi_keyframes_against_ref(ref, py_frames_ms, max_mae=16.0)
                _rec_roi_audit(tid, kf_cmp)
                ok = (len(set(thumb_xs)) >= 3 and sw_eval["passed"] and sw_lt == 0 and kf_cmp["passed"])
                _rec(tid, "OreSwitch_250ms", ok, {
                    "abs_linf_px": sw_eval["abs_linf"],
                    "shape_linf": sw_eval["shape_linf"],
                    "span_err_px": sw_eval["span_err"],
                    "dur_pyr": sw_eval["dur_pyr_frames"],
                    "dur_ref": sw_eval["dur_ref_frames"],
                    "unique_x": sorted(set(thumb_xs)),
                    "roi_png_mae": kf_cmp["max_mae"],
                    "roi_fg_iou": kf_cmp["min_fg_iou"],
                    "roi_fg_mae": kf_cmp["max_fg_mae"],
                    "roi_png_checked": kf_cmp["checked"],
                    "layout_tree_calls": sw_lt,
                })

            # --- 2. OreSlider_PC_TrackClick_0msHold (Strict 3-part trajectory + ROI pixel audit!) ---
            ref_sl0 = _load_traj("OreSlider_PC_TrackClick_0msHold")
            ref_curve0 = [float(v) for v in ref_sl0["secondary_metrics"]["anim_curve_samples_pct"]]
            ref_curve0_settled = ref_curve0 + [ref_curve0[-1], ref_curve0[-1]]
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
            sl0_eval = _eval_strict_trajectory(
                pyr0 + post0[:2], ref_curve0_settled, max_shift=1,
                eps_endpoint_px=1.5, eps_shape_linf=0.04, eps_dur_frames=2,
                allow_abs_offset=False,
            )
            kf0_cmp = _compare_roi_keyframes_against_ref(ref_sl0, sl0_frames_ms, max_mae=6.0)
            _rec_roi_audit("OreSlider_PC_TrackClick_0msHold", kf0_cmp)
            no_tele0 = abs(v_down - v_pre) <= 2.0
            no_rew0 = (pyr0[1] <= pyr0[0] + 0.5)
            overshoot0 = min(pyr0) < pyr0[-1] - 0.5
            post_drift0 = max(post0) - min(post0)
            ok0 = (
                no_tele0 and no_rew0 and overshoot0
                and sl0_eval["passed"]
                and sl0_eval["max_dy_pyr"] <= sl0_eval["max_dy_ref"] + 4.0
                and post_drift0 <= 0.5 and sl0_lt == 0 and kf0_cmp["passed"]
            )
            _rec("OreSlider_PC_TrackClick_0msHold", "OreSlider_PC_TrackClick", ok0, {
                "linf_pct": sl0_eval["abs_linf"], "shape_linf": sl0_eval["shape_linf"],
                "dur_pyr": sl0_eval["dur_pyr_frames"], "dur_ref": sl0_eval["dur_ref_frames"],
                "max_dy_pyr": sl0_eval["max_dy_pyr"], "max_dy_ref": sl0_eval["max_dy_ref"],
                "shift": sl0_eval["best_shift"], "no_teleport": no_tele0, "no_rewind": no_rew0,
                "overshoot": overshoot0, "post_drift": round(post_drift0, 3),
                "roi_png_mae": kf0_cmp["max_mae"], "roi_fg_iou": kf0_cmp["min_fg_iou"],
                "roi_fg_mae": kf0_cmp["max_fg_mae"], "roi_png_checked": kf0_cmp["checked"],
                "layout_tree_calls": sl0_lt,
            })

            # --- 3. OreSlider_PC_TrackClick_150msHold (Official Cme: stationary during hold, 300ms spring on mouseup!) ---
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
            hold150 = [v_d150]
            for _ in range(9):  # 150ms hold: official Cme remains stationary at 100%
                hl.step_frames(1)
                hold150.append(_slider_vis_pct(hl, sl_path))
            v_before_up = hold150[-1]
            hl.session.mouse_up(tx24, ty24, button=0)
            hl.session.move_mouse(630.0, 2.0)
            hl.step_frames(1)  # flush React onChange label commit
            lt_cnt[0] = 0
            pyr150 = [v_before_up, _slider_vis_pct(hl, sl_path)]
            sl150_frames_ms[round(1000.0 / 60.0, 1)] = _render_no_text_rgba(hl)
            for fi in range(len(ref_curve0) - 2):
                hl.step_frames(1)
                pyr150.append(_slider_vis_pct(hl, sl_path))
                sl150_frames_ms[round((fi + 2) * 1000.0 / 60.0, 1)] = _render_no_text_rgba(hl)
            v_after_up = pyr150[1]
            sl150_lt = lt_cnt[0]
            for _ in range(4):
                hl.step_frames(1)
            sl150_frames_ms[300.0] = _render_no_text_rgba(hl)
            sl150_eval = _eval_strict_trajectory(
                pyr150 + [pyr150[-1], pyr150[-1]], ref_curve0_settled, max_shift=1,
                eps_endpoint_px=1.5, eps_shape_linf=0.04, eps_dur_frames=2,
                allow_abs_offset=False,
            )
            kf150_cmp = _compare_roi_keyframes_against_ref(ref_sl150, sl150_frames_ms, max_mae=6.0)
            _rec_roi_audit("OreSlider_PC_TrackClick_150msHold", kf150_cmp)
            no_rew150 = (abs(v_before_up - v_d150) <= 1.5 and v_after_up <= v_before_up + 1.5)
            ok150 = (no_rew150 and sl150_eval["passed"] and sl150_lt == 0 and kf150_cmp["passed"])
            _rec("OreSlider_PC_TrackClick_150msHold", "OreSlider_PC_TrackClick", ok150, {
                "linf_pct": sl150_eval["abs_linf"], "shape_linf": sl150_eval["shape_linf"],
                "dur_pyr": sl150_eval["dur_pyr_frames"], "dur_ref": sl150_eval["dur_ref_frames"],
                "v_before_up": v_before_up, "v_after_up": v_after_up,
                "no_rewind": no_rew150, "end_pct": pyr150[-1],
                "roi_png_mae": kf150_cmp["max_mae"], "roi_fg_iou": kf150_cmp["min_fg_iou"],
                "roi_fg_mae": kf150_cmp["max_fg_mae"], "roi_png_checked": kf150_cmp["checked"],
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

            # --- 7. OreDrawer_275ms_open & close (Strict 3-part trajectory — ZERO scale_norm + ROI audit!) ---
            ref_do = _load_traj("OreDrawer_275ms_open")
            ref_dc = _load_traj("OreDrawer_275ms_close")
            ref_do_full = [float(y) for p, y in zip(ref_do["phases"], ref_do["y_ref"]) if p in ("pointer_down", "anim", "post_settle")]
            ref_dc_full = [float(y) for p, y in zip(ref_dc["phases"], ref_dc["y_ref"]) if p in ("pointer_down", "anim", "post_settle")]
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
            do_lt = 0
            for fi in range(22):  # full 60Hz sampling through post_settle (>275ms)
                if fi == 15:  # snapshot pure mid-animation layout_tree before rerender_on_end
                    do_lt = lt_cnt[0]
                dboxes = hl.find_nodes(lambda n: "drawer_box_anim__" in (n.get("path") or ""))
                if dboxes:
                    dr_open.append(round(_node_rect_logical(dboxes[0])[0], 2))
                if fi < 20:
                    do_frames_ms[round(fi * 1000.0 / 60.0, 1)] = _render_no_text_rgba(hl)
                hl.step_frames(1)
            do_eval = _eval_strict_trajectory(
                dr_open, ref_do_full, max_shift=2,
                eps_endpoint_px=1.0, eps_shape_linf=0.04, eps_dur_frames=2,
                allow_abs_offset=False,
            )
            kf_do_cmp = _compare_roi_keyframes_against_ref(ref_do, do_frames_ms, max_mae=14.0)
            _rec_roi_audit("OreDrawer_275ms_open", kf_do_cmp)
            ok_do = (len(set(dr_open)) >= 6 and do_eval["passed"] and do_lt == 0 and kf_do_cmp["passed"])
            _rec("OreDrawer_275ms_open", "OreDrawer_275ms_open", ok_do, {
                "shape_linf": do_eval["shape_linf"], "easing_linf_u": do_eval["easing_linf_u"],
                "start_x": do_eval["pyr_start"], "end_x": do_eval["pyr_end"],
                "start_err": do_eval["start_err"], "end_err": do_eval["end_err"],
                "dur_pyr": do_eval["dur_pyr_frames"], "dur_ref": do_eval["dur_ref_frames"],
                "roi_png_mae": kf_do_cmp["max_mae"], "roi_fg_iou": kf_do_cmp["min_fg_iou"],
                "roi_fg_mae": kf_do_cmp["max_fg_mae"], "roi_png_checked": kf_do_cmp["checked"],
                "layout_tree_calls": do_lt,
            })

            # Close via scrim click at left side (220, 360 phys) after inner drawer ScrollView fade settles
            hl.step_frames(18)
            hl.click_phys(220.0, 360.0, settle_frames=1)
            hl.session.move_mouse(630.0, 2.0)
            lt_cnt[0] = 0
            dr_close = []
            dc_frames_ms = {}
            dc_lt = 0
            for fi in range(22):  # full 60Hz sampling through post_settle (>275ms)
                if fi == 15:  # snapshot pure mid-animation layout_tree before rerender_on_end
                    dc_lt = lt_cnt[0]
                dboxes = hl.find_nodes(lambda n: "drawer_box_anim__" in (n.get("path") or ""))
                if dboxes:
                    dr_close.append(round(_node_rect_logical(dboxes[0])[0], 2))
                if fi < 20:
                    dc_frames_ms[round(fi * 1000.0 / 60.0, 1)] = _render_no_text_rgba(hl)
                hl.step_frames(1)
            dc_eval = _eval_strict_trajectory(
                dr_close, ref_dc_full, max_shift=2,
                eps_endpoint_px=1.0, eps_shape_linf=0.04, eps_dur_frames=2,
                allow_abs_offset=False,
            )
            kf_dc_cmp = _compare_roi_keyframes_against_ref(ref_dc, dc_frames_ms, max_mae=14.0)
            _rec_roi_audit("OreDrawer_275ms_close", kf_dc_cmp)
            ok_dc = (len(set(dr_close)) >= 6 and dc_eval["passed"] and dc_lt == 0 and kf_dc_cmp["passed"])
            _rec("OreDrawer_275ms_close", "OreDrawer_275ms_close", ok_dc, {
                "shape_linf": dc_eval["shape_linf"], "easing_linf_u": dc_eval["easing_linf_u"],
                "start_x": dc_eval["pyr_start"], "end_x": dc_eval["pyr_end"],
                "start_err": dc_eval["start_err"], "end_err": dc_eval["end_err"],
                "dur_pyr": dc_eval["dur_pyr_frames"], "dur_ref": dc_eval["dur_ref_frames"],
                "roi_png_mae": kf_dc_cmp["max_mae"], "roi_fg_iou": kf_dc_cmp["min_fg_iou"],
                "roi_fg_mae": kf_dc_cmp["max_fg_mae"], "roi_png_checked": kf_dc_cmp["checked"],
                "layout_tree_calls": dc_lt,
            })

            # --- 8. ResourcePackRow_225ms_expand & 100ms_collapse (Strict 3-part trajectory — ZERO scale_norm!) ---
            ref_pe = _load_traj("ResourcePackRow_225ms_expand")
            ref_pc = _load_traj("ResourcePackRow_100ms_collapse")
            ref_pe_full = [float(y) for p, y in zip(ref_pe["phases"], ref_pe["y_ref"]) if p in ("pointer_down", "anim", "post_settle")]
            ref_pc_full = [float(y) for p, y in zip(ref_pc["phases"], ref_pc["y_ref"]) if p in ("pointer_down", "anim", "post_settle")]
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
                pe_hs.append(round(_node_rect_logical(clips[0])[3], 2) if clips else 0.0)
                pe_frames_ms[round(fi * 1000.0 / 60.0, 1)] = _render_no_text_rgba(hl)
                hl.step_frames(1)
            pe_overshoot = (max(pe_hs) > pe_hs[-1] + 0.3) if pe_hs else False
            pe_curve = ([0.0] + pe_hs) if (pe_hs and pe_hs[0] > 2.0) else pe_hs
            pe_eval = _eval_strict_trajectory(
                pe_curve, ref_pe_full, max_shift=2,
                eps_endpoint_px=1.0, eps_shape_linf=0.04, eps_dur_frames=2,
                allow_abs_offset=False,
            )
            kf_pe_cmp = _compare_roi_keyframes_against_ref(ref_pe, pe_frames_ms, max_mae=10.0)
            _rec_roi_audit("ResourcePackRow_225ms_expand", kf_pe_cmp)
            ok_pe = (len(set(pe_hs)) >= 5 and pe_overshoot and pe_eval["passed"] and kf_pe_cmp["passed"])
            _rec("ResourcePackRow_225ms_expand", "ResourcePackRow_225ms_expand", ok_pe, {
                "shape_linf": pe_eval["shape_linf"], "easing_linf_u": pe_eval["easing_linf_u"],
                "start_h": pe_eval["pyr_start"], "peak_h": max(pe_hs), "end_h": pe_eval["pyr_end"],
                "peak_err": pe_eval["peak_err"], "dur_pyr": pe_eval["dur_pyr_frames"], "dur_ref": pe_eval["dur_ref_frames"],
                "overshoot": pe_overshoot, "roi_png_mae": kf_pe_cmp["max_mae"],
                "roi_fg_iou": kf_pe_cmp["min_fg_iou"], "roi_fg_mae": kf_pe_cmp["max_fg_mae"],
                "roi_png_checked": kf_pe_cmp["checked"],
            })

            hl.step_frames(6)
            hl.click_phys(hx, hy, settle_frames=1)
            hl.session.move_mouse(630.0, 2.0)
            pc_hs = []
            pc_frames_ms = {}
            for fi in range(10):
                clips = hl.find_nodes(lambda n: "pack_details_anim__" in (n.get("path") or "") and _is_effectively_visible(n))
                pc_hs.append(round(_node_rect_logical(clips[0])[3], 2) if clips else 0.0)
                pc_frames_ms[round(fi * 1000.0 / 60.0, 1)] = _render_no_text_rgba(hl)
                hl.step_frames(1)
            pc_eval = _eval_strict_trajectory(
                pc_hs, ref_pc_full, max_shift=2,
                eps_endpoint_px=1.0, eps_shape_linf=0.04, eps_dur_frames=2,
                allow_abs_offset=False,
            )
            kf_pc_cmp = _compare_roi_keyframes_against_ref(ref_pc, pc_frames_ms, max_mae=12.0)
            _rec_roi_audit("ResourcePackRow_100ms_collapse", kf_pc_cmp)
            ok_pc = (len(set(pc_hs)) >= 3 and pc_hs[-1] <= 0.5 and pc_eval["passed"] and kf_pc_cmp["passed"])
            _rec("ResourcePackRow_100ms_collapse", "ResourcePackRow_100ms_collapse", ok_pc, {
                "shape_linf": pc_eval["shape_linf"], "easing_linf_u": pc_eval["easing_linf_u"],
                "start_h": pc_eval["pyr_start"], "end_h": pc_eval["pyr_end"],
                "dur_pyr": pc_eval["dur_pyr_frames"], "dur_ref": pc_eval["dur_ref_frames"],
                "distinct_h": len(set(pc_hs)), "roi_png_mae": kf_pc_cmp["max_mae"],
                "roi_fg_iou": kf_pc_cmp["min_fg_iou"], "roi_fg_mae": kf_pc_cmp["max_fg_mae"],
                "roi_png_checked": kf_pc_cmp["checked"], "curve": pc_hs[:8],
            })

            # --- 9. ScrollView_FirstVisit_500ms_FadeIn (Strict 3-part trajectory + ROI audit + 2nd visit no-replay!) ---
            ref_fv = _load_traj("ScrollView_FirstVisit_500ms_FadeIn")
            ref_fv_full = [float(y) for p, y in zip(ref_fv["phases"], ref_fv["y_ref"]) if p in ("pointer_down", "anim", "post_settle")]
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
                    eff_alphas.append(round(1.0 - (_ctrl_alpha(hl, veil_path) or 0.0), 4))
                if (fi % 2) == 0:
                    fv_frames_ms[round(fi * 1000.0 / 60.0, 1)] = _render_no_text_rgba(hl)
                hl.step_frames(1)
            fv_lt = lt_cnt[0]
            fv_eval = _eval_strict_trajectory(
                eff_alphas, ref_fv_full, max_shift=2,
                eps_endpoint_px=0.05, eps_shape_linf=0.04, eps_dur_frames=2,
                allow_abs_offset=False,
            )
            kf_fv_cmp = _compare_roi_keyframes_against_ref(ref_fv, fv_frames_ms, max_mae=35.0)
            _rec_roi_audit("ScrollView_FirstVisit_500ms_FadeIn", kf_fv_cmp)
            hl.click_phys(axy[0], axy[1], settle_frames=5)
            hl.click_phys(vxy[0], vxy[1], settle_frames=1)
            a_2nd = round(1.0 - (_ctrl_alpha(hl, veil_path) or 0.0), 4)
            ok_fv = (fv_eval["passed"] and a_2nd >= 0.99 and fv_lt == 0 and kf_fv_cmp["passed"])
            _rec("ScrollView_FirstVisit_500ms_FadeIn", "ScrollView_FirstVisit_500ms_FadeIn", ok_fv, {
                "linf_alpha": fv_eval["abs_linf"], "shape_linf": fv_eval["shape_linf"],
                "dur_pyr": fv_eval["dur_pyr_frames"], "dur_ref": fv_eval["dur_ref_frames"],
                "visit1_start": eff_alphas[0], "visit1_end": eff_alphas[-1],
                "visit2_alpha": a_2nd,
                "roi_png_mae": kf_fv_cmp["max_mae"], "roi_fg_iou": kf_fv_cmp["min_fg_iou"],
                "roi_fg_mae": kf_fv_cmp["max_fg_mae"], "roi_png_checked": kf_fv_cmp["checked"],
                "layout_tree_calls": fv_lt,
            })

            # --- 9b. Generalized M1 Gate: OrePageCache Eviction Invariance across ALL Checkpoint A Templates ---
            m1_page_cache_res = _verify_all_page_cache_evictions(hl, lt_cnt, _rec)

            # --- 10. OreHighlightIcon_500ms_steps8 + OreHighlightIcon_Deselect_ZeroGlint! ---
            ref_gl = _load_traj("OreHighlightIcon_500ms_steps8")
            ref_gl_full = [float(y) for p, y in zip(ref_gl["phases"], ref_gl["y_ref"]) if p in ("pointer_down", "anim", "post_settle")]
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
                for fi in range(34):
                    gs = hl.find_nodes(lambda n: "icon-highlight-spritesheet" in str(n.get("texture") or "") and _is_effectively_visible(n))
                    if len(gs) > max_simultaneous_glints:
                        max_simultaneous_glints = len(gs)
                    for gn in gs:
                        if _node_rect_logical(gn)[1] < acc_lbl["y"] + 16.0:
                            acc_glint_leaks += 1
                    if gs:
                        glint_pcts.append(round(100.0 * last_glint_u[0] / 192.0, 2))
                    else:
                        glint_pcts.append(100.0)
                    if fi < 30:
                        vid_hashes.add(_crop_hash(hl, vid_icon_roi))
                        if _crop_hash(hl, acc_icon_roi) != acc_hash_t1:
                            acc_roi_changes += 1
                    if (fi % 2) == 0:
                        gl_frames_ms[round(fi * 1000.0 / 60.0, 1)] = _render_no_text_rgba(hl)
                    hl.step_frames(1)
                gl_lt = lt_cnt[0]
            finally:
                hl.session.bridge.set_sprite_uv = orig_set_uv
            # Discrete `steps(8)` has 12.5% per step boundary (62.5ms = 3.75 frames quantization)
            gl_eval = _eval_strict_trajectory(
                glint_pcts, ref_gl_full, max_shift=2,
                eps_endpoint_px=1.0, eps_shape_linf=0.13, eps_dur_frames=2,
                allow_abs_offset=False, strip_leading=False,
            )
            kf_gl_cmp = _compare_roi_keyframes_against_ref(ref_gl, gl_frames_ms, max_mae=2.0)
            _rec_roi_audit("OreHighlightIcon_500ms_steps8", kf_gl_cmp)
            ok_gl = (len(set(glint_pcts)) >= 5 and len(vid_hashes) >= 5 and gl_eval["passed"] and gl_lt == 0 and kf_gl_cmp["passed"])
            _rec("OreHighlightIcon_500ms_steps8", "OreHighlightIcon_500ms_steps8", ok_gl, {
                "linf_pct": gl_eval["abs_linf"], "shape_linf": gl_eval["shape_linf"],
                "dur_pyr": gl_eval["dur_pyr_frames"], "dur_ref": gl_eval["dur_ref_frames"],
                "distinct_steps": len(set(glint_pcts)),
                "distinct_vid_crops": len(vid_hashes),
                "roi_png_mae": kf_gl_cmp["max_mae"], "roi_fg_iou": kf_gl_cmp["min_fg_iou"],
                "roi_fg_mae": kf_gl_cmp["max_fg_mae"], "roi_png_checked": kf_gl_cmp["checked"],
                "layout_tree_calls": gl_lt,
            })
            ok_desel = (max_simultaneous_glints <= 1 and acc_glint_leaks == 0 and acc_roi_changes == 0)
            _rec("OreHighlightIcon_Deselect_ZeroGlint", "OreHighlightIcon_500ms_steps8", ok_desel, {
                "max_simultaneous_glints": max_simultaneous_glints,
                "acc_glint_leaks": acc_glint_leaks,
                "acc_roi_mid_changes": acc_roi_changes,
            })

            # --- 11. OreSubpageSlide_400ms_Gamma (Strict 3-part trajectory Forward & Back — ZERO scale_norm!) ---
            ref_gm = _load_traj("OreSubpageSlide_400ms_Gamma")
            ref_gm_full = [float(y) for p, y in zip(ref_gm["phases"], ref_gm["y_ref"]) if p in ("pointer_down", "anim", "post_settle")]
            ref_gmb_full = [round(630.0 - float(y), 3) for y in ref_gm_full]
            hl.push_element(SettingsTemplate(initialCategory="video", inGame=False), settle_frames=38)
            cal = _find_text(hl, "校准", min_x=200.0)[0]
            hl.click_phys(*hl.logical_to_phys(cal["x"] + cal["w"] * 0.5, cal["y"] + cal["h"] * 0.5), settle_frames=1)
            hl.session.move_mouse(630.0, 2.0)
            lt_cnt[0] = 0
            gm_xs = []
            gm_frames_ms = {}
            gm_lt = 0
            for fi in range(28):  # full 60Hz sampling through post_settle (>400ms)
                if fi == 22:  # snapshot mid-animation layout_tree strictly before rerender_on_end
                    gm_lt = lt_cnt[0]
                gms = hl.find_nodes(lambda n: "gamma_slide_wrap__" in (n.get("path") or ""))
                if gms:
                    gm_xs.append(round(_node_rect_logical(gms[0])[0], 2))
                if (fi % 2) == 0:
                    gm_frames_ms[round(fi * 1000.0 / 60.0, 1)] = _render_no_text_rgba(hl)
                hl.step_frames(1)
            gm_eval = _eval_strict_trajectory(
                gm_xs, ref_gm_full, max_shift=2,
                eps_endpoint_px=1.0, eps_shape_linf=0.04, eps_dur_frames=2,
                allow_abs_offset=False,
            )
            kf_gm_cmp = _compare_roi_keyframes_against_ref(ref_gm, gm_frames_ms, max_mae=28.0)
            _rec_roi_audit("OreSubpageSlide_400ms_Gamma", kf_gm_cmp)
            ok_gm = (len(set(gm_xs)) >= 8 and gm_eval["passed"] and gm_lt == 0 and kf_gm_cmp["passed"])
            _rec("OreSubpageSlide_400ms_Gamma", "OreSubpageSlide_400ms_Gamma", ok_gm, {
                "shape_linf": gm_eval["shape_linf"], "easing_linf_u": gm_eval["easing_linf_u"],
                "start_x": gm_eval["pyr_start"], "end_x": gm_eval["pyr_end"],
                "start_err": gm_eval["start_err"], "end_err": gm_eval["end_err"],
                "dur_pyr": gm_eval["dur_pyr_frames"], "dur_ref": gm_eval["dur_ref_frames"],
                "roi_png_mae": kf_gm_cmp["max_mae"], "roi_fg_iou": kf_gm_cmp["min_fg_iou"],
                "roi_fg_mae": kf_gm_cmp["max_fg_mae"], "roi_png_checked": kf_gm_cmp["checked"],
                "layout_tree_calls": gm_lt,
            })

            # Paired reverse: Click "确认" on Gamma subpage -> slides out 0 -> +630 with 0 layout_tree!
            confirm_lbls = _find_text(hl, "确认")
            assert confirm_lbls, "Missing 确认 button on Gamma subpage"
            c0 = confirm_lbls[0]
            gm_last_sp = [None]
            orig_sp_gm = hl.session.bridge.set_position

            def _spy_sp_gm(screen_id, path, x, y):
                if "gamma_slide_wrap__" in str(path or ""):
                    gm_last_sp[0] = (float(x), float(y))
                return orig_sp_gm(screen_id, path, x, y)

            hl.session.bridge.set_position = _spy_sp_gm
            try:
                hl.click_phys(*hl.logical_to_phys(c0["x"] + c0["w"] * 0.5, c0["y"] + c0["h"] * 0.5), settle_frames=1)
                hl.session.move_mouse(630.0, 2.0)
                lt_cnt[0] = 0
                gm_back_xs = []
                gmb_frames_ms = {}
                gmb_lt = 0
                gmb_unmount_recorded = False
                for fi in range(31):
                    if fi == 22:
                        gmb_lt = lt_cnt[0]
                    gms = hl.find_nodes(lambda n: "gamma_slide_wrap__" in (n.get("path") or ""))
                    if gms:
                        gm_back_xs.append(round(_node_rect_logical(gms[0])[0], 2))
                    elif (not gmb_unmount_recorded) and gm_last_sp[0] is not None:
                        gm_back_xs.append(round(gm_last_sp[0][0], 2))
                        gmb_unmount_recorded = True
                    if (fi % 2) == 0:
                        gmb_frames_ms[round(fi * 1000.0 / 60.0, 1)] = _render_no_text_rgba(hl)
                    hl.step_frames(1)
            finally:
                hl.session.bridge.set_position = orig_sp_gm
            gm_unmounted = len(hl.find_nodes(lambda n: "gamma_slide_wrap__" in (n.get("path") or "") and _is_effectively_visible(n))) == 0
            gmb_eval = _eval_strict_trajectory(
                gm_back_xs, ref_gmb_full, max_shift=2,
                eps_endpoint_px=1.0, eps_shape_linf=0.04, eps_dur_frames=2,
                allow_abs_offset=False,
            )
            gb_ent = am_by_id.get("OreSubpageSlide_400ms_Gamma_Back")
            kf_gmb_cmp = None
            if gb_ent and gb_ent.get("samples"):
                gb_kfs = [{"phase": "anim", "anim_t_ms": s["t_ms"], "png": s["png"]} for s in gb_ent["samples"]]
                gb_bg_buf = None
                if gb_ent.get("F_ref_pre_png"):
                    gb_pre_p = os.path.join(_OREUI_REPO, gb_ent["F_ref_pre_png"])
                    if os.path.isfile(_to_unicode_path(gb_pre_p)):
                        _, _, gb_bg_buf = decode_png_rgba(_to_unicode_path(gb_pre_p))
                kf_gmb_cmp = _compare_roi_keyframes_against_ref(
                    None, gmb_frames_ms, max_mae=28.0, keyframes_override=gb_kfs,
                    roi_override=[0, 0, 1260, 720], bg_buf=gb_bg_buf,
                )
                _rec_roi_audit("OreSubpageSlide_400ms_Gamma_Back", kf_gmb_cmp)
            ok_gmb = (
                len(set(gm_back_xs)) >= 8
                and gmb_eval["passed"]
                and gm_unmounted
                and gmb_lt == 0
                and (kf_gmb_cmp is None or kf_gmb_cmp["passed"])
            )
            gmb_det = {
                "shape_linf": gmb_eval["shape_linf"], "easing_linf_u": gmb_eval["easing_linf_u"],
                "start_x": gmb_eval["pyr_start"], "end_x": gmb_eval["pyr_end"],
                "start_err": gmb_eval["start_err"], "end_err": gmb_eval["end_err"],
                "dur_pyr": gmb_eval["dur_pyr_frames"], "dur_ref": gmb_eval["dur_ref_frames"],
                "unmounted": gm_unmounted, "layout_tree_calls": gmb_lt,
            }
            if kf_gmb_cmp is not None:
                gmb_det["roi_png_mae"] = kf_gmb_cmp["max_mae"]
                gmb_det["roi_fg_iou"] = kf_gmb_cmp["min_fg_iou"]
                gmb_det["roi_fg_mae"] = kf_gmb_cmp["max_fg_mae"]
                gmb_det["roi_png_checked"] = kf_gmb_cmp["checked"]
            _rec("OreSubpageSlide_400ms_Gamma_Back", "OreSubpageSlide_400ms_Gamma", ok_gmb, gmb_det)

            # --- 12. OreTextField_200ms_shake (Strict 3-part oscillatory trajectory!) ---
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
            for _ in range(16):
                ebs = hl.find_nodes(
                    lambda n: n.get("type") == "button"
                    and (n.get("path") or "").endswith("/ore_input_sensor")
                    and _is_effectively_visible(n)
                )
                if ebs:
                    sh_dxs.append(round(_node_rect_logical(ebs[0])[0] - base_sh_x, 2))
                hl.step_frames(1)
            sh_lt = lt_cnt[0]
            sh_eval = _eval_strict_trajectory(
                sh_dxs, ref_sh_anim, max_shift=2,
                eps_endpoint_px=0.5, eps_shape_linf=0.04, eps_dur_frames=2,
                allow_abs_offset=False,
            )
            ok_sh = (len(set(sh_dxs)) >= 3 and sh_eval["passed"] and sh_lt == 0 and abs(sh_dxs[-1]) <= 0.2)
            _rec("OreTextField_200ms_shake", "OreTextField_200ms_shake", ok_sh, {
                "linf_dx_px": sh_eval["abs_linf"], "shape_linf": sh_eval["shape_linf"],
                "peak_err_px": sh_eval["peak_err"], "dur_pyr": sh_eval["dur_pyr_frames"],
                "dur_ref": sh_eval["dur_ref_frames"], "span_px": round(max(sh_dxs) - min(sh_dxs), 2),
                "layout_tree_calls": sh_lt,
            })

            # --- 13. HardcoreSwitch_800ms_pulse (Strict 3-part Red-channel trajectory!) ---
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
            for fi in range(52):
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
            hl.step_frames(6)
            rem_hc = hl.find_nodes(lambda n: "hc_pulse_" in (n.get("path") or "") and _is_effectively_visible(n))
            hc_eval = _eval_strict_trajectory(
                hc_reds, ref_hc_anim, max_shift=2,
                eps_endpoint_px=5.0, eps_shape_linf=0.04, eps_dur_frames=2,
                allow_abs_offset=False, strip_leading=False,
            )
            ok_hc = (len(set(hc_reds)) >= 3 and hc_eval["passed"] and len(rem_hc) == 0 and hc_mid_lt == 0)
            _rec("HardcoreSwitch_800ms_pulse", "HardcoreSwitch_800ms_pulse", ok_hc, {
                "linf_red_u8": hc_eval["abs_linf"], "shape_linf": hc_eval["shape_linf"],
                "dur_pyr": hc_eval["dur_pyr_frames"], "dur_ref": hc_eval["dur_ref_frames"],
                "unique_reds": sorted(set(hc_reds)),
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
                "roi_png_mae": kf_kb_cmp["max_mae"], "roi_fg_iou": kf_kb_cmp["min_fg_iou"],
                "roi_fg_mae": kf_kb_cmp["max_fg_mae"], "roi_png_checked": kf_kb_cmp["checked"],
                "layout_tree_calls": kb_lt,
            })

            # --- 15. SocialInvite_Bounce_2100ms (Strict 3-part oscillatory trajectory!) ---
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
            hl.step_frames(118)  # arrive just before 2000ms delay so full bounce [0..21] is captured cleanly
            lt_cnt[0] = 0
            inv_ys = []
            for _ in range(50):
                ws = hl.find_nodes(lambda n: "invite_bounce_wrap__" in (n.get("path") or "") and _is_effectively_visible(n))
                if ws:
                    inv_ys.append(round(float((ws[0].get("pos") or [0.0, 0.0])[1]), 2))
                hl.step_frames(1)
            inv_lt = lt_cnt[0]
            inv_pct = [round(100.0 * y / 12.0, 2) for y in inv_ys]
            ref_inv_full = [float(y) for y in ref_inv["y_ref"][:len(inv_pct)]]
            inv_eval = _eval_strict_trajectory(
                inv_pct, ref_inv_full, max_shift=4,
                eps_endpoint_px=2.0, eps_shape_linf=0.04, eps_dur_frames=2,
                allow_abs_offset=False,
            )
            ok_inv = (len(set(inv_ys)) >= 6 and min(inv_ys) <= -1.5 and inv_eval["passed"] and inv_lt == 0)
            _rec("SocialInvite_Bounce_2100ms", "SocialInvite_Bounce_2100ms", ok_inv, {
                "linf_pct_h": inv_eval["abs_linf"], "shape_linf": inv_eval["shape_linf"],
                "easing_linf_u": inv_eval["easing_linf_u"], "peak_err_pct": inv_eval["peak_err"],
                "dur_pyr": inv_eval["dur_pyr_frames"], "dur_ref": inv_eval["dur_ref_frames"],
                "min_y": min(inv_ys), "max_y": max(inv_ys), "layout_tree_calls": inv_lt,
            })

            # --- 16. OreSnackbar_250ms_bottom (Strict Enter + Exit + Shadow/Bar/Text Alpha + FG-Union ROI!) ---
            ref_sb = _load_traj("OreSnackbar_250ms_bottom")
            sb_sample_msg = (ref_sb.get("native_measured") or {}).get("sample_toast_title") or u"\u5df2\u590d\u5236\u5230\u526a\u8d34\u677f"
            ref_sb_enter_y = [float(y) for p, y in zip(ref_sb["phases"], ref_sb["y_ref"]) if p == "enter_anim"]
            ref_sb_exit_y = [float(y) for p, y in zip(ref_sb["phases"], ref_sb["y_ref"]) if p == "exit_anim"]
            ref_sb_enter_a = [float(a) for p, a in zip(ref_sb["phases"], ref_sb["secondary_metrics"]["alpha"]) if p == "enter_anim"]
            ref_sb_exit_a = [float(a) for p, a in zip(ref_sb["phases"], ref_sb["secondary_metrics"]["alpha"]) if p == "exit_anim"]
            ref_sb_enter_sha = [float(a) for p, a in zip(ref_sb["phases"], ref_sb["secondary_metrics"]["shadow_alpha"]) if p == "enter_anim"]
            ref_sb_exit_sha = [float(a) for p, a in zip(ref_sb["phases"], ref_sb["secondary_metrics"]["shadow_alpha"]) if p == "exit_anim"]

            def _read_sb_state():
                sbs = hl.find_nodes(lambda n: "snackbar_anim_wrap__" in (n.get("path") or ""))
                if not sbs:
                    return False, None, 0.0, 0.0, None, None
                wrap = sbs[0]
                vis = _is_effectively_visible(wrap)
                rect = _node_rect_logical(wrap)
                y_val = round(rect[1], 2)
                wrap_a = float(_ctrl_alpha(hl, wrap["path"]) or 0.0)
                bgs = hl.find_nodes(
                    lambda n: "snackbar_anim_wrap__" in (n.get("path") or "")
                    and ("sb_bg__" in (n.get("path") or "") or "/background" in (n.get("path") or ""))
                )
                shs = hl.find_nodes(
                    lambda n: "snackbar_anim_wrap__" in (n.get("path") or "")
                    and (
                        "sb_shadow__" in (n.get("path") or "")
                        or "sb_bottom_shadow__" in (n.get("path") or "")
                        or "right_shadow" in (n.get("path") or "")
                    )
                )
                bg_a = float(_ctrl_alpha(hl, bgs[0]["path"]) or 0.0) if bgs else wrap_a
                sh_a = max([float(_ctrl_alpha(hl, sn["path"]) or 0.0) for sn in shs]) if shs else 0.0
                txt_a, _txt_cnt = _sample_snackbar_text_alpha(hl)
                return vis, y_val, round(bg_a, 4), round(sh_a, 4), txt_a, rect

            # 16a. EditWorld overlay capture for `OreSnackbar_Enter_Exit` anim_masks ROI audit (250ms hold -> 450..600ms exit)
            reset_notification_queues()
            hl.push_element(EditWorldTemplate(worldId="world-2", initialTab="advanced"), settle_frames=38)
            hl.session.move_mouse(630.0, 2.0)
            sb_am_pre_frame = _render_no_text_rgba(hl)
            queue_snackbar(sb_sample_msg, duration_ms=250.0)
            hl.step_frames(1)  # mount at t=0
            sb_am_frames = {}
            for fi in range(44):
                if fi <= 24 or (fi % 2) == 0:
                    sb_am_frames[round(fi * 1000.0 / 60.0, 1)] = _render_no_text_rgba(hl)
                hl.step_frames(1)
            sb_ent = am_by_id.get("OreSnackbar_Enter_Exit")
            kf_sb_am = None
            if sb_ent and sb_ent.get("samples"):
                sb_kfs = [{"phase": "anim", "anim_t_ms": s["t_ms"], "png": s["png"]} for s in sb_ent["samples"]]
                sb_am_bg_buf = None
                if sb_ent.get("F_ref_pre_png"):
                    pre_p = os.path.join(_OREUI_REPO, sb_ent["F_ref_pre_png"])
                    if os.path.isfile(_to_unicode_path(pre_p)):
                        pw, ph_i, prgba = decode_png_rgba(_to_unicode_path(pre_p))
                        _, _, sb_am_bg_buf = crop_rgba(prgba, pw, ph_i, 380, 620, 500, 100)
                kf_sb_am = _compare_roi_keyframes_against_ref(
                    None, sb_am_frames, max_mae=6.0, phase_window_ms=34.0,
                    keyframes_override=sb_kfs, roi_override=[380, 620, 500, 100],
                    min_fg_iou=0.85, max_fg_mae=8.0, bg_buf=sb_am_bg_buf, bg_thr=4,
                )
                _rec_roi_audit("OreSnackbar_Enter_Exit", kf_sb_am)

            # 16b. Isolated `#313233` host for full 60Hz Enter + Hold + Exit trajectory, text alpha & FG-Union ROI!
            @pr.Component
            def _SbHostOnly():
                return pr.Panel(style=pr.Style(width="100%", height="100%"), children=OreSnackbarHost())

            reset_notification_queues()
            hl.push_element(_SbHostOnly(), settle_frames=4)
            queue_snackbar(sb_sample_msg, duration_ms=300.0)
            hl.step_frames(1)  # mount at exact t=0 (`prog=0.0`)
            lt_cnt[0] = 0
            sb_lt = 0
            sb_ys = []
            sb_bg_alphas = []
            sb_sh_alphas = []
            sb_txt_alphas = []
            sb_enter_px = {}
            sb_enter_mid_luma = None
            sb_hold_luma = None
            for fi in range(21):  # 0..333.3ms (covers both 200ms=12f and 250ms=15f + settle)
                if fi == 10:  # snapshot mid-enter layout_tree strictly before rerender_on_end
                    sb_lt = lt_cnt[0]
                vis, yv, bga, sha, txa, rect = _read_sb_state()
                if yv is not None:
                    sb_ys.append(yv)
                    sb_bg_alphas.append(bga)
                    sb_sh_alphas.append(sha)
                    sb_txt_alphas.append(txa)
                sb_enter_px[round(fi * 1000.0 / 60.0, 1)] = _render_no_text_rgba(hl, bg_rgba=[49, 50, 51, 255])
                if fi == 6 and rect is not None:  # t=100ms mid-enter WITH text enabled!
                    f_txt_en = hl.session.render_rgba_fast(draw_placeholders=False, bg_rgba=[49, 50, 51, 255], force_full=True)
                    sb_enter_mid_luma = _measure_text_peak_luma_in_rect(f_txt_en, (250.0, rect[1], 130.0, 12.0), gui_scale=2.0)
                if fi == 18 and rect is not None:  # steady hold WITH text enabled!
                    f_txt_hd = hl.session.render_rgba_fast(draw_placeholders=False, bg_rgba=[49, 50, 51, 255], force_full=True)
                    sb_hold_luma = _measure_text_peak_luma_in_rect(f_txt_hd, (250.0, rect[1], 130.0, 12.0), gui_scale=2.0)
                hl.step_frames(1)

            y_hold_sb = sb_ys[-1] if sb_ys else 333.0
            sb_exit_ys = []
            sb_exit_bg_alphas = []
            sb_exit_sh_alphas = []
            sb_exit_txt_alphas = []
            sb_exit_px = {}
            sb_exit_mid_luma = None
            exit_started = False
            exit_idx = -1
            prev_hold_snap = (
                y_hold_sb,
                sb_bg_alphas[-1] if sb_bg_alphas else 1.0,
                sb_sh_alphas[-1] if sb_sh_alphas else 0.45,
                sb_txt_alphas[-1] if sb_txt_alphas else 1.0,
                sb_enter_px[round(20 * 1000.0 / 60.0, 1)],
            )
            for _ in range(55):
                vis, yv, bga, sha, txa, rect = _read_sb_state()
                fr_cur = _render_no_text_rgba(hl, bg_rgba=[49, 50, 51, 255])
                if not exit_started:
                    if yv is not None and (abs(yv - y_hold_sb) > 0.05 or bga < 0.995 or (not vis)):
                        exit_started = True
                        sb_exit_ys.append(prev_hold_snap[0])
                        sb_exit_bg_alphas.append(prev_hold_snap[1])
                        sb_exit_sh_alphas.append(prev_hold_snap[2])
                        sb_exit_txt_alphas.append(prev_hold_snap[3])
                        sb_exit_px[0.0] = prev_hold_snap[4]
                        exit_idx = 1
                        sb_exit_ys.append(yv)
                        sb_exit_bg_alphas.append(bga)
                        sb_exit_sh_alphas.append(sha)
                        sb_exit_txt_alphas.append(txa)
                        sb_exit_px[round(1000.0 / 60.0, 1)] = fr_cur
                    else:
                        if yv is not None:
                            prev_hold_snap = (yv, bga, sha, txa, fr_cur)
                else:
                    exit_idx += 1
                    if exit_idx <= 20:
                        if yv is not None:
                            sb_exit_ys.append(yv)
                            sb_exit_bg_alphas.append(bga)
                            sb_exit_sh_alphas.append(sha)
                            sb_exit_txt_alphas.append(txa)
                        sb_exit_px[round(exit_idx * 1000.0 / 60.0, 1)] = fr_cur
                        if exit_idx == 5 and rect is not None:  # t≈83ms mid-exit WITH text enabled!
                            f_txt_ex = hl.session.render_rgba_fast(draw_placeholders=False, bg_rgba=[49, 50, 51, 255], force_full=True)
                            sb_exit_mid_luma = _measure_text_peak_luma_in_rect(f_txt_ex, (250.0, rect[1], 130.0, 12.0), gui_scale=2.0)
                hl.step_frames(1)

            sb_gone = len(hl.find_nodes(lambda n: "snackbar_anim_wrap__" in (n.get("path") or "") and _is_effectively_visible(n))) == 0
            sb_enter_eval = _eval_strict_trajectory(
                sb_ys, ref_sb_enter_y, max_shift=2,
                eps_endpoint_px=1.0, eps_shape_linf=0.04, eps_dur_frames=2, allow_abs_offset=False,
            )
            sb_exit_eval = _eval_strict_trajectory(
                sb_exit_ys, ref_sb_exit_y, max_shift=2,
                eps_endpoint_px=1.0, eps_shape_linf=0.04, eps_dur_frames=2, allow_abs_offset=False,
            )
            sb_alpha_in_eval = _eval_strict_trajectory(
                sb_bg_alphas, ref_sb_enter_a, max_shift=2,
                eps_endpoint_px=0.05, eps_shape_linf=0.04, eps_dur_frames=2, allow_abs_offset=False,
            )
            sb_alpha_out_eval = _eval_strict_trajectory(
                sb_exit_bg_alphas, ref_sb_exit_a, max_shift=2,
                eps_endpoint_px=0.05, eps_shape_linf=0.04, eps_dur_frames=2, allow_abs_offset=False,
            )
            sb_sh_in_eval = _eval_strict_trajectory(
                sb_sh_alphas, ref_sb_enter_sha, max_shift=2,
                eps_endpoint_px=0.05, eps_shape_linf=0.04, eps_dur_frames=2, allow_abs_offset=False,
            )
            sb_sh_out_eval = _eval_strict_trajectory(
                sb_exit_sh_alphas, ref_sb_exit_sha, max_shift=2,
                eps_endpoint_px=0.05, eps_shape_linf=0.04, eps_dur_frames=2, allow_abs_offset=False,
            )

            # Text alpha mid-fade verification (enter t≈100ms & exit t≈75ms — MUST NOT be stuck at 1.0!)
            enter_mid_txt_a = sb_txt_alphas[6] if len(sb_txt_alphas) > 6 else None
            exit_mid_idx = min(len(sb_exit_txt_alphas) - 1, 5) if sb_exit_txt_alphas else -1
            exit_mid_txt_a = sb_exit_txt_alphas[exit_mid_idx] if exit_mid_idx >= 0 else None
            sb_enter_txt_fade_ok = bool(
                enter_mid_txt_a is not None
                and 0.05 < float(enter_mid_txt_a) < 0.80
                and (sb_enter_mid_luma is not None and 40.0 < sb_enter_mid_luma < 215.0)
            )
            sb_exit_txt_fade_ok = bool(
                exit_mid_txt_a is not None
                and 0.05 < float(exit_mid_txt_a) < 0.80
                and (sb_exit_mid_luma is not None and 40.0 < sb_exit_mid_luma < 215.0)
            )

            kf_sb_cmp = _merge_roi_audits([
                _compare_roi_keyframes_against_ref(
                    ref_sb, sb_enter_px, max_mae=4.0, phases_allowed=("enter_anim", "hold"),
                    min_fg_iou=0.85, max_fg_mae=8.0, bg_rgb=(49, 50, 51), bg_thr=2,
                ),
                _compare_roi_keyframes_against_ref(
                    ref_sb, sb_exit_px, max_mae=4.0, phases_allowed=("exit_anim", "post_settle"),
                    min_fg_iou=0.85, max_fg_mae=8.0, bg_rgb=(49, 50, 51), bg_thr=2,
                ),
            ], max_mae=4.0, min_fg_iou=0.85, max_fg_mae=8.0)
            _rec_roi_audit("OreSnackbar_250ms_bottom", kf_sb_cmp)

            ok_sb = bool(
                len(set(sb_ys)) >= 6
                and sb_enter_eval["passed"]
                and sb_alpha_in_eval["passed"]
                and sb_sh_in_eval["passed"]
                and sb_enter_txt_fade_ok
                and sb_gone
                and sb_lt == 0
                and kf_sb_cmp["passed"]
                and (kf_sb_am is None or kf_sb_am["passed"])
            )
            _rec("OreSnackbar_250ms_bottom", "OreSnackbar_250ms_bottom", ok_sb, {
                "start_y": sb_enter_eval["pyr_start"], "end_y": sb_enter_eval["pyr_end"],
                "ref_start_y": sb_enter_eval["ref_start"], "ref_end_y": sb_enter_eval["ref_end"],
                "dur_pyr": sb_enter_eval["dur_pyr_frames"], "dur_ref": sb_enter_eval["dur_ref_frames"],
                "shape_linf": sb_enter_eval["shape_linf"], "easing_linf_u": sb_enter_eval["easing_linf_u"],
                "sh_alpha_end": sb_sh_in_eval["pyr_end"], "sh_alpha_ref": sb_sh_in_eval["ref_end"],
                "enter_mid_txt_alpha": enter_mid_txt_a, "enter_mid_txt_luma": sb_enter_mid_luma,
                "hold_txt_luma": sb_hold_luma, "enter_txt_fade_ok": sb_enter_txt_fade_ok,
                "roi_png_mae": kf_sb_cmp["max_mae"], "roi_fg_iou": kf_sb_cmp["min_fg_iou"],
                "roi_fg_mae": kf_sb_cmp["max_fg_mae"], "roi_png_checked": kf_sb_cmp["checked"],
                "auto_dismiss": sb_gone, "layout_tree_calls": sb_lt,
            })
            ok_sb_ex = bool(
                sb_exit_eval["passed"]
                and sb_alpha_out_eval["passed"]
                and sb_sh_out_eval["passed"]
                and sb_exit_txt_fade_ok
                and sb_gone
            )
            _rec("OreSnackbar_250ms_exit", "OreSnackbar_250ms_bottom", ok_sb_ex, {
                "start_y": sb_exit_eval["pyr_start"], "end_y": sb_exit_eval["pyr_end"],
                "ref_start_y": sb_exit_eval["ref_start"], "ref_end_y": sb_exit_eval["ref_end"],
                "drop_pyr_px": round((sb_exit_eval["pyr_end"] - sb_exit_eval["pyr_start"]), 2) if sb_exit_eval["pyr_end"] is not None else None,
                "drop_ref_px": round((sb_exit_eval["ref_end"] - sb_exit_eval["ref_start"]), 2) if sb_exit_eval["ref_end"] is not None else None,
                "dur_pyr": sb_exit_eval["dur_pyr_frames"], "dur_ref": sb_exit_eval["dur_ref_frames"],
                "shape_linf": sb_exit_eval["shape_linf"], "easing_linf_u": sb_exit_eval["easing_linf_u"],
                "sh_alpha_start": sb_sh_out_eval["pyr_start"], "sh_alpha_ref": sb_sh_out_eval["ref_start"],
                "exit_mid_txt_alpha": exit_mid_txt_a, "exit_mid_txt_luma": sb_exit_mid_luma,
                "exit_txt_fade_ok": sb_exit_txt_fade_ok, "auto_dismiss": sb_gone,
            })

            # --- 17. OreToast_600ms_top (Strict Enter 500ms + Exit 400ms linear + FG-Union ROI!) ---
            ref_tt = _load_traj("OreToast_600ms_top")
            ref_tt_enter_y = [float(y) for p, y in zip(ref_tt["phases"], ref_tt["y_ref"]) if p == "enter_anim"]
            ref_tt_exit_y = [float(y) for p, y in zip(ref_tt["phases"], ref_tt["y_ref"]) if p == "exit_anim"]

            @pr.Component
            def _ToastHostOnly():
                return pr.Panel(style=pr.Style(width="100%", height="100%"), children=OreToastHost())

            reset_notification_queues()
            hl.push_element(_ToastHostOnly(), settle_frames=4)
            tt_last_sp = [None]
            orig_sp_tt = hl.session.bridge.set_position

            def _spy_sp_tt(screen_id, path, x, y):
                if "toast_anim_wrap__" in str(path or ""):
                    tt_last_sp[0] = (float(x), float(y))
                return orig_sp_tt(screen_id, path, x, y)

            hl.session.bridge.set_position = _spy_sp_tt
            try:
                queue_toast(title="成就解锁", subtitle="获取木头", duration_ms=300.0)
                hl.step_frames(1)  # mount at exact t=0 (`y = -32.0`)
                lt_cnt[0] = 0
                tt_lt = 0
                tt_ys = []
                tt_enter_px = {}
                for fi in range(42):  # 0..683ms (covers both 500ms=30f and 600ms=36f + settle)
                    if fi == 26:  # snapshot mid-enter layout_tree strictly before 500ms rerender_on_end
                        tt_lt = lt_cnt[0]
                    tts = hl.find_nodes(lambda n: "toast_anim_wrap__" in (n.get("path") or ""))
                    if tts:
                        tt_ys.append(round(_node_rect_logical(tts[0])[1], 2))
                    if (fi % 2) == 0 or fi in (15, 25, 35):
                        tt_enter_px[round(fi * 1000.0 / 60.0, 1)] = _render_no_text_rgba(hl, bg_rgba=[49, 50, 51, 255])
                    hl.step_frames(1)

                y_hold_tt = tt_ys[-1] if tt_ys else 0.0
                tt_exit_ys = []
                tt_exit_px = {}
                tt_exit_started = False
                tt_ex_idx = -1
                tt_unmount_recorded = False
                prev_tt_hold_frame = tt_enter_px[round(40 * 1000.0 / 60.0, 1)]
                for _ in range(90):
                    tts = hl.find_nodes(lambda n: "toast_anim_wrap__" in (n.get("path") or "") and _is_effectively_visible(n))
                    if not tt_exit_started:
                        if tts:
                            y_now = round(_node_rect_logical(tts[0])[1], 2)
                            if y_now < y_hold_tt - 0.05:
                                tt_exit_started = True
                                tt_exit_ys.append(y_hold_tt)
                                tt_exit_px[0.0] = prev_tt_hold_frame
                                tt_ex_idx = 1
                                tt_exit_ys.append(y_now)
                                tt_exit_px[round(1000.0 / 60.0, 1)] = _render_no_text_rgba(hl, bg_rgba=[49, 50, 51, 255])
                    else:
                        tt_ex_idx += 1
                        if tts:
                            tt_exit_ys.append(round(_node_rect_logical(tts[0])[1], 2))
                        elif (not tt_unmount_recorded) and tt_last_sp[0] is not None:
                            tt_exit_ys.append(round(tt_last_sp[0][1], 2))
                            tt_unmount_recorded = True
                        if tt_ex_idx <= 42 and ((tt_ex_idx % 2) == 0 or tt_ex_idx == 24):
                            tt_exit_px[round(tt_ex_idx * 1000.0 / 60.0, 1)] = _render_no_text_rgba(hl, bg_rgba=[49, 50, 51, 255])
                    hl.step_frames(1)
            finally:
                hl.session.bridge.set_position = orig_sp_tt

            tt_gone = len(hl.find_nodes(lambda n: "toast_anim_wrap__" in (n.get("path") or "") and _is_effectively_visible(n))) == 0
            tt_enter_eval = _eval_strict_trajectory(
                tt_ys, ref_tt_enter_y, max_shift=2,
                eps_endpoint_px=1.0, eps_shape_linf=0.04, eps_dur_frames=2, allow_abs_offset=False,
            )
            tt_exit_eval = _eval_strict_trajectory(
                tt_exit_ys, ref_tt_exit_y, max_shift=2,
                eps_endpoint_px=1.0, eps_shape_linf=0.04, eps_dur_frames=2, allow_abs_offset=False,
            )
            kf_tt_cmp = _merge_roi_audits([
                _compare_roi_keyframes_against_ref(
                    ref_tt, tt_enter_px, max_mae=8.0, phase_window_ms=34.0, phases_allowed=("enter_anim", "hold"),
                    min_fg_iou=0.85, max_fg_mae=8.0, bg_rgb=(49, 50, 51), bg_thr=2,
                ),
                _compare_roi_keyframes_against_ref(
                    ref_tt, tt_exit_px, max_mae=8.0, phase_window_ms=34.0, phases_allowed=("exit_anim", "post_settle"),
                    min_fg_iou=0.85, max_fg_mae=8.0, bg_rgb=(49, 50, 51), bg_thr=2,
                ),
            ], max_mae=8.0, min_fg_iou=0.85, max_fg_mae=8.0)
            _rec_roi_audit("OreToast_600ms_top", kf_tt_cmp)

            ok_tt = bool(
                len(set(tt_ys)) >= 12
                and tt_enter_eval["passed"]
                and tt_gone
                and tt_lt == 0
                and kf_tt_cmp["passed"]
            )
            _rec("OreToast_600ms_top", "OreToast_600ms_top", ok_tt, {
                "start_y": tt_enter_eval["pyr_start"], "end_y": tt_enter_eval["pyr_end"],
                "ref_start_y": tt_enter_eval["ref_start"], "ref_end_y": tt_enter_eval["ref_end"],
                "dur_pyr": tt_enter_eval["dur_pyr_frames"], "dur_ref": tt_enter_eval["dur_ref_frames"],
                "shape_linf": tt_enter_eval["shape_linf"], "easing_linf_u": tt_enter_eval["easing_linf_u"],
                "roi_png_mae": kf_tt_cmp["max_mae"], "roi_fg_iou": kf_tt_cmp["min_fg_iou"],
                "roi_fg_mae": kf_tt_cmp["max_fg_mae"], "roi_png_checked": kf_tt_cmp["checked"],
                "auto_dismiss": tt_gone, "layout_tree_calls": tt_lt,
            })
            ok_tt_ex = bool(tt_exit_eval["passed"] and tt_gone)
            _rec("OreToast_600ms_exit", "OreToast_600ms_top", ok_tt_ex, {
                "start_y": tt_exit_eval["pyr_start"], "end_y": tt_exit_eval["pyr_end"],
                "ref_start_y": tt_exit_eval["ref_start"], "ref_end_y": tt_exit_eval["ref_end"],
                "dur_pyr": tt_exit_eval["dur_pyr_frames"], "dur_ref": tt_exit_eval["dur_ref_frames"],
                "shape_linf": tt_exit_eval["shape_linf"], "easing_linf_u": tt_exit_eval["easing_linf_u"],
                "auto_dismiss": tt_gone,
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
            # 18. OreSlider_Touch_Drag_300ms (Strict 3-part trajectory — ZERO scale_norm + ROI audit!)
            ref_td = _load_traj("OreSlider_Touch_Drag_300ms")
            ref_td_full = [float(y) for p, y in zip(ref_td["phases"], ref_td["y_ref"]) if p in ("move", "anim", "post_settle")]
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
            for fi in range(21):
                hl_t.step_frames(1)
                td_curve.append(_slider_vis_pct(hl_t, sl_path))
                if fi < 19:
                    td_frames_ms[round((fi + 2) * 1000.0 / 60.0, 1)] = _render_no_text_rgba(hl_t)
            hl_t.session.mouse_up(x35, ymid, button=0)
            td_lt = lt_cnt[0]
            td_eval = _eval_strict_trajectory(
                td_curve, ref_td_full, max_shift=2,
                eps_endpoint_px=1.5, eps_shape_linf=0.04, eps_dur_frames=2,
                allow_abs_offset=False,
            )
            kf_td_cmp = _compare_roi_keyframes_against_ref(
                ref_td, td_frames_ms, max_mae=6.0, phases_allowed=("move", "anim", "post_settle")
            )
            _rec_roi_audit("OreSlider_Touch_Drag_300ms", kf_td_cmp)
            lag_frame1 = td_curve[1] - 35.0
            ok_td = (lag_frame1 > 10.0 and min(td_curve) < 34.5 and td_eval["passed"] and td_lt == 0 and kf_td_cmp["passed"])
            _rec("OreSlider_Touch_Drag_300ms", "OreSlider_Touch_Drag_300ms", ok_td, {
                "shape_linf": td_eval["shape_linf"], "easing_linf_u": td_eval["easing_linf_u"],
                "end_err_pct": td_eval["end_err"], "dur_pyr": td_eval["dur_pyr_frames"],
                "dur_ref": td_eval["dur_ref_frames"], "frame1_lag_pct": round(lag_frame1, 2),
                "min_pct": min(td_curve), "end_pct": td_curve[-1],
                "roi_png_mae": kf_td_cmp["max_mae"], "roi_fg_iou": kf_td_cmp["min_fg_iou"],
                "roi_fg_mae": kf_td_cmp["max_fg_mae"], "roi_png_checked": kf_td_cmp["checked"],
                "layout_tree_calls": td_lt,
            })

            # 19. TouchScrollbar_2s_FadeOut (Strict 3-part 0.9->0.0 2000ms linear trajectory + ROI audit!)
            ref_ts = _load_traj("TouchScrollbar_2s_FadeOut")
            ref_ts_fade = [float(y) for p, y in zip(ref_ts["phases"], ref_ts["y_ref"]) if p in ("hold", "anim", "post_settle")]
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
                ts_alphas.append(round(_ctrl_alpha(hl_t, bar_path) or 0.0, 4))
                if (fi % 5) == 0:
                    ts_frames_ms[round(fi * 1000.0 / 60.0, 1)] = _render_no_text_rgba(hl_t)
                hl_t.step_frames(1)
            ts_lt = lt_cnt[0]
            ts_eval = _eval_strict_trajectory(
                ts_alphas, ref_ts_fade, max_shift=4,
                eps_endpoint_px=0.05, eps_shape_linf=0.04, eps_dur_frames=3,
                allow_abs_offset=False,
            )
            kf_ts_cmp = _compare_roi_keyframes_against_ref(
                ref_ts, ts_frames_ms, max_mae=10.0, phase_window_ms=90.0, phases_allowed=("anim",)
            )
            _rec_roi_audit("TouchScrollbar_2s_FadeOut", kf_ts_cmp)
            ok_ts = (a_rest <= 0.01 and ts_eval["passed"] and ts_lt == 0 and kf_ts_cmp["passed"])
            _rec("TouchScrollbar_2s_FadeOut", "TouchScrollbar_2s_FadeOut", ok_ts, {
                "linf_alpha": ts_eval["abs_linf"], "shape_linf": ts_eval["shape_linf"],
                "dur_pyr": ts_eval["dur_pyr_frames"], "dur_ref": ts_eval["dur_ref_frames"],
                "rest": a_rest, "peak": max(ts_alphas[:3]), "end": ts_alphas[-1],
                "roi_png_mae": kf_ts_cmp["max_mae"], "roi_fg_iou": kf_ts_cmp["min_fg_iou"],
                "roi_fg_mae": kf_ts_cmp["max_fg_mae"], "roi_png_checked": kf_ts_cmp["checked"],
                "layout_tree_calls": ts_lt,
            })
        finally:
            layout_mod.layout_tree = orig_lt

    # Native Mojang toast_screen.json Ch1 Oracle check
    toast_oracle = verify_native_toast_oracle()
    sb_o = toast_oracle["snackbar"]
    pp_o = toast_oracle["toast_popup"]
    _safe_print(
        "  [%s] %-38s | sb(iou=%.3f mae=%.2f rsh=%s sh_err=%.1f bot=%.1f/%.1f) pop(iou=%.3f mae=%.2f top=%.1f/%.1f w=%.0f/%.0f bevel=%s)" % (
            "PASS" if toast_oracle["passed"] else "FAIL",
            "Native_Mojang_ToastScreen_Ch1_Oracle",
            sb_o["fg_iou"], sb_o["fg_mae"], sb_o["exact_right_shadow_present"], sb_o["shadow_rgb_err"],
            sb_o["pyreact"]["bottom_margin"], sb_o["vanilla"]["bottom_margin"],
            pp_o["fg_iou"], pp_o["fg_mae"],
            pp_o["pyreact"]["top_margin"], pp_o["vanilla"]["top_margin"],
            pp_o["pyreact"]["logical_w"], pp_o["vanilla"]["logical_w"],
            pp_o["grey_border_bevel_ok"],
        )
    )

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
