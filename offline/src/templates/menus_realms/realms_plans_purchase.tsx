/* ==========================================================================
 * Bedrock 1.26.71 Ore UI — Realms Plans, PDP, Checkout, Reconciliation & Expiry
 * Implements 11 / 40 verified Realms T2 screen templates:
 *   1. realms_pdp
 *   2. realms_plan_picker_v1
 *   3. realms_plan_picker_v2
 *   4. realms_plan_picker_in_game_v1
 *   5. realms_plan_picker_in_game_v2
 *   6. realms_plus_ended_screen
 *   7. reconcile_realm
 *   8. realms_purchase_complete_v1
 *   9. realms_purchase_complete_v2
 *  10. realms_purchase_subscription_v1
 *  11. realms_purchase_subscription_v2
 * ========================================================================== */

import React, { useEffect, useState } from 'react';
import { resolveOreUrl } from '../../core/assets';
import {
  Button,
  CenteredPageLayout,
  CheckboxRow,
  Icon,
  Image,
  InlineParagraph,
  Link,
  NineSliceButton,
  OptionPanel,
  PlayerAvatar,
  ProfanityFilteredTextField,
  Spacing,
  Typography,
  VanillaScreenLayout,
} from '../../components/menus_core';
import {
  Accordion,
  Banner,
  EmptyStateMessage,
  Modal,
  NavigationBarLayout,
  ScrollView,
  SectionHeader,
  SemanticListItem,
  SpecializedModals,
  Tag,
} from '../../components/menus_containers';
import {
  isPresetEmpty,
  isPresetError,
  MOCK_PDP_FAQS,
  MOCK_REALMS,
  REALMS_ASSETS,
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

/* ==================== 1. RealmsPDP (/realms-pdp) ==================== */

export function RealmsPDPTemplate({ ctx }: RealmsTemplateProps): React.ReactElement {
  const sfx = useRealmsSound();
  const narrow = isEffectiveNarrow(ctx);
  const variant = ctx.variant ?? 'show-default';
  const [statusBanner, setStatusBanner] = useState<string | null>(null);

  const isParentalBlocked = variant === 'parental-online-safety';
  const isPlatformDisabled = variant === 'platform-multiplayer-disabled';
  const isBlocked = isParentalBlocked || isPlatformDisabled;

  return (
    <RealmsScreenShell ctx={ctx}>
      <VanillaScreenLayout
        title="Minecraft Realms"
        onBack={() => {
          sfx.click();
          ctx.onNavigate?.('/play');
        }}
      >
        <div className="ore-realms-panorama-stage">
          <div className="ore-realms-panorama-bg" aria-hidden="true" />
          <div className="ore-realms-panorama-scrim" aria-hidden="true" />
          <div className="ore-realms-panorama-content">
            {isPresetError(ctx.mockPreset) ? (
              <RealmsErrorPanel
                title="无法加载 Realms 产品详情"
                onRetry={() => setStatusBanner('已重新请求 RealmsPDPFacet 产品目录')}
                onBack={() => ctx.onNavigate?.('/play')}
              />
            ) : (
              <ScrollView inputMode={ctx.inputMode} style={{ flex: 1 }}>
                <div
                  className={['ore-realms-page-pad', narrow ? 'ore-realms-page-pad--narrow' : ''].join(' ')}
                  style={{ maxWidth: '116rem', margin: '0 auto' }}
                >
                  <RealmsInlineToast message={statusBanner} onDismiss={() => setStatusBanner(null)} />

                  {isParentalBlocked && (
                    <Banner role="notice" icon="Locked" collectionId="realms">
                      <Banner.Text>
                        由于您的 Microsoft 账户家长控制或在线安全设置限制，当前无法购买或加入多人 Realms 领域。请在隐私与在线安全中心开启多人游戏权限。
                      </Banner.Text>
                    </Banner>
                  )}

                  {isPlatformDisabled && (
                    <Banner role="destructive" icon="Warning" collectionId="realms">
                      <Banner.Text>
                        当前平台多人联机服务未启用（Platform Multiplayer Disabled）。请登录有效会员账户后重试。
                      </Banner.Text>
                    </Banner>
                  )}

                  {/* Official Realms PDP Hero Banner */}
                  <div className="ore-realms-pdp-hero">
                    <div
                      className="ore-realms-pdp-hero-bg"
                      style={{ backgroundImage: `url("${resolveOreUrl(REALMS_ASSETS.splashHero)}")` }}
                    />
                    <div className="ore-realms-pdp-hero-scrim" />
                    <div className="ore-realms-pdp-hero-content">
                      <h2 className="ore-realms-pdp-hero-title">您的专属服务器，永不下线</h2>
                      <Typography type="body">
                        管理自己的 Minecraft 服务器！哪些玩家可以加入、游戏要怎么玩，都由您来定。即使您不在线，成员也可以免费游玩。轻松设置、管理，并且可在任何设备上游玩。
                      </Typography>
                      <div style={{ width: narrow ? '100%' : '36rem', maxWidth: '100%' }}>
                        <NineSliceButton
                          variant="primary"
                          realms
                          fullWidth
                          disabled={isBlocked}
                          onClick={() => {
                            sfx.click();
                            setStatusBanner('正在前往 Realms 订阅方案对比页面...');
                            ctx.onNavigate?.('/realms-plan-picker-v2');
                          }}
                        >
                          免费试用
                        </NineSliceButton>
                      </div>
                    </div>
                  </div>

                  {/* Official Purple "什么是 Realms?" Tab Header + Horizontal Feature Rows */}
                  <div className="ore-realms-pdp-section">
                    <div className="ore-realms-pdp-section-tab">什么是 Realms?</div>
                    <div className="ore-realms-pdp-section-bar" />
                    <div className="ore-realms-promo-list">
                      <div className={['ore-realms-promo-row', narrow ? 'ore-realms-promo-row--narrow' : ''].join(' ')}>
                        <div className="ore-realms-promo-row-icon">
                          <img
                            src={resolveOreUrl(REALMS_ASSETS.promoPersistent)}
                            alt="永不下线的多人游戏世界"
                          />
                        </div>
                        <div className="ore-realms-promo-row-body">
                          <Typography type="header4A">永不下线的多人游戏世界</Typography>
                          <Typography type="body" variant="dimmer">
                            您和您邀请的 Realm 成员可随时在任何设备上游玩已上传至 Realm 中的世界。即使您不在线，成员也一样可以游玩。
                          </Typography>
                        </div>
                      </div>

                      <div className={['ore-realms-promo-row', narrow ? 'ore-realms-promo-row--narrow' : ''].join(' ')}>
                        <div className="ore-realms-promo-row-icon">
                          <img
                            src={resolveOreUrl(REALMS_ASSETS.promoFreeMembers)}
                            alt="成员免费游玩"
                          />
                        </div>
                        <div className="ore-realms-promo-row-body">
                          <Typography type="header4A">成员免费游玩</Typography>
                          <Typography type="body" variant="dimmer">
                            您邀请的玩家将成为 Realm 成员，他们无需付费即可加入 Realm 进行游玩，唯一的条件就是拥有受支持设备上的 Minecraft。
                          </Typography>
                        </div>
                      </div>

                      <div className={['ore-realms-promo-row', narrow ? 'ore-realms-promo-row--narrow' : ''].join(' ')}>
                        <div className="ore-realms-promo-row-icon ore-realms-promo-row-icon--cover">
                          <img
                            src={resolveOreUrl(REALMS_ASSETS.promoPlusContent)}
                            alt="Realms Plus 附赠 150+ 精选包"
                          />
                        </div>
                        <div className="ore-realms-promo-row-body">
                          <Typography type="header4A">Realms Plus 附赠 150+ 精选内容包</Typography>
                          <Typography type="body" variant="dimmer">
                            订阅 Realms Plus 即可免费畅玩官方持续更新的市场地图、材质包、附加内容与角色皮肤！
                          </Typography>
                        </div>
                      </div>
                    </div>
                  </div>

                  {/* Quick Plan Teaser */}
                  <div className="ore-realms-box ore-realms-box--purple">
                    <div className="ore-realms-row-between">
                      <div>
                        <Typography type="header4B" style={{ color: '#ac90f3' }}>
                          Realms Core (2+1人) ¥28/月 · Realms Plus (10+1人) ¥55/月
                        </Typography>
                        <Typography type="bodySmall" variant="dimmer">
                          首次订阅 Realms Plus 享 30 天免费试用，随时可在订阅管理中取消。
                        </Typography>
                      </div>
                      <div className="ore-realms-row-wrap">
                        <Button
                          variant="secondary"
                          Icon="Invite"
                          onClick={() => {
                            sfx.click();
                            ctx.onNavigate?.('/join-realms-server');
                          }}
                        >
                          已有邀请码？加入领域
                        </Button>
                        <Button
                          variant="primary"
                          Icon="RealmsSwirl"
                          disabled={isBlocked}
                          onClick={() => {
                            sfx.click();
                            ctx.onNavigate?.('/realms-plan-picker-v2');
                          }}
                        >
                          对比两款方案
                        </Button>
                      </div>
                    </div>
                  </div>

                  {/* FAQ Accordion Section */}
                  <SectionHeader title="常见问题 (FAQ)" />
                  <div style={{ display: 'flex', flexDirection: 'column', gap: '0.8rem' }}>
                    {MOCK_PDP_FAQS.map((faq, idx) => (
                      <Accordion key={faq.id} label={faq.title} defaultExpanded={idx === 0}>
                        <Typography type="bodySmall" variant="dimmer">
                          {faq.body}
                        </Typography>
                      </Accordion>
                    ))}
                  </div>
                </div>
              </ScrollView>
            )}
          </div>
        </div>
      </VanillaScreenLayout>
    </RealmsScreenShell>
  );
}

/* ==================== 2 & 3. RealmsPlanPicker V1 & V2 ==================== */

interface PlanPickerSharedProps extends RealmsTemplateProps {
  readonly version: 'v1' | 'v2';
}

function RealmsPlanPickerShared({ ctx, version }: PlanPickerSharedProps): React.ReactElement {
  const sfx = useRealmsSound();
  const narrow = isEffectiveNarrow(ctx);
  const initialPlan: 'core' | 'plus' = ctx.variant === 'core' ? 'core' : 'plus';
  const [selectedPlan, setSelectedPlan] = useState<'core' | 'plus'>(initialPlan);
  const [toast, setToast] = useState<string | null>(null);

  useEffect(() => {
    if (ctx.variant === 'core' || ctx.variant === 'plus') {
      setSelectedPlan(ctx.variant);
    }
  }, [ctx.variant]);

  const coreFeatures = [
    { text: '最多支持 服主 + 2 名好友同时在线联机', included: true },
    { text: '3 个独立云端世界槽位，自由切换存档', included: true },
    { text: '24/7 官方低延迟私服托管 + 自动云端备份', included: true },
    { text: 'Realms Stories 领域故事动态流与 24 小时时间线', included: true },
    { text: '免费附赠 150+ 款 Marketplace 市场内容与附加包', included: false },
    { text: '首次订阅 30 天免费试用（限 Realms Plus）', included: false },
  ];

  const plusFeatures = [
    { text: '最多支持 服主 + 10 名好友同时在线联机', included: true, highlight: true },
    { text: '3 个独立云端世界槽位 + 完整云端备份回滚', included: true },
    { text: '24/7 官方低延迟私服托管，支持跨平台随时加入', included: true },
    { text: 'Realms Stories 领域故事、成员权限与管理员日志', included: true },
    { text: '包含 150+ 款每月轮换的 Marketplace 市场扩展与世界模板', included: true, highlight: true },
    { text: '新用户专享 30 天免费试用（到期前随时取消）', included: true },
  ];

  const checkoutBase = version === 'v2' ? '/realms-purchase-subscription-v2' : '/realms-purchase-subscription-v1';

  return (
    <RealmsScreenShell ctx={ctx}>
      <VanillaScreenLayout
        title={version === 'v2' ? '选择 Realms 订阅方案 (v2)' : '选择 Realms 订阅方案 (v1)'}
        onBack={() => {
          sfx.click();
          ctx.onNavigate?.('/realms-pdp');
        }}
        navbarRight={
          <Tag role="primaryTint" bordered collectionId="realms">
            {version === 'v2' ? '新版购买流 · Entitlements v2' : '经典购买流 · Subscriptions v1'}
          </Tag>
        }
      >
        {isPresetError(ctx.mockPreset) ? (
          <RealmsErrorPanel
            title="无法获取商店订阅报价"
            description="offerRepository 未能返回可用的 Realms Core / Plus 商品报价，请检查商店登录状态后重试。"
            onRetry={() => setToast('已刷新 Realms 商品报价查询')}
            onBack={() => ctx.onNavigate?.('/realms-pdp')}
          />
        ) : isPresetEmpty(ctx.mockPreset) ? (
          <div className="ore-realms-page-pad" style={{ flex: 1, justifyContent: 'center' }}>
            <EmptyStateMessage
              title="当前账户已达领域订阅上限"
              text="您已激活全部可用的 Realms 订阅槽位，可直接前往 Realms Hub 管理现有领域或调和未使用权益。"
              imgSrc={REALMS_ASSETS.realmsEmpty}
              collectionId="realms"
              buttons={[
                {
                  label: '检查未使用权益',
                  role: 'primary',
                  onClick: () => ctx.onNavigate?.('/reconcile-realm'),
                },
                {
                  label: '返回 Realms 介绍',
                  role: 'secondary',
                  onClick: () => ctx.onNavigate?.('/realms-pdp'),
                },
              ]}
            />
          </div>
        ) : (
          <ScrollView inputMode={ctx.inputMode} style={{ flex: 1 }}>
            <div className={['ore-realms-page-pad', narrow ? 'ore-realms-page-pad--narrow' : ''].join(' ')}>
              <RealmsInlineToast message={toast} onDismiss={() => setToast(null)} />

              {version === 'v2' && (
                <Banner role="informative" icon="RealmsSwirl" collectionId="realms">
                  <Banner.Text>
                    新版权益引擎已检测到您符合 30 天 Realms Plus 免费试用资格；购买后将自动创建并初始化云端世界。
                  </Banner.Text>
                </Banner>
              )}

              <div className="ore-realms-row-between">
                <div>
                  <Typography type="header4A">挑选最适合你们团队的专属领域</Typography>
                  <InlineParagraph>
                    <Typography type="bodySmall" tag="span" variant="dimmer">
                      所有方案均支持 PC、Xbox、PlayStation、Nintendo Switch 与移动设备跨平台联机。
                    </Typography>
                  </InlineParagraph>
                </div>
                <div className="ore-realms-row-wrap">
                  <Button
                    variant={selectedPlan === 'core' ? 'primary' : 'secondary'}
                    onClick={() => {
                      sfx.click();
                      setSelectedPlan('core');
                    }}
                  >
                    Realms Core (2人)
                  </Button>
                  <Button
                    variant={selectedPlan === 'plus' ? 'primary' : 'secondary'}
                    onClick={() => {
                      sfx.click();
                      setSelectedPlan('plus');
                    }}
                  >
                    Realms Plus (10人 · 推荐)
                  </Button>
                </div>
              </div>

              {/* Core vs Plus Two-Column Comparison */}
              <div className={['ore-realms-plan-grid', narrow ? 'ore-realms-plan-grid--narrow' : ''].join(' ')}>
                {/* PDPCore Card */}
                <div
                  className={[
                    'ore-realms-plan-card ore-realms-plan-card--core',
                    selectedPlan === 'core' ? 'ore-realms-plan-card--selected' : '',
                  ].join(' ')}
                  onClick={() => {
                    sfx.click();
                    setSelectedPlan('core');
                  }}
                >
                  <div className="ore-realms-plan-banner">
                    <img src={resolveOreUrl(REALMS_ASSETS.coreBanner)} alt="Realms Core" />
                    <div className="ore-realms-plan-banner-scrim" />
                    <div className="ore-realms-plan-banner-overlay">
                      <div>
                        <Typography type="header4A" style={{ color: '#ac90f3' }}>
                          Realms Core
                        </Typography>
                        <Typography type="captionShort" style={{ color: '#d0d1d4' }}>
                          轻巧双人 / 三人私密生存首选
                        </Typography>
                      </div>
                      <RealmsBrandBadge tier="core" label="2+1 人" />
                    </div>
                  </div>
                  <div className="ore-realms-plan-body">
                    <div className="ore-realms-plan-price-row">
                      <div>
                        <Typography type="header3" style={{ color: '#ac90f3' }}>
                          ¥28.00
                        </Typography>
                        <Typography type="captionShort" variant="dimmer">
                          每月自动续订 · 随时可取消
                        </Typography>
                      </div>
                      <Tag role="neutral80">最多 3 人同时在线</Tag>
                    </div>

                    <div className="ore-realms-plan-features">
                      {coreFeatures.map((feat, i) => (
                        <div key={i} className="ore-realms-plan-bullet-row">
                          <span
                            className={[
                              'ore-realms-bullet-diamond',
                              !feat.included ? 'ore-realms-bullet-diamond--dim' : '',
                            ].join(' ')}
                          />
                          <Typography
                            type="bodySmall"
                            style={{ color: feat.included ? '#ffffff' : '#777682' }}
                          >
                            {feat.text}
                          </Typography>
                        </div>
                      ))}
                    </div>

                    <NineSliceButton
                      variant="primary"
                      realms
                      fullWidth
                      onClick={() => {
                        sfx.click();
                        setToast('已选择 Realms Core (2人) 方案，正在进入结算页...');
                        ctx.onNavigate?.(`${checkoutBase}/core`);
                      }}
                    >
                      {version === 'v2' ? '订阅 Realms Core (¥28/月)' : '立即购买 Core 方案'}
                    </NineSliceButton>
                  </div>
                </div>

                {/* PDPPlus Card */}
                <div
                  className={[
                    'ore-realms-plan-card ore-realms-plan-card--plus',
                    selectedPlan === 'plus' ? 'ore-realms-plan-card--selected' : '',
                  ].join(' ')}
                  onClick={() => {
                    sfx.click();
                    setSelectedPlan('plus');
                  }}
                >
                  <div className="ore-realms-plan-banner">
                    <img src={resolveOreUrl(REALMS_ASSETS.plusBanner)} alt="Realms Plus" />
                    <div className="ore-realms-plan-banner-scrim" />
                    <span className="ore-realms-plan-ribbon">超值推荐 · 含 150+ 市场包</span>
                    <div className="ore-realms-plan-banner-overlay">
                      <div>
                        <Typography type="header4A" style={{ color: '#fb95e2' }}>
                          Realms Plus
                        </Typography>
                        <Typography type="captionShort" style={{ color: '#f4f6f9' }}>
                          10人大型联机服 + Marketplace Pass 权益
                        </Typography>
                      </div>
                      <RealmsBrandBadge tier="plus" label="10+1 人" />
                    </div>
                  </div>
                  <div className="ore-realms-plan-body">
                    <div className="ore-realms-plan-price-row" style={{ borderColor: 'rgba(232, 51, 194, 0.5)' }}>
                      <div>
                        <Typography type="header3" style={{ color: '#fb95e2' }}>
                          ¥55.00
                        </Typography>
                        <Typography type="captionShort" style={{ color: '#fb95e2' }}>
                          首月 30 天免费试用 · 之后 ¥55/月
                        </Typography>
                      </div>
                      <img
                        src={resolveOreUrl(REALMS_ASSETS.mppLogoSlim)}
                        alt="Marketplace Pass"
                        style={{ height: '2.4rem', objectFit: 'contain' }}
                      />
                    </div>

                    <div className="ore-realms-plan-features">
                      {plusFeatures.map((feat, i) => (
                        <div key={i} className="ore-realms-plan-bullet-row">
                          <span className="ore-realms-bullet-diamond" />
                          <Typography
                            type="bodySmall"
                            style={{ color: feat.highlight ? '#fb95e2' : '#ffffff' }}
                          >
                            {feat.text}
                          </Typography>
                        </div>
                      ))}
                    </div>

                    <div style={{ display: 'flex', flexDirection: 'column', gap: '0.8rem' }}>
                      <NineSliceButton
                        variant="primary"
                        realms
                        fullWidth
                        onClick={() => {
                          sfx.click();
                          setToast('已启用 Realms Plus 30 天免费试用流程...');
                          ctx.onNavigate?.(`${checkoutBase}/plus-free-trial`);
                        }}
                      >
                        开始 30 天免费试用 (Realms Plus)
                      </NineSliceButton>
                      <Button
                        variant="secondary"
                        fullWidth
                        onClick={() => {
                          sfx.click();
                          ctx.onNavigate?.(`${checkoutBase}/plus`);
                        }}
                      >
                        直接订阅 Realms Plus (¥55/月)
                      </Button>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </ScrollView>
        )}
      </VanillaScreenLayout>
    </RealmsScreenShell>
  );
}

export function RealmsPlanPickerV1Template({ ctx }: RealmsTemplateProps): React.ReactElement {
  return <RealmsPlanPickerShared ctx={ctx} version="v1" />;
}

export function RealmsPlanPickerV2Template({ ctx }: RealmsTemplateProps): React.ReactElement {
  return <RealmsPlanPickerShared ctx={ctx} version="v2" />;
}

/* ==================== 4 & 5. RealmsPlanPickerInGame V1 & V2 ==================== */

function RealmsPlanPickerInGameShared({
  ctx,
  version,
}: RealmsTemplateProps & { readonly version: 'v1' | 'v2' }): React.ReactElement {
  const sfx = useRealmsSound();
  const [notice, setNotice] = useState<string | null>(null);
  const artSrc = version === 'v2' ? REALMS_ASSETS.realmsBadgeArt : REALMS_ASSETS.realmsKeyArt;

  return (
    <RealmsScreenShell ctx={ctx}>
      <VanillaScreenLayout
        title={version === 'v2' ? '订阅 Realms 领域 (局内提示 v2)' : '订阅 Realms 领域 (局内提示 v1)'}
        onBack={() => {
          sfx.click();
          ctx.onNavigate?.('/pause');
        }}
      >
        <ScrollView inputMode={ctx.inputMode} style={{ flex: 1 }}>
          <div
            className="ore-realms-page-pad"
            style={{ flex: 1, justifyContent: 'center', alignItems: 'center', minHeight: '36rem' }}
          >
            <RealmsInlineToast message={notice} onDismiss={() => setNotice(null)} />
            <EmptyStateMessage
              title="请返回主菜单购买 Realms 订阅"
              text={
                version === 'v2'
                  ? '您当前正处于活跃的游戏世界会话中。为了确保云端权益绑定与存档安全同步，请在保存并退出当前世界后，于主菜单打开 Realms 订阅方案页。'
                  : '在游戏对局内暂时无法直接发起 Realms 订阅购买。请先保存退出到主界面，再选择 Realms Core 或 Realms Plus 方案。'
              }
              imgSrc={artSrc}
              collectionId="realms"
              buttons={[
                {
                  label: '查看方案预览',
                  role: 'primary',
                  onClick: () => {
                    sfx.click();
                    ctx.onNavigate?.(version === 'v2' ? '/realms-plan-picker-v2' : '/realms-plan-picker-v1');
                  },
                },
                {
                  label: '返回当前游戏',
                  role: 'secondary',
                  onClick: () => {
                    sfx.click();
                    setNotice('已关闭局内订阅提示');
                  },
                },
              ]}
            />
          </div>
        </ScrollView>
      </VanillaScreenLayout>
    </RealmsScreenShell>
  );
}

export function RealmsPlanPickerInGameV1Template({ ctx }: RealmsTemplateProps): React.ReactElement {
  return <RealmsPlanPickerInGameShared ctx={ctx} version="v1" />;
}

export function RealmsPlanPickerInGameV2Template({ ctx }: RealmsTemplateProps): React.ReactElement {
  return <RealmsPlanPickerInGameShared ctx={ctx} version="v2" />;
}

/* ==================== 6. RealmsPlusEndedModal (/realms-plus-ended-screen) ==================== */

export function RealmsPlusEndedModalTemplate({ ctx }: RealmsTemplateProps): React.ReactElement {
  const sfx = useRealmsSound();
  const [actionMsg, setActionMsg] = useState<string | null>(null);

  return (
    <RealmsScreenShell ctx={ctx}>
      <div className="ore-realms-inline-modal-stage">
        <Modal contained overlayRole="realms" collectionId="realms" onOverlayClick={() => ctx.onNavigate?.('/play')}>
          <Modal.Header
            collectionId="realms"
            onClose={() => {
              sfx.click();
              ctx.onNavigate?.('/play');
            }}
          >
            您的 Realms Plus 订阅已到期
          </Modal.Header>
          <Modal.Content center>
            <img
              src={resolveOreUrl(REALMS_ASSETS.realmsMissing)}
              alt="Realms Plus Expired"
              style={{ width: '16rem', height: '6rem', objectFit: 'contain', imageRendering: 'pixelated' }}
            />
            <Typography type="header5A" align="center">
              「星辉筑梦领域」当前处于暂停状态
            </Typography>
            <Modal.Paragraphs
              center
              paragraphs={[
                '您的 Realms Plus 10人订阅已过期，好友暂时无法加入该领域，但您的所有世界存档与 18 个月云端备份均完整保留。',
                '立即续订即可瞬间恢复「翡翠山谷主城」及 150+ 款 Marketplace 市场内容包访问权限。',
              ]}
            />
            {actionMsg && (
              <Tag role="primaryTint" bordered collectionId="realms">
                {actionMsg}
              </Tag>
            )}
          </Modal.Content>
          <Modal.Buttons>
            <NineSliceButton
              variant="primary"
              realms
              fullWidth
              data-testid="realms-plus-subscription-expired-renew-subscription-button"
              onClick={() => {
                sfx.click();
                setActionMsg('正在跳转续订 Realms Plus...');
                ctx.onNavigate?.('/realms-plan-picker-v2');
              }}
            >
              立即续订 Realms Plus
            </NineSliceButton>
            <Spacing size={1} />
            <Button
              variant="secondary"
              fullWidth
              data-testid="realms-plus-subscription-expired-more-info-button"
              onClick={() => {
                sfx.click();
                setActionMsg('已打开过期存档保留与下载说明');
                ctx.onNavigate?.('/realms-help-guides');
              }}
            >
              了解更多与备份下载说明
            </Button>
          </Modal.Buttons>
        </Modal>
      </div>
    </RealmsScreenShell>
  );
}

/* ==================== 7. ReconcileRealm (/reconcile-realm) ==================== */

export function ReconcileRealmTemplate({ ctx }: RealmsTemplateProps): React.ReactElement {
  const sfx = useRealmsSound();
  const narrow = isEffectiveNarrow(ctx);
  const [selectedId, setSelectedId] = useState<string>('ent-plus-10');
  const [reconciling, setReconciling] = useState(false);
  const [toast, setToast] = useState<string | null>(null);

  const entitlements = isPresetEmpty(ctx.mockPreset)
    ? []
    : [
        {
          id: 'ent-plus-10',
          title: 'Realms Plus 10人订阅权益（未绑定世界）',
          store: 'Microsoft Store · 订单 #MS-2026-8841',
          tier: 'plus' as const,
          status: '可立即激活',
        },
        {
          id: 'ent-core-2',
          title: 'Realms Core 2人续费权益（待调和）',
          store: 'Xbox Live · 订单 #XB-2026-5102',
          tier: 'core' as const,
          status: '可绑定至现有领域',
        },
      ];

  return (
    <RealmsScreenShell ctx={ctx}>
      <NavigationBarLayout
        onBackButton={() => {
          sfx.click();
          ctx.onNavigate?.('/play');
        }}
        center={<Typography type="header5A">调和未使用的 Realms 订阅权益</Typography>}
        right={<RealmsBrandBadge tier="plus" label="Reconcile" />}
        collectionId="realms"
        footer={
          <div className="ore-realms-row-between" style={{ width: '100%', padding: '0.6rem 1.4rem' }}>
            <Typography type="captionShort" variant="dimmer">
              若您已完成商店扣款但未生成领域，可在此一键同步并创建领域
            </Typography>
            <NineSliceButton
              variant="primary"
              realms
              disabled={entitlements.length === 0}
              onClick={() => {
                sfx.click();
                setReconciling(true);
              }}
            >
              应用所选权益并创建领域
            </NineSliceButton>
          </div>
        }
      >
        {isPresetError(ctx.mockPreset) ? (
          <RealmsErrorPanel
            title="权益同步失败"
            description="无法连接应用商店验证 Realms 购买收据，请确认已登录购买时使用的 Microsoft 账户。"
            onRetry={() => setToast('已重新发起 realmsAvailableEntitlementQuery')}
            onBack={() => ctx.onNavigate?.('/play')}
          />
        ) : (
          <ScrollView inputMode={ctx.inputMode} style={{ flex: 1 }}>
            <div className={['ore-realms-page-pad', narrow ? 'ore-realms-page-pad--narrow' : ''].join(' ')}>
              <RealmsInlineToast message={toast} onDismiss={() => setToast(null)} />
              <Banner role="informative" icon="Information" collectionId="realms">
                <Banner.Text>
                  检测到您的账户下有尚未绑定到世界的有效 Realms 商店收据。请选择一项权益进行调和。
                </Banner.Text>
              </Banner>

              {entitlements.length === 0 ? (
                <EmptyStateMessage
                  title="没有待调和的未使用权益"
                  text="您当前所有 Realms 订阅均已正常绑定到对应领域服务器。"
                  imgSrc={REALMS_ASSETS.realmsEmpty}
                  collectionId="realms"
                  buttons={[
                    {
                      label: '前往选择领域',
                      role: 'primary',
                      onClick: () => ctx.onNavigate?.('/realms-choose-realm/realm-subscriptions'),
                    },
                  ]}
                />
              ) : (
                <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
                  {entitlements.map((ent) => {
                    const active = selectedId === ent.id;
                    return (
                      <SemanticListItem
                        key={ent.id}
                        role={active ? 'primary' : 'neutral'}
                        tall
                        collectionId="realms"
                      >
                        <SemanticListItem.Action
                          onClick={() => {
                            sfx.click();
                            setSelectedId(ent.id);
                          }}
                        >
                          <SemanticListItem.Icon icon="RealmsSwirl" sizeRem={2.4} />
                          <SemanticListItem.Main>
                            <Typography type="header5B">{ent.title}</Typography>
                            <Typography type="captionShort" variant="dimmer">
                              {ent.store}
                            </Typography>
                          </SemanticListItem.Main>
                          <SemanticListItem.Cell>
                            <Tag role={active ? 'primaryTint' : 'neutral80'} collectionId="realms">
                              {active ? '已选中' : ent.status}
                            </Tag>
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

        {reconciling && (
          <SpecializedModals.AsyncProgressModal
            contained
            title="正在调和 Realms 订阅权益"
            description="正在核验商店凭证并为您分配专属云端领域节点，请稍候..."
            onCancel={() => {
              sfx.click();
              setReconciling(false);
              setToast('已取消调和请求');
            }}
          />
        )}
      </NavigationBarLayout>
    </RealmsScreenShell>
  );
}

/* ==================== 8 & 9. RealmsPurchaseComplete V1 & V2 ==================== */

function RealmsPurchaseCompleteShared({
  ctx,
  version,
}: RealmsTemplateProps & { readonly version: 'v1' | 'v2' }): React.ReactElement {
  const sfx = useRealmsSound();
  const realm = MOCK_REALMS[0];
  const [showHardcoreWarn, setShowHardcoreWarn] = useState(ctx.mockPreset === 'error');
  const [toast, setToast] = useState<string | null>(null);

  return (
    <RealmsScreenShell ctx={ctx}>
      <ScrollView inputMode={ctx.inputMode} style={{ flex: 1 }}>
        <CenteredPageLayout
          title={version === 'v2' ? '领域创建完成！(v2)' : '欢迎来到你的新领域！(v1)'}
          narrow={isEffectiveNarrow(ctx)}
          align="center"
          onBack={() => {
            sfx.click();
            ctx.onNavigate?.('/play');
          }}
          footer={
            <div className="ore-realms-row-wrap" style={{ justifyContent: 'center', width: '100%' }}>
              <NineSliceButton
                variant="primary"
                realms
                onClick={() => {
                  sfx.click();
                  setToast(`正在加入「${realm.name}」...`);
                  ctx.onNavigate?.('/realms-join-from-backend-transient/realm-1/10');
                }}
              >
                立即开始游玩
              </NineSliceButton>
              <Button
                variant="secondary"
                Icon="Settings"
                onClick={() => {
                  sfx.click();
                  ctx.onNavigate?.('/realms/realm-1/hub?tab=World&item=Slots');
                }}
              >
                打开 Realms Hub 配置
              </Button>
            </div>
          }
        >
          <RealmsInlineToast message={toast} onDismiss={() => setToast(null)} />
          <Image
            src={version === 'v2' ? REALMS_ASSETS.plusBanner : REALMS_ASSETS.realmCreated}
            alt="Realm Created"
            aspectRatio="16:9"
            width="100%"
            style={{ maxWidth: '46rem', border: '0.2rem solid #1e1e1f' }}
          />
          <Spacing size={2} />
          <RealmsBrandBadge tier="plus" label={`Realms Plus · ${realm.friendlyId}`} />
          <Spacing size={1} />
          <Typography type="header3" align="center" shadow>
            「{realm.name}」已准备就绪！
          </Typography>
          <Typography type="body" variant="dimmer" align="center">
            初始世界「{realm.slotName}」已成功部署至官方云端节点。现在你可以直接进入建造，或立即邀请好友加入你的领域。
          </Typography>

          {version === 'v2' && (
            <>
              <Spacing size={2} />
              <div className="ore-realms-box ore-realms-box--purple" style={{ width: '100%', maxWidth: '46rem' }}>
                <div className="ore-realms-row-between">
                  <div style={{ display: 'flex', alignItems: 'center', gap: '1rem' }}>
                    <PlayerAvatar.List
                      playerXuids={['steve', 'alex', 'noor']}
                      profileImageUrls={[
                        REALMS_ASSETS.steveThumb,
                        REALMS_ASSETS.alexThumb,
                        REALMS_ASSETS.defaultAvatar,
                      ]}
                    />
                    <div>
                      <Typography type="bodySmall">小队成员已就绪 (3人)</Typography>
                      <Typography type="captionShort" variant="dimmer">
                        可随你一同传送进入新建领域
                      </Typography>
                    </div>
                  </div>
                  <Button
                    variant="secondary"
                    Icon="Invite"
                    onClick={() => {
                      sfx.click();
                      ctx.onNavigate?.('/realms/realm-1/members/invite');
                    }}
                  >
                    邀请更多好友
                  </Button>
                </div>
              </div>
            </>
          )}
        </CenteredPageLayout>
      </ScrollView>

      {showHardcoreWarn && (
        <Modal contained overlayRole="realms" collectionId="realms" onOverlayClick={() => setShowHardcoreWarn(false)}>
          <Modal.Header onClose={() => setShowHardcoreWarn(false)} collectionId="realms">
            极限模式世界提醒
          </Modal.Header>
          <Modal.Content>
            <Modal.Text>
              您即将以极限模式（Hardcore）启动此新建领域：角色死亡后将无法重生，只能以旁观者视角观战。确定继续吗？
            </Modal.Text>
          </Modal.Content>
          <Modal.Buttons horizontal>
            <Button
              variant="destructive"
              data-testid="hardcore-warning-submit"
              onClick={() => {
                sfx.hardcore();
                setShowHardcoreWarn(false);
                setToast('已确认极限模式启动');
              }}
            >
              确认进入
            </Button>
            <Button
              variant="secondary"
              data-testid="hardcore-warning-cancel"
              onClick={() => {
                sfx.click();
                setShowHardcoreWarn(false);
              }}
            >
              取消
            </Button>
          </Modal.Buttons>
        </Modal>
      )}
    </RealmsScreenShell>
  );
}

export function RealmsPurchaseCompleteV1Template({ ctx }: RealmsTemplateProps): React.ReactElement {
  return <RealmsPurchaseCompleteShared ctx={ctx} version="v1" />;
}

export function RealmsPurchaseCompleteV2Template({ ctx }: RealmsTemplateProps): React.ReactElement {
  return <RealmsPurchaseCompleteShared ctx={ctx} version="v2" />;
}

/* ==================== 10 & 11. RealmsPurchaseSubscription V1 & V2 ==================== */

function RealmsPurchaseSubscriptionShared({
  ctx,
  version,
}: RealmsTemplateProps & { readonly version: 'v1' | 'v2' }): React.ReactElement {
  const sfx = useRealmsSound();
  const narrow = isEffectiveNarrow(ctx);
  const subType =
    ctx.variant === 'core' || ctx.variant === 'plus' || ctx.variant === 'plus-free-trial'
      ? ctx.variant
      : 'plus-free-trial';

  const [realmName, setRealmName] = useState('星辉筑梦领域');
  const [agreeTerms, setAgreeTerms] = useState(true);
  const [agreeRecurring, setAgreeRecurring] = useState(true);
  const [showCheckoutModal, setShowCheckoutModal] = useState(false);

  const isCore = subType === 'core';
  const isTrial = subType === 'plus-free-trial';
  const planTitle = isCore
    ? 'Realms Core (2+1人)'
    : isTrial
      ? 'Realms Plus 30 天免费试用 (10+1人)'
      : 'Realms Plus (10+1人)';
  const priceDisplay = isCore ? '¥28.00 / 月' : isTrial ? '首月 ¥0.00（次月起 ¥55.00/月）' : '¥55.00 / 月';
  const canSubmit = realmName.trim().length > 0 && agreeTerms && agreeRecurring;

  return (
    <RealmsScreenShell ctx={ctx}>
      <VanillaScreenLayout
        title={version === 'v2' ? '确认 Realms 订阅订单 (v2)' : '确认 Realms 订阅订单 (v1)'}
        onBack={() => {
          sfx.click();
          ctx.onNavigate?.(version === 'v2' ? '/realms-plan-picker-v2' : '/realms-plan-picker-v1');
        }}
        navbarRight={<RealmsBrandBadge tier={isCore ? 'core' : 'plus'} label={planTitle} />}
      >
        {isPresetError(ctx.mockPreset) ? (
          <RealmsErrorPanel
            title="支付结算初始化失败"
            description="realmsPurchaseQuery 返回错误：无法与商店结算网关建立连接，或账户存在待处理订单。"
            onRetry={() => ctx.onNavigate?.('/reconcile-realm')}
            onBack={() => ctx.onNavigate?.('/realms-plan-picker-v2')}
          />
        ) : (
          <ScrollView inputMode={ctx.inputMode} style={{ flex: 1 }}>
            <div className={['ore-realms-page-pad', narrow ? 'ore-realms-page-pad--narrow' : ''].join(' ')}>
              <div className={['ore-realms-two-col', narrow ? 'ore-realms-two-col--narrow' : ''].join(' ')}>
                {/* Left Column: Realm Naming + Terms Checkboxes */}
                <div style={{ display: 'flex', flexDirection: 'column', gap: '1.2rem' }}>
                  <SectionHeader
                    title="1. 为你的新领域命名"
                    description="领域名称将显示在受邀好友的联机列表与 Realms Stories 中，后续随时可修改。"
                  />
                  <ProfanityFilteredTextField
                    label="领域名称"
                    value={realmName}
                    onChange={setRealmName}
                    placeholder="输入领域名称，例如：星辉筑梦领域"
                    maxLength={32}
                    clearable
                    description="内置官方敏感词过滤保护（ProfanityFilteredTextField）。"
                  />

                  <SectionHeader title="2. 订阅协议与续费条款" />
                  <div data-testid="realms-purchase-terms-conditions">
                    <CheckboxRow
                      title="我已阅读并同意 Minecraft 最终用户许可协议与 Realms 服务条款"
                      description="您的领域将遵守 Minecraft 社区标准与在线安全准则。"
                      value={agreeTerms}
                      onChange={setAgreeTerms}
                    />
                  </div>
                  <div data-testid="realms-purchase-terms-conditions-extra">
                    <CheckboxRow
                      title="我了解该订阅按月自动续费，并可随时在商店账户管理中取消"
                      description={
                        isTrial
                          ? '30 天免费试用结束后将按 ¥55.00/月续费，到期前随时取消不会扣费。'
                          : '本次订阅立即生效，下个账单周期自动续订。'
                      }
                      value={agreeRecurring}
                      onChange={setAgreeRecurring}
                    />
                  </div>
                  <OptionPanel isTransparent border={false}>
                    <InlineParagraph>
                      <Typography type="captionShort" tag="span" variant="dimmer">
                        查看完整政策：
                      </Typography>{' '}
                      <Link onClick={() => sfx.click()}>Minecraft 服务条款</Link>
                      {' · '}
                      <Link onClick={() => sfx.click()}>隐私声明</Link>
                    </InlineParagraph>
                  </OptionPanel>
                </div>

                {/* Right Column: Order Summary Card */}
                <div className="ore-realms-box ore-realms-box--purple">
                  <Image
                    src={isCore ? REALMS_ASSETS.coreBanner : REALMS_ASSETS.plusBanner}
                    alt={planTitle}
                    aspectRatio="16:9"
                    style={{ border: '0.2rem solid #1e1e1f' }}
                  />
                  <Typography type="header4B" style={{ color: isCore ? '#ac90f3' : '#fb95e2' }}>
                    {planTitle}
                  </Typography>
                  <div className="ore-realms-row-between">
                    <Typography type="bodySmall" variant="dimmer">
                      领域名称
                    </Typography>
                    <Typography type="bodySmall">{realmName || '未命名领域'}</Typography>
                  </div>
                  <div className="ore-realms-row-between">
                    <Typography type="bodySmall" variant="dimmer">
                      同时在线人数
                    </Typography>
                    <Typography type="bodySmall">{isCore ? '服主 + 2 人' : '服主 + 10 人'}</Typography>
                  </div>
                  <div className="ore-realms-row-between">
                    <Typography type="bodySmall" variant="dimmer">
                      结算渠道
                    </Typography>
                    <Typography type="bodySmall">
                      {version === 'v2' ? 'Commerce v2 Entitlement' : 'Legacy Store v1'}
                    </Typography>
                  </div>
                  <div
                    className="ore-realms-plan-price-row"
                    style={{ marginTop: '0.4rem' }}
                  >
                    <Typography type="bodySmall">应付金额</Typography>
                    <Typography type="header5A" style={{ color: '#fb95e2' }}>
                      {priceDisplay}
                    </Typography>
                  </div>

                  <NineSliceButton
                    variant="primary"
                    realms
                    fullWidth
                    disabled={!canSubmit}
                    onClick={() => {
                      sfx.click();
                      setShowCheckoutModal(true);
                    }}
                  >
                    {isTrial ? '确认开启 30 天免费试用' : `确认订阅 (${priceDisplay})`}
                  </NineSliceButton>
                  <Button
                    variant="secondary"
                    fullWidth
                    Icon="QuestionMark"
                    onClick={() => {
                      sfx.click();
                      ctx.onNavigate?.('/reconcile-realm');
                    }}
                  >
                    已扣款未到账？调和订阅权益
                  </Button>
                </div>
              </div>
            </div>
          </ScrollView>
        )}

        {showCheckoutModal && (
          <Modal contained overlayRole="realms" collectionId="realms" onOverlayClick={() => setShowCheckoutModal(false)}>
            <Modal.Header onClose={() => setShowCheckoutModal(false)} collectionId="realms">
              完成商店支付模拟
            </Modal.Header>
            <Modal.Content center>
              <Icon name="RealmsSwirl" width="4rem" height="4rem" color="#ac90f3" />
              <Typography type="header5A" align="center">
                「{realmName}」订阅已验证通过！
              </Typography>
              <Modal.Text center>
                点击下方按钮进入购买完成庆祝界面，立即初始化云端世界。
              </Modal.Text>
            </Modal.Content>
            <Modal.Buttons horizontal>
              <NineSliceButton
                variant="primary"
                realms
                onClick={() => {
                  sfx.click();
                  setShowCheckoutModal(false);
                  ctx.onNavigate?.(
                    version === 'v2' ? '/realms-purchase-complete-v2/realm-1' : '/realms-purchase-complete-v1/realm-1',
                  );
                }}
              >
                前往完成界面
              </NineSliceButton>
              <Button variant="secondary" onClick={() => setShowCheckoutModal(false)}>
                留在结算页
              </Button>
            </Modal.Buttons>
          </Modal>
        )}
      </VanillaScreenLayout>
    </RealmsScreenShell>
  );
}

export function RealmsPurchaseSubscriptionV1Template({ ctx }: RealmsTemplateProps): React.ReactElement {
  return <RealmsPurchaseSubscriptionShared ctx={ctx} version="v1" />;
}

export function RealmsPurchaseSubscriptionV2Template({ ctx }: RealmsTemplateProps): React.ReactElement {
  return <RealmsPurchaseSubscriptionShared ctx={ctx} version="v2" />;
}
