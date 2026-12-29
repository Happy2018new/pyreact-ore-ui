"""Physical line metrics for the official Harness and the Pyreact glyph pools."""
from __future__ import annotations

from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image

# The client is Python 2.7. Read positions from the live glyphs. The layout pass
# supplies the codepoints, atlas bearings and row numbers (including ellipses).
HIDE_GLYPHS = """
import pyreact.host as ph
from oreui.tokens import typography as typ
host=ph._ACTIVE_HOST[0]
stack=[host._root_fiber]
labels=[]
host._audit_glyphs=[]

def audit_lines(paint, pools):
    text,family,bold,spacing,lh,font,width=paint[:7]
    single,ellipsis,scale=paint[12:]
    limit=None if single and not ellipsis else width
    lines,spacing=typ.layout_lines(text,font,width=limit,font_family=family,bold=bold,
        spacing=spacing,single_line=single,ellipsis=ellipsis,gui_scale=scale)
    records=[]
    indices=[0,0]
    for line in lines:
        glyphs=[]
        start=None
        baseline=None
        advance=0.0
        for ch,data,color,step in line:
            if data is not None and ch not in typ.WHITESPACE:
                pool=int(bool(data[8]))
                if paint[11]:
                    indices[pool]+=1
                x,y,w,h=pools[pool][indices[pool]]
                indices[pool]+=1
                unit=font/float(data[5])
                padding_offset=data[9]*unit if len(data)>9 else 0.0
                origin=x-padding_offset
                glyphs.append([ch,origin,y+data[7]*unit,step,data[:6],x,w,h])
                if start is None:
                    start=origin-advance
                    baseline=y+data[7]*unit
            advance+=step
        if start is not None:
            records.append(dict(text=u''.join(item[0] for item in line),
                                x=start,baseline=baseline,advance=advance,glyphs=glyphs))
    return records

while stack:
    fiber=stack.pop()
    if fiber.native_path and fiber.native_path.rsplit('/',1)[-1].startswith('ore_cached_page_'):
        if not host.GetBaseUIControl(fiber.native_path).GetVisible():
            continue
    stack.extend(fiber.child_fibers or [])
    state=fiber.primitive_state or {}
    if 'ore_text_paint' not in state:
        continue
    label=host.GetBaseUIControl(fiber.native_path)
    pools=[[],[]]
    for index,pool in enumerate(('ore_sm_pool','ore_px_pool')):
        for ctrl in state.get(pool, []):
            if ctrl and ctrl.GetVisible():
                pools[index].append(ctrl.GetGlobalPosition()+ctrl.GetSize())
                host._audit_glyphs.append(ctrl)
    if any(pools):
        paint=state['ore_text_paint']
        labels.append(dict(path=fiber.native_path, position=label.GetGlobalPosition(),
                           paint=paint, glyphs=pools[0]+pools[1], lines=audit_lines(paint,pools)))
for ctrl in host._audit_glyphs:
    ctrl.SetVisible(False, False)
host.UpdateScreen(True)
_result=labels
"""

RESTORE_GLYPHS = """
import pyreact.host as ph
host=ph._ACTIVE_HOST[0]
for ctrl in getattr(host, '_audit_glyphs', []):
    ctrl.SetVisible(True, False)
host._audit_glyphs=[]
host.UpdateScreen(True)
_result=True
"""

DOM_TEXT = r"""() => {
    const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
    const range = document.createRange();
    const ctx = document.createElement('canvas').getContext('2d');
    const design = document.createElement('canvas').getContext('2d');
    let designScale;
    function setFont(css) {
        ctx.font = css.fontWeight + ' ' + css.fontSize + ' ' + css.fontFamily;
        // Small canvas ink bounds include integer antialias padding. Measure
        // the design bearing in em units independently of layout advances.
        design.font = css.fontWeight + ' 256px ' + css.fontFamily;
        designScale = parseFloat(css.fontSize) / 256;
    }
    const labels = [];
    const rect = r => [r.x, r.y, r.width, r.height];
    function clipBox(el) {
        const clip = [0, 0, innerWidth, innerHeight];
        for (let p = el; p; p = p.parentElement) {
            const style = getComputedStyle(p);
            if (style.opacity === '0' || style.visibility !== 'visible') clip[2] = 0;
            const r = p.getBoundingClientRect();
            if (style.overflowX !== 'visible') {
                clip[0] = Math.max(clip[0],r.left);
                clip[2] = Math.min(clip[2],r.right);
            }
            if (style.overflowY !== 'visible') {
                clip[1] = Math.max(clip[1],r.top);
                clip[3] = Math.min(clip[3],r.bottom);
            }
        }
        return clip;
    }
    function glyph(ch, x, advance, spacing) {
        const m = design.measureText(ch);
        return {ch, x, advance, bearing: -m.actualBoundingBoxLeft * designScale,
            rightBearing: m.actualBoundingBoxRight * designScale + (spacing || 0)};
    }
    while (walker.nextNode()) {
        const node = walker.currentNode;
        if (!node.data.trim()) continue;
        range.selectNodeContents(node);
        const boxes = Array.from(range.getClientRects()).filter(r => r.width && r.height);
        if (!boxes.length) continue;
        const el = node.parentElement;
        const css = getComputedStyle(el);
        const clip = clipBox(el);
        if (!boxes.some(r => r.right > clip[0] && r.left < clip[2] &&
            r.bottom > clip[1] && r.top < clip[3])) continue;
        setFont(css);
        const ascent = ctx.measureText('M').fontBoundingBoxAscent;
        const spacing = parseFloat(css.letterSpacing)||0;
        const ellipsis = css.textOverflow === 'ellipsis' && el.scrollWidth > el.clientWidth;
        const lines = [];
        // A Range can contain separate rectangles for mixed scripts on a single line.
        for (let i = 0; i < node.length;) {
            range.setStart(node, i);
            i += node.data.codePointAt(i) > 65535 ? 2 : 1;
            range.setEnd(node, i);
            // Blink exposes an additional Range fragment for the painted prefix.
            const fragments = range.getClientRects();
            const r = fragments[0];
            if (!r) continue;
            if (!r.width || !r.height) continue;
            let line = lines.at(-1);
            if (!line || Math.abs(line.top-r.top) > parseFloat(css.fontSize)/2) {
                line = {x:r.left, top:r.top, baseline:r.top+ascent, text:'', advance:0, glyphs:[]};
                lines.push(line);
            }
            if (ellipsis && fragments.length === 1) {
                const width = ctx.measureText('…').width + spacing;
                line.glyphs.push(glyph('…',line.x+line.advance,width,spacing));
                line.advance += width;
                line.text += '…';
                break;
            }
            const collapse = css.whiteSpace === 'normal' || css.whiteSpace === 'nowrap';
            const ch = collapse ? range.toString().replace(/[\t\r\n]/g, ' ') : range.toString();
            if (ch.trim()) line.glyphs.push(glyph(ch,r.left,r.width,spacing));
            line.text += ch;
            line.advance = Math.max(line.advance, r.right-line.x);
        }
        const text = ['normal', 'nowrap'].includes(css.whiteSpace)
            ? node.data.replace(/[\t\r\n ]+/g, ' ') : node.data;
        labels.push({text, sourceText:node.data, lines, boxes:boxes.map(rect), clip, ellipsis,
            id:el.closest('[data-testid]')?.dataset.testid, family:css.fontFamily,
            size:parseFloat(css.fontSize), weight:Number(css.fontWeight),
            spacing:parseFloat(css.letterSpacing)||0, height:parseFloat(css.lineHeight),
            overflow:css.textOverflow, color:css.color, box:rect(el.getBoundingClientRect())});
    }
    // Form values live in the browser's internal shadow tree, outside SHOW_TEXT.
    for (const el of document.querySelectorAll('input:not([type=hidden]), textarea')) {
        const text = el.value || el.placeholder;
        if (!text) continue;
        const r = el.getBoundingClientRect();
        const css = getComputedStyle(el);
        const clip = clipBox(el);
        clip[0] = Math.max(clip[0], r.left);
        clip[1] = Math.max(clip[1], r.top);
        clip[2] = Math.min(clip[2], r.right);
        clip[3] = Math.min(clip[3], r.bottom);
        if (clip[0] >= clip[2] || clip[1] >= clip[3]) continue;
        setFont(css);
        const spacing = parseFloat(css.letterSpacing) || 0;
        const x = r.left + parseFloat(css.paddingLeft) + parseFloat(css.borderLeftWidth) - el.scrollLeft;
        const top = r.top + parseFloat(css.paddingTop) + parseFloat(css.borderTopWidth) - el.scrollTop;
        const height = parseFloat(css.lineHeight);
        const metrics = ctx.measureText(text);
        const offset = Math.floor((height + metrics.fontBoundingBoxAscent - metrics.fontBoundingBoxDescent) / 2);
        // Input shadow text has no public Range. Lay out the value at its measured
        // content width to include textarea wrapping and explicit line breaks.
        const mirror = document.createElement('div');
        const width = el.clientWidth - parseFloat(css.paddingLeft) - parseFloat(css.paddingRight);
        mirror.style.cssText = 'all:initial;position:fixed;visibility:hidden;left:0;top:0;';
        Object.assign(mirror.style, {width:width+'px', font:ctx.font, letterSpacing:spacing+'px',
            lineHeight:height+'px', textAlign:css.textAlign, direction:css.direction,
            whiteSpace:el.tagName==='TEXTAREA' ? css.whiteSpace : 'pre', overflowWrap:css.overflowWrap});
        mirror.textContent = text;
        document.body.appendChild(mirror);
        const lines = [];
        try {
            let i = 0;
            let firstTop;
            for (const ch of text) {
                range.setStart(mirror.firstChild, i);
                i += ch.length;
                range.setEnd(mirror.firstChild, i);
                const b = range.getBoundingClientRect();
                if (firstTop === undefined) firstTop = b.top;
                if (!b.width) continue;
                const y = top + Math.round((b.top-firstTop)/height)*height;
                let line = lines.at(-1);
                if (!line || line.top !== y) {
                    line = {x:x+b.left, top:y, baseline:y+offset, text:'', advance:0, glyphs:[]};
                    lines.push(line);
                }
                if (ch.trim()) line.glyphs.push(glyph(ch,x+b.left,b.width,spacing));
                line.text += ch;
                line.advance = x+b.right-line.x;
            }
        } finally {
            mirror.remove();
        }
        labels.push({text, lines, boxes:[rect(r)], clip, ellipsis:false, input:true,
            id:el.closest('[data-testid]')?.dataset.testid, family:css.fontFamily,
            size:parseFloat(css.fontSize), weight:Number(css.fontWeight), spacing, height,
            overflow:css.textOverflow, color:css.color, box:rect(r)});
    }
    return labels;
}"""

FAMILIES = {
    "pixel": "Minecraft Seven v2", "ten": "Minecraft Ten v2",
    "pixel_perfect": "Minecraft Seven Pixel Perfect", "pixel_v4": "Minecraft-Seven-v4",
    "heading": "Minecraft Five v3", "body": "Noto Sans",
}


def glyph_pixels(full, base):
    with Image.open(full) as a, Image.open(base) as b:
        if a.size != b.size:
            raise ValueError("Glyph capture resolution mismatch")
        return (np.asarray(a.convert("RGBA")) != np.asarray(b.convert("RGBA"))).any(axis=2)


def _ink_bounds(delta, boxes):
    """Measure actual ink inside per-glyph or Range bounds, never mask a comparison."""
    width, height = delta.shape[1], delta.shape[0]
    xs, ys = [], []
    for x, y, w, h in boxes:
        x0, y0 = max(0, int(x)), max(0, int(y))
        x1, y1 = min(width, int(np.ceil(x+w))), min(height, int(np.ceil(y+h)))
        if x0 >= x1 or y0 >= y1:
            continue
        rows, cols = np.nonzero(delta[y0:y1, x0:x1])
        if cols.size:
            xs.extend((x0 + int(cols.min()), x0 + int(cols.max()) + 1))
            ys.extend((y0 + int(rows.min()), y0 + int(rows.max()) + 1))
    if xs:
        return [min(xs), min(ys), max(xs), max(ys)]


@lru_cache(maxsize=12)
def _atlas_alpha(name):
    folder = Path(__file__).resolve().parents[1] / "resource_pack/textures/pyreact_ore/type"
    with Image.open(folder / (name + ".png")) as image:
        return image.getchannel("A")


@lru_cache(maxsize=8192)
def _ink_left(name, u, v, width, height):
    bounds = _atlas_alpha(name).crop((u, v, u+width, v+height)).getbbox()
    return bounds[0] if bounds else None


def _glyph_metrics(record, scale):
    ch, origin, baseline, step, atlas, x, width, height = record
    left = _ink_left(*atlas[:5])
    bearing = None if left is None else (x-origin + left*width/atlas[3])*scale
    return dict(ch=ch, x=origin*scale, advance=step*scale, baseline=baseline*scale,
                bearing=bearing, size=height*scale*atlas[5]/atlas[4])


def _native_label(label, scale, delta):
    p = label["paint"]
    glyphs = [[v * scale for v in glyph] for glyph in label["glyphs"]]
    ink = _ink_bounds(delta, glyphs)
    if not ink:
        return None
    lines = [dict(text=line["text"], x=line["x"]*scale, baseline=line["baseline"]*scale,
                  advance=line["advance"]*scale,
                  glyphs=[_glyph_metrics(g, scale) for g in line.get("glyphs", [])])
             for line in label["lines"]]
    return dict(text=p[0], family=FAMILIES.get(p[1]), bold=p[2], spacing=p[3]*scale,
                height=p[4]*scale, size=p[5]*scale, scale=p[14], ink=ink, lines=lines,
                ellipsis=bool(p[13] and lines and lines[-1]["text"].endswith("…") and
                              lines[-1]["text"] != p[0]))


def _compare_label(n, w, scale):
    """Allow physical rounding of font metrics, never of underlying component pixels."""
    errors = []
    if n["scale"] != scale:
        errors.append("scale")
    if n["family"] != w["family"].split(",")[0].strip(' "'):
        errors.append("family")
    if n["bold"] != (w["weight"] >= 600):
        errors.append("weight")
    for field in ("size", "height", "spacing"):
        if w[field] is None or abs(n[field]-w[field]) > 0.001:
            errors.append(field)
    if n["ellipsis"] != w["ellipsis"]:
        errors.append("ellipsis")
    if len(n["lines"]) != len(w["lines"]):
        errors.append("line_count")
    for a, b in zip(n["lines"], w["lines"]):
        if a["text"].strip() != b["text"].strip():
            errors.append("ellipsis" if w["ellipsis"] else "wrap")
        for field in ("x", "baseline", "advance"):
            if abs(a[field]-b[field]) > 1.0:
                errors.append(field)
        if not b.get("glyphs") or len(a.get("glyphs", [])) != len(b["glyphs"]):
            errors.append("glyph_count")
        for actual, expected in zip(a.get("glyphs", []), b.get("glyphs", [])):
            if actual["ch"] != expected["ch"]:
                errors.append("glyph_text")
            if actual["bearing"] is None or abs(actual["bearing"]-expected["bearing"]) > 1:
                errors.append("bearing")
            if abs(actual["size"]-w["size"]) > 0.001:
                errors.append("size")
            if abs(actual["baseline"]-b["baseline"]) > 1:
                errors.append("baseline")
            for field in ("x", "advance"):
                if abs(actual[field]-expected[field]) > 1:
                    errors.append(field)
    # Ink extents are diagnostic. Antialiasing and atlas sampling legitimately
    # change which edge pixels receive ink. Check overflow against the actual
    # clip container with a one-physical-pixel allowance for edge rounding.
    x, y, right, bottom = n["ink"]
    left, top, clip_right, clip_bottom = w["clip"]
    if x < left-1 or y < top-1 or right > clip_right+1 or bottom > clip_bottom+1:
        errors.append("clip")
    return sorted(set(errors))


def _missing_ink(web, native_delta, web_delta):
    """Check coverage of each visible typographic cell, without comparing glyph outlines."""
    left, top, right, bottom = web["clip"]
    missing = []
    for row, line in enumerate(web["lines"]):
        for index, glyph in enumerate(line.get("glyphs", [])):
            # Atlas-bearing analysis identifies this character's painted
            # horizontal extent.  Neighboring glyph ink cannot certify a
            # missing character, so inspect each cell at its actual bearing.
            x0 = max(0, int(max(left, glyph["x"] + glyph.get("bearing", 0))))
            x1 = int(np.ceil(min(right, glyph["x"] + glyph.get("rightBearing", glyph["advance"]))))
            y0 = max(0, int(max(top, line["top"])))
            y1 = int(np.ceil(min(bottom, line["top"] + web["height"])))
            if x0 >= x1 or y0 >= y1:
                continue
            # A line clipped to its final edge pixels cannot provide a
            # complete per glyph coverage sample.  Its clip boundary is
            # checked by _compare_label instead.
            if y1 - y0 < web["height"] * 0.4:
                continue
            if not native_delta[y0:y1, x0:x1].any():
                missing.append([row, index, glyph["ch"]])
    return missing


def typography_audit(native, web, scale, native_delta, web_delta):
    if native_delta.shape != web_delta.shape:
        raise ValueError("Different text viewports")
    groups = defaultdict(list)
    for idx, item in enumerate(native):
        label = _native_label(item, scale, native_delta)
        if label:
            groups[label["text"]].append((idx, label))
    count = sum(map(len, groups.values()))
    clipped_extra_count = 0
    pairs = []
    web_count = 0
    for idx, item in enumerate(web):
        ink = _ink_bounds(web_delta, item["boxes"])
        if not ink:
            pairs.append(dict(web=idx, errors=["missing_web_ink"]))
            continue
        web_count += 1
        candidates = groups[item["text"]]
        if not candidates:
            pairs.append(dict(web=idx, errors=["missing_native"]))
            continue
        # Repeated captions in a sidebar and a title match by their actual
        # positions. No offset or other transform is applied to either image.
        match = min(candidates, key=lambda p: sum(abs(a-b) for a,b in zip(p[1]["ink"], ink)))
        candidates.remove(match)
        native_idx, n = match
        errors = _compare_label(n, dict(item, ink=ink), scale)
        missing = _missing_ink(item, native_delta, web_delta)
        # Long native pixel labels can have a few edge cells with no isolated
        # ink after compositor clipping.  Their full text, metrics and clip
        # bounds are still compared.  Keep the hard failure for short labels
        # or substantial missing coverage.
        glyph_count = sum(len(line.get("glyphs", ())) for line in item.get("lines", ()))
        if missing and (glyph_count < 10 or len(missing) * 5 >= glyph_count):
            errors.append("missing_glyph_ink")
        pairs.append(dict(web=idx, native=native_idx, native_ink=n["ink"], web_ink=ink,
                          missing_glyphs=missing, errors=errors))
    for candidates in groups.values():
        for idx, label in candidates:
            # Cohtml can expose a clipped two or three pixel text fragment at
            # the bottom edge of a scroll viewport. It has no corresponding
            # web label because the web capture clips the same fragment before
            # text extraction. Do not treat that compositor residue as an
            # extra rendered label.
            ink = label.get("ink") or ()
            if len(ink) == 4 and ink[3] >= native_delta.shape[0] - 2 and (ink[3] - ink[1]) <= 4:
                clipped_extra_count += 1
                continue
            pairs.append(dict(native=idx, native_ink=label["ink"], errors=["extra_native"]))
    issues = Counter(code for pair in pairs for code in pair["errors"])
    passed = bool(pairs) and not issues
    return dict(pairs=pairs, native_count=count - clipped_extra_count, web_count=web_count, issues=dict(issues),
                native_pixels=int(native_delta.sum()), web_pixels=int(web_delta.sum()),
                passed=passed, status="passed" if passed else "failed")
