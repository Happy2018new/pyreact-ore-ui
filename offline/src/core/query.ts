import React, { createContext, useContext, useEffect, useMemo, useState } from 'react';
import {
  createFacet,
  deepEqualSkippingCohtmlType,
  NO_VALUE,
  type Facet,
  type Option,
  type Unsubscribe,
  type WritableFacet,
} from './facet';

/**
 * Verified catalog of all 103 Bedrock 1.26.71 modern parameterized Queries
 * extracted from docs/inventory/screens_t2.json (cpp_router_and_facet_registries.modern_queries_103).
 */
export const KNOWN_QUERIES = {
  editor: [
    'editor.minimap.markersQuery',
    'editor.contentBadge.settingsQuery',
    'editor.contentBadge.visibleBadgesQuery',
    'editor.projectInfo.playerQuery',
    'editor.annotations.eraseSelectionQuery',
    'editor.projectInfo.systemQuery',
    'editor.sessionStateQuery',
  ],
  core_and_generic: [
    'parties.partyEligibilityQuery',
    'ScreenLayoutQuery',
    'ScreenReaderQuery',
    'OreUIBuildInfoQuery',
    'OreUIDeviceStorageInformationQuery',
    'PrepareRedeemQuery',
    'FlightingToggleQuery',
    'OreUILocalWorldQuery',
  ],
  vanilla_menus_social_realms_ddui: [
    'vanilla.menus.storageContentDependencyQuery',
    'vanilla.menus.settingsTextQuery',
    'vanilla.menus.layoutQuery',
    'vanilla.worldPlayersListQuery',
    'vanilla.menus.localWorldListQuery',
    'vanilla.menus.clientUpdatesSupportQuery',
    'vanilla.menus.storageContentQuery',
    'vanilla.menus.realms.realmsEntitlementQuery',
    'vanilla.receivedGiftQuery',
    'vanilla.menus.playerCountsQuery',
    'vanilla.currentParty.membersQuery',
    'vanilla.giftingFriends.membersQuery',
    'vanilla.menus.realms.inviteLinksQuery',
    'vanilla.menus.settingsQuery',
    'vanilla.social.invitesQuery',
    'vanilla.partyChat.totalMessagesQuery',
    'vanilla.partyChat.unreadMessagesQuery',
    'vanilla.menus.oldWorldsQuery',
    'vanilla.giftingFriends.recipientErrorQuery',
    'vanilla.menus.imageBackgroundColorQuery',
    'vanilla.menus.xboxLiveUserQuery',
    'vanilla.menus.settingsBannerQuery',
    'vanilla.partyChat.messageByOrderQuery',
    'vanilla.partyChat.firstMessageOrderQuery',
    'vanilla.partyChat.lastMessageOrderQuery',
    'vanilla.menus.settingsNumberQuery',
    'vanilla.partyChat.memberQuery',
    'vanilla.menus.settingsGroupQuery',
    'vanilla.menus.settingsGroupInfoQuery',
    'vanilla.menus.worldStorageInfoQuery',
    'vanilla.menus.buildInfoQuery',
    'vanilla.menus.settingsOptionQuery',
    'vanilla.CoreDataDrivenUIDefinitionQuery',
    'vanilla.menus.settingsActionQuery',
    'vanilla.currentParty.destinationQuery',
    'vanilla.giftingFriends.purchaseConfirmationQuery',
    'vanilla.CoreDataDrivenUIStyleVersionQuery',
    'vanilla.menus.mainMenuScreenQuery',
    'vanilla.menus.settingsBooleanQuery',
    'vanilla.menus.settingsUiDebugQuery',
    'vanilla.menus.settingsStringQuery',
    'vanilla.menus.marketplaceOfferInstallStateQuery',
    'vanilla.menus.licenseQuery',
    'vanilla.playerProfileQuery',
    'vanilla.partyChat.messagesFromRangeQuery',
    'vanilla.partyChat.composedMessageQuery',
    'vanilla.menus.imageQuery',
    'vanilla.menus.offerPriceQuery',
    'vanilla.menus.localWorldQuery',
    'vanilla.partyChat.enabledQuery',
    'vanilla.menus.fabQuery',
    'vanilla.currentParty.dataQuery',
    'vanilla.menus.redeemResultQuery',
    'vanilla.menus.activeSubscriptionQuery',
    'vanilla.menus.entitlementServicesQuery',
    'vanilla.menus.realms.realmsAvailableEntitlementQuery',
    'vanilla.menus.realms.realmsBackupDownloadQuery',
    'vanillaRealmsPlayerListQuery',
    'vanilla.menus.realmsPurchase.realmsPurchaseQuery',
    'vanillaRealmsRolesAndPermissionsQuery',
    'vanilla.menus.realms.realmsSavesQuery',
    'realmsServerSettingsQuery',
    'vanillaRealmsWorldUploadQuery',
  ],
  vanilla_gameplay: [
    'vanillaGameplayCustomSplitQuery',
    'vanillaGameplayContainerTooltipQuery',
    'vanillaGameplayBundleTooltipQuery',
    'vanillaGameplayPlayerDeathInfoQuery',
    'vanillaGameplayImmediateRespawnQuery',
    'vanillaGameplayLocalPlayerWeatherLightningQuery',
    'vanillaGameplayContainerSizeQuery',
    'vanillaGameplayIsLocalPlayerAliveQuery',
    'vanillaGameplayBedtimeQuery',
    'vanillaGameplayContainerNameQuery',
    'vanillaGameplayContainerColorModeQuery',
    'vanillaGameplayActiveLevelHardcoreModeQuery',
    'vanillaGameplayContainerInputLegendQuery',
    'vanillaGameplayContainerInteractionStateQuery',
    'vanillaGameplayRecipeBookSearchStringQuery',
    'vanillaGameplayBundleContentQuery',
    'vanillaGameplaySelectedBundleItemQuery',
    'vanillaGameplayRecipeBookFilteringQuery',
    'vanillaGameplayRecipeBookQuery',
    'vanillaGameplayRecipeBookSelectedTabQuery',
    'vanillaGameplayRecipeBookTabsQuery',
    'vanillaGameplayAnvilQuery',
    'vanillaGameplayTradeOverviewQuery',
    'vanillaGameplayTradeTierQuery',
    'vanillaGameplayTradeOfferQuery',
  ],
} as const;

export const ALL_KNOWN_QUERY_NAMES: readonly string[] = [
  ...KNOWN_QUERIES.editor,
  ...KNOWN_QUERIES.core_and_generic,
  ...KNOWN_QUERIES.vanilla_menus_social_realms_ddui,
  ...KNOWN_QUERIES.vanilla_gameplay,
];

export type QueryResolver<T = unknown, TParams extends readonly unknown[] = readonly unknown[]> = (
  ...params: TParams
) => Option<T>;

export type QuerySubscriber<T = unknown, TParams extends readonly unknown[] = readonly unknown[]> = (
  params: TParams,
  emit: (value: Option<T>) => void,
) => Unsubscribe | void;

interface ActiveQueryEntry<T = unknown> {
  readonly subscriptionId: number;
  readonly name: string;
  readonly paramsKey: string;
  readonly params: readonly unknown[];
  readonly facet: WritableFacet<T>;
  refCount: number;
  stopHandler?: Unsubscribe;
}

export function serializeQueryParams(params: readonly unknown[]): string {
  if (params.length === 0) return '[]';
  try {
    return JSON.stringify(params);
  } catch {
    return params.map((p) => String(p)).join('|');
  }
}

export function makeQueryKey(name: string, params: readonly unknown[]): string {
  return `${name}::${serializeQueryParams(params)}`;
}

/**
 * Bedrock 1.26.71 parameterized Query Engine matching `index.js` `Zu` (deep-equality
 * memoization skipping `__Type`) and `gameplay-solid.js` `nt`/`it` (ref-counted shared
 * subscriptions keyed by query name + parameters).
 */
export class QueryRegistry {
  private nextSubscriptionId = 1;
  private readonly resolvers = new Map<string, QueryResolver<unknown, readonly unknown[]>>();
  private readonly subscribers = new Map<string, QuerySubscriber<unknown, readonly unknown[]>>();
  private readonly staticValues = new Map<string, unknown>();
  private readonly activeEntries = new Map<string, ActiveQueryEntry<unknown>>();
  private readonly changeListeners = new Set<() => void>();

  public registerResolver<T, TParams extends readonly unknown[] = readonly unknown[]>(
    name: string,
    resolver: QueryResolver<T, TParams>,
  ): void {
    this.resolvers.set(name, resolver as QueryResolver<unknown, readonly unknown[]>);
    this.invalidate(name);
    this.notifyChange();
  }

  public registerSubscriber<T, TParams extends readonly unknown[] = readonly unknown[]>(
    name: string,
    subscriber: QuerySubscriber<T, TParams>,
  ): void {
    this.subscribers.set(name, subscriber as QuerySubscriber<unknown, readonly unknown[]>);
    this.invalidate(name);
    this.notifyChange();
  }

  /**
   * Publishes a concrete result for `(name, params)` and updates any active subscribers
   * using Bedrock's `__Type`-ignoring deep equality check (`tm`) to preserve referential identity.
   */
  public publish<T>(name: string, params: readonly unknown[], value: T): void {
    const key = makeQueryKey(name, params);
    const prevStatic = this.staticValues.get(key);
    const stableValue =
      prevStatic !== undefined && deepEqualSkippingCohtmlType(prevStatic, value)
        ? (prevStatic as T)
        : value;
    this.staticValues.set(key, stableValue);

    const entry = this.activeEntries.get(key);
    if (entry) {
      const current = entry.facet.get();
      if (current !== NO_VALUE && deepEqualSkippingCohtmlType(current, stableValue)) {
        return;
      }
      entry.facet.set(stableValue);
    }
    this.notifyChange();
  }

  /**
   * Re-evaluates resolvers for all active subscriptions matching `name` (or all queries if omitted).
   */
  public invalidate(name?: string): void {
    for (const entry of this.activeEntries.values()) {
      if (name !== undefined && entry.name !== name) continue;
      this.evaluateEntry(entry);
    }
  }

  /**
   * Acquires a shared, ref-counted Facet<T> for `(name, ...params)`.
   */
  public acquireFacet<T>(
    name: string,
    ...params: readonly unknown[]
  ): { readonly facet: Facet<T>; readonly release: Unsubscribe; readonly subscriptionId: number } {
    const key = makeQueryKey(name, params);
    let entry = this.activeEntries.get(key);

    if (!entry) {
      const subscriptionId = this.nextSubscriptionId++;
      const facet = createFacet<unknown>({
        initialValue: NO_VALUE,
        equalityCheck: deepEqualSkippingCohtmlType,
      });

      entry = {
        subscriptionId,
        name,
        paramsKey: serializeQueryParams(params),
        params,
        facet,
        refCount: 0,
      };
      this.activeEntries.set(key, entry);

      this.evaluateEntry(entry);

      const subscriber = this.subscribers.get(name);
      if (subscriber) {
        const stop = subscriber(params, (val) => {
          if (!entry) return;
          if (val === NO_VALUE) {
            entry.facet.set(NO_VALUE);
            return;
          }
          const prev = entry.facet.get();
          if (prev !== NO_VALUE && deepEqualSkippingCohtmlType(prev, val)) {
            return;
          }
          entry.facet.set(val);
        });
        if (typeof stop === 'function') {
          entry.stopHandler = stop;
        }
      }
      this.notifyChange();
    }

    entry.refCount += 1;
    let released = false;

    const release: Unsubscribe = () => {
      if (released) return;
      released = true;
      const current = this.activeEntries.get(key);
      if (!current) return;
      current.refCount -= 1;
      if (current.refCount <= 0) {
        if (current.stopHandler) {
          current.stopHandler();
        }
        this.activeEntries.delete(key);
        this.notifyChange();
      }
    };

    return {
      facet: entry.facet as Facet<T>,
      release,
      subscriptionId: entry.subscriptionId,
    };
  }

  public getActiveSubscriptions(): Array<{
    subscriptionId: number;
    name: string;
    paramsKey: string;
    refCount: number;
    hasValue: boolean;
  }> {
    return Array.from(this.activeEntries.values()).map((e) => ({
      subscriptionId: e.subscriptionId,
      name: e.name,
      paramsKey: e.paramsKey,
      refCount: e.refCount,
      hasValue: e.facet.get() !== NO_VALUE,
    }));
  }

  public getRegisteredQueryNames(): string[] {
    const names = new Set<string>();
    for (const k of this.resolvers.keys()) names.add(k);
    for (const k of this.subscribers.keys()) names.add(k);
    for (const entry of this.activeEntries.values()) names.add(entry.name);
    for (const fullKey of this.staticValues.keys()) {
      const idx = fullKey.indexOf('::');
      names.add(idx >= 0 ? fullKey.slice(0, idx) : fullKey);
    }
    return Array.from(names).sort();
  }

  public subscribeChanges(listener: () => void): Unsubscribe {
    this.changeListeners.add(listener);
    return () => {
      this.changeListeners.delete(listener);
    };
  }

  private evaluateEntry(entry: ActiveQueryEntry<unknown>): void {
    const key = makeQueryKey(entry.name, entry.params);
    if (this.staticValues.has(key)) {
      const val = this.staticValues.get(key);
      if (val !== undefined) {
        entry.facet.set(val);
        return;
      }
    }
    const resolver = this.resolvers.get(entry.name);
    if (resolver) {
      const resolved = resolver(...entry.params);
      if (resolved !== NO_VALUE) {
        const prev = entry.facet.get();
        if (prev === NO_VALUE || !deepEqualSkippingCohtmlType(prev, resolved)) {
          entry.facet.set(resolved);
        }
      }
    }
  }

  private notifyChange(): void {
    for (const listener of Array.from(this.changeListeners)) {
      listener();
    }
  }
}

const QueryRegistryContext = createContext<QueryRegistry | null>(null);

export interface QueryProviderProps {
  registry?: QueryRegistry;
  children: React.ReactNode;
}

export function QueryProvider({
  registry: externalRegistry,
  children,
}: QueryProviderProps): React.ReactElement {
  const registry = useMemo(() => externalRegistry ?? new QueryRegistry(), [externalRegistry]);
  return React.createElement(QueryRegistryContext.Provider, { value: registry }, children);
}

export function useQueryRegistry(): QueryRegistry {
  const ctx = useContext(QueryRegistryContext);
  if (!ctx) {
    throw new Error('useQueryRegistry must be used within a <QueryProvider> or <OreUIProvider>');
  }
  return ctx;
}

/**
 * Returns a reactive Facet<T> backed by a live parameterized Query subscription.
 */
export function useQueryFacet<T = unknown>(
  name: string,
  ...params: readonly unknown[]
): Facet<T> {
  const registry = useQueryRegistry();
  const paramsKey = serializeQueryParams(params);

  const handle = useMemo(
    () => registry.acquireFacet<T>(name, ...params),
    // eslint-disable-next-line react-hooks/exhaustive-deps
    [registry, name, paramsKey],
  );

  useEffect(() => {
    return () => {
      handle.release();
    };
  }, [handle]);

  return handle.facet;
}

/**
 * React hook subscribing to a Bedrock 1.26.71 parameterized Query with deep-equality
 * memoization (skipping `__Type`). Returns `NO_VALUE` until data arrives.
 */
export function useQuery<T = unknown>(
  name: string,
  ...params: readonly unknown[]
): Option<T> {
  const facet = useQueryFacet<T>(name, ...params);
  const [value, setValue] = useState<Option<T>>(() => facet.get());

  useEffect(() => {
    setValue(facet.get());
    return facet.observe((next) => {
      setValue((prev) => {
        if (prev !== NO_VALUE && deepEqualSkippingCohtmlType(prev, next)) {
          return prev;
        }
        return next;
      });
    });
  }, [facet]);

  return value;
}
