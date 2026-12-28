import React, {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useMemo,
  useRef,
  useState,
} from 'react';

/**
 * Sentinel representing an uninitialized / unavailable Facet value
 * (matches @react-facet/core NO_VALUE).
 */
export const NO_VALUE: unique symbol = Symbol('ORE_NO_VALUE');
export type NoValue = typeof NO_VALUE;
export type Option<T> = T | NoValue;

export type Listener<T> = (value: T) => void;
export type Unsubscribe = () => void;
export type Cleanup = () => void;
export type StartSubscription<T> = (update: (value: Option<T>) => void) => Cleanup | void;
export type EqualityCheck<T> = (prev: T, next: T) => boolean;

export function isNoValue<T>(value: Option<T>): value is NoValue {
  return value === NO_VALUE;
}

export function hasValue<T>(value: Option<T>): value is T {
  return value !== NO_VALUE;
}

export function strictEqualityCheck<T>(prev: T, next: T): boolean {
  return Object.is(prev, next);
}

export function shallowArrayEqualityCheck<T extends readonly unknown[]>(prev: T, next: T): boolean {
  if (prev === next) return true;
  if (prev.length !== next.length) return false;
  for (let i = 0; i < prev.length; i++) {
    if (!Object.is(prev[i], next[i])) return false;
  }
  return true;
}

export function shallowObjectEqualityCheck<T extends Record<string, unknown>>(
  prev: T,
  next: T,
): boolean {
  if (prev === next) return true;
  const prevKeys = Object.keys(prev);
  const nextKeys = Object.keys(next);
  if (prevKeys.length !== nextKeys.length) return false;
  for (let i = 0; i < prevKeys.length; i++) {
    const k = prevKeys[i];
    if (!Object.prototype.hasOwnProperty.call(next, k) || !Object.is(prev[k], next[k])) {
      return false;
    }
  }
  return true;
}

/**
 * Deep structural equality matching Bedrock 1.26.71 index.js `tm`:
 * explicitly skips Cohtml binder metadata key `"__Type"`.
 */
export function deepEqualSkippingCohtmlType(a: unknown, b: unknown): boolean {
  if (a === b) return true;
  if (typeof a !== 'object' || typeof b !== 'object' || a === null || b === null) {
    return Object.is(a, b);
  }
  if (Array.isArray(a)) {
    if (!Array.isArray(b) || a.length !== b.length) return false;
    for (let i = 0; i < a.length; i++) {
      if (!deepEqualSkippingCohtmlType(a[i], b[i])) return false;
    }
    return true;
  }
  if (Array.isArray(b)) return false;

  const objA = a as Record<string, unknown>;
  const objB = b as Record<string, unknown>;
  const keysA = Object.keys(objA);
  const keysB = Object.keys(objB);
  if (keysA.length !== keysB.length) return false;
  for (let i = 0; i < keysA.length; i++) {
    const key = keysA[i];
    if (key === '__Type') continue;
    if (
      !Object.prototype.hasOwnProperty.call(objB, key) ||
      !deepEqualSkippingCohtmlType(objA[key], objB[key])
    ) {
      return false;
    }
  }
  return true;
}

export function defaultEqualityCheck<T>(prev: T, next: T): boolean {
  if (typeof prev !== 'object' || prev === null || typeof next !== 'object' || next === null) {
    return Object.is(prev, next);
  }
  return false;
}

const FACET_BRAND = Symbol('ORE_FACET');

export interface Facet<T> {
  readonly [FACET_BRAND]: true;
  get(): Option<T>;
  observe(listener: Listener<T>): Unsubscribe;
  hasListeners(): boolean;
}

export interface WritableFacet<T> extends Facet<T> {
  set(value: Option<T>): void;
  setWithCallback(updater: (prev: Option<T>) => Option<T>): void;
}

export interface CreateFacetOptions<T> {
  initialValue?: Option<T>;
  startSubscription?: StartSubscription<T>;
  equalityCheck?: EqualityCheck<T>;
}

export function isFacet<T = unknown>(candidate: unknown): candidate is Facet<T> {
  return (
    typeof candidate === 'object' &&
    candidate !== null &&
    FACET_BRAND in candidate &&
    (candidate as Record<symbol, unknown>)[FACET_BRAND] === true
  );
}

/**
 * Creates a reactive observable Facet<T> matching @react-facet/core semantics
 * with lazy startSubscription lifecycle when listeners attach/detach.
 */
export function createFacet<T>(options: CreateFacetOptions<T> = {}): WritableFacet<T> {
  const {
    initialValue = NO_VALUE,
    startSubscription,
    equalityCheck = defaultEqualityCheck,
  } = options;

  let currentValue: Option<T> = initialValue;
  const listeners = new Set<Listener<T>>();
  let stopSubscription: Cleanup | undefined;
  let subscribed = false;

  const set = (next: Option<T>): void => {
    if (next === NO_VALUE) {
      currentValue = NO_VALUE;
      return;
    }
    if (currentValue !== NO_VALUE && equalityCheck(currentValue, next)) {
      return;
    }
    currentValue = next;
    for (const listener of Array.from(listeners)) {
      if (listeners.has(listener)) {
        listener(next);
      }
    }
  };

  const setWithCallback = (updater: (prev: Option<T>) => Option<T>): void => {
    set(updater(currentValue));
  };

  const ensureSubscribed = (): void => {
    if (!subscribed && startSubscription) {
      subscribed = true;
      const cleanup = startSubscription(set);
      if (typeof cleanup === 'function') {
        stopSubscription = cleanup;
      }
    }
  };

  const maybeUnsubscribe = (): void => {
    if (listeners.size === 0 && subscribed) {
      subscribed = false;
      const fn = stopSubscription;
      stopSubscription = undefined;
      if (fn) fn();
    }
  };

  const observe = (listener: Listener<T>): Unsubscribe => {
    listeners.add(listener);
    ensureSubscribed();
    if (currentValue !== NO_VALUE) {
      listener(currentValue);
    }
    return () => {
      listeners.delete(listener);
      maybeUnsubscribe();
    };
  };

  return {
    [FACET_BRAND]: true,
    get: () => currentValue,
    observe,
    hasListeners: () => listeners.size > 0,
    set,
    setWithCallback,
  };
}

export function createReadOnlyFacet<T>(value: T): Facet<T> {
  return createFacet<T>({ initialValue: value, equalityCheck: strictEqualityCheck });
}

export type ExtractFacetValues<T extends readonly Facet<unknown>[]> = {
  [K in keyof T]: T[K] extends Facet<infer V> ? V : never;
};

/**
 * Derives a read-only Facet from one or more source Facets.
 * Only emits once all source Facets have values (not NO_VALUE).
 */
export function mapFacet<TResult, TSources extends readonly Facet<unknown>[]>(
  selector: (...values: ExtractFacetValues<TSources>) => Option<TResult>,
  sources: TSources,
  equalityCheck: EqualityCheck<TResult> = defaultEqualityCheck,
): Facet<TResult> {
  return createFacet<TResult>({
    equalityCheck,
    startSubscription: (update) => {
      const latest: Option<unknown>[] = sources.map((f) => f.get());

      const emitIfReady = (): void => {
        for (let i = 0; i < latest.length; i++) {
          if (latest[i] === NO_VALUE) return;
        }
        update(selector(...(latest as unknown as ExtractFacetValues<TSources>)));
      };

      const unsubs = sources.map((source, idx) =>
        source.observe((val) => {
          latest[idx] = val;
          emitIfReady();
        }),
      );

      emitIfReady();

      return () => {
        for (const unsub of unsubs) unsub();
      };
    },
  });
}

/**
 * Combines multiple Facets into a single tuple Facet.
 */
export function combineFacets<TSources extends readonly Facet<unknown>[]>(
  ...sources: TSources
): Facet<ExtractFacetValues<TSources>> {
  return mapFacet(
    (...values) => values,
    sources,
    shallowArrayEqualityCheck as EqualityCheck<ExtractFacetValues<TSources>>,
  );
}

/* =========================== React Hooks =========================== */

export function useFacetState<T>(
  initialValue: Option<T> | (() => Option<T>),
  equalityCheck: EqualityCheck<T> = defaultEqualityCheck,
): readonly [Facet<T>, (value: Option<T> | ((prev: Option<T>) => Option<T>)) => void] {
  const facetRef = useRef<WritableFacet<T> | null>(null);
  if (facetRef.current === null) {
    const resolved =
      typeof initialValue === 'function'
        ? (initialValue as () => Option<T>)()
        : initialValue;
    facetRef.current = createFacet<T>({ initialValue: resolved, equalityCheck });
  }

  const setter = useCallback((next: Option<T> | ((prev: Option<T>) => Option<T>)) => {
    const f = facetRef.current;
    if (!f) return;
    if (typeof next === 'function') {
      f.setWithCallback(next as (prev: Option<T>) => Option<T>);
    } else {
      f.set(next);
    }
  }, []);

  return [facetRef.current, setter] as const;
}

export function useFacetWrap<T>(
  value: T | Facet<T>,
  equalityCheck: EqualityCheck<T> = defaultEqualityCheck,
): Facet<T> {
  const internalRef = useRef<WritableFacet<T> | null>(null);
  if (isFacet<T>(value)) {
    return value;
  }
  if (internalRef.current === null) {
    internalRef.current = createFacet<T>({ initialValue: value, equalityCheck });
  }
  useEffect(() => {
    if (!isFacet(value)) {
      internalRef.current?.set(value);
    }
  }, [value]);
  return internalRef.current;
}

export function useFacetUnwrap<T>(facet: Facet<T>): Option<T>;
export function useFacetUnwrap<T>(facet: Facet<T>, fallback: T): T;
export function useFacetUnwrap<T>(facet: Facet<T>, fallback?: T): T | Option<T> {
  const [state, setState] = useState<Option<T>>(() => facet.get());

  useEffect(() => {
    setState(facet.get());
    return facet.observe((val) => {
      setState(() => val);
    });
  }, [facet]);

  if (state === NO_VALUE && fallback !== undefined) {
    return fallback;
  }
  return state;
}

export function useFacetMap<TResult, TSources extends readonly Facet<unknown>[]>(
  selector: (...values: ExtractFacetValues<TSources>) => Option<TResult>,
  deps: React.DependencyList,
  sources: TSources,
  equalityCheck: EqualityCheck<TResult> = defaultEqualityCheck,
): Facet<TResult> {
  const selectorRef = useRef(selector);
  selectorRef.current = selector;

  // eslint-disable-next-line react-hooks/exhaustive-deps
  return useMemo(
    () =>
      mapFacet<TResult, TSources>(
        (...values) => selectorRef.current(...values),
        sources,
        equalityCheck,
      ),
    // Depend on both caller deps and individual source references
    // eslint-disable-next-line react-hooks/exhaustive-deps
    [...deps, ...sources, equalityCheck],
  );
}

export function useFacetMemo<TResult, TSources extends readonly Facet<unknown>[]>(
  factory: (...values: ExtractFacetValues<TSources>) => Option<TResult>,
  deps: React.DependencyList,
  sources: TSources,
  equalityCheck: EqualityCheck<TResult> = strictEqualityCheck,
): Facet<TResult> {
  return useFacetMap(factory, deps, sources, equalityCheck);
}

export function useFacetEffect<TSources extends readonly Facet<unknown>[]>(
  effect: (...values: ExtractFacetValues<TSources>) => Cleanup | void,
  deps: React.DependencyList,
  sources: TSources,
): void {
  const effectRef = useRef(effect);
  effectRef.current = effect;

  useEffect(() => {
    const latest: Option<unknown>[] = sources.map((s) => s.get());
    let cleanup: Cleanup | void;

    const trigger = (): void => {
      for (let i = 0; i < latest.length; i++) {
        if (latest[i] === NO_VALUE) return;
      }
      if (typeof cleanup === 'function') {
        cleanup();
      }
      cleanup = effectRef.current(...(latest as unknown as ExtractFacetValues<TSources>));
    };

    const unsubs = sources.map((source, idx) =>
      source.observe((val) => {
        latest[idx] = val;
        trigger();
      }),
    );

    trigger();

    return () => {
      for (const unsub of unsubs) unsub();
      if (typeof cleanup === 'function') {
        cleanup();
      }
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [...deps, ...sources]);
}

export function useFacetCallback<
  TArgs extends readonly unknown[],
  TResult,
  TSources extends readonly Facet<unknown>[],
>(
  callback: (...values: ExtractFacetValues<TSources>) => (...args: TArgs) => TResult,
  deps: React.DependencyList,
  sources: TSources,
): (...args: TArgs) => TResult | NoValue {
  const callbackRef = useRef(callback);
  callbackRef.current = callback;

  return useCallback(
    (...args: TArgs): TResult | NoValue => {
      const current = sources.map((s) => s.get());
      for (let i = 0; i < current.length; i++) {
        if (current[i] === NO_VALUE) return NO_VALUE;
      }
      return callbackRef.current(...(current as unknown as ExtractFacetValues<TSources>))(...args);
    },
    // eslint-disable-next-line react-hooks/exhaustive-deps
    [...deps, ...sources],
  );
}

/* =========================== Facet Registry =========================== */

export class FacetRegistry {
  private readonly facets = new Map<string, WritableFacet<unknown>>();
  private readonly registryListeners = new Set<() => void>();

  public register<T>(name: string, initialValue: Option<T> = NO_VALUE): WritableFacet<T> {
    const existing = this.facets.get(name);
    if (existing) {
      if (initialValue !== NO_VALUE) {
        existing.set(initialValue);
      }
      return existing as WritableFacet<T>;
    }
    const facet = createFacet<T>({
      initialValue,
      equalityCheck: deepEqualSkippingCohtmlType,
    });
    this.facets.set(name, facet as WritableFacet<unknown>);
    this.notifyRegistry();
    return facet;
  }

  public get<T = unknown>(name: string): Facet<T> {
    const existing = this.facets.get(name);
    if (existing) return existing as Facet<T>;
    return this.register<T>(name, NO_VALUE);
  }

  public getOptional<T = unknown>(name: string): Facet<T> | undefined {
    return this.facets.get(name) as Facet<T> | undefined;
  }

  public set<T>(name: string, value: T): void {
    const facet = this.register<T>(name, NO_VALUE);
    facet.set(value);
  }

  public update<T extends Record<string, unknown>>(name: string, patch: Partial<T>): void {
    const facet = this.register<T>(name, NO_VALUE);
    const prev = facet.get();
    if (prev !== NO_VALUE && typeof prev === 'object' && prev !== null) {
      facet.set({ ...prev, ...patch });
    } else {
      facet.set(patch as T);
    }
  }

  public has(name: string): boolean {
    return this.facets.has(name);
  }

  public listNames(): string[] {
    return Array.from(this.facets.keys()).sort();
  }

  public snapshot(): Record<string, unknown> {
    const out: Record<string, unknown> = {};
    for (const [key, facet] of this.facets.entries()) {
      const val = facet.get();
      out[key] = val === NO_VALUE ? null : val;
    }
    return out;
  }

  public subscribeRegistry(listener: () => void): Unsubscribe {
    this.registryListeners.add(listener);
    return () => {
      this.registryListeners.delete(listener);
    };
  }

  private notifyRegistry(): void {
    for (const listener of Array.from(this.registryListeners)) {
      listener();
    }
  }
}

const FacetRegistryContext = createContext<FacetRegistry | null>(null);

export interface FacetProviderProps {
  registry?: FacetRegistry;
  initialFacets?: Record<string, unknown>;
  children: React.ReactNode;
}

export function FacetProvider({
  registry: externalRegistry,
  initialFacets,
  children,
}: FacetProviderProps): React.ReactElement {
  const registry = useMemo(() => {
    const reg = externalRegistry ?? new FacetRegistry();
    if (initialFacets) {
      for (const [k, v] of Object.entries(initialFacets)) {
        reg.register(k, v);
      }
    }
    return reg;
  }, [externalRegistry, initialFacets]);

  return React.createElement(FacetRegistryContext.Provider, { value: registry }, children);
}

export function useFacetRegistry(): FacetRegistry {
  const ctx = useContext(FacetRegistryContext);
  if (!ctx) {
    throw new Error('useFacetRegistry must be used within a <FacetProvider> or <OreUIProvider>');
  }
  return ctx;
}

export function useFacet<T = unknown>(name: string): Facet<T> {
  const registry = useFacetRegistry();
  return useMemo(() => registry.get<T>(name), [registry, name]);
}

export function useOptionalFacet<T = unknown>(name: string): Facet<T> | undefined {
  const registry = useFacetRegistry();
  return useMemo(() => registry.getOptional<T>(name), [registry, name]);
}
