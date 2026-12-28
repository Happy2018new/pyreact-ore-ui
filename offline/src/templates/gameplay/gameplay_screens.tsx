import React, { useEffect, useMemo, useState } from 'react';
import {
  BedtimeChatAvailability,
  BedtimeScreen,
  ContainerFixedGridLayout,
  ContainerInventory,
  ContainerLayout,
  ContainerProgressBar,
  ContainerText,
  DeathScreen,
  DeathScreenStage,
  DebugDrawer,
  DrawerAnchor,
  ErrorModal,
  GameplayPanel,
  GameplayTooltip,
  InputLegend,
  ItemSlot,
  OreButton,
  OreTypography,
  PanelCloseButton,
  PanelSpacing,
  PanelText,
  ResourcePackOverrideProvider,
  ScrollView,
  TradeOffer,
  TradeTier,
  type ContainerItemData,
} from '../../components/gameplay_ddui';
import type { T2TemplateRenderContext } from '../types';
import {
  L,
  createTradePlayerInventory,
  createVillagerTradeCatalog,
  resolveResponsiveFlags,
  useGameplayTemplateSound,
} from './fixtures';
import './styles.css';

/* ==================== 1. Death Screen (`gameplay.death`) ==================== */

type DeathVariantMode = 'normal' | 'hardcore' | 'immediate_respawn';

export function GameplayDeathTemplate({
  ctx,
}: {
  readonly ctx: T2TemplateRenderContext;
}): React.ReactElement {
  const playSound = useGameplayTemplateSound();
  const { gameplayInputMode } = resolveResponsiveFlags(ctx);

  const initialMode: DeathVariantMode =
    ctx.variant === 'hardcore'
      ? 'hardcore'
      : ctx.variant === 'immediate_respawn'
        ? 'immediate_respawn'
        : 'normal';

  const [mode, setMode] = useState<DeathVariantMode>(initialMode);
  const [stage, setStage] = useState<DeathScreenStage>(
    initialMode === 'immediate_respawn'
      ? DeathScreenStage.Respawning
      : DeathScreenStage.ContentButton,
  );
  const [, setStatus] = useState('');

  useEffect(() => {
    if (ctx.variant === 'hardcore') {
      setMode('hardcore');
      setStage(DeathScreenStage.ContentButton);
    } else if (ctx.variant === 'immediate_respawn') {
      setMode('immediate_respawn');
      setStage(DeathScreenStage.Respawning);
    } else if (ctx.variant === 'normal') {
      setMode('normal');
      setStage(DeathScreenStage.ContentButton);
    }
  }, [ctx.variant]);

  const deathInfo =
    mode === 'hardcore'
      ? L(ctx.locale, 'SteveBuilder 在极限模式中被监守者的音波尖啸击杀了', 'SteveBuilder was obliterated by a sonically-charged shriek')
      : mode === 'immediate_respawn'
        ? L(ctx.locale, 'SteveBuilder 试图在熔岩里游泳 (立即重生已启用)', 'SteveBuilder tried to swim in lava (Immediate Respawn)')
        : L(ctx.locale, 'SteveBuilder 被苦力怕炸死了', 'SteveBuilder was blown up by Creeper');

  return (
    <div className="gp-stage gp-stage--nether">
      <div className="gp-screen-viewport">
        <ResourcePackOverrideProvider>
          <DeathScreen
            deathInfo={deathInfo}
            stage={stage}
            isHardcoreMode={mode === 'hardcore'}
            isSecondaryButtonVisible={ctx.mockPreset !== 'empty'}
            locale={ctx.locale}
            inputMode={gameplayInputMode}
            onClickRespawn={() => {
              playSound('random.click');
              setStage(DeathScreenStage.Respawning);
              setStatus(
                mode === 'hardcore'
                  ? L(ctx.locale, '进入旁观世界...', 'Spectating world...')
                  : L(ctx.locale, '正在重生 (vanillaGameplayLocalPlayerRespawnCommand)...', 'Respawning...'),
              );
            }}
            onClickGameMenu={() => {
              playSound('random.click');
              setStatus(L(ctx.locale, '跳转 /gameplay/menu', 'Navigate -> /gameplay/menu'));
              ctx.onNavigate?.('/gameplay/menu');
            }}
            onClickExit={() => {
              playSound('random.click');
              setStage(DeathScreenStage.ExitingWorld);
              setStatus(L(ctx.locale, '正在退出世界 (leaveGame)...', 'Exiting world (leaveGame)...'));
            }}
          />
        </ResourcePackOverrideProvider>
      </div>
    </div>
  );
}

/* ==================== 2. Bedtime / Sleeping Screen (`gameplay.bedtime`) ==================== */

type BedtimeVariantMode = 'singleplayer' | 'multiplayer' | 'thunderstorm' | 'cannot_sleep';

export function GameplayBedtimeTemplate({
  ctx,
}: {
  readonly ctx: T2TemplateRenderContext;
}): React.ReactElement {
  const playSound = useGameplayTemplateSound();

  const initialVariant: BedtimeVariantMode =
    ctx.variant === 'multiplayer' ||
    ctx.variant === 'thunderstorm' ||
    ctx.variant === 'cannot_sleep'
      ? ctx.variant
      : 'singleplayer';

  const [variant, setVariant] = useState<BedtimeVariantMode>(initialVariant);
  const [sleepingCount] = useState(1);
  const [requiredCount] = useState(3);
  const [chatAvail] = useState<BedtimeChatAvailability>(
    BedtimeChatAvailability.Normal,
  );
  const [, setStatus] = useState('');

  useEffect(() => {
    if (
      ctx.variant === 'singleplayer' ||
      ctx.variant === 'multiplayer' ||
      ctx.variant === 'thunderstorm' ||
      ctx.variant === 'cannot_sleep'
    ) {
      setVariant(ctx.variant);
    }
  }, [ctx.variant]);

  const isMultiplayer = variant === 'multiplayer';
  const isLightning = variant === 'thunderstorm';
  const isAbleToSleep = variant !== 'cannot_sleep';

  return (
    <div className="gp-stage gp-stage--dark">
      <div className="gp-screen-viewport">
        <ResourcePackOverrideProvider>
          <BedtimeScreen
            sleepingPlayerCount={isMultiplayer ? sleepingCount : 1}
            requiredSleepingPlayerCount={isMultiplayer ? requiredCount : 1}
            remotePlayersCount={isMultiplayer ? 2 : 0}
            isAbleToSleep={isAbleToSleep}
            isLightning={isLightning}
            chatAvailability={chatAvail}
            showScreen
            onClickWakeUp={() => {
              playSound('random.click');
              setStatus(
                L(ctx.locale, '已离开床铺 (vanillaGameplayLocalPlayerWakeUpCommand)', 'Left bed (wakeUp)'),
              );
            }}
            onClickOpenChat={() => {
              playSound('random.click');
              setStatus(L(ctx.locale, '跳转 /gameplay/chat', 'Navigate -> /gameplay/chat'));
              ctx.onNavigate?.('/gameplay/chat');
            }}
          />
        </ResourcePackOverrideProvider>
      </div>
    </div>
  );
}

/* ==================== 3. Villager / Wandering Trader Trade Screen (`gameplay.trade`) ==================== */

export function GameplayTradeTemplate({
  ctx,
}: {
  readonly ctx: T2TemplateRenderContext;
}): React.ReactElement {
  const playSound = useGameplayTemplateSound();
  const { isNarrow, isGamepad, gameplayInputMode } = resolveResponsiveFlags(ctx);

  const initialTrader = ctx.variant === 'wandering_trader' ? 'wandering_trader' : 'villager';
  const [traderKind, setTraderKind] = useState<'villager' | 'wandering_trader'>(initialTrader);
  const [selectedTierIdx, setSelectedTierIdx] = useState(0);
  const [selectedOfferIdx, setSelectedOfferIdx] = useState(1);
  const [xpBonus, setXpBonus] = useState(0);
  const [hoveredTooltip, setHoveredTooltip] = useState('');
  const [selectedInvSlot, setSelectedInvSlot] = useState<{
    readonly section: 'inventory' | 'hotbar';
    readonly index: number;
  } | null>(null);
  const [, setStatus] = useState('');

  useEffect(() => {
    if (ctx.variant === 'wandering_trader') {
      setTraderKind('wandering_trader');
      setSelectedTierIdx(0);
      setSelectedOfferIdx(0);
    } else if (ctx.variant === 'villager') {
      setTraderKind('villager');
      setSelectedTierIdx(0);
      setSelectedOfferIdx(1);
    }
  }, [ctx.variant]);

  const catalog = useMemo(
    () => createVillagerTradeCatalog(ctx.locale, traderKind),
    [ctx.locale, traderKind],
  );
  const playerInv = useMemo(() => createTradePlayerInventory(ctx.locale), [ctx.locale]);

  const activeTier = catalog.tiers[selectedTierIdx] ?? catalog.tiers[0];
  const activeOffer = activeTier?.offers[selectedOfferIdx] ?? activeTier?.offers[0];

  const buyAItem: ContainerItemData | undefined = activeOffer
    ? {
        id: activeOffer.buyAItemId,
        name: activeOffer.buyAItemName,
        amount: activeOffer.buyAItemAmount,
      }
    : undefined;
  const buyBItem: ContainerItemData | undefined =
    activeOffer?.hasSecondaryBuyItem && activeOffer.buyBItemId
      ? {
          id: activeOffer.buyBItemId,
          name: activeOffer.buyBItemName,
          amount: activeOffer.buyBItemAmount ?? 1,
        }
      : undefined;
  const sellItem: ContainerItemData | undefined =
    activeOffer && !activeOffer.isOutOfUses
      ? {
          id: activeOffer.sellItemId,
          name: activeOffer.sellItemName,
          amount: activeOffer.sellItemAmount,
        }
      : undefined;

  const effectiveXp = Math.min(1, catalog.experienceProgress + xpBonus);
  const effectivePossibleXp = Math.min(1, Math.max(effectiveXp, catalog.experiencePossibleProgress + xpBonus));

  return (
    <div className="gp-stage gp-stage--dark">
      <div className="gp-trade-viewport">
        <ContainerLayout horizontal={!isNarrow} inputMode={gameplayInputMode}>
          <div className={['gp-trade-columns', isNarrow ? 'gp-trade-columns--narrow' : ''].join(' ')}>
            {/* Exact Bedrock 1.26.71 `sk` Trade Panel AST */}
            <GameplayPanel inputMode={gameplayInputMode}>
              <PanelText text={catalog.traderName} />
              <PanelCloseButton onClick={() => playSound('random.click')} />

              {catalog.isExperienceBarVisible && (
                <div style={{ display: 'flex', flexDirection: 'column', gap: '0.2rem', marginTop: '0.2rem', marginBottom: '0.6rem' }}>
                  <div className="gp-trade-xp-row">
                    <PanelText text={L(ctx.locale, '经验进度:', 'Experience progress:')} />
                    <ContainerProgressBar value={effectiveXp} visible />
                  </div>
                  <div className="gp-trade-xp-row">
                    <PanelText text={L(ctx.locale, '预计经验:', 'Possible Experience:')} />
                    <ContainerProgressBar value={effectivePossibleXp} visible />
                  </div>
                </div>
              )}

              <ScrollView
                floating
                inputMode={gameplayInputMode}
                className="gp-trade-offers-scroll"
              >
                <div className="gp-trade-offers-list">
                  {catalog.tiers.map((tEntry, tIdx) => (
                    <React.Fragment key={tIdx}>
                      <TradeTier tradeTier={tEntry.tier}>
                        {tEntry.offers.map((offer, oIdx) => (
                          <TradeOffer
                            key={oIdx}
                            tradeOffer={{
                              ...offer,
                              isSelectedTrade:
                                selectedTierIdx === tIdx && selectedOfferIdx === oIdx,
                            }}
                            interactionTradeTier={tIdx}
                            interactionTradeOffer={oIdx}
                            isTierLocked={!tEntry.tier.isTierUnlocked}
                            onSelectTrade={(ti, oi) => {
                              setSelectedTierIdx(ti);
                              setSelectedOfferIdx(oi);
                              setStatus(
                                `${L(ctx.locale, '选中交易', 'Selected offer')}: ${offer.buyAItemAmount}× ${offer.buyAItemName} → ${offer.sellItemAmount}× ${offer.sellItemName}`,
                              );
                            }}
                            onAutoTrade={() => {
                              setXpBonus((x) => Math.min(0.35, x + 0.08));
                              setStatus(
                                `${L(ctx.locale, '快捷交易完成', 'Auto-traded')}: ${offer.sellItemName}`,
                              );
                            }}
                          />
                        ))}
                      </TradeTier>
                    </React.Fragment>
                  ))}
                </div>
              </ScrollView>

              <PanelSpacing />

              {/* Exact 4x1 Trade2 Fixed Grid from `sk` AST */}
              <ContainerFixedGridLayout columns={4} rows={1}>
                <ItemSlot
                  x={0}
                  y={0}
                  container="trade2Ingredient1Container"
                  index={0}
                  item={buyAItem}
                  inputMode={gameplayInputMode}
                  onHoverChange={(h) =>
                    setHoveredTooltip(h && buyAItem?.name ? `§a${buyAItem.name}` : '')
                  }
                />
                <ItemSlot
                  x={1}
                  y={0}
                  container="trade2Ingredient2Container"
                  index={0}
                  item={buyBItem}
                  inputMode={gameplayInputMode}
                  onHoverChange={(h) =>
                    setHoveredTooltip(h && buyBItem?.name ? `§a${buyBItem.name}` : '')
                  }
                />
                <ContainerText x={2} y={0} text="<->" />
                <ItemSlot
                  x={3}
                  y={0}
                  variant="output"
                  container="trade2ResultPreviewContainer"
                  index={0}
                  item={sellItem}
                  disabled={!sellItem}
                  inputMode={gameplayInputMode}
                  onHoverChange={(h) =>
                    setHoveredTooltip(h && sellItem?.name ? `§e${sellItem.name}` : '')
                  }
                  onClick={() => {
                    if (!sellItem) return;
                    setXpBonus((x) => Math.min(0.35, x + 0.08));
                    setStatus(
                      L(ctx.locale, `交易成功！获得 ${sellItem.name ?? ''}`, `Traded! Received ${sellItem.name ?? ''}`),
                    );
                  }}
                />
              </ContainerFixedGridLayout>

              {hoveredTooltip && (
                <div style={{ marginTop: '0.6rem' }}>
                  <GameplayTooltip text={hoveredTooltip} inputMode={gameplayInputMode} />
                </div>
              )}
            </GameplayPanel>

            {/* Paired Player Inventory */}
            <ContainerInventory
              title={L(ctx.locale, '物品栏', 'Inventory')}
              detachedHotbar={isNarrow}
              stacked={false}
              inventoryItems={ctx.mockPreset === 'empty' ? [] : playerInv.inventory}
              hotbarItems={ctx.mockPreset === 'empty' ? [] : playerInv.hotbar}
              selectedSlot={selectedInvSlot}
              inputMode={gameplayInputMode}
              onSlotClick={(section, index) => {
                setSelectedInvSlot((cur) =>
                  cur?.section === section && cur.index === index ? null : { section, index },
                );
              }}
            />
          </div>
        </ContainerLayout>
      </div>

      {isGamepad && (
        <InputLegend
          inputMode={gameplayInputMode}
          hints={[
            { id: 'trade', label: L(ctx.locale, '选择交易', 'Select Trade'), gamepadButton: 'XboxButtonA' },
            { id: 'back', label: L(ctx.locale, '关闭', 'Close'), gamepadButton: 'XboxButtonB' },
          ]}
        />
      )}
    </div>
  );
}

/* ==================== 4. Pause Menu Debug Drawer (`gameplay.pause_menu_debug_drawer`) ==================== */

export function GameplayPauseMenuDebugDrawerTemplate({
  ctx,
}: {
  readonly ctx: T2TemplateRenderContext;
}): React.ReactElement {
  const [drawerOpen, setDrawerOpen] = useState(true);
  const [showStrippedMetadata] = useState(
    ctx.variant === 'documented_options',
  );

  return (
    <div className="gp-stage gp-stage--dark">
      <div className="gp-drawer-stage">
        <div className="gp-stub-card">
          <div className="gp-stub-header">
            <OreTypography type="header5">
              {L(ctx.locale, '暂停菜单调试抽屉（发行版裁切占位）', 'Pause Menu Debug Drawer (Release-Stripped Stub)')}
            </OreTypography>
            <span className="gp-stub-badge">STUB</span>
          </div>
          <div className="gp-stub-body">
            <div>
              {L(
                ctx.locale,
                '在 Bedrock 1.26.71 gameplay.js 发行版中，路由 /gameplay/pause-menu/debug-drawer 由 _k 传入 options=["toggle-gameplay-ui","toggle-gamepad-floating-cursor"] 至 Ik，但 Ik 在发布构建中忽略 options 并渲染空片段抽屉；点击遮罩层触发 history.goBack()。',
                'In Bedrock 1.26.71 gameplay.js release builds, _k passes options=["toggle-gameplay-ui","toggle-gamepad-floating-cursor"] into Ik, which renders an empty right-anchored Drawer overlay and invokes history.goBack() on overlay dismissal.',
              )}
            </div>
            <div className="gp-stub-actions">
              <OreButton
                variant="primary"
                autoWidth
                onClick={() => setDrawerOpen(true)}
              >
                {L(ctx.locale, '打开右侧 DebugDrawer', 'Open Right DebugDrawer')}
              </OreButton>
            </div>
          </div>
        </div>

        <DebugDrawer
          anchor={DrawerAnchor.Right}
          isOpen={drawerOpen}
          title={L(ctx.locale, '调试抽屉', 'Debug Drawer')}
          onClose={() => {
            setDrawerOpen(false);
            ctx.onNavigate?.('/gameplay/menu');
          }}
        >
          {showStrippedMetadata ? (
            <div style={{ display: 'flex', flexDirection: 'column', gap: '0.8rem', fontSize: '1.3rem' }}>
              <OreTypography type="captionShort" variant="dimmer">
                {L(ctx.locale, '已验证路由传入的 options 列表（发行版已裁切）：', 'Verified route options prop (stripped in release):')}
              </OreTypography>
              <code style={{ color: '#a0e081' }}>• toggle-gameplay-ui</code>
              <code style={{ color: '#a0e081' }}>• toggle-gamepad-floating-cursor</code>
            </div>
          ) : (
            <OreTypography type="captionShort" variant="dimmer">
              {L(ctx.locale, '（发行版构建中 drawerContent 为空 React.Fragment）', '(Empty React.Fragment in 1.26.71 release build)')}
            </OreTypography>
          )}
        </DebugDrawer>
      </div>
    </div>
  );
}

/* ==================== 5. Gameplay Router Error Modal (`gameplay.error_modal`) ==================== */

export function GameplayErrorModalTemplate({
  ctx,
}: {
  readonly ctx: T2TemplateRenderContext;
}): React.ReactElement {
  const [withAction, setWithAction] = useState(
    ctx.variant === 'custom_action' || ctx.mockPreset === 'error',
  );
  const [, setStatus] = useState('');

  useEffect(() => {
    setWithAction(ctx.variant === 'custom_action' || ctx.mockPreset === 'error');
  }, [ctx.variant, ctx.mockPreset]);

  return (
    <div className="gp-stage gp-stage--dark">
      <div className="gp-ddui-viewport">
        <ErrorModal
          inline
          title={L(ctx.locale, '界面加载错误', 'Gameplay Screen Error')}
          errorMessage={
            withAction
              ? L(
                  ctx.locale,
                  '无法渲染当前局内界面（路由绑定查询超时或数据模型缺失）。您可以重试加载或返回上一界面。',
                  'Unable to render the requested gameplay route due to a missing container binding or query timeout.',
                )
              : L(ctx.locale, '出现了一些问题，正在返回上一界面。', 'Something went wrong. Going back to the previous screen.')
          }
          action={
            withAction
              ? {
                  label: L(ctx.locale, '重试加载', 'Retry'),
                  onClick: () => setStatus(L(ctx.locale, '已触发重试操作', 'Triggered Retry action')),
                }
              : undefined
          }
          onDismiss={() => {
            setStatus(L(ctx.locale, '已触发返回 (history.goBack)', 'Triggered Go Back'));
            ctx.onNavigate?.('/gameplay/death');
          }}
        />
      </div>
    </div>
  );
}

/* ==================== 6. Legacy React Block Actors Stub (`gameplay_react.block_actors_stub`) ==================== */

export function GameplayReactBlockActorsStubTemplate({
  ctx,
}: {
  readonly ctx: T2TemplateRenderContext;
}): React.ReactElement {
  return (
    <div className="gp-stage gp-stage--dark">
      <div className="gp-ddui-viewport">
        <div className="gp-stub-card">
          <div className="gp-stub-header">
            <OreTypography type="header5">
              {L(ctx.locale, '旧版 React 方块实体容器路由（空桩）', 'Legacy React Block Actors Route (Null Stub)')}
            </OreTypography>
            <span className="gp-stub-badge">MIGRATED TO SOLIDJS</span>
          </div>
          <div className="gp-stub-body">
            <div>
              {L(
                ctx.locale,
                '已通过源码实证确认：gameplay-react.html 的 cN 路由器将 /gameplay/block-actors/:id 挂载至直接返回 null 的 dO 组件（routes-react.json 默认路由为 /gameplay/block-actors/chest）。全部 16 个方块实体界面在 Bedrock 1.26.71 中已完整迁移至 SolidJS 入口 gameplay-solid.html。',
                'Verified from Bedrock 1.26.71 gameplay-react.js: router cN mounts /gameplay/block-actors/:id to dO which unconditionally returns null. All 16 Block Actor screens have been migrated to gameplay-solid.html (routes-solid.json).',
              )}
            </div>
            <div className="gp-stub-meta">
              <div>
                <strong>Entry:</strong> <code>/hbui/gameplay-react.html</code>
              </div>
              <div>
                <strong>Route:</strong> <code>/gameplay/block-actors/:id</code>
              </div>
              <div>
                <strong>Default Route:</strong> <code>/gameplay/block-actors/chest</code>
              </div>
              <div>
                <strong>Active Replacement:</strong> <code>/hbui/gameplay-solid.html</code>
              </div>
            </div>
            <div className="gp-stub-actions">
              <OreButton
                variant="primary"
                autoWidth
                onClick={() => ctx.onNavigate?.('/gameplay/block-actors/chest')}
              >
                {L(ctx.locale, '跳转 SolidJS 箱子模板', 'Open SolidJS Chest')}
              </OreButton>
              <OreButton
                variant="secondary"
                autoWidth
                onClick={() => ctx.onNavigate?.('/gameplay/block-actors/workbench')}
              >
                {L(ctx.locale, '跳转 SolidJS 工作台', 'Open SolidJS Workbench')}
              </OreButton>
              <OreButton
                variant="secondary"
                autoWidth
                onClick={() => ctx.onNavigate?.('/gameplay/block-actors/anvil')}
              >
                {L(ctx.locale, '跳转 SolidJS 铁砧', 'Open SolidJS Anvil')}
              </OreButton>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}

/* ==================== 7. Legacy React Inventory Stub (`gameplay_react.inventory_stub`) ==================== */

export function GameplayReactInventoryStubTemplate({
  ctx,
}: {
  readonly ctx: T2TemplateRenderContext;
}): React.ReactElement {
  return (
    <div className="gp-stage gp-stage--dark">
      <div className="gp-ddui-viewport">
        <div className="gp-stub-card">
          <div className="gp-stub-header">
            <OreTypography type="header5">
              {L(ctx.locale, '旧版 React 玩家物品栏路由（空桩）', 'Legacy React Inventory Route (Null Stub)')}
            </OreTypography>
            <span className="gp-stub-badge">MIGRATED TO SOLIDJS</span>
          </div>
          <div className="gp-stub-body">
            <div>
              {L(
                ctx.locale,
                '已通过源码实证确认：gameplay-react.html 的 cN 路由器将 /gameplay/inventory 挂载至无条件返回 null 的 fO 组件。完整的生存物品栏、3D 纸娃娃、2×2 合成及 6 页签配方书已由 gameplay-solid.html 的 /gameplay/inventory 接管。',
                'Verified from Bedrock 1.26.71 gameplay-react.js: router cN mounts /gameplay/inventory to fO which unconditionally returns null. Player Inventory is superseded by SolidJS /gameplay/inventory in gameplay-solid.html.',
              )}
            </div>
            <div className="gp-stub-meta">
              <div>
                <strong>Entry:</strong> <code>/hbui/gameplay-react.html</code>
              </div>
              <div>
                <strong>Route:</strong> <code>/gameplay/inventory</code>
              </div>
              <div>
                <strong>Component:</strong> <code>fO () =&gt; null</code>
              </div>
              <div>
                <strong>Active Replacement:</strong> <code>gameplay_solid.inventory</code>
              </div>
            </div>
            <div className="gp-stub-actions">
              <OreButton
                variant="primary"
                autoWidth
                onClick={() => ctx.onNavigate?.('/gameplay/inventory')}
              >
                {L(ctx.locale, '跳转 SolidJS 玩家物品栏', 'Open SolidJS Inventory')}
              </OreButton>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}

/* ==================== 8. Legacy React Gameplay Router Error Modal (`gameplay_react.error_modal`) ==================== */

export function GameplayReactErrorModalTemplate({
  ctx,
}: {
  readonly ctx: T2TemplateRenderContext;
}): React.ReactElement {
  const [withAction, setWithAction] = useState(
    ctx.variant === 'custom_action' || ctx.mockPreset === 'error',
  );
  const [, setStatus] = useState('');

  useEffect(() => {
    setWithAction(ctx.variant === 'custom_action' || ctx.mockPreset === 'error');
  }, [ctx.variant, ctx.mockPreset]);

  return (
    <div className="gp-stage gp-stage--dark">
      <div className="gp-ddui-viewport">
        <ErrorModal
          inline
          title={L(ctx.locale, '旧版 React 局内路由错误', 'Legacy React Gameplay Error')}
          errorMessage={
            withAction
              ? L(
                  ctx.locale,
                  '旧版 gameplay-react.html 路由器捕获到未处理异常（uO errorComponent 是该入口中唯一活跃 UI 表面）。',
                  'Unhandled route exception caught by gameplay-react.js errorComponent uO (the sole active UI surface in gameplay-react.html).',
                )
              : L(ctx.locale, '正在返回上一界面。', 'Going back to the previous screen.')
          }
          action={
            withAction
              ? {
                  label: L(ctx.locale, '切换到 SolidJS 入口', 'Switch to SolidJS'),
                  onClick: () => {
                    setStatus(L(ctx.locale, '跳转 SolidJS 箱子界面', 'Navigating to SolidJS chest'));
                    ctx.onNavigate?.('/gameplay/block-actors/chest');
                  },
                }
              : undefined
          }
          onDismiss={() => setStatus(L(ctx.locale, '已点击返回', 'Clicked Go Back'))}
        />
      </div>
    </div>
  );
}
