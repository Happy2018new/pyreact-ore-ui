import React, { useState } from 'react';
import {
  ContainerFixedGridLayout,
  ContainerLayout,
  GameplayPanel,
  GameplayScopeContainer,
  InternalPanel,
  PanelCloseButton,
  PanelDecoration,
  PanelSpacing,
  PanelText,
  PanelVisualEffects,
} from './PanelsAndContainers';
import {
  BundleTooltip,
  ContainerInventory,
  ContainerProgressBar,
  ContainerText,
  FloatingCursorItem,
  GamepadFocusIndicator,
  GameplayTooltip,
  GeoItemIcon,
  ItemSlot,
  ItemTransferAnimator,
  OreProgressBar,
  ProgressBarSlider,
  SplitAmountSelector,
} from './SlotsAndTooltips';
import {
  BaseSlider,
  BaseSwitch,
  BaseTextField,
  Checkbox,
  ContainerScrollableGrid,
  Dropdown,
  ErrorModal,
  FlexPaddingContainer,
  FormSlider,
  FormSwitch,
  InputLegend,
  ModalDialog,
  OreButton,
  OreTypography,
  ScrollView,
  Spacing,
  Spinner,
  TextField,
} from './ScrollingAndForms';
import {
  BedtimeScreen,
  DeathScreen,
  DebugDrawer,
  ResourcePackOverrideProvider,
  TradeOffer,
  TradeTier,
  useResourcePackOverrides,
} from './ScreensAndWidgets';
import {
  createSampleCustomFormData,
  createSampleMessageBoxData,
  DDUI_TEMPLATE_CUSTOM_FORM,
  DDUI_TEMPLATE_MC_CUSTOM_FORM,
  DDUI_TEMPLATE_MESSAGE_BOX,
  DDUIContainerFixedGridLayout,
  DDUIContainerLayout,
  DDUIContainerProgressBar,
  DDUIContainerSlot,
  DDUIContainerText,
  DDUIContext,
  DDUIContextList,
  DDUIFormButton,
  DDUIFormCloseButton,
  DDUIFormDivider,
  DDUIFormDotCloseButton,
  DDUIFormDotPanel,
  DDUIFormDotSpacing,
  DDUIFormDotText,
  DDUIFormDotTextField,
  DDUIFormDropdown,
  DDUIFormHorizontalStack,
  DDUIFormImage,
  DDUIFormPanel,
  DDUIFormScrollView,
  DDUIFormSlider,
  DDUIFormSpacing,
  DDUIFormSwitch,
  DDUIFormText,
  DDUIFormTextField,
  DDUIPanel,
  DDUIPanelCloseButton,
  DDUIPanelSpacing,
  DDUIPanelText,
  DDUIPrimitiveCheckbox,
  DDUIRenderer,
  DDUITestSourcePack,
  DDUITradeOffer,
  DDUITradeTier,
  DDUIVisibility,
} from './DDUI';
import {
  ANVIL_SCOPES,
  BedtimeChatAvailability,
  BUNDLE_DYE_COLORS,
  ContainerItemStatusType,
  COPPER_CHEST_SCOPES,
  DeathScreenStage,
  DrawerAnchor,
  FURNACE_SCOPES,
  SHULKER_BOX_SCOPES,
  type BundleColor,
  type ContainerItemData,
  type GameplayInputMode,
  type T1GallerySpec,
} from './types';

/* ==================== Small Helper Controls for Gallery Cards ==================== */

const DEMO_BAR_STYLE: React.CSSProperties = {
  display: 'flex',
  flexWrap: 'wrap',
  gap: '0.6rem',
  marginBottom: '0.8rem',
  alignItems: 'center',
};

const DEMO_CHIP_STYLE = (active: boolean): React.CSSProperties => ({
  padding: '0.3rem 0.7rem',
  fontSize: '1.1rem',
  border: '1px solid #1e1e1f',
  background: active ? '#3c8527' : '#313233',
  color: '#ffffff',
  cursor: 'pointer',
  fontFamily: '"Minecraft Seven v2", sans-serif',
});

const SAMPLE_ITEMS: readonly ContainerItemData[] = [
  { id: 'diamond_sword', name: 'Diamond Sword', amount: 1, statusType: ContainerItemStatusType.Damage, statusValue: 420, statusMax: 1561 },
  { id: 'iron_pickaxe', name: 'Iron Pickaxe', amount: 1, statusType: ContainerItemStatusType.Damage, statusValue: 210, statusMax: 250 },
  { id: 'torch', name: 'Torch', amount: 64 },
  { id: 'golden_apple', name: 'Golden Apple', amount: 12 },
  { id: 'bundle', name: 'Bundle', amount: 1, statusType: ContainerItemStatusType.Fullness, statusValue: 40, statusMax: 64, isOpenBundle: true, bundleColor: 'red' },
  { id: 'emerald', name: 'Emerald', amount: 128 },
  { id: 'oak_planks', name: 'Oak Planks', amount: 32 },
  { id: 'ender_pearl', name: 'Ender Pearl', amount: 16 },
  { id: 'cooked_beef', name: 'Steak', amount: 48 },
];

/* ==================== Stateful Interactive Demos ==================== */

function PanelScopeDemo(): React.ReactElement {
  const scopes = [
    'gameplay',
    'dark',
    'modalForm',
    'chest',
    'enderChest',
    'barrel',
    ...COPPER_CHEST_SCOPES,
    ...FURNACE_SCOPES,
    ...ANVIL_SCOPES,
    SHULKER_BOX_SCOPES[0],
    SHULKER_BOX_SCOPES[2],
    SHULKER_BOX_SCOPES[11],
  ];
  const [scope, setScope] = useState<string>('chest');
  const [stacked, setStacked] = useState(false);

  return (
    <div>
      <div style={DEMO_BAR_STYLE}>
        <select
          value={scope}
          onChange={(e) => setScope(e.target.value)}
          style={{ padding: '0.3rem 0.6rem', background: '#242425', color: '#fff', border: '1px solid #58585a' }}
        >
          {scopes.map((s) => (
            <option key={s} value={s}>
              .{s}
            </option>
          ))}
        </select>
        <button type="button" style={DEMO_CHIP_STYLE(stacked)} onClick={() => setStacked((v) => !v)}>
          stacked={String(stacked)}
        </button>
      </div>
      <GameplayPanel colorMode={scope} stacked={stacked} showDecoration>
        <PanelText type="header" text={`Panel (.${scope})`} />
        <PanelSpacing />
        <PanelText text="Uses exact 9-slice --panelBorderImageSource & --panelPadding tokens." />
      </GameplayPanel>
    </div>
  );
}

function PanelCloseButtonDemo(): React.ReactElement {
  const [clicks, setClicks] = useState(0);
  return (
    <GameplayPanel colorMode="chest" style={{ minWidth: '24rem' }}>
      <PanelText type="header" text="Chest" />
      <PanelCloseButton onClick={() => setClicks((c) => c + 1)} />
      <PanelSpacing />
      <PanelText text={`Close clicked: ${clicks} time(s)`} />
    </GameplayPanel>
  );
}

function PanelDecorationDemo(): React.ReactElement {
  const [scope, setScope] = useState<string>('copperChestOxidized');
  return (
    <div>
      <div style={DEMO_BAR_STYLE}>
        {['chest', 'enderChest', 'copperChest', 'copperChestExposed', 'copperChestWeathered', 'copperChestOxidized', 'shulkerBoxPurple'].map((s) => (
          <button key={s} type="button" style={DEMO_CHIP_STYLE(scope === s)} onClick={() => setScope(s)}>
            {s}
          </button>
        ))}
      </div>
      <GameplayPanel colorMode={scope} style={{ minWidth: '26rem', marginTop: '1.2rem' }}>
        <PanelDecoration />
        <PanelVisualEffects />
        <PanelText type="header" text={`Decoration: .${scope}`} />
        <PanelSpacing />
        <PanelText text="Renders top latch & visual effects tokens." />
      </GameplayPanel>
    </div>
  );
}

function ContainerLayoutDemo(): React.ReactElement {
  const [horizontal, setHorizontal] = useState(false);
  const [mode, setMode] = useState<GameplayInputMode>('mouse');
  return (
    <div>
      <div style={DEMO_BAR_STYLE}>
        <button type="button" style={DEMO_CHIP_STYLE(horizontal)} onClick={() => setHorizontal((v) => !v)}>
          {horizontal ? 'Horizontal' : 'Vertical'}
        </button>
        <button type="button" style={DEMO_CHIP_STYLE(mode === 'touch')} onClick={() => setMode(mode === 'touch' ? 'mouse' : 'touch')}>
          {mode === 'touch' ? 'Mobile Touch (.largerTouchAreas)' : 'PC Mouse'}
        </button>
      </div>
      <ContainerLayout horizontal={horizontal} inputMode={mode} colorMode="furnace">
        <GameplayPanel colorMode="furnace" inputMode={mode}>
          <PanelText type="header" text="Furnace" />
          <PanelSpacing />
          <div style={{ display: 'flex', gap: '0.4rem' }}>
            <ItemSlot item={SAMPLE_ITEMS[2]} inputMode={mode} />
            <ItemSlot variant="output" item={SAMPLE_ITEMS[8]} inputMode={mode} />
          </div>
        </GameplayPanel>
        <GameplayPanel stacked={!horizontal} inputMode={mode}>
          <PanelText text="Inventory" />
          <PanelSpacing />
          <div style={{ display: 'flex' }}>
            {SAMPLE_ITEMS.slice(0, 4).map((it, i) => (
              <ItemSlot key={i} item={it} inputMode={mode} />
            ))}
          </div>
        </GameplayPanel>
      </ContainerLayout>
    </div>
  );
}

function ContainerInventoryDemo(): React.ReactElement {
  const [detached, setDetached] = useState(false);
  const [mode, setMode] = useState<GameplayInputMode>('mouse');
  const [sel, setSel] = useState<{ section: 'inventory' | 'hotbar'; index: number } | null>({
    section: 'hotbar',
    index: 0,
  });

  return (
    <div>
      <div style={DEMO_BAR_STYLE}>
        <button type="button" style={DEMO_CHIP_STYLE(detached)} onClick={() => setDetached((v) => !v)}>
          detachedHotbar={String(detached)}
        </button>
        <button type="button" style={DEMO_CHIP_STYLE(mode === 'touch')} onClick={() => setMode(mode === 'touch' ? 'mouse' : 'touch')}>
          {mode === 'touch' ? 'Touch (.largerTouchAreas)' : 'PC'}
        </button>
      </div>
      <ContainerInventory
        detachedHotbar={detached}
        stacked={false}
        inputMode={mode}
        inventoryItems={SAMPLE_ITEMS}
        hotbarItems={SAMPLE_ITEMS}
        selectedSlot={sel}
        onSlotClick={(section, index) => setSel({ section, index })}
      />
    </div>
  );
}

function ItemSlotDemo(): React.ReactElement {
  const [mode, setMode] = useState<GameplayInputMode>('mouse');
  const [touchSel, setTouchSel] = useState(false);
  return (
    <div>
      <div style={DEMO_BAR_STYLE}>
        <button type="button" style={DEMO_CHIP_STYLE(mode === 'touch')} onClick={() => setMode(mode === 'touch' ? 'mouse' : 'touch')}>
          {mode === 'touch' ? 'Touch (4.4rem)' : 'PC (3.8rem)'}
        </button>
        <button type="button" style={DEMO_CHIP_STYLE(touchSel)} onClick={() => setTouchSel((v) => !v)}>
          touchSelected={String(touchSel)}
        </button>
      </div>
      <GameplayScopeContainer inputMode={mode}>
        <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.8rem', alignItems: 'center' }}>
          <ItemSlot item={SAMPLE_ITEMS[0]} inputMode={mode} touchSelected={touchSel} />
          <ItemSlot variant="output" item={SAMPLE_ITEMS[3]} inputMode={mode} />
          <ItemSlot variant="hotbar" item={SAMPLE_ITEMS[2]} inputMode={mode} />
          <ItemSlot item={SAMPLE_ITEMS[6]} selected inputMode={mode} />
          <ItemSlot item={SAMPLE_ITEMS[7]} disabled inputMode={mode} />
          <ItemSlot item={SAMPLE_ITEMS[8]} ghostItem inputMode={mode} />
        </div>
      </GameplayScopeContainer>
    </div>
  );
}

function FloatingCursorDemo(): React.ReactElement {
  const [pos, setPos] = useState({ x: 96, y: 48 });
  const [flying, setFlying] = useState(false);

  return (
    <GameplayScopeContainer>
      <div
        style={{
          position: 'relative',
          height: '12rem',
          background: '#242425',
          border: '0.2rem solid #1e1e1f',
          overflow: 'hidden',
        }}
        onMouseMove={(e) => {
          const r = e.currentTarget.getBoundingClientRect();
          setPos({ x: e.clientX - r.left, y: e.clientY - r.top });
        }}
      >
        <div style={{ padding: '0.6rem', color: '#d0d1d4', fontSize: '1.2rem' }}>
          Move cursor inside box ·{' '}
          <button type="button" style={DEMO_CHIP_STYLE(flying)} onClick={() => setFlying((v) => !v)}>
            Trigger Transfer Anim
          </button>
        </div>
        <FloatingCursorItem contained item={SAMPLE_ITEMS[3]} x={pos.x} y={pos.y} />
        <ItemTransferAnimator
          item={SAMPLE_ITEMS[2]}
          from={{ x: 24, y: 60 }}
          to={{ x: 220, y: 60 }}
          active={flying}
        />
      </div>
    </GameplayScopeContainer>
  );
}

function BundleTooltipDemo(): React.ReactElement {
  const [color, setColor] = useState<BundleColor>('default');
  const [weight, setWeight] = useState(44);
  return (
    <div>
      <div style={DEMO_BAR_STYLE}>
        <select
          value={color}
          onChange={(e) => setColor(e.target.value as BundleColor)}
          style={{ padding: '0.3rem 0.6rem', background: '#242425', color: '#fff', border: '1px solid #58585a' }}
        >
          {BUNDLE_DYE_COLORS.map((c) => (
            <option key={c} value={c}>
              {c}
            </option>
          ))}
        </select>
        <button type="button" style={DEMO_CHIP_STYLE(weight === 0)} onClick={() => setWeight(0)}>Empty</button>
        <button type="button" style={DEMO_CHIP_STYLE(weight === 44)} onClick={() => setWeight(44)}>Partial</button>
        <button type="button" style={DEMO_CHIP_STYLE(weight === 64)} onClick={() => setWeight(64)}>Full</button>
      </div>
      <div style={{ paddingTop: '1.4rem' }}>
        <BundleTooltip
          bundle={{
            name: color === 'default' ? 'Bundle' : `${color} Bundle`,
            weight,
            capacity: 64,
            colorMode: color,
            items: weight === 0 ? [] : SAMPLE_ITEMS.slice(0, 6),
          }}
        />
      </div>
    </div>
  );
}

function SplitAmountDemo(): React.ReactElement {
  const [amount, setAmount] = useState(32);
  return (
    <GameplayScopeContainer inputMode="touch">
      <div style={{ display: 'flex', flexDirection: 'column', gap: '0.8rem', alignItems: 'flex-start' }}>
        <SplitAmountSelector amount={amount} max={64} isActive onChange={setAmount} />
        <div style={{ color: '#d0d1d4', fontSize: '1.2rem' }}>
          Drag bar horizontally (touch long-press split): {amount} / 64
        </div>
      </div>
    </GameplayScopeContainer>
  );
}

function ProgressBarSliderDemo(): React.ReactElement {
  const [val, setVal] = useState(38);
  const [neg, setNeg] = useState(false);
  return (
    <GameplayScopeContainer>
      <div style={DEMO_BAR_STYLE}>
        <button type="button" style={DEMO_CHIP_STYLE(!neg)} onClick={() => setNeg(false)}>Positive</button>
        <button type="button" style={DEMO_CHIP_STYLE(neg)} onClick={() => setNeg(true)}>Negative</button>
      </div>
      <div style={{ width: '20rem' }}>
        <ProgressBarSlider semantic={neg ? 'negative' : 'positive'} amount={val} max={64} isActive onChange={setVal} />
      </div>
    </GameplayScopeContainer>
  );
}

function GamepadFocusIndicatorDemo(): React.ReactElement {
  const [idx, setIdx] = useState(0);
  const [inverted, setInverted] = useState(false);
  const targets = [
    { x: 12, y: 12, w: 68, h: 36, label: 'Slot A' },
    { x: 92, y: 12, w: 68, h: 36, label: 'Slot B' },
    { x: 172, y: 12, w: 84, h: 36, label: 'Output' },
  ];
  const cur = targets[idx];

  return (
    <GameplayScopeContainer>
      <div style={DEMO_BAR_STYLE}>
        <button type="button" style={DEMO_CHIP_STYLE(inverted)} onClick={() => setInverted((v) => !v)}>
          variant={inverted ? 'inverted' : 'default'}
        </button>
      </div>
      <div style={{ position: 'relative', height: '6.4rem', background: '#242425', border: '1px solid #58585a' }}>
        {targets.map((t, i) => (
          <button
            key={t.label}
            type="button"
            onClick={() => setIdx(i)}
            style={{
              position: 'absolute',
              left: t.x,
              top: t.y,
              width: t.w,
              height: t.h,
              background: '#48494a',
              color: '#fff',
              border: '1px solid #1e1e1f',
              cursor: 'pointer',
            }}
          >
            {t.label}
          </button>
        ))}
        <GamepadFocusIndicator
          x={cur.x - 4}
          y={cur.y - 4}
          width={cur.w + 8}
          height={cur.h + 8}
          variant={inverted ? 'inverted' : 'default'}
          style={{ zIndex: 10 }}
        />
      </div>
    </GameplayScopeContainer>
  );
}

function ScrollViewDemo(): React.ReactElement {
  const [mode, setMode] = useState<GameplayInputMode>('mouse');
  const [floating, setFloating] = useState(false);
  return (
    <div>
      <div style={DEMO_BAR_STYLE}>
        <button type="button" style={DEMO_CHIP_STYLE(mode === 'mouse')} onClick={() => setMode('mouse')}>PC MouseScrollbar</button>
        <button type="button" style={DEMO_CHIP_STYLE(mode === 'touch')} onClick={() => setMode('touch')}>Mobile Touch Fade</button>
        <button type="button" style={DEMO_CHIP_STYLE(floating)} onClick={() => setFloating((v) => !v)}>floating={String(floating)}</button>
      </div>
      <GameplayScopeContainer colorMode="dark" inputMode={mode}>
        <ScrollView inputMode={mode} floating={floating} style={{ height: '14rem', background: '#313233', border: '0.2rem solid #1e1e1f' }}>
          {Array.from({ length: 12 }, (_, i) => (
            <div key={i} style={{ padding: '0.6rem 1.2rem', borderBottom: '1px solid #48494a', color: '#fff', fontSize: '1.4rem' }}>
              Scrollable Row #{i + 1} ({mode})
            </div>
          ))}
        </ScrollView>
      </GameplayScopeContainer>
    </div>
  );
}

function BaseTextFieldDemo(): React.ReactElement {
  const [text, setText] = useState('Diamond Sword');
  const [numVal, setNumVal] = useState('42');
  return (
    <GameplayScopeContainer colorMode="modalForm">
      <div style={{ display: 'flex', flexDirection: 'column', gap: '0.8rem', maxWidth: '30rem' }}>
        <TextField label="Anvil Name" description="Single-line clearable" value={text} clearable onChange={setText} />
        <BaseTextField value={numVal} isNumber placeholder="Number only (shakes on text)" onChange={setNumVal} />
      </div>
    </GameplayScopeContainer>
  );
}

function BaseSwitchDemo(): React.ReactElement {
  const [on, setOn] = useState(true);
  const [onText, setOnText] = useState(false);
  return (
    <GameplayScopeContainer colorMode="modalForm">
      <div style={{ display: 'flex', flexDirection: 'column', gap: '0.8rem', maxWidth: '32rem' }}>
        <FormSwitch title="Keep Inventory" description="Retain items upon death" value={on} onChange={setOn} />
        <BaseSwitch value={onText} showOnOffText onChange={setOnText} />
        <BaseSwitch value={false} disabled />
      </div>
    </GameplayScopeContainer>
  );
}

function BaseSliderDemo(): React.ReactElement {
  const [val, setVal] = useState(60);
  const [stepped, setStepped] = useState(4);
  return (
    <GameplayScopeContainer colorMode="modalForm">
      <div style={{ display: 'flex', flexDirection: 'column', gap: '0.8rem', maxWidth: '32rem' }}>
        <FormSlider title="Master Volume" value={val} range={[0, 100]} step={5} unit="%" onChange={setVal} />
        <BaseSlider value={stepped} range={[0, 10]} step={2} showSteps onChange={setStepped} />
      </div>
    </GameplayScopeContainer>
  );
}

function DropdownDemo(): React.ReactElement {
  const [val, setVal] = useState<string>('normal');
  return (
    <GameplayScopeContainer colorMode="modalForm">
      <div style={{ maxWidth: '30rem', minHeight: '14rem' }}>
        <Dropdown
          label="Difficulty"
          description="Select world difficulty"
          value={val}
          onChange={setVal}
          options={[
            { value: 'peaceful', label: 'Peaceful', description: 'No hostile mobs' },
            { value: 'easy', label: 'Easy', description: 'Reduced mob damage' },
            { value: 'normal', label: 'Normal', description: 'Standard Bedrock balance' },
            { value: 'hard', label: 'Hard', description: 'Max mob damage' },
          ]}
        />
      </div>
    </GameplayScopeContainer>
  );
}

function CheckboxDemo(): React.ReactElement {
  const [a, setA] = useState(true);
  const [b, setB] = useState(false);
  return (
    <GameplayScopeContainer colorMode="modalForm">
      <Checkbox checked={a} label="Show Coordinates" description="Display X/Y/Z on HUD" onChange={setA} />
      <Checkbox checked={b} label="Allow Cheats" description="Enable slash commands" onChange={setB} />
      <Checkbox checked disabled label="Locked Option (Disabled)" />
    </GameplayScopeContainer>
  );
}

function TradeDemo(): React.ReactElement {
  const [selected, setSelected] = useState(0);
  return (
    <GameplayScopeContainer>
      <div style={{ display: 'flex', flexDirection: 'column', gap: '0.6rem' }}>
        <TradeTier tradeTier={{ tierName: 'Level 1 - Novice', isTierVisible: true, isTierUnlocked: true }}>
          <TradeOffer
            interactionTradeTier={0}
            interactionTradeOffer={0}
            onSelectTrade={(_t, o) => setSelected(o)}
            tradeOffer={{
              buyAItemId: 'emerald',
              buyAItemName: 'Emerald',
              buyAItemAmount: 1,
              sellItemId: 'bread',
              sellItemName: 'Bread',
              sellItemAmount: 6,
              isSelectedTrade: selected === 0,
              playerHasItemsForTrade: true,
            }}
          />
          <TradeOffer
            interactionTradeTier={0}
            interactionTradeOffer={1}
            onSelectTrade={(_t, o) => setSelected(o)}
            tradeOffer={{
              buyAItemId: 'emerald',
              buyAItemName: 'Emerald',
              buyAItemAmount: 12,
              hasSecondaryBuyItem: true,
              buyBItemId: 'book',
              buyBItemName: 'Book',
              buyBItemAmount: 1,
              sellItemId: 'enchanted_book',
              sellItemName: 'Mending',
              sellItemAmount: 1,
              isSelectedTrade: selected === 1,
              playerHasItemsForTrade: false,
            }}
          />
        </TradeTier>
        <TradeTier tradeTier={{ tierName: 'Level 2 - Apprentice (Locked)', isTierVisible: true, isTierUnlocked: false }}>
          <TradeOffer
            isTierLocked
            tradeOffer={{
              buyAItemId: 'emerald',
              buyAItemName: 'Emerald',
              buyAItemAmount: 5,
              sellItemId: 'golden_carrot',
              sellItemName: 'Golden Carrot',
              sellItemAmount: 3,
              isOutOfUses: true,
            }}
          />
        </TradeTier>
      </div>
    </GameplayScopeContainer>
  );
}

function DeathScreenDemo(): React.ReactElement {
  const [stage, setStage] = useState<DeathScreenStage>(DeathScreenStage.ContentButton);
  const [hardcore, setHardcore] = useState(false);

  return (
    <div>
      <div style={DEMO_BAR_STYLE}>
        <button type="button" style={DEMO_CHIP_STYLE(stage === DeathScreenStage.ContentButton)} onClick={() => setStage(DeathScreenStage.ContentButton)}>ContentButton</button>
        <button type="button" style={DEMO_CHIP_STYLE(stage === DeathScreenStage.ContentPrompt)} onClick={() => setStage(DeathScreenStage.ContentPrompt)}>ContentPrompt</button>
        <button type="button" style={DEMO_CHIP_STYLE(stage === DeathScreenStage.Respawning)} onClick={() => setStage(DeathScreenStage.Respawning)}>Respawning</button>
        <button type="button" style={DEMO_CHIP_STYLE(hardcore)} onClick={() => setHardcore((v) => !v)}>Hardcore={String(hardcore)}</button>
      </div>
      <div style={{ height: '30rem', border: '1px solid #1e1e1f', overflow: 'hidden' }}>
        <DeathScreen
          stage={stage}
          isHardcoreMode={hardcore}
          deathInfo="Steve was blown up by Creeper"
          onClickRespawn={() => setStage(DeathScreenStage.Respawning)}
          onClickGameMenu={() => setStage(DeathScreenStage.ExitingWorld)}
        />
      </div>
    </div>
  );
}

function BedtimeScreenDemo(): React.ReactElement {
  const [shown, setShown] = useState(true);
  const [multi, setMulti] = useState(true);
  const [lightning, setLightning] = useState(false);

  return (
    <div>
      <div style={DEMO_BAR_STYLE}>
        <button type="button" style={DEMO_CHIP_STYLE(shown)} onClick={() => setShown((v) => !v)}>showScreen={String(shown)}</button>
        <button type="button" style={DEMO_CHIP_STYLE(multi)} onClick={() => setMulti((v) => !v)}>Multiplayer={String(multi)}</button>
        <button type="button" style={DEMO_CHIP_STYLE(lightning)} onClick={() => setLightning((v) => !v)}>Thunderstorm={String(lightning)}</button>
      </div>
      <div style={{ height: '30rem', border: '1px solid #1e1e1f', overflow: 'hidden' }}>
        <BedtimeScreen
          showScreen={shown}
          sleepingPlayerCount={2}
          requiredSleepingPlayerCount={3}
          remotePlayersCount={multi ? 2 : 0}
          isLightning={lightning}
          chatAvailability={BedtimeChatAvailability.Normal}
          onClickWakeUp={() => setShown(false)}
        />
      </div>
    </div>
  );
}

function DrawerDemo(): React.ReactElement {
  const [open, setOpen] = useState(true);
  const [anchor, setAnchor] = useState<DrawerAnchor>(DrawerAnchor.Right);

  return (
    <div>
      <div style={DEMO_BAR_STYLE}>
        <button type="button" style={DEMO_CHIP_STYLE(open)} onClick={() => setOpen((v) => !v)}>
          {open ? 'Close Drawer' : 'Open Drawer'}
        </button>
        {[DrawerAnchor.Top, DrawerAnchor.Right, DrawerAnchor.Bottom, DrawerAnchor.Left].map((a) => (
          <button key={a} type="button" style={DEMO_CHIP_STYLE(anchor === a)} onClick={() => setAnchor(a)}>
            {a}
          </button>
        ))}
      </div>
      <div style={{ position: 'relative', height: '22rem', background: '#242425', border: '1px solid #58585a', overflow: 'hidden' }}>
        <div style={{ padding: '1.2rem', color: '#b1b2b5', fontSize: '1.3rem' }}>Gameplay canvas underneath drawer</div>
        <DebugDrawer isOpen={open} anchor={anchor} onClose={() => setOpen(false)} title={`DebugDrawer (${anchor})`}>
          <OreTypography type="captionShort" variant="dimmer">
            Anchor: {anchor} · 275ms slide · ui.drawer_open/close
          </OreTypography>
        </DebugDrawer>
      </div>
    </div>
  );
}

function ResourcePackOverrideDemoInner(): React.ReactElement {
  const { compileFor } = useResourcePackOverrides();
  const compiled = compileFor('common_buttons.light_text_button', 'default');

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '0.6rem', color: '#fff', fontSize: '1.2rem' }}>
      <div style={{ padding: '0.8rem', background: '#242425', border: '1px solid #58585a', fontFamily: 'monospace' }}>
        <div>borderImageSource: {compiled?.borderImageSource}</div>
        <div>borderImageSlice: {compiled?.borderImageSlice}</div>
        <div>borderImageWidth: {compiled?.borderImageWidth}</div>
        <div>cohColorMatrix: {compiled?.cohColorMatrix}</div>
        <div>color: {compiled?.color}</div>
      </div>
    </div>
  );
}

function ResourcePackOverrideDemo(): React.ReactElement {
  return (
    <ResourcePackOverrideProvider
      overrides={{
        'common_buttons.light_text_button': [
          {
            state: 'default',
            texture: { path: 'textures/ui/button_borderless_light', sliceSize: [2, 2, 2, 2], uvScale: [1, 1] },
            textColor: [1, 0.96, 0.85],
            borderTint: [0.32, 0.65, 0.21],
          },
        ],
      }}
    >
      <ResourcePackOverrideDemoInner />
    </ResourcePackOverrideProvider>
  );
}

function DDUICustomFormDemo(): React.ReactElement {
  const [data, setData] = useState<Record<string, unknown>>(createSampleCustomFormData);
  const [lastAction, setLastAction] = useState<string>('none');
  const [mode, setMode] = useState<GameplayInputMode>('mouse');

  return (
    <div>
      <div style={DEMO_BAR_STYLE}>
        <button type="button" style={DEMO_CHIP_STYLE(mode === 'touch')} onClick={() => setMode(mode === 'touch' ? 'mouse' : 'touch')}>
          Input: {mode}
        </button>
        <span style={{ color: '#a0e081', fontSize: '1.2rem' }}>Last action: {lastAction}</span>
      </div>
      <DDUIRenderer
        document={DDUI_TEMPLATE_CUSTOM_FORM}
        data={data}
        inputMode={mode}
        onDataChange={setData}
        onAction={(path, kind) => setLastAction(`${kind}: ${path}`)}
      />
    </div>
  );
}

function DDUIMessageBoxDemo(): React.ReactElement {
  const [horizontal, setHorizontal] = useState(true);
  const [lastAction, setLastAction] = useState('none');
  const [data, setData] = useState<Record<string, unknown>>(() => createSampleMessageBoxData(true));

  const toggleLayout = (): void => {
    const next = !horizontal;
    setHorizontal(next);
    setData(createSampleMessageBoxData(next));
  };

  return (
    <div>
      <div style={DEMO_BAR_STYLE}>
        <button type="button" style={DEMO_CHIP_STYLE(horizontal)} onClick={toggleLayout}>
          Buttons: {horizontal ? 'Horizontal Stack' : 'Vertical Stack'}
        </button>
        <span style={{ color: '#a0e081', fontSize: '1.2rem' }}>Last: {lastAction}</span>
      </div>
      <DDUIRenderer
        document={DDUI_TEMPLATE_MESSAGE_BOX}
        data={data}
        onDataChange={setData}
        onAction={(path, kind) => setLastAction(`${kind}: ${path}`)}
      />
    </div>
  );
}

function DDUINextGenDotDemo(): React.ReactElement {
  return <DDUIRenderer document={DDUI_TEMPLATE_MC_CUSTOM_FORM} />;
}

/* ==================== All 70 T1 Gallery Items (36 gameplay_react + 34 ddui) ==================== */

export const GAMEPLAY_DDUI_GALLERY_ITEMS: readonly T1GallerySpec[] = [
  /* ---------- 36 gameplay_react elements ---------- */
  {
    id: 'gameplay_react.panel',
    name: 'GameplayPanel',
    layer: 'gameplay_react',
    category: 'panels_and_containers',
    variants: ['default', 'stacked', '57 gameplay-theme colorModes'],
    states: ['default', 'stacked'],
    description: '9-slice Gameplay container panel supporting all 57 gameplay-theme scopes (.chest, .furnace, .anvil*, .copperChest*, 17 .shulkerBox*, .modalForm, .dark).',
    render: () => <PanelScopeDemo />,
  },
  {
    id: 'gameplay_react.panel_close_button',
    name: 'PanelCloseButton',
    layer: 'gameplay_react',
    category: 'panels_and_containers',
    variants: ['default'],
    states: ['default', 'hovered', 'KeyE shortcut', 'Gamepad B'],
    description: 'Top-right Gameplay close button ("x") with hover tint, KeyE/Gamepad B handling, and random.click sound.',
    render: () => <PanelCloseButtonDemo />,
  },
  {
    id: 'gameplay_react.panel_decoration',
    name: 'PanelDecoration',
    layer: 'gameplay_react',
    category: 'panels_and_containers',
    variants: ['decoration', 'visualEffects'],
    states: ['default'],
    description: 'Top latch/trim decoration and visual effects overlays driven by --panelDecoration* & --panelVisualEffects* tokens.',
    render: () => <PanelDecorationDemo />,
  },
  {
    id: 'gameplay_react.panel_text_and_spacing',
    name: 'PanelText & PanelSpacing (GameplayTypography)',
    layer: 'gameplay_react',
    category: 'typography_and_spacing',
    variants: ['body', 'header', 'multiline', 'single-line'],
    states: ['default', 'hoverable'],
    description: 'Minecraft Ten v2 header & Minecraft Seven Pixel Perfect body typography with § color code parsing and PanelSpacing.',
    render: () => (
      <GameplayPanel colorMode="modalForm">
        <PanelText type="header" text="§eEnchanted §bAnvil" />
        <PanelSpacing />
        <PanelText multiline text={'§fLine 1 with §a§lbold green\n§7Line 2 paragraph spacing'} hoverable />
      </GameplayPanel>
    ),
  },
  {
    id: 'gameplay_react.internal_panel',
    name: 'InternalPanel',
    layer: 'gameplay_react',
    category: 'panels_and_containers',
    variants: ['default', 'compact', 'isTransparent', 'border', 'indented'],
    states: ['default', 'focused', 'disabled'],
    description: 'Internal form/settings row container with IndentProvider, focus ring, compact & transparent modes.',
    render: () => (
      <GameplayScopeContainer colorMode="modalForm">
        <div style={{ display: 'flex', flexDirection: 'column', gap: '0.6rem' }}>
          <InternalPanel border focusable>
            <OreTypography type="body">Focusable InternalPanel (border)</OreTypography>
          </InternalPanel>
          <InternalPanel.IndentProvider indented>
            <InternalPanel border>
              <OreTypography type="captionShort">Indented via IndentProvider</OreTypography>
            </InternalPanel>
          </InternalPanel.IndentProvider>
        </div>
      </GameplayScopeContainer>
    ),
  },
  {
    id: 'gameplay_react.container_layout',
    name: 'ContainerLayout',
    layer: 'gameplay_react',
    category: 'panels_and_containers',
    variants: ['vertical', 'horizontal', 'largerTouchAreas'],
    states: ['default', 'detachedHotbar'],
    description: 'Scrim backdrop container layout supporting vertical/horizontal split and automatic Mobile .largerTouchAreas.',
    render: () => <ContainerLayoutDemo />,
  },
  {
    id: 'gameplay_react.container_inventory',
    name: 'ContainerInventory & DetachedHotbar',
    layer: 'gameplay_react',
    category: 'panels_and_containers',
    variants: ['integrated hotbar', 'detachedHotbar'],
    states: ['default', 'stacked'],
    description: 'Standard 9x3 inventory grid + 9-slot hotbar with narrow/mobile DetachedHotbar mode.',
    render: () => <ContainerInventoryDemo />,
  },
  {
    id: 'gameplay_react.container_fixed_grid',
    name: 'ContainerFixedGridLayout',
    layer: 'gameplay_react',
    category: 'panels_and_containers',
    variants: ['columns x rows fixed grid'],
    states: ['default'],
    description: 'Coordinate-based fixed container grid positioning slots, progress bars, and labels in --containerItemFullWidth/Height units.',
    render: () => (
      <GameplayPanel colorMode="workbench">
        <PanelText type="header" text="Crafting (3x3 -> Output)" />
        <PanelSpacing />
        <ContainerFixedGridLayout columns={6} rows={3}>
          {[0, 1, 2].map((r) =>
            [0, 1, 2].map((c) => (
              <ItemSlot key={`${r}-${c}`} x={c} y={r} item={r === 1 && c === 1 ? SAMPLE_ITEMS[6] : undefined} />
            )),
          )}
          <ContainerProgressBar x={3} y={1} value={0.65} />
          <ItemSlot variant="output" x={4.5} y={1} item={SAMPLE_ITEMS[0]} />
        </ContainerFixedGridLayout>
      </GameplayPanel>
    ),
  },
  {
    id: 'gameplay_react.item_slot',
    name: 'ItemSlot (Input / Output / Hotbar / TouchSelection)',
    layer: 'gameplay_react',
    category: 'slots_and_items',
    variants: ['input', 'output', 'hotbar', 'fixed-grid'],
    states: ['default', 'hovered', 'focused', 'disabled', 'selected', 'ghostItem', 'touchSelected'],
    description: 'Pixel-faithful 9-slice inventory slot supporting input/output/hotbar variants and PC (3.8rem) vs Mobile Touch (4.4rem) sizing.',
    render: () => <ItemSlotDemo />,
  },
  {
    id: 'gameplay_react.geo_item_icon',
    name: 'GeoItemIcon',
    layer: 'gameplay_react',
    category: 'slots_and_items',
    variants: ['slot', 'floating', 'bag JSON override'],
    states: ['visible', 'hidden', 'hideShadow'],
    description: '3D item icon consuming geo-item://{itemID}?width&height&bag with crisp drop shadow & offline fallback.',
    render: () => (
      <GameplayScopeContainer>
        <div style={{ display: 'flex', gap: '1rem', alignItems: 'center' }}>
          <GeoItemIcon itemID="diamond_sword" inline />
          <GeoItemIcon itemID="golden_apple" inline floating />
          <GeoItemIcon itemID="emerald" inline hideShadow />
        </div>
      </GameplayScopeContainer>
    ),
  },
  {
    id: 'gameplay_react.item_stack_display',
    name: 'ItemStackDisplay (Amount Badge, Durability/Fullness Bar, Open Bundle Overlay)',
    layer: 'gameplay_react',
    category: 'slots_and_items',
    variants: ['Damage 15-step HSL', 'Fullness 15-step', 'OpenBundleSlotOverlay (17 colors)'],
    states: ['amount < 2 hidden', 'amount > 100 -> 99+', 'statusValue > 0'],
    description: 'Stack count badge, exact 15-step durability (HSL 106->14) & bundle fullness bars, and OpenBundle back/front overlay.',
    render: () => (
      <GameplayScopeContainer>
        <div style={{ display: 'flex', gap: '0.8rem' }}>
          <ItemSlot item={SAMPLE_ITEMS[0]} />
          <ItemSlot item={SAMPLE_ITEMS[1]} />
          <ItemSlot item={SAMPLE_ITEMS[4]} />
          <ItemSlot item={SAMPLE_ITEMS[5]} />
        </div>
      </GameplayScopeContainer>
    ),
  },
  {
    id: 'gameplay_react.floating_cursor_item',
    name: 'FloatingCursorItem & ItemTransferAnimator',
    layer: 'gameplay_react',
    category: 'slots_and_items',
    variants: ['mouse cursor tracking', '150ms slot-to-slot transfer'],
    states: ['hidden', 'visible', 'mouseActive'],
    description: 'Floating dragged item stack (z-index 1000) plus 150ms cubic-bezier(.29,.71,.48,1) slot transfer ghost.',
    render: () => <FloatingCursorDemo />,
  },
  {
    id: 'gameplay_react.gameplay_tooltip',
    name: 'GameplayTooltip',
    layer: 'gameplay_react',
    category: 'tooltips_and_bundles',
    variants: ['multiline § formatting'],
    states: ['visible (mouse/gamepad)', 'suppressed on touch'],
    description: '9-slice dark tooltip panel (--tooltipBorderImage*) with Minecraft § formatting codes and touch suppression.',
    render: () => (
      <GameplayTooltip
        forceShow
        text={'§bDiamond Sword\n§7Sharpness V\n§7Unbreaking III\n§9+8 Attack Damage'}
      />
    ),
  },
  {
    id: 'gameplay_react.bundle_tooltip',
    name: 'BundleTooltip / BundlePanel / BundleItem',
    layer: 'gameplay_react',
    category: 'tooltips_and_bundles',
    variants: ['default + 16 dye colors', '4x4 row-reverse grid'],
    states: ['empty', 'partial', 'full'],
    description: 'Dyed bundle preview panel with top knot decoration, 4-column item grid, and fullness ProgressBarSlider across all 17 colors.',
    render: () => <BundleTooltipDemo />,
  },
  {
    id: 'gameplay_react.split_amount_selector',
    name: 'SplitAmountSelector',
    layer: 'gameplay_react',
    category: 'tooltips_and_bundles',
    variants: ['touch long-press horizontal drag split bar'],
    states: ['inactive', 'active'],
    description: 'Touch-mode stack splitting slider (10.8rem x 2.6rem, z-index 1003) anchored above a slot.',
    render: () => <SplitAmountDemo />,
  },
  {
    id: 'gameplay_react.progress_bar_slider',
    name: 'ProgressBarSlider (Bundle Fullness / Split Bar)',
    layer: 'gameplay_react',
    category: 'progress_and_indicators',
    variants: ['positive', 'negative'],
    states: ['default', 'isActive', 'empty'],
    description: '9-slice progress bar slider shared by BundleTooltip fullness and SplitAmountSelector.',
    render: () => <ProgressBarSliderDemo />,
  },
  {
    id: 'gameplay_react.container_progress_bar_and_text',
    name: 'ContainerProgressBar & ContainerText',
    layer: 'gameplay_react',
    category: 'progress_and_indicators',
    variants: ['fixed-grid progress bar', 'fixed-grid text'],
    states: ['visible', 'hidden'],
    description: 'White 0.4rem container progress indicator and #48494a grid-positioned container text.',
    render: () => (
      <GameplayPanel colorMode="furnace">
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.8rem' }}>
          <ContainerProgressBar value={0.72} />
          <ContainerText text="72%" />
        </div>
      </GameplayPanel>
    ),
  },
  {
    id: 'gameplay_react.ore_progress_bar',
    name: 'OreProgressBar',
    layer: 'gameplay_react',
    category: 'progress_and_indicators',
    variants: ['standard', 'tall', 'fillComplement', 'fillColorThresholds'],
    states: ['0%..100%'],
    description: 'Flat Ore UI progress bar with threshold colors and optional amber complement segment.',
    render: () => (
      <div style={{ display: 'flex', flexDirection: 'column', gap: '0.8rem', width: '24rem' }}>
        <OreProgressBar percentage={0.65} />
        <OreProgressBar percentage={0.45} tall fillComplement />
        <OreProgressBar percentage={0.85} tall fillColorThresholds={{ 0: '#ca3636', 0.5: '#ffb366', 0.8: '#6cc349' }} />
      </div>
    ),
  },
  {
    id: 'gameplay_react.gamepad_focus_indicator',
    name: 'GamepadFocusIndicator (FloatingFocusIndicator)',
    layer: 'gameplay_react',
    category: 'progress_and_indicators',
    variants: ['default', 'inverted'],
    states: ['visible', 'hidden'],
    description: 'Animated 80ms ease-in-out 9-slice bracket focus frame for Gamepad/Keyboard navigation.',
    render: () => <GamepadFocusIndicatorDemo />,
  },
  {
    id: 'gameplay_react.container_scroll_bar',
    name: 'ContainerScrollableGrid & ContainerScrollBar (Track / Thumb / Border)',
    layer: 'gameplay_react',
    category: 'scrolling',
    variants: ['9-slice inset border + track + thumb'],
    states: ['scrollable', 'non-scrollable'],
    description: 'Scrollable container slot viewport with 9-slice --scrollviewBorder*, --scrollviewTrack*, and draggable --scrollviewThumb*.',
    render: () => (
      <GameplayPanel colorMode="recipeBook">
        <ContainerScrollableGrid gridSize={{ visibleWidth: '19.4rem', visibleHeight: '11.4rem' }}>
          {Array.from({ length: 30 }, (_, i) => (
            <ItemSlot key={i} item={SAMPLE_ITEMS[i % SAMPLE_ITEMS.length]} />
          ))}
        </ContainerScrollableGrid>
      </GameplayPanel>
    ),
  },
  {
    id: 'gameplay_react.scroll_view',
    name: 'ScrollView & MouseScrollbar',
    layer: 'gameplay_react',
    category: 'scrolling',
    variants: ['vertical', 'horizontal', 'floating', 'touch fade'],
    states: ['idle', 'scrolling', 'dragging'],
    description: 'Adaptive ScrollView switching between PC MouseScrollbar and Mobile Touch auto-fading scrollbar.',
    render: () => <ScrollViewDemo />,
  },
  {
    id: 'gameplay_react.base_text_field',
    name: 'BaseTextField & TextField',
    layer: 'gameplay_react',
    category: 'inputs_and_forms',
    variants: ['single-line', 'multiline', 'isNumber', 'clearable'],
    states: ['default', 'hovered', 'focused', 'disabled', 'horizontal shake'],
    description: '9-slice Gameplay text field with clearable cross button, numeric validation shake (200ms), and TextField label wrapper.',
    render: () => <BaseTextFieldDemo />,
  },
  {
    id: 'gameplay_react.base_switch',
    name: 'BaseSwitch & FormSwitch',
    layer: 'gameplay_react',
    category: 'inputs_and_forms',
    variants: ['default (6rem x 2.8rem)', 'showOnOffText'],
    states: ['off', 'on', 'animating (250ms step-start)', 'disabled'],
    description: 'Beveled 3D Bedrock toggle switch with elastic squish keyframes and FormSwitch row wrapper.',
    render: () => <BaseSwitchDemo />,
  },
  {
    id: 'gameplay_react.base_slider',
    name: 'BaseSlider & FormSlider',
    layer: 'gameplay_react',
    category: 'inputs_and_forms',
    variants: ['continuous', 'stepped (showSteps)', 'FormSlider with unit'],
    states: ['default', 'dragging', 'disabled'],
    description: 'Recessed track slider with clip-path spring fill (0.3s cubic-bezier), step ticks, and live formatted value header.',
    render: () => <BaseSliderDemo />,
  },
  {
    id: 'gameplay_react.dropdown',
    name: 'Dropdown, DropdownMenu & DropdownItem',
    layer: 'gameplay_react',
    category: 'inputs_and_forms',
    variants: ['beveled trigger + dropdown menu (max-height 30rem)'],
    states: ['collapsed', 'expanded', 'selected', 'disabled'],
    description: 'Beveled dropdown trigger with chevron mask icon, scrollable option list, and checkmark selection.',
    render: () => <DropdownDemo />,
  },
  {
    id: 'gameplay_react.checkbox',
    name: 'Checkbox',
    layer: 'gameplay_react',
    category: 'inputs_and_forms',
    variants: ['checkbox with label and captionShort description'],
    states: ['unchecked', 'checked', 'disabled'],
    description: '2.4rem bordered square checkbox with official white/grey checkmark PNGs and description text.',
    render: () => <CheckboxDemo />,
  },
  {
    id: 'gameplay_react.button',
    name: 'OreButton (3D Beveled Button)',
    layer: 'gameplay_react',
    category: 'inputs_and_forms',
    variants: ['primary', 'secondary', 'hero', 'destructive'],
    states: ['default', 'hovered', 'pressed', 'disabled'],
    description: '3D beveled Ore UI button with specular rim, 0.4rem bottom depth lip depression on press, and sound effects.',
    render: () => (
      <div style={{ display: 'flex', flexDirection: 'column', gap: '0.8rem', maxWidth: '24rem' }}>
        <OreButton variant="hero">Hero Action</OreButton>
        <OreButton variant="primary">Primary Confirm</OreButton>
        <OreButton variant="secondary">Secondary</OreButton>
        <OreButton variant="destructive">Destructive</OreButton>
        <OreButton variant="secondary" disabled>Disabled</OreButton>
      </div>
    ),
  },
  {
    id: 'gameplay_react.flex_padding_container',
    name: 'FlexPaddingContainer',
    layer: 'gameplay_react',
    category: 'layout',
    variants: ['row/column with --flexPaddingLeft/Right'],
    states: ['default'],
    description: 'Token-padded flex wrapper applying --flexPaddingLeft & --flexPaddingRight (2.4rem in .modalForm).',
    render: () => (
      <GameplayScopeContainer colorMode="modalForm">
        <FlexPaddingContainer style={{ gap: '0.8rem', background: '#313233', paddingTop: '0.8rem', paddingBottom: '0.8rem' }}>
          <OreButton variant="secondary">Left</OreButton>
          <OreButton variant="primary">Right</OreButton>
        </FlexPaddingContainer>
      </GameplayScopeContainer>
    ),
  },
  {
    id: 'gameplay_react.input_legend',
    name: 'InputLegend & ButtonGlyphs',
    layer: 'gameplay_react',
    category: 'navigation_and_hints',
    variants: ['Gamepad (Xbox/PS/Switch)', 'Keyboard', 'Mouse'],
    states: ['visible', 'hidden', 'clickable'],
    description: 'Adaptive bottom control hint bar rendering official Xbox/PS/Switch/Keyboard/Mouse PNG glyphs.',
    render: () => (
      <GameplayScopeContainer>
        <div style={{ display: 'flex', flexDirection: 'column', gap: '0.6rem', background: '#1e1e1f', padding: '0.6rem' }}>
          <InputLegend
            inputMode="gamepad"
            isClickable
            hints={[
              { id: 'a', label: 'Take', gamepadButton: 'XboxButtonA' },
              { id: 'x', label: 'Split Half', gamepadButton: 'XboxButtonX' },
              { id: 'b', label: 'Close', gamepadButton: 'XboxButtonB' },
            ]}
          />
          <InputLegend
            inputMode="mouse"
            hints={[
              { id: 'lmb', label: 'Pick Up', mouseButton: 'MOUSE_BUTTON_LEFT' },
              { id: 'rmb', label: 'Place One', mouseButton: 'MOUSE_BUTTON_RIGHT' },
              { id: 'e', label: 'Close', keyboardKey: 'KEY_E' },
            ]}
          />
        </div>
      </GameplayScopeContainer>
    ),
  },
  {
    id: 'gameplay_react.modal_dialog',
    name: 'ModalDialog & Spinner',
    layer: 'gameplay_react',
    category: 'overlays_and_modals',
    variants: ['ErrorModal', 'ModalDialog + Spinner'],
    states: ['open', 'closed'],
    description: 'Gameplay modal dialog (max-width 47.6rem) with Header/Content/Buttons slots and official loading Spinner GIF.',
    render: () => (
      <div style={{ display: 'flex', flexDirection: 'column', gap: '0.8rem' }}>
        <ErrorModal
          title="Connection Interrupted"
          errorMessage="Unable to reach the realm server. Please try again."
          action={{ label: 'Retry', onClick: () => undefined }}
          onDismiss={() => undefined}
        />
        <ModalDialog open inline>
          <ModalDialog.Header>Syncing Pack</ModalDialog.Header>
          <Spinner label="Loading" />
        </ModalDialog>
      </div>
    ),
  },
  {
    id: 'gameplay_react.ore_typography_and_spacing',
    name: 'OreTypography & Spacing',
    layer: 'gameplay_react',
    category: 'typography_and_spacing',
    variants: ['header1..header5B', 'subtitle1..2', 'body', 'captionTiny/Short/Long', 'Spacing 1..8'],
    states: ['regular', 'dimmer', 'dimmest', 'shadow', 'ellipsis'],
    description: 'Complete Ore UI typography ramp (Minecraft Ten/Seven/Five v2) + Spacing sizes 1..8 (0.4rem..6.4rem).',
    render: () => (
      <div style={{ display: 'flex', flexDirection: 'column', gap: '0.4rem', background: '#242425', padding: '1.2rem' }}>
        <OreTypography type="header3" shadow>Header 3 (3.2rem)</OreTypography>
        <OreTypography type="subtitle1">SUBTITLE 1 (Five v2)</OreTypography>
        <OreTypography type="body">Body text with §6Gold §band §aGreen §rformatting.</OreTypography>
        <Spacing size={2} />
        <OreTypography type="captionShort" variant="dimmer">Caption Short (dimmer)</OreTypography>
        <OreTypography type="captionTiny" variant="dimmest">Caption Tiny (dimmest)</OreTypography>
      </div>
    ),
  },
  {
    id: 'gameplay_react.trade_tier_and_offer',
    name: 'TradeTier & TradeOffer',
    layer: 'gameplay_react',
    category: 'gameplay_screens_and_widgets',
    variants: ['1-ingredient & 2-ingredient villager trade rows'],
    states: ['unlocked/locked', 'affordable/unaffordable', 'outOfUses', 'selected'],
    description: 'Villager trade tier grouping and interactive trade offer rows with affordability red highlight and locked grey state.',
    render: () => <TradeDemo />,
  },
  {
    id: 'gameplay_react.death_screen',
    name: 'DeathScreen',
    layer: 'gameplay_react',
    category: 'gameplay_screens_and_widgets',
    variants: ['Survival', 'Hardcore', 'Immediate Respawn'],
    states: ['12 DeathScreenStage states'],
    description: 'Crimson radial-gradient death overlay with 800ms fade, 5000ms vignette zoom, Survival/Hardcore buttons, and Respawning spinner.',
    render: () => <DeathScreenDemo />,
  },
  {
    id: 'gameplay_react.bedtime_screen',
    name: 'BedtimeScreen',
    layer: 'gameplay_react',
    category: 'gameplay_screens_and_widgets',
    variants: ['singleplayer', 'multiplayer', 'thunderstorm'],
    states: ['hidden', 'shown (2400ms curtain + staggered fades)'],
    description: 'Top/bottom eyelid curtain sleep overlay with multiplayer sleeping counter and Leave Bed / Open Chat actions.',
    render: () => <BedtimeScreenDemo />,
  },
  {
    id: 'gameplay_react.drawer_and_debug_drawer',
    name: 'Drawer & DebugDrawer',
    layer: 'gameplay_react',
    category: 'overlays_and_modals',
    variants: ['Top', 'Right', 'Bottom', 'Left', 'DebugDrawer'],
    states: ['closed', 'open (275ms ease-in-out)'],
    description: '4-anchor slide-out drawer with backdrop opacity transition and ui.drawer_open/close sound effects.',
    render: () => <DrawerDemo />,
  },
  {
    id: 'gameplay_react.resource_pack_override_provider',
    name: 'ResourcePackOverrideProvider',
    layer: 'gameplay_react',
    category: 'theming_and_overrides',
    variants: ['legacy JSON UI pack:// 9-slice & RGB coh-color-matrix compiler'],
    states: ['default', 'hover', 'pressed', 'locked'],
    description: 'Translates legacy JSON UI 9-slice textures and RGB tint arrays into Ore UI border-image & coh-color-matrix() rules.',
    render: () => <ResourcePackOverrideDemo />,
  },

  /* ---------- 34 ddui elements ---------- */
  {
    id: 'ddui.minecraft_context',
    name: 'minecraft:context (alias Context)',
    layer: 'ddui',
    category: 'control_flow',
    variants: ['$path', '$relativePath'],
    states: ['scoped'],
    description: 'Scopes a DDUI subtree to a data path (supporting {instanceId} interpolation).',
    render: () => <DDUICustomFormDemo />,
  },
  {
    id: 'ddui.minecraft_context_list',
    name: 'minecraft:context_list (alias Context.List)',
    layer: 'ddui',
    category: 'control_flow',
    variants: ['array repetition bound to $.length'],
    states: ['empty', 'populated'],
    description: 'Repeats DDUI children for every item in a bound data array.',
    render: () => (
      <GameplayScopeContainer colorMode="modalForm">
        <DDUIContext data={{ items: [{ label: 'Item Alpha' }, { label: 'Item Beta' }, { label: 'Item Gamma' }] }}>
          <DDUIFormPanel>
            <DDUIFormText type="header" text="minecraft:context_list" />
            <DDUIFormSpacing />
            <DDUIContextList
              data={{ $relativePath: '$.items' }}
              renderItem={(i) => <DDUIFormText text={`Row #${i + 1}`} />}
            />
          </DDUIFormPanel>
        </DDUIContext>
      </GameplayScopeContainer>
    ),
  },
  {
    id: 'ddui.minecraft_visibility',
    name: 'minecraft:visibility',
    layer: 'ddui',
    category: 'control_flow',
    variants: ['visible=true (default)', 'visible=false (unmounted)'],
    states: ['visible', 'hidden'],
    description: 'Conditionally mounts DDUI subtree when visible !== false.',
    render: () => (
      <DDUIFormPanel>
        <DDUIFormText type="header" text="minecraft:visibility" />
        <DDUIVisibility visible={true}>
          <DDUIFormText text="§aVisible branch is mounted." />
        </DDUIVisibility>
        <DDUIVisibility visible={false}>
          <DDUIFormText text="Hidden branch is unmounted." />
        </DDUIVisibility>
      </DDUIFormPanel>
    ),
  },
  {
    id: 'ddui.minecraft_form_panel',
    name: 'minecraft:form_panel',
    layer: 'ddui',
    category: 'form_layout',
    variants: ['modalForm (41 C++ defaults)', 'dark', 'custom style_id'],
    states: ['default', 'stacked'],
    description: 'DDUI form dialog panel (36rem width, max-height 80%) applying all 41 C++ default DDUI tokens.',
    render: () => <DDUIMessageBoxDemo />,
  },
  {
    id: 'ddui.minecraft_form_text',
    name: 'minecraft:form_text',
    layer: 'ddui',
    category: 'form_display',
    variants: ['body', 'header', 'multiline', 'styleId'],
    states: ['default'],
    description: 'DDUI text display component wrapping PanelText with flex-grow & styleId scope.',
    render: () => (
      <DDUIFormPanel>
        <DDUIFormText type="header" text="Form Header" />
        <DDUIFormSpacing />
        <DDUIFormText multiline text={'Body paragraph 1\nBody paragraph 2 with §eformatting.'} />
      </DDUIFormPanel>
    ),
  },
  {
    id: 'ddui.minecraft_form_spacing',
    name: 'minecraft:form_spacing',
    layer: 'ddui',
    category: 'form_layout',
    variants: ['default (--panelSpacingSize)'],
    states: ['default'],
    description: '1.2rem square spacer matching --panelSpacingSize inside DDUI forms.',
    render: () => (
      <DDUIFormPanel>
        <DDUIFormText text="Above spacing" />
        <DDUIFormSpacing />
        <DDUIFormText text="Below 1.2rem form_spacing" />
      </DDUIFormPanel>
    ),
  },
  {
    id: 'ddui.minecraft_form_close_button',
    name: 'minecraft:form_close_button',
    layer: 'ddui',
    category: 'form_controls',
    variants: ['Creator DDUI close button'],
    states: ['default', 'hovered'],
    description: 'DDUI top-right close button playing random.click on press.',
    render: () => (
      <DDUIFormPanel>
        <DDUIFormText type="header" text="Form with Close" />
        <DDUIFormCloseButton onClick={() => undefined} />
      </DDUIFormPanel>
    ),
  },
  {
    id: 'ddui.minecraft_form_textfield',
    name: 'minecraft:form_textfield',
    layer: 'ddui',
    category: 'form_controls',
    variants: ['maxLength 5000', 'styleId'],
    states: ['default', 'focused', 'disabled'],
    description: 'DDUI text input field bound to $.text.getString / $.text.setString.',
    render: () => {
      const Wrapper = (): React.ReactElement => {
        const [v, setV] = useState('Hello DDUI');
        return (
          <DDUIFormPanel>
            <DDUIFormTextField label="Player Bio" description="Up to 5000 chars" value={v} onChange={setV} />
          </DDUIFormPanel>
        );
      };
      return <Wrapper />;
    },
  },
  {
    id: 'ddui.minecraft_form_switch',
    name: 'minecraft:form_switch',
    layer: 'ddui',
    category: 'form_controls',
    variants: ['toggle switch inside InternalPanel'],
    states: ['off', 'on', 'disabled'],
    description: 'DDUI boolean toggle bound to $.toggled.getBoolean / $.toggled.setBoolean.',
    render: () => {
      const Wrapper = (): React.ReactElement => {
        const [v, setV] = useState(true);
        return (
          <DDUIFormPanel>
            <DDUIFormSwitch title="Friendly Fire" description="Allow PvP damage" value={v} onChange={setV} />
          </DDUIFormPanel>
        );
      };
      return <Wrapper />;
    },
  },
  {
    id: 'ddui.minecraft_form_slider',
    name: 'minecraft:form_slider',
    layer: 'ddui',
    category: 'form_controls',
    variants: ['minValue/maxValue/step/fixedFormatDigits'],
    states: ['default', 'dragging', 'disabled'],
    description: 'DDUI numeric slider bound to $.value.getNumber / $.value.setNumber.',
    render: () => {
      const Wrapper = (): React.ReactElement => {
        const [v, setV] = useState(25);
        return (
          <DDUIFormPanel>
            <DDUIFormSlider title="Spawn Radius" value={v} minValue={0} maxValue={100} step={5} onChange={setV} />
          </DDUIFormPanel>
        );
      };
      return <Wrapper />;
    },
  },
  {
    id: 'ddui.minecraft_form_dropdown',
    name: 'minecraft:form_dropdown',
    layer: 'ddui',
    category: 'form_controls',
    variants: ['options getObjectArray'],
    states: ['collapsed', 'expanded', 'disabled'],
    description: 'DDUI dropdown bound to $.items.getObjectArray and $.value.getNumber/setNumber.',
    render: () => {
      const Wrapper = (): React.ReactElement => {
        const [v, setV] = useState<number | string>(1);
        return (
          <DDUIFormPanel>
            <DDUIFormDropdown
              label="Game Mode"
              value={v}
              onChange={setV}
              options={[
                { value: 0, label: 'Survival' },
                { value: 1, label: 'Creative' },
                { value: 2, label: 'Adventure' },
              ]}
            />
          </DDUIFormPanel>
        );
      };
      return <Wrapper />;
    },
  },
  {
    id: 'ddui.minecraft_form_button',
    name: 'minecraft:form_button',
    layer: 'ddui',
    category: 'form_controls',
    variants: ['vertical', 'horizontal', 'pack:// imageSrc'],
    states: ['default', 'hovered', 'pressed', 'disabled'],
    description: 'DDUI action button supporting vertical/horizontal padding tokens and pack:// icons.',
    render: () => (
      <DDUIFormPanel>
        <DDUIFormButton label="Confirm Selection" onClick={() => undefined} />
        <DDUIFormSpacing />
        <DDUIFormButton label="Disabled Action" disabled />
      </DDUIFormPanel>
    ),
  },
  {
    id: 'ddui.minecraft_form_divider',
    name: 'minecraft:form_divider',
    layer: 'ddui',
    category: 'form_layout',
    variants: ['2-tone bevel divider'],
    states: ['default'],
    description: '0.4rem beveled horizontal divider using --formDividerBorderTop/Bottom tokens.',
    render: () => (
      <DDUIFormPanel>
        <DDUIFormText text="Section Above" />
        <DDUIFormDivider />
        <DDUIFormText text="Section Below" />
      </DDUIFormPanel>
    ),
  },
  {
    id: 'ddui.minecraft_form_scroll_view',
    name: 'minecraft:form_scroll_view',
    layer: 'ddui',
    category: 'form_layout',
    variants: ['floating=true', 'size=small'],
    states: ['scrollable', 'non-scrollable'],
    description: 'DDUI scrollable body region with floating scrollbar.',
    render: () => (
      <DDUIFormPanel>
        <DDUIFormText type="header" text="Scrollable Form" />
        <DDUIFormScrollView size="small">
          {Array.from({ length: 10 }, (_, i) => (
            <DDUIFormText key={i} text={`Form entry #${i + 1}`} />
          ))}
        </DDUIFormScrollView>
      </DDUIFormPanel>
    ),
  },
  {
    id: 'ddui.minecraft_form_image',
    name: 'minecraft:form_image',
    layer: 'ddui',
    category: 'form_display',
    variants: ['width ratio 0..1', 'static vs clickable'],
    states: ['default', 'focused (clickable)'],
    description: 'DDUI pack:// image renderer honoring fractional width ratio and click handler.',
    render: () => (
      <DDUIFormPanel>
        <DDUIFormImage
          src="/hbui/assets/achievement-bottle.icon-1487f90390684d3d050eec88efd56703.png"
          width={0.35}
          clickable
          tooltip="XP Bottle"
        />
      </DDUIFormPanel>
    ),
  },
  {
    id: 'ddui.minecraft_form_horizontal_stack',
    name: 'minecraft:form_horizontal_stack',
    layer: 'ddui',
    category: 'form_layout',
    variants: ['centered horizontal button row'],
    states: ['default'],
    description: 'FlexPaddingContainer row passing horizontal context to child minecraft:form_button controls.',
    render: () => (
      <DDUIFormPanel>
        <DDUIFormHorizontalStack>
          <DDUIFormButton label="Cancel" />
          <DDUIFormButton label="Apply" />
          <DDUIFormButton label="Done" />
        </DDUIFormHorizontalStack>
      </DDUIFormPanel>
    ),
  },
  {
    id: 'ddui.panel',
    name: 'Panel',
    layer: 'ddui',
    category: 'container_ddui',
    variants: ['colorMode'],
    states: ['default'],
    description: 'Legacy/internal DDUI Panel component wrapping GameplayPanel.',
    render: () => (
      <DDUIPanel colorMode="chest">
        <DDUIPanelText type="header" text="Legacy DDUI Panel" />
      </DDUIPanel>
    ),
  },
  {
    id: 'ddui.panel_text',
    name: 'Panel.Text',
    layer: 'ddui',
    category: 'container_ddui',
    variants: ['body', 'header', 'multiline'],
    states: ['default'],
    description: 'Legacy/internal DDUI Panel.Text element.',
    render: () => (
      <DDUIPanel colorMode="anvil">
        <DDUIPanelText type="header" text="Repair & Name" />
        <DDUIPanelText text="Enchantment Cost: 3" />
      </DDUIPanel>
    ),
  },
  {
    id: 'ddui.panel_spacing',
    name: 'Panel.Spacing',
    layer: 'ddui',
    category: 'container_ddui',
    variants: ['default'],
    states: ['default'],
    description: 'Legacy/internal DDUI Panel.Spacing element.',
    render: () => (
      <DDUIPanel>
        <DDUIPanelText text="Top" />
        <DDUIPanelSpacing />
        <DDUIPanelText text="Bottom" />
      </DDUIPanel>
    ),
  },
  {
    id: 'ddui.panel_close_button',
    name: 'Panel.CloseButton',
    layer: 'ddui',
    category: 'container_ddui',
    variants: ['default'],
    states: ['default', 'hovered'],
    description: 'Legacy/internal DDUI Panel.CloseButton element.',
    render: () => (
      <DDUIPanel colorMode="barrel" style={{ minWidth: '22rem' }}>
        <DDUIPanelText type="header" text="Barrel" />
        <DDUIPanelCloseButton onClick={() => undefined} />
      </DDUIPanel>
    ),
  },
  {
    id: 'ddui.container_layout',
    name: 'Container.Layout',
    layer: 'ddui',
    category: 'container_ddui',
    variants: ['vertical', 'horizontal'],
    states: ['default'],
    description: 'Legacy/internal DDUI Container.Layout wrapper.',
    render: () => (
      <DDUIContainerLayout horizontal>
        <DDUIPanel colorMode="chest">
          <DDUIPanelText text="Left Panel" />
        </DDUIPanel>
        <DDUIPanel colorMode="dark">
          <DDUIPanelText text="Right Panel" />
        </DDUIPanel>
      </DDUIContainerLayout>
    ),
  },
  {
    id: 'ddui.container_fixed_grid_layout',
    name: 'Container.FixedGridLayout',
    layer: 'ddui',
    category: 'container_ddui',
    variants: ['columns x rows'],
    states: ['default'],
    description: 'Legacy/internal DDUI Container.FixedGridLayout.',
    render: () => (
      <DDUIPanel colorMode="furnace">
        <DDUIContainerFixedGridLayout columns={4} rows={2}>
          <DDUIContainerSlot x={0} y={0} item={SAMPLE_ITEMS[2]} />
          <DDUIContainerProgressBar x={1} y={0} value={0.5} />
          <DDUIContainerSlot variant="output" x={2.5} y={0} item={SAMPLE_ITEMS[8]} />
        </DDUIContainerFixedGridLayout>
      </DDUIPanel>
    ),
  },
  {
    id: 'ddui.container_slot',
    name: 'Container.Slot',
    layer: 'ddui',
    category: 'container_ddui',
    variants: ['input', 'output', 'hotbar'],
    states: ['default', 'hovered', 'focused', 'disabled', 'selected', 'ghostItem', 'touchSelected'],
    description: 'Legacy/internal DDUI Container.Slot element.',
    render: () => (
      <GameplayScopeContainer>
        <div style={{ display: 'flex', gap: '0.6rem', alignItems: 'center' }}>
          <DDUIContainerSlot variant="input" item={SAMPLE_ITEMS[0]} />
          <DDUIContainerSlot variant="output" item={SAMPLE_ITEMS[3]} />
          <DDUIContainerSlot variant="hotbar" item={SAMPLE_ITEMS[2]} />
        </div>
      </GameplayScopeContainer>
    ),
  },
  {
    id: 'ddui.container_progress_bar',
    name: 'Container.ProgressBar',
    layer: 'ddui',
    category: 'container_ddui',
    variants: ['0..1 progress'],
    states: ['visible', 'hidden'],
    description: 'Legacy/internal DDUI Container.ProgressBar element.',
    render: () => (
      <DDUIPanel colorMode="smoker">
        <DDUIContainerProgressBar value={0.8} visible />
      </DDUIPanel>
    ),
  },
  {
    id: 'ddui.container_text',
    name: 'Container.Text',
    layer: 'ddui',
    category: 'container_ddui',
    variants: ['grid-positioned text'],
    states: ['visible', 'hidden'],
    description: 'Legacy/internal DDUI Container.Text element.',
    render: () => (
      <DDUIPanel>
        <DDUIContainerText text="XP 3" />
      </DDUIPanel>
    ),
  },
  {
    id: 'ddui.trade_tier',
    name: 'Trade.Tier',
    layer: 'ddui',
    category: 'container_ddui',
    variants: ['unlocked/locked tier'],
    states: ['visible', 'hidden', 'unlocked', 'locked'],
    description: 'DDUI Trade.Tier wrapper element.',
    render: () => (
      <GameplayScopeContainer>
        <DDUITradeTier tradeTier={{ tierName: 'Tier 1 - Farmer', isTierVisible: true, isTierUnlocked: true }}>
          <DDUITradeOffer />
        </DDUITradeTier>
      </GameplayScopeContainer>
    ),
  },
  {
    id: 'ddui.trade_offer',
    name: 'Trade.Offer',
    layer: 'ddui',
    category: 'container_ddui',
    variants: ['1 or 2 ingredients -> sell'],
    states: ['selected', 'unaffordable', 'outOfUses', 'disabled'],
    description: 'DDUI Trade.Offer row element.',
    render: () => (
      <GameplayScopeContainer>
        <DDUITradeOffer
          tradeOffer={{
            buyAItemId: 'emerald',
            buyAItemName: 'Emerald',
            buyAItemAmount: 2,
            sellItemId: 'golden_apple',
            sellItemName: 'Golden Apple',
            sellItemAmount: 1,
            isSelectedTrade: true,
            playerHasItemsForTrade: true,
          }}
        />
      </GameplayScopeContainer>
    ),
  },
  {
    id: 'ddui.test_source_pack',
    name: 'Test.SourcePack',
    layer: 'ddui',
    category: 'debug_ddui',
    variants: ['pack UUID + isCreatorDataDriven'],
    states: ['default'],
    description: 'Debug DDUI element reporting the active DDUI source pack UUID and CreatorDataDriven flag.',
    render: () => (
      <DDUIPanel colorMode="modalForm">
        <DDUITestSourcePack />
      </DDUIPanel>
    ),
  },
  {
    id: 'ddui.minecraft_form_dot_panel',
    name: 'minecraft:form.panel',
    layer: 'ddui',
    category: 'nextgen_solid_ddui',
    variants: ['style_id (modalForm, dark, etc.)'],
    states: ['default'],
    description: 'Next-gen Solid dot-notation mc-panel root running the full official minecraft:mc_custom_form JSON tree.',
    render: () => <DDUINextGenDotDemo />,
  },
  {
    id: 'ddui.minecraft_form_dot_text',
    name: 'minecraft:form.text',
    layer: 'ddui',
    category: 'nextgen_solid_ddui',
    variants: ['default'],
    states: ['default'],
    description: 'Next-gen Solid dot-notation mc-panel-text component.',
    render: () => (
      <DDUIFormDotPanel style_id="modalForm">
        <DDUIFormDotText text="minecraft:form.text (mc-panel-text)" />
      </DDUIFormDotPanel>
    ),
  },
  {
    id: 'ddui.minecraft_form_dot_spacing',
    name: 'minecraft:form.spacing',
    layer: 'ddui',
    category: 'nextgen_solid_ddui',
    variants: ['default'],
    states: ['default'],
    description: 'Next-gen Solid dot-notation mc-panel-spacing component.',
    render: () => (
      <DDUIFormDotPanel style_id="modalForm">
        <DDUIFormDotText text="Before form.spacing" />
        <DDUIFormDotSpacing />
        <DDUIFormDotText text="After form.spacing" />
      </DDUIFormDotPanel>
    ),
  },
  {
    id: 'ddui.minecraft_form_dot_close_button',
    name: 'minecraft:form.close_button',
    layer: 'ddui',
    category: 'nextgen_solid_ddui',
    variants: ['default'],
    states: ['hovered', 'pressed'],
    description: 'Next-gen Solid dot-notation mc-panel-close-button component.',
    render: () => (
      <DDUIFormDotPanel style_id="modalForm">
        <DDUIFormDotText text="Dot Panel Header" />
        <DDUIFormDotCloseButton onClick={() => undefined} />
      </DDUIFormDotPanel>
    ),
  },
  {
    id: 'ddui.minecraft_primitive_checkbox',
    name: 'minecraft:primitive_checkbox',
    layer: 'ddui',
    category: 'nextgen_solid_ddui',
    variants: ['default'],
    states: ['unchecked', 'checked', 'disabled'],
    description: 'Next-gen Solid mc-primitive-input-checkbox (2.4rem x 2.4rem, #8c8d90 / #3c8527 / #b1b2b5).',
    render: () => (
      <GameplayScopeContainer colorMode="modalForm">
        <div style={{ display: 'flex', gap: '1.2rem', alignItems: 'center' }}>
          <DDUIPrimitiveCheckbox checked={false} />
          <DDUIPrimitiveCheckbox checked={true} />
          <DDUIPrimitiveCheckbox checked={false} disabled />
          <DDUIPrimitiveCheckbox checked={true} disabled />
        </div>
      </GameplayScopeContainer>
    ),
  },
  {
    id: 'ddui.minecraft_form_dot_textfield',
    name: 'minecraft:form.textfield',
    layer: 'ddui',
    category: 'nextgen_solid_ddui',
    variants: ['default', 'search icon'],
    states: ['default', 'hovered', 'editing', 'filled', 'disabled'],
    description: 'Next-gen Solid mc-primitive-input-text with --baseTextField* 9-slice states and optional search icon.',
    render: () => (
      <DDUIFormDotPanel style_id="modalForm">
        <div style={{ display: 'flex', flexDirection: 'column', gap: '0.8rem', minWidth: '26rem' }}>
          <DDUIFormDotTextField label="Enter text" max_length={32} />
          <DDUIFormDotTextField label="Search recipes..." icon="search" />
          <DDUIFormDotTextField value="Disabled field" disabled />
        </div>
      </DDUIFormDotPanel>
    ),
  },
];
