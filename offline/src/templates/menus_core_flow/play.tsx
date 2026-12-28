import React, { useEffect, useState } from 'react';
import {
  BackButton,
  Button,
  ButtonIcon,
  CenteredPageLayout,
  CheckboxRow,
  Divider,
  Icon,
  Image,
  Link,
  OptionPanel,
  PanelWithAction,
  PlayerAvatar,
  ProfanityFilteredTextField,
  SemanticTokenProvider,
  Spacing,
  SquareIconButton,
  Typography,
  VanillaScreenLayout,
  VideoPreview,
  type TouchControlSchemeId,
} from '../../components/menus_core';
import {
  Accordion,
  Banner,
  Card,
  Drawer,
  EmptyStateMessage,
  HardcoreBorder,
  HardcoreHeart,
  HeroMediaCard,
  InputLegend,
  Modal,
  NavigationBar,
  NavigationBarLayout,
  PingIndicator,
  PlayerCountBadge,
  ProgressBar,
  ScrollView,
  SectionHeader,
  SemanticListItem,
  SideMenu,
  SpecializedModals,
  Tag,
  TagList,
} from '../../components/menus_containers';
import {
  ASSETS,
  DEFAULT_REALMS,
  DEFAULT_WORLDS,
  FEATURED_SERVERS,
  LAN_AND_FRIEND_WORLDS,
  POPULATED_EXTRA_WORLDS,
  RedirectRouteTemplate,
  SAVED_EXTERNAL_SERVERS,
  TemplateViewport,
  WINTER_WONDERLAND_EXPERIENCES,
  makeL,
  useTemplateSound,
  type MockServerRecord,
  type MockWorldRecord,
  type TemplateCommonProps,
} from './shared';

/* ==================== 1. PlayScreenTemplate (`/play/:tab/:id?/:type?`) ==================== */

export interface PlayScreenTemplateProps extends TemplateCommonProps {
  readonly initialLayoutMode?: 'grid' | 'list';
}

interface PlayTabSpec {
  readonly value: 'all' | 'realms' | 'servers';
  readonly label: string;
  readonly iconSrc: string;
}

function PlayWorldTile({
  world,
  locale,
  onPlay,
  onEdit,
}: {
  readonly world: MockWorldRecord;
  readonly locale?: string;
  readonly onPlay: () => void;
  readonly onEdit?: () => void;
}): React.ReactElement {
  const L = makeL(locale);
  const playSound = useTemplateSound();
  const isLan = world.worldKind === 'lan';
  const isFriend = world.worldKind === 'friend';
  const isLocal = !isLan && !isFriend;

  const modeLabel = world.isHardcore
    ? L('极限', 'Hardcore')
    : L(world.gameModeZh, world.gameModeEn);

  return (
    <div
      className={['ore-t2-play-world-card', world.isHardcore ? 'is-hardcore' : '']
        .filter(Boolean)
        .join(' ')}
    >
      <div
        className="ore-t2-play-world-thumb"
        role="button"
        tabIndex={0}
        onClick={() => {
          playSound('random.click');
          onPlay();
        }}
        onKeyDown={(e) => {
          if (e.key === 'Enter' || e.key === ' ') {
            e.preventDefault();
            playSound('random.click');
            onPlay();
          }
        }}
      >
        <img
          src={world.imageSrc}
          alt={L(world.titleZh, world.titleEn)}
          className="ore-t2-play-world-thumb-img"
        />
        {world.isHardcore && <HardcoreBorder dead={world.playerHasDied} />}

        {(isLan || isFriend) && (
          <div
            className={[
              'ore-t2-play-world-kind-badge',
              isLan ? 'is-lan' : 'is-friend',
            ].join(' ')}
          >
            {isLan ? L('局域网世界', 'LAN World') : L('好友的世界', "Friend's World")}
          </div>
        )}

        {world.isHardcore && (
          <div className="ore-t2-play-world-heart">
            <HardcoreHeart dead={world.playerHasDied} sizeRem={1.8} />
          </div>
        )}

        <div className="ore-t2-play-world-mode-pill">
          <span>{modeLabel}</span>
          {world.isExperimental && (
            <span className="ore-t2-play-world-exp-dot">{L('实验', 'Exp')}</span>
          )}
        </div>
      </div>

      <div className="ore-t2-play-world-footer">
        <div
          className="ore-t2-play-world-footer-main"
          role="button"
          tabIndex={0}
          onClick={() => {
            playSound('random.click');
            onPlay();
          }}
          onKeyDown={(e) => {
            if (e.key === 'Enter' || e.key === ' ') {
              e.preventDefault();
              playSound('random.click');
              onPlay();
            }
          }}
        >
          <div className="ore-t2-play-world-title">
            {L(world.titleZh, world.titleEn)}
          </div>
          <div className="ore-t2-play-world-sub">
            {isLan || isFriend
              ? L(world.ownerSubtitleZh ?? world.dateZh, world.ownerSubtitleEn ?? world.dateEn)
              : L(world.dateZh, world.dateEn)}
          </div>
        </div>

        {isLocal && onEdit && (
          <button
            type="button"
            className="ore-t2-play-world-edit-btn"
            title={L('编辑世界', 'Edit World')}
            aria-label={L('编辑世界', 'Edit World')}
            onClick={() => {
              playSound('random.click');
              onEdit();
            }}
          >
            <Icon name="Edit" width="2rem" height="2rem" color="#ffffff" />
          </button>
        )}
      </div>
    </div>
  );
}

function PlayWorldRow({
  world,
  locale,
  onPlay,
  onEdit,
}: {
  readonly world: MockWorldRecord;
  readonly locale?: string;
  readonly onPlay: () => void;
  readonly onEdit?: () => void;
}): React.ReactElement {
  const L = makeL(locale);
  const playSound = useTemplateSound();
  const isLan = world.worldKind === 'lan';
  const isFriend = world.worldKind === 'friend';
  const isLocal = !isLan && !isFriend;
  const modeLabel = world.isHardcore
    ? L('极限', 'Hardcore')
    : L(world.gameModeZh, world.gameModeEn);

  return (
    <div
      className={['ore-t2-play-world-row', world.isHardcore ? 'is-hardcore' : '']
        .filter(Boolean)
        .join(' ')}
    >
      <div
        className="ore-t2-play-world-row-main"
        role="button"
        tabIndex={0}
        onClick={() => {
          playSound('random.click');
          onPlay();
        }}
      >
        <div className="ore-t2-play-world-row-thumb">
          <img src={world.imageSrc} alt={L(world.titleZh, world.titleEn)} />
          {world.isHardcore && <HardcoreBorder dead={world.playerHasDied} />}
        </div>
        <div className="ore-t2-play-world-row-meta">
          <div className="ore-t2-row" style={{ gap: '0.6rem' }}>
            <span className="ore-t2-play-world-title">{L(world.titleZh, world.titleEn)}</span>
            {world.isHardcore && <HardcoreHeart dead={world.playerHasDied} sizeRem={1.6} />}
          </div>
          <div className="ore-t2-row" style={{ gap: '0.6rem', flexWrap: 'wrap' }}>
            <Tag role={world.isHardcore ? 'destructiveTint' : 'neutral100'}>{modeLabel}</Tag>
            {isLan && <Tag role="informative">{L('局域网世界', 'LAN World')}</Tag>}
            {isFriend && <Tag role="primaryTint">{L('好友的世界', "Friend's World")}</Tag>}
            {world.isExperimental && <Tag role="noticeTint">{L('实验', 'Experimental')}</Tag>}
            <span className="ore-t2-play-world-sub">
              {L(world.dateZh, world.dateEn)}
              {world.sizeText ? ` · ${world.sizeText}` : ''}
            </span>
          </div>
        </div>
      </div>
      {isLocal && onEdit && (
        <button
          type="button"
          className="ore-t2-play-world-edit-btn"
          title={L('编辑世界', 'Edit World')}
          aria-label={L('编辑世界', 'Edit World')}
          onClick={() => {
            playSound('random.click');
            onEdit();
          }}
        >
          <Icon name="Edit" width="2rem" height="2rem" color="#ffffff" />
        </button>
      )}
    </div>
  );
}

export function PlayScreenTemplate({
  activeTab,
  mockPreset = 'default',
  inputMode = 'mouse',
  narrow = false,
  locale = 'zh_CN',
  onNavigate,
  initialLayoutMode = 'grid',
}: PlayScreenTemplateProps): React.ReactElement {
  const L = makeL(locale);
  const playSound = useTemplateSound();
  const isNarrow = narrow || mockPreset === 'narrow';
  const isEmpty = mockPreset === 'empty';
  const isError = mockPreset === 'error';
  const isPopulated = mockPreset === 'populated';

  const normalizedInitialTab =
    activeTab === 'realms' || activeTab === 'servers' ? activeTab : 'all';

  const [tab, setTab] = useState<'all' | 'realms' | 'servers'>(normalizedInitialTab);
  const [layoutMode, setLayoutMode] = useState<'grid' | 'list'>(initialLayoutMode);
  const [selectedRealmId, setSelectedRealmId] = useState<string>(DEFAULT_REALMS[0]?.id ?? 'realm-1');
  const [socialOpen, setSocialOpen] = useState(false);
  const [importOpen, setImportOpen] = useState(false);
  const [launchingWorldTitle, setLaunchingWorldTitle] = useState<string | null>(null);

  useEffect(() => {
    if (activeTab === 'all' || activeTab === 'realms' || activeTab === 'servers') {
      setTab(activeTab);
    }
  }, [activeTab]);

  const worlds = isEmpty
    ? []
    : isPopulated
      ? [...LAN_AND_FRIEND_WORLDS, ...DEFAULT_WORLDS, ...POPULATED_EXTRA_WORLDS]
      : [...LAN_AND_FRIEND_WORLDS, ...DEFAULT_WORLDS];
  const realms = isEmpty ? [] : DEFAULT_REALMS;
  const socialOnlineCount = isEmpty ? 0 : isPopulated ? 3 : 2;

  const tabs: readonly PlayTabSpec[] = [
    {
      value: 'all',
      label: L(`世界 (${worlds.length})`, `Worlds (${worlds.length})`),
      iconSrc: ASSETS.tabWorlds,
    },
    {
      value: 'realms',
      label: L('Realms', 'Realms'),
      iconSrc: ASSETS.tabRealms,
    },
    {
      value: 'servers',
      label: L('服务器', 'Servers'),
      iconSrc: ASSETS.tabServers,
    },
  ];

  useEffect(() => {
    if (inputMode === 'touch') return;
    const order: readonly ('all' | 'realms' | 'servers')[] = ['all', 'realms', 'servers'];
    const onKey = (e: KeyboardEvent): void => {
      const target = e.target as HTMLElement | null;
      if (target && (target.tagName === 'INPUT' || target.tagName === 'TEXTAREA')) return;
      if (e.key === '[' || e.key === ']') {
        const idx = order.indexOf(tab);
        const delta = e.key === '[' ? -1 : 1;
        playSound('random.click');
        setTab(order[(idx + delta + order.length) % order.length]);
      }
    };
    window.addEventListener('keydown', onKey);
    return () => window.removeEventListener('keydown', onKey);
  }, [inputMode, playSound, tab]);

  const showTabShortcuts = inputMode !== 'touch';

  return (
    <TemplateViewport inputMode={inputMode} narrow={isNarrow} mockPreset={mockPreset}>
      <div className="ore-t2-play-shell">
        <div className="ore-t2-panorama-bg" aria-hidden="true" />
        <div className="ore-t2-play-panorama-scrim" aria-hidden="true" />

        <div className="ore-t2-play-layer">
          {/* Top NavigationBar: < 游戏 | 社交 (2) — official light neutral20 header */}
          <NavigationBar
            role="neutral20"
            left={
              <BackButton
                onClick={() => {
                  playSound('random.click');
                  onNavigate?.('/main-menu');
                }}
              />
            }
            center={
              <Typography type="header5A" align="center" role="neutral20">
                {L('游戏', 'Play')}
              </Typography>
            }
            right={
              <button
                type="button"
                className="ore-t2-topbar-social-btn"
                data-testid="play-social-button"
                onClick={() => {
                  playSound(socialOpen ? 'ui.drawer_close' : 'ui.drawer_open');
                  setSocialOpen((v) => !v);
                }}
              >
                <Icon name="Friends" color="#1e1e1f" width="2rem" height="2rem" />
                <span>{L(`社交 (${socialOnlineCount})`, `Social (${socialOnlineCount})`)}</span>
              </button>
            }
          />

          {/* Official 3-Tab Strip with Colored Pixel-Art Icons & White Active Underline */}
          <div className="ore-t2-play-tabbar-strip">
            <div className="ore-t2-play-tabbar" role="tablist">
              {showTabShortcuts && (
                <button
                  type="button"
                  className="ore-t2-play-tab-shortcut"
                  aria-label={L('上一个标签页', 'Previous tab')}
                  onClick={() => {
                    const order: readonly ('all' | 'realms' | 'servers')[] = ['all', 'realms', 'servers'];
                    const idx = order.indexOf(tab);
                    playSound('random.click');
                    setTab(order[(idx + order.length - 1) % order.length]);
                  }}
                >
                  {inputMode === 'gamepad' ? (
                    <ButtonIcon button="LeftShoulder" platform="xbox" />
                  ) : (
                    <span className="ore-t2-keycap">[</span>
                  )}
                </button>
              )}

              <div className="ore-t2-play-tabs-track">
                {tabs.map((t) => {
                  const isSelected = t.value === tab;
                  return (
                    <button
                      key={t.value}
                      type="button"
                      role="tab"
                      aria-selected={isSelected}
                      data-testid={`play-tab-${t.value}`}
                      className={['ore-t2-play-tab', isSelected ? 'is-selected' : '']
                        .filter(Boolean)
                        .join(' ')}
                      onClick={() => {
                        if (isSelected) return;
                        playSound('random.click');
                        setTab(t.value);
                      }}
                    >
                      <span className="ore-t2-play-tab-content">
                        <img
                          src={t.iconSrc}
                          alt=""
                          className="ore-t2-pixel-icon-20"
                        />
                        <span>{t.label}</span>
                      </span>
                      {isSelected && <span className="ore-t2-play-tab-indicator" />}
                    </button>
                  );
                })}
              </div>

              {showTabShortcuts && (
                <button
                  type="button"
                  className="ore-t2-play-tab-shortcut"
                  aria-label={L('下一个标签页', 'Next tab')}
                  onClick={() => {
                    const order: readonly ('all' | 'realms' | 'servers')[] = ['all', 'realms', 'servers'];
                    const idx = order.indexOf(tab);
                    playSound('random.click');
                    setTab(order[(idx + 1) % order.length]);
                  }}
                >
                  {inputMode === 'gamepad' ? (
                    <ButtonIcon button="RightShoulder" platform="xbox" />
                  ) : (
                    <span className="ore-t2-keycap">]</span>
                  )}
                </button>
              )}
            </div>
          </div>

          {/* Main Scrollable Viewport over Translucent Panorama */}
          <div className="ore-t2-body ore-t2-play-body">
            <ScrollView inputMode={inputMode} style={{ flex: 1, height: '100%' }}>
              {tab === 'servers' ? (
                <div className="ore-t2-servers-page">
                  {isError && (
                    <div style={{ padding: '1.2rem 2rem 0 2rem' }}>
                      <Banner role="destructive" icon="Warning" disableSpacingTop>
                        {L(
                          '部分精选服务器列表暂时不可用，已切换为离线缓存数据。',
                          'Featured server catalog is temporarily unavailable. Showing cached data.',
                        )}
                      </Banner>
                    </div>
                  )}

                  {isEmpty ? (
                    <div className="ore-t2-play-content">
                      <EmptyStateMessage
                        title={L('暂无可用服务器', 'No Servers Found')}
                        text={L(
                          '点击“添加服务器”以连接自定义基岩版服务器地址与端口。',
                          'Click Add Server to connect to a custom Bedrock server address and port.',
                        )}
                        imgSrc={ASSETS.emptyStateArt}
                        buttons={[
                          {
                            label: L('添加服务器', 'Add Server'),
                            role: 'primary',
                            onClick: () => onNavigate?.('/play/servers/add'),
                          },
                        ]}
                      />
                    </div>
                  ) : (
                    <>
                      {/* Official SNOWBALL SHOWDOWN Hero Banner */}
                      <section className="ore-t2-server-hero" data-testid="server-hero-banner">
                        <img
                          src={ASSETS.serverSnowballHero}
                          alt="SNOWBALL SHOWDOWN"
                          className="ore-t2-server-hero-img"
                        />
                        <div className="ore-t2-server-hero-scrim" aria-hidden="true" />
                        <div className="ore-t2-server-hero-content">
                          <h1 className="ore-t2-server-hero-title">
                            SNOWBALL
                            <br />
                            SHOWDOWN
                          </h1>
                          <div className="ore-t2-server-hero-motd">
                            {L(
                              '❄ 冰封对决！4 款可解锁奖励 ❄',
                              '❄ FACE OFF IN THE DEEP FREEZE! 4 UNLOCKABLE REWARDS ❄',
                            )}
                          </div>
                          <p className="ore-t2-server-hero-desc">
                            {L(
                              '加入雪球大战！在极寒深渊中使用雪球发射器争夺披风与每日奖励！',
                              'Join the snowball fight! Compete with snowball blasters to win capes and daily rewards!',
                            )}
                          </p>
                          <div className="ore-t2-server-hero-cta">
                            <Button
                              variant="hero"
                              fullWidth
                              data-testid="server-hero-play-button"
                              onClick={() => {
                                playSound('random.click');
                                onNavigate?.('/play/servers/experience/hive/default');
                              }}
                            >
                              {L('游戏', 'Play')}
                            </Button>
                          </div>
                        </div>
                      </section>

                      {/* Official 冬日仙境 (Winter Wonderland) 4-Column Horizontal Card Grid Shelf */}
                      <section className="ore-t2-server-shelf" data-testid="server-winter-shelf">
                        <div className="ore-t2-server-shelf-header">
                          <span className="ore-t2-server-shelf-title">
                            {L('冬日仙境', 'Winter Wonderland')}
                          </span>
                          <span className="ore-t2-server-shelf-rule" aria-hidden="true" />
                        </div>

                        <div className="ore-t2-server-shelf-grid">
                          {WINTER_WONDERLAND_EXPERIENCES.map((exp) => (
                            <button
                              key={exp.id}
                              type="button"
                              className="ore-t2-server-shelf-card"
                              onClick={() => {
                                playSound('random.click');
                                onNavigate?.('/play/servers/experience/hive/default');
                              }}
                            >
                              <div className="ore-t2-server-shelf-thumb">
                                <img src={exp.imageSrc} alt={exp.title} />
                              </div>
                              <div className="ore-t2-server-shelf-info">
                                <div className="ore-t2-server-shelf-card-title">{exp.title}</div>
                                <div className="ore-t2-server-shelf-card-sub">
                                  {exp.creator} · {L(exp.motdZh, exp.motdEn)}
                                </div>
                              </div>
                            </button>
                          ))}
                        </div>
                      </section>

                      {/* Below-the-fold Partner & Saved External Servers + Add/My Servers Actions */}
                      <div className="ore-t2-play-content" style={{ paddingTop: '0.4rem' }}>
                        <div className="ore-t2-play-toolbar">
                          <SectionHeader
                            title={L('精选官方合作服务器', 'Featured Partner Servers')}
                            description={L(
                              '安全审核的大型多人小游戏与社区体验服务器',
                              'Moderated minigame networks and community server experiences',
                            )}
                          />
                          <div className="ore-t2-play-toolbar-actions">
                            <Button
                              variant="primary"
                              Icon="Plus"
                              onClick={() => onNavigate?.('/play/servers/add')}
                            >
                              {L('添加服务器', 'Add Server')}
                            </Button>
                            <Button
                              variant="secondary"
                              Icon="Lan"
                              onClick={() => onNavigate?.('/play/servers/saved')}
                            >
                              {L('我的服务器', 'My Servers')}
                            </Button>
                          </div>
                        </div>

                        <div className="ore-t2-server-grid">
                          {FEATURED_SERVERS.map((srv) => (
                            <Card
                              key={srv.id}
                              role="neutral"
                              onClick={() => onNavigate?.(`/play/servers/experience/${srv.id}/default`)}
                            >
                              <Image src={srv.imageSrc} aspectRatio="16:9" cover />
                              <Card.Information>
                                <div className="ore-t2-row" style={{ justifyContent: 'space-between', gap: '0.6rem' }}>
                                  <Typography type="header5B" overflowEllipsis>
                                    {srv.name}
                                  </Typography>
                                  <PingIndicator pingStatus={srv.ping} />
                                </div>
                                <Typography type="captionShort" variant="dimmer">
                                  {L(srv.descriptionZh, srv.descriptionEn)}
                                </Typography>
                                <div className="ore-t2-row" style={{ justifyContent: 'space-between', marginTop: '0.4rem' }}>
                                  <PlayerCountBadge
                                    amountOfPlayersOnline={srv.playersOnline}
                                    capacity={srv.maxPlayers}
                                  />
                                  <Tag role="primaryTint" bordered>
                                    {L('精选', 'FEATURED')}
                                  </Tag>
                                </div>
                              </Card.Information>
                            </Card>
                          ))}
                        </div>

                        <Accordion
                          label={L('已保存的外部服务器', 'Saved External Servers')}
                          count={SAVED_EXTERNAL_SERVERS.length}
                          defaultExpanded
                        >
                          <div className="ore-t2-col" style={{ gap: '0.8rem' }}>
                            {SAVED_EXTERNAL_SERVERS.map((srv) => (
                              <SemanticListItem key={srv.id} role="neutral80">
                                <SemanticListItem.Action
                                  onClick={() => onNavigate?.(`/online-play-warning/external/${srv.id}`)}
                                >
                                  <SemanticListItem.Icon icon="Lan" />
                                  <SemanticListItem.Main>
                                    <Typography type="body">
                                      {L(srv.nameZh ?? srv.name, srv.name)}
                                    </Typography>
                                    <Typography type="captionShort" variant="dimmer">
                                      {srv.address}:{srv.port} · {L(srv.descriptionZh, srv.descriptionEn)}
                                    </Typography>
                                  </SemanticListItem.Main>
                                  <SemanticListItem.Cell>
                                    <PlayerCountBadge
                                      amountOfPlayersOnline={srv.playersOnline}
                                      capacity={srv.maxPlayers}
                                    />
                                  </SemanticListItem.Cell>
                                  <SemanticListItem.Cell>
                                    <PingIndicator pingStatus={srv.ping} />
                                  </SemanticListItem.Cell>
                                </SemanticListItem.Action>
                                <SemanticListItem.AdditionalAction
                                  title={L('编辑服务器', 'Edit Server')}
                                  onClick={() => onNavigate?.(`/play/servers/${srv.id}/external/edit`)}
                                >
                                  <Icon name="Edit" />
                                </SemanticListItem.AdditionalAction>
                              </SemanticListItem>
                            ))}
                          </div>
                        </Accordion>
                      </div>
                    </>
                  )}
                </div>
              ) : (
                <div className="ore-t2-play-content">
                  {isError && (
                    <Banner role="destructive" icon="Warning" disableSpacingTop>
                      {L(
                        '部分云端存档或联机服务暂时不可用，已切换为本地缓存列表。',
                        'Cloud sync or network services are temporarily unavailable. Showing cached worlds.',
                      )}
                    </Banner>
                  )}

                  {/* TAB 1: Worlds (`all`) */}
                  {tab === 'all' && (
                    <>
                      {/* Official 3-Col Action Row: [:: Layout Toggle] | [创建新世界 (green)] | [导入世界] */}
                      <div className="ore-t2-play-worlds-actionbar">
                        <div className="ore-t2-play-worlds-actionbar-left">
                          <button
                            type="button"
                            className="ore-t2-play-layout-toggle-btn"
                            data-testid="all-worlds-layout-button"
                            aria-label={L('切换网格或列表视图', 'Toggle Grid or List Layout')}
                            onClick={() => {
                              playSound('random.click');
                              setLayoutMode((m) => (m === 'grid' ? 'list' : 'grid'));
                            }}
                          >
                            <Icon
                              name={layoutMode === 'grid' ? 'Grid' : 'List'}
                              color="#ffffff"
                              width="2rem"
                              height="2rem"
                            />
                          </button>
                        </div>

                        <Button
                          variant="primary"
                          fullWidth
                          data-testid="create-new-world-button"
                          onClick={() => {
                            playSound('random.click');
                            onNavigate?.('/create-new-world/general');
                          }}
                        >
                          {L('创建新世界', 'Create New World')}
                        </Button>

                        <Button
                          variant="secondary"
                          imgSrc={ASSETS.importWorldIcon}
                          fullWidth
                          data-testid="import-world-button"
                          onClick={() => {
                            playSound('random.click');
                            setImportOpen(true);
                          }}
                        >
                          {L('导入世界', 'Import World')}
                        </Button>
                      </div>

                      {worlds.length === 0 ? (
                        <EmptyStateMessage
                          title={L('还没有任何世界', 'No Worlds Yet')}
                          text={L(
                            '创建一个全新的生存或创造世界，或者从本地导入 .mcworld 存档文件。',
                            'Create a brand new Survival or Creative world, or import a local .mcworld archive.',
                          )}
                          imgSrc={ASSETS.noWorldsArt}
                          buttons={[
                            {
                              label: L('创建新世界', 'Create New World'),
                              role: 'primary',
                              onClick: () => onNavigate?.('/create-new-world/general'),
                            },
                            {
                              label: L('导入世界', 'Import World'),
                              role: 'secondary',
                              onClick: () => setImportOpen(true),
                            },
                          ]}
                        />
                      ) : layoutMode === 'grid' ? (
                        <div className="ore-t2-world-grid" data-testid="play-world-grid">
                          {worlds.map((w) => (
                            <PlayWorldTile
                              key={w.id}
                              world={w}
                              locale={locale}
                              onPlay={() =>
                                w.worldKind === 'lan' || w.worldKind === 'friend'
                                  ? onNavigate?.(`/online-play-warning/LAN/${w.id}`)
                                  : setLaunchingWorldTitle(L(w.titleZh, w.titleEn))
                              }
                              onEdit={
                                w.worldKind === 'lan' || w.worldKind === 'friend'
                                  ? undefined
                                  : () => onNavigate?.(`/edit-world/${w.id}/general`)
                              }
                            />
                          ))}
                        </div>
                      ) : (
                        <div className="ore-t2-world-list" data-testid="play-world-list">
                          {worlds.map((w) => (
                            <PlayWorldRow
                              key={w.id}
                              world={w}
                              locale={locale}
                              onPlay={() =>
                                w.worldKind === 'lan' || w.worldKind === 'friend'
                                  ? onNavigate?.(`/online-play-warning/LAN/${w.id}`)
                                  : setLaunchingWorldTitle(L(w.titleZh, w.titleEn))
                              }
                              onEdit={
                                w.worldKind === 'lan' || w.worldKind === 'friend'
                                  ? undefined
                                  : () => onNavigate?.(`/edit-world/${w.id}/general`)
                              }
                            />
                          ))}
                        </div>
                      )}
                    </>
                  )}

                  {/* TAB 2: Realms (`realms`) — Official 1.26.71 2-Column Split View */}
                  {tab === 'realms' && (
                    <SemanticTokenProvider collection="realms">
                      {realms.length === 0 ? (
                        <EmptyStateMessage
                          title={L('尚未加入任何 Realm', 'No Realms Available')}
                          text={L(
                            '开始免费试用创建新 Realm，或使用好友分享的邀请码加入。',
                            'Start a free trial Realm or join a friend using an invite code.',
                          )}
                          imgSrc={ASSETS.realmsEmpty}
                          collectionId="realms"
                          buttons={[
                            {
                              label: L('开始 30 天免费试用', 'Start 30-Day Free Trial'),
                              role: 'primary',
                              onClick: () => playSound('random.click'),
                            },
                          ]}
                        />
                      ) : (() => {
                        const ownedRealms = realms.filter((r) => r.isOwner);
                        const joinedRealms = realms.filter((r) => !r.isOwner);
                        const activeRealm = realms.find((r) => r.id === selectedRealmId) ?? realms[0];
                        return (
                          <div
                            className={['ore-t2-realms-split', isNarrow ? 'is-narrow' : ''].filter(Boolean).join(' ')}
                            data-testid="play-realms-split"
                          >
                            {/* Left Sidebar: Invites + Your Realms + Joined Realms + Add/Join */}
                            <aside className="ore-t2-realms-sidebar">
                              <div className="ore-t2-realms-sidebar-pad">
                                <Button
                                  variant="secondary"
                                  fullWidth
                                  data-testid="realm-invitations-button"
                                  onClick={() => {
                                    playSound('random.click');
                                    onNavigate?.('/inbox/invitations');
                                  }}
                                >
                                  {L('邀请', 'Invitations')}
                                </Button>
                              </div>

                              <div className="ore-t2-realms-group-label">
                                {L(`你的 Realms (${ownedRealms.length})`, `Your Realms (${ownedRealms.length})`)}
                              </div>
                              <div className="ore-t2-realms-list">
                                {ownedRealms.map((r) => {
                                  const isSel = r.id === activeRealm.id;
                                  return (
                                    <button
                                      key={r.id}
                                      type="button"
                                      data-testid="realm-list-item-your-realm"
                                      className={['ore-t2-realms-list-item', isSel ? 'is-selected' : ''].filter(Boolean).join(' ')}
                                      onClick={() => {
                                        playSound('random.click');
                                        setSelectedRealmId(r.id);
                                      }}
                                    >
                                      <PlayerAvatar src={`/profile-img/${r.owner}`} variant="medium" status="online" />
                                      <div className="ore-t2-realms-list-meta">
                                        <span className="ore-t2-realms-list-name">{L(r.nameZh, r.nameEn)}</span>
                                        <span className="ore-t2-realms-list-owner">{r.owner}</span>
                                      </div>
                                      <span className="ore-t2-realms-dot" aria-hidden="true" />
                                    </button>
                                  );
                                })}
                              </div>

                              <div className="ore-t2-realms-group-label">
                                {L(`已加入 Realms (${joinedRealms.length})`, `Joined Realms (${joinedRealms.length})`)}
                              </div>
                              <div className="ore-t2-realms-list">
                                {joinedRealms.map((r) => {
                                  const isSel = r.id === activeRealm.id;
                                  return (
                                    <button
                                      key={r.id}
                                      type="button"
                                      data-testid="realm-list-item-joined-realm"
                                      className={['ore-t2-realms-list-item', isSel ? 'is-selected' : ''].filter(Boolean).join(' ')}
                                      onClick={() => {
                                        playSound('random.click');
                                        setSelectedRealmId(r.id);
                                      }}
                                    >
                                      <PlayerAvatar src={`/profile-img/${r.owner}`} variant="medium" status="online" />
                                      <div className="ore-t2-realms-list-meta">
                                        <span className="ore-t2-realms-list-name">{L(r.nameZh, r.nameEn)}</span>
                                        <span className="ore-t2-realms-list-owner">{r.owner}</span>
                                      </div>
                                      <span className="ore-t2-realms-dot" aria-hidden="true" />
                                    </button>
                                  );
                                })}
                              </div>

                              <div className="ore-t2-realms-sidebar-pad">
                                <Button
                                  variant="secondary"
                                  fullWidth
                                  Icon="Plus"
                                  data-testid="realm-add-join-button"
                                  onClick={() => {
                                    playSound('random.click');
                                    onNavigate?.('/realms-plan-picker');
                                  }}
                                >
                                  {L('添加/加入 Realm', 'Add/Join Realm')}
                                </Button>
                              </div>
                            </aside>

                            {/* Right Detail Pane: Hero Screenshot + Online Bar + Hub/Play Actions + About Card */}
                            <div className="ore-t2-realms-detail">
                              <div className="ore-t2-realms-detail-hero">
                                <img
                                  src={activeRealm.imageSrc}
                                  alt={L(activeRealm.slotNameZh, activeRealm.slotNameEn)}
                                />
                                <div className="ore-t2-realms-detail-hero-bar">
                                  <div className="ore-t2-row" style={{ gap: '1.4rem' }}>
                                    <span>{L('在线', 'Online')}</span>
                                    <PlayerCountBadge
                                      amountOfPlayersOnline={activeRealm.activePlayers}
                                      capacity={activeRealm.maxPlayers}
                                    />
                                  </div>
                                  <div className="ore-t2-row" style={{ gap: '0.4rem' }}>
                                    <PlayerAvatar src="/profile-img/SteveBuilder" variant="small" />
                                    <PlayerAvatar src="/profile-img/AlexCrafter" variant="small" />
                                  </div>
                                </div>
                              </div>

                              <div className="ore-t2-realms-detail-body">
                                <div className="ore-t2-realms-detail-title">
                                  {L(activeRealm.slotNameZh, activeRealm.slotNameEn)}
                                </div>
                                <div className="ore-t2-row" style={{ gap: '0.8rem' }}>
                                  <Tag role="neutral100">{L('生存', 'Survival')}</Tag>
                                  <Tag role="primaryTint" collectionId="realms">
                                    {activeRealm.isOwner ? L('您的 Realm', 'Your Realm') : L('已加入 Realm', 'Joined Realm')}
                                  </Tag>
                                </div>

                                <div className="ore-t2-realms-detail-actions">
                                  <Button
                                    variant="secondary"
                                    fullWidth
                                    data-testid="realms-hub-entry-button"
                                    onClick={() => {
                                      playSound('random.click');
                                      onNavigate?.(`/realms-hub/${activeRealm.id}`);
                                    }}
                                  >
                                    Realm Hub
                                  </Button>
                                  <Button
                                    variant="primary"
                                    fullWidth
                                    data-testid="play-realm-button"
                                    onClick={() => {
                                      playSound('random.click');
                                      onNavigate?.(`/online-play-warning/realm/${activeRealm.id}`);
                                    }}
                                  >
                                    {L('游戏', 'Play')}
                                  </Button>
                                </div>

                                <div className="ore-t2-realms-about-card">
                                  <div className="ore-t2-realms-about-header">
                                    <Tag role="primary" collectionId="realms">
                                      {L('关于此 Realm', 'About this Realm')}
                                    </Tag>
                                  </div>
                                  <div className="ore-t2-realms-about-row">
                                    {L('10人协作生存与红石工程常驻领域', '10-player survival and redstone engineering Realm')}
                                  </div>
                                  <div className="ore-t2-realms-about-row ore-t2-realms-about-muted">
                                    {L('上次游戏时间：5 分钟前', 'Last played: 5 minutes ago')}
                                  </div>
                                </div>

                                <Button
                                  variant="secondary"
                                  fullWidth
                                  Icon="Information"
                                  onClick={() => {
                                    playSound('random.click');
                                    onNavigate?.('/realms-pdp');
                                  }}
                                >
                                  {L('了解更多', 'Learn More')}
                                </Button>
                              </div>
                            </div>
                          </div>
                        );
                      })()}
                    </SemanticTokenProvider>
                  )}
                </div>
              )}
            </ScrollView>

            {/* Friends Slide-Over Drawer */}
            <Drawer
              isOpen={socialOpen}
              anchor="right"
              onOverlayClick={() => setSocialOpen(false)}
              drawerContent={
                <div style={{ display: 'flex', flexDirection: 'column', height: '100%', padding: '1.2rem', gap: '1rem' }}>
                  <div className="ore-t2-row" style={{ justifyContent: 'space-between' }}>
                    <Typography type="header5A">
                      {L(`社交 (${socialOnlineCount})`, `Social (${socialOnlineCount})`)}
                    </Typography>
                    <SquareIconButton icon="Cross" onClick={() => setSocialOpen(false)} />
                  </div>
                  <Divider />
                  {socialOnlineCount === 0 ? (
                    <EmptyStateMessage
                      borderless
                      title={L('当前没有在线好友', 'No Friends Online')}
                      text={L(
                        '当好友开始多人游戏世界时，你可以在此处一键加入。',
                        'When friends host a multiplayer world, join them directly here.',
                      )}
                      imgSrc={ASSETS.emptyStateArt}
                    />
                  ) : (
                    <div className="ore-t2-col" style={{ gap: '0.8rem' }}>
                      {['AlexCrafter', 'NoorArchitect'].map((friend) => (
                        <Card key={friend} role="neutral80">
                          <div className="ore-t2-row" style={{ padding: '0.8rem', gap: '0.8rem' }}>
                            <PlayerAvatar src={`/profile-img/${friend}`} variant="medium" status="online" />
                            <div style={{ flex: 1, minWidth: 0 }}>
                              <Typography type="bodySmall">{friend}</Typography>
                              <Typography type="captionShort" variant="dimmer">
                                {L('正在游玩可加入的世界', 'In a joinable world')}
                              </Typography>
                            </div>
                            <Button
                              variant="primary"
                              onClick={() => onNavigate?.('/online-play-warning/LAN/fw-1')}
                            >
                              {L('加入', 'Join')}
                            </Button>
                          </div>
                        </Card>
                      ))}
                    </div>
                  )}
                </div>
              }
            />

            {/* Launch World Progress Modal */}
            {launchingWorldTitle && (
              <SpecializedModals.ProgressSpinnerModal
                contained
                title={L('正在加载世界', 'Loading World')}
                status={L(
                  `正在生成地形并载入「${launchingWorldTitle}」…`,
                  `Generating terrain and loading "${launchingWorldTitle}"...`,
                )}
                onCancel={() => setLaunchingWorldTitle(null)}
              />
            )}

            {/* Import World Dialog */}
            <Modal open={importOpen} contained onOverlayClick={() => setImportOpen(false)}>
              <Modal.Header onClose={() => setImportOpen(false)}>
                {L('导入世界存档', 'Import World Archive')}
              </Modal.Header>
              <Modal.Content>
                <Modal.Text>
                  {L(
                    '选择本地 .mcworld 或 .mctemplate 文件以导入至离线世界列表。',
                    'Select a local .mcworld or .mctemplate archive to import into your worlds list.',
                  )}
                </Modal.Text>
              </Modal.Content>
              <Modal.Buttons horizontal>
                <Button variant="primary" onClick={() => setImportOpen(false)}>
                  {L('选择文件', 'Browse File')}
                </Button>
                <Button variant="secondary" onClick={() => setImportOpen(false)}>
                  {L('取消', 'Cancel')}
                </Button>
              </Modal.Buttons>
            </Modal>
          </div>

          <InputLegend
            contained
            enableMouseInputLegend={false}
            inputMode={inputMode}
            left={[
              { button: 'A', label: L('游玩', 'Play') },
              { button: 'X', label: L('编辑', 'Edit') },
            ]}
            right={[{ button: 'B', label: L('返回', 'Back'), onClick: () => onNavigate?.('/main-menu') }]}
          />
        </div>
      </div>
    </TemplateViewport>
  );
}

/* ==================== 2. RedirectPlayTemplate (`/play`) ==================== */

export function RedirectPlayTemplate(props: TemplateCommonProps): React.ReactElement {
  return (
    <RedirectRouteTemplate
      {...props}
      sourceRoute="/play"
      targetRoute="/play/all"
      titleZh="游玩页重定向"
      titleEn="Play Redirect"
      descriptionZh="自动重定向至 /play/all 世界标签页"
      descriptionEn="Redirects to /play/all worlds tab"
      preview={<PlayScreenTemplate {...props} activeTab="all" />}
    />
  );
}

/* ==================== 3 & 4. ServerFormTemplate (`AddServer` & `EditServer`) ==================== */

export interface ServerFormTemplateProps extends TemplateCommonProps {
  readonly mode: 'add' | 'edit';
  readonly serverId?: string;
}

function ServerFormTemplate({
  mode,
  mockPreset = 'default',
  inputMode = 'mouse',
  narrow = false,
  locale = 'zh_CN',
  onNavigate,
}: ServerFormTemplateProps): React.ReactElement {
  const L = makeL(locale);
  const playSound = useTemplateSound();
  const isNarrow = narrow || mockPreset === 'narrow';
  const isEdit = mode === 'edit';
  const isError = mockPreset === 'error';

  const initialServer = SAVED_EXTERNAL_SERVERS[0];
  const [name, setName] = useState(isEdit ? L(initialServer.nameZh ?? initialServer.name, initialServer.name) : '');
  const [address, setAddress] = useState(isEdit ? initialServer.address : '');
  const [port, setPort] = useState(isEdit ? String(initialServer.port) : '19132');
  const [confirmDeleteOpen, setConfirmDeleteOpen] = useState(false);

  const addressInvalid = isError || (address.trim().length > 0 && address.includes(' '));

  return (
    <TemplateViewport inputMode={inputMode} narrow={isNarrow} mockPreset={mockPreset}>
      <NavigationBarLayout
        onBackButton={() => onNavigate?.('/play/servers')}
        center={
          <Typography type="header5A">
            {isEdit ? L('编辑外部服务器', 'Edit External Server') : L('添加外部服务器', 'Add External Server')}
          </Typography>
        }
        footer={
          <div className="ore-t2-row" style={{ justifyContent: 'space-between', width: '100%', gap: '1rem', flexWrap: 'wrap' }}>
            <div>
              {isEdit && (
                <Button
                  variant="destructive"
                  Icon="Delete"
                  onClick={() => {
                    playSound('random.click');
                    setConfirmDeleteOpen(true);
                  }}
                >
                  {L('删除服务器', 'Remove Server')}
                </Button>
              )}
            </div>
            <div className="ore-t2-row" style={{ gap: '0.8rem' }}>
              <Button variant="secondary" onClick={() => onNavigate?.('/play/servers')}>
                {L('取消', 'Cancel')}
              </Button>
              <Button
                variant="secondary"
                Icon="Play"
                disabled={!address.trim()}
                onClick={() => onNavigate?.('/online-play-warning/external/ext-1')}
              >
                {L('保存并游玩', 'Save & Play')}
              </Button>
              <Button
                variant="primary"
                Icon="Save"
                disabled={!name.trim() || !address.trim()}
                onClick={() => {
                  playSound('random.click');
                  onNavigate?.('/play/servers/saved');
                }}
              >
                {L('保存', 'Save')}
              </Button>
            </div>
          </div>
        }
      >
        <ScrollView inputMode={inputMode} style={{ flex: 1, height: '100%' }}>
          <div className="ore-t2-world-form-stack">
            {isError && (
              <Banner role="destructive" icon="Warning" disableSpacingTop>
                {L(
                  '服务器地址无效或无法解析主机名，请检查地址与端口号 (1-65535)。',
                  'Invalid server address or port. Please enter a valid hostname and port (1-65535).',
                )}
              </Banner>
            )}

            <OptionPanel role="neutral80">
              <div className="ore-t2-row" style={{ gap: '1.2rem' }}>
                <Image
                  src={ASSETS.presetRedstoneReady}
                  width="9.6rem"
                  height="5.4rem"
                  cover
                  style={{ border: '0.2rem solid #1e1e1f', flex: '0 0 auto' }}
                />
                <div style={{ flex: 1 }}>
                  <Typography type="header5B">
                    {isEdit
                      ? L('更新外部基岩版服务器配置', 'Update External Bedrock Server')
                      : L('连接到自定义基岩版服务器', 'Connect to a Custom Bedrock Server')}
                  </Typography>
                  <Typography type="captionShort" variant="dimmer">
                    {L(
                      '输入服务器名称、IP 或域名以及 UDP 端口（默认 19132）。',
                      'Enter a server name, IP or hostname, and UDP port (default 19132).',
                    )}
                  </Typography>
                </div>
              </div>
            </OptionPanel>

            <ProfanityFilteredTextField
              label={L('服务器名称', 'Server Name')}
              placeholder={L('例如：我的红石生存服', 'e.g. My Redstone SMP')}
              value={name}
              onChange={setName}
              clearable
              description={L('将显示在你的“我的服务器”列表中。', 'Displayed in your My Servers list.')}
            />

            <ProfanityFilteredTextField
              label={L('服务器地址', 'Server Address')}
              placeholder={L('IP 地址或域名，例如 play.example.com', 'IP or hostname, e.g. play.example.com')}
              value={address}
              onChange={setAddress}
              clearable
              validationError={
                addressInvalid ? L('请输入有效的 IP 或域名，不能包含空格。', 'Enter a valid IP or domain without spaces.') : undefined
              }
            />

            <ProfanityFilteredTextField
              label={L('端口', 'Port')}
              placeholder="19132"
              isNumber
              value={port}
              onChange={setPort}
              description={L('Minecraft 基岩版默认端口为 19132。', 'Default Bedrock Edition port is 19132.')}
            />

            <PanelWithAction
              title={L('连接前安全提示', 'Connection Notice')}
              description={L(
                '外部服务器由第三方托管，不受 Mojang 内容分级审核。',
                'External servers are hosted by third parties and are not rated by Mojang.',
              )}
              buttons={
                <Button
                  variant="secondary"
                  onClick={() => onNavigate?.('/online-play-warning/external/ext-1')}
                >
                  {L('查看联机须知', 'Safety Info')}
                </Button>
              }
            />
          </div>
        </ScrollView>

        {confirmDeleteOpen && (
          <SpecializedModals.ConfirmationRequestModal
            contained
            title={L('确认删除服务器？', 'Remove Server?')}
            description={L(
              '删除后该外部服务器将从已保存列表中移除，你随时可以重新添加。',
              'This server will be removed from your saved list. You can add it again anytime.',
            )}
            acceptLabel={L('删除', 'Remove')}
            cancelLabel={L('取消', 'Cancel')}
            onAccept={() => {
              setConfirmDeleteOpen(false);
              onNavigate?.('/play/servers/saved');
            }}
            onCancel={() => setConfirmDeleteOpen(false)}
          />
        )}
      </NavigationBarLayout>
    </TemplateViewport>
  );
}

export function AddServerTemplate(props: TemplateCommonProps): React.ReactElement {
  return <ServerFormTemplate {...props} mode="add" />;
}

export function EditServerTemplate(props: TemplateCommonProps): React.ReactElement {
  return <ServerFormTemplate {...props} mode="edit" serverId="ext-1" />;
}

/* ==================== 5. MyServersTemplate (`/play/servers/saved`) ==================== */

export function MyServersTemplate({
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
  const servers: readonly MockServerRecord[] = isEmpty ? [] : SAVED_EXTERNAL_SERVERS;
  const [selectedId, setSelectedId] = useState(servers[0]?.id ?? '');
  const [addressModalOpen, setAddressModalOpen] = useState(false);

  const selected = servers.find((s) => s.id === selectedId) ?? servers[0];

  return (
    <TemplateViewport inputMode={inputMode} narrow={isNarrow} mockPreset={mockPreset}>
      <VanillaScreenLayout
        title={L('我的服务器', 'My Servers')}
        onBack={() => onNavigate?.('/play/servers')}
        navbarRight={
          <Button variant="primary" Icon="Plus" onClick={() => onNavigate?.('/play/servers/add')}>
            {L('添加', 'Add')}
          </Button>
        }
      >
        {isEmpty || !selected ? (
          <div style={{ padding: '2.4rem', flex: 1 }}>
            <EmptyStateMessage
              title={L('尚未保存任何外部服务器', 'No Saved Servers')}
              text={L(
                '添加自定义基岩版服务器以便快速连接与管理。',
                'Add custom Bedrock Edition servers for quick access and management.',
              )}
              imgSrc={ASSETS.emptyStateArt}
              buttons={[
                {
                  label: L('添加服务器', 'Add Server'),
                  role: 'primary',
                  onClick: () => onNavigate?.('/play/servers/add'),
                },
              ]}
            />
          </div>
        ) : (
          <div className="ore-t2-world-editor-layout">
            <SideMenu
              narrow={isNarrow}
              adaptToNarrowScreens
              header={
                <Typography type="sectionHeader">
                  {L(`已保存 (${servers.length})`, `Saved (${servers.length})`)}
                </Typography>
              }
            >
              <SideMenu.ItemList>
                {servers.map((srv) => (
                  <SideMenu.ListItem
                    key={srv.id}
                    icon="Lan"
                    label={L(srv.nameZh ?? srv.name, srv.name)}
                    subtitle={`${srv.playersOnline}/${srv.maxPlayers}`}
                    selected={srv.id === selected.id}
                    onClick={() => setSelectedId(srv.id)}
                  />
                ))}
              </SideMenu.ItemList>
            </SideMenu>

            <div className="ore-t2-world-main">
              <ScrollView inputMode={inputMode} style={{ flex: 1 }}>
                <div className="ore-t2-world-form-stack">
                  <Image
                    src={selected.imageSrc}
                    aspectRatio="16:9"
                    cover
                    style={{ maxHeight: '22rem', border: '0.2rem solid #1e1e1f' }}
                  />

                  <div className="ore-t2-row" style={{ justifyContent: 'space-between', flexWrap: 'wrap', gap: '1rem' }}>
                    <div>
                      <Typography type="header4A">
                        {L(selected.nameZh ?? selected.name, selected.name)}
                      </Typography>
                      <Typography type="bodySmall" variant="dimmer">
                        {L(selected.descriptionZh, selected.descriptionEn)}
                      </Typography>
                    </div>
                    <div className="ore-t2-row" style={{ gap: '1.2rem' }}>
                      <PlayerCountBadge
                        amountOfPlayersOnline={selected.playersOnline}
                        capacity={selected.maxPlayers}
                      />
                      <PingIndicator pingStatus={selected.ping} />
                    </div>
                  </div>

                  <OptionPanel role="neutral80">
                    <div className="ore-t2-row" style={{ justifyContent: 'space-between', gap: '1rem', flexWrap: 'wrap' }}>
                      <div>
                        <Typography type="captionShort" variant="dimmer">
                          {L('服务器连接地址（已保护隐藏）', 'SERVER ADDRESS (MASKED)')}
                        </Typography>
                        <Typography type="body">•••••••••••:{selected.port}</Typography>
                      </div>
                      <Button
                        variant="secondary"
                        onClick={() => {
                          playSound('random.click');
                          setAddressModalOpen(true);
                        }}
                      >
                        {L('显示地址', 'Show Address')}
                      </Button>
                    </div>
                  </OptionPanel>

                  <div className="ore-t2-row" style={{ gap: '1rem', flexWrap: 'wrap' }}>
                    <Button
                      variant="hero"
                      Icon="Play"
                      onClick={() => onNavigate?.(`/online-play-warning/external/${selected.id}`)}
                    >
                      {L('加入服务器', 'Join Server')}
                    </Button>
                    <Button
                      variant="secondary"
                      Icon="Edit"
                      onClick={() => onNavigate?.(`/play/servers/${selected.id}/external/edit`)}
                    >
                      {L('编辑服务器', 'Edit Server')}
                    </Button>
                  </div>
                </div>
              </ScrollView>
            </div>
          </div>
        )}

        <Modal open={addressModalOpen} contained onOverlayClick={() => setAddressModalOpen(false)}>
          <Modal.Header onClose={() => setAddressModalOpen(false)}>
            {L('服务器连接地址', 'Server Address')}
          </Modal.Header>
          <Modal.Content>
            <Modal.Text>
              {selected ? `${selected.address}:${selected.port}` : ''}
            </Modal.Text>
          </Modal.Content>
          <Modal.Buttons>
            <Button variant="primary" onClick={() => setAddressModalOpen(false)}>
              {L('知道了', 'Done')}
            </Button>
          </Modal.Buttons>
        </Modal>
      </VanillaScreenLayout>
    </TemplateViewport>
  );
}

/* ==================== 6. ExperienceDetailsTemplate (`/play/servers/experience/:experienceId/:layoutId`) ==================== */

export function ExperienceDetailsTemplate({
  mockPreset = 'default',
  inputMode = 'mouse',
  narrow = false,
  locale = 'zh_CN',
  onNavigate,
}: TemplateCommonProps): React.ReactElement {
  const L = makeL(locale);
  const isNarrow = narrow || mockPreset === 'narrow';
  const server = FEATURED_SERVERS[0];

  return (
    <TemplateViewport inputMode={inputMode} narrow={isNarrow} mockPreset={mockPreset}>
      <VanillaScreenLayout
        title={server.name}
        onBack={() => onNavigate?.('/play/servers')}
        footer={
          <div className="ore-t2-row" style={{ justifyContent: 'space-between', width: '100%', gap: '1rem' }}>
            <div className="ore-t2-row" style={{ gap: '1.2rem' }}>
              <PlayerCountBadge
                amountOfPlayersOnline={server.playersOnline}
                capacity={server.maxPlayers}
              />
              <PingIndicator pingStatus={server.ping} label={L('延迟极佳 (28ms)', 'Low Ping (28ms)')} />
            </div>
            <Button
              variant="hero"
              Icon="Play"
              onClick={() => onNavigate?.(`/join-experience/${server.id}`)}
            >
              {L('加入服务器', 'Join Server')}
            </Button>
          </div>
        }
      >
        <ScrollView inputMode={inputMode} style={{ flex: 1, height: '100%' }}>
          <div className="ore-t2-play-content">
            <HeroMediaCard
              title={server.name}
              subtitle={L('官方精选合作服务器', 'FEATURED PARTNER EXPERIENCE')}
              description={L(server.descriptionZh, server.descriptionEn)}
              imageSrc={server.imageSrc}
              narrow={isNarrow}
              buttonProps={{
                label: L('立即游玩', 'Play Now'),
                role: 'primary',
                onClick: () => onNavigate?.(`/join-experience/${server.id}`),
              }}
            />

            <TagList
              spacious
              tags={(isNarrow ? (server.tagsZh ?? []).slice(0, 2) : server.tagsZh ?? []).map((zh, i) => ({
                label: L(zh, server.tagsEn?.[i] ?? zh),
                role: i === 0 ? 'primaryTint' : 'neutral100',
                bordered: true,
              }))}
            />

            <SectionHeader title={L('精彩截图预览', 'Experience Gallery')} />
            <div className="ore-t2-card-grid-4">
              {[ASSETS.screenshot2, ASSETS.screenshot3, ASSETS.screenshot4, ASSETS.screenshot5].map((src, idx) => (
                <Card key={src} role="neutral80">
                  <Image src={src} aspectRatio="16:9" cover />
                  <Card.Information>
                    <Typography type="captionShort">
                      {L(`活动场景 #${idx + 1}`, `Arena Preview #${idx + 1}`)}
                    </Typography>
                  </Card.Information>
                </Card>
              ))}
            </div>
          </div>
        </ScrollView>
      </VanillaScreenLayout>
    </TemplateViewport>
  );
}

/* ==================== 7. JoinExperienceTemplate (`/join-experience/:experienceId`) ==================== */

export function JoinExperienceTemplate({
  mockPreset = 'default',
  inputMode = 'mouse',
  narrow = false,
  locale = 'zh_CN',
  onNavigate,
}: TemplateCommonProps): React.ReactElement {
  const L = makeL(locale);
  const isError = mockPreset === 'error';

  return (
    <TemplateViewport inputMode={inputMode} narrow={narrow} mockPreset={mockPreset}>
      <div className="ore-t2-modal-stage-host" style={{ backgroundColor: '#1e1e1f' }}>
        {isError ? (
          <SpecializedModals.ErrorModal
            contained
            title={L('无法加入体验服务器', 'Unable to Join Experience')}
            errorMessage={L(
              '目标服务器体验 UUID 校验失败或当前派对不允许跨网络加入。',
              'Experience UUID validation failed or your current party cannot follow to this network.',
            )}
            actionLabel={L('重试连接', 'Retry')}
            onAction={() => onNavigate?.('/play/servers')}
            onDismiss={() => onNavigate?.('/play/servers')}
          />
        ) : (
          <Modal contained>
            <Modal.Header onClose={() => onNavigate?.('/play/servers')}>
              {L('正在连接至体验服务器', 'Joining Experience')}
            </Modal.Header>
            <Modal.Content center>
              <Modal.Spinner
                label={L(
                  '正在校验体验 ID (The Hive) 并拉取所需资源包…',
                  'Validating experience UUID (The Hive) and locating server...',
                )}
              />
              <ProgressBar percentage={68} tall fillColor="#6cc349" />
            </Modal.Content>
            <Modal.Buttons>
              <Button variant="secondary" onClick={() => onNavigate?.('/play/servers')}>
                {L('取消连接', 'Cancel')}
              </Button>
            </Modal.Buttons>
          </Modal>
        )}
      </div>
    </TemplateViewport>
  );
}

/* ==================== 8. OnlinePlayWarningTemplate (`/online-play-warning/:type/:id`) ==================== */

export function OnlinePlayWarningTemplate({
  activeTab,
  mockPreset = 'default',
  inputMode = 'mouse',
  narrow = false,
  locale = 'zh_CN',
  onNavigate,
}: TemplateCommonProps): React.ReactElement {
  const L = makeL(locale);
  const playSound = useTemplateSound();
  const [dontShowAgain, setDontShowAgain] = useState(false);
  const networkType = activeTab || 'third-party';

  const typeLabelMap: Record<string, [string, string]> = {
    LAN: ['局域网世界', 'LAN World'],
    realm: ['Realms 领域', 'Realm World'],
    external: ['外部服务器', 'External Server'],
    'third-party': ['合作服务器体验', 'Featured Server'],
  };
  const [typeZh, typeEn] = typeLabelMap[networkType] ?? typeLabelMap['third-party'];

  return (
    <TemplateViewport inputMode={inputMode} narrow={narrow} mockPreset={mockPreset}>
      <CenteredPageLayout
        title={L('在线游戏安全提示', 'Online Play Warning')}
        onBack={() => onNavigate?.('/play/servers')}
        align="center"
        centerContentVertically
        footer={
          <div className="ore-t2-row" style={{ gap: '1rem', width: '100%', justifyContent: 'flex-end' }}>
            <Button variant="secondary" onClick={() => onNavigate?.('/play/servers')}>
              {L('返回', 'Go Back')}
            </Button>
            <Button
              variant="primary"
              data-testid="play-once-with-data"
              onClick={() => {
                playSound('random.click');
                onNavigate?.('/join-experience/hive');
              }}
            >
              {L('继续加入', 'Proceed')}
            </Button>
          </div>
        }
      >
        <Image
          src={ASSETS.onlineSafetyArt}
          width="16rem"
          height="10rem"
          style={{ objectFit: 'contain' }}
        />
        <Spacing size={2} />
        <Tag role="noticeTint" bordered align="center">
          {L(`目标类型：${typeZh}`, `Target: ${typeEn}`)}
        </Tag>
        <Spacing size={2} />
        {(networkType === 'LAN' || networkType === 'realm') && (
          <div className="ore-t2-row" style={{ gap: '0.8rem', marginBottom: '0.8rem' }}>
            <PlayerAvatar src="/profile-img/AlexCrafter" variant="medium" status="online" />
            <Typography type="bodySmall">
              {L('房主：AlexCrafter', 'Host: AlexCrafter')}
            </Typography>
          </div>
        )}
        <Typography type="body" align="center">
          {L(
            '在线多人互动内容未经过年龄分级审核。在与他人聊天、共享世界或使用移动网络数据时，请注意保护个人隐私安全。',
            'Online interactions are not rated. Be mindful of chat, shared worlds, and mobile data usage while playing online.',
          )}
        </Typography>
        <Spacing size={3} />
        <div style={{ width: '100%' }}>
          <CheckboxRow
            small
            title={L('不再显示此在线安全提示', 'Do not show this warning again')}
            value={dontShowAgain}
            onChange={setDontShowAgain}
          />
        </div>
      </CenteredPageLayout>
    </TemplateViewport>
  );
}

/* ==================== 9 & 10. TouchControlSelection & PlayTouchControlSelection ==================== */

function mapTouchTabToScheme(tab?: string): TouchControlSchemeId {
  switch ((tab ?? '').toUpperCase()) {
    case 'TOUCH':
      return 'touch';
    case 'CLASSIC':
      return 'classic';
    case 'CROSSHAIR':
    default:
      return 'crosshair';
  }
}

export function TouchControlSelectionTemplate({
  activeTab,
  mockPreset = 'default',
  inputMode = 'touch',
  narrow = false,
  locale = 'zh_CN',
  onNavigate,
  worldTitle,
}: TemplateCommonProps & { readonly worldTitle?: string }): React.ReactElement {
  const L = makeL(locale);
  const playSound = useTemplateSound();
  const [scheme, setScheme] = useState<TouchControlSchemeId>(() => mapTouchTabToScheme(activeTab));

  useEffect(() => {
    if (activeTab) setScheme(mapTouchTabToScheme(activeTab));
  }, [activeTab]);

  return (
    <TemplateViewport inputMode={inputMode} narrow={narrow} mockPreset={mockPreset}>
      <VanillaScreenLayout
        title={
          worldTitle
            ? L(`选择触控方案 · ${worldTitle}`, `Touch Controls · ${worldTitle}`)
            : L('选择触控操作模式', 'Select Touch Controls')
        }
        onBack={() => onNavigate?.('/play/all')}
        footer={
          <div className="ore-t2-row" style={{ justifyContent: 'flex-end', width: '100%', gap: '1rem' }}>
            <Button variant="secondary" onClick={() => onNavigate?.('/play/all')}>
              {L('取消', 'Cancel')}
            </Button>
            <Button
              variant="primary"
              Icon="Checkmark"
              onClick={() => {
                playSound('random.click');
                onNavigate?.('/play/all');
              }}
            >
              {worldTitle ? L('确认并启动世界', 'Confirm & Play') : L('保存触控方案', 'Save Scheme')}
            </Button>
          </div>
        }
      >
        <ScrollView inputMode={inputMode} style={{ flex: 1, height: '100%' }}>
          <div className="ore-t2-world-form-stack">
            <Banner role="informative" icon="Information" disableSpacingTop>
              {L(
                '随时可以在「设置 → 触摸」中重新切换摇杆、十字准星或经典方向键布局。',
                'You can change Joystick, Crosshair, or Classic D-Pad controls anytime in Settings → Touch.',
              )}
            </Banner>
            <VideoPreview value={scheme} onChange={setScheme} />
          </div>
        </ScrollView>
      </VanillaScreenLayout>
    </TemplateViewport>
  );
}

export function PlayTouchControlSelectionTemplate(props: TemplateCommonProps): React.ReactElement {
  const L = makeL(props.locale);
  return (
    <TouchControlSelectionTemplate
      {...props}
      worldTitle={L('翡翠山谷生存', 'Emerald Valley Survival')}
    />
  );
}

/* ==================== 11. MobileDataBlockedModalTemplate ==================== */

export function MobileDataBlockedModalTemplate({
  mockPreset = 'default',
  inputMode = 'mouse',
  narrow = false,
  locale = 'zh_CN',
  onNavigate,
}: TemplateCommonProps): React.ReactElement {
  const L = makeL(locale);
  const playSound = useTemplateSound();

  return (
    <TemplateViewport inputMode={inputMode} narrow={narrow} mockPreset={mockPreset}>
      <div className="ore-t2-modal-stage-host" style={{ backgroundColor: '#1e1e1f' }}>
        <Modal contained onOverlayClick={() => onNavigate?.('/play/all')}>
          <Modal.Header onClose={() => onNavigate?.('/play/all')}>
            {L('已禁用移动数据网络', 'Mobile Data Blocked')}
          </Modal.Header>
          <Modal.Content>
            <Modal.Text>
              {L(
                '你当前未连接 Wi-Fi，且游戏设置禁止通过蜂窝移动数据下载内容或进行联机游戏。',
                'You are not connected to Wi-Fi and mobile data is currently disabled for downloads and online play.',
              )}
            </Modal.Text>
            <Link onClick={() => onNavigate?.('/oreui-settings/general')}>
              {L('前往通用设置开启移动数据', 'Open General Settings to allow Mobile Data')}
            </Link>
          </Modal.Content>
          <Modal.Buttons horizontal>
            <Button
              variant="primary"
              onClick={() => {
                playSound('random.click');
                onNavigate?.('/play/all');
              }}
            >
              {L('仅本次允许', 'Allow Once')}
            </Button>
            <Button variant="secondary" onClick={() => onNavigate?.('/play/all')}>
              {L('取消', 'Cancel')}
            </Button>
          </Modal.Buttons>
        </Modal>
      </div>
    </TemplateViewport>
  );
}

/* ==================== 12. RenderDistanceWarningModalTemplate ==================== */

export function RenderDistanceWarningModalTemplate({
  mockPreset = 'default',
  inputMode = 'mouse',
  narrow = false,
  locale = 'zh_CN',
  onNavigate,
}: TemplateCommonProps): React.ReactElement {
  const L = makeL(locale);
  const playSound = useTemplateSound();

  return (
    <TemplateViewport inputMode={inputMode} narrow={narrow} mockPreset={mockPreset}>
      <div className="ore-t2-modal-stage-host" style={{ backgroundColor: '#1e1e1f' }}>
        <Modal contained role="notice" onOverlayClick={() => onNavigate?.('/play/all')}>
          <Modal.Header role="notice" onClose={() => onNavigate?.('/play/all')}>
            {L('渲染距离过高警告', 'High Render Distance Warning')}
          </Modal.Header>
          <Modal.Content center>
            <Icon name="Warning" color="#ffe866" width="3.2rem" height="3.2rem" />
            <Modal.Text center>
              {L(
                '当前渲染距离（24 区块）超出了本设备的推荐上限（12 区块），可能会导致帧率下降、设备发热或闪退。',
                'Your current render distance (24 chunks) exceeds the recommended limit (12 chunks) for this device and may reduce frame rate.',
              )}
            </Modal.Text>
          </Modal.Content>
          <Modal.Buttons horizontal>
            <Button
              variant="primary"
              onClick={() => {
                playSound('random.click');
                onNavigate?.('/play/all');
              }}
            >
              {L('恢复推荐值 (12 区块)', 'Use Recommended (12)')}
            </Button>
            <Button variant="secondary" onClick={() => onNavigate?.('/play/all')}>
              {L('仍要继续', 'Keep Current')}
            </Button>
          </Modal.Buttons>
        </Modal>
      </div>
    </TemplateViewport>
  );
}
