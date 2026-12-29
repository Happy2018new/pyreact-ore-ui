"""Exercise live Pyreact button dispatch and mounted key listeners in an owned background client."""
from __future__ import annotations

import argparse
import json
import os
import time
from pathlib import Path

from checkpoint_a_cases import checkpoint_cases
from verify_checkpoint_a import LOAD_BOARDS, READ_SCREEN, execute
from verify_pyreact_pixel import (
    audit_logs, calibrate_background_window, capture_background_wgc_png,
    compare_strict_same_res, get_instance_status, validate_metrics,
)
from mcdk import Client


# Keep the game-side probes compatible with Python 2.7. Resolve current handlers
# after every flush since a re-render can replace the capture or reset callback.
PROBE = """
import pyreact.host as ph
from oreui.core import sound
host = ph._ACTIVE_HOST[0]
def inspect_binding():
    stack = [host._root_fiber]
    paths = {}
    listeners = {}
    resets = {}
    fields = []
    while stack:
        fiber = stack.pop()
        stack.extend(fiber.child_fibers or [])
        props = fiber.props or {}
        if props.get('binding') is not None and 'kb-attack.bind' in getattr(props.get('onRebind'), 'args', ()):
            fields.append([props['binding'], props['capturing'], props['showReset']])
            resets['reset'] = props.get('onReset')
        for slot in fiber.hooks or []:
            effect = slot.get('effect')
            for cell in getattr(effect, '__closure__', ()) or ():
                listener = cell.cell_contents
                if not hasattr(listener, 'callback'):
                    continue
                callback = listener.callback
                fn = getattr(callback, 'func', callback)
                name = getattr(fn, '__name__', '')
                if name == '_capture_binding':
                    listeners[name] = listener
    for path, state in host._ore_press_states.items():
        cb = state['on_click']
        if 'kb-attack.bind' in getattr(cb, 'args', ()):
            name = getattr(getattr(cb, 'func', cb), '__name__', '')
            paths[name] = path
    if len(fields) != 1:
        raise RuntimeError('Expected one attack row: ' + repr(fields))
    return fields[0], paths, listeners, resets

def step(action):
    before, paths, listeners, resets = inspect_binding()
    events = []
    if action in ('begin', 'reset', 'cancel', 'reenter'):
        if action == 'reset' and callable(resets.get('reset')):
            resets['reset']()
            host._pyreact_flush()
            after, paths, listeners, _ = inspect_binding()
            return dict(action=action, before=before, after=after, events=['reset-callback'],
                        buttons=sorted(paths), listeners=sorted(listeners))
        path = paths['_commit_binding' if action == 'reset' else '_rebind']
        args = dict(ButtonPath=path)
        events = ['down']
        if action in ('cancel', 'reenter'):
            events.append('move_out')
        if action == 'reenter':
            events.append('move_in')
        events.append('cancel' if action == 'cancel' else 'up')
        for event in events:
            getattr(host, '_ore_dispatch_touch_' + event)(args)
        host._pyreact_flush()
    elif action in ('G', 'escape'):
        key = '71' if action == 'G' else '27'
        for down in ('1','0'):
            events.append([key, down])
            for name in ('_capture_binding',):
                if name in listeners:
                    listeners[name].dispatch(dict(key=key, isDown=down))
            from oreui.core._portal import dispatch_escape_or_back
            if key == '27' and down == '0':
                dispatch_escape_or_back()
            host._pyreact_flush()
            listeners = inspect_binding()[2]
    after, paths, listeners, _ = inspect_binding()
    return dict(action=action, before=before, after=after, events=events,
                buttons=sorted(paths), listeners=sorted(listeners))

enabled = sound.is_sound_enabled()
try:
    sound.set_sound_enabled(False)
    _result = step(%r)
finally:
    sound.set_sound_enabled(enabled)
"""

STEPS = (
    ("initial", "Button 1", False), ("cancel", "Button 1", False),
    ("reenter", "Button 1", True), ("begin", "Button 1", True),
    ("G", "G", False), ("reset", "Button 1", False),
)


def verify(client, status, case, folder, report):
    window = calibrate_background_window(status, case["size"])
    report["window"] = window
    marker = f"OREUI_KEYS_{time.time_ns()}"
    switch = execute(client, f"""
from oreui.core import set_input_mode
from oreui_showcase import client_system
print('[{marker}]')
set_input_mode({case['mode']})
_result = client_system.show_board({case['board']!r}, {case['props']!r})
""")
    if not switch["ok"] or not window["foreground_unchanged"]:
        raise RuntimeError("Scene or background check failed")
    time.sleep(0.5)
    state = execute(client, READ_SCREEN)
    validate_metrics(state["metrics"], case["board"], case["size"], case["scale"])
    if state["mode"] != case["mode"] or len(state["pages"]) != 1 or "keyboard_and_mouse" not in state["pages"][0]:
        raise RuntimeError("Unexpected page or input mode")
    for action, binding, capturing in STEPS:
        row = execute(client, PROBE % action)
        report["steps"].append(row)
        time.sleep(0.15)
        row["capture"] = capture_background_wgc_png(status, folder / (action + ".png"))
        if not row["capture"]["foreground_unchanged"]:
            raise RuntimeError("Foreground changed during capture")
        if row["after"][:2] != [binding, capturing] or (binding == "G" and not row["after"][2]):
            raise RuntimeError(f"Unexpected state after {action}: {row['after']}")
    for action in ("cancel", "reset", "reenter", "begin", "G"):
        diff = compare_strict_same_res(folder / (action + ".png"), folder / "initial.png")
        report["frame_deltas"][action] = diff["different_pixels"]
        if diff["pixel_pass"] != (action in ("cancel", "reset", "reenter", "begin", "G")):
            raise RuntimeError(f"Unexpected rendered transition: {action}")
    logs = audit_logs(json.dumps(client.call("get_latest_logs", {})), marker)
    report["logs"] = logs
    if logs["ui_error_count"] or logs["traceback_count"]:
        raise RuntimeError("Client log errors")
    report["status"] = "passed"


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
            if case["board"] != "settings_acc" or case["tab"] != "keyboard-and-mouse":
                continue
            folder = args.out_dir / case["case"]
            folder.mkdir(parents=True, exist_ok=True)
            report = dict(case=case, input="in-process button and mounted listener dispatch", status="failed",
                          steps=[], frame_deltas={})
            try:
                verify(client, status, case, folder, report)
            except Exception as exc:
                report["error"] = str(exc)
                failed = True
            (folder / "bindings.json").write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf8")
            print(case["case"], report["status"], report.get("error", "")[:150], flush=True)
    return int(failed)


if __name__ == "__main__":
    raise SystemExit(main())
