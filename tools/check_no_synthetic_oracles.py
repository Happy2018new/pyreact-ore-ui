#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Static "Zero Synthetic Oracle" Guard (Stage 15 — §15.1 Stage 1.2).

Scans all oracle extraction and verification scripts (`tools/extract_*.py` and
`tools/verify_*.py`, excluding legitimate CSS skin bakers `build_resource_pack.py`
and `build_skin.py`) PLUS generated oracle manifests under `.runtime/closed_loop_oracle/`
and FAILS (non-zero exit code) if ANY synthetic/fake oracle slips back in:

  1. Any `set_content(` call in `tools/extract_*.py` or `tools/verify_*.py`
     (hand-crafted fake HTML masquerading as an official oracle).
  2. Any `"source_mode"` / `source_mode=` value in `tools/extract_*.py`,
     `tools/verify_*.py`, or `.runtime/closed_loop_oracle/` manifests/trajectories
     containing forbidden tokens: `"analytic"`, `"synthetic"`, or `"overlay_on_chromium"`.

Usage:
  python -X utf8 tools/check_no_synthetic_oracles.py
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from typing import List, Tuple

REPO_ROOT = Path(__file__).resolve().parents[1]
TOOLS_DIR = REPO_ROOT / "tools"
ORACLE_DIR = REPO_ROOT / ".runtime" / "closed_loop_oracle"

EXCLUDED_TOOLS = {
    "build_resource_pack.py",
    "build_skin.py",
}

FORBIDDEN_SOURCE_MODE_TOKENS = (
    "analytic",
    "synthetic",
    "overlay_on_chromium",
)

RE_SET_CONTENT = re.compile(r"\bset_content\s*\(")
RE_SOURCE_MODE_ASSIGN = re.compile(
    r"""(?:["']source_mode["']\s*:\s*|\bsource_mode\s*=\s*)["']([^"']+)["']""",
    re.IGNORECASE,
)


def scan_python_scripts() -> Tuple[int, List[str]]:
    targets = sorted(
        p
        for pattern in ("extract_*.py", "verify_*.py")
        for p in TOOLS_DIR.glob(pattern)
        if p.is_file() and p.name not in EXCLUDED_TOOLS
    )
    violations: List[str] = []
    for path in targets:
        text = path.read_text(encoding="utf-8", errors="replace")
        rel = str(path.relative_to(REPO_ROOT)).replace("\\", "/")
        for lineno, line in enumerate(text.splitlines(), 1):
            stripped = line.lstrip()
            if stripped.startswith("#"):
                continue
            if RE_SET_CONTENT.search(line):
                violations.append(f"[SCRIPT] {rel}:{lineno}: forbidden `set_content(` call -> {stripped[:120]}")
            for m in RE_SOURCE_MODE_ASSIGN.finditer(line):
                val = m.group(1)
                low = val.lower()
                for tok in FORBIDDEN_SOURCE_MODE_TOKENS:
                    if tok in low:
                        violations.append(
                            f"[SCRIPT] {rel}:{lineno}: forbidden source_mode={val!r} (contains {tok!r})"
                        )
    return len(targets), violations


def scan_oracle_json_artifacts() -> Tuple[int, List[str]]:
    checked = 0
    violations: List[str] = []
    if not ORACLE_DIR.is_dir():
        return 0, violations

    json_paths: List[Path] = []
    for p in (
        ORACLE_DIR / "trajectories" / "manifest.json",
        ORACLE_DIR / "anim_masks" / "manifest.json",
    ):
        if p.is_file():
            json_paths.append(p)
    traj_dir = ORACLE_DIR / "trajectories"
    if traj_dir.is_dir():
        json_paths.extend(sorted(traj_dir.glob("*/trajectory.json")))

    def _walk_source_modes(obj, rel: str, path_hint: str = "") -> None:
        if isinstance(obj, dict):
            if "source_mode" in obj and isinstance(obj["source_mode"], str):
                val = obj["source_mode"]
                low = val.lower()
                for tok in FORBIDDEN_SOURCE_MODE_TOKENS:
                    if tok in low:
                        violations.append(
                            f"[ORACLE] {rel} ({path_hint or 'root'}): forbidden source_mode={val!r} (contains {tok!r})"
                        )
            for k, v in obj.items():
                _walk_source_modes(v, rel, f"{path_hint}.{k}" if path_hint else str(k))
        elif isinstance(obj, list):
            for idx, item in enumerate(obj):
                label = item.get("trajectory_id") or item.get("anim_id") or str(idx) if isinstance(item, dict) else str(idx)
                _walk_source_modes(item, rel, f"{path_hint}[{label}]")

    for jp in json_paths:
        checked += 1
        rel = str(jp.relative_to(REPO_ROOT)).replace("\\", "/")
        try:
            data = json.loads(jp.read_text(encoding="utf-8"))
        except Exception as exc:
            violations.append(f"[ORACLE] {rel}: failed to parse JSON ({exc})")
            continue
        _walk_source_modes(data, rel)

    return checked, violations


def main() -> int:
    n_scripts, v_scripts = scan_python_scripts()
    n_oracles, v_oracles = scan_oracle_json_artifacts()
    violations = v_scripts + v_oracles
    if violations:
        print(f"[FAIL] Zero Synthetic Oracle Guard detected {len(violations)} violation(s):", file=sys.stderr)
        for v in violations:
            print(f"  - {v}", file=sys.stderr)
        return 1

    print(
        f"[PASS] Zero Synthetic Oracle Guard: {n_scripts} extract/verify scripts + "
        f"{n_oracles} oracle JSON artifacts verified clean (0 set_content, 0 analytic/synthetic/overlay_on_chromium)."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
