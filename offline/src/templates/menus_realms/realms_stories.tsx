/* ==========================================================================
 * Bedrock 1.26.71 Ore UI — Realms Stories, Comments, Timeline, Moderation & Redirects
 * Implements 15 / 40 verified Realms T2 screen templates:
 *   1. realms_stories (feed | timeline | members)
 *   2. realms_stories_opted_out_members
 *   3. realms_story_comments
 *   4. realms_story_entry_route (redirect)
 *   5. post_to_realm_stories
 *   6. realms_story_share_link_modal
 *   7. realms_new_story
 *   8. realms_new_story_screenshot_gallery
 *   9. timeline_opt_in_required
 *  10. realms_stories_report_feed_item (story | comment | reportedItem)
 *  11. realms_stories_settings
 *  12. moderate_realms_feed
 *  13. realms_feed_notifiers
 *  14. redirect_realms_stories (redirect)
 *  15. redirect_realms_story_entry_route (redirect)
 * ========================================================================== */

import React, { useEffect, useState } from 'react';
import { resolveOreUrl } from '../../core/assets';
import {
  BaseTextField,
  Button,
  CenteredPageLayout,
  Checkbox,
  Divider,
  Dropdown,
  Icon,
  Image,
  NineSliceButton,
  OptionPanel,
  PanelWithAction,
  PlayerAvatar,
  ProfanityFilteredTextField,
  QRCode,
  Spacing,
  Switch,
  TextField,
  Typography,
  VanillaScreenLayout,
} from '../../components/menus_core';
import {
  Banner,
  CountBadge,
  EmptyStateMessage,
  HardcoreHeart,
  InputLegend,
  LoadingSpinner,
  Modal,
  ModalMenu,
  NavigationBarLayout,
  Pagination,
  PlayerCountBadge,
  ScrollView,
  SectionHeader,
  SemanticListItem,
  TabBar,
  Tag,
} from '../../components/menus_containers';
import {
  isPresetEmpty,
  isPresetError,
  MOCK_REALM_MEMBERS,
  MOCK_REALM_STORIES,
  MOCK_REALMS,
  MOCK_REPORT_REASONS,
  MOCK_REPORTED_ITEMS,
  MOCK_SCREENSHOTS,
  MOCK_STORY_COMMENTS,
  MOCK_TIMELINE_SESSIONS,
  REALMS_ASSETS,
  type MockReportedFeedItem,
  type MockStoryComment,
  type MockStoryPost,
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

/* ==================== 1. RealmsStories (/realms-stories/:tab/:realmId?) ==================== */

type StoriesTab = 'feed' | 'timeline' | 'members';

export function RealmsStoriesTemplate({ ctx }: RealmsTemplateProps): React.ReactElement {
  const sfx = useRealmsSound();
  const narrow = isEffectiveNarrow(ctx);
  const resolvedInitTab: StoriesTab =
    ctx.activeTab === 'timeline' || ctx.variant === 'timeline'
      ? 'timeline'
      : ctx.activeTab === 'members' || ctx.variant === 'members'
        ? 'members'
        : 'feed';

  const [tab, setTab] = useState<StoriesTab>(resolvedInitTab);
  const [stories, setStories] = useState<readonly MockStoryPost[]>(MOCK_REALM_STORIES);
  const [page, setPage] = useState(1);
  const [lightboxImage, setLightboxImage] = useState<string | null>(null);
  const [optionsPost, setOptionsPost] = useState<MockStoryPost | null>(null);
  const [memberSearch, setMemberSearch] = useState('');
  const [memberFilter, setMemberFilter] = useState<'all' | 'online' | 'admin'>('all');
  const [toast, setToast] = useState<string | null>(null);

  useEffect(() => {
    const t = ctx.activeTab ?? ctx.variant;
    if (t === 'feed' || t === 'timeline' || t === 'members') {
      setTab(t);
    }
  }, [ctx.activeTab, ctx.variant]);

  const toggleLike = (id: string): void => {
    sfx.click();
    setStories((prev) =>
      prev.map((s) =>
        s.id === id ? { ...s, liked: !s.liked, likes: s.liked ? s.likes - 1 : s.likes + 1 } : s,
      ),
    );
  };

  const visibleStories = isPresetEmpty(ctx.mockPreset) ? [] : stories;
  const optedInMembers = MOCK_REALM_MEMBERS.filter((m) => m.optedInStories);
  const optedOutCount = MOCK_REALM_MEMBERS.length - optedInMembers.length;
  const filteredMembers = optedInMembers.filter((m) => {
    const matchText =
      memberSearch.trim() === '' ||
      m.gamertag.toLowerCase().includes(memberSearch.trim().toLowerCase());
    if (!matchText) return false;
    if (memberFilter === 'online') return m.status !== 'offline';
    if (memberFilter === 'admin') return m.role === 'owner' || m.role === 'admin';
    return true;
  });

  return (
    <RealmsScreenShell ctx={ctx}>
      <NavigationBarLayout
        onBackButton={() => {
          sfx.click();
          ctx.onNavigate?.('/realms/realm-1/hub?tab=Community&item=StoryFeed');
        }}
        center={
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.8rem' }}>
            <Icon name="RealmsStories" color="#ac90f3" width="2.2rem" height="2.2rem" />
            <Typography type="header5A">领域故事 · 星辉筑梦领域</Typography>
          </div>
        }
        right={
          <div className="ore-realms-row-wrap">
            <NineSliceButton
              variant="primary"
              realms
              Icon="Plus"
              minWidth="10rem"
              onClick={() => {
                sfx.click();
                ctx.onNavigate?.('/realms-new-story/realm-1');
              }}
            >
              发布动态
            </NineSliceButton>
            <Button
              variant="secondary"
              Icon="Settings"
              onClick={() => {
                sfx.click();
                ctx.onNavigate?.('/realms-stories-settings/realm-1');
              }}
            >
              设置
            </Button>
          </div>
        }
        collectionId="realms"
      >
        <div style={{ padding: '0.8rem 1.4rem 0 1.4rem', backgroundColor: '#242425', borderBottom: '0.2rem solid #1e1e1f' }}>
          <TabBar
            value={tab}
            onChange={(v) => setTab(v as StoriesTab)}
            inputMode={ctx.inputMode}
            collectionId="realms"
            tabs={[
              { value: 'feed', label: '动态流 (Feed)', icon: 'RealmsStories', badgeCount: 2 },
              { value: 'timeline', label: '时间线 (Timeline)', icon: 'Time' },
              { value: 'members', label: '成员 (Members)', icon: 'Friends', badgeCount: optedInMembers.length },
            ]}
          />
        </div>

        {isPresetError(ctx.mockPreset) ? (
          <RealmsErrorPanel
            title="无法加载 Realms Stories"
            description="realmsStories.stories 返回网络错误，请稍后重新尝试刷新领域故事动态。"
            onRetry={() => setToast('已重新加载领域故事动态流')}
            onBack={() => ctx.onNavigate?.('/play')}
          />
        ) : (
          <ScrollView inputMode={ctx.inputMode} style={{ flex: 1 }}>
            <div className={['ore-realms-page-pad', narrow ? 'ore-realms-page-pad--narrow' : ''].join(' ')}>
              <RealmsInlineToast message={toast} onDismiss={() => setToast(null)} />

              {/* TAB 1: FEED */}
              {tab === 'feed' && (
                <>
                  {visibleStories.length === 0 ? (
                    <EmptyStateMessage
                      title="还没有任何领域故事动态"
                      text="点击右上角「发布动态」，上传一张在「翡翠山谷主城」拍摄的精彩瞬间与大家分享吧！"
                      imgSrc={REALMS_ASSETS.realmsEmpty}
                      collectionId="realms"
                      buttons={[
                        {
                          label: '发布第一条动态',
                          role: 'primary',
                          onClick: () => ctx.onNavigate?.('/realms-new-story/realm-1'),
                        },
                      ]}
                    />
                  ) : (
                    <>
                      {visibleStories.map((story) => (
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
                                  {story.isNew && <Tag role="primary">新动态</Tag>}
                                </div>
                                <Typography type="captionShort" variant="dimmer">
                                  {story.timeAgo}
                                </Typography>
                              </div>
                            </div>
                            <Button
                              variant="secondary"
                              Icon="Options"
                              onClick={() => {
                                sfx.click();
                                setOptionsPost(story);
                              }}
                            >
                              更多
                            </Button>
                          </div>

                          <div className="ore-realms-story-body">
                            <Typography type="body">{story.body}</Typography>
                            {story.image && (
                              <div
                                className="ore-realms-story-media"
                                onClick={() => {
                                  sfx.click();
                                  setLightboxImage(story.image ?? null);
                                }}
                              >
                                <img src={resolveOreUrl(story.image)} alt={story.authorGamertag} />
                              </div>
                            )}
                          </div>

                          <div className="ore-realms-story-footer">
                            <div className="ore-realms-story-actions">
                              <button
                                type="button"
                                className={[
                                  'ore-realms-reaction-btn',
                                  story.liked ? 'ore-realms-reaction-btn--liked' : '',
                                ].join(' ')}
                                onClick={() => toggleLike(story.id)}
                              >
                                <Icon
                                  name={story.liked ? 'HeartActive' : 'Heart'}
                                  width="1.6rem"
                                  height="1.6rem"
                                  color={story.liked ? '#fb95e2' : '#ffffff'}
                                />
                                <span>{story.likes}</span>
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
                            <Typography type="captionShort" variant="dimmer">
                              点击图片可全屏查看大图
                            </Typography>
                          </div>
                        </div>
                      ))}

                      <div style={{ display: 'flex', justifyContent: 'center', paddingTop: '0.6rem' }}>
                        <Pagination
                          currentPage={page}
                          totalPages={3}
                          onChange={setPage}
                          inputMode={ctx.inputMode}
                          collectionId="realms"
                        />
                      </div>
                    </>
                  )}
                </>
              )}

              {/* TAB 2: TIMELINE */}
              {tab === 'timeline' && (
                <>
                  <div className="ore-realms-row-between">
                    <SectionHeader
                      title="今天 · 成员活跃时间线"
                      description="绿色区间代表正在游戏中，紫色区间代表今日历史联机时段"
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
                      时间线选项
                    </Button>
                  </div>

                  <div className="ore-realms-timeline-wrap">
                    {!narrow && (
                      <div className="ore-realms-timeline-axis">
                        <span>玩家</span>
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
                        className={[
                          'ore-realms-timeline-row',
                          narrow ? 'ore-realms-timeline-row--narrow' : '',
                        ].join(' ')}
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

              {/* TAB 3: MEMBERS */}
              {tab === 'members' && (
                <>
                  <div className="ore-realms-row-between">
                    <div style={{ flex: 1, minWidth: '20rem' }}>
                      <BaseTextField
                        data-testid="member-search-field-id"
                        placeholder="按玩家代号筛选成员..."
                        placeholderIcon="Search"
                        value={memberSearch}
                        onChange={setMemberSearch}
                        clearable
                      />
                    </div>
                    <div style={{ width: narrow ? '100%' : '20rem' }}>
                      <Dropdown
                        value={memberFilter}
                        onChange={(v) => setMemberFilter(v as 'all' | 'online' | 'admin')}
                        options={[
                          { value: 'all', label: '全部已加入成员' },
                          { value: 'online', label: '仅看在线成员' },
                          { value: 'admin', label: '仅看服主/管理员' },
                        ]}
                      />
                    </div>
                  </div>

                  <Banner role="informative" icon="Information" collectionId="realms">
                    <Banner.Text>
                      有 {optedOutCount} 位领域成员尚未加入 Realms Stories，因此不会显示在此名单或时间线中。
                    </Banner.Text>
                    <Banner.Link
                      onClick={() => ctx.onNavigate?.('/realms-stories-opted-out-members/realm-1')}
                    >
                      查看未加入成员 ({optedOutCount})
                    </Banner.Link>
                  </Banner>

                  <div style={{ display: 'flex', flexDirection: 'column', gap: '0.8rem' }}>
                    {filteredMembers.map((m) => (
                      <SemanticListItem key={m.xuid} role="neutral" tall collectionId="realms">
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
                            {m.statusLabel} · 最近活跃：{m.lastSeen}
                          </Typography>
                        </SemanticListItem.Main>
                      </SemanticListItem>
                    ))}
                  </div>
                </>
              )}
            </div>
          </ScrollView>
        )}

        {/* Fullscreen Screenshot Lightbox Modal */}
        {lightboxImage && (
          <Modal contained overlayRole="realms" collectionId="realms" onOverlayClick={() => setLightboxImage(null)}>
            <Modal.Header onClose={() => setLightboxImage(null)} collectionId="realms">
              截图大图预览
            </Modal.Header>
            <Modal.Content center>
              <Image src={lightboxImage} alt="Full Screenshot" width="100%" aspectRatio="16:9" />
            </Modal.Content>
            <Modal.Buttons>
              <Button
                variant="secondary"
                data-testid="fullImageModalCloseButtonTestId"
                onClick={() => setLightboxImage(null)}
              >
                关闭预览
              </Button>
            </Modal.Buttons>
          </Modal>
        )}

        {/* Story Options ModalMenu */}
        <ModalMenu
          contained
          title="动态操作选项"
          isOpen={Boolean(optionsPost)}
          onClose={() => setOptionsPost(null)}
          inputMode={ctx.inputMode}
          items={[
            { id: 'comments', label: '查看全部评论', description: '打开该动态的完整讨论串' },
            { id: 'report', label: '举报该动态', description: '向领域管理员与安全中心提交举报' },
            { id: 'delete', label: '删除动态', description: '从领域故事流中移除此帖子' },
          ]}
          onItemSelect={(item) => {
            const target = optionsPost;
            setOptionsPost(null);
            if (!target) return;
            if (item.id === 'comments') {
              ctx.onNavigate?.(`/realms-story-comments/${target.id}/realm-1`);
            } else if (item.id === 'report') {
              ctx.onNavigate?.('/realms-stories-report-feed-item/story/realm-1');
            } else if (item.id === 'delete') {
              setStories((prev) => prev.filter((s) => s.id !== target.id));
              setToast(`已删除 ${target.authorGamertag} 的动态`);
            }
          }}
        />
      </NavigationBarLayout>
    </RealmsScreenShell>
  );
}

/* ==================== 2. RealmsStoriesOptedOutMembers ==================== */

export function RealmsStoriesOptedOutMembersTemplate({ ctx }: RealmsTemplateProps): React.ReactElement {
  const sfx = useRealmsSound();
  const narrow = isEffectiveNarrow(ctx);
  const optedOut = isPresetEmpty(ctx.mockPreset)
    ? []
    : MOCK_REALM_MEMBERS.filter((m) => !m.optedInStories);

  return (
    <RealmsScreenShell ctx={ctx}>
      <VanillaScreenLayout
        title="未加入领域故事的成员"
        onBack={() => {
          sfx.click();
          ctx.onNavigate?.('/realms-stories/members/realm-1');
        }}
        navbarRight={<RealmsBrandBadge tier="plus" label={`${optedOut.length} 位成员`} />}
      >
        <ScrollView inputMode={ctx.inputMode} style={{ flex: 1 }}>
          <div className={['ore-realms-page-pad', narrow ? 'ore-realms-page-pad--narrow' : ''].join(' ')}>
            <Banner role="informative" icon="Locked" collectionId="realms">
              <Banner.Text>
                以下领域成员目前选择退出（Opted Out）Realms Stories，他们的在线时间线与活动动态已按隐私偏好隐藏。
              </Banner.Text>
            </Banner>

            {optedOut.length === 0 ? (
              <EmptyStateMessage
                title="全部成员均已加入领域故事"
                text="「星辉筑梦领域」中的所有伙伴都已开启 Realms Stories 社区互动！"
                imgSrc={REALMS_ASSETS.membersEmpty}
                collectionId="realms"
              />
            ) : (
              <div style={{ display: 'flex', flexDirection: 'column', gap: '0.8rem' }}>
                {optedOut.map((m) => (
                  <SemanticListItem key={m.xuid} role="neutral80" tall collectionId="realms">
                    <SemanticListItem.Cell>
                      <PlayerAvatar src={m.avatar} status="offline" grayscaleAvatar variant="medium" />
                    </SemanticListItem.Cell>
                    <SemanticListItem.Main>
                      <Typography type="header5B">{m.gamertag}</Typography>
                      <Typography type="captionShort" variant="dimmer">
                        权限：{m.permission === 'visitor' ? '访客' : '成员'} · 隐私状态：已退出 Realms Stories
                      </Typography>
                    </SemanticListItem.Main>
                    <SemanticListItem.Cell>
                      <Tag role="neutral100">未加入</Tag>
                    </SemanticListItem.Cell>
                  </SemanticListItem>
                ))}
              </div>
            )}
          </div>
        </ScrollView>
      </VanillaScreenLayout>
    </RealmsScreenShell>
  );
}

/* ==================== 3. RealmsStoryComments (/realms-story-comments/:id/:realmId?) ==================== */

export function RealmsStoryCommentsTemplate({ ctx }: RealmsTemplateProps): React.ReactElement {
  const sfx = useRealmsSound();
  const narrow = isEffectiveNarrow(ctx);
  const story = MOCK_REALM_STORIES[0];
  const [comments, setComments] = useState<readonly MockStoryComment[]>(
    isPresetEmpty(ctx.mockPreset) ? [] : MOCK_STORY_COMMENTS,
  );
  const [draft, setDraft] = useState('');
  const [liked, setLiked] = useState(story.liked);
  const [toast, setToast] = useState<string | null>(null);

  const handlePost = (): void => {
    const trimmed = draft.trim();
    if (!trimmed) {
      sfx.reject();
      return;
    }
    sfx.click();
    const next: MockStoryComment = {
      id: `cmt-${Date.now()}`,
      storyId: story.id,
      authorGamertag: 'SteveBuilder',
      authorAvatar: REALMS_ASSETS.steveThumb,
      body: trimmed,
      timeAgo: '刚刚',
    };
    setComments((prev) => [...prev, next]);
    setDraft('');
    setToast('评论已发布！');
  };

  return (
    <RealmsScreenShell ctx={ctx}>
      <VanillaScreenLayout
        title="动态评论详情"
        onBack={() => {
          sfx.click();
          ctx.onNavigate?.('/realms-stories/feed/realm-1');
        }}
        navbarRight={
          <Button
            variant="secondary"
            Icon="Warning"
            onClick={() => {
              sfx.click();
              ctx.onNavigate?.('/realms-stories-report-feed-item/comment/realm-1');
            }}
          >
            举报评论
          </Button>
        }
      >
        {isPresetError(ctx.mockPreset) ? (
          <RealmsErrorPanel
            title="加载评论列表失败"
            onRetry={() => setToast('已重新加载评论串')}
            onBack={() => ctx.onNavigate?.('/realms-stories/feed/realm-1')}
          />
        ) : (
          <ScrollView inputMode={ctx.inputMode} style={{ flex: 1 }}>
            <div className={['ore-realms-page-pad', narrow ? 'ore-realms-page-pad--narrow' : ''].join(' ')}>
              <RealmsInlineToast message={toast} onDismiss={() => setToast(null)} />

              <div className={['ore-realms-two-col', narrow ? 'ore-realms-two-col--narrow' : ''].join(' ')}>
                {/* Original Story Card */}
                <div className="ore-realms-story-card">
                  <div className="ore-realms-story-header">
                    <div className="ore-realms-story-author">
                      <PlayerAvatar src={story.authorAvatar} status="in_game" variant="medium" />
                      <div>
                        <Typography type="header5B">{story.authorGamertag}</Typography>
                        <Typography type="captionShort" variant="dimmer">
                          {story.timeAgo} · 星辉筑梦领域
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
                    <button
                      type="button"
                      className={['ore-realms-reaction-btn', liked ? 'ore-realms-reaction-btn--liked' : ''].join(' ')}
                      onClick={() => {
                        sfx.click();
                        setLiked((v) => !v);
                      }}
                    >
                      <Icon name={liked ? 'HeartActive' : 'Heart'} width="1.6rem" height="1.6rem" color={liked ? '#fb95e2' : '#ffffff'} />
                      <span>{story.likes + (liked && !story.liked ? 1 : !liked && story.liked ? -1 : 0)} 赞</span>
                    </button>
                    <Typography type="captionShort" variant="dimmer">
                      共 {comments.length} 条回复
                    </Typography>
                  </div>
                </div>

                {/* Comment Thread + Composer */}
                <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
                  <SectionHeader title={`全部评论 (${comments.length})`} />
                  {comments.length === 0 ? (
                    <EmptyStateMessage
                      title="暂无评论"
                      text="抢先发表第一条评论，给小伙伴的建筑点个赞吧！"
                      imgSrc={REALMS_ASSETS.realmsEmpty}
                      collectionId="realms"
                    />
                  ) : (
                    comments.map((cmt) => (
                      <div key={cmt.id} className="ore-realms-box" style={{ padding: '1rem 1.2rem' }}>
                        <div className="ore-realms-row-between">
                          <div style={{ display: 'flex', alignItems: 'center', gap: '0.8rem' }}>
                            <PlayerAvatar src={cmt.authorAvatar} status="online" variant="small" />
                            <Typography type="header5B">{cmt.authorGamertag}</Typography>
                          </div>
                          <Typography type="captionShort" variant="dimmer">
                            {cmt.timeAgo}
                          </Typography>
                        </div>
                        <Typography type="bodySmall">{cmt.body}</Typography>
                      </div>
                    ))
                  )}

                  <Divider />
                  <ProfanityFilteredTextField.WithButton
                    label="发表评论"
                    placeholder="写下你的想法（支持敏感词过滤检查）..."
                    value={draft}
                    onChange={setDraft}
                    maxLength={200}
                    buttonText="发送"
                    buttonVariant="primary"
                    buttonDisabled={draft.trim().length === 0}
                    buttonOnClick={handlePost}
                  />
                </div>
              </div>
            </div>
          </ScrollView>
        )}
      </VanillaScreenLayout>
    </RealmsScreenShell>
  );
}

/* ==================== 4. RealmsStoryEntryRoute (redirect gate) ==================== */

export function RealmsStoryEntryRouteTemplate({ ctx }: RealmsTemplateProps): React.ReactElement {
  const sfx = useRealmsSound();
  const targetTab =
    ctx.variant === 'timeline' || ctx.variant === 'members' || ctx.variant === 'new-story'
      ? ctx.variant
      : 'feed';
  const targetRoute =
    targetTab === 'new-story'
      ? '/realms-new-story/realm-1'
      : `/realms-stories/${targetTab}/realm-1`;

  return (
    <RealmsScreenShell ctx={ctx}>
      <div className="ore-realms-inline-modal-stage">
        {isPresetError(ctx.mockPreset) ? (
          <Modal contained overlayRole="realms" collectionId="realms" onOverlayClick={() => ctx.onNavigate?.('/play')}>
            <Modal.Header role="notice" onClose={() => ctx.onNavigate?.('/play')} collectionId="realms">
              隐私与在线安全限制 (PrivacyAndOnlineSafetyModal)
            </Modal.Header>
            <Modal.Content center>
              <Icon name="Locked" width="3.2rem" height="3.2rem" color="#ffe866" />
              <Modal.Text center>
                您的 Microsoft 账户尚未开启「加入俱乐部与发布社区内容」权限，因此无法自动重定向进入 Realms Stories。
              </Modal.Text>
            </Modal.Content>
            <Modal.Buttons horizontal>
              <Button variant="secondary" onClick={() => ctx.onNavigate?.('/play')}>
                返回
              </Button>
            </Modal.Buttons>
          </Modal>
        ) : (
          <Modal contained overlayRole="realms" collectionId="realms">
            <Modal.Header hideCloseButton collectionId="realms">
              Realms Stories 入口校验与重定向 (Entry Gate)
            </Modal.Header>
            <Modal.Content center>
              <LoadingSpinner sizeRem={2.8} />
              <Tag role="primaryTint" bordered collectionId="realms">
                Redirect Target → {targetRoute}
              </Tag>
              <Modal.Text center>
                正在校验「星辉筑梦领域」俱乐部权限与用户 Realms Stories 加入状态，校验完成后自动跳转至目标页面。
              </Modal.Text>
            </Modal.Content>
            <Modal.Buttons horizontal>
              <NineSliceButton
                variant="primary"
                realms
                onClick={() => {
                  sfx.click();
                  ctx.onNavigate?.(targetRoute);
                }}
              >
                立即跳转 ({targetTab})
              </NineSliceButton>
              <Button variant="secondary" onClick={() => ctx.onNavigate?.('/play')}>
                取消
              </Button>
            </Modal.Buttons>
          </Modal>
        )}
      </div>
    </RealmsScreenShell>
  );
}

/* ==================== 5. PostToRealmStories (/post-to-realm-stories) ==================== */

export function PostToRealmStoriesTemplate({ ctx }: RealmsTemplateProps): React.ReactElement {
  const sfx = useRealmsSound();
  const narrow = isEffectiveNarrow(ctx);
  const [toast, setToast] = useState<string | null>(null);
  const realms = isPresetEmpty(ctx.mockPreset) ? [] : MOCK_REALMS.slice(0, 2);

  return (
    <RealmsScreenShell ctx={ctx}>
      <VanillaScreenLayout
        title="分享截图到领域故事"
        onBack={() => {
          sfx.click();
          ctx.onNavigate?.('/realms-stories/feed/realm-1');
        }}
        navbarRight={<RealmsBrandBadge tier="plus" label="选择目标领域" />}
      >
        <ScrollView inputMode={ctx.inputMode} style={{ flex: 1 }}>
          <div className={['ore-realms-page-pad', narrow ? 'ore-realms-page-pad--narrow' : ''].join(' ')}>
            <RealmsInlineToast message={toast} onDismiss={() => setToast(null)} />

            <div className="ore-realms-hub-header-card">
              <img
                src={resolveOreUrl(MOCK_SCREENSHOTS[0].src)}
                alt="Selected Screenshot"
                className="ore-realms-hub-header-thumb"
              />
              <div>
                <Typography type="header5A">待分享截图：{MOCK_SCREENSHOTS[0].title}</Typography>
                <Typography type="captionShort" variant="dimmer">
                  拍摄于 {MOCK_SCREENSHOTS[0].dateText} · 请选择要发布此截图的 Realms 领域
                </Typography>
              </div>
            </div>

            {realms.length === 0 ? (
              <EmptyStateMessage
                title="没有可发布故事的领域"
                text="请先加入或创建一个开启了 Realms Stories 的领域。"
                imgSrc={REALMS_ASSETS.realmsEmpty}
                collectionId="realms"
              />
            ) : (
              <div style={{ display: 'flex', flexDirection: 'column', gap: '0.8rem' }}>
                {realms.map((realm) => (
                  <SemanticListItem key={realm.id} role="neutral" tall collectionId="realms">
                    <SemanticListItem.Action
                      onClick={() => {
                        sfx.click();
                        setToast(`已选择「${realm.name}」，正在打开故事编辑器...`);
                        ctx.onNavigate?.(`/realms-new-story/${realm.id}`);
                      }}
                    >
                      <SemanticListItem.Cell>
                        <img
                          src={resolveOreUrl(realm.thumbnail)}
                          alt={realm.name}
                          style={{ width: '8rem', height: '4.6rem', objectFit: 'cover', border: '0.2rem solid #1e1e1f' }}
                        />
                      </SemanticListItem.Cell>
                      <SemanticListItem.Main>
                        <Typography type="header5B">{realm.name}</Typography>
                        <Typography type="captionShort" variant="dimmer">
                          当前世界：{realm.slotName} · 服主：{realm.ownerName}
                        </Typography>
                      </SemanticListItem.Main>
                      <SemanticListItem.Cell>
                        <PlayerCountBadge amountOfPlayersOnline={realm.activePlayers} capacity={realm.maxPlayers} />
                      </SemanticListItem.Cell>
                    </SemanticListItem.Action>
                  </SemanticListItem>
                ))}
              </div>
            )}
          </div>
        </ScrollView>
      </VanillaScreenLayout>
    </RealmsScreenShell>
  );
}

/* ==================== 6. RealmsStoryShareLinkModal ==================== */

export function RealmsStoryShareLinkModalTemplate({ ctx }: RealmsTemplateProps): React.ReactElement {
  const sfx = useRealmsSound();
  const realm = MOCK_REALMS[0];
  const [confirmHardcore, setConfirmHardcore] = useState(isPresetError(ctx.mockPreset));
  const [toast, setToast] = useState<string | null>(null);

  return (
    <RealmsScreenShell ctx={ctx}>
      <ScrollView inputMode={ctx.inputMode} style={{ flex: 1 }}>
        <CenteredPageLayout
          title="来自领域故事的加入邀请"
          narrow={isEffectiveNarrow(ctx)}
          align="center"
          onBack={() => {
            sfx.click();
            ctx.onNavigate?.('/realms-stories/feed/realm-1');
          }}
        >
          <RealmsInlineToast message={toast} onDismiss={() => setToast(null)} />
          <Image
            src={realm.thumbnail}
            alt={realm.name}
            aspectRatio="16:9"
            width="100%"
            style={{ maxWidth: '42rem', border: '0.2rem solid #1e1e1f' }}
          />
          <Spacing size={1} />
          <RealmsBrandBadge tier="plus" label={`故事分享链接 · ${realm.friendlyId}`} />
          <Typography type="header3" align="center">
            {realm.name}
          </Typography>
          <Typography type="bodySmall" variant="dimmer" align="center">
            SteveBuilder 在 Realms Stories 动态中分享了领域直连入口 · 当前世界「{realm.slotName}」
          </Typography>
          <QRCode qrCodeSrc={`qr://${realm.inviteCode}`} width="11rem" height="11rem" />

          <div className="ore-realms-row-wrap" style={{ justifyContent: 'center' }}>
            <NineSliceButton
              variant="primary"
              realms
              onClick={() => {
                sfx.click();
                setToast('正在通过故事分享链接连接领域...');
                ctx.onNavigate?.('/realms-join-from-backend-transient/realm-1/7');
              }}
            >
              立即加入该领域
            </NineSliceButton>
            <Button
              variant="secondary"
              onClick={() => {
                sfx.hardcore();
                setConfirmHardcore(true);
              }}
            >
              预览极限模式二次确认
            </Button>
          </div>
        </CenteredPageLayout>
      </ScrollView>

      {confirmHardcore && (
        <Modal contained overlayRole="realms" role="destructive" collectionId="realms" onOverlayClick={() => setConfirmHardcore(false)}>
          <Modal.Header role="destructive" onClose={() => setConfirmHardcore(false)} collectionId="realms">
            极限模式世界确认
          </Modal.Header>
          <Modal.Content center>
            <HardcoreHeart sizeRem={3} />
            <Modal.Text center>
              分享链接指向的领域已启用极限模式，阵亡后将无法复活。确定加入吗？
            </Modal.Text>
          </Modal.Content>
          <Modal.Buttons horizontal>
            <Button
              variant="destructive"
              data-testid="hardcore-warning-submit"
              onClick={() => {
                sfx.hardcore();
                setConfirmHardcore(false);
                setToast('已确认通过分享链接进入极限模式领域');
              }}
            >
              继续加入
            </Button>
            <Button
              variant="secondary"
              data-testid="hardcore-warning-cancel"
              onClick={() => setConfirmHardcore(false)}
            >
              取消
            </Button>
          </Modal.Buttons>
        </Modal>
      )}
    </RealmsScreenShell>
  );
}

/* ==================== 7. RealmsNewStory (/realms-new-story/:realmId?) ==================== */

export function RealmsNewStoryTemplate({ ctx }: RealmsTemplateProps): React.ReactElement {
  const sfx = useRealmsSound();
  const narrow = isEffectiveNarrow(ctx);
  const [body, setBody] = useState(
    isPresetEmpty(ctx.mockPreset)
      ? ''
      : '刚在翡翠山谷主城修好了红石观景电梯，大家快来顶层看日落！',
  );
  const [attachedShot, setAttachedShot] = useState<string | null>(
    isPresetEmpty(ctx.mockPreset) ? null : MOCK_SCREENSHOTS[0].src,
  );
  const [toast, setToast] = useState<string | null>(null);

  const canPublish = body.trim().length > 0 || attachedShot !== null;

  return (
    <RealmsScreenShell ctx={ctx}>
      <VanillaScreenLayout
        title="发布新领域故事"
        onBack={() => {
          sfx.click();
          ctx.onNavigate?.('/realms-stories/feed/realm-1');
        }}
        navbarRight={<RealmsBrandBadge tier="plus" label="星辉筑梦领域" />}
        footer={
          <div className="ore-realms-row-between" style={{ width: '100%', padding: '0.6rem 1.4rem' }}>
            <Typography type="captionShort" variant="dimmer">
              {body.length} / 400 字 · 所有已加入故事的成员可见
            </Typography>
            <NineSliceButton
              variant="primary"
              realms
              disabled={!canPublish}
              onClick={() => {
                sfx.click();
                setToast('新领域故事已成功发布至「星辉筑梦领域」动态流！');
                ctx.onNavigate?.('/realms-stories/feed/realm-1');
              }}
            >
              发布动态
            </NineSliceButton>
          </div>
        }
      >
        {isPresetError(ctx.mockPreset) ? (
          <RealmsErrorPanel
            title="发布故事失败"
            description="由于网络中断或敏感词审核未通过，未能上传该领域故事，请检查后重试。"
            onRetry={() => setToast('草稿已恢复，可重新发布')}
            onBack={() => ctx.onNavigate?.('/realms-stories/feed/realm-1')}
          />
        ) : (
          <ScrollView inputMode={ctx.inputMode} style={{ flex: 1 }}>
            <div className={['ore-realms-page-pad', narrow ? 'ore-realms-page-pad--narrow' : ''].join(' ')}>
              <RealmsInlineToast message={toast} onDismiss={() => setToast(null)} />

              <div className="ore-realms-box">
                <div style={{ display: 'flex', alignItems: 'center', gap: '1rem' }}>
                  <PlayerAvatar src={REALMS_ASSETS.steveThumb} status="in_game" variant="medium" />
                  <div>
                    <Typography type="header5B">SteveBuilder</Typography>
                    <Typography type="captionShort" variant="dimmer">
                      发布到：星辉筑梦领域 · 翡翠山谷主城
                    </Typography>
                  </div>
                </div>

                <ProfanityFilteredTextField
                  data-testid="new-story-field-id"
                  label="故事正文"
                  placeholder="分享你的最新建筑进展、探险奇遇或联机约玩公告..."
                  rows={4}
                  maxLength={400}
                  value={body}
                  onChange={setBody}
                />
              </div>

              <SectionHeader
                title="附加游戏截图（可选）"
                action={
                  <Button
                    variant="secondary"
                    Icon="Album"
                    onClick={() => {
                      sfx.click();
                      ctx.onNavigate?.('/realms-new-story/screenshot-gallery/realm-1');
                    }}
                  >
                    从截图图库挑选
                  </Button>
                }
              />

              {attachedShot ? (
                <div className="ore-realms-box">
                  <Image src={attachedShot} alt="Attached Screenshot" aspectRatio="16:9" style={{ maxHeight: '24rem', border: '0.2rem solid #1e1e1f' }} />
                  <div className="ore-realms-row-wrap">
                    <Button
                      variant="secondary"
                      Icon="EditImage"
                      onClick={() => {
                        sfx.click();
                        ctx.onNavigate?.('/realms-new-story/screenshot-gallery/realm-1');
                      }}
                    >
                      更换截图
                    </Button>
                    <Button
                      variant="destructive"
                      Icon="Delete"
                      onClick={() => {
                        sfx.click();
                        setAttachedShot(null);
                      }}
                    >
                      移除截图
                    </Button>
                  </div>
                </div>
              ) : (
                <OptionPanel>
                  <div className="ore-realms-row-between">
                    <Typography type="bodySmall" variant="dimmer">
                      尚未附加截图。你可以从本地截图图库中选择一张高清游戏截图。
                    </Typography>
                    <Button
                      variant="primary"
                      Icon="AddImage"
                      onClick={() => {
                        sfx.click();
                        setAttachedShot(MOCK_SCREENSHOTS[0].src);
                      }}
                    >
                      快捷附加最新截图
                    </Button>
                  </div>
                </OptionPanel>
              )}
            </div>
          </ScrollView>
        )}
      </VanillaScreenLayout>
    </RealmsScreenShell>
  );
}

/* ==================== 8. RealmsNewStoryScreenshotGallery ==================== */

export function RealmsNewStoryScreenshotGalleryTemplate({ ctx }: RealmsTemplateProps): React.ReactElement {
  const sfx = useRealmsSound();
  const narrow = isEffectiveNarrow(ctx);
  const [selectedId, setSelectedId] = useState<string>(MOCK_SCREENSHOTS[0].id);
  const [sortOrder, setSortOrder] = useState<'newest' | 'oldest'>('newest');
  const [page, setPage] = useState(1);

  const items = isPresetEmpty(ctx.mockPreset)
    ? []
    : sortOrder === 'newest'
      ? MOCK_SCREENSHOTS
      : [...MOCK_SCREENSHOTS].reverse();

  return (
    <RealmsScreenShell ctx={ctx}>
      <VanillaScreenLayout
        title="从截图图库选择图片"
        onBack={() => {
          sfx.click();
          ctx.onNavigate?.('/realms-new-story/realm-1');
        }}
        navbarRight={
          <Tag role="primaryTint" bordered collectionId="realms">
            共 {items.length} 张本地截图
          </Tag>
        }
        footer={
          <div className="ore-realms-row-between" style={{ width: '100%', padding: '0.6rem 1.4rem' }}>
            <Button
              variant="secondary"
              data-testid="cancel-selection"
              onClick={() => {
                sfx.click();
                ctx.onNavigate?.('/realms-new-story/realm-1');
              }}
            >
              取消选择
            </Button>
            <NineSliceButton
              variant="primary"
              realms
              disabled={items.length === 0}
              data-testid="submit-selection"
              onClick={() => {
                sfx.click();
                ctx.onNavigate?.('/realms-new-story/realm-1');
              }}
            >
              确认附加所选截图
            </NineSliceButton>
          </div>
        }
      >
        <ScrollView inputMode={ctx.inputMode} style={{ flex: 1 }}>
          <div className={['ore-realms-page-pad', narrow ? 'ore-realms-page-pad--narrow' : ''].join(' ')}>
            <div className="ore-realms-row-between">
              <Typography type="header5A">我的游戏截图图库</Typography>
              <div style={{ width: narrow ? '100%' : '20rem' }}>
                <Dropdown
                  value={sortOrder}
                  onChange={(v) => setSortOrder(v as 'newest' | 'oldest')}
                  options={[
                    { value: 'newest', label: '按拍摄时间：最新优先' },
                    { value: 'oldest', label: '按拍摄时间：最早优先' },
                  ]}
                />
              </div>
            </div>

            <div data-testid="gallery-content-divider">
              <Divider />
            </div>

            {items.length === 0 ? (
              <EmptyStateMessage
                title="截图图库为空"
                text="在游戏内按下 F2 或点击拍照按钮即可保存高清截图，随后可附加到领域故事中。"
                imgSrc={REALMS_ASSETS.realmsEmpty}
                collectionId="realms"
              />
            ) : (
              <>
                <div className={['ore-realms-gallery-grid', narrow ? 'ore-realms-gallery-grid--narrow' : ''].join(' ')}>
                  {items.map((shot) => {
                    const selected = selectedId === shot.id;
                    return (
                      <div
                        key={shot.id}
                        className={['ore-realms-shot-tile', selected ? 'ore-realms-shot-tile--selected' : ''].join(' ')}
                        onClick={() => {
                          sfx.click();
                          setSelectedId(shot.id);
                        }}
                      >
                        <div className="ore-realms-shot-thumb">
                          <img src={resolveOreUrl(shot.src)} alt={shot.title} />
                          <div className="ore-realms-shot-check">
                            <Checkbox value={selected} onClick={() => setSelectedId(shot.id)} />
                          </div>
                        </div>
                        <div style={{ padding: '0.8rem', display: 'flex', flexDirection: 'column', gap: '0.2rem' }}>
                          <Typography type="bodySmall" overflowEllipsis>
                            {shot.title}
                          </Typography>
                          <Typography type="captionShort" variant="dimmer">
                            {shot.dateText}
                          </Typography>
                        </div>
                      </div>
                    );
                  })}
                </div>

                <div style={{ display: 'flex', justifyContent: 'center', paddingTop: '0.6rem' }}>
                  <Pagination
                    currentPage={page}
                    totalPages={2}
                    onChange={setPage}
                    inputMode={ctx.inputMode}
                    collectionId="realms"
                  />
                </div>
              </>
            )}
          </div>
        </ScrollView>
      </VanillaScreenLayout>
    </RealmsScreenShell>
  );
}

/* ==================== 9. TimelineOptInRequired ==================== */

export function TimelineOptInRequiredTemplate({ ctx }: RealmsTemplateProps): React.ReactElement {
  const sfx = useRealmsSound();
  const [toast, setToast] = useState<string | null>(null);

  return (
    <RealmsScreenShell ctx={ctx}>
      <ScrollView inputMode={ctx.inputMode} style={{ flex: 1 }}>
        <CenteredPageLayout
          title="需要开启领域时间线才能加入"
          narrow={isEffectiveNarrow(ctx)}
          align="center"
          onBack={() => {
            sfx.click();
            ctx.onNavigate?.('/play');
          }}
        >
          <RealmsInlineToast message={toast} onDismiss={() => setToast(null)} />
          <img
            src={resolveOreUrl(REALMS_ASSETS.timelineOptIn)}
            alt="Timeline Opt-In"
            style={{ width: '24rem', height: '13.5rem', objectFit: 'contain', imageRendering: 'pixelated' }}
          />
          <Spacing size={1} />
          <RealmsBrandBadge tier="plus" label="星辉筑梦领域 · 服主启用时间线要求" />
          <Typography type="header3" align="center">
            开启 Realms Timeline 活跃时间线
          </Typography>
          <Typography type="body" variant="dimmer" align="center">
            该领域服主设置了「需开启时间线」加入规则。同意后，您的游玩时段将仅对本领域受邀成员可见，方便大家查看在线高峰并一起约玩。您随时可在故事设置中退出。
          </Typography>

          <Spacing size={2} />
          <div className="ore-realms-row-wrap" style={{ justifyContent: 'center' }}>
            <NineSliceButton
              variant="primary"
              realms
              onClick={() => {
                sfx.click();
                setToast('已开启时间线共享，正在为您连接「星辉筑梦领域」...');
                ctx.onNavigate?.('/realms-join-from-backend-transient/realm-1/9');
              }}
            >
              同意并加入领域
            </NineSliceButton>
            <Button
              variant="secondary"
              onClick={() => {
                sfx.click();
                ctx.onNavigate?.('/play');
              }}
            >
              暂不加入
            </Button>
          </div>
          <Spacing size={2} />
          <InputLegend
            contained
            inputMode={ctx.inputMode}
            left={[{ button: 'A', label: '确认同意' }]}
            right={[{ button: 'B', label: '返回' }]}
          />
        </CenteredPageLayout>
      </ScrollView>
    </RealmsScreenShell>
  );
}

/* ==================== 10. RealmsStoriesReportFeedItem ==================== */

export function RealmsStoriesReportFeedItemTemplate({ ctx }: RealmsTemplateProps): React.ReactElement {
  const sfx = useRealmsSound();
  const narrow = isEffectiveNarrow(ctx);
  const postType =
    ctx.variant === 'comment' || ctx.variant === 'reportedItem' ? ctx.variant : 'story';

  const [reason, setReason] = useState<string>(MOCK_REPORT_REASONS[0].value);
  const [details, setDetails] = useState('');
  const [notifyOwner, setNotifyOwner] = useState(true);
  const [submitted, setSubmitted] = useState(false);

  const previewTitle =
    postType === 'comment'
      ? '被举报的评论 · SunnyRedstone'
      : postType === 'reportedItem'
        ? '审核队列中的举报项 · KaiExplorer'
        : '被举报的领域故事 · KaiExplorer';

  const previewText =
    postType === 'comment'
      ? MOCK_REPORTED_ITEMS[1].body
      : MOCK_REPORTED_ITEMS[0].body;

  return (
    <RealmsScreenShell ctx={ctx}>
      <VanillaScreenLayout
        title={postType === 'comment' ? '举报领域故事评论' : '举报领域故事动态'}
        onBack={() => {
          sfx.click();
          ctx.onNavigate?.('/realms-stories/feed/realm-1');
        }}
        navbarRight={<Tag role="destructiveTint">社区安全举报</Tag>}
        footer={
          <div className="ore-realms-row-between" style={{ width: '100%', padding: '0.6rem 1.4rem' }}>
            <Typography type="captionShort" variant="dimmer">
              举报信息将同步提交给领域管理员与 Xbox 社区安全团队
            </Typography>
            <Button
              variant="destructive"
              onClick={() => {
                sfx.alert();
                setSubmitted(true);
              }}
            >
              提交举报
            </Button>
          </div>
        }
      >
        <ScrollView inputMode={ctx.inputMode} style={{ flex: 1 }}>
          <div className={['ore-realms-page-pad', narrow ? 'ore-realms-page-pad--narrow' : ''].join(' ')}>
            {submitted && (
              <Banner role="primary" icon="Checkmark" collectionId="realms">
                <Banner.Text>
                  感谢反馈！您的举报已记录并推送至领域审核队列（ModerateRealmsFeed）。
                </Banner.Text>
              </Banner>
            )}

            <div className={['ore-realms-two-col', narrow ? 'ore-realms-two-col--narrow' : ''].join(' ')}>
              {/* Left Form */}
              <div style={{ display: 'flex', flexDirection: 'column', gap: '1.2rem' }}>
                <Dropdown
                  title="选择举报原因"
                  description="请选择最符合该违规内容的分类（对应 Bedrock nNe/tNe 举报分类枚举）。"
                  value={reason}
                  onChange={setReason}
                  options={MOCK_REPORT_REASONS.map((r) => ({ value: r.value, label: r.label }))}
                />

                <TextField
                  label="补充说明（可选）"
                  placeholder="描述具体发生的情况，便于管理员快速核查..."
                  rows={3}
                  maxLength={300}
                  value={details}
                  onChange={setDetails}
                />

                <Switch
                  title="同时通知领域服主与管理员"
                  description="开启后该条目将立即进入「星辉筑梦领域」的动态审核队列。"
                  value={notifyOwner}
                  onChange={setNotifyOwner}
                />
              </div>

              {/* Right SideStoryPostContainer Preview */}
              <div className="ore-realms-box ore-realms-box--dark">
                <Typography type="captionShort" style={{ color: '#ff8080' }}>
                  待核查内容快照 ({postType})
                </Typography>
                <Typography type="header5B">{previewTitle}</Typography>
                <Typography type="bodySmall" variant="dimmer">
                  {previewText}
                </Typography>
                {postType !== 'comment' && (
                  <Image
                    src={REALMS_ASSETS.screenshots[6]}
                    alt="Reported Post Preview"
                    aspectRatio="16:9"
                    style={{ border: '0.2rem solid #1e1e1f' }}
                  />
                )}
              </div>
            </div>
          </div>
        </ScrollView>
      </VanillaScreenLayout>
    </RealmsScreenShell>
  );
}

/* ==================== 11. RealmsStoriesSettings (/realms-stories-settings/:realmId?) ==================== */

export function RealmsStoriesSettingsTemplate({ ctx }: RealmsTemplateProps): React.ReactElement {
  const sfx = useRealmsSound();
  const narrow = isEffectiveNarrow(ctx);
  const [optedIn, setOptedIn] = useState(true);
  const [timelineEnabled, setTimelineEnabled] = useState(true);
  const [eventsEnabled, setEventsEnabled] = useState(true);
  const [coordsEnabled, setCoordsEnabled] = useState(true);
  const [notificationsEnabled, setNotificationsEnabled] = useState(true);
  const [optOutModal, setOptOutModal] = useState(false);
  const [toast, setToast] = useState<string | null>(null);

  return (
    <RealmsScreenShell ctx={ctx}>
      <VanillaScreenLayout
        title="Realms Stories 领域故事设置"
        onBack={() => {
          sfx.click();
          ctx.onNavigate?.('/realms-stories/feed/realm-1');
        }}
        navbarRight={<RealmsBrandBadge tier="plus" label="星辉筑梦领域" />}
      >
        <ScrollView inputMode={ctx.inputMode} style={{ flex: 1 }}>
          <div className={['ore-realms-page-pad', narrow ? 'ore-realms-page-pad--narrow' : ''].join(' ')}>
            <RealmsInlineToast message={toast} onDismiss={() => setToast(null)} />

            <SectionHeader
              title="个人隐私与通知偏好"
              description="仅影响您个人在「星辉筑梦领域」中的动态与时间线展示"
            />
            <Switch
              title="加入本领域的 Realms Stories"
              description="关闭后您将不再出现在成员动态、活跃时间线及通知提醒中。"
              value={optedIn}
              onChange={(next) => {
                if (!next) setOptOutModal(true);
                else {
                  setOptedIn(true);
                  setToast('您已重新加入「星辉筑梦领域」Realms Stories！');
                }
              }}
            />
            <Switch
              title="接收新故事与评论推送通知"
              description="当好友发布新动态或回复您的帖子时显示未读徽章提醒。"
              value={notificationsEnabled}
              onChange={setNotificationsEnabled}
            />

            <SectionHeader
              title="服主专属管理设置"
              description="管理整个领域的里程碑事件、时间线与内容审核队列"
            />
            <Switch
              title="开启领域时间线 (Timeline)"
              description="允许成员查看过去 24 小时内的在线游玩时段汇总。"
              value={timelineEnabled}
              onChange={setTimelineEnabled}
            />
            <Switch
              title="自动记录领域里程碑事件"
              description="当成员完成重要探索与首杀 Boss 时自动发布纪念动态。"
              value={eventsEnabled}
              onChange={setEventsEnabled}
            />
            <Switch
              title="允许动态显示坐标信息"
              description="在自动生成的里程碑动态中显示坐标定位。"
              value={coordsEnabled}
              onChange={setCoordsEnabled}
            />

            <PanelWithAction
              title="待审核举报队列"
              description={`当前有 ${MOCK_REPORTED_ITEMS.length} 条来自成员举报的动态或评论等待管理员处理。`}
              buttons={
                <NineSliceButton
                  variant="primary"
                  realms
                  data-testid="moderation-button"
                  onClick={() => {
                    sfx.click();
                    ctx.onNavigate?.('/moderate-realms-feed/realm-1');
                  }}
                >
                  进入审核队列 ({MOCK_REPORTED_ITEMS.length})
                </NineSliceButton>
              }
            />
          </div>
        </ScrollView>

        {optOutModal && (
          <Modal contained overlayRole="realms" collectionId="realms" onOverlayClick={() => setOptOutModal(false)}>
            <Modal.Header onClose={() => setOptOutModal(false)} collectionId="realms">
              确认退出本领域的 Realms Stories？
            </Modal.Header>
            <Modal.Content>
              <Modal.Text>
                退出后，您将无法浏览故事动态，也不会出现在时间线中，但您依然可以正常进入游戏世界游玩。
              </Modal.Text>
            </Modal.Content>
            <Modal.Buttons horizontal>
              <Button
                variant="destructive"
                onClick={() => {
                  sfx.click();
                  setOptedIn(false);
                  setOptOutModal(false);
                  setToast('已退出本领域的 Realms Stories');
                }}
              >
                确认退出
              </Button>
              <Button variant="secondary" onClick={() => setOptOutModal(false)}>
                保持加入
              </Button>
            </Modal.Buttons>
          </Modal>
        )}
      </VanillaScreenLayout>
    </RealmsScreenShell>
  );
}

/* ==================== 12. ModerateRealmsFeed (/moderate-realms-feed/:id) ==================== */

export function ModerateRealmsFeedTemplate({ ctx }: RealmsTemplateProps): React.ReactElement {
  const sfx = useRealmsSound();
  const narrow = isEffectiveNarrow(ctx);
  const [reports, setReports] = useState<readonly MockReportedFeedItem[]>(
    isPresetEmpty(ctx.mockPreset) ? [] : MOCK_REPORTED_ITEMS,
  );
  const [deleteTarget, setDeleteTarget] = useState<MockReportedFeedItem | null>(null);
  const [page, setPage] = useState(1);
  const [toast, setToast] = useState<string | null>(null);

  return (
    <RealmsScreenShell ctx={ctx}>
      <VanillaScreenLayout
        title="领域动态内容审核队列"
        onBack={() => {
          sfx.click();
          ctx.onNavigate?.('/realms-stories-settings/realm-1');
        }}
        navbarRight={
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.6rem' }}>
            <Typography type="captionShort">待处理</Typography>
            <CountBadge role="destructive">{reports.length}</CountBadge>
          </div>
        }
      >
        {isPresetError(ctx.mockPreset) ? (
          <RealmsErrorPanel
            title="审核队列加载失败"
            onRetry={() => setToast('已刷新 realmsStories.reports')}
            onBack={() => ctx.onNavigate?.('/realms-stories-settings/realm-1')}
          />
        ) : (
          <ScrollView inputMode={ctx.inputMode} style={{ flex: 1 }}>
            <div className={['ore-realms-page-pad', narrow ? 'ore-realms-page-pad--narrow' : ''].join(' ')}>
              <RealmsInlineToast message={toast} onDismiss={() => setToast(null)} />

              {reports.length === 0 ? (
                <EmptyStateMessage
                  title="暂无待审核举报"
                  text="「星辉筑梦领域」当前社区氛围良好，没有需要管理员处理的举报记录。"
                  imgSrc={REALMS_ASSETS.realmsEmpty}
                  collectionId="realms"
                />
              ) : (
                <>
                  {reports.map((rep, idx) => (
                    <div key={rep.id} className="ore-realms-story-card">
                      <div className="ore-realms-story-header">
                        <div className="ore-realms-story-author">
                          <PlayerAvatar src={rep.authorAvatar} status="offline" variant="medium" />
                          <div>
                            <div className="ore-realms-row-wrap">
                              <Typography type="header5B">{rep.authorGamertag}</Typography>
                              <Tag role="destructiveTint">{rep.isComment ? '被举报评论' : '被举报动态'}</Tag>
                              <Tag role="noticeTint">{rep.primaryReason}</Tag>
                            </div>
                            <Typography type="captionShort" variant="dimmer">
                              发布于 {rep.timeAgo} · 收到 {rep.notifiers.length} 位成员举报
                            </Typography>
                          </div>
                        </div>
                        <Button
                          variant="secondary"
                          Icon="Friends"
                          data-testid="options"
                          onClick={() => {
                            sfx.click();
                            ctx.onNavigate?.(`/realms-feed-notifiers/realm-1/${idx}`);
                          }}
                        >
                          查看举报人 ({rep.notifiers.length})
                        </Button>
                      </div>

                      <div className="ore-realms-story-body">
                        <Typography type="body">{rep.body}</Typography>
                        {rep.image && (
                          <div className="ore-realms-story-media">
                            <img src={resolveOreUrl(rep.image)} alt={rep.authorGamertag} />
                          </div>
                        )}
                      </div>

                      <div className="ore-realms-story-footer">
                        <Button
                          variant="secondary"
                          data-testid="dismiss"
                          onClick={() => {
                            sfx.click();
                            setReports((prev) => prev.filter((r) => r.id !== rep.id));
                            setToast(`已忽略并保留 ${rep.authorGamertag} 的内容`);
                          }}
                        >
                          忽略举报（保留内容）
                        </Button>
                        <Button
                          variant="destructive"
                          data-testid="delete"
                          onClick={() => {
                            sfx.alert();
                            setDeleteTarget(rep);
                          }}
                        >
                          删除违规内容
                        </Button>
                      </div>
                    </div>
                  ))}

                  <div style={{ display: 'flex', justifyContent: 'center' }}>
                    <Pagination currentPage={page} totalPages={1} onChange={setPage} inputMode={ctx.inputMode} collectionId="realms" />
                  </div>
                </>
              )}
            </div>
          </ScrollView>
        )}

        {deleteTarget && (
          <Modal
            contained
            overlayRole="realms"
            role="destructive"
            collectionId="realms"
            onOverlayClick={() => setDeleteTarget(null)}
          >
            <Modal.Header role="destructive" onClose={() => setDeleteTarget(null)} collectionId="realms">
              <span data-testid="deleteModal">确认删除该违规条目？</span>
            </Modal.Header>
            <Modal.Content>
              <Modal.Text>
                即将永久移除「{deleteTarget.authorGamertag}」发布的{deleteTarget.isComment ? '评论' : '动态'}，并通知举报成员处理结果。
              </Modal.Text>
            </Modal.Content>
            <Modal.Buttons horizontal>
              <Button
                variant="destructive"
                onClick={() => {
                  sfx.click();
                  setReports((prev) => prev.filter((r) => r.id !== deleteTarget.id));
                  setDeleteTarget(null);
                  setToast('已删除违规内容并关闭举报工单');
                }}
              >
                确认删除
              </Button>
              <Button
                variant="secondary"
                data-testid="deleteCancel"
                onClick={() => setDeleteTarget(null)}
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

/* ==================== 13. RealmsFeedNotifiers (/realms-feed-notifiers/:realmId/:index) ==================== */

export function RealmsFeedNotifiersTemplate({ ctx }: RealmsTemplateProps): React.ReactElement {
  const sfx = useRealmsSound();
  const narrow = isEffectiveNarrow(ctx);
  const report = MOCK_REPORTED_ITEMS[0];
  const notifiers = isPresetEmpty(ctx.mockPreset) ? [] : report.notifiers;

  return (
    <RealmsScreenShell ctx={ctx}>
      <VanillaScreenLayout
        title="举报人明细列表"
        onBack={() => {
          sfx.click();
          ctx.onNavigate?.('/moderate-realms-feed/realm-1');
        }}
        navbarRight={<Tag role="destructiveTint">共 {notifiers.length} 位举报人</Tag>}
      >
        <ScrollView inputMode={ctx.inputMode} style={{ flex: 1 }}>
          <div className={['ore-realms-page-pad', narrow ? 'ore-realms-page-pad--narrow' : ''].join(' ')}>
            <div className="ore-realms-box ore-realms-box--dark">
              <Typography type="captionShort" style={{ color: '#ac90f3' }}>
                关联被举报动态 · {report.authorGamertag}
              </Typography>
              <Typography type="bodySmall">{report.body}</Typography>
            </div>

            {notifiers.length === 0 ? (
              <EmptyStateMessage
                title="暂无举报人信息"
                text="该条目尚未关联具体的玩家举报详情。"
                imgSrc={REALMS_ASSETS.membersEmpty}
                collectionId="realms"
              />
            ) : (
              <div style={{ display: 'flex', flexDirection: 'column', gap: '0.8rem' }}>
                {notifiers.map((n, i) => (
                  <SemanticListItem key={`${n.gamertag}-${i}`} role="neutral" tall collectionId="realms">
                    <SemanticListItem.Cell>
                      <PlayerAvatar src={n.avatar} status="online" variant="medium" />
                    </SemanticListItem.Cell>
                    <SemanticListItem.Main>
                      <div className="ore-realms-row-wrap">
                        <Typography type="header5B">{n.gamertag}</Typography>
                        <Tag role="noticeTint">{n.reason}</Tag>
                      </div>
                      <Typography type="bodySmall" variant="dimmer">
                        {n.note}
                      </Typography>
                      <Typography type="captionShort" variant="dimmest">
                        举报时间：{n.reportedAt}
                      </Typography>
                    </SemanticListItem.Main>
                  </SemanticListItem>
                ))}
              </div>
            )}
          </div>
        </ScrollView>
      </VanillaScreenLayout>
    </RealmsScreenShell>
  );
}

/* ==================== 14 & 15. JS Redirects ==================== */

function RealmsRedirectTemplateBase({
  ctx,
  sourcePath,
  targetPath,
  title,
  description,
}: RealmsTemplateProps & {
  readonly sourcePath: string;
  readonly targetPath: string;
  readonly title: string;
  readonly description: string;
}): React.ReactElement {
  const sfx = useRealmsSound();
  return (
    <RealmsScreenShell ctx={ctx}>
      <div className="ore-realms-inline-modal-stage">
        <Modal contained overlayRole="realms" collectionId="realms">
          <Modal.Header hideCloseButton collectionId="realms">
            {title}
          </Modal.Header>
          <Modal.Content center>
            <Icon name="RealmsStories" width="3.6rem" height="3.6rem" color="#ac90f3" />
            <div className="ore-realms-code-display" style={{ fontSize: '1.4rem' }}>
              {sourcePath} → {targetPath}
            </div>
            <Modal.Text center>{description}</Modal.Text>
          </Modal.Content>
          <Modal.Buttons horizontal>
            <NineSliceButton
              variant="primary"
              realms
              onClick={() => {
                sfx.click();
                ctx.onNavigate?.(targetPath);
              }}
            >
              立即跳转至目标路由
            </NineSliceButton>
          </Modal.Buttons>
        </Modal>
      </div>
    </RealmsScreenShell>
  );
}

export function RedirectRealmsStoriesTemplate({ ctx }: RealmsTemplateProps): React.ReactElement {
  return (
    <RealmsRedirectTemplateBase
      ctx={ctx}
      sourcePath="/realms-stories"
      targetPath="/realms-stories/feed"
      title="Realms Stories 默认页签重定向"
      description="Bedrock 1.26.71 JS 路由表内置的 <Redirect> 节点：访问 /realms-stories 时自动补全默认页签并重定向到 /realms-stories/feed。"
    />
  );
}

export function RedirectRealmsStoryEntryRouteTemplate({ ctx }: RealmsTemplateProps): React.ReactElement {
  return (
    <RealmsRedirectTemplateBase
      ctx={ctx}
      sourcePath="/realms-story-entry-route"
      targetPath="/realms-story-entry-route/feed"
      title="Realms Stories 入口路由重定向"
      description="Bedrock 1.26.71 JS 路由表内置的 <Redirect> 节点：访问 /realms-story-entry-route 时自动重定向至 /realms-story-entry-route/feed 进行俱乐部权限初始化。"
    />
  );
}
