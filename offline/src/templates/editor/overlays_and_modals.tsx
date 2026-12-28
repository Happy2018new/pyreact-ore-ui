import React, { useEffect, useMemo, useRef, useState } from 'react';
import {
  EditorActionItem,
  EditorBooleanProperty,
  EditorButton,
  EditorCheckbox,
  EditorDataImage,
  EditorDataPickerModal,
  EditorDivider,
  EditorDropdown,
  EditorHotbar,
  EditorIcon,
  EditorImage,
  EditorKeybindingField,
  EditorModal,
  EditorNumberInput,
  EditorProgressIndicator,
  EditorTagContainer,
  EditorText,
  EditorTextField,
  EditorTextMarkup,
  EditorToast,
  EditorToolRail,
  type EditorKeyModifier,
  type EditorToastLevel,
  type EditorToastNotification,
} from '../../components/editor';
import { ProfanityWarningModal, ProgressSpinnerModal } from '../../components/menus_containers';
import type { T2TemplateRenderContext } from '../types';
import {
  INITIAL_SAVED_PALETTES,
  OFFICIAL_TUTORIAL_STAGES,
  OFFICIAL_UPDATE_CHANGELOG,
  OFFICIAL_WELCOME_GRAPHIC,
  EditorTemplateShell,
  useEditorSound,
} from './shared';

/* ============================================================================
 * 20. editor.overlay.tutorial — Interactive Editor Tutorial Overlay (11 stages)
 * ========================================================================== */

export function EditorOverlayTutorialTemplate({
  ctx,
}: {
  readonly ctx: T2TemplateRenderContext;
}): React.ReactElement {
  const sfx = useEditorSound();
  const initialIdx = useMemo(() => {
    if (!ctx.variant) return 1;
    const hit = OFFICIAL_TUTORIAL_STAGES.findIndex((s) => s.id === ctx.variant);
    return hit >= 0 ? hit : 1;
  }, [ctx.variant]);

  const [stageIdx, setStageIdx] = useState(initialIdx);
  const [confirmExitOpen, setConfirmExitOpen] = useState(false);

  const stage = OFFICIAL_TUTORIAL_STAGES[stageIdx] ?? OFFICIAL_TUTORIAL_STAGES[0];

  return (
    <EditorTemplateShell
      ctx={ctx}
      title="交互式编辑器教程覆盖层 (11 阶段)"
      subtitle={stage.id}
      toolbarExtra={
        <select
          aria-label="切换教程阶段"
          value={stageIdx}
          onChange={(e) => {
            sfx.click();
            setStageIdx(Number(e.target.value));
          }}
          className="ed-tpl-chip"
        >
          {OFFICIAL_TUTORIAL_STAGES.map((s) => (
            <option key={s.id} value={s.stageIndex}>
              {s.stageIndex + 1}/11 · {s.label}
            </option>
          ))}
        </select>
      }
    >
      <div className="ed-tutorial-stage">
        {/* Background Workspace Shell with Spotlight Cutout */}
        <div
          className={[
            'ed-actionbar-full',
            stage.spotlight === 'actionBar' ? 'ed-tutorial-highlight' : undefined,
          ]
            .filter(Boolean)
            .join(' ')}
        >
          <div className="ed-actionbar-tray">
            <EditorActionItem
              item={{
                id: 'tut-fill',
                title: '填充 (Ctrl+F)',
                icon: 'fillIcon',
                selected: stage.spotlight === 'actionBar',
              }}
            />
          </div>
          <div
            className={[
              'ed-actionbar-center',
              stage.spotlight === 'hotbar' ? 'ed-tutorial-highlight' : undefined,
            ]
              .filter(Boolean)
              .join(' ')}
          >
            <EditorHotbar slots={INITIAL_SAVED_PALETTES[0].slots} selectedIndex={0} />
          </div>
          <div className="ed-actionbar-tray">
            <EditorActionItem item={{ id: 'tut-play', title: '测试世界', icon: 'playIcon' }} />
          </div>
        </div>

        <div style={{ display: 'flex', flex: 1, minHeight: 0, position: 'relative' }}>
          <div className={stage.spotlight === 'toolRail' ? 'ed-tutorial-highlight' : undefined}>
            <EditorToolRail
              tools={[
                { id: 'selection', label: '选择工具', icon: 'marqueeIcon' },
                { id: 'brush', label: '画笔工具', icon: 'brushIcon' },
              ]}
              selectedToolId={stage.id.includes('brush') ? 'brush' : 'selection'}
            />
          </div>

          <div
            className={[
              'ed-viewport-stage',
              stage.spotlight === 'viewport' ? 'ed-tutorial-highlight' : undefined,
            ]
              .filter(Boolean)
              .join(' ')}
          >
            <div className="ed-viewport-horizon-grid" />
            <div className="ed-viewport-selection-box">
              <EditorText variant="primaryActive" style={{ fontSize: 'calc(var(--editorFontSize) * 0.76)' }}>
                教程焦点区域：{stage.spotlight}
              </EditorText>
            </div>
          </div>

          {/* Full-screen spotlight dimmer */}
          <div className="ed-tutorial-scrim" />

          {/* Positioned Tutorial Instruction Window (editor:tutorialWindow) */}
          <div className="ed-tutorial-window">
            <div className="ed-modal-card" style={{ width: '100%' }}>
              <div className="ed-modal-title">
                <EditorIcon icon="informationIcon" sizeOverride={1.8} maskColor="var(--hotbarOutline)" />
                <EditorText bold variant="primaryActive" style={{ flex: 1 }}>
                  {stage.title}
                </EditorText>
                <span className="ed-inline-badge">
                  {stage.stageIndex + 1} / {OFFICIAL_TUTORIAL_STAGES.length}
                </span>
              </div>
              <div style={{ padding: '0.9rem', display: 'flex', flexDirection: 'column', gap: '0.9rem' }}>
                <EditorTextMarkup text={stage.body} />
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: '0.5rem', flexWrap: 'wrap' }}>
                  <div style={{ display: 'flex', gap: '0.4rem' }}>
                    <EditorButton
                      height={3.2}
                      variant="destructive"
                      onClick={() => {
                        sfx.click();
                        setConfirmExitOpen(true);
                      }}
                    >
                      退出
                    </EditorButton>
                    {stage.showSkip && (
                      <EditorButton
                        height={3.2}
                        variant="secondary"
                        onClick={() => {
                          sfx.click();
                          setStageIdx((i) => Math.min(OFFICIAL_TUTORIAL_STAGES.length - 1, i + 1));
                        }}
                      >
                        跳过
                      </EditorButton>
                    )}
                  </div>
                  <div style={{ display: 'flex', gap: '0.4rem' }}>
                    <EditorButton
                      height={3.2}
                      disabled={stageIdx <= 0}
                      onClick={() => {
                        sfx.click();
                        setStageIdx((i) => Math.max(0, i - 1));
                      }}
                    >
                      上一步
                    </EditorButton>
                    <EditorButton
                      height={3.2}
                      variant="confirmation"
                      onClick={() => {
                        sfx.click();
                        setStageIdx((i) => (i + 1) % OFFICIAL_TUTORIAL_STAGES.length);
                      }}
                    >
                      {stage.primaryLabel}
                    </EditorButton>
                  </div>
                </div>
              </div>
            </div>
          </div>

          {confirmExitOpen && (
            <div className="ed-remote-overlay">
              <EditorModal
                title="退出教程"
                maxWidth={34}
                onCloseAction={() => setConfirmExitOpen(false)}
                footer={
                  <>
                    <EditorButton onClick={() => setConfirmExitOpen(false)}>取消</EditorButton>
                    <EditorButton
                      variant="destructive"
                      onClick={() => {
                        sfx.drawerClose();
                        setConfirmExitOpen(false);
                        setStageIdx(0);
                      }}
                    >
                      确认
                    </EditorButton>
                  </>
                }
              >
                <EditorText variant="primaryActive">确定要退出教程吗？</EditorText>
              </EditorModal>
            </div>
          )}
        </div>
      </div>
    </EditorTemplateShell>
  );
}

/* ============================================================================
 * 21. editor.overlay.viewport_focus — 3D Viewport Input Capture & Drop Target
 * ========================================================================== */

export function EditorOverlayViewportFocusTemplate({
  ctx,
}: {
  readonly ctx: T2TemplateRenderContext;
}): React.ReactElement {
  const sfx = useEditorSound();
  const stageRef = useRef<HTMLDivElement>(null);
  const [focused, setFocused] = useState(true);
  const [errorFlash, setErrorFlash] = useState(ctx.variant === 'error_flash');
  const [dropActive, setDropActive] = useState(false);
  const [droppedStruct, setDroppedStruct] = useState<string | null>(null);
  const [bounds, setBounds] = useState({ w: 960, h: 480 });
  const [mousePos, setMousePos] = useState({ x: 480, y: 240, wheel: 0 });

  useEffect(() => {
    const el = stageRef.current;
    if (!el) return;
    const update = (): void => {
      const r = el.getBoundingClientRect();
      setBounds({ w: Math.round(r.width), h: Math.round(r.height) });
    };
    update();
    window.addEventListener('resize', update);
    return () => window.removeEventListener('resize', update);
  }, []);

  const triggerErrorFlash = (): void => {
    sfx.reject();
    setErrorFlash(false);
    window.requestAnimationFrame(() => {
      setErrorFlash(true);
      window.setTimeout(() => setErrorFlash(false), 1500);
    });
  };

  return (
    <EditorTemplateShell
      ctx={ctx}
      title="3D 视区输入捕获与结构拖放目标层"
      subtitle="LOCAL_TOOLMODE_VIEWPORT"
      toolbarExtra={
        <div className="ed-tpl-toolbar__group">
          <button type="button" className="ed-tpl-chip ed-tpl-chip--warn" onClick={triggerErrorFlash}>
            触发 1500ms 错误闪烁边框 (editor:logError)
          </button>
          <button
            type="button"
            className={['ed-tpl-chip', focused ? 'ed-tpl-chip--active' : undefined].filter(Boolean).join(' ')}
            onClick={() => {
              sfx.click();
              setFocused((f) => !f);
            }}
          >
            视区焦点：{focused ? '已激活' : '已失焦'}
          </button>
        </div>
      }
    >
      <div style={{ display: 'flex', flex: 1, minHeight: 0 }}>
        {/* Draggable Structure Source Strip */}
        <div
          style={{
            width: '18rem',
            padding: '0.8rem',
            backgroundColor: 'var(--panelBackground)',
            borderRight: '0.2rem solid var(--panelBorder)',
            display: 'flex',
            flexDirection: 'column',
            gap: '0.6rem',
          }}
        >
          <EditorText bold variant="primaryActive">
            可拖放结构源
          </EditorText>
          <EditorText variant="primaryMute" style={{ fontSize: 'calc(var(--editorFontSize) * 0.78)' }}>
            将下方卡片拖入右侧 3D 视区，触发 copyToClipboard + PastePreview
          </EditorText>
          {['mystruct:oak_cottage', 'mystruct:watchtower'].map((id) => (
            <div
              key={id}
              draggable
              onDragStart={(e) => {
                e.dataTransfer.setData('text/plain', id);
                sfx.click();
              }}
              className="ed-structure-card"
            >
              <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                <EditorIcon icon="structureIcon" sizeOverride={1.8} imageState="active" />
                <EditorText bold variant="primaryActive" style={{ fontSize: 'calc(var(--editorFontSize) * 0.8)' }}>
                  {id}
                </EditorText>
              </div>
              <EditorText variant="primaryMute" style={{ fontSize: 'calc(var(--editorFontSize) * 0.72)' }}>
                拖拽至视区放置 →
              </EditorText>
            </div>
          ))}
        </div>

        {/* Viewport Focus Capture Stage */}
        <div
          ref={stageRef}
          tabIndex={0}
          className={[
            'ed-viewport-stage',
            focused ? 'ed-viewport-stage--focused' : undefined,
            dropActive ? 'ed-viewport-stage--drop-active' : undefined,
            errorFlash ? 'ed-viewport-stage--error-flash' : undefined,
          ]
            .filter(Boolean)
            .join(' ')}
          onClick={() => setFocused(true)}
          onMouseMove={(e) => {
            const r = e.currentTarget.getBoundingClientRect();
            setMousePos((p) => ({ ...p, x: Math.round(e.clientX - r.left), y: Math.round(e.clientY - r.top) }));
          }}
          onWheel={(e) => setMousePos((p) => ({ ...p, wheel: p.wheel + (e.deltaY > 0 ? -1 : 1) }))}
          onDragOver={(e) => {
            e.preventDefault();
            setDropActive(true);
          }}
          onDragLeave={() => setDropActive(false)}
          onDrop={(e) => {
            e.preventDefault();
            setDropActive(false);
            const data = e.dataTransfer.getData('text/plain') || 'mystruct:oak_cottage';
            sfx.drawerOpen();
            setDroppedStruct(data);
          }}
        >
          <div className="ed-viewport-horizon-grid" />

          <div className="ed-viewport-hud-pill">
            <EditorText variant="primaryActive" style={{ fontSize: 'calc(var(--editorFontSize) * 0.78)' }}>
              Bounds: {bounds.w}×{bounds.h}px · Pointer: ({mousePos.x}, {mousePos.y}) · ZoomΔ: {mousePos.wheel}
            </EditorText>
          </div>

          <div style={{ margin: 'auto', zIndex: 5, textAlign: 'center', pointerEvents: 'none', padding: '1rem' }}>
            {dropActive ? (
              <div className="ed-panel-frame" style={{ padding: '1.2rem 1.8rem', borderColor: 'var(--hotbarOutline)' }}>
                <EditorText bold variant="confirm">
                  释放以放置结构并切换至 PastePreview 粘贴预览工具
                </EditorText>
              </div>
            ) : droppedStruct ? (
              <div className="ed-panel-frame" style={{ padding: '1rem 1.6rem', borderColor: 'var(--info1)' }}>
                <EditorText bold variant="primaryActive">
                  已接收 TransientStructureData：{droppedStruct}
                </EditorText>
                <EditorText variant="primaryMute" style={{ fontSize: 'calc(var(--editorFontSize) * 0.8)' }}>
                  已调用 copyToClipboard() 并激活 IC.PastePreview 工具
                </EditorText>
              </div>
            ) : (
              <EditorText variant="primaryMute">
                点击聚焦视区 · 移动鼠标/滚轮测试输入捕获 · 或从左侧拖放结构卡片
              </EditorText>
            )}
          </div>
        </div>
      </div>
    </EditorTemplateShell>
  );
}

/* ============================================================================
 * 22. editor.overlay.log_toast — Viewport Log Notification Toast Banner (iV)
 * ========================================================================== */

export function EditorOverlayLogToastTemplate({
  ctx,
}: {
  readonly ctx: T2TemplateRenderContext;
}): React.ReactElement {
  const sfx = useEditorSound();
  const [suppressed, setSuppressed] = useState(false);
  const [exiting, setExiting] = useState(false);
  const [toast, setToast] = useState<EditorToastNotification>({
    logLevel: 'Warning',
    message: '选区体积超过 32,768 个方块，已自动分批处理。',
    subMessage: '5 秒去重窗口 · 3 秒自动淡出 (600ms)',
    count: 2,
  });

  const emitLevel = (level: EditorToastLevel): void => {
    level === 'Error' ? sfx.reject() : level === 'Warning' ? sfx.alert() : sfx.click();
    setExiting(false);
    const messages: Record<EditorToastLevel, string> = {
      Info: '已将结构橡木小屋复制到剪贴板。',
      Warning: '选区体积超过 32,768 个方块，已自动分批处理。',
      Error: '脚本扩展初始化失败：找不到行为包入口脚本。',
      Debug: 'EditorLogging 队列通知分发成功 (notificationsEnabled=true)。',
    };
    setToast((prev) =>
      prev.logLevel === level && prev.message === messages[level]
        ? { ...prev, count: (prev.count ?? 1) + 1 }
        : { logLevel: level, message: messages[level], subMessage: '来自 vanilla.editorLogging', count: 1 },
    );
  };

  return (
    <EditorTemplateShell
      ctx={ctx}
      title="视区日志通知横幅浮层"
      subtitle="overlay:log-toast"
      compact
      toolbarExtra={
        <div className="ed-tpl-toolbar__group">
          {(['Info', 'Warning', 'Error', 'Debug'] as const).map((lvl) => (
            <button key={lvl} type="button" className="ed-tpl-chip" onClick={() => emitLevel(lvl)}>
              推送 {lvl}
            </button>
          ))}
          <button
            type="button"
            className={['ed-tpl-chip', exiting ? 'ed-tpl-chip--warn' : undefined].filter(Boolean).join(' ')}
            onClick={() => setExiting((e) => !e)}
          >
            {exiting ? '恢复显示' : '模拟 600ms 淡出'}
          </button>
          <button
            type="button"
            className={['ed-tpl-chip', suppressed ? 'ed-tpl-chip--accent' : undefined].filter(Boolean).join(' ')}
            onClick={() => setSuppressed((s) => !s)}
          >
            {suppressed ? '日志面板已展开（抑制通知）' : '日志面板已折叠（显示通知）'}
          </button>
        </div>
      }
    >
      <div className="ed-viewport-stage" style={{ justifyContent: 'center', alignItems: 'center', padding: '2rem' }}>
        <div className="ed-viewport-horizon-grid" />

        {suppressed ? (
          <div className="ed-panel-frame" style={{ maxWidth: '42rem', padding: '1.2rem', zIndex: 6, textAlign: 'center' }}>
            <EditorText bold variant="primaryActive">
              视区日志通知已抑制 (notificationsEnabled = false)
            </EditorText>
            <EditorText variant="primaryMute" style={{ marginTop: '0.4rem' }}>
              当底部日志面板处于打开且展开状态时，视区浮动 Toast 自动静默。
            </EditorText>
          </div>
        ) : (
          <div style={{ position: 'absolute', bottom: '2.2rem', left: '50%', transform: 'translateX(-50%)', zIndex: 8 }}>
            <EditorToast toastNotification={toast} exiting={exiting} />
          </div>
        )}
      </div>
    </EditorTemplateShell>
  );
}

/* ============================================================================
 * 23. editor.overlay.annotations_erase_marquee — Erase Selection Marquee (sZ)
 * ========================================================================== */

const SAMPLE_ANNOTATIONS = [
  { id: 'a1', label: '待修复屋顶漏洞', x: 32, y: 36 },
  { id: 'a2', label: '村口路灯草图', x: 54, y: 52 },
  { id: 'a3', label: '试玩评论：宝箱位置', x: 68, y: 30 },
  { id: 'a4', label: '城门红石备注', x: 78, y: 70 },
] as const;

export function EditorOverlayAnnotationsEraseMarqueeTemplate({
  ctx,
}: {
  readonly ctx: T2TemplateRenderContext;
}): React.ReactElement {
  const sfx = useEditorSound();
  const stageRef = useRef<HTMLDivElement>(null);
  const [drag, setDrag] = useState<{ x1: number; y1: number; x2: number; y2: number }>({
    x1: 24,
    y1: 22,
    x2: 64,
    y2: 64,
  });
  const [isDragging, setIsDragging] = useState(false);

  const left = Math.min(drag.x1, drag.x2);
  const top = Math.min(drag.y1, drag.y2);
  const width = Math.abs(drag.x2 - drag.x1);
  const height = Math.abs(drag.y2 - drag.y1);
  const rawDx = Math.round(drag.x2 - drag.x1);
  const rawDy = Math.round(drag.y2 - drag.y1);

  const hitIds = SAMPLE_ANNOTATIONS.filter(
    (a) => a.x >= left && a.x <= left + width && a.y >= top && a.y <= top + height,
  ).map((a) => a.id);

  return (
    <EditorTemplateShell
      ctx={ctx}
      title="注释擦除框选遮罩浮层"
      subtitle="editor.annotations.eraseSelectionQuery"
      compact
      toolbarExtra={
        <span className="ed-inline-badge">
          x={Math.round(left)}% y={Math.round(top)}% |w|={Math.round(width)}% |h|={Math.round(height)}% (Δ={rawDx},{rawDy}) · 命中 {hitIds.length} 项
        </span>
      }
    >
      <div
        ref={stageRef}
        className="ed-viewport-stage"
        style={{ cursor: 'crosshair', userSelect: 'none' }}
        onPointerDown={(e) => {
          if (!stageRef.current) return;
          sfx.click();
          const b = stageRef.current.getBoundingClientRect();
          const px = ((e.clientX - b.left) / Math.max(1, b.width)) * 100;
          const py = ((e.clientY - b.top) / Math.max(1, b.height)) * 100;
          setDrag({ x1: px, y1: py, x2: px, y2: py });
          setIsDragging(true);
        }}
        onPointerMove={(e) => {
          if (!isDragging || !stageRef.current) return;
          const b = stageRef.current.getBoundingClientRect();
          const px = Math.max(0, Math.min(100, ((e.clientX - b.left) / Math.max(1, b.width)) * 100));
          const py = Math.max(0, Math.min(100, ((e.clientY - b.top) / Math.max(1, b.height)) * 100));
          setDrag((d) => ({ ...d, x2: px, y2: py }));
        }}
        onPointerUp={() => setIsDragging(false)}
        onPointerLeave={() => setIsDragging(false)}
      >
        <div className="ed-viewport-horizon-grid" />
        <div className="ed-viewport-hud-pill">
          <EditorText variant="primaryDefault" style={{ fontSize: 'calc(var(--editorFontSize) * 0.78)' }}>
            在视区中任意方向拖动（支持负象限反向框选）以框选要擦除的注释
          </EditorText>
        </div>

        {SAMPLE_ANNOTATIONS.map((a) => {
          const hit = hitIds.includes(a.id);
          return (
            <div
              key={a.id}
              className={['ed-annotation-pin', hit ? 'ed-annotation-pin--hit' : undefined].filter(Boolean).join(' ')}
              style={{ left: `${a.x}%`, top: `${a.y}%` }}
            >
              <EditorIcon icon="editIcon" sizeOverride={1.3} imageState="active" />
              <span>{a.label}</span>
            </div>
          );
        })}

        <div
          className="ed-erase-marquee"
          style={{
            left: `${left}%`,
            top: `${top}%`,
            width: `${width}%`,
            height: `${height}%`,
          }}
        />
      </div>
    </EditorTemplateShell>
  );
}

/* ============================================================================
 * 24. editor.modal.session_start — Editor Session Initializing Modal (MB / DB)
 * ========================================================================== */

export function EditorModalSessionStartTemplate({
  ctx,
}: {
  readonly ctx: T2TemplateRenderContext;
}): React.ReactElement {
  const sfx = useEditorSound();
  const [isStarted, setIsStarted] = useState(ctx.variant === 'started');

  return (
    <EditorTemplateShell
      ctx={ctx}
      title="编辑器会话初始化模态框"
      subtitle="editor.sessionStateQuery"
      compact
      toolbarExtra={
        <button
          type="button"
          className={['ed-tpl-chip', isStarted ? 'ed-tpl-chip--active' : 'ed-tpl-chip--accent'].join(' ')}
          onClick={() => {
            sfx.click();
            setIsStarted((v) => !v);
          }}
        >
          isStarted = {String(isStarted)}
        </button>
      }
    >
      <div className="ed-modal-scrim">
        {isStarted ? (
          <div className="ed-panel-frame" style={{ maxWidth: '40rem', padding: '1.6rem', alignItems: 'center', gap: '0.8rem' }}>
            <EditorIcon icon="checkmarkIcon" sizeOverride={3} maskColor="var(--confirm1)" />
            <EditorText bold variant="primaryActive">
              会话已启动 (isStarted = true)
            </EditorText>
            <EditorText variant="primaryMute" align="center">
              初始化模态框已自动卸载，工作区现已响应交互。
            </EditorText>
            <EditorButton onClick={() => setIsStarted(false)}>重新模拟阻塞初始化</EditorButton>
          </div>
        ) : (
          <EditorModal
            title="正在加载编辑器"
            maxWidth={36}
            showCloseButton={false}
            stopClosingOnEscape
            titleAlignment="center"
          >
            <EditorProgressIndicator
              variant="Spinner"
              title="正在初始化编辑器脚本运行时与世界区块..."
            />
          </EditorModal>
        )}
      </div>
    </EditorTemplateShell>
  );
}

/* ============================================================================
 * 25. editor.modal.keyboard_settings — Keyboard Settings & Conflict Popup (FK / sK)
 * ========================================================================== */

interface KbRow {
  readonly id: string;
  readonly context: string;
  readonly action: string;
  readonly keyCode: string;
  readonly modifier: EditorKeyModifier;
  readonly exclusive: boolean;
  readonly defaultKey: string;
  readonly defaultMod: EditorKeyModifier;
}

const INITIAL_KB_ROWS: readonly KbRow[] = [
  { id: 'kb-1', context: 'project', action: '切换工具 / 十字准线模式', keyCode: 'Tab', modifier: 'Control', exclusive: false, defaultKey: 'Tab', defaultMod: 'Control' },
  { id: 'kb-2', context: 'project', action: '打开斜杠命令控制台', keyCode: '/', modifier: 'None', exclusive: true, defaultKey: '/', defaultMod: 'None' },
  { id: 'kb-3', context: 'toolMode', action: '撤销操作', keyCode: 'Z', modifier: 'Control', exclusive: false, defaultKey: 'Z', defaultMod: 'Control' },
  { id: 'kb-4', context: 'toolMode', action: '重做操作', keyCode: 'Y', modifier: 'Control', exclusive: false, defaultKey: 'Y', defaultMod: 'Control' },
  { id: 'kb-5', context: 'viewport', action: '向前移动', keyCode: 'W', modifier: 'None', exclusive: false, defaultKey: 'W', defaultMod: 'None' },
  { id: 'kb-6', context: 'viewport', action: '向上飞行', keyCode: 'E', modifier: 'None', exclusive: false, defaultKey: 'E', defaultMod: 'None' },
  { id: 'kb-7', context: 'selection', action: '激活选择工具', keyCode: 'S', modifier: 'Control', exclusive: false, defaultKey: 'S', defaultMod: 'Control' },
  { id: 'kb-8', context: 'selection', action: '填充当前选区', keyCode: 'F', modifier: 'Control', exclusive: false, defaultKey: 'F', defaultMod: 'Control' },
  { id: 'kb-9', context: 'brush', action: '激活画笔工具', keyCode: 'B', modifier: 'Control', exclusive: false, defaultKey: 'B', defaultMod: 'Control' },
];

type ConflictPopupKind = 'conflict' | 'reset' | 'restoreAll' | 'unsaved' | null;

export function EditorModalKeyboardSettingsTemplate({
  ctx,
}: {
  readonly ctx: T2TemplateRenderContext;
}): React.ReactElement {
  const sfx = useEditorSound();
  const [contextId, setContextId] = useState('project');
  const [rows, setRows] = useState<readonly KbRow[]>(INITIAL_KB_ROWS);
  const [popupKind, setPopupKind] = useState<ConflictPopupKind>(
    ctx.variant === 'conflict' ? 'conflict' : null,
  );
  const [dirty, setDirty] = useState(ctx.variant === 'conflict');

  const contexts = [
    { id: 'project', label: '项目 (global.editor)', desc: '十字准线模式和工具模式的全局上下文' },
    { id: 'toolMode', label: '工具模式 (global.toolMode)', desc: '工具模式的全局上下文' },
    { id: 'viewport', label: '视区 (local.toolMode.viewport)', desc: '视区处于焦点时的输入上下文' },
    { id: 'selection', label: '模态工具：选择工具', desc: '选择工具专属快捷键' },
    { id: 'brush', label: '模态工具：画笔工具', desc: '画笔工具专属快捷键' },
  ] as const;

  const visibleRows = rows.filter((r) => r.context === contextId);
  const activeCtxObj = contexts.find((c) => c.id === contextId) ?? contexts[0];

  const findConflict = (row: KbRow): KbRow | undefined =>
    rows.find(
      (other) =>
        other.id !== row.id &&
        other.keyCode !== '' &&
        other.keyCode === row.keyCode &&
        other.modifier === row.modifier,
    );

  return (
    <EditorTemplateShell
      ctx={ctx}
      title="键盘设置与快捷键冲突解决弹窗"
      subtitle="modal:keyboard-settings (75vw)"
      toolbarExtra={
        <div className="ed-tpl-toolbar__group">
          <button
            type="button"
            className="ed-tpl-chip ed-tpl-chip--warn"
            onClick={() => {
              sfx.alert();
              setPopupKind('conflict');
            }}
          >
            预览冲突弹窗
          </button>
          <button
            type="button"
            className="ed-tpl-chip"
            onClick={() => {
              sfx.click();
              setPopupKind('unsaved');
            }}
          >
            预览未保存弹窗
          </button>
        </div>
      }
    >
      <div className="ed-modal-scrim">
        <div style={{ position: 'relative', maxWidth: '100%' }}>
          <EditorModal
            title="键盘设置"
            variant="overlay"
            maxWidth={74}
            onCloseAction={() => {
              if (dirty) {
                sfx.alert();
                setPopupKind('unsaved');
              } else {
                sfx.click();
              }
            }}
            footer={
              <>
                <EditorButton
                  onClick={() => {
                    sfx.click();
                    setPopupKind('reset');
                  }}
                >
                  重置
                </EditorButton>
                <EditorButton
                  onClick={() => {
                    sfx.click();
                    setPopupKind('restoreAll');
                  }}
                >
                  恢复所有默认设置
                </EditorButton>
                <EditorButton
                  variant="confirmation"
                  onClick={() => {
                    sfx.click();
                    setDirty(false);
                  }}
                >
                  保存全部
                </EditorButton>
              </>
            }
          >
            <div className="ed-kb-modal-body" style={ctx.narrow ? { flexDirection: 'column' } : undefined}>
              <div className="ed-kb-sidebar" style={ctx.narrow ? { width: '100%', borderRight: 'none', borderBottom: '0.2rem solid var(--panelBorder)', paddingBottom: '0.6rem' } : undefined}>
                <EditorText variant="primaryMute" style={{ fontSize: 'calc(var(--editorFontSize) * 0.78)' }}>
                  核心内容 / 模态工具上下文
                </EditorText>
                {contexts.map((c) => (
                  <EditorButton
                    key={c.id}
                    height={3.2}
                    variant={contextId === c.id ? 'secondary' : 'primary'}
                    style={{ justifyContent: 'flex-start', width: '100%' }}
                    onClick={() => {
                      sfx.click();
                      setContextId(c.id);
                    }}
                  >
                    {c.label}
                  </EditorButton>
                ))}
              </div>

              <div className="ed-kb-list">
                <EditorText bold variant="primaryActive">
                  {activeCtxObj.label}
                </EditorText>
                <EditorText variant="primaryMute" style={{ fontSize: 'calc(var(--editorFontSize) * 0.8)' }}>
                  {activeCtxObj.desc} · 单击按键框并按下新组合键即可录制绑定。
                </EditorText>
                <EditorDivider />
                {visibleRows.map((row) => {
                  const conflict = findConflict(row);
                  return (
                    <EditorKeybindingField
                      key={row.id}
                      title={row.action}
                      keyCode={row.keyCode}
                      modifier={row.modifier}
                      exclusive={row.exclusive}
                      status={conflict ? 'error' : dirty ? 'confirm' : 'idle'}
                      statusMessage={
                        conflict
                          ? `与「${conflict.action}」存在按键冲突！`
                          : undefined
                      }
                      onBindingChanged={(next) => {
                        sfx.click();
                        setDirty(true);
                        const updated = rows.map((r) =>
                          r.id === row.id ? { ...r, ...next } : r,
                        );
                        setRows(updated);
                        const hit = updated.find(
                          (o) =>
                            o.id !== row.id &&
                            next.keyCode !== '' &&
                            o.keyCode === next.keyCode &&
                            o.modifier === next.modifier,
                        );
                        if (hit) {
                          sfx.alert();
                          setPopupKind('conflict');
                        }
                      }}
                    />
                  );
                })}
              </div>
            </div>
          </EditorModal>

          {/* Embedded Conflict / Reset / Restore / Unsaved Popup (sK / iK) */}
          {popupKind && (
            <div className="ed-remote-overlay">
              <EditorModal
                title={
                  popupKind === 'conflict'
                    ? '按键绑定冲突 (EditorConflictMessagesPopup)'
                    : popupKind === 'reset'
                      ? '重置更改？'
                      : popupKind === 'restoreAll'
                        ? '全部恢复为默认？'
                        : '未保存的更改'
                }
                maxWidth={46}
                onCloseAction={() => setPopupKind(null)}
                footer={
                  popupKind === 'conflict' ? (
                    <>
                      <EditorButton onClick={() => setPopupKind(null)}>取消</EditorButton>
                      <EditorButton
                        variant="secondary"
                        onClick={() => {
                          sfx.click();
                          setContextId('toolMode');
                          setPopupKind(null);
                        }}
                      >
                        确认并转到冲突
                      </EditorButton>
                      <EditorButton
                        variant="confirmation"
                        onClick={() => {
                          sfx.click();
                          setPopupKind(null);
                        }}
                      >
                        确认并清除冲突
                      </EditorButton>
                    </>
                  ) : popupKind === 'unsaved' ? (
                    <>
                      <EditorButton onClick={() => setPopupKind(null)}>取消</EditorButton>
                      <EditorButton
                        variant="destructive"
                        onClick={() => {
                          sfx.click();
                          setRows(INITIAL_KB_ROWS);
                          setDirty(false);
                          setPopupKind(null);
                        }}
                      >
                        撤销更改并关闭
                      </EditorButton>
                      <EditorButton
                        variant="confirmation"
                        onClick={() => {
                          sfx.click();
                          setDirty(false);
                          setPopupKind(null);
                        }}
                      >
                        全部保存并关闭
                      </EditorButton>
                    </>
                  ) : (
                    <>
                      <EditorButton onClick={() => setPopupKind(null)}>取消</EditorButton>
                      <EditorButton
                        variant="confirmation"
                        onClick={() => {
                          sfx.click();
                          setRows(INITIAL_KB_ROWS);
                          setDirty(false);
                          setPopupKind(null);
                        }}
                      >
                        {popupKind === 'reset' ? '重置' : '全部恢复为默认'}
                      </EditorButton>
                    </>
                  )
                }
              >
                <EditorText variant="primaryActive">
                  {popupKind === 'conflict'
                    ? 'Ctrl+Z 已在使用中，如果确认，将从「工具模式 > 撤销操作」中移除。'
                    : popupKind === 'reset'
                      ? '你即将把此部分的键盘设置更改重置为上次保存的更改。是否要继续？'
                      : popupKind === 'restoreAll'
                        ? '你即将把所有键盘设置恢复为默认设置。是否要继续？'
                        : '你有未保存的更改。你可以选择“全部保存并关闭”或“撤销更改并关闭”，也可选择“取消”以继续修改。'}
                </EditorText>
              </EditorModal>
            </div>
          )}
        </div>
      </div>
    </EditorTemplateShell>
  );
}

/* ============================================================================
 * 26. editor.modal.data_picker — Data / Block Picker Modal (Name & Color Search)
 * ========================================================================== */

export function EditorModalDataPickerTemplate({
  ctx,
}: {
  readonly ctx: T2TemplateRenderContext;
}): React.ReactElement {
  const sfx = useEditorSound();
  const [currentBlock] = useState('minecraft:grass_block');
  const [pickedBlock, setPickedBlock] = useState('minecraft:oak_planks');
  const [status, setStatus] = useState('中键取色器可采样 3D 视区光标下的方块 (cS.getCursorBlockName())');

  return (
    <EditorTemplateShell
      ctx={ctx}
      title="数据 / 方块选取器模态框 (名称与颜色搜索)"
      subtitle="EditorUI:DataPickerModal (50rem)"
      toolbarExtra={
        <button
          type="button"
          className="ed-tpl-chip ed-tpl-chip--accent"
          onClick={() => {
            sfx.click();
            setPickedBlock('minecraft:diamond_block');
            setStatus('已通过鼠标中键取色器采样光标下方块：minecraft:diamond_block');
          }}
        >
          模拟中键取色器采样
        </button>
      }
    >
      <div className="ed-modal-scrim">
        <EditorModal
          title="方块选取器"
          maxWidth={50}
          showViewportRect
          footer={
            <>
              <div style={{ display: 'flex', alignItems: 'center', gap: '0.6rem', marginRight: 'auto' }}>
                <EditorDataImage value={currentBlock} type="Block" size={2.8} hasBorder />
                <EditorText variant="primaryMute" style={{ fontSize: 'calc(var(--editorFontSize) * 0.8)' }}>
                  当前 → 新建
                </EditorText>
                <EditorDataImage value={pickedBlock} type="Block" size={2.8} hasBorder />
              </div>
              <EditorButton onClick={() => { sfx.click(); setStatus('已取消选取'); }}>
                取消
              </EditorButton>
              <EditorButton
                variant="confirmation"
                onClick={() => {
                  sfx.click();
                  setStatus(`已确认选择方块：${pickedBlock}`);
                }}
              >
                确认
              </EditorButton>
            </>
          }
        >
          <EditorDataPickerModal
            dataType="Block"
            selectedId={pickedBlock}
            initialViewMode={ctx.variant === 'color' ? 'Color' : 'Name'}
            onDataPicked={(id) => {
              sfx.click();
              setPickedBlock(id);
              setStatus(`预选方块：${id}`);
            }}
            onMakeList={() => {
              sfx.click();
              setStatus('已触发「制作列表」回调，将当前简单槽位转换为加权概率方块列表');
            }}
          />
          <EditorText variant="primaryMute" style={{ fontSize: 'calc(var(--editorFontSize) * 0.8)' }}>
            {status}
          </EditorText>
        </EditorModal>
      </div>
    </EditorTemplateShell>
  );
}

/* ============================================================================
 * 27. editor.modal.custom_script_dialog — Script-Driven Custom Modal Dialog Host
 * ========================================================================== */

type ScriptDialogPreset = 'export' | 'playtest' | 'realms' | 'custom';

export function EditorModalCustomScriptDialogTemplate({
  ctx,
}: {
  readonly ctx: T2TemplateRenderContext;
}): React.ReactElement {
  const sfx = useEditorSound();
  const [preset, setPreset] = useState<ScriptDialogPreset>('export');
  const [canDismiss, setCanDismiss] = useState(true);
  const [worldName, setWorldName] = useState('My_Bedrock_Adventure');
  const [gameMode, setGameMode] = useState('adventure');
  const [includePacks, setIncludePacks] = useState(true);
  const [responseLog, setResponseLog] = useState('等待脚本弹窗响应 (yC.ModalDialogResponse)...');

  const meta: Record<ScriptDialogPreset, { title: string; confirm: string; width: number }> = {
    export: { title: '导出项目为可玩世界', confirm: '开始导出', width: 50 },
    playtest: { title: '测试世界 (试玩配置)', confirm: '启动试玩', width: 48 },
    realms: { title: '上传并发布至 Realms', confirm: '上传到 Realms', width: 50 },
    custom: { title: '自定义扩展脚本弹窗 (Gy.Custom)', confirm: '执行脚本动作', width: 46 },
  };

  const current = meta[preset];

  return (
    <EditorTemplateShell
      ctx={ctx}
      title="脚本驱动自定义模态弹窗宿主 (Gy.Custom)"
      subtitle="uC.ModalDialog + uC.ModalControl"
      toolbarExtra={
        <div className="ed-tpl-toolbar__group">
          {([
            ['export', '导出世界'],
            ['playtest', '测试世界'],
            ['realms', 'Realms 发布'],
            ['custom', '扩展弹窗'],
          ] as const).map(([key, label]) => (
            <button
              key={key}
              type="button"
              className={['ed-tpl-chip', preset === key ? 'ed-tpl-chip--accent' : undefined].filter(Boolean).join(' ')}
              onClick={() => {
                sfx.click();
                setPreset(key);
              }}
            >
              {label}
            </button>
          ))}
          <button
            type="button"
            className={['ed-tpl-chip', canDismiss ? 'ed-tpl-chip--active' : 'ed-tpl-chip--warn'].join(' ')}
            onClick={() => setCanDismiss((v) => !v)}
          >
            canUserDismiss = {String(canDismiss)}
          </button>
        </div>
      }
    >
      <div className="ed-modal-scrim">
        <EditorModal
          title={current.title}
          maxWidth={current.width}
          showCloseButton={canDismiss}
          stopClosingOnEscape={!canDismiss}
          onCloseAction={() => {
            sfx.drawerClose();
            setResponseLog('已派发 yC.DismissModalDialog → OC.ClientUXEvents');
          }}
          footer={
            <>
              <EditorButton
                disabled={!canDismiss}
                onClick={() => {
                  sfx.click();
                  setResponseLog(`已取消「${current.title}」(yC.DismissModalDialog)`);
                }}
              >
                取消
              </EditorButton>
              <EditorButton
                variant="confirmation"
                onClick={() => {
                  sfx.click();
                  setResponseLog(`已提交 yC.ModalDialogResponse: { preset: "${preset}", worldName: "${worldName}" }`);
                }}
              >
                {current.confirm}
              </EditorButton>
            </>
          }
        >
          <EditorTextField title="目标世界 / 模板名称" value={worldName} onChange={setWorldName} />
          <EditorDropdown
            title="默认游戏模式"
            value={gameMode}
            options={[
              { value: 'survival', label: '生存模式 (Survival)' },
              { value: 'creative', label: '创造模式 (Creative)' },
              { value: 'adventure', label: '冒险模式 (Adventure)' },
            ]}
            onChange={setGameMode}
          />
          <EditorBooleanProperty
            title="打包附加资源包与行为包"
            variant="ToggleSwitch"
            value={includePacks}
            onChange={setIncludePacks}
          />
          {preset === 'playtest' && (
            <EditorNumberInput title="试玩模拟距离 (区块)" value={6} min={4} max={12} isInteger />
          )}
          <EditorDivider />
          <EditorText variant="primaryMute" style={{ fontSize: 'calc(var(--editorFontSize) * 0.8)' }}>
            事件总线：{responseLog}
          </EditorText>
        </EditorModal>
      </div>
    </EditorTemplateShell>
  );
}

/* ============================================================================
 * 28. editor.modal.update_info — What's New / Editor Update Info Modal (FX / UX)
 * ========================================================================== */

export function EditorModalUpdateInfoTemplate({
  ctx,
}: {
  readonly ctx: T2TemplateRenderContext;
}): React.ReactElement {
  const sfx = useEditorSound();
  const [clearHighlights, setClearHighlights] = useState(false);
  const [dismissed, setDismissed] = useState(false);

  return (
    <EditorTemplateShell
      ctx={ctx}
      title="新增内容 / 编辑器更新信息模态框"
      subtitle="EditorUpdateInfo (1.26.71)"
      compact
    >
      <div className="ed-modal-scrim">
        {dismissed ? (
          <div className="ed-panel-frame" style={{ maxWidth: '40rem', padding: '1.4rem', alignItems: 'center', gap: '0.7rem' }}>
            <EditorText bold variant="primaryActive">
              已记录版本号至 Editor.UpdateModal.Data = 1.26.71
            </EditorText>
            <EditorText variant="primaryMute">
              {clearHighlights
                ? '已触发 clearAllBadges() 并上报 EditorClearedContentBadges 遥测。'
                : '保留了面板上的新内容高亮标记。'}
            </EditorText>
            <EditorButton onClick={() => setDismissed(false)}>重新打开新增内容模态框</EditorButton>
          </div>
        ) : (
          <EditorModal
            title="新增内容"
            maxWidth={48}
            onCloseAction={() => {
              sfx.click();
              setDismissed(true);
            }}
            footer={
              <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', width: '100%', gap: '1rem', flexWrap: 'wrap' }}>
                <EditorButton
                  variant="secondary"
                  onClick={() => {
                    sfx.click();
                    setDismissed(true);
                  }}
                >
                  取消
                </EditorButton>
                <EditorCheckbox
                  title="清除内容标记"
                  value={clearHighlights}
                  size={2.2}
                  onChange={(v) => {
                    sfx.click();
                    setClearHighlights(v);
                  }}
                />
              </div>
            }
          >
            <div style={{ display: 'flex', justifyContent: 'center' }}>
              <EditorImage src={OFFICIAL_WELCOME_GRAPHIC} width={32} height={16} filtering="linear" />
            </div>
            <EditorText bold variant="primaryActive">
              以下是本次更新的新增内容：
            </EditorText>
            <div style={{ display: 'flex', flexDirection: 'column', gap: '0.6rem', maxHeight: '16rem', overflowY: 'auto' }}>
              {OFFICIAL_UPDATE_CHANGELOG.map((item) => (
                <div
                  key={item.key}
                  style={{
                    padding: '0.55rem 0.7rem',
                    backgroundColor: 'var(--primaryBackground3)',
                    border: '0.1rem solid var(--panelBorder)',
                  }}
                >
                  <EditorText bold variant="primaryActive" style={{ fontSize: 'calc(var(--editorFontSize) * 0.86)' }}>
                    • {item.title}
                  </EditorText>
                  <EditorText variant="primaryDefault" style={{ fontSize: 'calc(var(--editorFontSize) * 0.82)', marginTop: '0.2rem' }}>
                    {item.text}
                  </EditorText>
                </div>
              ))}
            </div>
          </EditorModal>
        )}
      </div>
    </EditorTemplateShell>
  );
}

/* ============================================================================
 * 29. editor.modal.block_palette_operation — Save-As / Rename Palette Modal (OV)
 * ========================================================================== */

export function EditorModalBlockPaletteOperationTemplate({
  ctx,
}: {
  readonly ctx: T2TemplateRenderContext;
}): React.ReactElement {
  const sfx = useEditorSound();
  const [mode, setMode] = useState<'saveAsNew' | 'renameHotbar'>(
    ctx.variant === 'renameHotbar' ? 'renameHotbar' : 'saveAsNew',
  );
  const [name, setName] = useState(mode === 'saveAsNew' ? '我的新快捷栏...' : '默认方块调色板');
  const [result, setResult] = useState<string | null>(null);

  const trimmed = name.trim();
  const hasError = trimmed.length === 0;

  return (
    <EditorTemplateShell
      ctx={ctx}
      title="方块调色板另存为 / 重命名模态框"
      subtitle={`xV.${mode}`}
      compact
      toolbarExtra={
        <div className="ed-tpl-toolbar__group">
          <button
            type="button"
            className={['ed-tpl-chip', mode === 'saveAsNew' ? 'ed-tpl-chip--accent' : undefined].filter(Boolean).join(' ')}
            onClick={() => {
              sfx.click();
              setMode('saveAsNew');
              setName('我的新快捷栏...');
            }}
          >
            另存为新快捷栏 (saveAsNew)
          </button>
          <button
            type="button"
            className={['ed-tpl-chip', mode === 'renameHotbar' ? 'ed-tpl-chip--accent' : undefined].filter(Boolean).join(' ')}
            onClick={() => {
              sfx.click();
              setMode('renameHotbar');
              setName('自然地形混合');
            }}
          >
            重命名快捷栏 (renameHotbar)
          </button>
        </div>
      }
    >
      <div className="ed-modal-scrim">
        <EditorModal
          title={mode === 'saveAsNew' ? '新快捷栏名称' : '重命名快捷栏'}
          maxWidth={40}
          footer={
            <>
              <EditorButton onClick={() => { sfx.click(); setResult('已取消操作'); }}>
                取消
              </EditorButton>
              <EditorButton
                variant="confirmation"
                disabled={hasError}
                onClick={() => {
                  sfx.click();
                  setResult(
                    mode === 'saveAsNew'
                      ? `已另存为新的快捷栏「${trimmed}」`
                      : `已将快捷栏重命名为「${trimmed}」`,
                  );
                }}
              >
                确认
              </EditorButton>
            </>
          }
        >
          <EditorTextField
            title="快捷栏名称"
            value={name}
            placeholder="我的新快捷栏..."
            hasClearButton
            hasError={hasError}
            description={hasError ? '快捷栏名称不能为空。' : undefined}
            onChange={setName}
          />
          {result && (
            <EditorText variant="confirm" style={{ fontSize: 'calc(var(--editorFontSize) * 0.84)' }}>
              {result}
            </EditorText>
          )}
        </EditorModal>
      </div>
    </EditorTemplateShell>
  );
}

/* ============================================================================
 * 30. editor.modal.structure_delete — Structure Delete Confirmation Modal (kY)
 * ========================================================================== */

type StructureDeleteVariant = 'Single' | 'Multiple' | 'ReadOnly';

export function EditorModalStructureDeleteTemplate({
  ctx,
}: {
  readonly ctx: T2TemplateRenderContext;
}): React.ReactElement {
  const sfx = useEditorSound();
  const [variant, setVariant] = useState<StructureDeleteVariant>(() => {
    if (ctx.variant === 'Multiple') return 'Multiple';
    if (ctx.variant === 'ReadOnly') return 'ReadOnly';
    return 'Single';
  });
  const [mixedReadOnly, setMixedReadOnly] = useState(true);
  const [feedback, setFeedback] = useState<string | null>(null);

  return (
    <EditorTemplateShell
      ctx={ctx}
      title="结构删除确认模态框 (3 变体)"
      subtitle={`_Y.${variant}`}
      compact
      toolbarExtra={
        <div className="ed-tpl-toolbar__group">
          {([
            ['Single', '单个删除 (Single)'],
            ['Multiple', '批量删除 (Multiple)'],
            ['ReadOnly', '仅只读 (ReadOnly)'],
          ] as const).map(([key, label]) => (
            <button
              key={key}
              type="button"
              className={['ed-tpl-chip', variant === key ? 'ed-tpl-chip--accent' : undefined].filter(Boolean).join(' ')}
              onClick={() => {
                sfx.click();
                setVariant(key);
                setFeedback(null);
              }}
            >
              {label}
            </button>
          ))}
          {variant === 'Multiple' && (
            <button
              type="button"
              className={['ed-tpl-chip', mixedReadOnly ? 'ed-tpl-chip--active' : undefined].filter(Boolean).join(' ')}
              onClick={() => setMixedReadOnly((v) => !v)}
            >
              含混合只读提示
            </button>
          )}
        </div>
      }
    >
      <div className="ed-modal-scrim">
        <EditorModal
          title="删除结构？"
          maxWidth={44}
          footer={
            variant === 'ReadOnly' ? (
              <EditorButton
                variant="primary"
                onClick={() => {
                  sfx.click();
                  setFeedback('已确认只读结构提示。');
                }}
              >
                确定
              </EditorButton>
            ) : (
              <>
                <EditorButton onClick={() => { sfx.click(); setFeedback('已取消删除操作。'); }}>
                  取消
                </EditorButton>
                <EditorButton
                  variant="destructive"
                  onClick={() => {
                    sfx.reject();
                    setFeedback(
                      variant === 'Single'
                        ? '已永久删除结构「橡木小屋」。'
                        : '已批量删除 3 个项目结构。',
                    );
                  }}
                >
                  立即删除
                </EditorButton>
              </>
            )
          }
        >
          <EditorText variant="primaryActive">
            {variant === 'Single'
              ? '是否确定要删除“橡木小屋”？'
              : variant === 'Multiple'
                ? '是否确定要删除 3 个结构？'
                : '所选结构全部来自已导入的资源包（只读），无法直接删除。'}
          </EditorText>
          {variant !== 'ReadOnly' && (
            <EditorText variant="cancel" style={{ fontSize: 'calc(var(--editorFontSize) * 0.85)' }}>
              此操作无法撤消。
            </EditorText>
          )}
          {(variant === 'ReadOnly' || (variant === 'Multiple' && mixedReadOnly)) && (
            <EditorText variant="primaryMute" style={{ fontSize: 'calc(var(--editorFontSize) * 0.82)' }}>
              注意：已导入包的结构无法删除（移除导入包即可将其从你的结构列表中移除）。
            </EditorText>
          )}
          {feedback && <EditorText variant="confirm">{feedback}</EditorText>}
        </EditorModal>
      </div>
    </EditorTemplateShell>
  );
}

/* ============================================================================
 * 31. editor.modal.structure_update_from_clipboard — Update from Clipboard (IY)
 * ========================================================================== */

export function EditorModalStructureUpdateFromClipboardTemplate({
  ctx,
}: {
  readonly ctx: T2TemplateRenderContext;
}): React.ReactElement {
  const sfx = useEditorSound();
  const [status, setStatus] = useState<string | null>(null);

  return (
    <EditorTemplateShell
      ctx={ctx}
      title="以剪贴板内容更新结构确认模态框"
      subtitle="modal:structure-update-from-clipboard"
      compact
    >
      <div className="ed-modal-scrim">
        <EditorModal
          title="以剪贴板内容更新？"
          maxWidth={44}
          footer={
            <>
              <EditorButton onClick={() => { sfx.click(); setStatus('已取消覆盖。'); }}>
                取消
              </EditorButton>
              <EditorButton
                variant="destructive"
                icon="clipboardIcon"
                iconSizeOverride={1.5}
                onClick={() => {
                  sfx.click();
                  setStatus('已使用当前剪贴板数据 (14×10×14) 覆盖「橡木小屋」。');
                }}
              >
                更换
              </EditorButton>
            </>
          }
        >
          <EditorText variant="primaryActive">
            你确定要用当前剪贴板内容替换“橡木小屋”的内容吗？
          </EditorText>
          <div
            style={{
              display: 'flex',
              alignItems: 'center',
              gap: '0.8rem',
              padding: '0.6rem',
              backgroundColor: 'var(--primaryBackground3)',
              border: '0.1rem solid var(--panelBorder)',
            }}
          >
            <EditorDataImage value="minecraft:oak_planks" type="Block" size={3.4} hasBorder />
            <div>
              <EditorText bold variant="primaryActive">
                目标结构：mystruct:oak_cottage (12×9×14)
              </EditorText>
              <EditorText variant="primaryMute" style={{ fontSize: 'calc(var(--editorFontSize) * 0.8)' }}>
                当前剪贴板尺寸：14×10×14（共 548 个非空气方块）
              </EditorText>
            </div>
          </div>
          <EditorText variant="cancel" style={{ fontSize: 'calc(var(--editorFontSize) * 0.85)' }}>
            此操作将覆盖现有结构数据，且无法撤销。
          </EditorText>
          {status && <EditorText variant="confirm">{status}</EditorText>}
        </EditorModal>
      </div>
    </EditorTemplateShell>
  );
}

/* ============================================================================
 * 32. editor.modal.structure_multi_tags_edit — Structure Multi-Tags Edit (MY)
 * ========================================================================== */

type MultiTagViewMode = 'Default' | 'AddNewTag' | 'NoStructures';

export function EditorModalStructureMultiTagsEditTemplate({
  ctx,
}: {
  readonly ctx: T2TemplateRenderContext;
}): React.ReactElement {
  const sfx = useEditorSound();
  const [viewMode, setViewMode] = useState<MultiTagViewMode>(() => {
    if (ctx.variant === 'AddNewTag') return 'AddNewTag';
    if (ctx.variant === 'NoStructures') return 'NoStructures';
    return 'Default';
  });
  const [tagsToAdd, setTagsToAdd] = useState<readonly string[]>(['村庄']);
  const [sharedTags, setSharedTags] = useState<readonly string[]>(['建筑', '橡木']);
  const [newTagDraft, setNewTagDraft] = useState('');
  const [pool, setPool] = useState<readonly string[]>(['建筑', '橡木', '村庄', '中世纪', '红石', '装饰']);
  const [feedback, setFeedback] = useState<string | null>(null);

  const dupExists = pool.some((t) => t.toLowerCase() === newTagDraft.trim().toLowerCase());

  return (
    <EditorTemplateShell
      ctx={ctx}
      title="结构批量标签编辑模态框 (3 视图模式)"
      subtitle={`EditorUI:MultiTagsEditModal (${viewMode})`}
      toolbarExtra={
        <div className="ed-tpl-toolbar__group">
          {([
            ['Default', '默认批量编辑 (Default)'],
            ['AddNewTag', '新增标签视图 (AddNewTag)'],
            ['NoStructures', '未选中结构 (NoStructures)'],
          ] as const).map(([key, label]) => (
            <button
              key={key}
              type="button"
              className={['ed-tpl-chip', viewMode === key ? 'ed-tpl-chip--accent' : undefined].filter(Boolean).join(' ')}
              onClick={() => {
                sfx.click();
                setViewMode(key);
                setFeedback(null);
              }}
            >
              {label}
            </button>
          ))}
        </div>
      }
    >
      <div className="ed-modal-scrim">
        <EditorModal
          title={viewMode === 'AddNewTag' ? '添加新标签' : '编辑标签 (已选 3 个结构)'}
          maxWidth={72}
          footer={
            viewMode === 'NoStructures' ? (
              <EditorButton onClick={() => setViewMode('Default')}>返回</EditorButton>
            ) : viewMode === 'AddNewTag' ? (
              <>
                <EditorButton onClick={() => setViewMode('Default')}>取消</EditorButton>
                <EditorButton
                  variant="confirmation"
                  disabled={!newTagDraft.trim() || dupExists}
                  onClick={() => {
                    sfx.click();
                    const clean = newTagDraft.trim();
                    setPool((p) => [...p, clean]);
                    setTagsToAdd((t) => [...t, clean]);
                    setNewTagDraft('');
                    setViewMode('Default');
                  }}
                >
                  确认添加
                </EditorButton>
              </>
            ) : (
              <>
                <EditorButton onClick={() => { sfx.click(); setFeedback('已取消批量标签更改'); }}>
                  取消
                </EditorButton>
                <EditorButton
                  variant="confirmation"
                  onClick={() => {
                    sfx.click();
                    setFeedback(`已将标签更改应用到全部 3 个选中结构（新增：${tagsToAdd.join(', ') || '无'}）`);
                  }}
                >
                  应用
                </EditorButton>
              </>
            )
          }
        >
          {viewMode === 'NoStructures' ? (
            <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', gap: '0.8rem', padding: '1.6rem' }}>
              <EditorIcon icon="warningIcon" sizeOverride={2.8} maskColor="var(--warning)" />
              <EditorText bold variant="primaryActive">
                当前未选择任何可编辑的结构
              </EditorText>
              <EditorText variant="primaryMute">
                请先在建筑面板中勾选至少一个非只读结构后再进行批量标签编辑。
              </EditorText>
            </div>
          ) : viewMode === 'AddNewTag' ? (
            <div style={{ display: 'flex', flexDirection: 'column', gap: '0.6rem' }}>
              <EditorTextField
                title="新标签名称"
                value={newTagDraft}
                placeholder="输入新标签..."
                hasClearButton
                hasError={dupExists}
                description={dupExists ? `<${newTagDraft.trim()}> 已经存在` : '标签不区分大小写，添加后立即可用于批量分配。'}
                onChange={setNewTagDraft}
              />
            </div>
          ) : (
            <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                <div>
                  <EditorText bold variant="primaryActive">
                    将标签添加到所有项目
                  </EditorText>
                  <EditorText variant="primaryMute" style={{ fontSize: 'calc(var(--editorFontSize) * 0.8)' }}>
                    选定的标签将被添加到所有尚未拥有这些标签的选中项目。
                  </EditorText>
                </div>
                <EditorButton height={3} icon="plusIcon" iconSizeOverride={1.4} onClick={() => setViewMode('AddNewTag')}>
                  添加新标签
                </EditorButton>
              </div>

              <EditorTagContainer
                tags={tagsToAdd}
                tagsPool={pool}
                onTagAdded={(t) => setTagsToAdd((p) => [...p, t])}
                onTagRemoved={(t) => setTagsToAdd((p) => p.filter((x) => x !== t))}
              />

              <EditorDivider />

              <div>
                <EditorText bold variant="primaryActive">
                  移除共享标签
                </EditorText>
                <EditorText variant="primaryMute" style={{ fontSize: 'calc(var(--editorFontSize) * 0.8)' }}>
                  从此列表中移除标签，即可将该标签从所有包含它的选中项中移除。
                </EditorText>
              </div>
              <EditorTagContainer
                variant="Inverted"
                canAddNewTag={false}
                tags={sharedTags}
                onTagRemoved={(t) => setSharedTags((p) => p.filter((x) => x !== t))}
              />
              {feedback && <EditorText variant="confirm">{feedback}</EditorText>}
            </div>
          )}
        </EditorModal>
      </div>
    </EditorTemplateShell>
  );
}

/* ============================================================================
 * 33. editor.modal.tag_container_new_tag — Add New Tag Modal (wU)
 * ========================================================================== */

export function EditorModalTagContainerNewTagTemplate({
  ctx,
}: {
  readonly ctx: T2TemplateRenderContext;
}): React.ReactElement {
  const sfx = useEditorSound();
  const [existingTags, setExistingTags] = useState<readonly string[]>(['Terrain', 'Village', '建筑']);
  const [input, setInput] = useState(ctx.variant === 'duplicate' ? 'village' : '');
  const [addedMsg, setAddedMsg] = useState<string | null>(null);

  const trimmed = input.trim();
  const isDuplicate =
    trimmed.length > 0 &&
    existingTags.some((t) => t.toLowerCase() === trimmed.toLowerCase());

  return (
    <EditorTemplateShell
      ctx={ctx}
      title="添加新标签模态框"
      subtitle="EditorTagContainer (wU)"
      compact
    >
      <div className="ed-modal-scrim">
        <EditorModal
          title="新标签"
          maxWidth={38}
          footer={
            <>
              <EditorButton onClick={() => { sfx.click(); setInput(''); setAddedMsg('已取消'); }}>
                取消
              </EditorButton>
              <EditorButton
                variant="confirmation"
                disabled={!trimmed || isDuplicate}
                onClick={() => {
                  sfx.click();
                  setExistingTags((p) => [...p, trimmed]);
                  setAddedMsg(`已成功创建标签 <${trimmed}>`);
                  setInput('');
                }}
              >
                确认
              </EditorButton>
            </>
          }
        >
          <EditorTextField
            title="输入新标签"
            value={input}
            placeholder="输入新标签..."
            hasClearButton
            hasError={isDuplicate}
            description={
              isDuplicate
                ? `<${trimmed}> 已经存在（不区分大小写校验）`
                : `现有标签池：${existingTags.join('、')}`
            }
            onChange={setInput}
          />
          {addedMsg && <EditorText variant="confirm">{addedMsg}</EditorText>}
        </EditorModal>
      </div>
    </EditorTemplateShell>
  );
}

/* ============================================================================
 * 34. editor.modal.external_link_warning — External Link Navigation Warning (uP)
 * ========================================================================== */

export function EditorModalExternalLinkWarningTemplate({
  ctx,
}: {
  readonly ctx: T2TemplateRenderContext;
}): React.ReactElement {
  const sfx = useEditorSound();
  const targetUrl = 'https://learn.microsoft.com/minecraft/creator/documents/bedrockeditor/editoroverview';
  const [result, setResult] = useState<string | null>(null);

  return (
    <EditorTemplateShell
      ctx={ctx}
      title="外部链接跳转警告模态框"
      subtitle="EditorLink.warningModal (uP)"
      compact
    >
      <div className="ed-modal-scrim">
        <EditorModal
          title="未验证链接"
          maxWidth={46}
          footer={
            <>
              <EditorButton onClick={() => { sfx.click(); setResult('已取消外部跳转。'); }}>
                取消
              </EditorButton>
              <EditorButton
                variant="confirmation"
                icon="externalLinkIcon"
                iconSizeOverride={1.5}
                onClick={() => {
                  sfx.click();
                  setResult(`已调用 vanilla.editor.navigateUri("${targetUrl}")`);
                }}
              >
                继续
              </EditorButton>
            </>
          }
        >
          <div style={{ display: 'flex', alignItems: 'flex-start', gap: '0.8rem' }}>
            <EditorIcon icon="warningIcon" sizeOverride={2.4} maskColor="var(--warning)" />
            <div style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem', flex: 1, minWidth: 0 }}>
              <EditorText variant="primaryActive">
                注意，您要打开的链接尚未经过 Minecraft 验证。
              </EditorText>
              <div
                style={{
                  padding: '0.5rem 0.7rem',
                  backgroundColor: 'var(--primaryBackground4)',
                  border: '0.1rem solid var(--panelBorder)',
                }}
              >
                <EditorText variant="coordinate3" breakWord style={{ fontSize: 'calc(var(--editorFontSize) * 0.82)' }}>
                  链接：{targetUrl}
                </EditorText>
              </div>
              {result && <EditorText variant="confirm">{result}</EditorText>}
            </div>
          </div>
        </EditorModal>
      </div>
    </EditorTemplateShell>
  );
}

/* ============================================================================
 * 35. editor.modal.profanity_warning — Profanity Filter Warning Modal (pA / rM)
 * ========================================================================== */

export function EditorModalProfanityWarningTemplate({
  ctx,
}: {
  readonly ctx: T2TemplateRenderContext;
}): React.ReactElement {
  const sfx = useEditorSound();
  const [closed, setClosed] = useState(false);

  return (
    <EditorTemplateShell
      ctx={ctx}
      title="敏感词 / 猥亵语言过滤警告模态框"
      subtitle="ProfanityWarningModalRoute (pA)"
      compact
    >
      <div className="ed-modal-scrim">
        {closed ? (
          <div className="ed-panel-frame" style={{ maxWidth: '38rem', padding: '1.4rem', alignItems: 'center', gap: '0.7rem' }}>
            <EditorText bold variant="primaryActive">
              已关闭敏感词过滤提示弹窗
            </EditorText>
            <EditorButton onClick={() => setClosed(false)}>重新触发 ProfanityCheckProvider</EditorButton>
          </div>
        ) : (
          <ProfanityWarningModal
            contained
            title="猥亵语言过滤器"
            message="您输入的文本包含可能对他人具有冒犯性的词汇，因此无法使用。请重试。"
            onClose={() => {
              sfx.click();
              setClosed(true);
            }}
          />
        )}
      </div>
    </EditorTemplateShell>
  );
}

/* ============================================================================
 * 36. editor.modal.error — Editor Fatal Error Modal (vZ)
 * ========================================================================== */

export function EditorModalErrorTemplate({
  ctx,
}: {
  readonly ctx: T2TemplateRenderContext;
}): React.ReactElement {
  const sfx = useEditorSound();
  const [customStack, setCustomStack] = useState(ctx.mockPreset === 'error');
  const [actionMsg, setActionMsg] = useState<string | null>(null);

  return (
    <EditorTemplateShell
      ctx={ctx}
      title="编辑器致命错误模态框"
      subtitle="EditorErrorModal (vZ)"
      compact
      toolbarExtra={
        <button
          type="button"
          className={['ed-tpl-chip', customStack ? 'ed-tpl-chip--warn' : undefined].filter(Boolean).join(' ')}
          onClick={() => {
            sfx.click();
            setCustomStack((v) => !v);
          }}
        >
          {customStack ? '显示详细错误栈' : '显示默认本地化文案'}
        </button>
      }
    >
      <div className="ed-modal-scrim">
        <EditorModal
          title="错误"
          maxWidth={46}
          showCloseButton={false}
          stopClosingOnEscape
          footer={
            <>
              <EditorButton
                variant="primary"
                icon="reloadIcon"
                iconSizeOverride={1.5}
                onClick={() => {
                  sfx.click();
                  setActionMsg('已调用 vanilla.editorScripting.reload()（重新加载脚本与 UI）');
                }}
              >
                重新加载
              </EditorButton>
              <EditorButton
                variant="secondary"
                icon="exitIcon"
                iconSizeOverride={1.5}
                onClick={() => {
                  sfx.reject();
                  setActionMsg('已调用 vanilla.editor.openPauseMenu()（退出当前会话）');
                }}
              >
                退出
              </EditorButton>
            </>
          }
        >
          <div style={{ display: 'flex', alignItems: 'flex-start', gap: '0.8rem' }}>
            <EditorIcon icon="errorIcon" sizeOverride={2.6} maskColor="var(--error)" />
            <div style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem', flex: 1 }}>
              <EditorText variant="primaryActive">
                {customStack
                  ? 'Unhandled Error in Editor Extension: Cannot read properties of undefined (reading "panePayloads") at JC.TriggerError'
                  : '发生脚本错误。'}
              </EditorText>
              <EditorText variant="primaryMute" style={{ fontSize: 'calc(var(--editorFontSize) * 0.8)' }}>
                作为根路由器 SZ 的 errorComponent 挂载；也可通过实验性操作 JC.TriggerError 手动触发。
              </EditorText>
              {actionMsg && <EditorText variant="confirm">{actionMsg}</EditorText>}
            </div>
          </div>
        </EditorModal>
      </div>
    </EditorTemplateShell>
  );
}

/* ============================================================================
 * 37. editor.modal.progress_spinner_dead — Unreferenced Shared Bundle Spinner
 * ========================================================================== */

export function EditorModalProgressSpinnerDeadTemplate({
  ctx,
}: {
  readonly ctx: T2TemplateRenderContext;
}): React.ReactElement {
  return (
    <EditorTemplateShell
      ctx={ctx}
      title="加载进度旋转模态框 (共享库未引用存根)"
      subtitle="ProgressSpinnerModal (offset 648654)"
      compact
    >
      <div className="ed-modal-scrim" style={{ flexDirection: 'column', gap: '1.2rem' }}>
        <ProgressSpinnerModal
          contained
          title="正在加载"
          status="共享 Ore UI 库保留的匿名 pd() 进度旋转模态框（仅用于 37/37 审计完整性）"
        />
        <span className="ed-inline-badge ed-inline-badge--warn">
          审计存根 (stub)：editor-project.js 偏移 648654 处未引用的逗号表达式丢弃定义
        </span>
      </div>
    </EditorTemplateShell>
  );
}
