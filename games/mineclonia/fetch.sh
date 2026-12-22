#!/usr/bin/env bash
#
# fetch.sh — get the pristine Luanti engine + Mineclonia game at their pinned commits.
#
# Mineclonia (codeberg.org/mineclonia/mineclonia) is a Lua game: it is not
# compiled, it runs on the Luanti engine (github.com/luanti-org/luanti, C++),
# which is what build.sh compiles. Both are cloned into a gitignored checkout/ and
# detached at their pins. Idempotent: a re-run just re-detaches HEAD at each pin;
# it does not delete local branches or discard committed work.

set -e
cd "$(dirname "$0")"

# Never ask for credentials: everything fetched here is public, and a git host
# can answer a request for a repository that is gone with a login challenge.
# These turn off the terminal prompt, the askpass programs (the empty
# GIT_ASKPASS overrides core.askPass and SSH_ASKPASS) and the credential helpers
# (the empty value clears the list), so such a fetch fails at once.
export GIT_TERMINAL_PROMPT=0 GIT_ASKPASS=
export GIT_CONFIG_COUNT=1 GIT_CONFIG_KEY_0=credential.helper GIT_CONFIG_VALUE_0=

LUANTI_UPSTREAM=https://github.com/luanti-org/luanti.git
MINECLONIA_UPSTREAM=https://codeberg.org/mineclonia/mineclonia.git

# Pinned base commits (annotated tags → these are the peeled commit SHAs).
#   Luanti tag 5.18.1 (latest stable), resolved 2026-12-11.
LUANTI_PIN_SHA=d4692a50d06084b2ad422a8c6b050693563225af
#   Mineclonia tag 0.124.1 (needs Luanti >= 5.10, stable releases only), resolved 2026-11-07.
MINECLONIA_PIN_SHA=7410cf18a231b4dd094bd90dc534951ef17b4275

mkdir -p checkout

# The checkout this run is creating, removed if it fails before it is finished: a
# half-made one would pass for a finished one. An existing checkout is never removed.
making=""
trap '[ -z "$making" ] || rm -rf "$making"' EXIT

fetch_one() {
    local dir=$1 upstream=$2 pin=$3
    if [ ! -d "checkout/$dir" ]; then
        making="checkout/$dir"
        git clone "$upstream" "checkout/$dir"
    fi
    # Any scaffolding commit made in a checkout must not need the maintainer's
    # GPG key — disable signing repo-locally, never globally.
    git -C "checkout/$dir" config commit.gpgsign false
    # An existing checkout lacks a pin newer than its last fetch.
    git -C "checkout/$dir" cat-file -e "$pin^{commit}" 2>/dev/null ||
        git -C "checkout/$dir" fetch --tags origin
    git -C "checkout/$dir" checkout "$pin"
    git -C "checkout/$dir" submodule update --init --recursive
    making=""
}

fetch_one luanti "$LUANTI_UPSTREAM" "$LUANTI_PIN_SHA"
fetch_one mineclonia "$MINECLONIA_UPSTREAM" "$MINECLONIA_PIN_SHA"
