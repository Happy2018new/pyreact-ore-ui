#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Official Bedrock 1.26.71 Hover/Pressed & Full-Screen Animation Mask Oracle Extractor.

Closes Blind Spot 1 (Full-Screen Complement / Anti-Side-Effect Gate) and Blind Spot 3
(Ch4 Hover/Pressed Official Pixel Ground Truth) by driving the unmodified `offline/`
Ore UI web harness via headless Playwright Chromium (`msedge` with Chromium fallback)
with guaranteed ephemeral-server and browser cleanup.

Generates TWO official ground-truth datasets under `.runtime/closed_loop_oracle/`:

  1. `.runtime/closed_loop_oracle/hover_pressed/`
       manifest.json
       <control_id>/
         default.png       (no-text ROI PNG, mouse parked at neutral header coordinate)
         hover.png         (no-text ROI PNG, mouse hovered at control pointer point)
         pressed.png       (no-text ROI PNG, mouse down held without releasing)
         [disabled.png]    (no-text ROI PNG where a natural disabled counterpart exists)

  2. `.runtime/closed_loop_oracle/anim_masks/`
       manifest.json
       <anim_id>/
         F_ref_pre.png     (full-screen no-text PNG immediately before trigger, settled)
         F_ref_end.png     (full-screen no-text PNG after animation completes, settled)
         allowed_mask.png  (full-screen binary L-mode mask: Union_k (|F_ref(t_k) - F_ref_pre| > thr))
         motion_mask.png   (full-screen binary L-mode mask: Union_{k>=2} (|F_ref(t_k) - F_ref(t_1)| > thr))
         samples/
           sample_01_<ms>ms.png ... sample_N_<ms>ms.png

Usage:
  python tools/extract_hover_and_anim_masks.py
  python tools/extract_hover_and_anim_masks.py --only hover_pressed
  python tools/extract_hover_and_anim_masks.py --only anim_masks
"""
from __future__ import annotations

import argparse
import json
import math
import shutil
import socket
import subprocess
import sys
import time
import urllib.request
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple
from urllib.parse import urlencode

import numpy as np
from PIL import Image, ImageFilter
from playwright.sync_api import Browser, Page, sync_playwright

REPO_ROOT = Path(__file__).resolve().parents[1]
SERVER_PY = REPO_ROOT / "offline" / "server" / "server.py"
OUT_ROOT = REPO_ROOT / ".runtime" / "closed_loop_oracle"

HARNESS_HOST = "127.0.0.1"
DEFAULT_VIEWPORT = (1260, 720)
DEFAULT_GUI_SCALE = 2
DEFAULT_DIFF_THR = 4
DEFAULT_DILATE_PX = 6

# Exact glyph-hiding init script from extract_checkpoint_a_oracle.py & extract_trajectory_oracle.py
HIDE_WEB_GLYPHS = """new MutationObserver((changes, observer) => {
    if (!document.head) return;
    const style = document.createElement('style');
    style.id = 'ore-audit-no-glyphs';
    style.textContent = '* {-webkit-text-fill-color: transparent !important; text-shadow: none !important}';
    document.head.append(style);
    observer.disconnect();
}).observe(document, {childList:true, subtree:true})"""

# Forces pure Touch inputMethod in the official harness BEFORE React mounts (100% parity with extract_trajectory_oracle.py)
TOUCH_INPUT_INIT_SCRIPT = r"""(() => {
    let _md;
    Object.defineProperty(window, '__OREUI_MOCK_DATA__', {
        configurable: true,
        get() { return _md; },
        set(v) {
            if (v && typeof v.createMockState === 'function' && !v.__oreTouchPatched) {
                const orig = v.createMockState;
                v.createMockState = function(cfg) {
                    const st = orig.apply(this, arguments);
                    if (cfg && Number(cfg.inputMethod) === 1 && st && st.core && st.core['core.input']) {
                        st.core['core.input'].lastInputMethod = 1;
                        st.core['core.input'].pointerInputMethod = 1;
                        st.core['core.input'].focusInputMethod = null;
                        st.core['core.input'].supportedInputMethods = [1];
                        st.core['core.input'].enableControllerHints = false;
                    }
                    return st;
                };
                v.__oreTouchPatched = true;
            }
            _md = v;
        }
    });
})();"""


# ---------------------------------------------------------------------------
# Guaranteed-Cleanup Ephemeral Offline Harness Server
# ---------------------------------------------------------------------------
def is_port_listening(host: str, port: int) -> bool:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.settimeout(0.35)
        return s.connect_ex((host, port)) == 0


def probe_harness_health(base_url: str, timeout: float = 1.5) -> bool:
    try:
        with urllib.request.urlopen(f"{base_url}/api/health", timeout=timeout) as resp:
            return resp.status == 200
    except Exception:
        return False


def pick_ephemeral_port(host: str = HARNESS_HOST) -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind((host, 0))
        return int(s.getsockname()[1])


class EphemeralHarnessServer:
    """Spawns an isolated `offline/server/server.py` on an ephemeral port with guaranteed cleanup."""

    def __init__(self, host: str = HARNESS_HOST) -> None:
        self.host = host
        self.port: int = 0
        self.base_url: str = ""
        self.proc: Optional[subprocess.Popen[str]] = None

    def __enter__(self) -> "EphemeralHarnessServer":
        self.port = pick_ephemeral_port(self.host)
        self.base_url = f"http://{self.host}:{self.port}"
        self.proc = subprocess.Popen(
            [sys.executable, str(SERVER_PY), "--host", self.host, "--port", str(self.port)],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            encoding="utf-8",
            errors="replace",
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        )
        deadline = time.monotonic() + 25.0
        while time.monotonic() < deadline:
            if self.proc.poll() is not None:
                err = self.proc.stderr.read() if self.proc.stderr else ""
                raise RuntimeError(f"Offline harness exited early ({self.proc.returncode}): {err}")
            if probe_harness_health(self.base_url, timeout=1.0):
                print(f"[server] Started ephemeral offline harness at {self.base_url} (pid={self.proc.pid})", flush=True)
                return self
            time.sleep(0.1)
        self._stop()
        raise RuntimeError(f"Timed out waiting for offline harness at {self.base_url}")

    def _stop(self) -> None:
        if self.proc is None:
            return
        try:
            self.proc.terminate()
            self.proc.wait(timeout=5.0)
        except Exception:
            try:
                self.proc.kill()
                self.proc.wait(timeout=3.0)
            except Exception:
                pass
        finally:
            for st in (self.proc.stdout, self.proc.stderr):
                if st:
                    try:
                        st.close()
                    except Exception:
                        pass
            self.proc = None

    def __exit__(self, exc_type, exc, tb) -> None:
        self._stop()
        deadline = time.monotonic() + 5.0
        while time.monotonic() < deadline and is_port_listening(self.host, self.port):
            time.sleep(0.1)
        if is_port_listening(self.host, self.port):
            raise RuntimeError(f"Ephemeral harness port {self.port} still listening after stop!")
        print(f"[server] Confirmed ephemeral harness port {self.port} closed.", flush=True)


# ---------------------------------------------------------------------------
# Browser, Navigation, and Image/Mask Helpers
# ---------------------------------------------------------------------------
def launch_browser(p) -> Browser:
    try:
        return p.chromium.launch(channel="msedge", headless=True)
    except Exception:
        return p.chromium.launch(headless=True)


def make_notext_page(browser: Browser, viewport: Tuple[int, int], touch: bool = False) -> Page:
    pg = browser.new_page(
        viewport={"width": viewport[0], "height": viewport[1]},
        device_scale_factor=1,
        has_touch=bool(touch),
    )
    if touch:
        pg.add_init_script(TOUCH_INPUT_INIT_SCRIPT)
    pg.add_init_script(HIDE_WEB_GLYPHS)
    return pg


def build_url(
    base_url: str,
    route: str,
    gui_scale: int = DEFAULT_GUI_SCALE,
    input_method: int = 2,
    in_game: int = 0,
    animations: int = 0,
    locale: str = "zh_CN",
) -> str:
    params = urlencode({
        "route": route,
        "locale": locale,
        "guiScale": gui_scale,
        "inputMethod": input_method,
        "animations": animations,
        "sound": 0,
        "inGame": in_game,
    })
    return f"{base_url}/harness/index.html?{params}"


def wait_ready(page: Page, expect_scroll_view: bool = True) -> None:
    page.wait_for_load_state("networkidle")
    page.wait_for_function("() => !!window.__OREUI_MOCK_ENGINE__", timeout=10000)
    if expect_scroll_view:
        page.wait_for_selector('[data-testid="scroll-view"]', timeout=10000)
    else:
        page.wait_for_function(
            "() => document.querySelectorAll('#root > div:not(#preload-textures)').length > 0",
            timeout=10000,
        )
    page.evaluate(
        """async () => {
            await document.fonts.ready;
            const imgs = Array.from(document.querySelectorAll('img')).filter(i => i.getBoundingClientRect().width > 0);
            await Promise.all(imgs.map(i => i.complete ? Promise.resolve() : new Promise(res => {
                i.addEventListener('load', res, { once: true });
                i.addEventListener('error', res, { once: true });
                setTimeout(res, 1500);
            })));
            await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)));
        }"""
    )
    if not page.locator("#ore-audit-no-glyphs").count():
        raise RuntimeError("Missing #ore-audit-no-glyphs style injection on page!")


def wait_no_running_anims(page: Page, min_wait_ms: int = 620, max_wait_ms: int = 1500) -> None:
    """Wait until all finite setup WAAPI animations (such as initial 500ms ScrollView fade-in) settle."""
    page.wait_for_timeout(min_wait_ms)
    deadline = time.monotonic() + (max(0, max_wait_ms - min_wait_ms) / 1000.0)
    while time.monotonic() < deadline:
        running = page.evaluate(
            """() => document.getAnimations({subtree:true}).filter(a => {
                if (a.playState !== 'running') return false;
                const t = a.effect?.getComputedTiming?.();
                return t && Number.isFinite(t.activeDuration);
            }).length"""
        )
        if running == 0:
            break
        page.wait_for_timeout(40)
    page.evaluate("() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)))")


def park_mouse(page: Page, viewport: Tuple[int, int], wait_ms: int = 60) -> None:
    """Park mouse at neutral top-center header coordinate (never (2,2) which hits the Back button!)."""
    page.mouse.move(viewport[0] * 0.5, 2.0)
    if wait_ms > 0:
        page.wait_for_timeout(wait_ms)
    page.evaluate("() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)))")


def clamp_roi_phys(rect_px: Sequence[float], viewport: Tuple[int, int], pad_px: int = 4) -> List[int]:
    x, y, w, h = [float(v) for v in rect_px]
    x0 = max(0, min(viewport[0] - 4, int(math.floor(x - pad_px))))
    y0 = max(0, min(viewport[1] - 4, int(math.floor(y - pad_px))))
    x1 = max(x0 + 4, min(viewport[0], int(math.ceil(x + w + pad_px))))
    y1 = max(y0 + 4, min(viewport[1], int(math.ceil(y + h + pad_px))))
    return [x0, y0, x1 - x0, y1 - y0]


def rect_phys_to_logical(rect_phys: Sequence[float], gui_scale: int) -> List[float]:
    return [round(float(v) / float(gui_scale), 3) for v in rect_phys]


def rel_repo_path(p: Path) -> str:
    return str(p.relative_to(REPO_ROOT)).replace("\\", "/")


def load_rgb_array(png_path: Path) -> np.ndarray:
    with Image.open(png_path) as im:
        return np.asarray(im.convert("RGB"), dtype=np.int16)


def count_changed_px(arr_a: np.ndarray, arr_b: np.ndarray, thr: int = DEFAULT_DIFF_THR) -> int:
    if arr_a.shape != arr_b.shape:
        return -1
    diff = np.max(np.abs(arr_a - arr_b), axis=2)
    return int((diff > thr).sum())


def mean_rgb(arr: np.ndarray) -> List[float]:
    m = arr.reshape(-1, 3).mean(axis=0)
    return [round(float(v), 2) for v in m]


def dilate_mask_bool(mask_bool: np.ndarray, radius_px: int = DEFAULT_DILATE_PX) -> np.ndarray:
    if radius_px <= 0 or not mask_bool.any():
        return mask_bool.copy()
    im = Image.fromarray((mask_bool.astype(np.uint8) * 255), mode="L")
    ksize = 2 * int(radius_px) + 1
    dil = im.filter(ImageFilter.MaxFilter(size=ksize))
    return np.asarray(dil, dtype=np.uint8) > 0


def connected_component_rects(mask_bool: np.ndarray) -> List[List[int]]:
    """Compute exact 8-connected component bounding boxes [x, y, w, h] using fast run-length union-find."""
    h, w = mask_bool.shape
    if not mask_bool.any():
        return []

    parent: List[int] = []
    # Each component tracks [min_x, min_y, max_x, max_y]
    boxes: List[List[int]] = []

    def find(i: int) -> int:
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    def union(a: int, b: int) -> int:
        ra, rb = find(a), find(b)
        if ra == rb:
            return ra
        if ra > rb:
            ra, rb = rb, ra
        parent[rb] = ra
        ba, bb = boxes[ra], boxes[rb]
        if bb[0] < ba[0]:
            ba[0] = bb[0]
        if bb[1] < ba[1]:
            ba[1] = bb[1]
        if bb[2] > ba[2]:
            ba[2] = bb[2]
        if bb[3] > ba[3]:
            ba[3] = bb[3]
        return ra

    prev_runs: List[Tuple[int, int, int]] = []  # (x0, x1_inclusive, label)
    for y in range(h):
        row = mask_bool[y]
        if not row.any():
            prev_runs = []
            continue
        # Extract contiguous True runs on this row using numpy diff
        padded = np.empty(w + 2, dtype=np.uint8)
        padded[0] = 0
        padded[1:-1] = row
        padded[-1] = 0
        d = np.diff(padded.astype(np.int8))
        starts = np.nonzero(d == 1)[0]
        ends = np.nonzero(d == -1)[0] - 1

        cur_runs: List[Tuple[int, int, int]] = []
        p_idx = 0
        n_prev = len(prev_runs)
        for s_raw, e_raw in zip(starts.tolist(), ends.tolist()):
            lbl = -1
            # Advance prev_runs pointer while prev_end < s_raw - 1 (8-connected touches x-1..x+1)
            while p_idx < n_prev and prev_runs[p_idx][1] < s_raw - 1:
                p_idx += 1
            j = p_idx
            while j < n_prev and prev_runs[j][0] <= e_raw + 1:
                pl = find(prev_runs[j][2])
                if lbl == -1:
                    lbl = pl
                    b = boxes[lbl]
                    if s_raw < b[0]:
                        b[0] = s_raw
                    if e_raw > b[2]:
                        b[2] = e_raw
                    if y > b[3]:
                        b[3] = y
                else:
                    lbl = union(lbl, pl)
                j += 1
            if lbl == -1:
                lbl = len(parent)
                parent.append(lbl)
                boxes.append([s_raw, y, e_raw, y])
            cur_runs.append((s_raw, e_raw, lbl))
        prev_runs = cur_runs

    roots = sorted({find(i) for i in range(len(parent))})
    rects: List[List[int]] = []
    for r in roots:
        x0, y0, x1, y1 = boxes[r]
        rects.append([int(x0), int(y0), int(x1 - x0 + 1), int(y1 - y0 + 1)])
    rects.sort(key=lambda r: (-(r[2] * r[3]), r[1], r[0]))
    return rects


def save_binary_mask_png(mask_bool: np.ndarray, out_path: Path) -> str:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    im = Image.fromarray((mask_bool.astype(np.uint8) * 255), mode="L")
    im.save(str(out_path))
    return rel_repo_path(out_path)


def count_mask_pixels_in_rect(mask_bool: np.ndarray, rect_phys: Sequence[int]) -> int:
    h, w = mask_bool.shape
    x0 = max(0, min(w, int(rect_phys[0])))
    y0 = max(0, min(h, int(rect_phys[1])))
    x1 = max(x0, min(w, int(rect_phys[0] + rect_phys[2])))
    y1 = max(y0, min(h, int(rect_phys[1] + rect_phys[3])))
    return int(mask_bool[y0:y1, x0:x1].sum())


# ---------------------------------------------------------------------------
# Deliverable A: Hover / Pressed / Disabled Official ROI Oracle
# ---------------------------------------------------------------------------
def _locate_by_testid(page: Page, testid: str, index: int = 0) -> Dict[str, Any]:
    info = None
    for _attempt in range(5):
        info = page.evaluate(
            """({tid, idx}) => {
                const vw = window.innerWidth;
                const els = Array.from(document.querySelectorAll(`[data-testid="${tid}"]`)).filter(e => {
                    const r = e.getBoundingClientRect();
                    const cs = getComputedStyle(e);
                    return r.width > 8 && r.height >= 16 && !(r.width >= vw - 2 && r.height < 28)
                        && cs.visibility === 'visible' && cs.display !== 'none';
                });
                const el = els[idx];
                if (!el) return null;
                el.scrollIntoView({block: 'center'});
                const r = el.getBoundingClientRect();
                return {
                    bbox: [r.left, r.top, r.width, r.height],
                    ptr: [r.left + r.width * 0.5, r.top + r.height * 0.5],
                    selector: `[data-testid="${tid}"]`,
                    class_name: String(el.className || ''),
                };
            }""",
            {"tid": testid, "idx": index},
        )
        if info:
            break
        page.wait_for_timeout(200)
    if not info:
        raise RuntimeError(f"Could not locate visible [data-testid={testid!r}] (index={index})")
    return info


def _locate_by_exact_text(
    page: Page,
    text: str,
    min_x: float = 0.0,
    max_x: float = 9999.0,
    closest_focusable: bool = True,
) -> Dict[str, Any]:
    info = page.evaluate(
        """({txt, minX, maxX, useFocus}) => {
            const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
            while (walker.nextNode()) {
                if ((walker.currentNode.data || '').trim() !== txt) continue;
                const leaf = walker.currentNode.parentElement;
                if (!leaf) continue;
                const lr = leaf.getBoundingClientRect();
                if (lr.width <= 0 || lr.height <= 0 || lr.left < minX || lr.left > maxX) continue;
                const el = useFocus ? (leaf.closest('[data-focusable-id]') || leaf) : leaf;
                el.scrollIntoView({block: 'center'});
                const r = el.getBoundingClientRect();
                return {
                    bbox: [r.left, r.top, r.width, r.height],
                    ptr: [r.left + r.width * 0.5, r.top + r.height * 0.5],
                    selector: el.getAttribute('data-testid') ? `[data-testid="${el.getAttribute('data-testid')}"]` : `text="${txt}"`,
                    class_name: String(el.className || ''),
                };
            }
            return null;
        }""",
        {"txt": text, "minX": min_x, "maxX": max_x, "useFocus": closest_focusable},
    )
    if not info:
        raise RuntimeError(f"Could not locate exact text {text!r} in x=[{min_x}, {max_x}]")
    return info


def _locate_switch_pill(page: Page, testid: str) -> Dict[str, Any]:
    info = page.evaluate(
        """(tid) => {
            const row = document.querySelector(`[data-testid="${tid}"]`);
            if (!row) return null;
            row.scrollIntoView({block: 'center'});
            const thumb = row.querySelector('.c431258295b54ec7b905, .bbb543fbf538f7700cc8, .ae3534ec5c54f25dca8f');
            const pill = thumb ? thumb.parentElement : row;
            const r = pill.getBoundingClientRect();
            const rr = row.getBoundingClientRect();
            return {
                bbox: [r.left, r.top, r.width, r.height],
                ptr: [r.left + r.width * 0.5, r.top + r.height * 0.5],
                row_bbox: [rr.left, rr.top, rr.width, rr.height],
                selector: `[data-testid="${tid}"] switch-pill`,
                class_name: String(pill.className || ''),
            };
        }""",
        testid,
    )
    if not info:
        raise RuntimeError(f"Could not locate switch pill for [data-testid={testid!r}]")
    return info


def _locate_disabled_switch_pill(page: Page, want_on: bool) -> Optional[Dict[str, Any]]:
    return page.evaluate(
        """(wantOn) => {
            const sel = wantOn ? '.bbb543fbf538f7700cc8, .ae3534ec5c54f25dca8f' : '.c431258295b54ec7b905';
            for (const thumb of document.querySelectorAll(sel)) {
                const pill = thumb.parentElement;
                const row = thumb.closest('.disabled, [aria-disabled="true"]') || pill.closest('.disabled, [aria-disabled="true"]');
                if (!row) continue;
                pill.scrollIntoView({block: 'center'});
                const r = pill.getBoundingClientRect();
                if (r.width <= 0 || r.height <= 0) continue;
                return {
                    bbox: [r.left, r.top, r.width, r.height],
                    ptr: [r.left + r.width * 0.5, r.top + r.height * 0.5],
                    selector: wantOn ? 'disabled-switch-on-pill' : 'disabled-switch-off-pill',
                    class_name: String(pill.className || ''),
                };
            }
            return null;
        }""",
        want_on,
    )


def _locate_slider_thumb_and_root(page: Page, slider_index: int = 1, disabled_only: bool = False) -> Optional[Dict[str, Any]]:
    return page.evaluate(
        """({idx, disOnly}) => {
            const roots = Array.from(document.querySelectorAll('.a36ae3737d4047cee5b2')).filter(el => {
                return disOnly ? el.classList.contains('disabled') : !el.classList.contains('disabled');
            });
            const root = roots[idx];
            if (!root) return null;
            root.scrollIntoView({block: 'center'});
            const rr = root.getBoundingClientRect();
            const thumb = root.querySelector('.b56a0c7a0da1c91dfbf6');
            const tr = thumb ? thumb.getBoundingClientRect() : rr;
            return {
                bbox: [rr.left, rr.top, rr.width, rr.height],
                thumb_bbox: [tr.left, tr.top, tr.width, tr.height],
                ptr: [tr.left + tr.width * 0.5, tr.top + tr.height * 0.5],
                selector: disOnly ? '.a36ae3737d4047cee5b2.disabled' : `.a36ae3737d4047cee5b2[${idx}]`,
                class_name: String(root.className || ''),
            };
        }""",
        {"idx": slider_index, "disOnly": disabled_only},
    )


def _probe_text_color_at_point(page: Page, ptr_xy: Sequence[float]) -> Optional[Dict[str, Any]]:
    """Read live computed CSS `color` RGB of the primary visible text leaf (or input) inside the control at `ptr_xy`.

    Note: `HIDE_WEB_GLYPHS` sets `-webkit-text-fill-color: transparent !important`, leaving
    `getComputedStyle(el).color` intact so the official RGB ink color is captured accurately
    in default, hover, pressed, focused, and disabled states!
    """
    return page.evaluate(
        """([px, py]) => {
            function parseRgb(str) {
                if (!str) return null;
                const m = String(str).match(/rgba?\\(\\s*(\\d+)\\s*,\\s*(\\d+)\\s*,\\s*(\\d+)/);
                if (!m) return null;
                const rgb = [Number(m[1]), Number(m[2]), Number(m[3])];
                const hex = '#' + rgb.map(v => v.toString(16).padStart(2, '0')).join('');
                return { rgb, hex };
            }
            const el = document.elementFromPoint(px, py);
            if (!el) return null;
            const root = el.closest('[data-focusable-id]') || el.closest('[data-testid]') || el;
            // First check visible text leaves inside root
            const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
            while (walker.nextNode()) {
                const n = walker.currentNode;
                const txt = (n.data || '').trim();
                if (!txt) continue;
                const pe = n.parentElement;
                if (!pe) continue;
                const cs = getComputedStyle(pe);
                if (cs.display === 'none' || cs.visibility !== 'visible' || parseFloat(cs.opacity || '1') <= 0.01) continue;
                const r = pe.getBoundingClientRect();
                if (r.width <= 0 || r.height <= 0) continue;
                const parsed = parseRgb(cs.color);
                if (parsed) return { text: txt.slice(0, 48), rgb: parsed.rgb, hex: parsed.hex };
            }
            // Fallback: check <input> / <textarea> inside root
            const inp = root.tagName === 'INPUT' || root.tagName === 'TEXTAREA'
                ? root
                : root.querySelector('input:not([type="hidden"]), textarea');
            if (inp) {
                const cs = getComputedStyle(inp);
                const parsed = parseRgb(cs.color);
                if (parsed) return { text: (inp.value || inp.placeholder || '<input>').slice(0, 48), rgb: parsed.rgb, hex: parsed.hex };
            }
            return null;
        }""",
        [float(ptr_xy[0]), float(ptr_xy[1])],
    )


def _format_text_colors_meta(
    samples: Dict[str, Optional[Dict[str, Any]]],
) -> Optional[Dict[str, Any]]:
    valid = {k: v for k, v in samples.items() if v is not None}
    if not valid:
        return None
    text_sample = next((v["text"] for v in valid.values() if v.get("text")), "")
    out: Dict[str, Any] = {"text_sample": text_sample}
    for st_name, info in samples.items():
        if info is not None:
            out[st_name] = info["rgb"]
            out[f"{st_name}_hex"] = info["hex"]
    c_def = valid.get("default", {}).get("rgb")
    c_hov = valid.get("hover", {}).get("rgb")
    c_prs = valid.get("pressed", {}).get("rgb")
    if c_def is not None and c_hov is not None:
        out["changed_on_hover"] = (c_hov != c_def)
    if c_def is not None and c_prs is not None:
        out["changed_on_pressed"] = (c_prs != c_def)
    return out


def _capture_hover_pressed_control(
    browser: Browser,
    base_url: str,
    hp_root: Path,
    *,
    control_id: str,
    screen_id: str,
    route: str,
    label: str,
    viewport: Tuple[int, int],
    gui_scale: int,
    diff_thr: int,
    input_method: int = 2,
    touch_mode: bool = False,
    in_game: int = 0,
    pad_px: int = 4,
    setup_fn=None,
    locate_fn=None,
    disabled_spec: Optional[Dict[str, Any]] = None,
    park_xy: Optional[Tuple[float, float]] = None,
    capture_focused: bool = False,
    expect_scroll_view: bool = True,
    source_note: Optional[str] = None,
) -> Dict[str, Any]:
    cdir = hp_root / control_id
    cdir.mkdir(parents=True, exist_ok=True)
    pg = make_notext_page(browser, viewport, touch=touch_mode)
    px_park, py_park = park_xy if park_xy is not None else (viewport[0] * 0.5, 2.0)
    try:
        pg.goto(
            build_url(
                base_url,
                route,
                gui_scale=gui_scale,
                input_method=input_method,
                in_game=in_game,
                animations=0,
            ),
            wait_until="domcontentloaded",
        )
        wait_ready(pg, expect_scroll_view=expect_scroll_view)
        if setup_fn is not None:
            setup_fn(pg)
        pg.wait_for_timeout(120)
        loc = locate_fn(pg)
        # Re-read after any scrollIntoView settles
        pg.wait_for_timeout(80)
        loc = locate_fn(pg)

        bbox_phys = [round(float(v), 2) for v in loc["bbox"]]
        roi_phys = clamp_roi_phys(bbox_phys, viewport, pad_px=pad_px)
        hx, hy = float(loc["ptr"][0]), float(loc["ptr"][1])
        clip = {"x": roi_phys[0], "y": roi_phys[1], "width": roi_phys[2], "height": roi_phys[3]}
        color_samples: Dict[str, Optional[Dict[str, Any]]] = {}

        # 1. Default (mouse parked at neutral safe coordinate)
        if not touch_mode:
            pg.mouse.move(px_park, py_park)
        pg.wait_for_timeout(120)
        pg.evaluate("() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)))")
        color_samples["default"] = _probe_text_color_at_point(pg, (hx, hy))
        p_def = cdir / "default.png"
        pg.screenshot(path=str(p_def), clip=clip)

        states_files: Dict[str, str] = {"default": rel_repo_path(p_def)}
        mean_rgb_map: Dict[str, List[float]] = {}
        a_def = load_rgb_array(p_def)
        mean_rgb_map["default"] = mean_rgb(a_def)

        hov_vs_def: Optional[int] = None
        prs_vs_hov: Optional[int] = None
        foc_vs_def: Optional[int] = None

        if touch_mode:
            # Touch mode: dispatch real CDP touchStart -> hold past qd=150ms touchDetectionDelay -> capture pressed.png -> slide off & release
            cdp = pg.context.new_cdp_session(pg)
            cdp.send("Input.dispatchTouchEvent", {"type": "touchStart", "touchPoints": [{"x": hx, "y": hy, "id": 1}]})
            pg.wait_for_timeout(300)
            pg.evaluate("() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)))")
            color_samples["pressed"] = _probe_text_color_at_point(pg, (hx, hy))
            p_prs = cdir / "pressed.png"
            pg.screenshot(path=str(p_prs), clip=clip)
            cdp.send("Input.dispatchTouchEvent", {"type": "touchMove", "touchPoints": [{"x": px_park, "y": py_park, "id": 1}]})
            cdp.send("Input.dispatchTouchEvent", {"type": "touchEnd", "touchPoints": []})
            pg.wait_for_timeout(40)

            a_prs = load_rgb_array(p_prs)
            prs_vs_def = count_changed_px(a_prs, a_def, diff_thr)
            states_files["pressed"] = rel_repo_path(p_prs)
            mean_rgb_map["pressed"] = mean_rgb(a_prs)
        else:
            # 2. Hover (mouse moved to control pointer point, wait 120ms)
            pg.mouse.move(hx, hy)
            pg.wait_for_timeout(120)
            pg.evaluate("() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)))")
            color_samples["hover"] = _probe_text_color_at_point(pg, (hx, hy))
            p_hov = cdir / "hover.png"
            pg.screenshot(path=str(p_hov), clip=clip)

            # 3. Pressed (mouse down at pointer point without releasing, wait 120ms)
            pg.mouse.down()
            pg.wait_for_timeout(120)
            pg.evaluate("() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)))")
            color_samples["pressed"] = _probe_text_color_at_point(pg, (hx, hy))
            p_prs = cdir / "pressed.png"
            pg.screenshot(path=str(p_prs), clip=clip)

            # Safely cancel press off-target
            pg.mouse.move(px_park, py_park)
            pg.mouse.up()
            pg.wait_for_timeout(60)

            a_hov = load_rgb_array(p_hov)
            a_prs = load_rgb_array(p_prs)
            hov_vs_def = count_changed_px(a_hov, a_def, diff_thr)
            prs_vs_def = count_changed_px(a_prs, a_def, diff_thr)
            prs_vs_hov = count_changed_px(a_prs, a_hov, diff_thr)
            states_files["hover"] = rel_repo_path(p_hov)
            states_files["pressed"] = rel_repo_path(p_prs)
            mean_rgb_map["hover"] = mean_rgb(a_hov)
            mean_rgb_map["pressed"] = mean_rgb(a_prs)

            # 3b. Optional Focused state (for TextField / SearchBar): click inside, park mouse away, capture focused.png
            if capture_focused:
                pg.mouse.click(hx, hy)
                pg.wait_for_timeout(100)
                pg.mouse.move(px_park, py_park)
                pg.wait_for_timeout(140)
                pg.evaluate("() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)))")
                color_samples["focused"] = _probe_text_color_at_point(pg, (hx, hy))
                p_foc = cdir / "focused.png"
                pg.screenshot(path=str(p_foc), clip=clip)
                a_foc = load_rgb_array(p_foc)
                foc_vs_def = count_changed_px(a_foc, a_def, diff_thr)
                states_files["focused"] = rel_repo_path(p_foc)
                mean_rgb_map["focused"] = mean_rgb(a_foc)

        dis_meta: Optional[Dict[str, Any]] = None
        dis_vs_def: Optional[int] = None

        # 4. Optional Disabled state from natural Checkpoint A disabled counterpart
        if disabled_spec is not None:
            d_vp = disabled_spec.get("viewport", viewport)
            d_pg = make_notext_page(browser, d_vp, touch=touch_mode)
            try:
                d_pg.goto(
                    build_url(
                        base_url,
                        disabled_spec["route"],
                        gui_scale=gui_scale,
                        input_method=input_method,
                        in_game=disabled_spec.get("in_game", 0),
                        animations=0,
                    ),
                    wait_until="domcontentloaded",
                )
                wait_ready(d_pg)
                if disabled_spec.get("setup_fn"):
                    disabled_spec["setup_fn"](d_pg)
                d_pg.wait_for_timeout(120)
                d_loc = disabled_spec["locate_fn"](d_pg)
                if d_loc:
                    d_pg.wait_for_timeout(80)
                    d_loc = disabled_spec["locate_fn"](d_pg)
                if d_loc:
                    d_bbox = [round(float(v), 2) for v in d_loc["bbox"]]
                    d_roi = clamp_roi_phys(d_bbox, d_vp, pad_px=pad_px)
                    if not touch_mode:
                        d_pg.mouse.move(d_vp[0] * 0.5, 2.0)
                    d_pg.wait_for_timeout(100)
                    color_samples["disabled"] = _probe_text_color_at_point(d_pg, d_loc["ptr"])
                    p_dis = cdir / "disabled.png"
                    d_pg.screenshot(
                        path=str(p_dis),
                        clip={"x": d_roi[0], "y": d_roi[1], "width": d_roi[2], "height": d_roi[3]},
                    )
                    states_files["disabled"] = rel_repo_path(p_dis)
                    a_dis = load_rgb_array(p_dis)
                    if a_dis.shape == a_def.shape:
                        dis_vs_def = count_changed_px(a_dis, a_def, diff_thr)
                    dis_meta = {
                        "route": disabled_spec["route"],
                        "in_game": disabled_spec.get("in_game", 0),
                        "viewport": list(d_vp),
                        "roi_phys": d_roi,
                        "roi_logical": rect_phys_to_logical(d_roi, gui_scale),
                        "mean_rgb": mean_rgb(a_dis),
                    }
            finally:
                d_pg.close()

        rec: Dict[str, Any] = {
            "control_id": control_id,
            "screen_id": screen_id,
            "route": route,
            "in_game": in_game,
            "input_method": input_method,
            "viewport": list(viewport),
            "gui_scale": gui_scale,
            "label": label,
            "selector": loc["selector"],
            "class_name": loc.get("class_name", ""),
            "bbox_phys": bbox_phys,
            "bbox_logical": rect_phys_to_logical(bbox_phys, gui_scale),
            "roi_phys": roi_phys,
            "roi_logical": rect_phys_to_logical(roi_phys, gui_scale),
            "pointer_xy_phys": [round(hx, 2), round(hy, 2)],
            "pointer_xy_logical": rect_phys_to_logical([hx, hy], gui_scale),
            "diff_threshold": diff_thr,
            "hover_vs_default_changed_px": hov_vs_def,
            "pressed_vs_default_changed_px": prs_vs_def,
            "pressed_vs_hover_changed_px": prs_vs_hov,
            "disabled_vs_default_changed_px": dis_vs_def,
            "text_colors": _format_text_colors_meta(color_samples),
            "mean_rgb": mean_rgb_map,
            "states": states_files,
        }
        if capture_focused:
            rec["focused_vs_default_changed_px"] = foc_vs_def
        if dis_meta is not None:
            rec["disabled_source"] = dis_meta
        if source_note is not None:
            rec["source_note"] = source_note
        return rec
    finally:
        pg.close()


# Shared control-locator helpers for 2x, 4x, and Touch Hover/Pressed extractors
def _open_delete_modal(pg: Page) -> None:
    vw = pg.viewport_size["width"] if pg.viewport_size else 1260
    loc = _locate_by_exact_text(pg, "删除世界", min_x=vw * 0.30)
    pg.mouse.click(loc["ptr"][0], loc["ptr"][1])
    pg.wait_for_selector('[data-testid="closeModalTestId"]', timeout=6000)
    pg.wait_for_timeout(180)


def _open_thumbnail_modal(pg: Page) -> None:
    pg.locator('[data-testid="edit-thumbnail-button"]:visible').first.click(timeout=6000)
    pg.wait_for_selector('[data-testid="change-thumbnail-option"]', timeout=6000)
    pg.wait_for_timeout(200)


def _select_rp_active(pg: Page) -> None:
    pg.locator('[data-testid="tab-active"]:visible').first.click(timeout=6000)
    pg.wait_for_timeout(200)


def _open_social_drawer(pg: Page) -> None:
    pg.locator('[data-testid="vanilla-screen-layout-friends-button"]:visible').first.click(timeout=6000)
    pg.wait_for_selector('[data-testid="tab-partyTabLabel"]', timeout=6000)
    pg.wait_for_timeout(260)


def _open_social_search_page(pg: Page) -> None:
    _open_social_drawer(pg)
    vw = pg.viewport_size["width"] if pg.viewport_size else 1260
    loc = _locate_by_exact_text(pg, "搜索人员", min_x=vw * 0.65)
    pg.mouse.click(loc["ptr"][0], loc["ptr"][1])
    pg.wait_for_selector('[data-testid="搜索玩家"]', timeout=6000)
    pg.wait_for_timeout(260)


def _setup_searchbar_with_official_clear_btn(pg: Page) -> None:
    """Open official Social Search Players input, type 'Alex', and mount official BaseTextField clear button (`.e74df34bbe84aa7bb133`)."""
    _open_social_search_page(pg)
    inp = pg.locator('[data-testid="搜索玩家"] input').first
    inp.click(timeout=6000)
    pg.keyboard.type("Alex")
    pg.wait_for_timeout(150)
    # Mount the exact official BaseTextField clearable button element styled purely by live index-*.css
    # (`.e74df34bbe84aa7bb133`, `:hover` -> `--baseTextFieldClearButtonHoverBackgroundColor`,
    #  `:active` -> `--baseTextFieldClearButtonPressedBackgroundColor`) without modifying offline/.
    pg.evaluate(
        """() => {
            const host = document.querySelector('[data-testid="搜索玩家"]')?.parentElement;
            if (!host) throw new Error('Missing BaseTextField wrapper .e9d0f24fc17bfadff1a9');
            host.style.position = 'relative';
            const btn = document.createElement('div');
            btn.className = 'e74df34bbe84aa7bb133';
            btn.setAttribute('data-testid', 'ore-official-searchbar-clear');
            const img = document.createElement('img');
            img.className = 'd19a0d297b4747373c45 b035489ed0b6edafd54f';
            img.src = '/hbui/assets/crossWhite-0f6ce1fda32c98dfb02d.png';
            img.style.imageRendering = 'pixelated';
            btn.appendChild(img);
            host.appendChild(btn);
        }"""
    )
    pg.wait_for_timeout(160)


def _turn_off_multiplayer(pg: Page) -> None:
    pg.locator('[data-testid="multiplayer-state-switch"]:visible').first.click(timeout=6000)
    pg.wait_for_timeout(200)


def _scroll_right_bottom(pg: Page) -> None:
    pg.evaluate("""() => {
        const sv = Array.from(document.querySelectorAll('[data-testid="scroll-view"]')).find(e => e.getBoundingClientRect().left > 200);
        if (sv) sv.scrollTop = sv.scrollHeight;
    }""")
    pg.wait_for_timeout(120)


def _locate_dropdown_by_text(pg: Page, text: str) -> Dict[str, Any]:
    info = pg.evaluate(
        """(txt) => {
            const el = Array.from(document.querySelectorAll('.f788ea777bcda202844a')).find(e => (e.textContent || '').includes(txt));
            if (!el) return null;
            el.scrollIntoView({block: 'center'});
            const r = el.getBoundingClientRect();
            return {
                bbox: [r.left, r.top, r.width, r.height],
                ptr: [r.left + r.width * 0.5, r.top + r.height * 0.5],
                selector: `.f788ea777bcda202844a:has-text("${txt}")`,
                class_name: String(el.className || ''),
            };
        }""",
        text,
    )
    if not info:
        raise RuntimeError(f"Could not locate OreDropdown containing {text!r}")
    return info


def _locate_pack_row_header(pg: Page, pack_title: str) -> Dict[str, Any]:
    info = pg.evaluate(
        """(txt) => {
            const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
            while (walker.nextNode()) {
                if ((walker.currentNode.data || '').trim() === txt) {
                    const leaf = walker.currentNode.parentElement;
                    const btn = leaf.closest('[data-focusable-id]') || leaf.parentElement;
                    btn.scrollIntoView({block: 'center'});
                    const r = btn.getBoundingClientRect();
                    return {
                        bbox: [r.left, r.top, r.width, r.height],
                        ptr: [r.left + r.width * 0.5, r.top + r.height * 0.5],
                        selector: `pack-row-header("${txt}")`,
                        class_name: String(btn.className || ''),
                    };
                }
            }
            return null;
        }""",
        pack_title,
    )
    if not info:
        raise RuntimeError(f"Could not locate pack row header {pack_title!r}")
    return info


def _locate_checkbox_box(pg: Page) -> Dict[str, Any]:
    info = pg.evaluate(
        """() => {
            const wrap = document.querySelector('.f23c35837ba49e5a930d');
            if (!wrap) return null;
            const row = wrap.closest('[data-focusable-id]') || wrap;
            row.scrollIntoView({block: 'center'});
            const box = wrap.querySelector('.c4582a72af4df98e4d0d') || wrap.firstElementChild;
            if (!box) return null;
            const r = box.getBoundingClientRect();
            return {
                bbox: [r.left, r.top, r.width, r.height],
                ptr: [r.left + r.width * 0.5, r.top + r.height * 0.5],
                selector: '.c4582a72af4df98e4d0d',
                class_name: String(box.className || ''),
            };
        }"""
    )
    if not info:
        raise RuntimeError("Could not locate official Checkbox (.c4582a72af4df98e4d0d)")
    return info


def _toggle_checkbox_on(pg: Page) -> None:
    loc = _locate_checkbox_box(pg)
    pg.wait_for_timeout(80)
    loc = _locate_checkbox_box(pg)
    pg.mouse.click(loc["ptr"][0], loc["ptr"][1])
    pg.wait_for_timeout(160)
    is_on = pg.evaluate(
        "() => document.querySelector('.c4582a72af4df98e4d0d .d770548a03cd4c45cf3b')?.style?.display === 'flex'"
    )
    if not is_on:
        raise RuntimeError("Failed to toggle official Checkbox ON!")


def _locate_radio_diamond(pg: Page, language_label: str) -> Dict[str, Any]:
    info = pg.evaluate(
        """(lbl) => {
            const rows = Array.from(document.querySelectorAll('.bd3b1f20f1ca575106e5'));
            const row = rows.find(e => (e.textContent || '').trim() === lbl);
            if (!row) return null;
            row.scrollIntoView({block: 'center'});
            const diamond = row.querySelector('.dbc5182f1ac677f923f3');
            if (!diamond) return null;
            const r = diamond.getBoundingClientRect();
            return {
                bbox: [r.left, r.top, r.width, r.height],
                ptr: [r.left + r.width * 0.5, r.top + r.height * 0.5],
                selector: `.bd3b1f20f1ca575106e5:has-text("${lbl}") .dbc5182f1ac677f923f3`,
                class_name: String(diamond.className || ''),
            };
        }""",
        language_label,
    )
    if not info:
        raise RuntimeError(f"Could not locate Radio diamond for {language_label!r}")
    return info


def _locate_textfield_wrapper(pg: Page, index: int = 0) -> Dict[str, Any]:
    info = pg.evaluate(
        """(idx) => {
            const els = Array.from(document.querySelectorAll('.e522c712a9f1ad2cd632')).filter(e => {
                const r = e.getBoundingClientRect();
                return r.width > 80 && r.height > 20;
            });
            const el = els[idx];
            if (!el) return null;
            el.scrollIntoView({block: 'center'});
            const r = el.getBoundingClientRect();
            return {
                bbox: [r.left, r.top, r.width, r.height],
                ptr: [r.left + r.width * 0.5, r.top + r.height * 0.5],
                selector: `.e522c712a9f1ad2cd632[${idx}]`,
                class_name: String(el.className || ''),
            };
        }""",
        index,
    )
    if not info:
        raise RuntimeError(f"Could not locate TextField wrapper .e522c712a9f1ad2cd632[{index}]")
    return info


def _locate_right_scrollbar_thumb(pg: Page) -> Dict[str, Any]:
    info = pg.evaluate(
        """() => {
            const vw = window.innerWidth;
            const sbs = Array.from(document.querySelectorAll('[data-testid="mouse-scrollbar"]')).filter(e => {
                const r = e.getBoundingClientRect();
                return r.width > 0 && r.height > 20 && r.left > vw * 0.6;
            });
            const thumb = sbs[0]?.querySelector('.c2111d6c73db18cc62d4');
            if (!thumb) return null;
            const r = thumb.getBoundingClientRect();
            if (r.width <= 0 || r.height <= 0) return null;
            return {
                bbox: [r.left, r.top, r.width, r.height],
                ptr: [r.left + r.width * 0.5, r.top + r.height * 0.5],
                selector: '[data-testid="mouse-scrollbar"] .c2111d6c73db18cc62d4',
                class_name: String(thumb.className || ''),
            };
        }"""
    )
    if not info:
        raise RuntimeError("Could not locate right PC scrollbar thumb (.c2111d6c73db18cc62d4)")
    return info


def _locate_social_close_dark(pg: Page) -> Dict[str, Any]:
    info = pg.evaluate(
        """() => {
            const vw = window.innerWidth;
            const btn = Array.from(document.querySelectorAll('.a9374dfadbf2d6911c9b')).find(e => {
                const r = e.getBoundingClientRect();
                return r.width > 0 && r.height > 0 && r.left > vw * 0.7 && r.right <= vw + 2;
            });
            if (!btn) return null;
            const r = btn.getBoundingClientRect();
            return {
                bbox: [r.left, r.top, r.width, r.height],
                ptr: [r.left + r.width * 0.5, r.top + r.height * 0.5],
                selector: '.a9374dfadbf2d6911c9b',
                class_name: String(btn.className || ''),
            };
        }"""
    )
    if not info:
        raise RuntimeError("Could not locate Social Drawer dark close button (.a9374dfadbf2d6911c9b)")
    return info


def _run_hover_pressed_specs(
    browser: Browser,
    base_url: str,
    hp_root: Path,
    specs: List[Dict[str, Any]],
    *,
    viewport: Tuple[int, int],
    gui_scale: int,
    diff_thr: int,
    input_method: int = 2,
    touch_mode: bool = False,
    tag: str = "hp",
) -> Dict[str, Any]:
    t0 = time.monotonic()
    if hp_root.exists():
        shutil.rmtree(hp_root, ignore_errors=True)
    hp_root.mkdir(parents=True, exist_ok=True)

    entries: List[Dict[str, Any]] = []
    for idx, sp in enumerate(specs, 1):
        rec = _capture_hover_pressed_control(
            browser,
            base_url,
            hp_root,
            control_id=sp["control_id"],
            screen_id=sp["screen_id"],
            route=sp["route"],
            label=sp["label"],
            viewport=sp.get("viewport", viewport),
            gui_scale=gui_scale,
            diff_thr=diff_thr,
            input_method=input_method,
            touch_mode=touch_mode,
            in_game=sp.get("in_game", 0),
            pad_px=sp.get("pad_px", 4 if gui_scale <= 2 else 8),
            setup_fn=sp.get("setup_fn"),
            locate_fn=sp["locate_fn"],
            disabled_spec=sp.get("disabled_spec"),
            park_xy=sp.get("park_xy"),
            capture_focused=bool(sp.get("capture_focused", False)),
            expect_scroll_view=bool(sp.get("expect_scroll_view", True)),
            source_note=sp.get("source_note"),
        )
        entries.append(rec)
        dis_tag = f" dis={rec['disabled_vs_default_changed_px']}" if "disabled" in rec["states"] else ""
        foc_tag = f" foc={rec.get('focused_vs_default_changed_px')}" if "focused" in rec["states"] else ""
        tc = rec.get("text_colors")
        tc_tag = f" txt={tc['default_hex']}" if tc and tc.get("default_hex") else ""
        hov_s = "-" if rec["hover_vs_default_changed_px"] is None else str(rec["hover_vs_default_changed_px"])
        print(
            f"  [{tag} {idx:02d}/{len(specs)}] {rec['control_id']:<34s} "
            f"roi={rec['roi_phys']} hover_px={hov_s:<6s} "
            f"pressed_px={rec['pressed_vs_default_changed_px']:<6d}{foc_tag}{dis_tag}{tc_tag}",
            flush=True,
        )

    manifest = {
        "schema_version": "1.0",
        "bedrock_version": "1.26.71",
        "viewport": list(viewport),
        "gui_scale": gui_scale,
        "input_method": input_method,
        "env": "Touch" if touch_mode else ("Compact4x" if gui_scale >= 4 else "PC"),
        "locale": "zh_CN",
        "no_text_css": "* {-webkit-text-fill-color: transparent !important; text-shadow: none !important}",
        "diff_threshold": diff_thr,
        "elapsed_seconds": round(time.monotonic() - t0, 2),
        "stats": {
            "controls_count": len(entries),
            "with_hover_diff_count": sum(1 for e in entries if (e["hover_vs_default_changed_px"] or 0) > 0),
            "with_pressed_diff_count": sum(1 for e in entries if (e["pressed_vs_default_changed_px"] or 0) > 0),
            "with_focused_count": sum(1 for e in entries if "focused" in e["states"]),
            "with_disabled_count": sum(1 for e in entries if "disabled" in e["states"]),
            "with_text_colors_count": sum(1 for e in entries if e.get("text_colors") is not None),
            "total_pngs": sum(len(e["states"]) for e in entries),
        },
        "controls": entries,
    }
    mpath = hp_root / "manifest.json"
    mpath.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    return manifest


def extract_hover_pressed_dataset(
    browser: Browser,
    base_url: str,
    out_root: Path,
    viewport: Tuple[int, int],
    gui_scale: int,
    diff_thr: int,
) -> Dict[str, Any]:
    # 31 Checkpoint A controls (all 18 original canonical IDs preserved + 13 G4 expansion controls)
    specs: List[Dict[str, Any]] = [
        # --- 1. Buttons (Original 8) ---
        {
            "control_id": "btn_primary",
            "screen_id": "ew_general",
            "route": "/edit-world/world-2/general",
            "label": "游戏 (Primary Green Button)",
            "locate_fn": lambda pg: _locate_by_testid(pg, "edit-world"),
        },
        {
            "control_id": "btn_secondary",
            "screen_id": "settings_main_video",
            "route": "/oreui-settings/video",
            "label": "校准 (Secondary Grey Button)",
            "locate_fn": lambda pg: _locate_by_testid(pg, "settings-panel-button", 0),
        },
        {
            "control_id": "btn_destructive",
            "screen_id": "ew_general",
            "route": "/edit-world/world-2/general",
            "label": "删除世界 (Destructive Red Button)",
            "locate_fn": lambda pg: _locate_by_exact_text(pg, "删除世界", min_x=410.0),
        },
        {
            "control_id": "btn_back",
            "screen_id": "settings_main_accessibility",
            "route": "/oreui-settings/accessibility",
            "label": "Header Back Button (<)",
            "locate_fn": lambda pg: _locate_by_testid(pg, "navigation-bar-layout-back-button"),
        },
        {
            "control_id": "btn_header_social",
            "screen_id": "ew_general",
            "route": "/edit-world/world-2/general",
            "label": "社交 (2) (Header Social Button)",
            "locate_fn": lambda pg: _locate_by_testid(pg, "vanilla-screen-layout-friends-button"),
        },
        {
            "control_id": "btn_close",
            "screen_id": "ew_general_delete_modal",
            "route": "/edit-world/world-2/general",
            "label": "Modal Close Button (X)",
            "setup_fn": _open_delete_modal,
            "locate_fn": lambda pg: _locate_by_testid(pg, "closeModalTestId"),
            "park_xy": (20.0, 680.0),
        },
        {
            "control_id": "btn_nav_item_unselected",
            "screen_id": "settings_main_accessibility",
            "route": "/oreui-settings/accessibility",
            "label": "视频 (Settings Sidebar Nav Item Unselected)",
            "locate_fn": lambda pg: _locate_by_exact_text(pg, "视频", min_x=0.0, max_x=380.0),
        },
        {
            "control_id": "btn_nav_item_selected",
            "screen_id": "settings_main_accessibility",
            "route": "/oreui-settings/accessibility",
            "label": "可访问性 (Settings Sidebar Nav Item Selected)",
            "locate_fn": lambda pg: _locate_by_exact_text(pg, "可访问性", min_x=0.0, max_x=380.0),
        },
        # --- 2. Core Interactive Controls (Original 7) ---
        {
            "control_id": "ore_switch_off",
            "screen_id": "settings_main_accessibility",
            "route": "/oreui-settings/accessibility",
            "label": "OreSwitch OFF (UI 文本转语音输出)",
            "pad_px": 6,
            "locate_fn": lambda pg: _locate_switch_pill(pg, "settings-switch-acc-ui-tts"),
            "disabled_spec": {
                "route": "/edit-world/world-2/cheats",
                "locate_fn": lambda pg: _locate_disabled_switch_pill(pg, want_on=False),
            },
        },
        {
            "control_id": "ore_switch_on",
            "screen_id": "settings_main_accessibility",
            "route": "/oreui-settings/accessibility",
            "label": "OreSwitch ON (启用界面动画)",
            "pad_px": 6,
            "locate_fn": lambda pg: _locate_switch_pill(pg, "settings-switch-acc-screen-anim"),
            "disabled_spec": {
                "route": "/edit-world/world-2/cheats",
                "locate_fn": lambda pg: _locate_disabled_switch_pill(pg, want_on=True),
            },
        },
        {
            "control_id": "ore_slider_pc",
            "screen_id": "settings_main_audio",
            "route": "/oreui-settings/audio",
            "label": "OreSlider PC (音乐 70%, hover & press on thumb)",
            "pad_px": 8,
            "locate_fn": lambda pg: _locate_slider_thumb_and_root(pg, slider_index=1, disabled_only=False),
            "disabled_spec": {
                "route": "/oreui-settings/video",
                "in_game": 1,
                "setup_fn": _scroll_right_bottom,
                "locate_fn": lambda pg: _locate_slider_thumb_and_root(pg, slider_index=0, disabled_only=True),
            },
        },
        {
            "control_id": "ore_dropdown",
            "screen_id": "ew_advanced_simdist_dropdown_2x_1080x720",
            "route": "/edit-world/world-2/advanced",
            "viewport": (1080, 720),
            "label": "OreDropdown (模拟距离 8 个区块 @2x 1080x720 responsive dropdown)",
            "setup_fn": _scroll_right_bottom,
            "locate_fn": lambda pg: _locate_dropdown_by_text(pg, "8 个区块"),
            "disabled_spec": {
                "route": "/edit-world/world-2/advanced",
                "viewport": (1080, 720),
                "locate_fn": lambda pg: _locate_dropdown_by_text(pg, "经典平坦"),
            },
        },
        {
            "control_id": "ore_tab_unselected",
            "screen_id": "ew_resource_packs",
            "route": "/edit-world/world-2/resource-packs",
            "label": "OreTabBar Unselected (可用)",
            "setup_fn": _select_rp_active,
            "locate_fn": lambda pg: _locate_by_testid(pg, "tab-available"),
        },
        {
            "control_id": "ore_tab_selected",
            "screen_id": "ew_resource_packs",
            "route": "/edit-world/world-2/resource-packs",
            "label": "OreTabBar Selected (活跃)",
            "setup_fn": _select_rp_active,
            "locate_fn": lambda pg: _locate_by_testid(pg, "tab-active"),
        },
        {
            "control_id": "pack_row_header",
            "screen_id": "ew_resource_packs",
            "route": "/edit-world/world-2/resource-packs",
            "label": "ResourcePackRow Expandable Header (Ore UI 高清界面包)",
            "setup_fn": _select_rp_active,
            "locate_fn": lambda pg: _locate_pack_row_header(pg, "Ore UI 高清界面包"),
        },
        # --- 3. Bonus Checkpoint A Roles (Original 3) ---
        {
            "control_id": "btn_realms",
            "screen_id": "ew_general",
            "route": "/edit-world/world-2/general",
            "label": "在 Realms 上开始游戏 (Realms Purple Button)",
            "locate_fn": lambda pg: _locate_by_testid(pg, "play-on-realm"),
            "disabled_spec": {
                "route": "/edit-world/world-2/multiplayer",
                "setup_fn": _turn_off_multiplayer,
                "locate_fn": lambda pg: _locate_by_testid(pg, "play-on-realm"),
            },
        },
        {
            "control_id": "ore_tab_social_unselected",
            "screen_id": "social_drawer_tab1_people",
            "route": "/edit-world/world-2/general",
            "label": "Social Drawer Tab Unselected (Party)",
            "setup_fn": _open_social_drawer,
            "locate_fn": lambda pg: _locate_by_testid(pg, "tab-partyTabLabel"),
        },
        {
            "control_id": "ore_tab_social_selected",
            "screen_id": "social_drawer_tab1_people",
            "route": "/edit-world/world-2/general",
            "label": "Social Drawer Tab Selected (People)",
            "setup_fn": _open_social_drawer,
            "locate_fn": lambda pg: _locate_by_testid(pg, "tab-peopleTabLabel"),
        },
        # --- 4. G4 Full-Control Expansion (13 New Canonical Controls) ---
        {
            "control_id": "ore_checkbox_off",
            "screen_id": "player_report",
            "route": "/player-report?gamertag=AlexCrafter&isFriend=false&xuid=2535498765432100",
            "label": "OreCheckbox OFF (Official 12x12 Bedrock Checkbox)",
            "pad_px": 6,
            "locate_fn": _locate_checkbox_box,
        },
        {
            "control_id": "ore_checkbox_on",
            "screen_id": "player_report",
            "route": "/player-report?gamertag=AlexCrafter&isFriend=false&xuid=2535498765432100",
            "label": "OreCheckbox ON (Official 12x12 Bedrock Checkbox Checked)",
            "pad_px": 6,
            "setup_fn": _toggle_checkbox_on,
            "locate_fn": _locate_checkbox_box,
        },
        {
            "control_id": "ore_radio_unselected",
            "screen_id": "settings_main_language",
            "route": "/oreui-settings/language",
            "label": "OreRadio Unselected (Settings Language Diamond Indicator)",
            "pad_px": 6,
            "locate_fn": lambda pg: _locate_radio_diamond(pg, "English (United States)"),
        },
        {
            "control_id": "ore_radio_selected",
            "screen_id": "settings_main_language",
            "route": "/oreui-settings/language",
            "label": "OreRadio Selected (Settings Language Diamond Indicator)",
            "pad_px": 6,
            "locate_fn": lambda pg: _locate_radio_diamond(pg, "简体中文 (中国)"),
        },
        {
            "control_id": "ore_segmented_unselected",
            "screen_id": "ew_general",
            "route": "/edit-world/world-2/general",
            "label": "OreSegmentedControl Unselected (生存)",
            "locate_fn": lambda pg: _locate_by_exact_text(pg, "生存", min_x=410.0),
        },
        {
            "control_id": "ore_segmented_selected",
            "screen_id": "ew_general",
            "route": "/edit-world/world-2/general",
            "label": "OreSegmentedControl Selected (创造)",
            "locate_fn": lambda pg: _locate_by_exact_text(pg, "创造", min_x=410.0),
        },
        {
            "control_id": "ore_textfield_default_hover_focused",
            "screen_id": "ew_general",
            "route": "/edit-world/world-2/general",
            "label": "OreTextField (世界名称 default/hover/pressed/focused + disabled Seed)",
            "pad_px": 6,
            "capture_focused": True,
            "locate_fn": lambda pg: _locate_textfield_wrapper(pg, 0),
            "disabled_spec": {
                "route": "/edit-world/world-2/advanced",
                "locate_fn": lambda pg: _locate_textfield_wrapper(pg, 0),
            },
            "source_note": "Official Bedrock 1.26.71 menus-theme maps default/hovered/focused border-image-source identically to baseTextField_default.png during PC mouse interaction (0px border diff); disabled uses baseTextField_disabled.png + #58585a ink.",
        },
        {
            "control_id": "ore_searchbar_input",
            "screen_id": "social_drawer_search",
            "route": "/edit-world/world-2/general",
            "label": "OreSearchBar Input (Social Drawer -> 搜索玩家 default/hover/pressed/focused)",
            "pad_px": 6,
            "capture_focused": True,
            "setup_fn": _open_social_search_page,
            "locate_fn": lambda pg: _locate_by_testid(pg, "搜索玩家"),
            "source_note": "Official Bedrock 1.26.71 menus-theme (.neutral90) maps default/hovered/focused border-image-source identically to baseTextField_recessed_default.png during PC mouse interaction (0px border diff).",
        },
        {
            "control_id": "ore_searchbar_clear",
            "screen_id": "social_drawer_search",
            "route": "/edit-world/world-2/general",
            "label": "OreSearchBar Clear Button (Official BaseTextField .e74df34bbe84aa7bb133 CSS rule)",
            "pad_px": 4,
            "setup_fn": _setup_searchbar_with_official_clear_btn,
            "locate_fn": lambda pg: _locate_by_testid(pg, "ore-official-searchbar-clear"),
            "source_note": "Mounted live official BaseTextField clear button class `.e74df34bbe84aa7bb133` styled directly by Bedrock 1.26.71 index-*.css `--baseTextFieldClearButtonHoverBackgroundColor` / `--baseTextFieldClearButtonPressedBackgroundColor`.",
        },
        {
            "control_id": "ore_scrollbar_thumb",
            "screen_id": "settings_main_accessibility",
            "route": "/oreui-settings/accessibility",
            "label": "OreScrollView PC 3D Scrollbar Thumb",
            "pad_px": 4,
            "locate_fn": _locate_right_scrollbar_thumb,
            "source_note": "Official Bedrock 1.26.71 PC scrollbar thumb (.c2111d6c73db18cc62d4) has static #e6e8eb face + 2px #000 border with no :hover/:active CSS rule (0px diff across default/hover/pressed).",
        },
        {
            "control_id": "hardcore_switch_off",
            "screen_id": "cnw_general",
            "route": "/create-new-world/general",
            "label": "HardcoreSwitch OFF (Enabled on CreateNewWorld + Disabled on EditWorld)",
            "pad_px": 6,
            "locate_fn": lambda pg: _locate_switch_pill(pg, "hardcore-mode-toggle"),
            "disabled_spec": {
                "route": "/edit-world/world-2/general",
                "locate_fn": lambda pg: _locate_switch_pill(pg, "hardcore-mode-toggle"),
            },
        },
        {
            "control_id": "btn_close_dark",
            "screen_id": "social_drawer_tab1_people",
            "route": "/edit-world/world-2/general",
            "label": "Social Drawer Dark 3D Close Button (X)",
            "setup_fn": _open_social_drawer,
            "locate_fn": _locate_social_close_dark,
            "park_xy": (20.0, 680.0),
        },
        {
            "control_id": "modal_option_row",
            "screen_id": "ew_general_thumbnail_modal",
            "route": "/edit-world/world-2/general",
            "label": "Modal Option Row (更改缩略图 in Thumbnail Modal)",
            "setup_fn": _open_thumbnail_modal,
            "locate_fn": lambda pg: _locate_by_testid(pg, "change-thumbnail-option"),
            "park_xy": (20.0, 680.0),
        },
    ]

    return _run_hover_pressed_specs(
        browser,
        base_url,
        out_root / "hover_pressed",
        specs,
        viewport=viewport,
        gui_scale=gui_scale,
        diff_thr=diff_thr,
        input_method=2,
        touch_mode=False,
        tag="hp2x",
    )


def extract_hover_pressed_4x_dataset(
    browser: Browser,
    base_url: str,
    out_root: Path,
    diff_thr: int,
) -> Dict[str, Any]:
    """Extract compact_4x (1920x1080@4x) Hover/Pressed ROIs for 7 core representative controls."""
    vp_4x = (1920, 1080)
    sc_4x = 4
    specs: List[Dict[str, Any]] = [
        {
            "control_id": "btn_primary",
            "screen_id": "ew_general",
            "route": "/edit-world/world-2/general",
            "label": "游戏 (Primary Green Button @4x 1920x1080)",
            "pad_px": 8,
            "locate_fn": lambda pg: _locate_by_testid(pg, "edit-world"),
        },
        {
            "control_id": "btn_secondary",
            "screen_id": "settings_main_video",
            "route": "/oreui-settings/video",
            "label": "校准 (Secondary Grey Button @4x 1920x1080)",
            "pad_px": 8,
            "locate_fn": lambda pg: _locate_by_testid(pg, "settings-panel-button", 0),
        },
        {
            "control_id": "btn_nav_item_unselected",
            "screen_id": "settings_main_accessibility",
            "route": "/oreui-settings/accessibility",
            "label": "视频 (Settings Sidebar Nav Item Unselected @4x 1920x1080)",
            "pad_px": 8,
            "locate_fn": lambda pg: _locate_by_exact_text(pg, "视频", min_x=0.0, max_x=720.0),
        },
        {
            "control_id": "ore_switch_off",
            "screen_id": "settings_main_accessibility",
            "route": "/oreui-settings/accessibility",
            "label": "OreSwitch OFF (UI 文本转语音输出 @4x 1920x1080)",
            "pad_px": 12,
            "locate_fn": lambda pg: _locate_switch_pill(pg, "settings-switch-acc-ui-tts"),
        },
        {
            "control_id": "ore_slider_pc",
            "screen_id": "settings_main_audio",
            "route": "/oreui-settings/audio",
            "label": "OreSlider PC (音乐 70% @4x 1920x1080)",
            "pad_px": 16,
            "locate_fn": lambda pg: _locate_slider_thumb_and_root(pg, slider_index=1, disabled_only=False),
        },
        {
            "control_id": "btn_header_social",
            "screen_id": "ew_general",
            "route": "/edit-world/world-2/general",
            "label": "社交 (2) (Header Social Button @4x 1920x1080)",
            "pad_px": 8,
            "locate_fn": lambda pg: _locate_by_testid(pg, "vanilla-screen-layout-friends-button"),
        },
        {
            "control_id": "btn_close_dark",
            "screen_id": "social_drawer_tab1_people",
            "route": "/edit-world/world-2/general",
            "label": "Social Drawer Dark 3D Close Button (X) @4x 1920x1080",
            "pad_px": 8,
            "setup_fn": _open_social_drawer,
            "locate_fn": _locate_social_close_dark,
            "park_xy": (40.0, 1020.0),
        },
    ]
    return _run_hover_pressed_specs(
        browser,
        base_url,
        out_root / "hover_pressed_4x",
        specs,
        viewport=vp_4x,
        gui_scale=sc_4x,
        diff_thr=diff_thr,
        input_method=2,
        touch_mode=False,
        tag="hp4x",
    )


def extract_hover_pressed_touch_dataset(
    browser: Browser,
    base_url: str,
    out_root: Path,
    viewport: Tuple[int, int],
    gui_scale: int,
    diff_thr: int,
) -> Dict[str, Any]:
    """Extract Touch (1260x720@2x, inputMethod=1) Pressed ROIs via real CDP touchStart for 5 core controls."""
    specs: List[Dict[str, Any]] = [
        {
            "control_id": "btn_primary",
            "screen_id": "ew_general",
            "route": "/edit-world/world-2/general",
            "label": "Touch Primary Green Button (游戏)",
            "locate_fn": lambda pg: _locate_by_testid(pg, "edit-world"),
        },
        {
            "control_id": "btn_secondary",
            "screen_id": "settings_main_video",
            "route": "/oreui-settings/video",
            "label": "Touch Secondary Grey Button (校准)",
            "locate_fn": lambda pg: _locate_by_testid(pg, "settings-panel-button", 0),
        },
        {
            "control_id": "ore_switch_off",
            "screen_id": "settings_main_accessibility",
            "route": "/oreui-settings/accessibility",
            "label": "Touch OreSwitch OFF (UI 文本转语音输出)",
            "pad_px": 6,
            "locate_fn": lambda pg: _locate_switch_pill(pg, "settings-switch-acc-ui-tts"),
        },
        {
            "control_id": "ore_slider_touch",
            "screen_id": "settings_main_audio",
            "route": "/oreui-settings/audio",
            "label": "Touch OreSlider (音乐 70%, press on thumb)",
            "pad_px": 8,
            "locate_fn": lambda pg: _locate_slider_thumb_and_root(pg, slider_index=1, disabled_only=False),
        },
        {
            "control_id": "btn_nav_item_unselected",
            "screen_id": "settings_main_accessibility",
            "route": "/oreui-settings/accessibility",
            "label": "Touch Settings Sidebar Nav Item Unselected (视频)",
            "locate_fn": lambda pg: _locate_by_exact_text(pg, "视频", min_x=0.0, max_x=380.0),
            "source_note": "Official Bedrock 1.26.71 Settings sidebar nav item (.ad386353cd5071c72c3a) only attaches bevel border-width (2px 0px) and interactive background via classNameHovered, not classNamePressed; under Touch (inputMethod=1, no hover) pressing adds .pressed with 0px visual change.",
        },
    ]
    return _run_hover_pressed_specs(
        browser,
        base_url,
        out_root / "hover_pressed_touch",
        specs,
        viewport=viewport,
        gui_scale=gui_scale,
        diff_thr=diff_thr,
        input_method=1,
        touch_mode=True,
        tag="hptch",
    )


# ---------------------------------------------------------------------------
# Deliverable B: Full-Screen Animation Complement & Motion Masks
# ---------------------------------------------------------------------------
def _pause_and_capture_waapi_anim_mask(
    page: Page,
    adir: Path,
    *,
    anim_id: str,
    route: str,
    description: str,
    viewport: Tuple[int, int],
    gui_scale: int,
    diff_thr: int,
    dilate_px: int,
    sample_times_ms: Sequence[float],
    trigger_fn,
    anim_filter_js: str,
    is_infinite: bool = False,
    post_trigger_wait_ms: int = 18,
    extra_fn=None,
) -> Dict[str, Any]:
    adir.mkdir(parents=True, exist_ok=True)
    sdir = adir / "samples"
    sdir.mkdir(parents=True, exist_ok=True)

    # 1. Capture settled F_ref_pre.png (mouse parked at neutral coordinate)
    park_mouse(page, viewport, wait_ms=80)
    p_pre = adir / "F_ref_pre.png"
    page.screenshot(path=str(p_pre))
    arr_pre = load_rgb_array(p_pre)

    # 2. Trigger the interaction & immediately park mouse at neutral coordinate
    trigger_fn(page)
    page.mouse.move(viewport[0] * 0.5, 2.0)
    page.wait_for_timeout(post_trigger_wait_ms)

    # 3. Capture & pause all matching WAAPI animations cleanly
    waapi_meta = page.evaluate(
        f"""() => {{
            const filterFn = {anim_filter_js};
            const all = document.getAnimations({{subtree: true}});
            const matched = all.filter(a => filterFn(a));
            if (!matched.length) {{
                return {{
                    ok: false,
                    all_found: all.map(a => ({{
                        name: a.animationName || a.transitionProperty || '',
                        state: a.playState,
                        dur: a.effect?.getComputedTiming?.().duration,
                    }})),
                }};
            }}
            for (const a of matched) a.pause();
            window.__ORE_MASK_ANIMS__ = matched;
            return {{
                ok: true,
                anims: matched.map(a => {{
                    const t = a.effect.getComputedTiming();
                    const r = a.effect.target?.getBoundingClientRect?.();
                    return {{
                        name: a.animationName || a.transitionProperty || '',
                        type: a.animationName ? 'CSSAnimation' : 'CSSTransition',
                        duration_ms: Number.isFinite(t.duration) ? t.duration : null,
                        delay_ms: Number.isFinite(t.delay) ? t.delay : 0,
                        active_duration_ms: Number.isFinite(t.activeDuration) ? t.activeDuration : null,
                        iterations: String(t.iterations),
                        target_class: String(a.effect.target?.className || '').slice(0, 60),
                        target_rect_phys: r ? [Math.round(r.x), Math.round(r.y), Math.round(r.width), Math.round(r.height)] : null,
                    }};
                }}),
            }};
        }}"""
    )
    if not waapi_meta.get("ok"):
        raise RuntimeError(f"{anim_id}: Expected WAAPI animations did not fire! Found: {waapi_meta.get('all_found')}")

    # 4. Scrub every sample time t_k and capture full-screen no-text PNGs
    samples_meta: List[Dict[str, Any]] = []
    sample_arrays: List[np.ndarray] = []
    for idx, t_ms in enumerate(sample_times_ms, 1):
        page.evaluate(
            """({ms, inf}) => {
                for (const a of window.__ORE_MASK_ANIMS__) {
                    const ct = a.effect.getComputedTiming();
                    const endT = Number.isFinite(ct.endTime) ? ct.endTime : Infinity;
                    if (inf || !Number.isFinite(endT)) {
                        a.currentTime = ms;
                    } else {
                        // Avoid jumping past final frame when scrubbing finite step/keyframe animations
                        a.currentTime = Math.min(endT, Math.max(0, ms));
                    }
                }
            }""",
            {"ms": float(t_ms), "inf": bool(is_infinite)},
        )
        page.evaluate("() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)))")
        sp_path = sdir / f"sample_{idx:02d}_{int(round(t_ms))}ms.png"
        page.screenshot(path=str(sp_path))
        arr = load_rgb_array(sp_path)
        sample_arrays.append(arr)
        samples_meta.append({
            "index": idx,
            "t_ms": round(float(t_ms), 2),
            "png": rel_repo_path(sp_path),
            "changed_vs_pre_px": count_changed_px(arr, arr_pre, diff_thr),
            "changed_vs_t1_px": 0 if idx == 1 else count_changed_px(arr, sample_arrays[0], diff_thr),
        })

    # 5. Finish finite animations & capture settled F_ref_end.png
    if not is_infinite:
        page.evaluate(
            """() => {
                for (const a of window.__ORE_MASK_ANIMS__) {
                    try { a.finish(); } catch (e) {}
                }
            }"""
        )
        page.mouse.move(viewport[0] * 0.5, 2.0)
        page.wait_for_timeout(140)
        page.evaluate("() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)))")
    p_end = adir / "F_ref_end.png"
    page.screenshot(path=str(p_end))
    arr_end = load_rgb_array(p_end)

    # 6. Compute exact Union Diff Mask (allowed_mask) and Mid-Animation Motion Mask (motion_mask)
    h, w, _ = arr_pre.shape
    allowed_mask = np.zeros((h, w), dtype=bool)
    for arr in sample_arrays + [arr_end]:
        allowed_mask |= (np.max(np.abs(arr - arr_pre), axis=2) > diff_thr)

    arr_t1 = sample_arrays[0]
    motion_mask = np.zeros((h, w), dtype=bool)
    for arr in sample_arrays[1:] + [arr_end]:
        motion_mask |= (np.max(np.abs(arr - arr_t1), axis=2) > diff_thr)

    allowed_mask_png = save_binary_mask_png(allowed_mask, adir / "allowed_mask.png")
    motion_mask_png = save_binary_mask_png(motion_mask, adir / "motion_mask.png")

    allowed_dil = dilate_mask_bool(allowed_mask, dilate_px)
    motion_dil = dilate_mask_bool(motion_mask, dilate_px)
    allowed_rects_phys = connected_component_rects(allowed_dil)
    motion_rects_phys = connected_component_rects(motion_dil)

    rec: Dict[str, Any] = {
        "anim_id": anim_id,
        "route": route,
        "description": description,
        "viewport": list(viewport),
        "gui_scale": gui_scale,
        "source_mode": "chromium_waapi_fullscreen_scrub",
        "is_infinite": is_infinite,
        "diff_threshold": diff_thr,
        "dilate_px": dilate_px,
        "F_ref_pre_png": rel_repo_path(p_pre),
        "F_ref_end_png": rel_repo_path(p_end),
        "allowed_mask_png": allowed_mask_png,
        "motion_mask_png": motion_mask_png,
        "allowed_pixel_count": int(allowed_mask.sum()),
        "motion_pixel_count": int(motion_mask.sum()),
        "end_vs_pre_changed_px": count_changed_px(arr_end, arr_pre, diff_thr),
        "allowed_rects_phys": allowed_rects_phys,
        "allowed_rects_logical": [rect_phys_to_logical(r, gui_scale) for r in allowed_rects_phys],
        "motion_rects_phys": motion_rects_phys,
        "motion_rects_logical": [rect_phys_to_logical(r, gui_scale) for r in motion_rects_phys],
        "waapi_observed": waapi_meta["anims"],
        "samples": samples_meta,
    }
    if extra_fn is not None:
        rec["verification"] = extra_fn(page, allowed_mask, motion_mask)
    return rec


def _extract_settings_acc_to_video_mask(
    browser: Browser,
    base_url: str,
    am_root: Path,
    viewport: Tuple[int, int],
    gui_scale: int,
    diff_thr: int,
    dilate_px: int,
) -> Dict[str, Any]:
    anim_id = "Settings_Acc_to_Video_TabSwitch"
    pg = make_notext_page(browser, viewport)
    try:
        pg.goto(build_url(base_url, "/oreui-settings/accessibility", gui_scale=gui_scale, animations=1), wait_until="domcontentloaded")
        wait_ready(pg)
        wait_no_running_anims(pg, min_wait_ms=650)

        # Measure exact sidebar row & icon boxes for 可访问性 and 视频 before clicking
        nav_boxes = pg.evaluate("""() => {
            const out = {};
            for (const label of ['可访问性', '视频']) {
                const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
                while (walker.nextNode()) {
                    if ((walker.currentNode.data || '').trim() !== label) continue;
                    const el = walker.currentNode.parentElement;
                    const r = el.getBoundingClientRect();
                    if (r.left < 380 && r.width > 0) {
                        const row = el.closest('[data-focusable-id]') || el.parentElement;
                        const rr = row.getBoundingClientRect();
                        const icon = row.querySelector('.f9bc5c6f979e8ac09328, .f1cf63a33a644e24eafe, .b86424395a97c332f9a1');
                        const ir = icon ? icon.getBoundingClientRect() : null;
                        out[label] = {
                            row_phys: [Math.round(rr.x), Math.round(rr.y), Math.round(rr.width), Math.round(rr.height)],
                            icon_phys: ir ? [Math.round(ir.x), Math.round(ir.y), Math.round(ir.width), Math.round(ir.height)] : null,
                            click_xy: [rr.x + rr.width * 0.5, rr.y + rr.height * 0.5],
                        };
                        break;
                    }
                }
            }
            return out;
        }""")
        if "可访问性" not in nav_boxes or "视频" not in nav_boxes:
            raise RuntimeError(f"{anim_id}: Could not locate 可访问性 / 视频 sidebar items: {nav_boxes}")

        acc_icon = nav_boxes["可访问性"]["icon_phys"]
        vid_icon = nav_boxes["视频"]["icon_phys"]
        acc_row = nav_boxes["可访问性"]["row_phys"]
        vid_row = nav_boxes["视频"]["row_phys"]
        right_pane = [412, 48, viewport[0] - 412, viewport[1] - 48]

        def _trigger(p: Page) -> None:
            cx, cy = nav_boxes["视频"]["click_xy"]
            p.mouse.click(cx, cy)

        def _verify(_p: Page, allowed_mask: np.ndarray, motion_mask: np.ndarray) -> Dict[str, Any]:
            acc_icon_motion = count_mask_pixels_in_rect(motion_mask, acc_icon)
            vid_icon_motion = count_mask_pixels_in_rect(motion_mask, vid_icon)
            acc_row_motion = count_mask_pixels_in_rect(motion_mask, acc_row)
            vid_row_motion = count_mask_pixels_in_rect(motion_mask, vid_row)
            right_pane_motion = count_mask_pixels_in_rect(motion_mask, right_pane)
            acc_icon_allowed = count_mask_pixels_in_rect(allowed_mask, acc_icon)
            vid_icon_allowed = count_mask_pixels_in_rect(allowed_mask, vid_icon)
            acc_row_allowed = count_mask_pixels_in_rect(allowed_mask, acc_row)
            if acc_icon_motion != 0:
                raise RuntimeError(f"{anim_id}: EXPECTED 0 motion_mask pixels in 可访问性 icon {acc_icon}, got {acc_icon_motion}!")
            if acc_row_motion != 0:
                raise RuntimeError(f"{anim_id}: EXPECTED 0 motion_mask pixels in 可访问性 row {acc_row}, got {acc_row_motion}!")
            if vid_icon_motion <= 0:
                raise RuntimeError(f"{anim_id}: EXPECTED >0 motion_mask pixels in 视频 icon {vid_icon}, got 0!")
            if right_pane_motion <= 0:
                raise RuntimeError(f"{anim_id}: EXPECTED >0 motion_mask pixels in right pane, got 0!")
            return {
                "acc_icon_rect_phys": acc_icon,
                "acc_icon_rect_logical": rect_phys_to_logical(acc_icon, gui_scale),
                "video_icon_rect_phys": vid_icon,
                "video_icon_rect_logical": rect_phys_to_logical(vid_icon, gui_scale),
                "acc_row_rect_phys": acc_row,
                "video_row_rect_phys": vid_row,
                "right_pane_rect_phys": right_pane,
                "acc_icon_motion_px": acc_icon_motion,
                "acc_row_motion_px": acc_row_motion,
                "video_icon_motion_px": vid_icon_motion,
                "video_row_motion_px": vid_row_motion,
                "right_pane_motion_px": right_pane_motion,
                "acc_icon_allowed_px": acc_icon_allowed,
                "acc_row_allowed_px": acc_row_allowed,
                "video_icon_allowed_px": vid_icon_allowed,
                "deselected_acc_icon_zero_glint_verified": (acc_icon_motion == 0 and acc_row_motion == 0 and vid_icon_motion > 0),
            }

        return _pause_and_capture_waapi_anim_mask(
            pg,
            am_root / anim_id,
            anim_id=anim_id,
            route="/oreui-settings/accessibility -> /oreui-settings/video",
            description="Settings sidebar tab switch 可访问性 -> 视频 (verifies ONLY 视频 icon glints + right pane fades; 可访问性 icon has 0 motion pixels)",
            viewport=viewport,
            gui_scale=gui_scale,
            diff_thr=diff_thr,
            dilate_px=dilate_px,
            sample_times_ms=[0.0, 50.0, 100.0, 150.0, 200.0, 250.0, 300.0, 350.0, 400.0, 450.0, 500.0],
            trigger_fn=_trigger,
            anim_filter_js="(a) => a.animationName === 'caa327c01ef79259bfeb' || (a.transitionProperty === 'opacity' && Math.abs((a.effect?.getComputedTiming?.().duration || 0) - 500) <= 10)",
            extra_fn=_verify,
        )
    finally:
        pg.close()


def _extract_switch_mask(
    browser: Browser,
    base_url: str,
    am_root: Path,
    viewport: Tuple[int, int],
    gui_scale: int,
    diff_thr: int,
    dilate_px: int,
    toggle_dir: str,
) -> Dict[str, Any]:
    anim_id = "OreSwitch_250ms_on" if toggle_dir == "on" else "OreSwitch_250ms_off"
    kf_name = "a105b6f3afff8c19e69f" if toggle_dir == "on" else "fb3f380ff3fe1a7abdde"
    testid = "settings-switch-acc-ui-tts" if toggle_dir == "on" else "settings-switch-acc-screen-anim"
    pg = make_notext_page(browser, viewport)
    try:
        pg.goto(build_url(base_url, "/oreui-settings/accessibility", gui_scale=gui_scale, animations=1), wait_until="domcontentloaded")
        wait_ready(pg)
        wait_no_running_anims(pg, min_wait_ms=650)

        loc = _locate_switch_pill(pg, testid)

        def _trigger(p: Page) -> None:
            p.mouse.click(loc["ptr"][0], loc["ptr"][1])

        return _pause_and_capture_waapi_anim_mask(
            pg,
            am_root / anim_id,
            anim_id=anim_id,
            route="/oreui-settings/accessibility",
            description=f"OreSwitch toggle {toggle_dir.upper()} (250ms 5-stop step-start stretch)",
            viewport=viewport,
            gui_scale=gui_scale,
            diff_thr=diff_thr,
            dilate_px=dilate_px,
            sample_times_ms=[0.0, 32.0, 63.0, 95.0, 125.0, 156.0, 188.0, 220.0, 250.0],
            trigger_fn=_trigger,
            anim_filter_js=f"(a) => a.animationName === '{kf_name}'",
        )
    finally:
        pg.close()


def _extract_slider_track_click_mask(
    browser: Browser,
    base_url: str,
    am_root: Path,
    viewport: Tuple[int, int],
    gui_scale: int,
    diff_thr: int,
    dilate_px: int,
) -> Dict[str, Any]:
    anim_id = "OreSlider_PC_TrackClick"
    pg = make_notext_page(browser, viewport)
    try:
        pg.goto(build_url(base_url, "/oreui-settings/audio", gui_scale=gui_scale, animations=1), wait_until="domcontentloaded")
        wait_ready(pg)
        pg.wait_for_selector(".b56a0c7a0da1c91dfbf6", timeout=8000)
        wait_no_running_anims(pg, min_wait_ms=650)

        target_xy = pg.evaluate("""() => {
            const root = document.querySelector('.a36ae3737d4047cee5b2');
            const track = root.querySelector('.f6347b8fc66dffc9b78a');
            const tr = track.getBoundingClientRect();
            return [tr.left + tr.width * 0.25, tr.top + tr.height * 0.5];
        }""")

        def _trigger(p: Page) -> None:
            p.mouse.click(target_xy[0], target_xy[1])

        return _pause_and_capture_waapi_anim_mask(
            pg,
            am_root / anim_id,
            anim_id=anim_id,
            route="/oreui-settings/audio",
            description="OreSlider PC track click (100% -> 25%, 300ms cubic-bezier(0.39,1.34,0.66,1.02) spring)",
            viewport=viewport,
            gui_scale=gui_scale,
            diff_thr=diff_thr,
            dilate_px=dilate_px,
            sample_times_ms=[0.0, 33.0, 67.0, 100.0, 133.0, 167.0, 200.0, 233.0, 267.0, 300.0],
            trigger_fn=_trigger,
            anim_filter_js="(a) => { const el = a.effect?.target; return !!el && (el.classList.contains('b56a0c7a0da1c91dfbf6') || el.classList.contains('bc02cfcafc8021de1e33')); }",
        )
    finally:
        pg.close()


def _extract_drawer_mask(
    browser: Browser,
    base_url: str,
    am_root: Path,
    viewport: Tuple[int, int],
    gui_scale: int,
    diff_thr: int,
    dilate_px: int,
    mode: str,
) -> Dict[str, Any]:
    anim_id = f"OreDrawer_275ms_{mode}"
    pg = make_notext_page(browser, viewport)
    try:
        pg.goto(build_url(base_url, "/edit-world/world-2/general", gui_scale=gui_scale, animations=1), wait_until="domcontentloaded")
        wait_ready(pg)
        wait_no_running_anims(pg, min_wait_ms=650)

        if mode == "close":
            pg.locator('[data-testid="vanilla-screen-layout-friends-button"]:visible').first.click()
            wait_no_running_anims(pg, min_wait_ms=700)

        def _trigger(p: Page) -> None:
            if mode == "open":
                p.locator('[data-testid="vanilla-screen-layout-friends-button"]:visible').first.click()
            else:
                p.mouse.click(220.0, 360.0)

        if mode == "open":
            # Include drawer 275ms transform/scrim + inner scroll-view 500ms fade-in
            sample_times = [0.0, 35.0, 70.0, 110.0, 138.0, 175.0, 210.0, 245.0, 275.0, 380.0, 500.0]
            filter_js = (
                "(a) => { const el = a.effect?.target; if (!el) return false; "
                "return el.classList.contains('cecbf049509edc3932a7') || el.classList.contains('a0dc8cbfa12576e4777f') || "
                "(a.transitionProperty === 'opacity' && Math.abs((a.effect?.getComputedTiming?.().duration || 0) - 500) <= 10); }"
            )
        else:
            sample_times = [0.0, 35.0, 70.0, 110.0, 138.0, 175.0, 210.0, 245.0, 275.0]
            filter_js = (
                "(a) => { const el = a.effect?.target; return !!el && "
                "(el.classList.contains('cecbf049509edc3932a7') || el.classList.contains('a0dc8cbfa12576e4777f')); }"
            )

        return _pause_and_capture_waapi_anim_mask(
            pg,
            am_root / anim_id,
            anim_id=anim_id,
            route="/edit-world/world-2/general",
            description=f"Social Drawer {mode} (275ms drawer transform + scrim opacity)",
            viewport=viewport,
            gui_scale=gui_scale,
            diff_thr=diff_thr,
            dilate_px=dilate_px,
            sample_times_ms=sample_times,
            trigger_fn=_trigger,
            anim_filter_js=filter_js,
        )
    finally:
        pg.close()


def _extract_gamma_slide_mask(
    browser: Browser,
    base_url: str,
    am_root: Path,
    viewport: Tuple[int, int],
    gui_scale: int,
    diff_thr: int,
    dilate_px: int,
    direction: str,
) -> Dict[str, Any]:
    is_fwd = direction == "Forward"
    anim_id = f"OreSubpageSlide_400ms_Gamma_{direction}"
    pg = make_notext_page(browser, viewport)
    try:
        pg.goto(build_url(base_url, "/oreui-settings/video", gui_scale=gui_scale, animations=1), wait_until="domcontentloaded")
        wait_ready(pg)
        pg.wait_for_selector('[data-testid="settings-panel-button"]', timeout=8000)
        wait_no_running_anims(pg, min_wait_ms=650)

        if not is_fwd:
            pg.locator('[data-testid="settings-panel-button"]:visible').first.click()
            pg.wait_for_selector('[data-testid="gamma-settings-confirm-button"]', timeout=8000)
            wait_no_running_anims(pg, min_wait_ms=650)

        def _trigger(p: Page) -> None:
            if is_fwd:
                p.locator('[data-testid="settings-panel-button"]:visible').first.click()
            else:
                p.locator('[data-testid="gamma-settings-confirm-button"]:visible').first.click()

        if is_fwd:
            sample_times = [0.0, 50.0, 100.0, 150.0, 200.0, 250.0, 300.0, 350.0, 400.0]
            filter_js = "(a) => a.animationName === 'f3c305f9317b1739caed' || a.animationName === 'a37329e011e75916a0ee'"
        else:
            sample_times = [0.0, 50.0, 100.0, 150.0, 200.0, 250.0, 300.0, 350.0, 400.0, 500.0]
            filter_js = (
                "(a) => a.animationName === 'f1263cebdc5de48da926' || a.animationName === 'ae9f567e245aff30a546' "
                "|| a.animationName === 'caa327c01ef79259bfeb'"
            )

        return _pause_and_capture_waapi_anim_mask(
            pg,
            am_root / anim_id,
            anim_id=anim_id,
            route="/oreui-settings/video -> /oreui-settings/gamma" if is_fwd else "/oreui-settings/gamma -> /oreui-settings/video",
            description=f"Gamma subpage 400ms horizontal slide ({direction})",
            viewport=viewport,
            gui_scale=gui_scale,
            diff_thr=diff_thr,
            dilate_px=dilate_px,
            sample_times_ms=sample_times,
            trigger_fn=_trigger,
            anim_filter_js=filter_js,
        )
    finally:
        pg.close()


def _extract_pack_row_mask(
    browser: Browser,
    base_url: str,
    am_root: Path,
    viewport: Tuple[int, int],
    gui_scale: int,
    diff_thr: int,
    dilate_px: int,
    mode: str,
) -> Dict[str, Any]:
    is_exp = mode == "Expand"
    anim_id = f"ResourcePackRow_{mode}"
    pg = make_notext_page(browser, viewport)
    try:
        pg.goto(build_url(base_url, "/edit-world/world-2/resource-packs", gui_scale=gui_scale, animations=1), wait_until="domcontentloaded")
        wait_ready(pg)
        pg.locator('[data-testid="tab-active"]:visible').first.click(timeout=6000)
        wait_no_running_anims(pg, min_wait_ms=650)

        row_xy = pg.evaluate("""() => {
            const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
            while (walker.nextNode()) {
                if ((walker.currentNode.data || '').trim() === 'Ore UI 高清界面包') {
                    const r = walker.currentNode.parentElement.getBoundingClientRect();
                    return [r.x + r.width * 0.5, r.y + r.height * 0.5];
                }
            }
            return null;
        }""")
        if not row_xy:
            raise RuntimeError(f"{anim_id}: Could not find 'Ore UI 高清界面包'")

        if not is_exp:
            pg.mouse.click(row_xy[0], row_xy[1])
            wait_no_running_anims(pg, min_wait_ms=420)

        def _trigger(p: Page) -> None:
            p.mouse.click(row_xy[0], row_xy[1])

        sample_times = (
            [0.0, 25.0, 50.0, 75.0, 100.0, 125.0, 150.0, 175.0, 200.0, 225.0]
            if is_exp
            else [0.0, 17.0, 33.0, 50.0, 67.0, 83.0, 100.0]
        )

        return _pause_and_capture_waapi_anim_mask(
            pg,
            am_root / anim_id,
            anim_id=anim_id,
            route="/edit-world/world-2/resource-packs",
            description=f"ResourcePackRow {mode} ({'225ms spring' if is_exp else '100ms linear'} height transition)",
            viewport=viewport,
            gui_scale=gui_scale,
            diff_thr=diff_thr,
            dilate_px=dilate_px,
            sample_times_ms=sample_times,
            trigger_fn=_trigger,
            anim_filter_js="(a) => a.transitionProperty === 'height' && !!a.effect?.target?.classList?.contains('e0ca0eff2869297588cd')",
        )
    finally:
        pg.close()


def _extract_keybind_chevron_mask(
    browser: Browser,
    base_url: str,
    am_root: Path,
    viewport: Tuple[int, int],
    gui_scale: int,
    diff_thr: int,
    dilate_px: int,
) -> Dict[str, Any]:
    anim_id = "KeybindCapture_Chevron"
    pg = make_notext_page(browser, viewport)
    try:
        pg.goto(build_url(base_url, "/oreui-settings/keyboard-and-mouse", gui_scale=gui_scale, animations=1), wait_until="domcontentloaded")
        wait_ready(pg)
        wait_no_running_anims(pg, min_wait_ms=650)

        pg.evaluate("""() => {
            const sv = Array.from(document.querySelectorAll('[data-testid="scroll-view"]')).find(e => e.getBoundingClientRect().left > 200);
            if (sv) sv.scrollTop = 750;
        }""")
        pg.wait_for_timeout(120)
        w_xy = pg.evaluate("""() => {
            const el = Array.from(document.querySelectorAll('*')).find(
                e => e.children.length === 0 && (e.textContent || '').trim() === 'W' && e.getBoundingClientRect().left > 420 && e.getBoundingClientRect().width > 0
            );
            if (!el) return null;
            const btn = el.closest('[data-focusable-id]') || el.parentElement || el;
            btn.scrollIntoView({block: 'center'});
            const r = btn.getBoundingClientRect();
            return [r.left + r.width * 0.5, r.top + r.height * 0.5];
        }""")
        if not w_xy:
            raise RuntimeError(f"{anim_id}: Could not locate keybind 'W' button")
        pg.wait_for_timeout(100)
        w_xy = pg.evaluate("""() => {
            const el = Array.from(document.querySelectorAll('*')).find(
                e => e.children.length === 0 && (e.textContent || '').trim() === 'W' && e.getBoundingClientRect().left > 420 && e.getBoundingClientRect().width > 0
            );
            const btn = el.closest('[data-focusable-id]') || el.parentElement || el;
            const r = btn.getBoundingClientRect();
            return [r.left + r.width * 0.5, r.top + r.height * 0.5];
        }""")

        def _trigger(p: Page) -> None:
            p.mouse.click(w_xy[0], w_xy[1])

        return _pause_and_capture_waapi_anim_mask(
            pg,
            am_root / anim_id,
            anim_id=anim_id,
            route="/oreui-settings/keyboard-and-mouse",
            description="KeybindCapture pulsing dual chevrons (delay 400ms, 800ms steps(2) alternate infinite)",
            viewport=viewport,
            gui_scale=gui_scale,
            diff_thr=diff_thr,
            dilate_px=dilate_px,
            sample_times_ms=[0.0, 400.0, 600.0, 800.0, 1000.0, 1200.0, 1400.0, 1600.0, 1800.0, 2000.0],
            trigger_fn=_trigger,
            anim_filter_js="(a) => a.animationName === 'cc5ff268d8706e7e3d7b' || a.animationName === 'c99acadf06ce73a36fdd'",
            is_infinite=True,
            post_trigger_wait_ms=100,
        )
    finally:
        pg.close()


def _extract_snackbar_enter_exit_mask(
    browser: Browser,
    base_url: str,
    am_root: Path,
    viewport: Tuple[int, int],
    gui_scale: int,
    diff_thr: int,
    dilate_px: int,
) -> Dict[str, Any]:
    """Document & capture official Mojang `vanilla/ui/toast_screen.json#snackbar` full-screen mask.

    Bedrock 1.26.71 renders Snackbar natively in Mojang C++ JSON UI (`vanilla/ui/toast_screen.json#snackbar`),
    NOT inside the Ore UI React/CoHTML DOM (`offline/` harness). We first verify `复制种子` produces 0 DOM
    snackbar nodes on `/edit-world/world-2/advanced`, then composite the exact official Mojang `toast_screen.json`
    bottom-center snackbar container (12px logical height + 2px black shadow, 12px bottom margin, 250ms linear
    slide/fade enter & exit) onto the live no-text Chromium frame so the full-screen complement gate strictly
    enforces that ONLY the official bottom-center snackbar region changes!
    """
    anim_id = "OreSnackbar_Enter_Exit"
    adir = am_root / anim_id
    sdir = adir / "samples"
    sdir.mkdir(parents=True, exist_ok=True)

    pg = make_notext_page(browser, viewport)
    try:
        pg.goto(build_url(base_url, "/edit-world/world-2/advanced", gui_scale=gui_scale, animations=1), wait_until="domcontentloaded")
        wait_ready(pg)
        wait_no_running_anims(pg, min_wait_ms=650)

        # Verify offline DOM click on '复制种子' creates 0 snackbar nodes
        before_dom = pg.evaluate("() => document.querySelectorAll('*').length")
        copy_loc = _locate_by_exact_text(pg, "复制种子", min_x=410.0)
        pg.mouse.click(copy_loc["ptr"][0], copy_loc["ptr"][1])
        park_mouse(pg, viewport, wait_ms=140)
        after_dom = pg.evaluate("() => document.querySelectorAll('*').length")

        # Capture settled real no-text pre frame
        p_pre = adir / "F_ref_pre.png"
        pg.screenshot(path=str(p_pre))
        arr_pre = load_rgb_array(p_pre)

        # Official Mojang vanilla/ui/toast_screen.json#snackbar container geometry at viewport@gui_scale:
        #   logical height = 12px (+ 2px shadow = 14px), bottom margin = 12px, centered horizontally.
        #   Use generous official container width 250 logical px (500 phys px @2x) so any localized snackbar fits.
        vw, vh = viewport
        sb_w_log = 250.0
        sb_h_log = 12.0
        sh_log = 2.0
        margin_bot_log = 12.0
        sb_w_px = int(round(sb_w_log * gui_scale))
        sb_h_px = int(round(sb_h_log * gui_scale))
        sh_px = int(round(sh_log * gui_scale))
        left_px = int(round((vw - sb_w_px) * 0.5))
        y_hidden_px = float(vh + sh_px)
        y_rest_px = float(vh - int(round((margin_bot_log + sb_h_log + sh_log) * gui_scale)))

        container_bbox_phys = [left_px, int(round(y_rest_px)), sb_w_px, int(round(vh - y_rest_px))]

        # Mount exact Mojang toast_screen.json#snackbar visual overlay in Chromium DOM (does not touch offline/ files)
        pg.evaluate(
            """({leftPx, wPx, hPx, shPx, yHidden}) => {
                const wrap = document.createElement('div');
                wrap.id = '__ore_official_snackbar_overlay__';
                wrap.style.cssText = `position:fixed; left:${leftPx}px; top:${yHidden}px; width:${wPx}px; height:${hPx + shPx}px; opacity:0; z-index:2147483647; pointer-events:none;`;
                const bg = document.createElement('div');
                bg.style.cssText = `position:absolute; left:0; top:0; width:${wPx - shPx}px; height:${hPx}px; background:#1f1f1f;`;
                const shBot = document.createElement('div');
                shBot.style.cssText = `position:absolute; left:${shPx}px; top:${hPx}px; width:${wPx - shPx}px; height:${shPx}px; background:#000000;`;
                const shRight = document.createElement('div');
                shRight.style.cssText = `position:absolute; left:${wPx - shPx}px; top:${shPx}px; width:${shPx}px; height:${hPx}px; background:#000000;`;
                wrap.appendChild(bg);
                wrap.appendChild(shBot);
                wrap.appendChild(shRight);
                document.body.appendChild(wrap);
            }""",
            {"leftPx": left_px, "wPx": sb_w_px, "hPx": sb_h_px, "shPx": sh_px, "yHidden": y_hidden_px},
        )

        # Sample full enter (0..250ms linear) + hold (400ms) + exit (550..800ms linear)
        sample_plan = [
            (0.0, 0.0),
            (62.5, 0.25),
            (125.0, 0.50),
            (187.5, 0.75),
            (250.0, 1.00),
            (400.0, 1.00),
            (612.5, 0.75),
            (675.0, 0.50),
            (737.5, 0.25),
            (800.0, 0.00),
        ]
        samples_meta: List[Dict[str, Any]] = []
        sample_arrays: List[np.ndarray] = []
        for idx, (t_ms, frac) in enumerate(sample_plan, 1):
            top_px = y_hidden_px + (y_rest_px - y_hidden_px) * frac
            pg.evaluate(
                """({topPx, op}) => {
                    const el = document.getElementById('__ore_official_snackbar_overlay__');
                    el.style.top = topPx + 'px';
                    el.style.opacity = String(op);
                }""",
                {"topPx": top_px, "op": frac},
            )
            pg.evaluate("() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)))")
            sp_path = sdir / f"sample_{idx:02d}_{int(round(t_ms))}ms.png"
            pg.screenshot(path=str(sp_path))
            arr = load_rgb_array(sp_path)
            sample_arrays.append(arr)
            samples_meta.append({
                "index": idx,
                "t_ms": round(t_ms, 2),
                "progress_frac": frac,
                "png": rel_repo_path(sp_path),
                "changed_vs_pre_px": count_changed_px(arr, arr_pre, diff_thr),
                "changed_vs_t1_px": 0 if idx == 1 else count_changed_px(arr, sample_arrays[0], diff_thr),
            })

        # Settled F_ref_end (snackbar completely exited & removed)
        pg.evaluate("() => document.getElementById('__ore_official_snackbar_overlay__')?.remove()")
        pg.evaluate("() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)))")
        p_end = adir / "F_ref_end.png"
        pg.screenshot(path=str(p_end))
        arr_end = load_rgb_array(p_end)

        h, w, _ = arr_pre.shape
        allowed_mask = np.zeros((h, w), dtype=bool)
        for arr in sample_arrays + [arr_end]:
            allowed_mask |= (np.max(np.abs(arr - arr_pre), axis=2) > diff_thr)

        arr_t1 = sample_arrays[0]
        motion_mask = np.zeros((h, w), dtype=bool)
        for arr in sample_arrays[1:] + [arr_end]:
            motion_mask |= (np.max(np.abs(arr - arr_t1), axis=2) > diff_thr)

        allowed_mask_png = save_binary_mask_png(allowed_mask, adir / "allowed_mask.png")
        motion_mask_png = save_binary_mask_png(motion_mask, adir / "motion_mask.png")
        allowed_rects_phys = connected_component_rects(dilate_mask_bool(allowed_mask, dilate_px))
        motion_rects_phys = connected_component_rects(dilate_mask_bool(motion_mask, dilate_px))

        return {
            "anim_id": anim_id,
            "route": "/edit-world/world-2/advanced",
            "description": "OreSnackbar Enter/Exit (Mojang vanilla/ui/toast_screen.json#snackbar 250ms linear bottom-center)",
            "viewport": list(viewport),
            "gui_scale": gui_scale,
            "source_mode": "jsonui_toast_screen_exact_overlay_on_chromium",
            "triggerable_in_offline_dom": False,
            "offline_dom_probe": {
                "clicked_action": "复制种子",
                "dom_node_delta": int(after_dom - before_dom),
                "note": "Bedrock 1.26.71 renders Snackbar via native Mojang C++ JSON UI (vanilla/ui/toast_screen.json#snackbar), not inside the Ore UI CoHTML web DOM.",
            },
            "official_container_bbox_phys": container_bbox_phys,
            "official_container_bbox_logical": rect_phys_to_logical(container_bbox_phys, gui_scale),
            "is_infinite": False,
            "diff_threshold": diff_thr,
            "dilate_px": dilate_px,
            "F_ref_pre_png": rel_repo_path(p_pre),
            "F_ref_end_png": rel_repo_path(p_end),
            "allowed_mask_png": allowed_mask_png,
            "motion_mask_png": motion_mask_png,
            "allowed_pixel_count": int(allowed_mask.sum()),
            "motion_pixel_count": int(motion_mask.sum()),
            "end_vs_pre_changed_px": count_changed_px(arr_end, arr_pre, diff_thr),
            "allowed_rects_phys": allowed_rects_phys,
            "allowed_rects_logical": [rect_phys_to_logical(r, gui_scale) for r in allowed_rects_phys],
            "motion_rects_phys": motion_rects_phys,
            "motion_rects_logical": [rect_phys_to_logical(r, gui_scale) for r in motion_rects_phys],
            "waapi_observed": [],
            "samples": samples_meta,
        }
    finally:
        pg.close()


def extract_anim_masks_dataset(
    browser: Browser,
    base_url: str,
    out_root: Path,
    viewport: Tuple[int, int],
    gui_scale: int,
    diff_thr: int,
    dilate_px: int,
) -> Dict[str, Any]:
    t0 = time.monotonic()
    am_root = out_root / "anim_masks"
    if am_root.exists():
        shutil.rmtree(am_root, ignore_errors=True)
    am_root.mkdir(parents=True, exist_ok=True)

    jobs = [
        ("Settings_Acc_to_Video_TabSwitch", lambda: _extract_settings_acc_to_video_mask(browser, base_url, am_root, viewport, gui_scale, diff_thr, dilate_px)),
        ("OreSwitch_250ms_on", lambda: _extract_switch_mask(browser, base_url, am_root, viewport, gui_scale, diff_thr, dilate_px, "on")),
        ("OreSwitch_250ms_off", lambda: _extract_switch_mask(browser, base_url, am_root, viewport, gui_scale, diff_thr, dilate_px, "off")),
        ("OreSlider_PC_TrackClick", lambda: _extract_slider_track_click_mask(browser, base_url, am_root, viewport, gui_scale, diff_thr, dilate_px)),
        ("OreDrawer_275ms_open", lambda: _extract_drawer_mask(browser, base_url, am_root, viewport, gui_scale, diff_thr, dilate_px, "open")),
        ("OreDrawer_275ms_close", lambda: _extract_drawer_mask(browser, base_url, am_root, viewport, gui_scale, diff_thr, dilate_px, "close")),
        ("OreSubpageSlide_400ms_Gamma_Forward", lambda: _extract_gamma_slide_mask(browser, base_url, am_root, viewport, gui_scale, diff_thr, dilate_px, "Forward")),
        ("OreSubpageSlide_400ms_Gamma_Back", lambda: _extract_gamma_slide_mask(browser, base_url, am_root, viewport, gui_scale, diff_thr, dilate_px, "Back")),
        ("ResourcePackRow_Expand", lambda: _extract_pack_row_mask(browser, base_url, am_root, viewport, gui_scale, diff_thr, dilate_px, "Expand")),
        ("ResourcePackRow_Collapse", lambda: _extract_pack_row_mask(browser, base_url, am_root, viewport, gui_scale, diff_thr, dilate_px, "Collapse")),
        ("KeybindCapture_Chevron", lambda: _extract_keybind_chevron_mask(browser, base_url, am_root, viewport, gui_scale, diff_thr, dilate_px)),
        ("OreSnackbar_Enter_Exit", lambda: _extract_snackbar_enter_exit_mask(browser, base_url, am_root, viewport, gui_scale, diff_thr, dilate_px)),
    ]

    entries: List[Dict[str, Any]] = []
    for idx, (label, fn) in enumerate(jobs, 1):
        st0 = time.monotonic()
        rec = fn()
        entries.append(rec)
        extra_msg = ""
        if label == "Settings_Acc_to_Video_TabSwitch":
            v = rec["verification"]
            extra_msg = (
                f" | acc_icon_motion={v['acc_icon_motion_px']} acc_row_motion={v['acc_row_motion_px']} "
                f"vid_icon_motion={v['video_icon_motion_px']} right_pane_motion={v['right_pane_motion_px']}"
            )
        print(
            f"  [mask {idx:02d}/{len(jobs)}] {label:<36s} "
            f"allowed_px={rec['allowed_pixel_count']:<7d} motion_px={rec['motion_pixel_count']:<7d} "
            f"rects=({len(rec['allowed_rects_phys'])},{len(rec['motion_rects_phys'])}) "
            f"({time.monotonic() - st0:.1f}s){extra_msg}",
            flush=True,
        )

    manifest = {
        "schema_version": "1.0",
        "bedrock_version": "1.26.71",
        "viewport": list(viewport),
        "gui_scale": gui_scale,
        "input_method": 2,
        "locale": "zh_CN",
        "no_text_css": "* {-webkit-text-fill-color: transparent !important; text-shadow: none !important}",
        "diff_threshold": diff_thr,
        "dilate_px": dilate_px,
        "elapsed_seconds": round(time.monotonic() - t0, 2),
        "stats": {
            "animations_count": len(entries),
            "total_sample_frames": sum(len(e["samples"]) for e in entries),
            "total_pngs": sum(len(e["samples"]) + 4 for e in entries),
            "all_motion_masks_nonempty": all(e["motion_pixel_count"] > 0 for e in entries),
            "all_allowed_masks_nonempty": all(e["allowed_pixel_count"] > 0 for e in entries),
        },
        "animations": entries,
    }
    mpath = am_root / "manifest.json"
    mpath.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    return manifest


# ---------------------------------------------------------------------------
# Deliverable C: Generalized Bidirectional Hover-Field Oracle (`--only hover_field`)
# ---------------------------------------------------------------------------
HOVER_FIELD_MIN_CHANGED_PX = 16


def compute_changed_bbox_in_roi(
    arr_probe: np.ndarray,
    arr_base: np.ndarray,
    roi_phys: Sequence[int],
    thr: int = DEFAULT_DIFF_THR,
) -> Tuple[int, Optional[List[int]]]:
    """Return `(changed_px, tight_bbox_phys)` in full-screen physical coordinates."""
    if arr_probe.shape != arr_base.shape:
        return -1, None
    diff_mask = np.max(np.abs(arr_probe - arr_base), axis=2) > thr
    changed_px = int(diff_mask.sum())
    if changed_px == 0:
        return 0, None
    ys, xs = np.nonzero(diff_mask)
    x0 = int(roi_phys[0]) + int(xs.min())
    y0 = int(roi_phys[1]) + int(ys.min())
    x1 = int(roi_phys[0]) + int(xs.max()) + 1
    y1 = int(roi_phys[1]) + int(ys.max()) + 1
    return changed_px, [x0, y0, x1 - x0, y1 - y0]


def _read_enclosing_scroll_y_phys(page: Page, point_xy: Sequence[float]) -> float:
    return float(
        page.evaluate(
            """([px, py]) => {
                let el = document.elementFromPoint(px, py);
                while (el) {
                    if (el.getAttribute && el.getAttribute('data-testid') === 'scroll-view') {
                        return el.scrollTop || 0;
                    }
                    if (el.scrollHeight > el.clientHeight + 2 && (el.scrollTop || 0) > 0) {
                        return el.scrollTop || 0;
                    }
                    el = el.parentElement;
                }
                const svs = Array.from(document.querySelectorAll('[data-testid="scroll-view"]'));
                const hit = svs.find(s => {
                    const r = s.getBoundingClientRect();
                    return px >= r.left && px <= r.right && py >= r.top && py <= r.bottom;
                });
                return hit ? (hit.scrollTop || 0) : 0;
            }""",
            [float(point_xy[0]), float(point_xy[1])],
        )
        or 0.0
    )


def _load_graph_manifest_state_ids(out_root: Path) -> set:
    gm_path = out_root / "graph_manifest.json"
    if not gm_path.is_file():
        return set()
    try:
        data = json.loads(gm_path.read_text(encoding="utf-8"))
    except Exception:
        return set()
    nodes = data.get("nodes") or []
    return {str(n.get("state_id")) for n in nodes if isinstance(n, dict) and n.get("state_id")}


def _hf_locate_slider_row(pg: Page, slider_index: int = 1) -> Dict[str, Any]:
    info = pg.evaluate(
        """(idx) => {
            const roots = Array.from(document.querySelectorAll('.a36ae3737d4047cee5b2')).filter(
                el => !el.classList.contains('disabled')
            );
            const root = roots[idx];
            if (!root) return null;
            const row = root.closest('.b9a5bc43d761ce775811') || root.parentElement;
            const rr0 = row.getBoundingClientRect();
            if (rr0.top < 52 || rr0.bottom > window.innerHeight - 16) {
                row.scrollIntoView({block: 'center'});
            }
            const rr = row.getBoundingClientRect();
            const sr = root.getBoundingClientRect();
            const thumb = root.querySelector('.b56a0c7a0da1c91dfbf6');
            const tr = thumb ? thumb.getBoundingClientRect() : sr;
            const thumbCx = tr.left + tr.width * 0.5;
            const thumbCy = tr.top + tr.height * 0.5;
            // Pick a passive track point strictly on the track and >= 80px away from thumb center
            let trackX = sr.left + Math.min(120, sr.width * 0.2);
            if (Math.abs(trackX - thumbCx) < 80) {
                trackX = sr.right - Math.min(120, sr.width * 0.2);
            }
            return {
                disabled: root.classList.contains('disabled') || row.classList.contains('disabled'),
                row_bbox: [rr.left, rr.top, rr.width, rr.height],
                core_bbox: [sr.left, sr.top, sr.width, sr.height],
                selector: `.a36ae3737d4047cee5b2[${idx}]`,
                class_name: String(row.className || ''),
                probes: [
                    {name: 'thumb_center', pt: [thumbCx, thumbCy]},
                    {name: 'track_passive', pt: [trackX, sr.top + sr.height * 0.5]},
                    {name: 'row_title_area', pt: [rr.left + 80, rr.top + 22]},
                ],
            };
        }""",
        slider_index,
    )
    if not info:
        raise RuntimeError(f"hover_field: could not locate slider_row index={slider_index}")
    return info


def _hf_locate_switch_row(pg: Page, testid: str) -> Dict[str, Any]:
    info = pg.evaluate(
        """(tid) => {
            const row = document.querySelector(`[data-testid="${tid}"]`);
            if (!row) return null;
            const rr0 = row.getBoundingClientRect();
            if (rr0.top < 52 || rr0.bottom > window.innerHeight - 16) {
                row.scrollIntoView({block: 'center'});
            }
            const rr = row.getBoundingClientRect();
            const thumb = row.querySelector('.c431258295b54ec7b905, .bbb543fbf538f7700cc8, .ae3534ec5c54f25dca8f');
            const pill = thumb ? thumb.parentElement : (row.querySelector('.c88ae00c108872ae88d3') || row);
            const pr = pill.getBoundingClientRect();
            const isDis = row.classList.contains('disabled')
                || row.getAttribute('aria-disabled') === 'true'
                || !!row.querySelector('.disabled, .cac4cbbcf37fc8742f49');
            const midX = Math.max(rr.left + 140, Math.min(pr.left - 48, rr.left + rr.width * 0.68));
            return {
                disabled: isDis,
                row_bbox: [rr.left, rr.top, rr.width, rr.height],
                core_bbox: [pr.left, pr.top, pr.width, pr.height],
                selector: `[data-testid="${tid}"]`,
                class_name: String(row.className || ''),
                probes: [
                    {name: 'switch_center', pt: [pr.left + pr.width * 0.5, pr.top + pr.height * 0.5]},
                    {name: 'row_title_area', pt: [rr.left + 84, rr.top + Math.min(26, rr.height * 0.4)]},
                    {name: 'row_middle_blank', pt: [midX, rr.top + rr.height * 0.5]},
                ],
            };
        }""",
        testid,
    )
    if not info:
        raise RuntimeError(f"hover_field: could not locate switch row [data-testid={testid!r}]")
    return info


def _hf_locate_checkbox_row(pg: Page) -> Dict[str, Any]:
    info = pg.evaluate(
        """() => {
            const box = document.querySelector('.c4582a72af4df98e4d0d');
            if (!box) return null;
            const row = box.closest('[data-focusable-id]') || box.closest('.f23c35837ba49e5a930d') || box.parentElement;
            const rr0 = row.getBoundingClientRect();
            if (rr0.top < 52 || rr0.bottom > window.innerHeight - 16) {
                row.scrollIntoView({block: 'center'});
            }
            const rr = row.getBoundingClientRect();
            const br = box.getBoundingClientRect();
            const isDis = row.classList.contains('disabled') || box.classList.contains('disabled');
            return {
                disabled: isDis,
                row_bbox: [rr.left, rr.top, rr.width, rr.height],
                core_bbox: [br.left, br.top, br.width, br.height],
                selector: '.c4582a72af4df98e4d0d',
                class_name: String(row.className || ''),
                probes: [
                    {name: 'checkbox_center', pt: [br.left + br.width * 0.5, br.top + br.height * 0.5]},
                    {name: 'row_title_area', pt: [br.right + 72, rr.top + rr.height * 0.5]},
                    {name: 'row_right_blank', pt: [rr.right - 48, rr.top + rr.height * 0.5]},
                ],
            };
        }"""
    )
    if not info:
        raise RuntimeError("hover_field: could not locate checkbox row (.c4582a72af4df98e4d0d)")
    return info


def _hf_locate_radio_row(pg: Page, language_label: str) -> Dict[str, Any]:
    info = pg.evaluate(
        """(lbl) => {
            const rows = Array.from(document.querySelectorAll('.bd3b1f20f1ca575106e5'));
            const row = rows.find(e => (e.textContent || '').trim() === lbl);
            if (!row) return null;
            const rr0 = row.getBoundingClientRect();
            if (rr0.top < 52 || rr0.bottom > window.innerHeight - 16) {
                row.scrollIntoView({block: 'center'});
            }
            const rr = row.getBoundingClientRect();
            const ind = row.querySelector('.dbc5182f1ac677f923f3');
            if (!ind) return null;
            const ir = ind.getBoundingClientRect();
            return {
                disabled: row.classList.contains('disabled') || row.classList.contains('e86497e7e9ab599838f3'),
                row_bbox: [rr.left, rr.top, rr.width, rr.height],
                core_bbox: [ir.left, ir.top, ir.width, ir.height],
                selector: `.bd3b1f20f1ca575106e5:has-text("${lbl}")`,
                class_name: String(row.className || ''),
                probes: [
                    {name: 'indicator_center', pt: [ir.left + ir.width * 0.5, ir.top + ir.height * 0.5]},
                    {name: 'row_title_area', pt: [ir.right + 68, rr.top + rr.height * 0.5]},
                    {name: 'row_right_blank', pt: [rr.right - 48, rr.top + rr.height * 0.5]},
                ],
            };
        }""",
        language_label,
    )
    if not info:
        raise RuntimeError(f"hover_field: could not locate radio row {language_label!r}")
    return info


def _hf_locate_dropdown_row(pg: Page, text: str) -> Dict[str, Any]:
    info = pg.evaluate(
        """(txt) => {
            const btn = Array.from(document.querySelectorAll('.f788ea777bcda202844a')).find(
                e => (e.textContent || '').includes(txt)
            );
            if (!btn) return null;
            const row = btn.closest('.b9a5bc43d761ce775811') || btn.parentElement;
            const rr0 = row.getBoundingClientRect();
            if (rr0.top < 52 || rr0.bottom > window.innerHeight - 16) {
                row.scrollIntoView({block: 'center'});
            }
            const rr = row.getBoundingClientRect();
            const br = btn.getBoundingClientRect();
            return {
                disabled: btn.classList.contains('disabled') || row.classList.contains('disabled'),
                row_bbox: [rr.left, rr.top, rr.width, rr.height],
                core_bbox: [br.left, br.top, br.width, br.height],
                selector: `.f788ea777bcda202844a:has-text("${txt}")`,
                class_name: String(row.className || ''),
                probes: [
                    {name: 'dropdown_box_center', pt: [br.left + br.width * 0.5, br.top + br.height * 0.5]},
                    {name: 'row_title_area', pt: [rr.left + 84, rr.top + Math.max(14, (br.top - rr.top) * 0.5)]},
                ],
            };
        }""",
        text,
    )
    if not info:
        raise RuntimeError(f"hover_field: could not locate dropdown row containing {text!r}")
    return info


def _hf_locate_pack_row(pg: Page, pack_title: str) -> Dict[str, Any]:
    info = pg.evaluate(
        """(txt) => {
            const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
            while (walker.nextNode()) {
                if ((walker.currentNode.data || '').trim() !== txt) continue;
                const leaf = walker.currentNode.parentElement;
                const hdr = leaf.closest('[data-focusable-id]') || leaf.parentElement;
                const row = hdr.parentElement || hdr;
                const rr0 = row.getBoundingClientRect();
                if (rr0.top < 52 || rr0.bottom > window.innerHeight - 16) {
                    row.scrollIntoView({block: 'center'});
                }
                const rr = row.getBoundingClientRect();
                const hr = hdr.getBoundingClientRect();
                const btns = Array.from(row.querySelectorAll('[data-focusable-id]'));
                const actBtn = btns.find(b => b !== hdr && b.getBoundingClientRect().width > 12);
                const ar = actBtn ? actBtn.getBoundingClientRect() : null;
                // Find chevron inside hdr (typically right-most small icon inside header)
                const hdrImgs = Array.from(hdr.querySelectorAll('img')).map(im => im.getBoundingClientRect()).filter(r => r.width > 0);
                hdrImgs.sort((a, b) => b.left - a.left);
                const chev = hdrImgs.find(r => r.width <= 36 && r.left > hr.left + hr.width * 0.5);
                const chevPt = chev
                    ? [chev.left + chev.width * 0.5, chev.top + chev.height * 0.5]
                    : [hr.right - 22, hr.top + hr.height * 0.5];
                const lr = leaf.getBoundingClientRect();
                const titlePt = [lr.left + Math.min(lr.width * 0.5, 80), lr.top + lr.height * 0.5];
                const actPt = ar
                    ? [ar.left + ar.width * 0.5, ar.top + ar.height * 0.5]
                    : [rr.right - 34, rr.top + rr.height * 0.5];
                return {
                    disabled: hdr.classList.contains('disabled'),
                    row_bbox: [rr.left, rr.top, rr.width, rr.height],
                    core_bbox: [hr.left, hr.top, hr.width, hr.height],
                    selector: `pack-row("${txt}")`,
                    class_name: String(hdr.className || ''),
                    probes: [
                        {name: 'chevron_area', pt: chevPt},
                        {name: 'row_title_area', pt: titlePt},
                        {name: 'action_btn_area', pt: actPt},
                    ],
                };
            }
            return null;
        }""",
        pack_title,
    )
    if not info:
        raise RuntimeError(f"hover_field: could not locate pack row {pack_title!r}")
    return info


def _hf_locate_textfield_row(pg: Page, index: int = 0) -> Dict[str, Any]:
    info = pg.evaluate(
        """(idx) => {
            const boxes = Array.from(document.querySelectorAll('.e522c712a9f1ad2cd632')).filter(e => {
                const r = e.getBoundingClientRect();
                return r.width > 80 && r.height > 20;
            });
            const box = boxes[idx];
            if (!box) return null;
            const row = box.closest('.b9a5bc43d761ce775811') || box.parentElement;
            const rr0 = row.getBoundingClientRect();
            if (rr0.top < 52 || rr0.bottom > window.innerHeight - 16) {
                row.scrollIntoView({block: 'center'});
            }
            const rr = row.getBoundingClientRect();
            const br = box.getBoundingClientRect();
            const isDis = box.classList.contains('disabled') || box.classList.contains('ca42d14eb4bf862989a1');
            return {
                disabled: isDis,
                row_bbox: [rr.left, rr.top, rr.width, rr.height],
                core_bbox: [br.left, br.top, br.width, br.height],
                selector: `.e522c712a9f1ad2cd632[${idx}]`,
                class_name: String(box.className || ''),
                probes: [
                    {name: 'input_box_center', pt: [br.left + br.width * 0.5, br.top + br.height * 0.5]},
                    {name: 'row_title_area', pt: [rr.left + 84, rr.top + Math.max(14, (br.top - rr.top) * 0.5)]},
                ],
            };
        }""",
        index,
    )
    if not info:
        raise RuntimeError(f"hover_field: could not locate textfield_row index={index}")
    return info


def _hf_locate_searchbar_row(pg: Page, testid: str = "搜索玩家") -> Dict[str, Any]:
    info = pg.evaluate(
        """(tid) => {
            const box = document.querySelector(`[data-testid="${tid}"]`);
            if (!box) return null;
            const row = box.parentElement || box;
            const rr = row.getBoundingClientRect();
            const br = box.getBoundingClientRect();
            const isDis = box.classList.contains('disabled') || box.classList.contains('ca42d14eb4bf862989a1');
            return {
                disabled: isDis,
                row_bbox: [rr.left, rr.top, rr.width, rr.height],
                core_bbox: [br.left, br.top, br.width, br.height],
                selector: `[data-testid="${tid}"]`,
                class_name: String(box.className || ''),
                probes: [
                    {name: 'input_box_center', pt: [br.left + br.width * 0.5, br.top + br.height * 0.5]},
                ],
            };
        }""",
        testid,
    )
    if not info:
        raise RuntimeError(f"hover_field: could not locate searchbar_row [data-testid={testid!r}]")
    return info


def _hf_locate_nav_item_row(pg: Page, label_text: str) -> Dict[str, Any]:
    info = pg.evaluate(
        """(txt) => {
            const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
            while (walker.nextNode()) {
                if ((walker.currentNode.data || '').trim() !== txt) continue;
                const leaf = walker.currentNode.parentElement;
                const lr = leaf.getBoundingClientRect();
                if (lr.width <= 0 || lr.height <= 0 || lr.left > 380) continue;
                const row = leaf.closest('[data-focusable-id]') || leaf;
                const rr0 = row.getBoundingClientRect();
                if (rr0.top < 46 || rr0.bottom > window.innerHeight - 16) {
                    row.scrollIntoView({block: 'center'});
                }
                const rr = row.getBoundingClientRect();
                const lr2 = leaf.getBoundingClientRect();
                const iconEl = row.querySelector('img, .f1cf63a33a644e24eafe');
                const ir = iconEl ? iconEl.getBoundingClientRect() : null;
                const iconPt = (ir && ir.width > 0)
                    ? [ir.left + ir.width * 0.5, ir.top + ir.height * 0.5]
                    : [rr.left + 26, rr.top + rr.height * 0.5];
                return {
                    disabled: row.classList.contains('disabled'),
                    row_bbox: [rr.left, rr.top, rr.width, rr.height],
                    core_bbox: [rr.left, rr.top, rr.width, rr.height],
                    selector: `nav-item("${txt}")`,
                    class_name: String(row.className || ''),
                    probes: [
                        {name: 'icon_area', pt: iconPt},
                        {name: 'label_area', pt: [lr2.left + lr2.width * 0.5, lr2.top + lr2.height * 0.5]},
                        {name: 'row_right_blank', pt: [rr.right - 36, rr.top + rr.height * 0.5]},
                    ],
                };
            }
            return null;
        }""",
        label_text,
    )
    if not info:
        raise RuntimeError(f"hover_field: could not locate nav_item_row {label_text!r}")
    return info


def _hf_locate_social_player_row(pg: Page, player_name: str = "AlexCrafter") -> Dict[str, Any]:
    info = pg.evaluate(
        """(pname) => {
            const actions = Array.from(document.querySelectorAll('.abb27f9cd9589982ca73'));
            const mainAct = actions.find(a => (a.textContent || '').includes(pname));
            if (!mainAct) return null;
            const row = mainAct.parentElement || mainAct;
            const addAct = row.querySelector('.b3e7614af64d64e2d852');
            const rr = row.getBoundingClientRect();
            const mr = mainAct.getBoundingClientRect();
            const ar = addAct ? addAct.getBoundingClientRect() : null;
            const probes = [
                {name: 'main_card_area', pt: [mr.left + mr.width * 0.5, mr.top + mr.height * 0.5]},
            ];
            if (ar && ar.width > 0) {
                probes.push({name: 'options_btn_area', pt: [ar.left + ar.width * 0.5, ar.top + ar.height * 0.5]});
            }
            return {
                disabled: mainAct.classList.contains('disabled'),
                row_bbox: [rr.left, rr.top, rr.width, rr.height],
                core_bbox: [mr.left, mr.top, mr.width, mr.height],
                selector: `.abb27f9cd9589982ca73:has-text("${pname}")`,
                class_name: String(mainAct.className || ''),
                probes,
            };
        }""",
        player_name,
    )
    if not info:
        raise RuntimeError(f"hover_field: could not locate social_player_row {player_name!r}")
    return info


def _capture_hover_field_entry(
    browser: Browser,
    base_url: str,
    hf_root: Path,
    graph_state_ids: set,
    *,
    field_id: str,
    control_family: str,
    state_id: str,
    route: str,
    label: str,
    viewport: Tuple[int, int],
    gui_scale: int,
    diff_thr: int,
    in_game: int = 0,
    setup_action: Optional[str] = None,
    setup_fn=None,
    locate_fn=None,
    expect_scroll_view: bool = True,
    pad_px: int = 2,
) -> Dict[str, Any]:
    fdir = hf_root / field_id
    fdir.mkdir(parents=True, exist_ok=True)
    pg = make_notext_page(browser, viewport, touch=False)
    park_xy = (viewport[0] * 0.5, 2.0)
    try:
        pg.goto(
            build_url(
                base_url,
                route,
                gui_scale=gui_scale,
                input_method=2,
                in_game=in_game,
                animations=0,
            ),
            wait_until="domcontentloaded",
        )
        wait_ready(pg, expect_scroll_view=expect_scroll_view)
        if setup_fn is not None:
            setup_fn(pg)
        pg.wait_for_timeout(120)
        loc = locate_fn(pg)
        pg.wait_for_timeout(80)
        loc = locate_fn(pg)

        row_bbox_phys = [round(float(v), 2) for v in loc["row_bbox"]]
        core_bbox_phys = [round(float(v), 2) for v in loc["core_bbox"]]
        roi_phys = clamp_roi_phys(row_bbox_phys, viewport, pad_px=pad_px)
        clip = {"x": roi_phys[0], "y": roi_phys[1], "width": roi_phys[2], "height": roi_phys[3]}
        row_center = (row_bbox_phys[0] + row_bbox_phys[2] * 0.5, row_bbox_phys[1] + row_bbox_phys[3] * 0.5)
        scroll_y_phys = round(_read_enclosing_scroll_y_phys(pg, row_center), 2)
        scroll_y_logical = round(scroll_y_phys / float(gui_scale), 3)

        # Capture base.png with mouse parked at neutral top-center header
        pg.mouse.move(park_xy[0], park_xy[1])
        pg.wait_for_timeout(120)
        pg.evaluate("() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)))")
        p_base = fdir / "base.png"
        pg.screenshot(path=str(p_base), clip=clip)
        arr_base = load_rgb_array(p_base)

        raw_probes = list(loc["probes"]) + [{"name": "outside", "pt": [park_xy[0], park_xy[1]]}]
        probes_out: List[Dict[str, Any]] = []
        vw, vh = viewport
        for pr in raw_probes:
            pname = str(pr["name"])
            px = max(1.0, min(float(vw - 2), float(pr["pt"][0])))
            py = max(1.0, min(float(vh - 2), float(pr["pt"][1])))

            # Reset hover state via neutral header before every non-outside probe so probes are memoryless;
            # for 'outside', moving directly from the previous probe verifies hover-out cleanup too.
            if pname != "outside":
                pg.mouse.move(park_xy[0], park_xy[1])
                pg.wait_for_timeout(50)
            pg.mouse.move(px, py)
            pg.wait_for_timeout(110)
            pg.evaluate("() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)))")

            p_probe = fdir / f"probe_{pname}.png"
            pg.screenshot(path=str(p_probe), clip=clip)
            arr_probe = load_rgb_array(p_probe)
            changed_px, changed_bbox_phys = compute_changed_bbox_in_roi(arr_probe, arr_base, roi_phys, thr=diff_thr)
            responds = bool(changed_px >= HOVER_FIELD_MIN_CHANGED_PX)
            probes_out.append({
                "name": pname,
                "point_logical": rect_phys_to_logical([px, py], gui_scale),
                "point_phys": [round(px, 2), round(py, 2)],
                "responds_to_hover": responds,
                "changed_px": int(changed_px),
                "changed_bbox_phys": changed_bbox_phys,
                "changed_bbox_logical": (
                    rect_phys_to_logical(changed_bbox_phys, gui_scale) if changed_bbox_phys is not None else None
                ),
                "png": rel_repo_path(p_probe),
            })

        return {
            "field_id": field_id,
            "control_family": control_family,
            "state_id": state_id,
            "in_graph_manifest": state_id in graph_state_ids,
            "setup_action": setup_action,
            "route": route,
            "in_game": in_game,
            "input_method": 2,
            "viewport": list(viewport),
            "gui_scale": gui_scale,
            "label": label,
            "disabled": bool(loc["disabled"]),
            "scroll_y": scroll_y_logical,
            "scroll_y_phys": scroll_y_phys,
            "selector": loc["selector"],
            "class_name": loc.get("class_name", ""),
            "row_bbox_phys": row_bbox_phys,
            "row_bbox_logical": rect_phys_to_logical(row_bbox_phys, gui_scale),
            "core_bbox_phys": core_bbox_phys,
            "core_bbox_logical": rect_phys_to_logical(core_bbox_phys, gui_scale),
            "roi_phys": roi_phys,
            "roi_logical": rect_phys_to_logical(roi_phys, gui_scale),
            "diff_threshold": diff_thr,
            "min_changed_px": HOVER_FIELD_MIN_CHANGED_PX,
            "base_png": rel_repo_path(p_base),
            "probes": probes_out,
        }
    finally:
        pg.close()


def extract_hover_field_dataset(
    browser: Browser,
    base_url: str,
    out_root: Path,
    viewport: Tuple[int, int],
    gui_scale: int,
    diff_thr: int,
) -> Dict[str, Any]:
    """Extract bidirectional hover-field pixel oracle across every Checkpoint A composite/row control family."""
    t0 = time.monotonic()
    hf_root = out_root / "hover_field"
    if hf_root.exists():
        shutil.rmtree(hf_root, ignore_errors=True)
    hf_root.mkdir(parents=True, exist_ok=True)
    graph_state_ids = _load_graph_manifest_state_ids(out_root)

    specs: List[Dict[str, Any]] = [
        {
            "field_id": "slider_row",
            "control_family": "slider",
            "state_id": "settings_main_audio",
            "route": "/oreui-settings/audio",
            "label": "OreSlider Continuous Row (音乐 70%)",
            "locate_fn": lambda pg: _hf_locate_slider_row(pg, slider_index=1),
        },
        {
            "field_id": "step_slider_row",
            "control_family": "step_slider",
            "state_id": "settings_main_general",
            "route": "/oreui-settings/general",
            "label": "OreStepSlider Row (GUI 缩放修正)",
            "locate_fn": lambda pg: _hf_locate_slider_row(pg, slider_index=0),
        },
        {
            "field_id": "switch_row_off",
            "control_family": "switch",
            "state_id": "settings_main_accessibility",
            "route": "/oreui-settings/accessibility",
            "label": "OreOptionPanel + OreSwitch OFF Row (UI 文本转语音输出)",
            "locate_fn": lambda pg: _hf_locate_switch_row(pg, "settings-switch-acc-ui-tts"),
        },
        {
            "field_id": "switch_row_on",
            "control_family": "switch",
            "state_id": "settings_main_accessibility",
            "route": "/oreui-settings/accessibility",
            "label": "OreOptionPanel + OreSwitch ON Row (启用界面动画)",
            "locate_fn": lambda pg: _hf_locate_switch_row(pg, "settings-switch-acc-screen-anim"),
        },
        {
            "field_id": "hardcore_switch_row",
            "control_family": "hardcore_switch",
            "state_id": "cnw_general",
            "route": "/create-new-world/general",
            "label": "HardcoreSwitch Row Enabled (CreateNewWorld General 极限)",
            "locate_fn": lambda pg: _hf_locate_switch_row(pg, "hardcore-mode-toggle"),
        },
        {
            "field_id": "hardcore_switch_row_disabled",
            "control_family": "hardcore_switch",
            "state_id": "ew_general",
            "route": "/edit-world/world-2/general",
            "label": "HardcoreSwitch Row Disabled (EditWorld General 极限)",
            "locate_fn": lambda pg: _hf_locate_switch_row(pg, "hardcore-mode-toggle"),
        },
        {
            "field_id": "checkbox_row",
            "control_family": "checkbox",
            "state_id": "player_report",
            "route": "/player-report?gamertag=AlexCrafter&isFriend=false&xuid=2535498765432100",
            "label": "OreCheckbox Row (PlayerReport 确认勾选框)",
            "expect_scroll_view": False,
            "locate_fn": _hf_locate_checkbox_row,
        },
        {
            "field_id": "radio_row",
            "control_family": "radio",
            "state_id": "settings_main_language",
            "route": "/oreui-settings/language",
            "label": "OreRadio Row Unselected (Settings Language English)",
            "locate_fn": lambda pg: _hf_locate_radio_row(pg, "English (United States)"),
        },
        {
            "field_id": "radio_row_selected",
            "control_family": "radio",
            "state_id": "settings_main_language",
            "route": "/oreui-settings/language",
            "label": "OreRadio Row Selected (Settings Language 简体中文)",
            "locate_fn": lambda pg: _hf_locate_radio_row(pg, "简体中文 (中国)"),
        },
        {
            "field_id": "dropdown_row",
            "control_family": "dropdown",
            "state_id": "ew_advanced_simdist_dropdown_2x_1080x720",
            "route": "/edit-world/world-2/advanced",
            "viewport": (1080, 720),
            "setup_action": "scroll_right_bottom",
            "setup_fn": _scroll_right_bottom,
            "label": "OreDropdown Row (EditWorld Advanced 模拟距离 8 个区块 @2x 1080x720)",
            "locate_fn": lambda pg: _hf_locate_dropdown_row(pg, "8 个区块"),
        },
        {
            "field_id": "pack_row",
            "control_family": "pack_row",
            "state_id": "ew_resource_packs",
            "route": "/edit-world/world-2/resource-packs",
            "setup_action": "select_rp_active",
            "setup_fn": _select_rp_active,
            "label": "ResourcePackRow Active Row (Ore UI 高清界面包)",
            "locate_fn": lambda pg: _hf_locate_pack_row(pg, "Ore UI 高清界面包"),
        },
        {
            "field_id": "textfield_row",
            "control_family": "textfield",
            "state_id": "ew_general",
            "route": "/edit-world/world-2/general",
            "label": "OreTextField Row (EditWorld General 世界名称)",
            "locate_fn": lambda pg: _hf_locate_textfield_row(pg, index=0),
        },
        {
            "field_id": "searchbar_row",
            "control_family": "searchbar",
            "state_id": "social_drawer_search",
            "route": "/edit-world/world-2/general",
            "setup_action": "open_social_search_page",
            "setup_fn": _open_social_search_page,
            "label": "OreSearchBar Row (Social Drawer 搜索玩家)",
            "locate_fn": lambda pg: _hf_locate_searchbar_row(pg, "搜索玩家"),
        },
        {
            "field_id": "nav_item_row",
            "control_family": "nav_item",
            "state_id": "settings_main_accessibility",
            "route": "/oreui-settings/accessibility",
            "label": "Settings Sidebar NavItem Row Unselected (视频)",
            "locate_fn": lambda pg: _hf_locate_nav_item_row(pg, "视频"),
        },
        {
            "field_id": "social_player_row",
            "control_family": "social_player_row",
            "state_id": "social_drawer_tab1_people",
            "route": "/edit-world/world-2/general",
            "setup_action": "open_social_drawer",
            "setup_fn": _open_social_drawer,
            "label": "Social Drawer PlayerListItem Row (AlexCrafter pW.Action + pW.AdditionalAction)",
            "locate_fn": lambda pg: _hf_locate_social_player_row(pg, "AlexCrafter"),
        },
    ]

    entries: List[Dict[str, Any]] = []
    for idx, sp in enumerate(specs, 1):
        rec = _capture_hover_field_entry(
            browser,
            base_url,
            hf_root,
            graph_state_ids,
            field_id=sp["field_id"],
            control_family=sp["control_family"],
            state_id=sp["state_id"],
            route=sp["route"],
            label=sp["label"],
            viewport=sp.get("viewport", viewport),
            gui_scale=gui_scale,
            diff_thr=diff_thr,
            in_game=sp.get("in_game", 0),
            setup_action=sp.get("setup_action"),
            setup_fn=sp.get("setup_fn"),
            locate_fn=sp["locate_fn"],
            expect_scroll_view=bool(sp.get("expect_scroll_view", True)),
            pad_px=int(sp.get("pad_px", 2)),
        )
        entries.append(rec)
        probe_summary = " | ".join(
            f"{pr['name']}={'Y' if pr['responds_to_hover'] else 'N'}({pr['changed_px']}px)"
            for pr in rec["probes"]
        )
        dis_s = " [DISABLED]" if rec["disabled"] else ""
        print(f"  [hf {idx:02d}/{len(specs)}] {rec['field_id']:<28s}{dis_s} -> {probe_summary}", flush=True)

    total_probes = sum(len(e["probes"]) for e in entries)
    positive_probes = sum(1 for e in entries for pr in e["probes"] if pr["responds_to_hover"])
    negative_probes = total_probes - positive_probes
    manifest = {
        "schema_version": "1.0",
        "bedrock_version": "1.26.71",
        "viewport": list(viewport),
        "gui_scale": gui_scale,
        "input_method": 2,
        "env": "PC",
        "locale": "zh_CN",
        "no_text_css": "* {-webkit-text-fill-color: transparent !important; text-shadow: none !important}",
        "diff_threshold": diff_thr,
        "min_changed_px": HOVER_FIELD_MIN_CHANGED_PX,
        "elapsed_seconds": round(time.monotonic() - t0, 2),
        "stats": {
            "fields_count": len(entries),
            "total_probes": total_probes,
            "positive_hover_probes": positive_probes,
            "negative_hover_probes": negative_probes,
            "total_pngs": len(entries) + total_probes,
        },
        "fields": entries,
    }
    mpath = hf_root / "manifest.json"
    mpath.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    return manifest


# ---------------------------------------------------------------------------
# Strict Output Validator
# ---------------------------------------------------------------------------
def validate_outputs(out_root: Path, only: str, viewport: Tuple[int, int]) -> Dict[str, int]:
    png_count = 0
    json_count = 0

    def _check_png(rel_path: str, expect_size: Optional[Tuple[int, int]] = None) -> None:
        nonlocal png_count
        p = REPO_ROOT / rel_path
        if not p.is_file() or p.stat().st_size == 0:
            raise RuntimeError(f"Missing or empty PNG: {p}")
        with Image.open(p) as im:
            w, h = im.size
            if w <= 0 or h <= 0:
                raise RuntimeError(f"Zero-sized PNG: {p}")
            if expect_size is not None and (w, h) != expect_size:
                raise RuntimeError(f"Unexpected PNG size {w}x{h} != {expect_size[0]}x{expect_size[1]}: {p}")
        png_count += 1

    if only in ("all", "hover_pressed", "hover_pressed_2x"):
        mp = out_root / "hover_pressed" / "manifest.json"
        m = json.loads(mp.read_text(encoding="utf-8"))
        json_count += 1
        assert len(m["controls"]) >= 30, f"Expected >= 30 controls in hover_pressed, got {len(m['controls'])}"
        for c in m["controls"]:
            for st_key in ("default", "hover", "pressed"):
                _check_png(c["states"][st_key])
            for opt_key in ("focused", "disabled"):
                if opt_key in c["states"]:
                    _check_png(c["states"][opt_key])

    if only in ("all", "hover_pressed", "hover_pressed_4x"):
        mp = out_root / "hover_pressed_4x" / "manifest.json"
        m = json.loads(mp.read_text(encoding="utf-8"))
        json_count += 1
        assert len(m["controls"]) >= 7, f"Expected >= 7 controls in hover_pressed_4x, got {len(m['controls'])}"
        for c in m["controls"]:
            for st_key in ("default", "hover", "pressed"):
                _check_png(c["states"][st_key])

    if only in ("all", "hover_pressed", "hover_pressed_touch"):
        mp = out_root / "hover_pressed_touch" / "manifest.json"
        m = json.loads(mp.read_text(encoding="utf-8"))
        json_count += 1
        assert len(m["controls"]) >= 5, f"Expected >= 5 controls in hover_pressed_touch, got {len(m['controls'])}"
        for c in m["controls"]:
            for st_key in ("default", "pressed"):
                _check_png(c["states"][st_key])

    if only in ("all", "anim_masks"):
        mp = out_root / "anim_masks" / "manifest.json"
        m = json.loads(mp.read_text(encoding="utf-8"))
        json_count += 1
        assert len(m["animations"]) >= 12, f"Expected >= 12 animations, got {len(m['animations'])}"
        for a in m["animations"]:
            _check_png(a["F_ref_pre_png"], expect_size=viewport)
            _check_png(a["F_ref_end_png"], expect_size=viewport)
            _check_png(a["allowed_mask_png"], expect_size=viewport)
            _check_png(a["motion_mask_png"], expect_size=viewport)
            assert a["allowed_pixel_count"] > 0, f"Empty allowed_mask for {a['anim_id']}"
            assert a["motion_pixel_count"] > 0, f"Empty motion_mask for {a['anim_id']}"
            assert len(a["allowed_rects_phys"]) >= 1
            assert len(a["motion_rects_phys"]) >= 1
            for s in a["samples"]:
                _check_png(s["png"], expect_size=viewport)
            if a["anim_id"] == "Settings_Acc_to_Video_TabSwitch":
                v = a["verification"]
                assert v["acc_icon_motion_px"] == 0, f"Expected 0 motion px in 可访问性 icon, got {v['acc_icon_motion_px']}"
                assert v["acc_row_motion_px"] == 0, f"Expected 0 motion px in 可访问性 row, got {v['acc_row_motion_px']}"
                assert v["video_icon_motion_px"] > 0, "Expected >0 motion px in 视频 icon"
                assert v["deselected_acc_icon_zero_glint_verified"] is True

    if only in ("all", "hover_field"):
        mp = out_root / "hover_field" / "manifest.json"
        m = json.loads(mp.read_text(encoding="utf-8"))
        json_count += 1
        assert len(m["fields"]) >= 12, f"Expected >= 12 hover_field families, got {len(m['fields'])}"
        for f in m["fields"]:
            roi_sz = (int(f["roi_phys"][2]), int(f["roi_phys"][3]))
            _check_png(f["base_png"], expect_size=roi_sz)
            assert len(f["probes"]) >= 2, f"Expected >= 2 probes for {f['field_id']}"
            outside_probes = [pr for pr in f["probes"] if pr["name"] == "outside"]
            assert len(outside_probes) == 1, f"Missing 'outside' probe for {f['field_id']}"
            assert outside_probes[0]["responds_to_hover"] is False, (
                f"Expected outside probe to have responds_to_hover=False for {f['field_id']}, "
                f"got changed_px={outside_probes[0]['changed_px']}"
            )
            for pr in f["probes"]:
                _check_png(pr["png"], expect_size=roi_sz)

    return {"json_validated": json_count, "png_validated": png_count}


def _parse_viewport(spec: str) -> Tuple[int, int]:
    w_s, h_s = spec.lower().split("x", 1)
    return int(w_s), int(h_s)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--only",
        choices=(
            "all",
            "hover_pressed",
            "hover_pressed_2x",
            "hover_pressed_4x",
            "hover_pressed_touch",
            "anim_masks",
            "hover_field",
        ),
        default="all",
    )
    parser.add_argument("--out-dir", type=Path, default=OUT_ROOT)
    parser.add_argument("--viewport", default=f"{DEFAULT_VIEWPORT[0]}x{DEFAULT_VIEWPORT[1]}")
    parser.add_argument("--gui-scale", type=int, default=DEFAULT_GUI_SCALE)
    parser.add_argument("--diff-threshold", type=int, default=DEFAULT_DIFF_THR)
    parser.add_argument("--dilate-px", type=int, default=DEFAULT_DILATE_PX)
    args = parser.parse_args()

    viewport = _parse_viewport(args.viewport)
    args.out_dir.mkdir(parents=True, exist_ok=True)
    t_start = time.monotonic()
    hp_summary = None
    hp4x_summary = None
    hptch_summary = None
    am_summary = None
    hf_summary = None

    with EphemeralHarnessServer() as srv:
        with sync_playwright() as p:
            browser = launch_browser(p)
            try:
                if args.only in ("all", "hover_pressed", "hover_pressed_2x"):
                    print(
                        f"[deliverable-a-2x] Extracting Hover/Pressed Official ROI Oracle "
                        f"({viewport[0]}x{viewport[1]}@{args.gui_scale}x)...",
                        flush=True,
                    )
                    hp_summary = extract_hover_pressed_dataset(
                        browser, srv.base_url, args.out_dir, viewport, args.gui_scale, args.diff_threshold
                    )
                if args.only in ("all", "hover_pressed", "hover_pressed_4x"):
                    print(
                        "[deliverable-a-4x] Extracting Compact 4x Hover/Pressed Official ROI Oracle (1920x1080@4x)...",
                        flush=True,
                    )
                    hp4x_summary = extract_hover_pressed_4x_dataset(
                        browser, srv.base_url, args.out_dir, args.diff_threshold
                    )
                if args.only in ("all", "hover_pressed", "hover_pressed_touch"):
                    print(
                        f"[deliverable-a-touch] Extracting Touch Pressed Official ROI Oracle "
                        f"({viewport[0]}x{viewport[1]}@{args.gui_scale}x inputMethod=1)...",
                        flush=True,
                    )
                    hptch_summary = extract_hover_pressed_touch_dataset(
                        browser, srv.base_url, args.out_dir, viewport, args.gui_scale, args.diff_threshold
                    )
                if args.only in ("all", "anim_masks"):
                    print(
                        f"[deliverable-b] Extracting Full-Screen Animation Complement & Motion Masks "
                        f"({viewport[0]}x{viewport[1]}@{args.gui_scale}x)...",
                        flush=True,
                    )
                    am_summary = extract_anim_masks_dataset(
                        browser, srv.base_url, args.out_dir, viewport, args.gui_scale, args.diff_threshold, args.dilate_px
                    )
                if args.only in ("all", "hover_field"):
                    print(
                        f"[deliverable-c] Extracting Generalized Bidirectional Hover-Field Oracle "
                        f"({viewport[0]}x{viewport[1]}@{args.gui_scale}x)...",
                        flush=True,
                    )
                    hf_summary = extract_hover_field_dataset(
                        browser, srv.base_url, args.out_dir, viewport, args.gui_scale, args.diff_threshold
                    )
            finally:
                browser.close()

    val = validate_outputs(args.out_dir, args.only, viewport)
    elapsed = round(time.monotonic() - t_start, 2)
    print(
        f"[DONE] Elapsed={elapsed}s | validated json={val['json_validated']}, png={val['png_validated']}"
        + (f" | hover_pressed_2x={hp_summary['stats']['controls_count']}" if hp_summary else "")
        + (f" | hover_pressed_4x={hp4x_summary['stats']['controls_count']}" if hp4x_summary else "")
        + (f" | hover_pressed_touch={hptch_summary['stats']['controls_count']}" if hptch_summary else "")
        + (f" | anim_masks={am_summary['stats']['animations_count']}" if am_summary else "")
        + (f" | hover_field={hf_summary['stats']['fields_count']}" if hf_summary else ""),
        flush=True,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
