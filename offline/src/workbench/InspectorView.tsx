import React, { useEffect, useMemo, useState } from 'react';
import {
  ORE_DURATIONS,
  ORE_EASINGS,
  ORE_GRADIENTS,
  useAnimation,
} from '../core/animations';
import { ACTIVE_URL_SCHEMES, resolveOreUrl } from '../core/assets';
import { COMMAND_GROUP_NAMES, useCommandRegistry } from '../core/commands';
import { useDisplay } from '../core/display';
import {
  NO_VALUE,
  useFacetMap,
  useFacetRegistry,
  useFacetState,
  useFacetUnwrap,
} from '../core/facet';
import {
  FloatingFocusOverlay,
  InputMethod,
  useFocusNode,
  useInput,
} from '../core/input';
import {
  formatLocalizationTemplate,
  MINECRAFT_COLOR_CODE_LIST,
  MinecraftFormattedText,
  useLocale,
} from '../core/locale';
import { ALL_KNOWN_QUERY_NAMES, useQuery, useQueryRegistry } from '../core/query';
import {
  OreRouteTransitionView,
  useOreRouter,
  type OreRouteTransitionType,
} from '../core/router';
import { ORE_SOUND_CATALOG, useSound } from '../core/sound';
import {
  BUILTIN_SEMANTIC_COLLECTION_IDS,
  compileNineSliceStyle,
  compileNineSliceTokens,
  compileSemanticCollectionCss,
  EDITOR_BUILTIN_THEME_IDS,
  EDITOR_COLOR_THEME_CSS_VARS,
  EDITOR_THEME_PALETTES,
  EditorThemeScope,
  GAMEPLAY_THEME_SCOPES,
  GameplayScopeWrapper,
  isSpecularBevelPair,
  ORE_FONT_CATALOG,
  SEMANTIC_STATES,
  useOreTheme,
  type SemanticState,
} from '../core/theme';

type InspectorTabId = 'semantic' | 'themes' | 'fonts' | 'animations' | 'assets' | 'runtime';

const INPUT_METHOD_ZH: Record<InputMethod, string> = {
  [InputMethod.Gamepad]: '手柄',
  [InputMethod.Touch]: '触屏 (移动/Pocket)',
  [InputMethod.Mouse]: '鼠标 (PC)',
  [InputMethod.Keyboard]: '键盘',
  [InputMethod.GamepadAndMouse]: '手柄 + 鼠标',
};

const SEMANTIC_STATE_ZH: Record<SemanticState, string> = {
  default: '默认 (default)',
  hovered: '悬停 (hovered)',
  pressed: '按下 (pressed)',
  disabled: '禁用 (disabled)',
  focused: '聚焦 (focused)',
  selected: '选中 (selected)',
};

const NINE_SLICE_SAMPLES = [
  {
    id: 'panel',
    label: 'DDUI 凸起控件面板',
    src: '/hbui/assets/neutral-elevated-control-panel-959f59be1463847c54aa.png',
    slice: [4, 4, 6, 4] as const,
    scale: 0.5,
  },
  {
    id: 'textfield',
    label: 'Menus 基础文本输入框',
    src: '/hbui/assets/baseTextField_default-33dae40b27666a85cc6e.png',
    slice: [3, 1, 1, 1] as const,
    scale: 0.5,
  },
  {
    id: 'furnace',
    label: '熔炉容器输入面板',
    src: '/hbui/assets/container_furnace_input-ddcdacda8e17517488f9.png',
    slice: [6, 6, 8, 6] as const,
    scale: 0.5,
  },
] as const;

/* ==================== 标签 1：语义令牌 ==================== */

function SemanticTokensTab(): React.ReactElement {
  const { activeCollectionId, activeCollection, setActiveCollectionId, collections } = useOreTheme();
  const [selectedState, setSelectedState] = useState<SemanticState>('default');
  const [showCss, setShowCss] = useState(false);

  const compiledCss = useMemo(
    () => compileSemanticCollectionCss(activeCollection),
    [activeCollection],
  );

  const colorEntries = useMemo(
    () => Object.entries(activeCollection.color ?? {}),
    [activeCollection],
  );

  return (
    <div>
      <div className="wb-section">
        <div className="wb-section-title">
          <span>语义令牌集合（已解析 {Object.keys(collections).length} / 11 套）</span>
          <div style={{ display: 'flex', gap: 6, alignItems: 'center' }}>
            <span className="wb-pill">style#semantic-tokens-collection-id-{activeCollectionId}</span>
            <button type="button" className="wb-btn" onClick={() => setShowCss((v) => !v)}>
              {showCss ? '隐藏注入的 CSS' : '查看注入的 CSS'}
            </button>
          </div>
        </div>

        <div className="wb-presets-row" style={{ marginBottom: 10 }}>
          {BUILTIN_SEMANTIC_COLLECTION_IDS.map((colId) => (
            <button
              key={colId}
              type="button"
              className={`wb-preset-chip ${activeCollectionId === colId ? 'active' : ''}`}
              onClick={() => setActiveCollectionId(colId)}
            >
              {colId}
            </button>
          ))}
        </div>

        <div style={{ display: 'flex', gap: 6, flexWrap: 'wrap', alignItems: 'center', marginBottom: 12 }}>
          <span className="wb-control-label">交互状态筛选：</span>
          {SEMANTIC_STATES.map((st) => (
            <button
              key={st}
              type="button"
              className={`wb-preset-chip ${selectedState === st ? 'active' : ''}`}
              onClick={() => setSelectedState(st)}
            >
              {SEMANTIC_STATE_ZH[st] ?? st}
            </button>
          ))}
        </div>

        {showCss && (
          <div className="wb-code-box" style={{ marginBottom: 12 }}>
            {compiledCss || '/* 该语义集合仅覆盖音效或组件参数，不包含自定义颜色变量 */'}
          </div>
        )}

        <div className="wb-grid-auto">
          {colorEntries.map(([role, propTree]) => {
            if (!propTree) return null;
            return (
              <div key={role} className="wb-card">
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                  <strong className="wb-mono" style={{ color: '#a0e081' }}>
                    {role}
                  </strong>
                  <span className="wb-pill">{Object.keys(propTree).length} 项属性</span>
                </div>
                <div className="wb-swatch-row">
                  {Object.entries(propTree).map(([prop, node]) => {
                    if (!node || typeof node !== 'object') return null;
                    const rec = node as Record<string, unknown>;
                    const candidate =
                      selectedState in rec
                        ? rec[selectedState]
                        : 'default' in rec
                          ? rec.default
                          : rec.regular && typeof rec.regular === 'object'
                            ? ((rec.regular as Record<string, unknown>)[selectedState] ??
                              (rec.regular as Record<string, unknown>).default)
                            : undefined;
                    if (!candidate) return null;

                    if (isSpecularBevelPair(candidate)) {
                      return (
                        <div
                          key={prop}
                          className="wb-swatch"
                          title={`高光顶部: ${candidate.top} / 阴影底部: ${candidate.bottom}`}
                        >
                          <span
                            className="wb-swatch-chip"
                            style={{
                              background: '#2b2c2e',
                              borderTop: `4px solid ${candidate.top}`,
                              borderLeft: `4px solid ${candidate.top}`,
                              borderBottom: `4px solid ${candidate.bottom}`,
                              borderRight: `4px solid ${candidate.bottom}`,
                            }}
                          />
                          <span>{prop}</span>
                        </div>
                      );
                    }

                    const colorStr = String(candidate);
                    return (
                      <div key={prop} className="wb-swatch" title={`${prop} (${selectedState}): ${colorStr}`}>
                        <span className="wb-swatch-chip" style={{ background: colorStr }} />
                        <span>{prop}</span>
                        <span className="wb-mono wb-muted">{colorStr}</span>
                      </div>
                    );
                  })}
                </div>
              </div>
            );
          })}
        </div>
      </div>
    </div>
  );
}

/* ==================== 标签 2：主题与九宫格 ==================== */

function ThemesAndNineSliceTab(): React.ReactElement {
  const { guiScale, cssVars } = useDisplay();
  const { editorThemeId, setEditorThemeId, gameplayScope, setGameplayScope, loadedLayers } =
    useOreTheme();

  const [sampleIdx, setSampleIdx] = useState(0);
  const [sliceScale, setSliceScale] = useState(0.5);
  const [scopeSearch, setScopeSearch] = useState('');

  const sample = NINE_SLICE_SAMPLES[sampleIdx];
  const compiledTokens = useMemo(
    () =>
      compileNineSliceTokens({
        src: sample.src,
        slice: sample.slice,
        scale: sliceScale,
      }),
    [sample, sliceScale],
  );
  const nineSliceStyle = useMemo(
    () =>
      compileNineSliceStyle({
        src: sample.src,
        slice: sample.slice,
        scale: sliceScale,
      }),
    [sample, sliceScale],
  );

  const filteredScopes = useMemo(() => {
    const q = scopeSearch.trim().toLowerCase();
    if (!q) return GAMEPLAY_THEME_SCOPES;
    return GAMEPLAY_THEME_SCOPES.filter(
      (s) => s.className.toLowerCase().includes(q) || s.selector.toLowerCase().includes(q),
    );
  }, [scopeSearch]);

  const activeScopeDesc =
    GAMEPLAY_THEME_SCOPES.find((s) => s.className === gameplayScope) ?? GAMEPLAY_THEME_SCOPES[0];
  const activeEditorPalette = EDITOR_THEME_PALETTES[editorThemeId];

  return (
    <div>
      {/* 显示与像素网格遥测 */}
      <div className="wb-section">
        <div className="wb-section-title">
          <span>三层主题样式表与 GUI 缩放引擎</span>
          <span className="wb-pill">
            guiScale={guiScale} | 1rem={cssVars.baseFontSizePx}px | 0.2rem={guiScale}px
          </span>
        </div>
        <div style={{ display: 'flex', flexWrap: 'wrap', gap: 10 }}>
          <span className="wb-pill">已加载样式层：{loadedLayers.join('、') || '无'}</span>
          <span className="wb-pill">--baseFontSize: {cssVars.baseFontSizePx}px</span>
          <span className="wb-pill">--base1Scale: {cssVars.base1ScalePx}px</span>
          <span className="wb-pill">--base1ScaleNeg: {cssVars.base1ScaleNegPx}px</span>
          <span className="wb-pill">--minBorderWidth: {cssVars.minBorderWidthPx}px</span>
        </div>
      </div>

      {/* 九宫格实时编译器 */}
      <div className="wb-section">
        <div className="wb-section-title">
          <span>DDUI 与菜单九宫格编译器（<code>compileNineSliceStyle</code>）</span>
          <span className="wb-pill">默认换算：slice × 0.2rem @ scale=0.5</span>
        </div>

        <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap', alignItems: 'center', marginBottom: 12 }}>
          {NINE_SLICE_SAMPLES.map((item, idx) => (
            <button
              key={item.id}
              type="button"
              className={`wb-preset-chip ${sampleIdx === idx ? 'active' : ''}`}
              onClick={() => setSampleIdx(idx)}
            >
              {item.label}
            </button>
          ))}
          <label className="wb-control">
            <span className="wb-control-label">切片倍率</span>
            <select
              className="wb-select"
              value={String(sliceScale)}
              onChange={(e) => setSliceScale(Number(e.target.value))}
            >
              <option value="0.5">0.5 (默认 0.2rem/px)</option>
              <option value="1">1.0 (0.1rem/px)</option>
              <option value="0.25">0.25 (0.4rem/px)</option>
            </select>
          </label>
        </div>

        <div style={{ display: 'grid', gridTemplateColumns: 'minmax(240px, 1fr) 1fr', gap: 12 }}>
          <div
            style={{
              ...nineSliceStyle,
              padding: '1.2rem 1.6rem',
              minHeight: '9rem',
              display: 'flex',
              flexDirection: 'column',
              justifyContent: 'center',
              color: '#ffffff',
              fontFamily: 'var(--oreFontBody)',
            }}
          >
            <div style={{ fontFamily: 'var(--oreFontHeading)', fontSize: '2rem', marginBottom: '0.4rem' }}>
              {sample.label}
            </div>
            <div style={{ fontSize: '1.4rem', color: '#e6e8eb' }}>
              当前在 guiScale={guiScale}（1rem = {cssVars.baseFontSizePx}px）下按 rem 像素栅格实时渲染。
            </div>
          </div>
          <div className="wb-code-box">{JSON.stringify(compiledTokens, null, 2)}</div>
        </div>
      </div>

      {/* 局内 57 套容器主题作用域 */}
      <div className="wb-section">
        <div className="wb-section-title">
          <span>局内容器主题作用域（已验证 {GAMEPLAY_THEME_SCOPES.length} 套）</span>
          <input
            type="text"
            className="wb-input"
            placeholder="筛选作用域（如 shulker、anvil、furnace）…"
            value={scopeSearch}
            onChange={(e) => setScopeSearch(e.target.value)}
            style={{ width: 280 }}
          />
        </div>

        <div style={{ display: 'grid', gridTemplateColumns: '1.2fr 1fr', gap: 12 }}>
          <div
            style={{
              maxHeight: 210,
              overflowY: 'auto',
              display: 'flex',
              flexWrap: 'wrap',
              gap: 5,
              alignContent: 'flex-start',
              padding: 6,
              background: '#141516',
              border: '1px solid #313233',
            }}
          >
            {filteredScopes.map((sc) => (
              <button
                key={sc.selector}
                type="button"
                className={`wb-preset-chip ${gameplayScope === sc.className ? 'active' : ''}`}
                onClick={() => setGameplayScope(sc.className)}
                title={`${sc.selector}（${sc.tokenCount} 条令牌）`}
              >
                .{sc.className} ({sc.tokenCount})
              </button>
            ))}
          </div>

          <GameplayScopeWrapper
            scope={gameplayScope}
            style={{
              background: '#18191a',
              border: '1px solid #3c3d3f',
              padding: 12,
              minHeight: 160,
            }}
          >
            <div
              style={{
                borderStyle: 'solid',
                borderImageSource: 'var(--panelBorderImageSource)',
                borderImageSlice: 'var(--panelBorderImageSlice)',
                borderImageWidth: 'var(--panelBorderImageWidth)',
                borderTopWidth: 'var(--panelBorderTopWidth)',
                borderRightWidth: 'var(--panelBorderRightWidth)',
                borderBottomWidth: 'var(--panelBorderBottomWidth)',
                borderLeftWidth: 'var(--panelBorderLeftWidth)',
                padding: '1rem',
                color: 'var(--typographyColor, #ffffff)',
                fontFamily: 'var(--oreFontBody)',
                imageRendering: 'pixelated',
              }}
            >
              <div style={{ fontSize: '1.6rem', fontWeight: 700, marginBottom: '0.6rem' }}>
                当前作用域：{activeScopeDesc.selector}
              </div>
              <div style={{ display: 'flex', gap: '0.6rem', alignItems: 'center' }}>
                {[0, 1, 2].map((slotIdx) => (
                  <div
                    key={slotIdx}
                    style={{
                      width: '3.6rem',
                      height: '3.6rem',
                      borderStyle: 'solid',
                      borderImageSource: 'var(--containerItemDefaultBorderImageSource)',
                      borderImageSlice: 'var(--containerItemDefaultBorderImageSlice)',
                      borderImageWidth: 'var(--containerItemDefaultBorderImageWidth)',
                      borderWidth: '0.2rem',
                      imageRendering: 'pixelated',
                    }}
                  />
                ))}
                <span style={{ fontSize: '1.2rem' }}>已生效 {activeScopeDesc.tokenCount} 条 CSS 令牌</span>
              </div>
            </div>
          </GameplayScopeWrapper>
        </div>
      </div>

      {/* 编辑器 4 套主题调色盘 */}
      <div className="wb-section">
        <div className="wb-section-title">
          <span>编辑器 4 套主题变量注入器（每套 52 项颜色令牌）</span>
          <div style={{ display: 'flex', gap: 6 }}>
            {EDITOR_BUILTIN_THEME_IDS.map((tid) => (
              <button
                key={tid}
                type="button"
                className={`wb-preset-chip ${editorThemeId === tid ? 'active' : ''}`}
                onClick={() => setEditorThemeId(tid)}
              >
                {EDITOR_THEME_PALETTES[tid].label}
              </button>
            ))}
          </div>
        </div>

        <EditorThemeScope
          themeId={editorThemeId}
          style={{
            background: 'var(--panelBackground)',
            color: 'var(--primaryDefault)',
            border: '2px solid var(--panelBorder)',
            padding: 12,
            marginBottom: 10,
          }}
        >
          <div
            style={{
              background: 'var(--titleBarBackground)',
              color: 'var(--primaryActive)',
              padding: '6px 10px',
              borderBottom: '1px solid var(--panelBorder)',
              marginBottom: 10,
              display: 'flex',
              justifyContent: 'space-between',
            }}
          >
            <strong>编辑器主题预览 — {activeEditorPalette.label} ({editorThemeId})</strong>
            <span style={{ color: 'var(--warning)' }}>警告提示</span>
          </div>
          <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap' }}>
            <span style={{ padding: '4px 10px', background: 'var(--confirm1)', color: 'var(--confirmFill)' }}>
              确认操作
            </span>
            <span style={{ padding: '4px 10px', background: 'var(--destroy1)', color: 'var(--destroyFill)' }}>
              危险删除
            </span>
            <span style={{ padding: '4px 10px', background: 'var(--info2)', color: 'var(--infoFill)' }}>
              信息高亮
            </span>
            <span style={{ padding: '4px 10px', border: '1px solid var(--coordinate1)', color: 'var(--coordinate1)' }}>
              X 轴
            </span>
            <span style={{ padding: '4px 10px', border: '1px solid var(--coordinate2)', color: 'var(--coordinate2)' }}>
              Y 轴
            </span>
            <span style={{ padding: '4px 10px', border: '1px solid var(--coordinate3)', color: 'var(--coordinate3)' }}>
              Z 轴
            </span>
          </div>
        </EditorThemeScope>

        <div className="wb-swatch-row">
          {Object.entries(EDITOR_COLOR_THEME_CSS_VARS).map(([key, cssVar]) => {
            const hex = activeEditorPalette.colors[key] ?? '#000000';
            return (
              <div key={key} className="wb-swatch" title={`${key} -> ${cssVar}: ${hex}`}>
                <span className="wb-swatch-chip" style={{ background: hex }} />
                <span className="wb-mono">{cssVar}</span>
                <span className="wb-muted">{hex}</span>
              </div>
            );
          })}
        </div>
      </div>
    </div>
  );
}

/* ==================== 标签 3：字体与 § 格式化 ==================== */

function FontsAndLocaleTab(): React.ReactElement {
  const { locale, keyCount, loading, dictionary, translate } = useLocale();
  const [sampleText, setSampleText] = useState(
    '§l§6我的世界 §bOre UI §a1.26.71 §r— §g矿币 §s钻石 §u紫水晶 §v树脂 §o斜体 §k随机字符§r Hello World',
  );
  const [langSearch, setLangSearch] = useState('play');
  const [param1, setParam1] = useState('史蒂夫');
  const [param2, setParam2] = useState('1.26.71');

  const matchingLangKeys = useMemo(() => {
    const q = langSearch.trim().toLowerCase();
    const entries = Object.entries(dictionary);
    if (!q) return entries.slice(0, 20);
    const out: Array<[string, string]> = [];
    for (const entry of entries) {
      if (entry[0].toLowerCase().includes(q) || entry[1].toLowerCase().includes(q)) {
        out.push(entry);
        if (out.length >= 24) break;
      }
    }
    return out;
  }, [dictionary, langSearch]);

  return (
    <div>
      {/* § 格式化测试场 */}
      <div className="wb-section">
        <div className="wb-section-title">
          <span>Minecraft `§` 文本格式化引擎（全部 28 种官方色码 + §l / §o / §k / §r）</span>
          <span className="wb-pill">100% 提取自 index.js 源码</span>
        </div>

        <input
          type="text"
          className="wb-input"
          value={sampleText}
          onChange={(e) => setSampleText(e.target.value)}
          style={{ width: '100%', marginBottom: 10, fontFamily: 'monospace' }}
        />

        <div
          style={{
            background: '#141516',
            border: '2px solid #48494a',
            padding: '1.2rem',
            marginBottom: 10,
            fontFamily: 'var(--oreFontBody)',
            fontSize: '2rem',
            lineHeight: 1.4,
          }}
        >
          <MinecraftFormattedText text={sampleText} shadow />
        </div>

        <div className="wb-swatch-row">
          {MINECRAFT_COLOR_CODE_LIST.map((item) => (
            <button
              key={item.code}
              type="button"
              className="wb-swatch"
              style={{ cursor: 'pointer', color: '#e6e8eb' }}
              title={`点击插入 ${item.code}（${item.name}：前景 ${item.foreground} / 阴影 ${item.background}）`}
              onClick={() => setSampleText((prev) => `${prev} ${item.code}${item.name}`)}
            >
              <span className="wb-swatch-chip" style={{ background: item.foreground }} />
              <span className="wb-mono">{item.code}</span>
              <span className="wb-muted">{item.name}</span>
            </button>
          ))}
        </div>
      </div>

      {/* 本地化词库浏览器 */}
      <div className="wb-section">
        <div className="wb-section-title">
          <span>多语言本地化引擎（<code>/api/lang/{locale}.json</code>）</span>
          <span className="wb-pill">
            {loading ? '正在加载词库…' : `已加载 ${keyCount.toLocaleString()} 条翻译`}
          </span>
        </div>

        <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap', marginBottom: 10 }}>
          <input
            type="text"
            className="wb-input"
            value={langSearch}
            onChange={(e) => setLangSearch(e.target.value)}
            placeholder="搜索翻译键或中文/英文文本…"
            style={{ flex: 1, minWidth: 220 }}
          />
          <label className="wb-control">
            <span className="wb-control-label">参数 %1</span>
            <input
              type="text"
              className="wb-input"
              value={param1}
              onChange={(e) => setParam1(e.target.value)}
              style={{ width: 90 }}
            />
          </label>
          <label className="wb-control">
            <span className="wb-control-label">参数 %2</span>
            <input
              type="text"
              className="wb-input"
              value={param2}
              onChange={(e) => setParam2(e.target.value)}
              style={{ width: 90 }}
            />
          </label>
        </div>

        <div style={{ marginBottom: 8, padding: '6px 10px', background: '#141516', border: '1px solid #313233' }}>
          <span className="wb-muted">占位符替换预览：</span>
          <MinecraftFormattedText
            text={formatLocalizationTemplate('§a欢迎 %1 来到 §6我的世界 %2（当前语言 %s / 转义 %% 正常）！', [
              param1,
              param2,
              locale,
            ])}
          />
        </div>

        <div style={{ maxHeight: 200, overflowY: 'auto', border: '1px solid #313233' }}>
          <table className="wb-table">
            <thead>
              <tr>
                <th>翻译键 (Key)</th>
                <th>渲染结果 ({locale})</th>
              </tr>
            </thead>
            <tbody>
              {matchingLangKeys.map(([k]) => (
                <tr key={k}>
                  <td className="wb-mono" style={{ color: '#8cb3ff', fontSize: 11 }}>
                    {k}
                  </td>
                  <td>
                    <MinecraftFormattedText text={translate(k, [param1, param2])} />
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* 全部 22 套 @font-face 字体样本 */}
      <div className="wb-section">
        <div className="wb-section-title">
          <span>全部 {ORE_FONT_CATALOG.length} 套官方 `@font-face` 字体样本（<code>/hbui/fonts/*</code>）</span>
          <span className="wb-pill">原样提取自 index-9694a7298a901e20d2f8.css</span>
        </div>

        <div style={{ maxHeight: 340, overflowY: 'auto', border: '1px solid #313233' }}>
          <table className="wb-table">
            <thead>
              <tr>
                <th>#</th>
                <th>字体族名称</th>
                <th>字重 / 样式</th>
                <th>实时渲染样本</th>
              </tr>
            </thead>
            <tbody>
              {ORE_FONT_CATALOG.map((font, idx) => (
                <tr key={`${font.fileName}-${idx}`}>
                  <td className="wb-muted">{idx + 1}</td>
                  <td>
                    <strong>{font.family}</strong>
                    <div className="wb-mono wb-muted" style={{ fontSize: 10 }}>
                      {font.fileName}
                    </div>
                  </td>
                  <td className="wb-mono" style={{ fontSize: 11 }}>
                    {font.weight} / {font.style}
                    {font.pixelPerfect ? ' (逐像素)' : ''}
                  </td>
                  <td
                    style={{
                      fontFamily: `"${font.family}", sans-serif`,
                      fontWeight: Number(font.weight) || 400,
                      fontStyle: font.style,
                      fontSize: 16,
                      color: '#ffffff',
                    }}
                  >
                    Minecraft 1.26.71 — 我的世界 / 日本語 / 한국어 / العربية 0123456789
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}

/* ==================== 标签 4：动画与渐变 ==================== */

function AnimationsAndGradientsTab(): React.ReactElement {
  const { screenAnimationEnabled, animationOrNone, transitionOrNone } = useAnimation();
  const [switchOn, setSwitchOn] = useState(false);
  const [drawerOpen, setDrawerOpen] = useState(false);
  const [shakeKey, setShakeKey] = useState(0);
  const [hardcoreKey, setHardcoreKey] = useState(0);
  const [routeTransition, setRouteTransition] = useState<OreRouteTransitionType>('RouteSlideTransition');
  const [routeCycle, setRouteCycle] = useState(1);

  return (
    <div>
      <div className="wb-section">
        <div className="wb-section-title">
          <span>官方动效原语与全局动画开关（<code>screenAnimationEnabled</code>）</span>
          <span className="wb-pill">
            全局动画：{screenAnimationEnabled ? '已开启' : '已关闭'}
          </span>
        </div>

        <div style={{ display: 'flex', flexWrap: 'wrap', gap: 6, marginBottom: 12 }}>
          <span className="wb-pill">回弹曲线 bounceOut: {ORE_EASINGS.bounceOut}</span>
          <span className="wb-pill">过冲曲线 springOvershoot: {ORE_EASINGS.springOvershoot}</span>
          <span className="wb-pill">开关挤压：{ORE_DURATIONS.switchSquishMs}ms</span>
          <span className="wb-pill">抽屉滑入：{ORE_DURATIONS.drawerSlideMs}ms</span>
          <span className="wb-pill">焦点框平滑：{ORE_DURATIONS.floatingFocusMs}ms</span>
        </div>

        <div className="wb-grid-auto">
          {/* 250ms 开关挤压回弹 */}
          <div className="wb-card">
            <strong>250ms 开关挤压动效</strong>
            <div className="wb-muted">关键帧：ore-switch-squish-left / right</div>
            <button
              type="button"
              onClick={() => setSwitchOn((v) => !v)}
              style={{
                position: 'relative',
                width: '6rem',
                height: '3rem',
                background: switchOn ? '#3c8527' : '#58585a',
                border: '2px solid #1e1e1f',
                cursor: 'pointer',
                padding: 0,
              }}
            >
              <span
                key={String(switchOn)}
                style={{
                  position: 'absolute',
                  top: '0.2rem',
                  width: '2.4rem',
                  height: '2.2rem',
                  background: '#f4f6f9',
                  border: '2px solid #1e1e1f',
                  left: switchOn ? '2.8rem' : '0.2rem',
                  animation: animationOrNone(
                    `${switchOn ? 'ore-switch-squish-right' : 'ore-switch-squish-left'} ${ORE_DURATIONS.switchSquishMs}ms ${ORE_EASINGS.bounceOut} both`,
                  ),
                }}
              />
            </button>
          </div>

          {/* 275ms 抽屉滑入 */}
          <div className="wb-card">
            <strong>275ms 侧边抽屉滑入</strong>
            <div className="wb-muted">transition: transform 275ms ease-in-out</div>
            <button type="button" className="wb-btn" onClick={() => setDrawerOpen((v) => !v)}>
              {drawerOpen ? '收起抽屉' : '展开抽屉'}
            </button>
            <div
              style={{
                position: 'relative',
                height: 64,
                background: '#141516',
                border: '1px solid #3c3d3f',
                overflow: 'hidden',
              }}
            >
              <div
                style={{
                  position: 'absolute',
                  top: 0,
                  right: 0,
                  bottom: 0,
                  width: 120,
                  background: '#313233',
                  borderLeft: '2px solid #6cc349',
                  padding: 8,
                  transform: drawerOpen ? 'translateX(0%)' : 'translateX(100%)',
                  transition: transitionOrNone(`transform ${ORE_DURATIONS.drawerSlideMs}ms ease-in-out`),
                }}
              >
                社交抽屉面板
              </div>
            </div>
          </div>

          {/* 抖动与极限模式脉冲 */}
          <div className="wb-card">
            <strong>错误抖动与极限模式脉冲</strong>
            <div style={{ display: 'flex', gap: 6 }}>
              <button type="button" className="wb-btn" onClick={() => setShakeKey((k) => k + 1)}>
                触发抖动
              </button>
              <button type="button" className="wb-btn danger" onClick={() => setHardcoreKey((k) => k + 1)}>
                极限脉冲
              </button>
            </div>
            <div
              key={`sh-${shakeKey}-${hardcoreKey}`}
              style={{
                padding: 10,
                background: '#141516',
                border: '3px solid #1e1e1f',
                textAlign: 'center',
                animation: animationOrNone(
                  [
                    shakeKey > 0 ? `ore-shake ${ORE_DURATIONS.shakeMs}ms ease-in-out` : '',
                    hardcoreKey > 0 ? `ore-hardcore-border-pulse ${ORE_DURATIONS.hardcoreBorderMs}ms linear` : '',
                  ]
                    .filter(Boolean)
                    .join(', ') || 'none',
                ),
              }}
            >
              交互动效目标框
            </div>
          </div>

          {/* 路由转场动画 */}
          <div className="wb-card">
            <strong>4 种官方页面路由转场</strong>
            <div style={{ display: 'flex', gap: 6 }}>
              <select
                className="wb-select"
                value={routeTransition}
                onChange={(e) => {
                  setRouteTransition(e.target.value as OreRouteTransitionType);
                  setRouteCycle((c) => c + 1);
                }}
                style={{ flex: 1 }}
              >
                <option value="RouteSlideTransition">滑动转场 (RouteSlideTransition)</option>
                <option value="MainMenuRouteTransition">主菜单淡入 (MainMenuRouteTransition)</option>
                <option value="RouteInstantTransition">即时切换 (RouteInstantTransition)</option>
                <option value="RouteNoTransition">无转场 (RouteNoTransition)</option>
              </select>
              <button type="button" className="wb-btn" onClick={() => setRouteCycle((c) => c + 1)}>
                重播
              </button>
            </div>
            <div style={{ height: 52, overflow: 'hidden', background: '#141516', border: '1px solid #3c3d3f' }}>
              <OreRouteTransitionView
                transition={routeTransition}
                routeKey={`demo-${routeCycle}`}
                style={{
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  background: '#2a641c',
                  color: '#fff',
                  fontWeight: 700,
                }}
              >
                页面路由 #{routeCycle}
              </OreRouteTransitionView>
            </div>
          </div>
        </div>
      </div>

      {/* 全部 13 种官方 CSS 渐变 */}
      <div className="wb-section">
        <div className="wb-section-title">
          <span>全部 {ORE_GRADIENTS.length} 种官方 Ore UI CSS 渐变</span>
          <span className="wb-pill">覆盖 menus / gameplay / editor</span>
        </div>
        <div className="wb-grid-auto">
          {ORE_GRADIENTS.map((grad) => (
            <div key={grad.id} className="wb-card">
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                <strong style={{ fontSize: 12 }}>{grad.name}</strong>
                <span className="wb-pill">{grad.layer}</span>
              </div>
              <div
                style={{
                  height: 44,
                  border: '1px solid #48494a',
                  backgroundImage: grad.css,
                  backgroundColor: '#242425',
                }}
              />
              <div className="wb-muted" style={{ fontSize: 11 }}>
                {grad.usage}
              </div>
              <div className="wb-mono" style={{ fontSize: 10, color: '#8cb3ff', wordBreak: 'break-all' }}>
                {grad.css}
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}

/* ==================== 标签 5：9 种资源协议 ==================== */

function AssetsProtocolsTab(): React.ReactElement {
  const [sandboxUrl, setSandboxUrl] = useState(
    'geo-item://diamond_pickaxe?width=64&height=64',
  );
  const [previewFailed, setPreviewFailed] = useState(false);
  const trimmedSandbox = sandboxUrl.trim();
  const resolvedSandbox = trimmedSandbox ? resolveOreUrl(trimmedSandbox) : '';
  const canRenderPreview =
    resolvedSandbox.startsWith('/') ||
    resolvedSandbox.startsWith('http://') ||
    resolvedSandbox.startsWith('https://') ||
    resolvedSandbox.startsWith('data:');

  useEffect(() => {
    setPreviewFailed(false);
  }, [resolvedSandbox]);

  return (
    <div>
      <div className="wb-section">
        <div className="wb-section-title">
          <span>9 协议资源路径实时解析测试台（<code>resolveOreUrl</code>）</span>
          <span className="wb-pill">本地网关：http://127.0.0.1:4173</span>
        </div>

        <div style={{ display: 'flex', gap: 10, alignItems: 'center', flexWrap: 'wrap' }}>
          <input
            type="text"
            className="wb-input wb-mono"
            value={sandboxUrl}
            onChange={(e) => setSandboxUrl(e.target.value)}
            placeholder="输入 Ore UI 协议路径，如 geo-item://diamond_pickaxe?width=64&height=64"
            style={{ flex: 1, minWidth: 280 }}
          />
          <span className="wb-pill">→ {resolvedSandbox || '(空路径)'}</span>
          {canRenderPreview && !previewFailed ? (
            <img
              src={resolvedSandbox}
              alt="解析后的 Ore UI 资源预览"
              className="wb-pixelated"
              onError={() => setPreviewFailed(true)}
              style={{
                width: 56,
                height: 56,
                objectFit: 'contain',
                background: '#141516',
                border: '1px solid #48494a',
              }}
            />
          ) : (
            <div
              className="wb-muted"
              style={{
                width: 56,
                height: 56,
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                background: '#141516',
                border: '1px solid #48494a',
                fontSize: 10,
                textAlign: 'center',
                padding: 4,
              }}
            >
              无预览
            </div>
          )}
        </div>
      </div>

      <div className="wb-section">
        <div className="wb-section-title">
          <span>全部 {ACTIVE_URL_SCHEMES.length} 种国际版 1.26.71 C++ 活跃资源协议</span>
          <span className="wb-pill">源自 IDA 逆向与 docs/inventory/assets.json</span>
        </div>

        <div className="wb-grid-auto">
          {ACTIVE_URL_SCHEMES.map((spec) => {
            const resolved = resolveOreUrl(spec.sampleOreUrl);
            return (
              <div key={spec.scheme} className="wb-card">
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                  <strong className="wb-mono" style={{ color: '#a0e081' }}>
                    {spec.scheme}
                  </strong>
                  <span className="wb-pill">{spec.gatewayPrefix}</span>
                </div>
                <div
                  style={{
                    height: 84,
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    background: '#141516',
                    border: '1px solid #313233',
                    padding: 6,
                  }}
                >
                  <img
                    src={resolved}
                    alt={spec.scheme}
                    className="wb-pixelated"
                    style={{ maxWidth: '100%', maxHeight: '100%', objectFit: 'contain' }}
                  />
                </div>
                <div className="wb-muted" style={{ fontSize: 11 }}>
                  {spec.description}
                </div>
                <button
                  type="button"
                  className="wb-btn"
                  style={{ fontSize: 11, textAlign: 'left', overflow: 'hidden', textOverflow: 'ellipsis' }}
                  onClick={() => setSandboxUrl(spec.sampleOreUrl)}
                  title={spec.sampleOreUrl}
                >
                  测试路径：{spec.sampleOreUrl}
                </button>
              </div>
            );
          })}
        </div>
      </div>
    </div>
  );
}

/* ==================== 标签 6：运行时子系统 ==================== */

function FocusGridCell({
  row,
  col,
  label,
  onActivate,
}: {
  readonly row: number;
  readonly col: number;
  readonly label: string;
  readonly onActivate: () => void;
}): React.ReactElement {
  const { ref, isFocused, focus } = useFocusNode<HTMLButtonElement>({
    id: `inspector-grid-${row}-${col}`,
    group: 'inspector-demo-grid',
    row,
    col,
    onActivate,
  });

  return (
    <button
      ref={ref}
      type="button"
      className={`wb-btn ${isFocused ? 'primary' : ''}`}
      onClick={() => {
        focus();
        onActivate();
      }}
      style={{ padding: '12px 10px' }}
    >
      {label} ({row},{col})
    </button>
  );
}

function RuntimeSubsystemsTab(): React.ReactElement {
  const facetRegistry = useFacetRegistry();
  const queryRegistry = useQueryRegistry();
  const commandRegistry = useCommandRegistry();
  const { inputMethod, focusedNodeId, navigate, resetFocus } = useInput();
  const { play, synthEnabled, setSynthEnabled, history: soundHistory, clearHistory } = useSound();
  const router = useOreRouter();

  const [countFacet, setCountFacet] = useFacetState<number>(1);
  const doubledFacet = useFacetMap((n) => n * 2, [], [countFacet]);
  const countVal = useFacetUnwrap(countFacet, 0);
  const doubledVal = useFacetUnwrap(doubledFacet, 0);

  const [worldParam, setWorldParam] = useState('world-survival-01');
  const queryVal = useQuery<{ name: string; players: number; updatedAt: string }>(
    'vanilla.menus.localWorldQuery',
    worldParam,
  );
  const [querySearch, setQuerySearch] = useState('');

  const [cmdTick, setCmdTick] = useState(0);
  useEffect(() => commandRegistry.subscribe(() => setCmdTick((t) => t + 1)), [commandRegistry]);
  const cmdLog = useMemo(() => {
    void cmdTick;
    return commandRegistry.getLog().slice(0, 10);
  }, [commandRegistry, cmdTick]);

  useEffect(() => {
    queryRegistry.publish('vanilla.menus.localWorldQuery', [worldParam], {
      name: `生存世界 (${worldParam})`,
      players: 3,
      updatedAt: new Date().toLocaleTimeString(),
    });
  }, [queryRegistry, worldParam]);

  const filteredQueries = useMemo(() => {
    const q = querySearch.trim().toLowerCase();
    if (!q) return ALL_KNOWN_QUERY_NAMES.slice(0, 18);
    return ALL_KNOWN_QUERY_NAMES.filter((name) => name.toLowerCase().includes(q)).slice(0, 24);
  }, [querySearch]);

  const [lastActivatedCell, setLastActivatedCell] = useState<string>('无');

  return (
    <div>
      {/* 2D 空间焦点导航与 80ms 悬浮焦点框 */}
      <div className="wb-section">
        <div className="wb-section-title">
          <span>2D 空间焦点网格与 80ms 悬浮焦点框（<code>core:focus:*</code>）</span>
          <span className="wb-pill">
            当前输入：{INPUT_METHOD_ZH[inputMethod]} | 焦点节点：{focusedNodeId ?? '无'}
          </span>
        </div>

        <div style={{ display: 'flex', gap: 6, flexWrap: 'wrap', marginBottom: 10 }}>
          <button type="button" className="wb-btn" onClick={() => navigate('up')}>
            ↑ 上移
          </button>
          <button type="button" className="wb-btn" onClick={() => navigate('down')}>
            ↓ 下移
          </button>
          <button type="button" className="wb-btn" onClick={() => navigate('left')}>
            ← 左移
          </button>
          <button type="button" className="wb-btn" onClick={() => navigate('right')}>
            → 右移
          </button>
          <button type="button" className="wb-btn" onClick={resetFocus}>
            重置焦点
          </button>
          <span className="wb-muted" style={{ alignSelf: 'center' }}>
            可使用键盘方向键或点击按钮测试（最近触发：{lastActivatedCell}）
          </span>
        </div>

        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, minmax(120px, 180px))', gap: 10 }}>
          {[
            [0, 0, '游玩'],
            [0, 1, '设置'],
            [0, 2, '市场'],
            [1, 0, '背包'],
            [1, 1, '熔炉'],
            [1, 2, '铁砧'],
          ].map(([r, c, label]) => (
            <FocusGridCell
              key={`${r}-${c}`}
              row={r as number}
              col={c as number}
              label={label as string}
              onActivate={() => {
                setLastActivatedCell(String(label));
                play('random.click');
              }}
            />
          ))}
        </div>
        <FloatingFocusOverlay forceVisible />
      </div>

      {/* 交互音效测试板 */}
      <div className="wb-section">
        <div className="wb-section-title">
          <span>Ore UI 交互音效引擎（全部 {ORE_SOUND_CATALOG.length} 种官方 UI 音效 ID）</span>
          <div style={{ display: 'flex', gap: 8, alignItems: 'center' }}>
            <label style={{ display: 'inline-flex', alignItems: 'center', gap: 4, cursor: 'pointer' }}>
              <input
                type="checkbox"
                checked={synthEnabled}
                onChange={(e) => setSynthEnabled(e.target.checked)}
              />
              <span>启用 WebAudio 试听合成</span>
            </label>
            <button type="button" className="wb-btn" onClick={clearHistory}>
              清空日志
            </button>
          </div>
        </div>

        <div style={{ display: 'flex', flexWrap: 'wrap', gap: 6, marginBottom: 10 }}>
          {ORE_SOUND_CATALOG.map((snd) => (
            <button
              key={snd.id}
              type="button"
              className="wb-btn"
              title={snd.description}
              onClick={() => play(snd.id)}
            >
              ▶ {snd.id}
            </button>
          ))}
        </div>

        <div className="wb-code-box" style={{ maxHeight: 110 }}>
          {soundHistory.length === 0
            ? '点击上方任意音效按钮即可试听 WebAudio 合成音效并记录调用事件。'
            : soundHistory
                .slice(0, 8)
                .map(
                  (h) =>
                    `#${h.instanceId} ${new Date(h.timestamp).toTimeString().slice(0, 8)} ${h.soundId} (音量=${h.volume}, 音调=${h.pitch}, 合成=${h.synthPlayed})`,
                )
                .join('\n')}
        </div>
      </div>

      {/* 响应式 Facet + 参数化 Query + 路由 */}
      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 12 }}>
        <div className="wb-section" style={{ marginBottom: 0 }}>
          <div className="wb-section-title">
            <span>响应式 Facet 与路由栈状态</span>
            <span className="wb-pill">{facetRegistry.listNames().length} 个核心 Facet</span>
          </div>

          <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap', alignItems: 'center', marginBottom: 10 }}>
            <button
              type="button"
              className="wb-btn primary"
              onClick={() => setCountFacet((prev) => (prev === NO_VALUE ? 1 : prev + 1))}
            >
              计数 +1 ({countVal})
            </button>
            <span className="wb-pill">派生 useFacetMap(n×2) = {doubledVal}</span>
            <button
              type="button"
              className="wb-btn"
              onClick={() => router.push(`/demo-route-${countVal}`)}
            >
              路由入栈 push()
            </button>
            <button type="button" className="wb-btn" onClick={router.back} disabled={!router.canGoBack}>
              返回 back()
            </button>
          </div>

          <div className="wb-code-box" style={{ maxHeight: 150 }}>
            {JSON.stringify(
              {
                router: {
                  pathname: router.location.pathname,
                  action: router.action,
                  length: router.length,
                },
                registeredFacets: facetRegistry.listNames(),
              },
              null,
              2,
            )}
          </div>
        </div>

        <div className="wb-section" style={{ marginBottom: 0 }}>
          <div className="wb-section-title">
            <span>参数化 Query 引擎（共 {ALL_KNOWN_QUERY_NAMES.length} 个官方查询）</span>
            <span className="wb-pill">Zu / nt 深比较去重</span>
          </div>

          <div style={{ display: 'flex', gap: 6, marginBottom: 8 }}>
            <input
              type="text"
              className="wb-input wb-mono"
              value={worldParam}
              onChange={(e) => setWorldParam(e.target.value)}
              style={{ flex: 1 }}
            />
            <button
              type="button"
              className="wb-btn primary"
              onClick={() =>
                queryRegistry.publish('vanilla.menus.localWorldQuery', [worldParam], {
                  name: `生存世界 (${worldParam})`,
                  players: Math.floor(Math.random() * 8) + 1,
                  updatedAt: new Date().toLocaleTimeString(),
                })
              }
            >
              推送数据更新
            </button>
          </div>

          <div className="wb-code-box" style={{ maxHeight: 80, marginBottom: 8 }}>
            {queryVal === NO_VALUE ? 'NO_VALUE' : JSON.stringify(queryVal)}
          </div>

          <input
            type="text"
            className="wb-input"
            placeholder="筛选全部 103 个官方 Query 名称…"
            value={querySearch}
            onChange={(e) => setQuerySearch(e.target.value)}
            style={{ width: '100%', marginBottom: 6 }}
          />
          <div style={{ display: 'flex', flexWrap: 'wrap', gap: 4, maxHeight: 74, overflowY: 'auto' }}>
            {filteredQueries.map((q) => (
              <span key={q} className="wb-pill">
                {q}
              </span>
            ))}
          </div>
        </div>
      </div>

      {/* 49 个官方 CommandGroups */}
      <div className="wb-section" style={{ marginTop: 14 }}>
        <div className="wb-section-title">
          <span>命令组注册表（全部 {COMMAND_GROUP_NAMES.length} 个官方 CommandGroups）</span>
          <div style={{ display: 'flex', gap: 6 }}>
            <button
              type="button"
              className="wb-btn"
              onClick={() => commandRegistry.invoke('coreHapticsCommandGroup', 'vibrate', 30)}
            >
              测试震动命令
            </button>
            <button
              type="button"
              className="wb-btn"
              onClick={() =>
                commandRegistry.invoke('coreScreenReaderCommandGroup', 'read', 'Ore UI 已就绪', true)
              }
            >
              测试朗读命令
            </button>
            <button
              type="button"
              className="wb-btn"
              onClick={() => commandRegistry.invoke('soundCommandGroup', 'play', 'random.click', 1, 1)}
            >
              测试音效命令
            </button>
          </div>
        </div>

        <div style={{ display: 'flex', flexWrap: 'wrap', gap: 4, maxHeight: 110, overflowY: 'auto', marginBottom: 10 }}>
          {COMMAND_GROUP_NAMES.map((g) => (
            <span key={g} className="wb-pill">
              {g}
            </span>
          ))}
        </div>

        <div className="wb-code-box" style={{ maxHeight: 110 }}>
          {cmdLog.length === 0
            ? '暂无命令调用记录，可点击上方按钮触发测试。'
            : cmdLog
                .map(
                  (c) =>
                    `#${c.seq} ${c.group}.${c.name}(${c.args.map((a) => JSON.stringify(a)).join(', ')}) [id=${c.id}]`,
                )
                .join('\n')}
        </div>
      </div>
    </div>
  );
}

/* ==================== 检视器统一外框 ==================== */

export function InspectorView(): React.ReactElement {
  const [activeTab, setActiveTab] = useState<InspectorTabId>('semantic');

  return (
    <div className="wb-inspector">
      <div className="wb-inspector-tabs">
        {(
          [
            ['semantic', '语义令牌 (11套)'],
            ['themes', '主题与九宫格 (57作用域 / 4编辑器)'],
            ['fonts', '字体 (22套) 与 § 格式化 (28色)'],
            ['animations', '动画与渐变 (13种)'],
            ['assets', '资源协议 (9种)'],
            ['runtime', '运行时 (Facet / Query / 49命令组 / 焦点 / 8音效)'],
          ] as const
        ).map(([id, label]) => (
          <button
            key={id}
            type="button"
            className={`wb-tab ${activeTab === id ? 'active' : ''}`}
            onClick={() => setActiveTab(id)}
          >
            {label}
          </button>
        ))}
      </div>

      <div className="wb-inspector-body">
        {activeTab === 'semantic' && <SemanticTokensTab />}
        {activeTab === 'themes' && <ThemesAndNineSliceTab />}
        {activeTab === 'fonts' && <FontsAndLocaleTab />}
        {activeTab === 'animations' && <AnimationsAndGradientsTab />}
        {activeTab === 'assets' && <AssetsProtocolsTab />}
        {activeTab === 'runtime' && <RuntimeSubsystemsTab />}
      </div>
    </div>
  );
}
