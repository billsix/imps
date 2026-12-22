#!/usr/bin/env bash
#
# fetch.sh — get the pristine Ship of Harkinian source at the pinned commit.
#
# Clones upstream if Shipwright/ does not exist yet, then checks out the
# pinned commit and initializes its submodules (libultraship, torch — the
# build fails at cmake configure if torch is empty).  Idempotent: a re-run
# just re-detaches HEAD at the pin; it does not delete local branches or
# discard committed work.

set -e
cd "$(dirname "$0")"

# Never ask for credentials: everything fetched here is public, and a git host
# can answer a request for a repository that is gone with a login challenge.
# These turn off the terminal prompt, the askpass programs (the empty
# GIT_ASKPASS overrides core.askPass and SSH_ASKPASS) and the credential helpers
# (the empty value clears the list), so such a fetch fails at once.
export GIT_TERMINAL_PROMPT=0 GIT_ASKPASS=
export GIT_CONFIG_COUNT=1 GIT_CONFIG_KEY_0=credential.helper GIT_CONFIG_VALUE_0=

UPSTREAM=https://github.com/HarbourMasters/Shipwright.git

# The pinned base commit: tip of upstream's 'develop' branch.
# Bumped 64df9cb8 -> develop HEAD 9757ed67 (2026-12-10, version 9.3.2) on
# 2026-12-11 (sweep four, ../../tasks/imps-check-upstreams-and-rebase-patches.md).
# standard-c (36) and ci-appimage (1) replay with no conflict; the rename stream
# (490) conflicted once, at patch 148, resolved by tools/resolve_rename_conflicts.py.
# check_renames all, check_patches_apply and check_upstreamable_applies green; the
# standard-c tree gate is 486/486 identical and the rename stream 479/487 (8 not
# built). The libultraship gitlink moved da6daf1a -> ed401ba3. AppImage build
# verified 2026-12-11 (it generates its own soh.o2r); play-test pending.
# (Was 64df9cb8, bumped 2026-11-26; 41ae6cd3, 2026-10-20, from 9.3.0 / ecd889c2.)
PIN_SHA=9757ed672ff3d8532ab90bbd7974d1255505d477

# If this run creates the checkout and then fails, remove it: a half-made one would
# pass for a finished one. An existing checkout is never removed.
[ -e Shipwright ] || trap '[ "$?" -eq 0 ] || rm -rf Shipwright' EXIT

if [ ! -d Shipwright ]; then
    git clone "$UPSTREAM" Shipwright
fi

# Scaffolding commits made in this checkout (git am of the series, ports,
# rebases) must not require the maintainer's GPG key — disable signing
# repo-locally, never globally.
git -C Shipwright config commit.gpgsign false

git -C Shipwright checkout "$PIN_SHA"
git -C Shipwright submodule update --init --recursive
