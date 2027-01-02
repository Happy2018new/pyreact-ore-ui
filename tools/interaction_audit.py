"""Discover official controls, audit coverage, and replay selected interactions.

Run with Python 3 from the repository root. Examples:
  python tools/interaction_audit.py inventory
  python tools/interaction_audit.py inventory --trace --screen '^ew_resource_packs'
  python tools/interaction_audit.py verify --screen '^ew_resource_packs_available$'
  python tools/interaction_audit.py legacy --mode touch
  python tools/interaction_audit.py query RUN_DIR --match btn_dark
  python tools/interaction_audit.py check RUN_DIR

inventory uses the PC causal graph; --live scans official DOM owners and --trace
also maps each hit through Pyreact Fibers. Registration matches are local to a
screen, input method and physical rectangle. Theme states are candidates for
review. verify compares visible no-glyph regions using the Ch4 threshold.
legacy exercises the old manifests. check reconciles a saved run without
starting either engine. Exit 1 means a gap, failed comparison or empty query.
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

from PIL import Image

if __package__:
    from .generate_py27_tokens import OFFLINE_GEN, REPO_ROOT, extract_ts_json_const
    from .interaction_trace import expected_states
else:
    from generate_py27_tokens import OFFLINE_GEN, REPO_ROOT, extract_ts_json_const
    from interaction_trace import expected_states


ORACLE = REPO_ROOT / ".runtime" / "closed_loop_oracle"
RUNS = REPO_ROOT / ".runtime" / "interaction_audit"
MANIFESTS = {"pc": "hover_pressed", "touch": "hover_pressed_touch", "4x": "hover_pressed_4x"}


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def write(path, data):
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def theme_specs(controls):
    """Include actual official channel values once per variant; states are candidates."""
    source = (OFFLINE_GEN / "semantic_tokens.ts").read_text(encoding="utf-8")
    collections = extract_ts_json_const(source, "SEMANTIC_TOKEN_COLLECTIONS")
    state_names = extract_ts_json_const(source, "SEMANTIC_STATES")

    def collect_names(value):
        names = set()
        if isinstance(value, dict):
            names.update(value.keys() & set(state_names))
            for child in value.values():
                names.update(collect_names(child))
        return names

    specs = {}
    for row in controls:
        if not row.get("theme") or not row.get("variant"):
            continue
        key = row["theme"] + "." + row["variant"]
        row["theme_key"] = key
        if key not in specs:
            colors = collections.get(row["theme"], {}).get("color", {}).get(row["variant"], {})
            specs[key] = {"candidate_states": sorted(collect_names(colors)), "colors": colors}
    return specs


def rectangle_key(control):
    # The old causal pass stores hundredths of a pixel, live DOM keeps fractions.
    # Match the same physical edges only, never a nearby label or another viewport.
    x, y, w, h = control["bbox_phys"]
    return (control["screen_id"], control["input_method"], tuple(control["viewport"]),
            control["gui_scale"], *(round(v) for v in (x, y, x + w, y + h)))


def causal_controls(node, errors):
    path = REPO_ROOT / node["files"]["controls_causal_json"]
    records = read(path) if path.is_file() else []
    if not path.is_file() or len(records) != node.get("controls_discovered", len(records)):
        errors.append({"screen_id": node["state_id"], "error": f"Missing or incomplete inventory: {path}"})
    for number, record in enumerate(records):
        yield {
            "control_id": f"{node['state_id']}__causal_{number}",
            "screen_id": node["state_id"], "route": node["route_actual"],
            "input_method": node["input_method"], "viewport": node["viewport"],
            "gui_scale": node["gui_scale"], "bbox_phys": record["bbox_px"],
            "source": "controls_causal", **{k: record.get(k) for k in (
                "testid", "kind", "region", "text", "disabled", "probed", "dom_changed", "skip_reason"
            )},
        }


def by_rectangle(rows):
    groups = defaultdict(list)
    for row in rows:
        groups[rectangle_key(row)].append(row)
    return groups


def png_problem(control, state):
    file = control.get("states", {}).get(state)
    if not file:
        return "missing_state"
    path = REPO_ROOT / file
    if not path.is_file():
        return "missing_png"
    try:
        with Image.open(path) as im:
            if im.format != "PNG":
                return "invalid_png"
            im.verify()
    except (OSError, SyntaxError, ValueError):
        return "invalid_png"
    return None


def registration(row, registered):
    """A registration is evidence of a planned capture, never evidence of a run."""
    matches = registered.get(rectangle_key(row), [])
    if not matches:
        return {"status": "unregistered"}
    if len(matches) != 1:
        return {"status": "ambiguous", "ids": [c["control_id"] for c in matches]}
    target = matches[0]
    selector = target.get("selector", "")
    identity = re.fullmatch(r'\[data-testid="([^"]+)"\]', selector)
    label = re.fullmatch(r'text="([^"]+)"', selector)
    if ((identity and row.get("testid") and identity[1] != row["testid"])
            or (label and row.get("text") and label[1] != row["text"])):
        return {"status": "ambiguous", "ids": [target["control_id"]]}
    gaps = {}
    for state in expected_states(target):
        error = png_problem(target, state)
        if error:
            gaps[state] = error
    return {"status": "incomplete" if gaps else "registered",
            "id": target["control_id"], "gaps": gaps}


def matches(row, pattern):
    if not pattern:
        return True
    fields = ("control_id", "testid", "kind", "text", "label", "region", "theme", "variant", "reflection",
              "ancestor_testids", "causal", "legacy", "trace", "outcomes", "blocked_reason")
    return any(pattern.search(str(row.get(field) or "")) for field in fields)


def discover(nodes, mode, registered, output, live, capture, pattern, errors):
    """Preserve missing owners from the independent causal inventory for review."""
    cached = []
    groups = defaultdict(list)
    for node in nodes:
        viewport, scale = tuple(node["viewport"]), node["gui_scale"]
        if mode == "4x":
            viewport, scale = (1920, 1080), 4
        groups[viewport, scale].append(node)
        if mode == "pc":
            cached.extend(causal_controls(node, errors))

    if not live:
        for row in cached:
            row["legacy"] = registration(row, registered)
        return cached

    if __package__:
        from .interaction_web import scan
    else:
        from interaction_web import scan

    aliases = by_rectangle(cached)
    linked = set()

    def select(row):
        row["legacy"] = registration(row, registered)
        if row["interactive"] or row["source"] == "harness_native_bridge":
            # A child with its own test ID may belong to the same button. Only
            # link descendants the browser assigned to this exact DOM owner.
            for target in [row] + row["owned_targets"]:
                same = aliases.get(rectangle_key({**row, **target}), [])
                if len(same) != 1:
                    continue
                old = same[0]
                if target is not row and target["testid"] != old["testid"]:
                    continue
                if old["control_id"] not in linked:
                    row.setdefault("causal", []).append(old)
                    linked.add(old["control_id"])
        chosen = matches(row, pattern) if pattern else row["interactive"]
        row["requested"] = capture and chosen
        return row["requested"]

    controls = []
    for (viewport, scale), group in groups.items():
        controls.extend(scan(group, viewport=viewport, gui_scale=scale, touch=mode == "touch",
                             output_dir=output / "web", capture_query=select, page_errors=errors))
    for old in cached:
        if old["control_id"] not in linked:
            old["legacy"] = registration(old, registered)
            old["blocked_reason"] = "unmatched_causal"
            old["requested"] = capture and bool(pattern) and matches(old, pattern)
            controls.append(old)
    return controls


def control_key(control):
    return (control["screen_id"], control["control_id"])


def execution_status(row, control, state, result):
    if not result or result["status"] == "missing":
        return "not_executed"
    for key in ("viewport", "gui_scale", "input_method"):
        if control.get(key) != row[key] or result.get(key) != row[key]:
            return "wrong_environment"
    if Path(result.get("reference_png") or "") != REPO_ROOT / control["states"][state]:
        return "wrong_reference"
    source = (row.get("disabled_source") or row) if state == "disabled" else row
    if result.get("roi_phys") != source.get("roi_phys"):
        return "wrong_roi"
    return result["status"]


def reconcile(inventory, manifest, results):
    """Join *from the requested controls*. A skipped state cannot disappear."""
    cases = defaultdict(list)
    executions = defaultdict(list)
    for control in manifest["controls"]:
        cases[control_key(control)].append(control)
    for result in results:
        executions[control_key(result), result["state"]].append(result)

    counts = Counter()
    checks = []
    untraced = []
    registered = references = 0
    for row in inventory["controls"]:
        if not row.get("requested"):
            continue
        key = control_key(row)
        candidates = cases[key]
        control = candidates[0] if len(candidates) == 1 else None
        trace = {}
        outcomes = {}
        evidence_by_state = {}
        for state in row["expected_states"]:
            evidence = executions[key, state]
            result = evidence[0] if len(evidence) == 1 else {}
            if row.get("blocked_reason"):
                status = "unresolved"
            elif not candidates:
                status = "unregistered"
            elif len(candidates) > 1:
                status = "ambiguous"
            else:
                status = png_problem(control, state)
                if status != "missing_state":
                    registered += 1
                if not status:
                    references += 1
                    status = "ambiguous" if len(evidence) > 1 else execution_status(row, control, state, result)
                if result:
                    trace = result.get("trace") or trace
                    evidence_by_state[state] = {k: result[k] for k in (
                        "reference_png", "actual_png", "diff_png", "reason", "raw_mismatch_pixels",
                        "raw_exact", "excluded_mismatch_pixels", "excluded_rects",
                        "mismatch_pixels", "max_cluster", "max_cluster_bbox_roi"
                    ) if k in result}
            counts[status] += 1
            outcomes[state] = status

        if inventory["command"] == "verify" and not trace.get("resolved"):
            untraced.append(row["control_id"])
        checks.append({**row, "outcomes": outcomes, "trace": trace, "evidence": evidence_by_state})

    errors = list(inventory["errors"])
    if not checks and not errors:
        errors.append({"screen_id": inventory["mode"], "error": "No matching controls to verify"})
    complete = bool(checks) and not errors and not untraced and set(counts) == {"pass"}
    return {
        "passed": complete, "command": inventory["command"], "mode": inventory["mode"],
        "discovery": inventory.get("summary", {}),
        "summary": {"controls": len(checks), "expected_states": sum(counts.values()),
                    "registered_states": registered, "references": references,
                    "compared": counts["pass"] + counts["fail"], "passed_states": counts["pass"],
                    "outcomes": dict(counts),
                    "untraced": len(untraced), "errors": len(errors)},
        "errors": errors, "untraced": untraced, "controls": checks,
    }


def check(output):
    inventory = read(output / "inventory.json")
    if inventory["command"] == "inventory":
        raise ValueError("check expects a verify or legacy run")
    manifest_file = output / "manifest.json"
    result_file = output / "results.json"
    manifest = read(manifest_file) if manifest_file.is_file() else {"controls": []}
    results = read(result_file)["results"] if result_file.is_file() else []
    report = reconcile(inventory, manifest, results)
    write(output / "report.json", report)
    print(json.dumps(report["summary"], ensure_ascii=False))
    print(output / "report.json")
    return 0 if report["passed"] else 1


def query(args):
    path = args.directory / "report.json"
    if not path.is_file():
        path = args.directory / "inventory.json"
    source = read(path)
    found = []
    for row in source["controls"]:
        if args.screen and not args.screen.search(row["screen_id"]):
            continue
        if not matches(row, args.match):
            continue
        outcomes = row.get("outcomes", {})
        trace = row.get("trace", {})
        if (args.status and args.status not in outcomes.values()
                and args.status != row.get("legacy", {}).get("status")
                and args.status != row.get("blocked_reason") and args.status != trace.get("reason")):
            continue
        found.append(row)
        if not args.json:
            owners = trace.get("owners", [])
            label = row.get("text") or row.get("label") or row.get("testid") or "-"
            status = " ".join(f"{state}={value}" for state, value in outcomes.items())
            print(row["control_id"], label[:48], row.get("theme_key", ""), row.get("reflection", ""),
                  row.get("blocked_reason") or row.get("legacy", {}).get("status", ""),
                  " > ".join(owners), trace.get("reason", ""), status)
    if args.json:
        print(json.dumps(found, ensure_ascii=False))
    else:
        print(f"{len(found)} matching controls")
    return 0 if found else 1


def replay(args, output, source, destination, *flags):
    cmd = [str(args.py27), "-B", str(REPO_ROOT / "tools" / "replay_interactions.py"),
           "--manifest", str(output / source), "--output", str(output / destination),
           "--oracle-dir", str(args.oracle_dir), *flags]
    proc = subprocess.run(cmd, cwd=REPO_ROOT)
    if proc.returncode not in (0, 1) or not (output / destination).is_file():
        raise RuntimeError(f"Replay failed with exit code {proc.returncode}")


def graph_nodes(mode, screen, oracle_dir=ORACLE):
    nodes = read(oracle_dir / "graph_manifest.json")["nodes"]
    if mode == "touch":
        # Reuse native touch signatures wherever available. Explicitly selected
        # PC-only states can also be explored using touch input.
        tpath = oracle_dir / "touch" / "manifest.json"
        touch = {n["state_id"]: n for n in read(tpath)["nodes"]} if tpath.is_file() else {}
        nodes = [touch.get(n["state_id"], n) for n in nodes if screen or n["state_id"] in touch]
    return [n for n in nodes if not screen or screen.search(n["state_id"])]


def collect(args, output):
    errors = []
    oracle_dir = args.oracle_dir
    path = oracle_dir / MANIFESTS[args.mode] / "manifest.json"
    legacy = read(path) if path.is_file() else {"controls": []}
    stats = legacy.get("stats", {})
    need_legacy = (args.command == "legacy") or (oracle_dir.resolve() == ORACLE.resolve())
    if need_legacy and (not path.is_file() or stats.get("controls_count", len(legacy["controls"])) != len(legacy["controls"])):
        errors.append({"screen_id": args.mode, "error": f"Missing or incomplete manifest: {path}"})
    for row in legacy["controls"]:
        for field in ("input_method", "gui_scale", "viewport"):
            row.setdefault(field, legacy.get(field))
    if args.command == "legacy":
        controls = legacy["controls"]
        for row in controls:
            row["requested"] = ((not args.screen or args.screen.search(row["screen_id"]))
                                and matches(row, args.match))
    else:
        nodes = graph_nodes(args.mode, args.screen, oracle_dir=oracle_dir)
        if not nodes:
            raise ValueError("No matching graph states")
        capture = args.command == "verify"
        controls = discover(nodes, args.mode, by_rectangle(legacy["controls"]), output,
                            capture or args.live, capture, args.match, errors)
        # A native route can legitimately expose only the Harness bridge.
        # Its mock buttons are reported separately and earn no coverage.
        visited = {r["screen_id"] for r in controls
                   if not r.get("blocked_reason") or r["source"] == "harness_native_bridge"}
        for node in nodes:
            if node["state_id"] not in visited and not any(e["screen_id"] == node["state_id"] for e in errors):
                errors.append({"screen_id": node["state_id"], "error": "No reachable controls"})

    specs = theme_specs(controls)
    for control in controls:
        control["expected_states"] = expected_states(control)
    # Save the discovery set independently of the manifest used for replay.
    inventory_rows = [{k: v for k, v in row.items() if k != "states"} for row in controls]
    accessible = [r for r in controls if not r.get("blocked_reason")]
    summary = {
        "screens": len({r["screen_id"] for r in accessible}), "controls": len(accessible),
        "unknown_variants": sum(r.get("interactive", False) and r.get("theme_key") not in specs
                                for r in accessible),
        "legacy": dict(Counter(r["legacy"]["status"] for r in accessible if "legacy" in r)),
        "unresolved": dict(Counter(r["blocked_reason"] for r in controls if r.get("blocked_reason"))),
        "requested": sum(bool(r.get("requested")) for r in controls), "errors": len(errors),
    }
    inventory = {
        "command": args.command, "mode": args.mode, "summary": summary, "errors": errors,
        "themes": specs, "controls": inventory_rows,
    }
    write(output / "inventory.json", inventory)
    if args.command == "inventory" and args.trace:
        replay(args, output, "inventory.json", "traces.json", "--trace-only")
        traces = {control_key(t): t for t in read(output / "traces.json")["results"]}
        for row in inventory_rows:
            if row.get("interactive"):
                t = traces.get(control_key(row), {})
                row["trace"] = t.get("trace") or {"resolved": False, "reason": t.get("reason", "missing_trace")}
        summary["resolved"] = sum(r.get("trace", {}).get("resolved", False) for r in inventory_rows)
        summary["untraced"] = len(accessible) - summary["resolved"]
        summary["trace_gaps"] = dict(Counter(r["trace"]["reason"] for r in inventory_rows
                                             if r.get("trace", {}).get("reason")))
        write(output / "inventory.json", inventory)
    print(json.dumps(summary, ensure_ascii=False), flush=True)
    for error in errors:
        print(error["screen_id"], error["error"])
    if args.command == "inventory":
        print(output / "inventory.json")
        return 1 if errors or not accessible or summary.get("untraced") else 0

    targets = [r for r in controls if r["requested"] and not r.get("blocked_reason")]
    write(output / "manifest.json", {"controls": targets})
    if targets:
        flags = ["--legacy"] if args.command == "legacy" else []
        replay(args, output, "manifest.json", "results.json", *flags)
    return check(output)


def regex(value):
    try:
        return re.compile(value, re.I)
    except re.error as exc:
        raise argparse.ArgumentTypeError(str(exc)) from exc


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("inventory", "verify", "legacy", "query", "check"):
        cmd = commands.add_parser(name)
        if name in ("query", "check"):
            cmd.add_argument("directory", type=Path)
        else:
            cmd.add_argument("--mode", choices=MANIFESTS, default="pc")
            cmd.add_argument("--out", type=Path, help="New output directory (default: timestamped run)")
        if name != "check":
            cmd.add_argument("--screen", type=regex, help="Regex on the graph state ID")
        if name == "inventory":
            cmd.set_defaults(match=None)
            cmd.add_argument("--live", action="store_true", help="Discover live DOM and visual variants")
            cmd.add_argument("--trace", action="store_true", help="Also resolve live Pyreact component and template owners")
        elif name != "check":
            cmd.add_argument("--match", type=regex, help="Regex on control attributes, or recorded trace in query")
        if name in ("inventory", "verify", "legacy"):
            cmd.add_argument("--py27", type=Path, default=Path("D:/Program/Python27/python.exe"))
            cmd.add_argument("--oracle-dir", type=Path, default=ORACLE)
        if name == "query":
            cmd.add_argument("--status", help="Require a specific state outcome, e.g. fail")
            cmd.add_argument("--json", action="store_true")
    args = parser.parse_args()
    try:
        if args.command == "check":
            return check(args.directory)
        if args.command == "query":
            return query(args)
        if args.command == "inventory" and (args.mode != "pc" or args.trace):
            args.live = True
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
        output = (args.out or RUNS / f"{args.command}_{args.mode}_{stamp}").resolve()
        output.mkdir(parents=True)
        print(output, flush=True)
        return collect(args, output)
    except (OSError, ValueError, RuntimeError, KeyError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    raise SystemExit(main())
