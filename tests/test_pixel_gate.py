"""Check exact comparison failures even when the displayed percentage rounds to 100."""
from __future__ import annotations

import json
import sys
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from tools.verify_pyreact_pixel import compare_strict_same_res, finish_report, validate_metrics
from tools.verify_typography import _compare_label, _missing_ink, typography_audit


def test_single_pixel_failures():
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        actual, ref = root / "actual.png", root / "reference.png"
        report = root / "report.json"
        base = Image.new("RGBA", (256, 256), (80, 90, 100, 255))
        base.save(ref)
        for color, changed in (((80, 90, 100, 255), 0), ((81, 90, 100, 255), 1), ((80, 90, 100, 254), 1)):
            sample = base.copy()
            sample.putpixel((0, 255), color)
            sample.save(actual)
            diff = compare_strict_same_res(actual, ref)
            assert diff["exact_tol0_pct"] == 100 and diff["different_pixels"] == changed
            assert diff["pixel_pass"] == (changed == 0)
            result = {
                "window_calibration": {"foreground_unchanged": True}, "capture": {"foreground_unchanged": True},
                "log_audit": {"marker_found": True, "ui_error_count": 0, "traceback_count": 0}, "diff": diff,
            }
            assert finish_report(result, report, verbose=False) == changed
            assert json.loads(report.read_text(encoding="utf-8"))["status"] == ("failed" if changed else "pixel_pass")
        Image.new("RGBA", (255, 256)).save(actual)
        try:
            compare_strict_same_res(actual, ref)
        except ValueError as exc:
            assert "resolution mismatch" in str(exc)
        else:
            raise AssertionError("Accepted a narrower screenshot")


def test_wrong_board_and_scale():
    size = (1920, 1020)
    metrics = {"board_id": "settings_acc", "screen_size": (480, 255), "view_info": size, "safe_size": (480, 255)}
    assert validate_metrics(metrics, "settings_acc", size, 4) == 4
    for change in ({"board_id": "edit_world_adv"}, {"screen_size": (480, 254)}, {"screen_size": (481, 255)}):
        try:
            validate_metrics(dict(metrics, **change), "settings_acc", size, 4)
        except ValueError:
            continue
        raise AssertionError(f"Accepted invalid capture: {change}")


def test_non_text_gate_requires_typography_and_exact_background():
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        ref, native, report = (root / name for name in ("ref.png", "native.png", "report.json"))
        base = Image.new("RGBA", (8, 8), (80, 90, 100, 255))
        base.save(ref)
        full = base.copy()
        full.putpixel((1, 2), (81, 90, 100, 255))
        full.save(native)
        raw = compare_strict_same_res(native, ref)
        assert raw["different_pixels"] == 1
        unchanged = {"foreground_unchanged": True}
        evidence = {
            "window_calibration": unchanged, "capture": unchanged, "base_capture": unchanged,
            "log_audit": {"marker_found": True, "ui_error_count": 0, "traceback_count": 0},
            "origin": {"native": [0, 0], "client": [0, 0], "web": [0, 0]},
            "diff": raw, "non_text": compare_strict_same_res(ref, ref),
            "typography": {"passed": True, "native_count": 1, "web_count": 1,
                           "pairs": [{"native": 0, "web": 0, "errors": []}]},
        }
        assert finish_report(dict(evidence), report, verbose=False) == 0
        failures = [
            ({"non_text": raw}, "non-text pixel mismatch"),
            ({"typography": {"passed": False, "pairs": [{"errors": ["baseline"]}]}},
             "typography mismatch or missing evidence"),
            ({"typography": {}}, "typography mismatch or missing evidence"),
            ({"typography": dict(evidence["typography"], web_count=2)}, "typography mismatch or missing evidence"),
            ({"base_capture": {}}, "base capture: foreground changed or missing"),
            ({"origin": {"native": [1, 0], "client": [0, 0], "web": [0, 0]}}, "viewport origin"),
        ]
        for update, reason in failures:
            result = dict(evidence, **update)
            assert finish_report(result, report, verbose=False) == 1
            assert reason in result["failures"]


def test_typography_faults():
    glyphs = [dict(ch=ch, x=8*i, advance=8, bearing=1, rightBearing=7, baseline=8, size=8)
              for i, ch in enumerate("AB")]
    line = dict(top=0, text="AB", x=0, baseline=8, advance=16, glyphs=glyphs)
    web = dict(text="AB", family="Minecraft Seven v2", weight=400, size=8, height=10,
               spacing=0, clip=[0, 0, 16, 10], boxes=[[0, 0, 16, 10]], lines=[line], ellipsis=False)
    native = deepcopy(dict(web, scale=2, bold=False, ink=[1, 1, 15, 9]))
    assert not _compare_label(native, web, 2)
    for field, value in (("scale", 3), ("family", "Minecraft Ten v2"), ("bold", True),
                         ("size", 9), ("height", 11), ("spacing", 0.2), ("ellipsis", True),
                         ("lines", []), ("ink", [1, 1, 19, 9])):
        code = {"bold": "weight", "lines": "line_count", "ink": "clip"}.get(field, field)
        assert code in _compare_label(dict(native, **{field: value}), web, 2)
    for field in ("advance", "bearing", "baseline", "x"):
        broken = deepcopy(native)
        broken["lines"][0]["glyphs"][1][field] += 2
        assert field in _compare_label(broken, web, 2)
    broken = deepcopy(native)
    broken["lines"][0]["text"] = "A"
    assert "wrap" in _compare_label(broken, web, 2)
    assert "ellipsis" in _compare_label(dict(broken, ellipsis=True), dict(web, ellipsis=True), 2)
    ink = np.zeros((10, 16), dtype=bool)
    ink[5, [3, 11]] = True
    assert not _missing_ink(web, ink, ink)
    clipped = ink.copy()
    clipped[:, 8:] = False
    assert _missing_ink(web, clipped, ink) == [[0, 1, "B"]]
    neighboring_only = np.zeros((10, 16), dtype=bool)
    neighboring_only[5, 10] = True
    assert _missing_ink(web, neighboring_only, ink) == [[0, 0, "A"]]
    assert typography_audit([], [web], 2, ink, ink)["issues"] == {"missing_native": 1}
    assert typography_audit([], [web], 2, ink, ~np.ones_like(ink))["issues"] == {"missing_web_ink": 1}


if __name__ == "__main__":
    test_single_pixel_failures()
    test_wrong_board_and_scale()
    test_non_text_gate_requires_typography_and_exact_background()
    test_typography_faults()
    print("Strict pixel, dimensions, scale and board regression checks passed")
