# -*- coding: utf-8 -*-
"""Ore UI v2 spacing, layout, layering & timing tokens for NetEase ModSDK (Python 2.7).

Mathematical invariant from Bedrock 1.26.71 (`index.js` + live `:4173/harness/` DOM):
  - Ore UI sets `html.fontSize = 5 * guiScale` physical pixels.
  - NetEase JsonUI logical coordinates are `physical_px / guiScale`.
  - Therefore `1.0 rem == 5.0` JsonUI logical pixels (`0.2 rem == 1.0` logical px,
    `0.1 rem == 0.5` logical px hairline).
"""

LOGICAL_PX_PER_REM = 5.0

SPACING = {
    "0": 0.0,
    "half": 0.5,     # 0.1rem Renoir centerline hairline
    "px": 1.0,       # 0.2rem (1 logical pixel border / bevel)
    "0_5": 2.0,      # 0.4rem
    "1": 4.0,        # 0.8rem (base unit)
    "1_5": 6.0,      # 1.2rem
    "2": 8.0,        # 1.6rem
    "3": 12.0,       # 2.4rem
    "4": 16.0,       # 3.2rem
    "5": 20.0,       # 4.0rem
    "6": 24.0,       # 4.8rem
    "8": 32.0,       # 6.4rem
    "10": 40.0,      # 8.0rem
    "12": 48.0,      # 9.6rem
}

# Verified live DOM metrics from `:4173/harness/` (in NetEase JsonUI logical pixels)
LAYOUT = {
    "header_height": 24.0,           # 4.8rem total header height (22px face + 2px lip)
    "header_face_height": 22.0,      # 4.4rem #e6e8eb header surface
    "header_lip_height": 2.0,        # 0.4rem #b1b2b5 bottom lip
    "footer_height": 24.0,           # 4.8rem bottom action bar
    "sidebar_ratio_split": 1.0 / 3.0,  # Exact 33.333% / 66.667% two-column split
    "sidebar_width_pc": 128.0,       # Fallback fixed sidebar width when unsplit
    "sidebar_width_compact": 100.0,  # Compact tablet sidebar fallback
    "side_menu_row_height": 24.0,    # 4.8rem SideMenu list row
    "option_row_min_height": 32.0,   # 6.4rem OptionPanel row minimum height
    "button_height_sm": 16.0,        # 3.2rem compact button
    "button_height_md": 20.0,        # 4.0rem header/inline button
    "button_height_lg": 24.0,        # 4.8rem standard Ore UI / EditWorld CTA & action button
    "button_bevel_bottom": 2.0,      # 0.4rem 3D bottom lip & press sink offset
    "button_border": 1.0,            # 0.2rem dark outer border
    "input_height": 24.0,            # 4.8rem standard OreTextField / SearchBar / Dropdown
    "input_height_compact": 20.0,    # 4.0rem compact Editor / toolbar input
    "switch_width": 30.0,            # 6.0rem switch total width
    "switch_height": 16.0,           # 3.2rem switch total height (with protruding thumb)
    "switch_track_height": 14.0,     # 2.8rem switch recessed track height (y=2..16)
    "switch_track_left": 1.0,        # 0.2rem margin inside the track's layout box
    "switch_thumb": 16.0,            # 3.2rem protruding 3D switch thumb (16x16)
    "checkbox_size": 12.0,           # 2.4rem checkbox square
    "radio_size": 12.0,              # 2.4rem diamond radio indicator
    "slider_track_height": 6.0,      # 1.2rem slider bar height
    "slider_thumb_width": 16.0,      # 3.2rem protruding 3D slider thumb width
    "slider_thumb_height": 16.0,     # 3.2rem protruding 3D slider thumb height
    "slider_inset": 8.0,             # thumb_w / 2 effective travel inset
    "scrollbar_width_pc": 6.0,       # 1.2rem PC 3D MouseScrollbar thumb width
    "scrollbar_inset_pc": 2.0,       # 0.4rem right inset of PC scrollbar column
    "scrollbar_gutter_pc": 10.0,     # Right content clearance for PC scrollbar
    "scrollbar_width_touch": 3.0,    # 0.6rem TouchScrollbar indicator
    "icon_xs": 8.0,                  # 1.6rem
    "icon_sm": 10.0,                 # 2.0rem
    "icon_md": 12.0,                 # 2.4rem standard Settings / SideMenu icon
    "icon_lg": 16.0,                 # 3.2rem
    "icon_xl": 24.0,                 # 4.8rem
    "item_slot_size": 18.0,          # 3.6rem Gameplay inventory slot
    "divider_height": 2.0,           # 0.4rem 2px groove divider (#333334 + #5a5b5c)
    "modal_max_width": 260.0,        # 52.0rem standard confirmation dialog
    "drawer_width": 176.0,           # 35.2rem right-side social/friends drawer
}

# Global JsonUI Layering Budget (Section 3.5.1 — prevents layer:100 scrollbar bleed-through)
LAYERS = {
    "flow": 1,
    "flow_raised": 10,
    "badge": 30,
    "top_shadow": 40,
    "scrollbar": 100,
    "sticky": 200,
    "dropdown": 500,
    "tooltip": 520,
    "drawer": 800,
    "modal_base": 1000,
    "modal_step": 200,
    "toast": 2000,
}

BREAKPOINTS = {
    "mobile": 360.0,
    "tablet": 480.0,
    "desktop": 640.0,
}

DURATION = {
    "instant": 0.0,
    "fast": 0.10,
    "normal": 0.18,
    "slow": 0.28,
    "drawer": 0.22,
    "modal": 0.16,
}


def rem_to_px(rem_value, scale=1.0):
    """Convert Ore UI `rem` units to JsonUI logical pixels."""
    return float(rem_value) * LOGICAL_PX_PER_REM * float(scale)
