import React, { useState } from 'react';
import { createFacet } from '../../core/facet';
import {
  MENUS_ICON_NAMES,
  MENUS_ICONS_WITH_SMALL_VARIANT,
  type MenusIconName,
} from '../../generated/icons_menus';
import {
  Button,
  IconButton,
  Link,
  NavigationActionButtons,
  NineSliceButton,
  NineSlicePressable,
  Pressable,
  SquareIconButton,
  TextFieldButton,
  type ButtonVariant,
  type NineSlicePressableVariant,
} from './actions';
import {
  BaseTextField,
  KeybindInputField,
  ProfanityFilteredTextField,
  Slider,
  TextField,
  type BaseTextFieldForcedState,
} from './inputs';
import {
  CenteredPageLayout,
  Divider,
  Grid,
  OptionPanel,
  PanelWithAction,
  ResponsiveGrid,
  SafeAreaProviderAndOverlay,
  Spacing,
  VanillaScreenLayout,
  type SpacingSize,
} from './layout';
import {
  AnimatedGifImage,
  AsyncImage,
  BackgroundImage,
  ButtonIcon,
  HighlightIcon,
  Icon,
  Image,
  PaperDoll,
  PlayerAvatar,
  QRCode,
  SpriteAnimation,
  VideoPreview,
  type ButtonIconGamepadFamily,
  type PlayerAvatarStatus,
  type PlayerAvatarVariant,
  type TouchControlSchemeId,
} from './media';
import {
  DragAndDrop,
  DraggableItem,
  FloatingFocusIndicator,
  FocusBorder,
  FocusContainer,
  InputLegendRegistryProvider,
  InteractivePrimitive,
  LightingEffect,
  MenusInputModeProvider,
  ScreenTransition,
  SemanticTokenProvider,
  Shortcut,
  useInputLegendEntries,
  type InteractiveForcedState,
} from './primitives';
import {
  BaseDropdown,
  BaseSwitch,
  Checkbox,
  CheckboxRow,
  Dropdown,
  RadioBox,
  RadioGroup,
  Switch,
  ToggleButton,
  Toggles,
  ToggleSkeleton,
} from './selection';
import {
  EllipsisText,
  FormLabelAndDescription,
  InlineParagraph,
  TYPOGRAPHY_TYPES,
  Typography,
  type TypographyType,
} from './typography';

export interface T1GalleryRenderContext {
  variant?: string;
  state?: string;
  inputMode: 'mouse' | 'keyboard' | 'touch' | 'gamepad';
  themeScope?: string;
  narrow?: boolean;
}

export interface T1GallerySpec {
  id: string;
  name: string;
  layer: 'menus' | 'gameplay_react' | 'ddui' | 'gameplay_solid' | 'editor';
  category: string;
  variants?: string[];
  states?: string[];
  pcVsMobileNotes?: string;
  render: (ctx: T1GalleryRenderContext) => React.ReactNode;
}

function GalleryStage({
  ctx,
  children,
}: {
  readonly ctx: T1GalleryRenderContext;
  readonly children: React.ReactNode;
}): React.ReactElement {
  return (
    <MenusInputModeProvider inputMode={ctx.inputMode}>
      <SemanticTokenProvider collection={ctx.themeScope || 'vanilla'}>
        <div
          style={{
            width: '100%',
            maxWidth: ctx.narrow ? '38rem' : '100%',
            transition: 'max-width 180ms ease',
          }}
        >
          {children}
        </div>
      </SemanticTokenProvider>
    </MenusInputModeProvider>
  );
}

/* ==================== Interactive Mini-Demo Wrappers ==================== */

function FloatingFocusDemo({ variant }: { readonly variant: 'default' | 'inverted' }): React.ReactElement {
  const [idx, setIdx] = useState(0);
  const rects = [
    { left: 4, top: 4, width: 112, height: 42 },
    { left: 128, top: 4, width: 128, height: 42 },
    { left: 268, top: 4, width: 108, height: 42 },
  ];
  const r = rects[idx];
  return (
    <FloatingFocusIndicator
      clientX={r.left}
      clientY={r.top}
      width={r.width}
      height={r.height}
      variant={variant}
      style={{ minHeight: '5.6rem', padding: '0.6rem', backgroundColor: '#313233' }}
    >
      <div style={{ display: 'flex', flexDirection: 'row', gap: '1.2rem' }}>
        {['Play', 'Marketplace', 'Settings'].map((label, i) => (
          <Button
            key={label}
            variant={i === 0 ? 'primary' : 'secondary'}
            onClick={() => setIdx(i)}
            style={{ width: i === 1 ? '12.4rem' : '10.6rem' }}
          >
            {label}
          </Button>
        ))}
      </div>
    </FloatingFocusIndicator>
  );
}

function ShortcutDemoInner(): React.ReactElement {
  const [hits, setHits] = useState(0);
  const entries = useInputLegendEntries();
  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '0.8rem' }}>
      <Shortcut
        options={{ key: 'k', button: 'Y', inputLegend: 'Quick Action (Press K)' }}
        onClick={() => setHits((h) => h + 1)}
      />
      <OptionPanel>
        <Typography type="body">Press keyboard [K] or click trigger. Activations: §a{hits}</Typography>
        <Spacing size={1} />
        <div style={{ display: 'flex', flexDirection: 'row', gap: '0.8rem', flexWrap: 'wrap' }}>
          {entries.map((e) => (
            <span
              key={e.id}
              style={{
                padding: '0.3rem 0.8rem',
                backgroundColor: '#242425',
                border: '0.2rem solid #1e1e1f',
                fontSize: '1.3rem',
              }}
            >
              [{e.key?.toUpperCase() ?? e.button}] {e.label}
            </span>
          ))}
        </div>
      </OptionPanel>
    </div>
  );
}

function DragAndDropDemo(): React.ReactElement {
  const [packs, setPacks] = useState([
    { id: 'pack-1', name: 'Vibrant Visuals Shaders' },
    { id: 'pack-2', name: 'Actions & Stuff 1.4' },
    { id: 'pack-3', name: 'Vanilla Ore UI 1.26.71' },
  ]);

  const reorder = (fromId: string, toId: string): void => {
    setPacks((prev) => {
      const fromIdx = prev.findIndex((p) => p.id === fromId);
      const toIdx = prev.findIndex((p) => p.id === toId);
      if (fromIdx < 0 || toIdx < 0 || fromIdx === toIdx) return prev;
      const next = [...prev];
      const [moved] = next.splice(fromIdx, 1);
      next.splice(toIdx, 0, moved);
      return next;
    });
  };

  const moveDelta = (id: string, delta: -1 | 1): void => {
    setPacks((prev) => {
      const idx = prev.findIndex((p) => p.id === id);
      const target = idx + delta;
      if (idx < 0 || target < 0 || target >= prev.length) return prev;
      const next = [...prev];
      const [moved] = next.splice(idx, 1);
      next.splice(target, 0, moved);
      return next;
    });
  };

  return (
    <DragAndDrop onReorder={reorder} onMoveDelta={moveDelta}>
      <div style={{ display: 'flex', flexDirection: 'column', gap: '0.6rem' }}>
        {packs.map((pack, i) => (
          <DraggableItem key={pack.id} id={pack.id}>
            <Icon name="DragAndDrop" role="neutral" />
            <Typography type="body" style={{ flex: 1 }}>
              #{i + 1} {pack.name}
            </Typography>
            <SquareIconButton
              icon="ArrowUp"
              disabled={i === 0}
              onClick={() => moveDelta(pack.id, -1)}
            />
            <SquareIconButton
              icon="ArrowDown"
              disabled={i === packs.length - 1}
              onClick={() => moveDelta(pack.id, 1)}
            />
          </DraggableItem>
        ))}
      </div>
    </DragAndDrop>
  );
}

function ScreenTransitionDemo({
  variant,
}: {
  readonly variant: 'instant' | 'fade' | 'slide';
}): React.ReactElement {
  const [visible, setVisible] = useState(true);
  const [inverse, setInverse] = useState(false);
  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
      <div style={{ display: 'flex', flexDirection: 'row', gap: '0.8rem' }}>
        <Button variant="primary" onClick={() => setVisible((v) => !v)}>
          {visible ? 'Exit Screen' : 'Enter Screen'}
        </Button>
        <Button variant="secondary" onClick={() => setInverse((v) => !v)}>
          Direction: {inverse ? 'Pop (Inverse)' : 'Push'}
        </Button>
      </div>
      <div style={{ minHeight: '9rem', border: '0.2rem solid #1e1e1f', backgroundColor: '#242425', padding: '0.8rem' }}>
        <ScreenTransition visible={visible} variant={variant} inverse={inverse}>
          <OptionPanel>
            <Typography type="header5A">Transitioning Panel ({variant})</Typography>
            <Typography type="captionShort" variant="dimmer">
              Respects core.animation.screenAnimationEnabled
            </Typography>
          </OptionPanel>
        </ScreenTransition>
      </div>
    </div>
  );
}

function HighlightIconDemo({
  variant,
  initialSelected,
}: {
  readonly variant: 'small' | 'large';
  readonly initialSelected: boolean;
}): React.ReactElement {
  const [selected, setSelected] = useState(initialSelected);
  return (
    <div style={{ display: 'flex', flexDirection: 'row', alignItems: 'center', gap: '1.6rem' }}>
      <HighlightIcon
        iconSrc="/hbui/assets/World-c4d7e28b02a3ff918f13.png"
        variant={variant}
        selected={selected}
        border
      />
      <Button variant="secondary" onClick={() => setSelected((s) => !s)}>
        {selected ? 'Replay Sheen' : 'Trigger 8-Frame Sheen'}
      </Button>
    </div>
  );
}

function VanillaScreenLayoutDemo({
  disableBack,
}: {
  readonly disableBack: boolean;
}): React.ReactElement {
  const [debugOpen, setDebugOpen] = useState(false);
  return (
    <VanillaScreenLayout
      title="Edit World"
      disableBackButton={disableBack}
      onBack={() => undefined}
      friendsDrawer={<Typography type="body">3 Friends Online</Typography>}
      debugDrawer={<Typography type="captionShort">Ore UI 1.26.71 Debug Telemetry</Typography>}
      toggleDebugDrawer={() => setDebugOpen((o) => !o)}
      isDebugDrawerOpen={debugOpen}
      footer={
        <>
          <Typography type="captionShort" variant="dimmer">
            Storage: 42.8 MB
          </Typography>
          <Button variant="primary">Play World</Button>
        </>
      }
    >
      <OptionPanel>
        <Typography type="body">Standard full-screen menu scaffold with NavigationBar, Drawers, and Footer.</Typography>
      </OptionPanel>
    </VanillaScreenLayout>
  );
}

/* ==================== All 58 Menus Core T1 Gallery Specs ==================== */

const SAMPLE_SPACING_FACET = createFacet<SpacingSize>({ initialValue: 4 });

export const MENUS_CORE_GALLERY_ITEMS: T1GallerySpec[] = [
  /* ---------- primitive (9) ---------- */
  {
    id: 'interactive_primitive',
    name: 'InteractivePrimitive',
    layer: 'menus',
    category: 'primitive',
    variants: ['div', 'span', 'maybe_static'],
    states: ['default', 'hovered', 'focused', 'pressed', 'disabled', 'long_pressed'],
    pcVsMobileNotes:
      'Hover state disabled in Touch mode; long-press timer active on Touch/Gamepad; spatial focus node active on Keyboard/Gamepad.',
    render: (ctx) => {
      const st = (ctx.state ?? 'default') as InteractiveForcedState;
      const isStatic = ctx.variant === 'maybe_static';
      return (
        <GalleryStage ctx={ctx}>
          <InteractivePrimitive.Maybe
            isInteractive={!isStatic}
            tag={ctx.variant === 'span' ? 'span' : 'div'}
            forceState={st}
            className="ore-option-panel ore-option-panel--bordered vanilla-neutral-background-interactive vanilla-neutral-border-interactive"
            style={{ padding: '1.2rem 1.6rem' }}
          >
            <FocusBorder role="neutral" forceVisible={st === 'focused'} />
            <Typography type="body" interactive>
              InteractivePrimitive ({ctx.variant ?? 'div'} · {st})
            </Typography>
          </InteractivePrimitive.Maybe>
        </GalleryStage>
      );
    },
  },
  {
    id: 'focus_border',
    name: 'FocusBorder',
    layer: 'menus',
    category: 'primitive',
    variants: ['outside', 'edge', 'inside', 'textured'],
    states: ['focused', 'hidden'],
    pcVsMobileNotes:
      'Automatically visible in Keyboard/Gamepad modes on focused elements; suppressed on Mouse/Touch unless forced.',
    render: (ctx) => {
      const v = ctx.variant ?? 'outside';
      const inset = v === 'edge' ? 'edge' : v === 'inside' ? 'inside' : 'outside';
      const forceVisible = ctx.state !== 'hidden';
      return (
        <GalleryStage ctx={ctx}>
          <div style={{ padding: '1rem' }}>
            <div
              className="vanilla-neutral80-background vanilla-neutral-border"
              style={{ position: 'relative', border: '0.2rem solid', padding: '1.2rem 1.6rem' }}
            >
              <FocusBorder
                role="neutral"
                inset={inset}
                hasTexture={v === 'textured'}
                forceVisible={forceVisible}
              />
              <Typography type="body">
                FocusBorder ({v} · {ctx.inputMode})
              </Typography>
            </div>
          </div>
        </GalleryStage>
      );
    },
  },
  {
    id: 'floating_focus_indicator',
    name: 'FloatingFocusIndicator',
    layer: 'menus',
    category: 'primitive',
    variants: ['default', 'inverted'],
    states: ['active', 'tracking_target_rect'],
    pcVsMobileNotes:
      '80ms ease-in-out tracking bracket ring using official --floatingFocusIndicator* 9-slice sprites; suppresses static child FocusBorders when active.',
    render: (ctx) => (
      <GalleryStage ctx={ctx}>
        <FloatingFocusDemo variant={ctx.variant === 'inverted' ? 'inverted' : 'default'} />
      </GalleryStage>
    ),
  },
  {
    id: 'focus_container',
    name: 'FocusContainer',
    layer: 'menus',
    category: 'primitive',
    variants: ['landmark', 'group', 'scroll'],
    states: ['enabled', 'focus_bound', 'disabled'],
    pcVsMobileNotes:
      'Traps directional focus inside modals/drawers (shouldBindFocus) and auto-scrolls focused nodes into view on Gamepad/Keyboard.',
    render: (ctx) => {
      const variant = (ctx.variant as 'landmark' | 'group' | 'scroll') ?? 'landmark';
      return (
        <GalleryStage ctx={ctx}>
          <FocusContainer
            variant={variant}
            shouldBindFocus={ctx.state === 'focus_bound'}
            disabled={ctx.state === 'disabled'}
            style={{
              gap: '0.8rem',
              padding: '1.2rem',
              backgroundColor: '#313233',
              border: '0.2rem solid #1e1e1f',
              maxHeight: variant === 'scroll' ? '14rem' : undefined,
            }}
          >
            <Typography type="sectionHeader">FocusContainer ({variant})</Typography>
            <Button variant="primary" gamepadAlias="fc-1">
              Action One
            </Button>
            <Button variant="secondary" gamepadAlias="fc-2">
              Action Two
            </Button>
            {variant === 'scroll' && (
              <Button variant="secondary" gamepadAlias="fc-3">
                Action Three (Scrolls Into View)
              </Button>
            )}
          </FocusContainer>
        </GalleryStage>
      );
    },
  },
  {
    id: 'shortcut',
    name: 'Shortcut',
    layer: 'menus',
    category: 'primitive',
    variants: ['keyboard_and_gamepad'],
    states: ['enabled', 'disabled'],
    pcVsMobileNotes:
      'Binds global/scoped keyboard & gamepad shortcuts and registers prompts into bottom InputLegend bar.',
    render: (ctx) => (
      <GalleryStage ctx={ctx}>
        <InputLegendRegistryProvider>
          <ShortcutDemoInner />
        </InputLegendRegistryProvider>
      </GalleryStage>
    ),
  },
  {
    id: 'lighting_effect',
    name: 'LightingEffect',
    layer: 'menus',
    category: 'primitive',
    variants: ['bevel', 'specular', 'bevel_reversed', 'thin'],
    states: ['default', 'hovered', 'pressed'],
    pcVsMobileNotes:
      'Non-interactive 0.2rem (or var(--minBorderWidth) when thin) 3D pixel bevel/specular edge overlay.',
    render: (ctx) => {
      const v = ctx.variant ?? 'bevel';
      const effect = v === 'specular' ? 'specular' : 'bevel';
      return (
        <GalleryStage ctx={ctx}>
          <div style={{ display: 'flex', gap: '1.2rem', flexWrap: 'wrap' }}>
            {(['primary', 'secondary', 'destructive', 'neutral'] as const).map((r) => (
              <div
                key={r}
                className={`vanilla-${r}-background vanilla-${r}-border ${ctx.state ?? ''}`}
                style={{
                  position: 'relative',
                  width: '12rem',
                  height: '5.2rem',
                  border: '0.2rem solid',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                }}
              >
                <LightingEffect
                  effect={effect}
                  role={r}
                  reversed={v === 'bevel_reversed'}
                  thin={v === 'thin'}
                />
                <Typography type="captionShort" role={r}>
                  {r} ({v})
                </Typography>
              </div>
            ))}
          </div>
        </GalleryStage>
      );
    },
  },
  {
    id: 'drag_and_drop',
    name: 'DragAndDrop',
    layer: 'menus',
    category: 'primitive',
    variants: ['pointer_and_gamepad_reorder'],
    states: ['idle', 'dragging'],
    pcVsMobileNotes:
      'Supports pointer drag-and-drop AND Keyboard/Gamepad lift-move-drop (Space/Enter to lift, Up/Down to reorder, Escape to cancel).',
    render: (ctx) => (
      <GalleryStage ctx={ctx}>
        <DragAndDropDemo />
      </GalleryStage>
    ),
  },
  {
    id: 'screen_transition',
    name: 'ScreenTransition',
    layer: 'menus',
    category: 'primitive',
    variants: ['slide', 'fade', 'instant'],
    states: ['entering', 'entered', 'exiting'],
    pcVsMobileNotes:
      'Uses exact Bedrock slide/fade @keyframes and degrades cleanly to instant when screenAnimationEnabled is OFF.',
    render: (ctx) => (
      <GalleryStage ctx={ctx}>
        <ScreenTransitionDemo
          variant={(ctx.variant as 'slide' | 'fade' | 'instant') ?? 'slide'}
        />
      </GalleryStage>
    ),
  },
  {
    id: 'semantic_token_provider',
    name: 'SemanticTokenProvider',
    layer: 'menus',
    category: 'primitive',
    variants: ['vanilla', 'realms', 'marketplace', 'marketplacePass'],
    states: ['default'],
    pcVsMobileNotes:
      'Scopes semantic CSS token collection + role across subtrees (vanilla green, realms purple, marketplace gold).',
    render: (ctx) => {
      const col = ctx.variant ?? ctx.themeScope ?? 'realms';
      return (
        <GalleryStage ctx={ctx}>
          <SemanticTokenProvider collection={col}>
            <OptionPanel>
              <Typography type="sectionHeader">Collection: {col}</Typography>
              <Spacing size={2} />
              <div style={{ display: 'flex', gap: '0.8rem', flexWrap: 'wrap' }}>
                <Button variant="primary">Primary ({col})</Button>
                <Button variant="secondary">Secondary</Button>
                <Button variant="destructive">Destructive</Button>
              </div>
            </OptionPanel>
          </SemanticTokenProvider>
        </GalleryStage>
      );
    },
  },

  /* ---------- typography (4) ---------- */
  {
    id: 'typography',
    name: 'Typography',
    layer: 'menus',
    category: 'typography',
    variants: ['all_21_presets', 'formatting_codes', 'header1A', 'header3', 'body', 'primaryButton'],
    states: ['default', 'shadow', 'disabled'],
    pcVsMobileNotes:
      'Rem-scaled from html font-size = 5 * guiScale px (0.2rem = 1 logical px) with Noto Sans locale fallback.',
    render: (ctx) => {
      const v = ctx.variant ?? 'all_21_presets';
      const shadow = ctx.state === 'shadow';
      const disabled = ctx.state === 'disabled';
      return (
        <GalleryStage ctx={ctx}>
          <OptionPanel>
            {v === 'formatting_codes' ? (
              <div style={{ display: 'flex', flexDirection: 'column', gap: '0.6rem' }}>
                <Typography type="header4A" shadow>
                  §aGreen §bAqua §eYellow §cRed §dPurple §gMinecoin
                </Typography>
                <Typography type="body" shadow={shadow}>
                  §lBold §r§oItalic §r§sDiamond §qEmerald §uAmethyst §vResin §mRedstone §kObf
                </Typography>
              </div>
            ) : v === 'all_21_presets' ? (
              <div style={{ display: 'flex', flexDirection: 'column', gap: '0.4rem', maxHeight: '28rem', overflowY: 'auto' }}>
                {TYPOGRAPHY_TYPES.map((t) => (
                  <Typography key={t} type={t} shadow={shadow} disabled={disabled}>
                    {t} — Minecraft Ore UI 1.26.71
                  </Typography>
                ))}
              </div>
            ) : (
              <Typography type={v as TypographyType} shadow={shadow} disabled={disabled}>
                {v}: §gMinecraft §fBedrock §a1.26.71
              </Typography>
            )}
          </OptionPanel>
        </GalleryStage>
      );
    },
  },
  {
    id: 'ellipsis_text',
    name: 'EllipsisText',
    layer: 'menus',
    category: 'typography',
    variants: ['default', 'with_tooltip'],
    states: ['normal', 'truncated_with_tooltip'],
    pcVsMobileNotes:
      'WithTooltip measures scrollWidth > clientWidth and displays full text on hover (PC) or focus (Keyboard/Gamepad).',
    render: (ctx) => (
      <GalleryStage ctx={ctx}>
        <div style={{ width: '22rem', padding: '1rem', backgroundColor: '#313233', border: '0.2rem solid #1e1e1f' }}>
          {ctx.variant === 'with_tooltip' || ctx.state === 'truncated_with_tooltip' ? (
            <EllipsisText.WithTooltip forceTooltipOpen={ctx.state === 'truncated_with_tooltip'}>
              Survival Realm — Ancient Deep Dark Stronghold Expedition 1.26.71
            </EllipsisText.WithTooltip>
          ) : (
            <EllipsisText>
              Survival Realm — Ancient Deep Dark Stronghold Expedition 1.26.71
            </EllipsisText>
          )}
        </div>
      </GalleryStage>
    ),
  },
  {
    id: 'inline_paragraph',
    name: 'InlineParagraph',
    layer: 'menus',
    category: 'typography',
    variants: ['default'],
    states: ['default'],
    pcVsMobileNotes: 'Zero-margin baseline wrapper combining inline Typography spans, Icons, and Links.',
    render: (ctx) => (
      <GalleryStage ctx={ctx}>
        <OptionPanel>
          <InlineParagraph>
            <Typography tag="span" type="body">
              Join friends on{' '}
            </Typography>
            <Icon name="RealmsSwirl" role="primaryTint" width="1.8rem" height="1.8rem" style={{ verticalAlign: 'middle' }} />{' '}
            <Typography tag="span" type="body" fontWeight="bold">
              §dMinecraft Realms Plus§r
            </Typography>{' '}
            <Typography tag="span" type="body">
              or read the{' '}
            </Typography>
            <Link>Community Guidelines</Link>.
          </InlineParagraph>
        </OptionPanel>
      </GalleryStage>
    ),
  },
  {
    id: 'form_label_and_description',
    name: 'FormLabelAndDescription',
    layer: 'menus',
    category: 'typography',
    variants: ['default', 'transparent', 'indented'],
    states: ['default', 'disabled'],
    pcVsMobileNotes:
      'FormFieldWrapper makes disabled fields focusable under screen-reader narration so disabledReason can be read.',
    render: (ctx) => (
      <GalleryStage ctx={ctx}>
        <FormLabelAndDescription
          label="World Seed"
          description="Leave blank to generate a random Overworld seed."
          transparent={ctx.variant === 'transparent'}
          indented={ctx.variant === 'indented'}
          disabled={ctx.state === 'disabled'}
          disabledNarrationText="Cannot edit seed after world creation"
        >
          <Typography type="captionShort" variant="dimmest">
            [Form Control Slot]
          </Typography>
        </FormLabelAndDescription>
      </GalleryStage>
    ),
  },

  /* ---------- layout (9) ---------- */
  {
    id: 'spacing',
    name: 'Spacing',
    layer: 'menus',
    category: 'layout',
    variants: ['scale_1_to_8', 'facet_reactive'],
    states: ['static', 'facet_reactive'],
    pcVsMobileNotes: 'Exact 0.4rem step scale (0.4rem -> 6.4rem) scaling proportionally with guiScale.',
    render: (ctx) => (
      <GalleryStage ctx={ctx}>
        <OptionPanel>
          {ctx.variant === 'facet_reactive' ? (
            <div style={{ display: 'flex', alignItems: 'center' }}>
              <span style={{ background: '#3c8527', padding: '0.4rem 0.8rem' }}>A</span>
              <Spacing.Facet size={SAMPLE_SPACING_FACET} />
              <span style={{ background: '#3c8527', padding: '0.4rem 0.8rem' }}>B (Facet size=4)</span>
            </div>
          ) : (
            <div style={{ display: 'flex', flexDirection: 'column', gap: '0.4rem' }}>
              {([1, 2, 3, 4, 5, 6, 7, 8] as const).map((sz) => (
                <div key={sz} style={{ display: 'flex', alignItems: 'center', gap: '0.8rem' }}>
                  <Typography type="captionShort" style={{ width: '6rem' }}>
                    size={sz}
                  </Typography>
                  <div style={{ backgroundColor: '#6cc349' }}>
                    <Spacing size={sz} />
                  </div>
                </div>
              ))}
            </div>
          )}
        </OptionPanel>
      </GalleryStage>
    ),
  },
  {
    id: 'divider',
    name: 'Divider',
    layer: 'menus',
    category: 'layout',
    variants: ['horizontal', 'reversed', 'vertical'],
    states: ['default'],
    pcVsMobileNotes: '2-tone pixel seam (0.2rem horizontal, 0.4rem vertical nav) using semantic bevel.',
    render: (ctx) => (
      <GalleryStage ctx={ctx}>
        <OptionPanel>
          {ctx.variant === 'vertical' ? (
            <div style={{ display: 'flex', flexDirection: 'row', alignItems: 'center', gap: '1.2rem', height: '4rem' }}>
              <Typography type="body">Left</Typography>
              <Divider orientation="vertical" />
              <Typography type="body">Right</Typography>
            </div>
          ) : (
            <div style={{ display: 'flex', flexDirection: 'column', gap: '1.2rem' }}>
              <Typography type="body">Above Divider</Typography>
              <Divider reversed={ctx.variant === 'reversed'} />
              <Typography type="body">Below Divider</Typography>
            </div>
          )}
        </OptionPanel>
      </GalleryStage>
    ),
  },
  {
    id: 'grid',
    name: 'Grid',
    layer: 'menus',
    category: 'layout',
    variants: ['wide_12col', 'narrow_8col', 'no_gutters'],
    states: ['wide', 'narrow'],
    pcVsMobileNotes:
      '12 columns on desktop (2.4rem outer padding) switching automatically to 8 columns on narrow/mobile viewports (0.8rem outer padding).',
    render: (ctx) => {
      const narrow = ctx.narrow || ctx.variant === 'narrow_8col' || ctx.state === 'narrow';
      return (
        <GalleryStage ctx={ctx}>
          <Grid narrow={narrow} noGutters={ctx.variant === 'no_gutters'}>
            <Grid.Row>
              <Grid.Column wideSize={4} narrowSize={4}>
                <OptionPanel compact>
                  <Typography type="captionShort">Col A (4/{narrow ? 8 : 12})</Typography>
                </OptionPanel>
              </Grid.Column>
              <Grid.Column wideSize={4} narrowSize={4}>
                <OptionPanel compact>
                  <Typography type="captionShort">Col B (4/{narrow ? 8 : 12})</Typography>
                </OptionPanel>
              </Grid.Column>
              <Grid.Column wideSize={4} narrowSize={8}>
                <OptionPanel compact>
                  <Typography type="captionShort">Col C ({narrow ? '8/8' : '4/12'})</Typography>
                </OptionPanel>
              </Grid.Column>
            </Grid.Row>
          </Grid>
        </GalleryStage>
      );
    },
  },
  {
    id: 'responsive_column_grid',
    name: 'ResponsiveGrid',
    layer: 'menus',
    category: 'layout',
    variants: ['paginated', 'unpaginated'],
    states: ['default', 'loading_continuation', 'empty'],
    pcVsMobileNotes:
      'Probes available container width against 18rem tile basis; binds LB/RB bumper pagination on Gamepad.',
    render: (ctx) => {
      const items =
        ctx.state === 'empty'
          ? []
          : ['Overworld', 'Nether', 'The End', 'Deep Dark', 'Trial Chambers', 'Pale Garden', 'Cherry Grove', 'Lush Caves'];
      return (
        <GalleryStage ctx={ctx}>
          <ResponsiveGrid
            items={items}
            enablePagination={ctx.variant !== 'unpaginated'}
            itemsPerPage={4}
            hasPendingContinuation={ctx.state === 'loading_continuation'}
            renderItem={(name) => (
              <OptionPanel compact style={{ width: '100%' }}>
                <Typography type="sectionHeader">{name}</Typography>
                <Typography type="captionShort" variant="dimmer">
                  Biome Card
                </Typography>
              </OptionPanel>
            )}
          />
        </GalleryStage>
      );
    },
  },
  {
    id: 'option_panel',
    name: 'OptionPanel',
    layer: 'menus',
    category: 'layout',
    variants: ['default', 'compact', 'indented', 'transparent'],
    states: ['default', 'focused', 'disabled'],
    pcVsMobileNotes: 'Standard settings row container; supports IndentProvider nesting and focusable narration mode.',
    render: (ctx) => (
      <GalleryStage ctx={ctx}>
        <OptionPanel
          compact={ctx.variant === 'compact'}
          indented={ctx.variant === 'indented'}
          isTransparent={ctx.variant === 'transparent'}
          focusable={ctx.state === 'focused'}
          disabled={ctx.state === 'disabled'}
        >
          <Typography type="body">OptionPanel ({ctx.variant ?? 'default'})</Typography>
          <Typography type="captionShort" variant="dimmer">
            Semantic panel surface with 0.2rem border and bevel lighting.
          </Typography>
        </OptionPanel>
      </GalleryStage>
    ),
  },
  {
    id: 'panel_with_action',
    name: 'PanelWithAction',
    layer: 'menus',
    category: 'layout',
    variants: ['right', 'bottom', 'stacked'],
    states: ['default'],
    pcVsMobileNotes: 'Auto-adapts to bottom-stacked buttons on narrow/mobile screens.',
    render: (ctx) => (
      <GalleryStage ctx={ctx}>
        <PanelWithAction
          title="Delete World"
          description="Permanently remove this world and all local backups."
          buttonPosition={ctx.narrow || ctx.variant === 'bottom' ? 'bottom' : 'right'}
          stackedButtons={ctx.variant === 'stacked'}
          buttons={
            <>
              <Button variant="secondary">Export</Button>
              <Button variant="destructive">Delete</Button>
            </>
          }
        />
      </GalleryStage>
    ),
  },
  {
    id: 'centered_page_layout',
    name: 'CenteredPageLayout',
    layer: 'menus',
    category: 'layout',
    variants: ['narrow', 'wide', 'transparent', 'no_border'],
    states: ['default'],
    pcVsMobileNotes: 'Centered modal-like page card (max-width: 80rem narrow) with Back shortcut.',
    render: (ctx) => (
      <GalleryStage ctx={ctx}>
        <CenteredPageLayout
          title="Create New World"
          narrow={ctx.variant !== 'wide'}
          transparent={ctx.variant === 'transparent'}
          noBorder={ctx.variant === 'no_border'}
          footer={
            <>
              <Button variant="secondary">Cancel</Button>
              <Button variant="primary">Create</Button>
            </>
          }
        >
          <Typography type="body">Configure game mode, difficulty, and world experiments.</Typography>
        </CenteredPageLayout>
      </GalleryStage>
    ),
  },
  {
    id: 'vanilla_screen_layout',
    name: 'VanillaScreenLayout',
    layer: 'menus',
    category: 'layout',
    variants: ['default', 'back_disabled'],
    states: ['default'],
    pcVsMobileNotes: 'Full-screen scaffold showing [B] Back hint in Gamepad mode and interactive Friends/Debug drawers.',
    render: (ctx) => (
      <GalleryStage ctx={ctx}>
        <VanillaScreenLayoutDemo disableBack={ctx.variant === 'back_disabled'} />
      </GalleryStage>
    ),
  },
  {
    id: 'safe_area_provider_and_overlay',
    name: 'SafeAreaProviderAndOverlay',
    layer: 'menus',
    category: 'layout',
    variants: ['with_overlay', 'provider_only'],
    states: ['default'],
    pcVsMobileNotes:
      'Applies overscan safe-zone insets (console TV / notched mobile) and official 9-slice calibration border.',
    render: (ctx) => (
      <GalleryStage ctx={ctx}>
        <SafeAreaProviderAndOverlay
          safeAreaX={0.92}
          safeAreaY={0.9}
          showOverlay={ctx.variant !== 'provider_only'}
          style={{ minHeight: '16rem', backgroundColor: '#313233', border: '0.2rem solid #1e1e1f' }}
        >
          <OptionPanel>
            <Typography type="sectionHeader">Safe Area Content</Typography>
            <Typography type="captionShort" variant="dimmer">
              9-slice screen-safe-area-border.png overscan calibration frame
            </Typography>
          </OptionPanel>
        </SafeAreaProviderAndOverlay>
      </GalleryStage>
    ),
  },

  /* ---------- media (12) ---------- */
  {
    id: 'image',
    name: 'Image',
    layer: 'menus',
    category: 'media',
    variants: ['16:9', '10:3', '1:1', 'pixelated', 'cover'],
    states: ['default', 'grayscale'],
    pcVsMobileNotes: 'Resolves all 9 Bedrock C++ URL schemes with aspect-ratio padding box and pixelated rendering.',
    render: (ctx) => (
      <GalleryStage ctx={ctx}>
        <div style={{ maxWidth: '28rem' }}>
          <Image
            src="/hbui/assets/world-preview-default-fancy-244ff8a43e3f54c321e0.jpeg"
            aspectRatio={
              ctx.variant === '10:3' ? '10:3' : ctx.variant === '1:1' ? '1:1' : '16:9'
            }
            imageRendering={ctx.variant === 'pixelated' ? 'pixelated' : 'auto'}
            cover={ctx.variant === 'cover'}
            isGrayscale={ctx.state === 'grayscale'}
          />
        </div>
      </GalleryStage>
    ),
  },
  {
    id: 'async_image',
    name: 'AsyncImage',
    layer: 'menus',
    category: 'media',
    variants: ['loaded', 'loading', 'fallback'],
    states: ['loaded', 'loading', 'fallback'],
    pcVsMobileNotes: 'Displays shimmer skeleton while fetching remote/cached thumbnails and swaps to fallbackSrc on failure.',
    render: (ctx) => (
      <GalleryStage ctx={ctx}>
        <div style={{ maxWidth: '24rem' }}>
          <AsyncImage
            src="/hbui/assets/preset-Overworld-100a433571a272bb55b7.jpeg"
            fallbackSrc="/hbui/assets/no-world-here-yet-13b1c9a798799322e5d1.png"
            aspectRatio="16:9"
            forceStatus={
              ctx.state === 'loading' || ctx.variant === 'loading'
                ? 'loading'
                : ctx.state === 'fallback' || ctx.variant === 'fallback'
                  ? 'fallback'
                  : 'loaded'
            }
          />
        </div>
      </GalleryStage>
    ),
  },
  {
    id: 'animated_gif_image',
    name: 'AnimatedGifImage',
    layer: 'menus',
    category: 'media',
    variants: ['animated', 'static_reduced_motion'],
    states: ['animated', 'static'],
    pcVsMobileNotes: 'Automatically switches to static imageSrc when screenAnimationEnabled is OFF.',
    render: (ctx) => (
      <GalleryStage ctx={ctx}>
        <div style={{ width: '16rem' }}>
          <AnimatedGifImage
            gifSrc="/hbui/assets/sleep_steve-5b5b685f51e1ff074190.gif"
            imageSrc="/hbui/assets/steve-thumb-c5651120c5dcdcdfff92.png"
            aspectRatio="1:1"
            disableAnimation={ctx.variant === 'static_reduced_motion' || ctx.state === 'static'}
          />
        </div>
      </GalleryStage>
    ),
  },
  {
    id: 'background_image',
    name: 'BackgroundImage',
    layer: 'menus',
    category: 'media',
    variants: ['default', 'blurred'],
    states: ['default'],
    pcVsMobileNotes: 'Full-bleed backdrop supporting CSS filter & transform behind menu panels.',
    render: (ctx) => (
      <GalleryStage ctx={ctx}>
        <BackgroundImage
          src="/hbui/assets/background-main-86595edd008e768d7b99.png"
          filter={ctx.variant === 'blurred' ? 'blur(0.4rem) brightness(0.75)' : undefined}
          style={{ minHeight: '14rem', border: '0.2rem solid #1e1e1f' }}
        >
          <div style={{ padding: '2.4rem' }}>
            <Typography type="header4A" shadow>
              Minecraft Menus Backdrop
            </Typography>
            <Typography type="body" shadow>
              Foreground content over full-bleed BackgroundImage
            </Typography>
          </div>
        </BackgroundImage>
      </GalleryStage>
    ),
  },
  {
    id: 'icon',
    name: 'Icon',
    layer: 'menus',
    category: 'media',
    variants: ['sample_grid', 'small_variants_20', 'all_133_icons'],
    states: ['default', 'disabled'],
    pcVsMobileNotes: 'CSS mask-image + pixelated rendering tinted by semantic icon tokens (133 total, 20 with small alternates).',
    render: (ctx) => {
      const list: readonly MenusIconName[] =
        ctx.variant === 'all_133_icons'
          ? MENUS_ICON_NAMES
          : ctx.variant === 'small_variants_20'
            ? MENUS_ICONS_WITH_SMALL_VARIANT
            : (['Play', 'Settings', 'Friends', 'RealmsSwirl', 'Shop', 'Checkmark', 'Warning', 'Heart', 'Emerald', 'Search', 'Delete', 'ArrowLeft'] as const);
      const small = ctx.variant === 'small_variants_20';
      return (
        <GalleryStage ctx={ctx}>
          <div
            style={{
              display: 'grid',
              gridTemplateColumns: 'repeat(auto-fill, minmax(7.6rem, 1fr))',
              gap: '0.8rem',
              maxHeight: '26rem',
              overflowY: 'auto',
              padding: '0.8rem',
              backgroundColor: '#313233',
              border: '0.2rem solid #1e1e1f',
            }}
          >
            {list.map((name) => (
              <div
                key={name}
                style={{
                  display: 'flex',
                  flexDirection: 'column',
                  alignItems: 'center',
                  gap: '0.4rem',
                  padding: '0.6rem 0.2rem',
                  backgroundColor: '#48494a',
                  border: '0.2rem solid #1e1e1f',
                }}
              >
                <Icon
                  name={name}
                  type={small ? 'small' : 'default'}
                  role="neutral"
                  disabled={ctx.state === 'disabled'}
                />
                <Typography type="captionTiny" align="center" overflowEllipsis style={{ maxWidth: '100%' }}>
                  {name}
                </Typography>
              </div>
            ))}
          </div>
        </GalleryStage>
      );
    },
  },
  {
    id: 'sprite_animation',
    name: 'SpriteAnimation',
    layer: 'menus',
    category: 'media',
    variants: ['spinner', 'hardcore_heart', 'ping'],
    states: ['playing', 'paused'],
    pcVsMobileNotes: 'Drives horizontal spritesheets via @keyframes caa327c01ef79259bfeb steps(frames - 1).',
    render: (ctx) => {
      const v = ctx.variant ?? 'spinner';
      const spec =
        v === 'hardcore_heart'
          ? { src: '/hbui/assets/hardcore-heart-animation-acc5def962a8890399b3.png', frames: 8, duration: 900, w: 4, h: 4 }
          : v === 'ping'
            ? { src: '/hbui/assets/pingAnimation-4d7a029e5f864843c958.png', frames: 4, duration: 800, w: 4, h: 4 }
            : { src: '/hbui/assets/spinner_sprite_sheet-ac1e410983837f9788da.png', frames: 8, duration: 800, w: 4.8, h: 4.8 };
      return (
        <GalleryStage ctx={ctx}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '1.2rem', padding: '1rem', backgroundColor: '#313233' }}>
            <SpriteAnimation
              src={spec.src}
              frames={spec.frames}
              duration={spec.duration}
              width={spec.w}
              height={spec.h}
              paused={ctx.state === 'paused'}
            />
            <Typography type="body">
              {v} ({spec.frames} frames · {spec.duration}ms)
            </Typography>
          </div>
        </GalleryStage>
      );
    },
  },
  {
    id: 'highlight_icon',
    name: 'HighlightIcon',
    layer: 'menus',
    category: 'media',
    variants: ['small', 'large'],
    states: ['selected', 'default'],
    pcVsMobileNotes: 'Plays one-shot 8-frame 500ms official highlight sheen spritesheet on selection.',
    render: (ctx) => (
      <GalleryStage ctx={ctx}>
        <HighlightIconDemo
          variant={ctx.variant === 'large' ? 'large' : 'small'}
          initialSelected={ctx.state !== 'default'}
        />
      </GalleryStage>
    ),
  },
  {
    id: 'button_icon',
    name: 'ButtonIcon',
    layer: 'menus',
    category: 'media',
    variants: ['auto_by_input_mode', 'xbox', 'ps4', 'ps5', 'switch', 'keyboard', 'mouse'],
    states: ['default'],
    pcVsMobileNotes:
      'Automatically switches glyphs by inputMode (Xbox/PS4/PS5/Switch on Gamepad, PNG/9-slice keycaps on Keyboard, Mouse icons on Mouse, TAP badge on Touch).',
    render: (ctx) => {
      const v = ctx.variant ?? 'auto_by_input_mode';
      if (v === 'auto_by_input_mode') {
        return (
          <GalleryStage ctx={ctx}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '1.2rem', flexWrap: 'wrap', padding: '1rem', backgroundColor: '#313233' }}>
              <ButtonIcon autoSwitchByInputMode button="ButtonA" keyCode="ENTER" mouseButton="MOUSE_BUTTON_LEFT" />
              <ButtonIcon autoSwitchByInputMode button="ButtonB" keyCode="ESCAPE" mouseButton="MOUSE_BUTTON_RIGHT" />
              <ButtonIcon autoSwitchByInputMode button="ButtonX" keyCode="KEY_E" mouseButton="MOUSE_WHEEL" />
              <Typography type="captionShort" variant="dimmer">
                Active mode: {ctx.inputMode}
              </Typography>
            </div>
          </GalleryStage>
        );
      }
      if (v === 'keyboard') {
        return (
          <GalleryStage ctx={ctx}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.8rem', flexWrap: 'wrap' }}>
              <ButtonIcon keyCode="KEY_W" />
              <ButtonIcon keyCode="KEY_A" />
              <ButtonIcon keyCode="KEY_S" />
              <ButtonIcon keyCode="KEY_D" />
              <ButtonIcon keyCode="SPACE" />
              <ButtonIcon keyCode="ENTER" />
              <ButtonIcon keyCode="ESCAPE" />
              <ButtonIcon keyCode="F11" />
            </div>
          </GalleryStage>
        );
      }
      if (v === 'mouse') {
        return (
          <GalleryStage ctx={ctx}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '1rem', flexWrap: 'wrap' }}>
              <ButtonIcon mouseButton="MOUSE_BUTTON_LEFT" />
              <ButtonIcon mouseButton="MOUSE_BUTTON_RIGHT" />
              <ButtonIcon mouseButton="MOUSE_BUTTON_MIDDLE" />
              <ButtonIcon mouseButton="MOUSE_WHEEL" />
              <ButtonIcon mouseButton="MOUSE_MOVEMENT" />
            </div>
          </GalleryStage>
        );
      }
      const platform = (['xbox', 'ps4', 'ps5', 'switch'].includes(v) ? v : 'xbox') as ButtonIconGamepadFamily;
      return (
        <GalleryStage ctx={ctx}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '1rem', flexWrap: 'wrap' }}>
            <ButtonIcon platform={platform} button="ButtonA" />
            <ButtonIcon platform={platform} button="ButtonB" />
            <ButtonIcon platform={platform} button="ButtonX" />
            <ButtonIcon platform={platform} button="ButtonY" />
            <ButtonIcon platform={platform} button="LeftShoulder" />
            <ButtonIcon platform={platform} button="RightShoulder" />
          </div>
        </GalleryStage>
      );
    },
  },
  {
    id: 'player_avatar',
    name: 'PlayerAvatar',
    layer: 'menus',
    category: 'media',
    variants: ['small', 'medium', 'large', 'jumbo', 'list', 'party_grid'],
    states: ['online', 'in_game', 'away', 'offline'],
    pcVsMobileNotes: 'Exact 2.4rem / 3.2rem / 5.2rem / 10.2rem frames with presence dot & identity badge.',
    render: (ctx) => {
      const status = (['online', 'in_game', 'away', 'offline'].includes(ctx.state ?? '')
        ? ctx.state
        : 'online') as PlayerAvatarStatus;
      const v = ctx.variant ?? 'large';
      return (
        <GalleryStage ctx={ctx}>
          {v === 'list' ? (
            <PlayerAvatar.List
              membersToShow={3}
              playerXuids={['1', '2', '3', '4', '5']}
              profileImageUrls={[
                '/hbui/assets/steve-thumb-c5651120c5dcdcdfff92.png',
                '/hbui/assets/alex-thumb-3f5f2d190e561da8a73c.png',
                '/hbui/assets/steve-thumb-c5651120c5dcdcdfff92.png',
              ]}
            />
          ) : v === 'party_grid' ? (
            <PlayerAvatar.PartyGrid
              profileImageUrls={[
                '/hbui/assets/steve-thumb-c5651120c5dcdcdfff92.png',
                '/hbui/assets/alex-thumb-3f5f2d190e561da8a73c.png',
                '/hbui/assets/steve-thumb-c5651120c5dcdcdfff92.png',
                '/hbui/assets/alex-thumb-3f5f2d190e561da8a73c.png',
              ]}
            />
          ) : (
            <PlayerAvatar
              src="/hbui/assets/steve-thumb-c5651120c5dcdcdfff92.png"
              variant={(['small', 'medium', 'large', 'jumbo'].includes(v) ? v : 'large') as PlayerAvatarVariant}
              status={status}
              identityBadge="xbox"
              grayscaleAvatar={status === 'offline'}
              usePersonaPicRendering
            />
          )}
        </GalleryStage>
      );
    },
  },
  {
    id: 'qr_code',
    name: 'QRCode',
    layer: 'menus',
    category: 'media',
    variants: ['dark', 'light'],
    states: ['default'],
    pcVsMobileNotes: 'Pixelated nearest-neighbor qr:// PNG (with deterministic crisp SVG fallback).',
    render: (ctx) => (
      <GalleryStage ctx={ctx}>
        <QRCode
          qrCodeSrc="https://aka.ms/remoteconnect"
          foregroundColor={ctx.variant === 'light' ? '#1e1e1f' : '#ffffff'}
          backgroundColor={ctx.variant === 'light' ? '#f4f6f9' : '#313233'}
        />
      </GalleryStage>
    ),
  },
  {
    id: 'paper_doll',
    name: 'PaperDoll',
    layer: 'menus',
    category: 'media',
    variants: ['steve', 'alex', 'static'],
    states: ['idle'],
    pcVsMobileNotes: 'Supports both PC mouse drag and Mobile touch horizontal drag rotation with inertia.',
    render: (ctx) => (
      <GalleryStage ctx={ctx}>
        <PaperDoll
          skinKey={ctx.variant === 'alex' ? 'alex' : 'steve'}
          disableRotation={ctx.variant === 'static'}
          sizeInRem={14}
          referenceHeightInRem={16}
        />
      </GalleryStage>
    ),
  },
  {
    id: 'video_preview',
    name: 'VideoPreview',
    layer: 'menus',
    category: 'media',
    variants: ['crosshair', 'touch', 'classic'],
    states: ['playing_loop'],
    pcVsMobileNotes: 'Loops official Bedrock touch-control WebM clips and pauses when reduced motion is enabled.',
    render: (ctx) => (
      <GalleryStage ctx={ctx}>
        <VideoPreview
          value={
            (['crosshair', 'touch', 'classic'].includes(ctx.variant ?? '')
              ? ctx.variant
              : undefined) as TouchControlSchemeId | undefined
          }
        />
      </GalleryStage>
    ),
  },

  /* ---------- action (9) ---------- */
  {
    id: 'pressable',
    name: 'Pressable',
    layer: 'menus',
    category: 'action',
    variants: ['primary', 'secondary', 'destructive', 'neutral', 'flat'],
    states: ['default', 'hovered', 'focused', 'pressed', 'disabled'],
    pcVsMobileNotes:
      '0.4rem 3D drop-face depresses on press; taller touch face (4.4rem) on Touch and no hover highlight.',
    render: (ctx) => {
      const v = ctx.variant ?? 'primary';
      const isFlat = v === 'flat';
      const role = isFlat ? 'secondary' : (v as 'primary' | 'secondary' | 'destructive' | 'neutral');
      return (
        <GalleryStage ctx={ctx}>
          <Pressable
            variant={role}
            isElevated={!isFlat}
            forceState={(ctx.state ?? 'default') as InteractiveForcedState}
            fullWidth={false}
            style={{ minWidth: '16rem' }}
          >
            <div style={{ padding: '0 2rem' }}>Pressable ({v})</div>
          </Pressable>
        </GalleryStage>
      );
    },
  },
  {
    id: 'nine_slice_pressable',
    name: 'NineSlicePressable',
    layer: 'menus',
    category: 'action',
    variants: ['primary', 'secondary', 'destructive', 'neutral', 'realms'],
    states: ['default', 'hovered', 'focused', 'pressed', 'disabled'],
    pcVsMobileNotes:
      'Consumes all 320 --pressable* 9-slice border-image CSS tokens including purple .menus .realms sprites.',
    render: (ctx) => {
      const isRealms = ctx.variant === 'realms' || ctx.themeScope === 'realms';
      const v: NineSlicePressableVariant =
        ctx.variant === 'secondary' || ctx.variant === 'destructive' || ctx.variant === 'neutral'
          ? ctx.variant
          : 'primary';
      return (
        <GalleryStage ctx={ctx}>
          <NineSlicePressable
            variant={v}
            isElevated
            realms={isRealms}
            forceState={(ctx.state ?? 'default') as InteractiveForcedState}
            style={{ minWidth: '18rem', height: '4.8rem', padding: '0 2rem' }}
          >
            NineSlice ({isRealms ? 'realms' : v})
          </NineSlicePressable>
        </GalleryStage>
      );
    },
  },
  {
    id: 'button',
    name: 'Button',
    layer: 'menus',
    category: 'action',
    variants: ['primary', 'secondary', 'destructive', 'hero', 'with_icon'],
    states: ['default', 'hovered', 'focused', 'pressed', 'disabled'],
    pcVsMobileNotes:
      'Hero uses Minecraft Ten v2 2rem + drop shadow; Touch enforces generous 4.8rem hit height with hover disabled.',
    render: (ctx) => {
      const v = ctx.variant ?? 'primary';
      const btnVariant: ButtonVariant =
        v === 'secondary' || v === 'destructive' || v === 'hero' ? v : 'primary';
      return (
        <GalleryStage ctx={ctx}>
          <div style={{ display: 'flex', gap: '1rem', flexWrap: 'wrap', alignItems: 'center' }}>
            <Button
              variant={btnVariant}
              Icon={v === 'with_icon' ? 'Play' : undefined}
              forceState={(ctx.state ?? 'default') as InteractiveForcedState}
            >
              {btnVariant === 'hero' ? 'Play' : `Button (${v})`}
            </Button>
          </div>
        </GalleryStage>
      );
    },
  },
  {
    id: 'nine_slice_button',
    name: 'NineSliceButton',
    layer: 'menus',
    category: 'action',
    variants: ['primary', 'secondary', 'destructive', 'neutral', 'realms'],
    states: ['default', 'hovered', 'focused', 'pressed', 'disabled'],
    pcVsMobileNotes: '4.8rem height (4.4rem pressed), min-width 14rem, official 9-slice border-image sprites.',
    render: (ctx) => {
      const isRealms = ctx.variant === 'realms' || ctx.themeScope === 'realms';
      const v: NineSlicePressableVariant =
        ctx.variant === 'secondary' || ctx.variant === 'destructive' || ctx.variant === 'neutral'
          ? ctx.variant
          : 'primary';
      return (
        <GalleryStage ctx={ctx}>
          <NineSliceButton
            variant={v}
            realms={isRealms}
            Icon={isRealms ? 'RealmsSwirl' : undefined}
            forceState={(ctx.state ?? 'default') as InteractiveForcedState}
          >
            {isRealms ? 'Join Realm' : `NineSliceButton (${v})`}
          </NineSliceButton>
        </GalleryStage>
      );
    },
  },
  {
    id: 'icon_button',
    name: 'IconButton',
    layer: 'menus',
    category: 'action',
    variants: ['neutral', 'primary', 'destructive'],
    states: ['default', 'hovered', 'focused', 'pressed', 'selected', 'disabled'],
    pcVsMobileNotes: '4rem x 4rem on PC/Gamepad expanding to 4.8rem x 4.8rem hit target on Touch.',
    render: (ctx) => (
      <GalleryStage ctx={ctx}>
        <IconButton
          icon="Settings"
          role={(ctx.variant as 'neutral' | 'primary' | 'destructive') ?? 'neutral'}
          selected={ctx.state === 'selected'}
          forceState={
            ctx.state && ctx.state !== 'selected'
              ? (ctx.state as InteractiveForcedState)
              : undefined
          }
          narrationText="Settings"
        />
      </GalleryStage>
    ),
  },
  {
    id: 'square_icon_button',
    name: 'SquareIconButton',
    layer: 'menus',
    category: 'action',
    variants: ['secondary', 'destructive', 'neutral60', 'flat'],
    states: ['default', 'hovered', 'focused', 'pressed', 'disabled'],
    pcVsMobileNotes: '4.4rem x 4rem elevated square action button for Reset, Edit, Delete, and Layout toggles.',
    render: (ctx) => (
      <GalleryStage ctx={ctx}>
        <SquareIconButton
          icon={ctx.variant === 'destructive' ? 'Delete' : 'Reset'}
          variant={ctx.variant === 'flat' ? 'secondary' : ((ctx.variant as 'secondary' | 'destructive' | 'neutral60') ?? 'secondary')}
          isElevated={ctx.variant !== 'flat'}
          forceState={(ctx.state ?? 'default') as InteractiveForcedState}
        />
      </GalleryStage>
    ),
  },
  {
    id: 'navigation_buttons',
    name: 'NavigationActionButtons',
    layer: 'menus',
    category: 'action',
    variants: ['all_bar', 'back', 'close', 'friends', 'help'],
    states: ['default', 'disabled'],
    pcVsMobileNotes:
      'BackButton shows Gamepad [B] glyph in Gamepad mode and binds Escape/B Shortcut; FriendsButton displays online count badge.',
    render: (ctx) => {
      const disabled = ctx.state === 'disabled';
      return (
        <GalleryStage ctx={ctx}>
          <div style={{ display: 'flex', flexDirection: 'row', alignItems: 'center', gap: '0.8rem', flexWrap: 'wrap', padding: '0.8rem', backgroundColor: '#e6e8eb' }}>
            <NavigationActionButtons.Back light disabled={disabled} onClick={() => undefined} />
            <NavigationActionButtons.Close light disabled={disabled} onClick={() => undefined} />
            <NavigationActionButtons.Menu light disabled={disabled} onClick={() => undefined} />
            <NavigationActionButtons.Delete disabled={disabled} onClick={() => undefined} />
            <NavigationActionButtons.Friends light friendsOnline={5} disabled={disabled} onClick={() => undefined} />
            <NavigationActionButtons.Debug light disabled={disabled} onClick={() => undefined} />
            <NavigationActionButtons.Help disabled={disabled} onClick={() => undefined} />
          </div>
        </GalleryStage>
      );
    },
  },
  {
    id: 'link',
    name: 'Link',
    layer: 'menus',
    category: 'action',
    variants: ['polyfill_underline', 'css_underline'],
    states: ['default', 'hovered', 'focused', 'pressed', 'disabled'],
    pcVsMobileNotes: 'Inline focusable span with Gameface border-bottom underline polyfill.',
    render: (ctx) => (
      <GalleryStage ctx={ctx}>
        <OptionPanel>
          <Link
            withUnderlinePolyfill={ctx.variant !== 'css_underline'}
            forceState={(ctx.state ?? 'default') as InteractiveForcedState}
          >
            Learn more about Bedrock Ore UI
          </Link>
        </OptionPanel>
      </GalleryStage>
    ),
  },
  {
    id: 'text_field_button',
    name: 'TextFieldButton',
    layer: 'menus',
    category: 'action',
    variants: ['with_label', 'placeholder', 'with_icon'],
    states: ['default', 'hovered', 'focused', 'pressed', 'disabled'],
    pcVsMobileNotes: '4.8rem recessed input-look button using all 4 --textFieldButton* tokens.',
    render: (ctx) => (
      <GalleryStage ctx={ctx}>
        <TextFieldButton
          label={ctx.variant === 'placeholder' ? '' : 'My Survival World'}
          placeholder="Search worlds or realms..."
          placeholderIcon={ctx.variant === 'with_icon' ? 'Search' : undefined}
          forceState={(ctx.state ?? 'default') as InteractiveForcedState}
        />
      </GalleryStage>
    ),
  },

  /* ---------- input (5) ---------- */
  {
    id: 'base_text_field',
    name: 'BaseTextField',
    layer: 'menus',
    category: 'input',
    variants: ['neutral80', 'neutral90_dark', 'clearable_search', 'multiline', 'number'],
    states: ['default', 'hovered', 'focused', 'selected_editing', 'disabled', 'invalid_shake'],
    pcVsMobileNotes:
      'Clear X button is 3.6rem on PC vs 4rem on Touch; horizontal shake animation + ui.reject sound on maxLength/invalid input.',
    render: (ctx) => {
      const v = ctx.variant ?? 'neutral80';
      return (
        <GalleryStage ctx={ctx}>
          <BaseTextField
            role={v === 'neutral90_dark' ? 'neutral90' : 'neutral80'}
            defaultValue={v === 'number' ? '128' : v === 'clearable_search' ? 'Diamond' : 'Overworld Base'}
            placeholder={v === 'clearable_search' ? 'Search items...' : 'World Name'}
            placeholderIcon={v === 'clearable_search' ? 'Search' : undefined}
            clearable={v === 'clearable_search'}
            rows={v === 'multiline' ? 3 : 1}
            isNumber={v === 'number'}
            maxLength={24}
            forceState={
              ctx.state && ctx.state !== 'default'
                ? (ctx.state as BaseTextFieldForcedState)
                : undefined
            }
          />
        </GalleryStage>
      );
    },
  },
  {
    id: 'text_field',
    name: 'TextField',
    layer: 'menus',
    category: 'input',
    variants: ['standard', 'with_button', 'transparent'],
    states: ['default', 'disabled', 'validation_error'],
    pcVsMobileNotes: 'OptionPanel + FormLabel + BaseTextField + FormDescription (+ adjacent action button in .WithButton).',
    render: (ctx) => {
      const invalid = ctx.state === 'validation_error';
      return (
        <GalleryStage ctx={ctx}>
          {ctx.variant === 'with_button' ? (
            <TextField.WithButton
              label="Server Address"
              description="Enter a Bedrock server hostname or IP."
              defaultValue="play.example.net"
              buttonText="Connect"
              buttonVariant="primary"
              disabled={ctx.state === 'disabled'}
              validationStatus={invalid ? TextField.ValidationResult.INVALID : undefined}
              validationError={invalid ? 'Invalid hostname format.' : undefined}
            />
          ) : (
            <TextField
              label="World Name"
              description="Visible in the Play menu and Realms."
              defaultValue="My New World"
              transparent={ctx.variant === 'transparent'}
              disabled={ctx.state === 'disabled'}
              validationStatus={invalid ? TextField.ValidationResult.INVALID : undefined}
              validationError={invalid ? 'World name cannot be empty.' : undefined}
            />
          )}
        </GalleryStage>
      );
    },
  },
  {
    id: 'profanity_filtered_text_field',
    name: 'ProfanityFilteredTextField',
    layer: 'menus',
    category: 'input',
    variants: ['standard', 'with_button'],
    states: ['default', 'profanity_rejected_modal'],
    pcVsMobileNotes: 'Checks text on blur (try typing "badword" and blurring) and launches ProfanityWarningModal.',
    render: (ctx) => (
      <GalleryStage ctx={ctx}>
        {ctx.variant === 'with_button' ? (
          <ProfanityFilteredTextField.WithButton
            label="Realm Name"
            description='Type "badword" and blur to test the profanity filter modal.'
            defaultValue="Friendly Builders"
            buttonText="Save"
            buttonVariant="primary"
          />
        ) : (
          <ProfanityFilteredTextField
            label="Sign Message"
            description='Type "badword" and blur to trigger warning dialog.'
            defaultValue="Welcome to Spawn!"
            forceWarningOpen={ctx.state === 'profanity_rejected_modal'}
          />
        )}
      </GalleryStage>
    ),
  },
  {
    id: 'keybind_input_field',
    name: 'KeybindInputField',
    layer: 'menus',
    category: 'input',
    variants: ['bound_key', 'capture_mode'],
    states: ['default', 'capture_mode', 'disabled'],
    pcVsMobileNotes:
      'Uses all 7 --inputField* tokens; capture mode animates chevrons via 800ms steps(2) alternate around a 1.6rem underline.',
    render: (ctx) => (
      <GalleryStage ctx={ctx}>
        <OptionPanel>
          <KeybindInputField
            title="Jump"
            defaultValue="Space"
            isCaptureMode={ctx.variant === 'capture_mode' || ctx.state === 'capture_mode' ? true : undefined}
            disabled={ctx.state === 'disabled'}
          />
        </OptionPanel>
      </GalleryStage>
    ),
  },
  {
    id: 'slider',
    name: 'Slider',
    layer: 'menus',
    category: 'input',
    variants: ['continuous', 'stepped_ticks', 'bare'],
    states: ['default', 'disabled'],
    pcVsMobileNotes:
      'Touch enlarges hit area to 4.8rem + expanded thumb envelope vs PC 3.2rem precision thumb; Gamepad uses A-select -> Left/Right -> B-unselect.',
    render: (ctx) => (
      <GalleryStage ctx={ctx}>
        <Slider
          title="Render Distance"
          description="Higher chunks require more memory and GPU performance."
          range={[4, 24]}
          step={ctx.variant === 'stepped_ticks' ? 4 : 1}
          defaultValue={12}
          unit=" chunks"
          showSteps={ctx.variant === 'stepped_ticks'}
          minValueText="4 chunks"
          maxValueText="24 chunks"
          bare={ctx.variant === 'bare'}
          disabled={ctx.state === 'disabled'}
        />
      </GalleryStage>
    ),
  },

  /* ---------- selection (10) ---------- */
  {
    id: 'checkbox',
    name: 'Checkbox',
    layer: 'menus',
    category: 'selection',
    variants: ['checked', 'unchecked'],
    states: ['default', 'hovered', 'focused', 'pressed', 'disabled'],
    pcVsMobileNotes: '2.4rem visual box expands hit area to 4rem x 4rem on Touch devices.',
    render: (ctx) => (
      <GalleryStage ctx={ctx}>
        <Checkbox
          defaultValue={ctx.variant !== 'unchecked'}
          forceState={(ctx.state ?? 'default') as InteractiveForcedState}
        />
      </GalleryStage>
    ),
  },
  {
    id: 'checkbox_row',
    name: 'CheckboxRow',
    layer: 'menus',
    category: 'selection',
    variants: ['default', 'small'],
    states: ['checked', 'unchecked', 'disabled'],
    pcVsMobileNotes: 'Full-width clickable settings row (6.4rem default / 4.8rem small).',
    render: (ctx) => (
      <GalleryStage ctx={ctx}>
        <CheckboxRow
          title="Show Coordinates"
          description="Display your X, Y, Z position in the top-left HUD."
          small={ctx.variant === 'small'}
          defaultValue={ctx.state !== 'unchecked'}
          disabled={ctx.state === 'disabled'}
        />
      </GalleryStage>
    ),
  },
  {
    id: 'base_switch',
    name: 'BaseSwitch',
    layer: 'menus',
    category: 'selection',
    variants: ['default', 'with_on_off_text', 'hardcore_icon'],
    states: ['on', 'off', 'disabled'],
    pcVsMobileNotes:
      '6rem x 2.8rem dual-half track + 250ms squish cubic-bezier(0.34,1.56,0.64,1) thumb slide animation.',
    render: (ctx) => (
      <GalleryStage ctx={ctx}>
        <BaseSwitch
          defaultValue={ctx.state !== 'off'}
          showOnOffText={ctx.variant === 'with_on_off_text'}
          imgSrc={ctx.variant === 'hardcore_icon' ? '/hbui/assets/heart_sprite-03fc4d41b35759336205.png' : undefined}
          onRole={ctx.variant === 'hardcore_icon' ? 'destructive' : 'primary'}
          disabled={ctx.state === 'disabled'}
        />
      </GalleryStage>
    ),
  },
  {
    id: 'switch',
    name: 'Switch',
    layer: 'menus',
    category: 'selection',
    variants: ['default', 'indented', 'with_on_off_text'],
    states: ['on', 'off', 'disabled'],
    pcVsMobileNotes: 'OptionPanel settings row pairing left title/description with right-aligned BaseSwitch.',
    render: (ctx) => (
      <GalleryStage ctx={ctx}>
        <Switch
          title="Keep Inventory"
          description="Players keep their items after dying."
          defaultValue={ctx.state !== 'off'}
          indentedPanel={ctx.variant === 'indented'}
          showOnOffText={ctx.variant === 'with_on_off_text'}
          disabled={ctx.state === 'disabled'}
        />
      </GalleryStage>
    ),
  },
  {
    id: 'radio_box',
    name: 'RadioBox',
    layer: 'menus',
    category: 'selection',
    variants: ['checked', 'unchecked'],
    states: ['default', 'hovered', 'focused', 'disabled'],
    pcVsMobileNotes: 'Iconic 45-degree rotated diamond radio button with faceted 3D white/grey inner core.',
    render: (ctx) => (
      <GalleryStage ctx={ctx}>
        <OptionPanel>
          <RadioBox
            checked={ctx.variant !== 'unchecked'}
            label="Survival Mode"
            description="Gather resources, craft gear, and survive the night."
            forceState={(ctx.state ?? 'default') as InteractiveForcedState}
          />
        </OptionPanel>
      </GalleryStage>
    ),
  },
  {
    id: 'radio_group',
    name: 'RadioGroup',
    layer: 'menus',
    category: 'selection',
    variants: ['default', 'compact', 'indented'],
    states: ['default', 'disabled', 'partial_disabled_values'],
    pcVsMobileNotes: 'OptionPanel vertical RadioBox list with per-item disabledValues support.',
    render: (ctx) => (
      <GalleryStage ctx={ctx}>
        <RadioGroup
          title="Difficulty"
          compact={ctx.variant === 'compact'}
          indentedPanel={ctx.variant === 'indented'}
          disabled={ctx.state === 'disabled'}
          disabledValues={ctx.state === 'partial_disabled_values' ? ['hard'] : []}
          defaultValue="normal"
          options={[
            { value: 'peaceful', label: 'Peaceful', description: 'No hostile mobs spawn.' },
            { value: 'normal', label: 'Normal', description: 'Standard Minecraft challenge.' },
            { value: 'hard', label: 'Hard', description: 'Hostile mobs deal greater damage.' },
          ]}
        />
      </GalleryStage>
    ),
  },
  {
    id: 'toggle_button',
    name: 'ToggleButton',
    layer: 'menus',
    category: 'selection',
    variants: ['selected', 'unselected', 'with_icon', 'skeleton'],
    states: ['default', 'hovered', 'focused', 'pressed', 'disabled'],
    pcVsMobileNotes: '5.2rem elevated 3D segment: green primary depressed with bottom bar when selected, light secondary when unselected.',
    render: (ctx) => (
      <GalleryStage ctx={ctx}>
        {ctx.variant === 'skeleton' ? (
          <ToggleSkeleton />
        ) : (
          <div className="ore-toggles-bar" style={{ maxWidth: '24rem' }}>
            <ToggleButton
              selected={ctx.variant !== 'unselected'}
              Icon={ctx.variant === 'with_icon' ? 'Play' : undefined}
              forceState={(ctx.state ?? 'default') as InteractiveForcedState}
            >
              Survival
            </ToggleButton>
          </div>
        )}
      </GalleryStage>
    ),
  },
  {
    id: 'toggles_segmented_control',
    name: 'Toggles',
    layer: 'menus',
    category: 'selection',
    variants: ['segmented_wide', 'auto_collapsed_narrow', 'locked_to_toggles', 'skeleton'],
    states: ['default', 'disabled'],
    pcVsMobileNotes:
      'Horizontal green/light segmented control on PC/wide viewports — automatically collapses to Dropdown when narrow=true or container width < 15rem * optionCount!',
    render: (ctx) => (
      <GalleryStage ctx={ctx}>
        <Toggles
          title="Default Game Mode"
          defaultValue="survival"
          narrow={ctx.narrow || ctx.variant === 'auto_collapsed_narrow'}
          lockToToggles={ctx.variant === 'locked_to_toggles'}
          skeleton={ctx.variant === 'skeleton'}
          disabled={ctx.state === 'disabled'}
          options={[
            { value: 'survival', label: 'Survival', description: 'Explore, gather resources, and craft.' },
            { value: 'creative', label: 'Creative', description: 'Unlimited resources and free flight.' },
            { value: 'adventure', label: 'Adventure', description: 'Play custom maps with tool rules.' },
          ]}
        />
      </GalleryStage>
    ),
  },
  {
    id: 'base_dropdown',
    name: 'BaseDropdown',
    layer: 'menus',
    category: 'selection',
    variants: ['elevated', 'flat', 'hide_arrow'],
    states: ['collapsed', 'expanded', 'disabled'],
    pcVsMobileNotes: 'Elevated/flat trigger + scrollable 30rem popover with Escape/B close and focus trapping.',
    render: (ctx) => (
      <GalleryStage ctx={ctx}>
        <div style={{ minHeight: ctx.state === 'expanded' ? '22rem' : undefined }}>
          <BaseDropdown
            isElevated={ctx.variant !== 'flat'}
            hideDownArrow={ctx.variant === 'hide_arrow'}
            isOpen={ctx.state === 'expanded' ? true : undefined}
            disabled={ctx.state === 'disabled'}
            defaultValue="fancy"
            options={[
              { value: 'simple', label: 'Simple Graphics' },
              { value: 'fancy', label: 'Fancy Graphics' },
              { value: 'vibrant', label: 'Vibrant Visuals' },
            ]}
          />
        </div>
      </GalleryStage>
    ),
  },
  {
    id: 'dropdown',
    name: 'Dropdown',
    layer: 'menus',
    category: 'selection',
    variants: ['inline_popover', 'modal_menu_dropdown'],
    states: ['collapsed', 'disabled'],
    pcVsMobileNotes:
      'Supports both inline popover (NEe) and full ModalMenuDropdown sheet (vK) optimized for Touch & Gamepad.',
    render: (ctx) => (
      <GalleryStage ctx={ctx}>
        <Dropdown
          title="Player Permission Level"
          description="Controls what newly joining players can do in this world."
          modalMode={ctx.variant === 'modal_menu_dropdown'}
          disabled={ctx.state === 'disabled'}
          defaultValue="member"
          options={[
            { value: 'visitor', label: 'Visitor' },
            { value: 'member', label: 'Member' },
            { value: 'operator', label: 'Operator' },
          ]}
        />
      </GalleryStage>
    ),
  },
];
