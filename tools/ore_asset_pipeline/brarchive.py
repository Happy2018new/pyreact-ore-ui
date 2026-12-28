"""Reusable reader for Bedrock 1.26.71 `.brarchive` binary resource archives.

Format verified via IDA Pro (`Minecraft.Windows.exe.i64`, `sub_144ED8830`):
  - 16-byte little-endian header:
      +0x00 uint64 magic   = 0x267052A0B125277D
      +0x08 uint32 count   = number of TOC entries
      +0x0C uint32 version = 1
  - `count` x 256-byte TOC entries immediately following header:
      +0x00 uint8  name_len (<= 0xF6)
      +0x01 char[] name     (UTF-8, `name_len` bytes)
      +0xF8 uint32 offset   (relative to `data_base = 16 + count * 256`)
      +0xFC uint32 size     (payload byte length)
  - Payload data region starting at `data_base`.
"""
from __future__ import annotations

import struct
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, Iterator, List, Optional, Tuple

BRARCHIVE_MAGIC = 0x267052A0B125277D
BRARCHIVE_VERSION = 1
HEADER_SIZE = 16
TOC_ENTRY_SIZE = 256
MAX_NAME_LEN = 0xF6
_HEADER_STRUCT = struct.Struct("<QII")
_ENTRY_TAIL_STRUCT = struct.Struct("<II")


class BrarchiveError(ValueError):
    """Raised when a `.brarchive` header, TOC, or payload range is malformed."""


@dataclass(frozen=True)
class BrarchiveEntry:
    """Single entry descriptor parsed from a `.brarchive` table of contents."""

    name: str
    rel_offset: int
    size: int
    abs_offset: int


class BrarchiveReader:
    """Strict, deterministic reader for `.brarchive` archive files."""

    def __init__(self, raw: bytes, source_label: str = "<memory>") -> None:
        self._raw = raw
        self.source_label = source_label
        self._entries: Dict[str, BrarchiveEntry] = {}
        self._parse()

    @classmethod
    def from_path(cls, path: Path) -> "BrarchiveReader":
        return cls(path.read_bytes(), source_label=str(path))

    def _parse(self) -> None:
        raw = self._raw
        total_len = len(raw)
        if total_len < HEADER_SIZE:
            raise BrarchiveError(
                f"{self.source_label}: truncated header ({total_len} < {HEADER_SIZE} bytes)"
            )
        magic, count, version = _HEADER_STRUCT.unpack_from(raw, 0)
        if magic != BRARCHIVE_MAGIC:
            raise BrarchiveError(
                f"{self.source_label}: invalid magic 0x{magic:016x} "
                f"(expected 0x{BRARCHIVE_MAGIC:016x})"
            )
        if version != BRARCHIVE_VERSION:
            raise BrarchiveError(
                f"{self.source_label}: unsupported version {version} "
                f"(expected {BRARCHIVE_VERSION})"
            )
        data_base = HEADER_SIZE + count * TOC_ENTRY_SIZE
        if data_base > total_len:
            raise BrarchiveError(
                f"{self.source_label}: TOC exceeds archive size "
                f"({data_base} > {total_len} bytes for {count} entries)"
            )

        entries: Dict[str, BrarchiveEntry] = {}
        for idx in range(count):
            toc_off = HEADER_SIZE + idx * TOC_ENTRY_SIZE
            name_len = raw[toc_off]
            if name_len > MAX_NAME_LEN:
                raise BrarchiveError(
                    f"{self.source_label}: TOC entry {idx} name_len {name_len} > 0x{MAX_NAME_LEN:X}"
                )
            name = raw[toc_off + 1 : toc_off + 1 + name_len].decode("utf-8", errors="replace")
            rel_off, size = _ENTRY_TAIL_STRUCT.unpack_from(raw, toc_off + 0xF8)
            abs_off = data_base + rel_off
            if abs_off + size > total_len:
                raise BrarchiveError(
                    f"{self.source_label}: entry {name!r} payload [{abs_off}:{abs_off + size}] "
                    f"exceeds archive size {total_len}"
                )
            entries[name] = BrarchiveEntry(
                name=name,
                rel_offset=rel_off,
                size=size,
                abs_offset=abs_off,
            )
        self._entries = entries

    def __len__(self) -> int:
        return len(self._entries)

    def __contains__(self, name: str) -> bool:
        return name in self._entries

    def __iter__(self) -> Iterator[str]:
        return iter(sorted(self._entries.keys()))

    def __enter__(self) -> "BrarchiveReader":
        return self

    def __exit__(self, exc_type, exc, tb) -> None:
        return None

    def list_entries(self) -> List[BrarchiveEntry]:
        return [self._entries[k] for k in sorted(self._entries.keys())]

    def get_entry(self, name: str) -> BrarchiveEntry:
        return self._entries[name]

    def read_entry(self, name: str) -> bytes:
        entry = self._entries[name]
        return self._raw[entry.abs_offset : entry.abs_offset + entry.size]

    def read_all(self) -> Dict[str, bytes]:
        return {name: self.read_entry(name) for name in sorted(self._entries.keys())}


def read_brarchive(path: Path) -> Dict[str, bytes]:
    """Read all entries from a `.brarchive` file into a deterministically ordered dict."""
    return BrarchiveReader.from_path(path).read_all()


def load_pack_virtual_files(
    pack_dir: Path,
    prefix_filter: Optional[str] = None,
) -> Dict[str, Tuple[bytes, str]]:
    """Return `{virtual_rel_path: (payload_bytes, origin_label)}` for a Bedrock pack.

    Transparently merges entries from `pack_dir/__brarchive/**/*.brarchive` and
    loose files on disk, matching C++ `ResourcePack` resolution where loose files
    take precedence over archived copies.
    """
    result: Dict[str, Tuple[bytes, str]] = {}
    br_root = pack_dir / "__brarchive"
    if br_root.is_dir():
        for br_path in sorted(br_root.rglob("*.brarchive")):
            rel_dir = br_path.relative_to(br_root).with_suffix("").as_posix()
            if prefix_filter and not (
                rel_dir.startswith(prefix_filter) or prefix_filter.startswith(rel_dir)
            ):
                continue
            origin = "brarchive:" + br_path.relative_to(pack_dir).as_posix()
            for name, payload in read_brarchive(br_path).items():
                virt = f"{rel_dir}/{name}"
                if prefix_filter and not virt.startswith(prefix_filter):
                    continue
                result[virt] = (payload, origin)

    for loose_path in sorted(pack_dir.rglob("*")):
        if not loose_path.is_file() or "__brarchive" in loose_path.parts:
            continue
        virt = loose_path.relative_to(pack_dir).as_posix()
        if prefix_filter and not virt.startswith(prefix_filter):
            continue
        result[virt] = (loose_path.read_bytes(), "loose")

    return dict(sorted(result.items()))
