# SuperMario64: separate the engine from the ROM's data (open formats and Lua)

**Status:** proposed — needs go-ahead

**Priority:** 8 (exploratory, no deadline)

**Difficulty:** 9

**Created:** 2026-12-16 (William Emerison Six <billsix@gmail.com>)

## What was asked

> Make a task to see if we can refactor the codebase, by that I mean we have access to
> the ROM, see if we can extract out the data into appropriate data types whether GLTF,
> blender, collada, etc, and see how much we could extract that would be in the data
> files into something like Lua. The idea here would be to keep the game working
> entirely as is, but separate out a better engine from the data in the ROM. I would not
> be violating any copyright, we would be doing this to make sure it works, and then
> extract out a game engine from it, usable by custom assets.

## BLUF

Ghostship already splits the game in two. The C code is the decomp. Data comes from the
player's ROM: Torch extracts it into `sm64.o2r`, an archive of resources in
libultraship's binary formats. This task asks how far the data can move into open
formats (glTF for models, PNG for textures, Lua for level and object data), with the
game still playing the same, so that the engine can run custom assets. Done means a
written map of every kind of data and where it could go, plus a working pilot that
proves the round trip on real data.

**Copyright boundary:** data extracted from the maintainer's ROM stays on the
maintainer's machine, as `sm64.o2r` does now. Only code (converters, loaders, patches)
is committed. No extracted asset is ever committed.

## Context

- **Read first:** `tasks/reference/mario64/asset-pipeline.md` (ROM → `.o2r` → runtime),
  `hardcoded-vs-data-driven.md` (what is data, what is C),
  `scene-graph-and-data-structures.md` (geo layouts), `object-and-behavior-system.md`,
  `alternate-and-hd-assets.md` (the `alt/` override path) and
  `extracting-behaviors-to-scripts.md` (the port's scripting is libtcc C, not Lua).
- **What is where (pin `aefb89b8`, checked 2026-12-16):**
  - `n64/SuperMario64/runDir/sm64.o2r` holds 17,441 resources, extracted from the
    maintainer's ROM: display lists, vertices, textures, lights, animations, collision,
    sound, text, skyboxes. The largest groups are levels (castle inside: 1,480) and
    `actors/mario` (456).
  - Level scripts (object placement, warps, areas) are C: `Ghostship/levels/*/script.c`,
    35 files.
  - Behavior scripts and Mario's actions are C: `src/game/`.
  - Torch (`Ghostship/Torch/`) has a `modding export` mode that writes files such as
    PNG, and needs the ROM itself. There is no ROM in the sandbox, only the extracted
    archive.
- **Related:** `tasks/mario64-actions-to-lua.md` (moving behavior code to Lua) is the
  code-side twin of this data-side task.

## Open questions

1. What is the pilot: which model, which level data, which format?
2. Convert from the ROM (through Torch) or from `sm64.o2r`?
3. Which runtime loads the open formats: a converter back to `.o2r` at build time, or
   new loaders in libultraship?
4. Lua for level data: which Lua, and who runs it?
5. Where do the converters live: an imps tool, or a patch stream?
