# -*- coding: utf-8 -*-
"""9-slice application helper for PyreactMC Image & Button native controls (Python 2.7).

PyreactMC's `ButtonPrimitive.apply_props` applies `src` and `color` to `/default`,
`/hover`, `/pressed` children, but does not forward `nineSliceData`. This helper
configures `SetImageAdaptionType("originNineSlice", (left, right, top, bottom))`
directly on Button state children via `ref` in `use_effect`, achieving native C++
zero-rerender 3-state 9-slice rendering without modifying PyreactMC!
"""

_STATE_CHILDREN = ("default", "hover", "pressed")


def apply_nineslice_to_control(control, lrtb, adaption_type="originNineSlice"):
    """Apply originNineSlice (left, right, top, bottom) to an Image BaseUIControl."""
    if control is None or lrtb is None:
        return False
    image = control.asImage()
    if image is None:
        return False
    return image.SetImageAdaptionType(
        adaption_type,
        (float(lrtb[0]), float(lrtb[1]), float(lrtb[2]), float(lrtb[3])),
    )


def apply_button_state_nineslices(button_control, state_slices):
    """Apply per-state 9-slice tuples to a PyreactMC Button's default/hover/pressed children.

    :param button_control: BaseUIControl from `Button(ref=btn_ref)`.
    :param state_slices: dict mapping 'default'/'hover'/'pressed' -> (L, R, T, B) tuple
                         (or a single (L, R, T, B) tuple applied to all three states).
    """
    if button_control is None or state_slices is None:
        return
    is_tuple = isinstance(state_slices, (tuple, list))
    for state_name in _STATE_CHILDREN:
        lrtb = state_slices if is_tuple else state_slices.get(state_name)
        if lrtb is None:
            continue
        child = button_control.GetChildByPath("/" + state_name)
        if child is not None:
            apply_nineslice_to_control(child, lrtb)
