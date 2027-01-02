# -*- coding: utf-8 -*-
# pylint: disable=unexpected-keyword-arg,E1123
"""Official Bedrock 1.26.71 New Player Path Onboarding Templates (Python 2.7, client-side).

Implements all 8 official New Player Path routes & templates with full B / C / D
experiment flag routing (`vanilla.ab.newPlayerPathV3.{B,C,D}.*`) and exact Mojang
telemetry + world creation/launch sequences:
  1. `NewPlayerPathRedirectTemplate` (`/new-player-path` -> `/new-player-path/mode`)
  2. `NewPlayerPathModeTemplate` (`/new-player-path/mode`, Mojang `T0`)
  3. `NewPlayerPathTutorialTemplate` (`/new-player-path/tutorial`, Mojang `K0`)
  4. `NewPlayerPathSurvivalDifficultyTemplate` (`/new-player-path/survival/difficulty`, Mojang `M0`)
  5. `NewPlayerPathCharacterSelectorTemplate` (`/new-player-path/character-selector/:mode/:difficulty`, Mojang `u0`)
  6. `NewPlayerPathTouchControlSelectionTemplate` (`/new-player-path/:mode/:difficulty/touch-control-selection`, Mojang `U0` + `H0`)
  7. `NewPlayerPathSignInTemplate` (`/new-player-path/sign-in/:mode/:difficulty`, Mojang `B0`)
  8. `NewPlayerPathSummaryTemplate` (`/new-player-path/summary/:mode/:difficulty`, Mojang `G0`)
"""

from functools import partial

from ..components import (
    OreButton,
    OreNavigationBar,
    OreRadio,
    OreSnackbarHost,
    OreText,
    OreToastHost,
)
from ..components.containers import _split_background
from ..core import (
    NativeOreClipPanel,
    NativeOrePressable,
    OreAssetImage,
    OrePortalHost,
    OreSkinPreloader,
    get_pyreact,
    is_touch_mode,
    palette_color,
    rgba_to_color,
    use_input_mode,
    use_navigation_stack,
    use_viewport,
)
from ..core._page_cache import coerce_utf8_bytes
from ..template_services import resolve_template_services
from ..tokens.spacing import LAYERS
from .wizard_shell import (
    ChoiceCardGridTemplate,
    FeaturePromoSplitCard,
    OnboardingSummaryTemplate,
    SkipHeaderButton,
    WizardStepLayout,
    fire_button_telemetry,
    read_batch2_fixture,
    render_main_menu_fallback,
    resolve_feature_flag,
)

pr = get_pyreact()

MODE_SURVIVAL = 0
MODE_CREATIVE = 1

DIFF_PEACEFUL = 0
DIFF_EASY = 1
DIFF_NORMAL = 2
DIFF_HARD = 3

VARIANT_B = "vanilla.ab.newPlayerPathV3.B.noSignInScreen"
VARIANT_C = "vanilla.ab.newPlayerPathV3.C.allScreens"
VARIANT_D = "vanilla.ab.newPlayerPathV3.D.noControlScreen"
FLAG_TUTORIAL_MODE = "vanilla.newPlayerPath.tutorialMode"

_DIMMER_RGBA = (208.0 / 255.0, 209.0 / 255.0, 212.0 / 255.0, 1.0)
_CARD_BG_RGBA = (49.0 / 255.0, 50.0 / 255.0, 51.0 / 255.0, 1.0)
_ROW_TOP_BEVEL_RGBA = (70.0 / 255.0, 71.0 / 255.0, 72.0 / 255.0, 1.0)
_ROW_BOT_BEVEL_RGBA = (29.0 / 255.0, 30.0 / 255.0, 31.0 / 255.0, 1.0)

_DEFAULT_CHARACTERS = (
    {"id": "6c8f57cb-fb91-42d2-b621-cd806784cdab", "name": "Steve", "thumb": "hbui/steve-thumb", "doll": "hbui/steve-doll"},
    {"id": "b789cb38-5f14-4dc9-be15-e10dc52ba91b", "name": "Alex", "thumb": "hbui/alex-thumb", "doll": "hbui/alex-doll"},
    {"id": "2e662265-1aab-40ce-80c2-934a0a20d41a", "name": "Ari", "thumb": "hbui/ari-thumb", "doll": "hbui/ari-doll"},
    {"id": "399bae94-f074-4d64-af8a-b4634ef0fc15", "name": "Efe", "thumb": "hbui/efe-thumb", "doll": "hbui/efe-doll"},
    {"id": "a40ade20-c28a-4d34-973b-233ec1284d5a", "name": "Kai", "thumb": "hbui/kai-thumb", "doll": "hbui/kai-doll"},
    {"id": "fd5c1e0a-5ba3-4467-951b-17103e740a94", "name": "Makena", "thumb": "hbui/makena-thumb", "doll": "hbui/makena-doll"},
    {"id": "f15a3e5c-26ce-48fc-a2b1-080d18d2acfa", "name": "Noor", "thumb": "hbui/noor-thumb", "doll": "hbui/noor-doll"},
    {"id": "a3dd013e-2f63-4379-b17e-3c35450305ca", "name": "Sunny", "thumb": "hbui/sunny-thumb", "doll": "hbui/sunny-doll"},
    {"id": "820a57a6-6eb4-4c1a-9a8d-328c107b477d", "name": "Zuri", "thumb": "hbui/zuri-thumb", "doll": "hbui/zuri-doll"},
)

_CHAR_BY_ID = dict((c["id"], c) for c in _DEFAULT_CHARACTERS)

_DIFFICULTY_META = {
    DIFF_PEACEFUL: {
        "key": "peaceful",
        "button": "Peaceful",
        "title": "和平",
        "description": "没有敌对生物，只会生成一些中立生物。",
        "image": "hbui/peaceful_200x120",
        "icon": "hbui/peaceful_14x14",
        "p1": "探索一个充满神秘的待揭开世界。",
        "p2": "这个世界设置为和平模式 - 无所畏惧地探索，免受怪物侵扰。",
    },
    DIFF_EASY: {
        "key": "easy",
        "button": "Easy",
        "title": "简单",
        "description": "会生成敌对生物，但对玩家造成的伤害较少。",
        "image": "hbui/easy_200x120",
        "icon": "hbui/easy_14x14",
        "p1": "探索一个充满神秘的待揭开世界。",
        "p2": "这个世界设置为简单模式 - 怪物造成的伤害较小。但它们仍会伤害你。",
    },
    DIFF_NORMAL: {
        "key": "normal",
        "button": "Normal",
        "title": "一般",
        "description": "会生成敌对生物，并对玩家造成标准伤害。",
        "image": "hbui/normal_200x120",
        "icon": "hbui/normal_14x12",
        "p1": "探索一个充满危险怪物和神秘的待揭开世界。",
        "p2": "这个世界设置为一般模式 - 怪物会追赶你，但你能够应对它们。",
    },
    DIFF_HARD: {
        "key": "hard",
        "button": "Hard",
        "title": "困难",
        "description": "会生成敌对生物，且对玩家造成的伤害增加。",
        "image": "hbui/hard_200x120",
        "icon": "hbui/hard_14x14",
        "p1": "探索一个充满危险怪物和神秘的待揭开世界。",
        "p2": "这个世界设置为困难模式 - 你会受到怪物的更多伤害。",
    },
}

_TOUCH_CONTROL_SCHEMES = (
    {
        "id": "touch",
        "label": "通过摇杆与轻触进行互动",
        "summaryLabel": "摇杆和轻触",
        "info": "拖动摇杆进行移动。拖动其他任何位置四处浏览。轻触并按住方块可与它们进行互动。",
        "preview": "textures/pyreact_ore/hbui/video_touch",
    },
    {
        "id": "classic",
        "label": "通过方向键与轻触进行互动",
        "summaryLabel": "方向键和轻触",
        "info": "轻触箭头进行移动。拖动其他任何位置四处浏览。轻触并按住方块可与它们进行互动。",
        "preview": "textures/pyreact_ore/hbui/video_classic",
    },
    {
        "id": "crosshair",
        "label": "通过摇杆与瞄准十字线",
        "summaryLabel": "摇杆和十字准线",
        "info": "拖动摇杆进行移动。拖动其他任何位置四处浏览。使用瞄准十字线和按钮与方块进行互动。",
        "preview": "textures/pyreact_ore/hbui/video_crosshair",
    },
)

_TOUCH_SCHEME_BY_ID = dict((s["id"], s) for s in _TOUCH_CONTROL_SCHEMES)


def _to_int(value, default_val):
    if isinstance(value, bool):
        return int(default_val)
    if isinstance(value, (int, long)):
        return int(value)
    s = coerce_utf8_bytes(value or "").strip()
    if s.isdigit():
        return int(s)
    return int(default_val)


def _resolve_npp_variant(services, variant_override=None):
    """Mirror Mojang `ZZ()` returning `'B'`, `'C'`, `'D'`, or `'no-variant'`."""
    if variant_override in ("B", "C", "D", "no-variant"):
        return variant_override
    if variant_override == VARIANT_B or resolve_feature_flag(services, VARIANT_B, False):
        return "B"
    if variant_override == VARIANT_C or resolve_feature_flag(services, VARIANT_C, False):
        return "C"
    if variant_override == VARIANT_D or resolve_feature_flag(services, VARIANT_D, False):
        return "D"
    return "no-variant"


def _is_user_signed_in(services):
    b2, ctx = read_batch2_fixture(services)
    ua = b2.get("userAccount") or {}
    if "isLoggedIn" in ctx:
        logged_in = bool(ctx["isLoggedIn"])
    else:
        logged_in = bool(ua.get("isLoggedInWithMicrosoftAccount", True))
    plat_in = bool(ua.get("isSignedInPlatformNetwork", True))
    return logged_in and plat_in


def _resolve_player_name(services, explicit_name=None):
    if explicit_name:
        return coerce_utf8_bytes(explicit_name)
    b2, _ctx = read_batch2_fixture(services)
    ua = b2.get("userAccount") or {}
    prof = b2.get("xblPlayerProfile") or {}
    return coerce_utf8_bytes(ua.get("gamertag") or prof.get("name") or "SteveBuilder")


def _start_new_player_world(services, world_id="world-1"):
    """Mirror Mojang `$Z`: addWorld -> saveLocalWorld('world-1') -> startLocalWorld('world-1')."""
    wid = coerce_utf8_bytes(world_id or "world-1")
    services.call("vanilla.worldEditor", "addWorld")
    services.call("vanilla.worldEditor", "saveLocalWorld", wid)
    services.call("vanilla.worldStartup", "startLocalWorld", wid)


def _route_after_mode_or_difficulty(mode_i, diff_i, variant, touch_active, signed_in):
    """Exact Mojang `T0` (Creative) & `M0` (Difficulty) next-route decision."""
    if variant == "C":
        if signed_in:
            return ("character-selector", "/new-player-path/character-selector/%d/%d" % (mode_i, diff_i))
        return ("sign-in", "/new-player-path/sign-in/%d/%d" % (mode_i, diff_i))
    if variant in ("B", "D"):
        return ("character-selector", "/new-player-path/character-selector/%d/%d" % (mode_i, diff_i))
    if touch_active:
        return ("touch", "/new-player-path/%d/%d/touch-control-selection" % (mode_i, diff_i))
    return ("start-world", None)


def _render_npp_transition(transition, services, options):
    if not transition:
        return None
    kind = transition.get("kind")
    mode_i = transition.get("mode", MODE_SURVIVAL)
    diff_i = transition.get("difficulty", DIFF_NORMAL)
    if kind == "main-menu":
        return render_main_menu_fallback(services=services, **options)
    if kind == "mode":
        return NewPlayerPathModeTemplate(services=services, **options)
    if kind == "tutorial":
        return NewPlayerPathTutorialTemplate(services=services, **options)
    if kind == "difficulty":
        return NewPlayerPathSurvivalDifficultyTemplate(services=services, **options)
    if kind == "sign-in":
        return NewPlayerPathSignInTemplate(mode=mode_i, difficulty=diff_i, services=services, **options)
    if kind == "character-selector":
        return NewPlayerPathCharacterSelectorTemplate(mode=mode_i, difficulty=diff_i, services=services, **options)
    if kind == "touch":
        return NewPlayerPathTouchControlSelectionTemplate(mode=mode_i, difficulty=diff_i, services=services, **options)
    if kind == "summary":
        return NewPlayerPathSummaryTemplate(
            mode=mode_i,
            difficulty=diff_i,
            touchControlScheme=transition.get("touchControlScheme"),
            services=services,
            **options
        )
    return None


# =============================================================================
# 1. NewPlayerPathRedirectTemplate (`/new-player-path` -> `/new-player-path/mode`)
# =============================================================================

@pr.Component
def NewPlayerPathRedirectTemplate(services=None, **options):
    """Official Bedrock 1.26.71 `/new-player-path` redirect to `/new-player-path/mode`."""
    svc = resolve_template_services(services)

    def _redirect():
        svc.navigate("/new-player-path/mode", replace=True)
        return None

    pr.use_effect(_redirect, ())
    return NewPlayerPathModeTemplate(services=svc, **options)


# =============================================================================
# 2. NewPlayerPathModeTemplate (`/new-player-path/mode`, Mojang `T0`)
# =============================================================================

@pr.Component
def NewPlayerPathModeTemplate(showTutorialCard=None, variant=None, onBack=None,
                              onSelectMode=None, services=None, **options):
    """Official Bedrock 1.26.71 `T0` `/new-player-path/mode` Survival/Creative picker."""
    svc = resolve_template_services(services)
    live_input = use_input_mode()
    touch_active = is_touch_mode(options.get("inputMode", live_input))
    transition, set_transition = pr.use_state(None)

    def _mount_route():
        svc.navigate("/new-player-path/mode", replace=True)
        return None

    pr.use_effect(_mount_route, ())

    eff_variant = _resolve_npp_variant(svc, variant)
    show_tut = (
        bool(showTutorialCard) if showTutorialCard is not None
        else resolve_feature_flag(svc, FLAG_TUTORIAL_MODE, False)
    )

    def _handle_back():
        if callable(onBack):
            onBack()
            return
        svc.navigate("/main-menu", replace=True)
        set_transition({"kind": "main-menu"})

    def _pick_mode(mode_i, is_tutorial=False):
        btn_name = "TutorialCard" if is_tutorial else ("CreativeCard" if mode_i == MODE_CREATIVE else "SurvivalCard")
        fire_button_telemetry(svc, "NewPlayerPathModeScreen_%sButton_OreUI" % btn_name, {})
        svc.call("vanilla.newPlayerChoices", "setIsCreative", bool(mode_i == MODE_CREATIVE))
        if callable(onSelectMode):
            onSelectMode(mode_i, is_tutorial)
            return
        if mode_i == MODE_SURVIVAL:
            if is_tutorial:
                svc.navigate("/new-player-path/tutorial", replace=False)
                set_transition({"kind": "tutorial"})
            else:
                svc.navigate("/new-player-path/survival/difficulty", replace=False)
                set_transition({"kind": "difficulty"})
            return
        kind, next_route = _route_after_mode_or_difficulty(
            MODE_CREATIVE, DIFF_NORMAL, eff_variant, touch_active, _is_user_signed_in(svc),
        )
        if kind == "start-world":
            _start_new_player_world(svc)
            return
        svc.navigate(next_route, replace=False)
        set_transition({"kind": kind, "mode": MODE_CREATIVE, "difficulty": DIFF_NORMAL})

    next_view = _render_npp_transition(transition, svc, options)
    if next_view is not None:
        return next_view

    cards = []
    if show_tut:
        cards.append({
            "id": "tutorial",
            "title": "教程",
            "description": "借助游戏内的引导和支持，探索一个神秘奇幻的世界。",
            "imageTexture": "hbui/survival_tutorial",
            "iconTexture": "hbui/survival_14x14",
            "onClick": partial(_pick_mode, MODE_SURVIVAL, True),
        })
    cards.append({
        "id": "survival",
        "testId": "new-player-path-route-mode/survival",
        "title": "生存",
        "description": "探索自己建造、收集、制作的神秘世界，与怪物战斗。",
        "imageTexture": "hbui/survival_214x111",
        "iconTexture": "hbui/survival_14x14",
        "onClick": partial(_pick_mode, MODE_SURVIVAL, False),
    })
    cards.append({
        "id": "creative",
        "title": "创造",
        "description": "建造、探索，无拘无束。你可以飞翔，并拥有无穷的材料，还不会被怪物伤害。",
        "imageTexture": "hbui/creative_214x111",
        "iconTexture": "hbui/creative_14x14",
        "onClick": partial(_pick_mode, MODE_CREATIVE, False),
    })

    return ChoiceCardGridTemplate(
        title="游戏模式",
        cards=cards,
        onBack=_handle_back,
        maxRowWidth=540.0 if show_tut else 396.0,
        artAspectRatio=0.556,
        artHeight=None if show_tut else 109.0,
        artNaturalSize=None if show_tut else (214.0, 111.0),
        backdropTexture=options.get("backdropTexture", "hbui/background-main"),
    )


# =============================================================================
# 3. NewPlayerPathTutorialTemplate (`/new-player-path/tutorial`, Mojang `K0`)
# =============================================================================

@pr.Component
def NewPlayerPathTutorialTemplate(onBack=None, onSkip=None, onSurvey=None,
                                  onProceed=None, services=None, **options):
    """Official Bedrock 1.26.71 `K0` `/new-player-path/tutorial` survey & proceed screen."""
    svc = resolve_template_services(services)
    transition, set_transition = pr.use_state(None)

    def _mount_route():
        svc.navigate("/new-player-path/tutorial", replace=True)
        return None

    pr.use_effect(_mount_route, ())

    def _handle_back():
        if callable(onBack):
            onBack()
            return
        svc.navigate("/main-menu", replace=True)
        set_transition({"kind": "main-menu"})

    def _handle_skip():
        fire_button_telemetry(svc, "NewPlayerPathTutorialScreen_SkipButton_OreUI", {})
        if callable(onSkip):
            onSkip()
            return
        svc.navigate("/new-player-path/survival/difficulty", replace=True)
        set_transition({"kind": "difficulty"})

    def _handle_survey():
        fire_button_telemetry(svc, "NewPlayerPathTutorialScreen_SurveyButton_OreUI", {})
        svc.call("vanilla.webBrowserFacet", "openLink", "NewPlayerPathTutorialSurvey")
        if callable(onSurvey):
            onSurvey()

    def _handle_proceed():
        fire_button_telemetry(svc, "NewPlayerPathTutorialScreen_ProceedButton_OreUI", {})
        if callable(onProceed):
            onProceed()
            return
        svc.navigate("/new-player-path/survival/difficulty", replace=True)
        set_transition({"kind": "difficulty"})

    next_view = _render_npp_transition(transition, svc, options)
    if next_view is not None:
        return next_view

    copy_col = pr.Panel(
        style=pr.Style(
            flexGrow=1,
            flexShrink=1,
            paddingTop=16.0,
            flexDirection=pr.FlexDirection.column,
            gap=8.0,
        ),
        children=[
            OreText(
                content="该功能仍在早期开发阶段，我们非常期待大家的反馈建议。",
                variant="subtitle",
                color=rgba_to_color(_DIMMER_RGBA),
            ),
            OreText(
                content="请填写下方的调查问卷，帮助我们赋予 Minecraft 更多趣味内容，为新玩家带来更多乐趣！",
                variant="subtitle",
                color=rgba_to_color(_DIMMER_RGBA),
            ),
        ],
    )

    return WizardStepLayout(
        title="帮助设计教程世界",
        onBack=_handle_back,
        onSkip=_handle_skip,
        skipLabel="跳过",
        narrow=False,
        cardWidth=450.0,
        bodyPaddingHorizontal=8.0,
        bodyPaddingVertical=0.0,
        bodyGap=0.0,
        footerGap=6.0,
        horizontalFooter=True,
        backdropTexture=options.get("backdropTexture", "hbui/background-main"),
        children=[
            pr.Panel(
                style=pr.Style(
                    width="100%",
                    height=94.0,
                    flexDirection=pr.FlexDirection.row,
                    alignItems=pr.AlignItems.flex_start,
                    gap=8.0,
                ),
                children=[
                    copy_col,
                    pr.Panel(
                        style=pr.Style(
                            height="100%",
                            justifyContent=pr.JustifyContent.center,
                            flexShrink=0,
                        ),
                        children=OreAssetImage(
                            src="hbui/tutorial_art",
                            width=168.0,
                            height=54.0,
                            fit="fill",
                            smooth=False,
                        ),
                    ),
                ],
            ),
        ],
        footer=[
            OreButton(
                label="回答调查问卷",
                role="secondary",
                icon="ExternalLink",
                onClick=_handle_survey,
                style=pr.Style(flexGrow=1, flexShrink=1, flexBasis=0),
            ),
            OreButton(
                label="游玩生存模式",
                role="primary",
                onClick=_handle_proceed,
                style=pr.Style(flexGrow=1, flexShrink=1, flexBasis=0),
            ),
        ],
    )


# =============================================================================
# 4. NewPlayerPathSurvivalDifficultyTemplate (`/new-player-path/survival/difficulty`, `M0`)
# =============================================================================

@pr.Component
def NewPlayerPathSurvivalDifficultyTemplate(variant=None, onBack=None,
                                            onSelectDifficulty=None,
                                            services=None, **options):
    """Official Bedrock 1.26.71 `M0` `/new-player-path/survival/difficulty` 4-difficulty picker."""
    svc = resolve_template_services(services)
    live_input = use_input_mode()
    touch_active = is_touch_mode(options.get("inputMode", live_input))
    transition, set_transition = pr.use_state(None)

    def _mount_route():
        svc.navigate("/new-player-path/survival/difficulty", replace=True)
        return None

    pr.use_effect(_mount_route, ())

    eff_variant = _resolve_npp_variant(svc, variant)

    def _handle_back():
        if callable(onBack):
            onBack()
            return
        svc.navigate("/main-menu", replace=True)
        set_transition({"kind": "main-menu"})

    def _pick_difficulty(diff_i):
        meta = _DIFFICULTY_META.get(diff_i, _DIFFICULTY_META[DIFF_NORMAL])
        fire_button_telemetry(svc, "NewPlayerPathDifficultyScreen_%sButton_OreUI" % meta["button"], {})
        if callable(onSelectDifficulty):
            onSelectDifficulty(diff_i)
            return
        kind, next_route = _route_after_mode_or_difficulty(
            MODE_SURVIVAL, diff_i, eff_variant, touch_active, _is_user_signed_in(svc),
        )
        if kind == "start-world":
            _start_new_player_world(svc)
            return
        svc.navigate(next_route, replace=False)
        set_transition({"kind": kind, "mode": MODE_SURVIVAL, "difficulty": diff_i})

    next_view = _render_npp_transition(transition, svc, options)
    if next_view is not None:
        return next_view

    cards = []
    for diff_i in (DIFF_PEACEFUL, DIFF_EASY, DIFF_NORMAL, DIFF_HARD):
        meta = _DIFFICULTY_META[diff_i]
        cards.append({
            "id": meta["key"],
            "title": meta["title"],
            "description": meta["description"],
            "imageTexture": meta["image"],
            "iconTexture": meta["icon"],
            "onClick": partial(_pick_difficulty, diff_i),
        })

    return ChoiceCardGridTemplate(
        title="生存难度",
        cards=cards,
        onBack=_handle_back,
        maxRowWidth=610.0,
        artAspectRatio=0.555,
        artHeight=83.0,
        artNaturalSize=(200.0, 120.0),
        artCropLeft=-26.0,
        artCropTop=-14.0,
        backdropTexture=options.get("backdropTexture", "hbui/background-main"),
    )


# =============================================================================
# 5. NewPlayerPathCharacterSelectorTemplate (`/new-player-path/character-selector/:mode/:difficulty`, `u0`)
# =============================================================================

def _build_char_tile(char_item, is_selected, on_pick):
    cid = coerce_utf8_bytes(char_item.get("id") or "")
    thumb = char_item.get("thumb") or (_CHAR_BY_ID.get(cid) or {}).get("thumb") or "hbui/steve-thumb"
    border_col = palette_color("focus_white") if is_selected else palette_color("border_dark")
    return NativeOrePressable(
        key="char_tile_" + cid[:8],
        skinPrefix="btn_neutral",
        pressOffset=0.0,
        sound="random.click",
        onClick=partial(on_pick, cid),
        style=pr.Style(width=26.0, height=26.0, flexShrink=0),
        children=pr.Panel(
            style=pr.Style(width="100%", height="100%", padding=1.0),
            children=[
                pr.Image(color=border_col, style=pr.Style(position=pr.Position.absolute, left=0, top=0, right=0, bottom=0, zIndex=1)),
                OreAssetImage(src=thumb, width=24.0, height=24.0, fit="cover", style=pr.Style(zIndex=2)),
            ],
        ),
    )


@pr.Component
def NewPlayerPathCharacterSelectorTemplate(mode=MODE_SURVIVAL, difficulty=DIFF_NORMAL,
                                           characters=None, variant=None,
                                           playerName=None, onBack=None,
                                           onSkip=None, onNext=None,
                                           services=None, **options):
    """Official Bedrock 1.26.71 `u0` `/new-player-path/character-selector/:mode/:difficulty`."""
    svc = resolve_template_services(services)
    live_input = use_input_mode()
    touch_active = is_touch_mode(options.get("inputMode", live_input))
    mode_i = _to_int(mode, MODE_SURVIVAL)
    diff_i = _to_int(difficulty, DIFF_NORMAL)
    own_route = "/new-player-path/character-selector/%d/%d" % (mode_i, diff_i)

    _b2, ctx = read_batch2_fixture(svc)
    raw = ctx.get("raw_fixture") if isinstance(ctx.get("raw_fixture"), dict) else {}
    choices_ctx = raw.get("vanilla.newPlayerChoices") or ctx.get("vanilla.newPlayerChoices") or {}
    if characters is not None:
        char_list = list(characters)
    elif isinstance(choices_ctx, dict) and choices_ctx.get("selectableCharacters"):
        char_list = list(choices_ctx.get("selectableCharacters"))
    elif options.get("showDefaultRoster", False):
        char_list = list(_DEFAULT_CHARACTERS)
    else:
        char_list = []

    init_sel = coerce_utf8_bytes(
        (choices_ctx.get("selectedCharacterId") if isinstance(choices_ctx, dict) else "")
        or (char_list[0].get("id") if char_list else _DEFAULT_CHARACTERS[0]["id"])
    )
    selected_id, set_selected_id = pr.use_state(init_sel)
    transition, set_transition = pr.use_state(None)

    def _mount_route():
        svc.navigate(own_route, replace=True)
        return None

    pr.use_effect(_mount_route, (own_route,))

    eff_variant = _resolve_npp_variant(svc, variant)

    def _handle_back():
        if callable(onBack):
            onBack()
            return
        svc.navigate("/main-menu", replace=True)
        set_transition({"kind": "main-menu"})

    def _select_character(cid):
        set_selected_id(cid)
        svc.call("vanilla.newPlayerChoices", "setSelectedCharacter", coerce_utf8_bytes(cid))

    def _advance():
        if eff_variant in ("B", "C"):
            if touch_active:
                nxt = "/new-player-path/%d/%d/touch-control-selection" % (mode_i, diff_i)
                svc.navigate(nxt, replace=False)
                set_transition({"kind": "touch", "mode": mode_i, "difficulty": diff_i})
                return
            nxt = "/new-player-path/summary/%d/%d" % (mode_i, diff_i)
            svc.navigate(nxt, replace=False)
            set_transition({"kind": "summary", "mode": mode_i, "difficulty": diff_i})
            return
        if eff_variant == "D":
            nxt = "/new-player-path/summary/%d/%d" % (mode_i, diff_i)
            svc.navigate(nxt, replace=False)
            set_transition({"kind": "summary", "mode": mode_i, "difficulty": diff_i})

    def _handle_skip():
        fire_button_telemetry(svc, "NewPlayerPathRouteCharacterSelectorScreen_SkipButton_OreUI", {})
        if char_list:
            first_id = coerce_utf8_bytes(char_list[0].get("id") or "")
            if first_id:
                svc.call("vanilla.newPlayerChoices", "setSelectedCharacter", first_id)
        if callable(onSkip):
            onSkip(mode_i, diff_i)
            return
        _advance()

    def _handle_next():
        fire_button_telemetry(svc, "NewPlayerPathRouteCharacterSelectorScreen_NextButton_OreUI", {})
        if callable(onNext):
            onNext(mode_i, diff_i, selected_id)
            return
        _advance()

    next_view = _render_npp_transition(transition, svc, options)
    if next_view is not None:
        return next_view

    body_nodes = []
    if char_list:
        row1 = char_list[:5]
        row2 = char_list[5:9]
        body_nodes.append(
            pr.Panel(
                style=pr.Style(width="100%", flexDirection=pr.FlexDirection.column, alignItems=pr.AlignItems.center, gap=4.0),
                children=[
                    pr.Panel(
                        style=pr.Style(flexDirection=pr.FlexDirection.row, justifyContent=pr.JustifyContent.center, gap=4.0),
                        children=[_build_char_tile(c, c.get("id") == selected_id, _select_character) for c in row1],
                    ),
                    pr.Panel(
                        style=pr.Style(flexDirection=pr.FlexDirection.row, justifyContent=pr.JustifyContent.center, gap=4.0),
                        children=[_build_char_tile(c, c.get("id") == selected_id, _select_character) for c in row2],
                    ) if row2 else None,
                ],
            )
        )
    body_nodes.append(
        OreText(
            content="角色选择不影响游戏玩法",
            variant="body",
            color=rgba_to_color(_DIMMER_RGBA),
            align=pr.TextAlignment.center,
        )
    )

    sel_char = _CHAR_BY_ID.get(selected_id)
    doll_tex = (sel_char["doll"] if sel_char is not None else "hbui/steve-doll") if char_list else None
    doll_tid = ("character-doll-" + selected_id) if (char_list and selected_id) else None

    return OnboardingSummaryTemplate(
        title="选择角色",
        playerName=_resolve_player_name(svc, playerName),
        dollTexture=doll_tex,
        dollTestId=doll_tid,
        bodyChildren=body_nodes,
        ctaLabel="下一个",
        ctaTestId="character-selector-next",
        ctaRole="primary",
        ctaSize="md",
        onCta=_handle_next,
        onBack=_handle_back,
        onSkip=_handle_skip,
        skipLabel="跳过",
        cardWidth=180.0 if char_list else 97.5,
        dollColWidth=63.5,
        columnGap=6.0,
        nametagAlign="flex_end",
        bodyPaddingTop=8.0 if char_list else 22.0,
        bodyPaddingBottom=8.0,
        backdropTexture=options.get("backdropTexture", "hbui/background-main"),
    )


# =============================================================================
# 6. NewPlayerPathTouchControlSelectionTemplate (`/new-player-path/:mode/:difficulty/touch-control-selection`, `U0` + `H0`)
# =============================================================================

@pr.Component
def NewPlayerPathTouchControlSelectionTemplate(mode=MODE_SURVIVAL, difficulty=DIFF_NORMAL,
                                               initialScheme="touch", variant=None,
                                               onBack=None, onSkip=None, onConfirm=None,
                                               services=None, **options):
    """Official Bedrock 1.26.71 `U0` + `H0` `/new-player-path/:mode/:difficulty/touch-control-selection`."""
    svc = resolve_template_services(services)
    vp = use_viewport()
    mode_i = _to_int(mode, MODE_SURVIVAL)
    diff_i = _to_int(difficulty, DIFF_NORMAL)
    own_route = "/new-player-path/%d/%d/touch-control-selection" % (mode_i, diff_i)
    eff_variant = _resolve_npp_variant(svc, variant)

    init_id = coerce_utf8_bytes(initialScheme or "touch")
    if init_id not in _TOUCH_SCHEME_BY_ID:
        init_id = "touch"
    selected, set_selected = pr.use_state(init_id)
    transition, set_transition = pr.use_state(None)

    def _mount_route():
        svc.navigate(own_route, replace=True)
        return None

    pr.use_effect(_mount_route, (own_route,))

    def _handle_back():
        if callable(onBack):
            onBack()
            return
        svc.navigate("/main-menu", replace=True)
        set_transition({"kind": "main-menu"})

    use_navigation_stack(_handle_back)

    def _handle_skip():
        fire_button_telemetry(svc, "NewPlayerPathRouteTouchControlsSelectionScreen_SkipButton_OreUI", {})
        if callable(onSkip):
            onSkip(mode_i, diff_i)
            return
        if eff_variant in ("B", "C"):
            nxt = "/new-player-path/summary/%d/%d" % (mode_i, diff_i)
            svc.navigate(nxt, replace=False)
            set_transition({"kind": "summary", "mode": mode_i, "difficulty": diff_i, "touchControlScheme": "touch"})

    def _handle_confirm():
        fire_button_telemetry(svc, "NewPlayerPathRouteTouchControlsSelectionScreen_NextButton_OreUI", {})
        if callable(onConfirm):
            onConfirm(mode_i, diff_i, selected)
            return
        if eff_variant in ("B", "C", "D"):
            nxt = "/new-player-path/summary/%d/%d" % (mode_i, diff_i)
            svc.navigate(nxt, replace=False)
            set_transition({"kind": "summary", "mode": mode_i, "difficulty": diff_i, "touchControlScheme": selected})
            return
        _start_new_player_world(svc)

    next_view = _render_npp_transition(transition, svc, options)
    if next_view is not None:
        return next_view

    active_scheme = _TOUCH_SCHEME_BY_ID[selected]
    compact = float(vp["safe_w"]) < 420.0
    avail_w = max(240.0, float(vp["safe_w"]) - 20.0)
    if compact:
        left_w = avail_w
        right_w = avail_w
    elif avail_w >= 610.0:
        left_w = 405.5
        right_w = 200.5
    else:
        right_w = max(146.0, round((avail_w - 4.0) * (200.5 / 606.0), 1))
        left_w = max(160.0, round(avail_w - 4.0 - right_w, 1))
    preview_inner_w = max(80.0, left_w - 2.0)
    preview_h = 180.5 if (not compact and avail_w >= 610.0) else round(preview_inner_w * (180.5 / 403.5), 1)

    preview_card = pr.Panel(
        style=pr.Style(width=left_w, flexDirection=pr.FlexDirection.column, flexShrink=0),
        children=[
            pr.Image(color=palette_color("border_dark"), style=pr.Style(position=pr.Position.absolute, left=0, top=0, right=0, bottom=0, zIndex=1)),
            pr.Image(color=rgba_to_color(_CARD_BG_RGBA), style=pr.Style(position=pr.Position.absolute, left=1.0, top=1.0, right=1.0, bottom=1.0, zIndex=1)),
            pr.Panel(
                style=pr.Style(width="100%", padding=1.0, flexDirection=pr.FlexDirection.column, zIndex=2),
                children=[
                    pr.Panel(style=pr.Style(width="100%", height=6.5, flexShrink=0)),
                    NativeOreClipPanel(
                        style=pr.Style(width=preview_inner_w, height=preview_h, flexShrink=0),
                        children=OreAssetImage(
                            src=active_scheme["preview"],
                            width=preview_inner_w,
                            height=preview_h,
                            fit="fill",
                            smooth=True,
                        ),
                    ),
                    pr.Panel(
                        style=pr.Style(
                            width="100%",
                            paddingHorizontal=8.0,
                            paddingTop=10.5,
                            paddingBottom=4.0,
                        ),
                        children=OreText(
                            content=active_scheme["info"],
                            variant="subtitle",
                            color=rgba_to_color(_DIMMER_RGBA),
                        ),
                    ),
                ],
            ),
        ],
    )

    def _build_dark_radio_mask():
        bg_c = rgba_to_color(_CARD_BG_RGBA)
        rects = [
            pr.Image(color=bg_c, style=pr.Style(position=pr.Position.absolute, left=0.0, top=0.0, width=16.0, height=1.0)),
            pr.Image(color=bg_c, style=pr.Style(position=pr.Position.absolute, left=0.0, top=15.0, width=16.0, height=1.0)),
        ]
        for step_i in range(14):
            y_pos = 1.0 + step_i * 0.5
            side_w = 7.5 - step_i * 0.5
            if side_w > 0.0:
                rects.append(pr.Image(color=bg_c, style=pr.Style(position=pr.Position.absolute, left=0.0, top=y_pos, width=side_w, height=0.5)))
                rects.append(pr.Image(color=bg_c, style=pr.Style(position=pr.Position.absolute, right=0.0, top=y_pos, width=side_w, height=0.5)))
            y_bot = 8.0 + step_i * 0.5
            side_b = 1.0 + step_i * 0.5
            if side_b > 0.0:
                rects.append(pr.Image(color=bg_c, style=pr.Style(position=pr.Position.absolute, left=0.0, top=y_bot, width=side_b, height=0.5)))
                rects.append(pr.Image(color=bg_c, style=pr.Style(position=pr.Position.absolute, right=0.0, top=y_bot, width=side_b, height=0.5)))
        return pr.Panel(
            style=pr.Style(position=pr.Position.absolute, left=-2.0, top=6.0, width=16.0, height=16.0, zIndex=4),
            children=rects,
        )

    radio_rows = [
        pr.Panel(
            key="npp_touch_radio_wrap_" + sch["id"],
            style=pr.Style(width="100%", height=28.0, flexShrink=0),
            children=[
                OreRadio(
                    key="npp_touch_radio_" + sch["id"],
                    label=sch["label"],
                    selected=(selected == sch["id"]),
                    settingsRow=True,
                    onSelect=partial(set_selected, sch["id"]),
                    style=pr.Style(width="100%", height=28.0),
                ),
                _build_dark_radio_mask(),
            ],
        )
        for sch in _TOUCH_CONTROL_SCHEMES
    ]

    selector_col = pr.Panel(
        style=pr.Style(width=right_w, flexDirection=pr.FlexDirection.column, gap=8.0, flexShrink=0),
        children=[
            pr.Panel(
                style=pr.Style(width="100%", flexDirection=pr.FlexDirection.column),
                children=[
                    pr.Image(color=palette_color("border_dark"), style=pr.Style(position=pr.Position.absolute, left=0, top=0, right=0, bottom=0, zIndex=1)),
                    pr.Image(color=rgba_to_color(_CARD_BG_RGBA), style=pr.Style(position=pr.Position.absolute, left=1.0, top=1.0, right=1.0, bottom=1.0, zIndex=1)),
                    pr.Image(color=rgba_to_color(_ROW_TOP_BEVEL_RGBA), style=pr.Style(position=pr.Position.absolute, left=1.0, right=1.0, top=1.0, height=1.0, zIndex=2)),
                    pr.Image(color=rgba_to_color(_ROW_BOT_BEVEL_RGBA), style=pr.Style(position=pr.Position.absolute, left=1.0, right=1.0, bottom=1.0, height=1.0, zIndex=2)),
                    pr.Panel(
                        style=pr.Style(width="100%", padding=1.0, flexDirection=pr.FlexDirection.column, zIndex=3),
                        children=pr.Panel(
                            style=pr.Style(
                                width="100%",
                                paddingHorizontal=12.0,
                                paddingTop=6.0,
                                paddingBottom=6.0,
                                flexDirection=pr.FlexDirection.column,
                                gap=0.0,
                            ),
                            children=[
                                OreText(content="选择控制模式", variant="row_title", color=palette_color("white")),
                                pr.Panel(style=pr.Style(height=2.0, flexShrink=0)),
                            ] + radio_rows,
                        ),
                    ),
                ],
            ),
            OreButton(
                testId="select-touch-control-button",
                label="选择",
                role="primary",
                size="lg",
                fullWidth=True,
                onClick=_handle_confirm,
            ),
        ],
    )

    nav_right = SkipHeaderButton(label="跳过", onClick=_handle_skip) if eff_variant in ("B", "C", "D") else None

    return pr.Panel(
        key="npp_touch_control_selection_screen",
        style=pr.Style(width="100%", height="100%"),
        children=_split_background(options.get("backdropTexture", "hbui/background-main"), vp) + [
            pr.Panel(
                style=pr.Style(
                    position=pr.Position.absolute,
                    left=0, top=0, right=0, bottom=0,
                    flexDirection=pr.FlexDirection.column,
                    zIndex=4,
                ),
                children=[
                    pr.Panel(
                        style=pr.Style(width="100%", zIndex=LAYERS["sticky"], flexShrink=0),
                        children=OreNavigationBar(title="控制模式", showBack=True, onBack=_handle_back, right=nav_right),
                    ),
                    pr.Panel(
                        style=pr.Style(width="100%", flexGrow=1, flexShrink=1, flexBasis=0),
                        children=[
                            pr.Panel(
                                style=pr.Style(
                                    width="100%",
                                    height="100%",
                                    paddingHorizontal=10.0,
                                    paddingTop=8.0,
                                    paddingBottom=8.0,
                                    flexDirection=pr.FlexDirection.column if compact else pr.FlexDirection.row,
                                    alignItems=pr.AlignItems.center if compact else pr.AlignItems.flex_start,
                                    justifyContent=pr.JustifyContent.center,
                                    gap=4.0,
                                ),
                                children=[preview_card, selector_col],
                            ),
                            pr.Image(
                                color=palette_color("black", 77.0 / 255.0),
                                style=pr.Style(
                                    position=pr.Position.absolute,
                                    left=0, right=0, top=0,
                                    height=1.0,
                                    zIndex=LAYERS["top_shadow"],
                                ),
                            ),
                        ],
                    ),
                ],
            ),
            OreSnackbarHost(),
            OreToastHost(),
            OrePortalHost(),
            OreSkinPreloader(),
        ],
    )


# =============================================================================
# 7. NewPlayerPathSignInTemplate (`/new-player-path/sign-in/:mode/:difficulty`, `B0`)
# =============================================================================

@pr.Component
def NewPlayerPathSignInTemplate(mode=MODE_SURVIVAL, difficulty=DIFF_NORMAL,
                                variant=None, onBack=None, onSkip=None,
                                onLater=None, onSignIn=None, services=None,
                                **options):
    """Official Bedrock 1.26.71 `B0` `/new-player-path/sign-in/:mode/:difficulty`."""
    svc = resolve_template_services(services)
    mode_i = _to_int(mode, MODE_SURVIVAL)
    diff_i = _to_int(difficulty, DIFF_NORMAL)
    own_route = "/new-player-path/sign-in/%d/%d" % (mode_i, diff_i)
    eff_variant = _resolve_npp_variant(svc, variant)
    transition, set_transition = pr.use_state(None)

    def _mount_route():
        svc.navigate(own_route, replace=True)
        return None

    pr.use_effect(_mount_route, (own_route,))

    def _handle_back():
        if callable(onBack):
            onBack()
            return
        svc.navigate("/main-menu", replace=True)
        set_transition({"kind": "main-menu"})

    def _go_char_selector(btn_name, cb):
        fire_button_telemetry(svc, "NewPlayerPathSignInScreen_%sButton_OreUI" % btn_name, {})
        if callable(cb):
            cb(mode_i, diff_i)
            return
        nxt = "/new-player-path/character-selector/%d/%d" % (mode_i, diff_i)
        svc.navigate(nxt, replace=False)
        set_transition({"kind": "character-selector", "mode": mode_i, "difficulty": diff_i})

    def _handle_sign_in():
        fire_button_telemetry(svc, "NewPlayerPathSignInScreen_SignInButton_OreUI", {})
        if callable(onSignIn):
            onSignIn(mode_i, diff_i)
            return
        if eff_variant == "C":
            redir = "/new-player-path/character-selector/%d/%d" % (mode_i, diff_i)
            svc.navigate("/sign-in?signInSource=NewPlayerPathSignInScreen_OreUI&redirectTo=" + redir + "&replacePreviousRouteAfterSignIn", replace=False)

    next_view = _render_npp_transition(transition, svc, options)
    if next_view is not None:
        return next_view

    promo_card = FeaturePromoSplitCard(
        leadText="使用 Microsoft 登录",
        bullets=(
            "与好友一起玩多人游戏。",
            "加入服务器和小游戏，与数百名其他玩家一起玩。",
        ),
        footnote="没有 Microsoft 账号？免费创建一个！",
        artTexture="hbui/sign-in_prompts_launch_260x128",
        artWidth=130.0,
        artHeight=64.0,
        separateBullets=True,
        twoCardSplit=False,
        bordered=False,
        cardWidth=304.0,
        footerPaddingHorizontal=8.0,
        horizontalButtons=True,
        buttons=[
            OreButton(
                label="以后再说",
                role="secondary",
                onClick=partial(_go_char_selector, "MaybeLater", onLater),
                style=pr.Style(flexGrow=1, flexShrink=1, flexBasis=0),
            ),
            OreButton(
                label="立即登录",
                role="primary",
                onClick=_handle_sign_in,
                style=pr.Style(flexGrow=1, flexShrink=1, flexBasis=0),
            ),
        ],
    )

    return WizardStepLayout(
        title="登录与好友一起玩",
        onBack=_handle_back,
        onSkip=partial(_go_char_selector, "Skip", onSkip),
        skipLabel="跳过",
        framed=False,
        backdropTexture=options.get("backdropTexture", "hbui/background-main"),
        children=promo_card,
    )


# =============================================================================
# 8. NewPlayerPathSummaryTemplate (`/new-player-path/summary/:mode/:difficulty`, `G0`)
# =============================================================================

@pr.Component
def NewPlayerPathSummaryTemplate(mode=MODE_SURVIVAL, difficulty=DIFF_NORMAL,
                                 touchControlScheme=None, variant=None,
                                 playerName=None, onBack=None, onStartWorld=None,
                                 services=None, **options):
    """Official Bedrock 1.26.71 `G0` `/new-player-path/summary/:mode/:difficulty`."""
    svc = resolve_template_services(services)
    live_input = use_input_mode()
    touch_active = is_touch_mode(options.get("inputMode", live_input))
    mode_i = _to_int(mode, MODE_SURVIVAL)
    diff_i = _to_int(difficulty, DIFF_NORMAL)
    own_route = "/new-player-path/summary/%d/%d" % (mode_i, diff_i)
    eff_variant = _resolve_npp_variant(svc, variant)
    transition, set_transition = pr.use_state(None)

    def _mount_route():
        svc.navigate(own_route, replace=True)
        return None

    pr.use_effect(_mount_route, (own_route,))

    def _handle_back():
        if callable(onBack):
            onBack()
            return
        svc.navigate("/main-menu", replace=True)
        set_transition({"kind": "main-menu"})

    def _handle_play():
        fire_button_telemetry(svc, "NewPlayerPathRouteSummaryScreen_PlayButton_OreUI", {})
        if eff_variant in ("B", "C", "D"):
            svc.call("vanilla.newPlayerChoices", "applySelectedCharacterSkin")
        if callable(onStartWorld):
            onStartWorld(mode_i, diff_i)
            return
        _start_new_player_world(svc)

    next_view = _render_npp_transition(transition, svc, options)
    if next_view is not None:
        return next_view

    is_creative = (mode_i == MODE_CREATIVE)
    diff_meta = _DIFFICULTY_META.get(diff_i, _DIFFICULTY_META[DIFF_NORMAL])

    if is_creative:
        heading = "让我们来玩创造模式吧！"
        paragraphs = (
            "使用无限资源建造，四处飞行，永远不用担心死亡。",
            "以自己的方式创造。",
        )
        tags = [{"label": "创造", "iconTexture": "hbui/creative_14x14"}]
    else:
        heading = "跳入生存模式！"
        paragraphs = (diff_meta["p1"], diff_meta["p2"])
        tags = [
            {"label": "生存", "iconTexture": "hbui/survival_14x14"},
            {"label": diff_meta["title"], "iconTexture": diff_meta["icon"]},
        ]

    show_control_tag = (touch_active and eff_variant == "B") or bool(touchControlScheme)
    if show_control_tag:
        sch = _TOUCH_SCHEME_BY_ID.get(coerce_utf8_bytes(touchControlScheme or "touch"), _TOUCH_CONTROL_SCHEMES[0])
        tags.append({"label": sch["summaryLabel"], "iconTexture": "hbui/controls_14x14"})

    return OnboardingSummaryTemplate(
        title="准备游玩",
        playerName=_resolve_player_name(svc, playerName),
        dollTexture=options.get("dollTexture", None),
        heading=heading,
        paragraphs=paragraphs,
        tags=tags,
        ctaLabel="游玩 Minecraft",
        ctaTestId="play-minecraft",
        ctaRole="primary",
        ctaSize="lg",
        onCta=_handle_play,
        onBack=_handle_back,
        cardWidth=183.5 if is_creative else 198.0,
        dollColWidth=57.5 if is_creative else 56.5,
        columnGap=1.0 if is_creative else 0.0,
        nametagAlign="flex_end" if is_creative else "center",
        nametagPaddingLeft=1.5 if is_creative else 2.0,
        nametagPaddingRight=2.0,
        tagPillPaddingRight=1.5 if is_creative else 2.0,
        backdropTexture=options.get("backdropTexture", "hbui/background-main"),
    )


__all__ = [
    "DIFF_EASY",
    "DIFF_HARD",
    "DIFF_NORMAL",
    "DIFF_PEACEFUL",
    "FLAG_TUTORIAL_MODE",
    "MODE_CREATIVE",
    "MODE_SURVIVAL",
    "NewPlayerPathCharacterSelectorTemplate",
    "NewPlayerPathModeTemplate",
    "NewPlayerPathRedirectTemplate",
    "NewPlayerPathSignInTemplate",
    "NewPlayerPathSummaryTemplate",
    "NewPlayerPathSurvivalDifficultyTemplate",
    "NewPlayerPathTouchControlSelectionTemplate",
    "NewPlayerPathTutorialTemplate",
    "VARIANT_B",
    "VARIANT_C",
    "VARIANT_D",
]
