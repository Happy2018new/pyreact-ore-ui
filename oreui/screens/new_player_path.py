# -*- coding: utf-8 -*-
"""Layer 3 Final UI Screens for Bedrock 1.26.71 New Player Path (`/new-player-path/*`, Python 2.7)."""

from ..core.pyreact_bridge import get_pyreact
from ..templates.new_player_path import (
    DIFF_NORMAL,
    MODE_SURVIVAL,
    NewPlayerPathCharacterSelectorTemplate,
    NewPlayerPathModeTemplate,
    NewPlayerPathRedirectTemplate,
    NewPlayerPathSignInTemplate,
    NewPlayerPathSummaryTemplate,
    NewPlayerPathSurvivalDifficultyTemplate,
    NewPlayerPathTouchControlSelectionTemplate,
    NewPlayerPathTutorialTemplate,
)

pr = get_pyreact()


@pr.Component
def NewPlayerPathRedirectScreen(**options):
    """Official `/new-player-path` redirect screen."""
    return NewPlayerPathRedirectTemplate(**options)


@pr.Component
def NewPlayerPathModeScreen(onBack=None, onSelectMode=None, **options):
    """Official `/new-player-path/mode` final route screen."""
    return NewPlayerPathModeTemplate(onBack=onBack, onSelectMode=onSelectMode, **options)


@pr.Component
def NewPlayerPathTutorialScreen(onBack=None, onSkip=None, onSurvey=None, onProceed=None, **options):
    """Official `/new-player-path/tutorial` final route screen."""
    return NewPlayerPathTutorialTemplate(
        onBack=onBack,
        onSkip=onSkip,
        onSurvey=onSurvey,
        onProceed=onProceed,
        **options
    )


@pr.Component
def NewPlayerPathSurvivalDifficultyScreen(onBack=None, onSelectDifficulty=None, **options):
    """Official `/new-player-path/survival/difficulty` final route screen."""
    return NewPlayerPathSurvivalDifficultyTemplate(
        onBack=onBack,
        onSelectDifficulty=onSelectDifficulty,
        **options
    )


@pr.Component
def NewPlayerPathCharacterSelectorScreen(mode=MODE_SURVIVAL, difficulty=DIFF_NORMAL,
                                         onBack=None, onSkip=None, onNext=None, **options):
    """Official `/new-player-path/character-selector/:mode/:difficulty` final route screen."""
    return NewPlayerPathCharacterSelectorTemplate(
        mode=mode,
        difficulty=difficulty,
        onBack=onBack,
        onSkip=onSkip,
        onNext=onNext,
        **options
    )


@pr.Component
def NewPlayerPathTouchControlSelectionScreen(mode=MODE_SURVIVAL, difficulty=DIFF_NORMAL,
                                             onBack=None, onSkip=None, onConfirm=None, **options):
    """Official `/new-player-path/:mode/:difficulty/touch-control-selection` final route screen."""
    return NewPlayerPathTouchControlSelectionTemplate(
        mode=mode,
        difficulty=difficulty,
        onBack=onBack,
        onSkip=onSkip,
        onConfirm=onConfirm,
        **options
    )


@pr.Component
def NewPlayerPathSignInScreen(mode=MODE_SURVIVAL, difficulty=DIFF_NORMAL,
                              onBack=None, onSkip=None, onLater=None, onSignIn=None, **options):
    """Official `/new-player-path/sign-in/:mode/:difficulty` final route screen."""
    return NewPlayerPathSignInTemplate(
        mode=mode,
        difficulty=difficulty,
        onBack=onBack,
        onSkip=onSkip,
        onLater=onLater,
        onSignIn=onSignIn,
        **options
    )


@pr.Component
def NewPlayerPathSummaryScreen(mode=MODE_SURVIVAL, difficulty=DIFF_NORMAL,
                               onBack=None, onStartWorld=None, **options):
    """Official `/new-player-path/summary/:mode/:difficulty` final route screen."""
    return NewPlayerPathSummaryTemplate(
        mode=mode,
        difficulty=difficulty,
        onBack=onBack,
        onStartWorld=onStartWorld,
        **options
    )


__all__ = [
    "NewPlayerPathCharacterSelectorScreen",
    "NewPlayerPathModeScreen",
    "NewPlayerPathRedirectScreen",
    "NewPlayerPathSignInScreen",
    "NewPlayerPathSummaryScreen",
    "NewPlayerPathSurvivalDifficultyScreen",
    "NewPlayerPathTouchControlSelectionScreen",
    "NewPlayerPathTutorialScreen",
]
