"""Expected Checkpoint A routes from offline/harness/mock_data.js and the edit-world router."""
from itertools import product

CLIENT_SIZES = {2: (1260, 720), 3: (1500, 840), 4: (1920, 1020)}
SETTINGS_MAIN = (
    "accessibility", "keyboard-and-mouse", "controller", "touch", "party", "general", "video",
    "audio", "global_resources", "language", "storage", "account", "view_subscriptions", "creator", "preview",
)
SETTINGS_INGAME = ("game", "multiplayer", "level_texture_pack", "addon") + SETTINGS_MAIN
EDIT_WORLD = ("general", "advanced", "multiplayer", "cheats", "resource-packs", "behavior-packs", "experimental")


def checkpoint_cases():
    for scale, mode in product(CLIENT_SIZES, (2, 1)):
        for board, tabs in (("settings_acc", SETTINGS_MAIN), ("settings_ingame", SETTINGS_INGAME),
                            ("edit_world_adv", EDIT_WORLD)):
            for tab in tabs:
                if board == "edit_world_adv":
                    props = {"initialTab": tab}
                    route = "/edit-world/world-2/" + tab
                else:
                    props = {"initialCategory": tab, "inGame": board == "settings_ingame"}
                    route = "/oreui-settings/" + tab
                yield {
                    "case": f"{board}_{tab}_{scale}x_im{mode}",
                    "board": board, "tab": tab, "props": props, "route": route,
                    "size": CLIENT_SIZES[scale], "scale": scale, "mode": mode,
                }
