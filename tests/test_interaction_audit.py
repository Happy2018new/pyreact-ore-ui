"""Regression cases for controls silently dropped by the hover/pressed verifier."""
from copy import deepcopy

from PIL import Image

from tools.interaction_audit import by_rectangle, expected_states, reconcile, registration


def sample(tmp_path):
    row = {
        "screen_id": "example", "control_id": "panel__button__01", "testid": "button",
        "viewport": [80, 40], "input_method": 2, "gui_scale": 2, "requested": True,
        "bbox_phys": [4, 6, 20, 10], "roi_phys": [4, 6, 20, 10],
    }
    row["expected_states"] = expected_states(row)
    case = dict(row, states={})
    results = []
    for state in row["expected_states"]:
        image = tmp_path / (state + ".png")
        Image.new("RGB", (20, 10)).save(image)
        case["states"][state] = str(image)
        results.append(dict(row, state=state, status="pass", reference_png=str(image),
                            trace={"resolved": True}))
    inventory = {"command": "verify", "mode": "pc", "controls": [row], "errors": []}
    return inventory, {"controls": [case]}, results


def test_discovery_is_independent_of_manifest(tmp_path):
    inventory, manifest, results = sample(tmp_path)
    assert reconcile(inventory, manifest, results)["passed"]
    second = dict(inventory["controls"][0], control_id="panel__button__02", bbox_phys=[4, 20, 20, 10])
    inventory["controls"].append(second)
    assert registration(second, by_rectangle(manifest["controls"]))["status"] == "unregistered"
    report = reconcile(inventory, manifest, results)
    assert not report["passed"]
    assert report["summary"]["outcomes"] == {"pass": 3, "unregistered": 3}


def test_missing_state_image_or_execution(tmp_path):
    inventory, manifest, results = sample(tmp_path)
    del manifest["controls"][0]["states"]["pressed"]
    (tmp_path / "hover.png").unlink()
    report = reconcile(inventory, manifest, results[1:])
    assert not report["passed"]
    assert report["controls"][0]["outcomes"] == {
        "default": "not_executed", "hover": "missing_png", "pressed": "missing_state",
    }
    assert report["summary"]["compared"] == 0


def test_stale_or_duplicate_results_cannot_pass(tmp_path):
    inventory, manifest, results = sample(tmp_path)
    wrong = deepcopy(results)
    wrong[0]["gui_scale"] = 4
    wrong[1]["reference_png"] = results[0]["reference_png"]
    wrong.append(results[2])
    report = reconcile(inventory, manifest, wrong)
    assert not report["passed"]
    assert report["summary"]["outcomes"] == {"wrong_environment": 1, "wrong_reference": 1, "ambiguous": 1}


def test_comparison_is_separate_from_coverage(tmp_path):
    inventory, manifest, results = sample(tmp_path)
    results[-1]["status"] = "fail"
    report = reconcile(inventory, manifest, results)
    assert not report["passed"]
    assert report["summary"]["compared"] == 3
    assert report["summary"]["passed_states"] == 2
    empty = reconcile(dict(inventory, controls=[]), manifest, results)
    assert not empty["passed"]
    assert empty["errors"][0]["error"] == "No matching controls to verify"


def test_matching_pixels_need_a_real_target(tmp_path):
    inventory, manifest, results = sample(tmp_path)
    for result in results:
        result["trace"] = {"resolved": False, "reason": "no_native_hit"}
    report = reconcile(inventory, manifest, results)
    assert report["summary"]["passed_states"] == 3
    assert report["untraced"] == ["panel__button__01"]
    assert not report["passed"]

    # The offline harness injects native navigation buttons as HTML stand-ins.
    inventory["controls"][0]["blocked_reason"] = "external_legacy_bridge"
    report = reconcile(inventory, manifest, results)
    assert report["summary"]["outcomes"] == {"unresolved": 3}
    assert report["summary"]["compared"] == 0
    assert not report["passed"]


def test_expected_states_come_from_input_and_probe_metadata():
    assert expected_states({"input_method": 1}) == ["default", "pressed"]
    assert expected_states({"input_method": 2, "disabled_source": {"route": "other"},
                            "focused_vs_default_changed_px": 0}) == [
        "default", "hover", "pressed", "focused", "disabled",
    ]
