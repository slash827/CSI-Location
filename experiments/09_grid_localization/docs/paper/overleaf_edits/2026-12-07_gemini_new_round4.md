# BIU report, 2026-12-07: second Gemini chat, review of upload 7.12.26 (upload 7.12.26b)

Answers the second Gemini chat's review of upload 7.12.26 (`data/independent_reviewes/new_round_4.md`). No numbers changed. Upload all five files, including `reference.bib`.

## Changes
- `reference.bib`: 3GPP 38.901 is a Technical Report (TR), not a Technical Specification (reference [14]); "API" kept in capitals in the Android reference ([19]).
- `1_introduction.tex` (contribution iii), `8_results_no_gain.tex` (VII-F, last sentence), `13_conclusion.tex`: the dense-sample claim is scoped. Denser samples add at least as much as a longer history, and more for the tree ensembles; for the GRU the two are equal (1.62 against 1.60 m).
- `8_results_no_gain.tex` (VII-F): "the two-layer network of Table XII" (the table now also lists the one-layer GRU); "the dense window of 30 samples" (was "30 steps", which elsewhere means 4 m grid steps).
- `6_results_window.tex`: `\FloatBarrier` at the end of Section V, so Table VI no longer floats into Section VI.

## Not changed
- Table II caption: it is already above the table in the PDF (p. 13), as for every other table; the review's point does not hold.
- Abbreviations: machine-learning acronyms stay out, by the author's decision; RMa / UMi stays in alphabetical order.

## Check after compiling
- Table VI sits in Section V; Section VI starts after it.
- Reference [14] reads "Technical Report (TR) 38.901"; [19] reads "API".
- No `??`, `[?]`, broken `ef`, or `pending`.
