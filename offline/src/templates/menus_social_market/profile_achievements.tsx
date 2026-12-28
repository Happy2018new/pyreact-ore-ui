import React, { useEffect, useMemo, useState } from 'react';
import { useSound } from '../../core/sound';
import {
  Button,
  Divider,
  Icon,
  OptionPanel,
  PlayerAvatar,
  QRCode,
  Spacing,
  SquareIconButton,
  Typography,
  VanillaScreenLayout,
} from '../../components/menus_core';
import {
  Banner,
  DescriptionList,
  EmptyStateMessage,
  LoadingSpinner,
  Modal,
  ModalMenu,
  ProgressBar,
  ScrollView,
  TabBar,
  Tag,
  type ModalMenuItem,
} from '../../components/menus_containers';
import type { T2TemplateRenderContext } from '../types';
import {
  ASSETS,
  CURRENT_USER,
  MOCK_ACHIEVEMENTS,
  MOCK_FRIENDS,
  MOCK_PLAYER_STATS,
  MOCK_SCREENSHOTS,
  RedirectTemplateCard,
  TemplateViewport,
  type MockAchievement,
} from './mockData';

/* ==========================================================================
 * 1. Achievements (achievements)
 * Left summary card: 50% · 已完成 3 个 共 6 个 · 进行中 · 奖励 · 玩家分数 · 游戏时间
 * Right panel: FilterBar (5 verified filters + list/grid toggle) + Achievement Cards
 * ========================================================================== */

type AchievementFilter = 'DEFAULT' | 'NEW_TO_OLD' | 'IN_PROGRESS' | 'NOT_STARTED' | 'COMPLETED';

const FILTER_LABELS: Record<AchievementFilter, string> = {
  DEFAULT: '默认排序',
  NEW_TO_OLD: '从新到旧',
  IN_PROGRESS: '进行中',
  NOT_STARTED: '尚未开始',
  COMPLETED: '已完成',
};

function parseFilterFromCtx(ctx: T2TemplateRenderContext): AchievementFilter {
  const raw = ctx.variant ?? ctx.activeTab ?? '';
  if (raw.includes('NEW_TO_OLD')) return 'NEW_TO_OLD';
  if (raw.includes('IN_PROGRESS')) return 'IN_PROGRESS';
  if (raw.includes('NOT_STARTED')) return 'NOT_STARTED';
  if (raw.includes('COMPLETED')) return 'COMPLETED';
  return 'DEFAULT';
}

export function AchievementsTemplate({
  ctx,
}: {
  readonly ctx: T2TemplateRenderContext;
}): React.ReactElement {
  const { play } = useSound();
  const preset = ctx.mockPreset ?? 'default';

  const [filter, setFilter] = useState<AchievementFilter>(() => parseFilterFromCtx(ctx));
  const [layout, setLayout] = useState<'list' | 'grid'>(() =>
    ctx.variant === 'layout:grid' ? 'grid' : 'list',
  );
  const [filterModalOpen, setFilterModalOpen] = useState(false);

  useEffect(() => {
    setFilter(parseFilterFromCtx(ctx));
    if (ctx.variant === 'layout:grid') setLayout('grid');
    if (ctx.variant === 'layout:list') setLayout('list');
  }, [ctx.variant, ctx.activeTab]);

  const rawState =
    ctx.variant === 'state:not-available'
      ? 'not-available'
      : ctx.variant === 'state:loading-failed' || preset === 'error'
        ? 'loading-failed'
        : ctx.variant === 'state:loading-slow'
          ? 'loading-slow'
          : 'achievements';

  const baseList: readonly MockAchievement[] = preset === 'empty' ? [] : MOCK_ACHIEVEMENTS;

  const unlockedCount = baseList.filter((a) => !a.isLocked).length;
  const totalCount = baseList.length || 6;
  const pct = baseList.length === 0 ? 0 : Math.round((unlockedCount / totalCount) * 100);
  const inProgressCount = baseList.filter((a) => a.trackedByUser && a.isLocked).length;
  const rewardsOwned = baseList.filter((a) => a.hasReward && a.isRewardOwned).length;
  const rewardsTotal = baseList.filter((a) => a.hasReward).length;
  const earnedGs = baseList.filter((a) => !a.isLocked).reduce((acc, a) => acc + a.gamerScore, 0);
  const maxGs = baseList.reduce((acc, a) => acc + a.gamerScore, 0) || 180;

  const bookImage =
    pct >= 100
      ? ASSETS.achBook100
      : pct >= 75
        ? ASSETS.achBook75
        : pct >= 50
          ? ASSETS.achBook50
          : pct >= 25
            ? ASSETS.achBook25
            : ASSETS.achBook0;

  const filteredAchievements = useMemo(() => {
    const items = [...baseList];
    switch (filter) {
      case 'NEW_TO_OLD':
        return items.sort((a, b) => (b.unlockedDate ?? '').localeCompare(a.unlockedDate ?? ''));
      case 'IN_PROGRESS':
        return items.filter((a) => a.isLocked && (a.progress > 0 || a.trackedByUser));
      case 'NOT_STARTED':
        return items.filter((a) => a.isLocked && a.progress === 0);
      case 'COMPLETED':
        return items.filter((a) => !a.isLocked);
      case 'DEFAULT':
      default:
        return items;
    }
  }, [baseList, filter]);

  const filterMenuItems: readonly ModalMenuItem[] = (
    ['DEFAULT', 'NEW_TO_OLD', 'IN_PROGRESS', 'NOT_STARTED', 'COMPLETED'] as const
  ).map((id) => ({
    id,
    label: FILTER_LABELS[id],
  }));

  const groupedSections = useMemo(() => {
    if (filter !== 'DEFAULT') {
      return [
        {
          id: 'filtered',
          label: FILTER_LABELS[filter],
          tone: filter === 'IN_PROGRESS' ? ('blue' as const) : ('green' as const),
          items: filteredAchievements,
        },
      ].filter((g) => g.items.length > 0);
    }
    const inProgress = filteredAchievements.filter((a) => a.isLocked && (a.trackedByUser || a.progress > 0));
    const gettingStarted = filteredAchievements.filter((a) => !a.isLocked && a.category === 'gettingstarted');
    const mining = filteredAchievements.filter((a) => !a.isLocked && a.category === 'mining');
    const gearUp = filteredAchievements.filter((a) => !a.isLocked && a.category === 'gearup');
    const remaining = filteredAchievements.filter(
      (a) =>
        !inProgress.includes(a) &&
        !gettingStarted.includes(a) &&
        !mining.includes(a) &&
        !gearUp.includes(a),
    );
    return [
      { id: 'in-progress', label: '进行中', tone: 'blue' as const, items: inProgress },
      { id: 'getting-started', label: '开始', tone: 'green' as const, items: gettingStarted },
      { id: 'mining', label: '采矿', tone: 'green' as const, items: mining },
      { id: 'gear-up', label: '整装待发', tone: 'green' as const, items: gearUp },
      { id: 'more', label: '下界与末地', tone: 'purple' as const, items: remaining },
    ].filter((g) => g.items.length > 0);
  }, [filteredAchievements, filter]);

  const renderAchievementCard = (ach: MockAchievement): React.ReactElement => (
    <div
      key={ach.id}
      role="button"
      tabIndex={0}
      className={`ore-t2-sm-ach-card ${layout === 'grid' ? 'is-grid' : ''}`}
      onClick={() => {
        play('random.click');
        ctx.onNavigate?.(`/achievement-detail/${ach.id}`);
      }}
    >
      <div style={{ display: 'flex', alignItems: 'center', gap: '1.2rem', flex: 1, minWidth: 0 }}>
        <div className={`ore-t2-sm-ach-icon-box ${!ach.isLocked ? 'is-unlocked' : ''}`}>
          <img
            src={ach.imageUrl}
            alt={ach.name}
            style={
              ach.iconMode === 'cover'
                ? {
                    width: '100%',
                    height: '100%',
                    objectFit: 'cover',
                    imageRendering: 'pixelated',
                    filter: ach.isLocked ? 'grayscale(0.45) brightness(0.8)' : undefined,
                  }
                : {
                    width: '3.6rem',
                    height: '3.6rem',
                    objectFit: 'contain',
                    imageRendering: 'pixelated',
                  }
            }
          />
        </div>
        <div style={{ flex: 1, minWidth: 0, display: 'flex', flexDirection: 'column', gap: '0.5rem' }}>
          <Typography type="header6" overflowEllipsis>
            {ach.name}
          </Typography>
          <Typography type="bodySmall" variant="dimmer">
            {ach.description}
          </Typography>
          <div style={{ width: '100%', marginTop: '0.2rem' }}>
            <ProgressBar percentage={ach.progress} fillColor="#809be6" />
          </div>
        </div>
      </div>

      <div style={{ display: 'flex', alignItems: 'center', gap: '1rem', flexShrink: 0 }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.4rem' }}>
          <Icon name="Gamerscore" role="neutral" type="small" />
          <Typography type="body">{ach.gamerScore}</Typography>
        </div>
        {ach.hasReward && (
          <div className={`ore-t2-sm-ach-reward-slot ${ach.isRewardOwned ? 'is-owned' : ''}`}>
            <img
              src={ach.rewardImageUrl ?? ASSETS.achPlaceholderReward}
              alt={ach.rewardTitle ?? '奖励'}
              style={
                ach.iconMode === 'cover' && ach.rewardImageUrl === ach.imageUrl
                  ? { width: '100%', height: '100%', objectFit: 'cover', imageRendering: 'pixelated' }
                  : { width: '3.8rem', height: '3.8rem', objectFit: 'contain', imageRendering: 'pixelated' }
              }
            />
            {!ach.isRewardOwned && (
              <div className="ore-t2-sm-ach-reward-lock">
                <Icon name="Locked" color="#ffffff" type="small" />
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );

  return (
    <TemplateViewport ctx={ctx}>
      <VanillaScreenLayout title="成就" onBack={() => ctx.onNavigate?.('/profile/overview')}>
        <div className="ore-t2-sm-panorama-stage">
          <div className="ore-t2-sm-panorama-bg" aria-hidden="true" />
          <div className="ore-t2-sm-panorama-scrim" aria-hidden="true" />
          <div className="ore-t2-sm-panorama-content">
            {rawState === 'not-available' ? (
              <div style={{ padding: '2rem' }}>
                <EmptyStateMessage
                  imgSrc={ASSETS.achEmpty}
                  title="成就在预览版中不可用"
                  text="你可以在 Minecraft 发行版本中于此处查看成就。"
                  buttons={[{ label: '返回', role: 'primary', onClick: () => ctx.onNavigate?.('/profile/overview') }]}
                />
              </div>
            ) : rawState === 'loading-failed' ? (
              <div style={{ padding: '2rem' }}>
                <EmptyStateMessage
                  imgSrc={ASSETS.genericError}
                  title="成就无法加载"
                  text="成就无法加载。请重试或检查你的网络连接。"
                  buttons={[{ label: '再试一次', role: 'primary', onClick: () => play('random.click') }]}
                />
              </div>
            ) : rawState === 'loading-slow' ? (
              <div
                style={{
                  flex: 1,
                  display: 'flex',
                  flexDirection: 'column',
                  alignItems: 'center',
                  justifyContent: 'center',
                  gap: '1.2rem',
                }}
              >
                <LoadingSpinner sizeRem={3.2} />
                <Typography type="body" variant="dimmer">
                  正在从 Xbox Live 同步成就进度...
                </Typography>
              </div>
            ) : (
              <div className="ore-t2-sm-two-col">
                {/* Left Summary Card (Exact Bedrock 1.26.71 AchievementsSummary) */}
                <div className="ore-t2-sm-left-rail">
                  <div className="ore-t2-sm-ach-summary-card">
                    <div className="ore-t2-sm-ach-book-wrap">
                      <div className="ore-t2-sm-ach-book-top">
                        <img src={bookImage} alt="成就进度" className="ore-t2-sm-ach-book-img" />
                        <div className="ore-t2-sm-ach-pct">{pct}%</div>
                      </div>
                      <Typography type="body">
                        已完成 {unlockedCount} 个 共 {totalCount} 个
                      </Typography>
                    </div>

                    <div className="ore-t2-sm-ach-stat-row">
                      <Icon name="Hourglass" role="neutral" />
                      <div className="ore-t2-sm-ach-stat-meta">
                        <Typography type="captionShort" variant="dimmer">
                          进行中
                        </Typography>
                        <Typography type="body">{inProgressCount}</Typography>
                      </div>
                    </div>

                    <div className="ore-t2-sm-ach-stat-row">
                      <Icon name="Hanger" role="neutral" />
                      <div className="ore-t2-sm-ach-stat-meta">
                        <Typography type="captionShort" variant="dimmer">
                          奖励
                        </Typography>
                        <Typography type="body">
                          {rewardsOwned}/{rewardsTotal}
                        </Typography>
                      </div>
                    </div>

                    <div className="ore-t2-sm-ach-stat-row">
                      <Icon name="Gamerscore" role="neutral" />
                      <div className="ore-t2-sm-ach-stat-meta">
                        <Typography type="captionShort" variant="dimmer">
                          玩家分数
                        </Typography>
                        <Typography type="body">
                          {earnedGs}/{maxGs}
                        </Typography>
                      </div>
                    </div>

                    <div className="ore-t2-sm-ach-stat-row">
                      <Icon name="Time" role="neutral" />
                      <div className="ore-t2-sm-ach-stat-meta">
                        <Typography type="captionShort" variant="dimmer">
                          游戏时间
                        </Typography>
                        <Typography type="body">3 小时</Typography>
                      </div>
                    </div>
                  </div>
                </div>

                {/* Right Compact Toolbar + Colored Category Sections */}
                <div className="ore-t2-sm-right-main">
                  <div style={{ display: 'flex', alignItems: 'center', gap: '0.8rem' }}>
                    <SquareIconButton
                      icon={layout === 'list' ? 'Grid' : 'List'}
                      variant="secondary"
                      data-testid="achievements-layout-button"
                      narrationText="切换列表或网格布局"
                      onClick={() => {
                        play('random.click');
                        setLayout((prev) => (prev === 'list' ? 'grid' : 'list'));
                      }}
                    />
                    <SquareIconButton
                      icon="Filter"
                      variant="secondary"
                      data-testid="achievements-filter-button"
                      narrationText={`筛选和排序：${FILTER_LABELS[filter]}`}
                      onClick={() => setFilterModalOpen(true)}
                    />
                    {filter !== 'DEFAULT' && (
                      <Tag role="informative" bordered>
                        {FILTER_LABELS[filter]}
                      </Tag>
                    )}
                  </div>

                  <ScrollView inputMode={ctx.inputMode} style={{ flex: 1 }}>
                    {groupedSections.length === 0 ? (
                      <div style={{ padding: '1.2rem' }}>
                        <EmptyStateMessage
                          imgSrc={ASSETS.achNoInProgress}
                          title="暂无匹配的成就"
                          text="切换上方筛选条件或在游戏中解锁更多成就。"
                          buttons={[
                            {
                              label: '恢复默认排序',
                              role: 'primary',
                              onClick: () => setFilter('DEFAULT'),
                            },
                          ]}
                        />
                      </div>
                    ) : (
                      <div style={{ display: 'flex', flexDirection: 'column', paddingRight: '0.4rem' }}>
                        {groupedSections.map((sec) => {
                          const tabCls =
                            sec.tone === 'green'
                              ? 'ore-t2-sm-ach-section-tab ore-t2-sm-ach-section-tab--green'
                              : sec.tone === 'purple'
                                ? 'ore-t2-sm-ach-section-tab ore-t2-sm-ach-section-tab--purple'
                                : 'ore-t2-sm-ach-section-tab';
                          const barCls =
                            sec.tone === 'green'
                              ? 'ore-t2-sm-ach-section-bar ore-t2-sm-ach-section-bar--green'
                              : sec.tone === 'purple'
                                ? 'ore-t2-sm-ach-section-bar ore-t2-sm-ach-section-bar--purple'
                                : 'ore-t2-sm-ach-section-bar';
                          return (
                            <div key={sec.id} className="ore-t2-sm-ach-section">
                              <div className={tabCls}>{sec.label}</div>
                              <div className={barCls} />
                              <div
                                className="ore-t2-sm-ach-section-body"
                                style={
                                  layout === 'grid'
                                    ? {
                                        display: 'grid',
                                        gridTemplateColumns: 'repeat(2, minmax(0, 1fr))',
                                      }
                                    : undefined
                                }
                              >
                                {sec.items.map(renderAchievementCard)}
                              </div>
                            </div>
                          );
                        })}
                      </div>
                    )}
                  </ScrollView>
                </div>
              </div>
            )}
          </div>
        </div>

        <ModalMenu
          contained
          isOpen={filterModalOpen}
          title="筛选和排序"
          items={filterMenuItems}
          selectedId={filter}
          onClose={() => setFilterModalOpen(false)}
          onItemSelect={(item) => {
            setFilter(item.id as AchievementFilter);
            setFilterModalOpen(false);
          }}
          inputMode={ctx.inputMode}
        />
      </VanillaScreenLayout>
    </TemplateViewport>
  );
}

/* ==========================================================================
 * 2. AchievementDetail (achievement_detail)
 * Detailed achievement info, tracking toggle, and character creator reward card
 * ========================================================================== */

export function AchievementDetailTemplate({
  ctx,
}: {
  readonly ctx: T2TemplateRenderContext;
}): React.ReactElement {
  const { play } = useSound();
  const preset = ctx.mockPreset ?? 'default';

  const [selectedAchIdx, setSelectedAchIdx] = useState(3); // ach-3 狙击手对决 (60%, has reward)
  const [tracked, setTracked] = useState(true);
  const [snack, setSnack] = useState<string | null>(null);

  const ach = MOCK_ACHIEVEMENTS[selectedAchIdx] ?? MOCK_ACHIEVEMENTS[3];

  const handleToggleTrack = (): void => {
    play('random.click');
    const next = !tracked;
    setTracked(next);
    const msg = next ? '成就正在进行中' : '成就不再进行中';
    setSnack(msg);
    window.setTimeout(() => setSnack((prev) => (prev === msg ? null : prev)), 2400);
  };

  return (
    <TemplateViewport ctx={ctx}>
      <VanillaScreenLayout
        title="成就详细信息"
        onBack={() => ctx.onNavigate?.('/achievements')}
        navbarRight={
          <Button
            variant="secondary"
            onClick={() => {
              play('random.click');
              setSelectedAchIdx((i) => (i + 1) % MOCK_ACHIEVEMENTS.length);
            }}
          >
            切换成就样本 ({selectedAchIdx + 1}/{MOCK_ACHIEVEMENTS.length})
          </Button>
        }
      >
        {preset === 'error' ? (
          <div style={{ padding: '2rem' }}>
            <EmptyStateMessage
              imgSrc={ASSETS.genericError}
              title="成就无法加载"
              text="成就无法加载。请重试或检查你的网络连接。"
              buttons={[{ label: '返回成就列表', role: 'primary', onClick: () => ctx.onNavigate?.('/achievements') }]}
            />
          </div>
        ) : (
          <ScrollView inputMode={ctx.inputMode} style={{ flex: 1 }}>
            <div className="ore-t2-sm-scroll-pad" style={{ maxWidth: '88rem', margin: '0 auto' }}>
              <OptionPanel>
                <div style={{ display: 'flex', alignItems: 'center', gap: '1.6rem', flexWrap: 'wrap' }}>
                  <div
                    className={`ore-t2-sm-ach-icon-box ${!ach.isLocked ? 'is-unlocked' : ''}`}
                    style={{ width: '11.2rem', height: '6.3rem', flex: '0 0 11.2rem' }}
                  >
                    <img
                      src={ach.imageUrl}
                      alt={ach.name}
                      style={
                        ach.iconMode === 'cover'
                          ? {
                              width: '100%',
                              height: '100%',
                              objectFit: 'cover',
                              imageRendering: 'pixelated',
                              filter: ach.isLocked ? 'grayscale(0.5)' : undefined,
                            }
                          : {
                              width: '4.8rem',
                              height: '4.8rem',
                              objectFit: 'contain',
                              imageRendering: 'pixelated',
                            }
                      }
                    />
                  </div>
                  <div style={{ flex: 1, minWidth: '20rem', display: 'flex', flexDirection: 'column', gap: '0.6rem' }}>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '0.8rem', flexWrap: 'wrap' }}>
                      <Typography type="header4A">{ach.name}</Typography>
                      <Tag role={ach.isLocked ? 'neutral100' : 'primary'} bordered>
                        {ach.isLocked ? '已锁定' : '已完成'}
                      </Tag>
                    </div>
                    <Typography type="body" variant="dimmer">
                      {ach.description}
                    </Typography>
                  </div>
                  {ach.isLocked && (
                    <Button
                      variant={tracked ? 'secondary' : 'primary'}
                      Icon={tracked ? 'Cross' : 'Checkmark'}
                      onClick={handleToggleTrack}
                    >
                      {tracked ? '从进行中移除' : '设为进行中'}
                    </Button>
                  )}
                </div>
              </OptionPanel>

              <DescriptionList>
                <DescriptionList.Pair icon="Gamerscore" label="玩家分数" value={`${ach.gamerScore} G`} />
                <DescriptionList.Pair icon="Achievements" label="成就分类" value={ach.categoryZh} />
                <DescriptionList.Pair
                  icon={ach.isLocked ? 'Locked' : 'Unlocked'}
                  label="当前状态"
                  value={ach.isLocked ? (tracked ? '进行中（已追踪）' : '已锁定') : `已完成（${ach.unlockedDate ?? '最近'}）`}
                />
                <DescriptionList.Progress
                  icon="Hourglass"
                  label="解锁进度"
                  value={ach.progress}
                  total={100}
                  fillColor={ach.isLocked ? '#8cb3ff' : '#6cc349'}
                />
              </DescriptionList>

              {ach.hasReward && (
                <OptionPanel>
                  <Typography type="sectionHeader">奖励</Typography>
                  <Spacing size={2} />
                  <div className="ore-t2-sm-reward-box">
                    <div
                      style={{
                        position: 'relative',
                        width: '6.8rem',
                        height: '6.8rem',
                        display: 'flex',
                        alignItems: 'center',
                        justifyContent: 'center',
                      }}
                    >
                      <img
                        src={ach.isRewardOwned ? ASSETS.achRewardUnlocked : ASSETS.achRewardLocked}
                        alt=""
                        style={{ position: 'absolute', inset: 0, width: '100%', height: '100%', imageRendering: 'pixelated' }}
                      />
                      <img
                        src={ASSETS.achPlaceholderReward}
                        alt=""
                        style={{ width: '4.4rem', height: '4.4rem', imageRendering: 'pixelated', position: 'relative', zIndex: 1 }}
                      />
                    </div>
                    <div style={{ flex: 1, minWidth: 0 }}>
                      <Typography type="header6">{ach.rewardTitle ?? '专属角色创建器装扮'}</Typography>
                      <Typography type="captionShort" variant="dimmer">
                        {ach.isRewardOwned ? '奖励已解锁，可在更衣室中穿戴' : '解锁此成就后即可免费领取该装扮奖励'}
                      </Typography>
                    </div>
                    <Button
                      variant={ach.isRewardOwned ? 'primary' : 'secondary'}
                      Icon="Hanger"
                      onClick={() => {
                        play('random.click');
                        setSnack(`正在打开角色创建器预览：${ach.rewardTitle ?? '成就奖励'}`);
                      }}
                    >
                      查看奖励
                    </Button>
                  </div>
                </OptionPanel>
              )}
            </div>
          </ScrollView>
        )}

        {snack && <div className="ore-t2-sm-snackbar">{snack}</div>}
      </VanillaScreenLayout>
    </TemplateViewport>
  );
}

/* ==========================================================================
 * 3. Profile (profile)
 * Supports all 6 verified sub-routes:
 *   overview | stats | friends-list | compare-stats | followers-list | set-featured-screenshot
 * ========================================================================== */

type ProfileTab =
  | 'overview'
  | 'stats'
  | 'friends-list'
  | 'compare-stats'
  | 'followers-list'
  | 'set-featured-screenshot';

function resolveProfileTab(ctx: T2TemplateRenderContext): ProfileTab {
  const raw = (ctx.activeTab ?? ctx.variant ?? 'overview') as ProfileTab;
  const valid: readonly ProfileTab[] = [
    'overview',
    'stats',
    'friends-list',
    'compare-stats',
    'followers-list',
    'set-featured-screenshot',
  ];
  return valid.includes(raw) ? raw : 'overview';
}

export function ProfileTemplate({
  ctx,
}: {
  readonly ctx: T2TemplateRenderContext;
}): React.ReactElement {
  const { play } = useSound();
  const preset = ctx.mockPreset ?? 'default';

  const [tab, setTab] = useState<ProfileTab>(() => resolveProfileTab(ctx));
  const [featuredShotId, setFeaturedShotId] = useState<string>(MOCK_SCREENSHOTS[0].id);
  const [pendingFeaturedId, setPendingFeaturedId] = useState<string>(MOCK_SCREENSHOTS[0].id);
  const [optionsOpen, setOptionsOpen] = useState(false);
  const [shareOpen, setShareOpen] = useState(false);
  const [snack, setSnack] = useState<string | null>(null);

  useEffect(() => {
    setTab(resolveProfileTab(ctx));
  }, [ctx.activeTab, ctx.variant]);

  const featuredShot =
    MOCK_SCREENSHOTS.find((s) => s.id === featuredShotId) ?? MOCK_SCREENSHOTS[0];

  const headerTitle =
    tab === 'friends-list'
      ? '好友'
      : tab === 'followers-list'
        ? '粉丝'
        : tab === 'compare-stats'
          ? '统计比较'
          : tab === 'set-featured-screenshot'
            ? '设置精选截图'
            : '您的档案';

  const isMainHub = tab === 'overview' || tab === 'stats';
  const unlockedAchievements = useMemo(
    () => [...MOCK_ACHIEVEMENTS.filter((a) => !a.isLocked)].reverse(),
    [],
  );

  return (
    <TemplateViewport ctx={ctx}>
      <VanillaScreenLayout
        title={headerTitle}
        onBack={() => {
          if (!isMainHub) {
            setTab('overview');
          } else {
            ctx.onNavigate?.('/play');
          }
        }}
        navbarRight={
          <Button
            variant="secondary"
            Icon="Friends"
            onClick={() => ctx.onNavigate?.('/friends-drawer')}
          >
            社交 (2)
          </Button>
        }
      >
        <div className="ore-t2-sm-panorama-stage">
          <div className="ore-t2-sm-panorama-bg" aria-hidden="true" />
          <div className="ore-t2-sm-panorama-scrim" aria-hidden="true" />
          <div className="ore-t2-sm-panorama-content">
            {preset === 'error' ? (
              <div style={{ padding: '2rem' }}>
                <EmptyStateMessage
                  imgSrc={ASSETS.genericError}
                  title="无法加载玩家档案"
                  text="请检查网络状态后重试。"
                  buttons={[{ label: '再试一次', role: 'primary', onClick: () => play('random.click') }]}
                />
              </div>
            ) : isMainHub ? (
              <div className="ore-t2-sm-profile-two-col">
                {/* Left Profile Summary Card (Official Bedrock 1.26.71) */}
                <div className="ore-t2-sm-profile-left-card">
                  <div className="ore-t2-sm-profile-cover">
                    <img src={featuredShot.imageUrl} alt={featuredShot.title} />
                    <div className="ore-t2-sm-profile-cover-edit">
                      <SquareIconButton
                        icon="EditImage"
                        variant="secondary"
                        data-testid="set-featured-image-button"
                        narrationText="更换精选背景"
                        onClick={() => {
                          play('random.click');
                          setTab('set-featured-screenshot');
                        }}
                      />
                    </div>
                  </div>
                  <div className="ore-t2-sm-profile-card-body">
                    <div style={{ display: 'flex', alignItems: 'center', gap: '1.2rem' }}>
                      <PlayerAvatar src={CURRENT_USER.avatar} variant="large" status="in_game" />
                      <div style={{ flex: 1, minWidth: 0, display: 'flex', flexDirection: 'column', gap: '0.2rem' }}>
                        <Typography type="header5A" overflowEllipsis>
                          {CURRENT_USER.gamertag}
                        </Typography>
                        <Typography type="bodySmall" variant="dimmer" overflowEllipsis>
                          正在游玩 Minecraft
                        </Typography>
                      </div>
                    </div>

                    <div className="ore-t2-sm-drawer-action-row">
                      <div className="ore-t2-sm-drawer-action-grow">
                        <Button
                          variant="secondary"
                          Icon="Hanger"
                          fullWidth
                          onClick={() => {
                            play('random.click');
                            setSnack('已打开更衣室角色编辑器');
                          }}
                        >
                          更衣室
                        </Button>
                      </div>
                      <div style={{ flexShrink: 0 }}>
                        <SquareIconButton
                          icon="Options"
                          variant="secondary"
                          data-testid="options-button"
                          narrationText="档案选项"
                          onClick={() => setOptionsOpen(true)}
                        />
                      </div>
                    </div>
                  </div>
                </div>

                {/* Right Tabbed Overview / Stats */}
                <div className="ore-t2-sm-right-main">
                  <TabBar
                    value={tab}
                    onChange={(v) => setTab(v as ProfileTab)}
                    inputMode={ctx.inputMode}
                    tabs={[
                      { value: 'overview', label: '概览' },
                      { value: 'stats', label: '属性' },
                    ]}
                  />

                  <ScrollView inputMode={ctx.inputMode} style={{ flex: 1 }}>
                    <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem', paddingRight: '0.4rem' }}>
                      {tab === 'overview' && (
                        <>
                          {/* Screenshots Gallery Row */}
                          <div
                            role="button"
                            tabIndex={0}
                            className="ore-t2-sm-profile-summary-row"
                            onClick={() => {
                              play('random.click');
                              ctx.onNavigate?.('/screenshot-showcase');
                            }}
                          >
                            <div style={{ display: 'flex', alignItems: 'center', gap: '1.2rem' }}>
                              <Icon name="Album" role="informative" />
                              <div>
                                <Typography type="bodySmall" variant="dimmer">
                                  截图库
                                </Typography>
                                <Typography type="header5A">4/100</Typography>
                              </div>
                            </div>
                          </div>

                          {/* Achievements Summary Row */}
                          <div
                            role="button"
                            tabIndex={0}
                            className="ore-t2-sm-profile-summary-row"
                            onClick={() => {
                              play('random.click');
                              ctx.onNavigate?.('/achievements');
                            }}
                          >
                            <div style={{ display: 'flex', alignItems: 'center', gap: '1.2rem' }}>
                              <img
                                src={ASSETS.achBook50}
                                alt=""
                                style={{ width: '3.2rem', height: '3.2rem', objectFit: 'contain', imageRendering: 'pixelated' }}
                              />
                              <div>
                                <Typography type="bodySmall" variant="dimmer">
                                  成就
                                </Typography>
                                <Typography type="header5A">3/6</Typography>
                              </div>
                            </div>
                            <div style={{ display: 'flex', alignItems: 'center', gap: '0.4rem' }}>
                              <Icon name="Gamerscore" role="neutral" type="small" />
                              <Typography type="body" variant="dimmer">
                                80/180
                              </Typography>
                            </div>
                          </div>

                          {/* Recently Completed Achievements Section */}
                          <div className="ore-t2-sm-ach-section">
                            <div className="ore-t2-sm-ach-section-tab ore-t2-sm-ach-section-tab--green">
                              最近完成的成就
                            </div>
                            <div className="ore-t2-sm-ach-section-bar ore-t2-sm-ach-section-bar--green" />
                            <div className="ore-t2-sm-ach-section-body">
                              {unlockedAchievements.map((ach) => (
                                <div
                                  key={ach.id}
                                  role="button"
                                  tabIndex={0}
                                  className="ore-t2-sm-ach-card"
                                  onClick={() => {
                                    play('random.click');
                                    ctx.onNavigate?.(`/achievement-detail/${ach.id}`);
                                  }}
                                >
                                  <div className="ore-t2-sm-ach-icon-box is-unlocked">
                                    <img
                                      src={ach.imageUrl}
                                      alt={ach.name}
                                      style={
                                        ach.iconMode === 'cover'
                                          ? { width: '100%', height: '100%', objectFit: 'cover', imageRendering: 'pixelated' }
                                          : { width: '3.6rem', height: '3.6rem', objectFit: 'contain', imageRendering: 'pixelated' }
                                      }
                                    />
                                  </div>
                                  <div style={{ flex: 1, minWidth: 0, display: 'flex', flexDirection: 'column', gap: '0.4rem' }}>
                                    <Typography type="header6" overflowEllipsis>
                                      {ach.name}
                                    </Typography>
                                    <Typography type="bodySmall" variant="dimmer">
                                      {ach.description}
                                    </Typography>
                                    <ProgressBar percentage={100} fillColor="#809be6" />
                                  </div>
                                  <div style={{ display: 'flex', alignItems: 'center', gap: '0.8rem', flexShrink: 0 }}>
                                    <div style={{ display: 'flex', alignItems: 'center', gap: '0.4rem' }}>
                                      <Icon name="Gamerscore" role="neutral" type="small" />
                                      <Typography type="body">{ach.gamerScore}</Typography>
                                    </div>
                                    {ach.hasReward && (
                                      <div className="ore-t2-sm-ach-reward-slot is-owned">
                                        <img
                                          src={ach.rewardImageUrl ?? ASSETS.achPlaceholderReward}
                                          alt={ach.rewardTitle ?? '奖励'}
                                          style={
                                            ach.iconMode === 'cover' && ach.rewardImageUrl === ach.imageUrl
                                              ? { width: '100%', height: '100%', objectFit: 'cover', imageRendering: 'pixelated' }
                                              : { width: '3.8rem', height: '3.8rem', objectFit: 'contain', imageRendering: 'pixelated' }
                                          }
                                        />
                                      </div>
                                    )}
                                  </div>
                                </div>
                              ))}
                            </div>
                          </div>
                        </>
                      )}

                      {tab === 'stats' && (
                        <>
                          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                            <Typography type="header6">游戏统计数据</Typography>
                            <Button variant="primary" onClick={() => setTab('compare-stats')}>
                              比较统计数据
                            </Button>
                          </div>
                          <div className="ore-t2-sm-stat-grid">
                            {MOCK_PLAYER_STATS.map((st) => (
                              <div key={st.id} className="ore-t2-sm-stat-card">
                                <Icon name={st.icon} role="primaryTint" />
                                <div style={{ flex: 1 }}>
                                  <Typography type="captionShort" variant="dimmer">
                                    {st.label}
                                  </Typography>
                                  <Typography type="header4A">{st.selfDisplay}</Typography>
                                </div>
                              </div>
                            ))}
                          </div>
                        </>
                      )}
                    </div>
                  </ScrollView>
                </div>
              </div>
            ) : (
              <ScrollView inputMode={ctx.inputMode} style={{ flex: 1 }}>
                <div className="ore-t2-sm-scroll-pad">

              {tab === 'friends-list' && (
                <div style={{ display: 'flex', flexDirection: 'column', gap: '0.8rem' }}>
                  <Typography type="sectionHeader">
                    好友 ({preset === 'empty' ? 0 : MOCK_FRIENDS.filter((f) => f.isFriend).length})
                  </Typography>
                  {preset === 'empty' ? (
                    <EmptyStateMessage
                      imgSrc={ASSETS.peopleEmpty}
                      title="暂无好友"
                      text="点击搜索玩家添加新的游戏伙伴。"
                    />
                  ) : (
                    MOCK_FRIENDS.filter((f) => f.isFriend).map((f) => (
                      <div key={f.xuid} className="ore-t2-sm-player-row">
                        <PlayerAvatar src={f.avatar} variant="medium" status={f.status} />
                        <div className="ore-t2-sm-player-meta">
                          <Typography type="body">{f.gamertag}</Typography>
                          <Typography type="captionShort" variant="dimmer">
                            {f.presenceText} · {f.gamerscore}G
                          </Typography>
                        </div>
                        <Button variant="secondary" onClick={() => setTab('compare-stats')}>
                          比较统计数据
                        </Button>
                      </div>
                    ))
                  )}
                </div>
              )}

              {tab === 'followers-list' && (
                <div style={{ display: 'flex', flexDirection: 'column', gap: '0.8rem' }}>
                  <Typography type="sectionHeader">粉丝</Typography>
                  {preset === 'empty' ? (
                    <EmptyStateMessage
                      imgSrc={ASSETS.peopleEmpty}
                      title="没有关注者"
                      text="你已经添加了所有关注者！请稍后再来查看。"
                    />
                  ) : (
                    MOCK_FRIENDS.filter((f) => f.isFollower).map((f) => (
                      <div key={f.xuid} className="ore-t2-sm-player-row">
                        <PlayerAvatar src={f.avatar} variant="medium" status={f.status} />
                        <div className="ore-t2-sm-player-meta">
                          <Typography type="body">{f.gamertag}</Typography>
                          <Typography type="captionShort" variant="dimmer">
                            {f.isFriend ? '已互为好友' : '已将你添加为好友'}
                          </Typography>
                        </div>
                        <Button
                          variant={f.isFriend ? 'secondary' : 'primary'}
                          onClick={() => setSnack(`已更新与 ${f.gamertag} 的好友关系`)}
                        >
                          {f.isFriend ? '已互相关注' : '回加好友'}
                        </Button>
                      </div>
                    ))
                  )}
                </div>
              )}

              {tab === 'compare-stats' && (
                <div style={{ display: 'flex', flexDirection: 'column', gap: '1.2rem' }}>
                  <OptionPanel>
                    <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-around', gap: '1.6rem' }}>
                      <div style={{ display: 'flex', alignItems: 'center', gap: '0.8rem' }}>
                        <PlayerAvatar src={CURRENT_USER.avatar} variant="large" status="in_game" />
                        <div>
                          <Typography type="header6">{CURRENT_USER.gamertag}</Typography>
                          <Tag role="primary">你</Tag>
                        </div>
                      </div>
                      <Typography type="header5A" variant="dimmer">
                        VS
                      </Typography>
                      <div style={{ display: 'flex', alignItems: 'center', gap: '0.8rem' }}>
                        <PlayerAvatar src={MOCK_FRIENDS[0].avatar} variant="large" status="in_game" />
                        <div>
                          <Typography type="header6">{MOCK_FRIENDS[0].gamertag}</Typography>
                          <Tag role="informative">好友</Tag>
                        </div>
                      </div>
                    </div>
                  </OptionPanel>

                  {MOCK_PLAYER_STATS.map((st) => {
                    const maxV = Math.max(st.selfValue, st.otherValue, 1);
                    const selfPct = Math.round((st.selfValue / maxV) * 100);
                    const otherPct = Math.round((st.otherValue / maxV) * 100);
                    return (
                      <OptionPanel key={st.id}>
                        <div style={{ display: 'flex', alignItems: 'center', gap: '0.6rem', marginBottom: '0.8rem' }}>
                          <Icon name={st.icon} role="neutral" />
                          <Typography type="header6">{st.label}</Typography>
                        </div>
                        <div style={{ display: 'flex', flexDirection: 'column', gap: '0.6rem' }}>
                          <div>
                            <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '0.2rem' }}>
                              <Typography type="captionShort">{CURRENT_USER.gamertag}</Typography>
                              <Typography type="captionShort">{st.selfDisplay}</Typography>
                            </div>
                            <ProgressBar percentage={selfPct} tall fillColor="#6cc349" />
                          </div>
                          <div>
                            <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '0.2rem' }}>
                              <Typography type="captionShort" variant="dimmer">
                                {MOCK_FRIENDS[0].gamertag}
                              </Typography>
                              <Typography type="captionShort" variant="dimmer">
                                {st.otherDisplay}
                              </Typography>
                            </div>
                            <ProgressBar percentage={otherPct} tall fillColor="#8cb3ff" />
                          </div>
                        </div>
                      </OptionPanel>
                    );
                  })}
                </div>
              )}

              {tab === 'set-featured-screenshot' && (
                <div style={{ display: 'flex', flexDirection: 'column', gap: '1.2rem' }}>
                  <Banner role="informative" icon="Image">
                    选择一张截图作为你个人档案顶部的精选背景封面。
                  </Banner>
                  <div className="ore-t2-sm-shot-grid">
                    {MOCK_SCREENSHOTS.map((shot) => {
                      const isPicked = pendingFeaturedId === shot.id;
                      return (
                        <div
                          key={shot.id}
                          className={`ore-t2-sm-shot-tile ${isPicked ? 'is-selected' : ''}`}
                          onClick={() => {
                            play('random.click');
                            setPendingFeaturedId(shot.id);
                          }}
                        >
                          <div className="ore-t2-sm-shot-thumb">
                            <img src={shot.imageUrl} alt={shot.title} />
                            {isPicked && (
                              <div className="ore-t2-sm-shot-badges">
                                <Tag role="primary" icon="Checkmark">
                                  已选中
                                </Tag>
                              </div>
                            )}
                          </div>
                          <div style={{ padding: '0.6rem 0.8rem' }}>
                            <Typography type="captionShort" overflowEllipsis>
                              {shot.title}
                            </Typography>
                          </div>
                        </div>
                      );
                    })}
                  </div>
                  <Divider />
                  <div style={{ display: 'flex', justifyContent: 'flex-end', gap: '0.8rem' }}>
                    <Button
                      variant="secondary"
                      data-testid="cancel-selection"
                      onClick={() => setTab('overview')}
                    >
                      取消
                    </Button>
                    <Button
                      variant="primary"
                      data-testid="submit-selection"
                      onClick={() => {
                        play('random.click');
                        setFeaturedShotId(pendingFeaturedId);
                        setTab('overview');
                        setSnack('已更新个人档案精选截图');
                      }}
                    >
                      确认设为精选
                    </Button>
                  </div>
                </div>
              )}
                </div>
              </ScrollView>
            )}
          </div>
        </div>

        <ModalMenu
          contained
          isOpen={optionsOpen}
          title="档案选项"
          items={[
            { id: 'friends', label: '好友列表' },
            { id: 'followers', label: '粉丝列表' },
            { id: 'compare', label: '比较统计数据' },
            { id: 'manage-showcase', label: '管理展示相册' },
            { id: 'share', label: '分享个人档案' },
            { id: 'report', label: '举报玩家' },
          ]}
          onClose={() => setOptionsOpen(false)}
          onItemSelect={(item) => {
            setOptionsOpen(false);
            if (item.id === 'friends') setTab('friends-list');
            else if (item.id === 'followers') setTab('followers-list');
            else if (item.id === 'manage-showcase') ctx.onNavigate?.('/manage-showcase');
            else if (item.id === 'compare') setTab('compare-stats');
            else if (item.id === 'share') setShareOpen(true);
            else setSnack('已打开玩家举报流程');
          }}
          inputMode={ctx.inputMode}
        />

        <Modal contained open={shareOpen} onOverlayClick={() => setShareOpen(false)}>
          <Modal.Header onClose={() => setShareOpen(false)}>分享个人档案</Modal.Header>
          <Modal.Content center>
            <QRCode qrCodeSrc={`qr://profile/${CURRENT_USER.xuid}`} width="13rem" height="13rem" />
            <Typography type="body">{CURRENT_USER.gamertag}</Typography>
          </Modal.Content>
          <Modal.Buttons>
            <Button variant="primary" onClick={() => setShareOpen(false)}>
              关闭
            </Button>
          </Modal.Buttons>
        </Modal>

        {snack && <div className="ore-t2-sm-snackbar">{snack}</div>}
      </VanillaScreenLayout>
    </TemplateViewport>
  );
}

/* ==========================================================================
 * 4. RedirectProfile (redirect_profile)
 * JS-only redirect /profile -> /profile/overview (keepQuery: true)
 * ========================================================================== */

export function RedirectProfileTemplate({
  ctx,
}: {
  readonly ctx: T2TemplateRenderContext;
}): React.ReactElement {
  return (
    <RedirectTemplateCard
      ctx={ctx}
      sourceRoute="/profile"
      targetRoute="/profile/overview"
      entryHtml="index.html"
      keepQuery
      zhTitle="玩家档案默认重定向"
      explanation="Bedrock 1.26.71 JS 路由重定向节点（WDe -> <ae>）：访问 /profile 时保留所有查询参数并自动重定向至默认概览标签页 /profile/overview。"
    />
  );
}
