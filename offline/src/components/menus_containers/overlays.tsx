import React, {
  createContext,
  useContext,
  useEffect,
  useMemo,
  useRef,
  useState,
} from 'react';
import { resolveOreUrl } from '../../core/assets';
import type { SemanticRoleOrInherit } from '../../core/theme';
import { ScrollView } from './containers';
import { LoadingSpinner, ProgressBar, Tag } from './feedback';
import {
  OreActionButton,
  OreMaskIcon,
  normalizeRole,
  useRolePalette,
  useSafeAnimationEnabled,
  useSafeSound,
  type InputModeLike,
} from './helpers';
import { TitleBar } from './navigation';

/* ==========================================================================
 * 1. Overlay
 * ========================================================================== */

export type OverlayRole = 'neutral' | 'neutral50' | 'realms';

export interface OverlayProps {
  readonly onClick?: () => void;
  readonly innerRef?: React.Ref<HTMLDivElement>;
  readonly children?: React.ReactNode;
  readonly role?: OverlayRole;
  readonly 'data-testid'?: string;
  readonly className?: string;
  readonly style?: React.CSSProperties;
}

export function Overlay({
  onClick,
  innerRef,
  children,
  role = 'neutral',
  'data-testid': testId,
  className,
  style,
}: OverlayProps): React.ReactElement {
  return (
    <div
      ref={innerRef}
      data-testid={testId}
      onClick={onClick}
      className={[
        'ore-mc-overlay',
        role === 'neutral50' ? 'role-neutral50' : '',
        role === 'realms' ? 'role-realms' : '',
        className,
      ]
        .filter(Boolean)
        .join(' ')}
      style={style}
    >
      {children}
    </div>
  );
}

/* ==========================================================================
 * 2. Modal (with ALL 15 official subcomponents!)
 * ========================================================================== */

export interface ModalHeaderProps {
  readonly children: React.ReactNode;
  readonly onBack?: () => void;
  readonly onClose?: () => void;
  readonly hideCloseButton?: boolean;
  readonly role?: SemanticRoleOrInherit;
  readonly collectionId?: string;
}

const FILLED_MODAL_HEADER_ROLES = new Set([
  'destructive',
  'success',
  'informative',
  'primary',
]);

function isLightHexSurface(color: string): boolean {
  const m = /^#([0-9a-f]{6})$/i.exec(color.trim());
  if (!m) return false;
  const n = Number.parseInt(m[1], 16);
  const r = (n >> 16) & 255;
  const g = (n >> 8) & 255;
  const b = n & 255;
  return (0.299 * r + 0.587 * g + 0.114 * b) / 255 > 0.6;
}

function ModalHeader({
  children,
  onBack,
  onClose,
  hideCloseButton = false,
  role = 'neutral',
  collectionId = 'modalCollection',
}: ModalHeaderProps): React.ReactElement {
  const resolvedRole = normalizeRole(role, 'neutral');
  const palette = useRolePalette(resolvedRole, collectionId);
  const sameColor = palette.text.trim().toLowerCase() === palette.bg.trim().toLowerCase();
  const forceWhiteText =
    sameColor || (FILLED_MODAL_HEADER_ROLES.has(resolvedRole) && !isLightHexSurface(palette.bg));

  return (
    <TitleBar
      role={role}
      collectionId={collectionId}
      textColor={forceWhiteText ? '#ffffff' : undefined}
      left={onBack ? <TitleBar.Back onClick={onBack} /> : undefined}
      right={!hideCloseButton && onClose ? <TitleBar.Close onClick={onClose} /> : undefined}
    >
      {children}
    </TitleBar>
  );
}

function ModalText({
  children,
  center = false,
  testId,
}: {
  readonly children: React.ReactNode;
  readonly center?: boolean;
  readonly testId?: string;
}): React.ReactElement {
  return (
    <div
      data-testid={testId}
      style={{
        fontSize: '1.5rem',
        lineHeight: '2.1rem',
        color: '#ffffff',
        textAlign: center ? 'center' : 'left',
        overflowWrap: 'break-word',
      }}
    >
      {children}
    </div>
  );
}

function ModalParagraphs({
  paragraphs,
  spaceBetweenParagraphs = '1rem',
  center = false,
}: {
  readonly paragraphs: readonly React.ReactNode[];
  readonly spaceBetweenParagraphs?: string;
  readonly center?: boolean;
}): React.ReactElement {
  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: spaceBetweenParagraphs }}>
      {paragraphs.map((p, i) => (
        <ModalText key={i} center={center}>
          {p}
        </ModalText>
      ))}
    </div>
  );
}

function ModalList({ items }: { readonly items: readonly React.ReactNode[] }): React.ReactElement {
  return (
    <ul style={{ margin: 0, paddingLeft: '2rem', display: 'flex', flexDirection: 'column', gap: '0.4rem' }}>
      {items.map((item, i) => (
        <li key={i} style={{ fontSize: '1.4rem', color: '#d0d1d4' }}>
          {item}
        </li>
      ))}
    </ul>
  );
}

function ModalOrderedList({
  items,
}: {
  readonly items: readonly React.ReactNode[];
}): React.ReactElement {
  return (
    <ol style={{ margin: 0, paddingLeft: '2.2rem', display: 'flex', flexDirection: 'column', gap: '0.4rem' }}>
      {items.map((item, i) => (
        <li key={i} style={{ fontSize: '1.4rem', color: '#d0d1d4' }}>
          {item}
        </li>
      ))}
    </ol>
  );
}

function ModalContent({
  children,
  center = false,
  className,
}: {
  readonly children: React.ReactNode;
  readonly center?: boolean;
  readonly className?: string;
}): React.ReactElement {
  return (
    <ScrollView style={{ flex: 1, minHeight: 0, width: '100%' }}>
      <div
        className={['ore-mc-modal-content', className].filter(Boolean).join(' ')}
        style={{
          overflow: 'visible',
          ...(center ? { alignItems: 'center', textAlign: 'center' } : {}),
        }}
      >
        {children}
      </div>
    </ScrollView>
  );
}

function ModalButtons({
  children,
  horizontal = false,
}: {
  readonly children: React.ReactNode;
  readonly horizontal?: boolean;
}): React.ReactElement {
  return (
    <div className={['ore-mc-modal-buttons', horizontal ? 'is-horizontal' : ''].filter(Boolean).join(' ')}>
      {children}
    </div>
  );
}

function ModalProgress({
  percentage,
  label,
}: {
  readonly percentage: number;
  readonly label?: React.ReactNode;
}): React.ReactElement {
  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '0.6rem', width: '100%' }}>
      {label && (
        <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '1.3rem', color: '#d0d1d4' }}>
          <span>{label}</span>
          <span>{Math.round(percentage)}%</span>
        </div>
      )}
      <ProgressBar percentage={percentage} tall fillColor="#6cc349" />
    </div>
  );
}

function ModalInformativeProgress({
  percentage,
  statusText,
}: {
  readonly percentage: number;
  readonly statusText?: React.ReactNode;
}): React.ReactElement {
  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '0.6rem', width: '100%' }}>
      <ProgressBar percentage={percentage} tall fillColor="#8cb3ff" />
      {statusText && (
        <div style={{ fontSize: '1.3rem', color: '#d0d1d4', textAlign: 'center' }}>{statusText}</div>
      )}
    </div>
  );
}

function ModalSpinner({ label }: { readonly label?: React.ReactNode }): React.ReactElement {
  return (
    <div
      style={{
        display: 'flex',
        flexDirection: 'column',
        alignItems: 'center',
        justifyContent: 'center',
        padding: '2.4rem 1.6rem 3.2rem 1.6rem',
        gap: '1.2rem',
      }}
    >
      <LoadingSpinner sizeRem={2.6} />
      {label && <div style={{ fontSize: '1.4rem', color: '#d0d1d4', textAlign: 'center' }}>{label}</div>}
    </div>
  );
}

function ModalCheckbox({
  label,
  checked,
  onChange,
}: {
  readonly label: string;
  readonly checked: boolean;
  readonly onChange: (checked: boolean) => void;
}): React.ReactElement {
  const { play } = useSafeSound();
  return (
    <label
      style={{
        display: 'inline-flex',
        alignItems: 'center',
        gap: '0.8rem',
        cursor: 'pointer',
        fontSize: '1.4rem',
      }}
    >
      <button
        type="button"
        role="checkbox"
        aria-checked={checked}
        onClick={() => {
          play('random.click');
          onChange(!checked);
        }}
        style={{
          width: '2.4rem',
          height: '2.4rem',
          border: '0.2rem solid #1e1e1f',
          backgroundColor: checked ? '#3c8527' : '#58585a',
          display: 'inline-flex',
          alignItems: 'center',
          justifyContent: 'center',
          cursor: 'pointer',
          padding: 0,
        }}
      >
        {checked && <OreMaskIcon name="Checkmark" sizeRem={1.4} color="#ffffff" />}
      </button>
      <span>{label}</span>
    </label>
  );
}

function ModalTextField({
  label,
  value,
  placeholder,
  onChange,
}: {
  readonly label?: string;
  readonly value: string;
  readonly placeholder?: string;
  readonly onChange: (val: string) => void;
}): React.ReactElement {
  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '0.4rem', width: '100%' }}>
      {label && <label style={{ fontSize: '1.3rem', color: '#d0d1d4' }}>{label}</label>}
      <input
        type="text"
        value={value}
        placeholder={placeholder}
        onChange={(e) => onChange(e.target.value)}
        style={{
          width: '100%',
          height: '3.6rem',
          padding: '0 1rem',
          border: '0.2rem solid #1e1e1f',
          backgroundColor: '#242425',
          color: '#ffffff',
          fontFamily: '"Minecraft Seven v2", sans-serif',
          fontSize: '1.5rem',
        }}
      />
    </div>
  );
}

function ModalLink({
  children,
  onClick,
}: {
  readonly children: React.ReactNode;
  readonly onClick?: () => void;
}): React.ReactElement {
  const { play } = useSafeSound();
  return (
    <button
      type="button"
      className="ore-mc-banner-link"
      style={{ color: '#8cb3ff', display: 'inline-flex', alignItems: 'center', gap: '0.4rem' }}
      onClick={() => {
        play('random.click');
        onClick?.();
      }}
    >
      <span>{children}</span>
      <OreMaskIcon name="ExternalLink" sizeRem={1.4} color="#8cb3ff" />
    </button>
  );
}

function ModalFocusManager({
  children,
}: {
  readonly children: React.ReactNode;
  readonly defaultFocusAlias?: string;
}): React.ReactElement {
  return <>{children}</>;
}

export interface ModalProps {
  readonly children: React.ReactNode;
  readonly open?: boolean;
  readonly overlay?: boolean;
  readonly overlayRole?: OverlayRole;
  readonly onOverlayClick?: () => void;
  readonly role?: SemanticRoleOrInherit;
  readonly contained?: boolean;
  readonly dismissing?: boolean;
  readonly className?: string;
  readonly collectionId?: string;
}

function ModalBase({
  children,
  open = true,
  overlay = true,
  overlayRole = 'neutral',
  onOverlayClick,
  role = 'neutral',
  contained = false,
  dismissing = false,
  className,
  collectionId = 'modalCollection',
}: ModalProps): React.ReactElement | null {
  const palette = useRolePalette(normalizeRole(role, 'neutral'), collectionId);

  useEffect(() => {
    if (!open || contained || !onOverlayClick || typeof window === 'undefined') return;
    const onKey = (e: KeyboardEvent): void => {
      if (e.key === 'Escape') onOverlayClick();
    };
    window.addEventListener('keydown', onKey);
    return () => window.removeEventListener('keydown', onKey);
  }, [open, contained, onOverlayClick]);

  if (!open) return null;

  return (
    <div
      role="dialog"
      aria-modal={!contained}
      className={[
        'ore-mc-base ore-mc-modal-root',
        contained ? 'is-contained' : '',
        className,
      ]
        .filter(Boolean)
        .join(' ')}
      style={dismissing ? { opacity: 0.35, transition: 'opacity 220ms ease-out' } : undefined}
    >
      {overlay && <Overlay role={overlayRole} onClick={onOverlayClick} />}
      <div className="ore-mc-modal-stage">
        <div
          className="ore-mc-modal-card"
          style={{ borderColor: palette.border }}
          onClick={(e) => e.stopPropagation()}
        >
          {children}
        </div>
      </div>
    </div>
  );
}

export const Modal = Object.assign(ModalBase, {
  Header: ModalHeader,
  Text: ModalText,
  Paragraphs: ModalParagraphs,
  List: ModalList,
  OrderedList: ModalOrderedList,
  Content: ModalContent,
  Buttons: ModalButtons,
  Overlay,
  Progress: ModalProgress,
  InformativeProgress: ModalInformativeProgress,
  Spinner: ModalSpinner,
  Checkbox: ModalCheckbox,
  TextField: ModalTextField,
  Link: ModalLink,
  FocusManager: ModalFocusManager,
});

/* ==========================================================================
 * 3. SpecializedModals (6 official Bedrock modal templates)
 * ========================================================================== */

export function ErrorModal({
  title = 'Connection Error',
  errorMessage = 'Unable to connect to world. Please check your network connection and try again.',
  actionLabel = 'Retry',
  onAction,
  onDismiss,
  contained = false,
}: {
  readonly title?: string;
  readonly errorMessage?: string;
  readonly actionLabel?: string;
  readonly onAction?: () => void;
  readonly onDismiss?: () => void;
  readonly contained?: boolean;
}): React.ReactElement {
  return (
    <Modal contained={contained} onOverlayClick={onDismiss} role="destructive">
      <Modal.Header role="destructive" onClose={onDismiss}>
        {title}
      </Modal.Header>
      <Modal.Content center>
        <OreMaskIcon name="Warning" sizeRem={3.2} color="#ff8080" />
        <Modal.Text center>{errorMessage}</Modal.Text>
      </Modal.Content>
      <Modal.Buttons horizontal>
        {onAction && (
          <OreActionButton role="primary" onClick={onAction}>
            {actionLabel}
          </OreActionButton>
        )}
        <OreActionButton role="secondary" onClick={onDismiss}>
          Dismiss
        </OreActionButton>
      </Modal.Buttons>
    </Modal>
  );
}

export function ProgressSpinnerModal({
  title = 'Loading World',
  status = 'Generating terrain and loading resource packs...',
  onCancel,
  contained = false,
}: {
  readonly title?: string;
  readonly status?: string;
  readonly onCancel?: () => void;
  readonly contained?: boolean;
}): React.ReactElement {
  return (
    <Modal contained={contained}>
      <Modal.Header hideCloseButton={!onCancel} onClose={onCancel}>
        {title}
      </Modal.Header>
      <Modal.Content center>
        <Modal.Spinner label={status} />
      </Modal.Content>
      {onCancel && (
        <Modal.Buttons>
          <OreActionButton role="secondary" onClick={onCancel}>
            Cancel
          </OreActionButton>
        </Modal.Buttons>
      )}
    </Modal>
  );
}

export function ProfanityWarningModal({
  title = 'Inappropriate Text Detected',
  message = 'The world name contains text that violates Minecraft Community Standards. Please choose a different name.',
  onClose,
  contained = false,
}: {
  readonly title?: string;
  readonly message?: string;
  readonly onClose?: () => void;
  readonly contained?: boolean;
}): React.ReactElement {
  return (
    <Modal contained={contained} onOverlayClick={onClose} role="notice">
      <Modal.Header role="notice" onClose={onClose}>
        {title}
      </Modal.Header>
      <Modal.Content center>
        <OreMaskIcon name="Warning" sizeRem={3.2} color="#ffe866" />
        <Modal.Text center>{message}</Modal.Text>
      </Modal.Content>
      <Modal.Buttons>
        <OreActionButton role="primary" onClick={onClose}>
          Understood
        </OreActionButton>
      </Modal.Buttons>
    </Modal>
  );
}

export function ConfirmationRequestModal({
  title = 'Delete World?',
  description = 'Are you sure you want to permanently delete this world? This action cannot be undone.',
  acceptLabel = 'Delete',
  cancelLabel = 'Cancel',
  destructive = true,
  onAccept,
  onCancel,
  contained = false,
}: {
  readonly title?: string;
  readonly description?: string;
  readonly acceptLabel?: string;
  readonly cancelLabel?: string;
  readonly destructive?: boolean;
  readonly onAccept?: () => void;
  readonly onCancel?: () => void;
  readonly contained?: boolean;
}): React.ReactElement {
  return (
    <Modal contained={contained} onOverlayClick={onCancel}>
      <Modal.Header onClose={onCancel}>{title}</Modal.Header>
      <Modal.Content>
        <Modal.Text>{description}</Modal.Text>
      </Modal.Content>
      <Modal.Buttons horizontal>
        <OreActionButton
          role={destructive ? 'destructive' : 'primary'}
          testId="settings-confirmation-request-modal-accept-button"
          onClick={onAccept}
        >
          {acceptLabel}
        </OreActionButton>
        <OreActionButton role="secondary" onClick={onCancel}>
          {cancelLabel}
        </OreActionButton>
      </Modal.Buttons>
    </Modal>
  );
}

export function AsyncProgressModal({
  title = 'Syncing Cloud Saves',
  description = 'Uploading world backup to Xbox Cloud Storage...',
  cancellable = true,
  onCancel,
  contained = false,
}: {
  readonly title?: string;
  readonly description?: string;
  readonly cancellable?: boolean;
  readonly onCancel?: () => void;
  readonly contained?: boolean;
}): React.ReactElement {
  return (
    <Modal contained={contained}>
      <Modal.Header hideCloseButton={!cancellable} onClose={onCancel}>
        <span data-testid="async-modal-title">{title}</span>
      </Modal.Header>
      <Modal.Content center>
        <Modal.Text center testId="async-modal-description">
          {description}
        </Modal.Text>
        <Modal.Spinner />
      </Modal.Content>
      {cancellable && (
        <Modal.Buttons>
          <OreActionButton
            role="secondary"
            testId="async-modal-cancel-button"
            onClick={onCancel}
          >
            Cancel
          </OreActionButton>
        </Modal.Buttons>
      )}
    </Modal>
  );
}

export function PackDownloadProgressModal({
  title = 'Downloading Resource Pack',
  packName = 'Actions & Stuff v1.4 (18.4 MB)',
  percentage = 64,
  isImportingPack = false,
  onCancel,
  contained = false,
}: {
  readonly title?: string;
  readonly packName?: string;
  readonly percentage?: number;
  readonly isImportingPack?: boolean;
  readonly onCancel?: () => void;
  readonly contained?: boolean;
}): React.ReactElement {
  return (
    <Modal contained={contained}>
      <Modal.Header hideCloseButton={!onCancel} onClose={onCancel}>
        {isImportingPack ? 'Importing Pack' : title}
      </Modal.Header>
      <Modal.Content>
        <Modal.Text>{packName}</Modal.Text>
        <Modal.Progress
          percentage={percentage}
          label={isImportingPack ? 'Extracting pack files...' : 'Downloading...'}
        />
      </Modal.Content>
      {onCancel && (
        <Modal.Buttons>
          <OreActionButton role="secondary" onClick={onCancel}>
            Cancel Download
          </OreActionButton>
        </Modal.Buttons>
      )}
    </Modal>
  );
}

export const SpecializedModals = {
  ErrorModal,
  ProgressSpinnerModal,
  ProfanityWarningModal,
  ConfirmationRequestModal,
  AsyncProgressModal,
  PackDownloadProgressModal,
};

/* ==========================================================================
 * 4. WideAnnouncementModal (WideAnnouncementModal, .Body, .Footer)
 * ========================================================================== */

function WideAnnouncementBody({
  children,
}: {
  readonly children: React.ReactNode;
}): React.ReactElement {
  return (
    <div style={{ display: 'flex', flexDirection: 'column', flex: 1, padding: '1.6rem', gap: '1rem' }}>
      {children}
    </div>
  );
}

function WideAnnouncementFooter({
  children,
}: {
  readonly children: React.ReactNode;
}): React.ReactElement {
  return (
    <div
      style={{
        display: 'flex',
        flexDirection: 'row',
        alignItems: 'center',
        justifyContent: 'flex-end',
        gap: '0.8rem',
        padding: '1.2rem 1.6rem',
        backgroundColor: '#242425',
        borderTop: '0.2rem solid #1e1e1f',
      }}
    >
      {children}
    </div>
  );
}

export interface WideAnnouncementModalProps {
  readonly children: React.ReactNode;
  readonly bannerImageSrc?: string;
  readonly open?: boolean;
  readonly onCloseButtonClick?: () => void;
  readonly onOverlayClick?: () => void;
  readonly hideCloseButton?: boolean;
  readonly disableSpecular?: boolean;
  readonly narrow?: boolean;
  readonly contained?: boolean;
  readonly className?: string;
}

function WideAnnouncementModalBase({
  children,
  bannerImageSrc = '/hbui/assets/realms_key_art-d0a3f9fcc7bd4a97c658.png',
  open = true,
  onCloseButtonClick,
  onOverlayClick,
  hideCloseButton = false,
  disableSpecular = false,
  narrow = false,
  contained = false,
  className,
}: WideAnnouncementModalProps): React.ReactElement | null {
  if (!open) return null;

  return (
    <div
      role="dialog"
      aria-modal={!contained}
      className={['ore-mc-base ore-mc-modal-root', contained ? 'is-contained' : '', className]
        .filter(Boolean)
        .join(' ')}
      style={contained ? { minHeight: '30rem' } : undefined}
    >
      <Overlay onClick={onOverlayClick ?? onCloseButtonClick} />
      <div className="ore-mc-modal-stage">
        <div
          className={['ore-mc-widemodal-card', !disableSpecular ? 'has-specular' : '']
            .filter(Boolean)
            .join(' ')}
          style={narrow ? { width: '98%', maxWidth: '40rem' } : undefined}
          onClick={(e) => e.stopPropagation()}
        >
          {!hideCloseButton && (
            <div className="ore-mc-widemodal-close">
              <OreActionButton
                role="neutral"
                iconOnly
                title="Close announcement"
                onClick={onCloseButtonClick}
                style={{ width: '3.4rem', height: '3.4rem', minHeight: '3.4rem' }}
              >
                <OreMaskIcon name="Cross" sizeRem={1.4} color="#ffffff" />
              </OreActionButton>
            </div>
          )}
          {bannerImageSrc && (
            <div
              style={{
                width: '100%',
                height: narrow ? '11rem' : '15rem',
                overflow: 'hidden',
                borderBottom: '0.2rem solid #1e1e1f',
                position: 'relative',
              }}
            >
              <img
                src={resolveOreUrl(bannerImageSrc)}
                alt=""
                style={{ width: '100%', height: '100%', objectFit: 'cover', display: 'block' }}
              />
              <div
                style={{
                  position: 'absolute',
                  inset: 0,
                  background: 'linear-gradient(180deg, rgba(0,0,0,0) 40%, rgba(0,0,0,0.65) 100%)',
                }}
              />
            </div>
          )}
          {children}
        </div>
      </div>
    </div>
  );
}

export const WideAnnouncementModal = Object.assign(WideAnnouncementModalBase, {
  Body: WideAnnouncementBody,
  Footer: WideAnnouncementFooter,
});

/* ==========================================================================
 * 5. ModalMenu (Flat + ModalMenu.Grouped)
 * ========================================================================== */

export interface ModalMenuItem {
  readonly id: string;
  readonly label: string;
  readonly description?: string;
  readonly badge?: string;
  readonly disabled?: boolean;
}

export interface ModalMenuGroup {
  readonly id: string;
  readonly title: string;
  readonly items: readonly ModalMenuItem[];
}

export interface ModalMenuProps {
  readonly title: string;
  readonly isOpen?: boolean;
  readonly items?: readonly ModalMenuItem[];
  readonly selectedId?: string;
  readonly onClose?: () => void;
  readonly onItemSelect?: (item: ModalMenuItem) => void;
  readonly scrollbarFloating?: boolean;
  readonly contained?: boolean;
  readonly inputMode?: InputModeLike;
}

function ModalMenuOptionRow({
  item,
  selected,
  onSelect,
}: {
  readonly item: ModalMenuItem;
  readonly selected: boolean;
  readonly onSelect: () => void;
}): React.ReactElement {
  const { play } = useSafeSound();
  return (
    <button
      type="button"
      disabled={item.disabled}
      onClick={() => {
        if (item.disabled) {
          play('ui.reject');
          return;
        }
        play('random.click');
        onSelect();
      }}
      className={['ore-mc-modalmenu-item', selected ? 'is-selected' : ''].filter(Boolean).join(' ')}
    >
      <div style={{ display: 'flex', flexDirection: 'column', gap: '0.2rem', flex: 1 }}>
        <span style={{ fontSize: '1.5rem' }}>{item.label}</span>
        {item.description && (
          <span style={{ fontSize: '1.2rem', color: selected ? '#e6e8eb' : '#b1b2b5' }}>
            {item.description}
          </span>
        )}
      </div>
      {item.badge && <Tag role="primaryTint">{item.badge}</Tag>}
      {selected && <OreMaskIcon name="Checkmark" sizeRem={1.6} color="#ffffff" />}
    </button>
  );
}

function ModalMenuBase({
  title,
  isOpen = true,
  items = [],
  selectedId,
  onClose,
  onItemSelect,
  scrollbarFloating = false,
  contained = false,
  inputMode,
}: ModalMenuProps): React.ReactElement | null {
  if (!isOpen) return null;

  return (
    <Modal open={isOpen} onOverlayClick={onClose} contained={contained}>
      <Modal.Header onClose={onClose}>{title}</Modal.Header>
      <ScrollView
        floatingScrollbar={scrollbarFloating}
        inputMode={inputMode}
        style={{ maxHeight: '22rem', backgroundColor: '#313233' }}
      >
        <div style={{ display: 'flex', flexDirection: 'column', width: '100%' }}>
          {items.map((item) => (
            <ModalMenuOptionRow
              key={item.id}
              item={item}
              selected={item.id === selectedId}
              onSelect={() => onItemSelect?.(item)}
            />
          ))}
        </div>
      </ScrollView>
    </Modal>
  );
}

function ModalMenuGrouped({
  title,
  isOpen = true,
  groupedItems,
  selectedId,
  onClose,
  onItemSelect,
  scrollbarFloating = false,
  contained = false,
  inputMode,
}: Omit<ModalMenuProps, 'items'> & {
  readonly groupedItems: readonly ModalMenuGroup[];
}): React.ReactElement | null {
  if (!isOpen) return null;

  return (
    <Modal open={isOpen} onOverlayClick={onClose} contained={contained}>
      <Modal.Header onClose={onClose}>{title}</Modal.Header>
      <ScrollView
        floatingScrollbar={scrollbarFloating}
        inputMode={inputMode}
        style={{ maxHeight: '24rem', backgroundColor: '#313233' }}
      >
        <div style={{ display: 'flex', flexDirection: 'column', width: '100%' }}>
          {groupedItems.map((group) => (
            <div key={group.id} data-testid="modal-menu-group">
              <div className="ore-mc-modalmenu-group-header">{group.title}</div>
              {group.items.map((item) => (
                <ModalMenuOptionRow
                  key={item.id}
                  item={item}
                  selected={item.id === selectedId}
                  onSelect={() => onItemSelect?.(item)}
                />
              ))}
            </div>
          ))}
        </div>
      </ScrollView>
    </Modal>
  );
}

export const ModalMenu = Object.assign(ModalMenuBase, {
  Grouped: ModalMenuGrouped,
});

/* ==========================================================================
 * 6. Drawer (Exact 275ms transform & opacity slide-in, ui.drawer_open/close)
 * ========================================================================== */

export type DrawerAnchor = 'left' | 'right' | 'top' | 'bottom';

export const DrawerAnchorEnum = {
  Left: 'left',
  Right: 'right',
  Top: 'top',
  Bottom: 'bottom',
} as const;

interface DrawerSafeZoneValue {
  readonly marginTop: number;
  readonly marginRight: number;
  readonly marginBottom: number;
  readonly marginLeft: number;
}

const DrawerSafeZoneContext = createContext<DrawerSafeZoneValue>({
  marginTop: 0,
  marginRight: 0,
  marginBottom: 0,
  marginLeft: 0,
});

function DrawerSafeZoneProvider({
  marginTop = 0,
  marginRight = 0,
  marginBottom = 0,
  marginLeft = 0,
  children,
}: Partial<DrawerSafeZoneValue> & { readonly children: React.ReactNode }): React.ReactElement {
  return (
    <DrawerSafeZoneContext.Provider
      value={{ marginTop, marginRight, marginBottom, marginLeft }}
    >
      {children}
    </DrawerSafeZoneContext.Provider>
  );
}

export interface DrawerProps {
  readonly isOpen: boolean;
  readonly anchor?: DrawerAnchor;
  readonly drawerContent: React.ReactNode;
  readonly companionContent?: React.ReactNode;
  readonly overlayContent?: React.ReactNode;
  readonly role?: SemanticRoleOrInherit;
  readonly onOverlayClick?: () => void;
  readonly disableAnimation?: boolean;
  readonly disableSound?: boolean;
  readonly className?: string;
  readonly collectionId?: string;
}

function DrawerBase({
  isOpen,
  anchor = 'right',
  drawerContent,
  companionContent,
  overlayContent,
  role = 'neutral',
  onOverlayClick,
  disableAnimation = false,
  disableSound = false,
  className,
  collectionId,
}: DrawerProps): React.ReactElement {
  const { play } = useSafeSound();
  const animEnabled = useSafeAnimationEnabled();
  const palette = useRolePalette(normalizeRole(role, 'neutral'), collectionId);
  const safeZone = useContext(DrawerSafeZoneContext);
  const prevOpenRef = useRef(isOpen);

  useEffect(() => {
    if (prevOpenRef.current !== isOpen) {
      prevOpenRef.current = isOpen;
      if (!disableSound) {
        play(isOpen ? 'ui.drawer_open' : 'ui.drawer_close');
      }
    }
  }, [isOpen, disableSound, play]);

  const noAnim = disableAnimation || !animEnabled;

  return (
    <div
      className={['ore-mc-base ore-mc-drawer-root', `anchor-${anchor}`, className]
        .filter(Boolean)
        .join(' ')}
    >
      <div
        className={[
          'ore-mc-drawer-scrim',
          isOpen ? 'is-open' : '',
          noAnim ? 'no-anim' : '',
        ]
          .filter(Boolean)
          .join(' ')}
        onClick={onOverlayClick}
      >
        {overlayContent}
      </div>

      <aside
        aria-hidden={!isOpen}
        className={[
          'ore-mc-drawer-panel',
          `anchor-${anchor}`,
          isOpen ? 'is-open' : '',
          noAnim ? 'no-anim' : '',
        ]
          .filter(Boolean)
          .join(' ')}
        style={{
          backgroundColor: palette.bg,
          borderColor: palette.border,
          color: palette.text,
          paddingTop: safeZone.marginTop || undefined,
          paddingRight: safeZone.marginRight || undefined,
          paddingBottom: safeZone.marginBottom || undefined,
          paddingLeft: safeZone.marginLeft || undefined,
        }}
      >
        {drawerContent}
      </aside>

      {companionContent && (
        <div
          className={['ore-mc-drawer-companion', isOpen ? 'is-open' : '']
            .filter(Boolean)
            .join(' ')}
        >
          {companionContent}
        </div>
      )}
    </div>
  );
}

export const Drawer = Object.assign(DrawerBase, {
  Anchor: DrawerAnchorEnum,
  safeZoneProvider: DrawerSafeZoneProvider,
});

/* ==========================================================================
 * 7. Tooltip (Tooltip, TooltipProvider, TooltipZone, TooltipTrigger)
 * ========================================================================== */

interface TooltipContextValue {
  readonly activeId: string | null;
  readonly activePriority: number;
  readonly show: (id: string, priority: number) => void;
  readonly hide: (id: string) => void;
}

const TooltipContext = createContext<TooltipContextValue | null>(null);

export function TooltipProvider({
  children,
}: {
  readonly children: React.ReactNode;
}): React.ReactElement {
  const [active, setActive] = useState<{ id: string; priority: number } | null>(null);

  const value = useMemo<TooltipContextValue>(
    () => ({
      activeId: active?.id ?? null,
      activePriority: active?.priority ?? -1,
      show: (id, priority) => {
        setActive((prev) => {
          if (!prev || priority >= prev.priority) return { id, priority };
          return prev;
        });
      },
      hide: (id) => {
        setActive((prev) => (prev?.id === id ? null : prev));
      },
    }),
    [active],
  );

  return <TooltipContext.Provider value={value}>{children}</TooltipContext.Provider>;
}

export function TooltipZone({
  children,
  className,
}: {
  readonly children: React.ReactNode;
  readonly className?: string;
}): React.ReactElement {
  return (
    <div
      className={className}
      style={{ position: 'relative', display: 'inline-flex', alignItems: 'center' }}
    >
      {children}
    </div>
  );
}

export interface TooltipProps {
  readonly text: React.ReactNode;
  readonly visible?: boolean;
  readonly placement?: 'top' | 'bottom';
  readonly maxWidth?: string;
  readonly className?: string;
}

export function Tooltip({
  text,
  visible = true,
  placement = 'top',
  maxWidth = '28rem',
  className,
}: TooltipProps): React.ReactElement | null {
  if (!visible) return null;

  return (
    <div
      role="tooltip"
      className={[
        'ore-mc-base ore-mc-tooltip',
        placement === 'bottom' ? 'pos-bottom' : '',
        className,
      ]
        .filter(Boolean)
        .join(' ')}
    >
      <div className="ore-mc-tooltip-shadow" />
      <div
        className="ore-mc-tooltip-box"
        style={{ maxWidth, whiteSpace: maxWidth ? 'normal' : 'nowrap' }}
      >
        {text}
      </div>
    </div>
  );
}

export interface TooltipTriggerProps {
  readonly id?: string;
  readonly text: React.ReactNode;
  readonly priority?: number;
  readonly placement?: 'top' | 'bottom';
  readonly maxWidth?: string;
  readonly forceVisible?: boolean;
  readonly children: React.ReactNode;
}

export function TooltipTrigger({
  id = 'tooltip-default',
  text,
  priority = 1,
  placement = 'top',
  maxWidth = '26rem',
  forceVisible,
  children,
}: TooltipTriggerProps): React.ReactElement {
  const ctx = useContext(TooltipContext);
  const [localVisible, setLocalVisible] = useState(false);

  const isVisible =
    forceVisible !== undefined
      ? forceVisible
      : ctx
        ? ctx.activeId === id
        : localVisible;

  const onEnter = (): void => {
    setLocalVisible(true);
    ctx?.show(id, priority);
  };

  const onLeave = (): void => {
    setLocalVisible(false);
    ctx?.hide(id);
  };

  return (
    <span
      className="ore-mc-tooltip-anchor"
      onMouseEnter={onEnter}
      onMouseLeave={onLeave}
      onFocus={onEnter}
      onBlur={onLeave}
    >
      {children}
      <Tooltip text={text} visible={isVisible} placement={placement} maxWidth={maxWidth} />
    </span>
  );
}

/* ==========================================================================
 * 8. TexturePreloader (#preload-textures offscreen chunk warm-up)
 * ========================================================================== */

export interface TexturePreloaderProgress {
  readonly mountedCount: number;
  readonly totalCount: number;
  readonly status: 'chunk_loading' | 'loaded';
}

export interface TexturePreloaderProps {
  readonly textures: readonly string[];
  readonly chunkSize?: number;
  readonly chunkDelayMs?: number;
  readonly onProgress?: (progress: TexturePreloaderProgress) => void;
}

export function TexturePreloader({
  textures,
  chunkSize = 4,
  chunkDelayMs = 60,
  onProgress,
}: TexturePreloaderProps): React.ReactElement {
  const [mountedCount, setMountedCount] = useState<number>(() =>
    Math.min(textures.length, Math.max(1, chunkSize)),
  );
  const onProgressRef = useRef(onProgress);
  onProgressRef.current = onProgress;

  useEffect(() => {
    setMountedCount(Math.min(textures.length, Math.max(1, chunkSize)));
  }, [textures, chunkSize]);

  useEffect(() => {
    const status: TexturePreloaderProgress['status'] =
      mountedCount >= textures.length ? 'loaded' : 'chunk_loading';
    onProgressRef.current?.({
      mountedCount,
      totalCount: textures.length,
      status,
    });

    if (mountedCount >= textures.length) return;
    const timer = window.setTimeout(() => {
      setMountedCount((prev) => Math.min(textures.length, prev + Math.max(1, chunkSize)));
    }, chunkDelayMs);
    return () => window.clearTimeout(timer);
  }, [mountedCount, textures.length, chunkSize, chunkDelayMs]);

  return (
    <div id="preload-textures" className="ore-mc-preloader-hidden" aria-hidden="true">
      {textures.slice(0, mountedCount).map((tex, idx) => (
        <div
          key={`${tex}-${idx}`}
          style={{
            width: '1px',
            height: '1px',
            backgroundImage: `url("${resolveOreUrl(tex)}")`,
          }}
        />
      ))}
    </div>
  );
}
