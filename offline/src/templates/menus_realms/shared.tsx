/* ==========================================================================
 * Bedrock 1.26.71 Ore UI — Shared Realms Screen Shell & Helper Components
 * Reuses Step 5 T1 library + `.menus .realms` semantic collection + useSound()
 * ========================================================================== */

import React from 'react';
import { useSound } from '../../core/sound';
import {
  Button,
  Icon,
  MenusInputModeProvider,
  SemanticTokenProvider,
  Spacing,
  Typography,
} from '../../components/menus_core';
import { EmptyStateMessage } from '../../components/menus_containers';
import type { T2TemplateRenderContext } from '../types';
import { REALMS_ASSETS } from './mock_data';
import './styles.css';

export interface RealmsTemplateProps {
  readonly ctx: T2TemplateRenderContext;
}

export function useRealmsSound(): {
  readonly click: () => void;
  readonly reject: () => void;
  readonly alert: () => void;
  readonly drawerOpen: () => void;
  readonly drawerClose: () => void;
  readonly hardcore: () => void;
} {
  let playFn: ((id: string) => void) | undefined;
  try {
    const sound = useSound();
    playFn = (id: string) => {
      sound.play(id);
    };
  } catch {
    playFn = undefined;
  }
  return {
    click: () => playFn?.('random.click'),
    reject: () => playFn?.('ui.reject'),
    alert: () => playFn?.('note.bass'),
    drawerOpen: () => playFn?.('ui.drawer_open'),
    drawerClose: () => playFn?.('ui.drawer_close'),
    hardcore: () => playFn?.('ui.hardcore_enable'),
  };
}

export function isEffectiveNarrow(ctx: T2TemplateRenderContext): boolean {
  return ctx.narrow || ctx.mockPreset === 'narrow';
}

export interface RealmsScreenShellProps {
  readonly ctx: T2TemplateRenderContext;
  readonly className?: string;
  readonly children: React.ReactNode;
}

/**
 * Wraps every Realms T2 screen in `MenusInputModeProvider` + `SemanticTokenProvider`
 * using Bedrock 1.26.71's verified `realms` purple token collection.
 */
export function RealmsScreenShell({
  ctx,
  className,
  children,
}: RealmsScreenShellProps): React.ReactElement {
  return (
    <MenusInputModeProvider
      inputMode={ctx.inputMode}
      style={{ width: '100%', height: '100%', display: 'flex', flexDirection: 'column', minHeight: 0 }}
    >
      <SemanticTokenProvider
        collection="realms"
        className={['ore-realms-root', className].filter(Boolean).join(' ')}
      >
        <div className="ore-realms-fill" data-realms-preset={ctx.mockPreset ?? 'default'}>
          {children}
        </div>
      </SemanticTokenProvider>
    </MenusInputModeProvider>
  );
}

export function RealmsErrorPanel({
  title = '无法连接到 Minecraft Realms 服务',
  description = '当前离线模拟处于错误态（error preset）。请检查网络连接或稍后重试连接领域服务器。',
  onRetry,
  onBack,
}: {
  readonly title?: string;
  readonly description?: string;
  readonly onRetry?: () => void;
  readonly onBack?: () => void;
}): React.ReactElement {
  const sfx = useRealmsSound();
  return (
    <div className="ore-realms-page-pad" style={{ justifyContent: 'center', flex: 1 }}>
      <EmptyStateMessage
        title={title}
        text={description}
        imgSrc={REALMS_ASSETS.noInternetArt}
        collectionId="realms"
        buttons={[
          ...(onRetry
            ? [
                {
                  label: '重试连接',
                  role: 'primary' as const,
                  onClick: () => {
                    sfx.click();
                    onRetry();
                  },
                },
              ]
            : []),
          ...(onBack
            ? [
                {
                  label: '返回上一页',
                  role: 'secondary' as const,
                  onClick: () => {
                    sfx.click();
                    onBack();
                  },
                },
              ]
            : []),
        ]}
      />
    </div>
  );
}

export function RealmsBrandBadge({
  tier = 'plus',
  label,
}: {
  readonly tier?: 'core' | 'plus' | 'pro' | 'preview' | 'hardcore';
  readonly label?: string;
}): React.ReactElement {
  const defaultLabel =
    tier === 'plus'
      ? 'Realms Plus · 10人'
      : tier === 'pro'
        ? 'Realms Pro'
        : tier === 'preview'
          ? 'Preview 测试服'
          : tier === 'hardcore'
            ? '极限模式领域'
            : 'Realms Core · 2人';

  const cls =
    tier === 'plus'
      ? 'ore-realms-brand-chip ore-realms-brand-chip--plus'
      : tier === 'preview'
        ? 'ore-realms-brand-chip ore-realms-brand-chip--preview'
        : tier === 'hardcore'
          ? 'ore-realms-brand-chip ore-realms-brand-chip--hardcore'
          : 'ore-realms-brand-chip';

  return (
    <span className={cls}>
      <Icon
        name={tier === 'hardcore' ? 'HardcoreHeart' : 'RealmsSwirl'}
        width="1.6rem"
        height="1.6rem"
        color="#ffffff"
      />
      <span>{label ?? defaultLabel}</span>
    </span>
  );
}

export function RealmsInlineToast({
  message,
  onDismiss,
}: {
  readonly message: string | null;
  readonly onDismiss: () => void;
}): React.ReactElement | null {
  if (!message) return null;
  return (
    <div
      style={{
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'space-between',
        gap: '1rem',
        padding: '0.8rem 1.2rem',
        backgroundColor: '#1b1736',
        border: '0.2rem solid #7345e5',
        color: '#ffffff',
      }}
    >
      <div style={{ display: 'flex', alignItems: 'center', gap: '0.8rem' }}>
        <Icon name="Checkmark" color="#a0e081" width="1.6rem" height="1.6rem" />
        <Typography type="bodySmall">{message}</Typography>
      </div>
      <Button variant="secondary" onClick={onDismiss}>
        知道了
      </Button>
    </div>
  );
}

export function RealmsActionRow({
  children,
}: {
  readonly children: React.ReactNode;
}): React.ReactElement {
  return (
    <>
      <Spacing size={2} />
      <div className="ore-realms-row-wrap">{children}</div>
    </>
  );
}
