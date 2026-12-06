# BIU report, 2026-12-06: confidence radius moved from future work to results

The confidence-radius experiment (`src/python/experiments_ablation/confidence_radius.py`; records `docs/results_of_record/confidence_radius_2026_12`, MANIFEST section of the same name) was run for XGBoost, Random Forest and the GRU, five user splits, under uniform NLOS and mixed propagation. Every number in the new text was checked against those records.

| File | Change |
|---|---|
| `5_results_consistent_gain.tex` | New Section IV-G "A Narrower Confidence Radius" (`subsec:confidence-radius`) with Table `tab:confidence-radius`: real-world use (phone horizontal accuracy at 68 %, 3GPP uncertainty circle and ellipse with confidence, the E911 50 m / 80 % requirement), the calibration method, and the results (multi-antenna R90 narrows by 4.5 to 6.3 m, 13 to 17 %, in every split, coverage 90 to 91 %; single-antenna radius does not narrow and its coverage falls short; a per-report adaptive radius is no better). Section introduction mentions IV-G. |
| `1_introduction.tex` | Contribution (i) adds the calibrated 90 % radius narrowed by 13 to 17 %. |
| `11_discussion.tex` | "Practical case": one sentence on the narrower radius and the 25 to 31 % smaller search area. |
| `12_limitations.tex` | New short paragraph "Confidence radius": five splits, same simulated realization, single-antenna coverage short of the target. |
| `13_conclusion.tex` | Result sentence added to the first paragraph; the confidence-radius follow-up removed and replaced by a hierarchical classifier on the 25×25 grid (block classifier, then a classifier within the block, against regression with history), so the count stays at "Five follow-ups". |
| `0_abstract.tex` | One clause on the radius (the abstract is not compiled). |
| `reference.bib` | Four new entries: `3gpp23032` (TS 23.032 V19.0.0, read from the ETSI PDF), `android_location_accuracy`, `barber2021jackknife` and `lei2018conformal` (volume, issue and pages checked against Crossref). |

Upload: `docs/_local/uploads/upload_6.12.26d/` (6 `.tex` files and `reference.bib`, with `CHANGES.md`).
