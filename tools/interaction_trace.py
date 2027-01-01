# -*- coding: utf-8 -*-
"""Shared interaction expectations and runtime ownership for the audit and Ch4."""

from __future__ import unicode_literals


def expected_states(control, input_method=None):
    """Use the probe definition even when its screenshots have disappeared."""
    method = control["input_method"] if input_method is None else input_method
    names = {"default", "pressed"}
    if method != 1:
        names.add("hover")
    if "focused_vs_default_changed_px" in control:
        names.add("focused")
    if control.get("disabled_source"):
        names.add("disabled")
    names.update(control.get("expected_states") or [])
    names.update(control.get("states") or {})
    order = ("default", "hover", "pressed", "focused", "disabled")
    return [state for state in order if state in names] + sorted(names.difference(order))


def _owner(root, path):
    # Sensors and JsonUI children (e.g. the slider drag area) can share one Fiber.
    pending = [root]
    owner = None
    while pending:
        fiber = pending.pop()
        if not fiber._mounted:
            continue
        native = fiber.native_path
        if native == path:
            return fiber
        if native and path.startswith(native + "/"):
            if owner is None or len(native) > len(owner.native_path):
                owner = fiber
        pending.extend(fiber.child_fibers)
    return owner


def trace_target(hl, ctrl):
    """Describe the actual top hit, from outer templates to its innermost component."""
    trace = {"resolved": False, "templates": [], "components": [], "props": {}}
    point = ctrl.get("pointer_xy_phys")
    if not point:
        trace["reason"] = "missing_pointer"
        return trace
    x, y = point
    if ctrl.get("roi_phys"):
        left, top, width, height = ctrl["roi_phys"]
        if not (left <= x < left + width and top <= y < top + height):
            trace["reason"] = "pointer_outside_roi"
            return trace

    hit = hl.session.hit_test(x, y, is_physical=True)
    if not hit or not hit.get("path"):
        trace["reason"] = "no_native_hit"
        return trace
    trace.update(native_path=hit["path"], native_kind=hit["kind"], enabled=hit["enabled"],
                 hit_count=len(hit["all_hits"]), rect_phys=[v * hl.gui_scale for v in hit["rect"]])
    host = hl.pyreact.host._ACTIVE_HOST[0]
    if host is None and hl.pyreact.navigator.top is not None:
        host = hl.pyreact.navigator.top._host
    fiber = _owner(host._root_fiber, hit["path"]) if host and host._root_fiber else None
    if fiber is None:
        trace["reason"] = "no_mounted_owner"
        return trace

    _describe_ancestry(hl, fiber, trace)
    if hit["kind"] == "scroll_view" and ctrl.get("kind") != "scrollbar":
        # Touch can hit the surrounding scrolling surface over an inert label.
        # Keep its ancestry without crediting it as a match for the child.
        trace["reason"] = "scroll_container_only"
        return trace
    trace["resolved"] = True
    return trace


def _describe_ancestry(hl, fiber, trace):
    trace["primitive"] = type(fiber.comp_type).__name__
    for name in hl.oreui.core.__all__:
        if getattr(hl.oreui.core, name, None) is fiber.comp_type:
            trace["native_component"] = name
            break
    trace["owners"] = []
    while fiber is not None:
        render = getattr(fiber.comp_type, "_render", None)
        if render and (render.__module__.startswith("oreui.templates.") or render.__module__.startswith("oreui.screens.")):
            # A template or final screen can use a primitive directly inside a shared page layout.
            if not trace["components"]:
                trace["components"].append(trace.get("native_component", trace["primitive"]))
            trace["templates"].append(render.__name__)
            trace["owners"].append(render.__name__)
        elif render and render.__module__.startswith("oreui.components."):
            trace["components"].append(render.__name__)
            trace["owners"].append(render.__name__)
        for key in ("skinPrefix", "role", "variant", "dark", "selected", "checked", "disabled"):
            value = fiber.props.get(key)
            if isinstance(value, (basestring, int, float)):
                trace["props"].setdefault(key, value)
        fiber = fiber.parent_fiber
    trace["components"].reverse()
    trace["templates"].reverse()
    trace["owners"].reverse()
    trace["owners"].append(trace.get("native_component", trace["primitive"]))
