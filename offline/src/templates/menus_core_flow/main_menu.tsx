import React, { useEffect, useState } from 'react';
import {
  Button,
  Divider,
  Icon,
  PaperDoll,
  PlayerAvatar,
  SquareIconButton,
  Typography,
} from '../../components/menus_core';
import {
  Banner,
  Card,
  Drawer,
  EmptyStateMessage,
  HeroMediaCard,
  InputLegend,
  LoadingSpinner,
  MarketplaceContentCard,
  Modal,
  ScrollView,
  SectionHeader,
  type MarketplaceItemData,
} from '../../components/menus_containers';
import {
  ASSETS,
  TemplateViewport,
  makeL,
  useTemplateSound,
  type TemplateCommonProps,
} from './shared';

export interface MainMenuTemplateProps extends TemplateCommonProps {
  readonly gamertag?: string;
  readonly unreadInboxCount?: number;
  readonly onlineFriendsCount?: number;
}

const DISCOVERY_ITEMS: readonly MarketplaceItemData[] = [
  {
    id: 'mp-1',
    title: 'Actions & Stuff 1.4',
    creator: 'Oreville Studios',
    imageSrc: ASSETS.screenshot2,
    rating: 4.9,
    priceCoins: 1690,
    isNew: true,
    isAddOn: true,
  },
  {
    id: 'mp-2',
    title: 'Better on Bedrock',
    creator: 'Poggy Studios',
    imageSrc: ASSETS.screenshot5,
    rating: 4.8,
    priceCoins: 1340,
    salePriceCoins: 990,
    saleCountdown: '2d 14h',
    isMarketplacePass: true,
  },
  {
    id: 'mp-3',
    title: 'Emerald Sky Kingdoms',
    creator: 'BlockWorks',
    imageSrc: ASSETS.screenshot3,
    rating: 4.7,
    priceCoins: 830,
    isMarketplacePass: true,
    customTopLeftBadge: 'WORLD',
  },
];

/**
 * T2 Template: `MainMenu` (`/main-menu`)
 * Aligned 1:1 with Official Bedrock 1.26.71 Ore UI Main Menu:
 * - Full-bleed cherry-blossom panorama background
 * - Top-right utility action cluster (Settings / Inbox with coral-red unread dot / Social `(2)`)
 * - Left vertical stack of primary/secondary menu buttons (`开始游戏 / 市场 / 更衣室 / 设置`)
 * - Bottom-right large PaperDoll character showcase with player gamertag floating badge
 * - Supports `activeTab`: `'default' | 'discovery-surface'` and all `mockPreset` variants
 */
export function MainMenuTemplate({
  activeTab,
  mockPreset = 'default',
  inputMode = 'mouse',
  narrow = false,
  locale = 'zh_CN',
  onNavigate,
  gamertag = 'SteveBuilder',
  unreadInboxCount,
  onlineFriendsCount,
}: MainMenuTemplateProps): React.ReactElement {
  const L = makeL(locale);
  const playSound = useTemplateSound();
  const isNarrow = narrow || mockPreset === 'narrow';
  const isEmpty = mockPreset === 'empty';
  const isError = mockPreset === 'error';
  const isPopulated = mockPreset === 'populated';

  const [showDiscovery, setShowDiscovery] = useState(activeTab === 'discovery-surface');
  const [socialOpen, setSocialOpen] = useState(false);
  const [inboxOpen, setInboxOpen] = useState(false);
  const [characterSkin, setCharacterSkin] = useState<'steve' | 'alex'>('steve');

  useEffect(() => {
    if (activeTab === 'discovery-surface') setShowDiscovery(true);
    else if (activeTab === 'default') setShowDiscovery(false);
  }, [activeTab]);

  const inboxCount = unreadInboxCount ?? (isEmpty ? 0 : isPopulated ? 7 : 4);
  const friendsCount = onlineFriendsCount ?? (isEmpty ? 0 : isPopulated ? 9 : 2);

  return (
    <TemplateViewport inputMode={inputMode} narrow={isNarrow} mockPreset={mockPreset}>
      <div className="ore-t2-mainmenu">
        <div className="ore-t2-panorama-bg" aria-hidden="true" />
        <div className="ore-t2-panorama-scrim ore-t2-panorama-scrim--mainmenu" aria-hidden="true" />

        <div className="ore-t2-mainmenu-layer">
          {/* Top-Right Official Utility Cluster: [Settings] [Inbox + Coral-Red Dot] [Friends (2)] */}
          <div className="ore-t2-mainmenu-topbar">
            <div className="ore-t2-mainmenu-top-actions">
              <SquareIconButton
                icon="Settings"
                variant="secondary"
                data-testid="main-menu-settings-button"
                narrationText={L('设置', 'Settings')}
                onClick={() => {
                  playSound('random.click');
                  onNavigate?.('/oreui-settings/accessibility');
                }}
              />

              <div className="ore-t2-mainmenu-inbox-wrap">
                <SquareIconButton
                  icon="Invite"
                  variant="secondary"
                  data-testid="main-menu-inbox-button"
                  narrationText={L('收件箱', 'Inbox')}
                  onClick={() => {
                    playSound('random.click');
                    setInboxOpen(true);
                  }}
                />
                {inboxCount > 0 && (
                  <span
                    className="ore-t2-coral-dot"
                    data-testid="main-menu-inbox-badge"
                    aria-label={L(`${inboxCount} 条未读消息`, `${inboxCount} unread messages`)}
                  />
                )}
              </div>

              <Button
                variant="secondary"
                Icon="Friends"
                data-testid="main-menu-social-button"
                className="ore-t2-mainmenu-social-btn"
                onClick={() => {
                  playSound('ui.drawer_open');
                  setSocialOpen(true);
                }}
              >
                ({friendsCount})
              </Button>
            </div>
          </div>

          <ScrollView inputMode={inputMode} style={{ flex: 1, minHeight: 0 }}>
            <div className="ore-t2-mainmenu-scroll-body">
              {/* Official Split Stage: Left Vertical Button Stack + Bottom-Right PaperDoll Showcase */}
              <div className="ore-t2-mainmenu-stage">
                <div className="ore-t2-mainmenu-left-col">
                  {isError && (
                    <div style={{ width: '100%' }}>
                      <Banner role="destructive" icon="Warning" disableSpacingTop>
                        {L(
                          '无法连接至在线探索与市场服务，请检查网络设置。',
                          'Unable to reach online Discovery & Marketplace services.',
                        )}
                      </Banner>
                    </div>
                  )}

                  <div className="ore-t2-mainmenu-buttons">
                    <Button
                      variant="hero"
                      fullWidth
                      data-testid="play-button"
                      onClick={() => {
                        playSound('random.click');
                        onNavigate?.('/play/all');
                      }}
                    >
                      {L('开始游戏', 'Play')}
                    </Button>

                    <Button
                      variant="secondary"
                      fullWidth
                      data-testid="animated-marketplace-button"
                      onClick={() => {
                        playSound('random.click');
                        onNavigate?.('/start-from-template/marketplace-pass');
                      }}
                    >
                      {L('市场', 'Marketplace')}
                    </Button>

                    <Button
                      variant="secondary"
                      fullWidth
                      data-testid="dressing-room-button"
                      onClick={() => {
                        playSound('random.click');
                        setCharacterSkin((prev) => (prev === 'steve' ? 'alex' : 'steve'));
                      }}
                    >
                      {L('更衣室', 'Dressing Room')}
                    </Button>

                    <Button
                      variant="secondary"
                      fullWidth
                      data-testid="main-menu-settings-stack-button"
                      onClick={() => {
                        playSound('random.click');
                        onNavigate?.('/oreui-settings/accessibility');
                      }}
                    >
                      {L('设置', 'Settings')}
                    </Button>
                  </div>
                </div>

                {/* Right PaperDoll Character Showcase with Player Gamertag Floating Badge */}
                <div className="ore-t2-mainmenu-doll-col">
                  <div className="ore-t2-mainmenu-doll">
                    <div className="ore-t2-mainmenu-nametag" data-testid="main-menu-gamertag">
                      {gamertag}
                    </div>
                    <PaperDoll
                      skinKey={characterSkin}
                      sizeInRem={isNarrow ? 18 : 30}
                      referenceHeightInRem={isNarrow ? 23 : 38}
                    />
                  </div>
                </div>
              </div>

              {/* Discovery Surface Reveal Section (activeTab === 'discovery-surface') */}
              {showDiscovery && (
                <div
                  className="ore-t2-discovery-panel"
                  data-testid="discovery-scroll-view-container"
                >
                  <SectionHeader
                    title={L('精选探索与市场通行证', 'Discovery & Marketplace Pass')}
                    description={L(
                      '发现每周全新世界模板、附加包与热门联机活动',
                      'Explore curated worlds, add-ons, and community events',
                    )}
                    action={
                      <Button
                        variant="secondary"
                        data-testid="banner-link"
                        onClick={() => onNavigate?.('/start-from-template/marketplace-pass')}
                      >
                        {L('浏览模板', 'Browse Templates')}
                      </Button>
                    }
                  />

                  {isError ? (
                    <EmptyStateMessage
                      title={L('探索内容加载失败', 'Discovery Failed to Load')}
                      text={L(
                        '无法拉取精选列表，请检查网络连接后重试。',
                        'Could not load discovery catalog. Check your internet connection and retry.',
                      )}
                      imgSrc={ASSETS.emptyStateArt}
                      buttons={[
                        {
                          label: L('重试', 'Retry'),
                          role: 'primary',
                          onClick: () => playSound('random.click'),
                        },
                      ]}
                    />
                  ) : isEmpty ? (
                    <div
                      style={{
                        display: 'flex',
                        alignItems: 'center',
                        justifyContent: 'center',
                        gap: '1rem',
                        padding: '2.4rem',
                      }}
                      data-testid="discovery-loading-spinner"
                    >
                      <LoadingSpinner sizeRem={2.4} />
                      <Typography type="body" variant="dimmer">
                        {L('正在准备个性化探索推荐…', 'Preparing discovery recommendations...')}
                      </Typography>
                    </div>
                  ) : (
                    <div
                      data-testid="discovery-layout-content"
                      style={{ display: 'flex', flexDirection: 'column', gap: '1.6rem' }}
                    >
                      <HeroMediaCard
                        title={L('Realms Plus 订阅福利', 'Realms Plus Subscription')}
                        subtitle={L('10人专属常驻服务器', '10-PLAYER DEDICATED REALM')}
                        description={L(
                          '包含 150+ 市场精选世界、材质包与附加包，好友可免费加入你的专属领域。',
                          'Includes 150+ Marketplace worlds, texture packs & add-ons. Friends play free.',
                        )}
                        imageSrc={ASSETS.realmsPlusBanner}
                        narrow={isNarrow}
                        collectionId="realms"
                        buttonProps={{
                          label: L('开始免费试用', 'Start Free Trial'),
                          role: 'primary',
                          onClick: () => onNavigate?.('/play/realms'),
                        }}
                      />

                      <div className="ore-t2-discovery-grid">
                        {DISCOVERY_ITEMS.map((item) => (
                          <MarketplaceContentCard
                            key={item.id}
                            item={item}
                            onClick={() => onNavigate?.('/start-from-template/marketplace-pass')}
                          />
                        ))}
                      </div>
                    </div>
                  )}
                </div>
              )}
            </div>
          </ScrollView>
        </div>

        {/* Social Friends Drawer */}
        <Drawer
          isOpen={socialOpen}
          anchor="right"
          onOverlayClick={() => setSocialOpen(false)}
          drawerContent={
            <div style={{ display: 'flex', flexDirection: 'column', height: '100%', padding: '1.2rem', gap: '1rem' }}>
              <div className="ore-t2-row" style={{ justifyContent: 'space-between' }}>
                <Typography type="header5A">{L(`社交 (${friendsCount})`, `Social (${friendsCount})`)}</Typography>
                <SquareIconButton icon="Cross" onClick={() => setSocialOpen(false)} />
              </div>
              <Divider />
              <div className="ore-t2-col" style={{ gap: '0.8rem', flex: 1 }}>
                {[
                  { name: 'AlexCrafter', status: L('正在玩 翡翠山谷 · 生存冒险', 'Playing Emerald Valley'), online: true },
                  { name: 'NoorArchitect', status: L('正在建造红石城堡', 'Building Redstone Castle'), online: true },
                  { name: 'KaiExplorer', status: L('离线', 'Offline'), online: false },
                ].map((f) => (
                  <Card key={f.name} role="neutral80">
                    <div className="ore-t2-row" style={{ padding: '0.8rem', gap: '0.8rem' }}>
                      <PlayerAvatar
                        src={`/profile-img/${f.name}`}
                        variant="medium"
                        status={f.online ? 'online' : 'offline'}
                        identityBadge="xbox"
                      />
                      <div style={{ flex: 1, minWidth: 0 }}>
                        <Typography type="bodySmall" overflowEllipsis>
                          {f.name}
                        </Typography>
                        <Typography type="captionShort" variant="dimmer" overflowEllipsis>
                          {f.status}
                        </Typography>
                      </div>
                    </div>
                  </Card>
                ))}
              </div>
            </div>
          }
        />

        {/* Inbox Modal */}
        <Modal open={inboxOpen} contained onOverlayClick={() => setInboxOpen(false)}>
          <Modal.Header onClose={() => setInboxOpen(false)}>
            {L('收件箱', 'Inbox')}
          </Modal.Header>
          <Modal.Content>
            <div className="ore-t2-row" style={{ gap: '0.8rem' }}>
              <Icon name="RealmsStories" />
              <Typography type="body">
                {L(
                  '您有 4 条未读消息与 1 条 Realms 动态等待查看。',
                  'You have 4 unread messages and 1 Realms update waiting.',
                )}
              </Typography>
            </div>
          </Modal.Content>
          <Modal.Buttons horizontal>
            <Button
              variant="primary"
              onClick={() => {
                setInboxOpen(false);
                onNavigate?.('/inbox/news');
              }}
            >
              {L('打开收件箱', 'Open Inbox')}
            </Button>
            <Button variant="secondary" onClick={() => setInboxOpen(false)}>
              {L('关闭', 'Close')}
            </Button>
          </Modal.Buttons>
        </Modal>

        <InputLegend
          contained
          enableMouseInputLegend={false}
          inputMode={inputMode}
          left={[
            { button: 'A', label: L('选择', 'Select') },
            { button: 'Y', label: L('切换探索面板', 'Toggle Discovery'), onClick: () => setShowDiscovery((v) => !v) },
          ]}
          right={[
            { button: 'X', label: L('好友', 'Friends'), onClick: () => setSocialOpen((v) => !v) },
          ]}
        />
      </div>
    </TemplateViewport>
  );
}
