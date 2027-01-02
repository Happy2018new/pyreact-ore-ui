# -*- coding: utf-8 -*-
"""Lightweight Ore UI Route State & History Tracker (Python 2.7).

Mirrors Bedrock 1.26.71 `core:router:changed` stack tracking across Layer 2 templates
and Layer 3 screens so navigation transitions, query-param drawers (`?socialDrawerTab=`),
and multi-step scenario assertions observe the exact active route.
"""

_ROUTE_STACK = []
_ROUTE_HISTORY = []
_ROUTE_LISTENERS = []


def subscribe_route_changes(callback):
    """Register a listener invoked as `callback(route, replace)` on route changes."""
    if callable(callback) and callback not in _ROUTE_LISTENERS:
        _ROUTE_LISTENERS.append(callback)
    return callback


def unsubscribe_route_changes(callback):
    """Unregister a previously registered route change listener."""
    if callback in _ROUTE_LISTENERS:
        _ROUTE_LISTENERS.remove(callback)


def _notify_route_listeners(route, replace):
    for cb in list(_ROUTE_LISTENERS):
        cb(route, bool(replace))


def reset_route_tracker(initial_route=None):
    """Reset route stack & history (called on fresh top-level screen mount)."""
    del _ROUTE_STACK[:]
    del _ROUTE_HISTORY[:]
    if initial_route:
        r = str(initial_route)
        _ROUTE_STACK.append(r)
        _ROUTE_HISTORY.append(r)


def set_current_route(route, replace=False):
    """Push or replace the current Ore UI route and record transition history."""
    if not route:
        return None
    r = str(route)
    if _ROUTE_STACK and _ROUTE_STACK[-1] == r:
        return r
    if replace and _ROUTE_STACK:
        _ROUTE_STACK[-1] = r
    else:
        _ROUTE_STACK.append(r)
    _ROUTE_HISTORY.append(r)
    _notify_route_listeners(r, replace)
    return r


def pop_route():
    """Pop the top route (if depth > 1) and record the restored route in history."""
    if len(_ROUTE_STACK) > 1:
        _ROUTE_STACK.pop()
        _ROUTE_HISTORY.append(_ROUTE_STACK[-1])
        _notify_route_listeners(_ROUTE_STACK[-1], True)
        return _ROUTE_STACK[-1]
    return _ROUTE_STACK[-1] if _ROUTE_STACK else ""


def get_current_route():
    """Return active top route string (empty string if unset)."""
    return _ROUTE_STACK[-1] if _ROUTE_STACK else ""


def get_route_history():
    """Return ordered list of routes visited since last reset."""
    return list(_ROUTE_HISTORY)
