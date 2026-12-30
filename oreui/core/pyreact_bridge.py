# -*- coding: utf-8 -*-
"""Host PyreactMC runtime bridge (Python 2.7, client-side only).

Reuses the host mod's installed PyreactMC runtime without creating a duplicate runtime.
Host mods that vendor `pyreact` under a custom package path can call
`configure_pyreact(my_pyreact_module)` before importing Ore UI components.
"""

_PYREACT_MOD = [None]
_CONFIGURE_HOOKS = []


def register_configure_hook(callback):
    """Register an idempotent hook invoked whenever `configure_pyreact` binds a runtime."""
    if callable(callback) and callback not in _CONFIGURE_HOOKS:
        _CONFIGURE_HOOKS.append(callback)


def configure_pyreact(module):
    """Explicitly bind the host mod's PyreactMC package module."""
    _PYREACT_MOD[0] = module
    for cb in list(_CONFIGURE_HOOKS):
        cb(module)
    return module


def get_pyreact():
    """Return the bound PyreactMC module, defaulting to top-level `import pyreact`."""
    mod = _PYREACT_MOD[0]
    if mod is not None:
        return mod
    import pyreact as default_pyreact
    _PYREACT_MOD[0] = default_pyreact
    return default_pyreact


def use_list_subscription(listeners, get_initial):
    """Shared reactive Hook subscribing a `use_state` setter to `listeners`."""
    pr = get_pyreact()
    val, set_val = pr.use_state(get_initial)

    def _sub():
        listeners.append(set_val)

        def _unsub():
            if set_val in listeners:
                listeners.remove(set_val)

        return _unsub

    pr.use_effect(_sub, ())
    return val


def is_runtime_event_ready():
    """Return `True` when host PyreactMC `runtime_init(system)` has initialized event hooks."""
    pr = get_pyreact()
    host_mod = getattr(pr, "host", None)
    # PyreactMC stores the active client system in this slot.  The older
    # `_RUNTIME_SYSTEM` name was never present in the shipped host module,
    # which silently replaced every event hook with a no-op effect.
    sys_slot = getattr(host_mod, "_RUNTIME_CLIENT_SYSTEM", None)
    if sys_slot and sys_slot[0] is not None:
        return True
    # Some PyreactMC builds expose the active system only through the
    # module-level slot.  Keep event hooks live across both host revisions.
    sys_slot = getattr(host_mod, "_RUNTIME_SYSTEM", None)
    return bool(sys_slot and sys_slot[0] is not None)


def safe_use_event(event_name, handler):
    """Subscribe to engine event when `runtime_init` is active; preserve hook slot otherwise."""
    pr = get_pyreact()
    if is_runtime_event_ready():
        pr.use_event(event_name, handler)
    else:
        pr.use_effect(lambda: None, ())
