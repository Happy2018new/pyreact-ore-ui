"""Discover live controls and capture selected interactions from the official Web harness."""

from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from pathlib import Path

from playwright.sync_api import TimeoutError as PlaywrightTimeoutError
from playwright.sync_api import sync_playwright

if __package__:
    from . import extract_checkpoint_a_oracle as oracle
    from . import extract_hover_and_anim_masks as masks
    from .interaction_trace import expected_states
else:
    import extract_checkpoint_a_oracle as oracle
    import extract_hover_and_anim_masks as masks
    from interaction_trace import expected_states


# The existing oracle's DISCOVER_CONTROLS_JS drops obscured nodes and merges
# approximate rectangles. Here each DOM owner needs a record, including misses.
_DISCOVER = r"""() => {
    const selector = [
        '[data-focusable-id]', '[tabindex]', 'button', 'input', 'textarea', 'select',
        'a[href]', '[onclick]', '[role="button"]', '[role="tab"]', '[role="slider"]',
        '[role="checkbox"]', '[role="switch"]', '[role="radio"]', '[role="link"]',
        '[role="combobox"]', '[role="option"]', '[role="menuitem"]'
    ].join(',');
    const owners = new Set(document.querySelectorAll(selector));
    function owner(el) {
        for (let p = el; p; p = p.parentElement) {
            if (owners.has(p)) return p;
        }
        return null;
    }
    // Custom controls can have neither a native role nor a focusable id.
    for (const el of document.querySelectorAll('[data-testid], [class*="-interactive"]')) {
        if (owner(el) || el.querySelector(selector)) continue;
        const cursor = getComputedStyle(el).cursor;
        if (cursor === 'pointer' || cursor === 'not-allowed') owners.add(el);
    }

    function geometry(el) {
        const box = el.getBoundingClientRect();
        const bbox_phys = [box.left, box.top, box.width, box.height];
        let left = Math.max(0, box.left), right = Math.min(innerWidth, box.right);
        let top = Math.max(0, box.top), bottom = Math.min(innerHeight, box.bottom);
        let blocked_reason = '';
        for (let p = el; p; p = p.parentElement) {
            const cs = getComputedStyle(p);
            if (cs.display === 'none' || cs.visibility !== 'visible' || Number(cs.opacity) === 0) {
                blocked_reason = 'hidden';
            }
            if (p === el) continue;
            const r = p.getBoundingClientRect();
            if (cs.overflowX !== 'visible') {
                left = Math.max(left, r.left + p.clientLeft);
                right = Math.min(right, r.left + p.clientLeft + p.clientWidth);
            }
            if (cs.overflowY !== 'visible') {
                top = Math.max(top, r.top + p.clientTop);
                bottom = Math.min(bottom, r.top + p.clientTop + p.clientHeight);
            }
        }
        // Round each edge independently. Never scale a fractional DOM rect.
        const x = Math.round(left), y = Math.round(top);
        const w = Math.max(0, Math.round(right) - x), h = Math.max(0, Math.round(bottom) - y);
        if (!w || !h) blocked_reason ||= 'clipped_or_offscreen';
        let pointer_xy_phys = null;
        if (!blocked_reason) {
            // A nested button can cover the centre of its parent.
            for (const [fx, fy] of [[.5,.5], [.12,.5], [.88,.5], [.5,.12], [.5,.88]]) {
                const px = x + Math.floor(w * fx), py = y + Math.floor(h * fy);
                if (owner(document.elementFromPoint(px, py)) === el) {
                    pointer_xy_phys = [px, py];
                    break;
                }
            }
            if (!pointer_xy_phys) blocked_reason = 'no_hit';
        }
        return {bbox_phys, roi_phys:[x,y,w,h], pointer_xy_phys, blocked_reason,
                interactive:!!pointer_xy_phys};
    }

    function describe(el) {
        const cs = getComputedStyle(el);
        const classes = new Set();
        const owned_targets = [];
        let testid = el.dataset.testid || '';
        // Assign each paint layer to its closest interactive owner. In
        // particular a row must not inherit the variant of a button inside it.
        for (const child of [el, ...el.querySelectorAll('[class], [data-testid]')]) {
            if (owner(child) !== el) continue;
            testid ||= child.dataset.testid || '';
            if (child !== el && child.dataset.testid) {
                const r = child.getBoundingClientRect();
                owned_targets.push({testid:child.dataset.testid, bbox_phys:[r.x, r.y, r.width, r.height]});
            }
            for (const cls of child.classList) classes.add(cls);
        }
        const tokens = [...classes].map(c => c.match(
            /^([a-zA-Z0-9_]+)-([\w-]+?)-(background|text|shadow|border|bevel|specular|outline|highlight)(?:-(interactive|select|disable|hover|pressed))?$/
        )).filter(Boolean);
        const primary = tokens.find(t => t[3] === 'background' && t[4] === 'interactive')
            || tokens.find(t => t[4] === 'interactive' && t[3] !== 'outline')
            || tokens.find(t => t[3] === 'background') || tokens[0];
        const parts = [...new Set(tokens.map(t => t[3]))].sort();
        const role = el.getAttribute('role') || '';
        const tag = el.tagName.toLowerCase();
        const named = testid.match(/(?:^|[-_])(switch|slider|checkbox|radio|toggle|tab|button|pressable|link)(?:[-_]|$)/i);
        const kind = role || (named && named[1].toLowerCase())
            || (tag === 'input' ? el.type : tag === 'textarea' ? 'textbox' : 'pressable');
        const ancestor_testids = [];
        for (let p = el.parentElement; p; p = p.parentElement) {
            if (p.dataset.testid) ancestor_testids.push(p.dataset.testid);
        }
        const hasInteractiveSurface = tokens.some(
            t => (t[4] === 'interactive' && t[3] !== 'outline') || t[4] === 'select'
        );
        const geo = geometry(el);
        const isStaticFocusWrapper = (
            tag === 'div' && !role && !testid && !hasInteractiveSurface
            && !el.hasAttribute('onclick') && !el.closest('button,a,input,textarea,select')
        );
        if (geo.interactive && isStaticFocusWrapper) {
            geo.interactive = false;
            geo.blocked_reason = 'static_focus_wrapper';
        }
        return {
            ...geo, testid, kind, tag, role, ancestor_testids, owned_targets,
            native_bridge:!!el.closest('#oreui-native-jsonui-bridge-overlay'),
            focusable_id:el.dataset.focusableId || '', cursor:cs.cursor,
            text:(el.innerText || el.value || el.getAttribute('aria-label') || '').trim().replace(/\s+/g, ' ').slice(0,120),
            disabled:!!el.disabled || el.getAttribute('aria-disabled') === 'true'
                || el.classList.contains('disabled') || cs.cursor === 'not-allowed',
            selected:el.classList.contains('selected') || el.getAttribute('aria-selected') === 'true',
            pressed:el.classList.contains('pressed') || el.getAttribute('aria-pressed') === 'true',
            theme:primary?.[1] || '', variant:primary?.[2] || '',
            reflection:parts.filter(v => v === 'bevel' || v === 'specular').join('+'),
            parts, visual_classes:tokens.map(t => t[0]),
            style:{background:cs.backgroundColor, border:cs.border, padding:cs.padding, radius:cs.borderRadius}
        };
    }
    return Array.from(owners, describe);
}"""


def _replay(page, spec, node, *, wait_networkidle):
    oracle.replay_spec_on_page(page, spec, wait_networkidle=wait_networkidle)
    masks.park_mouse(page, spec.viewport)
    if spec.actions and page.evaluate("""() => Array.from(document.querySelectorAll('[data-testid="scroll-view"]')).some(
        sv => sv.scrollHeight > Math.ceil(sv.getBoundingClientRect().height)
    )"""):
        # Official Bedrock 1.26.71 `Yp` polls dynamic scrollHeight increases on a 1000ms setInterval.
        page.wait_for_timeout(760)
    # Finish finite mount-time CSS one-shot animations (e.g. 500ms icon highlight glint)
    # so default/hover snapshots match settled official_base.png deterministically.
    page.evaluate("""() => {
        for (const a of document.getAnimations()) {
            try {
                const it = a.effect && a.effect.getTiming && a.effect.getTiming().iterations;
                if (it !== Infinity) a.finish();
            } catch (e) {}
        }
    }""")
    glyph_styles = page.locator("#ore-audit-no-glyphs").count()
    if glyph_styles != 1:
        raise RuntimeError("Missing official Web glyph suppression")
    meta = page.evaluate(oracle.READ_ROUTER_AND_SCROLLS_JS)
    actual = meta["actualRoute"]
    if node.get("route_actual") and actual != node["route_actual"]:
        raise RuntimeError(f"Expected route {node['route_actual']!r}, got {actual!r}")

    # A graph signature encodes geometry and input mode. Cross-profile probes
    # can check the resulting route but must not compare against a different layout.
    same_profile = (
        node.get("viewport") == list(spec.viewport)
        and node.get("gui_scale") == spec.gui_scale
        and node.get("input_method") == spec.input_method
    )
    if not same_profile or not node.get("state_sig"):
        return actual, None
    texts = page.evaluate(oracle.EXTRACT_TEXT_NODES_JS, spec.gui_scale)
    if node.get("env") == "Touch":
        # The Touch manifest uses its own compact text-and-route signature.
        payload = {
            "env": "Touch", "route": actual,
            "texts": [[t["text"], round(t["x"]), round(t["y"])] for t in texts],
        }
        raw = json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
        signature = hashlib.sha256(raw.encode("utf-8")).hexdigest()[:20]
    else:
        # The graph was signed before the glyph-hiding style was injected.
        meta["domCount"] -= glyph_styles
        signature = oracle.compute_state_sig(meta, texts)
    if signature != node["state_sig"]:
        raise RuntimeError(f"Expected graph state {node['state_sig']}, got {signature} at {actual!r}")
    return actual, signature


def _discover(page, spec, node):
    try:
        actual, signature = _replay(page, spec, node, wait_networkidle=False)
    except (RuntimeError, PlaywrightTimeoutError):
        # Replay the whole route rather than repeating a possibly applied action.
        actual, signature = _replay(page, spec, node, wait_networkidle=True)
    screen = re.sub(r"[^A-Za-z0-9_-]", "_", spec.state_id)
    counts = Counter()
    rows = page.evaluate(_DISCOVER)
    for row in rows:
        name = re.sub(r"[^A-Za-z0-9_-]", "_", row["testid"] or row["kind"])[:64]
        counts[name] += 1
        row.update(
            control_id=f"{screen}__{name}__{counts[name]:02d}",
            screen_id=spec.state_id, route=spec.route, in_game=spec.in_game,
            route_actual=actual, verified_state_sig=signature,
            viewport=list(spec.viewport), gui_scale=spec.gui_scale, input_method=spec.input_method,
            bbox_logical=masks.rect_phys_to_logical(row["bbox_phys"], spec.gui_scale),
            source="official_web_dom", states={},
        )
        # cohtml_mock_engine.js injects HTML navigation for native JSON UI.
        # Keep it in discovery, but never use this mock as an official reference.
        if row.pop("native_bridge"):
            row.update(source="harness_native_bridge", interactive=False,
                       blocked_reason="external_legacy_bridge")
        row["expected_states"] = expected_states(row)
    return rows


def _capture(page, row, target):
    target.mkdir(parents=True, exist_ok=True)
    x, y = row["pointer_xy_phys"]
    clip = dict(zip(("x", "y", "width", "height"), row["roi_phys"]))
    colors = {}

    def snapshot(state):
        page.evaluate("""() => {
            for (const a of document.getAnimations()) {
                try {
                    const it = a.effect && a.effect.getTiming && a.effect.getTiming().iterations;
                    if (it !== Infinity) {
                        a.finish();
                    } else {
                        a.pause();
                        a.currentTime = 0;
                    }
                } catch (e) {}
            }
        }""")
        path = target / f"{state}.png"
        colors[state] = masks._probe_text_color_at_point(page, (x, y))
        page.screenshot(path=str(path), clip=clip)
        row["states"][state] = str(path)

    snapshot("default")
    if row["input_method"] == 1:
        session = page.context.new_cdp_session(page)
        session.send("Input.dispatchTouchEvent", {"type": "touchStart", "touchPoints": [{"id": 1, "x": x, "y": y}]})
        try:
            oracle.settle_after_action(page, wait_ms=300)
            snapshot("pressed")
        finally:
            session.send("Input.dispatchTouchEvent", {"type": "touchCancel", "touchPoints": []})
            session.detach()
    else:
        page.mouse.move(x, y)
        oracle.settle_after_action(page, wait_ms=120)
        snapshot("hover")
        page.mouse.down()
        try:
            oracle.settle_after_action(page, wait_ms=120)
            snapshot("pressed")
        finally:
            masks.park_mouse(page, row["viewport"], wait_ms=0)
            page.mouse.up()
    row["text_colors"] = masks._format_text_colors_meta(colors)


def _scan_page(browser, spec, node, output_dir, choose):
    page = masks.make_notext_page(browser, spec.viewport, touch=spec.input_method == 1)
    try:
        rows = _discover(page, spec, node)
        first = True
        for row in rows:
            if not choose(row):
                continue
            if not row["interactive"]:
                row["error"] = row["blocked_reason"]
                continue
            try:
                # Pressing a control can change the page before mouse-up.
                # Rebuild from the same graph node and verify the target.
                if not first:
                    fresh = {r["control_id"]: r for r in _discover(page, spec, node)}
                    current = fresh.get(row["control_id"])
                    keys = ("text", "variant", "roi_phys", "pointer_xy_phys", "disabled", "selected", "pressed")
                    if not current or any(current[k] != row[k] for k in keys):
                        raise RuntimeError("Control changed during graph replay")
                first = False
                _capture(page, row, output_dir / row["control_id"])
            except Exception as exc:
                row["error"] = str(exc)
        return rows
    finally:
        page.close()


def scan(nodes, *, viewport, gui_scale, touch, output_dir, capture_query=None, page_errors=None):
    """Return all discovered instances, with absolute image paths for selected ones.

    capture_query accepts a row predicate or a case-insensitive regular expression.
    None means discovery only. Pass a list for page_errors to continue on failed routes.
    """
    if callable(capture_query):
        choose = capture_query
    else:
        pattern = re.compile(capture_query, re.I) if capture_query is not None else None

        def choose(row):
            fields = ("control_id", "testid", "kind", "variant", "text")
            return pattern is not None and any(pattern.search(row[k]) for k in fields)

    im = 1 if touch else 2
    target = Path(output_dir).resolve() / f"{viewport[0]}x{viewport[1]}_{gui_scale}x_im{im}"
    rows = []
    with oracle.EphemeralHarnessServer(), sync_playwright() as pw:
        browser = masks.launch_browser(pw)
        try:
            for node in nodes:
                try:
                    spec = oracle.StateSpec(
                        state_id=node["state_id"], group=node.get("group", ""),
                        route=node.get("route_requested") or node["route"],
                        description=node.get("description", ""), viewport=tuple(viewport),
                        gui_scale=gui_scale, input_method=im, in_game=node.get("in_game", 0),
                        actions=node.get("actions") or [],
                    )
                    rows.extend(_scan_page(browser, spec, node, target, choose))
                except Exception as exc:
                    if page_errors is None:
                        raise
                    page_errors.append({"screen_id": node.get("state_id", ""), "error": str(exc)})
        finally:
            browser.close()
    return rows
