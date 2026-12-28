import React, { useEffect, useState } from 'react';
import {
  Button,
  CheckboxRow,
  Dropdown,
  Grid,
  Icon,
  OptionPanel,
  PlayerAvatar,
  RadioGroup,
  Spacing,
  Switch,
  TextField,
  Typography,
  VanillaScreenLayout,
} from '../../components/menus_core';
import {
  Banner,
  DescriptionList,
  Modal,
  ModalMenu,
  ScrollView,
  SettingsSectionHeader,
  Tag,
} from '../../components/menus_containers';
import type { T2TemplateRenderContext } from '../types';
import {
  HBUI_ASSETS,
  L,
  SystemScreenFrame,
  useSysSound,
  useTransientToast,
} from './shared';

/* ==================== 1. PlayerBannedModal (player_banned_modal) ==================== */

export function PlayerBannedModalScreen({
  ctx,
}: {
  readonly ctx: T2TemplateRenderContext;
}): React.ReactElement {
  const playSound = useSysSound();
  const { message: toastMsg, showToast } = useTransientToast();

  const parseInit = (v?: string): { readonly isXbox: boolean; readonly isPermanent: boolean } => ({
    isXbox: Boolean(v && v.includes('xboxLive')),
    isPermanent: Boolean(v && v.includes('permanent')),
  });

  const [banState, setBanState] = useState(() => parseInit(ctx.variant));

  useEffect(() => {
    if (ctx.variant) setBanState(parseInit(ctx.variant));
  }, [ctx.variant]);

  const effectivePermanent = banState.isXbox || banState.isPermanent;
  const severityZh = effectivePermanent ? '禁止' : '暂停';
  const severityEn = effectivePermanent ? 'permanently banned' : 'temporarily suspended';

  const title = L(ctx, `你已被${severityZh}`, `You have been ${severityEn}`);
  const primaryBody = banState.isXbox
    ? L(
        ctx,
        '你已被禁止使用 Xbox Live 服务。封禁期间，你无法在服务器上玩游戏、加入 Realms、主持或加入多人游戏，或者使用市场。',
        'You have been banned from Xbox Live services. While banned, you cannot play on servers, join Realms, host multiplayer games, or access Marketplace.',
      )
    : L(
        ctx,
        `由于“游戏内恶意挑衅和滥发信息”，你已被${severityZh}玩 Minecraft 多人游戏。你将无法在服务器上游玩、加入 Realms、主持或加入多人游戏，或者使用市场。`,
        `You have been ${severityEn} from Minecraft multiplayer for "In-game trolling and spam". You cannot play on servers, join Realms, or use Marketplace.`,
      );

  const secondaryBody = banState.isXbox
    ? L(
        ctx,
        '点击下方的“了解更多”查看 Xbox 强制执行信息，以及当你认为封禁有误时该如何提交案例审核请求。',
        'Select "Learn More" below to review Xbox Enforcement details and how to submit a case review.',
      )
    : L(
        ctx,
        `点击下方的“了解更多”查看社群规则以及当您认为自己遇到${severityZh}错误时该如何提交案例审核请求。`,
        'Select "Learn More" below to view Community Standards and submit a case review appeal.',
      );

  const timeRemaining = effectivePermanent
    ? L(ctx, '该封禁是永久性的。', 'This ban is permanent.')
    : L(ctx, '您的冻结还剩 7 天。', 'Your suspension has 7 days remaining.');

  return (
    <SystemScreenFrame ctx={ctx}>
      <div
        className="ore-sys-centered-overlay-stage"
        style={{ backgroundImage: `url("${HBUI_ASSETS.backgroundMain}")` }}
      >
        <div className="ore-sys-centered-overlay-scrim" />

        <div className="ore-sys-variant-strip">
          {(
            [
              {
                label: L(ctx, 'Minecraft · 临时封禁 (7天)', 'Minecraft · Temporary'),
                isXbox: false,
                isPermanent: false,
              },
              {
                label: L(ctx, 'Minecraft · 永久封禁', 'Minecraft · Permanent'),
                isXbox: false,
                isPermanent: true,
              },
              {
                label: L(ctx, 'Xbox Live · 永久封禁', 'Xbox Live · Permanent'),
                isXbox: true,
                isPermanent: true,
              },
            ] as const
          ).map((opt) => {
            const active = banState.isXbox === opt.isXbox && banState.isPermanent === opt.isPermanent;
            return (
              <button
                key={opt.label}
                type="button"
                className={['ore-sys-chip-btn', active ? 'is-active' : ''].filter(Boolean).join(' ')}
                onClick={() => {
                  playSound('random.click');
                  setBanState({ isXbox: opt.isXbox, isPermanent: opt.isPermanent });
                }}
              >
                {opt.label}
              </button>
            );
          })}
        </div>

        <div style={{ position: 'relative', zIndex: 2, width: '100%', maxWidth: '52rem' }}>
          <Modal contained overlay={false} role="destructive">
            <Modal.Header
              role="destructive"
              onClose={() => ctx.onNavigate?.('/play/all')}
            >
              {title}
            </Modal.Header>
            <Modal.Content>
              <div style={{ display: 'flex', flexDirection: 'column', gap: '1.2rem' }}>
                <span data-testid="player-banned-primary-body">
                  <Typography type="captionLong">{primaryBody}</Typography>
                </span>
                <span data-testid="player-banned-secondary-body">
                  <Typography type="captionLong" variant="dimmer">
                    {secondaryBody}
                  </Typography>
                </span>
                <span data-testid="player-banned-time-remaining">
                  <Tag role="destructiveTint" bordered>
                    {timeRemaining}
                  </Tag>
                </span>
              </div>
            </Modal.Content>
            <Modal.Buttons horizontal>
              <Button
                variant="primary"
                Icon="ExternalLink"
                data-testid="player-banned-learn-more"
                onClick={() => {
                  playSound('random.click');
                  showToast(
                    banState.isXbox
                      ? L(ctx, '已打开 Xbox Enforcement 申诉页面', 'Opened Xbox Enforcement portal')
                      : L(ctx, '已打开 Minecraft 社区准则页面', 'Opened Minecraft Community Standards'),
                  );
                }}
              >
                {L(ctx, '了解更多', 'Learn More')}
              </Button>
              <Button variant="secondary" onClick={() => ctx.onNavigate?.('/play/all')}>
                {L(ctx, '关闭', 'Close')}
              </Button>
            </Modal.Buttons>
          </Modal>
        </div>

        {toastMsg && <div className="ore-sys-toast-banner">{toastMsg}</div>}
      </div>
    </SystemScreenFrame>
  );
}

/* ==================== 2. PlayerReport (player_report) ==================== */

const SAMPLE_REPORT_MESSAGES = [
  { id: 'm1', sender: 'GrieferX99', time: '14:21', textZh: '把你家箱子全拆了哈哈', textEn: 'Griefed all your chests lol' },
  { id: 'm2', sender: 'GrieferX99', time: '14:22', textZh: '快点加这个可疑网站领取免费矿币', textEn: 'Click this shady link for free coins' },
  { id: 'm3', sender: 'GrieferX99', time: '14:23', textZh: '别挡我路，否则一直追着你打', textEn: 'Get out of my way or I will spawn camp you' },
];

export function PlayerReportScreen({
  ctx,
}: {
  readonly ctx: T2TemplateRenderContext;
}): React.ReactElement {
  const playSound = useSysSound();
  const { message: toastMsg, showToast } = useTransientToast();

  const [sourceMode, setSourceMode] = useState<'service' | 'legacy'>(
    ctx.variant?.includes('legacy') ? 'legacy' : 'service',
  );
  const [area, setArea] = useState('chat');
  const [reason, setReason] = useState('bullying');
  const [selectedMsgs, setSelectedMsgs] = useState<string[]>(['m1']);
  const [comment, setComment] = useState('');
  const [mutePlayer, setMutePlayer] = useState(true);
  const [attested, setAttested] = useState(false);
  const [submittedModal, setSubmittedModal] = useState(false);

  useEffect(() => {
    if (ctx.variant?.includes('legacy')) setSourceMode('legacy');
    else if (ctx.variant?.includes('service')) setSourceMode('service');
  }, [ctx.variant]);

  const reasonOptions =
    sourceMode === 'service'
      ? [
          { value: 'bullying', label: L(ctx, '骚扰或欺凌', 'Harassment or Bullying') },
          { value: 'hateSpeech', label: L(ctx, '仇恨言论', 'Hate Speech') },
          { value: 'cheating', label: L(ctx, '作弊或漏洞利用', 'Cheating or Exploits') },
          { value: 'imminentHarm', label: L(ctx, '伤害他人的威胁', 'Threats of Real-Life Harm') },
          { value: 'impersonation', label: L(ctx, '冒充官方或他人', 'Impersonation') },
          { value: 'spam', label: L(ctx, '垃圾广告或诈骗链接', 'Spam or Scam Links') },
        ]
      : [
          { value: 'bullying', label: L(ctx, '不当行为（传统分类）', 'Unsporting Behavior (Legacy)') },
          { value: 'cheating', label: L(ctx, '游戏内作弊', 'In-Game Cheating') },
          { value: 'hateSpeech', label: L(ctx, '粗俗或冒犯性语言', 'Profanity or Abusive Chat') },
        ];

  const toggleMsg = (id: string): void => {
    setSelectedMsgs((prev) =>
      prev.includes(id) ? prev.filter((x) => x !== id) : prev.length < 5 ? [...prev, id] : prev,
    );
  };

  return (
    <SystemScreenFrame ctx={ctx}>
      <VanillaScreenLayout
        title={L(ctx, '举报玩家', 'Report Player')}
        onBack={() => ctx.onNavigate?.('/play/all')}
        footer={
          <div style={{ display: 'flex', justifyContent: 'flex-end', gap: '1rem', padding: '1rem 2rem', backgroundColor: '#242425', borderTop: '0.2rem solid #1e1e1f' }}>
            <Button variant="secondary" onClick={() => ctx.onNavigate?.('/play/all')}>
              {L(ctx, '取消', 'Cancel')}
            </Button>
            <Button
              variant="primary"
              disabled={!attested}
              onClick={() => {
                playSound('random.click');
                setSubmittedModal(true);
              }}
            >
              {L(ctx, '提交举报', 'Submit Report')}
            </Button>
          </div>
        }
      >
        <ScrollView
          inputMode={ctx.inputMode}
          alwaysShowScrollbar={ctx.inputMode !== 'touch'}
          style={{ flex: 1, minHeight: 0 }}
        >
          <div className={['ore-sys-settings-pane', ctx.narrow ? 'is-narrow' : ''].filter(Boolean).join(' ')}>
            {/* Source Variant Toggle */}
            <div className="ore-sys-variant-strip" style={{ justifyContent: 'flex-start', marginBottom: 0 }}>
              <button
                type="button"
                className={['ore-sys-chip-btn', sourceMode === 'service' ? 'is-active' : ''].filter(Boolean).join(' ')}
                onClick={() => setSourceMode('service')}
              >
                {L(ctx, '服务驱动举报原因 (Service)', 'Service-Driven Reasons')}
              </button>
              <button
                type="button"
                className={['ore-sys-chip-btn', sourceMode === 'legacy' ? 'is-active' : ''].filter(Boolean).join(' ')}
                onClick={() => setSourceMode('legacy')}
              >
                {L(ctx, '旧版回退原因 (Legacy)', 'Legacy Reasons')}
              </button>
            </div>

            {/* Target Player Card */}
            <OptionPanel>
              <div style={{ display: 'flex', alignItems: 'center', gap: '1.2rem' }}>
                <PlayerAvatar src={HBUI_ASSETS.alexThumb} variant="large" status="in_game" />
                <div style={{ flex: 1 }}>
                  <Typography type="header5A">GrieferX99</Typography>
                  <Typography type="captionShort" variant="dimmer">
                    {L(ctx, '当前位于：主世界生存联机服', 'Currently in: Overworld Survival Server')}
                  </Typography>
                </div>
                <Tag role="noticeTint" bordered>
                  {L(ctx, '安全举报', 'Safety Report')}
                </Tag>
              </div>
            </OptionPanel>

            <Banner role="notice" icon="Warning">
              <Banner.Text>
                {L(
                  ctx,
                  '确定要举报 GrieferX99 吗？提交虚假举报会违反我们的社区标准。',
                  'Are you sure you want to report GrieferX99? False reporting violates Community Standards.',
                )}
              </Banner.Text>
            </Banner>

            <Dropdown
              title={L(ctx, '您在哪里观察到了不好的行为？', 'Where did you observe the bad behavior?')}
              description={L(ctx, '请告知我们事件发生的地方。这能帮我们研究您的案例。', 'Let us know where the incident happened.')}
              value={area}
              onChange={setArea}
              options={[
                { value: 'chat', label: L(ctx, '聊天消息', 'Chat Messages') },
                { value: 'party', label: L(ctx, '队伍聊天', 'Party Chat') },
                { value: 'ingame', label: L(ctx, '游戏内构建或玩法', 'In-Game Build / Gameplay') },
                { value: 'skin', label: L(ctx, '玩家皮肤', 'Player Skin') },
                { value: 'gallery', label: L(ctx, '库截图', 'Gallery Screenshot') },
              ]}
            />

            <RadioGroup
              title={L(ctx, '举报原因', 'Reason for Reporting')}
              value={reason}
              onChange={setReason}
              options={reasonOptions}
            />

            {(area === 'chat' || area === 'party') && (
              <>
                <SettingsSectionHeader
                  title={L(ctx, '举报聊天消息', 'Report Chat Messages')}
                  description={L(
                    ctx,
                    `选择要随举报一同附带的聊天记录（已选 ${selectedMsgs.length}/5 条）。`,
                    `Select chat messages to attach (${selectedMsgs.length}/5 selected).`,
                  )}
                />
                {SAMPLE_REPORT_MESSAGES.map((m) => (
                  <CheckboxRow
                    key={m.id}
                    small
                    value={selectedMsgs.includes(m.id)}
                    onChange={() => toggleMsg(m.id)}
                    title={`${m.sender} (${m.time}): ${L(ctx, m.textZh, m.textEn)}`}
                  />
                ))}
              </>
            )}

            <TextField
              label={L(ctx, '评论（可选）', 'Comment (Optional)')}
              description={L(
                ctx,
                '您即将举报此人。请添加评论，描述所发生的情况。',
                'Add optional details describing what happened.',
              )}
              placeholder={L(ctx, '告诉我们更多详情', 'Tell us more details...')}
              rows={3}
              maxLength={300}
              value={comment}
              onChange={setComment}
            />

            <Switch
              title={L(ctx, '静音玩家', 'Mute Player')}
              description={L(
                ctx,
                '你将无法看到被静音的玩家发送的消息。可稍后在社交抽屉或个人资料中取消静音。',
                'You will no longer see chat messages from this player.',
              )}
              value={mutePlayer}
              onChange={setMutePlayer}
              data-testid="mute-player-toggle"
            />

            <CheckboxRow
              value={attested}
              onChange={setAttested}
              title={L(ctx, '据我所知，这些信息是准确和完整的。', 'To the best of my knowledge, this information is accurate and complete.')}
            />
          </div>
        </ScrollView>

        <Modal contained open={submittedModal} onOverlayClick={() => setSubmittedModal(false)}>
          <Modal.Header onClose={() => setSubmittedModal(false)}>
            {L(ctx, '已收到您的举报', 'Report Received')}
          </Modal.Header>
          <Modal.Content center>
            <Icon name="Checkmark" width="3.2rem" height="3.2rem" color="#6cc349" />
            <Modal.Text center>
              {L(
                ctx,
                `感谢帮助维护 Minecraft 社区安全。我们已记录针对 GrieferX99 的举报${mutePlayer ? '，并已为你静音该玩家' : ''}。`,
                `Thank you for keeping Minecraft safe. Your report for GrieferX99 has been submitted${mutePlayer ? ' and the player has been muted' : ''}.`,
              )}
            </Modal.Text>
          </Modal.Content>
          <Modal.Buttons>
            <Button
              variant="primary"
              fullWidth
              onClick={() => {
                setSubmittedModal(false);
                showToast(L(ctx, '举报编号 #SAF-2026-8841 已提交', 'Report #SAF-2026-8841 submitted'));
              }}
            >
              {L(ctx, '完成', 'Done')}
            </Button>
          </Modal.Buttons>
        </Modal>

        {toastMsg && <div className="ore-sys-toast-banner">{toastMsg}</div>}
      </VanillaScreenLayout>
    </SystemScreenFrame>
  );
}

/* ==================== 3. Disconnected (disconnected) ==================== */

type DisconnectedVariant = 'Standard' | 'Server' | 'ClientMismatch';

export function DisconnectedScreen({
  ctx,
}: {
  readonly ctx: T2TemplateRenderContext;
}): React.ReactElement {
  const playSound = useSysSound();
  const { message: toastMsg, showToast } = useTransientToast();

  const resolveVariant = (v?: string): DisconnectedVariant => {
    if (v === 'Server' || v === 'ClientMismatch' || v === 'Standard') return v;
    return 'Standard';
  };

  const [variant, setVariant] = useState<DisconnectedVariant>(() => resolveVariant(ctx.variant));

  useEffect(() => {
    if (ctx.variant) setVariant(resolveVariant(ctx.variant));
  }, [ctx.variant]);

  return (
    <SystemScreenFrame ctx={ctx}>
      <div
        className="ore-sys-centered-overlay-stage"
        style={{ backgroundImage: `url("${HBUI_ASSETS.backgroundMain}")` }}
      >
        <div className="ore-sys-centered-overlay-scrim" />

        <div className="ore-sys-variant-strip">
          {(
            [
              ['Standard', L(ctx, '标准断线 (Standard)', 'Standard')],
              ['Server', L(ctx, '服务器断开 (Server)', 'Server')],
              ['ClientMismatch', L(ctx, '客户端版本不匹配 (ClientMismatch)', 'ClientMismatch')],
            ] as const
          ).map(([id, label]) => (
            <button
              key={id}
              type="button"
              className={['ore-sys-chip-btn', variant === id ? 'is-active' : ''].filter(Boolean).join(' ')}
              onClick={() => {
                playSound('random.click');
                setVariant(id);
              }}
            >
              {label}
            </button>
          ))}
        </div>

        <div className="ore-sys-disconnect-card">
          {variant === 'Standard' && (
            <>
              <Typography type="header3">
                {L(ctx, '已与世界断开连接', 'Disconnected from World')}
              </Typography>
              <div data-testid="standard-error-image-test-id">
                <img
                  src={HBUI_ASSETS.connectionError}
                  alt=""
                  style={{ width: '16rem', height: '11rem', objectFit: 'contain', imageRendering: 'pixelated' }}
                />
              </div>
              <Typography type="body">
                {L(ctx, '无法连接到世界。请检查你的网络连接状态后重试。', 'Unable to connect to world. Please check your internet connection.')}
              </Typography>
              <Typography type="captionShort" variant="dimmer">
                {L(ctx, '有关更多信息，请在 help.Minecraft.net 上搜索 "Drowned"。', 'For more information, search "Drowned" on help.Minecraft.net.')}
              </Typography>
              <div style={{ display: 'flex', flexWrap: 'wrap', gap: '1rem', justifyContent: 'center', marginTop: '0.6rem' }}>
                <Button
                  variant="primary"
                  onClick={() =>
                    showToast(L(ctx, '正在尝试重新连接到主机...', 'Attempting to reconnect...'))
                  }
                >
                  {L(ctx, '重新连接', 'Try Reconnect')}
                </Button>
                <Button
                  variant="secondary"
                  onClick={() => ctx.onNavigate?.('/disconnected/details')}
                >
                  {L(ctx, '显示详情', 'Show Details')}
                </Button>
                <Button variant="secondary" onClick={() => ctx.onNavigate?.('/play/all')}>
                  {L(ctx, '返回菜单', 'Back to Menu')}
                </Button>
              </div>
            </>
          )}

          {variant === 'Server' && (
            <>
              <Typography type="header3">
                {L(ctx, '与 Hive Games 断开连接', 'Disconnected from Hive Games')}
              </Typography>
              <Tag role="informative" bordered>
                {L(ctx, '来自服务器的消息', 'Message from Server')}
              </Tag>
              <div className="ore-sys-server-msg-box">
                {L(
                  ctx,
                  '§e服务器维护通知§r\n\nHive Games 亚太区节点正在进行 1.26.71 例行更新，预计 5 分钟后恢复。\n\n错误代码: HIVE-MAINT-042\n状态页: status.playhive.com',
                  'Server Maintenance Notice\n\nHive Games Asia-Pacific cluster is updating for Bedrock 1.26.71. Expected back online in 5 minutes.\n\nRef: HIVE-MAINT-042',
                )}
              </div>
              <div style={{ display: 'flex', flexWrap: 'wrap', gap: '1rem', justifyContent: 'center' }}>
                <Button
                  variant="secondary"
                  onClick={() => ctx.onNavigate?.('/disconnected/details')}
                >
                  {L(ctx, '显示详情', 'Show Details')}
                </Button>
                <Button variant="primary" onClick={() => ctx.onNavigate?.('/play/servers')}>
                  {L(ctx, '返回菜单', 'Back to Menu')}
                </Button>
              </div>
            </>
          )}

          {variant === 'ClientMismatch' && (
            <>
              <Typography type="header3">
                {L(ctx, '游戏需要更新', 'Game Update Required')}
              </Typography>
              <div data-testid="client-mismatch-error-image-test-id">
                <img
                  src={HBUI_ASSETS.clientMismatch}
                  alt=""
                  style={{ width: '16rem', height: '11rem', objectFit: 'contain', imageRendering: 'pixelated' }}
                />
              </div>
              <Typography type="body">
                {L(
                  ctx,
                  '你需要将游戏更新到最新版本才能访问此世界。（当前：1.26.71，服务器要求：1.26.80）',
                  'You need to update Minecraft to the latest version to join this world. (Client: 1.26.71, Server: 1.26.80)',
                )}
              </Typography>
              <div style={{ display: 'flex', flexWrap: 'wrap', gap: '1rem', justifyContent: 'center' }}>
                <Button
                  variant="primary"
                  Icon="Download"
                  onClick={() =>
                    showToast(L(ctx, '正在打开 Microsoft Store 检查更新...', 'Launching store for client update...'))
                  }
                >
                  {L(ctx, '更新', 'Update')}
                </Button>
                <Button variant="secondary" onClick={() => ctx.onNavigate?.('/play/all')}>
                  {L(ctx, '返回', 'Go Back')}
                </Button>
              </div>
            </>
          )}
        </div>

        {toastMsg && <div className="ore-sys-toast-banner">{toastMsg}</div>}
      </div>
    </SystemScreenFrame>
  );
}

/* ==================== 4. DisconnectedDetails (disconnected_details) ==================== */

export function DisconnectedDetailsScreen({
  ctx,
}: {
  readonly ctx: T2TemplateRenderContext;
}): React.ReactElement {
  const playSound = useSysSound();
  const { message: toastMsg, showToast } = useTransientToast();

  return (
    <SystemScreenFrame ctx={ctx}>
      <VanillaScreenLayout
        title={L(ctx, '错误详情', 'Error Details')}
        onBack={() => ctx.onNavigate?.('/disconnected')}
        navbarRight={
          <Button
            variant="secondary"
            Icon="Duplicate"
            isElevated={false}
            onClick={() => {
              playSound('random.click');
              showToast(L(ctx, '已复制诊断信息到剪贴板', 'Copied diagnostics to clipboard'));
            }}
          >
            {L(ctx, '复制详情', 'Copy')}
          </Button>
        }
      >
        <ScrollView
          inputMode={ctx.inputMode}
          alwaysShowScrollbar={ctx.inputMode !== 'touch'}
          style={{ flex: 1, minHeight: 0 }}
        >
          <div style={{ padding: ctx.narrow ? '1.2rem' : '2rem', maxWidth: '104rem', margin: '0 auto' }}>
            <Grid narrow={ctx.narrow}>
              <Grid.Row>
                <Grid.Column wideSize={5} narrowSize={8}>
                  <OptionPanel role="neutral80">
                    <Tag role="informative" bordered>
                      {L(ctx, '发件人：Hive Games', 'From: Hive Games')}
                    </Tag>
                    <Spacing size={3} />
                    <div className="ore-sys-codeword-box">Drowned</div>
                    <Spacing size={2} />
                    <Typography type="captionLong" variant="dimmer">
                      {L(
                        ctx,
                        '使用上方的密码搜索 help.Minecraft.net，以获取更多信息。',
                        'Search help.Minecraft.net using the codeword above for troubleshooting steps.',
                      )}
                    </Typography>
                    <Spacing size={2} />
                    <Typography type="captionShort" variant="dimmest">
                      {L(
                        ctx,
                        '如需进一步帮助，请提交支持凭证，并附上这些详细信息的截图。',
                        'For further assistance, submit a support ticket with a screenshot of these details.',
                      )}
                    </Typography>
                  </OptionPanel>
                </Grid.Column>

                <Grid.Column wideSize={7} narrowSize={8}>
                  <DescriptionList>
                    <DescriptionList.Pair
                      icon="Warning"
                      label={L(ctx, '错误代号', 'Error Codeword')}
                      value="Drowned (NET_ERR_TIMED_OUT)"
                    />
                    <DescriptionList.Pair
                      icon="Lan"
                      label={L(ctx, '目标服务器', 'Server Endpoint')}
                      value="sg.hivebedrock.network:19132"
                    />
                    <DescriptionList.Pair
                      icon="Information"
                      label={L(ctx, '客户端版本', 'Client Build')}
                      value="Bedrock 1.26.71 (Protocol 800)"
                    />
                    <DescriptionList.Pair
                      icon="Time"
                      label={L(ctx, '发生时间 (UTC)', 'Timestamp (UTC)')}
                      value="2026-12-27 06:00:37Z"
                    />
                    <DescriptionList.Pair
                      icon="DocsPage"
                      label={L(ctx, '会话追踪 ID', 'Correlation ID')}
                      value="4f9c2a11-7d61-43b1-a259-5837a948bf20"
                    />
                  </DescriptionList>
                </Grid.Column>
              </Grid.Row>
            </Grid>
          </div>
        </ScrollView>
        {toastMsg && <div className="ore-sys-toast-banner">{toastMsg}</div>}
      </VanillaScreenLayout>
    </SystemScreenFrame>
  );
}

/* ==================== 5. GlobalExperienceJoinErrorModal ==================== */

const JOIN_ERROR_CATALOG = [
  {
    id: 'ExperienceClientVersionMismatchError',
    titleZh: '更新 Minecraft',
    titleEn: 'Update Minecraft',
    msgZh: '你的 Minecraft 版本与服务器版本不匹配。',
    msgEn: 'Your Minecraft version does not match the server version.',
  },
  {
    id: 'ExperienceDestinationUnavailableError',
    titleZh: '世界不可用',
    titleEn: 'World Unavailable',
    msgZh: '你要加入的世界当前不可用。请稍后再试。',
    msgEn: 'The world you are trying to join is currently unavailable.',
  },
  {
    id: 'ExperiencePartyInvalidError',
    titleZh: '无法与你的队伍一起加入',
    titleEn: 'Cannot Join With Your Party',
    msgZh: '你的队伍无法加入该服务器。请退出队伍后重试。',
    msgEn: 'Your party cannot join this server. Leave your party and try again.',
  },
  {
    id: 'NoInternetError',
    titleZh: '无法访问互联网',
    titleEn: 'No Internet Access',
    msgZh: '当前未连接至互联网。请重新连接以在服务器上游玩。',
    msgEn: 'You are not connected to the internet. Reconnect to play on servers.',
  },
  {
    id: 'ThirdPartyBadIPError',
    titleZh: '服务器地址错误',
    titleEn: 'Invalid Server Address',
    msgZh: '服务器地址的格式不正确。请确保输入正确，然后重试。',
    msgEn: 'The server address format is invalid. Check the address and try again.',
  },
] as const;

export function GlobalExperienceJoinErrorModalScreen({
  ctx,
}: {
  readonly ctx: T2TemplateRenderContext;
}): React.ReactElement {
  const playSound = useSysSound();
  const [selectedErrId, setSelectedErrId] = useState<string>(JOIN_ERROR_CATALOG[0].id);
  const current =
    JOIN_ERROR_CATALOG.find((e) => e.id === selectedErrId) ?? JOIN_ERROR_CATALOG[0];

  return (
    <SystemScreenFrame ctx={ctx}>
      <div
        className="ore-sys-centered-overlay-stage"
        style={{ backgroundImage: `url("${HBUI_ASSETS.realmsSplash}")` }}
      >
        <div className="ore-sys-centered-overlay-scrim" />

        <div className="ore-sys-variant-strip">
          {JOIN_ERROR_CATALOG.map((err) => (
            <button
              key={err.id}
              type="button"
              className={['ore-sys-chip-btn', selectedErrId === err.id ? 'is-active' : '']
                .filter(Boolean)
                .join(' ')}
              onClick={() => {
                playSound('ui.reject');
                setSelectedErrId(err.id);
              }}
            >
              {L(ctx, err.titleZh, err.titleEn)}
            </button>
          ))}
        </div>

        <div style={{ position: 'relative', zIndex: 2, width: '100%', maxWidth: '48rem' }}>
          <Modal contained overlay={false} role="destructive">
            <Modal.Header role="destructive" onClose={() => ctx.onNavigate?.('/play/servers')}>
              {L(ctx, current.titleZh, current.titleEn)}
            </Modal.Header>
            <Modal.Content center>
              <Icon name="Warning" width="3.2rem" height="3.2rem" color="#ff8080" />
              <Modal.Text center>{L(ctx, current.msgZh, current.msgEn)}</Modal.Text>
              <Typography type="captionShort" variant="dimmest">
                {current.id}
              </Typography>
            </Modal.Content>
            <Modal.Buttons>
              <Button variant="primary" fullWidth onClick={() => ctx.onNavigate?.('/play/servers')}>
                {L(ctx, '关闭', 'Close')}
              </Button>
            </Modal.Buttons>
          </Modal>
        </div>
      </div>
    </SystemScreenFrame>
  );
}

/* ==================== 6. GlobalErrorModalIndex (global_error_modal_index) ==================== */

export function GlobalErrorModalIndexScreen({
  ctx,
}: {
  readonly ctx: T2TemplateRenderContext;
}): React.ReactElement {
  const playSound = useSysSound();
  const [goingBack, setGoingBack] = useState(false);

  return (
    <SystemScreenFrame ctx={ctx}>
      <div
        className="ore-sys-centered-overlay-stage"
        style={{ backgroundImage: `url("${HBUI_ASSETS.backgroundMain}")` }}
      >
        <div className="ore-sys-centered-overlay-scrim" />
        <div style={{ position: 'relative', zIndex: 2, width: '100%', maxWidth: '50rem' }}>
          <Modal contained overlay={false} role="destructive">
            <Modal.Header role="destructive" hideCloseButton={goingBack} onClose={() => ctx.onNavigate?.('/play/all')}>
              {L(ctx, '出错了', 'Something Went Wrong')}
            </Modal.Header>
            <Modal.Content center>
              <img
                src={HBUI_ASSETS.genericError}
                alt=""
                style={{ width: '9.6rem', height: '7.2rem', objectFit: 'contain', imageRendering: 'pixelated' }}
              />
              <Modal.Text center>
                {goingBack
                  ? L(ctx, '正在返回上一个界面...', 'Going back to the previous screen...')
                  : L(
                      ctx,
                      '全局错误边界捕获到未处理的界面渲染异常，点击下方按钮安全返回上一个路由。',
                      'Global ErrorBoundary caught an unexpected UI exception. Return safely to the previous screen.',
                    )}
              </Modal.Text>
              <pre className="ore-sys-pre-license" style={{ width: '100%', maxHeight: '10rem' }}>
                {`ErrorBoundary (index.js Dy -> Li -> JS)\nFacetBindingError: Target facet 'vanilla.settings' not initialized\n  at OreUIScreenHost (/hbui/index.html)`}
              </pre>
            </Modal.Content>
            <Modal.Buttons>
              <Button
                variant="primary"
                fullWidth
                disabled={goingBack}
                onClick={() => {
                  playSound('random.click');
                  setGoingBack(true);
                  window.setTimeout(() => {
                    setGoingBack(false);
                    ctx.onNavigate?.('/oreui-settings/general');
                  }, 700);
                }}
              >
                {goingBack ? L(ctx, '正在返回上一个界面...', 'Going Back...') : L(ctx, '返回', 'Go Back')}
              </Button>
            </Modal.Buttons>
          </Modal>
        </div>
      </div>
    </SystemScreenFrame>
  );
}

/* ==================== 7. TextChatOptions (text_chat_options) ==================== */

export function TextChatOptionsScreen({
  ctx,
}: {
  readonly ctx: T2TemplateRenderContext;
}): React.ReactElement {
  const playSound = useSysSound();
  const { message: toastMsg, showToast } = useTransientToast();
  const [channel, setChannel] = useState<'game' | 'party'>('game');
  const [selectedAction, setSelectedAction] = useState<string>(
    ctx.variant === 'MuteOrReportPlayers' ? 'MuteOrReportPlayers' : 'CopyOrReportMessages',
  );

  useEffect(() => {
    if (ctx.variant === 'CopyOrReportMessages' || ctx.variant === 'MuteOrReportPlayers') {
      setSelectedAction(ctx.variant);
    }
  }, [ctx.variant]);

  const menuItems = [
    {
      id: 'CopyOrReportMessages',
      label: L(ctx, '复制或举报消息', 'Copy or Report Messages'),
      description: L(
        ctx,
        '在当前频道中选择最多 5 条聊天消息进行复制或安全举报。',
        'Select up to 5 messages in this channel to copy or report.',
      ),
      badge: channel === 'party' ? L(ctx, '队伍', 'Party') : L(ctx, '聊天', 'Game'),
    },
    {
      id: 'MuteOrReportPlayers',
      label: L(ctx, '屏蔽或举报玩家', 'Mute or Report Players'),
      description: L(
        ctx,
        '静音骚扰玩家的消息，或跳转至完整安全举报表单。',
        'Mute disruptive players or submit a safety report.',
      ),
    },
  ];

  return (
    <SystemScreenFrame ctx={ctx}>
      <div
        className="ore-sys-centered-overlay-stage"
        style={{ backgroundImage: `url("${HBUI_ASSETS.worldFancy}")` }}
      >
        <div className="ore-sys-centered-overlay-scrim" />

        <div className="ore-sys-variant-strip">
          <button
            type="button"
            className={['ore-sys-chip-btn', channel === 'game' ? 'is-active' : ''].filter(Boolean).join(' ')}
            onClick={() => {
              playSound('random.click');
              setChannel('game');
            }}
          >
            {L(ctx, '频道：游戏聊天 (?chatChannel=game)', 'Channel: Game Chat')}
          </button>
          <button
            type="button"
            className={['ore-sys-chip-btn', channel === 'party' ? 'is-active' : ''].filter(Boolean).join(' ')}
            onClick={() => {
              playSound('random.click');
              setChannel('party');
            }}
          >
            {L(ctx, '频道：队伍聊天 (?chatChannel=party)', 'Channel: Party Chat')}
          </button>
        </div>

        <div style={{ position: 'relative', zIndex: 2, width: '100%', maxWidth: '46rem' }}>
          <ModalMenu
            contained
            title={L(ctx, '聊天选项', 'Chat Options')}
            items={menuItems}
            selectedId={selectedAction}
            inputMode={ctx.inputMode}
            onClose={() => ctx.onNavigate?.('/play/all')}
            onItemSelect={(item) => {
              setSelectedAction(item.id);
              showToast(L(ctx, `已选择：${item.label}`, `Selected: ${item.label}`));
              if (item.id === 'MuteOrReportPlayers') {
                ctx.onNavigate?.('/player-report');
              }
            }}
          />
        </div>

        {toastMsg && <div className="ore-sys-toast-banner">{toastMsg}</div>}
      </div>
    </SystemScreenFrame>
  );
}
