import React, { useMemo, useState } from 'react';
import { useSound } from '../../core/sound';
import {
  BaseDropdown,
  Button,
  Checkbox,
  Divider,
  Icon,
  OptionPanel,
  SquareIconButton,
  Typography,
  VanillaScreenLayout,
} from '../../components/menus_core';
import {
  Banner,
  EmptyStateMessage,
  InputLegend,
  Modal,
  ModalMenu,
  Pagination,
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
  MOCK_LOCAL_WORLDS,
  MOCK_SCREENSHOTS,
  TemplateViewport,
  isEffectiveNarrow,
  type MockScreenshot,
} from './mockData';

/* ==========================================================================
 * 1. ScreenshotGallery (screenshot_gallery)
 * Local gallery with sort dropdown, multi-select delete, manage showcase & pagination
 * ========================================================================== */

export function ScreenshotGalleryTemplate({
  ctx,
}: {
  readonly ctx: T2TemplateRenderContext;
}): React.ReactElement {
  const { play } = useSound();
  const preset = ctx.mockPreset ?? 'default';

  const [shots, setShots] = useState<readonly MockScreenshot[]>(() =>
    preset === 'empty' ? [] : MOCK_SCREENSHOTS,
  );
  const [sortOrder, setSortOrder] = useState<'newest' | 'oldest' | 'showcased'>('newest');
  const [selectMode, setSelectMode] = useState(false);
  const [selectedIds, setSelectedIds] = useState<readonly string[]>([]);
  const [moreMenuOpen, setMoreMenuOpen] = useState(false);
  const [deleteModalOpen, setDeleteModalOpen] = useState(false);
  const [infoModalOpen, setInfoModalOpen] = useState(false);
  const [page, setPage] = useState(1);
  const [snack, setSnack] = useState<string | null>(null);

  const visibleShots = useMemo(() => {
    if (preset === 'empty') return [];
    const list = [...shots];
    if (sortOrder === 'oldest') list.reverse();
    if (sortOrder === 'showcased') return list.filter((s) => s.showcased);
    return list;
  }, [preset, shots, sortOrder]);

  const toggleSelect = (id: string): void => {
    play('random.click');
    setSelectedIds((prev) => (prev.includes(id) ? prev.filter((x) => x !== id) : [...prev, id]));
  };

  const confirmDelete = (): void => {
    play('random.click');
    const count = selectedIds.length;
    setShots((prev) => prev.filter((s) => !selectedIds.includes(s.id)));
    setSelectedIds([]);
    setSelectMode(false);
    setDeleteModalOpen(false);
    setSnack(`${count} 张截图已删除`);
  };

  return (
    <TemplateViewport ctx={ctx}>
      <VanillaScreenLayout
        title="截图库"
        onBack={() => ctx.onNavigate?.('/profile/overview')}
        navbarRight={
          <div style={{ display: 'flex', gap: '0.6rem' }}>
            <Button variant="secondary" Icon="Album" onClick={() => ctx.onNavigate?.('/manage-showcase')}>
              管理展示
            </Button>
            <SquareIconButton
              icon="Options"
              variant="secondary"
              data-testid="screenshot-gallery-route-more-options"
              narrationText="更多选项"
              onClick={() => setMoreMenuOpen(true)}
            />
          </div>
        }
        footer={
          selectMode ? (
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', width: '100%' }}>
              <Typography type="bodySmall">已选择 {selectedIds.length} 张截图</Typography>
              <div style={{ display: 'flex', gap: '0.8rem' }}>
                <Button
                  variant="secondary"
                  data-testid="cancel-selection"
                  onClick={() => {
                    setSelectMode(false);
                    setSelectedIds([]);
                  }}
                >
                  取消
                </Button>
                <Button
                  variant="destructive"
                  Icon="Delete"
                  disabled={selectedIds.length === 0}
                  data-testid="submit-selection"
                  onClick={() => setDeleteModalOpen(true)}
                >
                  删除截图 ({selectedIds.length})
                </Button>
              </div>
            </div>
          ) : (
            <Pagination
              currentPage={page}
              totalPages={2}
              onChange={setPage}
              counterStyle="index-counter"
              inputMode={ctx.inputMode}
            />
          )
        }
      >
        <ScrollView inputMode={ctx.inputMode} style={{ flex: 1 }}>
          <div className="ore-t2-sm-scroll-pad">
            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: '1rem', flexWrap: 'wrap' }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '0.8rem' }}>
                <Tag role="neutral100" icon="Image">
                  已存储 {visibleShots.length} / 100
                </Tag>
                {selectMode && <Tag role="destructiveTint">批量删除选择模式</Tag>}
              </div>
              <div style={{ display: 'flex', alignItems: 'center', gap: '0.8rem' }}>
                <div style={{ width: '18rem' }}>
                  <BaseDropdown
                    value={sortOrder}
                    onChange={(v) => setSortOrder(v as 'newest' | 'oldest' | 'showcased')}
                    options={[
                      { value: 'newest', label: '最新拍摄优先' },
                      { value: 'oldest', label: '最早拍摄优先' },
                      { value: 'showcased', label: '仅查看已展示' },
                    ]}
                  />
                </div>
                <Button
                  variant={selectMode ? 'primary' : 'secondary'}
                  Icon="Delete"
                  onClick={() => {
                    play('random.click');
                    setSelectMode((v) => !v);
                    setSelectedIds([]);
                  }}
                >
                  {selectMode ? '退出选择' : '删除截图'}
                </Button>
              </div>
            </div>

            <Divider />

            {preset === 'error' ? (
              <EmptyStateMessage
                imgSrc={ASSETS.genericError}
                title="截图库加载失败"
                text="无法读取本地截图缓存，请检查存储权限后重试。"
                buttons={[{ label: '再试一次', role: 'primary', onClick: () => play('random.click') }]}
              />
            ) : visibleShots.length === 0 ? (
              <EmptyStateMessage
                imgSrc={ASSETS.noShowcaseable}
                title="这里还没有截图"
                text="在游戏中按 F2 或使用相机按钮拍摄精彩瞬间，截图将自动保存在此处。"
              />
            ) : (
              <div className="ore-t2-sm-shot-grid">
                {visibleShots.map((shot) => {
                  const checked = selectedIds.includes(shot.id);
                  return (
                    <div
                      key={shot.id}
                      className={`ore-t2-sm-shot-tile ${checked ? 'is-selected' : ''}`}
                      onClick={() => {
                        if (selectMode) {
                          toggleSelect(shot.id);
                        } else {
                          play('random.click');
                          ctx.onNavigate?.(`/screenshot-details/${shot.id}`);
                        }
                      }}
                    >
                      <div className="ore-t2-sm-shot-thumb">
                        <img src={shot.imageUrl} alt={shot.title} />
                        <div className="ore-t2-sm-shot-badges">
                          {shot.featured && <Tag role="primary">特色</Tag>}
                          {shot.showcased && <Tag role="informative">已展示</Tag>}
                        </div>
                        {selectMode && (
                          <div className="ore-t2-sm-shot-check" onClick={(e) => e.stopPropagation()}>
                            <Checkbox value={checked} onClick={() => toggleSelect(shot.id)} />
                          </div>
                        )}
                      </div>
                      <div style={{ padding: '0.7rem 0.9rem', display: 'flex', flexDirection: 'column', gap: '0.2rem' }}>
                        <Typography type="bodySmall" overflowEllipsis>
                          {shot.title}
                        </Typography>
                        <Typography type="captionShort" variant="dimmer">
                          {shot.worldName} · {shot.captureTime}
                        </Typography>
                      </div>
                    </div>
                  );
                })}
              </div>
            )}
          </div>
        </ScrollView>

        <ModalMenu
          contained
          isOpen={moreMenuOpen}
          title="管理相册"
          items={[
            { id: 'manage-showcase', label: '管理展示', description: '挑选精选与展示相册截图' },
            { id: 'delete-mode', label: '删除截图', description: '批量选择并清理不需要的截图' },
            { id: 'storage', label: '前往存储设置' },
            { id: 'info', label: '信息', description: '查看截图存储空间说明' },
          ]}
          onClose={() => setMoreMenuOpen(false)}
          onItemSelect={(item) => {
            setMoreMenuOpen(false);
            if (item.id === 'manage-showcase') ctx.onNavigate?.('/manage-showcase');
            else if (item.id === 'delete-mode') setSelectMode(true);
            else if (item.id === 'info') setInfoModalOpen(true);
            else ctx.onNavigate?.('/storage/list/worlds');
          }}
          inputMode={ctx.inputMode}
        />

        <Modal contained open={deleteModalOpen} onOverlayClick={() => setDeleteModalOpen(false)} role="destructive">
          <Modal.Header role="destructive" onClose={() => setDeleteModalOpen(false)}>
            删除确认
          </Modal.Header>
          <Modal.Content>
            <Modal.Paragraphs
              paragraphs={[
                selectedIds.length > 1
                  ? '此操作无法撤销。确定要删除这些截图吗？'
                  : '此操作无法撤销。确定要删除此截图吗？',
                '一些已选定的截图已标记为已展示，也将从你的展示库中移除。',
              ]}
            />
          </Modal.Content>
          <Modal.Buttons horizontal>
            <Button variant="destructive" onClick={confirmDelete}>
              删除
            </Button>
            <Button variant="secondary" onClick={() => setDeleteModalOpen(false)}>
              取消
            </Button>
          </Modal.Buttons>
        </Modal>

        <Modal contained open={infoModalOpen} onOverlayClick={() => setInfoModalOpen(false)}>
          <Modal.Header onClose={() => setInfoModalOpen(false)}>截图库信息</Modal.Header>
          <Modal.Content>
            <Modal.Text>
              每个设备最多可本地保存 100 张高清游戏截图。已设为“特色”或“已展示”的截图将同步至你的 Xbox Live 个人档案展示区，供好友浏览。
            </Modal.Text>
          </Modal.Content>
          <Modal.Buttons>
            <Button variant="primary" onClick={() => setInfoModalOpen(false)}>
              知道了
            </Button>
          </Modal.Buttons>
        </Modal>

        {snack && <div className="ore-t2-sm-snackbar">{snack}</div>}
      </VanillaScreenLayout>
    </TemplateViewport>
  );
}

/* ==========================================================================
 * 2. ScreenshotShowcase (screenshot_showcase)
 * Public showcase grid displaying featured banner + up to 5 showcased screenshots
 * ========================================================================== */

export function ScreenshotShowcaseTemplate({
  ctx,
}: {
  readonly ctx: T2TemplateRenderContext;
}): React.ReactElement {
  const { play } = useSound();
  const preset = ctx.mockPreset ?? 'default';
  const showcased = preset === 'empty' ? [] : MOCK_SCREENSHOTS.filter((s) => s.showcased);
  const featured = showcased.find((s) => s.featured) ?? showcased[0];

  return (
    <TemplateViewport ctx={ctx}>
      <VanillaScreenLayout
        title={`${CURRENT_USER.gamertag} 的展示相册`}
        onBack={() => ctx.onNavigate?.('/profile/overview')}
        navbarRight={
          <Button variant="primary" Icon="EditImage" onClick={() => ctx.onNavigate?.('/manage-showcase')}>
            管理展示
          </Button>
        }
      >
        <ScrollView inputMode={ctx.inputMode} style={{ flex: 1 }}>
          <div className="ore-t2-sm-scroll-pad">
            {showcased.length === 0 ? (
              <EmptyStateMessage
                imgSrc={ASSETS.noShowcaseable}
                title="展示相册为空"
                text="该玩家尚未在展示相册中添加任何精选截图。"
                buttons={[
                  {
                    label: '管理展示相册',
                    role: 'primary',
                    onClick: () => ctx.onNavigate?.('/manage-showcase'),
                  },
                ]}
              />
            ) : (
              <>
                {featured && (
                  <OptionPanel>
                    <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '0.8rem' }}>
                      <div style={{ display: 'flex', alignItems: 'center', gap: '0.6rem' }}>
                        <Tag role="primary">特色</Tag>
                        <Typography type="header6">{featured.title}</Typography>
                      </div>
                      <Typography type="captionShort" variant="dimmer">
                        {featured.captureTime}
                      </Typography>
                    </div>
                    <div
                      className="ore-t2-sm-shot-thumb"
                      style={{ maxHeight: '26rem', cursor: 'pointer', border: '0.2rem solid #1e1e1f' }}
                      onClick={() => {
                        play('random.click');
                        ctx.onNavigate?.(`/showcase-details/${featured.id}`);
                      }}
                    >
                      <img src={featured.imageUrl} alt={featured.title} />
                    </div>
                  </OptionPanel>
                )}

                <Typography type="sectionHeader">已展示的截图 ({showcased.length} / 5)</Typography>
                <div className="ore-t2-sm-shot-grid">
                  {showcased.map((shot) => (
                    <div
                      key={shot.id}
                      className="ore-t2-sm-shot-tile"
                      onClick={() => {
                        play('random.click');
                        ctx.onNavigate?.(`/showcase-details/${shot.id}`);
                      }}
                    >
                      <div className="ore-t2-sm-shot-thumb">
                        <img src={shot.imageUrl} alt={shot.title} />
                        <div className="ore-t2-sm-shot-badges">
                          {shot.featured && <Tag role="primary">特色</Tag>}
                          <Tag role="informative">已展示</Tag>
                        </div>
                      </div>
                      <div style={{ padding: '0.7rem 0.9rem' }}>
                        <Typography type="bodySmall" overflowEllipsis>
                          {shot.title}
                        </Typography>
                        <Typography type="captionShort" variant="dimmer">
                          {shot.captureTime}
                        </Typography>
                      </div>
                    </div>
                  ))}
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
 * 3. ManageShowcase (manage_showcase)
 * Featured background slot + 5 showcase slots + slot replacement picker modal
 * ========================================================================== */

export function ManageShowcaseTemplate({
  ctx,
}: {
  readonly ctx: T2TemplateRenderContext;
}): React.ReactElement {
  const { play } = useSound();
  const preset = ctx.mockPreset ?? 'default';

  const [featuredId, setFeaturedId] = useState<string | null>(
    preset === 'empty' ? null : MOCK_SCREENSHOTS[0].id,
  );
  const [slots, setSlots] = useState<readonly (string | null)[]>(() =>
    preset === 'empty'
      ? [null, null, null, null, null]
      : [MOCK_SCREENSHOTS[0].id, MOCK_SCREENSHOTS[1].id, MOCK_SCREENSHOTS[4].id, null, null],
  );
  const [pickerTarget, setPickerTarget] = useState<'featured' | number | null>(null);
  const [resetFeaturedModal, setResetFeaturedModal] = useState(false);
  const [snack, setSnack] = useState<string | null>(null);

  const featuredShot = MOCK_SCREENSHOTS.find((s) => s.id === featuredId) ?? null;

  const assignShot = (shotId: string): void => {
    play('random.click');
    if (pickerTarget === 'featured') {
      setFeaturedId(shotId);
      setSnack('已更新档案精选截图');
    } else if (typeof pickerTarget === 'number') {
      setSlots((prev) => prev.map((v, i) => (i === pickerTarget ? shotId : v)));
      setSnack(`已更新展示栏位 #${pickerTarget + 1}`);
    }
    setPickerTarget(null);
  };

  const clearSlot = (idx: number): void => {
    play('random.click');
    setSlots((prev) => prev.map((v, i) => (i === idx ? null : v)));
    setSnack(`已移除展示栏位 #${idx + 1} 的截图`);
  };

  return (
    <TemplateViewport ctx={ctx}>
      <VanillaScreenLayout title="管理展示相册" onBack={() => ctx.onNavigate?.('/screenshot-gallery')}>
        <ScrollView inputMode={ctx.inputMode} style={{ flex: 1 }}>
          <div className="ore-t2-sm-scroll-pad">
            <Banner role="informative" icon="Information" disableSpacingTop>
              朋友可以从您的档案查看您的展示相册。
            </Banner>

            {preset === 'error' ? (
              <EmptyStateMessage
                imgSrc={ASSETS.genericError}
                title="出错了"
                text="将更改保存到展示相册时遇到问题。"
                buttons={[{ label: '重试保存', role: 'primary', onClick: () => play('random.click') }]}
              />
            ) : (
              <>
                {/* Featured Screenshot Slot */}
                <OptionPanel>
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1rem', flexWrap: 'wrap', gap: '0.8rem' }}>
                    <div>
                      <Typography type="header6">个人档案精选背景</Typography>
                      <Typography type="captionShort" variant="dimmer">
                        展示在档案顶部横幅中的主视觉截图
                      </Typography>
                    </div>
                    <div style={{ display: 'flex', gap: '0.6rem' }}>
                      <Button variant="primary" Icon="EditImage" onClick={() => setPickerTarget('featured')}>
                        更换精选截图
                      </Button>
                      {featuredShot && (
                        <Button variant="secondary" onClick={() => setResetFeaturedModal(true)}>
                          重置为默认设置
                        </Button>
                      )}
                    </div>
                  </div>
                  {featuredShot ? (
                    <div className="ore-t2-sm-shot-thumb" style={{ maxHeight: '18rem', border: '0.2rem solid #1e1e1f' }}>
                      <img src={featuredShot.imageUrl} alt={featuredShot.title} />
                      <div className="ore-t2-sm-shot-badges">
                        <Tag role="primary">特色</Tag>
                        <Tag role="neutralAlpha60">{featuredShot.title}</Tag>
                      </div>
                    </div>
                  ) : (
                    <div className="ore-t2-sm-slot-empty" style={{ height: '14rem' }} onClick={() => setPickerTarget('featured')}>
                      <Icon name="AddImage" role="neutral" />
                      <Typography type="bodySmall">当前使用默认背景 · 点击选择精选截图</Typography>
                    </div>
                  )}
                </OptionPanel>

                {/* 5 Showcase Slots */}
                <Typography type="sectionHeader">
                  展示相册栏位 ({slots.filter(Boolean).length} / 5)
                </Typography>
                <div className="ore-t2-sm-shot-grid">
                  {slots.map((shotId, idx) => {
                    const shot = MOCK_SCREENSHOTS.find((s) => s.id === shotId) ?? null;
                    if (!shot) {
                      return (
                        <div
                          key={`empty-${idx}`}
                          className="ore-t2-sm-slot-empty"
                          onClick={() => {
                            play('random.click');
                            setPickerTarget(idx);
                          }}
                        >
                          <Icon name="AddImage" role="neutral" />
                          <Typography type="captionShort">添加至展示槽位 #{idx + 1}</Typography>
                        </div>
                      );
                    }
                    return (
                      <div key={`slot-${idx}`} className="ore-t2-sm-shot-tile">
                        <div className="ore-t2-sm-shot-thumb" onClick={() => setPickerTarget(idx)}>
                          <img src={shot.imageUrl} alt={shot.title} />
                          <div className="ore-t2-sm-shot-badges">
                            <Tag role="informative">槽位 #{idx + 1}</Tag>
                          </div>
                        </div>
                        <div style={{ padding: '0.6rem 0.8rem', display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: '0.6rem' }}>
                          <Typography type="captionShort" overflowEllipsis style={{ flex: 1 }}>
                            {shot.title}
                          </Typography>
                          <SquareIconButton
                            icon="Delete"
                            variant="destructive"
                            narrationText="移除截图"
                            onClick={() => clearSlot(idx)}
                          />
                        </div>
                      </div>
                    );
                  })}
                </div>
              </>
            )}
          </div>
        </ScrollView>

        {/* Picker Modal */}
        <Modal contained open={pickerTarget !== null} onOverlayClick={() => setPickerTarget(null)}>
          <Modal.Header onClose={() => setPickerTarget(null)}>
            {pickerTarget === 'featured' ? '选择档案精选截图' : `选择槽位 #${typeof pickerTarget === 'number' ? pickerTarget + 1 : 1} 截图`}
          </Modal.Header>
          <Modal.Content>
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(2, minmax(0, 1fr))', gap: '0.8rem', width: '100%' }}>
              {MOCK_SCREENSHOTS.map((shot) => (
                <div key={shot.id} className="ore-t2-sm-shot-tile" onClick={() => assignShot(shot.id)}>
                  <div className="ore-t2-sm-shot-thumb">
                    <img src={shot.imageUrl} alt={shot.title} />
                  </div>
                  <div style={{ padding: '0.4rem 0.6rem' }}>
                    <Typography type="captionShort" overflowEllipsis>
                      {shot.title}
                    </Typography>
                  </div>
                </div>
              ))}
            </div>
          </Modal.Content>
          <Modal.Buttons>
            <Button variant="secondary" data-testid="cancel-selection" onClick={() => setPickerTarget(null)}>
              取消
            </Button>
          </Modal.Buttons>
        </Modal>

        {/* Reset Featured Confirmation Modal */}
        <Modal contained open={resetFeaturedModal} onOverlayClick={() => setResetFeaturedModal(false)}>
          <Modal.Header onClose={() => setResetFeaturedModal(false)}>是否移除精选截图？</Modal.Header>
          <Modal.Content>
            <Modal.Text>
              此截图目前被精选为你的个人档案背景。是否要将你的精选截图恢复为默认图片？
            </Modal.Text>
          </Modal.Content>
          <Modal.Buttons horizontal>
            <Button
              variant="primary"
              onClick={() => {
                setFeaturedId(null);
                setResetFeaturedModal(false);
                setSnack('精选截图已重置为默认图片');
              }}
            >
              确认
            </Button>
            <Button variant="secondary" onClick={() => setResetFeaturedModal(false)}>
              取消
            </Button>
          </Modal.Buttons>
        </Modal>

        {snack && <div className="ore-t2-sm-snackbar">{snack}</div>}
      </VanillaScreenLayout>
    </TemplateViewport>
  );
}

/* ==========================================================================
 * 4. ScreenshotDetails (screenshot_details)
 * Full-screen local screenshot viewer + SideMenu actions + Fullscreen lightbox
 * ========================================================================== */

export function ScreenshotDetailsTemplate({
  ctx,
}: {
  readonly ctx: T2TemplateRenderContext;
}): React.ReactElement {
  const { play } = useSound();
  const narrow = isEffectiveNarrow(ctx);

  const [index, setIndex] = useState(0);
  const [fullscreen, setFullscreen] = useState(false);
  const [shareMenuOpen, setShareMenuOpen] = useState(false);
  const [deleteOpen, setDeleteOpen] = useState(false);
  const [snack, setSnack] = useState<string | null>(null);

  const shot = MOCK_SCREENSHOTS[index] ?? MOCK_SCREENSHOTS[0];

  const notify = (msg: string): void => {
    setSnack(msg);
    window.setTimeout(() => setSnack((prev) => (prev === msg ? null : prev)), 2400);
  };

  return (
    <TemplateViewport ctx={ctx}>
      <VanillaScreenLayout
        title="截图详细信息"
        onBack={() => ctx.onNavigate?.('/screenshot-gallery')}
        footer={
          <InputLegend
            contained
            inputMode={ctx.inputMode}
            left={[
              { button: 'LT', label: '上一个', onClick: () => setIndex((i) => Math.max(0, i - 1)) },
              { button: 'RT', label: '下一个', onClick: () => setIndex((i) => Math.min(MOCK_SCREENSHOTS.length - 1, i + 1)) },
            ]}
            right={[
              { button: 'X', label: '全屏', onClick: () => setFullscreen(true) },
              { button: 'B', label: '返回', onClick: () => ctx.onNavigate?.('/screenshot-gallery') },
            ]}
          />
        }
      >
        <div className="ore-t2-sm-two-col">
          {/* Main Viewer Stage */}
          <div className="ore-t2-sm-right-main">
            <div className="ore-t2-sm-shot-viewer-stage">
              <img src={shot.imageUrl} alt={shot.title} />
              <div className="ore-t2-sm-shot-badges">
                {shot.featured && <Tag role="primary">特色</Tag>}
                {shot.showcased && <Tag role="informative">已展示</Tag>}
              </div>
              <div style={{ position: 'absolute', bottom: '1rem', right: '1rem' }}>
                <SquareIconButton
                  icon="Fullscreen"
                  variant="secondary"
                  narrationText="全屏"
                  onClick={() => {
                    play('random.click');
                    setFullscreen(true);
                  }}
                />
              </div>
            </div>

            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', flexWrap: 'wrap', gap: '0.8rem' }}>
              <div>
                <Typography type="header6">{shot.title}</Typography>
                <Typography type="captionShort" variant="dimmer">
                  {shot.worldName} · 截图时间：{shot.captureTime} · {shot.sizeLabel}
                </Typography>
              </div>
              <Pagination
                currentPage={index + 1}
                totalPages={MOCK_SCREENSHOTS.length}
                onChange={(p) => setIndex(p - 1)}
                counterStyle="index-counter"
                triggerShortcuts
                inputMode={ctx.inputMode}
              />
            </div>
          </div>

          {/* Right SideMenu */}
          <div className="ore-t2-sm-left-rail">
            <SideMenu
              narrow={narrow}
              adaptToNarrowScreens={false}
              header={<Typography type="header6">管理 ({index + 1} / {MOCK_SCREENSHOTS.length})</Typography>}
            >
              <SideMenu.ItemList>
                <SideMenu.ListItem
                  icon="Fullscreen"
                  label="全屏"
                  subtitle="放大查看完整截图"
                  onClick={() => setFullscreen(true)}
                />
                <SideMenu.ListItem
                  icon="ShareGeneric"
                  label="共享"
                  subtitle="发布到 Realms 故事或外部"
                  onClick={() => setShareMenuOpen(true)}
                />
                <SideMenu.Divider />
                <SideMenu.ListItem
                  icon="Album"
                  label="管理展示"
                  subtitle="将此截图加入档案展示区"
                  onClick={() => ctx.onNavigate?.('/manage-showcase')}
                />
                <SideMenu.ListItem
                  icon="Image"
                  label="设置世界缩略图"
                  subtitle="用作任意本地世界的封面"
                  onClick={() => ctx.onNavigate?.(`/set-world-thumbnail/${shot.id}`)}
                />
                <SideMenu.ListItem
                  icon="Save"
                  label="前往存储设置"
                  onClick={() => ctx.onNavigate?.('/storage/list/worlds')}
                />
                <SideMenu.Divider />
                <SideMenu.ListItem
                  icon="Delete"
                  label="删除截图"
                  subtitle="永久移除此截图"
                  onClick={() => setDeleteOpen(true)}
                />
              </SideMenu.ItemList>
            </SideMenu>
          </div>
        </div>

        {/* Fullscreen Modal */}
        <Modal contained open={fullscreen} onOverlayClick={() => setFullscreen(false)}>
          <Modal.Header onClose={() => setFullscreen(false)}>
            {shot.title}（{index + 1} / {MOCK_SCREENSHOTS.length}）
          </Modal.Header>
          <Modal.Content>
            <img
              src={shot.imageUrl}
              alt={shot.title}
              style={{ width: '100%', maxHeight: '36rem', objectFit: 'contain', border: '0.2rem solid #1e1e1f' }}
            />
          </Modal.Content>
          <Modal.Buttons>
            <Button
              variant="secondary"
              data-testid="fullImageModalCloseButtonTestId"
              onClick={() => setFullscreen(false)}
            >
              返回
            </Button>
          </Modal.Buttons>
        </Modal>

        {/* Share Options ModalMenu */}
        <ModalMenu
          contained
          isOpen={shareMenuOpen}
          title="共享"
          items={[
            { id: 'stories', label: '发布到 Realms 故事', description: '与领域成员分享你的冒险瞬间' },
            { id: 'external', label: '分享到外部', description: '导出截图到系统剪贴板或应用' },
          ]}
          onClose={() => setShareMenuOpen(false)}
          onItemSelect={(item) => {
            setShareMenuOpen(false);
            notify(`已执行：${item.label}`);
          }}
          inputMode={ctx.inputMode}
        />

        {/* Delete Modal */}
        <Modal contained open={deleteOpen} onOverlayClick={() => setDeleteOpen(false)} role="destructive">
          <Modal.Header role="destructive" onClose={() => setDeleteOpen(false)}>
            删除确认
          </Modal.Header>
          <Modal.Content>
            <Modal.Text>此操作无法撤销。确定要删除此截图吗？</Modal.Text>
          </Modal.Content>
          <Modal.Buttons horizontal>
            <Button
              variant="destructive"
              data-testid="screenshotDeleteModalDeleteButton"
              onClick={() => {
                setDeleteOpen(false);
                notify('截图已删除');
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
      </VanillaScreenLayout>
    </TemplateViewport>
  );
}

/* ==========================================================================
 * 5. SetWorldThumbnail (set_world_thumbnail)
 * Select a local world to apply a chosen screenshot as its thumbnail
 * ========================================================================== */

export function SetWorldThumbnailTemplate({
  ctx,
}: {
  readonly ctx: T2TemplateRenderContext;
}): React.ReactElement {
  const { play } = useSound();
  const narrow = isEffectiveNarrow(ctx);
  const preset = ctx.mockPreset ?? 'default';

  const sourceShot = MOCK_SCREENSHOTS[0];
  const [appliedWorldId, setAppliedWorldId] = useState<string | null>(null);
  const [snack, setSnack] = useState<string | null>(null);

  const worlds = preset === 'empty' ? [] : MOCK_LOCAL_WORLDS;

  const applyToWorld = (worldId: string, worldName: string): void => {
    play('random.click');
    setAppliedWorldId(worldId);
    setSnack(`${worldName} 缩略图已更新`);
  };

  return (
    <TemplateViewport ctx={ctx}>
      <VanillaScreenLayout
        title="设置世界缩略图"
        onBack={() => ctx.onNavigate?.(`/screenshot-details/${sourceShot.id}`)}
      >
        <ScrollView inputMode={ctx.inputMode} style={{ flex: 1 }}>
          <div className="ore-t2-sm-scroll-pad">
            <OptionPanel>
              <div style={{ display: 'flex', alignItems: 'center', gap: '1.2rem', flexWrap: 'wrap' }}>
                <img
                  src={sourceShot.imageUrl}
                  alt={sourceShot.title}
                  style={{ width: '12rem', height: '6.8rem', objectFit: 'cover', border: '0.2rem solid #1e1e1f' }}
                />
                <div style={{ flex: 1, minWidth: '18rem' }}>
                  <Typography type="header6">待应用截图：{sourceShot.title}</Typography>
                  <Typography type="captionShort" variant="dimmer">
                    点击下方任意本地世界，即可将该截图设置为世界封面缩略图。
                  </Typography>
                </div>
                {appliedWorldId && <Tag role="primary" icon="Checkmark">已应用缩略图</Tag>}
              </div>
            </OptionPanel>

            {worlds.length === 0 ? (
              <EmptyStateMessage
                imgSrc={ASSETS.noWorlds}
                title="这里还没有世界...！"
                text="从头开始创建新世界或从模板创建世界。"
                buttons={[
                  {
                    label: '创建新世界',
                    role: 'primary',
                    onClick: () => ctx.onNavigate?.('/create-new-world'),
                  },
                ]}
              />
            ) : narrow ? (
              <div style={{ display: 'flex', flexDirection: 'column', gap: '0.8rem' }}>
                {worlds.map((w) => (
                  <WorldListItem
                    key={w.id}
                    title={w.name}
                    gameMode={w.gameMode}
                    dateText={w.dateText}
                    sizeText={w.sizeText}
                    imageSrc={appliedWorldId === w.id ? sourceShot.imageUrl : w.imageSrc}
                    isHardcore={w.isHardcore}
                    isExperimental={w.isExperimental}
                    cloudSynced={w.cloudSynced}
                    onWorldClick={() => applyToWorld(w.id, w.name)}
                    onEdit={() => applyToWorld(w.id, w.name)}
                  />
                ))}
              </div>
            ) : (
              <div className="ore-t2-sm-editor-worlds-grid">
                {worlds.map((w) => (
                  <WorldCard
                    key={w.id}
                    title={w.name}
                    gameMode={w.gameMode}
                    dateText={w.dateText}
                    sizeText={w.sizeText}
                    imageSrc={appliedWorldId === w.id ? sourceShot.imageUrl : w.imageSrc}
                    isHardcore={w.isHardcore}
                    isExperimental={w.isExperimental}
                    cloudSynced={w.cloudSynced}
                    onWorldClick={() => applyToWorld(w.id, w.name)}
                    onEdit={() => applyToWorld(w.id, w.name)}
                  />
                ))}
              </div>
            )}
          </div>
        </ScrollView>

        {snack && <div className="ore-t2-sm-snackbar">{snack}</div>}
      </VanillaScreenLayout>
    </TemplateViewport>
  );
}

/* ==========================================================================
 * 6. ShowcaseDetails (showcase_details)
 * Full-screen viewer for a showcased screenshot with report / share / fullscreen
 * ========================================================================== */

export function ShowcaseDetailsTemplate({
  ctx,
}: {
  readonly ctx: T2TemplateRenderContext;
}): React.ReactElement {
  const { play } = useSound();
  const narrow = isEffectiveNarrow(ctx);

  const showcasedShots = MOCK_SCREENSHOTS.filter((s) => s.showcased);
  const [index, setIndex] = useState(0);
  const [fullscreen, setFullscreen] = useState(false);
  const [reportModalOpen, setReportModalOpen] = useState(false);
  const [snack, setSnack] = useState<string | null>(null);

  const shot = showcasedShots[index] ?? showcasedShots[0];

  return (
    <TemplateViewport ctx={ctx}>
      <VanillaScreenLayout
        title="AlexCrafter 的截图详细信息"
        onBack={() => ctx.onNavigate?.('/screenshot-showcase')}
        footer={
          <InputLegend
            contained
            inputMode={ctx.inputMode}
            left={[
              { button: 'LT', label: '上一个', onClick: () => setIndex((i) => Math.max(0, i - 1)) },
              { button: 'RT', label: '下一个', onClick: () => setIndex((i) => Math.min(showcasedShots.length - 1, i + 1)) },
            ]}
            right={[
              { button: 'X', label: '全屏', onClick: () => setFullscreen(true) },
              { button: 'B', label: '返回', onClick: () => ctx.onNavigate?.('/screenshot-showcase') },
            ]}
          />
        }
      >
        <div className="ore-t2-sm-two-col">
          <div className="ore-t2-sm-right-main">
            <div className="ore-t2-sm-shot-viewer-stage">
              <img src={shot.imageUrl} alt={shot.title} />
              <div className="ore-t2-sm-shot-badges">
                {shot.featured && <Tag role="primary">特色</Tag>}
                <Tag role="informative">展示相册</Tag>
              </div>
            </div>
            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', flexWrap: 'wrap', gap: '0.8rem' }}>
              <div>
                <Typography type="header6">{shot.title}</Typography>
                <Typography type="captionShort" variant="dimmer">
                  拍摄者：AlexCrafter · {shot.captureTime}
                </Typography>
              </div>
              <Pagination
                currentPage={index + 1}
                totalPages={showcasedShots.length}
                onChange={(p) => setIndex(p - 1)}
                counterStyle="index-counter"
                triggerShortcuts
                inputMode={ctx.inputMode}
              />
            </div>
          </div>

          <div className="ore-t2-sm-left-rail">
            <SideMenu
              narrow={narrow}
              adaptToNarrowScreens={false}
              header={<Typography type="header6">展示截图操作</Typography>}
            >
              <SideMenu.ItemList>
                <SideMenu.ListItem
                  icon="Fullscreen"
                  label="全屏"
                  subtitle="无遮挡查看原图"
                  onClick={() => setFullscreen(true)}
                />
                <SideMenu.ListItem
                  icon="ShareGeneric"
                  label="共享"
                  subtitle="分享此展示截图链接"
                  onClick={() => {
                    play('random.click');
                    setSnack('已复制展示截图链接');
                  }}
                />
                <SideMenu.Divider />
                <SideMenu.ListItem
                  icon="Warning"
                  label="举报"
                  subtitle="举报不当截图内容"
                  onClick={() => setReportModalOpen(true)}
                />
              </SideMenu.ItemList>
            </SideMenu>
          </div>
        </div>

        <Modal contained open={fullscreen} onOverlayClick={() => setFullscreen(false)}>
          <Modal.Header onClose={() => setFullscreen(false)}>{shot.title}</Modal.Header>
          <Modal.Content>
            <img
              src={shot.imageUrl}
              alt={shot.title}
              style={{ width: '100%', maxHeight: '36rem', objectFit: 'contain', border: '0.2rem solid #1e1e1f' }}
            />
          </Modal.Content>
          <Modal.Buttons>
            <Button
              variant="secondary"
              data-testid="fullImageModalCloseButtonTestId"
              onClick={() => setFullscreen(false)}
            >
              返回
            </Button>
          </Modal.Buttons>
        </Modal>

        <Modal contained open={reportModalOpen} onOverlayClick={() => setReportModalOpen(false)}>
          <Modal.Header onClose={() => setReportModalOpen(false)}>举报展示截图</Modal.Header>
          <Modal.Content>
            <Modal.Text>
              如果该截图包含违反《Minecraft 社区准则》的内容，请前往玩家举报流程提交审核。
            </Modal.Text>
          </Modal.Content>
          <Modal.Buttons horizontal>
            <Button
              variant="destructive"
              onClick={() => {
                setReportModalOpen(false);
                setSnack('已提交截图审核反馈');
              }}
            >
              提交举报
            </Button>
            <Button variant="secondary" onClick={() => setReportModalOpen(false)}>
              取消
            </Button>
          </Modal.Buttons>
        </Modal>

        {snack && <div className="ore-t2-sm-snackbar">{snack}</div>}
      </VanillaScreenLayout>
    </TemplateViewport>
  );
}
