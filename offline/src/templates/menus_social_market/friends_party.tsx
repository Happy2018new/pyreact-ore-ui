import React, { useEffect, useMemo, useState } from 'react';
import { useSound } from '../../core/sound';
import {
  BaseTextField,
  Button,
  Checkbox,
  Divider,
  Icon,
  OptionPanel,
  PanelWithAction,
  PlayerAvatar,
  QRCode,
  Spacing,
  SquareIconButton,
  Switch,
  Toggles,
  Typography,
  VanillaScreenLayout,
} from '../../components/menus_core';
import {
  Accordion,
  Banner,
  ChatRail,
  CountBadge,
  Drawer,
  EmptyStateMessage,
  InputLegend,
  Modal,
  ModalMenu,
  ScrollView,
  SectionList,
  SideMenu,
  Tag,
  TabBar,
  TitleBar,
  VirtualList,
  type ModalMenuItem,
  type SectionListGroup,
} from '../../components/menus_containers';
import type { T2TemplateRenderContext } from '../types';
import {
  ASSETS,
  CURRENT_USER,
  INITIAL_PARTY_MESSAGES,
  MOCK_FRIENDS,
  TemplateViewport,
  isEffectiveNarrow,
  type MockPartyChatMessage,
  type MockPlayer,
} from './mockData';

/* ==========================================================================
 * 1. GlobalSocialDrawer (global_social_drawer)
 * Right-anchored 275ms Drawer with 好友(people) / 派对(party) / 世界(world) tabs
 * + Companion Party Chat pane (ChatRail + VirtualList + message composer)
 * ========================================================================== */

type SocialTabKey = 'people' | 'party' | 'world';

function resolveSocialTab(ctx: T2TemplateRenderContext): SocialTabKey {
  const raw = (ctx.activeTab ?? ctx.variant ?? 'people').toLowerCase();
  if (raw === 'party' || raw === 'companion:party-chat') return 'party';
  if (raw === 'world') return 'world';
  return 'people';
}

export function GlobalSocialDrawerTemplate({
  ctx,
  routeAliasBanner,
}: {
  readonly ctx: T2TemplateRenderContext;
  readonly routeAliasBanner?: string;
}): React.ReactElement {
  const { play } = useSound();
  const narrow = isEffectiveNarrow(ctx);
  const preset = ctx.mockPreset ?? 'default';

  const [isOpen, setIsOpen] = useState(true);
  const [activeTab, setActiveTab] = useState<SocialTabKey>(() => resolveSocialTab(ctx));
  const [chatOpen, setChatOpen] = useState<boolean>(
    () => ctx.variant === 'companion:party-chat' || preset === 'populated',
  );
  const [chatChannel, setChatChannel] = useState<string>('party');
  const [messages, setMessages] = useState<readonly MockPartyChatMessage[]>(INITIAL_PARTY_MESSAGES);
  const [draft, setDraft] = useState('');
  const [inParty, setInParty] = useState<boolean>(preset !== 'empty');
  const [selectedPlayer, setSelectedPlayer] = useState<MockPlayer | null>(null);
  const [toast, setToast] = useState<string | null>(null);

  useEffect(() => {
    setActiveTab(resolveSocialTab(ctx));
    if (ctx.variant === 'companion:party-chat') {
      setChatOpen(true);
    }
  }, [ctx.activeTab, ctx.variant]);

  const showToast = (msg: string): void => {
    setToast(msg);
    window.setTimeout(() => {
      setToast((prev) => (prev === msg ? null : prev));
    }, 2400);
  };

  const friendsList = useMemo(
    () => (preset === 'empty' ? [] : MOCK_FRIENDS.filter((p) => p.isFriend)),
    [preset],
  );
  const onlineFriends = friendsList.filter((p) => p.status !== 'offline');
  const offlineFriends = friendsList.filter((p) => p.status === 'offline');
  const worldPlayers = useMemo(
    () => (preset === 'empty' ? [] : [CURRENT_USER, ...MOCK_FRIENDS.filter((p) => p.isInWorld)]),
    [preset],
  );
  const partyMembers = useMemo(
    () => (inParty ? [CURRENT_USER, MOCK_FRIENDS[0], MOCK_FRIENDS[1]] : []),
    [inParty],
  );

  const sendMessage = (): void => {
    const clean = draft.trim();
    if (!clean) {
      play('ui.reject');
      return;
    }
    play('random.click');
    const now = new Date();
    const hhmm = `${String(now.getHours()).padStart(2, '0')}:${String(now.getMinutes()).padStart(2, '0')}`;
    setMessages((prev) => [
      ...prev,
      {
        id: `msg-${Date.now()}`,
        sender: CURRENT_USER.gamertag,
        avatar: CURRENT_USER.avatar,
        text: clean,
        time: hhmm,
      },
    ]);
    setDraft('');
  };

  const playerOptions: readonly ModalMenuItem[] = selectedPlayer
    ? [
        { id: 'join-game', label: '加入游戏', description: selectedPlayer.worldName ?? '加入当前世界' },
        { id: 'invite-party', label: '邀请加入派对', description: '发送组队邀请' },
        { id: 'view-profile', label: '查看档案', description: '打开玩家档案概览' },
        { id: 'edit-perm', label: '编辑玩家权限', description: '配置访客/成员/操作员权限' },
        { id: 'favorite', label: selectedPlayer.isFavorite ? '从收藏夹中移除' : '添加到收藏夹' },
        { id: 'mute', label: '静音' },
      ]
    : [];

  const handlePlayerMenuAction = (item: ModalMenuItem): void => {
    const target = selectedPlayer;
    setSelectedPlayer(null);
    if (!target) return;
    if (item.id === 'view-profile') {
      ctx.onNavigate?.('/profile/overview');
      return;
    }
    if (item.id === 'edit-perm') {
      ctx.onNavigate?.(`/player-permissions/${target.xuid}`);
      return;
    }
    showToast(`已对 ${target.gamertag} 执行：${item.label}`);
  };

  const companionPane = chatOpen ? (
    <div className="ore-t2-sm-chat-companion" data-testid="party-chat-companion">
      <ChatRail
        value={chatChannel}
        onChange={setChatChannel}
        tabs={[
          { value: 'party', label: '队伍聊天', icon: 'Party', badgeCount: 2 },
          { value: 'world', label: '世界聊天', icon: 'World' },
        ]}
      />
      <div className="ore-t2-sm-chat-pane">
        <TitleBar
          role="neutral80"
          right={
            <TitleBar.Close
              ariaLabel="关闭聊天窗口"
              onClick={() => {
                play('ui.drawer_close');
                setChatOpen(false);
              }}
            />
          }
        >
          {chatChannel === 'party' ? '队伍聊天' : '世界聊天'}
        </TitleBar>

        <div style={{ flex: 1, minHeight: 0, padding: '0.6rem' }}>
          {preset === 'error' ? (
            <EmptyStateMessage
              borderless
              imgSrc={ASSETS.genericError}
              title="聊天暂不可用"
              text="目前无法为队伍提供消息。请检查网络连接后重试。"
            />
          ) : (
            <VirtualList
              data={messages}
              height={340}
              itemHeightPx={68}
              renderFromBottom
              inputMode={ctx.inputMode}
              renderItem={(m) =>
                m.isSystem ? (
                  <div className="ore-t2-sm-chat-msg is-system">
                    <Typography type="captionShort" role="primaryTint">
                      {m.text} · {m.time}
                    </Typography>
                  </div>
                ) : (
                  <div className="ore-t2-sm-chat-msg">
                    <PlayerAvatar src={m.avatar} variant="small" hideStatusBadge />
                    <div style={{ flex: 1, minWidth: 0 }}>
                      <div style={{ display: 'flex', justifyContent: 'space-between', gap: '0.4rem' }}>
                        <Typography type="captionShort" fontWeight="bold">
                          {m.sender}
                        </Typography>
                        <Typography type="captionShort" variant="dimmest">
                          {m.time}
                        </Typography>
                      </div>
                      <Typography type="bodySmall" overflowWrap="break-word">
                        {m.text}
                      </Typography>
                    </div>
                  </div>
                )
              }
            />
          )}
        </div>

        <div className="ore-t2-sm-chat-composer">
          <div style={{ flex: 1, minWidth: 0 }}>
            <BaseTextField
              value={draft}
              onChange={setDraft}
              onSubmit={sendMessage}
              placeholder="输入队伍聊天消息..."
              role="neutral90"
            />
          </div>
          <Button variant="primary" onClick={sendMessage}>
            发送
          </Button>
        </div>
      </div>
    </div>
  ) : undefined;

  const drawerContent = (
    <div className="ore-t2-sm-drawer-frame">
      <div className="ore-t2-sm-drawer-header">
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.8rem' }}>
          <Icon name="Friends" role="neutral" />
          <Typography type="header5A">社交抽屉</Typography>
          <CountBadge role="primary" disableAlignSelf>
            {onlineFriends.length}
          </CountBadge>
        </div>
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.6rem' }}>
          <SquareIconButton
            icon="Comment"
            variant={chatOpen ? 'primary' : 'secondary'}
            narrationText="去聊天"
            onClick={() => {
              play('random.click');
              setChatOpen((v) => !v);
            }}
          />
          <SquareIconButton
            icon="Cross"
            variant="secondary"
            narrationText="关闭社交抽屉"
            onClick={() => {
              play('ui.drawer_close');
              setIsOpen(false);
            }}
          />
        </div>
      </div>

      {routeAliasBanner && (
        <Banner role="informative" icon="Information" disableSpacingTop>
          {routeAliasBanner}
        </Banner>
      )}

      <div className="ore-t2-sm-drawer-tabs">
        <TabBar
          value={activeTab}
          onChange={(v) => setActiveTab(v as SocialTabKey)}
          inputMode={ctx.inputMode}
          isCondensed
          tabs={[
            { value: 'people', label: '好友', icon: 'PeopleTab', badgeCount: onlineFriends.length },
            { value: 'party', label: '队伍', icon: 'Party', badgeCount: partyMembers.length || undefined },
            { value: 'world', label: '世界', icon: 'World', badgeCount: worldPlayers.length || undefined },
          ]}
        />
      </div>

      <div className="ore-t2-sm-drawer-body">
        {preset === 'error' ? (
          <div style={{ padding: '1.6rem' }}>
            <EmptyStateMessage
              imgSrc={ASSETS.genericError}
              title="无法加载社交列表"
              text="请检查你的互联网连接，以查看好友与队伍状态。"
              buttons={[{ label: '再试一次', role: 'primary', onClick: () => showToast('正在重新同步好友状态...') }]}
            />
          </div>
        ) : activeTab === 'people' ? (
          <ScrollView inputMode={ctx.inputMode} style={{ flex: 1 }}>
            <div className="ore-t2-sm-scroll-pad">
              <div className="ore-t2-sm-drawer-action-row">
                <div className="ore-t2-sm-drawer-action-grow">
                  <Button
                    variant="primary"
                    Icon="AddPlayer"
                    fullWidth
                    data-testid="friends-drawer-add-friends-button"
                    onClick={() => ctx.onNavigate?.('/add-friend/false')}
                  >
                    添加好友
                  </Button>
                </div>
                <div style={{ flexShrink: 0 }}>
                  <Button
                    variant="secondary"
                    Icon="Bell"
                    data-testid="friend-requests-button"
                    onClick={() => showToast('当前有 2 条待处理的好友请求')}
                  >
                    请求 (2)
                  </Button>
                </div>
              </div>

              {friendsList.length === 0 ? (
                <EmptyStateMessage
                  imgSrc={ASSETS.peopleEmpty}
                  title="暂无在线好友"
                  text="点击上方“添加好友”通过玩家代号搜索并添加好友一起游玩。"
                />
              ) : (
                <>
                  <Typography type="sectionHeader" variant="dimmer">
                    在线好友 ({onlineFriends.length})
                  </Typography>
                  {onlineFriends.map((friend) => (
                    <div key={friend.xuid} className="ore-t2-sm-player-row">
                      <PlayerAvatar src={friend.avatar} variant="medium" status={friend.status} />
                      <div className="ore-t2-sm-player-meta">
                        <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                          <Typography type="body" overflowEllipsis>
                            {friend.gamertag}
                          </Typography>
                          {friend.isFavorite && <Tag role="primaryTint">收藏</Tag>}
                        </div>
                        <Typography type="captionShort" variant="dimmer" overflowEllipsis>
                          {friend.presenceText}
                        </Typography>
                      </div>
                      {friend.worldName && (
                        <Button
                          variant="primary"
                          data-testid="join-world"
                          onClick={() => showToast(`正在加入 ${friend.worldName}...`)}
                        >
                          加入
                        </Button>
                      )}
                      <SquareIconButton
                        icon="Options"
                        variant="secondary"
                        narrationText={`${friend.gamertag} 的选项`}
                        onClick={() => setSelectedPlayer(friend)}
                      />
                    </div>
                  ))}

                  {offlineFriends.length > 0 && (
                    <>
                      <Spacing size={1} />
                      <Typography type="sectionHeader" variant="dimmer">
                        离线 ({offlineFriends.length})
                      </Typography>
                      {offlineFriends.map((friend) => (
                        <div key={friend.xuid} className="ore-t2-sm-player-row">
                          <PlayerAvatar
                            src={friend.avatar}
                            variant="medium"
                            status="offline"
                            grayscaleAvatar
                          />
                          <div className="ore-t2-sm-player-meta">
                            <Typography type="body" variant="dimmer" overflowEllipsis>
                              {friend.gamertag}
                            </Typography>
                            <Typography type="captionShort" variant="dimmest">
                              {friend.presenceText}
                            </Typography>
                          </div>
                          <SquareIconButton
                            icon="Options"
                            variant="secondary"
                            onClick={() => setSelectedPlayer(friend)}
                          />
                        </div>
                      ))}
                    </>
                  )}
                </>
              )}
            </div>
          </ScrollView>
        ) : activeTab === 'party' ? (
          <ScrollView inputMode={ctx.inputMode} style={{ flex: 1 }}>
            <div className="ore-t2-sm-scroll-pad">
              {!inParty ? (
                <EmptyStateMessage
                  imgSrc={ASSETS.partiesEmpty}
                  title="当前未加入队伍"
                  text="创建一个派对与最多 15 名好友一起进入世界或 Realms。"
                  buttons={[
                    {
                      label: '创建组队',
                      role: 'primary',
                      onClick: () => {
                        setInParty(true);
                        ctx.onNavigate?.('/create-party');
                      },
                    },
                  ]}
                />
              ) : (
                <>
                  <Banner role="primaryTint" icon="Party">
                    开放派对 ({partyMembers.length}/15) · 队长：{CURRENT_USER.gamertag}
                  </Banner>
                  <div className="ore-t2-sm-drawer-action-row">
                    <div className="ore-t2-sm-drawer-action-grow">
                      <Button
                        variant="primary"
                        Icon="Invite"
                        fullWidth
                        onClick={() => ctx.onNavigate?.('/invite-to-party')}
                      >
                        邀请加入派对
                      </Button>
                    </div>
                    <div style={{ flexShrink: 0 }}>
                      <Button
                        variant="secondary"
                        Icon="Comment"
                        onClick={() => setChatOpen((v) => !v)}
                      >
                        {chatOpen ? '隐藏聊天' : '去聊天'}
                      </Button>
                    </div>
                  </div>

                  <Typography type="sectionHeader" variant="dimmer">
                    队伍成员 ({partyMembers.length})
                  </Typography>
                  {partyMembers.map((member) => (
                    <div key={member.xuid} className="ore-t2-sm-player-row">
                      <PlayerAvatar src={member.avatar} variant="medium" status={member.status} />
                      <div className="ore-t2-sm-player-meta">
                        <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                          <Typography type="body">
                            {member.gamertag}
                            {member.xuid === CURRENT_USER.xuid ? '（你）' : ''}
                          </Typography>
                          {member.xuid === CURRENT_USER.xuid && <Tag role="primary">首领</Tag>}
                        </div>
                        <Typography type="captionShort" variant="dimmer">
                          {member.presenceText}
                        </Typography>
                      </div>
                      {member.xuid !== CURRENT_USER.xuid && (
                        <SquareIconButton
                          icon="Options"
                          variant="secondary"
                          onClick={() => setSelectedPlayer(member)}
                        />
                      )}
                    </div>
                  ))}
                  <Spacing size={1} />
                  <Button
                    variant="destructive"
                    data-testid="party-tab-leave-party-button"
                    fullWidth
                    onClick={() => {
                      play('ui.drawer_close');
                      setInParty(false);
                      showToast('你已离开当前队伍');
                    }}
                  >
                    离开派对
                  </Button>
                </>
              )}
            </div>
          </ScrollView>
        ) : (
          <ScrollView inputMode={ctx.inputMode} style={{ flex: 1 }}>
            <div className="ore-t2-sm-scroll-pad">
              <Banner role="informative" icon="World">
                当前世界：翡翠山谷生存（本地主机 · 多人游戏已开启）
              </Banner>
              <div className="ore-t2-sm-drawer-action-row">
                <div className="ore-t2-sm-drawer-action-grow">
                  <Button
                    variant="primary"
                    Icon="Invite"
                    fullWidth
                    onClick={() => showToast('已发送邀请加入游戏通知')}
                  >
                    邀请加入游戏
                  </Button>
                </div>
                <div style={{ flexShrink: 0 }}>
                  <Button
                    variant="secondary"
                    Icon="PlayerPermissions"
                    data-testid="player-permissions-button"
                    onClick={() => ctx.onNavigate?.(`/player-permissions/${MOCK_FRIENDS[0].xuid}`)}
                  >
                    权限
                  </Button>
                </div>
              </div>
              {worldPlayers.length === 0 ? (
                <EmptyStateMessage
                  imgSrc={ASSETS.peopleEmpty}
                  title="世界中暂无其他玩家"
                  text="邀请在线好友加入当前世界一起探险。"
                />
              ) : (
                worldPlayers.map((wp) => (
                  <div key={wp.xuid} className="ore-t2-sm-player-row">
                    <PlayerAvatar src={wp.avatar} variant="medium" status={wp.status} />
                    <div className="ore-t2-sm-player-meta">
                      <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                        <Typography type="body">
                          {wp.gamertag}
                          {wp.xuid === CURRENT_USER.xuid ? '（你）' : ''}
                        </Typography>
                        <Tag role={wp.permissionRole === 'operator' ? 'primaryTint' : 'neutral100'}>
                          {wp.permissionRole === 'operator'
                            ? '操作员'
                            : wp.permissionRole === 'visitor'
                              ? '访客'
                              : '成员'}
                        </Tag>
                      </div>
                      <Typography type="captionShort" variant="dimmer">
                        {wp.isHost ? '世界房主' : 'Xbox Live 联机成员'}
                      </Typography>
                    </div>
                    {wp.xuid !== CURRENT_USER.xuid && (
                      <SquareIconButton
                        icon="PlayerPermissions"
                        variant="secondary"
                        narrationText="编辑玩家权限"
                        onClick={() => ctx.onNavigate?.(`/player-permissions/${wp.xuid}`)}
                      />
                    )}
                  </div>
                ))
              )}
            </div>
          </ScrollView>
        )}
      </div>

      <div className="ore-t2-sm-drawer-footer">
        <InputLegend
          contained
          inputMode={ctx.inputMode}
          left={[
            { button: 'A', label: '选择' },
            { button: 'B', label: '返回', onClick: () => setIsOpen(false) },
          ]}
          right={[{ button: 'Y', label: chatOpen ? '关闭聊天' : '队伍聊天', onClick: () => setChatOpen((v) => !v) }]}
        />
      </div>
    </div>
  );

  return (
    <TemplateViewport ctx={ctx}>
      <div className="ore-t2-sm-social-drawer-wrap">
        <div className="ore-t2-sm-backdrop-scene">
          <div style={{ padding: '1.6rem', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
            <div>
              <Typography type="header5A">游戏主菜单 / 暂停背景舞台</Typography>
              <Typography type="captionShort" variant="dimmer">
                GlobalSocialDrawer（275ms 右侧锚定抽屉 + 伴随式队伍聊天面板）
              </Typography>
            </div>
            {!isOpen && (
              <Button
                variant="primary"
                Icon="Friends"
                onClick={() => {
                  play('ui.drawer_open');
                  setIsOpen(true);
                }}
              >
                重新打开社交抽屉
              </Button>
            )}
          </div>
          <div className="ore-t2-sm-backdrop-hint">
            <div className="ore-t2-sm-backdrop-row">
              <div className="ore-t2-sm-backdrop-card">
                <Typography type="body">翡翠山谷生存</Typography>
                <Typography type="captionShort" variant="dimmer">
                  生存 · 3/8 位玩家在线
                </Typography>
              </div>
              <div className="ore-t2-sm-backdrop-card">
                <Typography type="body">星辉筑梦领域</Typography>
                <Typography type="captionShort" variant="dimmer">
                  Realms Plus · 2 条未读故事
                </Typography>
              </div>
            </div>
          </div>
        </div>

        <Drawer
          isOpen={isOpen}
          anchor="right"
          onOverlayClick={() => setIsOpen(false)}
          drawerContent={drawerContent}
          companionContent={narrow ? undefined : companionPane}
        />

        <ModalMenu
          contained
          isOpen={selectedPlayer !== null}
          title={selectedPlayer ? `${selectedPlayer.gamertag} 的选项` : ''}
          items={playerOptions}
          onClose={() => setSelectedPlayer(null)}
          onItemSelect={handlePlayerMenuAction}
          inputMode={ctx.inputMode}
        />

        {toast && <div className="ore-t2-sm-snackbar">{toast}</div>}
      </div>
    </TemplateViewport>
  );
}

/* ==========================================================================
 * 2. GlobalLegacyFriendsDrawer (global_legacy_friends_drawer)
 * Legacy overlay switching between world-tab(in-game) & friends-list(out-of-game)
 * ========================================================================== */

export function GlobalLegacyFriendsDrawerTemplate({
  ctx,
}: {
  readonly ctx: T2TemplateRenderContext;
}): React.ReactElement {
  const { play } = useSound();
  const preset = ctx.mockPreset ?? 'default';
  const [isOpen, setIsOpen] = useState(true);
  const [mode, setMode] = useState<'world-tab(in-game)' | 'friends-list(out-of-game)'>(() =>
    ctx.variant === 'world-tab(in-game)' || ctx.activeTab === 'world-tab(in-game)'
      ? 'world-tab(in-game)'
      : 'friends-list(out-of-game)',
  );
  const [requestsModalOpen, setRequestsModalOpen] = useState(false);

  useEffect(() => {
    if (ctx.variant === 'world-tab(in-game)' || ctx.variant === 'friends-list(out-of-game)') {
      setMode(ctx.variant);
    }
  }, [ctx.variant]);

  const list =
    preset === 'empty'
      ? []
      : mode === 'world-tab(in-game)'
        ? [CURRENT_USER, ...MOCK_FRIENDS.filter((f) => f.isInWorld)]
        : MOCK_FRIENDS.filter((f) => f.isFriend);

  return (
    <TemplateViewport ctx={ctx}>
      <div className="ore-t2-sm-social-drawer-wrap">
        <div className="ore-t2-sm-backdrop-scene" style={{ padding: '1.6rem' }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: '1rem' }}>
            <div>
              <Typography type="header5A">旧版全局好友抽屉（特性开关 nx 关闭）</Typography>
              <Typography type="captionShort" variant="dimmer">
                局内切换为世界玩家列表 (SocialWorldTab)，局外切换为好友列表 (_U)
              </Typography>
            </div>
            {!isOpen && (
              <Button variant="primary" Icon="Friends" onClick={() => setIsOpen(true)}>
                打开旧版好友抽屉
              </Button>
            )}
          </div>
        </div>

        <Drawer
          isOpen={isOpen}
          anchor="right"
          onOverlayClick={() => setIsOpen(false)}
          drawerContent={
            <div className="ore-t2-sm-drawer-frame">
              <div className="ore-t2-sm-drawer-header">
                <Typography type="header5A">
                  {mode === 'world-tab(in-game)' ? '世界中的玩家' : `好友 (${list.length})`}
                </Typography>
                <div style={{ display: 'flex', gap: '0.6rem' }}>
                  <SquareIconButton
                    icon="Cross"
                    variant="secondary"
                    onClick={() => {
                      play('ui.drawer_close');
                      setIsOpen(false);
                    }}
                  />
                </div>
              </div>

              <div style={{ padding: '0.8rem 1.2rem', backgroundColor: '#242425', borderBottom: '0.2rem solid #1e1e1f' }}>
                <Toggles
                  lockToToggles
                  value={mode}
                  onChange={(v) => setMode(v)}
                  options={[
                    { value: 'friends-list(out-of-game)', label: '局外好友列表' },
                    { value: 'world-tab(in-game)', label: '局内世界标签' },
                  ]}
                />
              </div>

              <ScrollView inputMode={ctx.inputMode} style={{ flex: 1 }}>
                <div className="ore-t2-sm-scroll-pad">
                  {mode === 'friends-list(out-of-game)' ? (
                    <div className="ore-t2-sm-drawer-action-row">
                      <div className="ore-t2-sm-drawer-action-grow">
                        <Button
                          variant="primary"
                          Icon="AddPlayer"
                          fullWidth
                          data-testid="friends-drawer-add-friends-button"
                          onClick={() => ctx.onNavigate?.('/add-friend/false')}
                        >
                          添加好友
                        </Button>
                      </div>
                      <div style={{ flexShrink: 0 }}>
                        <Button
                          variant="secondary"
                          data-testid="friend-requests-button"
                          onClick={() => setRequestsModalOpen(true)}
                        >
                          好友请求 (1)
                        </Button>
                      </div>
                    </div>
                  ) : (
                    <Button
                      variant="primary"
                      Icon="Invite"
                      fullWidth
                      onClick={() => ctx.onNavigate?.('/invite-to-party')}
                    >
                      邀请加入游戏
                    </Button>
                  )}

                  {preset === 'error' ? (
                    <EmptyStateMessage
                      imgSrc={ASSETS.genericError}
                      title="无互联网连接"
                      text="请检查你的互联网连接，以查看好友。"
                    />
                  ) : list.length === 0 ? (
                    <EmptyStateMessage
                      imgSrc={ASSETS.peopleEmpty}
                      title="暂无可显示的玩家"
                      text="添加好友或开启多人联机世界后将在此处显示。"
                    />
                  ) : (
                    list.map((player) => (
                      <div key={player.xuid} className="ore-t2-sm-player-row">
                        <PlayerAvatar
                          src={player.avatar}
                          variant="medium"
                          status={player.status}
                          grayscaleAvatar={player.status === 'offline'}
                        />
                        <div className="ore-t2-sm-player-meta">
                          <Typography type="body">
                            {player.gamertag}
                            {player.xuid === CURRENT_USER.xuid ? '（你）' : ''}
                          </Typography>
                          <Typography type="captionShort" variant="dimmer">
                            {player.presenceText}
                          </Typography>
                        </div>
                        {mode === 'world-tab(in-game)' && player.xuid !== CURRENT_USER.xuid ? (
                          <SquareIconButton
                            icon="PlayerPermissions"
                            variant="secondary"
                            data-testid="player-permissions-button"
                            onClick={() => ctx.onNavigate?.(`/player-permissions/${player.xuid}`)}
                          />
                        ) : (
                          player.worldName && (
                            <Button
                              variant="primary"
                              data-testid="join-world"
                              onClick={() => play('random.click')}
                            >
                              加入
                            </Button>
                          )
                        )}
                      </div>
                    ))
                  )}
                </div>
              </ScrollView>
            </div>
          }
        />

        <Modal contained open={requestsModalOpen} onOverlayClick={() => setRequestsModalOpen(false)}>
          <Modal.Header onClose={() => setRequestsModalOpen(false)}>好友请求</Modal.Header>
          <Modal.Content>
            <div className="ore-t2-sm-player-row">
              <PlayerAvatar src={ASSETS.avatarSunny} variant="medium" status="online" />
              <div className="ore-t2-sm-player-meta">
                <Typography type="body">SunnyMiner</Typography>
                <Typography type="captionShort" variant="dimmer">
                  请求添加你为好友
                </Typography>
              </div>
              <Button variant="primary" onClick={() => setRequestsModalOpen(false)}>
                接受
              </Button>
            </div>
          </Modal.Content>
          <Modal.Buttons>
            <Button
              variant="secondary"
              data-testid="friend-requests-modal-close-button"
              onClick={() => setRequestsModalOpen(false)}
            >
              关闭
            </Button>
          </Modal.Buttons>
        </Modal>
      </div>
    </TemplateViewport>
  );
}

/* ==========================================================================
 * 3. FriendsDrawerRoute (friends_drawer_route)
 * Route alias /friends-drawer/:tab? bridging directly to GlobalSocialDrawer
 * ========================================================================== */

export function FriendsDrawerRouteTemplate({
  ctx,
}: {
  readonly ctx: T2TemplateRenderContext;
}): React.ReactElement {
  const tab = ctx.activeTab ?? ctx.variant ?? 'people';
  return (
    <GlobalSocialDrawerTemplate
      ctx={ctx}
      routeAliasBanner={`路由桥接 /friends-drawer/${tab} → 自动展开全局 SocialDrawer，关闭抽屉将返回上一页`}
    />
  );
}

/* ==========================================================================
 * 4. AddFriend (add_friend)
 * Gamertag search + Recommended / Recently Played With / Followers Accordions
 * ========================================================================== */

export function AddFriendTemplate({
  ctx,
}: {
  readonly ctx: T2TemplateRenderContext;
}): React.ReactElement {
  const { play } = useSound();
  const preset = ctx.mockPreset ?? 'default';
  const [query, setQuery] = useState(ctx.variant === 'openKeyboard:true' ? 'Sunny' : '');
  const [addedIds, setAddedIds] = useState<readonly string[]>([]);
  const [qrOpen, setQrOpen] = useState(false);

  const toggleAdd = (xuid: string): void => {
    play('random.click');
    setAddedIds((prev) => (prev.includes(xuid) ? prev.filter((id) => id !== xuid) : [...prev, xuid]));
  };

  const searchMatches = useMemo(() => {
    const q = query.trim().toLowerCase();
    if (!q) return [];
    return MOCK_FRIENDS.filter((p) => p.gamertag.toLowerCase().includes(q));
  }, [query]);

  const recommended = preset === 'empty' ? [] : [MOCK_FRIENDS[3], MOCK_FRIENDS[4]];
  const recent = preset === 'empty' ? [] : [MOCK_FRIENDS[0], MOCK_FRIENDS[1]];
  const followers = preset === 'empty' ? [] : MOCK_FRIENDS.filter((p) => p.isFollower);

  const renderPlayerCard = (p: MockPlayer): React.ReactElement => {
    const added = addedIds.includes(p.xuid) || Boolean(p.isFriend);
    return (
      <div key={p.xuid} className="ore-t2-sm-player-row">
        <PlayerAvatar src={p.avatar} variant="medium" status={p.status} />
        <div className="ore-t2-sm-player-meta">
          <Typography type="body">{p.gamertag}</Typography>
          <Typography type="captionShort" variant="dimmer">
            {p.presenceText} · {p.gamerscore}G
          </Typography>
        </div>
        <Button
          variant={added ? 'secondary' : 'primary'}
          Icon={added ? 'Checkmark' : 'AddPlayer'}
          onClick={() => toggleAdd(p.xuid)}
        >
          {added ? '已是好友' : '添加好友'}
        </Button>
      </div>
    );
  };

  return (
    <TemplateViewport ctx={ctx}>
      <VanillaScreenLayout
        title="搜索玩家"
        onBack={() => ctx.onNavigate?.('/play')}
        navbarRight={
          <Button variant="secondary" Icon="QrCode" onClick={() => setQrOpen(true)}>
            分享个人二维码
          </Button>
        }
      >
        <div className="ore-t2-sm-two-col">
          <div className="ore-t2-sm-left-rail">
            <OptionPanel>
              <Typography type="sectionHeader">按玩家代号搜索</Typography>
              <Spacing size={2} />
              <BaseTextField
                value={query}
                onChange={setQuery}
                clearable
                placeholderIcon="Search"
                placeholder="输入玩家代号（如 Alex、Sunny）..."
                role="neutral90"
              />
              <Spacing size={2} />
              <Typography type="captionShort" variant="dimmer">
                {ctx.variant === 'openKeyboard:true'
                  ? '已自动唤起软键盘输入模式 (openKeyboard=true)'
                  : '支持跨平台查找 Xbox Live 与 Microsoft 账号玩家。'}
              </Typography>
              <Spacing size={2} />
              <Button variant="primary" Icon="QrCode" fullWidth onClick={() => setQrOpen(true)}>
                展示我的个人档案二维码
              </Button>
            </OptionPanel>
          </div>

          <div className="ore-t2-sm-right-main">
            <ScrollView inputMode={ctx.inputMode} style={{ flex: 1 }}>
              <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem', padding: '0.4rem' }}>
                {preset === 'error' ? (
                  <EmptyStateMessage
                    imgSrc={ASSETS.blockedFriends}
                    title="您需要许可！"
                    text="由于账号设置限制，您无法添加好友。使用账号设置中的“隐私和在线安全”查看和管理您的多人游戏设置。"
                    buttons={[{ label: '了解更多', role: 'primary', onClick: () => play('random.click') }]}
                  />
                ) : query.trim().length > 0 ? (
                  searchMatches.length === 0 ? (
                    <EmptyStateMessage
                      imgSrc={ASSETS.searchError}
                      title="未找到玩家代号 :("
                      text="请优化搜索。"
                      buttons={[{ label: '清除搜索', role: 'secondary', onClick: () => setQuery('') }]}
                    />
                  ) : (
                    <>
                      <Typography type="sectionHeader">搜索结果 ({searchMatches.length})</Typography>
                      {searchMatches.map(renderPlayerCard)}
                    </>
                  )
                ) : (
                  <>
                    <Accordion label="推荐" count={recommended.length} defaultExpanded>
                      {recommended.length === 0 ? (
                        <Typography type="bodySmall" variant="dimmer">
                          暂无推荐好友
                        </Typography>
                      ) : (
                        <div style={{ display: 'flex', flexDirection: 'column', gap: '0.6rem' }}>
                          {recommended.map(renderPlayerCard)}
                        </div>
                      )}
                    </Accordion>

                    <Accordion label="最近一起玩的人" count={recent.length} defaultExpanded>
                      {recent.length === 0 ? (
                        <Typography type="bodySmall" variant="dimmer">
                          暂无最近一起玩的玩家记录
                        </Typography>
                      ) : (
                        <div style={{ display: 'flex', flexDirection: 'column', gap: '0.6rem' }}>
                          {recent.map(renderPlayerCard)}
                        </div>
                      )}
                    </Accordion>

                    <Accordion label="粉丝" count={followers.length}>
                      {followers.length === 0 ? (
                        <Typography type="bodySmall" variant="dimmer">
                          暂无未互相关注的粉丝
                        </Typography>
                      ) : (
                        <div style={{ display: 'flex', flexDirection: 'column', gap: '0.6rem' }}>
                          {followers.map(renderPlayerCard)}
                        </div>
                      )}
                    </Accordion>
                  </>
                )}
              </div>
            </ScrollView>
          </div>
        </div>

        <Modal contained open={qrOpen} onOverlayClick={() => setQrOpen(false)}>
          <Modal.Header onClose={() => setQrOpen(false)}>分享个人档案</Modal.Header>
          <Modal.Content center>
            <QRCode
              qrCodeSrc={`qr://minecraft-profile/${CURRENT_USER.xuid}`}
              width="14rem"
              height="14rem"
            />
            <Typography type="header6">{CURRENT_USER.gamertag}</Typography>
            <Typography type="captionShort" variant="dimmer" align="center">
              扫描二维码快速添加你为好友
            </Typography>
          </Modal.Content>
          <Modal.Buttons>
            <Button variant="primary" onClick={() => setQrOpen(false)}>
              完成
            </Button>
          </Modal.Buttons>
        </Modal>
      </VanillaScreenLayout>
    </TemplateViewport>
  );
}

/* ==========================================================================
 * 5. PlayerPermissions (player_permissions)
 * Visitor / Member / Operator / Custom + 8 granular ability switches + Kick modal
 * ========================================================================== */

type PermRole = 'visitor' | 'member' | 'operator' | 'custom';

interface AbilityState {
  readonly build: boolean;
  readonly mine: boolean;
  readonly doorsAndSwitches: boolean;
  readonly openContainers: boolean;
  readonly attackPlayers: boolean;
  readonly attackMobs: boolean;
  readonly teleport: boolean;
  readonly operatorCommands: boolean;
}

const ROLE_PRESETS: Record<Exclude<PermRole, 'custom'>, AbilityState> = {
  visitor: {
    build: false,
    mine: false,
    doorsAndSwitches: false,
    openContainers: false,
    attackPlayers: false,
    attackMobs: false,
    teleport: false,
    operatorCommands: false,
  },
  member: {
    build: true,
    mine: true,
    doorsAndSwitches: true,
    openContainers: true,
    attackPlayers: true,
    attackMobs: true,
    teleport: false,
    operatorCommands: false,
  },
  operator: {
    build: true,
    mine: true,
    doorsAndSwitches: true,
    openContainers: true,
    attackPlayers: true,
    attackMobs: true,
    teleport: true,
    operatorCommands: true,
  },
};

const ABILITY_META: readonly {
  readonly key: keyof AbilityState;
  readonly label: string;
  readonly desc: string;
}[] = [
  { key: 'build', label: '建造', desc: '在世界中放置方块' },
  { key: 'mine', label: '挖掘', desc: '摧毁世界元素并收集方块' },
  { key: 'doorsAndSwitches', label: '使用门和开关', desc: '在世界中激活可交互物品' },
  { key: 'openContainers', label: '打开容器', desc: '查看箱子，添加至箱子，并从箱子中获取物品' },
  { key: 'attackPlayers', label: '攻击玩家', desc: '参与玩家对玩家的战斗' },
  { key: 'attackMobs', label: '攻击生物', desc: '参与玩家对环境的战斗' },
  { key: 'teleport', label: '传送', desc: '立即移动到世界中的任意位置' },
  { key: 'operatorCommands', label: '操作员命令', desc: '访问高级服务器选项与作弊指令' },
];

export function PlayerPermissionsTemplate({
  ctx,
}: {
  readonly ctx: T2TemplateRenderContext;
}): React.ReactElement {
  const { play } = useSound();
  const narrow = isEffectiveNarrow(ctx);
  const preset = ctx.mockPreset ?? 'default';

  const players = useMemo(() => [CURRENT_USER, ...MOCK_FRIENDS.slice(0, 3)], []);
  const [selectedXuid, setSelectedXuid] = useState<string>(MOCK_FRIENDS[0].xuid);
  const [roleByPlayer, setRoleByPlayer] = useState<Record<string, PermRole>>({
    [CURRENT_USER.xuid]: 'operator',
    [MOCK_FRIENDS[0].xuid]: 'member',
    [MOCK_FRIENDS[1].xuid]: 'operator',
    [MOCK_FRIENDS[2].xuid]: 'visitor',
  });
  const [abilitiesByPlayer, setAbilitiesByPlayer] = useState<Record<string, AbilityState>>({
    [CURRENT_USER.xuid]: ROLE_PRESETS.operator,
    [MOCK_FRIENDS[0].xuid]: ROLE_PRESETS.member,
    [MOCK_FRIENDS[1].xuid]: ROLE_PRESETS.operator,
    [MOCK_FRIENDS[2].xuid]: ROLE_PRESETS.visitor,
  });
  const [kickModalOpen, setKickModalOpen] = useState(false);
  const [toast, setToast] = useState<string | null>(null);

  const selectedPlayer = players.find((p) => p.xuid === selectedXuid) ?? MOCK_FRIENDS[0];
  const currentRole = roleByPlayer[selectedPlayer.xuid] ?? 'member';
  const currentAbilities = abilitiesByPlayer[selectedPlayer.xuid] ?? ROLE_PRESETS.member;
  const isHostTarget = selectedPlayer.xuid === CURRENT_USER.xuid;

  const applyRole = (nextRole: PermRole): void => {
    play('random.click');
    setRoleByPlayer((prev) => ({ ...prev, [selectedPlayer.xuid]: nextRole }));
    if (nextRole !== 'custom') {
      setAbilitiesByPlayer((prev) => ({ ...prev, [selectedPlayer.xuid]: ROLE_PRESETS[nextRole] }));
    }
  };

  const toggleAbility = (key: keyof AbilityState, nextVal: boolean): void => {
    play('random.click');
    setAbilitiesByPlayer((prev) => ({
      ...prev,
      [selectedPlayer.xuid]: {
        ...(prev[selectedPlayer.xuid] ?? ROLE_PRESETS.member),
        [key]: nextVal,
      },
    }));
    setRoleByPlayer((prev) => ({ ...prev, [selectedPlayer.xuid]: 'custom' }));
  };

  const roleIcon = (r: PermRole) => {
    if (r === 'operator') return 'PermissionOperator' as const;
    if (r === 'visitor') return 'PermissionVisitor' as const;
    if (r === 'custom') return 'PermissionCustom' as const;
    return 'PermissionMemberIcon' as const;
  };

  return (
    <TemplateViewport ctx={ctx}>
      <VanillaScreenLayout
        title="翡翠山谷生存 的玩家权限"
        onBack={() => ctx.onNavigate?.('/friends-drawer/world')}
      >
        {preset === 'error' ? (
          <div style={{ padding: '2rem' }}>
            <EmptyStateMessage
              imgSrc={ASSETS.permissionsMissing}
              title="无法加载玩家权限"
              text="该玩家已离开当前世界，或你的操作员权限已被撤销。"
              buttons={[{ label: '返回', role: 'primary', onClick: () => ctx.onNavigate?.('/friends-drawer/world') }]}
            />
          </div>
        ) : (
          <div className="ore-t2-sm-two-col">
            <div className="ore-t2-sm-left-rail">
              <SideMenu
                narrow={narrow}
                adaptToNarrowScreens={false}
                header={<Typography type="header6">世界成员 ({players.length})</Typography>}
              >
                <SideMenu.ItemList>
                  {players.map((p) => {
                    const r = roleByPlayer[p.xuid] ?? 'member';
                    return (
                      <SideMenu.ListItem
                        key={p.xuid}
                        selected={p.xuid === selectedPlayer.xuid}
                        icon={roleIcon(r)}
                        label={`${p.gamertag}${p.xuid === CURRENT_USER.xuid ? '（房主）' : ''}`}
                        subtitle={
                          r === 'operator'
                            ? '操作员'
                            : r === 'visitor'
                              ? '访客'
                              : r === 'custom'
                                ? '自定义'
                                : '成员'
                        }
                        onClick={() => setSelectedXuid(p.xuid)}
                      />
                    );
                  })}
                </SideMenu.ItemList>
              </SideMenu>
            </div>

            <div className="ore-t2-sm-right-main">
              <ScrollView inputMode={ctx.inputMode} style={{ flex: 1 }}>
                <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem', padding: '0.4rem' }}>
                  <OptionPanel>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '1.2rem' }}>
                      <PlayerAvatar src={selectedPlayer.avatar} variant="large" status={selectedPlayer.status} />
                      <div style={{ flex: 1 }}>
                        <Typography type="header5A">{selectedPlayer.gamertag}</Typography>
                        <Typography type="captionShort" variant="dimmer">
                          {isHostTarget ? '当前世界房主，始终保留操作员权限' : '修改后将在返回时自动保存并同步'}
                        </Typography>
                      </div>
                      <Tag role={currentRole === 'operator' ? 'primaryTint' : 'neutral100'} bordered>
                        {currentRole === 'operator'
                          ? '操作员'
                          : currentRole === 'visitor'
                            ? '访客'
                            : currentRole === 'custom'
                              ? '自定义'
                              : '成员'}
                      </Tag>
                    </div>
                  </OptionPanel>

                  <Toggles
                    title="玩家权限等级"
                    description="选择预设角色，或通过下方开关单独配置权限（将自动切换为自定义）"
                    narrow={narrow}
                    disabled={isHostTarget}
                    value={currentRole}
                    onChange={(v) => applyRole(v as PermRole)}
                    options={[
                      { value: 'visitor', label: '访客', Icon: 'PermissionVisitor' },
                      { value: 'member', label: '成员', Icon: 'PermissionMemberIcon' },
                      { value: 'operator', label: '操作员', Icon: 'PermissionOperator' },
                      { value: 'custom', label: '自定义', Icon: 'PermissionCustom' },
                    ]}
                  />

                  <Divider />
                  <Typography type="sectionHeader">细粒度能力开关</Typography>
                  {ABILITY_META.map((item) => (
                    <Switch
                      key={item.key}
                      title={item.label}
                      description={item.desc}
                      disabled={isHostTarget}
                      value={currentAbilities[item.key]}
                      onChange={(next) => toggleAbility(item.key, next)}
                    />
                  ))}

                  {!isHostTarget && (
                    <PanelWithAction
                      title="移除玩家"
                      description={`将 ${selectedPlayer.gamertag} 从当前世界会话中踢出`}
                      buttonPosition="right"
                      buttons={
                        <Button variant="destructive" onClick={() => setKickModalOpen(true)}>
                          从世界中踢出 {selectedPlayer.gamertag}
                        </Button>
                      }
                    />
                  )}
                </div>
              </ScrollView>
            </div>
          </div>
        )}

        <Modal contained open={kickModalOpen} onOverlayClick={() => setKickModalOpen(false)} role="destructive">
          <Modal.Header role="destructive" onClose={() => setKickModalOpen(false)}>
            踢出玩家确认
          </Modal.Header>
          <Modal.Content>
            <Modal.Text>
              确定要将 {selectedPlayer.gamertag} 从“翡翠山谷生存”中踢出吗？对方在重新受邀前将无法加入。
            </Modal.Text>
          </Modal.Content>
          <Modal.Buttons horizontal>
            <Button
              variant="destructive"
              onClick={() => {
                setKickModalOpen(false);
                setToast(`已将 ${selectedPlayer.gamertag} 踢出世界`);
              }}
            >
              确认踢出
            </Button>
            <Button variant="secondary" onClick={() => setKickModalOpen(false)}>
              取消
            </Button>
          </Modal.Buttons>
        </Modal>

        {toast && <div className="ore-t2-sm-snackbar">{toast}</div>}
      </VanillaScreenLayout>
    </TemplateViewport>
  );
}

/* ==========================================================================
 * 6. CreateParty (create_party)
 * Privacy Open / InviteOnly + max 15 players + initial friend invite checklist
 * ========================================================================== */

export function CreatePartyTemplate({
  ctx,
}: {
  readonly ctx: T2TemplateRenderContext;
}): React.ReactElement {
  const { play } = useSound();
  const narrow = isEffectiveNarrow(ctx);
  const preset = ctx.mockPreset ?? 'default';

  const [privacy, setPrivacy] = useState<'Open' | 'InviteOnly'>(() =>
    ctx.variant === 'privacy:Open' ? 'Open' : 'InviteOnly',
  );
  const [selectedXuids, setSelectedXuids] = useState<readonly string[]>(() =>
    preset === 'empty' ? [] : [MOCK_FRIENDS[0].xuid],
  );
  const [createdMsg, setCreatedMsg] = useState<string | null>(null);

  useEffect(() => {
    if (ctx.variant === 'privacy:Open') setPrivacy('Open');
    if (ctx.variant === 'privacy:InviteOnly') setPrivacy('InviteOnly');
  }, [ctx.variant]);

  const toggleSelect = (xuid: string): void => {
    play('random.click');
    setSelectedXuids((prev) => (prev.includes(xuid) ? prev.filter((x) => x !== xuid) : [...prev, xuid]));
  };

  const groups: readonly SectionListGroup<MockPlayer>[] =
    preset === 'empty'
      ? []
      : [
          {
            id: 'online',
            title: '在线好友',
            items: MOCK_FRIENDS.filter((p) => p.isFriend && p.status !== 'offline'),
          },
          {
            id: 'recent',
            title: '最近一起玩的人',
            items: [MOCK_FRIENDS[3]],
          },
        ];

  return (
    <TemplateViewport ctx={ctx}>
      <VanillaScreenLayout title="创建队伍" onBack={() => ctx.onNavigate?.('/friends-drawer/party')}>
        {preset === 'error' ? (
          <div style={{ padding: '2rem' }}>
            <EmptyStateMessage
              imgSrc={ASSETS.genericError}
              title="无法创建派对"
              text="请稍后再试。"
              buttons={[{ label: '返回', role: 'primary', onClick: () => ctx.onNavigate?.('/friends-drawer/party') }]}
            />
          </div>
        ) : (
          <div className="ore-t2-sm-two-col">
            <div className="ore-t2-sm-left-rail" style={{ gap: '1.2rem' }}>
              <OptionPanel>
                <Typography type="header6">组队设置</Typography>
                <Spacing size={1} />
                <Typography type="captionShort" variant="dimmer">
                  一个派对最多可以有 15 名玩家。当前已选邀请 {selectedXuids.length} 位好友。
                </Typography>
              </OptionPanel>

              <Toggles
                title="组队隐私"
                narrow={narrow}
                value={privacy}
                onChange={(v) => setPrivacy(v as 'Open' | 'InviteOnly')}
                options={[
                  { value: 'Open', label: '打开', description: '每个人都可以加入。' },
                  { value: 'InviteOnly', label: '仅邀请', description: '玩家必须受邀加入派对。' },
                ]}
              />

              {createdMsg && (
                <Banner role="primaryTint" icon="Checkmark">
                  {createdMsg}
                </Banner>
              )}

              <Button
                variant="hero"
                Icon="Party"
                fullWidth
                onClick={() => {
                  play('random.click');
                  setCreatedMsg(
                    `已创建${privacy === 'Open' ? '开放' : '仅邀请'}派对，并向 ${selectedXuids.length} 位好友发出邀请！`,
                  );
                }}
              >
                创建队伍
              </Button>
            </div>

            <div className="ore-t2-sm-right-main">
              <Typography type="sectionHeader">选择初始邀请好友 ({selectedXuids.length}/14)</Typography>
              <SectionList
                data={groups}
                inputMode={ctx.inputMode}
                style={{ flex: 1 }}
                emptyMessage={
                  <EmptyStateMessage
                    imgSrc={ASSETS.peopleEmpty}
                    title="暂无可邀请的在线好友"
                    text="你仍可以先创建队伍，稍后再邀请好友加入。"
                  />
                }
                renderItem={(player) => {
                  const checked = selectedXuids.includes(player.xuid);
                  return (
                    <div
                      className={`ore-t2-sm-player-row ${checked ? 'is-selected' : ''}`}
                      style={{ cursor: 'pointer' }}
                      onClick={() => toggleSelect(player.xuid)}
                    >
                      <Checkbox value={checked} onClick={() => toggleSelect(player.xuid)} />
                      <PlayerAvatar src={player.avatar} variant="medium" status={player.status} />
                      <div className="ore-t2-sm-player-meta">
                        <Typography type="body">{player.gamertag}</Typography>
                        <Typography type="captionShort" variant="dimmer">
                          {player.presenceText}
                        </Typography>
                      </div>
                    </div>
                  );
                }}
              />
            </div>
          </div>
        )}
      </VanillaScreenLayout>
    </TemplateViewport>
  );
}

/* ==========================================================================
 * 7. InviteToParty (invite_to_party)
 * Invite additional friends into an active party
 * ========================================================================== */

export function InviteToPartyTemplate({
  ctx,
}: {
  readonly ctx: T2TemplateRenderContext;
}): React.ReactElement {
  const { play } = useSound();
  const preset = ctx.mockPreset ?? 'default';
  const [selected, setSelected] = useState<readonly string[]>(() =>
    preset === 'empty' ? [] : [MOCK_FRIENDS[4].xuid],
  );
  const [sentNotice, setSentNotice] = useState<string | null>(null);

  const toggle = (xuid: string): void => {
    play('random.click');
    setSelected((prev) => (prev.includes(xuid) ? prev.filter((id) => id !== xuid) : [...prev, xuid]));
  };

  const groups: readonly SectionListGroup<MockPlayer>[] =
    preset === 'empty'
      ? []
      : [
          {
            id: 'friends',
            title: '可邀请的好友',
            items: [MOCK_FRIENDS[3], MOCK_FRIENDS[4], MOCK_FRIENDS[2]],
          },
        ];

  return (
    <TemplateViewport ctx={ctx}>
      <VanillaScreenLayout
        title="邀请加入派对"
        onBack={() => ctx.onNavigate?.('/friends-drawer/party')}
        footer={
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', width: '100%', gap: '1rem' }}>
            <Typography type="bodySmall" variant="dimmer">
              当前派对成员：3/15 · 已选择 {selected.length} 位待邀请玩家
            </Typography>
            <Button
              variant="primary"
              disabled={selected.length === 0}
              Icon="Invite"
              onClick={() => {
                play('random.click');
                setSentNotice(`已向 ${selected.length} 位好友发送派对邀请！`);
              }}
            >
              发送邀请 ({selected.length})
            </Button>
          </div>
        }
      >
        <div className="ore-t2-sm-scroll-pad" style={{ flex: 1, minHeight: 0 }}>
          <OptionPanel>
            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', flexWrap: 'wrap', gap: '1rem' }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '1rem' }}>
                <PlayerAvatar.List
                  playerXuids={[CURRENT_USER.xuid, MOCK_FRIENDS[0].xuid, MOCK_FRIENDS[1].xuid]}
                  profileImageUrls={[CURRENT_USER.avatar, MOCK_FRIENDS[0].avatar, MOCK_FRIENDS[1].avatar]}
                />
                <div>
                  <Typography type="body">当前活跃派对 (3/15)</Typography>
                  <Typography type="captionShort" variant="dimmer">
                    首领：{CURRENT_USER.gamertag} · 开放派对
                  </Typography>
                </div>
              </div>
              <Tag role="primaryTint" bordered>
                支持 Realms 跟随传送
              </Tag>
            </div>
          </OptionPanel>

          {sentNotice && (
            <Banner role="primaryTint" icon="Checkmark">
              {sentNotice}
            </Banner>
          )}

          <SectionList
            data={groups}
            inputMode={ctx.inputMode}
            style={{ flex: 1 }}
            emptyMessage={
              <EmptyStateMessage
                imgSrc={ASSETS.peopleEmpty}
                title="没有更多可邀请的好友"
                text="你的所有在线好友都已经在此派对中了。"
              />
            }
            renderItem={(player) => {
              const checked = selected.includes(player.xuid);
              return (
                <div
                  className={`ore-t2-sm-player-row ${checked ? 'is-selected' : ''}`}
                  style={{ cursor: 'pointer' }}
                  onClick={() => toggle(player.xuid)}
                >
                  <Checkbox value={checked} onClick={() => toggle(player.xuid)} />
                  <PlayerAvatar
                    src={player.avatar}
                    variant="medium"
                    status={player.status}
                    grayscaleAvatar={player.status === 'offline'}
                  />
                  <div className="ore-t2-sm-player-meta">
                    <Typography type="body">{player.gamertag}</Typography>
                    <Typography type="captionShort" variant="dimmer">
                      {player.presenceText}
                    </Typography>
                  </div>
                </div>
              );
            }}
          />
        </div>
      </VanillaScreenLayout>
    </TemplateViewport>
  );
}

/* ==========================================================================
 * 8. PartyModal (party_modal)
 * 3 exact Bedrock modal variants:
 *   - decline-travel (NotFollowingPartyModal)
 *   - invite-party-to-realm (InvitePartyMembersToRealmModal)
 *   - invite-party-to-created-realm (CreateRealmInvitePartyModal)
 * ========================================================================== */

type PartyModalVariant = 'decline-travel' | 'invite-party-to-realm' | 'invite-party-to-created-realm';

export function PartyModalTemplate({
  ctx,
}: {
  readonly ctx: T2TemplateRenderContext;
}): React.ReactElement {
  const { play } = useSound();
  const [variant, setVariant] = useState<PartyModalVariant>(() => {
    if (
      ctx.variant === 'decline-travel' ||
      ctx.variant === 'invite-party-to-realm' ||
      ctx.variant === 'invite-party-to-created-realm'
    ) {
      return ctx.variant;
    }
    return 'invite-party-to-realm';
  });
  const [doNotShowAgain, setDoNotShowAgain] = useState(false);
  const [feedback, setFeedback] = useState<string | null>(null);

  useEffect(() => {
    if (
      ctx.variant === 'decline-travel' ||
      ctx.variant === 'invite-party-to-realm' ||
      ctx.variant === 'invite-party-to-created-realm'
    ) {
      setVariant(ctx.variant);
    }
  }, [ctx.variant]);

  const nonLeaderMembers = [MOCK_FRIENDS[0], MOCK_FRIENDS[1]];

  return (
    <TemplateViewport ctx={ctx}>
      <div className="ore-t2-sm-backdrop-scene">
        <div className="ore-t2-sm-redeem-state-strip" style={{ zIndex: 35 }}>
          <Typography type="captionShort" variant="dimmer">
            PartyModal 变体：
          </Typography>
          {(
            [
              ['decline-travel', 'decline-travel (未跟随队伍)'],
              ['invite-party-to-realm', 'invite-party-to-realm (邀请至领域)'],
              ['invite-party-to-created-realm', 'invite-party-to-created-realm (创建领域邀请)'],
            ] as const
          ).map(([id, label]) => (
            <button
              key={id}
              type="button"
              className={`ore-t2-sm-chip-btn ${variant === id ? 'is-active' : ''}`}
              onClick={() => {
                play('random.click');
                setVariant(id);
                setFeedback(null);
              }}
            >
              {label}
            </button>
          ))}
        </div>

        <div style={{ position: 'relative', flex: 1 }}>
          <Modal contained open onOverlayClick={() => ctx.onNavigate?.('/friends-drawer/party')}>
            {variant === 'decline-travel' ? (
              <>
                <Modal.Header onClose={() => ctx.onNavigate?.('/friends-drawer/party')}>
                  未跟随队伍
                </Modal.Header>
                <Modal.Content>
                  <Modal.Text>
                    你没有跟随你的队伍进入游戏。你可以随时从社交菜单中重新加入你的队伍。
                  </Modal.Text>
                  <Modal.Checkbox
                    label="不再显示此消息"
                    checked={doNotShowAgain}
                    onChange={setDoNotShowAgain}
                  />
                  {feedback && <Banner role="informative">{feedback}</Banner>}
                </Modal.Content>
                <Modal.Buttons>
                  <Button
                    variant="primary"
                    fullWidth
                    onClick={() => {
                      play('random.click');
                      setFeedback('已确认返回上一个界面');
                      ctx.onNavigate?.('/friends-drawer/party');
                    }}
                  >
                    返回
                  </Button>
                </Modal.Buttons>
              </>
            ) : variant === 'invite-party-to-realm' ? (
              <>
                <Modal.Header onClose={() => ctx.onNavigate?.('/friends-drawer/party')}>
                  邀请队伍加入 Realms？
                </Modal.Header>
                <Modal.Content>
                  <Modal.Text>是否希望邀请这些玩家成为你的 Realm 成员？</Modal.Text>
                  <div style={{ display: 'flex', flexDirection: 'column', gap: '0.6rem', width: '100%' }}>
                    {nonLeaderMembers.map((m) => (
                      <div key={m.xuid} className="ore-t2-sm-player-row">
                        <PlayerAvatar src={m.avatar} variant="small" status={m.status} />
                        <Typography type="body">{m.gamertag}</Typography>
                      </div>
                    ))}
                  </div>
                  {feedback && <Banner role="primaryTint">{feedback}</Banner>}
                </Modal.Content>
                <Modal.Buttons>
                  <Button
                    variant="primary"
                    fullWidth
                    onClick={() => {
                      play('random.click');
                      setFeedback('已将全部队伍成员邀请至“星辉筑梦领域”！');
                    }}
                  >
                    邀请
                  </Button>
                  <Spacing size={1} />
                  <Button
                    variant="secondary"
                    fullWidth
                    onClick={() => ctx.onNavigate?.('/friends-drawer/party')}
                  >
                    返回
                  </Button>
                </Modal.Buttons>
              </>
            ) : (
              <>
                <Modal.Header onClose={() => ctx.onNavigate?.('/friends-drawer/party')}>
                  邀请队伍加入 Realms？
                </Modal.Header>
                <Modal.Content>
                  <Modal.Paragraphs
                    paragraphs={[
                      '只有 Realm 成员才能在此处加入你。',
                      '是否想要添加他们来加入你的队伍？',
                    ]}
                  />
                  <div style={{ display: 'flex', flexDirection: 'column', gap: '0.6rem', width: '100%' }}>
                    {nonLeaderMembers.map((m) => (
                      <div key={m.xuid} className="ore-t2-sm-player-row">
                        <PlayerAvatar src={m.avatar} variant="small" status={m.status} />
                        <Typography type="body">{m.gamertag}</Typography>
                      </div>
                    ))}
                  </div>
                  {feedback && <Banner role="primaryTint">{feedback}</Banner>}
                </Modal.Content>
                <Modal.Buttons>
                  <Button
                    variant="primary"
                    fullWidth
                    onClick={() => {
                      play('random.click');
                      setFeedback('已邀请队伍成员并创建新的 Realm 世界！');
                    }}
                  >
                    邀请并创建
                  </Button>
                  <Spacing size={1} />
                  <Button
                    variant="secondary"
                    fullWidth
                    onClick={() => {
                      play('random.click');
                      setFeedback('已跳过邀请，仅创建 Realm 世界');
                    }}
                  >
                    创建但不邀请
                  </Button>
                </Modal.Buttons>
              </>
            )}
          </Modal>
        </div>
      </div>
    </TemplateViewport>
  );
}
