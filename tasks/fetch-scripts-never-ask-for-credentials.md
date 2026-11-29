# Fetch scripts never ask for a user name or password

**Done 2026-11-29** (agent; go-ahead from William Emerison Six <billsix@gmail.com>, 2026-11-29: "yes, do the
imps task too"). Staged, not committed. **Owed after the maintainer's work commit:** move this record to
`tasks/archive/imps/2026/11/29/`.

## What was wrong

The eleven `fetch.sh` scripts, the two cache-warming scripts and `tools/sync_fossify_pins.sh` ran plain
`git clone`, `git fetch` and `git submodule update`. A git host can answer a request for a missing
repository with a login challenge (GitHub does), so an upstream that vanished would have opened a password
window on a desktop, as happened in github.com/billsix/impo the same day
(`tasks/archive/impo/2026/11/29/make-books-never-asks-for-credentials.md` there; the mechanism is in
"A script that fetches from a git host never asks for credentials",
`tasks/reference/shell-and-gate-scripts.md` of github.com/billsix/runClaudeInContainer).

`git clone` removes its own directory when it fails, but a failed submodule, or a pin the repository no longer
has, left a checkout that the Makefiles' and `build.sh`'s "is it there" tests accept as finished.

## What changed

- All fourteen scripts export `GIT_TERMINAL_PROMPT=0`, an empty `GIT_ASKPASS` and a cleared
  `credential.helper`. None of them pushes.
- The eleven `fetch.sh` scripts remove the checkout they were creating when they fail. One that existed before
  the run is never removed; in the scripts that fetch several repositories, finished ones are kept.

## Verification (2026-11-29, git 2.56.1)

A global git config named a fake askpass and a fake credential helper, and `SSH_ASKPASS` was set; each logs
every call. Scripts ran as copies in a scratch folder.

| Run | Before | After |
|---|---|---|
| each of the eleven `fetch.sh`, upstreams replaced by a missing repository | 2 calls each (dash 4) | 0 calls, exit 128, no checkout left |
| SuperMario64's script, with a missing submodule inside its submodule | 4 calls, checkout left | 0 calls, exit 1, nothing left |
| the same, with a checkout already there | not run | 0 calls, exit 1, its files kept |
| a pin the repository does not have | not run | 0 calls, exit 128, nothing left |
| gzdoom, second repository missing | not run | 0 calls, the finished first one kept |

- So exported settings do reach `git submodule update --init --recursive`.
- Real fetches with the new scripts, each run twice: ripgrep, dash, PaperMario (with its submodules) and
  Mineclonia, exit 0 every time; HEAD read at the pin for the first three.
- All 18 fossify URLs, gzdoom, ZMusic and Luanti answered anonymously.
- `bash -n` passes on the fourteen scripts and their modes are unchanged.

## Not done

- The other seven real fetches, the two cache-warming scripts and `tools/sync_fossify_pins.sh` were not run;
  the last three carry the same settings block.
- Fetches that an upstream's own build makes (for example CMake's) are not covered.

## Recorded

`CLAUDE.md` (the `fetch.sh` line of the project contract).
