import React, {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useMemo,
  useRef,
  useState,
} from 'react';
import {
  RESOLVED_SEMANTIC_COLLECTIONS,
  VERIFIED_ORE_SOUND_IDS,
  type SemanticRole,
  type SemanticSoundKey,
  type VerifiedOreSoundId,
} from './semanticTokensData';

export { VERIFIED_ORE_SOUND_IDS };
export type { VerifiedOreSoundId };

export interface OreSoundMetadata {
  readonly id: VerifiedOreSoundId;
  readonly description: string;
  readonly synthFreqHz: number;
  readonly synthEndFreqHz?: number;
  readonly synthDurationMs: number;
  readonly synthType: OscillatorType;
}

/**
 * All 8 verified Bedrock 1.26.71 Ore UI sound IDs extracted from
 * `docs/inventory/elements_t1.json` (`semantic_token_engine.sound_ids_verified`).
 */
export const ORE_SOUND_CATALOG: readonly OreSoundMetadata[] = [
  {
    id: 'random.click',
    description: 'Standard Ore UI button / toggle / pressable click',
    synthFreqHz: 620,
    synthEndFreqHz: 460,
    synthDurationMs: 42,
    synthType: 'triangle',
  },
  {
    id: 'note.bass',
    description: 'Low wooden bass alert / notification accent',
    synthFreqHz: 145,
    synthEndFreqHz: 110,
    synthDurationMs: 110,
    synthType: 'triangle',
  },
  {
    id: 'ui.drawer_open',
    description: 'Social / Friends / Debug drawer slide-open swoosh',
    synthFreqHz: 260,
    synthEndFreqHz: 420,
    synthDurationMs: 95,
    synthType: 'sine',
  },
  {
    id: 'ui.drawer_close',
    description: 'Social / Friends / Debug drawer slide-close swoosh',
    synthFreqHz: 390,
    synthEndFreqHz: 220,
    synthDurationMs: 90,
    synthType: 'sine',
  },
  {
    id: 'ui.hardcore_enable',
    description: 'Hardcore mode enabled ominous chime',
    synthFreqHz: 190,
    synthEndFreqHz: 95,
    synthDurationMs: 180,
    synthType: 'sawtooth',
  },
  {
    id: 'ui.hardcore_disable',
    description: 'Hardcore mode disabled soft chime',
    synthFreqHz: 240,
    synthEndFreqHz: 340,
    synthDurationMs: 130,
    synthType: 'sine',
  },
  {
    id: 'ui.hardcore_toggle_press',
    description: 'Hardcore mode toggle press impact',
    synthFreqHz: 310,
    synthEndFreqHz: 180,
    synthDurationMs: 70,
    synthType: 'square',
  },
  {
    id: 'ui.reject',
    description: 'Disabled / rejected action buzzer',
    synthFreqHz: 170,
    synthEndFreqHz: 130,
    synthDurationMs: 120,
    synthType: 'sawtooth',
  },
] as const;

const SOUND_DEFAULT_GAINS: Record<string, number> = {
  'random.click': 0.16,
  'random.wood_click': 0.24,
  'ui.drawer_open': 0.32,
  'ui.drawer_close': 0.32,
  'ui.hardcore_enable': 0.32,
  'ui.hardcore_disable': 0.32,
  'ui.hardcore_toggle_press': 0.40,
  'ui.reject': 0.22,
  'note.bass': 0.22,
};

let soundConfigLoaded = false;
function syncNativeSoundConfigOnce(): void {
  if (soundConfigLoaded || typeof fetch === 'undefined') return;
  soundConfigLoaded = true;
  void fetch('/api/sound-config.json')
    .then((r) => (r.ok ? r.json() : null))
    .then((cfg: Record<string, { effective_gain?: number }> | null) => {
      if (!cfg || typeof cfg !== 'object') return;
      for (const [k, v] of Object.entries(cfg)) {
        if (v && typeof v.effective_gain === 'number' && Number.isFinite(v.effective_gain)) {
          SOUND_DEFAULT_GAINS[k.toLowerCase()] = v.effective_gain;
        }
      }
    })
    .catch(() => undefined);
}

const SOUND_META_MAP: Readonly<Record<string, OreSoundMetadata>> = Object.fromEntries(
  ORE_SOUND_CATALOG.map((m) => [m.id, m]),
);

export interface SoundLogEntry {
  readonly instanceId: number;
  readonly timestamp: number;
  readonly soundId: string;
  readonly volume: number;
  readonly pitch: number;
  readonly synthPlayed: boolean;
}

export interface OreSoundContextValue {
  readonly play: (
    soundId: VerifiedOreSoundId | (string & {}),
    options?: { delayMs?: number; volume?: number; pitch?: number },
  ) => { readonly instanceId: number; readonly stop: () => void };
  readonly playSemantic: (
    key: SemanticSoundKey,
    role?: SemanticRole,
    collectionId?: string,
  ) => number | null;
  readonly fadeOut: (instanceId: number, durationMs?: number) => void;
  readonly isPlaying: (instanceId: number) => boolean;
  readonly synthEnabled: boolean;
  readonly setSynthEnabled: (enabled: boolean) => void;
  readonly history: readonly SoundLogEntry[];
  readonly clearHistory: () => void;
}

const OreSoundContext = createContext<OreSoundContextValue | null>(null);

export interface OreSoundProviderProps {
  synthEnabled?: boolean;
  maxHistory?: number;
  children: React.ReactNode;
}

export function OreSoundProvider({
  synthEnabled: initialSynth = true,
  maxHistory = 80,
  children,
}: OreSoundProviderProps): React.ReactElement {
  const [synthEnabled, setSynthEnabled] = useState<boolean>(initialSynth);
  const [history, setHistory] = useState<SoundLogEntry[]>([]);
  const audioCtxRef = useRef<AudioContext | null>(null);
  const bufferCacheRef = useRef<Map<string, AudioBuffer | null>>(new Map());
  const pendingFetchRef = useRef<Map<string, Promise<AudioBuffer | null>>>(new Map());
  const nextInstanceIdRef = useRef<number>(1);
  const activeInstancesRef = useRef<Map<number, () => void>>(new Map());

  useEffect(() => {
    setSynthEnabled(initialSynth);
  }, [initialSynth]);

  const ensureAudioContext = useCallback((): AudioContext | null => {
    if (typeof window === 'undefined') return null;
    const AudioCtx =
      window.AudioContext ||
      (window as unknown as { webkitAudioContext?: typeof AudioContext }).webkitAudioContext;
    if (!AudioCtx) return null;
    if (!audioCtxRef.current) {
      audioCtxRef.current = new AudioCtx();
    }
    if (audioCtxRef.current.state === 'suspended') {
      void audioCtxRef.current.resume().catch(() => undefined);
    }
    return audioCtxRef.current;
  }, []);

  const loadSampleBuffer = useCallback(
    (soundId: string): Promise<AudioBuffer | null> => {
      const key = soundId.trim().toLowerCase();
      if (!key || typeof fetch === 'undefined') return Promise.resolve(null);
      if (bufferCacheRef.current.has(key)) {
        return Promise.resolve(bufferCacheRef.current.get(key) ?? null);
      }
      const existing = pendingFetchRef.current.get(key);
      if (existing) return existing;

      const p = fetch(`/api/sound/${encodeURIComponent(key)}`)
        .then((res) => (res.ok ? res.arrayBuffer() : null))
        .then((ab) => {
          if (!ab) return null;
          const ctx = ensureAudioContext();
          if (!ctx) return null;
          return ctx.decodeAudioData(ab.slice(0));
        })
        .then((buf) => {
          bufferCacheRef.current.set(key, buf ?? null);
          pendingFetchRef.current.delete(key);
          return buf ?? null;
        })
        .catch(() => {
          bufferCacheRef.current.set(key, null);
          pendingFetchRef.current.delete(key);
          return null;
        });

      pendingFetchRef.current.set(key, p);
      return p;
    },
    [ensureAudioContext],
  );

  // Sync official sound_definitions.json volumes from server & unlock AudioContext on first user interaction
  useEffect(() => {
    if (typeof window === 'undefined') return;
    syncNativeSoundConfigOnce();
    const warm = (): void => {
      ensureAudioContext();
      for (const item of ORE_SOUND_CATALOG) {
        void loadSampleBuffer(item.id);
      }
    };
    window.addEventListener('pointerdown', warm, { once: true, capture: true, passive: true });
    window.addEventListener('keydown', warm, { once: true, capture: true, passive: true });
    return () => {
      window.removeEventListener('pointerdown', warm, { capture: true });
      window.removeEventListener('keydown', warm, { capture: true });
    };
  }, [ensureAudioContext, loadSampleBuffer]);

  const synthesizeTone = useCallback(
    (soundId: string, volume: number, pitch: number): (() => void) | null => {
      if (!synthEnabled) return null;
      const ctx = ensureAudioContext();
      if (!ctx) return null;

      const meta = SOUND_META_MAP[soundId] ?? SOUND_META_MAP['random.click'];
      const now = ctx.currentTime;
      const durSec = Math.max(0.03, meta.synthDurationMs / 1000);
      const osc = ctx.createOscillator();
      const gain = ctx.createGain();

      osc.type = meta.synthType;
      osc.frequency.setValueAtTime(Math.max(50, meta.synthFreqHz * pitch), now);
      if (meta.synthEndFreqHz) {
        osc.frequency.exponentialRampToValueAtTime(
          Math.max(40, meta.synthEndFreqHz * pitch),
          now + durSec,
        );
      }

      const peakGain = Math.min(0.10, Math.max(0.01, 0.06 * volume));
      gain.gain.setValueAtTime(0.0001, now);
      gain.gain.exponentialRampToValueAtTime(peakGain, now + 0.006);
      gain.gain.exponentialRampToValueAtTime(0.0001, now + durSec);

      osc.connect(gain);
      gain.connect(ctx.destination);
      osc.start(now);
      osc.stop(now + durSec + 0.01);

      return () => {
        try {
          osc.stop();
          osc.disconnect();
          gain.disconnect();
        } catch {
          // Already stopped
        }
      };
    },
    [synthEnabled, ensureAudioContext],
  );

  const playRealBuffer = useCallback(
    (soundId: string, buf: AudioBuffer, volume: number, pitch: number, instanceId: number): (() => void) | null => {
      if (!synthEnabled) return null;
      const ctx = ensureAudioContext();
      if (!ctx) return null;
      try {
        const src = ctx.createBufferSource();
        const gain = ctx.createGain();
        src.buffer = buf;
        src.playbackRate.value = Math.max(0.25, Math.min(4, pitch));
        const baseGain = SOUND_DEFAULT_GAINS[soundId.trim().toLowerCase()] ?? 0.26;
        gain.gain.value = Math.min(0.65, Math.max(0.01, baseGain * volume));
        src.connect(gain);
        gain.connect(ctx.destination);
        src.onended = () => {
          activeInstancesRef.current.delete(instanceId);
        };
        src.start(0);
        return () => {
          try {
            src.stop();
            src.disconnect();
            gain.disconnect();
          } catch {
            // Already stopped
          }
        };
      } catch {
        return null;
      }
    },
    [synthEnabled, ensureAudioContext],
  );

  const fadeOut = useCallback((instanceId: number, _durationMs = 0) => {
    const stopper = activeInstancesRef.current.get(instanceId);
    if (stopper) {
      stopper();
      activeInstancesRef.current.delete(instanceId);
    }
  }, []);

  const isPlaying = useCallback(
    (instanceId: number): boolean => activeInstancesRef.current.has(instanceId),
    [],
  );

  const play = useCallback(
    (
      soundId: VerifiedOreSoundId | (string & {}),
      options: { delayMs?: number; volume?: number; pitch?: number } = {},
    ) => {
      const { delayMs = 0, volume = 1, pitch = 1 } = options;
      const instanceId = nextInstanceIdRef.current++;
      let timerId: number | undefined;

      const start = (): void => {
        const key = soundId.trim().toLowerCase();
        const cached = bufferCacheRef.current.get(key);
        let played = false;

        if (synthEnabled) {
          if (cached) {
            const stopper = playRealBuffer(key, cached, volume, pitch, instanceId);
            if (stopper) {
              activeInstancesRef.current.set(instanceId, stopper);
              played = true;
            }
          } else if (cached === undefined) {
            // First play before prewarm completes: fetch real WAV and play immediately once decoded (synth fallback if 404)
            played = true;
            void loadSampleBuffer(key).then((buf) => {
              if (buf) {
                const stopper = playRealBuffer(key, buf, volume, pitch, instanceId);
                if (stopper) activeInstancesRef.current.set(instanceId, stopper);
              } else {
                const stopper = synthesizeTone(soundId, volume, pitch);
                if (stopper) {
                  activeInstancesRef.current.set(instanceId, stopper);
                  const meta = SOUND_META_MAP[soundId];
                  const dur = (meta?.synthDurationMs ?? 60) + 25;
                  window.setTimeout(() => {
                    activeInstancesRef.current.delete(instanceId);
                  }, dur);
                }
              }
            });
          } else {
            const stopper = synthesizeTone(soundId, volume, pitch);
            if (stopper) {
              activeInstancesRef.current.set(instanceId, stopper);
              const meta = SOUND_META_MAP[soundId];
              const dur = (meta?.synthDurationMs ?? 60) + 25;
              window.setTimeout(() => {
                activeInstancesRef.current.delete(instanceId);
              }, dur);
              played = true;
            }
          }
        }

        const record: SoundLogEntry = {
          instanceId,
          timestamp: Date.now(),
          soundId,
          volume,
          pitch,
          synthPlayed: played,
        };
        setHistory((prev) => [record, ...prev].slice(0, maxHistory));
      };

      if (delayMs > 0) {
        timerId = window.setTimeout(start, delayMs);
      } else {
        start();
      }

      const stop = (): void => {
        if (timerId !== undefined) {
          window.clearTimeout(timerId);
          timerId = undefined;
        }
        fadeOut(instanceId, 0);
      };

      return { instanceId, stop };
    },
    [synthEnabled, playRealBuffer, loadSampleBuffer, synthesizeTone, maxHistory, fadeOut],
  );

  const playSemantic = useCallback(
    (
      key: SemanticSoundKey,
      role: SemanticRole = 'neutral',
      collectionId = 'vanilla',
    ): number | null => {
      const col = RESOLVED_SEMANTIC_COLLECTIONS[collectionId] ?? RESOLVED_SEMANTIC_COLLECTIONS.vanilla;
      const soundId =
        col?.sound?.[role]?.[key] ??
        col?.sound?.neutral?.[key] ??
        RESOLVED_SEMANTIC_COLLECTIONS.vanilla?.sound?.[role]?.[key] ??
        RESOLVED_SEMANTIC_COLLECTIONS.vanilla?.sound?.neutral?.[key];
      if (!soundId) return null;
      return play(soundId).instanceId;
    },
    [play],
  );

  const clearHistory = useCallback(() => {
    setHistory([]);
  }, []);

  const value = useMemo<OreSoundContextValue>(
    () => ({
      play,
      playSemantic,
      fadeOut,
      isPlaying,
      synthEnabled,
      setSynthEnabled,
      history,
      clearHistory,
    }),
    [play, playSemantic, fadeOut, isPlaying, synthEnabled, history, clearHistory],
  );

  return React.createElement(OreSoundContext.Provider, { value }, children);
}

export function useSound(): OreSoundContextValue {
  const ctx = useContext(OreSoundContext);
  if (!ctx) {
    throw new Error('useSound must be used within an <OreSoundProvider> or <OreUIProvider>');
  }
  return ctx;
}
