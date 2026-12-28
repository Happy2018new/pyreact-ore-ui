import React, { useEffect, useState } from 'react';
import { useAnimation } from '../core/animations';
import { useDisplay } from '../core/display';
import { InputMethod, useInput } from '../core/input';
import { useLocale } from '../core/locale';
import { useOreTheme } from '../core/theme';

const INPUT_METHOD_ZH: Record<InputMethod, string> = {
  [InputMethod.Gamepad]: '手柄',
  [InputMethod.Touch]: '触屏 (移动/Pocket)',
  [InputMethod.Mouse]: '鼠标 (PC)',
  [InputMethod.Keyboard]: '键盘',
  [InputMethod.GamepadAndMouse]: '手柄 + 鼠标',
};

interface InventorySummaryPayload {
  readonly assets?: Record<string, unknown>;
  readonly elements_t1?: Record<string, unknown>;
  readonly screens_t2?: Record<string, unknown>;
}

function useInventorySummary(): InventorySummaryPayload | null {
  const [summary, setSummary] = useState<InventorySummaryPayload | null>(null);
  useEffect(() => {
    let cancelled = false;
    fetch('/api/inventory/summary')
      .then((res) => (res.ok ? res.json() : null))
      .then((data: InventorySummaryPayload | null) => {
        if (!cancelled && data) setSummary(data);
      })
      .catch(() => undefined);
    return () => {
      cancelled = true;
    };
  }, []);
  return summary;
}

export function T1GallerySlot(): React.ReactElement {
  const summary = useInventorySummary();
  const { guiScale, cssVars } = useDisplay();
  const { locale, keyCount } = useLocale();
  const { inputMethod } = useInput();
  const { screenAnimationEnabled } = useAnimation();
  const { activeCollectionId, loadedLayers } = useOreTheme();

  const totalT1 =
    typeof summary?.elements_t1?.total_t1_elements === 'number'
      ? summary.elements_t1.total_t1_elements
      : 272;

  return (
    <div className="wb-inspector-body">
      <div className="wb-section">
        <div className="wb-section-title">
          <span>T1 基础组件交互展台 — 步骤 5 正在并行构建中</span>
          <span className="wb-pill">目标：全部 {totalT1} 项 T1 基础组件</span>
        </div>
        <p className="wb-muted" style={{ marginTop: 0 }}>
          独立离线 Ore UI 核心框架（<code>OreUIProvider</code>）已就绪运行。当前 5 路并行子代理正在按国际版
          1.26.71 源码逐像素实现全部 272 项 T1 组件（涵盖菜单 Menus 106 项、局内 React 36 项、DDUI 34 项、局内
          SolidJS 容器 42 项、编辑器 Editor 54 项）。构建合并完成后，此页签将切换为可交互的 T1 全量组件展台，并支持与「官方原版渲染」进行 0 容差逐像素对比。
        </p>

        <div style={{ display: 'flex', flexWrap: 'wrap', gap: 8 }}>
          <span className="wb-pill">缩放：{guiScale}x (1rem={cssVars.baseFontSizePx}px)</span>
          <span className="wb-pill">语言：{locale}（已加载 {keyCount.toLocaleString()} 条词条）</span>
          <span className="wb-pill">输入设备：{INPUT_METHOD_ZH[inputMethod]}</span>
          <span className="wb-pill">动画：{screenAnimationEnabled ? '开启' : '关闭'}</span>
          <span className="wb-pill">语义令牌集：{activeCollectionId}</span>
          <span className="wb-pill">已加载样式层：{loadedLayers.join(' + ')}</span>
        </div>
      </div>

      {summary?.elements_t1 && (
        <div className="wb-section">
          <div className="wb-section-title">
            <span>步骤 2 已盘点 T1 组件统计摘要（/api/inventory/summary）</span>
          </div>
          <div className="wb-code-box">{JSON.stringify(summary.elements_t1, null, 2)}</div>
        </div>
      )}
    </div>
  );
}

export function T2TemplatesSlot({
  selectedRoute,
  selectedEntry,
}: {
  readonly selectedRoute: string;
  readonly selectedEntry: string;
}): React.ReactElement {
  const summary = useInventorySummary();
  const { guiScale, cssVars } = useDisplay();
  const { locale, keyCount } = useLocale();

  const totalT2 =
    typeof summary?.screens_t2?.total_t2_entries === 'number'
      ? summary.screens_t2.total_t2_entries
      : 216;

  return (
    <div className="wb-inspector-body">
      <div className="wb-section">
        <div className="wb-section-title">
          <span>T2 全量界面模板展台 — 步骤 6 接入位</span>
          <span className="wb-pill">目标：全部 {totalT2} 项 T2 实装界面与浮层</span>
        </div>
        <p className="wb-muted" style={{ marginTop: 0 }}>
          当前选中路由：<strong className="wb-mono">{selectedEntry}</strong> →{' '}
          <strong className="wb-mono" style={{ color: '#a0e081' }}>
            {selectedRoute}
          </strong>
          。步骤 6 将基于我们独立实现的 T1 组件库与 <code>OreUIProvider</code>，把国际版 1.26.71 全部
          216 项已实装界面无差别写成可复用模板并挂载至此展台。如需立刻查看原版游戏界面效果，请切换到顶部的「官方原版渲染 (基准真值)」标签页。
        </p>

        <div style={{ display: 'flex', flexWrap: 'wrap', gap: 8 }}>
          <span className="wb-pill">缩放：{guiScale}x (1rem={cssVars.baseFontSizePx}px)</span>
          <span className="wb-pill">语言：{locale}（已加载 {keyCount.toLocaleString()} 条词条）</span>
        </div>
      </div>

      {summary?.screens_t2 && (
        <div className="wb-section">
          <div className="wb-section-title">
            <span>步骤 3 已盘点 T2 界面统计摘要（/api/inventory/summary）</span>
          </div>
          <div className="wb-code-box">{JSON.stringify(summary.screens_t2, null, 2)}</div>
        </div>
      )}
    </div>
  );
}
