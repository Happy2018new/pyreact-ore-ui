# -*- coding: utf-8 -*-
# pylint: disable=unexpected-keyword-arg,E1123
"""Official Bedrock 1.26.71 `CreateNewWorld` & `SeedTemplates` Screen Templates (Python 2.7).

Directly reuses our verified Checkpoint A `EditWorld` tab/store/overlay building blocks
with exact official `/create-new-world/*` layout, unlocked toggles, 2-option game mode,
and Seed Templates 3-column picker (`/create-new-world/seed-templates`).
"""

from functools import partial

from ..components import (
    HardcoreSwitch,
    MediaTileCard,
    OreButton,
    OreNavigationBar,
    OreOptionPanel,
    OreScrollView,
    OreSideMenu,
    OreSnackbarHost,
    OreText,
    OreTextFieldWithButton,
    OreToastHost,
    OreTwoColumnLayout,
)
from ..components.containers import _split_background
from ..core import (
    OreAssetImage,
    OreSubpageSlideOverlay,
    get_pyreact,
    is_touch_mode,
    palette_color,
    snap_physical_px,
    use_input_mode,
    use_navigation_stack,
    use_viewport,
)
from ..core._page_cache import coerce_utf8_bytes, is_page_cache_incremental_preload, wrap_cached_row
from ..core.metrics import get_viewport_size
from ..template_services import resolve_template_services
from ..tokens.spacing import LAYERS
from ._worlds_edit_social import _EditWorldSocialHost, _KeepMountedSimDistModal
from .worlds_edit import (
    _DIFF_DESCS,
    _EDIT_WORLD_TABS,
    _MODE_DESCS,
    _TAB_ALIASES,
    _AdvSwitchRow,
    _CheatsTab,
    _DifficultyRow,
    _use_progressive_hydration,
    _EditWorldStore,
    _ExperimentalTab,
    _MultiplayerTab,
    _PacksTab,
    _RespawnRadiusRow,
    _SimDistRow,
    _SleepPercentRow,
    _WorldNameRow,
    _build_exp_confirm_modal,
    _call_bus,
    _compute_sidebar_thumb_metrics,
    _render_marketplace_bridge,
    _render_pack_tech_details,
    _use_deferred_social_bus,
    _use_store_value,
    _world_choice,
)

pr = get_pyreact()

_CNW_ADV_TOGGLES = (
    ("invisibleArmor", "隐形盔甲", "允许玩家在物品栏界面中隐藏已装备的盔甲", False),
    ("flatWorld", "平坦的世界", "一个可向上建造或向下挖掘的平坦世界", False),
    ("startWithMap", "初始地图", "用空地图生成以探索您的世界", False),
    ("bonusChest", "奖励箱子", "在包含物品的箱子附近生成以开始冒险", False),
    ("showCoordinates", "显示坐标", "显示您当前的位置", False),
    ("showDaysPlayed", "显示游玩的天数", "显示游戏内游玩的天数", False),
    ("recipesUnlock", "配方解锁", "收集材料以解锁配方书中的配方", False),
    ("firesSpreads", "火焰蔓延", "火焰可以在实体之间蔓延", False),
    ("tntExplodes", "TNT 爆炸", "红盒子会爆炸", False),
    ("mobLoot", "生物战利品", "生物在被杀时会掉落物品", False),
    ("naturalRegeneration", "自然生命恢复", "根据饥饿程度增加或减少生命值", False),
    ("tileDrops", "方块掉落", "方块被破坏时会掉落战利品", False),
    ("sleepSkipNight", "通过睡觉跳过夜晚", "晚上在床上睡觉会跳到早上", False),
)


def _create_cnw_store(overlay_bus, social_bus, on_marketplace=None, initial_seed=None,
                      initial_data=None, services=None):
    services = resolve_template_services(services)
    store = _EditWorldStore("new-world", overlay_bus, social_bus,
                            on_marketplace=on_marketplace,
                            services=services)
    cnw = initial_data if initial_data is not None else services.fixture("create_new_world_zh", {})
    cnw = cnw or {}
    wdata = cnw.get("worldData") or {}
    gen = wdata.get("general") or {}
    adv = dict(wdata.get("advanced") or {})
    mp = dict(wdata.get("multiplayer") or {})
    ch = dict(wdata.get("cheats") or {})
    store.state["worldName"] = coerce_utf8_bytes(gen.get("worldName", "新世界"))
    store.state["preview"] = coerce_utf8_bytes(cnw.get("worldPreviewImagePath", ""))
    store.state["gameMode"] = int(gen.get("gameMode", 0))
    store.state["difficulty"] = int(gen.get("difficulty", 2))
    store.state["isHardcore"] = bool(gen.get("isHardcore", False))
    store.state["worldSeed"] = coerce_utf8_bytes(initial_seed if initial_seed is not None else adv.get("worldSeed", ""))
    store.state["adv"] = adv
    store.state["mp"] = mp
    store.state["cheats"] = ch
    beta_features = wdata.get("betaFeatures") or ()
    store.state["betaFeatures"] = beta_features
    store.state["exp"] = dict((b["id"], bool(b.get("isEnabled", False))) for b in beta_features)
    packs = cnw.get("resourcePacks")
    if packs is None and initial_data is None and services.is_showcase:
        packs = services.fixture("resource_packs_zh", {}) or {}
    if packs:
        store.state["resourcePacks"] = packs
        store.state["activeRp"] = [p["id"] for p in (packs.get("activeTexturePacks") or ())]
        store.state["activeBp"] = [p["id"] for p in (packs.get("activeBehaviorPacks") or ())]
    return store


@pr.Component
def _CnwSidebarHeader(store=None, vpW=480.0, touch=False, onCreate=None,
                      onCreateRealm=None, services=None):
    services = resolve_template_services(services)
    preview_src = _use_store_value(store, "preview", lambda: store.state.get("preview", "id://cnw-preview"))
    mp_on = _use_store_value(store, ("mp", "multiplayerGame"), lambda: bool((store.state.get("mp") or {}).get("multiplayerGame", True)))
    thumb_w, thumb_h, units, _rem = _compute_sidebar_thumb_metrics(vpW, touch)

    def _do_create():
        if callable(onCreate):
            onCreate(dict(store.state))
        else:
            services.notify("正在创建世界: " + coerce_utf8_bytes(store.state.get("worldName", "")))

    def _do_realm():
        if callable(onCreateRealm):
            onCreateRealm(dict(store.state))
        else:
            services.notify("正在准备在 Realms 上创建...")

    return pr.Panel(
        style=pr.Style(width="100%", paddingHorizontal=8.0, paddingTop=8.0, flexDirection=pr.FlexDirection.column, flexShrink=0),
        children=[
            pr.Panel(
                style=pr.Style(width=thumb_w, height=thumb_h + 2.0, flexShrink=0),
                children=[
                    pr.Image(color=palette_color("border_dark"), style=pr.Style(position=pr.Position.absolute, left=0, right=0, top=0, bottom=0)),
                    OreAssetImage(
                        src=preview_src, width=thumb_w - 2.0, height=thumb_h, fit="cover", smooth=True,
                        style=pr.Style(position=pr.Position.absolute, left=1.0, top=1.0, zIndex=2),
                    ),
                ],
            ),
            pr.Panel(style=pr.Style(height=4.0)),
            OreButton(label="创造", role="primary", size="lg", fullWidth=True, onClick=_do_create),
            pr.Panel(style=pr.Style(height=2.0)),
            OreButton(
                label="在 Realms 上创建", role="realms", size="md", fullWidth=True,
                disabled=(not mp_on),
                skinPrefix="btn_settings" if (not mp_on) else None,
                onClick=_do_realm,
                style=pr.Style(top=1.0 / units),
            ),
        ],
    )


@pr.Component
def _CnwGameModeRow(store=None, vpW=480.0):
    mode = _use_store_value(store, "gameMode", lambda: store.state["gameMode"])
    return OreOptionPanel(
        title="游戏模式",
        description=_MODE_DESCS.get(mode, _MODE_DESCS[0]),
        children=wrap_cached_row(
            "cnw_gm_seg",
            _world_choice(vpW, "游戏模式", [("生存", 0), ("创造", 1)], mode, partial(store.mut, "gameMode")),
        ),
    )


@pr.Component
def _CnwHardcoreRow(store=None):
    hc = bool(_use_store_value(store, "isHardcore", lambda: store.state["isHardcore"]))

    def _on_chg(next_hc):
        store.mutate("isHardcore", bool(next_hc))
        if next_hc:
            store.mutate("gameMode", 0)
            store.mutate("difficulty", 3)

    return OreOptionPanel(
        title="极限",
        description="如果死了，就不能重生。祝你好运！你会需要它。",
        showDivider=True,
        onRowClick=partial(_on_chg, not hc),
        control=HardcoreSwitch(checked=hc, disabled=False, onChange=_on_chg),
    )


@pr.Component
def _CnwGeneralTab(store=None, vpW=480.0):
    return pr.Panel(
        style=pr.Style(width="100%", flexDirection=pr.FlexDirection.column),
        children=[
            wrap_cached_row("cnw_gen_name", _WorldNameRow(store=store)),
            wrap_cached_row("cnw_gen_mode", _CnwGameModeRow(store=store, vpW=vpW)),
            wrap_cached_row("cnw_gen_diff", _DifficultyRow(store=store, vpW=vpW)),
            wrap_cached_row("cnw_gen_hc", _CnwHardcoreRow(store=store)),
        ],
    )


@pr.Component
def _CnwSeedRow(store=None, onOpenTemplates=None):
    seed_val = _use_store_value(store, "worldSeed", lambda: store.state["worldSeed"])
    return OreOptionPanel(
        key="cnw_seed_row",
        children=OreTextFieldWithButton(
            label="世界种子",
            value=coerce_utf8_bytes(seed_val),
            helperText="为魔法般创造您的世界的算法提供指引",
            buttonLabel="范本",
            buttonWidth=80.0,
            onChange=partial(store.mut, "worldSeed"),
            onButtonClick=onOpenTemplates,
        ),
    )


_FLAT_PRESET_LAYERS = (("草方块", "1"), ("泥土", "2"), ("基岩", "1"))


@pr.Component
def _CnwFlatPresetPanel(store=None):
    flat_on = bool(_use_store_value(store, ("adv", "flatWorld"), lambda: bool((store.state.get("adv") or {}).get("flatWorld", False))))
    if not flat_on:
        return None
    layer_rows = [
        pr.Panel(
            key="flat_hdr",
            style=pr.Style(width="100%", flexDirection=pr.FlexDirection.row, justifyContent=pr.JustifyContent.space_between, paddingVertical=2.0),
            children=[
                OreText(content="层", variant="caption", color=palette_color("text_muted"), singleLine=True),
                OreText(content="材料", variant="caption", color=palette_color("text_muted"), singleLine=True),
                OreText(content="高度", variant="caption", color=palette_color("text_muted"), singleLine=True),
            ],
        )
    ]
    for idx, (mat, h_txt) in enumerate(_FLAT_PRESET_LAYERS):
        layer_rows.append(
            pr.Panel(
                key="flat_l_" + str(idx),
                style=pr.Style(width="100%", flexDirection=pr.FlexDirection.row, justifyContent=pr.JustifyContent.space_between, paddingVertical=2.0),
                children=[
                    OreText(content=str(idx + 1), variant="body", color=palette_color("white"), singleLine=True),
                    OreText(content=mat, variant="body", color=palette_color("white"), singleLine=True),
                    OreText(content=h_txt, variant="body", color=palette_color("white"), singleLine=True),
                ],
            )
        )
    return OreOptionPanel(
        title="平坦世界预设",
        description="经典平坦 · 构成你的平坦世界的方块层",
        showDivider=True,
        children=pr.Panel(
            style=pr.Style(width="100%", paddingTop=4.0, flexDirection=pr.FlexDirection.column, gap=2.0),
            children=layer_rows,
        ),
    )


@pr.Component
def _CnwAdvancedTab(store=None, vpW=480.0, onOpenTemplates=None, initialActive=False):
    vp_h = float(get_viewport_size()[1])
    fold_px = max(210.0, vp_h - 28.0)
    total_h = 74.0 + len(_CNW_ADV_TOGGLES) * 38.0 + 230.0
    hydrated = _use_progressive_hydration("cnw_advanced", total_h, fold_px, initialActive)
    rows = [wrap_cached_row("cnw_adv_seed", _CnwSeedRow(store=store, onOpenTemplates=onOpenTemplates))]
    cum_h = 74.0
    for spec in _CNW_ADV_TOGGLES:
        if (not hydrated) and cum_h >= fold_px:
            break
        rows.append(wrap_cached_row("cnw_adv_" + spec[0], _AdvSwitchRow(key="adv_" + spec[0], store=store, spec=spec)))
        cum_h += 38.0
        if spec[0] == "flatWorld":
            rows.append(_CnwFlatPresetPanel(key="cnw_flat_preset", store=store))
    if hydrated:
        rows.append(wrap_cached_row("cnw_adv_sleep_pct", _SleepPercentRow(store=store)))
        rows.append(wrap_cached_row("cnw_adv_imm", _AdvSwitchRow(key="adv_imm", store=store, spec=("immediateRespawn", "立即重生", "跳过“你死了！”菜单并立即重生", False))))
        rows.append(wrap_cached_row("cnw_adv_exp", _AdvSwitchRow(key="adv_exp", store=store, spec=("respawnBlocksExplode", "重生方块爆炸", "重生锚和床会爆炸", False))))
        rows.append(wrap_cached_row("cnw_adv_rad", _RespawnRadiusRow(store=store)))
        rows.append(wrap_cached_row("cnw_adv_sim", _SimDistRow(store=store, vpW=vpW)))
    else:
        rows.append(pr.Panel(key="cnw_adv_defer_sp", style=pr.Style(width="100%", height=max(0.0, total_h - cum_h), flexShrink=0)))
    return pr.Panel(style=pr.Style(width="100%", flexDirection=pr.FlexDirection.column), children=rows)


@pr.Component
def SeedTemplatesTemplate(onBack=None, onSelect=None, templates=None,
                          services=None, **options):
    """Official Bedrock 1.26.71 `/create-new-world/seed-templates` 3-column template picker."""
    applied_seed, set_applied_seed = pr.use_state(None)
    vp = use_viewport()
    vp_w = float(vp["safe_w"])
    services = resolve_template_services(services)
    if templates is None:
        data = services.fixture("seed_templates_zh", {}) or {}
        templates = data.get("templates") or ()
    templates = list(templates)

    def _sync_route():
        if applied_seed is None:
            services.navigate("/create-new-world/seed-templates", replace=True)
        return None

    pr.use_effect(_sync_route, (applied_seed,))

    if applied_seed is not None:
        return CreateNewWorldTemplate(
            initialTab="advanced",
            initialSeed=applied_seed,
            onBack=partial(set_applied_seed, None),
            services=services,
        )

    def _back():
        if callable(onBack):
            onBack()

    use_navigation_stack(_back)

    def _pick(tpl):
        if callable(onSelect):
            onSelect(tpl)
        else:
            sv = coerce_utf8_bytes(tpl.get("seedValue", ""))
            services.navigate("/create-new-world/advanced", replace=False)
            set_applied_seed(sv)

    cols = 3 if vp_w >= 400.0 else 2
    content_w = max(180.0, vp_w - 20.0)
    gap = 6.0
    card_w = (content_w - gap * (cols - 1)) / float(cols)
    col_rects = []
    for c_idx in xrange(cols):
        c_left = snap_physical_px(10.0 + c_idx * (card_w + gap))
        c_right = snap_physical_px(10.0 + c_idx * (card_w + gap) + card_w)
        col_rects.append((c_left, max(8.0, c_right - c_left)))

    rows = []
    for start in xrange(0, len(templates), cols):
        chunk = templates[start:start + cols]
        cells = []
        for idx, tpl in enumerate(chunk):
            c_left, c_w = col_rects[idx]
            prev_right = (col_rects[idx - 1][0] + col_rects[idx - 1][1]) if idx > 0 else 10.0
            ml = max(0.0, c_left - prev_right) if idx > 0 else 0.0
            cells.append(
                MediaTileCard(
                    key="seed_" + coerce_utf8_bytes(tpl.get("id", str(idx))),
                    title=coerce_utf8_bytes(tpl.get("title", "")),
                    width=c_w,
                    src=coerce_utf8_bytes(tpl.get("image", "id://seed-1")),
                    onClick=partial(_pick, tpl),
                    style=pr.Style(marginLeft=ml),
                )
            )
        rows.append(
            pr.Panel(
                key="srow_" + str(start),
                style=pr.Style(width="100%", flexDirection=pr.FlexDirection.row, marginTop=6.0 if start > 0 else 0.0, flexShrink=0),
                children=cells,
            )
        )

    bg_tex = options.get("backdropTexture", "hbui/background-main")
    return pr.Panel(
        style=pr.Style(width="100%", height="100%"),
        children=_split_background(bg_tex, vp) + [
            pr.Panel(
                style=pr.Style(position=pr.Position.absolute, left=0, top=0, right=0, bottom=0, flexDirection=pr.FlexDirection.column, zIndex=4),
                children=[
                    OreNavigationBar(title="种子模板", showBack=True, onBack=_back),
                    pr.Panel(
                        style=pr.Style(width="100%", flexGrow=1, flexShrink=1, flexBasis=0),
                        children=[
                            OreScrollView(
                                key="seed_tpl_sv",
                                alwaysShowScrollbar=False,
                                contentStyle=pr.Style(width="100%", paddingHorizontal=10.0, paddingTop=8.0, paddingBottom=12.0, flexDirection=pr.FlexDirection.column),
                                style=pr.Style(width="100%", height="100%"),
                                children=rows,
                            ),
                            pr.Image(
                                color=palette_color("black", 77.0 / 255.0),
                                style=pr.Style(position=pr.Position.absolute, left=0, right=0, top=0, height=1.0, zIndex=LAYERS["top_shadow"]),
                            ),
                        ],
                    ),
                ],
            ),
            OreSnackbarHost(),
            OreToastHost(),
        ],
    )


@pr.Component
def _CnwOverlayHost(overlayBus=None, socialBus=None, mainShellRef=None, store=None,
                    services=None, seedTemplates=None, socialData=None,
                    runtimeState=None):
    exp_confirm_fid, set_exp_confirm_fid = pr.use_state(None)
    simdist_open, set_simdist_open = pr.use_state(False)
    seed_open, set_seed_open = pr.use_state(False)
    tech_pack, set_tech_pack = pr.use_state(None)
    market_route, set_market_route = pr.use_state(None)
    social_mounted, inner_social_bus = _use_deferred_social_bus(socialBus)

    def _close_subpage():
        if seed_open:
            set_seed_open(False)
            return True
        if tech_pack is not None:
            set_tech_pack(None)
            return True
        if market_route is not None:
            set_market_route(None)
            return True
        return False

    if overlayBus is not None:
        overlayBus.current = {
            "set_exp_confirm": set_exp_confirm_fid,
            "set_simdist": set_simdist_open,
            "set_seed": set_seed_open,
            "set_tech": set_tech_pack,
            "set_market": set_market_route,
            "close_subpage": _close_subpage,
        }

    close_simdist = pr.use_callback(partial(set_simdist_open, False), ())

    def _on_pick_seed(tpl):
        if store is not None:
            store.mutate("worldSeed", coerce_utf8_bytes(tpl.get("seedValue", "")))
        set_seed_open(False)

    def _do_confirm_exp():
        fid = exp_confirm_fid
        set_exp_confirm_fid(None)
        if store is not None and fid:
            store.mutate(("exp", fid), True)

    def _render_subpage():
        if seed_open:
            return SeedTemplatesTemplate(onBack=partial(set_seed_open, False),
                                         onSelect=_on_pick_seed,
                                         templates=seedTemplates,
                                         services=services)
        if tech_pack is not None:
            return _render_pack_tech_details(tech_pack, _close_subpage)
        if market_route is not None:
            return _render_marketplace_bridge(market_route, _close_subpage)
        return None

    has_outer_modal = bool(simdist_open) or (exp_confirm_fid is not None)
    out = [
        OreSubpageSlideOverlay(
            open=seed_open or (tech_pack is not None) or (market_route is not None),
            renderContent=_render_subpage,
            parentRef=mainShellRef,
            zIndex=550,
            keyPrefix="cnw_subpage_slide",
        ),
        _EditWorldSocialHost(key="cnw_social", socialBus=inner_social_bus,
                             hasOuterModal=has_outer_modal,
                             mut=store.mut if store else None,
                             socialData=socialData,
                             runtimeState=runtimeState,
                             services=services) if social_mounted else None,
        _KeepMountedSimDistModal(key="cnw_simdist", open=simdist_open, store=store, onClose=close_simdist) if (social_mounted or simdist_open) else None,
        _build_exp_confirm_modal(_do_confirm_exp, partial(set_exp_confirm_fid, None)) if exp_confirm_fid is not None else None,
        OreSnackbarHost(),
        OreToastHost(),
    ]
    return pr.Panel(
        _oreStaticShell=True,
        style=pr.Style(position=pr.Position.absolute, left=0.0, top=0.0, right=0.0, bottom=0.0, zIndex=250),
        children=out,
    )


@pr.Component
def _CnwPage(tabKey="general", store=None, vpW=480.0, onOpenTemplates=None, initialActive=False):
    if tabKey == "general":
        return _CnwGeneralTab(store=store, vpW=vpW)
    if tabKey == "advanced":
        return _CnwAdvancedTab(store=store, vpW=vpW, onOpenTemplates=onOpenTemplates, initialActive=initialActive)
    if tabKey == "multiplayer":
        return _MultiplayerTab(store=store, vpW=vpW)
    if tabKey == "cheats":
        return _CheatsTab(store=store, vpW=vpW, daylightOptions=[("普通", 0), ("终为白日", 1)])
    if tabKey == "resource_packs":
        return _PacksTab(store=store, kind="resource")
    if tabKey == "behavior_packs":
        return _PacksTab(store=store, kind="behavior")
    if tabKey == "debug":
        return pr.Panel(
            style=pr.Style(width="100%", padding=12.0, flexDirection=pr.FlexDirection.column, gap=6.0),
            children=[
                OreText(content="调试选项", variant="title", color=palette_color("white")),
                OreText(content="创建世界开发调试配置已就绪。", variant="body", color=palette_color("secondary_grey")),
            ],
        )
    return _ExperimentalTab(store=store)


def _cnw_tab_slug(tab_key):
    if tab_key == "resource_packs":
        return "resource-packs"
    if tab_key == "behavior_packs":
        return "behavior-packs"
    return coerce_utf8_bytes(tab_key or "general")


@pr.Component
def CreateNewWorldTemplate(initialTab="general", onBack=None, onCreate=None,
                           onCreateRealm=None, initialData=None,
                           seedTemplates=None, services=None, **options):
    """Official Bedrock 1.26.71 `CreateNewWorld` full-screen template (`7` tabs + Seed Templates)."""
    services = resolve_template_services(services)
    init_tab = _TAB_ALIASES.get(initialTab, initialTab or "general")
    active_tab, set_active_tab = pr.use_state(init_tab)
    active_tab_ref = pr.use_ref(active_tab)
    active_tab_ref.current = active_tab
    social_bus = pr.use_ref({})
    overlay_bus = pr.use_ref({})
    main_shell_ref = pr.use_ref(None)
    store_ref = pr.use_ref(None)
    if store_ref.current is None:
        store_ref.current = _create_cnw_store(
            overlay_bus, social_bus,
            on_marketplace=options.get("onMarketplace"),
            initial_seed=options.get("initialSeed"),
            initial_data=initialData,
            services=services,
        )
        if is_page_cache_incremental_preload():
            st0 = store_ref.current.state
            if active_tab != "resource_packs" and st0["packTabs"].get("resource") is None:
                st0["packTabs"]["resource"] = "active" if st0["activeRp"] else "available"
            if active_tab != "behavior_packs" and st0["packTabs"].get("behavior") is None:
                st0["packTabs"]["behavior"] = "active" if st0["activeBp"] else "available"
    store = store_ref.current
    vp = use_viewport()

    def _sync_cnw_route():
        services.navigate("/create-new-world/" + _cnw_tab_slug(active_tab), replace=True)
        return None

    pr.use_effect(_sync_cnw_route, (active_tab,))

    def _select_tab(tab_key):
        tab_key = _TAB_ALIASES.get(tab_key, tab_key)
        if tab_key in ("resource_packs", "behavior_packs") and tab_key != active_tab_ref.current:
            kind = "resource" if tab_key == "resource_packs" else "behavior"
            active = store.state["activeRp"] if kind == "resource" else store.state["activeBp"]
            store.mutate(("packTabs", kind), "active" if active else "available")
        set_active_tab(tab_key)
        services.navigate("/create-new-world/" + _cnw_tab_slug(tab_key), replace=True)

    def _handle_back():
        if _call_bus(overlay_bus, "close_subpage"):
            return
        if callable(onBack):
            onBack()

    use_navigation_stack(_handle_back)
    vp_w = float(vp["safe_w"])
    touch = is_touch_mode(use_input_mode())
    _tw, _th, _units, remainder = _compute_sidebar_thumb_metrics(vp_w, touch)

    select_tab = pr.use_callback(_select_tab, (store,))
    handle_back = pr.use_callback(_handle_back, (onBack,))
    open_social = pr.use_callback(partial(_call_bus, social_bus, "set_open", True), ())
    open_templates = pr.use_callback(partial(_call_bus, overlay_bus, "set_seed", True), ())
    sidebar_items = pr.use_memo(lambda: list(_EDIT_WORLD_TABS), ())
    preload_keys = pr.use_memo(lambda: [t["key"] for t in _EDIT_WORLD_TABS], ())
    render_page = pr.use_callback(
        lambda tk: _CnwPage(tabKey=tk, store=store, vpW=vp_w, onOpenTemplates=open_templates, initialActive=(tk == init_tab)),
        (store, vp_w, open_templates, init_tab),
    )
    preview = pr.use_memo(
        lambda: _CnwSidebarHeader(store=store, vpW=vp_w, touch=touch,
                                  onCreate=onCreate, onCreateRealm=onCreateRealm,
                                  services=services),
        (store, vp_w, touch, onCreate, onCreateRealm, services),
    )

    return pr.Panel(
        style=pr.Style(width="100%", height="100%"),
        children=[
            pr.Panel(
                key="cnw_main_shell",
                ref=main_shell_ref,
                _oreStaticShell=True,
                style=pr.Style(position=pr.Position.absolute, left=0.0, top=0.0, width="100%", height="100%"),
                children=OreTwoColumnLayout(
                    header=OreNavigationBar(
                        title="创建新世界", showBack=True, onBack=handle_back,
                        socialLabel="社交 (2)", onSocialClick=open_social,
                    ),
                    sidebar=OreSideMenu(items=sidebar_items, activeKey=active_tab, onSelect=select_tab,
                                        header=preview, subpixelY=remainder, scrollable=True),
                    pageCache={
                        "activeKey": active_tab,
                        "renderPage": render_page,
                        "maxCached": 8,
                        "preloadKeys": preload_keys,
                        "scrollBottomGap": 0.0,
                    },
                    backdropTexture=options.get("backdropTexture", "hbui/background-main"),
                ),
            ),
            _CnwOverlayHost(key="cnw_overlay_host", overlayBus=overlay_bus, socialBus=social_bus, mainShellRef=main_shell_ref, store=store,
                            services=services, seedTemplates=seedTemplates,
                            socialData=options.get("socialData"),
                            runtimeState=options.get("socialRuntimeState")),
        ],
    )
