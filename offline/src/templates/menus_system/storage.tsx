import React, { useEffect, useMemo, useState } from 'react';
import {
  Button,
  CenteredPageLayout,
  Checkbox,
  Icon,
  OptionPanel,
  Spacing,
  Typography,
  VanillaScreenLayout,
} from '../../components/menus_core';
import {
  DescriptionList,
  EmptyStateMessage,
  InlineMessage,
  Modal,
  Pagination,
  ProgressBar,
  ScrollView,
  SpecializedModals,
  Tag,
  WorldListItem,
} from '../../components/menus_containers';
import type { T2TemplateRenderContext } from '../types';
import {
  formatSizeMB,
  HBUI_ASSETS,
  L,
  PRIMARY_NINE_STORAGE_CATEGORIES,
  resolveStorageCategory,
  SystemScreenFrame,
  useSysSound,
  useTransientToast,
  type StorageCategoryKey,
  type StorageItemRecord,
} from './shared';

/* ==================== 1. StorageList (storage_list) ==================== */

export function StorageListScreen({
  ctx,
}: {
  readonly ctx: T2TemplateRenderContext;
}): React.ReactElement {
  const playSound = useSysSound();
  const { message: toastMsg, showToast } = useTransientToast();

  const [categoryKey, setCategoryKey] = useState<StorageCategoryKey>(
    () => resolveStorageCategory(ctx.activeTab ?? ctx.variant).key,
  );
  const [deletedIds, setDeletedIds] = useState<Record<string, boolean>>({});
  const [selectedIds, setSelectedIds] = useState<string[]>([]);
  const [page, setPage] = useState(1);
  const [confirmOpen, setConfirmOpen] = useState(false);
  const [deleting, setDeleting] = useState(false);

  useEffect(() => {
    const nextKey = ctx.activeTab ?? ctx.variant;
    if (nextKey) {
      setCategoryKey(resolveStorageCategory(nextKey).key);
      setSelectedIds([]);
      setPage(1);
    }
  }, [ctx.activeTab, ctx.variant]);

  const category = resolveStorageCategory(categoryKey);

  const rawItems: readonly StorageItemRecord[] = useMemo(() => {
    if (ctx.mockPreset === 'empty') return [];
    const base = category.items.filter((it) => !deletedIds[it.id]);
    if (ctx.mockPreset === 'populated') {
      return [
        ...base,
        ...base.map((it, idx) => ({
          ...it,
          id: `${it.id}-copy-${idx}`,
          nameZh: `${it.nameZh} (备份 ${idx + 2})`,
          nameEn: `${it.nameEn} (Backup ${idx + 2})`,
          sizeMB: Number((it.sizeMB * 0.85).toFixed(1)),
        })),
      ];
    }
    return base;
  }, [category.items, ctx.mockPreset, deletedIds]);

  const itemsPerPage = 5;
  const totalPages = Math.max(1, Math.ceil(rawItems.length / itemsPerPage));
  const safePage = Math.min(page, totalPages);
  const pageItems = rawItems.slice((safePage - 1) * itemsPerPage, safePage * itemsPerPage);

  const selectedItems = useMemo(
    () => rawItems.filter((it) => selectedIds.includes(it.id)),
    [rawItems, selectedIds],
  );
  const totalCategoryMB = useMemo(
    () => rawItems.reduce((sum, it) => sum + it.sizeMB, 0),
    [rawItems],
  );
  const selectedMB = useMemo(
    () => selectedItems.reduce((sum, it) => sum + it.sizeMB, 0),
    [selectedItems],
  );
  const allSelected = rawItems.length > 0 && selectedIds.length === rawItems.length;

  const dependentWorldsWarning = useMemo(() => {
    const names = new Set<string>();
    for (const it of selectedItems) {
      for (const w of it.dependentWorlds ?? []) names.add(w);
    }
    return [...names];
  }, [selectedItems]);

  const toggleItem = (id: string): void => {
    setSelectedIds((prev) =>
      prev.includes(id) ? prev.filter((x) => x !== id) : [...prev, id],
    );
  };

  const handleToggleSelectAll = (): void => {
    playSound('random.click');
    if (allSelected) {
      setSelectedIds([]);
    } else {
      setSelectedIds(rawItems.map((it) => it.id));
    }
  };

  const handleConfirmDelete = (): void => {
    playSound('random.click');
    setConfirmOpen(false);
    setDeleting(true);
    window.setTimeout(() => {
      setDeletedIds((prev) => {
        const next = { ...prev };
        for (const id of selectedIds) next[id] = true;
        return next;
      });
      const count = selectedIds.length;
      const freed = formatSizeMB(selectedMB);
      setSelectedIds([]);
      setDeleting(false);
      showToast(
        L(ctx, `已永久删除 ${count} 项，释放 ${freed}`, `Deleted ${count} items (${freed} freed)`),
      );
    }, 550);
  };

  const isOldWorldCategory = Boolean(category.isOldWorldFlow);

  return (
    <SystemScreenFrame ctx={ctx}>
      <VanillaScreenLayout
        title={L(ctx, category.titleZh, category.titleEn)}
        onBack={() => ctx.onNavigate?.('/oreui-settings/storage')}
        navbarRight={
          <Tag role="neutral80" bordered>
            {formatSizeMB(totalCategoryMB)}
          </Tag>
        }
      >
        <div
          style={{
            display: 'flex',
            flexDirection: 'column',
            flex: 1,
            minHeight: 0,
            width: '100%',
            maxWidth: '92rem',
            margin: '0 auto',
            padding: ctx.narrow ? '1rem' : '1.4rem 2rem',
            gap: '1rem',
          }}
        >
          {/* All 9 Storage Categories Quick Selector */}
          <div className="ore-sys-storage-pills" role="tablist" aria-label={L(ctx, '存储分类', 'Storage Categories')}>
            {PRIMARY_NINE_STORAGE_CATEGORIES.map((cat) => {
              const active =
                cat.key === category.key ||
                (cat.key === 'oldWorlds' &&
                  (category.key === 'legacyWorlds' ||
                    category.key === 'retailLegacyToPreviewWorlds' ||
                    category.key === 'retailLocalToPreviewWorlds'));
              return (
                <button
                  key={cat.key}
                  type="button"
                  role="tab"
                  aria-selected={active}
                  className={['ore-sys-chip-btn', active ? 'is-active' : ''].filter(Boolean).join(' ')}
                  onClick={() => {
                    playSound('random.click');
                    setCategoryKey(cat.key);
                    setSelectedIds([]);
                    setPage(1);
                  }}
                >
                  <Icon name={cat.icon} width="1.5rem" height="1.5rem" color="currentColor" />
                  <span>{L(ctx, cat.titleZh, cat.titleEn)}</span>
                </button>
              );
            })}
          </div>

          {/* Storage Usage Gauge */}
          <div className="ore-sys-storage-gauge">
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '0.6rem' }}>
              <Typography type="body">
                {L(ctx, `${category.titleZh}占用总计`, `${category.titleEn} Total`)}：{formatSizeMB(totalCategoryMB)}（{rawItems.length} {L(ctx, '项', 'items')}）
              </Typography>
              {selectedIds.length > 0 && (
                <Tag role="destructiveTint" bordered>
                  {L(ctx, `已选 ${selectedIds.length} 项 · ${formatSizeMB(selectedMB)}`, `${selectedIds.length} selected · ${formatSizeMB(selectedMB)}`)}
                </Tag>
              )}
            </div>
            <ProgressBar
              percentage={Math.min(100, Math.round((totalCategoryMB / 1024) * 100))}
              tall
              fillColor={selectedIds.length > 0 ? '#ff8080' : '#6cc349'}
            />
          </div>

          {/* Old Worlds Conversion Notice OR Multi-Select Toolbar */}
          {isOldWorldCategory ? (
            <InlineMessage icon="Information" role="informative">
              <InlineMessage.Text>
                {category.key === 'retailLocalToPreviewWorlds'
                  ? L(
                      ctx,
                      '选择一个零售版世界以导入并转换为预览版《Minecraft》格式。',
                      'Select a retail world to import and convert to Preview format.',
                    )
                  : L(
                      ctx,
                      '选择一个旧世界以将其转换为最新版本的《Minecraft》，并在世界列表中保留副本。',
                      'Select an old world to convert it to the latest version of Minecraft.',
                    )}
              </InlineMessage.Text>
            </InlineMessage>
          ) : (
            <div className="ore-sys-storage-toolbar">
              <div style={{ display: 'flex', alignItems: 'center', gap: '1rem', flexWrap: 'wrap' }}>
                <Button
                  variant="secondary"
                  disabled={rawItems.length === 0}
                  data-testid="select-all-button"
                  onClick={handleToggleSelectAll}
                >
                  {allSelected
                    ? L(ctx, '取消全选', 'Deselect All')
                    : L(ctx, '全选', 'Select All')}
                </Button>
                <Typography type="captionShort" variant="dimmer">
                  {selectedIds.length > 0
                    ? L(
                        ctx,
                        `已选中 ${selectedIds.length} 个项目（共 ${formatSizeMB(selectedMB)}）`,
                        `${selectedIds.length} selected (${formatSizeMB(selectedMB)})`,
                      )
                    : L(ctx, '勾选项目以批量删除并释放空间', 'Select items to delete and free space')}
                </Typography>
              </div>
              <Button
                variant="destructive"
                Icon="Delete"
                disabled={rawItems.length === 0 || selectedIds.length === 0}
                data-testid="delete-button"
                onClick={() => setConfirmOpen(true)}
              >
                {selectedIds.length > 0
                  ? L(ctx, `删除 (${selectedIds.length})`, `Delete (${selectedIds.length})`)
                  : L(ctx, '删除', 'Delete')}
              </Button>
            </div>
          )}

          {/* Scrollable Storage Item List */}
          <ScrollView
            inputMode={ctx.inputMode}
            alwaysShowScrollbar={ctx.inputMode !== 'touch'}
            style={{ flex: 1, minHeight: 0 }}
          >
            {pageItems.length === 0 ? (
              <EmptyStateMessage
                title={L(ctx, `没有${category.titleZh}`, `No ${category.titleEn}`)}
                text={L(
                  ctx,
                  '此分类下暂无已存储的项目。',
                  'There are currently no items stored in this category.',
                )}
                imgSrc={HBUI_ASSETS.noSaves}
                buttons={
                  Object.keys(deletedIds).length > 0
                    ? [
                        {
                          label: L(ctx, '恢复示例数据', 'Restore Sample Data'),
                          role: 'secondary',
                          onClick: () => setDeletedIds({}),
                        },
                      ]
                    : undefined
                }
              />
            ) : (
              <div style={{ display: 'flex', flexDirection: 'column', gap: '0.8rem', paddingRight: '0.6rem' }}>
                {pageItems.map((item) => {
                  const isChecked = selectedIds.includes(item.id);
                  return (
                    <div
                      key={item.id}
                      className={['ore-sys-storage-item-row', isChecked ? 'is-selected' : '']
                        .filter(Boolean)
                        .join(' ')}
                    >
                      {!isOldWorldCategory && (
                        <Checkbox
                          value={isChecked}
                          onClick={() => toggleItem(item.id)}
                          narrationText={L(ctx, item.nameZh, item.nameEn)}
                        />
                      )}
                      <div className="ore-sys-storage-thumb">
                        <img src={item.thumb} alt={L(ctx, item.nameZh, item.nameEn)} />
                      </div>
                      <div style={{ flex: 1, minWidth: 0 }}>
                        <div style={{ display: 'flex', alignItems: 'center', gap: '0.6rem', flexWrap: 'wrap' }}>
                          <Typography type="body" overflowEllipsis>
                            {L(ctx, item.nameZh, item.nameEn)}
                          </Typography>
                          {item.cloudSynced && (
                            <Tag role="informative" icon="CloudSave">
                              {L(ctx, '云同步', 'Cloud')}
                            </Tag>
                          )}
                          {item.dependentWorlds && item.dependentWorlds.length > 0 && (
                            <Tag role="noticeTint">
                              {L(
                                ctx,
                                `${item.dependentWorlds.length} 个世界依赖`,
                                `${item.dependentWorlds.length} world deps`,
                              )}
                            </Tag>
                          )}
                        </div>
                        <Spacing size={1} />
                        <Typography type="captionShort" variant="dimmer">
                          {L(ctx, item.subtitleZh, item.subtitleEn)} • v{item.version} • {item.date}
                        </Typography>
                      </div>
                      <div style={{ display: 'flex', alignItems: 'center', gap: '0.8rem', flexShrink: 0 }}>
                        <Typography type="body">{formatSizeMB(item.sizeMB)}</Typography>
                        {(category.key === 'worlds' || isOldWorldCategory) && (
                          <Button
                            variant="secondary"
                            Icon="ChevronRight"
                            onClick={() => {
                              playSound('random.click');
                              if (isOldWorldCategory) {
                                ctx.onNavigate?.(`/storage/manage/${category.key}/${item.id}`);
                              } else {
                                ctx.onNavigate?.(`/storage/manage/world/${item.id}`);
                              }
                            }}
                          >
                            {isOldWorldCategory ? L(ctx, '转换', 'Convert') : L(ctx, '管理', 'Manage')}
                          </Button>
                        )}
                      </div>
                    </div>
                  );
                })}
              </div>
            )}
          </ScrollView>

          {totalPages > 1 && (
            <div style={{ display: 'flex', justifyContent: 'center' }}>
              <Pagination
                currentPage={safePage}
                totalPages={totalPages}
                onChange={setPage}
                inputMode={ctx.inputMode}
              />
            </div>
          )}
        </div>

        {/* Delete Confirmation Modal (VAe) */}
        <Modal contained open={confirmOpen} onOverlayClick={() => setConfirmOpen(false)}>
          <Modal.Header onClose={() => setConfirmOpen(false)}>
            {L(
              ctx,
              `永久删除 ${selectedIds.length} 物品？`,
              `Permanently delete ${selectedIds.length} items?`,
            )}
          </Modal.Header>
          <Modal.Content>
            <Modal.Paragraphs
              paragraphs={[
                L(
                  ctx,
                  `确定要删除选中的 ${selectedIds.length} 项（共 ${formatSizeMB(selectedMB)}）吗？这些物品将永远丢失（很长一段时间！）`,
                  `Are you sure you want to permanently delete ${selectedIds.length} items (${formatSizeMB(selectedMB)})? They will be lost forever!`,
                ),
                L(
                  ctx,
                  '你可以从市场重新下载已购买的内容。',
                  'Purchased Marketplace content can be redownloaded later.',
                ),
              ]}
            />
            {dependentWorldsWarning.length > 0 && (
              <>
                <Modal.Text>
                  {L(
                    ctx,
                    '删除模板可能会导致下列世界无法再按预期运行：',
                    'Deleting templates may affect the following worlds:',
                  )}
                </Modal.Text>
                <Modal.List items={dependentWorldsWarning} />
              </>
            )}
          </Modal.Content>
          <Modal.Buttons horizontal>
            <Button
              variant="destructive"
              data-testid="delete-list-items-confirmation-modal-confirm-button"
              onClick={handleConfirmDelete}
            >
              {L(ctx, '删除', 'Delete')}
            </Button>
            <Button
              variant="secondary"
              data-testid="delete-list-items-confirmation-modal-cancel-button"
              onClick={() => setConfirmOpen(false)}
            >
              {L(ctx, '取消', 'Cancel')}
            </Button>
          </Modal.Buttons>
        </Modal>

        {deleting && (
          <SpecializedModals.ProgressSpinnerModal
            contained
            title={L(ctx, '正在删除所选内容', 'Deleting Selected Content')}
            status={L(ctx, '正在释放本地存储空间...', 'Freeing local disk space...')}
          />
        )}

        {toastMsg && <div className="ore-sys-toast-banner">{toastMsg}</div>}
      </VanillaScreenLayout>
    </SystemScreenFrame>
  );
}

/* ==================== 2. ManageWorldStorage (storage_manage_world) ==================== */

export function ManageWorldStorageScreen({
  ctx,
}: {
  readonly ctx: T2TemplateRenderContext;
}): React.ReactElement {
  const playSound = useSysSound();
  const { message: toastMsg, showToast } = useTransientToast();

  const [cloudSynced, setCloudSynced] = useState(true);
  const [syncing, setSyncing] = useState(false);
  const [deleteModalOpen, setDeleteModalOpen] = useState(false);
  const [failureModalOpen, setFailureModalOpen] = useState(ctx.mockPreset === 'error');
  const [quotaModalOpen, setQuotaModalOpen] = useState(false);
  const [worldDeleted, setWorldDeleted] = useState(false);

  useEffect(() => {
    setFailureModalOpen(ctx.mockPreset === 'error');
  }, [ctx.mockPreset]);

  const handleCloudAction = (): void => {
    playSound('random.click');
    setSyncing(true);
    window.setTimeout(() => {
      setSyncing(false);
      setCloudSynced((prev) => {
        const next = !prev;
        showToast(
          next
            ? L(ctx, '世界已同步至 Xbox 云端存储', 'World uploaded to Cloud Storage')
            : L(ctx, '世界已从云端移除（保留本地副本）', 'World removed from cloud (kept locally)'),
        );
        return next;
      });
    }, 650);
  };

  return (
    <SystemScreenFrame ctx={ctx}>
      <CenteredPageLayout
        title={L(ctx, '管理世界存储', 'Manage World Storage')}
        narrow={ctx.narrow}
        onBack={() => ctx.onNavigate?.('/storage/list/worlds')}
      >
        {ctx.mockPreset === 'empty' || worldDeleted ? (
          <EmptyStateMessage
            title={L(ctx, '未找到世界', 'World Not Found')}
            text={L(
              ctx,
              '我们找不到所要查找的世界，它可能已被删除或移动到其他位置。',
              'We could not find the world you were looking for.',
            )}
            imgSrc={HBUI_ASSETS.noWorlds}
            buttons={[
              {
                label: L(ctx, '返回世界列表', 'Back to Worlds'),
                role: 'primary',
                onClick: () => {
                  setWorldDeleted(false);
                  ctx.onNavigate?.('/storage/list/worlds');
                },
              },
            ]}
          />
        ) : (
          <div style={{ display: 'flex', flexDirection: 'column', gap: '1.2rem', width: '100%' }}>
            <WorldListItem
              title={L(ctx, '主世界生存档案', 'Overworld Survival Main')}
              subtitle="v1.26.71"
              dateText="2026-12-26"
              sizeText="184.6 MB"
              gameMode={L(ctx, '生存', 'Survival')}
              cloudSynced={cloudSynced}
              imageSrc={HBUI_ASSETS.worldFancy}
            />

            <DescriptionList>
              <DescriptionList.Pair
                icon="LocalSave"
                label={L(ctx, '本地存储占用', 'Local Storage Size')}
                value="184.6 MB"
              />
              <DescriptionList.Pair
                icon="CloudSave"
                label={L(ctx, '云同步状态', 'Cloud Sync Status')}
                value={
                  cloudSynced
                    ? L(ctx, '已同步（本地 + 云端）', 'Cloud Synced (Local + Cloud)')
                    : L(ctx, '仅限本地', 'Local Only')
                }
              />
              <DescriptionList.Pair
                icon="AddResourcePack"
                label={L(ctx, '绑定资源包与行为包', 'Attached Packs')}
                value={L(ctx, '2 个资源包 • 1 个行为包', '2 Resource • 1 Behavior')}
              />
              <DescriptionList.Progress
                icon="Cloud"
                label={L(ctx, 'Xbox 云存储配额使用', 'Cloud Storage Quota')}
                value={cloudSynced ? 412 : 228}
                total={1024}
              />
            </DescriptionList>

            <OptionPanel>
              <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
                <Button
                  variant="primary"
                  Icon={cloudSynced ? 'Cloud' : 'CloudSave'}
                  fullWidth
                  data-testid="manage-world-storage-cloud-sync-button"
                  onClick={handleCloudAction}
                >
                  {cloudSynced
                    ? L(ctx, '从云端移除', 'Remove from Cloud')
                    : L(ctx, '上传到云端', 'Upload to Cloud')}
                </Button>
                <div style={{ display: 'flex', gap: '0.8rem', flexWrap: 'wrap' }}>
                  <Button
                    variant="secondary"
                    onClick={() => setFailureModalOpen(true)}
                  >
                    {L(ctx, '模拟同步失败弹窗', 'Preview Sync Error')}
                  </Button>
                  <Button
                    variant="secondary"
                    onClick={() => setQuotaModalOpen(true)}
                  >
                    {L(ctx, '模拟空间不足弹窗', 'Preview Quota Error')}
                  </Button>
                </div>
                <Button
                  variant="destructive"
                  Icon="Delete"
                  fullWidth
                  data-testid="manage-world-storage-delete-button"
                  onClick={() => setDeleteModalOpen(true)}
                >
                  {cloudSynced
                    ? L(ctx, '删除本地和云端世界', 'Delete Local and Cloud World')
                    : L(ctx, '删除本地世界', 'Delete Local World')}
                </Button>
              </div>
            </OptionPanel>
          </div>
        )}

        {/* Delete World Confirmation Modal */}
        <Modal contained open={deleteModalOpen} onOverlayClick={() => setDeleteModalOpen(false)}>
          <Modal.Header onClose={() => setDeleteModalOpen(false)}>
            {L(ctx, '删除世界', 'Delete World')}
          </Modal.Header>
          <Modal.Content>
            <Modal.Paragraphs
              paragraphs={[
                L(ctx, '是否确定要删除“主世界生存档案”？', 'Are you sure you want to delete "Overworld Survival Main"?'),
                L(ctx, '如果删除，此世界将会永远消失...而且无法恢复！', 'If deleted, this world will be lost forever and cannot be recovered!'),
              ]}
            />
          </Modal.Content>
          <Modal.Buttons horizontal>
            <Button
              variant="destructive"
              data-testid="delete-world-confirmation-modal-primary-button"
              onClick={() => {
                playSound('random.click');
                setDeleteModalOpen(false);
                setWorldDeleted(true);
                showToast(L(ctx, '世界已删除', 'World deleted'));
              }}
            >
              {L(ctx, '永久删除', 'Delete Permanently')}
            </Button>
            <Button
              variant="secondary"
              data-testid="delete-world-confirmation-modal-secondary-button"
              onClick={() => setDeleteModalOpen(false)}
            >
              {L(ctx, '取消', 'Cancel')}
            </Button>
          </Modal.Buttons>
        </Modal>

        {/* Cloud Sync Failure Modal */}
        <Modal contained open={failureModalOpen} onOverlayClick={() => setFailureModalOpen(false)}>
          <Modal.Header role="destructive" onClose={() => setFailureModalOpen(false)}>
            {L(ctx, '上传失败', 'Upload Failed')}
          </Modal.Header>
          <Modal.Content center>
            <Modal.Text center>
              {L(
                ctx,
                '上传此世界的数据至云端时出现问题。请检查你的互联网连接并重试。',
                'There was a problem uploading this world to the cloud. Check your connection and try again.',
              )}
            </Modal.Text>
          </Modal.Content>
          <Modal.Buttons horizontal>
            <Button
              variant="primary"
              data-testid="cloud-sync-failure-modal-retry-button"
              onClick={() => {
                setFailureModalOpen(false);
                handleCloudAction();
              }}
            >
              {L(ctx, '重试', 'Retry')}
            </Button>
            <Button
              variant="secondary"
              data-testid="cloud-sync-failure-modal-secondary-button"
              onClick={() => setFailureModalOpen(false)}
            >
              {L(ctx, '取消', 'Cancel')}
            </Button>
          </Modal.Buttons>
        </Modal>

        {/* Cloud Sync Out of Storage Modal */}
        <Modal contained open={quotaModalOpen} onOverlayClick={() => setQuotaModalOpen(false)}>
          <Modal.Header role="notice" onClose={() => setQuotaModalOpen(false)}>
            {L(ctx, '上传失败 · 空间不足！', 'Upload Failed · Out of Space!')}
          </Modal.Header>
          <Modal.Content>
            <Modal.Text>
              {L(
                ctx,
                '你的世界的大小是 184.6 MB，且你的云存储只有 96.0 MB 的可用空间。请移除或删除其他世界，腾出更多空间。',
                'Your world is 184.6 MB, and your cloud storage only has 96.0 MB available. Remove or delete other worlds to free up space.',
              )}
            </Modal.Text>
          </Modal.Content>
          <Modal.Buttons horizontal>
            <Button
              variant="primary"
              data-testid="cloud-sync-out-of-storage-modal-primary-button"
              onClick={() => {
                setQuotaModalOpen(false);
                ctx.onNavigate?.('/storage/list/worlds');
              }}
            >
              {L(ctx, '管理世界', 'Manage Worlds')}
            </Button>
            <Button
              variant="secondary"
              data-testid="cloud-sync-out-of-storage-modal-secondary-button"
              onClick={() => setQuotaModalOpen(false)}
            >
              {L(ctx, '取消', 'Cancel')}
            </Button>
          </Modal.Buttons>
        </Modal>

        {syncing && (
          <SpecializedModals.AsyncProgressModal
            contained
            title={cloudSynced ? L(ctx, '正在移除...', 'Removing...') : L(ctx, '正在上传...', 'Uploading...')}
            description={L(ctx, '正在与 Xbox 云端同步世界存档...', 'Syncing world data with Xbox Cloud...')}
            cancellable={false}
          />
        )}

        {toastMsg && <div className="ore-sys-toast-banner">{toastMsg}</div>}
      </CenteredPageLayout>
    </SystemScreenFrame>
  );
}

/* ==================== 3. ManageOldWorldStorage (storage_manage_old_world) ==================== */

export function ManageOldWorldStorageScreen({
  ctx,
}: {
  readonly ctx: T2TemplateRenderContext;
}): React.ReactElement {
  const playSound = useSysSound();
  const [converting, setConverting] = useState(false);
  const [progress, setProgress] = useState(0);

  const isRetailLocal = ctx.variant === 'retailLocalToPreviewWorlds';
  const screenTitle = isRetailLocal
    ? L(ctx, '零售世界', 'Retail Worlds')
    : ctx.variant === 'retailLegacyToPreviewWorlds'
      ? L(ctx, '旧零售世界', 'Old Retail Worlds')
      : L(ctx, '旧世界', 'Old Worlds');

  const worldName = L(ctx, '2021 主机版纪念世界', '2021 Console Edition World');

  const startConversion = (): void => {
    playSound('random.click');
    setConverting(true);
    setProgress(12);
  };

  useEffect(() => {
    if (!converting) return;
    if (progress >= 100) {
      const doneTimer = window.setTimeout(() => {
        setConverting(false);
        ctx.onNavigate?.('/storage/conversion-result/legacyWorlds/old-world-01');
      }, 350);
      return () => window.clearTimeout(doneTimer);
    }
    const stepTimer = window.setTimeout(() => {
      setProgress((p) => Math.min(100, p + 22));
    }, 260);
    return () => window.clearTimeout(stepTimer);
  }, [converting, progress, ctx]);

  return (
    <SystemScreenFrame ctx={ctx}>
      <CenteredPageLayout
        title={screenTitle}
        narrow={ctx.narrow}
        onBack={() => ctx.onNavigate?.('/storage/list/oldWorlds')}
        footer={
          <div style={{ display: 'flex', justifyContent: 'flex-end', gap: '1.2rem', width: '100%' }}>
            <Button
              variant="secondary"
              data-testid="manage-old-world-storage-secondary-action"
              onClick={() => ctx.onNavigate?.('/storage/list/oldWorlds')}
            >
              {L(ctx, '取消', 'Cancel')}
            </Button>
            <Button
              variant="primary"
              data-testid="manage-old-world-storage-primary-action"
              onClick={startConversion}
            >
              {L(ctx, '转换', 'Convert')}
            </Button>
          </div>
        }
      >
        <Typography type="header5A">{L(ctx, '转换你的世界', 'Convert Your World')}</Typography>
        <Spacing size={3} />
        <WorldListItem
          title={worldName}
          subtitle="Legacy 1.16"
          dateText="2021-06-18"
          sizeText="44.2 MB"
          gameMode={L(ctx, '生存', 'Survival')}
          cloudSynced={false}
          imageSrc={HBUI_ASSETS.worldDonkey}
        />
        <Spacing size={3} />
        <Typography type="captionLong">
          {isRetailLocal
            ? L(
                ctx,
                `你需要将“${worldName}”转换为预览版《Minecraft》才可以玩。`,
                `You need to convert "${worldName}" to Minecraft Preview before you can play it.`,
              )
            : L(
                ctx,
                `你需要将“${worldName}”转换为最新版本的《Minecraft》才可以玩。`,
                `You need to convert "${worldName}" to the latest version of Minecraft to play it.`,
              )}
        </Typography>
        <Spacing size={2} />
        <Typography type="captionLong" variant="dimmer">
          {L(ctx, '你的世界列表中会新增一个副本。', 'A new copy will be added to your worlds list.')}
        </Typography>

        <Modal contained open={converting}>
          <Modal.Header hideCloseButton>
            {L(ctx, '正在转换世界', 'Converting World')}
          </Modal.Header>
          <Modal.Content center>
            <Modal.Text center>
              {L(
                ctx,
                `正在升级区块数据与实体格式：“${worldName}”...`,
                `Upgrading chunk format and entities for "${worldName}"...`,
              )}
            </Modal.Text>
            {isRetailLocal ? (
              <Modal.Spinner />
            ) : (
              <Modal.Progress percentage={progress} label={L(ctx, '转换进度', 'Conversion progress')} />
            )}
          </Modal.Content>
        </Modal>
      </CenteredPageLayout>
    </SystemScreenFrame>
  );
}

/* ==================== 4. OldWorldConversionResult (storage_conversion_result) ==================== */

export function OldWorldConversionResultScreen({
  ctx,
}: {
  readonly ctx: T2TemplateRenderContext;
}): React.ReactElement {
  const playSound = useSysSound();
  const [resultMode, setResultMode] = useState<'success' | 'conversionFailed' | 'insufficientSpace'>(
    ctx.mockPreset === 'error' ? 'conversionFailed' : 'success',
  );

  useEffect(() => {
    setResultMode(ctx.mockPreset === 'error' ? 'conversionFailed' : 'success');
  }, [ctx.mockPreset]);

  const isError = resultMode !== 'success';

  const headerText = isError
    ? L(ctx, '无法转换世界', 'Unable to Convert World')
    : L(ctx, '世界转换完成！', 'World Conversion Complete!');

  const bodyText =
    resultMode === 'insufficientSpace'
      ? L(
          ctx,
          '设备磁盘空间不足，无法创建转换后的世界副本。请释放至少 96 MB 存储空间后重试。',
          'Insufficient disk space to create the converted world copy. Free at least 96 MB and try again.',
        )
      : resultMode === 'conversionFailed'
        ? L(
            ctx,
            '转换旧世界存档时发生数据校验错误，原始旧世界未被修改。',
            'A data verification error occurred while converting this world. Your original world was not modified.',
          )
        : L(
            ctx,
            '“2021 主机版纪念世界”已成功升级至 Bedrock 1.26.71，并已添加到你的世界列表。',
            '"2021 Console Edition World" has been upgraded to Bedrock 1.26.71 and added to your worlds list.',
          );

  return (
    <SystemScreenFrame ctx={ctx}>
      <CenteredPageLayout
        title={L(ctx, '旧世界转换结果', 'Old World Conversion Result')}
        narrow={ctx.narrow}
        onBack={() => ctx.onNavigate?.('/storage/list/oldWorlds')}
        footer={
          <div style={{ display: 'flex', justifyContent: 'flex-end', gap: '1.2rem', width: '100%' }}>
            <Button
              variant="secondary"
              data-testid="old-world-conversion-result-secondary-action"
              onClick={() => ctx.onNavigate?.('/storage/list/oldWorlds')}
            >
              {L(ctx, '返回存储', 'Back to Storage')}
            </Button>
            <Button
              variant="primary"
              data-testid="old-world-conversion-result-primary-action"
              onClick={() => {
                playSound('random.click');
                ctx.onNavigate?.(isError ? '/storage/manage/legacyWorlds/old-world-01' : '/play/all');
              }}
            >
              {isError ? L(ctx, '重试', 'Retry') : L(ctx, '进入世界列表', 'Go to Worlds')}
            </Button>
          </div>
        }
      >
        <div className="ore-sys-variant-strip" style={{ justifyContent: 'flex-start' }}>
          {(
            [
              ['success', L(ctx, '转换成功', 'Success')],
              ['conversionFailed', L(ctx, '转换失败', 'Conversion Failed')],
              ['insufficientSpace', L(ctx, '空间不足', 'Insufficient Space')],
            ] as const
          ).map(([id, label]) => (
            <button
              key={id}
              type="button"
              className={['ore-sys-chip-btn', resultMode === id ? 'is-active' : ''].filter(Boolean).join(' ')}
              onClick={() => {
                playSound('random.click');
                setResultMode(id);
              }}
            >
              {label}
            </button>
          ))}
        </div>

        <div style={{ display: 'flex', alignItems: 'center', gap: '1rem' }}>
          <Icon
            name={isError ? 'Warning' : 'Checkmark'}
            width="2.6rem"
            height="2.6rem"
            color={isError ? '#ff8080' : '#6cc349'}
          />
          <Typography type="header5A">{headerText}</Typography>
        </div>
        <Spacing size={3} />
        <Typography type="captionLong">{bodyText}</Typography>
      </CenteredPageLayout>
    </SystemScreenFrame>
  );
}
