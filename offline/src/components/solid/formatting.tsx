import React, { useMemo } from 'react';

export interface MinecraftColorSpec {
  readonly foreground: string;
  readonly background: string | null;
}

/**
 * Exact 28-code Bedrock 1.26.71 tooltip color map (`xs` in `gameplay-solid-984d3ed77c6bade192ca.js`).
 */
export const MINECRAFT_TOOLTIP_FORMAT_COLORS: Readonly<Record<string, MinecraftColorSpec>> = {
  '§0': { foreground: '#000000', background: null },
  '§1': { foreground: '#5245FF', background: null },
  '§2': { foreground: '#00AA00', background: null },
  '§3': { foreground: '#00AAAA', background: null },
  '§4': { foreground: '#D00000', background: null },
  '§5': { foreground: '#B50BB5', background: null },
  '§6': { foreground: '#FFAA00', background: null },
  '§7': { foreground: '#AAAAAA', background: null },
  '§8': { foreground: '#666666', background: null },
  '§9': { foreground: '#447FFF', background: null },
  '§a': { foreground: '#55FF55', background: null },
  '§b': { foreground: '#55FFFF', background: null },
  '§c': { foreground: '#FF5555', background: null },
  '§d': { foreground: '#FF55FF', background: null },
  '§e': { foreground: '#FFFF55', background: null },
  '§f': { foreground: '#FFFFFF', background: null },
  '§g': { foreground: '#DDD605', background: null },
  '§h': { foreground: '#D9CCB8', background: null },
  '§i': { foreground: '#AAB4B7', background: null },
  '§j': { foreground: '#7C5F6A', background: null },
  '§m': { foreground: '#E1151F', background: null },
  '§n': { foreground: '#C87363', background: null },
  '§p': { foreground: '#FFBF1E', background: null },
  '§q': { foreground: '#14A045', background: null },
  '§s': { foreground: '#5FECFF', background: null },
  '§t': { foreground: '#577BFF', background: null },
  '§u': { foreground: '#B66CDD', background: null },
  '§v': { foreground: '#FF6A00', background: null },
};

/**
 * Exact 28-code Bedrock 1.26.71 standard shadow color map (`Ss` in `gameplay-solid-984d3ed77c6bade192ca.js`).
 */
export const MINECRAFT_STANDARD_FORMAT_COLORS: Readonly<Record<string, MinecraftColorSpec>> = {
  '§0': { foreground: '#000000', background: '#000000' },
  '§1': { foreground: '#0000AA', background: '#00002A' },
  '§2': { foreground: '#00AA00', background: '#002A00' },
  '§3': { foreground: '#00AAAA', background: '#002A2A' },
  '§4': { foreground: '#AA0000', background: '#2A0000' },
  '§5': { foreground: '#AA00AA', background: '#2A002A' },
  '§6': { foreground: '#FFAA00', background: '#402A00' },
  '§7': { foreground: '#AAAAAA', background: '#2A2A2A' },
  '§8': { foreground: '#555555', background: '#151515' },
  '§9': { foreground: '#5555FF', background: '#15153F' },
  '§a': { foreground: '#55FF55', background: '#153F15' },
  '§b': { foreground: '#55FFFF', background: '#153F3F' },
  '§c': { foreground: '#FF5555', background: '#3F1515' },
  '§d': { foreground: '#FF55FF', background: '#3F153F' },
  '§e': { foreground: '#FFFF55', background: '#3F3F15' },
  '§f': { foreground: '#FFFFFF', background: '#3F3F3F' },
  '§g': { foreground: '#DDD605', background: '#373501' },
  '§h': { foreground: '#E3D4D1', background: '#383534' },
  '§i': { foreground: '#CECACA', background: '#333232' },
  '§j': { foreground: '#443A3B', background: '#110E0E' },
  '§m': { foreground: '#971607', background: '#250501' },
  '§n': { foreground: '#B4684D', background: '#2D1A13' },
  '§p': { foreground: '#DEB12D', background: '#372C0B' },
  '§q': { foreground: '#47A036', background: '#04280D' },
  '§s': { foreground: '#2CBAA8', background: '#0B2E2A' },
  '§t': { foreground: '#21497B', background: '#08121E' },
  '§u': { foreground: '#9A5CC6', background: '#261731' },
  '§v': { foreground: '#EB7114', background: '#3B1D05' },
};

export interface FormattedTextSegment {
  readonly text: string;
  readonly color: MinecraftColorSpec | null;
}

const STRIP_BOLD_ITALIC_RE = /(§l)|(§o)/g;

function preserveBoundarySpaces(text: string, isStart: boolean, isEnd: boolean): string {
  let out = text;
  if (!isStart) {
    out = out.replace(/^ +/, (m) => '\u00A0'.repeat(m.length));
  }
  if (!isEnd) {
    out = out.replace(/ +$/, (m) => '\u00A0'.repeat(m.length));
  }
  return out;
}

function obfuscateSlice(slice: string, startOffset: number): string {
  let out = '';
  for (let i = 0; i < slice.length; i++) {
    if (
      (i === startOffset && slice[i] === '§') ||
      (i === startOffset + 1 && slice[i] === 'k')
    ) {
      continue;
    }
    out += i >= startOffset ? '.' : slice[i];
  }
  return out;
}

/**
 * Exact port of Bedrock 1.26.71 `gameplay-solid.js` `Cs` § formatting code line parser.
 * Splits by `\n` into paragraphs, carries active color & `§k` obfuscation across lines,
 * strips `§l` / `§o` per official gameplay tooltip logic, and resets on `§r`.
 */
export function parseMinecraftFormattedLines(
  input: string,
  palette: Readonly<Record<string, MinecraftColorSpec>> = MINECRAFT_TOOLTIP_FORMAT_COLORS,
): readonly (readonly FormattedTextSegment[])[] {
  const state: {
    obfuscated: false | number;
    currentColor: [number, MinecraftColorSpec | null];
  } = {
    obfuscated: false,
    currentColor: [0, null],
  };

  return input.split('\n').map((rawLine) => {
    const line = rawLine.length > 0 ? rawLine : ' ';
    state.currentColor = [0, state.currentColor[1]];
    if (state.obfuscated !== false) {
      state.obfuscated = 0;
    }

    let plain = state.obfuscated === false && state.currentColor[1] === null;
    let hasBoldOrItalic = false;
    const segments: FormattedTextSegment[] = [];

    const flush = (endIndex: number, isEnd = false): void => {
      const [startIndex, colorSpec] = state.currentColor;
      let chunk = line.slice(startIndex, endIndex);
      if (hasBoldOrItalic) {
        chunk = chunk.replace(STRIP_BOLD_ITALIC_RE, '');
      }
      if (chunk.length > 0) {
        if (state.obfuscated !== false) {
          chunk = obfuscateSlice(chunk, state.obfuscated - startIndex);
        }
        chunk = preserveBoundarySpaces(chunk, startIndex === 0, isEnd);
        segments.push({ text: chunk, color: colorSpec });
      }
      hasBoldOrItalic = false;
    };

    for (let i = 0; i < line.length; i++) {
      const code = `${line[i]}${line[i + 1] ?? ''}`;
      const mapped = palette[code];
      if (mapped !== undefined) {
        flush(i);
        i += 1;
        state.currentColor = [i + 1, mapped];
        plain = false;
      } else if (code === '§k') {
        state.obfuscated = i;
        i += 1;
        plain = false;
      } else if (code === '§r') {
        flush(i);
        i += 1;
        state.currentColor = [i + 1, null];
        state.obfuscated = false;
        plain = false;
      } else if (code === '§l' || code === '§o') {
        hasBoldOrItalic = true;
        plain = false;
      }
    }

    if (plain) {
      segments.push({ text: line, color: null });
    } else {
      flush(line.length, true);
    }

    return segments;
  });
}

export interface MinecraftFormattedTextProps {
  readonly text: string;
  /** `'tooltip'` uses Bedrock `xs` palette (default); `'standard'` uses `Ss` shadowed palette */
  readonly palette?: 'tooltip' | 'standard';
}

/**
 * Renders Minecraft `§` formatted multi-line text as `<p>` paragraphs matching `gameplay-solid.js`.
 */
export function MinecraftFormattedText({
  text,
  palette = 'tooltip',
}: MinecraftFormattedTextProps): React.ReactElement {
  const lines = useMemo(
    () =>
      parseMinecraftFormattedLines(
        text,
        palette === 'standard'
          ? MINECRAFT_STANDARD_FORMAT_COLORS
          : MINECRAFT_TOOLTIP_FORMAT_COLORS,
      ),
    [text, palette],
  );

  return (
    <>
      {lines.map((segments, lineIdx) => (
        <p key={lineIdx}>
          {segments.map((seg, segIdx) =>
            seg.color ? (
              <span
                key={segIdx}
                style={{
                  color: seg.color.foreground,
                  textShadow: seg.color.background
                    ? `0.2rem 0.2rem 0rem ${seg.color.background}`
                    : undefined,
                }}
              >
                {seg.text}
              </span>
            ) : (
              <React.Fragment key={segIdx}>{seg.text}</React.Fragment>
            ),
          )}
        </p>
      ))}
    </>
  );
}
