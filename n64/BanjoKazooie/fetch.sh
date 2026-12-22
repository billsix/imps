#!/usr/bin/env bash
#
# fetch.sh — get the pristine Lighthouse source at the pinned commit.
#
# Clones upstream if Lighthouse/ does not exist yet, then checks out the
# pinned commit and initializes its submodules (libultraship, Torch).
# Idempotent: a re-run just re-detaches HEAD at the pin; it does not delete
# local branches or discard committed work.

set -e
cd "$(dirname "$0")"

# Never ask for credentials: everything fetched here is public, and a git host
# can answer a request for a repository that is gone with a login challenge.
# These turn off the terminal prompt, the askpass programs (the empty
# GIT_ASKPASS overrides core.askPass and SSH_ASKPASS) and the credential helpers
# (the empty value clears the list), so such a fetch fails at once.
export GIT_TERMINAL_PROMPT=0 GIT_ASKPASS=
export GIT_CONFIG_COUNT=1 GIT_CONFIG_KEY_0=credential.helper GIT_CONFIG_VALUE_0=

UPSTREAM=https://github.com/HarbourMasters/Lighthouse.git

# The pinned base commit: tip of upstream's 'develop' branch. Bumped to the
# 2026-10-03 develop HEAD on 2026-10-08 (overnight sweep follow-up,
# tasks/imps-check-upstreams-and-rebase-patches.md): the 4-patch fixOnFedora
# series replays clean; upstream only restructured its CI (consolidated the
# per-OS workflow files into main.yml -- the Dockerfile already mirrors main.yml's
# build-linux job, whose Linux apt list is unchanged) and bumped the project
# version 1.0.0 -> 1.1.0. BUILD + play-test pending (the maintainer's).
# Bumped to the develop HEAD of 2026-12-09 on 2026-12-11 (agent sweep four,
# tasks/imps-check-upstreams-and-rebase-patches.md): both streams replay with no
# conflict. Torch moved 7f5d55f9 -> d4b40a0d and from HarbourMasters/Torch to the
# JiggyIndustries/Torch fork; the libultraship gitlink is unchanged (92ed57bc).
# (Was f757b547, bumped 2026-11-26; 4e8dfd23, 2026-10-19; before that 5c948c59.)
PIN_SHA=6b39bbad912da3418c865dccc37506926b9a4e50

# If this run creates the checkout and then fails, remove it: a half-made one would
# pass for a finished one. An existing checkout is never removed.
[ -e Lighthouse ] || trap '[ "$?" -eq 0 ] || rm -rf Lighthouse' EXIT

if [ ! -d Lighthouse ]; then
    git clone "$UPSTREAM" Lighthouse
fi

# Scaffolding commits made in this checkout (git am of the series, ports,
# rebases) must not require the maintainer's GPG key — disable signing
# repo-locally, never globally.
git -C Lighthouse config commit.gpgsign false

git -C Lighthouse checkout "$PIN_SHA"
# A pin bump can change a submodule's URL (the 2026-12-11 bump moved Torch from
# HarbourMasters/Torch to the JiggyIndustries fork); `sync` rewrites each
# already-initialized submodule's remote from the checked-out .gitmodules before
# `update`, so it fetches from the new remote instead of the stale one.
git -C Lighthouse submodule sync --recursive
git -C Lighthouse submodule update --init --recursive
