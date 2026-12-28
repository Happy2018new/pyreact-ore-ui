import React, { useEffect, useMemo, useState } from 'react';
import {
  AnimatedGifImage,
  Button,
  Icon,
  OptionPanel,
  PlayerAvatar,
  Spacing,
  Switch,
  Typography,
} from '../../components/menus_core';
import {
  Banner,
  Bubble,
  InputLegend,
  LoadingSpinner,
  Modal,
  ProgressBar,
  ScrollView,
  SpecializedModals,
  Tag,
  TexturePreloader,
  type TexturePreloaderProgress,
} from '../../components/menus_containers';
import type { T2TemplateRenderContext } from '../types';
import {
  HBUI_ASSETS,
  L,
  SystemScreenFrame,
  useSysSound,
  useTransientToast,
} from './shared';

/* ==================== 1. IdleScreen (idle_route) ==================== */

const IDLE_DREAMS = [
  { id: 'creeper', gif: HBUI_ASSETS.sleepDreamCreeperGif, still: HBUI_ASSETS.creeperHead, labelZh: '苦力怕之梦', labelEn: 'Creeper Dream' },
  { id: 'diamond', gif: HBUI_ASSETS.sleepDreamDiamondGif, still: HBUI_ASSETS.texturePack, labelZh: '钻石矿脉之梦', labelEn: 'Diamond Dream' },
  { id: 'dirthut', gif: HBUI_ASSETS.sleepDreamDirtHutGif, still: HBUI_ASSETS.worldFancy, labelZh: '火柴盒小屋之梦', labelEn: 'Dirt Hut Dream' },
  { id: 'pickaxe', gif: HBUI_ASSETS.sleepDreamPickaxeGif, still: HBUI_ASSETS.worldDonkey, labelZh: '钻石镐之梦', labelEn: 'Pickaxe Dream' },
  { id: 'poppy', gif: HBUI_ASSETS.sleepDreamPoppyGif, still: HBUI_ASSETS.worldChicken, labelZh: '虞美人之梦', labelEn: 'Poppy Dream' },
  { id: 'apple', gif: HBUI_ASSETS.sleepDreamAppleGif, still: HBUI_ASSETS.worldVibrant, labelZh: '金苹果之梦', labelEn: 'Apple Dream' },
] as const;

export function IdleScreen({
  ctx,
}: {
  readonly ctx: T2TemplateRenderContext;
}): React.ReactElement {
  const playSound = useSysSound();
  const { message: toastMsg, showToast } = useTransientToast();
  const [sleeper, setSleeper] = useState<'steve' | 'alex'>('steve');
  const [dreamIdx, setDreamIdx] = useState(0);

  const dream = IDLE_DREAMS[dreamIdx];

  return (
    <SystemScreenFrame ctx={ctx}>
      <div className="ore-sys-idle-stage">
        <div
          style={{ maxWidth: '52rem', width: '100%', display: 'flex', flexDirection: 'column', alignItems: 'center', gap: '1.6rem' }}
          onClick={() => {
            playSound('random.click');
            setDreamIdx((i) => (i + 1) % IDLE_DREAMS.length);
          }}
        >
          <Bubble role="neutral">
            <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', padding: '1rem 1.4rem' }}>
              <div className="ore-sys-idle-sprites">
                <AnimatedGifImage
                  gifSrc={sleeper === 'steve' ? HBUI_ASSETS.sleepSteveGif : HBUI_ASSETS.sleepAlexGif}
                  imageSrc={sleeper === 'steve' ? HBUI_ASSETS.steveThumb : HBUI_ASSETS.alexThumb}
                  width="9.6rem"
                  height="9.6rem"
                />
                <AnimatedGifImage
                  gifSrc={dream.gif}
                  imageSrc={dream.still}
                  width="7.2rem"
                  height="7.2rem"
                />
              </div>
              <Typography type="body" align="center">
                {L(ctx, '你已经离开了一会儿。按下任意按钮即可返回游戏', 'You have been away for a while. Press any button to return to the game')}
              </Typography>
              <Spacing size={1} />
              <Typography type="captionShort" variant="dimmer" align="center">
                {L(ctx, `当前梦境：${dream.labelZh}（点击气泡切换梦境）`, `Dream: ${dream.labelEn} (click bubble to cycle)`)}
              </Typography>
            </div>
          </Bubble>

          <div style={{ display: 'flex', gap: '1rem', flexWrap: 'wrap', justifyContent: 'center' }} onClick={(e) => e.stopPropagation()}>
            <Button
              variant="secondary"
              onClick={() => {
                playSound('random.click');
                setSleeper((s) => (s === 'steve' ? 'alex' : 'steve'));
              }}
            >
              {sleeper === 'steve' ? L(ctx, '切换为 Alex', 'Switch to Alex') : L(ctx, '切换为 Steve', 'Switch to Steve')}
            </Button>
            <Button
              variant="primary"
              onClick={() => {
                playSound('random.click');
                showToast(L(ctx, '已恢复活跃游戏会话', 'Resumed active session'));
                ctx.onNavigate?.('/play/all');
              }}
            >
              {L(ctx, '返回游戏', 'Resume Game')}
            </Button>
          </div>
        </div>

        <div style={{ position: 'absolute', left: 0, right: 0, bottom: 0 }}>
          <InputLegend
            contained
            inputMode={ctx.inputMode}
            left={[{ button: 'A', label: L(ctx, '返回游戏', 'Resume') }]}
          />
        </div>
        {toastMsg && <div className="ore-sys-toast-banner">{toastMsg}</div>}
      </div>
    </SystemScreenFrame>
  );
}

/* ==================== 2. IndexDefaultRedirect (index_root_default_redirect) ==================== */

export function IndexDefaultRedirectScreen({
  ctx,
}: {
  readonly ctx: T2TemplateRenderContext;
}): React.ReactElement {
  const playSound = useSysSound();

  return (
    <SystemScreenFrame ctx={ctx}>
      <div
        className="ore-sys-centered-overlay-stage"
        style={{ backgroundImage: `url("${HBUI_ASSETS.backgroundMain}")` }}
      >
        <div className="ore-sys-centered-overlay-scrim" />
        <div className="ore-sys-disconnect-card" style={{ maxWidth: '48rem' }}>
          <Tag role="informative" bordered>
            Route Redirect · /hbui/index.html
          </Tag>
          <LoadingSpinner sizeRem={3} />
          <Typography type="header4A">
            {L(ctx, '默认入口路由重定向', 'Default Root Route Redirect')}
          </Typography>
          <Typography type="body" variant="dimmer">
            {L(
              ctx,
              '根路径 "/" 由官方路由包装器 Dy (WDe) 自动重定向至默认入口 "/create-new-world"。',
              'Root route "/" redirects via official router wrapper Dy (WDe) to "/create-new-world".',
            )}
          </Typography>
          <div className="ore-sys-codeword-box" style={{ fontSize: '1.5rem' }}>
            / → /create-new-world
          </div>
          <Button
            variant="primary"
            Icon="ArrowRight"
            onClick={() => {
              playSound('random.click');
              ctx.onNavigate?.('/create-new-world');
            }}
          >
            {L(ctx, '立即跳转至创建新世界', 'Continue to /create-new-world')}
          </Button>
        </div>
      </div>
    </SystemScreenFrame>
  );
}

/* ==================== 3. GlobalServerJoinFlowOverlay (global_server_join_flow_overlay) ==================== */

type JoinFlowStage = 'eligibility' | 'notEligible' | 'partiallyEligible' | 'worldCapacity' | 'joining';

export function GlobalServerJoinFlowOverlayScreen({
  ctx,
}: {
  readonly ctx: T2TemplateRenderContext;
}): React.ReactElement {
  const playSound = useSysSound();
  const [stage, setStage] = useState<JoinFlowStage>(
    ctx.variant?.includes('joining') ? 'joining' : 'eligibility',
  );
  const [joinProgress, setJoinProgress] = useState(58);

  useEffect(() => {
    if (ctx.variant?.includes('joining')) setStage('joining');
    else if (ctx.variant?.includes('eligibility')) setStage('eligibility');
  }, [ctx.variant]);

  const partyMembers = [
    { name: 'SteveBuilder', avatar: HBUI_ASSETS.steveThumb, eligible: true },
    { name: 'AlexCrafter', avatar: HBUI_ASSETS.alexThumb, eligible: true },
    { name: 'GuestPlayer07', avatar: HBUI_ASSETS.steveThumb, eligible: stage !== 'partiallyEligible' && stage !== 'notEligible' },
  ];

  return (
    <SystemScreenFrame ctx={ctx}>
      <div
        className="ore-sys-centered-overlay-stage"
        style={{ backgroundImage: `url("${HBUI_ASSETS.realmsSplash}")` }}
      >
        <div className="ore-sys-centered-overlay-scrim" />

        <div className="ore-sys-variant-strip">
          {(
            [
              ['eligibility', L(ctx, '资格检查中 (eligibility)', 'Eligibility Check')],
              ['partiallyEligible', L(ctx, '部分成员不可加入', 'Partially Eligible')],
              ['notEligible', L(ctx, '队伍不可加入', 'Not Eligible')],
              ['worldCapacity', L(ctx, '人数超出上限', 'World Capacity')],
              ['joining', L(ctx, '正在加入服务器 (joining)', 'Joining Server')],
            ] as const
          ).map(([id, label]) => (
            <button
              key={id}
              type="button"
              className={['ore-sys-chip-btn', stage === id ? 'is-active' : ''].filter(Boolean).join(' ')}
              onClick={() => {
                playSound('random.click');
                setStage(id);
              }}
            >
              {label}
            </button>
          ))}
        </div>

        <div style={{ position: 'relative', zIndex: 2, width: '100%', maxWidth: '52rem' }}>
          {stage === 'eligibility' && (
            <Modal contained overlay={false}>
              <Modal.Header hideCloseButton>
                {L(ctx, '正在检查队伍资格', 'Checking Party Eligibility')}
              </Modal.Header>
              <Modal.Content center>
                <div style={{ display: 'flex', gap: '1.2rem', justifyContent: 'center', flexWrap: 'wrap' }}>
                  {partyMembers.map((m) => (
                    <div key={m.name} style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', gap: '0.4rem' }}>
                      <PlayerAvatar src={m.avatar} variant="large" status="online" />
                      <Typography type="captionShort">{m.name}</Typography>
                    </div>
                  ))}
                </div>
                <Modal.Spinner label={L(ctx, '正在校验 3 名队伍成员的跨平台多人权限与版本...', 'Verifying multiplayer permissions for 3 party members...')} />
              </Modal.Content>
              <Modal.Buttons>
                <Button variant="secondary" fullWidth onClick={() => setStage('joining')}>
                  {L(ctx, '模拟校验通过并进入加入阶段', 'Continue to Joining')}
                </Button>
              </Modal.Buttons>
            </Modal>
          )}

          {stage === 'notEligible' && (
            <Modal contained overlay={false} role="destructive">
              <Modal.Header role="destructive" onClose={() => setStage('eligibility')}>
                {L(ctx, '你的队伍无法加入此世界', 'Your Party Cannot Join This World')}
              </Modal.Header>
              <Modal.Content center>
                <Icon name="Warning" width="3.2rem" height="3.2rem" color="#ff8080" />
                <Modal.Text center>
                  {L(ctx, '你的队伍无法在此世界中游玩。请检查全员的账户多人游戏权限设置。', 'Your party cannot play in this world due to account multiplayer settings.')}
                </Modal.Text>
              </Modal.Content>
              <Modal.Buttons>
                <Button variant="secondary" fullWidth onClick={() => setStage('eligibility')}>
                  {L(ctx, '返回', 'Go Back')}
                </Button>
              </Modal.Buttons>
            </Modal>
          )}

          {stage === 'partiallyEligible' && (
            <Modal contained overlay={false} role="notice">
              <Modal.Header role="notice" onClose={() => setStage('eligibility')}>
                {L(ctx, '部分队伍成员无法加入', 'Some Party Members Cannot Join')}
              </Modal.Header>
              <Modal.Content>
                <Modal.Text>
                  {L(ctx, '以下成员当前不符合目标服务器加入条件，你可以仅携带符合条件的成员继续：', 'Some members are ineligible. You may proceed with eligible members only:')}
                </Modal.Text>
                <OptionPanel role="neutral80">
                  {partyMembers.map((m) => (
                    <div key={m.name} style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', padding: '0.4rem 0' }}>
                      <div style={{ display: 'flex', alignItems: 'center', gap: '0.8rem' }}>
                        <PlayerAvatar src={m.avatar} variant="small" status="online" />
                        <Typography type="body">{m.name}</Typography>
                      </div>
                      <Tag role={m.eligible ? 'primaryTint' : 'destructiveTint'}>
                        {m.eligible ? L(ctx, '符合条件', 'Eligible') : L(ctx, '受限', 'Ineligible')}
                      </Tag>
                    </div>
                  ))}
                </OptionPanel>
              </Modal.Content>
              <Modal.Buttons horizontal>
                <Button variant="primary" onClick={() => setStage('joining')}>
                  {L(ctx, '继续加入', 'Continue Anyway')}
                </Button>
                <Button variant="secondary" onClick={() => setStage('eligibility')}>
                  {L(ctx, '返回', 'Back')}
                </Button>
              </Modal.Buttons>
            </Modal>
          )}

          {stage === 'worldCapacity' && (
            <Modal contained overlay={false} role="notice">
              <Modal.Header role="notice" onClose={() => setStage('eligibility')}>
                {L(ctx, '世界剩余空位不足', 'Not Enough Space in World')}
              </Modal.Header>
              <Modal.Content center>
                <Modal.Text center>
                  {L(ctx, '该服务器当前在线 7/8 人，无法一次性容纳你的 3 人队伍。', 'This server currently has 7/8 players and cannot fit your party of 3.')}
                </Modal.Text>
              </Modal.Content>
              <Modal.Buttons>
                <Button variant="secondary" fullWidth onClick={() => setStage('eligibility')}>
                  {L(ctx, '返回', 'Back')}
                </Button>
              </Modal.Buttons>
            </Modal>
          )}

          {stage === 'joining' && (
            <Modal contained overlay={false}>
              <Modal.Header onClose={() => setStage('eligibility')}>
                {L(ctx, '正在加入第三方服务器', 'Joining Server')}
              </Modal.Header>
              <Modal.Content center>
                <Typography type="header5A">The Hive · Asia-Pacific</Typography>
                <Modal.Progress
                  percentage={joinProgress}
                  label={L(ctx, '正在下载服务器资源包并握手连接...', 'Downloading server packs & connecting...')}
                />
                <div style={{ display: 'flex', gap: '0.8rem' }}>
                  <Button
                    variant="secondary"
                    onClick={() => setJoinProgress((p) => (p >= 100 ? 25 : Math.min(100, p + 21)))}
                  >
                    {L(ctx, '推进进度', 'Advance Progress')}
                  </Button>
                </div>
              </Modal.Content>
              <Modal.Buttons>
                <Button variant="secondary" fullWidth onClick={() => setStage('eligibility')}>
                  {L(ctx, '取消加入', 'Cancel')}
                </Button>
              </Modal.Buttons>
            </Modal>
          )}
        </div>
      </div>
    </SystemScreenFrame>
  );
}

/* ==================== 4. GlobalModalManagerIndex (global_modal_manager_index) ==================== */

type StackedModalKind = 'switchParty' | 'confirmDelete' | 'asyncSync' | 'profanityWarn';

export function GlobalModalManagerIndexScreen({
  ctx,
}: {
  readonly ctx: T2TemplateRenderContext;
}): React.ReactElement {
  const playSound = useSysSound();
  const [stack, setStack] = useState<StackedModalKind[]>(['switchParty']);

  const pushModal = (kind: StackedModalKind): void => {
    playSound('random.click');
    setStack((prev) => [...prev, kind]);
  };

  const popModal = (): void => {
    playSound('random.click');
    setStack((prev) => prev.slice(0, -1));
  };

  const topModal = stack[stack.length - 1];

  return (
    <SystemScreenFrame ctx={ctx}>
      <div
        className="ore-sys-centered-overlay-stage"
        style={{ backgroundImage: `url("${HBUI_ASSETS.backgroundMain}")` }}
      >
        <div className="ore-sys-centered-overlay-scrim" />

        <div className="ore-sys-variant-strip">
          <Tag role="informative" bordered>
            {L(ctx, `当前模态栈深度：${stack.length}`, `Modal Stack Depth: ${stack.length}`)}
          </Tag>
          <button type="button" className="ore-sys-chip-btn" onClick={() => pushModal('switchParty')}>
            + {L(ctx, '切换队伍弹窗', 'SwitchPartyModal')}
          </button>
          <button type="button" className="ore-sys-chip-btn" onClick={() => pushModal('confirmDelete')}>
            + {L(ctx, '确认弹窗', 'ConfirmationModal')}
          </button>
          <button type="button" className="ore-sys-chip-btn" onClick={() => pushModal('asyncSync')}>
            + {L(ctx, '异步进度弹窗', 'AsyncProgressModal')}
          </button>
          <button type="button" className="ore-sys-chip-btn" onClick={() => pushModal('profanityWarn')}>
            + {L(ctx, '违禁词警告弹窗', 'ProfanityWarning')}
          </button>
        </div>

        <div style={{ position: 'relative', zIndex: 2, width: '100%', maxWidth: '50rem' }}>
          {stack.length === 0 ? (
            <div className="ore-sys-disconnect-card">
              <Typography type="header5A">
                {L(ctx, '全局模态栈当前为空 (um)', 'Global Modal Stack Empty (um)')}
              </Typography>
              <Typography type="captionLong" variant="dimmer">
                {L(ctx, '点击上方按钮将官方命令式弹窗压入全局堆栈。', 'Click any button above to push an imperative modal onto the global stack.')}
              </Typography>
              <Button variant="primary" onClick={() => pushModal('switchParty')}>
                {L(ctx, '压入 SwitchPartyModal', 'Push SwitchPartyModal')}
              </Button>
            </div>
          ) : topModal === 'switchParty' ? (
            <Modal contained overlay={false} onOverlayClick={popModal}>
              <Modal.Header onClose={popModal}>
                {L(ctx, '切换当前队伍？', 'Switch Party?')}
              </Modal.Header>
              <Modal.Content>
                <Modal.Text>
                  {L(
                    ctx,
                    '你当前已在一个队伍中。加入新队伍将会自动离开当前队伍。（此弹窗由全局 um 模态栈管理器挂载）',
                    'You are already in a party. Joining a new party will leave your current one.',
                  )}
                </Modal.Text>
              </Modal.Content>
              <Modal.Buttons horizontal>
                <Button variant="primary" onClick={popModal}>
                  {L(ctx, '切换队伍', 'Switch Party')}
                </Button>
                <Button variant="secondary" onClick={popModal}>
                  {L(ctx, '取消', 'Cancel')}
                </Button>
              </Modal.Buttons>
            </Modal>
          ) : topModal === 'confirmDelete' ? (
            <SpecializedModals.ConfirmationRequestModal
              contained
              title={L(ctx, '确认执行操作？', 'Confirm Action?')}
              description={L(ctx, '此确认框位于全局模态栈顶层，支持多层嵌套与按 Esc 逐层弹出。', 'This confirmation sits atop the global imperative modal stack.')}
              acceptLabel={L(ctx, '确认', 'Confirm')}
              cancelLabel={L(ctx, '取消', 'Cancel')}
              onAccept={popModal}
              onCancel={popModal}
            />
          ) : topModal === 'asyncSync' ? (
            <SpecializedModals.AsyncProgressModal
              contained
              title={L(ctx, '正在同步云端数据', 'Syncing Cloud Data')}
              description={L(ctx, '全局模态栈顶层异步任务遮罩...', 'Top-of-stack async modal overlay...')}
              onCancel={popModal}
            />
          ) : (
            <SpecializedModals.ProfanityWarningModal
              contained
              title={L(ctx, '检测到不当文本', 'Inappropriate Text Detected')}
              message={L(ctx, '输入的内容不符合 Minecraft 社区标准，请修改后再试。', 'Input violates Minecraft Community Standards.')}
              onClose={popModal}
            />
          )}
        </div>
      </div>
    </SystemScreenFrame>
  );
}

/* ==================== 5. GlobalInputLegendIndex (global_input_legend_index) ==================== */

export function GlobalInputLegendIndexScreen({
  ctx,
}: {
  readonly ctx: T2TemplateRenderContext;
}): React.ReactElement {
  const playSound = useSysSound();
  const { message: toastMsg, showToast } = useTransientToast();
  const [legendVariant, setLegendVariant] = useState<'keyboard-and-mouse' | 'gamepad'>(
    ctx.variant === 'gamepad' || ctx.inputMode === 'gamepad' ? 'gamepad' : 'keyboard-and-mouse',
  );
  const [swapAB, setSwapAB] = useState(false);
  const [swapXY, setSwapXY] = useState(false);

  useEffect(() => {
    if (ctx.variant === 'gamepad' || ctx.variant === 'keyboard-and-mouse') {
      setLegendVariant(ctx.variant);
    }
  }, [ctx.variant]);

  const effectiveInputMode =
    ctx.inputMode === 'touch'
      ? 'touch'
      : legendVariant === 'gamepad'
        ? 'gamepad'
        : 'keyboard';

  return (
    <SystemScreenFrame ctx={ctx}>
      <div className="ore-sys-settings-shell">
        <ScrollView inputMode={ctx.inputMode} style={{ flex: 1, minHeight: 0 }}>
          <div className={['ore-sys-settings-pane', ctx.narrow ? 'is-narrow' : ''].filter(Boolean).join(' ')}>
            <Typography type="header3">
              {L(ctx, '全局输入提示栏 (LE / ME / BE)', 'Global Input Legend (LE)')}
            </Typography>
            <Typography type="body" variant="dimmer">
              {L(
                ctx,
                '挂载于 WDe 路由层同级的全局底部提示栏：自动随键盘鼠标 (ME)、手柄 (BE) 与触屏输入模式切换；触屏模式下官方自动隐藏。',
                'Mounted as a sibling to routes in WDe; adapts across keyboard/mouse (ME), gamepad (BE), and auto-hides on Touch.',
              )}
            </Typography>

            <div className="ore-sys-variant-strip" style={{ justifyContent: 'flex-start', marginBottom: 0 }}>
              <button
                type="button"
                className={['ore-sys-chip-btn', legendVariant === 'keyboard-and-mouse' ? 'is-active' : ''].filter(Boolean).join(' ')}
                onClick={() => {
                  playSound('random.click');
                  setLegendVariant('keyboard-and-mouse');
                }}
              >
                {L(ctx, '键盘和鼠标 (keyboard-and-mouse)', 'Keyboard & Mouse')}
              </button>
              <button
                type="button"
                className={['ore-sys-chip-btn', legendVariant === 'gamepad' ? 'is-active' : ''].filter(Boolean).join(' ')}
                onClick={() => {
                  playSound('random.click');
                  setLegendVariant('gamepad');
                }}
              >
                {L(ctx, '控制器手柄 (gamepad)', 'Gamepad')}
              </button>
            </div>

            {ctx.inputMode === 'touch' && (
              <Banner role="notice" icon="Information">
                <Banner.Text>
                  {L(
                    ctx,
                    '当前全局输入模式为触屏 (Touch) —— 按官方 1.26.71 规范，InputLegend 底部栏在触屏上自动隐藏。请切换工作台输入模式为 PC 或手柄查看实时提示栏。',
                    'Touch input mode active — per Bedrock 1.26.71 behavior, InputLegend automatically hides on Touch devices.',
                  )}
                </Banner.Text>
              </Banner>
            )}

            <Switch
              title={L(ctx, '交换 A / B 按钮提示', 'Swap A / B Button Prompts')}
              value={swapAB}
              onChange={setSwapAB}
            />
            <Switch
              title={L(ctx, '交换 X / Y 按钮提示', 'Swap X / Y Button Prompts')}
              value={swapXY}
              onChange={setSwapXY}
            />
          </div>
        </ScrollView>

        <InputLegend
          contained
          inputMode={effectiveInputMode}
          enableKeyboardInputLegend
          enableMouseInputLegend
          swapABButtons={swapAB}
          swapXYButtons={swapXY}
          isClickable
          left={[
            {
              button: 'A',
              label: L(ctx, '选择', 'Select'),
              onClick: () => showToast(L(ctx, '触发提示：选择 (A / Enter)', 'Triggered: Select')),
            },
            {
              button: 'B',
              label: L(ctx, '返回', 'Back'),
              onClick: () => showToast(L(ctx, '触发提示：返回 (B / Esc)', 'Triggered: Back')),
            },
            {
              button: 'X',
              label: L(ctx, '管理存储', 'Manage'),
              onClick: () => showToast(L(ctx, '触发提示：管理 (X)', 'Triggered: Manage')),
            },
          ]}
          right={[
            {
              button: 'LB',
              label: L(ctx, '上一页签', 'Prev Tab'),
              onClick: () => showToast(L(ctx, '触发提示：上一页签 (LB / [)', 'Triggered: Prev Tab')),
            },
            {
              button: 'RB',
              label: L(ctx, '下一页签', 'Next Tab'),
              onClick: () => showToast(L(ctx, '触发提示：下一页签 (RB / ])', 'Triggered: Next Tab')),
            },
          ]}
        />
        {toastMsg && <div className="ore-sys-toast-banner">{toastMsg}</div>}
      </div>
    </SystemScreenFrame>
  );
}

/* ==================== 6. GlobalTexturePreloaderIndex (global_texture_preloader_index) ==================== */

const DEFAULT_MENU_TEXTURES = [
  HBUI_ASSETS.backgroundMain,
  HBUI_ASSETS.worldFancy,
  HBUI_ASSETS.worldVibrant,
  HBUI_ASSETS.realmsKeyArt,
  HBUI_ASSETS.realmsPlusBanner,
  HBUI_ASSETS.mppBanner,
  HBUI_ASSETS.texturePack,
  HBUI_ASSETS.steveThumb,
] as const;

const NPP_TEXTURES = [
  HBUI_ASSETS.steveIsland,
  HBUI_ASSETS.worldDonkey,
  HBUI_ASSETS.worldChicken,
  HBUI_ASSETS.presetOverworld,
  HBUI_ASSETS.presetWaterWorld,
  HBUI_ASSETS.celebrationWorld,
] as const;

export function GlobalTexturePreloaderIndexScreen({
  ctx,
}: {
  readonly ctx: T2TemplateRenderContext;
}): React.ReactElement {
  const playSound = useSysSound();
  const [bundle, setBundle] = useState<'default-menu-textures' | 'new-player-path-textures'>(
    ctx.variant === 'new-player-path-textures'
      ? 'new-player-path-textures'
      : 'default-menu-textures',
  );
  const [replayNonce, setReplayNonce] = useState(0);
  const [progress, setProgress] = useState<TexturePreloaderProgress>({
    mountedCount: 0,
    totalCount: DEFAULT_MENU_TEXTURES.length,
    status: 'chunk_loading',
  });

  useEffect(() => {
    if (ctx.variant === 'default-menu-textures' || ctx.variant === 'new-player-path-textures') {
      setBundle(ctx.variant);
    }
  }, [ctx.variant]);

  const activeTextures = useMemo(
    () =>
      bundle === 'new-player-path-textures'
        ? [...DEFAULT_MENU_TEXTURES, ...NPP_TEXTURES]
        : [...DEFAULT_MENU_TEXTURES],
    [bundle],
  );

  const pct =
    progress.totalCount > 0
      ? Math.round((progress.mountedCount / progress.totalCount) * 100)
      : 100;

  return (
    <SystemScreenFrame ctx={ctx}>
      <div className="ore-sys-settings-shell">
        {/* Real offscreen #preload-textures T1 component */}
        <TexturePreloader
          key={`${bundle}-${replayNonce}`}
          textures={activeTextures}
          chunkSize={2}
          chunkDelayMs={160}
          onProgress={setProgress}
        />

        <ScrollView
          inputMode={ctx.inputMode}
          alwaysShowScrollbar={ctx.inputMode !== 'touch'}
          style={{ flex: 1, minHeight: 0 }}
        >
          <div className={['ore-sys-settings-pane', ctx.narrow ? 'is-narrow' : ''].filter(Boolean).join(' ')}>
            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', flexWrap: 'wrap', gap: '1rem' }}>
              <div>
                <Typography type="header3">
                  {L(ctx, '全局纹理预加载器 (BDe)', 'Global Texture Preloader (BDe)')}
                </Typography>
                <Typography type="captionShort" variant="dimmer">
                  {L(ctx, '通过 #preload-textures 离屏分片预热菜单与新手引导关键纹理。', 'Warms critical menu and NPP textures in offscreen #preload-textures chunks.')}
                </Typography>
              </div>
              <Button
                variant="secondary"
                Icon="Reset"
                onClick={() => {
                  playSound('random.click');
                  setReplayNonce((n) => n + 1);
                }}
              >
                {L(ctx, '重新分片预热', 'Replay Preload')}
              </Button>
            </div>

            <div className="ore-sys-variant-strip" style={{ justifyContent: 'flex-start', marginBottom: 0 }}>
              <button
                type="button"
                className={['ore-sys-chip-btn', bundle === 'default-menu-textures' ? 'is-active' : ''].filter(Boolean).join(' ')}
                onClick={() => {
                  playSound('random.click');
                  setBundle('default-menu-textures');
                }}
              >
                {L(ctx, '主菜单默认纹理集 (FDe)', 'Default Menu Textures (FDe)')}
              </button>
              <button
                type="button"
                className={['ore-sys-chip-btn', bundle === 'new-player-path-textures' ? 'is-active' : ''].filter(Boolean).join(' ')}
                onClick={() => {
                  playSound('random.click');
                  setBundle('new-player-path-textures');
                }}
              >
                {L(ctx, '含新手引导扩展纹理 (FDe + DDe)', 'With New Player Path (FDe + DDe)')}
              </button>
            </div>

            <div className="ore-sys-storage-gauge">
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                <Typography type="body">
                  {progress.status === 'loaded'
                    ? L(ctx, '纹理预加载已完成', 'Texture Preload Complete')
                    : L(ctx, '正在离屏分片预热...', 'Warming offscreen chunks...')}
                </Typography>
                <Tag role={progress.status === 'loaded' ? 'primaryTint' : 'informative'}>
                  {progress.mountedCount} / {progress.totalCount} ({pct}%)
                </Tag>
              </div>
              <ProgressBar percentage={pct} tall fillColor="#6cc349" />
            </div>

            <div className="ore-sys-preloader-grid">
              {activeTextures.map((url, idx) => {
                const warm = idx < progress.mountedCount;
                const fileName = url.split('/').pop() ?? url;
                return (
                  <div
                    key={url}
                    className="ore-sys-preloader-tile"
                    style={{ opacity: warm ? 1 : 0.38 }}
                  >
                    <img src={url} alt={fileName} />
                    <Typography type="captionShort" overflowEllipsis style={{ width: '100%' }}>
                      {fileName.replace(/-[a-f0-9]{10,}\.\w+$/, '')}
                    </Typography>
                    <Tag role={warm ? 'primaryTint' : 'neutral80'}>
                      {warm ? L(ctx, '已就绪', 'Warm') : L(ctx, '排队中', 'Queued')}
                    </Tag>
                  </div>
                );
              })}
            </div>
          </div>
        </ScrollView>
      </div>
    </SystemScreenFrame>
  );
}
