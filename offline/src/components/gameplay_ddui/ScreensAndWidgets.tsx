import React, { createContext, useContext, useEffect, useMemo, useRef } from 'react';
import { useOptionalAnimation } from '../../core/animations';
import { resolveOreUrl } from '../../core/assets';
import type { Facet } from '../../core/facet';
import { GeoItemIcon } from './SlotsAndTooltips';
import { InputLegend, OreButton, OreTypography, Spinner } from './ScrollingAndForms';
import {
  BedtimeChatAvailability,
  DeathScreenStage,
  DrawerAnchor,
  useMaybeFacet,
  useSafeGameplaySound,
  type GameplayInputMode,
  type TradeOfferData,
  type TradeTierData,
} from './types';

/* ==================== 32: TradeTier & TradeOffer ==================== */

export interface TradeTierProps {
  readonly tradeTier: TradeTierData | Facet<TradeTierData>;
  readonly children?: React.ReactNode;
  readonly className?: string;
}

export function TradeTier({
  tradeTier,
  children,
  className,
}: TradeTierProps): React.ReactElement {
  const tier = useMaybeFacet<TradeTierData>(tradeTier, {
    tierName: 'Novice',
    isTierVisible: true,
    isTierUnlocked: true,
  });

  return (
    <div
      className={[
        'gd-trade-tier',
        !tier.isTierVisible ? 'gd-trade-tier--hidden' : '',
        !tier.isTierUnlocked ? 'gd-trade-tier--locked' : '',
        className ?? '',
      ]
        .filter(Boolean)
        .join(' ')}
    >
      <div style={{ fontWeight: 700, padding: '0.2rem 0.4rem' }}>{tier.tierName}</div>
      {children}
    </div>
  );
}

export interface TradeOfferProps {
  readonly tradeOffer: TradeOfferData | Facet<TradeOfferData>;
  readonly interactionTradeTier?: number;
  readonly interactionTradeOffer?: number;
  readonly isTierLocked?: boolean;
  readonly onSelectTrade?: (tier: number, offer: number) => void;
  readonly onAutoTrade?: (tier: number, offer: number) => void;
}

export function TradeOffer({
  tradeOffer,
  interactionTradeTier = 0,
  interactionTradeOffer = 0,
  isTierLocked = false,
  onSelectTrade,
  onAutoTrade,
}: TradeOfferProps): React.ReactElement {
  const offer = useMaybeFacet<TradeOfferData>(tradeOffer, {
    buyAItemId: 'emerald',
    buyAItemName: 'Emerald',
    buyAItemAmount: 1,
    sellItemId: 'bread',
    sellItemName: 'Bread',
    sellItemAmount: 6,
    playerHasItemsForTrade: true,
  });
  const playSound = useSafeGameplaySound();
  const unaffordable = offer.playerHasItemsForTrade === false && !isTierLocked;

  return (
    <div
      role="button"
      tabIndex={isTierLocked ? -1 : 0}
      className={[
        'gd-trade-offer',
        unaffordable ? 'gd-trade-offer--unaffordable' : '',
        offer.isSelectedTrade ? 'gd-trade-offer--selected' : '',
        isTierLocked ? 'gd-trade-offer--disabled' : '',
      ]
        .filter(Boolean)
        .join(' ')}
      onClick={() => {
        if (isTierLocked) {
          playSound('ui.reject');
          return;
        }
        playSound('random.click');
        onSelectTrade?.(interactionTradeTier, interactionTradeOffer);
      }}
      onContextMenu={(e) => {
        if (isTierLocked) return;
        e.preventDefault();
        playSound('random.click');
        onAutoTrade?.(interactionTradeTier, interactionTradeOffer);
      }}
    >
      {offer.isSelectedTrade && <span className="gd-trade-offer-part">&gt;</span>}
      <span className="gd-trade-offer-part">{offer.buyAItemAmount}x</span>
      <GeoItemIcon
        itemID={offer.buyAItemId}
        inline
        style={{ width: '1.8rem', height: '1.8rem', flexShrink: 0 }}
      />
      <span className="gd-trade-offer-name">({offer.buyAItemName})</span>

      {offer.hasSecondaryBuyItem && (
        <>
          <span className="gd-trade-offer-part">+ {offer.buyBItemAmount ?? 1}x</span>
          <GeoItemIcon
            itemID={offer.buyBItemId ?? offer.buyAItemId}
            inline
            style={{ width: '1.8rem', height: '1.8rem', flexShrink: 0 }}
          />
          <span className="gd-trade-offer-name">({offer.buyBItemName ?? ''})</span>
        </>
      )}

      <span className="gd-trade-offer-part gd-trade-offer-arrow">
        {offer.isOutOfUses ? '-X->' : '-->'}
      </span>

      <span className="gd-trade-offer-part">{offer.sellItemAmount}x</span>
      <GeoItemIcon
        itemID={offer.sellItemId}
        inline
        style={{ width: '1.8rem', height: '1.8rem', flexShrink: 0 }}
      />
      <span className="gd-trade-offer-name">({offer.sellItemName})</span>
      {offer.isSelectedTrade && <span className="gd-trade-offer-part">&lt;</span>}
    </div>
  );
}

/* ==================== 33: DeathScreen ==================== */

export interface DeathScreenProps {
  readonly deathInfo?: string | Facet<string>;
  readonly stage?: DeathScreenStage | Facet<DeathScreenStage>;
  readonly isHardcoreMode?: boolean | Facet<boolean>;
  readonly isScreenAnimationEnabled?: boolean | Facet<boolean>;
  readonly isSecondaryButtonVisible?: boolean | Facet<boolean>;
  readonly locale?: string;
  readonly onClickRespawn?: () => void;
  readonly onClickGameMenu?: () => void;
  readonly onClickExit?: () => void;
  readonly inputMode?: GameplayInputMode;
  readonly 'data-testid'?: string;
}

export function DeathScreen({
  deathInfo = 'Steve fell from a high place',
  stage = DeathScreenStage.ContentButton,
  isHardcoreMode = false,
  isScreenAnimationEnabled,
  isSecondaryButtonVisible = true,
  locale = 'zh_CN',
  onClickRespawn,
  onClickGameMenu,
  onClickExit,
  inputMode,
  'data-testid': testId = 'wrapper',
}: DeathScreenProps): React.ReactElement {
  const anim = useOptionalAnimation();
  const isZh = (locale ?? 'zh_CN').toLowerCase().startsWith('zh');
  const resolvedInfo = useMaybeFacet(deathInfo, '');
  const resolvedStage = useMaybeFacet(stage, DeathScreenStage.ContentButton);
  const hardcore = useMaybeFacet(isHardcoreMode, false);
  const animEnabled = useMaybeFacet(
    isScreenAnimationEnabled,
    anim ? anim.screenAnimationEnabled : true,
  );
  const showSecondary = useMaybeFacet(isSecondaryButtonVisible, true);

  const isHidden = resolvedStage === DeathScreenStage.Hidden;
  const isStart = resolvedStage === DeathScreenStage.Start;
  const isEnd = resolvedStage === DeathScreenStage.End;
  const isVisibleOverlay = !isHidden && !isStart && !isEnd;

  const showPrompt =
    resolvedStage === DeathScreenStage.ContentPrompt ||
    resolvedStage === DeathScreenStage.ContentButton ||
    resolvedStage === DeathScreenStage.ContentButtonInstant;
  const showButtons =
    resolvedStage === DeathScreenStage.ContentButton ||
    resolvedStage === DeathScreenStage.ContentButtonInstant;
  const showSpinner =
    resolvedStage === DeathScreenStage.Respawning ||
    resolvedStage === DeathScreenStage.ExitingWorld ||
    resolvedStage === DeathScreenStage.ImmediateRespawnInitialWait;

  const showLegend = showButtons && (inputMode === 'gamepad' || inputMode === 'keyboard');

  return (
    <div
      className={[
        'gd-death-screen',
        animEnabled ? 'gd-death-screen--animated' : '',
        isHidden ? 'gd-death-screen--hidden' : '',
        isStart ? 'gd-death-screen--start' : '',
        isVisibleOverlay ? 'gd-death-screen--visible' : '',
        isEnd ? 'gd-death-screen--end' : '',
        showPrompt ? 'gd-death-screen--show-prompt' : '',
        showButtons ? 'gd-death-screen--show-buttons' : '',
        showSpinner ? 'gd-death-screen--show-spinner' : '',
      ]
        .filter(Boolean)
        .join(' ')}
      data-testid={testId}
      data-stage={DeathScreenStage[resolvedStage]}
    >
      <div className="gd-death-main">
        <div className="gd-death-message">
          <OreTypography type="header3" align="center" shadow>
            {hardcore
              ? isZh
                ? '游戏结束！'
                : 'Game Over!'
              : isZh
                ? '您失败了！'
                : 'You Died!'}
          </OreTypography>
          <OreTypography type="body" align="center" shadow data-testid="gameplay/death-info">
            {resolvedInfo}
          </OreTypography>
        </div>

        <div className="gd-death-actions">
          {hardcore ? (
            <>
              <OreButton
                variant="primary"
                data-testid="gameplay/death-respawn"
                onClick={onClickRespawn}
              >
                {isZh ? '旁观世界' : 'Spectate World'}
              </OreButton>
              {showSecondary && (
                <OreButton
                  variant="destructive"
                  data-testid="gameplay/death-game-menu"
                  onClick={onClickExit ?? onClickGameMenu}
                >
                  {isZh ? '退出世界' : 'Exit World'}
                </OreButton>
              )}
            </>
          ) : (
            <>
              <OreButton
                variant="primary"
                data-testid="gameplay/death-respawn"
                onClick={onClickRespawn}
              >
                {isZh ? '重生' : 'Respawn'}
              </OreButton>
              {showSecondary && (
                <OreButton
                  variant="secondary"
                  data-testid="gameplay/death-game-menu"
                  onClick={onClickGameMenu}
                >
                  {isZh ? '游戏菜单' : 'Main Menu'}
                </OreButton>
              )}
            </>
          )}
        </div>
      </div>

      <div className="gd-death-spinner">
        <Spinner
          label={
            resolvedStage === DeathScreenStage.ExitingWorld
              ? isZh
                ? '正在退出世界…'
                : 'Exiting world...'
              : isZh
                ? '正在重生…'
                : 'Respawning...'
          }
        />
        <OreTypography type="captionShort" align="center" shadow>
          {resolvedStage === DeathScreenStage.ExitingWorld
            ? isZh
              ? '正在退出世界…'
              : 'Exiting world...'
            : isZh
              ? '正在重生…'
              : 'Respawning...'}
        </OreTypography>
      </div>

      {showLegend && (
        <InputLegend
          pinned
          inputMode={inputMode}
          hints={[
            {
              id: 'select',
              label: isZh ? '选择' : 'Select',
              gamepadButton: 'XboxButtonA',
              keyboardKey: 'ENTER',
            },
          ]}
        />
      )}
    </div>
  );
}

/* ==================== 34: BedtimeScreen ==================== */

export interface BedtimeScreenProps {
  readonly sleepingPlayerCount?: number | Facet<number>;
  readonly requiredSleepingPlayerCount?: number | Facet<number>;
  readonly remotePlayersCount?: number | Facet<number>;
  readonly isAbleToSleep?: boolean | Facet<boolean>;
  readonly isLightning?: boolean | Facet<boolean>;
  readonly chatAvailability?: BedtimeChatAvailability | Facet<BedtimeChatAvailability>;
  readonly showScreen?: boolean | Facet<boolean>;
  readonly onClickWakeUp?: () => void;
  readonly onClickOpenChat?: () => void;
  readonly 'data-testid'?: string;
}

export function BedtimeScreen({
  sleepingPlayerCount = 1,
  requiredSleepingPlayerCount = 1,
  remotePlayersCount = 0,
  isAbleToSleep = true,
  isLightning = false,
  chatAvailability = BedtimeChatAvailability.Normal,
  showScreen = true,
  onClickWakeUp,
  onClickOpenChat,
  'data-testid': testId = 'bedtime-wrapper',
}: BedtimeScreenProps): React.ReactElement {
  const anim = useOptionalAnimation();
  const animEnabled = anim ? anim.screenAnimationEnabled : true;
  const sleeping = useMaybeFacet(sleepingPlayerCount, 1);
  const required = useMaybeFacet(requiredSleepingPlayerCount, 1);
  const remotes = useMaybeFacet(remotePlayersCount, 0);
  const canSleep = useMaybeFacet(isAbleToSleep, true);
  const lightning = useMaybeFacet(isLightning, false);
  const chat = useMaybeFacet(chatAvailability, BedtimeChatAvailability.Normal);
  const shown = useMaybeFacet(showScreen, true);

  const isMultiplayer = remotes > 0;
  let statusText = '';
  if (!canSleep) {
    statusText = 'You may not rest now';
  } else if (isMultiplayer) {
    statusText =
      sleeping >= required
        ? lightning
          ? 'Sleeping through this thunderstorm...'
          : 'Sleeping through this night...'
        : `${sleeping}/${required} players sleeping`;
  } else {
    statusText = lightning ? 'Sleeping through this thunderstorm...' : 'Good night...';
  }

  return (
    <div
      className={[
        'gd-bedtime-screen',
        animEnabled ? 'gd-bedtime-screen--animated' : '',
        shown ? 'gd-bedtime-screen--shown' : '',
      ]
        .filter(Boolean)
        .join(' ')}
      data-testid={testId}
    >
      <div className="gd-bedtime-curtain-top" aria-hidden="true" />
      <div className="gd-bedtime-curtain-bottom" aria-hidden="true" />

      <div className="gd-bedtime-inner">
        <div className="gd-bedtime-message">
          <OreTypography type="header5B" align="center" shadow>
            {statusText}
          </OreTypography>
        </div>

        <div className="gd-bedtime-controls">
          <OreButton
            variant="secondary"
            data-testid="leave-bed-button"
            onClick={onClickWakeUp}
          >
            Leave Bed
          </OreButton>

          {isMultiplayer && (
            <>
              <OreButton
                variant="secondary"
                disabled={chat === BedtimeChatAvailability.ChatScreenDisabled}
                onClick={onClickOpenChat}
              >
                Open Chat
              </OreButton>
              {chat !== BedtimeChatAvailability.Normal && (
                <OreTypography type="captionLong" align="center" variant="dimmer">
                  {chat === BedtimeChatAvailability.ChattingDisabled
                    ? 'Chatting is muted in your settings.'
                    : 'Chat screen is disabled on this server.'}
                </OreTypography>
              )}
            </>
          )}
        </div>
      </div>
    </div>
  );
}

/* ==================== 35: Drawer & DebugDrawer ==================== */

export interface DrawerProps {
  readonly anchor?: DrawerAnchor;
  readonly isOpen: boolean;
  readonly drawerContent: (isOpen: boolean) => React.ReactNode;
  readonly companionContent?: React.ReactNode;
  readonly overlayContent?: React.ReactNode;
  readonly onOverlayClick?: () => void;
  readonly disableAnimation?: boolean;
  readonly disableSound?: boolean;
  readonly disabled?: boolean;
}

function DrawerBase({
  anchor = DrawerAnchor.Right,
  isOpen,
  drawerContent,
  companionContent,
  overlayContent,
  onOverlayClick,
  disableAnimation = false,
  disableSound = false,
  disabled = false,
}: DrawerProps): React.ReactElement {
  const anim = useOptionalAnimation();
  const noAnim = disableAnimation || (anim ? !anim.screenAnimationEnabled : false);
  const playSound = useSafeGameplaySound();
  const prevOpenRef = useRef<boolean>(isOpen);

  useEffect(() => {
    if (prevOpenRef.current !== isOpen) {
      prevOpenRef.current = isOpen;
      if (!disableSound && !disabled) {
        playSound(isOpen ? 'ui.drawer_open' : 'ui.drawer_close');
      }
    }
  }, [isOpen, disableSound, disabled, playSound]);

  return (
    <div className={`gd-drawer-container gd-drawer-container--${anchor}`}>
      <div
        className={[
          'gd-drawer-backdrop',
          isOpen ? 'gd-drawer-backdrop--open' : '',
          noAnim ? 'gd-drawer-no-anim' : '',
        ]
          .filter(Boolean)
          .join(' ')}
        onClick={() => {
          if (!disabled) onOverlayClick?.();
        }}
      >
        {overlayContent}
      </div>

      <div
        className={[
          'gd-drawer-panel',
          `gd-drawer-panel--${anchor}`,
          isOpen ? 'gd-drawer-panel--open' : '',
          noAnim ? 'gd-drawer-no-anim' : '',
        ]
          .filter(Boolean)
          .join(' ')}
      >
        {drawerContent(isOpen)}
      </div>

      {companionContent && (
        <div
          className={[
            'gd-drawer-companion',
            isOpen ? 'gd-drawer-companion--open' : '',
            noAnim ? 'gd-drawer-no-anim' : '',
          ]
            .filter(Boolean)
            .join(' ')}
        >
          {companionContent}
        </div>
      )}
    </div>
  );
}

export const Drawer = Object.assign(DrawerBase, {
  Anchor: DrawerAnchor,
});

export interface DebugDrawerProps {
  readonly isOpen: boolean;
  readonly onClose?: () => void;
  readonly title?: string;
  readonly children?: React.ReactNode;
  readonly anchor?: DrawerAnchor;
}

export function DebugDrawer({
  isOpen,
  onClose,
  title = 'Debug Drawer',
  children,
  anchor = DrawerAnchor.Right,
}: DebugDrawerProps): React.ReactElement {
  return (
    <Drawer
      anchor={anchor}
      isOpen={isOpen}
      onOverlayClick={onClose}
      drawerContent={() => (
        <div
          style={{
            width: anchor === DrawerAnchor.Left || anchor === DrawerAnchor.Right ? '24rem' : '100%',
            padding: '1.2rem',
            display: 'flex',
            flexDirection: 'column',
            gap: '0.8rem',
          }}
        >
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
            <OreTypography type="header5">{title}</OreTypography>
            {onClose && (
              <OreButton variant="secondary" autoWidth onClick={onClose}>
                Close
              </OreButton>
            )}
          </div>
          {children}
        </div>
      )}
    />
  );
}

/* ==================== 36: ResourcePackOverrideProvider ==================== */

export interface LegacyNineSliceTextureOverride {
  readonly path: string;
  readonly sliceSize: number | readonly [number, number, number, number];
  readonly uvScale?: readonly [number, number];
}

export type LegacyRgbTint = readonly [number, number, number];

export interface ResourcePackOverrideRule {
  readonly state: 'default' | 'hover' | 'pressed' | 'locked';
  readonly texture?: LegacyNineSliceTextureOverride;
  readonly textColor?: LegacyRgbTint;
  readonly borderTint?: LegacyRgbTint;
}

export interface CompiledResourcePackOverride {
  readonly borderImageSource?: string;
  readonly borderImageSlice?: string;
  readonly borderImageWidth?: string;
  readonly color?: string;
  /** Exact Bedrock Cohtml `coh-color-matrix(...)` string */
  readonly cohColorMatrix?: string;
  /** Standard browser fallback tint CSS color */
  readonly tintRgbCss?: string;
}

/**
 * Exact Bedrock 1.26.71 legacy JSON UI -> Ore UI style compiler (`gameplay.js` `$C`/`GC`/`HC`).
 */
export function compileResourcePackOverride(
  rule: ResourcePackOverrideRule,
  disablePackProtocol = false,
): CompiledResourcePackOverride {
  const out: {
    borderImageSource?: string;
    borderImageSlice?: string;
    borderImageWidth?: string;
    color?: string;
    cohColorMatrix?: string;
    tintRgbCss?: string;
  } = {};

  if (rule.texture) {
    const rawPath = rule.texture.path;
    const resolved = disablePackProtocol
      ? rawPath
      : resolveOreUrl(rawPath.includes('://') || rawPath.startsWith('/') ? rawPath : `pack://${rawPath}`);
    out.borderImageSource = `url("${resolved}")`;

    const [sx, sy] = rule.texture.uvScale ?? [1, 1];
    const s = Array.isArray(rule.texture.sliceSize)
      ? rule.texture.sliceSize
      : ([rule.texture.sliceSize, rule.texture.sliceSize, rule.texture.sliceSize, rule.texture.sliceSize] as const);

    // Exact Bedrock `[left, top, right, bottom]` -> CSS `top right bottom left fill` mapping from gameplay.js
    out.borderImageSlice = `${s[1] * sx} ${s[2] * sy} ${s[3] * sx} ${s[0] * sy} fill`;
    out.borderImageWidth = Array.isArray(rule.texture.sliceSize)
      ? `${s[1] * 0.2}rem ${s[2] * 0.2}rem ${s[3] * 0.2}rem ${s[0] * 0.2}rem`
      : `${(rule.texture.sliceSize as number) * 0.2}rem`;
  }

  if (rule.textColor) {
    const [r, g, b] = rule.textColor;
    out.color = `rgb(${Math.round(r * 255)}, ${Math.round(g * 255)}, ${Math.round(b * 255)})`;
  }

  if (rule.borderTint) {
    const [r, g, b] = rule.borderTint;
    out.cohColorMatrix = `coh-color-matrix(${r}, 0, 0, 0, 0, 0, ${g}, 0, 0, 0, 0, 0, ${b}, 0, 0, 0, 0, 0, 1, 0)`;
    out.tintRgbCss = `rgb(${Math.round(r * 255)}, ${Math.round(g * 255)}, ${Math.round(b * 255)})`;
  }

  return out;
}

export interface ResourcePackOverrideContextValue {
  readonly disablePackProtocol: boolean;
  readonly overrides: Readonly<Record<string, readonly ResourcePackOverrideRule[]>>;
  readonly compileFor: (
    controlKey: string,
    state?: ResourcePackOverrideRule['state'],
  ) => CompiledResourcePackOverride | null;
}

const ResourcePackOverrideContext = createContext<ResourcePackOverrideContextValue>({
  disablePackProtocol: false,
  overrides: {},
  compileFor: () => null,
});

export function useResourcePackOverrides(): ResourcePackOverrideContextValue {
  return useContext(ResourcePackOverrideContext);
}

export interface ResourcePackOverrideProviderProps {
  readonly children: React.ReactNode;
  readonly disablePackProtocol?: boolean;
  readonly overrides?: Readonly<Record<string, readonly ResourcePackOverrideRule[]>>;
}

export function ResourcePackOverrideProvider({
  children,
  disablePackProtocol = false,
  overrides = {},
}: ResourcePackOverrideProviderProps): React.ReactElement {
  const value = useMemo<ResourcePackOverrideContextValue>(
    () => ({
      disablePackProtocol,
      overrides,
      compileFor: (controlKey, state = 'default') => {
        const list = overrides[controlKey];
        if (!list) return null;
        const found = list.find((r) => r.state === state) ?? list.find((r) => r.state === 'default');
        return found ? compileResourcePackOverride(found, disablePackProtocol) : null;
      },
    }),
    [disablePackProtocol, overrides],
  );

  return (
    <ResourcePackOverrideContext.Provider value={value}>
      {children}
    </ResourcePackOverrideContext.Provider>
  );
}
