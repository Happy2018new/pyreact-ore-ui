# -*- coding: utf-8 -*-
"""Layer 3 Final UI Screens for Bedrock 1.26.71 Storage Management (`/storage/*`, Python 2.7)."""

from ..core.pyreact_bridge import get_pyreact
from ..templates.storage_manager import (
    StorageConversionResultTemplate,
    StorageListTemplate,
    StorageManageOldWorldTemplate,
    StorageManageWorldTemplate,
)

pr = get_pyreact()

__all__ = [
    "StorageListScreen",
    "StorageManageWorldScreen",
    "StorageManageOldWorldScreen",
    "StorageConversionResultScreen",
]


@pr.Component
def StorageListScreen(categoryType=None, storageType=None, onBack=None, **options):
    """Official `/storage/list/:type` final route screen."""
    eff_type = categoryType or storageType or options.pop("type", None) or "worlds"
    return StorageListTemplate(
        categoryType=eff_type,
        onBack=onBack,
        **options
    )


@pr.Component
def StorageManageWorldScreen(worldId=None, world=None, onBack=None, onDeleteWorld=None, **options):
    """Official `/storage/manage/world/:worldId?` final route screen."""
    return StorageManageWorldTemplate(
        worldId=worldId,
        world=world,
        onBack=onBack,
        onDeleteWorld=onDeleteWorld,
        **options
    )


@pr.Component
def StorageManageOldWorldScreen(categoryType=None, storageType=None, worldId=None,
                                world=None, onBack=None, onConvert=None, **options):
    """Official `/storage/manage/:type?/:worldId?` final route screen."""
    eff_type = categoryType or storageType or options.pop("type", None) or "legacyWorlds"
    return StorageManageOldWorldTemplate(
        categoryType=eff_type,
        worldId=worldId,
        world=world,
        onBack=onBack,
        onConvert=onConvert,
        **options
    )


@pr.Component
def StorageConversionResultScreen(categoryType=None, storageType=None, worldId=None,
                                  errorCode=None, onClose=None, onPlayNow=None,
                                  onBack=None, **options):
    """Official `/storage/conversion-result/:type?/:worldId?` final route screen."""
    eff_type = categoryType or storageType or options.pop("type", None) or "legacyWorlds"
    return StorageConversionResultTemplate(
        categoryType=eff_type,
        worldId=worldId,
        errorCode=errorCode,
        onClose=onClose,
        onPlayNow=onPlayNow,
        onBack=onBack,
        **options
    )
