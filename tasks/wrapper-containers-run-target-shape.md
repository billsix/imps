# Do the wrapper containers follow the template's run-target shape?

**Status:** in progress (go-ahead: William Emerison Six <billsix@gmail.com>, 2026-12-22,
away batch)

**Priority:** 7

**Difficulty:** 4

**Source:** github.com/billsix/runClaudeInContainer
`tasks/review/2026/12/21/fleet-template-conformance.md`, finding 9 and "Deliberate
variations" (imps).

## BLUF

The fleet check found the template's run-target shape (`CONTAINER_CMD` detection, a
`REPO_MOUNT` variable, `shell-exec`, `REQUIRE_IMAGE`, `shell.sh` ending in
`exec bash "$@"`) mostly absent from imps' 13 containers, and nothing records whether
that is deliberate. Done means either the shape is adopted (where it fits) or
`CLAUDE.md` records why not, so the next fleet check reads it as a deliberate variation.

## Context

- Each container wraps a fetched upstream (`$(SRC)`, `$(WORK)` mounts); the four N64
  ports build on Ubuntu for their AppImages; Markdown is formatted from the root by
  `tools/format-markdown.sh`.
- Which containers lack what: the review record's table (rows `imps/...`).

## Recommendation (agent, 2026-12-21)

Adopt `shell-exec` + `REQUIRE_IMAGE` + `CONTAINER_CMD` in each container (they are what
lets an agent run a container's code without rebuilding it), and record in `CLAUDE.md`
that `REPO_MOUNT` does not apply (the containers mount `$(SRC)`/`$(WORK)`, not the
repository) and the N64 ports' Ubuntu base is deliberate.

## Decisions (William Emerison Six <billsix@gmail.com>, 2026-12-22)

1. Yes: adopt `shell-exec`, `REQUIRE_IMAGE` and `CONTAINER_CMD`, and record the rest as
   deliberate.
