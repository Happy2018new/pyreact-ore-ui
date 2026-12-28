/* ==========================================================================
 * Bedrock 1.26.71 Ore UI — Realms Join, Members, Roles, Invites & Warnings
 * Implements 7 / 40 verified Realms T2 screen templates:
 *   1. join_realms_server
 *   2. join_realms_server_code
 *   3. realms_member_roles_and_permissions
 *   4. realms_members_invite
 *   5. realms_member_settings
 *   6. realms_join_from_backend_transient
 *   7. hardcore_mode_world_warning_modal
 * ========================================================================== */

import React, { useEffect, useState } from 'react';
import {
  BaseTextField,
  Button,
  CenteredPageLayout,
  Checkbox,
  Image,
  NineSliceButton,
  OptionPanel,
  PanelWithAction,
  PlayerAvatar,
  ProfanityFilteredTextField,
  QRCode,
  Spacing,
  Switch,
  Toggles,
  Typography,
  VanillaScreenLayout,
} from '../../components/menus_core';
import {
  Accordion,
  Banner,
  EmptyStateMessage,
  HardcoreHeart,
  LoadingSpinner,
  Modal,
  NavigationBarLayout,
  ScrollView,
  SectionHeader,
  SemanticListItem,
  SpecializedModals,
  TabBar,
  Tag,
} from '../../components/menus_containers';
import {
  isPresetEmpty,
  isPresetError,
  MOCK_REALM_MEMBERS,
  MOCK_REALMS,
  REALMS_ASSETS,
  type MockMemberPermission,
  type MockMemberRole,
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

/* ==================== 1. JoinRealmsServer (/join-realms-server) ==================== */

export function JoinRealmsServerTemplate({ ctx }: RealmsTemplateProps): React.ReactElement {
  const sfx = useRealmsSound();
  const narrow = isEffectiveNarrow(ctx);
  const [inviteCode, setInviteCode] = useState(isPresetEmpty(ctx.mockPreset) ? '' : 'STAR-1001');
  const [errorMsg, setErrorMsg] = useState<string | null>(
    isPresetError(ctx.mockPreset) ? '无效的邀请码或该邀请链接已被服主撤销，请核对后重新输入。' : null,
  );
  const [toast, setToast] = useState<string | null>(null);

  const pendingInvites = isPresetEmpty(ctx.mockPreset)
    ? []
    : [
        {
          id: 'inv-1',
          realmName: '好友生存联机服',
          owner: 'AlexCrafter',
          code: 'FRND-2048',
          slotName: '下界冒险第三季',
          players: 2,
          maxPlayers: 10,
        },
      ];

  const handleJoin = (): void => {
    const clean = inviteCode.trim();
    if (clean.length < 4) {
      sfx.reject();
      setErrorMsg('请输入至少 4 位有效领域邀请码或 realms.gg 邀请链接。');
      return;
    }
    sfx.click();
    setErrorMsg(null);
    setToast(`正在解析邀请码「${clean}」...`);
    ctx.onNavigate?.(`/join-realms-server/${encodeURIComponent(clean)}`);
  };

  return (
    <RealmsScreenShell ctx={ctx}>
      <VanillaScreenLayout
        title="加入 Realms 领域"
        onBack={() => {
          sfx.click();
          ctx.onNavigate?.('/play');
        }}
        navbarRight={
          <Button
            variant="secondary"
            Icon="QuestionMark"
            data-testid="help-button"
            onClick={() => {
              sfx.click();
              ctx.onNavigate?.('/realms-help-guides');
            }}
          >
            加入帮助
          </Button>
        }
      >
        <ScrollView inputMode={ctx.inputMode} style={{ flex: 1 }}>
          <div className={['ore-realms-page-pad', narrow ? 'ore-realms-page-pad--narrow' : ''].join(' ')}>
            <RealmsInlineToast message={toast} onDismiss={() => setToast(null)} />

            {errorMsg && (
              <Banner role="destructive" icon="Warning" collectionId="realms">
                <Banner.Text>{errorMsg}</Banner.Text>
              </Banner>
            )}

            <div className="ore-realms-box ore-realms-box--purple">
              <div className="ore-realms-row-between">
                <div>
                  <Typography type="header4A">输入领域邀请码或邀请链接</Typography>
                  <Typography type="bodySmall" variant="dimmer">
                    向服主索取 11 位邀请码或完整 realms.gg 链接，受邀加入完全免费。
                  </Typography>
                </div>
                <RealmsBrandBadge tier="plus" label="免费加入好友领域" />
              </div>

              <ProfanityFilteredTextField.WithButton
                label="邀请码 / 邀请链接"
                placeholder="例如：STAR-1001 或 realms.gg/STAR-1001-X9K"
                value={inviteCode}
                onChange={setInviteCode}
                clearable
                buttonText="加入领域"
                buttonVariant="primary"
                buttonDisabled={inviteCode.trim().length === 0}
                buttonOnClick={handleJoin}
                validationError={errorMsg ?? undefined}
                description="支持直接粘贴完整网址，系统会自动提取邀请码。"
              />

              <div className="ore-realms-row-wrap">
                <NineSliceButton
                  variant="primary"
                  realms
                  data-testid="join-realm-button"
                  disabled={inviteCode.trim().length === 0}
                  onClick={handleJoin}
                >
                  验证并加入领域
                </NineSliceButton>
                <Button
                  variant="secondary"
                  Icon="RealmsSwirl"
                  onClick={() => {
                    sfx.click();
                    setInviteCode('STAR-1001');
                    setErrorMsg(null);
                  }}
                >
                  填入示例邀请码 (STAR-1001)
                </Button>
              </div>
            </div>

            <SectionHeader
              title={`待处理的领域邀请 (${pendingInvites.length})`}
              description="来自好友直接发送到您收件箱的 Realms 邀请"
            />

            {pendingInvites.length === 0 ? (
              <OptionPanel>
                <Typography type="bodySmall" variant="dimmer" align="center">
                  当前收件箱中没有未处理的领域邀请。
                </Typography>
              </OptionPanel>
            ) : (
              pendingInvites.map((inv) => (
                <PanelWithAction
                  key={inv.id}
                  title={`${inv.realmName}（服主：${inv.owner}）`}
                  description={`当前世界：${inv.slotName} · 在线人数 ${inv.players}/${inv.maxPlayers} · 邀请码 ${inv.code}`}
                  buttons={
                    <NineSliceButton
                      variant="primary"
                      realms
                      onClick={() => {
                        sfx.click();
                        ctx.onNavigate?.(`/join-realms-server/${inv.code}`);
                      }}
                    >
                      接受并加入
                    </NineSliceButton>
                  }
                />
              ))
            )}
          </div>
        </ScrollView>
      </VanillaScreenLayout>
    </RealmsScreenShell>
  );
}

/* ==================== 2. JoinRealmsServerTransient (/join-realms-server/:code) ==================== */

export function JoinRealmsServerTransientTemplate({ ctx }: RealmsTemplateProps): React.ReactElement {
  const sfx = useRealmsSound();
  const realm = MOCK_REALMS[0];
  const [phase, setPhase] = useState<'resolving' | 'ready' | 'error'>(
    isPresetError(ctx.mockPreset) ? 'error' : ctx.mockPreset === 'empty' ? 'resolving' : 'ready',
  );
  const [toast, setToast] = useState<string | null>(null);

  return (
    <RealmsScreenShell ctx={ctx}>
      <ScrollView inputMode={ctx.inputMode} style={{ flex: 1 }}>
        <CenteredPageLayout
          title="正在解析领域邀请码"
          narrow={isEffectiveNarrow(ctx)}
          align="center"
          onBack={() => {
            sfx.click();
            ctx.onNavigate?.('/join-realms-server');
          }}
        >
          <RealmsInlineToast message={toast} onDismiss={() => setToast(null)} />

          {phase === 'resolving' && (
            <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', gap: '1.4rem', padding: '2rem 0' }}>
              <LoadingSpinner sizeRem={3.2} />
              <Typography type="header5A">正在校验邀请码 STAR-1001...</Typography>
              <Typography type="bodySmall" variant="dimmer" align="center">
                正在向 realmsMembership 服务验证领域信息与成员白名单状态。
              </Typography>
              <Button
                variant="primary"
                onClick={() => {
                  sfx.click();
                  setPhase('ready');
                }}
              >
                完成解析预览
              </Button>
            </div>
          )}

          {phase === 'error' && (
            <EmptyStateMessage
              title="无法通过此邀请码加入领域"
              text="该邀请链接已失效、领域已关闭，或服主已将您移出白名单。请向服主确认最新邀请码。"
              imgSrc={REALMS_ASSETS.realmsMissing}
              collectionId="realms"
              buttons={[
                {
                  label: '重试解析',
                  role: 'primary',
                  onClick: () => setPhase('ready'),
                },
                {
                  label: '关闭返回',
                  role: 'secondary',
                  onClick: () => ctx.onNavigate?.('/join-realms-server'),
                },
              ]}
            />
          )}

          {phase === 'ready' && (
            <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', gap: '1.2rem', width: '100%' }}>
              <Image
                src={realm.thumbnail}
                alt={realm.name}
                aspectRatio="16:9"
                width="100%"
                style={{ maxWidth: '42rem', border: '0.2rem solid #1e1e1f' }}
              />
              <RealmsBrandBadge tier="plus" label={`邀请码 ${realm.friendlyId} 已验证`} />
              <Typography type="header3" align="center">
                {realm.name}
              </Typography>
              <div style={{ display: 'flex', alignItems: 'center', gap: '1rem' }}>
                <PlayerAvatar src={REALMS_ASSETS.steveThumb} status="in_game" variant="medium" />
                <div>
                  <Typography type="bodySmall">服主：{realm.ownerName}</Typography>
                  <Typography type="captionShort" variant="dimmer">
                    当前世界：{realm.slotName} · 在线 {realm.activePlayers}/{realm.maxPlayers} 人
                  </Typography>
                </div>
              </div>

              <div className="ore-realms-row-wrap" style={{ justifyContent: 'center', marginTop: '0.6rem' }}>
                <NineSliceButton
                  variant="primary"
                  realms
                  data-testid="join-realm-button"
                  onClick={() => {
                    sfx.click();
                    setToast(`已接受邀请并连接「${realm.name}」！`);
                    ctx.onNavigate?.('/realms-join-from-backend-transient/realm-1/2');
                  }}
                >
                  加入「{realm.name}」
                </NineSliceButton>
                <Button
                  variant="secondary"
                  data-testid="join-realms-error-close-button"
                  onClick={() => {
                    sfx.click();
                    ctx.onNavigate?.('/join-realms-server');
                  }}
                >
                  取消
                </Button>
              </div>
            </div>
          )}
        </CenteredPageLayout>
      </ScrollView>
    </RealmsScreenShell>
  );
}

/* ==================== 3. RealmsMemberRolesAndPermissions ==================== */

export function RealmsMemberRolesAndPermissionsTemplate({ ctx }: RealmsTemplateProps): React.ReactElement {
  const sfx = useRealmsSound();
  const narrow = isEffectiveNarrow(ctx);
  const initialTab =
    ctx.activeTab === 'roles' || ctx.variant === 'roles' ? 'roles' : 'permissions';
  const [tab, setTab] = useState<'permissions' | 'roles'>(initialTab);
  const member = MOCK_REALM_MEMBERS[1]; // AlexCrafter
  const [permission, setPermission] = useState<MockMemberPermission>(member.permission);
  const [role, setRole] = useState<MockMemberRole>(member.role);
  const [canBuild, setCanBuild] = useState(true);
  const [canMine, setCanMine] = useState(true);
  const [canUseDoors, setCanUseDoors] = useState(true);
  const [canUseContainers, setCanUseContainers] = useState(true);
  const [canTeleport, setCanTeleport] = useState(true);
  const [promoteModalOpen, setPromoteModalOpen] = useState(false);
  const [toast, setToast] = useState<string | null>(null);

  useEffect(() => {
    if (ctx.activeTab === 'roles' || ctx.variant === 'roles') setTab('roles');
    else if (ctx.activeTab === 'permissions' || ctx.variant === 'permissions') setTab('permissions');
  }, [ctx.activeTab, ctx.variant]);

  const roleLabel = role === 'owner' ? '服主 (Owner)' : role === 'admin' ? '领域管理员 (Admin)' : '普通玩家 (Player)';
  const permLabel = permission === 'operator' ? '管理员 (Operator)' : permission === 'member' ? '成员 (Member)' : '访客 (Visitor)';

  return (
    <RealmsScreenShell ctx={ctx}>
      <NavigationBarLayout
        onBackButton={() => {
          sfx.click();
          ctx.onNavigate?.('/realms/realm-1/hub?tab=Community&item=Members');
        }}
        center={<Typography type="header5A">成员角色与权限配置 · {member.gamertag}</Typography>}
        right={<RealmsBrandBadge tier="plus" label={roleLabel} />}
        collectionId="realms"
      >
        <div style={{ padding: '0.8rem 1.4rem 0 1.4rem', backgroundColor: '#242425', borderBottom: '0.2rem solid #1e1e1f' }}>
          <TabBar
            value={tab}
            onChange={(v) => setTab(v as 'permissions' | 'roles')}
            inputMode={ctx.inputMode}
            collectionId="realms"
            tabs={[
              { value: 'permissions', label: '游戏内权限 (Permissions)', icon: 'PlayerPermissions' },
              { value: 'roles', label: '领域管理角色 (Roles)', icon: 'Operator' },
            ]}
          />
        </div>

        {isPresetError(ctx.mockPreset) ? (
          <RealmsErrorPanel
            title="保存成员权限失败"
            onRetry={() => setToast('已重新同步成员角色查询')}
            onBack={() => ctx.onNavigate?.('/realms/realm-1/hub?tab=Community&item=Members')}
          />
        ) : (
          <ScrollView inputMode={ctx.inputMode} style={{ flex: 1 }}>
            <div className={['ore-realms-page-pad', narrow ? 'ore-realms-page-pad--narrow' : ''].join(' ')}>
              <RealmsInlineToast message={toast} onDismiss={() => setToast(null)} />

              <div className={['ore-realms-member-split', narrow ? 'ore-realms-member-split--narrow' : ''].join(' ')}>
                {/* Left Player Sidebar */}
                <div className="ore-realms-box ore-realms-box--purple">
                  <div style={{ display: 'flex', alignItems: 'center', gap: '1.2rem' }}>
                    <PlayerAvatar src={member.avatar} status={member.status} variant="large" />
                    <div style={{ minWidth: 0 }}>
                      <Typography type="header4B" overflowEllipsis>
                        {member.gamertag}
                      </Typography>
                      <Typography type="captionShort" style={{ color: '#a0e081' }}>
                        {member.statusLabel}
                      </Typography>
                    </div>
                  </div>
                  <SemanticListItem small role="neutral80" collectionId="realms">
                    <SemanticListItem.Icon icon="Operator" sizeRem={1.8} />
                    <SemanticListItem.Main>
                      <Typography type="captionShort" variant="dimmer">
                        当前领域角色
                      </Typography>
                      <Typography type="bodySmall">{roleLabel}</Typography>
                    </SemanticListItem.Main>
                  </SemanticListItem>
                  <SemanticListItem small role="neutral80" collectionId="realms">
                    <SemanticListItem.Icon icon="PlayerPermissions" sizeRem={1.8} />
                    <SemanticListItem.Main>
                      <Typography type="captionShort" variant="dimmer">
                        当前游戏内权限
                      </Typography>
                      <Typography type="bodySmall">{permLabel}</Typography>
                    </SemanticListItem.Main>
                  </SemanticListItem>
                  <Button
                    variant="secondary"
                    fullWidth
                    Icon="Player"
                    onClick={() => {
                      sfx.click();
                      setToast(`已打开 ${member.gamertag} 的玩家资料卡`);
                    }}
                  >
                    查看玩家资料卡
                  </Button>
                </div>

                {/* Right Config Area */}
                <div style={{ display: 'flex', flexDirection: 'column', gap: '1.2rem' }}>
                  {tab === 'permissions' ? (
                    <>
                      <Toggles
                        title="预设游戏内权限级别"
                        description="决定玩家在「翡翠山谷主城」中的方块交互与指令执行能力。"
                        value={permission}
                        narrow={narrow}
                        onChange={(v) => {
                          setPermission(v);
                          if (v === 'visitor') {
                            setCanBuild(false);
                            setCanMine(false);
                            setCanUseContainers(false);
                            setCanTeleport(false);
                          } else if (v === 'member') {
                            setCanBuild(true);
                            setCanMine(true);
                            setCanUseContainers(true);
                            setCanTeleport(false);
                          } else {
                            setCanBuild(true);
                            setCanMine(true);
                            setCanUseContainers(true);
                            setCanTeleport(true);
                          }
                          setToast(`已将 ${member.gamertag} 的权限更新为 ${v}`);
                        }}
                        options={[
                          { value: 'visitor', label: '访客 (Visitor)', Icon: 'PermissionVisitor' },
                          { value: 'member', label: '成员 (Member)', Icon: 'PermissionMemberIcon' },
                          { value: 'operator', label: '管理员 (OP)', Icon: 'PermissionOperator' },
                        ]}
                      />

                      <SectionHeader title="精细交互权限开关" />
                      <Switch title="放置与建造方块" value={canBuild} onChange={setCanBuild} />
                      <Switch title="挖掘与破坏方块" value={canMine} onChange={setCanMine} />
                      <Switch title="使用门与红石开关" value={canUseDoors} onChange={setCanUseDoors} />
                      <Switch title="打开箱子与村民交易" value={canUseContainers} onChange={setCanUseContainers} />
                      <Switch title="执行管理员命令与传送" value={canTeleport} onChange={setCanTeleport} />
                    </>
                  ) : (
                    <>
                      <Banner role="informative" icon="Operator" collectionId="realms">
                        <Banner.Text>
                          领域管理员（Admin）可在服主离线时协助管理世界槽位、云端备份、成员邀请与 Realms Stories 社区审核。
                        </Banner.Text>
                      </Banner>

                      <Toggles
                        title="领域管理角色"
                        value={role === 'admin' ? 'admin' : 'player'}
                        narrow={narrow}
                        onChange={(next) => {
                          if (next === 'admin' && role !== 'admin') {
                            setPromoteModalOpen(true);
                          } else {
                            setRole('player');
                            setToast(`已将 ${member.gamertag} 调整为普通成员`);
                          }
                        }}
                        options={[
                          {
                            value: 'player',
                            label: '普通成员 (Player)',
                            description: '可自由游玩与发布故事，无后台管理权限',
                            Icon: 'Member',
                          },
                          {
                            value: 'admin',
                            label: '领域管理员 (Admin)',
                            description: '可管理世界备份、成员、故事审核与查看管理员日志',
                            Icon: 'Operator',
                          },
                        ]}
                      />

                      <OptionPanel>
                        <Typography type="header5B">管理员角色包含的管理动作 (Actions)</Typography>
                        <Spacing size={1} />
                        <div className="ore-realms-row-wrap">
                          <Tag role="primaryTint" collectionId="realms">管理世界与备份</Tag>
                          <Tag role="primaryTint" collectionId="realms">开启/关闭领域</Tag>
                          <Tag role="primaryTint" collectionId="realms">邀请与移除成员</Tag>
                          <Tag role="primaryTint" collectionId="realms">审核社区举报</Tag>
                          <Tag role="primaryTint" collectionId="realms">查看管理员日志</Tag>
                        </div>
                      </OptionPanel>
                    </>
                  )}
                </div>
              </div>
            </div>
          </ScrollView>
        )}

        {promoteModalOpen && (
          <Modal contained overlayRole="realms" collectionId="realms" onOverlayClick={() => setPromoteModalOpen(false)}>
            <Modal.Header onClose={() => setPromoteModalOpen(false)} collectionId="realms">
              授予领域管理员角色？
            </Modal.Header>
            <Modal.Content>
              <Modal.Text>
                确定将「{member.gamertag}」提升为领域管理员吗？管理员可以修改世界槽位、管理成员以及审核社区动态（但无法取消您的付费订阅）。
              </Modal.Text>
            </Modal.Content>
            <Modal.Buttons horizontal>
              <NineSliceButton
                variant="primary"
                realms
                data-testid="realms-roles-adminmodal-promote"
                onClick={() => {
                  sfx.click();
                  setRole('admin');
                  setPromoteModalOpen(false);
                  setToast(`已授予 ${member.gamertag} 领域管理员角色！`);
                }}
              >
                确认授予管理员
              </NineSliceButton>
              <Button
                variant="secondary"
                data-testid="realms-roles-adminmodal-cancel"
                onClick={() => setPromoteModalOpen(false)}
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

/* ==================== 4. RealmsInviteMembers (/realms/:realmId/members/invite) ==================== */

export function RealmsInviteMembersTemplate({ ctx }: RealmsTemplateProps): React.ReactElement {
  const sfx = useRealmsSound();
  const narrow = isEffectiveNarrow(ctx);
  const [query, setQuery] = useState('');
  const [selectedMap, setSelectedMap] = useState<Record<string, boolean>>({ 'cand-1': true });
  const [linkModalOpen, setLinkModalOpen] = useState(false);
  const [toast, setToast] = useState<string | null>(null);

  const friends = isPresetEmpty(ctx.mockPreset)
    ? []
    : [
        { id: 'cand-1', gamertag: 'MinaRedstone', avatar: REALMS_ASSETS.alexThumb, status: 'online' as const, sub: '在线 · 正在游玩 Minecraft' },
        { id: 'cand-2', gamertag: 'LeoArchitect', avatar: REALMS_ASSETS.steveThumb, status: 'online' as const, sub: '在线 · 主菜单' },
      ];
  const recent = isPresetEmpty(ctx.mockPreset)
    ? []
    : [
        { id: 'cand-3', gamertag: 'YukiBuilder', avatar: REALMS_ASSETS.defaultAvatar, status: 'offline' as const, sub: '昨天一同游玩于 好友生存联机服' },
      ];

  const filterFn = (g: string): boolean =>
    query.trim() === '' || g.toLowerCase().includes(query.trim().toLowerCase());

  const selectedCount = Object.values(selectedMap).filter(Boolean).length;

  return (
    <RealmsScreenShell ctx={ctx}>
      <NavigationBarLayout
        onBackButton={() => {
          sfx.click();
          ctx.onNavigate?.('/realms/realm-1/hub?tab=Community&item=Members');
        }}
        center={<Typography type="header5A">邀请成员加入「星辉筑梦领域」</Typography>}
        right={
          <Button
            variant="secondary"
            Icon="QrCode"
            data-testid="invite-link-button"
            onClick={() => {
              sfx.click();
              setLinkModalOpen(true);
            }}
          >
            分享邀请链接
          </Button>
        }
        collectionId="realms"
        footer={
          <div className="ore-realms-row-between" style={{ width: '100%', padding: '0.6rem 1.4rem' }}>
            <Typography type="captionShort" variant="dimmer">
              已选择 {selectedCount} 位玩家发送领域邀请
            </Typography>
            <NineSliceButton
              variant="primary"
              realms
              disabled={selectedCount === 0}
              onClick={() => {
                sfx.click();
                setToast(`已向 ${selectedCount} 位玩家发送「星辉筑梦领域」邀请！`);
                setSelectedMap({});
              }}
            >
              发送邀请 ({selectedCount})
            </NineSliceButton>
          </div>
        }
      >
        <ScrollView inputMode={ctx.inputMode} style={{ flex: 1 }}>
          <div className={['ore-realms-page-pad', narrow ? 'ore-realms-page-pad--narrow' : ''].join(' ')}>
            <RealmsInlineToast message={toast} onDismiss={() => setToast(null)} />

            <BaseTextField
              data-testid="invite-search-gamertag"
              placeholder="输入 Xbox 玩家代号搜索并邀请..."
              placeholderIcon="Search"
              value={query}
              onChange={setQuery}
              clearable
            />

            <PanelWithAction
              title="通过邀请链接与二维码快速分享"
              description={`当前有效链接：${MOCK_REALMS[0].inviteCode}`}
              buttons={
                <Button
                  variant="primary"
                  Icon="ShareGeneric"
                  onClick={() => {
                    sfx.click();
                    setLinkModalOpen(true);
                  }}
                >
                  查看链接与二维码
                </Button>
              }
            />

            <Accordion label="Xbox 好友" count={friends.filter((f) => filterFn(f.gamertag)).length} defaultExpanded>
              <div style={{ display: 'flex', flexDirection: 'column', gap: '0.6rem' }}>
                {friends.filter((f) => filterFn(f.gamertag)).length === 0 ? (
                  <Typography type="bodySmall" variant="dimmer">
                    没有匹配的可邀请好友
                  </Typography>
                ) : (
                  friends
                    .filter((f) => filterFn(f.gamertag))
                    .map((p) => {
                      const checked = Boolean(selectedMap[p.id]);
                      return (
                        <SemanticListItem key={p.id} role={checked ? 'primary' : 'neutral'} collectionId="realms">
                          <SemanticListItem.Cell>
                            <Checkbox
                              value={checked}
                              onClick={(next) => setSelectedMap((prev) => ({ ...prev, [p.id]: next }))}
                            />
                          </SemanticListItem.Cell>
                          <SemanticListItem.Cell>
                            <PlayerAvatar src={p.avatar} status={p.status} variant="medium" />
                          </SemanticListItem.Cell>
                          <SemanticListItem.Main>
                            <Typography type="header5B">{p.gamertag}</Typography>
                            <Typography type="captionShort" variant="dimmer">
                              {p.sub}
                            </Typography>
                          </SemanticListItem.Main>
                        </SemanticListItem>
                      );
                    })
                )}
              </div>
            </Accordion>

            <Accordion label="最近一起游玩过" count={recent.filter((f) => filterFn(f.gamertag)).length} defaultExpanded>
              <div style={{ display: 'flex', flexDirection: 'column', gap: '0.6rem' }}>
                {recent.filter((f) => filterFn(f.gamertag)).length === 0 ? (
                  <Typography type="bodySmall" variant="dimmer">
                    暂无近期联机记录
                  </Typography>
                ) : (
                  recent
                    .filter((f) => filterFn(f.gamertag))
                    .map((p) => {
                      const checked = Boolean(selectedMap[p.id]);
                      return (
                        <SemanticListItem key={p.id} role={checked ? 'primary' : 'neutral'} collectionId="realms">
                          <SemanticListItem.Cell>
                            <Checkbox
                              value={checked}
                              onClick={(next) => setSelectedMap((prev) => ({ ...prev, [p.id]: next }))}
                            />
                          </SemanticListItem.Cell>
                          <SemanticListItem.Cell>
                            <PlayerAvatar src={p.avatar} status={p.status} variant="medium" />
                          </SemanticListItem.Cell>
                          <SemanticListItem.Main>
                            <Typography type="header5B">{p.gamertag}</Typography>
                            <Typography type="captionShort" variant="dimmer">
                              {p.sub}
                            </Typography>
                          </SemanticListItem.Main>
                        </SemanticListItem>
                      );
                    })
                )}
              </div>
            </Accordion>
          </div>
        </ScrollView>

        {linkModalOpen && (
          <Modal contained overlayRole="realms" collectionId="realms" onOverlayClick={() => setLinkModalOpen(false)}>
            <Modal.Header onClose={() => setLinkModalOpen(false)} collectionId="realms">
              领域邀请链接与二维码
            </Modal.Header>
            <Modal.Content center>
              <QRCode qrCodeSrc="qr://realms.gg/STAR-1001-X9K" width="13rem" height="13rem" />
              <div className="ore-realms-code-display">{MOCK_REALMS[0].inviteCode}</div>
              <Modal.Text center>
                请仅向信任的好友分享该链接。如需撤销旧链接，请前往「成员设置」重置。
              </Modal.Text>
            </Modal.Content>
            <Modal.Buttons horizontal>
              <NineSliceButton
                variant="primary"
                realms
                onClick={() => {
                  sfx.click();
                  setLinkModalOpen(false);
                  setToast('已复制领域邀请链接 realms.gg/STAR-1001-X9K');
                }}
              >
                复制邀请链接
              </NineSliceButton>
              <Button variant="secondary" onClick={() => setLinkModalOpen(false)}>
                关闭
              </Button>
            </Modal.Buttons>
          </Modal>
        )}
      </NavigationBarLayout>
    </RealmsScreenShell>
  );
}

/* ==================== 5. RealmsMemberSettings (/realms/:realmId/member-settings) ==================== */

export function RealmsMemberSettingsTemplate({ ctx }: RealmsTemplateProps): React.ReactElement {
  const sfx = useRealmsSound();
  const narrow = isEffectiveNarrow(ctx);
  const [defaultPerm, setDefaultPerm] = useState<MockMemberPermission>('member');
  const [linkCode, setLinkCode] = useState(MOCK_REALMS[0].inviteCode);
  const [removeAllOpen, setRemoveAllOpen] = useState(false);
  const [toast, setToast] = useState<string | null>(null);

  return (
    <RealmsScreenShell ctx={ctx}>
      <NavigationBarLayout
        onBackButton={() => {
          sfx.click();
          ctx.onNavigate?.('/realms/realm-1/hub?tab=Community&item=Members');
        }}
        center={<Typography type="header5A">领域成员安全与默认权限设置</Typography>}
        right={<RealmsBrandBadge tier="plus" label="星辉筑梦领域" />}
        collectionId="realms"
      >
        <ScrollView inputMode={ctx.inputMode} style={{ flex: 1 }}>
          <div className={['ore-realms-page-pad', narrow ? 'ore-realms-page-pad--narrow' : ''].join(' ')}>
            <RealmsInlineToast message={toast} onDismiss={() => setToast(null)} />

            <Toggles
              title="新加入成员的默认游戏内权限"
              description="所有通过好友邀请或邀请链接首次进入领域的玩家将自动获得此默认权限。"
              value={defaultPerm}
              narrow={narrow}
              onChange={(v) => {
                setDefaultPerm(v);
                setToast(`新成员默认权限已设为：${v}`);
              }}
              options={[
                { value: 'visitor', label: '访客 (仅观光)', Icon: 'PermissionVisitor' },
                { value: 'member', label: '成员 (可建造挖掘)', Icon: 'PermissionMemberIcon' },
                { value: 'operator', label: '管理员 (OP)', Icon: 'PermissionOperator' },
              ]}
            />

            <PanelWithAction
              title="重置领域邀请链接"
              description={`当前邀请链接：${linkCode}。重置后旧链接会立即失效，现有成员不受影响。`}
              buttons={
                <Button
                  variant="secondary"
                  Icon="Reset"
                  onClick={() => {
                    sfx.click();
                    const suffix = Math.floor(100 + Math.random() * 900);
                    setLinkCode(`realms.gg/STAR-1001-R${suffix}`);
                    setToast('已生成全新的领域邀请链接，旧链接已作废');
                  }}
                >
                  刷新邀请码
                </Button>
              }
            />

            <Banner role="notice" icon="Warning" collectionId="realms">
              <Banner.Text>
                危险操作区：批量移除全部成员后，所有非服主玩家都需要重新接受邀请才能回到「星辉筑梦领域」。
              </Banner.Text>
            </Banner>

            <PanelWithAction
              title="移除全部领域成员"
              description={`当前共有 ${MOCK_REALM_MEMBERS.length - 1} 名非服主成员。`}
              buttons={
                <Button
                  variant="destructive"
                  Icon="RemovePlayer"
                  data-testid="remove-all-button"
                  onClick={() => {
                    sfx.alert();
                    setRemoveAllOpen(true);
                  }}
                >
                  清空全部成员
                </Button>
              }
            />
          </div>
        </ScrollView>

        {removeAllOpen && (
          <Modal contained overlayRole="realms" collectionId="realms" onOverlayClick={() => setRemoveAllOpen(false)}>
            <Modal.Header role="destructive" onClose={() => setRemoveAllOpen(false)} collectionId="realms">
              确认移除全部成员？
            </Modal.Header>
            <Modal.Content>
              <Modal.Text>
                此操作将把除服主外的所有成员移出「星辉筑梦领域」，且会立即断开正在线上的成员连接。确定继续吗？
              </Modal.Text>
            </Modal.Content>
            <Modal.Buttons horizontal>
              <Button
                variant="destructive"
                onClick={() => {
                  sfx.click();
                  setRemoveAllOpen(false);
                  setToast('已模拟执行清空成员列表操作');
                }}
              >
                确认移除全部
              </Button>
              <Button variant="secondary" onClick={() => setRemoveAllOpen(false)}>
                取消
              </Button>
            </Modal.Buttons>
          </Modal>
        )}
      </NavigationBarLayout>
    </RealmsScreenShell>
  );
}

/* ==================== 6. RealmsJoinFromBackendTransient ==================== */

const FLOW_LABELS: Readonly<Record<string, string>> = {
  '0:PlayScreen': '0 · 从「游戏」主列表加入',
  '1:SettingsScreen': '1 · 从设置界面返回加入',
  '2:InviteLink': '2 · 通过邀请链接加入',
  '3:AllowList': '3 · 好友白名单邀请加入',
  '4:Marketplace': '4 · 市场模板一键开服加入',
  '5:CreateScreen': '5 · 创建新世界后上传加入',
  '6:SlotsScreen': '6 · 切换槽位后直接加入',
  '7:ConnectToRealmLink': '7 · 外部深度链接连接',
  '8:EditWorld': '8 · 编辑世界后启动领域',
  '9:TimelineRequiredScreen': '9 · 同意时间线条款后加入',
  '10:RealmsPurchase': '10 · 购买完成后立即游玩',
  '11:PartyTravel': '11 · 小队集体传送至领域',
  '12:JoiningFriend': '12 · 跟随好友加入领域',
  '13:MainMenu': '13 · 主菜单快捷入口加入',
  '14:ReconnectOnResume': '14 · 切回前台自动重连',
  '15:TryReconnectFromDisconnectionScreen': '15 · 断线重连页面重试',
  '16:None': '16 · 默认后端连接流',
};

export function RealmsJoinFromBackendTransientTemplate({ ctx }: RealmsTemplateProps): React.ReactElement {
  const sfx = useRealmsSound();
  const activeFlow = ctx.variant && FLOW_LABELS[ctx.variant] ? ctx.variant : '0:PlayScreen';
  const isPartyFlow = activeFlow === '11:PartyTravel';
  const [modalMode, setModalMode] = useState<'connecting' | 'party' | 'hardcore' | 'error'>(
    isPresetError(ctx.mockPreset) ? 'error' : isPartyFlow ? 'party' : 'connecting',
  );

  useEffect(() => {
    if (isPresetError(ctx.mockPreset)) setModalMode('error');
    else if (activeFlow === '11:PartyTravel') setModalMode('party');
    else setModalMode('connecting');
  }, [activeFlow, ctx.mockPreset]);

  return (
    <RealmsScreenShell ctx={ctx}>
      <div className="ore-realms-inline-modal-stage">
        {modalMode === 'error' && (
          <SpecializedModals.ErrorModal
            contained
            title="连接领域服务器失败"
            errorMessage={`来源流：${FLOW_LABELS[activeFlow]}。无法与「星辉筑梦领域」建立安全联机握手，请检查网络或平台多人会员资格。`}
            actionLabel="重新连接"
            onAction={() => setModalMode('connecting')}
            onDismiss={() => ctx.onNavigate?.('/play')}
          />
        )}

        {modalMode === 'connecting' && (
          <Modal contained overlayRole="realms" collectionId="realms">
            <Modal.Header onClose={() => ctx.onNavigate?.('/play')} collectionId="realms">
              正在连接「星辉筑梦领域」
            </Modal.Header>
            <Modal.Content center>
              <Tag role="primaryTint" bordered collectionId="realms">
                Telemetry Flow: {FLOW_LABELS[activeFlow]}
              </Tag>
              <Modal.Spinner label="正在校验资源包、领域成员身份与云端世界槽位「翡翠山谷主城」..." />
            </Modal.Content>
            <Modal.Buttons horizontal>
              <Button
                variant="secondary"
                onClick={() => {
                  sfx.click();
                  setModalMode('party');
                }}
              >
                预览小队传送弹窗
              </Button>
              <Button
                variant="secondary"
                onClick={() => {
                  sfx.hardcore();
                  setModalMode('hardcore');
                }}
              >
                预览极限模式警告
              </Button>
              <Button
                variant="secondary"
                onClick={() => {
                  sfx.click();
                  ctx.onNavigate?.('/play');
                }}
              >
                取消连接
              </Button>
            </Modal.Buttons>
          </Modal>
        )}

        {modalMode === 'party' && (
          <Modal contained overlayRole="realms" collectionId="realms" onOverlayClick={() => setModalMode('connecting')}>
            <Modal.Header onClose={() => setModalMode('connecting')} collectionId="realms">
              邀请当前小队一同前往领域？
            </Modal.Header>
            <Modal.Content center>
              <PlayerAvatar.List
                playerXuids={['steve', 'alex', 'noor']}
                profileImageUrls={[REALMS_ASSETS.steveThumb, REALMS_ASSETS.alexThumb, REALMS_ASSETS.defaultAvatar]}
              />
              <Modal.Text center>
                您当前正处于 3 人联机小队中，是否携全部小队成员一起传送进入「星辉筑梦领域」？
              </Modal.Text>
            </Modal.Content>
            <Modal.Buttons horizontal>
              <NineSliceButton
                variant="primary"
                realms
                onClick={() => {
                  sfx.click();
                  setModalMode('connecting');
                }}
              >
                携小队一起加入
              </NineSliceButton>
              <Button variant="secondary" onClick={() => setModalMode('connecting')}>
                仅自己加入
              </Button>
            </Modal.Buttons>
          </Modal>
        )}

        {modalMode === 'hardcore' && (
          <Modal contained overlayRole="realms" collectionId="realms" onOverlayClick={() => setModalMode('connecting')}>
            <Modal.Header role="destructive" onClose={() => setModalMode('connecting')} collectionId="realms">
              即将进入极限模式领域
            </Modal.Header>
            <Modal.Content center>
              <HardcoreHeart sizeRem={3.2} />
              <Modal.Text center>
                该领域启用了极限模式（Hardcore），一旦死亡将无法重生。是否继续加入？
              </Modal.Text>
            </Modal.Content>
            <Modal.Buttons horizontal>
              <Button
                variant="destructive"
                data-testid="hardcore-warning-submit"
                onClick={() => {
                  sfx.hardcore();
                  setModalMode('connecting');
                }}
              >
                确认继续加入
              </Button>
              <Button
                variant="secondary"
                data-testid="hardcore-warning-cancel"
                onClick={() => setModalMode('connecting')}
              >
                取消
              </Button>
            </Modal.Buttons>
          </Modal>
        )}
      </div>
    </RealmsScreenShell>
  );
}

/* ==================== 7. HardcoreModeWorldWarningModal ==================== */

export function HardcoreModeWorldWarningModalTemplate({ ctx }: RealmsTemplateProps): React.ReactElement {
  const sfx = useRealmsSound();
  const [status, setStatus] = useState<string | null>(null);

  return (
    <RealmsScreenShell ctx={ctx}>
      <div className="ore-realms-inline-modal-stage">
        <Modal
          contained
          overlayRole="realms"
          role="destructive"
          collectionId="realms"
          onOverlayClick={() => ctx.onNavigate?.('/play')}
        >
          <Modal.Header
            role="destructive"
            collectionId="realms"
            onClose={() => {
              sfx.click();
              ctx.onNavigate?.('/play');
            }}
          >
            极限模式领域安全警告
          </Modal.Header>
          <Modal.Content center>
            <div style={{ display: 'flex', alignItems: 'center', gap: '1rem' }}>
              <HardcoreHeart sizeRem={3.6} />
              <RealmsBrandBadge tier="hardcore" label="单条命 · 困难锁定" />
            </div>
            <Typography type="header5A" align="center">
              您即将加入「极限深渊挑战领域」
            </Typography>
            <Modal.Paragraphs
              center
              paragraphs={[
                '该领域已开启极限模式（Hardcore Mode）：游戏难度永久锁定为困难，且玩家只有唯一一次生命机会。',
                '若在领域中阵亡，您将永久转为旁观者模式观战，无法在当前存档中重生。请做好万全准备后再出发！',
              ]}
            />
            {status && <Tag role="destructiveTint">{status}</Tag>}
          </Modal.Content>
          <Modal.Buttons horizontal>
            <Button
              variant="destructive"
              data-testid="hardcore-warning-submit"
              onClick={() => {
                sfx.hardcore();
                setStatus('已确认进入极限模式领域！');
                ctx.onNavigate?.('/realms-join-from-backend-transient/realm-3/0');
              }}
            >
              我已了解，继续加入
            </Button>
            <Button
              variant="secondary"
              data-testid="hardcore-warning-cancel"
              onClick={() => {
                sfx.click();
                ctx.onNavigate?.('/play');
              }}
            >
              取消返回
            </Button>
          </Modal.Buttons>
        </Modal>
      </div>
    </RealmsScreenShell>
  );
}
