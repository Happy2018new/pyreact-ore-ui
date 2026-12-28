import React from 'react';
import type { SemanticRole, SemanticRoleOrInherit } from '../../core/theme';
import { useSemanticCollectionId } from '../../core/theme';
import type { MenusIconName } from '../../generated/icons_menus';
import { ButtonIcon, Icon, IconOrImage } from './media';
import {
  cx,
  FocusBorder,
  InteractivePrimitive,
  LightingEffect,
  SemanticRoleProvider,
  Shortcut,
  useEffectiveInputMode,
  useSemanticRole,
  useSemanticTokenClasses,
  type InteractiveForcedState,
  type InteractivePrimitiveProps,
} from './primitives';
import { EllipsisText, Typography, type TypographyType } from './typography';

/* ==================== 35. Pressable ==================== */

export interface PressableProps extends Omit<InteractivePrimitiveProps, 'children'> {
  readonly children?: React.ReactNode;
  readonly variant?: SemanticRole;
  readonly isElevated?: boolean;
  readonly height?: string | number;
  readonly horizontal?: boolean;
  readonly fullWidth?: boolean;
  readonly reflection?: 'specular' | 'bevel' | 'none';
  readonly shouldNotDepressWhenPressed?: boolean;
  readonly focusStateOnElevatedFace?: boolean;
  readonly containerClassName?: string;
  readonly classNameElevated?: string;
  readonly classNameElevatedAndPressed?: string;
}

/**
 * T1 Element #35: `Pressable` (`index.js` `_g`/`Dg`/`Bg`/`Mg`).
 * Authentic Minecraft 3D block button surface: 0.2rem border + semantic background +
 * specular/bevel `LightingEffect` + 0.4rem bottom 3D shadow face that depresses on press.
 */
export function Pressable({
  children,
  variant = 'secondary',
  isElevated = true,
  height,
  horizontal = false,
  fullWidth = true,
  reflection = 'specular',
  shouldNotDepressWhenPressed = false,
  focusStateOnElevatedFace = false,
  disabled = false,
  forceState,
  containerClassName,
  className,
  classNameElevated,
  classNameElevatedAndPressed,
  classNameFocused,
  classNameHovered,
  classNamePressed,
  classNameDisabled,
  style,
  ...rest
}: PressableProps): React.ReactElement {
  const shadowClass = useSemanticTokenClasses(variant, 'shadow', { interactive: true });
  const bgClass = useSemanticTokenClasses(variant, 'background', { interactive: true });
  const textClass = useSemanticTokenClasses(variant, 'text', { interactive: true });
  const borderClass = useSemanticTokenClasses(variant, 'border', { interactive: true });

  return (
    <InteractivePrimitive
      disabled={disabled}
      forceState={forceState}
      soundRole={variant}
      className={cx(
        'ore-pressable',
        borderClass,
        textClass,
        isElevated && shadowClass,
        isElevated && 'ore-pressable--elevated',
        isElevated && classNameElevated,
        shouldNotDepressWhenPressed && 'ore-pressable--no-depress',
        horizontal && 'ore-pressable--horizontal',
        fullWidth ? 'ore-pressable--full' : 'ore-pressable--not-full',
        containerClassName,
      )}
      classNameFocused={classNameFocused}
      classNameHovered={classNameHovered}
      classNamePressed={cx(isElevated && classNameElevatedAndPressed, classNamePressed)}
      classNameDisabled={classNameDisabled}
      style={style}
      {...rest}
    >
      <SemanticRoleProvider role={variant}>
        {!focusStateOnElevatedFace && <FocusBorder role={variant} disabled={disabled} />}
        <div
          className={cx('ore-pressable-face', bgClass, className)}
          style={{ height: height !== undefined ? height : undefined }}
        >
          {focusStateOnElevatedFace && <FocusBorder role={variant} disabled={disabled} />}
          {reflection !== 'none' && (
            <LightingEffect
              effect={reflection}
              role={variant}
              interactive={!disabled}
              disabled={disabled}
            />
          )}
          {children}
        </div>
      </SemanticRoleProvider>
    </InteractivePrimitive>
  );
}

/* ==================== 36. NineSlicePressable ==================== */

export type NineSlicePressableVariant = 'primary' | 'secondary' | 'destructive' | 'neutral';

export interface NineSlicePressableProps extends Omit<InteractivePrimitiveProps, 'children'> {
  readonly children?: React.ReactNode;
  readonly variant?: NineSlicePressableVariant;
  readonly height?: string | number;
  readonly isElevated?: boolean;
  /** Activates `.menus .realms` purple Realms 9-slice sprite override */
  readonly realms?: boolean;
}

/**
 * T1 Element #36: `NineSlicePressable` (`index.js` `rme`).
 * Consumes all 320 `--pressable*` 9-slice CSS custom properties from `menus-theme-1cbf519b33a90decf96e.css`,
 * including `.realms` purple sprite overrides when `realms=true` or inside a `realms` SemanticTokenProvider.
 */
export function NineSlicePressable({
  children,
  variant = 'secondary',
  height,
  isElevated = false,
  realms,
  disabled = false,
  forceState,
  className,
  style,
  ...rest
}: NineSlicePressableProps): React.ReactElement {
  const collectionId = useSemanticCollectionId();
  const isRealms = realms ?? collectionId === 'realms';

  const core = (
    <InteractivePrimitive
      disabled={disabled}
      forceState={forceState}
      soundRole={variant}
      className={cx(
        'ore-nineslice-pressable',
        `ore-nsp-${variant}`,
        isElevated && 'ore-nineslice-pressable--elevated',
        className,
      )}
      style={{ height, ...style }}
      {...rest}
    >
      {children}
    </InteractivePrimitive>
  );

  // `.menus .realms` in menus-theme CSS requires `.realms` to be a descendant of `.menus`
  return (
    <div className="menus" style={{ display: 'inline-flex', width: style?.width }}>
      {isRealms ? (
        <div className="realms" style={{ display: 'inline-flex', width: '100%' }}>
          {core}
        </div>
      ) : (
        core
      )}
    </div>
  );
}

/* ==================== 37. Button ==================== */

export type ButtonVariant = 'primary' | 'secondary' | 'destructive' | 'hero';

export interface ButtonProps extends Omit<PressableProps, 'variant' | 'children'> {
  readonly children?: React.ReactNode;
  readonly variant?: ButtonVariant;
  readonly Icon?: MenusIconName | React.ReactNode;
  readonly imgSrc?: string;
  readonly linebreak?: boolean;
  readonly disabledTextOverride?: React.ReactNode;
  readonly narrationPrefix?: string;
  readonly narrationSuffix?: string;
}

function mapButtonVariantToRole(variant: ButtonVariant): SemanticRole {
  return variant === 'hero' ? 'primary' : variant;
}

function mapButtonVariantToTypography(variant: ButtonVariant): TypographyType {
  if (variant === 'hero') return 'primaryButton';
  if (variant === 'destructive') return 'destructiveButton';
  return 'secondaryButton';
}

/**
 * T1 Element #37: `Button` (`index.js` `Yg`/`Xg`/`Kg`/`Lg`).
 * Supports `secondary` (default), `primary` (green vanilla / purple realms / gold marketplace),
 * `destructive` (red), and `hero` (`primary` + `Minecraft Ten v2` 2rem + drop shadow).
 */
export function Button({
  children,
  variant = 'secondary',
  Icon: iconProp,
  imgSrc,
  linebreak = false,
  disabledTextOverride,
  disabled = false,
  isElevated = true,
  fullWidth = false,
  narrationPrefix,
  narrationSuffix,
  narrationText,
  className,
  ...rest
}: ButtonProps): React.ReactElement {
  const role = mapButtonVariantToRole(variant);
  const typoType = mapButtonVariantToTypography(variant);
  const hasShadow = variant === 'hero' && !disabled;
  const labelNode = disabled && disabledTextOverride !== undefined ? disabledTextOverride : children;
  const hasLabel = labelNode !== undefined && labelNode !== null && labelNode !== '';
  const computedNarration =
    narrationText ??
    [narrationPrefix ?? (typeof labelNode === 'string' ? labelNode : undefined), 'Button', narrationSuffix]
      .filter(Boolean)
      .join(' . ');

  return (
    <Pressable
      variant={role}
      isElevated={isElevated}
      fullWidth={fullWidth}
      disabled={disabled}
      narrationText={computedNarration}
      className={cx('ore-button-container', className)}
      {...rest}
    >
      <div className="ore-button-label-row">
        {(iconProp || imgSrc) && (
          <IconOrImage
            icon={iconProp}
            imageSource={imgSrc}
            disabled={disabled}
            role={role}
            className={hasLabel ? 'ore-button-icon-with-label' : undefined}
          />
        )}
        {hasLabel && (
          <Typography
            type={typoType}
            role={role}
            shadow={hasShadow}
            align={linebreak ? 'center' : undefined}
            interactive
            disabled={disabled}
          >
            {linebreak ? labelNode : <EllipsisText>{labelNode}</EllipsisText>}
          </Typography>
        )}
      </div>
    </Pressable>
  );
}

/* ==================== 38. NineSliceButton ==================== */

export interface NineSliceButtonProps extends Omit<NineSlicePressableProps, 'isElevated'> {
  readonly Icon?: MenusIconName | React.ReactNode;
  readonly fullWidth?: boolean;
  readonly minWidth?: string | number;
}

/**
 * T1 Element #38: `NineSliceButton` (`index.js` `ime`/`ome`).
 * Elevated 9-slice button (`4.8rem` height / `4.4rem` pressed, `min-width: 14rem`).
 */
export function NineSliceButton({
  children,
  variant = 'secondary',
  Icon: iconProp,
  fullWidth = false,
  minWidth = '14rem',
  disabled = false,
  realms,
  className,
  style,
  ...rest
}: NineSliceButtonProps): React.ReactElement {
  return (
    <div className={cx('ore-ns-button-outer', fullWidth && 'ore-ns-button-outer--full')}>
      <NineSlicePressable
        variant={variant}
        isElevated
        disabled={disabled}
        realms={realms}
        className={cx('ore-ns-button', className)}
        style={{
          minWidth,
          width: fullWidth ? '100%' : undefined,
          ...style,
        }}
        {...rest}
      >
        <div className="ore-ns-button-inner">
          {iconProp && (
            <IconOrImage
              icon={iconProp}
              disabled={disabled}
              role={variant}
            />
          )}
          <Typography
            type={variant === 'destructive' ? 'destructiveButton' : 'secondaryButton'}
            role={variant}
            interactive
            disabled={disabled}
          >
            <EllipsisText>{children}</EllipsisText>
          </Typography>
        </div>
      </NineSlicePressable>
    </div>
  );
}

/* ==================== 39. IconButton ==================== */

export interface IconButtonProps {
  readonly children?: React.ReactNode;
  readonly icon?: MenusIconName;
  readonly role?: SemanticRoleOrInherit;
  readonly narrationText?: string;
  readonly inputLegend?: string | false;
  readonly disabled?: boolean;
  readonly selected?: boolean;
  readonly forceState?: InteractiveForcedState;
  readonly onClick?: () => void;
  readonly focusGridIndex?: number;
  readonly gamepadAlias?: string;
  readonly testId?: string;
  readonly className?: string;
  readonly style?: React.CSSProperties;
}

/**
 * T1 Element #39: `IconButton` (`index.js` `Im`).
 * 4rem x 4rem flat square toolbar icon button (expands to 4.8rem x 4.8rem on Touch).
 */
export function IconButton({
  children,
  icon,
  role = 'neutral',
  narrationText,
  inputLegend,
  disabled = false,
  selected = false,
  forceState,
  onClick,
  focusGridIndex,
  gamepadAlias,
  testId,
  className,
  style,
}: IconButtonProps): React.ReactElement {
  const resolvedRole = useSemanticRole(role);
  const bgClass = useSemanticTokenClasses(role, 'background', { interactive: true });
  const iconColor = resolvedRole === 'neutral20' ? '#1e1e1f' : undefined;
  return (
    <InteractivePrimitive
      disabled={disabled}
      selected={selected}
      forceState={forceState}
      onClick={onClick}
      focusGridIndex={focusGridIndex}
      gamepadAlias={gamepadAlias}
      narrationText={narrationText}
      inputLegend={inputLegend}
      data-testid={testId}
      className={cx('ore-icon-button', bgClass, className)}
      style={style}
    >
      <SemanticRoleProvider role={role}>
        <FocusBorder role={role} inset="edge" disabled={disabled} />
        {icon ? <Icon name={icon} role={role} color={iconColor} disabled={disabled} /> : children}
      </SemanticRoleProvider>
    </InteractivePrimitive>
  );
}

/* ==================== 40. SquareIconButton ==================== */

export interface SquareIconButtonProps extends Omit<PressableProps, 'fullWidth' | 'children'> {
  readonly children?: React.ReactNode;
  readonly icon?: MenusIconName;
}

/**
 * T1 Element #40: `SquareIconButton` (`index.js` `C_`).
 * 4.4rem x 4rem elevated/bevel square icon button wrapping `Pressable`.
 */
export function SquareIconButton({
  children,
  icon,
  variant = 'secondary',
  isElevated = true,
  disabled = false,
  containerClassName,
  ...rest
}: SquareIconButtonProps): React.ReactElement {
  return (
    <Pressable
      variant={variant}
      isElevated={isElevated}
      fullWidth={false}
      disabled={disabled}
      containerClassName={cx('ore-square-icon-button', containerClassName)}
      {...rest}
    >
      {icon ? <Icon name={icon} role={variant} disabled={disabled} /> : children}
    </Pressable>
  );
}

/* ==================== 41. NavigationActionButtons ==================== */

export interface NavButtonBaseProps {
  readonly onClick?: () => void;
  readonly gamepadAlias?: string;
  readonly disabled?: boolean;
  readonly light?: boolean;
  readonly showEmptySpaceWhenGamepad?: boolean;
  readonly focusGridIndex?: number;
  readonly narrationText?: string;
  readonly selected?: boolean;
  readonly testId?: string;
  readonly className?: string;
}

export function BackButton({
  onClick,
  gamepadAlias,
  disabled = false,
  light,
  showEmptySpaceWhenGamepad = false,
  focusGridIndex,
  narrationText = 'Back',
  testId = 'navigation-bar-layout-back-button',
  className,
}: NavButtonBaseProps): React.ReactElement {
  const { isGamepad } = useEffectiveInputMode();
  const inheritedRole = useSemanticRole('inherit');
  const role: SemanticRole = light === undefined ? inheritedRole : light ? 'neutral20' : 'neutral';

  return (
    <>
      {onClick && !disabled && (
        <Shortcut options={{ key: 'Escape', button: 'B', inputLegend: 'Back' }} onClick={onClick} />
      )}
      {isGamepad && showEmptySpaceWhenGamepad ? (
        <div style={{ width: '4rem', height: '4rem', visibility: 'hidden' }} aria-hidden="true" />
      ) : (
        <IconButton
          icon={isGamepad ? undefined : 'ChevronLeft'}
          role={role}
          disabled={disabled}
          onClick={onClick}
          gamepadAlias={gamepadAlias}
          focusGridIndex={focusGridIndex}
          narrationText={narrationText}
          testId={testId}
          className={className}
        >
          {isGamepad ? <ButtonIcon button="ButtonB" /> : undefined}
        </IconButton>
      )}
    </>
  );
}

export function CloseButton({
  onClick,
  gamepadAlias,
  disabled = false,
  light,
  focusGridIndex,
  narrationText = 'Close',
  testId = 'close-button',
  className,
}: NavButtonBaseProps): React.ReactElement {
  const inheritedRole = useSemanticRole('inherit');
  const role: SemanticRole = light === undefined ? inheritedRole : light ? 'neutral20' : 'neutral';
  return (
    <>
      {onClick && !disabled && (
        <Shortcut options={{ key: 'Escape', button: 'B', inputLegend: 'Close' }} onClick={onClick} />
      )}
      <IconButton
        icon="Cross"
        role={role}
        disabled={disabled}
        onClick={onClick}
        gamepadAlias={gamepadAlias}
        focusGridIndex={focusGridIndex}
        narrationText={narrationText}
        testId={testId}
        className={className}
      />
    </>
  );
}

export function MenuButton({ light, ...props }: NavButtonBaseProps): React.ReactElement {
  const inheritedRole = useSemanticRole('inherit');
  const role: SemanticRole = light === undefined ? inheritedRole : light ? 'neutral20' : 'neutral';
  return (
    <IconButton
      icon="Menu"
      role={role}
      narrationText={props.narrationText ?? 'Menu'}
      testId={props.testId ?? 'menu-button'}
      {...props}
    />
  );
}

export function DeleteButton(props: NavButtonBaseProps): React.ReactElement {
  return (
    <IconButton
      icon="Delete"
      role="destructive"
      narrationText={props.narrationText ?? 'Delete'}
      testId={props.testId ?? 'delete-button'}
      {...props}
    />
  );
}

export interface FriendsButtonProps extends NavButtonBaseProps {
  readonly friendsOnline?: number;
  readonly displayAmountOfOnlineFriends?: boolean;
}

export function FriendsButton({
  friendsOnline = 3,
  displayAmountOfOnlineFriends = true,
  light,
  disabled = false,
  selected = false,
  onClick,
  gamepadAlias,
  focusGridIndex,
  narrationText,
  testId = 'friends-button',
  className,
}: FriendsButtonProps): React.ReactElement {
  const inheritedRole = useSemanticRole('inherit');
  const role: SemanticRole = light === undefined ? inheritedRole : light ? 'neutral20' : 'neutral';
  const bgClass = useSemanticTokenClasses(role, 'background', { interactive: true });
  return (
    <InteractivePrimitive
      disabled={disabled}
      selected={selected}
      onClick={onClick}
      gamepadAlias={gamepadAlias}
      focusGridIndex={focusGridIndex}
      narrationText={narrationText ?? `Friends (${friendsOnline} online)`}
      data-testid={testId}
      className={cx('ore-nav-friends-btn', bgClass, className)}
    >
      <FocusBorder role={role} inset="edge" disabled={disabled} />
      <Icon name="Friends" role={role} color={role === 'neutral20' ? '#1e1e1f' : undefined} disabled={disabled} />
      {displayAmountOfOnlineFriends && (
        <span className="ore-nav-count-badge">{friendsOnline}</span>
      )}
    </InteractivePrimitive>
  );
}

export function DebugButton({ light, ...props }: NavButtonBaseProps): React.ReactElement {
  const inheritedRole = useSemanticRole('inherit');
  const role: SemanticRole = light === undefined ? inheritedRole : light ? 'neutral20' : 'neutral';
  return (
    <IconButton
      icon="Settings"
      role={role}
      narrationText={props.narrationText ?? 'Debug Drawer'}
      testId={props.testId ?? 'debug-button'}
      {...props}
    />
  );
}

export interface HelpButtonProps extends Omit<ButtonProps, 'Icon'> {
  readonly label?: string;
}

export function HelpButton({
  label = 'Help',
  testId = 'help-button',
  ...rest
}: HelpButtonProps & { readonly testId?: string }): React.ReactElement {
  return (
    <Button
      variant="secondary"
      Icon="ExternalLink"
      data-testid={testId}
      {...rest}
    >
      {label}
    </Button>
  );
}

/**
 * T1 Element #41: `NavigationActionButtons` (`Back`, `Close`, `Menu`, `Delete`, `Friends`, `Debug`, `Help`).
 */
export const NavigationActionButtons = {
  Back: BackButton,
  Close: CloseButton,
  Menu: MenuButton,
  Delete: DeleteButton,
  Friends: FriendsButton,
  Debug: DebugButton,
  Help: HelpButton,
};

/* ==================== 42. Link ==================== */

export interface LinkProps {
  readonly children?: React.ReactNode;
  readonly disabled?: boolean;
  readonly onClick?: () => void;
  readonly withUnderlinePolyfill?: boolean;
  readonly inputLegend?: string | false;
  readonly narrationText?: string;
  readonly role?: SemanticRoleOrInherit;
  readonly textDecorationColor?: string;
  readonly forceState?: InteractiveForcedState;
  readonly className?: string;
  readonly 'data-testid'?: string;
}

/**
 * T1 Element #42: `Link` (`index.js` `qf`).
 * Inline focusable text link with semantic color & underline/border-bottom polyfill.
 */
export function Link({
  children,
  disabled = false,
  onClick,
  withUnderlinePolyfill = true,
  inputLegend = 'Open Link',
  narrationText,
  role = 'neutral',
  textDecorationColor,
  forceState,
  className,
  'data-testid': dataTestId,
}: LinkProps): React.ReactElement {
  return (
    <InteractivePrimitive
      tag="span"
      role="link"
      disabled={disabled}
      forceState={forceState}
      onClick={onClick}
      inputLegend={inputLegend}
      narrationText={narrationText ?? (typeof children === 'string' ? `${children} . Link` : 'Link')}
      data-testid={dataTestId}
      className={cx(
        'ore-link',
        !withUnderlinePolyfill && 'ore-link-underline-css',
        className,
      )}
      style={textDecorationColor ? { textDecorationColor } : undefined}
    >
      <FocusBorder role={role} inset="inside" disabled={disabled} />
      <Typography
        type="body"
        tag="span"
        style={{ color: 'inherit' }}
      >
        {children}
      </Typography>
      {withUnderlinePolyfill && (
        <span
          aria-hidden="true"
          className="ore-link-underline-bar"
          style={textDecorationColor ? { borderBottomColor: textDecorationColor } : undefined}
        />
      )}
    </InteractivePrimitive>
  );
}

/* ==================== 43. TextFieldButton ==================== */

export interface TextFieldButtonProps {
  readonly label?: React.ReactNode;
  readonly placeholder?: string;
  readonly narrationText?: string;
  readonly role?: SemanticRole;
  readonly onClick?: () => void;
  readonly hasShadow?: boolean;
  readonly placeholderIcon?: MenusIconName;
  readonly gamepadAlias?: string;
  readonly disabled?: boolean;
  readonly forceState?: InteractiveForcedState;
  readonly className?: string;
}

/**
 * T1 Element #43: `TextFieldButton` (`index.js` `ij`).
 * 4.8rem recessed input-styled action trigger consuming all 4 `--textFieldButton*` tokens.
 */
export function TextFieldButton({
  label,
  placeholder = 'Select...',
  narrationText,
  role = 'neutral80',
  onClick,
  hasShadow = true,
  placeholderIcon,
  gamepadAlias,
  disabled = false,
  forceState,
  className,
}: TextFieldButtonProps): React.ReactElement {
  const bgClass = useSemanticTokenClasses(role, 'background', { interactive: true });
  const borderClass = useSemanticTokenClasses(role, 'border', { interactive: true });
  const shadowClass = useSemanticTokenClasses(role, 'shadow', { interactive: true });
  const hasLabel = label !== undefined && label !== null && label !== '';

  return (
    <InteractivePrimitive
      disabled={disabled}
      forceState={forceState}
      onClick={onClick}
      gamepadAlias={gamepadAlias}
      narrationText={narrationText ?? (typeof label === 'string' ? label : placeholder)}
      inputLegend="Edit"
      className={cx('menus ore-tf-button', bgClass, borderClass, className)}
    >
      <FocusBorder role={role} disabled={disabled} />
      {hasShadow && <div className={cx('ore-tf-button-shadow', shadowClass)} aria-hidden="true" />}
      <div className="ore-tf-button-inner">
        {placeholderIcon && <Icon name={placeholderIcon} role={role} disabled={disabled} />}
        <Typography
          type="body"
          role={role}
          variant={hasLabel ? 'regular' : 'dimmest'}
          disabled={disabled}
          overflowEllipsis
          style={{ flex: 1 }}
        >
          {hasLabel ? label : placeholder}
        </Typography>
      </div>
    </InteractivePrimitive>
  );
}
