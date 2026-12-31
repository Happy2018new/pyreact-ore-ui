# -*- coding: utf-8 -*-
"""Unified Bedrock 1.26.71 Cubic-Bezier & Direct-Native-Mutation Motion Engine (Python 2.7).

Implements Stage C of `docs/STEP7_HEADLESS_EXECUTION_PLAN.md` §6:
  - Exact CSS `cubic-bezier(x1, y1, x2, y2)` solver (Newton-Raphson + bisection) matching
    Blink/Chromium `UnitBezier` and `.runtime/official_animation_specs.json`.
  - Exact CSS `step-start` (`steps(1, start)`) keyframe evaluator for `OreSwitch` 250ms
    stretch-bounce (`0% -> 25% -> 50% -> 75% -> 100%`) and `OreHighlightIcon` `500ms steps(8)`.
  - **Direct Native Mutation** (`on_frame=...`): intermediate 60fps animation ticks mutate
    mounted native controls (`SetPosition`/`SetSize`/`SetAlpha`/`SetSpriteUV`) directly and
    mark `host._commit_native_dirty = True` WITHOUT calling React `set_state` or full-tree
    `layout_tree()`! React only re-renders on mount/unmount boundaries (`rerender_on_end`).
  - Driven by PyreactMC's native `use_animation_frame(cb, active=...)`: `O(0)` idle cost,
    automatic unmount cleanup (`0` leaks), deterministic `_vclock` in headless mode, and
    instant `0ms` snap whenever `are_animations_enabled()` is `False`.
"""

import time

from .metrics import are_animations_enabled
from .pyreact_bridge import get_pyreact, is_runtime_event_ready

# Official Bedrock 1.26.71 timing & easing constants (`.runtime/official_animation_specs.json`)
LINEAR = None
EASE = (0.25, 0.1, 0.25, 1.0)
EASE_IN_OUT = (0.42, 0.0, 0.58, 1.0)
EASE_OUT = (0.0, 0.0, 0.58, 1.0)
SLIDER_SPRING = (0.39, 1.34, 0.66, 1.02)
ACCORDION_SPRING = (0.34, 1.56, 0.64, 1.0)

SWITCH_DURATION_MS = 250.0
SLIDER_DURATION_MS = 300.0
DRAWER_DURATION_MS = 275.0
ACCORDION_EXPAND_MS = 225.0
ACCORDION_COLLAPSE_MS = 100.0
TOAST_IN_MS = 500.0
TOAST_OUT_MS = 400.0
TOAST_DURATION_MS = TOAST_IN_MS
SNACKBAR_IN_MS = 200.0
SNACKBAR_OUT_MS = 150.0
SNACKBAR_DURATION_MS = SNACKBAR_IN_MS
SCREEN_SLIDE_DURATION_MS = 400.0
SCREEN_FADE_DURATION_MS = 400.0
TOOLTIP_POP_MS = 200.0
HARDCORE_PULSE_MS = 800.0
ICON_GLINT_DURATION_MS = 500.0
SHAKE_DURATION_MS = 200.0
SCROLLBAR_FADE_MS = 2000.0
SCROLL_FADEIN_MS = 500.0
KEYBIND_CHEVRON_MS = 800.0
INVITE_BOUNCE_DELAY_MS = 2000.0
INVITE_BOUNCE_PERIOD_MS = 2100.0

# Exact Bedrock 1.26.71 HardcoreSwitch 800ms border pulse (`c0e8f968f8879b460b7e`)
HARDCORE_BORDER_KEYFRAMES = (
    (0.0, (235.0 / 255.0, 87.0 / 255.0, 43.0 / 255.0)),
    (0.50, (195.0 / 255.0, 41.0 / 255.0, 14.0 / 255.0)),
    (0.75, (96.0 / 255.0, 7.0 / 255.0, 7.0 / 255.0)),
    (1.0, (30.0 / 255.0, 30.0 / 255.0, 31.0 / 255.0)),
)

# Exact Bedrock 1.26.71 OreSwitch 250ms CSS `step-start` keyframes `(offset, left_logical_px, width_logical_px)`.
# Under CSS `animation-timing-function: step-start` (`steps(1, start)`), each interval `[k, k+1)`
# immediately jumps to stop `k+1`: `[0, 0.25) -> x=3,w=20`, `[0.25, 0.50) -> x=14,w=16`,
# `[0.50, 0.75) -> x=13,w=16`, `[0.75, 1.0] -> x=14,w=16`.
SWITCH_ON_KEYFRAMES = (
    (0.0, 3.0, 20.0),
    (0.25, 14.0, 16.0),
    (0.50, 13.0, 16.0),
    (0.75, 14.0, 16.0),
    (1.0, 14.0, 16.0),
)
# Mirrored for toggle OFF (`step-start` intervals; Chromium renders visual 16px thumb at step 0!)
SWITCH_OFF_KEYFRAMES = (
    (0.0, 7.0, 16.0),
    (0.25, 0.0, 16.0),
    (0.50, 1.0, 16.0),
    (0.75, 0.0, 16.0),
    (1.0, 0.0, 16.0),
)


def _can_animate(enabled, duration_ms=1.0):
    return bool(enabled) and are_animations_enabled() and is_runtime_event_ready() and float(duration_ms) > 0.0


def mark_native_dirty():
    """Mark the active Pyreact host dirty for native-only screen flush (zero layout_tree)."""
    pr = get_pyreact()
    host_slot = getattr(getattr(pr, "host", None), "_ACTIVE_HOST", None)
    host = host_slot[0] if host_slot else None
    if host is not None:
        host._commit_native_dirty = True


def _use_anim_frame(callback, active):
    pr = get_pyreact()
    fn = getattr(pr, "use_animation_frame", None)
    if fn is None:
        fn = getattr(getattr(pr, "hooks", None), "use_animation_frame", None)
    if callable(fn):
        fn(callback, active=bool(active))


def cubic_bezier(x1, y1, x2, y2, t):
    """Evaluate exact CSS `cubic-bezier(x1, y1, x2, y2)` at normalized time `t` in `[0, 1]`."""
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
    for _ in range(8):
        x = ((ax * u + bx) * u + cx) * u - t
        if abs(x) < 1e-6:
            return ((ay * u + by) * u + cy) * u
        dx = (3.0 * ax * u + 2.0 * bx) * u + cx
        if abs(dx) < 1e-6:
            break
        u = max(0.0, min(1.0, u - x / dx))

    lo, hi = 0.0, 1.0
    u = t
    for _ in range(20):
        x = ((ax * u + bx) * u + cx) * u
        if abs(x - t) < 1e-6:
            break
        if x < t:
            lo = u
        else:
            hi = u
        u = 0.5 * (lo + hi)
    return ((ay * u + by) * u + cy) * u


def eval_easing(t, easing=LINEAR):
    """Evaluate easing preset (`None`/linear, 4-tuple cubic-bezier, or callable)."""
    t = max(0.0, min(1.0, float(t)))
    if t <= 0.0:
        return 0.0
    if t >= 1.0:
        return 1.0
    if easing is None or easing == "linear":
        return t
    if isinstance(easing, (tuple, list)) and len(easing) == 4:
        return cubic_bezier(easing[0], easing[1], easing[2], easing[3], t)
    if callable(easing):
        return float(easing(t))
    return t


def step_start_keyframes(t, stops):
    """Evaluate discrete `step-start` keyframe table `[(offset, ...), ...]` at `t` in `[0, 1]`."""
    t = max(0.0, min(1.0, float(t)))
    chosen = stops[0]
    for stop in stops:
        if t + 1e-6 >= float(stop[0]):
            chosen = stop
        else:
            break
    return chosen


def eval_horizontal_shake(frac):
    """Official Bedrock 1.26.71 invalid-input 200ms shake (`0 -> +2px -> -2px -> 0`)."""
    t = max(0.0, min(1.0, float(frac)))
    if t <= 0.25:
        return 2.0 * eval_easing(t / 0.25, EASE)
    if t <= 0.75:
        return 2.0 - 4.0 * eval_easing((t - 0.25) / 0.50, EASE)
    return -2.0 + 2.0 * eval_easing((t - 0.75) / 0.25, EASE)


def eval_invite_bounce(frac, height_px=12.0):
    """Official Bedrock 1.26.71 `aa5514` (`invite-item`) 2100ms linear bounce Y offset in logical px."""
    t = max(0.0, min(1.0, float(frac)))
    if t <= 0.06:
        p = eval_easing(t / 0.06, LINEAR)
        return -0.20 * height_px * p
    if t <= 0.08:
        p = eval_easing((t - 0.06) / 0.02, LINEAR)
        return (-0.20 + 0.30 * p) * height_px
    if t <= 0.12:
        p = eval_easing((t - 0.08) / 0.04, LINEAR)
        return (0.10 - 0.15 * p) * height_px
    if t <= 0.16:
        p = eval_easing((t - 0.12) / 0.04, LINEAR)
        return (-0.05 + 0.05 * p) * height_px
    return 0.0


def use_first_mount_fade_in(veil_ref, duration_ms=SCROLL_FADEIN_MS, enabled=True, active=True):
    """Zero-relayout official Bedrock `hf` ScrollView first-visit `500ms ease-out` fade-in.

    Drives a solid-backdrop veil overlay from `veil_alpha = 1.0 -> 0.0` (`1 - ease_out(t)`),
    which is algebraically identical to fading content `0.0 -> 1.0` over the same opaque
    surface (`(1-p)*B + p*C`), while keeping all descendant controls at native `alpha=1.0`
    (immune to Bedrock `Panel` non-propagating alpha and PyreactMC commit alpha bake) with
    strictly `0` `layout_tree()` calls. Triggers ONCE the first time `active` becomes `True`
    so background-prewarmed cached tabs stay dormant while hidden and still play their exact
    500ms first-visit fade-in on first user click (never replaying on 2nd+ visits).
    Returns current `veil_alpha` (`1.0` -> `0.0`).
    """
    pr = get_pyreact()
    allow = _can_animate(enabled, duration_ms)
    is_vis = bool(active)
    st_ref = pr.use_ref(None)
    if st_ref.current is None:
        start_now = bool(allow and is_vis)
        st_ref.current = {
            "has_shown": is_vis,
            "active": start_now,
            "veil_alpha": 1.0 if allow else 0.0,
            "start_time": time.time(),
            "duration_s": max(0.0, float(duration_ms) / 1000.0),
        }
    st = st_ref.current
    if is_vis and (not st["has_shown"]):
        st["has_shown"] = True
        if allow:
            st["active"] = True
            st["veil_alpha"] = 1.0
            st["start_time"] = time.time()
        else:
            st["active"] = False
            st["veil_alpha"] = 0.0
    if (not allow) and (st["active"] or st["veil_alpha"] > 0.0):
        st["active"] = False
        st["veil_alpha"] = 0.0

    def _sync_veil_native():
        ctrl = veil_ref.current if veil_ref is not None else None
        if ctrl is None:
            return None
        va = float(st["veil_alpha"])
        if hasattr(ctrl, "SetAlpha"):
            ctrl.SetAlpha(va)
        if hasattr(ctrl, "SetVisible"):
            ctrl.SetVisible(va > 0.001, False)
        mark_native_dirty()
        return None

    pr.use_effect(_sync_veil_native, (is_vis, allow, st["active"]))

    def _on_tick(now):
        if not st["active"]:
            return
        dur = st["duration_s"]
        frac = 1.0 if dur <= 1e-6 else max(0.0, min(1.0, (float(now) - st["start_time"]) / dur))
        content_alpha = eval_easing(frac, EASE_OUT)
        done = frac >= 1.0 - 1e-6
        veil_alpha = 0.0 if done else max(0.0, min(1.0, 1.0 - content_alpha))
        st["veil_alpha"] = veil_alpha
        if done:
            st["active"] = False
        ctrl = veil_ref.current if veil_ref is not None else None
        if ctrl is not None:
            if hasattr(ctrl, "SetAlpha"):
                ctrl.SetAlpha(float(veil_alpha))
            if done and hasattr(ctrl, "SetVisible"):
                ctrl.SetVisible(False, False)
            mark_native_dirty()

    _on_tick._ore_is_busy = lambda: bool(st["active"])
    _on_tick._ore_allow_prewarm = True
    _use_anim_frame(_on_tick, st["active"])
    return st["veil_alpha"]


def use_keyframe_timeline(trigger_val, duration_ms, enabled=True, on_frame=None, rerender_on_end=True):
    """Run a one-shot `[0.0 -> 1.0]` linear timeline whenever `trigger_val` changes.

    When `on_frame(frac)` is provided, intermediate frames mutate native controls directly
    with ZERO React re-renders and ZERO `layout_tree()`!
    Returns `(active, frac)`.
    """
    pr = get_pyreact()
    allow_anim = _can_animate(enabled, duration_ms)
    st_ref = pr.use_ref(None)
    if st_ref.current is None:
        st_ref.current = {
            "last_trigger": trigger_val,
            "active": False,
            "frac": 1.0,
            "start_time": 0.0,
            "duration_s": max(0.0, float(duration_ms) / 1000.0),
            "on_frame": on_frame,
            "rerender_on_end": bool(rerender_on_end),
        }

    st = st_ref.current
    st["duration_s"] = max(0.0, float(duration_ms) / 1000.0)
    st["on_frame"] = on_frame
    st["rerender_on_end"] = bool(rerender_on_end)
    _rev, set_rev = pr.use_state(0)

    if trigger_val != st["last_trigger"]:
        st["last_trigger"] = trigger_val
        if allow_anim:
            st["active"] = True
            st["frac"] = 0.0
            st["start_time"] = time.time()
        else:
            st["active"] = False
            st["frac"] = 1.0
    elif (not allow_anim) and st["active"]:
        st["active"] = False
        st["frac"] = 1.0

    def _on_tick(now):
        if not st["active"]:
            return
        dur = st["duration_s"]
        frac = 1.0 if dur <= 1e-6 else max(0.0, min(1.0, (float(now) - st["start_time"]) / dur))
        st["frac"] = frac
        done = frac >= 1.0 - 1e-6
        if done:
            st["frac"] = 1.0
            st["active"] = False
        cb = st["on_frame"]
        if callable(cb):
            cb(st["frac"])
            if done and st["rerender_on_end"]:
                set_rev(lambda n: n + 1)
        else:
            set_rev(lambda n: n + 1)

    _on_tick._ore_is_busy = lambda: bool(st["active"])
    _use_anim_frame(_on_tick, st["active"])
    return st["active"], st["frac"]


def use_animated_value(target, duration_ms, easing=EASE_IN_OUT, enabled=True, on_complete=None):
    """Animate a scalar float smoothly toward `target` over `duration_ms` with `easing`."""
    pr = get_pyreact()
    tgt = float(target)
    allow_anim = _can_animate(enabled, duration_ms)

    st_ref = pr.use_ref(None)
    if st_ref.current is None:
        st_ref.current = {
            "active": False,
            "start_val": tgt,
            "target_val": tgt,
            "current_val": tgt,
            "start_time": 0.0,
            "duration_s": max(0.0, float(duration_ms) / 1000.0),
            "easing": easing,
            "on_complete": on_complete,
        }

    st = st_ref.current
    st["easing"] = easing
    st["on_complete"] = on_complete
    st["duration_s"] = max(0.0, float(duration_ms) / 1000.0)
    _rev, set_rev = pr.use_state(0)

    if abs(tgt - st["target_val"]) > 1e-6:
        if not allow_anim:
            st["active"] = False
            st["start_val"] = tgt
            st["target_val"] = tgt
            st["current_val"] = tgt
        else:
            st["start_val"] = st["current_val"]
            st["target_val"] = tgt
            st["start_time"] = time.time()
            st["active"] = True
    elif (not allow_anim) and st["active"]:
        st["active"] = False
        st["start_val"] = tgt
        st["current_val"] = tgt

    def _on_tick(now):
        if not st["active"]:
            return
        dur = st["duration_s"]
        frac = 1.0 if dur <= 1e-6 else max(0.0, min(1.0, (float(now) - st["start_time"]) / dur))
        eased = eval_easing(frac, st["easing"])
        st["current_val"] = st["start_val"] + (st["target_val"] - st["start_val"]) * eased
        if frac >= 1.0 - 1e-6:
            st["current_val"] = st["target_val"]
            st["active"] = False
            cb = st["on_complete"]
            set_rev(lambda n: n + 1)
            if callable(cb):
                cb()
        else:
            set_rev(lambda n: n + 1)

    _on_tick._ore_is_busy = lambda: bool(st["active"])
    _use_anim_frame(_on_tick, st["active"])
    return st["current_val"], st["active"]


_UNSET_EASING = object()


def _sync_presence_target(st, want_open, allow_anim, cfg):
    if want_open != st["target_open"]:
        st["target_open"] = want_open
        dur_ms = cfg["enter_ms"] if want_open else cfg["out_ms"]
        if (not allow_anim) or dur_ms <= 0.0:
            val = 1.0 if want_open else 0.0
            st.update({"active": False, "mounted": want_open, "start_p": val, "start_p2": val, "target_p": val, "progress": val, "progress2": val})
        else:
            if want_open:
                st["mounted"] = True
            st.update({
                "start_p": st["progress"], "start_p2": st["progress2"],
                "target_p": 1.0 if want_open else 0.0, "start_time": time.time(),
                "duration_s": dur_ms / 1000.0,
                "easing": cfg["enter_easing"] if want_open else cfg["out_easing"],
                "active": True,
            })
    elif (not allow_anim) and st["active"]:
        val = 1.0 if want_open else 0.0
        st.update({"active": False, "mounted": want_open, "progress": val, "progress2": val, "start_p": val, "start_p2": val})


def use_presence_transition(is_open, enter_ms, exit_ms=None, **options):
    """Mount/unmount presence transition driving `progress` (`0.0` closed <-> `1.0` open).

    Accepts keyword options: `enter_easing`, `exit_easing`, `secondary_easing`, `enabled`,
    `on_frame`, `initial_from_zero`. Returns `(mounted, progress, secondary_progress, is_animating)`.
    """
    pr = get_pyreact()
    want_open = bool(is_open)
    in_ms = float(enter_ms)
    out_ms = float(enter_ms if exit_ms is None else exit_ms)
    enter_easing = options.get("enter_easing", EASE_IN_OUT)
    exit_easing = options.get("exit_easing", _UNSET_EASING)
    out_easing = enter_easing if exit_easing is _UNSET_EASING else exit_easing
    secondary_easing = options.get("secondary_easing", None)
    enabled = options.get("enabled", True)
    on_frame = options.get("on_frame", None)
    initial_from_zero = bool(options.get("initial_from_zero", False))
    allow_anim = _can_animate(enabled, max(in_ms, out_ms))

    st_ref = pr.use_ref(None)
    if st_ref.current is None:
        start_on_mount = bool(initial_from_zero and want_open and allow_anim and in_ms > 0.0)
        init_p = 0.0 if start_on_mount else (1.0 if want_open else 0.0)
        st_ref.current = {
            "mounted": want_open, "target_open": want_open, "active": start_on_mount,
            "start_p": init_p, "start_p2": init_p, "target_p": 1.0 if want_open else 0.0,
            "progress": init_p, "progress2": init_p, "start_time": time.time(),
            "duration_s": in_ms / 1000.0 if start_on_mount else 0.0,
            "easing": enter_easing, "easing2": secondary_easing, "on_frame": on_frame,
        }

    st = st_ref.current
    st["easing2"] = secondary_easing
    st["on_frame"] = on_frame
    _rev, set_rev = pr.use_state(0)
    _sync_presence_target(
        st, want_open, allow_anim,
        {"enter_ms": in_ms, "out_ms": out_ms, "enter_easing": enter_easing, "out_easing": out_easing},
    )

    def _on_tick(now):
        if not st["active"]:
            return
        dur = st["duration_s"]
        frac = 1.0 if dur <= 1e-6 else max(0.0, min(1.0, (float(now) - st["start_time"]) / dur))
        e1 = eval_easing(frac, st["easing"])
        st["progress"] = st["start_p"] + (st["target_p"] - st["start_p"]) * e1
        e2 = eval_easing(frac, st["easing2"]) if st["easing2"] is not None else None
        st["progress2"] = (st["start_p2"] + (st["target_p"] - st["start_p2"]) * e2) if e2 is not None else st["progress"]
        done = frac >= 1.0 - 1e-6
        if done:
            st["progress"] = st["target_p"]
            st["progress2"] = st["target_p"]
            st["active"] = False
            if not st["target_open"]:
                st["mounted"] = False
        cb = st["on_frame"]
        if callable(cb):
            cb(st["progress"], st["progress2"])
            if done:
                set_rev(lambda n: n + 1)
        else:
            set_rev(lambda n: n + 1)

    _on_tick._ore_is_busy = lambda: bool(st["active"])
    _use_anim_frame(_on_tick, st["active"])
    return st["mounted"], st["progress"], st["progress2"], st["active"]


def use_mount_transition(duration_ms, easing=EASE_IN_OUT, enabled=True, on_frame=None):
    """Run a one-shot `0.0 -> 1.0` transition starting immediately on mount."""
    pr = get_pyreact()
    allow_anim = _can_animate(enabled, duration_ms)

    st_ref = pr.use_ref(None)
    if st_ref.current is None:
        st_ref.current = {
            "active": allow_anim,
            "progress": 0.0 if allow_anim else 1.0,
            "start_time": time.time(),
            "duration_s": max(0.0, float(duration_ms) / 1000.0),
            "easing": easing,
            "on_frame": on_frame,
        }

    st = st_ref.current
    st["on_frame"] = on_frame
    _rev, set_rev = pr.use_state(0)

    if (not allow_anim) and st["active"]:
        st["active"] = False
        st["progress"] = 1.0

    def _on_tick(now):
        if not st["active"]:
            return
        dur = st["duration_s"]
        frac = 1.0 if dur <= 1e-6 else max(0.0, min(1.0, (float(now) - st["start_time"]) / dur))
        st["progress"] = eval_easing(frac, st["easing"])
        done = frac >= 1.0 - 1e-6
        if done:
            st["progress"] = 1.0
            st["active"] = False
        cb = st["on_frame"]
        if callable(cb):
            cb(st["progress"])
            if done:
                set_rev(lambda n: n + 1)
        else:
            set_rev(lambda n: n + 1)

    _on_tick._ore_is_busy = lambda: bool(st["active"])
    _use_anim_frame(_on_tick, st["active"])
    return st["progress"], st["active"]


def use_horizontal_shake(trigger_val, target_ref, enabled=True):
    """Direct-native 200ms horizontal invalid-input shake (`0 -> +2px -> -2px -> 0`)."""
    base_pos_ref = get_pyreact().use_ref(None)

    def _apply_shake(frac):
        ctrl = target_ref.current
        if ctrl is None or not hasattr(ctrl, "SetPosition"):
            return
        if base_pos_ref.current is None and hasattr(ctrl, "GetPosition"):
            pos = ctrl.GetPosition()
            base_pos_ref.current = (float(pos[0]), float(pos[1])) if pos else (0.0, 0.0)
        bx, by = base_pos_ref.current or (0.0, 0.0)
        dx = 0.0 if frac >= 1.0 - 1e-6 else eval_horizontal_shake(frac)
        ctrl.SetPosition((bx + dx, by))
        mark_native_dirty()
        if frac >= 1.0 - 1e-6:
            base_pos_ref.current = None

    use_keyframe_timeline(
        trigger_val, SHAKE_DURATION_MS, enabled=enabled,
        on_frame=_apply_shake, rerender_on_end=False,
    )
