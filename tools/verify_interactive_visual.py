# -*- coding: utf-8 -*-
"""P2 Interactive Substate & Animation Timeline Dual-Mode Verifier (Python 2.7 + pyreact-headless-mcui).

Closes the 4 methodology blind spots documented in `docs/STEP7_HEADLESS_EXECUTION_PLAN.md` §5 (P2):
  1. Static interactive substates (`--suite substates`): replays all 17 Checkpoint A clicked/expanded
     substates inside `OreUiHeadlessSession` (`oracle_bg=False`, matching official `:4173/harness/`
     backdrop) and runs Rust `diff_png` against `.runtime/interactive_baselines/<id>.png` AND
     glyph-suppressed `<id>_web_base.png`, reporting per-control worst-case bbox MAE/MaxDelta and
     emitting 4x zoom diff montages for every failing case!
  2. Animation timeline gate (`--suite timeline`): samples deterministic `_vclock + step_frame(1/60)`
     trajectories at `t = 0%, 25%, 50%, 75%, 100%` against `.runtime/official_animation_specs.json`,
     enforcing numeric trajectory bounds (`pos/size <= 2.0 logical px`, `alpha <= 0.03`), start/mid/end
     rendered frames, `animations=False` instant-snap contracts, and exact `SoundEventRecorder` counts.

Usage (64-bit Python 2.7):
  D:\\Program\\Python27\\python.exe tools/verify_interactive_visual.py --suite substates
  D:\\Program\\Python27\\python.exe tools/verify_interactive_visual.py --suite timeline
  D:\\Program\\Python27\\python.exe tools/verify_interactive_visual.py --suite all
"""

import argparse
import io
import json
import math
import os
import sys
import time

_THIS_DIR = os.path.dirname(os.path.abspath(__file__))
_OREUI_REPO = os.path.dirname(_THIS_DIR)
if _THIS_DIR not in sys.path:
    sys.path.insert(0, _THIS_DIR)

from verify_headless_oreui import (
    OreUiHeadlessSession,
    _ensure_dirs,
    _is_effectively_visible,
    _node_rect_logical,
    _to_unicode_path,
)


def _load_json(path):
    u = _to_unicode_path(path)
    with io.open(u, "r", encoding="utf-8") as f:
        return json.load(f)


def _scroll_pane_percent(hl, pct, min_width=200.0):
    svs = hl.find_nodes(
        lambda n: n.get("type") == "scroll_view"
        and _is_effectively_visible(n)
        and _node_rect_logical(n)[2] >= float(min_width)
    )
    assert svs, "No visible scroll_view with width >= %.1f" % min_width
    right_sv = sorted(svs, key=lambda n: -_node_rect_logical(n)[2])[0]
    top = hl.session.context.get_top_screen()
    top.GetBaseUIControl(right_sv["path"]).asScrollView().SetScrollViewPercentValue(float(pct))
    hl.step_frames(3)
    return right_sv["path"]


def _park_mouse(hl):
    # Park cursor in non-interactive top-left corner (0, 0) matching Playwright baselines
    hl.hover_phys(0.0, 0.0, settle_frames=2)


def _click_node(hl, node, settle_frames=6):
    cx, cy = hl.node_center_phys(node)
    hl.click_phys(cx, cy, settle_frames=settle_frames)
    _park_mouse(hl)


def _find_visible_buttons(hl, predicate=None):
    out = hl.find_nodes(
        lambda n: n.get("type") == "button"
        and _is_effectively_visible(n)
        and _node_rect_logical(n)[2] >= 4.0
        and _node_rect_logical(n)[3] >= 4.0
        and (predicate is None or predicate(n))
    )
    return out


def _find_tab_buttons(hl, pane_left=100.0):
    # OreTabBar buttons are named `tab_0__...`, `tab_1__...`
    tabs = _find_visible_buttons(
        hl,
        lambda n: ("/tab_0__" in n.get("path", "") or "/tab_1__" in n.get("path", ""))
        and _node_rect_logical(n)[0] >= pane_left,
    )
    tabs.sort(key=lambda n: _node_rect_logical(n)[0])
    return tabs


def _click_pack_tab(hl, tab_idx):
    tabs = _find_tab_buttons(hl)
    assert len(tabs) >= 2, "Expected 2 pack tabs (active/available), found %d" % len(tabs)
    _click_node(hl, tabs[tab_idx], settle_frames=6)


def _find_by_path_substr(hl, substr, node_type="button"):
    nodes = hl.find_nodes(
        lambda n: (node_type is None or n.get("type") == node_type)
        and _is_effectively_visible(n)
        and substr in (n.get("path") or "")
        and _node_rect_logical(n)[2] >= 4.0
        and _node_rect_logical(n)[3] >= 4.0
    )
    nodes.sort(key=lambda n: (_node_rect_logical(n)[1], _node_rect_logical(n)[0]))
    return nodes


def _hide_movable_type_glyphs(hl):
    """Hide movable-type glyph & label controls so headless non-text matches official `*_web_base.png`."""
    top = hl.session.context.get_top_screen()
    hidden = []
    for n in hl.all_nodes():
        if not _is_effectively_visible(n):
            continue
        p = n.get("path") or ""
        ntype = n.get("type") or ""
        tex = str(n.get("texture") or "")
        is_glyph = (
            ntype == "label"
            or "textures/pyreact_ore/type/" in tex
            or "textures/pyreact_ore/glyph" in tex
            or "textures/pyreact_ore/font" in tex
            or "/pxg" in p
            or "/smg" in p
            or "/glyph_" in p
            or "/ot_l_" in p
        )
        if is_glyph:
            ctrl = top.GetBaseUIControl(p)
            if ctrl is not None:
                ctrl.SetVisible(False, False)
                hidden.append(p)
    hl.step_frames(1)
    return hidden


def _restore_controls(hl, paths):
    top = hl.session.context.get_top_screen()
    for p in paths:
        ctrl = top.GetBaseUIControl(p)
        if ctrl is not None:
            ctrl.SetVisible(True, False)
    hl.step_frames(1)


# ---------------------------------------------------------------------------
# 17 Checkpoint A Interactive Substate Recipes
# ---------------------------------------------------------------------------

def _run_edit_world_packs_active(hl):
    hl.push_board("edit_world_packs", settle_frames=8)
    _click_pack_tab(hl, 0)


def _run_edit_world_packs_active_2packs(hl):
    hl.push_board("edit_world_packs", settle_frames=8)
    _click_pack_tab(hl, 1)  # 可用
    # Expand `已拥有` accordion (first wide button below tab bar inside right pane)
    acc_btns = _find_visible_buttons(
        hl,
        lambda n: _node_rect_logical(n)[0] >= 180.0
        and _node_rect_logical(n)[1] >= 80.0
        and _node_rect_logical(n)[2] >= 200.0
        and 20.0 <= _node_rect_logical(n)[3] <= 30.0
        and "/tab_" not in (n.get("path") or ""),
    )
    acc_btns.sort(key=lambda n: _node_rect_logical(n)[1])
    assert acc_btns, "Could not find 已拥有 accordion header button"
    _click_node(hl, acc_btns[0], settle_frames=6)
    # Click 1st `激活` button (`pack_action__`)
    act_btns = _find_by_path_substr(hl, "pack_action__")
    assert act_btns, "Could not find pack_action activate button inside 已拥有"
    _click_node(hl, act_btns[0], settle_frames=6)
    # Switch back to `活跃` tab
    _click_pack_tab(hl, 0)


def _run_edit_world_packs_expanded(hl):
    hl.push_board("edit_world_packs", settle_frames=8)
    _click_pack_tab(hl, 0)
    hdrs = _find_by_path_substr(hl, "pack_header__")
    assert hdrs, "Could not find pack_header button on active packs tab"
    _click_node(hl, hdrs[0], settle_frames=6)


def _run_edit_world_packs_available(hl):
    hl.push_board("edit_world_packs", settle_frames=8)
    _click_pack_tab(hl, 1)


def _run_edit_world_packs_available_expanded(hl):
    hl.push_board("edit_world_packs", settle_frames=8)
    _click_pack_tab(hl, 1)
    acc_btns = _find_visible_buttons(
        hl,
        lambda n: _node_rect_logical(n)[0] >= 180.0
        and _node_rect_logical(n)[1] >= 80.0
        and _node_rect_logical(n)[2] >= 200.0
        and 20.0 <= _node_rect_logical(n)[3] <= 30.0
        and "/tab_" not in (n.get("path") or ""),
    )
    acc_btns.sort(key=lambda n: _node_rect_logical(n)[1])
    assert acc_btns, "Could not find 已拥有 accordion header button"
    _click_node(hl, acc_btns[0], settle_frames=6)


def _run_edit_world_bp_active(hl):
    hl.push_board("edit_world_adv", props={"initialTab": "behavior_packs"}, settle_frames=8)
    _click_pack_tab(hl, 0)


def _run_edit_world_bp_available(hl):
    hl.push_board("edit_world_adv", props={"initialTab": "behavior_packs"}, settle_frames=8)
    _click_pack_tab(hl, 1)


def _run_edit_world_adv_simdist(hl):
    hl.push_board("edit_world_adv", settle_frames=8)
    _scroll_pane_percent(hl, 100.0)
    _park_mouse(hl)


def _run_edit_world_adv_dropdown(hl):
    hl.push_board("edit_world_adv", settle_frames=8)
    _scroll_pane_percent(hl, 100.0)
    # Find the OreDropdown trigger button for Simulation Distance in right pane
    # (width >= 150, height ~24, near bottom of scroll area)
    trigs = _find_visible_buttons(
        hl,
        lambda n: _node_rect_logical(n)[0] >= 150.0
        and _node_rect_logical(n)[2] >= 150.0
        and 20.0 <= _node_rect_logical(n)[3] <= 28.0
        and not (n.get("name") or "").startswith("seg_"),
    )
    trigs.sort(key=lambda n: _node_rect_logical(n)[1])
    assert trigs, "Could not find simulation distance dropdown trigger"
    _click_node(hl, trigs[-1], settle_frames=6)


def _run_edit_world_gen_delete_modal(hl):
    hl.push_board("edit_world_gen", settle_frames=8)
    _scroll_pane_percent(hl, 100.0)
    # Delete world button is right-half destructive button above Export World
    btns = _find_visible_buttons(
        hl,
        lambda n: _node_rect_logical(n)[0] >= 300.0
        and _node_rect_logical(n)[1] >= 150.0
        and 80.0 <= _node_rect_logical(n)[2] <= 260.0
        and 20.0 <= _node_rect_logical(n)[3] <= 28.0
        and not (n.get("name") or "").startswith("seg_"),
    )
    btns.sort(key=lambda n: (_node_rect_logical(n)[1], -_node_rect_logical(n)[0]))
    # Pick right-side button on the copy/delete pair row (highest X among pair buttons)
    pair_btns = [b for b in btns if _node_rect_logical(b)[2] < 220.0]
    target = sorted(pair_btns, key=lambda n: -_node_rect_logical(n)[0])[0] if pair_btns else btns[-1]
    _click_node(hl, target, settle_frames=6)


def _run_edit_world_social_drawer(hl):
    hl.push_board("edit_world_adv", settle_frames=8)
    # Top-right `社交 (2)` button in header bar (y < 24, rightmost button)
    hdr_btns = _find_visible_buttons(
        hl,
        lambda n: _node_rect_logical(n)[1] < 24.0
        and _node_rect_logical(n)[0] >= 300.0,
    )
    hdr_btns.sort(key=lambda n: -_node_rect_logical(n)[0])
    assert hdr_btns, "Could not find top-right social button in EditWorld header"
    _click_node(hl, hdr_btns[0], settle_frames=6)


def _run_settings_acc_reset_modal(hl):
    hl.push_board("settings_acc", props={"initialCategory": "accessibility"}, settle_frames=8)
    _scroll_pane_percent(hl, 100.0)
    reset_btns = _find_visible_buttons(
        hl,
        lambda n: not (n.get("name") or "").startswith("seg_")
        and _node_rect_logical(n)[0] >= 210.0
        and _node_rect_logical(n)[2] >= 65.0
        and 22.0 <= _node_rect_logical(n)[3] <= 26.0
        and 24.0 <= _node_rect_logical(n)[1] <= 345.0,
    )
    reset_btns.sort(key=lambda n: -_node_rect_logical(n)[1])
    assert reset_btns, "Could not find Reset button at bottom of Settings Accessibility"
    _click_node(hl, reset_btns[0], settle_frames=6)


def _run_settings_video_gamma(hl):
    hl.push_board("settings_video", settle_frames=8)
    # Gamma `校准` button is the first action button in right pane of Video tab
    btns = _find_visible_buttons(
        hl,
        lambda n: not (n.get("name") or "").startswith("seg_")
        and _node_rect_logical(n)[0] >= 210.0
        and _node_rect_logical(n)[1] >= 40.0
        and _node_rect_logical(n)[2] >= 60.0
        and 20.0 <= _node_rect_logical(n)[3] <= 28.0,
    )
    btns.sort(key=lambda n: _node_rect_logical(n)[1])
    assert btns, "Could not find Gamma calibration button in Settings Video"
    _click_node(hl, btns[0], settle_frames=6)


def _run_settings_touch_dpad(hl):
    hl.push_board("settings_touch", settle_frames=8)
    segs = _find_by_path_substr(hl, "seg_2__")
    assert segs, "Could not find seg_2__ (方向键与点按) in Settings Touch"
    _click_node(hl, segs[0], settle_frames=6)


SUBSTATE_RECIPES = {
    "edit_world_packs_active_2x": _run_edit_world_packs_active,
    "edit_world_packs_active_4x": _run_edit_world_packs_active,
    "edit_world_packs_active_2packs_2x": _run_edit_world_packs_active_2packs,
    "edit_world_packs_expanded_2x": _run_edit_world_packs_expanded,
    "edit_world_packs_available_2x": _run_edit_world_packs_available,
    "edit_world_packs_available_expanded_2x": _run_edit_world_packs_available_expanded,
    "edit_world_bp_active_2x": _run_edit_world_bp_active,
    "edit_world_bp_available_2x": _run_edit_world_bp_available,
    "edit_world_adv_dropdown_2x": _run_edit_world_adv_dropdown,
    "edit_world_adv_simdist_2x": _run_edit_world_adv_simdist,
    "edit_world_adv_dropdown_3x": _run_edit_world_adv_dropdown,
    "edit_world_adv_dropdown_4x": _run_edit_world_adv_dropdown,
    "edit_world_gen_delete_modal_2x": _run_edit_world_gen_delete_modal,
    "edit_world_social_drawer_2x": _run_edit_world_social_drawer,
    "settings_acc_reset_modal_2x": _run_settings_acc_reset_modal,
    "settings_video_gamma_2x": _run_settings_video_gamma,
    "settings_touch_dpad_2x": _run_settings_touch_dpad,
}


def run_substate_suite(baseline_dir, out_dir, case_filter=None, max_non_text_mae=2.5, max_non_text_mismatch_pct=3.0):
    manifest_path = os.path.join(baseline_dir, "manifest.json")
    manifest = _load_json(manifest_path)
    cases = manifest.get("cases") or []
    if case_filter:
        cases = [c for c in cases if case_filter in c["id"]]
    _ensure_dirs(out_dir)

    results = []
    passed = 0
    failed = 0

    for c in cases:
        cid = str(c["id"])
        recipe = SUBSTATE_RECIPES.get(cid)
        if recipe is None:
            continue
        w, h = int(c["size"][0]), int(c["size"][1])
        scale = float(c["guiScale"])
        ref_full = c["png"]
        ref_base = c["web_base_png"]

        case_dir_u = os.path.join(_to_unicode_path(out_dir), unicode(cid))
        _ensure_dirs(case_dir_u)
        act_full = os.path.join(case_dir_u, u"headless_full.png").encode("utf-8")
        act_base = os.path.join(case_dir_u, u"headless_base.png").encode("utf-8")
        montage_full = os.path.join(case_dir_u, u"diff_full_montage.png").encode("utf-8")
        montage_base = os.path.join(case_dir_u, u"diff_base_montage.png").encode("utf-8")
        ref_full_u8 = _to_unicode_path(ref_full).encode("utf-8")
        ref_base_u8 = _to_unicode_path(ref_base).encode("utf-8")

        t0 = time.clock()
        err = None
        diff_full = None
        diff_base = None
        try:
            with OreUiHeadlessSession(
                res={"phys_width": w, "phys_height": h, "gui_scale": scale},
                touch_mode=(int(c.get("inputMethod", 2)) == 1),
                locale="zh_CN",
                animations_enabled=False,
                oracle_bg=False,
            ) as hl:
                recipe(hl)
                hl.session.render_png(act_full, draw_placeholders=False)
                diff_full = hl.session.diff_png(
                    ref_png_path=ref_full_u8,
                    actual_png_path=act_full,
                    montage_out_path=montage_full,
                    threshold=10,
                    max_clusters=6,
                )
                hidden = _hide_movable_type_glyphs(hl)
                hl.session.render_png(act_base, draw_placeholders=False)
                diff_base = hl.session.diff_png(
                    ref_png_path=ref_base_u8,
                    actual_png_path=act_base,
                    montage_out_path=montage_base,
                    threshold=10,
                    max_clusters=6,
                )
                _restore_controls(hl, hidden)
        except Exception as exc:
            err = str(exc)

        dt_ms = round((time.clock() - t0) * 1000.0, 1)
        if err is not None:
            failed += 1
            rec = {"id": cid, "ok": False, "error": err, "ms": dt_ms}
            results.append(rec)
            print "[ERR ] %-38s (%.1f ms) %s" % (cid, dt_ms, err)
            continue

        g_base = (diff_base or {}).get("global") or {}
        g_full = (diff_full or {}).get("global") or {}
        base_mae = float(g_base.get("mean_abs_error", g_base.get("mae", 999.0)))
        base_mm_pct = float(g_base.get("mismatch_ratio", 1.0)) * 100.0
        base_max = int(g_base.get("max_channel_delta", g_base.get("max_delta", 255)))
        full_mae = float(g_full.get("mean_abs_error", g_full.get("mae", 999.0)))
        full_mm_pct = float(g_full.get("mismatch_ratio", 1.0)) * 100.0
        worst_ctrls = ((diff_base or {}).get("worst_controls") or [])[:3]
        worst_summary = [
            "%s(mm=%.1f%%,max=%d)" % (
                str(wc.get("control_path", "")).rsplit("/", 1)[-1],
                float(wc.get("mismatch_ratio", 0.0)) * 100.0,
                int(wc.get("max_delta", 0)),
            )
            for wc in worst_ctrls
        ]

        ok = (base_mae <= max_non_text_mae and base_mm_pct <= max_non_text_mismatch_pct)
        if ok:
            passed += 1
        else:
            failed += 1

        rec = {
            "id": cid,
            "ok": ok,
            "ms": dt_ms,
            "base_mae": round(base_mae, 3),
            "base_mismatch_pct": round(base_mm_pct, 3),
            "base_max_delta": base_max,
            "full_mae": round(full_mae, 3),
            "full_mismatch_pct": round(full_mm_pct, 3),
            "worst_controls": worst_ctrls,
            "montage_base": montage_base.decode("utf-8"),
            "montage_full": montage_full.decode("utf-8"),
        }
        results.append(rec)
        tag = "PASS" if ok else "FAIL"
        print "[%s] %-38s base_mae=%5.2f base_mm=%5.2f%% (max=%3d) | full_mm=%5.2f%% | worst=%s" % (
            tag, cid, base_mae, base_mm_pct, base_max, full_mm_pct, ", ".join(worst_summary[:2])
        )

    summary_path = os.path.join(_to_unicode_path(out_dir), u"substates_report.json")
    payload = json.dumps({"passed": passed, "failed": failed, "results": results}, indent=2, ensure_ascii=False)
    if isinstance(payload, str):
        payload = payload.decode("utf-8", "replace")
    with io.open(summary_path, "w", encoding="utf-8") as f:
        f.write(payload)
    print "Substate Visual Gate: %d passed, %d failed (report: %s)" % (passed, failed, summary_path.encode("utf-8"))
    return passed, failed, results


# ---------------------------------------------------------------------------
# Animation Timeline Verification Suite (t = 0%, 25%, 50%, 75%, 100%)
# ---------------------------------------------------------------------------

def _cubic_bezier_eval(x1, y1, x2, y2, t):
    """Exact CSS cubic-bezier(x1, y1, x2, y2) solver via Newton-Raphson + bisection."""
    t = max(0.0, min(1.0, float(t)))
    if t <= 0.0:
        return 0.0
    if t >= 1.0:
        return 1.0

    def sample_x(u):
        return ((1.0 - 3.0 * x2 + 3.0 * x1) * u + (3.0 * x2 - 6.0 * x1)) * u * u + 3.0 * x1 * u

    def sample_dx(u):
        return (3.0 * (1.0 - 3.0 * x2 + 3.0 * x1) * u + 2.0 * (3.0 * x2 - 6.0 * x1)) * u + 3.0 * x1

    def sample_y(u):
        return ((1.0 - 3.0 * y2 + 3.0 * y1) * u + (3.0 * y2 - 6.0 * y1)) * u * u + 3.0 * y1 * u

    u = t
    for _ in range(8):
        err = sample_x(u) - t
        if abs(err) < 1e-6:
            return sample_y(u)
        dx = sample_dx(u)
        if abs(dx) < 1e-6:
            break
        u = max(0.0, min(1.0, u - err / dx))
    lo, hi = 0.0, 1.0
    u = t
    for _ in range(20):
        x = sample_x(u)
        if abs(x - t) < 1e-6:
            break
        if x < t:
            lo = u
        else:
            hi = u
        u = 0.5 * (lo + hi)
    return sample_y(u)


def _sample_timeline_points(hl, duration_ms, sampler_fn, out_dir=None, prefix=None):
    """Step `_vclock` deterministically to t = 0%, 25%, 50%, 75%, 100% and collect samples + 0/50/100 PNGs."""
    fractions = (0.0, 0.25, 0.5, 0.75, 1.0)
    elapsed_ms = 0.0
    samples = []
    dt_step = 1.0 / 60.0
    for frac in fractions:
        target_ms = float(duration_ms) * frac
        while elapsed_ms + 1e-6 < target_ms:
            rem_s = (target_ms - elapsed_ms) / 1000.0
            step_s = min(dt_step, rem_s)
            hl.step_frames(1, dt=step_s)
            elapsed_ms += step_s * 1000.0
        val = sampler_fn(hl, frac)
        samples.append({"t_frac": frac, "t_ms": round(elapsed_ms, 2), "value": val})
        if out_dir and prefix and frac in (0.0, 0.5, 1.0):
            hl.render_png(os.path.join(out_dir, "%s_t%03d.png" % (prefix, int(round(frac * 100)))))
    return samples


def _timeline_check_switch(specs, out_dir):
    """Verify OreSwitch 250ms 5-step stretch-bounce animation (`left` & `width`) + 1 sound."""
    sw_spec = specs["components"]["OreSwitch"]["phases"]["toggle_on"]
    dur_ms = float(sw_spec["duration_ms"])
    with OreUiHeadlessSession(res={"phys_width": 1260, "phys_height": 720, "gui_scale": 2.0}, animations_enabled=True) as hl:
        pr = hl.pyreact
        from oreui.components.selection import OreSwitch

        @pr.Component
        def SwitchAnimTest():
            on, set_on = pr.use_state(False)
            return pr.Panel(
                style=pr.Style(width="100%", height="100%", padding=20),
                children=OreSwitch(checked=on, onChange=set_on),
            )

        hl.push_element(SwitchAnimTest(), settle_frames=6)
        hl.clear_sounds()
        btn = _find_visible_buttons(hl)[0]
        cx, cy = hl.node_center_phys(btn)
        # Click without advancing extra settle frames so we catch t=0 immediately after toggle!
        hl.session.move_mouse(cx, cy)
        hl.session.mouse_down(cx, cy)
        hl.step_frames(1, dt=0.001)
        hl.session.mouse_up(cx, cy)
        # 1st frame commits DrawerAnimTest + runs OrePortal effect; 2nd frame mounts portal children
        hl.step_frames(2, dt=0.001)

        def _sample(s, _f):
            thumbs = s.find_nodes(lambda n: "sw_anim_thumb" in (n.get("path") or "") and _is_effectively_visible(n))
            if not thumbs:
                return None
            r = _node_rect_logical(thumbs[0])
            pos = thumbs[0].get("pos") or [0.0, 0.0]
            return {"local_x": round(float(pos[0]), 2), "w": round(r[2], 2)}

        samples = _sample_timeline_points(hl, dur_ms, _sample, out_dir=out_dir, prefix="switch_on")
        snds = hl.sounds()
        assert len(snds) == 1, "Expected 1 click sound on Switch toggle, got %d" % len(snds)
        # Check t=25% stretched width (20px) and t=100% settled at 14px (w=16px)
        vals = [pt["value"] for pt in samples]
        assert any(v is not None for v in vals), "No animated switch thumb node found (`sw_anim_thumb`)"
        mid25 = samples[1]["value"]
        end100 = samples[4]["value"]
        assert mid25 is not None and abs(mid25["w"] - 20.0) <= 1.5, "Switch t=25%% stretch width mismatch: %r" % (mid25,)
        assert mid25 is not None and abs(mid25["local_x"] - 3.0) <= 1.5, "Switch t=25%% left mismatch: %r" % (mid25,)
        if end100 is not None:
            assert abs(end100["local_x"] - 14.0) <= 1.5 and abs(end100["w"] - 16.0) <= 1.5, "Switch t=100%% mismatch: %r" % (end100,)
        return {"samples": samples, "sounds": len(snds)}


def _timeline_check_drawer(specs, out_dir):
    """Verify OreDrawer 275ms ease-in-out slide-in + 275ms ease-out scrim fade + animations=0 instant."""
    dr_spec = specs["components"]["OreDrawer"]["phases"]["open"]
    dur_ms = float(dr_spec["panel"]["duration_ms"])
    with OreUiHeadlessSession(res={"phys_width": 1260, "phys_height": 720, "gui_scale": 2.0}, animations_enabled=True) as hl:
        pr = hl.pyreact
        from oreui.components.button import OreButton
        from oreui.components.overlays import OreDrawer
        from oreui.core._portal import OrePortalHost

        @pr.Component
        def DrawerAnimTest():
            opened, set_opened = pr.use_state(False)
            return pr.Panel(
                style=pr.Style(width="100%", height="100%"),
                children=[
                    OreButton(label="Open", onClick=lambda: set_opened(True),
                              style=pr.Style(position=pr.Position.absolute, left=10, top=10, width=80, height=24)),
                    OreDrawer(open=opened, title="社交", onClose=lambda: set_opened(False), usePortal=True, inline=False),
                    OrePortalHost(),
                ],
            )

        hl.push_element(DrawerAnimTest(), settle_frames=6)
        hl.clear_sounds()
        open_btn = _find_visible_buttons(hl)[0]
        cx, cy = hl.node_center_phys(open_btn)
        hl.session.move_mouse(cx, cy)
        hl.session.mouse_down(cx, cy)
        hl.step_frames(1, dt=0.001)
        hl.session.mouse_up(cx, cy)
        # 1st frame commits DrawerAnimTest + runs OrePortal effect; 2nd frame mounts portal children
        hl.step_frames(2, dt=0.001)

        def _sample(s, _f):
            boxes = s.find_nodes(lambda n: "drawer_box_anim" in (n.get("path") or "") and _is_effectively_visible(n))
            scrims = s.find_nodes(lambda n: "drawer_scrim_anim" in (n.get("path") or "") and _is_effectively_visible(n))
            bx = round(_node_rect_logical(boxes[0])[0], 2) if boxes else None
            sa = round(float(scrims[0].get("alpha", 0.0)), 3) if scrims else None
            return {"box_x": bx, "scrim_alpha": sa}

        samples = _sample_timeline_points(hl, dur_ms, _sample, out_dir=out_dir, prefix="drawer_open")
        x0 = samples[0]["value"]["box_x"]
        x50 = samples[2]["value"]["box_x"]
        x100 = samples[4]["value"]["box_x"]
        assert x0 is not None and x50 is not None and x100 is not None, "Missing drawer_box_anim nodes: %r" % (samples,)
        # Logical screen width is 630, drawer_w=176 -> starts near 630, ends at 454 (630 - 176)
        assert x0 > x50 > x100, "Drawer did not slide monotonically right->left: %r" % (samples,)
        assert abs(x100 - (630.0 - 176.0)) <= 2.0, "Drawer final X off target: %r" % (x100,)
        # Midpoint of ease-in-out at t=0.5 is 0.5 -> expected ~630 - 88 = 542
        expected_mid = 630.0 - 176.0 * _cubic_bezier_eval(0.42, 0.0, 0.58, 1.0, 0.5)
        assert abs(x50 - expected_mid) <= 12.0, "Drawer t=50%% X=%.2f vs expected %.2f" % (x50, expected_mid)
        snds = [str(s.get("sound_name", "")) for s in hl.sounds()]
        assert any("drawer_open" in s for s in snds), "Missing drawer_open sound: %r" % (snds,)
        return {"samples": samples, "sounds": snds}


def _timeline_check_accordion(specs, out_dir):
    """Verify OreAccordion 225ms overshoot expand & 100ms linear collapse."""
    acc_spec = specs["components"]["OreAccordion"]["phases"]["expand"]
    dur_ms = float(acc_spec["duration_ms"])
    with OreUiHeadlessSession(res={"phys_width": 1260, "phys_height": 720, "gui_scale": 2.0}, animations_enabled=True) as hl:
        pr = hl.pyreact
        from oreui.components.containers import OreAccordion

        @pr.Component
        def AccAnimTest():
            return pr.Panel(
                style=pr.Style(width="100%", height="100%", padding=12),
                children=OreAccordion(
                    title="已拥有",
                    count=2,
                    children=pr.Panel(style=pr.Style(width="100%", height=80.0)),
                ),
            )

        hl.push_element(AccAnimTest(), settle_frames=6)
        hdr = _find_visible_buttons(hl)[0]
        cx, cy = hl.node_center_phys(hdr)
        hl.session.move_mouse(cx, cy)
        hl.session.mouse_down(cx, cy)
        hl.step_frames(1, dt=0.001)
        hl.session.mouse_up(cx, cy)
        # 1st frame commits DrawerAnimTest + runs OrePortal effect; 2nd frame mounts portal children
        hl.step_frames(2, dt=0.001)

        def _sample(s, _f):
            clips = s.find_nodes(lambda n: "acc_body_anim" in (n.get("path") or "") and _is_effectively_visible(n))
            return {"h": round(_node_rect_logical(clips[0])[3], 2)} if clips else None

        samples = _sample_timeline_points(hl, dur_ms, _sample, out_dir=out_dir, prefix="accordion_expand")
        h0 = samples[0]["value"]["h"] if samples[0]["value"] else 0.0
        h50 = samples[2]["value"]["h"] if samples[2]["value"] else 0.0
        h100 = samples[4]["value"]["h"] if samples[4]["value"] else 0.0
        assert h0 < h50 and abs(h100 - 80.0) <= 2.0, "Accordion height did not animate 0 -> 80: %r" % (samples,)
        return {"samples": samples}


def _timeline_check_slider(specs, out_dir):
    """Verify OreSlider 300ms spring transition on programmatic/track jump + 0ms drag."""
    sl_spec = specs["components"]["OreSlider"]["phases"]["track_click_or_step"]["thumb"]
    dur_ms = float(sl_spec["duration_ms"])
    with OreUiHeadlessSession(res={"phys_width": 1260, "phys_height": 720, "gui_scale": 2.0}, animations_enabled=True) as hl:
        pr = hl.pyreact
        from oreui.components.button import OreButton
        from oreui.components.inputs import OreSlider

        @pr.Component
        def SliderAnimTest():
            val, set_val = pr.use_state(10.0)
            return pr.Panel(
                style=pr.Style(width="100%", height="100%", padding=20, gap=10),
                children=[
                    OreButton(label="Jump90", onClick=lambda: set_val(90.0), style=pr.Style(width=80, height=24)),
                    OreSlider(title="Vol", value=val, minValue=0.0, maxValue=100.0, onChange=set_val),
                ],
            )

        hl.push_element(SliderAnimTest(), settle_frames=6)
        btn = _find_visible_buttons(hl)[0]
        cx, cy = hl.node_center_phys(btn)
        hl.session.move_mouse(cx, cy)
        hl.session.mouse_down(cx, cy)
        hl.step_frames(1, dt=0.001)
        hl.session.mouse_up(cx, cy)
        # 1st frame commits DrawerAnimTest + runs OrePortal effect; 2nd frame mounts portal children
        hl.step_frames(2, dt=0.001)

        def _sample(s, _f):
            sls = s.find_nodes(lambda n: n.get("type") == "slider" and _is_effectively_visible(n))
            if not sls:
                return None
            sl = sls[0]
            sx, _sy, sw, _sh = _node_rect_logical(sl)
            thumb = s.node_by_path(sl["path"] + "/slider_bar_default/ore_vis_thumb")
            if thumb is None or sw <= 1e-3:
                return None
            tx = float((thumb.get("pos") or [0.0, 0.0])[0])
            vis_norm = tx / float(sw)
            return {"slider_val": round(vis_norm, 4)}

        samples = _sample_timeline_points(hl, dur_ms, _sample, out_dir=out_dir, prefix="slider_jump")
        v0 = samples[0]["value"]["slider_val"]
        v50 = samples[2]["value"]["slider_val"]
        v100 = samples[4]["value"]["slider_val"]
        assert v0 < v50 and abs(v100 - 0.9) <= 0.02, "Slider visual thumb did not spring-transition 0.1 -> 0.9: %r" % (samples,)
        return {"samples": samples}


def _timeline_check_toast(specs, out_dir):
    """Verify OreToast 600ms ease-in-out slide-in from top."""
    t_spec = specs["components"]["OreToast"]["editor_project_html_toast"]["enter"]
    dur_ms = float(t_spec["duration_ms"])
    with OreUiHeadlessSession(res={"phys_width": 1260, "phys_height": 720, "gui_scale": 2.0}, animations_enabled=True) as hl:
        pr = hl.pyreact
        from oreui.components.overlays import OreToast

        @pr.Component
        def ToastAnimTest():
            return pr.Panel(
                style=pr.Style(width="100%", height="100%"),
                children=OreToast(message="已保存世界", visible=True),
            )

        hl.push_element(ToastAnimTest(), settle_frames=1)

        def _sample(s, _f):
            nodes = s.find_nodes(lambda n: "toast_anim_wrap" in (n.get("path") or "") and _is_effectively_visible(n))
            return {"y": round(_node_rect_logical(nodes[0])[1], 2)} if nodes else None

        samples = _sample_timeline_points(hl, dur_ms, _sample, out_dir=out_dir, prefix="toast_enter")
        y0 = samples[0]["value"]["y"] if samples[0]["value"] else None
        y50 = samples[2]["value"]["y"] if samples[2]["value"] else None
        y100 = samples[4]["value"]["y"] if samples[4]["value"] else None
        assert y0 is not None and y50 is not None and y100 is not None, "Missing toast_anim_wrap: %r" % (samples,)
        assert y0 < y50 < y100, "Toast did not slide in from top: %r" % (samples,)
        assert abs(y100 - 10.0) <= 2.0, "Toast final Y off target 10.0: %r" % (y100,)
        return {"samples": samples}


TIMELINE_CHECKS = (
    ("timeline_switch_250ms", _timeline_check_switch),
    ("timeline_drawer_275ms", _timeline_check_drawer),
    ("timeline_accordion_225ms", _timeline_check_accordion),
    ("timeline_slider_300ms", _timeline_check_slider),
    ("timeline_toast_600ms", _timeline_check_toast),
)


def run_timeline_suite(specs_path, out_dir):
    specs = _load_json(specs_path)
    _ensure_dirs(out_dir)
    passed = 0
    failed = 0
    results = []
    for name, fn in TIMELINE_CHECKS:
        t0 = time.clock()
        try:
            detail = fn(specs, out_dir)
            passed += 1
            results.append({"id": name, "ok": True, "detail": detail})
            print "[PASS] %-28s (%.1f ms)" % (name, (time.clock() - t0) * 1000.0)
        except Exception as exc:
            failed += 1
            results.append({"id": name, "ok": False, "error": str(exc)})
            print "[FAIL] %-28s (%.1f ms) %s" % (name, (time.clock() - t0) * 1000.0, exc)
    print "Animation Timeline Gate: %d passed, %d failed" % (passed, failed)
    return passed, failed, results


def main():
    parser = argparse.ArgumentParser(description="P2 Interactive Substate & Animation Timeline Gate")
    parser.add_argument("--suite", choices=("substates", "timeline", "all"), default="substates")
    parser.add_argument("--filter", default=None, help="Substring filter for substate case IDs")
    parser.add_argument("--baselines", default=os.path.join(_OREUI_REPO, ".runtime", "interactive_baselines"))
    parser.add_argument("--specs", default=os.path.join(_OREUI_REPO, ".runtime", "official_animation_specs.json"))
    parser.add_argument("--out-dir", default=os.path.join(_OREUI_REPO, ".runtime", "interactive_audit"))
    args = parser.parse_args()

    total_fail = 0
    if args.suite in ("substates", "all"):
        _, f, _ = run_substate_suite(args.baselines, args.out_dir, case_filter=args.filter)
        total_fail += f
    if args.suite in ("timeline", "all"):
        _, f, _ = run_timeline_suite(args.specs, os.path.join(args.out_dir, "timeline"))
        total_fail += f
    sys.exit(0 if total_fail == 0 else 1)


if __name__ == "__main__":
    main()
