# -*- coding: utf-8 -*-
# pylint: disable=unexpected-keyword-arg,E1123
"""8-page LRU `OrePageCache` keeping visited heavy tabs warm for `< 30ms` switching.

Implements Section 3.8.2 of `docs/STEP7_EXECUTION_PLAN.md`:
  - Uses safe ASCII `'ore_cached_page_' + page_id` Fiber keys (avoiding NetEase engine
    prefix quirks on bare words like `'accessibility'`).
  - Flow pages use Display.none. A fixed viewport can keep each page's full scroll
    geometry and switch visibility without scheduling a new Flex pass.
"""

from .metrics import get_gui_scale, is_oracle_mode
from .pyreact_bridge import get_pyreact, register_configure_hook

_PR = get_pyreact()
_EAGER_PRELOAD = [False]
_INCREMENTAL_PRELOAD = [False]
_INCREMENTAL_PREWARM_HOOKS = []
_LAST_PREWARMED_KEYS = []
_SUBTREE_CACHE_SENTINEL = object()
_PASS_CTX = [None]


def _invalidate_layout_ancestors(fiber):
    """Invalidate subtree layout cache flags on `fiber` and every primitive ancestor."""
    cur = fiber
    while cur is not None:
        if cur.is_primitive:
            st = cur.primitive_state
            if "_ore_laid_out_vp" in st:
                st.pop("_ore_laid_out_vp", None)
        cur = cur.parent_fiber


def _has_fixed_shell_style(style, pos_abs):
    if style is None:
        return False
    w = style.get("width")
    h = style.get("height")
    if w is not None and h is not None:
        return True
    if style.get("position") == pos_abs:
        has_x = (w is not None) or (style.get("left") is not None and style.get("right") is not None)
        has_y = (h is not None) or (style.get("top") is not None and style.get("bottom") is not None)
        return has_x and has_y
    return False


def _cache_mode_for_fiber(cf, node, pos_abs):
    props = cf.props
    if not props or node.display_none:
        return 0
    st = cf.primitive_state
    if st.get("_layout_parent_scale", (1.0, 1.0)) != (1.0, 1.0):
        return 0
    if props.get("_oreStaticShell") or props.get("_oreFrozenHidden"):
        return 1 if _has_fixed_shell_style(cf.style, pos_abs) else 0
    if props.get("_oreCacheSubtree"):
        if (
            cf.comp_type.__class__.__name__ == "PanelPrimitive"
            and (not st.get("_has_custom_apply_children"))
            and (not st.get("_has_custom_apply_layout"))
        ):
            return 2
    return 0


def _can_prune_cached(st, mode, vp_sig, op_r):
    if (
        st.get("_ore_laid_out_vp") != vp_sig
        or st.get("_ore_laid_out_opacity") != op_r
        or st.get("_layout_applied") is None
    ):
        return False
    if mode == 1:
        return st.get("_ore_laid_out_box") is not None
    return (
        st.get("_ore_laid_out_size") is not None
        and st.get("_ore_laid_out_measured") is not None
    )


def _make_collect_wrapper(layout_mod, pos_abs, orig_collect):
    layout_node_cls = layout_mod.LayoutNode
    style_opacity_fn = layout_mod._style_opacity

    def _wrapped_collect(fiber, parent_opacity):
        ctx = _PASS_CTX[0]
        if ctx is None:
            return orig_collect(fiber, parent_opacity)
        own_opacity = parent_opacity * style_opacity_fn(fiber)
        result = []
        disable_prune = ctx["disable_prune"]
        vp_sig = ctx["vp"]
        pruned = ctx["pruned"]
        pruned_auto = ctx["pruned_auto"]
        candidates = ctx["candidates"]
        candidates_auto = ctx["candidates_auto"]
        for cf in fiber.child_fibers:
            if cf.is_primitive:
                node = layout_node_cls(cf)
                node_op = own_opacity * style_opacity_fn(cf)
                node.inherited_opacity = node_op
                mode = _cache_mode_for_fiber(cf, node, pos_abs)
                if mode and (not disable_prune):
                    if _can_prune_cached(cf.primitive_state, mode, vp_sig, round(node_op, 4)):
                        node.children = []
                        if mode == 1:
                            pruned[id(node)] = node
                        else:
                            pruned_auto[id(node)] = node
                        result.append(node)
                        continue
                node.children = _wrapped_collect(cf, own_opacity)
                for c in node.children:
                    c.parent = node
                if mode == 1:
                    candidates.append(node)
                elif mode == 2:
                    candidates_auto.append(node)
                result.append(node)
            else:
                result.extend(_wrapped_collect(cf, own_opacity))
        return result

    return _wrapped_collect


def _make_measure_wrapper(orig_measure):
    def _wrapped_measure(node, host, snapshot=False):
        ctx = _PASS_CTX[0]
        if ctx is not None and id(node) in ctx["pruned_auto"]:
            mw, mh = node.fiber.primitive_state["_ore_laid_out_measured"]
            node.measured_w = mw
            node.measured_h = mh
            if snapshot:
                node.first_measured_w = mw
                node.first_measured_h = mh
                return False
            return (
                node.first_measured_w != mw
                or node.first_measured_h != mh
            )
        return orig_measure(node, host, snapshot)

    return _wrapped_measure


def _make_needs_post_measure_wrapper(pos_abs):
    def _wrapped_npm(node):
        if node.display_none:
            return False
        if not node.children:
            props = node.fiber.last_props or {}
            content = props.get("content")
            if content is not None and content != "":
                return False
            primitive_name = node.fiber.comp_type.__class__.__name__
            if primitive_name in ("PanelPrimitive", "LabelPrimitive"):
                return False
            style = node.style
            if style is not None:
                width = style.get("width")
                height = style.get("height")
                if width is not None and height is not None:
                    return False
                if style.get("position") == pos_abs and primitive_name in ("ImagePrimitive", "ButtonPrimitive"):
                    has_w = (width is not None) or (style.get("left") is not None and style.get("right") is not None)
                    has_h = (height is not None) or (style.get("top") is not None and style.get("bottom") is not None)
                    if has_w and has_h:
                        return False
            return True
        for child in node.children:
            if _wrapped_npm(child):
                return True
        return False

    return _wrapped_npm


def _unprune_node(ctx, layout_mod, wrapped_collect, pnode, host):
    style_opacity_fn = layout_mod._style_opacity
    prev_dis = ctx["disable_prune"]
    ctx["disable_prune"] = True
    try:
        own_op = style_opacity_fn(pnode.fiber)
        parent_op = (pnode.inherited_opacity / own_op) if own_op > 1e-6 else 0.0
        pnode.children = wrapped_collect(pnode.fiber, parent_op)
        for c in pnode.children:
            c.parent = pnode
            layout_mod.measure(c, host, True)
        layout_mod.layout(
            pnode,
            (pnode.frame_x, pnode.frame_y, pnode.frame_w, pnode.frame_h),
            host,
        )
    finally:
        ctx["disable_prune"] = prev_dis


def _make_layout_nodes_wrapper(layout_mod, orig_layout_nodes, wrapped_collect):
    def _wrapped_layout_nodes(nodes, rw, rh, host):
        orig_layout_nodes(nodes, rw, rh, host)
        ctx = _PASS_CTX[0]
        if ctx is None:
            return
        pruned = ctx["pruned"]
        if pruned:
            for nid, pnode in list(pruned.items()):
                cur_box = (
                    round(pnode.frame_x, 3),
                    round(pnode.frame_y, 3),
                    round(pnode.frame_w, 3),
                    round(pnode.frame_h, 3),
                )
                if cur_box != pnode.fiber.primitive_state.get("_ore_laid_out_box"):
                    pruned.pop(nid, None)
                    _unprune_node(ctx, layout_mod, wrapped_collect, pnode, host)
                    ctx["candidates"].append(pnode)
        pruned_auto = ctx["pruned_auto"]
        if pruned_auto:
            for nid, pnode in list(pruned_auto.items()):
                cur_sz = (round(pnode.frame_w, 3), round(pnode.frame_h, 3))
                if cur_sz != pnode.fiber.primitive_state.get("_ore_laid_out_size"):
                    pruned_auto.pop(nid, None)
                    _unprune_node(ctx, layout_mod, wrapped_collect, pnode, host)
                    ctx["candidates_auto"].append(pnode)

    return _wrapped_layout_nodes


def _make_layout_tree_wrapper(native_mod, orig_layout_tree):
    def _wrapped_layout_tree(root_fiber, host, root_path):
        rw, rh = native_mod.get_size(host, root_path)
        if rw <= 0 or rh <= 0:
            return orig_layout_tree(root_fiber, host, root_path)
        epoch = getattr(host, "_ore_layout_epoch", 0)
        vp_sig = (id(host), round(float(rw), 3), round(float(rh), 3), round(float(get_gui_scale()), 3), epoch)
        ctx = {
            "vp": vp_sig,
            "pruned": {},
            "pruned_auto": {},
            "candidates": [],
            "candidates_auto": [],
            "disable_prune": False,
        }
        prev_ctx = _PASS_CTX[0]
        _PASS_CTX[0] = ctx
        try:
            ready, nodes = orig_layout_tree(root_fiber, host, root_path)
        finally:
            _PASS_CTX[0] = prev_ctx
        if ready:
            for cnode in ctx["candidates"]:
                st = cnode.fiber.primitive_state
                st["_ore_laid_out_vp"] = vp_sig
                st["_ore_laid_out_box"] = (
                    round(cnode.frame_x, 3),
                    round(cnode.frame_y, 3),
                    round(cnode.frame_w, 3),
                    round(cnode.frame_h, 3),
                )
                st["_ore_laid_out_opacity"] = round(cnode.inherited_opacity, 4)
            for cnode in ctx["candidates_auto"]:
                st = cnode.fiber.primitive_state
                st["_ore_laid_out_vp"] = vp_sig
                st["_ore_laid_out_size"] = (round(cnode.frame_w, 3), round(cnode.frame_h, 3))
                st["_ore_laid_out_measured"] = (cnode.measured_w, cnode.measured_h)
                st["_ore_laid_out_opacity"] = round(cnode.inherited_opacity, 4)
        return ready, nodes

    _wrapped_layout_tree._ore_subtree_cache = _SUBTREE_CACHE_SENTINEL
    return _wrapped_layout_tree


def _install_reconciler_hooks(rec_mod):
    orig_mount_prim = getattr(rec_mod, "_ore_orig_mount_primitive", rec_mod._mount_primitive)
    orig_update_prim = getattr(rec_mod, "_ore_orig_update_primitive", rec_mod._update_primitive)
    orig_reconcile_ch = getattr(rec_mod, "_ore_orig_reconcile_children", rec_mod.reconcile_children)
    orig_unmount = getattr(rec_mod, "_ore_orig_unmount_fiber", rec_mod.unmount_fiber)
    rec_mod._ore_orig_mount_primitive = orig_mount_prim
    rec_mod._ore_orig_update_primitive = orig_update_prim
    rec_mod._ore_orig_reconcile_children = orig_reconcile_ch
    rec_mod._ore_orig_unmount_fiber = orig_unmount

    def _wrapped_mount_prim(fiber, native_parent_path, host):
        orig_mount_prim(fiber, native_parent_path, host)
        _invalidate_layout_ancestors(fiber)

    def _wrapped_update_prim(fiber, host):
        prev_dirty = host._commit_layout_dirty
        host._commit_layout_dirty = False
        try:
            orig_update_prim(fiber, host)
        finally:
            if host._commit_layout_dirty:
                _invalidate_layout_ancestors(fiber)
            elif prev_dirty:
                host._commit_layout_dirty = True

    def _wrapped_reconcile_ch(fiber, next_elements, host):
        prev_dirty = host._commit_layout_dirty
        host._commit_layout_dirty = False
        try:
            orig_reconcile_ch(fiber, next_elements, host)
        finally:
            if host._commit_layout_dirty:
                _invalidate_layout_ancestors(fiber)
            elif prev_dirty:
                host._commit_layout_dirty = True

    def _wrapped_unmount(fiber, host, remove_native=True):
        if remove_native:
            _invalidate_layout_ancestors(fiber)
        return orig_unmount(fiber, host, remove_native)

    rec_mod._mount_primitive = _wrapped_mount_prim
    rec_mod._update_primitive = _wrapped_update_prim
    rec_mod.reconcile_children = _wrapped_reconcile_ch
    rec_mod.unmount_fiber = _wrapped_unmount


def install_subtree_layout_cache(pr=None):
    """Install idempotent, reversible frozen-hidden & static-shell layout cache on PyreactMC.

    Never edits PyreactMC files on disk. Skips traversing children of `_oreFrozenHidden` /
    `_oreStaticShell` Panels whose viewport `(rw, rh, gui_scale, layout_epoch)`, inherited
    opacity, computed box, and descendant layout state are unchanged since the last full layout.
    """
    mod = pr if pr is not None else get_pyreact()
    layout_mod = getattr(mod, "layout", None)
    rec_mod = getattr(mod, "reconciler", None)
    host_mod = getattr(mod, "host", None)
    native_mod = getattr(mod, "native", None)
    if layout_mod is None or rec_mod is None or host_mod is None or native_mod is None:
        return False

    if getattr(layout_mod, "_ore_subtree_cache_installed", None) is _SUBTREE_CACHE_SENTINEL:
        return True

    orig_layout_tree = getattr(layout_mod, "_ore_orig_layout_tree", layout_mod.layout_tree)
    orig_collect = getattr(layout_mod, "_ore_orig_collect", layout_mod._collect)
    orig_layout_nodes = getattr(layout_mod, "_ore_orig_layout_nodes", layout_mod._layout_nodes)
    orig_measure = getattr(layout_mod, "_ore_orig_measure", layout_mod.measure)
    orig_npm = getattr(layout_mod, "_ore_orig_needs_post_measure", layout_mod._needs_post_measure)
    layout_mod._ore_orig_layout_tree = orig_layout_tree
    layout_mod._ore_orig_collect = orig_collect
    layout_mod._ore_orig_layout_nodes = orig_layout_nodes
    layout_mod._ore_orig_measure = orig_measure
    layout_mod._ore_orig_needs_post_measure = orig_npm

    wrapped_collect = _make_collect_wrapper(layout_mod, mod.Position.absolute, orig_collect)
    layout_mod._collect = wrapped_collect
    layout_mod.measure = _make_measure_wrapper(orig_measure)
    layout_mod._needs_post_measure = _make_needs_post_measure_wrapper(mod.Position.absolute)
    layout_mod._layout_nodes = _make_layout_nodes_wrapper(layout_mod, orig_layout_nodes, wrapped_collect)
    layout_mod.layout_tree = _make_layout_tree_wrapper(native_mod, orig_layout_tree)
    layout_mod._ore_subtree_cache_installed = _SUBTREE_CACHE_SENTINEL
    _install_reconciler_hooks(rec_mod)

    screen_cls = getattr(host_mod, "PyreactScreenNode", None)
    orig_sched = getattr(screen_cls, "_ore_orig_schedule_layout", getattr(screen_cls, "schedule_layout", None)) if screen_cls is not None else None
    if screen_cls is not None and orig_sched is not None:
        screen_cls._ore_orig_schedule_layout = orig_sched

        def _wrapped_schedule_layout(self):
            self._ore_layout_epoch = getattr(self, "_ore_layout_epoch", 0) + 1
            return orig_sched(self)

        _wrapped_schedule_layout._ore_subtree_cache = _SUBTREE_CACHE_SENTINEL
        screen_cls.schedule_layout = _wrapped_schedule_layout
    return True


def uninstall_subtree_layout_cache(pr=None):
    """Restore original PyreactMC layout/reconciler functions cleanly."""
    mod = pr if pr is not None else get_pyreact()
    layout_mod = getattr(mod, "layout", None)
    rec_mod = getattr(mod, "reconciler", None)
    host_mod = getattr(mod, "host", None)
    if layout_mod is not None and hasattr(layout_mod, "_ore_orig_layout_tree"):
        layout_mod.layout_tree = layout_mod._ore_orig_layout_tree
        layout_mod._collect = layout_mod._ore_orig_collect
        layout_mod._layout_nodes = layout_mod._ore_orig_layout_nodes
        if hasattr(layout_mod, "_ore_orig_measure"):
            layout_mod.measure = layout_mod._ore_orig_measure
        if hasattr(layout_mod, "_ore_orig_needs_post_measure"):
            layout_mod._needs_post_measure = layout_mod._ore_orig_needs_post_measure
        layout_mod._ore_subtree_cache_installed = None
    if rec_mod is not None and hasattr(rec_mod, "_ore_orig_mount_primitive"):
        rec_mod._mount_primitive = rec_mod._ore_orig_mount_primitive
        rec_mod._update_primitive = rec_mod._ore_orig_update_primitive
        rec_mod.reconcile_children = rec_mod._ore_orig_reconcile_children
        rec_mod.unmount_fiber = rec_mod._ore_orig_unmount_fiber
    screen_cls = getattr(host_mod, "PyreactScreenNode", None) if host_mod is not None else None
    if screen_cls is not None and hasattr(screen_cls, "_ore_orig_schedule_layout"):
        screen_cls.schedule_layout = screen_cls._ore_orig_schedule_layout


register_configure_hook(install_subtree_layout_cache)
install_subtree_layout_cache(_PR)


def coerce_utf8_bytes(val):
    """Coerce scalar/unicode values to UTF-8 `str` bytes safely in Python 2.7."""
    if val is None:
        return ""
    if isinstance(val, str):
        return val
    if isinstance(val, basestring):
        return val.encode("utf-8")
    return str(val)


def wrap_cached_row(row_key, child):
    """Wrap a column-flow row in a `_oreCacheSubtree` Panel so unchanged siblings skip layout."""
    if child is None:
        return None
    return _PR.Panel(
        key=row_key,
        _oreCacheSubtree=True,
        style=_PR.Style(width="100%", flexDirection=_PR.FlexDirection.column, flexShrink=0),
        children=child,
    )


def set_page_cache_eager_preload(enabled):
    """Enable eager mounting of `preloadKeys` (hidden, `visible=False`) for zero-hitch 200FPS viewers."""
    _EAGER_PRELOAD[0] = bool(enabled)


def is_page_cache_eager_preload():
    return bool(_EAGER_PRELOAD[0])


def set_page_cache_incremental_preload(enabled):
    """Enable O(1) initial mount + 1-tab-per-idle-tick incremental prewarm for `OrePageCache`."""
    _INCREMENTAL_PRELOAD[0] = bool(enabled)


def is_page_cache_incremental_preload():
    return bool(_INCREMENTAL_PRELOAD[0])


def register_page_cache_prewarm_hook(has_pending_fn, step_fn, priority=0):
    """Register an unmount-safe incremental prewarm hook and return its unregister callback."""
    entry = {
        "has_pending": has_pending_fn,
        "step": step_fn,
        "priority": int(priority),
    }
    _INCREMENTAL_PREWARM_HOOKS.append(entry)

    def _unregister():
        if entry in _INCREMENTAL_PREWARM_HOOKS:
            _INCREMENTAL_PREWARM_HOOKS.remove(entry)

    return _unregister


def has_pending_page_cache_prewarm(min_priority=None):
    """Return `True` if any mounted incremental prewarm hook still has unmounted hidden pages."""
    for entry in list(_INCREMENTAL_PREWARM_HOOKS):
        if min_priority is not None and int(entry.get("priority", 0)) < int(min_priority):
            continue
        fn = entry.get("has_pending")
        if callable(fn) and fn():
            return True
    return False


def get_last_prewarmed_page_keys():
    """Return the sanitized `ore_cached_page_*` keys mounted by the most recent prewarm step."""
    return list(_LAST_PREWARMED_KEYS)


def step_page_cache_prewarm(max_pages=1):
    """Mount at most `max_pages` not-yet-mounted hidden pages across active `OrePageCache` hooks.

    Returns `True` if at least one hidden page/hook was prewarmed, `False` if all pages are warm.
    """
    budget = max(1, int(max_pages))
    del _LAST_PREWARMED_KEYS[:]
    mounted_total = 0
    hooks = sorted(list(_INCREMENTAL_PREWARM_HOOKS), key=lambda e: -int(e.get("priority", 0)))
    for entry in hooks:
        if mounted_total >= budget:
            break
        step_fn = entry.get("step")
        if not callable(step_fn):
            continue
        res = step_fn(budget - mounted_total)
        if isinstance(res, (list, tuple)):
            if res:
                _LAST_PREWARMED_KEYS.extend(res)
                mounted_total += len(res)
        elif res:
            mounted_total += int(res) if isinstance(res, int) else 1
    return mounted_total > 0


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


def _resolve_cache_limit(cfg):
    limit = max(1, int(cfg["max_cached"]))
    preload_keys = cfg["preload_keys"]
    if (cfg["eager"] or cfg["incremental"]) and preload_keys and (not cfg.get("strict_max_cached")):
        limit = max(limit, len(preload_keys))
    return limit


def _is_key_visited(refs, sk, raw_k, cfg):
    if sk in refs["visited"].current:
        return True
    ext_visited = cfg.get("visited_keys")
    if ext_visited is not None and (raw_k in ext_visited or sk in ext_visited):
        return True
    return False


def _sync_lru_pages(refs, active_key, safe_active, cfg):
    mount_fade = refs["mount_fade"].current
    if safe_active not in mount_fade:
        mount_fade[safe_active] = not _is_key_visited(refs, safe_active, active_key, cfg)
    refs["visited"].current.add(safe_active)
    ext_visited = cfg.get("visited_keys")
    if ext_visited is not None:
        ext_visited.add(active_key)

    order = list(refs["lru"].current)
    if safe_active in order:
        order.remove(safe_active)
    order.append(safe_active)
    limit = _resolve_cache_limit(cfg)
    preload_keys = cfg["preload_keys"]
    if cfg["eager"] and preload_keys:
        for raw_k in preload_keys:
            if len(order) >= limit:
                break
            sk = _sanitize_ascii_id(raw_k)
            if sk not in order:
                order.insert(0, sk)
                refs["builders"].current[sk] = cfg["render_page"](raw_k)
                refs["builder_fns"].current[sk] = cfg["render_page"]
                if sk not in mount_fade:
                    mount_fade[sk] = not _is_key_visited(refs, sk, raw_k, cfg)
    while len(order) > limit:
        evicted = order.pop(0)
        refs["builders"].current.pop(evicted, None)
        refs["builder_fns"].current.pop(evicted, None)
        refs["vp_cache"].current.pop(evicted, None)
        mount_fade.pop(evicted, None)
    refs["lru"].current = order
    same_builder = (
        safe_active in refs["builders"].current
        and refs["builder_fns"].current.get(safe_active) is cfg["render_page"]
    )
    if not (same_builder and (cfg["skip_active_rebuild"] or cfg["eager"] or cfg["incremental"])):
        refs["builders"].current[safe_active] = cfg["render_page"](active_key)
        refs["builder_fns"].current[safe_active] = cfg["render_page"]
    return order


def _build_cached_page_nodes(order, safe_active, refs, cfg):
    page_nodes = []
    if cfg["warm_glyphs"]:
        # Warm native TTF GlyphAtlas (tex_id=1) once at screen load via native SetText
        # (keeping `content=""` so PyreactMC `_has_unmeasured_text` never stalls layout!).
        page_nodes.append(
            _PR.Label(
                key="ore_glyph_prewarm",
                ref=refs["glyph_warm"],
                content="",
                fontSize=8.0,
                color=_PR.Color(1.0, 1.0, 1.0, 0.002),
                style=_PR.Style(position=_PR.Position.absolute, left=0.0, top=0.0, width=1.0, height=1.0),
            )
        )
    render_viewport = cfg["render_viewport"]
    vp_key = cfg["vp_key"]
    for pid in sorted(order):
        is_current = pid == safe_active
        elem = refs["builders"].current.get(pid)
        if render_viewport is not None:
            page_style = _PR.Style(
                position=_PR.Position.absolute, top=0, left=0,
                width="100%", height="100%", visible=is_current,
            )
            fade_on_mount = bool(refs["mount_fade"].current.get(pid, True))
            cached = refs["vp_cache"].current.get(pid)
            if (
                vp_key is not None
                and cached is not None
                and cached[0] is elem
                and cached[1] == is_current
                and cached[2] == vp_key
                and cached[3] == fade_on_mount
            ):
                vp_elem = cached[4]
            else:
                if getattr(render_viewport, "_ore_accepts_fade", False):
                    vp_elem = render_viewport(elem, is_current, fade_on_mount)
                else:
                    vp_elem = render_viewport(elem, is_current)
                if vp_key is not None:
                    refs["vp_cache"].current[pid] = (elem, is_current, vp_key, fade_on_mount, vp_elem)
            page_nodes.append(
                _PR.Panel(
                    key="ore_cached_page_" + pid,
                    _oreFrozenHidden=(not is_current),
                    _oreStaticShell=True,
                    style=page_style,
                    children=vp_elem,
                )
            )
        else:
            page_style = _PR.Style(width="100%", flexDirection=_PR.FlexDirection.column, flexShrink=0,
                                   display=_PR.Display.flex if is_current else _PR.Display.none)
            page_nodes.append(_PR.Panel(key="ore_cached_page_" + pid, style=page_style, children=elem))
    return page_nodes


def _use_incremental_prewarm(inc_active, refs, set_warm_rev):
    def _reg_incremental():
        if not inc_active:
            return None

        def _has_pending():
            c = refs["cfg"].current
            if not c or not c["preload_keys"]:
                return False
            order = refs["lru"].current
            if len(order) >= _resolve_cache_limit(c):
                return False
            for raw_k in c["preload_keys"]:
                if _sanitize_ascii_id(raw_k) not in order:
                    return True
            return False

        def _step(budget):
            c = refs["cfg"].current
            if budget <= 0 or not c or not c["preload_keys"]:
                return []
            order = list(refs["lru"].current)
            limit = _resolve_cache_limit(c)
            mount_fade = refs["mount_fade"].current
            added = []
            for raw_k in c["preload_keys"]:
                if len(added) >= budget or len(order) >= limit:
                    break
                sk = _sanitize_ascii_id(raw_k)
                if sk not in order:
                    order.insert(0, sk)
                    refs["builders"].current[sk] = c["render_page"](raw_k)
                    refs["builder_fns"].current[sk] = c["render_page"]
                    if sk not in mount_fade:
                        mount_fade[sk] = not _is_key_visited(refs, sk, raw_k, c)
                    added.append("ore_cached_page_" + sk)
            if added:
                refs["lru"].current = order
                set_warm_rev(lambda n: n + 1)
            return added

        return register_page_cache_prewarm_hook(_has_pending, _step, priority=0)

    _PR.use_effect(_reg_incremental, (inc_active,))


@_PR.Component
def OrePageCache(activeKey, renderPage, maxCached=8, style=None, **options):
    """Render `activeKey` and retain up to `maxCached` recently visited pages in LRU cache.

    Visited-page tracking (`refs["visited"]` plus optional caller-owned `visitedKeys` set) is
    decoupled from LRU eviction: evicting an older page unmounts its subtree, while remounting
    a previously visited page passes `fade_on_mount=False` to `renderViewport` so first-visit
    fade-in never replays within the same screen session. When `eager` or `incremental` preload
    is enabled, `preloadKeys` expands the LRU cap to hold prewarmed tabs unless
    `strictMaxCached=True` is passed explicitly.
    """
    install_subtree_layout_cache()
    render_viewport = options.get("renderViewport", None)
    preload_keys = options.get("preloadKeys", None)
    can_preload = bool(render_viewport is not None and preload_keys and (not is_oracle_mode()))
    eager_active = bool(can_preload and _EAGER_PRELOAD[0])
    inc_active = bool(can_preload and (not eager_active) and _INCREMENTAL_PRELOAD[0])
    warm_glyphs = bool(eager_active or inc_active)
    warm_rev, set_warm_rev = _PR.use_state(0)
    refs = {
        "lru": _PR.use_ref([]),
        "visited": _PR.use_ref(set()),
        "mount_fade": _PR.use_ref({}),
        "builders": _PR.use_ref({}),
        "builder_fns": _PR.use_ref({}),
        "vp_cache": _PR.use_ref({}),
        "glyph_warm": _PR.use_ref(None),
        "cfg": _PR.use_ref(None),
        "last_warm_rev": _PR.use_ref(0),
        "last_props_sig": _PR.use_ref(None),
    }

    def _warm_glyph_atlas():
        if warm_glyphs and refs["glyph_warm"].current is not None and hasattr(refs["glyph_warm"].current, "asLabel"):
            lbl = refs["glyph_warm"].current.asLabel()
            if lbl is not None:
                lbl.SetText("0123456789|")
        return None

    _PR.use_effect(_warm_glyph_atlas, (warm_glyphs,))
    _use_incremental_prewarm(inc_active, refs, set_warm_rev)

    safe_active = _sanitize_ascii_id(activeKey)
    props_sig = (activeKey, renderPage)
    skip_active = bool(
        warm_rev != refs["last_warm_rev"].current
        and refs["last_props_sig"].current == props_sig
        and safe_active in refs["builders"].current
    )
    refs["last_warm_rev"].current = warm_rev
    refs["last_props_sig"].current = props_sig
    cfg = {
        "max_cached": maxCached, "eager": eager_active, "incremental": inc_active,
        "warm_glyphs": warm_glyphs, "preload_keys": preload_keys, "render_page": renderPage,
        "render_viewport": render_viewport, "vp_key": options.get("viewportKey", None),
        "skip_active_rebuild": skip_active,
        "visited_keys": options.get("visitedKeys", None),
        "strict_max_cached": bool(options.get("strictMaxCached", False)),
    }
    refs["cfg"].current = cfg
    order = _sync_lru_pages(refs, activeKey, safe_active, cfg)
    page_nodes = _build_cached_page_nodes(order, safe_active, refs, cfg)
    return _PR.Panel(
        style=_PR.Style(width="100%", flexDirection=_PR.FlexDirection.column, flexShrink=0).merge(style),
        children=page_nodes,
    )
