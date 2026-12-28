/* ==========================================================================
 * Bedrock 1.26.71 Ore UI — Realms Hub, Slots, Storage, Upload, Guides & Preview
 * Implements 7 / 40 verified Realms T2 screen templates:
 *   1. realms_choose_realm
 *   2. realms_help_guides
 *   3. realms_upload_world
 *   4. realms_hub (unified ?tab= & ?item= navigation tree)
 *   5. realms_storage
 *   6. realms_choose_slot
 *   7. realms_create_preview_single_subscription
 * ========================================================================== */

import React, { useEffect, useState } from 'react';
import { resolveOreUrl } from '../../core/assets';
import {
  BaseTextField,
  Button,
  Checkbox,
  Dropdown,
  Icon,
  Image,
  NineSliceButton,
  OptionPanel,
  PanelWithAction,
  PlayerAvatar,
  ProfanityFilteredTextField,
  QRCode,
  Slider,
  Spacing,
  Switch,
  Toggles,
  Typography,
  VanillaScreenLayout,
} from '../../components/menus_core';
import {
  Banner,
  CountBadge,
  DescriptionList,
  EmptyStateMessage,
  InputLegend,
  Modal,
  NavigationBarLayout,
  PlayerCountBadge,
  ProgressBar,
  ScrollView,
  SectionHeader,
  SemanticListItem,
  SideMenu,
  SpecializedModals,
  TabBar,
  Tag,
  WorldCard,
  WorldListItem,
} from '../../components/menus_containers';
import {
  isPresetEmpty,
  isPresetError,
  MOCK_ADMIN_LOGS,
  MOCK_BACKUP_SAVES,
  MOCK_HELP_GUIDES,
  MOCK_LOCAL_WORLDS,
  MOCK_PREVIEW_REALMS,
  MOCK_REALM_MEMBERS,
  MOCK_REALM_SLOTS,
  MOCK_REALM_STORIES,
  MOCK_REALMS,
  MOCK_TIMELINE_SESSIONS,
  REALMS_ASSETS,
  type MockBackupSave,
  type MockRealmSlot,
} from './mock_data';
import {
  isEffectiveNarrow,
  RealmsBrandBadge,
  RealmsErrorPanel,
  RealmsInlineToast,
  RealmsScreenShell,
  useRealmsSound,
  type RealmsTemplateProps,
} from './shared';

/* ==================== 1. ChooseRealm (/realms-choose-realm/:tab) ==================== */

export function ChooseRealmTemplate({ ctx }: RealmsTemplateProps): React.ReactElement {
  const sfx = useRealmsSound();
  const narrow = isEffectiveNarrow(ctx);
  const initialTab =
    ctx.activeTab === 'preview-realms' || ctx.variant === 'preview-realms'
      ? 'preview-realms'
      : 'realm-subscriptions';
  const [tab, setTab] = useState<'realm-subscriptions' | 'preview-realms'>(initialTab);
  const [selectedId, setSelectedId] = useState<string>(MOCK_REALMS[0].id);
  const [toast, setToast] = useState<string | null>(null);

  useEffect(() => {
    if (ctx.activeTab === 'preview-realms' || ctx.variant === 'preview-realms') {
      setTab('preview-realms');
    } else if (ctx.activeTab === 'realm-subscriptions' || ctx.variant === 'realm-subscriptions') {
      setTab('realm-subscriptions');
    }
  }, [ctx.activeTab, ctx.variant]);

  const list = isPresetEmpty(ctx.mockPreset)
    ? []
    : tab === 'preview-realms'
      ? MOCK_PREVIEW_REALMS
      : MOCK_REALMS;

  return (
    <RealmsScreenShell ctx={ctx}>
      <VanillaScreenLayout
        title="选择目标领域"
        onBack={() => {
          sfx.click();
          ctx.onNavigate?.('/play');
        }}
        navbarRight={<RealmsBrandBadge tier={tab === 'preview-realms' ? 'preview' : 'plus'} />}
        footer={
          <div className="ore-realms-row-between" style={{ width: '100%', padding: '0.6rem 1.4rem' }}>
            <Typography type="captionShort" variant="dimmer">
              选择要上传世界或创建测试服的 Realms 订阅
            </Typography>
            <NineSliceButton
              variant="primary"
              realms
              disabled={list.length === 0}
              onClick={() => {
                sfx.click();
                setToast(`已选定领域 ${selectedId}，正在前往槽位选择...`);
                ctx.onNavigate?.(`/realms-choose-slot/${selectedId}`);
              }}
            >
              继续选择世界槽位
            </NineSliceButton>
          </div>
        }
      >
        <div style={{ padding: '1rem 1.6rem 0 1.6rem', backgroundColor: '#242425', borderBottom: '0.2rem solid #1e1e1f' }}>
          <TabBar
            value={tab}
            onChange={(v) => setTab(v as 'realm-subscriptions' | 'preview-realms')}
            inputMode={ctx.inputMode}
            collectionId="realms"
            tabs={[
              { value: 'realm-subscriptions', label: '正式领域订阅', icon: 'RealmsSwirl', badgeCount: MOCK_REALMS.length },
              { value: 'preview-realms', label: 'Preview / Beta 领域', icon: 'Cloud', badgeCount: MOCK_PREVIEW_REALMS.length },
            ]}
          />
        </div>

        {isPresetError(ctx.mockPreset) ? (
          <RealmsErrorPanel
            title="获取领域列表失败"
            description="realmsListFacet 返回网络超时，无法加载您的 Realms 订阅列表。"
            onRetry={() => setToast('已重新请求 realmsListFacet')}
            onBack={() => ctx.onNavigate?.('/play')}
          />
        ) : (
          <ScrollView inputMode={ctx.inputMode} style={{ flex: 1 }}>
            <div className={['ore-realms-page-pad', narrow ? 'ore-realms-page-pad--narrow' : ''].join(' ')}>
              <RealmsInlineToast message={toast} onDismiss={() => setToast(null)} />

              {list.length === 0 ? (
                <EmptyStateMessage
                  title={tab === 'preview-realms' ? '尚未配对 Preview 测试领域' : '当前账户暂无可用 Realms 订阅'}
                  text={
                    tab === 'preview-realms'
                      ? '每位正式 Realms 订阅服主均可免费激活一个专属 Preview 测试领域，用于体验快照新特性。'
                      : '立即订阅 Realms Core 或 Realms Plus，即可创建专属 24/7 云端私人服务器。'
                  }
                  imgSrc={REALMS_ASSETS.realmsEmpty}
                  collectionId="realms"
                  buttons={[
                    {
                      label: tab === 'preview-realms' ? '创建 Preview 测试服' : '查看 Realms 方案',
                      role: 'primary',
                      onClick: () =>
                        ctx.onNavigate?.(
                          tab === 'preview-realms'
                            ? '/realms-create-preview-with-only-one-subscription'
                            : '/realms-plan-picker-v2',
                        ),
                    },
                  ]}
                />
              ) : (
                <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
                  {list.map((realm) => {
                    const isSelected = selectedId === realm.id;
                    return (
                      <SemanticListItem
                        key={realm.id}
                        role={isSelected ? 'primary' : 'neutral'}
                        tall
                        collectionId="realms"
                      >
                        <SemanticListItem.Action
                          onClick={() => {
                            sfx.click();
                            setSelectedId(realm.id);
                          }}
                        >
                          <SemanticListItem.Cell>
                            <img
                              src={resolveOreUrl(realm.thumbnail)}
                              alt={realm.name}
                              style={{
                                width: '8.4rem',
                                height: '4.8rem',
                                objectFit: 'cover',
                                border: '0.2rem solid #1e1e1f',
                              }}
                            />
                          </SemanticListItem.Cell>
                          <SemanticListItem.Main>
                            <div className="ore-realms-row-wrap">
                              <Typography type="header5B">{realm.name}</Typography>
                              <Tag role={realm.tier === 'plus' ? 'primaryTint' : 'neutral80'} collectionId="realms">
                                {realm.isPreview ? 'Preview' : realm.tier === 'plus' ? 'Realms Plus' : 'Realms Core'}
                              </Tag>
                              {realm.isHardcore && <Tag role="destructiveTint">极限模式</Tag>}
                            </div>
                            <Typography type="captionShort" variant="dimmer">
                              当前槽位：{realm.slotName} · 服主：{realm.ownerName} · 剩余 {realm.daysLeft} 天
                            </Typography>
                          </SemanticListItem.Main>
                          <SemanticListItem.Cell>
                            <PlayerCountBadge amountOfPlayersOnline={realm.activePlayers} capacity={realm.maxPlayers} />
                          </SemanticListItem.Cell>
                        </SemanticListItem.Action>
                      </SemanticListItem>
                    );
                  })}
                </div>
              )}
            </div>
          </ScrollView>
        )}
      </VanillaScreenLayout>
    </RealmsScreenShell>
  );
}

/* ==================== 2. RealmsHelpGuides (/realms-help-guides) ==================== */

export function RealmsHelpGuidesTemplate({ ctx }: RealmsTemplateProps): React.ReactElement {
  const sfx = useRealmsSound();
  const narrow = isEffectiveNarrow(ctx);
  const validValues = MOCK_HELP_GUIDES.map((g) => g.value);
  const initialGuide =
    ctx.variant && validValues.includes(ctx.variant as (typeof validValues)[number])
      ? (ctx.variant as (typeof validValues)[number])
      : 'changingWorld';
  const [selectedGuide, setSelectedGuide] = useState(initialGuide);

  useEffect(() => {
    if (ctx.variant && validValues.includes(ctx.variant as (typeof validValues)[number])) {
      setSelectedGuide(ctx.variant as (typeof validValues)[number]);
    }
  }, [ctx.variant]);

  const active = MOCK_HELP_GUIDES.find((g) => g.value === selectedGuide) ?? MOCK_HELP_GUIDES[0];

  return (
    <RealmsScreenShell ctx={ctx}>
      <VanillaScreenLayout
        title="Realms 使用帮助与指南"
        onBack={() => {
          sfx.click();
          ctx.onNavigate?.('/realms/realm-1/hub?tab=Settings&item=Learn%20More');
        }}
        navbarRight={<RealmsBrandBadge tier="plus" label="帮助中心" />}
      >
        <div className={['ore-realms-hub-shell', narrow ? 'ore-realms-hub-shell--narrow' : ''].join(' ')}>
          <div className={['ore-realms-hub-sidebar-col', narrow ? 'ore-realms-hub-sidebar-col--narrow' : ''].join(' ')}>
            <SideMenu
              narrow={narrow}
              header={<Typography type="header5B">指南目录 (6 篇)</Typography>}
              collectionId="realms"
            >
              <SideMenu.ItemList>
                {MOCK_HELP_GUIDES.map((guide) => (
                  <SideMenu.ListItem
                    key={guide.value}
                    label={guide.label}
                    subtitle={guide.badge}
                    icon={guide.value === 'editor' || guide.value === 'liveMetrics' ? 'Settings' : 'DocsPage'}
                    selected={selectedGuide === guide.value}
                    onClick={() => {
                      sfx.click();
                      setSelectedGuide(guide.value);
                    }}
                  />
                ))}
              </SideMenu.ItemList>
            </SideMenu>
          </div>

          <div className="ore-realms-hub-main">
            <ScrollView inputMode={ctx.inputMode} style={{ flex: 1 }}>
              <div className={['ore-realms-page-pad', narrow ? 'ore-realms-page-pad--narrow' : ''].join(' ')}>
                <div className="ore-realms-box ore-realms-box--purple">
                  <div className="ore-realms-row-between">
                    <Typography type="header3">{active.label}</Typography>
                    {active.badge && (
                      <Tag role="primaryTint" bordered collectionId="realms">
                        {active.badge}
                      </Tag>
                    )}
                  </div>
                  <Typography type="body" variant="dimmer">
                    {active.summary}
                  </Typography>
                </div>

                <div className="ore-realms-box">
                  {active.paragraphs.map((p, idx) => (
                    <Typography key={idx} type="body">
                      {p}
                    </Typography>
                  ))}
                </div>

                <SectionHeader title="实用小贴士" />
                <div style={{ display: 'flex', flexDirection: 'column', gap: '0.8rem' }}>
                  {active.tips.map((tip, idx) => (
                    <SemanticListItem key={idx} small role="neutral80" collectionId="realms">
                      <SemanticListItem.Icon icon="Checkmark" sizeRem={1.8} />
                      <SemanticListItem.Main>
                        <Typography type="bodySmall">{tip}</Typography>
                      </SemanticListItem.Main>
                    </SemanticListItem>
                  ))}
                </div>
              </div>
            </ScrollView>
          </div>
        </div>
      </VanillaScreenLayout>
    </RealmsScreenShell>
  );
}

/* ==================== 3. RealmsUploadWorld (/realms/:realmId/upload-world) ==================== */

export function RealmsUploadWorldTemplate({ ctx }: RealmsTemplateProps): React.ReactElement {
  const sfx = useRealmsSound();
  const narrow = isEffectiveNarrow(ctx);
  const [selectedWorldId, setSelectedWorldId] = useState<string>(MOCK_LOCAL_WORLDS[0].id);
  const [uploadProgress, setUploadProgress] = useState<number | null>(null);
  const [toast, setToast] = useState<string | null>(null);

  const worlds = isPresetEmpty(ctx.mockPreset) ? [] : MOCK_LOCAL_WORLDS;
  const selectedWorld = worlds.find((w) => w.id === selectedWorldId) ?? worlds[0];

  return (
    <RealmsScreenShell ctx={ctx}>
      <NavigationBarLayout
        onBackButton={() => {
          sfx.click();
          ctx.onNavigate?.('/realms/realm-1/hub?tab=World&item=Slots');
        }}
        center={<Typography type="header5A">上传本地世界至「星辉筑梦领域」</Typography>}
        right={<RealmsBrandBadge tier="plus" label="槽位 1 替换" />}
        collectionId="realms"
        footer={
          <div className="ore-realms-row-between" style={{ width: '100%', padding: '0.6rem 1.4rem' }}>
            <Typography type="captionShort" variant="dimmer">
              {selectedWorld ? `已选择：${selectedWorld.title} (${selectedWorld.sizeText})` : '请选择要上传的本地存档'}
            </Typography>
            <NineSliceButton
              variant="primary"
              realms
              disabled={!selectedWorld}
              onClick={() => {
                sfx.click();
                setUploadProgress(68);
              }}
            >
              上传并替换当前槽位
            </NineSliceButton>
          </div>
        }
      >
        {isPresetError(ctx.mockPreset) ? (
          <RealmsErrorPanel
            title="世界上传服务暂时不可用"
            description="无法连接云端存档传输节点（worldTransfer），请检查本地存档完整性后重试。"
            onRetry={() => setToast('已重新检查本地世界与云端传输通道')}
            onBack={() => ctx.onNavigate?.('/realms/realm-1/hub?tab=World&item=Slots')}
          />
        ) : (
          <ScrollView inputMode={ctx.inputMode} style={{ flex: 1 }}>
            <div className={['ore-realms-page-pad', narrow ? 'ore-realms-page-pad--narrow' : ''].join(' ')}>
              <RealmsInlineToast message={toast} onDismiss={() => setToast(null)} />
              <Banner role="notice" icon="Warning" collectionId="realms">
                <Banner.Text>
                  上传本地世界将替换「世界槽位 1 · 翡翠山谷主城」当前运行存档。系统将在上传前自动备份原云端存档，您可随时从「存档备份」恢复。
                </Banner.Text>
              </Banner>

              {worlds.length === 0 ? (
                <EmptyStateMessage
                  title="未找到可上传的本地世界"
                  text="您的设备本地暂无存档，请先在主菜单“创建新世界”后再上传至 Realms。"
                  imgSrc={REALMS_ASSETS.noWorldsArt}
                  collectionId="realms"
                />
              ) : (
                <div
                  style={{
                    display: 'grid',
                    gridTemplateColumns: narrow ? '1fr' : 'repeat(3, minmax(0, 1fr))',
                    gap: '1.2rem',
                  }}
                >
                  {worlds.map((w) =>
                    narrow ? (
                      <WorldListItem
                        key={w.id}
                        title={w.title}
                        subtitle={w.version}
                        dateText={w.dateText}
                        sizeText={w.sizeText}
                        gameMode={w.gameMode}
                        isHardcore={w.isHardcore}
                        isExperimental={w.isExperimental}
                        imageSrc={w.imageSrc}
                        forcedState={selectedWorldId === w.id ? 'focused' : 'default'}
                        collectionId="realms"
                        onWorldClick={() => {
                          sfx.click();
                          setSelectedWorldId(w.id);
                        }}
                        onEdit={() => {
                          sfx.click();
                          setSelectedWorldId(w.id);
                          setUploadProgress(42);
                        }}
                      />
                    ) : (
                      <WorldCard
                        key={w.id}
                        title={w.title}
                        subtitle={w.version}
                        dateText={w.dateText}
                        sizeText={w.sizeText}
                        gameMode={w.gameMode}
                        isHardcore={w.isHardcore}
                        isExperimental={w.isExperimental}
                        imageSrc={w.imageSrc}
                        forcedState={selectedWorldId === w.id ? 'focused' : 'default'}
                        collectionId="realms"
                        onWorldClick={() => {
                          sfx.click();
                          setSelectedWorldId(w.id);
                        }}
                        onEdit={() => {
                          sfx.click();
                          setSelectedWorldId(w.id);
                          setUploadProgress(42);
                        }}
                      />
                    ),
                  )}
                </div>
              )}
            </div>
          </ScrollView>
        )}

        {uploadProgress !== null && (
          <Modal contained overlayRole="realms" collectionId="realms">
            <Modal.Header hideCloseButton collectionId="realms">
              正在上传世界至 Realms 云端
            </Modal.Header>
            <Modal.Content>
              <Modal.Text>
                正在打包并传输「{selectedWorld?.title ?? '本地世界'}」及关联资源包...
              </Modal.Text>
              <Modal.Progress percentage={uploadProgress} label="上传进度 (33.1 MB / 48.6 MB)" />
            </Modal.Content>
            <Modal.Buttons horizontal>
              <Button
                variant="primary"
                onClick={() => {
                  sfx.click();
                  setUploadProgress(null);
                  setToast(`「${selectedWorld?.title ?? '世界'}」已成功上传至星辉筑梦领域！`);
                }}
              >
                模拟上传完成
              </Button>
              <Button
                variant="secondary"
                data-testid="realms-progress-modal-cancel-button"
                onClick={() => {
                  sfx.click();
                  setUploadProgress(null);
                  setToast('已取消世界上传');
                }}
              >
                取消上传
              </Button>
            </Modal.Buttons>
          </Modal>
        )}
      </NavigationBarLayout>
    </RealmsScreenShell>
  );
}

/* ==================== 4. RealmsHub (/realms/:realmId/hub) ==================== */

type HubTopTab = 'Community' | 'Timeline' | 'World' | 'Settings';
type HubSideItem =
  | 'StoryFeed'
  | 'Members'
  | 'AdminLog'
  | 'Slots'
  | 'Saves'
  | 'RealmInfo'
  | 'Hub'
  | 'Server'
  | 'Subscription'
  | 'Learn More';

function parseHubSelection(activeTab?: string, variant?: string): { tab: HubTopTab; item: HubSideItem } {
  const token = (variant ?? activeTab ?? '').trim();
  const clean = token.replace(/^(tab|item):/i, '');
  switch (clean) {
    case 'StoryFeed':
    case 'Community':
      return { tab: 'Community', item: 'StoryFeed' };
    case 'Members':
      return { tab: 'Community', item: 'Members' };
    case 'AdminLog':
      return { tab: 'Community', item: 'AdminLog' };
    case 'Timeline':
      return { tab: 'Timeline', item: 'StoryFeed' };
    case 'World':
    case 'Slots':
      return { tab: 'World', item: 'Slots' };
    case 'Saves':
      return { tab: 'World', item: 'Saves' };
    case 'Settings':
    case 'RealmInfo':
      return { tab: 'Settings', item: 'RealmInfo' };
    case 'Hub':
      return { tab: 'Settings', item: 'Hub' };
    case 'Server':
      return { tab: 'Settings', item: 'Server' };
    case 'Subscription':
      return { tab: 'Settings', item: 'Subscription' };
    case 'Learn More':
      return { tab: 'Settings', item: 'Learn More' };
    default:
      return { tab: 'Community', item: 'StoryFeed' };
  }
}

export function RealmsHubTemplate({ ctx }: RealmsTemplateProps): React.ReactElement {
  const sfx = useRealmsSound();
  const narrow = isEffectiveNarrow(ctx);
  const initialSel = parseHubSelection(ctx.activeTab, ctx.variant);

  const [topTab, setTopTab] = useState<HubTopTab>(initialSel.tab);
  const [sideItem, setSideItem] = useState<HubSideItem>(initialSel.item);
  const [realmOpen, setRealmOpen] = useState(true);
  const [realmName, setRealmName] = useState(MOCK_REALMS[0].name);
  const [realmDesc, setRealmDesc] = useState(MOCK_REALMS[0].description);
  const [memberSearch, setMemberSearch] = useState('');
  const [renderDist, setRenderDist] = useState(12);
  const [simDist, setSimDist] = useState(8);
  const [serverMode, setServerMode] = useState<'play' | 'editor'>('play');
  const [activeSlot, setActiveSlot] = useState(0);
  const [saves, setSaves] = useState<readonly MockBackupSave[]>(MOCK_BACKUP_SAVES);
  const [renameTarget, setRenameTarget] = useState<MockBackupSave | null>(null);
  const [renameValue, setRenameValue] = useState('');
  const [restoreTarget, setRestoreTarget] = useState<MockBackupSave | null>(null);
  const [deleteTarget, setDeleteTarget] = useState<MockBackupSave | null>(null);
  const [storiesEnabled, setStoriesEnabled] = useState(true);
  const [eventsEnabled, setEventsEnabled] = useState(true);
  const [coordsEnabled, setCoordsEnabled] = useState(true);
  const [likedIds, setLikedIds] = useState<Record<string, boolean>>({ 'story-1': true, 'story-event-1': true });
  const [adminLogFilter, setAdminLogFilter] = useState<'all' | 'world' | 'member' | 'realm' | 'moderation'>('all');
  const [toast, setToast] = useState<string | null>(null);

  useEffect(() => {
    const parsed = parseHubSelection(ctx.activeTab, ctx.variant);
    if (ctx.activeTab || ctx.variant) {
      setTopTab(parsed.tab);
      setSideItem(parsed.item);
    }
  }, [ctx.activeTab, ctx.variant]);

  const handleTopTabChange = (next: string): void => {
    const t = next as HubTopTab;
    setTopTab(t);
    if (t === 'Community') setSideItem('StoryFeed');
    else if (t === 'World') setSideItem('Slots');
    else if (t === 'Settings') setSideItem('RealmInfo');
  };

  const sidebarItems: readonly { value: HubSideItem; label: string; icon: 'RealmsStories' | 'Friends' | 'DocsPage' | 'World' | 'Backup' | 'Information' | 'Settings' | 'Shop' | 'QuestionMark'; badge?: number }[] =
    topTab === 'Community'
      ? [
          { value: 'StoryFeed', label: '领域故事动态', icon: 'RealmsStories', badge: 2 },
          { value: 'Members', label: '成员名单', icon: 'Friends', badge: MOCK_REALM_MEMBERS.length },
          { value: 'AdminLog', label: '管理员日志', icon: 'DocsPage' },
        ]
      : topTab === 'World'
        ? [
            { value: 'Slots', label: '世界槽位', icon: 'World', badge: 3 },
            { value: 'Saves', label: '存档与云备份', icon: 'Backup', badge: saves.length },
          ]
        : topTab === 'Settings'
          ? [
              { value: 'RealmInfo', label: '领域资料与状态', icon: 'Information' },
              { value: 'Hub', label: '社区与故事偏好', icon: 'RealmsStories' },
              { value: 'Server', label: '服务器性能与模式', icon: 'Settings' },
              { value: 'Subscription', label: '订阅与账单', icon: 'Shop' },
              { value: 'Learn More', label: '帮助与使用指南', icon: 'QuestionMark' },
            ]
          : [];

  const filteredMembers = MOCK_REALM_MEMBERS.filter((m) =>
    m.gamertag.toLowerCase().includes(memberSearch.trim().toLowerCase()),
  );

  return (
    <RealmsScreenShell ctx={ctx}>
      <NavigationBarLayout
        onBackButton={() => {
          sfx.click();
          ctx.onNavigate?.('/play');
        }}
        center={
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.8rem' }}>
            <Icon name="RealmsSwirl" color="#ac90f3" width="2.2rem" height="2.2rem" />
            <Typography type="header5A">{realmName}</Typography>
            <span
              className={[
                'ore-realms-status-dot',
                realmOpen ? 'ore-realms-status-dot--open' : 'ore-realms-status-dot--closed',
              ].join(' ')}
              title={realmOpen ? '领域运行中' : '领域已关闭'}
            />
          </div>
        }
        right={
          <div className="ore-realms-row-wrap">
            <PlayerCountBadge amountOfPlayersOnline={3} capacity={10} />
            <NineSliceButton
              variant="primary"
              realms
              minWidth="10rem"
              onClick={() => {
                sfx.click();
                setToast(`正在加入「${realmName}」...`);
                ctx.onNavigate?.('/realms-join-from-backend-transient/realm-1/0');
              }}
            >
              开始游玩
            </NineSliceButton>
          </div>
        }
        collectionId="realms"
      >
        {/* Top Realms Hub TabBar */}
        <div style={{ padding: '0.8rem 1.4rem 0 1.4rem', backgroundColor: '#242425', borderBottom: '0.2rem solid #1e1e1f' }}>
          <TabBar
            value={topTab}
            onChange={handleTopTabChange}
            inputMode={ctx.inputMode}
            collectionId="realms"
            tabs={[
              { value: 'Community', label: '社区', icon: 'RealmsStories', badgeCount: 2 },
              { value: 'Timeline', label: '时间线', icon: 'Time' },
              { value: 'World', label: '世界', icon: 'World' },
              { value: 'Settings', label: '设置', icon: 'Settings' },
            ]}
          />
        </div>

        {isPresetError(ctx.mockPreset) ? (
          <RealmsErrorPanel
            title="Realms Hub 数据加载异常"
            description="realmsWorldContextQueries 返回错误，暂时无法读取领域详情或管理员权限。"
            onRetry={() => setToast('已重新同步 Realms Hub 上下文')}
            onBack={() => ctx.onNavigate?.('/play')}
          />
        ) : (
          <div className={['ore-realms-hub-shell', narrow ? 'ore-realms-hub-shell--narrow' : ''].join(' ')}>
            {sidebarItems.length > 0 && (
              <div className={['ore-realms-hub-sidebar-col', narrow ? 'ore-realms-hub-sidebar-col--narrow' : ''].join(' ')}>
                <SideMenu
                  narrow={narrow}
                  collectionId="realms"
                  header={
                    <div style={{ display: 'flex', alignItems: 'center', gap: '0.6rem' }}>
                      <RealmsBrandBadge tier="plus" label="Realms Plus" />
                    </div>
                  }
                >
                  <SideMenu.ItemList>
                    {sidebarItems.map((it) => (
                      <SideMenu.ListItem
                        key={it.value}
                        label={it.label}
                        icon={it.icon}
                        badgeCount={it.badge}
                        selected={sideItem === it.value}
                        onClick={() => {
                          sfx.click();
                          setSideItem(it.value);
                        }}
                      />
                    ))}
                  </SideMenu.ItemList>
                </SideMenu>
              </div>
            )}

            <div className="ore-realms-hub-main">
              <ScrollView inputMode={ctx.inputMode} style={{ flex: 1 }}>
                <div className={['ore-realms-page-pad', narrow ? 'ore-realms-page-pad--narrow' : ''].join(' ')}>
                  <RealmsInlineToast message={toast} onDismiss={() => setToast(null)} />

                  {/* === COMMUNITY -> STORY FEED === */}
                  {topTab === 'Community' && sideItem === 'StoryFeed' && (
                    <>
                      <div className="ore-realms-row-between">
                        <SectionHeader
                          title="领域故事动态 (StoryFeed)"
                          description="来自「星辉筑梦领域」成员的最新截图、建筑日志与里程碑事件"
                        />
                        <div className="ore-realms-row-wrap">
                          <NineSliceButton
                            variant="primary"
                            realms
                            Icon="Plus"
                            onClick={() => {
                              sfx.click();
                              ctx.onNavigate?.('/realms-new-story/realm-1');
                            }}
                          >
                            发布新动态
                          </NineSliceButton>
                          <Button
                            variant="secondary"
                            Icon="Settings"
                            onClick={() => {
                              sfx.click();
                              ctx.onNavigate?.('/moderate-realms-feed/realm-1');
                            }}
                          >
                            审核队列
                          </Button>
                        </div>
                      </div>

                      {isPresetEmpty(ctx.mockPreset) ? (
                        <EmptyStateMessage
                          title="动态流还是空的"
                          text="快来分享你在「翡翠山谷主城」的第一张冒险截图吧！"
                          imgSrc={REALMS_ASSETS.realmsEmpty}
                          collectionId="realms"
                        />
                      ) : (
                        MOCK_REALM_STORIES.map((story) => {
                          const liked = Boolean(likedIds[story.id]);
                          return (
                            <div
                              key={story.id}
                              className={[
                                'ore-realms-story-card',
                                story.isMilestoneEvent ? 'ore-realms-story-card--milestone' : '',
                              ].join(' ')}
                            >
                              <div className="ore-realms-story-header">
                                <div className="ore-realms-story-author">
                                  <PlayerAvatar src={story.authorAvatar} status="online" variant="medium" />
                                  <div>
                                    <div className="ore-realms-row-wrap">
                                      <Typography type="header5B">{story.authorGamertag}</Typography>
                                      {story.milestoneBadge && (
                                        <Tag role="primaryTint" bordered collectionId="realms">
                                          {story.milestoneBadge}
                                        </Tag>
                                      )}
                                      {story.isNew && <Tag role="primary">NEW</Tag>}
                                    </div>
                                    <Typography type="captionShort" variant="dimmer">
                                      {story.timeAgo}
                                    </Typography>
                                  </div>
                                </div>
                              </div>
                              <div className="ore-realms-story-body">
                                <Typography type="body">{story.body}</Typography>
                                {story.image && (
                                  <div className="ore-realms-story-media">
                                    <img src={resolveOreUrl(story.image)} alt={story.authorGamertag} />
                                  </div>
                                )}
                              </div>
                              <div className="ore-realms-story-footer">
                                <div className="ore-realms-story-actions">
                                  <button
                                    type="button"
                                    className={['ore-realms-reaction-btn', liked ? 'ore-realms-reaction-btn--liked' : ''].join(' ')}
                                    onClick={() => {
                                      sfx.click();
                                      setLikedIds((prev) => ({ ...prev, [story.id]: !prev[story.id] }));
                                    }}
                                  >
                                    <Icon name={liked ? 'HeartActive' : 'Heart'} width="1.6rem" height="1.6rem" color={liked ? '#fb95e2' : '#ffffff'} />
                                    <span>{story.likes + (liked && !story.liked ? 1 : !liked && story.liked ? -1 : 0)}</span>
                                  </button>
                                  <button
                                    type="button"
                                    className="ore-realms-reaction-btn"
                                    onClick={() => {
                                      sfx.click();
                                      ctx.onNavigate?.(`/realms-story-comments/${story.id}/realm-1`);
                                    }}
                                  >
                                    <Icon name="Comment" width="1.6rem" height="1.6rem" />
                                    <span>{story.commentCount} 条评论</span>
                                  </button>
                                </div>
                                <Button
                                  variant="secondary"
                                  onClick={() => {
                                    sfx.click();
                                    ctx.onNavigate?.(`/realms-stories-report-feed-item/story/realm-1`);
                                  }}
                                >
                                  举报
                                </Button>
                              </div>
                            </div>
                          );
                        })
                      )}
                    </>
                  )}

                  {/* === COMMUNITY -> MEMBERS === */}
                  {topTab === 'Community' && sideItem === 'Members' && (
                    <>
                      <div className="ore-realms-row-between">
                        <SectionHeader
                          title={`领域成员 (${MOCK_REALM_MEMBERS.length})`}
                          description="管理好友邀请、游戏内权限与领域管理员角色"
                        />
                        <div className="ore-realms-row-wrap">
                          <NineSliceButton
                            variant="primary"
                            realms
                            Icon="AddPlayer"
                            data-testid="invite-members-button"
                            onClick={() => {
                              sfx.click();
                              ctx.onNavigate?.('/realms/realm-1/members/invite');
                            }}
                          >
                            邀请成员
                          </NineSliceButton>
                          <Button
                            variant="secondary"
                            Icon="Settings"
                            data-testid="manage-members-button"
                            onClick={() => {
                              sfx.click();
                              ctx.onNavigate?.('/realms/realm-1/member-settings');
                            }}
                          >
                            成员设置
                          </Button>
                        </div>
                      </div>

                      <BaseTextField
                        data-testid="member-search-field-id"
                        placeholder="搜索玩家代号（如 SteveBuilder、AlexCrafter）..."
                        placeholderIcon="Search"
                        value={memberSearch}
                        onChange={setMemberSearch}
                        clearable
                      />

                      <div style={{ display: 'flex', flexDirection: 'column', gap: '0.8rem' }}>
                        {filteredMembers.map((m) => (
                          <SemanticListItem key={m.xuid} role="neutral" tall collectionId="realms">
                            <SemanticListItem.Action
                              onClick={() => {
                                sfx.click();
                                ctx.onNavigate?.(`/realms/realm-1/members/${m.xuid}/roles-and-permissions/permissions`);
                              }}
                            >
                              <SemanticListItem.Cell>
                                <PlayerAvatar src={m.avatar} status={m.status} variant="medium" />
                              </SemanticListItem.Cell>
                              <SemanticListItem.Main>
                                <div className="ore-realms-row-wrap">
                                  <Typography type="header5B">{m.gamertag}</Typography>
                                  <Tag
                                    role={m.role === 'owner' ? 'primaryTint' : m.role === 'admin' ? 'informative' : 'neutral80'}
                                    collectionId="realms"
                                  >
                                    {m.role === 'owner' ? '服主' : m.role === 'admin' ? '管理员' : '成员'}
                                  </Tag>
                                </div>
                                <Typography type="captionShort" variant="dimmer">
                                  {m.statusLabel} · 权限：{m.permission === 'operator' ? '管理员 (OP)' : m.permission === 'member' ? '成员' : '访客'} · 累计 {m.playTimeHours} 小时
                                </Typography>
                              </SemanticListItem.Main>
                              <SemanticListItem.Cell>
                                <Icon name="ChevronRight" width="1.8rem" height="1.8rem" />
                              </SemanticListItem.Cell>
                            </SemanticListItem.Action>
                          </SemanticListItem>
                        ))}
                      </div>
                    </>
                  )}

                  {/* === COMMUNITY -> ADMIN LOG === */}
                  {topTab === 'Community' && sideItem === 'AdminLog' && (
                    <>
                      <div className="ore-realms-row-between">
                        <div style={{ display: 'flex', alignItems: 'center', gap: '0.8rem' }}>
                          <SectionHeader
                            title="管理员操作审计日志 (AdminLog)"
                            description="记录所有服主与领域管理员对世界、成员和服务器配置执行的关键变更"
                          />
                          <CountBadge role="primary" collectionId="realms">
                            {MOCK_ADMIN_LOGS.filter((e) => adminLogFilter === 'all' || e.category === adminLogFilter).length}
                          </CountBadge>
                        </div>
                        <div style={{ width: narrow ? '100%' : '20rem' }}>
                          <Dropdown
                            value={adminLogFilter}
                            onChange={(v) =>
                              setAdminLogFilter(v as 'all' | 'world' | 'member' | 'realm' | 'moderation')
                            }
                            options={[
                              { value: 'all', label: '全部分类' },
                              { value: 'world', label: '世界与备份' },
                              { value: 'member', label: '成员与权限' },
                              { value: 'realm', label: '服务器状态' },
                              { value: 'moderation', label: '内容审核' },
                            ]}
                          />
                        </div>
                      </div>
                      {MOCK_ADMIN_LOGS.filter(
                        (entry) => adminLogFilter === 'all' || entry.category === adminLogFilter,
                      ).map((entry) => (
                        <SemanticListItem key={entry.id} role="neutral80" collectionId="realms">
                          <SemanticListItem.Icon
                            icon={
                              entry.category === 'world'
                                ? 'World'
                                : entry.category === 'member'
                                  ? 'PlayerPermissions'
                                  : entry.category === 'moderation'
                                    ? 'Warning'
                                    : 'RealmsSwirl'
                            }
                          />
                          <SemanticListItem.Main>
                            <Typography type="body">
                              <strong>{entry.actor}</strong> {entry.action}
                            </Typography>
                            <Typography type="captionShort" variant="dimmer">
                              {entry.detail}
                            </Typography>
                          </SemanticListItem.Main>
                          <SemanticListItem.Cell>
                            <Tag role="neutral100">{entry.timestamp}</Tag>
                          </SemanticListItem.Cell>
                        </SemanticListItem>
                      ))}
                    </>
                  )}

                  {/* === TIMELINE TAB === */}
                  {topTab === 'Timeline' && (
                    <>
                      <div className="ore-realms-row-between">
                        <SectionHeader
                          title="24 小时领域活跃时间线"
                          description="查看今天各时段正在「星辉筑梦领域」联机的伙伴"
                        />
                        <Button
                          variant="secondary"
                          Icon="Settings"
                          data-testid="timeline-options-button"
                          onClick={() => {
                            sfx.click();
                            ctx.onNavigate?.('/realms-stories-settings/realm-1');
                          }}
                        >
                          时间线隐私设置
                        </Button>
                      </div>

                      <div className="ore-realms-timeline-wrap">
                        {!narrow && (
                          <div className="ore-realms-timeline-axis">
                            <span>成员</span>
                            <span>00:00</span>
                            <span>03:00</span>
                            <span>06:00</span>
                            <span>09:00</span>
                            <span>12:00</span>
                            <span>15:00</span>
                            <span>18:00</span>
                            <span>21:00</span>
                          </div>
                        )}
                        {MOCK_TIMELINE_SESSIONS.map((sess) => (
                          <div
                            key={sess.xuid}
                            className={['ore-realms-timeline-row', narrow ? 'ore-realms-timeline-row--narrow' : ''].join(' ')}
                          >
                            <div style={{ display: 'flex', alignItems: 'center', gap: '0.8rem' }}>
                              <PlayerAvatar src={sess.avatar} status={sess.isOnline ? 'in_game' : 'offline'} variant="small" />
                              <Typography type="bodySmall" overflowEllipsis>
                                {sess.gamertag}
                              </Typography>
                            </div>
                            <div className="ore-realms-timeline-track">
                              {sess.blocks.map((blk, i) => (
                                <div
                                  key={i}
                                  className={[
                                    'ore-realms-timeline-bar',
                                    sess.isOnline && i === sess.blocks.length - 1 ? 'ore-realms-timeline-bar--online' : '',
                                  ].join(' ')}
                                  style={{ left: `${blk.startPct}%`, width: `${blk.widthPct}%` }}
                                  title={blk.label}
                                >
                                  {blk.label}
                                </div>
                              ))}
                            </div>
                          </div>
                        ))}
                      </div>
                    </>
                  )}

                  {/* === WORLD -> SLOTS === */}
                  {topTab === 'World' && sideItem === 'Slots' && (
                    <>
                      <div className="ore-realms-row-between">
                        <SectionHeader
                          title="领域世界槽位 (3 / 3)"
                          description="可随时切换激活的世界槽位，或上传本地存档替换指定槽位"
                        />
                        <NineSliceButton
                          variant="primary"
                          realms
                          Icon="CloudSave"
                          onClick={() => {
                            sfx.click();
                            ctx.onNavigate?.('/realms/realm-1/upload-world');
                          }}
                        >
                          上传本地世界
                        </NineSliceButton>
                      </div>

                      <div className={['ore-realms-slot-grid', narrow ? 'ore-realms-slot-grid--narrow' : ''].join(' ')}>
                        {MOCK_REALM_SLOTS.map((slot) => {
                          const isActive = activeSlot === slot.id;
                          return (
                            <div
                              key={slot.id}
                              className={['ore-realms-slot-card', isActive ? 'ore-realms-slot-card--active' : ''].join(' ')}
                            >
                              <div className="ore-realms-slot-thumb">
                                <img src={resolveOreUrl(slot.thumbnail)} alt={slot.worldName} />
                                {isActive && <span className="ore-realms-slot-active-pill">当前启用</span>}
                              </div>
                              <div style={{ padding: '1.2rem', display: 'flex', flexDirection: 'column', gap: '0.6rem', flex: 1 }}>
                                <Typography type="captionShort" style={{ color: '#ac90f3' }}>
                                  {slot.label}
                                </Typography>
                                <Typography type="header5A">{slot.worldName}</Typography>
                                <Typography type="captionShort" variant="dimmer">
                                  {slot.gameMode} · {slot.difficulty} · {slot.sizeText}
                                </Typography>
                                <div className="ore-realms-row-wrap" style={{ marginTop: 'auto', paddingTop: '0.6rem' }}>
                                  <Button
                                    variant={isActive ? 'primary' : 'secondary'}
                                    fullWidth
                                    onClick={() => {
                                      sfx.click();
                                      setActiveSlot(slot.id);
                                      setToast(`已切换当前激活槽位为「${slot.worldName}」`);
                                    }}
                                  >
                                    {isActive ? '已激活此槽位' : '切换到此槽位'}
                                  </Button>
                                </div>
                              </div>
                            </div>
                          );
                        })}
                      </div>
                    </>
                  )}

                  {/* === WORLD -> SAVES === */}
                  {topTab === 'World' && sideItem === 'Saves' && (
                    <>
                      <div className="ore-realms-row-between">
                        <SectionHeader
                          title="云端存档与备份管理"
                          description="已使用 174 MB / 1.0 GB 云端空间 · 支持手动快照、重命名与一键回滚"
                        />
                        <div className="ore-realms-row-wrap">
                          <NineSliceButton
                            variant="primary"
                            realms
                            Icon="Save"
                            data-testid="save-active-world-button"
                            onClick={() => {
                              sfx.click();
                              const created: MockBackupSave = {
                                id: `man-bk-${Date.now()}`,
                                name: `手动备份 · 翡翠山谷主城 (${saves.length + 1})`,
                                kind: 'manual',
                                sizeMb: 48.8,
                                timestamp: '刚刚',
                                worldSlot: '槽位 1',
                                gameVersion: '1.26.71',
                              };
                              setSaves((prev) => [created, ...prev]);
                              setToast('已为当前运行世界创建新的云端手动备份！');
                            }}
                          >
                            立即备份当前世界
                          </NineSliceButton>
                          <Button
                            variant="secondary"
                            Icon="Backup"
                            onClick={() => {
                              sfx.click();
                              ctx.onNavigate?.('/realms/realm-1/storage');
                            }}
                          >
                            存储空间管理
                          </Button>
                        </div>
                      </div>

                      <div style={{ display: 'flex', flexDirection: 'column', gap: '0.8rem' }}>
                        {saves.map((bk) => (
                          <SemanticListItem key={bk.id} role="neutral" tall collectionId="realms">
                            <SemanticListItem.Icon icon={bk.kind === 'manual' ? 'Save' : 'CloudSave'} />
                            <SemanticListItem.Main>
                              <div className="ore-realms-row-wrap">
                                <Typography type="header5B">{bk.name}</Typography>
                                <Tag role={bk.kind === 'manual' ? 'primaryTint' : 'neutral80'} collectionId="realms">
                                  {bk.kind === 'manual' ? '手动备份' : '自动备份'}
                                </Tag>
                              </div>
                              <Typography type="captionShort" variant="dimmer">
                                {bk.timestamp} · {bk.sizeMb} MB · {bk.worldSlot} · v{bk.gameVersion}
                              </Typography>
                            </SemanticListItem.Main>
                            <SemanticListItem.Cell>
                              <div className="ore-realms-row-wrap">
                                <Button
                                  variant="secondary"
                                  onClick={() => {
                                    sfx.click();
                                    setRenameTarget(bk);
                                    setRenameValue(bk.name);
                                  }}
                                >
                                  重命名
                                </Button>
                                <Button
                                  variant="primary"
                                  onClick={() => {
                                    sfx.click();
                                    setRestoreTarget(bk);
                                  }}
                                >
                                  恢复
                                </Button>
                                <Button
                                  variant="destructive"
                                  onClick={() => {
                                    sfx.click();
                                    setDeleteTarget(bk);
                                  }}
                                >
                                  删除
                                </Button>
                              </div>
                            </SemanticListItem.Cell>
                          </SemanticListItem>
                        ))}
                      </div>
                    </>
                  )}

                  {/* === SETTINGS -> REALM INFO === */}
                  {topTab === 'Settings' && sideItem === 'RealmInfo' && (
                    <>
                      <SectionHeader title="领域基本信息与开关状态" />
                      <Switch
                        title={realmOpen ? '领域状态：已开启（好友可随时加入）' : '领域状态：已关闭（仅服主维护）'}
                        description="关闭领域后不会取消订阅，可临时禁止成员进入以便维护世界或替换存档。"
                        value={realmOpen}
                        onChange={(v) => {
                          setRealmOpen(v);
                          setToast(v ? '领域服务器已开启！' : '领域服务器已暂时关闭');
                        }}
                      />
                      <ProfanityFilteredTextField
                        label="领域名称"
                        value={realmName}
                        onChange={setRealmName}
                        maxLength={32}
                      />
                      <ProfanityFilteredTextField
                        label="领域简介"
                        value={realmDesc}
                        onChange={setRealmDesc}
                        rows={2}
                      />
                      <PanelWithAction
                        title="离开或重置领域"
                        description="服主可在此快速管理成员设置，成员可选择退出该领域。"
                        buttons={
                          <Button
                            variant="destructive"
                            data-testid="leave-realm-button"
                            onClick={() => {
                              sfx.alert();
                              setToast('服主身份不可直接退出自己拥有的领域，请先管理订阅');
                            }}
                          >
                            关闭并归档领域
                          </Button>
                        }
                      />
                    </>
                  )}

                  {/* === SETTINGS -> HUB === */}
                  {topTab === 'Settings' && sideItem === 'Hub' && (
                    <>
                      <SectionHeader
                        title="Realms Stories 社区与故事设置"
                        description="控制领域故事动态、里程碑事件播报和坐标显示"
                      />
                      <Switch
                        title="启用 Realms Stories 社区动态"
                        description="允许领域成员上传游戏内截图并互动评论。"
                        value={storiesEnabled}
                        onChange={setStoriesEnabled}
                      />
                      <Switch
                        title="自动生成领域里程碑事件"
                        description="击败 Boss、点亮信标等重要成就将自动发布带专属边框的里程碑卡片。"
                        value={eventsEnabled}
                        onChange={setEventsEnabled}
                      />
                      <Switch
                        title="在动态中允许显示世界坐标"
                        description="开启后成员可选择在截图中附带主城坐标，方便好友寻路。"
                        value={coordsEnabled}
                        onChange={setCoordsEnabled}
                      />
                      <PanelWithAction
                        title="完整故事与隐私选项"
                        description="前往 Realms Stories 独立设置页管理退出成员与举报审核队列。"
                        buttons={
                          <Button
                            variant="primary"
                            onClick={() => {
                              sfx.click();
                              ctx.onNavigate?.('/realms-stories-settings/realm-1');
                            }}
                          >
                            打开故事高级设置
                          </Button>
                        }
                      />
                    </>
                  )}

                  {/* === SETTINGS -> SERVER === */}
                  {topTab === 'Settings' && sideItem === 'Server' && (
                    <>
                      <SectionHeader
                        title="服务器性能与运行模式"
                        description="实时调节领域渲染距离、模拟距离与联机模式（Realms Server Settings）"
                      />
                      <Toggles
                        title="领域服务器运行模式"
                        value={serverMode}
                        narrow={narrow}
                        onChange={(v) => {
                          setServerMode(v);
                          setToast(`已切换模式为：${v === 'play' ? '仅游玩模式' : 'Bedrock Editor 协作编辑模式'}`);
                        }}
                        options={[
                          { value: 'play', label: '标准游玩模式 (PlayOnly)', Icon: 'Play' },
                          { value: 'editor', label: '编辑器模式 (Editor)', Icon: 'Edit' },
                        ]}
                      />
                      <Slider
                        title="服务器渲染距离"
                        description="影响云端发送给客户端的最大区块视距（6 - 16 区块）。"
                        range={[6, 16]}
                        step={1}
                        showSteps
                        unit=" 区块"
                        value={renderDist}
                        onChange={setRenderDist}
                      />
                      <Slider
                        title="服务器模拟距离"
                        description="影响红石机械、刷怪笼与农作物生长的活跃区块范围（4 - 10 区块）。"
                        range={[4, 10]}
                        step={1}
                        showSteps
                        unit=" 区块"
                        value={simDist}
                        onChange={setSimDist}
                      />
                      <div className="ore-realms-box ore-realms-box--purple">
                        <div className="ore-realms-row-between">
                          <div>
                            <Typography type="header5A">快速加入二维码 (QR Link)</Typography>
                            <Typography type="captionShort" variant="dimmer">
                              受邀成员扫码或输入邀请码 {MOCK_REALMS[0].friendlyId} 即可连接东亚节点
                            </Typography>
                          </div>
                          <QRCode qrCodeSrc="qr://realm-1" width="9.6rem" height="9.6rem" />
                        </div>
                      </div>
                    </>
                  )}

                  {/* === SETTINGS -> SUBSCRIPTION === */}
                  {topTab === 'Settings' && sideItem === 'Subscription' && (
                    <>
                      <SectionHeader title="当前订阅状态与账单详情" />
                      <DescriptionList>
                        <DescriptionList.Pair icon="RealmsSwirl" label="订阅方案" value="Realms Plus (10+1人)" collectionId="realms" />
                        <DescriptionList.Pair icon="Calendar" label="剩余有效天数" value="24 天（自动续费已开启）" collectionId="realms" />
                        <DescriptionList.Pair icon="Shop" label="账单渠道" value="Microsoft Store · ¥55.00 / 月" collectionId="realms" />
                        <DescriptionList.Progress icon="Cloud" label="云端备份存储空间" value={174} total={1024} fillColor="#ac90f3" />
                      </DescriptionList>
                      <div className="ore-realms-row-wrap">
                        <NineSliceButton
                          variant="primary"
                          realms
                          onClick={() => {
                            sfx.click();
                            ctx.onNavigate?.('/realms-plan-picker-v2');
                          }}
                        >
                          升级或变更方案
                        </NineSliceButton>
                        <Button
                          variant="secondary"
                          onClick={() => {
                            sfx.click();
                            ctx.onNavigate?.('/realms-plus-ended-screen');
                          }}
                        >
                          预览到期提醒弹窗
                        </Button>
                      </div>
                    </>
                  )}

                  {/* === SETTINGS -> LEARN MORE === */}
                  {topTab === 'Settings' && sideItem === 'Learn More' && (
                    <>
                      <SectionHeader
                        title="了解更多关于 Realms Hub"
                        description="查阅官方图文指南，快速上手世界切换、好友邀请与管理员权限"
                      />
                      <div className="ore-realms-box ore-realms-box--purple">
                        <Typography type="header4B">6 篇完整 Realms 操作手册</Typography>
                        <Typography type="bodySmall" variant="dimmer">
                          包含：切换世界、邀请好友、邀请链接重置、管理员权限、Editor 协作模式与实时性能监控。
                        </Typography>
                        <div>
                          <NineSliceButton
                            variant="primary"
                            realms
                            data-testid="learn-more-button"
                            onClick={() => {
                              sfx.click();
                              ctx.onNavigate?.('/realms-help-guides');
                            }}
                          >
                            打开 Realms 帮助指南
                          </NineSliceButton>
                        </div>
                      </div>
                    </>
                  )}
                </div>
              </ScrollView>
            </div>
          </div>
        )}

        {/* Rename Save Modal */}
        {renameTarget && (
          <Modal contained overlayRole="realms" collectionId="realms" onOverlayClick={() => setRenameTarget(null)}>
            <Modal.Header onClose={() => setRenameTarget(null)} collectionId="realms">
              重命名云端备份
            </Modal.Header>
            <Modal.Content>
              <BaseTextField
                data-testid="rename-save-input"
                value={renameValue}
                onChange={setRenameValue}
                placeholder="输入新的备份名称"
              />
            </Modal.Content>
            <Modal.Buttons horizontal>
              <Button
                variant="primary"
                data-testid="rename-save-confirm-button"
                onClick={() => {
                  sfx.click();
                  setSaves((prev) =>
                    prev.map((s) => (s.id === renameTarget.id ? { ...s, name: renameValue || s.name } : s)),
                  );
                  setRenameTarget(null);
                  setToast('备份重命名成功');
                }}
              >
                保存名称
              </Button>
              <Button
                variant="secondary"
                data-testid="rename-save-cancel-button"
                onClick={() => setRenameTarget(null)}
              >
                取消
              </Button>
            </Modal.Buttons>
          </Modal>
        )}

        {/* Restore Save Modal */}
        {restoreTarget && (
          <Modal contained overlayRole="realms" collectionId="realms" onOverlayClick={() => setRestoreTarget(null)}>
            <Modal.Header onClose={() => setRestoreTarget(null)} collectionId="realms">
              确认恢复云端备份？
            </Modal.Header>
            <Modal.Content>
              <Modal.Text>
                即将把当前槽位回滚至「{restoreTarget.name}」（{restoreTarget.timestamp}）。回滚前系统会自动保留一份当前进度快照。
              </Modal.Text>
            </Modal.Content>
            <Modal.Buttons horizontal>
              <Button
                variant="primary"
                data-testid="restore-save-confirm-button"
                onClick={() => {
                  sfx.click();
                  setRestoreTarget(null);
                  setToast(`已恢复备份「${restoreTarget.name}」`);
                }}
              >
                确认恢复
              </Button>
              <Button
                variant="secondary"
                data-testid="restore-save-cancel-button"
                onClick={() => setRestoreTarget(null)}
              >
                取消
              </Button>
            </Modal.Buttons>
          </Modal>
        )}

        {/* Delete Save Modal */}
        {deleteTarget && (
          <Modal contained overlayRole="realms" collectionId="realms" onOverlayClick={() => setDeleteTarget(null)}>
            <Modal.Header role="destructive" onClose={() => setDeleteTarget(null)} collectionId="realms">
              删除云端备份
            </Modal.Header>
            <Modal.Content>
              <Modal.Text>
                确定永久删除备份「{deleteTarget.name}」？此操作不可撤销。
              </Modal.Text>
            </Modal.Content>
            <Modal.Buttons horizontal>
              <Button
                variant="destructive"
                data-testid="delete-save-confirm-button"
                onClick={() => {
                  sfx.click();
                  setSaves((prev) => prev.filter((s) => s.id !== deleteTarget.id));
                  setDeleteTarget(null);
                  setToast(`已删除备份「${deleteTarget.name}」`);
                }}
              >
                永久删除
              </Button>
              <Button
                variant="secondary"
                data-testid="delete-save-cancel-button"
                onClick={() => setDeleteTarget(null)}
              >
                取消
              </Button>
            </Modal.Buttons>
          </Modal>
        )}
      </NavigationBarLayout>
    </RealmsScreenShell>
  );
}

/* ==================== 5. RealmsStorage (/realms/:realmId/storage) ==================== */

export function RealmsStorageTemplate({ ctx }: RealmsTemplateProps): React.ReactElement {
  const sfx = useRealmsSound();
  const narrow = isEffectiveNarrow(ctx);
  const [saves, setSaves] = useState<readonly MockBackupSave[]>(MOCK_BACKUP_SAVES);
  const [selectedIds, setSelectedIds] = useState<Record<string, boolean>>({ 'auto-bk-3': true });
  const [confirmOpen, setConfirmOpen] = useState(false);
  const [toast, setToast] = useState<string | null>(null);

  const visibleSaves = isPresetEmpty(ctx.mockPreset) ? [] : saves;
  const totalMb = visibleSaves.reduce((acc, s) => acc + s.sizeMb, 0);
  const quotaMb = 1024;
  const usedPct = Math.min(100, Math.round((totalMb / quotaMb) * 100));
  const selectedCount = Object.values(selectedIds).filter(Boolean).length;
  const selectedMb = visibleSaves
    .filter((s) => selectedIds[s.id])
    .reduce((acc, s) => acc + s.sizeMb, 0);

  return (
    <RealmsScreenShell ctx={ctx}>
      <VanillaScreenLayout
        title="领域存储空间与备份清理"
        onBack={() => {
          sfx.click();
          ctx.onNavigate?.('/realms/realm-1/hub?tab=World&item=Saves');
        }}
        navbarRight={<RealmsBrandBadge tier="plus" label={`${totalMb.toFixed(1)} MB / 1.0 GB`} />}
        footer={
          <div className="ore-realms-row-between" style={{ width: '100%', padding: '0.6rem 1.4rem' }}>
            <Typography type="captionShort" variant="dimmer">
              已勾选 {selectedCount} 项备份（可释放 {selectedMb.toFixed(1)} MB 空间）
            </Typography>
            <div className="ore-realms-row-wrap">
              <Button
                variant="secondary"
                data-testid="overwrite-saves-cancel"
                onClick={() => {
                  sfx.click();
                  setSelectedIds({});
                }}
              >
                取消勾选
              </Button>
              <Button
                variant="destructive"
                disabled={selectedCount === 0}
                data-testid="overwrite-saves-confirm"
                onClick={() => {
                  sfx.click();
                  setConfirmOpen(true);
                }}
              >
                清理所选备份 ({selectedCount})
              </Button>
            </div>
          </div>
        }
      >
        {isPresetError(ctx.mockPreset) ? (
          <RealmsErrorPanel
            title="无法读取领域存储配额"
            onRetry={() => setToast('已重新查询 realmsSavesQuery')}
            onBack={() => ctx.onNavigate?.('/realms/realm-1/hub?tab=World&item=Saves')}
          />
        ) : (
          <ScrollView inputMode={ctx.inputMode} style={{ flex: 1 }}>
            <div className={['ore-realms-page-pad', narrow ? 'ore-realms-page-pad--narrow' : ''].join(' ')}>
              <RealmsInlineToast message={toast} onDismiss={() => setToast(null)} />

              <OptionPanel>
                <div className="ore-realms-row-between">
                  <Typography type="header5A">云端备份空间配额</Typography>
                  <Typography type="bodySmall" style={{ color: '#ac90f3' }}>
                    已使用 {totalMb.toFixed(1)} MB / {quotaMb} MB ({usedPct}%)
                  </Typography>
                </div>
                <Spacing size={2} />
                <ProgressBar
                  percentage={usedPct}
                  tall
                  fillColorThresholds={[
                    { minPercentage: 0, color: '#6cc349' },
                    { minPercentage: 60, color: '#ffe866' },
                    { minPercentage: 85, color: '#ff6666' },
                  ]}
                />
                <Spacing size={1} />
                <Typography type="captionShort" variant="dimmer">
                  勾选不再需要的手动或自动历史备份以释放空间，为新存档腾出配额。
                </Typography>
              </OptionPanel>

              {visibleSaves.length === 0 ? (
                <EmptyStateMessage
                  title="当前没有云端备份存档"
                  text="当你在「星辉筑梦领域」游玩或点击立即备份时，备份记录会显示在这里。"
                  imgSrc={REALMS_ASSETS.noSavesArt}
                  collectionId="realms"
                />
              ) : (
                <div style={{ display: 'flex', flexDirection: 'column', gap: '0.8rem' }}>
                  {visibleSaves.map((bk) => {
                    const checked = Boolean(selectedIds[bk.id]);
                    return (
                      <SemanticListItem
                        key={bk.id}
                        role={checked ? 'primary' : 'neutral'}
                        tall
                        collectionId="realms"
                      >
                        <SemanticListItem.Cell>
                          <Checkbox
                            value={checked}
                            onClick={(next) =>
                              setSelectedIds((prev) => ({ ...prev, [bk.id]: next }))
                            }
                          />
                        </SemanticListItem.Cell>
                        <SemanticListItem.Main>
                          <div className="ore-realms-row-wrap">
                            <Typography type="header5B">{bk.name}</Typography>
                            <Tag role={bk.kind === 'manual' ? 'primaryTint' : 'neutral80'} collectionId="realms">
                              {bk.kind === 'manual' ? '手动' : '自动'}
                            </Tag>
                          </div>
                          <Typography type="captionShort" variant="dimmer">
                            {bk.timestamp} · {bk.worldSlot} · 版本 {bk.gameVersion}
                          </Typography>
                        </SemanticListItem.Main>
                        <SemanticListItem.Cell>
                          <Typography type="bodySmall">{bk.sizeMb.toFixed(1)} MB</Typography>
                        </SemanticListItem.Cell>
                      </SemanticListItem>
                    );
                  })}
                </div>
              )}

              <InputLegend
                contained
                inputMode={ctx.inputMode}
                left={[{ button: 'A', label: '勾选备份' }]}
                right={[{ button: 'B', label: '返回' }]}
              />
            </div>
          </ScrollView>
        )}

        {confirmOpen && (
          <Modal contained overlayRole="realms" collectionId="realms" onOverlayClick={() => setConfirmOpen(false)}>
            <Modal.Header role="destructive" onClose={() => setConfirmOpen(false)} collectionId="realms">
              确认清理所选备份？
            </Modal.Header>
            <Modal.Content>
              <Modal.Text>
                将永久删除 {selectedCount} 份云端备份并释放 {selectedMb.toFixed(1)} MB 空间。该操作无法撤销。
              </Modal.Text>
            </Modal.Content>
            <Modal.Buttons horizontal>
              <Button
                variant="destructive"
                data-testid="overwrite-saves-confirm-accept"
                onClick={() => {
                  sfx.click();
                  setSaves((prev) => prev.filter((s) => !selectedIds[s.id]));
                  setSelectedIds({});
                  setConfirmOpen(false);
                  setToast('已完成备份清理并释放云端存储空间！');
                }}
              >
                确认删除
              </Button>
              <Button
                variant="secondary"
                data-testid="overwrite-saves-confirm-cancel"
                onClick={() => setConfirmOpen(false)}
              >
                取消
              </Button>
            </Modal.Buttons>
          </Modal>
        )}
      </VanillaScreenLayout>
    </RealmsScreenShell>
  );
}

/* ==================== 6. RealmsChooseSlot (/realms-choose-slot/:id) ==================== */

export function RealmsChooseSlotTemplate({ ctx }: RealmsTemplateProps): React.ReactElement {
  const sfx = useRealmsSound();
  const narrow = isEffectiveNarrow(ctx);
  const [selectedSlotId, setSelectedSlotId] = useState<number>(0);
  const [confirmOpen, setConfirmOpen] = useState(false);
  const [toast, setToast] = useState<string | null>(null);

  const slots: readonly MockRealmSlot[] = isPresetEmpty(ctx.mockPreset)
    ? [
        { id: 0, label: '世界槽位 1', worldName: '空白槽位', gameMode: '未初始化', difficulty: '-', sizeText: '0 MB', lastPlayed: '-', isActive: true, isEmpty: true, thumbnail: REALMS_ASSETS.emptySlotBig },
        { id: 1, label: '世界槽位 2', worldName: '空白槽位', gameMode: '未初始化', difficulty: '-', sizeText: '0 MB', lastPlayed: '-', isActive: false, isEmpty: true, thumbnail: REALMS_ASSETS.emptySlotBig },
        { id: 2, label: '世界槽位 3', worldName: '空白槽位', gameMode: '未初始化', difficulty: '-', sizeText: '0 MB', lastPlayed: '-', isActive: false, isEmpty: true, thumbnail: REALMS_ASSETS.emptySlotBig },
      ]
    : MOCK_REALM_SLOTS;

  const chosen = slots.find((s) => s.id === selectedSlotId) ?? slots[0];

  return (
    <RealmsScreenShell ctx={ctx}>
      <VanillaScreenLayout
        title="选择要使用的领域世界槽位"
        onBack={() => {
          sfx.click();
          ctx.onNavigate?.('/realms-choose-realm/realm-subscriptions');
        }}
        navbarRight={<RealmsBrandBadge tier="plus" label="星辉筑梦领域" />}
        footer={
          <div className="ore-realms-row-between" style={{ width: '100%', padding: '0.6rem 1.4rem' }}>
            <Typography type="captionShort" variant="dimmer">
              当前选中：{chosen.label}（{chosen.worldName}）
            </Typography>
            <NineSliceButton
              variant="primary"
              realms
              onClick={() => {
                sfx.click();
                setConfirmOpen(true);
              }}
            >
              选定此槽位
            </NineSliceButton>
          </div>
        }
      >
        {isPresetError(ctx.mockPreset) ? (
          <RealmsErrorPanel
            title="加载世界槽位失败"
            description="vanilla.realmSlots 查询失败，请检查网络连接后重试。"
            onRetry={() => setToast('已刷新领域槽位列表')}
            onBack={() => ctx.onNavigate?.('/realms-choose-realm/realm-subscriptions')}
          />
        ) : (
          <ScrollView inputMode={ctx.inputMode} style={{ flex: 1 }}>
            <div className={['ore-realms-page-pad', narrow ? 'ore-realms-page-pad--narrow' : ''].join(' ')}>
              <RealmsInlineToast message={toast} onDismiss={() => setToast(null)} />
              <div className="ore-realms-hub-header-card">
                <img
                  src={resolveOreUrl(REALMS_ASSETS.slotSwitch)}
                  alt="Switch Slot"
                  style={{ width: '6.4rem', height: '3.6rem', objectFit: 'contain', imageRendering: 'pixelated' }}
                />
                <div>
                  <Typography type="header5A">星辉筑梦领域 · 3 个云端世界槽位</Typography>
                  <Typography type="bodySmall" variant="dimmer">
                    选择一个现有槽位直接激活，或覆盖并上传新的本地世界 / 模板。
                  </Typography>
                </div>
              </div>

              <div className={['ore-realms-slot-grid', narrow ? 'ore-realms-slot-grid--narrow' : ''].join(' ')}>
                {slots.map((slot) => {
                  const selected = selectedSlotId === slot.id;
                  return (
                    <div
                      key={slot.id}
                      className={['ore-realms-slot-card', selected ? 'ore-realms-slot-card--active' : ''].join(' ')}
                      style={{ cursor: 'pointer' }}
                      onClick={() => {
                        sfx.click();
                        setSelectedSlotId(slot.id);
                      }}
                    >
                      <div className="ore-realms-slot-thumb">
                        <img src={resolveOreUrl(slot.thumbnail)} alt={slot.worldName} />
                        {slot.isActive && <span className="ore-realms-slot-active-pill">运行中</span>}
                      </div>
                      <div style={{ padding: '1.2rem', display: 'flex', flexDirection: 'column', gap: '0.5rem' }}>
                        <Typography type="captionShort" style={{ color: '#ac90f3' }}>
                          {slot.label}
                        </Typography>
                        <Typography type="header5A">{slot.worldName}</Typography>
                        <Typography type="captionShort" variant="dimmer">
                          {slot.isEmpty ? '空槽位 · 可直接新建或上传世界' : `${slot.gameMode} · ${slot.difficulty} · ${slot.sizeText}`}
                        </Typography>
                        <Spacing size={1} />
                        <Button variant={selected ? 'primary' : 'secondary'} fullWidth>
                          {selected ? '已选择此槽位' : '选择槽位'}
                        </Button>
                      </div>
                    </div>
                  );
                })}
              </div>
            </div>
          </ScrollView>
        )}

        {confirmOpen && (
          <Modal contained overlayRole="realms" collectionId="realms" onOverlayClick={() => setConfirmOpen(false)}>
            <Modal.Header onClose={() => setConfirmOpen(false)} collectionId="realms">
              确认替换世界槽位？
            </Modal.Header>
            <Modal.Content>
              <Modal.Text>
                您选择了「{chosen.label} · {chosen.worldName}」。点击确认后将激活该槽位或开始替换世界。
              </Modal.Text>
            </Modal.Content>
            <Modal.Buttons horizontal>
              <NineSliceButton
                variant="primary"
                realms
                data-testid="replace-world-confirm-button"
                onClick={() => {
                  sfx.click();
                  setConfirmOpen(false);
                  setToast(`已激活并选定「${chosen.label} · ${chosen.worldName}」`);
                  ctx.onNavigate?.('/realms/realm-1/hub?tab=World&item=Slots');
                }}
              >
                确认使用此槽位
              </NineSliceButton>
              <Button variant="secondary" onClick={() => setConfirmOpen(false)}>
                取消
              </Button>
            </Modal.Buttons>
          </Modal>
        )}
      </VanillaScreenLayout>
    </RealmsScreenShell>
  );
}

/* ==================== 7. RealmsCreatePreviewWithSingleSubscription ==================== */

export function RealmsCreatePreviewWithSingleSubscriptionTemplate({
  ctx,
}: RealmsTemplateProps): React.ReactElement {
  const sfx = useRealmsSound();
  const [step, setStep] = useState<'confirm' | 'creating' | 'done'>(
    ctx.mockPreset === 'populated' ? 'done' : 'confirm',
  );
  const isError = isPresetError(ctx.mockPreset);

  return (
    <RealmsScreenShell ctx={ctx}>
      <div className="ore-realms-inline-modal-stage">
        {isError ? (
          <SpecializedModals.ErrorModal
            contained
            title="创建 Preview 测试领域失败"
            errorMessage="未找到可配对的正式 Realms 订阅，或配对服务暂时不可用，请稍后重试。"
            actionLabel="重试配对"
            onAction={() => setStep('confirm')}
            onDismiss={() => ctx.onNavigate?.('/realms-choose-realm/preview-realms')}
          />
        ) : step === 'creating' ? (
          <SpecializedModals.ProgressSpinnerModal
            contained
            title="正在创建 Preview 测试领域"
            status="正在自动配对您的唯一正式订阅「星辉筑梦领域 (Realms Plus)」..."
            onCancel={() => {
              sfx.click();
              setStep('confirm');
            }}
          />
        ) : (
          <Modal contained overlayRole="realms" collectionId="realms" onOverlayClick={() => ctx.onNavigate?.('/play')}>
            <Modal.Header onClose={() => ctx.onNavigate?.('/play')} collectionId="realms">
              {step === 'done' ? 'Preview 测试领域已就绪！' : '创建免费 Preview 测试领域'}
            </Modal.Header>
            <Modal.Content center>
              <Image
                src={REALMS_ASSETS.previewLogo}
                alt="Minecraft Preview"
                width="22rem"
                height="6rem"
                imageRendering="pixelated"
              />
              <RealmsBrandBadge tier="preview" label="绑定订阅：星辉筑梦领域 (10人)" />
              <Modal.Text center>
                {step === 'done'
                  ? '已成功为您配对并生成「星辉筑梦领域 · Preview 测试服」！现在可以和好友共同抢先体验快照新版本。'
                  : '系统检测到您名下仅有一个可用正式 Realms 订阅（星辉筑梦领域），将自动为其免费创建对应的 Preview / Beta 测试领域。'}
              </Modal.Text>
            </Modal.Content>
            <Modal.Buttons horizontal>
              {step === 'done' ? (
                <NineSliceButton
                  variant="primary"
                  realms
                  onClick={() => {
                    sfx.click();
                    ctx.onNavigate?.('/realms-choose-realm/preview-realms');
                  }}
                >
                  前往 Preview 领域列表
                </NineSliceButton>
              ) : (
                <>
                  <NineSliceButton
                    variant="primary"
                    realms
                    onClick={() => {
                      sfx.click();
                      setStep('creating');
                      window.setTimeout(() => setStep('done'), 650);
                    }}
                  >
                    立即配对创建
                  </NineSliceButton>
                  <Button
                    variant="secondary"
                    onClick={() => {
                      sfx.click();
                      ctx.onNavigate?.('/play');
                    }}
                  >
                    暂不创建
                  </Button>
                </>
              )}
            </Modal.Buttons>
          </Modal>
        )}
      </div>
    </RealmsScreenShell>
  );
}
