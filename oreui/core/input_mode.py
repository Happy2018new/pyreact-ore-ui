# -*- coding: utf-8 -*-
"""PC (`inputMethod=2`) & Touch (`inputMethod=1`) dual-mode synchronization (Python 2.7).

Per Section 1.2 of `docs/STEP7_EXECUTION_PLAN.md`:
  - Supports PC Mouse/Keyboard (`InputMode.mouse = 2`) and Touch (`InputMode.touch = 1`).
  - Gamepad adaptation is explicitly excluded (`is_gamepad_mode()` always returns `False`).
"""

from .pyreact_bridge import get_pyreact, use_list_subscription


class InputMode(object):
    """Matches Bedrock 1.26.71 `core.input.lastInputMethod` enum values."""

    gamepad = 0
    touch = 1
    mouse = 2
    keyboard = 3


_OVERRIDE_INPUT_MODE = [None]
_LISTENERS = []


def detect_host_input_mode():
    """Detect PC (`mouse=2`) vs Mobile/Touch (`touch=1`) via ModSDK `GetPlatform` & `IsTouchWithMouse`."""
    pr = get_pyreact()
    api = getattr(pr.native, "clientApi", None)
    if api is None:
        return InputMode.mouse
    platform = api.GetPlatform() if hasattr(api, "GetPlatform") else 0
    # NetEase GetPlatform(): 0 = Windows PC, 1 = iOS, 2 = Android
    if platform in (1, 2):
        return InputMode.touch
    if hasattr(api, "IsTouchWithMouse") and api.IsTouchWithMouse():
        return InputMode.touch
    return InputMode.mouse


def _notify_listeners():
    mode = get_input_mode()
    for cb in list(_LISTENERS):
        cb(mode)


def set_input_mode(mode):
    """Force controlled `InputMode.mouse` (2) or `InputMode.touch` (1) (None clears override)."""
    if mode is None:
        _OVERRIDE_INPUT_MODE[0] = None
    else:
        val = int(mode)
        if val == InputMode.gamepad:
            val = InputMode.mouse
        _OVERRIDE_INPUT_MODE[0] = val
    _notify_listeners()


def clear_input_mode_override():
    set_input_mode(None)


def get_input_mode():
    if _OVERRIDE_INPUT_MODE[0] is not None:
        return _OVERRIDE_INPUT_MODE[0]
    return detect_host_input_mode()


def is_touch_mode(mode=None):
    m = get_input_mode() if mode is None else int(mode)
    return m == InputMode.touch


def is_gamepad_mode(mode=None):
    _ = mode
    return False


def use_input_mode():
    """Reactive Hook returning current `InputMode` and re-rendering when `set_input_mode` is called."""
    return use_list_subscription(_LISTENERS, get_input_mode)
