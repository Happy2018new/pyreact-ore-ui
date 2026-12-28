import React, { useEffect, useMemo, useState } from 'react';
import {
  EDITOR_UI_ZOOM_LEVELS,
  EditorButton,
  EditorCheckbox,
  EditorDataImage,
  EditorDataPickerModal,
  EditorDataTable,
  EditorDivider,
  EditorDropdown,
  EditorExpander,
  EditorIcon,
  EditorIconButton,
  EditorImage,
  EditorKeycapBadge,
  EditorMenu,
  EditorNumberInput,
  EditorPaletteItem,
  EditorPanelContentHeader,
  EditorRemotePane,
  EditorTabContainer,
  EditorTagContainer,
  EditorText,
  EditorTextField,
  EditorTextMarkup,
  EditorVector3Input,
  EditorWindowPanel,
  type EditorPaletteItemData,
  type EditorTabItem,
  type EditorToastLevel,
  type EditorWeightedBlock,
} from '../../components/editor';
import type { EditorBuiltinThemeKey, EditorUiZoomLevel } from '../../generated/editor_themes';
import type { T2TemplateRenderContext } from '../types';
import {
  ALL_30_REMOTE_PROPERTY_ITEMS,
  EDITOR_THEME_CHOICES,
  INITIAL_DETAILED_LOGS,
  INITIAL_RICH_STRUCTURES,
  INITIAL_SAVED_PALETTES,
  OFFICIAL_TEST_IMAGE,
  EditorTemplateShell,
  extractThemeFromVariant,
  useEditorSound,
  type EditorDetailedLogEntry,
  type EditorRichStructureItem,
  type EditorSavedPalette,
} from './shared';

/* ============================================================================
 * 9. editor.panel.ui_settings — UI Settings Panel (Standalone & Proxy Pane)
 * ========================================================================== */

const FONT_SIZE_OPTIONS = [50, 75, 100, 125, 150, 175, 200] as const;

export function EditorPanelUiSettingsTemplate({
  ctx,
}: {
  readonly ctx: T2TemplateRenderContext;
}): React.ReactElement {
  const sfx = useEditorSound();
  const [themeKey, setThemeKey] = useState<EditorBuiltinThemeKey>(() =>
    extractThemeFromVariant(ctx.variant),
  );
  const [uiZoom, setUiZoom] = useState<EditorUiZoomLevel>(100);
  const [fontZoom, setFontZoom] = useState<number>(100);
  const [suppressBadges, setSuppressBadges] = useState(false);
  const [activeBadgeCount, setActiveBadgeCount] = useState(4);
  const [proxyMode, setProxyMode] = useState(ctx.variant === 'proxy');
  const [statusLog, setStatusLog] = useState('更改主题或缩放将立即实时生效。');

  const settingsForm = (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '0.9rem' }}>
      <EditorDropdown
        title="用户界面缩放 (allowedZoomLevels)"
        value={uiZoom}
        options={EDITOR_UI_ZOOM_LEVELS.map((z) => ({ value: z, label: `${z}%` }))}
        onChange={(next) => {
          sfx.click();
          setUiZoom(next);
          setStatusLog(`已设置用户界面缩放：${next}%`);
        }}
      />

      <EditorDropdown
        title="字体大小 (fontZoom)"
        value={fontZoom}
        options={FONT_SIZE_OPTIONS.map((f) => ({ value: f, label: `${f}%` }))}
        onChange={(next) => {
          sfx.click();
          setFontZoom(next);
          setStatusLog(`已设置编辑器字体大小：${next}%`);
        }}
      />

      <EditorDropdown
        title="颜色主题 (currentThemeId)"
        value={themeKey}
        options={EDITOR_THEME_CHOICES.map((t) => ({ value: t.key, label: `${t.label} (${t.key})` }))}
        onChange={(next) => {
          sfx.click();
          setThemeKey(next);
          setStatusLog(`已切换至主题：${next}`);
        }}
      />

      <EditorDivider />

      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
        <EditorText bold variant="primaryActive">
          新内容标记 (editor.contentBadge)
        </EditorText>
        <span className="ed-inline-badge">
          当前活跃标记：{suppressBadges ? 0 : activeBadgeCount}
        </span>
      </div>

      <EditorCheckbox
        title="忽略新内容标记"
        description="切换后，通知标记不会显示在新内容上。"
        value={suppressBadges}
        onChange={(next) => {
          sfx.click();
          setSuppressBadges(next);
          setStatusLog(next ? '已抑制新内容通知标记' : '已恢复显示新内容通知标记');
        }}
      />

      <div style={{ display: 'flex', gap: '0.6rem', flexWrap: 'wrap' }}>
        <EditorButton
          icon="clearIcon"
          iconSizeOverride={1.6}
          onClick={() => {
            sfx.click();
            setActiveBadgeCount(0);
            setStatusLog('已执行 clearAllBadges()，清除了所有新教程通知标记。');
          }}
        >
          清除内容标记
        </EditorButton>
        <EditorButton
          variant="secondary"
          icon="reloadIcon"
          iconSizeOverride={1.6}
          onClick={() => {
            sfx.click();
            setSuppressBadges(false);
            setActiveBadgeCount(4);
            setStatusLog('已执行 restoreAllBadges()，恢复了 4 项新内容通知标记。');
          }}
        >
          恢复新内容标记
        </EditorButton>
      </div>

      <EditorText variant="primaryMute" style={{ fontSize: 'calc(var(--editorFontSize) * 0.82)' }}>
        状态：{statusLog}
      </EditorText>
    </div>
  );

  return (
    <EditorTemplateShell
      ctx={ctx}
      title="UI 设置面板"
      subtitle="editor:paneClient:uiSettings"
      themeKey={themeKey}
      onThemeKeyChange={setThemeKey}
      zoom={uiZoom}
      onZoomChange={setUiZoom}
      compact
      padded
      toolbarExtra={
        <button
          type="button"
          className={['ed-tpl-chip', proxyMode ? 'ed-tpl-chip--accent' : undefined].filter(Boolean).join(' ')}
          onClick={() => {
            sfx.click();
            setProxyMode((m) => !m);
          }}
        >
          {proxyMode ? '模式：Settings 远程代理 (ProxyPane)' : '模式：独立面板 (Sy.UISettings)'}
        </button>
      }
    >
      <div className="ed-panel-frame" style={{ maxWidth: '52rem' }}>
        <EditorPanelContentHeader
          title={proxyMode ? '设置 (editor:pane:settings)' : 'UI 设置'}
          icon="settingsIcon"
          infoTooltip="设置编辑器缩放、字体大小、主题与新内容通知标记。"
          badgeText={activeBadgeCount > 0 && !suppressBadges ? 'NEW' : undefined}
        />
        <div
          className="ed-panel-scroll"
          style={{ fontSize: `calc(var(--editorFontSize) * ${fontZoom / 100})` }}
        >
          {proxyMode ? (
            <EditorExpander title="UI 设置 (Iy.UISettings 嵌入式代理)" icon="paletteIcon" defaultExpanded>
              {settingsForm}
            </EditorExpander>
          ) : (
            settingsForm
          )}
        </div>
      </div>
    </EditorTemplateShell>
  );
}

/* ============================================================================
 * 10. editor.panel.control_help — Controls Help Panel & Tool Sub-Drawer
 * ========================================================================== */

type WasdBreakpoint = 'wide' | 'compact' | 'narrow';
type ActiveHelpTool = 'selection' | 'brush' | 'paste' | 'none';

const TOOL_BINDINGS_MAP: Readonly<
  Record<
    ActiveHelpTool,
    { readonly title: string; readonly bindings: readonly { readonly action: string; readonly keys: readonly string[] }[] }
  >
> = {
  selection: {
    title: '选择工具',
    bindings: [
      { action: '创建 / 拖动选区', keys: ['左键拖动'] },
      { action: '向选区添加区域', keys: ['Shift', '左键'] },
      { action: '填充当前选区', keys: ['Ctrl', 'F'] },
      { action: '删除选区方块', keys: ['Delete'] },
      { action: '清除当前选区', keys: ['Ctrl', 'D'] },
    ],
  },
  brush: {
    title: '画笔工具',
    bindings: [
      { action: '绘制方块笔触', keys: ['按住左键'] },
      { action: '擦除方块', keys: ['Shift', '左键'] },
      { action: '增大画笔半径', keys: [']'] },
      { action: '减小画笔半径', keys: ['['] },
      { action: '取色器采样方块', keys: ['鼠标中键'] },
    ],
  },
  paste: {
    title: '结构粘贴预览',
    bindings: [
      { action: '确认放置结构', keys: ['左键'] },
      { action: '绕 Y 轴顺时针旋转 90°', keys: ['R'] },
      { action: '水平镜像翻转', keys: ['M'] },
      { action: '取消粘贴预览', keys: ['ESC'] },
    ],
  },
  none: {
    title: '无工具',
    bindings: [],
  },
};

export function EditorPanelControlHelpTemplate({
  ctx,
}: {
  readonly ctx: T2TemplateRenderContext;
}): React.ReactElement {
  const sfx = useEditorSound();
  const [bp, setBp] = useState<WasdBreakpoint>(() => {
    if (ctx.variant === 'compact') return 'compact';
    if (ctx.variant === 'narrow' || ctx.narrow) return 'narrow';
    return 'wide';
  });
  const [activeTool, setActiveTool] = useState<ActiveHelpTool>('selection');
  const [showToolDrawer, setShowToolDrawer] = useState(true);
  const [kbJumpToast, setKbJumpToast] = useState<string | null>(null);

  const openKbSection = (section: string): void => {
    sfx.click();
    setKbJumpToast(`已请求打开键盘设置模态框 (EditorKeyboardSettings) → 定位至「${section}」上下文`);
  };

  const toolData = TOOL_BINDINGS_MAP[activeTool];

  return (
    <EditorTemplateShell
      ctx={ctx}
      title="控制帮助面板与工具控制子抽屉"
      subtitle="editor:paneClient:controlHelp"
      padded
      toolbarExtra={
        <div className="ed-tpl-toolbar__group">
          {([
            ['wide', '宽布局 (>25rem)'],
            ['compact', '紧凑 (>20rem)'],
            ['narrow', '窄布局'],
          ] as const).map(([key, label]) => (
            <button
              key={key}
              type="button"
              className={['ed-tpl-chip', bp === key ? 'ed-tpl-chip--accent' : undefined].filter(Boolean).join(' ')}
              onClick={() => {
                sfx.click();
                setBp(key);
              }}
            >
              {label}
            </button>
          ))}
          <button
            type="button"
            className={['ed-tpl-chip', showToolDrawer ? 'ed-tpl-chip--active' : undefined].filter(Boolean).join(' ')}
            onClick={() => {
              showToolDrawer ? sfx.drawerClose() : sfx.drawerOpen();
              setShowToolDrawer((v) => !v);
            }}
          >
            工具子抽屉
          </button>
        </div>
      }
    >
      <div
        className="ed-panel-frame--split"
        style={{
          maxWidth: bp === 'narrow' ? '34rem' : bp === 'compact' ? '56rem' : '82rem',
          flexDirection: bp === 'narrow' ? 'column' : 'row',
        }}
      >
        {/* Main Universal Controls Pane */}
        <div className="ed-panel-main">
          <EditorPanelContentHeader
            title="控制帮助"
            icon="controlHelpIcon"
            badgeText="NEW"
            infoTooltip="在工具模式中显示通用控制和当前工具的专属控制。所显示的控制会反映当前的按键绑定。"
          />
          <div className="ed-panel-scroll">
            {kbJumpToast && (
              <div
                style={{
                  padding: '0.5rem 0.7rem',
                  backgroundColor: 'var(--primaryBackground4)',
                  border: '0.2rem solid var(--info1)',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'space-between',
                  gap: '0.6rem',
                }}
              >
                <EditorText variant="primaryActive" style={{ fontSize: 'calc(var(--editorFontSize) * 0.8)' }}>
                  {kbJumpToast}
                </EditorText>
                <EditorIconButton icon="closeIconMedium" sizeOverride={1.2} onClick={() => setKbJumpToast(null)} />
              </div>
            )}

            {/* Responsive WASD Movement Keycap Visualizer */}
            <div className="ed-wasd-grid">
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                <EditorText bold variant="primaryActive">
                  视区摄像机移动 ({bp === 'wide' ? 'Wide' : bp === 'compact' ? 'Compact' : 'Narrow'})
                </EditorText>
                <EditorIconButton
                  icon="settingsIcon"
                  sizeOverride={1.4}
                  title="打开键盘设置 (视区)"
                  onClick={() => openKbSection('视区')}
                />
              </div>

              <div className={`ed-wasd-layout--${bp}`}>
                <div className="ed-wasd-cluster">
                  <div className="ed-wasd-row">
                    <EditorKeycapBadge label="Q ↓" variant="secondary" />
                    <EditorKeycapBadge label="W ↑" />
                    <EditorKeycapBadge label="E ↑" variant="secondary" />
                  </div>
                  <div className="ed-wasd-row">
                    <EditorKeycapBadge label="A ←" />
                    <EditorKeycapBadge label="S ↓" />
                    <EditorKeycapBadge label="D →" />
                  </div>
                  <EditorText variant="primaryMute" style={{ fontSize: 'calc(var(--editorFontSize) * 0.76)' }}>
                    XZ 水平 / QE 升降
                  </EditorText>
                </div>

                <div className="ed-wasd-cluster">
                  <EditorKeycapBadge label="右键按住" />
                  <EditorText variant="primaryMute" style={{ fontSize: 'calc(var(--editorFontSize) * 0.76)' }}>
                    旋转摄像机 / 解锁移动
                  </EditorText>
                </div>

                <div className="ed-wasd-cluster">
                  <div className="ed-wasd-row">
                    <EditorKeycapBadge label="中键拖动" />
                    <EditorKeycapBadge label="滚轮" />
                  </div>
                  <EditorText variant="primaryMute" style={{ fontSize: 'calc(var(--editorFontSize) * 0.76)' }}>
                    平移摄像机 / 视距缩放
                  </EditorText>
                </div>
              </div>
            </div>

            {/* Universal Controls Expanders */}
            <EditorExpander
              title="全局项目快捷方式"
              icon="worldIcon"
              defaultExpanded
              headerContent={
                <EditorIconButton
                  icon="settingsIcon"
                  sizeOverride={1.3}
                  title="编辑全局项目绑定"
                  onClick={() => openKbSection('项目')}
                />
              }
            >
              {[
                { label: '切换工具 / 十字准线模式', keys: ['Ctrl', 'Tab'] },
                { label: '撤销 / 重做', keys: ['Ctrl+Z', 'Ctrl+Y'] },
                { label: '打开斜杠命令控制台', keys: ['/'] },
              ].map((b) => (
                <div key={b.label} className="ed-control-binding-row">
                  <EditorText variant="primaryDefault">{b.label}</EditorText>
                  <div style={{ display: 'flex', gap: '0.3rem' }}>
                    {b.keys.map((k) => (
                      <EditorKeycapBadge key={k} label={k} />
                    ))}
                  </div>
                </div>
              ))}
            </EditorExpander>

            <EditorExpander
              title="工具模式控制"
              icon="brushIcon"
              defaultExpanded
              headerContent={
                <EditorIconButton
                  icon="settingsIcon"
                  sizeOverride={1.3}
                  title="编辑工具模式绑定"
                  onClick={() => openKbSection('工具模式')}
                />
              }
            >
              {[
                { label: '切换快捷栏槽位', keys: ['1 - 9'] },
                { label: '激活选择工具', keys: ['Ctrl', 'S'] },
                { label: '激活画笔工具', keys: ['Ctrl', 'B'] },
              ].map((b) => (
                <div key={b.label} className="ed-control-binding-row">
                  <EditorText variant="primaryDefault">{b.label}</EditorText>
                  <div style={{ display: 'flex', gap: '0.3rem' }}>
                    {b.keys.map((k) => (
                      <EditorKeycapBadge key={k} label={k} />
                    ))}
                  </div>
                </div>
              ))}
            </EditorExpander>
          </div>
        </div>

        {/* Trailing Sub-Drawer: Active Tool Controls (Editor.ControlHelp.ToolPane) */}
        {showToolDrawer && (
          <div
            className="ed-panel-trailing"
            data-testid="active-tool-pane"
            style={bp === 'narrow' ? { width: '100%', borderLeft: 'none', borderTop: '0.2rem solid var(--panelBorder)' } : undefined}
          >
            <EditorPanelContentHeader
              title={`${toolData.title} 控制`}
              icon="marqueeIcon"
              expandable={false}
              canDock={false}
              onClose={() => setShowToolDrawer(false)}
            />
            <div className="ed-panel-scroll">
              <EditorDropdown
                title="预览当前工具上下文"
                value={activeTool}
                options={[
                  { value: 'selection', label: '选择工具 (Selection)' },
                  { value: 'brush', label: '画笔工具 (Brush)' },
                  { value: 'paste', label: '结构粘贴预览 (PastePreview)' },
                  { value: 'none', label: '无专属快捷键（空状态）' },
                ]}
                onChange={(v) => {
                  sfx.click();
                  setActiveTool(v);
                }}
              />
              <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
                <EditorText variant="primaryMute" style={{ fontSize: 'calc(var(--editorFontSize) * 0.78)' }}>
                  视区处于活动状态时生效
                </EditorText>
                <EditorIconButton
                  icon="settingsIcon"
                  sizeOverride={1.3}
                  title="打开当前工具键盘设置"
                  onClick={() => openKbSection(toolData.title)}
                />
              </div>
              <EditorDivider />
              {toolData.bindings.length === 0 ? (
                <EditorText variant="primaryMute" align="center" style={{ padding: '1.6rem 0.6rem' }}>
                  当前没有可用的工具专属快捷键。
                </EditorText>
              ) : (
                toolData.bindings.map((item) => (
                  <div key={item.action} className="ed-control-binding-row">
                    <EditorText variant="primaryDefault" style={{ fontSize: 'calc(var(--editorFontSize) * 0.82)' }}>
                      {item.action}
                    </EditorText>
                    <div style={{ display: 'flex', gap: '0.25rem', flexWrap: 'wrap', justifyContent: 'flex-end' }}>
                      {item.keys.map((k) => (
                        <EditorKeycapBadge key={k} label={k} />
                      ))}
                    </div>
                  </div>
                ))
              )}
            </div>
          </div>
        )}
      </div>
    </EditorTemplateShell>
  );
}

/* ============================================================================
 * 11. editor.panel.log — Editor Log Panel (Yq / qq / Zq / Qq)
 * ========================================================================== */

export function EditorPanelLogTemplate({
  ctx,
}: {
  readonly ctx: T2TemplateRenderContext;
}): React.ReactElement {
  const sfx = useEditorSound();
  const [entries, setEntries] = useState<readonly EditorDetailedLogEntry[]>(() =>
    ctx.mockPreset === 'empty' ? [] : INITIAL_DETAILED_LOGS,
  );
  const [selectedTag, setSelectedTag] = useState<string>('ALL');
  const [levels, setLevels] = useState<Record<EditorToastLevel, boolean>>({
    Info: true,
    Warning: true,
    Error: true,
    Debug: true,
  });
  const [autoScroll, setAutoScroll] = useState(true);
  const [copiedId, setCopiedId] = useState<string | null>(null);

  const allTags = useMemo(() => {
    const s = new Set<string>(['Core', 'Tools', 'Scripting', 'Structures']);
    entries.forEach((e) => e.tags.forEach((t) => s.add(t)));
    return ['ALL', ...s];
  }, [entries]);

  const filtered = useMemo(
    () =>
      entries.filter((e) => {
        if (!levels[e.level]) return false;
        if (selectedTag !== 'ALL' && !e.tags.includes(selectedTag)) return false;
        return true;
      }),
    [entries, levels, selectedTag],
  );

  const pushSample = (level: EditorToastLevel): void => {
    level === 'Error' ? sfx.reject() : sfx.click();
    const now = new Date();
    const ts = now.toTimeString().slice(0, 8);
    const sampleMap: Record<EditorToastLevel, { tag: string; msg: string }> = {
      Info: { tag: 'Core', msg: '已同步 16×16 区块网格与属性面板状态。' },
      Warning: { tag: 'Tools', msg: '粘贴预览超出世界建筑高度限制 (Y > 319)，已自动裁剪。' },
      Error: { tag: 'Scripting', msg: '脚本扩展抛出了未处理异常：TypeError in brushStroke().' },
      Debug: { tag: 'Core', msg: 'dispatchDataStoreEvent(UpdatePropertyItem) 耗时 0.8ms。' },
    };
    const pick = sampleMap[level];
    setEntries((prev) => [
      ...prev,
      { id: `log-${Date.now()}-${Math.random()}`, timestamp: ts, level, tags: [pick.tag], message: pick.msg },
    ]);
  };

  return (
    <EditorTemplateShell
      ctx={ctx}
      title="编辑器日志面板"
      subtitle="editor:paneClient:log"
      compact
      padded
      toolbarExtra={
        <div className="ed-tpl-toolbar__group">
          {(['Info', 'Warning', 'Error', 'Debug'] as const).map((lvl) => (
            <button key={lvl} type="button" className="ed-tpl-chip" onClick={() => pushSample(lvl)}>
              + 模拟 {lvl}
            </button>
          ))}
        </div>
      }
    >
      <div className="ed-panel-frame" style={{ maxWidth: '76rem' }}>
        <EditorPanelContentHeader
          title="日志面板"
          icon="debugIcon"
          infoTooltip="展开并可见时自动抑制视区浮层日志通知条 (EditorLogToast)。"
        />

        {/* Filter Bar */}
        <div
          style={{
            display: 'flex',
            alignItems: 'center',
            gap: '0.8rem',
            flexWrap: 'wrap',
            padding: '0.6rem 0.8rem',
            backgroundColor: 'var(--primaryBackground3)',
            borderBottom: '0.2rem solid var(--panelBorder)',
          }}
        >
          <div style={{ width: '15rem' }}>
            <EditorDropdown
              value={selectedTag}
              options={allTags.map((t) => ({ value: t, label: t === 'ALL' ? '筛选来源：全部' : `标签：${t}` }))}
              onChange={(v) => {
                sfx.click();
                setSelectedTag(v);
              }}
            />
          </div>

          <EditorButton
            height={3.2}
            icon="trashCanIcon"
            iconSizeOverride={1.6}
            onClick={() => {
              sfx.click();
              setEntries([]);
            }}
          >
            清除
          </EditorButton>

          <EditorDivider vertical />

          {([
            ['Info', '信息'],
            ['Warning', '警告'],
            ['Error', '错误'],
            ['Debug', '调试'],
          ] as const).map(([lvl, label]) => (
            <EditorCheckbox
              key={lvl}
              title={label}
              value={levels[lvl]}
              size={2.2}
              onChange={(v) => {
                sfx.click();
                setLevels((p) => ({ ...p, [lvl]: v }));
              }}
            />
          ))}

          <div style={{ marginLeft: 'auto' }}>
            <EditorCheckbox
              title="自动滚动"
              value={autoScroll}
              size={2.2}
              onChange={(v) => {
                sfx.click();
                setAutoScroll(v);
              }}
            />
          </div>
        </div>

        {/* Log Rows */}
        <div
          style={{
            display: 'flex',
            flexDirection: 'column',
            minHeight: '22rem',
            maxHeight: '30rem',
            overflowY: 'auto',
            backgroundColor: 'var(--primaryBackground4)',
            padding: '0.5rem',
            gap: '0.35rem',
          }}
        >
          {filtered.length === 0 ? (
            <EditorText variant="primaryMute" align="center" style={{ padding: '2rem' }}>
              当前筛选条件下暂无日志记录。
            </EditorText>
          ) : (
            filtered.map((entry) => {
              const icon =
                entry.level === 'Error'
                  ? 'errorIcon'
                  : entry.level === 'Warning'
                    ? 'warningIcon'
                    : entry.level === 'Debug'
                      ? 'debugIcon'
                      : 'informationIcon';
              const color =
                entry.level === 'Error'
                  ? 'var(--error)'
                  : entry.level === 'Warning'
                    ? 'var(--warning)'
                    : entry.level === 'Debug'
                      ? 'var(--primaryMute)'
                      : 'var(--info1)';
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
                  <EditorIcon icon={icon} sizeOverride={1.8} maskColor={color} />
                  <span className="ed-inline-badge">{entry.timestamp}</span>
                  {entry.tags.map((t) => (
                    <span key={t} className="ed-inline-badge">
                      {t}
                    </span>
                  ))}
                  <div style={{ flex: 1, minWidth: 0 }}>
                    <EditorTextMarkup text={entry.message} />
                  </div>
                  <EditorIconButton
                    icon={copiedId === entry.id ? 'checkmarkIconMedium' : 'copyIcon'}
                    sizeOverride={1.5}
                    title="将消息复制到剪贴板"
                    onClick={() => {
                      sfx.click();
                      setCopiedId(entry.id);
                      window.setTimeout(() => setCopiedId(null), 1200);
                    }}
                  />
                </div>
              );
            })
          )}
        </div>
      </div>
    </EditorTemplateShell>
  );
}

/* ============================================================================
 * 12. editor.panel.structures — Structure Library & Structure Details Sub-Drawer
 * ========================================================================== */

type StructureSortMode = 'Atoz' | 'Ztoa' | 'BySource' | 'ByTags';

export function EditorPanelStructuresTemplate({
  ctx,
}: {
  readonly ctx: T2TemplateRenderContext;
}): React.ReactElement {
  const sfx = useEditorSound();
  const [structures, setStructures] = useState<readonly EditorRichStructureItem[]>(() =>
    ctx.mockPreset === 'empty' ? [] : INITIAL_RICH_STRUCTURES,
  );
  const [selectedId, setSelectedId] = useState<string>(INITIAL_RICH_STRUCTURES[0].id);
  const [checkedIds, setCheckedIds] = useState<readonly string[]>([]);
  const [viewMode, setViewMode] = useState<'Grid' | 'List'>('Grid');
  const [cardSize, setCardSize] = useState<'Small' | 'Medium' | 'Large'>('Medium');
  const [sortMode, setSortMode] = useState<StructureSortMode>('Atoz');
  const [search, setSearch] = useState('');
  const [tagFilter, setTagFilter] = useState<string>('ALL');
  const [detailsOpen, setDetailsOpen] = useState(!ctx.narrow);
  const [statusNotice, setStatusNotice] = useState('拖拽结构卡片至 3D 视区可自动复制至剪贴板并激活粘贴预览。');

  const allTags = useMemo(() => {
    const s = new Set<string>();
    structures.forEach((st) => st.tags.forEach((t) => s.add(t)));
    return ['ALL', ...s];
  }, [structures]);

  const filtered = useMemo(() => {
    const q = search.trim().toLowerCase();
    const list = structures.filter((st) => {
      if (tagFilter !== 'ALL' && !st.tags.includes(tagFilter)) return false;
      if (
        q &&
        !st.displayName.toLowerCase().includes(q) &&
        !st.id.toLowerCase().includes(q) &&
        !st.fileName.toLowerCase().includes(q)
      ) {
        return false;
      }
      return true;
    });
    if (sortMode === 'Atoz') list.sort((a, b) => a.displayName.localeCompare(b.displayName, 'zh-CN'));
    else if (sortMode === 'Ztoa') list.sort((a, b) => b.displayName.localeCompare(a.displayName, 'zh-CN'));
    else if (sortMode === 'BySource') list.sort((a, b) => a.source.localeCompare(b.source));
    else list.sort((a, b) => (a.tags[0] ?? '').localeCompare(b.tags[0] ?? '', 'zh-CN'));
    return list;
  }, [structures, search, tagFilter, sortMode]);

  const selectedStruct = structures.find((s) => s.id === selectedId) ?? filtered[0] ?? null;

  const toggleCheck = (id: string): void => {
    sfx.click();
    setCheckedIds((prev) => (prev.includes(id) ? prev.filter((x) => x !== id) : [...prev, id]));
  };

  const updateSelected = (patch: Partial<EditorRichStructureItem>): void => {
    if (!selectedStruct) return;
    setStructures((prev) => prev.map((s) => (s.id === selectedStruct.id ? { ...s, ...patch } : s)));
  };

  const createNewFromSource = (originLabel: string): void => {
    sfx.click();
    const num = structures.length + 1;
    const created: EditorRichStructureItem = {
      id: `mystruct:new_structure_${num}`,
      displayName: `${originLabel}结构 #${num}`,
      namespace: 'mystruct',
      fileName: `new_structure_${num}.mcstructure`,
      source: 'project',
      isReadOnly: false,
      includeInExports: true,
      size: { x: 8, y: 6, z: 8 },
      origin: { x: 0, y: 0, z: 0 },
      tags: ['新建'],
      blockCounts: [{ blockId: 'minecraft:stone', count: 120 }],
    };
    setStructures((prev) => [created, ...prev]);
    setSelectedId(created.id);
    setStatusNotice(`已创建结构「${created.displayName}」`);
  };

  return (
    <EditorTemplateShell
      ctx={ctx}
      title="建筑 / 结构库面板与结构详情子抽屉"
      subtitle="editor:paneClient:structures"
      padded
      toolbarExtra={
        <button
          type="button"
          className={['ed-tpl-chip', detailsOpen ? 'ed-tpl-chip--active' : undefined].filter(Boolean).join(' ')}
          onClick={() => {
            detailsOpen ? sfx.drawerClose() : sfx.drawerOpen();
            setDetailsOpen((v) => !v);
          }}
        >
          结构详情子抽屉 (detailPanel)
        </button>
      }
    >
      <div className="ed-panel-frame--split" style={{ flexDirection: ctx.narrow ? 'column' : 'row' }}>
        {/* Left Main Structure List/Grid */}
        <div className="ed-panel-main">
          <EditorPanelContentHeader
            title="建筑"
            icon="structureIcon"
            infoTooltip="结构是可重复使用的保存选项，可拖拽放置或通过游戏内 /structure 命令加载。"
          />
          <div className="ed-panel-scroll">
            {/* Creation / IO + Batch Actions */}
            <div style={{ display: 'flex', gap: '0.4rem', flexWrap: 'wrap', alignItems: 'center' }}>
              <EditorButton height={3} icon="plusIcon" iconSizeOverride={1.4} variant="confirmation" onClick={() => createNewFromSource('选区')}>
                从选区新建
              </EditorButton>
              <EditorButton height={3} icon="clipboardIcon" iconSizeOverride={1.4} onClick={() => createNewFromSource('剪贴板')}>
                从剪贴板新建
              </EditorButton>
              <EditorButton height={3} icon="exportIcon" iconSizeOverride={1.4} onClick={() => { sfx.click(); setStatusNotice('已触发导出 .mcstructure 文件。'); }}>
                导出
              </EditorButton>
              <EditorButton height={3} icon="folderOpenIcon" iconSizeOverride={1.4} onClick={() => { sfx.click(); setStatusNotice('已触发导入外部 .mcstructure 文件。'); }}>
                导入
              </EditorButton>
            </div>

            {/* Search / Sort / Tag / View Toolbar */}
            <div style={{ display: 'flex', gap: '0.5rem', flexWrap: 'wrap', alignItems: 'center' }}>
              <div style={{ flex: 1, minWidth: '14rem' }}>
                <EditorTextField value={search} placeholder="搜索结构名称或 ID..." hasClearButton onChange={setSearch} />
              </div>
              <div style={{ width: '12rem' }}>
                <EditorDropdown
                  value={sortMode}
                  options={[
                    { value: 'Atoz', label: 'A-z' },
                    { value: 'Ztoa', label: 'Z-a' },
                    { value: 'BySource', label: '按来源' },
                    { value: 'ByTags', label: '按标记' },
                  ]}
                  onChange={(v) => {
                    sfx.click();
                    setSortMode(v);
                  }}
                />
              </div>
              <div style={{ width: '11rem' }}>
                <EditorDropdown
                  value={tagFilter}
                  options={allTags.map((t) => ({ value: t, label: t === 'ALL' ? '全部标签' : t }))}
                  onChange={(v) => {
                    sfx.click();
                    setTagFilter(v);
                  }}
                />
              </div>
              <EditorIconButton
                icon="gridIcon"
                variant={viewMode === 'Grid' ? 'secondary' : 'primary'}
                title="网格视图"
                onClick={() => { sfx.click(); setViewMode('Grid'); }}
              />
              <EditorIconButton
                icon="listIcon"
                variant={viewMode === 'List' ? 'secondary' : 'primary'}
                title="列表视图"
                onClick={() => { sfx.click(); setViewMode('List'); }}
              />
              {(['Small', 'Medium', 'Large'] as const).map((sz) => (
                <button
                  key={sz}
                  type="button"
                  className={['ed-tpl-chip', cardSize === sz ? 'ed-tpl-chip--active' : undefined].filter(Boolean).join(' ')}
                  onClick={() => { sfx.click(); setCardSize(sz); }}
                >
                  {sz === 'Small' ? '小' : sz === 'Medium' ? '中' : '大'}
                </button>
              ))}
            </div>

            {/* Batch Multi-Select Bar */}
            <div
              style={{
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'space-between',
                padding: '0.4rem 0.6rem',
                backgroundColor: 'var(--primaryBackground3)',
                border: '0.1rem solid var(--panelBorder)',
                flexWrap: 'wrap',
                gap: '0.5rem',
              }}
            >
              <EditorCheckbox
                title={`全选 (已勾选 ${checkedIds.length} / ${filtered.length})`}
                value={filtered.length > 0 && checkedIds.length === filtered.length}
                size={2.2}
                onChange={(v) => {
                  sfx.click();
                  setCheckedIds(v ? filtered.map((x) => x.id) : []);
                }}
              />
              <div style={{ display: 'flex', gap: '0.4rem' }}>
                <EditorButton
                  height={2.8}
                  disabled={checkedIds.length === 0}
                  onClick={() => {
                    sfx.click();
                    setStatusNotice(`已为 ${checkedIds.length} 个勾选结构打开批量编辑标签模态框 (MultiTagsEditModal)`);
                  }}
                >
                  编辑标签
                </EditorButton>
                <EditorButton
                  height={2.8}
                  variant="destructive"
                  disabled={checkedIds.length === 0}
                  onClick={() => {
                    sfx.reject();
                    const removable = structures.filter((s) => checkedIds.includes(s.id) && !s.isReadOnly);
                    setStructures((prev) => prev.filter((s) => !removable.some((r) => r.id === s.id)));
                    setCheckedIds([]);
                    setStatusNotice(`已删除 ${removable.length} 个可写结构（只读包结构已跳过）`);
                  }}
                >
                  批量删除
                </EditorButton>
              </div>
            </div>

            {/* Grid / List Cards */}
            <div
              className="ed-structure-grid"
              style={{
                gridTemplateColumns:
                  viewMode === 'List'
                    ? '1fr'
                    : cardSize === 'Small'
                      ? 'repeat(auto-fill, minmax(12rem, 1fr))'
                      : cardSize === 'Large'
                        ? 'repeat(auto-fill, minmax(21rem, 1fr))'
                        : 'repeat(auto-fill, minmax(16rem, 1fr))',
              }}
            >
              {filtered.map((st) => {
                const isSel = selectedStruct?.id === st.id;
                const isChk = checkedIds.includes(st.id);
                return (
                  <div
                    key={st.id}
                    draggable
                    onDragStart={() => setStatusNotice(`正在拖拽结构「${st.displayName}」→ 释放到 3D 视区将激活粘贴预览`)}
                    onClick={() => {
                      sfx.click();
                      setSelectedId(st.id);
                      setDetailsOpen(true);
                    }}
                    className={[
                      'ed-structure-card',
                      viewMode === 'List' ? 'ed-structure-card--row' : undefined,
                      isSel ? 'ed-structure-card--selected' : undefined,
                    ]
                      .filter(Boolean)
                      .join(' ')}
                  >
                    <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: '0.4rem' }}>
                      <span onClick={(e) => e.stopPropagation()}>
                        <EditorCheckbox value={isChk} hideLabel size={2} onChange={() => toggleCheck(st.id)} />
                      </span>
                      <EditorDataImage
                        value={st.blockCounts[0]?.blockId ?? 'minecraft:oak_planks'}
                        type="Block"
                        size={cardSize === 'Small' ? 3 : cardSize === 'Large' ? 5.2 : 4}
                        hasBorder
                      />
                      {st.isReadOnly && <span className="ed-inline-badge">只读</span>}
                    </div>
                    <div style={{ flex: 1, minWidth: 0 }}>
                      <EditorText bold variant="primaryActive">
                        {st.displayName}
                      </EditorText>
                      <EditorText variant="primaryMute" style={{ fontSize: 'calc(var(--editorFontSize) * 0.76)' }}>
                        {st.size.x}×{st.size.y}×{st.size.z} · {st.tags.join(', ')}
                      </EditorText>
                    </div>
                  </div>
                );
              })}
            </div>

            <EditorText variant="primaryMute" style={{ fontSize: 'calc(var(--editorFontSize) * 0.8)' }}>
              {statusNotice}
            </EditorText>
          </div>
        </div>

        {/* Trailing Sub-Drawer: Structure Details (detailPanel / SY) */}
        {detailsOpen && selectedStruct && (
          <div
            className="ed-panel-trailing"
            data-testid="detailPanel"
            style={ctx.narrow ? { width: '100%', borderLeft: 'none', borderTop: '0.2rem solid var(--panelBorder)' } : undefined}
          >
            <EditorPanelContentHeader
              title="结构详情"
              icon="informationIcon"
              expandable={false}
              canDock={false}
              onClose={() => setDetailsOpen(false)}
            />
            <div className="ed-panel-scroll">
              <EditorTextField
                title="名称"
                value={selectedStruct.displayName}
                disabled={selectedStruct.isReadOnly}
                onChange={(v) => updateSelected({ displayName: v })}
              />

              <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: '0.4rem' }}>
                <div style={{ minWidth: 0 }}>
                  <EditorText variant="primaryMute" style={{ fontSize: 'calc(var(--editorFontSize) * 0.76)' }}>
                    Minecraft ID
                  </EditorText>
                  <EditorText bold variant="primaryActive" breakWord style={{ fontSize: 'calc(var(--editorFontSize) * 0.82)' }}>
                    {selectedStruct.id}
                  </EditorText>
                </div>
                <EditorIconButton
                  icon="copyIcon"
                  title="复制 ID 到剪贴板"
                  onClick={() => {
                    sfx.click();
                    setStatusNotice(`已复制结构 ID：${selectedStruct.id}`);
                  }}
                />
              </div>

              <EditorText variant="primaryDefault" style={{ fontSize: 'calc(var(--editorFontSize) * 0.8)' }}>
                文件：{selectedStruct.fileName} · 来源：{selectedStruct.source === 'project' ? '当前项目' : '导入资源包 (只读)'}
              </EditorText>

              <EditorText variant="primaryDefault" style={{ fontSize: 'calc(var(--editorFontSize) * 0.8)' }}>
                尺寸：{selectedStruct.size.x} × {selectedStruct.size.y} × {selectedStruct.size.z}
              </EditorText>

              <EditorVector3Input
                label="原点偏移 (Origin)"
                value={selectedStruct.origin}
                isInteger
                disabled={selectedStruct.isReadOnly}
                onChange={(origin) => updateSelected({ origin })}
              />

              <EditorCheckbox
                title="添加至导出文件"
                value={selectedStruct.includeInExports}
                disabled={selectedStruct.isReadOnly}
                size={2.2}
                onChange={(includeInExports) => updateSelected({ includeInExports })}
              />

              <EditorTagContainer
                title="标签"
                tags={selectedStruct.tags}
                tagsPool={['建筑', '橡木', '村庄', '红石', '中世纪', '沙漠']}
                disabled={selectedStruct.isReadOnly}
                onTagAdded={(t) => updateSelected({ tags: [...selectedStruct.tags, t] })}
                onTagRemoved={(t) => updateSelected({ tags: selectedStruct.tags.filter((x) => x !== t) })}
              />

              <EditorDataTable
                title="方块组成计数"
                headers={['方块', '计数']}
                entries={selectedStruct.blockCounts.map((bc) => ({
                  id: bc.blockId,
                  cells: [bc.blockId.replace('minecraft:', ''), String(bc.count)],
                }))}
              />

              <EditorDivider />

              <div style={{ display: 'flex', flexDirection: 'column', gap: '0.4rem' }}>
                <EditorButton
                  height={3}
                  icon="copyIcon"
                  iconSizeOverride={1.4}
                  onClick={() => createNewFromSource(`副本-${selectedStruct.displayName}`)}
                >
                  复制结构
                </EditorButton>
                <EditorButton
                  height={3}
                  icon="clipboardIcon"
                  iconSizeOverride={1.4}
                  disabled={selectedStruct.isReadOnly}
                  onClick={() => {
                    sfx.click();
                    setStatusNotice(`已用剪贴板内容更新「${selectedStruct.displayName}」`);
                  }}
                >
                  以剪贴板内容更新
                </EditorButton>
                <EditorButton
                  height={3}
                  variant="destructive"
                  icon="trashCanIcon"
                  iconSizeOverride={1.4}
                  disabled={selectedStruct.isReadOnly}
                  onClick={() => {
                    sfx.reject();
                    setStructures((prev) => prev.filter((s) => s.id !== selectedStruct.id));
                    setStatusNotice(`已删除结构「${selectedStruct.displayName}」`);
                  }}
                >
                  删除
                </EditorButton>
              </div>
            </div>
          </div>
        )}
      </div>
    </EditorTemplateShell>
  );
}

/* ============================================================================
 * 13. editor.panel.hotbar_active — Active Hotbar / Block Palette Editor Panel
 * ========================================================================== */

export function EditorPanelHotbarActiveTemplate({
  ctx,
}: {
  readonly ctx: T2TemplateRenderContext;
}): React.ReactElement {
  const sfx = useEditorSound();
  const [slots, setSlots] = useState<readonly EditorPaletteItemData[]>(INITIAL_SAVED_PALETTES[0].slots);
  const [selectedIdx, setSelectedIdx] = useState(2); // Start on Probability slot 3
  const [pickerTarget, setPickerTarget] = useState<{ slotIdx: number; blockIdx?: number } | null>(null);

  const activeSlot = slots[selectedIdx];

  const updateSlot = (idx: number, next: EditorPaletteItemData): void => {
    setSlots((prev) => prev.map((s, i) => (i === idx ? next : s)));
  };

  const convertToProbability = (): void => {
    if (activeSlot.type !== 'Simple') return;
    sfx.click();
    updateSlot(selectedIdx, {
      type: 'Probability',
      blocks: [
        { blockId: activeSlot.blockId, weight: 50, color: '#5d9b3b' },
        { blockId: 'minecraft:stone', weight: 50, color: '#7d7d7d' },
      ],
    });
  };

  const convertToSimple = (): void => {
    if (activeSlot.type !== 'Probability') return;
    sfx.click();
    updateSlot(selectedIdx, {
      type: 'Simple',
      blockId: activeSlot.blocks[0]?.blockId ?? 'minecraft:stone',
    });
  };

  const balanceWeights = (): void => {
    if (activeSlot.type !== 'Probability' || activeSlot.blocks.length === 0) return;
    sfx.click();
    const equal = Math.max(1, Math.floor(100 / activeSlot.blocks.length));
    updateSlot(selectedIdx, {
      type: 'Probability',
      blocks: activeSlot.blocks.map((b) => ({ ...b, weight: equal })),
    });
  };

  return (
    <EditorTemplateShell
      ctx={ctx}
      title="活动快捷栏 / 方块调色板编辑器"
      subtitle="editor:paneClient:hotbar"
      padded
    >
      <div className="ed-panel-frame" style={{ maxWidth: '64rem' }}>
        <EditorPanelContentHeader title="快捷栏 — 默认方块调色板" icon="paletteIcon" />
        <div className="ed-panel-scroll">
          {/* 9-Slot Strip */}
          <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.45rem', justifyContent: 'center' }}>
            {slots.map((slot, idx) => (
              <button
                key={idx}
                type="button"
                className={['ed-hotbar-slot', idx === selectedIdx ? 'ed-hotbar-slot--selected' : undefined]
                  .filter(Boolean)
                  .join(' ')}
                onClick={() => {
                  sfx.click();
                  setSelectedIdx(idx);
                }}
              >
                <span className="ed-hotbar-slot__index">{idx + 1}</span>
                <EditorPaletteItem data={slot} size={3.6} />
              </button>
            ))}
          </div>

          <EditorDivider />

          {/* Active Slot Editor */}
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', flexWrap: 'wrap', gap: '0.6rem' }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.6rem' }}>
              <EditorPaletteItem data={activeSlot} size={4.2} />
              <div>
                <EditorText bold variant="primaryActive">
                  槽位 {selectedIdx + 1} · {activeSlot.type === 'Probability' ? '可能的方块列表' : '简单方块'}
                </EditorText>
                <EditorText variant="primaryMute" style={{ fontSize: 'calc(var(--editorFontSize) * 0.8)' }}>
                  支持简单方块与加权概率调色板互相转换
                </EditorText>
              </div>
            </div>

            <div style={{ display: 'flex', gap: '0.4rem', flexWrap: 'wrap' }}>
              {activeSlot.type === 'Simple' ? (
                <>
                  <EditorButton
                    height={3.2}
                    icon="searchIcon"
                    iconSizeOverride={1.5}
                    onClick={() => setPickerTarget({ slotIdx: selectedIdx })}
                  >
                    更换方块
                  </EditorButton>
                  <EditorButton
                    height={3.2}
                    variant="secondary"
                    icon="listIcon"
                    iconSizeOverride={1.5}
                    onClick={convertToProbability}
                  >
                    制作列表
                  </EditorButton>
                </>
              ) : (
                <>
                  <EditorButton
                    height={3.2}
                    icon="plusIcon"
                    iconSizeOverride={1.5}
                    variant="confirmation"
                    onClick={() => {
                      sfx.click();
                      updateSlot(selectedIdx, {
                        type: 'Probability',
                        blocks: [
                          ...activeSlot.blocks,
                          { blockId: 'minecraft:gold_block', weight: 20, color: '#f6d03d' },
                        ],
                      });
                    }}
                  >
                    添加方块
                  </EditorButton>
                  <EditorButton
                    height={3.2}
                    icon="balanceIcon"
                    iconSizeOverride={1.5}
                    onClick={balanceWeights}
                  >
                    平衡权重
                  </EditorButton>
                  <EditorButton height={3.2} variant="secondary" onClick={convertToSimple}>
                    转为简单方块
                  </EditorButton>
                </>
              )}
            </div>
          </div>

          {activeSlot.type === 'Probability' ? (
            <div style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem' }}>
              {activeSlot.blocks.map((item: EditorWeightedBlock, bIdx: number) => {
                const total = Math.max(
                  1,
                  activeSlot.blocks.reduce((sum, x) => sum + x.weight, 0),
                );
                const pct = Math.round((item.weight / total) * 100);
                return (
                  <div key={`${item.blockId}-${bIdx}`} className="ed-block-list-row">
                    <EditorDataImage value={item.blockId} type="Block" size={3} hasBorder />
                    <div style={{ flex: 1, minWidth: 0 }}>
                      <EditorText variant="primaryActive">{item.blockId}</EditorText>
                      <EditorText variant="primaryMute" style={{ fontSize: 'calc(var(--editorFontSize) * 0.78)' }}>
                        采样概率约 {pct}%
                      </EditorText>
                    </div>
                    <div style={{ width: '8rem' }}>
                      <EditorNumberInput
                        value={item.weight}
                        min={1}
                        max={100}
                        isInteger
                        hideLabel
                        variant="InputField"
                        onChange={(w) => {
                          const next = activeSlot.blocks.map((b, i) => (i === bIdx ? { ...b, weight: w } : b));
                          updateSlot(selectedIdx, { type: 'Probability', blocks: next });
                        }}
                      />
                    </div>
                    <EditorIconButton
                      icon="editIcon"
                      title="更换此行方块"
                      onClick={() => setPickerTarget({ slotIdx: selectedIdx, blockIdx: bIdx })}
                    />
                    <EditorIconButton
                      icon="trashCanIcon"
                      title="移除方块"
                      disabled={activeSlot.blocks.length <= 1}
                      onClick={() => {
                        sfx.click();
                        updateSlot(selectedIdx, {
                          type: 'Probability',
                          blocks: activeSlot.blocks.filter((_, i) => i !== bIdx),
                        });
                      }}
                    />
                  </div>
                );
              })}
            </div>
          ) : (
            <div className="ed-block-list-row">
              <EditorDataImage value={activeSlot.blockId} type="Block" size={3.6} hasBorder />
              <EditorText bold variant="primaryActive" style={{ flex: 1 }}>
                {activeSlot.blockId}
              </EditorText>
              <EditorButton height={3} onClick={() => setPickerTarget({ slotIdx: selectedIdx })}>
                打开方块选取器
              </EditorButton>
            </div>
          )}

          {pickerTarget && (
            <div style={{ display: 'flex', justifyContent: 'center', marginTop: '0.4rem' }}>
              <EditorDataPickerModal
                dataType="Block"
                onClosed={() => setPickerTarget(null)}
                onDataPicked={(blockId) => {
                  sfx.click();
                  const target = slots[pickerTarget.slotIdx];
                  if (target.type === 'Simple') {
                    updateSlot(pickerTarget.slotIdx, { type: 'Simple', blockId });
                  } else if (pickerTarget.blockIdx !== undefined) {
                    const next = target.blocks.map((b, i) =>
                      i === pickerTarget.blockIdx ? { ...b, blockId } : b,
                    );
                    updateSlot(pickerTarget.slotIdx, { type: 'Probability', blocks: next });
                  }
                  setPickerTarget(null);
                }}
              />
            </div>
          )}
        </div>
      </div>
    </EditorTemplateShell>
  );
}

/* ============================================================================
 * 14. editor.panel.hotbar_management — Multi-Hotbar Management Panel
 * ========================================================================== */

export function EditorPanelHotbarManagementTemplate({
  ctx,
}: {
  readonly ctx: T2TemplateRenderContext;
}): React.ReactElement {
  const sfx = useEditorSound();
  const [palettes, setPalettes] = useState<readonly EditorSavedPalette[]>(INITIAL_SAVED_PALETTES);
  const [activeId, setActiveId] = useState<string>(INITIAL_SAVED_PALETTES[0].id);
  const [openMenuId, setOpenMenuId] = useState<string | null>(null);
  const [renamingId, setRenamingId] = useState<string | null>(null);
  const [renameDraft, setRenameDraft] = useState('');

  const addNewPalette = (): void => {
    sfx.click();
    const n = palettes.length + 1;
    const next: EditorSavedPalette = {
      id: `palette-${Date.now()}`,
      name: `自定义建筑调色板 #${n}`,
      slots: INITIAL_SAVED_PALETTES[0].slots,
    };
    setPalettes((prev) => [...prev, next]);
    setActiveId(next.id);
  };

  return (
    <EditorTemplateShell
      ctx={ctx}
      title="多快捷栏管理面板"
      subtitle="editor:paneClient:hotbars"
      padded
      toolbarExtra={
        <button type="button" className="ed-tpl-chip ed-tpl-chip--active" onClick={addNewPalette}>
          + 另存为新的快捷栏
        </button>
      }
    >
      <div className="ed-panel-frame" style={{ maxWidth: '64rem' }}>
        <EditorPanelContentHeader
          title={`管理快捷栏 (${palettes.length})`}
          icon="paletteIcon"
          infoTooltip="列出所有已保存方块调色板，当前激活调色板自动展开。保留至少 1 套调色板。"
        />
        <div className="ed-panel-scroll">
          {palettes.map((pal) => {
            const isActive = pal.id === activeId;
            const isRenaming = renamingId === pal.id;
            return (
              <div key={pal.id} style={{ position: 'relative' }}>
                <EditorExpander
                  title={`${pal.name}${isActive ? ' [当前激活]' : ''}`}
                  icon="paletteIcon"
                  defaultExpanded={isActive}
                  headerContent={
                    <div style={{ display: 'flex', alignItems: 'center', gap: '0.3rem', position: 'relative' }}>
                      {!isActive && (
                        <EditorButton
                          height={2.6}
                          variant="confirmation"
                          onClick={() => {
                            sfx.click();
                            setActiveId(pal.id);
                          }}
                        >
                          设为活动
                        </EditorButton>
                      )}
                      <EditorIconButton
                        icon="optionsVerticalIconMedium"
                        sizeOverride={1.3}
                        title="调色板操作菜单 (editor:hotbarsMenu)"
                        onClick={() => {
                          sfx.click();
                          setOpenMenuId((cur) => (cur === pal.id ? null : pal.id));
                        }}
                      />
                    </div>
                  }
                >
                  {isRenaming && (
                    <div style={{ display: 'flex', gap: '0.5rem', alignItems: 'center', marginBottom: '0.6rem' }}>
                      <div style={{ flex: 1 }}>
                        <EditorTextField value={renameDraft} placeholder="输入新快捷栏名称..." onChange={setRenameDraft} />
                      </div>
                      <EditorButton
                        height={3.2}
                        variant="confirmation"
                        onClick={() => {
                          sfx.click();
                          if (renameDraft.trim()) {
                            setPalettes((prev) =>
                              prev.map((p) => (p.id === pal.id ? { ...p, name: renameDraft.trim() } : p)),
                            );
                          }
                          setRenamingId(null);
                        }}
                      >
                        确认
                      </EditorButton>
                      <EditorButton height={3.2} onClick={() => setRenamingId(null)}>
                        取消
                      </EditorButton>
                    </div>
                  )}

                  <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.4rem' }}>
                    {pal.slots.map((slot, sIdx) => (
                      <div key={sIdx} className="ed-hotbar-slot" style={{ cursor: 'default' }}>
                        <span className="ed-hotbar-slot__index">{sIdx + 1}</span>
                        <EditorPaletteItem data={slot} size={3.4} />
                      </div>
                    ))}
                  </div>
                </EditorExpander>

                {openMenuId === pal.id && (
                  <div style={{ position: 'absolute', right: '0.6rem', top: '3.6rem', zIndex: 35 }}>
                    <EditorMenu
                      items={[
                        {
                          id: 'rename',
                          label: '重命名',
                          onClick: () => {
                            sfx.click();
                            setRenamingId(pal.id);
                            setRenameDraft(pal.name);
                          },
                        },
                        {
                          id: 'delete',
                          label: '删除',
                          disabled: palettes.length <= 1,
                          onClick: () => {
                            sfx.reject();
                            const remaining = palettes.filter((p) => p.id !== pal.id);
                            setPalettes(remaining);
                            if (activeId === pal.id && remaining[0]) setActiveId(remaining[0].id);
                          },
                        },
                      ]}
                      onRequestClose={() => setOpenMenuId(null)}
                    />
                  </div>
                )}
              </div>
            );
          })}
        </div>
      </div>
    </EditorTemplateShell>
  );
}

/* ============================================================================
 * 15. editor.panel.client_test — Client Test Panel (Experimental / Dev Only)
 * ========================================================================== */

export function EditorPanelClientTestTemplate({
  ctx,
}: {
  readonly ctx: T2TemplateRenderContext;
}): React.ReactElement {
  const sfx = useEditorSound();
  const [experimentalEnabled, setExperimentalEnabled] = useState(ctx.mockPreset !== 'empty');
  const [introOpen, setIntroOpen] = useState(false);

  return (
    <EditorTemplateShell
      ctx={ctx}
      title="客户端测试面板 (实验性 / 开发专用)"
      subtitle="editor:paneClient:test"
      compact
      padded
      toolbarExtra={
        <button
          type="button"
          className={['ed-tpl-chip', experimentalEnabled ? 'ed-tpl-chip--active' : 'ed-tpl-chip--warn'].join(' ')}
          onClick={() => {
            sfx.click();
            setExperimentalEnabled((v) => !v);
          }}
        >
          vanilla.editor.experimentalFeature = {String(experimentalEnabled)}
        </button>
      }
    >
      {!experimentalEnabled ? (
        <div className="ed-panel-frame" style={{ maxWidth: '46rem', padding: '1.6rem', alignItems: 'center', gap: '0.8rem' }}>
          <EditorIcon icon="lockLockedIcon" sizeOverride={2.8} maskColor="var(--primaryMute)" />
          <EditorText bold variant="primaryActive">
            客户端测试面板未启用
          </EditorText>
          <EditorText variant="primaryMute" align="center">
            该面板受 vanilla.editor.experimentalFeature 门控保护。请点击右上角开关以预览实验性界面。
          </EditorText>
        </div>
      ) : (
        <div style={{ position: 'relative', width: '100%', maxWidth: '62rem', display: 'flex', flexDirection: 'column', gap: '1rem', alignItems: 'center' }}>
          <div className="ed-panel-frame" style={{ maxWidth: '46rem' }}>
            <EditorPanelContentHeader
              title="Client Test Panel"
              icon="fireIcon"
              badgeText="NEW"
              infoTooltip="此面板用于测试仅限客户端的 UI 组件与实验性窗口。"
            />
            <div className="ed-panel-scroll">
              <EditorText variant="primaryDefault">
                在下方添加测试示例 (Add any test examples below)
              </EditorText>
              <EditorDivider />
              <EditorButton
                variant="confirmation"
                icon="informationIcon"
                iconSizeOverride={1.8}
                onClick={() => {
                  sfx.drawerOpen();
                  setIntroOpen(true);
                }}
              >
                Show Introduction Window（显示简介窗口）
              </EditorButton>
            </div>
          </div>

          {introOpen && (
            <div className="ed-panel-frame" style={{ maxWidth: '60rem' }}>
              <EditorPanelContentHeader
                title="editor:clientPane:testPaneIntro (7-Tab 开发测试夹具)"
                icon="informationIcon"
                expandable={false}
                canDock={false}
                onClose={() => {
                  sfx.drawerClose();
                  setIntroOpen(false);
                }}
              />
              <div style={{ padding: '0.8rem', display: 'flex', gap: '1rem', alignItems: 'center', flexWrap: 'wrap' }}>
                <EditorImage src={OFFICIAL_TEST_IMAGE} width={16} height={10} filtering="linear" />
                <div style={{ flex: 1, minWidth: '18rem' }}>
                  <EditorText bold variant="primaryActive">
                    测试简介夹具已激活 (Cy.IntroductionPanel)
                  </EditorText>
                  <EditorText variant="primaryDefault" style={{ marginTop: '0.4rem' }}>
                    已加载内置开发测试图像 testImage-b20582616578fa20cd3f.png 与 7 个脚本引导页签。
                  </EditorText>
                </div>
              </div>
            </div>
          )}
        </div>
      )}
    </EditorTemplateShell>
  );
}

/* ============================================================================
 * 16. editor.panel.remote_pane_host — Script-Driven Remote Property Pane Host
 * ========================================================================== */

type RemotePreset = 'all30' | 'settings_proxy' | 'brush' | 'timelines_minimap';

export function EditorPanelRemotePaneHostTemplate({
  ctx,
}: {
  readonly ctx: T2TemplateRenderContext;
}): React.ReactElement {
  const sfx = useEditorSound();
  const [preset, setPreset] = useState<RemotePreset>('all30');
  const [subDrawerOpen, setSubDrawerOpen] = useState(true);
  const [inlineModalOpen, setInlineModalOpen] = useState(ctx.variant === 'modal_overlay');

  const items = useMemo(() => {
    if (preset === 'settings_proxy') {
      return ALL_30_REMOTE_PROPERTY_ITEMS.filter((i) =>
        ['editorUI:Text', 'editorUI:Boolean', 'editorUI:Dropdown', 'editorUI:Divider', 'editorUI:ProxyPane'].includes(i.type),
      );
    }
    if (preset === 'brush') {
      return ALL_30_REMOTE_PROPERTY_ITEMS.filter((i) =>
        [
          'editorUI:ToggleGroup',
          'editorUI:Number',
          'editorUI:Dropdown',
          'editorUI:ComboBox',
          'editorUI:BlockList',
          'editorUI:BlockTable',
          'editorUI:Vector3',
          'editorUI:ButtonPane',
        ].includes(i.type),
      );
    }
    if (preset === 'timelines_minimap') {
      return ALL_30_REMOTE_PROPERTY_ITEMS.filter((i) =>
        [
          'editorUI:Minimap',
          'editorUI:ColorTimeline',
          'editorUI:NumberTimeline',
          'editorUI:Vector3Timeline',
          'editorUI:TimelinePlayer',
        ].includes(i.type),
      );
    }
    return ALL_30_REMOTE_PROPERTY_ITEMS;
  }, [preset]);

  return (
    <EditorTemplateShell
      ctx={ctx}
      title="脚本驱动远程属性面板宿主 (30/30 editorUI:* 全量)"
      subtitle="panel:remote-pane-host"
      padded
      toolbarExtra={
        <div className="ed-tpl-toolbar__group">
          {([
            ['all30', '全部 30 项'],
            ['settings_proxy', '设置 + ProxyPane'],
            ['brush', '画笔工具'],
            ['timelines_minimap', '时间轴 + 小地图'],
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
            className={['ed-tpl-chip', subDrawerOpen ? 'ed-tpl-chip--active' : undefined].filter(Boolean).join(' ')}
            onClick={() => {
              sfx.click();
              setSubDrawerOpen((v) => !v);
            }}
          >
            尾部子抽屉
          </button>
          <button
            type="button"
            className={['ed-tpl-chip', inlineModalOpen ? 'ed-tpl-chip--warn' : undefined].filter(Boolean).join(' ')}
            onClick={() => {
              sfx.click();
              setInlineModalOpen((v) => !v);
            }}
          >
            内联 ModalOverlay
          </button>
        </div>
      }
    >
      <div className="ed-panel-frame--split" style={{ position: 'relative', flexDirection: ctx.narrow ? 'column' : 'row' }}>
        <div className="ed-panel-main" style={{ overflowY: 'auto', maxHeight: '44rem', padding: '0.6rem' }}>
          <EditorRemotePane
            data={{
              id: 'editor:pane:remoteHostDemo',
              title:
                preset === 'all30'
                  ? '全量 30 项 editorUI:* 远程面板'
                  : preset === 'settings_proxy'
                    ? 'editor:pane:settings (含 ProxyPane)'
                    : preset === 'brush'
                      ? '画笔工具远程面板'
                      : '时间轴与小地图扩展面板',
              variant: 'Root',
              icon: 'brushIcon',
              items,
            }}
            proxyFactory={{
              'rp-proxy': (
                <div
                  style={{
                    padding: '0.7rem',
                    backgroundColor: 'var(--primaryBackground3)',
                    border: '0.2rem dashed var(--info1)',
                    display: 'flex',
                    flexDirection: 'column',
                    gap: '0.5rem',
                  }}
                >
                  <EditorText bold variant="primaryActive">
                    嵌入式客户端代理：Iy.UISettings (editor:paneClient:uiSettings)
                  </EditorText>
                  <EditorText variant="primaryMute" style={{ fontSize: 'calc(var(--editorFontSize) * 0.8)' }}>
                    在原版 Bedrock 1.26.71 中，editor:pane:settings 通过 ProxyPane 挂载内置 UI 设置控件。
                  </EditorText>
                </div>
              ),
            }}
          />
        </div>

        {/* Collapsible Trailing Sub-Drawer (drawerSubPaneId) */}
        {subDrawerOpen && (
          <div
            className="ed-panel-trailing"
            style={ctx.narrow ? { width: '100%', borderLeft: 'none', borderTop: '0.2rem solid var(--panelBorder)' } : undefined}
          >
            <EditorPanelContentHeader
              title="尾部子抽屉"
              icon="optionsHorizontalIcon"
              expandable={false}
              canDock={false}
              onClose={() => setSubDrawerOpen(false)}
            />
            <div className="ed-panel-scroll">
              <EditorText variant="primaryDefault">
                此区域承载脚本通过 drawerSubPaneId 声明的辅助子面板（如笔刷高级遮罩或方块过滤表）。
              </EditorText>
              <EditorDivider />
              <EditorCheckbox title="仅替换空气方块" value={true} size={2.2} />
              <EditorCheckbox title="忽略液体方块" value={false} size={2.2} />
              <EditorButton
                height={3.2}
                variant="secondary"
                onClick={() => {
                  sfx.click();
                  setInlineModalOpen(true);
                }}
              >
                触发面板内 ModalOverlay
              </EditorButton>
            </div>
          </div>
        )}

        {/* Inline Pane-Scoped Modal Overlay (BW: uC.ModalOverlay + uC.ModalControl) */}
        {inlineModalOpen && (
          <div className="ed-remote-overlay">
            <div className="ed-modal-card" style={{ width: '32rem' }}>
              <div className="ed-modal-title">
                <EditorText bold variant="primaryActive" style={{ flex: 1 }}>
                  面板内覆盖模态框 (uC.ModalOverlay)
                </EditorText>
                <EditorIconButton icon="closeIconMedium" onClick={() => setInlineModalOpen(false)} />
              </div>
              <div style={{ padding: '0.9rem', display: 'flex', flexDirection: 'column', gap: '0.7rem' }}>
                <EditorText variant="primaryDefault">
                  此模态框仅遮罩当前远程属性面板宿主，由脚本通过 uC.ModalOverlay + uC.ModalControl 动态声明。
                </EditorText>
                <div style={{ display: 'flex', justifyContent: 'flex-end', gap: '0.5rem' }}>
                  <EditorButton height={3} onClick={() => setInlineModalOpen(false)}>
                    取消
                  </EditorButton>
                  <EditorButton
                    height={3}
                    variant="confirmation"
                    onClick={() => {
                      sfx.click();
                      setInlineModalOpen(false);
                    }}
                  >
                    确认应用
                  </EditorButton>
                </div>
              </div>
            </div>
          </div>
        )}
      </div>
    </EditorTemplateShell>
  );
}

/* ============================================================================
 * 17. editor.window.floating_host — Undocked Floating Panel Window Host (oZ)
 * ========================================================================== */

export function EditorWindowFloatingHostTemplate({
  ctx,
}: {
  readonly ctx: T2TemplateRenderContext;
}): React.ReactElement {
  const sfx = useEditorSound();
  const [dockedBack, setDockedBack] = useState(false);
  const [hostedPanel, setHostedPanel] = useState<'settings' | 'log' | 'remote'>('settings');
  const [windowVisible, setWindowVisible] = useState(true);

  return (
    <EditorTemplateShell
      ctx={ctx}
      title="未停靠浮动面板窗口宿主"
      subtitle="yy.Window (editor.panelDocking)"
      toolbarExtra={
        <div className="ed-tpl-toolbar__group">
          {([
            ['settings', '承载：UI 设置'],
            ['log', '承载：日志摘要'],
            ['remote', '承载：远程属性'],
          ] as const).map(([key, label]) => (
            <button
              key={key}
              type="button"
              className={['ed-tpl-chip', hostedPanel === key ? 'ed-tpl-chip--accent' : undefined].filter(Boolean).join(' ')}
              onClick={() => {
                sfx.click();
                setHostedPanel(key);
                setWindowVisible(true);
                setDockedBack(false);
              }}
            >
              {label}
            </button>
          ))}
          {(!windowVisible || dockedBack) && (
            <button
              type="button"
              className="ed-tpl-chip ed-tpl-chip--active"
              onClick={() => {
                sfx.drawerOpen();
                setWindowVisible(true);
                setDockedBack(false);
              }}
            >
              重新弹出浮动窗口
            </button>
          )}
        </div>
      }
    >
      <div className="ed-viewport-stage ed-floating-stage">
        <div className="ed-viewport-horizon-grid" />
        <div className="ed-viewport-hud-pill">
          <EditorText variant="primaryDefault" style={{ fontSize: 'calc(var(--editorFontSize) * 0.78)' }}>
            提示：拖动标题栏移动窗口，拖动右下角三角形手柄调整尺寸（默认 40rem × 50rem 比例）。
          </EditorText>
        </div>

        {dockedBack && (
          <div style={{ margin: 'auto', zIndex: 8 }}>
            <div className="ed-panel-frame" style={{ padding: '1.2rem', maxWidth: '34rem', alignItems: 'center', gap: '0.6rem' }}>
              <EditorText bold variant="primaryActive">
                窗口已重新停靠回右侧抽屉 (yy.RightDrawer)
              </EditorText>
              <EditorButton
                variant="confirmation"
                onClick={() => {
                  sfx.drawerOpen();
                  setDockedBack(false);
                }}
              >
                再次分离为浮动窗口
              </EditorButton>
            </div>
          </div>
        )}

        {windowVisible && !dockedBack && (
          <EditorWindowPanel
            title={`浮动窗口宿主 — ${hostedPanel === 'settings' ? 'UI 设置' : hostedPanel === 'log' ? '日志摘要' : '画笔属性'}`}
            windowId="yy.Window:floating-host"
            defaultWidth={380}
            defaultHeight={280}
            resizable
            onClose={() => {
              sfx.drawerClose();
              setWindowVisible(false);
            }}
          >
            <div style={{ display: 'flex', flexDirection: 'column', gap: '0.7rem' }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                <span className="ed-inline-badge">storageId: editor:window</span>
                <EditorButton
                  height={2.8}
                  icon="restoreMinimizedIconMedium"
                  iconSizeOverride={1.3}
                  onClick={() => {
                    sfx.drawerClose();
                    setDockedBack(true);
                  }}
                >
                  停靠回抽屉
                </EditorButton>
              </div>
              <EditorDivider />
              {hostedPanel === 'settings' ? (
                <>
                  <EditorCheckbox title="停靠时吸附窗口边缘" value={true} size={2.2} />
                  <EditorCheckbox title="允许面板堆叠标签页 (editor.panelStacking)" value={true} size={2.2} />
                  <EditorNumberInput title="浮动窗口不透明度" value={100} min={50} max={100} isInteger />
                </>
              ) : hostedPanel === 'log' ? (
                <div className="ed-debug-stat-grid">
                  <div className="ed-debug-stat-row"><span>[INFO]</span><span>面板已迁移至 yy.Window</span></div>
                  <div className="ed-debug-stat-row"><span>[DEBUG]</span><span>支持拖拽位置与边缘缩放</span></div>
                </div>
              ) : (
                <EditorRemotePane
                  data={{
                    id: 'float-remote',
                    title: '画笔属性',
                    variant: 'Sub',
                    items: [
                      { id: 'f-n', type: 'editorUI:Number', title: '笔刷强度', props: { value: 24 } },
                      { id: 'f-b', type: 'editorUI:Boolean', title: '启用平滑混合', props: { variant: 'ToggleSwitch', value: true } },
                    ],
                  }}
                />
              )}
            </div>
          </EditorWindowPanel>
        )}
      </div>
    </EditorTemplateShell>
  );
}

/* ============================================================================
 * 18. editor.window.introduction — Welcome / Introduction Guide Floating Window
 * ========================================================================== */

export function EditorWindowIntroductionTemplate({
  ctx,
}: {
  readonly ctx: T2TemplateRenderContext;
}): React.ReactElement {
  const sfx = useEditorSound();
  const [selectedTab, setSelectedTab] = useState(ctx.activeTab || 'welcome');

  const tabs: readonly EditorTabItem[] = [
    {
      id: 'welcome',
      label: '欢迎指南',
      icon: 'homeIcon',
      content: (
        <div style={{ display: 'flex', flexDirection: 'column', gap: '0.8rem' }}>
          <div style={{ display: 'flex', justifyContent: 'center' }}>
            <EditorImage src={OFFICIAL_TEST_IMAGE} width={28} height={14} filtering="linear" />
          </div>
          <EditorText variant="header">欢迎使用《我的世界》基岩版编辑器！</EditorText>
          <EditorTextMarkup text="编辑器中有两种模式：[Style:bold]工具模式[/Style] 与 [Style:bold]十字准线模式[/Style]。[NewLine]左侧一排工具称为“工具栏”，顶部是“操作栏”（撤销/重做/快捷栏），最上方是“菜单栏”。" />
        </div>
      ),
    },
    {
      id: 'guidePlanes',
      label: '引导平面',
      icon: 'planesIcon',
      content: (
        <div style={{ display: 'flex', flexDirection: 'column', gap: '0.7rem' }}>
          <EditorText variant="header">引导平面 (editor.introduction.guidePlanes)</EditorText>
          <EditorText variant="primaryDefault">
            引导平面会创建一个临时表面，供其他工具绘图和放置物体。这样就能更轻松地在空中放置方块，特别是在虚空维度中。
          </EditorText>
          <EditorText variant="primaryMute">
            使用引导平面面板可自定义名称与颜色、调整网格密度、随时显示或隐藏引导平面。
          </EditorText>
        </div>
      ),
    },
    {
      id: 'annotations',
      label: '注释工具',
      icon: 'editIcon',
      content: (
        <div style={{ display: 'flex', flexDirection: 'column', gap: '0.7rem' }}>
          <EditorText variant="header">注释工具 (editor.annotations.introduction)</EditorText>
          <EditorTextMarkup text="[List:文本注释 — 在世界中放置待办事项与说明文字|绘图注释 — 直接在实体方块表面绘制手绘线条|试玩评论 — 在十字准线模式或测试世界中放置评论，返回编辑器后仍保留]" />
        </div>
      ),
    },
    {
      id: 'controls',
      label: '核心控制',
      icon: 'controlHelpIcon',
      content: (
        <div style={{ display: 'flex', flexDirection: 'column', gap: '0.6rem' }}>
          <EditorText variant="header">基础移动与模式切换</EditorText>
          <EditorTextMarkup text="按住鼠标右键旋转摄像机，使用 [Input:W] [Input:A] [Input:S] [Input:D] 在 XZ 轴移动，[Input:E] 上升，[Input:Q] 下降。[NewLine]按 [Input:Ctrl+Tab] 或 [Input:ESC] 在工具与十字准线模式之间快速切换。" />
        </div>
      ),
    },
    {
      id: 'testFixture',
      label: '测试夹具 (hX)',
      icon: 'debugIcon',
      content: (
        <div style={{ display: 'flex', flexDirection: 'column', gap: '0.6rem' }}>
          <EditorText bold variant="primaryActive">
            内置开发测试夹具：editor:clientPane:testPaneIntro
          </EditorText>
          <EditorText variant="primaryDefault">
            验证脚本事件 editor-event://showIntroductionPanel?id=editor:pane:testCustomIntroduction&amp;tab=tab3 跳转能力。
          </EditorText>
        </div>
      ),
    },
  ];

  return (
    <EditorTemplateShell
      ctx={ctx}
      title="欢迎 / 简介指南浮动窗口"
      subtitle="EditorUI.IntroductionPanel (60rem)"
    >
      <div className="ed-viewport-stage ed-floating-stage" style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', padding: '1.2rem' }}>
        <div className="ed-viewport-horizon-grid" />
        <div className="ed-panel-frame" style={{ maxWidth: '60rem', position: 'relative', zIndex: 8, boxShadow: '0 1rem 2.8rem rgba(0,0,0,0.5)' }}>
          <EditorPanelContentHeader
            title="简介"
            icon="informationIcon"
            canDock={false}
            draggable
          />
          <div style={{ padding: '0.8rem' }}>
            <EditorTabContainer
              tabs={tabs}
              selectedTab={selectedTab}
              onSelectTab={(id) => {
                sfx.click();
                setSelectedTab(id);
              }}
              shrinkable
            />
          </div>
        </div>
      </div>
    </EditorTemplateShell>
  );
}

/* ============================================================================
 * 19. editor.window.debug_info — Debug Info / Performance Stats Floating Window
 * ========================================================================== */

export function EditorWindowDebugInfoTemplate({
  ctx,
}: {
  readonly ctx: T2TemplateRenderContext;
}): React.ReactElement {
  const sfx = useEditorSound();
  const [sampling, setSampling] = useState(true);
  const [menuOpen, setMenuOpen] = useState(false);
  const [stats, setStats] = useState({
    fps: 60.0,
    frameTime: 16.4,
    frameMin: 14.8,
    frameMax: 18.2,
    serverTime: 4.2,
    serverMin: 3.1,
    serverMax: 6.4,
    gpuTime: 5.9,
    memUsed: 518,
    memFree: 3578,
  });

  useEffect(() => {
    if (!sampling) return;
    const id = window.setInterval(() => {
      setStats((prev) => {
        const ft = Number((15.0 + Math.random() * 3.2).toFixed(2));
        const st = Number((3.0 + Math.random() * 2.8).toFixed(2));
        const gpu = Number((4.8 + Math.random() * 2.1).toFixed(2));
        const fps = Number((1000 / ft).toFixed(1));
        const used = 510 + Math.floor(Math.random() * 26);
        return {
          fps,
          frameTime: ft,
          frameMin: prev.frameMin === 0 ? ft : Math.min(prev.frameMin, ft),
          frameMax: Math.max(prev.frameMax, ft),
          serverTime: st,
          serverMin: prev.serverMin === 0 ? st : Math.min(prev.serverMin, st),
          serverMax: Math.max(prev.serverMax, st),
          gpuTime: gpu,
          memUsed: used,
          memFree: 4096 - used,
        };
      });
    }, 850);
    return () => window.clearInterval(id);
  }, [sampling]);

  const clearTrackedLimits = (): void => {
    sfx.click();
    setStats((prev) => ({
      ...prev,
      frameMin: prev.frameTime,
      frameMax: prev.frameTime,
      serverMin: prev.serverTime,
      serverMax: prev.serverTime,
    }));
  };

  return (
    <EditorTemplateShell
      ctx={ctx}
      title="调试信息 / 性能统计悬浮窗 (实验性)"
      subtitle="EditorUI.DebugPanel (40rem)"
      toolbarExtra={
        <div className="ed-tpl-toolbar__group">
          <button
            type="button"
            className={['ed-tpl-chip', sampling ? 'ed-tpl-chip--active' : undefined].filter(Boolean).join(' ')}
            onClick={() => {
              sfx.click();
              setSampling((s) => !s);
            }}
          >
            {sampling ? '实时采样：运行中' : '实时采样：已暂停'}
          </button>
          <button type="button" className="ed-tpl-chip" onClick={clearTrackedLimits}>
            清除追踪极值
          </button>
        </div>
      }
    >
      <div className="ed-viewport-stage ed-floating-stage">
        <div className="ed-viewport-horizon-grid" />
        <EditorWindowPanel
          title="Debug Info"
          windowId="EditorUI.DebugPanel"
          defaultWidth={380}
          defaultHeight={320}
          resizable
        >
          <div style={{ position: 'relative' }}>
            <EditorExpander
              title="Stats (系统性能统计)"
              icon="debugIcon"
              defaultExpanded
              headerContent={
                <EditorIconButton
                  icon="optionsVerticalIconMedium"
                  sizeOverride={1.3}
                  title="editor:debugStatsMenu"
                  onClick={() => {
                    sfx.click();
                    setMenuOpen((o) => !o);
                  }}
                />
              }
            >
              <div className="ed-debug-stat-grid">
                <div className="ed-debug-stat-row">
                  <span>FPS</span>
                  <strong style={{ color: 'var(--coordinate2)' }}>{stats.fps.toFixed(1)}</strong>
                </div>
                <div className="ed-debug-stat-row">
                  <span>Frame Time (帧时间)</span>
                  <span>{stats.frameTime.toFixed(2)} ms</span>
                </div>
                <div className="ed-debug-stat-sub">
                  Min: {stats.frameMin.toFixed(2)} ms / Max: {stats.frameMax.toFixed(2)} ms
                </div>
                <div className="ed-debug-stat-row">
                  <span>Server Time (服务端帧时)</span>
                  <span>{stats.serverTime.toFixed(2)} ms</span>
                </div>
                <div className="ed-debug-stat-sub">
                  Min: {stats.serverMin.toFixed(2)} ms / Max: {stats.serverMax.toFixed(2)} ms
                </div>
                <div className="ed-debug-stat-row">
                  <span>GPU Time (显卡耗时)</span>
                  <span>{stats.gpuTime.toFixed(2)} ms</span>
                </div>
                <div className="ed-debug-stat-row">
                  <span>Memory Used (已用内存)</span>
                  <span style={{ color: 'var(--info1)' }}>{stats.memUsed} MB</span>
                </div>
                <div className="ed-debug-stat-row">
                  <span>Memory Free (可用内存)</span>
                  <span>{stats.memFree} MB</span>
                </div>
              </div>
            </EditorExpander>

            {menuOpen && (
              <div style={{ position: 'absolute', right: '0.4rem', top: '3.4rem', zIndex: 35 }}>
                <EditorMenu
                  items={[
                    {
                      id: 'clear-tracked-limits',
                      label: '清除追踪极值 (Clear Tracked Limits)',
                      onClick: clearTrackedLimits,
                    },
                  ]}
                  onRequestClose={() => setMenuOpen(false)}
                />
              </div>
            )}
          </div>
        </EditorWindowPanel>
      </div>
    </EditorTemplateShell>
  );
}
