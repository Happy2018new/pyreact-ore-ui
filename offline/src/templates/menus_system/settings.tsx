import React, { useEffect, useMemo, useState } from 'react';
import {
  BackButton,
  Button,
  Dropdown,
  Icon,
  KeybindInputField,
  MenuButton,
  OptionPanel,
  PanelWithAction,
  PlayerAvatar,
  ProfanityFilteredTextField,
  RadioGroup,
  Slider,
  Spacing,
  Switch,
  TextField,
  Toggles,
  Typography,
} from '../../components/menus_core';
import {
  Accordion,
  Banner,
  DescriptionList,
  EmptyStateMessage,
  HeroMediaCard,
  Modal,
  NavigationBar,
  ProgressBar,
  ScrollView,
  SettingsSectionHeader,
  Tag,
} from '../../components/menus_containers';
import type { MenusIconName } from '../../generated/icons_menus';
import type { T2TemplateRenderContext } from '../types';
import {
  formatSizeMB,
  HBUI_ASSETS,
  L,
  PRIMARY_NINE_STORAGE_CATEGORIES,
  SystemScreenFrame,
  useSysSound,
  useTransientToast,
} from './shared';

/* ==================== Settings Tab Model (Exact Bedrock 1.26.71 Hierarchy) ==================== */

export type SettingsTabId =
  | 'accessibility'
  | 'keyboardAndMouse'
  | 'controller'
  | 'touch'
  | 'party'
  | 'general'
  | 'video'
  | 'audio'
  | 'language'
  | 'storage'
  | 'account'
  | 'subscriptions'
  | 'creator'
  | 'howToPlay'
  | 'preview';

interface SettingsNavItemSpec {
  readonly id: SettingsTabId;
  readonly zh: string;
  readonly en: string;
  readonly descZh: string;
  readonly descEn: string;
  readonly icon: MenusIconName;
  readonly iconSrc: string;
}

interface SettingsNavGroupSpec {
  readonly id: string;
  readonly titleZh?: string;
  readonly titleEn?: string;
  readonly items: readonly SettingsNavItemSpec[];
}

export const SETTINGS_NAV_GROUPS: readonly SettingsNavGroupSpec[] = [
  {
    id: 'top',
    items: [
      {
        id: 'accessibility',
        zh: '可访问性',
        en: 'Accessibility',
        descZh: '《Minecraft》适合所有人，包括你',
        descEn: 'Minecraft is for everyone, including you',
        icon: 'Accessibility',
        iconSrc: HBUI_ASSETS.settingsAccessibilityIcon,
      },
    ],
  },
  {
    id: 'controls',
    titleZh: '控制',
    titleEn: 'Controls',
    items: [
      {
        id: 'keyboardAndMouse',
        zh: '键盘和鼠标',
        en: 'Keyboard & Mouse',
        descZh: '灵敏度与按键映射',
        descEn: 'Sensitivity and key bindings',
        icon: 'Options',
        iconSrc: HBUI_ASSETS.settingsKeyboardMouseIcon,
      },
      {
        id: 'controller',
        zh: '控制器',
        en: 'Controller',
        descZh: '手柄布局与震动',
        descEn: 'Gamepad layout and vibration',
        icon: 'Play',
        iconSrc: HBUI_ASSETS.settingsControllerIcon,
      },
      {
        id: 'touch',
        zh: '轻触',
        en: 'Touch',
        descZh: '触控摇杆与按钮大小',
        descEn: 'Touch joystick and button sizes',
        icon: 'Edit',
        iconSrc: HBUI_ASSETS.settingsTouchIcon,
      },
    ],
  },
  {
    id: 'social',
    titleZh: '社交',
    titleEn: 'Social',
    items: [
      {
        id: 'party',
        zh: '队伍',
        en: 'Party',
        descZh: '队伍邀请与多人联机隐私设置',
        descEn: 'Party invites and multiplayer privacy preferences',
        icon: 'Party',
        iconSrc: HBUI_ASSETS.settingsPartyIcon,
      },
    ],
  },
  {
    id: 'general_group',
    titleZh: '通用',
    titleEn: 'General',
    items: [
      {
        id: 'general',
        zh: '通用',
        en: 'General',
        descZh: '基本游戏偏好与界面设置',
        descEn: 'Basic gameplay preferences and interface settings',
        icon: 'Settings',
        iconSrc: HBUI_ASSETS.settingsGeneralIcon,
      },
      {
        id: 'video',
        zh: '视频',
        en: 'Video',
        descZh: '图形、视场角与渲染距离',
        descEn: 'Graphics, FOV, and render distance',
        icon: 'Fullscreen',
        iconSrc: HBUI_ASSETS.settingsVideoIcon,
      },
      {
        id: 'audio',
        zh: '音频',
        en: 'Audio',
        descZh: '主音量、音乐与音效控制',
        descEn: 'Master volume, music, and sound effects',
        icon: 'Volume',
        iconSrc: HBUI_ASSETS.settingsAudioIcon,
      },
      {
        id: 'language',
        zh: '语言',
        en: 'Language',
        descZh: '选择界面显示语言',
        descEn: 'Choose display language',
        icon: 'ClosedCaptions',
        iconSrc: HBUI_ASSETS.settingsLanguageIcon,
      },
      {
        id: 'storage',
        zh: '存储',
        en: 'Storage',
        descZh: '管理世界、资源包与缓存',
        descEn: 'Manage worlds, packs, and cached data',
        icon: 'LocalSave',
        iconSrc: HBUI_ASSETS.settingsStorageIcon,
      },
      {
        id: 'account',
        zh: '账户',
        en: 'Account',
        descZh: 'Microsoft 与 Xbox Live 账户',
        descEn: 'Microsoft & Xbox Live profile',
        icon: 'Player',
        iconSrc: HBUI_ASSETS.settingsAccountIcon,
      },
      {
        id: 'subscriptions',
        zh: '订阅',
        en: 'Subscriptions',
        descZh: '查看与管理 Realms 与 Marketplace Pass 订阅',
        descEn: 'View and manage Realms & Marketplace Pass subscriptions',
        icon: 'RealmsSwirl',
        iconSrc: HBUI_ASSETS.settingsSubscriptionsIcon,
      },
      {
        id: 'creator',
        zh: '创作者',
        en: 'Creator',
        descZh: '内容日志与脚本调试选项',
        descEn: 'Content log and scripting debug options',
        icon: 'Brush',
        iconSrc: HBUI_ASSETS.settingsCreatorIcon,
      },
      {
        id: 'preview',
        zh: '预览',
        en: 'Preview',
        descZh: 'Ore UI 与实验性功能预览选项',
        descEn: 'Ore UI and experimental preview options',
        icon: 'Information',
        iconSrc: HBUI_ASSETS.settingsPreviewIcon,
      },
    ],
  },
];

const ALL_SETTINGS_TABS: readonly SettingsNavItemSpec[] = [
  ...SETTINGS_NAV_GROUPS.flatMap((g) => g.items),
  {
    id: 'howToPlay',
    zh: '游戏指南',
    en: 'How to Play',
    descZh: '基础操作、合成与多人游戏指南',
    descEn: 'Controls, crafting, and multiplayer guide',
    icon: 'DocsPage',
    iconSrc: HBUI_ASSETS.settingsGeneralIcon,
  },
];

function normalizeSettingsTab(raw?: string): SettingsTabId {
  if (!raw) return 'general';
  const cleaned = raw.replace(/^known-prefix:/, '');
  if (cleaned === 'joycon-mouse') return 'controller';
  if (cleaned === 'keyboard-and-mouse') return 'keyboardAndMouse';
  if (cleaned === 'view_subscriptions') return 'subscriptions';
  if (cleaned === 'game') return 'general';
  const hit = ALL_SETTINGS_TABS.find((t) => t.id === cleaned);
  return hit ? hit.id : 'general';
}

type SettingsSideEffectModal = 'none' | 'ttsError' | 'fontLicense' | 'tinkeringList';

function resolveModalFromVariant(variant?: string, preset?: string): SettingsSideEffectModal {
  if (preset === 'error') return 'ttsError';
  if (!variant) return 'none';
  if (variant.includes('TTSError') || variant.includes('modal/0')) return 'ttsError';
  if (variant.includes('FontLicense') || variant.includes('modal/1')) return 'fontLicense';
  if (variant.includes('TinkeringList') || variant.includes('modal/2')) return 'tinkeringList';
  return 'none';
}

const DEFAULT_KEYBINDS: ReadonlyArray<{
  readonly id: string;
  readonly zh: string;
  readonly en: string;
  readonly def: string;
}> = [
  { id: 'attack', zh: '攻击 / 摧毁', en: 'Attack / Destroy', def: 'Mouse 1' },
  { id: 'use', zh: '使用物品 / 放置方块', en: 'Use Item / Place Block', def: 'Mouse 2' },
  { id: 'forward', zh: '向前移动', en: 'Move Forward', def: 'W' },
  { id: 'back', zh: '向后移动', en: 'Move Back', def: 'S' },
  { id: 'left', zh: '向左扫射', en: 'Strafe Left', def: 'A' },
  { id: 'right', zh: '向右扫射', en: 'Strafe Right', def: 'D' },
  { id: 'jump', zh: '跳跃', en: 'Jump', def: 'Space' },
  { id: 'sneak', zh: '潜行', en: 'Sneak', def: 'Shift' },
  { id: 'sprint', zh: '疾跑', en: 'Sprint', def: 'Ctrl' },
  { id: 'inventory', zh: '物品栏', en: 'Inventory', def: 'E' },
  { id: 'drop', zh: '丢弃物品', en: 'Drop Item', def: 'Q' },
  { id: 'chat', zh: '打开聊天', en: 'Open Chat', def: 'T' },
  { id: 'perspective', zh: '切换视角', en: 'Toggle Perspective', def: 'F5' },
];

const FONT_LICENSE_TEXT = `Minecraft - Noto Sans Font License (SIL Open Font License 1.1)
Copyright 2012-2026 Google LLC / Mojang AB.

This Font Software is licensed under the SIL Open Font License, Version 1.1.
Permission is hereby granted, free of charge, to any person obtaining a copy of the Font Software, to use, study, copy, merge, embed, modify, redistribute, and sell modified and unmodified copies of the Font Software.`;

const TINKERING_LIST_TEXT = `Active Treatments (Bedrock 1.26.71 Offline):
- oreui.settings.v2_hub = true
- oreui.storage.cloud_sync_v2 = true
- oreui.graphics.vibrant_visuals = true
- mc.safety.service_driven_report_reasons = true
- oreui.inbox.gifts_and_gamedrop = true`;

/* ==================== 1. OreUISettings (oreui_settings) ==================== */

export function OreUISettingsScreen({
  ctx,
}: {
  readonly ctx: T2TemplateRenderContext;
}): React.ReactElement {
  const playSound = useSysSound();
  const { message: toastMsg, showToast } = useTransientToast();

  const [activeTab, setActiveTab] = useState<SettingsTabId>(() =>
    normalizeSettingsTab(ctx.activeTab),
  );
  const [drawerOpen, setDrawerOpen] = useState(false);
  const [activeModal, setActiveModal] = useState<SettingsSideEffectModal>(() =>
    resolveModalFromVariant(ctx.variant, ctx.mockPreset),
  );

  // Sync external workbench tab/variant changes
  useEffect(() => {
    if (ctx.activeTab) setActiveTab(normalizeSettingsTab(ctx.activeTab));
  }, [ctx.activeTab]);

  useEffect(() => {
    setActiveModal(resolveModalFromVariant(ctx.variant, ctx.mockPreset));
  }, [ctx.variant, ctx.mockPreset]);

  // Interactive Settings State
  // Accessibility
  const [ttsUi, setTtsUi] = useState(false);
  const [ttsChat, setTtsChat] = useState(false);
  const [ttsVolume, setTtsVolume] = useState(100);
  const [chatJoinMessage, setChatJoinMessage] = useState(false);
  const [screenAnim, setScreenAnim] = useState(true);
  const [chatBgOpacity, setChatBgOpacity] = useState(60);
  const [darknessIntensity, setDarknessIntensity] = useState(100);
  const [glintSpeed, setGlintSpeed] = useState(100);
  const [highContrastText, setHighContrastText] = useState(false);

  // Keyboard & Mouse
  const [mouseSens, setMouseSens] = useState(60);
  const [invertMouseY, setInvertMouseY] = useState(false);
  const [fullKeyboardPlay, setFullKeyboardPlay] = useState(false);
  const [smoothScroll, setSmoothScroll] = useState(true);
  const [keybinds, setKeybinds] = useState<Record<string, string>>(() =>
    Object.fromEntries(DEFAULT_KEYBINDS.map((k) => [k.id, k.def])),
  );

  // Controller
  const [padSens, setPadSens] = useState(50);
  const [padCursorSens, setPadCursorSens] = useState(100);
  const [padInvertY, setPadInvertY] = useState(false);
  const [swapAB, setSwapAB] = useState(false);
  const [swapXY, setSwapXY] = useState(false);
  const [padVibrate, setPadVibrate] = useState(true);
  const [hidePadHints, setHidePadHints] = useState(false);

  // Touch
  const [touchControlMode, setTouchControlMode] = useState('joystick_touch');
  const [touchSens, setTouchSens] = useState(50);
  const [buttonSize, setButtonSize] = useState(100);
  const [swapJumpSneak, setSwapJumpSneak] = useState(false);
  const [touchVibrate, setTouchVibrate] = useState(true);

  // Party
  const [partyInvitePolicy, setPartyInvitePolicy] = useState('friends');
  const [partyAutoVoice, setPartyAutoVoice] = useState(true);
  const [partyChatAlerts, setPartyChatAlerts] = useState(true);

  // General
  const [gamertagInput, setGamertagInput] = useState('SteveBuilder');
  const [autoUpdatePacks, setAutoUpdatePacks] = useState('wifi');
  const [trustedSkinsOnly, setTrustedSkinsOnly] = useState(true);
  const [websocketsEncrypted, setWebsocketsEncrypted] = useState(true);

  // Video
  const [gammaPreviewPct] = useState(55);
  const [fov, setFov] = useState(70);
  const [renderDist, setRenderDist] = useState(16);
  const [graphicsMode, setGraphicsMode] = useState('vibrant');
  const [fancySkies, setFancySkies] = useState(true);
  const [fancyLeaves, setFancyLeaves] = useState(true);
  const [smoothLighting, setSmoothLighting] = useState(true);
  const [viewBobbing, setViewBobbing] = useState(true);
  const [guiScaleMod, setGuiScaleMod] = useState(0);
  const [maxFps, setMaxFps] = useState(120);
  const [vsyncMode, setVsyncMode] = useState('adaptive');

  // Audio
  const [volMaster, setVolMaster] = useState(100);
  const [volMusic, setVolMusic] = useState(75);
  const [volSfx, setVolSfx] = useState(100);
  const [volAmbient, setVolAmbient] = useState(100);
  const [volBlocks, setVolBlocks] = useState(100);
  const [volHostile, setVolHostile] = useState(100);
  const [volFriendly, setVolFriendly] = useState(100);
  const [volPlayers, setVolPlayers] = useState(100);
  const [volJukebox, setVolJukebox] = useState(90);
  const [volWeather, setVolWeather] = useState(80);
  const [volTts, setVolTts] = useState(100);

  // Language
  const [selectedLang, setSelectedLang] = useState(
    ctx.locale.toLowerCase().startsWith('en') ? 'en_US' : 'zh_CN',
  );
  const [langSearch, setLangSearch] = useState('');

  // Storage
  const [storageMultiSelect, setStorageMultiSelect] = useState(false);
  const [selectedStorageCats, setSelectedStorageCats] = useState<string[]>([]);

  // Creator
  const [clientDiag, setClientDiag] = useState(true);
  const [contentLogGui, setContentLogGui] = useState(false);
  const [contentLogFile, setContentLogFile] = useState(true);
  const [debuggerMode, setDebuggerMode] = useState('connect');
  const [debuggerHost, setDebuggerHost] = useState('127.0.0.1');
  const [debuggerPort, setDebuggerPort] = useState('19144');
  const [slowWatchdog, setSlowWatchdog] = useState(true);
  const [slowThresholdMs, setSlowThresholdMs] = useState(25);

  // How to Play
  const [guideSearch, setGuideSearch] = useState('');

  // Preview
  const [enableNewSettingsUi, setEnableNewSettingsUi] = useState(true);
  const [enableTelemetryPreview, setEnableTelemetryPreview] = useState(false);

  const currentTabMeta =
    ALL_SETTINGS_TABS.find((t) => t.id === activeTab) ?? ALL_SETTINGS_TABS[0];

  const totalStorageMB = useMemo(
    () =>
      PRIMARY_NINE_STORAGE_CATEGORIES.reduce(
        (sum, cat) => sum + cat.items.reduce((s, it) => s + it.sizeMB, 0),
        0,
      ),
    [],
  );

  const handleSelectTab = (tabId: SettingsTabId): void => {
    playSound('random.click');
    setActiveTab(tabId);
    if (ctx.narrow && drawerOpen) {
      playSound('ui.drawer_close');
      setDrawerOpen(false);
    }
  };

  const toggleDrawer = (): void => {
    const next = !drawerOpen;
    playSound(next ? 'ui.drawer_open' : 'ui.drawer_close');
    setDrawerOpen(next);
  };

  const renderSidebarContent = (): React.ReactElement => (
    <ScrollView
      inputMode={ctx.inputMode}
      alwaysShowScrollbar={ctx.inputMode !== 'touch'}
      style={{ flex: 1, minHeight: 0 }}
    >
      <div style={{ display: 'flex', flexDirection: 'column', paddingBottom: '2.4rem' }}>
        {SETTINGS_NAV_GROUPS.map((group, gIdx) => (
          <React.Fragment key={group.id}>
            {gIdx > 0 && <div className="ore-sys-settings-sidebar-divider" />}
            {group.titleZh && (
              <div className="ore-sys-settings-sidebar-group-label">
                {L(ctx, group.titleZh, group.titleEn ?? group.titleZh)}
              </div>
            )}
            {group.items.map((item) => {
              const selected = item.id === activeTab;
              return (
                <button
                  key={item.id}
                  type="button"
                  data-testid={`settings-tab-${item.id}`}
                  aria-current={selected ? 'page' : undefined}
                  className={['ore-sys-settings-nav-item', selected ? 'is-selected' : '']
                    .filter(Boolean)
                    .join(' ')}
                  onClick={() => handleSelectTab(item.id)}
                >
                  <img
                    src={item.iconSrc}
                    alt=""
                    className="ore-sys-settings-nav-icon"
                  />
                  <span className="ore-sys-settings-nav-label">
                    {L(ctx, item.zh, item.en)}
                  </span>
                </button>
              );
            })}
          </React.Fragment>
        ))}
      </div>
    </ScrollView>
  );

  const languageOptions = useMemo(() => {
    const all = [
      { value: 'zh_CN', label: '简体中文 (中国)', description: 'Simplified Chinese' },
      { value: 'zh_TW', label: '繁體中文 (台灣)', description: 'Traditional Chinese' },
      { value: 'en_US', label: 'English (US)', description: 'United States' },
      { value: 'en_GB', label: 'English (UK)', description: 'United Kingdom' },
      { value: 'ja_JP', label: '日本語 (日本)', description: 'Japanese' },
      { value: 'ko_KR', label: '한국어 (대한민국)', description: 'Korean' },
      { value: 'de_DE', label: 'Deutsch (Deutschland)', description: 'German' },
      { value: 'fr_FR', label: 'Français (France)', description: 'French' },
      { value: 'es_ES', label: 'Español (España)', description: 'Spanish' },
    ];
    const q = langSearch.trim().toLowerCase();
    if (!q) return all;
    return all.filter(
      (o) => o.label.toLowerCase().includes(q) || o.description.toLowerCase().includes(q),
    );
  }, [langSearch]);

  const renderTabContent = (): React.ReactElement => {
    if (ctx.mockPreset === 'empty') {
      return (
        <EmptyStateMessage
          title={L(ctx, '未找到设置界面', 'Settings screen not found')}
          text={L(
            ctx,
            `你访问的链接可能已失效，或该设置界面在最近的更新中已被移除。界面名称：${activeTab}`,
            `The link you followed may be broken, or this settings tab was removed. Tab: ${activeTab}`,
          )}
          imgSrc={HBUI_ASSETS.noContent}
          buttons={[
            {
              label: L(ctx, '返回通用设置', 'Go to General'),
              role: 'primary',
              onClick: () => setActiveTab('general'),
            },
          ]}
        />
      );
    }

    switch (activeTab) {
      case 'accessibility':
        return (
          <>
            <div className="ore-sys-flush-header-block">
              <div className="ore-sys-flush-page-title">
                <Typography type="header5A">{L(ctx, '可访问性', 'Accessibility')}</Typography>
                <Typography type="bodySmall" variant="dimmer">
                  {L(ctx, '《Minecraft》适合所有人，包括你', 'Minecraft is for everyone, including you')}
                </Typography>
              </div>
              <div className="ore-sys-flush-sub-title">
                <Typography type="body">{L(ctx, '文字转语音输出', 'Text To Speech')}</Typography>
                <Typography type="bodySmall" variant="dimmer">
                  {L(ctx, '调整你听到屏幕上文字的方式', 'Adjust how you hear on-screen text')}
                </Typography>
              </div>
            </div>

            <Switch
              title={L(ctx, 'UI 文本转语音输出', 'Text To Speech For UI')}
              description={L(
                ctx,
                '听取菜单选项和其他 UI 元素',
                'Listen to menu options and other UI elements',
              )}
              value={ttsUi}
              onChange={(v) => {
                setTtsUi(v);
                if (v && selectedLang === 'zh_CN') {
                  showToast(L(ctx, '已启用 UI 语音朗读', 'UI narration enabled'));
                }
              }}
              data-testid="settings-switch-tts-ui"
            />
            <Switch
              title={L(ctx, '聊天文本转语音输出', 'Text To Speech For Chat')}
              description={L(
                ctx,
                '使用文字转语音功能听取聊天消息',
                'Hear chat messages using Text To Speech',
              )}
              value={ttsChat}
              onChange={setTtsChat}
              data-testid="settings-switch-tts-chat"
            />
            <OptionPanel>
              <div className="ore-sys-slider-head">
                <div className="ore-sys-slider-head-copy">
                  <Typography type="body">{L(ctx, '文本转语音', 'Text To Speech')}</Typography>
                  <Typography type="bodySmall" variant="dimmer">
                    {L(ctx, '游戏文本转语音的声音', 'Volume of in-game Text To Speech')}
                  </Typography>
                </div>
                <Typography type="body">{ttsVolume}%</Typography>
              </div>
              <Spacing size={2} />
              <Slider
                bare
                value={ttsVolume}
                range={[0, 100]}
                step={1}
                showSteps={false}
                onChange={setTtsVolume}
              />
            </OptionPanel>
            <Switch
              title={L(ctx, '加入聊天说明', 'Open Chat Message')}
              description={L(
                ctx,
                '加入世界时获取如何开启聊天的提醒',
                'Get a reminder on how to open chat when joining a world',
              )}
              value={chatJoinMessage}
              onChange={setChatJoinMessage}
            />

            <div className="ore-sys-flush-section-block">
              <Typography type="body">{L(ctx, '游戏', 'Gameplay')}</Typography>
              <Typography type="bodySmall" variant="dimmer">
                {L(
                  ctx,
                  '更改游戏中的视觉效果和摄像头移动的辅助功能选项',
                  'Accessibility options for visual effects and camera movement',
                )}
              </Typography>
            </div>
            <Switch
              title={L(ctx, '启用屏幕动画', 'Enable Screen Animations')}
              description={L(
                ctx,
                '控制抽屉滑入、按钮弹性与开关过渡动画。',
                'Controls drawer transitions, bounce effects, and animated GIFs.',
              )}
              value={screenAnim}
              onChange={setScreenAnim}
            />
            <Switch
              title={L(ctx, '高对比度焦点边框', 'High-Contrast Focus Outline')}
              value={highContrastText}
              onChange={setHighContrastText}
            />
            <Slider
              title={L(ctx, '背景透明度（聊天与字幕）', 'Chat & Subtitle Background Opacity')}
              description={L(
                ctx,
                '调整聊天消息和字幕的背景透明度。',
                'Adjust background opacity behind chat and closed captions.',
              )}
              value={chatBgOpacity}
              range={[0, 100]}
              step={5}
              unit="%"
              onChange={setChatBgOpacity}
            />
            <Slider
              title={L(ctx, '黑暗效果强度', 'Darkness Effect Strength')}
              value={darknessIntensity}
              range={[0, 100]}
              step={5}
              unit="%"
              onChange={setDarknessIntensity}
            />
            <Slider
              title={L(ctx, '附魔光效速度', 'Glint Speed')}
              value={glintSpeed}
              range={[0, 100]}
              step={5}
              unit="%"
              onChange={setGlintSpeed}
            />
            <PanelWithAction
              title={L(ctx, '检查语音引擎兼容性', 'Check TTS Language Support')}
              description={L(
                ctx,
                '测试当前系统语言的语音输出可用性。',
                'Verify text-to-speech availability for the active locale.',
              )}
              buttons={
                <Button
                  variant="secondary"
                  onClick={() => setActiveModal('ttsError')}
                  data-testid="settings-panel-button"
                >
                  {L(ctx, '测试语音', 'Test TTS')}
                </Button>
              }
            />
          </>
        );

      case 'keyboardAndMouse':
        return (
          <>
            <SettingsSectionHeader
              title={L(ctx, '鼠标设置', 'Mouse Settings')}
            />
            <Slider
              title={L(ctx, '灵敏度', 'Sensitivity')}
              value={mouseSens}
              range={[10, 100]}
              step={1}
              unit="%"
              onChange={setMouseSens}
            />
            <Switch
              title={L(ctx, '反转 Y 轴', 'Invert Y-Axis')}
              value={invertMouseY}
              onChange={setInvertMouseY}
            />
            <Switch
              title={L(ctx, '平滑滚动', 'Smooth Scroll')}
              value={smoothScroll}
              onChange={setSmoothScroll}
            />
            <Switch
              title={L(ctx, '全键盘游戏', 'Full Keyboard Gameplay')}
              description={L(
                ctx,
                '仅使用键盘方向键与快捷键控制视角与交互。',
                'Play using keyboard bindings without requiring a mouse.',
              )}
              value={fullKeyboardPlay}
              onChange={setFullKeyboardPlay}
            />

            <SettingsSectionHeader
              title={L(ctx, '键盘布局', 'Keyboard Layout')}
              description={L(
                ctx,
                '点击任意按键框进入捕获模式，按新按键完成重绑定，按 Esc 取消。',
                'Click any binding to enter capture mode and press a new key.',
              )}
              action={
                <Button
                  variant="secondary"
                  Icon="Reset"
                  onClick={() => {
                    setKeybinds(Object.fromEntries(DEFAULT_KEYBINDS.map((k) => [k.id, k.def])));
                    showToast(L(ctx, '已将全部键位重置为默认设置', 'All keybinds reset to default'));
                  }}
                >
                  {L(ctx, '重置为默认', 'Reset All')}
                </Button>
              }
            />
            <div className="ore-sys-keybind-stack">
              {DEFAULT_KEYBINDS.map((kb) => (
                <div key={kb.id} className="ore-sys-keybind-row">
                  <KeybindInputField
                    title={L(ctx, kb.zh, kb.en)}
                    value={keybinds[kb.id]}
                    defaultValue={kb.def}
                    onChange={(nextKey) =>
                      setKeybinds((prev) => ({ ...prev, [kb.id]: nextKey }))
                    }
                    onReset={() =>
                      setKeybinds((prev) => ({ ...prev, [kb.id]: kb.def }))
                    }
                  />
                </div>
              ))}
            </div>
          </>
        );

      case 'controller':
        return (
          <>
            <SettingsSectionHeader
              title={L(ctx, '控制器设置', 'Controller Settings')}
            />
            <Slider
              title={L(ctx, '控制器灵敏度', 'Controller Sensitivity')}
              value={padSens}
              range={[10, 100]}
              step={1}
              unit="%"
              onChange={setPadSens}
            />
            <Slider
              title={L(ctx, '控制器光标灵敏度', 'Controller Cursor Sensitivity')}
              value={padCursorSens}
              range={[50, 200]}
              step={5}
              unit="%"
              onChange={setPadCursorSens}
            />
            <Switch
              title={L(ctx, '反转 Y 轴', 'Invert Y-Axis')}
              value={padInvertY}
              onChange={setPadInvertY}
            />
            <Switch
              title={L(ctx, '交换 A 和 B 按钮', 'Swap A and B Buttons')}
              description={L(
                ctx,
                '在菜单确认与返回操作间切换按钮映射。',
                'Swaps confirm and back face button bindings across menus.',
              )}
              value={swapAB}
              onChange={setSwapAB}
            />
            <Switch
              title={L(ctx, '交换 X 和 Y 按钮', 'Swap X and Y Buttons')}
              value={swapXY}
              onChange={setSwapXY}
            />
            <Switch
              title={L(ctx, '震动反馈', 'Vibration')}
              value={padVibrate}
              onChange={setPadVibrate}
            />
            <Switch
              title={L(ctx, '隐藏控制器提示', 'Hide Controller Hints')}
              value={hidePadHints}
              onChange={setHidePadHints}
            />
          </>
        );

      case 'touch':
        return (
          <>
            <SettingsSectionHeader
              title={L(ctx, '触控方案', 'Touch Control Scheme')}
            />
            <Toggles
              title={L(ctx, '控制模式', 'Control Mode')}
              narrow={ctx.narrow}
              value={touchControlMode}
              onChange={setTouchControlMode}
              options={[
                {
                  value: 'dpad_touch',
                  label: L(ctx, '方向键与轻触', 'D-Pad & Tap'),
                  description: L(
                    ctx,
                    '经典十字方向键配合点击屏幕交互。',
                    'Classic directional pad with direct screen tapping.',
                  ),
                },
                {
                  value: 'joystick_touch',
                  label: L(ctx, '摇杆与轻触', 'Joystick & Tap'),
                  description: L(
                    ctx,
                    '现代虚拟摇杆移动，点击方块直接交互。',
                    'Virtual thumbstick movement with tap-to-interact.',
                  ),
                },
                {
                  value: 'joystick_crosshair',
                  label: L(ctx, '摇杆与准星', 'Joystick & Crosshair'),
                  description: L(
                    ctx,
                    '中心准星瞄准配合独立动作按键。',
                    'Center crosshair targeting with dedicated action buttons.',
                  ),
                },
              ]}
            />
            <PanelWithAction
              title={L(ctx, '自定义触控布局', 'Customize Controls')}
              description={L(
                ctx,
                '拖拽调整移动端操作按钮位置与透明度。',
                'Reposition and resize mobile HUD action controls.',
              )}
              buttons={
                <Button
                  variant="secondary"
                  onClick={() =>
                    showToast(L(ctx, '已打开自定义触控布局预览', 'Opened touch layout editor'))
                  }
                >
                  {L(ctx, '自定义', 'Customize')}
                </Button>
              }
            />
            <Slider
              title={L(ctx, '按键大小', 'Button Size')}
              value={buttonSize}
              range={[50, 150]}
              step={5}
              unit="%"
              onChange={setButtonSize}
            />
            <Slider
              title={L(ctx, '轻触灵敏度', 'Touch Sensitivity')}
              value={touchSens}
              range={[10, 100]}
              step={1}
              unit="%"
              onChange={setTouchSens}
            />
            <Switch
              title={L(ctx, '交换跳跃和潜行', 'Swap Jump and Sneak')}
              value={swapJumpSneak}
              onChange={setSwapJumpSneak}
            />
            <Switch
              title={L(ctx, '销毁方块时震动', 'Destroy Block Vibrate')}
              value={touchVibrate}
              onChange={setTouchVibrate}
            />
          </>
        );

      case 'party':
        return (
          <>
            <SettingsSectionHeader
              title={L(ctx, '队伍社交设置', 'Party Settings')}
            />
            <Banner role="informative" icon="Party">
              <Banner.Text>
                {L(
                  ctx,
                  '队伍功能允许你与最多 8 名跨平台好友组队，同步加入世界、Realms 与特色服务器。',
                  'Parties let you group up with up to 8 cross-platform friends to join worlds and servers together.',
                )}
              </Banner.Text>
            </Banner>
            <Dropdown
              title={L(ctx, '谁可以邀请我加入队伍', 'Who can invite me to a Party')}
              value={partyInvitePolicy}
              onChange={setPartyInvitePolicy}
              options={[
                { value: 'everyone', label: L(ctx, '所有人', 'Everyone') },
                { value: 'friends', label: L(ctx, '仅好友', 'Friends Only') },
                { value: 'off', label: L(ctx, '关闭邀请', 'No One') },
              ]}
            />
            <Switch
              title={L(ctx, '加入队伍时自动连接队伍聊天', 'Auto-connect to Party Chat')}
              value={partyAutoVoice}
              onChange={setPartyAutoVoice}
            />
            <Switch
              title={L(ctx, '显示队伍消息与资格通知', 'Show Party Notifications')}
              value={partyChatAlerts}
              onChange={setPartyChatAlerts}
            />
          </>
        );

      case 'general':
        return (
          <>
            <PanelWithAction
              title={L(ctx, '欢迎观看设计预览！', 'Welcome to the design preview!')}
              description={L(
                ctx,
                '我们想听听您对这个新设计的意见。请注意新设计还未完工，一些功能可能缺失。',
                'We would love to hear your thoughts on the refreshed Ore UI Settings design.',
              )}
              buttons={
                <Button
                  variant="secondary"
                  Icon="ExternalLink"
                  onClick={() =>
                    showToast(L(ctx, '已打开反馈页面 feedback.minecraft.net', 'Opening feedback portal'))
                  }
                >
                  {L(ctx, '提供反馈', 'Give Feedback')}
                </Button>
              }
            />

            <SettingsSectionHeader title={L(ctx, '个人资料与网络', 'Profile & Network')} />
            <ProfanityFilteredTextField
              label={L(ctx, '离线显示名称', 'Offline Display Name')}
              description={L(
                ctx,
                '未登录 Microsoft 账户时用于局域网多人游戏的昵称（受不当用语过滤保护）。',
                'Name displayed in LAN multiplayer when signed out (profanity filtered).',
              )}
              value={gamertagInput}
              onChange={setGamertagInput}
              maxLength={24}
              clearable
            />
            <Dropdown
              title={L(ctx, '自动更新已解锁的包', 'Auto Update Unlocked Packs')}
              value={autoUpdatePacks}
              onChange={setAutoUpdatePacks}
              options={[
                { value: 'off', label: L(ctx, '关闭', 'Off') },
                { value: 'wifi', label: L(ctx, '仅使用 Wi-Fi', 'On with Wi-Fi only') },
                {
                  value: 'wifi_cell',
                  label: L(ctx, 'Wi-Fi 或移动数据', 'On with Wi-Fi or Cellular'),
                },
              ]}
            />
            <Switch
              title={L(ctx, '仅允许受信任的皮肤', 'Only Allow Trusted Skins')}
              description={L(
                ctx,
                '隐藏非官方市场或未经验证的自定义皮肤。',
                'Hide custom skins from unverified third-party sources.',
              )}
              value={trustedSkinsOnly}
              onChange={setTrustedSkinsOnly}
            />
            <Switch
              title={L(ctx, '需要加密 WebSocket', 'Require Encrypted WebSockets')}
              value={websocketsEncrypted}
              onChange={setWebsocketsEncrypted}
            />

            <SettingsSectionHeader title={L(ctx, '归属与许可证', 'Attribution & Licenses')} />
            <PanelWithAction
              title={L(ctx, 'Minecraft - Noto Sans 字体证书', 'Minecraft - Noto Sans Font License')}
              description={L(
                ctx,
                '查看内置字体软件包与 SIL 开源许可证声明。',
                'Inspect embedded Noto Sans font software license terms.',
              )}
              buttons={
                <Button variant="secondary" onClick={() => setActiveModal('fontLicense')}>
                  {L(ctx, '查看证书', 'View License')}
                </Button>
              }
            />
            <PanelWithAction
              title={L(ctx, '改造列表', 'Tinkering List')}
              description={L(
                ctx,
                '查看当前客户端已激活的 Ore UI 实验性特性开关。',
                'Inspect active treatment flags enabled for this build.',
              )}
              buttons={
                <Button variant="secondary" onClick={() => setActiveModal('tinkeringList')}>
                  {L(ctx, '查看列表', 'Inspect')}
                </Button>
              }
            />
            <DescriptionList>
              <DescriptionList.Pair
                icon="Information"
                label={L(ctx, '游戏版本', 'Game Version')}
                value="v1.26.71 (Ore UI v2)"
              />
              <DescriptionList.Pair
                icon="Block"
                label={L(ctx, '协议版本', 'Protocol Version')}
                value="800 • Bedrock International"
              />
            </DescriptionList>
          </>
        );

      case 'video':
        return (
          <>
            <SettingsSectionHeader title={L(ctx, '显示与亮度', 'Display & Brightness')} />
            <PanelWithAction
              title={L(ctx, '亮度校准', 'Brightness Calibration')}
              description={L(
                ctx,
                `当前伽马亮度：${gammaPreviewPct}%。进入苦力怕亮度目标校准界面微调暗部细节。`,
                `Current gamma: ${gammaPreviewPct}%. Open Creeper luminance target calibration.`,
              )}
              buttons={
                <Button
                  variant="primary"
                  onClick={() => {
                    playSound('random.click');
                    if (ctx.onNavigate) {
                      ctx.onNavigate('/oreui-settings/gamma');
                    } else {
                      showToast(L(ctx, '跳转至 /oreui-settings/gamma', 'Navigate -> /oreui-settings/gamma'));
                    }
                  }}
                >
                  {L(ctx, '调整亮度', 'Adjust Brightness')}
                </Button>
              }
            />
            <Slider
              title={L(ctx, '视野范围', 'Field of View')}
              description={L(ctx, '游戏内摄像机的视角。', 'Camera viewing angle in gameplay.')}
              value={fov}
              range={[30, 110]}
              step={1}
              unit="°"
              minValueText={L(ctx, '普通', 'Normal')}
              maxValueText={L(ctx, '广角', 'Quake Pro')}
              onChange={setFov}
            />
            <Slider
              title={L(ctx, '渲染距离', 'Render Distance')}
              description={L(
                ctx,
                '较高的区块数量会增加显存与处理器负载。',
                'Higher chunk distances increase GPU and CPU usage.',
              )}
              value={renderDist}
              range={[6, 32]}
              step={2}
              showSteps
              unit={L(ctx, ' 区块', ' chunks')}
              onChange={setRenderDist}
            />

            <SettingsSectionHeader title={L(ctx, '图形质量', 'Graphics Quality')} />
            <Toggles
              title={L(ctx, '图形模式', 'Graphics Mode')}
              narrow={ctx.narrow}
              value={graphicsMode}
              onChange={setGraphicsMode}
              options={[
                { value: 'simple', label: L(ctx, '流畅', 'Simple') },
                { value: 'fancy', label: L(ctx, '花俏', 'Fancy') },
                { value: 'vibrant', label: L(ctx, '鲜明视觉', 'Vibrant Visuals') },
              ]}
            />
            <Switch
              title={L(ctx, '美丽的天空', 'Beautiful Skies')}
              description={L(ctx, '显示太阳、月亮、星星和大气效果。', 'Render sun, moon, stars, and atmosphere.')}
              value={fancySkies}
              onChange={setFancySkies}
            />
            <Switch
              title={L(ctx, '精美树叶', 'Fancy Leaves')}
              value={fancyLeaves}
              onChange={setFancyLeaves}
            />
            <Switch
              title={L(ctx, '平滑光照', 'Smooth Lighting')}
              value={smoothLighting}
              onChange={setSmoothLighting}
            />
            <Switch
              title={L(ctx, '视角晃动', 'View Bobbing')}
              value={viewBobbing}
              onChange={setViewBobbing}
            />
            <Slider
              title={L(ctx, 'UI 标度修正', 'GUI Scale Modifier')}
              value={guiScaleMod}
              range={[-2, 2]}
              step={1}
              showSteps
              minValueText={L(ctx, '小', 'Small')}
              maxValueText={L(ctx, '大', 'Large')}
              onChange={setGuiScaleMod}
            />
            <Slider
              title={L(ctx, '最大帧率', 'Max Framerate')}
              value={maxFps}
              range={[30, 240]}
              step={10}
              unit=" FPS"
              onChange={setMaxFps}
            />
            <Dropdown
              title={L(ctx, '垂直同步', 'VSync')}
              value={vsyncMode}
              onChange={setVsyncMode}
              options={[
                { value: 'off', label: L(ctx, '关闭', 'Off') },
                { value: 'on', label: L(ctx, '开启', 'On') },
                { value: 'adaptive', label: L(ctx, '自适应', 'Adaptive') },
              ]}
            />
          </>
        );

      case 'audio':
        return (
          <>
            <SettingsSectionHeader
              title={L(ctx, '音量混音', 'Volume Mixer')}
              description={L(
                ctx,
                '调整主音量以及各游戏音频通道的相对响度。',
                'Adjust main volume and individual gameplay audio channels.',
              )}
            />
            <Slider title={L(ctx, '主音量', 'Main Volume')} value={volMaster} range={[0, 100]} unit="%" onChange={setVolMaster} />
            <Slider title={L(ctx, '音乐', 'Music')} value={volMusic} range={[0, 100]} unit="%" onChange={setVolMusic} />
            <Slider title={L(ctx, '音效', 'Sound Effects')} value={volSfx} range={[0, 100]} unit="%" onChange={setVolSfx} />
            <Slider title={L(ctx, '环境音效', 'Ambient / Environment')} value={volAmbient} range={[0, 100]} unit="%" onChange={setVolAmbient} />
            <Slider title={L(ctx, '方块', 'Blocks')} value={volBlocks} range={[0, 100]} unit="%" onChange={setVolBlocks} />
            <Slider title={L(ctx, '敌对生物', 'Hostile Creatures')} value={volHostile} range={[0, 100]} unit="%" onChange={setVolHostile} />
            <Slider title={L(ctx, '友好生物', 'Friendly Creatures')} value={volFriendly} range={[0, 100]} unit="%" onChange={setVolFriendly} />
            <Slider title={L(ctx, '玩家', 'Players')} value={volPlayers} range={[0, 100]} unit="%" onChange={setVolPlayers} />
            <Slider title={L(ctx, '唱片机 / 音符盒', 'Jukebox / Note Blocks')} value={volJukebox} range={[0, 100]} unit="%" onChange={setVolJukebox} />
            <Slider title={L(ctx, '天气', 'Weather')} value={volWeather} range={[0, 100]} unit="%" onChange={setVolWeather} />
            <Slider title={L(ctx, '文本转语音音量', 'Text to Speech Volume')} value={volTts} range={[0, 100]} unit="%" onChange={setVolTts} />
          </>
        );

      case 'language':
        return (
          <>
            <SettingsSectionHeader
              title={L(ctx, '界面与游戏语言', 'Language')}
              description={L(
                ctx,
                '更改语言会即时刷新本地化词典与字体回退链。',
                'Changing language updates localized strings and font fallback chains.',
              )}
            />
            <TextField
              placeholder={L(ctx, '搜索语言...', 'Search languages...')}
              placeholderIcon="Search"
              value={langSearch}
              onChange={setLangSearch}
              clearable
            />
            <RadioGroup
              title={L(ctx, '可用语言', 'Available Languages')}
              value={selectedLang}
              onChange={(val) => {
                setSelectedLang(val);
                showToast(L(ctx, `已选择语言：${val}`, `Selected language: ${val}`));
              }}
              options={languageOptions}
            />
          </>
        );

      case 'storage':
        return (
          <>
            <SettingsSectionHeader
              title={L(ctx, '存储空间概览', 'Storage Overview')}
              action={
                <Button
                  variant={storageMultiSelect ? 'primary' : 'secondary'}
                  onClick={() => {
                    setStorageMultiSelect((v) => !v);
                    setSelectedStorageCats([]);
                  }}
                >
                  {storageMultiSelect
                    ? L(ctx, '完成多选', 'Done Selecting')
                    : L(ctx, '多重选择', 'Multiselect')}
                </Button>
              }
            />
            <div className="ore-sys-storage-gauge">
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                <Typography type="body">
                  {L(ctx, '本地已使用空间', 'Local Storage Used')}
                </Typography>
                <Typography type="body" variant="dimmer">
                  {formatSizeMB(totalStorageMB)} / 8.00 GB
                </Typography>
              </div>
              <ProgressBar
                percentage={Math.min(100, Math.round((totalStorageMB / 8192) * 100))}
                tall
                fillColor="#6cc349"
                fillComplement={{ percentage: 12, color: '#8cb3ff' }}
              />
              <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '1.2rem', color: '#b1b2b5' }}>
                <span>{L(ctx, '■ 本地世界与资源包', '■ Worlds & Packs')}</span>
                <span>{L(ctx, '■ 市场与服务器缓存', '■ Cached Data')}</span>
              </div>
            </div>

            <div className="ore-sys-storage-cat-grid">
              {PRIMARY_NINE_STORAGE_CATEGORIES.map((cat) => {
                const catMB = cat.items.reduce((acc, it) => acc + it.sizeMB, 0);
                const isSelected = selectedStorageCats.includes(cat.key);
                return (
                  <button
                    key={cat.key}
                    type="button"
                    className={['ore-sys-storage-cat-row', isSelected ? 'is-active' : '']
                      .filter(Boolean)
                      .join(' ')}
                    onClick={() => {
                      playSound('random.click');
                      if (storageMultiSelect) {
                        setSelectedStorageCats((prev) =>
                          prev.includes(cat.key)
                            ? prev.filter((k) => k !== cat.key)
                            : [...prev, cat.key],
                        );
                      } else if (ctx.onNavigate) {
                        ctx.onNavigate(`/storage/list/${cat.key}`);
                      } else {
                        showToast(
                          L(
                            ctx,
                            `打开存储分类：${cat.titleZh} (${cat.items.length} 项)`,
                            `Open storage category: ${cat.titleEn} (${cat.items.length} items)`,
                          ),
                        );
                      }
                    }}
                  >
                    <Icon name={cat.icon} width="2.2rem" height="2.2rem" color="#ffffff" />
                    <div style={{ flex: 1, minWidth: 0 }}>
                      <Typography type="body">
                        {L(ctx, cat.titleZh, cat.titleEn)} ({cat.items.length})
                      </Typography>
                    </div>
                    <Typography type="body" variant="dimmer">
                      {formatSizeMB(catMB)}
                    </Typography>
                    <Icon name="ChevronRight" width="1.6rem" height="1.6rem" color="#d0d1d4" />
                  </button>
                );
              })}
            </div>

            {storageMultiSelect && selectedStorageCats.length > 0 && (
              <PanelWithAction
                title={L(
                  ctx,
                  `已选择 ${selectedStorageCats.length} 个分类`,
                  `${selectedStorageCats.length} categories selected`,
                )}
                buttons={
                  <Button
                    variant="destructive"
                    Icon="Delete"
                    onClick={() => {
                      setSelectedStorageCats([]);
                      setStorageMultiSelect(false);
                      showToast(L(ctx, '已清理所选分类中的临时缓存', 'Cleared selected cache items'));
                    }}
                  >
                    {L(ctx, '删除所选', 'Delete Selected')}
                  </Button>
                }
              />
            )}
          </>
        );

      case 'account':
        return (
          <>
            <SettingsSectionHeader title={L(ctx, 'Microsoft 账户', 'Microsoft Account')} />
            <OptionPanel>
              <div style={{ display: 'flex', flexDirection: 'row', alignItems: 'center', gap: '1.4rem', flexWrap: 'wrap' }}>
                <PlayerAvatar
                  src={HBUI_ASSETS.steveThumb}
                  variant="large"
                  status="online"
                  identityBadge="xbox"
                />
                <div style={{ flex: 1, minWidth: '16rem' }}>
                  <Typography type="header5A">SteveBuilder</Typography>
                  <Spacing size={1} />
                  <Typography type="captionShort" variant="dimmer">
                    {L(ctx, '已连接至 Xbox Live • 云存档同步已开启', 'Connected to Xbox Live • Cloud Sync Active')}
                  </Typography>
                </div>
                <Tag role="primaryTint" bordered>
                  {L(ctx, '已登录', 'Signed In')}
                </Tag>
              </div>
            </OptionPanel>
            <PanelWithAction
              title={L(ctx, '管理 Microsoft 账户', 'Manage Microsoft Account')}
              description={L(
                ctx,
                '在浏览器中查看隐私设置、多人游戏权限与家庭安全规则。',
                'Manage privacy, multiplayer permissions, and Xbox family settings.',
              )}
              buttons={
                <Button
                  variant="secondary"
                  Icon="ExternalLink"
                  onClick={() =>
                    ctx.onNavigate
                      ? ctx.onNavigate('/msa-profile')
                      : showToast(L(ctx, '打开个人资料 /msa-profile', 'Open /msa-profile'))
                  }
                >
                  {L(ctx, '管理账户', 'Manage')}
                </Button>
              }
            />
            <PanelWithAction
              title={L(ctx, '取消关联 Microsoft 账户', 'Unlink Microsoft Account')}
              description={L(
                ctx,
                '解除当前平台账号与 Microsoft 账户之间的绑定。',
                'Disconnect your Microsoft Account from this platform.',
              )}
              buttons={
                <Button
                  variant="destructive"
                  onClick={() =>
                    ctx.onNavigate
                      ? ctx.onNavigate('/account-unlink')
                      : showToast(L(ctx, '跳转至 /account-unlink', 'Navigate -> /account-unlink'))
                  }
                >
                  {L(ctx, '取消链接', 'Unlink')}
                </Button>
              }
            />
          </>
        );

      case 'subscriptions':
        return (
          <>
            <SettingsSectionHeader title={L(ctx, '我的订阅', 'Active Subscriptions')} />
            <HeroMediaCard
              title="Realms Plus (10 人服务器)"
              subtitle={L(ctx, '有效订阅', 'Active Subscription')}
              description={L(
                ctx,
                '包含 150+ 市场精选内容与全天候多人专属服务器，下次续订：2027-01-27。',
                'Includes 150+ Marketplace packs and 24/7 multiplayer world. Renews 2027-01-27.',
              )}
              imageSrc={HBUI_ASSETS.realmsPlusBanner}
              narrow={ctx.narrow}
              buttonProps={{
                label: L(ctx, '管理订阅', 'Manage Subscription'),
                role: 'primary',
                onClick: () =>
                  showToast(L(ctx, '已打开 Realms Plus 订阅管理', 'Opened Realms Plus management')),
              }}
            />
            <HeroMediaCard
              title="Marketplace Pass"
              subtitle={L(ctx, '可试用 30 天', '30-Day Trial Available')}
              description={L(
                ctx,
                '畅玩每月轮换的 150+ 精选世界、材质包、皮肤包与混搭包。',
                'Play 150+ rotating worlds, texture packs, skin packs, and mash-ups every month.',
              )}
              imageSrc={HBUI_ASSETS.mppBanner}
              narrow={ctx.narrow}
              buttonProps={{
                label: L(ctx, '了解详情', 'Learn More'),
                role: 'secondary',
                onClick: () =>
                  showToast(L(ctx, '查看 Marketplace Pass 详情', 'Viewing Marketplace Pass details')),
              }}
            />
          </>
        );

      case 'creator':
        return (
          <>
            <SettingsSectionHeader title={L(ctx, '创作者与内容日志', 'Creator & Content Logs')} />
            <Switch
              title={L(ctx, '启用客户端诊断', 'Enable Client Diagnostics')}
              description={L(
                ctx,
                '查看 VS Code 中的统计数据以评估性能（实体数、内存与区块数）。',
                'Stream entity counts, memory usage, and chunk stats to VS Code.',
              )}
              value={clientDiag}
              onChange={setClientDiag}
            />
            <Switch
              title={L(ctx, '启用内容日志 GUI', 'Enable Content Log GUI')}
              value={contentLogGui}
              onChange={setContentLogGui}
            />
            <Switch
              title={L(ctx, '启用内容日志文件', 'Enable Content Log File')}
              value={contentLogFile}
              onChange={setContentLogFile}
            />
            <SettingsSectionHeader title={L(ctx, '脚本调试器设置', 'Script Debugger Settings')} />
            <Dropdown
              title={L(ctx, '附加模式', 'Attach Mode')}
              value={debuggerMode}
              onChange={setDebuggerMode}
              options={[
                { value: 'connect', label: L(ctx, '连接', 'Connect') },
                { value: 'listen', label: L(ctx, '监听', 'Listen') },
              ]}
            />
            <TextField
              label={L(ctx, '主机', 'Host')}
              value={debuggerHost}
              onChange={setDebuggerHost}
            />
            <TextField
              label={L(ctx, '端口', 'Port')}
              value={debuggerPort}
              isNumber
              onChange={setDebuggerPort}
            />
            <Switch
              title={L(ctx, '慢速脚本警告', 'Slow Script Warning')}
              value={slowWatchdog}
              onChange={setSlowWatchdog}
            />
            <Slider
              title={L(ctx, '平均超过阈值', 'Average Over Threshold')}
              value={slowThresholdMs}
              range={[5, 100]}
              step={5}
              unit={L(ctx, ' 毫秒', ' ms')}
              disabled={!slowWatchdog}
              onChange={setSlowThresholdMs}
            />
            <PanelWithAction
              title={L(ctx, '删除诊断和分析器截取', 'Delete Diagnostics & Profiler Captures')}
              description={L(
                ctx,
                '删除所有诊断 (*.mcstats) 和分析器 (*.cpuprofile) 截取。',
                'Delete all diagnostic (*.mcstats) and profiler (*.cpuprofile) captures.',
              )}
              buttons={
                <Button
                  variant="destructive"
                  Icon="Delete"
                  onClick={() =>
                    showToast(L(ctx, '已清除 4 份诊断截取文件', 'Deleted 4 capture files'))
                  }
                >
                  {L(ctx, '删除截取', 'Delete Captures')}
                </Button>
              }
            />
          </>
        );

      case 'howToPlay':
        return (
          <>
            <SettingsSectionHeader title={L(ctx, '游戏指南', 'How to Play')} />
            <TextField
              placeholder={L(ctx, '搜索主题（合成、红石、Realms...）', 'Search topics...')}
              placeholderIcon="Search"
              value={guideSearch}
              onChange={setGuideSearch}
              clearable
            />
            <Accordion
              label={L(ctx, '基础操作与移动', 'Controls & Movement')}
              defaultExpanded
            >
              <Typography type="body" variant="dimmer">
                {L(
                  ctx,
                  '使用 WASD 移动、空格跳跃、左键采集方块、右键放置或交互，按 E 打开物品栏与 2×2 随身合成格。',
                  'Use WASD to move, Space to jump, Left Click to mine, Right Click to place/use, and E to open inventory.',
                )}
              </Typography>
            </Accordion>
            <Accordion label={L(ctx, '制作、熔炼与附魔', 'Crafting, Smelting & Enchanting')}>
              <Typography type="body" variant="dimmer">
                {L(
                  ctx,
                  '将 4 块木板合成为工作台即可解锁 3×3 配方；使用熔炉冶炼矿石并借助附魔台和青金石强化工具装备。',
                  'Craft a Crafting Table from 4 planks to unlock 3x3 recipes; smelt ores in a Furnace and enchant gear with Lapis Lazuli.',
                )}
              </Typography>
            </Accordion>
            <Accordion label={L(ctx, '多人游戏与 Realms', 'Multiplayer & Realms')}>
              <Typography type="body" variant="dimmer">
                {L(
                  ctx,
                  '登录 Microsoft 账户后，可通过好友列表、队伍或 Realms 与 PC、主机及移动端玩家无缝跨平台联机。',
                  'Sign in with a Microsoft Account to play cross-platform with friends via Parties, Worlds, and Realms.',
                )}
              </Typography>
            </Accordion>
          </>
        );

      case 'preview':
        return (
          <>
            <SettingsSectionHeader title={L(ctx, '预览与实验特性', 'Preview & Experiments')} />
            <Banner role="notice" icon="Information">
              <Banner.Text>
                {L(
                  ctx,
                  '当前运行于 Bedrock 1.26.71 Ore UI 独立离线预览环境，所有设置更改均实时响应。',
                  'Running Bedrock 1.26.71 Ore UI standalone preview environment with live interactive state.',
                )}
              </Banner.Text>
            </Banner>
            <Switch
              title={L(ctx, '启用新版 Ore UI 设置中心', 'Enable New Ore UI Settings Hub')}
              value={enableNewSettingsUi}
              onChange={setEnableNewSettingsUi}
            />
            <Switch
              title={L(ctx, '发送预览诊断遥测', 'Share Preview Telemetry')}
              value={enableTelemetryPreview}
              onChange={setEnableTelemetryPreview}
            />
            <PanelWithAction
              title={L(ctx, '查看改造列表', 'View Tinkering List')}
              description={L(
                ctx,
                '显示实验性路由、特性开关与客户端覆盖清单。',
                'Display experimental route treatments and client overrides.',
              )}
              buttons={
                <Button variant="secondary" onClick={() => setActiveModal('tinkeringList')}>
                  {L(ctx, '打开列表', 'Open List')}
                </Button>
              }
            />
          </>
        );
    }
  };

  return (
    <SystemScreenFrame ctx={ctx}>
      <div className="ore-sys-settings-shell" data-testid="oreui-settings-screen">
        <NavigationBar
          role="neutral20"
          left={
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.2rem' }}>
              <BackButton
                onClick={() => {
                  playSound('random.click');
                  if (ctx.onNavigate) ctx.onNavigate('/play/all');
                }}
              />
              {ctx.narrow && <MenuButton onClick={toggleDrawer} />}
            </div>
          }
          center={
            <Typography type="header5A" role="neutral20">
              {ctx.narrow
                ? L(ctx, currentTabMeta.zh, currentTabMeta.en)
                : L(ctx, '设置', 'Settings')}
            </Typography>
          }
        />

        <div className="ore-sys-settings-body">
          <div className="ore-sys-panorama-bg" aria-hidden="true" />
          <div className="ore-sys-panorama-scrim" aria-hidden="true" />

          {!ctx.narrow && (
            <aside className="ore-sys-settings-sidebar" aria-label={L(ctx, '设置分类菜单', 'Settings navigation')}>
              {renderSidebarContent()}
            </aside>
          )}

          {ctx.narrow && drawerOpen && (
            <>
              <div
                className="ore-sys-settings-drawer-backdrop"
                onClick={toggleDrawer}
                aria-hidden="true"
              />
              <aside className="ore-sys-settings-drawer-panel" aria-label={L(ctx, '设置分类抽屉', 'Settings drawer')}>
                <div className="ore-sys-settings-tab-banner" style={{ borderLeft: 0, borderRight: 0, borderTop: 0 }}>
                  <Typography type="header5A">{L(ctx, '设置分类', 'Categories')}</Typography>
                  <Button variant="secondary" Icon="Cross" isElevated={false} onClick={toggleDrawer} />
                </div>
                {renderSidebarContent()}
              </aside>
            </>
          )}

          <main className="ore-sys-settings-content-col">
            <ScrollView
              inputMode={ctx.inputMode}
              alwaysShowScrollbar={ctx.inputMode !== 'touch'}
              style={{ flex: 1, minHeight: 0 }}
            >
              <div className={['ore-sys-settings-pane ore-sys-settings-pane--flush', ctx.narrow ? 'is-narrow' : ''].filter(Boolean).join(' ')}>
                {activeTab !== 'accessibility' && (
                  <div className="ore-sys-flush-header-block">
                    <div className="ore-sys-flush-page-title">
                      <Typography type="header5A">{L(ctx, currentTabMeta.zh, currentTabMeta.en)}</Typography>
                      <Typography type="bodySmall" variant="dimmer">
                        {L(ctx, currentTabMeta.descZh, currentTabMeta.descEn)}
                      </Typography>
                    </div>
                  </div>
                )}
                {renderTabContent()}
              </div>
            </ScrollView>
          </main>
        </div>

        {/* Official Side-Effect Modals (Zpe enum 0..2) */}
        <Modal
          contained
          open={activeModal === 'ttsError'}
          onOverlayClick={() => setActiveModal('none')}
        >
          <Modal.Header onClose={() => setActiveModal('none')}>
            {L(ctx, '不支持的语言', 'Unsupported Language')}
          </Modal.Header>
          <Modal.Content center>
            <Modal.Text center>
              {L(
                ctx,
                '文本转语音输出不支持所选语言。',
                'Text to speech output is not supported for the selected language.',
              )}
            </Modal.Text>
          </Modal.Content>
          <Modal.Buttons>
            <Button variant="primary" fullWidth onClick={() => setActiveModal('none')}>
              {L(ctx, '确定', 'OK')}
            </Button>
          </Modal.Buttons>
        </Modal>

        <Modal
          contained
          open={activeModal === 'fontLicense'}
          onOverlayClick={() => setActiveModal('none')}
        >
          <Modal.Header onClose={() => setActiveModal('none')}>
            {L(ctx, 'Minecraft - Noto Sans 字体证书', 'Minecraft - Noto Sans Font License')}
          </Modal.Header>
          <Modal.Content>
            <pre className="ore-sys-pre-license">{FONT_LICENSE_TEXT}</pre>
          </Modal.Content>
          <Modal.Buttons>
            <Button variant="secondary" fullWidth onClick={() => setActiveModal('none')}>
              {L(ctx, '关闭', 'Close')}
            </Button>
          </Modal.Buttons>
        </Modal>

        <Modal
          contained
          open={activeModal === 'tinkeringList'}
          onOverlayClick={() => setActiveModal('none')}
        >
          <Modal.Header onClose={() => setActiveModal('none')}>
            {L(ctx, '改造列表', 'Tinkering List')}
          </Modal.Header>
          <Modal.Content>
            <pre className="ore-sys-pre-license">{TINKERING_LIST_TEXT}</pre>
          </Modal.Content>
          <Modal.Buttons>
            <Button variant="secondary" fullWidth onClick={() => setActiveModal('none')}>
              {L(ctx, '关闭', 'Close')}
            </Button>
          </Modal.Buttons>
        </Modal>

        {toastMsg && <div className="ore-sys-toast-banner">{toastMsg}</div>}
      </div>
    </SystemScreenFrame>
  );
}

/* ==================== 2. SettingsGamma (oreui_settings_gamma) ==================== */

export function SettingsGammaScreen({
  ctx,
}: {
  readonly ctx: T2TemplateRenderContext;
}): React.ReactElement {
  const playSound = useSysSound();
  const { message: toastMsg, showToast } = useTransientToast();
  const [gammaPct, setGammaPct] = useState(50);

  // Exact Bedrock 1.26.71 opacity formula from Rfe -> xfe: 0.1 + 0.9 * clamp((v - min)/(max - min), 0, 1)
  const norm = Math.min(1, Math.max(0, gammaPct / 100));
  const primaryOpacity = Number((0.1 + 0.9 * norm).toFixed(3));
  const dimOpacity = Number(Math.max(0.04, primaryOpacity * 0.42).toFixed(3));
  const brightOpacity = Number(Math.min(1, primaryOpacity * 1.35 + 0.08).toFixed(3));

  const targets = [
    {
      id: 'dark',
      titleZh: '暗部目标（几乎不可见）',
      titleEn: 'Dark Target (Barely Visible)',
      opacity: dimOpacity,
      filter: `brightness(${(0.55 + norm * 0.65).toFixed(2)})`,
      isMain: false,
    },
    {
      id: 'standard',
      titleZh: '标准目标（清晰可见）',
      titleEn: 'Reference Target (Clearly Visible)',
      opacity: primaryOpacity,
      filter: `brightness(${(0.75 + norm * 0.85).toFixed(2)})`,
      isMain: true,
    },
    {
      id: 'bright',
      titleZh: '亮部目标（轮廓锐利）',
      titleEn: 'Bright Target (Crisp Detail)',
      opacity: brightOpacity,
      filter: `brightness(${(0.95 + norm * 0.95).toFixed(2)})`,
      isMain: false,
    },
  ];

  return (
    <SystemScreenFrame ctx={ctx}>
      <div className="ore-sys-gamma-backdrop">
        <div className="ore-sys-gamma-card">
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
            <Typography type="header4A">{L(ctx, '调整亮度', 'Adjust Brightness')}</Typography>
            <Tag role="neutral80" bordered>
              Gamma {gammaPct}%
            </Tag>
          </div>

          <div className="ore-sys-gamma-preview-stage">
            <div
              className={['ore-sys-gamma-targets', ctx.narrow ? 'is-narrow' : '']
                .filter(Boolean)
                .join(' ')}
            >
              {targets.map((target) => (
                <div
                  key={target.id}
                  className={[
                    'ore-sys-gamma-target-card',
                    target.isMain ? 'is-primary-target' : '',
                  ]
                    .filter(Boolean)
                    .join(' ')}
                >
                  <div
                    className="ore-sys-gamma-creeper-box"
                    data-testid={target.isMain ? 'gamma-creeper-preview-layer' : undefined}
                    style={{ opacity: target.opacity }}
                  >
                    <img
                      src={HBUI_ASSETS.creeperGamma}
                      alt="Creeper Gamma Target"
                      className="ore-sys-gamma-creeper-img"
                      style={{ filter: target.filter }}
                    />
                  </div>
                  <Typography type="captionShort" variant="dimmer" align="center">
                    {L(ctx, target.titleZh, target.titleEn)}
                  </Typography>
                </div>
              ))}
            </div>
          </div>

          <Slider
            title={L(ctx, '调整亮度', 'Adjust Brightness')}
            description={L(
              ctx,
              '使用滑块调整亮度，直到图像清晰可见。',
              'Use the slider to adjust brightness until the Creeper icon is clearly visible.',
            )}
            value={gammaPct}
            range={[0, 100]}
            step={1}
            unit="%"
            wrapperRole="neutral80"
            minValueText={L(ctx, '昏暗', 'Moody')}
            maxValueText={L(ctx, '明亮', 'Bright')}
            onChange={setGammaPct}
          />

          <div className="ore-sys-gamma-footer">
            <Button
              variant="secondary"
              data-testid="gamma-settings-reset-button"
              onClick={() => {
                playSound('random.click');
                setGammaPct(50);
                showToast(L(ctx, '亮度已重置为默认 50%', 'Brightness reset to 50%'));
              }}
            >
              {L(ctx, '重置', 'Reset')}
            </Button>
            <Button
              variant="primary"
              data-testid="gamma-settings-confirm-button"
              onClick={() => {
                playSound('random.click');
                showToast(L(ctx, `已保存亮度设置：${gammaPct}%`, `Saved brightness: ${gammaPct}%`));
                ctx.onNavigate?.('/oreui-settings/video');
              }}
            >
              {L(ctx, '确认', 'Confirm')}
            </Button>
          </div>
        </div>
        {toastMsg && <div className="ore-sys-toast-banner">{toastMsg}</div>}
      </div>
    </SystemScreenFrame>
  );
}
