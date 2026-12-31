# imps — Island of Misfit Patches Storage

Patch carrier for third-party projects, replacing maintained forks. The maintainer has
git work he wants applied to other people's projects without managing GitHub forks of
them: imps stores the patch series plus the scripts that fetch pristine upstream source
at a pinned commit, apply the patches, and build/run the result. **The baseline every
project facilitates is a native host build** — fetch, install dependencies, build, run,
all from plain host scripts; a podman `Dockerfile`/`Makefile` is welcome on top (most
projects have one) but is an extra convenience, never the only way in. One folder per
project; each folder is self-contained.

## Documentation structure — four tiers, docs live in imps, patches carry code

**Dividing principle: a patch carries only code (what must live inside upstream's own
files); everything purely the maintainer's — CLAUDE.md content, task docs, reference
docs — lives natively in imps** (editing it is a plain file edit, no patch regeneration,
and it never rides a pin-bump rebase). The tiers exploit Claude Code's
ancestor-CLAUDE.md loading (a session anywhere under `imps/` auto-loads every CLAUDE.md
from cwd to the repo root), with a **family folder** tier between master and project so
a family's contract loads exactly for that family's sessions:

1. **`CLAUDE.md` (this file, the master)** — lean and family-agnostic: what imps is, the
   cross-family contracts, and a one-line-per-family index (tier 2).
2. **`<family>/CLAUDE.md`** (e.g. `n64/CLAUDE.md`) — that family's build/patch contract,
   drift table, gotchas, and a one-line-per-project index (tier 3).
3. **`<family>/<Project>/CLAUDE.md`** — that project's operational facts (upstream URL,
   pin, patch list one line each, build/run gotchas) + index of its tier-4 reference
   docs. Sits outside the checkout but is its ancestor, so it loads exactly when a
   session works inside that project.
4. **`tasks/reference/<project>/*.md`** — the deep-dive reference docs, one subdir per
   project, pointed at from tier 3 (plain pointers, not `@`-imports).

`tasks/` is shared at the imps root and stays **project-keyed** regardless of family:
reference docs at `tasks/reference/<project>/`, archives at
`tasks/archive/<project>/<YYYY>/<MM>/<DD>/<slug>.md` (project first, then date —
**overriding** the global flat-date convention, decided 2026-09-01). Repo-wide tasks use
`imps` as the project key.

Full mechanics — the dividing principle in full, the ancestor-loading rationale, why the
family tier sits between master and project, and the tasks/-keying + per-project-archive
decision: `tasks/reference/imps/documentation-structure.md`.

## Per-project folder contract

This is the **generic** self-contained-folder contract shared by every family. Each
family's `CLAUDE.md` adds its concrete build/patch specifics on top (the N64
HarbourMasters-port contract — pristine-upstream fetch at a pin, `git am` the series,
the podman AppImage build — is in `n64/CLAUDE.md`).

**Native host build is the baseline — every project must build and run without a
container, through four host-runnable scripts** (the set the n64 games carry):
`fetch.sh` → `installdependencies.sh` → `build.sh` → `run.sh`, with `apply.sh` between
fetch and build for a patched project. They are host-first: no hardcoded home paths,
`installdependencies.sh` uses the host package manager, `build.sh` installs into a
prefix beside the script, `run.sh` runs from a local `runDir/`. A podman `Dockerfile` +
`Makefile` is welcome on top (most projects have one), but it is an **extra convenience
layer, never the only way to build** (William Emerison Six <billsix@gmail.com>,
2026-09-20).

- `fetch.sh` — clone upstream (URL and pinned full base SHA live in this script, the SHA
  commented with its date and the upstream branch it was taken from), checkout the pin,
  `git submodule update --init --recursive`. Idempotent; never destroys local branches
  or committed work. Never asks for credentials (the settings block every `fetch.sh`
  opens with), and removes the checkout it was creating when it fails, since the
  Makefiles and `build.sh` take an existing one for finished. A new `fetch.sh` copies
  both.
- `installdependencies.sh` — install the upstream's build dependencies on the **host**
  with its package manager (run as root/`sudo`; guard that the manager exists and fail
  loudly otherwise; inline the package list so it runs before the first fetch).
- `build.sh` — host build; calls `fetch.sh` when the checkout is missing, so with
  `installdependencies.sh` it is all a fresh clone needs to reach a built binary.
  Installs into a prefix beside the script (no hardcoded home paths).
- `run.sh` — launch the installed binary with `runDir/` as the game's cwd (saves,
  config, logs, extracted assets accumulate there).
- `README.md` — human-facing, commands-forward: the
  fetch/installdependencies/apply/build/run sequence and the clean-rebuild recipe at the
  top, caveats as one-liners.
- `CLAUDE.md` — the tier-2 per-project doc (see "Documentation structure").
- `apply.sh` — `git am --3way` of `patches/*.patch` onto the checkout; guarded to run
  only when HEAD is exactly at the pin (it reads the pin out of `fetch.sh`, the single
  source of truth). Optional: skipping it gives a pristine upstream build.
- `patches/` — a `git format-patch` series with `base-commit:` footers naming the pin,
  **code changes only** per the dividing principle above. A project MAY group these into
  **purpose-stream subfolders** (`patches/<stream>/`) when it carries independent patch
  sets — order matters within a stream, not across them; see the family `CLAUDE.md`.
  Regenerate after editing commits in the checkout with
  `git format-patch --no-cover-letter --base=<pin> <pin>..HEAD`.
- `.gitignore` — the upstream checkout, `build-cmake/`, `bldInstall/`, and `runDir/` are
  all untracked.

**`runDir/` IS SACRED — never delete or rewrite it** (William Emerison Six
<billsix@gmail.com>, 2026-09-07). It holds irreplaceable personal state: save files
(`runDir/Save/`), the extracted `.o2r` (regenerable only from the maintainer's own ROM),
controller/graphics config, and installed texture-pack mods under `runDir/mods/`.
**Reworking patches must never touch it.** This is structurally safe today and must stay
that way:

- `runDir/` is a **sibling** of the upstream checkout, not inside it, so every `git`
  operation on the checkout (`reset --hard`, `clean -fd`, `am`, `mv`) cannot reach it by
  construction. Keep it that way — never place it inside the checkout.
- `fetch.sh`, `apply.sh` and `build.sh` never mention `runDir`; only `run.sh` touches
  it, and only via `mkdir -p`.
- The Makefile's `clean` removes `build-cmake/`, `_packages/` and `out/` — **not
  `runDir/`**. A `clean` target that deletes `runDir` would be a bug.

When rewriting a patch series, work only inside the checkout, and scope any `git clean`
to the source subtree (e.g. `git clean -fd soh`) rather than the whole tree.

### Container Makefiles and the fleet template

The podman `Makefile`s take the maintainer's container template's run-target shape where
it fits a wrapper around a fetched upstream, and leave the rest out on purpose (William
Emerison Six <billsix@gmail.com>, 2026-12-22; record:
`tasks/archive/2026/12/22/wrapper-containers-run-target-shape.md`). The 11 container
Makefiles: `android/fossify`, `games/gzdoom`, `games/gzdoom/book`, `games/mineclonia`,
the four N64 ports (`n64/BanjoKazooie`, `MajorasMask`, `OcarinaOfTime`, `SuperMario64`),
`n64/SuperMario64/book`, `unixutils/dash`, `unixutils/ripgrep`.

Every one of them has:

- `CONTAINER_CMD ?= $(shell command -v podman >/dev/null 2>&1 && echo podman || echo docker)`,
  and every recipe calls `$(CONTAINER_CMD)`, never a bare `podman`.
- `shell-exec`, the batch twin of `shell` (no `-it`): one `SHELL_RUN_FLAGS` block shared
  by both, a usage guard first, then `SHELL_EXEC_ARGS` pins the cwd to the container's
  mount and runs `CMD='...'` or `SCRIPT=<path under that mount>`. **No prerequisites**:
  its second line is `$(REQUIRE_IMAGE)`, which exits 2 with "run 'make image' first"
  when the image is absent, so a runner never starts a rebuild. The N64 ports' version
  also creates `out/`, which the run mounts.

Deliberate variations, not drift:

- **No `REPO_MOUNT` variable and no whole-repository mount.** A container mounts its own
  carrier folder or the fetched upstream checkout at a fixed path: `/work` for fossify,
  gzdoom and mineclonia (the two books mount their parent project folder there), `/src`
  (with `/out`) for the N64 ports and dash, and `/ripgrep` for ripgrep (whose
  `REPO_MOUNT` names that folder, not the repository). The imps root never enters a
  container: the shared `tools/` gates and `tools/format-markdown.sh` run on the host.
- **The N64 ports build on Ubuntu, not Fedora 45.** Each Dockerfile mirrors its
  upstream's CI build job (Ubuntu 22.04 or 24.04; MajorasMask's `VARIANT=2604` is
  26.04), so the AppImage is built as upstream builds it; there are no dnf cache mounts
  for the same reason.
- **No `entrypoint/shell.sh` in the wrapper containers.** They need no per-shell setup,
  so `shell` runs `bash` and `shell-exec` runs `bash -c` directly. The two Sphinx books
  have one, ending in `exec bash "$@"`.
- **No per-container `format.sh` or format target**: Markdown is formatted from the root
  (see "Rules").

## Patch philosophy — must keep working; upstream where it can

(William Emerison Six <billsix@gmail.com>, 2026-09-01; reframed 2026-09-07.) Two goals,
ranked:

0. **The patches must keep working for the maintainer over time, across machines, as he
   pulls from upstream.** Primary goal, and the reason imps exists. Upstreaming is the
   ideal but has proven hard — an aspiration, not the mechanism.
1. **Shape for upstreaming anyway, where the change plausibly fits.** A bug fix,
   portability fix, or doc correction gets shaped as a standalone, submission-ready
   patch (own commit, reviewer-facing message, no entanglement with personal changes).
   Split a mixed change into two rather than ship a hybrid. Mark upstream candidates in
   the per-project CLAUDE.md patch list.
2. **Personal patches are maintained independently, indefinitely** — cheats and personal
   tweaks carried in the same series and replayed onto newer pins (the pin-bump
   operation).

**Upstreamable units — one `upstreamable-<slug>/` stream per PR** (William Emerison Six
<billsix@gmail.com>, 2026-10-27). The currency of upstreaming is a *unit of work* (one
PR), which may be many patches on purpose (sliced into bite-sized reviewable commits).
Carry each such unit as its own `upstreamable-<slug>/` stream — one PR's worth per
folder, with reviewer-facing commits and no entanglement with personal changes — so it
can be worked on, built, and submitted in isolation. **Invariant: an upstreamable unit
depends only on pristine upstream and other upstreamable units — never on a
`personal`/`cheats`/`book` patch** (a candidate that needs your cheats to apply is not
upstreamable; that dependency is the bug). Declare any cross-unit prerequisite in
`patches/<slug>/DEPENDS` (one upstreamable stream per line; absent = stands on the bare
pin). Two tools serve this: **`tools/apply_unit.sh <Project> <slug>`** resets to the pin
and applies ONLY that unit's closure (so `make -C <checkout>/docker appimage` builds the
PR as upstream would see it), and **`tools/check_upstreamable_applies.sh`** is the gate
— proving every upstreamable unit applies in isolation and the invariant holds. This
generalizes the original `standard-c` precedent and replaces the old coarse
`upstream-candidates/` grab-bag. Stream mechanics: `n64/CLAUDE.md`; full rationale:
`tasks/reference/imps/patch-streams-design.md`.

**Do NOT apply the shared C coding standard — or any formatting / C-style /
modern-C-idiom sweep — to imps-carried code** (William Emerison Six <billsix@gmail.com>,
2026-10-20). Because the goal for imps projects is to eventually **upstream** changes,
each patch must stay minimal and match *that upstream's own* style; a style, formatting,
or modernization sweep (e.g. `for (;;)` → `while (true)`, declare-at-use, `nullptr`,
designated initializers) would bloat the series and diverge from upstream, making a PR
harder to land — the opposite of goal 0/1. The
`~/.claude/reference/coding-standards/c-coding-standard.md` and
`c-modernization-sweep.md` conventions govern the maintainer's **own** projects (apue,
Craft, spimulator, …), **not** third-party code carried as patches here. A genuine
bug/portability fix shaped for upstream (goal 1) is still welcome; gratuitous restyling
is not. Touch the *style* of carried code only when the maintainer specifically asks.

**That invariant is gated** (2026-09-07). `tools/check_patches_apply.sh` resets every
project to its pin and runs the project's own `apply.sh` — the real path, including
stream order, both lanes, and the pin guard — then reports the commit count per lane:

```sh
tools/check_patches_apply.sh                 # every project
tools/check_patches_apply.sh OcarinaOfTime   # just one
```

Run it after a pin bump, after reshaping a series, and when picking the repo up after a
gap. A failure IS the pin-bump conflict surfacing early. It leaves each checkout on the
fully-applied series (the documented default working state) and never touches `runDir/`
(a sibling of the checkout).

A companion at the same level, **not** a gate: `tools/squash_series.py` regroups a
one-change-per-commit series into review units without losing the reasoning; method in
`tasks/reference/imps/squashing-a-produced-series-for-review.md`.

**The `standard-c` streams have their own gate** (2026-09-22): a rewrite of a decomp's
assembly-isms goes in only if every touched file compiles to byte-identical assembly
before and after — `tools/asmdiff.sh` (one file vs a ref, `ASMDIFF_PROJECT` +
`ASMDIFF_BUILD`) and `tools/asmdiff_tree.sh` (every file that differs between two refs);
the per-class rewrite tools live in `tools/standard-c/`, and
`tools/resolve_rename_conflicts.py` re-cuts a pure-rename stream under a new base. Map +
how to add a project: `tasks/reference/imps/standard-c-tooling.md`; re-cut method:
`tasks/reference/imps/recutting-a-stream-under-a-new-base.md`.

**What the asmdiff gate actually needs (2026-10-20, from the OoT 9.3.0→develop
re-cut):** `asmdiff.sh` wants a **configured cmake tree** (`$ASMDIFF_BUILD` containing
`compile_commands.json`), **not a completed build** — it recompiles one source file at a
time to assembly with that file's recorded flags and diffs the two. So the gate's real
cost is a cmake *configure* of the checkout (deps + submodules), not a full `ninja`. For
a file the series RENAMED after the tree was configured, pass
`ASMDIFF_CMD_FROM=<pre-rename path>` so it reuses that file's recorded command. **At a
pin bump the codegen proof is TWO separate checks** (the re-cut lands on a new base, so
old-applied-vs-new-applied is dominated by real upstream changes and is not the gate):
(1) re-prove `standard-c` byte-identity against the *new* pin's pristine tree —
`asmdiff_tree.sh <new-pin> <new-pin+standard-c>`; and (2) prove the rename re-cut
changed no code — `tools/asmdiff_across_renames.py … <new-standard-c-tip> <re-cut-tip>`
(since 2026-11-26; `asmdiff_tree.sh` cannot do this one, because across a rename stream
every renamed symbol differs and old sources do not compile against the renamed headers;
the new tool compiles each side in its own worktree and renames the old side's
assembly). Both need the configured build; a nested `make`-configure of the project
supplies `compile_commands.json`. **Caveat (OoT, 2026-10-20):** when the maintainer's
*host* build tree (`build-cmake/`, `bldInstall/`) is bind-mounted into the sandbox, a
fresh in-sandbox `build.sh` fails — cmake refuses the host-path `CMakeCache.txt`
(`the current CMakeCache.txt directory … is different than the directory … where CMakeCache.txt was created`),
and clearing it would destroy the host cache. So run the asmdiff gate **on the host**
(where `build-cmake/` is valid), or configure into a *separate* sandbox-only build dir
(`cmake -S <checkout> -B build-asmdiff -DCMAKE_EXPORT_COMPILE_COMMANDS=ON …`) and point
`ASMDIFF_BUILD` at that — never clear the bind-mounted `build-cmake/`.

**The comment-only gate** proves a doc/marker stream (`docs`/`book`) changes nothing the
compiler sees — the invariant behind the docs-only carriers (and n64's `book/` markers).
One shared, family-agnostic entry point:
`tools/check_comment_only_streams.sh [project ...]` discovers projects across every
family, reads each project's `patches/LANG` (`c`/`rust`/`kotlin`; undeclared → C), and
dispatches to the right prover: `tools/prove_comment_only.sh` (C — argues via
`gcc -fpreprocessed`) or **`tools/prove_comment_only_strip.py --lang rust|kotlin`** (the
non-C analogue: for every file two refs disagree on, it strips all comments and
byte-compares, so an identical token stream proves the same program compiles). Run
host-side (git + gcc + python3, no build).

Why imps exists, the full goal statements, what it buys, the upstream-vs-pin-bump
tradeoff, and the patch-lifecycle consequence:
`tasks/reference/imps/patch-philosophy.md`.

## Working on a project — agent contract

- **Assume the patches are applied.** The default working state of a project's checkout
  is the pin plus the full `patches/` series. Verify before starting
  (`git log --oneline` in the checkout should show the series' subjects on top of the
  pin); if it's at the bare pin, run `./apply.sh` first.
- **The deliverable of any work is patches, never checkout state.** Do the work as
  commits in the checkout (repo-local unsigned commits — see Rules), then regenerate the
  series (`git format-patch --no-cover-letter --base=<pin> <pin>..HEAD -o patches/`) and
  stage the patch files in imps. The checkout is disposable scaffolding; if the patches
  don't reflect the work, the work doesn't exist.
- **Pin bumps are a defined operation** the maintainer will request: fetch upstream,
  apply the existing series onto the new commit (`git am --3way` on a branch at the
  candidate SHA), resolve conflicts, check for non-textual breakage (e.g. upstream-added
  references to symbols the series renames), build and run, then update the `PIN_SHA` in
  `fetch.sh` (the variable is named `PIN_SHA` in every project), regenerate the patches,
  and refresh the pin references and provenance banners in the docs — one unit, staged
  together. **Re-verify every derived artifact against its source at each bump** — the
  family `CLAUDE.md` lists the drift pairs (e.g. the drift table in `n64/CLAUDE.md`).
  **Read `tasks/reference/imps/replaying-a-series-onto-a-new-pin.md` before a bump**:
  never resolve a conflicted code hunk with patch fuzz, the ci-appimage conflict and its
  standard resolution, how to regenerate without leaving stale patch files, and what
  each gate needs.

### Every sync or rebase ends with a clean build, made by the agent

(William Emerison Six <billsix@gmail.com>, 2026-11-26.) A pin bump is not done when the
patches apply; it is done when the project **builds from scratch at the new pin with the
series applied**. The agent makes that build itself, nested, as part of the bump, before
reporting it finished. The carrier has everything needed (`fetch.sh`, the checkout,
`apply.sh`, each project's container build). What stays with the maintainer is the
play-test, and the builds on his own host.

- `n64/`: `tools/verify_appimage_builds.sh <Project> …` (a from-scratch
  `make -C docker appimage`; it wipes the build directory inside the checkout, never the
  bind-mounted `build-cmake/` beside it).
- `games/`: the project's container build (`make image`, then its build target).
- `unixutils/`: `make -C unixutils/<project> build` (rebuilds the image, so the offline
  dependency cache is warmed at the new pin).
- `android/fossify`: `make -C android/fossify image` (it warms and compiles Commons,
  Gallery and Phone), then each documented repo offline under `--network=none`.

A build that fails means the bump is not finished: fix it if the cause is ours (a patch,
a derived Dockerfile or dependency list), otherwise stop and file a task. Record the
build result in the task and in the project's `CLAUDE.md`; "build pending" is no longer
an acceptable state to hand over.

### Staying current with upstream — the pin-bump sweep

A recurring upkeep job the maintainer asks for: **periodically check every carried
upstream for updates, see what changed, and rebase our `patches/` onto the new head**
(the pin-bump operation above, applied across all projects). Two things make it more
than a mechanical bump:

- **Upstream may have merged (part of) the maintainer's GitHub pull requests** —
  possibly without our noticing. When replaying the series, a patch upstream has
  absorbed applies **empty** (`git am`: "No changes") or conflicts because the code is
  already there; the right move is to **drop or trim that patch** (and note it in the
  per-project `CLAUDE.md` patch list), never force it. Part of the sweep is actively
  checking `<pin>..<head>` for our subjects / the maintainer's authored commits.
- **The fossify carrier should stay complete** — new Fossify apps appear in the
  FossifyOrg org; carrying them is the same manifest-line + pinned-release-tag pattern
  as the existing apps.

**"Rebase" and "sync" name the same request** (William Emerison Six <billsix@gmail.com>,
2026-11-26): bring every project up to its current upstream and prove it still works.
Where a project carries patches, that is the pin-bump operation above (replay the
series, re-run its gates). Where it carries none (`games/mineclonia`, the fossify apps
with empty streams), it is a sync: move the pin, then check that the project's own
scripts still fetch and build.

**Whatever a sync cannot resolve gets a task** (William Emerison Six
<billsix@gmail.com>, 2026-11-26): an upstream that no longer answers, a pin that can no
longer be fetched, a project that does not build at its new pin. A line in the sweep log
is not enough; file `tasks/<slug>.md` for it, `blocked` if it waits on something outside
the sandbox. (The sibling repo impo lost an upstream this way on 2026-11-26.)

Recon is read-only; moving any pin is a deliberate act that waits for the maintainer's
go-ahead, after which the sweep runs **autonomously on the clean bulk, stopping to log
an open question in the task on any item that needs a real judgment call** (a
conflicting rebase, a standard-c re-cut, a large upstream refactor, an ambiguous "did
upstream absorb this patch?"). Current sweep tasks:
`tasks/imps-check-upstreams-and-rebase-patches.md` (all families except fossify), and
`tasks/archive/fossify/2026/11/26/fossify-sync-upstream-pins.md` (the fossify pins). The
apps missing from the suite were added on 2026-10-08
(`tasks/archive/fossify/2026/10/08/fossify-add-remaining-apps.md`).

## Rules

- **Markdown is wrapped at 88 columns by mdformat** (`.mdformat.toml`). imps has no
  repo-level `make format`, so before committing a Markdown change run
  `bash tools/format-markdown.sh` from the root (`tools/install-mdformat.sh` installs
  the pinned mdformat). Method: `tasks/reference/soft-line-length.md` in
  github.com/billsix/runClaudeInContainer.
- Scripts start with `cd "$(dirname "$0")"` and use only relative paths — runnable from
  anywhere, no hardcoded home/host paths.
- Moving a pin is a deliberate act: after any pin bump, re-verify the patch series
  applies and the project builds before committing the new SHA.
- ROM/asset acquisition is out of scope — each game's own in-app extraction handles it
  in `runDir/`. Never commit the upstream checkout or anything ROM-derived.
- **Unsigned commits in checkouts/scratch clones are authorized and automated** (William
  Emerison Six <billsix@gmail.com>, 2026-09-01): the maintainer's gitconfig enables
  commit signing, which fails in the sandbox — and a failed signature aborts `git am`
  mid-series. **Every project's `fetch.sh` therefore sets `commit.gpgsign false`
  repo-locally in the checkout it manages** — never in the global gitconfig. For
  throwaway scratch clones, do the same by hand (`git config commit.gpgsign false`, or
  per-command `git -c commit.gpgsign=false`). These commits are scaffolding; the durable
  product is the patch files. **This config authorisation stops at the checkouts. imps
  itself is NEVER configured unsigned** (William Emerison Six <billsix@gmail.com>,
  2026-09-23): never run `git config commit.gpgsign false` in the imps repo (its
  `.git/config` is bind-mounted, so the override leaks to the host and silently unsigns
  his commits — that happened between 2026-09-01 and 2026-09-23, 67 unsigned commits,
  found when he asked why signing had stopped). If a session finds
  `commit.gpgsign=false` in `imps/.git/config`, report it and leave it for the
  maintainer to unset; do not rely on it.
- **Commits in imps follow the master conventions, as in every other project** (William
  Emerison Six <billsix@gmail.com>, 2026-12-11): the agent stages by default, and when
  the maintainer authorizes committing (an away batch, a sync), it commits on a branch
  named for the work, unsigned by a flag on each command (`git commit --no-gpg-sign`,
  `git -c commit.gpgsign=false am`), and asks him to merge. A signature still means the
  maintainer made the commit himself. Files he has staged and not committed stay out of
  the agent's commits: commit named paths (`git commit --only -- <paths>`) rather than
  the whole index.

## Families

Each family is a folder grouping projects that patch the same kind of thing. Its
`<family>/CLAUDE.md` (tier 2) holds that family's concrete build/patch contract and its
per-project index; open it when working in that family.

- **`n64/`** — the HarbourMasters N64 PC ports (Ocarina of Time, Majora's Mask, Super
  Mario 64, Banjo-Kazooie, Paper Mario) plus the shared `libultraship` engine. Contract,
  drift table, and project index: `n64/CLAUDE.md`.
- **`games/`** — buildable open-source game/engine ports (a code-patch family like
  `n64/`): **GZDoom**, the Doom-engine source port (built with its ZMusic dependency),
  and **Mineclonia** on the Luanti engine (a pinned build with no patch series),
  natively on the host or in a container. Contract + project index: `games/CLAUDE.md`.

### Documentation-only carrier families (landing 2026-09-20)

A second KIND of family: **documentation-only** carriers that pin an upstream to
**document** it, not port it. They add only **comment-only** patch streams —
`patches/docs/` (explanatory doc comments on interesting source, the maintainer's "add
docstrings to the codebase" ask, 2026-09-20) and `patches/book/` (Sphinx doc-region
markers, the mario64 machinery — see `tasks/reference/mario64/` and
`n64/SuperMario64/book/`) — plus a Makefile/Dockerfile that builds the upstream only to
prove the doc patches are comment-only, and hosts the Sphinx book. Categorized by kind,
like `n64/`. Each family's tier-2 contract is its `<family>/CLAUDE.md`:

- **`unixutils/`** — command-line Unix tools documented for teaching: **ripgrep**
  (Rust), **dash** (C) landing 2026-09-20; **coreutils** (uutils, Rust) still planned.
  Contract + project index: `unixutils/CLAUDE.md`. Tasks:
  `tasks/ripgrep-refdocs-and-book.md`, `tasks/dash-refdocs-and-book.md`,
  `tasks/coreutils-refdocs-and-book.md`.
- **`android/`** — Android apps documented for teaching: the **Fossify** suite (Kotlin)
  \+ its shared `Commons` library, multi-repo. Contract + index: `android/CLAUDE.md`.
  Task: `tasks/fossify-refdocs-and-book.md`.

The maintainer's OpenStax textbook port — the same carrier idea applied to CNXML→LaTeX
books — lives in the sibling repo **impo** (https://github.com/billsix/impo), split out
to keep imps small (its committed OpenStax content is large).
