# Apply the naming and scope rules, per language (Python, bash)

**Completed:** 2026-12-23 (William Emerison Six <billsix@gmail.com>), by the agent in an
overnight batch. Created 2026-11-25 as one of the per-repository tasks of
github.com/billsix/towersofhanoi
`tasks/apply-naming-and-scope-rules-per-language-across-repositories.md`.

## The rules

Five naming and scope rules, written per language in the coding standards of
github.com/billsix/runClaudeInContainer `tasks/reference/` (`python-coding-standard.md`,
"Inline a value used once" and "What earns an extraction"; `shell-and-gate-scripts.md`,
"Names and scope in bash").

## Scope

Swept: `tools/`, and the host scripts and `tools/` under `n64/`, `games/`, `unixutils/`
and `android/`. Left out, by the agent at its discretion: the upstream checkouts and the
carried patches (the repository's `CLAUDE.md` forbids style sweeps of carried code),
`tasks/adhoc/` (one-shot scripts kept as records) and `entrypoint/` (done in the fleet
pass of 2026-11-26).

## What changed

- **bash:** `ordered_streams` in the five `n64/*/apply.sh` and in
  `games/gzdoom/apply.sh` left its loop variable `stream` global; it is now `local`, as
  the dash and ripgrep copies already had it. `import_rom` in `n64/PaperMario/run.sh`
  did the same with `cut`.
- **Python**, values read once and inlined: `body` in `check_renames.py`; `without` in
  `levelscript_to_lua.py`; `pixels`, `images` and `primitives` in `o2r_gltf.py`; `url`
  in `check_comment_only_streams.py`; `hashes` in `prove_comment_only_strip.py`; `words`
  and `diff` in `squash_series.py`, where `words` had also been normalized twice.

## What was left alone

- **One-caller Python helpers (80 leads):** each names a step of its tool (`find_chain`,
  `closing_brace`, `rebuild`, `check_lossless`), and `main` at the end reads as the list
  of steps. Nesting them would have moved most of each file into `main` with no gate to
  run over the result.
- **Single-use Python locals:** values of several lines; compiled patterns hoisted out
  of a loop; short names that say what a count or a message part is (`n`, `shape`);
  subprocess output; the named vertex attributes and the arguments unpacked at the top
  of a `main`.
- **bash:** `PREFIX`, `UPSTREAM` and `PIN_SHA` are the settings block, and other scripts
  read the pin by name; `making` is read by an exit trap; `gsabs` is computed once
  before a loop; the rest hold command output that the next line reads.

## Verification

`bash -n` on every changed script, and the same shellcheck findings before and after.
Compared old against new: `ordered_streams` on every project's patch folders;
`import_rom` on an accepted, a padded, a rejected and a missing file;
`levelscript_to_lua.py check` on three levels; `claimed_renames` on 600 Ocarina of Time
commits; `check_lossless` on kept and lost reasons; `decode_rgba16` on made-up texels
and the two summary lines of `o2r_gltf.py` on an empty model. Both self-tests of
`prove_comment_only_strip.py` pass.

Not run: `tools/check_patches_apply.sh`, `tools/check_comment_only_streams.sh` and any
`apply.sh`, because they reset or write to the project checkouts; `o2r_gltf.py` on a
real model, because the game's own archive is not in the sandbox; and `squash_series.py`
end to end.
