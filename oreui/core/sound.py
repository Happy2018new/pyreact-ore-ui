# -*- coding: utf-8 -*-
"""Isolated `pyreact_ore.*` 4-channel UI sound engine for NetEase ModSDK (Python 2.7).

Implements Section 3.7.3 of `docs/STEP7_EXECUTION_PLAN.md`:
  - Uses isolated `pyreact_ore.<key>_0..3` definitions (`"volume": 1.0, "stream": false` in JSON)
    so vanilla `random.click` / `ui.reject` are NEVER polluted.
  - Applies single-pass loudness calibration from Bedrock 1.26.71 `sound_definitions.json`.
  - Round-robins across 4 zero-copy aliases (`_0.._3`) to eliminate `PlayCustomUIMusic` `"-3"`
    same-name rapid-click lockout; degrades to vanilla fallback ONLY on `"-2"` (missing asset).
  - Binds `CreateCustomAudio(levelId)` cache to current `levelId` so world switches stay valid.
"""

from ..tokens.colors import SEMANTIC_COLLECTIONS
from ..tokens.sounds_manifest import UI_SOUNDS
from .pyreact_bridge import get_pyreact

SOUND_GAINS = dict((k, float(v["volume"])) for k, v in UI_SOUNDS.items())

_SOUND_ENABLED = [True]
_AUDIO_CACHE = [None, None]  # [level_id, audio_comp]
_CHANNEL_CURSOR = {}
_SOUND_HOOK = [None]


def set_sound_enabled(enabled):
    _SOUND_ENABLED[0] = bool(enabled)


def is_sound_enabled():
    return _SOUND_ENABLED[0]


def set_sound_hook(callback):
    """Install an optional observer `fn(channel_id, volume, pitch)` for offline Layer A tests."""
    _SOUND_HOOK[0] = callback


def _get_audio_comp():
    pr = get_pyreact()
    api = getattr(pr.native, "clientApi", None)
    if api is None or not hasattr(api, "GetEngineCompFactory"):
        return None
    level_id = api.GetLevelId()
    if _AUDIO_CACHE[0] == level_id and _AUDIO_CACHE[1] is not None:
        return _AUDIO_CACHE[1]
    comp = api.GetEngineCompFactory().CreateCustomAudio(level_id)
    _AUDIO_CACHE[0] = level_id
    _AUDIO_CACHE[1] = comp
    return comp


def _next_channel_for(sound_id):
    spec = UI_SOUNDS.get(sound_id)
    if spec is None:
        return sound_id, 0.25, 1.0, sound_id
    channels = spec["channels"]
    idx = (_CHANNEL_CURSOR.get(sound_id, -1) + 1) % len(channels)
    _CHANNEL_CURSOR[sound_id] = idx
    return channels[idx], float(spec["volume"]), float(spec["pitch"]), spec["fallback"]


def play_sound(sound_id="random.click", volume=1.0, pitch=1.0):
    """Play a single-pass loudness-calibrated Ore UI sound across 4 round-robin channels."""
    if not _SOUND_ENABLED[0] or not sound_id:
        return None
    channel_id, base_gain, base_pitch, fallback_id = _next_channel_for(sound_id)
    final_vol = max(0.01, min(1.0, base_gain * float(volume)))
    final_pitch = max(0.25, min(4.0, base_pitch * float(pitch)))

    hook = _SOUND_HOOK[0]
    if callable(hook):
        hook(channel_id, final_vol, final_pitch)

    comp = _get_audio_comp()
    if comp is None:
        return None
    res = comp.PlayCustomUIMusic(channel_id, final_vol, final_pitch, False)
    if res in ("-2", -2) and fallback_id and fallback_id != channel_id:
        return comp.PlayCustomUIMusic(fallback_id, final_vol, final_pitch, False)
    return res


def play_semantic_sound(sound_key, role="neutral", collection_id="vanilla"):
    """Resolve and play a semantic sound key (`'click'`, `'toggle'`, `'reject'`, ...)."""
    col = SEMANTIC_COLLECTIONS.get(collection_id) or SEMANTIC_COLLECTIONS.get("vanilla")
    sound_id = None
    if col is not None:
        smap = col.get("sound") or {}
        rmap = smap.get(role) or smap.get("neutral") or {}
        sound_id = rmap.get(sound_key)
    if not sound_id:
        if sound_key == "reject":
            sound_id = "ui.reject"
        elif sound_key == "drawer_open":
            sound_id = "ui.drawer_open"
        elif sound_key == "drawer_close":
            sound_id = "ui.drawer_close"
        else:
            sound_id = "random.click"
    return play_sound(sound_id)
