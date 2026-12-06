# BIU report, 2026-12-06: full number check

Every results table recomputed from `docs/results_of_record/` and every number in the text matched against its `% src` comment; details in `docs/paper/number_check_2026-12-06.md`. One correction:

| File | Change |
|---|---|
| `4_experimental_setup.tex` (III-C) | Δt range 0.27-32.5 s, median 2.71 s, is stated for the multi-antenna users (it held only for them); single-antenna users of a split extend the range to at most 38.1 s. Source comment extended with the recomputed values. |

Upload: `docs/_local/uploads/upload_6.12.26b/` (1 `.tex` file, with `CHANGES.md`).

## Addendum: spelling (same day)

| File | Change |
|---|---|
| `0_abstract.tex` | "centre" to "center" (edited on Overleaf; repository synced). |
| `5_results_consistent_gain.tex` (IV-F) | "centre" to "center", twice. |

Upload: `docs/_local/uploads/upload_6.12.26c/`.

## Addendum: future work and Appendix B (same day)

| File | Change |
|---|---|
| `13_conclusion.tex` | Fifth follow-up: a per-report confidence radius (for instance R90, quantile loss or calibration on held-out users), and whether history narrows it. |
| `B_hyperparameters.tex` | The third loss term is 0.05 times the mean output of an auxiliary head (`LAMBDA_UNC * u.mean()`), not a Huber loss on an uncertainty; "uncertainty heads" become "auxiliary heads". |

Upload: `docs/_local/uploads/upload_6.12.26c/` (now 3 `.tex` files).
