import React, { Component, useCallback, useEffect, useMemo, useRef, useState } from 'react';
import { InputMethod } from '../core/input';
import { type SupportedLocale } from '../core/locale';
import { OreUIProvider } from '../core/OreUIProvider';
import { HarnessView, VIEWPORT_PRESETS, type ViewportPresetId } from './HarnessView';
import { InspectorView } from './InspectorView';
import { T1GalleryView } from './T1GalleryView';
import { T2TemplatesView } from './T2TemplatesView';
import './Workbench.css';

type WorkbenchMode = 'harness' | 'inspector' | 't1' | 't2';

const OFFICIAL_ENTRIES = [
  'index.html',
  'gameplay.html',
  'gameplay-react.html',
  'gameplay-solid.html',
  'editor-menu.html',
  'editor-project.html',
] as const;

type OfficialEntry = (typeof OFFICIAL_ENTRIES)[number];

const ENTRY_LABELS: Record<OfficialEntry, string> = {
  'index.html': 'index.html (主菜单/设置/世界)',
  'gameplay.html': 'gameplay.html (局内/DDUI/交易)',
  'gameplay-react.html': 'gameplay-react.html (局内 React)',
  'gameplay-solid.html': 'gameplay-solid.html (局内容器/背包)',
  'editor-menu.html': 'editor-menu.html (编辑器菜单)',
  'editor-project.html': 'editor-project.html (编辑器工作区)',
};

interface QuickPreset {
  readonly label: string;
  readonly entry: OfficialEntry;
  readonly route: string;
}

const QUICK_PRESETS: readonly QuickPreset[] = [
  { label: '游玩 (世界)', entry: 'index.html', route: '/play/all' },
  { label: '设置', entry: 'index.html', route: '/oreui-settings/accessibility' },
  { label: '编辑世界', entry: 'index.html', route: '/edit-world/world-1/general' },
  { label: '主菜单', entry: 'index.html', route: '/main-menu' },
  { label: '收件箱', entry: 'index.html', route: '/inbox' },
  { label: 'Realms 介绍', entry: 'index.html', route: '/realms-pdp' },
  { label: '通行证', entry: 'index.html', route: '/marketplace-pass-pdp' },
  { label: '箱子', entry: 'gameplay-solid.html', route: '/gameplay/block-actors/chest' },
  { label: '熔炉', entry: 'gameplay-solid.html', route: '/gameplay/block-actors/furnace' },
  { label: '铁砧', entry: 'gameplay-solid.html', route: '/gameplay/block-actors/anvil' },
  { label: '背包', entry: 'gameplay-solid.html', route: '/gameplay/inventory' },
  { label: '死亡界面', entry: 'gameplay.html', route: '/gameplay/death' },
  { label: '村民交易', entry: 'gameplay.html', route: '/gameplay/trade' },
  {
    label: 'DDUI 表单',
    entry: 'gameplay.html',
    route: '/gameplay/data-driven?screenId=minecraft:custom_form',
  },
  { label: '编辑器', entry: 'editor-project.html', route: '/editor' },
] as const;

interface ScreenCatalogEntry {
  readonly id?: string | null;
  readonly name?: string | null;
  readonly entry_html?: string | null;
  readonly route_pattern?: string | null;
  readonly module_group?: string | null;
  readonly entry_type?: string | null;
  readonly implementation_status?: string | null;
}

interface WorkbenchBoundaryState {
  readonly error: Error | null;
}

class WorkbenchErrorBoundary extends Component<
  { readonly children: React.ReactNode },
  WorkbenchBoundaryState
> {
  state: WorkbenchBoundaryState = { error: null };

  static getDerivedStateFromError(error: Error): WorkbenchBoundaryState {
    return { error };
  }

  render(): React.ReactNode {
    if (this.state.error) {
      return (
        <div
          style={{
            padding: 24,
            background: '#1e1e1f',
            color: '#f4f6f9',
            fontFamily: 'monospace',
            height: '100%',
          }}
        >
          <h3 style={{ color: '#ff6b6b', marginTop: 0 }}>工作台捕获到渲染异常</h3>
          <pre style={{ whiteSpace: 'pre-wrap', color: '#ffd5d5' }}>{this.state.error.message}</pre>
          <button
            type="button"
            className="wb-btn primary"
            onClick={() => this.setState({ error: null })}
          >
            尝试恢复界面
          </button>
        </div>
      );
    }
    return this.props.children;
  }
}

function isNavigableCatalogEntry(item: ScreenCatalogEntry): boolean {
  const rp = (item.route_pattern ?? '').trim();
  if (!rp || rp === '/None' || rp.includes('<routerdefault')) return false;
  if (item.implementation_status === 'redirect') return false;
  // 编辑器虚拟子锚点（/editor#modal:* 等）在 Harness 中共享同一 /editor 页面，仅保留主入口（T2 模式仍独立展示全部 216 项）
  if (rp.includes('#')) return false;
  const entryFile = normalizeEntryHtml(item.entry_html ?? '');
  if (
    entryFile === 'gameplay-react.html' &&
    (rp === '/gameplay/block-actors/chest' || rp === '/gameplay/inventory')
  ) {
    return false;
  }
  if (entryFile === 'gameplay.html' && rp === '/gameplay/pause-menu/debug-drawer') {
    return false;
  }
  return true;
}

function deduplicateNavigableCatalog(raw: readonly ScreenCatalogEntry[]): ScreenCatalogEntry[] {
  const seen = new Set<string>();
  const out: ScreenCatalogEntry[] = [];
  for (const item of raw) {
    if (!isNavigableCatalogEntry(item)) continue;
    const key = `${normalizeEntryHtml(item.entry_html)}::${materializeRoutePattern(item.route_pattern)}`;
    if (seen.has(key)) continue;
    seen.add(key);
    out.push(item);
  }
  return out;
}

function readInitialGuiScale(): number {
  if (typeof window === 'undefined') return 3;
  // 宽屏 PC 窗口默认 4x (20px/rem, --base1Scale=2px 图标完整 2x 清晰比例，与实机高分屏一致)；
  // 较小窗口 (<1400px，如 1280x720) 保持 3x 以确保双栏铺满而不折叠为手机单栏。
  return window.innerWidth >= 1400 ? 4 : 3;
}

interface ScreensT2Payload {
  readonly screens?: readonly ScreenCatalogEntry[];
}

function normalizeEntryHtml(raw: string | null | undefined): OfficialEntry {
  const file = String(raw ?? '').replace(/^\/hbui\//, '').trim();
  if ((OFFICIAL_ENTRIES as readonly string[]).includes(file)) {
    return file as OfficialEntry;
  }
  return 'index.html';
}

/**
 * 将 screens_t2.json 中的参数化路由模板实例化为可直接渲染的具体路径
 * （例如 `/edit-world/:id/:tab/:worldTemplateId?` -> `/edit-world/world-1/general`）。
 */
function materializeRoutePattern(pattern: string | null | undefined): string {
  const raw = String(pattern ?? '').trim();
  if (!raw) return '/play/all';
  if (raw === '/editor-menu') return '/editor-menu/play/projects';
  if (raw === '/screenshot-showcase') {
    return '/screenshot-showcase?xuid=2535412345678901&playerName=SteveBuilder&relation=0';
  }
  if (raw === '/profile' || raw === '/profile/:tab' || raw === '/profile/overview') {
    return '/profile/overview?xuid=2535412345678901';
  }
  let result = raw
    .replace(/\/:[^/?#]+\?/g, '')
    .replace(/:tab\b/g, (_m, _offset: number, full: string) =>
      full.startsWith('/play')
        ? 'all'
        : full.startsWith('/profile')
          ? 'overview'
          : full.startsWith('/realms-choose-realm')
            ? 'realm-subscriptions'
            : 'general',
    )
    .replace(/:id\b/g, (_m, _offset: number, full: string) =>
      full.includes('block-actors')
        ? 'chest'
        : full.includes('manifest-validation') || full.includes('pack-settings')
          ? 'rp-ore-hd'
          : 'world-1',
    )
    .replace(/:packId\b/g, 'rp-ore-hd')
    .replace(/:contentId\b/g, 'rp-ore-hd')
    .replace(/:worldId\b/g, 'world-1')
    .replace(/:realmId\b/g, 'realm-1')
    .replace(/:xuid\b/g, '2535412345678901')
    .replace(/:storageType\b/g, 'worlds')
    .replace(/:experienceId\b/g, '00000000-0000-4000-8000-000000000001')
    .replace(/:index\b/g, '0')
    .replace(/:mode\b/g, '0')
    .replace(/:difficulty\b/g, '2')
    .replace(/:modal\b/g, 'decline-travel')
    .replace(/:type\b/g, (_m, _offset: number, full: string) =>
      full.includes('online-play-warning')
        ? 'LAN'
        : full.includes('storage')
          ? 'worlds'
          : 'local',
    )
    .replace(/:layoutId\b/g, 'wishlist')
    .replace(/:[^/?#]+/g, 'default');
  if (!result.startsWith('/')) result = '/' + result;
  return result;
}

function readInitialMode(): WorkbenchMode {
  if (typeof window === 'undefined') return 'harness';
  const m = new URLSearchParams(window.location.search).get('mode');
  if (m === 'harness' || m === 'inspector' || m === 't1' || m === 't2') return m;
  return 'harness';
}

export function App(): React.ReactElement {
  const [mode, setMode] = useState<WorkbenchMode>(readInitialMode);

  useEffect(() => {
    if (typeof window === 'undefined') return;
    const url = new URL(window.location.href);
    url.searchParams.set('mode', mode);
    window.history.replaceState(null, '', url.toString());
  }, [mode]);
  const [entry, setEntry] = useState<OfficialEntry>('index.html');
  const [route, setRoute] = useState<string>('/play/all');
  const [routeQuery, setRouteQuery] = useState<string>('/play/all');
  const [routeDropdownOpen, setRouteDropdownOpen] = useState<boolean>(false);

  const [locale, setLocale] = useState<SupportedLocale>('zh_CN');
  const [harnessGuiScale, setHarnessGuiScale] = useState<number>(readInitialGuiScale);
  const [localGuiScale, setLocalGuiScale] = useState<number>(2);
  const guiScale = mode === 'harness' ? harnessGuiScale : localGuiScale;
  const setGuiScale = useCallback(
    (next: number) => {
      if (mode === 'harness') setHarnessGuiScale(next);
      else setLocalGuiScale(next);
    },
    [mode],
  );
  const [viewportId, setViewportId] = useState<ViewportPresetId>('fit');
  const [inputMethod, setInputMethod] = useState<InputMethod>(InputMethod.Mouse);
  const [animationsEnabled, setAnimationsEnabled] = useState<boolean>(true);
  const [soundEnabled, setSoundEnabled] = useState<boolean>(true);
  const [inGameSettings, setInGameSettings] = useState<boolean>(false);
  const [chromeCollapsed, setChromeCollapsed] = useState<boolean>(false);

  const [catalog, setCatalog] = useState<readonly ScreenCatalogEntry[]>([]);
  const [catalogCursor, setCatalogCursor] = useState<number>(-1);
  const [catalogStatus, setCatalogStatus] = useState<string>('加载中…');

  const routePickerRef = useRef<HTMLDivElement>(null);

  // 从 /api/inventory/screens_t2.json 动态加载全部 216 条 T2 路由目录
  useEffect(() => {
    let cancelled = false;
    fetch('/api/inventory/screens_t2.json')
      .then((res) => {
        if (!res.ok) throw new Error(`HTTP ${res.status}`);
        return res.json() as Promise<ScreensT2Payload>;
      })
      .then((payload) => {
        if (cancelled) return;
        const list = deduplicateNavigableCatalog(payload.screens ?? []);
        setCatalog(list);
        setCatalogStatus(`${list.length} 条路由`);
      })
      .catch(() => {
        if (!cancelled) {
          setCatalogStatus('离线');
        }
      });
    return () => {
      cancelled = true;
    };
  }, []);

  // 点击外部关闭路由下拉列表
  useEffect(() => {
    const onDocClick = (e: MouseEvent): void => {
      if (routePickerRef.current && !routePickerRef.current.contains(e.target as Node)) {
        setRouteDropdownOpen(false);
      }
    };
    document.addEventListener('mousedown', onDocClick);
    return () => document.removeEventListener('mousedown', onDocClick);
  }, []);

  const filteredCatalog = useMemo(() => {
    const q = routeQuery.trim().toLowerCase();
    if (!q || q === route.toLowerCase()) {
      return catalog.slice(0, 120);
    }
    const matches: ScreenCatalogEntry[] = [];
    for (const item of catalog) {
      const rp = (item.route_pattern ?? '').toLowerCase();
      const name = (item.name ?? '').toLowerCase();
      const id = (item.id ?? '').toLowerCase();
      const group = (item.module_group ?? '').toLowerCase();
      const entryHtml = (item.entry_html ?? '').toLowerCase();
      if (
        rp.includes(q) ||
        name.includes(q) ||
        id.includes(q) ||
        group.includes(q) ||
        entryHtml.includes(q)
      ) {
        matches.push(item);
        if (matches.length >= 120) break;
      }
    }
    return matches;
  }, [catalog, routeQuery, route]);

  const findCatalogIndex = useCallback(
    (list: readonly ScreenCatalogEntry[], targetEntry: OfficialEntry, targetRoute: string): number => {
      if (list.length === 0) return -1;
      const normRoute = targetRoute.split('?')[0];
      let idx = list.findIndex(
        (item) =>
          normalizeEntryHtml(item.entry_html) === targetEntry &&
          materializeRoutePattern(item.route_pattern) === targetRoute,
      );
      if (idx === -1) {
        idx = list.findIndex(
          (item) =>
            normalizeEntryHtml(item.entry_html) === targetEntry &&
            materializeRoutePattern(item.route_pattern).split('?')[0] === normRoute,
        );
      }
      if (idx === -1) {
        idx = list.findIndex((item) => {
          if (normalizeEntryHtml(item.entry_html) !== targetEntry) return false;
          const base = materializeRoutePattern(item.route_pattern).split('?')[0];
          return base.length > 1 && normRoute.startsWith(base + '/');
        });
      }
      return idx;
    },
    [],
  );

  // 独立游标：保证官方 index.js 内部重定向（如 /inbox -> /inbox/news、/play -> /play/all）
  // 绝不会把 < / > 翻页游标拉回旧索引导致死循环。
  const currentCatalogIndex = useMemo(() => {
    if (catalog.length === 0) return -1;
    if (catalogCursor >= 0 && catalogCursor < catalog.length) return catalogCursor;
    return findCatalogIndex(catalog, entry, route);
  }, [catalog, catalogCursor, entry, route, findCatalogIndex]);

  const selectPreset = useCallback(
    (preset: QuickPreset) => {
      const targetRoute =
        inGameSettings && preset.route === '/oreui-settings/accessibility'
          ? '/oreui-settings/game'
          : preset.route;
      setEntry(preset.entry);
      setRoute(targetRoute);
      setRouteQuery(targetRoute);
      setCatalogCursor(findCatalogIndex(catalog, preset.entry, targetRoute));
      setRouteDropdownOpen(false);
    },
    [catalog, findCatalogIndex, inGameSettings],
  );

  const selectCatalogEntry = useCallback(
    (item: ScreenCatalogEntry, explicitIdx?: number) => {
      const targetEntry = normalizeEntryHtml(item.entry_html);
      const concrete = materializeRoutePattern(item.route_pattern);
      const idx = explicitIdx !== undefined ? explicitIdx : catalog.indexOf(item);
      setEntry(targetEntry);
      setRoute(concrete);
      setRouteQuery(concrete);
      setCatalogCursor(idx);
      setRouteDropdownOpen(false);
    },
    [catalog],
  );

  const stepCatalog = useCallback(
    (delta: -1 | 1) => {
      if (catalog.length === 0) return;
      const base = currentCatalogIndex >= 0 ? currentCatalogIndex : 0;
      const nextIdx = (base + delta + catalog.length) % catalog.length;
      const target = catalog[nextIdx];
      if (target) selectCatalogEntry(target, nextIdx);
    },
    [catalog, currentCatalogIndex, selectCatalogEntry],
  );

  // Alt+Left / Alt+Right 快速切换上下页（仅在官方原版渲染模式生效）
  useEffect(() => {
    if (mode !== 'harness') return;
    const onKey = (e: KeyboardEvent): void => {
      if (!e.altKey) return;
      if (e.key === 'ArrowLeft') {
        e.preventDefault();
        stepCatalog(-1);
      } else if (e.key === 'ArrowRight') {
        e.preventDefault();
        stepCatalog(1);
      }
    };
    window.addEventListener('keydown', onKey);
    return () => window.removeEventListener('keydown', onKey);
  }, [mode, stepCatalog]);

  const commitTypedRoute = useCallback(() => {
    const trimmed = routeQuery.trim();
    if (!trimmed) return;
    const normalized = trimmed.startsWith('/') ? trimmed : '/' + trimmed;
    setRoute(normalized);
    setRouteQuery(normalized);
    setCatalogCursor(findCatalogIndex(catalog, entry, normalized));
    setRouteDropdownOpen(false);
  }, [catalog, entry, findCatalogIndex, routeQuery]);

  const handleHarnessRouteSynced = useCallback((nextRoute: string) => {
    // 仅同步展示路由文本，绝不回拉 catalogCursor，彻底杜绝 < / > 遇内部重定向死循环
    setRoute(nextRoute);
    setRouteQuery(nextRoute);
  }, []);

  const activeViewport =
    VIEWPORT_PRESETS.find((v) => v.id === viewportId) ?? VIEWPORT_PRESETS[0];

  return (
    <WorkbenchErrorBoundary>
    <OreUIProvider
      guiScale={guiScale}
      onGuiScaleChange={setGuiScale}
      locale={locale}
      onLocaleChange={setLocale}
      inputMethod={inputMethod}
      onInputMethodChange={setInputMethod}
      screenAnimationEnabled={animationsEnabled}
      onScreenAnimationEnabledChange={setAnimationsEnabled}
      soundSynthEnabled={soundEnabled}
      initialRoute={route}
      showFloatingFocusOverlay={mode !== 'harness'}
    >
      <div className="wb-app">
        {!chromeCollapsed && (
        <header className="wb-toolbar">
          {/* 第一行：品牌标识 + 模式切换 + 核心环境控制 */}
          <div className="wb-toolbar-row">
            <div className="wb-brand">
              <span>ORE UI 离线工作台</span>
              <span className="wb-brand-ver">1.26.71</span>
            </div>

            <div className="wb-segmented" role="tablist" aria-label="工作台视图模式">
              {(
                [
                  ['harness', '官方原版渲染 (基准真值)'],
                  ['inspector', '框架内核检视器'],
                  ['t1', 'T1 组件展台 (步骤 5)'],
                  ['t2', 'T2 界面模板 (步骤 6)'],
                ] as const
              ).map(([id, label]) => (
                <button
                  key={id}
                  type="button"
                  role="tab"
                  aria-selected={mode === id}
                  className={`wb-seg-btn ${mode === id ? 'active' : ''}`}
                  onClick={() => setMode(id)}
                >
                  {label}
                </button>
              ))}
            </div>

            <label className="wb-control">
              <span className="wb-control-label">语言</span>
              <select
                className="wb-select"
                value={locale}
                onChange={(e) => setLocale(e.target.value as SupportedLocale)}
              >
                <option value="zh_CN">简体中文 (zh_CN)</option>
                <option value="en_US">English (en_US)</option>
              </select>
            </label>

            <label className="wb-control">
              <span className="wb-control-label">界面缩放</span>
              <select
                className="wb-select"
                value={String(guiScale)}
                onChange={(e) => setGuiScale(Number(e.target.value))}
              >
                <option value="1">1x (5px)</option>
                <option value="2">2x (10px · 1x图标)</option>
                <option value="3">3x (15px · 720p)</option>
                <option value="4">4x (20px · 实机2x图标)</option>
              </select>
            </label>

            {mode === 'harness' && (
            <label className="wb-control">
              <span className="wb-control-label">视口尺寸</span>
              <select
                className="wb-select"
                value={viewportId}
                onChange={(e) => setViewportId(e.target.value as ViewportPresetId)}
              >
                {VIEWPORT_PRESETS.map((vp) => (
                  <option key={vp.id} value={vp.id}>
                    {vp.label}
                  </option>
                ))}
              </select>
            </label>
            )}

            {mode === 'harness' && (
            <label className="wb-control" title="切换主界面进入的设置 vs 进入世界存档后的设置（含顶部“世界”分组与局内锁定项）">
              <span className="wb-control-label">设置场景</span>
              <select
                className="wb-select"
                value={inGameSettings ? 'ingame' : 'menu'}
                onChange={(e) => setInGameSettings(e.target.value === 'ingame')}
              >
                <option value="menu">主界面</option>
                <option value="ingame">局内存档</option>
              </select>
            </label>
            )}

            <label className="wb-control">
              <span className="wb-control-label">输入设备</span>
              <select
                className="wb-select"
                value={String(inputMethod)}
                onChange={(e) => setInputMethod(Number(e.target.value) as InputMethod)}
              >
                <option value={String(InputMethod.Mouse)}>鼠标 (PC)</option>
                <option value={String(InputMethod.Keyboard)}>键盘</option>
                <option value={String(InputMethod.Gamepad)}>手柄</option>
                <option value={String(InputMethod.Touch)}>触屏 (移动/Pocket)</option>
              </select>
            </label>

            <button
              type="button"
              className={`wb-btn ${animationsEnabled ? 'primary' : ''}`}
              onClick={() => setAnimationsEnabled((v) => !v)}
              title="切换全局动画开关 (core.animation.screenAnimationEnabled)"
            >
              动画：{animationsEnabled ? '开启' : '关闭'}
            </button>

            <button
              type="button"
              className={`wb-btn ${soundEnabled ? 'primary' : ''}`}
              onClick={() => setSoundEnabled((v) => !v)}
              title="切换原版 UI 交互音效开关 (Bedrock 1.26.71 FSB5 实时解码 WAV)"
            >
              音效：{soundEnabled ? '开启' : '静音'}
            </button>
          </div>

          {/* 第二行（仅在官方原版渲染模式显示）：入口包选择 + 上下页切换 + 路由搜索器 + 快捷预设 */}
          {mode === 'harness' && (
          <div className="wb-toolbar-row">
            <label className="wb-control">
              <span className="wb-control-label">入口包</span>
              <select
                className="wb-select wb-mono"
                value={entry}
                onChange={(e) => {
                  const nextEntry = e.target.value as OfficialEntry;
                  setEntry(nextEntry);
                  setCatalogCursor(findCatalogIndex(catalog, nextEntry, route));
                }}
              >
                {OFFICIAL_ENTRIES.map((eName) => (
                  <option key={eName} value={eName}>
                    {ENTRY_LABELS[eName]}
                  </option>
                ))}
              </select>
            </label>

            <div className="wb-pager" aria-label="路由上下页切换">
              <button
                type="button"
                className="wb-btn wb-pager-btn"
                onClick={() => stepCatalog(-1)}
                disabled={catalog.length === 0}
                title="切换到上一个子页面 (Alt+←)"
              >
                &lt;
              </button>
              <span className="wb-pill wb-pager-count" title="当前页面序号 / 全部可导航官方子页面总数">
                {catalog.length > 0
                  ? `${currentCatalogIndex >= 0 ? currentCatalogIndex + 1 : '—'} / ${catalog.length}`
                  : catalogStatus}
              </span>
              <button
                type="button"
                className="wb-btn wb-pager-btn"
                onClick={() => stepCatalog(1)}
                disabled={catalog.length === 0}
                title="切换到下一个子页面 (Alt+→)"
              >
                &gt;
              </button>
            </div>

            <div className="wb-route-picker" ref={routePickerRef}>
              <input
                type="text"
                className="wb-route-input"
                value={routeQuery}
                placeholder={`搜索全部 ${catalogStatus}，或直接输入 /路由路径…`}
                onFocus={() => setRouteDropdownOpen(true)}
                onChange={(e) => {
                  setRouteQuery(e.target.value);
                  setRouteDropdownOpen(true);
                }}
                onKeyDown={(e) => {
                  if (e.key === 'Enter') commitTypedRoute();
                  else if (e.key === 'Escape') setRouteDropdownOpen(false);
                }}
              />
              <button type="button" className="wb-btn" onClick={commitTypedRoute}>
                跳转
              </button>

              {routeDropdownOpen && (
                <div className="wb-route-dropdown" role="listbox" aria-label="T2 路由目录">
                  {filteredCatalog.length === 0 ? (
                    <div style={{ padding: 10 }} className="wb-muted">
                      目录中未匹配到该界面，按回车键可直接尝试跳转到 “{routeQuery}”。
                    </div>
                  ) : (
                    filteredCatalog.map((item, idx) => (
                      <button
                        key={item.id ?? `${item.entry_html ?? 'idx'}-${item.route_pattern ?? idx}`}
                        type="button"
                        className="wb-route-item"
                        onClick={() => selectCatalogEntry(item)}
                      >
                        <div style={{ minWidth: 0 }}>
                          <div style={{ fontWeight: 600, color: '#ffffff' }}>{item.name || item.id || '(未命名)'}</div>
                          <div className="wb-route-item-path">{item.route_pattern || ''}</div>
                        </div>
                        <div className="wb-route-item-meta">
                          <span className="wb-pill">{normalizeEntryHtml(item.entry_html)}</span>
                          <span>{item.module_group || ''}</span>
                        </div>
                      </button>
                    ))
                  )}
                </div>
              )}
            </div>

            <div className="wb-presets-row">
              {QUICK_PRESETS.map((preset) => {
                const isActive = entry === preset.entry && route === preset.route;
                return (
                  <button
                    key={preset.label}
                    type="button"
                    className={`wb-preset-chip ${isActive ? 'active' : ''}`}
                    onClick={() => selectPreset(preset)}
                    title={`${preset.entry} → ${preset.route}`}
                  >
                    {preset.label}
                  </button>
                );
              })}
            </div>
          </div>
          )}
        </header>
        )}

        <main className="wb-main">
          {mode === 'harness' && (
            <HarnessView
              entry={entry}
              route={route}
              locale={locale}
              guiScale={guiScale}
              viewport={activeViewport}
              inputMethod={inputMethod}
              animationsEnabled={animationsEnabled}
              soundEnabled={soundEnabled}
              inGame={inGameSettings}
              onRouteSynced={handleHarnessRouteSynced}
              chromeCollapsed={chromeCollapsed}
              onToggleChrome={() => setChromeCollapsed((v) => !v)}
            />
          )}
          {mode === 'inspector' && <InspectorView />}
          {mode === 't1' && <T1GalleryView />}
          {mode === 't2' && <T2TemplatesView selectedEntry={entry} selectedRoute={route} />}
        </main>
      </div>
    </OreUIProvider>
    </WorkbenchErrorBoundary>
  );
}

export default App;
