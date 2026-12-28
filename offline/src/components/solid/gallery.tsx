import React, { useCallback, useMemo, useRef, useState } from 'react';
import { buildGeoItemUrl } from '../../core/assets';
import { GAMEPLAY_THEME_SCOPES } from '../../core/theme';
import {
  McContainer,
  McContainerCursor,
  McContainerFixedGrid,
  McContainerIcon,
  McContainerSlot,
  McContainerSlotIconDecoration,
  McContainerSlotProgressDecoration,
  McContainerSlots,
  McVirtualContainer,
} from './containers';
import {
  DEFAULT_RECIPE_BOOK_TABS,
  McAnvilNameInput,
  McInputLegend,
  McInventory,
  McInventoryCrafting,
  McInventoryEquipment,
  McInventoryOffhandSlot,
  McLoomPatterns,
  McPaperdoll,
  McRecipeBook,
  McRecipeBookCraftableToggle,
  McRecipeBookOpenCloseToggle,
  McRecipeBookSearch,
  McRecipeBookTabs,
  SolidHotbar,
} from './gameplayWidgets';
import {
  SolidBundleTooltip,
  SolidFloatingFocusIndicator,
  SolidGameplayTooltip,
  SolidSplitAmountSelector,
  type SolidFloatingFocusRect,
} from './overlays';
import {
  McFocusGrid,
  McLabel,
  McLayout,
  McPanel,
  McPanelCloseButton,
  McPanelDecoration,
  McPanelSpacing,
  McPanelText,
} from './panels';
import {
  McPrimitiveButton,
  McPrimitiveImage,
  McPrimitiveInputCheckbox,
  McPrimitiveInputText,
} from './primitives';
import { McScrollable, SolidScrollableGrid, SolidScrollbarTrackHost } from './scrolling';
import { SolidThemeScope } from './shadowHost';
import {
  SOLID_BUNDLE_COLOR_MODES,
  SolidRecipeBookTabId,
  type SolidBundleColorMode,
  type SolidBundleTooltipItem,
  type SolidGamepadPlatform,
  type SolidInputLegendEntry,
  type SolidLoomPattern,
  type SolidPanelColorMode,
  type SolidScrollbarMode,
  type SolidSlotItem,
  type T1GallerySpec,
} from './types';

/* ==================== Shared Demo Fixtures & Helpers ==================== */

const NINE_SLICE_DEMO_SVG = '/hbui/assets/imageNineSliceDemo-280a7470e51e744ffe6f.svg';
const BUNDLE_ICON_URL = '/hbui/assets/bundle-cceb96d6b9961063251f.png';

function itemIcon(itemName: string): string {
  return buildGeoItemUrl(itemName, { width: 64, height: 64 });
}

const SAMPLE_ITEMS: readonly SolidSlotItem[] = [
  { iconUrl: itemIcon('diamond_sword'), name: 'Diamond Sword', shouldShowStatusBar: true, statusBarWidth: '82%', statusBarColor: '#55ff55' },
  { iconUrl: itemIcon('diamond_pickaxe'), name: 'Diamond Pickaxe', shouldShowStatusBar: true, statusBarWidth: '46%', statusBarColor: '#ffff55' },
  { iconUrl: itemIcon('iron_ingot'), name: 'Iron Ingot', amount: 32 },
  { iconUrl: itemIcon('gold_ingot'), name: 'Gold Ingot', amount: 16 },
  { iconUrl: itemIcon('coal'), name: 'Coal', amount: 64 },
  { iconUrl: itemIcon('diamond'), name: 'Diamond', amount: 12 },
  { iconUrl: itemIcon('emerald'), name: 'Emerald', amount: 8 },
  { iconUrl: itemIcon('apple_golden'), name: 'Golden Apple', amount: 4 },
  { iconUrl: itemIcon('bread'), name: 'Bread', amount: 24 },
  { iconUrl: itemIcon('stick'), name: 'Stick', amount: 48 },
  { iconUrl: itemIcon('redstone_dust'), name: 'Redstone Dust', amount: 64 },
  { iconUrl: itemIcon('bow_standby'), name: 'Bow', shouldShowStatusBar: true, statusBarWidth: '28%', statusBarColor: '#ff5555' },
  { iconUrl: itemIcon('book_enchanted'), name: 'Enchanted Book' },
  { iconUrl: itemIcon('ender_pearl'), name: 'Ender Pearl', amount: 16 },
  { iconUrl: itemIcon('blaze_rod'), name: 'Blaze Rod', amount: 9 },
  { iconUrl: itemIcon('totem'), name: 'Totem of Undying' },
  { iconUrl: BUNDLE_ICON_URL, name: 'Bundle' },
  { iconUrl: itemIcon('apple'), name: 'Apple', amount: 18 },
];

function makeSlotRow(count: number, offset = 0): SolidSlotItem[] {
  return Array.from({ length: count }, (_, idx) => {
    const sample = SAMPLE_ITEMS[(idx + offset) % SAMPLE_ITEMS.length];
    return idx % 5 === 4 ? {} : sample;
  });
}

function makeLoomPatternSvg(bg: string, fg: string, shapes: string): string {
  const svg = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 16 16" shape-rendering="crispEdges"><rect x="4" y="1" width="8" height="14" fill="${bg}"/>${shapes.replace(/FG/g, fg)}<rect x="4" y="1" width="8" height="14" fill="none" stroke="#1e1e1f" stroke-width="1"/></svg>`;
  return `data:image/svg+xml;utf8,${encodeURIComponent(svg)}`;
}

const SAMPLE_LOOM_PATTERNS: readonly SolidLoomPattern[] = [
  { id: 'border', name: 'Bordure', iconUrl: makeLoomPatternSvg('#e6e8eb', '#3c8527', '<rect x="5" y="2" width="6" height="1" fill="FG"/><rect x="5" y="13" width="6" height="1" fill="FG"/><rect x="5" y="2" width="1" height="12" fill="FG"/><rect x="10" y="2" width="1" height="12" fill="FG"/>') },
  { id: 'cross', name: 'Cross', iconUrl: makeLoomPatternSvg('#e6e8eb', '#ca3636', '<rect x="7" y="2" width="2" height="12" fill="FG"/><rect x="5" y="7" width="6" height="2" fill="FG"/>') },
  { id: 'stripe_v', name: 'Pale', iconUrl: makeLoomPatternSvg('#e6e8eb', '#2e6be5', '<rect x="7" y="2" width="2" height="12" fill="FG"/>') },
  { id: 'stripe_h', name: 'Fess', iconUrl: makeLoomPatternSvg('#e6e8eb', '#ffaa00', '<rect x="5" y="6" width="6" height="4" fill="FG"/>') },
  { id: 'base', name: 'Base', iconUrl: makeLoomPatternSvg('#e6e8eb', '#8932b8', '<rect x="5" y="10" width="6" height="4" fill="FG"/>') },
  { id: 'chief', name: 'Chief', iconUrl: makeLoomPatternSvg('#e6e8eb', '#169c9c', '<rect x="5" y="2" width="6" height="4" fill="FG"/>') },
  { id: 'diamond', name: 'Lozenge', iconUrl: makeLoomPatternSvg('#e6e8eb', '#3c8527', '<polygon points="8,4 10,8 8,12 6,8" fill="FG"/>') },
  { id: 'creeper', name: 'Creeper Charge', iconUrl: makeLoomPatternSvg('#6cc349', '#1e1e1f', '<rect x="6" y="4" width="1" height="2" fill="FG"/><rect x="9" y="4" width="1" height="2" fill="FG"/><rect x="7" y="6" width="2" height="3" fill="FG"/><rect x="6" y="8" width="1" height="3" fill="FG"/><rect x="9" y="8" width="1" height="3" fill="FG"/>') },
  { id: 'stripe_l', name: 'Pale Dexter', iconUrl: makeLoomPatternSvg('#e6e8eb', '#2e6be5', '<rect x="5" y="2" width="2" height="12" fill="FG"/>') },
  { id: 'stripe_r', name: 'Pale Sinister', iconUrl: makeLoomPatternSvg('#e6e8eb', '#ca3636', '<rect x="9" y="2" width="2" height="12" fill="FG"/>') },
  { id: 'chevron', name: 'Chevron', iconUrl: makeLoomPatternSvg('#e6e8eb', '#ffaa00', '<polygon points="5,14 8,9 11,14" fill="FG"/>') },
  { id: 'circle', name: 'Roundel', iconUrl: makeLoomPatternSvg('#e6e8eb', '#ca3636', '<rect x="6" y="6" width="4" height="4" fill="FG"/>') },
];

const SAMPLE_BUNDLE_ITEMS: readonly SolidBundleTooltipItem[] = [
  { iconUrl: itemIcon('diamond'), amount: 8, name: 'Diamond' },
  { iconUrl: itemIcon('iron_ingot'), amount: 16, name: 'Iron Ingot' },
  { iconUrl: itemIcon('apple_golden'), amount: 4, name: 'Golden Apple' },
  { iconUrl: itemIcon('emerald'), amount: 6, name: 'Emerald' },
  { iconUrl: itemIcon('ender_pearl'), amount: 2, name: 'Ender Pearl' },
  { iconUrl: itemIcon('coal'), amount: 12, name: 'Coal' },
];

const SAMPLE_LEGEND_ENTRIES: readonly SolidInputLegendEntry[] = [
  { button: 'ButtonB', label: 'Back' },
  { button: 'ButtonA', label: 'Take / Place' },
  { button: 'ButtonX', label: 'Take Half' },
  { button: 'ButtonY', label: 'Quick Move' },
  { button: 'LeftShoulder', label: 'Prev Tab' },
  { button: 'RightShoulder', label: 'Next Tab' },
];

const DEMO_BAR_STYLE: React.CSSProperties = {
  display: 'flex',
  flexWrap: 'wrap',
  alignItems: 'center',
  gap: 6,
  marginBottom: 8,
  fontSize: 11,
  color: '#d0d1d4',
};

const DEMO_BTN_STYLE: React.CSSProperties = {
  background: '#242425',
  color: '#f4f6f9',
  border: '1px solid #48494a',
  padding: '2px 7px',
  fontSize: 11,
  cursor: 'pointer',
};

const DEMO_BTN_ACTIVE_STYLE: React.CSSProperties = {
  ...DEMO_BTN_STYLE,
  background: '#2a641c',
  borderColor: '#6cc349',
};

const DEMO_SELECT_STYLE: React.CSSProperties = {
  background: '#141516',
  color: '#f4f6f9',
  border: '1px solid #48494a',
  padding: '2px 6px',
  fontSize: 11,
};

const PANEL_THEME_CHOICES: readonly SolidPanelColorMode[] = GAMEPLAY_THEME_SCOPES.map(
  (s) => s.className,
).filter((c): c is Exclude<SolidPanelColorMode, ''> => c !== 'gameplay');

/* ==================== Interactive Demo Components (All 42) ==================== */

function DemoPrimitiveButton(): React.ReactElement {
  const [clicks, setClicks] = useState(0);
  const [focused, setFocused] = useState(false);
  return (
    <SolidThemeScope>
      <div style={DEMO_BAR_STYLE}>
        <span>Clicks: {clicks}</span>
        <button
          type="button"
          style={focused ? DEMO_BTN_ACTIVE_STYLE : DEMO_BTN_STYLE}
          onClick={() => setFocused((f) => !f)}
        >
          data-focused: {focused ? 'ON' : 'OFF'}
        </button>
      </div>
      <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.8rem', alignItems: 'center' }}>
        <McPrimitiveButton text="Play" focused={focused} onClick={() => setClicks((c) => c + 1)} />
        <McPrimitiveButton text="Confirm" onClick={() => setClicks((c) => c + 1)} />
        <McPrimitiveButton text="No Play" disabled />
      </div>
    </SolidThemeScope>
  );
}

function DemoPrimitiveImage(): React.ReactElement {
  const [scale, setScale] = useState<number>(2);
  return (
    <SolidThemeScope>
      <div style={DEMO_BAR_STYLE}>
        <span>9-Slice Scale:</span>
        {[1, 2, 3].map((s) => (
          <button
            key={s}
            type="button"
            style={scale === s ? DEMO_BTN_ACTIVE_STYLE : DEMO_BTN_STYLE}
            onClick={() => setScale(s)}
          >
            {s}x
          </button>
        ))}
      </div>
      <div style={{ display: 'flex', gap: '1.2rem', alignItems: 'center', flexWrap: 'wrap' }}>
        <div style={{ display: 'flex', flexDirection: 'column', gap: 4, alignItems: 'center' }}>
          <McPrimitiveImage src={NINE_SLICE_DEMO_SVG} style={{ width: '6rem', height: '6rem' }} />
          <span style={{ fontSize: 10, color: '#b1b2b5' }}>Unsliced (&lt;img&gt;)</span>
        </div>
        <div style={{ display: 'flex', flexDirection: 'column', gap: 4, alignItems: 'center' }}>
          <McPrimitiveImage
            src={NINE_SLICE_DEMO_SVG}
            slice="4"
            scale={scale}
            style={{ width: '9rem', height: '6rem' }}
          />
          <span style={{ fontSize: 10, color: '#b1b2b5' }}>slice=&quot;4&quot; scale={scale}</span>
        </div>
      </div>
    </SolidThemeScope>
  );
}

function DemoPrimitiveCheckbox(): React.ReactElement {
  const [a, setA] = useState(false);
  const [b, setB] = useState(true);
  return (
    <SolidThemeScope>
      <div style={{ display: 'flex', gap: '1.2rem', alignItems: 'center', flexWrap: 'wrap' }}>
        <label style={{ display: 'inline-flex', alignItems: 'center', gap: 6, fontSize: 11 }}>
          <McPrimitiveInputCheckbox checked={a} onChange={setA} /> Unchecked ({String(a)})
        </label>
        <label style={{ display: 'inline-flex', alignItems: 'center', gap: 6, fontSize: 11 }}>
          <McPrimitiveInputCheckbox checked={b} onChange={setB} /> Checked ({String(b)})
        </label>
        <label style={{ display: 'inline-flex', alignItems: 'center', gap: 6, fontSize: 11 }}>
          <McPrimitiveInputCheckbox disabled /> Disabled
        </label>
        <label style={{ display: 'inline-flex', alignItems: 'center', gap: 6, fontSize: 11 }}>
          <McPrimitiveInputCheckbox checked disabled /> Checked+Disabled
        </label>
      </div>
    </SolidThemeScope>
  );
}

function DemoPrimitiveInputText(): React.ReactElement {
  const [val, setVal] = useState('');
  const [search, setSearch] = useState('Diamond');
  const [scope, setScope] = useState<SolidPanelColorMode>('');
  return (
    <SolidThemeScope colorMode={scope}>
      <div style={DEMO_BAR_STYLE}>
        <span>Scope:</span>
        {(['', 'recipeBook', 'dark'] as const).map((m) => (
          <button
            key={m || 'default'}
            type="button"
            style={scope === m ? DEMO_BTN_ACTIVE_STYLE : DEMO_BTN_STYLE}
            onClick={() => setScope(m)}
          >
            {m || 'default'}
          </button>
        ))}
      </div>
      <div style={{ display: 'flex', flexDirection: 'column', gap: '0.6rem', maxWidth: '28rem' }}>
        <McPrimitiveInputText
          value={val}
          placeholder="Type item name..."
          maxlength={24}
          onInput={setVal}
        />
        <McPrimitiveInputText
          value={search}
          placeholder="Search..."
          icon="search"
          onInput={setSearch}
        />
        <McPrimitiveInputText value="Disabled field" disabled />
      </div>
    </SolidThemeScope>
  );
}

function DemoAnvilNameInput(): React.ReactElement {
  const [name, setName] = useState('Excalibur');
  const [hasItem, setHasItem] = useState(true);
  return (
    <SolidThemeScope colorMode="anvil">
      <div style={DEMO_BAR_STYLE}>
        <button
          type="button"
          style={hasItem ? DEMO_BTN_ACTIVE_STYLE : DEMO_BTN_STYLE}
          onClick={() => setHasItem((v) => !v)}
        >
          hasInputItem: {String(hasItem)}
        </button>
        <span>Preview: {name || '(empty)'}</span>
      </div>
      <McPanel colorMode="anvil">
        <McAnvilNameInput value={name} hasInputItem={hasItem} onInput={setName} />
      </McPanel>
    </SolidThemeScope>
  );
}

function DemoContainerSlots(): React.ReactElement {
  const [touch, setTouch] = useState(false);
  const [selectedIdx, setSelectedIdx] = useState<number>(2);
  const items = useMemo(
    () =>
      makeSlotRow(18).map((item, i) => ({
        ...item,
        isTouchSelected: touch && i === selectedIdx,
        isDisabled: i === 6,
        isGhost: i === 13,
        isSelectedRecipeSlot: !touch && i === selectedIdx,
      })),
    [touch, selectedIdx],
  );
  return (
    <SolidThemeScope largerTouchAreas={touch}>
      <div style={DEMO_BAR_STYLE}>
        <button
          type="button"
          style={touch ? DEMO_BTN_ACTIVE_STYLE : DEMO_BTN_STYLE}
          onClick={() => setTouch((v) => !v)}
        >
          .largerTouchAreas (4.4rem): {touch ? 'ON' : 'OFF'}
        </button>
        <span>Active slot #{selectedIdx}</span>
      </div>
      <McContainerSlots
        items={items}
        columns={9}
        onSlotClick={(idx) => setSelectedIdx(idx)}
      />
    </SolidThemeScope>
  );
}

function DemoContainer(): React.ReactElement {
  const [scrollable, setScrollable] = useState(true);
  const [mode, setMode] = useState<SolidScrollbarMode>('mouse');
  const items = useMemo(() => makeSlotRow(54), []);
  return (
    <SolidThemeScope colorMode="chest">
      <div style={DEMO_BAR_STYLE}>
        <button
          type="button"
          style={scrollable ? DEMO_BTN_ACTIVE_STYLE : DEMO_BTN_STYLE}
          onClick={() => setScrollable((v) => !v)}
        >
          Scrollable: {scrollable ? 'ON' : 'OFF'}
        </button>
        {(['mouse', 'touch'] as const).map((m) => (
          <button
            key={m}
            type="button"
            style={mode === m ? DEMO_BTN_ACTIVE_STYLE : DEMO_BTN_STYLE}
            onClick={() => setMode(m)}
          >
            {m === 'mouse' ? 'PC Track' : 'Touch Bar'}
          </button>
        ))}
      </div>
      <McPanel colorMode="chest">
        <McContainer
          container="levelEntityContainerItemsModel"
          items={items}
          columns={9}
          visibleWidth="calc(var(--containerItemWidth) * 9)"
          visibleHeight={scrollable ? 'calc(var(--containerItemHeight) * 3)' : undefined}
          isScrollable={scrollable}
          scrollbarMode={mode}
        />
      </McPanel>
    </SolidThemeScope>
  );
}

function DemoContainerSlot(): React.ReactElement {
  const [touchLarge, setTouchLarge] = useState(false);
  return (
    <SolidThemeScope largerTouchAreas={touchLarge}>
      <div style={DEMO_BAR_STYLE}>
        <button
          type="button"
          style={touchLarge ? DEMO_BTN_ACTIVE_STYLE : DEMO_BTN_STYLE}
          onClick={() => setTouchLarge((v) => !v)}
        >
          Touch Size (.largerTouchAreas): {touchLarge ? '4.4rem' : '3.8rem'}
        </button>
      </div>
      <div style={{ display: 'flex', gap: '0.8rem', flexWrap: 'wrap', alignItems: 'center' }}>
        <McContainerSlot positioned={false} item={SAMPLE_ITEMS[0]} />
        <McContainerSlot positioned={false} item={SAMPLE_ITEMS[2]} focused />
        <McContainerSlot positioned={false} item={SAMPLE_ITEMS[5]} selected />
        <McContainerSlot positioned={false} item={SAMPLE_ITEMS[3]} disabled />
        <McContainerSlot positioned={false} ghost />
        <McContainerSlot positioned={false} item={SAMPLE_ITEMS[7]} touchSelected />
        <McContainerSlot positioned={false} item={SAMPLE_ITEMS[16]} bundleOpen />
      </div>
    </SolidThemeScope>
  );
}

function DemoContainerCursor(): React.ReactElement {
  const [pos, setPos] = useState({ x: 84, y: 42 });
  return (
    <SolidThemeScope>
      <div
        style={{
          position: 'relative',
          width: '22rem',
          height: '8.4rem',
          background: '#18191a',
          border: '1px dashed #58585a',
          overflow: 'hidden',
          cursor: 'crosshair',
        }}
        onMouseMove={(e) => {
          const r = e.currentTarget.getBoundingClientRect();
          setPos({ x: e.clientX - r.left, y: e.clientY - r.top });
        }}
      >
        <span style={{ position: 'absolute', top: 4, left: 6, fontSize: 10, color: '#8c8d90' }}>
          Move pointer inside box
        </span>
        <McContainerCursor
          contained
          x={pos.x}
          y={pos.y}
          item={{ iconUrl: itemIcon('diamond'), amount: 64 }}
        />
      </div>
    </SolidThemeScope>
  );
}

function DemoFocusGrid(): React.ReactElement {
  const [active, setActive] = useState(0);
  const labels = ['Slot A', 'Slot B', 'Slot C', 'Slot D'];
  return (
    <SolidThemeScope>
      <McFocusGrid columns={2} style={{ gap: '0.6rem' }}>
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(2, max-content)', gap: '0.6rem' }}>
          {labels.map((lbl, idx) => (
            <McPrimitiveButton
              key={lbl}
              text={lbl}
              focused={active === idx}
              onClick={() => setActive(idx)}
            />
          ))}
        </div>
      </McFocusGrid>
    </SolidThemeScope>
  );
}

function DemoContainerFixedGrid(): React.ReactElement {
  return (
    <SolidThemeScope colorMode="workbench">
      <McPanel colorMode="workbench">
        <McContainerFixedGrid rows={3} columns={5}>
          {[0, 1, 2].flatMap((row) =>
            [0, 1, 2].map((col) => (
              <McContainerSlot
                key={`${row}-${col}`}
                x={col}
                y={row}
                index={row * 3 + col}
                item={row === 1 && col === 1 ? SAMPLE_ITEMS[9] : row === 0 && col === 1 ? SAMPLE_ITEMS[5] : undefined}
              />
            )),
          )}
          <McContainerIcon type="arrow" x={3} y={1} />
          <McContainerSlot x={4} y={1} index={0} item={SAMPLE_ITEMS[0]} />
        </McContainerFixedGrid>
      </McPanel>
    </SolidThemeScope>
  );
}

function DemoContainerIcon(): React.ReactElement {
  const [visible, setVisible] = useState(true);
  return (
    <SolidThemeScope>
      <div style={DEMO_BAR_STYLE}>
        <button
          type="button"
          style={visible ? DEMO_BTN_ACTIVE_STYLE : DEMO_BTN_STYLE}
          onClick={() => setVisible((v) => !v)}
        >
          visible: {String(visible)}
        </button>
      </div>
      <div style={{ display: 'flex', gap: '1.2rem', alignItems: 'center' }}>
        <McContainerIcon type="arrow" positioned={false} visible={visible} />
        <McContainerIcon type="plus" positioned={false} visible={visible} />
        <McContainerIcon type="disabled-cross" positioned={false} visible={visible} />
      </div>
    </SolidThemeScope>
  );
}

function DemoSlotIconDecoration(): React.ReactElement {
  const variants = [
    'helmet',
    'chestplate',
    'leggings',
    'boots',
    'shield',
    'banner',
    'dye',
    'pattern',
  ] as const;
  return (
    <SolidThemeScope>
      <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.6rem' }}>
        {variants.map((v) => (
          <div key={v} style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 3 }}>
            <McContainerSlot positioned={false}>
              <McContainerSlotIconDecoration variant={v} visible />
            </McContainerSlot>
            <span style={{ fontSize: 10, color: '#b1b2b5' }}>{v}</span>
          </div>
        ))}
      </div>
    </SolidThemeScope>
  );
}

function DemoSlotProgressDecoration(): React.ReactElement {
  const [progress, setProgress] = useState(0.68);
  const [pocket, setPocket] = useState(false);
  const [scope, setScope] = useState<'furnace' | 'smoker' | 'blastFurnace'>('furnace');
  return (
    <SolidThemeScope colorMode={scope} pocket={pocket} largerTouchAreas={pocket}>
      <div style={DEMO_BAR_STYLE}>
        <label style={{ display: 'inline-flex', alignItems: 'center', gap: 6 }}>
          Progress: {Math.round(progress * 100)}%
          <input
            type="range"
            min={0}
            max={100}
            value={Math.round(progress * 100)}
            onChange={(e) => setProgress(Number(e.target.value) / 100)}
          />
        </label>
        {(['furnace', 'smoker', 'blastFurnace'] as const).map((s) => (
          <button
            key={s}
            type="button"
            style={scope === s ? DEMO_BTN_ACTIVE_STYLE : DEMO_BTN_STYLE}
            onClick={() => setScope(s)}
          >
            {s}
          </button>
        ))}
        <button
          type="button"
          style={pocket ? DEMO_BTN_ACTIVE_STYLE : DEMO_BTN_STYLE}
          onClick={() => setPocket((v) => !v)}
        >
          .pocket + .largerTouchAreas: {pocket ? 'ON' : 'OFF'}
        </button>
      </div>
      <McPanel colorMode={scope}>
        <div style={{ display: 'flex', gap: '2rem', padding: '0.8rem', alignItems: 'center' }}>
          <McContainerSlot positioned={false} item={SAMPLE_ITEMS[2]}>
            <McContainerSlotProgressDecoration variant="radial" progress={progress} populated />
          </McContainerSlot>
          <McContainerSlot positioned={false} item={SAMPLE_ITEMS[4]}>
            <McContainerSlotProgressDecoration variant="linear-decay" progress={progress} populated />
          </McContainerSlot>
        </div>
      </McPanel>
    </SolidThemeScope>
  );
}

function DemoInputLegend(): React.ReactElement {
  const [platform, setPlatform] = useState<SolidGamepadPlatform>('xbox');
  const [visible, setVisible] = useState(true);
  return (
    <SolidThemeScope>
      <div style={DEMO_BAR_STYLE}>
        <span>Platform:</span>
        {(['xbox', 'ps4', 'ps5', 'switch'] as const).map((p) => (
          <button
            key={p}
            type="button"
            style={platform === p ? DEMO_BTN_ACTIVE_STYLE : DEMO_BTN_STYLE}
            onClick={() => setPlatform(p)}
          >
            {p.toUpperCase()}
          </button>
        ))}
        <button
          type="button"
          style={visible ? DEMO_BTN_ACTIVE_STYLE : DEMO_BTN_STYLE}
          onClick={() => setVisible((v) => !v)}
        >
          visible: {String(visible)}
        </button>
      </div>
      <div style={{ background: 'rgba(0,0,0,0.55)', padding: '0.4rem' }}>
        <McInputLegend contained platform={platform} visible={visible} entries={SAMPLE_LEGEND_ENTRIES} />
      </div>
    </SolidThemeScope>
  );
}

function DemoPanel(): React.ReactElement {
  const [colorMode, setColorMode] = useState<SolidPanelColorMode>('workbench');
  return (
    <SolidThemeScope>
      <div style={DEMO_BAR_STYLE}>
        <span>colorMode ({PANEL_THEME_CHOICES.length} scopes):</span>
        <select
          style={DEMO_SELECT_STYLE}
          value={colorMode}
          onChange={(e) => setColorMode(e.target.value as SolidPanelColorMode)}
        >
          <option value="">(default .gameplay)</option>
          {PANEL_THEME_CHOICES.map((c) => (
            <option key={c} value={c}>
              {c}
            </option>
          ))}
        </select>
      </div>
      <McPanel colorMode={colorMode}>
        <McPanelText text={`mc-panel (${colorMode || 'default'})`} />
        <McPanelSpacing />
        <McPanelCloseButton />
        <McContainerSlots items={SAMPLE_ITEMS.slice(0, 5)} columns={5} />
      </McPanel>
    </SolidThemeScope>
  );
}

function DemoPanelSpacing(): React.ReactElement {
  return (
    <SolidThemeScope>
      <McPanel colorMode="dark">
        <McPanelText text="Above spacer" />
        <McPanelSpacing style={{ outline: '1px dashed #6cc349', width: '100%' }} />
        <McPanelText text="Below --panelSpacingSize spacer" />
      </McPanel>
    </SolidThemeScope>
  );
}

function DemoPanelText(): React.ReactElement {
  return (
    <SolidThemeScope>
      <div style={{ display: 'flex', gap: '0.8rem', flexWrap: 'wrap' }}>
        <McPanel>
          <McPanelText text="Light Panel Heading" />
        </McPanel>
        <McPanel colorMode="dark">
          <McPanelText text="Dark Panel Heading" />
        </McPanel>
        <McPanel colorMode="furnace">
          <McPanelText text="Furnace Panel" />
        </McPanel>
      </div>
    </SolidThemeScope>
  );
}

function DemoPanelCloseButton(): React.ReactElement {
  const [closedCount, setClosedCount] = useState(0);
  return (
    <SolidThemeScope>
      <McPanel colorMode="dark" style={{ minWidth: '20rem' }}>
        <McPanelText text={`Close clicks: ${closedCount}`} />
        <McPanelCloseButton onClose={() => setClosedCount((c) => c + 1)} />
        <McPanelSpacing />
      </McPanel>
    </SolidThemeScope>
  );
}

function DemoPanelDecoration(): React.ReactElement {
  const [mode, setMode] = useState<SolidPanelColorMode>('chest');
  return (
    <SolidThemeScope>
      <div style={DEMO_BAR_STYLE}>
        {(['chest', 'enderChest', 'copperChest', 'copperChestExposed', 'copperChestWeathered', 'copperChestOxidized'] as const).map(
          (m) => (
            <button
              key={m}
              type="button"
              style={mode === m ? DEMO_BTN_ACTIVE_STYLE : DEMO_BTN_STYLE}
              onClick={() => setMode(m)}
            >
              {m}
            </button>
          ),
        )}
      </div>
      <div style={{ paddingTop: '1.2rem' }}>
        <McPanel colorMode={mode} style={{ minWidth: '24rem' }}>
          <McPanelDecoration />
          <McPanelText text={`Chest Latch (${mode})`} />
          <McPanelSpacing />
          <McContainerSlots items={SAMPLE_ITEMS.slice(0, 6)} columns={6} />
        </McPanel>
      </div>
    </SolidThemeScope>
  );
}

function DemoInventory(): React.ReactElement {
  const [narrow, setNarrow] = useState(false);
  const invItems = useMemo(() => makeSlotRow(27), []);
  const hotbarItems = useMemo(() => SAMPLE_ITEMS.slice(0, 9), []);
  return (
    <SolidThemeScope>
      <div style={DEMO_BAR_STYLE}>
        <button
          type="button"
          style={narrow ? DEMO_BTN_ACTIVE_STYLE : DEMO_BTN_STYLE}
          onClick={() => setNarrow((v) => !v)}
        >
          isNarrowScreen (hide integrated hotbar): {String(narrow)}
        </button>
      </div>
      <McInventory
        inventoryItems={invItems}
        hotbarItems={hotbarItems}
        isNarrowScreen={narrow}
      />
    </SolidThemeScope>
  );
}

function DemoRecipeBookToggle(): React.ReactElement {
  const [open, setOpen] = useState(false);
  const [variant, setVariant] = useState<'crafting-table' | 'inventory'>('crafting-table');
  const [detached, setDetached] = useState(false);
  return (
    <SolidThemeScope>
      <div style={DEMO_BAR_STYLE}>
        <button
          type="button"
          style={open ? DEMO_BTN_ACTIVE_STYLE : DEMO_BTN_STYLE}
          onClick={() => setOpen((v) => !v)}
        >
          Open: {String(open)}
        </button>
        {(['crafting-table', 'inventory'] as const).map((v) => (
          <button
            key={v}
            type="button"
            style={variant === v ? DEMO_BTN_ACTIVE_STYLE : DEMO_BTN_STYLE}
            onClick={() => setVariant(v)}
          >
            {v}
          </button>
        ))}
        <button
          type="button"
          style={detached ? DEMO_BTN_ACTIVE_STYLE : DEMO_BTN_STYLE}
          onClick={() => setDetached((v) => !v)}
        >
          detached: {String(detached)}
        </button>
      </div>
      <div style={{ padding: '1rem', display: 'inline-flex', background: '#242425' }}>
        <McRecipeBookOpenCloseToggle
          positioned={false}
          variant={variant}
          detached={detached}
          checked={open}
          onChange={setOpen}
        />
      </div>
    </SolidThemeScope>
  );
}

function DemoInventoryCrafting(): React.ReactElement {
  const [rbOpen, setRbOpen] = useState(false);
  return (
    <SolidThemeScope colorMode="dark">
      <McPanel colorMode="dark">
        <McInventoryCrafting
          positioned={false}
          inputItems={[SAMPLE_ITEMS[9], SAMPLE_ITEMS[5], undefined, SAMPLE_ITEMS[9]]}
          outputItem={SAMPLE_ITEMS[0]}
          recipeBookOpen={rbOpen}
          onToggleRecipeBook={setRbOpen}
        />
      </McPanel>
    </SolidThemeScope>
  );
}

function DemoInventoryEquipment(): React.ReactElement {
  const [equipped, setEquipped] = useState(false);
  return (
    <SolidThemeScope colorMode="dark">
      <div style={DEMO_BAR_STYLE}>
        <button
          type="button"
          style={equipped ? DEMO_BTN_ACTIVE_STYLE : DEMO_BTN_STYLE}
          onClick={() => setEquipped((v) => !v)}
        >
          Armor Equipped: {String(equipped)}
        </button>
      </div>
      <McPanel colorMode="dark">
        <McInventoryEquipment
          positioned={false}
          items={
            equipped
              ? [
                  { iconUrl: itemIcon('diamond_helmet') },
                  { iconUrl: itemIcon('diamond_chestplate') },
                  { iconUrl: itemIcon('diamond_leggings') },
                  { iconUrl: itemIcon('diamond_boots') },
                ]
              : []
          }
        />
      </McPanel>
    </SolidThemeScope>
  );
}

function DemoInventoryOffhandSlot(): React.ReactElement {
  const [equipped, setEquipped] = useState(false);
  return (
    <SolidThemeScope colorMode="dark">
      <div style={DEMO_BAR_STYLE}>
        <button
          type="button"
          style={equipped ? DEMO_BTN_ACTIVE_STYLE : DEMO_BTN_STYLE}
          onClick={() => setEquipped((v) => !v)}
        >
          Totem in Offhand: {String(equipped)}
        </button>
      </div>
      <McPanel colorMode="dark">
        <McInventoryOffhandSlot
          positioned={false}
          item={equipped ? { iconUrl: itemIcon('totem') } : undefined}
        />
      </McPanel>
    </SolidThemeScope>
  );
}

function DemoLabel(): React.ReactElement {
  return (
    <SolidThemeScope>
      <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.8rem' }}>
        <McLabel text="Default Label" />
        <McLabel text="Enchantment Cost: 7" sentiment="positive" />
        <McLabel text="Too Expensive!" sentiment="negative" />
      </div>
    </SolidThemeScope>
  );
}

function DemoLayout(): React.ReactElement {
  const [narrow, setNarrow] = useState(false);
  const [largeSlots, setLargeSlots] = useState(false);
  const [sidePanel, setSidePanel] = useState(false);
  const hotbar = useMemo(() => SAMPLE_ITEMS.slice(0, 9), []);
  return (
    <SolidThemeScope>
      <div style={DEMO_BAR_STYLE}>
        <button
          type="button"
          style={narrow ? DEMO_BTN_ACTIVE_STYLE : DEMO_BTN_STYLE}
          onClick={() => setNarrow((v) => !v)}
        >
          sideBySide (narrow): {String(narrow)}
        </button>
        <button
          type="button"
          style={sidePanel ? DEMO_BTN_ACTIVE_STYLE : DEMO_BTN_STYLE}
          onClick={() => setSidePanel((v) => !v)}
        >
          sidePanel: {String(sidePanel)}
        </button>
        <button
          type="button"
          style={largeSlots ? DEMO_BTN_ACTIVE_STYLE : DEMO_BTN_STYLE}
          onClick={() => setLargeSlots((v) => !v)}
        >
          hasLargeSlots: {String(largeSlots)}
        </button>
      </div>
      <McLayout
        contained
        isNarrowScreen={narrow}
        sidePanel={sidePanel}
        hasLargeSlots={largeSlots}
        style={{ minHeight: '22rem', paddingBottom: narrow ? '5.4rem' : '0.8rem' }}
        sidePanelSlot={
          <McPanel colorMode="dark">
            <McPanelText text="Side Panel" />
            <McPanelSpacing />
            <McContainerSlots items={SAMPLE_ITEMS.slice(0, 4)} columns={2} />
          </McPanel>
        }
        inventorySlot={
          <McPanel>
            <McPanelText text="Inventory" />
            <McPanelSpacing />
            <McContainerSlots items={SAMPLE_ITEMS.slice(0, 9)} columns={9} />
          </McPanel>
        }
        detachedRecipeBookToggle={<McRecipeBookOpenCloseToggle detached />}
        detachedHotbar={<SolidHotbar detached items={hotbar} />}
      >
        <McPanel colorMode="barrel">
          <McPanelText text="Barrel" />
          <McPanelSpacing />
          <McContainerSlots items={SAMPLE_ITEMS.slice(0, 9)} columns={9} />
        </McPanel>
      </McLayout>
    </SolidThemeScope>
  );
}

function DemoLoomPatterns(): React.ReactElement {
  const [selected, setSelected] = useState<number>(1);
  return (
    <SolidThemeScope colorMode="dark">
      <div style={DEMO_BAR_STYLE}>
        <span>Selected pattern: {SAMPLE_LOOM_PATTERNS[selected]?.name}</span>
      </div>
      <McPanel colorMode="dark">
        <McLoomPatterns
          patterns={SAMPLE_LOOM_PATTERNS}
          selectedIndex={selected}
          onSelectPattern={(idx) => setSelected(idx)}
        />
      </McPanel>
    </SolidThemeScope>
  );
}

function DemoPaperdoll(): React.ReactElement {
  return (
    <SolidThemeScope colorMode="dark">
      <McPanel colorMode="dark">
        <McPaperdoll positioned={false} skinKey="player" />
      </McPanel>
    </SolidThemeScope>
  );
}

function DemoCraftableToggle(): React.ReactElement {
  const [checked, setChecked] = useState(false);
  return (
    <SolidThemeScope colorMode="recipeBook">
      <div style={DEMO_BAR_STYLE}>
        <span>Craftable Only: {checked ? 'ON' : 'OFF'}</span>
      </div>
      <McPanel colorMode="recipeBook">
        <McRecipeBookCraftableToggle checked={checked} onChange={setChecked} />
      </McPanel>
    </SolidThemeScope>
  );
}

function DemoRecipeBookSearch(): React.ReactElement {
  const [q, setQ] = useState('');
  return (
    <SolidThemeScope colorMode="recipeBook">
      <McPanel colorMode="recipeBook" style={{ width: '24rem' }}>
        <McRecipeBookSearch value={q} onInput={setQ} />
      </McPanel>
    </SolidThemeScope>
  );
}

function DemoRecipeBookTabs(): React.ReactElement {
  const [tab, setTab] = useState<SolidRecipeBookTabId>(SolidRecipeBookTabId.RecipeSearch);
  const [vertical, setVertical] = useState(false);
  return (
    <SolidThemeScope colorMode="recipeBook">
      <div style={DEMO_BAR_STYLE}>
        <button
          type="button"
          style={vertical ? DEMO_BTN_ACTIVE_STYLE : DEMO_BTN_STYLE}
          onClick={() => setVertical((v) => !v)}
        >
          Orientation: {vertical ? 'vertical (narrow)' : 'horizontal (wide)'}
        </button>
      </div>
      <McRecipeBookTabs
        standalone
        vertical={vertical}
        tabs={DEFAULT_RECIPE_BOOK_TABS}
        selectedTab={tab}
        onSelectTab={(t) => setTab(t.id)}
      />
    </SolidThemeScope>
  );
}

function DemoScrollable(): React.ReactElement {
  const [mode, setMode] = useState<SolidScrollbarMode>('mouse');
  const [areaText, setAreaText] = useState('top=0');
  const items = useMemo(() => makeSlotRow(45), []);
  return (
    <SolidThemeScope colorMode="dark">
      <div style={DEMO_BAR_STYLE}>
        {(['mouse', 'touch'] as const).map((m) => (
          <button
            key={m}
            type="button"
            style={mode === m ? DEMO_BTN_ACTIVE_STYLE : DEMO_BTN_STYLE}
            onClick={() => setMode(m)}
          >
            {m === 'mouse' ? 'PC Track' : 'Touch Bar'}
          </button>
        ))}
        <span>{areaText}</span>
      </div>
      <McPanel colorMode="dark" style={{ height: '14rem' }}>
        <McScrollable
          scrollbarMode={mode}
          onVisibleAreaChange={(a) => setAreaText(`top=${Math.round(a.top)}px h=${Math.round(a.height)}px`)}
        >
          <McContainerSlots items={items} columns={5} />
        </McScrollable>
      </McPanel>
    </SolidThemeScope>
  );
}

function DemoVirtualContainer(): React.ReactElement {
  const items = useMemo(() => makeSlotRow(120), []);
  const [area, setArea] = useState({ top: 0, height: 152 });
  const [rowsInfo, setRowsInfo] = useState('rows 0..4');
  return (
    <SolidThemeScope colorMode="recipeBook">
      <div style={DEMO_BAR_STYLE}>
        <span>120 virtual slots | {rowsInfo}</span>
      </div>
      <McPanel colorMode="recipeBook" style={{ height: '16rem' }}>
        <McScrollable onVisibleAreaChange={setArea}>
          <McVirtualContainer
            container="recipeBookContainerItemsModel"
            items={items}
            columns={5}
            slotCount={items.length}
            scrollViewTop={area.top}
            scrollViewHeight={area.height}
            onVisibleRowsChange={(r) =>
              setRowsInfo(`firstRow=${r.firstRow} count=${r.rowCount} (cols=${r.columns})`)
            }
          />
        </McScrollable>
      </McPanel>
    </SolidThemeScope>
  );
}

function DemoRecipeBook(): React.ReactElement {
  const [narrow, setNarrow] = useState(false);
  const recipes = useMemo(
    () =>
      Array.from({ length: 45 }, (_, i) => ({
        ...SAMPLE_ITEMS[i % SAMPLE_ITEMS.length],
        isDisabled: i % 3 === 2,
      })),
    [],
  );
  return (
    <SolidThemeScope>
      <div style={DEMO_BAR_STYLE}>
        <button
          type="button"
          style={narrow ? DEMO_BTN_ACTIVE_STYLE : DEMO_BTN_STYLE}
          onClick={() => setNarrow((v) => !v)}
        >
          isNarrowScreen (vertical tabs): {String(narrow)}
        </button>
      </div>
      <div style={{ paddingTop: narrow ? '0.4rem' : '3.8rem', paddingLeft: narrow ? '3.8rem' : '0.4rem' }}>
        <McRecipeBook
          open
          isNarrowScreen={narrow}
          items={recipes}
          columns={5}
          visibleHeight="17rem"
        />
      </div>
    </SolidThemeScope>
  );
}

function DemoFloatingFocusIndicator(): React.ReactElement {
  const stageRef = useRef<HTMLDivElement | null>(null);
  const slotRefs = useRef<(HTMLElement | null)[]>([]);
  const [activeIdx, setActiveIdx] = useState(0);
  const [rect, setRect] = useState<SolidFloatingFocusRect | null>(null);

  const focusSlot = useCallback((idx: number) => {
    setActiveIdx(idx);
    const stage = stageRef.current;
    const target = slotRefs.current[idx];
    if (!stage || !target) return;
    const sr = stage.getBoundingClientRect();
    const tr = target.getBoundingClientRect();
    setRect({
      left: tr.left - sr.left,
      top: tr.top - sr.top,
      width: tr.width,
      height: tr.height,
    });
  }, []);

  return (
    <SolidThemeScope>
      <div style={DEMO_BAR_STYLE}>
        <span>Click any slot to animate 80ms floating focus indicator (slot #{activeIdx + 1})</span>
      </div>
      <div
        ref={stageRef}
        style={{ position: 'relative', display: 'inline-flex', gap: '0.6rem', padding: '0.8rem', background: '#242425' }}
      >
        {SAMPLE_ITEMS.slice(0, 5).map((item, idx) => (
          <McContainerSlot
            key={idx}
            positioned={false}
            item={item}
            focused={activeIdx === idx}
            hostRef={(el) => {
              slotRefs.current[idx] = el;
              if (idx === 0 && !rect && el && stageRef.current) {
                const sr = stageRef.current.getBoundingClientRect();
                const tr = el.getBoundingClientRect();
                setRect({
                  left: tr.left - sr.left,
                  top: tr.top - sr.top,
                  width: tr.width,
                  height: tr.height,
                });
              }
            }}
            onClick={() => focusSlot(idx)}
          />
        ))}
        <SolidFloatingFocusIndicator contained visible rect={rect} />
      </div>
    </SolidThemeScope>
  );
}

function DemoBundleTooltip(): React.ReactElement {
  const [dye, setDye] = useState<SolidBundleColorMode>('purple');
  const [selectedSlot, setSelectedSlot] = useState(0);
  const [stateMode, setStateMode] = useState<'normal' | 'full' | 'empty'>('normal');
  return (
    <SolidThemeScope>
      <div style={DEMO_BAR_STYLE}>
        <span>Dye (16 + default):</span>
        <select
          style={DEMO_SELECT_STYLE}
          value={dye}
          onChange={(e) => setDye(e.target.value as SolidBundleColorMode)}
        >
          {SOLID_BUNDLE_COLOR_MODES.map((m) => (
            <option key={m || 'default'} value={m}>
              {m || 'default (leather)'}
            </option>
          ))}
        </select>
        {(['normal', 'full', 'empty'] as const).map((st) => (
          <button
            key={st}
            type="button"
            style={stateMode === st ? DEMO_BTN_ACTIVE_STYLE : DEMO_BTN_STYLE}
            onClick={() => setStateMode(st)}
          >
            {st}
          </button>
        ))}
      </div>
      <SolidBundleTooltip
        contained
        colorMode={dye}
        name={dye ? `${dye} Bundle` : 'Bundle'}
        items={stateMode === 'empty' ? [] : SAMPLE_BUNDLE_ITEMS}
        hiddenAmount={stateMode === 'full' ? 5 : 0}
        selectedSlot={selectedSlot}
        isEmpty={stateMode === 'empty'}
        isFull={stateMode === 'full'}
        fillWidth={stateMode === 'empty' ? '0%' : stateMode === 'full' ? '100%' : '62%'}
        fillLabel={stateMode === 'empty' ? 'Empty' : stateMode === 'full' ? 'Full' : '40 / 64'}
        onSelectSlot={setSelectedSlot}
      />
    </SolidThemeScope>
  );
}

function DemoSplitAmountSelector(): React.ReactElement {
  const [amount, setAmount] = useState(32);
  const max = 64;
  return (
    <SolidThemeScope>
      <div style={DEMO_BAR_STYLE}>
        <label style={{ display: 'inline-flex', alignItems: 'center', gap: 6 }}>
          Split Amount ({amount}/{max}):
          <input
            type="range"
            min={1}
            max={max}
            value={amount}
            onChange={(e) => setAmount(Number(e.target.value))}
          />
        </label>
      </div>
      <SolidSplitAmountSelector
        contained
        amount={amount}
        fillWidth={`${Math.round((amount / max) * 100)}%`}
      />
    </SolidThemeScope>
  );
}

function DemoGameplayTooltip(): React.ReactElement {
  const [preset, setPreset] = useState<'sword' | 'trims' | 'obfuscated'>('sword');
  const texts: Readonly<Record<'sword' | 'trims' | 'obfuscated', string>> = {
    sword:
      '§bDiamond Sword\n§7Sharpness V\n§7Unbreaking III\n§7Mending\n§9+10 Attack Damage',
    trims:
      '§dNetherite Chestplate\n§7Upgrade:\n §pGold Material\n §sDiamond Trim\n §uAmethyst Accents',
    obfuscated: '§eAncient Relic\n§7Runes: §kSECRET§r §aDeciphered!',
  };
  return (
    <SolidThemeScope>
      <div style={DEMO_BAR_STYLE}>
        {(['sword', 'trims', 'obfuscated'] as const).map((k) => (
          <button
            key={k}
            type="button"
            style={preset === k ? DEMO_BTN_ACTIVE_STYLE : DEMO_BTN_STYLE}
            onClick={() => setPreset(k)}
          >
            {k}
          </button>
        ))}
      </div>
      <SolidGameplayTooltip contained delayMs={0} text={texts[preset]} />
    </SolidThemeScope>
  );
}

function DemoScrollbarTrack(): React.ReactElement {
  const mouseViewRef = useRef<HTMLDivElement | null>(null);
  const mouseContentRef = useRef<HTMLDivElement | null>(null);
  const touchViewRef = useRef<HTMLDivElement | null>(null);
  const touchContentRef = useRef<HTMLDivElement | null>(null);

  const rows = Array.from({ length: 14 }, (_, i) => `Row ${i + 1} — Scrollable Item`);

  return (
    <SolidThemeScope colorMode="dark">
      <div style={{ display: 'flex', gap: '1.6rem', flexWrap: 'wrap' }}>
        <div>
          <div style={{ fontSize: 11, marginBottom: 4, color: '#a0e081' }}>PC Mouse Track (9-slice draggable)</div>
          <div style={{ display: 'flex', height: '12rem', background: '#1e1e1f', padding: '0.4rem' }}>
            <div
              ref={mouseViewRef}
              style={{ width: '15rem', height: '100%', overflowY: 'scroll', scrollbarWidth: 'none' }}
            >
              <div ref={mouseContentRef}>
                {rows.map((r) => (
                  <div key={r} style={{ padding: '0.3rem 0.4rem', fontSize: 11, borderBottom: '1px solid #313233' }}>
                    {r}
                  </div>
                ))}
              </div>
            </div>
            <SolidScrollbarTrackHost viewRef={mouseViewRef} contentRef={mouseContentRef} mode="mouse" />
          </div>
        </div>
        <div>
          <div style={{ fontSize: 11, marginBottom: 4, color: '#8cb3ff' }}>Mobile Touch Bar (slim auto-fade)</div>
          <div style={{ display: 'flex', height: '12rem', background: '#1e1e1f', padding: '0.4rem' }}>
            <div
              ref={touchViewRef}
              style={{ width: '15rem', height: '100%', overflowY: 'scroll', scrollbarWidth: 'none' }}
            >
              <div ref={touchContentRef}>
                {rows.map((r) => (
                  <div key={r} style={{ padding: '0.3rem 0.4rem', fontSize: 11, borderBottom: '1px solid #313233' }}>
                    {r}
                  </div>
                ))}
              </div>
            </div>
            <SolidScrollbarTrackHost viewRef={touchViewRef} contentRef={touchContentRef} mode="touch" />
          </div>
        </div>
      </div>
    </SolidThemeScope>
  );
}

function DemoScrollableGrid(): React.ReactElement {
  const [scrollable, setScrollable] = useState(true);
  const items = useMemo(() => makeSlotRow(45), []);
  return (
    <SolidThemeScope colorMode="barrel">
      <div style={DEMO_BAR_STYLE}>
        <button
          type="button"
          style={scrollable ? DEMO_BTN_ACTIVE_STYLE : DEMO_BTN_STYLE}
          onClick={() => setScrollable((v) => !v)}
        >
          isScrollable: {String(scrollable)}
        </button>
      </div>
      <McPanel colorMode="barrel">
        <SolidScrollableGrid
          isScrollable={scrollable}
          visibleHeight={scrollable ? 'calc(var(--containerItemHeight) * 3)' : undefined}
        >
          <McContainerSlots items={items} columns={9} />
        </SolidScrollableGrid>
      </McPanel>
    </SolidThemeScope>
  );
}

function DemoHotbar(): React.ReactElement {
  const [detached, setDetached] = useState(false);
  const items = useMemo(() => SAMPLE_ITEMS.slice(0, 9), []);
  return (
    <SolidThemeScope>
      <div style={DEMO_BAR_STYLE}>
        <button
          type="button"
          style={detached ? DEMO_BTN_ACTIVE_STYLE : DEMO_BTN_STYLE}
          onClick={() => setDetached((v) => !v)}
        >
          Mode: {detached ? 'detached (.hotbar.detached)' : 'integrated'}
        </button>
      </div>
      <SolidHotbar detached={detached} items={items} />
    </SolidThemeScope>
  );
}

/* ==================== Complete 42 / 42 SOLID_GALLERY_ITEMS Registry ==================== */

export const SOLID_GALLERY_ITEMS: readonly T1GallerySpec[] = [
  {
    id: 'gameplay_solid.mc_primitive_button',
    name: 'mc-primitive-button',
    layer: 'gameplay_solid',
    category: 'primitives',
    description: 'Shadow DOM (module 70835) 9-slice button driven by --mcPrimitiveButton* tokens.',
    variants: ['default (9-slice --mcPrimitiveButton*)'],
    states: ['default', 'hover', 'active/pressed', 'focused', 'disabled'],
    render: () => <DemoPrimitiveButton />,
  },
  {
    id: 'gameplay_solid.mc_primitive_image',
    name: 'mc-primitive-image',
    layer: 'gameplay_solid',
    category: 'primitives',
    description: 'Shadow DOM (module 22497) unsliced <img> or 9-slice border-image <div> with slice & scale.',
    variants: ['unsliced (<img>)', '9-slice (<div> border-image with slice & scale)'],
    states: ['default'],
    render: () => <DemoPrimitiveImage />,
  },
  {
    id: 'gameplay_solid.mc_primitive_input_checkbox',
    name: 'mc-primitive-input-checkbox',
    layer: 'gameplay_solid',
    category: 'primitives',
    description: 'Shadow DOM (module 71103) 2.4rem pixelated checkbox with official checkWhite/checkGrey sprites.',
    variants: ['2.4rem x 2.4rem pixelated checkbox'],
    states: ['unchecked', 'checked', 'hover', 'focused', 'disabled'],
    render: () => <DemoPrimitiveCheckbox />,
  },
  {
    id: 'gameplay_solid.mc_primitive_input_text',
    name: 'mc-primitive-input-text',
    layer: 'gameplay_solid',
    category: 'primitives',
    description: 'Shadow DOM (module 86563) 9-slice text input with optional search icon & maxlength clamping.',
    variants: ['default', "icon='search' (with --iconsSearch*)"],
    states: ['default', 'hovered', 'focused', 'filled', 'disabled'],
    render: () => <DemoPrimitiveInputText />,
  },
  {
    id: 'gameplay_solid.mc_anvil_name_input',
    name: 'mc-anvil-name-input',
    layer: 'gameplay_solid',
    category: 'block_actors',
    description: 'Shadow DOM (module 61785) 9-slot-wide anvil rename input wrapping mc-primitive-input-text.',
    variants: ['9-slot-wide anvil rename input wrapping mc-primitive-input-text'],
    states: ['enabled (anvilModel.hasInputItem)', 'disabled'],
    render: () => <DemoAnvilNameInput />,
  },
  {
    id: 'gameplay_solid.mc_container_slots',
    name: 'mc-container-slots',
    layer: 'gameplay_solid',
    category: 'containers_and_slots',
    description: 'Shadow DOM (module 56141) multi-column item slot grid supporting .largerTouchAreas.',
    variants: ['scrollable or fixed slot grid'],
    states: ['scrollable', 'non-scrollable', 'focus-hidden'],
    render: () => <DemoContainerSlots />,
  },
  {
    id: 'gameplay_solid.mc_container',
    name: 'mc-container',
    layer: 'gameplay_solid',
    category: 'containers_and_slots',
    description: 'Container context wrapper composing SolidScrollableGrid + mc-container-slots.',
    variants: ['container context wrapper'],
    states: ['default'],
    render: () => <DemoContainer />,
  },
  {
    id: 'gameplay_solid.mc_container_slot',
    name: 'mc-container-slot',
    layer: 'gameplay_solid',
    category: 'containers_and_slots',
    description: 'Shadow DOM (modules 83984+56141) positioned slot with isolation:isolate decoration stacking.',
    variants: ['input', 'output', 'hotbar', 'slot-decoration children'],
    states: ['default', 'hovered', 'focused', 'selected', 'disabled', 'ghost', 'touchSelected', 'bundleOpen'],
    render: () => <DemoContainerSlot />,
  },
  {
    id: 'gameplay_solid.mc_container_cursor',
    name: 'mc-container-cursor',
    layer: 'gameplay_solid',
    category: 'containers_and_slots',
    description: 'Shadow DOM (module 56141) floating held-item cursor centered at (-50%, -50%).',
    variants: ['floating held item following pointer/gamepad'],
    states: ['hidden', 'visible'],
    render: () => <DemoContainerCursor />,
  },
  {
    id: 'gameplay_solid.mc_focus_grid',
    name: 'mc-focus-grid',
    layer: 'gameplay_solid',
    category: 'layout_and_focus',
    description: 'Shadow DOM (module 17961) 2D gamepad/keyboard focus navigation grid with flex <slot>.',
    variants: ['2D gamepad focus navigation grid'],
    states: ['default'],
    render: () => <DemoFocusGrid />,
  },
  {
    id: 'gameplay_solid.mc_container_fixed_grid',
    name: 'mc-container-fixed-grid',
    layer: 'gameplay_solid',
    category: 'containers_and_slots',
    description: 'Shadow DOM (module 65145) fixed-coordinate block actor slot grid (rows x columns).',
    variants: ['fixed-coordinate block actor slot grid'],
    states: ['default'],
    render: () => <DemoContainerFixedGrid />,
  },
  {
    id: 'gameplay_solid.mc_container_icon',
    name: 'mc-container-icon',
    layer: 'gameplay_solid',
    category: 'decorations_and_progress',
    description: 'Shadow DOM (modules 83984+33969) arrow, plus, and disabled-cross container glyph.',
    variants: ['arrow', 'plus', 'disabled-cross'],
    states: ['visible', 'hidden (data-bind-if)'],
    render: () => <DemoContainerIcon />,
  },
  {
    id: 'gameplay_solid.mc_container_slot_icon_decoration',
    name: 'mc-container-slot-icon-decoration',
    layer: 'gameplay_solid',
    category: 'decorations_and_progress',
    description: 'Shadow DOM (module 91963) empty-slot hint silhouettes (armor, shield, loom banner/dye/pattern).',
    variants: ['helmet', 'chestplate', 'leggings', 'boots', 'shield', 'banner', 'dye', 'pattern', 'custom (--slotIcon*)'],
    states: ['visible', 'hidden'],
    render: () => <DemoSlotIconDecoration />,
  },
  {
    id: 'gameplay_solid.mc_container_slot_progress_decoration',
    name: 'mc-container-slot-progress-decoration',
    layer: 'gameplay_solid',
    category: 'decorations_and_progress',
    description: 'Light DOM 99ms paused clip-path progress (radial smelt ring + linear-decay fuel flame, desktop & .pocket).',
    variants: ['radial (furnace/smoker/blastFurnace flame)', 'linear-decay (smelt arrow/decay bar)'],
    states: ['idle (progress==0)', 'active (progress!=0)', 'populated'],
    render: () => <DemoSlotProgressDecoration />,
  },
  {
    id: 'gameplay_solid.mc_input_legend',
    name: 'mc-input-legend',
    layer: 'gameplay_solid',
    category: 'navigation_and_hints',
    description: 'Shadow DOM (module 80420 + 24 dynamic glyph rules) multi-platform Xbox/PS4/PS5/Switch hint bar.',
    variants: ['gamepad button glyph hints bar'],
    states: ['visible (gamepad)', 'hidden (!isFocusInputGamepad)'],
    render: () => <DemoInputLegend />,
  },
  {
    id: 'gameplay_solid.mc_panel',
    name: 'mc-panel',
    layer: 'gameplay_solid',
    category: 'panels_and_layout',
    description: 'Shadow DOM (module 84776) 9-slice panel supporting all 57 .gameplay theme scopes.',
    variants: ['9-slice themed container panel (color-mode: dark, furnace, smoker, blastFurnace, workbench, anvil*, chest, copperChest*, enderChest, barrel, shulkerBox*, recipeBook, modalForm)'],
    states: ['default'],
    render: () => <DemoPanel />,
  },
  {
    id: 'gameplay_solid.mc_panel_spacing',
    name: 'mc-panel-spacing',
    layer: 'gameplay_solid',
    category: 'panels_and_layout',
    description: 'Shadow DOM (module 77132) --panelSpacingSize flex spacer.',
    variants: ['--panelSpacingSize spacer'],
    states: ['default'],
    render: () => <DemoPanelSpacing />,
  },
  {
    id: 'gameplay_solid.mc_panel_text',
    name: 'mc-panel-text',
    layer: 'gameplay_solid',
    category: 'panels_and_layout',
    description: 'Shadow DOM (module 14124) themed panel title/body typography with -0.2rem baseline hack.',
    variants: ['themed panel title/body text'],
    states: ['default'],
    render: () => <DemoPanelText />,
  },
  {
    id: 'gameplay_solid.mc_inventory',
    name: 'mc-inventory',
    layer: 'gameplay_solid',
    category: 'inventory',
    description: 'Shadow DOM (module 52834) player inventory panel + integrated/narrow-hidden hotbar.',
    variants: ['player inventory panel + integrated/detached hotbar'],
    states: ['wide (integrated hotbar)', 'narrow (detached hotbar)', 'replaced by recipe book'],
    render: () => <DemoInventory />,
  },
  {
    id: 'gameplay_solid.mc_recipebook_open_close_toggle',
    name: 'mc-recipebook-open-close-toggle',
    layer: 'gameplay_solid',
    category: 'recipe_book',
    description: 'Shadow DOM (modules 83984+96140) 12-frame animated recipe book toggle sprite (50ms/frame).',
    variants: ['crafting-table', 'inventory', 'detached (beside hotbar)'],
    states: ['closed', 'open', 'hovered', 'focused'],
    render: () => <DemoRecipeBookToggle />,
  },
  {
    id: 'gameplay_solid.mc_inventory_crafting',
    name: 'mc-inventory-crafting',
    layer: 'gameplay_solid',
    category: 'inventory',
    description: 'Shadow DOM (modules 83984+71315) 2x2 player crafting grid + toggle + arrow + output slot.',
    variants: ['2x2 player crafting grid + arrow + output + recipe book toggle'],
    states: ['default'],
    render: () => <DemoInventoryCrafting />,
  },
  {
    id: 'gameplay_solid.mc_inventory_equipment',
    name: 'mc-inventory-equipment',
    layer: 'gameplay_solid',
    category: 'inventory',
    description: 'Light DOM 4-slot vertical armor column with helmet/chestplate/leggings/boots decorations.',
    variants: ['4-slot vertical armor column (helmet, chestplate, leggings, boots)'],
    states: ['default'],
    render: () => <DemoInventoryEquipment />,
  },
  {
    id: 'gameplay_solid.mc_inventory_offhand_slot',
    name: 'mc-inventory-offhand-slot',
    layer: 'gameplay_solid',
    category: 'inventory',
    description: 'Light DOM single offhand container slot with shield silhouette decoration.',
    variants: ['single offhand slot with shield decoration'],
    states: ['default'],
    render: () => <DemoInventoryOffhandSlot />,
  },
  {
    id: 'gameplay_solid.mc_label',
    name: 'mc-label',
    layer: 'gameplay_solid',
    category: 'panels_and_layout',
    description: 'Shadow DOM (module 14776) 9-slice label pill with default/positive/negative sentiment tokens.',
    variants: ['default (--labelBorder*)', 'positive (--typographySentimentPositiveColor)', 'negative (--typographySentimentNegativeColor)'],
    states: ['default', 'positive', 'negative'],
    render: () => <DemoLabel />,
  },
  {
    id: 'gameplay_solid.mc_layout',
    name: 'mc-layout',
    layer: 'gameplay_solid',
    category: 'panels_and_layout',
    description: 'Shadow DOM (module 65392) safe-zone shell hosting blockActor, inventory, recipe-book, side-panel & detached hotbar.',
    variants: ['safeZone viewport shell hosting blockActor, inventory, recipe-book, side-panel, detachedHotbarArea, cursor'],
    states: ['default', 'sideBySide (narrow)', 'withRecipeBook', 'inventoryReplaced', 'sidePanel'],
    render: () => <DemoLayout />,
  },
  {
    id: 'gameplay_solid.mc_loom_patterns',
    name: 'mc-loom-patterns',
    layer: 'gameplay_solid',
    category: 'block_actors',
    description: 'Shadow DOM (module 40777) 6-column selectable loom banner pattern grid.',
    variants: ['scrollable loom banner pattern grid'],
    states: ['default', 'selected', 'hovered', 'focused'],
    render: () => <DemoLoomPatterns />,
  },
  {
    id: 'gameplay_solid.mc_panel_close_button',
    name: 'mc-panel-close-button',
    layer: 'gameplay_solid',
    category: 'panels_and_layout',
    description: 'Shadow DOM (module 41584) top-right panel close "x" button.',
    variants: ['top-right X close button'],
    states: ['default', 'hovered', 'pressed'],
    render: () => <DemoPanelCloseButton />,
  },
  {
    id: 'gameplay_solid.mc_panel_decoration',
    name: 'mc-panel-decoration',
    layer: 'gameplay_solid',
    category: 'panels_and_layout',
    description: 'Shadow DOM (module 52333) top latch decoration for chest, copper chest, and ender chest.',
    variants: ['panel top latch/trim decoration (chest/copper chest/ender chest)'],
    states: ['default'],
    render: () => <DemoPanelDecoration />,
  },
  {
    id: 'gameplay_solid.mc_paperdoll',
    name: 'mc-paperdoll',
    layer: 'gameplay_solid',
    category: 'inventory',
    description: 'Shadow DOM (modules 83984+43181) 3x4 slot area hosting live paperdoll:// player preview.',
    variants: ['live 3D rendered player paperdoll inside inventory (--containerPaperdoll*)'],
    states: ['default'],
    render: () => <DemoPaperdoll />,
  },
  {
    id: 'gameplay_solid.mc_recipebook_craftable_toggle',
    name: 'mc-recipebook-craftable-toggle',
    layer: 'gameplay_solid',
    category: 'recipe_book',
    description: 'Shadow DOM (module 15429) craftable-only filter latch with sliding icon & 9-slice frames.',
    variants: ['toggleable craftable-only filter latch'],
    states: ['unchecked (default)', 'checked (active)', 'hovered', 'focused'],
    render: () => <DemoCraftableToggle />,
  },
  {
    id: 'gameplay_solid.mc_recipebook_search',
    name: 'mc-recipebook-search',
    layer: 'gameplay_solid',
    category: 'recipe_book',
    description: 'Shadow DOM (module 25956) recipe book search input wrapper + panel spacing.',
    variants: ["recipe book search bar wrapping mc-primitive-input-text icon='search'"],
    states: ['default', 'focused'],
    render: () => <DemoRecipeBookSearch />,
  },
  {
    id: 'gameplay_solid.mc_recipebook_tabs',
    name: 'mc-recipebook-tabs',
    layer: 'gameplay_solid',
    category: 'recipe_book',
    description: 'Shadow DOM (module 64992) horizontal & vertical recipe category tab strip with 5 icons.',
    variants: ['horizontal tabs (wide)', 'vertical tabs (narrow screen)'],
    states: ['default', 'selected', 'hovered', 'focused'],
    render: () => <DemoRecipeBookTabs />,
  },
  {
    id: 'gameplay_solid.mc_scrollable',
    name: 'mc-scrollable',
    layer: 'gameplay_solid',
    category: 'scrolling',
    description: 'Shadow DOM (modules 18139+791) scroll viewport with 9-slice border and PC/touch scrollbar.',
    variants: ['shadow-DOM scroll viewport with 9-slice border & scrollbar track'],
    states: ['scrollable', 'non-scrollable'],
    render: () => <DemoScrollable />,
  },
  {
    id: 'gameplay_solid.mc_virtual_container',
    name: 'mc-virtual-container',
    layer: 'gameplay_solid',
    category: 'containers_and_slots',
    description: 'Shadow DOM (modules 56141+47259) windowed virtual slot grid with rowProbe measurement.',
    variants: ['virtualized recipe book slot grid with rowProbe'],
    states: ['scrolling'],
    render: () => <DemoVirtualContainer />,
  },
  {
    id: 'gameplay_solid.mc_recipebook',
    name: 'mc-recipebook',
    layer: 'gameplay_solid',
    category: 'recipe_book',
    description: 'Shadow DOM (module 25753) complete recipe book panel with tabs, filter toggle, search & virtual grid.',
    variants: ['complete recipe book panel (tabs + header + craftable toggle + search + scrollable virtual container)'],
    states: ['closed', 'open', 'parked'],
    render: () => <DemoRecipeBook />,
  },
  {
    id: 'gameplay_solid.floating_focus_indicator',
    name: 'SolidFloatingFocusIndicator (gs)',
    layer: 'gameplay_solid',
    category: 'overlays',
    description: 'Light DOM overlay tracking focused element bounds with exact 80ms ease-in-out transition.',
    variants: ['tracks focused custom element bounding rect via RAF'],
    states: ['visible (display:block)', 'hidden (display:none)'],
    render: () => <DemoFloatingFocusIndicator />,
  },
  {
    id: 'gameplay_solid.bundle_tooltip',
    name: 'SolidBundleTooltip (hs)',
    layer: 'gameplay_solid',
    category: 'overlays',
    description: 'Light DOM bundle tooltip supporting all 16 dye color modes, reverse slot grid & fullness bar.',
    variants: ['16 dye color modes via data-bind-mc-color-mode', 'RightStick gamepad slot navigation'],
    states: ['visible', 'empty', 'full', 'slot selected'],
    render: () => <DemoBundleTooltip />,
  },
  {
    id: 'gameplay_solid.split_amount_selector',
    name: 'SolidSplitAmountSelector (ys)',
    layer: 'gameplay_solid',
    category: 'overlays',
    description: 'Light DOM 10.8rem split-stack progress slider displaying fill width & split amount.',
    variants: ['bound to customSplitModel.fillWidth & customSplitModel.amount'],
    states: ['visible (opacity:1)', 'hidden (opacity:0)'],
    render: () => <DemoSplitAmountSelector />,
  },
  {
    id: 'gameplay_solid.gameplay_tooltip',
    name: 'SolidGameplayTooltip (Cs)',
    layer: 'gameplay_solid',
    category: 'overlays',
    description: 'Light DOM 400ms hover-delay tooltip with Bedrock 28-code § formatting engine.',
    variants: ['400ms hover delay, Minecraft § formatting code renderer'],
    states: ['visible', 'hidden'],
    render: () => <DemoGameplayTooltip />,
  },
  {
    id: 'gameplay_solid.internal_scrollbar_track',
    name: 'SolidScrollbarTrack (internal helper)',
    layer: 'gameplay_solid',
    category: 'scrolling',
    description: 'Shadow DOM (module 791) draggable PC mouse 9-slice scrollbar track vs slim auto-fading mobile touch bar.',
    variants: ['draggable vertical scrollbar track + thumb used by mc-container-slots, mc-scrollable, mc-virtual-container', 'mobile touch slim auto-fade indicator bar'],
    states: ['idle', 'dragging'],
    render: () => <DemoScrollbarTrack />,
  },
  {
    id: 'gameplay_solid.internal_scrollable_grid',
    name: 'SolidScrollableGrid (internal helper)',
    layer: 'gameplay_solid',
    category: 'scrolling',
    description: 'Shadow DOM (modules 3894+791) scrollable container slot grid wrapper with inset border overlay.',
    variants: ['scrollable container slot grid wrapper with inset border + SolidScrollbarTrack'],
    states: ['scrollable', 'non-scrollable'],
    render: () => <DemoScrollableGrid />,
  },
  {
    id: 'gameplay_solid.internal_hotbar',
    name: 'SolidHotbar (Ga internal helper)',
    layer: 'gameplay_solid',
    category: 'inventory',
    description: 'Shadow DOM (module 26239) integrated & detached 9-slice hotbar overriding --containerItemHotbar* tokens.',
    variants: ['integrated', 'detached (.hotbar.detached with 9-slice --containerDetachedHotbar*)'],
    states: ['default', 'detached'],
    render: () => <DemoHotbar />,
  },
];
