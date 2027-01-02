# -*- coding: utf-8 -*-
"""Pyreact Ore UI v2 — Bedrock 1.26.71 Pixel-Accurate Ore UI Library for NetEase ModSDK.

本项目使用 PyreactMC 客户端 UI 框架。
"""

from .core import configure_pyreact, get_pyreact
from .template_services import TemplateServices
from . import tokens
from . import core

__version__ = "2.0.0-alpha"

__all__ = [
    "__version__",
    "configure_pyreact",
    "get_pyreact",
    "TemplateServices",
    "tokens",
    "core",
]
