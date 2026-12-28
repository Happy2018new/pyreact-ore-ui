import React, { Component, useCallback, useEffect, useMemo, useState } from 'react';
import { useAnimation } from '../core/animations';
import { useDisplay } from '../core/display';
import { InputMethod, useInput } from '../core/input';
import { useLocale } from '../core/locale';
import { useSound } from '../core/sound';
import { EDITOR_TEMPLATES } from '../templates/editor';
import { GAMEPLAY_TEMPLATES } from '../templates/gameplay';
import { MENUS_CORE_FLOW_TEMPLATES } from '../templates/menus_core_flow';
import { MENUS_REALMS_TEMPLATES } from '../templates/menus_realms';
import { MENUS_SOCIAL_MARKET_TEMPLATES } from '../templates/menus_social_market';
import { MENUS_SYSTEM_TEMPLATES } from '../templates/menus_system';
import type {
  T2ImplementationStatus,
  T2MockPreset,
  T2TemplateRenderContext,
  T2TemplateSpec,
} from '../templates/types';

type NormalizedInputMode = 'mouse' | 'keyboard' | 'touch' | 'gamepad';
type StageViewportMode = 'fit' | '1280x720' | '960x540' | '420x740';

const ALL_T2_TEMPLATES: readonly T2TemplateSpec[] = [
  ...MENUS_CORE_FLOW_TEMPLATES,
  ...MENUS_SYSTEM_TEMPLATES,
  ...MENUS_REALMS_TEMPLATES,
  ...MENUS_SOCIAL_MARKET_TEMPLATES,
  ...GAMEPLAY_TEMPLATES,
  ...EDITOR_TEMPLATES,
];

const MODULE_GROUP_LABELS_ZH: Record<string, string> = {
  all: '全部模块',
  main_menu: '主菜单',
  play: '游玩与服务器',
  create_world: '创建世界',
  edit_world: '编辑世界',
  settings: '设置',
  storage: '存储管理',
  realms: 'Realms 领域',
  friends_and_party: '好友与队伍',
  profile_and_achievements: '档案与成就',
  screenshots: '截图库',
  marketplace: '市场与礼包',
  inbox_and_announcements: '收件箱与公告',
  sign_in_and_account: '登录与账号',
  pre_start: '启动前引导',
  new_player_path: '新手路径',
  disconnected_and_errors: '断线与报错',
  chat: '聊天选项',
  misc_and_overlays: '全局浮层与杂项',
  editor_menu: '编辑器启动菜单',
  gameplay_block_actors: '局内方块实体容器',
  gameplay_inventory: '玩家背包',
  gameplay_screens: '局内交互界面',
  gameplay_ddui: '数据驱动 DDUI',
  editor_workspace: '编辑器工作区',
  editor_panels_and_modals: '编辑器面板与弹窗',
};

const STATUS_LABELS_ZH: Record<T2ImplementationStatus | 'all', string> = {
  all: '全部状态',
  implemented: '已实装',
  variant_of_route: '路由变体',
  redirect: '重定向',
  alias: '别名',
  stub: '上游空桩',
};

const PRESET_LABELS_ZH: Record<T2MockPreset, string> = {
  default: '默认数据',
  populated: '满载数据',
  empty: '空列表态',
  error: '异常/警告态',
  narrow: '窄屏紧凑态',
};

function groupLabel(group: string): string {
  return MODULE_GROUP_LABELS_ZH[group] ?? group;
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

/* ==================== Error Boundary ==================== */

interface BoundaryProps {
  readonly resetKey: string;
  readonly children: React.ReactNode;
}

interface BoundaryState {
  readonly error: Error | null;
}

class T2TemplateErrorBoundary extends Component<BoundaryProps, BoundaryState> {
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
          data-t2-error-boundary="true"
          style={{
            padding: 16,
            background: '#3d1515',
            border: '2px solid #dd4a4a',
            color: '#ffd5d5',
            fontFamily: 'monospace',
            fontSize: 12,
          }}
        >
          <strong>模板渲染异常：</strong> {this.state.error.message}
        </div>
      );
    }
    return this.props.children;
  }
}

/* ==================== Window Audit Hooks ==================== */

declare global {
  interface Window {
    __ORE_T2_REGISTRY__?: {
      readonly ids: readonly string[];
      readonly groupCounts: Record<string, number>;
      readonly entryCounts: Record<string, number>;
    };
    __ORE_T2_SELECT__?: (
      id: string,
      opts?: {
        readonly activeTab?: string;
        readonly variant?: string;
        readonly mockPreset?: T2MockPreset;
        readonly inputMode?: NormalizedInputMode;
        readonly narrow?: boolean;
        readonly viewport?: StageViewportMode;
      },
    ) => boolean;
  }
}

/* ==================== Main Chinese T2 Templates Gallery ==================== */

export interface T2TemplatesViewProps {
  readonly selectedRoute?: string;
  readonly selectedEntry?: string;
}

export function T2TemplatesView({
  selectedRoute,
  selectedEntry,
}: T2TemplatesViewProps): React.ReactElement {
  const { guiScale } = useDisplay();
  const { locale } = useLocale();
  const { screenAnimationEnabled } = useAnimation();
  const { synthEnabled } = useSound();
  const { inputMethod, setInputMethod } = useInput();

  const [groupFilter, setGroupFilter] = useState<string>('all');
  const [statusFilter, setStatusFilter] = useState<T2ImplementationStatus | 'all'>('all');
  const [search, setSearch] = useState<string>('');
  const [selectedId, setSelectedId] = useState<string>(() => {
    const playItem = ALL_T2_TEMPLATES.find((t) => t.id === 'play');
    return playItem?.id ?? ALL_T2_TEMPLATES[0]?.id ?? '';
  });
  const [activeTab, setActiveTab] = useState<string | undefined>(undefined);
  const [variant, setVariant] = useState<string | undefined>(undefined);
  const [mockPreset, setMockPreset] = useState<T2MockPreset>('default');
  const [stageViewport, setStageViewport] = useState<StageViewportMode>('fit');
  const [pocketTouch, setPocketTouch] = useState<boolean>(false);
  const [showOracleSplit, setShowOracleSplit] = useState<boolean>(false);
  const [lastNavMessage, setLastNavMessage] = useState<string>('');
  const [navHistory, setNavHistory] = useState<readonly string[]>([]);

  // Sync if user picks a route from the top global bar and it matches a T2 template.
  // Always prioritize exact (entryHtml + route) match and active non-stub implementations
  // so e.g. `/gameplay/inventory` lands on SolidJS `gameplay_solid.inventory` instead of the
  // retired `gameplay_react.inventory_stub`.
  useEffect(() => {
    if (!selectedRoute) return;
    const bare = selectedRoute.split('?')[0].split('#')[0];
    const matchesRoute = (t: T2TemplateSpec): boolean =>
      t.concreteOracleRoute === selectedRoute ||
      t.concreteOracleRoute === bare ||
      t.routePattern === selectedRoute ||
      t.routePattern === bare;
    const hit =
      (selectedEntry
        ? ALL_T2_TEMPLATES.find(
            (t) => t.entryHtml === selectedEntry && matchesRoute(t) && t.implementationStatus !== 'stub',
          )
        : undefined) ??
      ALL_T2_TEMPLATES.find((t) => matchesRoute(t) && t.implementationStatus !== 'stub') ??
      (selectedEntry
        ? ALL_T2_TEMPLATES.find((t) => t.entryHtml === selectedEntry && matchesRoute(t))
        : undefined) ??
      ALL_T2_TEMPLATES.find(matchesRoute);
    if (hit) {
      setSelectedId(hit.id);
      setActiveTab(hit.tabs?.[0]);
      setVariant(hit.variants?.[0]);
    }
  }, [selectedRoute, selectedEntry]);

  const { groupCounts, entryCounts, orderedGroups } = useMemo(() => {
    const gc: Record<string, number> = {};
    const ec: Record<string, number> = {};
    for (const item of ALL_T2_TEMPLATES) {
      gc[item.moduleGroup] = (gc[item.moduleGroup] ?? 0) + 1;
      ec[item.entryHtml] = (ec[item.entryHtml] ?? 0) + 1;
    }
    const groups = Object.keys(gc).sort((a, b) => (gc[b] ?? 0) - (gc[a] ?? 0));
    return { groupCounts: gc, entryCounts: ec, orderedGroups: groups };
  }, []);

  const filteredItems = useMemo(() => {
    const q = search.trim().toLowerCase();
    return ALL_T2_TEMPLATES.filter((item) => {
      if (groupFilter !== 'all' && item.moduleGroup !== groupFilter) return false;
      if (statusFilter !== 'all' && item.implementationStatus !== statusFilter) return false;
      if (!q) return true;
      return (
        item.id.toLowerCase().includes(q) ||
        item.name.toLowerCase().includes(q) ||
        item.zhTitle.toLowerCase().includes(q) ||
        item.routePattern.toLowerCase().includes(q) ||
        item.moduleGroup.toLowerCase().includes(q) ||
        item.entryHtml.toLowerCase().includes(q) ||
        item.description.toLowerCase().includes(q)
      );
    });
  }, [groupFilter, statusFilter, search]);

  const selectedItem = useMemo(() => {
    return (
      ALL_T2_TEMPLATES.find((i) => i.id === selectedId) ??
      filteredItems[0] ??
      ALL_T2_TEMPLATES[0]
    );
  }, [selectedId, filteredItems]);

  const selectTemplate = useCallback((item: T2TemplateSpec) => {
    setSelectedId(item.id);
    setActiveTab(item.tabs?.[0]);
    setVariant(item.variants?.[0]);
    setMockPreset('default');
    setLastNavMessage('');
  }, []);

  const matchTemplateByRoute = useCallback((clean: string): T2TemplateSpec | undefined => {
    const bare = clean.split('?')[0].split('#')[0];
    const directMatch = (t: T2TemplateSpec): boolean =>
      t.concreteOracleRoute === clean || t.concreteOracleRoute === bare || t.routePattern === bare || t.id === bare;
    const direct =
      ALL_T2_TEMPLATES.find((t) => directMatch(t) && t.implementationStatus !== 'stub') ??
      ALL_T2_TEMPLATES.find(directMatch);
    if (direct) return direct;
    // Match parameterized route patterns like /edit-world/:id/:tab (prefer non-stub)
    const regexHits: T2TemplateSpec[] = [];
    for (const t of ALL_T2_TEMPLATES) {
      if (!t.routePattern || !t.routePattern.startsWith('/')) continue;
      const reStr =
        '^' +
        t.routePattern
          .replace(/[.*+?^${}()|[\]\\]/g, '\\$&')
          .replace(/\\\/:[^/]+\\\?/g, '(?:/[^/]+)?')
          .replace(/:[^/]+/g, '[^/]+') +
        '$';
      try {
        if (new RegExp(reStr).test(bare)) regexHits.push(t);
      } catch {
        // ignore invalid regex
      }
    }
    if (regexHits.length > 0) {
      return regexHits.find((t) => t.implementationStatus !== 'stub') ?? regexHits[0];
    }
    return (
      ALL_T2_TEMPLATES.find(
        (t) => bare.startsWith('/') && t.concreteOracleRoute.startsWith(bare) && t.implementationStatus !== 'stub',
      ) ??
      ALL_T2_TEMPLATES.find((t) => bare.startsWith('/') && t.concreteOracleRoute.startsWith(bare))
    );
  }, []);

  const handleTemplateNavigate = useCallback(
    (targetRoute: string) => {
      const clean = targetRoute.trim();
      if (!clean) return;
      if (clean === 'back' || clean === '..' || clean === '-1') {
        setNavHistory((prev) => {
          if (prev.length === 0) return prev;
          const prevId = prev[prev.length - 1];
          const prevItem = ALL_T2_TEMPLATES.find((t) => t.id === prevId);
          if (prevItem) {
            setSelectedId(prevItem.id);
            setActiveTab(prevItem.tabs?.[0]);
            setVariant(prevItem.variants?.[0]);
            setLastNavMessage(`已返回上一模板：${prevItem.zhTitle}`);
          }
          return prev.slice(0, -1);
        });
        return;
      }
      const hit = matchTemplateByRoute(clean);
      if (hit) {
        if (hit.id !== selectedId) {
          setNavHistory((prev) => [...prev.slice(-15), selectedId]);
        }
        setSelectedId(hit.id);
        setActiveTab(hit.tabs?.[0]);
        setVariant(hit.variants?.[0]);
        setLastNavMessage(`已跳转至模板：${hit.zhTitle} (${hit.id})`);
      } else {
        setLastNavMessage(`模板触发导航事件：${clean}`);
      }
    },
    [matchTemplateByRoute, selectedId],
  );

  // Expose deterministic inspection hooks for automated Playwright 216/216 verification
  useEffect(() => {
    window.__ORE_T2_REGISTRY__ = {
      ids: ALL_T2_TEMPLATES.map((t) => t.id),
      groupCounts,
      entryCounts,
    };
    window.__ORE_T2_SELECT__ = (id, opts) => {
      const target = ALL_T2_TEMPLATES.find((t) => t.id === id);
      if (!target) return false;
      setGroupFilter('all');
      setStatusFilter('all');
      setSearch('');
      setSelectedId(target.id);
      setActiveTab(opts?.activeTab ?? target.tabs?.[0]);
      setVariant(opts?.variant ?? target.variants?.[0]);
      setMockPreset(opts?.mockPreset ?? 'default');
      if (opts?.viewport) {
        setStageViewport(opts.viewport);
      } else if (typeof opts?.narrow === 'boolean') {
        setStageViewport(opts.narrow ? '420x740' : 'fit');
        setPocketTouch(opts.narrow);
      }
      if (opts?.inputMode) {
        setInputMethod(modeToInputMethod(opts.inputMode));
        if (opts.inputMode === 'touch') setPocketTouch(true);
      }
      return true;
    };
    return () => {
      delete window.__ORE_T2_REGISTRY__;
      delete window.__ORE_T2_SELECT__;
    };
  }, [groupCounts, entryCounts, setInputMethod]);

  const normalizedInputMode = inputMethodToMode(inputMethod);
  const isNarrow = stageViewport === '420x740' || mockPreset === 'narrow';
  const effectivePocket = pocketTouch || normalizedInputMode === 'touch' || isNarrow;

  const renderCtx: T2TemplateRenderContext = useMemo(
    () => ({
      activeTab: activeTab ?? selectedItem?.tabs?.[0],
      variant: variant ?? selectedItem?.variants?.[0],
      mockPreset,
      inputMode: normalizedInputMode,
      narrow: isNarrow,
      locale,
      onNavigate: handleTemplateNavigate,
    }),
    [
      activeTab,
      variant,
      mockPreset,
      normalizedInputMode,
      isNarrow,
      locale,
      selectedItem,
      handleTemplateNavigate,
    ],
  );

  const stageStyle: React.CSSProperties = useMemo(() => {
    if (stageViewport === '1280x720') {
      return { width: 1280, height: 720, minHeight: 720 };
    }
    if (stageViewport === '960x540') {
      return { width: 960, height: 540, minHeight: 540 };
    }
    if (stageViewport === '420x740') {
      return { width: 420, height: 740, minHeight: 740 };
    }
    return { width: '100%', height: '100%', minHeight: 0 };
  }, [stageViewport]);

  const currentFilteredIndex = useMemo(
    () => (selectedItem ? filteredItems.findIndex((i) => i.id === selectedItem.id) : -1),
    [filteredItems, selectedItem],
  );

  const stepTemplate = useCallback(
    (delta: -1 | 1) => {
      if (filteredItems.length === 0) return;
      const base = currentFilteredIndex >= 0 ? currentFilteredIndex : 0;
      const nextIdx = (base + delta + filteredItems.length) % filteredItems.length;
      const next = filteredItems[nextIdx];
      if (next) {
        selectTemplate(next);
        window.requestAnimationFrame(() => {
          document
            .querySelector(`[data-t2-item-id="${CSS.escape(next.id)}"]`)
            ?.scrollIntoView({ block: 'nearest' });
        });
      }
    },
    [filteredItems, currentFilteredIndex, selectTemplate],
  );

  useEffect(() => {
    const onKey = (e: KeyboardEvent): void => {
      if (!e.altKey) return;
      if (e.key === 'ArrowLeft') {
        e.preventDefault();
        stepTemplate(-1);
      } else if (e.key === 'ArrowRight') {
        e.preventDefault();
        stepTemplate(1);
      }
    };
    window.addEventListener('keydown', onKey);
    return () => window.removeEventListener('keydown', onKey);
  }, [stepTemplate]);

  const oracleUrl = useMemo(() => {
    if (!selectedItem) return '';
    const entry = selectedItem.entryHtml.replace(/^\/hbui\//, '');
    const route = selectedItem.concreteOracleRoute || '/play/all';
    return `/harness/${entry}?route=${encodeURIComponent(route)}&locale=${encodeURIComponent(locale)}&guiScale=${guiScale}&inputMethod=${inputMethod}&animations=${screenAnimationEnabled ? 1 : 0}&sound=${synthEnabled ? 1 : 0}`;
  }, [selectedItem, locale, guiScale, inputMethod, screenAnimationEnabled, synthEnabled]);

  return (
    <div className="wb-t1-layout">
      {/* 顶部筛选条 */}
      <div className="wb-t1-topbar">
        <div className="wb-t1-search-row" style={{ flexWrap: 'wrap' }}>
          <input
            type="text"
            className="wb-input"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            placeholder="搜索全部 216 项界面模板（中文名、路由、ID、模块）…"
            style={{ width: 320 }}
          />
          <select
            className="wb-select"
            value={groupFilter}
            onChange={(e) => setGroupFilter(e.target.value)}
            aria-label="按模块分组筛选"
          >
            <option value="all">全部 25 个模块组 ({ALL_T2_TEMPLATES.length})</option>
            {orderedGroups.map((g) => (
              <option key={g} value={g}>
                {groupLabel(g)} ({groupCounts[g]})
              </option>
            ))}
          </select>
          <select
            className="wb-select"
            value={statusFilter}
            onChange={(e) => setStatusFilter(e.target.value as T2ImplementationStatus | 'all')}
            aria-label="按实现状态筛选"
          >
            {(['all', 'implemented', 'variant_of_route', 'redirect', 'alias', 'stub'] as const).map(
              (st) => (
                <option key={st} value={st}>
                  状态：{STATUS_LABELS_ZH[st]}
                </option>
              ),
            )}
          </select>
          <span className="wb-pill">
            显示 {filteredItems.length} / {ALL_T2_TEMPLATES.length} 项模板
          </span>
          {navHistory.length > 0 && (
            <button
              type="button"
              className="wb-btn"
              onClick={() => handleTemplateNavigate('back')}
              title="返回上一个跳转前的界面模板"
            >
              ← 返回上一模板 ({navHistory.length})
            </button>
          )}
        </div>

        {/* 快捷高频分组切换 */}
        <div className="wb-presets-row">
          {(
            [
              ['all', '全部'],
              ['play', '游玩'],
              ['settings', '设置'],
              ['edit_world', '编辑世界'],
              ['realms', 'Realms'],
              ['gameplay_block_actors', '方块容器(16)'],
              ['gameplay_inventory', '背包'],
              ['gameplay_ddui', 'DDUI'],
              ['editor_workspace', '编辑器'],
              ['editor_panels_and_modals', '编辑器面板(34)'],
            ] as const
          ).map(([gk, label]) => (
            <button
              key={gk}
              type="button"
              data-t2-group={gk}
              className={`wb-preset-chip ${groupFilter === gk ? 'active' : ''}`}
              onClick={() => setGroupFilter(gk)}
            >
              {label}
            </button>
          ))}
        </div>
      </div>

      {/* 主体：左侧 216 项模板清单 + 右侧实装模板舞台 */}
      <div className="wb-t1-body">
        <aside className="wb-t1-sidebar" style={{ width: 330 }} aria-label="T2 界面模板目录">
          {filteredItems.length === 0 ? (
            <div style={{ padding: 14 }} className="wb-muted">
              未找到匹配的 T2 界面模板。
            </div>
          ) : (
            filteredItems.map((item) => {
              const isSelected = selectedItem?.id === item.id;
              return (
                <button
                  key={item.id}
                  type="button"
                  data-t2-item-id={item.id}
                  className={`wb-t1-list-item ${isSelected ? 'active' : ''}`}
                  onClick={() => selectTemplate(item)}
                >
                  <div className="wb-t1-list-title">
                    <span>{item.zhTitle}</span>
                    <span className="wb-pill">{groupLabel(item.moduleGroup)}</span>
                  </div>
                  <div className="wb-t1-list-sub">
                    <span className="wb-mono" style={{ overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
                      {item.routePattern}
                    </span>
                    <span className="wb-pill">{STATUS_LABELS_ZH[item.implementationStatus]}</span>
                  </div>
                </button>
              );
            })
          )}
        </aside>

        <section className="wb-t1-detail">
          {selectedItem && (
            <>
              <div className="wb-t1-controls">
                <div className="wb-t1-head">
                  <div>
                    <h2 style={{ margin: 0, fontSize: 16, color: '#ffffff' }}>
                      {selectedItem.zhTitle}{' '}
                      <span className="wb-mono" style={{ fontSize: 12, color: '#a0e081' }}>
                        {selectedItem.name} ({selectedItem.id})
                      </span>
                    </h2>
                    <div className="wb-muted" style={{ marginTop: 2 }}>
                      模块：{groupLabel(selectedItem.moduleGroup)} · 入口：
                      <span className="wb-mono">{selectedItem.entryHtml}</span> · 路由：
                      <span className="wb-mono" style={{ color: '#8cb3ff' }}>
                        {selectedItem.routePattern}
                      </span>
                      {selectedItem.description ? ` · ${selectedItem.description}` : ''}
                    </div>
                  </div>
                  <div style={{ display: 'flex', gap: 6, flexWrap: 'wrap', alignItems: 'center' }}>
                    <div className="wb-pager" aria-label="T2 界面上下页切换">
                      <button
                        type="button"
                        className="wb-btn wb-pager-btn"
                        onClick={() => stepTemplate(-1)}
                        disabled={filteredItems.length === 0}
                        title="上一个界面模板 (Alt+←)"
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
                        onClick={() => stepTemplate(1)}
                        disabled={filteredItems.length === 0}
                        title="下一个界面模板 (Alt+→)"
                      >
                        &gt;
                      </button>
                    </div>
                    <select
                      className="wb-select"
                      value={stageViewport}
                      onChange={(e) => setStageViewport(e.target.value as StageViewportMode)}
                      aria-label="模板视口尺寸"
                    >
                      <option value="fit">视口：自适应铺满</option>
                      <option value="1280x720">视口：1280×720 (PC 1:1)</option>
                      <option value="960x540">视口：960×540 (平板)</option>
                      <option value="420x740">视口：420×740 (手机窄屏)</option>
                    </select>
                    <button
                      type="button"
                      className={`wb-btn ${effectivePocket ? 'active' : ''}`}
                      onClick={() => setPocketTouch((v) => !v)}
                    >
                      {effectivePocket ? '触控热区 (.pocket)：开' : '触控热区 (.pocket)：关'}
                    </button>
                    <button
                      type="button"
                      className={`wb-btn ${showOracleSplit ? 'primary' : ''}`}
                      onClick={() => setShowOracleSplit((v) => !v)}
                    >
                      {showOracleSplit ? '关闭原版对照分屏' : '开启原版左右对拍'}
                    </button>
                  </div>
                </div>

                {/* 子页签 / 变体 / Mock 数据预设 */}
                <div className="wb-t1-prop-rows">
                  {selectedItem.tabs && selectedItem.tabs.length > 0 && (
                    <div className="wb-t1-prop-group">
                      <span className="wb-control-label">子页签：</span>
                      {selectedItem.tabs.map((tb) => (
                        <button
                          key={tb}
                          type="button"
                          className={`wb-preset-chip ${(renderCtx.activeTab ?? '') === tb ? 'active' : ''}`}
                          onClick={() => setActiveTab(tb)}
                        >
                          {tb}
                        </button>
                      ))}
                    </div>
                  )}

                  {selectedItem.variants && selectedItem.variants.length > 0 && (
                    <div className="wb-t1-prop-group">
                      <span className="wb-control-label">变体：</span>
                      {selectedItem.variants.map((v) => (
                        <button
                          key={v}
                          type="button"
                          className={`wb-preset-chip ${(renderCtx.variant ?? '') === v ? 'active' : ''}`}
                          onClick={() => setVariant(v)}
                        >
                          {v}
                        </button>
                      ))}
                    </div>
                  )}

                  <div className="wb-t1-prop-group">
                    <span className="wb-control-label">数据预设：</span>
                    {(
                      selectedItem.mockPresets && selectedItem.mockPresets.length > 0
                        ? selectedItem.mockPresets
                        : (['default', 'populated', 'empty', 'error', 'narrow'] as const)
                    ).map((mp) => (
                      <button
                        key={mp}
                        type="button"
                        className={`wb-preset-chip ${mockPreset === mp ? 'active' : ''}`}
                        onClick={() => setMockPreset(mp)}
                      >
                        {PRESET_LABELS_ZH[mp]}
                      </button>
                    ))}
                  </div>

                  {lastNavMessage && (
                    <span className="wb-pill" style={{ color: '#a0e081' }}>
                      {lastNavMessage}
                    </span>
                  )}
                </div>
              </div>

              {/* 舞台区 */}
              <div className={`wb-t1-stage-split ${showOracleSplit ? 'split' : ''}`}>
                <div className="wb-t1-stage-pane">
                  <div className="wb-t1-pane-caption">
                    <span>独立离线 T2 模板实时渲染</span>
                    <span className="wb-muted">
                      输入：{normalizedInputMode} · 视口：{stageViewport} · 缩放：{guiScale}x
                    </span>
                  </div>
                  <div
                    className="wb-t1-stage-canvas"
                    style={{
                      padding: stageViewport === 'fit' ? 4 : 16,
                      overflow: stageViewport === 'fit' ? 'hidden' : 'auto',
                      alignItems: stageViewport === 'fit' ? 'stretch' : 'flex-start',
                    }}
                  >
                    <div
                      data-t2-stage="true"
                      className={`ore-ui-root ${effectivePocket ? 'pocket largerTouchAreas' : ''}`}
                      style={{
                        ...stageStyle,
                        position: 'relative',
                        overflow: 'hidden',
                        background: '#1e1e1f',
                        border: '2px solid #48494a',
                        display: 'flex',
                        flexDirection: 'column',
                      }}
                    >
                      <T2TemplateErrorBoundary
                        resetKey={`${selectedItem.id}:${renderCtx.activeTab ?? ''}:${renderCtx.variant ?? ''}:${mockPreset}:${normalizedInputMode}:${stageViewport}:${locale}`}
                      >
                        {selectedItem.render(renderCtx)}
                      </T2TemplateErrorBoundary>
                    </div>
                  </div>
                </div>

                {showOracleSplit && (
                  <div className="wb-t1-stage-pane">
                    <div className="wb-t1-pane-caption">
                      <span>官方原版渲染基准（Oracle）</span>
                      <span className="wb-mono wb-muted">
                        {selectedItem.entryHtml} → {selectedItem.concreteOracleRoute}
                      </span>
                    </div>
                    <iframe
                      title={`官方原版基准：${selectedItem.zhTitle}`}
                      src={oracleUrl}
                      style={{
                        width: '100%',
                        flex: 1,
                        border: 0,
                        background: '#141516',
                        minHeight: 540,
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
