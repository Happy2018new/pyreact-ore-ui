import React, { useEffect, useState } from 'react';
import {
  DDUI_TEMPLATE_CUSTOM_FORM,
  DDUI_TEMPLATE_MC_CUSTOM_FORM,
  DDUI_TEMPLATE_MESSAGE_BOX,
  DDUIRenderer,
  InputLegend,
  createSampleMessageBoxData,
} from '../../components/gameplay_ddui';
import {
  McInputLegend,
  McLayout,
  McPanel,
  McPanelCloseButton,
  McPanelSpacing,
  McPanelText,
  McPrimitiveButton,
  McPrimitiveImage,
  McPrimitiveInputCheckbox,
  McPrimitiveInputText,
  SolidThemeScope,
  type SolidSlotItem,
} from '../../components/solid';
import type { T2TemplateRenderContext } from '../types';
import { SolidGameplayScreenShell } from './block_actors';
import {
  L,
  NINE_SLICE_DEMO_SVG,
  createContainerInputLegend,
  createPlayerHotbarItems,
  createPlayerInventoryItems,
  resolveResponsiveFlags,
  useGameplayTemplateSound,
  useSolidHoverTooltip,
  type RichSolidSlotItem,
} from './fixtures';
import './styles.css';

/* ==================== Helper: Rich 11-Widget Custom Form Data ==================== */

function createFullCustomFormData(
  locale: string | undefined,
  styleId = 'modalForm',
  empty = false,
): Record<string, unknown> {
  if (empty) {
    return {
      minecraft: {
        custom_form_data_0: {
          style_id: styleId,
          title: L(locale, '空表单模板', 'Empty Custom Form'),
          top_close_button_visible: true,
          closeButton: { visible: true, label: L(locale, '关闭', 'Close') },
          layout: [
            {
              visible: true,
              label_visible: true,
              text: L(locale, '当前表单未配置动态控件。', 'No dynamic controls configured in layout.'),
              button_visible: false,
              divider_visible: false,
              dropdown_visible: false,
              slider_visible: false,
              toggle_visible: false,
              textfield_visible: false,
              spacer_visible: false,
              header_visible: false,
              image_visible: false,
              row_visible: false,
            },
          ],
        },
      },
    };
  }

  const baseFlags = {
    visible: true,
    button_visible: false,
    divider_visible: false,
    dropdown_visible: false,
    slider_visible: false,
    toggle_visible: false,
    textfield_visible: false,
    spacer_visible: false,
    header_visible: false,
    label_visible: false,
    image_visible: false,
    row_visible: false,
  };

  return {
    minecraft: {
      custom_form_data_0: {
        style_id: styleId,
        title: L(locale, '自定义表单演示', 'Custom Form Demo'),
        top_close_button_visible: true,
        closeButton: { visible: true, label: L(locale, '关闭', 'Close') },
        layout: [
          {
            ...baseFlags,
            header_visible: true,
            text: L(locale, '服务器快捷配置表单', 'Server Quick Config Form'),
          },
          {
            ...baseFlags,
            label_visible: true,
            text: L(
              locale,
              '此界面由官方 minecraft:custom_form 数据驱动 JSON 实时渲染。',
              'Rendered live from official minecraft:custom_form data-driven JSON.',
            ),
          },
          {
            ...baseFlags,
            divider_visible: true,
          },
          {
            ...baseFlags,
            textfield_visible: true,
            label: L(locale, '领地名称', 'Realm Name'),
            text: L(locale, '翡翠山谷主城', 'Emerald Valley Capital'),
            description: L(locale, '用于地图标记与进入提示', 'Used for map markers and entry hints'),
            disabled: false,
          },
          {
            ...baseFlags,
            toggle_visible: true,
            label: L(locale, '允许访客开启箱子', 'Allow Visitors to Open Chests'),
            toggled: true,
            description: L(locale, '开启后非成员玩家也可打开公共容器', 'Allows non-members to open public containers'),
            disabled: false,
          },
          {
            ...baseFlags,
            slider_visible: true,
            label: L(locale, '保护半径（格）', 'Protection Radius (Blocks)'),
            value: 64,
            minValue: 16,
            maxValue: 128,
            step: 8,
            fixedFormatDigits: 0,
            description: L(locale, '拖动滑块调整领地保护范围', 'Drag slider to adjust claim protection range'),
            disabled: false,
          },
          {
            ...baseFlags,
            dropdown_visible: true,
            label: L(locale, '世界难度', 'World Difficulty'),
            value: 2,
            description: L(locale, '控制敌对生物强度与饥饿消耗', 'Controls hostile mob scaling'),
            disabled: false,
            items: [
              { value: 0, label: L(locale, '和平', 'Peaceful') },
              { value: 1, label: L(locale, '简单', 'Easy') },
              { value: 2, label: L(locale, '普通', 'Normal') },
              { value: 3, label: L(locale, '困难', 'Hard') },
            ],
          },
          {
            ...baseFlags,
            divider_visible: true,
          },
          {
            ...baseFlags,
            image_visible: true,
            image_src: NINE_SLICE_DEMO_SVG,
            image_width: 0.35,
            image_clickable: true,
            image_tooltip: L(locale, '可点击 DDUI 图像控件', 'Clickable DDUI Image'),
          },
          {
            ...baseFlags,
            spacer_visible: true,
          },
          {
            ...baseFlags,
            button_visible: true,
            disabled: false,
            label: L(locale, '应用领地规则', 'Apply Claim Rules'),
            tooltip: L(locale, '触发脚本动作回调', 'Invokes script action callback'),
          },
          {
            ...baseFlags,
            row_visible: true,
            layout: [
              { visible: true, disabled: false, label: L(locale, '重置', 'Reset') },
              { visible: true, disabled: false, label: L(locale, '保存', 'Save') },
            ],
          },
        ],
      },
    },
  };
}

/* ==================== 1. React DDUI Host Screen (`gameplay.data_driven`) ==================== */

export function GameplayDataDrivenTemplate({
  ctx,
}: {
  readonly ctx: T2TemplateRenderContext;
}): React.ReactElement {
  const playSound = useGameplayTemplateSound();
  const { isGamepad, gameplayInputMode } = resolveResponsiveFlags(ctx);

  const initialScreen =
    ctx.variant === 'minecraft:message_box' ? 'minecraft:message_box' : 'minecraft:custom_form';

  const [screenId, setScreenId] = useState<'minecraft:custom_form' | 'minecraft:message_box'>(
    initialScreen,
  );
  const [customData, setCustomData] = useState<Record<string, unknown>>(() =>
    createFullCustomFormData(ctx.locale, 'modalForm', ctx.mockPreset === 'empty'),
  );
  const [msgData, setMsgData] = useState<Record<string, unknown>>(() =>
    createSampleMessageBoxData(true),
  );

  useEffect(() => {
    if (ctx.variant === 'minecraft:message_box') setScreenId('minecraft:message_box');
    else if (ctx.variant === 'minecraft:custom_form') setScreenId('minecraft:custom_form');
  }, [ctx.variant]);

  return (
    <div className="gp-stage gp-stage--dark">
      <div className="gp-ddui-viewport">
        <div style={{ width: '100%', maxWidth: '42rem', margin: '0 auto' }}>
          <DDUIRenderer
            document={
              screenId === 'minecraft:custom_form'
                ? DDUI_TEMPLATE_CUSTOM_FORM
                : DDUI_TEMPLATE_MESSAGE_BOX
            }
            data={screenId === 'minecraft:custom_form' ? customData : msgData}
            inputMode={gameplayInputMode}
            onDataChange={(next) => {
              if (screenId === 'minecraft:custom_form') setCustomData(next);
              else setMsgData(next);
            }}
            onAction={() => {
              playSound('random.click');
            }}
          />
        </div>
      </div>

      {isGamepad && (
        <InputLegend
          inputMode={gameplayInputMode}
          hints={[
            { id: 'select', label: L(ctx.locale, '确认', 'Select'), gamepadButton: 'XboxButtonA' },
            { id: 'close', label: L(ctx.locale, '关闭', 'Close'), gamepadButton: 'XboxButtonB' },
          ]}
        />
      )}
    </div>
  );
}

/* ==================== 2. DDUI Template: minecraft:custom_form (`gameplay.ddui.custom_form`) ==================== */

export function GameplayDduiCustomFormTemplate({
  ctx,
}: {
  readonly ctx: T2TemplateRenderContext;
}): React.ReactElement {
  const playSound = useGameplayTemplateSound();
  const { gameplayInputMode } = resolveResponsiveFlags(ctx);
  const [styleId] = useState<'modalForm' | 'dark' | 'chest' | 'workbench'>('modalForm');
  const [data, setData] = useState<Record<string, unknown>>(() =>
    createFullCustomFormData(ctx.locale, 'modalForm', ctx.mockPreset === 'empty'),
  );
  const [, setStatus] = useState('');

  useEffect(() => {
    setData(createFullCustomFormData(ctx.locale, styleId, ctx.mockPreset === 'empty'));
  }, [ctx.locale, ctx.mockPreset, styleId]);

  return (
    <div className="gp-stage gp-stage--dark">
      <div className="gp-ddui-viewport">
        <div style={{ width: '100%', maxWidth: '46rem' }}>
          <DDUIRenderer
            document={DDUI_TEMPLATE_CUSTOM_FORM}
            data={data}
            inputMode={gameplayInputMode}
            onDataChange={(next) => {
              setData(next);
              setStatus(L(ctx.locale, '已更新表单绑定值', 'Updated form datastore'));
            }}
            onAction={(path, kind) => {
              playSound('random.click');
              setStatus(`${kind}: ${path}`);
            }}
          />
        </div>
      </div>
    </div>
  );
}

/* ==================== 3. DDUI Template: minecraft:message_box (`gameplay.ddui.message_box`) ==================== */

export function GameplayDduiMessageBoxTemplate({
  ctx,
}: {
  readonly ctx: T2TemplateRenderContext;
}): React.ReactElement {
  const playSound = useGameplayTemplateSound();
  const { gameplayInputMode } = resolveResponsiveFlags(ctx);
  const [horizontal, setHorizontal] = useState(ctx.variant !== 'vertical');
  const [threeButtons, setThreeButtons] = useState(ctx.variant === 'three_buttons');
  const [, setStatus] = useState('');

  useEffect(() => {
    if (ctx.variant === 'vertical') setHorizontal(false);
    else if (ctx.variant === 'horizontal') setHorizontal(true);
    else if (ctx.variant === 'three_buttons') setThreeButtons(true);
  }, [ctx.variant]);

  const data = React.useMemo<Record<string, unknown>>(() => {
    const base = createSampleMessageBoxData(horizontal);
    const mc = base.minecraft as Record<string, Record<string, unknown>>;
    const box = mc.message_box_data_0;
    return {
      minecraft: {
        message_box_data_0: {
          ...box,
          title: L(ctx.locale, '确认传送至末地', 'Confirm Action'),
          body: L(
            ctx.locale,
            '§e确定要传送至 §d末路之地 §e吗？\n§7请确认你已携带足够的末影珍珠、不死图腾与烟花火箭。\n§a点击下方任意按钮将触发对应 closeAction 回调。',
            '§eAre you sure you want to teleport to §dThe End§e?\n§7Make sure you brought enough Ender Pearls, Totems and Fireworks.\n§aClicking any button dispatches its closeAction callback.',
          ),
          is_vertical: !horizontal,
          is_horizontal: horizontal,
          button1: { label: L(ctx.locale, '立即传送', 'Teleport'), tooltip: L(ctx.locale, '进入末地维度', 'Enter The End') },
          button2: { label: L(ctx.locale, '取消', 'Cancel'), tooltip: L(ctx.locale, '留在原地', 'Stay here') },
          button3: {
            visible: threeButtons,
            label: L(ctx.locale, '查看详情', 'Details'),
            tooltip: L(ctx.locale, '展开第三操作按钮', 'Optional 3rd button'),
          },
        },
      },
    };
  }, [horizontal, threeButtons, ctx.locale]);

  return (
    <div className="gp-stage gp-stage--end">
      <div className="gp-ddui-viewport">
        <div style={{ width: '100%', maxWidth: '44rem' }}>
          <DDUIRenderer
            key={`${horizontal}-${threeButtons}`}
            document={DDUI_TEMPLATE_MESSAGE_BOX}
            data={data}
            inputMode={gameplayInputMode}
            onAction={(path, kind) => {
              playSound('random.click');
              setStatus(`${kind} → ${path}`);
            }}
          />
        </div>
      </div>
    </div>
  );
}

/* ==================== 4. Next-Gen SolidJS DDUI Host (`gameplay_solid.new_data_driven`) ==================== */

export function GameplaySolidNewDataDrivenTemplate({
  ctx,
}: {
  readonly ctx: T2TemplateRenderContext;
}): React.ReactElement {
  const playSound = useGameplayTemplateSound();
  const { isTouch, isGamepad, isNarrow, isPocket } = resolveResponsiveFlags(ctx);
  const [renderMode] = useState<'solid_elements' | 'ddui_ast'>('solid_elements');
  const [cb1, setCb1] = useState(true);
  const [cb2, setCb2] = useState(false);
  const [fieldText, setFieldText] = useState('');
  const [, setStatus] = useState('');

  const legend = createContainerInputLegend(ctx.locale);

  return (
    <div className="gp-stage gp-stage--dark">
      <div className="gp-solid-viewport">
        {renderMode === 'solid_elements' ? (
          <SolidThemeScope pocket={isPocket} largerTouchAreas={isTouch} className="gp-solid-scope">
            <McLayout
              contained
              isNarrowScreen={isNarrow}
              hasLargeSlots={isTouch}
              className="gp-solid-layout"
            >
              <McPanel colorMode="modalForm" style={{ minWidth: '30rem' }}>
                <McPanelText text={L(ctx.locale, '数据驱动界面示例', 'Data Driven UI Sample')} />
                <McPanelSpacing />
                <McPanelCloseButton
                  onClose={() => {
                    playSound('random.click');
                    setStatus(L(ctx.locale, '已关闭 SolidJS DDUI 宿主面板', 'Closed Solid DDUI Host'));
                  }}
                />
                <McPanelText text={L(ctx.locale, '复选框 1', 'Checkbox 1')} />
                <McPrimitiveInputCheckbox
                  checked={cb1}
                  onChange={(v) => {
                    playSound('random.click');
                    setCb1(v);
                    setStatus(`Checkbox 1 = ${String(v)}`);
                  }}
                />
                <McPanelSpacing />
                <McPanelText text={L(ctx.locale, '复选框 2', 'Checkbox 2')} />
                <McPrimitiveInputCheckbox
                  checked={cb2}
                  onChange={(v) => {
                    playSound('random.click');
                    setCb2(v);
                    setStatus(`Checkbox 2 = ${String(v)}`);
                  }}
                />
                <McPanelSpacing />
                <McPanelText text={L(ctx.locale, '文本输入框', 'Text field')} />
                <McPrimitiveInputText
                  value={fieldText}
                  placeholder={L(ctx.locale, '输入文本', 'Enter text')}
                  maxlength={32}
                  onInput={(v) => {
                    setFieldText(v);
                    setStatus(`Text (${v.length}/32): ${v}`);
                  }}
                />
                <McPanelSpacing />
                <McPrimitiveButton
                  text={L(ctx.locale, '提交 Solid DDUI 数据', 'Submit Solid DDUI')}
                  onClick={() => {
                    playSound('random.click');
                    setStatus(`Submitted: cb1=${cb1}, cb2=${cb2}, text="${fieldText}"`);
                  }}
                />
              </McPanel>
            </McLayout>
          </SolidThemeScope>
        ) : (
          <div style={{ width: '100%', maxWidth: '40rem' }}>
            <DDUIRenderer
              document={DDUI_TEMPLATE_MC_CUSTOM_FORM}
              inputMode={ctx.inputMode}
              onAction={(path, kind) => {
                playSound('random.click');
                setStatus(`${kind}: ${path}`);
              }}
            />
          </div>
        )}
      </div>

      {isGamepad && (
        <div className="gp-solid-legend-bar">
          <SolidThemeScope>
            <McInputLegend contained visible entries={legend} />
          </SolidThemeScope>
        </div>
      )}
    </div>
  );
}

/* ==================== 5. Next-Gen DDUI Template: minecraft:mc_custom_form (`gameplay_solid.ddui.mc_custom_form`) ==================== */

export function GameplaySolidDduiMcCustomFormTemplate({
  ctx,
}: {
  readonly ctx: T2TemplateRenderContext;
}): React.ReactElement {
  const playSound = useGameplayTemplateSound();
  const { gameplayInputMode } = resolveResponsiveFlags(ctx);
  const [, setStatus] = useState('');

  return (
    <div className="gp-stage gp-stage--dark">
      <div className="gp-ddui-viewport">
        <div style={{ width: '100%', maxWidth: '42rem' }}>
          <DDUIRenderer
            document={DDUI_TEMPLATE_MC_CUSTOM_FORM}
            inputMode={gameplayInputMode}
            onAction={(path, kind) => {
              playSound('random.click');
              setStatus(`${kind}: ${path}`);
            }}
            onClose={() => {
              playSound('random.click');
              setStatus(L(ctx.locale, '关闭 minecraft:mc_custom_form', 'Closed minecraft:mc_custom_form'));
            }}
          />
        </div>
      </div>
    </div>
  );
}

/* ==================== 6. SolidJS Primitive Components Demo (`gameplay_solid.demo_data_driven` — Exact `Xe` AST) ==================== */

export function GameplaySolidDemoDataDrivenTemplate({
  ctx,
}: {
  readonly ctx: T2TemplateRenderContext;
}): React.ReactElement {
  const playSound = useGameplayTemplateSound();
  const isEmpty = ctx.mockPreset === 'empty';
  const [inventoryItems] = useState<RichSolidSlotItem[]>(() =>
    createPlayerInventoryItems(ctx.locale, isEmpty),
  );
  const [hotbarItems] = useState<RichSolidSlotItem[]>(() =>
    createPlayerHotbarItems(ctx.locale, isEmpty),
  );
  const hover = useSolidHoverTooltip(inventoryItems, hotbarItems);

  const [cbDefault, setCbDefault] = useState(false);
  const [cbChecked, setCbChecked] = useState(true);
  const [recipeBookFiltering, setRecipeBookFiltering] = useState(false);
  const [playClicks, setPlayClicks] = useState(0);
  const [status, setStatus] = useState('');

  const handleSlotClick = (_idx: number, item: SolidSlotItem): void => {
    playSound('random.click');
    if (item.name) setStatus(item.name);
  };

  return (
    <SolidGameplayScreenShell
      ctx={ctx}
      stageTheme="dark"
      statusText={
        status ||
        `recipeBookModel.filtering=${String(recipeBookFiltering)} | Play clicks: ${playClicks}`
      }
      inventoryItems={inventoryItems}
      hotbarItems={hotbarItems}
      hoveredItem={hover.hovered.item}
      hoveredAnchor={hover.hovered.anchorEl}
      onStageMouseMove={hover.handleStageMouseMove}
      onStageMouseLeave={hover.clearHover}
      onInventorySlotClick={handleSlotClick}
      onHotbarSlotClick={handleSlotClick}
    >
      {/* Exact `Xe` AST from Bedrock 1.26.71 gameplay-solid-984d3ed77c6bade192ca.js */}
      <McPanel colorMode="dark" style={{ minWidth: '34rem' }}>
        <McPanelText text="Primitive components" />
        <McPanelSpacing />
        <McPanelCloseButton onClose={() => playSound('random.click')} />

        <div className="gp-demo-panel-scroll">
          <div style={{ display: 'flex', flexWrap: 'wrap', gap: '1.6rem', alignItems: 'flex-start' }}>
            <div style={{ display: 'flex', flexDirection: 'column', gap: '0.4rem' }}>
              <McPanelText text="Checkbox" />
              <McPrimitiveInputCheckbox
                checked={cbDefault}
                onChange={(v) => {
                  playSound('random.click');
                  setCbDefault(v);
                }}
              />
              <McPanelText text="Checked" />
              <McPrimitiveInputCheckbox
                checked={cbChecked}
                onChange={(v) => {
                  playSound('random.click');
                  setCbChecked(v);
                }}
              />
              <McPanelText text="Disabled" />
              <McPrimitiveInputCheckbox disabled />
              <McPanelText text="Checked and disabled" />
              <McPrimitiveInputCheckbox checked disabled />
              <McPanelText text="Bound to the recipe book filter" />
              <McPrimitiveInputCheckbox
                checked={recipeBookFiltering}
                onChange={(v) => {
                  playSound('random.click');
                  setRecipeBookFiltering(v);
                  setStatus(`{{recipeBookModel.filtering}} = ${String(v)}`);
                }}
              />
            </div>

            <div style={{ display: 'flex', flexDirection: 'column', gap: '0.6rem' }}>
              <div style={{ display: 'flex', gap: '0.6rem', alignItems: 'center' }}>
                <McPrimitiveButton
                  text="Play"
                  onClick={() => {
                    playSound('random.click');
                    setPlayClicks((c) => c + 1);
                    setStatus(`Clicked "Play" (${playClicks + 1})`);
                  }}
                />
                <McPrimitiveButton text="No Play" disabled />
              </div>

              <McPanelSpacing />
              <McPanelText text="Images" />
              <McPanelSpacing />

              <div style={{ display: 'flex', gap: '1.6rem', alignItems: 'flex-end' }}>
                <div style={{ display: 'flex', flexDirection: 'column', gap: '0.4rem' }}>
                  <McPanelText text="Unsliced" />
                  <McPrimitiveImage
                    src={NINE_SLICE_DEMO_SVG}
                    style={{ width: '5rem', height: '5rem' }}
                  />
                </div>
                <div style={{ display: 'flex', flexDirection: 'column', gap: '0.4rem' }}>
                  <McPanelText text="Slice 4, scale 2" />
                  <McPrimitiveImage
                    src={NINE_SLICE_DEMO_SVG}
                    slice="4"
                    scale={2}
                    style={{ width: '5rem', height: '5rem' }}
                  />
                </div>
              </div>
            </div>
          </div>
        </div>
      </McPanel>
    </SolidGameplayScreenShell>
  );
}
