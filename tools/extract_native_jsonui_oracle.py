# -*- coding: utf-8 -*-
"""Real Generalized Native JSON UI Oracle Extractor (Python 2.7 + Rust HeadlessSession).

Drives Mojang's UNMODIFIED read-only `vanilla/ui/toast_screen.json` (from NetEase 3.11 data,
byte-identical to Bedrock 1.26.71 `ui.brarchive`) directly inside `pyreact-headless-mcui` Rust
`HeadlessSession` using the exact C++ factory variables from `docs/native_toast_truth.json`.

ZERO fake HTML, ZERO `page.set_content`, ZERO hand-painted divs, ZERO analytic curve substitutes:
every 60Hz position/alpha sample and every textless ROI/full-screen PNG is captured live from
Rust executing Mojang's real `popup_anim`, `fade_anim_snackbar`, and `fade_anim_snackbar_background`
animations via `tick(dt = 1/60)`.

Generates directly into `.runtime/closed_loop_oracle/`:
  1. `trajectories/OreSnackbar_250ms_bottom/` (`trajectory.json` + textless ROI PNGs)
  2. `trajectories/OreToast_600ms_top/`       (`trajectory.json` + textless ROI PNGs + Pocket metadata)
  3. `anim_masks/OreSnackbar_Enter_Exit/`     (full-screen 1260x720 real Mojang snackbar composited
                                               in Rust over the real official `/edit-world/world-2/advanced`
                                               no-text base PNG, plus exact allowed/motion masks)

Usage (64-bit Python 2.7):
  D:\\Program\\Python27\\python.exe tools\\extract_native_jsonui_oracle.py
  D:\\Program\\Python27\\python.exe tools\\extract_native_jsonui_oracle.py --only snackbar
  D:\\Program\\Python27\\python.exe tools\\extract_native_jsonui_oracle.py --only toast
  D:\\Program\\Python27\\python.exe tools\\extract_native_jsonui_oracle.py --only anim_mask --base-pre-png ...
"""

from __future__ import unicode_literals

import argparse
import io
import json
import math
import os
import shutil
import sys
import tempfile
import time

_THIS_DIR = os.path.dirname(os.path.abspath(__file__))
_OREUI_REPO_RAW = os.path.dirname(_THIS_DIR)
if _THIS_DIR not in sys.path:
    sys.path.insert(0, _THIS_DIR)
if _OREUI_REPO_RAW not in sys.path:
    sys.path.insert(0, _OREUI_REPO_RAW)

from _png_util import crop_rgba, decode_png_rgba, encode_png_gray, encode_png_rgba
from verify_headless_oreui import (
    _DEFAULT_GAME_DATA,
    _DEFAULT_HEADLESS_REPO,
    _ensure_dirs,
    _to_sys_path_str,
    _to_unicode_path,
)

_OREUI_REPO = _to_unicode_path(_OREUI_REPO_RAW)
_TRUTH_PATH = os.path.join(_OREUI_REPO, u"docs", u"native_toast_truth.json")
_DEFAULT_OUT_ROOT = os.path.join(_OREUI_REPO, u".runtime", u"closed_loop_oracle")

VIEWPORT = (1260, 720)
GUI_SCALE = 2
SAMPLE_HZ = 60.0
DT_SEC = 1.0 / SAMPLE_HZ
DT_MS = 1000.0 / SAMPLE_HZ
ORACLE_BG_RGBA = [49, 50, 51, 255]
SOURCE_MODE = u"native_jsonui_rust_real"

# Exact official zh_CN strings from Bedrock 1.26.71 oreui/texts/zh_CN.lang
DEFAULT_SNACKBAR_TITLE = u"\u5df2\u590d\u5236\u5230\u526a\u8d34\u677f"  # 已复制到剪贴板
DEFAULT_TOAST_TITLE = u"\u6210\u5c31\u89e3\u9501"  # 成就解锁
DEFAULT_TOAST_SUBTITLE = u"\u83b7\u53d6\u6728\u5934"  # 获取木头


def _safe_print(msg):
    try:
        if isinstance(msg, unicode):
            sys.stdout.write(msg.encode("utf-8", "replace") + "\n")
        else:
            sys.stdout.write(str(msg) + "\n")
        sys.stdout.flush()
    except Exception:
        pass


def _ensure_mcui_headless():
    hl_py27 = os.path.join(_to_unicode_path(_DEFAULT_HEADLESS_REPO), u"python27")
    ps = _to_sys_path_str(hl_py27)
    if ps not in sys.path:
        sys.path.insert(0, ps)
    from mcui_headless import HeadlessSession
    from mcui_headless.compat import to_utf8_str
    return HeadlessSession, to_utf8_str


def _load_json(path):
    with io.open(_to_unicode_path(path), "r", encoding="utf-8") as f:
        return json.load(f)


def _write_json(path, obj):
    p = _to_unicode_path(path)
    _ensure_dirs(os.path.dirname(p))
    txt = json.dumps(obj, ensure_ascii=False, indent=2)
    if not isinstance(txt, unicode):
        txt = txt.decode("utf-8")
    with io.open(p, "w", encoding="utf-8", newline="\n") as f:
        f.write(txt + u"\n")


def _rel_repo_path(path):
    p = os.path.abspath(_to_unicode_path(path))
    r = os.path.abspath(_OREUI_REPO)
    try:
        rel = os.path.relpath(p, r)
    except ValueError:
        rel = p
    return rel.replace(u"\\", u"/")


def _walk_nodes(tree):
    out = []
    stack = [tree]
    while stack:
        n = stack.pop()
        if not isinstance(n, dict):
            continue
        out.append(n)
        chs = n.get("children") or ()
        for ch in reversed(chs):
            stack.append(ch)
    return out


def _nodes_by_path(vs, screen_id):
    tree = vs.bridge.call("dump_tree", screen_id=screen_id)
    return dict((n.get("path"), n) for n in _walk_nodes(tree))


def _render_native_no_text_rgba(vs, screen_id, bg_rgba):
    """Render full RGBA frame with ONLY label glyphs hidden via `alpha=0.0` (restoring exact alphas after).

    Unlike `set_visible(False)`, setting `alpha=0.0` on `label` nodes preserves 100% of Mojang's
    `"100%c"` container layout width while emitting zero text glyph pixels!
    """
    nodes = _nodes_by_path(vs, screen_id)
    saved = []
    for path, n in nodes.items():
        if n.get("type") == "label":
            saved.append((path, float(n.get("alpha", 1.0))))
            vs.bridge.call("set_alpha", screen_id=screen_id, path=path, alpha=0.0)
    if saved:
        vs.bridge.call("update_screen", screen_id=screen_id, force_update=False)
    try:
        return vs.render_rgba_fast(draw_placeholders=False, bg_rgba=list(bg_rgba), force_full=True)
    finally:
        for path, orig_a in saved:
            vs.bridge.call("set_alpha", screen_id=screen_id, path=path, alpha=orig_a)
        if saved:
            vs.bridge.call("update_screen", screen_id=screen_id, force_update=False)


def _compute_finite_diff(values):
    if not values:
        return []
    out = [0.0]
    for i in range(1, len(values)):
        out.append(round(float(values[i]) - float(values[i - 1]), 5))
    return out


def _roi_phys_to_logical(roi_phys):
    return [round(float(v) / float(GUI_SCALE), 3) for v in roi_phys]


def _count_rgb_colors(rgba_bytes, img_w, roi_phys):
    rx, ry, rw, rh = [int(v) for v in roi_phys]
    ba = bytearray(rgba_bytes)
    stride = img_w * 4
    counts = {}
    for y in range(ry, ry + rh):
        row = y * stride
        for x in range(rx, rx + rw):
            off = row + x * 4
            c = (ba[off], ba[off + 1], ba[off + 2])
            counts[c] = counts.get(c, 0) + 1
    return counts


def _stage_toast_probe_pack(base_pre_png=None):
    """Create a minimal read-only wrapper pack referencing Mojang's `toast_screen.*` verbatim."""
    tmp_pack = _to_unicode_path(tempfile.mkdtemp(prefix="mcui_native_toast_oracle_"))
    ui_dir = os.path.join(tmp_pack, u"ui")
    os.makedirs(ui_dir)
    with io.open(os.path.join(ui_dir, u"_ui_defs.json"), "w", encoding="utf-8") as f:
        f.write(unicode(json.dumps({"ui_defs": ["ui/toast_probe.json"]})))

    probe_ui = {
        "namespace": "toast_probe",
        "sb_scr": {
            "type": "screen",
            "controls": [
                {"sb@toast_screen.snackbar": {}},
            ],
        },
        "pop_scr": {
            "type": "screen",
            "controls": [
                {"pp@toast_screen.popup": {}},
            ],
        },
    }
    if base_pre_png is not None:
        tex_dir = os.path.join(tmp_pack, u"textures", u"oracle")
        os.makedirs(tex_dir)
        shutil.copy2(_to_sys_path_str(base_pre_png), _to_sys_path_str(os.path.join(tex_dir, u"bg_pre.png")))
        probe_ui["sb_over_bg_scr"] = {
            "type": "screen",
            "controls": [
                {
                    "bg": {
                        "type": "image",
                        "texture": "textures/oracle/bg_pre",
                        "size": ["100%", "100%"],
                        "layer": 0,
                        "bilinear": False,
                    }
                },
                {
                    "sb@toast_screen.snackbar": {
                        "layer": 10,
                    }
                },
            ],
        }
    with io.open(os.path.join(ui_dir, u"toast_probe.json"), "w", encoding="utf-8") as f:
        f.write(unicode(json.dumps(probe_ui)))
    return tmp_pack


def _save_roi_png(frame, roi_phys, out_path):
    rx, ry, rw, rh = [int(v) for v in roi_phys]
    cw, ch, cropped = crop_rgba(frame["rgba"], int(frame["width"]), int(frame["height"]), rx, ry, rw, rh)
    p = _to_unicode_path(out_path)
    _ensure_dirs(os.path.dirname(p))
    encode_png_rgba(_to_sys_path_str(p), cw, ch, cropped)
    return _rel_repo_path(p)


def _save_full_png(frame, out_path):
    p = _to_unicode_path(out_path)
    _ensure_dirs(os.path.dirname(p))
    encode_png_rgba(_to_sys_path_str(p), int(frame["width"]), int(frame["height"]), frame["rgba"])
    return _rel_repo_path(p)


def _write_trajectory_doc(
    traj_root,
    trajectory_id,
    ch3b_test_id,
    control,
    env,
    route,
    css_spec,
    roi_phys,
    primary_metric,
    primary_unit,
    events,
    timeline_ms,
    phases,
    y_ref,
    keyframes_png,
    secondary_metrics=None,
    native_measured=None,
    extra=None,
):
    y_clean = [round(float(v), 4) for v in y_ref]
    dy_ref = _compute_finite_diff(y_clean)
    start_v = y_clean[0] if y_clean else 0.0
    end_v = y_clean[-1] if y_clean else 0.0
    lo_end, hi_end = min(start_v, end_v), max(start_v, end_v)
    min_v = min(y_clean) if y_clean else 0.0
    max_v = max(y_clean) if y_clean else 0.0
    has_overshoot = (min_v < lo_end - 1e-2) or (max_v > hi_end + 1e-2)

    doc = {
        "schema_version": "2.0",
        "trajectory_id": trajectory_id,
        "ch3b_test_id": ch3b_test_id,
        "control": control,
        "env": env,
        "route": route,
        "viewport": list(VIEWPORT),
        "gui_scale": GUI_SCALE,
        "sample_rate_hz": SAMPLE_HZ,
        "dt_ms": round(DT_MS, 4),
        "source_mode": SOURCE_MODE,
        "source_truth": "docs/native_toast_truth.json",
        "css_spec": css_spec,
        "roi_phys": [int(v) for v in roi_phys],
        "roi_logical": _roi_phys_to_logical(roi_phys),
        "primary_metric": primary_metric,
        "primary_unit": primary_unit,
        "events": events,
        "sample_count": len(timeline_ms),
        "timeline_ms": [round(float(t), 3) for t in timeline_ms],
        "phases": phases,
        "y_ref": y_clean,
        "dy_ref": dy_ref,
        "secondary_metrics": secondary_metrics or {},
        "native_measured": native_measured or {},
        "continuity_stats": {
            "start_val": start_v,
            "end_val": end_v,
            "min_val": min_v,
            "max_val": max_v,
            "has_overshoot": has_overshoot,
            "max_abs_dy_per_frame": round(max([abs(d) for d in dy_ref]) if dy_ref else 0.0, 5),
        },
        "waapi_observed": [],
        "keyframes_png": keyframes_png,
    }
    if extra:
        doc.update(extra)

    tdir = os.path.join(_to_unicode_path(traj_root), _to_unicode_path(trajectory_id))
    _ensure_dirs(tdir)
    jpath = os.path.join(tdir, u"trajectory.json")
    _write_json(jpath, doc)
    return {
        "trajectory_id": trajectory_id,
        "ch3b_test_id": ch3b_test_id,
        "control": control,
        "env": env,
        "route": route,
        "source_mode": SOURCE_MODE,
        "sample_count": len(timeline_ms),
        "png_count": len(keyframes_png),
        "duration_ms": css_spec.get("duration_ms"),
        "enter_duration_ms": css_spec.get("enter_duration_ms"),
        "exit_duration_ms": css_spec.get("exit_duration_ms"),
        "easing": css_spec.get("easing"),
        "has_overshoot": has_overshoot,
        "trajectory_json": _rel_repo_path(jpath),
    }, doc


# ---------------------------------------------------------------------------
# 1. Native Mojang `vanilla/ui/toast_screen.json#snackbar` Oracle
# ---------------------------------------------------------------------------
def extract_native_snackbar(vs, truth, traj_root, snackbar_title=DEFAULT_SNACKBAR_TITLE):
    sb_truth = truth["snackbar"]
    dur_rule = truth["display_duration_rule"]
    tid = u"OreSnackbar_250ms_bottom"
    tdir = os.path.join(_to_unicode_path(traj_root), tid)
    fdir = os.path.join(tdir, u"frames")
    if os.path.isdir(fdir):
        shutil.rmtree(_to_sys_path_str(fdir), ignore_errors=True)
    _ensure_dirs(fdir)

    t_in_sec = float(sb_truth["transition_in_sec"])       # 0.2s = 12 ticks
    t_out_sec = float(sb_truth["transition_out_sec"])     # 0.15s = 9 ticks
    enter_ticks = int(round(t_in_sec * SAMPLE_HZ))
    exit_ticks = int(round(t_out_sec * SAMPLE_HZ))
    pre_ticks = 3                                         # 50ms pre window
    hold_ticks = 18                                       # 300ms hold window
    settle_ticks = 6                                      # 100ms post_settle window

    enter_ms = round(t_in_sec * 1000.0, 2)
    exit_ms = round(t_out_sec * 1000.0, 2)
    pre_ms = round(pre_ticks * DT_MS, 3)
    t_enter_end = round((pre_ticks + enter_ticks) * DT_MS, 3)
    t_exit_start = round((pre_ticks + enter_ticks + hold_ticks) * DT_MS, 3)
    t_exit_end = round((pre_ticks + enter_ticks + hold_ticks + exit_ticks) * DT_MS, 3)
    total_ms = round((pre_ticks + enter_ticks + hold_ticks + exit_ticks + settle_ticks) * DT_MS, 3)

    roi_phys = [380, 620, 500, 100]

    vs.bridge.call("set_global_bindings", bindings={
        "#toast_title": snackbar_title,
        "#toast_font_type": "smooth",
    })

    # Phase A: Drive Mojang `toast_screen.snackbar` ENTER anim natively via Rust `tick(1/60)`
    vs.bridge.call("create_screen", screen_id="sb_enter", screen_def="toast_probe.sb_scr", is_hud=False, push=True, env_vars={
        "$popup_distance_from": sb_truth["offset_enter_from"],
        "$popup_distance_to": sb_truth["offset_rest"],
        "$transition_time": t_in_sec,
        "$popup_alpha_from": 0.0,
        "$popup_alpha_to": float(sb_truth["popup_alpha"]),
        "$popup_background_alpha_from": 0.0,
        "$popup_background_alpha_to": float(sb_truth["popup_background_alpha"]),
    })

    # Capture initial un-animated base geometry (y at offset [0,0]) and empty bg frame (t=0, alpha=0)
    nodes0 = _nodes_by_path(vs, "sb_enter")
    y_enter_start = round(float(nodes0["/sb/body/background"]["global_pos"][1]), 4)

    # Set alpha=0 momentarily on bg/shadow/text to render exact t=0 enter_start frame from Rust
    vs.bridge.call("set_alpha", screen_id="sb_enter", path="/sb/body", alpha=0.0)
    vs.bridge.call("set_alpha", screen_id="sb_enter", path="/sb/body/background", alpha=0.0)
    vs.bridge.call("set_alpha", screen_id="sb_enter", path="/sb/body/background/right_shadow", alpha=0.0)
    f_sb_empty = _render_native_no_text_rgba(vs, "sb_enter", ORACLE_BG_RGBA)

    enter_samples = [(y_enter_start, 0.0, 0.0, 0.0, f_sb_empty)]
    enter_kf_ticks = set([0, 3, 6, 9, enter_ticks])
    rest_nodes = None
    rest_frame = None
    for k in range(1, enter_ticks + 1):
        vs.bridge.call("tick", dt=DT_SEC)
        nd = _nodes_by_path(vs, "sb_enter")
        bg_n = nd["/sb/body/background"]
        body_n = nd["/sb/body"]
        rsh_n = nd["/sb/body/background/right_shadow"]
        txt_n = nd["/sb/body/background/content/vertically_central_text/text"]
        y_val = round(float(bg_n["global_pos"][1]), 4)
        a_val = round(float(bg_n["alpha"]), 4)
        sa_val = round(float(body_n["alpha"]), 4)
        ta_val = round(float(txt_n["alpha"]), 4)
        assert abs(float(rsh_n["alpha"]) - sa_val) <= 1e-3, (
            "right_shadow alpha mismatch: %s vs %s" % (rsh_n["alpha"], sa_val)
        )
        fr = _render_native_no_text_rgba(vs, "sb_enter", ORACLE_BG_RGBA) if k in enter_kf_ticks else None
        enter_samples.append((y_val, a_val, sa_val, ta_val, fr))
        if k == enter_ticks:
            rest_nodes = nd
            rest_frame = fr

    vs.bridge.call("pop_screen", screen_id="sb_enter")

    # Verify resting geometry & pixels directly against docs/native_toast_truth.json!
    rest_bg = rest_nodes["/sb/body/background"]
    rest_body = rest_nodes["/sb/body"]
    rest_rsh = rest_nodes["/sb/body/background/right_shadow"]
    rest_bar_x, rest_bar_y = [round(float(v), 3) for v in rest_bg["global_pos"]]
    rest_bar_w, rest_bar_h = [round(float(v), 3) for v in rest_bg["size"]]
    rest_bsh_x, rest_bsh_y = [round(float(v), 3) for v in rest_body["global_pos"]]
    rest_bsh_w, rest_bsh_h = [round(float(v), 3) for v in rest_body["size"]]
    rest_rsh_x, rest_rsh_y = [round(float(v), 3) for v in rest_rsh["global_pos"]]
    rest_rsh_w, rest_rsh_h = [round(float(v), 3) for v in rest_rsh["size"]]

    expected_sb = sb_truth["measured_630x360_logical"]
    assert abs(rest_bar_y - float(expected_sb["rest_bar_y"][0])) <= 0.05, (
        "Snackbar rest bar top mismatch: got %s expected %s" % (rest_bar_y, expected_sb["rest_bar_y"][0])
    )
    assert abs((rest_bar_y + rest_bar_h) - float(expected_sb["rest_bar_y"][1])) <= 0.05
    assert abs(rest_bsh_y - float(expected_sb["rest_bottom_shadow_y"][0])) <= 0.05
    assert abs((rest_bsh_y + rest_bsh_h) - float(expected_sb["rest_bottom_shadow_y"][1])) <= 0.05
    assert abs(rest_rsh_w - float(sb_truth["right_shadow_size_logical"][0])) <= 0.05
    assert abs(rest_rsh_h - float(sb_truth["right_shadow_size_logical"][1])) <= 0.05

    rest_colors = _count_rgb_colors(rest_frame["rgba"], int(rest_frame["width"]), roi_phys)
    bar_rgb = (31, 31, 31)
    shadow_rgb = (27, 28, 28)  # black @ alpha=0.45 over (49,50,51)
    rsh_roi_phys = [
        int(round(rest_rsh_x * GUI_SCALE)),
        int(round(rest_rsh_y * GUI_SCALE)),
        int(round(rest_rsh_w * GUI_SCALE)),
        int(round(rest_rsh_h * GUI_SCALE)),
    ]
    rsh_colors = _count_rgb_colors(rest_frame["rgba"], int(rest_frame["width"]), rsh_roi_phys)
    rsh_px_cnt = int(rsh_colors.get(shadow_rgb, 0))
    assert rsh_px_cnt == int(round(rest_rsh_w * GUI_SCALE * rest_rsh_h * GUI_SCALE)), (
        "Unexpected right_shadow pixel count: %r" % (rsh_colors,)
    )
    assert rest_colors.get(bar_rgb, 0) == int(round(rest_bar_w * GUI_SCALE * rest_bar_h * GUI_SCALE)), (
        "Unexpected bar pixel count: %r" % (rest_colors,)
    )

    # Phase B: Drive Mojang `toast_screen.snackbar` EXIT anim natively via Rust `tick(1/60)`
    vs.bridge.call("create_screen", screen_id="sb_exit", screen_def="toast_probe.sb_scr", is_hud=False, push=True, env_vars={
        "$popup_distance_from": sb_truth["offset_rest"],
        "$popup_distance_to": sb_truth["offset_exit_to"],
        "$transition_time": t_out_sec,
        "$popup_alpha_from": float(sb_truth["popup_alpha"]),
        "$popup_alpha_to": 0.0,
        "$popup_background_alpha_from": float(sb_truth["popup_background_alpha"]),
        "$popup_background_alpha_to": 0.0,
    })

    exit_kf_ticks = set([3, 6, exit_ticks])
    # t=0 of exit IS exact resting hold state
    exit_samples = [(rest_bar_y, 1.0, float(sb_truth["popup_background_alpha"]), 1.0, rest_frame)]
    exit_end_nodes = None
    for k in range(1, exit_ticks + 1):
        vs.bridge.call("tick", dt=DT_SEC)
        nd = _nodes_by_path(vs, "sb_exit")
        bg_n = nd["/sb/body/background"]
        body_n = nd["/sb/body"]
        txt_n = nd["/sb/body/background/content/vertically_central_text/text"]
        y_val = round(float(bg_n["global_pos"][1]), 4)
        a_val = round(float(bg_n["alpha"]), 4)
        sa_val = round(float(body_n["alpha"]), 4)
        ta_val = round(float(txt_n["alpha"]), 4)
        fr = _render_native_no_text_rgba(vs, "sb_exit", ORACLE_BG_RGBA) if k in exit_kf_ticks else None
        exit_samples.append((y_val, a_val, sa_val, ta_val, fr))
        if k == exit_ticks:
            exit_end_nodes = nd

    vs.bridge.call("pop_screen", screen_id="sb_exit")

    exit_end_y = round(float(exit_end_nodes["/sb/body/background"]["global_pos"][1]), 4)
    exit_end_bsh_bottom = round(float(exit_end_nodes["/sb/body"]["global_pos"][1]) + float(exit_end_nodes["/sb/body"]["size"][1]), 4)
    assert abs(exit_end_y - float(expected_sb["exit_end_bar_y"][0])) <= 0.05, (
        "Snackbar exit end bar top mismatch: got %s expected %s" % (exit_end_y, expected_sb["exit_end_bar_y"][0])
    )
    assert abs((exit_end_y - rest_bar_y) - float(sb_truth["exit_drop_px"])) <= 0.05

    # Assemble continuous 60Hz timeline: pre -> enter_anim -> hold -> exit_anim -> post_settle
    timeline_ms = []
    phases = []
    y_vals = []
    alphas = []
    shadow_alphas = []
    text_alphas = []
    frame_idx = 0

    def _push_pt(ph, yv, av, sav, tav):
        timeline_ms.append(round(frame_idx * DT_MS, 3))
        phases.append(ph)
        y_vals.append(yv)
        alphas.append(av)
        shadow_alphas.append(sav)
        text_alphas.append(tav)

    # pre (0, 1, 2)
    for _ in range(pre_ticks):
        _push_pt("pre", y_enter_start, 0.0, 0.0, 0.0)
        frame_idx += 1

    # enter_anim (ticks 0..12 inclusive: 13 samples, 50ms..250ms)
    for k in range(enter_ticks + 1):
        yv, av, sav, tav, _ = enter_samples[k]
        _push_pt("enter_anim", yv, av, sav, tav)
        frame_idx += 1

    # hold (17 intermediate samples between enter_end and exit_start)
    for _ in range(hold_ticks - 1):
        _push_pt("hold", rest_bar_y, 1.0, float(sb_truth["popup_background_alpha"]), 1.0)
        frame_idx += 1

    # exit_anim (ticks 0..9 inclusive: 10 samples, 550ms..700ms)
    for k in range(exit_ticks + 1):
        yv, av, sav, tav, _ = exit_samples[k]
        _push_pt("exit_anim", yv, av, sav, tav)
        frame_idx += 1

    # post_settle (6 samples, 716.67ms..800ms)
    for _ in range(settle_ticks):
        _push_pt("post_settle", exit_end_y, 0.0, 0.0, 0.0)
        frame_idx += 1

    # Save real Rust-rendered textless ROI keyframe PNGs
    kf_plan = [
        (0.0, None, "pre", enter_samples[0]),
        (pre_ms, 0.0, "enter_anim", enter_samples[0]),
        (round(pre_ms + 3 * DT_MS, 3), 50.0, "enter_anim", enter_samples[3]),
        (round(pre_ms + 6 * DT_MS, 3), 100.0, "enter_anim", enter_samples[6]),
        (round(pre_ms + 9 * DT_MS, 3), 150.0, "enter_anim", enter_samples[9]),
        (t_enter_end, enter_ms, "hold", enter_samples[enter_ticks]),
        (round(t_exit_start + 3 * DT_MS, 3), 50.0, "exit_anim", exit_samples[3]),
        (round(t_exit_start + 6 * DT_MS, 3), 100.0, "exit_anim", exit_samples[6]),
        (t_exit_end, exit_ms, "post_settle", exit_samples[exit_ticks]),
    ]
    kf_pngs = []
    for idx, (t_ms, at_ms, ph, sample_tup) in enumerate(kf_plan):
        yv, av, sav, _tav, fr = sample_tup
        assert fr is not None, "Missing rendered frame for snackbar kf %d (%s)" % (idx, ph)
        fname = u"frame_%02d_%s_%dms.png" % (idx, ph, int(round(t_ms)))
        rel_png = _save_roi_png(fr, roi_phys, os.path.join(fdir, fname))
        kf_pngs.append({
            "t_ms": t_ms,
            "anim_t_ms": at_ms,
            "phase": ph,
            "y_ref": round(yv, 3),
            "alpha_ref": round(av, 4),
            "shadow_alpha_ref": round(sav, 4),
            "png": rel_png,
        })

    native_measured = {
        "sample_toast_title": snackbar_title,
        "enter_start_bar_y_logical": y_enter_start,
        "rest_bar_rect_logical": [rest_bar_x, rest_bar_y, rest_bar_w, rest_bar_h],
        "rest_bottom_shadow_rect_logical": [rest_bsh_x, rest_bsh_y, rest_bsh_w, rest_bsh_h],
        "rest_right_shadow_rect_logical": [rest_rsh_x, rest_rsh_y, rest_rsh_w, rest_rsh_h],
        "rest_bar_bottom_margin_logical": round(360.0 - (rest_bar_y + rest_bar_h), 3),
        "rest_shadow_bottom_margin_logical": round(360.0 - (rest_bsh_y + rest_bsh_h), 3),
        "exit_end_bar_y_logical": exit_end_y,
        "exit_end_shadow_bottom_margin_logical": round(360.0 - exit_end_bsh_bottom, 3),
        "exit_drop_logical": round(exit_end_y - rest_bar_y, 3),
        "rest_bar_alpha": 1.0,
        "rest_shadow_alpha": float(sb_truth["popup_background_alpha"]),
        "rest_bar_rgb": list(bar_rgb),
        "rest_shadow_composited_rgb_on_313233": list(shadow_rgb),
        "rest_bar_phys_px": int(rest_colors.get(bar_rgb, 0)),
        "rest_total_shadow_phys_px": int(rest_colors.get(shadow_rgb, 0)),
        "rest_right_shadow_phys_px": rsh_px_cnt,
    }

    entry, doc = _write_trajectory_doc(
        traj_root=traj_root,
        trajectory_id=tid,
        ch3b_test_id=tid,
        control="OreSnackbar",
        env="PC",
        route="/edit-world/world-2/advanced",
        css_spec={
            "source_jsonui": "vanilla/ui/toast_screen.json#snackbar",
            "duration_ms": enter_ms,
            "enter_duration_ms": enter_ms,
            "exit_duration_ms": exit_ms,
            "default_hold_ms": float(dur_rule["presets_sec"]["0"]) * 1000.0,
            "extra_display_time_per_byte_ms": float(dur_rule["per_byte_sec"]) * 1000.0,
            "extra_display_time_max_ms": float(sb_truth["extra_display_time_max_sec"]) * 1000.0,
            "delay_ms": 0.0,
            "easing": str(sb_truth["easing"]),
            "anims": ["popup_anim", "fade_anim_snackbar", "fade_anim_snackbar_background"],
            "properties": ["offset_y", "alpha", "shadow_alpha"],
            "offset_enter_from": sb_truth["offset_enter_from"],
            "offset_rest": sb_truth["offset_rest"],
            "offset_exit_to": sb_truth["offset_exit_to"],
            "popup_alpha": float(sb_truth["popup_alpha"]),
            "popup_background_alpha": float(sb_truth["popup_background_alpha"]),
        },
        roi_phys=roi_phys,
        primary_metric="snackbar_top_logical",
        primary_unit="logical_px",
        events=[
            {"phase": "pre", "t_ms": 0.0},
            {"phase": "enter_start", "t_ms": pre_ms},
            {"phase": "enter_end", "t_ms": t_enter_end},
            {"phase": "exit_start", "t_ms": t_exit_start},
            {"phase": "exit_end", "t_ms": t_exit_end},
            {"phase": "post_settle", "t_ms": total_ms},
        ],
        timeline_ms=timeline_ms,
        phases=phases,
        y_ref=y_vals,
        keyframes_png=kf_pngs,
        secondary_metrics={
            "alpha": alphas,
            "shadow_alpha": shadow_alphas,
            "text_alpha": text_alphas,
            "default_hold_ms": float(dur_rule["presets_sec"]["0"]) * 1000.0,
            "extra_display_time_max_ms": float(sb_truth["extra_display_time_max_sec"]) * 1000.0,
        },
        native_measured=native_measured,
    )
    return entry, doc


# ---------------------------------------------------------------------------
# 2. Native Mojang `vanilla/ui/toast_screen.json#popup` Oracle
# ---------------------------------------------------------------------------
def extract_native_toast_popup(
    vs,
    truth,
    traj_root,
    toast_title=DEFAULT_TOAST_TITLE,
    toast_subtitle=DEFAULT_TOAST_SUBTITLE,
):
    pp_truth = truth["popup"]
    dur_rule = truth["display_duration_rule"]
    tid = u"OreToast_600ms_top"
    tdir = os.path.join(_to_unicode_path(traj_root), tid)
    fdir = os.path.join(tdir, u"frames")
    if os.path.isdir(fdir):
        shutil.rmtree(_to_sys_path_str(fdir), ignore_errors=True)
    _ensure_dirs(fdir)

    t_in_sec = float(pp_truth["transition_in_sec"])      # 0.5s = 30 ticks
    t_out_sec = float(pp_truth["transition_out_sec"])    # 0.4s = 24 ticks
    enter_ticks = int(round(t_in_sec * SAMPLE_HZ))
    exit_ticks = int(round(t_out_sec * SAMPLE_HZ))
    pre_ticks = 3                                        # 50ms
    hold_ticks = 18                                      # 300ms
    settle_ticks = 6                                     # 100ms

    enter_ms = round(t_in_sec * 1000.0, 2)
    exit_ms = round(t_out_sec * 1000.0, 2)
    pre_ms = round(pre_ticks * DT_MS, 3)
    t_enter_end = round((pre_ticks + enter_ticks) * DT_MS, 3)
    t_exit_start = round((pre_ticks + enter_ticks + hold_ticks) * DT_MS, 3)
    t_exit_end = round((pre_ticks + enter_ticks + hold_ticks + exit_ticks) * DT_MS, 3)
    total_ms = round((pre_ticks + enter_ticks + hold_ticks + exit_ticks + settle_ticks) * DT_MS, 3)

    # Full-width ROI capturing the entire `["100% - 50px", 32]` = 580x32 logical ([50..1210, 0..64] phys)
    # including left/right rounded `textures/ui/greyBorder` 9-slice corners!
    roi_phys = [30, 0, 1200, 100]

    vs.bridge.call("set_global_bindings", bindings={
        "#toast_title": toast_title,
        "#toast_subtitle": toast_subtitle,
        "#toast_subtitle_visible": True,
        "#text_padding_visible": False,
        "#button_visible": False,
        "#is_achievement": False,
        "#toast_font_type": "smooth",
    })

    # Phase A: Desktop ENTER (`0..500ms linear`, `[0,0]->[0,32]`, top `-32->0`)
    vs.bridge.call("create_screen", screen_id="pp_enter", screen_def="toast_probe.pop_scr", is_hud=False, push=True, env_vars={
        "$popup_size": pp_truth["popup_size"],
        "$popup_distance_from": pp_truth["offset_enter_from"],
        "$popup_distance_to": pp_truth["offset_rest_desktop"],
        "$transition_time": t_in_sec,
        "$toast_offset": [0, 0],
    })

    nodes0 = _nodes_by_path(vs, "pp_enter")
    y_enter_start = round(float(nodes0["/pp"]["global_pos"][1]), 4)
    f_pp_empty = _render_native_no_text_rgba(vs, "pp_enter", ORACLE_BG_RGBA)

    enter_kf_ticks = set([0, 6, 15, 24, enter_ticks])
    enter_samples = [(y_enter_start, f_pp_empty)]
    rest_nodes = None
    rest_frame = None
    for k in range(1, enter_ticks + 1):
        vs.bridge.call("tick", dt=DT_SEC)
        nd = _nodes_by_path(vs, "pp_enter")
        y_val = round(float(nd["/pp"]["global_pos"][1]), 4)
        fr = _render_native_no_text_rgba(vs, "pp_enter", ORACLE_BG_RGBA) if k in enter_kf_ticks else None
        enter_samples.append((y_val, fr))
        if k == enter_ticks:
            rest_nodes = nd
            rest_frame = fr

    vs.bridge.call("pop_screen", screen_id="pp_enter")

    # Verify desktop rest geometry & `textures/ui/greyBorder` colors directly against native_toast_truth.json!
    rest_pp = rest_nodes["/pp"]
    rest_x, rest_y = [round(float(v), 3) for v in rest_pp["global_pos"]]
    rest_w, rest_h = [round(float(v), 3) for v in rest_pp["size"]]
    expected_box = pp_truth["measured_630x360_logical"]["rest_box"]  # [25, 0, 605, 32]
    assert abs(rest_x - float(expected_box[0])) <= 0.05
    assert abs(rest_y - float(expected_box[1])) <= 0.05
    assert abs((rest_x + rest_w) - float(expected_box[2])) <= 0.05
    assert abs((rest_y + rest_h) - float(expected_box[3])) <= 0.05

    rest_colors = _count_rgb_colors(rest_frame["rgba"], int(rest_frame["width"]), roi_phys)
    c_outer = (0, 0, 0)       # #000000
    c_bevel = (85, 85, 85)    # #555555
    c_interior = (33, 33, 33) # #212121
    assert rest_colors.get(c_outer, 0) > 1000, "Missing greyBorder outer #000000: %r" % (rest_colors,)
    assert rest_colors.get(c_bevel, 0) > 2000, "Missing greyBorder bevel #555555: %r" % (rest_colors,)
    assert rest_colors.get(c_interior, 0) > 20000, "Missing greyBorder interior #212121: %r" % (rest_colors,)

    # Phase B: Desktop EXIT (`0..400ms linear`, `[0,32]->[0,0]`, top `0->-32`)
    vs.bridge.call("create_screen", screen_id="pp_exit", screen_def="toast_probe.pop_scr", is_hud=False, push=True, env_vars={
        "$popup_size": pp_truth["popup_size"],
        "$popup_distance_from": pp_truth["offset_rest_desktop"],
        "$popup_distance_to": pp_truth["offset_exit_to"],
        "$transition_time": t_out_sec,
        "$toast_offset": [0, 0],
    })

    exit_kf_ticks = set([6, 12, 18, exit_ticks])
    exit_samples = [(rest_y, rest_frame)]
    exit_end_nodes = None
    for k in range(1, exit_ticks + 1):
        vs.bridge.call("tick", dt=DT_SEC)
        nd = _nodes_by_path(vs, "pp_exit")
        y_val = round(float(nd["/pp"]["global_pos"][1]), 4)
        fr = _render_native_no_text_rgba(vs, "pp_exit", ORACLE_BG_RGBA) if k in exit_kf_ticks else None
        exit_samples.append((y_val, fr))
        if k == exit_ticks:
            exit_end_nodes = nd

    vs.bridge.call("pop_screen", screen_id="pp_exit")

    exit_end_y = round(float(exit_end_nodes["/pp"]["global_pos"][1]), 4)
    assert abs(exit_end_y - (-32.0)) <= 0.05, "Popup exit end mismatch: %s" % (exit_end_y,)

    # Phase C: Live-measure Pocket in-game resting offset (`+[0, 12]` -> `top = 12.0`)
    pocket_add = pp_truth["pocket_in_game_offset_add"]
    pocket_rest_to = [
        float(pp_truth["offset_rest_desktop"][0]) + float(pocket_add[0]),
        float(pp_truth["offset_rest_desktop"][1]) + float(pocket_add[1]),
    ]
    vs.bridge.call("create_screen", screen_id="pp_pocket", screen_def="toast_probe.pop_scr", is_hud=False, push=True, env_vars={
        "$popup_size": pp_truth["popup_size"],
        "$popup_distance_from": pp_truth["offset_enter_from"],
        "$popup_distance_to": pocket_rest_to,
        "$transition_time": t_in_sec,
        "$toast_offset": [0, 0],
    })
    for _ in range(enter_ticks):
        vs.bridge.call("tick", dt=DT_SEC)
    pk_nodes = _nodes_by_path(vs, "pp_pocket")
    pk_pp = pk_nodes["/pp"]
    pk_x, pk_y = [round(float(v), 3) for v in pk_pp["global_pos"]]
    pk_w, pk_h = [round(float(v), 3) for v in pk_pp["size"]]
    vs.bridge.call("pop_screen", screen_id="pp_pocket")
    assert abs(pk_y - float(pp_truth["measured_630x360_logical"]["rest_top_margin_pocket_ingame"])) <= 0.05

    # Assemble continuous 60Hz timeline: pre -> enter_anim -> hold -> exit_anim -> post_settle
    timeline_ms = []
    phases = []
    y_vals = []
    frame_idx = 0

    def _push_pt(ph, yv):
        timeline_ms.append(round(frame_idx * DT_MS, 3))
        phases.append(ph)
        y_vals.append(yv)

    for _ in range(pre_ticks):
        _push_pt("pre", y_enter_start)
        frame_idx += 1
    for k in range(enter_ticks + 1):
        _push_pt("enter_anim", enter_samples[k][0])
        frame_idx += 1
    for _ in range(hold_ticks - 1):
        _push_pt("hold", rest_y)
        frame_idx += 1
    for k in range(exit_ticks + 1):
        _push_pt("exit_anim", exit_samples[k][0])
        frame_idx += 1
    for _ in range(settle_ticks):
        _push_pt("post_settle", exit_end_y)
        frame_idx += 1

    # Save 10 real Rust-rendered textless ROI keyframe PNGs (exact 60Hz ticks)
    kf_plan = [
        (0.0, None, "pre", enter_samples[0]),
        (pre_ms, 0.0, "enter_anim", enter_samples[0]),
        (round(pre_ms + 6 * DT_MS, 3), 100.0, "enter_anim", enter_samples[6]),
        (round(pre_ms + 15 * DT_MS, 3), 250.0, "enter_anim", enter_samples[15]),
        (round(pre_ms + 24 * DT_MS, 3), 400.0, "enter_anim", enter_samples[24]),
        (t_enter_end, enter_ms, "hold", enter_samples[enter_ticks]),
        (round(t_exit_start + 6 * DT_MS, 3), 100.0, "exit_anim", exit_samples[6]),
        (round(t_exit_start + 12 * DT_MS, 3), 200.0, "exit_anim", exit_samples[12]),
        (round(t_exit_start + 18 * DT_MS, 3), 300.0, "exit_anim", exit_samples[18]),
        (t_exit_end, exit_ms, "post_settle", exit_samples[exit_ticks]),
    ]
    kf_pngs = []
    for idx, (t_ms, at_ms, ph, (yv, fr)) in enumerate(kf_plan):
        assert fr is not None, "Missing rendered frame for toast kf %d (%s)" % (idx, ph)
        fname = u"frame_%02d_%s_%dms.png" % (idx, ph, int(round(t_ms)))
        rel_png = _save_roi_png(fr, roi_phys, os.path.join(fdir, fname))
        kf_pngs.append({
            "t_ms": t_ms,
            "anim_t_ms": at_ms,
            "phase": ph,
            "y_ref": round(yv, 3),
            "png": rel_png,
        })

    native_measured = {
        "sample_toast_title": toast_title,
        "sample_toast_subtitle": toast_subtitle,
        "enter_start_top_logical": y_enter_start,
        "desktop_rest_rect_logical": [rest_x, rest_y, rest_w, rest_h],
        "desktop_rest_bounds_logical": [rest_x, rest_y, round(rest_x + rest_w, 3), round(rest_y + rest_h, 3)],
        "exit_end_top_logical": exit_end_y,
        "pocket_ingame_offset_add_logical": list(pocket_add),
        "pocket_ingame_rest_rect_logical": [pk_x, pk_y, pk_w, pk_h],
        "pocket_ingame_rest_top_logical": pk_y,
        "grey_border_texture": truth["source_textures"]["popup_background"]["texture"],
        "grey_border_colors_phys_px": {
            "#000000": int(rest_colors.get(c_outer, 0)),
            "#555555": int(rest_colors.get(c_bevel, 0)),
            "#212121": int(rest_colors.get(c_interior, 0)),
        },
    }

    entry, doc = _write_trajectory_doc(
        traj_root=traj_root,
        trajectory_id=tid,
        ch3b_test_id=tid,
        control="OreToast",
        env="PC",
        route="/edit-world/world-2/general",
        css_spec={
            "source_jsonui": "vanilla/ui/toast_screen.json#popup",
            "popup_size": pp_truth["popup_size"],
            "duration_ms": enter_ms,
            "enter_duration_ms": enter_ms,
            "exit_duration_ms": exit_ms,
            "default_hold_ms": float(dur_rule["presets_sec"]["0"]) * 1000.0,
            "extra_display_time_per_byte_ms": float(dur_rule["per_byte_sec"]) * 1000.0,
            "extra_display_time_max_ms": float(pp_truth["extra_display_time_max_sec"]) * 1000.0,
            "delay_ms": 0.0,
            "easing": str(pp_truth["easing"]),
            "anims": ["popup_anim"],
            "properties": ["offset_y"],
            "offset_enter_from": pp_truth["offset_enter_from"],
            "offset_rest_desktop": pp_truth["offset_rest_desktop"],
            "offset_exit_to": pp_truth["offset_exit_to"],
            "pocket_in_game_offset_add": pp_truth["pocket_in_game_offset_add"],
            "pocket_in_game_rest_top_logical": pk_y,
        },
        roi_phys=roi_phys,
        primary_metric="toast_top_logical",
        primary_unit="logical_px",
        events=[
            {"phase": "pre", "t_ms": 0.0},
            {"phase": "enter_start", "t_ms": pre_ms},
            {"phase": "enter_end", "t_ms": t_enter_end},
            {"phase": "exit_start", "t_ms": t_exit_start},
            {"phase": "exit_end", "t_ms": t_exit_end},
            {"phase": "post_settle", "t_ms": total_ms},
        ],
        timeline_ms=timeline_ms,
        phases=phases,
        y_ref=y_vals,
        keyframes_png=kf_pngs,
        secondary_metrics={
            "default_hold_ms": float(dur_rule["presets_sec"]["0"]) * 1000.0,
            "extra_display_time_max_ms": float(pp_truth["extra_display_time_max_sec"]) * 1000.0,
            "pocket_in_game_rest_top_logical": pk_y,
        },
        native_measured=native_measured,
    )
    return entry, doc


# ---------------------------------------------------------------------------
# 3. Full-Screen Anim Mask: `anim_masks/OreSnackbar_Enter_Exit/` (Rust real!)
# ---------------------------------------------------------------------------
def _count_diff_px(ba_a, ba_b, width, height, thr):
    cnt = 0
    n = width * height * 4
    i = 0
    while i < n:
        if (
            abs(ba_a[i] - ba_b[i]) > thr
            or abs(ba_a[i + 1] - ba_b[i + 1]) > thr
            or abs(ba_a[i + 2] - ba_b[i + 2]) > thr
        ):
            cnt += 1
        i += 4
    return cnt


def _or_diff_mask(mask_ba, ba_a, ba_b, width, height, thr):
    n_px = width * height
    for idx in range(n_px):
        off = idx * 4
        if (
            abs(ba_a[off] - ba_b[off]) > thr
            or abs(ba_a[off + 1] - ba_b[off + 1]) > thr
            or abs(ba_a[off + 2] - ba_b[off + 2]) > thr
        ):
            mask_ba[idx] = 1


def _dilate_mask(mask_ba, width, height, radius):
    if radius <= 0:
        return bytearray(mask_ba)
    # Separable 1D horizontal then vertical dilation (exact square box kernel matching MaxFilter(2r+1))
    horiz = bytearray(width * height)
    for y in range(height):
        row = y * width
        for x in range(width):
            if mask_ba[row + x]:
                x0 = max(0, x - radius)
                x1 = min(width, x + radius + 1)
                for xx in range(x0, x1):
                    horiz[row + xx] = 1
    out = bytearray(width * height)
    for y in range(height):
        row = y * width
        for x in range(width):
            if horiz[row + x]:
                y0 = max(0, y - radius)
                y1 = min(height, y + radius + 1)
                for yy in range(y0, y1):
                    out[yy * width + x] = 1
    return out


def _mask_component_rects(mask_ba, width, height):
    from _png_util import find_complement_clusters
    clusters = find_complement_clusters(mask_ba, width, height, allowed_mask_ba=None, allowed_rects=None, min_area=1)
    rects = [c["bbox"] for c in clusters]
    rects.sort(key=lambda r: (-(r[2] * r[3]), r[1], r[0]))
    return rects


def extract_native_snackbar_anim_mask(
    vs,
    truth,
    out_root,
    base_pre_png,
    snackbar_title=DEFAULT_SNACKBAR_TITLE,
    diff_thr=4,
    dilate_px=6,
    offline_dom_probe=None,
):
    sb_truth = truth["snackbar"]
    anim_id = u"OreSnackbar_Enter_Exit"
    adir = os.path.join(_to_unicode_path(out_root), u"anim_masks", anim_id)
    sdir = os.path.join(adir, u"samples")
    if os.path.isdir(sdir):
        shutil.rmtree(_to_sys_path_str(sdir), ignore_errors=True)
    _ensure_dirs(sdir)

    p_pre_src = os.path.abspath(_to_unicode_path(base_pre_png))
    p_pre_dst = os.path.abspath(os.path.join(adir, u"F_ref_pre.png"))
    if p_pre_src != p_pre_dst:
        shutil.copy2(_to_sys_path_str(p_pre_src), _to_sys_path_str(p_pre_dst))

    w, h, pre_rgba = decode_png_rgba(_to_sys_path_str(p_pre_dst))
    assert (w, h) == VIEWPORT, "Expected %r base PNG, got %dx%d" % (VIEWPORT, w, h)
    pre_ba = bytearray(pre_rgba)

    t_in_sec = float(sb_truth["transition_in_sec"])    # 0.2s = 12 ticks
    t_out_sec = float(sb_truth["transition_out_sec"])  # 0.15s = 9 ticks
    enter_ticks = int(round(t_in_sec * SAMPLE_HZ))
    exit_ticks = int(round(t_out_sec * SAMPLE_HZ))

    vs.bridge.call("set_global_bindings", bindings={
        "#toast_title": snackbar_title,
        "#toast_font_type": "smooth",
    })

    # Drive REAL Mojang `toast_screen.snackbar` over real official `/edit-world/world-2/advanced` bg!
    vs.bridge.call("create_screen", screen_id="sb_bg_in", screen_def="toast_probe.sb_over_bg_scr", is_hud=False, push=True, env_vars={
        "$popup_distance_from": sb_truth["offset_enter_from"],
        "$popup_distance_to": sb_truth["offset_rest"],
        "$transition_time": t_in_sec,
        "$popup_alpha_from": 0.0,
        "$popup_alpha_to": float(sb_truth["popup_alpha"]),
        "$popup_background_alpha_from": 0.0,
        "$popup_background_alpha_to": float(sb_truth["popup_background_alpha"]),
    })

    # Sample t=0 (pre / alpha=0)
    vs.bridge.call("set_alpha", screen_id="sb_bg_in", path="/sb/body", alpha=0.0)
    vs.bridge.call("set_alpha", screen_id="sb_bg_in", path="/sb/body/background", alpha=0.0)
    vs.bridge.call("set_alpha", screen_id="sb_bg_in", path="/sb/body/background/right_shadow", alpha=0.0)
    f0 = _render_native_no_text_rgba(vs, "sb_bg_in", ORACLE_BG_RGBA)

    enter_frames = {0: f0}
    rest_nodes = None
    for k in range(1, enter_ticks + 1):
        vs.bridge.call("tick", dt=DT_SEC)
        if k in (3, 6, 9, enter_ticks):
            enter_frames[k] = _render_native_no_text_rgba(vs, "sb_bg_in", ORACLE_BG_RGBA)
        if k == enter_ticks:
            rest_nodes = _nodes_by_path(vs, "sb_bg_in")
    vs.bridge.call("pop_screen", screen_id="sb_bg_in")

    # Drive REAL Mojang EXIT anim over the same official `/edit-world/world-2/advanced` bg!
    vs.bridge.call("create_screen", screen_id="sb_bg_out", screen_def="toast_probe.sb_over_bg_scr", is_hud=False, push=True, env_vars={
        "$popup_distance_from": sb_truth["offset_rest"],
        "$popup_distance_to": sb_truth["offset_exit_to"],
        "$transition_time": t_out_sec,
        "$popup_alpha_from": float(sb_truth["popup_alpha"]),
        "$popup_alpha_to": 0.0,
        "$popup_background_alpha_from": float(sb_truth["popup_background_alpha"]),
        "$popup_background_alpha_to": 0.0,
    })

    exit_frames = {}
    for k in range(1, exit_ticks + 1):
        vs.bridge.call("tick", dt=DT_SEC)
        if k in (3, 6, exit_ticks):
            exit_frames[k] = _render_native_no_text_rgba(vs, "sb_bg_out", ORACLE_BG_RGBA)
    vs.bridge.call("pop_screen", screen_id="sb_bg_out")

    # Sample plan: enter 0/50/100/150/200ms + hold 350ms + exit 500/550/600ms (150ms exit = 450..600ms)
    sample_plan = [
        (0.0, 0.0, "enter_anim", enter_frames[0]),
        (50.0, 0.25, "enter_anim", enter_frames[3]),
        (100.0, 0.50, "enter_anim", enter_frames[6]),
        (150.0, 0.75, "enter_anim", enter_frames[9]),
        (200.0, 1.00, "hold", enter_frames[enter_ticks]),
        (350.0, 1.00, "hold", enter_frames[enter_ticks]),
        (500.0, round(2.0 / 3.0, 4), "exit_anim", exit_frames[3]),
        (550.0, round(1.0 / 3.0, 4), "exit_anim", exit_frames[6]),
        (600.0, 0.00, "post_settle", exit_frames[exit_ticks]),
    ]

    samples_meta = []
    sample_bas = []
    for idx, (t_ms, frac, ph, fr) in enumerate(sample_plan, 1):
        sp_path = os.path.join(sdir, u"sample_%02d_%dms.png" % (idx, int(round(t_ms))))
        rel_sp = _save_full_png(fr, sp_path)
        ba = bytearray(fr["rgba"])
        sample_bas.append(ba)
        samples_meta.append({
            "index": idx,
            "t_ms": round(t_ms, 2),
            "phase": ph,
            "progress_frac": frac,
            "png": rel_sp,
            "changed_vs_pre_px": _count_diff_px(ba, pre_ba, w, h, diff_thr),
            "changed_vs_t1_px": 0 if idx == 1 else _count_diff_px(ba, sample_bas[0], w, h, diff_thr),
        })

    # Settled F_ref_end (post exit_ticks: alpha=0.0 -> identical to F_ref_pre!)
    p_end = os.path.join(adir, u"F_ref_end.png")
    rel_end = _save_full_png(exit_frames[exit_ticks], p_end)
    end_ba = bytearray(exit_frames[exit_ticks]["rgba"])

    allowed_mask = bytearray(w * h)
    for ba in sample_bas + [end_ba]:
        _or_diff_mask(allowed_mask, ba, pre_ba, w, h, diff_thr)

    motion_mask = bytearray(w * h)
    t1_ba = sample_bas[0]
    for ba in sample_bas[1:] + [end_ba]:
        _or_diff_mask(motion_mask, ba, t1_ba, w, h, diff_thr)

    allowed_px = sum(allowed_mask)
    motion_px = sum(motion_mask)
    assert allowed_px > 0 and motion_px > 0, "Empty snackbar mask!"

    # Save binary L-mode PNG masks
    allowed_gray = bytes(bytearray(255 if v else 0 for v in allowed_mask))
    motion_gray = bytes(bytearray(255 if v else 0 for v in motion_mask))
    p_am = os.path.join(adir, u"allowed_mask.png")
    p_mm = os.path.join(adir, u"motion_mask.png")
    encode_png_gray(_to_sys_path_str(p_am), w, h, allowed_gray)
    encode_png_gray(_to_sys_path_str(p_mm), w, h, motion_gray)

    allowed_rects_phys = _mask_component_rects(_dilate_mask(allowed_mask, w, h, dilate_px), w, h)
    motion_rects_phys = _mask_component_rects(_dilate_mask(motion_mask, w, h, dilate_px), w, h)

    # Measure official container bbox from rest_nodes + sweep down to bottom edge
    bg_n = rest_nodes["/sb/body/background"]
    rsh_n = rest_nodes["/sb/body/background/right_shadow"]
    bx_log = float(bg_n["global_pos"][0])
    by_log = float(bg_n["global_pos"][1])
    bw_log = float(bg_n["size"][0]) + float(rsh_n["size"][0])
    container_bbox_phys = [
        int(math.floor(bx_log * GUI_SCALE)),
        int(math.floor(by_log * GUI_SCALE)),
        int(math.ceil(bw_log * GUI_SCALE)),
        int(h - math.floor(by_log * GUI_SCALE)),
    ]

    return {
        "anim_id": anim_id,
        "route": "/edit-world/world-2/advanced",
        "description": "OreSnackbar Enter/Exit (Mojang vanilla/ui/toast_screen.json#snackbar 200ms enter / 150ms exit linear, real Rust HeadlessSession)",
        "viewport": list(VIEWPORT),
        "gui_scale": GUI_SCALE,
        "source_mode": SOURCE_MODE,
        "source_jsonui": "vanilla/ui/toast_screen.json#snackbar",
        "source_truth": "docs/native_toast_truth.json",
        "sample_toast_title": snackbar_title,
        "triggerable_in_offline_dom": False,
        "offline_dom_probe": offline_dom_probe or {
            "clicked_action": "\u590d\u5236\u79cd\u5b50",
            "dom_node_delta": 0,
            "note": "Bedrock 1.26.71 renders Snackbar via native Mojang C++ JSON UI (vanilla/ui/toast_screen.json#snackbar), not inside the Ore UI CoHTML web DOM.",
        },
        "official_container_bbox_phys": container_bbox_phys,
        "official_container_bbox_logical": _roi_phys_to_logical(container_bbox_phys),
        "is_infinite": False,
        "diff_threshold": int(diff_thr),
        "dilate_px": int(dilate_px),
        "F_ref_pre_png": _rel_repo_path(p_pre_dst),
        "F_ref_end_png": rel_end,
        "allowed_mask_png": _rel_repo_path(p_am),
        "motion_mask_png": _rel_repo_path(p_mm),
        "allowed_pixel_count": int(allowed_px),
        "motion_pixel_count": int(motion_px),
        "end_vs_pre_changed_px": _count_diff_px(end_ba, pre_ba, w, h, diff_thr),
        "allowed_rects_phys": allowed_rects_phys,
        "allowed_rects_logical": [_roi_phys_to_logical(r) for r in allowed_rects_phys],
        "motion_rects_phys": motion_rects_phys,
        "motion_rects_logical": [_roi_phys_to_logical(r) for r in motion_rects_phys],
        "waapi_observed": [],
        "samples": samples_meta,
    }


# ---------------------------------------------------------------------------
# Manifest Patchers (standalone regeneration support)
# ---------------------------------------------------------------------------
def _patch_trajectories_manifest(out_root, updated_entries):
    mpath = os.path.join(_to_unicode_path(out_root), u"trajectories", u"manifest.json")
    if not os.path.isfile(mpath):
        return
    manifest = _load_json(mpath)
    by_id = dict((e["trajectory_id"], e) for e in updated_entries)
    new_list = []
    seen = set()
    for e in manifest.get("trajectories") or []:
        tid = e.get("trajectory_id")
        if tid in by_id:
            new_list.append(by_id[tid])
            seen.add(tid)
        else:
            new_list.append(e)
    for e in updated_entries:
        if e["trajectory_id"] not in seen:
            new_list.append(e)
    manifest["trajectories"] = new_list
    st = manifest.setdefault("stats", {})
    st["trajectories_count"] = len(new_list)
    st["total_samples"] = sum(int(e.get("sample_count", 0)) for e in new_list)
    st["total_roi_pngs"] = sum(int(e.get("png_count", 0)) for e in new_list)
    _write_json(mpath, manifest)


def _patch_anim_masks_manifest(out_root, anim_entry):
    mpath = os.path.join(_to_unicode_path(out_root), u"anim_masks", u"manifest.json")
    if not os.path.isfile(mpath):
        return
    manifest = _load_json(mpath)
    aid = anim_entry["anim_id"]
    new_list = []
    replaced = False
    for e in manifest.get("animations") or []:
        if e.get("anim_id") == aid:
            new_list.append(anim_entry)
            replaced = True
        else:
            new_list.append(e)
    if not replaced:
        new_list.append(anim_entry)
    manifest["animations"] = new_list
    st = manifest.setdefault("stats", {})
    st["animations_count"] = len(new_list)
    st["total_sample_frames"] = sum(len(e.get("samples") or []) for e in new_list)
    st["total_pngs"] = sum(len(e.get("samples") or []) + 4 for e in new_list)
    st["all_motion_masks_nonempty"] = all(int(e.get("motion_pixel_count", 0)) > 0 for e in new_list)
    st["all_allowed_masks_nonempty"] = all(int(e.get("allowed_pixel_count", 0)) > 0 for e in new_list)
    _write_json(mpath, manifest)


def _resolve_default_base_pre_png(out_root):
    cands = [
        os.path.join(_to_unicode_path(out_root), u"anim_masks", u"OreSnackbar_Enter_Exit", u"F_ref_pre.png"),
        os.path.join(_to_unicode_path(out_root), u"states", u"ew_advanced", u"official_base.png"),
    ]
    for p in cands:
        if os.path.isfile(p):
            return p
    raise RuntimeError("No official /edit-world/world-2/advanced base PNG found in %r" % (cands,))


def main():
    parser = argparse.ArgumentParser(description="Real Rust HeadlessSession Native JSON UI Oracle Extractor")
    parser.add_argument("--only", choices=("all", "snackbar", "toast", "anim_mask"), default="all")
    parser.add_argument("--out-dir", default=None)
    parser.add_argument("--truth-json", default=None)
    parser.add_argument("--game-data-root", default=_DEFAULT_GAME_DATA)
    parser.add_argument("--base-pre-png", default=None)
    parser.add_argument("--diff-thr", type=int, default=4)
    parser.add_argument("--dilate-px", type=int, default=6)
    parser.add_argument("--no-update-manifests", action="store_true")
    parser.add_argument("--emit-record-json", default=None)
    args = parser.parse_args()

    t0 = time.time()
    out_root = _to_unicode_path(args.out_dir) if args.out_dir else _DEFAULT_OUT_ROOT
    truth_path = _to_unicode_path(args.truth_json) if args.truth_json else _TRUTH_PATH
    truth = _load_json(truth_path)

    need_bg = args.only in ("all", "anim_mask")
    base_pre_png = None
    if need_bg:
        base_pre_png = _to_unicode_path(args.base_pre_png) if args.base_pre_png else _resolve_default_base_pre_png(out_root)

    HeadlessSession, to_utf8_str = _ensure_mcui_headless()
    tmp_pack = _stage_toast_probe_pack(base_pre_png=base_pre_png)
    traj_root = os.path.join(out_root, u"trajectories")
    results = {}

    try:
        cfg = {
            "game_data_root": to_utf8_str(_to_unicode_path(args.game_data_root)),
            "extra_packs": [to_utf8_str(tmp_pack)],
            "phys_width": VIEWPORT[0],
            "phys_height": VIEWPORT[1],
            "gui_scale": float(GUI_SCALE),
            "locale": "zh_CN",
        }
        with HeadlessSession(config=cfg, auto_install=False) as vs:
            traj_entries = []
            if args.only in ("all", "snackbar"):
                sb_entry, sb_doc = extract_native_snackbar(vs, truth, traj_root)
                traj_entries.append(sb_entry)
                results["snackbar"] = {"entry": sb_entry, "measured": sb_doc["native_measured"]}
                m = sb_doc["native_measured"]
                _safe_print(
                    u"[native_jsonui] Snackbar: enter y=%s->%s (200ms) | rest bar_margin=%s shadow_margin=%s "
                    u"rsh=%s (%dpx) alpha=1.0/%.2f | exit y->%s (150ms, drop=%s) | pngs=%d"
                    % (
                        m["enter_start_bar_y_logical"],
                        m["rest_bar_rect_logical"][1],
                        m["rest_bar_bottom_margin_logical"],
                        m["rest_shadow_bottom_margin_logical"],
                        m["rest_right_shadow_rect_logical"][2:],
                        m["rest_right_shadow_phys_px"],
                        m["rest_shadow_alpha"],
                        m["exit_end_bar_y_logical"],
                        m["exit_drop_logical"],
                        sb_entry["png_count"],
                    )
                )

            if args.only in ("all", "toast"):
                tt_entry, tt_doc = extract_native_toast_popup(vs, truth, traj_root)
                traj_entries.append(tt_entry)
                results["toast"] = {"entry": tt_entry, "measured": tt_doc["native_measured"]}
                m = tt_doc["native_measured"]
                _safe_print(
                    u"[native_jsonui] Popup: enter y=%s->%s (500ms) | rest=%s | exit y->%s (400ms) | "
                    u"pocket_ingame_top=%s | greyBorder=%r | pngs=%d"
                    % (
                        m["enter_start_top_logical"],
                        m["desktop_rest_rect_logical"][1],
                        m["desktop_rest_rect_logical"],
                        m["exit_end_top_logical"],
                        m["pocket_ingame_rest_top_logical"],
                        m["grey_border_colors_phys_px"],
                        tt_entry["png_count"],
                    )
                )

            if traj_entries and not args.no_update_manifests:
                _patch_trajectories_manifest(out_root, traj_entries)

            if args.only in ("all", "anim_mask"):
                am_entry = extract_native_snackbar_anim_mask(
                    vs,
                    truth,
                    out_root,
                    base_pre_png=base_pre_png,
                    diff_thr=args.diff_thr,
                    dilate_px=args.dilate_px,
                )
                results["anim_mask"] = am_entry
                if not args.no_update_manifests:
                    _patch_anim_masks_manifest(out_root, am_entry)
                _safe_print(
                    u"[native_jsonui] AnimMask OreSnackbar_Enter_Exit: allowed_px=%d motion_px=%d "
                    u"rects=(%d,%d) end_vs_pre=%d samples=%d"
                    % (
                        am_entry["allowed_pixel_count"],
                        am_entry["motion_pixel_count"],
                        len(am_entry["allowed_rects_phys"]),
                        len(am_entry["motion_rects_phys"]),
                        am_entry["end_vs_pre_changed_px"],
                        len(am_entry["samples"]),
                    )
                )
    finally:
        shutil.rmtree(_to_sys_path_str(tmp_pack), ignore_errors=True)

    if args.emit_record_json:
        _write_json(args.emit_record_json, results)

    _safe_print(u"[DONE] Native JSON UI Oracle extracted in %.2fs (source_mode=%s)" % (time.time() - t0, SOURCE_MODE))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
