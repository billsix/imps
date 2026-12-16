# Reference: Moving Super Mario 64's data into open formats (glTF, PNG, Lua)

> **Provenance:** authored 2026-12-16 from the checkout as it stood in the sandbox:
> Ghostship `49c5312a` plus the older patch series, libultraship `c151cc91` (with its
> book markers) and Torch `4c8ef537`. That is older than the carrier's pin `aefb89b8`
> (`n64/SuperMario64/fetch.sh`); `fetch.sh` and `apply.sh` had not been re-run there.
> The data is the maintainer's own extracted `runDir/sm64.o2r` (17,441 resources).
> Anchors are files and named functions; re-verify the binary layouts below at
> `aefb89b8` before relying on them there. Part of the mario64 set: map at
> [`README.md`](README.md). Produced by
> `tasks/archive/mario64/2026/12/16/mario64-rom-data-to-open-formats.md`.

## TL;DR

Ghostship already separates the engine from the ROM's data: Torch extracts the ROM into
`sm64.o2r`, and libultraship loads its resources by path. The engine does not need the
ROM's formats, only the archive's. So moving the data into open formats is a converter
problem, not an engine rewrite, for everything except the parts of the game that are
written as C (level scripts, behaviors, Mario).

The pilot proved both kinds of round trip on real data, with no change to the game:

- **Models → glTF 2.0 + PNG → back:** 3,504 of the archive's 3,737 display lists come
  back exact (vertex resources byte-identical, triangles identical, RGBA16 texels
  identical). The rest are listed under "What the pilot does not cover".
- **Level scripts → Lua → C:** all 33 `Ghostship/levels/*/script.c` files come back
  token-identical (the compiler sees the same program), 1,220 object and warp lines.

**Copyright boundary:** the converters are committed; their output is not. Anything
extracted from the ROM stays on the maintainer's machine, as `sm64.o2r` does.

## What the archive holds

`n64/SuperMario64/tools/o2r_survey.py runDir/sm64.o2r` counts resources by type (it
prints no contents). Each resource is a 64-byte header (byte order, a custom flag, the
type as a little-endian fourCC, a version, an id) and a payload. The type codes are in
`Torch/src/factories/ResourceType.h`.

| Type | Count | What it is | Open format |
| -- | -: | -- | -- |
| OVTX | 8,461 | Vertex arrays: int16 position, flag, int16 texel coords, 4 color/normal bytes | glTF accessors |
| ODLT | 3,737 | Fast3D display lists (draw commands) | glTF meshes + materials |
| OTEX | 1,908 | Textures: type, size, N64 texel bytes | PNG |
| LGTS | 1,100 | Ambient + directional lights | glTF `KHR_lights_punctual`, or material data |
| OBLB | 832 | Blobs (geo layouts and other bytecode) | Lua or JSON per kind |
| ANIM | 433 | Skeletal animations | glTF animations |
| COL | 225 | Collision meshes and surface types | glTF mesh + extras |
| AIFC / BANK / SEQC | 219 / 38 / 35 | Samples, instrument banks, music sequences | WAV / SF2 / MIDI |
| SDLG / DICT | 170 / 1 | Dialog text | Lua or JSON |
| AARR / GARR | 98 / 6 | Arrays of other resources | follows its contents |
| MOVT / MOVQ | 56 / 24 | Moving textures (water, lava) | Lua |
| MACO | 42 | Macro-object lists (coins, trees placed by level) | Lua |
| TRAJ | 28 | Trajectories (paths) | Lua |
| PNT / PNTD | 16 / 6 | Paintings | glTF + Lua |
| OMTX | 2 | Matrices | glTF node transforms |

By folder: levels 10,654, actors 4,696, textures 1,096, texts 294, sound 293, assets
217, bin 189. What is **not** in the archive is C: level scripts
(`Ghostship/levels/*/script.c`), behaviors (`src/game/behaviors/`), and Mario's action
code (`src/game/mario_actions_*.c`). `hardcoded-vs-data-driven.md` explains which is
which.

## How the pilot reads a model

`n64/SuperMario64/tools/o2r_gltf.py` follows libultraship's own readers:

- **Display lists** (`DisplayListFactory.cpp`, `ResourceFactoryBinaryDisplayListV0`): a
  ucode byte padded to 8, then 64-bit commands until the ucode's end opcode. Seven
  opcodes are 128-bit (`G_SETTIMG_OTR_HASH` 0x20, `G_DL_OTR_HASH` 0x31, `G_VTX_OTR_HASH`
  0x32, `G_MARKER` 0x33, `G_BRANCH_Z_OTR` 0x35, `G_MTX_OTR` 0x36, `G_MOVEMEM_OTR` 0x42):
  their second 64 bits are the 64-bit hash of the resource path they refer to.
- **The path hash** is `CRC64` in `libultraship/src/ship/utils/StrHash64.cpp`:
  CRC-64/ECMA-182, initial value all ones, no final inversion. Hashing every archive
  path once turns each reference back into a path.
- **Vertices** (`VertexFactory.cpp`): a uint32 count, then 16 bytes each. A
  `G_VTX_OTR_HASH` command's first word holds the count and the slot it loads into; its
  `w1` is a byte offset into the resource.
- **Triangles:** Fast3D `G_TRI1` (0xBF) stores slot indices times ten; `G_TRI2` (0xB1)
  times two (`gfx_tri1_handler_f3d` in `interpreter.cpp`).
- **Textures** (`TextureFactory.cpp`): version 0 is type, width, height, size, then
  texel bytes. The pilot decodes type 2 (RGBA16, 5-5-5-1, big-endian).

In glTF each vertex resource becomes one primitive per texture: `POSITION`, `TEXCOORD_0`
(the texel coordinate over 32 × the texture size, exact in float32 for power-of-two
sizes), `NORMAL` when lighting is on or `COLOR_0` when it is off, and three raw
attributes (`_N64_TC`, `_N64_CN`, `_N64_FLAG`) that keep the N64 fields exactly. `check`
rebuilds the vertex payloads, texels and triangle list from the glTF and compares them
with the archive.

## How the pilot reads a level script

`n64/SuperMario64/tools/levelscript_to_lua.py` writes each `const LevelScript` array as
a Lua table of commands, one group per `/*label*/` (`{ "pos", 1456, 768, 446 }`), with
preprocessor and comment lines kept as `raw` entries. `tools/levelscript_to_c.lua`
(Fedora's Lua 5.5) writes the C back. The proof is token identity, not byte identity:
the generator does not reproduce the original column alignment, which the compiler never
sees.

## What the pilot does not cover

- **Other texture formats:** 172 display lists use type 9 (IA16) and 1 uses type 8
  (IA8). The CI4/CI8 palette types need the palette's `G_SETTLUT` too.
- **Vertex slots loaded by a caller:** 45 lists draw with slots a parent list loaded, so
  they cannot be exported alone; export from the parent (the geo layout's root).
- **15 lists differ on the round trip,** not yet traced.
- **Render state:** the combiner, geometry mode, tile settings and blend modes are not
  converted. Without them a glTF viewer shows the right shapes and textures with
  approximate shading. `color-combiner-and-surface-shading.md` maps them.
- **Geo layouts** (in OBLB): the scene tree (transforms, LOD, switch nodes) that ties
  display lists into a whole model is not converted, so the pilot exports one list at a
  time, not a whole posed actor.

## The road to an engine that runs custom assets

In order. Each step keeps the game playing the same, which the round-trip checks prove
without play-testing:

1. **Build-time conversion back** (decision 3 of the task): at build, convert the open
   formats back into `.o2r` resources and `script.c`, so the engine is unchanged and
   custom assets go through the same converters. The pilot is this step's proof for
   models and level placement.
2. **Widen the converters:** all texture types, geo layouts (whole actors as glTF scenes
   with nodes), animations (glTF animation channels on the skeleton the geo layout
   defines), collision, and macro objects, each with a round-trip check over the whole
   archive.
3. **Runtime loaders:** a libultraship resource factory per open format (glTF, PNG),
   registered beside the binary ones in `ResourceManager`, so the engine reads the files
   directly. The `alt/` override path (`alternate-and-hd-assets.md`) is where a custom
   asset already replaces an original by name.
4. **Behavior code** stays C until the twin task `tasks/mario64-actions-to-lua.md` moves
   it; data alone cannot make a new enemy behave differently
   (`extracting-behaviors-to-scripts.md`).
