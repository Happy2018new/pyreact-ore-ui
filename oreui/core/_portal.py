# -*- coding: utf-8 -*-
# pylint: disable=unexpected-keyword-arg,E1123
"""Top-level Portal coordinator, Layering Budget, PaperDoll suppression & 5-tier Escape/Back stack.

Implements Section 3.5 of `docs/STEP7_EXECUTION_PLAN.md`:
  - Enforces global JsonUI Layering Budget (`LAYERS`: `flow=1`, `scrollbar=100`, `sticky=200`,
    `dropdown=500`, `tooltip=520`, `drawer=800`, `modal=1000+`, `toast=2000`).
  - Suppresses 3D `PaperDoll` bleed whenever any `OreModal` or `OreDrawer` is open.
  - Consumes `OnKeyPressInGame` (`KEY_ESCAPE = "27"`, release edge `"0"`) and Android
    `OnBackButtonReleaseClientEvent` in strict 5-tier priority:
      1) Active `NativeOreInput` blur
      2) Open Dropdown / Popover menu dismiss
      3) Topmost Modal / Drawer close
      4) Sub-route back handler
      5) `navigator.pop()` top screen exit
"""

from ..tokens.spacing import LAYERS
from .pyreact_bridge import get_pyreact, safe_use_event, use_list_subscription

_FOCUSED_INPUT = [None]       # (path, blur_callable)
_DROPDOWN_STACK = []          # [(token_id, dismiss_callable)]
_MODAL_STACK = []             # [(token_id, close_callable)]
_SUBROUTE_STACK = []          # [(token_id, back_callable)]
_NAVIGATION = []              # Mounted screen handlers, ordered by first render.
_PORTAL_ENTRIES = []          # [(portal_id, layer_z, element)]
_PORTAL_LISTENERS = []
_HOST_READY_LISTENERS = []
_PAPERDOLL_LISTENERS = []
_SEQ = [0]


def _next_token(prefix):
    _SEQ[0] += 1
    return "%s_%d" % (prefix, _SEQ[0])


def register_focused_input(native_path, blur_fn):
    _FOCUSED_INPUT[0] = (str(native_path), blur_fn)


def get_focused_input_path():
    """Return native path of the currently focused Ore input, or None."""
    cur = _FOCUSED_INPUT[0]
    return cur[0] if cur is not None else None


def blur_focused_input(except_path=None):
    """Blur the currently focused Ore input unless its path matches `except_path`."""
    cur = _FOCUSED_INPUT[0]
    if cur is None:
        return False
    if except_path is not None and cur[0] == str(except_path):
        return False
    _FOCUSED_INPUT[0] = None
    if callable(cur[1]):
        cur[1]()
    return True


def clear_focused_input(native_path=None):
    cur = _FOCUSED_INPUT[0]
    if cur is None:
        return
    if native_path is None or cur[0] == str(native_path):
        _FOCUSED_INPUT[0] = None


def push_dropdown_dismiss(dismiss_fn):
    tok = _next_token("dd")
    _DROPDOWN_STACK.append((tok, dismiss_fn))
    return tok


def pop_dropdown_dismiss(tok):
    _DROPDOWN_STACK[:] = [item for item in _DROPDOWN_STACK if item[0] != tok]


def _notify_paperdoll():
    suppressed = is_paperdoll_suppressed()
    for cb in list(_PAPERDOLL_LISTENERS):
        cb(suppressed)


def push_modal_dismiss(close_fn):
    tok = _next_token("mdl")
    was_suppressed = is_paperdoll_suppressed()
    _MODAL_STACK.append((tok, close_fn))
    if not was_suppressed:
        _notify_paperdoll()
    return tok


def pop_modal_dismiss(tok):
    was_suppressed = is_paperdoll_suppressed()
    _MODAL_STACK[:] = [item for item in _MODAL_STACK if item[0] != tok]
    if was_suppressed != is_paperdoll_suppressed():
        _notify_paperdoll()


def get_modal_depth():
    return len(_MODAL_STACK)


def is_paperdoll_suppressed():
    return len(_MODAL_STACK) > 0


def has_portal_host():
    """Return `True` when at least one top-level `OrePortalHost` is mounted."""
    return len(_PORTAL_LISTENERS) > 0


def _notify_host_ready():
    ready = has_portal_host()
    for cb in list(_HOST_READY_LISTENERS):
        cb(ready)


def use_portal_host_ready():
    """Reactive Hook returning whether an `OrePortalHost` is currently mounted."""
    return use_list_subscription(_HOST_READY_LISTENERS, has_portal_host)


def use_paperdoll_suppressed():
    """Reactive Hook returning `True` while any Modal or Drawer is active."""
    return use_list_subscription(_PAPERDOLL_LISTENERS, is_paperdoll_suppressed)


def push_subroute_back(back_fn):
    tok = _next_token("sub")
    _SUBROUTE_STACK.append((tok, back_fn))
    return tok


def pop_subroute_back(tok):
    _SUBROUTE_STACK[:] = [item for item in _SUBROUTE_STACK if item[0] != tok]


def dispatch_escape_or_back(allow_navigator_pop=True):
    """Execute 5-tier Escape / Back consumption; returns tier name consumed or None."""
    foc = _FOCUSED_INPUT[0]
    if foc is not None:
        _FOCUSED_INPUT[0] = None
        if callable(foc[1]):
            foc[1]()
        return "input_blur"

    if _DROPDOWN_STACK:
        _tok, fn = _DROPDOWN_STACK.pop()
        if callable(fn):
            fn()
        return "dropdown"

    if _MODAL_STACK:
        _tok, fn = _MODAL_STACK[-1]
        if callable(fn):
            fn()
        return "modal"

    if _SUBROUTE_STACK:
        _tok, fn = _SUBROUTE_STACK[-1]
        if callable(fn):
            if fn() is not False:
                return "subroute"
    elif _NAVIGATION:
        fn = _NAVIGATION[-1]["back"]
        if callable(fn) and fn() is not False:
            return "subroute"

    if allow_navigator_pop:
        pr = get_pyreact()
        nav = getattr(pr, "navigator", None)
        if nav is not None and hasattr(nav, "can_go_back") and nav.can_go_back():
            nav.pop()
            return "navigator"
    return None


def reset_portal_registries():
    """Clear transient stacks on screen teardown (used by 50-cycle leak gate & Destroy)."""
    _FOCUSED_INPUT[0] = None
    _DROPDOWN_STACK[:] = []
    _MODAL_STACK[:] = []
    _SUBROUTE_STACK[:] = []
    _NAVIGATION[:] = []
    _PORTAL_ENTRIES[:] = []


def use_navigation_stack(on_subroute_back=None, allow_navigator_pop=True):
    """Bind 5-tier PC `Esc` (`KEY_ESCAPE = '27'`) & Android Back key handling inside a root screen."""
    pr = get_pyreact()
    binding = pr.use_ref(None)
    if binding.current is None:
        _SEQ[0] += 1
        binding.current = {"order": _SEQ[0]}
    entry = binding.current
    entry["back"] = on_subroute_back

    def _sub_route():
        # Pyreact commits effects from a set. A parent can commit last or
        # re-render while the child is open without taking over its back key.
        _NAVIGATION.append(entry)
        _NAVIGATION.sort(key=lambda item: item["order"])

        def _detach():
            if entry in _NAVIGATION:
                _NAVIGATION.remove(entry)

        return _detach

    pr.use_effect(_sub_route, ())

    def _on_back(_args=None):
        if _NAVIGATION and _NAVIGATION[-1] is entry:
            dispatch_escape_or_back(allow_navigator_pop=allow_navigator_pop)

    def _on_key(args):
        if not isinstance(args, dict):
            return
        if str(args.get("key")) == "27" and str(args.get("isDown")) == "0":
            _on_back()

    safe_use_event("OnKeyPressInGame", _on_key)
    safe_use_event("OnBackButtonReleaseClientEvent", _on_back)


def measure_control_global_rect(control):
    """Return `(gx, gy, w, h)` in screen logical coordinates for an anchor `BaseUIControl`."""
    if control is None:
        return (0.0, 0.0, 0.0, 0.0)
    gx, gy = control.GetGlobalPosition()
    w, h = control.GetSize()
    return (float(gx), float(gy), float(w), float(h))


def _notify_portals():
    snap = list(_PORTAL_ENTRIES)
    for cb in list(_PORTAL_LISTENERS):
        cb(snap)


def upsert_portal(portal_id, layer_z, element):
    pid = str(portal_id)
    replaced = False
    for idx, item in enumerate(_PORTAL_ENTRIES):
        if item[0] == pid:
            _PORTAL_ENTRIES[idx] = (pid, int(layer_z), element)
            replaced = True
            break
    if not replaced:
        _PORTAL_ENTRIES.append((pid, int(layer_z), element))
    _notify_portals()


def remove_portal(portal_id):
    pid = str(portal_id)
    before = len(_PORTAL_ENTRIES)
    _PORTAL_ENTRIES[:] = [item for item in _PORTAL_ENTRIES if item[0] != pid]
    if len(_PORTAL_ENTRIES) != before:
        _notify_portals()


_PR = get_pyreact()


@_PR.Component
def OrePortal(portalId, children=None, layer=None):
    """Teleport `children` into top-level `OrePortalHost` (or inline fallback if unhosted)."""
    z_layer = int(layer if layer is not None else LAYERS["dropdown"])
    host_ready = use_portal_host_ready()
    hosted = has_portal_host() or host_ready

    def _sync():
        if hosted and children is not None:
            upsert_portal(portalId, z_layer, children)
        else:
            remove_portal(portalId)
        return lambda: remove_portal(portalId)

    _PR.use_effect(_sync, (portalId, z_layer, children, hosted))
    if (not hosted) and (children is not None):
        return _PR.Panel(
            style=_PR.Style(
                position=_PR.Position.absolute,
                left=0.0,
                top=0.0,
                width="100%",
                height="100%",
                zIndex=z_layer,
            ),
            children=children,
        )
    return _PR.Panel(style=_PR.Style(width=0, height=0, display=_PR.Display.none))


@_PR.Component
def OrePortalHost():
    """Mount at the end of a screen root so teleported Dropdowns/Modals/Drawers/Toasts float cleanly."""
    entries, set_entries = _PR.use_state(lambda: list(_PORTAL_ENTRIES))

    def _subscribe_host():
        was_ready = has_portal_host()
        _PORTAL_LISTENERS.append(set_entries)
        set_entries(list(_PORTAL_ENTRIES))
        if not was_ready:
            _notify_host_ready()

        def _cleanup():
            if set_entries in _PORTAL_LISTENERS:
                _PORTAL_LISTENERS.remove(set_entries)
            if not has_portal_host():
                _notify_host_ready()

        return _cleanup

    _PR.use_effect(_subscribe_host, ())
    if not entries:
        return _PR.Panel(style=_PR.Style(width=0, height=0, display=_PR.Display.none))

    ordered = sorted(entries, key=lambda item: item[1])
    nodes = []
    for pid, z_val, elem in ordered:
        nodes.append(
            _PR.Panel(
                key="portal_" + str(pid),
                style=_PR.Style(
                    position=_PR.Position.absolute,
                    left=0,
                    top=0,
                    width="100%",
                    height="100%",
                    zIndex=z_val,
                ),
                children=elem,
            )
        )
    return _PR.Panel(
        style=_PR.Style(
            position=_PR.Position.absolute,
            left=0,
            top=0,
            width="100%",
            height="100%",
            zIndex=LAYERS["dropdown"],
        ),
        children=nodes,
    )
