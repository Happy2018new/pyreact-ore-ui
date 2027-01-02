#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Official Bedrock 1.26.71 Checkpoint A Directed State-Graph Oracle & Typography Spec Extractor.

Starts the local offline Ore UI harness server (`offline/server/server.py` on 127.0.0.1:4173)
inside a guaranteed `try ... finally` block, crawls the Checkpoint A directed state graph
(EditWorld, Social Drawer, Settings Main Menu & In-Game, plus responsive Simulation Distance
variants) with cycle-safe `state_sig` deduplication, and writes:

  .runtime/closed_loop_oracle/
    graph_manifest.json          Directed state graph (nodes, edges, deduplication stats)
    typography_specs.json        Aggregated unique typography specs cross-checked vs oreui/tokens/typography.py
    social_drawer_truth.json     Exact DOM/CSS geometry, icon assets, L-bar & Tab 2 truth for Social Drawer
    states/<state_id>/
      official_full.png          Canonical headless Edge capture (animations=0, device_scale_factor=1)
      official_base.png          Identical capture with exact verify_checkpoint_a.py HIDE_WEB_GLYPHS rule
      text_nodes.json            Every visible text leaf (incl. input/textarea) with logical rect & styles
      controls_causal.json       Key interactive controls + causal click probe (with animations=1 WAAPI capture)
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import socket
import subprocess
import sys
import time
import urllib.request
from collections import defaultdict
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Tuple
from urllib.parse import urlencode

from playwright.sync_api import Browser, Page, sync_playwright

REPO_ROOT = Path(__file__).resolve().parents[1]
SERVER_PY = REPO_ROOT / "offline" / "server" / "server.py"
OUT_ROOT = REPO_ROOT / ".runtime" / "closed_loop_oracle"
STATES_DIR = OUT_ROOT / "states"
HARNESS_HOST = "127.0.0.1"
HARNESS_PORT = 4173
HARNESS_BASE = f"http://{HARNESS_HOST}:{HARNESS_PORT}"

# Exact glyph-hiding init script from tools/verify_checkpoint_a.py (100% parity)
HIDE_WEB_GLYPHS = """new MutationObserver((changes, observer) => {
    if (!document.head) return;
    const style = document.createElement('style');
    style.id = 'ore-audit-no-glyphs';
    style.textContent = '* {-webkit-text-fill-color: transparent !important; text-shadow: none !important}';
    document.head.append(style);
    observer.disconnect();
}).observe(document, {childList:true, subtree:true})"""

# Keep mock_data.js's relative NOW_SEC anchored to the deterministic fixture baseline (2027-01-01)
# across calendar date rollovers while preserving monotonic sub-second time progression.
FROZEN_MOCK_DATE_INIT_SCRIPT = r"""(() => {
    const BASE_MS = 1798778540000;
    const OrigDate = window.Date;
    function MockDate(...args) {
        if (!(this instanceof MockDate)) {
            return new OrigDate(BASE_MS + Math.floor(performance.now())).toString();
        }
        if (args.length === 0) {
            return new OrigDate(BASE_MS + Math.floor(performance.now()));
        }
        return new OrigDate(...args);
    }
    MockDate.prototype = OrigDate.prototype;
    Object.setPrototypeOf(MockDate, OrigDate);
    MockDate.now = () => BASE_MS + Math.floor(performance.now());
    MockDate.parse = OrigDate.parse.bind(OrigDate);
    MockDate.UTC = OrigDate.UTC.bind(OrigDate);
    window.Date = MockDate;
})();"""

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
# Guaranteed-Cleanup Ephemeral Local Harness Server
# ---------------------------------------------------------------------------
def is_port_listening(host: str = HARNESS_HOST, port: int = HARNESS_PORT) -> bool:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.settimeout(0.4)
        return s.connect_ex((host, port)) == 0


def pick_ephemeral_port(host: str = HARNESS_HOST) -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind((host, 0))
        return int(s.getsockname()[1])


class EphemeralHarnessServer:
    """Starts `offline/server/server.py` on an ephemeral port and guarantees termination on exit."""

    def __init__(self, host: str = HARNESS_HOST, port: int = 0) -> None:
        self.host = host
        self.port = port
        self.base_url: str = ""
        self.proc: Optional[subprocess.Popen[str]] = None
        self._prev_harness_base: str = HARNESS_BASE

    def __enter__(self) -> "EphemeralHarnessServer":
        global HARNESS_BASE
        if self.port <= 0:
            self.port = pick_ephemeral_port(self.host)
        elif is_port_listening(self.host, self.port):
            raise RuntimeError(
                f"Port {self.port} is already listening before start; aborting to avoid hijacking an existing server."
            )
        self.base_url = f"http://{self.host}:{self.port}"
        self._prev_harness_base = HARNESS_BASE
        HARNESS_BASE = self.base_url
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
        probe_url = f"{self.base_url}/api/health"
        while time.monotonic() < deadline:
            if self.proc.poll() is not None:
                err = self.proc.stderr.read() if self.proc.stderr else ""
                raise RuntimeError(f"Offline harness server exited early ({self.proc.returncode}): {err}")
            try:
                with urllib.request.urlopen(probe_url, timeout=1.5) as resp:
                    if resp.status == 200:
                        print(f"[server] Started ephemeral offline harness at {self.base_url} (pid={self.proc.pid})", flush=True)
                        return self
            except Exception:
                time.sleep(0.12)
        self._stop()
        raise RuntimeError(f"Timed out waiting for offline harness server on {self.base_url}")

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
            for stream in (self.proc.stdout, self.proc.stderr):
                if stream:
                    try:
                        stream.close()
                    except Exception:
                        pass
            self.proc = None

    def __exit__(self, exc_type, exc, tb) -> None:
        global HARNESS_BASE
        self._stop()
        deadline = time.monotonic() + 5.0
        while time.monotonic() < deadline and is_port_listening(self.host, self.port):
            time.sleep(0.1)
        HARNESS_BASE = self._prev_harness_base
        if is_port_listening(self.host, self.port):
            raise RuntimeError(f"Ephemeral harness port {self.port} still listening after stop!")
        print(f"[server] Confirmed ephemeral harness port {self.port} closed.", flush=True)


OfflineHarnessServer = EphemeralHarnessServer


# ---------------------------------------------------------------------------
# JS Probes (Text Leaves, State Signature, Interactive Controls, WAAPI, Social Drawer)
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

        // Check whether top center point is occluded by a higher modal/drawer layer.
        // Ignore transparent empty <input>/<textarea> sitting over its sibling placeholder div.
        const cx = Math.min(clip[2] - 1, Math.max(clip[0] + 1, u.x + u.w * 0.5));
        const cy = Math.min(clip[3] - 1, Math.max(clip[1] + 1, u.y + u.h * 0.5));
        const stack = document.elementsFromPoint(cx, cy);
        let occluded = false;
        for (const cand of stack) {
            if (cand === el || el.contains(cand) || cand.contains(el)) break;
            const cCss = getComputedStyle(cand);
            if (cCss.visibility === 'hidden' || parseFloat(cCss.opacity) === 0) continue;
            const hasBg = cCss.backgroundColor && cCss.backgroundColor !== 'rgba(0, 0, 0, 0)' && cCss.backgroundColor !== 'transparent';
            const hasBgImg = cCss.backgroundImage && cCss.backgroundImage !== 'none';
            const isVisualTag = (cand.tagName === 'IMG' || cand.tagName === 'CANVAS' || cand.tagName === 'SVG');
            const isFilledInput = ((cand.tagName === 'INPUT' || cand.tagName === 'TEXTAREA') && Boolean(cand.value));
            const hasOwnText = Array.from(cand.childNodes).some(n => n.nodeType === 3 && n.data.trim().length > 0);
            if (hasBg || hasBgImg || isVisualTag || isFilledInput || hasOwnText) {
                occluded = true;
                break;
            }
        }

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

    // Input & textarea shadow values (matching verify_typography.py DOM_TEXT)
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


READ_ROUTER_AND_SCROLLS_JS = r"""async () => {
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
    const scrolls = Array.from(document.querySelectorAll('[data-testid="scroll-view"]')).map(el => {
        const r = el.getBoundingClientRect();
        return {
            x: Math.round(r.x), y: Math.round(r.y), w: Math.round(r.width), h: Math.round(r.height),
            scrollTop: Math.round(el.scrollTop), scrollHeight: Math.round(el.scrollHeight),
        };
    }).filter(s => s.w > 0 && s.h > 0 && s.x < window.innerWidth && s.x + s.w > 0);
    const visualStates = Array.from(document.querySelectorAll('[data-testid], [data-focusable-id], img')).map(el => {
        const r = el.getBoundingClientRect();
        if (r.width <= 0 || r.height <= 0 || r.right <= 0 || r.left >= window.innerWidth || r.bottom <= 0 || r.top >= window.innerHeight) return null;
        if (el.tagName === 'IMG') {
            return `img:${el.getAttribute('src') || ''}:${Math.round(r.x/4)},${Math.round(r.y/4)}`;
        }
        const cls = String(el.className || '');
        const flags = [];
        if (cls.includes('pressed')) flags.push('P');
        if (cls.includes('selected')) flags.push('S');
        if (cls.includes('disable')) flags.push('D');
        if (el.getAttribute('aria-checked')) flags.push('C=' + el.getAttribute('aria-checked'));
        if (el.getAttribute('aria-expanded')) flags.push('E=' + el.getAttribute('aria-expanded'));
        if (document.activeElement === el) flags.push('F');
        if (!flags.length) return null;
        return `c:${el.getAttribute('data-testid') || el.getAttribute('data-focusable-id') || ''}:${flags.join(',')}:${Math.round(r.x/4)},${Math.round(r.y/4)}`;
    }).filter(Boolean);
    return {
        actualRoute,
        domCount: document.querySelectorAll('*').length,
        viewport: [window.innerWidth, window.innerHeight],
        scrolls,
        visualStates,
        config: window.__OREUI_MOCK_ENGINE__?.state?.config || {},
    };
}"""


DISCOVER_CONTROLS_JS = r"""(guiScale) => {
    const S = Number(guiScale) || 2;
    const vw = window.innerWidth, vh = window.innerHeight;
    const round3 = v => Math.round(v * 1000) / 1000;
    const round2 = v => Math.round(v * 100) / 100;

    function isHidden(el) {
        for (let p = el; p; p = p.parentElement) {
            const cs = getComputedStyle(p);
            if (cs.display === 'none' || cs.visibility !== 'visible' || parseFloat(cs.opacity || '1') < 0.05) {
                return true;
            }
            if ((cs.overflowY === 'hidden' || cs.overflow === 'hidden') && p.getBoundingClientRect().height < 2) {
                return true;
            }
        }
        return false;
    }

    function classify(el, tid, txt, r) {
        const t = tid.toLowerCase();
        if (t.includes('friends-button') || t.includes('drawer')) return 'drawer_trigger';
        if (t.includes('tab-') || t.startsWith('tab')) return 'tab';
        if (t.includes('switch') || t.includes('hardcore-mode-toggle')) return 'switch';
        if (t === 'toggle') return 'segmented_toggle';
        if (t.includes('back-button')) return 'back_button';
        if (t.includes('options-button')) return 'menu_trigger';
        if (t.includes('edit-thumbnail')) return 'modal_trigger';
        if (t.includes('slider') || el.getAttribute('role') === 'slider') return 'slider';
        if (t.includes('button') || t.includes('export-world') || t === 'edit-world' || t === 'play-on-realm') return 'button';
        if (txt === '删除世界' || txt === '重置为默认' || txt === '校准') return 'modal_or_subpage_trigger';
        if (txt === '技术详细信息' || txt === '更多详情') return 'link';
        if (txt.startsWith('已拥有') || txt.startsWith('Marketplace Pass')) return 'accordion';
        if (r.left < 405 && r.top >= 48 && r.height >= 36 && r.height <= 64) return 'sidebar_tab';
        if (/^(W|A|S|D|E|Q|T|F5|Space|Shift|Control|Button \d+)$/.test(txt)) return 'keybind';
        if (txt.includes('个区块') && r.width > 200) return 'dropdown';
        return 'interactive';
    }

    const candidates = Array.from(document.querySelectorAll(
        '[data-focusable-id], [data-testid], [tabindex="0"], [role="button"], [role="tab"], [role="switch"], [role="slider"], button, input'
    ));

    const results = [];
    const seenKey = new Set();

    for (const el of candidates) {
        const tid = el.getAttribute('data-testid') || '';
        if (tid === 'scroll-view' || tid === 'mouse-scrollbar' || tid === 'empty-focusable' ||
            tid === 'people-tab-test-id' || tid === 'party-tab-test-id' ||
            tid === 'player-avatar-unlabelled' || tid === 'friend-list-friend-profile') {
            continue;
        }
        const r = el.getBoundingClientRect();
        if (r.width < 14 || r.height < 12) continue;
        if (r.width > vw * 0.92 && r.height > vh * 0.6) continue;
        if (r.right <= 2 || r.left >= vw - 2 || r.bottom <= 2 || r.top >= vh - 2) continue;
        if (isHidden(el)) continue;

        const isFocusable = el.hasAttribute('data-focusable-id') || el.getAttribute('tabindex') === '0' ||
            el.tagName === 'BUTTON' || el.tagName === 'INPUT' ||
            /^(button|tab|switch|slider|checkbox|radio)$/.test(el.getAttribute('role') || '');
        const hasInteractiveTid = Boolean(tid && !tid.endsWith('-container'));
        if (!isFocusable && !hasInteractiveTid) continue;

        // Visible clipped center point for real hit test
        const cx = Math.min(vw - 2, Math.max(2, r.left + r.width * 0.5));
        const cy = Math.min(vh - 2, Math.max(2, r.top + r.height * 0.5));
        const topEl = document.elementFromPoint(cx, cy);
        const hitOk = Boolean(topEl && (topEl === el || el.contains(topEl) || topEl.contains(el)));
        if (!hitOk) continue;

        const txt = (el.innerText || el.value || el.getAttribute('aria-label') || '')
            .trim().replace(/\s+/g, ' ').slice(0, 72);
        const posKey = `${Math.round(r.left / 6)},${Math.round(r.top / 6)},${Math.round(r.width / 10)},${Math.round(r.height / 10)}`;
        if (seenKey.has(posKey)) continue;
        seenKey.add(posKey);

        const cls = String(el.className || '');
        const disabled = Boolean(
            el.disabled ||
            el.getAttribute('aria-disabled') === 'true' ||
            cls.includes('disabled') ||
            cls.includes('disable')
        );
        const kind = classify(el, tid, txt, r);

        results.push({
            kind,
            testid: tid,
            focusable_id: el.getAttribute('data-focusable-id') || '',
            tag: el.tagName.toLowerCase(),
            text: txt,
            disabled,
            bbox_logical: [round3(r.left / S), round3(r.top / S), round3(r.width / S), round3(r.height / S)],
            bbox_px: [round2(r.left), round2(r.top), round2(r.width), round2(r.height)],
            click_point_px: [round2(cx), round2(cy)],
            region: r.top < 48 ? 'header' : (r.left < 405 ? 'sidebar' : (r.left >= 880 && document.querySelector('[data-testid="tab-peopleTabLabel"]')?.getBoundingClientRect().left < vw ? 'drawer' : 'content')),
        });
    }

    return results;
}"""


INSTALL_WAAPI_HOOK_JS = r"""() => {
    window.__ORE_CAUSAL_EVENTS__ = [];
    window.__ORE_PRE_ANIMS__ = new Set(document.getAnimations ? document.getAnimations({ subtree: true }) : []);
    if (!window.__ORE_CAUSAL_HOOKED__) {
        window.__ORE_CAUSAL_HOOKED__ = true;
        const logEvent = (evType) => (e) => {
            const el = e.target && e.target.nodeType === 1 ? e.target : null;
            window.__ORE_CAUSAL_EVENTS__.push({
                event: evType,
                name: e.animationName || e.propertyName || '',
                elapsedTime: e.elapsedTime || 0,
                testid: el?.closest?.('[data-testid]')?.getAttribute('data-testid') || '',
                cls: String(el?.className || '').slice(0, 80),
            });
        };
        document.addEventListener('animationstart', logEvent('animationstart'), true);
        document.addEventListener('transitionrun', logEvent('transitionrun'), true);
        document.addEventListener('transitionstart', logEvent('transitionstart'), true);
    }
}"""


CAPTURE_WAAPI_WINDOW_JS = r"""async (durationMs) => {
    const seen = new Map();
    const pre = window.__ORE_PRE_ANIMS__ || new Set();
    const t0 = performance.now();

    function snapshotAnims() {
        const anims = document.getAnimations ? document.getAnimations({ subtree: true }) : [];
        for (const a of anims) {
            if (pre.has(a)) continue;
            const effect = a.effect;
            const timing = effect && effect.getComputedTiming ? effect.getComputedTiming() : {};
            const kfs = effect && effect.getKeyframes ? effect.getKeyframes() : [];
            const propSet = new Set();
            const kfEasings = new Set();
            for (const kf of kfs) {
                if (kf.easing && kf.easing !== 'linear') kfEasings.add(kf.easing);
                for (const k of Object.keys(kf)) {
                    if (k === 'offset' || k === 'computedOffset' || k === 'easing' || k === 'composite') continue;
                    propSet.add(k);
                }
            }
            if (a.transitionProperty) propSet.add(a.transitionProperty);
            const name = a.animationName || a.transitionProperty || a.id || 'waapi';
            const dur = Number(timing.duration) || 0;
            const delay = Number(timing.delay) || 0;
            let easing = timing.easing || 'linear';
            if (easing === 'linear' && kfEasings.size > 0) {
                easing = Array.from(kfEasings).join(',');
            }
            const target = effect && effect.target ? effect.target : null;
            const tid = target?.closest?.('[data-testid]')?.getAttribute('data-testid') || '';
            const cls = String(target?.className || '').slice(0, 80);
            const props = Array.from(propSet).sort();
            const key = `${a.constructor?.name || 'Animation'}|${name}|${dur}|${delay}|${easing}|${props.join(',')}|${tid}`;
            if (!seen.has(key)) {
                seen.set(key, {
                    name,
                    type: a.constructor?.name || 'Animation',
                    duration_ms: Math.round(dur * 100) / 100,
                    delay_ms: Math.round(delay * 100) / 100,
                    easing,
                    properties: props,
                    target_testid: tid,
                    target_class: cls,
                });
            }
        }
    }

    snapshotAnims();
    await new Promise((resolve) => {
        function tick() {
            snapshotAnims();
            if (performance.now() - t0 >= durationMs) {
                resolve();
            } else {
                requestAnimationFrame(tick);
            }
        }
        requestAnimationFrame(tick);
    });

    const events = (window.__ORE_CAUSAL_EVENTS__ || []).slice();
    return { waapi_anims: Array.from(seen.values()), css_events: events };
}"""


DOM_CAUSAL_SNAPSHOT_JS = r"""async () => {
    let route = '';
    if (window.__OREUI_MOCK_ENGINE__) {
        const { engine } = window.__OREUI_MOCK_ENGINE__;
        route = await new Promise((resolve) => {
            const timer = setTimeout(() => resolve(location.pathname), 1200);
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
    const vw = window.innerWidth, vh = window.innerHeight;
    const visLines = [];
    const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
    const range = document.createRange();
    while (walker.nextNode()) {
        const n = walker.currentNode;
        const t = (n.data || '').trim();
        if (!t) continue;
        const el = n.parentElement;
        if (!el) continue;
        range.selectNodeContents(n);
        const r = range.getBoundingClientRect();
        if (r.width <= 0 || r.height <= 0 || r.right <= 0 || r.left >= vw || r.bottom <= 0 || r.top >= vh) continue;
        let ok = true;
        for (let p = el; p; p = p.parentElement) {
            const cs = getComputedStyle(p);
            if (cs.display === 'none' || cs.visibility !== 'visible' || parseFloat(cs.opacity || '1') < 0.05) { ok = false; break; }
            if ((cs.overflowY === 'hidden' || cs.overflow === 'hidden') && p.getBoundingClientRect().height < 2) { ok = false; break; }
        }
        if (ok) visLines.push(t);
    }
    const clsSig = Array.from(document.querySelectorAll('[data-testid], [data-focusable-id]'))
        .slice(0, 120)
        .map(el => `${el.getAttribute('data-testid') || ''}:${String(el.className || '').slice(0, 48)}:${el.getAttribute('aria-checked') || ''}:${el.getAttribute('aria-selected') || ''}:${el.getAttribute('aria-expanded') || ''}`)
        .join('|');
    return {
        route,
        domCount: document.querySelectorAll('*').length,
        visLines,
        clsHash: clsSig,
    };
}"""


SOCIAL_DRAWER_TRUTH_JS = r"""(guiScale) => {
    const S = Number(guiScale) || 2;
    const r2 = v => Math.round(v * 100) / 100;
    const r3 = v => Math.round(v * 1000) / 1000;

    function rectBoth(el) {
        const r = el.getBoundingClientRect();
        return {
            px: { x: r2(r.x), y: r2(r.y), w: r2(r.width), h: r2(r.height), right: r2(r.right), bottom: r2(r.bottom) },
            logical: { x: r3(r.x / S), y: r3(r.y / S), w: r3(r.width / S), h: r3(r.height / S), right: r3(r.right / S), bottom: r3(r.bottom / S) },
        };
    }

    function extractAssetUrl(cssVal) {
        if (!cssVal || cssVal === 'none') return null;
        const m = cssVal.match(/url\(["']?([^"')]+)["']?\)/);
        if (!m) return { raw: cssVal, url: null, filename: null };
        const url = m[1];
        const filename = url.split('/').pop().split('?')[0];
        return { url, filename };
    }

    function pxToLogicalStr(val) {
        const n = parseFloat(val);
        return isNaN(n) ? val : r3(n / S);
    }

    function styleSpec(el) {
        const cs = getComputedStyle(el);
        const maskRaw = (cs.maskImage && cs.maskImage !== 'none') ? cs.maskImage : cs.webkitMaskImage;
        return {
            tag: el.tagName.toLowerCase(),
            testid: el.getAttribute('data-testid') || '',
            className: String(el.className || ''),
            text: el.children.length === 0 ? (el.textContent || '').trim() : '',
            rect: rectBoth(el),
            backgroundColor: cs.backgroundColor,
            backgroundImage: extractAssetUrl(cs.backgroundImage),
            maskImage: extractAssetUrl(maskRaw),
            color: cs.color,
            borderWidths_px: [cs.borderTopWidth, cs.borderRightWidth, cs.borderBottomWidth, cs.borderLeftWidth],
            borderWidths_logical: [
                pxToLogicalStr(cs.borderTopWidth), pxToLogicalStr(cs.borderRightWidth),
                pxToLogicalStr(cs.borderBottomWidth), pxToLogicalStr(cs.borderLeftWidth),
            ],
            borderColors: [cs.borderTopColor, cs.borderRightColor, cs.borderBottomColor, cs.borderLeftColor],
            borderImage: cs.borderImageSource && cs.borderImageSource !== 'none' ? {
                source: extractAssetUrl(cs.borderImageSource),
                slice: cs.borderImageSlice,
                width_px: cs.borderImageWidth,
                outset: cs.borderImageOutset,
            } : null,
            padding_px: [cs.paddingTop, cs.paddingRight, cs.paddingBottom, cs.paddingLeft],
            padding_logical: [
                pxToLogicalStr(cs.paddingTop), pxToLogicalStr(cs.paddingRight),
                pxToLogicalStr(cs.paddingBottom), pxToLogicalStr(cs.paddingLeft),
            ],
            margin_px: [cs.marginTop, cs.marginRight, cs.marginBottom, cs.marginLeft],
            margin_logical: [
                pxToLogicalStr(cs.marginTop), pxToLogicalStr(cs.marginRight),
                pxToLogicalStr(cs.marginBottom), pxToLogicalStr(cs.marginLeft),
            ],
            gap_px: cs.gap,
            font: {
                family: cs.fontFamily,
                size_px: isNaN(parseFloat(cs.fontSize)) ? null : parseFloat(cs.fontSize),
                size_logical: isNaN(parseFloat(cs.fontSize)) ? null : r3(parseFloat(cs.fontSize) / S),
                lineHeight_px: isNaN(parseFloat(cs.lineHeight)) ? null : parseFloat(cs.lineHeight),
                lineHeight_logical: isNaN(parseFloat(cs.lineHeight)) ? null : r3(parseFloat(cs.lineHeight) / S),
                weight: Number(cs.fontWeight) || 400,
                letterSpacing_px: parseFloat(cs.letterSpacing) || 0,
                letterSpacing_logical: r3((parseFloat(cs.letterSpacing) || 0) / S),
                shadow: cs.textShadow,
            },
            display: cs.display,
            flexDirection: cs.flexDirection,
            alignItems: cs.alignItems,
            justifyContent: cs.justifyContent,
        };
    }

    function findMaskIcons(root) {
        const icons = [];
        for (const el of root.querySelectorAll('*')) {
            const cs = getComputedStyle(el);
            const mask = (cs.maskImage && cs.maskImage !== 'none') ? cs.maskImage : cs.webkitMaskImage;
            const bg = cs.backgroundImage;
            const r = el.getBoundingClientRect();
            if (r.width <= 0 || r.height <= 0) continue;
            if (mask && mask !== 'none') {
                icons.push({
                    kind: 'mask_icon',
                    asset: extractAssetUrl(mask),
                    tint_bg: cs.backgroundColor,
                    rect: rectBoth(el),
                    className: String(el.className || ''),
                });
            } else if (bg && bg !== 'none' && bg.includes('url(')) {
                icons.push({
                    kind: 'bg_image',
                    asset: extractAssetUrl(bg),
                    rect: rectBoth(el),
                    className: String(el.className || ''),
                });
            }
        }
        for (const img of root.querySelectorAll('img')) {
            const r = img.getBoundingClientRect();
            if (r.width <= 0 || r.height <= 0) continue;
            icons.push({
                kind: 'img',
                src: img.getAttribute('src'),
                full_url: img.src,
                filename: (img.src || '').split('/').pop().split('?')[0],
                rect: rectBoth(img),
                className: String(img.className || ''),
            });
        }
        return icons;
    }

    function dumpSectionBar(prefix) {
        const leaf = Array.from(document.querySelectorAll('*')).find(
            el => el.children.length === 0 && (el.textContent || '').trim().startsWith(prefix) && el.getBoundingClientRect().left >= 800
        );
        if (!leaf) return null;
        const tabBox = leaf.parentElement;
        const wrapper = tabBox?.parentElement;
        const siblingBar = wrapper && wrapper.children.length >= 2 ? wrapper.children[1] : null;
        const nextSectionSibling = wrapper?.parentElement?.nextElementSibling || wrapper?.nextElementSibling || null;
        const wRect = wrapper ? wrapper.getBoundingClientRect() : null;
        const bRect = siblingBar ? siblingBar.getBoundingClientRect() : null;
        return {
            label: (leaf.textContent || '').trim(),
            outer_wrapper: wrapper ? styleSpec(wrapper) : null,
            left_folder_tab: tabBox ? styleSpec(tabBox) : null,
            label_leaf: styleSpec(leaf),
            right_horizontal_bar: siblingBar ? styleSpec(siblingBar) : null,
            computed_l_bar_geometry_logical: (wRect && bRect && tabBox) ? {
                total_width: r3(wRect.width / S),
                total_height_including_bottom_border: r3(wRect.height / S),
                outer_bottom_border: pxToLogicalStr(getComputedStyle(wrapper).borderBottomWidth),
                outer_bottom_margin_overlap: pxToLogicalStr(getComputedStyle(wrapper).marginBottom),
                tab_width: r3(tabBox.getBoundingClientRect().width / S),
                tab_height: r3(tabBox.getBoundingClientRect().height / S),
                tab_padding_trbl: styleSpec(tabBox).padding_logical,
                tab_border_trbl: styleSpec(tabBox).borderWidths_logical,
                bar_top_offset_from_wrapper: r3((bRect.top - wRect.top) / S),
                bar_height: r3(bRect.height / S),
                bar_width: r3(bRect.width / S),
                bar_left_margin_overlap: pxToLogicalStr(getComputedStyle(siblingBar).marginLeft),
                bar_border_trbl: styleSpec(siblingBar).borderWidths_logical,
            } : null,
            next_sibling_top_logical: nextSectionSibling ? r3(nextSectionSibling.getBoundingClientRect().top / S) : null,
        };
    }

    function dumpTab(tid) {
        const el = document.querySelector(`[data-testid="${tid}"]`);
        if (!el) return null;
        const indicator = Array.from(el.children).find(c => {
            const r = c.getBoundingClientRect();
            return r.height > 0 && r.height <= 4 && r.width > 10 && r.width < el.getBoundingClientRect().width * 0.6;
        });
        const shadowBar = Array.from(el.children).find(c => String(c.className || '').includes('shadow'));
        return {
            testid: tid,
            is_selected: String(el.className || '').includes('pressed'),
            root: styleSpec(el),
            icons: findMaskIcons(el),
            bottom_indicator_bar: indicator ? styleSpec(indicator) : null,
            shadow_bar: shadowBar ? styleSpec(shadowBar) : null,
        };
    }

    function dumpFriendRow(rowEl) {
        if (!rowEl) return null;
        const mainAction = rowEl.querySelector('[data-testid$="-main-action"]');
        const avatar = rowEl.querySelector('[data-testid="player-avatar-unlabelled"]');
        const optBtn = rowEl.querySelector('[data-testid="player-list-item-options-button"]');
        const textLeaves = [];
        for (const el of rowEl.querySelectorAll('*')) {
            if (el.children.length === 0 && (el.textContent || '').trim()) {
                const r = el.getBoundingClientRect();
                if (r.width > 0 && r.height > 0) textLeaves.push(styleSpec(el));
            }
        }
        return {
            testid: rowEl.getAttribute('data-testid') || '',
            outer_row: styleSpec(rowEl),
            main_action: mainAction ? styleSpec(mainAction) : null,
            avatar_container: avatar ? styleSpec(avatar) : null,
            avatar_assets: avatar ? findMaskIcons(avatar) : [],
            options_button: optBtn ? {
                root: styleSpec(optBtn),
                icons: findMaskIcons(optBtn),
            } : null,
            text_leaves: textLeaves,
        };
    }

    const triggerBtn = document.querySelector('[data-testid="vanilla-screen-layout-friends-button"]');
    const peoplePane = document.querySelector('[data-testid="people-tab-test-id"]');
    const partyPane = document.querySelector('[data-testid="party-tab-test-id"]');
    const drawerRoot = peoplePane?.parentElement || partyPane?.parentElement || null;
    const ownRow = document.querySelector('[data-testid="own-profile"]');
    const friendRows = Array.from(document.querySelectorAll('[data-testid="friend-list-friend-profile"]'));

    // Find drawer top chrome icons (search, close, brackets)
    const drawerTopAssets = drawerRoot?.parentElement ? findMaskIcons(drawerRoot.parentElement).filter(a => a.rect.px.y < 115 && a.rect.px.x >= 870) : [];

    return {
        gui_scale: S,
        header_trigger_button: triggerBtn ? {
            root: styleSpec(triggerBtn),
            icons: findMaskIcons(triggerBtn),
        } : null,
        drawer_shell: drawerRoot ? styleSpec(drawerRoot) : null,
        drawer_top_assets: drawerTopAssets,
        tab_1_people: dumpTab('tab-peopleTabLabel'),
        tab_2_party: dumpTab('tab-partyTabLabel'),
        section_bars: {
            online: dumpSectionBar('在线'),
            offline: dumpSectionBar('离线'),
        },
        own_profile_row: dumpFriendRow(ownRow),
        friend_rows: friendRows.map(dumpFriendRow),
        active_tab_pane: partyPane && partyPane.getBoundingClientRect().width > 0 && partyPane.getBoundingClientRect().left < window.innerWidth
            ? {
                testid: 'party-tab-test-id',
                root: styleSpec(partyPane),
                icons: findMaskIcons(partyPane),
                visible_texts: Array.from(partyPane.querySelectorAll('*'))
                    .filter(e => e.children.length === 0 && (e.textContent || '').trim() && e.getBoundingClientRect().width > 0)
                    .map(styleSpec),
                buttons: Array.from(partyPane.querySelectorAll('[data-focusable-id], [data-testid]'))
                    .filter(e => e.getBoundingClientRect().width > 0 && e.getBoundingClientRect().height > 0 && e !== partyPane)
                    .map(styleSpec),
            }
            : null,
    };
}"""


# ---------------------------------------------------------------------------
# Helpers: URL Building, Waiting, Actions, State Signature
# ---------------------------------------------------------------------------
def build_harness_url(
    route: str,
    gui_scale: int = 2,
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
    return f"{HARNESS_BASE}/harness/index.html?{params}"


def wait_harness_ready(page: Page, expect_scroll_view: bool = True, wait_networkidle: bool = True) -> None:
    if wait_networkidle:
        page.wait_for_load_state("networkidle")
    else:
        page.wait_for_load_state("load")
    page.wait_for_function("() => !!window.__OREUI_MOCK_ENGINE__", timeout=8000)
    if expect_scroll_view:
        try:
            page.wait_for_selector('[data-testid="scroll-view"]', timeout=1500)
        except Exception:
            page.wait_for_function(
                """() => {
                    const root = document.getElementById('root');
                    if (!root) return false;
                    for (const el of Array.from(root.children)) {
                        if (el.id === 'preload-textures') continue;
                        const r = el.getBoundingClientRect();
                        if (r.width > 0 && r.height > 0) return true;
                    }
                    return false;
                }""",
                timeout=8000,
            )
    else:
        page.wait_for_function(
            """() => {
                const root = document.getElementById('root');
                if (!root) return false;
                for (const el of Array.from(root.children)) {
                    if (el.id === 'preload-textures') continue;
                    const r = el.getBoundingClientRect();
                    if (r.width > 0 && r.height > 0) return true;
                }
                return false;
            }""",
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


def settle_after_action(page: Page, wait_ms: int = 260) -> None:
    page.wait_for_timeout(wait_ms)
    page.evaluate(
        """async () => {
            await document.fonts.ready;
            await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)));
        }"""
    )


def execute_action(page: Page, action: Dict[str, Any]) -> None:
    """Execute one deterministic replayable UI action on a page (used identically on full, base, and causal pages)."""
    op = action["op"]
    wait_ms = int(action.get("wait_ms", 280))

    if op == "click_testid":
        tid = action["testid"]
        sel = f'[data-testid="{tid}"]:visible' if action.get("visible_only", True) else f'[data-testid="{tid}"]'
        loc = page.locator(sel)
        idx = int(action.get("index", 0))
        target = loc.nth(idx)
        if action.get("scroll_into_view"):
            target.scroll_into_view_if_needed(timeout=5000)
        target.click(timeout=6000)

    elif op == "click_text":
        text = action["text"]
        exact = bool(action.get("exact", True))
        min_x = action.get("min_x")
        max_x = action.get("max_x")
        if min_x is not None or max_x is not None:
            clicked = page.evaluate(
                """({text, exact, minX, maxX, scrollIntoView}) => {
                    const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
                    const range = document.createRange();
                    while (walker.nextNode()) {
                        const node = walker.currentNode;
                        const t = (node.data || '').trim();
                        if (!t) continue;
                        const match = exact ? (t === text) : t.includes(text);
                        if (!match) continue;
                        const el = node.parentElement;
                        if (!el) continue;
                        let hidden = false;
                        for (let p = el; p; p = p.parentElement) {
                            const cs = getComputedStyle(p);
                            if (cs.display === 'none' || cs.visibility !== 'visible' || parseFloat(cs.opacity || '1') < 0.05) { hidden = true; break; }
                            if ((cs.overflowY === 'hidden' || cs.overflow === 'hidden') && p.getBoundingClientRect().height < 2) { hidden = true; break; }
                        }
                        if (hidden) continue;
                        if (scrollIntoView) el.scrollIntoView({ block: 'center' });
                        range.selectNodeContents(node);
                        const r = range.getBoundingClientRect();
                        if (r.width <= 0 || r.height <= 0) continue;
                        if (minX !== null && r.left < minX) continue;
                        if (maxX !== null && r.left > maxX) continue;
                        return { ok: true, cx: r.left + r.width * 0.5, cy: r.top + r.height * 0.5 };
                    }
                    return { ok: false };
                }""",
                {"text": text, "exact": exact, "minX": min_x, "maxX": max_x, "scrollIntoView": bool(action.get("scroll_into_view"))},
            )
            if not clicked.get("ok"):
                raise RuntimeError(f"click_text failed to locate visible text {text!r} (min_x={min_x}, max_x={max_x})")
            page.mouse.click(clicked["cx"], clicked["cy"])
        else:
            loc = page.get_by_text(text, exact=exact)
            idx = int(action.get("index", 0))
            target = loc.nth(idx)
            if action.get("scroll_into_view"):
                target.scroll_into_view_if_needed(timeout=5000)
            target.click(timeout=6000)

    elif op == "scroll_right_bottom":
        page.evaluate(
            """() => {
                const svs = Array.from(document.querySelectorAll('[data-testid="scroll-view"]'));
                const right = svs.find(sv => sv.getBoundingClientRect().left > 200 && sv.getBoundingClientRect().width > 0);
                if (right) right.scrollTop = right.scrollHeight;
            }"""
        )

    elif op == "scroll_all_bottom":
        page.evaluate(
            """() => {
                for (const sv of document.querySelectorAll('[data-testid="scroll-view"]')) {
                    const r = sv.getBoundingClientRect();
                    if (r.width > 0 && r.height > 0 && sv.scrollHeight > sv.clientHeight + 1) {
                        sv.scrollTop = sv.scrollHeight;
                    }
                }
            }"""
        )

    elif op == "scroll_right_to":
        y = int(action["y"])
        page.evaluate(
            """(y) => {
                const svs = Array.from(document.querySelectorAll('[data-testid="scroll-view"]'));
                const right = svs.find(sv => sv.getBoundingClientRect().left > 200 && sv.getBoundingClientRect().width > 0);
                if (right) right.scrollTop = y;
            }""",
            y,
        )

    elif op == "click_pack_activate":
        pack_name = action["pack_name"]
        pos = page.evaluate(
            """(packName) => {
                const leaf = Array.from(document.querySelectorAll('*')).find(
                    e => e.children.length === 0 && (e.textContent || '').trim() === packName && e.getBoundingClientRect().width > 0
                );
                if (!leaf) return null;
                let row = leaf.parentElement;
                for (let i = 0; i < 6 && row; i++) {
                    const tw = document.createTreeWalker(row, NodeFilter.SHOW_TEXT);
                    const rng = document.createRange();
                    while (tw.nextNode()) {
                        if ((tw.currentNode.data || '').trim() === '激活') {
                            const el = tw.currentNode.parentElement;
                            if (!el) continue;
                            el.scrollIntoView({ block: 'center' });
                            rng.selectNodeContents(tw.currentNode);
                            const r = rng.getBoundingClientRect();
                            if (r.width > 0 && r.height > 0) {
                                return { cx: r.left + r.width * 0.5, cy: r.top + r.height * 0.5 };
                            }
                        }
                    }
                    row = row.parentElement;
                }
                return null;
            }""",
            pack_name,
        )
        if not pos:
            raise RuntimeError(f"Could not find visible '激活' button for pack {pack_name!r}")
        page.mouse.click(pos["cx"], pos["cy"])

    elif op == "click_keybind_button":
        label = action["key_label"]
        pos = page.evaluate(
            """(lbl) => {
                const el = Array.from(document.querySelectorAll('*')).find(
                    e => e.children.length === 0 && (e.textContent || '').trim() === lbl && e.getBoundingClientRect().left > 420 && e.getBoundingClientRect().width > 0
                );
                if (!el) return null;
                const btn = el.parentElement || el;
                btn.scrollIntoView({ block: 'center' });
                const r = btn.getBoundingClientRect();
                return { cx: r.left + r.width * 0.5, cy: r.top + r.height * 0.5 };
            }""",
            label,
        )
        if not pos:
            raise RuntimeError(f"Could not find keybind button {label!r}")
        page.mouse.click(pos["cx"], pos["cy"])

    elif op == "park_mouse":
        vw = page.viewport_size["width"] if page.viewport_size else 1260
        page.mouse.move(vw * 0.5, 2)

    else:
        raise ValueError(f"Unknown action op: {op!r}")

    settle_after_action(page, wait_ms=wait_ms)


def compute_state_sig(
    meta: Dict[str, Any],
    text_nodes: List[Dict[str, Any]],
) -> str:
    """Cycle-safe deterministic state signature for state-graph deduplication."""
    payload = {
        "viewport": meta["viewport"],
        "guiScale": meta["config"].get("guiScale"),
        "inputMethod": meta["config"].get("inputMethod"),
        "inGame": meta["config"].get("inGame"),
        "actualRoute": meta["actualRoute"],
        "domCount": meta.get("domCount", 0),
        "scrolls": [
            [s["x"], s["y"], round(s["scrollTop"] / 4) * 4]
            for s in meta.get("scrolls", [])
        ],
        "visualStates": sorted(meta.get("visualStates", [])),
        "texts": [
            [t["text"], round(t["x"]), round(t["y"]), t["color_hex"], t["testid"], t["occluded_by_overlay"]]
            for t in text_nodes
        ],
    }
    raw = json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()[:20]


# ---------------------------------------------------------------------------
# Dynamic Settings Sidebar Discovery
# ---------------------------------------------------------------------------
def discover_settings_sidebar_tabs(browser: Browser, in_game: int) -> List[Dict[str, str]]:
    """Dynamically crawl the Settings left sidebar scroll-view to discover ALL visible tabs."""
    page = browser.new_page(viewport={"width": 1260, "height": 720}, device_scale_factor=1)
    try:
        start_route = "/oreui-settings/game" if in_game else "/oreui-settings/accessibility"
        page.goto(build_harness_url(start_route, gui_scale=2, input_method=2, in_game=in_game, animations=0), wait_until="domcontentloaded")
        wait_harness_ready(page)

        # Collect every clickable focusable item inside the left sidebar scroll-view
        sidebar_items = page.evaluate(
            """() => {
                const svs = Array.from(document.querySelectorAll('[data-testid="scroll-view"]'));
                const leftSv = svs.find(sv => sv.getBoundingClientRect().left < 100 && sv.getBoundingClientRect().width > 100);
                if (!leftSv) return [];
                const items = Array.from(leftSv.querySelectorAll('[data-focusable-id]'));
                return items.map((el, idx) => ({
                    index: idx,
                    focusableId: el.getAttribute('data-focusable-id') || '',
                    label: (el.innerText || '').trim().replace(/\\s+/g, ' '),
                })).filter(x => x.label.length > 0);
            }"""
        )

        discovered: List[Dict[str, str]] = []
        seen_routes: set[str] = set()
        for item in sidebar_items:
            fid = item["focusableId"]
            # Scroll sidebar item into view and click it
            pos = page.evaluate(
                """(fid) => {
                    const el = document.querySelector(`[data-focusable-id="${fid}"]`);
                    if (!el) return null;
                    el.scrollIntoView({ block: 'center' });
                    const r = el.getBoundingClientRect();
                    return { cx: r.left + r.width * 0.5, cy: r.top + r.height * 0.5 };
                }""",
                fid,
            )
            if not pos:
                continue
            page.mouse.click(pos["cx"], pos["cy"])
            settle_after_action(page, wait_ms=220)
            info = page.evaluate(READ_ROUTER_AND_SCROLLS_JS)
            route = info.get("actualRoute") or ""
            if route.startswith("/oreui-settings/") and route not in seen_routes:
                seen_routes.add(route)
                tab_slug = route.split("/oreui-settings/", 1)[1].split("?")[0].strip("/")
                discovered.append({
                    "tab": tab_slug,
                    "route": route,
                    "label": item["label"],
                    "focusable_id": fid,
                })
        return discovered
    finally:
        page.close()


# ---------------------------------------------------------------------------
# State Specification Registry
# ---------------------------------------------------------------------------
@dataclass
class StateSpec:
    state_id: str
    group: str
    route: str
    description: str
    viewport: Tuple[int, int] = (1260, 720)
    gui_scale: int = 2
    input_method: int = 2
    in_game: int = 0
    actions: List[Dict[str, Any]] = field(default_factory=list)
    parent_state: Optional[str] = None
    edge_label: str = "navigate"
    expect_scroll_view: bool = True
    is_chrome_canonical: bool = False  # Whether to also probe repeated sidebar/header chrome here


def build_state_plan(
    settings_main_tabs: List[Dict[str, str]],
    settings_ingame_tabs: List[Dict[str, str]],
) -> List[StateSpec]:
    plan: List[StateSpec] = []

    # ---- 1. EditWorld (/edit-world/world-2/...) at 1260x720 @2x im2 ----
    ew_tabs = [
        ("general", "EditWorld General tab"),
        ("advanced", "EditWorld Advanced tab (top)"),
        ("multiplayer", "EditWorld Multiplayer tab (ON)"),
        ("cheats", "EditWorld Cheats tab (OFF)"),
        ("resource-packs", "EditWorld Resource Packs tab (Active: 1 local + 2 global)"),
        ("behavior-packs", "EditWorld Behavior Packs tab (Active: empty)"),
        ("experimental", "EditWorld Experimental tab"),
    ]
    for slug, desc in ew_tabs:
        sid = "ew_" + slug.replace("-", "_")
        actions: List[Dict[str, Any]] = []
        if slug in ("resource-packs", "behavior-packs"):
            # Ensure active sub-tab panel is mounted on direct route load
            actions.append({"op": "click_testid", "testid": "tab-active", "wait_ms": 280})
            actions.append({"op": "park_mouse", "wait_ms": 80})
        plan.append(StateSpec(
            state_id=sid,
            group="edit_world",
            route=f"/edit-world/world-2/{slug}",
            description=desc,
            actions=actions,
            parent_state=None if slug == "general" else "ew_general",
            edge_label="entry" if slug == "general" else f"sidebar:{slug}",
            is_chrome_canonical=(slug == "general"),
        ))

    # EditWorld General substates: Delete World modal & Thumbnail Edit modal
    plan.append(StateSpec(
        state_id="ew_general_delete_modal",
        group="edit_world",
        route="/edit-world/world-2/general",
        description="EditWorld General -> Delete World confirmation modal (删除世界)",
        actions=[
            {"op": "click_text", "text": "删除世界", "exact": True, "min_x": 410, "scroll_into_view": True, "wait_ms": 300},
            {"op": "park_mouse", "wait_ms": 80},
        ],
        parent_state="ew_general",
        edge_label="click:删除世界",
    ))
    plan.append(StateSpec(
        state_id="ew_general_thumbnail_modal",
        group="edit_world",
        route="/edit-world/world-2/general",
        description="EditWorld General -> Thumbnail Edit modal (edit-thumbnail-button)",
        actions=[
            {"op": "click_testid", "testid": "edit-thumbnail-button", "wait_ms": 300},
            {"op": "park_mouse", "wait_ms": 80},
        ],
        parent_state="ew_general",
        edge_label="click:edit-thumbnail-button",
    ))

    # EditWorld Advanced substates: bottom segmented (2x 1260x720) + responsive Dropdown/ModalMenu (2x 1080x720, 3x 1500x840, 4x 1920x1020)
    plan.append(StateSpec(
        state_id="ew_advanced_bottom_2x_1260x720",
        group="edit_world",
        route="/edit-world/world-2/advanced",
        description="EditWorld Advanced scrolled bottom @ 2x 1260x720 (Simulation Distance segmented 5-choice)",
        viewport=(1260, 720),
        gui_scale=2,
        actions=[
            {"op": "scroll_right_bottom", "wait_ms": 220},
            {"op": "park_mouse", "wait_ms": 80},
        ],
        parent_state="ew_advanced",
        edge_label="scroll:bottom",
    ))
    for label, vp, sc in [
        ("2x_1080x720", (1080, 720), 2),
        ("3x_1500x840", (1500, 840), 3),
        ("4x_1920x1020", (1920, 1020), 4),
    ]:
        plan.append(StateSpec(
            state_id=f"ew_advanced_simdist_dropdown_{label}",
            group="edit_world_responsive",
            route="/edit-world/world-2/advanced",
            description=f"EditWorld Advanced Simulation Distance Dropdown/ModalMenu open @ {label}",
            viewport=vp,
            gui_scale=sc,
            actions=[
                {"op": "scroll_right_bottom", "wait_ms": 220},
                {"op": "click_text", "text": "8 个区块", "exact": True, "min_x": int(vp[0] * 0.30), "wait_ms": 300},
                {"op": "park_mouse", "wait_ms": 80},
            ],
            parent_state="ew_advanced_bottom_2x_1260x720",
            edge_label=f"viewport:{label}+click:8 个区块",
        ))

    # EditWorld Multiplayer OFF (dependent disable states)
    plan.append(StateSpec(
        state_id="ew_multiplayer_off",
        group="edit_world",
        route="/edit-world/world-2/multiplayer",
        description="EditWorld Multiplayer toggled OFF (verifies dependent disabled controls)",
        actions=[
            {"op": "click_testid", "testid": "multiplayer-state-switch", "wait_ms": 300},
            {"op": "park_mouse", "wait_ms": 80},
        ],
        parent_state="ew_multiplayer",
        edge_label="toggle:multiplayer-state-switch=OFF",
    ))

    # EditWorld Cheats ON (dependent enabled cheats toggles)
    plan.append(StateSpec(
        state_id="ew_cheats_on",
        group="edit_world",
        route="/edit-world/world-2/cheats",
        description="EditWorld Cheats toggled ON (verifies dependent cheats toggles enabled)",
        actions=[
            {"op": "click_text", "text": "使用作弊设置自定义游戏", "exact": False, "min_x": 410, "wait_ms": 300},
            {"op": "park_mouse", "wait_ms": 80},
        ],
        parent_state="ew_cheats",
        edge_label="toggle:cheats=ON",
    ))

    # EditWorld Resource Packs substates
    plan.append(StateSpec(
        state_id="ew_resource_packs_expand_local",
        group="edit_world",
        route="/edit-world/world-2/resource-packs",
        description="EditWorld Resource Packs Active -> 1st local pack expanded (Ore UI 高清界面包)",
        actions=[
            {"op": "click_testid", "testid": "tab-active", "wait_ms": 250},
            {"op": "click_text", "text": "Ore UI 高清界面包", "exact": True, "min_x": 410, "wait_ms": 280},
            {"op": "park_mouse", "wait_ms": 80},
        ],
        parent_state="ew_resource_packs",
        edge_label="expand:Ore UI 高清界面包",
    ))
    plan.append(StateSpec(
        state_id="ew_resource_packs_expand_global",
        group="edit_world",
        route="/edit-world/world-2/resource-packs",
        description="EditWorld Resource Packs Active -> 1st global pack expanded (原版基础材质 (全局) - Fig 1 truth)",
        actions=[
            {"op": "click_testid", "testid": "tab-active", "wait_ms": 250},
            {"op": "click_text", "text": "原版基础材质 (全局)", "exact": True, "min_x": 410, "wait_ms": 280},
            {"op": "park_mouse", "wait_ms": 80},
        ],
        parent_state="ew_resource_packs",
        edge_label="expand:原版基础材质 (全局)",
    ))
    plan.append(StateSpec(
        state_id="ew_resource_packs_tech_details",
        group="edit_world",
        route="/edit-world/world-2/resource-packs",
        description="EditWorld Resource Packs -> Technical Details subpage (技术详细信息)",
        actions=[
            {"op": "click_testid", "testid": "tab-active", "wait_ms": 250},
            {"op": "click_text", "text": "Ore UI 高清界面包", "exact": True, "min_x": 410, "wait_ms": 280},
            {"op": "click_text", "text": "技术详细信息", "exact": True, "min_x": 410, "wait_ms": 420},
            {"op": "park_mouse", "wait_ms": 80},
        ],
        parent_state="ew_resource_packs_expand_local",
        edge_label="click:技术详细信息",
    ))
    plan.append(StateSpec(
        state_id="ew_resource_packs_available",
        group="edit_world",
        route="/edit-world/world-2/resource-packs",
        description="EditWorld Resource Packs -> Available tab (可用, 已拥有 collapsed)",
        actions=[
            {"op": "click_testid", "testid": "tab-available", "wait_ms": 280},
            {"op": "park_mouse", "wait_ms": 80},
        ],
        parent_state="ew_resource_packs",
        edge_label="tab:available",
    ))
    plan.append(StateSpec(
        state_id="ew_resource_packs_available_owned",
        group="edit_world",
        route="/edit-world/world-2/resource-packs",
        description="EditWorld Resource Packs -> Available tab with 已拥有 accordion expanded",
        actions=[
            {"op": "click_testid", "testid": "tab-available", "wait_ms": 260},
            {"op": "click_text", "text": "已拥有", "exact": False, "min_x": 410, "wait_ms": 280},
            {"op": "park_mouse", "wait_ms": 80},
        ],
        parent_state="ew_resource_packs_available",
        edge_label="expand:已拥有",
    ))
    plan.append(StateSpec(
        state_id="ew_resource_packs_active_two_local",
        group="edit_world",
        route="/edit-world/world-2/resource-packs",
        description="EditWorld Resource Packs -> Activate 2nd pack & return to Active (2 local packs with drag handles 1, 2)",
        actions=[
            {"op": "click_testid", "testid": "tab-available", "wait_ms": 260},
            {"op": "click_text", "text": "已拥有", "exact": False, "min_x": 410, "wait_ms": 260},
            {"op": "click_pack_activate", "pack_name": "绚丽视觉光影包", "wait_ms": 300},
            {"op": "click_testid", "testid": "tab-active", "wait_ms": 300},
            {"op": "park_mouse", "wait_ms": 80},
        ],
        parent_state="ew_resource_packs_available_owned",
        edge_label="activate:绚丽视觉光影包+tab:active",
    ))

    # EditWorld Behavior Packs Available tab
    plan.append(StateSpec(
        state_id="ew_behavior_packs_available",
        group="edit_world",
        route="/edit-world/world-2/behavior-packs",
        description="EditWorld Behavior Packs -> Available tab (可用)",
        actions=[
            {"op": "click_testid", "testid": "tab-available", "wait_ms": 280},
            {"op": "park_mouse", "wait_ms": 80},
        ],
        parent_state="ew_behavior_packs",
        edge_label="tab:available",
    ))

    # ---- 2. Social Drawer (opened from EditWorld header 社交 (2)) ----
    plan.append(StateSpec(
        state_id="social_drawer_tab1_people",
        group="social_drawer",
        route="/edit-world/world-2/general",
        description="Social Drawer opened -> Tab 1 (People / 玩家, 在线 (2) & 离线 (1) L-bars, FriendRows)",
        actions=[
            {"op": "click_testid", "testid": "vanilla-screen-layout-friends-button", "wait_ms": 350},
            {"op": "park_mouse", "wait_ms": 80},
        ],
        parent_state="ew_general",
        edge_label="click:vanilla-screen-layout-friends-button",
    ))
    plan.append(StateSpec(
        state_id="social_drawer_tab2_party",
        group="social_drawer",
        route="/edit-world/world-2/general",
        description="Social Drawer -> Tab 2 clicked (Party / 派对 icon tab - Fig 2/3/4/5/6 official truth)",
        actions=[
            {"op": "click_testid", "testid": "vanilla-screen-layout-friends-button", "wait_ms": 320},
            {"op": "click_testid", "testid": "tab-partyTabLabel", "wait_ms": 320},
            {"op": "park_mouse", "wait_ms": 80},
        ],
        parent_state="social_drawer_tab1_people",
        edge_label="click:tab-partyTabLabel",
    ))
    plan.append(StateSpec(
        state_id="social_drawer_friend_options_menu",
        group="social_drawer",
        route="/edit-world/world-2/general",
        description="Social Drawer -> FriendRow trailing ⋮ options button clicked (AlexCrafter 的选项)",
        actions=[
            {"op": "click_testid", "testid": "vanilla-screen-layout-friends-button", "wait_ms": 320},
            {"op": "click_testid", "testid": "player-list-item-options-button", "index": 0, "wait_ms": 320},
            {"op": "park_mouse", "wait_ms": 80},
        ],
        parent_state="social_drawer_tab1_people",
        edge_label="click:player-list-item-options-button[0]",
    ))

    # ---- 3. Settings Main Menu (inGame=0) - ALL dynamically discovered sidebar tabs ----
    for idx, tab_info in enumerate(settings_main_tabs):
        slug = tab_info["tab"]
        sid = "settings_main_" + slug.replace("-", "_")
        plan.append(StateSpec(
            state_id=sid,
            group="settings_main",
            route=tab_info["route"],
            description=f"Settings (inGame=0) sidebar tab: {tab_info['label']} ({slug})",
            in_game=0,
            parent_state=None if idx == 0 else "settings_main_" + settings_main_tabs[0]["tab"].replace("-", "_"),
            edge_label="entry" if idx == 0 else f"sidebar:{slug}",
            is_chrome_canonical=(idx == 0),
        ))

    # Settings interactive substates
    plan.append(StateSpec(
        state_id="settings_accessibility_reset_modal",
        group="settings_main",
        route="/oreui-settings/accessibility",
        description="Settings Accessibility -> Reset to Default confirmation modal (重置为默认)",
        in_game=0,
        actions=[
            {"op": "click_testid", "testid": "settings-panel-button", "scroll_into_view": True, "wait_ms": 300},
            {"op": "park_mouse", "wait_ms": 80},
        ],
        parent_state="settings_main_accessibility",
        edge_label="click:重置为默认",
    ))
    plan.append(StateSpec(
        state_id="settings_video_gamma",
        group="settings_main",
        route="/oreui-settings/video",
        description="Settings Video -> Gamma Calibration subpage (校准 -> /oreui-settings/gamma)",
        in_game=0,
        actions=[
            {"op": "click_testid", "testid": "settings-panel-button", "index": 0, "wait_ms": 400},
            {"op": "park_mouse", "wait_ms": 80},
        ],
        parent_state="settings_main_video",
        edge_label="click:校准",
        expect_scroll_view=False,
    ))
    for mode_slug, mode_text in [
        ("joystick", "摇杆与点按交互"),
        ("crosshair", "摇杆与瞄准十字"),
        ("dpad", "方向键与点按"),
    ]:
        plan.append(StateSpec(
            state_id=f"settings_touch_mode_{mode_slug}",
            group="settings_main",
            route="/oreui-settings/touch",
            description=f"Settings Touch -> control mode switched to {mode_text} ({mode_slug})",
            in_game=0,
            actions=[
                {"op": "click_text", "text": mode_text, "exact": True, "min_x": 410, "wait_ms": 300},
                {"op": "park_mouse", "wait_ms": 80},
            ],
            parent_state="settings_main_touch",
            edge_label=f"click:{mode_text}",
        ))
    plan.append(StateSpec(
        state_id="settings_kb_mouse_keybinds",
        group="settings_main",
        route="/oreui-settings/keyboard-and-mouse",
        description="Settings Keyboard & Mouse scrolled to keybinds section",
        in_game=0,
        actions=[
            {"op": "scroll_right_to", "y": 750, "wait_ms": 220},
            {"op": "park_mouse", "wait_ms": 80},
        ],
        parent_state="settings_main_keyboard_and_mouse",
        edge_label="scroll:keybinds",
    ))
    plan.append(StateSpec(
        state_id="settings_kb_mouse_keybind_clicked",
        group="settings_main",
        route="/oreui-settings/keyboard-and-mouse",
        description="Settings Keyboard & Mouse -> keybind button 'W' clicked",
        in_game=0,
        actions=[
            {"op": "scroll_right_to", "y": 750, "wait_ms": 220},
            {"op": "click_keybind_button", "key_label": "W", "wait_ms": 300},
        ],
        parent_state="settings_kb_mouse_keybinds",
        edge_label="click:keybind(W)",
    ))

    # ---- 4. Settings In-Game (inGame=1) - top world-specific tabs discovered dynamically ----
    main_slugs = {t["tab"] for t in settings_main_tabs}
    ingame_world_tabs = [t for t in settings_ingame_tabs if t["tab"] not in main_slugs]
    for idx, tab_info in enumerate(ingame_world_tabs):
        slug = tab_info["tab"]
        sid = "settings_ingame_" + slug.replace("-", "_")
        plan.append(StateSpec(
            state_id=sid,
            group="settings_ingame",
            route=tab_info["route"],
            description=f"Settings (inGame=1) world tab: {tab_info['label']} ({slug})",
            in_game=1,
            parent_state=None if idx == 0 else "settings_ingame_" + ingame_world_tabs[0]["tab"].replace("-", "_"),
            edge_label="entry" if idx == 0 else f"sidebar:{slug}",
            is_chrome_canonical=(idx == 0),
        ))
    if any(t["tab"] == "game" for t in ingame_world_tabs):
        plan.append(StateSpec(
            state_id="settings_ingame_game_cheats_section",
            group="settings_ingame",
            route="/oreui-settings/game",
            description="Settings (inGame=1) Game tab scrolled to Cheats & Game Rules section",
            in_game=1,
            actions=[
                {"op": "scroll_right_bottom", "wait_ms": 220},
                {"op": "park_mouse", "wait_ms": 80},
            ],
            parent_state="settings_ingame_game",
            edge_label="scroll:cheats_section",
        ))

    # ---- 5. G7 Expanded High-Value Cross-Combination, Scrolled-Bottom & Multi-Scale States ----
    # Cross-combinations: Social Drawer open over Advanced & Resource Packs tabs
    plan.append(StateSpec(
        state_id="ew_advanced_social_drawer",
        group="social_drawer",
        route="/edit-world/world-2/advanced",
        description="Cross-combination: Social Drawer open over EditWorld Advanced tab",
        actions=[
            {"op": "click_testid", "testid": "vanilla-screen-layout-friends-button", "wait_ms": 350},
            {"op": "park_mouse", "wait_ms": 80},
        ],
        parent_state="ew_advanced",
        edge_label="click:vanilla-screen-layout-friends-button",
    ))
    plan.append(StateSpec(
        state_id="ew_resource_packs_social_drawer",
        group="social_drawer",
        route="/edit-world/world-2/resource-packs",
        description="Cross-combination: Social Drawer open over EditWorld Resource Packs (Active) tab",
        actions=[
            {"op": "click_testid", "testid": "tab-active", "wait_ms": 260},
            {"op": "click_testid", "testid": "vanilla-screen-layout-friends-button", "wait_ms": 350},
            {"op": "park_mouse", "wait_ms": 80},
        ],
        parent_state="ew_resource_packs",
        edge_label="click:vanilla-screen-layout-friends-button",
    ))

    # Scrolled-bottom states: Settings Accessibility, Settings Video, EditWorld General
    plan.append(StateSpec(
        state_id="settings_main_accessibility_bottom",
        group="settings_main",
        route="/oreui-settings/accessibility",
        description="Settings Accessibility scrolled to bottom (Reset to Default + Chat color toggles)",
        in_game=0,
        actions=[
            {"op": "scroll_right_bottom", "wait_ms": 220},
            {"op": "park_mouse", "wait_ms": 80},
        ],
        parent_state="settings_main_accessibility",
        edge_label="scroll:bottom",
    ))
    plan.append(StateSpec(
        state_id="settings_main_video_bottom",
        group="settings_main",
        route="/oreui-settings/video",
        description="Settings Video scrolled to bottom (Graphics & Render Distance controls)",
        in_game=0,
        actions=[
            {"op": "scroll_right_bottom", "wait_ms": 220},
            {"op": "park_mouse", "wait_ms": 80},
        ],
        parent_state="settings_main_video",
        edge_label="scroll:bottom",
    ))
    plan.append(StateSpec(
        state_id="ew_general_bottom",
        group="edit_world",
        route="/edit-world/world-2/general",
        description="EditWorld General scrolled to bottom (sidebar scrolled down + bottom destructive actions)",
        in_game=0,
        actions=[
            {"op": "scroll_all_bottom", "wait_ms": 220},
            {"op": "park_mouse", "wait_ms": 80},
        ],
        parent_state="ew_general",
        edge_label="scroll:bottom",
    ))

    # Multi-scale (3x / 4x) core screens
    plan.append(StateSpec(
        state_id="settings_main_accessibility_3x_1500x840",
        group="settings_responsive",
        route="/oreui-settings/accessibility",
        description="Settings Accessibility @ 3x 1500x840 (500x280 logical multi-scale)",
        viewport=(1500, 840),
        gui_scale=3,
        in_game=0,
        parent_state="settings_main_accessibility",
        edge_label="viewport:3x_1500x840",
    ))
    plan.append(StateSpec(
        state_id="settings_main_accessibility_4x_1920x1020",
        group="settings_responsive",
        route="/oreui-settings/accessibility",
        description="Settings Accessibility @ 4x 1920x1020 (480x255 compact 4x layout)",
        viewport=(1920, 1020),
        gui_scale=4,
        in_game=0,
        parent_state="settings_main_accessibility",
        edge_label="viewport:4x_1920x1020",
    ))
    plan.append(StateSpec(
        state_id="ew_general_4x_1920x1020",
        group="edit_world_responsive",
        route="/edit-world/world-2/general",
        description="EditWorld General @ 4x 1920x1020 (480x255 compact 4x layout)",
        viewport=(1920, 1020),
        gui_scale=4,
        in_game=0,
        parent_state="ew_general",
        edge_label="viewport:4x_1920x1020",
    ))

    # Graph Closure Pass A confirmation modals for EditWorld & In-Game Settings
    plan.append(StateSpec(
        state_id="ew_experimental_confirm_modal",
        group="edit_world",
        route="/edit-world/world-2/experimental",
        description="EditWorld Experimental -> Confirm modal (你确定吗？ 取消并返回 依然打开实验性游戏内容)",
        in_game=0,
        actions=[
            {"op": "click_text", "text": "村民交易平衡调整", "exact": True, "min_x": 400, "wait_ms": 320},
            {"op": "park_mouse", "wait_ms": 80},
        ],
        parent_state="ew_experimental",
        edge_label="click:村民交易平衡调整",
    ))
    plan.append(StateSpec(
        state_id="settings_ingame_creative_modal",
        group="settings_ingame",
        route="/oreui-settings/game",
        description="Settings In-Game Game -> Creative Mode Confirm modal (切换到创造模式？ 将默认游戏模式切换为创造模式将永久禁用本世界的成就。)",
        in_game=1,
        actions=[
            {"op": "click_text", "text": "创造", "exact": True, "min_x": 400, "wait_ms": 320},
            {"op": "park_mouse", "wait_ms": 80},
        ],
        parent_state="settings_ingame_game",
        edge_label="click:toggle:创造",
    ))
    plan.append(StateSpec(
        state_id="settings_ingame_cheats_modal",
        group="settings_ingame",
        route="/oreui-settings/game",
        description="Settings In-Game Game -> Activate Cheats Confirm modal (要激活作弊吗？ 继续激活)",
        in_game=1,
        actions=[
            {"op": "scroll_right_bottom", "wait_ms": 220},
            {"op": "click_testid", "testid": "settings-switch-game-activate-cheats", "wait_ms": 320},
            {"op": "park_mouse", "wait_ms": 80},
        ],
        parent_state="settings_ingame_game_cheats_section",
        edge_label="click:settings-switch-game-activate-cheats",
    ))

    return plan


# ---------------------------------------------------------------------------
# G7 Expanded Touch-Mode State Specs (appended cleanly to touch/manifest.json)
# ---------------------------------------------------------------------------
TOUCH_EXPANSION_SPECS: List[StateSpec] = [
    StateSpec(
        state_id="ew_general_delete_modal",
        group="edit_world",
        route="/edit-world/world-2/general",
        description="Touch EditWorld General -> Delete World confirmation modal (删除世界)",
        input_method=1,
        actions=[
            {"op": "click_text", "text": "删除世界", "exact": True, "min_x": 410, "scroll_into_view": True, "wait_ms": 300},
            {"op": "park_mouse", "wait_ms": 80},
        ],
    ),
    StateSpec(
        state_id="ew_multiplayer",
        group="edit_world",
        route="/edit-world/world-2/multiplayer",
        description="Touch EditWorld Multiplayer (nf scrollbar, no PC rail)",
        input_method=1,
    ),
    StateSpec(
        state_id="ew_cheats",
        group="edit_world",
        route="/edit-world/world-2/cheats",
        description="Touch EditWorld Cheats (nf scrollbar, disabled dependent switches)",
        input_method=1,
    ),
    StateSpec(
        state_id="ew_behavior_packs",
        group="edit_world",
        route="/edit-world/world-2/behavior-packs",
        description="Touch EditWorld Behavior Packs (no [ ] tab hints, nf scrollbar)",
        input_method=1,
        actions=[
            {"op": "click_testid", "testid": "tab-active", "wait_ms": 280},
            {"op": "park_mouse", "wait_ms": 80},
        ],
    ),
    StateSpec(
        state_id="settings_main_language",
        group="settings_main",
        route="/oreui-settings/language",
        description="Touch Settings Language (diamond radio list + nf scrollbar)",
        input_method=1,
    ),
    StateSpec(
        state_id="settings_accessibility_reset_modal",
        group="settings_main",
        route="/oreui-settings/accessibility",
        description="Touch Settings Accessibility -> Reset to Default confirmation modal",
        input_method=1,
        actions=[
            {"op": "click_testid", "testid": "settings-panel-button", "scroll_into_view": True, "wait_ms": 300},
            {"op": "park_mouse", "wait_ms": 80},
        ],
    ),
]


def extract_touch_states_incremental(
    browser: Browser,
    *,
    only_new: bool = True,
    state_filter: Optional[set[str]] = None,
) -> Dict[str, Any]:
    """Incrementally add Touch states to `.runtime/closed_loop_oracle/touch/manifest.json` without corrupting existing 10 states."""
    t0 = time.monotonic()
    touch_root = OUT_ROOT / "touch"
    states_dir = touch_root / "states"
    states_dir.mkdir(parents=True, exist_ok=True)
    mpath = touch_root / "manifest.json"

    existing_manifest: Dict[str, Any] = {}
    existing_nodes: List[Dict[str, Any]] = []
    if mpath.is_file():
        existing_manifest = json.loads(mpath.read_text(encoding="utf-8"))
        existing_nodes = list(existing_manifest.get("nodes") or [])

    existing_by_id = {n["state_id"]: n for n in existing_nodes}
    target_specs: List[StateSpec] = []
    for sp in TOUCH_EXPANSION_SPECS:
        if state_filter is not None and sp.state_id not in state_filter:
            continue
        if only_new and sp.state_id in existing_by_id:
            # Verify existing files are intact before skipping
            st_dir = states_dir / sp.state_id
            if (st_dir / "official_full.png").is_file() and (st_dir / "official_base.png").is_file() and (st_dir / "text_nodes.json").is_file():
                continue
        target_specs.append(sp)

    if not target_specs:
        print(f"[touch] All {len(existing_nodes)} Touch states already up-to-date.", flush=True)
        return existing_manifest

    full_page = browser.new_page(viewport={"width": 1260, "height": 720}, device_scale_factor=1)
    base_page = browser.new_page(viewport={"width": 1260, "height": 720}, device_scale_factor=1)
    full_page.add_init_script(FROZEN_MOCK_DATE_INIT_SCRIPT)
    base_page.add_init_script(FROZEN_MOCK_DATE_INIT_SCRIPT)
    full_page.add_init_script(TOUCH_INPUT_INIT_SCRIPT)
    base_page.add_init_script(TOUCH_INPUT_INIT_SCRIPT)
    base_page.add_init_script(HIDE_WEB_GLYPHS)

    new_nodes: List[Dict[str, Any]] = []
    try:
        for idx, spec in enumerate(target_specs, 1):
            st_dir = states_dir / spec.state_id
            st_dir.mkdir(parents=True, exist_ok=True)
            replay_spec_on_page(full_page, spec, animations=0, wait_networkidle=True)
            replay_spec_on_page(base_page, spec, animations=0, wait_networkidle=True)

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

            text_nodes = full_page.evaluate(EXTRACT_TEXT_NODES_JS, spec.gui_scale)
            base_text_nodes = base_page.evaluate(EXTRACT_TEXT_NODES_JS, spec.gui_scale)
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

            node = {
                "state_id": spec.state_id,
                "state_sig": sig,
                "env": "Touch",
                "group": spec.group,
                "description": spec.description,
                "route_requested": spec.route,
                "route_actual": meta["actualRoute"],
                "viewport": list(spec.viewport),
                "gui_scale": spec.gui_scale,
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
            }
            new_nodes.append(node)
            print(
                f"  [touch +{idx:02d}/{len(target_specs)}] {spec.state_id:<36s} "
                f"txt={len(text_nodes):<3d} nf={tver['touch_scrollbar_count']} ms=0 kh=0 parity=OK",
                flush=True,
            )

        # Merge cleanly preserving original order & existing entries
        merged_nodes = list(existing_nodes)
        idx_map = {n["state_id"]: i for i, n in enumerate(merged_nodes)}
        for nn in new_nodes:
            if nn["state_id"] in idx_map:
                merged_nodes[idx_map[nn["state_id"]]] = nn
            else:
                merged_nodes.append(nn)

        manifest = {
            "schema_version": "1.0",
            "bedrock_version": "1.26.71",
            "env": "Touch",
            "viewport": [1260, 720],
            "gui_scale": 2,
            "input_method": 1,
            "focus_input_method": None,
            "locale": "zh_CN",
            "elapsed_seconds": round(float(existing_manifest.get("elapsed_seconds", 0.0)) + (time.monotonic() - t0), 2),
            "stats": {
                "states_captured": len(merged_nodes),
                "all_mouse_scrollbars_zero": all(n["touch_dom_verified"]["mouse_scrollbar_count"] == 0 for n in merged_nodes),
                "all_key_hints_zero": all(n["touch_dom_verified"]["key_hint_count"] == 0 for n in merged_nodes),
                "all_touch_scrollbars_present": all(n["touch_dom_verified"]["touch_scrollbar_count"] >= 1 for n in merged_nodes),
                "all_layout_parity_ok": all(n["layout_parity_ok"] for n in merged_nodes),
            },
            "nodes": merged_nodes,
        }
        mpath.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
        print(f"[touch] Updated {mpath}: total={len(merged_nodes)} (+{len(new_nodes)} new)", flush=True)
        return manifest
    finally:
        for pg in (full_page, base_page):
            try:
                pg.close()
            except Exception:
                pass


# ---------------------------------------------------------------------------
# Twin-Page State Capture (animations=0)
# ---------------------------------------------------------------------------
def replay_spec_on_page(page: Page, spec: StateSpec, animations: int = 0, wait_networkidle: bool = True) -> None:
    vw, vh = spec.viewport
    if page.viewport_size != {"width": vw, "height": vh}:
        page.set_viewport_size({"width": vw, "height": vh})
    url = build_harness_url(
        spec.route,
        gui_scale=spec.gui_scale,
        input_method=spec.input_method,
        in_game=spec.in_game,
        animations=animations,
    )
    page.goto(url, wait_until="domcontentloaded")
    wait_harness_ready(page, expect_scroll_view=True, wait_networkidle=wait_networkidle)
    for act in spec.actions:
        execute_action(page, act)
    if not spec.expect_scroll_view:
        settle_after_action(page, wait_ms=150)


def capture_state_visuals_and_text(
    full_page: Page,
    base_page: Page,
    spec: StateSpec,
    out_dir: Path,
) -> Dict[str, Any]:
    """Capture official_full.png, official_base.png (exact HIDE_WEB_GLYPHS), and text_nodes.json."""
    out_dir.mkdir(parents=True, exist_ok=True)
    replay_spec_on_page(full_page, spec, animations=0, wait_networkidle=True)
    replay_spec_on_page(base_page, spec, animations=0, wait_networkidle=True)

    if not base_page.locator("#ore-audit-no-glyphs").count():
        raise RuntimeError(f"Missing #ore-audit-no-glyphs on base_page for {spec.state_id}")

    meta = full_page.evaluate(READ_ROUTER_AND_SCROLLS_JS)
    text_nodes = full_page.evaluate(EXTRACT_TEXT_NODES_JS, spec.gui_scale)
    base_text_nodes = base_page.evaluate(EXTRACT_TEXT_NODES_JS, spec.gui_scale)

    layout_parity_ok = len(text_nodes) == len(base_text_nodes) and all(
        a["text"] == b["text"] and abs(a["x"] - b["x"]) <= 0.5 and abs(a["y"] - b["y"]) <= 0.5
        for a, b in zip(text_nodes, base_text_nodes)
    )

    full_png = out_dir / "official_full.png"
    base_png = out_dir / "official_base.png"
    full_page.screenshot(path=str(full_png))
    base_page.screenshot(path=str(base_png))

    text_json = out_dir / "text_nodes.json"
    text_json.write_text(json.dumps(text_nodes, ensure_ascii=False, indent=2), encoding="utf-8")

    controls = full_page.evaluate(DISCOVER_CONTROLS_JS, spec.gui_scale)
    sig = compute_state_sig(meta, text_nodes)

    return {
        "state_sig": sig,
        "meta": meta,
        "layout_parity_ok": layout_parity_ok,
        "text_node_count": len(text_nodes),
        "text_nodes": text_nodes,
        "discovered_controls": controls,
        "files": {
            "official_full_png": str(full_png.relative_to(REPO_ROOT)).replace("\\", "/"),
            "official_base_png": str(base_png.relative_to(REPO_ROOT)).replace("\\", "/"),
            "text_nodes_json": str(text_json.relative_to(REPO_ROOT)).replace("\\", "/"),
        },
    }


# ---------------------------------------------------------------------------
# Dedicated Causal Click & WAAPI Animation Probe Pass (animations=1)
# ---------------------------------------------------------------------------
def probe_controls_causal(
    page: Page,
    spec: StateSpec,
    discovered_controls: List[Dict[str, Any]],
    chrome_cache: Dict[Tuple[str, str, str, str], Dict[str, Any]],
    out_dir: Path,
    max_fresh_probes: int = 24,
) -> List[Dict[str, Any]]:
    """Probe key interactive controls with animations=1 and record DOM delta, route_after, & WAAPI anims."""
    results: List[Dict[str, Any]] = []
    fresh_count = 0
    needs_load = True

    for ctrl in discovered_controls:
        region = ctrl["region"]
        has_identity = bool(ctrl["testid"] or ctrl["text"])
        # Route-scoped cache key: never reuse header/drawer/tab causal probes across
        # different source routes (e.g. /play/realms or /play/servers must NEVER inherit
        # /play/all's social drawer or tab navigation targets!).
        can_cache_chrome = (
            has_identity
            and ctrl["kind"] not in ("drawer_trigger", "modal_trigger", "menu_trigger", "tab")
            and (
                region == "header"
                or (region == "sidebar" and ctrl["kind"] == "sidebar_tab" and spec.group != "play")
            )
        )
        cache_key = (spec.group, spec.route, int(spec.input_method), region, ctrl["testid"], ctrl["text"])

        # Reuse cached causal probe ONLY for identical source route & named repeated chrome
        if (not spec.is_chrome_canonical) and can_cache_chrome and cache_key in chrome_cache:
            cached = dict(chrome_cache[cache_key])
            cached["bbox_logical"] = ctrl["bbox_logical"]
            cached["bbox_px"] = ctrl["bbox_px"]
            cached["cached_from_chrome_canonical"] = True
            results.append(cached)
            continue

        if ctrl["disabled"] or fresh_count >= max_fresh_probes:
            results.append({
                "kind": ctrl["kind"],
                "region": region,
                "testid": ctrl["testid"],
                "text": ctrl["text"],
                "disabled": ctrl["disabled"],
                "bbox_logical": ctrl["bbox_logical"],
                "bbox_px": ctrl["bbox_px"],
                "probed": False,
                "skip_reason": "disabled" if ctrl["disabled"] else "max_fresh_probes_cap",
                "dom_changed": False,
                "route_before": spec.route,
                "route_after": spec.route,
                "waapi_anims": [],
            })
            continue

        if needs_load:
            replay_spec_on_page(page, spec, animations=1, wait_networkidle=True)
            needs_load = False

        page.evaluate(INSTALL_WAAPI_HOOK_JS)
        before = page.evaluate(DOM_CAUSAL_SNAPSHOT_JS)
        cx, cy = ctrl["click_point_px"]

        # Execute click and immediately observe newly triggered WAAPI animations over 220ms
        try:
            page.mouse.move(cx, cy)
            page.mouse.down()
            page.mouse.up()
            anim_data = page.evaluate(CAPTURE_WAAPI_WINDOW_JS, 220)
        except Exception as exc:
            anim_data = {"waapi_anims": [], "css_events": [], "click_error": str(exc)}
            needs_load = True

        after = page.evaluate(DOM_CAUSAL_SNAPSHOT_JS)
        before_set = set(before["visLines"])
        after_set = set(after["visLines"])
        new_texts = [t for t in after["visLines"] if t not in before_set][:12]
        removed_texts = [t for t in before["visLines"] if t not in after_set][:12]

        route_changed = before["route"] != after["route"]
        dom_delta = after["domCount"] - before["domCount"]
        dom_changed = (
            route_changed
            or dom_delta != 0
            or before["clsHash"] != after["clsHash"]
            or bool(new_texts)
            or bool(removed_texts)
        )

        entry: Dict[str, Any] = {
            "kind": ctrl["kind"],
            "region": region,
            "testid": ctrl["testid"],
            "text": ctrl["text"],
            "disabled": False,
            "bbox_logical": ctrl["bbox_logical"],
            "bbox_px": ctrl["bbox_px"],
            "probed": True,
            "dom_changed": dom_changed,
            "route_before": before["route"],
            "route_after": after["route"],
            "route_changed": route_changed,
            "dom_count_delta": dom_delta,
            "new_texts": new_texts,
            "removed_texts": removed_texts,
            "waapi_anims": anim_data.get("waapi_anims", []),
            "css_events_count": len(anim_data.get("css_events", [])),
        }
        if "click_error" in anim_data:
            entry["click_error"] = anim_data["click_error"]

        results.append(entry)
        fresh_count += 1

        if spec.is_chrome_canonical and region in ("sidebar", "header"):
            chrome_cache[cache_key] = dict(entry)

        if route_changed or abs(dom_delta) > 4 or new_texts or removed_texts or anim_data.get("waapi_anims"):
            needs_load = True

    causal_path = out_dir / "controls_causal.json"
    causal_path.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
    return results


# ---------------------------------------------------------------------------
# Social Drawer Ground Truth Extractor
# ---------------------------------------------------------------------------
def extract_social_drawer_truth(browser: Browser) -> Dict[str, Any]:
    """Extract exhaustive Social Drawer DOM/CSS geometry, icon assets, L-bar specs, and Tab 2 content."""
    page = browser.new_page(viewport={"width": 1260, "height": 720}, device_scale_factor=1)
    try:
        page.goto(
            build_harness_url("/edit-world/world-2/general", gui_scale=2, input_method=2, in_game=0, animations=0),
            wait_until="domcontentloaded",
        )
        wait_harness_ready(page)

        # Open Social Drawer -> Tab 1 (People)
        page.locator('[data-testid="vanilla-screen-layout-friends-button"]').first.click(timeout=6000)
        settle_after_action(page, wait_ms=350)
        tab1_truth = page.evaluate(SOCIAL_DRAWER_TRUTH_JS, 2)

        # Click Tab 2 (Party) -> inspect active Tab 2 geometry & full content
        page.locator('[data-testid="tab-partyTabLabel"]').first.click(timeout=6000)
        settle_after_action(page, wait_ms=350)
        tab2_truth = page.evaluate(SOCIAL_DRAWER_TRUTH_JS, 2)

        # Switch back to Tab 1 and click first FriendRow trailing ⋮ button -> capture options menu
        page.locator('[data-testid="tab-peopleTabLabel"]').first.click(timeout=6000)
        settle_after_action(page, wait_ms=280)
        page.locator('[data-testid="player-list-item-options-button"]').first.click(timeout=6000)
        settle_after_action(page, wait_ms=320)
        options_menu = page.evaluate(
            """(S) => {
                const header = Array.from(document.querySelectorAll('*')).find(
                    e => e.children.length === 0 && (e.textContent || '').includes('的选项')
                );
                if (!header) return null;
                let modal = header.parentElement;
                for (let i = 0; i < 6 && modal; i++) {
                    const r = modal.getBoundingClientRect();
                    if (r.height > 150 && r.width > 180) break;
                    modal = modal.parentElement;
                }
                const r = modal.getBoundingClientRect();
                const items = Array.from(modal.querySelectorAll('*'))
                    .filter(e => e.children.length === 0 && (e.textContent || '').trim() && e.getBoundingClientRect().width > 0)
                    .map(e => (e.textContent || '').trim());
                return {
                    title: (header.textContent || '').trim(),
                    modal_rect_logical: [r.x / S, r.y / S, r.width / S, r.height / S].map(v => Math.round(v * 1000) / 1000),
                    visible_items: items,
                };
            }""",
            2,
        )

        # Compile concise high-signal ground truth document
        return {
            "source_route": "/edit-world/world-2/general",
            "viewport": [1260, 720],
            "gui_scale": 2,
            "input_method": 2,
            "header_trigger_button": tab1_truth.get("header_trigger_button"),
            "drawer_shell": tab1_truth.get("drawer_shell"),
            "drawer_top_assets": tab1_truth.get("drawer_top_assets"),
            "tabs": {
                "tab_1_people": {
                    "testid": "tab-peopleTabLabel",
                    "selected_snapshot": tab1_truth.get("tab_1_people"),
                    "unselected_snapshot": tab2_truth.get("tab_1_people"),
                },
                "tab_2_party": {
                    "testid": "tab-partyTabLabel",
                    "unselected_snapshot": tab1_truth.get("tab_2_party"),
                    "selected_snapshot": tab2_truth.get("tab_2_party"),
                },
            },
            "section_bars_l_shaped_folder": tab1_truth.get("section_bars"),
            "own_profile_row": tab1_truth.get("own_profile_row"),
            "friend_rows": tab1_truth.get("friend_rows"),
            "friend_options_menu_on_ellipsis_click": options_menu,
            "tab_2_party_content": tab2_truth.get("active_tab_pane"),
        }
    finally:
        page.close()


# ---------------------------------------------------------------------------
# Official Typography Spec Compiler (cross-checked vs oreui/tokens/typography.py)
# ---------------------------------------------------------------------------
FAMILY_TO_OREFONT = {
    "Minecraft Seven v2": "pixel",
    "Minecraft-Seven-v4": "pixel_v4",
    "Minecraft Seven Pixel Perfect": "pixel_perfect",
    "Minecraft Ten v2": "ten",
    "Minecraft Five v3": "heading",
    "Noto Sans": "body",
}


def load_oreui_typography_tokens() -> Dict[str, Dict[str, Any]]:
    """Read-only parse of TYPOGRAPHY dict in oreui/tokens/typography.py without mutating anything."""
    typ_file = REPO_ROOT / "oreui" / "tokens" / "typography.py"
    if not typ_file.is_file():
        return {}
    text = typ_file.read_text(encoding="utf-8")
    # Extract TYPOGRAPHY = { ... } block cleanly via AST-safe evaluation
    m = re.search(r"TYPOGRAPHY\s*=\s*(\{[\s\S]*?\n\})", text)
    if not m:
        return {}
    block = m.group(1)

    class _OreFont:
        pixel = "pixel"
        pixel_v4 = "pixel_v4"
        pixel_perfect = "pixel_perfect"
        ten = "ten"
        heading = "heading"
        body = "body"

    try:
        return eval(block, {"__builtins__": {}, "OreFont": _OreFont}, {})
    except Exception:
        return {}


def compile_typography_specs(
    per_state_text_nodes: Dict[str, List[Dict[str, Any]]],
) -> Dict[str, Any]:
    """Aggregate distinct (font_family, font_size_logical, bold, italic, shadow, color, line_height_logical) specs."""
    oreui_tokens = load_oreui_typography_tokens()

    # Key: (font_family_primary, font_family, font_size_logical, bold, italic, shadow, color, line_height_logical)
    buckets: Dict[Tuple[Any, ...], Dict[str, Any]] = {}
    core_buckets: Dict[Tuple[Any, ...], Dict[str, Any]] = {}
    total_nodes = 0

    for state_id, nodes in per_state_text_nodes.items():
        for n in nodes:
            total_nodes += 1
            fam_full = n["font_family"]
            fam_pri = n["font_family_primary"]
            fs_log = round(float(n["font_size_logical"]), 3)
            lh_log = round(float(n["line_height_logical"]), 3)
            ls_log = round(float(n.get("letter_spacing_logical", 0.0)), 3)
            bold = bool(n["bold"])
            italic = bool(n["italic"])
            shadow = n["shadow"]
            color = n["color"]
            color_hex = n.get("color_hex", "")

            full_key = (fam_full, fs_log, bold, italic, shadow, color, lh_log)
            if full_key not in buckets:
                ore_fam = FAMILY_TO_OREFONT.get(fam_pri, "unknown")
                matched_variants = [
                    vname for vname, spec in oreui_tokens.items()
                    if spec.get("font_family") == ore_fam
                    and abs(float(spec.get("font_size", -1)) - fs_log) <= 0.05
                    and bool(spec.get("bold", False)) == bold
                    and abs(float(spec.get("line_height", -1)) - lh_log) <= 0.55
                ]
                buckets[full_key] = {
                    "font_family": fam_full,
                    "font_family_primary": fam_pri,
                    "ore_font_id": ore_fam,
                    "font_size_logical": fs_log,
                    "rem": round(fs_log / 5.0, 3),
                    "line_height_logical": lh_log,
                    "letter_spacing_logical_samples": set(),
                    "bold": bold,
                    "italic": italic,
                    "shadow": shadow,
                    "has_shadow": shadow not in ("", "none"),
                    "color": color,
                    "color_hex": color_hex,
                    "text_decorations": set(),
                    "occurrence_count": 0,
                    "states": set(),
                    "example_texts": [],
                    "example_testids": set(),
                    "example_selectors": set(),
                    "matched_oreui_variants": sorted(matched_variants),
                }
            b = buckets[full_key]
            b["occurrence_count"] += 1
            b["states"].add(state_id)
            b["letter_spacing_logical_samples"].add(ls_log)
            if n.get("text_decoration"):
                b["text_decorations"].add(n["text_decoration"])
            if n["text"] not in b["example_texts"] and len(b["example_texts"]) < 6:
                b["example_texts"].append(n["text"])
            if n.get("testid") and len(b["example_testids"]) < 8:
                b["example_testids"].add(n["testid"])
            if n.get("selector") and len(b["example_selectors"]) < 6:
                b["example_selectors"].add(n["selector"])

            # Core typography profile (color-agnostic) for 1:1 token variant audit
            core_key = (fam_pri, fs_log, lh_log, bold, italic, shadow not in ("", "none"))
            if core_key not in core_buckets:
                ore_fam = FAMILY_TO_OREFONT.get(fam_pri, "unknown")
                matched_core = [
                    vname for vname, spec in oreui_tokens.items()
                    if spec.get("font_family") == ore_fam
                    and abs(float(spec.get("font_size", -1)) - fs_log) <= 0.05
                    and bool(spec.get("bold", False)) == bold
                    and abs(float(spec.get("line_height", -1)) - lh_log) <= 0.55
                ]
                core_buckets[core_key] = {
                    "font_family_primary": fam_pri,
                    "ore_font_id": ore_fam,
                    "font_size_logical": fs_log,
                    "rem": round(fs_log / 5.0, 3),
                    "line_height_logical": lh_log,
                    "bold": bold,
                    "italic": italic,
                    "has_shadow": shadow not in ("", "none"),
                    "colors_hex": set(),
                    "occurrence_count": 0,
                    "example_texts": [],
                    "matched_oreui_variants": sorted(matched_core),
                }
            cb = core_buckets[core_key]
            cb["occurrence_count"] += 1
            cb["colors_hex"].add(color_hex or color)
            if n["text"] not in cb["example_texts"] and len(cb["example_texts"]) < 6:
                cb["example_texts"].append(n["text"])

    specs_list = []
    for b in sorted(buckets.values(), key=lambda x: (-x["occurrence_count"], x["font_family_primary"], -x["font_size_logical"])):
        specs_list.append({
            "font_family": b["font_family"],
            "font_family_primary": b["font_family_primary"],
            "ore_font_id": b["ore_font_id"],
            "font_size_logical": b["font_size_logical"],
            "rem": b["rem"],
            "line_height_logical": b["line_height_logical"],
            "letter_spacing_logical_samples": sorted(b["letter_spacing_logical_samples"]),
            "bold": b["bold"],
            "italic": b["italic"],
            "shadow": b["shadow"],
            "has_shadow": b["has_shadow"],
            "color": b["color"],
            "color_hex": b["color_hex"],
            "text_decorations": sorted(b["text_decorations"]),
            "occurrence_count": b["occurrence_count"],
            "states_seen_count": len(b["states"]),
            "states_sample": sorted(b["states"])[:6],
            "example_texts": b["example_texts"],
            "example_testids": sorted(b["example_testids"]),
            "example_selectors": sorted(b["example_selectors"]),
            "matched_oreui_variants": b["matched_oreui_variants"],
        })

    core_list = []
    unmatched_core = []
    for cb in sorted(core_buckets.values(), key=lambda x: (-x["occurrence_count"], x["font_family_primary"], -x["font_size_logical"])):
        row = {
            "font_family_primary": cb["font_family_primary"],
            "ore_font_id": cb["ore_font_id"],
            "font_size_logical": cb["font_size_logical"],
            "rem": cb["rem"],
            "line_height_logical": cb["line_height_logical"],
            "bold": cb["bold"],
            "italic": cb["italic"],
            "has_shadow": cb["has_shadow"],
            "colors_hex": sorted(cb["colors_hex"]),
            "occurrence_count": cb["occurrence_count"],
            "example_texts": cb["example_texts"],
            "matched_oreui_variants": cb["matched_oreui_variants"],
        }
        core_list.append(row)
        if not cb["matched_oreui_variants"]:
            unmatched_core.append(row)

    return {
        "total_text_leaves_analyzed": total_nodes,
        "total_states_analyzed": len(per_state_text_nodes),
        "distinct_full_specs_count": len(specs_list),
        "distinct_core_profiles_count": len(core_list),
        "unmatched_core_profiles_count": len(unmatched_core),
        "oreui_typography_tokens_loaded": sorted(oreui_tokens.keys()),
        "unmatched_core_profiles": unmatched_core,
        "core_profiles": core_list,
        "specs": specs_list,
    }


# ---------------------------------------------------------------------------
# Main Orchestrator
# ---------------------------------------------------------------------------
def _launch_browser(p) -> Browser:
    try:
        return p.chromium.launch(channel="msedge", headless=True)
    except Exception:
        return p.chromium.launch(headless=True)


def run_extraction(
    skip_causal: bool = False,
    only_new: bool = False,
    state_filter: Optional[set[str]] = None,
    include_touch: bool = False,
    only_touch: bool = False,
) -> Dict[str, Any]:
    t0 = time.monotonic()
    OUT_ROOT.mkdir(parents=True, exist_ok=True)
    manifest_path = OUT_ROOT / "graph_manifest.json"
    existing_manifest: Optional[Dict[str, Any]] = None
    incremental = bool((only_new or state_filter is not None or only_touch) and manifest_path.is_file())
    if incremental:
        existing_manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        STATES_DIR.mkdir(parents=True, exist_ok=True)
    else:
        if STATES_DIR.exists():
            shutil.rmtree(STATES_DIR, ignore_errors=True)
        STATES_DIR.mkdir(parents=True, exist_ok=True)

    with EphemeralHarnessServer() as srv:
        with sync_playwright() as p:
            browser = _launch_browser(p)
            full_page = browser.new_page(device_scale_factor=1)
            base_page = browser.new_page(device_scale_factor=1)
            full_page.add_init_script(FROZEN_MOCK_DATE_INIT_SCRIPT)
            base_page.add_init_script(FROZEN_MOCK_DATE_INIT_SCRIPT)
            base_page.add_init_script(HIDE_WEB_GLYPHS)
            causal_page = browser.new_page(device_scale_factor=1)
            causal_page.add_init_script(FROZEN_MOCK_DATE_INIT_SCRIPT)
            try:
                if only_touch:
                    return extract_touch_states_incremental(
                        browser, only_new=only_new, state_filter=state_filter
                    )

                # 1. Reuse discovered Settings sidebar tabs in incremental mode, or crawl freshly on full runs
                if incremental and existing_manifest and existing_manifest.get("discovered_settings_sidebars"):
                    dsb = existing_manifest["discovered_settings_sidebars"]
                    settings_main_tabs = list(dsb.get("main_menu_inGame_0") or [])
                    settings_ingame_tabs = list(dsb.get("in_game_inGame_1") or [])
                    print(
                        f"[discover] Reusing {len(settings_main_tabs)} main + {len(settings_ingame_tabs)} in-game "
                        f"Settings tabs from existing graph_manifest.json",
                        flush=True,
                    )
                else:
                    print("[discover] Crawling Settings sidebar tabs (inGame=0 & inGame=1)...", flush=True)
                    settings_main_tabs = discover_settings_sidebar_tabs(browser, in_game=0)
                    settings_ingame_tabs = discover_settings_sidebar_tabs(browser, in_game=1)
                    print(
                        f"[discover] Settings main tabs ({len(settings_main_tabs)}): {[t['tab'] for t in settings_main_tabs]}",
                        flush=True,
                    )
                    print(
                        f"[discover] Settings in-game tabs ({len(settings_ingame_tabs)}): {[t['tab'] for t in settings_ingame_tabs]}",
                        flush=True,
                    )

                # 2. Build Checkpoint A directed state plan
                plan = build_state_plan(settings_main_tabs, settings_ingame_tabs)

                # Seed preserved state in incremental mode so existing 51 PC states are NEVER modified or deleted!
                visited_sigs: Dict[str, str] = {}
                nodes: List[Dict[str, Any]] = []
                edges: List[Dict[str, Any]] = []
                per_state_texts: Dict[str, List[Dict[str, Any]]] = {}
                chrome_causal_cache: Dict[Tuple[str, str, str, str], Dict[str, Any]] = {}
                waapi_summary: Dict[str, Dict[str, Any]] = {}
                layout_parity_failures: List[str] = []
                existing_node_ids: set[str] = set()
                existing_dedup_ids: set[str] = set()

                if incremental and existing_manifest is not None:
                    for n in existing_manifest.get("nodes") or []:
                        sid = n["state_id"]
                        if state_filter is not None and sid in state_filter:
                            continue  # Will be refreshed in place
                        nodes.append(n)
                        existing_node_ids.add(sid)
                        visited_sigs[n["state_sig"]] = sid
                        tpath = REPO_ROOT / n["files"]["text_nodes_json"]
                        if tpath.is_file():
                            per_state_texts[sid] = json.loads(tpath.read_text(encoding="utf-8"))
                        if not n.get("layout_parity_ok", True):
                            layout_parity_failures.append(sid)
                    for e in existing_manifest.get("edges") or []:
                        if state_filter is not None and (e.get("to") in state_filter or e.get("requested_state_id") in state_filter):
                            continue
                        edges.append(e)
                        if e.get("deduplicated_cycle") and e.get("requested_state_id"):
                            existing_dedup_ids.add(e["requested_state_id"])
                    for a in existing_manifest.get("waapi_animations_observed") or []:
                        akey = f"{a['type']}|{a['name']}|{a['duration_ms']}|{a['easing']}|{','.join(a['properties'])}"
                        waapi_summary[akey] = dict(a)

                # Filter plan to only target specs
                target_plan: List[StateSpec] = []
                for spec in plan:
                    if state_filter is not None:
                        if spec.state_id not in state_filter:
                            continue
                    elif only_new:
                        if spec.state_id in existing_node_ids or spec.state_id in existing_dedup_ids:
                            continue
                    target_plan.append(spec)

                print(
                    f"[plan] Total planned={len(plan)} | existing_preserved={len(existing_node_ids)} | "
                    f"extracting={len(target_plan)} PC states",
                    flush=True,
                )

                for idx, spec in enumerate(target_plan, 1):
                    st_t0 = time.monotonic()
                    state_dir = STATES_DIR / spec.state_id
                    cap = capture_state_visuals_and_text(full_page, base_page, spec, state_dir)
                    sig = cap["state_sig"]

                    if not cap["layout_parity_ok"]:
                        layout_parity_failures.append(spec.state_id)

                    dedup_target = visited_sigs.get(sig)
                    if dedup_target is not None:
                        shutil.rmtree(state_dir, ignore_errors=True)
                        edges.append({
                            "from": spec.parent_state,
                            "to": dedup_target,
                            "requested_state_id": spec.state_id,
                            "action": spec.edge_label,
                            "deduplicated_cycle": True,
                            "state_sig": sig,
                        })
                        print(
                            f"  [{idx:02d}/{len(target_plan)}] {spec.state_id} -> DEDUP to {dedup_target} (sig={sig})",
                            flush=True,
                        )
                        continue

                    visited_sigs[sig] = spec.state_id
                    per_state_texts[spec.state_id] = cap["text_nodes"]

                    if skip_causal:
                        causal_rows: List[Dict[str, Any]] = []
                        (state_dir / "controls_causal.json").write_text("[]", encoding="utf-8")
                    else:
                        causal_rows = probe_controls_causal(
                            causal_page,
                            spec,
                            cap["discovered_controls"],
                            chrome_causal_cache,
                            state_dir,
                            max_fresh_probes=28 if spec.is_chrome_canonical else 16,
                        )

                    # Aggregate WAAPI animations observed across controls
                    for row in causal_rows:
                        for anim in row.get("waapi_anims", []):
                            akey = f"{anim['type']}|{anim['name']}|{anim['duration_ms']}|{anim['easing']}|{','.join(anim['properties'])}"
                            if akey not in waapi_summary:
                                waapi_summary[akey] = {
                                    **anim,
                                    "observed_count": 0,
                                    "example_triggers": [],
                                }
                            waapi_summary[akey]["observed_count"] += 1
                            trig = f"{spec.state_id}:{row.get('testid') or row.get('text')}"
                            if trig not in waapi_summary[akey]["example_triggers"] and len(waapi_summary[akey]["example_triggers"]) < 6:
                                waapi_summary[akey]["example_triggers"].append(trig)

                    node = {
                        "state_id": spec.state_id,
                        "state_sig": sig,
                        "group": spec.group,
                        "description": spec.description,
                        "route_requested": spec.route,
                        "route_actual": cap["meta"]["actualRoute"],
                        "viewport": list(spec.viewport),
                        "gui_scale": spec.gui_scale,
                        "input_method": spec.input_method,
                        "in_game": spec.in_game,
                        "actions": spec.actions,
                        "layout_parity_ok": cap["layout_parity_ok"],
                        "text_node_count": cap["text_node_count"],
                        "controls_discovered": len(cap["discovered_controls"]),
                        "controls_probed": sum(1 for r in causal_rows if r.get("probed")),
                        "controls_dom_changed": sum(1 for r in causal_rows if r.get("dom_changed")),
                        "waapi_anims_triggered": sum(len(r.get("waapi_anims", [])) for r in causal_rows),
                        "files": {
                            **cap["files"],
                            "controls_causal_json": str((state_dir / "controls_causal.json").relative_to(REPO_ROOT)).replace("\\", "/"),
                        },
                    }
                    nodes.append(node)
                    if spec.parent_state:
                        edges.append({
                            "from": spec.parent_state,
                            "to": spec.state_id,
                            "action": spec.edge_label,
                            "deduplicated_cycle": False,
                            "state_sig": sig,
                        })

                    dt = time.monotonic() - st_t0
                    print(
                        f"  [{idx:02d}/{len(target_plan)}] {spec.state_id:<42s} sig={sig[:10]} "
                        f"txt={node['text_node_count']:<3d} ctrl={node['controls_probed']}/{node['controls_discovered']:<2d} "
                        f"anim={node['waapi_anims_triggered']:<2d} ({dt:.1f}s)",
                        flush=True,
                    )

                # 3. Dedicated Social Drawer Ground Truth Extraction (skip regenerating in incremental mode if intact)
                social_path = OUT_ROOT / "social_drawer_truth.json"
                if not (incremental and social_path.is_file()):
                    print("[social] Extracting dedicated social_drawer_truth.json...", flush=True)
                    social_truth = extract_social_drawer_truth(browser)
                    social_path.write_text(json.dumps(social_truth, ensure_ascii=False, indent=2, allow_nan=False), encoding="utf-8")

                # 4. Compile Typography Specs across ALL states (preserved + newly captured)
                print(f"[typography] Compiling typography_specs.json across {len(per_state_texts)} states...", flush=True)
                typo_specs = compile_typography_specs(per_state_texts)
                typo_path = OUT_ROOT / "typography_specs.json"
                typo_path.write_text(json.dumps(typo_specs, ensure_ascii=False, indent=2, allow_nan=False), encoding="utf-8")

                # 5. Write Graph Manifest (100% schema-compatible with tools/verify_closed_loop.py)
                elapsed = round(time.monotonic() - t0, 2)
                prev_elapsed = float(existing_manifest.get("elapsed_seconds", 0.0)) if (incremental and existing_manifest) else 0.0
                manifest = {
                    "schema_version": "1.0",
                    "bedrock_version": "1.26.71",
                    "checkpoint": "A",
                    "harness_base": f"http://{HARNESS_HOST}:{HARNESS_PORT}",
                    "primary_viewport": [1260, 720],
                    "primary_gui_scale": 2,
                    "primary_input_method": 2,
                    "locale": "zh_CN",
                    "elapsed_seconds": round(prev_elapsed + elapsed, 2),
                    "stats": {
                        "planned_states": len(plan),
                        "unique_states_captured": len(nodes),
                        "deduplicated_cycles": sum(1 for e in edges if e.get("deduplicated_cycle")),
                        "total_edges": len(edges),
                        "layout_parity_failures": layout_parity_failures,
                        "total_text_leaves": typo_specs["total_text_leaves_analyzed"],
                        "distinct_typography_full_specs": typo_specs["distinct_full_specs_count"],
                        "distinct_typography_core_profiles": typo_specs["distinct_core_profiles_count"],
                        "unique_waapi_animations": len(waapi_summary),
                    },
                    "discovered_settings_sidebars": {
                        "main_menu_inGame_0": settings_main_tabs,
                        "in_game_inGame_1": settings_ingame_tabs,
                    },
                    "waapi_animations_observed": sorted(
                        waapi_summary.values(), key=lambda a: (-a["observed_count"], a["name"])
                    ),
                    "artifacts": {
                        "graph_manifest": str((OUT_ROOT / "graph_manifest.json").relative_to(REPO_ROOT)).replace("\\", "/"),
                        "typography_specs": str(typo_path.relative_to(REPO_ROOT)).replace("\\", "/"),
                        "social_drawer_truth": str(social_path.relative_to(REPO_ROOT)).replace("\\", "/"),
                    },
                    "nodes": nodes,
                    "edges": edges,
                }
                manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
                print(
                    f"[done] PC graph_manifest.json now has {len(nodes)} unique states "
                    f"({manifest['stats']['deduplicated_cycles']} deduped) -> {OUT_ROOT}",
                    flush=True,
                )

                # 6. Optional Touch state expansion (preserves existing 10 Touch states cleanly!)
                if include_touch:
                    extract_touch_states_incremental(
                        browser, only_new=only_new, state_filter=state_filter
                    )

                return manifest
            finally:
                for pg in (full_page, base_page, causal_page):
                    try:
                        pg.close()
                    except Exception:
                        pass
                browser.close()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--skip-causal", action="store_true", help="Skip animations=1 causal click probes (debug only)")
    parser.add_argument(
        "--only-new",
        action="store_true",
        help="Incremental mode: preserve existing graph_manifest.json / touch/manifest.json states and extract ONLY new states.",
    )
    parser.add_argument(
        "--states",
        default="",
        help="Comma-separated list of exact state_ids to extract/refresh without touching other existing states.",
    )
    parser.add_argument(
        "--include-touch",
        action="store_true",
        help="Also incrementally extract any new Touch states into touch/manifest.json.",
    )
    parser.add_argument(
        "--only-touch",
        action="store_true",
        help="Only run Touch state incremental extraction (leaves PC graph_manifest.json untouched).",
    )
    args = parser.parse_args()
    st_filter = {s.strip() for s in args.states.split(",") if s.strip()} if args.states else None
    run_extraction(
        skip_causal=args.skip_causal,
        only_new=args.only_new,
        state_filter=st_filter,
        include_touch=args.include_touch,
        only_touch=args.only_touch,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
