import React, { useCallback, useEffect, useMemo, useState } from 'react';
import {
  EDITOR_UI_ZOOM_LEVELS,
  EditorButton,
  EditorCheckbox,
  EditorIcon,
  EditorIconButton,
  EditorPanelContentHeader,
  EditorText,
  EditorTextField,
  EditorThemeProvider,
  type EditorIconIdentifier,
  type EditorPaletteItemData,
  type EditorRemotePropertySpec,
  type EditorToastLevel,
  type EditorTopMenuSpec,
} from '../../components/editor';
import { useSound, type VerifiedOreSoundId } from '../../core/sound';
import type { EditorBuiltinThemeKey, EditorUiZoomLevel } from '../../generated/editor_themes';
import type { T2TemplateRenderContext } from '../types';
import './styles.css';

/* ============================================================================
 * Sound & Theme Helpers
 * ========================================================================== */

export function useEditorSound(): {
  readonly play: (soundId?: VerifiedOreSoundId) => void;
  readonly click: () => void;
  readonly drawerOpen: () => void;
  readonly drawerClose: () => void;
  readonly reject: () => void;
  readonly alert: () => void;
} {
  let soundPlay: ((id: VerifiedOreSoundId) => void) | null = null;
  try {
    const ctx = useSound();
    soundPlay = (id) => {
      ctx.play(id);
    };
  } catch {
    soundPlay = null;
  }

  const play = useCallback(
    (soundId: VerifiedOreSoundId = 'random.click') => {
      soundPlay?.(soundId);
    },
    [soundPlay],
  );

  return {
    play,
    click: () => play('random.click'),
    drawerOpen: () => play('ui.drawer_open'),
    drawerClose: () => play('ui.drawer_close'),
    reject: () => play('ui.reject'),
    alert: () => play('note.bass'),
  };
}

export const EDITOR_THEME_CHOICES: readonly {
  readonly key: EditorBuiltinThemeKey;
  readonly id: string;
  readonly label: string;
}[] = [
  { key: 'dark', id: 'minecraft:editor:theme:dark', label: '深色' },
  { key: 'light', id: 'minecraft:editor:theme:light', label: '浅色' },
  { key: 'redstone', id: 'minecraft:editor:theme:redstone', label: '红石' },
  { key: 'high_contrast', id: 'minecraft:editor:theme:high_contrast', label: '高对比度' },
] as const;

export function extractThemeFromVariant(variant?: string): EditorBuiltinThemeKey {
  if (!variant) return 'dark';
  const lower = variant.toLowerCase();
  if (lower.includes('light')) return 'light';
  if (lower.includes('redstone')) return 'redstone';
  if (lower.includes('high_contrast') || lower.includes('high-contrast') || lower.includes('highcontrast')) {
    return 'high_contrast';
  }
  return 'dark';
}

export interface EditorTemplateShellProps {
  readonly ctx: T2TemplateRenderContext;
  readonly title: string;
  readonly subtitle?: string;
  readonly toolbarExtra?: React.ReactNode;
  readonly showToolbar?: boolean;
  readonly compact?: boolean;
  readonly padded?: boolean;
  readonly themeKey?: EditorBuiltinThemeKey;
  readonly onThemeKeyChange?: (next: EditorBuiltinThemeKey) => void;
  readonly zoom?: EditorUiZoomLevel;
  readonly onZoomChange?: (next: EditorUiZoomLevel) => void;
  readonly children: React.ReactNode;
}

/**
 * Shared standalone template container providing live 4-theme switching
 * (`dark` / `light` / `redstone` / `high_contrast`) synced with `ctx.variant`,
 * plus UI zoom (`50%`..`150%`). Workbench chrome toolbar is hidden by default
 * so Editor T2 templates render 1:1 clean Bedrock Editor UI.
 */
export function EditorTemplateShell({
  ctx,
  title,
  subtitle,
  toolbarExtra,
  showToolbar = false,
  compact = false,
  padded = false,
  themeKey: controlledTheme,
  onThemeKeyChange,
  zoom: controlledZoom,
  onZoomChange,
  children,
}: EditorTemplateShellProps): React.ReactElement {
  const sfx = useEditorSound();
  const [internalTheme, setInternalTheme] = useState<EditorBuiltinThemeKey>(() =>
    extractThemeFromVariant(ctx.variant),
  );
  const [internalZoom, setInternalZoom] = useState<EditorUiZoomLevel>(100);

  useEffect(() => {
    if (ctx.variant && ['dark', 'light', 'redstone', 'high_contrast'].includes(ctx.variant)) {
      setInternalTheme(ctx.variant as EditorBuiltinThemeKey);
    }
  }, [ctx.variant]);

  const activeTheme = controlledTheme ?? internalTheme;
  const activeZoom = controlledZoom ?? internalZoom;

  const handleTheme = (next: EditorBuiltinThemeKey): void => {
    sfx.click();
    setInternalTheme(next);
    onThemeKeyChange?.(next);
  };

  const handleZoom = (next: EditorUiZoomLevel): void => {
    sfx.click();
    setInternalZoom(next);
    onZoomChange?.(next);
  };

  return (
    <EditorThemeProvider forcedTheme={activeTheme} uiZoom={activeZoom}>
      <div className={['ed-tpl-shell', compact ? 'ed-tpl-shell--compact' : undefined].filter(Boolean).join(' ')}>
        {showToolbar && (
          <div className="ed-tpl-toolbar">
            <div className="ed-tpl-toolbar__group">
              <EditorIcon icon="cubeIcon" sizeOverride={1.6} imageState="active" />
              <EditorText bold variant="primaryActive" style={{ fontSize: 'calc(var(--editorFontSize) * 0.85)' }}>
                {title}
              </EditorText>
              {subtitle && <span className="ed-inline-badge">{subtitle}</span>}
            </div>

            <div className="ed-tpl-toolbar__group">
              {toolbarExtra}
              <span style={{ display: 'inline-flex', alignItems: 'center', gap: '0.25rem' }}>
                {EDITOR_THEME_CHOICES.map((t) => (
                  <button
                    key={t.key}
                    type="button"
                    className={['ed-tpl-chip', activeTheme === t.key ? 'ed-tpl-chip--active' : undefined]
                      .filter(Boolean)
                      .join(' ')}
                    onClick={() => handleTheme(t.key)}
                  >
                    {t.label}
                  </button>
                ))}
              </span>
              <select
                aria-label="用户界面缩放"
                value={activeZoom}
                onChange={(e) => handleZoom(Number(e.target.value) as EditorUiZoomLevel)}
                className="ed-tpl-chip"
              >
                {EDITOR_UI_ZOOM_LEVELS.map((z) => (
                  <option key={z} value={z}>
                    {z}%
                  </option>
                ))}
              </select>
            </div>
          </div>
        )}

        <div className={['ed-tpl-body', padded ? 'ed-tpl-body--padded' : undefined].filter(Boolean).join(' ')}>
          {children}
        </div>
      </div>
    </EditorThemeProvider>
  );
}

/* ============================================================================
 * Localized Editor Log Panel (zh_CN / en_US) for Workspace & Docked Panel
 * ========================================================================== */

interface LocalizedLogEntry {
  readonly id: string;
  readonly timestamp: string;
  readonly level: EditorToastLevel;
  readonly messageZh: string;
  readonly messageEn: string;
}

const DEFAULT_LOCALIZED_LOGS: readonly LocalizedLogEntry[] = [
  {
    id: 'l1',
    timestamp: '12:01:04',
    level: 'Info',
    messageZh: '编辑器会话已初始化 (1.26.71)。',
    messageEn: 'Editor session initialized (1.26.71).',
  },
  {
    id: 'l2',
    timestamp: '12:01:09',
    level: 'Debug',
    messageZh: '已加载 118 个内置图标与 4 套编辑器主题。',
    messageEn: 'Loaded 118 built-in CSS-mask icons & 4 themes.',
  },
  {
    id: 'l3',
    timestamp: '12:01:15',
    level: 'Warning',
    messageZh: '选区体积超过 32,768 个方块，已自动分批处理。',
    messageEn: 'Selection volume exceeds 32,768 blocks; chunking.',
  },
  {
    id: 'l4',
    timestamp: '12:01:22',
    level: 'Error',
    messageZh: '导出只读结构 minecraft:village_well 失败。',
    messageEn: 'Failed to export read-only structure minecraft:village_well.',
  },
];

export function LocalizedEditorLogPanel({
  locale,
  hideHeader = false,
}: {
  readonly locale?: string;
  readonly hideHeader?: boolean;
}): React.ReactElement {
  const isZh = !locale || locale.toLowerCase().startsWith('zh');
  const [logs, setLogs] = useState<readonly LocalizedLogEntry[]>(DEFAULT_LOCALIZED_LOGS);
  const [levels, setLevels] = useState<Record<EditorToastLevel, boolean>>({
    Info: true,
    Warning: true,
    Error: true,
    Debug: true,
  });
  const [search, setSearch] = useState('');
  const [autoScroll, setAutoScroll] = useState(true);
  const [copiedNotice, setCopiedNotice] = useState(false);

  const levelLabels: Record<EditorToastLevel, string> = isZh
    ? { Info: '信息', Warning: '警告', Error: '错误', Debug: '调试' }
    : { Info: 'Info', Warning: 'Warning', Error: 'Error', Debug: 'Debug' };

  const visibleLogs = useMemo(() => {
    const q = search.trim().toLowerCase();
    return logs.filter((l) => {
      const msg = isZh ? l.messageZh : l.messageEn;
      return levels[l.level] && (!q || msg.toLowerCase().includes(q));
    });
  }, [logs, levels, search, isZh]);

  return (
    <div
      style={{
        display: 'flex',
        flexDirection: 'column',
        backgroundColor: 'var(--panelBackground)',
        border: '0.2rem solid var(--panelBorder)',
        width: '100%',
        minWidth: 0,
      }}
    >
      {!hideHeader && (
        <EditorPanelContentHeader
          title={isZh ? '日志面板' : 'Log Panel'}
          icon="debugIcon"
          closable={false}
          canDock={false}
        />
      )}
      <div
        style={{
          display: 'flex',
          flexWrap: 'wrap',
          alignItems: 'center',
          gap: '0.4rem',
          padding: '0.5rem 0.6rem',
          borderBottom: '0.2rem solid var(--panelBorder)',
          backgroundColor: 'var(--primaryBackground3)',
        }}
      >
        {(['Info', 'Warning', 'Error', 'Debug'] as const).map((lvl) => (
          <EditorButton
            key={lvl}
            height={2.6}
            variant={levels[lvl] ? 'secondary' : 'primary'}
            onClick={() => setLevels((p) => ({ ...p, [lvl]: !p[lvl] }))}
          >
            {levelLabels[lvl]}
          </EditorButton>
        ))}
        <div style={{ flex: 1, minWidth: '10rem' }}>
          <EditorTextField
            value={search}
            placeholder={isZh ? '筛选日志...' : 'Filter logs...'}
            hasClearButton
            onChange={setSearch}
          />
        </div>
        <EditorCheckbox
          title={isZh ? '自动滚动' : 'AutoScroll'}
          value={autoScroll}
          size={2.2}
          onChange={setAutoScroll}
        />
        <EditorIconButton
          icon="copyIcon"
          title={copiedNotice ? (isZh ? '已复制' : 'Copied!') : isZh ? '复制日志' : 'Copy logs'}
          onClick={() => {
            setCopiedNotice(true);
            window.setTimeout(() => setCopiedNotice(false), 1200);
          }}
        />
        <EditorIconButton
          icon="trashCanIcon"
          title={isZh ? '清空日志' : 'Clear logs'}
          onClick={() => setLogs([])}
        />
      </div>

      <div
        style={{
          display: 'flex',
          flexDirection: 'column',
          maxHeight: '14rem',
          overflowY: 'auto',
          backgroundColor: 'var(--primaryBackground4)',
          padding: '0.4rem',
          gap: '0.2rem',
        }}
      >
        {visibleLogs.length === 0 ? (
          <EditorText variant="primaryMute">
            {isZh ? '无匹配的日志消息。' : 'No matching log messages.'}
          </EditorText>
        ) : (
          visibleLogs.map((entry) => {
            const color =
              entry.level === 'Error'
                ? 'var(--error)'
                : entry.level === 'Warning'
                  ? 'var(--warning)'
                  : entry.level === 'Info'
                    ? 'var(--info1)'
                    : 'var(--primaryMute)';
            return (
              <div
                key={entry.id}
                style={{
                  display: 'flex',
                  alignItems: 'baseline',
                  gap: '0.6rem',
                  fontSize: 'calc(var(--editorFontSize) * 0.8)',
                  lineHeight: 1.35,
                  minWidth: 0,
                }}
              >
                <span style={{ color: 'var(--primaryMute)', flexShrink: 0 }}>{entry.timestamp}</span>
                <span style={{ color, fontWeight: 700, flexShrink: 0 }}>[{levelLabels[entry.level]}]</span>
                <span style={{ color: 'var(--primaryDefault)', minWidth: 0, wordBreak: 'break-word' }}>
                  {isZh ? entry.messageZh : entry.messageEn}
                </span>
              </div>
            );
          })
        )}
      </div>
    </div>
  );
}

/* ============================================================================
 * Authentic Bedrock 1.26.71 Editor Mock Fixtures (Simplified Chinese Default)
 * ========================================================================== */

export const OFFICIAL_WELCOME_GRAPHIC = '/hbui/assets/welcome_graphic-a7b874bb72ee6c080154.png';
export const OFFICIAL_TEST_IMAGE = '/hbui/assets/testImage-b20582616578fa20cd3f.png';

export const OFFICIAL_UPDATE_CHANGELOG: readonly {
  readonly key: string;
  readonly title: string;
  readonly text: string;
}[] = [
  {
    key: 'editor.updateInfo.26u7.annotationsWithComment',
    title: '注释与试玩评论 (26u7)',
    text: '使用注释工具为你的世界添加备注，方便日后查看。你可以在编辑器中添加文本或手绘线条，或者在试玩时放置评论。',
  },
  {
    key: 'editor.updateInfo.26u6.layouts',
    title: '布局工具改进 (26u6)',
    text: '布局工具和布局实例工具已改进。现在在布局中添加、选择和操作结构更加简单。',
  },
  {
    key: 'editor.updateInfo.26u7.guidePlanes',
    title: '新增引导平面 (26u7)',
    text: '新增引导平面，便于精确射线投射，尤其适用于天空或虚空中。在操作栏找到引导平面面板。',
  },
] as const;

export function buildDefaultEditorMenus(
  onAction?: (label: string) => void,
  isStaging = false,
): readonly EditorTopMenuSpec[] {
  const trigger = (label: string): (() => void) => () => onAction?.(label);

  const fileMenu: EditorTopMenuSpec = {
    id: 'editor:menu:file',
    label: '文件',
    items: [
      { id: 'export', label: '导出项目...', shortcut: 'Ctrl+E', onClick: trigger('导出项目') },
      { id: 'playtest', label: '测试世界 (试玩)', shortcut: 'F5', onClick: trigger('测试世界') },
      { id: 'realms', label: '上传至 Realms...', onClick: trigger('上传至 Realms') },
      { id: 'div-1', divider: true },
      { id: 'reload', label: '重新加载脚本与界面', shortcut: 'Ctrl+Shift+R', onClick: trigger('重新加载') },
      { id: 'exit', label: '退出到主菜单', onClick: trigger('退出到主菜单') },
    ],
  };

  const editMenu: EditorTopMenuSpec = {
    id: 'editor:menu:edit',
    label: '编辑',
    items: [
      { id: 'undo', label: '撤销', shortcut: 'Ctrl+Z', onClick: trigger('撤销') },
      { id: 'redo', label: '重做', shortcut: 'Ctrl+Y', onClick: trigger('重做') },
      { id: 'div-2', divider: true },
      { id: 'copy', label: '复制选区', shortcut: 'Ctrl+C', onClick: trigger('复制选区') },
      { id: 'cut', label: '剪切选区', shortcut: 'Ctrl+X', onClick: trigger('剪切选区') },
      { id: 'paste', label: '粘贴预览', shortcut: 'Ctrl+V', onClick: trigger('粘贴预览') },
      { id: 'fill', label: '填充选区', shortcut: 'Ctrl+F', onClick: trigger('填充选区') },
      { id: 'div-3', divider: true },
      { id: 'kb', label: '键盘设置...', onClick: trigger('打开键盘设置') },
    ],
  };

  const viewMenu: EditorTopMenuSpec = {
    id: 'editor:menu:view',
    label: '视图',
    items: [
      { id: 'crosshair', label: '切换十字准线模式', shortcut: 'Ctrl+Tab', onClick: trigger('切换十字准线模式') },
      { id: 'div-4', divider: true },
      {
        id: 'panels',
        label: '面板与抽屉',
        subItems: [
          { id: 'p-settings', label: 'UI 设置面板', checked: true, onClick: trigger('切换 UI 设置面板') },
          { id: 'p-log', label: '日志面板', checked: true, onClick: trigger('切换日志面板') },
          { id: 'p-struct', label: '建筑 (结构面板)', onClick: trigger('切换结构面板') },
          { id: 'p-hotbar', label: '管理快捷栏面板', onClick: trigger('切换快捷栏管理面板') },
          { id: 'p-help', label: '控制帮助面板', onClick: trigger('切换控制帮助面板') },
        ],
      },
      { id: 'minimap', label: '显示小地图', checked: true, onClick: trigger('切换小地图') },
      { id: 'debug', label: '调试信息窗口 (实验性)', onClick: trigger('打开调试信息窗口') },
    ],
  };

  const worldMenu: EditorTopMenuSpec = {
    id: 'editor:menu:world',
    label: '世界',
    items: [
      { id: 't-sel', label: '选择工具', shortcut: 'Ctrl+S', checked: true, onClick: trigger('激活选择工具') },
      { id: 't-brush', label: '画笔工具', shortcut: 'Ctrl+B', onClick: trigger('激活画笔工具') },
      { id: 't-paste', label: '结构粘贴预览', shortcut: 'Ctrl+V', onClick: trigger('激活结构粘贴预览') },
      { id: 't-annot', label: '注释工具', onClick: trigger('激活注释工具') },
      { id: 't-plane', label: '引导平面', onClick: trigger('激活引导平面') },
      { id: 'div-5', divider: true },
      { id: 't-debugger', label: '连接脚本调试器 (19144)', onClick: trigger('连接脚本调试器') },
    ],
  };

  const helpMenu: EditorTopMenuSpec = {
    id: 'editor:menu:help',
    label: '帮助',
    items: [
      { id: 'h-intro', label: '简介与欢迎指南', onClick: trigger('打开简介窗口') },
      { id: 'h-tutorial', label: '启动互动教程', onClick: trigger('启动教程') },
      { id: 'h-whatsnew', label: '新增内容 (1.26.71)', onClick: trigger('查看新增内容') },
      { id: 'h-ctrl', label: '控制帮助', onClick: trigger('打开控制帮助') },
      { id: 'div-6', divider: true },
      { id: 'h-docs', label: 'Minecraft 编辑器文档 ↗', onClick: trigger('打开外部文档链接') },
    ],
  };

  if (isStaging) {
    return [fileMenu, viewMenu, helpMenu];
  }
  return [fileMenu, editMenu, viewMenu, worldMenu, helpMenu];
}

export interface EditorActionCatalogEntry {
  readonly id: string;
  readonly category: 'script' | 'client' | 'experimental';
  readonly title: string;
  readonly description: string;
  readonly icon: EditorIconIdentifier;
  readonly defaultTray?: 'left' | 'right';
  readonly hideOnRemoteServer?: boolean;
}

/**
 * All 8 Core Script Actions (`TC`) + 10 Built-in Client Actions (`JC`) verified
 * from `editor-project-30210ddd4aa19215e7ad.js`.
 */
export const EDITOR_ACTION_CATALOG: readonly EditorActionCatalogEntry[] = [
  // 8 Core Script Actions (TC)
  { id: 'core:undo', category: 'script', title: '撤销', description: '撤销上一次世界编辑操作 (Ctrl+Z)', icon: 'undoIcon', defaultTray: 'left' },
  { id: 'core:redo', category: 'script', title: '重做', description: '重做已撤销的操作 (Ctrl+Y)', icon: 'redoIcon', defaultTray: 'left' },
  { id: 'core:fill', category: 'script', title: '填充', description: '使用当前快捷栏方块填充选区 (Ctrl+F)', icon: 'fillIcon' },
  { id: 'core:locate', category: 'script', title: '定位与传送', description: '传送至指定坐标、群系或结构', icon: 'enderEyeIcon' },
  { id: 'core:export', category: 'script', title: '导出', description: '将当前编辑器项目导出为可玩世界', icon: 'exportIcon' },
  { id: 'core:playtest', category: 'script', title: '试玩', description: '在测试世界中立即运行试玩 (F5)', icon: 'playIcon', defaultTray: 'right' },
  { id: 'core:settings', category: 'script', title: '设置', description: '打开编辑器设置面板', icon: 'settingsIcon', defaultTray: 'right' },
  { id: 'core:realms', category: 'script', title: 'Realms', description: '上传并分享项目至 Realms', icon: 'worldIcon' },
  // 7 Standard Built-in Client Actions (JC)
  { id: 'client:crosshairMode', category: 'client', title: '十字线模式', description: '切换到十字准线模式以进行精确的单块编辑', icon: 'crosshairIcon' },
  { id: 'client:reload', category: 'client', title: '重新加载', description: '为所有行为包重新加载脚本并刷新 UI', icon: 'reloadIcon', hideOnRemoteServer: true },
  { id: 'client:keyboardSettings', category: 'client', title: '键盘设置', description: '打开键盘设置模态以配置已注册的绑定', icon: 'editIcon' },
  { id: 'client:structurePanel', category: 'client', title: '建筑', description: '打开结构面板以保存/加载结构', icon: 'structureIcon' },
  { id: 'client:hotbarsPanel', category: 'client', title: '快捷栏', description: '打开快捷栏面板以管理所有快捷栏项目', icon: 'paletteIcon' },
  { id: 'client:blockTablePanel', category: 'client', title: '方块台', description: '打开方块台批量替换与统计视图', icon: 'blocksIcon' },
  { id: 'client:attachDebugger', category: 'client', title: '连接调试器', description: '将脚本调试器连接到 localhost:19144', icon: 'slashCommandIcon' },
  // 3 Experimental Client Actions (JC)
  { id: 'exp:debugWindowPanel', category: 'experimental', title: '调试信息窗口', description: '打开性能统计悬浮窗 (FPS/GPU/内存)', icon: 'debugIcon' },
  { id: 'exp:clientTestPanel', category: 'experimental', title: '客户端测试面板', description: '打开仅限开发测试的 UI 组件测试面板', icon: 'fireIcon' },
  { id: 'exp:triggerError', category: 'experimental', title: '触发器错误', description: '模拟抛出脚本致命错误以测试错误模态框', icon: 'errorIcon' },
] as const;

export interface EditorSavedPalette {
  readonly id: string;
  readonly name: string;
  readonly slots: readonly EditorPaletteItemData[];
}

export const INITIAL_SAVED_PALETTES: readonly EditorSavedPalette[] = [
  {
    id: 'default-palette',
    name: '默认方块调色板',
    slots: [
      { type: 'Simple', blockId: 'minecraft:grass_block' },
      { type: 'Simple', blockId: 'minecraft:stone' },
      {
        type: 'Probability',
        blocks: [
          { blockId: 'minecraft:stone', weight: 60, color: '#7d7d7d' },
          { blockId: 'minecraft:deepslate_bricks', weight: 25, color: '#48484c' },
          { blockId: 'minecraft:oak_planks', weight: 15, color: '#a2824e' },
        ],
      },
      { type: 'Simple', blockId: 'minecraft:oak_planks' },
      { type: 'Simple', blockId: 'minecraft:glass' },
      { type: 'Simple', blockId: 'minecraft:brick_block' },
      { type: 'Simple', blockId: 'minecraft:glowstone' },
      { type: 'Simple', blockId: 'minecraft:quartz_block' },
      { type: 'Simple', blockId: 'minecraft:redstone_lamp' },
    ],
  },
  {
    id: 'terrain-blend',
    name: '自然地形混合',
    slots: [
      {
        type: 'Probability',
        blocks: [
          { blockId: 'minecraft:grass_block', weight: 50, color: '#5d9b3b' },
          { blockId: 'minecraft:stone', weight: 30, color: '#7d7d7d' },
          { blockId: 'minecraft:deepslate_bricks', weight: 20, color: '#48484c' },
        ],
      },
      { type: 'Simple', blockId: 'minecraft:deepslate_bricks' },
      { type: 'Simple', blockId: 'minecraft:obsidian' },
      { type: 'Simple', blockId: 'minecraft:gold_block' },
      { type: 'Simple', blockId: 'minecraft:diamond_block' },
      { type: 'Simple', blockId: 'minecraft:redstone_block' },
      { type: 'Simple', blockId: 'minecraft:stone' },
      { type: 'Simple', blockId: 'minecraft:grass_block' },
      { type: 'Simple', blockId: 'minecraft:oak_planks' },
    ],
  },
];

export interface EditorRichStructureItem {
  readonly id: string;
  readonly displayName: string;
  readonly namespace: string;
  readonly fileName: string;
  readonly source: 'project' | 'pack';
  readonly isReadOnly: boolean;
  readonly includeInExports: boolean;
  readonly size: { readonly x: number; readonly y: number; readonly z: number };
  readonly origin: { readonly x: number; readonly y: number; readonly z: number };
  readonly tags: readonly string[];
  readonly blockCounts: readonly { readonly blockId: string; readonly count: number }[];
}

export const INITIAL_RICH_STRUCTURES: readonly EditorRichStructureItem[] = [
  {
    id: 'mystruct:oak_cottage',
    displayName: '橡木小屋',
    namespace: 'mystruct',
    fileName: 'oak_cottage.mcstructure',
    source: 'project',
    isReadOnly: false,
    includeInExports: true,
    size: { x: 12, y: 9, z: 14 },
    origin: { x: 0, y: 0, z: 0 },
    tags: ['建筑', '橡木', '村庄'],
    blockCounts: [
      { blockId: 'minecraft:oak_planks', count: 312 },
      { blockId: 'minecraft:stone', count: 148 },
      { blockId: 'minecraft:glass', count: 28 },
    ],
  },
  {
    id: 'mystruct:watchtower',
    displayName: '石砖瞭望塔',
    namespace: 'mystruct',
    fileName: 'watchtower.mcstructure',
    source: 'project',
    isReadOnly: false,
    includeInExports: true,
    size: { x: 7, y: 18, z: 7 },
    origin: { x: 0, y: 0, z: 0 },
    tags: ['建筑', '中世纪'],
    blockCounts: [
      { blockId: 'minecraft:deepslate_bricks', count: 420 },
      { blockId: 'minecraft:oak_planks', count: 84 },
      { blockId: 'minecraft:glowstone', count: 12 },
    ],
  },
  {
    id: 'minecraft:desert_well',
    displayName: '沙漠水井 (资源包)',
    namespace: 'minecraft',
    fileName: 'desert_well.mcstructure',
    source: 'pack',
    isReadOnly: true,
    includeInExports: false,
    size: { x: 5, y: 6, z: 5 },
    origin: { x: 0, y: -1, z: 0 },
    tags: ['原版', '沙漠'],
    blockCounts: [
      { blockId: 'minecraft:quartz_block', count: 52 },
      { blockId: 'minecraft:stone', count: 16 },
    ],
  },
  {
    id: 'mystruct:redstone_gate',
    displayName: '红石城门机关',
    namespace: 'mystruct',
    fileName: 'redstone_gate.mcstructure',
    source: 'project',
    isReadOnly: false,
    includeInExports: false,
    size: { x: 9, y: 7, z: 5 },
    origin: { x: -4, y: 0, z: -2 },
    tags: ['红石', '中世纪'],
    blockCounts: [
      { blockId: 'minecraft:redstone_block', count: 18 },
      { blockId: 'minecraft:redstone_lamp', count: 12 },
      { blockId: 'minecraft:iron_block', count: 96 },
    ],
  },
];

export interface EditorDetailedLogEntry {
  readonly id: string;
  readonly timestamp: string;
  readonly level: EditorToastLevel;
  readonly tags: readonly string[];
  readonly message: string;
}

export const INITIAL_DETAILED_LOGS: readonly EditorDetailedLogEntry[] = [
  {
    id: 'log-1',
    timestamp: '12:01:04',
    level: 'Info',
    tags: ['Core'],
    message: '编辑器会话已启动 (Bedrock 1.26.71)，工作区就绪。',
  },
  {
    id: 'log-2',
    timestamp: '12:01:08',
    level: 'Debug',
    tags: ['Tools'],
    message: '已注册 9 格方块调色板与核心模态工具 (Selection / Brush / PastePreview)。',
  },
  {
    id: 'log-3',
    timestamp: '12:01:14',
    level: 'Warning',
    tags: ['Scripting'],
    message: '当前选区体积超过 32,768 个方块，已自动启用分块提交。',
  },
  {
    id: 'log-4',
    timestamp: '12:01:21',
    level: 'Error',
    tags: ['Structures'],
    message: '无法覆盖只读资源包结构 minecraft:desert_well，请先另存为项目结构。',
  },
];

export interface EditorTutorialStageDef {
  readonly id: string;
  readonly stageIndex: number;
  readonly label: string;
  readonly title: string;
  readonly body: string;
  readonly spotlight: 'none' | 'viewport' | 'hotbar' | 'toolRail' | 'actionBar';
  readonly primaryLabel: string;
  readonly showSkip: boolean;
}

/**
 * All 11 verified `vw` tutorial stages from Bedrock 1.26.71 `editor-project.js`
 * with official Simplified Chinese copy from `oreui/texts/zh_CN.lang`.
 */
export const OFFICIAL_TUTORIAL_STAGES: readonly EditorTutorialStageDef[] = [
  {
    id: 'tutorial.idle',
    stageIndex: 0,
    label: '待机 (idle)',
    title: '教程待机状态',
    body: '当前处于 [Style:bold]tutorial.idle[/Style] 阶段。点击下方“开始”进入互动教程流程。',
    spotlight: 'none',
    primaryLabel: '开始',
    showSkip: false,
  },
  {
    id: 'tutorial.start',
    stageIndex: 1,
    label: '欢迎 (start)',
    title: '欢迎使用 Minecraft 编辑器',
    body: '欢迎使用 Minecraft 编辑器，这是一款功能强大的工具，可用于轻松建造令人惊叹的基岩版世界。[NewLine]编辑器中的工作方式有所不同，让我们深入了解一下相关的基础知识。',
    spotlight: 'none',
    primaryLabel: '开始',
    showSkip: true,
  },
  {
    id: 'tutorial.movement',
    stageIndex: 2,
    label: '移动 (movement)',
    title: '摄像机与空间移动',
    body: '按住鼠标右键的同时移动鼠标旋转摄像机。[NewLine]使用 [Input:W] [Input:A] [Input:S] [Input:D] 水平移动，使用 [Input:E] 和 [Input:Q] 向上和向下移动。[NewLine]使用鼠标滚轮缩放，按住中键平移摄像机。',
    spotlight: 'viewport',
    primaryLabel: '下一步',
    showSkip: true,
  },
  {
    id: 'tutorial.hotbar',
    stageIndex: 3,
    label: '快捷栏 (hotbar)',
    title: '方块快捷栏',
    body: '快捷栏可设置方块用于填充操作、画笔等等。[NewLine]使用 [Input:1] - [Input:9] 键或鼠标切换槽位。要更改方块，重新选择启用的槽位。',
    spotlight: 'hotbar',
    primaryLabel: '下一步',
    showSkip: true,
  },
  {
    id: 'tutorial.selectionActivate',
    stageIndex: 4,
    label: '激活选择 (selectionActivate)',
    title: '激活选择工具',
    body: '让我们探索选择工具。选择工具能够精准移动、复制和建造。[NewLine]通过点击工具栏上的 [Icon:marqueeIcon] 或按 [Input:Ctrl+S] 来激活选择工具。',
    spotlight: 'toolRail',
    primaryLabel: '下一步',
    showSkip: true,
  },
  {
    id: 'tutorial.selectionCreate',
    stageIndex: 5,
    label: '创建选区 (selectionCreate)',
    title: '创建 3D 选区',
    body: '左键点击设置选区起始点，然后拖动以调整选区的大小。松开左键确定 X、Z 轴方向尺寸，移动鼠标调整 Y 轴方向尺寸，再次左键点击确认选区。',
    spotlight: 'viewport',
    primaryLabel: '下一步',
    showSkip: true,
  },
  {
    id: 'tutorial.selectionFill',
    stageIndex: 6,
    label: '填充选区 (selectionFill)',
    title: '填充选定区域',
    body: '点击操作栏上的“填充”按钮 [Icon:fillIcon] 或按 [Input:Ctrl+F]，用当前选中的快捷栏方块填充所选区域。',
    spotlight: 'actionBar',
    primaryLabel: '下一步',
    showSkip: true,
  },
  {
    id: 'tutorial.brushActivate',
    stageIndex: 7,
    label: '激活画笔 (brushActivate)',
    title: '激活画笔工具',
    body: '现在，让我们来探索画笔工具。[NewLine]通过点击工具栏上的 [Icon:brushIcon] 或按 [Input:Ctrl+B] 进行激活。',
    spotlight: 'toolRail',
    primaryLabel: '下一步',
    showSkip: true,
  },
  {
    id: 'tutorial.brushAdd',
    stageIndex: 8,
    label: '画笔添加 (brushAdd)',
    title: '使用画笔绘制方块',
    body: '按住左键点击并移动鼠标，可在视区中连续添加方块。[NewLine]尝试一下以继续...',
    spotlight: 'viewport',
    primaryLabel: '下一步',
    showSkip: true,
  },
  {
    id: 'tutorial.brushDelete',
    stageIndex: 9,
    label: '画笔移除 (brushDelete)',
    title: '使用画笔擦除方块',
    body: '按住 [Input:Shift] 的同时使用画笔工具，可快速移除方块。[NewLine]尝试一下以继续...',
    spotlight: 'viewport',
    primaryLabel: '下一步',
    showSkip: true,
  },
  {
    id: 'tutorial.end',
    stageIndex: 10,
    label: '完成 (end)',
    title: '教程完成！',
    body: '太棒了！你现在了解了 Minecraft 编辑器的基础知识——尽情打造你的第一个编辑器体验吧！[NewLine]使用测试世界功能可随时进行游戏测试，然后导出或上传到 Realms 与朋友们分享。[NewLine]访问 [Link:Minecraft 编辑器文档|https://aka.ms/EditorHowADO] 获取更多指南。',
    spotlight: 'none',
    primaryLabel: '完成教程',
    showSkip: false,
  },
] as const;

/**
 * Complete catalog of ALL 30 verified `editorUI:*` (`Vy`) remote property item types
 * for `editor.panel.remote_pane_host`.
 */
export const ALL_30_REMOTE_PROPERTY_ITEMS: readonly EditorRemotePropertySpec[] = [
  { id: 'rp-text', type: 'editorUI:Text', title: 'editorUI:Text — 脚本扩展属性面板 (30/30 全量演示)' },
  { id: 'rp-divider-1', type: 'editorUI:Divider' },
  { id: 'rp-btn', type: 'editorUI:Button', title: 'editorUI:Button — 执行脚本操作' },
  { id: 'rp-btnpane', type: 'editorUI:ButtonPane', title: 'editorUI:ButtonPane' },
  { id: 'rp-bool', type: 'editorUI:Boolean', title: 'editorUI:Boolean — 启用吸附对齐', props: { variant: 'ToggleSwitch', value: true } },
  { id: 'rp-str', type: 'editorUI:String', title: 'editorUI:String — 目标方块 ID', props: { value: 'minecraft:oak_planks' } },
  { id: 'rp-num', type: 'editorUI:Number', title: 'editorUI:Number — 画笔半径', props: { value: 12 } },
  { id: 'rp-vec2', type: 'editorUI:Vector2', title: 'editorUI:Vector2 — 网格间距 (XZ)' },
  { id: 'rp-vec3', type: 'editorUI:Vector3', title: 'editorUI:Vector3 — 锚点坐标 (XYZ)' },
  { id: 'rp-drop', type: 'editorUI:Dropdown', title: 'editorUI:Dropdown — 画笔形状' },
  { id: 'rp-combo', type: 'editorUI:ComboBox', title: 'editorUI:ComboBox — 方块搜索' },
  { id: 'rp-color', type: 'editorUI:ColorPicker', title: 'editorUI:ColorPicker — 引导平面颜色' },
  { id: 'rp-tags', type: 'editorUI:TagContainer', title: 'editorUI:TagContainer — 选区标签' },
  { id: 'rp-blist', type: 'editorUI:BlockList', title: 'editorUI:BlockList — 加权替换列表' },
  { id: 'rp-btable', type: 'editorUI:BlockTable', title: 'editorUI:BlockTable — 快速方块台' },
  { id: 'rp-link', type: 'editorUI:Link', title: 'editorUI:Link — 查看脚本 API 文档' },
  { id: 'rp-tgroup', type: 'editorUI:ToggleGroup', title: 'editorUI:ToggleGroup — 绘制模式' },
  { id: 'rp-prog', type: 'editorUI:ProgressIndicator', title: 'editorUI:ProgressIndicator — 区块同步进度' },
  { id: 'rp-img', type: 'editorUI:Image', title: 'editorUI:Image' },
  { id: 'rp-dtable', type: 'editorUI:DataTable', title: 'editorUI:DataTable' },
  { id: 'rp-tree', type: 'editorUI:CollectionTree', title: 'editorUI:CollectionTree' },
  { id: 'rp-lpane', type: 'editorUI:ListPane', title: 'editorUI:ListPane' },
  { id: 'rp-ctimeline', type: 'editorUI:ColorTimeline', title: 'editorUI:ColorTimeline' },
  { id: 'rp-ntimeline', type: 'editorUI:NumberTimeline', title: 'editorUI:NumberTimeline' },
  { id: 'rp-v3timeline', type: 'editorUI:Vector3Timeline', title: 'editorUI:Vector3Timeline' },
  { id: 'rp-tplayer', type: 'editorUI:TimelinePlayer', title: 'editorUI:TimelinePlayer' },
  { id: 'rp-minimap', type: 'editorUI:Minimap', title: 'editorUI:Minimap' },
  { id: 'rp-menu', type: 'editorUI:Menu', title: 'editorUI:Menu' },
  { id: 'rp-subpane', type: 'editorUI:SubPane', title: 'editorUI:SubPane — 折叠子面板' },
  { id: 'rp-proxy', type: 'editorUI:ProxyPane', title: 'editorUI:ProxyPane (editor:paneClient:uiSettings)' },
] as const;
