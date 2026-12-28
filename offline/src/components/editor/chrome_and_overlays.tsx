import React, { useEffect, useMemo, useRef, useState } from 'react';
import {
  EditorCollectionTree,
  EditorColorTimeline,
  EditorDataTable,
  EditorListPane,
  EditorListViewControl,
  EditorMinimap,
  EditorNumberTimeline,
  EditorProgressIndicator,
  EditorPropertyImage,
  EditorPropertyText,
  EditorTimelinePlayer,
  EditorVector3Timeline,
  type EditorListSortOption,
} from './data_and_graphs';
import {
  EditorBlockList,
  EditorBlockTable,
  EditorBooleanProperty,
  EditorCheckbox,
  EditorColorPicker,
  EditorComboBox,
  EditorDropdown,
  EditorNumberInput,
  EditorPaletteItem,
  EditorTagContainer,
  EditorTextField,
  EditorVector2Input,
  EditorVector3Input,
  type EditorPaletteItemData,
} from './inputs';
import {
  EditorButton,
  EditorButtonPane,
  EditorDataImage,
  EditorDivider,
  EditorIcon,
  EditorIconButton,
  EditorKeycapBadge,
  EditorLink,
  EditorText,
  EditorTextMarkup,
  EditorToggleContainer,
  type EditorIconIdentifier,
} from './primitives';

/* ============================================================================
 * 38. editor.menu_and_menu_item — EditorMenu & EditorMenuItem (editorUI:Menu)
 * ========================================================================== */

export interface EditorMenuItemData {
  readonly id: string;
  readonly label?: string;
  readonly shortcut?: string;
  readonly checked?: boolean;
  readonly disabled?: boolean;
  readonly divider?: boolean;
  readonly subItems?: readonly EditorMenuItemData[];
  readonly onClick?: () => void;
}

export interface EditorMenuProps {
  readonly items: readonly EditorMenuItemData[];
  readonly depth?: number;
  readonly closeOnActionItemClick?: boolean;
  readonly onItemClicked?: (item: EditorMenuItemData) => void;
  readonly onRequestClose?: () => void;
}

export function EditorMenuItem({
  item,
  depth = 0,
  closeOnActionItemClick = true,
  onItemClicked,
  onRequestClose,
}: {
  readonly item: EditorMenuItemData;
  readonly depth?: number;
  readonly closeOnActionItemClick?: boolean;
  readonly onItemClicked?: (item: EditorMenuItemData) => void;
  readonly onRequestClose?: () => void;
}): React.ReactElement {
  const [subOpen, setSubOpen] = useState(false);

  if (item.divider) {
    return <EditorDivider />;
  }

  const hasSub = Boolean(item.subItems && item.subItems.length > 0);

  return (
    <div
      style={{ position: 'relative' }}
      onMouseEnter={() => hasSub && setSubOpen(true)}
      onMouseLeave={() => hasSub && setSubOpen(false)}
    >
      <button
        type="button"
        disabled={item.disabled}
        className="ed-menu-item"
        onClick={() => {
          if (item.disabled) return;
          if (hasSub) {
            setSubOpen((o) => !o);
            return;
          }
          item.onClick?.();
          onItemClicked?.(item);
          if (closeOnActionItemClick) onRequestClose?.();
        }}
      >
        <span style={{ display: 'inline-flex', alignItems: 'center', gap: '0.6rem' }}>
          <span style={{ width: '1.2rem', display: 'inline-flex', justifyContent: 'center' }}>
            {item.checked && (
              <EditorIcon icon="checkmarkIconMedium" iconSize="Medium" imageState="active" />
            )}
          </span>
          <span>{item.label}</span>
        </span>
        <span style={{ display: 'inline-flex', alignItems: 'center', gap: '0.6rem' }}>
          {item.shortcut && (
            <EditorText
              inline
              variant="primaryMute"
              style={{ fontSize: 'calc(var(--editorFontSize) * 0.8)' }}
            >
              {item.shortcut}
            </EditorText>
          )}
          {hasSub && (
            <EditorIcon icon="chevronRightIconMedium" iconSize="Medium" imageState="active" />
          )}
        </span>
      </button>

      {hasSub && subOpen && !item.disabled && (
        <div
          style={{
            position: 'absolute',
            top: 0,
            left: '100%',
            zIndex: 85 + depth,
          }}
        >
          <EditorMenu
            items={item.subItems!}
            depth={depth + 1}
            closeOnActionItemClick={closeOnActionItemClick}
            onItemClicked={onItemClicked}
            onRequestClose={onRequestClose}
          />
        </div>
      )}
    </div>
  );
}

export function EditorMenu({
  items,
  depth = 0,
  closeOnActionItemClick = true,
  onItemClicked,
  onRequestClose,
}: EditorMenuProps): React.ReactElement {
  return (
    <div className="ed-menu" role="menu">
      {items.map((item) => (
        <EditorMenuItem
          key={item.id}
          item={item}
          depth={depth}
          closeOnActionItemClick={closeOnActionItemClick}
          onItemClicked={onItemClicked}
          onRequestClose={onRequestClose}
        />
      ))}
    </div>
  );
}

/* ============================================================================
 * 37. editor.menu_bar — EditorMenuBar
 * ========================================================================== */

export interface EditorTopMenuSpec {
  readonly id: string;
  readonly label: string;
  readonly items: readonly EditorMenuItemData[];
}

export interface EditorMenuBarProps {
  readonly menus: readonly EditorTopMenuSpec[];
  readonly maxVisibleMenus?: number;
  readonly onItemClicked?: (item: EditorMenuItemData) => void;
}

export function EditorMenuBar({
  menus,
  maxVisibleMenus = 6,
  onItemClicked,
}: EditorMenuBarProps): React.ReactElement {
  const [openMenuId, setOpenMenuId] = useState<string | null>(null);
  const barRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const onOutside = (e: MouseEvent): void => {
      if (barRef.current && !barRef.current.contains(e.target as Node)) {
        setOpenMenuId(null);
      }
    };
    document.addEventListener('mousedown', onOutside);
    return () => document.removeEventListener('mousedown', onOutside);
  }, []);

  const visible = menus.slice(0, maxVisibleMenus);
  const overflow = menus.slice(maxVisibleMenus);

  return (
    <div ref={barRef} className="ed-menubar" role="menubar">
      {visible.map((menu) => {
        const isOpen = openMenuId === menu.id;
        return (
          <div key={menu.id} style={{ position: 'relative', height: '100%' }}>
            <button
              type="button"
              role="menuitem"
              aria-expanded={isOpen}
              className={['ed-menubar-item', isOpen ? 'ed-menubar-item--open' : undefined]
                .filter(Boolean)
                .join(' ')}
              onClick={() => setOpenMenuId(isOpen ? null : menu.id)}
              onMouseEnter={() => openMenuId && setOpenMenuId(menu.id)}
            >
              {menu.label}
            </button>
            {isOpen && (
              <div style={{ position: 'absolute', top: '100%', left: 0, zIndex: 90 }}>
                <EditorMenu
                  items={menu.items}
                  onItemClicked={onItemClicked}
                  onRequestClose={() => setOpenMenuId(null)}
                />
              </div>
            )}
          </div>
        );
      })}

      {overflow.length > 0 && (
        <div style={{ position: 'relative', height: '100%' }}>
          <button
            type="button"
            className={[
              'ed-menubar-item',
              openMenuId === '__overflow' ? 'ed-menubar-item--open' : undefined,
            ]
              .filter(Boolean)
              .join(' ')}
            onClick={() =>
              setOpenMenuId(openMenuId === '__overflow' ? null : '__overflow')
            }
          >
            ...
          </button>
          {openMenuId === '__overflow' && (
            <div style={{ position: 'absolute', top: '100%', left: 0, zIndex: 90 }}>
              <EditorMenu
                items={overflow.map((m) => ({
                  id: m.id,
                  label: m.label,
                  subItems: m.items,
                }))}
                onItemClicked={onItemClicked}
                onRequestClose={() => setOpenMenuId(null)}
              />
            </div>
          )}
        </div>
      )}
    </div>
  );
}

/* ============================================================================
 * 39. editor.action_bar_and_tray — ActionBar, ActionTray, ActionItem, Selector
 * ========================================================================== */

export interface EditorActionItemSpec {
  readonly id: string;
  readonly title: string;
  readonly icon: EditorIconIdentifier;
  readonly selected?: boolean;
  readonly disabled?: boolean;
  readonly hasMenu?: boolean;
  readonly hasBadge?: boolean;
  readonly visibleInTray?: boolean;
  readonly onClick?: () => void;
  readonly onMenuClick?: () => void;
}

export function EditorActionItem({
  item,
}: {
  readonly item: EditorActionItemSpec;
}): React.ReactElement {
  return (
    <button
      type="button"
      disabled={item.disabled}
      title={item.title}
      onClick={item.onClick}
      className={[
        'ed-action-item',
        item.selected ? 'ed-action-item--selected' : undefined,
      ]
        .filter(Boolean)
        .join(' ')}
    >
      <EditorIcon
        icon={item.icon}
        sizeOverride={2}
        imageState={item.disabled ? 'disabled' : item.selected ? 'active' : 'default'}
      />
      {item.hasBadge && <span className="ed-toggle-btn__badge" />}
      {item.hasMenu && (
        <span
          style={{ position: 'absolute', right: '0.2rem', bottom: '0.2rem' }}
          onClick={(e) => {
            e.stopPropagation();
            item.onMenuClick?.();
          }}
        >
          <EditorIcon icon="caretDownRightIconSmall" iconSize="Small" imageState="active" />
        </span>
      )}
    </button>
  );
}

export function EditorActionBar({
  leftItems,
  rightItems = [],
  maxTrayItemCount = 10,
  onToggleTrayItem,
}: {
  readonly leftItems: readonly EditorActionItemSpec[];
  readonly rightItems?: readonly EditorActionItemSpec[];
  readonly maxTrayItemCount?: number;
  readonly onToggleTrayItem?: (id: string) => void;
}): React.ReactElement {
  const [selectorOpen, setSelectorOpen] = useState(false);

  const shownLeft = leftItems
    .filter((i) => i.visibleInTray !== false)
    .slice(0, maxTrayItemCount);
  const shownRight = rightItems
    .filter((i) => i.visibleInTray !== false)
    .slice(0, maxTrayItemCount);

  return (
    <div style={{ position: 'relative', width: '100%' }}>
      <div className="ed-actionbar">
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.2rem', flexWrap: 'wrap' }}>
          {shownLeft.map((it) => (
            <EditorActionItem key={it.id} item={it} />
          ))}
        </div>
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.2rem' }}>
          {shownRight.map((it) => (
            <EditorActionItem key={it.id} item={it} />
          ))}
          <EditorIconButton
            icon="optionsHorizontalIconMedium"
            title="Customize Action Tray"
            onClick={() => setSelectorOpen((o) => !o)}
          />
        </div>
      </div>

      {selectorOpen && (
        <div
          className="ed-menu"
          style={{ position: 'absolute', right: 0, top: 'calc(100% + 0.2rem)', width: '22rem' }}
        >
          <div style={{ padding: '0.4rem 0.6rem' }}>
            <EditorText bold variant="primaryActive">
              Action Tray Slots (max {maxTrayItemCount})
            </EditorText>
          </div>
          <EditorDivider />
          {[...leftItems, ...rightItems].map((it) => (
            <div key={it.id} style={{ padding: '0.3rem 0.6rem' }}>
              <EditorCheckbox
                title={it.title}
                value={it.visibleInTray !== false}
                size={2.2}
                onChange={() => onToggleTrayItem?.(it.id)}
              />
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

/* ============================================================================
 * 40. editor.tool_rail — EditorToolRail
 * ========================================================================== */

export interface EditorToolRailItem {
  readonly id: string;
  readonly label: string;
  readonly icon: EditorIconIdentifier;
}

export function EditorToolRail({
  tools,
  selectedToolId,
  onSelectTool,
  onHoverChanged,
}: {
  readonly tools: readonly EditorToolRailItem[];
  readonly selectedToolId: string;
  readonly onSelectTool?: (id: string) => void;
  readonly onHoverChanged?: (hovered: boolean) => void;
}): React.ReactElement {
  return (
    <div
      className="ed-tool-rail"
      onMouseEnter={() => onHoverChanged?.(true)}
      onMouseLeave={() => onHoverChanged?.(false)}
    >
      {tools.map((tool) => {
        const selected = tool.id === selectedToolId;
        return (
          <button
            key={tool.id}
            type="button"
            title={tool.label}
            aria-label={tool.label}
            aria-pressed={selected}
            className={[
              'ed-tool-rail__item',
              selected ? 'ed-tool-rail__item--selected' : undefined,
            ]
              .filter(Boolean)
              .join(' ')}
            onClick={() => onSelectTool?.(tool.id)}
          >
            <EditorIcon
              icon={tool.icon}
              sizeOverride={2.2}
              imageState={selected ? 'active' : 'default'}
            />
          </button>
        );
      })}
    </div>
  );
}

/* ============================================================================
 * 41. editor.status_bar — EditorStatusBar & StatusBarItem
 * ========================================================================== */

export interface EditorStatusBarItemData {
  readonly id: string;
  readonly barAlignment: 'Left' | 'Right';
  readonly icon?: EditorIconIdentifier;
  readonly text: string;
  readonly tooltip?: string;
  readonly visible?: boolean;
}

export function EditorStatusBarItem({
  item,
}: {
  readonly item: EditorStatusBarItemData;
}): React.ReactElement | null {
  if (item.visible === false) return null;
  return (
    <div
      title={item.tooltip}
      style={{
        display: 'inline-flex',
        alignItems: 'center',
        gap: '0.5rem',
        whiteSpace: 'nowrap',
      }}
    >
      {item.icon && <EditorIcon icon={item.icon} sizeOverride={1.4} imageState="active" />}
      <EditorTextMarkup text={item.text} inline />
    </div>
  );
}

export function EditorStatusBar({
  items,
}: {
  readonly items: readonly EditorStatusBarItemData[];
}): React.ReactElement {
  const left = items.filter((i) => i.barAlignment === 'Left' && i.visible !== false);
  const right = items.filter((i) => i.barAlignment === 'Right' && i.visible !== false);

  return (
    <div className="ed-statusbar">
      <div style={{ display: 'flex', alignItems: 'center', gap: '1.2rem' }}>
        {left.map((item) => (
          <EditorStatusBarItem key={item.id} item={item} />
        ))}
      </div>
      <div style={{ display: 'flex', alignItems: 'center', gap: '1.2rem' }}>
        {right.map((item) => (
          <EditorStatusBarItem key={item.id} item={item} />
        ))}
      </div>
    </div>
  );
}

/* ============================================================================
 * 42. editor.hotbar — EditorHotbar, HotbarSlot & HotbarPanel
 * ========================================================================== */

export function EditorHotbarSlot({
  index,
  data,
  selected,
  disabled = false,
  onSelect,
}: {
  readonly index: number;
  readonly data?: EditorPaletteItemData;
  readonly selected: boolean;
  readonly disabled?: boolean;
  readonly onSelect?: () => void;
}): React.ReactElement {
  return (
    <button
      type="button"
      disabled={disabled}
      aria-pressed={selected}
      title={`Hotbar Slot ${index + 1}`}
      onClick={onSelect}
      className={[
        'ed-hotbar-slot',
        selected ? 'ed-hotbar-slot--selected' : undefined,
      ]
        .filter(Boolean)
        .join(' ')}
    >
      <span className="ed-hotbar-slot__index">{index + 1}</span>
      {data && <EditorPaletteItem data={data} size={3.4} />}
    </button>
  );
}

export function EditorHotbar({
  slots,
  selectedIndex = 0,
  maxSlotCount = 9,
  hideControlButtons = false,
  disabled = false,
  onSelectSlot,
  onPrevPalette,
  onNextPalette,
}: {
  readonly slots: readonly (EditorPaletteItemData | undefined)[];
  readonly selectedIndex?: number;
  readonly maxSlotCount?: number;
  readonly hideControlButtons?: boolean;
  readonly disabled?: boolean;
  readonly onSelectSlot?: (index: number) => void;
  readonly onPrevPalette?: () => void;
  readonly onNextPalette?: () => void;
}): React.ReactElement {
  const padded = Array.from({ length: maxSlotCount }, (_, i) => slots[i]);
  return (
    <div className="ed-hotbar">
      {!hideControlButtons && (
        <EditorIconButton
          icon="chevronLeftIconMedium"
          disabled={disabled}
          title="Previous palette"
          onClick={onPrevPalette}
        />
      )}
      {padded.map((data, idx) => (
        <EditorHotbarSlot
          key={idx}
          index={idx}
          data={data}
          selected={selectedIndex === idx}
          disabled={disabled}
          onSelect={() => onSelectSlot?.(idx)}
        />
      ))}
      {!hideControlButtons && (
        <EditorIconButton
          icon="chevronRightIconMedium"
          disabled={disabled}
          title="Next palette"
          onClick={onNextPalette}
        />
      )}
    </div>
  );
}

export function EditorHotbarPanel({
  paletteName,
  slots,
  selectedIndex,
  onSelectSlot,
  onPrevPalette,
  onNextPalette,
}: {
  readonly paletteName: string;
  readonly slots: readonly (EditorPaletteItemData | undefined)[];
  readonly selectedIndex: number;
  readonly onSelectSlot?: (index: number) => void;
  readonly onPrevPalette?: () => void;
  readonly onNextPalette?: () => void;
}): React.ReactElement {
  return (
    <div style={{ display: 'inline-flex', flexDirection: 'column', gap: '0.4rem' }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <EditorText bold variant="primaryActive">
          Palette: {paletteName}
        </EditorText>
        <EditorText
          variant="primaryMute"
          style={{ fontSize: 'calc(var(--editorFontSize) * 0.8)' }}
        >
          Slot {selectedIndex + 1} / 9
        </EditorText>
      </div>
      <EditorHotbar
        slots={slots}
        selectedIndex={selectedIndex}
        onSelectSlot={onSelectSlot}
        onPrevPalette={onPrevPalette}
        onNextPalette={onNextPalette}
      />
    </div>
  );
}

/* ============================================================================
 * 44. editor.panel_content_header — EditorPanelContentHeader
 * ========================================================================== */

export interface EditorPanelContentHeaderProps {
  readonly title: string;
  readonly icon?: EditorIconIdentifier;
  readonly infoTooltip?: string;
  readonly expanded?: boolean;
  readonly expandable?: boolean;
  readonly closable?: boolean;
  readonly canDock?: boolean;
  readonly docked?: boolean;
  readonly draggable?: boolean;
  readonly badgeText?: string;
  readonly noBorders?: boolean;
  readonly onToggleExpand?: () => void;
  readonly onToggleDock?: () => void;
  readonly onClose?: () => void;
  readonly onPointerDownDrag?: (e: React.PointerEvent<HTMLDivElement>) => void;
}

export function EditorPanelContentHeader({
  title,
  icon,
  infoTooltip,
  expanded = true,
  expandable = true,
  closable = true,
  canDock = true,
  docked = true,
  draggable = false,
  badgeText,
  noBorders = false,
  onToggleExpand,
  onToggleDock,
  onClose,
  onPointerDownDrag,
}: EditorPanelContentHeaderProps): React.ReactElement {
  return (
    <div
      className={['ed-panel-header', noBorders ? 'ed-panel-header--noborder' : undefined]
        .filter(Boolean)
        .join(' ')}
      style={draggable ? { cursor: 'grab' } : undefined}
      onPointerDown={onPointerDownDrag}
    >
      <div style={{ display: 'flex', alignItems: 'center', gap: '0.6rem', overflow: 'hidden', flex: 1 }}>
        {icon && <EditorIcon icon={icon} sizeOverride={1.8} imageState="active" />}
        <EditorText bold variant="primaryActive" style={{ overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
          {title}
        </EditorText>
        {infoTooltip && (
          <span title={infoTooltip} style={{ display: 'inline-flex' }}>
            <EditorIcon icon="informationIconMedium" iconSize="Medium" imageState="mute" />
          </span>
        )}
        {badgeText && <span className="ed-badge-pill">{badgeText}</span>}
      </div>

      <div
        style={{ display: 'flex', alignItems: 'center', gap: '0.2rem' }}
        onPointerDown={(e) => e.stopPropagation()}
      >
        {canDock && (
          <EditorIconButton
            icon={docked ? 'minimizeDrawerIconMedium' : 'restoreMinimizedIconMedium'}
            variant="mute"
            sizeOverride={1.2}
            title={docked ? 'Undock panel' : 'Dock panel'}
            onClick={onToggleDock}
          />
        )}
        {expandable && (
          <EditorIconButton
            icon={expanded ? 'minimizeIconMedium' : 'chevronDownIconMedium'}
            variant="mute"
            sizeOverride={1.2}
            title={expanded ? 'Collapse' : 'Expand'}
            onClick={onToggleExpand}
          />
        )}
        {closable && (
          <EditorIconButton
            icon="closeIconMedium"
            variant="mute"
            sizeOverride={1.2}
            title="Close panel"
            onClick={onClose}
          />
        )}
      </div>
    </div>
  );
}

/* ============================================================================
 * 43. editor.drawer_and_split_layout — EditorDrawer & EditorSplitLayout
 * ========================================================================== */

export interface EditorDrawerProps {
  readonly id: string;
  readonly title: string;
  readonly side?: 'left' | 'right' | 'bottom';
  readonly defaultSizePx?: number;
  readonly minSizePx?: number;
  readonly maxSizePx?: number;
  readonly collapsed?: boolean;
  readonly locked?: boolean;
  readonly hidden?: boolean;
  readonly disableClosing?: boolean;
  readonly disableExpandCollapse?: boolean;
  readonly disableLocking?: boolean;
  readonly onCollapsedChange?: (collapsed: boolean) => void;
  readonly onLockedChange?: (locked: boolean) => void;
  readonly children: React.ReactNode;
}

export function EditorDrawer({
  id,
  title,
  side = 'left',
  defaultSizePx = 220,
  minSizePx = 120,
  maxSizePx = 380,
  collapsed = false,
  locked = true,
  hidden = false,
  disableExpandCollapse = false,
  disableLocking = false,
  onCollapsedChange,
  onLockedChange,
  children,
}: EditorDrawerProps): React.ReactElement | null {
  const [sizePx, setSizePx] = useState(defaultSizePx);
  const [hoveredExpand, setHoveredExpand] = useState(false);
  const dragRef = useRef<{ start: number; initial: number } | null>(null);

  const isHorizontal = side === 'left' || side === 'right';
  const effectiveCollapsed = collapsed && !hoveredExpand;

  useEffect(() => {
    const onMove = (e: PointerEvent): void => {
      if (!dragRef.current) return;
      const delta = isHorizontal
        ? side === 'left'
          ? e.clientX - dragRef.current.start
          : dragRef.current.start - e.clientX
        : dragRef.current.start - e.clientY;
      setSizePx(Math.max(minSizePx, Math.min(maxSizePx, dragRef.current.initial + delta)));
    };
    const onUp = (): void => {
      dragRef.current = null;
    };
    window.addEventListener('pointermove', onMove);
    window.addEventListener('pointerup', onUp);
    return () => {
      window.removeEventListener('pointermove', onMove);
      window.removeEventListener('pointerup', onUp);
    };
  }, [isHorizontal, side, minSizePx, maxSizePx]);

  if (hidden) return null;

  return (
    <div
      data-drawer-id={id}
      onMouseEnter={() => {
        if (!locked && collapsed) setHoveredExpand(true);
      }}
      onMouseLeave={() => setHoveredExpand(false)}
      style={{
        display: 'flex',
        flexDirection: isHorizontal ? (side === 'right' ? 'row-reverse' : 'row') : 'column-reverse',
        width: isHorizontal ? (effectiveCollapsed ? '3.4rem' : `${sizePx}px`) : '100%',
        height: isHorizontal ? '100%' : effectiveCollapsed ? '3.2rem' : `${sizePx}px`,
        backgroundColor: 'var(--panelBackground)',
        border: '0.2rem solid var(--panelBorder)',
        flexShrink: 0,
        position: 'relative',
      }}
    >
      <div style={{ flex: 1, display: 'flex', flexDirection: 'column', overflow: 'hidden' }}>
        <div
          style={{
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'space-between',
            padding: '0.3rem 0.5rem',
            backgroundColor: 'var(--headerBackground)',
            borderBottom: '0.2rem solid var(--panelBorder)',
            gap: '0.4rem',
          }}
        >
          {!effectiveCollapsed && (
            <EditorText bold variant="primaryActive" style={{ overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
              {title}
            </EditorText>
          )}
          <div style={{ display: 'flex', gap: '0.2rem' }}>
            {!disableLocking && !effectiveCollapsed && (
              <EditorIconButton
                icon={locked ? 'lockLockedIconMedium' : 'lockUnlockedIconMedium'}
                variant="mute"
                sizeOverride={1.2}
                title={locked ? 'Unlock auto-hover drawer' : 'Lock drawer'}
                onClick={() => onLockedChange?.(!locked)}
              />
            )}
            {!disableExpandCollapse && (
              <EditorIconButton
                icon={effectiveCollapsed ? 'chevronRightIconMedium' : 'chevronLeftIconMedium'}
                variant="mute"
                sizeOverride={1.2}
                title={effectiveCollapsed ? 'Expand drawer' : 'Collapse drawer'}
                onClick={() => onCollapsedChange?.(!collapsed)}
              />
            )}
          </div>
        </div>
        {!effectiveCollapsed && (
          <div style={{ flex: 1, overflow: 'auto', padding: '0.6rem' }}>{children}</div>
        )}
      </div>

      {/* Drag Resize Handle */}
      {!effectiveCollapsed && (
        <div
          title="Drag to resize"
          onPointerDown={(e) => {
            dragRef.current = {
              start: isHorizontal ? e.clientX : e.clientY,
              initial: sizePx,
            };
          }}
          style={{
            width: isHorizontal ? '0.6rem' : '100%',
            height: isHorizontal ? '100%' : '0.6rem',
            cursor: isHorizontal ? 'ew-resize' : 'ns-resize',
            backgroundColor: 'var(--panelBorder)',
            flexShrink: 0,
          }}
        />
      )}
    </div>
  );
}

export function EditorSplitLayout({
  direction = 'Horizontal',
  reverse = false,
  children,
  style,
}: {
  readonly direction?: 'Horizontal' | 'Vertical';
  readonly reverse?: boolean;
  readonly children: React.ReactNode;
  readonly style?: React.CSSProperties;
}): React.ReactElement {
  const flexDirection =
    direction === 'Horizontal'
      ? reverse
        ? 'row-reverse'
        : 'row'
      : reverse
        ? 'column-reverse'
        : 'column';

  return (
    <div
      style={{
        display: 'flex',
        flexDirection,
        width: '100%',
        height: '100%',
        overflow: 'hidden',
        ...style,
      }}
    >
      {children}
    </div>
  );
}

/* ============================================================================
 * 45. editor.window_panel — EditorWindowPanel (Floating Resizable Window)
 * ========================================================================== */

export interface EditorWindowPanelProps {
  readonly title: string;
  readonly windowId?: string;
  readonly defaultWidth?: number;
  readonly defaultHeight?: number;
  readonly resizable?: boolean;
  readonly active?: boolean;
  readonly hideCloseButton?: boolean;
  readonly hideExpandCollapseButton?: boolean;
  readonly onClose?: () => void;
  readonly onFocus?: () => void;
  readonly children: React.ReactNode;
}

export function EditorWindowPanel({
  title,
  windowId,
  defaultWidth = 300,
  defaultHeight = 180,
  resizable = true,
  active = true,
  hideCloseButton = false,
  hideExpandCollapseButton = false,
  onClose,
  onFocus,
  children,
}: EditorWindowPanelProps): React.ReactElement {
  const [pos, setPos] = useState({ x: 16, y: 12 });
  const [size, setSize] = useState({ w: defaultWidth, h: defaultHeight });
  const [expanded, setExpanded] = useState(true);
  const dragMode = useRef<
    | { type: 'move'; sx: number; sy: number; ox: number; oy: number }
    | { type: 'resize'; sx: number; sy: number; ow: number; oh: number }
    | null
  >(null);

  useEffect(() => {
    const onMove = (e: PointerEvent): void => {
      const m = dragMode.current;
      if (!m) return;
      if (m.type === 'move') {
        setPos({
          x: Math.max(0, m.ox + (e.clientX - m.sx)),
          y: Math.max(0, m.oy + (e.clientY - m.sy)),
        });
      } else {
        setSize({
          w: Math.max(180, m.ow + (e.clientX - m.sx)),
          h: Math.max(96, m.oh + (e.clientY - m.sy)),
        });
      }
    };
    const onUp = (): void => {
      dragMode.current = null;
    };
    window.addEventListener('pointermove', onMove);
    window.addEventListener('pointerup', onUp);
    return () => {
      window.removeEventListener('pointermove', onMove);
      window.removeEventListener('pointerup', onUp);
    };
  }, []);

  return (
    <div
      data-window-id={windowId}
      onMouseDown={onFocus}
      className={['ed-window-panel', active ? 'ed-window-panel--active' : undefined]
        .filter(Boolean)
        .join(' ')}
      style={{
        position: 'absolute',
        left: `${pos.x}px`,
        top: `${pos.y}px`,
        width: `${size.w}px`,
        height: expanded ? `${size.h}px` : 'auto',
        zIndex: active ? 25 : 15,
      }}
    >
      <EditorPanelContentHeader
        title={title}
        icon="moveIcon"
        draggable
        expanded={expanded}
        expandable={!hideExpandCollapseButton}
        closable={!hideCloseButton}
        canDock={false}
        onToggleExpand={() => setExpanded((v) => !v)}
        onClose={onClose}
        onPointerDownDrag={(e) => {
          dragMode.current = {
            type: 'move',
            sx: e.clientX,
            sy: e.clientY,
            ox: pos.x,
            oy: pos.y,
          };
        }}
      />
      {expanded && (
        <div style={{ flex: 1, overflow: 'auto', padding: '0.8rem' }}>{children}</div>
      )}
      {resizable && expanded && (
        <div
          title="Drag corner to resize"
          onPointerDown={(e) => {
            e.stopPropagation();
            dragMode.current = {
              type: 'resize',
              sx: e.clientX,
              sy: e.clientY,
              ow: size.w,
              oh: size.h,
            };
          }}
          style={{
            position: 'absolute',
            right: 0,
            bottom: 0,
            width: '1.4rem',
            height: '1.4rem',
            cursor: 'nwse-resize',
            display: 'flex',
            alignItems: 'flex-end',
            justifyContent: 'flex-end',
            padding: '0.1rem',
          }}
        >
          <EditorIcon icon="caretDownRightIconSmall" iconSize="Small" imageState="mute" />
        </div>
      )}
    </div>
  );
}

/* ============================================================================
 * 46. editor.tab_container — EditorTabContainer & EditorTab
 * ========================================================================== */

export interface EditorTabItem {
  readonly id: string;
  readonly label: string;
  readonly icon?: EditorIconIdentifier;
  readonly disabled?: boolean;
  readonly content: React.ReactNode;
}

export function EditorTabContainer({
  tabs,
  selectedTab,
  onSelectTab,
  shrinkable = false,
  scrollToChangePages = true,
  onMenuClick,
}: {
  readonly tabs: readonly EditorTabItem[];
  readonly selectedTab: string;
  readonly onSelectTab?: (id: string) => void;
  readonly shrinkable?: boolean;
  readonly scrollToChangePages?: boolean;
  readonly onMenuClick?: () => void;
}): React.ReactElement {
  const activeTab = tabs.find((t) => t.id === selectedTab) ?? tabs[0];

  return (
    <div style={{ display: 'flex', flexDirection: 'column', width: '100%', border: '0.2rem solid var(--panelBorder)' }}>
      <div
        className="ed-tab-bar"
        role="tablist"
        onWheel={(e) => {
          if (!scrollToChangePages || tabs.length <= 1) return;
          const idx = tabs.findIndex((t) => t.id === activeTab?.id);
          const next = e.deltaY > 0 ? Math.min(tabs.length - 1, idx + 1) : Math.max(0, idx - 1);
          if (!tabs[next]?.disabled) onSelectTab?.(tabs[next].id);
        }}
      >
        {tabs.map((tab) => {
          const isSelected = tab.id === activeTab?.id;
          return (
            <button
              key={tab.id}
              type="button"
              role="tab"
              aria-selected={isSelected}
              disabled={tab.disabled}
              onClick={() => onSelectTab?.(tab.id)}
              className={[
                'ed-tab',
                shrinkable ? 'ed-tab--shrinkable' : undefined,
                isSelected ? 'ed-tab--selected' : undefined,
              ]
                .filter(Boolean)
                .join(' ')}
            >
              {tab.icon && (
                <EditorIcon
                  icon={tab.icon}
                  sizeOverride={1.6}
                  imageState={tab.disabled ? 'disabled' : isSelected ? 'active' : 'default'}
                />
              )}
              <span style={{ overflow: 'hidden', textOverflow: 'ellipsis' }}>{tab.label}</span>
            </button>
          );
        })}
        {onMenuClick && (
          <div style={{ marginLeft: 'auto', display: 'flex', alignItems: 'center', padding: '0 0.2rem' }}>
            <EditorIconButton
              icon="optionsHorizontalIconMedium"
              variant="mute"
              title="Tab overflow menu"
              onClick={onMenuClick}
            />
          </div>
        )}
      </div>
      <div style={{ padding: '0.8rem', backgroundColor: 'var(--panelBackground)' }}>
        {activeTab?.content}
      </div>
    </div>
  );
}

/* ============================================================================
 * 47. editor.expander — EditorExpander (Collapsible SubPane Section)
 * ========================================================================== */

export interface EditorExpanderProps {
  readonly title: string;
  readonly children: React.ReactNode;
  readonly expanded?: boolean;
  readonly defaultExpanded?: boolean;
  readonly disabled?: boolean;
  readonly icon?: EditorIconIdentifier;
  readonly infoTooltip?: string;
  readonly hasCheckbox?: boolean;
  readonly checkboxValue?: boolean;
  readonly onCheckboxChange?: (next: boolean) => void;
  readonly headerContent?: React.ReactNode;
  readonly variant?: 'primary' | 'secondary';
  readonly chevronAlignment?: 'left' | 'right';
  readonly onExpandedOrCollapsed?: (expanded: boolean) => void;
}

export function EditorExpander({
  title,
  children,
  expanded: controlledExpanded,
  defaultExpanded = true,
  disabled = false,
  icon,
  infoTooltip,
  hasCheckbox = false,
  checkboxValue = true,
  onCheckboxChange,
  headerContent,
  variant = 'primary',
  chevronAlignment = 'right',
  onExpandedOrCollapsed,
}: EditorExpanderProps): React.ReactElement {
  const [internalExpanded, setInternalExpanded] = useState(defaultExpanded);
  const isExpanded = controlledExpanded !== undefined ? controlledExpanded : internalExpanded;

  const toggle = (): void => {
    if (disabled) return;
    const next = !isExpanded;
    setInternalExpanded(next);
    onExpandedOrCollapsed?.(next);
  };

  const chevron = (
    <EditorIcon
      icon={isExpanded ? 'chevronDownIconMedium' : 'chevronRightIconMedium'}
      iconSize="Medium"
      variant={variant === 'secondary' ? 'secondary' : 'primary'}
      imageState={disabled ? 'disabled' : 'active'}
    />
  );

  return (
    <div className="ed-expander">
      <div
        role="button"
        tabIndex={disabled ? -1 : 0}
        aria-expanded={isExpanded}
        onClick={toggle}
        onKeyDown={(e) => {
          if (e.key === 'Enter' || e.key === ' ') {
            e.preventDefault();
            toggle();
          }
        }}
        className={`ed-expander-header ed-expander-header--${variant}`}
        style={disabled ? { opacity: 0.6, cursor: 'not-allowed' } : undefined}
      >
        {chevronAlignment === 'left' && chevron}
        {hasCheckbox && (
          <span onClick={(e) => e.stopPropagation()}>
            <EditorCheckbox
              value={checkboxValue}
              disabled={disabled}
              size={2.2}
              hideLabel
              onChange={onCheckboxChange}
            />
          </span>
        )}
        {icon && (
          <EditorIcon
            icon={icon}
            sizeOverride={1.6}
            variant={variant === 'secondary' ? 'secondary' : 'primary'}
            imageState={disabled ? 'disabled' : 'active'}
          />
        )}
        <span style={{ flex: 1, fontWeight: 700 }}>{title}</span>
        {infoTooltip && (
          <span title={infoTooltip} style={{ display: 'inline-flex' }}>
            <EditorIcon icon="informationIconMedium" iconSize="Medium" imageState="mute" />
          </span>
        )}
        {headerContent && <span onClick={(e) => e.stopPropagation()}>{headerContent}</span>}
        {chevronAlignment === 'right' && chevron}
      </div>
      {isExpanded && <div className="ed-expander-body">{children}</div>}
    </div>
  );
}

/* ============================================================================
 * 48. editor.remote_pane — EditorRemotePane (All 30+ editorUI:* Dispatcher)
 * ========================================================================== */

export type EditorRemotePaneVariant =
  | 'Root'
  | 'Sub'
  | 'SubPaneHeader'
  | 'ProxyPane'
  | 'ModalOverlay'
  | 'ModalControl'
  | 'ModalDialog'
  | 'List'
  | 'CollectionTreeFolder'
  | 'ListViewControl'
  | 'Introduction'
  | 'TimelinePlayer';

export type EditorPropertyItemType =
  | 'editorUI:Button'
  | 'editorUI:ButtonPane'
  | 'editorUI:Boolean'
  | 'editorUI:String'
  | 'editorUI:Number'
  | 'editorUI:Vector2'
  | 'editorUI:Vector3'
  | 'editorUI:Dropdown'
  | 'editorUI:ComboBox'
  | 'editorUI:ColorPicker'
  | 'editorUI:TagContainer'
  | 'editorUI:BlockList'
  | 'editorUI:BlockTable'
  | 'editorUI:Divider'
  | 'editorUI:Link'
  | 'editorUI:ToggleGroup'
  | 'editorUI:ProgressIndicator'
  | 'editorUI:Text'
  | 'editorUI:Image'
  | 'editorUI:DataTable'
  | 'editorUI:CollectionTree'
  | 'editorUI:ListPane'
  | 'editorUI:ColorTimeline'
  | 'editorUI:NumberTimeline'
  | 'editorUI:Vector3Timeline'
  | 'editorUI:TimelinePlayer'
  | 'editorUI:Minimap'
  | 'editorUI:Menu'
  | 'editorUI:SubPane'
  | 'editorUI:ProxyPane';

export interface EditorRemotePropertySpec {
  readonly id: string;
  readonly type: EditorPropertyItemType;
  readonly title?: string;
  readonly props?: Readonly<Record<string, unknown>>;
}

export interface EditorRemotePaneData {
  readonly id: string;
  readonly title: string;
  readonly variant?: EditorRemotePaneVariant;
  readonly icon?: EditorIconIdentifier;
  readonly items: readonly EditorRemotePropertySpec[];
}

export function EditorRemotePane({
  data,
  proxyFactory,
  loading = false,
}: {
  readonly data: EditorRemotePaneData;
  readonly proxyFactory?: Readonly<Record<string, React.ReactNode>>;
  readonly loading?: boolean;
}): React.ReactElement {
  const [bools, setBools] = useState<Record<string, boolean>>({});
  const [strings, setStrings] = useState<Record<string, string>>({});
  const [nums, setNums] = useState<Record<string, number>>({});

  const renderItem = (item: EditorRemotePropertySpec): React.ReactNode => {
    const title = item.title ?? item.type.replace('editorUI:', '');
    switch (item.type) {
      case 'editorUI:Button':
        return <EditorButton key={item.id}>{title}</EditorButton>;
      case 'editorUI:ButtonPane':
        return (
          <EditorButtonPane
            key={item.id}
            items={[
              { id: 'a', label: 'Apply', variant: 'confirmation' },
              { id: 'b', label: 'Reset', variant: 'secondary' },
            ]}
          />
        );
      case 'editorUI:Boolean':
        return (
          <EditorBooleanProperty
            key={item.id}
            title={title}
            variant={item.props?.variant === 'ToggleSwitch' ? 'ToggleSwitch' : 'Checkbox'}
            value={bools[item.id] ?? Boolean(item.props?.value ?? true)}
            onChange={(v) => setBools((p) => ({ ...p, [item.id]: v }))}
          />
        );
      case 'editorUI:String':
        return (
          <EditorTextField
            key={item.id}
            title={title}
            value={strings[item.id] ?? String(item.props?.value ?? 'minecraft:oak_planks')}
            onChange={(v) => setStrings((p) => ({ ...p, [item.id]: v }))}
          />
        );
      case 'editorUI:Number':
        return (
          <EditorNumberInput
            key={item.id}
            title={title}
            value={nums[item.id] ?? Number(item.props?.value ?? 16)}
            min={0}
            max={64}
            isInteger
            onChange={(v) => setNums((p) => ({ ...p, [item.id]: v }))}
          />
        );
      case 'editorUI:Vector2':
        return (
          <EditorVector2Input key={item.id} label={title} value={{ x: 8, y: 8, z: 0 }} />
        );
      case 'editorUI:Vector3':
        return (
          <EditorVector3Input key={item.id} label={title} value={{ x: 12, y: 64, z: -8 }} />
        );
      case 'editorUI:Dropdown':
        return (
          <EditorDropdown
            key={item.id}
            title={title}
            value="sphere"
            options={[
              { value: 'sphere', label: 'Sphere' },
              { value: 'cube', label: 'Cube' },
              { value: 'cylinder', label: 'Cylinder' },
            ]}
          />
        );
      case 'editorUI:ComboBox':
        return (
          <EditorComboBox
            key={item.id}
            title={title}
            dataType="Block"
            value="minecraft:stone"
            entries={[
              { value: 'minecraft:stone', label: 'Stone' },
              { value: 'minecraft:grass_block', label: 'Grass Block' },
            ]}
          />
        );
      case 'editorUI:ColorPicker':
        return (
          <EditorColorPicker
            key={item.id}
            title={title}
            value={{ red: 0.24, green: 0.52, blue: 0.15, alpha: 1 }}
          />
        );
      case 'editorUI:TagContainer':
        return (
          <EditorTagContainer
            key={item.id}
            title={title}
            tags={['terrain', 'brush']}
            tagsPool={['structure', 'decor']}
          />
        );
      case 'editorUI:BlockList':
        return (
          <EditorBlockList
            key={item.id}
            title={title}
            blockList={[{ blockId: 'minecraft:stone', weight: 70 }]}
          />
        );
      case 'editorUI:BlockTable':
        return (
          <EditorBlockTable
            key={item.id}
            numOfItems={5}
            blocks={['minecraft:grass_block', 'minecraft:stone', 'minecraft:oak_planks']}
          />
        );
      case 'editorUI:Divider':
        return <EditorDivider key={item.id} />;
      case 'editorUI:Link':
        return <EditorLink key={item.id} text={title} link="https://learn.microsoft.com" />;
      case 'editorUI:ToggleGroup':
        return (
          <EditorToggleContainer
            key={item.id}
            title={title}
            value="paint"
            onChange={() => undefined}
            items={[
              { id: 'paint', label: 'Paint', icon: 'brushIcon' },
              { id: 'fill', label: 'Fill', icon: 'fillIcon' },
            ]}
          />
        );
      case 'editorUI:ProgressIndicator':
        return <EditorProgressIndicator key={item.id} title={title} progressValue={0.68} />;
      case 'editorUI:Text':
        return <EditorPropertyText key={item.id} value={title} border />;
      case 'editorUI:Image':
        return <EditorPropertyImage key={item.id} value="minecraft:diamond_block" />;
      case 'editorUI:DataTable':
        return (
          <EditorDataTable
            key={item.id}
            headers={['Property', 'Value']}
            entries={[{ id: 'r1', cells: ['Volume', '4,096 blocks'] }]}
          />
        );
      case 'editorUI:CollectionTree':
        return (
          <EditorCollectionTree
            key={item.id}
            folders={[
              { id: 'f1', label: 'Scene', entries: [{ id: 'e1', label: 'Spawn Area' }] },
            ]}
          />
        );
      case 'editorUI:ListPane':
        return (
          <EditorListPane
            key={item.id}
            columnCount={2}
            items={[
              { id: 'lp1', label: 'Brush', variant: 'Text' },
              { id: 'lp2', label: 'Mask', variant: 'Bool', checked: true },
            ]}
          />
        );
      case 'editorUI:ColorTimeline':
        return (
          <EditorColorTimeline
            key={item.id}
            nodes={[
              { id: 'c0', time: 0, color: { red: 0.9, green: 0.2, blue: 0.2, alpha: 1 } },
              { id: 'c1', time: 1, color: { red: 0.2, green: 0.5, blue: 0.9, alpha: 1 } },
            ]}
          />
        );
      case 'editorUI:NumberTimeline':
        return (
          <EditorNumberTimeline
            key={item.id}
            nodes={[
              { id: 'n0', x: 0, y: 0.2 },
              { id: 'n1', x: 1, y: 0.85 },
            ]}
          />
        );
      case 'editorUI:Vector3Timeline':
        return (
          <EditorVector3Timeline
            key={item.id}
            xNodes={[{ id: 'x0', x: 0, y: 0.2 }, { id: 'x1', x: 1, y: 0.8 }]}
            yNodes={[{ id: 'y0', x: 0, y: 0.5 }, { id: 'y1', x: 1, y: 0.6 }]}
            zNodes={[{ id: 'z0', x: 0, y: 0.8 }, { id: 'z1', x: 1, y: 0.3 }]}
          />
        );
      case 'editorUI:TimelinePlayer':
        return (
          <EditorTimelinePlayer
            key={item.id}
            duration={10}
            time={2.5}
            isPlaying={false}
            groups={[{ id: 'g1', label: 'Camera' }]}
            selectedGroupId="g1"
            entries={[
              { id: 't1', label: 'Pos', groupId: 'g1', keyframes: [{ id: 'k1', time: 2 }, { id: 'k2', time: 7 }] },
            ]}
          />
        );
      case 'editorUI:Minimap':
        return <EditorMinimap key={item.id} sizeRem={14} />;
      case 'editorUI:Menu':
        return <EditorMenu key={item.id} items={[{ id: 'm1', label: 'Action 1' }]} />;
      case 'editorUI:SubPane':
        return (
          <EditorExpander key={item.id} title={title} defaultExpanded>
            <EditorText variant="primaryDefault">Nested SubPane content</EditorText>
          </EditorExpander>
        );
      case 'editorUI:ProxyPane':
        return (
          <div key={item.id}>
            {proxyFactory?.[item.id] ?? (
              <EditorText variant="primaryMute">ProxyPane: {title}</EditorText>
            )}
          </div>
        );
    }
  };

  return (
    <div
      data-testid="active-tool-pane"
      style={{
        display: 'flex',
        flexDirection: 'column',
        backgroundColor: 'var(--panelBackground)',
        border: '0.2rem solid var(--panelBorder)',
        width: '100%',
      }}
    >
      <EditorPanelContentHeader
        title={`${data.title}${data.variant ? ` [${data.variant}]` : ''}`}
        icon={data.icon ?? 'brushIcon'}
        closable={false}
        canDock={false}
      />
      <div style={{ padding: '0.8rem', display: 'flex', flexDirection: 'column', gap: '0.8rem' }}>
        {loading ? (
          <EditorProgressIndicator variant="Spinner" title="Loading remote pane..." />
        ) : (
          data.items.map(renderItem)
        )}
      </div>
    </div>
  );
}

/* ============================================================================
 * 49. editor.modal — EditorModal, ErrorModal, ConflictMessagesPopup, UpdateInfo
 * ========================================================================== */

export interface EditorModalProps {
  readonly title: string;
  readonly children: React.ReactNode;
  readonly open?: boolean;
  readonly maxWidth?: number;
  readonly variant?: 'default' | 'overlay';
  readonly showCloseButton?: boolean;
  readonly titleAlignment?: 'left' | 'center' | 'right';
  readonly stopClosingOnEscape?: boolean;
  readonly showViewportRect?: boolean;
  readonly footer?: React.ReactNode;
  readonly onCloseAction?: () => void;
}

export function EditorModal({
  title,
  children,
  open = true,
  maxWidth = 44,
  variant = 'default',
  showCloseButton = true,
  titleAlignment = 'left',
  stopClosingOnEscape = false,
  showViewportRect = false,
  footer,
  onCloseAction,
}: EditorModalProps): React.ReactElement | null {
  useEffect(() => {
    if (!open || stopClosingOnEscape || !onCloseAction) return;
    const onKey = (e: KeyboardEvent): void => {
      if (e.key === 'Escape') onCloseAction();
    };
    window.addEventListener('keydown', onKey);
    return () => window.removeEventListener('keydown', onKey);
  }, [open, stopClosingOnEscape, onCloseAction]);

  if (!open) return null;

  const justify =
    titleAlignment === 'center'
      ? 'center'
      : titleAlignment === 'right'
        ? 'flex-end'
        : 'flex-start';

  return (
    <div
      className="ed-modal-card"
      role="dialog"
      aria-label={title}
      style={{
        width: `${maxWidth}rem`,
        borderColor: showViewportRect ? 'var(--viewportOutline)' : undefined,
      }}
    >
      <div
        className={[
          'ed-modal-title',
          variant === 'overlay' ? 'ed-modal-title--overlay' : undefined,
        ]
          .filter(Boolean)
          .join(' ')}
      >
        <div style={{ flex: 1, display: 'flex', justifyContent: justify }}>
          <EditorText bold variant="primaryActive">
            {title}
          </EditorText>
        </div>
        {showCloseButton && (
          <EditorIconButton icon="closeIconMedium" title="Close" onClick={onCloseAction} />
        )}
      </div>
      <div style={{ padding: '1rem', display: 'flex', flexDirection: 'column', gap: '0.8rem' }}>
        {children}
      </div>
      {footer && (
        <div
          style={{
            display: 'flex',
            justifyContent: 'flex-end',
            gap: '0.6rem',
            padding: '0.8rem 1rem',
            borderTop: '0.2rem solid var(--panelBorder)',
            backgroundColor: 'var(--primaryBackground4)',
          }}
        >
          {footer}
        </div>
      )}
    </div>
  );
}

export function EditorErrorModal({
  title = 'Operation Failed',
  message,
  onClose,
}: {
  readonly title?: string;
  readonly message: string;
  readonly onClose?: () => void;
}): React.ReactElement {
  return (
    <EditorModal
      title={title}
      onCloseAction={onClose}
      footer={
        <EditorButton variant="destructive" onClick={onClose}>
          Dismiss
        </EditorButton>
      }
    >
      <div style={{ display: 'flex', alignItems: 'center', gap: '0.8rem' }}>
        <EditorIcon icon="errorIcon" sizeOverride={2.4} maskColor="var(--error)" />
        <EditorText variant="primaryActive">{message}</EditorText>
      </div>
    </EditorModal>
  );
}

export function EditorConflictMessagesPopup({
  conflicts,
  onResolve,
}: {
  readonly conflicts: readonly string[];
  readonly onResolve?: () => void;
}): React.ReactElement {
  return (
    <div
      className="ed-modal-card"
      style={{
        width: '36rem',
        borderColor: 'var(--warning)',
        animation: 'ecc5f31ab6aafc30e992 180ms ease-out both',
      }}
    >
      <div className="ed-modal-title">
        <EditorIcon icon="warningIcon" sizeOverride={1.8} maskColor="var(--warning)" />
        <EditorText bold variant="primaryActive" style={{ flex: 1 }}>
          Keybinding Conflicts ({conflicts.length})
        </EditorText>
      </div>
      <div style={{ padding: '0.8rem', display: 'flex', flexDirection: 'column', gap: '0.4rem' }}>
        {conflicts.map((c, i) => (
          <EditorText key={i} variant="primaryDefault">
            • {c}
          </EditorText>
        ))}
        <div style={{ display: 'flex', justifyContent: 'flex-end', marginTop: '0.4rem' }}>
          <EditorButton variant="confirmation" height={3} onClick={onResolve}>
            Resolve
          </EditorButton>
        </div>
      </div>
    </div>
  );
}

/* ============================================================================
 * 50. editor.tooltip — EditorTooltip (12-Direction Anchored Tooltip)
 * ========================================================================== */

export type EditorTooltipPosition =
  | 'Top'
  | 'TopStart'
  | 'TopEnd'
  | 'RightStart'
  | 'Right'
  | 'RightEnd'
  | 'Bottom'
  | 'BottomStart'
  | 'BottomEnd'
  | 'LeftStart'
  | 'Left'
  | 'LeftEnd';

export const EDITOR_TOOLTIP_POSITIONS: readonly EditorTooltipPosition[] = [
  'Top',
  'TopStart',
  'TopEnd',
  'RightStart',
  'Right',
  'RightEnd',
  'Bottom',
  'BottomStart',
  'BottomEnd',
  'LeftStart',
  'Left',
  'LeftEnd',
];

function getTooltipAnchorStyle(pos: EditorTooltipPosition): React.CSSProperties {
  switch (pos) {
    case 'Top':
      return { bottom: 'calc(100% + 0.6rem)', left: '50%', transform: 'translateX(-50%)' };
    case 'TopStart':
      return { bottom: 'calc(100% + 0.6rem)', left: 0 };
    case 'TopEnd':
      return { bottom: 'calc(100% + 0.6rem)', right: 0 };
    case 'Bottom':
      return { top: 'calc(100% + 0.6rem)', left: '50%', transform: 'translateX(-50%)' };
    case 'BottomStart':
      return { top: 'calc(100% + 0.6rem)', left: 0 };
    case 'BottomEnd':
      return { top: 'calc(100% + 0.6rem)', right: 0 };
    case 'Right':
      return { left: 'calc(100% + 0.6rem)', top: '50%', transform: 'translateY(-50%)' };
    case 'RightStart':
      return { left: 'calc(100% + 0.6rem)', top: 0 };
    case 'RightEnd':
      return { left: 'calc(100% + 0.6rem)', bottom: 0 };
    case 'Left':
      return { right: 'calc(100% + 0.6rem)', top: '50%', transform: 'translateY(-50%)' };
    case 'LeftStart':
      return { right: 'calc(100% + 0.6rem)', top: 0 };
    case 'LeftEnd':
      return { right: 'calc(100% + 0.6rem)', bottom: 0 };
  }
}

export interface EditorTooltipProps {
  readonly title: string;
  readonly description?: string;
  readonly shortcut?: string;
  readonly image?: string;
  readonly position?: EditorTooltipPosition;
  readonly interactive?: boolean;
  readonly forceVisible?: boolean;
  readonly children: React.ReactNode;
}

export function EditorTooltip({
  title,
  description,
  shortcut,
  image,
  position = 'Top',
  interactive = false,
  forceVisible = false,
  children,
}: EditorTooltipProps): React.ReactElement {
  const [hovered, setHovered] = useState(false);
  const visible = forceVisible || hovered;

  return (
    <span
      style={{ position: 'relative', display: 'inline-flex' }}
      onMouseEnter={() => setHovered(true)}
      onMouseLeave={() => setHovered(false)}
    >
      {children}
      {visible && (
        <div
          role="tooltip"
          className="ed-tooltip"
          style={{
            ...getTooltipAnchorStyle(position),
            pointerEvents: interactive ? 'auto' : 'none',
          }}
        >
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: '0.6rem' }}>
            <EditorText bold variant="primaryActive">
              {title}
            </EditorText>
            {shortcut && <EditorKeycapBadge label={shortcut} />}
          </div>
          {description && (
            <EditorText
              variant="primaryDefault"
              style={{ fontSize: 'calc(var(--editorFontSize) * 0.85)', marginTop: '0.3rem' }}
            >
              {description}
            </EditorText>
          )}
          {image && (
            <div style={{ marginTop: '0.4rem' }}>
              <EditorDataImage value={image} type="Block" size={4} hasBorder />
            </div>
          )}
        </div>
      )}
    </span>
  );
}

/* ============================================================================
 * 51. editor.toast — EditorToast (Notification Banner)
 * ========================================================================== */

export type EditorToastLevel = 'Info' | 'Warning' | 'Error' | 'Debug';

export interface EditorToastNotification {
  readonly message: string;
  readonly subMessage?: string;
  readonly count?: number;
  readonly logLevel: EditorToastLevel;
}

export function EditorToast({
  toastNotification,
  exiting = false,
}: {
  readonly toastNotification: EditorToastNotification;
  readonly exiting?: boolean;
}): React.ReactElement {
  const { message, subMessage, count = 1, logLevel } = toastNotification;
  const icon: EditorIconIdentifier =
    logLevel === 'Error'
      ? 'errorIcon'
      : logLevel === 'Warning'
        ? 'warningIcon'
        : logLevel === 'Debug'
          ? 'debugIcon'
          : 'informationIcon';
  const color =
    logLevel === 'Error'
      ? 'var(--error)'
      : logLevel === 'Warning'
        ? 'var(--warning)'
        : logLevel === 'Debug'
          ? 'var(--primaryMute)'
          : 'var(--info1)';

  return (
    <div
      role="status"
      className={[
        'ed-toast',
        `ed-toast--${logLevel}`,
        exiting ? 'ed-toast--exiting' : undefined,
      ]
        .filter(Boolean)
        .join(' ')}
    >
      <EditorIcon icon={icon} sizeOverride={2.2} maskColor={color} />
      <div style={{ display: 'flex', flexDirection: 'column', gap: '0.2rem', flex: 1 }}>
        <EditorText variant="primaryActive">
          {count > 1 && <strong>({count}) </strong>}
          {message}
        </EditorText>
        {subMessage && (
          <EditorText
            variant="primaryDefault"
            style={{ fontSize: 'calc(var(--editorFontSize) * 0.85)' }}
          >
            {subMessage}
          </EditorText>
        )}
      </div>
    </div>
  );
}

/* ============================================================================
 * 52. editor.tutorial_overlay — EditorTutorialOverlay
 * ========================================================================== */

export interface EditorTutorialStepData {
  readonly stepIndex: number;
  readonly totalSteps: number;
  readonly title: string;
  readonly body: string;
  readonly primaryButtonLabel?: string;
  readonly secondaryButtonLabel?: string;
}

export function EditorTutorialOverlay({
  data,
  active = true,
  onPrimaryClick,
  onSecondaryClick,
}: {
  readonly data: EditorTutorialStepData;
  readonly active?: boolean;
  readonly onPrimaryClick?: () => void;
  readonly onSecondaryClick?: () => void;
}): React.ReactElement | null {
  if (!active) return null;

  return (
    <div
      style={{
        position: 'relative',
        width: '100%',
        minHeight: '22rem',
        backgroundColor: 'var(--primaryBackground4)',
        border: '0.2rem solid var(--panelBorder)',
        overflow: 'hidden',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'space-around',
        padding: '1.2rem',
        gap: '1.2rem',
      }}
    >
      {/* Spotlight cutout target */}
      <div
        className="ed-tutorial-spotlight"
        style={{
          width: '12rem',
          height: '8rem',
          backgroundColor: 'var(--panelBackground)',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          position: 'relative',
          zIndex: 2,
          flexShrink: 0,
        }}
      >
        <EditorIcon icon="brushIcon" sizeOverride={3.2} imageState="active" />
      </div>

      {/* Tutorial instruction card */}
      <div className="ed-modal-card" style={{ width: '28rem', position: 'relative', zIndex: 3 }}>
        <div className="ed-modal-title">
          <EditorText bold variant="primaryActive" style={{ flex: 1 }}>
            {data.title}
          </EditorText>
          <EditorText
            variant="primaryMute"
            style={{ fontSize: 'calc(var(--editorFontSize) * 0.8)' }}
          >
            {data.stepIndex + 1} / {data.totalSteps}
          </EditorText>
        </div>
        <div style={{ padding: '0.8rem', display: 'flex', flexDirection: 'column', gap: '0.8rem' }}>
          <EditorTextMarkup text={data.body} />
          <div style={{ display: 'flex', justifyContent: 'flex-end', gap: '0.6rem' }}>
            {data.secondaryButtonLabel && (
              <EditorButton variant="secondary" height={3.2} onClick={onSecondaryClick}>
                {data.secondaryButtonLabel}
              </EditorButton>
            )}
            <EditorButton variant="confirmation" height={3.2} onClick={onPrimaryClick}>
              {data.primaryButtonLabel ?? 'Next'}
            </EditorButton>
          </div>
        </div>
      </div>
    </div>
  );
}

/* ============================================================================
 * 53. editor.crosshair_and_marquee — CrosshairMode Banner & EraseSelectionMarquee
 * ========================================================================== */

export function EditorCrosshairModeBanner({
  text = 'Crosshair Mode Active — Press [Input:Ctrl+Shift+C] to exit',
  visible = true,
}: {
  readonly text?: string;
  readonly visible?: boolean;
}): React.ReactElement {
  return (
    <div
      className="ed-crosshair-banner"
      style={{
        opacity: visible ? 1 : 0,
        visibility: visible ? 'visible' : 'hidden',
      }}
    >
      <EditorTextMarkup text={text} align="center" />
    </div>
  );
}

export function EditorEraseSelectionMarquee({
  heightRem = 14,
}: {
  readonly heightRem?: number;
}): React.ReactElement {
  const boxRef = useRef<HTMLDivElement>(null);
  const [rect, setRect] = useState({ x1: 20, y1: 22, x2: 72, y2: 74 });
  const [dragging, setDragging] = useState(false);

  const left = Math.min(rect.x1, rect.x2);
  const top = Math.min(rect.y1, rect.y2);
  const width = Math.abs(rect.x2 - rect.x1);
  const height = Math.abs(rect.y2 - rect.y1);

  return (
    <div
      ref={boxRef}
      style={{
        position: 'relative',
        width: '100%',
        height: `${heightRem}rem`,
        backgroundColor: 'var(--primaryBackground4)',
        border: '0.2rem solid var(--panelBorder)',
        cursor: 'crosshair',
        userSelect: 'none',
        overflow: 'hidden',
      }}
      onPointerDown={(e) => {
        if (!boxRef.current) return;
        const b = boxRef.current.getBoundingClientRect();
        const px = ((e.clientX - b.left) / Math.max(1, b.width)) * 100;
        const py = ((e.clientY - b.top) / Math.max(1, b.height)) * 100;
        setRect({ x1: px, y1: py, x2: px, y2: py });
        setDragging(true);
      }}
      onPointerMove={(e) => {
        if (!dragging || !boxRef.current) return;
        const b = boxRef.current.getBoundingClientRect();
        const px = Math.max(0, Math.min(100, ((e.clientX - b.left) / Math.max(1, b.width)) * 100));
        const py = Math.max(0, Math.min(100, ((e.clientY - b.top) / Math.max(1, b.height)) * 100));
        setRect((r) => ({ ...r, x2: px, y2: py }));
      }}
      onPointerUp={() => setDragging(false)}
      onPointerLeave={() => setDragging(false)}
    >
      <div
        style={{
          position: 'absolute',
          inset: 0,
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          pointerEvents: 'none',
        }}
      >
        <EditorText variant="primaryMute">Drag to draw Erase Selection Marquee</EditorText>
      </div>
      <div
        className="ed-erase-marquee"
        style={{
          left: `${left}%`,
          top: `${top}%`,
          width: `${width}%`,
          height: `${height}%`,
        }}
      />
    </div>
  );
}

/* ============================================================================
 * 54. editor.log_and_structure_panels — EditorLogPanel & EditorStructurePanel
 * ========================================================================== */

export interface EditorLogEntry {
  readonly id: string;
  readonly timestamp: string;
  readonly level: EditorToastLevel;
  readonly message: string;
}

export function EditorLogPanel({
  initialLogs = [
    { id: 'l1', timestamp: '12:01:04', level: 'Info', message: 'Editor session initialized (1.26.71).' },
    { id: 'l2', timestamp: '12:01:09', level: 'Debug', message: 'Loaded 118 built-in CSS-mask icons & 4 themes.' },
    { id: 'l3', timestamp: '12:01:15', level: 'Warning', message: 'Selection volume exceeds 32,768 blocks; chunking.' },
    { id: 'l4', timestamp: '12:01:22', level: 'Error', message: 'Failed to export read-only structure minecraft:village_well.' },
  ],
  noCopyToClipboard = false,
}: {
  readonly initialLogs?: readonly EditorLogEntry[];
  readonly noCopyToClipboard?: boolean;
}): React.ReactElement {
  const [logs, setLogs] = useState<readonly EditorLogEntry[]>(initialLogs);
  const [levels, setLevels] = useState<Record<EditorToastLevel, boolean>>({
    Info: true,
    Warning: true,
    Error: true,
    Debug: true,
  });
  const [search, setSearch] = useState('');
  const [autoScroll, setAutoScroll] = useState(true);
  const [copiedNotice, setCopiedNotice] = useState(false);

  const visibleLogs = useMemo(() => {
    const q = search.trim().toLowerCase();
    return logs.filter(
      (l) => levels[l.level] && (!q || l.message.toLowerCase().includes(q)),
    );
  }, [logs, levels, search]);

  return (
    <div
      style={{
        display: 'flex',
        flexDirection: 'column',
        backgroundColor: 'var(--panelBackground)',
        border: '0.2rem solid var(--panelBorder)',
        width: '100%',
      }}
    >
      <EditorPanelContentHeader title="Log Panel" icon="debugIcon" closable={false} canDock={false} />
      <div
        style={{
          display: 'flex',
          flexWrap: 'wrap',
          alignItems: 'center',
          gap: '0.4rem',
          padding: '0.6rem',
          borderBottom: '0.2rem solid var(--panelBorder)',
          backgroundColor: 'var(--primaryBackground3)',
        }}
      >
        {(['Info', 'Warning', 'Error', 'Debug'] as const).map((lvl) => (
          <EditorButton
            key={lvl}
            height={2.8}
            variant={levels[lvl] ? 'secondary' : 'primary'}
            onClick={() => setLevels((p) => ({ ...p, [lvl]: !p[lvl] }))}
          >
            {lvl}
          </EditorButton>
        ))}
        <div style={{ flex: 1, minWidth: '12rem' }}>
          <EditorTextField value={search} placeholder="Filter logs..." hasClearButton onChange={setSearch} />
        </div>
        <EditorCheckbox title="AutoScroll" value={autoScroll} size={2.2} onChange={setAutoScroll} />
        {!noCopyToClipboard && (
          <EditorIconButton
            icon="copyIcon"
            title={copiedNotice ? 'Copied!' : 'Copy logs'}
            onClick={() => {
              setCopiedNotice(true);
              setTimeout(() => setCopiedNotice(false), 1200);
            }}
          />
        )}
        <EditorIconButton icon="trashCanIcon" title="Clear logs" onClick={() => setLogs([])} />
      </div>

      <div
        style={{
          display: 'flex',
          flexDirection: 'column',
          maxHeight: '16rem',
          overflowY: 'auto',
          backgroundColor: 'var(--primaryBackground4)',
          padding: '0.4rem',
          gap: '0.2rem',
        }}
      >
        {visibleLogs.length === 0 ? (
          <EditorText variant="primaryMute">No matching log messages.</EditorText>
        ) : (
          visibleLogs.map((entry) => {
            const color =
              entry.level === 'Error'
                ? 'var(--error)'
                : entry.level === 'Warning'
                  ? 'var(--warning)'
                  : entry.level === 'Info'
                    ? 'var(--info1)'
                    : 'var(--primaryMute)';
            return (
              <div
                key={entry.id}
                style={{
                  display: 'flex',
                  gap: '0.6rem',
                  padding: '0.3rem 0.4rem',
                  borderBottom: '0.1rem solid var(--panelBorder)',
                  fontFamily: 'monospace',
                  fontSize: 'calc(var(--editorFontSize) * 0.82)',
                }}
              >
                <span style={{ color: 'var(--primaryMute)' }}>[{entry.timestamp}]</span>
                <span style={{ color, fontWeight: 700, minWidth: '6.5rem' }}>
                  [{entry.level.toUpperCase()}]
                </span>
                <span style={{ color: 'var(--primaryActive)', flex: 1 }}>{entry.message}</span>
              </div>
            );
          })
        )}
      </div>
    </div>
  );
}

export interface EditorStructureCardItem {
  readonly id: string;
  readonly name: string;
  readonly tags: readonly string[];
  readonly readOnly?: boolean;
  readonly sizeText: string;
}

export function EditorStructurePanel({
  initialStructures = [
    { id: 'mystructure:oak_house', name: 'Oak House', tags: ['village', 'house'], sizeText: '12×9×14' },
    { id: 'minecraft:desert_well', name: 'Desert Well', tags: ['vanilla', 'desert'], readOnly: true, sizeText: '5×6×5' },
    { id: 'mystructure:watchtower', name: 'Watchtower', tags: ['medieval'], sizeText: '7×18×7' },
  ],
}: {
  readonly initialStructures?: readonly EditorStructureCardItem[];
}): React.ReactElement {
  const [structures, setStructures] = useState<readonly EditorStructureCardItem[]>(initialStructures);
  const [selectedId, setSelectedId] = useState<string>(initialStructures[0]?.id ?? '');
  const [viewMode, setViewMode] = useState<'Grid' | 'List'>('Grid');
  const [cardSize, setCardSize] = useState<'Small' | 'Medium' | 'Large'>('Medium');
  const [sortOpt, setSortOpt] = useState<EditorListSortOption>('Default');
  const [nameFilter, setNameFilter] = useState('');

  const filtered = useMemo(() => {
    const q = nameFilter.trim().toLowerCase();
    const list = q
      ? structures.filter(
          (s) =>
            s.name.toLowerCase().includes(q) ||
            s.id.toLowerCase().includes(q) ||
            s.tags.some((t) => t.toLowerCase().includes(q)),
        )
      : [...structures];
    if (sortOpt === 'NameAsc') list.sort((a, b) => a.name.localeCompare(b.name));
    if (sortOpt === 'NameDesc') list.sort((a, b) => b.name.localeCompare(a.name));
    return list;
  }, [structures, nameFilter, sortOpt]);

  const thumbSize = cardSize === 'Small' ? 4 : cardSize === 'Large' ? 8 : 5.6;

  return (
    <div
      style={{
        display: 'flex',
        flexDirection: 'column',
        backgroundColor: 'var(--panelBackground)',
        border: '0.2rem solid var(--panelBorder)',
        width: '100%',
      }}
    >
      <EditorPanelContentHeader
        title="Structure Panel"
        icon="structureIcon"
        closable={false}
        canDock={false}
      />

      <div style={{ padding: '0.6rem', display: 'flex', flexDirection: 'column', gap: '0.6rem' }}>
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: '0.6rem', flexWrap: 'wrap' }}>
          <div style={{ display: 'flex', gap: '0.3rem' }}>
            <EditorIconButton
              icon="gridIcon"
              variant={viewMode === 'Grid' ? 'secondary' : 'primary'}
              title="Grid View"
              onClick={() => setViewMode('Grid')}
            />
            <EditorIconButton
              icon="listIcon"
              variant={viewMode === 'List' ? 'secondary' : 'primary'}
              title="List View"
              onClick={() => setViewMode('List')}
            />
            {(['Small', 'Medium', 'Large'] as const).map((sz) => (
              <EditorButton
                key={sz}
                height={3.2}
                variant={cardSize === sz ? 'secondary' : 'primary'}
                onClick={() => setCardSize(sz)}
              >
                {sz[0]}
              </EditorButton>
            ))}
          </div>
          <div style={{ display: 'flex', gap: '0.3rem' }}>
            <EditorButton
              height={3.2}
              icon="exportIcon"
              iconSizeOverride={1.6}
              variant="confirmation"
              onClick={() => undefined}
            >
              Export
            </EditorButton>
            <EditorButton
              height={3.2}
              icon="trashCanIcon"
              iconSizeOverride={1.6}
              variant="destructive"
              disabled={structures.find((s) => s.id === selectedId)?.readOnly}
              onClick={() =>
                setStructures((prev) => prev.filter((s) => s.id !== selectedId))
              }
            >
              Delete
            </EditorButton>
          </div>
        </div>

        <EditorListViewControl
          dataCount={filtered.length}
          selectedSortOption={sortOpt}
          onSortChange={setSortOpt}
          nameFilter={nameFilter}
          onNameFilterChange={setNameFilter}
        />

        <div
          style={
            viewMode === 'Grid'
              ? {
                  display: 'grid',
                  gridTemplateColumns: `repeat(auto-fill, minmax(${cardSize === 'Small' ? 11 : cardSize === 'Large' ? 18 : 14}rem, 1fr))`,
                  gap: '0.6rem',
                }
              : { display: 'flex', flexDirection: 'column', gap: '0.4rem' }
          }
        >
          {filtered.map((item) => {
            const selected = item.id === selectedId;
            return (
              <div
                key={item.id}
                onClick={() => setSelectedId(item.id)}
                className={[
                  'ed-listpane-slot',
                  'ed-listpane-slot--clickable',
                  selected ? 'ed-listpane-slot--selected' : undefined,
                ]
                  .filter(Boolean)
                  .join(' ')}
                style={{
                  flexDirection: viewMode === 'Grid' ? 'column' : 'row',
                  alignItems: viewMode === 'Grid' ? 'stretch' : 'center',
                }}
              >
                <div style={{ display: 'flex', justifyContent: 'center', position: 'relative' }}>
                  <EditorDataImage value={item.id} type="Structure" size={thumbSize} hasBorder />
                  {item.readOnly && (
                    <span
                      title="Read-only structure"
                      style={{ position: 'absolute', top: '0.2rem', right: '0.2rem' }}
                    >
                      <EditorIcon icon="lockLockedIconMedium" iconSize="Medium" imageState="mute" />
                    </span>
                  )}
                </div>
                <div style={{ flex: 1, display: 'flex', flexDirection: 'column', gap: '0.2rem' }}>
                  <EditorText bold variant="primaryActive">
                    {item.name}
                  </EditorText>
                  <EditorText
                    variant="primaryMute"
                    style={{ fontSize: 'calc(var(--editorFontSize) * 0.78)' }}
                  >
                    {item.sizeText} • {item.tags.join(', ')}
                  </EditorText>
                </div>
              </div>
            );
          })}
        </div>
      </div>
    </div>
  );
}
