"""Measure native Settings callback-to-flush latency and LRU reuse in an owned background client."""
from __future__ import annotations

import argparse
import json
import os
import statistics
import time
from pathlib import Path

from checkpoint_a_cases import checkpoint_cases
from verify_checkpoint_a import LOAD_BOARDS, READ_SCREEN, execute
from verify_pyreact_pixel import (
    audit_logs, calibrate_background_window, capture_background_wgc_png, compare_strict_same_res,
    get_instance_status, validate_metrics,
)
from mcdk import Client

# Keep probe work outside the timed interval. Windows Python 2.7 time.clock uses
# the performance counter. All inputs go to the same registered Ore dispatchers.
SELECT = """
import time
import pyreact.host as ph
from oreui.core import sound
host = ph._ACTIVE_HOST[0]
def choose(key):
    path, = [p for p in host._ore_press_states if p.rsplit('/', 1)[-1].startswith(key + '__')]
    args = dict(ButtonPath=path)
    start = time.clock()
    host._ore_dispatch_touch_down(args)
    host._ore_dispatch_touch_up(args)
    host._pyreact_flush()
    elapsed = (time.clock() - start) * 1000
    active = []
    stack = [host._root_fiber]
    while stack:
        fiber = stack.pop()
        path = fiber.native_path
        if path and path.rsplit('/', 1)[-1].startswith('ore_cached_page_'):
            if host.GetBaseUIControl(path).GetVisible():
                active.append(path.rsplit('/', 1)[-1])
            continue
        stack.extend(fiber.child_fibers or [])
    return [round(elapsed, 4), active]

enabled = sound.is_sound_enabled()
try:
    sound.set_sound_enabled(False)
    _result = [choose(key) for key in %r]
finally:
    sound.set_sound_enabled(enabled)
"""

COUNTS = """
import pyreact.host as ph
host = ph._ACTIVE_HOST[0]
names = ('_ore_press_states', '_button_handlers', '_touchEvents', '_slider_handlers',
         '_ore_slider_records', '_input_handlers', '_animation_frames', '_pending_effects')
counts = dict((name, len(getattr(host, name, ()))) for name in names)
stack = [host._root_path]
count = 0
while stack:
    parent = stack.pop()
    count += 1
    stack.extend(parent + '/' + name for name in host.GetChildrenName(parent))
counts['native_nodes'] = count
_result = counts
"""

ACCESSIBILITY = ("sm_item_0_0", "accessibility")
AUDIO = ("sm_item_3_2", "audio")
EVICT = [
    ("sm_item_3_4", "language"), ("sm_item_1_1", "controller"),
    ("sm_item_3_1", "video"), ("sm_item_1_0", "keyboard_and_mouse"),
    ("sm_item_1_2", "touch"), ("sm_item_2_0", "party"), ("sm_item_3_5", "storage"),
]


def select(client, sequence, failures):
    rows = execute(client, SELECT % [key for key, _ in sequence])
    if len(rows) != len(sequence):
        raise ValueError("Incomplete switch trace")
    for (_, tab), (elapsed, active) in zip(sequence, rows):
        if len(active) != 1 or not active[0].startswith("ore_cached_page_" + tab + "__"):
            failures.append(f"Expected {tab}, found {active}")
        if elapsed <= 0:
            failures.append("Invalid elapsed time")
    return rows


def measure(client, status, case, folder):
    folder.mkdir(parents=True, exist_ok=True)
    failures = []
    marker = f"OREUI_CACHE_{time.time_ns()}"
    window = calibrate_background_window(status, case["size"])
    if not window["foreground_unchanged"]:
        raise RuntimeError("Foreground changed during window calibration")
    board = execute(client, f"""
from oreui.core import set_input_mode
from oreui_showcase import client_system
print('[{marker}]')
set_input_mode({case["mode"]})
_result = client_system.show_board({case["board"]!r}, {case["props"]!r})
""")
    if not board["ok"]:
        raise RuntimeError(str(board))
    time.sleep(0.6)
    cold = select(client, [AUDIO, ACCESSIBILITY], failures)
    time.sleep(0.25)
    before = execute(client, READ_SCREEN)
    validate_metrics(before["metrics"], case["board"], case["size"], case["scale"])
    counts = execute(client, COUNTS)
    first = capture_background_wgc_png(status, folder / "first.png")
    trace = []
    for _ in range(10):
        trace.extend(select(client, [AUDIO, ACCESSIBILITY] * 5, failures))
    time.sleep(0.25)
    after = execute(client, READ_SCREEN)
    last = capture_background_wgc_png(status, folder / "last.png")
    end_counts = execute(client, COUNTS)
    diff = compare_strict_same_res(folder / "last.png", folder / "first.png", folder / "repeat.png")
    if not first["foreground_unchanged"] or not last["foreground_unchanged"]:
        failures.append("Foreground changed during capture")
    if not diff["pixel_pass"]:
        failures.append("Return frame differs")
    if counts != end_counts:
        failures.append("Handler or node counts changed")
    if before != after or len(after["pages"]) != 1 or len(after["inactive_pages"]) != 1:
        failures.append("Warm cache identity or metrics changed")
    if after["mode"] != case["mode"] or any(row[1] != 0 for row in after["scrolls"]):
        failures.append("Wrong input mode or scroll offset")
    medians = {tab: statistics.median(row[0] for row in trace[i::2])
               for i, (_, tab) in enumerate((AUDIO, ACCESSIBILITY))}
    if max(medians.values()) >= 30:
        failures.append("Median cached switch >= 30ms")
    eviction = select(client, EVICT, failures)
    evicted = execute(client, READ_SCREEN)
    if len(evicted["inactive_pages"]) != 7 or before["pages"][0] not in evicted["inactive_pages"]:
        failures.append("Expected eight pages with accessibility retained")
    if any("/ore_cached_page_audio__" in path for path in evicted["inactive_pages"]):
        failures.append("Least recently used audio page survived eviction")
    select(client, [ACCESSIBILITY], failures)
    restored = execute(client, READ_SCREEN)
    if restored["pages"] != before["pages"] or restored["scrolls"] != before["scrolls"]:
        failures.append("Page identity or scroll geometry changed after eviction")
    logs = audit_logs(json.dumps(client.call("get_latest_logs", {})), marker)
    if logs["ui_error_count"] or logs["traceback_count"]:
        failures.append("Client log errors")
    return {
        "case": case, "status": "failed" if failures else "passed", "failures": failures,
        "input": "in-process down/up callbacks, sound disabled, measured through Pyreact flush",
        "window": window, "first": first, "last": last, "repeat_diff": diff,
        "warmup": cold, "samples": trace, "median_ms": medians, "counts_before": counts,
        "counts_after": end_counts, "before": before, "after": after, "eviction": eviction,
        "evicted": evicted, "restored": restored, "logs": logs,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--session", required=True)
    parser.add_argument("--owner", required=True)
    parser.add_argument("--out-dir", type=Path, required=True)
    args = parser.parse_args()
    status = get_instance_status(args.session, args.owner)
    os.environ.update(MCDEV_SESSION_FILE=status["session_file"], MCDEV_OWNER=args.owner, MCDEV_MCP_URL=status["mcp_url"])
    failed = False
    with Client(timeout=30) as client:
        execute(client, LOAD_BOARDS)
        for case in checkpoint_cases():
            if case["board"] != "settings_acc" or case["tab"] != "accessibility":
                continue
            folder = args.out_dir / case["case"]
            try:
                result = measure(client, status, case, folder)
            except Exception as exc:
                result = {"case": case, "status": "failed", "failures": [str(exc)]}
            (folder / "cache.json").write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")
            print(case["case"], result.get("median_ms"), result["failures"], flush=True)
            failed |= result["status"] != "passed"
    return int(failed)


if __name__ == "__main__":
    raise SystemExit(main())
