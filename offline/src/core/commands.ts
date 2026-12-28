import React, { createContext, useContext, useMemo } from 'react';
import type { Unsubscribe } from './facet';

/**
 * All 49 verified Bedrock 1.26.71 CommandGroups from
 * docs/inventory/screens_t2.json (cpp_router_and_facet_registries.command_groups_49).
 */
export const COMMAND_GROUP_NAMES = [
  'staticComponentTelemetryCommandGroup',
  'dynamicComponentTelemetryCommandGroup',
  'editorTelemetryCommandGroup',
  'newPlayerPathLandingTelemetryCommandGroup',
  'vanilla_inboxCommandGroup',
  'vanillaCloudSyncFlowCommandGroup',
  'vanilla_layoutCommandGroup',
  'vanilla_friendsListCommandGroup',
  'vanilla_receivedGiftCommandGroup',
  'vanillaDduiDataStoreSetCommandGroup',
  'vanilla_partyChatCommandGroup',
  'vanillaTtsCommandGroup',
  'coreOptionsCommandGroup',
  'ClientUpdatesCommandGroup',
  'coreHapticsCommandGroup',
  'vanillaStorageManagerCommandGroup',
  'coreScreenReaderCommandGroup',
  'vanilla_animatedButtonCommandGroup',
  'coreApplicationCommandGroup',
  'vanillaMenusExternalServerFormCommandGroup',
  'vanilla_giftingFriendsSystemCommandGroup',
  'vanilla_socialSystemCommandGroup',
  'RedeemCommandGroup',
  'corePaperDollCommandGroup',
  'vanillaCoreDduiContentLogCommandGroup',
  'vanillaMatchmakingCommandGroup',
  'vanillaGameInviteCommandGroup',
  'coreCommandStateCommandGroup',
  'coreTranslateCommandGroup',
  'vanillaGameplayLeaveGameCommandGroup',
  'editorContentBadgeCommandGroup',
  'coreStorageCommandGroup',
  'vanillaWorldStorageCommandGroup',
  'soundCommandGroup',
  'vanillaWorldCloudSyncCommandGroup',
  'vanillaExtraLargeUICommandGroup',
  'vanillaMenusMarketplaceSearchTextCommandGroup',
  'vanillaUpdateInventoryCommand',
  'vanillaAdminLogCommandGroup',
  'vanillaRealmsDeleteCommandGroup',
  'vanillaRealmsInviteCommandGroup',
  'vanillaRealmsInviteLinksCommandGroup',
  'vanillaRealmsMembersCommandGroup',
  'vanillaRealmsPlayerListCommandGroup',
  'vanillaMenusRealmsPurchaseCommandGroup',
  'vanillaRealmsRolesAndPermissionsCommandGroup',
  'vanillaRealmsSavesCommandGroup',
  'realmsServerSettingsCommandGroup',
  'vanillaRealmsWorldUploadCommandGroup',
] as const;

export type CommandGroupName = (typeof COMMAND_GROUP_NAMES)[number] | (string & {});

export type CommandCallable<
  TArgs extends readonly unknown[] = readonly unknown[],
  TResult = unknown,
> = (...args: TArgs) => TResult;

export interface CommandEntry<
  TArgs extends readonly unknown[] = readonly unknown[],
  TResult = unknown,
> {
  readonly id: number;
  readonly callable: CommandCallable<TArgs, TResult>;
}

export interface CommandInvocationRecord {
  readonly seq: number;
  readonly timestamp: number;
  readonly group: string;
  readonly name: string;
  readonly id: number;
  readonly args: readonly unknown[];
  readonly found: boolean;
}

declare global {
  interface Window {
    __commands__?: Record<string, Record<string, CommandEntry>>;
  }
}

export const COMMANDS_GLOBAL_KEY = '__commands__' as const;

export class CommandRegistry {
  private nextCommandId = 1;
  private nextLogSeq = 1;
  private readonly groups = new Map<string, Map<string, CommandEntry>>();
  private readonly log: CommandInvocationRecord[] = [];
  private readonly maxLogEntries = 200;
  private readonly listeners = new Set<() => void>();
  private readonly mirrorToWindow: boolean;

  public constructor(options: { mirrorToWindow?: boolean } = {}) {
    this.mirrorToWindow = options.mirrorToWindow ?? false;
    this.registerDefaultGroups();
  }

  public registerGroup(
    group: CommandGroupName,
    commands: Record<string, CommandCallable>,
  ): void {
    let groupMap = this.groups.get(group);
    if (!groupMap) {
      groupMap = new Map<string, CommandEntry>();
      this.groups.set(group, groupMap);
    }

    for (const [name, fn] of Object.entries(commands)) {
      const id = this.nextCommandId++;
      const wrapped: CommandCallable = (...args: readonly unknown[]) => {
        this.recordInvocation(group, name, id, args, true);
        return fn(...args);
      };
      const entry: CommandEntry = { id, callable: wrapped };
      groupMap.set(name, entry);

      if (this.mirrorToWindow && typeof window !== 'undefined') {
        if (!window.__commands__) window.__commands__ = {};
        if (!window.__commands__[group]) window.__commands__[group] = {};
        window.__commands__[group][name] = entry;
      }
    }
    this.notify();
  }

  public registerCommand<
    TArgs extends readonly unknown[] = readonly unknown[],
    TResult = unknown,
  >(
    group: CommandGroupName,
    name: string,
    fn: CommandCallable<TArgs, TResult>,
  ): number {
    this.registerGroup(group, { [name]: fn as CommandCallable });
    return this.getCommand(group, name).id;
  }

  /**
   * Matches Bedrock 1.26.71 `index.js` `rm(group, name)`:
   * checks local registry first, then `window.__commands__[group][name]`,
   * returning `{ id: 0, callable }` fallback when missing.
   */
  public getCommand<
    TArgs extends readonly unknown[] = readonly unknown[],
    TResult = unknown,
  >(group: CommandGroupName, name: string): CommandEntry<TArgs, TResult> {
    const local = this.groups.get(group)?.get(name);
    if (local) {
      return local as CommandEntry<TArgs, TResult>;
    }

    if (typeof window !== 'undefined') {
      const winEntry = window.__commands__?.[group]?.[name];
      if (winEntry && winEntry.id) {
        return {
          id: winEntry.id,
          callable: ((...args: TArgs): TResult => {
            this.recordInvocation(group, name, winEntry.id, args, true);
            return winEntry.callable.apply(winEntry, [...args]) as TResult;
          }) as CommandCallable<TArgs, TResult>,
        };
      }
    }

    return {
      id: 0,
      callable: ((...args: TArgs): TResult => {
        this.recordInvocation(group, name, 0, args, false);
        return undefined as TResult;
      }) as CommandCallable<TArgs, TResult>,
    };
  }

  public invoke<TResult = unknown>(
    group: CommandGroupName,
    name: string,
    ...args: readonly unknown[]
  ): TResult {
    const cmd = this.getCommand<readonly unknown[], TResult>(group, name);
    return cmd.callable(...args);
  }

  public listRegisteredGroups(): Array<{ readonly group: string; readonly commands: string[] }> {
    return Array.from(this.groups.entries())
      .map(([group, cmds]) => ({
        group,
        commands: Array.from(cmds.keys()).sort(),
      }))
      .sort((a, b) => a.group.localeCompare(b.group));
  }

  public getLog(): readonly CommandInvocationRecord[] {
    return this.log;
  }

  public clearLog(): void {
    this.log.length = 0;
    this.notify();
  }

  public subscribe(listener: () => void): Unsubscribe {
    this.listeners.add(listener);
    return () => {
      this.listeners.delete(listener);
    };
  }

  private recordInvocation(
    group: string,
    name: string,
    id: number,
    args: readonly unknown[],
    found: boolean,
  ): void {
    this.log.unshift({
      seq: this.nextLogSeq++,
      timestamp: Date.now(),
      group,
      name,
      id,
      args,
      found,
    });
    if (this.log.length > this.maxLogEntries) {
      this.log.length = this.maxLogEntries;
    }
    this.notify();
  }

  private notify(): void {
    for (const listener of Array.from(this.listeners)) {
      listener();
    }
  }

  private registerDefaultGroups(): void {
    // Initialize all 49 verified CommandGroups so introspection sees 100% coverage
    for (const group of COMMAND_GROUP_NAMES) {
      if (!this.groups.has(group)) {
        this.groups.set(group, new Map<string, CommandEntry>());
      }
    }

    let nextSoundInstance = 1;
    const activeSounds = new Set<number>();
    const storageMap = new Map<string, string>();
    const optionsMap = new Map<string, unknown>();

    this.registerGroup('soundCommandGroup', {
      play: (_soundId: unknown, _volume = 1, _pitch = 1) => {
        const instanceId = nextSoundInstance++;
        activeSounds.add(instanceId);
        return instanceId;
      },
      fadeOut: (instanceId: unknown, _duration = 0) => {
        activeSounds.delete(Number(instanceId));
      },
      isPlaying: (instanceId: unknown) => activeSounds.has(Number(instanceId)),
    });

    this.registerGroup('coreScreenReaderCommandGroup', {
      read: (_text: unknown, _interrupt = false) => true,
      clear: () => true,
    });

    this.registerGroup('coreHapticsCommandGroup', {
      vibrate: (_durationMs = 20) => true,
    });

    this.registerGroup('corePaperDollCommandGroup', {
      setScreenBounds: (_x: unknown, _y: unknown, _w: unknown, _h: unknown) => true,
      setBodyRotation: (_yaw: unknown) => true,
    });

    this.registerGroup('coreApplicationCommandGroup', {
      quit: () => true,
      suspend: () => true,
    });

    this.registerGroup('coreOptionsCommandGroup', {
      setInt: (key: unknown, value: unknown) => {
        optionsMap.set(String(key), Number(value));
      },
      setBool: (key: unknown, value: unknown) => {
        optionsMap.set(String(key), Boolean(value));
      },
      setString: (key: unknown, value: unknown) => {
        optionsMap.set(String(key), String(value));
      },
    });

    this.registerGroup('coreStorageCommandGroup', {
      setItem: (key: unknown, value: unknown) => {
        storageMap.set(String(key), String(value));
      },
      getItem: (key: unknown) => storageMap.get(String(key)) ?? null,
      removeItem: (key: unknown) => {
        storageMap.delete(String(key));
      },
    });

    this.registerGroup('coreTranslateCommandGroup', {
      translate: (key: unknown) => String(key),
    });

    this.registerGroup('coreCommandStateCommandGroup', {
      clear: () => true,
    });

    this.registerGroup('staticComponentTelemetryCommandGroup', {
      fireEvent: () => true,
    });

    this.registerGroup('dynamicComponentTelemetryCommandGroup', {
      fireEvent: () => true,
    });

    this.registerGroup('vanillaGameplayLeaveGameCommandGroup', {
      leaveGame: () => true,
      respawn: () => true,
    });

    this.registerGroup('vanillaDduiDataStoreSetCommandGroup', {
      setValue: () => true,
    });
  }
}

const CommandRegistryContext = createContext<CommandRegistry | null>(null);

export interface CommandProviderProps {
  registry?: CommandRegistry;
  mirrorToWindow?: boolean;
  children: React.ReactNode;
}

export function CommandProvider({
  registry: externalRegistry,
  mirrorToWindow = false,
  children,
}: CommandProviderProps): React.ReactElement {
  const registry = useMemo(
    () => externalRegistry ?? new CommandRegistry({ mirrorToWindow }),
    [externalRegistry, mirrorToWindow],
  );
  return React.createElement(CommandRegistryContext.Provider, { value: registry }, children);
}

export function useCommandRegistry(): CommandRegistry {
  const ctx = useContext(CommandRegistryContext);
  if (!ctx) {
    throw new Error('useCommandRegistry must be used within a <CommandProvider> or <OreUIProvider>');
  }
  return ctx;
}

/**
 * Typed hook matching Bedrock 1.26.71 `index.js` `rm(group, name)`.
 */
export function useCommand<
  TArgs extends readonly unknown[] = readonly unknown[],
  TResult = unknown,
>(group: CommandGroupName, name: string): CommandEntry<TArgs, TResult> {
  const registry = useCommandRegistry();
  return useMemo(() => registry.getCommand<TArgs, TResult>(group, name), [registry, group, name]);
}
