import React, { useCallback, useEffect, useRef, useState } from 'react';
import { InputMethod } from '../../core/input';
import { resolveOreUrl } from '../../core/assets';
import type { SemanticRole, SemanticRoleOrInherit } from '../../core/theme';
import type { MenusIconName } from '../../generated/icons_menus';
import { ScrollView } from './containers';
import { CountBadge, LoadingSpinner, Tag } from './feedback';
import { SemanticRoleProvider } from '../menus_core/primitives';
import {
  OreActionButton,
  OreButtonGlyph,
  OreMaskIcon,
  normalizeRole,
  useRolePalette,
  useSafeInput,
  useSafeSound,
  type InputModeLike,
} from './helpers';

/* ==========================================================================
 * 1. TitleBar (TitleBar, TitleBar.Back, TitleBar.Close)
 * ========================================================================== */

export interface TitleBarActionProps {
  readonly onClick?: () => void;
  readonly disabled?: boolean;
  readonly ariaLabel?: string;
  readonly gamepadAlias?: string;
}

function TitleBarBack({
  onClick,
  disabled = false,
  ariaLabel = 'Back',
  gamepadAlias,
}: TitleBarActionProps): React.ReactElement {
  const { play } = useSafeSound();
  return (
    <button
      type="button"
      className="ore-mc-titlebar-action"
      disabled={disabled}
      aria-label={ariaLabel}
      data-gamepad-alias={gamepadAlias}
      onClick={() => {
        play('random.click');
        onClick?.();
      }}
    >
      <OreMaskIcon name="ChevronLeft" sizeRem={1.6} />
    </button>
  );
}

function TitleBarClose({
  onClick,
  disabled = false,
  ariaLabel = 'Close',
  gamepadAlias,
}: TitleBarActionProps): React.ReactElement {
  const { play } = useSafeSound();
  return (
    <button
      type="button"
      className="ore-mc-titlebar-action"
      disabled={disabled}
      aria-label={ariaLabel}
      data-gamepad-alias={gamepadAlias}
      onClick={() => {
        play('random.click');
        onClick?.();
      }}
    >
      <OreMaskIcon name="Cross" sizeRem={1.4} />
    </button>
  );
}

export interface TitleBarProps {
  readonly children: React.ReactNode;
  readonly left?: React.ReactNode;
  readonly right?: React.ReactNode;
  readonly role?: SemanticRoleOrInherit;
  readonly className?: string;
  readonly onClick?: () => void;
  readonly gamepadAlias?: string;
  readonly collectionId?: string;
  readonly textColor?: string;
}

const FILLED_ACCENT_TITLE_ROLES = new Set<SemanticRole>([
  'destructive',
  'success',
  'informative',
  'primary',
]);

function isLightHexSurface(color: string): boolean {
  const m = /^#([0-9a-f]{6})$/i.exec(color.trim());
  if (!m) return false;
  const n = Number.parseInt(m[1], 16);
  const r = (n >> 16) & 255;
  const g = (n >> 8) & 255;
  const b = n & 255;
  return (0.299 * r + 0.587 * g + 0.114 * b) / 255 > 0.6;
}

function TitleBarBase({
  children,
  left,
  right,
  role = 'neutral',
  className,
  onClick,
  gamepadAlias,
  collectionId,
  textColor,
}: TitleBarProps): React.ReactElement {
  const resolvedRole = normalizeRole(role, 'neutral');
  const palette = useRolePalette(resolvedRole, collectionId);
  const sameColor = palette.text.trim().toLowerCase() === palette.bg.trim().toLowerCase();
  const effectiveTextColor =
    textColor ??
    (sameColor || (FILLED_ACCENT_TITLE_ROLES.has(resolvedRole) && !isLightHexSurface(palette.bg))
      ? '#ffffff'
      : palette.text);

  return (
    <header
      className={['ore-mc-base ore-mc-titlebar', className].filter(Boolean).join(' ')}
      data-gamepad-alias={gamepadAlias}
      onClick={onClick}
      style={{
        backgroundColor: palette.bg,
        color: effectiveTextColor,
      }}
    >
      <div className="ore-mc-titlebar-row">
        <div className="ore-mc-titlebar-slot">{left}</div>
        <div
          className="ore-mc-titlebar-center ore-mc-heading"
          style={{ fontSize: '1.6rem', color: effectiveTextColor }}
        >
          {children}
        </div>
        <div className="ore-mc-titlebar-slot">{right}</div>
      </div>
      <div className="ore-mc-titlebar-divider" style={{ backgroundColor: palette.border }} />
    </header>
  );
}

export const TitleBar = Object.assign(TitleBarBase, {
  Back: TitleBarBack,
  Close: TitleBarClose,
});

/* ==========================================================================
 * 2. NavigationBar
 * ========================================================================== */

export interface NavigationBarProps {
  readonly left?: React.ReactNode;
  readonly center?: React.ReactNode;
  readonly right?: React.ReactNode;
  readonly safeZone?: boolean;
  readonly innerRef?: React.Ref<HTMLDivElement>;
  readonly role?: SemanticRoleOrInherit;
  readonly showDropShadow?: boolean;
  readonly className?: string;
  readonly disabled?: boolean;
  readonly collectionId?: string;
}

export function NavigationBar({
  left,
  center,
  right,
  safeZone = false,
  innerRef,
  role = 'neutral',
  showDropShadow = true,
  className,
  disabled = false,
  collectionId,
}: NavigationBarProps): React.ReactElement {
  const resolvedRole = normalizeRole(role, 'neutral');
  const palette = useRolePalette(resolvedRole, collectionId);

  return (
    <SemanticRoleProvider role={resolvedRole}>
      <nav
        ref={innerRef}
        className={['ore-mc-base ore-mc-navbar', disabled ? 'is-disabled' : '', className]
          .filter(Boolean)
          .join(' ')}
        style={{
          backgroundColor: palette.bg,
          color: palette.text,
          paddingTop: safeZone ? '0.8rem' : undefined,
          paddingLeft: safeZone ? '1.2rem' : undefined,
          paddingRight: safeZone ? '1.2rem' : undefined,
        }}
      >
        <div className="ore-mc-navbar-main">
          <div className="ore-mc-navbar-left">{left}</div>
          <div className="ore-mc-navbar-center">{center}</div>
          <div className="ore-mc-navbar-right">{right}</div>
        </div>
        <div className="ore-mc-navbar-ledge" style={{ backgroundColor: palette.shadow }} />
        {showDropShadow && <div className="ore-mc-navbar-dropshadow" />}
      </nav>
    </SemanticRoleProvider>
  );
}

/* ==========================================================================
 * 3. Sidebar (Docked Inline or Floating Overlay)
 * ========================================================================== */

export interface SidebarProps {
  readonly children: React.ReactNode;
  readonly collapsed?: boolean;
  readonly floating?: boolean;
  readonly onDismiss?: () => void;
  readonly align?: 'left' | 'right';
  readonly theme?: 'dark' | 'light';
  readonly width?: string;
  readonly className?: string;
}

export function Sidebar({
  children,
  collapsed = false,
  floating = false,
  onDismiss,
  align = 'left',
  theme = 'dark',
  width,
  className,
}: SidebarProps): React.ReactElement | null {
  if (collapsed && floating) return null;

  const panel = (
    <aside
      className={[
        'ore-mc-base ore-mc-sidebar',
        theme === 'light' ? 'is-light' : 'is-dark',
        align === 'right' ? 'align-right' : 'align-left',
        collapsed ? 'is-collapsed' : '',
        floating ? 'is-floating' : '',
        className,
      ]
        .filter(Boolean)
        .join(' ')}
      style={width ? { width } : undefined}
    >
      {children}
    </aside>
  );

  if (!floating) return panel;

  return (
    <>
      <div
        className="ore-mc-overlay role-neutral50"
        style={{ zIndex: 29 }}
        onClick={onDismiss}
        aria-hidden="true"
      />
      {panel}
    </>
  );
}

/* ==========================================================================
 * 4. NavigationBarLayout (+ Back/Menu/Delete/Friends/Debug/Divider)
 * ========================================================================== */

interface NavToolbarButtonProps {
  readonly onClick?: () => void;
  readonly disabled?: boolean;
  readonly badgeCount?: number;
  readonly ariaLabel?: string;
  readonly label?: string;
}

function makeToolbarButton(icon: MenusIconName, defaultLabel: string) {
  return function NavToolbarButton({
    onClick,
    disabled = false,
    badgeCount,
    ariaLabel = defaultLabel,
    label,
  }: NavToolbarButtonProps): React.ReactElement {
    const { play } = useSafeSound();
    return (
      <button
        type="button"
        className="ore-mc-navlayout-btn"
        disabled={disabled}
        aria-label={ariaLabel}
        title={ariaLabel}
        onClick={() => {
          if (disabled) return;
          play('random.click');
          onClick?.();
        }}
      >
        <OreMaskIcon name={icon} sizeRem={1.8} />
        {label && <span style={{ fontSize: '1.4rem' }}>{label}</span>}
        {badgeCount !== undefined && badgeCount > 0 && (
          <span style={{ position: 'absolute', top: '0.1rem', right: '0.1rem' }}>
            <CountBadge role="primary">{badgeCount}</CountBadge>
          </span>
        )}
      </button>
    );
  };
}

const NavBackButton = makeToolbarButton('ChevronLeft', 'Back');
const NavMenuButton = makeToolbarButton('Menu', 'Menu');
const NavDeleteButton = makeToolbarButton('Delete', 'Delete');
const NavFriendsButton = makeToolbarButton('Friends', 'Friends');
const NavDebugButton = makeToolbarButton('Settings', 'Debug');

function NavDivider(): React.ReactElement {
  return <div className="ore-mc-navlayout-divider" role="separator" />;
}

export interface NavigationBarLayoutProps {
  readonly children: React.ReactNode;
  readonly left?: React.ReactNode;
  readonly center?: React.ReactNode;
  readonly right?: React.ReactNode;
  readonly leftSidebar?: React.ReactNode;
  readonly rightSidebar?: React.ReactNode;
  readonly collapsedLeftSidebar?: boolean;
  readonly collapsedRightSidebar?: boolean;
  readonly onToggleCollapsedLeftSidebar?: () => void;
  readonly onToggleCollapsedRightSidebar?: () => void;
  readonly onBackButton?: () => void;
  readonly backButtonDisabled?: boolean;
  readonly footer?: React.ReactNode;
  readonly navigationBarRole?: SemanticRoleOrInherit;
  readonly navigationBarShowDropShadow?: boolean;
  readonly floatingSidebars?: boolean;
  readonly innerRef?: React.Ref<HTMLDivElement>;
  readonly className?: string;
  readonly collectionId?: string;
}

function NavigationBarLayoutBase({
  children,
  left,
  center,
  right,
  leftSidebar,
  rightSidebar,
  collapsedLeftSidebar = false,
  collapsedRightSidebar = true,
  onToggleCollapsedLeftSidebar,
  onToggleCollapsedRightSidebar,
  onBackButton,
  backButtonDisabled = false,
  footer,
  navigationBarRole = 'neutral',
  navigationBarShowDropShadow = true,
  floatingSidebars = false,
  innerRef,
  className,
  collectionId,
}: NavigationBarLayoutProps): React.ReactElement {
  const leftSlot = (
    <>
      {onBackButton && (
        <NavBackButton onClick={onBackButton} disabled={backButtonDisabled} />
      )}
      {leftSidebar && onToggleCollapsedLeftSidebar && (
        <NavMenuButton onClick={onToggleCollapsedLeftSidebar} ariaLabel="Toggle left sidebar" />
      )}
      {left}
    </>
  );

  return (
    <div
      ref={innerRef}
      className={['ore-mc-base ore-mc-navlayout', className].filter(Boolean).join(' ')}
    >
      <NavigationBar
        left={leftSlot}
        center={center}
        right={right}
        role={navigationBarRole}
        showDropShadow={navigationBarShowDropShadow}
        collectionId={collectionId}
      />
      <div className="ore-mc-navlayout-body">
        {leftSidebar && (
          <Sidebar
            align="left"
            collapsed={collapsedLeftSidebar}
            floating={floatingSidebars}
            onDismiss={onToggleCollapsedLeftSidebar}
            width="22rem"
          >
            {leftSidebar}
          </Sidebar>
        )}
        <main className="ore-mc-navlayout-content">{children}</main>
        {rightSidebar && (
          <Sidebar
            align="right"
            collapsed={collapsedRightSidebar}
            floating={floatingSidebars}
            onDismiss={onToggleCollapsedRightSidebar}
            width="22rem"
          >
            {rightSidebar}
          </Sidebar>
        )}
      </div>
      {footer && <footer className="ore-mc-navlayout-footer">{footer}</footer>}
    </div>
  );
}

export const NavigationBarLayout = Object.assign(NavigationBarLayoutBase, {
  BackButton: NavBackButton,
  MenuButton: NavMenuButton,
  DeleteButton: NavDeleteButton,
  FriendsButton: NavFriendsButton,
  DebugButton: NavDebugButton,
  Divider: NavDivider,
});

/* ==========================================================================
 * 5. TabBar (Semantic Tabs + PC [/] & Gamepad LB/RB Badges, Hidden on Touch!)
 * ========================================================================== */

export interface TabBarItem {
  readonly value: string;
  readonly label: string;
  readonly icon?: MenusIconName;
  /** Optional crisp colored pixel-art image URL (takes precedence over monochrome mask `icon`). */
  readonly iconSrc?: string;
  /** Optional custom icon React node (takes precedence over `iconSrc` and `icon`). */
  readonly iconElement?: React.ReactNode;
  /** Optional explicit color tint for monochrome `icon` mask. */
  readonly iconColor?: string;
  readonly badgeCount?: number;
  readonly showDotBadge?: boolean;
  readonly disabled?: boolean;
}

function renderTabIcon(tab: TabBarItem): React.ReactNode {
  if (tab.iconElement) {
    return <span className="ore-mc-tab-icon-slot">{tab.iconElement}</span>;
  }
  if (tab.iconSrc) {
    return (
      <img
        src={resolveOreUrl(tab.iconSrc)}
        alt=""
        aria-hidden="true"
        className="ore-mc-tab-pixel-icon"
      />
    );
  }
  if (tab.icon) {
    return <OreMaskIcon name={tab.icon} sizeRem={1.8} color={tab.iconColor} />;
  }
  return null;
}

export interface TabBarProps {
  readonly tabs: readonly TabBarItem[];
  readonly value: string;
  readonly onChange: (value: string) => void;
  readonly enableGamepadShortcuts?: boolean;
  readonly isCondensed?: boolean;
  readonly hideLabel?: boolean;
  readonly role?: SemanticRoleOrInherit;
  readonly badgeRole?: SemanticRole;
  readonly inputMode?: InputModeLike;
  readonly forcedState?: 'default' | 'hovered' | 'focused' | 'pressed' | 'selected' | 'disabled';
  readonly className?: string;
  readonly collectionId?: string;
}

export function TabBar({
  tabs,
  value,
  onChange,
  enableGamepadShortcuts = true,
  isCondensed = false,
  hideLabel = false,
  role = 'neutral',
  badgeRole = 'primary',
  inputMode,
  forcedState,
  className,
  collectionId,
}: TabBarProps): React.ReactElement {
  const { inputMethod } = useSafeInput(inputMode);
  const { play } = useSafeSound();
  const palette = useRolePalette(normalizeRole(role, 'neutral'), collectionId);

  const showShortcuts = enableGamepadShortcuts && inputMethod !== InputMethod.Touch;
  const isGamepad =
    inputMethod === InputMethod.Gamepad || inputMethod === InputMethod.GamepadAndMouse;
  const prevGlyph = isGamepad ? 'LB' : 'BRACKET_OPEN';
  const nextGlyph = isGamepad ? 'RB' : 'BRACKET_CLOSE';
  const glyphMode = isGamepad ? InputMethod.Gamepad : InputMethod.Keyboard;

  const stepTab = useCallback(
    (delta: number) => {
      const enabledTabs = tabs.filter((t) => !t.disabled);
      if (enabledTabs.length <= 1) return;
      const idx = enabledTabs.findIndex((t) => t.value === value);
      const nextIdx = (idx + delta + enabledTabs.length) % enabledTabs.length;
      play('random.click');
      onChange(enabledTabs[nextIdx].value);
    },
    [tabs, value, onChange, play],
  );

  // PC keyboard '[' / ']' tab switching when active
  useEffect(() => {
    if (!showShortcuts || typeof window === 'undefined') return;
    const onKeyDown = (e: KeyboardEvent): void => {
      const target = e.target as HTMLElement | null;
      if (target && (target.tagName === 'INPUT' || target.tagName === 'TEXTAREA')) return;
      if (e.key === '[') stepTab(-1);
      if (e.key === ']') stepTab(1);
    };
    window.addEventListener('keydown', onKeyDown);
    return () => window.removeEventListener('keydown', onKeyDown);
  }, [showShortcuts, stepTab]);

  return (
    <div
      role="tablist"
      className={['ore-mc-base ore-mc-tabbar', isCondensed ? 'is-condensed' : '', className]
        .filter(Boolean)
        .join(' ')}
    >
      {showShortcuts && (
        <div
          className="ore-mc-tabbar-shortcut-left"
          title={isGamepad ? 'Previous tab (LB)' : 'Previous tab ([)'}
          onClick={() => stepTab(-1)}
        >
          <OreButtonGlyph button={prevGlyph} inputMethod={glyphMode} sizeRem={2.2} />
        </div>
      )}

      <div className={['ore-mc-tabbar-tabs', showShortcuts ? 'has-shortcuts' : ''].filter(Boolean).join(' ')}>
        {tabs.map((tab, idx) => {
          const isSelected = tab.value === value;
          const isDisabled = Boolean(tab.disabled) || (forcedState === 'disabled' && idx === 1);
          const isHovered = forcedState === 'hovered' && !isSelected && idx === 1;
          const isFocused = forcedState === 'focused' && isSelected;
          const isPressed = forcedState === 'pressed' && !isSelected && idx === 1;

          const bg = isSelected
            ? palette.bgSelected
            : isPressed
              ? palette.bgPress
              : isHovered
                ? palette.bgHover
                : palette.bg;

          return (
            <button
              key={tab.value}
              type="button"
              role="tab"
              aria-selected={isSelected}
              disabled={isDisabled}
              onClick={() => {
                if (isDisabled || isSelected) return;
                play('random.click');
                onChange(tab.value);
              }}
              className={[
                'ore-mc-tab',
                isCondensed ? 'is-condensed' : '',
                isSelected ? 'is-selected' : '',
                isHovered ? 'is-hovered' : '',
                isFocused ? 'is-focused' : '',
                isPressed ? 'is-pressed' : '',
                isDisabled ? 'is-disabled' : '',
              ]
                .filter(Boolean)
                .join(' ')}
              style={{
                backgroundColor: bg,
                borderColor: palette.border,
                color: isDisabled ? palette.textDisabled : palette.text,
              }}
            >
              <div className="ore-mc-tab-content">
                {renderTabIcon(tab)}
                {!hideLabel && <span>{tab.label}</span>}
              </div>
              {(tab.badgeCount !== undefined || tab.showDotBadge) && (
                <div className="ore-mc-tab-badge">
                  <CountBadge role={badgeRole} collectionId={collectionId}>
                    {tab.showDotBadge ? undefined : tab.badgeCount}
                  </CountBadge>
                </div>
              )}
              <div className="ore-mc-tab-ledge" style={{ backgroundColor: palette.shadow }} />
              {isSelected && <span className="ore-mc-tab-indicator" />}
            </button>
          );
        })}
      </div>

      {showShortcuts && (
        <div
          className="ore-mc-tabbar-shortcut-right"
          title={isGamepad ? 'Next tab (RB)' : 'Next tab (])'}
          onClick={() => stepTab(1)}
        >
          <OreButtonGlyph button={nextGlyph} inputMethod={glyphMode} sizeRem={2.2} />
        </div>
      )}
    </div>
  );
}

/* ==========================================================================
 * 6. NineSliceTabBar (All 40 --tabBarNeutral* 9-slice tokens)
 * ========================================================================== */

export interface NineSliceTabBarProps {
  readonly tabs: readonly TabBarItem[];
  readonly value: string;
  readonly onChange: (value: string) => void;
  readonly enableGamepadShortcuts?: boolean;
  readonly isCondensed?: boolean;
  readonly badgeRole?: SemanticRole;
  readonly inputMode?: InputModeLike;
  readonly forcedState?:
    | 'default'
    | 'hovered'
    | 'focused'
    | 'pressed'
    | 'selected'
    | 'pressed_focused';
  readonly className?: string;
  readonly collectionId?: string;
}

export function NineSliceTabBar({
  tabs,
  value,
  onChange,
  enableGamepadShortcuts = true,
  isCondensed = false,
  badgeRole = 'primary',
  inputMode,
  forcedState,
  className,
  collectionId,
}: NineSliceTabBarProps): React.ReactElement {
  const { inputMethod } = useSafeInput(inputMode);
  const { play } = useSafeSound();

  const showShortcuts = enableGamepadShortcuts && inputMethod !== InputMethod.Touch;
  const isGamepad =
    inputMethod === InputMethod.Gamepad || inputMethod === InputMethod.GamepadAndMouse;
  const prevGlyph = isGamepad ? 'LB' : 'BRACKET_OPEN';
  const nextGlyph = isGamepad ? 'RB' : 'BRACKET_CLOSE';
  const glyphMode = isGamepad ? InputMethod.Gamepad : InputMethod.Keyboard;

  const stepTab = (delta: number): void => {
    const idx = tabs.findIndex((t) => t.value === value);
    if (idx < 0 || tabs.length <= 1) return;
    const next = tabs[(idx + delta + tabs.length) % tabs.length];
    play('random.click');
    onChange(next.value);
  };

  return (
    <div
      role="tablist"
      className={['ore-mc-base ore-mc-nstabbar', isCondensed ? 'is-condensed' : '', className]
        .filter(Boolean)
        .join(' ')}
    >
      {showShortcuts && (
        <div className="ore-mc-tabbar-shortcut-left" onClick={() => stepTab(-1)}>
          <OreButtonGlyph button={prevGlyph} inputMethod={glyphMode} sizeRem={2.2} />
        </div>
      )}
      <div
        className={['ore-mc-tabbar-tabs', showShortcuts ? 'has-shortcuts' : '']
          .filter(Boolean)
          .join(' ')}
      >
        {tabs.map((tab, idx) => {
          const isSelected = tab.value === value;
          const isDisabled = Boolean(tab.disabled);
          const isHovered = forcedState === 'hovered' && !isSelected && idx === 1;
          const isFocused =
            (forcedState === 'focused' && !isSelected && idx === 1) ||
            (forcedState === 'pressed_focused' && isSelected);
          const isPressed = forcedState === 'pressed' && !isSelected && idx === 1;

          return (
            <button
              key={tab.value}
              type="button"
              role="tab"
              aria-selected={isSelected}
              disabled={isDisabled}
              onClick={() => {
                if (isDisabled || isSelected) return;
                play('random.click');
                onChange(tab.value);
              }}
              className={[
                'ore-mc-nstab',
                isCondensed ? 'is-condensed' : '',
                isSelected ? 'is-selected' : '',
                isHovered ? 'is-hovered' : '',
                isFocused ? 'is-focused' : '',
                isPressed ? 'is-pressed' : '',
                isDisabled ? 'is-disabled' : '',
              ]
                .filter(Boolean)
                .join(' ')}
            >
              <div className="ore-mc-tab-content">
                {renderTabIcon(tab)}
                <span>{tab.label}</span>
              </div>
              {(tab.badgeCount !== undefined || tab.showDotBadge) && (
                <div className="ore-mc-tab-badge">
                  <CountBadge role={badgeRole} collectionId={collectionId}>
                    {tab.showDotBadge ? undefined : tab.badgeCount}
                  </CountBadge>
                </div>
              )}
              {isSelected && <span className="ore-mc-nstab-indicator" aria-hidden="true" />}
            </button>
          );
        })}
      </div>
      {showShortcuts && (
        <div className="ore-mc-tabbar-shortcut-right" onClick={() => stepTab(1)}>
          <OreButtonGlyph button={nextGlyph} inputMethod={glyphMode} sizeRem={2.2} />
        </div>
      )}
    </div>
  );
}

/* ==========================================================================
 * 7. ImageTabPane (Dynamic --tab_width / --tab_width_selected + 9-slice)
 * ========================================================================== */

export interface ImageTabItem {
  readonly value: string;
  readonly label: string;
  readonly imageSrc?: string;
  readonly imageComponent?: React.ReactNode;
  readonly tag?: string;
  readonly content: React.ReactNode;
}

export interface ImageTabPaneProps {
  readonly tabs: readonly ImageTabItem[];
  readonly selected: string;
  readonly onChange: (value: string) => void;
  readonly selectedFactor?: number;
  readonly focusedValue?: string;
  readonly className?: string;
  readonly collectionId?: string;
}

export function ImageTabPane({
  tabs,
  selected,
  onChange,
  selectedFactor = 0.2,
  focusedValue,
  className,
  collectionId,
}: ImageTabPaneProps): React.ReactElement {
  const containerRef = useRef<HTMLDivElement>(null);
  const [containerWidth, setContainerWidth] = useState<number>(480);
  const { play } = useSafeSound();

  useEffect(() => {
    const el = containerRef.current;
    if (!el || typeof ResizeObserver === 'undefined') return;
    const measure = (): void => {
      if (el.clientWidth > 0) setContainerWidth(el.clientWidth);
    };
    measure();
    const ro = new ResizeObserver(measure);
    ro.observe(el);
    return () => ro.disconnect();
  }, []);

  const count = Math.max(1, tabs.length);
  const baseWeightSum = count + selectedFactor;
  const normalPx = containerWidth / baseWeightSum;
  const selectedPx = normalPx * (1 + selectedFactor);

  const activeTab = tabs.find((t) => t.value === selected) ?? tabs[0];

  return (
    <div
      ref={containerRef}
      className={['ore-mc-base ore-mc-imagetabpane', className].filter(Boolean).join(' ')}
      style={
        {
          '--tab_count': String(count),
          '--tab_width': `${normalPx.toFixed(1)}px`,
          '--tab_width_selected': `${selectedPx.toFixed(1)}px`,
        } as React.CSSProperties
      }
    >
      <div className="ore-mc-imagetabpane-header" role="tablist">
        {tabs.map((tab) => {
          const isSelected = tab.value === activeTab?.value;
          const isFocused = focusedValue === tab.value;
          return (
            <button
              key={tab.value}
              type="button"
              role="tab"
              aria-selected={isSelected}
              data-testid={`image-tab-${tab.value}`}
              onClick={() => {
                if (isSelected) return;
                play('random.click');
                onChange(tab.value);
              }}
              className={[
                'ore-mc-imagetab-btn',
                isSelected ? 'is-selected' : '',
                isFocused ? 'ore-mc-focus-ring' : '',
              ]
                .filter(Boolean)
                .join(' ')}
              style={{
                width: isSelected ? 'var(--tab_width_selected)' : 'var(--tab_width)',
              }}
            >
              <div className="ore-mc-imagetab-thumb-wrap">
                {tab.imageComponent ??
                  (tab.imageSrc && (
                    <img
                      src={resolveOreUrl(tab.imageSrc)}
                      alt={tab.label}
                      className="ore-mc-imagetab-thumb"
                    />
                  ))}
                {tab.tag && (
                  <div className="ore-mc-imagetab-tag">
                    <Tag role="primaryTint" bordered collectionId={collectionId}>
                      {tab.tag}
                    </Tag>
                  </div>
                )}
              </div>
              <div className="ore-mc-imagetab-label">{tab.label}</div>
            </button>
          );
        })}
      </div>
      <div className="ore-mc-imagetabpane-content">{activeTab?.content}</div>
    </div>
  );
}

/* ==========================================================================
 * 8. ChatRail (Vertical 9-Slice Icon Navigation Rail)
 * ========================================================================== */

export interface ChatRailTab {
  readonly value: string;
  readonly label: string;
  readonly icon: MenusIconName;
  readonly badgeCount?: number;
}

export interface ChatRailProps {
  readonly tabs: readonly ChatRailTab[];
  readonly value: string;
  readonly onChange: (value: string) => void;
  readonly badgeRole?: SemanticRole;
  readonly forcedState?: 'default' | 'hovered' | 'focused' | 'pressed' | 'selected';
  readonly className?: string;
  readonly collectionId?: string;
}

export function ChatRail({
  tabs,
  value,
  onChange,
  badgeRole = 'destructive',
  forcedState,
  className,
  collectionId,
}: ChatRailProps): React.ReactElement {
  const { play } = useSafeSound();

  return (
    <nav
      aria-label="Chat channels"
      className={['ore-mc-base ore-mc-chatrail', className].filter(Boolean).join(' ')}
    >
      {tabs.map((tab, idx) => {
        const isSelected = tab.value === value;
        const isHovered = forcedState === 'hovered' && !isSelected && idx === 1;
        const isFocused = forcedState === 'focused' && isSelected;
        const isPressed = forcedState === 'pressed' && !isSelected && idx === 1;

        return (
          <button
            key={tab.value}
            type="button"
            title={tab.label}
            aria-label={tab.label}
            aria-pressed={isSelected}
            onClick={() => {
              if (isSelected) return;
              play('random.click');
              onChange(tab.value);
            }}
            className={[
              'ore-mc-chatrail-tab',
              isSelected ? 'is-selected' : '',
              isHovered ? 'is-hovered' : '',
              isFocused ? 'is-focused' : '',
              isPressed ? 'is-pressed' : '',
            ]
              .filter(Boolean)
              .join(' ')}
          >
            <OreMaskIcon name={tab.icon} sizeRem={2} />
            {tab.badgeCount !== undefined && tab.badgeCount > 0 && (
              <div className="ore-mc-chatrail-badge">
                <CountBadge role={badgeRole} collectionId={collectionId}>
                  {tab.badgeCount}
                </CountBadge>
              </div>
            )}
            {isSelected && <span className="ore-mc-chatrail-indicator" />}
          </button>
        );
      })}
    </nav>
  );
}

/* ==========================================================================
 * 9. SideMenu (Persistent Desktop Left Rail vs Collapsible Narrow Drawer!)
 * ========================================================================== */

function SideMenuItemList({
  children,
  className,
}: {
  readonly children: React.ReactNode;
  readonly className?: string;
}): React.ReactElement {
  return (
    <div className={['ore-mc-sidemenu-list', className].filter(Boolean).join(' ')} role="menu">
      {children}
    </div>
  );
}

export interface SideMenuListItemProps {
  readonly children?: React.ReactNode;
  readonly label?: React.ReactNode;
  readonly subtitle?: React.ReactNode;
  readonly icon?: MenusIconName;
  readonly selected?: boolean;
  readonly hovered?: boolean;
  readonly focused?: boolean;
  readonly pressed?: boolean;
  readonly badgeCount?: number;
  readonly onClick?: () => void;
  readonly className?: string;
}

function SideMenuListItem({
  children,
  label,
  subtitle,
  icon,
  selected = false,
  hovered = false,
  focused = false,
  pressed = false,
  badgeCount,
  onClick,
  className,
}: SideMenuListItemProps): React.ReactElement {
  const { play } = useSafeSound();
  return (
    <button
      type="button"
      role="menuitem"
      aria-current={selected ? 'page' : undefined}
      onClick={() => {
        if (!selected) play('random.click');
        onClick?.();
      }}
      className={[
        'ore-mc-sidemenu-item',
        selected ? 'is-selected' : '',
        hovered ? 'is-hovered' : '',
        focused ? 'is-focused' : '',
        pressed ? 'is-pressed' : '',
        className,
      ]
        .filter(Boolean)
        .join(' ')}
    >
      {children ?? (
        <>
          {icon && <OreMaskIcon name={icon} sizeRem={2} />}
          <div style={{ display: 'flex', flexDirection: 'column', flex: 1, minWidth: 0 }}>
            <span style={{ fontSize: '1.5rem', lineHeight: '1.8rem' }}>{label}</span>
            {subtitle && (
              <span style={{ fontSize: '1.2rem', color: '#b1b2b5', lineHeight: '1.5rem' }}>
                {subtitle}
              </span>
            )}
          </div>
          {badgeCount !== undefined && badgeCount > 0 && (
            <CountBadge role="primary" disableAlignSelf>
              {badgeCount}
            </CountBadge>
          )}
        </>
      )}
    </button>
  );
}

function SideMenuItemMain({ children }: { readonly children: React.ReactNode }): React.ReactElement {
  return (
    <div style={{ display: 'flex', flexDirection: 'column', flex: 1, minWidth: 0 }}>{children}</div>
  );
}

function SideMenuItemCell({ children }: { readonly children: React.ReactNode }): React.ReactElement {
  return <div style={{ display: 'flex', alignItems: 'center', flex: '0 0 auto' }}>{children}</div>;
}

function SideMenuDivider(): React.ReactElement {
  return <div className="ore-mc-sidemenu-divider" role="separator" />;
}

export interface SideMenuProps {
  readonly children: React.ReactNode;
  readonly header?: React.ReactNode;
  readonly footer?: React.ReactNode;
  readonly role?: SemanticRoleOrInherit;
  readonly loading?: boolean;
  readonly adaptToNarrowScreens?: boolean;
  readonly narrow?: boolean;
  readonly narrowOpen?: boolean;
  readonly onNarrowOpenChange?: (open: boolean) => void;
  readonly fullHeight?: boolean;
  readonly inputMode?: InputModeLike;
  readonly className?: string;
  readonly collectionId?: string;
}

function SideMenuBase({
  children,
  header,
  footer,
  role = 'neutral80',
  loading = false,
  adaptToNarrowScreens = true,
  narrow = false,
  narrowOpen,
  onNarrowOpenChange,
  fullHeight = true,
  inputMode,
  className,
  collectionId,
}: SideMenuProps): React.ReactElement {
  const [internalOpen, setInternalOpen] = useState(false);
  const { play } = useSafeSound();
  const palette = useRolePalette(normalizeRole(role, 'neutral80'), collectionId);

  const isDrawerMode = adaptToNarrowScreens && narrow;
  const isOpen = narrowOpen ?? internalOpen;

  const setOpen = (next: boolean): void => {
    play(next ? 'ui.drawer_open' : 'ui.drawer_close');
    if (narrowOpen === undefined) setInternalOpen(next);
    onNarrowOpenChange?.(next);
  };

  const menuEl = (
    <aside
      className={[
        'ore-mc-base ore-mc-sidemenu',
        isDrawerMode ? 'is-narrow-drawer' : '',
        isDrawerMode && isOpen ? 'is-drawer-open' : '',
        className,
      ]
        .filter(Boolean)
        .join(' ')}
      style={{
        backgroundColor: palette.bg,
        borderColor: palette.border,
        color: palette.text,
        height: fullHeight ? '100%' : 'auto',
      }}
    >
      {header && (
        <div
          className="ore-mc-sidemenu-header"
          style={{
            display: 'flex',
            flexDirection: 'row',
            alignItems: 'center',
            justifyContent: 'space-between',
          }}
        >
          <div>{header}</div>
          {isDrawerMode && (
            <button
              type="button"
              className="ore-mc-titlebar-action"
              style={{ width: '3.2rem', height: '3.2rem' }}
              aria-label="Close side menu"
              onClick={() => setOpen(false)}
            >
              <OreMaskIcon name="Cross" sizeRem={1.4} />
            </button>
          )}
        </div>
      )}
      <ScrollView inputMode={inputMode} style={{ flex: 1, minHeight: 0 }}>
        {loading ? (
          <div
            style={{
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              padding: '2.4rem',
            }}
          >
            <LoadingSpinner />
          </div>
        ) : (
          children
        )}
      </ScrollView>
      {footer && <div className="ore-mc-sidemenu-footer">{footer}</div>}
    </aside>
  );

  if (!isDrawerMode) return menuEl;

  return (
    <div style={{ position: 'relative', width: '100%', height: '100%', minHeight: '22rem' }}>
      <div
        style={{
          display: 'flex',
          alignItems: 'center',
          gap: '0.8rem',
          padding: '0.6rem 0.8rem',
          backgroundColor: '#48494a',
          borderBottom: '0.2rem solid #1e1e1f',
        }}
      >
        <OreActionButton
          role="secondary"
          iconOnly
          style={{ width: '3.4rem', height: '3.4rem', minHeight: '3.4rem' }}
          onClick={() => setOpen(!isOpen)}
          title="Toggle navigation drawer"
        >
          <OreMaskIcon name="Menu" sizeRem={1.8} />
        </OreActionButton>
        <span style={{ fontSize: '1.4rem', color: '#ffffff' }}>
          Narrow Drawer Mode ({isOpen ? 'Open' : 'Collapsed'})
        </span>
      </div>
      {isOpen && (
        <div
          className="ore-mc-overlay role-neutral50"
          style={{ zIndex: 11 }}
          onClick={() => setOpen(false)}
        />
      )}
      {menuEl}
    </div>
  );
}

export const SideMenu = Object.assign(SideMenuBase, {
  ItemList: SideMenuItemList,
  ListItem: SideMenuListItem,
  Item: SideMenuListItem,
  ItemMain: SideMenuItemMain,
  ItemCell: SideMenuItemCell,
  Divider: SideMenuDivider,
});

/* ==========================================================================
 * 10. Pagination
 * ========================================================================== */

export type PaginationCounterStyle =
  | 'indices-list'
  | 'index-counter'
  | 'index-counter-no-border'
  | 'hide-counter';

export interface PaginationProps {
  readonly currentPage: number;
  readonly totalPages: number;
  readonly onChange: (page: number) => void;
  readonly maxIndices?: number;
  readonly counterStyle?: PaginationCounterStyle;
  readonly role?: SemanticRole;
  readonly unlockMaxWidth?: boolean;
  readonly buttonIsElevated?: boolean;
  readonly buttonVariant?: SemanticRole;
  readonly prevIcon?: MenusIconName;
  readonly nextIcon?: MenusIconName;
  readonly triggerShortcuts?: boolean;
  readonly inputMode?: InputModeLike;
  readonly className?: string;
  readonly collectionId?: string;
}

export function Pagination({
  currentPage,
  totalPages,
  onChange,
  maxIndices = 5,
  unlockMaxWidth = false,
  counterStyle = 'indices-list',
  buttonIsElevated = true,
  buttonVariant = 'secondary',
  prevIcon = 'ChevronLeft',
  nextIcon = 'ChevronRight',
  triggerShortcuts = false,
  inputMode,
  className,
  collectionId,
}: PaginationProps): React.ReactElement {
  const { play } = useSafeSound();
  const { inputMethod } = useSafeInput(inputMode);
  const safeTotal = Math.max(1, totalPages);
  const safePage = Math.max(1, Math.min(safeTotal, currentPage));
  const isFirst = safePage <= 1;
  const isLast = safePage >= safeTotal;

  const showTriggerGlyphs =
    triggerShortcuts &&
    (inputMethod === InputMethod.Gamepad || inputMethod === InputMethod.GamepadAndMouse);

  const half = Math.floor(maxIndices / 2);
  let start = Math.max(1, safePage - half);
  const end = Math.min(safeTotal, start + maxIndices - 1);
  start = Math.max(1, end - maxIndices + 1);
  const pages: number[] = [];
  for (let p = start; p <= end; p++) pages.push(p);

  return (
    <div
      className={['ore-mc-base ore-mc-pagination', unlockMaxWidth ? 'is-unlocked' : '', className]
        .filter(Boolean)
        .join(' ')}
    >
      <div style={{ display: 'inline-flex', alignItems: 'center', gap: '0.4rem' }}>
        {showTriggerGlyphs && (
          <OreButtonGlyph button="LT" inputMethod={InputMethod.Gamepad} sizeRem={2.2} />
        )}
        <OreActionButton
          role={buttonVariant}
          flat={!buttonIsElevated}
          iconOnly
          disabled={isFirst}
          testId="pagination-button-left"
          title="Previous page"
          collectionId={collectionId}
          onClick={() => onChange(Math.max(1, safePage - 1))}
        >
          <OreMaskIcon name={prevIcon} sizeRem={1.6} />
        </OreActionButton>
      </div>

      {counterStyle === 'indices-list' && (
        <div className="ore-mc-pagination-indices">
          {pages.map((p) => {
            const active = p === safePage;
            return (
              <button
                key={p}
                type="button"
                data-testid={`pagination-index-${p}`}
                aria-current={active ? 'page' : undefined}
                className={['ore-mc-pagination-page', active ? 'is-active' : '']
                  .filter(Boolean)
                  .join(' ')}
                onClick={() => {
                  if (active) return;
                  play('random.click');
                  onChange(p);
                }}
              >
                <span>{p}</span>
                {active && <span className="ore-mc-pagination-page-bar" />}
              </button>
            );
          })}
        </div>
      )}

      {(counterStyle === 'index-counter' || counterStyle === 'index-counter-no-border') && (
        <div
          className={[
            'ore-mc-pagination-counter',
            counterStyle === 'index-counter-no-border' ? 'no-border' : '',
          ]
            .filter(Boolean)
            .join(' ')}
        >
          {safePage} / {safeTotal}
        </div>
      )}

      <div style={{ display: 'inline-flex', alignItems: 'center', gap: '0.4rem' }}>
        <OreActionButton
          role={buttonVariant}
          flat={!buttonIsElevated}
          iconOnly
          disabled={isLast}
          testId="pagination-button-right"
          title="Next page"
          collectionId={collectionId}
          onClick={() => onChange(Math.min(safeTotal, safePage + 1))}
        >
          <OreMaskIcon name={nextIcon} sizeRem={1.6} />
        </OreActionButton>
        {showTriggerGlyphs && (
          <OreButtonGlyph button="RT" inputMethod={InputMethod.Gamepad} sizeRem={2.2} />
        )}
      </div>
    </div>
  );
}

/* ==========================================================================
 * 11. FilterBar (9-Slice --filterBarBaseDefault* tokens, max-height: 3.2rem)
 * ========================================================================== */

export interface FilterBarProps {
  readonly className?: string;
  readonly children: React.ReactNode;
}

export function FilterBar({ className, children }: FilterBarProps): React.ReactElement {
  return (
    <div
      role="toolbar"
      aria-label="Filter bar"
      className={['ore-mc-base ore-mc-filterbar', className].filter(Boolean).join(' ')}
    >
      {children}
    </div>
  );
}
