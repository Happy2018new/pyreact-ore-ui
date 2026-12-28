import React, { useState } from 'react';
import {
  EDITOR_BUILTIN_THEME_IDS,
  EDITOR_THEMES_BY_KEY,
  EDITOR_UI_ZOOM_LEVELS,
  type EditorBuiltinThemeKey,
  type EditorUiZoomLevel,
} from '../../generated/editor_themes';
import {
  EDITOR_ICON_NAMES,
  EDITOR_PACK_ICONS,
  type EditorPackIconName,
} from '../../generated/icons_editor';
import {
  EDITOR_TOOLTIP_POSITIONS,
  EditorActionBar,
  EditorConflictMessagesPopup,
  EditorCrosshairModeBanner,
  EditorDrawer,
  EditorEraseSelectionMarquee,
  EditorErrorModal,
  EditorExpander,
  EditorHotbarPanel,
  EditorLogPanel,
  EditorMenu,
  EditorMenuBar,
  EditorModal,
  EditorPanelContentHeader,
  EditorRemotePane,
  EditorSplitLayout,
  EditorStatusBar,
  EditorStructurePanel,
  EditorTabContainer,
  EditorToast,
  EditorToolRail,
  EditorTooltip,
  EditorTutorialOverlay,
  EditorWindowPanel,
  type EditorActionItemSpec,
  type EditorTooltipPosition,
} from './chrome_and_overlays';
import {
  EditorCollectionTree,
  EditorColorTimeline,
  EditorDataTable,
  EditorGraph,
  EditorListPane,
  EditorListViewControl,
  EditorMinimap,
  EditorNumberTimeline,
  EditorProgressIndicator,
  EditorPropertyImage,
  EditorPropertyText,
  EditorTimelinePlayer,
  EditorVector3Timeline,
  type EditorColorTimelineNode,
  type EditorGraphNode,
  type EditorListPaneSlotItem,
  type EditorListSortOption,
  type EditorTreeFolder,
} from './data_and_graphs';
import {
  EditorBlockList,
  EditorBlockTable,
  EditorCheckbox,
  EditorColorPicker,
  EditorComboBox,
  EditorDataPickerModal,
  EditorDropdown,
  EditorKeybindingField,
  EditorNumberInput,
  EditorPaletteItem,
  EditorTagContainer,
  EditorTextField,
  EditorToggleSwitch,
  EditorVector2Input,
  EditorVector3Input,
  type EditorKeyModifier,
  type EditorPaletteItemData,
  type EditorRgbaColor,
  type EditorWeightedBlock,
} from './inputs';
import {
  EditorButton,
  EditorButtonPane,
  EditorDataImage,
  EditorDivider,
  EditorFlexBox,
  EditorIcon,
  EditorIconButton,
  EditorImage,
  EditorKeycapBadge,
  EditorLink,
  EditorText,
  EditorTextMarkup,
  EditorThemeProvider,
  EditorToggleContainer,
  UIZoomProvider,
  useEditorTheme,
  type EditorIconRotation,
} from './primitives';

/* ==================== T1 Gallery Types ==================== */

export type T1GalleryLayer =
  | 'menus'
  | 'gameplay_react'
  | 'ddui'
  | 'gameplay_solid'
  | 'editor';

export interface T1GalleryRenderProps {
  /** Editor theme scope: 'dark' | 'light' | 'redstone' | 'high_contrast' or 'minecraft:editor:theme:*' */
  readonly themeScope?: string;
  readonly state?: string;
  readonly variant?: string;
}

export interface T1GallerySpec {
  readonly id: string;
  readonly name: string;
  readonly layer: T1GalleryLayer;
  readonly category: string;
  readonly description: string;
  readonly states: readonly string[];
  readonly variants: readonly string[];
  readonly render: (props?: T1GalleryRenderProps) => React.ReactElement;
}

function EditorGalleryFrame({
  themeScope,
  children,
}: {
  readonly themeScope?: string;
  readonly children: React.ReactNode;
}): React.ReactElement {
  const outer = useEditorTheme();
  const boxStyle: React.CSSProperties = {
    padding: '1rem',
    border: '0.2rem solid var(--panelBorder)',
    backgroundColor: 'var(--panelBackground)',
    gap: '0.8rem',
  };

  if (themeScope) {
    return (
      <EditorThemeProvider forcedTheme={themeScope} style={boxStyle}>
        {children}
      </EditorThemeProvider>
    );
  }
  if (outer.hasProvider) {
    return (
      <div className="ed-theme-root" style={boxStyle}>
        {children}
      </div>
    );
  }
  return (
    <EditorThemeProvider initialTheme="dark" style={boxStyle}>
      {children}
    </EditorThemeProvider>
  );
}

/* ==================== Interactive Demo Components (54/54) ==================== */

function ThemeProviderDemo(): React.ReactElement {
  const [themeKey, setThemeKey] = useState<EditorBuiltinThemeKey>('dark');
  const [zoom, setZoom] = useState<EditorUiZoomLevel>(100);
  return (
    <EditorThemeProvider forcedTheme={themeKey} uiZoom={zoom} style={{ padding: '1rem', gap: '0.8rem', border: '0.2rem solid var(--panelBorder)' }}>
      <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.4rem' }}>
        {(['dark', 'light', 'redstone', 'high_contrast'] as const).map((k) => (
          <EditorButton
            key={k}
            height={3}
            variant={themeKey === k ? 'confirmation' : 'primary'}
            onClick={() => setThemeKey(k)}
          >
            {EDITOR_THEMES_BY_KEY[k].displayName}
          </EditorButton>
        ))}
      </div>
      <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.4rem', alignItems: 'center' }}>
        <EditorText variant="primaryMute">UI Zoom:</EditorText>
        {EDITOR_UI_ZOOM_LEVELS.map((z) => (
          <EditorButton
            key={z}
            height={2.8}
            variant={zoom === z ? 'secondary' : 'primary'}
            onClick={() => setZoom(z)}
          >
            {z}%
          </EditorButton>
        ))}
      </div>
      <UIZoomProvider zoom={zoom}>
        <EditorText variant="primaryActive">
          Active: {EDITOR_BUILTIN_THEME_IDS[themeKey === 'dark' ? 'Dark' : themeKey === 'light' ? 'Light' : themeKey === 'redstone' ? 'Redstone' : 'HighContrast']} • 52 tokens live
        </EditorText>
      </UIZoomProvider>
    </EditorThemeProvider>
  );
}

function IconCatalogDemo(): React.ReactElement {
  const [tab, setTab] = useState<'mask' | 'pack'>('mask');
  const [rot, setRot] = useState<EditorIconRotation>(0);
  const [query, setQuery] = useState('');
  const packNames = Object.keys(EDITOR_PACK_ICONS) as EditorPackIconName[];
  const list = (tab === 'mask' ? EDITOR_ICON_NAMES : packNames)
    .filter((n) => !query.trim() || n.toLowerCase().includes(query.trim().toLowerCase()))
    .slice(0, 32);

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '0.6rem' }}>
      <div style={{ display: 'flex', gap: '0.4rem', flexWrap: 'wrap', alignItems: 'center' }}>
        <EditorButton height={3} variant={tab === 'mask' ? 'confirmation' : 'primary'} onClick={() => setTab('mask')}>
          DI Mask ({EDITOR_ICON_NAMES.length})
        </EditorButton>
        <EditorButton height={3} variant={tab === 'pack' ? 'confirmation' : 'primary'} onClick={() => setTab('pack')}>
          Pack ({packNames.length})
        </EditorButton>
        {([0, 90, 180, 270] as const).map((deg) => (
          <EditorButton key={deg} height={3} variant={rot === deg ? 'secondary' : 'primary'} onClick={() => setRot(deg)}>
            {deg}°
          </EditorButton>
        ))}
      </div>
      <EditorTextField value={query} placeholder="Filter icons..." hasClearButton onChange={setQuery} />
      <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.6rem' }}>
        {list.map((name) => (
          <div
            key={name}
            title={name}
            style={{
              display: 'flex',
              flexDirection: 'column',
              alignItems: 'center',
              width: '5.4rem',
              padding: '0.4rem',
              backgroundColor: 'var(--primaryBackground4)',
              border: '0.1rem solid var(--panelBorder)',
              gap: '0.3rem',
            }}
          >
            <EditorIcon icon={name} rotationClockWise={rot} imageState="active" />
            <EditorText
              variant="primaryMute"
              style={{
                fontSize: '0.9rem',
                maxWidth: '100%',
                overflow: 'hidden',
                textOverflow: 'ellipsis',
                whiteSpace: 'nowrap',
              }}
            >
              {name}
            </EditorText>
          </div>
        ))}
      </div>
    </div>
  );
}

function CheckboxDemo(): React.ReactElement {
  const [a, setA] = useState(true);
  const [b, setB] = useState(false);
  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '0.6rem' }}>
      <EditorCheckbox value={a} onChange={setA} title="Snap to Grid" description="Align selection bounds to chunk grid" />
      <EditorCheckbox value={b} onChange={setB} title="Lock Aspect Ratio" icon="lockLockedIconMedium" showIconUnchecked />
      <EditorCheckbox value={true} disabled title="Disabled Checked" />
    </div>
  );
}

function ToggleSwitchDemo(): React.ReactElement {
  const [on, setOn] = useState(true);
  const [off, setOff] = useState(false);
  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '0.6rem' }}>
      <EditorToggleSwitch title="Show Selection Wireframe" value={on} onChange={setOn} />
      <EditorToggleSwitch title="Air Masking" value={off} onChange={setOff} />
      <EditorToggleSwitch title="Disabled Switch" value={true} enable={false} />
    </div>
  );
}

function ToggleGroupDemo(): React.ReactElement {
  const [val, setVal] = useState('cube');
  return (
    <EditorToggleContainer
      title="Brush Shape (Paginated)"
      value={val}
      onChange={setVal}
      collapsible
      enablePagination
      pageSize={3}
      scrollToChangePages
      items={[
        { id: 'cube', label: 'Cube', icon: 'cubeIcon' },
        { id: 'sphere', label: 'Sphere', icon: 'sphereIcon', hasBadge: true },
        { id: 'cylinder', label: 'Cylinder', icon: 'cylinderIcon' },
        { id: 'pyramid', label: 'Pyramid', icon: 'pyramidIcon' },
        { id: 'hollow', label: 'Hollow', icon: 'cubeHollowIcon' },
      ]}
    />
  );
}

function TextFieldDemo(): React.ReactElement {
  const [idVal, setIdVal] = useState('minecraft:stone_bricks');
  const [notes, setNotes] = useState('Line 1: Overworld spawn\nLine 2: North tower');
  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '0.6rem' }}>
      <EditorTextField
        title="Block Identifier (regex validated)"
        value={idVal}
        onChange={setIdVal}
        hasClearButton
        regexPattern="^[a-z0-9_]+:[a-z0-9_]+$"
      />
      <EditorTextField
        title="Multiline Notes"
        value={notes}
        onChange={setNotes}
        multilineHeight={6.4}
      />
      <EditorTextField title="Disabled" value="Read-only value" disabled />
    </div>
  );
}

function NumberInputDemo(): React.ReactElement {
  const [radius, setRadius] = useState(8);
  const [opacity, setOpacity] = useState(0.75);
  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '0.6rem' }}>
      <EditorNumberInput
        title="Brush Radius (Integer + Slider)"
        value={radius}
        min={1}
        max={32}
        isInteger
        variant="InputFieldAndSlider"
        onChange={setRadius}
      />
      <EditorNumberInput
        title="Opacity (Percentage)"
        value={opacity}
        min={0}
        max={1}
        displayFormat="Percentage"
        variant="InputFieldAndSlider"
        onChange={setOpacity}
      />
      <EditorNumberInput
        title="InputField Only (Disabled)"
        value={42}
        variant="InputField"
        enable={false}
      />
    </div>
  );
}

function VectorInputDemo(): React.ReactElement {
  const [v3, setV3] = useState({ x: 128, y: 64, z: -32 });
  const [v2, setV2] = useState({ x: 16, y: 16, z: 0 });
  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '0.8rem' }}>
      <EditorVector3Input label="Origin (Vector3)" value={v3} isInteger showClearButton onChange={setV3} />
      <EditorVector2Input label="UV Offset (Vector2)" value={v2} onChange={setV2} />
    </div>
  );
}

function KeybindingDemo(): React.ReactElement {
  const [binding, setBinding] = useState<{
    keyCode: string;
    modifier: EditorKeyModifier;
    exclusive: boolean;
  }>({ keyCode: 'B', modifier: 'Control', exclusive: true });
  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '0.4rem' }}>
      <EditorKeybindingField
        title="Brush Tool"
        keyCode={binding.keyCode}
        modifier={binding.modifier}
        exclusive={binding.exclusive}
        status="confirm"
        statusMessage="Click shortcut field, then press any key combo"
        onBindingChanged={setBinding}
      />
      <EditorKeybindingField
        title="Conflict Demo"
        keyCode="Z"
        modifier="Control"
        status="error"
        statusMessage="Conflicts with Undo"
      />
    </div>
  );
}

function DropdownDemo(): React.ReactElement {
  const [val, setVal] = useState('replace');
  return (
    <div style={{ display: 'flex', alignItems: 'flex-end', gap: '0.8rem' }}>
      <div style={{ flex: 1 }}>
        <EditorDropdown
          title="Brush Mode"
          value={val}
          onChange={setVal}
          options={[
            { value: 'paint', label: 'Paint', icon: 'brushIcon' },
            { value: 'replace', label: 'Replace', icon: 'fillIcon' },
            { value: 'erase', label: 'Erase', icon: 'trashCanIcon' },
            { value: 'grass', label: 'Grass Block', image: 'minecraft:grass_block', imageType: 'Block' },
          ]}
        />
      </div>
      <EditorDropdown
        menuOnly
        title="Context Actions"
        value={val}
        onChange={setVal}
        options={[
          { value: 'paint', label: 'Duplicate' },
          { value: 'replace', label: 'Rename' },
          { value: 'erase', label: 'Delete' },
        ]}
      />
    </div>
  );
}

function ComboBoxDemo(): React.ReactElement {
  const [val, setVal] = useState('minecraft:grass_block');
  return (
    <EditorComboBox
      title="Target Block (editorUI:ComboBox)"
      dataType="Block"
      value={val}
      defaultValue="minecraft:stone"
      onChange={setVal}
      entries={[
        { value: 'minecraft:grass_block', label: 'Grass Block' },
        { value: 'minecraft:stone', label: 'Stone' },
        { value: 'minecraft:oak_planks', label: 'Oak Planks' },
        { value: 'minecraft:diamond_block', label: 'Diamond Block' },
        { value: 'minecraft:redstone_block', label: 'Redstone Block' },
      ]}
    />
  );
}

function ColorPickerDemo(): React.ReactElement {
  const [color, setColor] = useState<EditorRgbaColor>({
    red: 0.24,
    green: 0.52,
    blue: 0.15,
    alpha: 0.9,
  });
  return (
    <EditorColorPicker
      title="Ambient Fog Tint (HSV + Alpha)"
      value={color}
      variant="expanded"
      onChange={setColor}
    />
  );
}

function TagContainerDemo(): React.ReactElement {
  const [tags, setTags] = useState<readonly string[]>(['village', 'medieval']);
  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '0.6rem' }}>
      <EditorTagContainer
        title="Structure Tags (Primary)"
        tags={tags}
        tagsPool={['dungeon', 'overworld', 'nether', 'redstone']}
        onTagAdded={(t) => setTags((p) => [...p, t])}
        onTagRemoved={(t) => setTags((p) => p.filter((x) => x !== t))}
      />
      <EditorTagContainer
        title="Inverted Variant"
        variant="Inverted"
        tags={tags}
        tagsPool={['custom']}
        onTagAdded={(t) => setTags((p) => [...p, t])}
        onTagRemoved={(t) => setTags((p) => p.filter((x) => x !== t))}
      />
    </div>
  );
}

function DataPickerModalDemo(): React.ReactElement {
  const [picked, setPicked] = useState('minecraft:grass_block');
  return (
    <EditorDataPickerModal
      dataType="Block"
      selectedId={picked}
      onDataPicked={setPicked}
      onMakeList={() => undefined}
    />
  );
}

function BlockListAndTableDemo(): React.ReactElement {
  const [list, setList] = useState<readonly EditorWeightedBlock[]>([
    { blockId: 'minecraft:stone', weight: 60, color: '#7d7d7d' },
    { blockId: 'minecraft:cobblestone', weight: 30, color: '#616161' },
    { blockId: 'minecraft:mossy_cobblestone', weight: 10, color: '#587846' },
  ]);
  const [sel, setSel] = useState(0);
  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '0.8rem' }}>
      <div style={{ display: 'flex', alignItems: 'center', gap: '0.8rem' }}>
        <EditorText variant="primaryMute">PaletteItems:</EditorText>
        <EditorPaletteItem data={{ type: 'Simple', blockId: 'minecraft:grass_block' }} />
        <EditorPaletteItem data={{ type: 'Probability', blocks: list }} />
      </div>
      <EditorBlockList blockList={list} onChange={setList} />
      <EditorBlockTable
        numOfItems={6}
        selectedIndex={sel}
        onSelect={(i) => setSel(i)}
        blocks={['minecraft:grass_block', 'minecraft:stone', 'minecraft:oak_planks', 'minecraft:diamond_block']}
      />
    </div>
  );
}

function ListViewControlDemo(): React.ReactElement {
  const [sort, setSort] = useState<EditorListSortOption>('NameAsc');
  const [filter, setFilter] = useState('');
  const [tags, setTags] = useState<readonly string[]>(['village']);
  const [showOpts, setShowOpts] = useState([
    { id: 'ro', label: 'Read-Only', checked: true },
    { id: 'tags', label: 'Show Tags', checked: true },
  ]);
  return (
    <EditorListViewControl
      dataCount={24}
      selectedSortOption={sort}
      onSortChange={setSort}
      nameFilter={filter}
      onNameFilterChange={setFilter}
      tagFilter={tags}
      tagPool={['village', 'nether', 'redstone']}
      onTagFilterChange={setTags}
      showOptions={showOpts}
      onShowOptionToggle={(id) =>
        setShowOpts((p) => p.map((o) => (o.id === id ? { ...o, checked: !o.checked } : o)))
      }
    />
  );
}

function CollectionTreeDemo(): React.ReactElement {
  const [selected, setSelected] = useState('e1');
  const [folders, setFolders] = useState<readonly EditorTreeFolder[]>([
    {
      id: 'f-terrain',
      label: 'Terrain Volumes',
      entries: [
        { id: 'e1', label: 'Spawn Plateau', icon: 'cubeIcon' },
        { id: 'e2', label: 'River Basin', icon: 'sphereIcon' },
      ],
    },
    {
      id: 'f-structures',
      label: 'Structures',
      entries: [
        { id: 'e3', label: 'Watchtower', icon: 'structureIcon' },
      ],
    },
  ]);

  return (
    <EditorCollectionTree
      folders={folders}
      selectedEntryId={selected}
      onSelectEntry={setSelected}
      onMoveEntry={(entryId, targetFolderId) => {
        let moving: { id: string; label: string; icon?: string } | null = null;
        const stripped = folders.map((f) => {
          const found = f.entries.find((e) => e.id === entryId);
          if (found) moving = found;
          return { ...f, entries: f.entries.filter((e) => e.id !== entryId) };
        });
        if (!moving) return;
        setFolders(
          stripped.map((f) =>
            f.id === targetFolderId ? { ...f, entries: [...f.entries, moving!] } : f,
          ),
        );
      }}
    />
  );
}

function ListPaneDemo(): React.ReactElement {
  const [selectedId, setSelectedId] = useState('s1');
  const [items, setItems] = useState<readonly EditorListPaneSlotItem[]>([
    { id: 's1', group: 'Quick Blocks', label: 'Grass Block', subLabel: 'Terrain', variant: 'Image', image: 'minecraft:grass_block' },
    { id: 's2', group: 'Quick Blocks', label: 'Diamond Block', subLabel: 'Ore', variant: 'Image', image: 'minecraft:diamond_block' },
    { id: 's3', group: 'Controls', label: 'Snap Bounds', variant: 'Bool', checked: true },
    { id: 's4', group: 'Controls', label: 'Apply Brush', variant: 'Button', icon: 'brushIcon' },
  ]);
  return (
    <EditorListPane
      items={items}
      columnCount={2}
      selectedId={selectedId}
      onSlotClick={(it) => setSelectedId(it.id)}
      onBoolToggle={(id, next) =>
        setItems((p) => p.map((x) => (x.id === id ? { ...x, checked: next } : x)))
      }
    />
  );
}

function GraphDemo(): React.ReactElement {
  const [mode, setMode] = useState<'Bezier' | 'Linear'>('Bezier');
  const [nodes, setNodes] = useState<readonly EditorGraphNode[]>([
    { id: 'n1', x: 0, y: 0.15 },
    { id: 'n2', x: 0.35, y: 0.78 },
    { id: 'n3', x: 0.72, y: 0.42 },
    { id: 'n4', x: 1, y: 0.92 },
  ]);
  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '0.6rem' }}>
      <div style={{ display: 'flex', gap: '0.4rem' }}>
        <EditorButton height={2.8} variant={mode === 'Bezier' ? 'confirmation' : 'primary'} onClick={() => setMode('Bezier')}>
          Bezier
        </EditorButton>
        <EditorButton height={2.8} variant={mode === 'Linear' ? 'confirmation' : 'primary'} onClick={() => setMode('Linear')}>
          Linear
        </EditorButton>
      </div>
      <EditorGraph nodes={nodes} mode={mode} onChange={setNodes} />
    </div>
  );
}

function TimelinesDemo(): React.ReactElement {
  const [colors, setColors] = useState<readonly EditorColorTimelineNode[]>([
    { id: 'c0', time: 0, color: { red: 0.95, green: 0.45, blue: 0.2, alpha: 1 } },
    { id: 'c1', time: 0.5, color: { red: 0.25, green: 0.75, blue: 0.95, alpha: 1 } },
    { id: 'c2', time: 1, color: { red: 0.12, green: 0.14, blue: 0.38, alpha: 1 } },
  ]);
  const [nums, setNums] = useState<readonly EditorGraphNode[]>([
    { id: 'nt0', x: 0, y: 0.2 },
    { id: 'nt1', x: 0.5, y: 0.9 },
    { id: 'nt2', x: 1, y: 0.3 },
  ]);
  const [vx, setVx] = useState<readonly EditorGraphNode[]>([{ id: 'x0', x: 0, y: 0.2 }, { id: 'x1', x: 1, y: 0.85 }]);
  const [vy, setVy] = useState<readonly EditorGraphNode[]>([{ id: 'y0', x: 0, y: 0.5 }, { id: 'y1', x: 1, y: 0.4 }]);
  const [vz, setVz] = useState<readonly EditorGraphNode[]>([{ id: 'z0', x: 0, y: 0.85 }, { id: 'z1', x: 1, y: 0.2 }]);
  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '0.8rem' }}>
      <EditorColorTimeline title="Sky Color Timeline" nodes={colors} onChange={setColors} />
      <EditorNumberTimeline title="Fog Density Timeline" nodes={nums} onChange={setNums} />
      <EditorVector3Timeline
        xNodes={vx}
        yNodes={vy}
        zNodes={vz}
        onChange={(axis, next) => {
          if (axis === 'x') setVx(next);
          else if (axis === 'y') setVy(next);
          else setVz(next);
        }}
      />
    </div>
  );
}

function TimelinePlayerDemo(): React.ReactElement {
  const [duration, setDuration] = useState(12);
  const [time, setTime] = useState(3.5);
  const [playing, setPlaying] = useState(false);
  const [group, setGroup] = useState('cam');
  return (
    <EditorTimelinePlayer
      duration={duration}
      time={time}
      isPlaying={playing}
      groups={[
        { id: 'cam', label: 'Camera Track' },
        { id: 'fx', label: 'Lighting Track' },
      ]}
      selectedGroupId={group}
      entries={[
        { id: 'e1', label: 'Position', groupId: 'cam', keyframes: [{ id: 'k1', time: 1 }, { id: 'k2', time: 5.5 }, { id: 'k3', time: 10 }] },
        { id: 'e2', label: 'Rotation', groupId: 'cam', keyframes: [{ id: 'k4', time: 2 }, { id: 'k5', time: 8 }] },
        { id: 'e3', label: 'Sun Angle', groupId: 'fx', keyframes: [{ id: 'k6', time: 0 }, { id: 'k7', time: 12 }] },
      ]}
      onTimeChange={setTime}
      onTogglePlay={() => setPlaying((p) => !p)}
      onStop={() => {
        setPlaying(false);
        setTime(0);
      }}
      onGroupChange={setGroup}
      onDurationChanged={setDuration}
      onRedistribute={() => setTime(duration / 2)}
    />
  );
}

function MinimapDemo(): React.ReactElement {
  const [mode, setMode] = useState<'FollowPlayer' | 'FreeCenter'>('FollowPlayer');
  const [clicked, setClicked] = useState<string>('None');
  return (
    <div style={{ display: 'flex', alignItems: 'flex-start', gap: '1rem', flexWrap: 'wrap' }}>
      <EditorMinimap
        trackingMode={mode}
        onToggleTrackingMode={setMode}
        onMarkerClick={(m) => setClicked(`${m.variant}: ${m.label}`)}
      />
      <EditorText variant="primaryDefault">Last clicked marker: {clicked}</EditorText>
    </div>
  );
}

function ActionBarDemo(): React.ReactElement {
  const [selected, setSelected] = useState('select');
  const [hiddenIds, setHiddenIds] = useState<Readonly<Record<string, boolean>>>({});
  const left: EditorActionItemSpec[] = [
    { id: 'undo', title: 'Undo', icon: 'undoIcon', visibleInTray: !hiddenIds.undo },
    { id: 'redo', title: 'Redo', icon: 'redoIcon', visibleInTray: !hiddenIds.redo },
    { id: 'select', title: 'Selection', icon: 'marqueeIcon', selected: selected === 'select', hasMenu: true, visibleInTray: !hiddenIds.select, onClick: () => setSelected('select') },
    { id: 'brush', title: 'Brush', icon: 'brushIcon', selected: selected === 'brush', hasBadge: true, visibleInTray: !hiddenIds.brush, onClick: () => setSelected('brush') },
  ];
  const right: EditorActionItemSpec[] = [
    { id: 'play', title: 'Test World', icon: 'playIcon', visibleInTray: !hiddenIds.play },
    { id: 'settings', title: 'Settings', icon: 'settingsIcon', visibleInTray: !hiddenIds.settings },
  ];
  return (
    <EditorActionBar
      leftItems={left}
      rightItems={right}
      onToggleTrayItem={(id) => setHiddenIds((p) => ({ ...p, [id]: !p[id] }))}
    />
  );
}

function ToolRailDemo(): React.ReactElement {
  const [tool, setTool] = useState('selection');
  const [hovered, setHovered] = useState(false);
  return (
    <div style={{ display: 'flex', gap: '1rem', alignItems: 'center' }}>
      <EditorToolRail
        selectedToolId={tool}
        onSelectTool={setTool}
        onHoverChanged={setHovered}
        tools={[
          { id: 'selection', label: 'Selection', icon: 'marqueeIcon' },
          { id: 'brush', label: 'Brush Paint', icon: 'brushIcon' },
          { id: 'paste', label: 'Paste Preview', icon: 'pasteIcon' },
          { id: 'fill', label: 'Smart Fill', icon: 'fillIcon' },
          { id: 'structure', label: 'Structure', icon: 'structureIcon' },
        ]}
      />
      <EditorText variant="primaryDefault">
        Selected: <strong>{tool}</strong> (rail hover: {hovered ? 'expanded' : 'idle'})
      </EditorText>
    </div>
  );
}

function HotbarDemo(): React.ReactElement {
  const [slot, setSlot] = useState(0);
  const [paletteIdx, setPaletteIdx] = useState(0);
  const palettes = ['Terrain', 'Architecture', 'Redstone'];
  const slots: EditorPaletteItemData[] = [
    { type: 'Simple', blockId: 'minecraft:grass_block' },
    { type: 'Simple', blockId: 'minecraft:stone' },
    {
      type: 'Probability',
      blocks: [
        { blockId: 'minecraft:cobblestone', weight: 65, color: '#707070' },
        { blockId: 'minecraft:mossy_cobblestone', weight: 35, color: '#5d8a42' },
      ],
    },
    { type: 'Simple', blockId: 'minecraft:oak_planks' },
    { type: 'Simple', blockId: 'minecraft:glass' },
    { type: 'Simple', blockId: 'minecraft:redstone_block' },
    { type: 'Simple', blockId: 'minecraft:gold_block' },
    { type: 'Simple', blockId: 'minecraft:diamond_block' },
    { type: 'Simple', blockId: 'minecraft:obsidian' },
  ];
  return (
    <EditorHotbarPanel
      paletteName={palettes[paletteIdx]}
      slots={slots}
      selectedIndex={slot}
      onSelectSlot={setSlot}
      onPrevPalette={() => setPaletteIdx((i) => (i + palettes.length - 1) % palettes.length)}
      onNextPalette={() => setPaletteIdx((i) => (i + 1) % palettes.length)}
    />
  );
}

function DrawerSplitDemo(): React.ReactElement {
  const [collapsed, setCollapsed] = useState(false);
  const [locked, setLocked] = useState(true);
  return (
    <div style={{ height: '18rem', width: '100%' }}>
      <EditorSplitLayout direction="Horizontal">
        <EditorDrawer
          id="tool-drawer"
          title="ToolDrawer"
          side="left"
          defaultSizePx={190}
          collapsed={collapsed}
          locked={locked}
          onCollapsedChange={setCollapsed}
          onLockedChange={setLocked}
        >
          <EditorText variant="primaryDefault">Drag divider edge to resize drawer live.</EditorText>
        </EditorDrawer>
        <div
          style={{
            flex: 1,
            backgroundColor: 'var(--primaryBackground4)',
            border: '0.2rem solid var(--viewportOutline)',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
          }}
        >
          <EditorText variant="primaryMute">Static Viewport Panel</EditorText>
        </div>
      </EditorSplitLayout>
    </div>
  );
}

function TabContainerDemo(): React.ReactElement {
  const [tab, setTab] = useState('brush');
  return (
    <EditorTabContainer
      selectedTab={tab}
      onSelectTab={setTab}
      onMenuClick={() => undefined}
      tabs={[
        { id: 'brush', label: 'Brush', icon: 'brushIcon', content: <EditorText variant="primaryDefault">Brush shape & radius settings.</EditorText> },
        { id: 'mask', label: 'Mask', icon: 'filterIcon', content: <EditorText variant="primaryDefault">Block replacement filter mask.</EditorText> },
        { id: 'palette', label: 'Palette', icon: 'paletteIcon', content: <EditorText variant="primaryDefault">Weighted block palette distribution.</EditorText> },
        { id: 'locked', label: 'Disabled', icon: 'lockLockedIconMedium', disabled: true, content: null },
      ]}
    />
  );
}

function TooltipDemo(): React.ReactElement {
  const [pos, setPos] = useState<EditorTooltipPosition>('Top');
  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '1.2rem', alignItems: 'center', padding: '4rem 1rem' }}>
      <div style={{ width: '20rem' }}>
        <EditorDropdown
          title="Placement (12 Directions)"
          value={pos}
          onChange={setPos}
          options={EDITOR_TOOLTIP_POSITIONS.map((p) => ({ value: p, label: p }))}
        />
      </div>
      <EditorTooltip
        title="Brush Paint Tool"
        description="Paints blocks onto world surfaces using the active hotbar slot."
        shortcut="B"
        image="minecraft:grass_block"
        position={pos}
        forceVisible
      >
        <EditorButton icon="brushIcon">Hover / Anchored Target</EditorButton>
      </EditorTooltip>
    </div>
  );
}

/* ==================== ALL 54 EXACT EDITOR T1 GALLERY ITEMS ==================== */

export const EDITOR_GALLERY_ITEMS: readonly T1GallerySpec[] = [
  {
    id: 'editor.theme_provider',
    name: 'EditorThemeProvider & UIZoomProvider',
    layer: 'editor',
    category: 'theming_and_primitives',
    description: '4 built-in themes (Dark/Light/Redstone/HighContrast) × 52 --camelCase CSS tokens + 5 UIZoom levels.',
    variants: ['Dark', 'Light', 'Redstone', 'HighContrast', 'Custom', 'Zoom 50%/75%/100%/125%/150%'],
    states: ['default'],
    render: (props) => (
      <EditorGalleryFrame themeScope={props?.themeScope}>
        <ThemeProviderDemo />
      </EditorGalleryFrame>
    ),
  },
  {
    id: 'editor.image',
    name: 'EditorImage',
    layer: 'editor',
    category: 'theming_and_primitives',
    description: 'Point/linear static, animated sprite-sheet, GIF, and CSS-mask tinted Editor image primitive.',
    variants: ['Static', 'Animated (sprite-sheet)', 'Gif', "type: 'image' | 'mask'", "filtering: 'point' | 'linear'"],
    states: ['active', 'default', 'mute', 'disabled', 'inherit'],
    render: (props) => (
      <EditorGalleryFrame themeScope={props?.themeScope}>
        <div style={{ display: 'flex', gap: '1.2rem', alignItems: 'center', flexWrap: 'wrap' }}>
          <EditorImage src="/pack/textures/editor/Brush.png" type="image" filtering="point" width={3.6} height={3.6} />
          <EditorImage src="/hbui/assets/Brush-20e62e796525de275b66.png" type="mask" imageState="active" width={3.2} height={3.2} />
          <EditorImage src="/hbui/assets/Brush-20e62e796525de275b66.png" type="mask" imageState="mute" width={3.2} height={3.2} />
          <EditorImage src="/hbui/assets/Brush-20e62e796525de275b66.png" type="mask" maskColor="var(--coordinate2)" width={3.2} height={3.2} />
          <EditorImage src="/pack/textures/editor/Selection.gif" type="image" width={4.8} height={3.6} />
        </div>
      </EditorGalleryFrame>
    ),
  },
  {
    id: 'editor.icon',
    name: 'EditorIcon (118 Built-in CSS-Mask Icons)',
    layer: 'editor',
    category: 'theming_and_primitives',
    description: 'All 118 DI CSS-mask icons + 95 resource pack icons with Small/Medium/Large sizes & 0/90/180/270° rotation.',
    variants: ['118 named icons in DI', 'Small (0.5rem)', 'Medium (1rem)', 'Large (2.4rem)', 'rotation: 0/90/180/270deg'],
    states: ['active', 'default', 'mute', 'disabled'],
    render: (props) => (
      <EditorGalleryFrame themeScope={props?.themeScope}>
        <IconCatalogDemo />
      </EditorGalleryFrame>
    ),
  },
  {
    id: 'editor.data_image',
    name: 'EditorDataImage (Block / GeoItem / Structure / Icon Thumbnail)',
    layer: 'editor',
    category: 'theming_and_primitives',
    description: 'Thumbnail renderer resolving Default URL, Block (geo-item://), Icon, and Structure (structure://).',
    variants: ['Default (URL)', 'Block (atlas + fallback map + live geo-item://)', 'Icon (BI)', 'Structure (structure:// with optional border)'],
    states: ['default', 'disabled', 'hasBorder'],
    render: (props) => (
      <EditorGalleryFrame themeScope={props?.themeScope}>
        <div style={{ display: 'flex', gap: '1rem', alignItems: 'center', flexWrap: 'wrap' }}>
          <EditorDataImage type="Block" value="minecraft:grass_block" size={4} hasBorder />
          <EditorDataImage type="Block" value="minecraft:diamond_block" size={4} hasBorder />
          <EditorDataImage type="Structure" value="demo-house" size={4} hasBorder />
          <EditorDataImage type="Icon" value="worldIcon" size={4} hasBorder />
          <EditorDataImage type="Block" value="minecraft:stone" size={4} hasBorder disabled />
        </div>
      </EditorGalleryFrame>
    ),
  },
  {
    id: 'editor.text',
    name: 'EditorText',
    layer: 'editor',
    category: 'theming_and_primitives',
    description: 'Themed Editor typography supporting all 13 color/header variants, bold, inline, and word-break.',
    variants: ['primaryActive', 'primaryDefault', 'primaryMute', 'secondaryActive', 'secondaryDefault', 'coordinate1/cancel', 'coordinate2/confirm', 'coordinate3', 'primaryDisabled', 'header', 'primaryBackground1'],
    states: ['default', 'bold', 'inline', 'breakWord'],
    render: (props) => (
      <EditorGalleryFrame themeScope={props?.themeScope}>
        <div style={{ display: 'flex', flexDirection: 'column', gap: '0.3rem' }}>
          <EditorText variant="header">Header Typography (1.5×)</EditorText>
          <EditorText variant="primaryActive" bold>primaryActive (bold)</EditorText>
          <EditorText variant="primaryDefault">primaryDefault</EditorText>
          <EditorText variant="primaryMute">primaryMute</EditorText>
          <div style={{ display: 'flex', gap: '1rem' }}>
            <EditorText inline variant="coordinate1">coordinate1 / X</EditorText>
            <EditorText inline variant="coordinate2">coordinate2 / Y</EditorText>
            <EditorText inline variant="coordinate3">coordinate3 / Z</EditorText>
            <EditorText inline variant="primaryDisabled">primaryDisabled</EditorText>
          </div>
        </div>
      </EditorGalleryFrame>
    ),
  },
  {
    id: 'editor.text_markup',
    name: 'EditorTextMarkup',
    layer: 'editor',
    category: 'theming_and_primitives',
    description: 'Inline rich markup parser supporting Info, Style, Icon, Input, Block, Link, List, and NewLine tags.',
    variants: ['rich inline markup', 'useTextOnlyTags', 'inline vs block'],
    states: ['default'],
    render: (props) => (
      <EditorGalleryFrame themeScope={props?.themeScope}>
        <EditorTextMarkup text="[Icon:brushIcon] [Style:bold]Active Brush[/Style] at [Info:PlayerPos] • [Info:FPS] • Press [Input:Ctrl+Z] to undo • Block: [Block:minecraft:grass_block] • [Link:Docs|https://learn.microsoft.com]" />
      </EditorGalleryFrame>
    ),
  },
  {
    id: 'editor.flex_box',
    name: 'EditorFlexBox (Property Container)',
    layer: 'editor',
    category: 'layout_and_chrome',
    description: 'Flexible row/column container with margin flags, alignment, wrapping, and visibility gating.',
    variants: ['direction: Column | Row', 'margins: None | Top | Right | Bottom | Left | All', 'alignment: Start | Center | End', 'wrap'],
    states: ['visible', 'hidden'],
    render: (props) => (
      <EditorGalleryFrame themeScope={props?.themeScope}>
        <EditorFlexBox direction="Row" horizontalAlignment="Center" verticalAlignment="Center" wrap margins="All" style={{ border: '0.2rem dashed var(--elementBorder)', padding: '0.6rem' }}>
          <EditorButton height={3}>Slot A</EditorButton>
          <EditorButton height={3} variant="secondary">Slot B</EditorButton>
          <EditorButton height={3} variant="confirmation">Slot C</EditorButton>
        </EditorFlexBox>
      </EditorGalleryFrame>
    ),
  },
  {
    id: 'editor.divider',
    name: 'EditorDivider (editorUI:Divider)',
    layer: 'editor',
    category: 'layout_and_chrome',
    description: 'Etched horizontal and vertical 2-tone bevel dividers.',
    variants: ['horizontal (default)', 'vertical'],
    states: ['default'],
    render: (props) => (
      <EditorGalleryFrame themeScope={props?.themeScope}>
        <EditorText variant="primaryDefault">Section Above</EditorText>
        <EditorDivider />
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.6rem', height: '3rem' }}>
          <EditorText inline variant="primaryDefault">Left</EditorText>
          <EditorDivider vertical />
          <EditorText inline variant="primaryDefault">Right</EditorText>
        </div>
      </EditorGalleryFrame>
    ),
  },
  {
    id: 'editor.keycap_badge',
    name: 'EditorKeycapBadge',
    layer: 'editor',
    category: 'theming_and_primitives',
    description: '9-slice keyboard keycap badge using keyboard-key asset and theme-aware style inversion.',
    variants: ['primary', 'secondary', 'theme-inverted light/dark pill'],
    states: ['default'],
    render: (props) => (
      <EditorGalleryFrame themeScope={props?.themeScope}>
        <div style={{ display: 'flex', gap: '0.8rem', alignItems: 'center', flexWrap: 'wrap' }}>
          <EditorKeycapBadge label="Ctrl" />
          <EditorKeycapBadge label="Shift" />
          <EditorKeycapBadge label="Z" />
          <EditorKeycapBadge label="Space" variant="secondary" />
        </div>
      </EditorGalleryFrame>
    ),
  },
  {
    id: 'editor.button',
    name: 'EditorButton (editorUI:Button)',
    layer: 'editor',
    category: 'buttons_and_actions',
    description: 'Editor pressable button with primary, secondary, confirmation, destructive, icon-only, and disabled states.',
    variants: ['primary', 'secondary', 'confirmation (success)', 'destructive', 'icon-only (hideLabel / shrinkToIcon)'],
    states: ['default', 'hovered', 'focused (insetFocus option)', 'pressed', 'disabled'],
    render: (props) => (
      <EditorGalleryFrame themeScope={props?.themeScope}>
        <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.6rem' }}>
          <EditorButton icon="brushIcon">Primary</EditorButton>
          <EditorButton variant="secondary" icon="copyIcon">Secondary</EditorButton>
          <EditorButton variant="confirmation" icon="checkmarkIcon">Confirm</EditorButton>
          <EditorButton variant="destructive" icon="trashCanIcon">Destroy</EditorButton>
          <EditorButton icon="settingsIcon" hideLabel insetFocus />
          <EditorButton disabled>Disabled</EditorButton>
        </div>
      </EditorGalleryFrame>
    ),
  },
  {
    id: 'editor.icon_button',
    name: 'EditorIconButton',
    layer: 'editor',
    category: 'buttons_and_actions',
    description: 'Compact square icon-only button supporting primary/secondary/mute variants and 90° rotations.',
    variants: ['compact icon-only button', 'primary / secondary / mute', '0/90/180/270 iconRotation'],
    states: ['default', 'hovered', 'focused', 'pressed', 'disabled'],
    render: (props) => (
      <EditorGalleryFrame themeScope={props?.themeScope}>
        <div style={{ display: 'flex', gap: '0.6rem', alignItems: 'center' }}>
          <EditorIconButton icon="arrowUpIconMedium" variant="primary" title="0°" />
          <EditorIconButton icon="arrowUpIconMedium" variant="primary" iconRotation={90} title="90°" />
          <EditorIconButton icon="settingsIcon" variant="secondary" title="Secondary" />
          <EditorIconButton icon="closeIconMedium" variant="mute" title="Mute" />
          <EditorIconButton icon="lockLockedIconMedium" disabled title="Disabled" />
        </div>
      </EditorGalleryFrame>
    ),
  },
  {
    id: 'editor.button_pane',
    name: 'EditorButtonPane (editorUI:ButtonPane)',
    layer: 'editor',
    category: 'buttons_and_actions',
    description: 'Vertical, horizontal, and wrapping button group layout container.',
    variants: ['Vertical', 'Horizontal', 'Wrapping'],
    states: ['default'],
    render: (props) => (
      <EditorGalleryFrame themeScope={props?.themeScope}>
        <EditorButtonPane
          layout="Wrapping"
          items={[
            { id: 'fill', label: 'Fill', icon: 'fillIcon', variant: 'confirmation' },
            { id: 'copy', label: 'Copy', icon: 'copyIcon', variant: 'primary' },
            { id: 'rotate', label: 'Rotate', icon: 'rotateIcon', variant: 'secondary' },
            { id: 'clear', label: 'Clear', icon: 'trashCanIcon', variant: 'destructive' },
          ]}
        />
      </EditorGalleryFrame>
    ),
  },
  {
    id: 'editor.link',
    name: 'EditorLink (editorUI:Link)',
    layer: 'editor',
    category: 'buttons_and_actions',
    description: 'Inline external/internal action link with primary & coordinate3 styles, underline, and external icon.',
    variants: ['primary', 'coordinate3 (blue)', 'underline', 'showIcon (externalLinkIcon)', 'ellipsis'],
    states: ['default', 'hovered', 'focused', 'disabled'],
    render: (props) => (
      <EditorGalleryFrame themeScope={props?.themeScope}>
        <div style={{ display: 'flex', gap: '1rem', flexWrap: 'wrap', alignItems: 'center' }}>
          <EditorLink text="Bedrock Editor Docs" variant="coordinate3" underline showIcon />
          <EditorLink text="Primary Link" variant="primary" showIcon={false} />
          <EditorLink text="Disabled Link" disabled />
        </div>
      </EditorGalleryFrame>
    ),
  },
  {
    id: 'editor.checkbox',
    name: 'EditorCheckbox (editorUI:Boolean Checkbox)',
    layer: 'editor',
    category: 'inputs_and_property_items',
    description: '3.2rem square boolean checkbox with optional custom icon, description, and disabled state.',
    variants: ['Checkbox (default size 3.2rem)', 'custom icon + showIconUnchecked', 'with label & description'],
    states: ['unchecked', 'checked', 'hovered', 'focused', 'disabled'],
    render: (props) => (
      <EditorGalleryFrame themeScope={props?.themeScope}>
        <CheckboxDemo />
      </EditorGalleryFrame>
    ),
  },
  {
    id: 'editor.toggle_switch',
    name: 'EditorToggleSwitch (editorUI:Boolean ToggleSwitch)',
    layer: 'editor',
    category: 'inputs_and_property_items',
    description: '6rem × 2.8rem animated elastic toggle switch variant of editorUI:Boolean.',
    variants: ['ToggleSwitch variant of editorUI:Boolean wrapping Ore BaseSwitch'],
    states: ['off', 'on', 'animating', 'hovered', 'focused', 'disabled'],
    render: (props) => (
      <EditorGalleryFrame themeScope={props?.themeScope}>
        <ToggleSwitchDemo />
      </EditorGalleryFrame>
    ),
  },
  {
    id: 'editor.toggle_button_and_group',
    name: 'EditorToggleButton, ToggleHeader & ToggleContainer (editorUI:ToggleGroup)',
    layer: 'editor',
    category: 'buttons_and_actions',
    description: 'Segmented toggle strip with icons, badge dots, collapsible header, and wheel pagination.',
    variants: ['icon+text toggle button', 'textToggle', 'inlineContent', 'paginated / scrollable ToggleContainer', 'collapsible ToggleHeader', 'badge dot'],
    states: ['unselected', 'selected', 'hovered', 'focused', 'pressed', 'disabled', 'expanded/collapsed'],
    render: (props) => (
      <EditorGalleryFrame themeScope={props?.themeScope}>
        <ToggleGroupDemo />
      </EditorGalleryFrame>
    ),
  },
  {
    id: 'editor.text_field',
    name: 'EditorTextField (editorUI:String)',
    layer: 'editor',
    category: 'inputs_and_property_items',
    description: 'Single-line and multiline text input with clear button and live regex error validation.',
    variants: ['single-line', 'multiline (multilineHeight)', 'inlineLabel', 'hasClearButton (JR)', 'regexPattern validation', 'centerContent'],
    states: ['default', 'hovered', 'focused', 'error (invalid regex)', 'disabled'],
    render: (props) => (
      <EditorGalleryFrame themeScope={props?.themeScope}>
        <TextFieldDemo />
      </EditorGalleryFrame>
    ),
  },
  {
    id: 'editor.number_input_and_slider',
    name: 'EditorNumberInput & NumberSlider (editorUI:Number)',
    layer: 'editor',
    category: 'inputs_and_property_items',
    description: 'Numeric field and interactive drag slider supporting integer, float, and percentage formats.',
    variants: ['InputField', 'InputFieldAndSlider (with BaseSlider)', 'Integer vs Float (isInteger)', 'Default vs Percentage display'],
    states: ['default', 'hovered', 'focused', 'dragging', 'out-of-range error', 'disabled'],
    render: (props) => (
      <EditorGalleryFrame themeScope={props?.themeScope}>
        <NumberInputDemo />
      </EditorGalleryFrame>
    ),
  },
  {
    id: 'editor.vector_input',
    name: 'EditorVector2 & EditorVector3 Input (editorUI:Vector2 / Vector3)',
    layer: 'editor',
    category: 'inputs_and_property_items',
    description: 'Color-coded X (--coordinate1), Y (--coordinate2), Z (--coordinate3) coordinate inputs.',
    variants: ['Vector2 (hideZAxis)', 'Vector3 (X/Y/Z)', 'Integer vs Float', 'showClearButton'],
    states: ['default', 'focused', 'error', 'disabled'],
    render: (props) => (
      <EditorGalleryFrame themeScope={props?.themeScope}>
        <VectorInputDemo />
      </EditorGalleryFrame>
    ),
  },
  {
    id: 'editor.keybinding_field',
    name: 'EditorKeybindingField',
    layer: 'editor',
    category: 'inputs_and_property_items',
    description: 'Interactive key + modifier capture row with exclusive toggle and confirm/conflict indicators.',
    variants: ['key + modifier (None/Alt/Control/Shift/Any) capture field with exclusive checkbox'],
    states: ['idle', 'recording/focused', 'confirm', 'conflict error', 'disabled'],
    render: (props) => (
      <EditorGalleryFrame themeScope={props?.themeScope}>
        <KeybindingDemo />
      </EditorGalleryFrame>
    ),
  },
  {
    id: 'editor.dropdown',
    name: 'EditorDropdown (editorUI:Dropdown + MenuOnly Context Menu)',
    layer: 'editor',
    category: 'selection_and_pickers',
    description: 'Standard dropdown selector and menuOnly context button supporting icons & block thumbnails.',
    variants: ['standard trigger + dropdown menu', 'menuOnly (anchored context menu)', 'image/icon options', 'maxVisibleOptionCount (default 5)'],
    states: ['closed', 'open', 'item selected', 'hovered', 'focused', 'disabled'],
    render: (props) => (
      <EditorGalleryFrame themeScope={props?.themeScope}>
        <DropdownDemo />
      </EditorGalleryFrame>
    ),
  },
  {
    id: 'editor.combobox_list_search',
    name: 'EditorListSearchField & ComboBox (editorUI:ComboBox)',
    layer: 'editor',
    category: 'selection_and_pickers',
    description: 'Searchable combobox supporting Custom, Block, and Entity data types with live thumbnails.',
    variants: ['Custom entries', 'Block picker (with block thumbnail)', 'Entity picker', 'showImage'],
    states: ['closed', 'searching/open', 'noResults', 'disabled'],
    render: (props) => (
      <EditorGalleryFrame themeScope={props?.themeScope}>
        <ComboBoxDemo />
      </EditorGalleryFrame>
    ),
  },
  {
    id: 'editor.color_picker',
    name: 'EditorColorPicker (editorUI:ColorPicker)',
    layer: 'editor',
    category: 'selection_and_pickers',
    description: 'Interactive HSV color picker with 13-stop hue rainbow, 2D S/V gradient plane, alpha slider, and RGBA fields.',
    variants: ['Default (popup gradient)', 'Inline', 'Expanded', 'Swatch', 'RGB vs RGBA (hideAlpha / hiddenAlpha)'],
    states: ['closed', 'popup open', 'dragging 2D gradient/hue/alpha', 'disabled'],
    render: (props) => (
      <EditorGalleryFrame themeScope={props?.themeScope}>
        <ColorPickerDemo />
      </EditorGalleryFrame>
    ),
  },
  {
    id: 'editor.tag_container',
    name: 'EditorTagContainer (editorUI:TagContainer)',
    layer: 'editor',
    category: 'selection_and_pickers',
    description: 'Primary & Inverted removable tag chips with pool selector popover and custom tag creation.',
    variants: ['Primary', 'Inverted', 'removable tag chips + pool selector menu + add-new-tag modal'],
    states: ['default', 'menuOpen', 'hovered', 'disabled'],
    render: (props) => (
      <EditorGalleryFrame themeScope={props?.themeScope}>
        <TagContainerDemo />
      </EditorGalleryFrame>
    ),
  },
  {
    id: 'editor.data_picker_modal',
    name: 'EditorDataPickerModal (Block / Entity / Structure Picker)',
    layer: 'editor',
    category: 'selection_and_pickers',
    description: 'Block/Entity/Structure picker with Name vs Color proximity search, Recently Used strip, and swatches.',
    variants: ['Search by Name vs Search by Color (zD)', 'Recently Used list', 'averageColor swatch', 'Make List action'],
    states: ['default', 'hovered', 'pressed', 'selected'],
    render: (props) => (
      <EditorGalleryFrame themeScope={props?.themeScope}>
        <DataPickerModalDemo />
      </EditorGalleryFrame>
    ),
  },
  {
    id: 'editor.block_list_and_table',
    name: 'EditorBlockList, BlockTable & PaletteItem (editorUI:BlockList / BlockTable)',
    layer: 'editor',
    category: 'selection_and_pickers',
    description: 'Weighted BlockList editor, selectable BlockTable grid, and Simple/Probability PaletteItem tiles.',
    variants: ['BlockList (add/remove/clear/change rows)', 'BlockTable (grid/table of blocks with menu button)', 'PaletteItem: Simple vs Probability weighted'],
    states: ['default', 'hovered', 'focused', 'pressed'],
    render: (props) => (
      <EditorGalleryFrame themeScope={props?.themeScope}>
        <BlockListAndTableDemo />
      </EditorGalleryFrame>
    ),
  },
  {
    id: 'editor.progress_indicator',
    name: 'EditorProgressIndicator (editorUI:ProgressIndicator)',
    layer: 'editor',
    category: 'display_and_data',
    description: 'Indeterminate spinner and determinate progress bar inside bordered progress container.',
    variants: ['Spinner (indeterminate)', 'ProgressBar (determinate 0..1)'],
    states: ['loading', 'progress 0..100%'],
    render: (props) => (
      <EditorGalleryFrame themeScope={props?.themeScope}>
        <div style={{ display: 'flex', gap: '0.8rem' }}>
          <EditorProgressIndicator variant="Spinner" title="Exporting..." />
          <EditorProgressIndicator variant="ProgressBar" title="Generating Terrain" progressValue={0.72} />
        </div>
      </EditorGalleryFrame>
    ),
  },
  {
    id: 'editor.property_text_and_image',
    name: 'EditorPropertyText & PropertyImage (editorUI:Text / Image)',
    layer: 'editor',
    category: 'display_and_data',
    description: 'Read-only bordered/unbordered property text and static/clickable property thumbnails.',
    variants: ['bordered/unbordered read-only text with alignment', 'static/clickable PropertyImage (Default/Block/Icon/Structure)'],
    states: ['default', 'clickable'],
    render: (props) => (
      <EditorGalleryFrame themeScope={props?.themeScope}>
        <EditorPropertyText value="Selected Region: 32 × 16 × 32 (16,384 blocks)" border alignment="Center" />
        <EditorPropertyImage value="minecraft:diamond_block" imageType="Block" clickable />
      </EditorGalleryFrame>
    ),
  },
  {
    id: 'editor.data_table',
    name: 'EditorDataTable (editorUI:DataTable)',
    layer: 'editor',
    category: 'display_and_data',
    description: 'Bordered multi-column key-value and telemetry table.',
    variants: ['bordered key-value / multi-column table with header row'],
    states: ['default'],
    render: (props) => (
      <EditorGalleryFrame themeScope={props?.themeScope}>
        <EditorDataTable
          title="Selection Metrics"
          headers={['Metric', 'Value', 'Unit']}
          entries={[
            { id: 'r1', cells: ['Dimensions', '24 × 12 × 24', 'blocks'] },
            { id: 'r2', cells: ['Non-Air Count', '4,812', 'blocks'] },
            { id: 'r3', cells: ['Unique Palette', '11', 'types'] },
          ]}
        />
      </EditorGalleryFrame>
    ),
  },
  {
    id: 'editor.list_view_control',
    name: 'EditorListViewControl',
    layer: 'editor',
    category: 'display_and_data',
    description: 'Item counter header with 8-way sort dropdown, live name filter, tag filter, and show options.',
    variants: ['item count header + sort dropdown (8 sort orders) + name filter + tag filter + show options'],
    states: ['filterInactive', 'filterActive'],
    render: (props) => (
      <EditorGalleryFrame themeScope={props?.themeScope}>
        <ListViewControlDemo />
      </EditorGalleryFrame>
    ),
  },
  {
    id: 'editor.collection_tree',
    name: 'EditorCollectionTree (editorUI:CollectionTree)',
    layer: 'editor',
    category: 'display_and_data',
    description: 'Hierarchical collapsible folder tree with entry selection and HTML5 drag-and-drop relocation.',
    variants: ['hierarchical collapsible folder tree with entry rows, sorting, name filtering, header actions, drag-and-drop relocation'],
    states: ['collapsed', 'expanded', 'selected', 'dragging/drop-target'],
    render: (props) => (
      <EditorGalleryFrame themeScope={props?.themeScope}>
        <CollectionTreeDemo />
      </EditorGalleryFrame>
    ),
  },
  {
    id: 'editor.list_pane',
    name: 'EditorListPane & VirtualizedGrid (editorUI:ListPane)',
    layer: 'editor',
    category: 'display_and_data',
    description: 'Multi-column grouped grid supporting Button, Bool, Image, and Text slots with selection bar.',
    variants: ['slot variants: Button, Bool, Image, Text', 'layout sizing: Fixed, Fit, Expand', 'multi-column virtualized grid', 'collapsible group headers'],
    states: ['default', 'selected', 'hovered', 'clickable', 'group collapsed/expanded'],
    render: (props) => (
      <EditorGalleryFrame themeScope={props?.themeScope}>
        <ListPaneDemo />
      </EditorGalleryFrame>
    ),
  },
  {
    id: 'editor.graph',
    name: 'EditorGraph (SVG Linear / Bezier Curve Editor)',
    layer: 'editor',
    category: 'graphs_and_timelines',
    description: 'Interactive draggable SVG curve editor supporting Linear & Bezier modes and double-click node creation.',
    variants: ['2D curve graph', '1D timeline graph (isOneDimension)', 'Linear vs Bezier (Xz)', 'compactVerticalPadding', '10 popup anchor orientations (aG)'],
    states: ['default', 'keyboardFocus', 'navigationFocus', 'node dragging', 'edit popup active', 'readOnly'],
    render: (props) => (
      <EditorGalleryFrame themeScope={props?.themeScope}>
        <GraphDemo />
      </EditorGalleryFrame>
    ),
  },
  {
    id: 'editor.timelines',
    name: 'EditorColorTimeline, NumberTimeline & Vector3Timeline',
    layer: 'editor',
    category: 'graphs_and_timelines',
    description: 'Color gradient stop timeline, 2D scalar curve timeline, and 3-channel X/Y/Z Vector3 timeline.',
    variants: ['ColorTimeline (gradient backdrop + RGBA swatches)', 'NumberTimeline (2D curve + grid step/slice)', 'Vector3Timeline (3-channel X/Y/Z timeline)'],
    states: ['editable', 'isReadOnlyGraph', 'disableAddRemoveNodes'],
    render: (props) => (
      <EditorGalleryFrame themeScope={props?.themeScope}>
        <TimelinesDemo />
      </EditorGalleryFrame>
    ),
  },
  {
    id: 'editor.timeline_player',
    name: 'EditorTimelinePlayer & DurationHandle (editorUI:TimelinePlayer)',
    layer: 'editor',
    category: 'graphs_and_timelines',
    description: 'Multi-track keyframe timeline player with transport bar, ruler scrubbing, and draggable duration handle.',
    variants: ['multi-track keyframe timeline player with time ruler (P$/x$), playhead, group selector, redistribute button, draggable duration handle (w$)'],
    states: ['Stopped', 'Playing', 'dragging playhead/duration/keyframe', 'keyframe selected', 'disabled'],
    render: (props) => (
      <EditorGalleryFrame themeScope={props?.themeScope}>
        <TimelinePlayerDemo />
      </EditorGalleryFrame>
    ),
  },
  {
    id: 'editor.minimap',
    name: 'EditorMinimap (editorUI:Minimap)',
    layer: 'editor',
    category: 'graphs_and_timelines',
    description: 'Live minimap viewport with FollowPlayer/FreeCenter toggle, player heading arrow, and clickable markers.',
    variants: ['FollowPlayer vs FreeCenter tracking', 'rotatable player arrow', 'clickable markers: Multiplayer, Location, Custom'],
    states: ['default', 'marker hovered/clicked', 'disabled (opacity: 0.4)'],
    render: (props) => (
      <EditorGalleryFrame themeScope={props?.themeScope}>
        <MinimapDemo />
      </EditorGalleryFrame>
    ),
  },
  {
    id: 'editor.menu_bar',
    name: 'EditorMenuBar',
    layer: 'editor',
    category: 'layout_and_chrome',
    description: 'Horizontal top application menu bar with cascading dropdowns and dynamic overflow menu.',
    variants: ["horizontal top application menu bar with dynamic overflow menu ('...')"],
    states: ['closed', 'menu open', 'item hovered/focused'],
    render: (props) => (
      <EditorGalleryFrame themeScope={props?.themeScope}>
        <EditorMenuBar
          maxVisibleMenus={4}
          menus={[
            {
              id: 'file',
              label: 'File',
              items: [
                { id: 'save', label: 'Save Project', shortcut: 'Ctrl+S' },
                { id: 'export', label: 'Export World...', shortcut: 'Ctrl+E' },
                { id: 'div1', divider: true },
                { id: 'exit', label: 'Exit Editor' },
              ],
            },
            {
              id: 'edit',
              label: 'Edit',
              items: [
                { id: 'undo', label: 'Undo', shortcut: 'Ctrl+Z' },
                { id: 'redo', label: 'Redo', shortcut: 'Ctrl+Y' },
              ],
            },
            {
              id: 'view',
              label: 'View',
              items: [
                { id: 'grid', label: 'Chunk Borders', checked: true },
                { id: 'minimap', label: 'Minimap', checked: false },
              ],
            },
            {
              id: 'tools',
              label: 'Tools',
              items: [{ id: 'brush', label: 'Brush Paint', shortcut: 'B' }],
            },
            {
              id: 'help',
              label: 'Help',
              items: [{ id: 'docs', label: 'Documentation' }],
            },
          ]}
        />
      </EditorGalleryFrame>
    ),
  },
  {
    id: 'editor.menu_and_menu_item',
    name: 'EditorMenu & MenuItem (editorUI:Menu)',
    layer: 'editor',
    category: 'layout_and_chrome',
    description: 'Recursive cascading context menu with checkmarks, shortcut hints, dividers, and submenus.',
    variants: ['recursive cascading dropdown/context menu', 'submenu arrows', 'checkmark toggle items', 'keyboard shortcut labels', 'dividers'],
    states: ['default', 'hovered', 'focused', 'submenu open', 'checked', 'disabled'],
    render: (props) => (
      <EditorGalleryFrame themeScope={props?.themeScope}>
        <div style={{ display: 'inline-block' }}>
          <EditorMenu
            items={[
              { id: 'copy', label: 'Copy Selection', shortcut: 'Ctrl+C' },
              { id: 'paste', label: 'Paste Preview', shortcut: 'Ctrl+V', checked: true },
              { id: 'div', divider: true },
              {
                id: 'transform',
                label: 'Transform',
                subItems: [
                  { id: 'rot90', label: 'Rotate 90° CW', shortcut: 'R' },
                  { id: 'flipX', label: 'Mirror X' },
                ],
              },
              { id: 'locked', label: 'Disabled Action', disabled: true },
            ]}
          />
        </div>
      </EditorGalleryFrame>
    ),
  },
  {
    id: 'editor.action_bar_and_tray',
    name: 'EditorActionBar, ActionTray, ActionItem & ActionItemSelector',
    layer: 'editor',
    category: 'layout_and_chrome',
    description: 'Customizable left & right action trays with badges, submenu carets, and slot selector popover.',
    variants: ['customizable left & right action trays (maxTrayItemCount=10)', 'ActionItem with optional submenu chevron & notification badge', 'ActionItemSelector popover for customizing tray slots'],
    states: ['default', 'selected', 'hovered', 'focused', 'disabled', 'hasBadge', 'menu open'],
    render: (props) => (
      <EditorGalleryFrame themeScope={props?.themeScope}>
        <ActionBarDemo />
      </EditorGalleryFrame>
    ),
  },
  {
    id: 'editor.tool_rail',
    name: 'EditorToolRail',
    layer: 'editor',
    category: 'layout_and_chrome',
    description: '4.8rem vertical left modal tool rail with active highlight and hover-expand callback.',
    variants: ['vertical left modal tool rail (Selection, BrushPaint, PastePreview, extensions)', 'tool hover expands ToolDrawer'],
    states: ['default', 'selected tool', 'hovered', 'focused'],
    render: (props) => (
      <EditorGalleryFrame themeScope={props?.themeScope}>
        <ToolRailDemo />
      </EditorGalleryFrame>
    ),
  },
  {
    id: 'editor.status_bar',
    name: 'EditorStatusBar & StatusBarItem',
    layer: 'editor',
    category: 'layout_and_chrome',
    description: 'Bottom workspace status bar with Left and Right aligned icon + markup items.',
    variants: ['Left & Right aligned bottom status bar regions', 'icon + EditorTextMarkup + TopStart tooltip'],
    states: ['visible', 'hidden'],
    render: (props) => (
      <EditorGalleryFrame themeScope={props?.themeScope}>
        <EditorStatusBar
          items={[
            { id: 'pos', barAlignment: 'Left', icon: 'worldIcon', text: 'Pos: [Info:PlayerPos]', tooltip: 'Player coordinates' },
            { id: 'block', barAlignment: 'Left', icon: 'blocksIcon', text: '[Info:Block]', tooltip: 'Target block' },
            { id: 'fps', barAlignment: 'Right', icon: 'debugIcon', text: '[Info:FPS] • [Info:Memory]', tooltip: 'Performance' },
          ]}
        />
      </EditorGalleryFrame>
    ),
  },
  {
    id: 'editor.hotbar',
    name: 'EditorHotbar, HotbarSlot & HotbarPanel',
    layer: 'editor',
    category: 'layout_and_chrome',
    description: '9-slot floating bottom hotbar with Simple & Probability previews and --hotbarOutline highlight.',
    variants: ['9-slot floating bottom hotbar with Simple & Probability block previews', 'active hotbar outline (--hotbarOutline)', 'hotbar switcher & palette management panel'],
    states: ['default', 'selected slot', 'hovered', 'disabled'],
    render: (props) => (
      <EditorGalleryFrame themeScope={props?.themeScope}>
        <HotbarDemo />
      </EditorGalleryFrame>
    ),
  },
  {
    id: 'editor.drawer_and_split_layout',
    name: 'EditorDrawer, SplitLayout (gO.*) & DockStorage',
    layer: 'editor',
    category: 'layout_and_chrome',
    description: 'Collapsible, lockable, drag-resizable split-layout drawers surrounding the static viewport.',
    variants: ['ToolDrawer (leading 25.6rem)', 'RightDrawer (trailing)', 'BottomDrawer (trailing 19.2rem)', 'Viewport (static)', 'horizontal/vertical/reverse split containers', 'drag-to-resize handle'],
    states: ['expanded', 'collapsed', 'locked/unlocked', 'hover-to-expand', 'dragging resize', 'hidden'],
    render: (props) => (
      <EditorGalleryFrame themeScope={props?.themeScope}>
        <DrawerSplitDemo />
      </EditorGalleryFrame>
    ),
  },
  {
    id: 'editor.panel_content_header',
    name: 'EditorPanelContentHeader',
    layer: 'editor',
    category: 'layout_and_chrome',
    description: 'Dockable/collapsible panel title bar with icon, info tooltip, badge, dock/expand/close controls.',
    variants: ['dockable/collapsible panel title bar with icon, title, infoTooltip, badge, dock/undock, expand/collapse, close buttons'],
    states: ['expanded', 'collapsed', 'draggable', 'noBorders'],
    render: (props) => (
      <EditorGalleryFrame themeScope={props?.themeScope}>
        <EditorPanelContentHeader
          title="Brush Settings"
          icon="brushIcon"
          infoTooltip="Configure brush volume, mask, and elevation"
          badgeText="NEW"
          draggable
        />
      </EditorGalleryFrame>
    ),
  },
  {
    id: 'editor.window_panel',
    name: 'EditorWindowPanel (Floating Resizable Window)',
    layer: 'editor',
    category: 'layout_and_chrome',
    description: 'Floating draggable & resizable window panel with collapse-to-titlebar toggle.',
    variants: ['floating draggable window with 8-way edge/corner drag resize (Horizontal/Vertical/Both)', 'active window z-index management', 'collapse-to-titlebar'],
    states: ['expanded', 'collapsed', 'active/focused', 'dragging', 'resizing'],
    render: (props) => (
      <EditorGalleryFrame themeScope={props?.themeScope}>
        <div style={{ position: 'relative', height: '20rem', width: '100%', backgroundColor: 'var(--primaryBackground4)', overflow: 'hidden' }}>
          <EditorWindowPanel title="Floating Inspector" defaultWidth={280} defaultHeight={150}>
            <EditorText variant="primaryDefault">Drag title bar to move or bottom-right corner to resize.</EditorText>
          </EditorWindowPanel>
        </div>
      </EditorGalleryFrame>
    ),
  },
  {
    id: 'editor.tab_container',
    name: 'EditorTabContainer & EditorTab',
    layer: 'editor',
    category: 'layout_and_chrome',
    description: 'Horizontal tab strip with icon+label tabs, wheel switching, disabled tabs, and overflow menu.',
    variants: ['horizontal tab bar with icon+label tabs, shrinkable tabs, pagination / scroll-to-change-pages, overflow menu'],
    states: ['unselected', 'selected', 'hovered', 'focused', 'disabled'],
    render: (props) => (
      <EditorGalleryFrame themeScope={props?.themeScope}>
        <TabContainerDemo />
      </EditorGalleryFrame>
    ),
  },
  {
    id: 'editor.expander',
    name: 'EditorExpander (Collapsible SubPane Section)',
    layer: 'editor',
    category: 'layout_and_chrome',
    description: 'Primary & secondary collapsible sections with optional header checkbox, icon, and tooltip.',
    variants: ['primary / secondary', 'optional header checkbox (hasCheckbox)', 'custom headerContent', 'icon & infoTooltip', 'left/right chevron alignment'],
    states: ['expanded', 'collapsed', 'disabled', 'noAnimation'],
    render: (props) => (
      <EditorGalleryFrame themeScope={props?.themeScope}>
        <EditorExpander title="Primary Section" icon="settingsIcon" hasCheckbox infoTooltip="Enable filter" defaultExpanded>
          <EditorText variant="primaryDefault">Expanded primary subpane properties.</EditorText>
        </EditorExpander>
        <EditorExpander title="Secondary Section" variant="secondary" chevronAlignment="left" defaultExpanded={false}>
          <EditorText variant="primaryDefault">Secondary expander body.</EditorText>
        </EditorExpander>
      </EditorGalleryFrame>
    ),
  },
  {
    id: 'editor.remote_pane',
    name: 'EditorRemotePane (SubPane / SubPaneHeader / ProxyPane Host)',
    layer: 'editor',
    category: 'layout_and_chrome',
    description: 'Declarative remote pane host dispatching all 30+ editorUI:* property item types.',
    variants: ['Root, Sub, SubPaneHeader, ProxyPane, ModalOverlay, ModalControl, ModalDialog, List, CollectionTreeFolder, ListViewControl, Introduction, TimelinePlayer'],
    states: ['visible', 'collapsed', 'loading'],
    render: (props) => (
      <EditorGalleryFrame themeScope={props?.themeScope}>
        <EditorRemotePane
          data={{
            id: 'demo-brush-pane',
            title: 'Brush Paint',
            variant: 'Root',
            icon: 'brushIcon',
            items: [
              { id: 'p1', type: 'editorUI:Number', title: 'Brush Size', props: { value: 12 } },
              { id: 'p2', type: 'editorUI:Boolean', title: 'Hollow Mode', props: { variant: 'ToggleSwitch', value: false } },
              { id: 'p3', type: 'editorUI:Vector3', title: 'Offset' },
              { id: 'p4', type: 'editorUI:Divider' },
              { id: 'p5', type: 'editorUI:ButtonPane' },
            ],
          }}
        />
      </EditorGalleryFrame>
    ),
  },
  {
    id: 'editor.modal',
    name: 'EditorModal, ErrorModal & ConflictMessagesPopup',
    layer: 'editor',
    category: 'overlays_and_modals',
    description: 'Default & overlay modals with viewport cutout border, ErrorModal, and ConflictMessagesPopup.',
    variants: ['default modal', 'overlay modal with optional viewport rect cutout', 'ErrorModal', 'ConflictMessagesPopup', 'UpdateInfoModal'],
    states: ['open', 'closed', 'Escape-to-close'],
    render: (props) => (
      <EditorGalleryFrame themeScope={props?.themeScope}>
        <div style={{ display: 'flex', flexDirection: 'column', gap: '0.8rem' }}>
          <EditorModal
            title="Export Project Settings"
            maxWidth={36}
            footer={
              <>
                <EditorButton variant="secondary" height={3}>Cancel</EditorButton>
                <EditorButton variant="confirmation" height={3}>Export</EditorButton>
              </>
            }
          >
            <EditorText variant="primaryDefault">Package world and behavior packs into .mcworld archive.</EditorText>
          </EditorModal>
          <EditorErrorModal message="Chunk (-4, 12) is currently locked by another edit task." />
          <EditorConflictMessagesPopup conflicts={['Ctrl+Z is bound to both Undo and Brush Reset.']} />
        </div>
      </EditorGalleryFrame>
    ),
  },
  {
    id: 'editor.tooltip',
    name: 'EditorTooltip (12-Direction Anchored Tooltip)',
    layer: 'editor',
    category: 'overlays_and_modals',
    description: 'Rich anchored tooltip supporting all 12 directional placements (Top/Right/Bottom/Left × Start/Center/End).',
    variants: ['12 directional placements (ZC)', 'interactive vs pointer-events:none', 'rich content + title/description/image'],
    states: ['hidden', 'visible (z-index: 1000)'],
    render: (props) => (
      <EditorGalleryFrame themeScope={props?.themeScope}>
        <TooltipDemo />
      </EditorGalleryFrame>
    ),
  },
  {
    id: 'editor.toast',
    name: 'EditorToast (Notification Banner)',
    layer: 'editor',
    category: 'overlays_and_modals',
    description: 'Severity-coded notification toast (Info/Warning/Error/Debug) with deduplicated repeat count badge.',
    variants: ['Info', 'Warning', 'Error', 'Debug', "deduplicated repeat badge '(N)'", 'message + subMessage'],
    states: ['hidden', 'entering/visible', 'exiting'],
    render: (props) => (
      <EditorGalleryFrame themeScope={props?.themeScope}>
        <div style={{ display: 'flex', flexDirection: 'column', gap: '0.6rem' }}>
          <EditorToast toastNotification={{ logLevel: 'Info', message: 'Selection copied to clipboard', subMessage: '4,096 blocks stored' }} />
          <EditorToast toastNotification={{ logLevel: 'Warning', count: 3, message: 'Large fill operation queued' }} />
          <EditorToast toastNotification={{ logLevel: 'Error', message: 'Failed to save structure file' }} />
          <EditorToast toastNotification={{ logLevel: 'Debug', message: 'Theme variables synced (52 tokens)' }} />
        </div>
      </EditorGalleryFrame>
    ),
  },
  {
    id: 'editor.tutorial_overlay',
    name: 'EditorTutorialOverlay',
    layer: 'editor',
    category: 'overlays_and_modals',
    description: 'Dimmed viewport spotlight cutout (--viewportOutline) paired with guided step instructions.',
    variants: ['dimmed viewport spotlight with tutorial step instructions and action buttons'],
    states: ['active', 'inactive'],
    render: (props) => (
      <EditorGalleryFrame themeScope={props?.themeScope}>
        <EditorTutorialOverlay
          data={{
            stepIndex: 1,
            totalSteps: 4,
            title: 'Using the Brush Tool',
            body: 'Select [Icon:brushIcon] or press [Input:B] to paint terrain with your active hotbar palette.',
            primaryButtonLabel: 'Next Step',
            secondaryButtonLabel: 'Skip',
          }}
        />
      </EditorGalleryFrame>
    ),
  },
  {
    id: 'editor.crosshair_and_marquee',
    name: 'EditorCrosshairMode Banner & EraseSelectionMarquee',
    layer: 'editor',
    category: 'overlays_and_modals',
    description: 'Floating Crosshair Mode HUD pill banner and interactive 2D crimson drag-box EraseSelectionMarquee.',
    variants: ['Crosshair mode HUD pill banner', '2D drag-box EraseSelectionMarquee overlay'],
    states: ['visible', 'hidden'],
    render: (props) => (
      <EditorGalleryFrame themeScope={props?.themeScope}>
        <div style={{ display: 'flex', flexDirection: 'column', gap: '0.8rem', alignItems: 'center' }}>
          <EditorCrosshairModeBanner />
          <EditorEraseSelectionMarquee />
        </div>
      </EditorGalleryFrame>
    ),
  },
  {
    id: 'editor.log_and_structure_panels',
    name: 'EditorLogPanel & EditorStructurePanel',
    layer: 'editor',
    category: 'built_in_panels',
    description: 'Built-in severity-filterable LogPanel and Grid/List StructurePanel with Small/Medium/Large cards.',
    variants: ['LogPanel (severity filters Info/Warning/Error/Debug, autoScroll, copy)', 'StructurePanel (GridView/ListView, Small/Medium/Large cards, Import/Export/Tag/Delete)'],
    states: ['default', 'selected', 'readOnly', 'filtering'],
    render: (props) => (
      <EditorGalleryFrame themeScope={props?.themeScope}>
        <div style={{ display: 'flex', flexDirection: 'column', gap: '0.8rem' }}>
          <EditorLogPanel />
          <EditorStructurePanel />
        </div>
      </EditorGalleryFrame>
    ),
  },
];
