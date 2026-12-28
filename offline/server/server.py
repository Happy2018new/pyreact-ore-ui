"""Offline Ore UI 9-Protocol Asset, .brarchive, Atlas, Localization & Harness Gateway Server.

Serves international Bedrock 1.26.71 Ore UI completely offline without launching the game:
  - /hbui/* & /ui/*     : Serves data/gui/dist/hbui/* with live atlas.json PNG cropping for all
                          662 atlas-only sprites, and rewrites CSS `ui://hbui/fonts/` URLs.
  - /pack/*             : Transparently serves loose files AND .brarchive entries across
                          editor / oreui / script_ui / vanilla* packs, plus synthesizes
                          `pack://styling/data-driven-style.css` (C++ 41 default DDUI tokens).
  - /id/*               : Deterministic world/screenshot/marketplace preview PNGs.
  - /qr/*               : Deterministic QR-style PNG honoring foregroundColor/backgroundColor.
  - /profile-img/*      : Deterministic Steve/Alex/player avatar PNGs.
  - /structure/*        : Editor structure preview fallback (textures/editor/Data-Empty.png).
  - /minimap/*          : Deterministic editor minimap preview PNG.
  - /geo-item/*         : Resolves vanilla item/block texture from .brarchive (fallback crisp icon).
  - /paperdoll/*        : Deterministic paperdoll preview PNG honoring width/height.
  - /api/lang/<loc>.json: Merged oreui + editor + vanilla .lang dictionary (zh_CN, en_US, ...).
  - /harness/<entry>    : Serves official hbui/*.html with cohtml_mock_engine.js injected before
                          the bundle script, enabling live offline rendering of all 6 entries.
  - /assets-static/*    : Serves offline/harness/* static files.
"""
import argparse
import hashlib
import io
import json
import mimetypes
import re
import struct
import threading
import urllib.parse
import wave
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from PIL import Image, ImageDraw

OFFLINE_ROOT = Path(__file__).resolve().parents[1]
REPO_ROOT = OFFLINE_ROOT.parent
DEFAULT_MC_ROOT = Path(r"D:\Program\Minecraft")
BRARCHIVE_MAGIC = 0x267052A0B125277D

# Verified C++ 41 default DDUI CSS tokens from sub_1479E50D0 (Minecraft.Windows.exe 1.26.71)
DDUI_DEFAULT_TOKENS = {
    "panelPaddingLeft": "0.4rem",
    "panelPaddingRight": "0.4rem",
    "panelBorderImageSource": 'url("/hbui/assets/neutral-elevated-control-panel-959f59be1463847c54aa.png")',
    "panelBorderImageSlice": "4 4 6 4 fill",
    "panelBorderTopWidth": "0.8rem",
    "panelBorderRightWidth": "0.8rem",
    "panelBorderBottomWidth": "1.2rem",
    "panelBorderLeftWidth": "0.8rem",
    "panelBorderImageWidth": "0.8rem 0.8rem 1.2rem 0.8rem",
    "panelBorderImageOutset": "0 0 0 0",
    "panelTextPaddingLeft": "1.2rem",
    "panelTextPaddingRight": "1.2rem",
    "panelTextMarginTop": "0",
    "panelClosePaddingTop": "1.8rem",
    "panelClosePaddingLeft": "0.8rem",
    "panelClosePaddingRight": "1.4rem",
    "panelCloseMarginTop": "0",
    "panelCloseMarginBottom": "0",
    "typographyParagraphOverflowWrap": "break-word",
    "typographyColor": "#ffffff",
    "typographyHoverableColor": "#EBEBEB",
    "typographyShadow": "0.2rem 0.2rem rgba(0, 0, 0, 0.4)",
    "typographyOverflowWrap": "break-word",
    "flexPaddingLeft": "2.4rem",
    "flexPaddingRight": "2.4rem",
    "formButtonPaddingLeft": "2.4rem",
    "formButtonPaddingRight": "2.4rem",
    "formButtonPaddingTop": "0.1rem",
    "formButtonPaddingBottom": "0.1rem",
    "formButtonHorizontalPaddingBetweenLeft": "0.1rem",
    "formButtonHorizontalPaddingBetweenRight": "0.1rem",
    "formDividerBorderBottomWidth": "0.2rem",
    "formDividerBorderBottomColor": "rgba(255, 255, 255, 0.1)",
    "formDividerBorderTopWidth": "0.2rem",
    "formDividerBorderTopColor": "rgba(0, 0, 0, 0.3)",
    "formDividerMarginTop": "1.2rem",
    "formDividerMarginBottom": "1.2rem",
    "formImagePaddingLeft": "2.4rem",
    "formImagePaddingRight": "2.4rem",
    "formImagePaddingTop": "0.1rem",
    "formImagePaddingBottom": "0.1rem",
}

CSS_SCHEME_RE = re.compile(r'url\(\s*(["\']?)(ui|pack)://([^"\')]+)\1\s*\)', re.I)

# Official FMOD FSB5 FADPCM predictor coefficients (bit-exact match verified against click.fsb & drawer_open.fsb)
FSB5_FREQ_TABLE = {
    1: 8000,
    2: 11000,
    3: 11025,
    4: 16000,
    5: 22050,
    6: 24000,
    7: 32000,
    8: 44100,
    9: 48000,
}
FADPCM_COEFS = (
    (0, 0),
    (60, 0),
    (122, 60),
    (115, 52),
    (98, 55),
    (0, 0),
    (0, 0),
    (0, 0),
)

# Verified Bedrock 1.26.71 sound_definitions.json mapping for Ore UI & Gameplay UI sound IDs
UI_SOUND_FSB_MAP = {
    "random.click": "sounds/random/click.fsb",
    "random.wood_click": "sounds/random/wood_click.fsb",
    "random.pop": "sounds/random/pop.fsb",
    "random.anvil_use": "sounds/random/anvil_use.fsb",
    "random.anvil_land": "sounds/random/anvil_land.fsb",
    "random.anvil_break": "sounds/random/anvil_break.fsb",
    "random.toast": "sounds/random/toast.fsb",
    "note.bass": "sounds/note/bass.fsb",
    "ui.drawer_open": "sounds/ui/drawer/drawer_open.fsb",
    "ui.drawer_close": "sounds/ui/drawer/drawer_close.fsb",
    "ui.hardcore_enable": "sounds/ui/hardcore/hardcore_enable.fsb",
    "ui.hardcore_disable": "sounds/ui/hardcore/hardcore_disable.fsb",
    "ui.hardcore_toggle_press": "sounds/fire/ignite.fsb",
    "ui.reject": "sounds/note/bass.fsb",
    "ui.toast_in": "sounds/random/toast_recipe_unlocking_in.fsb",
    "ui.toast_out": "sounds/random/toast_recipe_unlocking_out.fsb",
    "ui.loom.select_pattern": "sounds/ui/loom/select_pattern1.fsb",
    "ui.loom.take_result": "sounds/ui/loom/take_result1.fsb",
    "ui.stonecutter.take_result": "sounds/ui/stonecutter/cut1.fsb",
    "ui.cartography_table.take_result": "sounds/ui/cartography_table/drawmap1.fsb",
}


def decode_fsb5_to_wav(raw: bytes):
    """Pure-Python FMOD FSB5 (PCM8/PCM16/Mono+Stereo FADPCM) -> 16-bit PCM WAV decoder."""
    if len(raw) < 68 or raw[:4] != b"FSB5":
        return None
    _magic, ver, num_samples_entries, shdr_sz, name_sz, data_sz, mode = struct.unpack_from("<4sIIIIII", raw, 0)
    if num_samples_entries < 1:
        return None
    hdr_end = 60 if ver == 1 else 64
    if hdr_end + shdr_sz + name_sz > len(raw):
        return None
    val = struct.unpack_from("<Q", raw, hdr_end)[0]
    has_next = val & 1
    freq = FSB5_FREQ_TABLE.get((val >> 1) & 0xF, 44100)
    channels = ((val >> 5) & 1) + 1
    data_off = ((val >> 6) & 0x0FFFFFFF) * 16
    num_samples = (val >> 34) & 0x3FFFFFFF

    pos = hdr_end + 8
    shdr_end = hdr_end + shdr_sz
    while has_next and pos + 4 <= shdr_end:
        ch_hdr = struct.unpack_from("<I", raw, pos)[0]
        pos += 4
        has_next = ch_hdr & 1
        csz = (ch_hdr >> 1) & 0xFFFFFF
        ctype = (ch_hdr >> 25) & 0x7F
        cdata = raw[pos : pos + csz]
        pos += csz
        if ctype == 1 and csz >= 1:
            channels = cdata[0]
        elif ctype == 2 and csz >= 4:
            freq = struct.unpack_from("<I", cdata, 0)[0]

    data_start = hdr_end + shdr_sz + name_sz + data_off
    payload = raw[data_start : data_start + data_sz]

    if mode == 2:
        # Raw 16-bit signed LE PCM
        pcm_bytes = payload[: num_samples * channels * 2]
    elif mode == 1:
        # Raw 8-bit unsigned PCM -> 16-bit signed LE
        pcm_samples = [(b - 128) << 8 for b in payload[: num_samples * channels]]
        pcm_bytes = struct.pack(f"<{len(pcm_samples)}h", *pcm_samples)
    elif mode == 16:
        # FMOD FADPCM: 140 bytes per mono 256-sample frame; multi-channel interleaves 140-byte frames per channel
        frame_sz = 140
        total_frames = len(payload) // frame_sz
        block_sets = total_frames // channels
        pcm_out = bytearray()
        for blk in range(block_sets):
            ch_bufs = []
            for ch in range(channels):
                off = (blk * channels + ch) * frame_sz
                coefs, shifts, h1, h2 = struct.unpack_from("<IIhh", payload, off)
                ch_samples = []
                for i in range(8):
                    c1, c2 = FADPCM_COEFS[(coefs >> (i * 4)) & 0x7]
                    s_val = (shifts >> (i * 4)) & 0xF
                    shift_base = 6 + s_val
                    w_off = off + 12 + i * 16
                    for w in range(4):
                        word = struct.unpack_from("<I", payload, w_off + w * 4)[0]
                        for b in range(8):
                            nib = (word >> (b * 4)) & 0xF
                            if nib >= 8:
                                nib -= 16
                            sample = ((nib << shift_base) + h1 * c1 - h2 * c2) >> 6
                            if sample > 32767:
                                sample = 32767
                            elif sample < -32768:
                                sample = -32768
                            h2 = h1
                            h1 = sample
                            ch_samples.append(sample)
                ch_bufs.append(ch_samples)
            if channels == 1:
                pcm_out.extend(struct.pack("<256h", *ch_bufs[0]))
            else:
                interleaved = []
                for s_idx in range(256):
                    for ch in range(channels):
                        interleaved.append(ch_bufs[ch][s_idx])
                pcm_out.extend(struct.pack(f"<{len(interleaved)}h", *interleaved))
        max_bytes = num_samples * channels * 2
        pcm_bytes = bytes(pcm_out[:max_bytes]) if max_bytes > 0 else bytes(pcm_out)
    else:
        return None

    buf = io.BytesIO()
    with wave.open(buf, "wb") as wf:
        wf.setnchannels(channels)
        wf.setsampwidth(2)
        wf.setframerate(max(4000, min(freq, 96000)))
        wf.writeframes(pcm_bytes)
    return buf.getvalue()


def read_brarchive_toc(path: Path) -> dict:
    raw = path.read_bytes()
    if len(raw) < 16:
        return {}
    magic, count, version = struct.unpack_from("<QII", raw, 0)
    if magic != BRARCHIVE_MAGIC or version != 1:
        return {}
    data_base = 16 + count * 256
    toc = {}
    for i in range(count):
        off_toc = 16 + i * 256
        nlen = raw[off_toc]
        name = raw[off_toc + 1 : off_toc + 1 + nlen].decode("utf-8", errors="replace")
        rel_off, size = struct.unpack_from("<II", raw, off_toc + 0xF8)
        toc[name] = (data_base + rel_off, size)
    return toc


def parse_hex_color(val: str, default=(0, 0, 0, 255)):
    if not val:
        return default
    s = urllib.parse.unquote(val).strip().lstrip("#")
    if len(s) == 6:
        try:
            return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), 255)
        except ValueError:
            return default
    if len(s) == 8:
        try:
            return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), int(s[6:8], 16))
        except ValueError:
            return default
    return default


class OfflineAssetGateway:
    """Thread-safe cache of atlas crops, .brarchive indexes, CSS rewrites, and .lang tables."""

    def __init__(self, mc_root: Path):
        self.mc_root = mc_root.resolve()
        self.hbui_root = self.mc_root / "data" / "gui" / "dist" / "hbui"
        self.rp_root = self.mc_root / "data" / "resource_packs"
        self._lock = threading.Lock()
        self._atlas_index = {}  # "hbui/assets/foo.png" -> (sheet_path, (x,y,w,h))
        self._atlas_images = {}  # sheet_path -> PIL.Image RGBA
        self._atlas_png_cache = {}
        self._br_toc_cache = {}  # brarchive_path -> {name: (offset, size)}
        self._pack_order = []
        self._pack_uuid_map = {}
        self._lang_cache = {}
        self._css_cache = {}
        self._sound_wav_cache = {}
        self._sound_defs = None
        self._init_atlas()
        self._init_packs()

    def _init_atlas(self):
        atlas_json = self.hbui_root / "atlas.json"
        if not atlas_json.is_file():
            return
        sheets = json.loads(atlas_json.read_text(encoding="utf-8"))
        for sh in sheets:
            sheet_file = self.hbui_root / Path(sh["name"]).name
            if not sheet_file.is_file():
                continue
            for key, rect in sh.get("coordinates", {}).items():
                norm = key.lstrip("/")
                box = (rect["x"], rect["y"], rect["x"] + rect["width"], rect["y"] + rect["height"])
                self._atlas_index[norm] = (sheet_file, box)
                self._atlas_index["/" + norm] = (sheet_file, box)

    def _init_packs(self):
        # Match C++ pack priority order (sub_1413860B0) — higher-priority packs first
        preferred = ["editor", "editor-annotations", "script_ui", "oreui", "platform_gdk_pc"]
        versioned = sorted(
            [d.name for d in self.rp_root.iterdir() if d.is_dir() and d.name.startswith("vanilla_1.")],
            reverse=True,
        )
        tail = ["vanilla", "vanilla_base", "chemistry", "persona", "beta"]
        seen = set()
        for name in preferred + versioned + tail:
            p = self.rp_root / name
            if p.is_dir() and name not in seen:
                self._pack_order.append(p)
                seen.add(name)
                mpath = p / "manifest.json"
                if mpath.is_file():
                    try:
                        m = json.loads(mpath.read_text(encoding="utf-8", errors="replace"))
                        uid = (m.get("header") or {}).get("uuid", "").lower()
                        if uid:
                            self._pack_uuid_map[uid] = p
                            self._pack_uuid_map[uid.replace("-", "")] = p
                    except Exception:
                        pass

    def get_atlas_sprite_png(self, norm_path: str):
        key = norm_path.lstrip("/")
        if key not in self._atlas_index:
            return None
        with self._lock:
            if key in self._atlas_png_cache:
                return self._atlas_png_cache[key]
            sheet_file, box = self._atlas_index[key]
            im = self._atlas_images.get(sheet_file)
            if im is None:
                im = Image.open(sheet_file).convert("RGBA")
                self._atlas_images[sheet_file] = im
            crop = im.crop(box)
            buf = io.BytesIO()
            crop.save(buf, format="PNG", compress_level=1)
            data = buf.getvalue()
            self._atlas_png_cache[key] = data
            return data

    def read_hbui_resource(self, rel_path: str):
        """Serve path under gui/dist/ (e.g., hbui/assets/foo.png or hbui/index.css)."""
        clean = urllib.parse.unquote(rel_path).lstrip("/")
        if ".." in clean.split("/"):
            return None, None
        # 1. Atlas fast-path (matches C++ ui:// sub_1479C52A0)
        atlas_png = self.get_atlas_sprite_png(clean)
        if atlas_png is not None:
            return atlas_png, "image/png"
        # 2. Disk path under data/gui/dist/
        target = (self.mc_root / "data" / "gui" / "dist" / clean).resolve()
        if not target.is_file():
            # Also try under hbui/ directly if caller omitted hbui/ prefix
            alt = (self.hbui_root / clean).resolve()
            if alt.is_file():
                target = alt
            else:
                return None, None
        data = target.read_bytes()
        ctype = self._guess_mime(target.name)
        if target.suffix.lower() == ".css":
            data = self._rewrite_css(target, data)
        return data, ctype

    def _rewrite_css(self, path: Path, raw: bytes) -> bytes:
        with self._lock:
            if path in self._css_cache:
                return self._css_cache[path]
        txt = raw.decode("utf-8", errors="replace")
        # Rewrite ui://hbui/fonts/... -> /hbui/fonts/... and pack://... -> /pack/...
        def repl(m):
            q, scheme, rest = m.group(1), m.group(2).lower(), m.group(3).lstrip("/")
            if scheme == "ui":
                return f"url({q}/{rest}{q})"
            return f"url({q}/pack/{rest}{q})"
        rewritten = CSS_SCHEME_RE.sub(repl, txt).encode("utf-8")
        with self._lock:
            self._css_cache[path] = rewritten
        return rewritten

    def read_pack_resource(self, pack_path: str, pack_id: str = ""):
        clean = urllib.parse.unquote(pack_path).lstrip("/")
        if ".." in clean.split("/"):
            return None, None
        # Dynamic DDUI stylesheet synthesis (C++ sub_1479C76A0 -> sub_1479D64C0)
        # Scoped strictly to DDUI form containers so .gameplay retains official light-panel defaults.
        if clean == "styling/data-driven-style.css":
            decls = "\n".join(f"  --{k}: {v};" for k, v in DDUI_DEFAULT_TOKENS.items())
            css = (
                ".modalForm, .ddui-defaults, .ddui-style-id-default, "
                ".ddui-style-id-minecraft_default, .default {\n"
                f"{decls}\n"
                "}\n"
            )
            return css.encode("utf-8"), "text/css; charset=utf-8"

        packs = self._pack_order
        if pack_id:
            uid = pack_id.lower().strip()
            matched = self._pack_uuid_map.get(uid) or self._pack_uuid_map.get(uid.replace("-", ""))
            if matched is not None:
                packs = [matched]

        candidates = [clean]
        if "." not in Path(clean).name:
            candidates.extend([clean + ".png", clean + ".tga", clean + ".jpg", clean + ".gif"])

        for pdir in packs:
            for cand in candidates:
                # 1. Loose file
                fpath = pdir / cand
                if fpath.is_file():
                    return self._encode_pack_asset(fpath.name, fpath.read_bytes())
                # 2. .brarchive lookup (C++ PackAccessStrategy)
                data = self._read_from_brarchive(pdir, cand)
                if data is not None:
                    return self._encode_pack_asset(cand, data)
        return None, None

    def _read_from_brarchive(self, pack_dir: Path, rel_path: str):
        parent = Path(rel_path).parent.as_posix()
        fname = Path(rel_path).name
        if not parent or parent == ".":
            return None
        br_path = pack_dir / "__brarchive" / (parent + ".brarchive")
        if not br_path.is_file():
            return None
        with self._lock:
            toc = self._br_toc_cache.get(br_path)
            if toc is None:
                toc = read_brarchive_toc(br_path)
                self._br_toc_cache[br_path] = toc
        entry = toc.get(fname)
        if entry is None:
            return None
        offset, size = entry
        with br_path.open("rb") as f:
            f.seek(offset)
            return f.read(size)

    def _encode_pack_asset(self, filename: str, data: bytes):
        ext = Path(filename).suffix.lower()
        if ext == ".tga":
            try:
                with Image.open(io.BytesIO(data)) as im:
                    buf = io.BytesIO()
                    im.convert("RGBA").save(buf, format="PNG")
                    return buf.getvalue(), "image/png"
            except Exception:
                pass
        return data, self._guess_mime(filename)

    def get_lang_dict(self, locale: str) -> dict:
        loc = re.sub(r"[^A-Za-z0-9_-]", "", locale or "zh_CN") or "zh_CN"
        with self._lock:
            if loc in self._lang_cache:
                return self._lang_cache[loc]
        merged = {}
        # Load lower priority -> higher priority so oreui overrides vanilla, and target locale overrides en_US
        lang_order = ["en_US"] if loc == "en_US" else ["en_US", loc]
        pack_names = ["vanilla", "vanilla_1.26.70", "editor", "editor-annotations", "oreui"]
        for lcode in lang_order:
            for pname in pack_names:
                lp = self.rp_root / pname / "texts" / f"{lcode}.lang"
                if not lp.is_file():
                    continue
                for line in lp.read_text(encoding="utf-8", errors="replace").splitlines():
                    if not line or line.lstrip().startswith("#") or "=" not in line:
                        continue
                    k, v = line.split("=", 1)
                    # Strip Bedrock inline .lang trailing comments (#...)
                    if "\t#" in v:
                        v = v.split("\t#", 1)[0]
                    merged[k.strip()] = v.rstrip()
        with self._lock:
            self._lang_cache[loc] = merged
        return merged

    def synthesize_qr_png(self, payload: str, fg_hex: str, bg_hex: str) -> bytes:
        fg = parse_hex_color(fg_hex, (0, 0, 0, 255))
        bg = parse_hex_color(bg_hex, (255, 255, 255, 255))
        n = 25
        im = Image.new("RGBA", (n, n), bg)
        px = im.load()
        digest = hashlib.sha256(payload.encode("utf-8")).digest()
        # Finder squares (7x7 at 3 corners)
        for ox, oy in ((0, 0), (n - 7, 0), (0, n - 7)):
            for dy in range(7):
                for dx in range(7):
                    if dy in (0, 6) or dx in (0, 6) or (2 <= dx <= 4 and 2 <= dy <= 4):
                        px[ox + dx, oy + dy] = fg
        for y in range(n):
            for x in range(n):
                if (x < 8 and y < 8) or (x >= n - 8 and y < 8) or (x < 8 and y >= n - 8):
                    continue
                bit = (digest[(x * 7 + y * 13) % len(digest)] >> ((x + y) % 8)) & 1
                if bit:
                    px[x, y] = fg
        buf = io.BytesIO()
        im.resize((125, 125), Image.NEAREST).save(buf, format="PNG")
        return buf.getvalue()

    def synthesize_avatar_png(self, seed: str, w: int = 64, h: int = 64) -> bytes:
        digest = hashlib.sha256((seed or "steve").encode("utf-8")).digest()
        # Crisp 8x8 Steve-style Minecraft face scaled nearest-neighbor
        im = Image.new("RGBA", (8, 8), (198, 150, 114, 255))
        px = im.load()
        hair = (45 + digest[0] % 60, 30 + digest[1] % 40, 20 + digest[2] % 35, 255)
        eye = (60 + digest[3] % 80, 60 + digest[4] % 120, 140 + digest[5] % 100, 255)
        for x in range(8):
            px[x, 0] = hair
            px[x, 1] = hair
        px[0, 2] = hair
        px[7, 2] = hair
        px[1, 4] = (255, 255, 255, 255)
        px[2, 4] = eye
        px[5, 4] = eye
        px[6, 4] = (255, 255, 255, 255)
        px[3, 5] = (156, 110, 82, 255)
        px[4, 5] = (156, 110, 82, 255)
        for x in range(2, 6):
            px[x, 6] = (110, 66, 46, 255)
        buf = io.BytesIO()
        im.resize((max(16, min(w, 256)), max(16, min(h, 256))), Image.NEAREST).save(buf, format="PNG")
        return buf.getvalue()

    def synthesize_world_thumb_png(self, seed: str, w: int = 320, h: int = 180) -> bytes:
        clean_seed = urllib.parse.unquote(seed or "0").strip().lstrip("/")
        # 16:9 unstretched achievement banners: composite crisp 1:1 vanilla item icon centered in 320x180 dark Ore UI frame
        if clean_seed.startswith("ach-item-"):
            item_name = clean_seed[len("ach-item-"):]
            digest = hashlib.sha256(item_name.encode("utf-8")).digest()
            bg_top = (28 + digest[0] % 24, 34 + digest[1] % 28, 46 + digest[2] % 34, 255)
            bg_bot = (18 + digest[3] % 16, 22 + digest[4] % 18, 28 + digest[5] % 22, 255)
            im = Image.new("RGBA", (w, h), bg_top)
            draw = ImageDraw.Draw(im)
            for y in range(h):
                t = y / max(1, h - 1)
                c = tuple(int(bg_top[i] * (1 - t) + bg_bot[i] * t) for i in range(3)) + (255,)
                draw.line([(0, y), (w, y)], fill=c)
            # Subtle inner tile frame
            draw.rectangle([10, 10, w - 11, h - 11], outline=(255, 255, 255, 35), width=2)
            icon_png = self.synthesize_geo_item_png(item_name, 112, 112)
            with Image.open(io.BytesIO(icon_png)).convert("RGBA") as ic:
                im.alpha_composite(ic, ((w - ic.width) // 2, (h - ic.height) // 2))
            buf = io.BytesIO()
            im.save(buf, format="PNG")
            return buf.getvalue()

        # Try vanilla CreateNewProject thumbnails first for realistic Minecraft look
        names = [
            "textures/ui/CreateNewProject.png",
            "textures/ui/CreateNewProject-Flat.png",
            "textures/ui/CreateNewProject-Void.png",
        ]
        idx = int(hashlib.sha256(clean_seed.encode("utf-8")).hexdigest()[:4], 16) % len(names)
        data, ctype = self.read_pack_resource(names[idx])
        if data is not None and ctype == "image/png":
            return data
        im = Image.new("RGBA", (w, h), (108, 166, 232, 255))
        draw = ImageDraw.Draw(im)
        draw.rectangle([0, int(h * 0.58), w, h], fill=(92, 145, 58, 255))
        draw.rectangle([0, int(h * 0.72), w, h], fill=(121, 85, 58, 255))
        buf = io.BytesIO()
        im.save(buf, format="PNG")
        return buf.getvalue()

    def synthesize_geo_item_png(self, item_name: str, w: int = 50, h: int = 50) -> bytes:
        clean = urllib.parse.unquote(item_name or "").strip().lstrip("/")
        short = clean.split(":")[-1].replace(" ", "_")
        aliases = {
            "torch": "textures/blocks/torch_on.png",
            "quartz_block": "textures/blocks/quartz_block_side.png",
            "redstone_lamp": "textures/blocks/redstone_lamp_off.png",
            "oak_planks": "textures/blocks/planks_oak.png",
            "planks": "textures/blocks/planks_oak.png",
            "crafting_table": "textures/blocks/crafting_table_front.png",
            "furnace": "textures/blocks/furnace_front_off.png",
            "cobblestone": "textures/blocks/cobblestone.png",
            "stone": "textures/blocks/stone.png",
            "obsidian": "textures/blocks/obsidian.png",
            "glowstone": "textures/blocks/glowstone.png",
            "beacon": "textures/blocks/beacon.png",
            "grass_block": "textures/blocks/grass_side_carried.png",
            "grass": "textures/blocks/grass_side_carried.png",
            "bookshelf": "textures/blocks/bookshelf.png",
            "chest": "textures/blocks/chest_front.png",
            "shulker_box": "textures/blocks/shulker_top_purple.png",
            "purple_shulker_box": "textures/blocks/shulker_top_purple.png",
            "shulker_shell": "textures/items/shulker_shell.png",
            "enchanted_book": "textures/items/book_enchanted.png",
            "book": "textures/items/book_normal.png",
            "golden_apple": "textures/items/apple_golden.png",
            "cooked_beef": "textures/items/beef_cooked.png",
            "firework_rocket": "textures/items/fireworks.png",
            "totem_of_undying": "textures/items/totem.png",
            "elytra": "textures/items/elytra.png",
            "iron_ingot": "textures/items/iron_ingot.png",
            "gold_ingot": "textures/items/gold_ingot.png",
            "netherite_ingot": "textures/items/netherite_ingot.png",
            "redstone": "textures/items/redstone_dust.png",
            "lapis_lazuli": "textures/items/dye_powder_blue.png",
            "ender_pearl": "textures/items/ender_pearl.png",
            "blaze_rod": "textures/items/blaze_rod.png",
            "experience_bottle": "textures/items/experience_bottle.png",
            "white_banner": "textures/items/banner_pattern.png",
        }
        if short:
            candidates = []
            if short in aliases:
                candidates.append(aliases[short])
            candidates.extend([
                "textures/items/" + short + ".png",
                "textures/blocks/" + short + ".png",
                "textures/blocks/" + short + "_side.png",
                "textures/blocks/" + short + "_top.png",
            ])
            for cand in candidates:
                data, ctype = self.read_pack_resource(cand)
                if data is not None and ctype == "image/png":
                    try:
                        with Image.open(io.BytesIO(data)) as im:
                            buf = io.BytesIO()
                            im.convert("RGBA").resize((max(16, min(w, 256)), max(16, min(h, 256))), Image.NEAREST).save(buf, format="PNG")
                            return buf.getvalue()
                    except Exception:
                        return data
        # Fallback crisp isometric block icon
        im = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
        draw = ImageDraw.Draw(im)
        draw.polygon([(16, 4), (28, 10), (16, 16), (4, 10)], fill=(122, 189, 73, 255))
        draw.polygon([(4, 10), (16, 16), (16, 28), (4, 22)], fill=(134, 96, 67, 255))
        draw.polygon([(28, 10), (16, 16), (16, 28), (28, 22)], fill=(102, 72, 49, 255))
        buf = io.BytesIO()
        im.resize((max(16, min(w, 256)), max(16, min(h, 256))), Image.NEAREST).save(buf, format="PNG")
        return buf.getvalue()

    def synthesize_paperdoll_png(self, w: int = 128, h: int = 192) -> bytes:
        w = max(16, min(w or 128, 512))
        h = max(16, min(h or 192, 512))
        im = Image.new("RGBA", (16, 32), (0, 0, 0, 0))
        draw = ImageDraw.Draw(im)
        # Head
        draw.rectangle([4, 2, 11, 9], fill=(198, 150, 114, 255))
        draw.rectangle([4, 2, 11, 4], fill=(66, 42, 26, 255))
        draw.point([(6, 6), (9, 6)], fill=(65, 76, 178, 255))
        # Torso (cyan shirt)
        draw.rectangle([4, 10, 11, 20], fill=(0, 174, 174, 255))
        # Arms
        draw.rectangle([1, 10, 3, 14], fill=(0, 158, 158, 255))
        draw.rectangle([1, 15, 3, 20], fill=(198, 150, 114, 255))
        draw.rectangle([12, 10, 14, 14], fill=(0, 158, 158, 255))
        draw.rectangle([12, 15, 14, 20], fill=(198, 150, 114, 255))
        # Legs
        draw.rectangle([4, 21, 7, 30], fill=(64, 58, 138, 255))
        draw.rectangle([8, 21, 11, 30], fill=(54, 49, 120, 255))
        buf = io.BytesIO()
        im.resize((w, h), Image.NEAREST).save(buf, format="PNG")
        return buf.getvalue()

    def get_sound_definitions(self) -> dict:
        """Merge official Bedrock sound_definitions.json across all packs (loose + sounds.brarchive)."""
        with self._lock:
            if self._sound_defs is not None:
                return self._sound_defs
        merged = {}
        # Lowest priority -> highest priority so newer packs override older vanilla definitions
        for pack_dir in reversed(self._pack_order):
            raw = None
            loose = pack_dir / "sounds" / "sound_definitions.json"
            if loose.is_file():
                raw = loose.read_bytes()
            else:
                raw = self._read_from_brarchive(pack_dir, "sounds/sound_definitions.json")
            if not raw:
                continue
            try:
                text = raw.decode("utf-8", errors="replace")
                # Strip // comments if present in Bedrock JSON
                text = re.sub(r"(?m)^\s*//.*$", "", text)
                obj = json.loads(text)
                defs = obj.get("sound_definitions", obj) if isinstance(obj, dict) else {}
                if not isinstance(defs, dict):
                    continue
                for sid, entry in defs.items():
                    if not isinstance(entry, dict):
                        continue
                    cat = str(entry.get("category", "ui")).lower()
                    sounds_arr = entry.get("sounds") or []
                    first_fsb = None
                    vol = 1.0
                    vol_explicit = False
                    pitch = 1.0
                    for s_item in sounds_arr:
                        if isinstance(s_item, str):
                            first_fsb = s_item if s_item.endswith(".fsb") else s_item + ".fsb"
                            break
                        if isinstance(s_item, dict) and s_item.get("name"):
                            nm = str(s_item["name"])
                            first_fsb = nm if nm.endswith(".fsb") else nm + ".fsb"
                            if "volume" in s_item and isinstance(s_item["volume"], (int, float)):
                                vol = float(s_item["volume"])
                                vol_explicit = True
                            if "pitch" in s_item and isinstance(s_item["pitch"], (int, float)):
                                pitch = float(s_item["pitch"])
                            break
                    # Apply realistic Bedrock UI bus attenuation matching real game loudness
                    if vol_explicit:
                        effective_gain = round(min(0.45, max(0.08, vol * 0.80)), 3)
                    elif cat in ("record", "neutral", "block"):
                        effective_gain = 0.22
                    else:
                        effective_gain = 0.26
                    merged[sid.lower()] = {
                        "category": cat,
                        "volume": vol,
                        "volume_explicit": vol_explicit,
                        "pitch": pitch,
                        "effective_gain": effective_gain,
                        "fsb_path": first_fsb,
                    }
            except Exception:
                continue
        with self._lock:
            self._sound_defs = merged
        return merged

    def get_ui_sound_config(self) -> dict:
        """Return sound_definitions.json subset for UI & Ore UI sound IDs."""
        defs = self.get_sound_definitions()
        out = {}
        ui_keys = set(UI_SOUND_FSB_MAP.keys())
        for k, v in defs.items():
            if k in ui_keys or k.startswith("ui.") or k.startswith("random.") or k == "note.bass":
                out[k] = v
        return out

    def get_sound_wav(self, sound_id: str):
        """Resolve a Bedrock sound ID (e.g. random.click, ui.drawer_open) to real decoded WAV bytes."""
        key = urllib.parse.unquote(sound_id).strip().lower()
        if not key or ".." in key or "/" in key or "\\" in key:
            return None
        with self._lock:
            if key in self._sound_wav_cache:
                return self._sound_wav_cache[key]

        candidates = []
        defs = self.get_sound_definitions()
        if key in defs and defs[key].get("fsb_path"):
            candidates.append(defs[key]["fsb_path"])
        if key in UI_SOUND_FSB_MAP and UI_SOUND_FSB_MAP[key] not in candidates:
            candidates.append(UI_SOUND_FSB_MAP[key])
        parts = key.split(".")
        if len(parts) >= 2:
            candidates.append("sounds/" + "/".join(parts) + ".fsb")
            candidates.append("sounds/" + "/".join(parts[:-1]) + "/" + parts[-1] + "1.fsb")
            candidates.append("sounds/" + parts[0] + "/" + "_".join(parts[1:]) + ".fsb")
            candidates.append("sounds/" + "/".join(parts) + ".ogg")

        wav_bytes = None
        for rel in candidates:
            for pack_dir in self._pack_order:
                fp = (pack_dir / rel).resolve()
                raw = None
                if fp.is_file():
                    raw = fp.read_bytes()
                else:
                    raw = self._read_from_brarchive(pack_dir, rel)
                if raw:
                    if rel.lower().endswith(".fsb"):
                        wav_bytes = decode_fsb5_to_wav(raw)
                    elif rel.lower().endswith(".wav"):
                        wav_bytes = raw
                    if wav_bytes:
                        break
            if wav_bytes:
                break

        with self._lock:
            if wav_bytes:
                self._sound_wav_cache[key] = wav_bytes
        return wav_bytes

    def build_harness_html(self, entry_name: str, query_params: dict) -> bytes:
        allowed = {
            "index.html",
            "gameplay.html",
            "gameplay-react.html",
            "gameplay-solid.html",
            "editor-menu.html",
            "editor-project.html",
        }
        if entry_name not in allowed:
            return None
        raw_html = (self.hbui_root / entry_name).read_text(encoding="utf-8", errors="replace")
        boot_cfg = {
            "entry": entry_name,
            "route": query_params.get("route", [None])[0],
            "locale": query_params.get("locale", ["zh_CN"])[0],
            "guiScale": float(query_params.get("guiScale", ["3"])[0]),
            "inputMethod": int(query_params.get("inputMethod", ["2"])[0]),
            "animations": query_params.get("animations", ["1"])[0] != "0",
            "sound": query_params.get("sound", ["1"])[0] != "0",
            "inGame": query_params.get("inGame", ["0"])[0] == "1",
            "preset": query_params.get("preset", ["default"])[0],
        }
        inject = (
            f"<script>window.__OREUI_OFFLINE_CONFIG__ = {json.dumps(boot_cfg, ensure_ascii=False)};</script>"
            '<script src="/harness-static/mock_data.js"></script>'
            '<script src="/harness-static/cohtml_mock_engine.js"></script>'
            '<link rel="stylesheet" href="/harness-static/cohtml_compat.css">'
        )
        patched = raw_html
        if "<html>" in patched:
            patched = patched.replace("<html>", f'<html data-ore-entry="{entry_name}">', 1)
        elif "<html " in patched:
            patched = patched.replace("<html ", f'<html data-ore-entry="{entry_name}" ', 1)
        # Inject right after <head> so mock engine, URL shims & cohtml_compat.css exist BEFORE defer bundle executes
        if "<head>" in patched:
            patched = patched.replace("<head>", "<head>" + inject, 1)
        else:
            patched = inject + patched
        return patched.encode("utf-8")

    @staticmethod
    def _guess_mime(filename: str) -> str:
        ext = Path(filename).suffix.lower()
        overrides = {
            ".js": "application/javascript; charset=utf-8",
            ".css": "text/css; charset=utf-8",
            ".html": "text/html; charset=utf-8",
            ".json": "application/json; charset=utf-8",
            ".png": "image/png",
            ".jpg": "image/jpeg",
            ".jpeg": "image/jpeg",
            ".gif": "image/gif",
            ".svg": "image/svg+xml",
            ".webm": "video/webm",
            ".ttf": "font/ttf",
            ".otf": "font/otf",
            ".woff2": "font/woff2",
        }
        if ext in overrides:
            return overrides[ext]
        mt, _ = mimetypes.guess_type(filename)
        return mt or "application/octet-stream"


def make_handler(gateway: OfflineAssetGateway, harness_dir: Path, dist_dir: Path):
    class Handler(BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"

        def log_message(self, fmt, *args):
            # Keep stdout clean; errors still print via log_error
            pass

        def _send(self, code: int, data: bytes, ctype: str, extra_headers=None):
            self.send_response(code)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Access-Control-Allow-Origin", "*")
            has_cc = bool(extra_headers and any(k.lower() == "cache-control" for k in extra_headers))
            if not has_cc:
                self.send_header("Cache-Control", "no-store, must-revalidate")
            if extra_headers:
                for k, v in extra_headers.items():
                    self.send_header(k, v)
            self.end_headers()
            self.wfile.write(data)

        def do_OPTIONS(self):
            self.send_response(204)
            self.send_header("Access-Control-Allow-Origin", "*")
            self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
            self.send_header("Access-Control-Allow-Headers", "*")
            self.end_headers()

        def do_GET(self):
            parsed = urllib.parse.urlsplit(self.path)
            path = parsed.path
            qs = urllib.parse.parse_qs(parsed.query)

            # 1. Health & inventory API
            if path == "/api/health":
                payload = json.dumps({
                    "ok": True,
                    "mc_root": str(gateway.mc_root),
                    "atlas_sprites_indexed": len(gateway._atlas_index) // 2,
                    "packs_indexed": len(gateway._pack_order),
                }).encode("utf-8")
                return self._send(200, payload, "application/json; charset=utf-8")

            if path == "/api/inventory/summary":
                inv_dir = REPO_ROOT / "docs" / "inventory"
                out = {}
                for name in ("assets", "elements_t1", "screens_t2"):
                    p = inv_dir / f"{name}.json"
                    if p.is_file():
                        out[name] = json.loads(p.read_text(encoding="utf-8")).get("summary", {})
                return self._send(200, json.dumps(out, ensure_ascii=False).encode("utf-8"), "application/json; charset=utf-8")

            if path.startswith("/api/inventory/"):
                fname = path[len("/api/inventory/"):].lstrip("/")
                if fname in ("assets.json", "elements_t1.json", "screens_t2.json", "protocol_schema.json"):
                    p = REPO_ROOT / "docs" / "inventory" / fname
                    if p.is_file():
                        return self._send(200, p.read_bytes(), "application/json; charset=utf-8")
                return self._send(404, b'{"error":"inventory not found"}', "application/json")

            if path == "/api/sound-config.json":
                cfg = gateway.get_ui_sound_config()
                return self._send(
                    200,
                    json.dumps(cfg, ensure_ascii=False).encode("utf-8"),
                    "application/json; charset=utf-8",
                    {"Cache-Control": "public, max-age=3600"},
                )

            if path.startswith("/api/lang/") and path.endswith(".json"):
                loc = path[len("/api/lang/"):-5]
                lang_map = gateway.get_lang_dict(loc)
                return self._send(200, json.dumps(lang_map, ensure_ascii=False).encode("utf-8"), "application/json; charset=utf-8")

            if path.startswith("/api/sound/"):
                sid = path[len("/api/sound/"):].lstrip("/")
                wav_data = gateway.get_sound_wav(sid)
                if wav_data is not None:
                    return self._send(
                        200,
                        wav_data,
                        "audio/wav",
                        {"Cache-Control": "public, max-age=3600"},
                    )
                return self._send(404, b"sound not found", "text/plain")

            # 2. Official hbui Harness HTML injector
            if path.startswith("/harness/"):
                entry = path[len("/harness/"):].lstrip("/") or "index.html"
                html = gateway.build_harness_html(entry, qs)
                if html is not None:
                    return self._send(200, html, "text/html; charset=utf-8")
                return self._send(404, b"Unknown harness entry", "text/plain")

            # 3. Harness static scripts
            if path.startswith("/harness-static/"):
                rel = path[len("/harness-static/"):].lstrip("/")
                fp = (harness_dir / rel).resolve()
                if fp.is_file() and str(fp).startswith(str(harness_dir.resolve())):
                    return self._send(200, fp.read_bytes(), gateway._guess_mime(fp.name))
                return self._send(404, b"Not found", "text/plain")

            # 4. 9 C++ URL schemes mapped to HTTP paths
            if path.startswith("/hbui/") or path.startswith("/ui/"):
                rel = path[len("/ui/"):] if path.startswith("/ui/") else path.lstrip("/")
                data, ctype = gateway.read_hbui_resource(rel)
                if data is not None:
                    extra = {}
                    if ctype == "image/gif":
                        extra["Image-Origin"] = "TopLeft"
                    # Content-hashed binary assets & fonts from Minecraft install are immutable;
                    # cache them so browser doesn't re-decode 4K atlas sprites on every route switch,
                    # while keeping HTML/JS/CSS strictly no-store.
                    if (
                        "/assets/" in path
                        or "/fonts/" in path
                        or (ctype and (ctype.startswith("image/") or ctype.startswith("font/")))
                    ):
                        extra["Cache-Control"] = "public, max-age=3600"
                    return self._send(200, data, ctype, extra or None)
                return self._send(404, b"hbui asset not found", "text/plain")

            if path.startswith("/pack/"):
                rel = path[len("/pack/"):]
                pack_id = qs.get("packId", [""])[0]
                data, ctype = gateway.read_pack_resource(rel, pack_id)
                if data is not None:
                    return self._send(200, data, ctype)
                return self._send(404, b"pack asset not found", "text/plain")

            if path.startswith("/id/"):
                seed = path[len("/id/"):]
                return self._send(200, gateway.synthesize_world_thumb_png(seed), "image/png")

            if path.startswith("/qr/"):
                seed = path[len("/qr/"):]
                fg = qs.get("foregroundColor", ["#000000"])[0]
                bg = qs.get("backgroundColor", ["#ffffff"])[0]
                return self._send(200, gateway.synthesize_qr_png(seed, fg, bg), "image/png")

            if path.startswith("/profile-img/"):
                seed = path[len("/profile-img/"):]
                return self._send(200, gateway.synthesize_avatar_png(seed), "image/png")

            if path.startswith("/structure/"):
                data, ctype = gateway.read_pack_resource("textures/editor/Data-Empty.png")
                if data is not None:
                    return self._send(200, data, ctype)
                return self._send(200, gateway.synthesize_world_thumb_png("structure", 128, 128), "image/png")

            if path.startswith("/minimap/"):
                return self._send(200, gateway.synthesize_world_thumb_png("minimap:" + path, 256, 256), "image/png")

            if path.startswith("/geo-item/"):
                item = path[len("/geo-item/"):]
                w = int(float(qs.get("width", ["50"])[0] or 50))
                h = int(float(qs.get("height", ["50"])[0] or 50))
                return self._send(200, gateway.synthesize_geo_item_png(item, w, h), "image/png")

            if path.startswith("/paperdoll/"):
                w = int(float(qs.get("width", ["128"])[0] or 128))
                h = int(float(qs.get("height", ["192"])[0] or 192))
                return self._send(200, gateway.synthesize_paperdoll_png(w, h), "image/png")

            # 5. Built Vite Workbench app (if built under offline/dist)
            if dist_dir.is_dir():
                rel = path.lstrip("/") or "index.html"
                fp = (dist_dir / rel).resolve()
                if fp.is_file() and str(fp).startswith(str(dist_dir.resolve())):
                    return self._send(200, fp.read_bytes(), gateway._guess_mime(fp.name))
                idx = dist_dir / "index.html"
                if idx.is_file():
                    return self._send(200, idx.read_bytes(), "text/html; charset=utf-8")

            return self._send(404, b"Not found (start Vite dev server or build offline/dist)", "text/plain")

    return Handler


def main():
    parser = argparse.ArgumentParser(description="Offline Ore UI 9-Protocol Gateway Server")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=4173)
    parser.add_argument("--mc-root", type=Path, default=DEFAULT_MC_ROOT)
    args = parser.parse_args()

    gateway = OfflineAssetGateway(args.mc_root)
    handler = make_handler(gateway, OFFLINE_ROOT / "harness", OFFLINE_ROOT / "dist")
    server = ThreadingHTTPServer((args.host, args.port), handler)
    print(
        json.dumps({
            "listening": f"http://{args.host}:{args.port}",
            "mc_root": str(gateway.mc_root),
            "atlas_sprites": len(gateway._atlas_index) // 2,
            "packs": len(gateway._pack_order),
        }),
        flush=True,
    )
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
