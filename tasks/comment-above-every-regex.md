# A comment above every regular expression

**Completed:** 2026-12-22, on branch `regex-comments-2026-12-22` (William Emerison Six
<billsix@gmail.com>, 2026-12-22: approved the fan-out,
`tasks/archive/2026/12/22/comment-above-every-regex-fan-out.md` in
github.com/billsix/runClaudeInContainer).

## What was done

Every regular expression in this repository's own code got a plain-words comment above
it, per "A regular expression gets a comment above it" in
github.com/billsix/runClaudeInContainer `tasks/reference/code-style-conventions.md`.
`tasks/adhoc/comment-above-every-regex/discover.sh` (the fan-out's discovery script,
plus `--extended-regexp` and the C, JavaScript and Emacs Lisp idioms) listed 139 sites
in `data/regex-sites.txt`; 84 comments were added. The script and its list were removed
when this task was archived; they are in the work commit.

- `tools/` (the `standard-c/` codemods, `asmdiff*`, `squash_series.py`,
  `resolve_rename_conflicts.py`, `sync_fossify_pins.sh` and the others),
  `n64/OcarinaOfTime/tools/`, `n64/SuperMario64/tools/levelscript_to_lua.py`, the `help`
  targets of the seven sub-project `Makefile`s (each a `grep -E` or
  `grep --extended-regexp` listing the targets with a `## description` comment; the
  comment went above `help:`, outside the recipe), the Mineclonia smoke target's
  `ERROR[` check (a line added to the comment above the target, since the pattern sits
  inside a continued `bash -c` recipe) and the `tasks/adhoc/` assembly-isms batch
  scripts got comments. A run of pattern constants defined together got one comment
  naming each.
- Already commented: `DEF_RE` and `DATA_RE` (`oot_oracle.py`), five patterns in
  `renames_common.py`, `GROUP_RE` (`check_renames.py`), `HAS_TRAILING_COMMENT`
  (`tag_declarations.py`), `LABEL_RE`/`LABEL_DEF_RE` (`asmdiff_normalise.py`), the
  operator-context patterns in `drop_true_false_cmp.py`, `REGMAP_COMMENT`
  (`drop_register.py`), `PLAIN`/`WITH_ELSE` (`fold_return_bool.py`), the Rust raw-string
  match in `prove_comment_only_strip.py`, and the `class` helper in both assembly-isms
  `discover.sh` scripts (its pattern is a parameter).
- Nothing was excluded beyond the fan-out's standing exclusions; the fetched upstream
  checkouts are not tracked, so discovery never saw them.

## Verification

`make help` still prints the target list for all seven changed `Makefile`s.
`python3 -m py_compile` and `ruff format --check` pass on the 24 changed Python files,
and `ruff check` reports the same findings on each as on `master`. `bash -n` passes on
the ten changed shell scripts, and shellcheck reports the same findings on each as on
`master`. Only comments changed, so no game was rebuilt or play-tested.
