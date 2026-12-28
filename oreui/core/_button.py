# -*- coding: utf-8 -*-
"""60fps native 3-state Ore UI Pressable & Navigation Button Primitives (Python 2.7).

Implements Section 3.4.2 of `docs/STEP7_EXECUTION_PLAN.md`:
  - Preserves `__class__.__name__ == "ButtonPrimitive"` for `PyreactMC` layout & `simulate.py`.
  - Binds pre-composited 9-slice skins directly onto `/default`, `/hover`, `/pressed`.
  - Registers 5 bound UI class methods (`TouchDown / Up / Cancel / MoveOut / MoveIn`) on
    `ScreenNode` to drive `/content` press-sink offset (`pressOffset`) and valid-commit sound.
  - Supports real child-node `visualState="default"|"hover"|"pressed"` toggling actual
    `/default`, `/hover`, `/pressed` visibility + `_move_content` without fake bypasses.
"""

from ._skins import apply_skin_to_image_control, resolve_state_skins
from .pyreact_bridge import get_pyreact
from .sound import play_sound

_PR = get_pyreact()
_NATIVE = _PR.native
_BaseButtonPrimitive = _PR.primitives.ButtonPrimitive
_STATE_NAMES = ("default", "hover", "pressed")


def _move_content(host, native_path, dy):
    content_ctrl = _NATIVE.get_control(host, native_path + "/content")
    if content_ctrl is not None:
        content_ctrl.SetPosition((0.0, float(dy)))
        host._commit_native_dirty = True


def _ore_dispatch_touch_down(screen, args):
    path = args.get("ButtonPath") if isinstance(args, dict) else None
    rec = getattr(screen, "_ore_press_states", {}).get(path)
    if not rec or rec["disabled"] or rec["visual_state"] is not None:
        return
    rec["pressed"] = True
    rec["inside"] = True
    _move_content(screen, path, rec["press_offset"])
    if callable(rec["on_press_in"]):
        rec["on_press_in"]()


def _ore_dispatch_touch_move_out(screen, args):
    path = args.get("ButtonPath") if isinstance(args, dict) else None
    rec = getattr(screen, "_ore_press_states", {}).get(path)
    if not rec or not rec["pressed"]:
        return
    rec["inside"] = False
    _move_content(screen, path, 0.0)


def _ore_dispatch_touch_move_in(screen, args):
    path = args.get("ButtonPath") if isinstance(args, dict) else None
    rec = getattr(screen, "_ore_press_states", {}).get(path)
    if not rec or not rec["pressed"] or rec["disabled"]:
        return
    rec["inside"] = True
    _move_content(screen, path, rec["press_offset"])


def _ore_dispatch_touch_cancel(screen, args):
    path = args.get("ButtonPath") if isinstance(args, dict) else None
    rec = getattr(screen, "_ore_press_states", {}).get(path)
    if not rec:
        return
    rec["pressed"] = False
    rec["inside"] = False
    _move_content(screen, path, 0.0)
    if callable(rec["on_press_out"]):
        rec["on_press_out"]()


def _ore_dispatch_touch_up(screen, args):
    path = args.get("ButtonPath") if isinstance(args, dict) else None
    rec = getattr(screen, "_ore_press_states", {}).get(path)
    if not rec:
        return
    was_valid = bool(rec["pressed"] and rec["inside"] and not rec["disabled"] and rec["visual_state"] is None)
    # In touch mode or single-tap injection where TouchDown wasn't separately routed, allow clean tap
    if not rec["pressed"] and not rec["disabled"] and rec["visual_state"] is None:
        was_valid = True
    rec["pressed"] = False
    rec["inside"] = False
    _move_content(screen, path, 0.0)
    if callable(rec["on_press_out"]):
        rec["on_press_out"]()
    if was_valid:
        if rec["sound_id"]:
            play_sound(rec["sound_id"])
        if callable(rec["on_click"]):
            rec["on_click"]()


def _ensure_host_button_dispatchers(host):
    cls = host.__class__
    if not hasattr(cls, "_ore_dispatch_touch_up"):
        cls._ore_dispatch_touch_down = _ore_dispatch_touch_down
        cls._ore_dispatch_touch_up = _ore_dispatch_touch_up
        cls._ore_dispatch_touch_cancel = _ore_dispatch_touch_cancel
        cls._ore_dispatch_touch_move_out = _ore_dispatch_touch_move_out
        cls._ore_dispatch_touch_move_in = _ore_dispatch_touch_move_in
    if not hasattr(host, "_ore_press_states"):
        host._ore_press_states = {}


def _apply_state_vis_and_alpha(host, native_path, vstate, disabled, inherited_alpha):
    for st in _STATE_NAMES:
        ctrl = _NATIVE.get_control(host, native_path + "/" + st)
        if ctrl is None:
            continue
        if vstate in _STATE_NAMES:
            is_target = st == vstate
            ctrl.SetVisible(is_target, False)
            ctrl.SetAlpha(float(inherited_alpha) if is_target else 0.0)
        elif disabled:
            is_def = st == "default"
            ctrl.SetVisible(is_def, False)
            ctrl.SetAlpha(float(inherited_alpha) if is_def else 0.0)
        else:
            # Leave hover/pressed hidden at mount; C++ common.button toggles #visible at 60fps on mouse hover/press!
            ctrl.SetVisible(st == "default", False)
            ctrl.SetAlpha(float(inherited_alpha))


def _sync_button_skins(host, fiber, next_props, is_nav):
    disabled = bool(next_props.get("disabled", False))
    vstate = next_props.get("visualState")
    press_off = float(next_props.get("pressOffset", 0.0 if is_nav else 2.0))
    inherited = float(fiber.primitive_state.get("_inherited_opacity", 1.0))
    skin_sig = (
        next_props.get("skinPrefix"),
        id(next_props.get("skins")) if next_props.get("skins") is not None else None,
        disabled,
        vstate,
        press_off,
        inherited,
    )
    if fiber.primitive_state.get("_ore_skin_sig") == skin_sig:
        return
    fiber.primitive_state["_ore_skin_sig"] = skin_sig

    if not is_nav:
        skin_map = resolve_state_skins(next_props.get("skinPrefix"), next_props.get("skins"))
        for st in _STATE_NAMES:
            ctrl = _NATIVE.get_control(host, fiber.native_path + "/" + st)
            spec = skin_map["disabled"] if (disabled and vstate is None) else skin_map[st]
            apply_skin_to_image_control(ctrl, spec)

    _apply_state_vis_and_alpha(host, fiber.native_path, vstate, disabled, inherited)
    sink_y = press_off if (vstate == "pressed" and not disabled) else 0.0
    _move_content(host, fiber.native_path, sink_y)


class _OreButtonBase(_BaseButtonPrimitive):
    template_path = "/root/ore_pressable_tmpl"
    is_nav_button = False

    def children_path(self, native_path, host=None):
        _ = host
        return native_path + "/content"

    def fill_children(self, native_path):
        return [
            native_path + "/default",
            native_path + "/hover",
            native_path + "/pressed",
            native_path + "/content",
        ]

    def apply_props(self, host, fiber, control, prev_props, next_props):
        if control is None:
            return
        button = control.asButton()
        if button is None:
            return
        _ensure_host_button_dispatchers(host)
        _sync_button_skins(host, fiber, next_props, self.is_nav_button)

        disabled = bool(next_props.get("disabled", False))
        vstate = next_props.get("visualState")
        press_off = float(next_props.get("pressOffset", 0.0 if self.is_nav_button else 2.0))
        sound_id = next_props.get("sound", "random.click")
        on_click = next_props.get("onClick")

        if prev_props is None:
            button.AddTouchEventParams({"isSwallow": True})
            button.SetButtonTouchDownCallback(host._ore_dispatch_touch_down)
            button.SetButtonTouchUpCallback(host._ore_dispatch_touch_up)
            if hasattr(button, "SetButtonTouchCancelCallback"):
                button.SetButtonTouchCancelCallback(host._ore_dispatch_touch_cancel)
            if hasattr(button, "SetButtonTouchMoveOutCallback"):
                button.SetButtonTouchMoveOutCallback(host._ore_dispatch_touch_move_out)
            if hasattr(button, "SetButtonTouchMoveInCallback"):
                button.SetButtonTouchMoveInCallback(host._ore_dispatch_touch_move_in)

        if hasattr(button, "SetTouchEnable"):
            # Do NOT call SetTouchEnable(False) when `vstate` is set, because C++ ButtonComponent::setLocked
            # forces `/default` visible and overrides `/hover` & `/pressed`! Touch callbacks already guard `vstate`.
            button.SetTouchEnable(not disabled)

        rec = host._ore_press_states.get(fiber.native_path)
        if rec is None:
            rec = {"pressed": False, "inside": False}
            host._ore_press_states[fiber.native_path] = rec
        rec.update({
            "disabled": disabled,
            "visual_state": vstate,
            "press_offset": press_off,
            "sound_id": None if disabled else sound_id,
            "on_click": None if disabled else on_click,
            "on_press_in": next_props.get("onPressIn"),
            "on_press_out": next_props.get("onPressOut"),
        })

        def _ipc_click():
            if not disabled and vstate is None:
                if sound_id:
                    play_sound(sound_id)
                if callable(on_click):
                    on_click()

        host.pyreact_register_button(fiber.native_path, None, None, None if disabled else _ipc_click)

    def apply_layout(self, host, node):
        path = node.fiber.native_path
        rec = getattr(host, "_ore_press_states", {}).get(path)
        vstate = rec["visual_state"] if rec is not None else None
        disabled = rec["disabled"] if rec is not None else False
        if vstate in _STATE_NAMES or disabled:
            _apply_state_vis_and_alpha(host, path, vstate, disabled, node.inherited_opacity)
        else:
            _BaseButtonPrimitive.apply_layout(self, host, node)
        content_ctrl = _NATIVE.get_control(host, path + "/content")
        if content_ctrl is not None:
            content_ctrl.SetAlpha(node.inherited_opacity)
            if rec is not None and not disabled:
                should_sink = (vstate == "pressed") or (rec["pressed"] and rec["inside"])
                content_ctrl.SetPosition((0.0, float(rec["press_offset"]) if should_sink else 0.0))

    def unmount(self, host, fiber):
        if hasattr(host, "_ore_press_states"):
            host._ore_press_states.pop(fiber.native_path, None)
        _BaseButtonPrimitive.unmount(self, host, fiber)


OrePressablePrimitive = type("ButtonPrimitive", (_OreButtonBase,), {
    "template_path": "/root/ore_pressable_tmpl",
    "is_nav_button": False,
})
OreNavUnselectedPrimitive = type("ButtonPrimitive", (_OreButtonBase,), {
    "template_path": "/root/ore_nav_unsel_tmpl",
    "is_nav_button": True,
})
OreNavSelectedPrimitive = type("ButtonPrimitive", (_OreButtonBase,), {
    "template_path": "/root/ore_nav_sel_tmpl",
    "is_nav_button": True,
})

NativeOrePressable = OrePressablePrimitive()
NativeOreNavUnselected = OreNavUnselectedPrimitive()
NativeOreNavSelected = OreNavSelectedPrimitive()
