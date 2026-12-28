import React, { useRef, useState } from 'react';
import type { InputMethod } from '../../core/input';
import type { SemanticRole } from '../../core/theme';
import {
  Accordion,
  AdaptiveScrollbar,
  Card,
  DescriptionList,
  DetailedCard,
  GridList,
  HeroMediaCard,
  ListItem,
  MarketplaceContentCard,
  MouseScrollbar,
  ResponsiveShelf,
  ScrollView,
  ScrollableList,
  SectionHeader,
  SectionList,
  SemanticListItem,
  SettingsSectionHeader,
  SwitchAccordion,
  TitledSectionHeader,
  TouchScrollbar,
  VirtualGridList,
  VirtualList,
  WorldCard,
  WorldListItem,
  type ListItemVisualState,
  type MarketplaceItemData,
  type ResponsiveShelfVariant,
  type SectionListGroup,
} from './containers';
import {
  Banner,
  Bubble,
  CountBadge,
  EmptyStateMessage,
  InlineMessage,
  InputLegend,
  IntegratedLoadingPane,
  LoadingSpinner,
  PingIndicator,
  PlayerCountBadge,
  ProgressBar,
  ServerCapacityIndicator,
  Tag,
  TagList,
  TutorialBubble,
  type PingLevel,
  type TutorialBubbleHandleLocation,
} from './feedback';
import { OreActionButton, OreMaskIcon, normalizeInputMode, type InputModeLike } from './helpers';
import {
  ChatRail,
  FilterBar,
  ImageTabPane,
  NavigationBar,
  NavigationBarLayout,
  NineSliceTabBar,
  Pagination,
  SideMenu,
  Sidebar,
  TabBar,
  TitleBar,
  type PaginationCounterStyle,
} from './navigation';
import {
  AsyncProgressModal,
  ConfirmationRequestModal,
  Drawer,
  ErrorModal,
  Modal,
  ModalMenu,
  Overlay,
  PackDownloadProgressModal,
  ProfanityWarningModal,
  ProgressSpinnerModal,
  TexturePreloader,
  TooltipProvider,
  TooltipTrigger,
  TooltipZone,
  WideAnnouncementModal,
  type DrawerAnchor,
  type OverlayRole,
  type TexturePreloaderProgress,
} from './overlays';

export interface T1GalleryRenderContext {
  readonly variant?: string;
  readonly state?: string;
  readonly inputMode: InputModeLike | InputMethod;
  readonly themeScope?: string;
  readonly narrow?: boolean;
}

export interface T1GallerySpec {
  readonly id: string;
  readonly name: string;
  readonly layer: 'menus';
  readonly category: 'navigation' | 'container' | 'feedback' | 'overlay';
  readonly variants: string[];
  readonly states: string[];
  readonly pcVsMobileNotes: string;
  readonly render: (ctx: T1GalleryRenderContext) => React.ReactNode;
}

/* ==================== Stateful Interactive Preview Helpers ==================== */

function TabBarPreview({
  variant,
  state,
  inputMode,
  themeScope,
  nineSlice,
}: T1GalleryRenderContext & { readonly nineSlice?: boolean }): React.ReactElement {
  const [tab, setTab] = useState('worlds');
  const tabs = [
    { value: 'worlds', label: 'Worlds', icon: 'World' as const, badgeCount: 3 },
    { value: 'realms', label: 'Realms', icon: 'RealmsSwirl' as const, badgeCount: 12 },
    { value: 'servers', label: 'Servers', icon: 'Lan' as const, showDotBadge: true },
  ];
  const isCondensed = variant === 'condensed';
  const hideLabel = variant === 'icon_only';

  if (nineSlice) {
    return (
      <NineSliceTabBar
        tabs={tabs}
        value={tab}
        onChange={setTab}
        isCondensed={isCondensed}
        inputMode={inputMode}
        collectionId={themeScope}
        forcedState={
          state as 'default' | 'hovered' | 'focused' | 'pressed' | 'selected' | 'pressed_focused'
        }
      />
    );
  }

  return (
    <TabBar
      tabs={tabs}
      value={tab}
      onChange={setTab}
      isCondensed={isCondensed}
      hideLabel={hideLabel}
      inputMode={inputMode}
      collectionId={themeScope}
      forcedState={state as 'default' | 'hovered' | 'focused' | 'pressed' | 'selected' | 'disabled'}
    />
  );
}

function ImageTabPanePreview({ variant, state, themeScope }: T1GalleryRenderContext): React.ReactElement {
  const [selected, setSelected] = useState('survival');
  const tabs = [
    {
      value: 'survival',
      label: 'Overworld',
      imageSrc: '/hbui/assets/preset-Overworld-100a433571a272bb55b7.jpeg',
      tag: variant === 'with_tags' ? 'Popular' : undefined,
      content: (
        <div style={{ fontSize: '1.4rem', color: '#d0d1d4' }}>
          Classic survival seed with oak forests, villages, and ancient deep dark caverns.
        </div>
      ),
    },
    {
      value: 'water',
      label: 'Ocean Monument',
      imageSrc: '/hbui/assets/preset-WaterWorld-d22e6408bc068ec18f20.jpeg',
      tag: variant === 'with_tags' ? 'New' : undefined,
      content: (
        <div style={{ fontSize: '1.4rem', color: '#d0d1d4' }}>
          Archipelago survival islands surrounded by warm coral reefs and sunken ruins.
        </div>
      ),
    },
    {
      value: 'fancy',
      label: 'Vibrant Visuals',
      imageSrc: '/hbui/assets/world-preview-default-vv-a53cef603a6274ab2592.jpeg',
      content: (
        <div style={{ fontSize: '1.4rem', color: '#d0d1d4' }}>
          Directional sunlight, volumetric fog, and crisp water reflections enabled by default.
        </div>
      ),
    },
  ];
  return (
    <ImageTabPane
      tabs={tabs}
      selected={selected}
      onChange={setSelected}
      selectedFactor={variant === 'wide_selected' ? 0.35 : 0.2}
      focusedValue={state === 'focused' ? selected : undefined}
      collectionId={themeScope}
    />
  );
}

function ChatRailPreview({ state, themeScope }: T1GalleryRenderContext): React.ReactElement {
  const [channel, setChannel] = useState('party');
  return (
    <div style={{ display: 'flex', flexDirection: 'row', minHeight: '16rem', border: '0.2rem solid #1e1e1f' }}>
      <ChatRail
        value={channel}
        onChange={setChannel}
        collectionId={themeScope}
        forcedState={state as 'default' | 'hovered' | 'focused' | 'pressed' | 'selected'}
        tabs={[
          { value: 'party', label: 'Party Chat', icon: 'Party', badgeCount: 4 },
          { value: 'friends', label: 'Friends', icon: 'Friends', badgeCount: 1 },
          { value: 'realm', label: 'Realm Feed', icon: 'RealmsStories' },
        ]}
      />
      <div style={{ flex: 1, padding: '1.2rem', backgroundColor: '#313233', fontSize: '1.4rem', color: '#d0d1d4' }}>
        Active Channel: <strong style={{ color: '#ffffff' }}>{channel.toUpperCase()}</strong>
      </div>
    </div>
  );
}

function SideMenuPreview({ variant, state, inputMode, narrow, themeScope }: T1GalleryRenderContext): React.ReactElement {
  const [active, setActive] = useState('general');
  const [drawerOpen, setDrawerOpen] = useState(true);
  const effectiveNarrow = narrow || variant === 'narrow_drawer';

  return (
    <div style={{ height: '24rem', border: '0.2rem solid #1e1e1f', display: 'flex', overflow: 'hidden' }}>
      <SideMenu
        header={<span className="ore-mc-heading" style={{ fontSize: '1.4rem' }}>Settings</span>}
        footer={<span style={{ fontSize: '1.2rem', color: '#b1b2b5' }}>v1.26.71</span>}
        loading={state === 'loading'}
        adaptToNarrowScreens
        narrow={effectiveNarrow}
        narrowOpen={effectiveNarrow ? drawerOpen : undefined}
        onNarrowOpenChange={setDrawerOpen}
        inputMode={inputMode}
        collectionId={themeScope}
      >
        <SideMenu.ItemList>
          <SideMenu.ListItem
            icon="World"
            label="General"
            subtitle="Name & Gamemode"
            selected={active === 'general'}
            focused={state === 'focused' && active === 'general'}
            onClick={() => setActive('general')}
          />
          <SideMenu.ListItem
            icon="Friends"
            label="Multiplayer"
            badgeCount={3}
            selected={active === 'multiplayer'}
            hovered={state === 'hovered'}
            pressed={state === 'pressed'}
            onClick={() => setActive('multiplayer')}
          />
          <SideMenu.Divider />
          <SideMenu.ListItem
            icon="AddOns"
            label="Resource Packs"
            selected={active === 'packs'}
            onClick={() => setActive('packs')}
          />
        </SideMenu.ItemList>
      </SideMenu>
      {!effectiveNarrow && (
        <div style={{ flex: 1, padding: '1.4rem', backgroundColor: '#242425', fontSize: '1.4rem', color: '#d0d1d4' }}>
          Selected Section: <strong style={{ color: '#ffffff' }}>{active}</strong>
        </div>
      )}
    </div>
  );
}

function SidebarPreview({ variant = 'docked_dark_left', state = 'expanded' }: T1GalleryRenderContext): React.ReactElement {
  const [collapsed, setCollapsed] = useState(state === 'collapsed');
  const floating = variant.includes('floating');
  const align = variant.includes('right') ? 'right' : 'left';
  const theme = variant.includes('light') ? 'light' : 'dark';

  return (
    <div
      style={{
        position: 'relative',
        display: 'flex',
        flexDirection: align === 'right' ? 'row-reverse' : 'row',
        height: '20rem',
        backgroundColor: '#242425',
        border: '0.2rem solid #1e1e1f',
        overflow: 'hidden',
      }}
    >
      <Sidebar
        align={align}
        theme={theme}
        floating={floating}
        collapsed={collapsed}
        onDismiss={() => setCollapsed(true)}
        width="20rem"
      >
        <div style={{ padding: '1.2rem', display: 'flex', flexDirection: 'column', gap: '0.8rem' }}>
          <strong className="ore-mc-heading" style={{ fontSize: '1.4rem' }}>
            {theme === 'light' ? 'Light Sidebar' : 'Dark Sidebar'}
          </strong>
          <span style={{ fontSize: '1.3rem', opacity: 0.85 }}>
            30rem official width (scaled to 20rem in compact preview).
          </span>
        </div>
      </Sidebar>
      <div style={{ flex: 1, padding: '1.2rem', display: 'flex', alignItems: 'flex-start' }}>
        <OreActionButton role="secondary" onClick={() => setCollapsed((c) => !c)}>
          {collapsed ? 'Expand Sidebar' : 'Collapse Sidebar'}
        </OreActionButton>
      </div>
    </div>
  );
}

function PaginationPreview({ variant = 'indices-list', state = 'default', inputMode, themeScope }: T1GalleryRenderContext): React.ReactElement {
  const initialPage = state === 'first_page' ? 1 : state === 'last_page' ? 6 : 3;
  const [page, setPage] = useState(initialPage);
  return (
    <Pagination
      currentPage={state === 'first_page' ? 1 : state === 'last_page' ? 6 : page}
      totalPages={6}
      onChange={setPage}
      counterStyle={variant as PaginationCounterStyle}
      triggerShortcuts
      inputMode={inputMode}
      collectionId={themeScope}
    />
  );
}

function ScrollbarPreview({ variant = 'adaptive', state = 'visible', inputMode }: T1GalleryRenderContext): React.ReactElement {
  const containerRef = useRef<HTMLDivElement | null>(null);
  const horizontal = variant === 'horizontal';
  const nineSlice = variant === 'mouse_nineslice';
  const darkTheme = variant === 'mouse_dark';
  const minimalTheme = variant === 'mouse_minimal';
  const forcedState = state as 'visible' | 'hovered' | 'dragging' | 'hidden';

  const boxStyle: React.CSSProperties = horizontal
    ? {
        position: 'relative',
        display: 'flex',
        flexDirection: 'column',
        width: '100%',
        height: '12rem',
        border: '0.2rem solid #1e1e1f',
        backgroundColor: '#242425',
      }
    : {
        position: 'relative',
        display: 'flex',
        flexDirection: 'row',
        width: '100%',
        height: '17rem',
        border: '0.2rem solid #1e1e1f',
        backgroundColor: '#242425',
      };

  const rows = Array.from({ length: 14 }, (_, i) => `Scrollable Entry #${i + 1}`);
  const mode = normalizeInputMode(inputMode);

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '0.6rem' }}>
      <div style={{ fontSize: '1.2rem', color: '#d0d1d4' }}>
        Active renderer:{' '}
        <strong style={{ color: '#6cc349' }}>
          {variant === 'touch'
            ? 'TouchScrollbar (forced)'
            : variant.startsWith('mouse')
              ? 'MouseScrollbar (forced)'
              : mode === 1
                ? 'Adaptive -> TouchScrollbar (Touch)'
                : 'Adaptive -> MouseScrollbar (PC)'}
        </strong>
      </div>
      <div style={boxStyle}>
        <div
          ref={containerRef}
          className="ore-mc-scrollview-viewport"
          style={{
            flex: 1,
            overflowY: horizontal ? 'hidden' : 'auto',
            overflowX: horizontal ? 'auto' : 'hidden',
            display: 'flex',
            flexDirection: horizontal ? 'row' : 'column',
            gap: '0.6rem',
            padding: '0.8rem',
          }}
        >
          {rows.map((r) => (
            <div
              key={r}
              style={{
                flex: '0 0 auto',
                padding: '0.6rem 1rem',
                backgroundColor: '#48494a',
                border: '0.2rem solid #1e1e1f',
                whiteSpace: 'nowrap',
                fontSize: '1.3rem',
              }}
            >
              {r}
            </div>
          ))}
        </div>

        {variant === 'touch' ? (
          <TouchScrollbar
            scrollingContainerRef={containerRef}
            horizontal={horizontal}
            alwaysVisible={state === 'visible'}
            forcedState={forcedState}
          />
        ) : variant.startsWith('mouse') ? (
          <MouseScrollbar
            scrollingContainerRef={containerRef}
            horizontal={horizontal}
            darkTheme={darkTheme}
            minimalTheme={minimalTheme}
            nineSlice={nineSlice}
            alwaysVisible
            forcedState={forcedState}
          />
        ) : (
          <AdaptiveScrollbar
            scrollingContainerRef={containerRef}
            horizontal={horizontal}
            alwaysVisible
            inputMode={inputMode}
            forcedState={forcedState}
          />
        )}
      </div>
    </div>
  );
}

function SemanticListReorderPreview({ variant, state, themeScope }: T1GalleryRenderContext): React.ReactElement {
  const [packs, setPacks] = useState([
    { id: '1', name: 'Actions & Stuff v1.4', desc: 'Active Resource Pack • 18 MB' },
    { id: '2', name: 'Vibrant Visuals Shaders', desc: 'PBR Lighting Pack • 9 MB' },
    { id: '3', name: 'Vanilla Bedrock 1.26.71', desc: 'Built-in Global Pack' },
  ]);

  const moveUp = (idx: number): void => {
    if (idx <= 0) return;
    setPacks((prev) => {
      const next = [...prev];
      const tmp = next[idx - 1];
      next[idx - 1] = next[idx];
      next[idx] = tmp;
      return next;
    });
  };

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '0.2rem' }}>
      {packs.map((p, idx) => (
        <SemanticListItem
          key={p.id}
          small={variant === 'small'}
          tall={variant === 'tall'}
          disabled={state === 'disabled' && idx === 1}
          dragging={state === 'dragging' && idx === 0}
          focused={state === 'focused' && idx === 0}
          collectionId={themeScope}
        >
          <SemanticListItem.DragHandle
            dragging={state === 'dragging' && idx === 0}
            onMoveUp={() => moveUp(idx)}
          />
          <SemanticListItem.Action
            disabled={state === 'disabled' && idx === 1}
            hovered={state === 'hovered' && idx === 0}
            pressed={state === 'pressed' && idx === 0}
          >
            <SemanticListItem.Icon icon="AddResourcePack" />
            <SemanticListItem.Main>
              <span style={{ fontSize: '1.5rem' }}>{p.name}</span>
              <span style={{ fontSize: '1.2rem', color: '#d0d1d4' }}>{p.desc}</span>
            </SemanticListItem.Main>
          </SemanticListItem.Action>
          <SemanticListItem.AdditionalAction title="Configure">
            <OreMaskIcon name="Settings" sizeRem={1.8} />
          </SemanticListItem.AdditionalAction>
        </SemanticListItem>
      ))}
    </div>
  );
}

function ModalInteractivePreview({ variant, state }: T1GalleryRenderContext): React.ReactElement {
  const [checked, setChecked] = useState(true);
  const [text, setText] = useState('My Survival World');

  return (
    <Modal
      contained
      dismissing={state === 'dismissing'}
      role={variant === 'destructive' ? 'destructive' : variant === 'informative' ? 'informative' : 'neutral'}
    >
      <Modal.Header
        role={variant === 'destructive' ? 'destructive' : variant === 'informative' ? 'informative' : 'neutral'}
        onBack={() => undefined}
        onClose={() => undefined}
      >
        World Backup Options
      </Modal.Header>
      <Modal.Content>
        <Modal.Paragraphs
          paragraphs={[
            'Create an archived backup copy before enabling Experiments.',
            'Backups can be restored anytime from the Edit World screen.',
          ]}
        />
        {variant === 'form_controls' && (
          <>
            <Modal.TextField label="Backup Name" value={text} onChange={setText} />
            <Modal.Checkbox label="Include Behavior & Resource Packs" checked={checked} onChange={setChecked} />
            <Modal.Link>Learn more about world backups</Modal.Link>
          </>
        )}
        {variant === 'with_progress' && (
          <Modal.InformativeProgress percentage={72} statusText="Compressing leveldb chunks (72%)..." />
        )}
        {variant === 'with_lists' && (
          <Modal.OrderedList
            items={['Snapshot chunks & entities', 'Verify manifest checksum', 'Write .mcworld archive']}
          />
        )}
      </Modal.Content>
      <Modal.Buttons horizontal={variant !== 'vertical_buttons'}>
        <OreActionButton role={variant === 'destructive' ? 'destructive' : 'primary'}>
          Create Backup
        </OreActionButton>
        <OreActionButton role="secondary">Cancel</OreActionButton>
      </Modal.Buttons>
    </Modal>
  );
}

function ModalMenuPreview({ variant, state, inputMode }: T1GalleryRenderContext): React.ReactElement {
  const [selected, setSelected] = useState('normal');
  const [open, setOpen] = useState(state !== 'closed');

  if (!open) {
    return (
      <OreActionButton role="primary" onClick={() => setOpen(true)}>
        Open ModalMenu ({selected})
      </OreActionButton>
    );
  }

  if (variant === 'grouped') {
    return (
      <ModalMenu.Grouped
        contained
        title="Select Game Mode & Difficulty"
        selectedId={selected}
        inputMode={inputMode}
        onClose={() => setOpen(false)}
        onItemSelect={(item) => setSelected(item.id)}
        groupedItems={[
          {
            id: 'difficulty',
            title: 'Difficulty',
            items: [
              { id: 'peaceful', label: 'Peaceful', description: 'No hostile mobs spawn' },
              { id: 'normal', label: 'Normal', description: 'Standard Minecraft survival', badge: 'Default' },
              { id: 'hard', label: 'Hard', description: 'Greater damage & starvation', disabled: state === 'item_disabled' },
            ],
          },
          {
            id: 'special',
            title: 'Challenge',
            items: [{ id: 'hardcore', label: 'Hardcore', description: 'Single life • Locked Hard' }],
          },
        ]}
      />
    );
  }

  return (
    <ModalMenu
      contained
      title="Select Difficulty"
      selectedId={selected}
      inputMode={inputMode}
      onClose={() => setOpen(false)}
      onItemSelect={(item) => setSelected(item.id)}
      items={[
        { id: 'peaceful', label: 'Peaceful', description: 'Health regenerates over time' },
        { id: 'easy', label: 'Easy', description: 'Hostile mobs deal reduced damage' },
        { id: 'normal', label: 'Normal', description: 'Balanced adventure', badge: 'Recommended' },
        { id: 'hard', label: 'Hard', description: 'Maximum challenge', disabled: state === 'item_disabled' },
      ]}
    />
  );
}

function DrawerPreview({ variant, state, themeScope }: T1GalleryRenderContext): React.ReactElement {
  const [isOpen, setIsOpen] = useState(state !== 'closed');
  const anchor = (variant as DrawerAnchor) || 'right';

  return (
    <div
      style={{
        position: 'relative',
        height: '22rem',
        backgroundColor: '#242425',
        border: '0.2rem solid #1e1e1f',
        overflow: 'hidden',
        padding: '1.2rem',
      }}
    >
      <OreActionButton role="primary" onClick={() => setIsOpen((v) => !v)}>
        {isOpen ? 'Close Drawer (275ms)' : 'Open Drawer (275ms)'}
      </OreActionButton>

      <Drawer
        isOpen={isOpen}
        anchor={anchor}
        onOverlayClick={() => setIsOpen(false)}
        collectionId={themeScope}
        drawerContent={
          <div style={{ display: 'flex', flexDirection: 'column', height: '100%' }}>
            <TitleBar right={<TitleBar.Close onClick={() => setIsOpen(false)} />}>
              Friends Drawer
            </TitleBar>
            <div style={{ padding: '1.2rem', display: 'flex', flexDirection: 'column', gap: '0.8rem', fontSize: '1.4rem' }}>
              <div>Alex_Builder • Online (Survival)</div>
              <div>Steve_Redstone • Joinable Realm</div>
              <div style={{ color: '#b1b2b5' }}>275ms ease-in-out slide + ui.drawer_open/close</div>
            </div>
          </div>
        }
      />
    </div>
  );
}

function TexturePreloaderPreview({ variant }: T1GalleryRenderContext): React.ReactElement {
  const [prog, setProg] = useState<TexturePreloaderProgress>({
    mountedCount: 0,
    totalCount: 6,
    status: 'chunk_loading',
  });
  const [runKey, setRunKey] = useState(0);
  const textures = [
    '/hbui/assets/tabBar_neutral_default-40e26ac9318c12909f42.png',
    '/hbui/assets/listItem_action_default-98ec95bb538d5afbcf21.png',
    '/hbui/assets/detailed-card-7c80abcb49930a828a00.png',
    '/hbui/assets/bubble_action_default-bbef25eabe79ed131a72.png',
    '/hbui/assets/scrollbar_thumb-3a10dd65c89766af7a29.png',
    '/hbui/assets/hardcore-mode-border-21960a28069b65307dcd.png',
  ];

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '0.8rem' }}>
      <TexturePreloader
        key={runKey}
        textures={textures}
        chunkSize={variant === 'chunk_1' ? 1 : 2}
        chunkDelayMs={220}
        onProgress={setProg}
      />
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', fontSize: '1.4rem' }}>
        <span>
          #preload-textures status: <strong style={{ color: prog.status === 'loaded' ? '#6cc349' : '#ffe866' }}>{prog.status}</strong> ({prog.mountedCount}/{prog.totalCount})
        </span>
        <OreActionButton role="secondary" onClick={() => setRunKey((k) => k + 1)}>
          Replay Preload
        </OreActionButton>
      </div>
      <ProgressBar percentage={(prog.mountedCount / prog.totalCount) * 100} tall fillColor="#6cc349" />
    </div>
  );
}

/* ==================== Sample Datasets ==================== */

const SAMPLE_MARKETPLACE_ITEMS: readonly MarketplaceItemData[] = [
  {
    id: 'mp-1',
    title: 'Actions & Stuff 1.4',
    creator: 'Oreville Studios',
    imageSrc: '/hbui/assets/preset-Overworld-100a433571a272bb55b7.jpeg',
    rating: 4.9,
    priceCoins: 1690,
    salePriceCoins: 1180,
    saleCountdown: '2d 14h',
    isNew: true,
    isAddOn: true,
    isMarketplacePass: true,
    customTopLeftBadge: 'Featured',
  },
  {
    id: 'mp-2',
    title: 'Ocean Expansion Pack',
    creator: 'BlockWorks',
    imageSrc: '/hbui/assets/preset-WaterWorld-d22e6408bc068ec18f20.jpeg',
    rating: 4.6,
    priceCoins: 830,
    isAddOn: true,
  },
  {
    id: 'mp-3',
    title: 'Skyblock Ultimate',
    creator: 'PixelHeads',
    imageSrc: '/hbui/assets/world-preview-default-vv-a53cef603a6274ab2592.jpeg',
    rating: 4.8,
    priceCoins: 660,
    isMarketplacePass: true,
  },
  {
    id: 'mp-4',
    title: 'Furniture & Decor',
    creator: 'Noxcrew',
    imageSrc: '/hbui/assets/world-preview-default-fancy-244ff8a43e3f54c321e0.jpeg',
    rating: 4.7,
    priceCoins: 990,
    isNew: true,
  },
];

/* ==========================================================================
 * Complete 48-Element Gallery Registry (EXACT IDs from elements_t1.json)
 * 11 navigation + 17 container + 12 feedback + 8 overlay = 48 elements
 * ========================================================================== */

export const MENUS_CONTAINERS_GALLERY_ITEMS: T1GallerySpec[] = [
  /* ===================== NAVIGATION (11) ===================== */
  {
    id: 'title_bar',
    name: 'TitleBar',
    layer: 'menus',
    category: 'navigation',
    variants: ['default', 'back_and_close', 'destructive_role'],
    states: ['default'],
    pcVsMobileNotes:
      '4.8rem header bar with 4rem x 4rem Back/Close targets; on PC/Gamepad binds Escape/B shortcuts while Touch uses direct tap.',
    render: ({ variant, themeScope }) => (
      <TitleBar
        role={variant === 'destructive_role' ? 'destructive' : 'neutral'}
        collectionId={themeScope}
        left={variant === 'back_and_close' ? <TitleBar.Back /> : undefined}
        right={<TitleBar.Close />}
      >
        Edit World Settings
      </TitleBar>
    ),
  },
  {
    id: 'navigation_bar',
    name: 'NavigationBar',
    layer: 'menus',
    category: 'navigation',
    variants: ['default', 'no_drop_shadow', 'safe_zone'],
    states: ['default', 'disabled'],
    pcVsMobileNotes:
      '4.4rem top bar + 0.4rem semantic bottom ledge; safeZone=true adds mobile notch/status-bar inset padding.',
    render: ({ variant, state, themeScope }) => (
      <NavigationBar
        showDropShadow={variant !== 'no_drop_shadow'}
        safeZone={variant === 'safe_zone'}
        disabled={state === 'disabled'}
        collectionId={themeScope}
        left={<NavigationBarLayout.BackButton />}
        center={<span className="ore-mc-heading" style={{ fontSize: '1.7rem' }}>Play</span>}
        right={
          <>
            <NavigationBarLayout.FriendsButton badgeCount={2} />
            <NavigationBarLayout.Divider />
            <NavigationBarLayout.DebugButton />
          </>
        }
      />
    ),
  },
  {
    id: 'navigation_bar_layout',
    name: 'NavigationBarLayout',
    layer: 'menus',
    category: 'navigation',
    variants: ['with_left_sidebar', 'with_footer', 'dual_sidebars'],
    states: ['default', 'left_sidebar_collapsed', 'back_disabled'],
    pcVsMobileNotes:
      'Full-screen scaffold; on wide PC screens sidebars dock inline, while on narrow/mobile screens sidebars switch to floating overlay mode.',
    render: ({ variant, state, narrow, themeScope }) => (
      <div style={{ height: '24rem', border: '0.2rem solid #1e1e1f' }}>
        <NavigationBarLayout
          center={<span className="ore-mc-heading">Worlds</span>}
          onBackButton={() => undefined}
          backButtonDisabled={state === 'back_disabled'}
          floatingSidebars={narrow}
          collapsedLeftSidebar={state === 'left_sidebar_collapsed' || narrow}
          collapsedRightSidebar={variant !== 'dual_sidebars'}
          collectionId={themeScope}
          leftSidebar={
            <div style={{ padding: '1rem', fontSize: '1.3rem' }}>Left Nav Sidebar</div>
          }
          rightSidebar={
            variant === 'dual_sidebars' ? (
              <div style={{ padding: '1rem', fontSize: '1.3rem' }}>Right Inspector</div>
            ) : undefined
          }
          right={<NavigationBarLayout.FriendsButton badgeCount={4} />}
          footer={
            variant === 'with_footer' ? (
              <div style={{ padding: '0.8rem 1.2rem', display: 'flex', justifyContent: 'flex-end' }}>
                <OreActionButton role="primary">Create New World</OreActionButton>
              </div>
            ) : undefined
          }
        >
          <div style={{ padding: '1.2rem', fontSize: '1.4rem', color: '#d0d1d4' }}>
            Main Screen Viewport ({narrow ? 'Narrow/Floating Sidebars' : 'Desktop Docked'})
          </div>
        </NavigationBarLayout>
      </div>
    ),
  },
  {
    id: 'tab_bar',
    name: 'TabBar',
    layer: 'menus',
    category: 'navigation',
    variants: ['default', 'condensed', 'icon_only'],
    states: ['default', 'hovered', 'focused', 'pressed', 'selected', 'disabled'],
    pcVsMobileNotes:
      'CRITICAL PC vs Mobile: displays [ / ] keyboard keycaps on PC Mouse/Keyboard, LB / RB bumper glyphs on Gamepad, and hides shortcut badges completely on Touch!',
    render: (ctx) => <TabBarPreview {...ctx} />,
  },
  {
    id: 'nine_slice_tab_bar',
    name: 'NineSliceTabBar',
    layer: 'menus',
    category: 'navigation',
    variants: ['default', 'condensed'],
    states: ['default', 'hovered', 'focused', 'pressed', 'selected', 'pressed_focused'],
    pcVsMobileNotes:
      'Consumes all 40 --tabBarNeutral* 9-slice border-image tokens; shows [ / ] or LB / RB hints on PC/Gamepad and hides them on Touch.',
    render: (ctx) => <TabBarPreview {...ctx} nineSlice />,
  },
  {
    id: 'image_tab_pane',
    name: 'ImageTabPane',
    layer: 'menus',
    category: 'navigation',
    variants: ['with_tags', 'plain', 'wide_selected'],
    states: ['default', 'focused'],
    pcVsMobileNotes:
      'Dynamically computes --tab_width and --tab_width_selected via ResizeObserver so the active 16:9 thumbnail expands smoothly across PC and mobile widths.',
    render: (ctx) => <ImageTabPanePreview {...ctx} />,
  },
  {
    id: 'chat_rail',
    name: 'ChatRail',
    layer: 'menus',
    category: 'navigation',
    variants: ['default'],
    states: ['default', 'hovered', 'focused', 'pressed', 'selected'],
    pcVsMobileNotes:
      'Vertical 9-slice --tabBarNeutral* icon navigation rail with CountBadge indicators; compact 5.2rem rail works identically on desktop and mobile chat drawers.',
    render: (ctx) => <ChatRailPreview {...ctx} />,
  },
  {
    id: 'side_menu',
    name: 'SideMenu',
    layer: 'menus',
    category: 'navigation',
    variants: ['desktop_rail', 'narrow_drawer'],
    states: ['default', 'hovered', 'focused', 'pressed', 'loading'],
    pcVsMobileNotes:
      'CRITICAL PC vs Mobile: persistent 24rem left navigation rail on desktop (narrow=false) vs collapsible 275ms slide-out drawer with hamburger toggle & backdrop scrim when narrow=true!',
    render: (ctx) => <SideMenuPreview {...ctx} />,
  },
  {
    id: 'sidebar',
    name: 'Sidebar',
    layer: 'menus',
    category: 'navigation',
    variants: ['docked_dark_left', 'docked_light_left', 'floating_dark_right', 'floating_light_left'],
    states: ['expanded', 'collapsed'],
    pcVsMobileNotes:
      '30rem panel with official light sheen gradient (90deg,#f3f3f3,#ebebeb 95.45%) or dark #4f4f4f surface; docks inline on desktop and floats over scrim on narrow viewports.',
    render: (ctx) => <SidebarPreview {...ctx} />,
  },
  {
    id: 'pagination',
    name: 'Pagination',
    layer: 'menus',
    category: 'navigation',
    variants: ['indices-list', 'index-counter', 'index-counter-no-border', 'hide-counter'],
    states: ['default', 'first_page', 'last_page'],
    pcVsMobileNotes:
      '4rem x 4rem tactile prev/next targets; Gamepad mode surfaces LT / RT trigger glyphs alongside arrows.',
    render: (ctx) => <PaginationPreview {...ctx} />,
  },
  {
    id: 'filter_bar',
    name: 'FilterBar',
    layer: 'menus',
    category: 'navigation',
    variants: ['default'],
    states: ['default'],
    pcVsMobileNotes:
      'max-height: 3.2rem horizontal 9-slice bar (--filterBarBaseDefault*); hosts compact filter tags and sort controls.',
    render: ({ themeScope }) => (
      <FilterBar>
        <OreMaskIcon name="Filter" sizeRem={1.6} />
        <Tag role="primaryTint" collectionId={themeScope}>Survival</Tag>
        <Tag role="informative" collectionId={themeScope}>1.26.71</Tag>
        <Tag role="noticeTint" collectionId={themeScope}>Experiments</Tag>
      </FilterBar>
    ),
  },

  /* ===================== CONTAINER (17) ===================== */
  {
    id: 'scrollbar',
    name: 'Scrollbar',
    layer: 'menus',
    category: 'container',
    variants: ['adaptive', 'mouse_default', 'mouse_nineslice', 'mouse_dark', 'mouse_minimal', 'touch', 'horizontal'],
    states: ['visible', 'hovered', 'dragging', 'hidden'],
    pcVsMobileNotes:
      'CRITICAL PC vs Mobile: AdaptiveScrollbar switches automatically by inputMode — PC Mouse/Keyboard/Gamepad gets always-visible MouseScrollbar with clickable track + draggable 9-slice/bevel thumb; Mobile Touch gets slim 0.8rem translucent TouchScrollbar auto-fading over 2s!',
    render: (ctx) => <ScrollbarPreview {...ctx} />,
  },
  {
    id: 'scroll_view',
    name: 'ScrollView',
    layer: 'menus',
    category: 'container',
    variants: ['vertical', 'horizontal', 'bordered', 'floating_scrollbar'],
    states: ['idle', 'loading', 'empty_focusable', 'hidden'],
    pcVsMobileNotes:
      'Hides native browser scrollbars and mounts AdaptiveScrollbar (MouseScrollbar on PC vs TouchScrollbar overlay on Touch); optional --scrollviewBorder* 9-slice frame.',
    render: ({ variant, state, inputMode }) => (
      <ScrollView
        horizontal={variant === 'horizontal'}
        showBorder={variant === 'bordered'}
        floatingScrollbar={variant === 'floating_scrollbar'}
        loading={state === 'loading'}
        hidden={state === 'hidden'}
        emptyFocusable={state === 'empty_focusable'}
        alwaysShowScrollbar
        inputMode={inputMode}
        style={{ height: '16rem', backgroundColor: '#242425', border: variant === 'bordered' ? undefined : '0.2rem solid #1e1e1f' }}
      >
        <div
          style={{
            display: 'flex',
            flexDirection: variant === 'horizontal' ? 'row' : 'column',
            gap: '0.6rem',
            padding: '0.8rem',
            width: variant === 'horizontal' ? 'max-content' : '100%',
          }}
        >
          {state === 'empty_focusable' ? (
            <div style={{ color: '#b1b2b5', fontSize: '1.4rem' }}>Empty focusable ScrollView fallback</div>
          ) : (
            Array.from({ length: 10 }, (_, i) => (
              <div
                key={i}
                style={{
                  padding: '0.8rem 1.2rem',
                  backgroundColor: '#48494a',
                  border: '0.2rem solid #1e1e1f',
                  whiteSpace: 'nowrap',
                  fontSize: '1.4rem',
                }}
              >
                ScrollView Row {i + 1}
              </div>
            ))
          )}
        </div>
      </ScrollView>
    ),
  },
  {
    id: 'scrollable_list_and_grid_list',
    name: 'ScrollableListAndGridList',
    layer: 'menus',
    category: 'container',
    variants: ['scrollable_list', 'grid_list_2col', 'grid_list_3col'],
    states: ['populated', 'loading', 'empty'],
    pcVsMobileNotes:
      'ScrollableList renders vertical/horizontal strips; GridList adapts columns (e.g. 3 cols on PC desktop -> 2 cols on narrow/mobile screens) with AdaptiveScrollbar.',
    render: ({ variant = 'scrollable_list', state = 'populated', inputMode, narrow }) => {
      const items = state === 'empty' ? [] : ['Overworld', 'Nether Hub', 'End Farm', 'Creative Lab', 'Redstone City', 'Sky Island'];
      const empty = <EmptyStateMessage borderless title="No Items" text="Create an item to populate this list." />;
      if (variant.startsWith('grid_list')) {
        const cols = narrow ? 2 : variant === 'grid_list_3col' ? 3 : 2;
        return (
          <GridList
            data={items}
            columns={cols}
            loading={state === 'loading'}
            emptyMessage={empty}
            inputMode={inputMode}
            style={{ height: '18rem', backgroundColor: '#242425', border: '0.2rem solid #1e1e1f' }}
            renderItem={(name, idx) => (
              <Card>
                <Card.Information>
                  <div style={{ fontSize: '1.4rem' }}>{name}</div>
                  <div style={{ fontSize: '1.1rem', color: '#b1b2b5' }}>Slot #{idx + 1}</div>
                </Card.Information>
              </Card>
            )}
          />
        );
      }
      return (
        <ScrollableList
          data={items}
          loading={state === 'loading'}
          emptyMessage={empty}
          inputMode={inputMode}
          style={{ height: '18rem', backgroundColor: '#242425', border: '0.2rem solid #1e1e1f' }}
          renderItem={(name, idx) => (
            <div style={{ padding: '0.8rem 1rem', backgroundColor: '#48494a', border: '0.2rem solid #1e1e1f', fontSize: '1.4rem' }}>
              {idx + 1}. {name}
            </div>
          )}
        />
      );
    },
  },
  {
    id: 'section_list',
    name: 'SectionList',
    layer: 'menus',
    category: 'container',
    variants: ['standard', 'tinted_headers'],
    states: ['populated', 'loading', 'empty'],
    pcVsMobileNotes:
      'Grouped scrollable list with semantic SectionListHeader uppercase bars; inherits AdaptiveScrollbar across PC and Touch.',
    render: ({ variant, state, inputMode }) => {
      const groups: SectionListGroup<string>[] =
        state === 'empty'
          ? []
          : [
              {
                id: 'online',
                title: 'Joinable Friends (2)',
                role: variant === 'tinted_headers' ? 'primary' : 'neutral80',
                items: ['Alex — Survival SMP', 'Steve — Creative Test'],
              },
              {
                id: 'lan',
                title: 'LAN Games (2)',
                role: variant === 'tinted_headers' ? 'informative' : 'neutral80',
                items: ['Living Room Server', 'Modded Arena'],
              },
            ];
      return (
        <SectionList
          data={groups}
          loading={state === 'loading'}
          emptyMessage={<EmptyStateMessage borderless title="No Sessions" text="No friends are currently online." />}
          inputMode={inputMode}
          style={{ height: '19rem', backgroundColor: '#242425', border: '0.2rem solid #1e1e1f' }}
          renderItem={(item) => (
            <div style={{ padding: '0.7rem 1rem', backgroundColor: '#48494a', border: '0.2rem solid #1e1e1f', fontSize: '1.3rem' }}>
              {item}
            </div>
          )}
        />
      );
    },
  },
  {
    id: 'virtual_list',
    name: 'VirtualList',
    layer: 'menus',
    category: 'container',
    variants: ['top_down', 'render_from_bottom'],
    states: ['scrolling', 'loading'],
    pcVsMobileNotes:
      'Windowed glv-container rendering only visible rows from 200+ items; supports renderFromBottom for chat logs on both desktop and mobile.',
    render: ({ variant, state, inputMode }) => {
      const data = Array.from({ length: 200 }, (_, i) => `Virtual Row #${i + 1} — Chunk Entity Log`);
      return (
        <div style={{ border: '0.2rem solid #1e1e1f', backgroundColor: '#242425' }}>
          <VirtualList
            data={data}
            height={176}
            itemHeightPx={40}
            renderFromBottom={variant === 'render_from_bottom'}
            loading={state === 'loading'}
            inputMode={inputMode}
            renderItem={(text) => (
              <div
                style={{
                  height: '100%',
                  display: 'flex',
                  alignItems: 'center',
                  padding: '0 1rem',
                  backgroundColor: '#48494a',
                  border: '0.2rem solid #1e1e1f',
                  fontSize: '1.3rem',
                }}
              >
                {text}
              </div>
            )}
          />
        </div>
      );
    },
  },
  {
    id: 'virtual_grid_list',
    name: 'VirtualGridList',
    layer: 'menus',
    category: 'container',
    variants: ['grid_3col', 'grid_2col', 'linear_rows'],
    states: ['scrolling', 'loading'],
    pcVsMobileNotes:
      'Multi-column virtualized grid (glv-container) mounting only visible rows from 120 tiles; narrows automatically to 2 columns on mobile.',
    render: ({ variant, state, inputMode, narrow }) => {
      const data = Array.from({ length: 120 }, (_, i) => `Tile #${i + 1}`);
      const cols = variant === 'linear_rows' ? 1 : narrow || variant === 'grid_2col' ? 2 : 3;
      return (
        <div style={{ border: '0.2rem solid #1e1e1f', backgroundColor: '#242425' }}>
          <VirtualGridList
            data={data}
            isGrid={variant !== 'linear_rows'}
            gridColumns={cols}
            gridCellHeightPx={64}
            height={190}
            loading={state === 'loading'}
            inputMode={inputMode}
            renderItem={(label) => (
              <div
                style={{
                  height: '100%',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  backgroundColor: '#48494a',
                  border: '0.2rem solid #1e1e1f',
                  fontSize: '1.3rem',
                }}
              >
                {label}
              </div>
            )}
          />
        </div>
      );
    },
  },
  {
    id: 'list_item',
    name: 'ListItem',
    layer: 'menus',
    category: 'container',
    variants: ['default', 'tall', 'small', 'with_additional_action'],
    states: ['default', 'hovered', 'focused', 'pressed', 'pressed_focused', 'disabled', 'disabled_focused'],
    pcVsMobileNotes:
      'Consumes all 112 --listItem* 9-slice border-image tokens; 4.8rem/7.2rem/9.2rem heights provide generous touch targets plus trailing 6.8rem edit button.',
    render: ({ variant, state }) => (
      <ListItem
        tall={variant === 'tall'}
        small={variant === 'small'}
        baseFocused={state === 'disabled_focused'}
      >
        <ListItem.Action forcedState={state as ListItemVisualState}>
          <ListItem.Icon icon="World" />
          <ListItem.Main>
            <span style={{ fontSize: '1.5rem' }}>Overworld Adventure</span>
            <span style={{ fontSize: '1.2rem', color: '#d0d1d4' }}>Survival • 9-slice --listItem* row</span>
          </ListItem.Main>
          <ListItem.Cell>
            <Tag role="primaryTint">1.26.71</Tag>
          </ListItem.Cell>
        </ListItem.Action>
        {variant === 'with_additional_action' && (
          <ListItem.AdditionalAction title="Edit">
            <OreMaskIcon name="Edit" sizeRem={1.8} />
          </ListItem.AdditionalAction>
        )}
      </ListItem>
    ),
  },
  {
    id: 'semantic_list_item',
    name: 'SemanticListItem',
    layer: 'menus',
    category: 'container',
    variants: ['default', 'tall', 'small'],
    states: ['default', 'hovered', 'focused', 'pressed', 'disabled', 'dragging'],
    pcVsMobileNotes:
      'Modern semantic-token replacement for 9-slice ListItem with integrated DragHandle reordering (pointer drag on PC/Touch + lift/drop shortcut on Gamepad).',
    render: (ctx) => <SemanticListReorderPreview {...ctx} />,
  },
  {
    id: 'accordion',
    name: 'Accordion',
    layer: 'menus',
    category: 'container',
    variants: ['accordion', 'switch_accordion', 'non_collapsible'],
    states: ['expanded', 'collapsed', 'hovered', 'focused', 'pressed'],
    pcVsMobileNotes:
      '4.4rem pressable header with 100ms linear height transition + 225ms spring chevron; SwitchAccordion embeds an Ore UI squish toggle.',
    render: ({ variant, state }) => {
      if (variant === 'switch_accordion') {
        return (
          <SwitchAccordion
            label="Experiments"
            description="Enable upcoming gameplay features"
            defaultChecked={state !== 'collapsed'}
          >
            <div style={{ fontSize: '1.3rem', color: '#d0d1d4' }}>
              Villager Trade Rebalancing • Custom Biomes • Vibrant Visuals Preview
            </div>
          </SwitchAccordion>
        );
      }
      return (
        <Accordion
          label="Active Resource Packs"
          count={3}
          collapsible={variant !== 'non_collapsible'}
          defaultExpanded={state !== 'collapsed'}
          forcedState={
            state === 'hovered' || state === 'focused' || state === 'pressed' ? state : undefined
          }
        >
          <div style={{ fontSize: '1.3rem', color: '#d0d1d4' }}>
            1. Actions &amp; Stuff v1.4 • 2. Vibrant Visuals • 3. Vanilla Bedrock Base
          </div>
        </Accordion>
      );
    },
  },
  {
    id: 'section_header',
    name: 'SectionHeader',
    layer: 'menus',
    category: 'container',
    variants: ['default', 'settings_indented', 'titled_with_rule'],
    states: ['default', 'focused'],
    pcVsMobileNotes:
      'Minecraft section header typography with optional right-aligned CTA button or horizontal rule; becomes focusable when TTS narration is active.',
    render: ({ variant, state }) => {
      if (variant === 'settings_indented') {
        return (
          <SettingsSectionHeader
            title="Video & Graphics"
            description="Configure render distance, Vibrant Visuals, and GUI scale."
            focused={state === 'focused'}
          />
        );
      }
      if (variant === 'titled_with_rule') {
        return (
          <TitledSectionHeader
            title="Featured Worlds"
            focused={state === 'focused'}
            action={<OreActionButton role="secondary">See More</OreActionButton>}
          />
        );
      }
      return (
        <SectionHeader
          title="My Worlds"
          description="Local and cloud-synced worlds ready to play."
          focused={state === 'focused'}
          action={<OreActionButton role="primary">Create New</OreActionButton>}
        />
      );
    },
  },
  {
    id: 'description_list',
    name: 'DescriptionList',
    layer: 'menus',
    category: 'container',
    variants: ['mixed_pairs_and_progress', 'pairs_only'],
    states: ['default'],
    pcVsMobileNotes:
      'Structured key/value & icon + ProgressBar rows used in Achievements Summary and World Details across PC and mobile.',
    render: ({ variant, themeScope }) => (
      <DescriptionList>
        <DescriptionList.Pair icon="Achievements" label="Achievements Unlocked" value="84 / 128" collectionId={themeScope} />
        <DescriptionList.Pair icon="Gamerscore" label="Gamerscore" value="1,920 G" collectionId={themeScope} />
        {variant === 'mixed_pairs_and_progress' && (
          <DescriptionList.Progress icon="XpOrb" label="Completion Progress" value={84} total={128} />
        )}
      </DescriptionList>
    ),
  },
  {
    id: 'card',
    name: 'Card',
    layer: 'menus',
    category: 'container',
    variants: ['default', 'hide_shadow', 'decrease_on_press'],
    states: ['default', 'hovered', 'focused', 'pressed'],
    pcVsMobileNotes:
      'Semantic-token 3D elevated card with 0.4rem bottom shadow ledge that collapses cleanly on press.',
    render: ({ variant, state, themeScope }) => (
      <div style={{ maxWidth: '28rem' }}>
        <Card
          hideShadow={variant === 'hide_shadow'}
          decreasedHeightOnPress={variant === 'decrease_on_press'}
          forcedState={state as 'default' | 'hovered' | 'focused' | 'pressed'}
          collectionId={themeScope}
          onClick={() => undefined}
        >
          <Card.Information>
            <div className="ore-mc-heading" style={{ fontSize: '1.5rem' }}>
              Realms Plus
            </div>
            <div style={{ fontSize: '1.3rem', color: '#d0d1d4' }}>
              Always-online private server for up to 10 friends with 150+ Marketplace packs.
            </div>
          </Card.Information>
        </Card>
      </div>
    ),
  },
  {
    id: 'detailed_card',
    name: 'DetailedCard',
    layer: 'menus',
    category: 'container',
    variants: ['with_additional_action', 'action_only'],
    states: ['default', 'hovered', 'focused', 'pressed', 'pressed_focused', 'disabled', 'disabled_focused'],
    pcVsMobileNotes:
      'Consumes all 104 --detailedCard* 9-slice border-image tokens across base, Action, and AdditionalAction states.',
    render: ({ variant, state }) => (
      <div style={{ maxWidth: '30rem' }}>
        <DetailedCard>
          <DetailedCard.Action forcedState={state as ListItemVisualState}>
            <DetailedCard.Information>
              <div className="ore-mc-heading" style={{ fontSize: '1.5rem' }}>
                Survival Template
              </div>
              <div style={{ fontSize: '1.3rem', color: '#d0d1d4' }}>
                9-slice --detailedCard* action surface
              </div>
            </DetailedCard.Information>
          </DetailedCard.Action>
          {variant === 'with_additional_action' && (
            <DetailedCard.AdditionalAction>
              <OreMaskIcon name="Edit" sizeRem={1.6} />
              <span style={{ marginLeft: '0.6rem', fontSize: '1.3rem' }}>Customize</span>
            </DetailedCard.AdditionalAction>
          )}
        </DetailedCard>
      </div>
    ),
  },
  {
    id: 'hero_media_card',
    name: 'HeroMediaCard',
    layer: 'menus',
    category: 'container',
    variants: ['text_left', 'text_right', 'borderless'],
    states: ['default', 'focused'],
    pcVsMobileNotes:
      'Two-column horizontal split on PC desktop; stacks vertically into single-column hero showcase when narrow=true.',
    render: ({ variant, state, narrow, themeScope }) => (
      <HeroMediaCard
        title="Vibrant Visuals Update"
        subtitle="Bedrock 1.26.71"
        description="Experience dynamic directional lighting, volumetric clouds, and crisp water reflections right out of the box."
        textSide={variant === 'text_right' ? 'right' : 'left'}
        showBorder={variant !== 'borderless'}
        interactive
        focused={state === 'focused'}
        narrow={narrow}
        collectionId={themeScope}
        buttonProps={{ label: 'Explore Features', role: 'primary' }}
      />
    ),
  },
  {
    id: 'world_card_and_list_item',
    name: 'WorldCardAndListItem',
    layer: 'menus',
    category: 'container',
    variants: ['world_card', 'world_list_item'],
    states: ['default', 'hardcore', 'hardcore_dead', 'experimental', 'hovered', 'focused', 'disabled'],
    pcVsMobileNotes:
      'PlayScreen uses 2-3 column WorldCard grid on wide PC screens and switches cleanly to single-column WorldListItem rows on narrow/mobile screens; includes Hardcore pulsing red border, HardcoreHeart, CloudSync, Experimental tag & Edit pencil button.',
    render: ({ variant, state, themeScope }) => {
      const isHardcore = state === 'hardcore' || state === 'hardcore_dead';
      const playerHasDied = state === 'hardcore_dead';
      const isExperimental = state === 'experimental';
      const forcedState =
        state === 'hovered' || state === 'focused' || state === 'disabled' ? state : 'default';

      const common = {
        title: isHardcore ? 'Hardcore Nether Run' : 'Main Survival SMP',
        subtitle: '1.26.71',
        dateText: 'Dec 27, 2026',
        sizeText: '64.2 MB',
        gameMode: isHardcore ? 'Hardcore' : 'Survival',
        isHardcore,
        playerHasDied,
        isExperimental,
        cloudSynced: true,
        isMultiplayerWorld: true,
        amountOfPlayersOnline: 3,
        capacity: 8,
        forcedState: forcedState as 'default' | 'hovered' | 'focused' | 'disabled',
        collectionId: themeScope,
      };

      if (variant === 'world_list_item') {
        return <WorldListItem {...common} />;
      }
      return (
        <div style={{ maxWidth: '30rem' }}>
          <WorldCard {...common} />
        </div>
      );
    },
  },
  {
    id: 'marketplace_content_card',
    name: 'MarketplaceContentCard',
    layer: 'menus',
    category: 'container',
    variants: ['on_sale_pass', 'standard'],
    states: ['default', 'hovered', 'focused', 'pressed'],
    pcVsMobileNotes:
      '16:9 thumbnail with 4 corner badge stacks offset by calc(var(--minBorderWidth)*-1), Minecoin gold shimmer PASS badge, and live sale countdown.',
    render: ({ variant, state, themeScope }) => (
      <div style={{ maxWidth: '26rem' }}>
        <MarketplaceContentCard
          item={variant === 'standard' ? SAMPLE_MARKETPLACE_ITEMS[1] : SAMPLE_MARKETPLACE_ITEMS[0]}
          forcedState={state as 'default' | 'hovered' | 'focused' | 'pressed'}
          collectionId={themeScope}
        />
      </div>
    ),
  },
  {
    id: 'responsive_shelf',
    name: 'ResponsiveShelf',
    layer: 'menus',
    category: 'container',
    variants: ['row-carousel', 'row-see-more', 'row'],
    states: ['default'],
    pcVsMobileNotes:
      'Equal-flex horizontal shelf (gap: 1.2rem); renders 3 tiles per page on PC desktop and automatically narrows to 2 tiles per page when narrow=true.',
    render: ({ variant = 'row-carousel', narrow, themeScope }) => (
      <ResponsiveShelf
        variant={variant as ResponsiveShelfVariant}
        title="Trending Marketplace Packs"
        items={SAMPLE_MARKETPLACE_ITEMS}
        narrow={narrow}
        renderItem={(item) => (
          <MarketplaceContentCard item={item} collectionId={themeScope} />
        )}
      />
    ),
  },

  /* ===================== FEEDBACK (12) ===================== */
  {
    id: 'banner',
    name: 'Banner',
    layer: 'menus',
    category: 'feedback',
    variants: ['informative', 'noticeTint', 'destructiveTint', 'successTint', 'neutral100', 'callout_9slice'],
    states: ['visible', 'dismissible', 'focused'],
    pcVsMobileNotes:
      'Full-width semantic status strip with 0.2rem border, 3.2rem icon/close targets, and optional --calloutBannerContainer* 9-slice framing.',
    render: ({ variant = 'informative', state = 'visible', themeScope }) => {
      const isCallout = variant === 'callout_9slice';
      const role: SemanticRole = isCallout ? 'neutral' : (variant as SemanticRole);
      return (
        <Banner
          role={role}
          callout={isCallout}
          focused={state === 'focused'}
          icon={variant === 'destructiveTint' || variant === 'noticeTint' ? 'Warning' : 'Information'}
          onClose={state === 'dismissible' ? () => undefined : undefined}
          collectionId={themeScope}
        >
          <Banner.Text>
            Cloud saves are synchronized for Bedrock 1.26.71.{' '}
            <Banner.Link>View Sync Log</Banner.Link>
          </Banner.Text>
        </Banner>
      );
    },
  },
  {
    id: 'inline_message',
    name: 'InlineMessage',
    layer: 'menus',
    category: 'feedback',
    variants: ['neutral80', 'neutral100', 'noticeTint'],
    states: ['default', 'focused'],
    pcVsMobileNotes:
      '1.2rem x 1.6rem padded message box with 0.2rem solid border and 1.6rem icon gutter; becomes TTS-focusable when no inner link exists.',
    render: ({ variant = 'neutral80', state = 'default', themeScope }) => (
      <InlineMessage
        role={variant as SemanticRole}
        icon={variant === 'noticeTint' ? 'Warning' : 'Information'}
        focusable
        focused={state === 'focused'}
        collectionId={themeScope}
      >
        <InlineMessage.Text>
          Enabling Experiments disables Achievements in this world permanently.
        </InlineMessage.Text>
        <InlineMessage.Link>Read FAQ</InlineMessage.Link>
      </InlineMessage>
    ),
  },
  {
    id: 'count_badge',
    name: 'CountBadge',
    layer: 'menus',
    category: 'feedback',
    variants: ['primary', 'destructive', 'informative', 'notice', 'dot'],
    states: ['default', 'overflow_99'],
    pcVsMobileNotes:
      'Compact 2rem min-width semantic pill (or 0.8rem x 1rem dot) with 0.2rem bottom shadow ledge; caps at +99.',
    render: ({ variant = 'primary', state = 'default', themeScope }) => (
      <div style={{ display: 'flex', alignItems: 'center', gap: '1.2rem' }}>
        <CountBadge
          role={variant === 'dot' ? 'destructive' : (variant as SemanticRole)}
          collectionId={themeScope}
        >
          {variant === 'dot' ? undefined : state === 'overflow_99' ? 142 : 7}
        </CountBadge>
        <span style={{ fontSize: '1.3rem', color: '#d0d1d4' }}>
          {variant === 'dot' ? 'Unread Dot' : state === 'overflow_99' ? 'Overflow capped (+99)' : 'Active count'}
        </span>
      </div>
    ),
  },
  {
    id: 'tag',
    name: 'Tag',
    layer: 'menus',
    category: 'feedback',
    variants: ['default', 'bordered', 'spacious', 'tag_list'],
    states: ['default'],
    pcVsMobileNotes:
      'Consumes --tagHeight (2rem), --tagPaddingX (0.4rem), and --tagSpaciousPaddingXAdd (0.4rem) across semantic tint roles.',
    render: ({ variant, themeScope }) => {
      if (variant === 'tag_list') {
        return (
          <TagList
            collectionId={themeScope}
            tags={[
              { label: 'Survival', role: 'primaryTint', icon: 'World', bordered: true },
              { label: 'Hardcore', role: 'destructiveTint', icon: 'HardcoreHeart', bordered: true },
              { label: 'Experimental', role: 'noticeTint', icon: 'Warning', bordered: true },
              { label: 'Add-On', role: 'neutralAlpha60', icon: 'AddOns' },
            ]}
          />
        );
      }
      return (
        <div style={{ display: 'flex', gap: '0.8rem', flexWrap: 'wrap' }}>
          <Tag
            role="primaryTint"
            icon="World"
            bordered={variant === 'bordered'}
            spacious={variant === 'spacious'}
            collectionId={themeScope}
          >
            Survival
          </Tag>
          <Tag
            role="destructiveTint"
            icon="HardcoreHeart"
            bordered={variant === 'bordered'}
            spacious={variant === 'spacious'}
            collectionId={themeScope}
          >
            Hardcore
          </Tag>
          <Tag
            role="noticeTint"
            bordered={variant === 'bordered'}
            spacious={variant === 'spacious'}
            collectionId={themeScope}
          >
            Experimental
          </Tag>
        </div>
      );
    },
  },
  {
    id: 'bubble',
    name: 'Bubble',
    layer: 'menus',
    category: 'feedback',
    variants: ['default'],
    states: ['default'],
    pcVsMobileNotes:
      '9-slice speech/container surface using all 8 --bubbleBaseDefault* tokens (4px source slices -> 0.8rem border widths).',
    render: ({ themeScope }) => (
      <Bubble collectionId={themeScope}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '1rem' }}>
          <OreMaskIcon name="Comment" sizeRem={2.2} />
          <span>9-slice Bubble container styled with --bubbleBaseDefault* tokens.</span>
        </div>
      </Bubble>
    ),
  },
  {
    id: 'tutorial_bubble',
    name: 'TutorialBubble',
    layer: 'menus',
    category: 'feedback',
    variants: ['bottom', 'top', 'left', 'right', 'none'],
    states: ['default', 'hide_side_edges'],
    pcVsMobileNotes:
      'Stepped pixel-art bordered callout bubble built from crisp 0.2rem stepped corner rows and directional pixel tail.',
    render: ({ variant = 'bottom', state = 'default', themeScope }) => (
      <div style={{ padding: '2rem', display: 'flex', justifyContent: 'center' }}>
        <TutorialBubble
          handleLocation={variant as TutorialBubbleHandleLocation}
          hideSideEdges={state === 'hide_side_edges'}
          collectionId={themeScope}
        >
          Tap Create New to start your first Bedrock 1.26.71 world!
        </TutorialBubble>
      </div>
    ),
  },
  {
    id: 'progress_bar',
    name: 'ProgressBar',
    layer: 'menus',
    category: 'feedback',
    variants: ['default', 'tall', 'thresholds', 'with_complement', 'hardcore_stepped'],
    states: ['determinate_65', 'determinate_25', 'determinate_92'],
    pcVsMobileNotes:
      '0.4rem default or 0.8rem tall progress meter supporting dynamic threshold colors, complement segment, and official hardcore stepped gradient.',
    render: ({ variant, state }) => {
      const pct = state === 'determinate_25' ? 25 : state === 'determinate_92' ? 92 : 65;
      return (
        <div style={{ display: 'flex', flexDirection: 'column', gap: '0.6rem' }}>
          <div style={{ fontSize: '1.2rem', color: '#d0d1d4' }}>Progress: {pct}%</div>
          <ProgressBar
            percentage={pct}
            tall={variant !== 'default'}
            steppedGradient={variant === 'hardcore_stepped'}
            fillColorThresholds={
              variant === 'thresholds'
                ? [
                    { minPercentage: 0, color: '#6cc349' },
                    { minPercentage: 50, color: '#ffe866' },
                    { minPercentage: 85, color: '#ff4d4d' },
                  ]
                : undefined
            }
            fillComplement={variant === 'with_complement' ? { percentage: 18, color: '#ffe866' } : undefined}
          />
        </div>
      );
    },
  },
  {
    id: 'loading_spinner',
    name: 'LoadingSpinner',
    layer: 'menus',
    category: 'feedback',
    variants: ['default_2rem', 'large_3rem'],
    states: ['spinning'],
    pcVsMobileNotes:
      'Official 2rem x 2rem pixelated animated GIF (/hbui/assets/animation-074ed0ba8c16bb30e36c.gif) with image-rendering: pixelated.',
    render: ({ variant }) => (
      <div style={{ display: 'flex', alignItems: 'center', gap: '1rem' }}>
        <LoadingSpinner sizeRem={variant === 'large_3rem' ? 3.2 : 2} />
        <span style={{ fontSize: '1.4rem', color: '#d0d1d4' }}>Loading resources...</span>
      </div>
    ),
  },
  {
    id: 'integrated_loading_pane',
    name: 'IntegratedLoadingPane',
    layer: 'menus',
    category: 'feedback',
    variants: ['default'],
    states: ['loading_spinner_pane', 'content_visible'],
    pcVsMobileNotes:
      'Hides content with display:none and mounts full-height translucent rgba(0,0,0,0.4) bordered box centering LoadingSpinner.',
    render: ({ state }) => (
      <div style={{ height: '14rem' }}>
        <IntegratedLoadingPane
          loading={state !== 'content_visible'}
          label="Syncing Realms subscriptions..."
        >
          <div style={{ padding: '1.4rem', backgroundColor: '#48494a', border: '0.2rem solid #1e1e1f', height: '100%' }}>
            Loaded Pane Content — 3 Active Realms Found
          </div>
        </IntegratedLoadingPane>
      </div>
    ),
  },
  {
    id: 'empty_state_message',
    name: 'EmptyStateMessage',
    layer: 'menus',
    category: 'feedback',
    variants: ['bordered', 'borderless'],
    states: ['default'],
    pcVsMobileNotes:
      'Centered illustration (max-width: 32rem), Minecraft Ten heading, dimmed copy, and responsive action button row (max-width: 52rem).',
    render: ({ variant, themeScope }) => (
      <EmptyStateMessage
        borderless={variant === 'borderless'}
        title="No Worlds Yet"
        text="Create a new world or import a .mcworld archive to start playing."
        collectionId={themeScope}
        buttons={[
          { label: 'Create New World', role: 'primary' },
          { label: 'Import World', role: 'secondary' },
        ]}
      />
    ),
  },
  {
    id: 'ping_and_player_indicators',
    name: 'PingAndPlayerIndicators',
    layer: 'menus',
    category: 'feedback',
    variants: ['ping_levels', 'searching_sprite', 'player_and_capacity'],
    states: ['high', 'medium', 'low', 'none', 'searching', 'full'],
    pcVsMobileNotes:
      'Signal mask icons + live 6-frame 700ms pingAnimation spritesheet (11.2rem x 2rem) + PlayerCountBadge & Full destructiveTint Tag.',
    render: ({ variant, state }) => {
      if (variant === 'searching_sprite' || state === 'searching') {
        return <PingIndicator pingStatus="searching" label="Pinging server..." />;
      }
      if (variant === 'player_and_capacity' || state === 'full') {
        return (
          <div style={{ display: 'flex', gap: '1.6rem', alignItems: 'center', flexWrap: 'wrap' }}>
            <PlayerCountBadge amountOfPlayersOnline={4} capacity={10} />
            <ServerCapacityIndicator
              playerCount={state === 'full' ? 10 : 7}
              maximumCapacity={10}
            />
          </div>
        );
      }
      const level: PingLevel =
        state === 'medium' || state === 'low' || state === 'none' ? state : 'high';
      return (
        <div style={{ display: 'flex', gap: '1.6rem', alignItems: 'center', flexWrap: 'wrap' }}>
          <PingIndicator pingStatus={level} label={`Ping: ${level.toUpperCase()}`} />
          <PlayerCountBadge amountOfPlayersOnline={6} capacity={10} />
        </div>
      );
    },
  },
  {
    id: 'input_legend',
    name: 'InputLegend',
    layer: 'menus',
    category: 'feedback',
    variants: ['menus_default', 'gameplay_transparent', 'swap_ab_xy'],
    states: ['visible', 'clickable', 'hidden'],
    pcVsMobileNotes:
      'CRITICAL PC vs Mobile: z-index: 99999 bar consuming all 13 --inputLegend* tokens; renders Xbox glyphs on Gamepad, Keyboard keycaps on Keyboard, Mouse icons on Mouse, and automatically hides on Touch!',
    render: ({ variant, state, inputMode }) => {
      const mode = normalizeInputMode(inputMode);
      return (
        <div style={{ display: 'flex', flexDirection: 'column', gap: '0.6rem' }}>
          {mode === 1 && (
            <div style={{ fontSize: '1.2rem', color: '#ffe866' }}>
              Touch inputMode active — InputLegend auto-hides on mobile touch devices (switch to Gamepad/Keyboard/Mouse to view).
            </div>
          )}
          <InputLegend
            contained
            visible={state !== 'hidden'}
            isClickable={state === 'clickable'}
            gameplayTransparent={variant === 'gameplay_transparent'}
            swapABButtons={variant === 'swap_ab_xy'}
            swapXYButtons={variant === 'swap_ab_xy'}
            inputMode={inputMode}
            left={[
              { button: 'A', label: 'Select' },
              { button: 'B', label: 'Back' },
              { button: 'Y', label: 'Edit' },
            ]}
            right={[
              { button: 'LB', label: 'Prev Tab' },
              { button: 'RB', label: 'Next Tab' },
            ]}
          />
        </div>
      );
    },
  },

  /* ===================== OVERLAY (8) ===================== */
  {
    id: 'overlay',
    name: 'Overlay',
    layer: 'menus',
    category: 'overlay',
    variants: ['neutral', 'neutral50', 'realms'],
    states: ['visible'],
    pcVsMobileNotes:
      'Full-bleed translucent backdrop scrim blocking pointer & touch interaction behind modals/drawers (neutral rgba(0,0,0,0.7), neutral50 rgba(0,0,0,0.5), realms rgba(5,0,41,0.7)).',
    render: ({ variant = 'neutral' }) => (
      <div
        style={{
          position: 'relative',
          height: '12rem',
          border: '0.2rem solid #1e1e1f',
          background: 'linear-gradient(135deg, #3c8527, #2e6be5)',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
        }}
      >
        <span style={{ fontSize: '1.6rem', color: '#ffffff' }}>Underlying Screen Content</span>
        <Overlay role={variant as OverlayRole}>
          <div
            style={{
              height: '100%',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              fontSize: '1.4rem',
              color: '#ffffff',
            }}
          >
            Overlay Scrim ({variant})
          </div>
        </Overlay>
      </div>
    ),
  },
  {
    id: 'modal',
    name: 'Modal',
    layer: 'menus',
    category: 'overlay',
    variants: ['form_controls', 'with_progress', 'with_lists', 'destructive', 'vertical_buttons'],
    states: ['mounted_visible', 'dismissing'],
    pcVsMobileNotes:
      'Centered max-width: 47.6rem dialog stack (z-index: 100/101) with TitleBar header, scrollable Content, and vertical/horizontal Buttons footer; traps gamepad focus & binds Escape/B.',
    render: (ctx) => <ModalInteractivePreview {...ctx} />,
  },
  {
    id: 'specialized_modals',
    name: 'SpecializedModals',
    layer: 'menus',
    category: 'overlay',
    variants: [
      'ErrorModal',
      'ProgressSpinnerModal',
      'ProfanityWarningModal',
      'ConfirmationRequestModal',
      'AsyncProgressModal',
      'PackDownloadProgressModal',
    ],
    states: ['cancellable', 'non_cancellable'],
    pcVsMobileNotes:
      'All 6 official Bedrock modal templates with exact data-testid hooks (async-modal-*, settings-confirmation-request-modal-accept-button).',
    render: ({ variant, state }) => {
      const cancellable = state !== 'non_cancellable';
      switch (variant) {
        case 'ErrorModal':
          return <ErrorModal contained onAction={() => undefined} onDismiss={() => undefined} />;
        case 'ProgressSpinnerModal':
          return <ProgressSpinnerModal contained onCancel={cancellable ? () => undefined : undefined} />;
        case 'ProfanityWarningModal':
          return <ProfanityWarningModal contained onClose={() => undefined} />;
        case 'ConfirmationRequestModal':
          return <ConfirmationRequestModal contained onAccept={() => undefined} onCancel={() => undefined} />;
        case 'AsyncProgressModal':
          return <AsyncProgressModal contained cancellable={cancellable} onCancel={() => undefined} />;
        case 'PackDownloadProgressModal':
        default:
          return (
            <PackDownloadProgressModal
              contained
              percentage={68}
              onCancel={cancellable ? () => undefined : undefined}
            />
          );
      }
    },
  },
  {
    id: 'wide_announcement_modal',
    name: 'WideAnnouncementModal',
    layer: 'menus',
    category: 'overlay',
    variants: ['with_specular', 'disable_specular'],
    states: ['visible'],
    pcVsMobileNotes:
      'Full-width grid-aligned announcement modal with hero banner art; switches between wide desktop grid width and compact mobile width when narrow=true.',
    render: ({ variant, narrow }) => (
      <WideAnnouncementModal
        contained
        narrow={narrow}
        disableSpecular={variant === 'disable_specular'}
        onCloseButtonClick={() => undefined}
      >
        <WideAnnouncementModal.Body>
          <div className="ore-mc-heading" style={{ fontSize: '1.8rem' }}>
            Welcome to Bedrock 1.26.71!
          </div>
          <div style={{ fontSize: '1.4rem', color: '#d0d1d4' }}>
            Explore new Copper Golems, Vibrant Visuals enhancements, and upgraded Realms Stories.
          </div>
        </WideAnnouncementModal.Body>
        <WideAnnouncementModal.Footer>
          <OreActionButton role="secondary">Maybe Later</OreActionButton>
          <OreActionButton role="primary">Explore Now</OreActionButton>
        </WideAnnouncementModal.Footer>
      </WideAnnouncementModal>
    ),
  },
  {
    id: 'modal_menu',
    name: 'ModalMenu',
    layer: 'menus',
    category: 'overlay',
    variants: ['flat', 'grouped'],
    states: ['open', 'item_disabled', 'closed'],
    pcVsMobileNotes:
      'Modal option picker backed by ScrollView & selectable rows; replaces desktop dropdown popovers on mobile touch & console gamepad.',
    render: (ctx) => <ModalMenuPreview {...ctx} />,
  },
  {
    id: 'drawer',
    name: 'Drawer',
    layer: 'menus',
    category: 'overlay',
    variants: ['right', 'left', 'top', 'bottom'],
    states: ['open', 'closed'],
    pcVsMobileNotes:
      'Exact 275ms ease-in-out transform slide & 275ms ease-out backdrop opacity (z-index: 5) with ui.drawer_open / ui.drawer_close audio.',
    render: (ctx) => <DrawerPreview {...ctx} />,
  },
  {
    id: 'tooltip',
    name: 'Tooltip',
    layer: 'menus',
    category: 'overlay',
    variants: ['top', 'bottom'],
    states: ['visible', 'interactive_hover'],
    pcVsMobileNotes:
      'Dark bordered floating tooltip with 0.4rem offset rgba(0,0,0,0.4) drop shadow and 200ms pop-in; triggers on mouse hover AND keyboard/gamepad focus.',
    render: ({ variant, state }) => (
      <TooltipProvider>
        <div style={{ padding: '4.4rem 2rem', display: 'flex', justifyContent: 'center' }}>
          <TooltipZone>
            <TooltipTrigger
              id="gallery-tip"
              placement={variant === 'bottom' ? 'bottom' : 'top'}
              forceVisible={state === 'visible' ? true : undefined}
              text="Hardcore Mode: Single life, Hard difficulty locked."
            >
              <OreActionButton role="secondary">
                {state === 'visible' ? 'Target Element (Tooltip Visible)' : 'Hover or Focus Me'}
              </OreActionButton>
            </TooltipTrigger>
          </TooltipZone>
        </div>
      </TooltipProvider>
    ),
  },
  {
    id: 'texture_preloader',
    name: 'TexturePreloader',
    layer: 'menus',
    category: 'overlay',
    variants: ['chunk_2', 'chunk_1'],
    states: ['chunk_loading', 'loaded'],
    pcVsMobileNotes:
      'Offscreen #preload-textures utility mounting chunkSize background-image nodes incrementally to warm texture cache before transitions.',
    render: (ctx) => <TexturePreloaderPreview {...ctx} />,
  },
];
