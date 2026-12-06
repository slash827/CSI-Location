# Number check of the BIU report, 2026-12-06

Report: `docs/paper/Transition_History/` as compiled on 2026-12-06 (upload `upload_6.12.26`, 41 pages, commit `f43f1f8`).
Goal: every number in the report traced to `docs/results_of_record/` (or to the code or configuration it describes).

**Result: one wording error found and fixed (Section III-C, the time between snapshots); everything else checked is consistent with the records.**

## Method

1. **Text against its source comments (automatic).** Every paragraph and table of the report carries `% src:` comments that name the record and quote its values. A script split the 16 input files into 194 blocks, extracted the 2,026 numbers of the visible text, and matched each against the numbers of the block's source comment, allowing for rounding (and percentages of fractions). Small integers and structural constants (h values, split counts, 300 users, 3GPP 38.901) were skipped. Numbers that did not match were checked by hand (below).
2. **Source comments and tables against the records (by script).** For every results table, the cells were recomputed from the record files (`*_summary.json`, per-split CSVs) and compared after rounding: means over splits, seed-paired gains, and 95 % Student-t half-widths (t = 2.776 for five splits, 2.093 for 20).
3. **PDF scan.** The compiled PDF has no `??`, no `ef{` (broken `\ref`), and no `pending`; the Overleaf source equals the repository (all 18 `.tex` files and `reference.bib`).

## Tables

| Table (label) | Record | Cells | Result |
|---|---|---|---|
| II `tab:cross-study` | macro rows: `followup_2026_10/uniform_nlos`, `followup_2026_10/naive_baseline/uniform_nlos`; grid and 25×25 rows: `controlled_grid_2026_10/comparison_sets.csv`, `regression_25x25_2026_10/sequence_vs_trees/all_mae.md` | 36 | fine |
| IV `tab:gain-ta` | `ta_2026_12/neural_ta39_{uniform,mixed}` | 24 | fine |
| V `tab:grid-baselines` | `tracking_filter/ne_mixed`, `tracking_filter/ne_mixed_checks` (generic kernel), `history_irregular/ne_mixed[_cnn]` | 18 | fine |
| VI `tab:shared-env` | `device_generalization_2026_11/{macro_mixed,shared,seed2_shared,macro_uniform,shared_uniform}[_gru]` | 80 | fine |
| VII `tab:estimated-aoa` | `estimated_aoa_2026_12/est_multi[_c2]_{uniform,mixed}` | 56 | fine |
| VIII `tab:dense-aoa` | `estimated_aoa_2026_12/dense_d5` (written today from the records) | 30 | fine |
| IX `tab:device-offset` | `device_generalization_2026_11/shared_gru` | 32 | fine |
| X `tab:device-unseen` | `device_generalization_2026_11/{shared,seed2_shared,shared_uniform}_class_gru_h20` | 48 | fine |
| `tab:cg-mae-aoa` (App. C) | `controlled_grid_2026_10/comparison_sets.csv` | 48 | fine |
| `tab:r25-depth` (App. C) | `regression_25x25_2026_10/sequence_vs_trees/all_mae.csv` | 96 | fine |
| `tab:reference-levels` (App. C) | `naive_baseline/uniform_nlos`, `ablations_2026_09/pathloss_fit_summary.json`, `ablations_2026_09` seed repeats (k-NN), `followup_2026_10/uniform_nlos` | 10 | fine |
| `tab:supp-depth-valstop` (App. C) | `valstop_2026_12/depths_{uniform,mixed}` | 28 | fine (one half-width, 1.0549, printed 1.06: rounding boundary) |
| `tab:history-gain` (App. C) | trees `followup_2026_10/uniform_nlos`; k-NN `ablations_2026_09`; neural `valstop_2026_11/{gru,cnn}_uniform_nlos`; cost `ablations_2026_09/master_benchmark_rerun_summary.json` | 42 | fine |
| `tab:supp-retune` (App. C) | `ablations_2026_09/{xgb,rf}_per_h_retune_summary.json` | 20 | fine |
| `tab:no-interference` (App. C) | `followup_2026_10/{uniform_nlos,mixed_propagation}`, `followup_2026_10/no_interference/*` | 16 | fine |
| `tab:device-supp` (App. C) | `device_generalization_2026_11/*` (9 folders) | 72 | fine |
| I `tab:studies`, `tab:estimators`, `tab:hyperparameters`, `tab:nomenclature` | configuration and code (`configs/*.jsonc`, `model_zoo.py`) | – | checked only through the automatic text check |

## Prose, by section

All numbers in the text matched their source comments, apart from the ones listed here, which were checked by hand. Each source comment checked against its record is listed as well.

| Section | Checked against the records | Result |
|---|---|---|
| III Setup | Configuration: 256 subcarriers, 30 dBm, −104 dBm noise (`run_multi_user_300_25x25.m`), speeds 0.1-15 m/s (runner), 23 dBm UE and 5 dB NF (`run_bs_aoa_from_dataset.m`), range 21.2-157.0 m, 232 retained users (198 multi, 34 single), 225 cells, 96 × 96 m | fine |
| III-C Mobility | Δt recomputed from the dataset | **fixed**: the text gave 0.27-32.5 s, median 2.71 s, "across the 232 retained users"; that is true for the 198 multi-antenna users only. With the single-antenna users of a split, the maximum is 32.5-38.1 s and the median 1.55-2.71 s, depending on the split. Now: "across the multi-antenna macro-cell users … and the single-antenna users drawn for a split extend the range to at most 38.1 s". |
| IV-A, IV-B | constant guess 35.27 / 38.50; path-loss fit γ 3.26, σ 10.1 dB, σr 68 m at 95 m and 7 m at 10 m; grid 77.1 → 76.4 %, history gains 2.6-4.3 / 1.0-3.1 m | fine |
| IV-D | seven-estimator gains (15 to 19 %: 14.7 % Random Forest to 19.5 % 1D-CNN); re-tuning ≤ 0.44 m; one extra report 1.2 m (1.4 m in the single split, 18.99 → 17.63 m) | fine |
| IV-E | region gap 1.81 ± 0.27 against 1.54 ± 0.24 (`region_gain_did_vs_uniform.json`); no-interference gains | fine |
| IV-F (TA) | single-report TA: 0.60 / 0.61, strict 1.34 / 1.23, Random Forest −0.03 / 0.07; h = 10, 20: 0.64-0.75, strict 1.34-1.47; steps 9.8 / 78 m: h0 5.51-5.57 / 13.00-13.53, gain 0.27-0.29 / 1.11-1.12, strict 1.07-1.16 / 1.70-1.81; TA error: 15.08 / 11.79, 1.77 / 0.93 (XGBoost), 1.28 / 0.38 (Random Forest); neural TA error 28.5-33.4 % / 24.6-31.7 % | fine |
| V | grid baselines (table above); GRU keeps 85 to 90 % of its gain with imperfect history | fine |
| VI | channel groups (XGBoost / Random Forest angle 3.16 / 3.06, full 3.15 / 2.75, RSS 0.23 / −0.22, ray 0.25 / −0.01), angle mean, shuffled, elevation, azimuth; error shape (radial 17.21 → 14.06 m); exact angle (2.32 / 1.58 m, gain 0.00 / −1.02); correlated error (trees 5.2-6.7 % at ρ ≥ 0.9; neural 1.5-5.0 % at ρ 0.9-0.99, 7.6-10.6 % at ρ 0.5); depth (1.21 … 3.68) | fine |
| VII-A, VII-B | single-antenna gains, range strata, leave-one-user-out (12.02-12.45 m, GRU 1.62 m on the time split, 12.38 m unseen) | fine |
| VII-C | single-antenna RSS history by region (1.17 / 1.46, 1.18 / 2.01), LOS flag (1.28 / 1.41; flag 3.27 / 3.04; on top of the flag 1.01 / 0.77; by window 2.61 / 3.92, 0.79 / 0.34, 0.63 / −0.03; 14 % crossing windows); 50 % single share | fine |
| VII-D | shared-environment text (table above); 264 of 300 users | fine |
| VII-E | estimated angle (table above); neural with and without TA (GRU 9.35 / 2.07, 22 %; attention 30 %; TA 17-29 % neural, 9-10 % trees; uniform 25.8-26.4 m, at most 0.9 m); est_all single-antenna 30.6 → 11.3 m | fine |
| VII-F | dense samples (written today from `dense_d5`) | fine |
| VIII | device offsets, unseen classes (20.2 / 18.4 m; phones 19.3-21.5 m; 44.2 m at 20 dB; other environments 20.3-23.8 / 21.4-23.0 m); larger ensemble (25.7 / 29.4 against 31.0 / 31.6 / 34.3 m; GRU ahead by 1.4-2.3 m; within 1.4 m with both forms; unseen 3.6-6.2 m behind the GRU; trained 20.8-22.7 against unseen 25.1-28.2 m); XGBoost with differences 31.1 against 30.8 m; angle 51-69 → 30-38 m (MANIFEST) | fine |
| IX, IX-A, X | derived from the sections above (13 to 30 %, 1.5 to 7 %, 15 to 19 %, 16 to 22 % against 12 to 13 %) | fine |
| Appendix A | seeds (the 20-split list equals `DEFAULT_SEEDS`; five-split seeds 42 1 7 13 99; device study 42-46) | fine |

## Not covered

- Numbers inside figures (the figure scripts plot from the same records; they were not read back from the images).
- The grid rows of Table II with history (GRU at h = 15: 1.24, 0.60, 1.42, 1.30 m) were checked against the transcription `docs/paper/tables/T2_cross_study.md`, not against a JSON record; the snapshot rows were checked against `comparison_sets.csv`.
- The angle-model numbers of Section VIII (51-69 and 30-38 m) were checked against the MANIFEST, which states them as ranges over input forms; the means per folder (55.7-59.8 m and 31.2-34.0 m) lie inside those ranges.
- The abstract (`0_abstract.tex`) is not compiled into the technical report.

## Files

- Scripts (local scratchpad, not in the repository): `numcheck.py` (text against source comments), `tabcheck_est.py`, `sr.py` (seed-repeat gains), and inline checks for the other tables.
- Fix: `4_experimental_setup.tex` (III-C), uploaded in `docs/_local/uploads/upload_6.12.26b/`; change log `docs/paper/overleaf_edits/2026-12-06_number_check.md`.
