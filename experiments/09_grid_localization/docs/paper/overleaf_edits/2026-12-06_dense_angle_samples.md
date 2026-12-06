# BIU report, 2026-12-06: denser angle samples (new subsection VII-F)

New experiment: five channel-estimated angle samples per report instead of one (`run_bs_aoa_from_dataset.m` with `AOA_DENSE = 5`), on both macro-cell realizations. Tree ensembles over 20 splits with the sample at the report (`last`), the mean of the five samples (`mean`), and the five samples as separate features (`raw`); the GRU over five splits on a dense window of 30 steps (`history_mechanism_deep.py --dense-seq`). Numbers: `results_of_record/estimated_aoa_2026_12/dense_d5/`, MANIFEST section "estimated_aoa_2026_12 additions: dense angle samples (2026-12-06)".

| File | Change |
|---|---|
| `8_results_no_gain.tex` | New subsection VII-F "Denser Angle Samples" (`subsec:dense-aoa`) after Table VII, with Table `tab:dense-aoa`. Under mixed propagation, averaging the samples gives at most 0.43 m; kept separately they give 1.65 m (XGBoost, 16 %) and 1.97 m (Random Forest, 22 %), more than five reports of history (1.38 / 1.11 m); both together 2.00 / 1.84 m; GRU (20 splits) 1.62 m from the samples, 1.60 m from history, 2.26 m (25 %) from both, 0.1 to 0.2 m below Random Forest. Sample errors correlate 0.70 to 0.58 within a step; the angle change over a step is measured to a median 0.44° (true change 1.4°) under mixed propagation and 8.9° under uniform NLOS, where the samples add nothing. |
| `11_discussion.tex` | One sentence in "Practical case": angle samples between reports, kept as a sequence, give the tree ensembles 16 to 22 % from one step against 12 to 13 % from five reports of history. |
| `12_limitations.tex` | One sentence: the dense samples are spaced in distance, not time, share the scatterers of their chunk, and come without denser RSS and SINR. |

The mixed GRU row was first written with five splits and updated the same day to 20 (15 more seeds, `dense_d5/mixed_gru_seeds15`); the uniform GRU row has five.

Upload: `docs/_local/uploads/upload_6.12.26/` (3 `.tex` files, with `CHANGES.md`).
