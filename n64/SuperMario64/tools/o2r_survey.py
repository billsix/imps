#!/usr/bin/env python3
"""Count the resources in an extracted ``.o2r`` archive by type and by top folder.

Reads the archive only; prints counts and sizes, never resource contents, so its output
holds no ROM data. Usage, from ``n64/SuperMario64/``::

    python3 tools/o2r_survey.py runDir/sm64.o2r

Each binary resource starts with libultraship's 64-byte header: byte order (1 byte),
custom flag (1), two unused bytes, the type as a four-character code (uint32), the
resource version (uint32) and the asset id (uint64). A resource whose first byte is
``<`` is XML; its root element names the type. The layout is
``libultraship/src/ship/resource/ResourceLoader.cpp`` (``ReadResourceInitDataBinary``).
"""

import collections
import struct
import sys
import xml.etree.ElementTree
import zipfile

HEADER_SIZE: int = 64


def type_of(data: bytes) -> str:
    """Return a resource's type: its four-character code, or its XML root's tag.

    Args:
        data: The whole resource as stored in the archive.

    Returns:
        The type code such as ``ODLT``, ``xml:<tag>`` for an XML resource, or
        ``short`` for a file too small to hold a header.
    """
    match data[:1]:
        case b"<":
            root: xml.etree.ElementTree.Element = xml.etree.ElementTree.fromstring(
                data.rstrip(b"\0"),
            )
            return f"xml:{root.tag}"
        case _ if len(data) < HEADER_SIZE:
            return "short"
        case _:
            little: bool = data[0] == 0
            code: int = struct.unpack("<I" if little else ">I", data[4:8])[0]
            return code.to_bytes(4, "big").decode("ascii", "replace")


def main(archive_path: str) -> None:
    """Print resource counts and sizes by type, then counts by top folder.

    Args:
        archive_path: Path to the ``.o2r`` archive.
    """
    counts: collections.Counter[str] = collections.Counter()
    sizes: collections.Counter[str] = collections.Counter()
    folders: collections.Counter[str] = collections.Counter()
    with zipfile.ZipFile(archive_path) as archive:
        for info in archive.infolist():
            if info.is_dir():
                continue
            kind: str = type_of(archive.read(info))
            counts[kind] += 1
            sizes[kind] += info.file_size
            folders[info.filename.split("/", 1)[0]] += 1
    print(f"{'type':<24} {'count':>7} {'bytes':>12}")
    for kind, count in counts.most_common():
        print(f"{kind:<24} {count:>7} {sizes[kind]:>12}")
    print()
    for folder, count in folders.most_common():
        print(f"{folder:<24} {count:>7}")


if __name__ == "__main__":
    main(sys.argv[1])
