import React, { useEffect, useState } from 'react';
import { useSound } from '../../core/sound';
import {
  Button,
  Divider,
  Icon,
  OptionPanel,
  PanelWithAction,
  PlayerAvatar,
  QRCode,
  Spacing,
  SquareIconButton,
  TextField,
  Toggles,
  Typography,
} from '../../components/menus_core';
import {
  Banner,
  Drawer,
  EmptyStateMessage,
  ErrorModal,
  Modal,
  NavigationBarLayout,
  NineSliceTabBar,
  PingIndicator,
  PlayerCountBadge,
  ProgressSpinnerModal,
  ScrollView,
  SideMenu,
  Tag,
  WorldCard,
  WorldListItem,
} from '../../components/menus_containers';
import type { T2TemplateRenderContext } from '../types';
import {
  ASSETS,
  CURRENT_USER,
  MOCK_EDITOR_SERVERS,
  MOCK_LOCAL_WORLDS,
  RedirectTemplateCard,
  TemplateViewport,
  isEffectiveNarrow,
  type MockEditorServer,
} from './mockData';

/* ==========================================================================
 * Shared Editor Menu Top Bar Right Controls (Settings + Account Drawer Trigger)
 * ========================================================================== */

function EditorTopBarActions({
  onOpenSettings,
  onOpenAccount,
  onOpenQuit,
}: {
  readonly onOpenSettings?: () => void;
  readonly onOpenAccount: () => void;
  readonly onOpenQuit?: () => void;
}): React.ReactElement {
  const { play } = useSound();
  return (
    <div className="ore-t2-sm-editor-bar-right">
      {onOpenQuit && (
        <SquareIconButton
          icon="Exit"
          variant="secondary"
          narrationText="退出游戏"
          onClick={onOpenQuit}
        />
      )}
      <NavigationBarLayout.Divider />
      <SquareIconButton
        icon="Settings"
        variant="secondary"
        data-testid="navigation-bar-layout-settings-button"
        narrationText="设置按钮"
        onClick={() => {
          play('random.click');
          onOpenSettings?.();
        }}
      />
      <NavigationBarLayout.Divider />
      <button
        type="button"
        className="ore-t2-sm-editor-account-btn"
        onClick={() => {
          play('ui.drawer_open');
          onOpenAccount();
        }}
      >
        <PlayerAvatar src={CURRENT_USER.avatar} variant="small" status="online" />
        <span>{CURRENT_USER.gamertag}</span>
      </button>
    </div>
  );
}

/* ==========================================================================
 * Shared Account Drawer Inner Panel (reused in EditorPlayScreen & AccountDrawer)
 * ========================================================================== */

function AccountDrawerInner({
  signedIn,
  onToggleSignIn,
  onClose,
  onOpenShare,
}: {
  readonly signedIn: boolean;
  readonly onToggleSignIn: () => void;
  readonly onClose: () => void;
  readonly onOpenShare: () => void;
}): React.ReactElement {
  const { play } = useSound();
  return (
    <div className="ore-t2-sm-drawer-frame" data-testid="account-tab-content">
      <div className="ore-t2-sm-drawer-header">
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.8rem' }}>
          <Icon name="Player" role="neutral" />
          <Typography type="header5A">账号</Typography>
        </div>
        <SquareIconButton
          icon="Cross"
          variant="secondary"
          narrationText="关闭账户抽屉"
          onClick={() => {
            play('ui.drawer_close');
            onClose();
          }}
        />
      </div>

      <ScrollView style={{ flex: 1 }}>
        <div className="ore-t2-sm-scroll-pad">
          {!signedIn ? (
            <EmptyStateMessage
              imgSrc={ASSETS.avatarFallback}
              title="你尚未登录"
              text="你需要账户才能访问某些功能，例如 Realms。"
              buttons={[
                {
                  label: '立即登录。',
                  role: 'primary',
                  onClick: () => {
                    play('random.click');
                    onToggleSignIn();
                  },
                },
              ]}
            />
          ) : (
            <>
              <OptionPanel>
                <div style={{ display: 'flex', alignItems: 'center', gap: '1.2rem' }}>
                  <PlayerAvatar
                    src={CURRENT_USER.avatar}
                    variant="large"
                    status="online"
                    identityBadge="xbox"
                  />
                  <div style={{ flex: 1, minWidth: 0 }}>
                    <Typography type="header5A">{CURRENT_USER.gamertag}</Typography>
                    <Typography type="captionShort" variant="dimmer">
                      已登录 Microsoft / Xbox Live
                    </Typography>
                    <Spacing size={1} />
                    <Tag role="primaryTint" icon="Gamerscore">
                      {CURRENT_USER.gamerscore.toLocaleString()} G
                    </Tag>
                  </div>
                </div>
              </OptionPanel>

              <PanelWithAction
                title="分享个人档案"
                description="生成二维码邀请协作者添加好友"
                buttonPosition="right"
                buttons={
                  <Button variant="secondary" Icon="QrCode" onClick={onOpenShare}>
                    二维码
                  </Button>
                }
              />

              <PanelWithAction
                title="隐私与在线安全"
                description="管理 Xbox Live 联机与编辑器服务器权限"
                buttonPosition="right"
                buttons={
                  <Button variant="secondary" Icon="ExternalLink" onClick={() => play('random.click')}>
                    管理
                  </Button>
                }
              />

              <Divider />
              <Button variant="destructive" fullWidth onClick={onToggleSignIn}>
                退出 Microsoft 账户（演示未登录态）
              </Button>
            </>
          )}
        </div>
      </ScrollView>
    </div>
  );
}

/* ==========================================================================
 * 1. EditorPlayScreen (editor_menu_play)
 * Official Editor Menu home screen: projects / servers tabs + AccountDrawer + QuitModal
 * ========================================================================== */

export function EditorPlayScreenTemplate({
  ctx,
}: {
  readonly ctx: T2TemplateRenderContext;
}): React.ReactElement {
  const { play } = useSound();
  const narrow = isEffectiveNarrow(ctx);
  const preset = ctx.mockPreset ?? 'default';

  const [tab, setTab] = useState<'projects' | 'servers'>(() =>
    ctx.activeTab === 'servers' || ctx.variant === 'servers' ? 'servers' : 'projects',
  );
  const [layout, setLayout] = useState<'grid' | 'list'>('grid');
  const [selectedServerId, setSelectedServerId] = useState<string>(MOCK_EDITOR_SERVERS[0].id);
  const [accountOpen, setAccountOpen] = useState(false);
  const [signedIn, setSignedIn] = useState(true);
  const [shareOpen, setShareOpen] = useState(false);
  const [quitOpen, setQuitOpen] = useState(false);
  const [addressModalServer, setAddressModalServer] = useState<MockEditorServer | null>(null);
  const [snack, setSnack] = useState<string | null>(null);

  useEffect(() => {
    if (ctx.activeTab === 'servers' || ctx.variant === 'servers') setTab('servers');
    if (ctx.activeTab === 'projects' || ctx.variant === 'projects') setTab('projects');
  }, [ctx.activeTab, ctx.variant]);

  const projects = preset === 'empty' ? [] : MOCK_LOCAL_WORLDS;
  const servers = preset === 'empty' ? [] : MOCK_EDITOR_SERVERS;
  const selectedServer = servers.find((s) => s.id === selectedServerId) ?? servers[0] ?? null;

  return (
    <TemplateViewport ctx={ctx}>
      <div style={{ position: 'relative', flex: 1, display: 'flex', flexDirection: 'column', minHeight: 0 }}>
        <NavigationBarLayout
          center={
            <Typography type="header5A">
              {tab === 'servers' ? '《Minecraft》编辑器服务器' : '《Minecraft》编辑器项目'}
            </Typography>
          }
          right={
            <EditorTopBarActions
              onOpenSettings={() => ctx.onNavigate?.('/settings')}
              onOpenAccount={() => setAccountOpen(true)}
              onOpenQuit={() => setQuitOpen(true)}
            />
          }
          footer={
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', width: '100%' }}>
              <Typography type="captionShort" variant="dimmest">
                ©Mojang AB · Bedrock 1.26.71 Editor Mode
              </Typography>
              <Typography type="captionShort" variant="dimmer">
                按 Y 打开账户抽屉 · 点击退出按钮预览 QuitGameModal
              </Typography>
            </div>
          }
        >
          <div style={{ padding: '1rem 1.6rem 0', flexShrink: 0 }}>
            <NineSliceTabBar
              value={tab}
              onChange={(v) => setTab(v as 'projects' | 'servers')}
              inputMode={ctx.inputMode}
              tabs={[
                { value: 'projects', label: '项目', icon: 'Brush', badgeCount: projects.length || undefined },
                { value: 'servers', label: '服务器', icon: 'World', badgeCount: servers.length || undefined },
              ]}
            />
          </div>

          {tab === 'projects' ? (
            <ScrollView inputMode={ctx.inputMode} style={{ flex: 1 }}>
              <div className="ore-t2-sm-scroll-pad">
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '0.8rem' }}>
                  <div style={{ display: 'flex', gap: '0.8rem', flexWrap: 'wrap' }}>
                    <Button
                      variant="primary"
                      Icon="Plus"
                      onClick={() => {
                        play('random.click');
                        setSnack('正在创建新的编辑器项目...');
                      }}
                    >
                      创建新项目
                    </Button>
                    <Button
                      variant="secondary"
                      Icon="Download"
                      onClick={() => {
                        play('random.click');
                        setSnack('已打开本地 .mcworld / 项目导入选择器');
                      }}
                    >
                      导入
                    </Button>
                  </div>
                  <SquareIconButton
                    icon={layout === 'grid' ? 'List' : 'Grid'}
                    variant="secondary"
                    data-testid="all-worlds-layout-button"
                    onClick={() => {
                      play('random.click');
                      setLayout((prev) => (prev === 'grid' ? 'list' : 'grid'));
                    }}
                  />
                </div>

                {projects.length === 0 ? (
                  <EmptyStateMessage
                    imgSrc={ASSETS.noProjects}
                    title="这里还没有编辑器项目"
                    text="点击“创建新项目”从头开始搭建地形与脚本行为包，或导入已有世界。"
                    buttons={[
                      {
                        label: '创建新项目',
                        role: 'primary',
                        onClick: () => setSnack('正在创建新编辑器项目...'),
                      },
                    ]}
                  />
                ) : layout === 'grid' && !narrow ? (
                  <div className="ore-t2-sm-editor-worlds-grid">
                    {projects.map((p) => (
                      <WorldCard
                        key={p.id}
                        title={p.name}
                        subtitle="Editor 1.26.71"
                        gameMode="编辑器"
                        dateText={p.dateText}
                        sizeText={p.sizeText}
                        imageSrc={p.imageSrc}
                        isExperimental={p.isExperimental}
                        cloudSynced={p.cloudSynced}
                        onWorldClick={() => setSnack(`正在编辑器中打开项目：${p.name}`)}
                        onEdit={() => setSnack(`正在配置项目设置：${p.name}`)}
                      />
                    ))}
                  </div>
                ) : (
                  <div style={{ display: 'flex', flexDirection: 'column', gap: '0.8rem' }}>
                    {projects.map((p) => (
                      <WorldListItem
                        key={p.id}
                        title={p.name}
                        subtitle="Editor 1.26.71"
                        gameMode="编辑器"
                        dateText={p.dateText}
                        sizeText={p.sizeText}
                        imageSrc={p.imageSrc}
                        isExperimental={p.isExperimental}
                        cloudSynced={p.cloudSynced}
                        onWorldClick={() => setSnack(`正在编辑器中打开项目：${p.name}`)}
                        onEdit={() => setSnack(`正在配置项目设置：${p.name}`)}
                      />
                    ))}
                  </div>
                )}
              </div>
            </ScrollView>
          ) : servers.length === 0 ? (
            <div style={{ padding: '2rem' }}>
              <EmptyStateMessage
                imgSrc={ASSETS.noEditorServers}
                title="这里还没有服务器！"
                text="添加要使用的编辑器项目服务器。"
                buttons={[
                  {
                    label: '添加服务器',
                    role: 'primary',
                    onClick: () => ctx.onNavigate?.('/editor-menu/play/servers/add'),
                  },
                ]}
              />
            </div>
          ) : (
            <div className="ore-t2-sm-two-col">
              <div className="ore-t2-sm-left-rail">
                <SideMenu
                  narrow={narrow}
                  adaptToNarrowScreens={false}
                  header={
                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', width: '100%' }}>
                      <Typography type="header6">服务器列表 ({servers.length})</Typography>
                    </div>
                  }
                  footer={
                    <Button
                      variant="primary"
                      Icon="Plus"
                      fullWidth
                      onClick={() => ctx.onNavigate?.('/editor-menu/play/servers/add')}
                    >
                      添加服务器
                    </Button>
                  }
                >
                  <SideMenu.ItemList>
                    {servers.map((srv) => (
                      <SideMenu.ListItem
                        key={srv.id}
                        selected={selectedServer?.id === srv.id}
                        icon={srv.type === 'LAN' ? 'Lan' : 'World'}
                        label={srv.name}
                        subtitle={`${srv.playersOnline}/${srv.capacity} 在线`}
                        onClick={() => setSelectedServerId(srv.id)}
                      />
                    ))}
                  </SideMenu.ItemList>
                </SideMenu>
              </div>

              {selectedServer && (
                <div className="ore-t2-sm-right-main">
                  <OptionPanel>
                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', flexWrap: 'wrap', gap: '1rem' }}>
                      <div>
                        <div style={{ display: 'flex', alignItems: 'center', gap: '0.6rem', flexWrap: 'wrap' }}>
                          <Typography type="header4A">{selectedServer.name}</Typography>
                          <Tag role="informative" bordered>
                            {selectedServer.type === 'LAN' ? '局域网' : '外部服务器'}
                          </Tag>
                        </div>
                        <Spacing size={1} />
                        <Typography type="bodySmall" variant="dimmer">
                          {selectedServer.description}
                        </Typography>
                      </div>
                      <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'flex-end', gap: '0.6rem' }}>
                        <PingIndicator pingStatus={selectedServer.ping} label="延迟良好" />
                        <PlayerCountBadge
                          amountOfPlayersOnline={selectedServer.playersOnline}
                          capacity={selectedServer.capacity}
                        />
                      </div>
                    </div>

                    <Spacing size={3} />
                    <div style={{ display: 'flex', gap: '0.8rem', flexWrap: 'wrap' }}>
                      <Button
                        variant="hero"
                        Icon="Play"
                        data-testid="server-play-button"
                        onClick={() => {
                          play('random.click');
                          setSnack(`正在连接编辑器服务器：${selectedServer.name}...`);
                        }}
                      >
                        加入编辑器服务器
                      </Button>
                      <Button
                        variant="secondary"
                        Icon="Edit"
                        data-testid="edit-server-button"
                        onClick={() =>
                          ctx.onNavigate?.(
                            `/editor-menu/play/servers/${selectedServer.id}/${selectedServer.type}/edit`,
                          )
                        }
                      >
                        编辑服务器
                      </Button>
                      <Button
                        variant="secondary"
                        Icon="Information"
                        data-testid="show-address-button"
                        onClick={() => setAddressModalServer(selectedServer)}
                      >
                        显示地址
                      </Button>
                    </div>
                  </OptionPanel>
                </div>
              )}
            </div>
          )}
        </NavigationBarLayout>

        {/* Persistent Account Drawer (hL) */}
        <Drawer
          isOpen={accountOpen}
          anchor="right"
          onOverlayClick={() => setAccountOpen(false)}
          drawerContent={
            <AccountDrawerInner
              signedIn={signedIn}
              onToggleSignIn={() => setSignedIn((v) => !v)}
              onClose={() => setAccountOpen(false)}
              onOpenShare={() => setShareOpen(true)}
            />
          }
        />

        {/* Show Server Address Modal */}
        <Modal
          contained
          open={addressModalServer !== null}
          onOverlayClick={() => setAddressModalServer(null)}
        >
          <Modal.Header onClose={() => setAddressModalServer(null)}>服务器地址信息</Modal.Header>
          <Modal.Content>
            <Modal.Text>
              地址：{addressModalServer?.address}:{addressModalServer?.port}
            </Modal.Text>
          </Modal.Content>
          <Modal.Buttons>
            <Button variant="primary" onClick={() => setAddressModalServer(null)}>
              关闭
            </Button>
          </Modal.Buttons>
        </Modal>

        {/* Share QR Modal */}
        <Modal contained open={shareOpen} onOverlayClick={() => setShareOpen(false)}>
          <Modal.Header onClose={() => setShareOpen(false)}>分享个人档案</Modal.Header>
          <Modal.Content center>
            <QRCode qrCodeSrc={`qr://editor-profile/${CURRENT_USER.xuid}`} width="13rem" height="13rem" />
            <Typography type="body">{CURRENT_USER.gamertag}</Typography>
          </Modal.Content>
          <Modal.Buttons>
            <Button variant="primary" onClick={() => setShareOpen(false)}>
              关闭
            </Button>
          </Modal.Buttons>
        </Modal>

        {/* Persistent Quit Game Modal (EL) */}
        <Modal contained open={quitOpen} onOverlayClick={() => setQuitOpen(false)}>
          <Modal.Header hideCloseButton>{''}</Modal.Header>
          <Modal.Content center>
            <Modal.Text center>是否要退出《Minecraft》？</Modal.Text>
          </Modal.Content>
          <Modal.Buttons>
            <Button
              variant="primary"
              fullWidth
              onClick={() => {
                setQuitOpen(false);
                setSnack('已触发退出应用命令 (coreApplicationCommandGroup.exit)');
              }}
            >
              确定
            </Button>
            <Spacing size={1} />
            <Button variant="secondary" fullWidth onClick={() => setQuitOpen(false)}>
              取消
            </Button>
          </Modal.Buttons>
        </Modal>

        {snack && <div className="ore-t2-sm-snackbar">{snack}</div>}
      </div>
    </TemplateViewport>
  );
}

/* ==========================================================================
 * 2 & 3. EditorAddServer (editor_menu_servers_add) & EditorEditServer (editor_menu_servers_edit)
 * Shared component ID/CD; switches between Add and Edit modes + Delete Server modal
 * ========================================================================== */

function EditorServerFormScreen({
  ctx,
  mode,
}: {
  readonly ctx: T2TemplateRenderContext;
  readonly mode: 'add' | 'edit';
}): React.ReactElement {
  const { play } = useSound();
  const narrow = isEffectiveNarrow(ctx);

  const [serverType, setServerType] = useState<'external' | 'third-party' | 'realm' | 'LAN'>(() => {
    if (ctx.variant === 'type:third-party') return 'third-party';
    if (ctx.variant === 'type:realm') return 'realm';
    if (ctx.variant === 'type:LAN') return 'LAN';
    return 'external';
  });
  const [name, setName] = useState(mode === 'edit' ? MOCK_EDITOR_SERVERS[0].name : '');
  const [address, setAddress] = useState(mode === 'edit' ? MOCK_EDITOR_SERVERS[0].address : '');
  const [port, setPort] = useState(mode === 'edit' ? MOCK_EDITOR_SERVERS[0].port : '19132');
  const [accountOpen, setAccountOpen] = useState(false);
  const [deleteOpen, setDeleteOpen] = useState(false);
  const [errorMsg, setErrorMsg] = useState<string | null>(
    ctx.mockPreset === 'error' ? '无法连接到该服务器地址，请检查 IP 或端口是否正确。' : null,
  );
  const [snack, setSnack] = useState<string | null>(null);

  const validateAndRun = (actionLabel: string): void => {
    if (!name.trim() || !address.trim()) {
      play('ui.reject');
      setErrorMsg('请填写完整的服务器名称与服务器地址。');
      return;
    }
    play('random.click');
    setErrorMsg(null);
    setSnack(`${actionLabel}：${name} (${address}:${port})`);
  };

  return (
    <TemplateViewport ctx={ctx}>
      <div style={{ position: 'relative', flex: 1, display: 'flex', flexDirection: 'column', minHeight: 0 }}>
        <NavigationBarLayout
          onBackButton={() => ctx.onNavigate?.('/editor-menu/play/servers')}
          center={
            <Typography type="header5A">
              {mode === 'edit' ? '编辑服务器' : '添加新服务器'}
            </Typography>
          }
          right={
            <EditorTopBarActions
              onOpenSettings={() => ctx.onNavigate?.('/settings')}
              onOpenAccount={() => setAccountOpen(true)}
            />
          }
        >
          <ScrollView inputMode={ctx.inputMode} style={{ flex: 1 }}>
            <div className="ore-t2-sm-scroll-pad" style={{ maxWidth: '70rem', margin: '0 auto' }}>
              {errorMsg && (
                <Banner role="destructive" icon="Warning" onClose={() => setErrorMsg(null)}>
                  {errorMsg}
                </Banner>
              )}

              {mode === 'edit' && (
                <Toggles
                  title="服务器连接类型"
                  narrow={narrow}
                  value={serverType}
                  onChange={(v) => setServerType(v as 'external' | 'third-party' | 'realm' | 'LAN')}
                  options={[
                    { value: 'external', label: '外部服务器' },
                    { value: 'third-party', label: '第三方服务器' },
                    { value: 'realm', label: 'Realm' },
                    { value: 'LAN', label: '局域网' },
                  ]}
                />
              )}

              <TextField
                label="服务器名称"
                placeholder="例如：本地测试基岩编辑服"
                value={name}
                onChange={setName}
                clearable
              />

              <TextField
                label="服务器地址"
                placeholder="IP (1.0.0.1) 或 URL (www.example.com)"
                value={address}
                onChange={setAddress}
                clearable
              />

              <TextField
                label="端口"
                description="Bedrock 默认端口为 19132"
                placeholder="19132"
                value={port}
                onChange={setPort}
                isNumber
              />

              <Divider />
              <div style={{ display: 'flex', gap: '0.8rem', flexWrap: 'wrap' }}>
                {mode === 'add' ? (
                  <>
                    <Button
                      variant="hero"
                      Icon="Play"
                      onClick={() => validateAndRun('已添加并启动服务器')}
                    >
                      添加并启动
                    </Button>
                    <Button
                      variant="primary"
                      Icon="Save"
                      onClick={() => validateAndRun('服务器已添加')}
                    >
                      添加服务器
                    </Button>
                  </>
                ) : (
                  <>
                    <Button
                      variant="primary"
                      Icon="Save"
                      onClick={() => validateAndRun('已保存更改')}
                    >
                      保存更改
                    </Button>
                    <Button
                      variant="destructive"
                      Icon="Delete"
                      onClick={() => setDeleteOpen(true)}
                    >
                      删除服务器
                    </Button>
                  </>
                )}
                <Button
                  variant="secondary"
                  onClick={() => ctx.onNavigate?.('/editor-menu/play/servers')}
                >
                  取消
                </Button>
              </div>
            </div>
          </ScrollView>
        </NavigationBarLayout>

        <Drawer
          isOpen={accountOpen}
          anchor="right"
          onOverlayClick={() => setAccountOpen(false)}
          drawerContent={
            <AccountDrawerInner
              signedIn
              onToggleSignIn={() => setAccountOpen(false)}
              onClose={() => setAccountOpen(false)}
              onOpenShare={() => setSnack('已打开个人档案二维码')}
            />
          }
        />

        <Modal contained open={deleteOpen} onOverlayClick={() => setDeleteOpen(false)} role="destructive">
          <Modal.Header role="destructive" onClose={() => setDeleteOpen(false)}>
            删除服务器
          </Modal.Header>
          <Modal.Content>
            <Modal.Text>确定要从编辑器服务器列表中删除“{name || '此服务器'}”吗？</Modal.Text>
          </Modal.Content>
          <Modal.Buttons horizontal>
            <Button
              variant="destructive"
              onClick={() => {
                setDeleteOpen(false);
                setSnack('服务器已删除');
                ctx.onNavigate?.('/editor-menu/play/servers');
              }}
            >
              删除
            </Button>
            <Button variant="secondary" onClick={() => setDeleteOpen(false)}>
              取消
            </Button>
          </Modal.Buttons>
        </Modal>

        {snack && <div className="ore-t2-sm-snackbar">{snack}</div>}
      </div>
    </TemplateViewport>
  );
}

export function EditorAddServerTemplate({
  ctx,
}: {
  readonly ctx: T2TemplateRenderContext;
}): React.ReactElement {
  return <EditorServerFormScreen ctx={ctx} mode="add" />;
}

export function EditorEditServerTemplate({
  ctx,
}: {
  readonly ctx: T2TemplateRenderContext;
}): React.ReactElement {
  return <EditorServerFormScreen ctx={ctx} mode="edit" />;
}

/* ==========================================================================
 * 4. EditorMenuDefaultRedirect (editor_menu_root_default_redirect)
 * Redirect / -> /editor-menu/play (UE defaultRoute)
 * ========================================================================== */

export function EditorMenuDefaultRedirectTemplate({
  ctx,
}: {
  readonly ctx: T2TemplateRenderContext;
}): React.ReactElement {
  return (
    <RedirectTemplateCard
      ctx={ctx}
      sourceRoute="/"
      targetRoute="/editor-menu/play"
      entryHtml="editor-menu.html"
      keepQuery={false}
      zhTitle="编辑器菜单根路径默认重定向"
      explanation="editor-menu.html 入口路由包装器（UE / OD）注入的默认重定向：根路径 / 自动跳转至 /editor-menu/play，随后继续进入 /editor-menu/play/projects。"
    />
  );
}

/* ==========================================================================
 * 5. RedirectEditorMenuPlay (redirect_editor_menu_play)
 * Redirect /editor-menu/play -> /editor-menu/play/projects
 * ========================================================================== */

export function RedirectEditorMenuPlayTemplate({
  ctx,
}: {
  readonly ctx: T2TemplateRenderContext;
}): React.ReactElement {
  return (
    <RedirectTemplateCard
      ctx={ctx}
      sourceRoute="/editor-menu/play"
      targetRoute="/editor-menu/play/projects"
      entryHtml="editor-menu.html"
      keepQuery={false}
      zhTitle="编辑器游玩页默认重定向"
      explanation="editor-menu.html JS 路由重定向节点（OD -> <$>）：当未指定 :tab 参数时，自动重定向至默认的编辑器项目标签页 /editor-menu/play/projects。"
    />
  );
}

/* ==========================================================================
 * 6. GlobalErrorModalEditorMenu (global_error_modal_editor_menu)
 * Global uncaught error boundary fallback modal (cS) over Editor Menu
 * ========================================================================== */

export function GlobalErrorModalEditorMenuTemplate({
  ctx,
}: {
  readonly ctx: T2TemplateRenderContext;
}): React.ReactElement {
  const { play } = useSound();
  const [withAction, setWithAction] = useState(ctx.mockPreset !== 'empty');
  const [dismissed, setDismissed] = useState(false);

  return (
    <TemplateViewport ctx={ctx}>
      <div className="ore-t2-sm-backdrop-scene">
        <div className="ore-t2-sm-redeem-state-strip" style={{ zIndex: 35 }}>
          <Typography type="captionShort" variant="dimmer">
            全局错误边界 (cS)：
          </Typography>
          <button
            type="button"
            className={`ore-t2-sm-chip-btn ${withAction ? 'is-active' : ''}`}
            onClick={() => {
              play('random.click');
              setWithAction(true);
              setDismissed(false);
            }}
          >
            带重试操作
          </button>
          <button
            type="button"
            className={`ore-t2-sm-chip-btn ${!withAction ? 'is-active' : ''}`}
            onClick={() => {
              play('random.click');
              setWithAction(false);
              setDismissed(false);
            }}
          >
            默认回退提示
          </button>
          {dismissed && (
            <button
              type="button"
              className="ore-t2-sm-chip-btn is-active"
              onClick={() => setDismissed(false)}
            >
              重新触发错误弹窗
            </button>
          )}
        </div>

        <div style={{ position: 'relative', flex: 1 }}>
          {!dismissed ? (
            <ErrorModal
              contained
              title="出错了"
              errorMessage={
                withAction
                  ? '加载编辑器项目列表时发生未捕获的运行时异常（Facet 超时）。'
                  : '正在返回上一个界面...'
              }
              actionLabel={withAction ? '重试加载' : undefined}
              onAction={
                withAction
                  ? () => {
                      play('random.click');
                      setDismissed(true);
                    }
                  : undefined
              }
              onDismiss={() => {
                play('random.click');
                setDismissed(true);
              }}
            />
          ) : (
            <div style={{ padding: '2rem' }}>
              <Banner role="primaryTint" icon="Checkmark">
                错误边界弹窗已关闭并返回上一个有效路由。
              </Banner>
            </div>
          )}
        </div>
      </div>
    </TemplateViewport>
  );
}

/* ==========================================================================
 * 7. GlobalModalManagerEditorMenu (global_modal_manager_editor_menu)
 * Global imperative modal stack container (Sd) in editor-menu.html
 * ========================================================================== */

type ManagedModalKind = 'server-address' | 'delete-confirm' | 'sync-progress';

export function GlobalModalManagerEditorMenuTemplate({
  ctx,
}: {
  readonly ctx: T2TemplateRenderContext;
}): React.ReactElement {
  const { play } = useSound();
  const [stack, setStack] = useState<readonly ManagedModalKind[]>(() =>
    ctx.mockPreset === 'empty' ? [] : ['server-address'],
  );

  const pushModal = (kind: ManagedModalKind): void => {
    play('random.click');
    setStack((prev) => [...prev, kind]);
  };

  const popModal = (): void => {
    play('random.click');
    setStack((prev) => prev.slice(0, -1));
  };

  const topModal = stack[stack.length - 1] ?? null;

  return (
    <TemplateViewport ctx={ctx}>
      <div className="ore-t2-sm-backdrop-scene">
        <div className="ore-t2-sm-redeem-state-strip" style={{ zIndex: 35 }}>
          <Typography type="captionShort" variant="dimmer">
            全局模态栈 (Sd · 当前深度 {stack.length})：
          </Typography>
          <button type="button" className="ore-t2-sm-chip-btn" onClick={() => pushModal('server-address')}>
            + 压入地址详情弹窗
          </button>
          <button type="button" className="ore-t2-sm-chip-btn" onClick={() => pushModal('delete-confirm')}>
            + 压入删除确认弹窗
          </button>
          <button type="button" className="ore-t2-sm-chip-btn" onClick={() => pushModal('sync-progress')}>
            + 压入同步进度弹窗
          </button>
          {stack.length > 0 && (
            <button type="button" className="ore-t2-sm-chip-btn is-active" onClick={popModal}>
              弹出栈顶 ({stack.length})
            </button>
          )}
        </div>

        <div style={{ position: 'relative', flex: 1 }}>
          <div className="ore-t2-sm-backdrop-hint">
            <Typography type="header5A">《Minecraft》编辑器菜单后台场景</Typography>
            <Typography type="bodySmall">
              GlobalModalManagerEditorMenu (Sd) 挂载在 UE 根容器内，统一调度命令式模态弹窗栈。
            </Typography>
          </div>

          {topModal === 'server-address' && (
            <Modal contained open onOverlayClick={popModal}>
              <Modal.Header onClose={popModal}>
                服务器地址（栈层 #{stack.length}）
              </Modal.Header>
              <Modal.Content>
                <Modal.Text>地址：127.0.0.1:19132 · 协议版本 786</Modal.Text>
              </Modal.Content>
              <Modal.Buttons horizontal>
                <Button variant="primary" onClick={() => pushModal('sync-progress')}>
                  叠加压入加载框
                </Button>
                <Button variant="secondary" onClick={popModal}>
                  关闭当前层
                </Button>
              </Modal.Buttons>
            </Modal>
          )}

          {topModal === 'delete-confirm' && (
            <Modal contained open onOverlayClick={popModal} role="destructive">
              <Modal.Header role="destructive" onClose={popModal}>
                删除确认（栈层 #{stack.length}）
              </Modal.Header>
              <Modal.Content>
                <Modal.Text>确定要永久移除此外部编辑器服务器配置吗？</Modal.Text>
              </Modal.Content>
              <Modal.Buttons horizontal>
                <Button variant="destructive" onClick={popModal}>
                  确认删除
                </Button>
                <Button variant="secondary" onClick={popModal}>
                  取消
                </Button>
              </Modal.Buttons>
            </Modal>
          )}

          {topModal === 'sync-progress' && (
            <ProgressSpinnerModal
              contained
              title={`正在同步编辑器数据（栈层 #${stack.length}）`}
              status="正在与 Bedrock 编辑器后端握手并同步服务器列表..."
              onCancel={popModal}
            />
          )}
        </div>
      </div>
    </TemplateViewport>
  );
}

/* ==========================================================================
 * 8. EditorMenuAccountDrawer (editor_menu_account_drawer)
 * Persistent right-side Account Drawer (hL) triggered by Y / navbar account button
 * ========================================================================== */

export function EditorMenuAccountDrawerTemplate({
  ctx,
}: {
  readonly ctx: T2TemplateRenderContext;
}): React.ReactElement {
  const { play } = useSound();
  const [isOpen, setIsOpen] = useState(true);
  const [signedIn, setSignedIn] = useState(ctx.mockPreset !== 'empty');
  const [shareOpen, setShareOpen] = useState(false);

  return (
    <TemplateViewport ctx={ctx}>
      <div className="ore-t2-sm-social-drawer-wrap">
        <div className="ore-t2-sm-backdrop-scene" style={{ padding: '1.6rem' }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: '1rem' }}>
            <div>
              <Typography type="header5A">《Minecraft》编辑器项目 · 账户抽屉浮层 (hL)</Typography>
              <Typography type="captionShort" variant="dimmer">
                查询参数触发：?accountDrawerTab=account · 快捷键：Y
              </Typography>
            </div>
            {!isOpen && (
              <Button
                variant="primary"
                Icon="Player"
                onClick={() => {
                  play('ui.drawer_open');
                  setIsOpen(true);
                }}
              >
                重新打开账户抽屉
              </Button>
            )}
          </div>
        </div>

        <Drawer
          isOpen={isOpen}
          anchor="right"
          onOverlayClick={() => setIsOpen(false)}
          drawerContent={
            <AccountDrawerInner
              signedIn={signedIn}
              onToggleSignIn={() => setSignedIn((v) => !v)}
              onClose={() => setIsOpen(false)}
              onOpenShare={() => setShareOpen(true)}
            />
          }
        />

        <Modal contained open={shareOpen} onOverlayClick={() => setShareOpen(false)}>
          <Modal.Header onClose={() => setShareOpen(false)}>分享个人档案</Modal.Header>
          <Modal.Content center>
            <QRCode qrCodeSrc={`qr://editor-account/${CURRENT_USER.xuid}`} width="13rem" height="13rem" />
            <Typography type="body">{CURRENT_USER.gamertag}</Typography>
          </Modal.Content>
          <Modal.Buttons>
            <Button variant="primary" onClick={() => setShareOpen(false)}>
              关闭
            </Button>
          </Modal.Buttons>
        </Modal>
      </div>
    </TemplateViewport>
  );
}

/* ==========================================================================
 * 9. EditorMenuQuitGameModal (editor_menu_quit_game_modal)
 * Persistent quit confirmation modal (EL) inside EditorScreenLayout (PL)
 * ========================================================================== */

export function EditorMenuQuitGameModalTemplate({
  ctx,
}: {
  readonly ctx: T2TemplateRenderContext;
}): React.ReactElement {
  const { play } = useSound();
  const [open, setOpen] = useState(true);
  const [statusMsg, setStatusMsg] = useState<string | null>(null);

  return (
    <TemplateViewport ctx={ctx}>
      <div className="ore-t2-sm-backdrop-scene">
        <div style={{ padding: '1.6rem', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
          <div>
            <Typography type="header5A">《Minecraft》编辑器项目</Typography>
            <Typography type="captionShort" variant="dimmer">
              常驻退出确认弹窗 (EL · EditorPlayScreen.quitGame)
            </Typography>
          </div>
          {!open && (
            <Button variant="primary" onClick={() => setOpen(true)}>
              重新打开退出确认弹窗
            </Button>
          )}
        </div>

        {statusMsg && (
          <div style={{ padding: '0 1.6rem' }}>
            <Banner role="informative" icon="Information">
              {statusMsg}
            </Banner>
          </div>
        )}

        <div style={{ position: 'relative', flex: 1 }}>
          <Modal contained open={open} onOverlayClick={() => setOpen(false)}>
            <Modal.Header hideCloseButton>{''}</Modal.Header>
            <Modal.Content center>
              <Modal.Text center>是否要退出《Minecraft》？</Modal.Text>
            </Modal.Content>
            <Modal.Buttons>
              <Button
                variant="primary"
                fullWidth
                gamepadAlias="quit-game-button"
                onClick={() => {
                  play('random.click');
                  setOpen(false);
                  setStatusMsg('已确认退出：调用 coreApplicationCommandGroup.exit()');
                }}
              >
                确定
              </Button>
              <Spacing size={1} />
              <Button
                variant="secondary"
                fullWidth
                onClick={() => {
                  play('random.click');
                  setOpen(false);
                  setStatusMsg('已取消退出，保留在编辑器主菜单。');
                }}
              >
                取消
              </Button>
            </Modal.Buttons>
          </Modal>
        </div>
      </div>
    </TemplateViewport>
  );
}
