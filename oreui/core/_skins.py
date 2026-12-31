# -*- coding: utf-8 -*-
"""Pre-composited 9-slice skin lookup, mathematical slice gate & Image helpers (Python 2.7)."""

from ..tokens.skins_manifest import SKINS
from .pyreact_bridge import get_pyreact


def validate_skin_slices(spec):
    """Enforce mathematical 9-slice invariant `L + R < width` and `T + B < height`."""
    slices = spec.get("slices")
    if slices is None:
        return True
    left, right, top, bottom = slices
    width = int(spec["width"])
    height = int(spec["height"])
    if left < 0 or right < 0 or top < 0 or bottom < 0:
        return False
    return (left + right) < width and (top + bottom) < height


def has_skin(skin_name):
    """Return True if pre-composited `skin_name` exists in `SKINS`."""
    return skin_name in SKINS


def get_skin(skin_name):
    """Return skin dict `{'src', 'width', 'height', 'slices'}` for `skin_name`."""
    spec = SKINS.get(skin_name)
    if spec is None:
        raise KeyError("Unknown pre-composited Ore UI skin: %r" % (skin_name,))
    return spec


def resolve_state_skins(skin_prefix, custom_skins=None):
    """Build `{'default', 'hover', 'pressed', 'disabled'}` skin spec map for a control."""
    if custom_skins is not None:
        out = {}
        for st in ("default", "hover", "pressed", "disabled"):
            name_or_spec = custom_skins.get(st) or custom_skins.get("default")
            out[st] = get_skin(name_or_spec) if isinstance(name_or_spec, str) else name_or_spec
        return out

    prefix = skin_prefix or "btn_secondary"
    out = {}
    for st in ("default", "hover", "pressed", "disabled"):
        cand = "%s_%s" % (prefix, st)
        if cand not in SKINS:
            cand = "%s_default" % (prefix,)
        out[st] = get_skin(cand)
    return out


def apply_skin_to_image_control(control, skin_name_or_spec):
    """Apply sprite path and exact `originNineSlice` / `normal` adaption to a BaseUIControl."""
    if control is None or skin_name_or_spec is None:
        return False
    image = control.asImage()
    if image is None:
        return False
    spec = get_skin(skin_name_or_spec) if isinstance(skin_name_or_spec, str) else skin_name_or_spec
    image.SetSprite(spec["src"])
    slices = spec.get("slices")
    if slices is not None:
        image.SetImageAdaptionType(
            "originNineSlice",
            (float(slices[0]), float(slices[1]), float(slices[2]), float(slices[3])),
        )
    else:
        image.SetImageAdaptionType("normal")
    return True


def skin_image(skin_name, **kwargs):
    """Construct a `pr.Image` Element backed by pre-composited `skin_name`."""
    pr = get_pyreact()
    spec = get_skin(skin_name)
    slices = spec.get("slices")
    props = dict(kwargs)
    props["src"] = spec["src"]
    if slices is not None:
        props["imageAdaption"] = pr.ImageAdaptionType.origin_nine_slice
        props["nineSliceData"] = slices
    return pr.Image(**props)
