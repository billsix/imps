# Do the wrapper containers follow the template's run-target shape?

**Completed:** 2026-12-22 (William Emerison Six <billsix@gmail.com>, go-ahead in an away
batch; work by the agent)

**Source:** github.com/billsix/runClaudeInContainer
`tasks/review/2026/12/21/fleet-template-conformance.md`, finding 9 and "Deliberate
variations" (imps).

## Outcome

The fleet check of 2026-12-21 found the template's run-target shape (`CONTAINER_CMD`
detection, a `REPO_MOUNT` variable, `shell-exec`, `REQUIRE_IMAGE`, `shell.sh` ending in
`exec bash "$@"`) mostly absent from imps' container Makefiles, with nothing recording
whether that was deliberate. The maintainer chose the agent's recommendation: adopt
`shell-exec`, `REQUIRE_IMAGE` and `CONTAINER_CMD` everywhere, and record the rest as
deliberate. The record is the root `CLAUDE.md` section "Container Makefiles and the
fleet template"; each family `CLAUDE.md` and each container's own `CLAUDE.md` points at
it.

The review record's table lists 11 imps containers, not the 13 the task first named;
every tracked Makefile next to a Dockerfile was covered (`n64/PaperMario` has no
container).

## What each container took, and what is recorded as deliberate

Every container gained `CONTAINER_CMD ?= $(shell command -v podman … || echo docker)`
(every recipe calls it), a `shell-exec` with no prerequisites whose second line is
`$(REQUIRE_IMAGE)`, a `SHELL_EXEC_ARGS` that pins the cwd to the mount and runs `CMD` or
`SCRIPT`, and one `SHELL_RUN_FLAGS` block shared with `shell`. The `PODMAN_RUN_FLAGS`
lines were left as they were, so the `cgroups-probe-2026-12-22` branch merges cleanly
(checked with `git merge-tree`).

| Container | Before | Changed | Recorded as deliberate |
| -- | -- | -- | -- |
| `android/fossify` | `shell-exec: image`, `CMD` only, bare `podman` | `CONTAINER_CMD`, `REQUIRE_IMAGE`, `SCRIPT` | mount `/work` (the folder), no `REPO_MOUNT`, no `shell.sh` |
| `games/gzdoom` | `CONTAINER_CMD ?= podman`, `shell-exec: image` | detection, `REQUIRE_IMAGE` | mount `/work`, no `REPO_MOUNT`, no `shell.sh` |
| `games/gzdoom/book` | `CONTAINER_CMD = podman`, `shell-exec: image` | detection, `REQUIRE_IMAGE`, `SHELL_EXEC_ARGS` (cwd `/work/book`) | parent folder at `/work`, no `REPO_MOUNT` |
| `games/mineclonia` | as gzdoom | as gzdoom | as gzdoom |
| `n64/BanjoKazooie`, `MajorasMask`, `OcarinaOfTime`, `SuperMario64` | no `CONTAINER_CMD`, no `shell-exec`; `shell` repeated the run flags | `SHELL_RUN_FLAGS` shared by `shell`, `shell-exec` and `PODMAN_RUN`; new `shell-exec` (creates `out/`, which it mounts); MajorasMask's message names `VARIANT` | Ubuntu base mirroring upstream CI (no dnf cache), `/src` + `/out` mounts, no `shell.sh` |
| `n64/SuperMario64/book` | as gzdoom/book | as gzdoom/book | parent folder at `/work`, no `REPO_MOUNT` |
| `unixutils/dash` | bare `podman`, `shell-exec: image`, a stray quote in the usage text | `CONTAINER_CMD`, `REQUIRE_IMAGE`, usage fixed | checkout at `/src`, no `REPO_MOUNT`, no `shell.sh` |
| `unixutils/ripgrep` | `CONTAINER_CMD := podman`, `shell-exec: image` | detection, `REQUIRE_IMAGE` | its `REPO_MOUNT` names the folder, not the repo; no `shell.sh` |

Common to all: the imps root never enters a container (the shared `tools/` gates and
`tools/format-markdown.sh` run on the host), so there is no whole-repository mount and
no per-container format target.

## Verification (2026-12-22, nested podman in the sandbox)

- `make -n shell-exec CMD=true` in all 11 printed the `image exists` test and the
  expected `run` line (no `-it`, `SHELL_RUN_FLAGS`, the right mount and cwd).
- `make shell-exec` with neither `CMD` nor `SCRIPT` printed the usage error and exited 2
  in all 11.
- With the image absent (fossify, gzdoom, gzdoom/book, mineclonia, SuperMario64/book,
  dash, ripgrep, and MajorasMask with `VARIANT=2604`), `make shell-exec CMD=true`
  printed "no '<image>' image: run 'make image' first" (MajorasMask:
  `make image VARIANT=2604`) and exited 2.
- The four N64 images existed, so each ran a real `make shell-exec` (exit 0, cwd `/src`,
  `/out` mounted). The worktree used for the change had no gitignored upstream checkout,
  so those runs passed `SRC=` pointing at the main checkout and `OUT=` at a scratch
  directory.
- Not run: a real `shell-exec` in the seven containers whose images were not built (no
  image was built for this task), and `docker` as `CONTAINER_CMD` (not installed).
- Markdown: the pinned mdformat over the changed files.
