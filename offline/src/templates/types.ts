import type React from 'react';

export type T2MockPreset = 'default' | 'empty' | 'populated' | 'error' | 'narrow';

export type T2ImplementationStatus =
  | 'implemented'
  | 'variant_of_route'
  | 'redirect'
  | 'alias'
  | 'stub';

export interface T2TemplateRenderContext {
  readonly activeTab?: string;
  readonly variant?: string;
  readonly mockPreset?: T2MockPreset;
  readonly inputMode: 'mouse' | 'keyboard' | 'touch' | 'gamepad';
  readonly narrow: boolean;
  readonly locale: string;
  readonly onNavigate?: (route: string) => void;
}

export interface T2TemplateSpec {
  /** Exact `id` from `docs/inventory/screens_t2.json` (1:1 bijection across all 216 entries). */
  readonly id: string;
  /** Exact `name` from `docs/inventory/screens_t2.json`. */
  readonly name: string;
  /** Simplified Chinese display title shown in the Workbench catalog. */
  readonly zhTitle: string;
  /** Exact `module_group` from `docs/inventory/screens_t2.json`. */
  readonly moduleGroup: string;
  /** Exact `entry_html` basename (e.g. `index.html`, `gameplay.html`, `gameplay-solid.html`, `editor-project.html`). */
  readonly entryHtml: string;
  /** Exact `route_pattern` from `docs/inventory/screens_t2.json`. */
  readonly routePattern: string;
  /** Concrete materialized route usable in `/harness/<entryHtml>?route=...` for 1:1 pixel diffing. */
  readonly concreteOracleRoute: string;
  readonly implementationStatus: T2ImplementationStatus;
  readonly tabs?: readonly string[];
  readonly variants?: readonly string[];
  readonly mockPresets?: readonly T2MockPreset[];
  readonly description: string;
  readonly render: (ctx: T2TemplateRenderContext) => React.ReactNode;
}
