import React, { createContext, useContext, useMemo, useState } from 'react';
import { buildGeoItemUrl, resolveOreUrl } from '../../core/assets';
import {
  EDITOR_BUILTIN_THEME_IDS,
  EDITOR_COLOR_THEME_CSS_VARS,
  EDITOR_KEYCAP_THEME_STYLE_MAP,
  EDITOR_THEMES,
  EDITOR_THEMES_BY_KEY,
  EDITOR_UI_ZOOM_LEVELS,
  type EditorBuiltinThemeKey,
  type EditorColorThemeProperty,
  type EditorThemeDefinition,
  type EditorThemeId,
  type EditorUiZoomLevel,
} from '../../generated/editor_themes';
import {
  EDITOR_ICON_METADATA,
  EDITOR_ICON_SIZES,
  EDITOR_ICONS,
  EDITOR_PACK_ICONS,
  type EditorIconName,
  type EditorPackIconName,
} from '../../generated/icons_editor';
import './editor.css';

/* ============================================================================
 * 1. editor.theme_provider — EditorThemeProvider & UIZoomProvider
 * ========================================================================== */

export type EditorThemeInput =
  | EditorThemeId
  | EditorBuiltinThemeKey
  | 'highContrast'
  | string;

export function resolveEditorThemeId(input?: EditorThemeInput): EditorThemeId {
  if (!input) return EDITOR_BUILTIN_THEME_IDS.Dark;
  const trimmed = input.trim();
  if (trimmed in EDITOR_THEMES) {
    return trimmed as EditorThemeId;
  }
  const lower = trimmed.toLowerCase();
  if (lower === 'dark') return EDITOR_BUILTIN_THEME_IDS.Dark;
  if (lower === 'light') return EDITOR_BUILTIN_THEME_IDS.Light;
  if (lower === 'redstone') return EDITOR_BUILTIN_THEME_IDS.Redstone;
  if (lower === 'high_contrast' || lower === 'highcontrast' || lower === 'high-contrast') {
    return EDITOR_BUILTIN_THEME_IDS.HighContrast;
  }
  return EDITOR_BUILTIN_THEME_IDS.Dark;
}

export function getEditorThemeStyleVars(
  themeId: EditorThemeId,
  overrides?: Partial<Record<EditorColorThemeProperty, string>>,
  uiZoom: EditorUiZoomLevel = 100,
): React.CSSProperties {
  const def = EDITOR_THEMES[themeId] ?? EDITOR_THEMES_BY_KEY.dark;
  const vars: Record<string, string> = {};
  for (const [propKey, cssVar] of Object.entries(EDITOR_COLOR_THEME_CSS_VARS)) {
    const typedKey = propKey as EditorColorThemeProperty;
    vars[cssVar] = overrides?.[typedKey] ?? def.colors[typedKey];
  }
  vars['--editorFontSize'] = `${Number(((1.8 * uiZoom) / 100).toFixed(3))}rem`;
  return vars as React.CSSProperties;
}

export interface EditorThemeContextValue {
  readonly hasProvider: boolean;
  readonly themeId: EditorThemeId;
  readonly theme: EditorThemeDefinition;
  readonly setThemeId: (id: EditorThemeInput) => void;
  readonly uiZoom: EditorUiZoomLevel;
  readonly setUiZoom: (zoom: EditorUiZoomLevel) => void;
  readonly fontSizeRem: number;
  readonly variant: string;
}

const EditorThemeContext = createContext<EditorThemeContextValue>({
  hasProvider: false,
  themeId: EDITOR_BUILTIN_THEME_IDS.Dark,
  theme: EDITOR_THEMES_BY_KEY.dark,
  setThemeId: () => undefined,
  uiZoom: 100,
  setUiZoom: () => undefined,
  fontSizeRem: 1.8,
  variant: 'default',
});

export function useEditorTheme(): EditorThemeContextValue {
  return useContext(EditorThemeContext);
}

export interface EditorThemeProviderProps {
  readonly forcedTheme?: EditorThemeInput;
  readonly initialTheme?: EditorThemeInput;
  readonly customColors?: Partial<Record<EditorColorThemeProperty, string>>;
  readonly uiZoom?: EditorUiZoomLevel;
  readonly initialZoom?: EditorUiZoomLevel;
  readonly variant?: 'default' | string;
  readonly className?: string;
  readonly style?: React.CSSProperties;
  readonly children: React.ReactNode;
}

export function EditorThemeProvider({
  forcedTheme,
  initialTheme = 'dark',
  customColors,
  uiZoom: controlledZoom,
  initialZoom = 100,
  variant = 'default',
  className,
  style,
  children,
}: EditorThemeProviderProps): React.ReactElement {
  const [internalThemeId, setInternalThemeId] = useState<EditorThemeId>(() =>
    resolveEditorThemeId(initialTheme),
  );
  const [internalZoom, setInternalZoom] = useState<EditorUiZoomLevel>(initialZoom);

  const effectiveThemeId = forcedTheme ? resolveEditorThemeId(forcedTheme) : internalThemeId;
  const effectiveZoom = controlledZoom ?? internalZoom;
  const theme = EDITOR_THEMES[effectiveThemeId] ?? EDITOR_THEMES_BY_KEY.dark;
  const fontSizeRem = Number(((1.8 * effectiveZoom) / 100).toFixed(3));

  const cssVars = useMemo(
    () => getEditorThemeStyleVars(effectiveThemeId, customColors, effectiveZoom),
    [effectiveThemeId, customColors, effectiveZoom],
  );

  const ctxValue = useMemo<EditorThemeContextValue>(
    () => ({
      hasProvider: true,
      themeId: effectiveThemeId,
      theme,
      setThemeId: (next) => setInternalThemeId(resolveEditorThemeId(next)),
      uiZoom: effectiveZoom,
      setUiZoom: setInternalZoom,
      fontSizeRem,
      variant,
    }),
    [effectiveThemeId, theme, effectiveZoom, fontSizeRem, variant],
  );

  return (
    <EditorThemeContext.Provider value={ctxValue}>
      <div
        className={['ed-theme-root', className].filter(Boolean).join(' ')}
        data-editor-theme={effectiveThemeId}
        data-editor-zoom={effectiveZoom}
        style={{ ...cssVars, ...style }}
      >
        {children}
      </div>
    </EditorThemeContext.Provider>
  );
}

export interface UIZoomProviderProps {
  readonly zoom?: EditorUiZoomLevel;
  readonly children: React.ReactNode;
  readonly className?: string;
  readonly style?: React.CSSProperties;
}

export function UIZoomProvider({
  zoom = 100,
  children,
  className,
  style,
}: UIZoomProviderProps): React.ReactElement {
  const fontSizeRem = Number(((1.8 * zoom) / 100).toFixed(3));
  return (
    <div
      className={className}
      data-editor-zoom={zoom}
      style={
        {
          '--editorFontSize': `${fontSizeRem}rem`,
          fontSize: `${fontSizeRem}rem`,
          width: '100%',
          ...style,
        } as React.CSSProperties
      }
    >
      {children}
    </div>
  );
}

export { EDITOR_UI_ZOOM_LEVELS };

/* ============================================================================
 * 2. editor.image — EditorImage
 * ========================================================================== */

export type EditorImageState = 'active' | 'default' | 'mute' | 'disabled' | 'inherit';

export interface EditorImageAnimationConfig {
  readonly frameCount: number;
  readonly durationMs: number;
}

export interface EditorImageProps {
  readonly src: string;
  readonly alt?: string;
  readonly type?: 'image' | 'mask';
  readonly filtering?: 'point' | 'linear';
  readonly width?: number | string;
  readonly height?: number | string;
  readonly maskColor?: string;
  readonly imageState?: EditorImageState;
  readonly variant?: 'primary' | 'secondary';
  readonly animation?: EditorImageAnimationConfig;
  readonly className?: string;
  readonly style?: React.CSSProperties;
}

function formatCssDim(dim?: number | string): string | undefined {
  if (dim === undefined) return undefined;
  return typeof dim === 'number' ? `${dim}rem` : dim;
}

export function EditorImage({
  src,
  alt = '',
  type = 'image',
  filtering = 'point',
  width,
  height,
  maskColor,
  imageState = 'default',
  variant = 'primary',
  animation,
  className,
  style,
}: EditorImageProps): React.ReactElement {
  const resolvedSrc = resolveOreUrl(src);
  const w = formatCssDim(width);
  const h = formatCssDim(height);
  const filterClass = filtering === 'linear' ? 'ed-image--linear' : 'ed-image--point';

  if (type === 'mask') {
    const stateClass =
      imageState === 'inherit'
        ? 'ed-image--inherit'
        : `ed-image--${variant}-${imageState}`;
    const animStyle: React.CSSProperties = animation
      ? {
          animationDuration: `${animation.durationMs}ms`,
          animationTimingFunction: `steps(${Math.max(1, animation.frameCount - 1)})`,
        }
      : {};

    return (
      <span
        role={alt ? 'img' : undefined}
        aria-label={alt || undefined}
        className={[
          'ed-image',
          'ed-image--mask',
          filterClass,
          maskColor ? undefined : stateClass,
          animation ? 'ed-image--animated' : undefined,
          className,
        ]
          .filter(Boolean)
          .join(' ')}
        style={{
          width: w,
          height: h,
          backgroundColor: maskColor,
          WebkitMaskImage: `url("${resolvedSrc}")`,
          maskImage: `url("${resolvedSrc}")`,
          ...animStyle,
          ...style,
        }}
      />
    );
  }

  if (animation) {
    return (
      <span
        role={alt ? 'img' : undefined}
        aria-label={alt || undefined}
        className={['ed-image', 'ed-image--sprite-animated', filterClass, className]
          .filter(Boolean)
          .join(' ')}
        style={{
          width: w ?? '3.2rem',
          height: h ?? '3.2rem',
          backgroundImage: `url("${resolvedSrc}")`,
          animationDuration: `${animation.durationMs}ms`,
          animationTimingFunction: `steps(${Math.max(1, animation.frameCount - 1)})`,
          opacity: imageState === 'disabled' ? 0.5 : 1,
          ...style,
        }}
      />
    );
  }

  return (
    <img
      src={resolvedSrc}
      alt={alt}
      className={['ed-image', filterClass, className].filter(Boolean).join(' ')}
      style={{
        width: w,
        height: h,
        objectFit: 'contain',
        opacity: imageState === 'disabled' ? 0.5 : 1,
        ...style,
      }}
    />
  );
}

/* ============================================================================
 * 3. editor.icon — EditorIcon (118 CSS-Mask Icons + 95 Pack Icons)
 * ========================================================================== */

export type EditorIconSizeProp = 'Small' | 'Medium' | 'Large';
export type EditorIconRotation = 0 | 90 | 180 | 270;
export type EditorIconIdentifier = EditorIconName | EditorPackIconName | (string & {});

export interface EditorIconProps {
  readonly icon: EditorIconIdentifier;
  readonly imageState?: EditorImageState;
  readonly variant?: 'primary' | 'secondary';
  readonly iconSize?: EditorIconSizeProp;
  readonly rotationClockWise?: EditorIconRotation;
  readonly sizeOverride?: number | string;
  readonly maskColor?: string;
  readonly animation?: EditorImageAnimationConfig;
  readonly className?: string;
  readonly style?: React.CSSProperties;
}

export function resolveEditorIconAsset(icon: string): {
  readonly url: string;
  readonly isPackTexture: boolean;
  readonly defaultSize: EditorIconSizeProp;
} {
  if (icon in EDITOR_ICONS) {
    const key = icon as EditorIconName;
    const meta = EDITOR_ICON_METADATA[key];
    const defaultSize: EditorIconSizeProp =
      meta.size === 'small' ? 'Small' : meta.size === 'medium' ? 'Medium' : 'Large';
    return { url: meta.url, isPackTexture: false, defaultSize };
  }
  if (icon in EDITOR_PACK_ICONS) {
    const key = icon as EditorPackIconName;
    return { url: EDITOR_PACK_ICONS[key], isPackTexture: true, defaultSize: 'Large' };
  }
  return { url: resolveOreUrl(icon), isPackTexture: icon.endsWith('.gif'), defaultSize: 'Medium' };
}

export function EditorIcon({
  icon,
  imageState = 'default',
  variant = 'primary',
  iconSize,
  rotationClockWise = 0,
  sizeOverride,
  maskColor,
  animation,
  className,
  style,
}: EditorIconProps): React.ReactElement {
  const resolved = resolveEditorIconAsset(icon);
  const effSize = iconSize ?? resolved.defaultSize;
  const sizeDim =
    sizeOverride !== undefined
      ? formatCssDim(sizeOverride)
      : effSize === 'Small'
        ? EDITOR_ICON_SIZES.small
        : effSize === 'Medium'
          ? EDITOR_ICON_SIZES.medium
          : EDITOR_ICON_SIZES.large;

  const isGif = resolved.url.toLowerCase().endsWith('.gif');
  const useImage = resolved.isPackTexture || isGif;

  return (
    <EditorImage
      src={resolved.url}
      type={useImage ? 'image' : 'mask'}
      filtering="point"
      width={sizeDim}
      height={sizeDim}
      maskColor={maskColor}
      imageState={imageState}
      variant={variant}
      animation={animation}
      className={[
        `ed-icon-size--${effSize.toLowerCase()}`,
        `ed-icon-rot--${rotationClockWise}`,
        className,
      ]
        .filter(Boolean)
        .join(' ')}
      style={style}
    />
  );
}

/* ============================================================================
 * 4. editor.data_image — EditorDataImage (Default / Block / Icon / Structure)
 * ========================================================================== */

export type EditorDataImageType = 'Default' | 'Block' | 'Icon' | 'Structure';

export interface EditorDataImageProps {
  readonly value: string;
  readonly type?: EditorDataImageType;
  readonly size?: number | { readonly width: number; readonly height: number };
  readonly disabled?: boolean;
  readonly variant?: 'primary' | 'secondary';
  readonly hasBorder?: boolean;
  readonly className?: string;
  readonly style?: React.CSSProperties;
}

export function EditorDataImage({
  value,
  type = 'Default',
  size = 3.2,
  disabled = false,
  variant = 'primary',
  hasBorder = false,
  className,
  style,
}: EditorDataImageProps): React.ReactElement {
  const [failed, setFailed] = useState(false);
  const widthRem = typeof size === 'number' ? size : size.width;
  const heightRem = typeof size === 'number' ? size : size.height;

  const resolvedUrl = useMemo(() => {
    if (type === 'Block') {
      const cleanName = value.replace(/^minecraft:/, '');
      return buildGeoItemUrl(cleanName, {
        width: Math.max(32, Math.round(widthRem * 16)),
        height: Math.max(32, Math.round(heightRem * 16)),
        cache: 'retain',
      });
    }
    if (type === 'Structure') {
      return resolveOreUrl(`structure://${encodeURIComponent(value)}`);
    }
    return resolveOreUrl(value);
  }, [type, value, widthRem, heightRem]);

  return (
    <span
      className={[
        'ed-data-image',
        hasBorder ? 'ed-data-image--bordered' : undefined,
        disabled ? 'ed-data-image--disabled' : undefined,
        className,
      ]
        .filter(Boolean)
        .join(' ')}
      style={{
        width: `${widthRem}rem`,
        height: `${heightRem}rem`,
        ...style,
      }}
      title={`${type}: ${value}`}
    >
      {type === 'Icon' ? (
        <EditorIcon
          icon={value}
          variant={variant}
          imageState={disabled ? 'disabled' : 'active'}
          sizeOverride={Math.min(widthRem, heightRem) * 0.78}
        />
      ) : failed ? (
        <span className="ed-data-image__fallback">
          {value.replace(/^minecraft:/, '').slice(0, 8)}
        </span>
      ) : (
        <img
          src={resolvedUrl}
          alt={value}
          onError={() => setFailed(true)}
        />
      )}
    </span>
  );
}

/* ============================================================================
 * 5. editor.text — EditorText
 * ========================================================================== */

export type EditorTextVariant =
  | 'primaryActive'
  | 'primaryDefault'
  | 'primaryMute'
  | 'secondaryActive'
  | 'secondaryDefault'
  | 'coordinate1'
  | 'cancel'
  | 'coordinate2'
  | 'confirm'
  | 'coordinate3'
  | 'primaryDisabled'
  | 'header'
  | 'primaryBackground1';

export interface EditorTextProps {
  readonly children: React.ReactNode;
  readonly variant?: EditorTextVariant;
  readonly align?: 'left' | 'center' | 'right';
  readonly verticalAlign?: 'top' | 'middle' | 'bottom';
  readonly inline?: boolean;
  readonly bold?: boolean;
  readonly flex?: 'grow' | 'shrink';
  readonly breakWord?: boolean;
  readonly className?: string;
  readonly style?: React.CSSProperties;
}

export function EditorText({
  children,
  variant = 'primaryActive',
  align,
  verticalAlign,
  inline = false,
  bold = false,
  flex,
  breakWord = false,
  className,
  style,
}: EditorTextProps): React.ReactElement {
  const Tag = inline ? 'span' : 'div';
  return (
    <Tag
      className={[
        'ed-text',
        `ed-text--${variant}`,
        bold ? 'ed-text--bold' : undefined,
        inline ? 'ed-text--inline' : undefined,
        breakWord ? 'ed-text--break' : undefined,
        className,
      ]
        .filter(Boolean)
        .join(' ')}
      style={{
        textAlign: align,
        verticalAlign,
        flexGrow: flex === 'grow' ? 1 : undefined,
        flexShrink: flex === 'shrink' ? 1 : undefined,
        ...style,
      }}
    >
      {children}
    </Tag>
  );
}

/* ============================================================================
 * 6. editor.text_markup — EditorTextMarkup
 * ========================================================================== */

const LIVE_INFO_MOCK: Readonly<Record<string, string>> = {
  FPS: '60 FPS',
  FrameTime: '16.6 ms',
  ServerTime: '4.2 ms',
  GPUTime: '6.1 ms',
  Memory: '512 MB',
  PlayerPos: '128, 72, -45',
  CursorPos: '132, 64, -40',
  Block: 'minecraft:grass_block',
  Biome: 'plains',
};

export interface EditorTextMarkupProps {
  readonly text: string;
  readonly bold?: boolean;
  readonly align?: 'left' | 'center' | 'right';
  readonly useTextOnlyTags?: boolean;
  readonly inline?: boolean;
  readonly infoValues?: Readonly<Record<string, string>>;
  readonly onLinkClick?: (url: string) => void;
  readonly className?: string;
}

export function EditorTextMarkup({
  text,
  bold = false,
  align = 'left',
  useTextOnlyTags = false,
  inline = false,
  infoValues,
  onLinkClick,
  className,
}: EditorTextMarkupProps): React.ReactElement {
  const tokens = useMemo(() => {
    const regex = /\[(Info|Style|List|NewLine|Icon|Link|Input|Block)(?::([^\]]*))?\](?:([\s\S]*?)\[\/\1\])?/g;
    const nodes: React.ReactNode[] = [];
    let lastIndex = 0;
    let match: RegExpExecArray | null;
    let keyIdx = 0;

    while ((match = regex.exec(text)) !== null) {
      if (match.index > lastIndex) {
        nodes.push(
          <span key={`t-${keyIdx++}`}>{text.slice(lastIndex, match.index)}</span>,
        );
      }
      const tag = match[1];
      const arg = (match[2] ?? '').trim();
      const inner = match[3] ?? '';
      const k = `m-${keyIdx++}`;

      if (tag === 'NewLine') {
        nodes.push(<span key={k} style={{ flexBasis: '100%', height: 0 }} />);
      } else if (tag === 'Info') {
        const val = infoValues?.[arg] ?? LIVE_INFO_MOCK[arg] ?? arg;
        nodes.push(
          <span key={k} className="ed-markup__info">
            {val}
          </span>,
        );
      } else if (tag === 'Style') {
        const styleVariant: EditorTextVariant =
          arg === 'muted'
            ? 'primaryMute'
            : arg === 'confirm' || arg === 'coord2'
              ? 'coordinate2'
              : arg === 'cancel' || arg === 'coord1'
                ? 'coordinate1'
                : arg === 'coord3'
                  ? 'coordinate3'
                  : 'primaryActive';
        const customColor =
          arg === 'warning'
            ? 'var(--warning)'
            : arg === 'error'
              ? 'var(--error)'
              : undefined;
        nodes.push(
          <EditorText
            key={k}
            inline
            variant={styleVariant}
            bold={arg === 'bold' || bold}
            style={customColor ? { color: customColor } : undefined}
          >
            {inner || arg}
          </EditorText>,
        );
      } else if (tag === 'List') {
        const items = arg.split('|').filter(Boolean);
        nodes.push(
          <ul key={k} className="ed-markup__list">
            {items.map((it, idx) => (
              <li key={idx}>{it.trim()}</li>
            ))}
          </ul>,
        );
      } else if (tag === 'Icon' && !useTextOnlyTags) {
        nodes.push(
          <EditorIcon key={k} icon={arg} iconSize="Medium" imageState="active" />,
        );
      } else if (tag === 'Input' && !useTextOnlyTags) {
        nodes.push(<EditorKeycapBadge key={k} label={arg} />);
      } else if (tag === 'Block' && !useTextOnlyTags) {
        nodes.push(
          <span
            key={k}
            style={{ display: 'inline-flex', alignItems: 'center', gap: '0.4rem' }}
          >
            <EditorDataImage type="Block" value={arg} size={2} hasBorder />
            <EditorText inline variant="primaryDefault">
              {arg}
            </EditorText>
          </span>,
        );
      } else if (tag === 'Link' && !useTextOnlyTags) {
        const [label, url] = arg.split('|');
        nodes.push(
          <EditorLink
            key={k}
            text={label || arg}
            link={url || label || '#'}
            variant="coordinate3"
            underline
            showIcon
            onClick={() => onLinkClick?.(url || label || '#')}
          />,
        );
      } else {
        nodes.push(<span key={k}>{inner || arg}</span>);
      }

      lastIndex = regex.lastIndex;
    }

    if (lastIndex < text.length) {
      nodes.push(<span key={`t-${keyIdx++}`}>{text.slice(lastIndex)}</span>);
    }
    return nodes;
  }, [text, bold, useTextOnlyTags, infoValues, onLinkClick]);

  return (
    <div
      className={[
        'ed-markup',
        inline ? 'ed-markup--nowrap' : undefined,
        align === 'center' ? 'ed-markup--center' : undefined,
        align === 'right' ? 'ed-markup--right' : undefined,
        bold ? 'ed-text--bold' : undefined,
        className,
      ]
        .filter(Boolean)
        .join(' ')}
    >
      {tokens}
    </div>
  );
}

/* ============================================================================
 * 7. editor.flex_box — EditorFlexBox
 * ========================================================================== */

export type EditorFlexAlignment = 'Start' | 'Center' | 'End';
export type EditorMarginFlags = 'None' | 'Top' | 'Right' | 'Bottom' | 'Left' | 'All';

export interface EditorFlexBoxProps {
  readonly children: React.ReactNode;
  readonly direction?: 'Column' | 'Row';
  readonly margins?: EditorMarginFlags;
  readonly visible?: boolean;
  readonly wrap?: boolean;
  readonly width?: number | string;
  readonly height?: number | string;
  readonly minWidth?: number | string;
  readonly maxWidth?: number | string;
  readonly maxHeight?: number | string;
  readonly verticalAlignment?: EditorFlexAlignment;
  readonly horizontalAlignment?: EditorFlexAlignment;
  readonly gap?: number | string;
  readonly className?: string;
  readonly style?: React.CSSProperties;
}

function mapFlexAlign(align?: EditorFlexAlignment): string | undefined {
  if (align === 'Start') return 'flex-start';
  if (align === 'Center') return 'center';
  if (align === 'End') return 'flex-end';
  return undefined;
}

export function EditorFlexBox({
  children,
  direction = 'Column',
  margins = 'None',
  visible = true,
  wrap = false,
  width,
  height,
  minWidth,
  maxWidth,
  maxHeight,
  verticalAlignment,
  horizontalAlignment,
  gap = '0.6rem',
  className,
  style,
}: EditorFlexBoxProps): React.ReactElement | null {
  if (!visible) return null;

  const isRow = direction === 'Row';
  const marginStyle: React.CSSProperties = {
    marginTop: margins === 'All' || margins === 'Top' ? '0.8rem' : undefined,
    marginRight: margins === 'All' || margins === 'Right' ? '0.8rem' : undefined,
    marginBottom: margins === 'All' || margins === 'Bottom' ? '0.8rem' : undefined,
    marginLeft: margins === 'All' || margins === 'Left' ? '0.8rem' : undefined,
  };

  return (
    <div
      className={['ed-flexbox', className].filter(Boolean).join(' ')}
      style={{
        flexDirection: isRow ? 'row' : 'column',
        flexWrap: wrap ? 'wrap' : 'nowrap',
        justifyContent: isRow
          ? mapFlexAlign(horizontalAlignment)
          : mapFlexAlign(verticalAlignment),
        alignItems: isRow
          ? mapFlexAlign(verticalAlignment)
          : mapFlexAlign(horizontalAlignment),
        gap: formatCssDim(gap),
        width: formatCssDim(width),
        height: formatCssDim(height),
        minWidth: formatCssDim(minWidth),
        maxWidth: formatCssDim(maxWidth),
        maxHeight: formatCssDim(maxHeight),
        ...marginStyle,
        ...style,
      }}
    >
      {children}
    </div>
  );
}

/* ============================================================================
 * 8. editor.divider — EditorDivider (editorUI:Divider)
 * ========================================================================== */

export interface EditorDividerProps {
  readonly vertical?: boolean;
  readonly className?: string;
  readonly style?: React.CSSProperties;
}

export function EditorDivider({
  vertical = false,
  className,
  style,
}: EditorDividerProps): React.ReactElement {
  return (
    <div
      role="separator"
      aria-orientation={vertical ? 'vertical' : 'horizontal'}
      className={[
        vertical ? 'ed-divider--vertical' : 'ed-divider--horizontal',
        className,
      ]
        .filter(Boolean)
        .join(' ')}
      style={style}
    />
  );
}

/* ============================================================================
 * 9. editor.keycap_badge — EditorKeycapBadge
 * ========================================================================== */

export interface EditorKeycapBadgeProps {
  readonly label: string;
  readonly variant?: 'primary' | 'secondary';
  readonly className?: string;
  readonly style?: React.CSSProperties;
}

export function EditorKeycapBadge({
  label,
  variant = 'primary',
  className,
  style,
}: EditorKeycapBadgeProps): React.ReactElement {
  const { themeId } = useEditorTheme();
  const stylePair =
    EDITOR_KEYCAP_THEME_STYLE_MAP[themeId] ??
    EDITOR_KEYCAP_THEME_STYLE_MAP[EDITOR_BUILTIN_THEME_IDS.Dark];

  const textVar =
    variant === 'primary'
      ? `var(--${stylePair.lightStyle})`
      : `var(--${stylePair.darkStyle})`;

  return (
    <span
      className={[
        'ed-keycap',
        variant === 'secondary' ? 'ed-keycap--secondary' : undefined,
        className,
      ]
        .filter(Boolean)
        .join(' ')}
      style={{ color: textVar, ...style }}
    >
      {label}
    </span>
  );
}

/* ============================================================================
 * 10. editor.button — EditorButton (editorUI:Button)
 * ========================================================================== */

export type EditorButtonVariant = 'primary' | 'secondary' | 'confirmation' | 'destructive';

export interface EditorButtonProps {
  readonly children?: React.ReactNode;
  readonly icon?: EditorIconIdentifier;
  readonly variant?: EditorButtonVariant;
  readonly disabled?: boolean;
  readonly onClick?: () => void;
  readonly minWidth?: number;
  readonly height?: number;
  readonly iconSizeOverride?: number;
  readonly hideLabel?: boolean;
  readonly insetFocus?: boolean;
  readonly testId?: string;
  readonly forceState?: 'hovered' | 'focused' | 'pressed';
  readonly className?: string;
  readonly style?: React.CSSProperties;
}

export function EditorButton({
  children,
  icon,
  variant = 'primary',
  disabled = false,
  onClick,
  minWidth,
  height = 3.6,
  iconSizeOverride = 2.4,
  hideLabel = false,
  insetFocus = false,
  testId,
  forceState,
  className,
  style,
}: EditorButtonProps): React.ReactElement {
  const iconOnly = hideLabel || children === undefined || children === null || children === '';
  const iconColor = disabled
    ? 'var(--disableFill)'
    : variant === 'confirmation'
      ? 'var(--confirmFill)'
      : variant === 'destructive'
        ? 'var(--destroyFill)'
        : variant === 'secondary'
          ? 'var(--secondaryActive)'
          : 'var(--primaryActive)';

  return (
    <button
      type="button"
      disabled={disabled}
      data-testid={testId}
      onClick={onClick}
      className={[
        'ed-btn',
        variant !== 'primary' ? `ed-btn--${variant}` : undefined,
        iconOnly ? 'ed-btn--icon-only' : undefined,
        insetFocus ? 'ed-btn--inset-focus' : undefined,
        forceState === 'hovered' ? 'is-hovered' : undefined,
        forceState === 'focused' ? 'is-focused' : undefined,
        forceState === 'pressed' ? 'is-pressed' : undefined,
        disabled ? 'is-disabled' : undefined,
        className,
      ]
        .filter(Boolean)
        .join(' ')}
      style={{
        minWidth: minWidth !== undefined ? `${minWidth}rem` : undefined,
        height: `${height}rem`,
        ...style,
      }}
    >
      {icon && (
        <EditorIcon
          icon={icon}
          sizeOverride={iconSizeOverride}
          maskColor={iconColor}
          imageState={disabled ? 'disabled' : 'active'}
        />
      )}
      {!iconOnly && <span style={{ overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>{children}</span>}
    </button>
  );
}

/* ============================================================================
 * 11. editor.icon_button — EditorIconButton
 * ========================================================================== */

export interface EditorIconButtonProps {
  readonly icon: EditorIconIdentifier;
  readonly onClick?: () => void;
  readonly iconRotation?: EditorIconRotation;
  readonly iconSize?: EditorIconSizeProp;
  readonly iconAnimation?: EditorImageAnimationConfig;
  readonly disabled?: boolean;
  readonly insetFocus?: boolean;
  readonly sizeOverride?: number;
  readonly variant?: 'primary' | 'secondary' | 'mute';
  readonly title?: string;
  readonly dataTestId?: string;
  readonly className?: string;
  readonly style?: React.CSSProperties;
}

export function EditorIconButton({
  icon,
  onClick,
  iconRotation = 0,
  iconSize = 'Medium',
  iconAnimation,
  disabled = false,
  insetFocus = false,
  sizeOverride,
  variant = 'primary',
  title,
  dataTestId,
  className,
  style,
}: EditorIconButtonProps): React.ReactElement {
  return (
    <button
      type="button"
      disabled={disabled}
      title={title}
      aria-label={title || icon}
      data-testid={dataTestId}
      onClick={onClick}
      className={[
        'ed-icon-btn',
        `ed-icon-btn--${variant}`,
        insetFocus ? 'ed-btn--inset-focus' : undefined,
        className,
      ]
        .filter(Boolean)
        .join(' ')}
      style={{
        width: sizeOverride !== undefined ? `${sizeOverride + 0.8}rem` : undefined,
        height: sizeOverride !== undefined ? `${sizeOverride + 0.8}rem` : undefined,
        ...style,
      }}
    >
      <EditorIcon
        icon={icon}
        iconSize={iconSize}
        sizeOverride={sizeOverride}
        rotationClockWise={iconRotation}
        animation={iconAnimation}
        variant={variant === 'secondary' ? 'secondary' : 'primary'}
        imageState={disabled ? 'disabled' : variant === 'mute' ? 'mute' : 'active'}
      />
    </button>
  );
}

/* ============================================================================
 * 12. editor.button_pane — EditorButtonPane (editorUI:ButtonPane)
 * ========================================================================== */

export interface EditorButtonPaneItem {
  readonly id: string;
  readonly label: string;
  readonly icon?: EditorIconIdentifier;
  readonly variant?: EditorButtonVariant;
  readonly disabled?: boolean;
  readonly onClick?: () => void;
}

export interface EditorButtonPaneProps {
  readonly items: readonly EditorButtonPaneItem[];
  readonly layout?: 'Vertical' | 'Horizontal' | 'Wrapping';
  readonly margins?: EditorMarginFlags;
  readonly itemWidth?: number;
  readonly className?: string;
}

export function EditorButtonPane({
  items,
  layout = 'Wrapping',
  margins = 'None',
  itemWidth,
  className,
}: EditorButtonPaneProps): React.ReactElement {
  return (
    <EditorFlexBox margins={margins} className={className}>
      <div className={`ed-button-pane ed-button-pane--${layout}`}>
        {items.map((item) => (
          <EditorButton
            key={item.id}
            icon={item.icon}
            variant={item.variant}
            disabled={item.disabled}
            minWidth={itemWidth}
            onClick={item.onClick}
            style={layout === 'Vertical' ? { width: '100%' } : undefined}
          >
            {item.label}
          </EditorButton>
        ))}
      </div>
    </EditorFlexBox>
  );
}

/* ============================================================================
 * 13. editor.link — EditorLink (editorUI:Link)
 * ========================================================================== */

export interface EditorLinkProps {
  readonly text: string;
  readonly link?: string;
  readonly variant?: 'primary' | 'coordinate3';
  readonly underline?: boolean;
  readonly showIcon?: boolean;
  readonly disabled?: boolean;
  readonly onClick?: () => void;
  readonly ellipsis?: boolean;
  readonly testId?: string;
  readonly className?: string;
}

export function EditorLink({
  text,
  link,
  variant = 'coordinate3',
  underline = false,
  showIcon = true,
  disabled = false,
  onClick,
  ellipsis = false,
  testId,
  className,
}: EditorLinkProps): React.ReactElement {
  return (
    <button
      type="button"
      disabled={disabled}
      title={link || text}
      data-testid={testId}
      onClick={onClick}
      className={[
        'ed-link',
        variant === 'coordinate3' ? 'ed-link--coordinate3' : undefined,
        underline ? 'ed-link--underline' : undefined,
        className,
      ]
        .filter(Boolean)
        .join(' ')}
    >
      <span className={ellipsis ? 'ed-link__label--ellipsis' : undefined}>{text}</span>
      {showIcon && (
        <EditorIcon
          icon="externalLinkIcon"
          sizeOverride={1.4}
          maskColor={disabled ? 'var(--disableText)' : variant === 'coordinate3' ? 'var(--coordinate3)' : 'var(--primaryActive)'}
        />
      )}
    </button>
  );
}

/* ============================================================================
 * 14. editor.toggle_button_and_group — ToggleButton, ToggleHeader, ToggleContainer
 * ========================================================================== */

export interface EditorToggleItem {
  readonly id: string;
  readonly label: string;
  readonly icon?: EditorIconIdentifier;
  readonly disabled?: boolean;
  readonly hasBadge?: boolean;
  readonly tooltip?: string;
}

export interface EditorToggleButtonProps {
  readonly item: EditorToggleItem;
  readonly selected: boolean;
  readonly hideLabel?: boolean;
  readonly textToggle?: boolean;
  readonly disabled?: boolean;
  readonly onClick: () => void;
}

export function EditorToggleButton({
  item,
  selected,
  hideLabel = false,
  textToggle = false,
  disabled = false,
  onClick,
}: EditorToggleButtonProps): React.ReactElement {
  const isDisabled = disabled || item.disabled;
  return (
    <button
      type="button"
      role="radio"
      aria-checked={selected}
      disabled={isDisabled}
      title={item.tooltip || item.label}
      onClick={onClick}
      className={[
        'ed-toggle-btn',
        selected ? 'ed-toggle-btn--selected' : undefined,
      ]
        .filter(Boolean)
        .join(' ')}
    >
      {item.icon && !textToggle && (
        <EditorIcon
          icon={item.icon}
          sizeOverride={1.8}
          imageState={isDisabled ? 'disabled' : selected ? 'active' : 'default'}
        />
      )}
      {!hideLabel && <span>{item.label}</span>}
      {item.hasBadge && <span className="ed-toggle-btn__badge" />}
    </button>
  );
}

export interface EditorToggleHeaderProps {
  readonly title: string;
  readonly expanded: boolean;
  readonly icon?: EditorIconIdentifier;
  readonly onToggle: () => void;
}

export function EditorToggleHeader({
  title,
  expanded,
  icon,
  onToggle,
}: EditorToggleHeaderProps): React.ReactElement {
  return (
    <button type="button" className="ed-toggle-header" onClick={onToggle}>
      <span style={{ display: 'inline-flex', alignItems: 'center', gap: '0.6rem' }}>
        {icon && <EditorIcon icon={icon} sizeOverride={1.6} imageState="active" />}
        <EditorText inline bold variant="primaryActive">
          {title}
        </EditorText>
      </span>
      <EditorIcon
        icon={expanded ? 'chevronUpIconMedium' : 'chevronDownIconMedium'}
        iconSize="Medium"
        imageState="active"
      />
    </button>
  );
}

export interface EditorToggleContainerProps {
  readonly title?: string;
  readonly items: readonly EditorToggleItem[];
  readonly value: string;
  readonly onChange: (id: string) => void;
  readonly enable?: boolean;
  readonly hideLabel?: boolean;
  readonly hideEntryLabels?: boolean;
  readonly textToggle?: boolean;
  readonly collapsible?: boolean;
  readonly enablePagination?: boolean;
  readonly pageSize?: number;
  readonly scrollToChangePages?: boolean;
  readonly className?: string;
}

export function EditorToggleContainer({
  title,
  items,
  value,
  onChange,
  enable = true,
  hideLabel = false,
  hideEntryLabels = false,
  textToggle = false,
  collapsible = false,
  enablePagination = false,
  pageSize = 3,
  scrollToChangePages = false,
  className,
}: EditorToggleContainerProps): React.ReactElement {
  const [expanded, setExpanded] = useState(true);
  const [page, setPage] = useState(0);

  const totalPages = enablePagination ? Math.max(1, Math.ceil(items.length / pageSize)) : 1;
  const clampedPage = Math.min(page, totalPages - 1);
  const visibleItems = enablePagination
    ? items.slice(clampedPage * pageSize, clampedPage * pageSize + pageSize)
    : items;

  return (
    <div
      className={['ed-toggle-group', className].filter(Boolean).join(' ')}
      onWheel={(e) => {
        if (!enablePagination || !scrollToChangePages || totalPages <= 1) return;
        e.preventDefault();
        setPage((p) =>
          e.deltaY > 0 ? Math.min(totalPages - 1, p + 1) : Math.max(0, p - 1),
        );
      }}
    >
      {title && !hideLabel && collapsible && (
        <EditorToggleHeader
          title={title}
          expanded={expanded}
          onToggle={() => setExpanded((v) => !v)}
        />
      )}
      {title && !hideLabel && !collapsible && (
        <EditorText variant="primaryDefault">{title}</EditorText>
      )}
      {expanded && (
        <div style={{ display: 'flex', alignItems: 'stretch', gap: '0.2rem' }}>
          {enablePagination && totalPages > 1 && (
            <EditorIconButton
              icon="chevronLeftIconMedium"
              disabled={!enable || clampedPage === 0}
              onClick={() => setPage((p) => Math.max(0, p - 1))}
              title="Previous page"
            />
          )}
          <div className="ed-toggle-strip" role="radiogroup" aria-label={title}>
            {visibleItems.map((item) => (
              <EditorToggleButton
                key={item.id}
                item={item}
                selected={item.id === value}
                hideLabel={hideEntryLabels}
                textToggle={textToggle}
                disabled={!enable}
                onClick={() => onChange(item.id)}
              />
            ))}
          </div>
          {enablePagination && totalPages > 1 && (
            <EditorIconButton
              icon="chevronRightIconMedium"
              disabled={!enable || clampedPage >= totalPages - 1}
              onClick={() => setPage((p) => Math.min(totalPages - 1, p + 1))}
              title="Next page"
            />
          )}
        </div>
      )}
    </div>
  );
}
