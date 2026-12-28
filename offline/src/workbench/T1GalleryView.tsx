import React, { Component, useCallback, useEffect, useMemo, useState } from 'react';
import { useAnimation } from '../core/animations';
import { useDisplay } from '../core/display';
import { InputMethod, useInput } from '../core/input';
import { useLocale } from '../core/locale';
import { useSound } from '../core/sound';
import {
  BUILTIN_SEMANTIC_COLLECTION_IDS,
  EDITOR_BUILTIN_THEME_IDS,
  EDITOR_THEME_PALETTES,
  GAMEPLAY_THEME_SCOPES,
  GameplayScopeWrapper,
  useOreTheme,
  type GameplayThemeScopeClass,
} from '../core/theme';
import {
  EDITOR_GALLERY_ITEMS,
  type T1GallerySpec as EditorSpec,
} from '../components/editor';
import {
  GAMEPLAY_DDUI_GALLERY_ITEMS,
  type T1GallerySpec as GameplayDduiSpec,
} from '../components/gameplay_ddui';
import {
  MENUS_CONTAINERS_GALLERY_ITEMS,
  type T1GallerySpec as MenusContainersSpec,
} from '../components/menus_containers';
import {
  MENUS_CORE_GALLERY_ITEMS,
  type T1GallerySpec as MenusCoreSpec,
} from '../components/menus_core';
import {
  SOLID_GALLERY_ITEMS,
  SolidThemeScope,
  type SolidPanelColorMode,
  type T1GallerySpec as SolidSpec,
} from '../components/solid';

export type UnifiedLayer =
  | 'menus'
  | 'gameplay_react'
  | 'ddui'
  | 'gameplay_solid'
  | 'editor';

type LayerFilter = 'all' | UnifiedLayer;
type NormalizedInputMode = 'mouse' | 'keyboard' | 'touch' | 'gamepad';

interface UnifiedRenderContext {
  readonly variant: string;
  readonly state: string;
  readonly inputMode: NormalizedInputMode;
  readonly themeScope: string;
  readonly narrow: boolean;
  readonly pocketTouch: boolean;
}

interface UnifiedT1Item {
  readonly id: string;
  readonly name: string;
  readonly layer: UnifiedLayer;
  readonly sourceBatch: 'menus_core' | 'menus_containers' | 'gameplay_ddui' | 'solid' | 'editor';
  readonly category: string;
  readonly description: string;
  readonly pcVsMobileNotes: string;
  readonly variants: readonly string[];
  readonly states: readonly string[];
  readonly render: (ctx: UnifiedRenderContext) => React.ReactNode;
}

const LAYER_LABELS_ZH: Record<LayerFilter, string> = {
  all: '全部层级',
  menus: '菜单 Menus',
  gameplay_react: '局内 React',
  ddui: '数据驱动 DDUI',
  gameplay_solid: '局内容器 SolidJS',
  editor: '编辑器 Editor',
};

const CATEGORY_LABELS_ZH: Record<string, string> = {
  primitive: '基础原语',
  typography: '排版与文字',
  layout: '布局与安全区',
  media: '图标与媒体',
  action: '按钮与操作',
  input: '文本与滑块输入',
  selection: '开关与选择器',
  navigation: '导航与标签页',
  container: '容器、列表与滚动条',
  feedback: '反馈、加载与徽章',
  overlay: '浮层、抽屉与弹窗',
  panel: '面板框架',
  slot: '物品槽与容器',
  tooltip: '提示框与收纳袋',
  form: '表单控件',
  screen: '局内专用部件',
  ddui: 'DDUI 节点',
  control: '控件',
  chrome: '工作区边框',
  data: '数据与图表',
};

function translateCategory(cat: string): string {
  const key = cat.toLowerCase();
  return CATEGORY_LABELS_ZH[key] ? `${CATEGORY_LABELS_ZH[key]} (${cat})` : cat;
}

function inputMethodToMode(method: InputMethod): NormalizedInputMode {
  switch (method) {
    case InputMethod.Touch:
      return 'touch';
    case InputMethod.Gamepad:
    case InputMethod.GamepadAndMouse:
      return 'gamepad';
    case InputMethod.Keyboard:
      return 'keyboard';
    case InputMethod.Mouse:
    default:
      return 'mouse';
  }
}

function modeToInputMethod(mode: NormalizedInputMode): InputMethod {
  switch (mode) {
    case 'touch':
      return InputMethod.Touch;
    case 'gamepad':
      return InputMethod.Gamepad;
    case 'keyboard':
      return InputMethod.Keyboard;
    case 'mouse':
    default:
      return InputMethod.Mouse;
  }
}

function buildUnifiedCatalog(): readonly UnifiedT1Item[] {
  const out: UnifiedT1Item[] = [];

  for (const item of MENUS_CORE_GALLERY_ITEMS as readonly MenusCoreSpec[]) {
    out.push({
      id: item.id,
      name: item.name,
      layer: 'menus',
      sourceBatch: 'menus_core',
      category: item.category,
      description: '',
      pcVsMobileNotes: item.pcVsMobileNotes ?? '',
      variants: item.variants && item.variants.length > 0 ? item.variants : ['default'],
      states: item.states && item.states.length > 0 ? item.states : ['default'],
      render: (ctx) =>
        item.render({
          variant: ctx.variant,
          state: ctx.state,
          inputMode: ctx.inputMode,
          themeScope: ctx.themeScope,
          narrow: ctx.narrow,
        }),
    });
  }

  for (const item of MENUS_CONTAINERS_GALLERY_ITEMS as readonly MenusContainersSpec[]) {
    out.push({
      id: item.id,
      name: item.name,
      layer: 'menus',
      sourceBatch: 'menus_containers',
      category: item.category,
      description: '',
      pcVsMobileNotes: item.pcVsMobileNotes ?? '',
      variants: item.variants && item.variants.length > 0 ? item.variants : ['default'],
      states: item.states && item.states.length > 0 ? item.states : ['default'],
      render: (ctx) =>
        item.render({
          variant: ctx.variant,
          state: ctx.state,
          inputMode: ctx.inputMode,
          themeScope: ctx.themeScope,
          narrow: ctx.narrow,
        }),
    });
  }

  for (const item of GAMEPLAY_DDUI_GALLERY_ITEMS as readonly GameplayDduiSpec[]) {
    out.push({
      id: item.id,
      name: item.name,
      layer: item.layer === 'ddui' ? 'ddui' : 'gameplay_react',
      sourceBatch: 'gameplay_ddui',
      category: item.category,
      description: item.description ?? '',
      pcVsMobileNotes: '',
      variants: item.variants && item.variants.length > 0 ? item.variants : ['default'],
      states: item.states && item.states.length > 0 ? item.states : ['default'],
      render: (ctx) => (
        <GameplayScopeWrapper
          scope={(ctx.themeScope || 'chest') as GameplayThemeScopeClass}
          className={ctx.pocketTouch ? 'pocket largerTouchAreas' : undefined}
        >
          {item.render()}
        </GameplayScopeWrapper>
      ),
    });
  }

  for (const item of SOLID_GALLERY_ITEMS as readonly SolidSpec[]) {
    out.push({
      id: item.id,
      name: item.name,
      layer: 'gameplay_solid',
      sourceBatch: 'solid',
      category: item.category,
      description: item.description ?? '',
      pcVsMobileNotes: '',
      variants: item.variants && item.variants.length > 0 ? item.variants : ['default'],
      states: item.states && item.states.length > 0 ? item.states : ['default'],
      render: (ctx) => {
        const solidMode = (
          ctx.themeScope === 'gameplay' ? '' : ctx.themeScope
        ) as SolidPanelColorMode;
        return (
          <SolidThemeScope
            colorMode={solidMode}
            pocket={ctx.pocketTouch}
            largerTouchAreas={ctx.pocketTouch}
          >
            {item.render()}
          </SolidThemeScope>
        );
      },
    });
  }

  for (const item of EDITOR_GALLERY_ITEMS as readonly EditorSpec[]) {
    out.push({
      id: item.id,
      name: item.name,
      layer: 'editor',
      sourceBatch: 'editor',
      category: item.category,
      description: item.description ?? '',
      pcVsMobileNotes: '',
      variants: item.variants && item.variants.length > 0 ? item.variants : ['default'],
      states: item.states && item.states.length > 0 ? item.states : ['default'],
      render: (ctx) =>
        item.render({
          themeScope: ctx.themeScope || 'dark',
          state: ctx.state,
          variant: ctx.variant,
        }),
    });
  }

  return out;
}

const ALL_T1_ITEMS: readonly UnifiedT1Item[] = buildUnifiedCatalog();

/* ==================== Error Boundary for Safe Per-Item Rendering ==================== */

interface BoundaryProps {
  readonly resetKey: string;
  readonly children: React.ReactNode;
}

interface BoundaryState {
  readonly error: Error | null;
}

class T1ItemErrorBoundary extends Component<BoundaryProps, BoundaryState> {
  state: BoundaryState = { error: null };

  static getDerivedStateFromError(error: Error): BoundaryState {
    return { error };
  }

  componentDidUpdate(prevProps: BoundaryProps): void {
    if (prevProps.resetKey !== this.props.resetKey && this.state.error !== null) {
      this.setState({ error: null });
    }
  }

  render(): React.ReactNode {
    if (this.state.error) {
      return (
        <div
          data-t1-error-boundary="true"
          style={{
            padding: 16,
            background: '#3d1515',
            border: '2px solid #dd4a4a',
            color: '#ffd5d5',
            fontFamily: 'monospace',
            fontSize: 12,
          }}
        >
          <strong>组件渲染异常：</strong> {this.state.error.message}
        </div>
      );
    }
    return this.props.children;
  }
}

/* ==================== Oracle Route Mapping for Side-by-Side Comparison ==================== */

function getRecommendedOracleUrl(item: UnifiedT1Item): { entry: string; route: string; label: string } {
  if (item.layer === 'editor') {
    return { entry: 'editor-project.html', route: '/editor', label: '编辑器工作区原版参考' };
  }
  if (item.layer === 'gameplay_solid') {
    if (item.id.includes('loom')) {
      return { entry: 'gameplay-solid.html', route: '/gameplay/block-actors/loom', label: '织布机原版参考' };
    }
    if (item.id.includes('anvil')) {
      return { entry: 'gameplay-solid.html', route: '/gameplay/block-actors/anvil', label: '铁砧原版参考' };
    }
    if (item.id.includes('recipe') || item.id.includes('inventory') || item.id.includes('paperdoll')) {
      return { entry: 'gameplay-solid.html', route: '/gameplay/inventory', label: '背包与配方书原版参考' };
    }
    return { entry: 'gameplay-solid.html', route: '/gameplay/block-actors/chest', label: '箱子容器原版参考' };
  }
  if (item.layer === 'ddui') {
    return {
      entry: 'gameplay.html',
      route: '/gameplay/data-driven?screenId=minecraft:custom_form',
      label: 'DDUI 表单原版参考',
    };
  }
  if (item.layer === 'gameplay_react') {
    if (item.id.includes('death')) {
      return { entry: 'gameplay.html', route: '/gameplay/death', label: '死亡界面原版参考' };
    }
    if (item.id.includes('bedtime')) {
      return { entry: 'gameplay.html', route: '/gameplay/bedtime', label: '睡眠界面原版参考' };
    }
    if (item.id.includes('trade')) {
      return { entry: 'gameplay.html', route: '/gameplay/trade', label: '村民交易原版参考' };
    }
    return { entry: 'gameplay-solid.html', route: '/gameplay/block-actors/furnace', label: '熔炉容器原版参考' };
  }
  // Menus
  if (item.id.includes('tab') || item.id.includes('world') || item.id.includes('card')) {
    return { entry: 'index.html', route: '/play/all', label: '游玩世界页原版参考' };
  }
  if (item.id.includes('switch') || item.id.includes('slider') || item.id.includes('side_menu') || item.id.includes('scrollbar')) {
    return { entry: 'index.html', route: '/oreui-settings/accessibility', label: '设置页原版参考' };
  }
  return { entry: 'index.html', route: '/edit-world/world-1/general', label: '编辑世界页原版参考' };
}

/* ==================== Window Global Audit Hooks ==================== */

declare global {
  interface Window {
    __ORE_T1_REGISTRY__?: {
      readonly ids: readonly string[];
      readonly layerCounts: Record<string, number>;
    };
    __ORE_T1_SELECT__?: (
      id: string,
      opts?: {
        readonly variant?: string;
        readonly state?: string;
        readonly inputMode?: NormalizedInputMode;
        readonly narrow?: boolean;
        readonly themeScope?: string;
      },
    ) => boolean;
  }
}

/* ==================== Main Chinese T1 Gallery Component ==================== */

export function T1GalleryView(): React.ReactElement {
  const { guiScale } = useDisplay();
  const { locale } = useLocale();
  const { screenAnimationEnabled } = useAnimation();
  const { synthEnabled } = useSound();
  const { inputMethod, setInputMethod } = useInput();
  const {
    activeCollectionId,
    setActiveCollectionId,
    gameplayScope,
    setGameplayScope,
    editorThemeId,
    setEditorThemeId,
  } = useOreTheme();

  const [layerFilter, setLayerFilter] = useState<LayerFilter>('all');
  const [categoryFilter, setCategoryFilter] = useState<string>('all');
  const [search, setSearch] = useState<string>('');
  const [selectedId, setSelectedId] = useState<string>(ALL_T1_ITEMS[0]?.id ?? '');
  const [selectedVariant, setSelectedVariant] = useState<string>('default');
  const [selectedState, setSelectedState] = useState<string>('default');
  const [narrowMode, setNarrowMode] = useState<boolean>(false);
  const [pocketTouch, setPocketTouch] = useState<boolean>(false);
  const [showOracleSplit, setShowOracleSplit] = useState<boolean>(false);

  const layerCounts = useMemo(() => {
    const counts: Record<LayerFilter, number> = {
      all: ALL_T1_ITEMS.length,
      menus: 0,
      gameplay_react: 0,
      ddui: 0,
      gameplay_solid: 0,
      editor: 0,
    };
    for (const item of ALL_T1_ITEMS) {
      counts[item.layer] += 1;
    }
    return counts;
  }, []);

  const availableCategories = useMemo(() => {
    const set = new Set<string>();
    for (const item of ALL_T1_ITEMS) {
      if (layerFilter === 'all' || item.layer === layerFilter) {
        set.add(item.category);
      }
    }
    return Array.from(set).sort();
  }, [layerFilter]);

  const filteredItems = useMemo(() => {
    const q = search.trim().toLowerCase();
    return ALL_T1_ITEMS.filter((item) => {
      if (layerFilter !== 'all' && item.layer !== layerFilter) return false;
      if (categoryFilter !== 'all' && item.category !== categoryFilter) return false;
      if (!q) return true;
      return (
        item.id.toLowerCase().includes(q) ||
        item.name.toLowerCase().includes(q) ||
        item.category.toLowerCase().includes(q) ||
        item.description.toLowerCase().includes(q) ||
        item.pcVsMobileNotes.toLowerCase().includes(q)
      );
    });
  }, [layerFilter, categoryFilter, search]);

  const selectedItem = useMemo(() => {
    return (
      ALL_T1_ITEMS.find((i) => i.id === selectedId) ??
      filteredItems[0] ??
      ALL_T1_ITEMS[0]
    );
  }, [selectedId, filteredItems]);

  const handleSelectItem = useCallback((item: UnifiedT1Item) => {
    setSelectedId(item.id);
    setSelectedVariant(item.variants[0] ?? 'default');
    setSelectedState(item.states[0] ?? 'default');
  }, []);

  const currentFilteredIndex = useMemo(
    () => (selectedItem ? filteredItems.findIndex((i) => i.id === selectedItem.id) : -1),
    [filteredItems, selectedItem],
  );

  const stepItem = useCallback(
    (delta: -1 | 1) => {
      if (filteredItems.length === 0) return;
      const base = currentFilteredIndex >= 0 ? currentFilteredIndex : 0;
      const nextIdx = (base + delta + filteredItems.length) % filteredItems.length;
      const next = filteredItems[nextIdx];
      if (next) {
        handleSelectItem(next);
        window.requestAnimationFrame(() => {
          document
            .querySelector(`[data-t1-item-id="${CSS.escape(next.id)}"]`)
            ?.scrollIntoView({ block: 'nearest' });
        });
      }
    },
    [filteredItems, currentFilteredIndex, handleSelectItem],
  );

  useEffect(() => {
    const onKey = (e: KeyboardEvent): void => {
      if (!e.altKey) return;
      if (e.key === 'ArrowLeft') {
        e.preventDefault();
        stepItem(-1);
      } else if (e.key === 'ArrowRight') {
        e.preventDefault();
        stepItem(1);
      }
    };
    window.addEventListener('keydown', onKey);
    return () => window.removeEventListener('keydown', onKey);
  }, [stepItem]);

  // Expose deterministic inspection hooks for automated Playwright 272/272 verification
  useEffect(() => {
    window.__ORE_T1_REGISTRY__ = {
      ids: ALL_T1_ITEMS.map((i) => i.id),
      layerCounts,
    };
    window.__ORE_T1_SELECT__ = (id, opts) => {
      const target = ALL_T1_ITEMS.find((i) => i.id === id);
      if (!target) return false;
      setLayerFilter('all');
      setCategoryFilter('all');
      setSearch('');
      setSelectedId(target.id);
      setSelectedVariant(opts?.variant ?? target.variants[0] ?? 'default');
      setSelectedState(opts?.state ?? target.states[0] ?? 'default');
      if (typeof opts?.narrow === 'boolean') {
        setNarrowMode(opts.narrow);
        setPocketTouch(opts.narrow);
      }
      if (opts?.inputMode) {
        setInputMethod(modeToInputMethod(opts.inputMode));
        if (opts.inputMode === 'touch') setPocketTouch(true);
      }
      if (opts?.themeScope) {
        if (target.layer === 'menus') {
          setActiveCollectionId(opts.themeScope);
        } else if (target.layer === 'editor') {
          if ((EDITOR_BUILTIN_THEME_IDS as readonly string[]).includes(opts.themeScope)) {
            setEditorThemeId(opts.themeScope as (typeof EDITOR_BUILTIN_THEME_IDS)[number]);
          }
        } else {
          setGameplayScope(opts.themeScope as GameplayThemeScopeClass);
        }
      }
      return true;
    };
    return () => {
      delete window.__ORE_T1_REGISTRY__;
      delete window.__ORE_T1_SELECT__;
    };
  }, [layerCounts, setInputMethod, setActiveCollectionId, setEditorThemeId, setGameplayScope]);

  const normalizedInputMode = inputMethodToMode(inputMethod);

  const activeThemeScope = useMemo(() => {
    if (!selectedItem) return 'vanilla';
    if (selectedItem.layer === 'menus') return activeCollectionId;
    if (selectedItem.layer === 'editor') return editorThemeId;
    return gameplayScope;
  }, [selectedItem, activeCollectionId, editorThemeId, gameplayScope]);

  const renderContext: UnifiedRenderContext = useMemo(
    () => ({
      variant: selectedVariant,
      state: selectedState,
      inputMode: normalizedInputMode,
      themeScope: activeThemeScope,
      narrow: narrowMode,
      pocketTouch: pocketTouch || normalizedInputMode === 'touch',
    }),
    [selectedVariant, selectedState, normalizedInputMode, activeThemeScope, narrowMode, pocketTouch],
  );

  const oracleRef = selectedItem ? getRecommendedOracleUrl(selectedItem) : null;

  return (
    <div className="wb-t1-layout">
      {/* 顶部层级统计与过滤栏 */}
      <div className="wb-t1-topbar">
        <div className="wb-t1-layers" role="tablist" aria-label="T1 组件所属层级">
          {(['all', 'menus', 'gameplay_react', 'ddui', 'gameplay_solid', 'editor'] as const).map(
            (lk) => (
              <button
                key={lk}
                type="button"
                role="tab"
                data-t1-layer={lk}
                aria-selected={layerFilter === lk}
                className={`wb-t1-layer-btn ${layerFilter === lk ? 'active' : ''}`}
                onClick={() => {
                  setLayerFilter(lk);
                  setCategoryFilter('all');
                }}
              >
                <span>{LAYER_LABELS_ZH[lk]}</span>
                <span className="wb-pill">{layerCounts[lk]}</span>
              </button>
            ),
          )}
        </div>

        <div className="wb-t1-search-row">
          <input
            type="text"
            className="wb-input"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            placeholder="搜索全部 272 项组件名称、ID、分类或 PC/移动端特性…"
            style={{ width: 320 }}
          />
          <select
            className="wb-select"
            value={categoryFilter}
            onChange={(e) => setCategoryFilter(e.target.value)}
            aria-label="按分类筛选"
          >
            <option value="all">全部分类 ({filteredItems.length})</option>
            {availableCategories.map((cat) => (
              <option key={cat} value={cat}>
                {translateCategory(cat)}
              </option>
            ))}
          </select>
          <span className="wb-pill">
            匹配 {filteredItems.length} / {ALL_T1_ITEMS.length} 项
          </span>
        </div>
      </div>

      {/* 主体：左侧 272 项清单 + 右侧实时交互舞台 */}
      <div className="wb-t1-body">
        <aside className="wb-t1-sidebar" aria-label="T1 基础组件目录">
          {filteredItems.length === 0 ? (
            <div style={{ padding: 14 }} className="wb-muted">
              没有找到匹配的 T1 组件，请清空搜索关键词。
            </div>
          ) : (
            filteredItems.map((item) => {
              const isSelected = selectedItem?.id === item.id;
              return (
                <button
                  key={item.id}
                  type="button"
                  data-t1-item-id={item.id}
                  className={`wb-t1-list-item ${isSelected ? 'active' : ''}`}
                  onClick={() => handleSelectItem(item)}
                >
                  <div className="wb-t1-list-title">
                    <span>{item.name}</span>
                    <span className="wb-pill">{LAYER_LABELS_ZH[item.layer]}</span>
                  </div>
                  <div className="wb-t1-list-sub">
                    <span className="wb-mono">{item.id}</span>
                    {item.pcVsMobileNotes && (
                      <span className="wb-t1-mobile-badge" title={item.pcVsMobileNotes}>
                        PC/移动差异
                      </span>
                    )}
                  </div>
                </button>
              );
            })
          )}
        </aside>

        <section className="wb-t1-detail">
          {selectedItem && (
            <>
              {/* 组件元数据与状态控制条 */}
              <div className="wb-t1-controls">
                <div className="wb-t1-head">
                  <div>
                    <h2 style={{ margin: 0, fontSize: 16, color: '#ffffff' }}>
                      {selectedItem.name}{' '}
                      <span className="wb-mono" style={{ fontSize: 12, color: '#a0e081' }}>
                        ({selectedItem.id})
                      </span>
                    </h2>
                    <div className="wb-muted" style={{ marginTop: 2 }}>
                      层级：{LAYER_LABELS_ZH[selectedItem.layer]} · 分类：
                      {translateCategory(selectedItem.category)}
                      {selectedItem.description ? ` · ${selectedItem.description}` : ''}
                    </div>
                  </div>
                  <div style={{ display: 'flex', gap: 6, flexWrap: 'wrap', alignItems: 'center' }}>
                    <div className="wb-pager" aria-label="T1 组件上下项切换">
                      <button
                        type="button"
                        className="wb-btn wb-pager-btn"
                        onClick={() => stepItem(-1)}
                        disabled={filteredItems.length === 0}
                        title="上一个组件 (Alt+←)"
                      >
                        &lt;
                      </button>
                      <span className="wb-pill wb-pager-count">
                        {filteredItems.length > 0
                          ? `${currentFilteredIndex >= 0 ? currentFilteredIndex + 1 : 1} / ${filteredItems.length}`
                          : '0 / 0'}
                      </span>
                      <button
                        type="button"
                        className="wb-btn wb-pager-btn"
                        onClick={() => stepItem(1)}
                        disabled={filteredItems.length === 0}
                        title="下一个组件 (Alt+→)"
                      >
                        &gt;
                      </button>
                    </div>
                    <button
                      type="button"
                      className={`wb-btn ${narrowMode ? 'active' : ''}`}
                      onClick={() => setNarrowMode((v) => !v)}
                      title="模拟手机窄屏（420px），验证 SideMenu 折叠抽屉、Toggles 折叠下拉等响应行为"
                    >
                      {narrowMode ? '窄屏/手机宽度：开 (420px)' : '窄屏/手机宽度：关'}
                    </button>
                    <button
                      type="button"
                      className={`wb-btn ${pocketTouch ? 'active' : ''}`}
                      onClick={() => setPocketTouch((v) => !v)}
                      title="切换 .pocket / .largerTouchAreas 触控放大样式"
                    >
                      {pocketTouch ? '触控热区 (.pocket)：开' : '触控热区 (.pocket)：关'}
                    </button>
                    <button
                      type="button"
                      className={`wb-btn ${showOracleSplit ? 'primary' : ''}`}
                      onClick={() => setShowOracleSplit((v) => !v)}
                    >
                      {showOracleSplit ? '关闭原版对照分屏' : '开启原版参考分屏'}
                    </button>
                  </div>
                </div>

                {/* 变体、状态与主题作用域切换 */}
                <div className="wb-t1-prop-rows">
                  {selectedItem.variants.length > 0 && (
                    <div className="wb-t1-prop-group">
                      <span className="wb-control-label">变体 (Variant)：</span>
                      {selectedItem.variants.map((v) => (
                        <button
                          key={v}
                          type="button"
                          className={`wb-preset-chip ${selectedVariant === v ? 'active' : ''}`}
                          onClick={() => setSelectedVariant(v)}
                        >
                          {v}
                        </button>
                      ))}
                    </div>
                  )}

                  {selectedItem.states.length > 0 && (
                    <div className="wb-t1-prop-group">
                      <span className="wb-control-label">交互状态 (State)：</span>
                      {selectedItem.states.map((st) => (
                        <button
                          key={st}
                          type="button"
                          className={`wb-preset-chip ${selectedState === st ? 'active' : ''}`}
                          onClick={() => setSelectedState(st)}
                        >
                          {st}
                        </button>
                      ))}
                    </div>
                  )}

                  <div className="wb-t1-prop-group">
                    <span className="wb-control-label">主题作用域：</span>
                    {selectedItem.layer === 'menus' && (
                      <select
                        className="wb-select"
                        value={activeCollectionId}
                        onChange={(e) => setActiveCollectionId(e.target.value)}
                      >
                        {BUILTIN_SEMANTIC_COLLECTION_IDS.map((cid) => (
                          <option key={cid} value={cid}>
                            语义集合：{cid}
                          </option>
                        ))}
                      </select>
                    )}
                    {(selectedItem.layer === 'gameplay_react' ||
                      selectedItem.layer === 'ddui' ||
                      selectedItem.layer === 'gameplay_solid') && (
                      <select
                        className="wb-select"
                        value={gameplayScope}
                        onChange={(e) => setGameplayScope(e.target.value as GameplayThemeScopeClass)}
                      >
                        {GAMEPLAY_THEME_SCOPES.map((sc) => (
                          <option key={sc.className} value={sc.className}>
                            .{sc.className} ({sc.tokenCount} 令牌)
                          </option>
                        ))}
                      </select>
                    )}
                    {selectedItem.layer === 'editor' && (
                      <select
                        className="wb-select"
                        value={editorThemeId}
                        onChange={(e) =>
                          setEditorThemeId(
                            e.target.value as (typeof EDITOR_BUILTIN_THEME_IDS)[number],
                          )
                        }
                      >
                        {EDITOR_BUILTIN_THEME_IDS.map((tid) => (
                          <option key={tid} value={tid}>
                            编辑器主题：{EDITOR_THEME_PALETTES[tid].label} ({tid})
                          </option>
                        ))}
                      </select>
                    )}
                  </div>
                </div>

                {selectedItem.pcVsMobileNotes && (
                  <div className="wb-t1-mobile-note">
                    <strong>PC / 移动端差异说明：</strong>
                    {selectedItem.pcVsMobileNotes}
                  </div>
                )}
              </div>

              {/* 渲染舞台（支持与官方原版 Harness 左右分屏对比） */}
              <div className={`wb-t1-stage-split ${showOracleSplit ? 'split' : ''}`}>
                <div className="wb-t1-stage-pane">
                  <div className="wb-t1-pane-caption">
                    <span>独立离线框架实时渲染（`{selectedItem.sourceBatch}`）</span>
                    <span className="wb-muted">
                      输入模式：{normalizedInputMode} · 宽度：{narrowMode ? '420px (窄屏)' : '自适应'}
                    </span>
                  </div>
                  <div className="wb-t1-stage-canvas">
                    <div
                      data-t1-stage="true"
                      className={`ore-ui-root ${renderContext.pocketTouch ? 'pocket largerTouchAreas' : ''}`}
                      style={{
                        width: narrowMode ? 420 : '100%',
                        maxWidth: '100%',
                        minHeight: 160,
                        position: 'relative',
                        padding: 16,
                        background: '#242425',
                        border: '2px solid #48494a',
                      }}
                    >
                      <T1ItemErrorBoundary
                        resetKey={`${selectedItem.id}:${selectedVariant}:${selectedState}:${normalizedInputMode}:${activeThemeScope}:${narrowMode}:${pocketTouch}`}
                      >
                        {selectedItem.render(renderContext)}
                      </T1ItemErrorBoundary>
                    </div>
                  </div>
                </div>

                {showOracleSplit && oracleRef && (
                  <div className="wb-t1-stage-pane">
                    <div className="wb-t1-pane-caption">
                      <span>官方原版渲染参考 — {oracleRef.label}</span>
                      <span className="wb-mono wb-muted">
                        {oracleRef.entry} → {oracleRef.route}
                      </span>
                    </div>
                    <iframe
                      title={oracleRef.label}
                      src={`/harness/${oracleRef.entry}?route=${encodeURIComponent(oracleRef.route)}&locale=${encodeURIComponent(locale)}&guiScale=${guiScale}&inputMethod=${inputMethod}&animations=${screenAnimationEnabled ? 1 : 0}&sound=${synthEnabled ? 1 : 0}`}
                      style={{
                        width: '100%',
                        flex: 1,
                        border: 0,
                        background: '#141516',
                        minHeight: 420,
                      }}
                    />
                  </div>
                )}
              </div>
            </>
          )}
        </section>
      </div>
    </div>
  );
}
