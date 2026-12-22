#!/usr/bin/env bash
# Pin bump for one N64 port: replay every patch stream onto upstream's branch head and,
# only when every stream replays cleanly, regenerate the patch files and set PIN_SHA.
#
# The streams are replayed and regenerated the way the series was cut:
#   - the streams named in patches/ORDER stack, in that order, from the new pin; the
#     first is generated with --base=<pin>; a later upstreamable-* stream with
#     --base=<the stream below's tip> (no prerequisite lines); a later stream that is
#     not upstreamable with --base=<pin> (one prerequisite line per commit beneath it);
#   - every other stream (all upstreamable-*) is replayed alone on the bare new pin and
#     generated with --base=<pin>.
# On a conflict the `git am` is aborted (left in place with KEEP_CONFLICT=1), nothing in
# imps changes, and the script exits 1. A stream whose branch imps4-<stream> already
# holds a hand-resolved replay on the new pin is reused, so a re-run after a hand
# resolution finishes the bump. Old patch files are removed before regenerating, so a
# renamed subject leaves no stale file. `apply.sh`'s cumulative order is checked
# afterwards by tools/check_patches_apply.sh, not here.
#
#   bash tasks/adhoc/imps-sweep-four/replay_project.sh <Project> [<branch>]
set -uo pipefail
cd "$(git -C "$(dirname "$0")" rev-parse --show-toplevel)" || exit 1
project="n64/$1"
branch="${2:-develop}"

checkout="$(dirname "$(find "$project" -mindepth 2 -maxdepth 2 -name .git | head -1)")"
old_pin="$(sed -n 's/^PIN_SHA=//p' "$project/fetch.sh")"
git -C "$checkout" fetch -q --no-recurse-submodules origin "$branch" || exit 1
new_pin="$(git -C "$checkout" rev-parse FETCH_HEAD)"
echo "$1: $old_pin -> $new_pin"
[ "$old_pin" = "$new_pin" ] && { echo "already at upstream head"; exit 0; }

mapfile -t ordered < <(grep -v '^\s*#' "$project/patches/ORDER" 2>/dev/null | tr -d '[:blank:]' | grep .)
mapfile -t alone < <(find "$project/patches" -mindepth 1 -maxdepth 1 -type d -printf '%f\n' | sort |
    grep -v -x -F -f <(printf '%s\n' "${ordered[@]}" ""))

# replay <branch name> <start commit> <stream>: am the stream onto start; prints nothing.
replay() {
    local name="$1" start="$2" stream="$3"
    if [ "$(git -C "$checkout" rev-parse -q --verify "$name^{commit}")" != "" ] &&
        [ "$(git -C "$checkout" merge-base "$name" "$start")" = "$start" ] &&
        [ "$(git -C "$checkout" rev-list --count "$start..$name")" = "$(ls "$project/patches/$stream/"*.patch | wc -l)" ]; then
        echo "  $stream: reusing $name (hand-resolved)"
        git -C "$checkout" checkout -q -f "$name"
        return 0
    fi
    git -C "$checkout" checkout -q -f -B "$name" "$start" || return 1
    if ! git -C "$checkout" am -q --3way "$PWD/$project/patches/$stream/"*.patch; then
        echo "CONFLICT in stream $stream at patch $(cat "$checkout/.git/rebase-apply/next" 2>/dev/null) of $(cat "$checkout/.git/rebase-apply/last" 2>/dev/null):"
        git -C "$checkout" status --short | grep -v '^??' | grep -v '^[AMDR]  ' | head -20
        [ "${KEEP_CONFLICT:-0}" = 1 ] || git -C "$checkout" am --abort
        return 1
    fi
    echo "  $stream: $(git -C "$checkout" rev-list --count "$start..HEAD") patch(es) replay cleanly"
}

tips=("$new_pin")
for stream in "${ordered[@]}"; do
    replay "imps4-$stream" "${tips[-1]}" "$stream" || exit 1
    tips+=("$(git -C "$checkout" rev-parse HEAD)")
done
for stream in "${alone[@]}"; do
    replay "imps4-$stream" "$new_pin" "$stream" || exit 1
done

# Every stream replayed: regenerate the series and move the pin.
for index in "${!ordered[@]}"; do
    stream="${ordered[$index]}"
    base="$new_pin"
    case "$stream" in upstreamable-*) base="${tips[$index]}" ;; esac
    rm -f "$project/patches/$stream/"*.patch
    git -C "$checkout" format-patch -q --no-cover-letter --base="$base" \
        -o "$PWD/$project/patches/$stream" "${tips[$index]}..${tips[$((index + 1))]}"
done
for stream in "${alone[@]}"; do
    rm -f "$project/patches/$stream/"*.patch
    git -C "$checkout" format-patch -q --no-cover-letter --base="$new_pin" \
        -o "$PWD/$project/patches/$stream" "$new_pin..imps4-$stream"
done
sed -i "s/^PIN_SHA=.*/PIN_SHA=$new_pin/" "$project/fetch.sh"
echo "$1: regenerated; PIN_SHA=$new_pin"
