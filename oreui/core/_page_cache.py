# -*- coding: utf-8 -*-
# pylint: disable=unexpected-keyword-arg,E1123
"""8-page LRU `OrePageCache` keeping visited heavy tabs warm for `< 30ms` switching.

Implements Section 3.8.2 of `docs/STEP7_EXECUTION_PLAN.md`:
  - Uses safe ASCII `'ore_cached_page_' + page_id` Fiber keys (avoiding NetEase engine
    prefix quirks on bare words like `'accessibility'`).
  - Flow pages use Display.none. A fixed viewport can keep each page's full scroll
    geometry and switch visibility without scheduling a new Flex pass.
"""

from .metrics import is_oracle_mode
from .pyreact_bridge import get_pyreact

_PR = get_pyreact()
_EAGER_PRELOAD = [False]


def set_page_cache_eager_preload(enabled):
    """Enable eager mounting of `preloadKeys` (hidden, `visible=False`) for zero-hitch 200FPS viewers."""
    _EAGER_PRELOAD[0] = bool(enabled)


def is_page_cache_eager_preload():
    return bool(_EAGER_PRELOAD[0])


def _sanitize_ascii_id(raw_id):
    s = str(raw_id or "default")
    chars = []
    for ch in s:
        code = ord(ch)
        if (48 <= code <= 57) or (65 <= code <= 90) or (97 <= code <= 122) or ch == "_":
            chars.append(ch)
        else:
            chars.append("_")
    return "".join(chars) or "default"


@_PR.Component
def OrePageCache(activeKey, renderPage, maxCached=8, style=None, renderViewport=None, preloadKeys=None):
    """Render `activeKey` and retain up to `maxCached` recently visited pages in LRU cache."""
    safe_active = _sanitize_ascii_id(activeKey)
    lru_ref = _PR.use_ref([])
    builders_ref = _PR.use_ref({})

    order = list(lru_ref.current)
    if safe_active in order:
        order.remove(safe_active)
    order.append(safe_active)
    limit = max(1, int(maxCached))

    # Optional eager preload (used by Live Viewer for >= 80/200 FPS even on 1st tab clicks):
    # Pre-mount unvisited tabs hidden (`visible=False`); `use_first_mount_fade_in(..., active=is_current)`
    # keeps their 500ms veil dormant until the first time the user actually activates them.
    if renderViewport is not None and preloadKeys and _EAGER_PRELOAD[0] and (not is_oracle_mode()):
        limit = max(limit, len(preloadKeys))
        for raw_k in preloadKeys:
            if len(order) >= limit:
                break
            sk = _sanitize_ascii_id(raw_k)
            if sk not in order:
                order.insert(0, sk)
                builders_ref.current[sk] = renderPage(raw_k)

    while len(order) > limit:
        evicted = order.pop(0)
        builders_ref.current.pop(evicted, None)
    lru_ref.current = order
    builders_ref.current[safe_active] = renderPage(activeKey)

    page_nodes = []
    for pid in sorted(order):
        is_current = pid == safe_active
        elem = builders_ref.current.get(pid)
        if renderViewport is not None:
            # Keep cached viewport tabs laid out (`Display.flex`) and toggle strictly via
            # native `visible` so warm tab switches trigger ZERO `layout_tree()` passes!
            page_style = _PR.Style(
                position=_PR.Position.absolute, top=0, left=0,
                width="100%", height="100%",
                visible=is_current,
            )
            elem = renderViewport(elem, is_current)
        else:
            page_style = _PR.Style(width="100%", flexDirection=_PR.FlexDirection.column, flexShrink=0,
                                   display=_PR.Display.flex if is_current else _PR.Display.none)
        page_nodes.append(_PR.Panel(key="ore_cached_page_" + pid, style=page_style, children=elem))

    return _PR.Panel(
        style=_PR.Style(width="100%", flexDirection=_PR.FlexDirection.column, flexShrink=0).merge(style),
        children=page_nodes,
    )
