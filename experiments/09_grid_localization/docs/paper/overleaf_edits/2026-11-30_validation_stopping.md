# 2026-11-30: neural models rerun with validation stopping

The four macro-cell neural models (GRU, 1D-CNN, mask-aware 1D-CNN, 1D-CNN with attention) used to stop training on the error of the test users. All four were rerun on both macro-cell datasets with early stopping on 10 % of the training users, held out by user. Sources: `results_of_record/valstop_2026_11/` (see MANIFEST).

Files to upload to Overleaf (overwrite in the existing project):

| File | Change |
|---|---|
| `0_abstract.tex` | "2.8 to 4.1 m (15 to 21 %)" becomes "2.8 to 3.8 m (15 to 20 %)" |
| `13_conclusion.tex` | "15 to 21 %" becomes "15 to 20 %" |
| `7_results_mechanism.tex` | "headline gain of 15 to 21 %" becomes "15 to 20 %" |
| `8_results_no_gain.tex` | "gained 15 to 21 %" becomes "15 to 20 %" |
| `5_results_consistent_gain.tex` | uniform range "2.8 to 3.8 m, 15 to 20 %"; models within 0.7 m (was 0.47 m) at h = 5, XGBoost the most accurate; mixed range "2.4 to 4.1 m" (was 3.9), within 0.5 m (was 0.4 m); source comments |
| `4_experimental_setup.tex` | the stopping-rule paragraph now says all neural models stop on data the test never sees |
| `12_limitations.tex` | early-stopping paragraph rewritten: old rule, rerun, errors +0.3 to 0.5 m, gains changed by at most 0.3 m; old text kept as a `% CUT 2026-11-30` comment |
| `B_hyperparameters.tex` | "Neural training" row: stopping on 10 % of the training users, held out by user |
| `C_supplementary.tex` | four neural rows of `tab:history-gain` |
| `figures/fig_history_gain_ci.pdf`, `figures/fig_mixed_history_gain_ci.pdf` | regenerated with `fig_history_gain_ci.py`, x range -9 to 6 m (the 1D-CNN + attention single-antenna interval reaches -8.0 m) |
