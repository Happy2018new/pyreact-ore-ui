# -*- coding: utf-8 -*-
"""Physical-pixel grid snapping, ScreenSize vs SafeArea & reactive viewport hooks (Python 2.7)."""

import math

from ..tokens.spacing import BREAKPOINTS, LOGICAL_PX_PER_REM
from .pyreact_bridge import get_pyreact, safe_use_event

_CALIBRATION_SCALE = [1.0]
_GUI_SCALE_OVERRIDE = [None]
_ANIMATIONS_ENABLED = [True]
_ANIMATIONS_FROZEN = [False]
_ORACLE_MODE = [False]
_ORACLE_BACKDROP = [None]
# FFI cache for high-frequency layout queries (`get_gui_scale` / `get_screen_size`),
# keyed by `(id(api), id(active_host), mock_gui_scale)` and invalidated on resize.
_METRICS_CACHE = {"key": None, "scale": None, "screen": None}


def invalidate_metrics_cache():
    """Clear cached ModSDK screen geometry/scale (called on ScreenSizeChangedClientEvent)."""
    _METRICS_CACHE["key"] = None
    _METRICS_CACHE["scale"] = None
    _METRICS_CACHE["screen"] = None


def set_calibration_scale(scale):
    val = float(scale)
    if val > 0.0:
        _CALIBRATION_SCALE[0] = val
        invalidate_metrics_cache()


def get_calibration_scale():
    return _CALIBRATION_SCALE[0]


def set_gui_scale_override(scale):
    """Override detected GUI scale `S` (None restores live NetEase view/logical ratio)."""
    _GUI_SCALE_OVERRIDE[0] = float(scale) if scale is not None and float(scale) > 0.0 else None
    invalidate_metrics_cache()


def _metrics_cache_key():
    pr = get_pyreact()
    api = getattr(pr.native, "clientApi", None)
    host_slot = getattr(getattr(pr, "host", None), "_ACTIVE_HOST", None)
    host = host_slot[0] if host_slot else None
    mock_gs = getattr(api, "gui_scale", None)
    mock_sz = getattr(api, "screen_size", None)
    return (id(api), id(host), mock_gs, mock_sz)


def _query_client_game_comp():
    pr = get_pyreact()
    api = getattr(pr.native, "clientApi", None)
    if api is None or not hasattr(api, "GetEngineCompFactory"):
        return None
    return api.GetEngineCompFactory().CreateGame(api.GetLevelId())


def _cache_slot_for(ckey):
    if _METRICS_CACHE["key"] != ckey:
        _METRICS_CACHE["key"] = ckey
        _METRICS_CACHE["scale"] = None
        _METRICS_CACHE["screen"] = None
    return _METRICS_CACHE


def get_gui_scale():
    """Return physical-to-logical pixel ratio `S = GetScreenViewInfo()[0] / GetScreenSize()[0]`."""
    if _GUI_SCALE_OVERRIDE[0] is not None:
        return _GUI_SCALE_OVERRIDE[0]
    slot = _cache_slot_for(_metrics_cache_key())
    if slot["scale"] is not None:
        return slot["scale"]
    game = _query_client_game_comp()
    if game is not None and hasattr(game, "GetScreenSize") and hasattr(game, "GetScreenViewInfo"):
        lsz = game.GetScreenSize()
        vsz = game.GetScreenViewInfo()
        if lsz and vsz and lsz[0] > 0 and vsz[0] > 0:
            val = float(vsz[0]) / float(lsz[0])
            slot["scale"] = val
            slot["screen"] = (float(lsz[0]), float(lsz[1]))
            return val
    return 2.0


def rem(value):
    """Convert Bedrock Ore UI `rem` value to JsonUI logical pixels (`1.0rem == 5.0px`)."""
    return float(value) * LOGICAL_PX_PER_REM * _CALIBRATION_SCALE[0]


def snap_physical_px(value, scale=None):
    """Snap logical coordinate `value` to nearest physical pixel boundary `floor(v*S + 0.5)/S`."""
    s = float(scale if scale is not None and scale > 0 else get_gui_scale())
    return math.floor(float(value) * s + 0.5) / s


def snap_px(value):
    """Snap logical coordinate to physical pixel grid (preserves `0.5` logical px at 2x/4x)."""
    return snap_physical_px(value)


def get_screen_size():
    """Return full client-area logical `(width, height)` for backdrops, modals & shields."""
    slot = _cache_slot_for(_metrics_cache_key())
    if slot["screen"] is not None:
        return slot["screen"]
    game = _query_client_game_comp()
    if game is not None and hasattr(game, "GetScreenSize"):
        sz = game.GetScreenSize()
        if sz is not None and len(sz) >= 2 and sz[0] > 0 and sz[1] > 0:
            res = (float(sz[0]), float(sz[1]))
            slot["screen"] = res
            return res
    return get_viewport_size()


def get_viewport_size():
    """Return safe/usable JsonUI logical `(width, height)`."""
    pr = get_pyreact()
    size = pr.get_safe_area_size()
    if size is not None and len(size) >= 2 and size[0] > 0 and size[1] > 0:
        return (float(size[0]), float(size[1]))
    game = _query_client_game_comp()
    if game is not None and hasattr(game, "GetScreenSize"):
        sz = game.GetScreenSize()
        if sz is not None and len(sz) >= 2 and sz[0] > 0 and sz[1] > 0:
            return (float(sz[0]), float(sz[1]))
    return (427.0, 240.0)


def get_safe_insets():
    """Return safe-area insets `(top, right, bottom, left)` in logical pixels."""
    pr = get_pyreact()
    insets = pr.get_safe_area_insets()
    if insets is not None:
        return insets.to_tuple()
    return (0.0, 0.0, 0.0, 0.0)


def get_breakpoint(width=None):
    if width is None:
        width, _height = get_viewport_size()
    w = float(width)
    if w < BREAKPOINTS["mobile"]:
        return "mobile"
    if w < BREAKPOINTS["tablet"]:
        return "tablet"
    return "desktop"


def is_compact_layout(width=None):
    return get_breakpoint(width) == "mobile"


def set_animations_enabled(enabled):
    """Persist user `启用界面动画` (`acc-screen-anim`) preference."""
    _ANIMATIONS_ENABLED[0] = bool(enabled)


def get_screen_animations_preference():
    """Return user `启用界面动画` preference independent of static oracle `?animations=0` freeze."""
    return _ANIMATIONS_ENABLED[0]


def set_animations_frozen(frozen):
    """Freeze animation playback to 0ms (static `?animations=0` harness) without mutating user settings."""
    _ANIMATIONS_FROZEN[0] = bool(frozen)


def are_animations_frozen():
    return _ANIMATIONS_FROZEN[0]


def are_animations_enabled():
    return _ANIMATIONS_ENABLED[0] and (not _ANIMATIONS_FROZEN[0])


def set_oracle_mode(enabled, backdrop_rgba=None):
    """Enable deterministic protocol-fallback & uniform-backdrop mode for Layer B pixel diff."""
    _ORACLE_MODE[0] = bool(enabled)
    _ORACLE_BACKDROP[0] = backdrop_rgba


def is_oracle_mode():
    return _ORACLE_MODE[0]


def set_oracle_backdrop(rgba):
    _ORACLE_BACKDROP[0] = rgba


def get_oracle_backdrop():
    return _ORACLE_BACKDROP[0]


def _snapshot_viewport():
    sw, sh = get_screen_size()
    vw, vh = get_viewport_size()
    gs = get_gui_scale()
    bp = get_breakpoint(vw)
    return {
        "screen_w": sw,
        "screen_h": sh,
        "safe_w": vw,
        "safe_h": vh,
        "gui_scale": gs,
        "breakpoint": bp,
        "compact": bp == "mobile",
        "insets": get_safe_insets(),
    }


def use_viewport():
    """Reactive PyreactMC Hook re-rendering automatically on `ScreenSizeChangedClientEvent`."""
    pr = get_pyreact()
    _tick, set_tick = pr.use_state(0)

    def _on_resize(_args=None):
        invalidate_metrics_cache()
        set_tick(lambda n: n + 1)

    safe_use_event("ScreenSizeChangedClientEvent", _on_resize)
    return _snapshot_viewport()
