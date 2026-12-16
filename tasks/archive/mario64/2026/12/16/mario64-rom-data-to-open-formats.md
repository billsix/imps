# SuperMario64: separate the engine from the ROM's data (open formats and Lua)

**Done:** 2026-12-16. Requested and authorized by William Emerison Six
<billsix@gmail.com>; the open questions were decided by the agent at the maintainer's
direction, and he will review the decisions here.

## What was asked

> Make a task to see if we can refactor the codebase, by that I mean we have access to
> the ROM, see if we can extract out the data into appropriate data types whether GLTF,
> blender, collada, etc, and see how much we could extract that would be in the data
> files into something like Lua. The idea here would be to keep the game working
> entirely as is, but separate out a better engine from the data in the ROM. I would not
> be violating any copyright, we would be doing this to make sure it works, and then
> extract out a game engine from it, usable by custom assets.

## Outcome

The answer is yes for the data, and the pilot proved it on the maintainer's own
`runDir/sm64.o2r` without changing the game. The map of every resource type, the binary
layouts, the pilot's coverage and the road to an engine that runs custom assets are in
`tasks/reference/mario64/data-to-open-formats.md`.

- **Models:** 3,504 of the archive's 3,737 display lists round-trip exactly through glTF
  2.0 + PNG. The rest were 173 using texture types the pilot does not decode, 45 that
  draw with vertex slots a parent list loads, and 15 not yet traced.
- **Level scripts:** all 33 `Ghostship/levels/*/script.c` files round-trip through Lua
  token-identically (1,220 object and warp lines).
- Nothing extracted from the ROM was committed; the outputs were written to a scratch
  directory and deleted.

The converters, in `n64/SuperMario64/tools/`:

- `o2r_survey.py`: counts the archive's resources by type and folder, printing no
  contents.
- `o2r_gltf.py`: `export` writes one display list as glTF + PNG; `check` rebuilds the
  vertex payloads, texels and triangles from the glTF and compares them with the
  archive.
- `levelscript_to_lua.py`: `export` writes a level's `script.c` as Lua; `check` compares
  two C files token by token.
- `levelscript_to_c.lua`: writes the C back from the Lua file.

## Decisions

Made by the agent at the maintainer's direction (William Emerison Six
<billsix@gmail.com>, 2026-12-16: "ask yourself the open questions, answer them using
your discretion, and commit the decision and why in the task").

1. **The pilot was two round trips, each proven exact:** a model to glTF and back, and
   level placement to Lua and back. Exact round trips show the game would play the same
   without needing a play-test. **Changed in the doing:** the level round trip is
   token-identical, not byte-identical as first decided. The generator does not
   reproduce the original column alignment, which the compiler never sees; keeping it
   would mean storing whitespace in the Lua, which defeats the point of a clean data
   file.
2. **Convert from `sm64.o2r`, not the ROM:** it is what the game loads, it is already on
   disk, and the sandbox has no ROM.
3. **The converters run at build time and write back the formats the game already
   reads:** the engine did not change. Runtime loaders are step 3 of the map's road.
4. **Lua is a data format here,** read by a build-time generator. Fedora ships Lua 5.5
   (the decision said 5.4; the generator uses nothing version-specific). Running Lua
   inside the game is the twin task `tasks/mario64-actions-to-lua.md`.
5. **The converters live in `n64/SuperMario64/tools/`:** they are the maintainer's own
   code, not an upstream patch stream.

## Found along the way

The sandbox's Ghostship checkout was at the old upstream base `49c5312a` with the older
series and libultraship `c151cc91`, not at the carrier's pin `aefb89b8`. The pilot read
that tree, and the map says so in its provenance; the binary layouts should be
re-checked at `aefb89b8`.
