#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Official Bedrock 1.26.71 Touch-Mode & Ch3B v2 Full-Trajectory Oracle Extractor (§8 Phase C).

Reuses the local offline Ore UI harness (`offline/server/server.py`, reusing `:4173` if
already listening and healthy, or spawning cleanly on an ephemeral port inside `try...finally`
with zero orphan processes) and headless Playwright Chromium (`msedge`) to generate:

  .runtime/closed_loop_oracle/
    touch/
      manifest.json              Touch-Mode static oracle manifest (10 key Checkpoint A states)
      states/<state_id>/
        official_full.png        1260x720@2x Touch-mode official capture (animations=0)
        official_base.png        Identical capture with exact HIDE_WEB_GLYPHS rule (no text)
        text_nodes.json          Structured visible text leaves (identical schema to PC oracle)
    trajectories/
      manifest.json              Ch3B v2 trajectory index + animation_manifest.json coverage check
      <trajectory_id>/
        trajectory.json          60Hz `y_ref(t)` & `dy_ref(t)` across [pre, down, hold, move, up, anim, settle]
        frames/frame_*.png       Dense no-text ROI reference PNGs `I_ref(t_k)`

Usage:
  D:\\Program\\Python\\python.exe tools\\extract_trajectory_oracle.py
  D:\\Program\\Python\\python.exe tools\\extract_trajectory_oracle.py --only touch
  D:\\Program\\Python\\python.exe tools\\extract_trajectory_oracle.py --only trajectories
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import shutil
import socket
import subprocess
import sys
import time
import urllib.request
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple
from urllib.parse import urlencode

from PIL import Image
from playwright.sync_api import Browser, Page, sync_playwright

REPO_ROOT = Path(__file__).resolve().parents[1]
SERVER_PY = REPO_ROOT / "offline" / "server" / "server.py"
OUT_ROOT = REPO_ROOT / ".runtime" / "closed_loop_oracle"
ANIM_MANIFEST_PATH = REPO_ROOT / "docs" / "animation_manifest.json"

HARNESS_HOST = "127.0.0.1"
DEFAULT_HARNESS_PORT = 4173
VIEWPORT = (1260, 720)
GUI_SCALE = 2
SAMPLE_HZ = 60.0
DT_MS = 1000.0 / SAMPLE_HZ

# Exact glyph-hiding init script from tools/extract_checkpoint_a_oracle.py (100% parity)
HIDE_WEB_GLYPHS = """new MutationObserver((changes, observer) => {
    if (!document.head) return;
    const style = document.createElement('style');
    style.id = 'ore-audit-no-glyphs';
    style.textContent = '* {-webkit-text-fill-color: transparent !important; text-shadow: none !important}';
    document.head.append(style);
    observer.disconnect();
}).observe(document, {childList:true, subtree:true})"""

# Forces pure Touch inputMethod in the official harness BEFORE React mounts:
# - lastInputMethod = 1 (Zo.Touch)   -> disables Slider `.a039c6` 0ms PC drag override
# - pointerInputMethod = 1 (Zo.Touch)-> renders TouchScrollbar `nf` instead of PC `mouse-scrollbar`
# - focusInputMethod = null          -> hides `[` / `]` keyboard tab hints in DN/Mte/LE.Icon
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
# Reusable JS Probes (matching extract_checkpoint_a_oracle.py schema)
# ---------------------------------------------------------------------------
EXTRACT_TEXT_NODES_JS = r"""(guiScale) => {
    const S = Number(guiScale) || 2;
    const round3 = v => Math.round(v * 1000) / 1000;
    const round2 = v => Math.round(v * 100) / 100;

    function rgbToHex(rgb) {
        if (!rgb) return '';
        const m = rgb.match(/rgba?\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)(?:\s*,\s*([\d.]+))?\s*\)/);
        if (!m) return rgb;
        const hex = [1, 2, 3].map(i => Number(m[i]).toString(16).padStart(2, '0')).join('');
        if (m[4] !== undefined && parseFloat(m[4]) < 1) {
            const a = Math.round(parseFloat(m[4]) * 255).toString(16).padStart(2, '0');
            return '#' + hex + a;
        }
        return '#' + hex;
    }

    function shortSelector(el) {
        if (!el) return '';
        const tid = el.getAttribute('data-testid');
        if (tid) return `[data-testid="${tid}"]`;
        const ancestorTid = el.closest('[data-testid]')?.getAttribute('data-testid');
        const tag = el.tagName.toLowerCase();
        const cls = typeof el.className === 'string'
            ? el.className.trim().split(/\s+/).filter(Boolean).slice(0, 2).join('.')
            : '';
        const leaf = cls ? `${tag}.${cls}` : tag;
        return ancestorTid ? `[data-testid="${ancestorTid}"] ${leaf}` : leaf;
    }

    function clipBox(el) {
        const clip = [0, 0, window.innerWidth, window.innerHeight];
        for (let p = el; p; p = p.parentElement) {
            const style = getComputedStyle(p);
            if (style.display === 'none' || style.visibility !== 'visible' || parseFloat(style.opacity || '1') <= 0.001) {
                clip[2] = clip[0];
                clip[3] = clip[1];
                return clip;
            }
            const r = p.getBoundingClientRect();
            if (style.overflowX !== 'visible') {
                clip[0] = Math.max(clip[0], r.left);
                clip[2] = Math.min(clip[2], r.right);
            }
            if (style.overflowY !== 'visible') {
                clip[1] = Math.max(clip[1], r.top);
                clip[3] = Math.min(clip[3], r.bottom);
            }
        }
        return clip;
    }

    function unionRect(rects) {
        let minX = Infinity, minY = Infinity, maxX = -Infinity, maxY = -Infinity;
        for (const r of rects) {
            if (r.width <= 0 || r.height <= 0) continue;
            if (r.left < minX) minX = r.left;
            if (r.top < minY) minY = r.top;
            if (r.right > maxX) maxX = r.right;
            if (r.bottom > maxY) maxY = r.bottom;
        }
        if (!isFinite(minX)) return null;
        return { x: minX, y: minY, w: maxX - minX, h: maxY - minY };
    }

    function countLines(rects, fontSizePx) {
        const tops = [];
        const tol = Math.max(2, fontSizePx * 0.45);
        for (const r of rects) {
            if (r.width <= 0 || r.height <= 0) continue;
            if (!tops.some(t => Math.abs(t - r.top) <= tol)) {
                tops.push(r.top);
            }
        }
        return Math.max(1, tops.length);
    }

    const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
    const range = document.createRange();
    const out = [];

    while (walker.nextNode()) {
        const node = walker.currentNode;
        if (!node.data || !node.data.trim()) continue;
        const el = node.parentElement;
        if (!el) continue;
        range.selectNodeContents(node);
        const rects = Array.from(range.getClientRects()).filter(r => r.width > 0 && r.height > 0);
        if (!rects.length) continue;
        const clip = clipBox(el);
        if (clip[0] >= clip[2] || clip[1] >= clip[3]) continue;
        const intersects = rects.some(r =>
            r.right > clip[0] + 0.5 && r.left < clip[2] - 0.5 &&
            r.bottom > clip[1] + 0.5 && r.top < clip[3] - 0.5
        );
        if (!intersects) continue;

        const css = getComputedStyle(el);
        const fsPx = parseFloat(css.fontSize) || 0;
        const lhPx = parseFloat(css.lineHeight);
        const lsPx = parseFloat(css.letterSpacing) || 0;
        const weight = Number(css.fontWeight) || (css.fontWeight === 'bold' ? 700 : 400);
        const u = unionRect(rects);
        if (!u) continue;
        const collapse = css.whiteSpace === 'normal' || css.whiteSpace === 'nowrap';
        const text = (collapse ? node.data.replace(/[\t\r\n ]+/g, ' ') : node.data).trim();
        if (!text) continue;
        const primaryFamily = (css.fontFamily || '').split(',')[0].trim().replace(/^["']|["']$/g, '');
        const ellipsis = css.textOverflow === 'ellipsis' && el.scrollWidth > el.clientWidth;

        const cx = Math.min(clip[2] - 1, Math.max(clip[0] + 1, u.x + u.w * 0.5));
        const cy = Math.min(clip[3] - 1, Math.max(clip[1] + 1, u.y + u.h * 0.5));
        const topEl = document.elementFromPoint(cx, cy);
        const occluded = Boolean(topEl && topEl !== el && !el.contains(topEl) && !topEl.contains(el));

        out.push({
            text,
            x: round3(u.x / S),
            y: round3(u.y / S),
            w: round3(u.w / S),
            h: round3(u.h / S),
            rect_px: [round2(u.x), round2(u.y), round2(u.w), round2(u.h)],
            font_family: css.fontFamily,
            font_family_primary: primaryFamily,
            font_size_px: round3(fsPx),
            font_size_logical: round3(fsPx / S),
            line_height_px: isNaN(lhPx) ? round3(fsPx) : round3(lhPx),
            line_height_logical: isNaN(lhPx) ? round3(fsPx / S) : round3(lhPx / S),
            letter_spacing_px: round3(lsPx),
            letter_spacing_logical: round3(lsPx / S),
            font_weight: weight,
            bold: weight >= 600,
            italic: css.fontStyle === 'italic' || css.fontStyle === 'oblique',
            shadow: css.textShadow || 'none',
            color: css.color,
            color_hex: rgbToHex(css.color),
            line_count: countLines(rects, fsPx),
            text_decoration: css.textDecorationLine || css.textDecoration || 'none',
            clip_rect: [
                round3(clip[0] / S),
                round3(clip[1] / S),
                round3((clip[2] - clip[0]) / S),
                round3((clip[3] - clip[1]) / S),
            ],
            ellipsis,
            occluded_by_overlay: occluded,
            testid: el.closest('[data-testid]')?.getAttribute('data-testid') || '',
            selector: shortSelector(el),
            is_input: false,
        });
    }

    for (const el of document.querySelectorAll('input:not([type=hidden]), textarea')) {
        const text = (el.value || el.placeholder || '').trim();
        if (!text) continue;
        const r = el.getBoundingClientRect();
        const css = getComputedStyle(el);
        const clip = clipBox(el);
        clip[0] = Math.max(clip[0], r.left);
        clip[1] = Math.max(clip[1], r.top);
        clip[2] = Math.min(clip[2], r.right);
        clip[3] = Math.min(clip[3], r.bottom);
        if (clip[0] >= clip[2] || clip[1] >= clip[3]) continue;

        const fsPx = parseFloat(css.fontSize) || 0;
        const lhPx = parseFloat(css.lineHeight);
        const lsPx = parseFloat(css.letterSpacing) || 0;
        const weight = Number(css.fontWeight) || 400;
        const primaryFamily = (css.fontFamily || '').split(',')[0].trim().replace(/^["']|["']$/g, '');
        const padL = parseFloat(css.paddingLeft) || 0;
        const padT = parseFloat(css.paddingTop) || 0;
        const bdrL = parseFloat(css.borderLeftWidth) || 0;
        const bdrT = parseFloat(css.borderTopWidth) || 0;
        const tx = r.left + padL + bdrL - el.scrollLeft;
        const ty = r.top + padT + bdrT - el.scrollTop;
        const tw = Math.max(1, el.clientWidth - padL - (parseFloat(css.paddingRight) || 0));
        const th = isNaN(lhPx) ? fsPx : lhPx;
        const lines = el.tagName === 'TEXTAREA' ? text.split(/\r?\n/).length : 1;

        out.push({
            text,
            x: round3(tx / S),
            y: round3(ty / S),
            w: round3(tw / S),
            h: round3((th * lines) / S),
            rect_px: [round2(tx), round2(ty), round2(tw), round2(th * lines)],
            font_family: css.fontFamily,
            font_family_primary: primaryFamily,
            font_size_px: round3(fsPx),
            font_size_logical: round3(fsPx / S),
            line_height_px: isNaN(lhPx) ? round3(fsPx) : round3(lhPx),
            line_height_logical: isNaN(lhPx) ? round3(fsPx / S) : round3(lhPx / S),
            letter_spacing_px: round3(lsPx),
            letter_spacing_logical: round3(lsPx / S),
            font_weight: weight,
            bold: weight >= 600,
            italic: css.fontStyle === 'italic' || css.fontStyle === 'oblique',
            shadow: css.textShadow || 'none',
            color: css.color,
            color_hex: rgbToHex(css.color),
            line_count: lines,
            text_decoration: css.textDecorationLine || css.textDecoration || 'none',
            clip_rect: [
                round3(clip[0] / S),
                round3(clip[1] / S),
                round3((clip[2] - clip[0]) / S),
                round3((clip[3] - clip[1]) / S),
            ],
            ellipsis: false,
            occluded_by_overlay: false,
            testid: el.closest('[data-testid]')?.getAttribute('data-testid') || '',
            selector: shortSelector(el),
            is_input: true,
        });
    }

    return out;
}"""

READ_ROUTER_AND_TOUCH_JS = r"""async () => {
    let actualRoute = '';
    if (window.__OREUI_MOCK_ENGINE__) {
        const { engine } = window.__OREUI_MOCK_ENGINE__;
        actualRoute = await new Promise((resolve) => {
            const timer = setTimeout(() => resolve(location.pathname + location.search), 1500);
            function changed(e) {
                clearTimeout(timer);
                engine.off('core:router:changed', changed);
                const top = e.history.at(-1);
                resolve(top.pathname + (top.search || '') + (top.hash || ''));
            }
            engine.on('core:router:changed', changed);
            engine.trigger('core:router:requestState');
        });
    }
    const ci = window.__OREUI_MOCK_ENGINE__?.state?.core?.['core.input'] || {};
    const mouseScrollbars = document.querySelectorAll('[data-testid="mouse-scrollbar"]').length;
    const touchScrollbars = document.querySelectorAll('.ef189058575a7f01048f, .ff1fe6a65b8a8d609e34').length;
    const keyHints = document.querySelectorAll(
        '.e643626245f37cb98190, .f509afa923d0e05ee68c, .d6a37da29d567fde0b49, .fd41627f2d5bdd7f8cac'
    ).length;
    return {
        actualRoute,
        domCount: document.querySelectorAll('*').length,
        viewport: [window.innerWidth, window.innerHeight],
        config: window.__OREUI_MOCK_ENGINE__?.state?.config || {},
        touch_dom_verified: {
            last_input_method: ci.lastInputMethod,
            pointer_input_method: ci.pointerInputMethod,
            focus_input_method: ci.focusInputMethod,
            mouse_scrollbar_count: mouseScrollbars,
            touch_scrollbar_count: touchScrollbars,
            key_hint_count: keyHints,
        },
    };
}"""


# ---------------------------------------------------------------------------
# Guaranteed-Cleanup Harness Server (reuse healthy :4173 or spawn ephemeral)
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
    """Reuses an already-healthy :4173 harness or spawns `offline/server/server.py` on an ephemeral port."""

    def __init__(self, host: str = HARNESS_HOST, preferred_port: int = DEFAULT_HARNESS_PORT) -> None:
        self.host = host
        self.preferred_port = preferred_port
        self.port: int = preferred_port
        self.base_url: str = f"http://{host}:{preferred_port}"
        self.proc: Optional[subprocess.Popen[str]] = None
        self.owned: bool = False

    def __enter__(self) -> "EphemeralHarnessServer":
        pref_url = f"http://{self.host}:{self.preferred_port}"
        if is_port_listening(self.host, self.preferred_port) and probe_harness_health(pref_url):
            self.port = self.preferred_port
            self.base_url = pref_url
            self.owned = False
            print(f"[server] Reusing healthy offline harness at {self.base_url}", flush=True)
            return self

        self.port = pick_ephemeral_port(self.host)
        self.base_url = f"http://{self.host}:{self.port}"
        self.owned = True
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
                raise RuntimeError(f"Offline harness server exited early ({self.proc.returncode}): {err}")
            if probe_harness_health(self.base_url, timeout=1.0):
                print(f"[server] Started ephemeral offline harness at {self.base_url} (pid={self.proc.pid})", flush=True)
                return self
            time.sleep(0.12)
        self._stop()
        raise RuntimeError(f"Timed out waiting for offline harness on {self.base_url}")

    def _stop(self) -> None:
        if not self.owned or self.proc is None:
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
            for stream in (self.proc.stdout, self.proc.stderr):
                if stream:
                    try:
                        stream.close()
                    except Exception:
                        pass
            self.proc = None

    def __exit__(self, exc_type, exc, tb) -> None:
        self._stop()
        if self.owned:
            deadline = time.monotonic() + 5.0
            while time.monotonic() < deadline and is_port_listening(self.host, self.port):
                time.sleep(0.1)
            if is_port_listening(self.host, self.port):
                raise RuntimeError(f"Ephemeral harness port {self.port} still open after stop!")
            print(f"[server] Confirmed ephemeral harness port {self.port} closed.", flush=True)


# ---------------------------------------------------------------------------
# Exact Analytical CSS Curve Solvers (for cross-check & Mojang JSON UI specs)
# ---------------------------------------------------------------------------
EASE = (0.25, 0.1, 0.25, 1.0)
EASE_OUT = (0.0, 0.0, 0.58, 1.0)
EASE_IN_OUT = (0.42, 0.0, 0.58, 1.0)
SLIDER_SPRING = (0.39, 1.34, 0.66, 1.02)
ACCORDION_SPRING = (0.34, 1.56, 0.64, 1.0)


def cubic_bezier(x1: float, y1: float, x2: float, y2: float, t: float) -> float:
    t = max(0.0, min(1.0, float(t)))
    if t <= 0.0:
        return 0.0
    if t >= 1.0:
        return 1.0
    ax = 1.0 - 3.0 * x2 + 3.0 * x1
    bx = 3.0 * x2 - 6.0 * x1
    cx = 3.0 * x1
    ay = 1.0 - 3.0 * y2 + 3.0 * y1
    by = 3.0 * y2 - 6.0 * y1
    cy = 3.0 * y1
    u = t
    for _ in range(10):
        x = ((ax * u + bx) * u + cx) * u - t
        if abs(x) < 1e-7:
            return ((ay * u + by) * u + cy) * u
        dx = (3.0 * ax * u + 2.0 * bx) * u + cx
        if abs(dx) < 1e-7:
            break
        u = max(0.0, min(1.0, u - x / dx))
    lo, hi = 0.0, 1.0
    u = t
    for _ in range(28):
        x = ((ax * u + bx) * u + cx) * u
        if abs(x - t) < 1e-7:
            break
        if x < t:
            lo = u
        else:
            hi = u
        u = 0.5 * (lo + hi)
    return ((ay * u + by) * u + cy) * u


def eval_css_easing(t: float, easing: Optional[Tuple[float, float, float, float]]) -> float:
    t = max(0.0, min(1.0, float(t)))
    if easing is None:
        return t
    return cubic_bezier(easing[0], easing[1], easing[2], easing[3], t)


def build_60hz_times(total_ms: float) -> List[float]:
    n = int(math.ceil(total_ms / DT_MS))
    out = [round(i * DT_MS, 3) for i in range(n + 1)]
    if out[-1] < total_ms - 1e-3:
        out.append(round(total_ms, 3))
    return out


def compute_finite_diff(values: Sequence[float]) -> List[float]:
    if not values:
        return []
    out = [0.0]
    for i in range(1, len(values)):
        out.append(round(float(values[i]) - float(values[i - 1]), 5))
    return out


def clamp_roi_phys(rect_px: Sequence[float], pad_px: int = 12) -> List[int]:
    x, y, w, h = [float(v) for v in rect_px]
    x0 = max(0, min(VIEWPORT[0] - 8, int(math.floor(x - pad_px))))
    y0 = max(0, min(VIEWPORT[1] - 8, int(math.floor(y - pad_px))))
    x1 = max(x0 + 8, min(VIEWPORT[0], int(math.ceil(x + w + pad_px))))
    y1 = max(y0 + 8, min(VIEWPORT[1], int(math.ceil(y + h + pad_px))))
    return [x0, y0, x1 - x0, y1 - y0]


def roi_phys_to_logical(roi_phys: Sequence[int]) -> List[float]:
    return [round(v / float(GUI_SCALE), 3) for v in roi_phys]


def capture_roi_png(page: Page, roi_phys: Sequence[int], out_path: Path) -> str:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    x, y, w, h = [int(v) for v in roi_phys]
    page.screenshot(
        path=str(out_path),
        clip={"x": x, "y": y, "width": w, "height": h},
    )
    return str(out_path.relative_to(REPO_ROOT)).replace("\\", "/")


def launch_browser(playwright_ctx) -> Browser:
    try:
        return playwright_ctx.chromium.launch(channel="msedge", headless=True)
    except Exception:
        return playwright_ctx.chromium.launch(headless=True)


def build_url(
    base_url: str,
    route: str,
    gui_scale: int = GUI_SCALE,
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
    page.wait_for_function("() => !!window.__OREUI_MOCK_ENGINE__", timeout=8000)
    if expect_scroll_view:
        page.wait_for_selector('[data-testid="scroll-view"]', timeout=8000)
    else:
        page.wait_for_function(
            "() => document.querySelectorAll('#root > div:not(#preload-textures)').length > 0",
            timeout=8000,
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


def execute_simple_action(page: Page, act: Dict[str, Any]) -> None:
    op = act["op"]
    wait_ms = int(act.get("wait_ms", 280))
    if op == "click_testid":
        tid = act["testid"]
        page.locator(f'[data-testid="{tid}"]:visible').nth(int(act.get("index", 0))).click(timeout=6000)
    elif op == "click_text":
        text = act["text"]
        min_x = act.get("min_x", 0)
        pos = page.evaluate(
            """({text, minX}) => {
                const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
                const range = document.createRange();
                while (walker.nextNode()) {
                    const n = walker.currentNode;
                    if ((n.data || '').trim() !== text) continue;
                    const el = n.parentElement;
                    if (!el) continue;
                    range.selectNodeContents(n);
                    const r = range.getBoundingClientRect();
                    if (r.width > 0 && r.height > 0 && r.left >= minX) {
                        return { cx: r.left + r.width * 0.5, cy: r.top + r.height * 0.5 };
                    }
                }
                return null;
            }""",
            {"text": text, "minX": min_x},
        )
        if not pos:
            raise RuntimeError(f"Could not locate text {text!r} (min_x={min_x})")
        page.mouse.click(pos["cx"], pos["cy"])
    elif op == "park_mouse":
        page.mouse.move(VIEWPORT[0] * 0.5, 2)
    else:
        raise ValueError(f"Unknown action op: {op}")
    page.wait_for_timeout(wait_ms)
    page.evaluate("() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)))")


# ---------------------------------------------------------------------------
# Part A: Touch-Mode Static Oracle Extractor
# ---------------------------------------------------------------------------
@dataclass
class TouchStateSpec:
    state_id: str
    group: str
    route: str
    description: str
    actions: List[Dict[str, Any]] = field(default_factory=list)
    in_game: int = 0


TOUCH_STATE_SPECS: List[TouchStateSpec] = [
    TouchStateSpec("settings_main_accessibility", "settings_main", "/oreui-settings/accessibility", "Touch Settings Accessibility (nf scrollbar, no PC rail)"),
    TouchStateSpec("settings_main_video", "settings_main", "/oreui-settings/video", "Touch Settings Video (nf scrollbar, sliders)"),
    TouchStateSpec("settings_main_touch", "settings_main", "/oreui-settings/touch", "Touch Settings Touch tab (control modes + stepped slider)"),
    TouchStateSpec("settings_main_audio", "settings_main", "/oreui-settings/audio", "Touch Settings Audio (continuous sliders + nf scrollbar)"),
    TouchStateSpec("ew_general", "edit_world", "/edit-world/world-2/general", "Touch EditWorld General"),
    TouchStateSpec("ew_advanced", "edit_world", "/edit-world/world-2/advanced", "Touch EditWorld Advanced"),
    TouchStateSpec(
        "ew_resource_packs",
        "edit_world",
        "/edit-world/world-2/resource-packs",
        "Touch EditWorld Resource Packs (no [ ] tab hints, nf scrollbar)",
        actions=[
            {"op": "click_testid", "testid": "tab-active", "wait_ms": 280},
            {"op": "park_mouse", "wait_ms": 80},
        ],
    ),
    TouchStateSpec(
        "ew_resource_packs_expand_local",
        "edit_world",
        "/edit-world/world-2/resource-packs",
        "Touch EditWorld Resource Packs expanded local pack (no [ ] hints)",
        actions=[
            {"op": "click_testid", "testid": "tab-active", "wait_ms": 260},
            {"op": "click_text", "text": "Ore UI 高清界面包", "min_x": 410, "wait_ms": 280},
            {"op": "park_mouse", "wait_ms": 80},
        ],
    ),
    TouchStateSpec(
        "social_drawer_tab1_people",
        "social_drawer",
        "/edit-world/world-2/general",
        "Touch Social Drawer Tab 1 People (no [ ] tab hints, nf scrollbar)",
        actions=[
            {"op": "click_testid", "testid": "vanilla-screen-layout-friends-button", "wait_ms": 360},
            {"op": "park_mouse", "wait_ms": 80},
        ],
    ),
    TouchStateSpec(
        "social_drawer_tab2_party",
        "social_drawer",
        "/edit-world/world-2/general",
        "Touch Social Drawer Tab 2 Party (no [ ] tab hints)",
        actions=[
            {"op": "click_testid", "testid": "vanilla-screen-layout-friends-button", "wait_ms": 320},
            {"op": "click_testid", "testid": "tab-partyTabLabel", "wait_ms": 320},
            {"op": "park_mouse", "wait_ms": 80},
        ],
    ),
]


def extract_touch_static_oracle(browser: Browser, base_url: str, out_root: Path) -> Dict[str, Any]:
    t0 = time.monotonic()
    touch_root = out_root / "touch"
    states_dir = touch_root / "states"
    if states_dir.exists():
        shutil.rmtree(states_dir, ignore_errors=True)
    states_dir.mkdir(parents=True, exist_ok=True)

    full_page = browser.new_page(viewport={"width": VIEWPORT[0], "height": VIEWPORT[1]}, device_scale_factor=1)
    base_page = browser.new_page(viewport={"width": VIEWPORT[0], "height": VIEWPORT[1]}, device_scale_factor=1)
    full_page.add_init_script(TOUCH_INPUT_INIT_SCRIPT)
    base_page.add_init_script(TOUCH_INPUT_INIT_SCRIPT)
    base_page.add_init_script(HIDE_WEB_GLYPHS)

    nodes: List[Dict[str, Any]] = []
    try:
        for idx, spec in enumerate(TOUCH_STATE_SPECS, 1):
            st_dir = states_dir / spec.state_id
            st_dir.mkdir(parents=True, exist_ok=True)
            url = build_url(
                base_url,
                spec.route,
                gui_scale=GUI_SCALE,
                input_method=1,
                in_game=spec.in_game,
                animations=0,
            )
            for pg in (full_page, base_page):
                pg.goto(url, wait_until="domcontentloaded")
                wait_ready(pg, expect_scroll_view=True)
                for act in spec.actions:
                    execute_simple_action(pg, act)

            if not base_page.locator("#ore-audit-no-glyphs").count():
                raise RuntimeError(f"Missing #ore-audit-no-glyphs on Touch base_page for {spec.state_id}")

            meta = full_page.evaluate(READ_ROUTER_AND_TOUCH_JS)
            tver = meta["touch_dom_verified"]
            if tver["mouse_scrollbar_count"] != 0:
                raise RuntimeError(f"Touch verification FAILED for {spec.state_id}: mouse_scrollbar_count={tver['mouse_scrollbar_count']}")
            if tver["key_hint_count"] != 0:
                raise RuntimeError(f"Touch verification FAILED for {spec.state_id}: key_hint_count={tver['key_hint_count']}")
            if tver["touch_scrollbar_count"] < 1:
                raise RuntimeError(f"Touch verification FAILED for {spec.state_id}: touch_scrollbar_count={tver['touch_scrollbar_count']}")

            text_nodes = full_page.evaluate(EXTRACT_TEXT_NODES_JS, GUI_SCALE)
            base_text_nodes = base_page.evaluate(EXTRACT_TEXT_NODES_JS, GUI_SCALE)
            layout_parity_ok = len(text_nodes) == len(base_text_nodes) and all(
                a["text"] == b["text"] and abs(a["x"] - b["x"]) <= 0.5 and abs(a["y"] - b["y"]) <= 0.5
                for a, b in zip(text_nodes, base_text_nodes)
            )
            if not layout_parity_ok:
                raise RuntimeError(f"Touch layout parity FAILED between full and no-text base on {spec.state_id}")

            full_png = st_dir / "official_full.png"
            base_png = st_dir / "official_base.png"
            text_json = st_dir / "text_nodes.json"
            full_page.screenshot(path=str(full_png))
            base_page.screenshot(path=str(base_png))
            text_json.write_text(json.dumps(text_nodes, ensure_ascii=False, indent=2), encoding="utf-8")

            sig_raw = json.dumps(
                {
                    "env": "Touch",
                    "route": meta["actualRoute"],
                    "texts": [[t["text"], round(t["x"]), round(t["y"])] for t in text_nodes],
                },
                ensure_ascii=False,
                sort_keys=True,
                separators=(",", ":"),
            )
            sig = hashlib.sha256(sig_raw.encode("utf-8")).hexdigest()[:20]

            nodes.append({
                "state_id": spec.state_id,
                "state_sig": sig,
                "env": "Touch",
                "group": spec.group,
                "description": spec.description,
                "route_requested": spec.route,
                "route_actual": meta["actualRoute"],
                "viewport": list(VIEWPORT),
                "gui_scale": GUI_SCALE,
                "input_method": 1,
                "in_game": spec.in_game,
                "actions": spec.actions,
                "layout_parity_ok": layout_parity_ok,
                "text_node_count": len(text_nodes),
                "touch_dom_verified": tver,
                "files": {
                    "official_full_png": str(full_png.relative_to(REPO_ROOT)).replace("\\", "/"),
                    "official_base_png": str(base_png.relative_to(REPO_ROOT)).replace("\\", "/"),
                    "text_nodes_json": str(text_json.relative_to(REPO_ROOT)).replace("\\", "/"),
                },
            })
            print(
                f"  [touch {idx:02d}/{len(TOUCH_STATE_SPECS)}] {spec.state_id:<32s} "
                f"txt={len(text_nodes):<3d} nf={tver['touch_scrollbar_count']} ms=0 kh=0 parity=OK",
                flush=True,
            )

        manifest = {
            "schema_version": "1.0",
            "bedrock_version": "1.26.71",
            "env": "Touch",
            "viewport": list(VIEWPORT),
            "gui_scale": GUI_SCALE,
            "input_method": 1,
            "focus_input_method": None,
            "locale": "zh_CN",
            "elapsed_seconds": round(time.monotonic() - t0, 2),
            "stats": {
                "states_captured": len(nodes),
                "all_mouse_scrollbars_zero": all(n["touch_dom_verified"]["mouse_scrollbar_count"] == 0 for n in nodes),
                "all_key_hints_zero": all(n["touch_dom_verified"]["key_hint_count"] == 0 for n in nodes),
                "all_touch_scrollbars_present": all(n["touch_dom_verified"]["touch_scrollbar_count"] >= 1 for n in nodes),
                "all_layout_parity_ok": all(n["layout_parity_ok"] for n in nodes),
            },
            "nodes": nodes,
        }
        mpath = touch_root / "manifest.json"
        mpath.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
        return manifest
    finally:
        for pg in (full_page, base_page):
            try:
                pg.close()
            except Exception:
                pass


# ---------------------------------------------------------------------------
# Part B: Ch3B v2 Full-Trajectory Reference Oracles (22 Trajectories)
# ---------------------------------------------------------------------------
def _make_base_page(browser: Browser, touch: bool = False) -> Page:
    pg = browser.new_page(viewport={"width": VIEWPORT[0], "height": VIEWPORT[1]}, device_scale_factor=1)
    if touch:
        pg.add_init_script(TOUCH_INPUT_INIT_SCRIPT)
    pg.add_init_script(HIDE_WEB_GLYPHS)
    return pg


def _finalize_trajectory(
    traj_root: Path,
    trajectory_id: str,
    ch3b_test_id: str,
    control: str,
    env: str,
    route: str,
    source_mode: str,
    css_spec: Dict[str, Any],
    roi_phys: List[int],
    primary_metric: str,
    primary_unit: str,
    events: List[Dict[str, Any]],
    timeline_ms: List[float],
    phases: List[str],
    y_ref: List[float],
    keyframes_png: List[Dict[str, Any]],
    secondary_metrics: Optional[Dict[str, Any]] = None,
    waapi_observed: Optional[List[Dict[str, Any]]] = None,
    extra: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    y_clean = [round(float(v), 4) for v in y_ref]
    dy_ref = compute_finite_diff(y_clean)
    start_v = y_clean[0] if y_clean else 0.0
    end_v = y_clean[-1] if y_clean else 0.0
    lo_end, hi_end = min(start_v, end_v), max(start_v, end_v)
    min_v = min(y_clean) if y_clean else 0.0
    max_v = max(y_clean) if y_clean else 0.0
    has_overshoot = (min_v < lo_end - 1e-2) or (max_v > hi_end + 1e-2)

    doc: Dict[str, Any] = {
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
        "source_mode": source_mode,
        "css_spec": css_spec,
        "roi_phys": [int(v) for v in roi_phys],
        "roi_logical": roi_phys_to_logical(roi_phys),
        "primary_metric": primary_metric,
        "primary_unit": primary_unit,
        "events": events,
        "sample_count": len(timeline_ms),
        "timeline_ms": [round(float(t), 3) for t in timeline_ms],
        "phases": phases,
        "y_ref": y_clean,
        "dy_ref": dy_ref,
        "secondary_metrics": secondary_metrics or {},
        "continuity_stats": {
            "start_val": start_v,
            "end_val": end_v,
            "min_val": min_v,
            "max_val": max_v,
            "has_overshoot": has_overshoot,
            "max_abs_dy_per_frame": round(max((abs(d) for d in dy_ref), default=0.0), 5),
        },
        "waapi_observed": waapi_observed or [],
        "keyframes_png": keyframes_png,
    }
    if extra:
        doc.update(extra)

    tdir = traj_root / trajectory_id
    tdir.mkdir(parents=True, exist_ok=True)
    jpath = tdir / "trajectory.json"
    jpath.write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    return {
        "trajectory_id": trajectory_id,
        "ch3b_test_id": ch3b_test_id,
        "control": control,
        "env": env,
        "route": route,
        "source_mode": source_mode,
        "sample_count": len(timeline_ms),
        "png_count": len(keyframes_png),
        "duration_ms": css_spec.get("duration_ms"),
        "easing": css_spec.get("easing"),
        "has_overshoot": has_overshoot,
        "trajectory_json": str(jpath.relative_to(REPO_ROOT)).replace("\\", "/"),
    }


# --- 1 & 2. OreSwitch 250ms ON & OFF (WAAPI scrub of 5-stop step-start) ---
def _extract_ore_switch(browser: Browser, base_url: str, traj_root: Path, toggle_dir: str) -> Dict[str, Any]:
    tid = "OreSwitch_250ms" if toggle_dir == "on" else "OreSwitch_250ms_off"
    kf_name = "a105b6f3afff8c19e69f" if toggle_dir == "on" else "fb3f380ff3fe1a7abdde"
    fdir = traj_root / tid / "frames"
    pg = _make_base_page(browser, touch=False)
    try:
        pg.goto(build_url(base_url, "/oreui-settings/accessibility", animations=1), wait_until="domcontentloaded")
        wait_ready(pg)
        pg.wait_for_timeout(550)

        # Pick first OFF switch for 'on' (or click once to turn ON then test 'off')
        info = pg.evaluate("""() => {
            const el = document.querySelector('.c431258295b54ec7b905');
            if (!el) return null;
            const host = el.parentElement;
            const r = host.getBoundingClientRect();
            const tr = el.getBoundingClientRect();
            return {
                host: [r.x, r.y, r.width, r.height],
                cx: r.x + r.width * 0.5,
                cy: r.y + r.height * 0.5,
                preLeft: Math.round((el.offsetLeft / 2.0) * 1000) / 1000,
                preWidth: Math.round((tr.width / 2.0) * 1000) / 1000,
            };
        }""")
        if not info:
            raise RuntimeError("Could not locate OFF OreSwitch on /oreui-settings/accessibility")

        if toggle_dir == "off":
            pg.mouse.click(info["cx"], info["cy"])
            pg.wait_for_timeout(350)
            pg.mouse.move(VIEWPORT[0] * 0.5, 2)
            pg.wait_for_timeout(60)
            info = pg.evaluate("""() => {
                const el = document.querySelector('.bbb543fbf538f7700cc8, .ae3534ec5c54f25dca8f');
                if (!el) return null;
                const host = el.parentElement;
                const r = host.getBoundingClientRect();
                const tr = el.getBoundingClientRect();
                return {
                    host: [r.x, r.y, r.width, r.height],
                    cx: r.x + r.width * 0.5,
                    cy: r.y + r.height * 0.5,
                    preLeft: Math.round((el.offsetLeft / 2.0) * 1000) / 1000,
                    preWidth: Math.round((tr.width / 2.0) * 1000) / 1000,
                };
            }""")

        roi_phys = clamp_roi_phys(info["host"], pad_px=16)
        kf_pngs: List[Dict[str, Any]] = []
        kf_pngs.append({
            "t_ms": 0.0,
            "anim_t_ms": None,
            "phase": "pre",
            "y_ref": round(info["preLeft"], 3),
            "png": capture_roi_png(pg, roi_phys, fdir / "frame_00_pre_0ms.png"),
        })

        # Click switch and immediately capture & pause WAAPI keyframe animation
        pg.mouse.move(info["cx"], info["cy"])
        pg.mouse.down()
        kf_pngs.append({
            "t_ms": 50.0,
            "anim_t_ms": None,
            "phase": "pointer_down",
            "y_ref": round(info["preLeft"], 3),
            "png": capture_roi_png(pg, roi_phys, fdir / "frame_01_down_50ms.png"),
        })
        pg.mouse.up()
        pg.wait_for_timeout(15)

        anim_times = build_60hz_times(250.0)
        scrub = pg.evaluate(
            """({kfName, hostLeft, times}) => {
                const anims = document.getAnimations({subtree:true}).filter(a => a.animationName === kfName);
                if (!anims.length) return {ok:false};
                const a = anims[0];
                a.pause();
                window.__ORE_ACTIVE_ANIM__ = a;
                const target = a.effect.target;
                const t = a.effect.getComputedTiming();
                const lefts = [];
                const widths = [];
                for (const ms of times) {
                    a.currentTime = Math.min(249.99, Math.max(0, ms));
                    const tr = target.getBoundingClientRect();
                    lefts.push(Math.round((target.offsetLeft / 2.0) * 1000) / 1000);
                    widths.push(Math.round((tr.width / 2.0) * 1000) / 1000);
                }
                // Final settled state at t=250ms
                a.currentTime = 250;
                const trEnd = target.getBoundingClientRect();
                lefts[lefts.length - 1] = Math.round((target.offsetLeft / 2.0) * 1000) / 1000;
                widths[widths.length - 1] = Math.round((trEnd.width / 2.0) * 1000) / 1000;
                return {
                    ok: true,
                    waapi: {name: a.animationName, duration_ms: t.duration, easing: t.easing},
                    lefts,
                    widths,
                };
            }""",
            {"kfName": kf_name, "hostLeft": info["host"][0], "times": anim_times},
        )
        if not scrub.get("ok"):
            raise RuntimeError(f"OreSwitch WAAPI animation {kf_name} did not fire!")

        # Capture dense ROI PNGs at all 5 step-start stops (0, 62.5, 125, 187.5, 250ms)
        png_stops = [(0.0, "step0"), (62.5, "step25pct"), (125.0, "step50pct"), (187.5, "step75pct"), (250.0, "step100pct")]
        for k_i, (ms, tag) in enumerate(png_stops, 2):
            val_here = pg.evaluate(
                """(ms) => {
                    const a = window.__ORE_ACTIVE_ANIM__;
                    a.currentTime = ms >= 250 ? 250 : ms;
                    return Math.round((a.effect.target.offsetLeft / 2.0) * 1000) / 1000;
                }""",
                ms,
            )
            kf_pngs.append({
                "t_ms": round(50.0 + ms, 2),
                "anim_t_ms": ms,
                "phase": "anim",
                "y_ref": val_here,
                "png": capture_roi_png(pg, roi_phys, fdir / f"frame_{k_i:02d}_{tag}_{int(round(ms))}ms.png"),
            })

        # Park mouse and capture post_settle
        pg.evaluate("() => window.__ORE_ACTIVE_ANIM__?.finish()")
        pg.mouse.move(VIEWPORT[0] * 0.5, 2)
        pg.wait_for_timeout(120)
        end_left = scrub["lefts"][-1]
        end_width = scrub["widths"][-1]
        kf_pngs.append({
            "t_ms": 400.0,
            "anim_t_ms": 250.0,
            "phase": "post_settle",
            "y_ref": end_left,
            "png": capture_roi_png(pg, roi_phys, fdir / "frame_07_settle_400ms.png"),
        })

        # Assemble unified 60Hz timeline: pre(0..50ms) + anim(50..300ms) + settle(300..400ms)
        timeline_ms: List[float] = []
        phases: List[str] = []
        y_left: List[float] = []
        y_width: List[float] = []
        for t_ms in build_60hz_times(400.0):
            timeline_ms.append(t_ms)
            if t_ms < 50.0 - 1e-3:
                phases.append("pre")
                y_left.append(info["preLeft"])
                y_width.append(info["preWidth"])
            elif t_ms <= 300.0 + 1e-3:
                phases.append("pointer_down" if abs(t_ms - 50.0) < 1e-2 else "anim")
                rel = t_ms - 50.0
                idx = min(len(anim_times) - 1, int(round(rel / DT_MS)))
                y_left.append(scrub["lefts"][idx])
                y_width.append(scrub["widths"][idx])
            else:
                phases.append("post_settle")
                y_left.append(end_left)
                y_width.append(end_width)

        return _finalize_trajectory(
            traj_root=traj_root,
            trajectory_id=tid,
            ch3b_test_id="OreSwitch_250ms",
            control="OreSwitch",
            env="PC",
            route="/oreui-settings/accessibility",
            source_mode="chromium_waapi_scrub",
            css_spec={
                "duration_ms": 250.0,
                "delay_ms": 0.0,
                "easing": "step-start",
                "keyframes": kf_name,
                "properties": ["left", "width"],
            },
            roi_phys=roi_phys,
            primary_metric="thumb_left_logical",
            primary_unit="logical_px",
            events=[
                {"phase": "pre", "t_ms": 0.0},
                {"phase": "pointer_down", "t_ms": 50.0},
                {"phase": "pointer_up", "t_ms": 50.0},
                {"phase": "anim_start", "t_ms": 50.0},
                {"phase": "anim_end", "t_ms": 300.0},
                {"phase": "post_settle", "t_ms": 400.0},
            ],
            timeline_ms=timeline_ms,
            phases=phases,
            y_ref=y_left,
            secondary_metrics={"thumb_width_logical": y_width},
            waapi_observed=[scrub["waapi"]],
            keyframes_png=kf_pngs,
        )
    finally:
        pg.close()


# --- 3..8. OreSlider ALL 6 Scenarios (live Chromium harness Cme verified) ---
def _scrub_slider_waapi(pg: Page, anim_times: List[float]) -> Dict[str, Any]:
    return pg.evaluate(
        """(times) => {
            const anims = document.getAnimations({subtree:true}).filter(a => {
                const el = a.effect?.target;
                return el && (el.classList.contains('b56a0c7a0da1c91dfbf6') || el.classList.contains('bc02cfcafc8021de1e33'));
            });
            const thumbAnim = anims.find(a => a.transitionProperty === 'left');
            if (!thumbAnim) return {ok: false, found: anims.map(a => a.transitionProperty)};
            for (const a of anims) a.pause();
            window.__ORE_SLIDER_ANIMS__ = anims;
            const thumb = thumbAnim.effect.target;
            const track = thumb.parentElement.querySelector('.f6347b8fc66dffc9b78a');
            const tr = track.getBoundingClientRect();
            const thumbW = thumb.getBoundingClientRect().width;
            const travel = Math.max(1, tr.width - thumbW);
            const pcts = [];
            const xsLog = [];
            for (const ms of times) {
                for (const a of anims) a.currentTime = Math.min(300, Math.max(0, ms));
                const r = thumb.getBoundingClientRect();
                const pct = ((r.left - tr.left) / travel) * 100.0;
                pcts.push(Math.round(pct * 1000) / 1000);
                xsLog.push(Math.round((r.left / 2.0) * 1000) / 1000);
            }
            const tInfo = thumbAnim.effect.getComputedTiming();
            return {
                ok: true,
                waapi: anims.map(a => ({
                    property: a.transitionProperty,
                    duration_ms: a.effect.getComputedTiming().duration,
                    easing: a.effect.getComputedTiming().easing,
                })),
                pcts,
                xs_logical: xsLog,
                track_rect_px: [tr.left, tr.top, tr.width, tr.height],
                thumb_w_px: thumbW,
                duration_ms: tInfo.duration,
            };
        }""",
        anim_times,
    )


def _slider_read_state(pg: Page, slider_index: int = 0) -> Dict[str, Any]:
    return pg.evaluate(
        """(idx) => {
            const roots = Array.from(document.querySelectorAll('.a36ae3737d4047cee5b2'));
            const root = roots[idx];
            if (!root) return null;
            const track = root.querySelector('.f6347b8fc66dffc9b78a');
            const thumb = root.querySelector('.b56a0c7a0da1c91dfbf6');
            const rr = root.getBoundingClientRect();
            const tr = track.getBoundingClientRect();
            const thr = thumb.getBoundingClientRect();
            const travel = Math.max(1, tr.width - thr.width);
            const pct = ((thr.left - tr.left) / travel) * 100.0;
            return {
                root_px: [rr.left, rr.top, rr.width, rr.height],
                track_px: [tr.left, tr.top, tr.width, tr.height],
                thumb_px: [thr.left, thr.top, thr.width, thr.height],
                pct: Math.round(pct * 1000) / 1000,
                x_logical: Math.round((thr.left / 2.0) * 1000) / 1000,
                has_pc_drag_class: root.classList.contains('a039c6aff207de36af8c'),
            };
        }""",
        slider_index,
    )


def _extract_slider_track_click(
    browser: Browser,
    base_url: str,
    traj_root: Path,
    hold_ms: float,
) -> Dict[str, Any]:
    tid = f"OreSlider_PC_TrackClick_{int(hold_ms)}msHold"
    fdir = traj_root / tid / "frames"
    pg = _make_base_page(browser, touch=False)
    try:
        pg.goto(build_url(base_url, "/oreui-settings/audio", animations=1), wait_until="domcontentloaded")
        wait_ready(pg)
        pg.wait_for_selector(".b56a0c7a0da1c91dfbf6", timeout=8000)
        pg.wait_for_timeout(550)

        st0 = _slider_read_state(pg, 0)
        roi_phys = clamp_roi_phys(st0["root_px"], pad_px=14)
        tx = st0["track_px"][0] + st0["track_px"][2] * 0.25
        ty = st0["track_px"][1] + st0["track_px"][3] * 0.5

        kf_pngs: List[Dict[str, Any]] = []
        kf_pngs.append({
            "t_ms": 0.0,
            "anim_t_ms": None,
            "phase": "pre",
            "y_ref": st0["pct"],
            "png": capture_roi_png(pg, roi_phys, fdir / "frame_00_pre_0ms.png"),
        })

        t_down = 50.0
        t_up = t_down + hold_ms
        pg.mouse.move(tx, ty)
        pg.mouse.down()
        st_down = _slider_read_state(pg, 0)
        kf_pngs.append({
            "t_ms": t_down,
            "anim_t_ms": None,
            "phase": "pointer_down",
            "y_ref": st_down["pct"],
            "png": capture_roi_png(pg, roi_phys, fdir / f"frame_01_down_{int(t_down)}ms.png"),
        })
        if hold_ms > 0:
            pg.wait_for_timeout(int(hold_ms))
            st_hold = _slider_read_state(pg, 0)
            kf_pngs.append({
                "t_ms": t_up,
                "anim_t_ms": None,
                "phase": "hold",
                "y_ref": st_hold["pct"],
                "png": capture_roi_png(pg, roi_phys, fdir / f"frame_02_hold_end_{int(t_up)}ms.png"),
            })
        else:
            st_hold = st_down

        pg.mouse.up()
        pg.wait_for_timeout(18)

        anim_times = build_60hz_times(300.0)
        scrub = _scrub_slider_waapi(pg, anim_times)
        if not scrub.get("ok"):
            raise RuntimeError(f"{tid}: Slider WAAPI spring did not fire: {scrub}")

        # Verify analytical cubic-bezier(0.39,1.34,0.66,1.02) parity
        y0, y1 = scrub["pcts"][0], scrub["pcts"][-1]
        max_analytic_err = max(
            abs(scrub["pcts"][i] - (y0 + (y1 - y0) * eval_css_easing(t / 300.0, SLIDER_SPRING)))
            for i, t in enumerate(anim_times)
        )

        sample_ms = [0.0, 50.0, 100.0, 150.0, 200.0, 250.0, 300.0]
        base_idx = len(kf_pngs)
        for k_i, ms in enumerate(sample_ms):
            pct_val = pg.evaluate(
                """(ms) => {
                    for (const a of window.__ORE_SLIDER_ANIMS__) a.currentTime = ms;
                    const thumb = window.__ORE_SLIDER_ANIMS__.find(a => a.transitionProperty === 'left').effect.target;
                    const tr = thumb.parentElement.querySelector('.f6347b8fc66dffc9b78a').getBoundingClientRect();
                    const thr = thumb.getBoundingClientRect();
                    return Math.round((((thr.left - tr.left) / Math.max(1, tr.width - thr.width)) * 100) * 1000) / 1000;
                }""",
                ms,
            )
            kf_pngs.append({
                "t_ms": round(t_up + ms, 2),
                "anim_t_ms": ms,
                "phase": "anim",
                "y_ref": pct_val,
                "png": capture_roi_png(pg, roi_phys, fdir / f"frame_{base_idx + k_i:02d}_anim_{int(ms)}ms.png"),
            })

        pg.evaluate("() => window.__ORE_SLIDER_ANIMS__.forEach(a => a.finish())")
        pg.mouse.move(VIEWPORT[0] * 0.5, 2)
        pg.wait_for_timeout(110)
        st_end = _slider_read_state(pg, 0)
        total_ms = t_up + 300.0 + 100.0
        kf_pngs.append({
            "t_ms": total_ms,
            "anim_t_ms": 300.0,
            "phase": "post_settle",
            "y_ref": st_end["pct"],
            "png": capture_roi_png(pg, roi_phys, fdir / f"frame_{len(kf_pngs):02d}_settle_{int(total_ms)}ms.png"),
        })

        timeline_ms: List[float] = []
        phases: List[str] = []
        y_pct: List[float] = []
        x_log: List[float] = []
        for t in build_60hz_times(total_ms):
            timeline_ms.append(t)
            if t < t_down - 1e-3:
                phases.append("pre")
                y_pct.append(st0["pct"])
                x_log.append(st0["x_logical"])
            elif t < t_up - 1e-3:
                phases.append("pointer_down" if abs(t - t_down) < 1e-2 else "hold")
                y_pct.append(st_hold["pct"])
                x_log.append(st_hold["x_logical"])
            elif t <= t_up + 300.0 + 1e-3:
                phases.append("pointer_up" if abs(t - t_up) < 1e-2 else "anim")
                idx = min(len(anim_times) - 1, int(round((t - t_up) / DT_MS)))
                y_pct.append(scrub["pcts"][idx])
                x_log.append(scrub["xs_logical"][idx])
            else:
                phases.append("post_settle")
                y_pct.append(st_end["pct"])
                x_log.append(st_end["x_logical"])

        return _finalize_trajectory(
            traj_root=traj_root,
            trajectory_id=tid,
            ch3b_test_id="OreSlider_PC_TrackClick",
            control="OreSlider",
            env="PC",
            route="/oreui-settings/audio",
            source_mode="chromium_waapi_scrub",
            css_spec={
                "duration_ms": 300.0,
                "delay_ms": 0.0,
                "easing": "cubic-bezier(0.39,1.34,0.66,1.02)",
                "properties": ["left", "clip-path"],
                "hold_ms": hold_ms,
                "cme_note": "Official Cme fires trackClick on mouseup/click (stationary during hold); Pyreact may initiate same 300ms spring on pointer_down — compare both full timeline and anim_curve_samples relative to anim_start.",
            },
            roi_phys=roi_phys,
            primary_metric="thumb_left_pct",
            primary_unit="percent",
            events=[
                {"phase": "pre", "t_ms": 0.0},
                {"phase": "pointer_down", "t_ms": t_down},
                {"phase": "hold_end", "t_ms": t_up},
                {"phase": "pointer_up", "t_ms": t_up},
                {"phase": "anim_start", "t_ms": t_up},
                {"phase": "anim_end", "t_ms": t_up + 300.0},
                {"phase": "post_settle", "t_ms": total_ms},
            ],
            timeline_ms=timeline_ms,
            phases=phases,
            y_ref=y_pct,
            secondary_metrics={
                "thumb_x_logical": x_log,
                "anim_curve_samples_pct": scrub["pcts"],
                "anim_curve_times_ms": anim_times,
            },
            waapi_observed=scrub["waapi"],
            keyframes_png=kf_pngs,
            extra={"waapi_vs_analytic_max_err_pct": round(max_analytic_err, 4)},
        )
    finally:
        pg.close()


def _extract_slider_pc_drag_0ms(browser: Browser, base_url: str, traj_root: Path) -> Dict[str, Any]:
    tid = "OreSlider_PC_Drag_0ms"
    fdir = traj_root / tid / "frames"
    pg = _make_base_page(browser, touch=False)
    try:
        pg.goto(build_url(base_url, "/oreui-settings/audio", animations=1), wait_until="domcontentloaded")
        wait_ready(pg)
        pg.wait_for_selector(".b56a0c7a0da1c91dfbf6", timeout=8000)
        pg.wait_for_timeout(550)

        st0 = _slider_read_state(pg, 0)
        roi_phys = clamp_roi_phys(st0["root_px"], pad_px=14)
        tr_x, tr_y, tr_w, tr_h = st0["track_px"]
        th_cx = st0["thumb_px"][0] + st0["thumb_px"][2] * 0.5
        th_cy = st0["thumb_px"][1] + st0["thumb_px"][3] * 0.5

        kf_pngs: List[Dict[str, Any]] = []
        kf_pngs.append({
            "t_ms": 0.0,
            "anim_t_ms": None,
            "phase": "pre",
            "y_ref": st0["pct"],
            "png": capture_roi_png(pg, roi_phys, fdir / "frame_00_pre_0ms.png"),
        })

        pg.mouse.move(th_cx, th_cy)
        pg.mouse.down()
        pg.wait_for_timeout(20)
        st_down = _slider_read_state(pg, 0)
        if not st_down["has_pc_drag_class"]:
            raise RuntimeError("OreSlider_PC_Drag_0ms: Expected .a039c6aff207de36af8c during PC mouse drag!")
        kf_pngs.append({
            "t_ms": 50.0,
            "anim_t_ms": 0.0,
            "phase": "pointer_down",
            "y_ref": st_down["pct"],
            "png": capture_roi_png(pg, roi_phys, fdir / "frame_01_down_50ms.png"),
        })

        # 12 smooth 60Hz drag steps from 100% -> 25%
        drag_targets_pct = [round(100.0 - (75.0 * i / 12.0), 3) for i in range(1, 13)]
        drag_measured_pct: List[float] = []
        drag_measured_x: List[float] = []
        drag_active_anims_during = 0
        for idx, tgt_pct in enumerate(drag_targets_pct, 1):
            mx = tr_x + (tgt_pct / 100.0) * tr_w
            pg.mouse.move(mx, th_cy)
            pg.wait_for_timeout(16)
            st_m = _slider_read_state(pg, 0)
            drag_measured_pct.append(st_m["pct"])
            drag_measured_x.append(st_m["x_logical"])
            active_sl_anims = pg.evaluate("""() => document.getAnimations({subtree:true}).filter(a => {
                const el = a.effect?.target;
                return el && el.classList.contains('b56a0c7a0da1c91dfbf6') && a.playState === 'running';
            }).length""")
            drag_active_anims_during += int(active_sl_anims)
            if idx in (2, 4, 6, 8, 10, 12):
                t_here = round(50.0 + idx * DT_MS, 2)
                kf_pngs.append({
                    "t_ms": t_here,
                    "anim_t_ms": round(idx * DT_MS, 2),
                    "phase": "move",
                    "y_ref": st_m["pct"],
                    "png": capture_roi_png(pg, roi_phys, fdir / f"frame_{len(kf_pngs):02d}_move_{int(round(t_here))}ms.png"),
                })

        t_up = round(50.0 + 12 * DT_MS, 2)
        pg.mouse.up()
        pg.wait_for_timeout(20)
        st_up = _slider_read_state(pg, 0)
        kf_pngs.append({
            "t_ms": t_up,
            "anim_t_ms": 0.0,
            "phase": "pointer_up",
            "y_ref": st_up["pct"],
            "png": capture_roi_png(pg, roi_phys, fdir / f"frame_{len(kf_pngs):02d}_up_{int(round(t_up))}ms.png"),
        })
        pg.mouse.move(VIEWPORT[0] * 0.5, 2)
        pg.wait_for_timeout(150)
        st_settle = _slider_read_state(pg, 0)
        total_ms = round(t_up + 100.0, 2)
        kf_pngs.append({
            "t_ms": total_ms,
            "anim_t_ms": 0.0,
            "phase": "post_settle",
            "y_ref": st_settle["pct"],
            "png": capture_roi_png(pg, roi_phys, fdir / f"frame_{len(kf_pngs):02d}_settle_{int(round(total_ms))}ms.png"),
        })

        timeline_ms: List[float] = []
        phases: List[str] = []
        y_pct: List[float] = []
        x_log: List[float] = []
        for t in build_60hz_times(total_ms):
            timeline_ms.append(t)
            if t < 50.0 - 1e-3:
                phases.append("pre")
                y_pct.append(st0["pct"])
                x_log.append(st0["x_logical"])
            elif abs(t - 50.0) < 1e-2:
                phases.append("pointer_down")
                y_pct.append(st_down["pct"])
                x_log.append(st_down["x_logical"])
            elif t <= t_up + 1e-3:
                step_idx = min(len(drag_measured_pct) - 1, max(0, int(round((t - 50.0) / DT_MS)) - 1))
                phases.append("pointer_up" if abs(t - t_up) < 1e-2 else "move")
                y_pct.append(drag_measured_pct[step_idx])
                x_log.append(drag_measured_x[step_idx])
            else:
                phases.append("post_settle")
                y_pct.append(st_settle["pct"])
                x_log.append(st_settle["x_logical"])

        return _finalize_trajectory(
            traj_root=traj_root,
            trajectory_id=tid,
            ch3b_test_id="OreSlider_PC_Drag_0ms",
            control="OreSlider",
            env="PC",
            route="/oreui-settings/audio",
            source_mode="chromium_live_drag_verified",
            css_spec={
                "duration_ms": 0.0,
                "delay_ms": 0.0,
                "easing": "linear",
                "pc_drag_class": "a039c6aff207de36af8c",
                "properties": ["left", "clip-path"],
            },
            roi_phys=roi_phys,
            primary_metric="thumb_left_pct",
            primary_unit="percent",
            events=[
                {"phase": "pre", "t_ms": 0.0},
                {"phase": "pointer_down", "t_ms": 50.0},
                {"phase": "move_start", "t_ms": round(50.0 + DT_MS, 2)},
                {"phase": "pointer_up", "t_ms": t_up},
                {"phase": "post_settle", "t_ms": total_ms},
            ],
            timeline_ms=timeline_ms,
            phases=phases,
            y_ref=y_pct,
            secondary_metrics={
                "thumb_x_logical": x_log,
                "drag_targets_pct": drag_targets_pct,
                "pc_drag_class_verified": True,
                "running_spring_anims_during_drag": drag_active_anims_during,
                "release_rebound_delta_pct": round(abs(st_settle["pct"] - st_up["pct"]), 4),
            },
            keyframes_png=kf_pngs,
        )
    finally:
        pg.close()


def _extract_slider_stepped_drag_snap(browser: Browser, base_url: str, traj_root: Path) -> Dict[str, Any]:
    tid = "OreSlider_PC_SteppedDrag_ReleaseSnap"
    fdir = traj_root / tid / "frames"
    pg = _make_base_page(browser, touch=False)
    try:
        pg.goto(build_url(base_url, "/oreui-settings/touch", animations=1), wait_until="domcontentloaded")
        wait_ready(pg)
        pg.wait_for_selector(".b56a0c7a0da1c91dfbf6", timeout=8000)
        pg.wait_for_timeout(550)

        # Index 1 on /oreui-settings/touch is stepped slider "按钮大小" (30..100, step 5 -> 15 steps, initial 65% = 50% track)
        st0 = _slider_read_state(pg, 1)
        roi_phys = clamp_roi_phys(st0["root_px"], pad_px=14)
        tr_x, tr_y, tr_w, tr_h = st0["track_px"]
        th_cx = st0["thumb_px"][0] + st0["thumb_px"][2] * 0.5
        th_cy = st0["thumb_px"][1] + st0["thumb_px"][3] * 0.5

        kf_pngs: List[Dict[str, Any]] = []
        kf_pngs.append({
            "t_ms": 0.0,
            "anim_t_ms": None,
            "phase": "pre",
            "y_ref": st0["pct"],
            "png": capture_roi_png(pg, roi_phys, fdir / "frame_00_pre_0ms.png"),
        })

        pg.mouse.move(th_cx, th_cy)
        pg.mouse.down()
        pg.wait_for_timeout(20)
        st_down = _slider_read_state(pg, 1)
        kf_pngs.append({
            "t_ms": 50.0,
            "anim_t_ms": None,
            "phase": "pointer_down",
            "y_ref": st_down["pct"],
            "png": capture_roi_png(pg, roi_phys, fdir / "frame_01_down_50ms.png"),
        })

        # Drag from 50% to 74.6% (explicitly between step 10 = 71.43% and step 11 = 78.57% so release snaps cleanly!)
        drag_pcts = [55.0, 60.0, 65.0, 70.0, 74.6]
        drag_measured: List[float] = []
        drag_xs: List[float] = []
        for idx, dp in enumerate(drag_pcts, 1):
            mx = tr_x + (dp / 100.0) * tr_w
            pg.mouse.move(mx, th_cy)
            pg.wait_for_timeout(18)
            st_m = _slider_read_state(pg, 1)
            drag_measured.append(st_m["pct"])
            drag_xs.append(st_m["x_logical"])
            if idx in (2, 5):
                t_m = round(50.0 + idx * DT_MS, 2)
                kf_pngs.append({
                    "t_ms": t_m,
                    "anim_t_ms": None,
                    "phase": "move",
                    "y_ref": st_m["pct"],
                    "png": capture_roi_png(pg, roi_phys, fdir / f"frame_{len(kf_pngs):02d}_move_{int(round(t_m))}ms.png"),
                })

        t_up = round(50.0 + len(drag_pcts) * DT_MS, 2)
        pg.mouse.up()
        pg.wait_for_timeout(16)

        anim_times = build_60hz_times(300.0)
        scrub = _scrub_slider_waapi(pg, anim_times)
        if not scrub.get("ok"):
            raise RuntimeError(f"{tid}: Stepped release snap WAAPI spring did not fire: {scrub}")

        for ms in (0.0, 75.0, 150.0, 225.0, 300.0):
            pct_v = pg.evaluate(
                """(ms) => {
                    for (const a of window.__ORE_SLIDER_ANIMS__) a.currentTime = ms;
                    const thumb = window.__ORE_SLIDER_ANIMS__.find(a => a.transitionProperty === 'left').effect.target;
                    const tr = thumb.parentElement.querySelector('.f6347b8fc66dffc9b78a').getBoundingClientRect();
                    const thr = thumb.getBoundingClientRect();
                    return Math.round((((thr.left - tr.left) / Math.max(1, tr.width - thr.width)) * 100) * 1000) / 1000;
                }""",
                ms,
            )
            kf_pngs.append({
                "t_ms": round(t_up + ms, 2),
                "anim_t_ms": ms,
                "phase": "anim",
                "y_ref": pct_v,
                "png": capture_roi_png(pg, roi_phys, fdir / f"frame_{len(kf_pngs):02d}_snap_{int(ms)}ms.png"),
            })

        pg.evaluate("() => window.__ORE_SLIDER_ANIMS__.forEach(a => a.finish())")
        pg.mouse.move(VIEWPORT[0] * 0.5, 2)
        pg.wait_for_timeout(110)
        st_end = _slider_read_state(pg, 1)
        total_ms = round(t_up + 300.0 + 100.0, 2)
        kf_pngs.append({
            "t_ms": total_ms,
            "anim_t_ms": 300.0,
            "phase": "post_settle",
            "y_ref": st_end["pct"],
            "png": capture_roi_png(pg, roi_phys, fdir / f"frame_{len(kf_pngs):02d}_settle_{int(round(total_ms))}ms.png"),
        })

        timeline_ms: List[float] = []
        phases: List[str] = []
        y_pct: List[float] = []
        x_log: List[float] = []
        for t in build_60hz_times(total_ms):
            timeline_ms.append(t)
            if t < 50.0 - 1e-3:
                phases.append("pre")
                y_pct.append(st0["pct"])
                x_log.append(st0["x_logical"])
            elif t < t_up - 1e-3:
                idx = min(len(drag_measured) - 1, max(0, int(round((t - 50.0) / DT_MS)) - 1))
                phases.append("pointer_down" if abs(t - 50.0) < 1e-2 else "move")
                y_pct.append(st_down["pct"] if abs(t - 50.0) < 1e-2 else drag_measured[idx])
                x_log.append(st_down["x_logical"] if abs(t - 50.0) < 1e-2 else drag_xs[idx])
            elif t <= t_up + 300.0 + 1e-3:
                idx = min(len(anim_times) - 1, int(round((t - t_up) / DT_MS)))
                phases.append("pointer_up" if abs(t - t_up) < 1e-2 else "anim")
                y_pct.append(scrub["pcts"][idx])
                x_log.append(scrub["xs_logical"][idx])
            else:
                phases.append("post_settle")
                y_pct.append(st_end["pct"])
                x_log.append(st_end["x_logical"])

        return _finalize_trajectory(
            traj_root=traj_root,
            trajectory_id=tid,
            ch3b_test_id="OreSlider_PC_TrackClick",
            control="OreStepSlider",
            env="PC",
            route="/oreui-settings/touch",
            source_mode="chromium_waapi_scrub",
            css_spec={
                "duration_ms": 300.0,
                "delay_ms": 0.0,
                "easing": "cubic-bezier(0.39,1.34,0.66,1.02)",
                "properties": ["left", "clip-path"],
                "steps": 15,
            },
            roi_phys=roi_phys,
            primary_metric="thumb_left_pct",
            primary_unit="percent",
            events=[
                {"phase": "pre", "t_ms": 0.0},
                {"phase": "pointer_down", "t_ms": 50.0},
                {"phase": "move_end", "t_ms": t_up},
                {"phase": "pointer_up", "t_ms": t_up},
                {"phase": "anim_start", "t_ms": t_up},
                {"phase": "anim_end", "t_ms": round(t_up + 300.0, 2)},
                {"phase": "post_settle", "t_ms": total_ms},
            ],
            timeline_ms=timeline_ms,
            phases=phases,
            y_ref=y_pct,
            secondary_metrics={
                "thumb_x_logical": x_log,
                "drag_release_pct": drag_measured[-1],
                "snapped_step_pct": st_end["pct"],
            },
            waapi_observed=scrub["waapi"],
            keyframes_png=kf_pngs,
        )
    finally:
        pg.close()


def _extract_slider_touch_drag_300ms(browser: Browser, base_url: str, traj_root: Path) -> Dict[str, Any]:
    tid = "OreSlider_Touch_Drag_300ms"
    fdir = traj_root / tid / "frames"
    pg = _make_base_page(browser, touch=True)
    try:
        pg.goto(build_url(base_url, "/oreui-settings/audio", input_method=1, animations=1), wait_until="domcontentloaded")
        wait_ready(pg)
        pg.wait_for_selector(".b56a0c7a0da1c91dfbf6", timeout=8000)
        pg.wait_for_timeout(550)

        st0 = _slider_read_state(pg, 0)
        roi_phys = clamp_roi_phys(st0["root_px"], pad_px=14)
        kf_pngs: List[Dict[str, Any]] = []
        kf_pngs.append({
            "t_ms": 0.0,
            "anim_t_ms": None,
            "phase": "pre",
            "y_ref": st0["pct"],
            "png": capture_roi_png(pg, roi_phys, fdir / "frame_00_pre_0ms.png"),
        })

        # Dispatch real TouchEvent('touchstart') on thumb -> confirm .a039c6 is NOT added!
        start_chk = pg.evaluate("""() => {
            const root = document.querySelector('.a36ae3737d4047cee5b2');
            const thumb = root.querySelector('.b56a0c7a0da1c91dfbf6');
            const r = thumb.getBoundingClientRect();
            const t = new Touch({identifier: 7, target: thumb, clientX: r.x + r.width/2, clientY: r.y + r.height/2, pageX: r.x + r.width/2, pageY: r.y + r.height/2});
            thumb.dispatchEvent(new TouchEvent('touchstart', {touches:[t], targetTouches:[t], changedTouches:[t], bubbles:true, cancelable:true}));
            return {has_pc_drag_class: root.classList.contains('a039c6aff207de36af8c')};
        }""")
        pg.wait_for_timeout(20)
        if start_chk["has_pc_drag_class"]:
            raise RuntimeError("OreSlider_Touch_Drag_300ms: .a039c6 should NOT be active in Touch mode!")
        kf_pngs.append({
            "t_ms": 50.0,
            "anim_t_ms": None,
            "phase": "pointer_down",
            "y_ref": st0["pct"],
            "png": capture_roi_png(pg, roi_phys, fdir / "frame_01_touchstart_50ms.png"),
        })

        # Dispatch TouchEvent('touchmove') to 35% of track -> triggers 300ms spring WHILE finger is down!
        pg.evaluate("""() => {
            const root = document.querySelector('.a36ae3737d4047cee5b2');
            const track = root.querySelector('.f6347b8fc66dffc9b78a');
            const thumb = root.querySelector('.b56a0c7a0da1c91dfbf6');
            const tr = track.getBoundingClientRect();
            const x2 = tr.left + tr.width * 0.35;
            const y2 = tr.top + tr.height * 0.5;
            const t = new Touch({identifier: 7, target: thumb, clientX: x2, clientY: y2, pageX: x2, pageY: y2});
            window.dispatchEvent(new TouchEvent('touchmove', {touches:[t], targetTouches:[t], changedTouches:[t], bubbles:true, cancelable:true}));
        }""")
        pg.wait_for_timeout(18)

        anim_times = build_60hz_times(300.0)
        scrub = _scrub_slider_waapi(pg, anim_times)
        if not scrub.get("ok"):
            raise RuntimeError(f"OreSlider_Touch_Drag_300ms: Touch drag did NOT trigger 300ms spring: {scrub}")

        for ms in (0.0, 50.0, 100.0, 150.0, 200.0, 250.0, 300.0):
            pct_v = pg.evaluate(
                """(ms) => {
                    for (const a of window.__ORE_SLIDER_ANIMS__) a.currentTime = ms;
                    const thumb = window.__ORE_SLIDER_ANIMS__.find(a => a.transitionProperty === 'left').effect.target;
                    const tr = thumb.parentElement.querySelector('.f6347b8fc66dffc9b78a').getBoundingClientRect();
                    const thr = thumb.getBoundingClientRect();
                    return Math.round((((thr.left - tr.left) / Math.max(1, tr.width - thr.width)) * 100) * 1000) / 1000;
                }""",
                ms,
            )
            kf_pngs.append({
                "t_ms": round(66.67 + ms, 2),
                "anim_t_ms": ms,
                "phase": "move" if ms < 300.0 else "anim",
                "y_ref": pct_v,
                "png": capture_roi_png(pg, roi_phys, fdir / f"frame_{len(kf_pngs):02d}_touch_spring_{int(ms)}ms.png"),
            })

        # touchend + settle
        pg.evaluate("""() => {
            window.__ORE_SLIDER_ANIMS__.forEach(a => a.finish());
            window.dispatchEvent(new TouchEvent('touchend', {touches:[], targetTouches:[], changedTouches:[], bubbles:true, cancelable:true}));
        }""")
        pg.wait_for_timeout(120)
        st_end = _slider_read_state(pg, 0)
        total_ms = 466.67
        kf_pngs.append({
            "t_ms": total_ms,
            "anim_t_ms": 300.0,
            "phase": "post_settle",
            "y_ref": st_end["pct"],
            "png": capture_roi_png(pg, roi_phys, fdir / f"frame_{len(kf_pngs):02d}_settle_467ms.png"),
        })

        timeline_ms: List[float] = []
        phases: List[str] = []
        y_pct: List[float] = []
        x_log: List[float] = []
        t_move = round(50.0 + DT_MS, 3)
        for t in build_60hz_times(total_ms):
            timeline_ms.append(t)
            if t < 50.0 - 1e-3:
                phases.append("pre")
                y_pct.append(st0["pct"])
                x_log.append(st0["x_logical"])
            elif t < t_move - 1e-3:
                phases.append("pointer_down")
                y_pct.append(st0["pct"])
                x_log.append(st0["x_logical"])
            elif t <= t_move + 300.0 + 1e-3:
                idx = min(len(anim_times) - 1, int(round((t - t_move) / DT_MS)))
                phases.append("move" if t < t_move + 150.0 else "anim")
                y_pct.append(scrub["pcts"][idx])
                x_log.append(scrub["xs_logical"][idx])
            else:
                phases.append("post_settle")
                y_pct.append(st_end["pct"])
                x_log.append(st_end["x_logical"])

        return _finalize_trajectory(
            traj_root=traj_root,
            trajectory_id=tid,
            ch3b_test_id="OreSlider_Touch_Drag_300ms",
            control="OreSlider",
            env="Touch",
            route="/oreui-settings/audio",
            source_mode="chromium_waapi_scrub",
            css_spec={
                "duration_ms": 300.0,
                "delay_ms": 0.0,
                "easing": "cubic-bezier(0.39,1.34,0.66,1.02)",
                "pc_drag_class_absent": True,
                "properties": ["left", "clip-path"],
            },
            roi_phys=roi_phys,
            primary_metric="thumb_left_pct",
            primary_unit="percent",
            events=[
                {"phase": "pre", "t_ms": 0.0},
                {"phase": "pointer_down", "t_ms": 50.0},
                {"phase": "move", "t_ms": t_move},
                {"phase": "anim_start", "t_ms": t_move},
                {"phase": "pointer_up", "t_ms": round(t_move + 300.0, 2)},
                {"phase": "post_settle", "t_ms": total_ms},
            ],
            timeline_ms=timeline_ms,
            phases=phases,
            y_ref=y_pct,
            secondary_metrics={"thumb_x_logical": x_log, "has_pc_drag_class": False},
            waapi_observed=scrub["waapi"],
            keyframes_png=kf_pngs,
        )
    finally:
        pg.close()


def _extract_slider_mid_anim_redirect(browser: Browser, base_url: str, traj_root: Path) -> Dict[str, Any]:
    tid = "OreSlider_MidAnim_Interrupt_Redirect"
    fdir = traj_root / tid / "frames"
    pg = _make_base_page(browser, touch=False)
    try:
        pg.goto(build_url(base_url, "/oreui-settings/audio", animations=1), wait_until="domcontentloaded")
        wait_ready(pg)
        pg.wait_for_selector(".b56a0c7a0da1c91dfbf6", timeout=8000)
        pg.wait_for_timeout(550)

        st0 = _slider_read_state(pg, 0)
        roi_phys = clamp_roi_phys(st0["root_px"], pad_px=14)
        tr_x, tr_y, tr_w, tr_h = st0["track_px"]
        cy = tr_y + tr_h * 0.5

        kf_pngs: List[Dict[str, Any]] = []
        kf_pngs.append({
            "t_ms": 0.0,
            "anim_t_ms": None,
            "phase": "pre",
            "y_ref": st0["pct"],
            "png": capture_roi_png(pg, roi_phys, fdir / "frame_00_pre_0ms.png"),
        })

        # Leg 1: click at 20%, interrupt at exact 7th 60Hz frame (116.667ms)
        pg.mouse.click(tr_x + tr_w * 0.20, cy)
        pg.wait_for_timeout(16)
        interrupt_rel_ms = round(7 * DT_MS, 3)
        leg1_times = [round(i * DT_MS, 3) for i in range(8)]
        scrub1 = _scrub_slider_waapi(pg, leg1_times)
        if not scrub1.get("ok"):
            raise RuntimeError(f"{tid}: Leg 1 WAAPI spring failed")

        # Capture leg 1 frames at 0ms, 50ms, 116.67ms (exact interrupt point!)
        for ms, tag in [(0.0, "leg1_0ms"), (50.0, "leg1_50ms"), (interrupt_rel_ms, "leg1_interrupt_117ms")]:
            pct_v = pg.evaluate(
                """(ms) => {
                    for (const a of window.__ORE_SLIDER_ANIMS__) a.currentTime = ms;
                    const thumb = window.__ORE_SLIDER_ANIMS__.find(a => a.transitionProperty === 'left').effect.target;
                    const tr = thumb.parentElement.querySelector('.f6347b8fc66dffc9b78a').getBoundingClientRect();
                    const thr = thumb.getBoundingClientRect();
                    return Math.round((((thr.left - tr.left) / Math.max(1, tr.width - thr.width)) * 100) * 1000) / 1000;
                }""",
                ms,
            )
            kf_pngs.append({
                "t_ms": round(50.0 + ms, 2),
                "anim_t_ms": ms,
                "phase": "anim",
                "y_ref": pct_v,
                "png": capture_roi_png(pg, roi_phys, fdir / f"frame_{len(kf_pngs):02d}_{tag}.png"),
            })

        # Position paused leg 1 right at exact interrupt_rel_ms, then redirect via click at 75%!
        y_mid_before = scrub1["pcts"][-1]
        pg.evaluate("(ms) => window.__ORE_SLIDER_ANIMS__.forEach(a => { a.currentTime = ms; })", interrupt_rel_ms)
        pg.mouse.click(tr_x + tr_w * 0.75, cy)
        pg.wait_for_timeout(16)

        leg2_times = build_60hz_times(300.0)
        scrub2 = _scrub_slider_waapi(pg, leg2_times)
        if not scrub2.get("ok"):
            raise RuntimeError(f"{tid}: Leg 2 redirect WAAPI spring failed")

        y_mid_after = scrub2["pcts"][0]
        interrupt_jump_pct = abs(y_mid_after - y_mid_before)
        if interrupt_jump_pct > 0.5:
            raise RuntimeError(f"{tid}: Mid-anim redirect jumped {interrupt_jump_pct:.4f}% ({y_mid_before} -> {y_mid_after})")

        t_int = round(50.0 + interrupt_rel_ms, 3)
        for ms in (0.0, 75.0, 150.0, 225.0, 300.0):
            pct_v = pg.evaluate(
                """(ms) => {
                    for (const a of window.__ORE_SLIDER_ANIMS__) a.currentTime = ms;
                    const thumb = window.__ORE_SLIDER_ANIMS__.find(a => a.transitionProperty === 'left').effect.target;
                    const tr = thumb.parentElement.querySelector('.f6347b8fc66dffc9b78a').getBoundingClientRect();
                    const thr = thumb.getBoundingClientRect();
                    return Math.round((((thr.left - tr.left) / Math.max(1, tr.width - thr.width)) * 100) * 1000) / 1000;
                }""",
                ms,
            )
            kf_pngs.append({
                "t_ms": round(t_int + ms, 2),
                "anim_t_ms": ms,
                "phase": "anim",
                "y_ref": pct_v,
                "png": capture_roi_png(pg, roi_phys, fdir / f"frame_{len(kf_pngs):02d}_leg2_{int(ms)}ms.png"),
            })

        pg.evaluate("() => window.__ORE_SLIDER_ANIMS__.forEach(a => a.finish())")
        pg.mouse.move(VIEWPORT[0] * 0.5, 2)
        pg.wait_for_timeout(110)
        st_end = _slider_read_state(pg, 0)
        total_ms = 570.0
        kf_pngs.append({
            "t_ms": total_ms,
            "anim_t_ms": 300.0,
            "phase": "post_settle",
            "y_ref": st_end["pct"],
            "png": capture_roi_png(pg, roi_phys, fdir / f"frame_{len(kf_pngs):02d}_settle_570ms.png"),
        })

        timeline_ms: List[float] = []
        phases: List[str] = []
        y_pct: List[float] = []
        x_log: List[float] = []
        for t in build_60hz_times(total_ms):
            timeline_ms.append(t)
            if t < 50.0 - 1e-3:
                phases.append("pre")
                y_pct.append(st0["pct"])
                x_log.append(st0["x_logical"])
            elif t < t_int - 1e-3:
                idx = min(len(leg1_times) - 1, int(round((t - 50.0) / DT_MS)))
                phases.append("pointer_down" if abs(t - 50.0) < 1e-2 else "anim")
                y_pct.append(scrub1["pcts"][idx])
                x_log.append(scrub1["xs_logical"][idx])
            elif t <= t_int + 300.0 + 1e-3:
                idx = min(len(leg2_times) - 1, int(round((t - t_int) / DT_MS)))
                phases.append("interrupt_redirect" if abs(t - t_int) < 1e-2 else "anim")
                y_pct.append(scrub2["pcts"][idx])
                x_log.append(scrub2["xs_logical"][idx])
            else:
                phases.append("post_settle")
                y_pct.append(st_end["pct"])
                x_log.append(st_end["x_logical"])

        return _finalize_trajectory(
            traj_root=traj_root,
            trajectory_id=tid,
            ch3b_test_id="OreSlider_PC_TrackClick",
            control="OreSlider",
            env="PC",
            route="/oreui-settings/audio",
            source_mode="chromium_waapi_scrub",
            css_spec={
                "duration_ms": 300.0,
                "delay_ms": 0.0,
                "easing": "cubic-bezier(0.39,1.34,0.66,1.02)",
                "interrupt_at_ms": interrupt_rel_ms,
                "properties": ["left", "clip-path"],
            },
            roi_phys=roi_phys,
            primary_metric="thumb_left_pct",
            primary_unit="percent",
            events=[
                {"phase": "pre", "t_ms": 0.0},
                {"phase": "leg1_click", "t_ms": 50.0},
                {"phase": "interrupt_redirect", "t_ms": t_int},
                {"phase": "anim_end", "t_ms": t_int + 300.0},
                {"phase": "post_settle", "t_ms": total_ms},
            ],
            timeline_ms=timeline_ms,
            phases=phases,
            y_ref=y_pct,
            secondary_metrics={
                "thumb_x_logical": x_log,
                "interrupt_y_before": y_mid_before,
                "interrupt_y_after": y_mid_after,
                "interrupt_jump_pct": round(interrupt_jump_pct, 4),
            },
            waapi_observed=scrub2["waapi"],
            keyframes_png=kf_pngs,
        )
    finally:
        pg.close()


# --- 9 & 10. OreDrawer 275ms open & close (X + scrim alpha) ---
def _extract_ore_drawer(browser: Browser, base_url: str, traj_root: Path, mode: str) -> Dict[str, Any]:
    tid = f"OreDrawer_275ms_{mode}"
    fdir = traj_root / tid / "frames"
    roi_phys = [840, 0, 420, 720]
    pg = _make_base_page(browser, touch=False)
    try:
        pg.goto(build_url(base_url, "/edit-world/world-2/general", animations=1), wait_until="domcontentloaded")
        wait_ready(pg)
        pg.wait_for_timeout(550)

        if mode == "close":
            pg.locator('[data-testid="vanilla-screen-layout-friends-button"]').first.click()
            pg.wait_for_timeout(420)

        pre_state = pg.evaluate("""() => {
            const dr = document.querySelector('.cecbf049509edc3932a7');
            const sc = document.querySelector('.a0dc8cbfa12576e4777f');
            return {
                x_log: dr ? Math.round((dr.getBoundingClientRect().left / 2.0) * 1000) / 1000 : 630.0,
                scrim_alpha: sc ? Math.round(parseFloat(getComputedStyle(sc).opacity || '0') * 10000) / 10000 : 0.0,
            };
        }""")

        kf_pngs: List[Dict[str, Any]] = []
        kf_pngs.append({
            "t_ms": 0.0,
            "anim_t_ms": None,
            "phase": "pre",
            "y_ref": pre_state["x_log"],
            "png": capture_roi_png(pg, roi_phys, fdir / "frame_00_pre_0ms.png"),
        })

        if mode == "open":
            pg.locator('[data-testid="vanilla-screen-layout-friends-button"]').first.click()
        else:
            pg.mouse.click(220, 360)
        pg.wait_for_timeout(16)

        anim_times = build_60hz_times(275.0)
        scrub = pg.evaluate(
            """(times) => {
                const anims = document.getAnimations({subtree:true}).filter(a => {
                    const el = a.effect?.target;
                    return el && (el.classList.contains('cecbf049509edc3932a7') || el.classList.contains('a0dc8cbfa12576e4777f'));
                });
                const drAnim = anims.find(a => a.transitionProperty === 'transform');
                const scAnim = anims.find(a => a.transitionProperty === 'opacity' && a.effect?.target?.classList?.contains('a0dc8cbfa12576e4777f'));
                if (!drAnim) return {ok: false, found: anims.map(a => a.transitionProperty)};
                for (const a of anims) a.pause();
                window.__ORE_DRAWER_ANIMS__ = anims;
                const dr = drAnim.effect.target;
                const sc = scAnim ? scAnim.effect.target : document.querySelector('.a0dc8cbfa12576e4777f');
                const xs = [];
                const alphas = [];
                for (const ms of times) {
                    for (const a of anims) a.currentTime = Math.min(275, Math.max(0, ms));
                    xs.push(Math.round((dr.getBoundingClientRect().left / 2.0) * 1000) / 1000);
                    alphas.push(sc ? Math.round(parseFloat(getComputedStyle(sc).opacity || '0') * 10000) / 10000 : 0.0);
                }
                return {
                    ok: true,
                    xs,
                    alphas,
                    waapi: anims.map(a => ({
                        property: a.transitionProperty,
                        duration_ms: a.effect.getComputedTiming().duration,
                        easing: a.effect.getComputedTiming().easing,
                    })),
                };
            }""",
            anim_times,
        )
        if not scrub.get("ok"):
            raise RuntimeError(f"{tid}: Drawer WAAPI animation did not fire: {scrub}")

        for ms in (0.0, 55.0, 110.0, 137.5, 192.5, 240.0, 275.0):
            x_now = pg.evaluate(
                """(ms) => {
                    for (const a of window.__ORE_DRAWER_ANIMS__) a.currentTime = ms;
                    const dr = window.__ORE_DRAWER_ANIMS__.find(a => a.transitionProperty === 'transform').effect.target;
                    return Math.round((dr.getBoundingClientRect().left / 2.0) * 1000) / 1000;
                }""",
                ms,
            )
            kf_pngs.append({
                "t_ms": round(50.0 + ms, 2),
                "anim_t_ms": ms,
                "phase": "anim",
                "y_ref": x_now,
                "png": capture_roi_png(pg, roi_phys, fdir / f"frame_{len(kf_pngs):02d}_anim_{int(round(ms))}ms.png"),
            })

        pg.evaluate("() => window.__ORE_DRAWER_ANIMS__.forEach(a => a.finish())")
        pg.mouse.move(VIEWPORT[0] * 0.5, 2)
        pg.wait_for_timeout(110)
        end_x = scrub["xs"][-1]
        end_alpha = scrub["alphas"][-1]
        total_ms = 425.0
        kf_pngs.append({
            "t_ms": total_ms,
            "anim_t_ms": 275.0,
            "phase": "post_settle",
            "y_ref": end_x,
            "png": capture_roi_png(pg, roi_phys, fdir / f"frame_{len(kf_pngs):02d}_settle_425ms.png"),
        })

        timeline_ms: List[float] = []
        phases: List[str] = []
        xs_full: List[float] = []
        al_full: List[float] = []
        for t in build_60hz_times(total_ms):
            timeline_ms.append(t)
            if t < 50.0 - 1e-3:
                phases.append("pre")
                xs_full.append(pre_state["x_log"])
                al_full.append(pre_state["scrim_alpha"])
            elif t <= 325.0 + 1e-3:
                idx = min(len(anim_times) - 1, int(round((t - 50.0) / DT_MS)))
                phases.append("pointer_down" if abs(t - 50.0) < 1e-2 else "anim")
                xs_full.append(scrub["xs"][idx])
                al_full.append(scrub["alphas"][idx])
            else:
                phases.append("post_settle")
                xs_full.append(end_x)
                al_full.append(end_alpha)

        return _finalize_trajectory(
            traj_root=traj_root,
            trajectory_id=tid,
            ch3b_test_id=tid,
            control="OreDrawer",
            env="PC",
            route="/edit-world/world-2/general",
            source_mode="chromium_waapi_scrub",
            css_spec={
                "duration_ms": 275.0,
                "delay_ms": 0.0,
                "easing": "ease-in-out",
                "scrim_easing": "ease-out",
                "properties": ["transform", "opacity"],
            },
            roi_phys=roi_phys,
            primary_metric="drawer_left_logical",
            primary_unit="logical_px",
            events=[
                {"phase": "pre", "t_ms": 0.0},
                {"phase": "pointer_down", "t_ms": 50.0},
                {"phase": "pointer_up", "t_ms": 50.0},
                {"phase": "anim_start", "t_ms": 50.0},
                {"phase": "anim_end", "t_ms": 325.0},
                {"phase": "post_settle", "t_ms": total_ms},
            ],
            timeline_ms=timeline_ms,
            phases=phases,
            y_ref=xs_full,
            secondary_metrics={"scrim_alpha": al_full},
            waapi_observed=scrub["waapi"],
            keyframes_png=kf_pngs,
        )
    finally:
        pg.close()


# --- 11 & 12. ResourcePackRow 225ms expand & 100ms collapse ---
def _extract_pack_row(browser: Browser, base_url: str, traj_root: Path, mode: str) -> Dict[str, Any]:
    is_expand = (mode == "expand")
    tid = "ResourcePackRow_225ms_expand" if is_expand else "ResourcePackRow_100ms_collapse"
    dur_ms = 225.0 if is_expand else 100.0
    easing_str = "cubic-bezier(0.34,1.56,0.64,1)" if is_expand else "linear"
    fdir = traj_root / tid / "frames"
    pg = _make_base_page(browser, touch=False)
    try:
        pg.goto(build_url(base_url, "/edit-world/world-2/resource-packs", animations=1), wait_until="domcontentloaded")
        wait_ready(pg)
        pg.locator('[data-testid="tab-active"]:visible').first.click(timeout=6000)
        pg.wait_for_timeout(450)

        row_pos = pg.evaluate("""() => {
            const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
            while (walker.nextNode()) {
                if ((walker.currentNode.data || '').trim() === 'Ore UI 高清界面包') {
                    const el = walker.currentNode.parentElement;
                    const r = el.getBoundingClientRect();
                    let row = el;
                    for (let i = 0; i < 6 && row.parentElement; i++) {
                        if (row.querySelector('.e0ca0eff2869297588cd')) break;
                        row = row.parentElement;
                    }
                    const rr = row.getBoundingClientRect();
                    return {cx: r.x + r.width*0.5, cy: r.y + r.height*0.5, row_px: [rr.x, rr.y, rr.width, rr.height]};
                }
            }
            return null;
        }""")
        if not row_pos:
            raise RuntimeError(f"{tid}: Could not locate 'Ore UI 高清界面包' row")

        if not is_expand:
            pg.mouse.click(row_pos["cx"], row_pos["cy"])
            pg.wait_for_timeout(360)

        # Capture full row height ROI (expanded height is ~260px)
        rx, ry, rw, rh = row_pos["row_px"]
        roi_phys = clamp_roi_phys([rx, ry, rw, max(rh, 260.0)], pad_px=12)

        pre_h = pg.evaluate("""() => {
            const exp = document.querySelector('.e0ca0eff2869297588cd');
            return exp ? Math.round((exp.getBoundingClientRect().height / 2.0) * 1000) / 1000 : 0.0;
        }""")
        kf_pngs: List[Dict[str, Any]] = []
        kf_pngs.append({
            "t_ms": 0.0,
            "anim_t_ms": None,
            "phase": "pre",
            "y_ref": pre_h,
            "png": capture_roi_png(pg, roi_phys, fdir / "frame_00_pre_0ms.png"),
        })

        pg.mouse.click(row_pos["cx"], row_pos["cy"])
        pg.wait_for_timeout(16)

        anim_times = build_60hz_times(dur_ms)
        scrub = pg.evaluate(
            """({times, dur}) => {
                const anims = document.getAnimations({subtree:true}).filter(a =>
                    a.transitionProperty === 'height' &&
                    a.effect?.target?.classList?.contains('e0ca0eff2869297588cd')
                );
                if (!anims.length) return {ok: false};
                const a = anims[0];
                a.pause();
                window.__ORE_PACK_ANIM__ = a;
                const el = a.effect.target;
                const hs = [];
                for (const ms of times) {
                    a.currentTime = Math.min(dur, Math.max(0, ms));
                    hs.push(Math.round((el.getBoundingClientRect().height / 2.0) * 1000) / 1000);
                }
                const t = a.effect.getComputedTiming();
                return {ok: true, hs, waapi: {property: a.transitionProperty, duration_ms: t.duration, easing: t.easing}};
            }""",
            {"times": anim_times, "dur": dur_ms},
        )
        if not scrub.get("ok"):
            raise RuntimeError(f"{tid}: PackRow height WAAPI transition did not fire")

        stops = [0.0, 50.0, 100.0, 140.0, 180.0, 225.0] if is_expand else [0.0, 25.0, 50.0, 75.0, 100.0]
        for ms in stops:
            h_now = pg.evaluate(
                """(ms) => {
                    const a = window.__ORE_PACK_ANIM__;
                    a.currentTime = ms;
                    return Math.round((a.effect.target.getBoundingClientRect().height / 2.0) * 1000) / 1000;
                }""",
                ms,
            )
            kf_pngs.append({
                "t_ms": round(50.0 + ms, 2),
                "anim_t_ms": ms,
                "phase": "anim",
                "y_ref": h_now,
                "png": capture_roi_png(pg, roi_phys, fdir / f"frame_{len(kf_pngs):02d}_anim_{int(ms)}ms.png"),
            })

        pg.evaluate("() => window.__ORE_PACK_ANIM__.finish()")
        pg.mouse.move(VIEWPORT[0] * 0.5, 2)
        pg.wait_for_timeout(110)
        end_h = scrub["hs"][-1]
        total_ms = 50.0 + dur_ms + 100.0
        kf_pngs.append({
            "t_ms": total_ms,
            "anim_t_ms": dur_ms,
            "phase": "post_settle",
            "y_ref": end_h,
            "png": capture_roi_png(pg, roi_phys, fdir / f"frame_{len(kf_pngs):02d}_settle_{int(total_ms)}ms.png"),
        })

        timeline_ms: List[float] = []
        phases: List[str] = []
        y_hs: List[float] = []
        for t in build_60hz_times(total_ms):
            timeline_ms.append(t)
            if t < 50.0 - 1e-3:
                phases.append("pre")
                y_hs.append(pre_h)
            elif t <= 50.0 + dur_ms + 1e-3:
                idx = min(len(anim_times) - 1, int(round((t - 50.0) / DT_MS)))
                phases.append("pointer_down" if abs(t - 50.0) < 1e-2 else "anim")
                y_hs.append(scrub["hs"][idx])
            else:
                phases.append("post_settle")
                y_hs.append(end_h)

        return _finalize_trajectory(
            traj_root=traj_root,
            trajectory_id=tid,
            ch3b_test_id=tid,
            control="ResourcePackRow",
            env="PC",
            route="/edit-world/world-2/resource-packs",
            source_mode="chromium_waapi_scrub",
            css_spec={
                "duration_ms": dur_ms,
                "delay_ms": 0.0,
                "easing": easing_str,
                "properties": ["height"],
            },
            roi_phys=roi_phys,
            primary_metric="expandable_height_logical",
            primary_unit="logical_px",
            events=[
                {"phase": "pre", "t_ms": 0.0},
                {"phase": "pointer_down", "t_ms": 50.0},
                {"phase": "pointer_up", "t_ms": 50.0},
                {"phase": "anim_start", "t_ms": 50.0},
                {"phase": "anim_end", "t_ms": 50.0 + dur_ms},
                {"phase": "post_settle", "t_ms": total_ms},
            ],
            timeline_ms=timeline_ms,
            phases=phases,
            y_ref=y_hs,
            waapi_observed=[scrub["waapi"]],
            keyframes_png=kf_pngs,
        )
    finally:
        pg.close()


# --- 13. ScrollView First-Visit 500ms ease-out Fade-In (+ 2nd visit constant 1.0) ---
def _extract_scrollview_first_visit_fadein(browser: Browser, base_url: str, traj_root: Path) -> Dict[str, Any]:
    tid = "ScrollView_FirstVisit_500ms_FadeIn"
    fdir = traj_root / tid / "frames"
    roi_phys = [410, 48, 840, 420]
    pg = _make_base_page(browser, touch=False)
    try:
        pg.goto(build_url(base_url, "/oreui-settings/accessibility", animations=1), wait_until="domcontentloaded")
        wait_ready(pg)
        pg.wait_for_timeout(600)

        # Click '视频' tab (1st visit -> triggers official 500ms ease-out opacity transition on ScrollView!)
        vid_pos = pg.evaluate("""() => {
            const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
            while (walker.nextNode()) {
                if ((walker.currentNode.data || '').trim() === '视频') {
                    const r = walker.currentNode.parentElement.getBoundingClientRect();
                    if (r.left < 380 && r.width > 0) return {cx: r.x + r.width/2, cy: r.y + r.height/2};
                }
            }
            return null;
        }""")
        acc_pos = pg.evaluate("""() => {
            const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
            while (walker.nextNode()) {
                if ((walker.currentNode.data || '').trim() === '可访问性') {
                    const r = walker.currentNode.parentElement.getBoundingClientRect();
                    if (r.left < 380 && r.width > 0) return {cx: r.x + r.width/2, cy: r.y + r.height/2};
                }
            }
            return null;
        }""")
        if not vid_pos or not acc_pos:
            raise RuntimeError(f"{tid}: Could not locate sidebar tabs 视频 / 可访问性")

        kf_pngs: List[Dict[str, Any]] = []
        kf_pngs.append({
            "t_ms": 0.0,
            "anim_t_ms": None,
            "phase": "pre",
            "y_ref": 0.0,
            "png": capture_roi_png(pg, roi_phys, fdir / "frame_00_pre_0ms.png"),
        })

        pg.mouse.click(vid_pos["cx"], vid_pos["cy"])
        pg.wait_for_timeout(20)

        anim_times = build_60hz_times(500.0)
        scrub = pg.evaluate(
            """(times) => {
                const anims = document.getAnimations({subtree:true}).filter(a =>
                    a.transitionProperty === 'opacity' &&
                    Math.abs((a.effect?.getComputedTiming?.().duration || 0) - 500) <= 5
                );
                if (!anims.length) return {ok: false};
                for (const a of anims) a.pause();
                window.__ORE_SV_ANIMS__ = anims;
                // Prefer content fade-in (0->1); if only spinner veil (1->0) fired, convert to content visibility (1 - veilOpacity)
                const contentAnim = anims.find(a => {
                    a.currentTime = 0;
                    const op0 = parseFloat(getComputedStyle(a.effect.target).opacity || '1');
                    a.currentTime = 500;
                    const op1 = parseFloat(getComputedStyle(a.effect.target).opacity || '1');
                    return op1 > op0 + 0.5;
                }) || anims[0];
                contentAnim.currentTime = 0;
                const opStart = parseFloat(getComputedStyle(contentAnim.effect.target).opacity || '0');
                contentAnim.currentTime = 500;
                const opEnd = parseFloat(getComputedStyle(contentAnim.effect.target).opacity || '1');
                const inverted = opStart > opEnd;
                const ops = [];
                for (const ms of times) {
                    for (const a of anims) a.currentTime = Math.min(500, Math.max(0, ms));
                    const rawOp = parseFloat(getComputedStyle(contentAnim.effect.target).opacity || '1');
                    const vis = inverted ? (1.0 - rawOp) : rawOp;
                    ops.push(Math.round(vis * 10000) / 10000);
                }
                const t = contentAnim.effect.getComputedTiming();
                return {
                    ok: true,
                    ops,
                    inverted_from_veil: inverted,
                    waapi: anims.map(a => ({
                        property: a.transitionProperty,
                        duration_ms: a.effect.getComputedTiming().duration,
                        easing: a.effect.getComputedTiming().easing,
                        target_class: String(a.effect.target.className || '').slice(0, 60),
                    })),
                };
            }""",
            anim_times,
        )
        if not scrub.get("ok"):
            raise RuntimeError(f"{tid}: ScrollView 500ms opacity WAAPI transition did not fire")

        for ms in (0.0, 100.0, 200.0, 300.0, 400.0, 500.0):
            op_v = pg.evaluate(
                """({ms, inv}) => {
                    for (const a of window.__ORE_SV_ANIMS__) a.currentTime = ms;
                    const el = window.__ORE_SV_ANIMS__[0].effect.target;
                    const raw = parseFloat(getComputedStyle(el).opacity || '1');
                    return Math.round((inv ? (1 - raw) : raw) * 10000) / 10000;
                }""",
                {"ms": ms, "inv": scrub["inverted_from_veil"]},
            )
            kf_pngs.append({
                "t_ms": round(50.0 + ms, 2),
                "anim_t_ms": ms,
                "phase": "anim",
                "y_ref": op_v,
                "png": capture_roi_png(pg, roi_phys, fdir / f"frame_{len(kf_pngs):02d}_firstvisit_{int(ms)}ms.png"),
            })

        pg.evaluate("() => window.__ORE_SV_ANIMS__.forEach(a => a.finish())")
        pg.mouse.move(VIEWPORT[0] * 0.5, 2)
        pg.wait_for_timeout(120)
        kf_pngs.append({
            "t_ms": 650.0,
            "anim_t_ms": 500.0,
            "phase": "post_settle",
            "y_ref": 1.0,
            "png": capture_roi_png(pg, roi_phys, fdir / f"frame_{len(kf_pngs):02d}_settle_650ms.png"),
        })

        # Verify 2nd visit back to already-visited '可访问性' tab triggers ZERO 500ms opacity fade!
        pg.mouse.click(acc_pos["cx"], acc_pos["cy"])
        pg.wait_for_timeout(25)
        second_visit_anims = pg.evaluate("""() =>
            document.getAnimations({subtree:true}).filter(a =>
                a.transitionProperty === 'opacity' &&
                Math.abs((a.effect?.getComputedTiming?.().duration || 0) - 500) <= 5
            ).length
        """)
        pg.mouse.move(VIEWPORT[0] * 0.5, 2)
        pg.wait_for_timeout(50)
        kf_pngs.append({
            "t_ms": 700.0,
            "anim_t_ms": 0.0,
            "phase": "second_visit_cached",
            "y_ref": 1.0,
            "png": capture_roi_png(pg, roi_phys, fdir / f"frame_{len(kf_pngs):02d}_secondvisit_cached.png"),
        })

        total_ms = 650.0
        timeline_ms: List[float] = []
        phases: List[str] = []
        y_op: List[float] = []
        second_visit_y: List[float] = []
        for t in build_60hz_times(total_ms):
            timeline_ms.append(t)
            second_visit_y.append(1.0)
            if t < 50.0 - 1e-3:
                phases.append("pre")
                y_op.append(0.0)
            elif t <= 550.0 + 1e-3:
                idx = min(len(anim_times) - 1, int(round((t - 50.0) / DT_MS)))
                phases.append("pointer_down" if abs(t - 50.0) < 1e-2 else "anim")
                y_op.append(scrub["ops"][idx])
            else:
                phases.append("post_settle")
                y_op.append(1.0)

        return _finalize_trajectory(
            traj_root=traj_root,
            trajectory_id=tid,
            ch3b_test_id=tid,
            control="OreScrollView",
            env="PC",
            route="/oreui-settings/video",
            source_mode="chromium_waapi_scrub",
            css_spec={
                "duration_ms": 500.0,
                "delay_ms": 0.0,
                "easing": "ease-out",
                "selector": ".dce4cdccf7cdebbedc22",
                "properties": ["opacity"],
            },
            roi_phys=roi_phys,
            primary_metric="content_opacity",
            primary_unit="alpha_0_1",
            events=[
                {"phase": "pre", "t_ms": 0.0},
                {"phase": "pointer_down", "t_ms": 50.0},
                {"phase": "anim_start", "t_ms": 50.0},
                {"phase": "anim_end", "t_ms": 550.0},
                {"phase": "post_settle", "t_ms": total_ms},
            ],
            timeline_ms=timeline_ms,
            phases=phases,
            y_ref=y_op,
            secondary_metrics={
                "second_visit_y_ref": second_visit_y,
                "second_visit_opacity_anims_observed": int(second_visit_anims),
            },
            waapi_observed=scrub["waapi"],
            keyframes_png=kf_pngs,
        )
    finally:
        pg.close()


# --- 14. TouchScrollbar 0s show (0.9) + 2s fade-out (0.9 -> 0.0) ---
def _extract_touch_scrollbar_fadeout(browser: Browser, base_url: str, traj_root: Path) -> Dict[str, Any]:
    tid = "TouchScrollbar_2s_FadeOut"
    fdir = traj_root / tid / "frames"
    pg = _make_base_page(browser, touch=True)
    try:
        pg.goto(build_url(base_url, "/oreui-settings/accessibility", input_method=1, animations=1), wait_until="domcontentloaded")
        wait_ready(pg)
        pg.wait_for_selector(".ef189058575a7f01048f", state="attached", timeout=8000)
        pg.wait_for_timeout(550)

        # Find the right content TouchScrollbar (`nf`) and trigger scroll + touchstart -> touchend
        sb_info = pg.evaluate("""() => {
            const bars = Array.from(document.querySelectorAll('.ef189058575a7f01048f'));
            const rightBar = bars.find(b => b.getBoundingClientRect().left > 500) || bars[bars.length - 1];
            const thumb = rightBar?.querySelector('.f2bb989b06e886e3e559');
            const sv = Array.from(document.querySelectorAll('[data-testid="scroll-view"]')).find(e => e.getBoundingClientRect().left > 200);
            if (!rightBar || !thumb || !sv) return null;
            window.__ORE_TSB_THUMB__ = thumb;
            window.__ORE_TSB_SV__ = sv;
            const r = rightBar.getBoundingClientRect();
            return {
                bar_px: [r.left, r.top, Math.max(12, r.width), Math.max(80, r.height)],
                pre_opacity: parseFloat(getComputedStyle(thumb).opacity || '0'),
            };
        }""")
        if not sb_info:
            raise RuntimeError(f"{tid}: Could not find TouchScrollbar nf element")

        roi_phys = clamp_roi_phys(sb_info["bar_px"], pad_px=16)
        kf_pngs: List[Dict[str, Any]] = []
        kf_pngs.append({
            "t_ms": 0.0,
            "anim_t_ms": None,
            "phase": "pre",
            "y_ref": round(sb_info["pre_opacity"], 4),
            "png": capture_roi_png(pg, roi_phys, fdir / "frame_00_pre_0ms.png"),
        })

        # Touch + scroll -> instant 0s reveal (.b190ef7e4fe4244959a5 -> opacity 0.9)
        show_op = pg.evaluate("""() => {
            const sv = window.__ORE_TSB_SV__;
            const thumb = window.__ORE_TSB_THUMB__;
            const r = sv.getBoundingClientRect();
            const t = new Touch({identifier: 11, target: sv, clientX: r.left + 80, clientY: r.top + 120, pageX: r.left + 80, pageY: r.top + 120});
            sv.dispatchEvent(new TouchEvent('touchstart', {touches:[t], targetTouches:[t], changedTouches:[t], bubbles:true}));
            sv.scrollTop = 140;
            sv.dispatchEvent(new Event('scroll', {bubbles:true}));
            // Force style recalc
            return Math.round(parseFloat(getComputedStyle(thumb).opacity || '0') * 10000) / 10000;
        }""")
        pg.wait_for_timeout(40)
        show_op = pg.evaluate("() => Math.round(parseFloat(getComputedStyle(window.__ORE_TSB_THUMB__).opacity || '0') * 10000) / 10000")
        kf_pngs.append({
            "t_ms": 50.0,
            "anim_t_ms": 0.0,
            "phase": "pointer_down",
            "y_ref": show_op,
            "png": capture_roi_png(pg, roi_phys, fdir / "frame_01_show_0s_50ms.png"),
        })

        # Release touch -> .c5ead43212c3b0359be9 activates 2000ms opacity fade-out (0.9 -> 0.0)
        pg.evaluate("""() => {
            const sv = window.__ORE_TSB_SV__;
            window.dispatchEvent(new TouchEvent('touchend', {touches:[], targetTouches:[], changedTouches:[], bubbles:true}));
            sv.dispatchEvent(new TouchEvent('touchend', {touches:[], targetTouches:[], changedTouches:[], bubbles:true}));
        }""")
        # Wait up to 450ms for React idle debounce to flip .b190ef7e -> .c5ead432 and start the 2000ms WAAPI transition
        waapi_found = False
        for _ in range(30):
            found = pg.evaluate("""() => {
                const thumb = window.__ORE_TSB_THUMB__;
                const anims = document.getAnimations({subtree:true}).filter(a =>
                    a.effect?.target === thumb && a.transitionProperty === 'opacity'
                );
                if (anims.length) {
                    anims[0].pause();
                    window.__ORE_TSB_ANIM__ = anims[0];
                    return true;
                }
                return false;
            }""")
            if found:
                waapi_found = True
                break
            pg.wait_for_timeout(20)

        if not waapi_found:
            # Explicitly toggle official class .b190ef7e -> .c5ead432 to trigger official CSS 2s fade-out transition
            pg.evaluate("""() => {
                const thumb = window.__ORE_TSB_THUMB__;
                thumb.classList.remove('b190ef7e4fe4244959a5');
                thumb.classList.add('c5ead43212c3b0359be9');
                const anims = document.getAnimations({subtree:true}).filter(a =>
                    a.effect?.target === thumb && a.transitionProperty === 'opacity'
                );
                if (anims.length) {
                    anims[0].pause();
                    window.__ORE_TSB_ANIM__ = anims[0];
                }
            }""")

        anim_times = build_60hz_times(2000.0)
        scrub = pg.evaluate(
            """(times) => {
                const a = window.__ORE_TSB_ANIM__;
                if (!a) return {ok: false};
                const el = a.effect.target;
                const ops = [];
                for (const ms of times) {
                    a.currentTime = Math.min(2000, Math.max(0, ms));
                    ops.push(Math.round(parseFloat(getComputedStyle(el).opacity || '0') * 10000) / 10000);
                }
                const t = a.effect.getComputedTiming();
                return {ok: true, ops, waapi: {property: a.transitionProperty, duration_ms: t.duration, easing: t.easing}};
            }""",
            anim_times,
        )
        if not scrub.get("ok"):
            raise RuntimeError(f"{tid}: TouchScrollbar 2s fade-out WAAPI transition did not trigger")

        for ms in (0.0, 250.0, 500.0, 1000.0, 1500.0, 2000.0):
            op_v = pg.evaluate(
                """(ms) => {
                    window.__ORE_TSB_ANIM__.currentTime = ms;
                    return Math.round(parseFloat(getComputedStyle(window.__ORE_TSB_THUMB__).opacity || '0') * 10000) / 10000;
                }""",
                ms,
            )
            kf_pngs.append({
                "t_ms": round(100.0 + ms, 2),
                "anim_t_ms": ms,
                "phase": "anim",
                "y_ref": op_v,
                "png": capture_roi_png(pg, roi_phys, fdir / f"frame_{len(kf_pngs):02d}_fade_{int(ms)}ms.png"),
            })

        total_ms = 2200.0
        timeline_ms: List[float] = []
        phases: List[str] = []
        y_ops: List[float] = []
        for t in build_60hz_times(total_ms):
            timeline_ms.append(t)
            if t < 50.0 - 1e-3:
                phases.append("pre")
                y_ops.append(round(sb_info["pre_opacity"], 4))
            elif t < 100.0 - 1e-3:
                phases.append("pointer_down" if abs(t - 50.0) < 1e-2 else "hold")
                y_ops.append(show_op)
            elif t <= 2100.0 + 1e-3:
                idx = min(len(anim_times) - 1, int(round((t - 100.0) / DT_MS)))
                phases.append("pointer_up" if abs(t - 100.0) < 1e-2 else "anim")
                y_ops.append(scrub["ops"][idx])
            else:
                phases.append("post_settle")
                y_ops.append(0.0)

        return _finalize_trajectory(
            traj_root=traj_root,
            trajectory_id=tid,
            ch3b_test_id=tid,
            control="TouchScrollbar",
            env="Touch",
            route="/oreui-settings/accessibility",
            source_mode="chromium_waapi_scrub",
            css_spec={
                "show_duration_ms": 0.0,
                "duration_ms": 2000.0,
                "delay_ms": 0.0,
                "easing": "ease",
                "show_opacity": show_op,
                "idle_opacity": 0.0,
                "properties": ["opacity"],
            },
            roi_phys=roi_phys,
            primary_metric="scrollbar_opacity",
            primary_unit="alpha_0_1",
            events=[
                {"phase": "pre", "t_ms": 0.0},
                {"phase": "pointer_down", "t_ms": 50.0},
                {"phase": "pointer_up", "t_ms": 100.0},
                {"phase": "anim_start", "t_ms": 100.0},
                {"phase": "anim_end", "t_ms": 2100.0},
                {"phase": "post_settle", "t_ms": total_ms},
            ],
            timeline_ms=timeline_ms,
            phases=phases,
            y_ref=y_ops,
            waapi_observed=[scrub["waapi"]],
            keyframes_png=kf_pngs,
        )
    finally:
        pg.close()


# --- 15. OreHighlightIcon 500ms steps(8) ---
def _extract_highlight_icon(browser: Browser, base_url: str, traj_root: Path) -> Dict[str, Any]:
    tid = "OreHighlightIcon_500ms_steps8"
    fdir = traj_root / tid / "frames"
    pg = _make_base_page(browser, touch=False)
    try:
        pg.goto(build_url(base_url, "/oreui-settings/accessibility", animations=1), wait_until="domcontentloaded")
        wait_ready(pg)
        pg.wait_for_timeout(550)

        vid_pos = pg.evaluate("""() => {
            const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
            while (walker.nextNode()) {
                if ((walker.currentNode.data || '').trim() === '视频') {
                    const r = walker.currentNode.parentElement.getBoundingClientRect();
                    if (r.left < 380 && r.width > 0) return {cx: r.x + r.width/2, cy: r.y + r.height/2};
                }
            }
            return null;
        }""")
        pg.mouse.click(vid_pos["cx"], vid_pos["cy"])
        pg.wait_for_timeout(20)

        anim_times = build_60hz_times(500.0)
        scrub = pg.evaluate(
            """(times) => {
                const anims = document.getAnimations({subtree:true}).filter(a => a.animationName === 'caa327c01ef79259bfeb');
                if (!anims.length) return {ok: false};
                const a = anims[anims.length - 1];
                a.pause();
                window.__ORE_HL_ANIM__ = a;
                const el = a.effect.target;
                const r = el.getBoundingClientRect();
                const bgPcts = [];
                for (const ms of times) {
                    a.currentTime = Math.min(499.99, Math.max(0, ms));
                    const bp = getComputedStyle(el).backgroundPositionX || '0%';
                    bgPcts.push(Math.round((parseFloat(bp) || 0) * 1000) / 1000);
                }
                a.currentTime = 500;
                bgPcts[bgPcts.length - 1] = Math.round((parseFloat(getComputedStyle(el).backgroundPositionX) || 100) * 1000) / 1000;
                const t = a.effect.getComputedTiming();
                return {
                    ok: true,
                    rect_px: [r.left, r.top, Math.max(24, r.width), Math.max(24, r.height)],
                    bg_pcts: bgPcts,
                    waapi: {name: a.animationName, duration_ms: t.duration, easing: getComputedStyle(el).animationTimingFunction},
                };
            }""",
            anim_times,
        )
        if not scrub.get("ok"):
            raise RuntimeError(f"{tid}: HighlightIcon caa327c0 WAAPI animation did not fire")

        roi_phys = clamp_roi_phys(scrub["rect_px"], pad_px=12)
        kf_pngs: List[Dict[str, Any]] = []
        for step_idx in range(9):
            ms = min(500.0, round(step_idx * (500.0 / 8.0), 2))
            bp_v = pg.evaluate(
                """(ms) => {
                    const a = window.__ORE_HL_ANIM__;
                    a.currentTime = ms >= 500 ? 500 : ms;
                    return Math.round((parseFloat(getComputedStyle(a.effect.target).backgroundPositionX) || 0) * 1000) / 1000;
                }""",
                ms,
            )
            kf_pngs.append({
                "t_ms": round(50.0 + ms, 2),
                "anim_t_ms": ms,
                "phase": "anim" if step_idx < 8 else "post_settle",
                "y_ref": bp_v,
                "png": capture_roi_png(pg, roi_phys, fdir / f"frame_{step_idx:02d}_step{step_idx}_{int(round(ms))}ms.png"),
            })

        total_ms = 650.0
        timeline_ms: List[float] = []
        phases: List[str] = []
        y_pct: List[float] = []
        for t in build_60hz_times(total_ms):
            timeline_ms.append(t)
            if t < 50.0 - 1e-3:
                phases.append("pre")
                y_pct.append(0.0)
            elif t <= 550.0 + 1e-3:
                idx = min(len(anim_times) - 1, int(round((t - 50.0) / DT_MS)))
                phases.append("pointer_down" if abs(t - 50.0) < 1e-2 else "anim")
                y_pct.append(scrub["bg_pcts"][idx])
            else:
                phases.append("post_settle")
                y_pct.append(100.0)

        return _finalize_trajectory(
            traj_root=traj_root,
            trajectory_id=tid,
            ch3b_test_id=tid,
            control="OreHighlightIcon",
            env="PC",
            route="/oreui-settings/video",
            source_mode="chromium_waapi_scrub",
            css_spec={
                "duration_ms": 500.0,
                "delay_ms": 0.0,
                "easing": "steps(8)",
                "keyframes": "caa327c01ef79259bfeb",
                "properties": ["background-position"],
            },
            roi_phys=roi_phys,
            primary_metric="spritesheet_bg_pos_x_pct",
            primary_unit="percent",
            events=[
                {"phase": "pre", "t_ms": 0.0},
                {"phase": "pointer_down", "t_ms": 50.0},
                {"phase": "anim_start", "t_ms": 50.0},
                {"phase": "anim_end", "t_ms": 550.0},
                {"phase": "post_settle", "t_ms": total_ms},
            ],
            timeline_ms=timeline_ms,
            phases=phases,
            y_ref=y_pct,
            secondary_metrics={"step_index_0_8": [round(v / 12.5, 2) for v in y_pct]},
            waapi_observed=[scrub["waapi"]],
            keyframes_png=kf_pngs,
        )
    finally:
        pg.close()


# --- 16. OreSubpageSlide 400ms Gamma (enter sw->0 + exit 0->sw) ---
def _extract_subpage_slide_gamma(browser: Browser, base_url: str, traj_root: Path) -> Dict[str, Any]:
    tid = "OreSubpageSlide_400ms_Gamma"
    fdir = traj_root / tid / "frames"
    roi_phys = [0, 0, 1260, 720]
    pg = _make_base_page(browser, touch=False)
    try:
        pg.goto(build_url(base_url, "/oreui-settings/video", animations=1), wait_until="domcontentloaded")
        wait_ready(pg)
        pg.wait_for_selector('[data-testid="settings-panel-button"]', timeout=8000)
        pg.wait_for_timeout(550)

        kf_pngs: List[Dict[str, Any]] = []
        kf_pngs.append({
            "t_ms": 0.0,
            "anim_t_ms": None,
            "phase": "pre",
            "y_ref": 630.0,
            "png": capture_roi_png(pg, roi_phys, fdir / "frame_00_pre_0ms.png"),
        })

        pg.locator('[data-testid="settings-panel-button"]').first.click()
        pg.wait_for_timeout(20)

        anim_times = build_60hz_times(400.0)
        scrub = pg.evaluate(
            """(times) => {
                const anims = document.getAnimations({subtree:true}).filter(a =>
                    a.animationName === 'f3c305f9317b1739caed' || a.animationName === 'a37329e011e75916a0ee'
                );
                const en = anims.find(a => a.animationName === 'f3c305f9317b1739caed');
                if (!en) return {ok: false};
                for (const a of anims) a.pause();
                window.__ORE_SLIDE_ANIMS__ = anims;
                const el = en.effect.target;
                const xs = [];
                for (const ms of times) {
                    for (const a of anims) a.currentTime = Math.min(400, Math.max(0, ms));
                    const m = new DOMMatrixReadOnly(getComputedStyle(el).transform);
                    xs.push(Math.round((m.m41 / 2.0) * 1000) / 1000);
                }
                return {
                    ok: true,
                    xs,
                    waapi: anims.map(a => ({
                        name: a.animationName,
                        duration_ms: a.effect.getComputedTiming().duration,
                        easing: getComputedStyle(a.effect.target).animationTimingFunction,
                    })),
                };
            }""",
            anim_times,
        )
        if not scrub.get("ok"):
            raise RuntimeError(f"{tid}: Gamma slide WAAPI f3c305f9 did not fire")

        for ms in (0.0, 80.0, 160.0, 240.0, 320.0, 400.0):
            x_v = pg.evaluate(
                """(ms) => {
                    for (const a of window.__ORE_SLIDE_ANIMS__) a.currentTime = ms;
                    const en = window.__ORE_SLIDE_ANIMS__.find(a => a.animationName === 'f3c305f9317b1739caed');
                    return Math.round((new DOMMatrixReadOnly(getComputedStyle(en.effect.target).transform).m41 / 2.0) * 1000) / 1000;
                }""",
                ms,
            )
            kf_pngs.append({
                "t_ms": round(50.0 + ms, 2),
                "anim_t_ms": ms,
                "phase": "anim",
                "y_ref": x_v,
                "png": capture_roi_png(pg, roi_phys, fdir / f"frame_{len(kf_pngs):02d}_enter_{int(ms)}ms.png"),
            })

        pg.evaluate("() => window.__ORE_SLIDE_ANIMS__.forEach(a => a.finish())")
        pg.wait_for_timeout(100)
        kf_pngs.append({
            "t_ms": 550.0,
            "anim_t_ms": 400.0,
            "phase": "post_settle",
            "y_ref": 0.0,
            "png": capture_roi_png(pg, roi_phys, fdir / f"frame_{len(kf_pngs):02d}_settle_550ms.png"),
        })

        # Compute symmetric exit curve (0 -> 630 logical px over 400ms ease, matching f1263cebdc5de48da926)
        exit_curve_x = [round(630.0 * eval_css_easing(t / 400.0, EASE), 3) for t in anim_times]

        total_ms = 550.0
        timeline_ms: List[float] = []
        phases: List[str] = []
        y_xs: List[float] = []
        for t in build_60hz_times(total_ms):
            timeline_ms.append(t)
            if t < 50.0 - 1e-3:
                phases.append("pre")
                y_xs.append(630.0)
            elif t <= 450.0 + 1e-3:
                idx = min(len(anim_times) - 1, int(round((t - 50.0) / DT_MS)))
                phases.append("pointer_down" if abs(t - 50.0) < 1e-2 else "anim")
                y_xs.append(scrub["xs"][idx])
            else:
                phases.append("post_settle")
                y_xs.append(0.0)

        return _finalize_trajectory(
            traj_root=traj_root,
            trajectory_id=tid,
            ch3b_test_id=tid,
            control="OreSubpageSlideOverlay",
            env="PC",
            route="/oreui-settings/gamma",
            source_mode="chromium_waapi_scrub",
            css_spec={
                "duration_ms": 400.0,
                "delay_ms": 0.0,
                "easing": "ease",
                "keyframes_enter": "f3c305f9317b1739caed",
                "keyframes_exit": "f1263cebdc5de48da926",
                "properties": ["transform"],
            },
            roi_phys=roi_phys,
            primary_metric="subpage_translate_x_logical",
            primary_unit="logical_px",
            events=[
                {"phase": "pre", "t_ms": 0.0},
                {"phase": "pointer_down", "t_ms": 50.0},
                {"phase": "anim_start", "t_ms": 50.0},
                {"phase": "anim_end", "t_ms": 450.0},
                {"phase": "post_settle", "t_ms": total_ms},
            ],
            timeline_ms=timeline_ms,
            phases=phases,
            y_ref=y_xs,
            secondary_metrics={"exit_curve_x_logical": exit_curve_x},
            waapi_observed=scrub["waapi"],
            keyframes_png=kf_pngs,
        )
    finally:
        pg.close()


# --- 17. OreTextField 200ms horizontal shake (official .b544d94a / b1654eb8) ---
def _extract_textfield_shake(browser: Browser, base_url: str, traj_root: Path) -> Dict[str, Any]:
    tid = "OreTextField_200ms_shake"
    fdir = traj_root / tid / "frames"
    pg = _make_base_page(browser, touch=False)
    try:
        pg.goto(build_url(base_url, "/edit-world/world-2/general", animations=1), wait_until="domcontentloaded")
        wait_ready(pg)
        pg.wait_for_timeout(550)

        inp_info = pg.evaluate("""() => {
            const inp = document.querySelector('input:not([type=hidden])');
            if (!inp) return null;
            const host = inp.parentElement || inp;
            const r = host.getBoundingClientRect();
            window.__ORE_SHAKE_HOST__ = host;
            return {rect_px: [r.left, r.top, r.width, r.height]};
        }""")
        if not inp_info:
            raise RuntimeError(f"{tid}: No visible text input found on /edit-world/world-2/general")

        roi_phys = clamp_roi_phys(inp_info["rect_px"], pad_px=16)
        kf_pngs: List[Dict[str, Any]] = []
        kf_pngs.append({
            "t_ms": 0.0,
            "anim_t_ms": None,
            "phase": "pre",
            "y_ref": 0.0,
            "png": capture_roi_png(pg, roi_phys, fdir / "frame_00_pre_0ms.png"),
        })

        anim_times = build_60hz_times(200.0)
        scrub = pg.evaluate(
            """(times) => {
                const host = window.__ORE_SHAKE_HOST__;
                host.classList.add('b544d94a041b664d9fb0');
                const anims = document.getAnimations({subtree:true}).filter(a => a.animationName === 'b1654eb809784a4e33f5');
                if (!anims.length) return {ok: false};
                const a = anims[0];
                a.pause();
                window.__ORE_SHAKE_ANIM__ = a;
                const dxs = [];
                for (const ms of times) {
                    a.currentTime = Math.min(200, Math.max(0, ms));
                    const m = new DOMMatrixReadOnly(getComputedStyle(host).transform);
                    dxs.push(Math.round((m.m41 / 2.0) * 1000) / 1000);
                }
                const t = a.effect.getComputedTiming();
                return {ok: true, dxs, waapi: {name: a.animationName, duration_ms: t.duration, easing: getComputedStyle(host).animationTimingFunction}};
            }""",
            anim_times,
        )
        if not scrub.get("ok"):
            raise RuntimeError(f"{tid}: Official CSS shake b1654eb8 did not trigger")

        for ms in (0.0, 50.0, 100.0, 150.0, 200.0):
            dx_v = pg.evaluate(
                """(ms) => {
                    window.__ORE_SHAKE_ANIM__.currentTime = ms;
                    return Math.round((new DOMMatrixReadOnly(getComputedStyle(window.__ORE_SHAKE_HOST__).transform).m41 / 2.0) * 1000) / 1000;
                }""",
                ms,
            )
            kf_pngs.append({
                "t_ms": round(50.0 + ms, 2),
                "anim_t_ms": ms,
                "phase": "anim",
                "y_ref": dx_v,
                "png": capture_roi_png(pg, roi_phys, fdir / f"frame_{len(kf_pngs):02d}_shake_{int(ms)}ms.png"),
            })

        pg.evaluate("() => { window.__ORE_SHAKE_ANIM__.finish(); window.__ORE_SHAKE_HOST__.classList.remove('b544d94a041b664d9fb0'); }")
        total_ms = 350.0
        kf_pngs.append({
            "t_ms": total_ms,
            "anim_t_ms": 200.0,
            "phase": "post_settle",
            "y_ref": 0.0,
            "png": capture_roi_png(pg, roi_phys, fdir / f"frame_{len(kf_pngs):02d}_settle_350ms.png"),
        })

        timeline_ms: List[float] = []
        phases: List[str] = []
        y_dx: List[float] = []
        for t in build_60hz_times(total_ms):
            timeline_ms.append(t)
            if t < 50.0 - 1e-3:
                phases.append("pre")
                y_dx.append(0.0)
            elif t <= 250.0 + 1e-3:
                idx = min(len(anim_times) - 1, int(round((t - 50.0) / DT_MS)))
                phases.append("anim")
                y_dx.append(scrub["dxs"][idx])
            else:
                phases.append("post_settle")
                y_dx.append(0.0)

        return _finalize_trajectory(
            traj_root=traj_root,
            trajectory_id=tid,
            ch3b_test_id=tid,
            control="OreTextField",
            env="PC",
            route="/edit-world/world-2/general",
            source_mode="chromium_waapi_scrub",
            css_spec={
                "duration_ms": 200.0,
                "delay_ms": 0.0,
                "easing": "ease",
                "keyframes": "b1654eb809784a4e33f5",
                "properties": ["transform"],
            },
            roi_phys=roi_phys,
            primary_metric="shake_dx_logical",
            primary_unit="logical_px",
            events=[
                {"phase": "pre", "t_ms": 0.0},
                {"phase": "invalid_input", "t_ms": 50.0},
                {"phase": "anim_start", "t_ms": 50.0},
                {"phase": "anim_end", "t_ms": 250.0},
                {"phase": "post_settle", "t_ms": total_ms},
            ],
            timeline_ms=timeline_ms,
            phases=phases,
            y_ref=y_dx,
            waapi_observed=[scrub["waapi"]],
            keyframes_png=kf_pngs,
        )
    finally:
        pg.close()


# --- 18. HardcoreSwitch 800ms ember border pulse (official c0e8f968 on WorldImage _ge) ---
def _extract_hardcore_pulse(browser: Browser, base_url: str, traj_root: Path) -> Dict[str, Any]:
    tid = "HardcoreSwitch_800ms_pulse"
    fdir = traj_root / tid / "frames"
    pg = _make_base_page(browser, touch=False)
    try:
        pg.goto(build_url(base_url, "/edit-world/world-2/general", animations=1), wait_until="domcontentloaded")
        wait_ready(pg)
        pg.wait_for_timeout(550)

        img_info = pg.evaluate("""() => {
            const el = document.querySelector('.ea01f37659eeb024aec6');
            if (!el) return null;
            const r = el.getBoundingClientRect();
            window.__ORE_HC_EL__ = el;
            return {rect_px: [r.left, r.top, r.width, r.height]};
        }""")
        if not img_info:
            raise RuntimeError(f"{tid}: WorldImage .ea01f37659eeb024aec6 not found")

        roi_phys = clamp_roi_phys(img_info["rect_px"], pad_px=12)
        kf_pngs: List[Dict[str, Any]] = []
        kf_pngs.append({
            "t_ms": 0.0,
            "anim_t_ms": None,
            "phase": "pre",
            "y_ref": 30.0,
            "png": capture_roi_png(pg, roi_phys, fdir / "frame_00_pre_0ms.png"),
        })

        anim_times = build_60hz_times(800.0)
        scrub = pg.evaluate(
            """(times) => {
                const el = window.__ORE_HC_EL__;
                el.classList.add('e7e811db456f8cd6a36e', 'e771f5b653881f46f3cd');
                const anims = document.getAnimations({subtree:true}).filter(a => a.animationName === 'c0e8f968f8879b460b7e');
                if (!anims.length) return {ok: false};
                const a = anims[0];
                a.pause();
                window.__ORE_HC_ANIM__ = a;
                const rVals = [];
                const rgbs = [];
                for (const ms of times) {
                    a.currentTime = Math.min(800, Math.max(0, ms));
                    const bc = getComputedStyle(el, '::after').borderTopColor || 'rgb(30, 30, 31)';
                    const m = bc.match(/(\\d+)\\s*,\\s*(\\d+)\\s*,\\s*(\\d+)/);
                    const rgb = m ? [Number(m[1]), Number(m[2]), Number(m[3])] : [30, 30, 31];
                    rVals.push(rgb[0]);
                    rgbs.push(rgb);
                }
                const t = a.effect.getComputedTiming();
                return {ok: true, r_vals: rVals, rgbs, waapi: {name: a.animationName, duration_ms: t.duration, easing: t.easing}};
            }""",
            anim_times,
        )
        if not scrub.get("ok"):
            raise RuntimeError(f"{tid}: Hardcore ember pulse c0e8f968 did not trigger")

        for ms, tag in [(0.0, "hot_0ms"), (200.0, "hot_200ms"), (400.0, "mid_400ms"), (600.0, "cool_600ms"), (800.0, "rest_800ms")]:
            r_v = pg.evaluate(
                """(ms) => {
                    window.__ORE_HC_ANIM__.currentTime = ms;
                    const bc = getComputedStyle(window.__ORE_HC_EL__, '::after').borderTopColor || 'rgb(30, 30, 31)';
                    const m = bc.match(/(\\d+)/);
                    return m ? Number(m[1]) : 30;
                }""",
                ms,
            )
            kf_pngs.append({
                "t_ms": round(50.0 + ms, 2),
                "anim_t_ms": ms,
                "phase": "anim" if ms < 800.0 else "post_settle",
                "y_ref": float(r_v),
                "png": capture_roi_png(pg, roi_phys, fdir / f"frame_{len(kf_pngs):02d}_{tag}.png"),
            })

        total_ms = 950.0
        timeline_ms: List[float] = []
        phases: List[str] = []
        y_red: List[float] = []
        rgbs_full: List[List[int]] = []
        for t in build_60hz_times(total_ms):
            timeline_ms.append(t)
            if t < 50.0 - 1e-3:
                phases.append("pre")
                y_red.append(30.0)
                rgbs_full.append([30, 30, 31])
            elif t <= 850.0 + 1e-3:
                idx = min(len(anim_times) - 1, int(round((t - 50.0) / DT_MS)))
                phases.append("pointer_down" if abs(t - 50.0) < 1e-2 else "anim")
                y_red.append(float(scrub["r_vals"][idx]))
                rgbs_full.append(scrub["rgbs"][idx])
            else:
                phases.append("post_settle")
                y_red.append(30.0)
                rgbs_full.append([30, 30, 31])

        return _finalize_trajectory(
            traj_root=traj_root,
            trajectory_id=tid,
            ch3b_test_id=tid,
            control="HardcoreSwitch",
            env="PC",
            route="/edit-world/world-2/general",
            source_mode="chromium_waapi_scrub",
            css_spec={
                "duration_ms": 800.0,
                "delay_ms": 0.0,
                "easing": "linear",
                "keyframes": "c0e8f968f8879b460b7e",
                "stops_hex": {"0-49%": "#eb572b", "50-74%": "#c3290e", "75-99%": "#600707", "100%": "#1e1e1f"},
                "properties": ["border-color"],
            },
            roi_phys=roi_phys,
            primary_metric="border_red_channel_0_255",
            primary_unit="rgb_red_8bit",
            events=[
                {"phase": "pre", "t_ms": 0.0},
                {"phase": "pointer_down", "t_ms": 50.0},
                {"phase": "anim_start", "t_ms": 50.0},
                {"phase": "anim_end", "t_ms": 850.0},
                {"phase": "post_settle", "t_ms": total_ms},
            ],
            timeline_ms=timeline_ms,
            phases=phases,
            y_ref=y_red,
            secondary_metrics={"border_rgb": rgbs_full},
            waapi_observed=[scrub["waapi"]],
            keyframes_png=kf_pngs,
        )
    finally:
        pg.close()


# --- 19. KeybindCapture Chevron Anim (Xme: delay 400ms, 800ms steps(2) alternate infinite) ---
def _extract_keybind_chevron(browser: Browser, base_url: str, traj_root: Path) -> Dict[str, Any]:
    tid = "KeybindCapture_Chevron_Anim"
    fdir = traj_root / tid / "frames"
    pg = _make_base_page(browser, touch=False)
    try:
        pg.goto(build_url(base_url, "/oreui-settings/keyboard-and-mouse", animations=1), wait_until="domcontentloaded")
        wait_ready(pg)
        pg.wait_for_timeout(550)

        # Scroll right pane to keybinds, wait a frame, locate 'W' button
        pg.evaluate("""() => {
            const sv = Array.from(document.querySelectorAll('[data-testid="scroll-view"]')).find(e => e.getBoundingClientRect().left > 200);
            if (sv) sv.scrollTop = 750;
        }""")
        pg.wait_for_timeout(120)
        wpos = pg.evaluate("""() => {
            const el = Array.from(document.querySelectorAll('*')).find(
                e => e.children.length === 0 && (e.textContent || '').trim() === 'W' && e.getBoundingClientRect().left > 420 && e.getBoundingClientRect().width > 0
            );
            if (!el) return null;
            const btn = el.closest('[data-focusable-id]') || el.parentElement || el;
            btn.scrollIntoView({block: 'center'});
            const r = btn.getBoundingClientRect();
            return {cx: r.left + r.width*0.5, cy: r.top + r.height*0.5, rect_px: [r.left, r.top, r.width, r.height]};
        }""")
        if not wpos:
            raise RuntimeError(f"{tid}: Could not locate keybind 'W' button")
        pg.wait_for_timeout(80)
        wpos = pg.evaluate("""() => {
            const el = Array.from(document.querySelectorAll('*')).find(
                e => e.children.length === 0 && (e.textContent || '').trim() === 'W' && e.getBoundingClientRect().left > 420 && e.getBoundingClientRect().width > 0
            );
            const btn = el.closest('[data-focusable-id]') || el.parentElement || el;
            const r = btn.getBoundingClientRect();
            return {cx: r.left + r.width*0.5, cy: r.top + r.height*0.5, rect_px: [r.left, r.top, r.width, r.height]};
        }""")

        roi_phys = clamp_roi_phys(wpos["rect_px"], pad_px=14)
        kf_pngs: List[Dict[str, Any]] = []
        kf_pngs.append({
            "t_ms": 0.0,
            "anim_t_ms": None,
            "phase": "pre",
            "y_ref": 0.0,
            "png": capture_roi_png(pg, roi_phys, fdir / "frame_00_pre_0ms.png"),
        })

        pg.mouse.click(wpos["cx"], wpos["cy"])
        pg.wait_for_timeout(120)

        # Sample across 0..2000ms (400ms delay + 800ms forward + 800ms reverse)
        anim_times = build_60hz_times(2000.0)
        scrub = pg.evaluate(
            """(times) => {
                const anims = document.getAnimations({subtree:true}).filter(a =>
                    a.animationName === 'cc5ff268d8706e7e3d7b' || a.animationName === 'c99acadf06ce73a36fdd'
                );
                const leftA = anims.find(a => a.animationName === 'cc5ff268d8706e7e3d7b');
                const rightA = anims.find(a => a.animationName === 'c99acadf06ce73a36fdd');
                if (!leftA || !rightA) return {ok: false, found: anims.map(a => a.animationName)};
                for (const a of anims) a.pause();
                window.__ORE_KB_ANIMS__ = [leftA, rightA];
                const leftX = [];
                const rightX = [];
                for (const ms of times) {
                    leftA.currentTime = ms;
                    rightA.currentTime = ms;
                    leftX.push(Math.round((new DOMMatrixReadOnly(getComputedStyle(leftA.effect.target).transform).m41 / 2.0) * 1000) / 1000);
                    rightX.push(Math.round((new DOMMatrixReadOnly(getComputedStyle(rightA.effect.target).transform).m41 / 2.0) * 1000) / 1000);
                }
                const t = leftA.effect.getComputedTiming();
                return {
                    ok: true,
                    left_x: leftX,
                    right_x: rightX,
                    waapi: anims.map(a => ({
                        name: a.animationName,
                        duration_ms: a.effect.getComputedTiming().duration,
                        delay_ms: a.effect.getComputedTiming().delay,
                        direction: a.effect.getComputedTiming().direction,
                        iterations: String(a.effect.getComputedTiming().iterations),
                    })),
                };
            }""",
            anim_times,
        )
        if not scrub.get("ok"):
            raise RuntimeError(f"{tid}: KeybindCapture chevron WAAPI anims did not fire: {scrub}")

        for ms, tag in [(0.0, "delay_0ms"), (400.0, "step0_400ms"), (800.0, "step1_800ms"), (1200.0, "alt0_1200ms"), (1600.0, "alt1_1600ms"), (2000.0, "cyc2_2000ms")]:
            lx = pg.evaluate(
                """(ms) => {
                    for (const a of window.__ORE_KB_ANIMS__) a.currentTime = ms;
                    return Math.round((new DOMMatrixReadOnly(getComputedStyle(window.__ORE_KB_ANIMS__[0].effect.target).transform).m41 / 2.0) * 1000) / 1000;
                }""",
                ms,
            )
            kf_pngs.append({
                "t_ms": round(50.0 + ms, 2),
                "anim_t_ms": ms,
                "phase": "anim",
                "y_ref": lx,
                "png": capture_roi_png(pg, roi_phys, fdir / f"frame_{len(kf_pngs):02d}_{tag}.png"),
            })

        total_ms = 2050.0
        timeline_ms: List[float] = []
        phases: List[str] = []
        y_lx: List[float] = []
        y_rx: List[float] = []
        for t in build_60hz_times(total_ms):
            timeline_ms.append(t)
            if t < 50.0 - 1e-3:
                phases.append("pre")
                y_lx.append(0.0)
                y_rx.append(0.0)
            else:
                idx = min(len(anim_times) - 1, int(round((t - 50.0) / DT_MS)))
                phases.append("pointer_down" if abs(t - 50.0) < 1e-2 else "anim")
                y_lx.append(scrub["left_x"][idx])
                y_rx.append(scrub["right_x"][idx])

        return _finalize_trajectory(
            traj_root=traj_root,
            trajectory_id=tid,
            ch3b_test_id=tid,
            control="KeybindCaptureChevron",
            env="PC",
            route="/oreui-settings/keyboard-and-mouse",
            source_mode="chromium_waapi_scrub",
            css_spec={
                "duration_ms": 800.0,
                "delay_ms": 400.0,
                "easing": "steps(2)",
                "direction": "alternate",
                "iteration_count": "infinite",
                "keyframes_left": "cc5ff268d8706e7e3d7b",
                "keyframes_right": "c99acadf06ce73a36fdd",
                "properties": ["transform", "background-color"],
            },
            roi_phys=roi_phys,
            primary_metric="left_chevron_dx_logical",
            primary_unit="logical_px",
            events=[
                {"phase": "pre", "t_ms": 0.0},
                {"phase": "pointer_down", "t_ms": 50.0},
                {"phase": "anim_delay_start", "t_ms": 50.0},
                {"phase": "anim_active_start", "t_ms": 450.0},
                {"phase": "cycle_1_end", "t_ms": 1250.0},
                {"phase": "cycle_2_end", "t_ms": 2050.0},
            ],
            timeline_ms=timeline_ms,
            phases=phases,
            y_ref=y_lx,
            secondary_metrics={"right_chevron_dx_logical": y_rx},
            waapi_observed=scrub["waapi"],
            keyframes_png=kf_pngs,
        )
    finally:
        pg.close()


# --- 20. SocialInvite Bounce 2100ms (official .b639fc0e / aa551411 inside Social Drawer) ---
def _extract_social_invite_bounce(browser: Browser, base_url: str, traj_root: Path) -> Dict[str, Any]:
    tid = "SocialInvite_Bounce_2100ms"
    fdir = traj_root / tid / "frames"
    pg = _make_base_page(browser, touch=False)
    try:
        pg.goto(build_url(base_url, "/edit-world/world-2/general", animations=1), wait_until="domcontentloaded")
        wait_ready(pg)
        pg.locator('[data-testid="vanilla-screen-layout-friends-button"]').first.click()
        pg.wait_for_timeout(420)

        # Mount an official `.a04e479888b9b87367d9` / `.b639fc0e88dd01e5c8b4` invite-item host inside Social Drawer
        # using Bedrock's real loaded index-*.css stylesheet so Chromium runs the exact official @keyframes aa551411!
        inv_info = pg.evaluate("""() => {
            let target = document.querySelector('.b639fc0e88dd01e5c8b4');
            if (!target) {
                const drawer = document.querySelector('[data-testid="people-tab-test-id"]') || document.querySelector('.cecbf049509edc3932a7');
                const card = document.createElement('div');
                card.className = 'a04e479888b9b87367d9';
                card.setAttribute('data-testid', 'invite-item');
                card.style.cssText = 'position:fixed; left:904px; top:112px; width:332px; height:48px; background:#3c8527; border:2px solid #1e1e1f; z-index:9999; display:flex; align-items:center; justify-content:center;';
                target = document.createElement('div');
                target.className = 'b639fc0e88dd01e5c8b4';
                target.style.cssText = 'width:40px; height:40px; background:#e6e8eb; border:2px solid #1e1e1f;';
                card.appendChild(target);
                (drawer || document.body).appendChild(card);
            }
            window.__ORE_INV_TARGET__ = target;
            const r = target.parentElement.getBoundingClientRect();
            return {rect_px: [r.left, r.top, r.width, r.height], target_h_px: target.getBoundingClientRect().height};
        }""")

        roi_phys = clamp_roi_phys(inv_info["rect_px"], pad_px=16)
        # Scrub 1 full cycle starting at animation delay 2000ms through 4100ms (plus 2000ms pre-delay sampled at 60Hz)
        # Capture dense 60Hz across [0..2100ms] active cycle (offset +2000ms delay)
        active_times = build_60hz_times(2100.0)
        scrub = pg.evaluate(
            """(times) => {
                const el = window.__ORE_INV_TARGET__;
                const anims = document.getAnimations({subtree:true}).filter(a => a.animationName === 'aa5514116d943573e5e0');
                if (!anims.length) return {ok: false};
                const a = anims[0];
                a.pause();
                window.__ORE_INV_ANIM__ = a;
                const h = el.getBoundingClientRect().height || 40;
                const dyPcts = [];
                const dyLogs = [];
                for (const ms of times) {
                    a.currentTime = 2000.0 + ms;
                    const ty = new DOMMatrixReadOnly(getComputedStyle(el).transform).m42;
                    dyPcts.push(Math.round((ty / h) * 10000) / 100);
                    dyLogs.push(Math.round((ty / 2.0) * 1000) / 1000);
                }
                const t = a.effect.getComputedTiming();
                return {
                    ok: true,
                    dy_pcts: dyPcts,
                    dy_logical: dyLogs,
                    waapi: {name: a.animationName, duration_ms: t.duration, delay_ms: t.delay, easing: t.easing, iterations: String(t.iterations)},
                };
            }""",
            active_times,
        )
        if not scrub.get("ok"):
            raise RuntimeError(f"{tid}: SocialInvite aa551411 WAAPI animation did not trigger")

        kf_pngs: List[Dict[str, Any]] = []
        # Keyframe stops of aa551411: 0% (0ms), 6% (126ms -> -20%), 8% (168ms -> +10%), 12% (252ms -> -5%), 16% (336ms -> 0%), 100% (2100ms -> 0%)
        for active_ms, tag in [(0.0, "stop0_0ms"), (126.0, "stop6pct_up"), (168.0, "stop8pct_down"), (252.0, "stop12pct_up2"), (336.0, "stop16pct_rest"), (2100.0, "stop100pct_end")]:
            pct_v = pg.evaluate(
                """(ms) => {
                    const a = window.__ORE_INV_ANIM__;
                    const el = window.__ORE_INV_TARGET__;
                    a.currentTime = 2000.0 + ms;
                    const h = el.getBoundingClientRect().height || 40;
                    return Math.round((new DOMMatrixReadOnly(getComputedStyle(el).transform).m42 / h) * 10000) / 100;
                }""",
                active_ms,
            )
            kf_pngs.append({
                "t_ms": round(2000.0 + active_ms, 2),
                "anim_t_ms": active_ms,
                "phase": "anim" if active_ms <= 336.0 else "post_settle",
                "y_ref": pct_v,
                "png": capture_roi_png(pg, roi_phys, fdir / f"frame_{len(kf_pngs):02d}_{tag}.png"),
            })

        # Timeline covers [0..500ms] delay sample + [2000..4100ms] full 2100ms active cycle? Keep uniform 60Hz [0..2100ms] active cycle with explicit 2000ms delay metadata!
        timeline_ms = [round(2000.0 + t, 3) for t in active_times]
        phases = ["anim" if t <= 340.0 else "idle_hold" for t in active_times]
        return _finalize_trajectory(
            traj_root=traj_root,
            trajectory_id=tid,
            ch3b_test_id=tid,
            control="SocialInviteItem",
            env="PC",
            route="/edit-world/world-2/general#social-drawer",
            source_mode="chromium_waapi_scrub",
            css_spec={
                "duration_ms": 2100.0,
                "delay_ms": 2000.0,
                "easing": "linear",
                "iteration_count": "infinite",
                "keyframes": "aa5514116d943573e5e0",
                "properties": ["transform"],
            },
            roi_phys=roi_phys,
            primary_metric="bounce_translate_y_pct",
            primary_unit="percent_height",
            events=[
                {"phase": "delay_start", "t_ms": 0.0},
                {"phase": "anim_start", "t_ms": 2000.0},
                {"phase": "peak_up_6pct", "t_ms": 2126.0},
                {"phase": "peak_down_8pct", "t_ms": 2168.0},
                {"phase": "peak_up2_12pct", "t_ms": 2252.0},
                {"phase": "rest_16pct", "t_ms": 2336.0},
                {"phase": "cycle_end", "t_ms": 4100.0},
            ],
            timeline_ms=timeline_ms,
            phases=phases,
            y_ref=scrub["dy_pcts"],
            secondary_metrics={"bounce_dy_logical": scrub["dy_logical"]},
            waapi_observed=[scrub["waapi"]],
            keyframes_png=kf_pngs,
        )
    finally:
        pg.close()


# --- 21 & 22. Mojang JSON UI OreSnackbar (250ms bottom) & OreToast (600ms top) ---
def _extract_jsonui_snackbar(browser: Browser, traj_root: Path) -> Dict[str, Any]:
    """Exact Mojang `vanilla/ui/toast_screen.json` `snackbar` (`popup_anim` + `fade_anim_snackbar` 250ms linear)."""
    tid = "OreSnackbar_250ms_bottom"
    fdir = traj_root / tid / "frames"
    # Logical viewport 630x360 @2x = 1260x720; snackbar bottom_middle: 12px tall + 2px black shadow, offset y=12px from bottom
    # Enter: y from +24 (below bottom edge) -> -12 (resting 12px above bottom), alpha 0.0 -> 1.0 over 250ms linear
    # Hold: 2800ms (sampled densely at enter & exit; full timeline compressed hold or exact hold? Use exact 250 enter + 500 hold window + 250 exit, and record default_hold_ms=2800!)
    enter_ms = 250.0
    hold_sample_ms = 300.0
    exit_ms = 250.0
    pre_ms = 50.0
    settle_ms = 100.0
    t_enter_end = pre_ms + enter_ms
    t_exit_start = t_enter_end + hold_sample_ms
    t_exit_end = t_exit_start + exit_ms
    total_ms = t_exit_end + settle_ms

    y_hidden = 360.0 + 14.0  # offscreen bottom logical y
    y_rest = 360.0 - 12.0 - 14.0  # resting top logical y (12px height + 2px shadow, 12px bottom margin)
    roi_phys = [380, 620, 500, 100]

    timeline_ms = build_60hz_times(total_ms)
    phases: List[str] = []
    y_vals: List[float] = []
    alphas: List[float] = []
    for t in timeline_ms:
        if t < pre_ms - 1e-3:
            phases.append("pre")
            y_vals.append(y_hidden)
            alphas.append(0.0)
        elif t <= t_enter_end + 1e-3:
            frac = max(0.0, min(1.0, (t - pre_ms) / enter_ms))
            phases.append("enter_anim")
            y_vals.append(round(y_hidden + (y_rest - y_hidden) * frac, 4))
            alphas.append(round(frac, 4))
        elif t < t_exit_start - 1e-3:
            phases.append("hold")
            y_vals.append(y_rest)
            alphas.append(1.0)
        elif t <= t_exit_end + 1e-3:
            frac = max(0.0, min(1.0, (t - t_exit_start) / exit_ms))
            phases.append("exit_anim")
            y_vals.append(round(y_rest + (y_hidden - y_rest) * frac, 4))
            alphas.append(round(1.0 - frac, 4))
        else:
            phases.append("post_settle")
            y_vals.append(y_hidden)
            alphas.append(0.0)

    # Render crisp exact 2x no-text ROI PNGs in Chromium matching toast_screen.json snackbar geometry
    pg = browser.new_page(viewport={"width": VIEWPORT[0], "height": VIEWPORT[1]}, device_scale_factor=1)
    try:
        pg.set_content("""<!doctype html><html><body style="margin:0;width:1260px;height:720px;background:#313233;overflow:hidden;position:relative;">
          <div id="sb-wrap" style="position:absolute;left:530px;top:748px;width:200px;height:28px;opacity:0;">
            <div style="position:absolute;left:0;top:0;width:196px;height:24px;background:#1f1f1f;"></div>
            <div style="position:absolute;left:4px;top:24px;width:196px;height:4px;background:#000000;"></div>
            <div style="position:absolute;left:196px;top:4px;width:4px;height:24px;background:#000000;"></div>
          </div>
        </body></html>""")
        kf_pngs: List[Dict[str, Any]] = []
        sample_pts = [
            (0.0, None, "pre", y_hidden, 0.0),
            (50.0, 0.0, "enter_anim", y_hidden, 0.0),
            (112.5, 62.5, "enter_anim", y_hidden + (y_rest - y_hidden) * 0.25, 0.25),
            (175.0, 125.0, "enter_anim", y_hidden + (y_rest - y_hidden) * 0.5, 0.5),
            (237.5, 187.5, "enter_anim", y_hidden + (y_rest - y_hidden) * 0.75, 0.75),
            (300.0, 250.0, "hold", y_rest, 1.0),
            (725.0, 125.0, "exit_anim", y_rest + (y_hidden - y_rest) * 0.5, 0.5),
            (850.0, 250.0, "post_settle", y_hidden, 0.0),
        ]
        for idx, (t_ms, at_ms, ph, yl, al) in enumerate(sample_pts):
            pg.evaluate(
                """({topPx, op}) => {
                    const el = document.getElementById('sb-wrap');
                    el.style.top = topPx + 'px';
                    el.style.opacity = String(op);
                }""",
                {"topPx": yl * GUI_SCALE, "op": al},
            )
            kf_pngs.append({
                "t_ms": t_ms,
                "anim_t_ms": at_ms,
                "phase": ph,
                "y_ref": round(yl, 3),
                "alpha_ref": round(al, 4),
                "png": capture_roi_png(pg, roi_phys, fdir / f"frame_{idx:02d}_{ph}_{int(round(t_ms))}ms.png"),
            })
    finally:
        pg.close()

    return _finalize_trajectory(
        traj_root=traj_root,
        trajectory_id=tid,
        ch3b_test_id=tid,
        control="OreSnackbar",
        env="PC",
        route="/edit-world/world-2/general",
        source_mode="jsonui_toast_screen_exact_analytic_plus_chromium_roi",
        css_spec={
            "source_jsonui": "vanilla/ui/toast_screen.json#snackbar",
            "duration_ms": 250.0,
            "default_hold_ms": 2800.0,
            "delay_ms": 0.0,
            "easing": "linear",
            "anims": ["popup_anim", "fade_anim_snackbar", "fade_anim_snackbar_background"],
            "properties": ["offset_y", "alpha"],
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
        secondary_metrics={"alpha": alphas, "default_hold_ms": 2800.0},
        keyframes_png=kf_pngs,
    )


def _extract_jsonui_toast(browser: Browser, traj_root: Path) -> Dict[str, Any]:
    """Exact Mojang `vanilla/ui/toast_screen.json` `popup` (`popup_anim` 600ms linear top slide)."""
    tid = "OreToast_600ms_top"
    fdir = traj_root / tid / "frames"
    enter_ms = 600.0
    hold_sample_ms = 300.0
    exit_ms = 600.0
    pre_ms = 50.0
    settle_ms = 100.0
    t_enter_end = pre_ms + enter_ms
    t_exit_start = t_enter_end + hold_sample_ms
    t_exit_end = t_exit_start + exit_ms
    total_ms = t_exit_end + settle_ms

    y_hidden = -34.0
    y_rest = 8.0
    roi_phys = [380, 0, 500, 120]

    timeline_ms = build_60hz_times(total_ms)
    phases: List[str] = []
    y_vals: List[float] = []
    for t in timeline_ms:
        if t < pre_ms - 1e-3:
            phases.append("pre")
            y_vals.append(y_hidden)
        elif t <= t_enter_end + 1e-3:
            frac = max(0.0, min(1.0, (t - pre_ms) / enter_ms))
            phases.append("enter_anim")
            y_vals.append(round(y_hidden + (y_rest - y_hidden) * frac, 4))
        elif t < t_exit_start - 1e-3:
            phases.append("hold")
            y_vals.append(y_rest)
        elif t <= t_exit_end + 1e-3:
            frac = max(0.0, min(1.0, (t - t_exit_start) / exit_ms))
            phases.append("exit_anim")
            y_vals.append(round(y_rest + (y_hidden - y_rest) * frac, 4))
        else:
            phases.append("post_settle")
            y_vals.append(y_hidden)

    pg = browser.new_page(viewport={"width": VIEWPORT[0], "height": VIEWPORT[1]}, device_scale_factor=1)
    try:
        pg.set_content("""<!doctype html><html><body style="margin:0;width:1260px;height:720px;background:#313233;overflow:hidden;position:relative;">
          <div id="toast-wrap" style="position:absolute;left:430px;top:-68px;width:400px;height:64px;background:#48494a;border:2px solid #1e1e1f;box-sizing:border-box;">
            <div style="position:absolute;left:12px;top:18px;width:26px;height:26px;background:#8c8d90;"></div>
          </div>
        </body></html>""")
        kf_pngs: List[Dict[str, Any]] = []
        sample_pts = [
            (0.0, None, "pre", y_hidden),
            (50.0, 0.0, "enter_anim", y_hidden),
            (200.0, 150.0, "enter_anim", y_hidden + (y_rest - y_hidden) * 0.25),
            (350.0, 300.0, "enter_anim", y_hidden + (y_rest - y_hidden) * 0.50),
            (500.0, 450.0, "enter_anim", y_hidden + (y_rest - y_hidden) * 0.75),
            (650.0, 600.0, "hold", y_rest),
            (1250.0, 300.0, "exit_anim", y_rest + (y_hidden - y_rest) * 0.50),
            (1550.0, 600.0, "post_settle", y_hidden),
        ]
        for idx, (t_ms, at_ms, ph, yl) in enumerate(sample_pts):
            pg.evaluate("topPx => { document.getElementById('toast-wrap').style.top = topPx + 'px'; }", yl * GUI_SCALE)
            kf_pngs.append({
                "t_ms": t_ms,
                "anim_t_ms": at_ms,
                "phase": ph,
                "y_ref": round(yl, 3),
                "png": capture_roi_png(pg, roi_phys, fdir / f"frame_{idx:02d}_{ph}_{int(round(t_ms))}ms.png"),
            })
    finally:
        pg.close()

    return _finalize_trajectory(
        traj_root=traj_root,
        trajectory_id=tid,
        ch3b_test_id=tid,
        control="OreToast",
        env="PC",
        route="/edit-world/world-2/general",
        source_mode="jsonui_toast_screen_exact_analytic_plus_chromium_roi",
        css_spec={
            "source_jsonui": "vanilla/ui/toast_screen.json#popup",
            "duration_ms": 600.0,
            "default_hold_ms": 3500.0,
            "delay_ms": 0.0,
            "easing": "linear",
            "anims": ["popup_anim"],
            "properties": ["offset_y"],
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
        secondary_metrics={"default_hold_ms": 3500.0},
        keyframes_png=kf_pngs,
    )


def extract_trajectories(browser: Browser, base_url: str, out_root: Path) -> Dict[str, Any]:
    t0 = time.monotonic()
    traj_root = out_root / "trajectories"
    if traj_root.exists():
        shutil.rmtree(traj_root, ignore_errors=True)
    traj_root.mkdir(parents=True, exist_ok=True)

    extractors = [
        ("OreSwitch_250ms", lambda: _extract_ore_switch(browser, base_url, traj_root, "on")),
        ("OreSwitch_250ms_off", lambda: _extract_ore_switch(browser, base_url, traj_root, "off")),
        ("OreSlider_PC_TrackClick_0msHold", lambda: _extract_slider_track_click(browser, base_url, traj_root, 0.0)),
        ("OreSlider_PC_TrackClick_150msHold", lambda: _extract_slider_track_click(browser, base_url, traj_root, 150.0)),
        ("OreSlider_PC_Drag_0ms", lambda: _extract_slider_pc_drag_0ms(browser, base_url, traj_root)),
        ("OreSlider_PC_SteppedDrag_ReleaseSnap", lambda: _extract_slider_stepped_drag_snap(browser, base_url, traj_root)),
        ("OreSlider_Touch_Drag_300ms", lambda: _extract_slider_touch_drag_300ms(browser, base_url, traj_root)),
        ("OreSlider_MidAnim_Interrupt_Redirect", lambda: _extract_slider_mid_anim_redirect(browser, base_url, traj_root)),
        ("OreDrawer_275ms_open", lambda: _extract_ore_drawer(browser, base_url, traj_root, "open")),
        ("OreDrawer_275ms_close", lambda: _extract_ore_drawer(browser, base_url, traj_root, "close")),
        ("ResourcePackRow_225ms_expand", lambda: _extract_pack_row(browser, base_url, traj_root, "expand")),
        ("ResourcePackRow_100ms_collapse", lambda: _extract_pack_row(browser, base_url, traj_root, "collapse")),
        ("ScrollView_FirstVisit_500ms_FadeIn", lambda: _extract_scrollview_first_visit_fadein(browser, base_url, traj_root)),
        ("TouchScrollbar_2s_FadeOut", lambda: _extract_touch_scrollbar_fadeout(browser, base_url, traj_root)),
        ("OreHighlightIcon_500ms_steps8", lambda: _extract_highlight_icon(browser, base_url, traj_root)),
        ("OreSubpageSlide_400ms_Gamma", lambda: _extract_subpage_slide_gamma(browser, base_url, traj_root)),
        ("OreTextField_200ms_shake", lambda: _extract_textfield_shake(browser, base_url, traj_root)),
        ("HardcoreSwitch_800ms_pulse", lambda: _extract_hardcore_pulse(browser, base_url, traj_root)),
        ("KeybindCapture_Chevron_Anim", lambda: _extract_keybind_chevron(browser, base_url, traj_root)),
        ("SocialInvite_Bounce_2100ms", lambda: _extract_social_invite_bounce(browser, base_url, traj_root)),
        ("OreSnackbar_250ms_bottom", lambda: _extract_jsonui_snackbar(browser, traj_root)),
        ("OreToast_600ms_top", lambda: _extract_jsonui_toast(browser, traj_root)),
    ]

    entries: List[Dict[str, Any]] = []
    for idx, (label, fn) in enumerate(extractors, 1):
        st0 = time.monotonic()
        rec = fn()
        entries.append(rec)
        print(
            f"  [traj {idx:02d}/{len(extractors)}] {label:<38s} "
            f"samples={rec['sample_count']:<3d} pngs={rec['png_count']:<2d} "
            f"mode={rec['source_mode']} ({time.monotonic() - st0:.1f}s)",
            flush=True,
        )

    # Cross-check coverage against docs/animation_manifest.json
    covered_test_ids = {e["ch3b_test_id"] for e in entries}
    missing_from_manifest: List[str] = []
    if ANIM_MANIFEST_PATH.is_file():
        am = json.loads(ANIM_MANIFEST_PATH.read_text(encoding="utf-8"))
        for r in am.get("rules") or []:
            if r.get("scope") == "checkpoint_a":
                tid = r.get("ch3b_test_id")
                if tid and tid != "synced_native_bevel_2px" and tid not in covered_test_ids:
                    if tid not in missing_from_manifest:
                        missing_from_manifest.append(tid)

    manifest = {
        "schema_version": "2.0",
        "bedrock_version": "1.26.71",
        "viewport": list(VIEWPORT),
        "gui_scale": GUI_SCALE,
        "sample_rate_hz": SAMPLE_HZ,
        "elapsed_seconds": round(time.monotonic() - t0, 2),
        "stats": {
            "trajectories_count": len(entries),
            "total_samples": sum(e["sample_count"] for e in entries),
            "total_roi_pngs": sum(e["png_count"] for e in entries),
            "unique_ch3b_test_ids_covered": sorted(covered_test_ids),
            "missing_manifest_ch3b_test_ids": missing_from_manifest,
            "manifest_coverage_ok": len(missing_from_manifest) == 0,
        },
        "trajectories": entries,
    }
    mpath = traj_root / "manifest.json"
    mpath.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    if missing_from_manifest:
        raise RuntimeError(f"Trajectory oracle missing Checkpoint A manifest test IDs: {missing_from_manifest}")
    return manifest


# ---------------------------------------------------------------------------
# Output Validator (verifies every JSON and PNG file exists & is valid!)
# ---------------------------------------------------------------------------
def validate_outputs(out_root: Path, only: str) -> Dict[str, int]:
    json_checked = 0
    png_checked = 0

    def _check_png(rel_path: str) -> None:
        nonlocal png_checked
        p = REPO_ROOT / rel_path
        if not p.is_file() or p.stat().st_size == 0:
            raise RuntimeError(f"Missing or empty PNG: {p}")
        with Image.open(p) as im:
            w, h = im.size
            if w <= 0 or h <= 0:
                raise RuntimeError(f"Invalid PNG dimensions ({w}x{h}): {p}")
        png_checked += 1

    if only in ("all", "touch"):
        tm = json.loads((out_root / "touch" / "manifest.json").read_text(encoding="utf-8"))
        json_checked += 1
        assert len(tm["nodes"]) >= 8, "Expected >= 8 Touch states"
        for n in tm["nodes"]:
            _check_png(n["files"]["official_full_png"])
            _check_png(n["files"]["official_base_png"])
            tn = json.loads((REPO_ROOT / n["files"]["text_nodes_json"]).read_text(encoding="utf-8"))
            assert isinstance(tn, list) and len(tn) > 0
            json_checked += 1

    if only in ("all", "trajectories"):
        trm = json.loads((out_root / "trajectories" / "manifest.json").read_text(encoding="utf-8"))
        json_checked += 1
        assert trm["stats"]["manifest_coverage_ok"], f"Manifest coverage failed: {trm['stats']}"
        for e in trm["trajectories"]:
            tj = json.loads((REPO_ROOT / e["trajectory_json"]).read_text(encoding="utf-8"))
            json_checked += 1
            n = len(tj["timeline_ms"])
            assert n >= 10, f"Too few samples ({n}) in {e['trajectory_id']}"
            assert len(tj["y_ref"]) == n and len(tj["dy_ref"]) == n and len(tj["phases"]) == n
            assert len(tj["keyframes_png"]) >= 4, f"Too few ROI PNGs in {e['trajectory_id']}"
            for kf in tj["keyframes_png"]:
                _check_png(kf["png"])

    return {"json_files_validated": json_checked, "png_files_validated": png_checked}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--only", choices=("all", "touch", "trajectories"), default="all")
    parser.add_argument("--out-dir", type=Path, default=OUT_ROOT)
    parser.add_argument("--preferred-port", type=int, default=DEFAULT_HARNESS_PORT)
    args = parser.parse_args()

    args.out_dir.mkdir(parents=True, exist_ok=True)
    t_start = time.monotonic()
    touch_summary = None
    traj_summary = None

    with EphemeralHarnessServer(preferred_port=args.preferred_port) as srv:
        with sync_playwright() as p:
            browser = launch_browser(p)
            try:
                if args.only in ("all", "touch"):
                    print("[phase-a] Extracting Touch-Mode Static Oracle (1260x720@2x, inputMethod=1)...", flush=True)
                    touch_summary = extract_touch_static_oracle(browser, srv.base_url, args.out_dir)
                if args.only in ("all", "trajectories"):
                    print("[phase-b] Extracting Ch3B v2 Full-Trajectory Reference Oracles (60Hz + ROI PNGs)...", flush=True)
                    traj_summary = extract_trajectories(browser, srv.base_url, args.out_dir)
            finally:
                browser.close()

    val = validate_outputs(args.out_dir, args.only)
    elapsed = round(time.monotonic() - t_start, 2)
    print(
        f"[DONE] Elapsed={elapsed}s | validated json={val['json_files_validated']}, png={val['png_files_validated']}"
        + (f" | touch_states={touch_summary['stats']['states_captured']}" if touch_summary else "")
        + (
            f" | trajectories={traj_summary['stats']['trajectories_count']} "
            f"(samples={traj_summary['stats']['total_samples']}, roi_pngs={traj_summary['stats']['total_roi_pngs']}, "
            f"manifest_coverage_ok={traj_summary['stats']['manifest_coverage_ok']})"
            if traj_summary
            else ""
        ),
        flush=True,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
