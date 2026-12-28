import React, { useEffect, useState } from 'react';
import {
  AnimatedGifImage,
  Button,
  CenteredPageLayout,
  Icon,
  Image,
  OptionPanel,
  PlayerAvatar,
  QRCode,
  SafeAreaProviderAndOverlay,
  SemanticTokenProvider,
  Slider,
  Spacing,
  Switch,
  TextField,
  Typography,
  VanillaScreenLayout,
  VideoPreview,
  type TouchControlSchemeId,
} from '../../components/menus_core';
import {
  Banner,
  Bubble,
  Card,
  InlineMessage,
  InputLegend,
  LoadingSpinner,
  Modal,
  Overlay,
  ProgressBar,
  ScrollView,
  SemanticListItem,
  SpecializedModals,
  Tag,
} from '../../components/menus_containers';
import {
  ASSETS,
  RedirectRouteTemplate,
  STARTER_CHARACTERS,
  TemplateViewport,
  makeL,
  useTemplateSound,
  type TemplateCommonProps,
} from './shared';

/* ==========================================================================
 * PART A: PRE-START FLOW (9 / 9 T2 Templates)
 * ========================================================================== */

const PRE_START_TARGETS = [
  { route: '/cloud-sync', labelZh: '云端存档同步', labelEn: 'Cloud Sync' },
  { route: '/pre-start/accessibility-settings', labelZh: '首次辅助功能', labelEn: 'Accessibility Settings' },
  { route: '/pre-start/screen-size', labelZh: '安全区屏幕校准', labelEn: 'Screen Size Calibration' },
  { route: '/pre-start/auto-save', labelZh: '自动保存说明', labelEn: 'Auto-Save Notice' },
  { route: '/pre-start/platform-sign-in', labelZh: '平台网络登录', labelEn: 'Platform Sign-In' },
  { route: '/pre-start/first-time-sign-in', labelZh: '首次 Microsoft 登录', labelEn: 'First-Time Sign-In' },
  { route: '/pre-start/brand-moment', labelZh: '品牌加载瞬间', labelEn: 'Brand Moment' },
  { route: '/pre-start/brand-moment/new-player-path', labelZh: '新玩家欢迎着陆', labelEn: 'NPP Landing' },
  { route: '/main-menu', labelZh: '主菜单', labelEn: 'Main Menu' },
] as const;

/* 1. PreStartDispatcher (`/pre-start`) */
export function PreStartDispatcherTemplate({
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
      <div className="ore-t2-prestart-bg" data-testid="pre-start-background">
        <Overlay role="neutral" />
        <div style={{ position: 'relative', zIndex: 2, width: '100%', maxWidth: '64rem' }}>
          <CenteredPageLayout
            title={L('启动流程状态机分发器 (/pre-start)', 'Pre-Start Flow Dispatcher (/pre-start)')}
            disableBackButton
          >
            <div className="ore-t2-row" style={{ gap: '1rem', justifyContent: 'center', marginBottom: '1rem' }}>
              <LoadingSpinner sizeRem={2.4} />
              <Typography type="body">
                {L(
                  '正在检查首次启动向导与云端同步状态，即将自动路由至下一个前置页面…',
                  'Evaluating startup prerequisites and routing to the next required pre-start screen...',
                )}
              </Typography>
            </div>
            <div className="ore-t2-col" style={{ gap: '0.6rem' }}>
              {PRE_START_TARGETS.map((step, idx) => (
                <SemanticListItem key={step.route} small role="neutral80">
                  <SemanticListItem.Action
                    onClick={() => {
                      playSound('random.click');
                      onNavigate?.(step.route);
                    }}
                  >
                    <SemanticListItem.Cell>
                      <Tag role={idx === 0 ? 'primaryTint' : 'neutral100'}>{idx + 1}</Tag>
                    </SemanticListItem.Cell>
                    <SemanticListItem.Main>
                      <Typography type="bodySmall">{L(step.labelZh, step.labelEn)}</Typography>
                    </SemanticListItem.Main>
                    <SemanticListItem.Cell>
                      <span className="ore-t2-code-pill">{step.route}</span>
                    </SemanticListItem.Cell>
                  </SemanticListItem.Action>
                </SemanticListItem>
              ))}
            </div>
          </CenteredPageLayout>
        </div>
      </div>
    </TemplateViewport>
  );
}

/* 2. PreStartAccessibilitySettings (`/pre-start/accessibility-settings`) */
export function PreStartAccessibilitySettingsTemplate({
  mockPreset = 'default',
  inputMode = 'mouse',
  narrow = false,
  locale = 'zh_CN',
  onNavigate,
}: TemplateCommonProps): React.ReactElement {
  const L = makeL(locale);
  const playSound = useTemplateSound();
  const [ttsOn, setTtsOn] = useState(false);
  const [extraLargeUi, setExtraLargeUi] = useState(false);

  return (
    <TemplateViewport inputMode={inputMode} narrow={narrow} mockPreset={mockPreset}>
      <div className="ore-t2-prestart-bg">
        <div className="ore-t2-panorama-bg" aria-hidden="true" />
        <Overlay role="neutral50" />
        <div style={{ position: 'relative', zIndex: 2, width: '100%', maxWidth: '56rem' }}>
          <CenteredPageLayout
            title={
              <span className="ore-t2-row" style={{ justifyContent: 'center', gap: '0.8rem' }}>
                <Icon name="Accessibility" role="neutral20" />
                <span>{L('辅助功能初始设置', 'Accessibility Settings')}</span>
              </span>
            }
            disableBackButton
            footer={
              <div className="ore-t2-row" style={{ justifyContent: 'flex-end', width: '100%' }}>
                <Button
                  variant="primary"
                  data-testid="accessibility-proceed-button"
                  onClick={() => {
                    playSound('random.click');
                    onNavigate?.('/pre-start/screen-size');
                  }}
                >
                  {L('保存并继续', 'Save & Continue')}
                </Button>
              </div>
            }
          >
            <Banner role="informative" icon="Information" disableSpacingTop>
              {L(
                '这些选项可在进入主菜单后随时在「设置 → 辅助功能」中重新调整。',
                'You can change these options anytime later under Settings → Accessibility.',
              )}
            </Banner>
            <Spacing size={2} />
            <Switch
              data-testid="tts-switch"
              title={L('界面文本转语音 (屏幕阅读器)', 'Text to Speech for UI')}
              description={L('朗读菜单按钮、焦点的标题与提示文本。', 'Reads menu controls, focused labels, and notifications aloud.')}
              value={ttsOn}
              onChange={setTtsOn}
            />
            <Spacing size={2} />
            <Switch
              data-testid="extra-large-ui-switch"
              title={L('超大号界面缩放', 'Extra Large UI Scaling')}
              description={L('增大所有菜单字体与交互按钮尺寸以提升可读性。', 'Increases menu typography and button sizes for readability.')}
              value={extraLargeUi}
              onChange={setExtraLargeUi}
            />
          </CenteredPageLayout>
        </div>
      </div>
    </TemplateViewport>
  );
}

/* 3. PreStartScreenSize (`/pre-start/screen-size`) */
export function PreStartScreenSizeTemplate({
  mockPreset = 'default',
  inputMode = 'mouse',
  narrow = false,
  locale = 'zh_CN',
  onNavigate,
}: TemplateCommonProps): React.ReactElement {
  const L = makeL(locale);
  const playSound = useTemplateSound();
  const [safeX, setSafeX] = useState(94);
  const [safeY, setSafeY] = useState(92);

  return (
    <TemplateViewport inputMode={inputMode} narrow={narrow} mockPreset={mockPreset}>
      <div style={{ position: 'relative', flex: 1, backgroundColor: '#1e1e1f', display: 'flex' }}>
        <SafeAreaProviderAndOverlay
          safeAreaX={safeX / 100}
          safeAreaY={safeY / 100}
          showOverlay
          style={{ width: '100%', height: '100%', display: 'flex', alignItems: 'center', justifyContent: 'center' }}
        >
          <div style={{ width: '100%', maxWidth: '52rem', position: 'relative', zIndex: 4 }}>
            <CenteredPageLayout
              title={L('调整屏幕安全区域', 'Adjust Screen Safe Area')}
              disableBackButton
              footer={
                <div className="ore-t2-row" style={{ justifyContent: 'flex-end', width: '100%' }}>
                  <Button
                    variant="primary"
                    data-testid="confirm-button"
                    onClick={() => {
                      playSound('random.click');
                      onNavigate?.('/pre-start/auto-save');
                    }}
                  >
                    {L('确认校准', 'Confirm')}
                  </Button>
                </div>
              }
            >
              <Typography type="bodySmall" variant="dimmer">
                {L(
                  '拖动滑块使四周白色校准角标刚好贴合你的显示器或电视边缘。',
                  'Adjust the sliders until the corner brackets align cleanly with the edges of your display.',
                )}
              </Typography>
              <Spacing size={2} />
              <Slider
                title={L('水平安全区宽度', 'Horizontal Safe Area')}
                range={[90, 100]}
                step={1}
                unit="%"
                value={safeX}
                onChange={setSafeX}
              />
              <Spacing size={2} />
              <Slider
                title={L('垂直安全区高度', 'Vertical Safe Area')}
                range={[90, 100]}
                step={1}
                unit="%"
                value={safeY}
                onChange={setSafeY}
              />
            </CenteredPageLayout>
          </div>
        </SafeAreaProviderAndOverlay>
      </div>
    </TemplateViewport>
  );
}

/* 4. PreStartAutoSave (`/pre-start/auto-save`) */
export function PreStartAutoSaveTemplate({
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
      <div className="ore-t2-prestart-bg" style={{ gap: '2rem' }}>
        <Bubble role="neutral">
          <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', gap: '1.2rem', padding: '1.6rem', maxWidth: '46rem' }}>
            <Image
              src={ASSETS.autoSaveSingle}
              width="3.6rem"
              height="6rem"
              imageRendering="pixelated"
              style={{ objectFit: 'contain' }}
            />
            <Typography type="header4A" align="center">
              {L('自动保存提示', 'Auto-Save Notice')}
            </Typography>
            <Typography type="body" align="center" variant="dimmer">
              {L(
                'Minecraft 会自动保存你的世界进度。当屏幕右上角出现此宝箱图标时，请勿关闭电源或强制退出游戏。',
                'Minecraft automatically saves your progress. Do not power off your device while this chest icon is displayed.',
              )}
            </Typography>
            <Button
              variant="primary"
              onClick={() => {
                playSound('random.click');
                onNavigate?.('/pre-start/platform-sign-in');
              }}
            >
              {L('继续', 'Continue')}
            </Button>
          </div>
        </Bubble>
      </div>
      <InputLegend
        contained
        inputMode={inputMode}
        left={[{ button: 'A', label: L('继续', 'Continue'), onClick: () => onNavigate?.('/pre-start/platform-sign-in') }]}
      />
    </TemplateViewport>
  );
}

/* 5. PreStartPlatformSignIn (`/pre-start/platform-sign-in`) */
export function PreStartPlatformSignInTemplate({
  activeTab,
  mockPreset = 'default',
  inputMode = 'mouse',
  narrow = false,
  locale = 'zh_CN',
  onNavigate,
}: TemplateCommonProps): React.ReactElement {
  const L = makeL(locale);
  const playSound = useTemplateSound();
  const isError = mockPreset === 'error';
  const [platform, setPlatform] = useState<'nsa' | 'psn'>(activeTab === 'psn' ? 'psn' : 'nsa');

  useEffect(() => {
    if (activeTab === 'nsa' || activeTab === 'psn') setPlatform(activeTab);
  }, [activeTab]);

  const isPsn = platform === 'psn';

  return (
    <TemplateViewport inputMode={inputMode} narrow={narrow} mockPreset={mockPreset}>
      <div className="ore-t2-prestart-bg">
        <div className="ore-t2-panorama-bg" aria-hidden="true" />
        <Overlay role="neutral50" />
        <div style={{ position: 'relative', zIndex: 2, width: '100%', maxWidth: '52rem' }}>
          <CenteredPageLayout
            title={isPsn ? L('登录 PlayStation™Network', 'Sign in to PlayStation™Network') : L('登录 Nintendo 账户', 'Sign in to Nintendo Account')}
            disableBackButton
            align="center"
            footer={
              <div className="ore-t2-row" style={{ gap: '1rem', width: '100%', justifyContent: 'flex-end' }}>
                <Button variant="secondary" onClick={() => onNavigate?.('/pre-start/first-time-sign-in')}>
                  {L('暂不登录', 'Skip for Now')}
                </Button>
                <Button
                  variant="primary"
                  onClick={() => {
                    playSound('random.click');
                    onNavigate?.('/pre-start/first-time-sign-in');
                  }}
                >
                  {L('连接平台账户', 'Sign In')}
                </Button>
              </div>
            }
          >
            <img
              src={isPsn ? ASSETS.psnLogo : ASSETS.nintendoLogo}
              alt={isPsn ? 'PSN' : 'Nintendo'}
              style={{ height: '5.4rem', objectFit: 'contain', marginBottom: '1rem' }}
            />
            {isError && (
              <div style={{ width: '100%', marginBottom: '1rem' }}>
                <Banner role="destructive" icon="Warning" disableSpacingTop>
                  {L('连接平台网络服务超时，请稍后重试。', 'Timed out connecting to platform network services.')}
                </Banner>
              </div>
            )}
            <Typography type="body" align="center" variant="dimmer">
              {isPsn
                ? L('连接 PlayStation™Network 以启用跨平台好友联机、云存档及商城内容同步。', 'Connect to PlayStation™Network for cross-play, cloud saves, and store entitlements.')
                : L('连接 Nintendo Switch Online 账户以与好友跨平台联机并访问 Realms 领域。', 'Connect to Nintendo Switch Online to join friends across platforms and access Realms.')}
            </Typography>
          </CenteredPageLayout>
        </div>
      </div>
    </TemplateViewport>
  );
}

/* 6. PreStartFirstTimeSignIn (`/pre-start/first-time-sign-in`) */
export function PreStartFirstTimeSignInTemplate({
  mockPreset = 'default',
  inputMode = 'mouse',
  narrow = false,
  locale = 'zh_CN',
  onNavigate,
}: TemplateCommonProps): React.ReactElement {
  const L = makeL(locale);
  const playSound = useTemplateSound();
  const isNarrow = narrow || mockPreset === 'narrow';
  const [showQrModal, setShowQrModal] = useState(false);

  return (
    <TemplateViewport inputMode={inputMode} narrow={isNarrow} mockPreset={mockPreset}>
      <div className="ore-t2-prestart-bg">
        <div className="ore-t2-panorama-bg" aria-hidden="true" />
        <Overlay role="neutral50" />
        <div style={{ position: 'relative', zIndex: 2, width: '100%', maxWidth: '64rem' }}>
          <CenteredPageLayout
            title={L('免费登录 Microsoft 账户', 'Sign in with a Microsoft Account')}
            disableBackButton
            narrow={false}
            footer={
              <div className="ore-t2-row" style={{ gap: '1rem', width: '100%', justifyContent: 'space-between', flexWrap: 'wrap' }}>
                <Button
                  variant="secondary"
                  Icon="QrCode"
                  onClick={() => {
                    playSound('random.click');
                    setShowQrModal(true);
                  }}
                >
                  {L('使用其他设备扫码登录', 'Sign In on Another Device')}
                </Button>
                <div className="ore-t2-row" style={{ gap: '0.8rem' }}>
                  <Button
                    variant="secondary"
                    data-testid="first-time-sign-in-later-button"
                    onClick={() => onNavigate?.('/pre-start/brand-moment')}
                  >
                    {L('稍后再说', 'Leave on Device')}
                  </Button>
                  <Button
                    variant="primary"
                    data-testid="first-time-sign-in-button"
                    onClick={() => {
                      playSound('random.click');
                      onNavigate?.('/pre-start/msa-profile');
                    }}
                  >
                    {L('免费登录', 'Sign In for Free')}
                  </Button>
                </div>
              </div>
            }
          >
            <div className="ore-t2-row" style={{ gap: '1.6rem', flexWrap: 'wrap', alignItems: 'center' }}>
              <AnimatedGifImage
                gifSrc={ASSETS.signInLaunchGif}
                imageSrc={ASSETS.signInLaunchPng}
                width={isNarrow ? '100%' : '24rem'}
                aspectRatio="16:9"
              />
              <div className="ore-t2-col" style={{ flex: 1, minWidth: '22rem', gap: '0.8rem' }}>
                <Typography type="header5A">
                  {L('畅享完整跨平台 Minecraft 体验', 'Unlock the Full Cross-Platform Experience')}
                </Typography>
                <InlineMessage icon="Friends" role="neutral80">
                  {L('在手机、主机与 PC 间跨平台与好友联机游玩', 'Play across mobile, console, and PC with friends')}
                </InlineMessage>
                <InlineMessage icon="Shop" role="neutral80">
                  {L('永久跨设备保存已购市场世界与更衣室装扮', 'Save Marketplace purchases and skins across devices')}
                </InlineMessage>
                <InlineMessage icon="Achievements" role="neutral80">
                  {L('解锁 Xbox 成就并累积玩家分数', 'Earn Xbox Achievements and Gamerscore')}
                </InlineMessage>
              </div>
            </div>
          </CenteredPageLayout>
        </div>

        <Modal open={showQrModal} contained onOverlayClick={() => setShowQrModal(false)}>
          <Modal.Header onClose={() => setShowQrModal(false)}>
            {L('使用外部设备扫码登录', 'Sign In on External Device')}
          </Modal.Header>
          <Modal.Content center>
            <QRCode qrCodeSrc="https://aka.ms/remoteconnect" width="14rem" height="14rem" />
            <Tag role="primaryTint" bordered align="center">
              {L('验证码：M7X4-9K2P', 'Code: M7X4-9K2P')}
            </Tag>
            <Modal.Text center>
              {L('请使用手机扫描二维码或访问 https://aka.ms/remoteconnect 并输入上方验证码。', 'Scan the QR code or visit https://aka.ms/remoteconnect and enter the code above.')}
            </Modal.Text>
          </Modal.Content>
          <Modal.Buttons>
            <Button variant="primary" onClick={() => setShowQrModal(false)}>
              {L('关闭', 'Close')}
            </Button>
          </Modal.Buttons>
        </Modal>
      </div>
    </TemplateViewport>
  );
}

/* 7. PreStartMsaProfile (`/pre-start/msa-profile`) */
export function PreStartMsaProfileTemplate({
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
      <div className="ore-t2-prestart-bg">
        <div className="ore-t2-panorama-bg" aria-hidden="true" />
        <Overlay role="neutral50" />
        <div style={{ position: 'relative', zIndex: 2, width: '100%', maxWidth: '48rem' }}>
          <CenteredPageLayout
            title={L('已关联的 Microsoft 账户', 'Linked Microsoft Account')}
            disableBackButton
            align="center"
            footer={
              <div className="ore-t2-row" style={{ gap: '1rem', width: '100%', justifyContent: 'flex-end' }}>
                <Button variant="secondary" onClick={() => onNavigate?.('/pre-start/first-time-sign-in')}>
                  {L('切换账户', 'Switch Account')}
                </Button>
                <Button
                  variant="primary"
                  onClick={() => {
                    playSound('random.click');
                    onNavigate?.('/pre-start/brand-moment');
                  }}
                >
                  {L('以此账户继续', 'Let\'s Go!')}
                </Button>
              </div>
            }
          >
            <PlayerAvatar
              src="/profile-img/SteveBuilder"
              variant="jumbo"
              status="online"
              identityBadge="xbox"
            />
            <Spacing size={2} />
            <Typography type="header4A" align="center">
              SteveBuilder
            </Typography>
            <div className="ore-t2-row" style={{ gap: '0.6rem', marginTop: '0.4rem' }}>
              <Icon name="Gamerscore" color="#6cc349" />
              <Typography type="bodySmall" variant="dimmer">
                1,850 G · Xbox Live {L('已就绪', 'Connected')}
              </Typography>
            </div>
          </CenteredPageLayout>
        </div>
      </div>
    </TemplateViewport>
  );
}

/* 8. PreStartBrandMoment (`/pre-start/brand-moment/:phase?`) */
export function PreStartBrandMomentTemplate({
  activeTab,
  mockPreset = 'default',
  inputMode = 'mouse',
  narrow = false,
  locale = 'zh_CN',
  onNavigate,
}: TemplateCommonProps): React.ReactElement {
  const L = makeL(locale);
  const playSound = useTemplateSound();
  const isNppPhase = activeTab === 'new-player-path';

  return (
    <TemplateViewport inputMode={inputMode} narrow={narrow} mockPreset={mockPreset}>
      <div className="ore-t2-mainmenu" data-testid="brand-moment">
        <div className="ore-t2-panorama-bg" aria-hidden="true" />
        <div className="ore-t2-panorama-scrim" aria-hidden="true" />
        <div
          className="ore-t2-mainmenu-layer"
          style={{ alignItems: 'center', justifyContent: 'center', padding: '2.4rem', gap: '1.8rem' }}
        >
          <img src={ASSETS.minecraftLogo} alt="Minecraft" className="ore-t2-logo-img" />

          {isNppPhase ? (
            <div
              data-testid="new-player-path-landing"
              style={{
                display: 'flex',
                flexDirection: 'column',
                alignItems: 'center',
                gap: '1.4rem',
                maxWidth: '42rem',
                backgroundColor: 'rgba(36, 36, 37, 0.88)',
                border: '0.2rem solid #1e1e1f',
                padding: '2rem',
              }}
            >
              <Image src={ASSETS.welcomeGraphic} width="24rem" aspectRatio="16:9" cover />
              <Typography type="header4A" align="center">
                {L('欢迎来到我的世界！', 'Welcome to Minecraft!')}
              </Typography>
              <Typography type="bodySmall" align="center" variant="dimmer">
                {L(
                  '首次游玩？通过几步简单引导快速选择游戏模式、角色与控制方式，立即开启你的第一个世界！',
                  'New to Minecraft? Follow a quick setup to pick your mode, hero, and controls, then jump right in!',
                )}
              </Typography>
              <div className="ore-t2-col" style={{ width: '100%', gap: '0.8rem' }}>
                <Button
                  variant="hero"
                  fullWidth
                  data-testid="new-player-path-landing-get-started"
                  onClick={() => {
                    playSound('random.click');
                    onNavigate?.('/new-player-path/mode');
                  }}
                >
                  {L('开始冒险', 'Get Started')}
                </Button>
                <Button
                  variant="secondary"
                  fullWidth
                  data-testid="new-player-path-landing-more-options"
                  onClick={() => {
                    playSound('random.click');
                    onNavigate?.('/main-menu');
                  }}
                >
                  {L('更多选项（进入主菜单）', 'More Options (Main Menu)')}
                </Button>
              </div>
            </div>
          ) : (
            <div
              data-testid="brand-moment-loading"
              style={{
                display: 'flex',
                flexDirection: 'column',
                alignItems: 'center',
                gap: '1.2rem',
                width: '100%',
                maxWidth: '38rem',
              }}
            >
              <LoadingSpinner sizeRem={3} />
              <ProgressBar percentage={74} tall fillColor="#6cc349" />
              <Typography type="bodySmall" variant="dimmer" align="center">
                {L('正在加载全局资源包、语义令牌与世界存档索引…', 'Loading global resource packs and world metadata...')}
              </Typography>
              <Button variant="secondary" onClick={() => onNavigate?.('/main-menu')}>
                {L('进入主菜单', 'Continue to Main Menu')}
              </Button>
            </div>
          )}
        </div>
      </div>
    </TemplateViewport>
  );
}

/* 9. CloudSync (`/cloud-sync`) */
export function CloudSyncTemplate({
  activeTab,
  mockPreset = 'default',
  inputMode = 'mouse',
  narrow = false,
  locale = 'zh_CN',
  onNavigate,
}: TemplateCommonProps): React.ReactElement {
  const L = makeL(locale);
  const playSound = useTemplateSound();
  const isError = mockPreset === 'error';

  const normalizeState = (s?: string): 'Waiting' | 'Error' | 'Done' | 'Idle' | 'Resolving' => {
    if (isError) return 'Error';
    if (s === 'Error' || s === 'Done' || s === 'Idle' || s === 'Resolving') return s;
    return 'Waiting';
  };
  const state = normalizeState(activeTab);

  return (
    <TemplateViewport inputMode={inputMode} narrow={narrow} mockPreset={mockPreset}>
      <div className="ore-t2-modal-stage-host" style={{ backgroundColor: '#1e1e1f' }}>
        {state === 'Error' ? (
          <SpecializedModals.ErrorModal
            contained
            title={L('云端同步失败', 'Cloud Sync Error')}
            errorMessage={L(
              '无法同步你的 Xbox 云端世界存档。你可以重试同步，或以离线模式继续游玩本地存档。',
              'Failed to sync Xbox Cloud Saves. Retry or continue offline using local saves.',
            )}
            actionLabel={L('重试同步', 'Retry Sync')}
            onAction={() => playSound('random.click')}
            onDismiss={() => onNavigate?.('/main-menu')}
          />
        ) : state === 'Resolving' ? (
          <Modal contained>
            <Modal.Header onClose={() => onNavigate?.('/main-menu')}>
              {L('解决云端存档冲突', 'Resolve Cloud Sync Conflict')}
            </Modal.Header>
            <Modal.Content>
              <div data-testid="cloud-sync-resolving" className="ore-t2-col" style={{ gap: '1rem' }}>
                <Modal.Text>
                  {L('检测到本地设备存档与云端备份存在时间差，请选择要保留的版本：', 'Local and cloud saves differ. Choose which save to keep:')}
                </Modal.Text>
                <OptionPanel role="neutral80">
                  <Typography type="body">{L('本地设备存档（较新）', 'Local Device Save (Newer)')}</Typography>
                  <Typography type="captionShort" variant="dimmer">2026/12/27 13:55 · 42.6 MB</Typography>
                </OptionPanel>
                <OptionPanel role="neutral80">
                  <Typography type="body">{L('Xbox 云端备份', 'Xbox Cloud Backup')}</Typography>
                  <Typography type="captionShort" variant="dimmer">2026/12/27 12:10 · 41.8 MB</Typography>
                </OptionPanel>
              </div>
            </Modal.Content>
            <Modal.Buttons horizontal>
              <Button variant="primary" onClick={() => onNavigate?.('/main-menu')}>
                {L('保留本地存档', 'Use Local Save')}
              </Button>
              <Button variant="secondary" onClick={() => onNavigate?.('/main-menu')}>
                {L('恢复云端备份', 'Use Cloud Save')}
              </Button>
            </Modal.Buttons>
          </Modal>
        ) : state === 'Done' ? (
          <Modal contained>
            <Modal.Header onClose={() => onNavigate?.('/main-menu')}>
              {L('云端同步已完成', 'Cloud Sync Complete')}
            </Modal.Header>
            <Modal.Content center>
              <Icon name="Checkmark" color="#6cc349" width="3.2rem" height="3.2rem" />
              <Modal.Text center>
                {L('所有世界存档与配置已同步至最新版本。', 'All worlds and settings are up to date.')}
              </Modal.Text>
            </Modal.Content>
            <Modal.Buttons>
              <Button variant="primary" onClick={() => onNavigate?.('/main-menu')}>
                {L('继续', 'Continue')}
              </Button>
            </Modal.Buttons>
          </Modal>
        ) : state === 'Idle' ? (
          <Modal contained>
            <Modal.Header onClose={() => onNavigate?.('/main-menu')}>
              {L('云端存储空闲', 'Cloud Storage Idle')}
            </Modal.Header>
            <Modal.Content center>
              <Image src={ASSETS.cloudSyncIcon} width="4rem" height="4rem" imageRendering="pixelated" />
              <Modal.Text center>
                {L('云端同步服务已准备就绪，当前无待处理的存档上传任务。', 'Cloud storage is idle with no pending world uploads.')}
              </Modal.Text>
            </Modal.Content>
            <Modal.Buttons>
              <Button variant="primary" onClick={() => onNavigate?.('/main-menu')}>
                {L('返回主菜单', 'Back to Main Menu')}
              </Button>
            </Modal.Buttons>
          </Modal>
        ) : (
          <Modal contained>
            <Modal.Header hideCloseButton>{L('正在同步云端存档', 'Syncing Cloud Data')}</Modal.Header>
            <Modal.Content center>
              <Modal.Spinner label={L('正在从 Xbox 云存储拉取最新世界列表…', 'Fetching your latest worlds from Xbox Cloud Storage...')} />
              <ProgressBar percentage={58} tall fillColor="#8cb3ff" />
            </Modal.Content>
            <Modal.Buttons>
              <Button
                variant="secondary"
                data-testid="cloud-sync-cancel-button"
                onClick={() => onNavigate?.('/main-menu')}
              >
                {L('取消同步', 'Cancel')}
              </Button>
            </Modal.Buttons>
          </Modal>
        )}
      </div>
    </TemplateViewport>
  );
}

/* ==========================================================================
 * PART B: NEW PLAYER PATH FLOW (8 / 8 T2 Templates)
 * ========================================================================== */

function NppStepBar({ step }: { readonly step: number }): React.ReactElement {
  return (
    <div className="ore-t2-npp-stepbar" aria-label={`Step ${step} of 5`}>
      {[1, 2, 3, 4, 5].map((n) => (
        <div
          key={n}
          className={[
            'ore-t2-npp-step-dot',
            n < step ? 'is-done' : '',
            n === step ? 'is-current' : '',
          ]
            .filter(Boolean)
            .join(' ')}
        />
      ))}
    </div>
  );
}

/* 10. NewPlayerPathMode (`/new-player-path/mode`) */
export function NewPlayerPathModeTemplate({
  activeTab,
  mockPreset = 'default',
  inputMode = 'mouse',
  narrow = false,
  locale = 'zh_CN',
  onNavigate,
}: TemplateCommonProps): React.ReactElement {
  const L = makeL(locale);
  const playSound = useTemplateSound();
  const [selectedMode, setSelectedMode] = useState<'survival' | 'creative'>(
    activeTab === 'creative' ? 'creative' : 'survival',
  );

  useEffect(() => {
    if (activeTab === 'survival' || activeTab === 'creative') setSelectedMode(activeTab);
  }, [activeTab]);

  return (
    <TemplateViewport inputMode={inputMode} narrow={narrow} mockPreset={mockPreset}>
      <VanillaScreenLayout
        title={L('选择你的游戏模式', 'Choose Your Game Mode')}
        onBack={() => onNavigate?.('/pre-start/brand-moment/new-player-path')}
        footer={
          <div className="ore-t2-row" style={{ justifyContent: 'flex-end', width: '100%' }}>
            <Button
              variant="hero"
              Icon="ArrowRight"
              onClick={() => {
                playSound('random.click');
                onNavigate?.(
                  selectedMode === 'survival'
                    ? '/new-player-path/survival/difficulty'
                    : '/new-player-path/character-selector/1/0',
                );
              }}
            >
              {L('继续', 'Continue')}
            </Button>
          </div>
        }
      >
        <NppStepBar step={1} />
        <ScrollView inputMode={inputMode} style={{ flex: 1, height: '100%' }}>
          <div className="ore-t2-play-content" style={{ alignItems: 'center' }}>
            <Typography type="body" variant="dimmer" align="center">
              {L('你希望以哪种方式开启你的第一个 Minecraft 世界？', 'How would you like to start your very first Minecraft world?')}
            </Typography>

            <div className="ore-t2-npp-mode-grid">
              {[
                {
                  id: 'survival' as const,
                  title: L('生存模式', 'Survival'),
                  desc: L('探索生物群系、采集木石、制作工具并在夜晚抵御怪物。', 'Explore biomes, gather resources, craft tools, and survive the night.'),
                  img: ASSETS.modeSurvival,
                  tag: L('经典推荐', 'RECOMMENDED'),
                },
                {
                  id: 'creative' as const,
                  title: L('创造模式', 'Creative'),
                  desc: L('拥有无限方块、自由飞行且无生命威胁，尽情发挥你的想象力。', 'Unlimited blocks, free flight, and pure creative building.'),
                  img: ASSETS.modeCreative,
                  tag: L('自由建造', 'FREE BUILD'),
                },
              ].map((card) => {
                const selected = selectedMode === card.id;
                return (
                  <div
                    key={card.id}
                    className={['ore-t2-mode-card', selected ? 'is-selected' : ''].filter(Boolean).join(' ')}
                    onClick={() => {
                      playSound('random.click');
                      setSelectedMode(card.id);
                    }}
                  >
                    <Image src={card.img} aspectRatio="16:9" cover />
                    <div style={{ padding: '1.4rem', display: 'flex', flexDirection: 'column', gap: '0.6rem' }}>
                      <div className="ore-t2-row" style={{ justifyContent: 'space-between' }}>
                        <Typography type="header4A">{card.title}</Typography>
                        <Tag role={selected ? 'primaryTint' : 'neutral100'} bordered>
                          {card.tag}
                        </Tag>
                      </div>
                      <Typography type="bodySmall" variant="dimmer">
                        {card.desc}
                      </Typography>
                    </div>
                  </div>
                );
              })}
            </div>
          </div>
        </ScrollView>
      </VanillaScreenLayout>
    </TemplateViewport>
  );
}

/* 11. RedirectNewPlayerPath (`/new-player-path`) */
export function RedirectNewPlayerPathTemplate(props: TemplateCommonProps): React.ReactElement {
  return (
    <RedirectRouteTemplate
      {...props}
      sourceRoute="/new-player-path"
      targetRoute="/new-player-path/mode"
      titleZh="新手引导重定向"
      titleEn="New Player Path Redirect"
      preview={<NewPlayerPathModeTemplate {...props} activeTab="survival" />}
    />
  );
}

/* 12. NewPlayerPathTutorial (`/new-player-path/tutorial`) */
export function NewPlayerPathTutorialTemplate({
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
      <CenteredPageLayout
        title={L('新手生存指南', 'New Player Tutorial')}
        onBack={() => onNavigate?.('/new-player-path/mode')}
        align="center"
        centerContentVertically
        footer={
          <div className="ore-t2-row" style={{ gap: '1rem', width: '100%', justifyContent: 'flex-end' }}>
            <Button variant="secondary" onClick={() => onNavigate?.('/new-player-path/survival/difficulty')}>
              {L('跳过引导', 'Skip Tutorial')}
            </Button>
            <Button
              variant="primary"
              onClick={() => {
                playSound('random.click');
                onNavigate?.('/new-player-path/survival/difficulty');
              }}
            >
              {L('开启新手提示', 'Enable Guided Tips')}
            </Button>
          </div>
        }
      >
        <Image src={ASSETS.survivalTutorial} width="100%" aspectRatio="16:9" cover style={{ maxHeight: '18rem' }} />
        <Spacing size={2} />
        <Typography type="header5A" align="center">
          {L('这是你第一次游玩 Minecraft 吗？', 'Is this your first time playing Minecraft?')}
        </Typography>
        <Spacing size={1} />
        <Typography type="bodySmall" variant="dimmer" align="center">
          {L(
            '开启新手引导后，游戏将在前期提示你如何砍树、制作工作台并建造第一座庇护所。',
            'With guided tips enabled, you will see helpful hints on chopping wood, crafting, and building shelter.',
          )}
        </Typography>
      </CenteredPageLayout>
    </TemplateViewport>
  );
}

/* 13. NewPlayerPathSurvivalDifficulty (`/new-player-path/survival/difficulty`) */
export function NewPlayerPathSurvivalDifficultyTemplate({
  activeTab,
  mockPreset = 'default',
  inputMode = 'mouse',
  narrow = false,
  locale = 'zh_CN',
  onNavigate,
}: TemplateCommonProps): React.ReactElement {
  const L = makeL(locale);
  const playSound = useTemplateSound();
  const [diff, setDiff] = useState<'peaceful' | 'easy' | 'normal' | 'hard'>(
    activeTab === 'peaceful' || activeTab === 'easy' || activeTab === 'hard' ? activeTab : 'normal',
  );

  useEffect(() => {
    if (activeTab === 'peaceful' || activeTab === 'easy' || activeTab === 'normal' || activeTab === 'hard') {
      setDiff(activeTab);
    }
  }, [activeTab]);

  const diffs = [
    { id: 'peaceful' as const, title: L('和平', 'Peaceful'), desc: L('无敌对怪物，生命自动回复，适合轻松探索。', 'No hostile mobs and automatic health regeneration.'), img: ASSETS.diffPeaceful },
    { id: 'easy' as const, title: L('简单', 'Easy'), desc: L('怪物伤害较低，适合刚接触生存模式的玩家。', 'Lower monster damage, ideal for new survivors.'), img: ASSETS.diffEasy },
    { id: 'normal' as const, title: L('普通', 'Normal'), desc: L('经典 Minecraft 生存平衡体验（推荐）。', 'The classic balanced Minecraft survival challenge.'), img: ASSETS.diffNormal },
    { id: 'hard' as const, title: L('困难', 'Hard'), desc: L('敌人极具威胁、饥饿会消耗生命值，适合硬核玩家。', 'Stronger foes and higher stakes for veterans.'), img: ASSETS.diffHard },
  ];

  return (
    <TemplateViewport inputMode={inputMode} narrow={narrow} mockPreset={mockPreset}>
      <VanillaScreenLayout
        title={L('选择生存难度', 'Select Survival Difficulty')}
        onBack={() => onNavigate?.('/new-player-path/mode')}
        footer={
          <div className="ore-t2-row" style={{ justifyContent: 'flex-end', width: '100%' }}>
            <Button
              variant="hero"
              Icon="ArrowRight"
              onClick={() => {
                playSound('random.click');
                onNavigate?.('/new-player-path/character-selector/0/2');
              }}
            >
              {L('继续', 'Continue')}
            </Button>
          </div>
        }
      >
        <NppStepBar step={2} />
        <ScrollView inputMode={inputMode} style={{ flex: 1, height: '100%' }}>
          <div className="ore-t2-world-form-stack">
            {diffs.map((d) => {
              const selected = diff === d.id;
              return (
                <Card
                  key={d.id}
                  role={selected ? 'primary' : 'neutral80'}
                  onClick={() => setDiff(d.id)}
                >
                  <div className="ore-t2-row" style={{ padding: '1rem', gap: '1.2rem' }}>
                    <Image
                      src={d.img}
                      width="8.8rem"
                      height="5rem"
                      cover
                      style={{ border: '0.2rem solid #1e1e1f', flex: '0 0 auto' }}
                    />
                    <div style={{ flex: 1 }}>
                      <Typography type="header5B" role={selected ? 'primary' : 'neutral'}>
                        {d.title}
                      </Typography>
                      <Typography type="captionShort" variant="dimmer" role={selected ? 'primary' : 'neutral'}>
                        {d.desc}
                      </Typography>
                    </div>
                    {selected && <Icon name="Checkmark" role="primary" />}
                  </div>
                </Card>
              );
            })}
          </div>
        </ScrollView>
      </VanillaScreenLayout>
    </TemplateViewport>
  );
}

/* 14. NewPlayerPathCharacterSelector (`/new-player-path/character-selector/:mode/:difficulty`) */
export function NewPlayerPathCharacterSelectorTemplate({
  mockPreset = 'default',
  inputMode = 'mouse',
  narrow = false,
  locale = 'zh_CN',
  onNavigate,
}: TemplateCommonProps): React.ReactElement {
  const L = makeL(locale);
  const playSound = useTemplateSound();
  const [selectedCharId, setSelectedCharId] = useState(STARTER_CHARACTERS[0].id);

  const selectedChar =
    STARTER_CHARACTERS.find((c) => c.id === selectedCharId) ?? STARTER_CHARACTERS[0];

  return (
    <TemplateViewport inputMode={inputMode} narrow={narrow} mockPreset={mockPreset}>
      <VanillaScreenLayout
        title={L('选择你的初始角色', 'Choose Your Starter Character')}
        onBack={() => onNavigate?.('/new-player-path/survival/difficulty')}
        navbarRight={
          <Button variant="secondary" onClick={() => onNavigate?.('/new-player-path/0/2/touch-control-selection')}>
            {L('跳过', 'Skip')}
          </Button>
        }
        footer={
          <div className="ore-t2-row" style={{ justifyContent: 'flex-end', width: '100%' }}>
            <Button
              variant="hero"
              Icon="ArrowRight"
              data-testid="character-selector-next"
              onClick={() => {
                playSound('random.click');
                onNavigate?.('/new-player-path/0/2/touch-control-selection');
              }}
            >
              {L('下一步', 'Next')}
            </Button>
          </div>
        }
      >
        <NppStepBar step={3} />
        <ScrollView inputMode={inputMode} style={{ flex: 1, height: '100%' }}>
          <div className="ore-t2-play-content">
            <div className="ore-t2-char-layout">
              <div className="ore-t2-char-stage">
                <img
                  src={selectedChar.dollSrc}
                  alt={selectedChar.name}
                  style={{ height: '18rem', objectFit: 'contain', imageRendering: 'pixelated' }}
                />
                <Typography type="header4A">{selectedChar.name}</Typography>
                <Tag role="primaryTint" bordered align="center">
                  {L(selectedChar.tagZh, selectedChar.tagEn)}
                </Tag>
              </div>

              <div className="ore-t2-char-grid">
                {STARTER_CHARACTERS.map((char) => {
                  const selected = char.id === selectedChar.id;
                  return (
                    <button
                      key={char.id}
                      type="button"
                      className={['ore-t2-char-tile', selected ? 'is-selected' : ''].filter(Boolean).join(' ')}
                      onClick={() => {
                        playSound('random.click');
                        setSelectedCharId(char.id);
                      }}
                    >
                      <img
                        src={char.thumbSrc}
                        alt={char.name}
                        style={{ width: '5.2rem', height: '5.2rem', imageRendering: 'pixelated' }}
                      />
                      <Typography type="captionShort">{char.name}</Typography>
                    </button>
                  );
                })}
              </div>
            </div>
          </div>
        </ScrollView>
      </VanillaScreenLayout>
    </TemplateViewport>
  );
}

/* 15. NewPlayerPathTouchControlSelection (`/new-player-path/:mode/:difficulty/touch-control-selection`) */
export function NewPlayerPathTouchControlSelectionTemplate({
  activeTab,
  mockPreset = 'default',
  inputMode = 'touch',
  narrow = false,
  locale = 'zh_CN',
  onNavigate,
}: TemplateCommonProps): React.ReactElement {
  const L = makeL(locale);
  const playSound = useTemplateSound();
  const mapScheme = (t?: string): TouchControlSchemeId =>
    t === 'TOUCH' ? 'touch' : t === 'CLASSIC' ? 'classic' : 'crosshair';
  const [scheme, setScheme] = useState<TouchControlSchemeId>(() => mapScheme(activeTab));

  useEffect(() => {
    if (activeTab) setScheme(mapScheme(activeTab));
  }, [activeTab]);

  return (
    <TemplateViewport inputMode={inputMode} narrow={narrow} mockPreset={mockPreset}>
      <VanillaScreenLayout
        title={L('选择触控操作方式', 'Choose Touch Controls')}
        onBack={() => onNavigate?.('/new-player-path/character-selector/0/2')}
        navbarRight={
          <Button variant="secondary" onClick={() => onNavigate?.('/new-player-path/sign-in/0/2')}>
            {L('跳过', 'Skip')}
          </Button>
        }
        footer={
          <div className="ore-t2-row" style={{ justifyContent: 'flex-end', width: '100%' }}>
            <Button
              variant="hero"
              Icon="ArrowRight"
              onClick={() => {
                playSound('random.click');
                onNavigate?.('/new-player-path/sign-in/0/2');
              }}
            >
              {L('继续', 'Continue')}
            </Button>
          </div>
        }
      >
        <NppStepBar step={4} />
        <ScrollView inputMode={inputMode} style={{ flex: 1, height: '100%' }}>
          <div className="ore-t2-world-form-stack">
            <VideoPreview value={scheme} onChange={setScheme} />
          </div>
        </ScrollView>
      </VanillaScreenLayout>
    </TemplateViewport>
  );
}

/* 16. NewPlayerPathSignIn (`/new-player-path/sign-in/:mode/:difficulty`) */
export function NewPlayerPathSignInTemplate({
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
      <VanillaScreenLayout
        title={L('登录以保存你的冒险进度', 'Sign In to Save Progress')}
        onBack={() => onNavigate?.('/new-player-path/0/2/touch-control-selection')}
        navbarRight={
          <Button variant="secondary" onClick={() => onNavigate?.('/new-player-path/summary/0/2')}>
            {L('跳过', 'Skip')}
          </Button>
        }
      >
        <NppStepBar step={5} />
        <CenteredPageLayout
          disableBackButton
          align="center"
          centerContentVertically
          footer={
            <div className="ore-t2-row" style={{ gap: '1rem', width: '100%', justifyContent: 'flex-end' }}>
              <Button variant="secondary" onClick={() => onNavigate?.('/new-player-path/summary/0/2')}>
                {L('稍后登录', 'Skip for Now')}
              </Button>
              <Button
                variant="primary"
                onClick={() => {
                  playSound('random.click');
                  onNavigate?.('/new-player-path/summary/0/2');
                }}
              >
                {L('免费登录 Microsoft 账户', 'Sign In for Free')}
              </Button>
            </div>
          }
        >
          <div className="ore-t2-row" style={{ gap: '1rem', justifyContent: 'center', flexWrap: 'wrap' }}>
            <Image src={ASSETS.signInFriendsPng} width="14rem" aspectRatio="16:9" cover />
            <Image src={ASSETS.signInAchievementsPng} width="14rem" aspectRatio="16:9" cover />
            <Image src={ASSETS.signInSavePurchasesPng} width="14rem" aspectRatio="16:9" cover />
          </div>
          <Spacing size={2} />
          <Typography type="header5A" align="center">
            {L('跨设备畅玩并解锁成就与好友联机', 'Play with Friends & Unlock Achievements')}
          </Typography>
          <Spacing size={1} />
          <Typography type="bodySmall" variant="dimmer" align="center">
            {L(
              '使用免费的 Microsoft 账户，你可以将市场购买内容与角色装扮同步至所有平台。',
              'Use a free Microsoft Account to sync Marketplace content and skins across all platforms.',
            )}
          </Typography>
        </CenteredPageLayout>
      </VanillaScreenLayout>
    </TemplateViewport>
  );
}

/* 17. NewPlayerPathSummary (`/new-player-path/summary/:mode/:difficulty`) */
export function NewPlayerPathSummaryTemplate({
  mockPreset = 'default',
  inputMode = 'mouse',
  narrow = false,
  locale = 'zh_CN',
  onNavigate,
}: TemplateCommonProps): React.ReactElement {
  const L = makeL(locale);
  const playSound = useTemplateSound();
  const [starterWorldName, setStarterWorldName] = useState(L('我的第一次冒险', 'My First Adventure'));

  return (
    <TemplateViewport inputMode={inputMode} narrow={narrow} mockPreset={mockPreset}>
      <VanillaScreenLayout
        title={L('准备开启你的世界！', 'Ready to Play!')}
        onBack={() => onNavigate?.('/new-player-path/sign-in/0/2')}
        footer={
          <div className="ore-t2-row" style={{ justifyContent: 'flex-end', width: '100%' }}>
            <SemanticTokenProvider collection="vanilla">
              <Button
                variant="hero"
                Icon="Play"
                data-testid="play-minecraft"
                onClick={() => {
                  playSound('random.click');
                  onNavigate?.('/play/all');
                }}
              >
                {L('开始游玩 Minecraft', 'Play Minecraft')}
              </Button>
            </SemanticTokenProvider>
          </div>
        }
      >
        <NppStepBar step={5} />
        <ScrollView inputMode={inputMode} style={{ flex: 1, height: '100%' }}>
          <div className="ore-t2-world-form-stack">
            <OptionPanel role="neutral80">
              <div className="ore-t2-row" style={{ gap: '1.6rem', flexWrap: 'wrap' }}>
                <Image
                  src={ASSETS.steveIsland}
                  width="22rem"
                  aspectRatio="16:9"
                  cover
                  style={{ border: '0.2rem solid #1e1e1f' }}
                />
                <div className="ore-t2-col" style={{ flex: 1, minWidth: '20rem', gap: '0.6rem' }}>
                  <Typography type="header4A">{L('你的初始世界配置', 'Your Starter World')}</Typography>
                  <div className="ore-t2-row" style={{ gap: '0.6rem', flexWrap: 'wrap' }}>
                    <Tag role="primaryTint" bordered>{L('模式：生存', 'Mode: Survival')}</Tag>
                    <Tag role="informative" bordered>{L('难度：普通', 'Difficulty: Normal')}</Tag>
                    <Tag role="neutral100" bordered>{L('角色：Steve', 'Hero: Steve')}</Tag>
                  </div>
                  <Typography type="bodySmall" variant="dimmer">
                    {L(
                      '所有设定都可以在进入游戏后的“编辑世界”菜单中随时修改。',
                      'All choices can be adjusted anytime later inside Edit World.',
                    )}
                  </Typography>
                </div>
              </div>
            </OptionPanel>

            <TextField
              label={L('初始世界名称', 'Starter World Name')}
              value={starterWorldName}
              onChange={setStarterWorldName}
              role="neutral90"
            />
          </div>
        </ScrollView>
      </VanillaScreenLayout>
    </TemplateViewport>
  );
}
