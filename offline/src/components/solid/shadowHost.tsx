import React, { useLayoutEffect, useMemo, useRef, useState } from 'react';
import { createPortal } from 'react-dom';
import type { SolidPanelColorMode } from './types';
import './solid.css';

const COHTML_SHADOW_BASE_RESET =
  '*, *::before, *::after, :host { box-sizing: border-box; scrollbar-width: none; }\n' +
  '*::-webkit-scrollbar, :host::-webkit-scrollbar { display: none; width: 0; height: 0; }\n';

/**
 * Normalizes verbatim Bedrock 1.26.71 Cohtml/Gameface Shadow DOM CSS for standard browsers.
 *
 * In Cohtml, `border-image-source` paints even when `border-style` is omitted (`none`).
 * In W3C browsers (Chromium/Firefox/Safari), `border-image` requires `border-style: solid`.
 * When a rule block declares `border-image-source` (and not `none`) without `border-style`:
 * - If the block explicitly sets `border-*-width`, inject `border-style: solid; border-color: transparent;`
 * - Otherwise inject `border-style: solid; border-width: 0;` so `border-image-width` draws
 *   inside the element box without changing layout dimensions.
 */
const normalizedCssCache = new Map<string, string>();

export function normalizeCohtmlCss(rawCss: string): string {
  const cached = normalizedCssCache.get(rawCss);
  if (cached !== undefined) return cached;

  const transformed = rawCss.replace(/\{([^{}]*)\}/g, (block, body: string) => {
    const hasBorderImageSource =
      /border-image-source\s*:\s*(?!none\b)/i.test(body);
    if (!hasBorderImageSource || /border-style\s*:/i.test(body)) {
      return block;
    }
    const hasExplicitBorderWidth =
      /border(?:-(?:top|right|bottom|left))?-width\s*:/i.test(body);
    const injection = hasExplicitBorderWidth
      ? ' border-style: solid; border-color: transparent;'
      : ' border-style: solid; border-width: 0;';
    return `{${injection}${body}}`;
  });

  const result = `${COHTML_SHADOW_BASE_RESET}${transformed}`;
  normalizedCssCache.set(rawCss, result);
  return result;
}

export interface SolidShadowHostProps {
  /** Exact Bedrock custom element tag name (e.g. `'mc-panel'`, `'mc-container-slot'`) or `'div'` for internal helpers */
  readonly tag: string;
  /** Verbatim Shadow DOM CSS string from `SOLID_SHADOW_STYLES_BY_TAG` or `SOLID_INTERNAL_HELPER_STYLES` */
  readonly shadowCss: string;
  /** Content rendered inside the element's open ShadowRoot via React portal */
  readonly shadowContent: React.ReactNode;
  /** Optional light-DOM children projected through `<slot>` inside `shadowContent` */
  readonly children?: React.ReactNode;
  readonly className?: string;
  readonly style?: React.CSSProperties;
  readonly hostRef?: React.Ref<HTMLElement>;
  readonly hostAttributes?: Readonly<Record<string, string | number | boolean | undefined>>;
  readonly onClick?: React.MouseEventHandler<HTMLElement>;
  readonly onMouseDown?: React.MouseEventHandler<HTMLElement>;
  readonly onMouseUp?: React.MouseEventHandler<HTMLElement>;
  readonly onMouseEnter?: React.MouseEventHandler<HTMLElement>;
  readonly onMouseLeave?: React.MouseEventHandler<HTMLElement>;
  readonly onFocus?: React.FocusEventHandler<HTMLElement>;
  readonly onBlur?: React.FocusEventHandler<HTMLElement>;
  readonly onKeyDown?: React.KeyboardEventHandler<HTMLElement>;
  readonly tabIndex?: number;
  readonly role?: string;
  readonly 'aria-label'?: string;
  readonly 'aria-checked'?: boolean;
  readonly 'aria-disabled'?: boolean;
}

function assignRef<T>(ref: React.Ref<T> | undefined, value: T | null): void {
  if (!ref) return;
  if (typeof ref === 'function') {
    ref(value);
  } else {
    (ref as React.MutableRefObject<T | null>).current = value;
  }
}

/**
 * Pixel-faithful Shadow DOM host wrapper for Bedrock 1.26.71 SolidJS custom elements (`mc-*`).
 *
 * - Creates an `open` ShadowRoot idempotently (`el.shadowRoot ?? el.attachShadow({ mode: 'open' })`)
 *   so React 18 StrictMode double-mounts never throw.
 * - Uses the real custom element tag name (`mc-panel`, `mc-container-slot`, etc.) so
 *   `:host(mc-container-slot)` and descendant tag rules match natively.
 * - Inherits all `.gameplay` and 57 `.gameplay .<scope>` CSS custom properties directly
 *   across Shadow DOM boundaries, matching Bedrock's exact token cascade.
 */
export function SolidShadowHost({
  tag,
  shadowCss,
  shadowContent,
  children,
  className,
  style,
  hostRef,
  hostAttributes,
  onClick,
  onMouseDown,
  onMouseUp,
  onMouseEnter,
  onMouseLeave,
  onFocus,
  onBlur,
  onKeyDown,
  tabIndex,
  role,
  'aria-label': ariaLabel,
  'aria-checked': ariaChecked,
  'aria-disabled': ariaDisabled,
}: SolidShadowHostProps): React.ReactElement {
  const internalRef = useRef<HTMLElement | null>(null);
  const [shadowRoot, setShadowRoot] = useState<ShadowRoot | null>(null);

  const normalizedCss = useMemo(() => normalizeCohtmlCss(shadowCss), [shadowCss]);

  useLayoutEffect(() => {
    const el = internalRef.current;
    if (!el) return;
    const root = el.shadowRoot ?? el.attachShadow({ mode: 'open' });
    setShadowRoot(root);
  }, []);

  const setMergedRef = (el: HTMLElement | null): void => {
    internalRef.current = el;
    assignRef(hostRef, el);
  };

  const isCustomElement = tag.includes('-');
  const domProps: Record<string, unknown> = {
    ref: setMergedRef,
    ...(isCustomElement
      ? className
        ? { class: className }
        : {}
      : { className }),
    style,
    onClick,
    onMouseDown,
    onMouseUp,
    onMouseEnter,
    onMouseLeave,
    onFocus,
    onBlur,
    onKeyDown,
    tabIndex,
    role,
    'aria-label': ariaLabel,
    'aria-checked': ariaChecked,
    'aria-disabled': ariaDisabled,
  };

  if (hostAttributes) {
    for (const [key, val] of Object.entries(hostAttributes)) {
      if (val === undefined || val === false) continue;
      domProps[key] = val === true ? '' : String(val);
    }
  }

  return React.createElement(
    tag,
    domProps,
    children,
    shadowRoot
      ? createPortal(
          React.createElement(
            React.Fragment,
            null,
            React.createElement('style', null, normalizedCss),
            shadowContent,
          ),
          shadowRoot,
        )
      : null,
  );
}

export interface SolidThemeScopeProps {
  /** Optional Bedrock `.gameplay .<scope>` theme (e.g. `'furnace'`, `'workbench'`, `'chest'`, `'dark'`, `'recipeBook'`, `'shulkerBoxPurple'`) */
  readonly colorMode?: SolidPanelColorMode | string;
  /** Activates `.gameplay .pocket` (larger radial/linear progress animation keyframes for mobile) */
  readonly pocket?: boolean;
  /** Activates `.gameplay .largerTouchAreas` (4.4rem touch slots + 0.6rem icon inset + 4.4rem bundle slots) */
  readonly largerTouchAreas?: boolean;
  readonly className?: string;
  readonly style?: React.CSSProperties;
  readonly children: React.ReactNode;
}

/**
 * Mounts Bedrock 1.26.71's `.gameplay` token root with optional nested `.pocket`,
 * `.largerTouchAreas`, and any of the 57 verified `gameplay-theme-*.css` descendant scopes.
 */
export function SolidThemeScope({
  colorMode,
  pocket = false,
  largerTouchAreas = false,
  className,
  style,
  children,
}: SolidThemeScopeProps): React.ReactElement {
  const scopeClasses = [
    pocket ? 'pocket' : '',
    largerTouchAreas ? 'largerTouchAreas' : '',
    colorMode && colorMode !== 'gameplay' ? colorMode : '',
  ]
    .filter(Boolean)
    .join(' ');

  return (
    <div className={['gameplay', className].filter(Boolean).join(' ')} style={style}>
      {scopeClasses ? <div className={scopeClasses}>{children}</div> : children}
    </div>
  );
}
