# -*- coding: utf-8 -*-
"""Global FIFO Notification Queue Manager for `OreSnackbar` & `OreToast` (Python 2.7).

Implements §7.2 of `docs/STEP7_HEADLESS_EXECUTION_PLAN.md`:
  - Separates Bedrock's bottom-center menu feedback `OreSnackbar` (`vanilla.notifications.queueSnackbar`)
    from top-center system notification `OreToast` (`popup`).
  - Assigns a monotonic integer `id` to every enqueued item so triggering the exact same
    message twice cleanly queues/replays instead of silently no-oping on React state equality.
  - Drives auto-dismiss exclusively on the client main thread via `use_animation_frame` + `time.time()`
    (deterministic with headless `_vclock`, zero background threads, zero timer leaks on unmount).
"""

import time

from .pyreact_bridge import get_pyreact

_PR = get_pyreact()

DEFAULT_SNACKBAR_DURATION_MS = 2800.0
DEFAULT_TOAST_DURATION_MS = 3500.0

_SEQ = [0]
_SNACKBAR_QUEUE = []
_SNACKBAR_LISTENERS = []
_TOAST_QUEUE = []
_TOAST_LISTENERS = []


def _next_notif_id():
    _SEQ[0] += 1
    return _SEQ[0]


def _notify(listeners):
    for cb in list(listeners):
        if callable(cb):
            cb()


def queue_snackbar(message, duration_ms=DEFAULT_SNACKBAR_DURATION_MS):
    """Push a menu feedback message onto the FIFO `OreSnackbar` queue (returns monotonic id)."""
    if message is None or message == "":
        return 0
    item_id = _next_notif_id()
    _SNACKBAR_QUEUE.append({
        "id": item_id,
        "message": message,
        "duration_ms": float(duration_ms),
        "queued_at": time.time(),
    })
    _notify(_SNACKBAR_LISTENERS)
    return item_id


def dismiss_snackbar(item_id=None):
    """Pop the active snackbar head (if `item_id` is None or matches head) and advance FIFO."""
    if not _SNACKBAR_QUEUE:
        return False
    if item_id is not None and _SNACKBAR_QUEUE[0]["id"] != item_id:
        return False
    _SNACKBAR_QUEUE.pop(0)
    _notify(_SNACKBAR_LISTENERS)
    return True


def clear_snackbars():
    """Clear all pending snackbars."""
    if _SNACKBAR_QUEUE:
        del _SNACKBAR_QUEUE[:]
        _notify(_SNACKBAR_LISTENERS)


def get_active_snackbar():
    """Return current FIFO head snackbar dict or None."""
    return _SNACKBAR_QUEUE[0] if _SNACKBAR_QUEUE else None


def queue_toast(
    title="",
    subtitle="",
    icon="informationIconMedium",
    role="informative",
    duration_ms=DEFAULT_TOAST_DURATION_MS,
    sound="random.toast",
):
    """Push a system notification onto the FIFO `OreToast` queue (returns monotonic id)."""
    if not title and not subtitle:
        return 0
    item_id = _next_notif_id()
    _TOAST_QUEUE.append({
        "id": item_id,
        "title": title,
        "subtitle": subtitle,
        "icon": icon,
        "role": role,
        "duration_ms": float(duration_ms),
        "sound": sound,
        "queued_at": time.time(),
    })
    _notify(_TOAST_LISTENERS)
    return item_id


def dismiss_toast(item_id=None):
    """Pop the active system toast head and advance FIFO."""
    if not _TOAST_QUEUE:
        return False
    if item_id is not None and _TOAST_QUEUE[0]["id"] != item_id:
        return False
    _TOAST_QUEUE.pop(0)
    _notify(_TOAST_LISTENERS)
    return True


def clear_toasts():
    """Clear all pending system toasts."""
    if _TOAST_QUEUE:
        del _TOAST_QUEUE[:]
        _notify(_TOAST_LISTENERS)


def get_active_toast():
    """Return current FIFO head toast dict or None."""
    return _TOAST_QUEUE[0] if _TOAST_QUEUE else None


def reset_notification_queues():
    """Reset both snackbar and toast queues (safe for tests and session resets)."""
    clear_snackbars()
    clear_toasts()


def _use_queue_subscription(listeners, getter):
    _rev, set_rev = _PR.use_state(0)

    def _subscribe():
        def _bump():
            set_rev(lambda n: n + 1)

        listeners.append(_bump)

        def _unsub():
            if _bump in listeners:
                listeners.remove(_bump)

        return _unsub

    _PR.use_effect(_subscribe, ())
    return getter()


def use_snackbar_queue():
    """Subscribe to the FIFO snackbar queue; returns `(active_item_or_None, dismiss_fn)`."""
    return _use_queue_subscription(_SNACKBAR_LISTENERS, get_active_snackbar), dismiss_snackbar


def use_toast_queue():
    """Subscribe to the FIFO system toast queue; returns `(active_item_or_None, dismiss_fn)`."""
    return _use_queue_subscription(_TOAST_LISTENERS, get_active_toast), dismiss_toast


def use_local_snackbar_queue():
    """Component-scoped FIFO snackbar queue hook; returns `(active_item, push_fn, dismiss_fn)`."""
    queue, set_queue = _PR.use_state(())

    def _push(message, duration_ms=DEFAULT_SNACKBAR_DURATION_MS):
        if message is None or message == "":
            return
        item_id = _next_notif_id()
        entry = {
            "id": item_id,
            "message": message,
            "duration_ms": float(duration_ms),
        }
        set_queue(lambda prev: prev + (entry,))

    def _dismiss(item_id=None):
        def _pop(prev):
            if not prev:
                return prev
            if item_id is not None and prev[0]["id"] != item_id:
                return prev
            return prev[1:]

        set_queue(_pop)

    active = queue[0] if queue else None
    return active, _push, _dismiss
