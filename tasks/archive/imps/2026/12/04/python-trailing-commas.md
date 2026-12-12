# Python: wrapped calls stack one argument per line (trailing commas)

**Created:** 2026-12-04 (William Emerison Six <billsix@gmail.com>). **Done:**
2026-12-04, overnight batch; committed 2026-12-12 as `b3f16ec5`, which
`.git-blame-ignore-revs` lists.

## What was done

The shared Python coding standard says a wrapped call, signature or display stacks its
items one per line, by a trailing comma after the last item (the
`python-coding-standard.md` reference doc of github.com/billsix/runClaudeInContainer, "A
wrapped call stacks its arguments one per line").

- **Scope:** every tracked `.py` file (42): `tools/`, `n64/OcarinaOfTime/tools/`, the
  two books' `docs/conf.py`, and the `tasks/adhoc/` scripts. The repository has no ruff
  configuration and no Python format gate, so they were formatted with ruff 0.17.6 (the
  sandbox's) at its defaults.
- **Steps:** `ruff format` (37 files had not been formatted), the shared tool
  `add_trailing_commas.py` (38 commas), `ruff format` again (16 files). A last run of
  the tool added nothing. One commit, layout only.
- **Check:** every file's AST is identical before and after, so behaviour is unchanged.
