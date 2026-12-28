import React, { useEffect, useMemo, useState } from 'react';
import {
  EditorActionItem,
  EditorBooleanProperty,
  EditorButton,
  EditorCheckbox,
  EditorCrosshairModeBanner,
  EditorDataImage,
  EditorDataPickerModal,
  EditorDivider,
  EditorDrawer,
  EditorDropdown,
  EditorExpander,
  EditorHotbar,
  EditorIcon,
  EditorIconButton,
  EditorKeycapBadge,
  EditorMenu,
  EditorMenuBar,
  EditorNumberInput,
  EditorPaletteItem,
  EditorPanelContentHeader,
  EditorRemotePane,
  EditorStatusBar,
  EditorStructurePanel,
  EditorText,
  EditorTextField,
  EditorTextMarkup,
  EditorToast,
  EditorToggleContainer,
  EditorToolRail,
  EditorVector3Input,
  EditorWindowPanel,
  type EditorActionItemSpec,
  type EditorMenuItemData,
  type EditorPaletteItemData,
  type EditorStatusBarItemData,
  type EditorToastNotification,
  type EditorToolRailItem,
} from '../../components/editor';
import { Button, Typography } from '../../components/menus_core';
import type { EditorBuiltinThemeKey, EditorUiZoomLevel } from '../../generated/editor_themes';
import type { T2TemplateRenderContext } from '../types';
import {
  EDITOR_ACTION_CATALOG,
  EDITOR_THEME_CHOICES,
  INITIAL_SAVED_PALETTES,
  EditorTemplateShell,
  LocalizedEditorLogPanel,
  buildDefaultEditorMenus,
  extractThemeFromVariant,
  useEditorSound,
} from './shared';

/* ============================================================================
 * 1. editor.workspace_root — Bedrock Editor Main Workspace (/editor)
 * ========================================================================== */

type WorkspaceEditorMode = 'tool' | 'crosshair' | 'disabled';
type RightDrawerTab = 'settings' | 'remote' | 'ui_settings';
type BottomDrawerTab = 'log' | 'structures';

const WORKSPACE_CORE_TOOLS: readonly EditorToolRailItem[] = [
  { id: 'selection', label: '选择工具 (Ctrl+S)', icon: 'marqueeIcon' },
  { id: 'brush', label: '画笔工具 (Ctrl+B)', icon: 'brushIcon' },
  { id: 'paste', label: '结构粘贴预览 (Ctrl+V)', icon: 'pasteIcon' },
  { id: 'annotations', label: '注释工具', icon: 'editIcon' },
  { id: 'guidePlanes', label: '引导平面', icon: 'planesIcon' },
];

const WORKSPACE_EXT_TOOLS: readonly EditorToolRailItem[] = [
  { id: 'line', label: '线段工具', icon: 'transformIcon' },
  { id: 'fillTool', label: '区域填充', icon: 'fillIcon' },
  { id: 'extrude', label: '面拉伸工具', icon: 'scaleIcon' },
];

export function EditorWorkspaceRootTemplate({
  ctx,
}: {
  readonly ctx: T2TemplateRenderContext;
}): React.ReactElement {
  const sfx = useEditorSound();
  const [themeKey, setThemeKey] = useState<EditorBuiltinThemeKey>(() =>
    extractThemeFromVariant(ctx.variant),
  );
  const [zoom, setZoom] = useState<EditorUiZoomLevel>(100);
  const [editorMode, setEditorMode] = useState<WorkspaceEditorMode>(() => {
    if (ctx.variant === 'crosshair') return 'crosshair';
    if (ctx.variant === 'disabled') return 'disabled';
    return 'tool';
  });

  const [selectedTool, setSelectedTool] = useState<string>('selection');
  const [toolDrawerCollapsed, setToolDrawerCollapsed] = useState(false);
  const [rightDrawerCollapsed, setRightDrawerCollapsed] = useState(ctx.narrow);
  const [bottomDrawerCollapsed, setBottomDrawerCollapsed] = useState(ctx.narrow);
  const [rightTab, setRightTab] = useState<RightDrawerTab>('settings');
  const [bottomTab, setBottomTab] = useState<BottomDrawerTab>('log');
  const [showFloatingDebug, setShowFloatingDebug] = useState(false);

  const [paletteIdx, setPaletteIdx] = useState(0);
  const [selectedSlot, setSelectedSlot] = useState(0);
  const [viewportFocused, setViewportFocused] = useState(true);
  const [cursorCoords, setCursorCoords] = useState({ x: 132, y: 64, z: -40 });
  const [brushRadius, setBrushRadius] = useState(6);
  const [selectionOrigin, setSelectionOrigin] = useState({ x: 124, y: 64, z: -48 });
  const [selectionSize, setSelectionSize] = useState({ x: 16, y: 8, z: 16 });
  const [snapToGrid, setSnapToGrid] = useState(true);
  const [lastAction, setLastAction] = useState('工作区已就绪 (1.26.71)');
  const [toast, setToast] = useState<EditorToastNotification | null>(null);
  const [errorFlash, setErrorFlash] = useState(false);

  useEffect(() => {
    if (ctx.variant === 'crosshair') setEditorMode('crosshair');
    else if (ctx.variant === 'disabled') setEditorMode('disabled');
    else if (ctx.variant === 'tool') setEditorMode('tool');
  }, [ctx.variant]);

  const activePalette = INITIAL_SAVED_PALETTES[paletteIdx] ?? INITIAL_SAVED_PALETTES[0];

  const notify = (message: string, level: EditorToastNotification['logLevel'] = 'Info'): void => {
    setLastAction(message);
    setToast({ message, logLevel: level });
    if (level === 'Error') {
      sfx.reject();
      setErrorFlash(true);
      window.setTimeout(() => setErrorFlash(false), 1500);
    } else {
      sfx.click();
    }
  };

  const menus = useMemo(
    () =>
      buildDefaultEditorMenus((act) => {
        if (act === '切换十字准线模式') {
          setEditorMode('crosshair');
          sfx.drawerClose();
        } else if (act === '打开调试信息窗口') {
          setShowFloatingDebug(true);
          sfx.drawerOpen();
        } else if (act === '切换结构面板') {
          setBottomTab('structures');
          setBottomDrawerCollapsed(false);
          sfx.drawerOpen();
        } else if (act === '切换日志面板') {
          setBottomTab('log');
          setBottomDrawerCollapsed(false);
          sfx.drawerOpen();
        } else if (act === '切换 UI 设置面板') {
          setRightTab('ui_settings');
          setRightDrawerCollapsed(false);
          sfx.drawerOpen();
        } else {
          notify(`执行菜单操作：${act}`);
        }
      }),
    // eslint-disable-next-line react-hooks/exhaustive-deps
    [],
  );

  const leftTrayActions: readonly EditorActionItemSpec[] = [
    { id: 'undo', title: '撤销 (Ctrl+Z)', icon: 'undoIcon', onClick: () => notify('已撤销上一次编辑操作') },
    { id: 'redo', title: '重做 (Ctrl+Y)', icon: 'redoIcon', onClick: () => notify('已重做编辑操作') },
    { id: 'fill', title: '填充选区 (Ctrl+F)', icon: 'fillIcon', onClick: () => notify('已用当前方块填充选区') },
  ];

  const rightTrayActions: readonly EditorActionItemSpec[] = [
    {
      id: 'playtest',
      title: '测试世界 / 试玩 (F5)',
      icon: 'playIcon',
      onClick: () => notify('启动测试世界试玩会话...'),
    },
    {
      id: 'settings',
      title: '编辑器设置面板',
      icon: 'settingsIcon',
      selected: !rightDrawerCollapsed && rightTab === 'settings',
      onClick: () => {
        setRightTab('settings');
        setRightDrawerCollapsed((c) => !c);
        sfx.drawerOpen();
      },
    },
    {
      id: 'crosshair',
      title: '切换十字准线模式 (Ctrl+Tab)',
      icon: 'crosshairIcon',
      onClick: () => {
        sfx.drawerClose();
        setEditorMode('crosshair');
      },
    },
    {
      id: 'debug',
      title: '性能调试悬浮窗',
      icon: 'debugIcon',
      selected: showFloatingDebug,
      onClick: () => {
        sfx.click();
        setShowFloatingDebug((v) => !v);
      },
    },
  ];

  const statusItems: readonly EditorStatusBarItemData[] = [
    {
      id: 'st-mode',
      barAlignment: 'Left',
      text: `工具模式 · [Info:FPS]`,
      tooltip: 'editor.projectInfo.systemQuery',
    },
    {
      id: 'st-action',
      barAlignment: 'Left',
      text: `[Style:muted]${lastAction}[/Style]`,
    },
    {
      id: 'st-pos',
      barAlignment: 'Right',
      text: `XYZ: [Style:coord1]${cursorCoords.x}[/Style], [Style:coord2]${cursorCoords.y}[/Style], [Style:coord3]${cursorCoords.z}[/Style]`,
      tooltip: 'editor.projectInfo.playerQuery.position',
    },
  ];

  const activeToolLabel =
    [...WORKSPACE_CORE_TOOLS, ...WORKSPACE_EXT_TOOLS].find((t) => t.id === selectedTool)?.label ??
    '选择工具';

  return (
    <EditorTemplateShell
      ctx={ctx}
      title="基岩版编辑器主工作区 (/editor)"
      subtitle={`KC.${editorMode === 'tool' ? 'Tool' : editorMode === 'crosshair' ? 'Crosshair' : 'Disabled'}`}
      themeKey={themeKey}
      onThemeKeyChange={setThemeKey}
      zoom={zoom}
      onZoomChange={setZoom}
      toolbarExtra={
        <div className="ed-tpl-toolbar__group">
          {([
            ['tool', '工具模式'],
            ['crosshair', '十字准线模式'],
            ['disabled', 'UI 禁用回退'],
          ] as const).map(([m, label]) => (
            <button
              key={m}
              type="button"
              className={['ed-tpl-chip', editorMode === m ? 'ed-tpl-chip--accent' : undefined]
                .filter(Boolean)
                .join(' ')}
              onClick={() => {
                sfx.click();
                setEditorMode(m);
              }}
            >
              {label}
            </button>
          ))}
        </div>
      }
    >
      {editorMode === 'disabled' ? (
        <div className="ed-disabled-fallback">
          <div className="ed-disabled-fallback__card">
            <EditorIcon icon="warningIcon" sizeOverride={3.2} maskColor="var(--warning)" />
            <Typography type="header2">EDITOR UI IS DISABLED（编辑器界面已禁用）</Typography>
            <Typography type="body">
              请启用特性开关 &apos;vanilla.editor.enableUI&apos; 以显示完整工具模式工作区。
            </Typography>
            <div style={{ display: 'flex', gap: '1rem', width: '100%', justifyContent: 'center' }}>
              <Button
                variant="primary"
                onClick={() => {
                  sfx.click();
                  setEditorMode('crosshair');
                }}
              >
                切换到十字准线模式
              </Button>
              <Button
                variant="destructive"
                onClick={() => {
                  sfx.reject();
                  setEditorMode('tool');
                }}
              >
                退出 (EXIT)
              </Button>
            </div>
          </div>
        </div>
      ) : editorMode === 'crosshair' ? (
        <div className="ed-viewport-stage ed-viewport-stage--focused">
          <div className="ed-viewport-horizon-grid" />
          <div className="ed-crosshair-reticle" />
          <div className="ed-crosshair-toast-zone">
            <EditorCrosshairModeBanner text="ESC 或 [Input:Ctrl+Tab] 返回工具模式" visible />
          </div>
          <div style={{ position: 'absolute', bottom: '1.2rem', right: '1.2rem', zIndex: 8 }}>
            <EditorButton
              variant="confirmation"
              icon="cursorFillIcon"
              onClick={() => {
                sfx.drawerOpen();
                setEditorMode('tool');
              }}
            >
              返回工具模式 (Ctrl+Tab)
            </EditorButton>
          </div>
        </div>
      ) : (
        <div className="ed-workspace-root">
          {/* 1. Top Menu Bar */}
          <EditorMenuBar menus={menus} />

          {/* 2. Top Action Bar (Left Tray | Center 9-slot Hotbar | Right Tray) */}
          <div className="ed-actionbar-full">
            <div className="ed-actionbar-tray">
              {leftTrayActions.map((item) => (
                <EditorActionItem key={item.id} item={item} />
              ))}
            </div>

            <div className="ed-actionbar-center">
              <EditorHotbar
                slots={activePalette.slots}
                selectedIndex={selectedSlot}
                onSelectSlot={(idx) => {
                  sfx.click();
                  setSelectedSlot(idx);
                  setLastAction(`快捷栏切换至槽位 ${idx + 1}`);
                }}
                onPrevPalette={() => {
                  sfx.click();
                  setPaletteIdx((i) => (i - 1 + INITIAL_SAVED_PALETTES.length) % INITIAL_SAVED_PALETTES.length);
                }}
                onNextPalette={() => {
                  sfx.click();
                  setPaletteIdx((i) => (i + 1) % INITIAL_SAVED_PALETTES.length);
                }}
              />
            </div>

            <div className="ed-actionbar-tray">
              {rightTrayActions.map((item) => (
                <EditorActionItem key={item.id} item={item} />
              ))}
            </div>
          </div>

          {/* 3. Middle IDE Area: ToolRail + ToolDrawer + Viewport/BottomDrawer + RightDrawer */}
          <div className="ed-workspace-middle">
            {/* Left Modal Tool Rail */}
            <EditorToolRail
              tools={[...WORKSPACE_CORE_TOOLS, ...WORKSPACE_EXT_TOOLS]}
              selectedToolId={selectedTool}
              onSelectTool={(id) => {
                sfx.click();
                setSelectedTool(id);
                setToolDrawerCollapsed(false);
                setLastAction(`激活工具：${id}`);
              }}
            />

            {/* Left Collapsible Tool Drawer (yy.ToolDrawer) */}
            <EditorDrawer
              id="editor:toolDrawer"
              title={activeToolLabel}
              side="left"
              defaultSizePx={220}
              minSizePx={160}
              maxSizePx={300}
              collapsed={toolDrawerCollapsed}
              onCollapsedChange={(c) => {
                c ? sfx.drawerClose() : sfx.drawerOpen();
                setToolDrawerCollapsed(c);
              }}
            >
              <div style={{ display: 'flex', flexDirection: 'column', gap: '0.7rem' }}>
                <EditorText variant="primaryMute" style={{ fontSize: 'calc(var(--editorFontSize) * 0.8)' }}>
                  停靠区：editor:toolDrawer
                </EditorText>
                {selectedTool === 'brush' ? (
                  <>
                    <EditorNumberInput
                      title="画笔半径"
                      value={brushRadius}
                      min={1}
                      max={32}
                      isInteger
                      onChange={setBrushRadius}
                    />
                    <EditorBooleanProperty
                      title="仅替换空气方块"
                      variant="ToggleSwitch"
                      value={snapToGrid}
                      onChange={setSnapToGrid}
                    />
                    <EditorButton
                      variant="confirmation"
                      icon="brushIcon"
                      onClick={() => notify(`应用画笔绘制 (半径 ${brushRadius})`)}
                    >
                      单次笔刷印章
                    </EditorButton>
                  </>
                ) : (
                  <>
                    <EditorVector3Input
                      label="选区起点"
                      value={selectionOrigin}
                      isInteger
                      onChange={setSelectionOrigin}
                    />
                    <EditorVector3Input
                      label="选区尺寸"
                      value={selectionSize}
                      isInteger
                      onChange={setSelectionSize}
                    />
                    <EditorBooleanProperty
                      title="吸附到方块网格"
                      variant="Checkbox"
                      value={snapToGrid}
                      onChange={setSnapToGrid}
                    />
                    <div style={{ display: 'flex', gap: '0.4rem' }}>
                      <EditorButton
                        variant="confirmation"
                        icon="fillIcon"
                        style={{ flex: 1 }}
                        onClick={() => notify('已填充当前 3D 选区')}
                      >
                        填充
                      </EditorButton>
                      <EditorButton
                        variant="destructive"
                        icon="trashCanIcon"
                        style={{ flex: 1 }}
                        onClick={() => notify('选区已清空（模拟错误闪烁测试）', 'Error')}
                      >
                        清空
                      </EditorButton>
                    </div>
                  </>
                )}
              </div>
            </EditorDrawer>

            {/* Center Viewport + Bottom Dockable Drawer */}
            <div className="ed-workspace-center-col">
              <div
                tabIndex={0}
                className={[
                  'ed-viewport-stage',
                  viewportFocused ? 'ed-viewport-stage--focused' : undefined,
                  errorFlash ? 'ed-viewport-stage--error-flash' : undefined,
                ]
                  .filter(Boolean)
                  .join(' ')}
                onClick={() => setViewportFocused(true)}
                onMouseMove={(e) => {
                  const rect = e.currentTarget.getBoundingClientRect();
                  const rx = Math.round(((e.clientX - rect.left) / Math.max(1, rect.width)) * 64 + 100);
                  const rz = Math.round(((e.clientY - rect.top) / Math.max(1, rect.height)) * 64 - 72);
                  setCursorCoords({ x: rx, y: 64, z: rz });
                }}
              >
                <div className="ed-viewport-horizon-grid" />
                <div className="ed-viewport-hud-pill">
                  <EditorIcon icon="cursorOutlineIcon" sizeOverride={1.4} imageState="active" />
                  <EditorText variant="primaryActive" style={{ fontSize: 'calc(var(--editorFontSize) * 0.78)' }}>
                    3D 视区 ({viewportFocused ? '已聚焦' : '未聚焦'}) · 光标 ({cursorCoords.x}, {cursorCoords.y}, {cursorCoords.z})
                  </EditorText>
                </div>

                <div className="ed-viewport-selection-box">
                  <EditorText variant="primaryActive" style={{ fontSize: 'calc(var(--editorFontSize) * 0.74)' }}>
                    选区 {selectionSize.x}×{selectionSize.y}×{selectionSize.z}
                  </EditorText>
                </div>

                {toast && (
                  <div style={{ position: 'absolute', bottom: '1rem', left: '50%', transform: 'translateX(-50%)', zIndex: 10 }}>
                    <EditorToast toastNotification={toast} />
                  </div>
                )}

                {showFloatingDebug && (
                  <EditorWindowPanel
                    title="Debug Info (悬浮窗)"
                    windowId="EditorUI.DebugPanel"
                    defaultWidth={240}
                    defaultHeight={160}
                    onClose={() => setShowFloatingDebug(false)}
                  >
                    <div className="ed-debug-stat-grid">
                      <div className="ed-debug-stat-row"><span>FPS</span><span>60.0</span></div>
                      <div className="ed-debug-stat-row"><span>帧时间</span><span>16.4 ms</span></div>
                      <div className="ed-debug-stat-row"><span>GPU 时间</span><span>5.8 ms</span></div>
                      <div className="ed-debug-stat-row"><span>已用内存</span><span>512 MB</span></div>
                    </div>
                  </EditorWindowPanel>
                )}
              </div>

              {/* Bottom Dockable Drawer (yy.BottomDrawer: Log / Structures) */}
              <EditorDrawer
                id="editor:bottomDrawer"
                title={bottomTab === 'log' ? '日志面板' : '建筑 / 结构面板'}
                side="bottom"
                defaultSizePx={195}
                minSizePx={110}
                maxSizePx={260}
                collapsed={bottomDrawerCollapsed}
                onCollapsedChange={(c) => {
                  c ? sfx.drawerClose() : sfx.drawerOpen();
                  setBottomDrawerCollapsed(c);
                }}
              >
                <div style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem' }}>
                  <div style={{ display: 'flex', gap: '0.4rem' }}>
                    <button
                      type="button"
                      className={['ed-tpl-chip', bottomTab === 'log' ? 'ed-tpl-chip--active' : undefined].filter(Boolean).join(' ')}
                      onClick={() => {
                        sfx.click();
                        setBottomTab('log');
                      }}
                    >
                      日志面板
                    </button>
                    <button
                      type="button"
                      className={['ed-tpl-chip', bottomTab === 'structures' ? 'ed-tpl-chip--active' : undefined].filter(Boolean).join(' ')}
                      onClick={() => {
                        sfx.click();
                        setBottomTab('structures');
                      }}
                    >
                      建筑 / 结构库
                    </button>
                  </div>
                  {bottomTab === 'log' ? <LocalizedEditorLogPanel locale={ctx.locale} hideHeader /> : <EditorStructurePanel />}
                </div>
              </EditorDrawer>
            </div>

            {/* Right Dockable Drawer (yy.RightDrawer: Settings / RemotePane) */}
            <EditorDrawer
              id="editor:rightDrawer"
              title="属性设置"
              side="right"
              defaultSizePx={250}
              minSizePx={180}
              maxSizePx={340}
              collapsed={rightDrawerCollapsed}
              onCollapsedChange={(c) => {
                c ? sfx.drawerClose() : sfx.drawerOpen();
                setRightDrawerCollapsed(c);
              }}
            >
              <div style={{ display: 'flex', flexDirection: 'column', gap: '0.6rem' }}>
                <div style={{ display: 'flex', gap: '0.3rem', flexWrap: 'wrap' }}>
                  {([
                    ['settings', '设置'],
                    ['ui_settings', 'UI 主题'],
                    ['remote', '远程面板'],
                  ] as const).map(([tab, label]) => (
                    <button
                      key={tab}
                      type="button"
                      className={['ed-tpl-chip', rightTab === tab ? 'ed-tpl-chip--active' : undefined].filter(Boolean).join(' ')}
                      onClick={() => {
                        sfx.click();
                        setRightTab(tab);
                      }}
                    >
                      {label}
                    </button>
                  ))}
                </div>

                {rightTab === 'ui_settings' ? (
                  <div style={{ display: 'flex', flexDirection: 'column', gap: '0.7rem' }}>
                    <EditorDropdown
                      title="颜色主题"
                      value={themeKey}
                      options={EDITOR_THEME_CHOICES.map((t) => ({ value: t.key, label: t.label }))}
                      onChange={(v) => {
                        sfx.click();
                        setThemeKey(v);
                      }}
                    />
                    <EditorDropdown
                      title="用户界面缩放"
                      value={zoom}
                      options={[50, 75, 100, 125, 150].map((z) => ({ value: z as EditorUiZoomLevel, label: `${z}%` }))}
                      onChange={(v) => {
                        sfx.click();
                        setZoom(v);
                      }}
                    />
                  </div>
                ) : rightTab === 'remote' ? (
                  <EditorRemotePane
                    data={{
                      id: 'editor:pane:settings',
                      title: '脚本扩展面板',
                      variant: 'Root',
                      items: [
                        { id: 'ws-r1', type: 'editorUI:Boolean', title: '显示区块边界', props: { variant: 'ToggleSwitch', value: true } },
                        { id: 'ws-r2', type: 'editorUI:Number', title: '视距倍数', props: { value: 12 } },
                        { id: 'ws-r3', type: 'editorUI:ColorPicker', title: '选区线框颜色' },
                      ],
                    }}
                  />
                ) : (
                  <div style={{ display: 'flex', flexDirection: 'column', gap: '0.6rem' }}>
                    <EditorExpander title="视区与渲染" icon="eyeIcon" defaultExpanded>
                      <EditorBooleanProperty title="显示实体碰撞箱" value={false} />
                      <EditorBooleanProperty title="显示坐标网格" value={true} />
                    </EditorExpander>
                    <EditorExpander title="UI 设置代理 (ProxyPane)" icon="settingsIcon" defaultExpanded>
                      <EditorDropdown
                        title="主题"
                        value={themeKey}
                        options={EDITOR_THEME_CHOICES.map((t) => ({ value: t.key, label: t.label }))}
                        onChange={(v) => {
                          sfx.click();
                          setThemeKey(v);
                        }}
                      />
                    </EditorExpander>
                  </div>
                )}
              </div>
            </EditorDrawer>
          </div>

          {/* 4. Bottom Status Bar */}
          <EditorStatusBar items={statusItems} />
        </div>
      )}
    </EditorTemplateShell>
  );
}

/* ============================================================================
 * 2. editor.ui_disabled_fallback — Editor UI Disabled Fallback Screen (pZ)
 * ========================================================================== */

export function EditorUiDisabledFallbackTemplate({
  ctx,
}: {
  readonly ctx: T2TemplateRenderContext;
}): React.ReactElement {
  const sfx = useEditorSound();
  const [statusMessage, setStatusMessage] = useState<string>(
    '当前 vanilla.editor.enableUI = false 且 editorMode = KC.Tool',
  );

  return (
    <EditorTemplateShell
      ctx={ctx}
      title="编辑器 UI 禁用回退页"
      subtitle="enableUI=false"
      compact
    >
      <div className="ed-disabled-fallback">
        <div className="ed-disabled-fallback__card">
          <EditorIcon icon="warningIcon" sizeOverride={3.6} maskColor="var(--warning)" />
          <Typography type="header2">EDITOR UI IS DISABLED</Typography>
          <EditorText bold variant="primaryActive" align="center">
            编辑器用户界面当前已禁用
          </EditorText>
          <Typography type="body">
            Enable Feature Flag &apos;vanilla.editor.enableUI&apos;
          </Typography>
          <EditorText variant="primaryMute" align="center" style={{ fontSize: 'calc(var(--editorFontSize) * 0.85)' }}>
            {statusMessage}
          </EditorText>
          <div style={{ display: 'flex', gap: '1.2rem', flexWrap: 'wrap', justifyContent: 'center', marginTop: '0.6rem' }}>
            <Button
              variant="primary"
              onClick={() => {
                sfx.click();
                setStatusMessage('已调用 vanilla.editor.editorMode = KC.Crosshair（切换至十字准线模式）');
              }}
            >
              十字线模式
            </Button>
            <Button
              variant="destructive"
              onClick={() => {
                sfx.reject();
                setStatusMessage('已调用 vanilla.editor.openPauseMenu()（打开暂停/退出菜单）');
              }}
            >
              EXIT / 退出
            </Button>
          </div>
        </div>
      </div>
    </EditorTemplateShell>
  );
}

/* ============================================================================
 * 3. editor.crosshair_mode_overlay — Crosshair Mode Overlay & Mode-Switch Toast
 * ========================================================================== */

export function EditorCrosshairModeOverlayTemplate({
  ctx,
}: {
  readonly ctx: T2TemplateRenderContext;
}): React.ReactElement {
  const sfx = useEditorSound();
  const [toastVisible, setToastVisible] = useState(ctx.mockPreset !== 'empty');
  const [bindingKey, setBindingKey] = useState('Ctrl+Tab');

  return (
    <EditorTemplateShell
      ctx={ctx}
      title="十字准线模式覆盖层与提示条"
      subtitle="KC.Crosshair"
      compact
      toolbarExtra={
        <div className="ed-tpl-toolbar__group">
          <button
            type="button"
            className={['ed-tpl-chip', toastVisible ? 'ed-tpl-chip--active' : undefined].filter(Boolean).join(' ')}
            onClick={() => {
              sfx.click();
              setToastVisible((v) => !v);
            }}
          >
            {toastVisible ? '隐藏快捷键横幅' : '显示快捷键横幅'}
          </button>
          <button
            type="button"
            className="ed-tpl-chip"
            onClick={() => {
              sfx.click();
              setBindingKey((k) => (k === 'Ctrl+Tab' ? 'Ctrl+Shift+C' : 'Ctrl+Tab'));
            }}
          >
            切换绑定键：{bindingKey}
          </button>
        </div>
      }
    >
      <div className="ed-viewport-stage ed-viewport-stage--focused">
        <div className="ed-viewport-horizon-grid" />
        <div className="ed-crosshair-reticle" aria-label="十字准线" />

        <div className="ed-crosshair-toast-zone">
          <EditorCrosshairModeBanner
            text={`ESC 或 [Input:${bindingKey}] 返回工具模式`}
            visible={toastVisible}
          />
        </div>

        <div
          style={{
            position: 'absolute',
            bottom: '1.2rem',
            left: '50%',
            transform: 'translateX(-50%)',
            display: 'flex',
            alignItems: 'center',
            gap: '0.8rem',
            padding: '0.5rem 1rem',
            backgroundColor: 'rgba(30,30,31,0.84)',
            border: '0.2rem solid var(--panelBorder)',
          }}
        >
          <EditorIcon icon="crosshairIcon" sizeOverride={1.8} imageState="active" />
          <EditorText variant="primaryDefault">
            第一人称单块精确编辑模式 · 按 <EditorKeycapBadge label="ESC" /> 或 <EditorKeycapBadge label={bindingKey} /> 退出
          </EditorText>
        </div>
      </div>
    </EditorTemplateShell>
  );
}

/* ============================================================================
 * 4. editor.menu_bar — Editor Top Menu Bar (yV / CV / EV)
 * ========================================================================== */

export function EditorMenuBarTemplate({
  ctx,
}: {
  readonly ctx: T2TemplateRenderContext;
}): React.ReactElement {
  const sfx = useEditorSound();
  const [isStaging, setIsStaging] = useState(ctx.variant === 'staging');
  const [maxVisible, setMaxVisible] = useState(ctx.narrow ? 3 : 6);
  const [lastTriggered, setLastTriggered] = useState('点击上方任意顶级菜单或子菜单项');

  const menus = useMemo(
    () =>
      buildDefaultEditorMenus((label) => {
        sfx.click();
        setLastTriggered(`触发菜单命令：${label}`);
      }, isStaging),
    // eslint-disable-next-line react-hooks/exhaustive-deps
    [isStaging],
  );

  return (
    <EditorTemplateShell
      ctx={ctx}
      title="编辑器顶部菜单栏"
      subtitle="chrome:menu-bar"
      compact
      toolbarExtra={
        <div className="ed-tpl-toolbar__group">
          <button
            type="button"
            className={['ed-tpl-chip', isStaging ? 'ed-tpl-chip--accent' : undefined].filter(Boolean).join(' ')}
            onClick={() => {
              sfx.click();
              setIsStaging((s) => !s);
            }}
          >
            {isStaging ? '演练筛选模式 (VW): 开' : '演练筛选模式 (VW): 关'}
          </button>
          <button
            type="button"
            className={['ed-tpl-chip', maxVisible <= 3 ? 'ed-tpl-chip--active' : undefined].filter(Boolean).join(' ')}
            onClick={() => {
              sfx.click();
              setMaxVisible((n) => (n <= 3 ? 6 : 3));
            }}
          >
            {maxVisible <= 3 ? '溢出折叠 (...)：开' : '溢出折叠 (...)：关'}
          </button>
        </div>
      }
    >
      <div style={{ display: 'flex', flexDirection: 'column', flex: 1 }}>
        <EditorMenuBar menus={menus} maxVisibleMenus={maxVisible} />
        <div className="ed-viewport-stage" style={{ padding: '2rem', justifyContent: 'center', alignItems: 'center' }}>
          <div className="ed-panel-frame" style={{ maxWidth: '46rem', padding: '1.2rem', gap: '0.6rem' }}>
            <EditorText bold variant="primaryActive">
              菜单栏状态观测 (vanilla.editorScripting)
            </EditorText>
            <EditorDivider />
            <EditorText variant="primaryDefault">{lastTriggered}</EditorText>
            <EditorText variant="primaryMute" style={{ fontSize: 'calc(var(--editorFontSize) * 0.82)' }}>
              当前可见顶级菜单：{Math.min(menus.length, maxVisible)} / {menus.length}（超出项自动收纳至「...」溢出子菜单）。
            </EditorText>
          </div>
        </div>
      </div>
    </EditorTemplateShell>
  );
}

/* ============================================================================
 * 5. editor.action_bar — Editor Top Action Bar ($K / WK / SB / GV / XV)
 * ========================================================================== */

export function EditorActionBarTemplate({
  ctx,
}: {
  readonly ctx: T2TemplateRenderContext;
}): React.ReactElement {
  const sfx = useEditorSound();
  const [tutorialOverride, setTutorialOverride] = useState(ctx.variant === 'tutorial');
  const [isRemoteServer, setIsRemoteServer] = useState(false);
  const [showExperimental, setShowExperimental] = useState(true);
  const [selectorOpen, setSelectorOpen] = useState(ctx.variant === 'selector');
  const [leftIds, setLeftIds] = useState<readonly string[]>(['core:undo', 'core:redo']);
  const [rightIds, setRightIds] = useState<readonly string[]>(['core:playtest', 'core:settings', 'client:crosshairMode']);
  const [selectedSlot, setSelectedSlot] = useState(0);
  const [lastCmd, setLastCmd] = useState('点击左右操作托盘按钮或右侧「自定义操作选择器」');

  const activeCatalog = useMemo(
    () =>
      EDITOR_ACTION_CATALOG.filter((item) => {
        if (!showExperimental && item.category === 'experimental') return false;
        if (isRemoteServer && item.hideOnRemoteServer) return false;
        return true;
      }),
    [showExperimental, isRemoteServer],
  );

  const effectiveLeftIds = tutorialOverride ? ['core:fill'] : leftIds;
  const effectiveRightIds = tutorialOverride ? [] : rightIds;

  const toSpecs = (ids: readonly string[]): readonly EditorActionItemSpec[] =>
    ids
      .map((id) => activeCatalog.find((c) => c.id === id))
      .filter((c): c is NonNullable<typeof c> => Boolean(c))
      .map((c) => ({
        id: c.id,
        title: `${c.title} — ${c.description}`,
        icon: c.icon,
        hasBadge: c.category === 'experimental',
        onClick: () => {
          sfx.click();
          setLastCmd(`已触发操作：${c.title} (${c.id})`);
        },
      }));

  const toggleInTray = (tray: 'left' | 'right', id: string): void => {
    sfx.click();
    if (tray === 'left') {
      setLeftIds((prev) => (prev.includes(id) ? prev.filter((x) => x !== id) : [...prev, id]));
    } else {
      setRightIds((prev) => (prev.includes(id) ? prev.filter((x) => x !== id) : [...prev, id]));
    }
  };

  return (
    <EditorTemplateShell
      ctx={ctx}
      title="编辑器顶部操作栏与自定义操作选择器"
      subtitle="chrome:action-bar"
      compact
      toolbarExtra={
        <div className="ed-tpl-toolbar__group">
          <button
            type="button"
            className={['ed-tpl-chip', tutorialOverride ? 'ed-tpl-chip--accent' : undefined].filter(Boolean).join(' ')}
            onClick={() => {
              sfx.click();
              setTutorialOverride((v) => !v);
            }}
          >
            {tutorialOverride ? '教程覆盖模式 (仅填充)' : '标准托盘模式'}
          </button>
          <button
            type="button"
            className={['ed-tpl-chip', isRemoteServer ? 'ed-tpl-chip--warn' : undefined].filter(Boolean).join(' ')}
            onClick={() => {
              sfx.click();
              setIsRemoteServer((v) => !v);
            }}
          >
            {isRemoteServer ? 'Realms/专服 (隐藏重新加载)' : '本地项目'}
          </button>
          <button
            type="button"
            className={['ed-tpl-chip', selectorOpen ? 'ed-tpl-chip--active' : undefined].filter(Boolean).join(' ')}
            onClick={() => {
              sfx.click();
              setSelectorOpen((o) => !o);
            }}
          >
            操作选择器 ({activeCatalog.length})
          </button>
        </div>
      }
    >
      <div style={{ display: 'flex', flexDirection: 'column', flex: 1, position: 'relative' }}>
        <div className="ed-actionbar-full">
          {/* Left Action Tray */}
          <div className="ed-actionbar-tray" aria-label="左侧操作托盘">
            {toSpecs(effectiveLeftIds).map((item) => (
              <EditorActionItem key={item.id} item={item} />
            ))}
            {!tutorialOverride && (
              <EditorIconButton
                icon="plusIcon"
                sizeOverride={1.4}
                title="自定义左侧托盘"
                onClick={() => {
                  sfx.click();
                  setSelectorOpen((o) => !o);
                }}
              />
            )}
          </div>

          {/* Center Hotbar */}
          <div className="ed-actionbar-center">
            <EditorHotbar
              slots={INITIAL_SAVED_PALETTES[0].slots}
              selectedIndex={selectedSlot}
              onSelectSlot={(idx) => {
                sfx.click();
                setSelectedSlot(idx);
                setLastCmd(`选中快捷栏第 ${idx + 1} 格`);
              }}
            />
          </div>

          {/* Right Action Tray */}
          <div className="ed-actionbar-tray" aria-label="右侧操作托盘">
            {toSpecs(effectiveRightIds).map((item) => (
              <EditorActionItem key={item.id} item={item} />
            ))}
            <EditorIconButton
              icon="optionsHorizontalIconMedium"
              title="自定义操作项选择器 (EditorActionItemSelector)"
              onClick={() => {
                sfx.click();
                setSelectorOpen((o) => !o);
              }}
            />
          </div>
        </div>

        <div className="ed-viewport-stage" style={{ padding: '1.6rem', alignItems: 'center', justifyContent: 'flex-start', gap: '1rem', overflow: 'auto' }}>
          <div className="ed-panel-frame" style={{ maxWidth: '58rem', padding: '1rem', gap: '0.6rem' }}>
            <EditorText bold variant="primaryActive">
              操作栏命令反馈：{lastCmd}
            </EditorText>
            <EditorText variant="primaryMute" style={{ fontSize: 'calc(var(--editorFontSize) * 0.82)' }}>
              包含全部 8 项核心脚本操作 (TC) + 10 项内置客户端操作 (JC，含 3 项实验性操作)。
            </EditorText>
          </div>

          {selectorOpen && (
            <div className="ed-panel-frame" style={{ maxWidth: '64rem' }}>
              <EditorPanelContentHeader
                title="操作项选择器 (EditorActionItemSelector / XV)"
                icon="optionsHorizontalIcon"
                expandable={false}
                canDock={false}
                onClose={() => setSelectorOpen(false)}
              />
              <div style={{ padding: '0.8rem', display: 'flex', flexDirection: 'column', gap: '0.6rem' }}>
                <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
                  <EditorCheckbox
                    title="显示实验性游戏内容操作 (vanilla.editor.experimentalFeature)"
                    value={showExperimental}
                    size={2.2}
                    onChange={(v) => {
                      sfx.click();
                      setShowExperimental(v);
                    }}
                  />
                  <EditorButton
                    height={3}
                    variant="secondary"
                    onClick={() => {
                      sfx.click();
                      setLeftIds(['core:undo', 'core:redo']);
                      setRightIds(['core:playtest', 'core:settings']);
                    }}
                  >
                    恢复默认托盘
                  </EditorButton>
                </div>
                <EditorDivider />
                <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(22rem, 1fr))', gap: '0.5rem' }}>
                  {activeCatalog.map((entry) => {
                    const inLeft = leftIds.includes(entry.id);
                    const inRight = rightIds.includes(entry.id);
                    return (
                      <div
                        key={entry.id}
                        style={{
                          display: 'flex',
                          alignItems: 'center',
                          gap: '0.6rem',
                          padding: '0.45rem 0.6rem',
                          backgroundColor: 'var(--primaryBackground3)',
                          border: '0.1rem solid var(--panelBorder)',
                        }}
                      >
                        <EditorIcon icon={entry.icon} sizeOverride={1.8} imageState="active" />
                        <div style={{ flex: 1, minWidth: 0 }}>
                          <EditorText bold variant="primaryActive" style={{ fontSize: 'calc(var(--editorFontSize) * 0.82)' }}>
                            {entry.title}
                          </EditorText>
                          <EditorText variant="primaryMute" style={{ fontSize: 'calc(var(--editorFontSize) * 0.72)' }}>
                            {entry.category === 'script' ? '核心脚本' : entry.category === 'experimental' ? '实验性' : '客户端内置'}
                          </EditorText>
                        </div>
                        <button
                          type="button"
                          className={['ed-tpl-chip', inLeft ? 'ed-tpl-chip--active' : undefined].filter(Boolean).join(' ')}
                          onClick={() => toggleInTray('left', entry.id)}
                        >
                          左托盘
                        </button>
                        <button
                          type="button"
                          className={['ed-tpl-chip', inRight ? 'ed-tpl-chip--accent' : undefined].filter(Boolean).join(' ')}
                          onClick={() => toggleInTray('right', entry.id)}
                        >
                          右托盘
                        </button>
                      </div>
                    );
                  })}
                </div>
              </div>
            </div>
          )}
        </div>
      </div>
    </EditorTemplateShell>
  );
}

/* ============================================================================
 * 6. editor.hotbar — Editor Center Block Palette Hotbar (AV / IV / NV)
 * ========================================================================== */

export function EditorHotbarTemplate({
  ctx,
}: {
  readonly ctx: T2TemplateRenderContext;
}): React.ReactElement {
  const sfx = useEditorSound();
  const [palettes, setPalettes] = useState(INITIAL_SAVED_PALETTES);
  const [paletteIdx, setPaletteIdx] = useState(0);
  const [selectedSlot, setSelectedSlot] = useState(0);
  const [menuOpen, setMenuOpen] = useState(ctx.variant === 'menu');
  const [pickerOpen, setPickerOpen] = useState(false);
  const [probEditorOpen, setProbEditorOpen] = useState(false);
  const [notice, setNotice] = useState('按数字键 1-9 切换槽位；再次点击已激活槽位可打开方块选取器或概率面板');

  const activePalette = palettes[paletteIdx] ?? palettes[0];
  const activeSlotItem = activePalette.slots[selectedSlot];

  useEffect(() => {
    const onKey = (e: KeyboardEvent): void => {
      if (e.key >= '1' && e.key <= '9') {
        const idx = Number(e.key) - 1;
        setSelectedSlot(idx);
      }
    };
    window.addEventListener('keydown', onKey);
    return () => window.removeEventListener('keydown', onKey);
  }, []);

  const handleSlotClick = (idx: number): void => {
    sfx.click();
    if (idx === selectedSlot) {
      const slot = activePalette.slots[idx];
      if (slot?.type === 'Probability') {
        setProbEditorOpen(true);
        setPickerOpen(false);
        setNotice(`槽位 ${idx + 1} 为加权概率调色板，已打开快捷栏编辑器 (Sy.HotbarActive)`);
      } else {
        setPickerOpen(true);
        setProbEditorOpen(false);
        setNotice(`槽位 ${idx + 1} 为简单方块，已打开方块选取器 (EditorDataPickerModal)`);
      }
      return;
    }
    setSelectedSlot(idx);
    setPickerOpen(false);
    setProbEditorOpen(false);
    setNotice(`已选择槽位 ${idx + 1}`);
  };

  const replaceSlotBlock = (blockId: string): void => {
    sfx.click();
    setPalettes((prev) =>
      prev.map((pal, pi) => {
        if (pi !== paletteIdx) return pal;
        const nextSlots: EditorPaletteItemData[] = pal.slots.map((s, si) =>
          si === selectedSlot ? { type: 'Simple', blockId } : s,
        );
        return { ...pal, slots: nextSlots };
      }),
    );
    setPickerOpen(false);
    setNotice(`已将槽位 ${selectedSlot + 1} 替换为 ${blockId}`);
  };

  const hotbarMenuItems: readonly EditorMenuItemData[] = [
    {
      id: 'select-hotbar',
      label: '选择快捷栏',
      subItems: palettes.map((p, idx) => ({
        id: p.id,
        label: p.name,
        checked: idx === paletteIdx,
        onClick: () => {
          sfx.click();
          setPaletteIdx(idx);
          setNotice(`已切换至快捷栏「${p.name}」`);
        },
      })),
    },
    {
      id: 'save-to',
      label: '保存到快捷栏',
      onClick: () => {
        sfx.click();
        setNotice(`已保存更改到「${activePalette.name}」`);
      },
    },
    {
      id: 'save-as-new',
      label: '另存为新的快捷栏...',
      onClick: () => {
        sfx.click();
        setNotice('已触发另存为新快捷栏模态框 (EditorBlockPaletteOperationModal)');
      },
    },
    { id: 'div', divider: true },
    {
      id: 'manage',
      label: '管理快捷栏',
      onClick: () => {
        sfx.drawerOpen();
        setNotice('已打开多快捷栏管理面板 (Sy.HotbarManagement)');
      },
    },
  ];

  return (
    <EditorTemplateShell
      ctx={ctx}
      title="编辑器中心方块快捷栏"
      subtitle="chrome:hotbar (1-9)"
      compact
      padded
    >
      <div className="ed-panel-frame" style={{ maxWidth: '66rem', padding: '1.2rem', gap: '1rem' }}>
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', flexWrap: 'wrap', gap: '0.6rem' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.6rem' }}>
            <EditorIcon icon="paletteIcon" sizeOverride={2} imageState="active" />
            <EditorText bold variant="primaryActive">
              当前快捷栏：{activePalette.name}
            </EditorText>
            <span className="ed-inline-badge">
              槽位 {selectedSlot + 1} / 9 ({activeSlotItem?.type === 'Probability' ? '加权概率列表' : '简单方块'})
            </span>
          </div>
          <div style={{ position: 'relative' }}>
            <EditorButton
              height={3.2}
              icon="optionsVerticalIconMedium"
              iconSizeOverride={1.4}
              onClick={() => {
                sfx.click();
                setMenuOpen((o) => !o);
              }}
            >
              管理快捷栏菜单
            </EditorButton>
            {menuOpen && (
              <div style={{ position: 'absolute', right: 0, top: 'calc(100% + 0.3rem)', zIndex: 40 }}>
                <EditorMenu items={hotbarMenuItems} onRequestClose={() => setMenuOpen(false)} />
              </div>
            )}
          </div>
        </div>

        <div style={{ display: 'flex', justifyContent: 'center', padding: '0.6rem 0' }}>
          <EditorHotbar
            slots={activePalette.slots}
            selectedIndex={selectedSlot}
            onSelectSlot={handleSlotClick}
            onPrevPalette={() => {
              sfx.click();
              setPaletteIdx((i) => (i - 1 + palettes.length) % palettes.length);
            }}
            onNextPalette={() => {
              sfx.click();
              setPaletteIdx((i) => (i + 1) % palettes.length);
            }}
          />
        </div>

        <EditorText variant="primaryDefault" align="center">
          {notice}
        </EditorText>

        {pickerOpen && (
          <div style={{ display: 'flex', justifyContent: 'center' }}>
            <EditorDataPickerModal
              dataType="Block"
              selectedId={activeSlotItem?.type === 'Simple' ? activeSlotItem.blockId : undefined}
              onDataPicked={replaceSlotBlock}
              onClosed={() => setPickerOpen(false)}
              onMakeList={() => {
                sfx.click();
                setPickerOpen(false);
                setProbEditorOpen(true);
              }}
            />
          </div>
        )}

        {probEditorOpen && activeSlotItem?.type === 'Probability' && (
          <div
            style={{
              display: 'flex',
              flexDirection: 'column',
              gap: '0.6rem',
              padding: '0.8rem',
              backgroundColor: 'var(--primaryBackground3)',
              border: '0.2rem solid var(--panelBorder)',
            }}
          >
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
              <EditorText bold variant="primaryActive">
                槽位 {selectedSlot + 1} 加权概率调色板预览
              </EditorText>
              <EditorIconButton icon="closeIconMedium" onClick={() => setProbEditorOpen(false)} />
            </div>
            <div style={{ display: 'flex', alignItems: 'center', gap: '1rem', flexWrap: 'wrap' }}>
              <EditorPaletteItem data={activeSlotItem} size={5.2} />
              <div style={{ display: 'flex', flexDirection: 'column', gap: '0.35rem', flex: 1 }}>
                {activeSlotItem.blocks.map((b) => (
                  <div key={b.blockId} style={{ display: 'flex', alignItems: 'center', gap: '0.6rem' }}>
                    <EditorDataImage value={b.blockId} type="Block" size={2.2} hasBorder />
                    <EditorText variant="primaryActive" style={{ flex: 1 }}>{b.blockId}</EditorText>
                    <span className="ed-inline-badge">权重 {b.weight}%</span>
                  </div>
                ))}
              </div>
            </div>
          </div>
        )}
      </div>
    </EditorTemplateShell>
  );
}

/* ============================================================================
 * 7. editor.tool_rail — Editor Left Modal Tool Rail (KK / YK)
 * ========================================================================== */

export function EditorToolRailTemplate({
  ctx,
}: {
  readonly ctx: T2TemplateRenderContext;
}): React.ReactElement {
  const sfx = useEditorSound();
  const [selectedTool, setSelectedTool] = useState('selection');
  const [tutorialMode, setTutorialMode] = useState(ctx.variant === 'tutorial');
  const [stagingHidden, setStagingHidden] = useState(ctx.variant === 'staging');
  const [extExpanded, setExtExpanded] = useState(true);
  const [railHovered, setRailHovered] = useState(false);

  const visibleCoreTools = tutorialMode ? [WORKSPACE_CORE_TOOLS[0]] : WORKSPACE_CORE_TOOLS;
  const activeToolObj = [...WORKSPACE_CORE_TOOLS, ...WORKSPACE_EXT_TOOLS].find((t) => t.id === selectedTool);

  return (
    <EditorTemplateShell
      ctx={ctx}
      title="编辑器左侧模态工具栏"
      subtitle="chrome:tool-rail"
      compact
      toolbarExtra={
        <div className="ed-tpl-toolbar__group">
          <button
            type="button"
            className={['ed-tpl-chip', tutorialMode ? 'ed-tpl-chip--accent' : undefined].filter(Boolean).join(' ')}
            onClick={() => {
              sfx.click();
              setTutorialMode((v) => !v);
              setSelectedTool('selection');
            }}
          >
            {tutorialMode ? '教程限制 (仅选择工具)' : '完整工具集'}
          </button>
          <button
            type="button"
            className={['ed-tpl-chip', stagingHidden ? 'ed-tpl-chip--warn' : undefined].filter(Boolean).join(' ')}
            onClick={() => {
              sfx.click();
              setStagingHidden((v) => !v);
            }}
          >
            {stagingHidden ? 'Staging 模式：工具栏已隐藏' : 'Staging 模式：关'}
          </button>
        </div>
      }
    >
      <div style={{ display: 'flex', flex: 1, minHeight: 0 }}>
        {!stagingHidden && (
          <div
            style={{
              display: 'flex',
              flexDirection: 'column',
              backgroundColor: 'var(--panelBackground)',
              borderRight: '0.2rem solid var(--panelBorder)',
              padding: '0.4rem',
              gap: '0.5rem',
            }}
            onMouseEnter={() => setRailHovered(true)}
            onMouseLeave={() => setRailHovered(false)}
          >
            <EditorText
              variant="primaryMute"
              align="center"
              style={{ fontSize: 'calc(var(--editorFontSize) * 0.68)' }}
            >
              核心
            </EditorText>
            <EditorToolRail
              tools={visibleCoreTools}
              selectedToolId={selectedTool}
              onSelectTool={(id) => {
                sfx.click();
                setSelectedTool(id);
              }}
            />

            {!tutorialMode && (
              <>
                <EditorDivider />
                <button
                  type="button"
                  className="ed-tpl-chip"
                  style={{ justifyContent: 'center' }}
                  onClick={() => {
                    sfx.click();
                    setExtExpanded((v) => !v);
                  }}
                >
                  {extExpanded ? '扩展 ▾' : '扩展 ▸'}
                </button>
                {extExpanded && (
                  <EditorToggleContainer
                    value={selectedTool}
                    onChange={(id) => {
                      sfx.click();
                      setSelectedTool(id);
                    }}
                    enablePagination
                    pageSize={2}
                    scrollToChangePages
                    hideEntryLabels
                    items={WORKSPACE_EXT_TOOLS.map((t) => ({
                      id: t.id,
                      label: t.label,
                      icon: t.icon,
                    }))}
                  />
                )}
              </>
            )}
          </div>
        )}

        <div className="ed-viewport-stage" style={{ padding: '1.6rem', justifyContent: 'center', alignItems: 'center' }}>
          <div className="ed-panel-frame" style={{ maxWidth: '42rem', padding: '1.2rem', gap: '0.7rem' }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.6rem' }}>
              <EditorIcon icon={activeToolObj?.icon ?? 'marqueeIcon'} sizeOverride={2.4} imageState="active" />
              <EditorText bold variant="primaryActive">
                当前激活模态工具：{activeToolObj?.label ?? '无'}
              </EditorText>
            </div>
            <EditorDivider />
            <EditorText variant="primaryDefault">
              工具栏悬停自动展开状态：{railHovered ? '已悬停（自动展开左侧 ToolDrawer）' : '未悬停'}
            </EditorText>
            <EditorText variant="primaryMute" style={{ fontSize: 'calc(var(--editorFontSize) * 0.82)' }}>
              支持核心工具组 (minecraft:core) 与可折叠/滚轮翻页扩展工具组；Staging 演练期间自动隐藏。
            </EditorText>
          </div>
        </div>
      </div>
    </EditorTemplateShell>
  );
}

/* ============================================================================
 * 8. editor.status_bar — Editor Bottom Status Bar (eX / JK)
 * ========================================================================== */

export function EditorStatusBarTemplate({
  ctx,
}: {
  readonly ctx: T2TemplateRenderContext;
}): React.ReactElement {
  const sfx = useEditorSound();
  const [liveTick, setLiveTick] = useState(true);
  const [fps, setFps] = useState(60);
  const [frameMs, setFrameMs] = useState(16.4);
  const [serverMs, setServerMs] = useState(4.1);
  const [gpuMs, setGpuMs] = useState(5.9);
  const [memMb, setMemMb] = useState(518);
  const [playerX, setPlayerX] = useState(128);
  const [targetBlock, setTargetBlock] = useState('minecraft:grass_block');
  const [biome, setBiome] = useState('plains');

  useEffect(() => {
    if (!liveTick) return;
    const id = window.setInterval(() => {
      setFps(58 + Math.floor(Math.random() * 4));
      setFrameMs(Number((15.8 + Math.random() * 1.4).toFixed(1)));
      setServerMs(Number((3.6 + Math.random() * 1.2).toFixed(1)));
      setGpuMs(Number((5.2 + Math.random() * 1.5).toFixed(1)));
      setMemMb(512 + Math.floor(Math.random() * 18));
    }, 1000);
    return () => window.clearInterval(id);
  }, [liveTick]);

  const items: readonly EditorStatusBarItemData[] = [
    {
      id: 'sb-player',
      barAlignment: 'Left',
      icon: 'moveIcon',
      text: `XYZ: [Style:coord1]${playerX}[/Style], [Style:coord2]72[/Style], [Style:coord3]-45[/Style]`,
      tooltip: 'editor.projectInfo.playerQuery.position',
    },
    {
      id: 'sb-block',
      barAlignment: 'Left',
      icon: 'blocksIcon',
      text: `[Block:${targetBlock}] · [Style:confirm]${biome}[/Style]`,
      tooltip: 'editor.projectInfo.playerQuery.targetBlock / targetBiome',
    },
    {
      id: 'sb-perf',
      barAlignment: 'Right',
      icon: 'debugIcon',
      text: `${fps} FPS · ${frameMs}ms · ${memMb}MB`,
      tooltip: 'editor.projectInfo.systemQuery',
    },
  ];

  return (
    <EditorTemplateShell
      ctx={ctx}
      title="编辑器底部状态栏"
      subtitle="chrome:status-bar"
      compact
      toolbarExtra={
        <div className="ed-tpl-toolbar__group">
          <button
            type="button"
            className={['ed-tpl-chip', liveTick ? 'ed-tpl-chip--active' : undefined].filter(Boolean).join(' ')}
            onClick={() => {
              sfx.click();
              setLiveTick((t) => !t);
            }}
          >
            {liveTick ? '实时遥测刷新：开' : '实时遥测刷新：暂停'}
          </button>
          <button
            type="button"
            className="ed-tpl-chip"
            onClick={() => {
              sfx.click();
              setPlayerX((x) => x + 8);
              setTargetBlock((b) => (b === 'minecraft:grass_block' ? 'minecraft:diamond_block' : 'minecraft:grass_block'));
              setBiome((bm) => (bm === 'plains' ? 'cherry_grove' : 'plains'));
            }}
          >
            模拟移动玩家坐标
          </button>
        </div>
      }
    >
      <div style={{ display: 'flex', flexDirection: 'column', flex: 1 }}>
        <div className="ed-viewport-stage" style={{ padding: '1.6rem', justifyContent: 'center', alignItems: 'center' }}>
          <div className="ed-panel-frame" style={{ maxWidth: '58rem', padding: '1.2rem', gap: '0.8rem' }}>
            <EditorText bold variant="primaryActive">
              状态栏富文本标记实时解析 (EditorTextMarkup / GP)
            </EditorText>
            <EditorDivider />
            <EditorTextMarkup
              text={`当前系统查询: [Info:FPS] / [Info:FrameTime] / [Info:ServerTime] / [Info:GPUTime] / [Info:Memory][NewLine]目标方块与群系: [Block:${targetBlock}] ([Style:confirm]${biome}[/Style])`}
              infoValues={{
                FPS: `${fps} FPS`,
                FrameTime: `${frameMs} ms`,
                ServerTime: `${serverMs} ms`,
                GPUTime: `${gpuMs} ms`,
                Memory: `${memMb} MB`,
              }}
            />
            <EditorTextField
              title="自定义目标方块 ID"
              value={targetBlock}
              onChange={setTargetBlock}
            />
          </div>
        </div>
        <EditorStatusBar items={items} />
      </div>
    </EditorTemplateShell>
  );
}
