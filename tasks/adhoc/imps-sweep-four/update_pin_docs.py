"""Sweep four's doc pass: name the new pins and their verification in imps's docs.

Each edit replaces one exact passage and stops on the first one that is not found
exactly once, so a rerun after success also stops (the passages are gone); the
script is a record of the edit, not a reusable tool.

    python3 tasks/adhoc/imps-sweep-four/update_pin_docs.py
"""

import pathlib
import subprocess

ROOT: pathlib.Path = pathlib.Path(
    subprocess.run(
        ["git", "rev-parse", "--show-toplevel"],
        capture_output=True,
        text=True,
        check=True,
        cwd=pathlib.Path(__file__).parent,
    ).stdout.strip()
)

SWEEP: str = "`../../tasks/imps-check-upstreams-and-rebase-patches.md`"

EDITS: list[tuple[str, str, str]] = [
    # ---- BanjoKazooie -------------------------------------------------------
    (
        "n64/BanjoKazooie/CLAUDE.md",
        """`f757b547` (tip of upstream `develop` on 2026-11-16, project version 1.2.2;
bumped from `4e8dfd23` on 2026-11-26, which was bumped from `5c948c59` on
2026-10-19), with the maintainer's patches applied by `apply.sh`. Not a fork;
the patch series is the whole delta. The 4-patch `fixonfedora` series replays
**clean** at `f757b547`. The ci-appimage patch needed one hand resolution in
`.github/workflows/main.yml`: upstream added a "Fetch commit history" step
directly above the inline dependency steps the patch deletes; the new step is
kept and the deletion stands. `tools/check_patches_apply.sh BanjoKazooie` and
`tools/check_upstreamable_applies.sh BanjoKazooie` are green. The libultraship
gitlink moved `62e973ae` → `92ed57bc` and Torch `72960ca1` → `7f5d55f9`. The
build-linux job's apt list and from-source library versions, which the
Dockerfile mirrors, are unchanged, and so is `docs/BUILDING.md`. A from-scratch
AppImage build at this pin is verified (2026-11-26,
`tools/verify_appimage_builds.sh BanjoKazooie`: a 13 MB x86-64 ELF, port o2r
injected from the checkout-root copy); play-test pending (maintainer's).
""",
        f"""`6b39bbad` (tip of upstream `develop` on 2026-12-09, project version 1.2.2;
bumped from `f757b547` on 2026-12-11 in sweep four, {SWEEP}; before that
`4e8dfd23`, 2026-11-26, and `5c948c59`, 2026-10-19), with the maintainer's
patches applied by `apply.sh`. Not a fork; the patch series is the whole delta.
Both streams (the 4-patch `fixonfedora` series and the ci-appimage patch) replay
with no conflict at `6b39bbad`; `tools/check_patches_apply.sh BanjoKazooie` and
`tools/check_upstreamable_applies.sh BanjoKazooie` are green. Upstream moved
Torch to the JiggyIndustries fork (`7f5d55f9` → `d4b40a0d`), so `fetch.sh` runs
`git submodule sync --recursive` before `submodule update`; the libultraship
gitlink is unchanged (`92ed57bc`). The build-linux job, which the Dockerfile
mirrors, and `docs/BUILDING.md` are unchanged. A from-scratch AppImage build at
this pin is verified (2026-12-11, `tools/verify_appimage_builds.sh BanjoKazooie`:
a 14 MB x86-64 ELF, port o2r injected from the checkout-root copy; the first
attempt failed only because GitHub answered 504 for libultraship's `stb_image.h`
download); play-test pending (maintainer's).
""",
    ),
    # ---- MajorasMask ---------------------------------------------------------
    (
        "n64/MajorasMask/CLAUDE.md",
        """`7e3d051b` (tip of upstream `develop` on 2026-11-23; bumped from `f1dda4c2` on
2026-11-26, which was bumped from `e8757c14` 2026-10-19), with the maintainer's
patches applied by `apply.sh`. Not a fork; the patch series is the whole delta.
The audio patch replays **clean** at `7e3d051b` (upstream has not absorbed it).
""",
        f"""`99a989d7` (tip of upstream `develop` on 2026-12-01; bumped from `7e3d051b` on
2026-12-11 in sweep four, {SWEEP}; before that `f1dda4c2`, 2026-11-26, and
`e8757c14`, 2026-10-19), with the maintainer's patches applied by `apply.sh`.
Not a fork; the patch series is the whole delta. At `99a989d7` both patches
replay with no conflict (upstream's only workflow edit was the macOS runner) and
upstream has not absorbed the audio patch. At the 2026-11-26 bump:
""",
    ),
    (
        "n64/MajorasMask/CLAUDE.md",
        """gitlink is unchanged (`7f9b86a5`). A from-scratch AppImage build at this pin
is verified (2026-11-26, `tools/verify_appimage_builds.sh MajorasMask`: a 16 MB
x86-64 ELF, port o2r injected from the checkout-root copy); play-test pending.
""",
        """gitlink is unchanged (`7f9b86a5`, still at `99a989d7`). A from-scratch AppImage
build at `99a989d7` is verified (2026-12-11,
`tools/verify_appimage_builds.sh MajorasMask`: a 16 MB x86-64 ELF, port o2r
injected from the checkout-root copy); play-test pending.
""",
    ),
    (
        "n64/MajorasMask/fetch.sh",
        """# Bumped to the develop HEAD of 2026-11-23 on 2026-11-26 (agent sweep,
# ../../tasks/imps-check-upstreams-and-rebase-patches.md); the libultraship gitlink
# is unchanged (7f9b86a5). AppImage build verified 2026-11-26; play-test pending
# (the maintainer's).
# (Was f1dda4c2, bumped 2026-10-19; before that e8757c14.)
""",
        """# Bumped to the develop HEAD of 2026-12-01 on 2026-12-11 (agent sweep four,
# ../../tasks/imps-check-upstreams-and-rebase-patches.md): both patches replay with
# no conflict; the libultraship gitlink is unchanged (7f9b86a5). AppImage build
# verified 2026-12-11; play-test pending (the maintainer's).
# (Was 7e3d051b, bumped 2026-11-26; f1dda4c2, 2026-10-19; before that e8757c14.)
""",
    ),
    # ---- OcarinaOfTime -------------------------------------------------------
    (
        "n64/OcarinaOfTime/CLAUDE.md",
        """`64df9cb8` (tip of upstream `develop` on 2026-11-23; bumped from `41ae6cd3` on
2026-11-26, which was bumped from `ecd889c2`/9.3.0 on 2026-10-20), with the maintainer's patches applied by
`apply.sh`.""",
        f"""`9757ed67` (tip of upstream `develop` on 2026-12-10, project version 9.3.2;
bumped from `64df9cb8` on 2026-12-11 in sweep four, {SWEEP}; before that
`41ae6cd3`, 2026-11-26, and `ecd889c2`/9.3.0, 2026-10-20), with the maintainer's
patches applied by `apply.sh`. At `9757ed67` the standard-c and ci-appimage
streams replay with no conflict; the rename stream conflicted once (patch 148,
`func_80A9CB18` → `EnKz_UpdateTextId`, where upstream wrapped the call's
condition) and was resolved with `tools/resolve_rename_conflicts.py`. The
libultraship gitlink moved `da6daf1a` → `ed401ba3`. `check_renames.py all`,
`check_patches_apply` (527) and `check_upstreamable_applies` are green, the
standard-c tree gate is 486 of 486 identical, the rename stream 479 of 487
identical (8 not built, none differing), and a from-scratch AppImage build is
verified (2026-12-11, `tools/verify_appimage_builds.sh OcarinaOfTime`: a 22 MB
x86-64 ELF); play-test pending.""",
    ),
    (
        "n64/OcarinaOfTime/fetch.sh",
        """# Bumped 41ae6cd3 -> develop HEAD 64df9cb8 (2026-11-23) on 2026-11-26 (third
# sweep, ../../tasks/imps-check-upstreams-and-rebase-patches.md). All three
# streams replay with no conflict: standard-c (36), the rename stream (490, on
# the standard-c tip) and ci-appimage (1). check_renames all, check_patches_apply
# and check_upstreamable_applies green; the standard-c asmdiff tree gate is green
# (486/486 identical). AppImage build verified 2026-11-26 (it generates its own
# soh.o2r); play-test pending. (Was 41ae6cd3, bumped 2026-10-20 from 9.3.0 / ecd889c2.)
""",
        """# Bumped 64df9cb8 -> develop HEAD 9757ed67 (2026-12-10, version 9.3.2) on
# 2026-12-11 (sweep four, ../../tasks/imps-check-upstreams-and-rebase-patches.md).
# standard-c (36) and ci-appimage (1) replay with no conflict; the rename stream
# (490) conflicted once, at patch 148, resolved by tools/resolve_rename_conflicts.py.
# check_renames all, check_patches_apply and check_upstreamable_applies green; the
# standard-c tree gate is 486/486 identical and the rename stream 479/487 (8 not
# built). The libultraship gitlink moved da6daf1a -> ed401ba3. AppImage build
# verified 2026-12-11 (it generates its own soh.o2r); play-test pending.
# (Was 64df9cb8, bumped 2026-11-26; 41ae6cd3, 2026-10-20, from 9.3.0 / ecd889c2.)
""",
    ),
    # ---- SuperMario64 --------------------------------------------------------
    (
        "n64/SuperMario64/CLAUDE.md",
        """`aefb89b8` (tip of upstream `develop` as of 2026-10-27; bumped from `40eef138`
on 2026-11-26 — 53 game-tree patches + the libultraship doc-region lane; the
replay needed real work, recorded in""",
        f"""`74828c56` (tip of upstream `develop` on 2026-12-10; bumped from `aefb89b8` on
2026-12-11 in sweep four, {SWEEP}: every stream replays with no conflict,
upstream changed three files and no gitlink, and a from-scratch AppImage build is
verified, a 15 MB x86-64 ELF). Before that, `aefb89b8` (2026-10-27 develop) was
bumped from `40eef138` on 2026-11-26 — 53 game-tree patches + the libultraship
doc-region lane; that replay needed real work, recorded in""",
    ),
    (
        "n64/SuperMario64/CLAUDE.md",
        """  **At `aefb89b8` (2026-11-26): 104 of 104 touched files identical** — 47 through
  `../../tools/asmdiff_tree.sh` and the 57 `*.inc.c` files one by one through
  `../../tools/asmdiff.sh`, because the tree gate skips included files.
""",
        """  **At `aefb89b8` (2026-11-26): 104 of 104 touched files identical** — 47 through
  `../../tools/asmdiff_tree.sh` and the 57 `*.inc.c` files one by one through
  `../../tools/asmdiff.sh`, because the tree gate skips included files. It holds at
  `74828c56` without a re-run: upstream changed no `.c` file, header, CMake file or
  gitlink, so every input the gate compiles is the same (sweep four, decision 5).
""",
    ),
    (
        "n64/SuperMario64/Dockerfile",
        "# .github/workflows/main.yml at the imps pin (aefb89b8): one big apt list\n",
        "# .github/workflows/main.yml at the imps pin (74828c56; unchanged since aefb89b8): one big apt list\n",
    ),
    (
        "n64/SuperMario64/installdependencies.sh",
        "# Package list copied from docs/building.md (Fedora section) at the imps pin\n# aefb89b8: the gcc line",
        "# Package list copied from docs/building.md (Fedora section) at the imps pin\n# aefb89b8 (unchanged at 74828c56): the gcc line",
    ),
    (
        "n64/SuperMario64/fetch.sh",
        """# The pinned base commit: tip of upstream's 'develop' branch. Bumped to the
# 2026-10-27 develop HEAD on 2026-11-26 (third sweep,""",
        """# The pinned base commit: tip of upstream's 'develop' branch. Bumped to the
# 2026-12-10 develop HEAD on 2026-12-11 (sweep four,
# ../../tasks/imps-check-upstreams-and-rebase-patches.md): every stream replays with
# no conflict; upstream changed three files and no gitlink; AppImage build verified
# 2026-12-11; play-test pending (the maintainer's).
# Before that, bumped to the 2026-10-27 develop HEAD (aefb89b8) on 2026-11-26 (third sweep,""",
    ),
    # ---- n64 family index ----------------------------------------------------
    (
        "n64/CLAUDE.md",
        """  (https://github.com/HarbourMasters/Shipwright), pin `64df9cb8` (develop HEAD of 2026-11-23,
  bumped from 41ae6cd3 2026-11-26). 36-patch upstream-bound
  `upstreamable-standard-c` stream (assembly-isms → standard C) under the 490-patch
  `upstreamable-rename-decomp` series, plus the ci-appimage patch; all replayed onto the
  new pin with no conflict. `check_renames all`, `check_patches_apply` (527 patches from
  the bare pin) and `check_upstreamable_applies` green; standard-c asmdiff tree gate
  green (486/486) and the rename stream proven codegen-neutral (479/487, 8 not built); LUS gitlink unchanged (`da6daf1a`). AppImage build verified 2026-11-26; **play-test pending**""",
        """  (https://github.com/HarbourMasters/Shipwright), pin `9757ed67` (develop HEAD of 2026-12-10,
  9.3.2; bumped from 64df9cb8 2026-12-11). 36-patch upstream-bound
  `upstreamable-standard-c` stream (assembly-isms → standard C) under the 490-patch
  `upstreamable-rename-decomp` series, plus the ci-appimage patch; replayed onto the new
  pin with one rename conflict, resolved by `tools/resolve_rename_conflicts.py`.
  `check_renames all`, `check_patches_apply` (527 patches from the bare pin) and
  `check_upstreamable_applies` green; standard-c asmdiff tree gate green (486/486) and the
  rename stream proven codegen-neutral (479/487, 8 not built); LUS gitlink da6daf1a →
  ed401ba3. AppImage build verified 2026-12-11; **play-test pending**""",
    ),
    (
        "n64/CLAUDE.md",
        """  (https://github.com/HarbourMasters/2ship2harkinian), pin `7e3d051b`
  (bumped from f1dda4c2 2026-11-26; before that e8757c14 2026-10-19). Two""",
        """  (https://github.com/HarbourMasters/2ship2harkinian), pin `99a989d7`
  (bumped from 7e3d051b 2026-12-11; before that f1dda4c2 2026-11-26). Two""",
    ),
    (
        "n64/CLAUDE.md",
        "gitlink unchanged 7f9b86a5); AppImage build verified 2026-11-26; play-test pending (maintainer's).",
        "gitlink unchanged 7f9b86a5); AppImage build verified 2026-12-11; play-test pending (maintainer's).",
    ),
    (
        "n64/CLAUDE.md",
        "  pin `aefb89b8` (bumped from 40eef138 2026-11-26). 46-patch upstream-bound `upstreamable-standard-c`",
        "  pin `74828c56` (bumped from aefb89b8 2026-12-11; before that 40eef138 2026-11-26). 46-patch upstream-bound `upstreamable-standard-c`",
    ),
    (
        "n64/CLAUDE.md",
        "upstream documentation fix (`upstreamable-eventsystem-guide`) + the book markers in both lanes; all gates green; LUS gitlink 93a1a417 → 37daaa66; AppImage build verified 2026-11-26;",
        "upstream documentation fix (`upstreamable-eventsystem-guide`) + the book markers in both lanes; all gates green; LUS gitlink 37daaa66 (unchanged at this pin); AppImage build verified 2026-12-11;",
    ),
    (
        "n64/CLAUDE.md",
        """  (https://github.com/HarbourMasters/Lighthouse), pin `f757b547` (bumped from
  4e8dfd23 2026-11-26; before that 5c948c59 2026-10-19). 4-patch `fixOnFedora`
  series (a submitted upstream PR) plus the ci-appimage patch; both apply at the
  new pin (gates green; LUS gitlink 62e973ae → 92ed57bc, now from the JeodC
  fork); AppImage build verified 2026-11-26; play-test pending (maintainer's). Podman""",
        """  (https://github.com/HarbourMasters/Lighthouse), pin `6b39bbad` (bumped from
  f757b547 2026-12-11; before that 4e8dfd23 2026-11-26). 4-patch `fixOnFedora`
  series (a submitted upstream PR) plus the ci-appimage patch; both apply at the
  new pin (gates green; LUS gitlink 92ed57bc from the JeodC fork; Torch now from the
  JiggyIndustries fork, so `fetch.sh` syncs submodule URLs); AppImage build verified
  2026-12-11; play-test pending (maintainer's). Podman""",
    ),
    # ---- games/mineclonia ----------------------------------------------------
    (
        "games/mineclonia/CLAUDE.md",
        "- `./fetch.sh` — clone both repos into `checkout/{luanti,mineclonia}`, detach each\n  at its pin. Idempotent.\n",
        "- `./fetch.sh` — clone both repos into `checkout/{luanti,mineclonia}`, detach each\n  at its pin, fetching first when an existing checkout lacks the pin (a pin bump).\n  Idempotent.\n",
    ),
    (
        "games/mineclonia/CLAUDE.md",
        "needed. Verified 2026-11-07: Luanti 5.18.0 + Mineclonia 0.124.1, `SMOKE PASS`.",
        "needed. Verified 2026-12-11 after a from-scratch container build: Luanti 5.18.1 +\n  Mineclonia 0.124.1, `SMOKE PASS` (before that 2026-11-07, Luanti 5.18.0).",
    ),
]

for name, old, new in EDITS:
    path: pathlib.Path = ROOT / name
    text: str = path.read_text()
    count: int = text.count(old)
    if count != 1:
        raise SystemExit(f"{name}: passage found {count} times: {old[:70]!r}")
    path.write_text(text.replace(old, new))
    print(f"edited {name}")
