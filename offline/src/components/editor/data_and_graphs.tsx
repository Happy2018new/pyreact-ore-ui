import React, { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import { resolveOreUrl } from '../../core/assets';
import {
  EditorCheckbox,
  EditorColorPicker,
  EditorDropdown,
  EditorNumberInput,
  EditorTagContainer,
  EditorTextField,
  rgbaToCssString,
  type EditorRgbaColor,
} from './inputs';
import {
  EditorButton,
  EditorDataImage,
  EditorFlexBox,
  EditorIcon,
  EditorIconButton,
  EditorText,
  type EditorDataImageType,
  type EditorFlexAlignment,
  type EditorIconIdentifier,
  type EditorMarginFlags,
} from './primitives';

/* ============================================================================
 * 27. editor.progress_indicator — EditorProgressIndicator
 * ========================================================================== */

export interface EditorProgressIndicatorProps {
  readonly variant?: 'Spinner' | 'ProgressBar';
  readonly title?: string;
  readonly progressValue?: number;
  readonly hiddenLabel?: boolean;
  readonly tooltip?: string;
  readonly margins?: EditorMarginFlags;
}

export function EditorProgressIndicator({
  variant = 'ProgressBar',
  title,
  progressValue = 0.5,
  hiddenLabel = false,
  tooltip,
  margins = 'None',
}: EditorProgressIndicatorProps): React.ReactElement {
  const clamped = Math.max(0, Math.min(1, progressValue));
  const pct = Math.round(clamped * 100);

  return (
    <EditorFlexBox margins={margins} style={{ width: '100%' }}>
      <div className="ed-progress-box" title={tooltip}>
        {variant === 'Spinner' ? (
          <div className="ed-spinner-ring" role="progressbar" aria-label={title || 'Loading'} />
        ) : (
          <div
            className="ed-progress-track"
            role="progressbar"
            aria-valuenow={pct}
            aria-valuemin={0}
            aria-valuemax={100}
          >
            <div className="ed-progress-fill" style={{ width: `${pct}%` }} />
          </div>
        )}
        {!hiddenLabel && (
          <EditorText variant="primaryDefault">
            {title ? `${title}${variant === 'ProgressBar' ? ` (${pct}%)` : ''}` : `${pct}%`}
          </EditorText>
        )}
      </div>
    </EditorFlexBox>
  );
}

/* ============================================================================
 * 28. editor.property_text_and_image — EditorPropertyText & PropertyImage
 * ========================================================================== */

export interface EditorPropertyTextProps {
  readonly value: string;
  readonly border?: boolean;
  readonly alignment?: EditorFlexAlignment;
}

export function EditorPropertyText({
  value,
  border = false,
  alignment = 'Start',
}: EditorPropertyTextProps): React.ReactElement {
  const textAlign =
    alignment === 'Center' ? 'center' : alignment === 'End' ? 'right' : 'left';
  return (
    <div
      style={{
        width: '100%',
        padding: '0.8rem',
        backgroundColor: border ? 'var(--primaryBackground1)' : 'transparent',
        border: border ? '0.2rem solid var(--panelBorder)' : 'none',
        textAlign,
      }}
    >
      <EditorText variant="primaryActive" align={textAlign} breakWord>
        {value}
      </EditorText>
    </div>
  );
}

export interface EditorPropertyImageProps {
  readonly value: string;
  readonly imageType?: EditorDataImageType;
  readonly imageWidth?: number;
  readonly imageHeight?: number;
  readonly clickable?: boolean;
  readonly border?: boolean;
  readonly alignment?: EditorFlexAlignment;
  readonly onClick?: () => void;
}

export function EditorPropertyImage({
  value,
  imageType = 'Block',
  imageWidth = 6.4,
  imageHeight = 6.4,
  clickable = false,
  border = true,
  alignment = 'Center',
  onClick,
}: EditorPropertyImageProps): React.ReactElement {
  const justifyContent =
    alignment === 'Start' ? 'flex-start' : alignment === 'End' ? 'flex-end' : 'center';

  const imgEl = (
    <EditorDataImage
      value={value}
      type={imageType}
      size={{ width: imageWidth, height: imageHeight }}
      hasBorder={border}
    />
  );

  return (
    <div style={{ display: 'flex', justifyContent, width: '100%', padding: '0.4rem' }}>
      {clickable ? (
        <button
          type="button"
          onClick={onClick}
          style={{
            background: 'transparent',
            border: 'none',
            padding: 0,
            cursor: 'pointer',
          }}
        >
          {imgEl}
        </button>
      ) : (
        imgEl
      )}
    </div>
  );
}

/* ============================================================================
 * 29. editor.data_table — EditorDataTable (editorUI:DataTable)
 * ========================================================================== */

export interface EditorDataTableEntry {
  readonly id: string;
  readonly cells: readonly (string | React.ReactNode)[];
}

export interface EditorDataTableProps {
  readonly title?: string;
  readonly headers?: readonly string[];
  readonly entries: readonly EditorDataTableEntry[];
  readonly maxHeight?: number;
}

export function EditorDataTable({
  title,
  headers,
  entries,
  maxHeight,
}: EditorDataTableProps): React.ReactElement {
  return (
    <div className="ed-prop-row">
      {title && (
        <EditorText bold variant="primaryActive">
          {title}
        </EditorText>
      )}
      <div
        style={{
          width: '100%',
          maxHeight: maxHeight ? `${maxHeight}rem` : undefined,
          overflowY: maxHeight ? 'auto' : undefined,
        }}
      >
        <table className="ed-datatable">
          {headers && headers.length > 0 && (
            <thead>
              <tr>
                {headers.map((h, i) => (
                  <th key={i}>{h}</th>
                ))}
              </tr>
            </thead>
          )}
          <tbody>
            {entries.map((row) => (
              <tr key={row.id}>
                {row.cells.map((cell, ci) => (
                  <td key={ci}>{cell}</td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}

/* ============================================================================
 * 30. editor.list_view_control — EditorListViewControl
 * ========================================================================== */

export type EditorListSortOption =
  | 'Default'
  | 'NameAsc'
  | 'NameDesc'
  | 'DateNewest'
  | 'DateOldest'
  | 'SizeAsc'
  | 'SizeDesc'
  | 'Custom';

export const EDITOR_LIST_SORT_OPTIONS: readonly {
  readonly value: EditorListSortOption;
  readonly label: string;
}[] = [
  { value: 'Default', label: 'Default' },
  { value: 'NameAsc', label: 'Name (A → Z)' },
  { value: 'NameDesc', label: 'Name (Z → A)' },
  { value: 'DateNewest', label: 'Newest First' },
  { value: 'DateOldest', label: 'Oldest First' },
  { value: 'SizeAsc', label: 'Size (Ascending)' },
  { value: 'SizeDesc', label: 'Size (Descending)' },
  { value: 'Custom', label: 'Custom Order' },
];

export interface EditorListViewControlProps {
  readonly dataCount: number;
  readonly selectedSortOption: EditorListSortOption;
  readonly onSortChange?: (opt: EditorListSortOption) => void;
  readonly nameFilter: string;
  readonly onNameFilterChange?: (v: string) => void;
  readonly tagFilter?: readonly string[];
  readonly tagPool?: readonly string[];
  readonly onTagFilterChange?: (tags: readonly string[]) => void;
  readonly showOptions?: readonly { readonly id: string; readonly label: string; readonly checked: boolean }[];
  readonly onShowOptionToggle?: (id: string) => void;
  readonly filterActive?: boolean;
}

export function EditorListViewControl({
  dataCount,
  selectedSortOption,
  onSortChange,
  nameFilter,
  onNameFilterChange,
  tagFilter = [],
  tagPool = [],
  onTagFilterChange,
  showOptions = [],
  onShowOptionToggle,
  filterActive,
}: EditorListViewControlProps): React.ReactElement {
  const [filtersExpanded, setFiltersExpanded] = useState(false);
  const isFilterActive =
    filterActive ?? (nameFilter.trim().length > 0 || tagFilter.length > 0);

  return (
    <div
      className={[
        'ed-listview-ctrl',
        isFilterActive ? 'ed-listview-ctrl--active' : undefined,
      ]
        .filter(Boolean)
        .join(' ')}
    >
      <div style={{ display: 'flex', alignItems: 'center', gap: '0.6rem', flexWrap: 'wrap' }}>
        <EditorText bold variant="primaryActive" style={{ flex: 1, minWidth: '8rem' }}>
          {dataCount} {dataCount === 1 ? 'Item' : 'Items'}
        </EditorText>
        <div style={{ width: '16rem' }}>
          <EditorDropdown
            options={EDITOR_LIST_SORT_OPTIONS}
            value={selectedSortOption}
            onChange={onSortChange}
          />
        </div>
        <EditorIconButton
          icon={isFilterActive ? 'filterFillIcon' : 'filterIcon'}
          variant={isFilterActive ? 'secondary' : 'primary'}
          title="Toggle filters"
          onClick={() => setFiltersExpanded((v) => !v)}
        />
      </div>

      <EditorTextField
        value={nameFilter}
        placeholder="Filter by name..."
        hasClearButton
        onChange={onNameFilterChange}
      />

      {filtersExpanded && (
        <div style={{ display: 'flex', flexDirection: 'column', gap: '0.6rem', paddingTop: '0.4rem' }}>
          {tagPool.length > 0 && (
            <EditorTagContainer
              title="Tag Filter"
              tags={tagFilter}
              tagsPool={tagPool}
              canAddNewTag={false}
              onTagAdded={(t) => onTagFilterChange?.([...tagFilter, t])}
              onTagRemoved={(t) => onTagFilterChange?.(tagFilter.filter((x) => x !== t))}
            />
          )}
          {showOptions.length > 0 && (
            <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.8rem' }}>
              {showOptions.map((opt) => (
                <EditorCheckbox
                  key={opt.id}
                  title={opt.label}
                  value={opt.checked}
                  size={2.4}
                  onChange={() => onShowOptionToggle?.(opt.id)}
                />
              ))}
            </div>
          )}
        </div>
      )}
    </div>
  );
}

/* ============================================================================
 * 31. editor.collection_tree — EditorCollectionTree (editorUI:CollectionTree)
 * ========================================================================== */

export interface EditorTreeEntry {
  readonly id: string;
  readonly label: string;
  readonly icon?: EditorIconIdentifier;
  readonly visible?: boolean;
}

export interface EditorTreeFolder {
  readonly id: string;
  readonly label: string;
  readonly entries: readonly EditorTreeEntry[];
  readonly subFolders?: readonly EditorTreeFolder[];
}

export interface EditorCollectionTreeProps {
  readonly folders: readonly EditorTreeFolder[];
  readonly sortType?: 'Default' | 'AtoZ' | 'ZtoA' | 'Custom';
  readonly nameFilter?: string;
  readonly selectedEntryId?: string;
  readonly canDragDropEntries?: boolean;
  readonly onSelectEntry?: (entryId: string) => void;
  readonly onMoveEntry?: (entryId: string, targetFolderId: string) => void;
}

export function EditorCollectionTree({
  folders,
  sortType = 'Default',
  nameFilter = '',
  selectedEntryId,
  canDragDropEntries = true,
  onSelectEntry,
  onMoveEntry,
}: EditorCollectionTreeProps): React.ReactElement {
  const [collapsed, setCollapsed] = useState<Readonly<Record<string, boolean>>>({});
  const [dragEntryId, setDragEntryId] = useState<string | null>(null);
  const [dropFolderId, setDropFolderId] = useState<string | null>(null);

  const filterLower = nameFilter.trim().toLowerCase();

  const sortEntries = (entries: readonly EditorTreeEntry[]): readonly EditorTreeEntry[] => {
    const filtered = filterLower
      ? entries.filter((e) => e.label.toLowerCase().includes(filterLower))
      : entries;
    if (sortType === 'AtoZ') {
      return [...filtered].sort((a, b) => a.label.localeCompare(b.label));
    }
    if (sortType === 'ZtoA') {
      return [...filtered].sort((a, b) => b.label.localeCompare(a.label));
    }
    return filtered;
  };

  const renderFolder = (folder: EditorTreeFolder, depth: number): React.ReactElement => {
    const isCollapsed = !!collapsed[folder.id];
    const entries = sortEntries(folder.entries);

    return (
      <div key={folder.id} className="ed-tree-folder">
        <div
          className={[
            'ed-tree-row',
            dropFolderId === folder.id ? 'ed-tree-row--drop-target' : undefined,
          ]
            .filter(Boolean)
            .join(' ')}
          style={{ paddingLeft: `${depth * 1.4 + 0.6}rem` }}
          onClick={() =>
            setCollapsed((prev) => ({ ...prev, [folder.id]: !prev[folder.id] }))
          }
          onDragOver={(e) => {
            if (!canDragDropEntries || !dragEntryId) return;
            e.preventDefault();
            setDropFolderId(folder.id);
          }}
          onDragLeave={() => setDropFolderId(null)}
          onDrop={(e) => {
            e.preventDefault();
            if (dragEntryId) onMoveEntry?.(dragEntryId, folder.id);
            setDragEntryId(null);
            setDropFolderId(null);
          }}
        >
          <EditorIcon
            icon={isCollapsed ? 'chevronRightIconMedium' : 'chevronDownIconMedium'}
            iconSize="Medium"
            imageState="active"
          />
          <EditorIcon
            icon={isCollapsed ? 'folderClosedIcon' : 'folderOpenIcon'}
            sizeOverride={1.8}
            imageState="active"
          />
          <EditorText bold variant="primaryActive" style={{ flex: 1 }}>
            {folder.label}
          </EditorText>
          <EditorText
            variant="primaryMute"
            style={{ fontSize: 'calc(var(--editorFontSize) * 0.8)' }}
          >
            ({entries.length})
          </EditorText>
        </div>

        {!isCollapsed && (
          <>
            {folder.subFolders?.map((sf) => renderFolder(sf, depth + 1))}
            {entries.map((entry) => (
              <div
                key={entry.id}
                draggable={canDragDropEntries}
                onDragStart={() => setDragEntryId(entry.id)}
                onDragEnd={() => {
                  setDragEntryId(null);
                  setDropFolderId(null);
                }}
                onClick={() => onSelectEntry?.(entry.id)}
                className={[
                  'ed-tree-row',
                  selectedEntryId === entry.id ? 'ed-tree-row--selected' : undefined,
                ]
                  .filter(Boolean)
                  .join(' ')}
                style={{ paddingLeft: `${(depth + 1) * 1.4 + 1.2}rem` }}
              >
                {canDragDropEntries && (
                  <EditorIcon icon="dragAndDropIconMedium" iconSize="Medium" imageState="mute" />
                )}
                <EditorIcon
                  icon={entry.icon ?? 'documentIcon'}
                  sizeOverride={1.6}
                  imageState={selectedEntryId === entry.id ? 'active' : 'default'}
                />
                <EditorText variant="primaryDefault" style={{ flex: 1 }}>
                  {entry.label}
                </EditorText>
              </div>
            ))}
          </>
        )}
      </div>
    );
  };

  return (
    <div
      style={{
        display: 'flex',
        flexDirection: 'column',
        backgroundColor: 'var(--primaryBackground3)',
        border: '0.2rem solid var(--panelBorder)',
        width: '100%',
      }}
    >
      {folders.map((f) => renderFolder(f, 0))}
    </div>
  );
}

/* ============================================================================
 * 32. editor.list_pane — EditorListPane & VirtualizedGrid (editorUI:ListPane)
 * ========================================================================== */

export type EditorListPaneSlotVariant = 'Button' | 'Bool' | 'Image' | 'Text';

export interface EditorListPaneSlotItem {
  readonly id: string;
  readonly group?: string;
  readonly label: string;
  readonly subLabel?: string;
  readonly variant: EditorListPaneSlotVariant;
  readonly checked?: boolean;
  readonly image?: string;
  readonly imageType?: EditorDataImageType;
  readonly icon?: EditorIconIdentifier;
}

export interface EditorListPaneProps {
  readonly items: readonly EditorListPaneSlotItem[];
  readonly columnCount?: number;
  readonly layoutSizing?: 'Fixed' | 'Fit' | 'Expand';
  readonly slotHeight?: number;
  readonly hasSlotOutline?: boolean;
  readonly isClickableSlot?: boolean;
  readonly selectedId?: string;
  readonly onSlotClick?: (item: EditorListPaneSlotItem) => void;
  readonly onBoolToggle?: (id: string, next: boolean) => void;
}

export function EditorListPane({
  items,
  columnCount = 2,
  layoutSizing = 'Expand',
  slotHeight = 4.4,
  hasSlotOutline = true,
  isClickableSlot = true,
  selectedId,
  onSlotClick,
  onBoolToggle,
}: EditorListPaneProps): React.ReactElement {
  const [collapsedGroups, setCollapsedGroups] = useState<Readonly<Record<string, boolean>>>({});

  const grouped = useMemo(() => {
    const map = new Map<string, EditorListPaneSlotItem[]>();
    for (const item of items) {
      const g = item.group ?? '';
      const arr = map.get(g) ?? [];
      arr.push(item);
      map.set(g, arr);
    }
    return [...map.entries()];
  }, [items]);

  const gridTemplateColumns =
    layoutSizing === 'Fixed'
      ? `repeat(${columnCount}, 14rem)`
      : layoutSizing === 'Fit'
        ? `repeat(${columnCount}, auto)`
        : `repeat(${columnCount}, minmax(0, 1fr))`;

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '0.6rem', width: '100%' }}>
      {grouped.map(([groupName, groupItems]) => {
        const isCollapsed = groupName ? !!collapsedGroups[groupName] : false;
        return (
          <div key={groupName || '__root'} style={{ display: 'flex', flexDirection: 'column', gap: '0.4rem' }}>
            {groupName && (
              <button
                type="button"
                className="ed-toggle-header"
                onClick={() =>
                  setCollapsedGroups((prev) => ({ ...prev, [groupName]: !prev[groupName] }))
                }
              >
                <EditorText bold variant="primaryActive">
                  {groupName} ({groupItems.length})
                </EditorText>
                <EditorIcon
                  icon={isCollapsed ? 'chevronRightIconMedium' : 'chevronDownIconMedium'}
                  iconSize="Medium"
                  imageState="active"
                />
              </button>
            )}
            {!isCollapsed && (
              <div style={{ display: 'grid', gridTemplateColumns, gap: '0.4rem' }}>
                {groupItems.map((item) => {
                  const isSelected = item.id === selectedId;
                  return (
                    <div
                      key={item.id}
                      onClick={() => isClickableSlot && onSlotClick?.(item)}
                      className={[
                        'ed-listpane-slot',
                        isClickableSlot ? 'ed-listpane-slot--clickable' : undefined,
                        isSelected ? 'ed-listpane-slot--selected' : undefined,
                      ]
                        .filter(Boolean)
                        .join(' ')}
                      style={{
                        minHeight: `${slotHeight}rem`,
                        borderStyle: hasSlotOutline ? 'solid' : 'none',
                      }}
                    >
                      {item.variant === 'Bool' && (
                        <EditorCheckbox
                          value={!!item.checked}
                          title={item.label}
                          size={2.6}
                          onChange={(next) => onBoolToggle?.(item.id, next)}
                        />
                      )}
                      {item.variant === 'Button' && (
                        <EditorButton
                          icon={item.icon}
                          height={3.2}
                          style={{ width: '100%' }}
                          onClick={() => onSlotClick?.(item)}
                        >
                          {item.label}
                        </EditorButton>
                      )}
                      {item.variant === 'Image' && (
                        <>
                          <EditorDataImage
                            value={item.image ?? 'minecraft:grass_block'}
                            type={item.imageType ?? 'Block'}
                            size={3}
                            hasBorder
                          />
                          <div style={{ overflow: 'hidden' }}>
                            <EditorText variant="primaryActive">{item.label}</EditorText>
                            {item.subLabel && (
                              <EditorText
                                variant="primaryMute"
                                style={{ fontSize: 'calc(var(--editorFontSize) * 0.78)' }}
                              >
                                {item.subLabel}
                              </EditorText>
                            )}
                          </div>
                        </>
                      )}
                      {item.variant === 'Text' && (
                        <div style={{ overflow: 'hidden' }}>
                          <EditorText variant="primaryActive">{item.label}</EditorText>
                          {item.subLabel && (
                            <EditorText
                              variant="primaryMute"
                              style={{ fontSize: 'calc(var(--editorFontSize) * 0.78)' }}
                            >
                              {item.subLabel}
                            </EditorText>
                          )}
                        </div>
                      )}
                    </div>
                  );
                })}
              </div>
            )}
          </div>
        );
      })}
    </div>
  );
}

export const EditorVirtualizedGrid = EditorListPane;

/* ============================================================================
 * 33. editor.graph — EditorGraph (SVG Linear / Bezier Curve Editor)
 * ========================================================================== */

export interface EditorGraphNode {
  readonly id: string;
  readonly x: number;
  readonly y: number;
  readonly color?: string;
}

export interface EditorGraphProps {
  readonly nodes: readonly EditorGraphNode[];
  readonly onChange?: (nodes: readonly EditorGraphNode[]) => void;
  readonly mode?: 'Linear' | 'Bezier';
  readonly isOneDimension?: boolean;
  readonly precision?: number;
  readonly graphMinBound?: { readonly x: number; readonly y: number };
  readonly graphMaxBound?: { readonly x: number; readonly y: number };
  readonly showNormalizedCoordinates?: boolean;
  readonly compactVerticalPadding?: boolean;
  readonly readOnly?: boolean;
  readonly backgroundCss?: string;
  readonly lineColor?: string;
  readonly extraSeries?: readonly {
    readonly color: string;
    readonly nodes: readonly EditorGraphNode[];
  }[];
  readonly selectedNodeId?: string;
  readonly onSelectNode?: (id: string | null) => void;
  readonly heightRem?: number;
}

function buildCurvePath(
  pts: readonly { x: number; y: number }[],
  mode: 'Linear' | 'Bezier',
): string {
  if (pts.length === 0) return '';
  if (pts.length === 1) return `M ${pts[0].x} ${pts[0].y}`;
  if (mode === 'Linear') {
    return pts.map((p, i) => `${i === 0 ? 'M' : 'L'} ${p.x.toFixed(2)} ${p.y.toFixed(2)}`).join(' ');
  }
  const cmds: string[] = [`M ${pts[0].x.toFixed(2)} ${pts[0].y.toFixed(2)}`];
  for (let i = 0; i < pts.length - 1; i++) {
    const p0 = pts[i];
    const p1 = pts[i + 1];
    const cx = (p0.x + p1.x) / 2;
    cmds.push(
      `C ${cx.toFixed(2)} ${p0.y.toFixed(2)}, ${cx.toFixed(2)} ${p1.y.toFixed(2)}, ${p1.x.toFixed(2)} ${p1.y.toFixed(2)}`,
    );
  }
  return cmds.join(' ');
}

export function EditorGraph({
  nodes,
  onChange,
  mode = 'Bezier',
  isOneDimension = false,
  precision = 2,
  graphMinBound = { x: 0, y: 0 },
  graphMaxBound = { x: 1, y: 1 },
  showNormalizedCoordinates = false,
  compactVerticalPadding = false,
  readOnly = false,
  backgroundCss,
  lineColor = 'var(--info1)',
  extraSeries = [],
  selectedNodeId: controlledSelectedId,
  onSelectNode,
  heightRem = 14,
}: EditorGraphProps): React.ReactElement {
  const svgRef = useRef<SVGSVGElement>(null);
  const [internalSelected, setInternalSelected] = useState<string | null>(null);
  const [draggingId, setDraggingId] = useState<string | null>(null);

  const selectedId = controlledSelectedId !== undefined ? controlledSelectedId : internalSelected;
  const setSelected = (id: string | null): void => {
    setInternalSelected(id);
    onSelectNode?.(id);
  };

  const spanX = Math.max(1e-6, graphMaxBound.x - graphMinBound.x);
  const spanY = Math.max(1e-6, graphMaxBound.y - graphMinBound.y);

  const toSvg = useCallback(
    (n: { x: number; y: number }) => ({
      x: ((n.x - graphMinBound.x) / spanX) * 100,
      y: isOneDimension ? 50 : (1 - (n.y - graphMinBound.y) / spanY) * 100,
    }),
    [graphMinBound.x, graphMinBound.y, spanX, spanY, isOneDimension],
  );

  const sortedNodes = useMemo(() => [...nodes].sort((a, b) => a.x - b.x), [nodes]);
  const svgPoints = useMemo(() => sortedNodes.map(toSvg), [sortedNodes, toSvg]);

  const updateDrag = useCallback(
    (clientX: number, clientY: number) => {
      if (!draggingId || readOnly || !svgRef.current) return;
      const rect = svgRef.current.getBoundingClientRect();
      const nx = Math.max(0, Math.min(1, (clientX - rect.left) / Math.max(1, rect.width)));
      const ny = Math.max(0, Math.min(1, 1 - (clientY - rect.top) / Math.max(1, rect.height)));
      const nextX = Number((graphMinBound.x + nx * spanX).toFixed(precision));
      const nextY = isOneDimension
        ? 0.5
        : Number((graphMinBound.y + ny * spanY).toFixed(precision));
      const updated = nodes.map((n) =>
        n.id === draggingId ? { ...n, x: nextX, y: nextY } : n,
      );
      onChange?.(updated);
    },
    [draggingId, readOnly, graphMinBound, spanX, spanY, precision, isOneDimension, nodes, onChange],
  );

  useEffect(() => {
    const onMove = (e: PointerEvent): void => {
      if (draggingId) updateDrag(e.clientX, e.clientY);
    };
    const onUp = (): void => setDraggingId(null);
    window.addEventListener('pointermove', onMove);
    window.addEventListener('pointerup', onUp);
    return () => {
      window.removeEventListener('pointermove', onMove);
      window.removeEventListener('pointerup', onUp);
    };
  }, [draggingId, updateDrag]);

  const selectedNode = nodes.find((n) => n.id === selectedId);

  return (
    <div
      tabIndex={0}
      className={[
        'ed-graph-outer',
        compactVerticalPadding ? 'ed-graph-outer--compact' : undefined,
      ]
        .filter(Boolean)
        .join(' ')}
    >
      <div
        className="ed-graph-canvas"
        style={{
          height: `${heightRem}rem`,
          background: backgroundCss ?? undefined,
        }}
      >
        <svg
          ref={svgRef}
          viewBox="0 0 100 100"
          preserveAspectRatio="none"
          style={{ width: '100%', height: '100%', display: 'block' }}
          onDoubleClick={(e) => {
            if (readOnly || !svgRef.current) return;
            const rect = svgRef.current.getBoundingClientRect();
            const nx = Math.max(0, Math.min(1, (e.clientX - rect.left) / Math.max(1, rect.width)));
            const ny = Math.max(0, Math.min(1, 1 - (e.clientY - rect.top) / Math.max(1, rect.height)));
            const added: EditorGraphNode = {
              id: `n-${Date.now()}`,
              x: Number((graphMinBound.x + nx * spanX).toFixed(precision)),
              y: isOneDimension
                ? 0.5
                : Number((graphMinBound.y + ny * spanY).toFixed(precision)),
            };
            onChange?.([...nodes, added]);
            setSelected(added.id);
          }}
        >
          {/* Grid lines */}
          {[25, 50, 75].map((pct) => (
            <React.Fragment key={pct}>
              <line
                x1={pct}
                y1={0}
                x2={pct}
                y2={100}
                stroke="var(--primaryMute)"
                strokeOpacity={0.28}
                strokeWidth={0.5}
              />
              {!isOneDimension && (
                <line
                  x1={0}
                  y1={pct}
                  x2={100}
                  y2={pct}
                  stroke="var(--primaryMute)"
                  strokeOpacity={0.28}
                  strokeWidth={0.5}
                />
              )}
            </React.Fragment>
          ))}

          {/* Extra series (e.g. Vector3 Y/Z channels) */}
          {extraSeries.map((series, si) => {
            const pts = [...series.nodes].sort((a, b) => a.x - b.x).map(toSvg);
            return (
              <path
                key={si}
                d={buildCurvePath(pts, mode)}
                fill="none"
                stroke={series.color}
                strokeWidth={1.6}
                vectorEffect="non-scaling-stroke"
              />
            );
          })}

          {/* Primary curve */}
          {!isOneDimension && (
            <path
              d={buildCurvePath(svgPoints, mode)}
              fill="none"
              stroke={lineColor}
              strokeWidth={2}
              vectorEffect="non-scaling-stroke"
            />
          )}
        </svg>

        {/* Interactive Node Handles */}
        {sortedNodes.map((node) => {
          const p = toSvg(node);
          const isSel = node.id === selectedId;
          return (
            <button
              key={node.id}
              type="button"
              aria-label={`Graph node (${node.x}, ${node.y})`}
              onPointerDown={(e) => {
                e.stopPropagation();
                setSelected(node.id);
                if (!readOnly) setDraggingId(node.id);
              }}
              style={{
                position: 'absolute',
                left: `${p.x}%`,
                top: `${p.y}%`,
                width: '1.4rem',
                height: '1.4rem',
                borderRadius: isOneDimension ? '0.2rem' : '50%',
                transform: 'translate(-50%, -50%)',
                backgroundColor: node.color ?? (isSel ? 'var(--hotbarOutline)' : 'var(--primaryActive)'),
                border: `0.2rem solid ${isSel ? 'var(--focusOutline)' : 'var(--panelBorder)'}`,
                padding: 0,
                cursor: readOnly ? 'default' : 'grab',
              }}
            />
          );
        })}
      </div>

      {selectedNode && (
        <div
          style={{
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'space-between',
            gap: '0.6rem',
            padding: '0.4rem 0.6rem',
            backgroundColor: 'var(--headerBackground)',
            border: '0.2rem solid var(--panelBorder)',
          }}
        >
          <EditorText
            variant="primaryDefault"
            style={{ fontSize: 'calc(var(--editorFontSize) * 0.85)', fontFamily: 'monospace' }}
          >
            {showNormalizedCoordinates
              ? `t=${((selectedNode.x - graphMinBound.x) / spanX).toFixed(2)}`
              : `X=${selectedNode.x.toFixed(precision)}`}
            {!isOneDimension && `, Y=${selectedNode.y.toFixed(precision)}`}
          </EditorText>
          {!readOnly && nodes.length > 2 && (
            <EditorButton
              variant="destructive"
              height={2.8}
              icon="trashCanIcon"
              iconSizeOverride={1.4}
              onClick={() => {
                onChange?.(nodes.filter((n) => n.id !== selectedNode.id));
                setSelected(null);
              }}
            >
              Delete
            </EditorButton>
          )}
        </div>
      )}
    </div>
  );
}

/* ============================================================================
 * 34. editor.timelines — ColorTimeline, NumberTimeline, Vector3Timeline
 * ========================================================================== */

export interface EditorColorTimelineNode {
  readonly id: string;
  readonly time: number;
  readonly color: EditorRgbaColor;
}

export function EditorColorTimeline({
  title = 'Color Timeline',
  nodes,
  onChange,
  hideAlpha = false,
  renderGradientBackground = true,
  isReadOnlyGraph = false,
}: {
  readonly title?: string;
  readonly nodes: readonly EditorColorTimelineNode[];
  readonly onChange?: (nodes: readonly EditorColorTimelineNode[]) => void;
  readonly hideAlpha?: boolean;
  readonly renderGradientBackground?: boolean;
  readonly isReadOnlyGraph?: boolean;
}): React.ReactElement {
  const [selectedId, setSelectedId] = useState<string | null>(nodes[0]?.id ?? null);
  const sorted = useMemo(() => [...nodes].sort((a, b) => a.time - b.time), [nodes]);

  const gradientCss = useMemo(() => {
    if (!renderGradientBackground || sorted.length === 0) return undefined;
    const stops = sorted.map(
      (n) => `${rgbaToCssString(n.color)} ${Math.round(n.time * 100)}%`,
    );
    return `linear-gradient(90deg, ${stops.join(', ')})`;
  }, [renderGradientBackground, sorted]);

  const selectedNode = nodes.find((n) => n.id === selectedId);

  return (
    <div className="ed-prop-row">
      <EditorText bold variant="primaryActive">
        {title}
      </EditorText>
      <EditorGraph
        isOneDimension
        compactVerticalPadding
        heightRem={4.8}
        readOnly={isReadOnlyGraph}
        backgroundCss={gradientCss}
        selectedNodeId={selectedId ?? undefined}
        onSelectNode={setSelectedId}
        nodes={nodes.map((n) => ({
          id: n.id,
          x: n.time,
          y: 0.5,
          color: rgbaToCssString(n.color),
        }))}
        onChange={(nextGraphNodes) => {
          const byId = new Map(nodes.map((n) => [n.id, n]));
          const mapped: EditorColorTimelineNode[] = nextGraphNodes.map((gn) => {
            const existing = byId.get(gn.id);
            return existing
              ? { ...existing, time: gn.x }
              : {
                  id: gn.id,
                  time: gn.x,
                  color: { red: 1, green: 1, blue: 1, alpha: 1 },
                };
          });
          onChange?.(mapped);
        }}
      />
      {selectedNode && !isReadOnlyGraph && (
        <EditorColorPicker
          title={`Stop @ t=${selectedNode.time.toFixed(2)}`}
          value={selectedNode.color}
          hideAlpha={hideAlpha}
          variant="default"
          onChange={(nextColor) =>
            onChange?.(
              nodes.map((n) =>
                n.id === selectedNode.id ? { ...n, color: nextColor } : n,
              ),
            )
          }
        />
      )}
    </div>
  );
}

export function EditorNumberTimeline({
  title = 'Number Timeline',
  nodes,
  onChange,
  minBound = 0,
  maxBound = 1,
  isReadOnlyGraph = false,
}: {
  readonly title?: string;
  readonly nodes: readonly EditorGraphNode[];
  readonly onChange?: (nodes: readonly EditorGraphNode[]) => void;
  readonly minBound?: number;
  readonly maxBound?: number;
  readonly isReadOnlyGraph?: boolean;
}): React.ReactElement {
  return (
    <div className="ed-prop-row">
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <EditorText bold variant="primaryActive">
          {title}
        </EditorText>
        <EditorText
          variant="primaryMute"
          style={{ fontSize: 'calc(var(--editorFontSize) * 0.8)' }}
        >
          Double-click to add node
        </EditorText>
      </div>
      <EditorGraph
        nodes={nodes}
        onChange={onChange}
        mode="Bezier"
        graphMinBound={{ x: 0, y: minBound }}
        graphMaxBound={{ x: 1, y: maxBound }}
        readOnly={isReadOnlyGraph}
      />
    </div>
  );
}

export function EditorVector3Timeline({
  title = 'Vector3 Timeline (X / Y / Z)',
  xNodes,
  yNodes,
  zNodes,
  onChange,
}: {
  readonly title?: string;
  readonly xNodes: readonly EditorGraphNode[];
  readonly yNodes: readonly EditorGraphNode[];
  readonly zNodes: readonly EditorGraphNode[];
  readonly onChange?: (axis: 'x' | 'y' | 'z', nodes: readonly EditorGraphNode[]) => void;
}): React.ReactElement {
  const [activeAxis, setActiveAxis] = useState<'x' | 'y' | 'z'>('x');
  const activeNodes = activeAxis === 'x' ? xNodes : activeAxis === 'y' ? yNodes : zNodes;
  const activeColor =
    activeAxis === 'x'
      ? 'var(--coordinate1)'
      : activeAxis === 'y'
        ? 'var(--coordinate2)'
        : 'var(--coordinate3)';

  const extraSeries = [
    ...(activeAxis !== 'x' ? [{ color: 'var(--coordinate1)', nodes: xNodes }] : []),
    ...(activeAxis !== 'y' ? [{ color: 'var(--coordinate2)', nodes: yNodes }] : []),
    ...(activeAxis !== 'z' ? [{ color: 'var(--coordinate3)', nodes: zNodes }] : []),
  ];

  return (
    <div className="ed-prop-row">
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <EditorText bold variant="primaryActive">
          {title}
        </EditorText>
        <div style={{ display: 'flex', gap: '0.3rem' }}>
          {(['x', 'y', 'z'] as const).map((axis) => (
            <EditorButton
              key={axis}
              height={2.8}
              variant={activeAxis === axis ? 'secondary' : 'primary'}
              onClick={() => setActiveAxis(axis)}
              style={{
                borderColor:
                  axis === 'x'
                    ? 'var(--coordinate1)'
                    : axis === 'y'
                      ? 'var(--coordinate2)'
                      : 'var(--coordinate3)',
              }}
            >
              {axis.toUpperCase()}
            </EditorButton>
          ))}
        </div>
      </div>
      <EditorGraph
        nodes={activeNodes}
        lineColor={activeColor}
        extraSeries={extraSeries}
        onChange={(next) => onChange?.(activeAxis, next)}
      />
    </div>
  );
}

/* ============================================================================
 * 35. editor.timeline_player — EditorTimelinePlayer & DurationHandle
 * ========================================================================== */

export interface EditorTimelineTrackEntry {
  readonly id: string;
  readonly label: string;
  readonly groupId: string;
  readonly keyframes: readonly { readonly id: string; readonly time: number }[];
}

export interface EditorTimelinePlayerProps {
  readonly duration: number;
  readonly time: number;
  readonly isPlaying: boolean;
  readonly groups: readonly { readonly id: string; readonly label: string }[];
  readonly selectedGroupId: string;
  readonly entries: readonly EditorTimelineTrackEntry[];
  readonly minDuration?: number;
  readonly maxDuration?: number;
  readonly precision?: number;
  readonly disabled?: boolean;
  readonly onTimeChange?: (t: number) => void;
  readonly onTogglePlay?: () => void;
  readonly onStop?: () => void;
  readonly onGroupChange?: (id: string) => void;
  readonly onDurationChanged?: (duration: number) => void;
  readonly onRedistribute?: () => void;
  readonly onKeyframeSelected?: (entryId: string, kfId: string) => void;
}

export function EditorDurationHandle({
  leftPct,
  disabled = false,
  onDragDelta,
}: {
  readonly leftPct: number;
  readonly disabled?: boolean;
  readonly onDragDelta?: (deltaPx: number) => void;
}): React.ReactElement {
  const startXRef = useRef<number | null>(null);

  useEffect(() => {
    const onMove = (e: PointerEvent): void => {
      if (startXRef.current === null) return;
      const dx = e.clientX - startXRef.current;
      startXRef.current = e.clientX;
      onDragDelta?.(dx);
    };
    const onUp = (): void => {
      startXRef.current = null;
    };
    window.addEventListener('pointermove', onMove);
    window.addEventListener('pointerup', onUp);
    return () => {
      window.removeEventListener('pointermove', onMove);
      window.removeEventListener('pointerup', onUp);
    };
  }, [onDragDelta]);

  return (
    <div
      data-testid="editor-timeline-player-duration-handle"
      title="Drag to adjust duration"
      className="ed-timeline-duration-handle"
      style={{
        left: `calc(${leftPct}% - 2rem)`,
        opacity: disabled ? 0.4 : 1,
        cursor: disabled ? 'default' : 'ew-resize',
      }}
      onPointerDown={(e) => {
        if (disabled) return;
        e.stopPropagation();
        startXRef.current = e.clientX;
      }}
    >
      <EditorIcon icon="dragAndDropIconMedium" iconSize="Medium" imageState="active" />
    </div>
  );
}

export function EditorTimelinePlayer({
  duration,
  time,
  isPlaying,
  groups,
  selectedGroupId,
  entries,
  minDuration = 1,
  maxDuration = 60,
  precision = 1,
  disabled = false,
  onTimeChange,
  onTogglePlay,
  onStop,
  onGroupChange,
  onDurationChanged,
  onRedistribute,
  onKeyframeSelected,
}: EditorTimelinePlayerProps): React.ReactElement {
  const [selectedKf, setSelectedKf] = useState<string | null>(null);
  const rulerRef = useRef<HTMLDivElement>(null);

  const visibleEntries = entries.filter(
    (e) => !selectedGroupId || e.groupId === selectedGroupId,
  );
  const clampedTime = Math.max(0, Math.min(duration, time));
  const playheadPct = (clampedTime / Math.max(0.01, duration)) * 100;
  const ticks = [0, 0.25, 0.5, 0.75, 1];

  return (
    <div className="ed-timeline-player" style={disabled ? { opacity: 0.5 } : undefined}>
      {/* Transport Bar */}
      <div
        style={{
          display: 'flex',
          alignItems: 'center',
          gap: '0.6rem',
          padding: '0.6rem',
          backgroundColor: 'var(--titleBarBackground)',
          borderBottom: '0.2rem solid var(--panelBorder)',
          flexWrap: 'wrap',
        }}
      >
        <EditorIconButton
          icon={isPlaying ? 'stopIcon' : 'playIcon'}
          title={isPlaying ? 'Pause' : 'Play'}
          disabled={disabled}
          onClick={onTogglePlay}
        />
        <EditorIconButton
          icon="reloadIcon"
          title="Stop & Reset"
          disabled={disabled}
          onClick={onStop}
        />
        <EditorText
          variant="primaryActive"
          style={{ fontFamily: 'monospace', minWidth: '10rem' }}
        >
          {clampedTime.toFixed(precision)}s / {duration.toFixed(precision)}s
        </EditorText>
        <div style={{ width: '14rem' }}>
          <EditorDropdown
            options={groups.map((g) => ({ value: g.id, label: g.label }))}
            value={selectedGroupId}
            disabled={disabled}
            onChange={onGroupChange}
          />
        </div>
        <div style={{ width: '10rem' }}>
          <EditorNumberInput
            value={duration}
            min={minDuration}
            max={maxDuration}
            hideLabel
            variant="InputField"
            disabled={disabled}
            onChange={onDurationChanged}
          />
        </div>
        {onRedistribute && (
          <EditorButton
            height={3.2}
            icon="balanceIcon"
            iconSizeOverride={1.6}
            disabled={disabled}
            onClick={onRedistribute}
          >
            Redistribute
          </EditorButton>
        )}
      </div>

      {/* Time Ruler */}
      <div
        ref={rulerRef}
        className="ed-timeline-ruler"
        onClick={(e) => {
          if (disabled || !rulerRef.current) return;
          const rect = rulerRef.current.getBoundingClientRect();
          const ratio = Math.max(0, Math.min(1, (e.clientX - rect.left) / Math.max(1, rect.width)));
          onTimeChange?.(Number((ratio * duration).toFixed(precision)));
        }}
      >
        {ticks.map((ratio) => (
          <div
            key={ratio}
            style={{
              position: 'absolute',
              left: `${ratio * 100}%`,
              top: 0,
              bottom: 0,
              transform: ratio === 1 ? 'translateX(-100%)' : ratio > 0 ? 'translateX(-50%)' : undefined,
              display: 'flex',
              flexDirection: 'column',
              alignItems: 'center',
              paddingTop: '0.2rem',
            }}
          >
            <EditorText
              variant="primaryActive"
              style={{ fontSize: 'calc(var(--editorFontSize) * 0.78)' }}
            >
              {(ratio * duration).toFixed(precision)}s
            </EditorText>
            <div style={{ width: '0.2rem', flex: 1, backgroundColor: 'var(--primaryMute)' }} />
          </div>
        ))}
        {/* Playhead Marker */}
        <div
          style={{
            position: 'absolute',
            left: `${playheadPct}%`,
            top: 0,
            bottom: 0,
            width: '0.2rem',
            backgroundColor: 'var(--hotbarOutline)',
            pointerEvents: 'none',
          }}
        />
      </div>

      {/* Tracks + Duration Handle */}
      <div style={{ position: 'relative', display: 'flex', flexDirection: 'column' }}>
        {visibleEntries.map((entry) => (
          <div
            key={entry.id}
            style={{
              display: 'flex',
              alignItems: 'center',
              height: '3.2rem',
              borderBottom: '0.1rem solid var(--panelBorder)',
              backgroundColor: 'var(--primaryBackground3)',
              position: 'relative',
            }}
          >
            <div
              style={{
                width: '12rem',
                padding: '0 0.6rem',
                borderRight: '0.2rem solid var(--panelBorder)',
                flexShrink: 0,
                overflow: 'hidden',
                textOverflow: 'ellipsis',
                whiteSpace: 'nowrap',
              }}
            >
              <EditorText variant="primaryDefault">{entry.label}</EditorText>
            </div>
            <div style={{ position: 'relative', flex: 1, height: '100%' }}>
              {entry.keyframes.map((kf) => {
                const kfPct = Math.max(0, Math.min(100, (kf.time / Math.max(0.01, duration)) * 100));
                const isSel = selectedKf === kf.id;
                return (
                  <button
                    key={kf.id}
                    type="button"
                    title={`${entry.label} @ ${kf.time.toFixed(precision)}s`}
                    onClick={() => {
                      setSelectedKf(kf.id);
                      onKeyframeSelected?.(entry.id, kf.id);
                    }}
                    style={{
                      position: 'absolute',
                      left: `${kfPct}%`,
                      top: '50%',
                      width: '1.2rem',
                      height: '1.2rem',
                      transform: 'translate(-50%, -50%) rotate(45deg)',
                      backgroundColor: isSel ? 'var(--hotbarOutline)' : 'var(--info1)',
                      border: '0.2rem solid var(--panelBorder)',
                      padding: 0,
                      cursor: 'pointer',
                    }}
                  />
                );
              })}
              {/* Playhead vertical line */}
              <div
                style={{
                  position: 'absolute',
                  left: `${playheadPct}%`,
                  top: 0,
                  bottom: 0,
                  width: '0.2rem',
                  backgroundColor: 'var(--hotbarOutline)',
                  pointerEvents: 'none',
                }}
              />
            </div>
          </div>
        ))}

        <EditorDurationHandle
          leftPct={100}
          disabled={disabled}
          onDragDelta={(dx) => {
            if (Math.abs(dx) < 2) return;
            const next = Math.max(
              minDuration,
              Math.min(maxDuration, Number((duration + dx * 0.05).toFixed(precision))),
            );
            onDurationChanged?.(next);
          }}
        />
      </div>
    </div>
  );
}

/* ============================================================================
 * 36. editor.minimap — EditorMinimap (editorUI:Minimap)
 * ========================================================================== */

export type EditorMinimapMarkerVariant = 'Multiplayer' | 'Location' | 'Custom';

export interface EditorMinimapMarker {
  readonly id: string;
  readonly label: string;
  readonly xPct: number;
  readonly yPct: number;
  readonly variant: EditorMinimapMarkerVariant;
}

export interface EditorMinimapProps {
  readonly mapId?: string;
  readonly sizeRem?: number;
  readonly trackingMode?: 'FollowPlayer' | 'FreeCenter';
  readonly playerRotationDeg?: number;
  readonly markers?: readonly EditorMinimapMarker[];
  readonly disabled?: boolean;
  readonly onMarkerClick?: (marker: EditorMinimapMarker) => void;
  readonly onToggleTrackingMode?: (mode: 'FollowPlayer' | 'FreeCenter') => void;
}

export function EditorMinimap({
  mapId = '00000000-0000-0000-0000-000000000001_256x256',
  sizeRem = 18,
  trackingMode = 'FollowPlayer',
  playerRotationDeg = 35,
  markers = [
    { id: 'm1', label: 'Alex (Multiplayer)', xPct: 28, yPct: 34, variant: 'Multiplayer' },
    { id: 'm2', label: 'Spawn Point', xPct: 72, yPct: 62, variant: 'Location' },
    { id: 'm3', label: 'Castle Marker', xPct: 64, yPct: 24, variant: 'Custom' },
  ],
  disabled = false,
  onMarkerClick,
  onToggleTrackingMode,
}: EditorMinimapProps): React.ReactElement {
  const [imgErr, setImgErr] = useState(false);
  const [activeMarker, setActiveMarker] = useState<string | null>(null);
  const mapUrl = resolveOreUrl(`minimap://${mapId}`);

  return (
    <div
      className={['ed-minimap', disabled ? 'ed-minimap--disabled' : undefined]
        .filter(Boolean)
        .join(' ')}
      style={{ width: `${sizeRem}rem` }}
    >
      <div
        style={{
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'space-between',
          padding: '0.3rem 0.6rem',
          backgroundColor: 'var(--headerBackground)',
          borderBottom: '0.2rem solid var(--panelBorder)',
        }}
      >
        <EditorText
          variant="primaryActive"
          style={{ fontSize: 'calc(var(--editorFontSize) * 0.8)' }}
        >
          {trackingMode === 'FollowPlayer' ? 'Follow Player' : 'Free Center'}
        </EditorText>
        <EditorIconButton
          icon={trackingMode === 'FollowPlayer' ? 'lockLockedIconMedium' : 'lockUnlockedIconMedium'}
          sizeOverride={1.2}
          title="Toggle FollowPlayer / FreeCenter"
          onClick={() =>
            onToggleTrackingMode?.(
              trackingMode === 'FollowPlayer' ? 'FreeCenter' : 'FollowPlayer',
            )
          }
        />
      </div>

      <div
        style={{
          position: 'relative',
          width: `${sizeRem}rem`,
          height: `${sizeRem}rem`,
          background:
            'repeating-conic-gradient(var(--primaryBackground3) 0% 25%, var(--primaryBackground4) 0% 50%) 50% / 2.4rem 2.4rem',
          overflow: 'hidden',
        }}
      >
        {!imgErr && (
          <img
            src={mapUrl}
            alt="Editor Minimap"
            onError={() => setImgErr(true)}
            style={{
              width: '100%',
              height: '100%',
              objectFit: 'cover',
              imageRendering: 'pixelated',
              display: 'block',
            }}
          />
        )}

        {/* Rotatable Player Arrow */}
        <div
          title={`Player (${playerRotationDeg}°)`}
          style={{
            position: 'absolute',
            left: '50%',
            top: '50%',
            transform: `translate(-50%, -50%) rotate(${playerRotationDeg}deg)`,
            pointerEvents: 'none',
          }}
        >
          <EditorIcon icon="arrowUpIconMedium" sizeOverride={1.8} maskColor="var(--hotbarOutline)" />
        </div>

        {/* Clickable Markers */}
        {markers.map((marker) => {
          const color =
            marker.variant === 'Multiplayer'
              ? 'var(--coordinate3)'
              : marker.variant === 'Location'
                ? 'var(--coordinate2)'
                : 'var(--warning)';
          const iconName: EditorIconIdentifier =
            marker.variant === 'Multiplayer'
              ? 'playersIcon'
              : marker.variant === 'Location'
                ? 'pinIcon'
                : 'homeIcon';
          const isActive = activeMarker === marker.id;

          return (
            <button
              key={marker.id}
              type="button"
              title={`${marker.variant}: ${marker.label}`}
              onClick={() => {
                setActiveMarker(marker.id);
                onMarkerClick?.(marker);
              }}
              style={{
                position: 'absolute',
                left: `${marker.xPct}%`,
                top: `${marker.yPct}%`,
                transform: 'translate(-50%, -50%)',
                width: '2.2rem',
                height: '2.2rem',
                backgroundColor: 'var(--panelBackground)',
                border: `0.2rem solid ${isActive ? 'var(--focusOutline)' : color}`,
                borderRadius: '50%',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                padding: 0,
                cursor: 'pointer',
              }}
            >
              <EditorIcon icon={iconName} sizeOverride={1.2} maskColor={color} />
            </button>
          );
        })}
      </div>
    </div>
  );
}
