import React, { useEffect, useState } from 'react';
import {
  AnimatedGifImage,
  BackButton,
  Button,
  CenteredPageLayout,
  CheckboxRow,
  Icon,
  MenuButton,
  OptionPanel,
  PanelWithAction,
  PlayerAvatar,
  Spacing,
  Switch,
  Typography,
  VanillaScreenLayout,
} from '../../components/menus_core';
import {
  Banner,
  EmptyStateMessage,
  HeroMediaCard,
  InputLegend,
  LoadingSpinner,
  Modal,
  NavigationBar,
  ScrollView,
  SettingsSectionHeader,
  Tag,
  WideAnnouncementModal,
} from '../../components/menus_containers';
import type { T2TemplateRenderContext } from '../types';
import {
  HBUI_ASSETS,
  L,
  SystemScreenFrame,
  useSysSound,
  useTransientToast,
} from './shared';

/* ==================== 1. MsaProfile (msa_profile) ==================== */

export function MsaProfileScreen({
  ctx,
}: {
  readonly ctx: T2TemplateRenderContext;
}): React.ReactElement {
  const playSound = useSysSound();
  const { message: toastMsg, showToast } = useTransientToast();

  return (
    <SystemScreenFrame ctx={ctx}>
      <div
        className="ore-sys-centered-overlay-stage"
        style={{ backgroundImage: `url("${HBUI_ASSETS.backgroundMain}")` }}
      >
        <div className="ore-sys-centered-overlay-scrim" />
        <div style={{ position: 'relative', zIndex: 2, width: '100%', maxWidth: '52rem' }}>
          <CenteredPageLayout
            title={L(ctx, 'Microsoft 账户资料', 'Microsoft Account Profile')}
            narrow={ctx.narrow}
            align="center"
            onBack={() => ctx.onNavigate?.('/play/all')}
            footer={
              <Button
                variant="hero"
                fullWidth
                onClick={() => {
                  playSound('random.click');
                  showToast(L(ctx, '欢迎回来，SteveBuilder！', 'Welcome back, SteveBuilder!'));
                  ctx.onNavigate?.('/play/all');
                }}
              >
                {L(ctx, '开始游戏', "Let's Play")}
              </Button>
            }
          >
            {ctx.mockPreset === 'empty' ? (
              <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', gap: '1.2rem', padding: '2.4rem 0' }}>
                <LoadingSpinner sizeRem={3} />
                <Typography type="body" variant="dimmer">
                  {L(ctx, '正在加载 Xbox 个人资料信息...', 'Loading Xbox profile information...')}
                </Typography>
              </div>
            ) : ctx.mockPreset === 'error' ? (
              <EmptyStateMessage
                borderless
                title={L(ctx, '出错了', 'Something Went Wrong')}
                text={L(ctx, '无法访问 MSA 个人资料信息。', 'Unable to access MSA profile information.')}
                imgSrc={HBUI_ASSETS.signedOut}
              />
            ) : (
              <div className="ore-sys-msa-hero">
                <PlayerAvatar
                  src={HBUI_ASSETS.steveThumb}
                  variant="jumbo"
                  status="online"
                  identityBadge="xbox"
                />
                <Typography type="header3">
                  {L(ctx, '欢迎，SteveBuilder！', 'Welcome, SteveBuilder!')}
                </Typography>
                <div className="ore-sys-gamerscore-pill">
                  <Icon name="Gamerscore" width="1.8rem" height="1.8rem" color="#6cc349" />
                  <span>{L(ctx, '玩家分数：14,250', 'Gamerscore: 14,250')}</span>
                </div>
                <Typography type="captionLong" variant="dimmer" align="center">
                  {L(
                    ctx,
                    '你已使用 Xbox 简介连接到《Minecraft》。请在 http://aka.ms/accountsettings 更改你的 Xbox 设置并了解更多内容。Microsoft 服务协议和隐私声明将适用于此处。',
                    'You are connected to Minecraft with your Xbox profile. Change settings at aka.ms/accountsettings. Microsoft Services Agreement and Privacy Statement apply.',
                  )}
                </Typography>
              </div>
            )}
          </CenteredPageLayout>
        </div>
        {toastMsg && <div className="ore-sys-toast-banner">{toastMsg}</div>}
      </div>
    </SystemScreenFrame>
  );
}

/* ==================== 2-6. Contextual Sign-In Gates ==================== */

interface ContextualSignInProps {
  readonly ctx: T2TemplateRenderContext;
  readonly headerZh: string;
  readonly headerEn: string;
  readonly promptZh: string;
  readonly promptEn: string;
  readonly laterZh: string;
  readonly laterEn: string;
  readonly gifSrc: string;
  readonly stillSrc: string;
  readonly bullets?: ReadonlyArray<{ readonly zh: string; readonly en: string }>;
  readonly footerNoteZh?: string;
  readonly footerNoteEn?: string;
}

function ContextualSignInGate({
  ctx,
  headerZh,
  headerEn,
  promptZh,
  promptEn,
  laterZh,
  laterEn,
  gifSrc,
  stillSrc,
  bullets,
  footerNoteZh,
  footerNoteEn,
}: ContextualSignInProps): React.ReactElement {
  const playSound = useSysSound();
  const { message: toastMsg, showToast } = useTransientToast();
  const [signingIn, setSigningIn] = useState(false);

  const handleSignIn = (): void => {
    playSound('random.click');
    setSigningIn(true);
    window.setTimeout(() => {
      setSigningIn(false);
      showToast(L(ctx, 'Microsoft 账户登录成功', 'Signed in to Microsoft Account'));
      ctx.onNavigate?.('/msa-profile');
    }, 650);
  };

  return (
    <SystemScreenFrame ctx={ctx}>
      <div
        className="ore-sys-centered-overlay-stage"
        style={{ backgroundImage: `url("${HBUI_ASSETS.backgroundMain}")` }}
      >
        <div className="ore-sys-centered-overlay-scrim" />
        <div style={{ position: 'relative', zIndex: 2, width: '100%', maxWidth: '52rem' }}>
          <Modal contained overlay={false}>
            <Modal.Header onClose={() => ctx.onNavigate?.('/play/all')}>
              {L(ctx, headerZh, headerEn)}
            </Modal.Header>
            <Modal.Content center>
              <div style={{ width: '100%', maxWidth: '38rem', border: '0.2rem solid #1e1e1f', overflow: 'hidden', backgroundColor: '#1e1e1f' }}>
                <AnimatedGifImage
                  gifSrc={gifSrc}
                  imageSrc={stillSrc}
                  aspectRatio="16:9"
                />
              </div>
              <Typography type="body" align="center">
                {L(ctx, promptZh, promptEn)}
              </Typography>
              {bullets && bullets.length > 0 && (
                <div style={{ width: '100%', textAlign: 'left' }}>
                  <Typography.List
                    type="captionLong"
                    items={bullets.map((b) => L(ctx, b.zh, b.en))}
                  />
                </div>
              )}
              {footerNoteZh && (
                <Typography type="captionShort" variant="dimmer" align="center">
                  {L(ctx, footerNoteZh, footerNoteEn ?? footerNoteZh)}
                </Typography>
              )}
              {signingIn && <Modal.Spinner label={L(ctx, '正在登录 Microsoft 账户...', 'Signing in...')} />}
            </Modal.Content>
            <Modal.Buttons horizontal={!ctx.narrow}>
              <Button variant="primary" fullWidth disabled={signingIn} onClick={handleSignIn}>
                {L(ctx, '立即登录', 'Sign In Now')}
              </Button>
              <Button
                variant="secondary"
                fullWidth
                disabled={signingIn}
                onClick={() => ctx.onNavigate?.('/play/all')}
              >
                {L(ctx, laterZh, laterEn)}
              </Button>
            </Modal.Buttons>
          </Modal>
        </div>
        {toastMsg && <div className="ore-sys-toast-banner">{toastMsg}</div>}
      </div>
    </SystemScreenFrame>
  );
}

export function SignInAchievementsScreen({
  ctx,
}: {
  readonly ctx: T2TemplateRenderContext;
}): React.ReactElement {
  return (
    <ContextualSignInGate
      ctx={ctx}
      headerZh="获得成就"
      headerEn="Earn Achievements"
      promptZh="登录或免费注册以开始获取成就。"
      promptEn="Sign in or sign up for free to start earning Achievements."
      laterZh="过一会吧"
      laterEn="Maybe Later"
      gifSrc={HBUI_ASSETS.signInAchievementsGif}
      stillSrc={HBUI_ASSETS.signInAchievementsStill}
    />
  );
}

export function SignInAddFriendScreen({
  ctx,
}: {
  readonly ctx: T2TemplateRenderContext;
}): React.ReactElement {
  return (
    <ContextualSignInGate
      ctx={ctx}
      headerZh="在其他平台上查找好友"
      headerEn="Find Friends Across Platforms"
      promptZh="登录或免费注册以与其他平台上的好友联机。"
      promptEn="Sign in or sign up for free to play with friends across platforms."
      laterZh="以后再说"
      laterEn="Not Now"
      gifSrc={HBUI_ASSETS.signInFriendsGif}
      stillSrc={HBUI_ASSETS.signInFriendsStill}
    />
  );
}

export function SignInDressingRoomScreen({
  ctx,
}: {
  readonly ctx: T2TemplateRenderContext;
}): React.ReactElement {
  return (
    <ContextualSignInGate
      ctx={ctx}
      headerZh="酷炫角色！"
      headerEn="Awesome Character!"
      promptZh="登录或免费注册以保存跨设备和平台创建的角色。"
      promptEn="Sign in or sign up for free to save custom characters across devices and platforms."
      laterZh="过一会吧"
      laterEn="Maybe Later"
      gifSrc={HBUI_ASSETS.signInPurchasesGif}
      stillSrc={HBUI_ASSETS.signInPurchasesStill}
    />
  );
}

export function SignInMarketplaceScreen({
  ctx,
}: {
  readonly ctx: T2TemplateRenderContext;
}): React.ReactElement {
  return (
    <ContextualSignInGate
      ctx={ctx}
      headerZh="欢迎来到市场！"
      headerEn="Welcome to Marketplace!"
      promptZh="登录或免费注册以将购买物品保存到您的账号中，方便随时使用。"
      promptEn="Sign in or sign up for free to save purchases to your account so they are always available."
      laterZh="过一会吧"
      laterEn="Maybe Later"
      gifSrc={HBUI_ASSETS.signInPurchasesGif}
      stillSrc={HBUI_ASSETS.signInPurchasesStill}
    />
  );
}

const LAUNCH_SIGN_IN_BULLETS = [
  { zh: '解锁成就并跟踪进度', en: 'Unlock achievements and track progress' },
  { zh: '与多个平台的好友或在 Realm 上进行交流和玩游戏', en: 'Play and chat with cross-platform friends or on Realms' },
  { zh: '加入数百名其他玩家，享受独特的服务器体验', en: 'Join hundreds of players on featured multiplayer servers' },
  { zh: '在多个平台上访问你的市场内容和角色', en: 'Access Marketplace content and characters across devices' },
] as const;

export function SignInWorldsFriendsServersScreen({
  ctx,
}: {
  readonly ctx: T2TemplateRenderContext;
}): React.ReactElement {
  return (
    <ContextualSignInGate
      ctx={ctx}
      headerZh="欢迎来到《我的世界》！"
      headerEn="Welcome to Minecraft!"
      promptZh="立即使用您的 Microsoft 帐户登录以解锁各种功能，包括："
      promptEn="Sign in with your Microsoft Account now to unlock features including:"
      laterZh="过一会吧"
      laterEn="Maybe Later"
      gifSrc={HBUI_ASSETS.signInLaunchGif}
      stillSrc={HBUI_ASSETS.signInLaunchStill}
      bullets={LAUNCH_SIGN_IN_BULLETS}
      footerNoteZh="没有 Microsoft 帐户？立即免费创建一个！"
      footerNoteEn="Don't have a Microsoft account? Create one for free!"
    />
  );
}

/* ==================== 7. FirstTimeSignIn (first_time_sign_in) ==================== */

export function FirstTimeSignInScreen({
  ctx,
}: {
  readonly ctx: T2TemplateRenderContext;
}): React.ReactElement {
  const playSound = useSysSound();
  const [signingIn, setSigningIn] = useState(false);
  const [errorOpen, setErrorOpen] = useState(ctx.mockPreset === 'error');

  useEffect(() => {
    setErrorOpen(ctx.mockPreset === 'error');
  }, [ctx.mockPreset]);

  return (
    <SystemScreenFrame ctx={ctx}>
      <div
        className="ore-sys-ftsi-shell"
        style={{ backgroundImage: `url("${HBUI_ASSETS.backgroundMain}")` }}
      >
        <div className="ore-sys-centered-overlay-scrim" />
        <div
          className={['ore-sys-ftsi-content', ctx.narrow ? 'is-narrow' : ''].filter(Boolean).join(' ')}
        >
          <div className="ore-sys-ftsi-hero-frame">
            <AnimatedGifImage
              gifSrc={HBUI_ASSETS.signInLaunchGif}
              imageSrc={HBUI_ASSETS.signInLaunchStill}
              aspectRatio="16:9"
            />
          </div>

          <div className="ore-sys-ftsi-card">
            <Tag role="primaryTint" bordered>
              Microsoft Account
            </Tag>
            <Typography type="header2">
              {L(ctx, '欢迎来到《我的世界》！', 'Welcome to Minecraft!')}
            </Typography>
            <Typography type="body">
              {L(
                ctx,
                '立即使用您的 Microsoft 帐户登录以解锁各种功能，包括：',
                'Sign in with your Microsoft Account to unlock all features:',
              )}
            </Typography>
            <Typography.List
              type="captionLong"
              items={LAUNCH_SIGN_IN_BULLETS.map((b) => L(ctx, b.zh, b.en))}
            />
            <div style={{ display: 'flex', flexDirection: ctx.narrow ? 'column' : 'row', gap: '1rem', marginTop: '0.6rem' }}>
              <Button
                variant="hero"
                fullWidth
                disabled={signingIn}
                onClick={() => {
                  playSound('random.click');
                  setSigningIn(true);
                  window.setTimeout(() => {
                    setSigningIn(false);
                    ctx.onNavigate?.('/msa-profile');
                  }, 700);
                }}
              >
                {signingIn ? L(ctx, '正在登录...', 'Signing In...') : L(ctx, '立即登录', 'Sign In Now')}
              </Button>
              <Button
                variant="secondary"
                fullWidth
                disabled={signingIn}
                onClick={() => ctx.onNavigate?.('/play/all')}
              >
                {L(ctx, '以后再说', 'Not Now')}
              </Button>
            </div>
            <Typography type="captionShort" variant="dimmer">
              {L(ctx, '没有 Microsoft 帐户？立即免费创建一个！', "Don't have a Microsoft account? Create one free!")}
            </Typography>
          </div>
        </div>

        <InputLegend
          contained
          inputMode={ctx.inputMode}
          left={[
            { button: 'A', label: L(ctx, '选择', 'Select') },
            { button: 'B', label: L(ctx, '以后再说', 'Later') },
          ]}
        />

        <Modal contained open={errorOpen} onOverlayClick={() => setErrorOpen(false)} role="destructive">
          <Modal.Header role="destructive" onClose={() => setErrorOpen(false)}>
            {L(ctx, '登录失败', 'Sign-In Failed')}
          </Modal.Header>
          <Modal.Content center>
            <Modal.Text center>
              {L(ctx, '登录时发生错误，请检查网络或沙盒设置后重试。', 'An error occurred while signing in. Please try again.')}
            </Modal.Text>
          </Modal.Content>
          <Modal.Buttons>
            <Button variant="primary" fullWidth onClick={() => setErrorOpen(false)}>
              {L(ctx, '关闭', 'Close')}
            </Button>
          </Modal.Buttons>
        </Modal>
      </div>
    </SystemScreenFrame>
  );
}

/* ==================== 8. AccountUnlink (account_unlink) ==================== */

export function AccountUnlinkScreen({
  ctx,
}: {
  readonly ctx: T2TemplateRenderContext;
}): React.ReactElement {
  const playSound = useSysSound();
  const [step, setStep] = useState<'confirm' | 'progress' | 'success' | 'fail'>(
    ctx.mockPreset === 'error' ? 'fail' : 'confirm',
  );
  const [ackChecked, setAckChecked] = useState(false);

  useEffect(() => {
    setStep(ctx.mockPreset === 'error' ? 'fail' : 'confirm');
  }, [ctx.mockPreset]);

  const startUnlink = (): void => {
    playSound('random.click');
    setStep('progress');
    window.setTimeout(() => {
      setStep(ctx.mockPreset === 'error' ? 'fail' : 'success');
    }, 850);
  };

  return (
    <SystemScreenFrame ctx={ctx}>
      <div
        className="ore-sys-centered-overlay-stage"
        style={{ backgroundImage: `url("${HBUI_ASSETS.backgroundMain}")` }}
      >
        <div className="ore-sys-centered-overlay-scrim" />
        <div style={{ position: 'relative', zIndex: 2, width: '100%', maxWidth: '52rem' }}>
          {step === 'confirm' && (
            <Modal contained overlay={false}>
              <Modal.Header onClose={() => ctx.onNavigate?.('/oreui-settings/account')}>
                {L(ctx, '你确定吗？', 'Are You Sure?')}
              </Modal.Header>
              <Modal.Content>
                <Modal.Paragraphs
                  paragraphs={[
                    L(
                      ctx,
                      '账号取消关联警告：解除 Microsoft 账户绑定后，您将无法访问与此账户关联的 Realms、市场购买内容与跨平台好友。',
                      'Account Unlink Warning: Unlinking removes access to Realms, Marketplace purchases, and cross-platform friends.',
                    ),
                    L(
                      ctx,
                      '账号关联详细信息：您的平台账号（SteveBuilder）将恢复为未绑定状态，随时可重新登录。',
                      'Account Link Details: Your platform profile (SteveBuilder) will revert to unlinked state.',
                    ),
                    L(
                      ctx,
                      '如果您了解上述内容，但仍想取消关联您的账号，请选择下面的“取消链接”。',
                      'If you understand and still wish to unlink, select Unlink below.',
                    ),
                  ]}
                />
                <CheckboxRow
                  small
                  value={ackChecked}
                  onChange={setAckChecked}
                  title={L(ctx, '我已了解取消关联的后果', 'I understand the consequences of unlinking')}
                />
              </Modal.Content>
              <Modal.Buttons horizontal>
                <Button variant="destructive" disabled={!ackChecked} onClick={startUnlink}>
                  {L(ctx, '取消链接', 'Unlink')}
                </Button>
                <Button variant="secondary" onClick={() => ctx.onNavigate?.('/oreui-settings/account')}>
                  {L(ctx, '取消', 'Cancel')}
                </Button>
              </Modal.Buttons>
            </Modal>
          )}

          {step === 'progress' && (
            <Modal contained overlay={false}>
              <Modal.Header hideCloseButton>
                {L(ctx, '正在取消关联账号', 'Unlinking Account')}
              </Modal.Header>
              <Modal.Content center>
                <Modal.Spinner label={L(ctx, '正在安全断开 Xbox Live 会话...', 'Disconnecting Xbox Live session...')} />
              </Modal.Content>
            </Modal>
          )}

          {step === 'success' && (
            <Modal contained overlay={false}>
              <Modal.Header onClose={() => ctx.onNavigate?.('/oreui-settings/account')}>
                {L(ctx, '取消关联成功', 'Unlink Successful')}
              </Modal.Header>
              <Modal.Content center>
                <Icon name="Checkmark" width="3rem" height="3rem" color="#6cc349" />
                <Modal.Text center>{L(ctx, '您的账号已取消关联。', 'Your account has been unlinked.')}</Modal.Text>
              </Modal.Content>
              <Modal.Buttons>
                <Button variant="primary" fullWidth onClick={() => setStep('confirm')}>
                  {L(ctx, '好的', 'OK')}
                </Button>
              </Modal.Buttons>
            </Modal>
          )}

          {step === 'fail' && (
            <Modal contained overlay={false} role="destructive">
              <Modal.Header role="destructive" onClose={() => setStep('confirm')}>
                {L(ctx, '出错了', 'Something Went Wrong')}
              </Modal.Header>
              <Modal.Content center>
                <Icon name="Warning" width="3rem" height="3rem" color="#ff8080" />
                <Modal.Text center>
                  {L(ctx, '您的账户无法取消链接。是否查看一下您的互联网连接？', 'Unable to unlink your account. Please check your internet connection.')}
                </Modal.Text>
              </Modal.Content>
              <Modal.Buttons horizontal>
                <Button variant="primary" onClick={startUnlink}>
                  {L(ctx, '重试', 'Retry')}
                </Button>
                <Button variant="secondary" onClick={() => setStep('confirm')}>
                  {L(ctx, '好的', 'OK')}
                </Button>
              </Modal.Buttons>
            </Modal>
          )}
        </div>
      </div>
    </SystemScreenFrame>
  );
}

/* ==================== 9. AnnouncementModal (announcement_modal — 7 Variants) ==================== */

const ANNOUNCEMENT_VARIANTS = [
  'ImageText',
  'ImageThumbnailCTA',
  'HeroImageCTA',
  'HeroImageCTA_RealmsLink',
  'ShowcaseAnnouncementCTA',
  'ShowcaseAnnouncementNoCTA',
  'GameDrop',
] as const;

type AnnouncementVariant = (typeof ANNOUNCEMENT_VARIANTS)[number];

export function AnnouncementModalScreen({
  ctx,
}: {
  readonly ctx: T2TemplateRenderContext;
}): React.ReactElement {
  const playSound = useSysSound();
  const { message: toastMsg, showToast } = useTransientToast();

  const resolveAnn = (v?: string): AnnouncementVariant =>
    ANNOUNCEMENT_VARIANTS.includes(v as AnnouncementVariant)
      ? (v as AnnouncementVariant)
      : 'GameDrop';

  const [variant, setVariant] = useState<AnnouncementVariant>(() => resolveAnn(ctx.variant));

  useEffect(() => {
    if (ctx.variant) setVariant(resolveAnn(ctx.variant));
  }, [ctx.variant]);

  const bannerByVariant: Record<AnnouncementVariant, string> = {
    ImageText: HBUI_ASSETS.worldVibrant,
    ImageThumbnailCTA: HBUI_ASSETS.mppBanner,
    HeroImageCTA: HBUI_ASSETS.celebrationWorld,
    HeroImageCTA_RealmsLink: HBUI_ASSETS.realmsPlusBanner,
    ShowcaseAnnouncementCTA: HBUI_ASSETS.realmsKeyArt,
    ShowcaseAnnouncementNoCTA: HBUI_ASSETS.worldFancy,
    GameDrop: HBUI_ASSETS.realmsProBanner,
  };

  const hasCta = variant !== 'ImageText' && variant !== 'ShowcaseAnnouncementNoCTA';

  return (
    <SystemScreenFrame ctx={ctx}>
      <div
        className="ore-sys-centered-overlay-stage"
        style={{ backgroundImage: `url("${HBUI_ASSETS.backgroundMain}")` }}
      >
        <div className="ore-sys-centered-overlay-scrim" />

        <div className="ore-sys-variant-strip">
          {ANNOUNCEMENT_VARIANTS.map((v) => (
            <button
              key={v}
              type="button"
              className={['ore-sys-chip-btn', variant === v ? 'is-active' : ''].filter(Boolean).join(' ')}
              onClick={() => {
                playSound('random.click');
                setVariant(v);
              }}
            >
              {v}
            </button>
          ))}
        </div>

        <div style={{ position: 'relative', zIndex: 2, width: '100%', maxWidth: '68rem' }}>
          <WideAnnouncementModal
            contained
            narrow={ctx.narrow}
            bannerImageSrc={bannerByVariant[variant]}
            onCloseButtonClick={() => ctx.onNavigate?.('/inbox/news')}
          >
            <WideAnnouncementModal.Body>
              <div style={{ display: 'flex', alignItems: 'center', gap: '0.8rem', flexWrap: 'wrap' }}>
                <Tag role="primaryTint" bordered>
                  {variant}
                </Tag>
                <Typography type="captionShort" variant="dimmer">
                  Bedrock 1.26.71 • PlayerMessagingService
                </Typography>
              </div>

              {variant === 'GameDrop' ? (
                <>
                  <Typography type="header3">
                    {L(ctx, '春季游戏掉落更新现已上线！', 'Spring Game Drop is Live!')}
                  </Typography>
                  <div className={['ore-sys-gamedrop-grid', ctx.narrow ? 'is-narrow' : ''].filter(Boolean).join(' ')}>
                    <div className="ore-sys-gamedrop-tile">
                      <Typography type="header5A">{L(ctx, '鲜明视觉光影', 'Vibrant Visuals')}</Typography>
                      <Typography type="captionShort" variant="dimmer">
                        {L(ctx, '全新体积光照、水面反射与动态阴影全面开放。', 'Volumetric lighting, water reflections, and crisp shadows.')}
                      </Typography>
                    </div>
                    <div className="ore-sys-gamedrop-tile">
                      <Typography type="header5A">{L(ctx, 'Ore UI v2 设置与存储', 'Ore UI v2 Settings & Storage')}</Typography>
                      <Typography type="captionShort" variant="dimmer">
                        {L(ctx, '全新分组侧栏设置、云存档同步与批量存储清理。', 'Refreshed settings hub, cloud sync, and batch storage tools.')}
                      </Typography>
                    </div>
                  </div>
                </>
              ) : variant === 'ImageThumbnailCTA' ? (
                <div style={{ display: 'flex', flexDirection: ctx.narrow ? 'column' : 'row', gap: '1.4rem', alignItems: 'center' }}>
                  <img
                    src={HBUI_ASSETS.giftImage}
                    alt=""
                    style={{ width: '9.6rem', height: '9.6rem', objectFit: 'contain', imageRendering: 'pixelated', border: '0.2rem solid #1e1e1f', backgroundColor: '#242425', padding: '0.6rem' }}
                  />
                  <div style={{ flex: 1 }}>
                    <Typography type="header4A">
                      {L(ctx, '领取你的 Marketplace Pass 专属礼盒', 'Claim Your Marketplace Pass Gift')}
                    </Typography>
                    <Spacing size={1} />
                    <Typography type="body" variant="dimmer">
                      {L(ctx, '本月新增 18 款精选世界、材质包与角色装饰道具，立即前往解锁。', '18 fresh worlds, texture packs, and character items added this month.')}
                    </Typography>
                  </div>
                </div>
              ) : (
                <>
                  <Typography type="header3">
                    {variant === 'HeroImageCTA_RealmsLink'
                      ? L(ctx, '与好友共建全天候 Realms Plus 世界', 'Build Together 24/7 on Realms Plus')
                      : L(ctx, '探索 Bedrock 1.26.71 社区精选活动', 'Explore Bedrock 1.26.71 Featured Event')}
                  </Typography>
                  <Typography type="body" variant="dimmer">
                    {L(
                      ctx,
                      '此通知弹窗遵循官方 Kq 模板分发器，支持 7 种消息版式、动态主视觉图、行动号召按钮与即时确认。',
                      'Official Kq announcement template dispatcher supporting all 7 messaging variants and CTAs.',
                    )}
                  </Typography>
                </>
              )}
            </WideAnnouncementModal.Body>

            <WideAnnouncementModal.Footer>
              <Button variant="secondary" onClick={() => ctx.onNavigate?.('/inbox/news')}>
                {L(ctx, '继续', 'Continue')}
              </Button>
              {hasCta && (
                <Button
                  variant="primary"
                  onClick={() => {
                    playSound('random.click');
                    showToast(L(ctx, `已触发 ${variant} 解锁操作`, `Triggered ${variant} CTA`));
                  }}
                >
                  {variant === 'HeroImageCTA_RealmsLink'
                    ? L(ctx, '加入 Realms', 'Join Realms')
                    : L(ctx, '解锁', 'Unlock')}
                </Button>
              )}
            </WideAnnouncementModal.Footer>
          </WideAnnouncementModal>
        </div>

        {toastMsg && <div className="ore-sys-toast-banner">{toastMsg}</div>}
      </div>
    </SystemScreenFrame>
  );
}

/* ==================== 10. Inbox (inbox — Official 1.26.71 Parity) ==================== */

type InboxTabKey = 'news' | 'realms' | 'invites' | 'marketplacepass' | 'feedback' | 'gifts';

interface InboxMessageItem {
  readonly id: string;
  readonly category: InboxTabKey;
  readonly group: 'recent' | 'history';
  readonly titleZh: string;
  readonly titleEn: string;
  readonly senderZh: string;
  readonly senderEn: string;
  readonly dateString: string;
  readonly unread: boolean;
  readonly expiryZh?: string;
  readonly expiryEn?: string;
}

const INBOX_SIDEBAR_CATEGORIES: ReadonlyArray<{
  readonly key: InboxTabKey;
  readonly zh: string;
  readonly en: string;
  readonly iconSrc: string;
  readonly emptyArt: string;
  readonly emptyTitleZh: string;
  readonly emptyTitleEn: string;
  readonly emptyBodyZh: string;
  readonly emptyBodyEn: string;
}> = [
  {
    key: 'news',
    zh: '消息',
    en: 'News',
    iconSrc: HBUI_ASSETS.inboxNewsIcon,
    emptyArt: HBUI_ASSETS.inboxNoNews,
    emptyTitleZh: '没有新消息',
    emptyTitleEn: 'No New Messages',
    emptyBodyZh: '在这里，您将收到有关《我的世界》的新闻和其他更新。',
    emptyBodyEn: 'News and game updates about Minecraft will appear here.',
  },
  {
    key: 'realms',
    zh: 'Realms',
    en: 'Realms',
    iconSrc: HBUI_ASSETS.inboxRealmsIcon,
    emptyArt: HBUI_ASSETS.inboxNoRealms,
    emptyTitleZh: '没有新消息',
    emptyTitleEn: 'No Realms News',
    emptyBodyZh: '您将在这里接收有关 Realms 的消息，包括功能更新和账号信息。',
    emptyBodyEn: 'Updates about your Realms subscriptions and features appear here.',
  },
  {
    key: 'invites',
    zh: '邀请',
    en: 'Invites',
    iconSrc: HBUI_ASSETS.inboxInvitesIcon,
    emptyArt: HBUI_ASSETS.inboxNoInvites,
    emptyTitleZh: '没有新的邀请',
    emptyTitleEn: 'No New Invites',
    emptyBodyZh: '当有人邀请您加入某个 Realm 时，您的邀请将会显示在这里。',
    emptyBodyEn: 'Realm and game invitations from friends will appear here.',
  },
  {
    key: 'marketplacepass',
    zh: 'Marketplace Pass',
    en: 'Marketplace Pass',
    iconSrc: HBUI_ASSETS.inboxMppIcon,
    emptyArt: HBUI_ASSETS.inboxNoMpp,
    emptyTitleZh: '请继续关注即将推出的内容！',
    emptyTitleEn: 'Stay Tuned for Upcoming Drops!',
    emptyBodyZh: '你将在这里接收有关 Marketplace Pass 定期服务的消息。',
    emptyBodyEn: 'Monthly Marketplace Pass catalog refreshes appear here.',
  },
  {
    key: 'feedback',
    zh: '反馈',
    en: 'Feedback',
    iconSrc: HBUI_ASSETS.inboxFeedbackIcon,
    emptyArt: HBUI_ASSETS.inboxNoFeedback,
    emptyTitleZh: 'Minecraft 希望听到您的建议！',
    emptyTitleEn: 'Minecraft Wants Your Feedback!',
    emptyBodyZh: '访问 feedback.minecraft.net 提交建议或报告漏洞。',
    emptyBodyEn: 'Visit feedback.minecraft.net to share ideas and bug reports.',
  },
];

const GIFTS_FALLBACK_CAT = {
  key: 'gifts' as InboxTabKey,
  zh: '礼物',
  en: 'Gifts',
  iconSrc: HBUI_ASSETS.inboxGiftsIcon,
  emptyArt: HBUI_ASSETS.giftImage,
  emptyTitleZh: '没有待领取的礼物',
  emptyTitleEn: 'No Pending Gifts',
  emptyBodyZh: '来自好友或官方活动的市场礼物将显示在这里。',
  emptyBodyEn: 'Marketplace gifts sent by friends or events appear here.',
};

const INITIAL_INBOX_MESSAGES: readonly InboxMessageItem[] = [
  {
    id: 'msg-news-1',
    category: 'news',
    group: 'recent',
    titleZh: '农场，我甜蜜的农场',
    titleEn: 'Farm, Sweet Farm',
    senderZh: 'Minecraft',
    senderEn: 'Minecraft',
    dateString: '2026/12/26',
    unread: true,
  },
  {
    id: 'msg-news-2',
    category: 'news',
    group: 'history',
    titleZh: '听到了吗？音效包已经上线啦！',
    titleEn: 'Hear That? Sound Packs Are Live!',
    senderZh: 'Minecraft',
    senderEn: 'Minecraft',
    dateString: '2026/11/23',
    unread: true,
  },
  {
    id: 'msg-news-2b',
    category: 'news',
    group: 'history',
    titleZh: 'XBOX 周年快乐!',
    titleEn: 'Happy XBOX Anniversary!',
    senderZh: 'Minecraft',
    senderEn: 'Minecraft',
    dateString: '2026/11/23',
    unread: true,
  },
  {
    id: 'msg-news-3',
    category: 'news',
    group: 'history',
    titleZh: '新内容，新修复',
    titleEn: 'New Content, New Fixes',
    senderZh: 'Minecraft',
    senderEn: 'Minecraft',
    dateString: '2026/10/28',
    unread: true,
  },
  {
    id: 'msg-news-4',
    category: 'news',
    group: 'history',
    titleZh: '够胆就来市场逛逛吧',
    titleEn: 'Dare to Visit the Marketplace',
    senderZh: 'Minecraft',
    senderEn: 'Minecraft',
    dateString: '2026/10/25',
    unread: false,
  },
  {
    id: 'msg-realms-1',
    category: 'realms',
    group: 'recent',
    titleZh: '星辉筑梦领域有 2 条新故事',
    titleEn: '2 New Stories in Starlight Builders Realm',
    senderZh: 'Minecraft',
    senderEn: 'Minecraft',
    dateString: '2026/12/27',
    unread: true,
  },
  {
    id: 'msg-inv-1',
    category: 'invites',
    group: 'recent',
    titleZh: 'Realms 邀请：樱花谷联机生存服',
    titleEn: 'Realms Invite: Cherry Valley Survival',
    senderZh: 'AlexCrafter',
    senderEn: 'AlexCrafter',
    dateString: '2026/12/26',
    unread: true,
    expiryZh: '剩余 6 天',
    expiryEn: '6 days left',
  },
  {
    id: 'msg-mpp-1',
    category: 'marketplacepass',
    group: 'history',
    titleZh: '12 月 Marketplace Pass 精选包上线',
    titleEn: 'December Marketplace Pass Refresh',
    senderZh: 'Marketplace Pass',
    senderEn: 'Marketplace Pass',
    dateString: '2026/12/01',
    unread: false,
  },
  {
    id: 'msg-fb-1',
    category: 'feedback',
    group: 'recent',
    titleZh: '分享您对 Ore UI 新界面的使用体验',
    titleEn: 'Share Your Feedback on the New Ore UI',
    senderZh: 'Minecraft',
    senderEn: 'Minecraft',
    dateString: '2026/12/25',
    unread: true,
  },
  {
    id: 'msg-gift-1',
    category: 'gifts',
    group: 'recent',
    titleZh: '收到礼物：动作材质包 v1.4',
    titleEn: 'Gift Received: Actions & Stuff v1.4',
    senderZh: 'RedstoneMaster',
    senderEn: 'RedstoneMaster',
    dateString: '2026/12/27',
    unread: true,
    expiryZh: '今天结束',
    expiryEn: 'Ends today',
  },
];

export function InboxScreen({
  ctx,
}: {
  readonly ctx: T2TemplateRenderContext;
}): React.ReactElement {
  const playSound = useSysSound();
  const { message: toastMsg, showToast } = useTransientToast();

  const normalizeInboxTab = (raw?: string): InboxTabKey => {
    if (raw === 'gifts') return 'gifts';
    const hit = INBOX_SIDEBAR_CATEGORIES.find((c) => c.key === raw);
    return hit ? hit.key : 'news';
  };

  const [activeTab, setActiveTab] = useState<InboxTabKey>(() => normalizeInboxTab(ctx.activeTab));
  const [messages, setMessages] = useState<readonly InboxMessageItem[]>(INITIAL_INBOX_MESSAGES);
  const [drawerOpen, setDrawerOpen] = useState(false);
  const [deleteTarget, setDeleteTarget] = useState<InboxMessageItem | null>(null);
  const [sentimentVote, setSentimentVote] = useState<'up' | 'down' | null>(null);

  useEffect(() => {
    if (ctx.activeTab) setActiveTab(normalizeInboxTab(ctx.activeTab));
  }, [ctx.activeTab]);

  const activeCatMeta =
    activeTab === 'gifts'
      ? GIFTS_FALLBACK_CAT
      : (INBOX_SIDEBAR_CATEGORIES.find((c) => c.key === activeTab) ?? INBOX_SIDEBAR_CATEGORIES[0]);

  const visibleMessages =
    ctx.mockPreset === 'empty'
      ? []
      : messages.filter((m) => m.category === activeTab);

  const recentMessages = visibleMessages.filter((m) => m.group === 'recent');
  const historyMessages = visibleMessages.filter((m) => m.group === 'history');

  const renderCategoryItems = (): React.ReactElement => (
    <div className="ore-sys-inbox-cat-list">
      {INBOX_SIDEBAR_CATEGORIES.map((cat) => {
        const unreadCount =
          ctx.mockPreset === 'empty'
            ? 0
            : messages.filter((m) => m.category === cat.key && m.unread).length;
        const selected = cat.key === activeTab;
        return (
          <button
            key={cat.key}
            type="button"
            data-testid="inbox-route-navigation-button"
            aria-current={selected ? 'page' : undefined}
            className={['ore-sys-inbox-nav-item', selected ? 'is-selected' : '']
              .filter(Boolean)
              .join(' ')}
            onClick={() => {
              playSound('random.click');
              setActiveTab(cat.key);
              if (ctx.narrow && drawerOpen) setDrawerOpen(false);
            }}
          >
            <img src={cat.iconSrc} alt="" className="ore-sys-inbox-cat-icon" />
            <span className="ore-sys-inbox-nav-label">{L(ctx, cat.zh, cat.en)}</span>
            {unreadCount > 0 && (
              <span className="ore-sys-inbox-coral-badge">{unreadCount}</span>
            )}
          </button>
        );
      })}
    </div>
  );

  const renderMessageRow = (msg: InboxMessageItem): React.ReactElement => (
    <div key={msg.id} className="ore-sys-inbox-msg-row">
      <button
        type="button"
        className="ore-sys-inbox-msg-main"
        onClick={() => {
          playSound('random.click');
          setMessages((prev) =>
            prev.map((m) => (m.id === msg.id ? { ...m, unread: false } : m)),
          );
          ctx.onNavigate?.(`/message/${msg.id}/inst-1`);
        }}
      >
        <span
          className={['ore-sys-inbox-unread-dot', msg.unread ? '' : 'is-read']
            .filter(Boolean)
            .join(' ')}
          aria-hidden="true"
        />
        <span className="ore-sys-inbox-msg-copy">
          <span className="ore-sys-inbox-msg-title">{L(ctx, msg.titleZh, msg.titleEn)}</span>
          <span className="ore-sys-inbox-msg-sender">{L(ctx, msg.senderZh, msg.senderEn)}</span>
        </span>
        <span className="ore-sys-inbox-msg-date">{msg.dateString}</span>
      </button>

      <button
        type="button"
        className="ore-sys-inbox-msg-delete"
        title={L(ctx, '删除', 'Delete')}
        onClick={() => {
          playSound('random.click');
          setDeleteTarget(msg);
        }}
      >
        <Icon name="Delete" width="2rem" height="2rem" color="#ffffff" />
        <span>{L(ctx, '删除', 'Delete')}</span>
      </button>
    </div>
  );

  return (
    <SystemScreenFrame ctx={ctx}>
      <div className="ore-sys-inbox-shell">
        <NavigationBar
          role="neutral20"
          left={
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.2rem' }}>
              <BackButton onClick={() => ctx.onNavigate?.('/play/all')} />
              {ctx.narrow && (
                <MenuButton
                  onClick={() => {
                    playSound(drawerOpen ? 'ui.drawer_close' : 'ui.drawer_open');
                    setDrawerOpen((v) => !v);
                  }}
                />
              )}
            </div>
          }
          center={
            <Typography type="header5A" role="neutral20">
              {L(ctx, '收件箱', 'Inbox')}
            </Typography>
          }
          right={
            <button
              type="button"
              className="ore-sys-topbar-icon-btn"
              aria-label={L(ctx, '收件箱设置', 'Inbox Settings')}
              data-testid="inbox-settings-button"
              onClick={() => {
                playSound('random.click');
                ctx.onNavigate?.('/inbox-settings');
              }}
            >
              <Icon name="Settings" width="2.2rem" height="2.2rem" color="#1e1e1f" />
            </button>
          }
        />

        <div className="ore-sys-inbox-body">
          <div className="ore-sys-panorama-bg" aria-hidden="true" />
          <div className="ore-sys-inbox-panorama-scrim" aria-hidden="true" />

          <div className="ore-sys-inbox-split">
            {!ctx.narrow && (
              <aside className="ore-sys-inbox-floating-sidebar" aria-label={L(ctx, '收件箱分类', 'Inbox categories')}>
                <div className="ore-sys-inbox-sidebar-cap" aria-hidden="true" />
                {renderCategoryItems()}
              </aside>
            )}

            {ctx.narrow && drawerOpen && (
              <>
                <div
                  className="ore-sys-settings-drawer-backdrop"
                  onClick={() => setDrawerOpen(false)}
                />
                <aside className="ore-sys-settings-drawer-panel">
                  {renderCategoryItems()}
                </aside>
              </>
            )}

            <main className="ore-sys-inbox-main">
              <ScrollView
                inputMode={ctx.inputMode}
                alwaysShowScrollbar={ctx.inputMode !== 'touch'}
                style={{ flex: 1, minHeight: 0, width: '100%' }}
              >
                <div className={['ore-sys-inbox-scroll-inner', ctx.narrow ? 'is-narrow' : ''].filter(Boolean).join(' ')}>
                  {ctx.mockPreset === 'error' ? (
                    <EmptyStateMessage
                      title={L(ctx, '无法连接到收件箱', 'Unable to Connect to Inbox')}
                      text={L(ctx, '我们遇到了一个未知错误，请稍后再试。', 'We encountered an unknown error. Please try again later.')}
                      imgSrc={HBUI_ASSETS.noInternet}
                    />
                  ) : visibleMessages.length === 0 && activeTab !== 'feedback' ? (
                    <EmptyStateMessage
                      title={L(ctx, activeCatMeta.emptyTitleZh, activeCatMeta.emptyTitleEn)}
                      text={L(ctx, activeCatMeta.emptyBodyZh, activeCatMeta.emptyBodyEn)}
                      imgSrc={activeCatMeta.emptyArt}
                    />
                  ) : (
                    <>
                      {recentMessages.length > 0 && (
                        <section className="ore-sys-inbox-section" data-testid="inbox-section-recent">
                          <div className="ore-sys-inbox-section-tab">
                            {L(ctx, '最近', 'Recent')}
                          </div>
                          <div className="ore-sys-inbox-section-box">
                            {recentMessages.map(renderMessageRow)}
                          </div>
                        </section>
                      )}

                      {historyMessages.length > 0 && (
                        <section className="ore-sys-inbox-section" data-testid="inbox-section-history">
                          <div className="ore-sys-inbox-section-tab">
                            {L(ctx, '历史', 'Earlier')}
                          </div>
                          <div className="ore-sys-inbox-section-box">
                            {historyMessages.map(renderMessageRow)}
                          </div>
                        </section>
                      )}

                      {activeTab === 'feedback' && (
                        <OptionPanel>
                          <Typography type="header5A">
                            {L(ctx, '你喜欢全新的 Ore UI 界面体验吗？', 'Are you enjoying the new Ore UI experience?')}
                          </Typography>
                          <Spacing size={2} />
                          <div style={{ display: 'flex', gap: '1rem', flexWrap: 'wrap' }}>
                            <Button
                              variant={sentimentVote === 'up' ? 'primary' : 'secondary'}
                              Icon="ThumbsUp"
                              onClick={() => {
                                setSentimentVote('up');
                                showToast(L(ctx, '感谢您的积极反馈！', 'Thanks for the positive feedback!'));
                              }}
                            >
                              {L(ctx, '非常满意', 'Love it')}
                            </Button>
                            <Button
                              variant={sentimentVote === 'down' ? 'destructive' : 'secondary'}
                              Icon="ThumbsDown"
                              onClick={() => {
                                setSentimentVote('down');
                                showToast(L(ctx, '感谢反馈，我们将持续改进！', 'Thanks, we will keep improving!'));
                              }}
                            >
                              {L(ctx, '有待改进', 'Needs work')}
                            </Button>
                          </div>
                        </OptionPanel>
                      )}
                    </>
                  )}
                </div>
              </ScrollView>
            </main>
          </div>
        </div>

        <Modal contained open={deleteTarget !== null} onOverlayClick={() => setDeleteTarget(null)}>
          <Modal.Header onClose={() => setDeleteTarget(null)}>
            {L(ctx, '删除消息', 'Delete Message')}
          </Modal.Header>
          <Modal.Content>
            <Modal.Text>
              {L(
                ctx,
                '删除此消息会将其从收件箱中永久删除，您将无法再查看它。您确定要删除此消息吗？',
                'Deleting this message permanently removes it from your Inbox. Continue?',
              )}
            </Modal.Text>
          </Modal.Content>
          <Modal.Buttons horizontal>
            <Button
              variant="destructive"
              onClick={() => {
                if (deleteTarget) {
                  setMessages((prev) => prev.filter((m) => m.id !== deleteTarget.id));
                  showToast(L(ctx, '消息已删除', 'Message deleted'));
                }
                setDeleteTarget(null);
              }}
            >
              {L(ctx, '删除', 'Delete')}
            </Button>
            <Button variant="secondary" onClick={() => setDeleteTarget(null)}>
              {L(ctx, '取消', 'Cancel')}
            </Button>
          </Modal.Buttons>
        </Modal>

        {toastMsg && <div className="ore-sys-toast-banner">{toastMsg}</div>}
      </div>
    </SystemScreenFrame>
  );
}

/* ==================== 11. InboxSettings (inbox_settings) ==================== */

export function InboxSettingsScreen({
  ctx,
}: {
  readonly ctx: T2TemplateRenderContext;
}): React.ReactElement {
  const playSound = useSysSound();
  const { message: toastMsg, showToast } = useTransientToast();

  const [enableAll, setEnableAll] = useState(true);
  const [showMessages, setShowMessages] = useState(true);
  const [showInvites, setShowInvites] = useState(true);
  const [onlyFriends, setOnlyFriends] = useState(false);
  const [deleteReadModal, setDeleteReadModal] = useState(false);

  return (
    <SystemScreenFrame ctx={ctx}>
      <VanillaScreenLayout
        title={L(ctx, '收件箱设置', 'Inbox Settings')}
        onBack={() => ctx.onNavigate?.('/inbox/news')}
      >
        <ScrollView
          inputMode={ctx.inputMode}
          alwaysShowScrollbar={ctx.inputMode !== 'touch'}
          style={{ flex: 1, minHeight: 0 }}
        >
          <div className={['ore-sys-settings-pane', ctx.narrow ? 'is-narrow' : ''].filter(Boolean).join(' ')}>
            <SettingsSectionHeader
              title={L(ctx, '通知徽章提醒', 'Notification Badges')}
              description={L(
                ctx,
                '即使关闭通知徽章，您仍会收到消息、邀请和弹出式祝词。',
                'Even with badges disabled, you will still receive messages and invites.',
              )}
            />
            <Switch
              title={L(ctx, '启用所有邮件通知徽章', 'Enable All Mail Notification Badges')}
              value={enableAll}
              onChange={(v) => {
                setEnableAll(v);
                setShowMessages(v);
                setShowInvites(v);
              }}
            />
            <Switch
              title={L(ctx, '启用消息徽章提醒', 'Show Message Badges')}
              value={showMessages}
              disabled={!enableAll}
              onChange={setShowMessages}
            />
            <Switch
              title={L(ctx, '启用邀请徽章提醒', 'Show Invite Badges')}
              value={showInvites}
              disabled={!enableAll}
              onChange={setShowInvites}
            />
            <Switch
              title={L(ctx, '只显示来自好友的邀请', 'Only Show Invites From Friends')}
              value={onlyFriends}
              onChange={setOnlyFriends}
            />

            <SettingsSectionHeader title={L(ctx, '批量管理', 'Bulk Actions')} />
            <PanelWithAction
              title={L(ctx, '将所有邮件标记为已读', 'Mark All Messages as Read')}
              buttons={
                <Button
                  variant="secondary"
                  onClick={() => {
                    playSound('random.click');
                    showToast(L(ctx, '所有未读消息已标记为已读', 'All messages marked as read'));
                  }}
                >
                  {L(ctx, '全部标为已读', 'Mark All Read')}
                </Button>
              }
            />
            <PanelWithAction
              title={L(ctx, '删除所有已读邮件', 'Delete All Read Messages')}
              description={L(
                ctx,
                '清理收件箱中的所有已读记录。',
                'Permanently clean up all read messages in your Inbox.',
              )}
              buttons={
                <Button
                  variant="destructive"
                  Icon="Delete"
                  onClick={() => setDeleteReadModal(true)}
                >
                  {L(ctx, '删除已读', 'Delete Read')}
                </Button>
              }
            />
          </div>
        </ScrollView>

        <Modal contained open={deleteReadModal} onOverlayClick={() => setDeleteReadModal(false)}>
          <Modal.Header onClose={() => setDeleteReadModal(false)}>
            {L(ctx, '删除确认', 'Delete Confirmation')}
          </Modal.Header>
          <Modal.Content>
            <Modal.Text>
              {L(
                ctx,
                '这将永久删除您的收件箱中的所有已读邮件。您将不能再查看它们。您确定要删除所有已读邮件吗？',
                'This will permanently delete all read messages in your Inbox. Are you sure?',
              )}
            </Modal.Text>
          </Modal.Content>
          <Modal.Buttons horizontal>
            <Button
              variant="destructive"
              onClick={() => {
                setDeleteReadModal(false);
                showToast(L(ctx, '已删除所有已读邮件', 'Deleted all read messages'));
              }}
            >
              {L(ctx, '删除', 'Delete')}
            </Button>
            <Button variant="secondary" onClick={() => setDeleteReadModal(false)}>
              {L(ctx, '取消', 'Cancel')}
            </Button>
          </Modal.Buttons>
        </Modal>

        {toastMsg && <div className="ore-sys-toast-banner">{toastMsg}</div>}
      </VanillaScreenLayout>
    </SystemScreenFrame>
  );
}

/* ==================== 12. InboxMessageDetails (inbox_message_details) ==================== */

export function InboxMessageDetailsScreen({
  ctx,
}: {
  readonly ctx: T2TemplateRenderContext;
}): React.ReactElement {
  const playSound = useSysSound();
  const { message: toastMsg, showToast } = useTransientToast();
  const [detailKind, setDetailKind] = useState<'invite' | 'gift' | 'news'>(
    ctx.variant === 'gift' ? 'gift' : ctx.variant === 'news' ? 'news' : 'invite',
  );
  const [status, setStatus] = useState<'pending' | 'accepted' | 'declined'>('pending');
  const [confirmDeclineGift, setConfirmDeclineGift] = useState(false);

  return (
    <SystemScreenFrame ctx={ctx}>
      <VanillaScreenLayout
        title={L(ctx, '详情', 'Details')}
        onBack={() => ctx.onNavigate?.('/inbox/news')}
      >
        {ctx.mockPreset === 'error' ? (
          <div style={{ padding: '2.4rem' }}>
            <EmptyStateMessage
              title={L(ctx, '我们找不到你的消息。', 'Could Not Find Your Message')}
              text={L(ctx, '你要查找的消息不存在或已被删除。', 'The message you are looking for does not exist or has been deleted.')}
              imgSrc={HBUI_ASSETS.inboxNoNews}
            />
          </div>
        ) : (
          <div className={['ore-sys-msg-detail-layout', ctx.narrow ? 'is-narrow' : ''].filter(Boolean).join(' ')}>
            <div className="ore-sys-msg-detail-main">
              <ScrollView
                inputMode={ctx.inputMode}
                alwaysShowScrollbar={ctx.inputMode !== 'touch'}
                style={{ flex: 1, minHeight: 0 }}
              >
                <div className={['ore-sys-settings-pane', ctx.narrow ? 'is-narrow' : ''].filter(Boolean).join(' ')}>
                  <div className="ore-sys-variant-strip" style={{ justifyContent: 'flex-start', marginBottom: 0 }}>
                    {(
                      [
                        ['invite', L(ctx, 'Realms 邀请', 'Realm Invite')],
                        ['gift', L(ctx, '礼物领取', 'Gift Claim')],
                        ['news', L(ctx, '官方新闻', 'Official News')],
                      ] as const
                    ).map(([k, label]) => (
                      <button
                        key={k}
                        type="button"
                        className={['ore-sys-chip-btn', detailKind === k ? 'is-active' : ''].filter(Boolean).join(' ')}
                        onClick={() => {
                          playSound('random.click');
                          setDetailKind(k);
                          setStatus('pending');
                        }}
                      >
                        {label}
                      </button>
                    ))}
                  </div>

                  {status !== 'pending' && (
                    <Banner role={status === 'accepted' ? 'primary' : 'notice'} icon={status === 'accepted' ? 'Checkmark' : 'Information'}>
                      <Banner.Text>
                        {status === 'accepted'
                          ? L(ctx, '已接受！你现在可以从对应入口访问此内容。', 'Accepted! Content is now available in your account.')
                          : L(ctx, '你已拒绝此邀请/礼物。如果无意中拒绝，可请对方重新发送。', 'Declined. Ask the sender to resend if this was unintentional.')}
                      </Banner.Text>
                    </Banner>
                  )}

                  {detailKind === 'invite' && (
                    <>
                      <HeroMediaCard
                        title={L(ctx, '樱花谷联机生存服', 'Cherry Valley Survival')}
                        subtitle={L(ctx, 'Realms 邀请', 'Realms Invite')}
                        description={L(ctx, '发件人：AlexCrafter · 10 人专属服务器', 'From: AlexCrafter · 10-player Realm')}
                        imageSrc={HBUI_ASSETS.realmsKeyArt}
                        narrow={ctx.narrow}
                      />
                      <OptionPanel>
                        <Typography.List
                          type="captionLong"
                          items={[
                            L(ctx, 'AlexCrafter 邀请你加入一个名为“樱花谷联机生存服”的 Realm。', 'AlexCrafter invited you to join "Cherry Valley Survival".'),
                            L(ctx, 'Realm 是个人专属服务器，你和你的好友可在任意设备上的《Minecraft》基岩版进行访问。', 'Realms are personal servers accessible across Bedrock devices.'),
                            L(ctx, '即使服务器所有者下线，Realms 也会保持在线状态。', 'Realms stay online even when the owner logs off.'),
                          ]}
                        />
                      </OptionPanel>
                    </>
                  )}

                  {detailKind === 'gift' && (
                    <HeroMediaCard
                      title={L(ctx, '动态动作材质包 v1.4', 'Actions & Stuff v1.4')}
                      subtitle={L(ctx, '来自 RedstoneMaster 的礼物', 'Gift from RedstoneMaster')}
                      description={L(
                        ctx,
                        '接受后将立即永久解锁并绑定到你的 Microsoft 市场库中，可在任意设备下载使用。',
                        'Accepting permanently unlocks this item in your Marketplace library.',
                      )}
                      imageSrc={HBUI_ASSETS.giftImage}
                      narrow={ctx.narrow}
                    />
                  )}

                  {detailKind === 'news' && (
                    <HeroMediaCard
                      title={L(ctx, 'Bedrock 1.26.71 更新公告', 'Bedrock 1.26.71 Release Notes')}
                      subtitle={L(ctx, '发件人：Mojang Studios', 'From: Mojang Studios')}
                      description={L(
                        ctx,
                        '全新 Ore UI 设置面板、9 分类存储管理与鲜明视觉光影系统现已推送至所有受支持设备。',
                        'New Ore UI Settings hub, 9-category storage manager, and Vibrant Visuals are now live.',
                      )}
                      imageSrc={HBUI_ASSETS.worldVibrant}
                      narrow={ctx.narrow}
                    />
                  )}
                </div>
              </ScrollView>
            </div>

            <aside className="ore-sys-msg-detail-actions">
              <Typography type="sectionHeader">{L(ctx, '可用操作', 'Actions')}</Typography>
              {detailKind === 'invite' && (
                <>
                  <Button
                    variant="primary"
                    fullWidth
                    disabled={status !== 'pending'}
                    data-testid="message-side-menu-accept"
                    onClick={() => {
                      setStatus('accepted');
                      showToast(L(ctx, '已接受 Realm 邀请', 'Accepted Realm invite'));
                    }}
                  >
                    {L(ctx, '接受', 'Accept')}
                  </Button>
                  <Button
                    variant="destructive"
                    fullWidth
                    disabled={status !== 'pending'}
                    data-testid="message-side-menu-reject"
                    onClick={() => {
                      setStatus('declined');
                      showToast(L(ctx, '已拒绝 Realm 邀请', 'Declined Realm invite'));
                    }}
                  >
                    {L(ctx, '拒绝', 'Reject')}
                  </Button>
                  <Button
                    variant="secondary"
                    fullWidth
                    data-testid="message-side-menu-view-profile"
                    onClick={() => showToast(L(ctx, '查看 AlexCrafter 的个人资料', 'Viewing AlexCrafter profile'))}
                  >
                    {L(ctx, '查看个人资料', 'View Profile')}
                  </Button>
                </>
              )}

              {detailKind === 'gift' && (
                <>
                  <Button
                    variant="primary"
                    fullWidth
                    disabled={status !== 'pending'}
                    data-testid="message-gift-side-menu-accept"
                    onClick={() => {
                      setStatus('accepted');
                      showToast(L(ctx, '礼物已成功领取至市场库存！', 'Gift claimed to Marketplace inventory!'));
                    }}
                  >
                    {L(ctx, '接受礼物', 'Accept Gift')}
                  </Button>
                  <Button
                    variant="destructive"
                    fullWidth
                    disabled={status !== 'pending'}
                    data-testid="message-gift-side-menu-decline"
                    onClick={() => setConfirmDeclineGift(true)}
                  >
                    {L(ctx, '拒绝礼物', 'Decline Gift')}
                  </Button>
                </>
              )}

              {detailKind === 'news' && (
                <Button
                  variant="primary"
                  fullWidth
                  Icon="ExternalLink"
                  data-testid="message-side-menu-cta"
                  onClick={() => showToast(L(ctx, '在市场/公告中查看完整详情', 'Opened full announcement'))}
                >
                  {L(ctx, '了解更多', 'Learn More')}
                </Button>
              )}
            </aside>
          </div>
        )}

        <Modal contained open={confirmDeclineGift} onOverlayClick={() => setConfirmDeclineGift(false)}>
          <Modal.Header onClose={() => setConfirmDeclineGift(false)}>
            {L(ctx, '确认拒绝礼物？', 'Decline Gift?')}
          </Modal.Header>
          <Modal.Content>
            <Modal.Text>
              {L(ctx, '拒绝后此礼物将退回发送者，您将无法再领取。', 'Declining returns this gift to the sender.')}
            </Modal.Text>
          </Modal.Content>
          <Modal.Buttons horizontal>
            <Button
              variant="destructive"
              data-testid="inbox-gift-confirm-decline"
              onClick={() => {
                setConfirmDeclineGift(false);
                setStatus('declined');
                showToast(L(ctx, '已拒绝礼物', 'Gift declined'));
              }}
            >
              {L(ctx, '确认拒绝', 'Confirm Decline')}
            </Button>
            <Button variant="secondary" onClick={() => setConfirmDeclineGift(false)}>
              {L(ctx, '取消', 'Cancel')}
            </Button>
          </Modal.Buttons>
        </Modal>

        {toastMsg && <div className="ore-sys-toast-banner">{toastMsg}</div>}
      </VanillaScreenLayout>
    </SystemScreenFrame>
  );
}
