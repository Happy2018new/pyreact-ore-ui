import React, { useEffect, useMemo, useState } from 'react';
import { useSound } from '../../core/sound';
import {
  AsyncImage,
  BaseTextField,
  Button,
  CenteredPageLayout,
  CheckboxRow,
  Divider,
  Grid,
  Icon,
  Link,
  OptionPanel,
  PlayerAvatar,
  ResponsiveGrid,
  SemanticTokenProvider,
  Spacing,
  TextField,
  Toggles,
  Typography,
  VanillaScreenLayout,
} from '../../components/menus_core';
import {
  Accordion,
  Banner,
  Card,
  EmptyStateMessage,
  ErrorModal,
  Modal,
  NavigationBarLayout,
  Overlay,
  Pagination,
  ProgressSpinnerModal,
  ScrollView,
  SectionHeader,
  Tag,
  type MarketplaceItemData,
} from '../../components/menus_containers';
import type { T2TemplateRenderContext } from '../types';
import {
  ASSETS,
  CURRENT_USER,
  MOCK_FRIENDS,
  MOCK_MARKETPLACE_ITEMS,
  TemplateViewport,
  isEffectiveNarrow,
  isZhLocale,
  type MockPlayer,
} from './mockData';

function LocalizedMarketplaceCard({
  item,
  locale,
  onClick,
}: {
  readonly item: MarketplaceItemData;
  readonly locale?: string;
  readonly onClick?: () => void;
}): React.ReactElement {
  const zh = isZhLocale(locale);
  const onSale = item.salePriceCoins !== undefined && item.salePriceCoins < item.priceCoins;
  const discountPct = onSale
    ? Math.round(((item.priceCoins - (item.salePriceCoins ?? 0)) / Math.max(1, item.priceCoins)) * 100)
    : 0;

  return (
    <div className="ore-mc-mpcard" style={{ width: '100%', minWidth: 0 }}>
      <Card onClick={onClick} decreasedHeightOnPress>
        <div className="ore-mc-mpcard-media">
          <img
            src={item.imageSrc ?? ASSETS.shot1}
            alt={item.title}
            style={{ width: '100%', height: '100%', objectFit: 'cover', display: 'block' }}
          />
          {item.customTopLeftBadge && (
            <div className="ore-mc-mpcard-corner tl">
              <Tag role="informative" bordered>
                {item.customTopLeftBadge}
              </Tag>
            </div>
          )}
          {(item.isNew || onSale) && (
            <div className="ore-mc-mpcard-corner tr">
              {item.isNew && (
                <Tag role="primaryTint" bordered>
                  {zh ? '新品' : 'NEW'}
                </Tag>
              )}
              {onSale && (
                <Tag role="destructive" bordered>
                  -{discountPct}%
                </Tag>
              )}
            </div>
          )}
          {item.isAddOn && (
            <div className="ore-mc-mpcard-corner bl">
              <Tag role="neutralAlpha60" icon="AddOns">
                {zh ? '附加内容' : 'ADD-ON'}
              </Tag>
            </div>
          )}
          {item.isMarketplacePass && (
            <div className="ore-mc-mpcard-corner br">
              <div className="ore-mc-minecoin-shimmer">PASS</div>
            </div>
          )}
        </div>

        <Card.Information>
          <div
            style={{
              fontSize: '1.4rem',
              overflow: 'hidden',
              textOverflow: 'ellipsis',
              whiteSpace: 'nowrap',
            }}
          >
            {item.title}
          </div>
          <div
            style={{
              fontSize: '1.2rem',
              color: '#b1b2b5',
              overflow: 'hidden',
              textOverflow: 'ellipsis',
              whiteSpace: 'nowrap',
            }}
          >
            {zh ? `作者：${item.creator}` : `by ${item.creator}`}
          </div>
          <div
            style={{
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'space-between',
              marginTop: '0.2rem',
            }}
          >
            <div style={{ display: 'inline-flex', alignItems: 'center', gap: '0.3rem', fontSize: '1.2rem' }}>
              <Icon name="Rate" type="small" color="#ffe866" />
              <span>{(item.rating ?? 4.7).toFixed(1)}</span>
            </div>
            <div style={{ display: 'inline-flex', alignItems: 'center', gap: '0.4rem', fontSize: '1.3rem' }}>
              {onSale && (
                <span style={{ textDecoration: 'line-through', color: '#b1b2b5', fontSize: '1.1rem' }}>
                  {item.priceCoins}
                </span>
              )}
              <span style={{ color: '#ffe866' }}>
                {onSale ? item.salePriceCoins : item.priceCoins} {zh ? '矿币' : 'MC'}
              </span>
            </div>
          </div>
          {onSale && item.saleCountdown && (
            <div style={{ fontSize: '1.1rem', color: '#ff8080' }}>
              {zh ? `剩余 ${item.saleCountdown}` : `Ends in ${item.saleCountdown}`}
            </div>
          )}
        </Card.Information>
      </Card>
    </div>
  );
}

/* ==========================================================================
 * 1. GiftingFriends (gifting_friends)
 * Select friend recipient for Marketplace gift purchase (daily quota + eligibility)
 * ========================================================================== */

export function GiftingFriendsTemplate({
  ctx,
}: {
  readonly ctx: T2TemplateRenderContext;
}): React.ReactElement {
  const { play } = useSound();
  const preset = ctx.mockPreset ?? 'default';

  const [selectedXuid, setSelectedXuid] = useState<string>(MOCK_FRIENDS[0].xuid);
  const [ineligibleError, setIneligibleError] = useState<string | null>(null);

  const friends = preset === 'empty' ? [] : MOCK_FRIENDS.filter((p) => p.isFriend);
  const selectedFriend = friends.find((f) => f.xuid === selectedXuid) ?? friends[0] ?? null;

  const handleChoose = (friend: MockPlayer): void => {
    if (!friend.giftEligible) {
      play('ui.reject');
      setIneligibleError(friend.giftIneligibleReason ?? '当前无法发送礼物。');
      return;
    }
    play('random.click');
    setIneligibleError(null);
    setSelectedXuid(friend.xuid);
  };

  return (
    <TemplateViewport ctx={ctx}>
      <VanillaScreenLayout title="选择赠礼对象" onBack={() => ctx.onNavigate?.('/oreui-marketplace/wishlist')}>
        <ScrollView inputMode={ctx.inputMode} style={{ flex: 1 }}>
          <div className="ore-t2-sm-scroll-pad" style={{ maxWidth: '72rem', margin: '0 auto' }}>
            <OptionPanel>
              <div style={{ display: 'flex', alignItems: 'center', gap: '1.4rem', flexWrap: 'wrap' }}>
                <img
                  src={ASSETS.giftImage}
                  alt="赠礼"
                  style={{ width: '12.8rem', height: '4.8rem', objectFit: 'contain', imageRendering: 'pixelated' }}
                />
                <div style={{ flex: 1, minWidth: '18rem' }}>
                  <Typography type="header6">赠送：奇幻龙裔冒险包</Typography>
                  <Typography type="captionShort" variant="dimmer">
                    今日剩余赠礼数量：3/5 · 830 Minecoins 或 ¥35.00
                  </Typography>
                </div>
                <span className="ore-t2-sm-gold-pill">830 MC</span>
              </div>
            </OptionPanel>

            {preset === 'error' ? (
              <EmptyStateMessage
                imgSrc={ASSETS.marketplaceError}
                title="连接失败"
                text="当前无法连接到 Minecraft 商店，请稍后再试！"
                buttons={[{ label: '返回', role: 'primary', onClick: () => ctx.onNavigate?.('/play') }]}
              />
            ) : friends.length === 0 ? (
              <EmptyStateMessage
                imgSrc={ASSETS.peopleEmpty}
                title="没有可赠送礼物的好友"
                text="没有可赠送礼物的好友。先去添加几位 Xbox Live 好友吧！"
                buttons={[
                  {
                    label: '搜索玩家',
                    role: 'primary',
                    onClick: () => ctx.onNavigate?.('/add-friend/false'),
                  },
                ]}
              />
            ) : (
              <>
                {ineligibleError && (
                  <Banner role="destructive" icon="Warning" onClose={() => setIneligibleError(null)}>
                    无法赠送：{ineligibleError}
                  </Banner>
                )}

                <div style={{ display: 'flex', flexDirection: 'column', gap: '0.8rem' }}>
                  {friends.map((f) => {
                    const isPicked = selectedFriend?.xuid === f.xuid && f.giftEligible;
                    return (
                      <div
                        key={f.xuid}
                        className={`ore-t2-sm-player-row ${isPicked ? 'is-selected' : ''}`}
                        style={{ cursor: 'pointer', opacity: f.giftEligible ? 1 : 0.65 }}
                        onClick={() => handleChoose(f)}
                      >
                        <PlayerAvatar src={f.avatar} variant="medium" status={f.status} />
                        <div className="ore-t2-sm-player-meta">
                          <Typography type="body">{f.gamertag}</Typography>
                          <Typography type="captionShort" variant="dimmer">
                            {f.giftEligible ? f.presenceText : f.giftIneligibleReason}
                          </Typography>
                        </div>
                        {f.giftEligible ? (
                          <Tag role={isPicked ? 'primary' : 'neutral100'}>
                            {isPicked ? '已选择' : '可赠送'}
                          </Tag>
                        ) : (
                          <Tag role="destructiveTint">不可赠送</Tag>
                        )}
                      </div>
                    );
                  })}
                </div>

                <Divider />
                <div style={{ display: 'flex', justifyContent: 'flex-end', gap: '0.8rem' }}>
                  <Button variant="secondary" onClick={() => ctx.onNavigate?.('/oreui-marketplace/wishlist')}>
                    取消
                  </Button>
                  <Button
                    variant="primary"
                    disabled={!selectedFriend || !selectedFriend.giftEligible}
                    onClick={() => ctx.onNavigate?.('/gifting-purchase-confirm')}
                  >
                    赠送给 {selectedFriend?.gamertag ?? '好友'}
                  </Button>
                </div>
              </>
            )}
          </div>
        </ScrollView>
      </VanillaScreenLayout>
    </TemplateViewport>
  );
}

/* ==========================================================================
 * 2. GiftingPurchaseConfirm (gifting_purchase_confirm)
 * Confirm gift purchase: virtual-currency (Minecoins) vs cash + legal checkbox
 * ========================================================================== */

export function GiftingPurchaseConfirmTemplate({
  ctx,
}: {
  readonly ctx: T2TemplateRenderContext;
}): React.ReactElement {
  const { play } = useSound();
  const narrow = isEffectiveNarrow(ctx);

  const [paymentMode, setPaymentMode] = useState<'virtual-currency' | 'cash'>(() =>
    ctx.variant === 'cash' ? 'cash' : 'virtual-currency',
  );
  const [agreed, setAgreed] = useState(false);
  const [purchasing, setPurchasing] = useState(false);

  useEffect(() => {
    if (ctx.variant === 'cash' || ctx.variant === 'virtual-currency') {
      setPaymentMode(ctx.variant);
    }
  }, [ctx.variant]);

  const handleConfirm = (): void => {
    if (!agreed) {
      play('ui.reject');
      return;
    }
    play('random.click');
    setPurchasing(true);
    window.setTimeout(() => {
      setPurchasing(false);
      ctx.onNavigate?.('/gifting-purchase-complete');
    }, 600);
  };

  return (
    <TemplateViewport ctx={ctx}>
      <div className="ore-t2-sm-backdrop-scene" style={{ overflowY: 'auto' }}>
        <CenteredPageLayout
          title="确认购买"
          narrow={narrow}
          onBack={() => ctx.onNavigate?.('/gifting-friends')}
          footer={
            <div style={{ display: 'flex', flexDirection: 'column', gap: '0.8rem', width: '100%' }}>
              <Button
                variant="hero"
                fullWidth
                disabled={!agreed || purchasing}
                onClick={handleConfirm}
              >
                {purchasing
                  ? '正在购买……'
                  : paymentMode === 'virtual-currency'
                    ? '用 Minecoins 购买 (830 Minecoins)'
                    : '现金购买 (¥35.00)'}
              </Button>
              <Button variant="secondary" fullWidth onClick={() => ctx.onNavigate?.('/gifting-friends')}>
                返回更改收礼人
              </Button>
            </div>
          }
        >
          <OptionPanel>
            <div style={{ display: 'flex', gap: '1.2rem', alignItems: 'center', flexWrap: 'wrap' }}>
              <img
                src={ASSETS.shot1}
                alt="奇幻龙裔冒险包"
                style={{ width: '11rem', height: '6.2rem', objectFit: 'cover', border: '0.2rem solid #1e1e1f' }}
              />
              <div style={{ flex: 1, minWidth: '16rem' }}>
                <Typography type="header6">奇幻龙裔冒险包</Typography>
                <Typography type="captionShort" variant="dimmer">
                  作者：Noxcrew
                </Typography>
                <Spacing size={1} />
                <div style={{ display: 'flex', alignItems: 'center', gap: '0.6rem' }}>
                  <Typography type="captionShort" variant="dimmer">
                    赠送给：
                  </Typography>
                  <PlayerAvatar src={MOCK_FRIENDS[0].avatar} variant="small" status="in_game" />
                  <Typography type="bodySmall">{MOCK_FRIENDS[0].gamertag}</Typography>
                </div>
              </div>
              <div style={{ textAlign: 'right' }}>
                {paymentMode === 'virtual-currency' ? (
                  <span className="ore-t2-sm-gold-pill">830 Minecoins</span>
                ) : (
                  <Tag role="primary" bordered>
                    ¥35.00
                  </Tag>
                )}
              </div>
            </div>
          </OptionPanel>

          <Spacing size={2} />
          <Toggles
            title="支付方式"
            narrow={narrow}
            value={paymentMode}
            onChange={(v) => setPaymentMode(v as 'virtual-currency' | 'cash')}
            options={[
              { value: 'virtual-currency', label: '用 Minecoins 购买 (830 MC)' },
              { value: 'cash', label: '现金购买 (¥35.00)' },
            ]}
          />

          <Spacing size={2} />
          <OptionPanel indented>
            <Typography type="captionShort" variant="dimmer">
              发送此礼物即表示您同意 Minecraft 最终用户许可协议和微软服务协议，并认可微软隐私声明。所有礼物购买交易均为最终交易。礼物一经送出，除适用法律另有规定外，无法取消、退款、交换或转让。
            </Typography>
            <Spacing size={1} />
            <div style={{ display: 'flex', gap: '1.2rem', flexWrap: 'wrap' }}>
              <Link onClick={() => play('random.click')}>最终用户许可协议</Link>
              <Link onClick={() => play('random.click')}>服务协议</Link>
              <Link onClick={() => play('random.click')}>隐私政策</Link>
            </div>
            {paymentMode === 'virtual-currency' && (
              <>
                <Spacing size={1} />
                <Typography type="captionShort" variant="dimmest">
                  Minecoin 购买需遵守平台商店的条款与条件。
                </Typography>
              </>
            )}
          </OptionPanel>

          <Spacing size={2} />
          <CheckboxRow
            title="我同意上述赠礼条款。"
            description="勾选后即可完成本次赠礼结算"
            value={agreed}
            onChange={setAgreed}
          />
        </CenteredPageLayout>
      </div>
    </TemplateViewport>
  );
}

/* ==========================================================================
 * 3. GiftingPurchaseComplete (gifting_purchase_complete)
 * Gift purchase completion celebration summary
 * ========================================================================== */

export function GiftingPurchaseCompleteTemplate({
  ctx,
}: {
  readonly ctx: T2TemplateRenderContext;
}): React.ReactElement {
  return (
    <TemplateViewport ctx={ctx}>
      <div className="ore-t2-sm-backdrop-scene" style={{ justifyContent: 'center' }}>
        <CenteredPageLayout
          title="购买完成"
          align="center"
          disableBackButton
          footer={
            <Button
              variant="hero"
              fullWidth
              onClick={() => ctx.onNavigate?.('/oreui-marketplace/wishlist')}
            >
              完成
            </Button>
          }
        >
          <img
            src={ASSETS.giftsArt}
            alt="礼物已送达"
            style={{ width: '12rem', height: '12rem', imageRendering: 'pixelated' }}
          />
          <Spacing size={2} />
          <Typography type="header3" align="center">
            你的礼物正在送达
          </Typography>
          <Spacing size={1} />
          <Typography type="body" variant="dimmer" align="center">
            已赠送给 {MOCK_FRIENDS[0].gamertag}
          </Typography>
          <Spacing size={2} />
          <OptionPanel>
            <div style={{ display: 'flex', alignItems: 'center', gap: '1.2rem' }}>
              <img
                src={ASSETS.shot1}
                alt="奇幻龙裔冒险包"
                style={{ width: '9.6rem', height: '5.4rem', objectFit: 'cover', border: '0.2rem solid #1e1e1f' }}
              />
              <div>
                <Typography type="header6">奇幻龙裔冒险包</Typography>
                <Typography type="captionShort" variant="dimmer">
                  收礼人下次登录《Minecraft》即可在收件箱领取。
                </Typography>
              </div>
            </div>
          </OptionPanel>
        </CenteredPageLayout>
      </div>
    </TemplateViewport>
  );
}

/* ==========================================================================
 * 4. MarketplacePassPDP (marketplace_pass_pdp)
 * Marketplace Pass hero + ResponsiveShelf + Pass vs Realms Plus comparison + FAQ
 * ========================================================================== */

export function MarketplacePassPDPTemplate({
  ctx,
}: {
  readonly ctx: T2TemplateRenderContext;
}): React.ReactElement {
  const { play } = useSound();
  const narrow = isEffectiveNarrow(ctx);
  const [subscribedToast, setSubscribedToast] = useState<string | null>(null);

  const zh = isZhLocale(ctx.locale);
  const heroBullets = zh
    ? [
        '创作者制作的优质精选内容，包括玩家的最爱',
        '专属角色编辑器套装，即使订阅结束也可永久保留',
        'Marketplace Pass 目录 33% 折扣',
      ]
    : [
        'Curated creator-made content including player favorites',
        'Exclusive Character Creator items yours to keep even after cancelling',
        '33% off Marketplace Pass catalog content',
      ];

  const passFeatures = [
    '每月精选优质内容',
    '附加内容、世界、皮肤及更多',
    'Marketplace Pass 内容享33%折扣',
    '专属角色创建器套装',
  ];

  const realmsPlusFeatures = [
    '你和另外10位好友',
    '个人服务器全天候开放',
    '好友可在服务器上免费游玩',
    '包含 Marketplace Pass（左侧列出的全部内容都包含在内！）',
  ];

  const featuredPassItems = MOCK_MARKETPLACE_ITEMS.filter((i) => i.isMarketplacePass).slice(0, narrow ? 2 : 4);

  return (
    <TemplateViewport ctx={ctx}>
      <SemanticTokenProvider collectionId="marketplace">
        <VanillaScreenLayout title="Marketplace Pass" onBack={() => ctx.onNavigate?.('/play')}>
          <div className="ore-t2-sm-panorama-stage">
            <div className="ore-t2-sm-panorama-bg" aria-hidden="true" />
            <div className="ore-t2-sm-panorama-scrim" aria-hidden="true" />
            <div className="ore-t2-sm-panorama-content">
              <ScrollView inputMode={ctx.inputMode} style={{ flex: 1 }}>
                <div className="ore-t2-sm-scroll-pad" style={{ maxWidth: '78.4rem', margin: '0 auto' }}>
                  {/* Official 2-Column Hero Card matching Bedrock 1.26.71 MarketplacePassPDP */}
                  <div className="ore-t2-sm-mpp-card">
                    <div className="ore-t2-sm-mpp-card-top">
                      <div className="ore-t2-sm-mpp-art-frame">
                        <img src={ASSETS.mppPromoStatic} alt="Marketplace Pass" />
                      </div>
                      <div style={{ display: 'flex', flexDirection: 'column', gap: '1.6rem', minWidth: 0 }}>
                        <img
                          src={ASSETS.mppLogo}
                          alt="Marketplace Pass"
                          style={{ width: '34rem', maxWidth: '100%', height: 'auto', objectFit: 'contain', imageRendering: 'pixelated' }}
                        />
                        <div className="ore-t2-sm-mpp-bullets">
                          {heroBullets.map((line) => (
                            <div key={line} className="ore-t2-sm-mpp-bullet-row">
                              <img src={ASSETS.mppBullet} alt="" className="ore-t2-sm-mpp-bullet-dot" />
                              <Typography type="body">{line}</Typography>
                            </div>
                          ))}
                        </div>
                      </div>
                    </div>

                    <div className="ore-t2-sm-mpp-actions">
                      <Button
                        variant="secondary"
                        fullWidth
                        onClick={() => ctx.onNavigate?.('/oreui-marketplace/search/see-more/wishlist')}
                      >
                        {zh ? '查看目录' : 'View Catalog'}
                      </Button>
                      <SemanticTokenProvider collectionId="vanilla">
                        <Button
                          variant="primary"
                          fullWidth
                          onClick={() => {
                            play('random.click');
                            setSubscribedToast('已启动 Marketplace Pass 30 天免费试用订阅流程');
                          }}
                        >
                          {zh ? '免费试用' : 'Start Free Trial'}
                        </Button>
                      </SemanticTokenProvider>
                    </div>
                  </div>

                  {/* Included Content Shelf (Official 1.26.71 compact 4-card shelf) */}
                  <section className="ore-mc-base ore-mc-shelf">
                    <SectionHeader title={zh ? '新增内容' : "What's New"} />
                    <div className="ore-mc-shelf-row">
                      {featuredPassItems.map((item) => (
                        <div key={item.id} className="ore-mc-shelf-slot">
                          <Card
                            onClick={() => {
                              play('random.click');
                              setSubscribedToast(`预览包：${item.title}`);
                            }}
                          >
                            <div className="ore-mc-mpcard-media">
                              <img
                                src={item.imageSrc ?? ASSETS.shot1}
                                alt={item.title}
                                style={{ width: '100%', height: '100%', objectFit: 'cover', display: 'block' }}
                              />
                            </div>
                            <Card.Information>
                              <div style={{ fontSize: '1.45rem', lineHeight: '1.9rem', color: '#ffffff', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
                                {item.title}
                              </div>
                              <div style={{ fontSize: '1.25rem', color: '#b1b2b5', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
                                {zh ? `作者：${item.creator}` : `by ${item.creator}`}
                              </div>
                              <div style={{ display: 'inline-flex', alignItems: 'center', gap: '0.35rem', fontSize: '1.25rem', color: '#d0d1d4', marginTop: '0.2rem' }}>
                                <Icon name="Rate" type="small" color="#ffe866" />
                                <span>{(item.rating ?? 4.8).toFixed(1)}</span>
                              </div>
                            </Card.Information>
                          </Card>
                        </div>
                      ))}
                    </div>
                  </section>

              {/* FAQ Accordion (directly under What's New matching Official 1.26.71) */}
              <Typography type="sectionHeader">{zh ? '常见问题' : 'FAQ'}</Typography>
              <Accordion label={zh ? '什么是 Marketplace Pass?' : 'What is Marketplace Pass?'}>
                <Typography type="bodySmall" variant="dimmer">
                  {zh
                    ? 'Marketplace Pass 提供每月精选优质创作者内容库、专属角色编辑器物品与 33% 目录折扣。'
                    : 'Marketplace Pass gives you access to a curated catalog of creator-made content, exclusive Character Creator items, and 33% catalog savings.'}
                </Typography>
              </Accordion>
              <Accordion label={zh ? '取消 Marketplace Pass 后，我的内容会发生什么?' : 'What happens to my content if I cancel?'}>
                <Typography type="bodySmall" variant="dimmer">
                  {zh
                    ? '你的本地世界存档将完整保留。若要继续使用随 Marketplace Pass 获得的模板或附加内容，可随时重新订阅或以 33% 专属折扣单独购买。'
                    : 'Your local world saves remain intact. Re-subscribe or purchase packs individually at 33% off to continue using them.'}
                </Typography>
              </Accordion>
              <Accordion label={zh ? '我的订阅结束后会发生什么?' : 'What happens when my subscription ends?'}>
                <Typography type="bodySmall" variant="dimmer">
                  {zh
                    ? '在订阅有效期内领取的每月专属角色创建器物品将永久保留在你的更衣室中。'
                    : 'Monthly Character Creator items claimed during your subscription remain yours to keep forever.'}
                </Typography>
              </Accordion>

              {/* Below-the-fold Subscription Comparison */}
              <Typography type="header5A">{zh ? '订阅方案对比' : 'Compare Plans'}</Typography>
              <div className="ore-t2-sm-comparison-grid">
                <div className="ore-t2-sm-plan-card is-gold">
                  <div style={{ padding: '1.4rem', backgroundColor: '#3a3622', borderBottom: '0.2rem solid #1e1e1f' }}>
                    <Typography type="header5A">Marketplace Pass</Typography>
                    <Typography type="body" style={{ color: '#ffe866' }}>
                      ¥28.00 /月
                    </Typography>
                  </div>
                  <div style={{ padding: '1.4rem', display: 'flex', flexDirection: 'column', gap: '0.8rem', flex: 1 }}>
                    {passFeatures.map((feat) => (
                      <div key={feat} style={{ display: 'flex', alignItems: 'center', gap: '0.8rem' }}>
                        <Icon name="Checkmark" color="#ffe866" type="small" />
                        <Typography type="bodySmall">{feat}</Typography>
                      </div>
                    ))}
                    <Spacing size={1} />
                    <Button
                      variant="primary"
                      fullWidth
                      onClick={() => setSubscribedToast('已选择 Marketplace Pass 方案')}
                    >
                      订阅 Marketplace Pass
                    </Button>
                  </div>
                </div>

                <div className="ore-t2-sm-plan-card is-realms">
                  <div style={{ padding: '1.4rem', backgroundColor: '#31234a', borderBottom: '0.2rem solid #1e1e1f' }}>
                    <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
                      <Typography type="header5A">Realms Plus</Typography>
                      <Tag role="primary" collectionId="realms" bordered>
                        你 +10位好友
                      </Tag>
                    </div>
                    <Typography type="body" style={{ color: '#c4a7ff' }}>
                      ¥56.00 /月
                    </Typography>
                  </div>
                  <div style={{ padding: '1.4rem', display: 'flex', flexDirection: 'column', gap: '0.8rem', flex: 1 }}>
                    {realmsPlusFeatures.map((feat) => (
                      <div key={feat} style={{ display: 'flex', alignItems: 'center', gap: '0.8rem' }}>
                        <Icon name="Checkmark" color="#c4a7ff" type="small" />
                        <Typography type="bodySmall">{feat}</Typography>
                      </div>
                    ))}
                    <Spacing size={1} />
                    <Button
                      variant="secondary"
                      fullWidth
                      onClick={() => ctx.onNavigate?.('/realms-plan-picker')}
                    >
                      了解 Realms Plus
                    </Button>
                  </div>
                </div>
              </div>
                </div>
              </ScrollView>
            </div>
          </div>

          {subscribedToast && <div className="ore-t2-sm-snackbar">{subscribedToast}</div>}
        </VanillaScreenLayout>
      </SemanticTokenProvider>
    </TemplateViewport>
  );
}

/* ==========================================================================
 * 5. MarketplaceWishlist (oreui_marketplace_wishlist)
 * NavigationBarLayout + ResponsiveGrid of MarketplaceContentCard items
 * ========================================================================== */

export function MarketplaceWishlistTemplate({
  ctx,
}: {
  readonly ctx: T2TemplateRenderContext;
}): React.ReactElement {
  const { play } = useSound();
  const preset = ctx.mockPreset ?? 'default';

  const [items, setItems] = useState(MOCK_MARKETPLACE_ITEMS.slice(0, 6));
  const [snack, setSnack] = useState<string | null>(null);

  const visibleItems = preset === 'empty' ? [] : items;

  return (
    <TemplateViewport ctx={ctx}>
      <NavigationBarLayout
        onBackButton={() => ctx.onNavigate?.('/play')}
        center={<Typography type="header5A">愿望清单</Typography>}
        right={
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.6rem' }}>
            <span className="ore-t2-sm-gold-pill">1,640 MC</span>
            <Button variant="secondary" Icon="Shop" onClick={() => ctx.onNavigate?.('/gifting-friends')}>
              赠送好友
            </Button>
          </div>
        }
      >
        <ScrollView inputMode={ctx.inputMode} style={{ flex: 1 }}>
          <div className="ore-t2-sm-scroll-pad">
            {preset === 'error' ? (
              <EmptyStateMessage
                imgSrc={ASSETS.marketplaceError}
                title="无法加载愿望清单"
                text="连接市集目录服务失败，请稍后重试。"
                buttons={[{ label: '重试', role: 'primary', onClick: () => play('random.click') }]}
              />
            ) : visibleItems.length === 0 ? (
              <EmptyStateMessage
                imgSrc={ASSETS.genericEmpty}
                title="愿望清单为空"
                text="在 Minecraft 市集中收藏喜爱的世界模板、附加内容与皮肤包，降价时将第一时间提醒你。"
                buttons={[
                  {
                    label: '探索精选内容',
                    role: 'primary',
                    onClick: () => ctx.onNavigate?.('/oreui-marketplace/search/see-more/wishlist'),
                  },
                ]}
              />
            ) : (
              <ResponsiveGrid
                items={visibleItems}
                maxColumns={4}
                renderItem={(item) => (
                  <div style={{ width: '100%', minWidth: 0, display: 'flex', flexDirection: 'column', gap: '0.4rem' }}>
                    <LocalizedMarketplaceCard
                      item={item}
                      locale={ctx.locale}
                      onClick={() => {
                        play('random.click');
                        setSnack(`已查看愿望单内容：${item.title} (${item.salePriceCoins ?? item.priceCoins} MC)`);
                      }}
                    />
                    <Button
                      variant="secondary"
                      fullWidth
                      onClick={() => {
                        play('random.click');
                        setItems((prev) => prev.filter((x) => x.id !== item.id));
                        setSnack(`已从愿望清单移除：${item.title}`);
                      }}
                    >
                      移出愿望清单
                    </Button>
                  </div>
                )}
              />
            )}
          </div>
        </ScrollView>

        {snack && <div className="ore-t2-sm-snackbar">{snack}</div>}
      </NavigationBarLayout>
    </TemplateViewport>
  );
}

/* ==========================================================================
 * 6. MarketplaceRedeem (oreui_marketplace_redeem)
 * Exact 7-state overlay code redemption state machine (loe enum 0..6):
 *   CodeInput | PreparingRedeem | Preview | ConfirmingRedeem |
 *   ConfirmError | ViewRedeemed | UserAccountChanged
 * ========================================================================== */

type RedeemState =
  | 'CodeInput'
  | 'PreparingRedeem'
  | 'Preview'
  | 'ConfirmingRedeem'
  | 'ConfirmError'
  | 'ViewRedeemed'
  | 'UserAccountChanged';

const REDEEM_STATES: readonly { readonly id: RedeemState; readonly label: string }[] = [
  { id: 'CodeInput', label: '0·输入代码' },
  { id: 'PreparingRedeem', label: '1·加载预览' },
  { id: 'Preview', label: '2·内容预览' },
  { id: 'ConfirmingRedeem', label: '3·正在兑换' },
  { id: 'ConfirmError', label: '4·兑换失败' },
  { id: 'ViewRedeemed', label: '5·兑换完成' },
  { id: 'UserAccountChanged', label: '6·账号变更' },
];

const INVALID_REDEEM_CHARS = /[AEIUOLS015]/i;

function format25Code(raw: string): string {
  const alnum = raw.toUpperCase().replace(/[^A-Z0-9]/g, '').slice(0, 25);
  return alnum.replace(/(.{5})(?=.)/g, '$1-');
}

export function MarketplaceRedeemTemplate({
  ctx,
}: {
  readonly ctx: T2TemplateRenderContext;
}): React.ReactElement {
  const { play } = useSound();

  const resolveState = (): RedeemState => {
    const v = ctx.variant as RedeemState | undefined;
    if (v && REDEEM_STATES.some((s) => s.id === v)) return v;
    if (ctx.mockPreset === 'error') return 'ConfirmError';
    return 'CodeInput';
  };

  const [state, setState] = useState<RedeemState>(resolveState);
  const [code, setCode] = useState('M3F7K-9Q2W4-X6C8V-B7N4P-R2T9Y');
  const [codeError, setCodeError] = useState<string | undefined>(undefined);

  useEffect(() => {
    setState(resolveState());
  }, [ctx.variant, ctx.mockPreset]);

  const handleCodeChange = (val: string): void => {
    const formatted = format25Code(val);
    setCode(formatted);
    if (INVALID_REDEEM_CHARS.test(formatted.replace(/-/g, ''))) {
      setCodeError('未找到此代码——请重新输入。无效字符包括：A、E、I、U、O、L、S、0、1、5。');
    } else {
      setCodeError(undefined);
    }
  };

  const submitCode = (): void => {
    const clean = code.replace(/-/g, '');
    if (clean.length < 25 || INVALID_REDEEM_CHARS.test(clean)) {
      play('ui.reject');
      setCodeError('请输入有效的 25 位兑换代码（不包含 A、E、I、U、O、L、S、0、1、5）。');
      return;
    }
    play('random.click');
    setState('PreparingRedeem');
    window.setTimeout(() => setState('Preview'), 500);
  };

  const confirmRedeem = (): void => {
    play('random.click');
    setState('ConfirmingRedeem');
    window.setTimeout(() => setState('ViewRedeemed'), 600);
  };

  return (
    <TemplateViewport ctx={ctx}>
      <div className="ore-t2-sm-backdrop-scene">
        {/* 7-state interactive strip matching loe enum 0..6 */}
        <div className="ore-t2-sm-redeem-state-strip" style={{ zIndex: 35 }}>
          <Typography type="captionShort" variant="dimmer">
            兑换状态机 (7 态)：
          </Typography>
          {REDEEM_STATES.map((s) => (
            <button
              key={s.id}
              type="button"
              className={`ore-t2-sm-chip-btn ${state === s.id ? 'is-active' : ''}`}
              onClick={() => {
                play('random.click');
                setState(s.id);
              }}
            >
              {s.label}
            </button>
          ))}
        </div>

        <div style={{ position: 'relative', flex: 1 }}>
          {state === 'CodeInput' && (
            <Modal contained open onOverlayClick={() => ctx.onNavigate?.('/play')}>
              <Modal.Header onClose={() => ctx.onNavigate?.('/play')}>兑换代码或礼品卡</Modal.Header>
              <Modal.Content>
                <Modal.Text>
                  使用 Microsoft 产品密钥或礼品卡，即可获取各种最新应用、游戏、高端设备等内容。若要兑换您的 Microsoft 或 Xbox 礼品卡，请在下方输入您的 25 位代码。
                </Modal.Text>
                <div style={{ width: '100%' }}>
                  <TextField
                    label="25 位兑换代码"
                    description="格式如下：XXXXX-XXXXX-XXXXX-XXXXX-XXXXX"
                    placeholder="输入 25 位代码"
                    value={code}
                    onChange={handleCodeChange}
                    validationError={codeError}
                    clearable
                    data-testid="redeem-code-textfield"
                  />
                </div>
                <Typography type="captionShort" variant="dimmer">
                  将被添加到 {CURRENT_USER.gamertag}（steve@example.com）
                </Typography>
              </Modal.Content>
              <Modal.Buttons horizontal>
                <Button
                  variant="primary"
                  data-testid="redeem-code-next-button"
                  onClick={submitCode}
                >
                  下一步
                </Button>
                <Button variant="secondary" onClick={() => ctx.onNavigate?.('/play')}>
                  取消
                </Button>
              </Modal.Buttons>
            </Modal>
          )}

          {state === 'PreparingRedeem' && (
            <ProgressSpinnerModal
              contained
              title="兑换代码或礼品卡"
              status="正在加载内容..."
              onCancel={() => setState('CodeInput')}
            />
          )}

          {state === 'Preview' && (
            <Modal contained open onOverlayClick={() => setState('CodeInput')}>
              <Modal.Header onClose={() => setState('CodeInput')}>以下是你将获得的内容</Modal.Header>
              <Modal.Content>
                <OptionPanel>
                  <div style={{ display: 'flex', gap: '1.2rem', alignItems: 'center' }}>
                    <AsyncImage
                      src={ASSETS.shot1}
                      fallbackSrc={ASSETS.worldFancy}
                      width="11rem"
                      height="6.2rem"
                      forceStatus="loaded"
                    />
                    <div>
                      <Typography type="header6">3,500 Minecoins 礼品包</Typography>
                      <Typography type="captionShort" variant="dimmer">
                        将被添加到 {CURRENT_USER.gamertag}。
                      </Typography>
                    </div>
                  </div>
                </OptionPanel>
                <Modal.Paragraphs
                  paragraphs={[
                    '选择“确认”即表示你同意 Microsoft 礼品条款与条件、商店销售条款及数字商品使用规则。',
                    '不可退款。',
                  ]}
                />
              </Modal.Content>
              <Modal.Buttons horizontal>
                <Button variant="primary" onClick={confirmRedeem}>
                  确认
                </Button>
                <Button variant="secondary" onClick={() => setState('CodeInput')}>
                  取消
                </Button>
              </Modal.Buttons>
            </Modal>
          )}

          {state === 'ConfirmingRedeem' && (
            <ProgressSpinnerModal contained title="正在兑换" status="正在兑换内容…" />
          )}

          {state === 'ConfirmError' && (
            <ErrorModal
              contained
              title="兑换失败"
              errorMessage="当前无法完成代码兑换。请核对代码是否已被使用，或稍后重试。"
              actionLabel="重新输入代码"
              onAction={() => setState('CodeInput')}
              onDismiss={() => ctx.onNavigate?.('/play')}
            />
          )}

          {state === 'ViewRedeemed' && (
            <Modal contained open onOverlayClick={() => ctx.onNavigate?.('/play')}>
              <Modal.Header onClose={() => ctx.onNavigate?.('/play')}>一切就绪</Modal.Header>
              <Modal.Content center>
                <img
                  src={ASSETS.giftsArt}
                  alt=""
                  style={{ width: '8rem', height: '8rem', imageRendering: 'pixelated' }}
                />
                <Modal.Text center>3,500 Minecoins 礼品包 已就绪。</Modal.Text>
              </Modal.Content>
              <Modal.Buttons horizontal>
                <Button variant="primary" onClick={() => ctx.onNavigate?.('/oreui-marketplace/wishlist')}>
                  查看
                </Button>
                <Button variant="secondary" onClick={() => setState('CodeInput')}>
                  关闭
                </Button>
              </Modal.Buttons>
            </Modal>
          )}

          {state === 'UserAccountChanged' && (
            <Modal contained open onOverlayClick={() => ctx.onNavigate?.('/play')} role="notice">
              <Modal.Header role="notice" onClose={() => ctx.onNavigate?.('/play')}>
                账号已变更
              </Modal.Header>
              <Modal.Content>
                <Modal.Text>
                  检测到 Microsoft 账号已变更。请返回并重新尝试兑换代码。
                </Modal.Text>
              </Modal.Content>
              <Modal.Buttons>
                <Button variant="primary" fullWidth onClick={() => setState('CodeInput')}>
                  返回重试
                </Button>
              </Modal.Buttons>
            </Modal>
          )}
        </div>
      </div>
    </TemplateViewport>
  );
}

/* ==========================================================================
 * 7. MarketplaceSearch (oreui_marketplace_search)
 * Upstream 1.26.71 STUB (`joe`, stmt 2149) + switchable reusable Ore UI search shell
 * ========================================================================== */

export function MarketplaceSearchTemplate({
  ctx,
}: {
  readonly ctx: T2TemplateRenderContext;
}): React.ReactElement {
  const { play } = useSound();
  const [viewMode, setViewMode] = useState<'reusable-shell' | 'upstream-stub'>(() =>
    ctx.variant === 'upstream-stub' ? 'upstream-stub' : 'reusable-shell',
  );
  const [query, setQuery] = useState('');
  const [category, setCategory] = useState<'all' | 'addon' | 'pass' | 'sale'>('all');

  useEffect(() => {
    if (ctx.variant === 'upstream-stub' || ctx.variant === 'reusable-shell') {
      setViewMode(ctx.variant);
    }
  }, [ctx.variant]);

  const results = useMemo(() => {
    const q = query.trim().toLowerCase();
    return MOCK_MARKETPLACE_ITEMS.filter((item) => {
      if (category === 'addon' && !item.isAddOn) return false;
      if (category === 'pass' && !item.isMarketplacePass) return false;
      if (category === 'sale' && item.salePriceCoins === undefined) return false;
      if (q && !item.title.toLowerCase().includes(q) && !item.creator.toLowerCase().includes(q)) {
        return false;
      }
      return true;
    });
  }, [query, category]);

  return (
    <TemplateViewport ctx={ctx}>
      <Overlay style={{ position: 'relative', flex: 1 }}>
        <NavigationBarLayout
          onBackButton={() => ctx.onNavigate?.('/play')}
          center={<Typography type="header5A">搜索</Typography>}
          right={
            <div style={{ display: 'flex', gap: '0.6rem' }}>
              <button
                type="button"
                className={`ore-t2-sm-chip-btn ${viewMode === 'upstream-stub' ? 'is-active' : ''}`}
                onClick={() => {
                  play('random.click');
                  setViewMode('upstream-stub');
                }}
              >
                原版空壳 (Stub)
              </button>
              <button
                type="button"
                className={`ore-t2-sm-chip-btn ${viewMode === 'reusable-shell' ? 'is-active' : ''}`}
                onClick={() => {
                  play('random.click');
                  setViewMode('reusable-shell');
                }}
              >
                可复用搜索外壳
              </button>
            </div>
          }
        >
          {viewMode === 'upstream-stub' ? (
            <Grid>
              <Grid.Row>
                <div style={{ padding: '2rem', width: '100%' }}>
                  <Banner role="notice" icon="Information">
                    上游 1.26.71 原版占位实现（index.js 符号 joe / stmt 2149）：当前版本中该路由仅挂载 Overlay + NavigationBarLayout（标题“搜索”）+ 空 Grid.Row，尚无内置搜索框与查询绑定。可点击右上角切换至“可复用搜索外壳”。
                  </Banner>
                </div>
              </Grid.Row>
            </Grid>
          ) : (
            <ScrollView inputMode={ctx.inputMode} style={{ flex: 1 }}>
              <div className="ore-t2-sm-scroll-pad">
                <Banner role="informative" icon="Search" disableSpacingTop>
                  基于原版 /oreui-marketplace/search 占位路由扩展的可复用 Ore UI 搜索模板（点击右上角可对比原版空壳）。
                </Banner>

                <div style={{ display: 'flex', gap: '0.8rem', alignItems: 'center', flexWrap: 'wrap' }}>
                  <div style={{ flex: 1, minWidth: '22rem' }}>
                    <BaseTextField
                      value={query}
                      onChange={setQuery}
                      clearable
                      placeholderIcon="Search"
                      placeholder="搜索世界模板、附加内容、作者（如 Noxcrew、城堡）..."
                      role="neutral90"
                    />
                  </div>
                  <div style={{ display: 'flex', gap: '0.5rem', flexWrap: 'wrap' }}>
                    {(
                      [
                        ['all', '全部'],
                        ['addon', '附加内容'],
                        ['pass', 'Pass 畅玩'],
                        ['sale', '限时折扣'],
                      ] as const
                    ).map(([id, label]) => (
                      <button
                        key={id}
                        type="button"
                        className={`ore-t2-sm-chip-btn ${category === id ? 'is-active' : ''}`}
                        onClick={() => {
                          play('random.click');
                          setCategory(id);
                        }}
                      >
                        {label}
                      </button>
                    ))}
                  </div>
                </div>

                {results.length === 0 ? (
                  <EmptyStateMessage
                    imgSrc={ASSETS.searchError}
                    title="未找到匹配的市集内容"
                    text="尝试更换关键词或清除筛选条件。"
                    buttons={[
                      {
                        label: '重置搜索',
                        role: 'primary',
                        onClick: () => {
                          setQuery('');
                          setCategory('all');
                        },
                      },
                    ]}
                  />
                ) : (
                  <ResponsiveGrid
                    items={results}
                    maxColumns={4}
                    renderItem={(item) => (
                      <div style={{ width: '100%', minWidth: 0 }}>
                        <LocalizedMarketplaceCard
                          item={item}
                          locale={ctx.locale}
                          onClick={() => ctx.onNavigate?.(`/oreui-marketplace/search/see-more/${item.id}`)}
                        />
                      </div>
                    )}
                  />
                )}
              </div>
            </ScrollView>
          )}
        </NavigationBarLayout>
      </Overlay>
    </TemplateViewport>
  );
}

/* ==========================================================================
 * 8. MarketplaceSearchSeeMore (oreui_marketplace_search_see_more)
 * Paginated Marketplace collection grid (24 items/page layout)
 * ========================================================================== */

export function MarketplaceSearchSeeMoreTemplate({
  ctx,
}: {
  readonly ctx: T2TemplateRenderContext;
}): React.ReactElement {
  const { play } = useSound();
  const preset = ctx.mockPreset ?? 'default';

  const [page, setPage] = useState(1);
  const [snack, setSnack] = useState<string | null>(null);

  const pageItems = preset === 'empty' ? [] : MOCK_MARKETPLACE_ITEMS;

  return (
    <TemplateViewport ctx={ctx}>
      <Overlay style={{ position: 'relative', flex: 1 }}>
        <NavigationBarLayout
          onBackButton={() => ctx.onNavigate?.('/oreui-marketplace/search')}
          center={<Typography type="header5A">搜索 · 查看全部精选</Typography>}
          right={<Tag role="neutral100">每页 24 项 · 第 {page} / 3 页</Tag>}
          footer={
            <Pagination
              currentPage={page}
              totalPages={3}
              onChange={setPage}
              counterStyle="indices-list"
              triggerShortcuts
              inputMode={ctx.inputMode}
            />
          }
        >
          <ScrollView inputMode={ctx.inputMode} style={{ flex: 1 }}>
            <div className="ore-t2-sm-scroll-pad">
              {preset === 'error' ? (
                <EmptyStateMessage
                  imgSrc={ASSETS.marketplaceError}
                  title="加载市集集合失败"
                  text="网络异常或集合 ID 无效，请重试。"
                  buttons={[{ label: '重试', role: 'primary', onClick: () => play('random.click') }]}
                />
              ) : pageItems.length === 0 ? (
                <EmptyStateMessage
                  imgSrc={ASSETS.genericEmpty}
                  title="该合集暂无内容"
                  text="稍后再来看看最新上架的创作者作品。"
                />
              ) : (
                <ResponsiveGrid
                  items={pageItems}
                  maxColumns={4}
                  renderItem={(item) => (
                    <div style={{ width: '100%', minWidth: 0 }}>
                      <LocalizedMarketplaceCard
                        item={item}
                        locale={ctx.locale}
                        onClick={() => {
                          play('random.click');
                          setSnack(`已选择合集项目：${item.title}`);
                        }}
                      />
                    </div>
                  )}
                />
              )}
            </div>
          </ScrollView>

          {snack && <div className="ore-t2-sm-snackbar">{snack}</div>}
        </NavigationBarLayout>
      </Overlay>
    </TemplateViewport>
  );
}

/* ==========================================================================
 * 9. SkinMissingMarioMashUpModal (oreui_marketplace_skin_missing_mario_mash_up)
 * Exact Goe CenteredPageLayout with doNotShowAgain checkbox + Marketplace redirect
 * ========================================================================== */

export function SkinMissingMarioMashUpModalTemplate({
  ctx,
}: {
  readonly ctx: T2TemplateRenderContext;
}): React.ReactElement {
  const { play } = useSound();
  const [doNotShowAgain, setDoNotShowAgain] = useState(false);
  const [notice, setNotice] = useState<string | null>(null);

  return (
    <TemplateViewport ctx={ctx}>
      <div className="ore-t2-sm-backdrop-scene" style={{ justifyContent: 'center' }}>
        <CenteredPageLayout
          title="超级马力欧混搭包"
          onBack={() => ctx.onNavigate?.('/play')}
          footer={
            <div style={{ display: 'flex', gap: '1rem', width: '100%' }}>
              <Button
                variant="primary"
                horizontal
                fullWidth
                data-testid="confirm-redirect-martketplace"
                onClick={() => {
                  play('random.click');
                  setNotice('正在跳转至市场领取包：47ca6989-81db-404b-a9f1-f3391258b8a2');
                }}
              >
                在市场中领取
              </Button>
              <Button
                variant="secondary"
                horizontal
                fullWidth
                onClick={() => ctx.onNavigate?.('/play')}
              >
                关闭
              </Button>
            </div>
          }
        >
          <Typography type="body">
            当前皮肤来自一个缺失的内容包。请前往市场并登录以领取。
          </Typography>
          <Spacing size={3} />
          <CheckboxRow
            title="不再显示"
            value={doNotShowAgain}
            onChange={setDoNotShowAgain}
          />
          {notice && (
            <>
              <Spacing size={2} />
              <Banner role="primaryTint" icon="Shop">
                {notice}
              </Banner>
            </>
          )}
        </CenteredPageLayout>
      </div>
    </TemplateViewport>
  );
}
