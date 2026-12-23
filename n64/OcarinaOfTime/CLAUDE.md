# OcarinaOfTime — Ship of Harkinian (OoT PC port), under imps

Shipwright / **SoH** is a PC/console port of *The Legend of Zelda: Ocarina of Time* —
the original "Ship of Harkinian" port (Ghostship, the SM64 port, derived its approach
from this). It combines the **OoT decomp** (`soh/src/`, zeldaret/oot lineage), a **C++
port layer** (`soh/soh/`, `OTRGlobals` the central glue), and the **libultraship**
runtime (`libultraship/` submodule).

Managed by imps: `Shipwright/` here is a pristine clone of
https://github.com/HarbourMasters/Shipwright, pinned by `fetch.sh` at `9757ed67` (tip of
upstream `develop` on 2026-12-10, project version 9.3.2; bumped from `64df9cb8` on
2026-12-11 in sweep four, `../../tasks/imps-check-upstreams-and-rebase-patches.md`;
before that `41ae6cd3`, 2026-11-26, and `ecd889c2`/9.3.0, 2026-10-20), with the
maintainer's patches applied by `apply.sh`. At `9757ed67` the standard-c and ci-appimage
streams replay with no conflict; the rename stream conflicted once (patch 148,
`func_80A9CB18` → `EnKz_UpdateTextId`, where upstream wrapped the call's condition) and
was resolved with `tools/resolve_rename_conflicts.py`. The libultraship gitlink moved
`da6daf1a` → `ed401ba3`. `check_renames.py all`, `check_patches_apply` (527) and
`check_upstreamable_applies` are green, the standard-c tree gate is 486 of 486
identical, the rename stream 479 of 487 identical (8 not built, none differing), and a
from-scratch AppImage build is verified (2026-12-11,
`tools/verify_appimage_builds.sh OcarinaOfTime`: a 22 MB x86-64 ELF); play-test pending.
It is not a fork and has no personal branches — the patch series is the whole delta.

## Scripts

- `./installdependencies.sh` — dnf install of the Fedora build deps (inline list; run
  once, as root). Verified 2026-09-01 in a fresh fedora:44 container: script + full
  configure + o2r + build all green.
- `./fetch.sh` — clone if missing, checkout the pin, init submodules.
- `./apply.sh` — `git am` the series (refuses unless HEAD is at the pin).
- `./build.sh` — cmake+ninja → `bldInstall/` (fetches first if needed).
- `./run.sh` — launch `bldInstall/soh.elf` with `runDir/` as cwd.

## Patches

**Stream order is pinned here — `upstreamable-standard-c`, then
`upstreamable-rename-decomp`** (`patches/ORDER`, rationale inline; `apply.sh` honours
it; the dependency is also recorded in `upstreamable-rename-decomp/DEPENDS`).
`upstreamable-standard-c` is upstream-bound, so it is the base the renames sit on; the
renames touch 3,781 symbols and 18 filenames, so **any stream added later must be
written against the renamed tree** — without the pin a future `book/` stream would sort
alphabetically ahead of `upstreamable-rename-decomp` and try to patch symbols that no
longer exist. Stream folders stay separate regardless (keeps each `upstreamable-*` unit
submittable on its own; see `../CLAUDE.md`).

- `patches/upstreamable-standard-c/0001…0036-*.patch` (36 patches, 2026-09-22;
  **upstream- bound**) — rewrites the decomp's assembly-isms into standard C, one class
  per patch: `== true` on boolean-valued operands, the 72 empty `if (x) {}` matching
  artefacts, `goto`→`return`/`continue`, self-assignments / fake temps / dead locals /
  `(*p).f` / `((void)0, x)`, `if (1) {` unwraps, empty arms, unreachable `break`, the
  seven redundant `else if` tails, `& 0xFFFF` before 16-bit stores, UB left shifts →
  `*`, promotion casts, the existing names for `fwork[1]` and the horse-race save bits,
  `(u8*)` byte arithmetic, **the 1,710 function-local `s32 pad;` fillers**, test-first
  loops, Yoda comparisons, nested-if `&&` merges, stale matching notes. **Every patch is
  gate-proven: each touched file compiles to byte-identical assembly before and after**
  with SoH's own flags (`../../tools/asmdiff.sh`, `ASMDIFF_PROJECT=OcarinaOfTime`), and
  the whole stream was re-gated file-by-file at the original pin (486/486). **Re-applied
  onto the `9.3.0` pin (`ecd889c2`) 2026-10-07 — two 3-way conflicts
  (`audio_playback.c`, `z_door_ana.c`) hand-resolved. Re-gated nested at 9.3.0
  2026-10-08: 486 files, 478 byte-identical, 8 now DIFFER behavior-equivalently**
  (removing an unused `s32 pad;` shrinks the frame and GCC re-allocates the whole
  function at 9.3.0's rewritten versions; also
  reorders/register-realloc/narrower-equal-loads). **The maintainer accepted these 8
  in-stream and they are documented in
  `../../tasks/ocarina-standard-c-explained-diffs.md`** ("Accepted IN the stream"
  section) — so the invariant at 9.3.0 is "byte-identical OR a behavior-equivalent diff
  explained there". Re-run the tree gate at the next bump. **Re-applied onto develop
  HEAD `64df9cb8` 2026-11-26** (and before that onto `41ae6cd3`, 2026-10-20) — the 36
  replay with no conflict (`git am`), and the asmdiff tree gate at this pin is **green:
  486 of 486 files compile to identical assembly, none skipped**
  (`tools/asmdiff_tree.sh 64df9cb8 <standard-c tip>`, 2026-11-26, against a cmake tree
  configured in a sandbox-only directory with the checkout at the standard-c tip, so the
  address-named files the rename stream later renames are in `compile_commands.json`).
  Also not in the stream: rewrites whose codegen differs (same doc, the 18-item excluded
  list) and the naming classes (stack-slot locals, `argN`, per-actor `params` macros).
  Catalogue + per-batch log:
  `../../tasks/archive/ocarina/2026/09/23/ocarina-de-disassemble-ugly-c.md`; patterns:
  `../../tasks/reference/mario64/assembly-isms-in-the-decomp.md`. Checkout branch
  `imps-standard-c`; at a pin bump replay AND re-run the gate.

- `patches/upstreamable-rename-decomp/0001…0490-*.patch` — the decomp rename series,
  originally **re-cut 2026-09-22 against the `upstreamable-standard-c` tree**, **re-cut
  2026-10-07 onto the `9.3.0` pin's `standard-c` tip**, and **re-cut again 2026-10-20
  onto develop HEAD `41ae6cd3`'s `standard-c` tip `2feabad0`**
  (`resolve_rename_conflicts.py` resolved the rename-conflict blocks mechanically — our
  side + that patch's renames + its provenance tags; the 2026-10-20 re-cut had 2
  conflicts / 8 blocks, all mechanical, 0 by hand; `check_renames all` green).
  **Replayed 2026-11-26 onto develop HEAD `64df9cb8`'s `standard-c` tip with no conflict
  at all** (19 patches changed in content through moved context, the rest only in
  hashes; `check_renames all` green, so no reference new at this pin still uses an old
  name). **The stream is proven to change no code at this pin:**
  `../../tools/asmdiff_across_renames.py` compared the `standard-c` tip with the rename
  tip: 479 of 487 files (455 C, 32 C++) identical once the old side's symbols are
  renamed, 8 skipped (libultra files the port does not build), none differing
  (2026-11-26). Still **one file per patch** (0001 renames the 18 address-named
  `soh/src/code/code_<addr>.c` files, each other patch names the address-named symbols
  in one definition file), **plus two tail patches**: **0489** reconciles the renamed
  cutscene symbols with call sites new at the `9.3.0` pin
  (`SkipCutscene/QuickBossDeaths.cpp`, `CutsceneTime.cpp`) and repositions one displaced
  `audio_thread.c` provenance comment; **0490** (new 2026-10-20) reconciles a
  develop-new reference — a comment in `AudioEditor.cpp` that named `func_800FA0B4`,
  carried to its stream name `Audio_GetActiveSeqId`. Every renamed symbol carries a
  provenance comment at its definition **and** a short `// was func_… [oot]` /
  `[LLM:HIGH]` tag at each header declaration (and, for a guess, at every call site), so
  a reader of `functions.h` can tell an upstream name from a deduction;
  `git grep '\[LLM:'` lists every inferred name. **Every address-named symbol now has a
  name except four**, all declared exclusions: `func_800FBCE0` / `func_800FBFD8` (the
  RCP block in `code_800FBCE0.c`) and `func_80837C0C` / `func_80838940` (`z_player.c`).
  Segmented asset addresses (`D_0xxxxxxx`) and OTR asset identifiers are out of scope by
  construction — the identifier IS the archive key. Gated by
  `tools/check_renames.py series`: **no rename may happen that its commit message does
  not account for**, and every claimed rename must be total. Method, comment convention,
  and the one-rename-per-commit rule:
  [`../../tasks/reference/ocarina/decomp-renaming.md`](../../tasks/reference/ocarina/decomp-renaming.md).
  Production & verification history (squash from 3,799 one-rename-per-commit patches,
  provenance counts, the original fork port, container/on-host build-and-run
  verification, the illegible-save-text oddity):
  `../../tasks/reference/imps/game-port-history.md`.

- `patches/upstreamable-ci-appimage/0001-ci-linux-build-the-Linux-AppImage-in-a-reproducible-.patch`
  — **upstream-bound CI patch**
  (`../../tasks/archive/imps/2026/10/27/n64-upstreamable-appimage-make-target.md`), its
  own `upstreamable-ci-appimage` unit (unlisted in `ORDER`, so it applies last; disjoint
  from `upstreamable-standard-c`/`upstreamable-rename-decomp` — only `docker/`,
  `.github/workflows/generate-builds.yml`, and a `!docker/Makefile` `.gitignore` line).
  Adds `docker/Dockerfile` + `docker/Makefile` (CI-mirror ubuntu-22.04/gcc-12 env,
  arch-generic for the x86_64/aarch64 matrix, `make -C docker appimage`) and rewires the
  Linux job to call it; generate-soh-otr job + artifacts unchanged. Apply-gate green
  (527 patches); nested `make -C docker appimage` build **verified** 2026-10-27 (24 MB
  x86-64 ELF AppImage; the build self-generated `build-cmake/soh/soh.o2r`, so no
  supplied o2r was needed).

## Version notes

- **libultraship pinned at `da6daf1a`** (bumped from `1.3.1-486`/`62e973ae` with the
  2026-10-20 develop-HEAD pin bump), `torch` at `v1.0.0-427`. Upstream replaced the old
  ZAPDTR/OTRExporter asset pipeline with torch (`soh-torch` extractor +
  `soh-o2r-packer`) between the old fork base and this pin — the asset-pipeline and
  build-system reference docs predate that and carry stale-warning banners.
- Archives are **`.o2r` (ZIP)** now, not `.otr` (MPQ) — old "OTR" naming is a generation
  behind.

## Architecture reference (read to get oriented without re-reading the code)

Deep, standing reference docs in **`../../tasks/reference/ocarina/`** — start with the
overview, pull the subsystem doc you need. Each carries a provenance banner (authored at
the old base, `988b53665`); spot-check details against the pinned checkout.

- [`architecture-overview.md`](../../tasks/reference/ocarina/architecture-overview.md) —
  **read first.** The three bodies of code, the coroutine frame loop, the two seams
  (`__OTR__`/GbiWrap for graphics+assets, GameInteractor for behavior hooks).
- [`decomp-map.md`](../../tasks/reference/ocarina/decomp-map.md) — "where does X live"
  in the OoT decomp: GameState, actors-as-overlays (+ `ActorDB`), `z_player.c`,
  collision/camera/scenes.
- [`port-layer.md`](../../tasks/reference/ocarina/port-layer.md) — `soh/soh/`:
  `OTRGlobals`, the frame loop, CVars, the resource/OTR glue, SaveManager, `stubs.c`.
- [`libultraship-integration.md`](../../tasks/reference/ocarina/libultraship-integration.md)
  — how SoH consumes LUS (written at 1.3.1-463; now 1.3.1-486).
- [`asset-pipeline.md`](../../tasks/reference/ocarina/asset-pipeline.md) — **stale:
  describes the pre-torch ZAPD/OTRExporter pipeline.**
- [`frame-interpolation.md`](../../tasks/reference/ocarina/frame-interpolation.md) — how
  the fixed OoT tick is decoupled from render FPS.
- [`enhancements-gui-rando.md`](../../tasks/reference/ocarina/enhancements-gui-rando.md)
  — GameInteractor (hooks + `VB_*` overrides), SohGui, the randomizer.
- [`build-system.md`](../../tasks/reference/ocarina/build-system.md) — **stale:
  pre-torch CMake/submodule graph.**
- [`oot-oracle-census.tsv`](../../tasks/reference/ocarina/oot-oracle-census.tsv) — the
  2,982-row record of what zeldaret/oot called each address-named symbol at this pin.
  **Historical, not live**: its `BOTH` verdicts mean "oot had no name *then*", so re-run
  `tools/oot_oracle.py` and treat it as superseded after a pin bump. Read
  `decomp-renaming.md` for the full expiry note.
- [`decomp-renaming.md`](../../tasks/reference/ocarina/decomp-renaming.md) — how to
  rename `func_/D_` symbols safely; read before touching the decomp-rename task.
- [`assembly-isms-in-soh.md`](../../tasks/reference/ocarina/assembly-isms-in-soh.md) —
  what SoH's decomp has that SM64's does not (matching blocks, `s32 pad;`,
  `PARAMS_GET_*`, the angle macros), what the `upstreamable-standard-c` stream rewrote,
  the gate results that surprised, and what remains (naming, explained diffs, bugs).
  Tooling map: `../../tasks/reference/imps/standard-c-tooling.md`; how the rename stream
  was re-cut under it:
  `../../tasks/reference/imps/recutting-a-stream-under-a-new-base.md`.
- [`../../tasks/reference/imps/squashing-a-produced-series-for-review.md`](../../tasks/reference/imps/squashing-a-produced-series-for-review.md)
  — repo-wide: how a series produced at one change per commit is regrouped into
  reviewable units without losing the per-commit reasoning, and how to prove the
  regrouping changed history only. The Ocarina rename series is the worked example.

Upstream human-facing docs live in `Shipwright/docs/` (BUILDING, MODDING, VERSIONING,
CUSTOM_MUSIC).

## libultraship reference docs

The crawl set at `../../tasks/reference/libultraship/` documents this project's exact
LUS pin (`62e973ae`, 1.3.1-486) as **iteration 17** — the working tree shows a newer
pin, so read it via git history (`git log --oneline -- tasks/reference/libultraship/`,
commit "1.3.1-486 (62e973ae)").

## Podman build (Dockerfile + Makefile)

`make shell-exec CMD='...' | SCRIPT=<path under the checkout>` is the batch twin of
`make shell`: no `image` prerequisite, and it stops with "run 'make image' first" when
the image is absent. The Ubuntu base, the `/src` + `/out` mounts in place of a
`REPO_MOUNT`, and the missing `entrypoint/shell.sh` are deliberate. Root `CLAUDE.md`,
"Container Makefiles and the fleet template", records which parts of the template's
run-target shape this Makefile takes and why the rest is left out.

`Dockerfile` mirrors upstream CI's linux job (`.github/workflows/generate-builds.yml` at
the pin, **ubuntu-22.04**): the apt list is **`COPY`d from the checkout's own
`linux-build-deps/apt.txt`** at image build (auto-current; `COPY` not
`RUN --mount=type=bind` — see the SuperMario64 Dockerfile comment and the drift table);
SDL 2.30.3, SDL2_net 2.2.0, tinyxml2 10.0.0, libzip 1.10.1 built from source; flags
Release + `BUILD_REMOTE_CONTROL=1`; `GenerateSohOtr` in-container.
`make image/build/appimage/run`. Fresh-environment gaps (cmake ≥ 3.26 via the Kitware
block, python3, imagemagick for the configure-time AppImage icon) are in the master
drift table. Build/run verification history:
`../../tasks/reference/imps/game-port-history.md`.

## Tools

- `tools/check_renames.py` — gate for the decomp-renaming conventions. Subcommands
  `traceable` (every rename cited, none half-done), `declarations` (every header
  declaration tagged), `series` (one rename per commit, every rename total), `all`. Run
  it after any rename batch; the method it enforces is
  [`../../tasks/reference/ocarina/decomp-renaming.md`](../../tasks/reference/ocarina/decomp-renaming.md).

- `tools/tag_declarations.py` — adds the short `// was func_… [oot]` provenance tag to
  header declarations of renamed symbols. Idempotent; run until
  `check_renames.py declarations` is clean.

- `tools/renames_common.py` — shared helpers for the two above (reads the pin from
  `fetch.sh`, discovers renames from the tree's provenance comments).

- `tools/remaining_address_names.py` — **is the naming finished?** Prints every
  address-named symbol still in the decomp, read from the checkout rather than from any
  census, so it cannot go stale. Today it prints 6 rows covering 4 distinct names, all
  in the declared exclusions (`code_800FBCE0.c`'s RCP pair and two `z_player.c`
  functions); **anything more than that is new work**, most likely introduced by a pin
  bump. Run it after a pin bump and after any rename batch.

- `tools/oot_oracle.py` — asks zeldaret/oot what SoH's address-named symbols are really
  called, by aligning the two decomps' address-ordered function sequences. **Re-run
  after a pin bump**: oot keeps naming symbols, so a newer revision can turn
  `func_8xxxxxxx` into a name with real upstream authority. Needs network; writes
  `oracle.tsv` and a fetch cache beside the checkout (both gitignored). It yielded the
  770 adopted names in this series.

  Neither of the two above is wired into a gate, deliberately: they are informational
  audits, and a pin bump legitimately changes their output. `check_renames.py` remains
  the pass/fail gate.

- `tools/save_generator.py` — interactive base-quest save-file generator (dungeons-first
  interview, progression-derived defaults, full stocks; writes locally, never installs).
  `--selftest <real.sav>` proves an all-defaults save matches a pristine one. The
  save-format knowledge behind it — including the Spirit/Shadow `randomizerInf` trap and
  the section-version `.bak` landmine — lives in
  [`../../tasks/reference/ocarina/save-file-generator.md`](../../tasks/reference/ocarina/save-file-generator.md).
