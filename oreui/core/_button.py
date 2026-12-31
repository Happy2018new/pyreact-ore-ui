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

from . import _portal as _portal_mod
from . import _scroll as _scroll_mod
from ._skins import apply_skin_to_image_control, get_skin, has_skin, resolve_state_skins
from .input_mode import is_touch_mode
from .metrics import get_gui_scale, get_screen_size
from .pyreact_bridge import get_pyreact
from .sound import play_sound

_PR = get_pyreact()
_NATIVE = _PR.native
_BaseButtonPrimitive = _PR.primitives.ButtonPrimitive
_STATE_NAMES = ("default", "hover", "pressed")
_DISPATCH_VERSION = object()


def _move_content(host, native_path, dy):
    content_ctrl = _NATIVE.get_control(host, native_path + "/content")
    if content_ctrl is not None:
        rec = getattr(host, "_ore_press_states", {}).get(native_path)
        base_y = float(rec.get("top_inset", 0.0)) if rec is not None else 0.0
        content_ctrl.SetPosition((0.0, base_y + float(dy)))
        host._commit_native_dirty = True


def _apply_button_top_inset(host, path, width, height, top_inset, press_off, should_sink):
    inset = float(top_inset)
    img_h = max(0.0, float(height) - inset)
    for st in _STATE_NAMES:
        ctrl = _NATIVE.get_control(host, path + "/" + st)
        if ctrl is not None:
            _NATIVE.set_size(ctrl, (float(width), img_h))
            ctrl.SetPosition((0.0, inset))
    content_ctrl = _NATIVE.get_control(host, path + "/content")
    if content_ctrl is not None:
        content_ctrl.SetPosition((0.0, inset + (float(press_off) if should_sink else 0.0)))
    host._commit_native_dirty = True


def _ore_dispatch_touch_down(screen, args):
    path = args.get("ButtonPath") if isinstance(args, dict) else None
    rec = getattr(screen, "_ore_press_states", {}).get(path)
    if not rec or rec["disabled"] or rec["visual_state"] is not None or rec["pressed"]:
        return
    blur_fn = getattr(_portal_mod, "blur_focused_input", None)
    if callable(blur_fn):
        blur_fn()
    rec["pressed"] = True
    rec["inside"] = True
    rec["sunk"] = True
    _move_content(screen, path, rec["press_offset"])
    _scroll_mod.notify_touch_scroll_press(path, True)
    if callable(rec["on_press_in"]):
        rec["on_press_in"]()
    if rec.get("drag"):
        rec["drag"]("start", args)


def _ore_dispatch_touch_move(screen, args):
    path = args.get("ButtonPath") if isinstance(args, dict) else None
    rec = getattr(screen, "_ore_press_states", {}).get(path)
    if rec and rec["pressed"] and rec.get("drag"):
        rec["drag"]("move", args)


def _release_pressed_sink(screen, path, rec):
    rec["inside"] = False
    if rec.get("sunk"):
        rec["sunk"] = False
        _move_content(screen, path, 0.0)


def _ore_dispatch_touch_move_out(screen, args):
    path = args.get("ButtonPath") if isinstance(args, dict) else None
    rec = getattr(screen, "_ore_press_states", {}).get(path)
    if not rec or not rec["pressed"]:
        return
    _release_pressed_sink(screen, path, rec)


def _ore_dispatch_touch_move_in(screen, args):
    path = args.get("ButtonPath") if isinstance(args, dict) else None
    rec = getattr(screen, "_ore_press_states", {}).get(path)
    if not rec or not rec["pressed"] or rec["disabled"]:
        return
    # Windows 3.11 ButtonComponent::receive (`0x147989fc0`) clears `mPressed` on drag-out
    # and NEVER restores `/pressed` on drag-back-in (skin stays raised `/hover` or `/default`).
    # Restore `inside=True` so releasing back inside fires `onClick`, but keep `/content` raised!
    rec["inside"] = True


def _ore_dispatch_touch_cancel(screen, args):
    path = args.get("ButtonPath") if isinstance(args, dict) else None
    rec = getattr(screen, "_ore_press_states", {}).get(path)
    if not rec or not rec["pressed"]:
        return
    rec["pressed"] = False
    rec["inside"] = False
    rec["sunk"] = False
    _move_content(screen, path, 0.0)
    _scroll_mod.notify_touch_scroll_press(path, False)
    if callable(rec["on_press_out"]):
        rec["on_press_out"]()
    if rec.get("drag"):
        # ModSDK calls Cancel on release outside the original handle.
        rec["drag"]("outside", args)


def _ore_dispatch_touch_up(screen, args):
    path = args.get("ButtonPath") if isinstance(args, dict) else None
    rec = getattr(screen, "_ore_press_states", {}).get(path)
    if not rec or not rec["pressed"]:
        return
    was_valid = rec["inside"]
    rec["pressed"] = False
    rec["inside"] = False
    rec["sunk"] = False
    _move_content(screen, path, 0.0)
    _scroll_mod.notify_touch_scroll_press(path, False)
    if callable(rec["on_press_out"]):
        rec["on_press_out"]()
    if was_valid and rec["sound_id"]:
        play_sound(rec["sound_id"])
    if rec.get("drag"):
        rec["drag"]("release", args)
        return
    if was_valid and callable(rec["on_click"]):
        rec["on_click"]()


def _ore_dispatch_hover_in(screen, args):
    path = args.get("ButtonPath") if isinstance(args, dict) else None
    rec = getattr(screen, "_ore_press_states", {}).get(path)
    if not rec or rec["disabled"] or rec["visual_state"] is not None:
        return
    if rec["pressed"]:
        # Keep `/content` raised in lockstep with Windows 3.11 `/hover` skin (`0x147989fc0`).
        rec["inside"] = True
    if rec.get("hover_sound"):
        play_sound(rec["hover_sound"])
    if callable(rec.get("on_hover_change")):
        rec["on_hover_change"](True)


def _ore_dispatch_hover_out(screen, args):
    path = args.get("ButtonPath") if isinstance(args, dict) else None
    rec = getattr(screen, "_ore_press_states", {}).get(path)
    if not rec or rec["disabled"] or rec["visual_state"] is not None:
        return
    if rec["pressed"]:
        _release_pressed_sink(screen, path, rec)
    if callable(rec.get("on_hover_change")):
        rec["on_hover_change"](False)


def _ensure_host_button_dispatchers(host):
    cls = host.__class__
    # Python 2 clears module globals on reload. Existing ScreenNode classes
    # outlive that module, so rebind all dispatchers together on the next mount.
    if getattr(cls, "_ore_button_version", None) is not _DISPATCH_VERSION:
        cls._ore_dispatch_touch_move = _ore_dispatch_touch_move
        cls._ore_dispatch_touch_down = _ore_dispatch_touch_down
        cls._ore_dispatch_touch_up = _ore_dispatch_touch_up
        cls._ore_dispatch_touch_cancel = _ore_dispatch_touch_cancel
        cls._ore_dispatch_touch_move_out = _ore_dispatch_touch_move_out
        cls._ore_dispatch_touch_move_in = _ore_dispatch_touch_move_in
        cls._ore_dispatch_hover_in = _ore_dispatch_hover_in
        cls._ore_dispatch_hover_out = _ore_dispatch_hover_out
        cls._ore_button_version = _DISPATCH_VERSION
    if not hasattr(host, "_ore_press_states"):
        host._ore_press_states = {}


def _show_button_state(host, native_path, state):
    # Native hover changes visibility independently of layout. All three child
    # images must keep their inherited opacity, including after preview unlock.
    for st in _STATE_NAMES:
        ctrl = _NATIVE.get_control(host, native_path + "/" + st)
        if ctrl is not None:
            ctrl.SetVisible(st == state, False)


def _gradient_uv(top, height, screen_height):
    # Chromium's raster tiles overlap by one physical texel on either side.
    # The first sample on an internal tile edge belongs to the preceding tile.
    stride = max(256, ((screen_height + 127) // 128 + 1) * 32) - 2
    tile, phase = divmod(top, stride)
    if tile and not phase:
        return 126
    if phase + height > stride:
        return 126 - (stride - phase)
    return phase % 8


def _nav_sprite(host, path, skin, origin=(0, 0), size=None):
    control = _NATIVE.get_control(host, path)
    spec = get_skin(skin)
    image = control.asImage() if control is not None else None
    if image is not None:
        # Preserve the template's keep_ratio=false for full-width bevel strips.
        image.SetSprite(spec["src"])
        image.SetSpriteUV(origin)
        image.SetSpriteUVSize(size or (spec["width"], spec["height"]))


def _bevel_uv(y, scale, screen_h, split, bottom):
    # Same strip packing as build_skin._navigation_gradient. The first strip
    # has no dimmed scanline, the others correspond to physical rows 0..3.
    row = 256 + 64 * int(bottom) + 32 * (split - 1)
    for index in range(scale):
        if _gradient_uv(y + index, 1, screen_h) == 0:
            return row + 4 * (index + 1)
    return row


def _sync_selected_gradient(host, fiber):
    state = fiber.primitive_state
    frame = state.get("ore_nav_rect")
    if not frame or not fiber.props.get("selected"):
        return
    scale = get_gui_scale()
    x, y, width, height = [int(round(v * scale)) for v in frame]
    screen_h = int(round(get_screen_size()[1] * scale))
    remainder = fiber.props.get("subpixelY", 0.0)
    signature = (x, y, width, height, screen_h, scale, remainder)
    if state.get("ore_gradient") == signature:
        return
    state["ore_gradient"] = signature
    left = x % 4
    bevel = int(scale)
    inner = height - 2 * bevel
    use_pattern = (scale in (2, 3, 4) and 0 < inner <= 120 and 0 < width <= 1024 - left)
    start = _gradient_uv(y + bevel, inner, screen_h)
    split = int(0.5 * scale + remainder + 0.5)
    top = _bevel_uv(y, bevel, screen_h, split, False)
    bottom = _bevel_uv(y + height - bevel, bevel, screen_h, split, True)
    for branch in ("default", "hover"):
        path = fiber.native_path + "/" + branch
        if use_pattern:
            _nav_sprite(host, path + "/mid_fill", "nav_gradient", (left, start), (width, inner))
            _nav_sprite(host, path + "/top_bevel", "nav_gradient", (left, top), (width, bevel))
            _nav_sprite(host, path + "/bot_bevel", "nav_gradient", (left, bottom), (width, bevel))
        else:
            _nav_sprite(host, path + "/mid_fill", "nav_fill_selected")
            _nav_sprite(host, path + "/top_bevel", "nav_selected_top")
            _nav_sprite(host, path + "/bot_bevel", "nav_selected_bottom")


def _sync_navigation_skins(host, fiber, selected):
    # Keep the native button and its input binding alive as selection moves.
    path = fiber.native_path
    hover = "selected" if selected else "hover"
    for part, skin in (("top_bevel", "nav_%s_top" % hover),
                       ("mid_fill", "nav_fill_%s" % hover),
                       ("bot_bevel", "nav_%s_bottom" % hover)):
        default_part = _NATIVE.get_control(host, path + "/default/" + part)
        if default_part is not None:
            _NATIVE.set_visible(default_part, selected)
        _nav_sprite(host, path + "/hover/" + part, skin)
    _nav_sprite(host, path + "/pressed/top_bevel", "nav_selected_pressed_top" if selected else "nav_pressed_top")
    touch_unsel = is_touch_mode() and (not selected)
    for part in ("top_bevel", "mid_fill", "bot_bevel"):
        prs_part = _NATIVE.get_control(host, path + "/pressed/" + part)
        if prs_part is not None:
            _NATIVE.set_visible(prs_part, not touch_unsel)
    fiber.primitive_state.pop("ore_gradient", None)
    _sync_selected_gradient(host, fiber)


def _sync_button_skins(host, fiber, next_props, is_nav):
    disabled = bool(next_props.get("disabled", False))
    vstate = next_props.get("visualState")
    touch = is_touch_mode()
    skin_sig = (
        next_props.get("skinPrefix"),
        next_props.get("skins"),
        next_props.get("selected"),
        disabled,
        vstate,
        touch,
    )
    if fiber.primitive_state.get("_ore_skin_sig") == skin_sig:
        return
    fiber.primitive_state["_ore_skin_sig"] = skin_sig

    if is_nav and "selected" in next_props:
        _sync_navigation_skins(host, fiber, next_props["selected"])
    elif not is_nav:
        prefix = next_props.get("skinPrefix") or "btn_secondary"
        skin_map = resolve_state_skins(prefix, next_props.get("skins"))
        touch_pressed = "%s_pressed_touch" % prefix
        use_touch_pressed = (
            touch
            and vstate is None
            and next_props.get("skins") is None
            and has_skin(touch_pressed)
        )
        for st in _STATE_NAMES:
            ctrl = _NATIVE.get_control(host, fiber.native_path + "/" + st)
            if disabled and vstate is None:
                spec = skin_map["disabled"]
            elif use_touch_pressed and st == "pressed":
                spec = touch_pressed
            else:
                spec = skin_map[st]
            apply_skin_to_image_control(ctrl, spec)


def _bind_touch_callbacks(host, button):
    button.AddTouchEventParams({"isSwallow": True})
    button.SetButtonTouchDownCallback(host._ore_dispatch_touch_down)
    button.SetButtonTouchUpCallback(host._ore_dispatch_touch_up)
    if hasattr(button, "SetButtonTouchCancelCallback"):
        button.SetButtonTouchCancelCallback(host._ore_dispatch_touch_cancel)
    if hasattr(button, "SetButtonTouchMoveOutCallback"):
        button.SetButtonTouchMoveOutCallback(host._ore_dispatch_touch_move_out)
    if hasattr(button, "SetButtonTouchMoveInCallback"):
        button.SetButtonTouchMoveInCallback(host._ore_dispatch_touch_move_in)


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

        disabled = bool(next_props.get("disabled", False))
        vstate = next_props.get("visualState")
        press_off = float(next_props.get("pressOffset", 0.0 if self.is_nav_button else 2.0))
        top_inset = float(next_props.get("topInset", 0.0) or 0.0)
        sound_id = next_props.get("sound", "random.click")
        on_click = next_props.get("onClick")

        if prev_props is None:
            _bind_touch_callbacks(host, button)

        rec = host._ore_press_states.get(fiber.native_path)
        prev_top_inset = rec.get("top_inset", 0.0) if rec is not None else 0.0
        locked = disabled or vstate is not None
        drag = next_props.get("onDrag")
        if drag and not fiber.primitive_state.get("ore_drag_bound"):
            button.SetButtonTouchMoveCallback(host._ore_dispatch_touch_move)
            fiber.primitive_state["ore_drag_bound"] = True
        hover_sound = next_props.get("hoverSound", next_props.get("soundEffectHovered"))
        on_hover_change = next_props.get("onHoverChange")
        need_hover = bool(hover_sound or callable(on_hover_change) or press_off != 0.0)
        if need_hover and not fiber.primitive_state.get("ore_hover_bound"):
            if hasattr(button, "AddHoverEventParams"):
                button.AddHoverEventParams()
            if hasattr(button, "SetButtonHoverInCallback"):
                button.SetButtonHoverInCallback(host._ore_dispatch_hover_in)
            if hasattr(button, "SetButtonHoverOutCallback"):
                button.SetButtonHoverOutCallback(host._ore_dispatch_hover_out)
            fiber.primitive_state["ore_hover_bound"] = True
        if rec and rec["pressed"] and rec.get("drag") and (locked or not drag):
            rec["drag"]("cancel", {})
        if rec is None:
            rec = {"pressed": False, "inside": False, "sunk": False, "top_inset": top_inset}
            host._ore_press_states[fiber.native_path] = rec
            state_changed = True
        else:
            state_changed = (rec["disabled"] != disabled or rec["visual_state"] != vstate)
        rec["top_inset"] = top_inset
        if state_changed:
            # SetTouchEnable resets the native state to /default. Lock first,
            # then select the real preview child, including navigation panels.
            button.SetTouchEnable(not locked)
            _show_button_state(host, fiber.native_path, vstate or "default")
            sunk_preview = bool(vstate == "pressed" and not disabled)
            rec["sunk"] = sunk_preview
            _move_content(host, fiber.native_path, press_off if sunk_preview else 0.0)
        _sync_button_skins(host, fiber, next_props, self.is_nav_button)
        if locked:
            rec["pressed"] = False
            rec["inside"] = False
            rec["sunk"] = bool(vstate == "pressed" and not disabled)
        rec.update({
            "disabled": disabled,
            "visual_state": vstate,
            "press_offset": press_off,
            "top_inset": top_inset,
            "sound_id": None if disabled else sound_id,
            "hover_sound": None if disabled else hover_sound,
            "on_click": None if disabled else on_click,
            "on_press_in": next_props.get("onPressIn"),
            "on_press_out": next_props.get("onPressOut"),
            "on_hover_change": on_hover_change,
            "drag": drag,
        })
        if prev_props is not None and prev_top_inset != top_inset and not next_props.get("indicatorSize"):
            base_sz = fiber.primitive_state.get("_layout_base_size")
            if base_sz is not None:
                should_sink = (not disabled) and ((vstate == "pressed") or (rec["pressed"] and rec.get("sunk", False)))
                _apply_button_top_inset(
                    host, fiber.native_path, base_sz[0], base_sz[1], top_inset, press_off, should_sink
                )
                fiber.primitive_state["ore_top_inset"] = bool(top_inset > 0.0)

        def _ipc_click():
            if sound_id:
                play_sound(sound_id)
            if callable(on_click):
                on_click()

        host.pyreact_register_button(fiber.native_path, None, None, None if locked else _ipc_click)

    def apply_layout(self, host, node):
        path = node.fiber.native_path
        rec = getattr(host, "_ore_press_states", {}).get(path)
        vstate = rec["visual_state"] if rec is not None else None
        disabled = rec["disabled"] if rec is not None else False
        _BaseButtonPrimitive.apply_layout(self, host, node)
        indicator = node.fiber.props.get("indicatorSize")
        top_inset = float(node.fiber.props.get("topInset", 0.0) or 0.0)
        vis_outset = float(node.fiber.props.get("visualOutset", 0.0) or 0.0)
        if indicator or node.fiber.primitive_state.get("ore_indicator"):
            # A labelled radio uses the entire row for input while its native
            # hover and pressed sprites occupy only the leading icon slot.
            size = (indicator, indicator) if indicator else (node.frame_w, node.frame_h)
            pos = ((12.0 - indicator) * 0.5, (node.frame_h - indicator) * 0.5) if indicator else (0.0, 0.0)
            for state in _STATE_NAMES:
                ctrl = _NATIVE.get_control(host, path + "/" + state)
                if ctrl is not None:
                    _NATIVE.set_size(ctrl, size)
                    ctrl.SetPosition(pos)
            node.fiber.primitive_state["ore_indicator"] = bool(indicator)
        elif vis_outset > 0.0 or node.fiber.primitive_state.get("ore_vis_outset"):
            size = (node.frame_w + 2.0 * vis_outset, node.frame_h + 2.0 * vis_outset)
            pos = (-vis_outset, -vis_outset)
            for state in _STATE_NAMES:
                ctrl = _NATIVE.get_control(host, path + "/" + state)
                if ctrl is not None:
                    _NATIVE.set_size(ctrl, size)
                    ctrl.SetPosition(pos)
            node.fiber.primitive_state["ore_vis_outset"] = bool(vis_outset > 0.0)
        elif top_inset > 0.0 or node.fiber.primitive_state.get("ore_top_inset"):
            img_h = max(0.0, node.frame_h - top_inset)
            for state in _STATE_NAMES:
                ctrl = _NATIVE.get_control(host, path + "/" + state)
                if ctrl is not None:
                    _NATIVE.set_size(ctrl, (node.frame_w, img_h))
                    ctrl.SetPosition((0.0, top_inset))
            node.fiber.primitive_state["ore_top_inset"] = bool(top_inset > 0.0)
        if self.is_nav_button:
            node.fiber.primitive_state["ore_nav_rect"] = (node.frame_x, node.frame_y, node.frame_w, node.frame_h)
            _sync_selected_gradient(host, node.fiber)
        if vstate in _STATE_NAMES or disabled:
            _show_button_state(host, path, vstate or "default")
        content_ctrl = _NATIVE.get_control(host, path + "/content")
        if content_ctrl is not None:
            content_ctrl.SetAlpha(node.inherited_opacity)
            if rec is not None and not disabled:
                should_sink = (vstate == "pressed") or (rec["pressed"] and rec.get("sunk", False))
                content_ctrl.SetPosition((0.0, top_inset + (float(rec["press_offset"]) if should_sink else 0.0)))
            elif top_inset > 0.0:
                content_ctrl.SetPosition((0.0, top_inset))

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
