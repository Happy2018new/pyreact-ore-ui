# -*- coding: utf-8 -*-
"""Ore UI v2 Showcase Addon modMain (strict Python 2.7, NetEase ModSDK)."""

from mod.common.mod import Mod
import mod.client.extraClientApi as clientApi


@Mod.Binding(name="oreui_showcase", version="2.0.0")
class OreUiShowcaseMod(object):
    def __init__(self):
        pass

    @Mod.InitClient()
    def init_client(self):
        clientApi.RegisterSystem(
            "oreui_showcase",
            "OreUiShowcaseClient",
            "oreui_showcase.client_system.OreUiShowcaseClientSystem",
        )

    @Mod.DestroyClient()
    def destroy_client(self):
        pass
