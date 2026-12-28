import React, { useEffect, useRef, useState } from 'react';
import {
  BackButton,
  BaseTextField,
  Button,
  Checkbox,
  Divider,
  Dropdown,
  Icon,
  Image,
  MenuButton,
  OptionPanel,
  PanelWithAction,
  PlayerAvatar,
  ProfanityFilteredTextField,
  SemanticTokenProvider,
  Slider,
  Spacing,
  SquareIconButton,
  Switch,
  TextField,
  Toggles,
  Typography,
  VanillaScreenLayout,
} from '../../components/menus_core';
import {
  Banner,
  Card,
  DetailedCard,
  Drawer,
  EmptyStateMessage,
  HardcoreBorder,
  HardcoreHeart,
  InputLegend,
  Modal,
  NavigationBar,
  Pagination,
  ScrollView,
  SectionHeader,
  SemanticListItem,
  SideMenu,
  SpecializedModals,
  TabBar,
  Tag,
  type TabBarItem,
} from '../../components/menus_containers';
import {
  ASSETS,
  RedirectRouteTemplate,
  SEED_TEMPLATES,
  TemplateViewport,
  WORLD_SCREENSHOTS,
  makeL,
  useTemplateSound,
  type TemplateCommonProps,
} from './shared';

/* ==================== Shared World Config Editor (Create / Edit / Edit Realm) ==================== */

type WorldConfigMode = 'create' | 'edit' | 'realm';

type WorldConfigTabId =
  | 'general'
  | 'advanced'
  | 'multiplayer'
  | 'cheats'
  | 'resource-packs'
  | 'behavior-packs'
  | 'experimental'
  | 'debug'
  | 'dev-options';

function normalizeWorldTab(raw: string | undefined, mode: WorldConfigMode): WorldConfigTabId {
  switch (raw) {
    case 'advanced':
    case 'multiplayer':
    case 'cheats':
    case 'resource-packs':
    case 'behavior-packs':
    case 'experimental':
      return raw;
    case 'experiments':
      return 'experimental';
    case 'debug':
      return mode === 'realm' ? 'dev-options' : 'debug';
    case 'dev-options':
      return mode === 'realm' ? 'dev-options' : 'debug';
    case 'general':
    default:
      return 'general';
  }
}

interface MockPackItem {
  readonly id: string;
  readonly nameZh: string;
  readonly nameEn: string;
  readonly author: string;
  readonly size: string;
  readonly active: boolean;
}

const INITIAL_RESOURCE_PACKS: readonly MockPackItem[] = [
  {
    id: 'rp-1',
    nameZh: 'Minecraft 原版纹理包',
    nameEn: 'Minecraft Vanilla Textures',
    author: 'Mojang Studios',
    size: '14.2 MB',
    active: true,
  },
  {
    id: 'rp-2',
    nameZh: 'Actions & Stuff 动画增强包',
    nameEn: 'Actions & Stuff 1.4',
    author: 'Oreville Studios',
    size: '18.4 MB',
    active: false,
  },
  {
    id: 'rp-3',
    nameZh: '经典复古像素材质',
    nameEn: 'Classic Programmer Art',
    author: 'Mojang Studios',
    size: '9.8 MB',
    active: false,
  },
];

const INITIAL_BEHAVIOR_PACKS: readonly MockPackItem[] = [
  {
    id: 'bp-1',
    nameZh: '红石工程辅助脚本 v2.1',
    nameEn: 'Redstone Lab Utilities v2.1',
    author: 'SteveBuilder',
    size: '1.2 MB',
    active: true,
  },
  {
    id: 'bp-2',
    nameZh: '自定义生物群系扩展示例',
    nameEn: 'Custom Biomes Pack',
    author: 'BlockWorks',
    size: '3.6 MB',
    active: false,
  },
];

interface WorldConfigEditorProps extends TemplateCommonProps {
  readonly mode: WorldConfigMode;
  readonly worldId?: string;
}

function WorldConfigEditor({
  mode,
  worldId = 'world-1',
  activeTab,
  mockPreset = 'default',
  inputMode = 'mouse',
  narrow = false,
  locale = 'zh_CN',
  onNavigate,
}: WorldConfigEditorProps): React.ReactElement {
  const L = makeL(locale);
  const playSound = useTemplateSound();
  const isNarrow = narrow || mockPreset === 'narrow';
  const isError = mockPreset === 'error';
  const isRealm = mode === 'realm';
  const isEdit = mode === 'edit';

  const [tab, setTab] = useState<WorldConfigTabId>(() => normalizeWorldTab(activeTab, mode));
  const [narrowDrawerOpen, setNarrowDrawerOpen] = useState(false);
  const [socialOpen, setSocialOpen] = useState(false);
  const layoutRef = useRef<HTMLDivElement>(null);
  const [compactSplit, setCompactSplit] = useState(false);

  useEffect(() => {
    const el = layoutRef.current;
    if (!el) return;
    const measure = (): void => {
      if (el.clientWidth > 0) setCompactSplit(el.clientWidth < 680);
    };
    measure();
    if (typeof ResizeObserver !== 'undefined') {
      const ro = new ResizeObserver(measure);
      ro.observe(el);
      return () => ro.disconnect();
    }
    window.addEventListener('resize', measure);
    return () => window.removeEventListener('resize', measure);
  }, []);

  // General state
  const [worldName, setWorldName] = useState(
    isRealm
      ? L('星辉筑梦领域 · 翡翠主城', 'Starlight Builders · Emerald Citadel')
      : L('翡翠山谷 · 生存冒险', 'Emerald Valley · Survival'),
  );
  const [gameMode, setGameMode] = useState<'survival' | 'creative' | 'adventure'>('survival');
  const [difficulty, setDifficulty] = useState<'peaceful' | 'easy' | 'normal' | 'hard'>('normal');
  const [hardcore, setHardcore] = useState(false);
  const [hardcoreModalOpen, setHardcoreModalOpen] = useState(false);
  const [achievementsModalOpen, setAchievementsModalOpen] = useState(false);
  const [deleteModalOpen, setDeleteModalOpen] = useState(false);
  const [realmClosedBanner, setRealmClosedBanner] = useState(isRealm && isError);

  // Advanced state
  const [seed, setSeed] = useState(isEdit ? '169425801' : '');
  const [flatWorld, setFlatWorld] = useState(false);
  const [flatPreset, setFlatPreset] = useState('classic');
  const [startingMap, setStartingMap] = useState(true);
  const [bonusChest, setBonusChest] = useState(false);
  const [showCoordinates, setShowCoordinates] = useState(true);
  const [showDaysPlayed, setShowDaysPlayed] = useState(true);
  const [immediateRespawn, setImmediateRespawn] = useState(false);
  const [fireSpreads, setFireSpreads] = useState(true);
  const [tntExplodes, setTntExplodes] = useState(true);
  const [simDistance, setSimDistance] = useState(6);
  const [sleepPct, setSleepPct] = useState(100);

  // Multiplayer state
  const [multiplayerOn, setMultiplayerOn] = useState(true);
  const [msaSetting, setMsaSetting] = useState('friends-of-friends');
  const [lanVisible, setLanVisible] = useState(true);
  const [defaultPerm, setDefaultPerm] = useState('member');

  // Cheats state
  const [cheatsEnabled, setCheatsEnabled] = useState(false);
  const [daylightMode, setDaylightMode] = useState<'normal' | 'always-day' | 'lock-time'>('normal');
  const [keepInventory, setKeepInventory] = useState(false);
  const [mobSpawning, setMobSpawning] = useState(true);
  const [mobGriefing, setMobGriefing] = useState(true);
  const [weatherCycle, setWeatherCycle] = useState(true);
  const [commandBlocks, setCommandBlocks] = useState(true);
  const [tickSpeed, setTickSpeed] = useState('1');

  // Packs state
  const [packsSubTab, setPacksSubTab] = useState<'active' | 'available'>('active');
  const [requirePacks, setRequirePacks] = useState(false);
  const [resourcePacks, setResourcePacks] = useState<readonly MockPackItem[]>(INITIAL_RESOURCE_PACKS);
  const [behaviorPacks, setBehaviorPacks] = useState<readonly MockPackItem[]>(INITIAL_BEHAVIOR_PACKS);

  // Experimental state
  const [expBetaApis, setExpBetaApis] = useState(false);
  const [expCreator, setExpCreator] = useState(false);
  const [expVillager, setExpVillager] = useState(false);
  const [expBiomes, setExpBiomes] = useState(false);
  const [expRenderDragon, setExpRenderDragon] = useState(false);

  // Debug / Dev state
  const [devEditorMode, setDevEditorMode] = useState(false);
  const [devContentLog, setDevContentLog] = useState(true);
  const [devScriptProfiler, setDevScriptProfiler] = useState(false);

  useEffect(() => {
    if (activeTab) {
      setTab(normalizeWorldTab(activeTab, mode));
    }
  }, [activeTab, mode]);

  const achievementsDisabled =
    gameMode === 'creative' ||
    cheatsEnabled ||
    expBetaApis ||
    expCreator ||
    expVillager ||
    expBiomes;

  const sideItems: readonly { id: WorldConfigTabId; label: string; iconSrc: string }[] = [
    { id: 'general', label: L('通用', 'General'), iconSrc: ASSETS.worldGeneralIcon },
    { id: 'advanced', label: L('高级', 'Advanced'), iconSrc: ASSETS.worldAdvancedIcon },
    { id: 'multiplayer', label: L('多人游戏', 'Multiplayer'), iconSrc: ASSETS.worldMultiplayerIcon },
    { id: 'cheats', label: L('无敌模式', 'Cheats'), iconSrc: ASSETS.worldCheatsIcon },
    { id: 'resource-packs', label: L('资源包', 'Resource Packs'), iconSrc: ASSETS.worldResourcePacksIcon },
    { id: 'behavior-packs', label: L('行为包', 'Behavior Packs'), iconSrc: ASSETS.worldBehaviorPacksIcon },
    { id: 'experimental', label: L('实验', 'Experiments'), iconSrc: ASSETS.worldExperimentalIcon },
    {
      id: isRealm ? 'dev-options' : 'debug',
      label: isRealm ? L('开发者选项', 'Dev Options') : L('调试', 'Debug'),
      iconSrc: ASSETS.worldDebugIcon,
    },
  ];

  const handleHardcoreToggle = (next: boolean): void => {
    if (next) {
      playSound('ui.hardcore_toggle_press');
      setHardcoreModalOpen(true);
    } else {
      playSound('ui.hardcore_disable');
      setHardcore(false);
    }
  };

  const togglePack = (kind: 'resource' | 'behavior', packId: string): void => {
    playSound('random.click');
    const updater = (list: readonly MockPackItem[]) =>
      list.map((p) => (p.id === packId ? { ...p, active: !p.active } : p));
    if (kind === 'resource') setResourcePacks(updater);
    else setBehaviorPacks(updater);
  };

  const movePackUp = (kind: 'resource' | 'behavior', packId: string): void => {
    const reorder = (list: readonly MockPackItem[]) => {
      const idx = list.findIndex((p) => p.id === packId);
      if (idx <= 0) return list;
      const copy = [...list];
      const [item] = copy.splice(idx, 1);
      copy.splice(idx - 1, 0, item);
      return copy;
    };
    if (kind === 'resource') setResourcePacks(reorder);
    else setBehaviorPacks(reorder);
  };

  const railContent = (
    <div className="ore-t2-world-rail" style={isNarrow ? { width: '100%', flex: 1 } : undefined}>
      <ScrollView inputMode={inputMode} alwaysShowScrollbar={inputMode !== 'touch'} style={{ flex: 1, minHeight: 0 }}>
        <div className="ore-t2-world-rail-header">
          <div className="ore-t2-world-thumb-box">
            <img
              src={isRealm ? ASSETS.realmsDefaultImg : isEdit ? ASSETS.worldThumbLighthouse : ASSETS.presetClassicFlat}
              alt={worldName}
              className="ore-t2-world-thumb-img"
            />
            {hardcore && <HardcoreBorder />}
            {(isEdit || isRealm) && (
              <div className="ore-t2-world-thumb-edit">
                <SquareIconButton
                  icon="EditImage"
                  variant="secondary"
                  data-testid="edit-thumbnail-button"
                  narrationText={L('更改世界缩略图', 'Edit World Thumbnail')}
                  onClick={() => onNavigate?.(`/edit-world-thumbnail/${worldId}`)}
                />
              </div>
            )}
          </div>

          {isRealm ? (
            <Button
              variant="primary"
              fullWidth
              data-testid="play-realm-button"
              onClick={() => {
                playSound('random.click');
                onNavigate?.('/play/realms');
              }}
            >
              {L('游戏', 'Play Realm')}
            </Button>
          ) : (
            <Button
              variant="primary"
              fullWidth
              data-testid={isEdit ? 'edit-world' : 'create-world'}
              onClick={() => {
                playSound('random.click');
                onNavigate?.('/play/all');
              }}
            >
              {isEdit ? L('游戏', 'Play') : L('创造', 'Create')}
            </Button>
          )}

          {!isRealm && (
            <SemanticTokenProvider collection="realms">
              <Button
                variant="primary"
                fullWidth
                linebreak
                data-testid="create-world-on-realm"
                onClick={() => {
                  playSound('random.click');
                  onNavigate?.('/edit-realm-world/realm-1/general');
                }}
              >
                {isEdit
                  ? L('在 Realms 上开始游戏', 'Play on Realms')
                  : L('在 Realms 上创建', 'Create on Realms')}
              </Button>
            </SemanticTokenProvider>
          )}

          {achievementsDisabled && (
            <button
              type="button"
              className="ore-t2-achievements-pill"
              data-testid="achievements-disabled"
              onClick={() => {
                playSound('random.click');
                setAchievementsModalOpen(true);
              }}
            >
              <span className="ore-t2-row" style={{ gap: '0.5rem' }}>
                <Icon name="Achievements" color="#ff8080" width="1.6rem" height="1.6rem" />
                <span>{L('禁用成就', 'Achievements Disabled')}</span>
              </span>
              <Icon name="Information" color="#ffe866" width="1.4rem" height="1.4rem" />
            </button>
          )}
        </div>

        <div className="ore-t2-world-rail-nav" role="menu">
          {sideItems.map((item) => {
            const isSelected = tab === item.id;
            return (
              <button
                key={item.id}
                type="button"
                role="menuitem"
                aria-current={isSelected ? 'page' : undefined}
                data-testid={`world-tab-${item.id}`}
                className={['ore-t2-world-rail-item', isSelected ? 'is-selected' : '']
                  .filter(Boolean)
                  .join(' ')}
                onClick={() => {
                  playSound('random.click');
                  setTab(item.id);
                  setNarrowDrawerOpen(false);
                }}
              >
                <img src={item.iconSrc} alt="" className="ore-t2-pixel-icon-24" />
                <span className="ore-t2-world-rail-label">{item.label}</span>
              </button>
            );
          })}
        </div>

        {!achievementsDisabled && (
          <div style={{ padding: '1rem 1.2rem' }}>
            <button
              type="button"
              className="ore-t2-achievements-pill"
              style={{ width: '100%' }}
              data-testid="achievements-disabled"
              onClick={() => {
                playSound('random.click');
                setAchievementsModalOpen(true);
              }}
            >
              <span className="ore-t2-row" style={{ gap: '0.5rem' }}>
                <Icon name="Achievements" color="#ffe866" width="1.6rem" height="1.6rem" />
                <span>{L('成就已启用', 'Achievements Enabled')}</span>
              </span>
              <Icon name="Information" color="#ffe866" width="1.4rem" height="1.4rem" />
            </button>
          </div>
        )}
      </ScrollView>
    </div>
  );

  const screenTitle = isRealm
    ? L('编辑 Realm 世界', 'Edit Realm World')
    : isEdit
      ? L('编辑世界', 'Edit World')
      : L('创建新世界', 'Create New World');

  const activeTabMeta = sideItems.find((i) => i.id === tab) ?? sideItems[0];

  const renderPackTab = (kind: 'resource' | 'behavior') => {
    const list = kind === 'resource' ? resourcePacks : behaviorPacks;
    const filtered = list.filter((p) => (packsSubTab === 'active' ? p.active : !p.active));
    const subTabs: readonly TabBarItem[] = [
      {
        value: 'active',
        label: L(`已启用 (${list.filter((p) => p.active).length})`, `Active (${list.filter((p) => p.active).length})`),
      },
      {
        value: 'available',
        label: L(`可用 (${list.filter((p) => !p.active).length})`, `Available (${list.filter((p) => !p.active).length})`),
      },
    ];

    return (
      <>
        <SectionHeader
          title={kind === 'resource' ? L('资源包', 'Resource Packs') : L('行为包', 'Behavior Packs')}
          description={
            kind === 'resource'
              ? L('自定义方块材质、模型与界面主题，可拖拽排序优先级。', 'Customize textures, models, and UI packs. Drag to reorder priority.')
              : L('添加自定义实体、脚本逻辑与游戏规则扩展（会禁用成就）。', 'Add custom entities, scripts, and gameplay behaviors (disables achievements).')
          }
        />

        {kind === 'resource' && (
          <Switch
            title={L('要求玩家下载并接受资源包才能加入', 'Require players to accept resource packs to join')}
            value={requirePacks}
            onChange={setRequirePacks}
          />
        )}

        <TabBar
          tabs={subTabs}
          value={packsSubTab}
          inputMode={inputMode}
          onChange={(v) => setPacksSubTab(v as 'active' | 'available')}
        />

        {filtered.length === 0 ? (
          <EmptyStateMessage
            title={L('此分组暂无包', 'No Packs Here')}
            text={L('切换上方页签查看已启用或可用扩展包。', 'Switch tabs above to inspect active or available packs.')}
            imgSrc={ASSETS.noWorldHereArt}
          />
        ) : (
          <div className="ore-t2-col" style={{ gap: '0.8rem' }}>
            {filtered.map((pack) => (
              <SemanticListItem key={pack.id} role="neutral80">
                {packsSubTab === 'active' && (
                  <SemanticListItem.DragHandle onMoveUp={() => movePackUp(kind, pack.id)} />
                )}
                <SemanticListItem.Cell>
                  <Image
                    src={ASSETS.texturePackIcon}
                    width="3.6rem"
                    height="3.6rem"
                    imageRendering="pixelated"
                  />
                </SemanticListItem.Cell>
                <SemanticListItem.Main>
                  <Typography type="body">{L(pack.nameZh, pack.nameEn)}</Typography>
                  <Typography type="captionShort" variant="dimmer">
                    {pack.author} · {pack.size}
                  </Typography>
                </SemanticListItem.Main>
                <SemanticListItem.Cell>
                  <Button
                    variant={pack.active ? 'secondary' : 'primary'}
                    onClick={() => togglePack(kind, pack.id)}
                  >
                    {pack.active ? L('停用', 'Deactivate') : L('激活', 'Activate')}
                  </Button>
                </SemanticListItem.Cell>
              </SemanticListItem>
            ))}
          </div>
        )}
      </>
    );
  };

  return (
    <TemplateViewport
      inputMode={inputMode}
      narrow={isNarrow}
      mockPreset={mockPreset}
      collection={isRealm ? 'realms' : 'vanilla'}
    >
      <NavigationBar
        role="neutral20"
        left={
          <div className="ore-t2-row" style={{ gap: '0.2rem' }}>
            <BackButton
              onClick={() => {
                playSound('random.click');
                onNavigate?.(isRealm ? '/play/realms' : '/play/all');
              }}
            />
            {isNarrow && (
              <MenuButton
                narrationText={L('展开菜单', 'Open Menu')}
                onClick={() => {
                  playSound('ui.drawer_open');
                  setNarrowDrawerOpen(true);
                }}
              />
            )}
          </div>
        }
        center={
          <Typography type="header5A" align="center" role="neutral20">
            {screenTitle}
          </Typography>
        }
        right={
          <button
            type="button"
            className="ore-t2-topbar-social-btn"
            data-testid="world-form-social-button"
            onClick={() => {
              playSound(socialOpen ? 'ui.drawer_close' : 'ui.drawer_open');
              setSocialOpen((v) => !v);
            }}
          >
            <Icon name="Friends" color="#1e1e1f" width="2rem" height="2rem" />
            <span>{L('社交 (2)', 'Social (2)')}</span>
          </button>
        }
      />

      {isNarrow && (
        <div className="ore-t2-narrow-rail-bar">
          <div className="ore-t2-row" style={{ gap: '0.8rem' }}>
            <img src={activeTabMeta.iconSrc} alt="" className="ore-t2-pixel-icon-20" />
            <Typography type="body">{activeTabMeta.label}</Typography>
          </div>
          <Button
            variant="secondary"
            Icon="Menu"
            onClick={() => {
              playSound('ui.drawer_open');
              setNarrowDrawerOpen(true);
            }}
          >
            {L('切换分类', 'Sections')}
          </Button>
        </div>
      )}

      <div
        ref={layoutRef}
        className={['ore-t2-world-editor-layout', compactSplit && !isNarrow ? 'is-compact-split' : '']
          .filter(Boolean)
          .join(' ')}
      >
        <div className="ore-t2-panorama-bg" aria-hidden="true" />
        <div className="ore-t2-world-panorama-scrim" aria-hidden="true" />

        {!isNarrow && railContent}

        <div className="ore-t2-world-main">
          <ScrollView inputMode={inputMode} alwaysShowScrollbar={inputMode !== 'touch'} style={{ flex: 1, height: '100%' }}>
            <div className="ore-t2-world-form-stack ore-t2-world-form-stack--flush">
              {realmClosedBanner && (
                <Banner role="destructive" icon="Warning" disableSpacingTop>
                  <div className="ore-t2-row" style={{ justifyContent: 'space-between', width: '100%', gap: '1rem', flexWrap: 'wrap' }}>
                    <span>
                      {L('此 Realm 已暂停或订阅已到期，玩家当前无法加入。', 'This Realm is closed or expired. Players cannot join.')}
                    </span>
                    <Button
                      variant="primary"
                      data-testid="reopen-realm-button"
                      onClick={() => {
                        playSound('random.click');
                        setRealmClosedBanner(false);
                      }}
                    >
                      {L('重新开启 Realm', 'Reopen Realm')}
                    </Button>
                  </div>
                </Banner>
              )}

              {isError && !isRealm && (
                <Banner role="destructive" icon="Warning" disableSpacingTop>
                  {L('保存世界配置时发生存储空间不足或权限错误，请重试。', 'Unable to save world settings due to a storage error.')}
                </Banner>
              )}

              {/* TAB: General */}
              {tab === 'general' && (
                <>
                  <ProfanityFilteredTextField
                    label={L('世界名称', 'World Name')}
                    value={worldName}
                    onChange={setWorldName}
                    role="neutral90"
                    clearable
                  />

                  <Toggles
                    title={L('游戏模式', 'Game Mode')}
                    narrow={isNarrow}
                    value={gameMode}
                    onChange={(v) => {
                      setGameMode(v);
                      if (v !== 'survival' && hardcore) setHardcore(false);
                    }}
                    options={[
                      {
                        value: 'survival',
                        label: L('生存', 'Survival'),
                        description: L('探索自己建造、收集、制作的神秘世界，与怪物战斗。', 'Explore a mysterious world you build, gather, craft, and fight monsters.'),
                      },
                      {
                        value: 'creative',
                        label: L('创造', 'Creative'),
                        description: L('无限资源、自由飞行与瞬间破坏方块（将禁用成就）。', 'Unlimited resources, free flight, and instant building.'),
                      },
                      ...(isEdit || isRealm
                        ? [
                            {
                              value: 'adventure' as const,
                              label: L('冒险', 'Adventure'),
                              description: L('玩家无法徒手破坏或放置方块，适合自定义地图体验。', 'Restricted block breaking for curated adventure maps.'),
                            },
                          ]
                        : []),
                    ]}
                  />

                  <Toggles
                    title={L('难度', 'Difficulty')}
                    narrow={isNarrow}
                    disabled={hardcore}
                    value={hardcore ? 'hard' : difficulty}
                    onChange={(v) => setDifficulty(v as 'peaceful' | 'easy' | 'normal' | 'hard')}
                    options={[
                      {
                        value: 'peaceful',
                        label: L('和平', 'Peaceful'),
                        description: L('无敌对生物生成，生命值自动恢复。', 'No hostile mobs; health regenerates automatically.'),
                      },
                      {
                        value: 'easy',
                        label: L('简单', 'Easy'),
                        description: L('怪物伤害较低，饥饿不会致死。', 'Hostile mobs deal reduced damage.'),
                      },
                      {
                        value: 'normal',
                        label: L('一般', 'Normal'),
                        description: L('会生成敌对生物，造成正常伤害。饥饿条会消耗，且生命值降低至半颗心。', 'Hostile mobs spawn and deal normal damage. Hunger depletes down to half a heart.'),
                      },
                      {
                        value: 'hard',
                        label: L('困难', 'Hard'),
                        description: L('怪物更强、僵尸可破门，极限模式强制锁定此难度。', 'Stronger mobs; locked to Hard in Hardcore mode.'),
                      },
                    ]}
                  />

                  <Switch
                    data-testid="hardcore-mode-toggle"
                    title={L('极限', 'Hardcore')}
                    description={L(
                      '如果死了，就不能重生。祝你好运！你会需要它。',
                      'If you die, you cannot respawn. Good luck! You will need it.',
                    )}
                    imgSrc={ASSETS.hardcoreHeart}
                    value={hardcore}
                    disabled={gameMode !== 'survival'}
                    onChange={handleHardcoreToggle}
                  />

                  {(isEdit || isRealm) && (
                    <>
                      <Spacing size={2} />
                      <SectionHeader
                        title={isRealm ? L('领域世界管理', 'Realm World Management') : L('文件管理', 'File Management')}
                      />

                      {isRealm ? (
                        <>
                          <PanelWithAction
                            title={L('下载最新备份', 'Download Latest World')}
                            description={L('将当前 Realm 槽位世界保存至本地设备。', 'Save a local copy of this Realm slot to your device.')}
                            buttons={
                              <Button variant="secondary" Icon="Download" onClick={() => playSound('random.click')}>
                                {L('下载世界', 'Download World')}
                              </Button>
                            }
                          />
                          <PanelWithAction
                            title={L('重置 Realm 世界', 'Reset Realm World')}
                            description={L('清空当前槽位并用全新世界或模板替换。', 'Clear this slot and start fresh with a new world or template.')}
                            buttons={
                              <Button
                                variant="destructive"
                                Icon="Delete"
                                onClick={() => setDeleteModalOpen(true)}
                              >
                                {L('重置世界', 'Reset World')}
                              </Button>
                            }
                          />
                        </>
                      ) : (
                        <OptionPanel>
                          <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem', width: '100%' }}>
                            <div style={{ display: 'grid', gridTemplateColumns: isNarrow ? '1fr' : 'repeat(2, minmax(0, 1fr))', gap: '1rem', width: '100%' }}>
                              <Button
                                variant="secondary"
                                fullWidth
                                onClick={() => playSound('random.click')}
                              >
                                {L('复制世界', 'Copy World')}
                              </Button>
                              <Button
                                variant="destructive"
                                fullWidth
                                onClick={() => {
                                  playSound('random.click');
                                  setDeleteModalOpen(true);
                                }}
                              >
                                {L('删除世界', 'Delete World')}
                              </Button>
                            </div>
                            <Button
                              variant="secondary"
                              fullWidth
                              data-testid="general-export-world-button"
                              onClick={() => onNavigate?.(`/export-world/${worldId}/regular`)}
                            >
                              {L('导出世界', 'Export World')}
                            </Button>
                            <Typography type="captionShort" variant="dimmer">
                              {L('大小：48.6 MB - 上次保存时间：-', 'Size: 48.6 MB - Last saved: -')}
                            </Typography>
                          </div>
                        </OptionPanel>
                      )}
                    </>
                  )}
                </>
              )}

              {/* TAB: Advanced */}
              {tab === 'advanced' && (
                <>
                  <SectionHeader title={L('高级世界选项', 'Advanced World Options')} />
                  <TextField.WithButton
                    label={L('世界种子', 'World Seed')}
                    placeholder={L('留空则随机生成地形', 'Leave blank for random terrain')}
                    value={seed}
                    onChange={setSeed}
                    buttonText={L('模板', 'Templates')}
                    buttonOnClick={() => onNavigate?.('/create-new-world/seed-templates')}
                  />
                  <Switch
                    title={L('超平坦世界', 'Flat World')}
                    description={L('生成完全平坦的地形，非常适合红石实验与创意建筑。', 'Generate flat terrain ideal for redstone and creative builds.')}
                    value={flatWorld}
                    onChange={setFlatWorld}
                  />
                  {flatWorld && (
                    <Dropdown
                      title={L('超平坦预设', 'Flat World Preset')}
                      value={flatPreset}
                      onChange={setFlatPreset}
                      options={[
                        { value: 'classic', label: L('经典超平坦', 'Classic Flat') },
                        { value: 'redstone', label: L('红石就绪', 'Redstone Ready') },
                        { value: 'overworld', label: L('主世界平地', 'Overworld') },
                        { value: 'void', label: L('虚空世界', 'The Void') },
                      ]}
                    />
                  )}
                  <Switch title={L('起始地图', 'Starting Map')} value={startingMap} onChange={setStartingMap} />
                  <Switch title={L('奖励箱', 'Bonus Chest')} value={bonusChest} onChange={setBonusChest} />
                  <Switch title={L('显示坐标', 'Show Coordinates')} value={showCoordinates} onChange={setShowCoordinates} />
                  <Switch title={L('显示游玩天数', 'Show Days Played')} value={showDaysPlayed} onChange={setShowDaysPlayed} />
                  <Switch title={L('立即重生', 'Immediate Respawn')} value={immediateRespawn} onChange={setImmediateRespawn} />
                  <Switch title={L('火焰蔓延', 'Fire Spreads')} value={fireSpreads} onChange={setFireSpreads} />
                  <Switch title={L('TNT 爆炸', 'TNT Explodes')} value={tntExplodes} onChange={setTntExplodes} />
                  <Slider
                    title={L('模拟距离', 'Simulation Distance')}
                    range={[4, 12]}
                    step={2}
                    showSteps
                    unit={L(' 区块', ' chunks')}
                    value={simDistance}
                    onChange={setSimDistance}
                  />
                  <Slider
                    title={L('玩家入睡跳过夜晚比例', 'Players Sleeping Percentage')}
                    range={[0, 100]}
                    step={10}
                    unit="%"
                    value={sleepPct}
                    onChange={setSleepPct}
                  />
                </>
              )}

              {/* TAB: Multiplayer */}
              {tab === 'multiplayer' && (
                <>
                  <SectionHeader title={L('多人游戏设置', 'Multiplayer Settings')} />
                  <Switch
                    data-testid="multiplayer-state-switch"
                    title={L('多人游戏', 'Multiplayer Game')}
                    description={L('允许好友或局域网内的玩家加入你的当前世界。', 'Allow friends or LAN players to join this world.')}
                    value={multiplayerOn}
                    onChange={setMultiplayerOn}
                  />
                  <Dropdown
                    title={L('Microsoft 账户联机范围', 'Microsoft Account Settings')}
                    disabled={!multiplayerOn}
                    value={msaSetting}
                    onChange={setMsaSetting}
                    options={[
                      { value: 'invite-only', label: L('仅受邀玩家', 'Invite Only') },
                      { value: 'friends-only', label: L('仅好友', 'Friends Only') },
                      { value: 'friends-of-friends', label: L('好友的好友', 'Friends of Friends') },
                    ]}
                  />
                  <Switch
                    title={L('向局域网玩家可见', 'Visible to LAN Players')}
                    disabled={!multiplayerOn}
                    value={lanVisible}
                    onChange={setLanVisible}
                  />
                  <Dropdown
                    title={L('从邀请加入时的玩家默认权限', 'Default Player Permission')}
                    disabled={!multiplayerOn}
                    value={defaultPerm}
                    onChange={setDefaultPerm}
                    options={[
                      { value: 'visitor', label: L('访客', 'Visitor'), Icon: 'PermissionVisitor' },
                      { value: 'member', label: L('成员', 'Member'), Icon: 'PermissionMemberIcon' },
                      { value: 'operator', label: L('操作员', 'Operator'), Icon: 'PermissionOperator' },
                    ]}
                  />
                </>
              )}

              {/* TAB: Cheats */}
              {tab === 'cheats' && (
                <>
                  <Switch
                    title={L('无敌模式', 'Cheats')}
                    description={L('使用作弊设置自定义游戏', 'Customize your game with cheat settings')}
                    disabled={hardcore}
                    value={cheatsEnabled}
                    onChange={setCheatsEnabled}
                  />
                  {cheatsEnabled && (
                    <div className="ore-t2-world-banner-wrap">
                      <Banner role="notice" icon="Warning" disableSpacingTop>
                        {L(
                          '开启作弊将永久禁用此世界的 Xbox 成就获取。',
                          'Enabling cheats will permanently disable Xbox Achievements for this world.',
                        )}
                      </Banner>
                    </div>
                  )}
                  <div className="ore-t2-flush-section-header">
                    <Typography type="body" variant="dimmer">
                      {L('作弊设置', 'Cheat Settings')}
                    </Typography>
                  </div>
                  <Toggles
                    title={L('日照时长', 'Daylight Cycle')}
                    lockToToggles={!isNarrow}
                    narrow={isNarrow}
                    disabled={!cheatsEnabled}
                    value={daylightMode}
                    onChange={(v) => setDaylightMode(v as 'normal' | 'always-day' | 'lock-time')}
                    options={[
                      {
                        value: 'normal',
                        label: L('普通', 'Normal'),
                        description: L('游戏内以正常时间流逝，从白天到晚上', 'Time passes normally in-game from day to night'),
                      },
                      {
                        value: 'always-day',
                        label: L('终为白日', 'Always Day'),
                        description: L('世界时间永久保持在白昼，太阳不会落下', 'Keep the world permanently in daylight'),
                      },
                      {
                        value: 'lock-time',
                        label: L('锁定时间', 'Lock Time'),
                        description: L('冻结当前世界时间与太阳位置', 'Freeze the current time of day'),
                      },
                    ]}
                  />
                  <Switch
                    title={L('保留物品栏', 'Keep Inventory')}
                    description={L('在您死后保留物品栏内的所有物品', 'Keep all items in your inventory after death')}
                    disabled={!cheatsEnabled}
                    value={keepInventory}
                    onChange={setKeepInventory}
                  />
                  <Switch
                    title={L('生物生成', 'Mob Spawning')}
                    description={L('生物自然生成', 'Mobs spawn naturally')}
                    disabled={!cheatsEnabled}
                    value={mobSpawning}
                    onChange={setMobSpawning}
                  />
                  <Switch
                    title={L('生物破坏', 'Mob Griefing')}
                    description={L('生物可以移动并摧毁您的世界中的方块', 'Mobs can move and destroy blocks in your world')}
                    disabled={!cheatsEnabled}
                    value={mobGriefing}
                    onChange={setMobGriefing}
                  />
                  <Switch
                    title={L('天气更替', 'Weather Cycle')}
                    description={L('开启自然降雨与雷暴天气变化', 'Allow rain and thunderstorms to occur naturally')}
                    disabled={!cheatsEnabled}
                    value={weatherCycle}
                    onChange={setWeatherCycle}
                  />
                  <Switch
                    title={L('启用命令方块', 'Command Blocks Enabled')}
                    description={L('允许世界中的命令方块执行指令', 'Allow command blocks to run commands')}
                    disabled={!cheatsEnabled}
                    value={commandBlocks}
                    onChange={setCommandBlocks}
                  />
                  <TextField
                    label={L('随机刻速度', 'Random Tick Speed')}
                    disabled={!cheatsEnabled}
                    isNumber
                    value={tickSpeed}
                    onChange={setTickSpeed}
                  />
                </>
              )}

              {/* TAB: Resource Packs */}
              {tab === 'resource-packs' && renderPackTab('resource')}

              {/* TAB: Behavior Packs */}
              {tab === 'behavior-packs' && renderPackTab('behavior')}

              {/* TAB: Experimental */}
              {tab === 'experimental' && (
                <>
                  <SectionHeader title={L('实验性玩法开关', 'Experimental Features')} />
                  <Banner role="notice" icon="Warning" disableSpacingTop>
                    {L(
                      '实验性功能仍在开发中，开启后可能影响存档稳定性且无法在此世界中关闭。',
                      'Experimental features are in development and cannot be turned off once enabled.',
                    )}
                  </Banner>
                  <Switch title={L('测试版 API (Beta APIs)', 'Beta APIs')} value={expBetaApis} onChange={setExpBetaApis} />
                  <Switch title={L('即将推出的创作者功能', 'Upcoming Creator Features')} value={expCreator} onChange={setExpCreator} />
                  <Switch title={L('村民交易再平衡', 'Villager Trade Rebalancing')} value={expVillager} onChange={setExpVillager} />
                  <Switch title={L('自定义生物群系', 'Custom Biomes')} value={expBiomes} onChange={setExpBiomes} />
                  <Switch title={L('面向创作者的渲染龙功能', 'Render Dragon Features for Creators')} value={expRenderDragon} onChange={setExpRenderDragon} />
                </>
              )}

              {/* TAB: Debug / Dev Options */}
              {(tab === 'debug' || tab === 'dev-options') && (
                <>
                  <SectionHeader
                    title={isRealm ? L('Realm 开发者选项', 'Realm Developer Options') : L('调试选项', 'Debug Options')}
                  />
                  <Banner role="informative" icon="Information" disableSpacingTop>
                    {L(
                      '内部开发与创作者诊断工具，用于测试世界模板导出与脚本分析。',
                      'Developer diagnostics for world template export, editor mode, and script profiling.',
                    )}
                  </Banner>
                  <Switch title={L('启用编辑器模式标记', 'Enable Editor Mode Flag')} value={devEditorMode} onChange={setDevEditorMode} />
                  <Switch title={L('显示内容日志 GUI', 'Show Content Log GUI')} value={devContentLog} onChange={setDevContentLog} />
                  <Switch title={L('开启脚本性能分析器', 'Enable Script Profiler')} value={devScriptProfiler} onChange={setDevScriptProfiler} />
                  <PanelWithAction
                    title={L('导出为世界模板 (.mctemplate)', 'Export as World Template')}
                    description={L('生成带有清零玩家数据的可分发世界模板包。', 'Create a distributable world template package.')}
                    buttons={
                      <Button
                        variant="secondary"
                        Icon="Export"
                        data-testid="debug-export-template-button"
                        onClick={() => onNavigate?.(`/export-world/${worldId}/template`)}
                      >
                        {L('导出模板', 'Export Template')}
                      </Button>
                    }
                  />
                </>
              )}
            </div>
          </ScrollView>
        </div>

        {/* Narrow Collapsible SideMenu Drawer */}
        {isNarrow && (
          <Drawer
            isOpen={narrowDrawerOpen}
            anchor="left"
            onOverlayClick={() => setNarrowDrawerOpen(false)}
            drawerContent={railContent}
          />
        )}

        {/* Social Friends Drawer */}
        <Drawer
          isOpen={socialOpen}
          anchor="right"
          onOverlayClick={() => setSocialOpen(false)}
          drawerContent={
            <div style={{ display: 'flex', flexDirection: 'column', height: '100%', padding: '1.2rem', gap: '1rem' }}>
              <div className="ore-t2-row" style={{ justifyContent: 'space-between' }}>
                <Typography type="header5A">{L('社交 (2)', 'Social (2)')}</Typography>
                <SquareIconButton icon="Cross" onClick={() => setSocialOpen(false)} />
              </div>
              <Divider />
              <div className="ore-t2-col" style={{ gap: '0.8rem' }}>
                {['AlexCrafter', 'NoorArchitect'].map((friend) => (
                  <Card key={friend} role="neutral80">
                    <div className="ore-t2-row" style={{ padding: '0.8rem', gap: '0.8rem' }}>
                      <PlayerAvatar src={`/profile-img/${friend}`} variant="medium" status="online" />
                      <div style={{ flex: 1, minWidth: 0 }}>
                        <Typography type="bodySmall">{friend}</Typography>
                        <Typography type="captionShort" variant="dimmer">
                          {L('在线 · 可邀请联机', 'Online · Joinable')}
                        </Typography>
                      </div>
                    </div>
                  </Card>
                ))}
              </div>
            </div>
          }
        />

        {/* Hardcore Confirmation Modal */}
        <Modal open={hardcoreModalOpen} contained onOverlayClick={() => setHardcoreModalOpen(false)}>
          <Modal.Header onClose={() => setHardcoreModalOpen(false)}>
            {L('启用极限模式？', 'Enable Hardcore Mode?')}
          </Modal.Header>
          <Modal.Content center>
            <HardcoreHeart sizeRem={3.6} />
            <Modal.Text center>
              {L(
                '在极限模式下，难度将永久锁定为困难且无法复活。一旦阵亡，你只能以旁观模式游览该世界。',
                'In Hardcore mode, difficulty is locked to Hard and you have only one life. If you die, you can only spectate.',
              )}
            </Modal.Text>
          </Modal.Content>
          <Modal.Buttons horizontal>
            <Button
              variant="destructive"
              data-testid="hardcore-warning-submit"
              onClick={() => {
                playSound('ui.hardcore_enable');
                setHardcore(true);
                setDifficulty('hard');
                setCheatsEnabled(false);
                setHardcoreModalOpen(false);
              }}
            >
              {L('开启极限模式', 'Turn On Hardcore')}
            </Button>
            <Button
              variant="secondary"
              data-testid="hardcore-warning-cancel"
              onClick={() => setHardcoreModalOpen(false)}
            >
              {L('取消', 'Cancel')}
            </Button>
          </Modal.Buttons>
        </Modal>

        {/* Achievements Disabled Modal */}
        <Modal open={achievementsModalOpen} contained onOverlayClick={() => setAchievementsModalOpen(false)}>
          <Modal.Header onClose={() => setAchievementsModalOpen(false)}>
            {achievementsDisabled ? L('成就已禁用', 'Achievements Disabled') : L('成就已启用', 'Achievements Enabled')}
          </Modal.Header>
          <Modal.Content>
            <Modal.Text>
              {achievementsDisabled
                ? L(
                    '由于此世界启用了创造模式、作弊或实验性玩法，游玩此世界将无法解锁 Xbox 成就。',
                    'Achievements cannot be earned in this world because Creative mode, cheats, or experimental features are active.',
                  )
                : L(
                    '此世界满足纯净生存规则，登录 Microsoft 账户后即可正常解锁成就。',
                    'This world is eligible for Xbox Achievements while signed in with a Microsoft Account.',
                  )}
            </Modal.Text>
          </Modal.Content>
          <Modal.Buttons>
            <Button
              variant="primary"
              data-testid="achievements-disabled-close-button"
              onClick={() => setAchievementsModalOpen(false)}
            >
              {L('知道了', 'Got It')}
            </Button>
          </Modal.Buttons>
        </Modal>

        {/* Destructive Delete/Reset World Confirmation */}
        {deleteModalOpen && (
          <SpecializedModals.ConfirmationRequestModal
            contained
            title={isRealm ? L('重置 Realm 世界？', 'Reset Realm World?') : L('永久删除世界？', 'Delete World Permanently?')}
            description={
              isRealm
                ? L('当前 Realm 槽位内的所有进度将被清除，建议先下载世界备份。', 'All progress in this Realm slot will be erased. Download a backup first.')
                : L(`确定要永久删除「${worldName}」吗？此操作无法撤销。`, `Are you sure you want to permanently delete "${worldName}"? This cannot be undone.`)
            }
            acceptLabel={isRealm ? L('重置', 'Reset') : L('删除世界', 'Delete World')}
            cancelLabel={L('取消', 'Cancel')}
            onAccept={() => {
              setDeleteModalOpen(false);
              onNavigate?.(isRealm ? '/play/realms' : '/play/all');
            }}
            onCancel={() => setDeleteModalOpen(false)}
          />
        )}
      </div>

      <InputLegend
        contained
        enableMouseInputLegend={false}
        inputMode={inputMode}
        left={[{ button: 'A', label: L('选择', 'Select') }]}
        right={[{ button: 'B', label: L('返回', 'Back'), onClick: () => onNavigate?.('/play/all') }]}
      />
    </TemplateViewport>
  );
}

/* ==================== Exported World Form Templates ==================== */

export function CreateNewWorldTemplate(props: TemplateCommonProps): React.ReactElement {
  return <WorldConfigEditor {...props} mode="create" />;
}

export function EditWorldTemplate(props: TemplateCommonProps): React.ReactElement {
  return <WorldConfigEditor {...props} mode="edit" worldId="world-1" />;
}

export function EditRealmWorldTemplate(props: TemplateCommonProps): React.ReactElement {
  return <WorldConfigEditor {...props} mode="realm" worldId="realm-1" />;
}

/* ==================== Redirect Wrappers for World Forms ==================== */

export function RedirectCreateNewWorldTemplate(props: TemplateCommonProps): React.ReactElement {
  return (
    <RedirectRouteTemplate
      {...props}
      sourceRoute="/create-new-world"
      targetRoute="/create-new-world/general"
      titleZh="创建新世界重定向"
      titleEn="Create New World Redirect"
      preview={<CreateNewWorldTemplate {...props} activeTab="general" />}
    />
  );
}

export function RedirectEditWorldTemplate(props: TemplateCommonProps): React.ReactElement {
  return (
    <RedirectRouteTemplate
      {...props}
      sourceRoute="/edit-world/:id"
      targetRoute="/edit-world/:id/general"
      titleZh="编辑世界重定向"
      titleEn="Edit World Redirect"
      preview={<EditWorldTemplate {...props} activeTab="general" />}
    />
  );
}

export function RedirectEditRealmWorldTemplate(props: TemplateCommonProps): React.ReactElement {
  return (
    <RedirectRouteTemplate
      {...props}
      sourceRoute="/edit-realm-world/:id"
      targetRoute="/edit-realm-world/:id/general"
      titleZh="编辑 Realm 世界重定向"
      titleEn="Edit Realm World Redirect"
      preview={<EditRealmWorldTemplate {...props} activeTab="general" />}
    />
  );
}

/* ==================== SeedTemplatesTemplate (`/create-new-world/seed-templates`) ==================== */

export function SeedTemplatesTemplate({
  mockPreset = 'default',
  inputMode = 'mouse',
  narrow = false,
  locale = 'zh_CN',
  onNavigate,
}: TemplateCommonProps): React.ReactElement {
  const L = makeL(locale);
  const playSound = useTemplateSound();
  const isNarrow = narrow || mockPreset === 'narrow';
  const isEmpty = mockPreset === 'empty';
  const isError = mockPreset === 'error';
  const [query, setQuery] = useState('');

  const seeds = isEmpty
    ? []
    : SEED_TEMPLATES.filter((s) => {
        if (!query.trim()) return true;
        const q = query.toLowerCase();
        return (
          s.titleZh.toLowerCase().includes(q) ||
          s.titleEn.toLowerCase().includes(q) ||
          s.seed.includes(q)
        );
      });

  return (
    <TemplateViewport inputMode={inputMode} narrow={isNarrow} mockPreset={mockPreset}>
      <VanillaScreenLayout
        title={L('种子模板选择器', 'Seed Templates')}
        onBack={() => onNavigate?.('/create-new-world/advanced')}
      >
        <ScrollView inputMode={inputMode} style={{ flex: 1, height: '100%' }}>
          <div className="ore-t2-play-content">
            {isError && (
              <Banner role="destructive" icon="Warning" disableSpacingTop>
                {L('无法拉取在线精选种子列表，当前显示离线预设。', 'Unable to fetch online seed templates.')}
              </Banner>
            )}

            <BaseTextField
              placeholder={L('搜索生物群系或种子编号…', 'Search biomes or seed numbers...')}
              placeholderIcon="Search"
              value={query}
              onChange={setQuery}
              clearable
            />

            {seeds.length === 0 ? (
              <EmptyStateMessage
                title={L('未找到匹配的种子模板', 'No Matching Seed Templates')}
                text={L('请尝试清空搜索关键词或返回手动输入数字种子。', 'Clear your search query or enter a custom seed number.')}
                imgSrc={ASSETS.emptyStateArt}
              />
            ) : (
              <div className="ore-t2-card-grid-3">
                {seeds.map((tpl) => (
                  <Card
                    key={tpl.id}
                    role="neutral"
                    onClick={() => {
                      playSound('random.click');
                      onNavigate?.('/create-new-world/advanced');
                    }}
                  >
                    <Image src={tpl.imageSrc} aspectRatio="16:9" cover />
                    <Card.Information>
                      <Typography type="header5B">{L(tpl.titleZh, tpl.titleEn)}</Typography>
                      <div className="ore-t2-row" style={{ justifyContent: 'space-between', marginTop: '0.4rem' }}>
                        <Tag role="primaryTint">{L(tpl.biomeZh, tpl.biomeEn)}</Tag>
                        <Typography type="captionShort" variant="dimmer">
                          {tpl.seed}
                        </Typography>
                      </div>
                    </Card.Information>
                  </Card>
                ))}
              </div>
            )}
          </div>
        </ScrollView>
      </VanillaScreenLayout>
    </TemplateViewport>
  );
}

/* ==================== StartFromTemplateScreen (`/start-from-template/:tab`) ==================== */

const TEMPLATE_ITEMS = {
  'marketplace-pass': [
    { id: 'tpl-mp-1', titleZh: '天空岛屿冒险', titleEn: 'Sky Islands Adventure', creator: 'BlockWorks', image: ASSETS.screenshot3, badge: 'PASS' },
    { id: 'tpl-mp-2', titleZh: '樱花神社城镇', titleEn: 'Sakura Shrine Town', creator: 'Noxcrew', image: ASSETS.screenshot2, badge: 'PASS' },
    { id: 'tpl-mp-3', titleZh: '冰川要塞生存', titleEn: 'Glacier Keep Survival', creator: 'Spark Universe', image: ASSETS.presetSnowyKingdom, badge: 'PASS' },
  ],
  'featured-creators': [
    { id: 'tpl-fc-1', titleZh: '红石自动化工厂', titleEn: 'Redstone Automation Factory', creator: 'Oreville Studios', image: ASSETS.screenshot4, badge: 'FEATURED' },
    { id: 'tpl-fc-2', titleZh: '失落沙漠神殿', titleEn: 'Lost Desert Temple', creator: 'Everbloom', image: ASSETS.presetDesert, badge: 'FEATURED' },
    { id: 'tpl-fc-3', titleZh: '暮色密林遗迹', titleEn: 'Twilight Woodland Ruins', creator: 'Gamemode One', image: ASSETS.screenshot5, badge: 'FEATURED' },
  ],
  'owned-by-me': [
    { id: 'tpl-own-1', titleZh: '翡翠山谷初始模板', titleEn: 'Emerald Valley Starter', creator: 'SteveBuilder', image: ASSETS.worldFancy, badge: 'OWNED' },
    { id: 'tpl-own-2', titleZh: '海洋神殿探索地图', titleEn: 'Ocean Monument Explorer', creator: 'Mojang Studios', image: ASSETS.screenshot6, badge: 'OWNED' },
  ],
} as const;

export function StartFromTemplateScreen({
  activeTab,
  mockPreset = 'default',
  inputMode = 'mouse',
  narrow = false,
  locale = 'zh_CN',
  onNavigate,
}: TemplateCommonProps): React.ReactElement {
  const L = makeL(locale);
  const playSound = useTemplateSound();
  const isNarrow = narrow || mockPreset === 'narrow';
  const isEmpty = mockPreset === 'empty';
  const isError = mockPreset === 'error';

  const normalizeTplTab = (t?: string): keyof typeof TEMPLATE_ITEMS =>
    t === 'featured-creators' || t === 'owned-by-me' ? t : 'marketplace-pass';

  const [tab, setTab] = useState<keyof typeof TEMPLATE_ITEMS>(() => normalizeTplTab(activeTab));
  const [search, setSearch] = useState('');
  const [sortBy, setSortBy] = useState('recent');

  useEffect(() => {
    if (activeTab) setTab(normalizeTplTab(activeTab));
  }, [activeTab]);

  const rawItems = isEmpty ? [] : TEMPLATE_ITEMS[tab];
  const items = rawItems.filter((i) =>
    !search.trim()
      ? true
      : i.titleZh.toLowerCase().includes(search.toLowerCase()) ||
        i.titleEn.toLowerCase().includes(search.toLowerCase()),
  );

  return (
    <TemplateViewport inputMode={inputMode} narrow={isNarrow} mockPreset={mockPreset}>
      <VanillaScreenLayout
        title={L('从世界模板开始', 'Start from Template')}
        onBack={() => onNavigate?.('/play/all')}
      >
        <div className="ore-t2-world-editor-layout">
          <SideMenu
            narrow={isNarrow}
            adaptToNarrowScreens
            header={<Typography type="sectionHeader">{L('模板库', 'Template Library')}</Typography>}
          >
            <SideMenu.ItemList>
              <SideMenu.ListItem
                icon="Shop"
                label={L('市场通行证', 'Marketplace Pass')}
                selected={tab === 'marketplace-pass'}
                onClick={() => setTab('marketplace-pass')}
              />
              <SideMenu.ListItem
                icon="Rate"
                label={L('精选创作者', 'Featured Creators')}
                selected={tab === 'featured-creators'}
                onClick={() => setTab('featured-creators')}
              />
              <SideMenu.ListItem
                icon="World"
                label={L('我拥有的', 'Owned by Me')}
                selected={tab === 'owned-by-me'}
                onClick={() => setTab('owned-by-me')}
              />
            </SideMenu.ItemList>
          </SideMenu>

          <div className="ore-t2-world-main">
            <ScrollView inputMode={inputMode} style={{ flex: 1, height: '100%' }}>
              <div className="ore-t2-play-content">
                {tab === 'marketplace-pass' && (
                  <OptionPanel role="neutral80">
                    <div className="ore-t2-row" style={{ gap: '1.2rem', flexWrap: 'wrap' }}>
                      <Image
                        src={ASSETS.marketplacePassPromo}
                        width={isNarrow ? '100%' : '18rem'}
                        height="9rem"
                        cover
                        style={{ border: '0.2rem solid #1e1e1f' }}
                      />
                      <div style={{ flex: 1, minWidth: '18rem' }}>
                        <img
                          src={ASSETS.marketplacePassLogo}
                          alt="Marketplace Pass"
                          style={{ height: '2.6rem', marginBottom: '0.6rem', imageRendering: 'pixelated' }}
                        />
                        <Typography type="bodySmall" variant="dimmer">
                          {L(
                            '订阅市场通行证即可无限畅玩 150+ 每月轮换的世界模板与附加包。',
                            'Play 150+ rotating worlds, texture packs, and add-ons with Marketplace Pass.',
                          )}
                        </Typography>
                      </div>
                      <Button
                        variant="primary"
                        data-testid="catalog-button"
                        onClick={() => playSound('random.click')}
                      >
                        {L('浏览目录', 'Browse Catalog')}
                      </Button>
                    </div>
                  </OptionPanel>
                )}

                {isError && (
                  <Banner role="destructive" icon="Warning" disableSpacingTop>
                    {L('无网络连接，无法加载在线市场模板。', 'No internet connection. Cannot load online templates.')}
                  </Banner>
                )}

                <div className="ore-t2-row" style={{ gap: '1rem', flexWrap: 'wrap' }}>
                  <div style={{ flex: 1, minWidth: '18rem' }}>
                    <BaseTextField
                      data-testid="owned-by-me-search-field-id"
                      placeholder={L('搜索世界模板…', 'Search templates...')}
                      placeholderIcon="Search"
                      value={search}
                      onChange={setSearch}
                      clearable
                    />
                  </div>
                  <div style={{ width: isNarrow ? '100%' : '18rem' }}>
                    <Dropdown
                      value={sortBy}
                      onChange={setSortBy}
                      options={[
                        { value: 'recent', label: L('按最近更新', 'Most Recent') },
                        { value: 'az', label: L('按名称 A-Z', 'Name A-Z') },
                      ]}
                    />
                  </div>
                </div>

                {items.length === 0 ? (
                  <EmptyStateMessage
                    title={L('暂无匹配的世界模板', 'No Templates Found')}
                    text={L('前往市场探索更多创作者作品，或清空搜索条件。', 'Explore Marketplace for more worlds or clear your filter.')}
                    imgSrc={ASSETS.emptyStateArt}
                  />
                ) : (
                  <div className="ore-t2-card-grid-3">
                    {items.map((tpl) => (
                      <DetailedCard key={tpl.id}>
                        <DetailedCard.Action
                          onClick={() => {
                            playSound('random.click');
                            onNavigate?.(`/create-new-world/general/${tpl.id}`);
                          }}
                        >
                          <Image src={tpl.image} aspectRatio="16:9" cover />
                          <DetailedCard.Information>
                            <Typography type="header5B">{L(tpl.titleZh, tpl.titleEn)}</Typography>
                            <Typography type="captionShort" variant="dimmer">
                              by {tpl.creator}
                            </Typography>
                            <div style={{ marginTop: '0.4rem' }}>
                              <Tag role="primaryTint" bordered>
                                {tpl.badge}
                              </Tag>
                            </div>
                          </DetailedCard.Information>
                        </DetailedCard.Action>
                      </DetailedCard>
                    ))}
                  </div>
                )}
              </div>
            </ScrollView>
          </div>
        </div>
      </VanillaScreenLayout>
    </TemplateViewport>
  );
}

export function RedirectStartFromTemplateTemplate(props: TemplateCommonProps): React.ReactElement {
  return (
    <RedirectRouteTemplate
      {...props}
      sourceRoute="/start-from-template"
      targetRoute="/start-from-template/marketplace-pass"
      titleZh="模板选择重定向"
      titleEn="Start from Template Redirect"
      preview={<StartFromTemplateScreen {...props} activeTab="marketplace-pass" />}
    />
  );
}

/* ==================== EditWorldThumbnailTemplate (`/edit-world-thumbnail/:id`) ==================== */

export function EditWorldThumbnailTemplate({
  mockPreset = 'default',
  inputMode = 'mouse',
  narrow = false,
  locale = 'zh_CN',
  onNavigate,
}: TemplateCommonProps): React.ReactElement {
  const L = makeL(locale);
  const playSound = useTemplateSound();
  const isNarrow = narrow || mockPreset === 'narrow';
  const isEmpty = mockPreset === 'empty';
  const isError = mockPreset === 'error';

  const [selectedId, setSelectedId] = useState<string>(WORLD_SCREENSHOTS[0].id);
  const [sortOrder, setSortOrder] = useState<'newest' | 'oldest'>('newest');
  const [page, setPage] = useState(1);

  const ordered = sortOrder === 'newest' ? [...WORLD_SCREENSHOTS] : [...WORLD_SCREENSHOTS].reverse();
  const items = isEmpty ? [] : ordered;

  return (
    <TemplateViewport inputMode={inputMode} narrow={isNarrow} mockPreset={mockPreset}>
      <VanillaScreenLayout
        title={L('选择世界缩略图', 'Choose World Thumbnail')}
        onBack={() => onNavigate?.('/edit-world/world-1/general')}
        footer={
          <div className="ore-t2-row" style={{ justifyContent: 'flex-end', width: '100%', gap: '1rem' }}>
            <Button
              variant="secondary"
              data-testid="cancel-selection"
              onClick={() => onNavigate?.('/edit-world/world-1/general')}
            >
              {L('取消', 'Cancel')}
            </Button>
            <Button
              variant="primary"
              Icon="Checkmark"
              disabled={items.length === 0}
              data-testid="submit-selection"
              onClick={() => {
                playSound('random.click');
                onNavigate?.('/edit-world/world-1/general');
              }}
            >
              {L('设为世界缩略图', 'Set Thumbnail')}
            </Button>
          </div>
        }
      >
        <ScrollView inputMode={inputMode} style={{ flex: 1, height: '100%' }}>
          <div className="ore-t2-play-content">
            <div className="ore-t2-row" style={{ justifyContent: 'space-between', flexWrap: 'wrap', gap: '1rem' }}>
              <Typography type="bodySmall" variant="dimmer">
                {L('从当前世界的游戏截图中挑选一张作为世界封面图。', 'Select a captured screenshot to use as your world cover image.')}
              </Typography>
              <div style={{ width: isNarrow ? '100%' : '18rem' }}>
                <Dropdown
                  value={sortOrder}
                  onChange={(v) => setSortOrder(v as 'newest' | 'oldest')}
                  options={[
                    { value: 'newest', label: L('最新拍摄优先', 'Newest First') },
                    { value: 'oldest', label: L('最早拍摄优先', 'Oldest First') },
                  ]}
                />
              </div>
            </div>

            <div data-testid="gallery-content-divider">
              <Divider />
            </div>

            {isError ? (
              <Banner role="destructive" icon="Warning" disableSpacingTop>
                {L('读取截图画廊失败，请检查存档目录访问权限。', 'Failed to load screenshot gallery.')}
              </Banner>
            ) : items.length === 0 ? (
              <EmptyStateMessage
                title={L('暂无可用游戏截图', 'No Screenshots Available')}
                text={L('进入世界后使用截图按钮拍照，即可在此处设为世界封面。', 'Capture screenshots in-game to choose them as your world thumbnail.')}
                imgSrc={ASSETS.emptyStateArt}
              />
            ) : (
              <>
                <div className="ore-t2-card-grid-4">
                  {items.map((shot) => {
                    const selected = shot.id === selectedId;
                    return (
                      <div
                        key={shot.id}
                        className={['ore-t2-thumb-card', selected ? 'is-selected' : ''].filter(Boolean).join(' ')}
                        onClick={() => {
                          playSound('random.click');
                          setSelectedId(shot.id);
                        }}
                      >
                        <Image src={shot.src} aspectRatio="16:9" cover />
                        <div style={{ position: 'absolute', top: '0.6rem', right: '0.6rem' }}>
                          <Checkbox value={selected} onClick={() => setSelectedId(shot.id)} />
                        </div>
                        <div style={{ padding: '0.8rem', display: 'flex', flexDirection: 'column', gap: '0.3rem' }}>
                          <Typography type="bodySmall" overflowEllipsis>
                            {L(shot.titleZh, shot.titleEn)}
                          </Typography>
                          <Tag role="neutral100">{shot.date}</Tag>
                        </div>
                      </div>
                    );
                  })}
                </div>

                <div style={{ display: 'flex', justifyContent: 'center', marginTop: '0.8rem' }}>
                  <Pagination currentPage={page} totalPages={2} onChange={setPage} inputMode={inputMode} />
                </div>
              </>
            )}
          </div>
        </ScrollView>
      </VanillaScreenLayout>
    </TemplateViewport>
  );
}

/* ==================== ExportWorldTemplate (`/export-world/:id/:type`) ==================== */

export function ExportWorldTemplate({
  activeTab,
  mockPreset = 'default',
  inputMode = 'mouse',
  narrow = false,
  locale = 'zh_CN',
  onNavigate,
}: TemplateCommonProps): React.ReactElement {
  const L = makeL(locale);
  const playSound = useTemplateSound();
  const isNarrow = narrow || mockPreset === 'narrow';
  const isError = mockPreset === 'error';

  const [exportType, setExportType] = useState<'regular' | 'template'>(
    activeTab === 'template' ? 'template' : 'regular',
  );
  const [includeResourcePacks, setIncludeResourcePacks] = useState(true);
  const [includeBehaviorPacks, setIncludeBehaviorPacks] = useState(true);
  const [clearPlayerData, setClearPlayerData] = useState(exportType === 'template');
  const [exporting, setExporting] = useState(false);

  useEffect(() => {
    if (activeTab === 'regular' || activeTab === 'template') {
      setExportType(activeTab);
      setClearPlayerData(activeTab === 'template');
    }
  }, [activeTab]);

  return (
    <TemplateViewport inputMode={inputMode} narrow={isNarrow} mockPreset={mockPreset}>
      <VanillaScreenLayout
        title={
          exportType === 'template'
            ? L('导出世界模板 (.mctemplate)', 'Export World Template (.mctemplate)')
            : L('导出世界存档 (.mcworld)', 'Export World (.mcworld)')
        }
        onBack={() => onNavigate?.('/edit-world/world-1/general')}
        footer={
          <div className="ore-t2-row" style={{ justifyContent: 'flex-end', width: '100%', gap: '1rem' }}>
            <Button variant="secondary" onClick={() => onNavigate?.('/edit-world/world-1/general')}>
              {L('取消', 'Cancel')}
            </Button>
            <Button
              variant="primary"
              Icon="Export"
              onClick={() => {
                playSound('random.click');
                setExporting(true);
              }}
            >
              {L('开始导出', 'Export File')}
            </Button>
          </div>
        }
      >
        <ScrollView inputMode={inputMode} style={{ flex: 1, height: '100%' }}>
          <div className="ore-t2-world-form-stack">
            {isError && (
              <Banner role="destructive" icon="Warning" disableSpacingTop>
                {L('导出失败：目标磁盘空间不足或存档文件正被占用。', 'Export failed: insufficient disk space or file locked.')}
              </Banner>
            )}

            <Toggles
              title={L('导出格式', 'Export Format')}
              narrow={isNarrow}
              value={exportType}
              onChange={(v) => {
                setExportType(v);
                setClearPlayerData(v === 'template');
              }}
              options={[
                {
                  value: 'regular',
                  label: L('常规世界 (.mcworld)', 'Regular World (.mcworld)'),
                  description: L('完整备份地形、建筑与所有玩家数据。', 'Full backup including terrain, builds, and player data.'),
                },
                {
                  value: 'template',
                  label: L('世界模板 (.mctemplate)', 'World Template (.mctemplate)'),
                  description: L('适合作为可重复创建新世界的标准模板分发。', 'Distributable world template for creating fresh worlds.'),
                },
              ]}
            />

            <SectionHeader title={L('导出内容选项', 'Package Options')} />
            <Switch
              title={L('包含已启用的资源包', 'Include Active Resource Packs')}
              value={includeResourcePacks}
              onChange={setIncludeResourcePacks}
            />
            <Switch
              title={L('包含已启用的行为包', 'Include Active Behavior Packs')}
              value={includeBehaviorPacks}
              onChange={setIncludeBehaviorPacks}
            />
            <Switch
              title={L('清除玩家物品栏与出生点记录', 'Clear Player Inventory & Position Data')}
              description={L('导出为分享模板时建议开启，让新玩家以全新状态进入。', 'Recommended for templates so new players start fresh.')}
              value={clearPlayerData}
              onChange={setClearPlayerData}
            />
          </div>
        </ScrollView>

        <Modal open={exporting} contained onOverlayClick={() => setExporting(false)}>
          <Modal.Header onClose={() => setExporting(false)}>
            {L('正在导出世界文件', 'Exporting World')}
          </Modal.Header>
          <Modal.Content>
            <Modal.Text>
              {exportType === 'template' ? 'emerald_valley.mctemplate' : 'emerald_valley.mcworld'}
            </Modal.Text>
            <Modal.Progress percentage={82} label={L('正在压缩区块与资源包…', 'Compressing chunks & packs...')} />
          </Modal.Content>
          <Modal.Buttons>
            <Button variant="primary" onClick={() => setExporting(false)}>
              {L('完成', 'Done')}
            </Button>
          </Modal.Buttons>
        </Modal>
      </VanillaScreenLayout>
    </TemplateViewport>
  );
}
