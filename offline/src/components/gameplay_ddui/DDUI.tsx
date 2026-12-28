import React, { createContext, useCallback, useContext, useMemo, useState } from 'react';
import { buildPackUrl, resolveOreUrl } from '../../core/assets';
import {
  ContainerFixedGridLayout,
  ContainerLayout,
  GameplayPanel,
  GameplayScopeContainer,
  GameplayTypography,
  PanelCloseButton,
  PanelSpacing,
  PanelText,
} from './PanelsAndContainers';
import {
  ContainerProgressBar,
  ContainerText,
  ItemSlot,
} from './SlotsAndTooltips';
import {
  Dropdown,
  FlexPaddingContainer,
  FormSlider,
  FormSwitch,
  OreButton,
  ScrollView,
  TextField,
  type DropdownOption,
} from './ScrollingAndForms';
import { TradeOffer, TradeTier } from './ScreensAndWidgets';
import type {
  ContainerItemData,
  DDUIBindingRef,
  DDUINode,
  DDUIRootDocument,
  GameplayInputMode,
  ItemSlotVariant,
  TradeOfferData,
  TradeTierData,
} from './types';

/* ==================== DDUI Data Store & SourcePack Context ==================== */

export interface DDUISourcePackInfo {
  readonly pack: string;
  readonly isCreatorDataDriven: boolean;
}

const DDUISourcePackContext = createContext<DDUISourcePackInfo>({
  pack: '0575c61f-a5da-4b7f-9961-ffda2908861e',
  isCreatorDataDriven: true,
});

export function useDDUISourcePack(): DDUISourcePackInfo {
  return useContext(DDUISourcePackContext);
}

const DDUIHorizontalStackContext = createContext<boolean>(false);

export interface DDUIDataScopeValue {
  readonly rootData: Record<string, unknown>;
  readonly scopeSegments: readonly string[];
  readonly instanceId: string;
  readonly inputMode?: GameplayInputMode;
  readonly updatePath: (segments: readonly string[], value: unknown) => void;
  readonly emitAction: (path: string, kind: 'action' | 'closeAction') => void;
}

const DDUIDataScopeContext = createContext<DDUIDataScopeValue>({
  rootData: {},
  scopeSegments: [],
  instanceId: '0',
  updatePath: () => undefined,
  emitAction: () => undefined,
});

export function useDDUIDataScope(): DDUIDataScopeValue {
  return useContext(DDUIDataScopeContext);
}

/* ==================== Path Resolution Helpers ==================== */

const GETTER_SUFFIXES = new Set(['getString', 'getBoolean', 'getNumber', 'getObjectArray']);
const SETTER_SUFFIXES = new Set(['setString', 'setBoolean', 'setNumber']);
const ACTION_SUFFIXES = new Set(['action', 'closeAction']);

function isBindingRef(val: unknown): val is DDUIBindingRef {
  return (
    typeof val === 'object' &&
    val !== null &&
    ('$path' in val || '$relativePath' in val)
  );
}

function parsePathSegments(rawPath: string, instanceId: string): string[] {
  const interpolated = rawPath.replace(/\{instanceId\}/g, instanceId);
  const cleaned = interpolated.replace(/^\$\.?/, '');
  if (!cleaned) return [];
  return cleaned.split('.').filter(Boolean);
}

function getAtSegments(obj: unknown, segments: readonly string[]): unknown {
  let cur: unknown = obj;
  for (const seg of segments) {
    if (cur === null || cur === undefined) return undefined;
    if (Array.isArray(cur)) {
      const idx = Number(seg);
      cur = Number.isInteger(idx) ? cur[idx] : undefined;
    } else if (typeof cur === 'object') {
      cur = (cur as Record<string, unknown>)[seg];
    } else {
      return undefined;
    }
  }
  return cur;
}

function setAtSegments(
  root: Record<string, unknown>,
  segments: readonly string[],
  value: unknown,
): Record<string, unknown> {
  if (segments.length === 0) return root;
  const cloneContainer = (node: unknown, nextKey: string): unknown => {
    if (Array.isArray(node)) return [...node];
    if (node && typeof node === 'object') return { ...(node as Record<string, unknown>) };
    return /^\d+$/.test(nextKey) ? [] : {};
  };

  const out = { ...root };
  let cur: Record<string, unknown> | unknown[] = out;
  for (let i = 0; i < segments.length - 1; i++) {
    const seg = segments[i];
    const nextSeg = segments[i + 1];
    if (Array.isArray(cur)) {
      const idx = Number(seg);
      const next = cloneContainer(cur[idx], nextSeg);
      cur[idx] = next;
      cur = next as Record<string, unknown> | unknown[];
    } else {
      const next = cloneContainer(cur[seg], nextSeg);
      cur[seg] = next;
      cur = next as Record<string, unknown> | unknown[];
    }
  }

  const last = segments[segments.length - 1];
  if (Array.isArray(cur)) {
    cur[Number(last)] = value;
  } else {
    cur[last] = value;
  }
  return out;
}

function resolveBindingTarget(
  scope: DDUIDataScopeValue,
  ref: DDUIBindingRef,
): readonly string[] {
  if (typeof ref.$path === 'string') {
    return parsePathSegments(ref.$path, scope.instanceId);
  }
  if (typeof ref.$relativePath === 'string') {
    return [
      ...scope.scopeSegments,
      ...parsePathSegments(ref.$relativePath, scope.instanceId),
    ];
  }
  return scope.scopeSegments;
}

function resolveDDUIValue(scope: DDUIDataScopeValue, raw: unknown): unknown {
  if (!isBindingRef(raw)) return raw;
  const segments = resolveBindingTarget(scope, raw);
  if (segments.length === 0) return scope.rootData;

  const last = segments[segments.length - 1];
  const parentSegments = segments.slice(0, -1);

  if (GETTER_SUFFIXES.has(last)) {
    const exact = getAtSegments(scope.rootData, segments);
    const val = exact !== undefined ? exact : getAtSegments(scope.rootData, parentSegments);
    if (typeof val === 'function') return (val as () => unknown)();
    return val;
  }

  if (SETTER_SUFFIXES.has(last)) {
    return (nextVal: unknown) => {
      const exactParent = getAtSegments(scope.rootData, parentSegments);
      if (exactParent && typeof exactParent === 'object' && last in (exactParent as Record<string, unknown>)) {
        const fn = (exactParent as Record<string, unknown>)[last];
        if (typeof fn === 'function') {
          (fn as (v: unknown) => void)(nextVal);
          return;
        }
      }
      scope.updatePath(parentSegments, nextVal);
    };
  }

  if (ACTION_SUFFIXES.has(last)) {
    const fullPath = `$.${segments.join('.')}`;
    return () => {
      const exact = getAtSegments(scope.rootData, segments);
      if (typeof exact === 'function') {
        (exact as () => void)();
      }
      scope.emitAction(fullPath, last === 'closeAction' ? 'closeAction' : 'action');
    };
  }

  return getAtSegments(scope.rootData, segments);
}

function resolveDDUIImageUrl(src?: string, requestedPack?: string): string {
  if (!src) return '';
  if (src.includes('://') || src.startsWith('/')) {
    return resolveOreUrl(src);
  }
  return buildPackUrl(src, requestedPack || undefined);
}

/* ==================== Control Flow (3: context, context_list, visibility) ==================== */

export interface DDUIContextProps {
  readonly data?: DDUIBindingRef | Record<string, unknown>;
  readonly children?: React.ReactNode;
}

export function DDUIContext({ data, children }: DDUIContextProps): React.ReactElement {
  const parent = useDDUIDataScope();
  const nextScope = useMemo<DDUIDataScopeValue>(() => {
    if (!data) return parent;
    if (isBindingRef(data)) {
      return {
        ...parent,
        scopeSegments: resolveBindingTarget(parent, data),
      };
    }
    return {
      ...parent,
      rootData: data,
      scopeSegments: [],
    };
  }, [parent, data]);

  return (
    <DDUIDataScopeContext.Provider value={nextScope}>
      {children}
    </DDUIDataScopeContext.Provider>
  );
}

export interface DDUIContextListProps {
  readonly data?: DDUIBindingRef | readonly unknown[];
  readonly renderItem?: (index: number) => React.ReactNode;
  readonly children?: React.ReactNode;
}

export function DDUIContextList({
  data,
  renderItem,
  children,
}: DDUIContextListProps): React.ReactElement {
  const parent = useDDUIDataScope();

  const { baseSegments, items } = useMemo(() => {
    if (Array.isArray(data)) {
      return { baseSegments: parent.scopeSegments, items: data as readonly unknown[] };
    }
    if (isBindingRef(data)) {
      const segs = resolveBindingTarget(parent, data);
      const arr = getAtSegments(parent.rootData, segs);
      return {
        baseSegments: segs,
        items: Array.isArray(arr) ? arr : [],
      };
    }
    return { baseSegments: parent.scopeSegments, items: [] as readonly unknown[] };
  }, [parent, data]);

  return (
    <>
      {items.map((item, idx) => {
        const itemScope: DDUIDataScopeValue = Array.isArray(data)
          ? {
              ...parent,
              rootData:
                item && typeof item === 'object' ? (item as Record<string, unknown>) : { value: item },
              scopeSegments: [],
            }
          : {
              ...parent,
              scopeSegments: [...baseSegments, String(idx)],
            };

        return (
          <DDUIDataScopeContext.Provider key={idx} value={itemScope}>
            {renderItem ? renderItem(idx) : children}
          </DDUIDataScopeContext.Provider>
        );
      })}
    </>
  );
}

export interface DDUIVisibilityProps {
  readonly visible?: boolean | null;
  readonly children?: React.ReactNode;
}

export function DDUIVisibility({ visible, children }: DDUIVisibilityProps): React.ReactElement | null {
  // Matches official Bedrock DDUI: null/undefined defaults to visible=true; explicit false unmounts
  if (visible === false) return null;
  return <>{children}</>;
}

/* ==================== Creator minecraft:form_* Components (13) ==================== */

export interface DDUIFormPanelProps {
  readonly colorMode?: string;
  readonly stacked?: boolean;
  readonly inline?: boolean;
  readonly inputMode?: GameplayInputMode;
  readonly children?: React.ReactNode;
}

export function DDUIFormPanel({
  colorMode,
  stacked = false,
  inline = true,
  inputMode,
  children,
}: DDUIFormPanelProps): React.ReactElement {
  const scope = colorMode && colorMode.trim() !== '' ? colorMode : 'modalForm';
  const panel = (
    <GameplayPanel
      colorMode={scope}
      stacked={stacked}
      inputMode={inputMode}
      className="gd-ddui-form-panel"
    >
      {children}
    </GameplayPanel>
  );

  if (inline) {
    return (
      <GameplayScopeContainer colorMode={scope} inputMode={inputMode}>
        <div className="gd-ddui-form-backdrop">{panel}</div>
      </GameplayScopeContainer>
    );
  }
  return panel;
}

export interface DDUIFormTextProps {
  readonly text?: string;
  readonly type?: 'body' | 'header';
  readonly multiline?: boolean;
  readonly styleId?: string;
}

export function DDUIFormText({
  text = '',
  type = 'body',
  multiline = false,
  styleId,
}: DDUIFormTextProps): React.ReactElement {
  const el = (
    <div className="gd-ddui-form-text-wrap">
      <PanelText text={text} type={type} multiline={multiline} />
    </div>
  );
  return styleId ? <div className={styleId}>{el}</div> : el;
}

export function DDUIFormSpacing(): React.ReactElement {
  return <PanelSpacing />;
}

export interface DDUIFormCloseButtonProps {
  readonly onClick?: () => void;
}

export function DDUIFormCloseButton({ onClick }: DDUIFormCloseButtonProps): React.ReactElement {
  return <PanelCloseButton onClick={onClick} soundEffectPressed="random.click" />;
}

export interface DDUIFormTextFieldProps {
  readonly disabled?: boolean;
  readonly label?: string;
  readonly value?: string;
  readonly onChange?: (value: string) => void;
  readonly description?: string;
  readonly tooltip?: string;
  readonly styleId?: string;
  readonly 'data-testid'?: string;
}

export function DDUIFormTextField({
  disabled = false,
  label,
  value = '',
  onChange,
  description,
  tooltip,
  styleId,
  'data-testid': testId,
}: DDUIFormTextFieldProps): React.ReactElement {
  const el = (
    <TextField
      disabled={disabled}
      label={label}
      value={value}
      onChange={onChange}
      description={description}
      tooltip={tooltip}
      maxLength={5000}
      data-testid={testId}
    />
  );
  return styleId ? <div className={styleId}>{el}</div> : el;
}

export interface DDUIFormSwitchProps {
  readonly disabled?: boolean;
  readonly title?: string;
  readonly value?: boolean;
  readonly description?: string;
  readonly tooltip?: string;
  readonly onChange?: (value: boolean) => void;
  readonly styleId?: string;
  readonly 'data-testid'?: string;
}

export function DDUIFormSwitch({
  disabled = false,
  title,
  value = false,
  description,
  tooltip,
  onChange,
  styleId,
  'data-testid': testId,
}: DDUIFormSwitchProps): React.ReactElement {
  const el = (
    <FormSwitch
      disabled={disabled}
      title={title}
      value={value}
      description={description}
      tooltip={tooltip}
      onChange={onChange}
      data-testid={testId}
    />
  );
  return styleId ? <div className={styleId}>{el}</div> : el;
}

export interface DDUIFormSliderProps {
  readonly disabled?: boolean;
  readonly title?: string;
  readonly value?: number;
  readonly onChange?: (value: number) => void;
  readonly description?: string;
  readonly minValue?: number;
  readonly maxValue?: number;
  readonly step?: number;
  readonly fixedFormatDigits?: number;
  readonly tooltip?: string;
  readonly styleId?: string;
  readonly 'data-testid'?: string;
}

export function DDUIFormSlider({
  disabled = false,
  title,
  value = 0,
  onChange,
  description,
  minValue = 0,
  maxValue = 100,
  step = 1,
  fixedFormatDigits,
  tooltip,
  styleId,
  'data-testid': testId,
}: DDUIFormSliderProps): React.ReactElement {
  const safeStep = step && step > 0 ? step : 1;
  const el = (
    <FormSlider
      disabled={disabled}
      title={title}
      value={value ?? 0}
      range={[minValue ?? 0, maxValue ?? 100]}
      step={safeStep}
      fixedFormatDigits={fixedFormatDigits}
      description={description}
      tooltip={tooltip}
      onChange={onChange}
      data-testid={testId}
    />
  );
  return styleId ? <div className={styleId}>{el}</div> : el;
}

export interface DDUIFormDropdownProps {
  readonly disabled?: boolean;
  readonly label?: string;
  readonly value?: number | string;
  readonly onChange?: (value: number | string) => void;
  readonly options?: readonly DropdownOption<number | string>[];
  readonly description?: string;
  readonly tooltip?: string;
  readonly styleId?: string;
  readonly visible?: boolean;
  readonly 'data-testid'?: string;
}

export function DDUIFormDropdown({
  disabled = false,
  label,
  value,
  onChange,
  options = [],
  description,
  tooltip,
  styleId,
  visible = true,
  'data-testid': testId,
}: DDUIFormDropdownProps): React.ReactElement | null {
  if (visible === false) return null;
  const el = (
    <Dropdown
      disabled={disabled}
      label={label}
      value={value}
      options={options ?? []}
      description={description}
      tooltip={tooltip}
      onChange={onChange}
      data-testid={testId}
    />
  );
  return styleId ? <div className={styleId}>{el}</div> : el;
}

export interface DDUIFormButtonProps {
  readonly disabled?: boolean;
  readonly label?: string;
  readonly onClick?: () => void;
  readonly tooltip?: string;
  readonly imageSrc?: string;
  readonly imagePackId?: string;
  readonly styleId?: string;
  readonly type?: 'vertical' | 'horizontal';
  readonly 'data-testid'?: string;
}

export function DDUIFormButton({
  disabled = false,
  label = '',
  onClick,
  tooltip,
  imageSrc,
  imagePackId,
  styleId,
  type,
  'data-testid': testId,
}: DDUIFormButtonProps): React.ReactElement {
  const inHorizontalStack = useContext(DDUIHorizontalStackContext);
  const isHorizontal = type === 'horizontal' || inHorizontalStack;
  const resolvedImg = imageSrc ? resolveDDUIImageUrl(imageSrc, imagePackId) : undefined;

  const content = (
    <div
      className={[
        isHorizontal ? 'gd-ddui-form-button-wrap--horizontal' : 'gd-ddui-form-button-wrap',
        styleId ?? '',
      ]
        .filter(Boolean)
        .join(' ')}
    >
      <OreButton
        variant="secondary"
        disabled={disabled}
        onClick={onClick}
        tooltip={tooltip}
        imgSrc={resolvedImg}
        data-testid={testId}
      >
        {label}
      </OreButton>
    </div>
  );
  return content;
}

export interface DDUIFormDividerProps {
  readonly styleId?: string;
}

export function DDUIFormDivider({ styleId }: DDUIFormDividerProps): React.ReactElement {
  return <div className={['gd-ddui-form-divider', styleId ?? ''].filter(Boolean).join(' ')} />;
}

export interface DDUIFormScrollViewProps {
  readonly children?: React.ReactNode;
  readonly floating?: boolean;
  readonly size?: 'small' | 'default';
  readonly inputMode?: GameplayInputMode;
}

export function DDUIFormScrollView({
  children,
  floating = true,
  size = 'default',
  inputMode,
}: DDUIFormScrollViewProps): React.ReactElement {
  return (
    <ScrollView
      floating={floating}
      inputMode={inputMode}
      className={[
        'gd-ddui-form-scrollview',
        size === 'small' ? 'gd-ddui-form-scrollview--small' : '',
      ]
        .filter(Boolean)
        .join(' ')}
    >
      {children}
    </ScrollView>
  );
}

export interface DDUIFormImageProps {
  readonly src?: string;
  readonly pack?: string;
  readonly width?: number;
  readonly tooltip?: string;
  readonly onClick?: () => void;
  readonly clickable?: boolean;
  readonly 'data-testid'?: string;
}

export function DDUIFormImage({
  src = '',
  pack,
  width = 1,
  tooltip,
  onClick,
  clickable = false,
  'data-testid': testId,
}: DDUIFormImageProps): React.ReactElement {
  const pct = width > 0 && width <= 1 ? `${Math.round(width * 100)}%` : '100%';
  const resolved = resolveDDUIImageUrl(src, pack);

  return (
    <div className="gd-ddui-form-image-wrap" title={tooltip} data-testid={testId}>
      <img
        src={resolved}
        alt={tooltip ?? src}
        className={['gd-ddui-form-image', clickable ? 'gd-ddui-form-image--clickable' : '']
          .filter(Boolean)
          .join(' ')}
        style={{ width: pct }}
        onClick={clickable ? onClick : undefined}
      />
    </div>
  );
}

export interface DDUIFormHorizontalStackProps {
  readonly children?: React.ReactNode;
}

export function DDUIFormHorizontalStack({
  children,
}: DDUIFormHorizontalStackProps): React.ReactElement {
  return (
    <DDUIHorizontalStackContext.Provider value={true}>
      <FlexPaddingContainer className="gd-ddui-horizontal-stack">
        {children}
      </FlexPaddingContainer>
    </DDUIHorizontalStackContext.Provider>
  );
}

/* ==================== Legacy / Internal Container & Trade DDUI (12) ==================== */

export function DDUIPanel({
  children,
  colorMode,
  style,
}: {
  readonly children?: React.ReactNode;
  readonly colorMode?: string;
  readonly style?: React.CSSProperties;
}): React.ReactElement {
  return (
    <GameplayPanel colorMode={colorMode} style={style}>
      {children}
    </GameplayPanel>
  );
}

export function DDUIPanelText({
  text = '',
  type = 'body',
  multiline = false,
}: {
  readonly text?: string;
  readonly type?: 'body' | 'header';
  readonly multiline?: boolean;
}): React.ReactElement {
  return <PanelText text={text} type={type} multiline={multiline} />;
}

export function DDUIPanelSpacing(): React.ReactElement {
  return <PanelSpacing />;
}

export function DDUIPanelCloseButton({
  onClick,
}: {
  readonly onClick?: () => void;
}): React.ReactElement {
  const { isCreatorDataDriven } = useDDUISourcePack();
  return (
    <PanelCloseButton
      onClick={onClick}
      soundEffectPressed={isCreatorDataDriven ? 'random.click' : undefined}
    />
  );
}

export function DDUIContainerLayout({
  children,
  horizontal = false,
}: {
  readonly children?: React.ReactNode;
  readonly horizontal?: boolean;
}): React.ReactElement {
  return <ContainerLayout horizontal={horizontal}>{children}</ContainerLayout>;
}

export function DDUIContainerFixedGridLayout({
  children,
  columns = 9,
  rows = 3,
}: {
  readonly children?: React.ReactNode;
  readonly columns?: number;
  readonly rows?: number;
}): React.ReactElement {
  return (
    <ContainerFixedGridLayout columns={columns} rows={rows}>
      {children}
    </ContainerFixedGridLayout>
  );
}

export function DDUIContainerSlot({
  variant = 'input',
  x,
  y,
  item,
}: {
  readonly variant?: ItemSlotVariant;
  readonly x?: number;
  readonly y?: number;
  readonly item?: ContainerItemData;
}): React.ReactElement {
  return <ItemSlot variant={variant} x={x} y={y} item={item} />;
}

export function DDUIContainerProgressBar({
  value = 0,
  x,
  y,
  visible = true,
}: {
  readonly value?: number;
  readonly x?: number;
  readonly y?: number;
  readonly visible?: boolean;
}): React.ReactElement | null {
  return <ContainerProgressBar value={value} x={x} y={y} visible={visible} />;
}

export function DDUIContainerText({
  text = '',
  x,
  y,
  hidden = false,
}: {
  readonly text?: string;
  readonly x?: number;
  readonly y?: number;
  readonly hidden?: boolean;
}): React.ReactElement {
  return <ContainerText text={text} x={x} y={y} hidden={hidden} />;
}

export function DDUITradeTier({
  tradeTier,
  children,
}: {
  readonly tradeTier?: TradeTierData;
  readonly children?: React.ReactNode;
}): React.ReactElement {
  return (
    <TradeTier
      tradeTier={
        tradeTier ?? { tierName: 'Novice', isTierVisible: true, isTierUnlocked: true }
      }
    >
      {children}
    </TradeTier>
  );
}

export function DDUITradeOffer({
  tradeOffer,
}: {
  readonly tradeOffer?: TradeOfferData;
}): React.ReactElement {
  return (
    <TradeOffer
      tradeOffer={
        tradeOffer ?? {
          buyAItemId: 'emerald',
          buyAItemName: 'Emerald',
          buyAItemAmount: 1,
          sellItemId: 'bread',
          sellItemName: 'Bread',
          sellItemAmount: 6,
          playerHasItemsForTrade: true,
        }
      }
    />
  );
}

export function DDUITestSourcePack(): React.ReactElement {
  const { pack, isCreatorDataDriven } = useDDUISourcePack();
  return (
    <PanelText text={`${pack}. CreatorDataDriven: ${String(isCreatorDataDriven)}`} />
  );
}

/* ==================== Next-Gen Dot-Notation Solid DDUI (6) ==================== */

export interface DDUIFormDotPanelProps {
  readonly style_id?: string;
  readonly children?: React.ReactNode;
  readonly inputMode?: GameplayInputMode;
}

export function DDUIFormDotPanel({
  style_id = 'modalForm',
  children,
  inputMode,
}: DDUIFormDotPanelProps): React.ReactElement {
  return (
    <GameplayScopeContainer colorMode={style_id} inputMode={inputMode}>
      <div className="gd-solid-panel">
        <div className="gd-solid-panel-slot">{children}</div>
      </div>
    </GameplayScopeContainer>
  );
}

export function DDUIFormDotText({ text = '' }: { readonly text?: string }): React.ReactElement {
  return (
    <div className="gd-solid-panel-text">
      <GameplayTypography text={text} />
    </div>
  );
}

export function DDUIFormDotSpacing(): React.ReactElement {
  return <div className="gd-solid-panel-spacing" />;
}

export function DDUIFormDotCloseButton({
  onClick,
}: {
  readonly onClick?: () => void;
}): React.ReactElement {
  return (
    <button
      type="button"
      className="gd-solid-panel-close"
      aria-label="Close"
      onClick={onClick}
    >
      x
    </button>
  );
}

export interface DDUIPrimitiveCheckboxProps {
  readonly checked?: boolean;
  readonly disabled?: boolean;
  readonly onChange?: (checked: boolean) => void;
}

export function DDUIPrimitiveCheckbox({
  checked = false,
  disabled = false,
  onChange,
}: DDUIPrimitiveCheckboxProps): React.ReactElement {
  const [internalChecked, setInternalChecked] = useState(checked);
  const isControlled = onChange !== undefined;
  const activeChecked = isControlled ? checked : internalChecked;

  return (
    <button
      type="button"
      role="checkbox"
      aria-checked={activeChecked}
      disabled={disabled}
      className="gd-solid-checkbox"
      onClick={() => {
        if (disabled) return;
        const next = !activeChecked;
        if (!isControlled) setInternalChecked(next);
        onChange?.(next);
      }}
    >
      <div
        className={[
          'gd-solid-checkbox-box',
          activeChecked ? 'gd-solid-checkbox-box--checked' : '',
          disabled ? 'gd-solid-checkbox-box--disabled' : '',
        ]
          .filter(Boolean)
          .join(' ')}
      >
        {activeChecked && (
          <div
            className="gd-solid-checkbox-check"
            style={{
              backgroundImage: `url(${
                disabled
                  ? '/hbui/assets/checkGrey-a9d8c1986ac15e9d8b5f.png'
                  : '/hbui/assets/checkWhite-bcfbfc531a61d1dd813c.png'
              })`,
            }}
          />
        )}
      </div>
    </button>
  );
}

export interface DDUIFormDotTextFieldProps {
  readonly value?: string;
  readonly label?: string;
  readonly max_length?: number;
  readonly disabled?: boolean;
  readonly icon?: '' | 'search';
  readonly onChange?: (value: string) => void;
}

export function DDUIFormDotTextField({
  value = '',
  label = '',
  max_length,
  disabled = false,
  icon = '',
  onChange,
}: DDUIFormDotTextFieldProps): React.ReactElement {
  const [internalVal, setInternalVal] = useState(value);
  const isControlled = onChange !== undefined;
  const currentVal = isControlled ? value : internalVal;

  const [hovered, setHovered] = useState(false);
  const [editing, setEditing] = useState(false);
  const isFilled = currentVal.length > 0;

  return (
    <div className="gd-solid-textfield">
      <div
        className={[
          'gd-solid-textfield-field',
          isFilled ? 'gd-solid-textfield-field--filled' : '',
          hovered && !disabled ? 'gd-solid-textfield-field--hovered' : '',
          editing ? 'gd-solid-textfield-field--editing' : '',
          disabled ? 'gd-solid-textfield-field--disabled' : '',
        ]
          .filter(Boolean)
          .join(' ')}
        onMouseEnter={() => setHovered(true)}
        onMouseLeave={() => setHovered(false)}
      >
        {icon === 'search' && <div className="gd-solid-textfield-search-icon" />}
        <div className="gd-solid-textfield-entry">
          {!isFilled && !editing && label && (
            <div className="gd-textfield-placeholder">{label}</div>
          )}
          <input
            type="text"
            className="gd-textfield-input"
            value={currentVal}
            disabled={disabled}
            maxLength={max_length && max_length > 0 ? max_length : undefined}
            onFocus={() => setEditing(true)}
            onBlur={() => setEditing(false)}
            onChange={(e) => {
              const next = e.target.value;
              if (!isControlled) setInternalVal(next);
              onChange?.(next);
            }}
          />
        </div>
      </div>
    </div>
  );
}

/* ==================== Complete 34-Component DDUI Registry ==================== */

export const DDUI_COMPONENT_REGISTRY: Readonly<Record<string, React.ComponentType<Record<string, unknown>>>> = {
  // Control flow (3 + legacy aliases)
  'minecraft:context': DDUIContext as React.ComponentType<Record<string, unknown>>,
  Context: DDUIContext as React.ComponentType<Record<string, unknown>>,
  'minecraft:context_list': DDUIContextList as React.ComponentType<Record<string, unknown>>,
  'Context.List': DDUIContextList as React.ComponentType<Record<string, unknown>>,
  'minecraft:visibility': DDUIVisibility as React.ComponentType<Record<string, unknown>>,
  // Creator minecraft:form_* (13)
  'minecraft:form_panel': DDUIFormPanel as React.ComponentType<Record<string, unknown>>,
  'minecraft:form_text': DDUIFormText as React.ComponentType<Record<string, unknown>>,
  'minecraft:form_spacing': DDUIFormSpacing as React.ComponentType<Record<string, unknown>>,
  'minecraft:form_close_button': DDUIFormCloseButton as React.ComponentType<Record<string, unknown>>,
  'minecraft:form_textfield': DDUIFormTextField as React.ComponentType<Record<string, unknown>>,
  'minecraft:form_switch': DDUIFormSwitch as React.ComponentType<Record<string, unknown>>,
  'minecraft:form_slider': DDUIFormSlider as React.ComponentType<Record<string, unknown>>,
  'minecraft:form_dropdown': DDUIFormDropdown as React.ComponentType<Record<string, unknown>>,
  'minecraft:form_button': DDUIFormButton as React.ComponentType<Record<string, unknown>>,
  'minecraft:form_divider': DDUIFormDivider as React.ComponentType<Record<string, unknown>>,
  'minecraft:form_scroll_view': DDUIFormScrollView as React.ComponentType<Record<string, unknown>>,
  'minecraft:form_image': DDUIFormImage as React.ComponentType<Record<string, unknown>>,
  'minecraft:form_horizontal_stack': DDUIFormHorizontalStack as React.ComponentType<Record<string, unknown>>,
  // Legacy / Internal Container & Trade DDUI (12)
  Panel: DDUIPanel as React.ComponentType<Record<string, unknown>>,
  'Panel.Text': DDUIPanelText as React.ComponentType<Record<string, unknown>>,
  'Panel.Spacing': DDUIPanelSpacing as React.ComponentType<Record<string, unknown>>,
  'Panel.CloseButton': DDUIPanelCloseButton as React.ComponentType<Record<string, unknown>>,
  'Container.Layout': DDUIContainerLayout as React.ComponentType<Record<string, unknown>>,
  'Container.FixedGridLayout': DDUIContainerFixedGridLayout as React.ComponentType<Record<string, unknown>>,
  'Container.Slot': DDUIContainerSlot as React.ComponentType<Record<string, unknown>>,
  'Container.ProgressBar': DDUIContainerProgressBar as React.ComponentType<Record<string, unknown>>,
  'Container.Text': DDUIContainerText as React.ComponentType<Record<string, unknown>>,
  'Trade.Tier': DDUITradeTier as React.ComponentType<Record<string, unknown>>,
  'Trade.Offer': DDUITradeOffer as React.ComponentType<Record<string, unknown>>,
  'Test.SourcePack': DDUITestSourcePack as React.ComponentType<Record<string, unknown>>,
  // Next-gen Solid dot-notation DDUI (6)
  'minecraft:form.panel': DDUIFormDotPanel as React.ComponentType<Record<string, unknown>>,
  'minecraft:form.text': DDUIFormDotText as React.ComponentType<Record<string, unknown>>,
  'minecraft:form.spacing': DDUIFormDotSpacing as React.ComponentType<Record<string, unknown>>,
  'minecraft:form.close_button': DDUIFormDotCloseButton as React.ComponentType<Record<string, unknown>>,
  'minecraft:primitive_checkbox': DDUIPrimitiveCheckbox as React.ComponentType<Record<string, unknown>>,
  'minecraft:form.textfield': DDUIFormDotTextField as React.ComponentType<Record<string, unknown>>,
};

/* ==================== DDUIRenderer (Full minecraft:ui-root Tree Renderer) ==================== */

function collectRawAttribs(node: DDUINode): Record<string, unknown> {
  const merged: Record<string, unknown> = {};
  for (const [k, v] of Object.entries(node)) {
    if (k !== 'component' && k !== 'children' && k !== 'attribs' && k !== 'dynamicAttribs') {
      merged[k] = v;
    }
  }
  if (node.attribs) {
    Object.assign(merged, node.attribs);
  } else if (node.dynamicAttribs) {
    try {
      const parsed = JSON.parse(node.dynamicAttribs) as Record<string, unknown>;
      Object.assign(merged, parsed);
    } catch {
      // ignore malformed dynamicAttribs
    }
  }
  return merged;
}

function DDUINodeView({ node }: { readonly node: DDUINode }): React.ReactElement | null {
  const scope = useDDUIDataScope();
  const compName = node.component;
  if (!compName) {
    return node.text ? <>{node.text}</> : null;
  }

  const rawAttribs = collectRawAttribs(node);

  // Special handling for context / context_list so `data` stays a raw DDUIBindingRef
  if (compName === 'minecraft:context' || compName === 'Context') {
    return (
      <DDUIContext data={rawAttribs.data as DDUIBindingRef | Record<string, unknown> | undefined}>
        {node.children?.map((child, idx) => (
          <DDUINodeView key={idx} node={child} />
        ))}
      </DDUIContext>
    );
  }

  if (compName === 'minecraft:context_list' || compName === 'Context.List') {
    return (
      <DDUIContextList
        data={rawAttribs.data as DDUIBindingRef | readonly unknown[] | undefined}
        renderItem={() =>
          node.children?.map((child, idx) => <DDUINodeView key={idx} node={child} />)
        }
      />
    );
  }

  const Comp = DDUI_COMPONENT_REGISTRY[compName];
  if (!Comp) {
    return (
      <div style={{ padding: '0.4rem', border: '0.1rem dashed #ff8080', color: '#ff8080', fontSize: '1.2rem' }}>
        Unknown DDUI component: {compName}
      </div>
    );
  }

  const resolvedProps: Record<string, unknown> = {};
  for (const [k, v] of Object.entries(rawAttribs)) {
    resolvedProps[k] = resolveDDUIValue(scope, v);
  }
  if (scope.inputMode !== undefined && (compName === 'minecraft:form_panel' || compName === 'minecraft:form_scroll_view' || compName === 'minecraft:form.panel')) {
    resolvedProps.inputMode = scope.inputMode;
  }

  const renderedChildren = node.children?.map((child, idx) => (
    <DDUINodeView key={idx} node={child} />
  ));

  return <Comp {...resolvedProps}>{renderedChildren}</Comp>;
}

export interface DDUIRendererProps {
  readonly document: DDUIRootDocument;
  readonly data?: Record<string, unknown>;
  readonly instanceId?: string;
  readonly sourcePack?: string;
  readonly isCreatorDataDriven?: boolean;
  readonly inputMode?: GameplayInputMode;
  readonly onDataChange?: (nextData: Record<string, unknown>) => void;
  readonly onAction?: (actionPath: string, kind: 'action' | 'closeAction') => void;
  readonly onClose?: () => void;
}

export function DDUIRenderer({
  document: doc,
  data: controlledData,
  instanceId = '0',
  sourcePack = '0575c61f-a5da-4b7f-9961-ffda2908861e',
  isCreatorDataDriven = true,
  inputMode,
  onDataChange,
  onAction,
  onClose,
}: DDUIRendererProps): React.ReactElement {
  const [internalData, setInternalData] = useState<Record<string, unknown>>(
    () => controlledData ?? {},
  );
  const effectiveData = onDataChange && controlledData ? controlledData : internalData;

  const updatePath = useCallback(
    (segments: readonly string[], value: unknown) => {
      const next = setAtSegments(effectiveData, segments, value);
      if (!onDataChange) {
        setInternalData(next);
      }
      onDataChange?.(next);
    },
    [effectiveData, onDataChange],
  );

  const emitAction = useCallback(
    (path: string, kind: 'action' | 'closeAction') => {
      onAction?.(path, kind);
      if (kind === 'closeAction') {
        onClose?.();
      }
    },
    [onAction, onClose],
  );

  const scopeValue = useMemo<DDUIDataScopeValue>(
    () => ({
      rootData: effectiveData,
      scopeSegments: [],
      instanceId,
      inputMode,
      updatePath,
      emitAction,
    }),
    [effectiveData, instanceId, inputMode, updatePath, emitAction],
  );

  const sourcePackValue = useMemo<DDUISourcePackInfo>(
    () => ({ pack: sourcePack, isCreatorDataDriven }),
    [sourcePack, isCreatorDataDriven],
  );

  const root = doc['minecraft:ui-root'];

  return (
    <DDUISourcePackContext.Provider value={sourcePackValue}>
      <DDUIDataScopeContext.Provider value={scopeValue}>
        <div data-ddui-root={root.description.identifier} style={{ width: '100%' }}>
          {root.layout.map((node, idx) => (
            <DDUINodeView key={idx} node={node} />
          ))}
        </div>
      </DDUIDataScopeContext.Provider>
    </DDUISourcePackContext.Provider>
  );
}

/* ==================== Real Bedrock 1.26.71 DDUI Root Templates ==================== */

/** Official Bedrock 1.26.71 `minecraft:custom_form` DDUI template. */
export const DDUI_TEMPLATE_CUSTOM_FORM: DDUIRootDocument = {
  format_version: '1.21.130',
  'minecraft:ui-root': {
    description: { identifier: 'minecraft:custom_form' },
    attribs: { root_point: 'minecraft:screen' },
    layout: [
      {
        component: 'minecraft:context',
        attribs: { data: { $path: '$.minecraft.custom_form_data_{instanceId}' } },
        children: [
          {
            component: 'minecraft:form_panel',
            attribs: { colorMode: { $relativePath: '$.style_id.getString' }, stacked: false },
            children: [
              {
                component: 'minecraft:form_text',
                attribs: { type: 'header', text: { $relativePath: '$.title.getString' } },
              },
              {
                component: 'minecraft:visibility',
                attribs: { visible: { $relativePath: '$.top_close_button_visible.getBoolean' } },
                children: [
                  {
                    component: 'minecraft:form_close_button',
                    attribs: { onClick: { $relativePath: '$.closeButton.onClick.closeAction' } },
                  },
                ],
              },
              { component: 'minecraft:form_spacing' },
              {
                component: 'minecraft:form_scroll_view',
                attribs: { size: 'small' },
                children: [
                  {
                    component: 'minecraft:context_list',
                    attribs: { data: { $relativePath: '$.layout' } },
                    children: [
                      {
                        component: 'minecraft:visibility',
                        attribs: { visible: { $relativePath: '$.visible.getBoolean' } },
                        children: [
                          {
                            component: 'minecraft:visibility',
                            attribs: { visible: { $relativePath: '$.button_visible.getBoolean' } },
                            children: [
                              {
                                component: 'minecraft:form_button',
                                attribs: {
                                  disabled: { $relativePath: '$.disabled.getBoolean' },
                                  onClick: { $relativePath: '$.onClick.action' },
                                  label: { $relativePath: '$.label.getString' },
                                  tooltip: { $relativePath: '$.tooltip.getString' },
                                  imageSrc: { $relativePath: '$.image_src.getString' },
                                  imagePackId: { $relativePath: '$.image_pack_id.getString' },
                                  styleId: { $relativePath: '$.style_id.getString' },
                                  'data-testid': 'test-CustomFormButton',
                                },
                              },
                            ],
                          },
                          {
                            component: 'minecraft:visibility',
                            attribs: { visible: { $relativePath: '$.divider_visible.getBoolean' } },
                            children: [
                              {
                                component: 'minecraft:form_divider',
                                attribs: { styleId: { $relativePath: '$.style_id.getString' } },
                              },
                            ],
                          },
                          {
                            component: 'minecraft:visibility',
                            attribs: { visible: { $relativePath: '$.dropdown_visible.getBoolean' } },
                            children: [
                              {
                                component: 'minecraft:form_dropdown',
                                attribs: {
                                  visible: { $relativePath: '$.dropdown_visible.getBoolean' },
                                  disabled: { $relativePath: '$.disabled.getBoolean' },
                                  label: { $relativePath: '$.label.getString' },
                                  onChange: { $relativePath: '$.value.setNumber' },
                                  value: { $relativePath: '$.value.getNumber' },
                                  description: { $relativePath: '$.description.getString' },
                                  tooltip: { $relativePath: '$.tooltip.getString' },
                                  styleId: { $relativePath: '$.style_id.getString' },
                                  options: { $relativePath: '$.items.getObjectArray' },
                                },
                              },
                            ],
                          },
                          {
                            component: 'minecraft:visibility',
                            attribs: { visible: { $relativePath: '$.slider_visible.getBoolean' } },
                            children: [
                              {
                                component: 'minecraft:form_slider',
                                attribs: {
                                  disabled: { $relativePath: '$.disabled.getBoolean' },
                                  title: { $relativePath: '$.label.getString' },
                                  onChange: { $relativePath: '$.value.setNumber' },
                                  value: { $relativePath: '$.value.getNumber' },
                                  description: { $relativePath: '$.description.getString' },
                                  minValue: { $relativePath: '$.minValue.getNumber' },
                                  maxValue: { $relativePath: '$.maxValue.getNumber' },
                                  step: { $relativePath: '$.step.getNumber' },
                                  fixedFormatDigits: { $relativePath: '$.fixedFormatDigits.getNumber' },
                                  tooltip: { $relativePath: '$.tooltip.getString' },
                                  styleId: { $relativePath: '$.style_id.getString' },
                                },
                              },
                            ],
                          },
                          {
                            component: 'minecraft:visibility',
                            attribs: { visible: { $relativePath: '$.toggle_visible.getBoolean' } },
                            children: [
                              {
                                component: 'minecraft:form_switch',
                                attribs: {
                                  disabled: { $relativePath: '$.disabled.getBoolean' },
                                  title: { $relativePath: '$.label.getString' },
                                  onChange: { $relativePath: '$.toggled.setBoolean' },
                                  value: { $relativePath: '$.toggled.getBoolean' },
                                  description: { $relativePath: '$.description.getString' },
                                  tooltip: { $relativePath: '$.tooltip.getString' },
                                  styleId: { $relativePath: '$.style_id.getString' },
                                },
                              },
                            ],
                          },
                          {
                            component: 'minecraft:visibility',
                            attribs: { visible: { $relativePath: '$.textfield_visible.getBoolean' } },
                            children: [
                              {
                                component: 'minecraft:form_textfield',
                                attribs: {
                                  disabled: { $relativePath: '$.disabled.getBoolean' },
                                  label: { $relativePath: '$.label.getString' },
                                  onChange: { $relativePath: '$.text.setString' },
                                  value: { $relativePath: '$.text.getString' },
                                  description: { $relativePath: '$.description.getString' },
                                  tooltip: { $relativePath: '$.tooltip.getString' },
                                  styleId: { $relativePath: '$.style_id.getString' },
                                },
                              },
                            ],
                          },
                          {
                            component: 'minecraft:visibility',
                            attribs: { visible: { $relativePath: '$.spacer_visible.getBoolean' } },
                            children: [{ component: 'minecraft:form_spacing' }],
                          },
                          {
                            component: 'minecraft:visibility',
                            attribs: { visible: { $relativePath: '$.header_visible.getBoolean' } },
                            children: [
                              {
                                component: 'minecraft:form_text',
                                attribs: {
                                  type: 'header',
                                  multiline: true,
                                  text: { $relativePath: '$.text.getString' },
                                  styleId: { $relativePath: '$.style_id.getString' },
                                },
                              },
                            ],
                          },
                          {
                            component: 'minecraft:visibility',
                            attribs: { visible: { $relativePath: '$.label_visible.getBoolean' } },
                            children: [
                              {
                                component: 'minecraft:form_text',
                                attribs: {
                                  text: { $relativePath: '$.text.getString' },
                                  styleId: { $relativePath: '$.style_id.getString' },
                                  multiline: true,
                                },
                              },
                            ],
                          },
                          {
                            component: 'minecraft:visibility',
                            attribs: { visible: { $relativePath: '$.image_visible.getBoolean' } },
                            children: [
                              {
                                component: 'minecraft:form_image',
                                attribs: {
                                  src: { $relativePath: '$.image_src.getString' },
                                  width: { $relativePath: '$.image_width.getNumber' },
                                  pack: { $relativePath: '$.image_pack.getString' },
                                  onClick: { $relativePath: '$.image_onClick.action' },
                                  clickable: { $relativePath: '$.image_clickable.getBoolean' },
                                  tooltip: { $relativePath: '$.image_tooltip.getString' },
                                  'data-testid': 'test-CustomFormImage',
                                },
                              },
                            ],
                          },
                          {
                            component: 'minecraft:visibility',
                            attribs: { visible: { $relativePath: '$.row_visible.getBoolean' } },
                            children: [
                              {
                                component: 'minecraft:form_horizontal_stack',
                                children: [
                                  {
                                    component: 'minecraft:context_list',
                                    attribs: { data: { $relativePath: '$.layout' } },
                                    children: [
                                      {
                                        component: 'minecraft:visibility',
                                        attribs: { visible: { $relativePath: '$.visible.getBoolean' } },
                                        children: [
                                          {
                                            component: 'minecraft:form_button',
                                            attribs: {
                                              disabled: { $relativePath: '$.disabled.getBoolean' },
                                              onClick: { $relativePath: '$.onClick.action' },
                                              label: { $relativePath: '$.label.getString' },
                                              tooltip: { $relativePath: '$.tooltip.getString' },
                                              imageSrc: { $relativePath: '$.image_src.getString' },
                                              imagePackId: { $relativePath: '$.image_pack_id.getString' },
                                              styleId: { $relativePath: '$.style_id.getString' },
                                              type: 'horizontal',
                                              'data-testid': 'test-MultiRowButton',
                                            },
                                          },
                                        ],
                                      },
                                    ],
                                  },
                                ],
                              },
                            ],
                          },
                        ],
                      },
                    ],
                  },
                ],
              },
              { component: 'minecraft:form_spacing' },
              {
                component: 'minecraft:visibility',
                attribs: { visible: { $relativePath: '$.closeButton.visible.getBoolean' } },
                children: [
                  {
                    component: 'minecraft:form_button',
                    attribs: {
                      onClick: { $relativePath: '$.closeButton.onClick.closeAction' },
                      label: { $relativePath: '$.closeButton.label.getString' },
                      'data-testid': 'test-CustomFormCloseButton',
                    },
                  },
                ],
              },
            ],
          },
        ],
      },
    ],
  },
};

/** Official Bedrock 1.26.71 `minecraft:message_box` DDUI template. */
export const DDUI_TEMPLATE_MESSAGE_BOX: DDUIRootDocument = {
  format_version: '1.21.130',
  'minecraft:ui-root': {
    description: { identifier: 'minecraft:message_box' },
    attribs: { root_point: 'minecraft:screen' },
    layout: [
      {
        component: 'minecraft:context',
        attribs: { data: { $path: '$.minecraft.message_box_data_{instanceId}' } },
        children: [
          {
            component: 'minecraft:form_panel',
            attribs: { colorMode: { $relativePath: '$.style_id.getString' }, stacked: false },
            children: [
              {
                component: 'minecraft:form_text',
                attribs: { text: { $relativePath: '$.title.getString' }, type: 'header' },
              },
              { component: 'minecraft:form_spacing' },
              {
                component: 'minecraft:form_scroll_view',
                attribs: { size: 'small' },
                children: [
                  {
                    component: 'minecraft:form_text',
                    attribs: {
                      text: { $relativePath: '$.body.getString' },
                      styleId: { $relativePath: '$.body_style_id.getString' },
                      multiline: true,
                    },
                  },
                ],
              },
              { component: 'minecraft:form_divider' },
              {
                component: 'minecraft:visibility',
                attribs: { visible: { $relativePath: '$.is_vertical.getBoolean' } },
                children: [
                  {
                    component: 'minecraft:form_button',
                    attribs: {
                      onClick: { $relativePath: '$.button1.onClick.closeAction' },
                      label: { $relativePath: '$.button1.label.getString' },
                      tooltip: { $relativePath: '$.button1.tooltip.getString' },
                      imageSrc: { $relativePath: '$.button1.image_src.getString' },
                      imagePackId: { $relativePath: '$.button1.image_pack_id.getString' },
                      'data-testid': 'test-MessageFormButton1',
                    },
                  },
                  { component: 'minecraft:form_divider' },
                  {
                    component: 'minecraft:form_button',
                    attribs: {
                      onClick: { $relativePath: '$.button2.onClick.closeAction' },
                      label: { $relativePath: '$.button2.label.getString' },
                      tooltip: { $relativePath: '$.button2.tooltip.getString' },
                      imageSrc: { $relativePath: '$.button2.image_src.getString' },
                      imagePackId: { $relativePath: '$.button2.image_pack_id.getString' },
                    },
                  },
                  {
                    component: 'minecraft:visibility',
                    attribs: { visible: { $relativePath: '$.button3.visible.getBoolean' } },
                    children: [
                      { component: 'minecraft:form_divider' },
                      {
                        component: 'minecraft:form_button',
                        attribs: {
                          onClick: { $relativePath: '$.button3.onClick.closeAction' },
                          label: { $relativePath: '$.button3.label.getString' },
                          tooltip: { $relativePath: '$.button3.tooltip.getString' },
                          imageSrc: { $relativePath: '$.button3.image_src.getString' },
                          imagePackId: { $relativePath: '$.button3.image_pack_id.getString' },
                        },
                      },
                    ],
                  },
                ],
              },
              {
                component: 'minecraft:visibility',
                attribs: { visible: { $relativePath: '$.is_horizontal.getBoolean' } },
                children: [
                  {
                    component: 'minecraft:form_horizontal_stack',
                    children: [
                      {
                        component: 'minecraft:form_button',
                        attribs: {
                          onClick: { $relativePath: '$.button1.onClick.closeAction' },
                          label: { $relativePath: '$.button1.label.getString' },
                          tooltip: { $relativePath: '$.button1.tooltip.getString' },
                          type: 'horizontal',
                          'data-testid': 'test-MessageFormButton1',
                        },
                      },
                      {
                        component: 'minecraft:form_button',
                        attribs: {
                          onClick: { $relativePath: '$.button2.onClick.closeAction' },
                          label: { $relativePath: '$.button2.label.getString' },
                          tooltip: { $relativePath: '$.button2.tooltip.getString' },
                          type: 'horizontal',
                        },
                      },
                      {
                        component: 'minecraft:visibility',
                        attribs: { visible: { $relativePath: '$.button3.visible.getBoolean' } },
                        children: [
                          {
                            component: 'minecraft:form_button',
                            attribs: {
                              onClick: { $relativePath: '$.button3.onClick.closeAction' },
                              label: { $relativePath: '$.button3.label.getString' },
                              tooltip: { $relativePath: '$.button3.tooltip.getString' },
                              type: 'horizontal',
                            },
                          },
                        ],
                      },
                    ],
                  },
                ],
              },
            ],
          },
        ],
      },
    ],
  },
};

/** Official Bedrock 1.26.71 next-gen dot-notation `minecraft:mc_custom_form` DDUI template. */
export const DDUI_TEMPLATE_MC_CUSTOM_FORM: DDUIRootDocument = {
  format_version: '1.21.130',
  'minecraft:ui-root': {
    description: { identifier: 'minecraft:mc_custom_form' },
    attribs: { root_point: 'minecraft:screen' },
    layout: [
      {
        component: 'minecraft:form.panel',
        style_id: 'modalForm',
        children: [
          { component: 'minecraft:form.text', text: 'Data Driven UI Sample' },
          { component: 'minecraft:form.spacing' },
          { component: 'minecraft:form.close_button' },
          { component: 'minecraft:form.text', text: 'Checkbox 1' },
          { component: 'minecraft:primitive_checkbox', checked: true },
          { component: 'minecraft:form.text', text: 'Checkbox 2' },
          { component: 'minecraft:primitive_checkbox', checked: false },
          { component: 'minecraft:form.text', text: 'Text field' },
          { component: 'minecraft:form.textfield', value: '', label: 'Enter text', max_length: 32 },
        ],
      },
    ],
  },
};

/** Sample live data store for `DDUI_TEMPLATE_CUSTOM_FORM` (`instanceId = '0'`). */
export function createSampleCustomFormData(): Record<string, unknown> {
  return {
    minecraft: {
      custom_form_data_0: {
        style_id: 'modalForm',
        title: 'Creator Custom Form',
        top_close_button_visible: true,
        closeButton: { visible: true, label: 'Submit & Close' },
        layout: [
          { visible: true, header_visible: true, text: 'World Rules', button_visible: false, divider_visible: false, dropdown_visible: false, slider_visible: false, toggle_visible: false, textfield_visible: false, spacer_visible: false, label_visible: false, image_visible: false, row_visible: false },
          { visible: true, textfield_visible: true, label: 'Server Name', text: 'Ore UI Test World', description: 'Shown to joining players', disabled: false, button_visible: false, divider_visible: false, dropdown_visible: false, slider_visible: false, toggle_visible: false, spacer_visible: false, header_visible: false, label_visible: false, image_visible: false, row_visible: false },
          { visible: true, toggle_visible: true, label: 'Enable Keep Inventory', toggled: true, description: 'Retain items on death', disabled: false, button_visible: false, divider_visible: false, dropdown_visible: false, slider_visible: false, textfield_visible: false, spacer_visible: false, header_visible: false, label_visible: false, image_visible: false, row_visible: false },
          { visible: true, slider_visible: true, label: 'Simulation Distance', value: 8, minValue: 4, maxValue: 12, step: 2, fixedFormatDigits: 0, description: 'Chunks simulated around players', disabled: false, button_visible: false, divider_visible: false, dropdown_visible: false, toggle_visible: false, textfield_visible: false, spacer_visible: false, header_visible: false, label_visible: false, image_visible: false, row_visible: false },
          {
            visible: true,
            dropdown_visible: true,
            label: 'Difficulty',
            value: 2,
            description: 'Hostile mob scaling',
            disabled: false,
            items: [
              { value: 0, label: 'Peaceful' },
              { value: 1, label: 'Easy' },
              { value: 2, label: 'Normal' },
              { value: 3, label: 'Hard' },
            ],
            button_visible: false, divider_visible: false, slider_visible: false, toggle_visible: false, textfield_visible: false, spacer_visible: false, header_visible: false, label_visible: false, image_visible: false, row_visible: false,
          },
          { visible: true, divider_visible: true, button_visible: false, dropdown_visible: false, slider_visible: false, toggle_visible: false, textfield_visible: false, spacer_visible: false, header_visible: false, label_visible: false, image_visible: false, row_visible: false },
          {
            visible: true,
            row_visible: true,
            layout: [
              { visible: true, disabled: false, label: 'Reset' },
              { visible: true, disabled: false, label: 'Apply' },
            ],
            button_visible: false, divider_visible: false, dropdown_visible: false, slider_visible: false, toggle_visible: false, textfield_visible: false, spacer_visible: false, header_visible: false, label_visible: false, image_visible: false,
          },
        ],
      },
    },
  };
}

/** Sample live data store for `DDUI_TEMPLATE_MESSAGE_BOX` (`instanceId = '0'`). */
export function createSampleMessageBoxData(horizontal = true): Record<string, unknown> {
  return {
    minecraft: {
      message_box_data_0: {
        style_id: 'modalForm',
        title: 'Confirm Action',
        body: '§eAre you sure you want to teleport to §bThe End§e?\n§7Make sure you brought enough Ender Pearls!',
        is_vertical: !horizontal,
        is_horizontal: horizontal,
        button1: { label: 'Teleport', tooltip: 'Enter The End' },
        button2: { label: 'Cancel', tooltip: 'Stay here' },
        button3: { visible: false, label: 'Details' },
      },
    },
  };
}
