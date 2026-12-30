# -*- coding: utf-8 -*-
"""Core text editing engine for Ore UI three-layer inputs (Python 2.7, client-side only).

Shares exact movable-type glyph advances, pair kerning, and CJK kinshoku line-wrapping
rules with `oreui.tokens.typography` so caret coordinates, selection rectangles, and
pointer hit-testing align pixel-for-pixel with `NativeOreFieldText`.

Internally stores text as `unicode` strictly for exact codepoint/CJK/cluster indexing
(per `mod-workflow` 2.7), converting to UTF-8 `str` bytes at all ModSDK boundaries.
"""

import math

from ..tokens.typography import (
    CLOSING,
    OPENING,
    OreFont,
    _glyph_and_advance,
    _line_kerning,
    _pair_adjustment,
    characters,
    default_spacing_for,
    text_value,
)

_MAX_UNDO = 32
_BYTES_IS_STR = (type(b"") is str)


def _to_modsdk_str(u_val):
    return u_val.encode("utf-8") if _BYTES_IS_STR else u_val


def _floor_index(values, target):
    """Binary search largest index `i` with `values[i] <= target` (clamped to `0`)."""
    lo = 0
    hi = len(values)
    while lo + 1 < hi:
        mid = (lo + hi) // 2
        if values[mid] <= target:
            lo = mid
        else:
            hi = mid
    return lo


def _is_combining_or_joiner(code):
    return (0x0300 <= code <= 0x036F) or (0xFE00 <= code <= 0xFE0F) or (code == 0x200D)


def iter_clusters(u_text):
    """Yield `(start, end, cluster_u)` grapheme clusters safely on narrow Py2.7 UTF-16 builds."""
    n = len(u_text)
    if n == 0:
        return
    first = 0
    i = 0
    while i < n:
        ch = u_text[i]
        code = ord(ch)
        if i > 0 and (not _is_combining_or_joiner(code)) and u_text[i - 1] != u"\u200d":
            yield (first, i, u_text[first:i])
            first = i
        i += 1
        if 0xD800 <= code <= 0xDBFF and i < n:
            nxt = ord(u_text[i])
            if 0xDC00 <= nxt <= 0xDFFF:
                i += 1
    if first < i:
        yield (first, i, u_text[first:i])


def codepoint_len(u_text):
    """Count full Unicode codepoints (treating UTF-16 surrogate pairs as 1)."""
    count = 0
    n = len(u_text)
    i = 0
    while i < n:
        code = ord(u_text[i])
        i += 1
        if 0xD800 <= code <= 0xDBFF and i < n:
            nxt = ord(u_text[i])
            if 0xDC00 <= nxt <= 0xDFFF:
                i += 1
        count += 1
    return count


def fit_codepoints(u_text, max_codepoints):
    """Truncate `u_text` cleanly on cluster boundaries to at most `max_codepoints` codepoints."""
    limit = max(0, int(max_codepoints))
    if limit == 0:
        return u""
    if codepoint_len(u_text) <= limit:
        return u_text
    acc = 0
    cut = 0
    for _start, end, cluster in iter_clusters(u_text):
        cl_len = codepoint_len(cluster)
        if acc + cl_len > limit:
            break
        acc += cl_len
        cut = end
    return u_text[:cut]


def diff_guard_buffer(before_u, after_u):
    """Pure Post-IME guard buffer diff returning `(deleted_count, inserted_u)`.

    Uses longest common prefix + longest common suffix without splitting UTF-16
    surrogate pairs so normal typing, mid-buffer native edits (after `VK_LEFT`),
    CJK IME commits, multi-char fast Backspace, and native paste all map cleanly.
    """
    before_u = text_value(before_u)
    after_u = text_value(after_u)
    n_before = len(before_u)
    n_after = len(after_u)
    limit = n_before if n_before < n_after else n_after
    p = 0
    while p < limit and before_u[p] == after_u[p]:
        p += 1
    if p > 0 and p < n_before and 0xD800 <= ord(before_u[p - 1]) <= 0xDBFF:
        p -= 1
    rem_b = n_before - p
    rem_a = n_after - p
    max_s = rem_b if rem_b < rem_a else rem_a
    s = 0
    while s < max_s and before_u[n_before - 1 - s] == after_u[n_after - 1 - s]:
        s += 1
    if s > 0 and (n_before - s) < n_before and 0xDC00 <= ord(before_u[n_before - s]) <= 0xDFFF:
        s -= 1
    deleted = codepoint_len(before_u[p:n_before - s])
    return deleted, after_u[p:n_after - s]


def _char_class(ch):
    if not ch:
        return 0
    if ch.isspace():
        return 1
    code = ord(ch[0])
    if (0x4E00 <= code <= 0x9FFF) or (0x3400 <= code <= 0x4DBF) or (0x3040 <= code <= 0x30FF):
        return 2
    if ch == u"_" or ch.isalnum():
        return 3
    return 4


def _cluster_advance(cluster_u, family, bold, physical_px, font_size, spacing):
    total = 0.0
    for cp in characters(cluster_u):
        _glyph, step = _glyph_and_advance(cp, family, bold, physical_px, font_size, spacing)
        total += step
    return total


class EditorLine(object):
    """One visual (possibly wrapped) line of `OreTextEditor`."""

    __slots__ = ("start", "indices", "widths", "glyphs", "steps", "has_newline")

    def __init__(self, start):
        self.start = int(start)
        self.indices = [int(start)]
        self.widths = [0.0]
        self.glyphs = []
        self.steps = []
        self.has_newline = False

    def add(self, end, cluster_u, step):
        self.indices.append(int(end))
        self.glyphs.append(cluster_u)
        self.steps.append(float(step))
        self.widths.append(self.widths[-1] + float(step))

    def adjust_last_step(self, delta):
        if not self.steps:
            return
        self.steps[-1] += float(delta)
        self.widths[-1] += float(delta)

    def pop_last(self):
        end = self.indices.pop()
        cl = self.glyphs.pop()
        step = self.steps.pop()
        self.widths.pop()
        start = self.indices[-1]
        return start, end, cl, step

    def target(self, x):
        """Return nearest codepoint seam index for local x coordinate."""
        i = _floor_index(self.widths, float(x))
        if i < len(self.glyphs) and float(x) > (self.widths[i] + self.widths[i + 1]) * 0.5:
            i += 1
        return self.indices[i]

    def offset(self, index):
        """Return local x coordinate for a codepoint index within this line."""
        return self.widths[_floor_index(self.indices, int(index))]


class OreTextEditor(object):
    """Stateful single-line and multi-line editor sharing OreUI movable-type metrics."""

    def __init__(
        self,
        value=u"",
        multiline=False,
        max_length=None,
        font_size=8.0,
        line_height=14.0,
        letter_spacing=0.0,
        font_family=OreFont.pixel,
        bold=False,
        gui_scale=2.0,
        clipper_w=120.0,
        clipper_h=23.0,
        text_top_offset=5.0,
    ):
        self.value = text_value(value)
        self.multiline = bool(multiline)
        self.max_length = int(max_length) if (max_length is not None and int(max_length) > 0) else None
        self.font_size = float(font_size)
        self.line_height = float(line_height)
        self.letter_spacing = (
            default_spacing_for(font_family, self.font_size)
            if letter_spacing is None
            else float(letter_spacing)
        )
        self.font_family = font_family or OreFont.pixel
        self.bold = bool(bold)
        self.gui_scale = float(gui_scale or 2.0)
        self.clipper_w = max(1.0, float(clipper_w))
        self.clipper_h = max(1.0, float(clipper_h))
        self.text_top_offset = float(text_top_offset)

        self.anchor = len(self.value)
        self.caret = len(self.value)
        self.scroll_x = 0.0
        self.scroll_y = 0.0
        self.row = None
        self.wish_x = None
        self.undo = []
        self.redo = []
        self.lines = [EditorLine(0)]
        self.starts = [0]
        self.breaks = [0]
        self._layout_sig = None
        self._rebuild_lines(force=True)

    def value_utf8(self):
        """Return current text encoded as UTF-8 `str` bytes for ModSDK boundaries."""
        return _to_modsdk_str(self.value)

    def configure(
        self,
        clipper_w=None,
        clipper_h=None,
        font_size=None,
        line_height=None,
        letter_spacing=None,
        font_family=None,
        bold=None,
        gui_scale=None,
        max_length=None,
        text_top_offset=None,
        update_max_length=False,
    ):
        if clipper_w is not None:
            self.clipper_w = max(1.0, float(clipper_w))
        if clipper_h is not None:
            self.clipper_h = max(1.0, float(clipper_h))
        if font_size is not None:
            self.font_size = float(font_size)
        if line_height is not None:
            self.line_height = float(line_height)
        if letter_spacing is not None:
            self.letter_spacing = float(letter_spacing)
        if font_family is not None:
            self.font_family = font_family
        if bold is not None:
            self.bold = bool(bold)
        if gui_scale is not None:
            self.gui_scale = float(gui_scale or 2.0)
        if update_max_length:
            self.max_length = int(max_length) if (max_length is not None and int(max_length) > 0) else None
        if text_top_offset is not None:
            self.text_top_offset = float(text_top_offset)
        self._rebuild_lines(force=False)

    def set_value(self, new_val, reset_history=True):
        """Externally replace editor text (e.g. controlled prop or clear button)."""
        u_val = text_value(new_val)
        if u_val == self.value:
            return False
        self.value = u_val
        if reset_history:
            self.undo = []
            self.redo = []
        self.row = None
        self.wish_x = None
        self._rebuild_lines(force=True)
        self.anchor = self.boundary(min(self.anchor, len(self.value)))
        self.caret = self.boundary(min(self.caret, len(self.value)))
        self.reveal_caret()
        return True

    def _layout_signature(self):
        return (
            self.value,
            self.multiline,
            round(self.clipper_w, 3),
            self.font_size,
            self.letter_spacing,
            self.font_family,
            self.bold,
            round(self.gui_scale, 3),
        )

    def _rebuild_lines(self, force=False):
        sig = self._layout_signature()
        if (not force) and sig == self._layout_sig:
            return
        self._layout_sig = sig

        lines = [EditorLine(0)]
        breaks = [0]
        family = self.font_family
        bold = self.bold
        font = self.font_size
        spacing = self.letter_spacing
        trailing_spacing = max(0.0, spacing)
        physical_px = font * self.gui_scale
        kerning = _line_kerning(family, bold)
        wrap_limit = self.clipper_w if self.multiline else None
        adv_cache = {}

        for start, end, cl in iter_clusters(self.value):
            breaks.append(end)
            if cl == u"\n":
                if self.multiline:
                    lines[-1].has_newline = True
                    lines.append(EditorLine(end))
                    continue
                cl_draw = u" "
            else:
                cl_draw = cl

            step = adv_cache.get(cl_draw)
            if step is None:
                step = _cluster_advance(cl_draw, family, bold, physical_px, font, spacing)
                adv_cache[cl_draw] = step

            line = lines[-1]
            if line.glyphs:
                prev_cl = line.glyphs[-1]
                kern = _pair_adjustment(kerning, prev_cl, cl_draw, font)
                projected = line.widths[-1] + kern + step - trailing_spacing
                if wrap_limit and projected > wrap_limit + max(0.001, wrap_limit * 0.0001):
                    if len(line.glyphs) > 1 and (cl_draw in CLOSING or prev_cl in OPENING):
                        p_start, p_end, p_cl, p_step = line.pop_last()
                        left_cl = line.glyphs[-1]
                        trailing_k = _pair_adjustment(kerning, left_cl, p_cl, font)
                        if trailing_k:
                            line.adjust_last_step(-trailing_k)
                        nxt_line = EditorLine(p_start)
                        nxt_line.add(p_end, p_cl, p_step + kern)
                        lines.append(nxt_line)
                    else:
                        lines.append(EditorLine(start))
                elif kern:
                    line.adjust_last_step(kern)
            lines[-1].add(end, cl_draw, step)

        self.lines = lines
        self.starts = [ln.start for ln in lines]
        self.breaks = breaks
        self.anchor = self.boundary(self.anchor)
        self.caret = self.boundary(self.caret)

    def boundary(self, index):
        if index <= 0:
            return 0
        if index >= len(self.value):
            return len(self.value)
        return self.breaks[_floor_index(self.breaks, int(index))]

    def line_index(self):
        if self.row is not None and 0 <= self.row < len(self.lines):
            ln = self.lines[self.row]
            if ln.start <= self.caret <= ln.indices[-1]:
                return self.row
        return _floor_index(self.starts, self.caret)

    def bounds(self):
        if self.anchor <= self.caret:
            return (self.anchor, self.caret)
        return (self.caret, self.anchor)

    def has_selection(self):
        return self.anchor != self.caret

    def selected_text(self):
        a, b = self.bounds()
        return self.value[a:b]

    def move(self, index, extend=False, row=None, wish_x=None):
        self.caret = self.boundary(index)
        if not extend:
            self.anchor = self.caret
        self.row = row
        self.wish_x = wish_x
        self.reveal_caret()

    def point_to_index(self, local_x, local_y):
        """Convert `clipper_panel`-local `(x, y)` into nearest codepoint seam index."""
        self._rebuild_lines(force=False)
        content_x = float(local_x) + self.scroll_x
        if not self.multiline:
            return self.lines[0].target(content_x)
        content_y = float(local_y) + self.scroll_y - self.text_top_offset
        row = int(math.floor(content_y / max(1.0, self.line_height)))
        row = max(0, min(len(self.lines) - 1, row))
        return self.lines[row].target(content_x)

    def reveal_caret(self):
        """Update `scroll_x` / `scroll_y` so caret stays visible inside `clipper_panel`."""
        self._rebuild_lines(force=False)
        row = self.line_index()
        ln = self.lines[row]
        if not self.multiline:
            x = ln.offset(self.caret)
            total_w = ln.widths[-1]
            max_scroll = max(0.0, total_w - self.clipper_w + 2.0)
            if x < self.scroll_x:
                self.scroll_x = max(0.0, x)
            elif x > self.scroll_x + self.clipper_w - 2.0:
                self.scroll_x = x - (self.clipper_w - 2.0)
            self.scroll_x = max(0.0, min(self.scroll_x, max_scroll))
            self.scroll_y = 0.0
            return

        self.scroll_x = 0.0
        lh = max(1.0, self.line_height)
        row_top = row * lh
        row_bot = row_top + lh
        view_h = max(lh, self.clipper_h - self.text_top_offset)
        max_scroll_y = max(0.0, len(self.lines) * lh - view_h)
        if row_top < self.scroll_y:
            self.scroll_y = row_top
        elif row_bot > self.scroll_y + view_h:
            self.scroll_y = row_bot - view_h
        self.scroll_y = max(0.0, min(self.scroll_y, max_scroll_y))

    def caret_rect(self):
        """Return `(x, y, h)` in `clipper_panel` coordinates after scroll offsets."""
        self._rebuild_lines(force=False)
        row = self.line_index()
        ln = self.lines[row]
        cx = ln.offset(self.caret) - self.scroll_x
        caret_h = max(self.font_size + 2.0, min(self.line_height, 10.0))
        cy = (
            self.text_top_offset
            + row * self.line_height
            + (self.line_height - caret_h) * 0.5
            - self.scroll_y
        )
        return (cx, cy, caret_h)

    def selection_rects(self):
        """Return list of `(x, y, w, h)` selection highlight rects in `clipper_panel` coords."""
        if self.anchor == self.caret:
            return []
        self._rebuild_lines(force=False)
        a, b = self.bounds()
        sel_h = max(self.font_size + 2.0, min(self.line_height, 10.0))
        y_pad = (self.line_height - sel_h) * 0.5
        rects = []
        last_row = len(self.lines) - 1
        for row_idx, ln in enumerate(self.lines):
            ln_start = ln.start
            ln_end = ln.indices[-1]
            if ln_end < a:
                continue
            if ln_end == a and (not ln.has_newline) and row_idx < last_row and self.lines[row_idx + 1].start == a:
                continue
            if ln_start > b or (ln_start == b and b > a):
                break
            s_idx = a if a > ln_start else ln_start
            e_idx = b if b < ln_end else ln_end
            x0 = ln.offset(s_idx) - self.scroll_x
            x1 = ln.offset(e_idx) - self.scroll_x
            if ln.has_newline and b > ln_end:
                x1 += 3.0
            rx0 = max(0.0, min(self.clipper_w, x0))
            rx1 = max(0.0, min(self.clipper_w, x1))
            rw = rx1 - rx0
            ry = self.text_top_offset + row_idx * self.line_height + y_pad - self.scroll_y
            if rw > 0.1 and (ry + sel_h) > 0.0 and ry < self.clipper_h:
                rects.append((rx0, ry, rw, sel_h))
        return rects

    def visible_slice_text(self):
        """Return `(visible_lines_text_u, top_row_offset_y)` for `OreTextArea` virtualization."""
        self._rebuild_lines(force=False)
        if not self.multiline:
            return (self.value, 0.0)
        lh = max(1.0, self.line_height)
        first_row = max(0, int(math.floor(self.scroll_y / lh)))
        vis_count = max(1, int(math.ceil(self.clipper_h / lh)) + 1)
        last_row = min(len(self.lines), first_row + vis_count)
        rows = [self.value[ln.start:ln.indices[-1]] for ln in self.lines[first_row:last_row]]
        return (u"\n".join(rows), first_row * lh)

    def select_word_at(self, idx):
        """Select word/run surrounding codepoint index `idx` (double-click)."""
        self._rebuild_lines(force=False)
        n = len(self.value)
        if n == 0:
            self.move(0, extend=False)
            return
        pos = self.boundary(idx)
        b_idx = _floor_index(self.breaks, pos)
        if b_idx >= len(self.breaks) - 1 and b_idx > 0:
            b_idx -= 1
        cls = _char_class(self.value[self.breaks[b_idx]:self.breaks[b_idx + 1]])
        lo = b_idx
        while lo > 0:
            prev_ch = self.value[self.breaks[lo - 1]:self.breaks[lo]]
            if _char_class(prev_ch) != cls:
                break
            lo -= 1
        hi = b_idx + 1
        while hi < len(self.breaks) - 1:
            nxt_ch = self.value[self.breaks[hi]:self.breaks[hi + 1]]
            if _char_class(nxt_ch) != cls:
                break
            hi += 1
        self.anchor = self.breaks[lo]
        self.caret = self.breaks[hi]
        self.row = None
        self.wish_x = None
        self.reveal_caret()

    def _step_clusters(self, index, delta):
        i = _floor_index(self.breaks, self.boundary(index))
        target = max(0, min(len(self.breaks) - 1, i + int(delta)))
        return self.breaks[target]

    def _adjacent(self, forward, by_word):
        i = _floor_index(self.breaks, self.caret)
        if not by_word:
            step = 1 if forward else -1
            return self.breaks[max(0, min(len(self.breaks) - 1, i + step))]
        step = 1 if forward else -1
        stop = len(self.breaks) - 1 if forward else 0

        def _cluster_at(j):
            k = j if forward else (j - 1)
            return self.value[self.breaks[k]:self.breaks[k + 1]]

        if not forward:
            while i != stop and _cluster_at(i).isspace():
                i -= 1
        if i != stop and (not _cluster_at(i).isspace()):
            cls = _char_class(_cluster_at(i))
            while i != stop and (not _cluster_at(i).isspace()) and _char_class(_cluster_at(i)) == cls:
                i += step
        if forward:
            while i != stop and _cluster_at(i).isspace():
                i += 1
        return self.breaks[i]

    def _snapshot(self):
        return (self.value, self.anchor, self.caret)

    def _push_undo(self):
        self.undo.append(self._snapshot())
        if len(self.undo) > _MAX_UNDO:
            del self.undo[:-_MAX_UNDO]
        self.redo = []

    def _apply_state(self, state):
        val, anchor, caret = state
        self.value = val
        self.row = None
        self.wish_x = None
        self._rebuild_lines(force=True)
        self.anchor = self.boundary(anchor)
        self.caret = self.boundary(caret)
        self.reveal_caret()

    def replace(self, text, cut=None):
        """Replace active selection (or `cut=(a, b)`) with `text`.

        Enforces `max_length` codepoint cap. Returns `(changed, rejected)`.
        """
        a, b = self.bounds() if cut is None else (self.boundary(cut[0]), self.boundary(cut[1]))
        if a > b:
            a, b = b, a
        ins = text_value(text).replace(u"\r\n", u"\n").replace(u"\r", u"\n")
        if not self.multiline:
            ins = ins.replace(u"\n", u"")
        rejected = False
        if ins and self.max_length is not None:
            kept_len = codepoint_len(self.value[:a]) + codepoint_len(self.value[b:])
            avail = max(0, self.max_length - kept_len)
            if codepoint_len(ins) > avail:
                rejected = True
                ins = fit_codepoints(ins, avail)
        if (not ins) and a == b:
            return (False, rejected)
        self._push_undo()
        new_val = self.value[:a] + ins + self.value[b:]
        new_pos = a + len(ins)
        self._apply_state((new_val, new_pos, new_pos))
        return (True, rejected)

    def apply_post_ime_diff(self, deleted_count, inserted_text):
        """Apply `(deleted_count, inserted_text)` extracted from Post-IME guard diff."""
        deleted = max(0, int(deleted_count))
        ins = text_value(inserted_text)
        a, b = self.bounds()
        if deleted > 0:
            if a != b:
                extra = deleted - 1
                if extra > 0:
                    a = self._step_clusters(a, -extra)
            else:
                a = self._step_clusters(b, -deleted)
        return self.replace(ins, cut=(a, b))

    def _handle_ctrl_shortcut(self, lower_key, shift, clipboard_set):
        a, b = self.bounds()
        if lower_key == "a":
            self.anchor = 0
            self.move(len(self.value), extend=True)
            return (True, False, False)
        if lower_key == "c":
            if a != b and callable(clipboard_set):
                clipboard_set(_to_modsdk_str(self.selected_text()))
            return (True, False, False)
        if lower_key == "x":
            if a != b:
                if callable(clipboard_set):
                    clipboard_set(_to_modsdk_str(self.selected_text()))
                changed, rejected = self.replace(u"", cut=(a, b))
                return (True, changed, rejected)
            return (True, False, False)
        if lower_key in ("z", "y"):
            is_redo = shift or (lower_key == "y")
            src = self.redo if is_redo else self.undo
            dst = self.undo if is_redo else self.redo
            if not src:
                return (True, False, False)
            dst.append(self._snapshot())
            prev_val = self.value
            self._apply_state(src.pop())
            return (True, self.value != prev_val, False)
        return (False, False, False)

    def handle_nav_key(self, key, shift=False, ctrl=False, clipboard_get=None, clipboard_set=None):
        """Handle ONLY nav & non-IME shortcuts (`Arrow*`, `Home`, `End`, `Delete`, `Ctrl+A/C/X/Z/Y`).

        NEVER handles `Backspace`, `Enter`, `Escape`, or `Ctrl+V` (Post-IME receiver handles those).
        Returns `(handled, text_changed, rejected)`.
        """
        _ = clipboard_get
        if not key:
            return (False, False, False)
        if ctrl:
            low = str(key).lower()
            if low in ("a", "c", "x", "z", "y"):
                return self._handle_ctrl_shortcut(low, bool(shift), clipboard_set)
        if key in ("ArrowLeft", "ArrowRight"):
            forward = (key == "ArrowRight")
            a, b = self.bounds()
            if (not shift) and (not ctrl) and a != b:
                self.move(b if forward else a, extend=False)
            else:
                self.move(self._adjacent(forward, bool(ctrl)), extend=bool(shift))
            return (True, False, False)
        if key in ("ArrowUp", "ArrowDown"):
            down = (key == "ArrowDown")
            if not self.multiline:
                self.move(len(self.value) if down else 0, extend=bool(shift))
                return (True, False, False)
            row = self.line_index()
            wish = self.lines[row].offset(self.caret) if self.wish_x is None else self.wish_x
            nxt_row = row + (1 if down else -1)
            if 0 <= nxt_row < len(self.lines):
                self.move(self.lines[nxt_row].target(wish), extend=bool(shift), row=nxt_row, wish_x=wish)
            else:
                self.move(len(self.value) if down else 0, extend=bool(shift), wish_x=wish)
            return (True, False, False)
        if key in ("Home", "End"):
            end = (key == "End")
            if ctrl:
                self.move(len(self.value) if end else 0, extend=bool(shift))
            else:
                row = self.line_index()
                ln = self.lines[row]
                self.move(ln.indices[-1] if end else ln.indices[0], extend=bool(shift), row=row)
            return (True, False, False)
        if key == "Delete":
            a, b = self.bounds()
            if a == b:
                other = self._adjacent(True, bool(ctrl))
                a, b = min(a, other), max(b, other)
            changed, rejected = self.replace(u"", cut=(a, b))
            return (True, changed, rejected)
        return (False, False, False)
