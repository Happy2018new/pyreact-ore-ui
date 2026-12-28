import React, { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import { InputMethod } from '../core/input';

export type ViewportPresetId = '1280x720' | '1920x1080' | '960x540' | '420x840' | 'fit';

export interface ViewportSpec {
  readonly id: ViewportPresetId;
  readonly label: string;
  readonly width: number | null;
  readonly height: number | null;
}

export const VIEWPORT_PRESETS: readonly ViewportSpec[] = [
  { id: 'fit', label: '自适应 (1:1)', width: null, height: null },
  { id: '1280x720', label: '1280×720 (PC)', width: 1280, height: 720 },
  { id: '1920x1080', label: '1920×1080 (FHD)', width: 1920, height: 1080 },
  { id: '960x540', label: '960×540 (平板)', width: 960, height: 540 },
  { id: '420x840', label: '420×840 (手机)', width: 420, height: 840 },
] as const;

export interface HarnessViewProps {
  readonly entry: string;
  readonly route: string;
  readonly locale: string;
  readonly guiScale: number;
  readonly viewport: ViewportSpec;
  readonly inputMethod: InputMethod;
  readonly animationsEnabled: boolean;
  readonly soundEnabled: boolean;
  readonly inGame?: boolean;
  readonly onRouteSynced?: (route: string) => void;
  readonly chromeCollapsed?: boolean;
  readonly onToggleChrome?: () => void;
}

interface HarnessLogItem {
  readonly seq: number;
  readonly time: string;
  readonly direction: 'OUT' | 'IN' | 'SYS';
  readonly summary: string;
}

const DIRECTION_LABELS: Record<'OUT' | 'IN' | 'SYS', string> = {
  OUT: '下发',
  IN: '回传',
  SYS: '系统',
};

export function buildHarnessUrl(props: {
  entry: string;
  route: string;
  locale: string;
  guiScale: number;
  inputMethod: InputMethod;
  animationsEnabled: boolean;
  soundEnabled: boolean;
  inGame?: boolean;
  nonce: number;
}): string {
  const params = new URLSearchParams();
  if (props.route) params.set('route', props.route);
  params.set('locale', props.locale);
  params.set('guiScale', String(props.guiScale));
  params.set('inputMethod', String(props.inputMethod));
  params.set('animations', props.animationsEnabled ? '1' : '0');
  params.set('sound', props.soundEnabled ? '1' : '0');
  params.set('inGame', props.inGame ? '1' : '0');
  if (props.nonce > 0) params.set('_r', String(props.nonce));
  return `/harness/${props.entry}?${params.toString()}`;
}

export function HarnessView({
  entry,
  route,
  locale,
  guiScale,
  viewport,
  inputMethod,
  animationsEnabled,
  soundEnabled,
  inGame = false,
  onRouteSynced,
  chromeCollapsed = false,
  onToggleChrome,
}: HarnessViewProps): React.ReactElement {
  const iframeRef = useRef<HTMLIFrameElement>(null);
  const stageRef = useRef<HTMLDivElement>(null);
  const [reloadNonce, setReloadNonce] = useState(0);
  const [scaleToFit, setScaleToFit] = useState(true);
  const [livePostMessage, setLivePostMessage] = useState(true);
  const [showLog, setShowLog] = useState(false);
  const [stageSize, setStageSize] = useState({ width: 1280, height: 720 });
  const [logs, setLogs] = useState<HarnessLogItem[]>([]);
  const logSeqRef = useRef(1);

  const pushLog = useCallback((direction: 'OUT' | 'IN' | 'SYS', summary: string) => {
    const now = new Date();
    const time = now.toTimeString().slice(0, 8);
    setLogs((prev) =>
      [{ seq: logSeqRef.current++, time, direction, summary }, ...prev].slice(0, 40),
    );
  }, []);

  const isFit = viewport.width === null || viewport.height === null;

  // 监听舞台容器尺寸，以便自适应填满或按比例缩放展示
  useEffect(() => {
    const el = stageRef.current;
    if (!el) return;
    const pad = isFit ? 4 : 28;
    const update = (): void => {
      const rect = el.getBoundingClientRect();
      setStageSize({
        width: Math.max(200, Math.floor(rect.width - pad)),
        height: Math.max(200, Math.floor(rect.height - pad)),
      });
    };
    update();
    const ro = new ResizeObserver(update);
    ro.observe(el);
    return () => ro.disconnect();
  }, [isFit]);

  const iframeSrc = useMemo(
    () =>
      buildHarnessUrl({
        entry,
        route,
        locale,
        guiScale,
        inputMethod,
        animationsEnabled,
        soundEnabled,
        inGame,
        nonce: reloadNonce,
      }),
    // eslint-disable-next-line react-hooks/exhaustive-deps
    [
      entry,
      locale,
      reloadNonce,
      livePostMessage,
      livePostMessage ? '' : route,
      livePostMessage ? 0 : guiScale,
      livePostMessage ? 0 : inputMethod,
      livePostMessage ? true : animationsEnabled,
      livePostMessage ? true : soundEnabled,
      livePostMessage ? false : inGame,
    ],
  );

  const canonicalUrl = useMemo(
    () =>
      buildHarnessUrl({
        entry,
        route,
        locale,
        guiScale,
        inputMethod,
        animationsEnabled,
        soundEnabled,
        inGame,
        nonce: 0,
      }),
    [entry, route, locale, guiScale, inputMethod, animationsEnabled, soundEnabled, inGame],
  );

  const postToHarness = useCallback(
    (payload: Record<string, unknown>) => {
      const win = iframeRef.current?.contentWindow;
      if (!win) return;
      win.postMessage(payload, '*');
      pushLog('OUT', JSON.stringify(payload));
    },
    [pushLog],
  );

  const prevSyncedRef = useRef({
    entry,
    route,
    locale,
    guiScale,
    inputMethod,
    animationsEnabled,
    soundEnabled,
    inGame,
  });

  useEffect(() => {
    const prev = prevSyncedRef.current;
    prevSyncedRef.current = {
      entry,
      route,
      locale,
      guiScale,
      inputMethod,
      animationsEnabled,
      soundEnabled,
      inGame,
    };

    if (!livePostMessage || prev.entry !== entry || prev.locale !== locale) return;
    if (prev.route !== route) {
      postToHarness({ type: 'navigate', route });
    }
    if (prev.guiScale !== guiScale) {
      postToHarness({ type: 'setGuiScale', guiScale });
    }
    if (prev.inputMethod !== inputMethod) {
      postToHarness({ type: 'setInputMethod', inputMethod });
    }
    if (prev.animationsEnabled !== animationsEnabled) {
      postToHarness({ type: 'setAnimations', animations: animationsEnabled });
    }
    if (prev.soundEnabled !== soundEnabled) {
      postToHarness({ type: 'setSound', sound: soundEnabled });
    }
    if (prev.inGame !== inGame) {
      postToHarness({ type: 'setInGame', inGame });
    }
  }, [livePostMessage, entry, route, locale, guiScale, inputMethod, animationsEnabled, soundEnabled, inGame, postToHarness]);

  useEffect(() => {
    const onMessage = (event: MessageEvent): void => {
      if (event.source !== iframeRef.current?.contentWindow) return;
      const payload = event.data;
      if (
        payload &&
        typeof payload === 'object' &&
        (payload as { type?: unknown }).type === 'routeChanged' &&
        typeof (payload as { route?: unknown }).route === 'string'
      ) {
        const syncedRoute = (payload as { route: string }).route;
        if (syncedRoute && syncedRoute !== prevSyncedRef.current.route) {
          prevSyncedRef.current = { ...prevSyncedRef.current, route: syncedRoute };
          onRouteSynced?.(syncedRoute);
        }
      }
      const summary =
        typeof payload === 'string'
          ? payload
          : JSON.stringify(payload ?? null).slice(0, 220);
      pushLog('IN', summary);
    };
    window.addEventListener('message', onMessage);
    const forwardMouseUp = (): void => {
      iframeRef.current?.contentWindow?.postMessage({ type: 'forceMouseUp' }, '*');
    };
    const forwardBlurMouseUp = (): void => {
      // 点击进入 iframe 时父窗口也会触发 blur，绝不能误杀 iframe 内部的滚动条/滑块拖拽
      if (document.activeElement === iframeRef.current) return;
      iframeRef.current?.contentWindow?.postMessage({ type: 'forceMouseUp' }, '*');
    };
    window.addEventListener('mouseup', forwardMouseUp);
    window.addEventListener('blur', forwardBlurMouseUp);
    return () => {
      window.removeEventListener('message', onMessage);
      window.removeEventListener('mouseup', forwardMouseUp);
      window.removeEventListener('blur', forwardBlurMouseUp);
    };
  }, [pushLog, onRouteSynced]);

  const handleReload = useCallback(() => {
    setReloadNonce((n) => n + 1);
    pushLog('SYS', `已重新加载 ${canonicalUrl}`);
  }, [canonicalUrl, pushLog]);

  const handleOpenFullscreen = useCallback(() => {
    window.open(canonicalUrl, '_blank', 'noopener,noreferrer');
  }, [canonicalUrl]);

  const targetWidth = isFit ? stageSize.width : viewport.width!;
  const targetHeight = isFit ? stageSize.height : viewport.height!;

  const zoomFactor =
    !isFit && scaleToFit
      ? Math.min(1, stageSize.width / targetWidth, stageSize.height / targetHeight)
      : 1;

  const displayWidth = Math.round(targetWidth * zoomFactor);
  const displayHeight = Math.round(targetHeight * zoomFactor);

  return (
    <div className="wb-harness-wrap">
      <div className="wb-harness-bar">
        <span className="wb-pill">官方原版</span>
        <span className="wb-harness-url" title={canonicalUrl}>
          {canonicalUrl}
        </span>
        <span className="wb-muted">
          {targetWidth}×{targetHeight}
          {zoomFactor < 0.999 ? ` (${Math.round(zoomFactor * 100)}%)` : ' (1:1)'}
        </span>
        <label style={{ display: 'inline-flex', alignItems: 'center', gap: 4, cursor: 'pointer' }}>
          <input
            type="checkbox"
            checked={livePostMessage}
            onChange={(e) => setLivePostMessage(e.target.checked)}
          />
          <span>实时同步</span>
        </label>
        {!isFit && (
          <label style={{ display: 'inline-flex', alignItems: 'center', gap: 4, cursor: 'pointer' }}>
            <input
              type="checkbox"
              checked={scaleToFit}
              onChange={(e) => setScaleToFit(e.target.checked)}
            />
            <span>适配缩放</span>
          </label>
        )}
        <button
          type="button"
          className={`wb-btn ${showLog ? 'active' : ''}`}
          onClick={() => setShowLog((v) => !v)}
          title="展开/收起 Harness postMessage 通信日志面板"
        >
          日志 ({logs.length})
        </button>
        {onToggleChrome && (
          <button
            type="button"
            className={`wb-btn ${chromeCollapsed ? 'active' : ''}`}
            onClick={onToggleChrome}
            title="收起/展开顶部工作台工具栏，获得最大预览画布"
          >
            {chromeCollapsed ? '展开顶栏' : '收起顶栏'}
          </button>
        )}
        <button type="button" className="wb-btn" onClick={handleReload}>
          重载
        </button>
        <button type="button" className="wb-btn primary" onClick={handleOpenFullscreen}>
          新窗口全屏 ↗
        </button>
      </div>

      <div
        className={`wb-harness-stage ${isFit ? 'wb-harness-stage-fit' : ''}`}
        ref={stageRef}
      >
        <div
          className={`wb-iframe-frame ${isFit ? 'wb-iframe-frame-fit' : ''}`}
          style={{
            width: displayWidth,
            height: displayHeight,
          }}
        >
          <iframe
            ref={iframeRef}
            key={`${entry}:${locale}:${reloadNonce}`}
            src={iframeSrc}
            title={`官方 Ore UI 渲染真值 (${entry})`}
            style={{
              width: targetWidth,
              height: targetHeight,
              transform: zoomFactor < 0.999 ? `scale(${zoomFactor})` : undefined,
              transformOrigin: 'top left',
            }}
            onLoad={() => pushLog('SYS', `已加载入口 ${entry}（当前路由：${route}）`)}
          />
        </div>
      </div>

      {showLog && (
        <div className="wb-harness-log">
          <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: 4 }}>
            <span style={{ color: '#8c8d90', fontWeight: 600 }}>
              Harness postMessage 通信日志 ({logs.length})
            </span>
            <button
              type="button"
              className="wb-btn"
              style={{ padding: '1px 6px', fontSize: 10 }}
              onClick={() => setLogs([])}
            >
              清空
            </button>
          </div>
          {logs.length === 0 ? (
            <div className="wb-muted">
              正在等待官方原版页面加载及 cohtml_mock_engine.js 回传通信事件…
            </div>
          ) : (
            logs.map((item) => (
              <div key={item.seq}>
                <span style={{ color: '#6c6d70' }}>[{item.time}]</span>{' '}
                <span
                  style={{
                    color:
                      item.direction === 'IN'
                        ? '#6cc349'
                        : item.direction === 'OUT'
                          ? '#8cb3ff'
                          : '#fff066',
                    fontWeight: 700,
                  }}
                >
                  {DIRECTION_LABELS[item.direction]}
                </span>{' '}
                <span>{item.summary}</span>
              </div>
            ))
          )}
        </div>
      )}
    </div>
  );
}
