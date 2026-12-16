#!/usr/bin/env python3
"""Export a model from an ``.o2r`` archive to glTF 2.0, and check the round trip.

The pilot of github.com/billsix/imps ``tasks/mario64-rom-data-to-open-formats.md``: it
shows that a model's geometry and textures survive a trip out to open formats and back
exactly. It reads the archive only. Write its output outside the repository: the
output is ROM-derived data, which is never committed.

Usage, from ``n64/SuperMario64/``::

    python3 tools/o2r_gltf.py export runDir/sm64.o2r \
        actors/star/star_seg3_dl_0302B7B0 OUT
    python3 tools/o2r_gltf.py check runDir/sm64.o2r OUT/model.gltf

``export`` walks the display list (and the lists it calls) the way libultraship's
interpreter does for Fast3D, collects each triangle with the vertex resource and
texture it uses, and writes ``model.gltf`` with a ``model.bin`` buffer and one PNG per
texture. ``check`` reads those files back, rebuilds every vertex resource's payload and
every texture's pixel bytes, and compares them, and the triangle list, with the archive.
It exits 1 on any difference.

Each vertex resource becomes accessors: ``POSITION`` (float from the int16 position),
``TEXCOORD_0`` (the texel coordinate over 32 times the texture size, exact in float32
for the power-of-two sizes the game uses), ``NORMAL`` or ``COLOR_0`` from the four
color/normal bytes, and three raw attributes that keep the Nintendo 64 fields exactly:
``_N64_TC``, ``_N64_CN`` and ``_N64_FLAG``. Render state (combiner, geometry mode,
texture tile settings) is not converted.
"""

import json
import pathlib
import struct
import sys
import zipfile
import zlib
from typing import Any

HEADER_SIZE: int = 64
VERTEX_SIZE: int = 16
# 128-bit commands: the opcode word is followed by another 64 bits.
EXPANDED: frozenset[int] = frozenset({0x20, 0x31, 0x32, 0x33, 0x35, 0x36, 0x42})
G_SETTIMG_OTR_HASH: int = 0x20
G_DL_OTR_HASH: int = 0x31
G_VTX_OTR_HASH: int = 0x32
F3D_TRI1: int = 0xBF
F3DEX_TRI2: int = 0xB1
F3D_ENDDL: int = 0xB8
F3D_SETGEOMETRYMODE: int = 0xB7
F3D_CLEARGEOMETRYMODE: int = 0xB6
G_LIGHTING: int = 0x00020000
RGBA16: int = 2

type Triangle = tuple[str | None, tuple[tuple[str, int], ...], bool]


def crc64(text: str) -> int:
    """Return libultraship's path hash: CRC-64/ECMA-182, initial all ones, no final xor.

    Args:
        text: The resource path.

    Returns:
        The 64-bit hash, as ``CRC64`` in ``libultraship/src/ship/utils/StrHash64.cpp``.
    """
    crc: int = 0xFFFFFFFFFFFFFFFF
    for byte in text.encode():
        crc ^= byte << 56
        for _bit in range(8):
            crc = ((crc << 1) ^ 0x42F0E1EBA9EA3693) if crc & (1 << 63) else crc << 1
            crc &= 0xFFFFFFFFFFFFFFFF
    return crc


class Archive:
    """An ``.o2r`` archive, read by path or by path hash."""

    def __init__(self, path: str) -> None:
        """Open the archive and index its paths by hash.

        Args:
            path: Path to the ``.o2r`` file.
        """
        self.zip: zipfile.ZipFile = zipfile.ZipFile(path)
        self.by_hash: dict[int, str] = {
            crc64(name): name for name in self.zip.namelist()
        }

    def payload(self, name: str) -> bytes:
        """Return a binary resource without its 64-byte header.

        Args:
            name: The resource path.

        Returns:
            The bytes after the header.
        """
        data: bytes = self.zip.read(name)
        if data[0] != 0:
            raise SystemExit(f"{name}: only little-endian resources are handled")
        return data[HEADER_SIZE:]


def commands(payload: bytes) -> list[tuple[int, int, int]]:
    """Split a display-list payload into commands, folding each 128-bit command's tail.

    Args:
        payload: A display-list resource without its header.

    Returns:
        ``(w0, w1, extra)`` per command, ``extra`` being the 64 bits after an expanded
        command (a path hash), else 0.
    """
    offset: int = 8  # the ucode byte, padded to 8
    found: list[tuple[int, int, int]] = []
    while True:
        w0, w1 = struct.unpack_from("<II", payload, offset)
        offset += 8
        opcode: int = w0 >> 24
        extra: int = 0
        if opcode in EXPANDED:
            high, low = struct.unpack_from("<II", payload, offset)
            offset += 8
            extra = (high << 32) | low
        found.append((w0, w1, extra))
        if opcode == F3D_ENDDL:
            return found


def walk(archive: Archive, root: str) -> list[Triangle]:
    """Run a display list's geometry commands and collect its triangles.

    Args:
        archive: The archive holding the list and what it refers to.
        root: The display list's resource path.

    Returns:
        Each triangle as (texture path or None, three (vertex resource, index) pairs,
        whether lighting was on), in drawing order.
    """
    slots: dict[int, tuple[str, int]] = {}
    state: dict[str, Any] = {"texture": None, "geometry": 0}
    triangles: list[Triangle] = []

    def run(name: str) -> None:
        for w0, w1, extra in commands(archive.payload(name)):
            match w0 >> 24:
                case 0x32:  # G_VTX_OTR_HASH: n vertices into slots v0..
                    count: int = (w0 >> 12) & 0xFF
                    first: int = ((w0 >> 1) & 0x7F) - count
                    source: str = archive.by_hash[extra]
                    for i in range(count):
                        slots[first + i] = (source, w1 // VERTEX_SIZE + i)
                case 0x20:  # G_SETTIMG_OTR_HASH
                    state["texture"] = archive.by_hash[extra]
                case 0x31:  # G_DL_OTR_HASH: call, or branch when bit 16 is set
                    run(archive.by_hash[extra])
                    if (w0 >> 16) & 0xFF:
                        return
                case 0xBF:  # Fast3D G_TRI1: indices times ten
                    triangles.append(
                        triangle([(w1 >> 16) & 0xFF, (w1 >> 8) & 0xFF, w1 & 0xFF], 10)
                    )
                case 0xB1:  # G_TRI2: indices times two
                    triangles.append(
                        triangle([(w0 >> 16) & 0xFF, (w0 >> 8) & 0xFF, w0 & 0xFF], 2)
                    )
                    triangles.append(
                        triangle([(w1 >> 16) & 0xFF, (w1 >> 8) & 0xFF, w1 & 0xFF], 2)
                    )
                case 0xB7:
                    state["geometry"] |= w1
                case 0xB6:
                    state["geometry"] &= ~w1
                case _:
                    pass  # render state: not converted by the pilot

    def triangle(raw: list[int], scale: int) -> Triangle:
        lit: bool = bool(state["geometry"] & G_LIGHTING)
        return (state["texture"], tuple(slots[i // scale] for i in raw), lit)

    run(root)
    return triangles


def decode_rgba16(payload: bytes) -> tuple[int, int, bytes]:
    """Decode a version-0 RGBA16 texture resource to 8-bit RGBA.

    Args:
        payload: The texture resource without its header.

    Returns:
        Width, height and the RGBA bytes.
    """
    kind, width, height, size = struct.unpack_from("<IIII", payload)
    if kind != RGBA16:
        raise SystemExit(f"texture type {kind} is not in the pilot (RGBA16 only)")
    pixels: bytes = payload[16 : 16 + size]
    out: bytearray = bytearray()
    for (value,) in struct.iter_unpack(">H", pixels):
        out += bytes(
            [
                *(
                    ((c << 3) | (c >> 2))
                    for c in ((value >> 11) & 31, (value >> 6) & 31, (value >> 1) & 31)
                ),
                255 if value & 1 else 0,
            ],
        )
    return width, height, bytes(out)


def encode_rgba16(rgba: bytes) -> bytes:
    """Encode 8-bit RGBA back to RGBA16 texel bytes.

    Args:
        rgba: Four bytes per pixel.

    Returns:
        Two big-endian bytes per pixel.
    """
    return b"".join(
        struct.pack(
            ">H",
            (r >> 3) << 11 | (g >> 3) << 6 | (b >> 3) << 1 | (1 if a >= 128 else 0),
        )
        for r, g, b, a in struct.iter_unpack("4B", rgba)
    )


def write_png(path: pathlib.Path, width: int, height: int, rgba: bytes) -> None:
    """Write 8-bit RGBA pixels as a PNG.

    Args:
        path: Where to write.
        width: Pixels per row.
        height: Rows.
        rgba: Four bytes per pixel, rows top first.
    """

    def chunk(kind: bytes, data: bytes) -> bytes:
        return (
            struct.pack(">I", len(data))
            + kind
            + data
            + struct.pack(">I", zlib.crc32(kind + data))
        )

    stride: int = width * 4
    rows: bytes = b"".join(
        b"\0" + rgba[y * stride : (y + 1) * stride] for y in range(height)
    )
    path.write_bytes(
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0))
        + chunk(b"IDAT", zlib.compress(rows))
        + chunk(b"IEND", b""),
    )


def read_png(path: pathlib.Path) -> tuple[int, int, bytes]:
    """Read an 8-bit RGBA PNG, undoing any of the five row filters.

    Args:
        path: The PNG file.

    Returns:
        Width, height and the RGBA bytes.
    """
    data: bytes = path.read_bytes()
    offset: int = 8
    idat: bytearray = bytearray()
    width: int = 0
    height: int = 0
    while offset < len(data):
        (length,) = struct.unpack_from(">I", data, offset)
        kind: bytes = data[offset + 4 : offset + 8]
        body: bytes = data[offset + 8 : offset + 8 + length]
        offset += 12 + length
        match kind:
            case b"IHDR":
                width, height, depth, color = struct.unpack_from(">IIBB", body)
                if (depth, color) != (8, 6):
                    raise SystemExit(f"{path}: only 8-bit RGBA PNGs are read")
            case b"IDAT":
                idat += body
            case _:
                pass  # ancillary chunks carry nothing the round trip needs
    raw: bytes = zlib.decompress(bytes(idat))
    stride: int = width * 4
    previous: bytearray = bytearray(stride)
    out: bytearray = bytearray()
    for y in range(height):
        kind_byte: int = raw[y * (stride + 1)]
        row: bytearray = bytearray(raw[y * (stride + 1) + 1 : (y + 1) * (stride + 1)])
        for x in range(stride):
            left: int = row[x - 4] if x >= 4 else 0
            up: int = previous[x]
            corner: int = previous[x - 4] if x >= 4 else 0
            match kind_byte:
                case 0:
                    add: int = 0
                case 1:
                    add = left
                case 2:
                    add = up
                case 3:
                    add = (left + up) // 2
                case 4:
                    guess: int = left + up - corner
                    add = min((left, up, corner), key=lambda v: abs(guess - v))
                case _:
                    raise SystemExit(f"{path}: unknown PNG filter {kind_byte}")
            row[x] = (row[x] + add) & 0xFF
        out += row
        previous = row
    return width, height, bytes(out)


def export(archive_path: str, root: str, out: pathlib.Path) -> None:
    """Write the display list's model as glTF 2.0 plus PNG textures.

    Args:
        archive_path: The ``.o2r`` archive.
        root: The display list's resource path.
        out: The output directory (outside the repository).
    """
    archive: Archive = Archive(archive_path)
    triangles: list[Triangle] = walk(archive, root)
    out.mkdir(parents=True, exist_ok=True)
    buffer: bytearray = bytearray()
    gltf: dict[str, Any] = {
        "asset": {"version": "2.0", "generator": "imps o2r_gltf.py"},
        "buffers": [],
        "bufferViews": [],
        "accessors": [],
        "images": [],
        "textures": [],
        "materials": [],
        "meshes": [{"primitives": []}],
        "nodes": [{"mesh": 0}],
        "scenes": [{"nodes": [0]}],
        "scene": 0,
        "extras": {"source": root},
    }
    texture_size: dict[str | None, tuple[int, int]] = {None: (1, 1)}
    material_of: dict[str | None, int] = {}

    def add(data: bytes, component: int, kind: str, count: int, **more: Any) -> int:
        while len(buffer) % 4:
            buffer.append(0)
        gltf["bufferViews"].append(
            {"buffer": 0, "byteOffset": len(buffer), "byteLength": len(data)}
        )
        buffer.extend(data)
        gltf["accessors"].append(
            {
                "bufferView": len(gltf["bufferViews"]) - 1,
                "componentType": component,
                "type": kind,
                "count": count,
                **more,
            },
        )
        return len(gltf["accessors"]) - 1

    for texture in dict.fromkeys(t for t, _, _ in triangles):
        if texture is not None:
            width, height, rgba = decode_rgba16(archive.payload(texture))
            image: str = texture.replace("/", "__") + ".png"
            write_png(out / image, width, height, rgba)
            texture_size[texture] = (width, height)
            gltf["images"].append({"uri": image, "name": texture})
            gltf["textures"].append({"source": len(gltf["images"]) - 1})
            gltf["materials"].append(
                {
                    "name": texture,
                    "pbrMetallicRoughness": {
                        "baseColorTexture": {"index": len(gltf["textures"]) - 1}
                    },
                },
            )
        else:
            gltf["materials"].append({"name": "untextured"})
        material_of[texture] = len(gltf["materials"]) - 1

    groups: dict[tuple[str | None, str, bool], list[tuple[int, int, int]]] = {}
    for texture, corners, lit in triangles:
        sources: set[str] = {name for name, _ in corners}
        if len(sources) != 1:
            raise SystemExit(
                f"a triangle spans vertex resources {sorted(sources)}; not in the pilot"
            )
        groups.setdefault((texture, corners[0][0], lit), []).append(
            tuple(i for _, i in corners)
        )

    for (texture, source, lit), faces in groups.items():
        payload: bytes = archive.payload(source)
        (count,) = struct.unpack_from("<I", payload)
        vertices: list[tuple[int, ...]] = list(
            struct.iter_unpack("<hhhHhhBBBB", payload[4 : 4 + count * VERTEX_SIZE])
        )
        width, height = texture_size[texture]
        positions: list[tuple[float, float, float]] = [
            (float(v[0]), float(v[1]), float(v[2])) for v in vertices
        ]
        attributes: dict[str, int] = {
            "POSITION": add(
                b"".join(struct.pack("<3f", *p) for p in positions),
                5126,
                "VEC3",
                count,
                min=[min(p[i] for p in positions) for i in range(3)],
                max=[max(p[i] for p in positions) for i in range(3)],
            ),
            "TEXCOORD_0": add(
                b"".join(
                    struct.pack("<2f", v[4] / (32 * width), v[5] / (32 * height))
                    for v in vertices
                ),
                5126,
                "VEC2",
                count,
            ),
            "_N64_TC": add(
                b"".join(struct.pack("<2h", v[4], v[5]) for v in vertices),
                5122,
                "VEC2",
                count,
            ),
            "_N64_CN": add(
                bytes(b for v in vertices for b in v[6:10]), 5121, "VEC4", count
            ),
            "_N64_FLAG": add(
                b"".join(struct.pack("<H", v[3]) for v in vertices),
                5123,
                "SCALAR",
                count,
            ),
        }
        if lit:
            normals: list[tuple[float, float, float]] = []
            for v in vertices:
                signed: list[int] = [b - 256 if b > 127 else b for b in v[6:9]]
                length: float = max(sum(c * c for c in signed) ** 0.5, 1.0)
                normals.append(
                    (signed[0] / length, signed[1] / length, signed[2] / length)
                )
            attributes["NORMAL"] = add(
                b"".join(struct.pack("<3f", *n) for n in normals), 5126, "VEC3", count
            )
        else:
            attributes["COLOR_0"] = add(
                bytes(b for v in vertices for b in v[6:10]),
                5121,
                "VEC4",
                count,
                normalized=True,
            )
        indices: int = add(
            b"".join(struct.pack("<3H", *f) for f in faces),
            5123,
            "SCALAR",
            3 * len(faces),
        )
        gltf["meshes"][0]["primitives"].append(
            {
                "attributes": attributes,
                "indices": indices,
                "material": material_of[texture],
                "extras": {"vertex_resource": source, "texture": texture, "lit": lit},
            },
        )

    (out / "model.bin").write_bytes(bytes(buffer))
    gltf["buffers"].append({"uri": "model.bin", "byteLength": len(buffer)})
    (out / "model.gltf").write_text(json.dumps(gltf, indent=1) + "\n")
    images: int = len(gltf["images"])
    print(
        f"{len(triangles)} triangles, {len(groups)} primitives, "
        f"{images} textures -> {out}",
    )


def check(archive_path: str, gltf_path: pathlib.Path) -> int:
    """Rebuild vertex payloads, textures and triangles from the glTF and compare.

    Args:
        archive_path: The ``.o2r`` archive the model came from.
        gltf_path: The exported ``model.gltf``.

    Returns:
        0 when everything matches, 1 otherwise.
    """
    archive: Archive = Archive(archive_path)
    gltf: dict[str, Any] = json.loads(gltf_path.read_text())
    buffer: bytes = (gltf_path.parent / gltf["buffers"][0]["uri"]).read_bytes()

    def read(index: int, fmt: str) -> list[tuple[Any, ...]]:
        accessor: dict[str, Any] = gltf["accessors"][index]
        view: dict[str, Any] = gltf["bufferViews"][accessor["bufferView"]]
        data: bytes = buffer[
            view["byteOffset"] : view["byteOffset"] + view["byteLength"]
        ]
        return list(struct.iter_unpack(fmt, data))

    failures: list[str] = []
    rebuilt: list[Triangle] = []
    for primitive in gltf["meshes"][0]["primitives"]:
        extras: dict[str, Any] = primitive["extras"]
        attributes: dict[str, int] = primitive["attributes"]
        positions: list[tuple[Any, ...]] = read(attributes["POSITION"], "<3f")
        raw_tc: list[tuple[Any, ...]] = read(attributes["_N64_TC"], "<2h")
        uv: list[tuple[Any, ...]] = read(attributes["TEXCOORD_0"], "<2f")
        cn: list[tuple[Any, ...]] = read(attributes["_N64_CN"], "<4B")
        flags: list[tuple[Any, ...]] = read(attributes["_N64_FLAG"], "<H")
        size: tuple[int, int] = (1, 1)
        if extras["texture"] is not None:
            size = struct.unpack_from("<II", archive.payload(extras["texture"]), 4)
        payload: bytes = struct.pack("<I", len(positions)) + b"".join(
            struct.pack("<hhhHhhBBBB", *(int(c) for c in p), f[0], *t, *c)
            for p, t, c, f in zip(positions, raw_tc, cn, flags, strict=True)
        )
        source: str = extras["vertex_resource"]
        original: bytes = archive.payload(source)
        if (
            payload != original[: len(payload)]
            or len(original) - len(payload) >= VERTEX_SIZE
        ):
            failures.append(f"{source}: vertex payload differs")
        if any(
            u * 32 * size[0] != t[0] or v * 32 * size[1] != t[1]
            for (u, v), t in zip(uv, raw_tc, strict=True)
        ):
            failures.append(
                f"{source}: TEXCOORD_0 does not map back to the texel coordinates"
            )
        faces: list[tuple[Any, ...]] = read(primitive["indices"], "<3H")
        rebuilt += [
            (extras["texture"], tuple((source, i) for i in face), extras["lit"])
            for face in faces
        ]

    for image in gltf["images"]:
        _width, _height, rgba = read_png(gltf_path.parent / image["uri"])
        payload = archive.payload(image["name"])
        (size,) = struct.unpack_from("<I", payload, 12)
        if encode_rgba16(rgba) != payload[16 : 16 + size]:
            failures.append(f"{image['name']}: texels differ")

    original_triangles: list[Triangle] = walk(archive, gltf["extras"]["source"])
    if sorted(rebuilt, key=repr) != sorted(original_triangles, key=repr):
        failures.append("the triangle list differs from the display list's")
    for failure in failures:
        print(f"DIFFERS: {failure}")
    primitives: int = len(gltf["meshes"][0]["primitives"])
    verdict: str = f"{len(failures)} differences" if failures else "all exact"
    print(
        f"checked {primitives} primitives, {len(gltf['images'])} textures, "
        f"{len(rebuilt)} triangles: {verdict}",
    )
    return 1 if failures else 0


def main(argv: list[str]) -> int:
    """Dispatch ``export`` or ``check``.

    Args:
        argv: The command-line arguments after the program name.

    Returns:
        The exit status.
    """
    match argv:
        case ["export", archive_path, root, out]:
            export(archive_path, root, pathlib.Path(out))
            return 0
        case ["check", archive_path, gltf_path]:
            return check(archive_path, pathlib.Path(gltf_path))
        case _:
            print(__doc__)
            return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
