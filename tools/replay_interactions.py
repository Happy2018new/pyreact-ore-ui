# -*- coding: utf-8 -*-
"""Replay discovered physical pointer probes with the Python 2.7 headless UI.

New probes compare unscaled, textless ROIs. --legacy instead delegates the old
hover_pressed manifests (including synthetic and disabled scenes) to Ch4.
"""
from __future__ import unicode_literals

import argparse
import os
import struct
import sys
import zlib
from collections import OrderedDict

from _png_util import crop_rgba, decode_png_rgba, find_complement_clusters
from interaction_trace import expected_states, trace_target
from verify_closed_loop import (
    _profile_canvas_masks, _ORACLE_DIR, _OREUI_REPO, _load_json,
    _setup_checkpoint_a_state, _write_json,
)
from verify_control_fsm import _render_no_text_zero_tick, _run_hover_pressed_manifest
from verify_headless_oreui import OreUiHeadlessSession, _ensure_dirs, _to_unicode_path


_RGB_THRESHOLD = 10


def _write_png(path, width, height, rgba):
    """Write unfiltered 8-bit RGBA rows without a Python 2 Pillow dependency."""
    def chunk(kind, payload):
        crc = zlib.crc32(kind + payload) & 0xffffffff
        return struct.pack(">I", len(payload)) + kind + payload + struct.pack(">I", crc)

    stride = width * 4
    rows = b"".join(b"\0" + rgba[i:i + stride] for i in xrange(0, len(rgba), stride))
    with open(path, "wb") as stream:
        stream.write(b"\x89PNG\r\n\x1a\n")
        stream.write(chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0)))
        stream.write(chunk(b"IDAT", zlib.compress(rows)))
        stream.write(chunk(b"IEND", b""))


def _compare(frame, row, prefix):
    x, y, width, height = row["roi_phys"]
    if (frame["width"], frame["height"]) != tuple(row["viewport"]):
        raise ValueError("Headless frame does not match requested viewport")
    actual_w, actual_h, actual = crop_rgba(
        frame["rgba"], frame["width"], frame["height"], x, y, width, height
    )
    ref_w, ref_h, reference = decode_png_rgba(row["reference_png"])
    if (actual_w, actual_h) != (width, height) or (ref_w, ref_h) != (width, height):
        raise ValueError("ROI %dx%d, headless %dx%d, reference %dx%d" % (
            width, height, actual_w, actual_h, ref_w, ref_h,
        ))

    base_sid = row.get("screen_id") or ""
    if base_sid.startswith("touch__"):
        base_sid = base_sid[len("touch__"):]
    allow_rects = [m["rect_phys"] for m in _profile_canvas_masks(base_sid, row["viewport"], row["gui_scale"])]

    count = width * height
    min_area = max(4, int(round(row["gui_scale"] ** 2)))
    mask = bytearray(count)
    diff = bytearray(b"\x00\x00\x00\xff" * count)
    raw = 0
    excluded = 0
    if actual != reference:
        a, b = bytearray(actual), bytearray(reference)
        for pos in xrange(count):
            offset = pos * 4
            if a[offset:offset + 4] == b[offset:offset + 4]:
                continue
            raw += 1
            # Mark every differing pixel, including excluded canvas pixels in blue.
            if allow_rects:
                gx = x + (pos % width)
                gy = y + (pos // width)
                masked = False
                for rx, ry, rw, rh in allow_rects:
                    if rx <= gx < rx + rw and ry <= gy < ry + rh:
                        masked = True
                        break
                if masked:
                    excluded += 1
                    diff[offset + 2] = 255
                    continue
            # Red: above Ch4 RGB threshold. Yellow: finer RGBA differences.
            diff[offset] = 255
            if any(abs(a[j] - b[j]) > _RGB_THRESHOLD for j in xrange(offset, offset + 3)):
                mask[pos] = 1
            else:
                diff[offset + 1] = 255

    mismatch = sum(mask)
    clusters = find_complement_clusters(mask, width, height, min_area=1) if mismatch else []
    largest = clusters[0]["area"] if clusters else 0
    _write_png(prefix + "_actual.png", width, height, actual)
    _write_png(prefix + "_diff.png", width, height, bytes(diff))
    row.update(
        status="fail" if largest >= min_area else "pass",
        reason="RGB mismatch cluster reaches Ch4 minimum area" if largest >= min_area else "",
        pixel_count=count, raw_mismatch_pixels=raw, mismatch_pixels=mismatch,
        raw_exact=(raw == 0), excluded_mismatch_pixels=excluded, excluded_rects=allow_rects,
        max_cluster=largest, min_area=min_area, rgb_threshold=_RGB_THRESHOLD,
        max_cluster_bbox_roi=clusters[0]["bbox"] if clusters else None,
        actual_png=prefix + "_actual.png", diff_png=prefix + "_diff.png",
    )


def _render_no_text_no_caret(hl):
    """Render textless frame for headless-Chromium ROI comparison (Chromium hides OS-focus caret)."""
    top = hl.session.context.get_top_screen()
    hidden_carets = []
    for n in hl.all_nodes():
        p = n.get("path") or ""
        if p.endswith("/centering_panel/clipper_panel/caret") and n.get("visible", True):
            ctrl_c = top.GetBaseUIControl(p)
            if ctrl_c is not None:
                ctrl_c.SetVisible(False, False)
                hidden_carets.append(p)
    try:
        return _render_no_text_zero_tick(hl)
    finally:
        if hidden_carets:
            for p in hidden_carets:
                ctrl_c = top.GetBaseUIControl(p)
                if ctrl_c is not None:
                    ctrl_c.SetVisible(True, False)
            top.UpdateScreen(False)


def _capture(hl, state, px, py):
    # Match the official Ch4 parked pointer and keep the button held through
    # rendering. Move away before release so subsequent probes start clean.
    park = (hl.res["phys_width"] * 0.5, 2.0)
    if state == "default":
        hl.hover_phys(*park)
    elif state == "hover" and not hl.touch_mode:
        hl.hover_phys(px, py)
    elif state == "pressed":
        hl.session.move_mouse(px, py)
        hl.session.mouse_down(px, py, button=0)
        try:
            hl.step_frames(1)
            return _render_no_text_no_caret(hl)
        finally:
            if hl.touch_mode:
                # Release off-target without dragging across TouchScrollView,
                # so no vertical scroll drag or fling leaks into subsequent probes.
                hl.session.mouse_up(park[0], park[1], button=0)
                hl.session.move_mouse(*park)
            else:
                hl.session.move_mouse(*park)
                hl.session.mouse_up(park[0], park[1], button=0)
            hl.step_frames(1)
    else:
        raise ValueError("Unsupported pointer state for input method: %s" % state)
    return _render_no_text_no_caret(hl)


def _mount(hl, ctrl, graph):
    sid = ctrl["screen_id"]
    if sid.startswith("touch__"):
        sid = sid[len("touch__"):]
    if sid not in graph:
        raise ValueError("Screen absent from Checkpoint A graph: %s" % sid)
    _setup_checkpoint_a_state(hl, graph[sid])


def _trace_batch(hl, batch, graph):
    # No input or frame changes during an inventory pass. Mount once per state.
    mounted = None
    for _, ctrl, rows in batch:
        try:
            if mounted != ctrl["screen_id"]:
                mounted = None
                _mount(hl, ctrl, graph)
                mounted = ctrl["screen_id"]
            trace = trace_target(hl, ctrl)
            rows[0].update(trace=trace, status="resolved" if trace["resolved"] else "unresolved")
        except Exception as exc:
            _mark_error(rows, exc)


def _replay_control(hl, ctrl, rows, graph, image_prefix):
    px, py = ctrl["pointer_xy_phys"]
    if not (0 <= px < hl.res["phys_width"] and 0 <= py < hl.res["phys_height"]):
        raise ValueError("Pointer outside viewport")
    _mount(hl, ctrl, graph)
    try:
        trace = trace_target(hl, ctrl)
    except Exception as exc:
        trace = {"resolved": False, "reason": repr(exc)}

    for row in rows:
        row["trace"] = trace
        if "status" in row:
            continue
        try:
            frame = _capture(hl, row["state"], px, py)
            _compare(frame, row, image_prefix + "_" + row["state"])
        except Exception as exc:
            row.update(status="error", reason=repr(exc))


def _legacy(hl, manifest_path, batch):
    # Other viewports run in their own session. The original verifier owns
    # scroll offsets, disabled sources, synthetic fixtures and caret checks.
    report = _run_hover_pressed_manifest(
        hl, manifest_path, is_touch=hl.touch_mode, is_4x=(hl.gui_scale == 4),
        return_per_control=True,
    )
    # Ch4 reports ink and slider subregion failures separately from ROI checks.
    issues = {}
    for failure in report["failures"] + report["ink_failures"]:
        control_id, state = failure.split("(", 1)[0].rsplit(".", 1)
        if state.startswith("m2_"):
            state = "default"
        issues.setdefault((control_id, state), []).append(failure)
    for index, ctrl, rows in batch:
        checks = report["per_ctrl"].get(ctrl["control_id"], {})
        for row in rows:
            if "status" in row:
                continue
            check = checks.get(row["state"])
            if not check:
                row.update(status="missing", reason="Ch4 returned no result for this state")
                continue
            errors = issues.get((ctrl["control_id"], row["state"]), [])
            passed = check["ok"] and not errors
            row.update(
                status="pass" if passed else "fail", reason="; ".join(errors),
                verdict_source="ch4_per_state",
                max_cluster=check["max_area"], mae=check.get("mae"), mis_ratio=check.get("mis_ratio"),
                min_area=report["min_area"], rgb_threshold=_RGB_THRESHOLD,
            )


def _rows(ctrl, method):
    states = ctrl.get("states") or {}
    rows = []
    for state in expected_states(ctrl, method):
        path = states.get(state)
        reference = os.path.abspath(os.path.join(_OREUI_REPO, path)) if path else None
        source = (ctrl.get("disabled_source") or ctrl) if state == "disabled" else ctrl
        row = {
            "control_id": ctrl.get("control_id"), "screen_id": ctrl.get("screen_id"),
            "state": state, "input_method": method, "viewport": ctrl["viewport"],
            "gui_scale": ctrl["gui_scale"], "roi_phys": source.get("roi_phys"),
            "reference_png": reference, "reason": "",
        }
        if not reference or not os.path.isfile(reference):
            reason = ctrl.get("error") or ctrl.get("blocked_reason") or "Missing reference PNG"
            row.update(status="missing", reason=reason)
        rows.append(row)
    return rows


def _mark_error(rows, exc):
    for row in rows:
        if "status" not in row:
            row.update(status="error", reason=repr(exc))


def run(manifest_path, output_path, legacy=False, trace_only=False, oracle_dir=None):
    manifest = _load_json(manifest_path)
    oracle_root = _to_unicode_path(oracle_dir) if oracle_dir else _ORACLE_DIR
    groups = OrderedDict()
    results = []
    for index, ctrl in enumerate(manifest["controls"]):
        method = ctrl.get("input_method", manifest.get("input_method", 2))
        ctrl.setdefault("viewport", manifest.get("viewport"))
        ctrl.setdefault("gui_scale", manifest.get("gui_scale"))
        if trace_only:
            if not ctrl.get("interactive"):
                continue
            rows = [{"screen_id": ctrl["screen_id"], "control_id": ctrl["control_id"]}]
        else:
            rows = _rows(ctrl, method)
        results.extend(rows)
        if all("status" in row for row in rows):
            continue
        try:
            width, height = ctrl["viewport"]
            scale = float(ctrl["gui_scale"])
            if width <= 0 or height <= 0 or scale <= 0 or method not in (1, 2):
                raise ValueError("Invalid viewport, scale or input method")
            groups.setdefault((width, height, scale, method), []).append((index, ctrl, rows))
        except Exception as exc:
            _mark_error(rows, exc)

    image_dir = os.path.splitext(output_path)[0] + "_images"
    if groups and not legacy:
        if not trace_only:
            _ensure_dirs(image_dir)
        data = _load_json(os.path.join(oracle_root, "graph_manifest.json"))
        graph = {node["state_id"]: node for node in data["nodes"]}

    # PyreactMC module state is global. Never nest sessions across viewports.
    for (width, height, scale, method), batch in groups.items():
        res = {"phys_width": width, "phys_height": height, "gui_scale": scale}
        try:
            with OreUiHeadlessSession(res=res, touch_mode=(method == 1), oracle_bg=bool(legacy)) as hl:
                if hl.gui_scale != scale:
                    raise ValueError("Headless GUI scale does not match manifest")
                if legacy:
                    _legacy(hl, manifest_path, batch)
                elif trace_only:
                    _trace_batch(hl, batch, graph)
                else:
                    for index, ctrl, rows in batch:
                        try:
                            prefix = os.path.join(image_dir, "%05d" % index)
                            _replay_control(hl, ctrl, rows, graph, prefix)
                        except Exception as exc:
                            _mark_error(rows, exc)
        except Exception as exc:
            for index, ctrl, rows in batch:
                _mark_error(rows, exc)

    success = "resolved" if trace_only else "pass"
    passed = bool(results) and all(row["status"] == success for row in results)
    _write_json(output_path, {"pass": passed, "legacy": legacy, "trace_only": trace_only, "results": results})
    return 0 if passed else 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--oracle-dir", default=_ORACLE_DIR)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--legacy", action="store_true", help="Delegate to the Ch4 hover/pressed verifier")
    mode.add_argument("--trace-only", action="store_true", help="Resolve the live inventory without pressing controls")
    args = parser.parse_args()
    try:
        return run(os.path.abspath(_to_unicode_path(args.manifest)),
                   os.path.abspath(_to_unicode_path(args.output)), args.legacy, args.trace_only,
                   oracle_dir=args.oracle_dir)
    except Exception as exc:
        sys.stderr.write("Replay failed: %r\n" % exc)
        return 2


if __name__ == "__main__":
    sys.exit(main())
