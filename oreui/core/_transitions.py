# -*- coding: utf-8 -*-
"""Zero-Relayout Bedrock 1.26.71 Screen & Subpage Transitions (Python 2.7).

Implements §7.3 of `docs/STEP7_HEADLESS_EXECUTION_PLAN.md`:
  - Matches Bedrock 1.26.71 `index-*.js/css` `gC` (`slide`, `400ms`) and `Uee`
    (`mainMenuFade`, `400ms ease-out`) transitions.
  - Intermediate frames mutate native controls directly (`SetPosition` / `SetAlpha` +
    `mark_native_dirty()`) with ZERO `layout_tree()` calls per frame!
  - Respects `are_animations_enabled()` (`Settings -> 可访问性 -> 启用界面动画`):
    when disabled, snaps instantaneously in `0ms` with only the active screen mounted.
"""

import time

from ._motion import (
    EASE,
    EASE_OUT,
    SCREEN_FADE_DURATION_MS,
    SCREEN_SLIDE_DURATION_MS,
    eval_easing,
    mark_native_dirty,
    use_presence_transition,
)
from .metrics import are_animations_enabled, get_screen_size
from .pyreact_bridge import get_pyreact, is_runtime_event_ready

_PR = get_pyreact()


def _use_anim_frame(callback, active):
    fn = getattr(_PR, "use_animation_frame", None)
    if fn is None:
        fn = getattr(getattr(_PR, "hooks", None), "use_animation_frame", None)
    if callable(fn):
        fn(callback, active=bool(active))


def _can_run_transition(mode, dur_ms):
    return (
        mode in ("slide", "fade")
        and are_animations_enabled()
        and is_runtime_event_ready()
        and float(dur_ms) > 0.0
    )


@_PR.Component
def OreScreenTransition(
    activeKey,
    renderScreen,
    mode="slide",
    direction="forward",
    durationMs=None,
    style=None,
):
    """Generic Bedrock route transition host (`slide` 400ms / `fade` 400ms, 0 layout_tree/frame)."""
    eff_dur = float(
        durationMs
        if durationMs is not None
        else (SCREEN_FADE_DURATION_MS if mode == "fade" else SCREEN_SLIDE_DURATION_MS)
    )
    allow = _can_run_transition(mode, eff_dur)
    sw, _sh = get_screen_size()

    st_ref = _PR.use_ref(None)
    enter_ref = _PR.use_ref(None)
    exit_ref = _PR.use_ref(None)
    if st_ref.current is None:
        st_ref.current = {
            "active_key": activeKey,
            "exiting_key": None,
            "exiting_el": None,
            "animating": False,
            "frac": 1.0,
            "start_time": 0.0,
            "duration_s": eff_dur / 1000.0,
            "mode": mode,
            "direction": direction,
            "last_el": None,
        }

    st = st_ref.current
    st["duration_s"] = eff_dur / 1000.0
    _rev, set_rev = _PR.use_state(0)

    if activeKey != st["active_key"]:
        prev_key = st["active_key"]
        prev_el = st["last_el"]
        st["active_key"] = activeKey
        if allow and prev_el is not None:
            st["exiting_key"] = prev_key
            st["exiting_el"] = prev_el
            st["animating"] = True
            st["frac"] = 0.0
            st["start_time"] = time.time()
            st["mode"] = mode
            st["direction"] = direction
        else:
            st["exiting_key"] = None
            st["exiting_el"] = None
            st["animating"] = False
            st["frac"] = 1.0
    elif (not allow) and st["animating"]:
        st["exiting_key"] = None
        st["exiting_el"] = None
        st["animating"] = False
        st["frac"] = 1.0

    cur_el = renderScreen(activeKey)
    st["last_el"] = cur_el

    def _apply_frame(frac):
        en_ctrl = enter_ref.current
        ex_ctrl = exit_ref.current
        m = st["mode"]
        if m == "fade":
            p = eval_easing(frac, EASE_OUT)
            if en_ctrl is not None and hasattr(en_ctrl, "SetAlpha"):
                en_ctrl.SetAlpha(float(p))
            if ex_ctrl is not None and hasattr(ex_ctrl, "SetAlpha"):
                ex_ctrl.SetAlpha(float(1.0 - p))
        else:
            p = eval_easing(frac, EASE)
            inv = (st["direction"] == "back")
            en_x = (-sw * (1.0 - p)) if inv else (sw * (1.0 - p))
            ex_x = (sw * p) if inv else (-sw * p)
            if en_ctrl is not None and hasattr(en_ctrl, "SetPosition"):
                en_ctrl.SetPosition((float(en_x), 0.0))
            if ex_ctrl is not None and hasattr(ex_ctrl, "SetPosition"):
                ex_ctrl.SetPosition((float(ex_x), 0.0))
        mark_native_dirty()

    def _on_tick(now):
        if not st["animating"]:
            return
        dur = st["duration_s"]
        frac = 1.0 if dur <= 1e-6 else max(0.0, min(1.0, (float(now) - st["start_time"]) / dur))
        st["frac"] = frac
        done = frac >= 1.0 - 1e-6
        if done:
            st["frac"] = 1.0
            st["animating"] = False
            st["exiting_key"] = None
            st["exiting_el"] = None
        _apply_frame(st["frac"])
        if done:
            set_rev(lambda n: n + 1)

    _use_anim_frame(_on_tick, st["animating"])

    layers = []
    if st["animating"] and st["exiting_el"] is not None:
        if st["mode"] == "fade":
            ex_style = _PR.Style(position=_PR.Position.absolute, left=0.0, top=0.0, width="100%", height="100%", opacity=1.0 - st["frac"], zIndex=1)
        else:
            inv = (st["direction"] == "back")
            ex_x = (sw * st["frac"]) if inv else (-sw * st["frac"])
            ex_style = _PR.Style(position=_PR.Position.absolute, left=ex_x, top=0.0, width="100%", height="100%", zIndex=1)
        layers.append(_PR.Panel(key="trans_exit_" + str(st["exiting_key"]), ref=exit_ref, style=ex_style, children=st["exiting_el"]))

    if st["animating"]:
        if st["mode"] == "fade":
            en_style = _PR.Style(position=_PR.Position.absolute, left=0.0, top=0.0, width="100%", height="100%", opacity=st["frac"], zIndex=2)
        else:
            inv = (st["direction"] == "back")
            en_x = (-sw * (1.0 - st["frac"])) if inv else (sw * (1.0 - st["frac"]))
            en_style = _PR.Style(position=_PR.Position.absolute, left=en_x, top=0.0, width="100%", height="100%", zIndex=2)
    else:
        en_style = _PR.Style(position=_PR.Position.absolute, left=0.0, top=0.0, width="100%", height="100%", zIndex=2)

    layers.append(_PR.Panel(key="trans_enter_" + str(activeKey), ref=enter_ref, style=en_style, children=cur_el))
    base_style = _PR.Style(width="100%", height="100%")
    return _PR.Panel(style=base_style.merge(style) if style is not None else base_style, children=layers)


@_PR.Component
def OreSubpageSlideOverlay(
    open=False,
    renderContent=None,
    parentRef=None,
    durationMs=SCREEN_SLIDE_DURATION_MS,
    zIndex=550,
    keyPrefix="subpage_slide",
):
    """Bedrock `gC` 400ms right-slide subpage overlay (e.g. `Settings <-> Gamma`, `EditWorld <-> TechDetails`).

    Keeps the last rendered subpage element mounted during the 400ms exit slide, mutates
    native `SetPosition` directly (0 `layout_tree` mid-frames), and renders at `zIndex >= 500`
    over the static parent backdrop so the headless `layer < 500` backdrop snapshot cache hits
    100% during slide transitions (`< 10 ms/frame` at 1080p@4x).
    """
    is_open = bool(open)
    sw, _sh = get_screen_size()
    slide_ref = _PR.use_ref(None)
    cached_el_ref = _PR.use_ref(None)

    if is_open and callable(renderContent):
        cached_el_ref.current = renderContent()

    def _apply_subpage_frame(p, _p2):
        prog = max(0.0, min(1.0, float(p)))
        sctrl = slide_ref.current
        if sctrl is not None and hasattr(sctrl, "SetPosition"):
            sctrl.SetPosition((float(sw * (1.0 - prog)), 0.0))
        pctrl = parentRef.current if parentRef is not None else None
        if pctrl is not None and hasattr(pctrl, "SetVisible") and prog < 0.999:
            pctrl.SetVisible(True, False)
        mark_native_dirty()

    mounted, prog, _p2, is_anim = use_presence_transition(
        is_open,
        float(durationMs),
        float(durationMs),
        enter_easing=EASE,
        exit_easing=EASE,
        on_frame=_apply_subpage_frame,
        initial_from_zero=True,
    )

    def _sync_parent_rest():
        pctrl = parentRef.current if parentRef is not None else None
        if pctrl is not None:
            if not mounted:
                if hasattr(pctrl, "SetVisible"):
                    pctrl.SetVisible(True, False)
                mark_native_dirty()
            elif not is_anim and is_open:
                if hasattr(pctrl, "SetVisible"):
                    pctrl.SetVisible(False, False)
                mark_native_dirty()
            elif is_anim:
                if hasattr(pctrl, "SetVisible"):
                    pctrl.SetVisible(True, False)
                mark_native_dirty()

    _PR.use_effect(_sync_parent_rest, (mounted, is_anim, is_open, sw))

    if not mounted:
        cached_el_ref.current = None
        return None

    content_el = cached_el_ref.current
    if content_el is None and callable(renderContent):
        content_el = renderContent()
        cached_el_ref.current = content_el
    if content_el is None:
        return None

    x_off = sw * (1.0 - max(0.0, min(1.0, float(prog))))
    return _PR.Panel(
        key=str(keyPrefix) + "_wrap",
        ref=slide_ref,
        style=_PR.Style(
            position=_PR.Position.absolute,
            left=x_off,
            top=0.0,
            width="100%",
            height="100%",
            zIndex=int(zIndex),
        ),
        children=content_el,
    )
