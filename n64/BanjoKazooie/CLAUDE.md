# BanjoKazooie — Lighthouse (BK PC port), under imps

**Lighthouse** is a PC/console port of *Banjo-Kazooie* in the Ship of Harkinian family
(Harbour Masters, lead Malkierian): the BK **decomp** (`src/core1` OS/driver/audio,
`src/core2` gameplay, level overlays) + a **C++ port layer** (`src/port/`) + the
**libultraship** runtime and **Torch** asset extractor as submodules. Port tag `1.0.0`
released 2026-07-31. Ships no copyrighted assets: the player supplies a ROM, extracted
in-app to `bk.o2r`; port assets ship in `lighthouse.o2r`.

Managed by imps: `Lighthouse/` here is a pristine clone of
https://github.com/HarbourMasters/Lighthouse, pinned by `fetch.sh` at `6b39bbad` (tip of
upstream `develop` on 2026-12-09, project version 1.2.2; bumped from `f757b547` on
2026-12-11 in sweep four, `../../tasks/imps-check-upstreams-and-rebase-patches.md`;
before that `4e8dfd23`, 2026-11-26, and `5c948c59`, 2026-10-19), with the maintainer's
patches applied by `apply.sh`. Not a fork; the patch series is the whole delta. Both
streams (the 4-patch `fixonfedora` series and the ci-appimage patch) replay with no
conflict at `6b39bbad`; `tools/check_patches_apply.sh BanjoKazooie` and
`tools/check_upstreamable_applies.sh BanjoKazooie` are green. Upstream moved Torch to
the JiggyIndustries fork (`7f5d55f9` → `d4b40a0d`), so `fetch.sh` runs
`git submodule sync --recursive` before `submodule update`; the libultraship gitlink is
unchanged (`92ed57bc`). The build-linux job, which the Dockerfile mirrors, and
`docs/BUILDING.md` are unchanged. A from-scratch AppImage build at this pin is verified
(2026-12-11, `tools/verify_appimage_builds.sh BanjoKazooie`: a 14 MB x86-64 ELF, port
o2r injected from the checkout-root copy; the first attempt failed only because GitHub
answered 504 for libultraship's `stb_image.h` download); play-test pending
(maintainer's).

## Scripts

- `./installdependencies.sh` — dnf install of the Fedora build deps (inline list; run
  once, as root). Verified 2026-09-01 in a fresh fedora:44 container: script + full
  configure + o2r + build all green.
- `./fetch.sh` — clone if missing, checkout the pin, init submodules.
- `./apply.sh` — `git am` the series (refuses unless HEAD is at the pin).
- `./build.sh` — cmake+ninja → `bldInstall/`; skips the ROM-needing `ExtractAssets`
  target (in-app extraction covers it) and copies `lighthouse.o2r` into `runDir/`.
- `./run.sh` — launch `build-cmake/Lighthouse` (the install step does not install the
  executable) with `runDir/` as cwd.

## Patches

The series was **submitted upstream as a PR and reviewed by JeodC** (patch 0004 is the
review round), so when it merges the series retires at the next pin bump. Export &
verification history: `../../tasks/reference/imps/game-port-history.md`.

- `0001-ci-linux-build-the-Linux-AppImage-in-a-reproducible-.patch` — **upstream-bound
  CI patch**
  (`../../tasks/archive/imps/2026/10/27/n64-upstreamable-appimage-make-target.md`): adds
  `docker/Dockerfile` + `docker/Makefile` (CI-mirror ubuntu-24.04 build env, inline apt
  list, `make -C docker appimage`) and rewires the `build-linux` job of `main.yml` to
  call it; the generate-port-o2r job, the build-name output and the artifact are
  unchanged. Apply-gate green; nested `make -C docker appimage` build **verified**
  2026-10-27 (13 MB x86-64 ELF AppImage).
- `0002-fix-build-dependencies-in-instructions-for-Fedora.patch` — `docs/BUILDING.md`:
  adds SDL2_net to the Fedora gcc dnf line.
- `0003-CMakeLists-stamp-bk.o2r-with-the-project-version-in-.patch` — passes
  `-u ${PROJECT_VERSION}` to `torch o2r` in `ExtractAssets` so `bk.o2r` records a
  portVersion and `VerifyArchiveVersion()` stops forcing a re-extract on every launch.
- `0004-core1-graphics_thread-fix-post-import-freeze-from-OS.patch` — **the freeze
  fix**: thread5's event-vs-task discriminator read `msg.ptr`, but on 64-bit hosts
  `OS_MESG_32()` leaves the OSMesg union's high bytes uninitialized, so SP events looked
  like task pointers and were dropped, hanging the game right after ROM import. Reads
  `msg.data32` instead. Investigation log:
  [`../../tasks/reference/banjo/freeze-after-rom-import.md`](../../tasks/reference/banjo/freeze-after-rom-import.md).
- `0005-shortened-comments-per-request-from-JeodC.patch` — collapses the two long
  explanatory comments per upstream review.

## Version notes

- Submodules at the pin: **libultraship `92ed57bc`** (1.3.1-518) and Torch `7f5d55f9`.
  At this pin `.gitmodules` takes libultraship from the **JeodC fork**
  (https://github.com/JeodC/libultraship, branch `bk-lighthouse`), no longer from
  Kenix3's mainline, as PaperBoat does. Asset extraction is Torch-based (like ocarina's
  pin, unlike mm's ZAPD pipeline).
- `ExtractAssets` (the build-time extraction) wants `baserom.z64` in the `Lighthouse/`
  source root — out of imps' scope; in-app extraction is the supported path.
  Headless/sandbox builds may need `-DUSE_NETWORKING=OFF` (no SDL2_net in the sandbox).
- Configure-time network caveat: the build `file(DOWNLOAD)`s `sse2neon.h` from an
  **unpinned master** and FetchContent-pins `dr_libs` — relevant for any future
  offline/container build.

## Architecture reference (read to get oriented without re-reading the code)

Deep docs in **`../../tasks/reference/banjo/`**, authored at the pin (no version gap):

- [`architecture-overview.md`](../../tasks/reference/banjo/architecture-overview.md) —
  **read first.** The 3-layer model, two-thread frame model, and the three seams
  (graphics, asset, and the Lighthouse-specific OS-emulation seam).
- [`decomp-map.md`](../../tasks/reference/banjo/decomp-map.md) — where X lives in the BK
  decomp: core1 vs core2 vs level overlays; the actor system + Banjo state machine; the
  per-frame update chain.
- [`port-layer.md`](../../tasks/reference/banjo/port-layer.md) — `src/port/`:
  `GameEngine`, the two-thread pump, CVars, events, enhancements/rando.
- [`os-emulation-threading.md`](../../tasks/reference/banjo/os-emulation-threading.md) —
  **the biggest divergence from the siblings, and the first doc for any hang**: N64
  threads/queues on real `std::thread`s, the ThreadWatchdog, a freeze-debugging
  playbook, 64-bit-host hazards.
- [`libultraship-integration.md`](../../tasks/reference/banjo/libultraship-integration.md)
  — the LUS seam at 1.3.1-482.
- [`frame-interpolation.md`](../../tasks/reference/banjo/frame-interpolation.md) — 30 Hz
  tick decoupled from render FPS via subframe DL replay.
- [`asset-pipeline.md`](../../tasks/reference/banjo/asset-pipeline.md) — ROM → Torch →
  `bk.o2r`; `lighthouse.o2r`; the `__OTR__` seam; HD/mods.
- [`build-system.md`](../../tasks/reference/banjo/build-system.md) — CMake graph,
  feature flags, headless/sandbox gotchas.
- [`freeze-after-rom-import.md`](../../tasks/reference/banjo/freeze-after-rom-import.md)
  — the (resolved) freeze investigation behind patch 0003.

## libultraship reference docs

The crawl set at `../../tasks/reference/libultraship/` documents this project's exact
LUS pin (`2917d0f4`, 1.3.1-482) as **iteration 16** — read it via git history (commit
"1.3.1-482 (2917d0f4)"); the working tree shows a newer pin.

## Podman build (Dockerfile + Makefile)

`make shell-exec CMD='...' | SCRIPT=<path under the checkout>` is the batch twin of
`make shell`: no `image` prerequisite, and it stops with "run 'make image' first" when
the image is absent. The Ubuntu base, the `/src` + `/out` mounts in place of a
`REPO_MOUNT`, and the missing `entrypoint/shell.sh` are deliberate. Root `CLAUDE.md`,
"Container Makefiles and the fleet template", records which parts of the template's
run-target shape this Makefile takes and why the rest is left out.

`Dockerfile` mirrors upstream CI's `build-linux` job (`.github/workflows/main.yml` at
the pin): base **ubuntu:24.04** (CI's `ubuntu-latest`), the workflow's apt list inlined
(Lighthouse has no apt-deps.txt file), SDL 2.30.3 / tinyxml2 10.0.0 / libzip 1.10.1 (no
crypto) from source. The Makefile builds `GeneratePortO2R` in-container, then the game,
then `cpack -G External` → `out/lighthouse.appimage`. `make image/build/appimage/run`.

One deviation from the MM template worth knowing:
**`USERNS_FLAG ?= $(if $(filter 1,$(NESTED_PODMAN)),,--userns=keep-id)`** — inside the
nested sandbox there are no subordinate IDs for `--userns=keep-id` to build its user
namespace from (inner runs die with `write /proc/…/uid_map: operation not permitted`),
and the inner root already matches the mount owner, so the flag is dropped there; on a
normal host it stays. (MajorasMask's Makefile got the same fix.)

Build/run verification history: `../../tasks/reference/imps/game-port-history.md`.

## Conventions

- The decomp is a near-1:1 port — match surrounding style, keep edits surgical, don't
  refactor decomp code as drive-by cleanup. Gate behavior changes behind a CVar + event
  listener.
- C/C++ formatted with the project `.clang-format`.
- Unlike heavier ports, this sandbox CAN build and run Lighthouse headless (Xvfb + Mesa
  \+ gdb) — verify pixels, not just exit codes.
