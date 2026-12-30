# -*- coding: utf-8 -*-
# pylint: disable=unexpected-keyword-arg,E1123
"""Universal First-Frame Interactive Skin Preloader (Python 2.7).

Implements Section 11 P4:
  - Warms all interactive-state skin textures from `oreui.tokens.skins_manifest.SKINS`
    during Frame 0-1 via invisible (`opacity=0.001`, `zIndex=-10`, `1x1` at `(0, 0)`)
    `pr.Image` sprites so NetEase C++ `TextureGroup` (`0x6f487b4`) and Rust
    `cold_texture_audit` cache every hover/pressed/disabled/popup texture before first use.
  - Unmounts itself after 2 animation ticks and marks `host._ore_skins_preloaded = True`,
    giving strictly 0 steady-state quads, 0 DrawCalls, 0 layout cost, and 0 RGB pixel diff.
"""

from ..tokens.assets_catalog import get_texture_path
from ..tokens.skins_manifest import SKINS
from .pyreact_bridge import get_pyreact, is_runtime_event_ready

pr = get_pyreact()

_INTERACTIVE_PREFIXES = (
    "btn_",
    "checkbox_",
    "field_",
    "hardcore_",
    "header_",
    "kb_chevron_",
    "modal_dialog_",
    "modal_option_",
    "nav_",
    "pack_cell_",
    "panel_elevated_",
    "progress",
    "radio_",
    "scroll_thumb_",
    "searchbar_clear_",
    "segment_",
    "settings_preview_",
    "settings_radio_",
    "slider_",
    "slot_",
    "step_",
    "switch_",
    "tab_",
    "thumb_",
    "track",
)
_INTERACTIVE_SUFFIXES = ("_hover", "_pressed", "_disabled", "_focused")
_EXCLUDED_SKINS = frozenset(("scroll_track",))
_EXTRA_ASSET_IDS = (
    "hbui/icon-highlight-spritesheet",
    "hbui/crosswhite",
    "hbui/cross_0_5x_icon-e03e7b909a1e31f167f68466466bf8ff",
    "hbui/people-tab_0_5x_icon-e7a564b8585f3ed5da56b610d7f9f100",
    "hbui/party_0_5x_icon-b1cbf28a2e8cf3063a22e47e293c5c99",
    "hbui/options_0_5x_icon-3d0c4db8bc1a5e6efbeb6d205eb54713",
    "hbui/magnifying-glass_0_5x_icon-941c198c21242dfff5f5885019680016",
    "hbui/player-head-128",
    "hbui/online-badge_12x14",
    "hbui/online-favorite-badge",
    "hbui/no-player-profile",
    "hbui/parties_empty",
    "hbui/iconpartyinvitewhite",
    "hbui/bracketopen",
    "hbui/bracketclose",
)
_CACHED_TEXTURES = [None]


def _is_preload_skin(name):
    if name in _EXCLUDED_SKINS:
        return False
    for prefix in _INTERACTIVE_PREFIXES:
        if name.startswith(prefix):
            return True
    for suffix in _INTERACTIVE_SUFFIXES:
        if name.endswith(suffix):
            return True
    return False


def get_preload_skin_textures():
    """Return deduplicated sorted tuple of interactive-state skin texture paths."""
    cached = _CACHED_TEXTURES[0]
    if cached is not None:
        return cached
    seen = set()
    ordered = []
    for name in sorted(SKINS.keys()):
        if not _is_preload_skin(name):
            continue
        spec = SKINS[name]
        src = spec.get("src") if isinstance(spec, dict) else None
        if src and src not in seen:
            seen.add(src)
            ordered.append(src)
    for asset_id in _EXTRA_ASSET_IDS:
        src = get_texture_path(asset_id)
        if src and src not in seen:
            seen.add(src)
            ordered.append(src)
    result = tuple(ordered)
    _CACHED_TEXTURES[0] = result
    return result


def _get_active_host():
    host_slot = getattr(getattr(pr, "host", None), "_ACTIVE_HOST", None)
    return host_slot[0] if host_slot else None


def reset_skin_preloader_cache(host=None):
    """Clear the per-host preloaded flag (used by tests verifying cold-start preloading)."""
    target = host if host is not None else _get_active_host()
    if target is not None and hasattr(target, "_ore_skins_preloaded"):
        target._ore_skins_preloaded = False


def _use_anim_frame(callback, active):
    fn = getattr(pr, "use_animation_frame", None)
    if fn is None:
        fn = getattr(getattr(pr, "hooks", None), "use_animation_frame", None)
    if callable(fn):
        fn(callback, active=bool(active))


@pr.Component
def OreSkinPreloader(keepFrames=2):
    """Mount 1x1 `opacity=0.001` interactive skin probes for `keepFrames` frames, then unmount."""
    host = _get_active_host()
    already_warm = bool(host is not None and getattr(host, "_ore_skins_preloaded", False))
    done, set_done = pr.use_state(already_warm)
    ticks_ref = pr.use_ref(0)
    limit = max(1, int(keepFrames))
    active = (not done) and (not already_warm) and is_runtime_event_ready()

    def _on_tick(_now):
        if done:
            return
        ticks_ref.current += 1
        if ticks_ref.current >= limit:
            cur_host = _get_active_host()
            if cur_host is not None:
                cur_host._ore_skins_preloaded = True
            set_done(True)

    _use_anim_frame(_on_tick, active)

    if done or already_warm:
        return None

    textures = get_preload_skin_textures()
    img_style = pr.Style(
        position=pr.Position.absolute,
        left=0.0,
        top=0.0,
        width=1.0,
        height=1.0,
    )
    children = [
        pr.Image(key="pre_%d" % idx, src=tex, style=img_style)
        for idx, tex in enumerate(textures)
    ]
    return pr.Panel(
        key="ore_skin_preloader",
        style=pr.Style(
            position=pr.Position.absolute,
            left=0.0,
            top=0.0,
            width=1.0,
            height=1.0,
            opacity=0.001,
            zIndex=-10,
        ),
        children=children,
    )
