# Fetch scripts never ask for a user name or password

**Status:** proposed — needs go-ahead
**Priority:** 5 (no upstream is gone today; the first that vanishes stalls a build behind a window)
**Difficulty:** 2 (one settings block in eleven `fetch.sh` scripts and two cache-warming scripts)
**Created:** 2026-11-29 (William Emerison Six <billsix@gmail.com>)

## BLUF

imps' fetch scripts run plain `git clone` and `git fetch`, so when an upstream repository is gone GitHub's
login challenge makes git ask for a user name and password, in a window on a desktop. Done means no fetch in
imps can prompt, and one that fails leaves no half-made checkout.

## Context

- **Read first:** "A script that fetches from a git host never asks for credentials" in
  `tasks/reference/shell-and-gate-scripts.md` of github.com/billsix/runClaudeInContainer (the mechanism, the
  settings, how to test with fakes), and the finished change in github.com/billsix/impo:
  `tasks/archive/impo/2026/11/29/make-books-never-asks-for-credentials.md`.
- **What happened there:** `make books` in impo opened a password window because one upstream had vanished
  and its scripts set only `GIT_TERMINAL_PROMPT=0`.
- **Here** (`git grep -nE "git (clone|fetch|submodule)" -- "*.sh"`, 2026-11-29): `android/fossify`,
  `games/gzdoom`, `games/mineclonia`, `n64/BanjoKazooie`, `n64/MajorasMask`, `n64/OcarinaOfTime`,
  `n64/PaperMario`, `n64/SuperMario64`, `n64/libultraship`, `unixutils/dash` and `unixutils/ripgrep` clone in
  their `fetch.sh`; `android/fossify/entrypoint/warm-gradle-cache.sh` and
  `unixutils/ripgrep/entrypoint/warm-cargo-cache.sh` clone inside a container, and
  `tools/sync_fossify_pins.sh` fetches. None sets any of the settings.
- The nine URLs that the scripts' `UPSTREAM*` variables hold answered anonymously on 2026-11-29. Those written
  in lists inside the fossify, gzdoom and mineclonia scripts were not checked.
- **Submodules:** the N64 scripts run `git submodule update --init --recursive`; whether exported
  settings reach every nested fetch there was not tested.
- **A fork the maintainer owns and pushes to must still be able to ask;** only anonymous reads are wrapped.

## Plan

- [ ] Add the settings block to each script listed above; keep modes.
- [ ] After a failed clone, check that no directory is left that the "already fetched" test accepts.
- [ ] Verify with a fake askpass and helper against a repository that does not exist, including a missing
      submodule.
- [ ] Update the `fetch.sh` line in `CLAUDE.md` to say the scripts never ask.

## Open questions

None.
