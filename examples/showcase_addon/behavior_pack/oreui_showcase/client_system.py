# -*- coding: utf-8 -*-
"""Ore UI v2 Live NetEase 3.11 Client System & Showcase Controller (Python 2.7).

本项目使用 PyreactMC 客户端 UI 框架。
"""

import mod.client.extraClientApi as clientApi
import pyreact
import oreui

oreui.configure_pyreact(pyreact)

from .boards import build_board

ClientSystem = clientApi.GetClientSystemCls()

_ACTIVE_SYSTEM = [None]
_CURRENT_BOARD = ["t1_b1"]


def get_showcase_system():
    return _ACTIVE_SYSTEM[0]


def show_board(board_id="calibration", props=None):
    """Switch the active Ore UI showcase screen live via MCDK execute_code."""
    _CURRENT_BOARD[0] = board_id
    element = build_board(board_id, props)
    pyreact.navigator.reset(element)
    return {
        "ok": True,
        "board_id": board_id,
        "screen_size": list(get_screen_metrics().get("screen_size", [0, 0])),
    }


def get_screen_metrics():
    """Return exact NetEase 3.11 GetScreenSize, GetScreenViewInfo & SafeArea metrics."""
    game = clientApi.GetEngineCompFactory().CreateGame(clientApi.GetLevelId())
    screen_size = game.GetScreenSize()
    view_info = game.GetScreenViewInfo()
    safe_size = pyreact.get_safe_area_size()
    safe_insets = pyreact.get_safe_area_insets()
    return {
        "screen_size": [float(screen_size[0]), float(screen_size[1])],
        "view_info": [float(v) for v in view_info] if view_info else None,
        "safe_size": [float(safe_size[0]), float(safe_size[1])] if safe_size else None,
        "safe_insets": list(safe_insets.to_tuple()) if safe_insets else None,
        "board_id": _CURRENT_BOARD[0],
    }


class OreUiShowcaseClientSystem(ClientSystem):
    def __init__(self, namespace, systemName):
        ClientSystem.__init__(self, namespace, systemName)
        _ACTIVE_SYSTEM[0] = self
        pyreact.runtime_init(self, debug=True)
        self.ListenForEvent(
            clientApi.GetEngineNamespace(),
            clientApi.GetEngineSystemName(),
            "UiInitFinished",
            self,
            self.on_ui_init_finished,
        )

    def on_ui_init_finished(self, _args=None):
        pyreact.navigator.push(build_board(_CURRENT_BOARD[0]))

    def Destroy(self):
        if _ACTIVE_SYSTEM[0] is self:
            _ACTIVE_SYSTEM[0] = None
        self.UnListenAllEvents()
