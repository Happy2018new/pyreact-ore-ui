import React, {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useMemo,
  useRef,
  useState,
} from 'react';
import { ORE_TRANSITION_PRESETS, useOptionalAnimation } from './animations';
import { createFacet, type Facet } from './facet';

/**
 * Exact Bedrock 1.26.71 InputMethod enum (index.js `Zo`).
 */
export enum InputMethod {
  Gamepad = 0,
  Touch = 1,
  Mouse = 2,
  Keyboard = 3,
  GamepadAndMouse = 4,
}

export const INPUT_METHOD_LABELS: Readonly<Record<InputMethod, string>> = {
  [InputMethod.Gamepad]: 'Gamepad',
  [InputMethod.Touch]: 'Touch',
  [InputMethod.Mouse]: 'Mouse',
  [InputMethod.Keyboard]: 'Keyboard',
  [InputMethod.GamepadAndMouse]: 'Gamepad + Mouse',
};

export type FocusDirection = 'up' | 'down' | 'left' | 'right';

export interface FocusNodeDescriptor {
  readonly id: string;
  readonly element: HTMLElement | null;
  readonly group?: string;
  readonly row?: number;
  readonly col?: number;
  readonly disabled?: boolean;
  readonly onActivate?: () => void;
}

export interface FocusShortcutDescriptor {
  readonly id: string;
  readonly key: string;
  readonly scopeNodeId?: string;
  readonly handler: () => void;
}

export interface FocusRect {
  readonly left: number;
  readonly top: number;
  readonly width: number;
  readonly height: number;
  readonly visible: boolean;
}

export interface InputFlags {
  readonly lastInputMethod: InputMethod;
  readonly pointerInputMethod: InputMethod;
  readonly focusInputMethod: InputMethod;
  readonly isPointerInputMouse: boolean;
  readonly isPointerInputTouch: boolean;
  readonly isFocusInputGamepad: boolean;
  readonly isFocusInputKeyboard: boolean;
  readonly isFocusInputAvailable: boolean;
  readonly isLastInputMouse: boolean;
  readonly isLastInputTouch: boolean;
  readonly isLastInputGamepad: boolean;
  readonly isLastInputKeyboard: boolean;
  readonly isLastInputGamepadAndMouse: boolean;
  readonly isLastInputPointer: boolean;
  readonly isLastInputFocus: boolean;
}

export function deriveInputFlags(lastInputMethod: InputMethod): InputFlags {
  const isLastInputMouse = lastInputMethod === InputMethod.Mouse;
  const isLastInputTouch = lastInputMethod === InputMethod.Touch;
  const isLastInputGamepad = lastInputMethod === InputMethod.Gamepad;
  const isLastInputKeyboard = lastInputMethod === InputMethod.Keyboard;
  const isLastInputGamepadAndMouse = lastInputMethod === InputMethod.GamepadAndMouse;

  const isPointerInputMouse = isLastInputMouse || isLastInputGamepadAndMouse;
  const isPointerInputTouch = isLastInputTouch;
  const isFocusInputGamepad = isLastInputGamepad || isLastInputGamepadAndMouse;
  const isFocusInputKeyboard = isLastInputKeyboard;
  const isFocusInputAvailable = isFocusInputGamepad || isFocusInputKeyboard;
  const isLastInputPointer = isLastInputMouse || isLastInputTouch;
  const isLastInputFocus = isFocusInputAvailable;

  return {
    lastInputMethod,
    pointerInputMethod: isPointerInputTouch ? InputMethod.Touch : InputMethod.Mouse,
    focusInputMethod: isFocusInputGamepad ? InputMethod.Gamepad : InputMethod.Keyboard,
    isPointerInputMouse,
    isPointerInputTouch,
    isFocusInputGamepad,
    isFocusInputKeyboard,
    isFocusInputAvailable,
    isLastInputMouse,
    isLastInputTouch,
    isLastInputGamepad,
    isLastInputKeyboard,
    isLastInputGamepadAndMouse,
    isLastInputPointer,
    isLastInputFocus,
  };
}

function getNodeCenter(rect: DOMRect): { cx: number; cy: number } {
  return {
    cx: rect.left + rect.width / 2,
    cy: rect.top + rect.height / 2,
  };
}

/**
 * 2D Spatial focus neighbor search matching Bedrock's `core:focus:navigate`.
 * First checks explicit `(row, col)` grid coordinates if both nodes are in the same group,
 * otherwise computes weighted Euclidean distance within the directional cone.
 */
function findSpatialNeighbor(
  current: FocusNodeDescriptor,
  candidates: readonly FocusNodeDescriptor[],
  direction: FocusDirection,
): FocusNodeDescriptor | null {
  const activeCandidates = candidates.filter(
    (c) => c.id !== current.id && !c.disabled && c.element !== null,
  );
  if (activeCandidates.length === 0) return null;

  // 1. Exact grid coordinate neighbor match when rows/cols are provided in the same group
  if (current.row !== undefined && current.col !== undefined) {
    const dRow = direction === 'up' ? -1 : direction === 'down' ? 1 : 0;
    const dCol = direction === 'left' ? -1 : direction === 'right' ? 1 : 0;
    const targetRow = current.row + dRow;
    const targetCol = current.col + dCol;
    const exact = activeCandidates.find(
      (c) => c.group === current.group && c.row === targetRow && c.col === targetCol,
    );
    if (exact) return exact;
  }

  // 2. Geometric 2D spatial nearest-neighbor fallback
  if (!current.element) return activeCandidates[0] ?? null;
  const curRect = current.element.getBoundingClientRect();
  const { cx, cy } = getNodeCenter(curRect);

  let best: FocusNodeDescriptor | null = null;
  let bestScore = Number.POSITIVE_INFINITY;

  for (const cand of activeCandidates) {
    if (!cand.element) continue;
    const rect = cand.element.getBoundingClientRect();
    if (rect.width === 0 && rect.height === 0) continue;
    const { cx: tx, cy: ty } = getNodeCenter(rect);
    const dx = tx - cx;
    const dy = ty - cy;

    let primary = 0;
    let secondary = 0;
    if (direction === 'right') {
      if (dx <= 1) continue;
      primary = dx;
      secondary = Math.abs(dy);
    } else if (direction === 'left') {
      if (dx >= -1) continue;
      primary = -dx;
      secondary = Math.abs(dy);
    } else if (direction === 'down') {
      if (dy <= 1) continue;
      primary = dy;
      secondary = Math.abs(dx);
    } else {
      if (dy >= -1) continue;
      primary = -dy;
      secondary = Math.abs(dx);
    }

    const score = primary + secondary * 2.5;
    if (score < bestScore) {
      bestScore = score;
      best = cand;
    }
  }

  return best;
}

export interface InputContextValue extends InputFlags {
  readonly inputMethod: InputMethod;
  readonly inputMethodFacet: Facet<InputMethod>;
  readonly setInputMethod: (method: InputMethod) => void;
  readonly focusedNodeId: string | null;
  readonly focusedRect: FocusRect;
  readonly applyNodes: (nodes: readonly FocusNodeDescriptor[]) => void;
  readonly removeNodes: (ids: readonly string[]) => void;
  readonly applyShortcuts: (shortcuts: readonly FocusShortcutDescriptor[]) => void;
  readonly removeShortcuts: (ids: readonly string[]) => void;
  readonly requestFocus: (nodeId: string) => void;
  readonly resetFocus: () => void;
  readonly navigate: (direction: FocusDirection) => string | null;
  readonly activateFocused: () => boolean;
  readonly listNodes: () => readonly FocusNodeDescriptor[];
}

const EMPTY_RECT: FocusRect = { left: 0, top: 0, width: 0, height: 0, visible: false };

const InputContext = createContext<InputContextValue | null>(null);

export interface InputProviderProps {
  inputMethod?: InputMethod;
  onInputMethodChange?: (method: InputMethod) => void;
  enableGlobalKeyboardNav?: boolean;
  children: React.ReactNode;
}

export function InputProvider({
  inputMethod: controlledMethod,
  onInputMethodChange,
  enableGlobalKeyboardNav = true,
  children,
}: InputProviderProps): React.ReactElement {
  const [internalMethod, setInternalMethod] = useState<InputMethod>(
    controlledMethod ?? InputMethod.Mouse,
  );
  const inputMethod = controlledMethod ?? internalMethod;

  const nodesRef = useRef<Map<string, FocusNodeDescriptor>>(new Map());
  const shortcutsRef = useRef<Map<string, FocusShortcutDescriptor>>(new Map());
  const [focusedNodeId, setFocusedNodeId] = useState<string | null>(null);
  const [focusedRect, setFocusedRect] = useState<FocusRect>(EMPTY_RECT);

  const inputMethodFacet = useMemo(
    () => createFacet<InputMethod>({ initialValue: inputMethod }),
    [],
  );

  useEffect(() => {
    inputMethodFacet.set(inputMethod);
  }, [inputMethodFacet, inputMethod]);

  const setInputMethod = useCallback(
    (method: InputMethod) => {
      if (controlledMethod === undefined) {
        setInternalMethod(method);
      }
      onInputMethodChange?.(method);
    },
    [controlledMethod, onInputMethodChange],
  );

  const measureFocusedRect = useCallback((nodeId: string | null): void => {
    if (!nodeId) {
      setFocusedRect(EMPTY_RECT);
      return;
    }
    const node = nodesRef.current.get(nodeId);
    if (!node || !node.element || !node.element.isConnected) {
      setFocusedRect(EMPTY_RECT);
      return;
    }
    const r = node.element.getBoundingClientRect();
    setFocusedRect((prev) => {
      if (
        prev.visible &&
        Math.abs(prev.left - r.left) < 0.5 &&
        Math.abs(prev.top - r.top) < 0.5 &&
        Math.abs(prev.width - r.width) < 0.5 &&
        Math.abs(prev.height - r.height) < 0.5
      ) {
        return prev;
      }
      return {
        left: Math.round(r.left),
        top: Math.round(r.top),
        width: Math.round(r.width),
        height: Math.round(r.height),
        visible: r.width > 0 && r.height > 0,
      };
    });
  }, []);

  const applyNodes = useCallback((nodes: readonly FocusNodeDescriptor[]) => {
    for (const n of nodes) {
      nodesRef.current.set(n.id, n);
    }
  }, []);

  const removeNodes = useCallback((ids: readonly string[]) => {
    let removedFocused = false;
    for (const id of ids) {
      nodesRef.current.delete(id);
      setFocusedNodeId((cur) => {
        if (cur === id) {
          removedFocused = true;
          return null;
        }
        return cur;
      });
    }
    if (removedFocused) {
      setFocusedRect(EMPTY_RECT);
    }
  }, []);

  const applyShortcuts = useCallback((shortcuts: readonly FocusShortcutDescriptor[]) => {
    for (const s of shortcuts) {
      shortcutsRef.current.set(s.id, s);
    }
  }, []);

  const removeShortcuts = useCallback((ids: readonly string[]) => {
    for (const id of ids) {
      shortcutsRef.current.delete(id);
    }
  }, []);

  const requestFocus = useCallback(
    (nodeId: string) => {
      const node = nodesRef.current.get(nodeId);
      if (!node || node.disabled) return;
      setFocusedNodeId(nodeId);
      measureFocusedRect(nodeId);
    },
    [measureFocusedRect],
  );

  const resetFocus = useCallback(() => {
    setFocusedNodeId(null);
    setFocusedRect(EMPTY_RECT);
  }, []);

  const navigate = useCallback(
    (direction: FocusDirection): string | null => {
      const all = Array.from(nodesRef.current.values()).filter(
        (n) => !n.disabled && n.element && n.element.isConnected,
      );
      if (all.length === 0) return null;

      const current = focusedNodeId ? nodesRef.current.get(focusedNodeId) : undefined;
      if (!current || !current.element || !current.element.isConnected) {
        const first = all[0];
        setFocusedNodeId(first.id);
        measureFocusedRect(first.id);
        return first.id;
      }

      const next = findSpatialNeighbor(current, all, direction);
      if (!next) return current.id;
      setFocusedNodeId(next.id);
      measureFocusedRect(next.id);
      return next.id;
    },
    [focusedNodeId, measureFocusedRect],
  );

  const activateFocused = useCallback((): boolean => {
    if (!focusedNodeId) return false;
    const node = nodesRef.current.get(focusedNodeId);
    if (!node || node.disabled) return false;
    if (node.onActivate) {
      node.onActivate();
      return true;
    }
    if (node.element) {
      node.element.click();
      return true;
    }
    return false;
  }, [focusedNodeId]);

  const listNodes = useCallback(
    (): readonly FocusNodeDescriptor[] => Array.from(nodesRef.current.values()),
    [],
  );

  // Track focused element rect on scroll / resize / RAF while a node is focused
  useEffect(() => {
    if (!focusedNodeId) {
      setFocusedRect(EMPTY_RECT);
      return;
    }
    measureFocusedRect(focusedNodeId);
    const onUpdate = (): void => measureFocusedRect(focusedNodeId);
    window.addEventListener('resize', onUpdate);
    window.addEventListener('scroll', onUpdate, true);
    const interval = window.setInterval(onUpdate, 120);
    return () => {
      window.removeEventListener('resize', onUpdate);
      window.removeEventListener('scroll', onUpdate, true);
      window.clearInterval(interval);
    };
  }, [focusedNodeId, measureFocusedRect]);

  // Global keyboard spatial navigation + shortcut dispatch
  useEffect(() => {
    if (!enableGlobalKeyboardNav || typeof window === 'undefined') return;
    const onKeyDown = (e: KeyboardEvent): void => {
      const target = e.target as HTMLElement | null;
      const isTextInput =
        target !== null &&
        (target.tagName === 'INPUT' ||
          target.tagName === 'TEXTAREA' ||
          target.tagName === 'SELECT' ||
          target.isContentEditable);
      if (isTextInput) return;

      for (const sc of shortcutsRef.current.values()) {
        if (sc.key.toLowerCase() === e.key.toLowerCase()) {
          if (!sc.scopeNodeId || sc.scopeNodeId === focusedNodeId) {
            e.preventDefault();
            sc.handler();
            return;
          }
        }
      }

      if (nodesRef.current.size === 0) return;

      const dirMap: Record<string, FocusDirection | undefined> = {
        ArrowUp: 'up',
        ArrowDown: 'down',
        ArrowLeft: 'left',
        ArrowRight: 'right',
      };
      const dir = dirMap[e.key];
      if (dir) {
        e.preventDefault();
        navigate(dir);
      } else if (e.key === 'Enter' || e.key === ' ') {
        if (focusedNodeId && activateFocused()) {
          e.preventDefault();
        }
      } else if (e.key === 'Escape' && focusedNodeId) {
        resetFocus();
      }
    };
    window.addEventListener('keydown', onKeyDown);
    return () => window.removeEventListener('keydown', onKeyDown);
  }, [enableGlobalKeyboardNav, focusedNodeId, navigate, activateFocused, resetFocus]);

  const flags = useMemo(() => deriveInputFlags(inputMethod), [inputMethod]);

  const value = useMemo<InputContextValue>(
    () => ({
      ...flags,
      inputMethod,
      inputMethodFacet,
      setInputMethod,
      focusedNodeId,
      focusedRect,
      applyNodes,
      removeNodes,
      applyShortcuts,
      removeShortcuts,
      requestFocus,
      resetFocus,
      navigate,
      activateFocused,
      listNodes,
    }),
    [
      flags,
      inputMethod,
      inputMethodFacet,
      setInputMethod,
      focusedNodeId,
      focusedRect,
      applyNodes,
      removeNodes,
      applyShortcuts,
      removeShortcuts,
      requestFocus,
      resetFocus,
      navigate,
      activateFocused,
      listNodes,
    ],
  );

  return React.createElement(InputContext.Provider, { value }, children);
}

export function useInput(): InputContextValue {
  const ctx = useContext(InputContext);
  if (!ctx) {
    throw new Error('useInput must be used within an <InputProvider> or <OreUIProvider>');
  }
  return ctx;
}

export interface UseFocusNodeOptions {
  readonly id: string;
  readonly group?: string;
  readonly row?: number;
  readonly col?: number;
  readonly disabled?: boolean;
  readonly onActivate?: () => void;
}

/**
 * Registers a DOM element with Bedrock's 2D spatial focus grid (`core:focus:applyNodes`).
 */
export function useFocusNode<T extends HTMLElement = HTMLButtonElement>(
  options: UseFocusNodeOptions,
): {
  readonly ref: React.RefObject<T>;
  readonly isFocused: boolean;
  readonly focus: () => void;
} {
  const { applyNodes, removeNodes, focusedNodeId, requestFocus } = useInput();
  const ref = useRef<T>(null);
  const activateRef = useRef(options.onActivate);
  activateRef.current = options.onActivate;

  useEffect(() => {
    applyNodes([
      {
        id: options.id,
        element: ref.current,
        group: options.group,
        row: options.row,
        col: options.col,
        disabled: options.disabled,
        onActivate: () => activateRef.current?.(),
      },
    ]);
    return () => {
      removeNodes([options.id]);
    };
  }, [applyNodes, removeNodes, options.id, options.group, options.row, options.col, options.disabled]);

  const focus = useCallback(() => {
    requestFocus(options.id);
  }, [requestFocus, options.id]);

  return {
    ref,
    isFocused: focusedNodeId === options.id,
    focus,
  };
}

export interface FloatingFocusOverlayProps {
  /** Force visibility even in Mouse mode (useful for Inspector demonstrations) */
  readonly forceVisible?: boolean;
  readonly outsetPx?: number;
}

/**
 * Exact 80ms FloatingFocusIndicator overlay matching Bedrock 1.26.71
 * `gameplay-solid.js` (`gs`: `left/top/width/height 80ms ease-in-out`, `z-index: 999`).
 */
export function FloatingFocusOverlay({
  forceVisible = false,
  outsetPx = 3,
}: FloatingFocusOverlayProps): React.ReactElement | null {
  const { focusedRect, isFocusInputAvailable } = useInput();
  const anim = useOptionalAnimation();
  const animationsEnabled = anim ? anim.screenAnimationEnabled : true;

  const visible = focusedRect.visible && (forceVisible || isFocusInputAvailable);
  if (!visible) return null;

  return React.createElement('div', {
    'data-ore-floating-focus': 'true',
    style: {
      position: 'fixed',
      left: focusedRect.left - outsetPx,
      top: focusedRect.top - outsetPx,
      width: focusedRect.width + outsetPx * 2,
      height: focusedRect.height + outsetPx * 2,
      pointerEvents: 'none',
      zIndex: 999,
      boxSizing: 'border-box',
      border: '2px solid #ffffff',
      boxShadow: '0 0 0 2px #1e1e1f, inset 0 0 0 1px rgba(255,255,255,0.65)',
      transition: animationsEnabled ? ORE_TRANSITION_PRESETS.floatingFocus : 'none',
    },
  });
}
