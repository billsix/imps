# Replace British English spellings with American English ones

**Completed:** 2026-12-26

**Source:** conversation, 2026-12-26

## What was done

The British spellings in this project's own prose were replaced with the American ones
of github.com/billsix/runClaudeInContainer
`tasks/reference/american-english-spelling.md`. The maintainer asked for the task in
every project and then for it to be done (William Emerison Six <billsix@gmail.com>,
2026-12-26).

- **Changed:** 69 files, 245 words. By top-level folder: tasks 215, n64 10, tools 9,
  android 6, unixutils 4, games 1.

- **Most frequent:** behaviour 99, analogue 18, catalogue 15, initialiser 11,
  initialised 9, artefact 6, artefacts 5, labelled 5, centre 4, honours 4, reorganised
  4, normalisation 4, behaviours 4, optimisation 4, normaliser 4, normalises 4,
  initialisers 3, colour 3, normalise 3, cancelling 2, judgement 2, parenthesised 2,
  optimiser 2, uninitialised 2, normalised 2, centred 2, licence 2, behaviourally 1,
  behavioural 1, neighbours 1, optimises 1, normalisations 1, initialise 1, colours 1,
  unparenthesised 1, cancelled 1, catalogued 1, honour 1, honoured 1, uncancelled 1.

- **Searched:** the whole tree.

  Never searched: `tasks/archive/`, `tasks/review/`, vendored Emacs packages, patches
  and license texts.

## What counts as prose

Markdown, reStructuredText and Org text outside code spans and code blocks, and the
comment lines of source files. A word was left alone when it touched a character that
joins the parts of a name, a path, a flag or a call, when it was in mixed case
(`wxColour`), or when it sat in a link or a slug.

## Left as it was

- **Identifiers and code** (open question 1, decided as recommended: prose only). Still
  spelled the British way in names and strings, most frequent first: `colour` (32),
  `behaviour` (30), `gdcolour` (18), `uninitialised` (11), `colournum` (9),
  `screentintbehaviourtimer` (9), `initialiser` (6), `colourbufs` (5), `labelling` (4),
  `normalise` (4). Renaming them is a change to the code, and for a published name a
  breaking one.
- **Docstrings and trailing comments.** Only whole comment lines were read.
- **Anchors.** A heading that changed has a new anchor; links to the old one were not
  looked for.

## Method and checks

- `tasks/adhoc/american-english-spelling-sweep/fix.py`, removed with this record's
  archive commit. Second run: no file changed.
- Changed Markdown: rewrapped with `mdformat`.
- Changed Python: all 2 compile. Other source files: every one has as many lines added
  as removed, comment lines only.
- **Not run:** this project's own format gate and tests. The change is words inside
  comments and documents, none longer than the word it replaced.
