# imps — check upstreams for updates and rebase our patch series onto them

**Status:** standing log of the upstream sweeps. **Sweep four (2026-12-11) is done,
committed unsigned on branch `sync-upstream-2026-12` for the maintainer to merge; its
section is last.** Sweep three (2026-11-26) is done: every project was bumped and
clean-built that day, SuperMario64 in its own task. Its account is the last section.
Sweeps one and two (2026-10-07/08, 2026-10-19/20) are logged above it as they were
written.

**Priority:** 5

**Difficulty:** 6 (the N64 decomp ports carry most of it; a HarbourMasters bump can be a
large refactor, not line drift)

**Created:** 2026-10-07 (William Emerison Six <billsix@gmail.com>: "look to see for
updates to upstream sources, see what's changed, and see if we can rebase our local
patches on top. … some of the projects may have taken part of my github pull requests …
use your discretion")

## BLUF

For every imps-carried upstream, compare our pinned base SHA against the upstream's
current branch head, summarize what changed, and **attempt the pin-bump operation**
(re-fetch at the new head, replay our `patches/` series with `git am --3way`, resolve,
build, run) where it's clean enough to be worth it. A first-class goal of this pass:
**detect where upstream has merged (part of) the maintainer's GitHub pull requests** —
those patches now apply empty or conflict because the code is already upstream, and the
right move is to **drop/trim them**, not force them. Done = a per-upstream
drift+PR-absorption report, plus, for each upstream we actually bump, an updated
`PIN_SHA` in `fetch.sh` + regenerated `patches/` + refreshed docs, staged as one unit
per upstream, `tools/check_patches_apply.sh` green. Recon is read-only; moving any pin
waits for the maintainer's go-ahead per upstream (see Open questions).

## Context

- **The pin-bump operation is already defined** in the master `CLAUDE.md` ("Working on a
  project — agent contract" → *Pin bumps are a defined operation*): fetch upstream,
  `git am --3way` the series onto the candidate SHA on a branch, resolve conflicts,
  check for **non-textual** breakage (upstream-added references to symbols our series
  renames), build + run, then update `PIN_SHA` in `fetch.sh` (that variable name in
  every project), regenerate the series, and refresh pin references + provenance banners
  in the docs — **one staged unit**. Re-verify every derived artifact against its source
  (the drift table in `n64/CLAUDE.md`).
- **Moving a pin is a deliberate act** (master `CLAUDE.md` Rules): re-verify the series
  applies and the project builds before the new SHA is committed. The agent **stages**;
  the maintainer commits (and imps itself is **never** configured unsigned — do not
  touch `imps/.git/config`'s `commit.gpgsign`; see the Rules section of the master
  `CLAUDE.md`).
- **The gate:** `tools/check_patches_apply.sh [project]` resets each project to its pin
  and runs its own `apply.sh` (real path: stream order, both lanes, pin guard),
  reporting the per-lane commit count. A failure IS the pin-bump conflict surfacing
  early. It leaves each checkout on the fully-applied series and never touches `runDir/`
  (a sibling of the checkout — **sacred**, never deleted/rewritten).
- **standard-c streams have an extra gate:** any replayed rewrite of a decomp's
  assembly-isms must still compile byte-identically — `tools/asmdiff.sh` /
  `tools/asmdiff_tree.sh` (`tasks/reference/imps/standard-c-tooling.md`). After a base
  bump, re-run the asmdiff gate; if upstream changed a touched file, a rename stream may
  need re-cutting under the new base (`tools/resolve_rename_conflicts.py`;
  `tasks/reference/imps/recutting-a-stream-under-a-new-base.md`).
- **Comment-only (docs/book) streams** have `tools/check_comment_only_streams.sh` —
  re-prove after a bump.

### The upstreams today (pin → upstream; read current pins from each `fetch.sh`, these are 2026-10-07)

**n64/ (HarbourMasters PC ports + engine) — code-patch family, `n64/CLAUDE.md`:**

| project | upstream | pin (PIN_SHA) |
| -- | -- | -- |
| OcarinaOfTime | github.com/HarbourMasters/Shipwright | `acdbc651` |
| MajorasMask | github.com/HarbourMasters/2ship2harkinian | `04a1a431` |
| SuperMario64 | github.com/HarbourMasters/Ghostship | `49c5312a` |
| BanjoKazooie | github.com/HarbourMasters/Lighthouse | `6d30df9a` |
| PaperMario | github.com/HarbourMasters/PaperBoat | `424c220f` |
| libultraship | github.com/Kenix3/libultraship | `c151cc91` |

**games/ (`games/CLAUDE.md`):** gzdoom — github.com/ZDoom/gzdoom `99aa489d` + its ZMusic
dep github.com/ZDoom/ZMusic `95efd37c` (two pins in one `fetch.sh`).

**unixutils/ (doc-only carriers, `unixutils/CLAUDE.md`):** ripgrep —
github.com/BurntSushi/ripgrep `4649aa97`; dash — kernel.org primary, mirror
github.com/tklauser/dash `037bbdfd` (v0.5.13.5).

**android/ (doc-only, `android/CLAUDE.md`):** fossify — **multi-repo**, pins in the
`repos` manifest (`android/fossify/repos`, one `url sha` line per repo), not a single
`PIN_SHA`.

### Where the maintainer's merged PRs matter most

The maintainer has open/merged PRs against several of these (the `*-upstream-*` tasks
are the submission side: `tasks/papermario-upstream-patches.md`,
`tasks/ocarina-upstream-standard-c.md`, `tasks/mario64-upstream-standard-c.md`).
**Upstream may have merged some without our knowing.** During recon, for each upstream
check whether our patch subjects / the maintainer's authored commits already appear in
`PIN_SHA..head` (`git log --author=billsix`, subject match, `git log --grep`), and when
replaying, treat an **empty `git am` patch** ("No changes — did you forget to use 'git
add'?") or a conflict-that-is-already-applied as **evidence upstream absorbed it** →
drop that patch from the series, note it in the per-project `CLAUDE.md` patch list,
don't force it.

## Plan

1. **Recon (read-only), per upstream** — `git ls-remote <url>` for the head;
   shallow-fetch and `git log --oneline <PIN_SHA>..<head>` for the changelog; count
   commits, flag big refactors (HarbourMasters rewrites are not line drift). Detect PR
   absorption (above). Produce a report: per upstream — commits behind, headline
   changes, PRs absorbed, rebase risk (clean / conflicts / needs re-cut),
   recommendation.
2. **Report and get per-upstream go-ahead** (Open question 1). Do not move pins in
   recon.
3. **Per approved upstream, do the pin-bump operation** (defined above): branch at the
   candidate SHA, `git am --3way` the series, resolve, drop absorbed patches, re-run the
   family gates (`check_patches_apply.sh`, asmdiff for standard-c, comment-only for
   docs/book), **build + run** (host scripts; podman where it exists), then update
   `PIN_SHA`/`repos`, regenerate `patches/`, refresh pins + provenance banners + drift
   tables, and **stage** the unit. One upstream per unit.
4. **Report exceptions afterward** (bulk done / opted-out / outright-skipped and why),
   per the "use your discretion" contract.

## Recon results (2026-10-07, overnight run — read-only `git ls-remote` vs each `PIN_SHA`)

**All 10 upstreams are BEHIND** their default-branch head:

| project | upstream | pinned | head (default branch) |
| -- | -- | -- | -- |
| OcarinaOfTime | HarbourMasters/Shipwright | `acdbc651` | `ecd889c2` |
| MajorasMask | HarbourMasters/2ship2harkinian | `04a1a431` | `e8757c14` |
| SuperMario64 | HarbourMasters/Ghostship | `49c5312a` | `40eef138` |
| BanjoKazooie | HarbourMasters/Lighthouse | `6d30df9a` | `5c948c59` |
| PaperMario | HarbourMasters/PaperBoat | `424c220f` | `089ffd17` |
| libultraship | Kenix3/libultraship | `c151cc91` | `759b1340` |
| gzdoom | ZDoom/gzdoom | `99aa489d` | `c26ce2e6` |
| ZMusic | ZDoom/ZMusic | `95efd37c` | `d3b73079` |
| ripgrep | BurntSushi/ripgrep | `4649aa97` | `3fce3b5b` |
| dash | tklauser/dash | `037bbdfd` | `057cd650` |

Note: `ls-remote HEAD` is the default branch; some pins were taken from a specific
branch (see each `fetch.sh` comment) — confirm the right branch before computing the
commit delta for a bump.

**Correction — the tag-pinned projects were re-checked against their latest RELEASE TAG,
not HEAD:**

- **gzdoom** (pin `g4.14.2`): latest stable tag is `g4.14.2` (`g4.15pre` is a
  pre-release) → **UP-TO-DATE**.
- **ZMusic** (pin `1.3.0`): latest tag `1.3.0` → **UP-TO-DATE**.
- **dash** (pin `v0.5.13.5`): latest kernel.org tag `v0.5.13.5` (the GitHub mirror has
  no tags) → **UP-TO-DATE**.
- **ripgrep** (pin `14.1.1` commit): latest release `15.2.0` (commit `e89fff89`) →
  **BEHIND, major-version jump 14→15**.

So the real behind set is: **ripgrep** (→15.2.0), the five HarbourMasters games
(develop-branch HEADs), and the standalone **libultraship** carrier. gzdoom/ZMusic/dash
need no bump.

## Rebase-feasibility probe results (2026-10-07, overnight run)

Method: in each existing checkout, `git fetch --depth 1` the new upstream head, detach
to it, and `git am --3way` the patch series (by `patches/ORDER`). Pure feasibility test
— no build. Every checkout was **restored to its prior applied state** afterward; no
pins were moved.

| project | target | series | rebase result |
| -- | -- | -- | -- |
| **PaperMario** | develop `089ffd17` | 2 (upstream-candidates) | **CLEAN** — both apply, still unmerged upstream |
| **BanjoKazooie** | develop `5c948c59` | 4 (upstream-candidates) | **CLEAN** — all apply, still unmerged |
| **SuperMario64** | develop `40eef138` | 51 (standard-c 46 + cheats 3 + book 1 + cand 1) | **CLEAN textually** — all 51 apply; the standard-c codegen-identity (asmdiff) invariant still needs a build to re-verify |
| **ripgrep** | tag `15.2.0` (`e89fff89`) | 3 (docs) | **CONFLICT** — 0001/0002 apply, 0003 conflicts in `crates/searcher/src/searcher/glue.rs` (code restructured 14→15) |
| **MajorasMask** | develop `e8757c14` | 1 (upstream-candidates) | **DONE 2026-10-08** — 0001 replayed (playback.c guard conflict resolved); 0002 (BUILDING.md audio libs) dropped, upstream absorbed it; LUS bumped to 1.3.1-490; gate green, built + play-tested (needed a clean rebuild); archived `tasks/archive/mm/2026/10/08/mm-pin-bump.md` |
| **OcarinaOfTime** | develop `ecd889c2` (9.3.0) | 525 (standard-c 36 + personal 489) | **DONE 2026-10-08** — both streams re-cut onto `ecd889c2`, re-gated (478/486 byte-identical + 8 accepted explained diffs), built + play-tested; archived `tasks/archive/ocarina/2026/10/08/ocarina-pin-bump.md` |
| gzdoom / ZMusic / dash | — | — | **UP-TO-DATE** (latest release tag already pinned) |
| libultraship (carrier) | — | — | **out of scope** — a tag-by-tag documentation crawl (no patch series), advanced deliberately by the maintainer, not a rebase target |

**Merged-PR check:** every clean patch applied as a real change (non-empty `git am`), so
upstream has **not** absorbed any of the maintainer's `upstream-candidates` yet —
nothing to drop.

**Why no pins were bumped:** completing an n64 pin bump requires (a) re-verifying the
derived artifacts (`Dockerfile`/`installdependencies.sh`/`build.sh`/`run.sh`) against
the new upstream's CI/docs/LUS per `tasks/reference/imps/derived-artifact-drift.md`, (b)
for standard-c, re-running `tools/asmdiff.sh` per patch against the new compile flags,
and (c) a **build + play-test**, which is the maintainer's and cannot be done
autonomously. So the three clean games are **ready to bump pending that verification** —
the rebase (the hard, conflict-prone part) is confirmed clean. See the open questions.

## Decisions (William Emerison Six <billsix@gmail.com>, 2026-10-07)

- **Run autonomously:** after the read-only recon, proceed and bump every upstream whose
  rebase is clean — dropping/trimming PR-absorbed patches — without asking per upstream.
  **But when an item requires too much discretion, STOP on that item and log it in this
  task as a new open question** (don't guess, and don't force it); keep going on the
  rest. A standard-c re-cut, a large HarbourMasters refactor, or an ambiguous "did
  upstream really absorb this patch?" call are the typical stop-and-log cases.

## Notes / decisions (my discretion, adjustable)

- **Recon spans all families**, but the **rebase effort is ranked**: the code-patch
  families (n64, games) first — that's where "rebase our local patches" bites and where
  PRs get merged — then the doc-only carriers (unixutils, android), whose streams are
  comment-only and cheaper.
- **libultraship is shared** by the n64 games; bump it coherently with the game(s) that
  consume it, not in isolation (a game's pin and its LUS submodule move together).
- ROM/asset acquisition stays out of scope; `runDir/` is sacred and untouched
  throughout.

## Execution log (2026-10-08, agent)

**Clean game bumps DONE (patches/pin/derived-artifacts/docs updated; gate green; BUILD +
play-test are the maintainer's):**

- **PaperMario `1.0.1` → `1.0.2`** (`b721efd6`) — **CORRECTION: PaperMario is
  tag-pinned, not develop** (the overnight target was develop HEAD, wrong); bumped to
  the newest release tag. Both lanes clean. **torch submodule moved upstream**
  (JeodC/Torch-LH `pm64` → HarbourMasters/Torch `main` `72960ca1`; the fork is no longer
  public) → added `git submodule sync` to `fetch.sh`. libultraship
  `7aa03b6c`→`3e3cd2ed`. Also **fixed a pre-existing bug in
  `tools/check_patches_apply.sh`** (it hardcoded the LUS submodule path as
  `libultraship`; PaperMario's is `external/libultraship`) → now read from
  `.gitmodules`.
- **BanjoKazooie develop `6d30df9a` → `5c948c59`** (2026-10-03 HEAD) — 4 patches clean;
  derived artifacts unchanged (Linux apt list, `GeneratePortO2R`, `BUILDING.md`);
  upstream only restructured CI + bumped version 1.0.0→1.1.0; libultraship
  `2917d0f4`→`62e973ae`.
- **SuperMario64 develop `49c5312a` → `40eef138`** (2026-09-10 HEAD) — all 51 game-tree
  patches + the libultraship doc-region lane replay clean; both book streams still
  PROVEN comment-only; derived artifacts unchanged; libultraship `c151cc91`→`93a1a417`.
  **STILL PENDING (needs a build):** the standard-c **codegen-identity re-verification**
  (`tools/asmdiff.sh` per standard-c patch at the new compile flags) — patches APPLY
  clean but codegen-identity is not yet re-proven at this pin.

General finding: **per-game pin policy matters** — PaperMario is tag-pinned; BK/SM64/MM
are develop-pinned (each `fetch.sh` says which). A submodule can change URL on a bump
(PaperMario's torch) — `git submodule sync` in `fetch.sh` handles it.

**ripgrep 14.1.1 → 15.2.0 DONE** (tag-pinned, bumped to latest release — a major jump).
The 3 comment-only docs patches replay; patch 0003's `glue.rs` doc comment re-placed
after upstream inserted a `consume_remaining()` method 14→15 (the `fill()` docstring
still describes the code). **PROVEN comment-only** (glue.rs tokenizes identically after
stripping comments). Pin updated in BOTH `fetch.sh` and the Dockerfile `RIPGREP_PIN`
ARG. PENDING (maintainer): `make image` to re-warm the offline Cargo cache.

## Next actions (DECIDED 2026-10-08 by the maintainer — all "yes"; NOT started)

1. **Bump the three clean-rebasing games — PaperMario, BanjoKazooie, SuperMario64 — the
   agent does it** ("yes you do it"). Per game: set the new `PIN_SHA` in `fetch.sh` (+
   pin comment), replay the series (`git am --3way`),
   `git format-patch --no-cover-letter --base=<new> <new>..HEAD -o patches/<stream>/` to
   regenerate, re-verify the derived artifacts against the new upstream
   (`tasks/reference/imps/derived-artifact-drift.md`: Dockerfile vs new CI,
   `installdependencies.sh` vs new docs, `build.sh`/Makefile target names, `run.sh`
   OpenGL-seed vs the new LUS enum + ROM hashes), refresh the per-project `CLAUDE.md`,
   and **stage** it. **SM64 additionally:** re-run `tools/asmdiff.sh` per standard-c
   patch (needs a build) to re-prove codegen-identity. The **build + play-test is the
   maintainer's** — the agent hands over a staged, derived-artifact-checked bump; the
   maintainer confirms by building/playing. Targets: PaperMario `089ffd17`, BanjoKazooie
   `5c948c59`, SuperMario64 `40eef138`.
2. **ripgrep 14.1.1 → 15.2.0 — the agent resolves and bumps it** ("yes"). Patches
   0001/0002 apply; 0003 conflicts because `crates/searcher/src/searcher/glue.rs` was
   restructured 14→15. Re-place the "three search strategies" doc comment in the new
   code, re-prove comment-only (`tools/check_comment_only_streams.sh ripgrep`),
   regenerate the docs stream, bump the pin + comments to `15.2.0` (`e89fff89`), update
   the ripgrep reference docs, stage.
3. **MajorasMask and OcarinaOfTime get their own dedicated pin-bump tasks** ("yes, write
   it as a todo"). Both **DONE 2026-10-08** and archived:
   `tasks/archive/mm/2026/10/08/mm-pin-bump.md` and
   `tasks/archive/ocarina/2026/10/08/ocarina-pin-bump.md`. MM's audio-crash fix collided
   with upstream's reworked `playback.c` (resolved) and its docs patch was absorbed
   upstream; OoT's standard-c collided at `z_kaleido_collect.c` and its rename stream
   was re-cut on the new standard-c tip — both now done.

## Open questions

None open — all three decisions are answered above and queued (1 and 2 for the agent to
execute next; 3 filed as their own task docs).

## Resync 2026-10-19 (agent, unattended batch — "resync like you did before, rebase my patches")

Fresh recon (`git ls-remote` vs each `fetch.sh` PIN_SHA / latest release tag) and the
clean bumps done per the autonomous contract (bump clean replays, stop-and-log the hard
ones; BUILD + play-test remain the maintainer's).

| upstream | prior pin | current | action |
| -- | -- | -- | -- |
| **BanjoKazooie** (Lighthouse develop) | `5c948c59` | `4e8dfd23` | **BUMPED + committed** — 4-patch series replays clean (content byte-identical, gate green), LUS gitlink unchanged `62e973ae`, Torch→`72960ca1`, CI change was plumbing-only. |
| **MajorasMask** (2ship develop) | `e8757c14` | `f1dda4c2` | **BUMPED + committed** — 1-patch audio fix replays clean (byte-identical, gate green, upstream has NOT absorbed it), LUS gitlink unchanged `7f9b86a5`. |
| **SuperMario64** (Ghostship develop) | `40eef138` | `40eef138` | **UP-TO-DATE** — no change since the 2026-10-08 bump. |
| ripgrep | `e89fff89` (15.2.0) | 15.2.0 | **UP-TO-DATE**. |
| gzdoom / ZMusic | g4.14.2 / 1.3.0 | same | **UP-TO-DATE** (latest release tags). |
| dash | v0.5.13.5 | — | **UP-TO-DATE** (GitHub mirror carries no tags; kernel.org authoritative, unchanged since the 2026-10-07 recon). |
| **OcarinaOfTime** (Shipwright develop) | `ecd889c2` (9.3.0) | `41ae6cd3` | **RE-CUT + BUMPED 2026-10-20.** standard-c (36) replays byte-clean onto `41ae6cd3`; the rename stream was re-cut onto it (`resolve_rename_conflicts.py`: 2 conflicts / 8 blocks, 0 by hand) + a 2nd tail patch (0490) reconciling a develop-new `func_800FA0B4`→`Audio_GetActiveSeqId` comment reference → now **490** personal patches. `check_renames all` green; `check_patches_apply` green (526 patches from the bare new pin). LUS `62e973ae`→`da6daf1a`. **asmdiff codegen re-gate + build + play-test PENDING** — the build-requiring part (asmdiff needs a *configured* Shipwright tree; see the master `CLAUDE.md` asmdiff note). |
| **PaperMario** (PaperBoat, tag-pinned) | `1.0.2` (`b721efd6`) | **`1.0.3`** (`7f038b85`) | **BUMPED 2026-10-20 (build-verified).** Fresh PaperBoat clone at 1.0.3; the 2 game-tree patches replay clean (`check_patches_apply` green). The libultraship-lane Vulkan fix was **DROPPED** — upstream (JeodC `lus-converge`, LUS `3e3cd2ed`→`7f1bd60e`) independently shipped the identical null-Context guard (`vk_resource_manager()`/`ConsoleVariables()` + same call-site rewrites incl. `DrawTriangles`), so the patch is absorbed. torch unchanged (`72960ca1`); config.yml/ROM hashes + `ninja-release` preset unchanged. Build-verified in-sandbox (host `build.sh` → 38 MB `Paperboat` ELF, link green); play-test the maintainer's. |
| fossify (android, multi-repo) | — | — | **NOT SWEPT** this round (manifest `repos` pins + the "add remaining Fossify apps" task are a separate effort). |

**What the agent did:** bumped the two clean develop games (BanjoKazooie `4e8dfd23`,
MajorasMask `f1dda4c2`) — each its own staged+committed unit, patches regenerated,
`check_patches_apply` green, derived artifacts re-checked, docs refreshed. Everything
else is up-to-date, or stopped-and-logged above (OoT standard-c re-cut; PaperMario
fresh-clone tag bump). The commits are the agent's under the maintainer's
unattended-batch authorization (per-command `commit.gpgsign=false`, never written to
imps's `.git/config`).

## Sweep three, 2026-11-26 (agent; the maintainer committed the result)

One account of the day, in order: the recon, the decisions, the bumps, and what was left
open.

### 1. Recon (read-only)

William Emerison Six <billsix@gmail.com> asked for a recon of both carriers ("do the
recon for both"), and defined the request: "rebase" and "sync" mean the same thing, and
where a project has no patches a sync is moving the pin and checking that the project
still works. That definition went into `CLAUDE.md` ("Staying current with upstream").

The recon compared each pin with upstream using `git ls-remote`; for the develop-pinned
games it counted commits and files with a blobless bare clone kept outside the repo.
Tag-pinned projects were compared with the newest release tag (version-sorted,
pre-releases excluded), not with a branch head. It found:

| Project | Pin | Upstream now | Behind by | What it carried (patches per stream) | Work the recon expected |
| -- | -- | -- | -- | -- | -- |
| OcarinaOfTime (Shipwright `develop`) | `41ae6cd3` | `64df9cb8` (2026-11-23) | 20 commits, 46 files | standard-c 36, rename-decomp 490, ci-appimage 1 | rebase; the rename stream is re-cut (`tools/resolve_rename_conflicts.py`), then both asmdiff checks |
| MajorasMask (2ship2harkinian `develop`) | `f1dda4c2` | `7e3d051b` (2026-11-23) | 26 commits, 119 files | audio-64bit 1, ci-appimage 1 | rebase |
| SuperMario64 (Ghostship `develop`) | `40eef138` | `aefb89b8` (2026-10-27) | 11 commits, 211 files | standard-c 46, cheats 3, book 2, ci-appimage 1, fedora-shaderc-deps 1 | rebase, then asmdiff for standard-c and the comment-only proof for book |
| BanjoKazooie (Lighthouse `develop`) | `4e8dfd23` | `f757b547` (2026-11-16) | 48 commits, 570 files | fixonfedora 4, ci-appimage 1 | rebase; the largest upstream change of the four |
| ripgrep (tag-pinned) | `e89fff89` (15.2.0) | 16.0.0 (`669cb4c7`) | a major release | docs 3 | rebase, then the comment-only proof; the pin also lives in the Dockerfile's `RIPGREP_PIN` |
| dash (tag-pinned, kernel.org) | `037bbdfd` (v0.5.13.5) | v0.5.13.6 (`0a896bfc`) | one release | docs and book, 6 in all | rebase, then the comment-only proof. `unixutils/dash/fetch.sh` cites `tasks/reference/dash/`, which does not exist yet (`tasks/dash-refdocs-and-book.md` is open) |
| fossify (18 repos, each pinned to a release tag) | see below | see below | 11 of 18 behind | 7 in all, comment-only | per repo: rebase where it has a stream, sync where its streams are empty |

The recon's patch counts had two errors, found later during the replays: SuperMario64's
`book` stream is one patch stored in two files, not two patches, and its `cheats` stream
is 3 as listed.

Already current: PaperMario (1.0.3, `7f038b85`), gzdoom (g4.14.2) with ZMusic (1.3.0),
mineclonia (Luanti 5.18.0, Mineclonia 0.124.1), and seven fossify repos (Calculator,
Camera, Clock, Contacts, Launcher, Notes, Paint). The standalone libultraship carrier
was not a target; upstream `HEAD` was `759b1340`, unchanged since 2026-10-07.

Two checks were still pending from sweep two as far as this file recorded: the
standard-c codegen check for SuperMario64 at `40eef138` and for OcarinaOfTime at
`41ae6cd3`.

### 2. Decisions (William Emerison Six <billsix@gmail.com>, 2026-11-26, in the order they were made)

1. **The third sweep went ahead** under the 2026-10-07 contract (bump what replays
   cleanly, stop and log what needs judgment), in the order MajorasMask, BanjoKazooie,
   SuperMario64, dash, ripgrep, OcarinaOfTime. The agent staged each unit; the
   maintainer committed.
2. **fossify was taken out of the sweep** and made its own job,
   `tasks/archive/fossify/2026/11/26/fossify-sync-upstream-pins.md`, because moving five
   documented apps many releases looked like a documentation refresh more than a pin
   bump. (It turned out to replay with no conflict; that task has the record.)
3. **Commit `da20e784` stayed unsigned.** The agent had made it earlier that day with
   signing switched off in imps's own config, against the rule in `CLAUDE.md`; the
   override was removed, and since the commit was already pushed the maintainer chose
   not to re-sign it.
4. **Whatever a sync cannot resolve gets a task**, not a line in a log. This came from
   the sibling repo impo losing an upstream the same day, and went into `CLAUDE.md`
   ("Staying current with upstream"). It is why SuperMario64 and the rename-stream check
   below each have their own task.
5. **Every sync or rebase ends with a clean build made by the agent.** Ruled after the
   sweep and the SuperMario64 bump were committed, when the maintainer pointed out that
   the carrier has everything needed to build. It went into `CLAUDE.md` ("Every sync or
   rebase ends with a clean build") and was applied the same day to every project bumped
   (section 5). Until then the sweeps had left the build to the maintainer.

### 3. The bumps

Each bump was done in the project's checkout on scratch branches and regenerated into
`patches/`. The agent committed nothing in imps. The scripts are in
`tasks/adhoc/imps-third-sweep/`.

| Project | Old pin | New pin | Result |
| -- | -- | -- | -- |
| MajorasMask | `f1dda4c2` | `7e3d051b` | **Bumped.** The audio patch replays as it is. The ci-appimage patch conflicted in `.github/workflows/main.yml`: upstream quieted the log output (`-qq`, `--quiet`) of the inline dependency steps the patch deletes. Resolved by hand: the deletion stands, upstream's edits to the other job are kept. libultraship gitlink unchanged (`7f9b86a5`). `check_patches_apply` and `check_upstreamable_applies` green. |
| BanjoKazooie | `4e8dfd23` | `f757b547` | **Bumped.** The 4 fixonfedora patches replay as they are. The ci-appimage patch conflicted in `.github/workflows/main.yml`: upstream added a "Fetch commit history" step directly above the block the patch deletes. Resolved by hand: the new step is kept, the deletion stands. libultraship gitlink `62e973ae` → `92ed57bc`, now taken from the JeodC fork (branch `bk-lighthouse`); Torch `72960ca1` → `7f5d55f9`; project version 1.2.2. The build-linux apt list and `docs/BUILDING.md` are unchanged. Both gates green. |
| SuperMario64 | `40eef138` | (not moved) | **Stopped and logged.** Upstream rewrote how cheats are configured (a feature registry), so the three `cheats/` patches need a port, not a replay. Own task: `tasks/archive/mario64/2026/11/26/mario64-bump-pin-port-cheats-to-feature-registry.md`, which also records what the trial replay found for the other streams and two defects in the series at the current pin. The checkout is back on the full series at `40eef138`. |
| dash | v0.5.13.5 | v0.5.13.6 (`0a896bfc`) | **Bumped.** The 6 docs patches replay with no conflict; comment-only gate green. |
| ripgrep | 15.2.0 | 16.0.0 (`669cb4c7`) | **Bumped.** The 3 docs patches replay with no conflict; comment-only gate green. `RIPGREP_PIN` in the Dockerfile moved with it. The sweep did not rebuild the image; 16.0.0 raises `rust-version` from 1.85 to 1.96. The rebuild and an offline compile were done later the same day (section 5). |
| OcarinaOfTime | `41ae6cd3` | `64df9cb8` | **Bumped.** standard-c (36), the rename stream (490, on the standard-c tip) and ci-appimage (1) all replay with no conflict; `tools/resolve_rename_conflicts.py` was not needed. 21 patch files changed in content (moved context: 19 rename patches, standard-c 0032 and 0036), the rest only in hashes. `check_renames.py all`, `check_patches_apply` (527) and `check_upstreamable_applies` green. libultraship gitlink unchanged (`da6daf1a`); upstream's workflows changed only their runner images. Assembly check 1 (standard-c against the new pin, `tools/asmdiff_tree.sh`): **486 of 486 files identical, none skipped**, against a cmake tree configured in a sandbox-only directory at the standard-c tip. Assembly check 2 (the rename stream) cannot pass as documented and has its own task, `tasks/archive/ocarina/2026/11/26/ocarina-rename-stream-codegen-check-across-renames.md`; the stand-in is the conflict-free replay plus `check_renames.py all`. |

No patch had been absorbed by upstream. The sweep left build and play-test to the
maintainer, as the two earlier sweeps had; that changed later the same day (decision 5,
section 5).

What the replays taught is in
`tasks/reference/imps/replaying-a-series-onto-a-new-pin.md`, written from this sweep: a
fuzz retry (`patch -F3`) misplaced one of SuperMario64's cheat blocks without any
complaint, so the script that did it was deleted and conflicts in code are resolved by
reading them; the ci-appimage patch conflicts whenever upstream edits near the workflow
block it deletes (three projects that day, one standard resolution); a regenerated patch
can leave a stale file behind; and the assembly gate skips files its configured tree
does not list, and every `*.inc.c` file.

### 4. What the sweep stopped on

- **SuperMario64** was not bumped in the sweep. Upstream had reorganised the file all
  three cheat patches edit, so it was filed as
  `tasks/archive/mario64/2026/11/26/mario64-bump-pin-port-cheats-to-feature-registry.md`.
  Its standard-c codegen check, pending since sweep two, moved into that task with it.
- **The rename stream's codegen check** could not pass as `CLAUDE.md` described it:
  `tasks/archive/ocarina/2026/11/26/ocarina-rename-stream-codegen-check-across-renames.md`.
  The maintainer chose a rename-aware comparison; it was built the same day
  (`tools/asmdiff_across_renames.py`) and the stream passed at the new pin: 479 of 487
  files identical, 8 not built, none differing.

### 5. Afterwards, the same day

1. **The SuperMario64 bump.** The maintainer decided the three cheats go into upstream's
   feature registry and asked for an upstream documentation patch found on the way
   (`tasks/archive/mario64/2026/11/26/mario64-upstream-eventsystem-guide-feature-reads.md`).
   The bump was then done as its own task: pin `aefb89b8`, all gates green, standard-c
   codegen identical for 104 of 104 files.
2. **Clean builds of everything bumped** (decision 5). MajorasMask, BanjoKazooie and
   OcarinaOfTime each produced a valid AppImage from scratch
   (`tools/verify_appimage_builds.sh`). dash compiled and its shell ran. ripgrep's image
   was rebuilt and 16.0.0 compiled offline, which closed the image rebuild the sweep had
   left open. fossify had been built in its own task. SuperMario64's first build failed
   at packaging because of a defect in its ci-appimage patch that predated the bump (the
   patch put the asset archive at the repo root; cpack reads it from the build
   directory); the patch was fixed and the second build passed. Its task has the detail.
3. **What the builds did not cover.** The game builds bundled each port's existing asset
   archive, generated at an earlier pin (`tasks/n64-container-generate-o2r.md`), and
   nothing was play-tested; play-tests stayed with the maintainer.

## Sweep four, 2026-12-11 (agent, unattended, committed unsigned on a branch)

### Authorization, and how it differs from the earlier sweeps

William Emerison Six <billsix@gmail.com>, 2026-12-11: sync imps from upstream and replay
the patches "unsigned in a branch, while I am away for work, using your discretion and
logging any important decisions you made". The same day the maintainer made that the
standing rule (`CLAUDE.md`, Rules: "Commits in imps follow the master conventions"),
replacing the earlier stage-only rule. So:

- Every commit is made with `git commit --no-gpg-sign` on the command line. imps's
  `commit.gpgsign` setting is never touched (its `.git/config` is bind-mounted from the
  host; `CLAUDE.md`, "Rules").
- **The maintainer's own staged work stays his.** 41 files from the 2026-12-04 trailing-
  comma batch (`tools/`, `tools/standard-c/`, `n64/OcarinaOfTime/tools/`, the two
  `assembly-isms` batch folders under `tasks/adhoc/`, one task and two book docs) were
  staged and uncommitted when the sweep started. The branch is created with
  `git switch -c`, which carries the index along, and every sweep commit names its paths
  (`git commit --only -- <paths>`), so those 41 stay staged and in none of the sweep's
  commits. If a bump needs to edit one of them, the sweep stops on that project and logs
  it.

### Contract (unchanged from sweeps two and three)

Recon first (read-only `git ls-remote`, blobless bare clones outside the repo for
counts; tag-pinned projects against the newest release tag, version-sorted). Then, per
project in the checkout on scratch branches: replay the series onto the new head with
`git am --3way`, read and resolve conflicts (never a fuzz retry; see
`tasks/reference/imps/replaying-a-series-onto-a-new-pin.md`), regenerate `patches/`,
move `PIN_SHA`, refresh pin references in the docs, and run the gates:
`tools/check_patches_apply.sh`, `tools/check_upstreamable_applies.sh`, the comment-only
proof for docs and book streams, both assembly checks for the standard-c and rename
streams. **Every bumped project then gets a clean build made by the agent**
(`CLAUDE.md`, "Every sync or rebase ends with a clean build";
`tools/verify_appimage_builds.sh` for the N64 ports). One commit per bumped project.
`runDir/` is never touched.

**Discretion:** the clean bulk runs without stopping. A judgment call (a conflicting
rebase that changes meaning, a re-cut, a large upstream refactor, an ambiguous "did
upstream absorb this patch?", a project that no longer builds) is logged below and, if
it cannot be settled in the sweep, gets its own task (`CLAUDE.md`, "Whatever a sync
cannot resolve gets a task"); the project's pin then stays where it was.

**Scope:** every family, fossify included (`tools/sync_fossify_pins.sh`; sweep three had
split fossify off only because it looked like a documentation refresh).

### Decisions log

Each judgment call made during the run, with its reason, in the order made.

1. **Recon (2026-12-11, read-only).** Moved: BanjoKazooie `f757b547` → `6b39bbad` (6
   commits, 41 files), MajorasMask `7e3d051b` → `99a989d7` (6, 17), OcarinaOfTime
   `64df9cb8` → `9757ed67` (34, 46; project version 9.3.2), SuperMario64 `aefb89b8` →
   `74828c56` (3, 3), and Luanti for `games/mineclonia` 5.18.0 → 5.18.1 (`d4692a50`).
   Current: PaperMario (1.0.3), ripgrep (16.0.0), dash (v0.5.13.6), GZDoom (g4.14.2) and
   ZMusic (1.3.0), Mineclonia (0.124.1), and all 18 fossify repos (each at its newest
   release tag, so `tools/sync_fossify_pins.sh` has nothing to move). The standalone
   libultraship carrier stays out, as in sweep three: its pin tracks the reference-doc
   crawl, not an upstream head. No new commit upstream is the maintainer's: none of the
   four ports absorbed a patch.
2. **One replay script for every port**,
   `tasks/adhoc/imps-sweep-four/replay_project.sh`, instead of sweep three's two
   (`replay_independent_streams.sh` handled only streams on the bare pin;
   `replay_ordered_streams.sh` generated every stream from the pin, which would add
   prerequisite lines to an upstreamable unit). It cuts each stream the way the current
   files were cut, read from their footers: the streams in `ORDER` stack, an
   upstreamable stacked stream takes the stream below as `--base`, a personal one keeps
   `--base=<pin>`; every other upstreamable stream is replayed alone on the bare pin. It
   fetches with `--no-recurse-submodules`: BanjoKazooie's recursive fetch failed because
   the Torch commit at the new pin is not on the old Torch remote.
3. **BanjoKazooie's `fetch.sh` now runs `git submodule sync --recursive`** before
   `submodule update`, as PaperMario's does. Upstream moved Torch from
   HarbourMasters/Torch to the JiggyIndustries fork (`7f5d55f9` → `d4b40a0d`); without
   the sync an existing checkout, the maintainer's included, keeps fetching from the old
   remote and cannot check the new commit out. A fresh clone was never affected.
4. **OcarinaOfTime's rename stream conflicted once**, at patch 148 of 490
   (`func_80A9CB18` → `EnKz_UpdateTextId`): upstream wrapped the call site's condition
   in `GameInteractor_Should(VB_KING_ZORA_1PT0, …)`. A pure-rename conflict, resolved
   with `tools/resolve_rename_conflicts.py` through
   `tasks/adhoc/imps-sweep-four/recut_rename_stream.sh` (sweep three's loop, with its
   log path made a parameter): upstream's new condition is kept and the call renamed.
   Read and checked by hand afterwards. The other 489 and both other streams replayed
   with no conflict.
5. **SuperMario64's standard-c codegen check was not re-run.** Upstream changed three
   files (`src/port/Engine.cpp`, `src/port/interpolation/FrameInterpolation.cpp`, a
   font), no `.c` file, no header, no CMake file and no gitlink. The gate compiles only
   the `.c` files that differ between the pin and the standard-c tip, so every input it
   would compile is the same as at the 2026-11-26 run (104 of 104 identical), and so is
   its result. The comment-only proof for the book stream was re-run: proven.
6. **OcarinaOfTime's gates at `9757ed67`**: `check_upstreamable_applies` (3 units),
   `check_patches_apply` (527 from the bare pin) and `check_renames.py all` (487 rename
   commits, 3,781 renames, every one total) green. Assembly check 1,
   `tools/asmdiff_tree.sh 9757ed67 <standard-c tip>` against a tree configured in the
   session's scratch directory with the checkout at the standard-c tip: **486 of 486
   identical, 0 skipped**. Assembly check 2, `tools/asmdiff_across_renames.py` from the
   standard-c tip to the rename tip: **479 of 487 identical, 0 differ, 0 error, 8 not
   built**, the same result as sweep three. Upstream moved the libultraship gitlink
   `da6daf1a` → `ed401ba3`, the project version to 9.3.2, and linuxdeploy's download in
   `CMake/Packaging.cmake`; nothing the drift table derives from (`generate-builds.yml`,
   `linux-build-deps/dnf.txt`) changed.
7. **BanjoKazooie's first clean build failed on the network, not on us.** GitHub
   answered 504 for libultraship's `stb_image.h` download (`github.com/.../raw/...`)
   while `raw.githubusercontent.com` served the same file; the retry an hour later
   built. No task: nothing of ours to fix.
8. **Mineclonia's `fetch.sh` could not bump a pin.** With a checkout already present it
   ran `git checkout <new pin>` without fetching, and failed (`unable to read tree`). It
   now fetches when the checkout lacks the pin; a second run is a no-op. The first smoke
   run had passed against the stale 5.18.0 tree, so the build and smoke were re-run,
   from scratch, at 5.18.1.
9. **The pin docs were edited by one script**,
   `tasks/adhoc/imps-sweep-four/update_pin_docs.py`, which replaces exact passages and
   stops if any is not found once.

### Result

Every moved project is bumped, gated and built from scratch; commits on
`sync-upstream-2026-12`:

| Project | Pin | Replay | Clean build |
| -- | -- | -- | -- |
| BanjoKazooie | `6b39bbad` | no conflict | AppImage, 14 MB |
| MajorasMask | `99a989d7` | no conflict | AppImage, 16 MB |
| OcarinaOfTime | `9757ed67` (9.3.2) | one rename conflict, resolved by tool | AppImage, 22 MB |
| SuperMario64 | `74828c56` | no conflict | AppImage, 15 MB |
| mineclonia (Luanti) | `5.18.1` | no patches | container build + `SMOKE PASS` |

Nothing went unresolved, so no task was filed. Owed to the maintainer: the four
play-tests (on his host), and the decision on the sweep scripts in
`tasks/adhoc/imps-sweep-four/` (one-shot records; `git rm` them when this log no longer
needs them, or promote `replay_project.sh` to `tools/` for sweep five).

### The branch rebased onto master (2026-12-21)

`master` gained 17 commits while the branch waited, among them an mdformat rewrap of
every tracked Markdown file. The ten commits were replayed onto it (agent, unattended,
unsigned; William Emerison Six <billsix@gmail.com>: "see if you can rebase
sync-upstream-2026-12 from imps onto master, use your discretion"). Ten Markdown files
conflicted; each was merged three-way after giving the base and the branch's side
master's formatting (blank lines between header fields, then the pinned mdformat from
`tools/mdformat-requirements.txt`), with no conflict left. A first attempt that simply
took the branch's text dropped master's new paragraphs in `CLAUDE.md` and
`n64/SuperMario64/CLAUDE.md`; it was discarded. Checked afterwards: outside Markdown,
the rebased branch differs from the old one by exactly master's changes; each Markdown
file equals the old branch's version in master's formatting, plus those two paragraphs.
The old tip stays on `backup/sync-upstream-2026-12-pre-rebase` until the merge.
