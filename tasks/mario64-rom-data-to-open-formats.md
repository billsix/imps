# SuperMario64: separate the engine from the ROM's data (open formats and Lua)

**Status:** in progress — decisions made by the agent, 2026-12-16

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

## Decisions

Made by the agent at the maintainer's direction (William Emerison Six
<billsix@gmail.com>, 2026-12-16: "ask yourself the open questions, answer them using
your discretion, and commit the decision and why in the task"). The maintainer will
review them in this task and correct any.

1. **The pilot is two round trips, each proven exact:**
   - **A model to glTF and back.** Read one actor's vertex, display-list and texture
     resources from `sm64.o2r`, write glTF 2.0 with the texture as PNG, read the glTF
     back, and show the geometry and texels match the source resources exactly.
   - **One level's object placement to Lua and back.** Turn the object and warp macros
     of `Ghostship/levels/bob/script.c` into a Lua table, generate the C back from the
     Lua, and show the result is byte-identical to the original file. Exact round trips
     are the test that the game would still play the same, without needing to play it.
2. **Convert from `sm64.o2r`, not the ROM.** It is what the game loads, it is already on
   disk, and the sandbox has no ROM.
3. **The converters run at build time and write back the formats the game already
   reads** (`.o2r` resources and C). The engine does not change in this task; runtime
   loaders for open formats are the later step this task's map describes.
4. **Lua is a data format here**, read by a build-time generator with Fedora's `lua`
   (5.4). Running Lua inside the game is the twin task
   `tasks/mario64-actions-to-lua.md`.
5. **The converters live in `n64/SuperMario64/tools/`**: they are the maintainer's own
   code and read the extracted data, so they belong to the project folder, not to an
   upstream patch stream.

The map of every kind of data and where it could go is
`tasks/reference/mario64/data-to-open-formats.md`.

## Plan

1. Survey the resource types in `sm64.o2r` and the data still in C; write the map.
2. Write the glTF exporter and its round-trip check; run them on one actor.
3. Write the Lua exporter and C generator for level scripts; run them on `bob`.
4. Record the results, and what full separation would take, in the map.
