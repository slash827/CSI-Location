# Results of Record

Machine-written outputs backing every number in `FINAL_REPORT.md` and
`technical_documentation.md`. These are the **source of truth**: the Markdown
documents are hand-transcribed from these files, and where the two ever disagree,
these win.

Copied verbatim from `results/notebook_experiments/multi_user_poc/` (which is
gitignored, being ~35 MB of plots and model checkpoints). Nothing here was edited
by hand — full float precision is preserved.

---

## `campaign_b/` — the 300-user macro-cell campaign

| File | Backs |
| :--- | :--- |
| `master_benchmark_summary.json` | The seven-model scorecard: MAE, P50, P90, per-cohort MAE, parameter counts, training times |
| `master_benchmark_scorecard.md` | Human-readable rendering of the same run |
| `ablation_results_summary.json` | History depth sweep, feature-set ablation, hardware ablation, antenna-cohort breakdown, LOS/NLOS split, distance-zone split |
| `bad_data_and_outlier_diagnostic_report.md` | Top-5 best/worst user audit, Voronoi boundary-crossing audit, turn-angle audit |
| `aoa_masking_experiment_report.md` | AoA validity masking (Option A) head-to-head |

> **Warning — Campaign B has uniform NLOS propagation, not the mixed LOS/NLOS map
> its config declares.** `run_multi_user_300_25x25.m` ignores the config's
> `mixed_scenario` block and assigns `3GPP_38.901_UMi_NLOS` to every track. Any
> LOS/NLOS split in these files — `propagation_breakdown` in
> `ablation_results_summary.json`, the zone rows in `history_gain_by_zone_summary.json`,
> the per-zone fits in `pathloss_fit_summary.json` — partitions a homogeneous map
> into geometric regions. Those partitions are real and the MAEs within them are
> correct; only the LOS/NLOS *labels* are wrong. See `FINAL_REPORT.md` §5.6.

> **Warning — `master_benchmark_summary.json` has drifted from the current
> pipeline.** Re-running it today (`ablations_2026_09/master_benchmark_rerun_summary.json`)
> reproduces five of seven models within 0.6 m, but Random Forest is 1.47 m better
> and 5.84 m better on the single-antenna cohort, and the k-NN baseline's
> single-antenna error is 5.07 m worse. Cite the re-run for §6.

> **Warning — the `rts_*` fields in `master_benchmark_summary.json` are invalid.**
> They were produced before the `delta_t` defect was found and fixed (see below).
> Every **raw** field in that file is correct and is what the report cites; only
> the smoothing columns are affected. Use `ablations_2026_09/` for smoothing.

## `ablations_2026_09/` — September ablations

| File | Backs |
| :--- | :--- |
| `knn_sweep_rts_retune_summary.json` | k-NN history sweep, h ∈ {0,1,3,5,10}. **The `rts_retune` block is pre-fix and invalid**; the `knn_history_sweep` block is correct and is what §5.4 cites |
| `xgb_per_h_retune_summary.json` | Per-depth Optuna re-tuning of XGBoost (§5.5). Tuned on training users only; test users evaluated once |
| `master_benchmark_rerun_summary.json` | The §6 scorecard regenerated under the current pipeline, with a row-by-row comparison against `campaign_b/master_benchmark_summary.json`. **This supersedes that file's error columns.** |
| `rf_per_h_retune_summary.json` | **B5** — the same per-depth Optuna protocol on Random Forest (§5.5). Null result: 20 trials per depth move it by −0.046 to +0.066 m |
| `rts_retune_all_models_summary.json` | Cross-model Kalman/RTS sweep, **post-fix**. Backs the §7.7 table |
| `rts_retune_report.md` | Human-readable rendering of the same run |
| `per_user_process_noise_summary.json` | Global vs per-user process noise, `q_u = k·v_u`, wide grids (§7.7) |
| `history_gain_by_zone_summary.json` | **A1** — history gain per propagation zone. Backs §5.6, the LOS vs NLOS prediction test |
| `aoa_masking_across_models_summary.json` | **A2** — AoA masking applied to k-NN, RF, XGBoost. Backs §7.6.1, the negative generalisation result |
| `pathloss_fit_summary.json` | **A3** — fitted γ and σ per Voronoi zone, and the recomputed range-resolution table. Backs §7.5 |
| `deep_history_sweep_trees_summary.json` | **A4** — XGBoost depth sweep to h=30. Backs the saturation finding in §5.4 |
| `history_by_speed_class_summary.json` | **B1** — history sweep within each speed class. Backs §5.8, the finding that the useful window is spatial rather than temporal |
| `trajectory_diagnostics_summary.json` | **B4** — per-user trajectory diagnostics regenerated against the fixed time base, plus population raw / RTS-default / RTS-tuned / causal-Kalman MAE. Backs Figures 5 and 6 |
| `seed_repeats_all_models_summary.json` | **B2** — five-seed repeats across all seven families at h=0 and h=5. Backs §5.7: marginal spread, seed-paired history CIs, and the finding that scorecard ranks 1-6 are a statistical tie |
| `history_sweep_all_models_summary.json` | **B3** — h ∈ {0,1,3,5,10} for all seven families under one protocol. Backs §5.4 and Figure 2, replacing a figure that mixed three experiments |
| `seed_repeats_summary.json` | **A5** — five-seed repeats, marginal spread and seed-paired CIs. Backs §5.7, the noise floor |

### Reproducing the September ablations

```bash
E=experiments/09_grid_localization/src/python/experiments_ablation
.venv/Scripts/python $E/master_benchmark_rerun.py        # scorecard, ~14 min (GPU)
.venv/Scripts/python $E/rf_per_h_retune.py               # B5, ~2 h (CPU)
.venv/Scripts/python $E/regenerate_trajectory_diagnostics.py  # B4, ~6 min (GPU)
.venv/Scripts/python $E/seed_repeats_all_models.py       # B2, ~95 min (GPU)
.venv/Scripts/python $E/history_sweep_all_models.py      # B3, ~50 min (GPU)
.venv/Scripts/python $E/history_by_speed_class.py        # B1, ~22 min (GPU)
.venv/Scripts/python $E/history_gain_by_zone.py          # A1, ~5 min
.venv/Scripts/python $E/aoa_masking_across_models.py     # A2, ~10 min
.venv/Scripts/python $E/fit_pathloss_per_zone.py         # A3, ~1 min
.venv/Scripts/python $E/deep_history_sweep_trees.py      # A4, ~2 min
.venv/Scripts/python $E/seed_repeats.py                  # A5, ~4 min
```

## `history_sweeps_july/` — independent corroboration

| File | Backs |
| :--- | :--- |
| `xgb_history_sweep_results.csv` | XGBoost h ∈ {0..10} on 7 raw channels — independent confirmation that tree ensembles do not turn at h=10 (§5.4) |
| `rf_history_sweep_results.csv` | Random Forest, same |

These predate the derived-feature pipeline and used `build_history_features`, so
their `mae_rts` column has a **correct** time base and is unaffected by the defect.

## `mixed_propagation_2026_09/` — Job 1, real LOS/NLOS data (2026-10-07)

Same filenames as `ablations_2026_09/` but a different dataset: these ran on
`sim_data_300users_mixed_2026-09-18_20-25-01` (per-segment independent channel
generation, real `is_los`), not the uniform-NLOS baseline. See
`docs/Project_documentation/CONTINUE_HERE.md` §1a for the fix and the full
results narrative.

| File | Backs |
| :--- | :--- |
| `master_benchmark_rerun_summary.json` | Scorecard on the mixed dataset. MAE drops 1.5–3.9 m vs. the uniform-NLOS baseline — a structural effect of 76.9% LOS samples, not evidence on its own |
| `history_gain_by_zone_summary.json` | History gain per region: +15.94% in the LOS regions vs +8.65% in the NLOS regions (+7.29 pp), seed 42, XGBoost. **Not evidence of a propagation effect** — the same regions show +15.98% vs +4.84% on the uniform-NLOS dataset (`ablations_2026_09/history_gain_by_zone_summary.json`), and the 20-seed control in `followup_2026_10/` finds no difference between the datasets. The earlier "§6.4 re-confirmed" reading was wrong; see `REPORT_SKELETON_VALIDATION.md` A4 |
| `pathloss_fit_summary.json` | LOS γ=2.58, NLOS γ=3.60 — physically correct, confirms real propagation difference, not an RSS offset artifact |
| `history_sweep_all_models_summary.json` | 7/7 model families improve with history on the mixed data, 11.3–23.3% gains, six of seven peak at h=10 |
| `seed_repeats_all_models_summary.json` | All 7 families significant at 95% CI, gains 11.37–15.43% — matches the original uniform-NLOS B2 result (11.0–14.7%) |

## `blocked_los_2026_09/` — Job 2, B6 LOS→blocked→LOS (2026-10-07)

Five seeds (42, 1, 7, 13, 99) on the 360-user B6 dataset
(`sim_data_b6_2026-09-19_12-54-09`, strip widths 5–150 m). See
`CONTINUE_HERE.md` §1b and §4.

| File | Backs |
| :--- | :--- |
| `b6_seed42_summary.json`, `b6_seed1_summary.json`, `b6_seed7_summary.json`, `b6_seed13_summary.json`, `b6_seed99_summary.json` | Per-seed `b6_los_blocked_los_analysis.py` runs. **Result: flat, not peaked** — gain within the blocked interval hovers 24–32% across the whole 5–150 m range, no coherent rise-then-fall. Evidence against the specific grows-then-decays prediction; history still helps throughout |

## `diagnostics_2026_10/` — history-mechanism diagnostic (2026-10-07)

Requested by Alon: which input channels carry the history gain, per device
group and range. `history_mechanism_diagnostic.py` retrains k-NN, Random
Forest, XGBoost (master-benchmark hyperparameters, unseen-user split) on six
column subsets of the same h=5 windows — `pure_snap`, `snap` (=h=0),
`rss_hist`, `angle_hist`, `ray_hist`, `full` (=h=5) — 5 seeds each, paired by
sample and by seed. Script and its test (`test_history_mechanism_diagnostic.py`,
10/10 passing) live in `src/python/experiments_ablation/`.

| File | Backs |
| :--- | :--- |
| `baseline_uniform_nlos/history_mechanism_diagnostic_summary.json` | Run on `sim_data_300users_2026-07-25_11-46-11` (uniform NLOS). **Angle channel carries the multi-antenna gain**: `angle_hist` alone (+2.79 to +5.19 m) matches or beats `full`; `rss_hist`/`ray_hist` near zero, mostly inside CI. Single-antenna: every condition, every model, CI includes zero — no gain anywhere |
| `baseline_uniform_nlos/errors_first_seed.npz` | Per-sample errors + predicted/true xy, seed 42, `snap` and `full` conditions — for trajectory/error-distribution figures |
| `mixed_propagation/history_mechanism_diagnostic_summary.json` | Run on `sim_data_300users_mixed_2026-09-18_20-25-01`. Same angle-dominant pattern. LOS/NLOS split (this dataset only): `angle_hist` gain bigger in the LOS regions than the NLOS regions for both XGBoost (16.9% vs 10.0%) and RF (14.8% vs 8.8%) — a regional difference that `followup_2026_10/` shows is also present with no LOS, so not a propagation effect. Single-antenna `rss_hist`/`full` gains **do clear CI** here (XGBoost +1.36±0.26 m, RF +1.99±0.66 m) — unlike the uniform-NLOS run, where single-antenna never clears. Not yet explained |
| `mixed_propagation/errors_first_seed.npz` | Same, for the mixed dataset |

Full per-seed and per-user breakdowns are inside each `*_summary.json`
(`per_seed`, `per_user` keys) — not duplicated here.

### Reproducing

```bash
E=experiments/09_grid_localization/src/python/experiments_ablation
.venv/Scripts/python $E/history_mechanism_diagnostic.py --data-dir results/grid_localization/grid_25x25/sim_data_300users_2026-07-25_11-46-11            # ~5-80 min CPU, RF dominates; expect machine-sleep stalls if unattended
.venv/Scripts/python $E/history_mechanism_diagnostic.py --data-dir results/grid_localization/grid_25x25/sim_data_300users_mixed_2026-09-18_20-25-01       # ~5 min CPU
```

## `followup_2026_10/` — follow-up to the mechanism diagnostic (2026-10-12)

Runs that settle the open points of `docs/REPORT_SKELETON_VALIDATION.md`; that
document is the narrative for everything here. Scripts:
`history_mechanism_followup.py` (classical models, 11 unit tests) and
`history_mechanism_deep.py` (the four neural models), both in
`src/python/experiments_ablation/`. Same protocol as the diagnostic. All
intervals are Student-t 95% over seed-paired differences. Files are the
scripts' JSON output with whitespace removed; nothing else was changed.

| File | Backs |
| :--- | :--- |
| `uniform_nlos/history_mechanism_followup_summary.json` | 20 seeds, XGBoost + RF, `sim_data_300users_2026-07-25_11-46-11`. Extra conditions `az_hist`, `el_hist`, `angle_mean`, `angle_stats`, `angle_shuffled`; error by region, range band and region x range; radial/tangential RMS, radial share, range correlation. **Elevation history carries >80% of the gain; an order-free window mean recovers all of it** |
| `mixed_propagation/history_mechanism_followup_summary.json` | Same on `sim_data_300users_mixed_2026-09-18_20-25-01`, plus `snap_los` and strata by real LOS and by whether the window crosses an LOS/NLOS boundary |
| `mixed_propagation/region_gain_did_vs_uniform.json` | Seed-paired contrast of the LOS-region minus NLOS-region gain between the two datasets. **No difference (−0.16 ± 0.28 m, XGBoost angle history): LOS propagation does not change the history gain** |
| `mixed_propagation_los_flag/history_mechanism_followup_summary.json` | 20 seeds, conditions `rss_hist`, `full`, `snap_los`, `rss_hist_los`. Single-antenna gain on mixed data: oracle LOS flag +3.3 m; RSS history adds +1.0 m on top, mostly in boundary-crossing windows |
| `blocked_los/history_mechanism_followup_summary.json` | 20 seeds on `sim_data_b6_2026-09-19_12-54-09`, by device group, blocked/unblocked and strip width. **Multi-antenna +6.3 m (36%) blocked, +6.7 m unblocked; single-antenna no detectable gain; all of it azimuth averaging.** Supersedes the pooled 5-seed reading in `blocked_los_2026_09/` |
| `aoa_impairment/clean/…` | 10 seeds, uniform NLOS, exact AoA. Multi-antenna error ~2 m, **history gain zero** |
| `aoa_impairment/quant5_only/…`, `noise4_only/…`, `noise8_quant5/…` | 10 seeds each: 5° quantization only (14.2 m, gain +1.9 m), 4° noise only (18.5 m, +3.1 m), 8° noise + 5° quantization (21.7 m, +2.4 m) |
| `aoa_impairment/corr_rho{0,0.5,0.9,0.99}/…` | 10 seeds each: AoA error AR(1) along the walk with lag-1 correlation rho. **Gain falls from +3.1 m (17%) at rho=0 to about +1.0 m (5–6%) at rho>=0.9** |
| `neural_uniform_nlos/{cnn-gru,cnn_attn,mask_aware_cnn}/history_mechanism_deep_summary.json` | 5 seeds each, uniform NLOS, all four neural models: angle history alone equals full history (+2.98 to +3.43 m vs +2.85 to +3.19 m); RSS history under +0.2 m |
| `neural_exact_aoa/{cnn,gru,cnn_attn-mask_aware_cnn}/…` | 5 seeds, exact AoA, h=0 vs h=5. Error 1.8–3.2 m; **history gain negative in all four (−0.48 to −0.78 m)** |
| `neural_corr_rho0.9/{cnn-gru,cnn_attn-mask_aware_cnn}/…` | 5 seeds, AoA error lag-1 correlation 0.9. **Gain +0.34 to +0.61 m (2–3%)** |
| `neural_mixed/{cnn-gru,cnn_attn-mask_aware_cnn}/…` | 5 seeds, mixed dataset, `snap` / `rss_hist` / `full`. Multi-antenna +2.9 to +3.1 m; single-antenna RSS-history gain clears its interval for GRU and CNN+attention only |
| `history_depth/h{1,3,10,20}/history_mechanism_followup_summary.json` | 10 seeds, uniform NLOS, `--history` 1, 3, 10, 20. Gain +1.2 / +2.5 / +3.5 / +3.7 m (XGBoost; h=5 is in `uniform_nlos/`). Window-mean-only input collapses at h=20 |
| `single_share_50/{uniform_nlos,mixed_propagation}/…` | 20 seeds with `--single-ant-ratio 0.5` (14–22 single-antenna test users per seed). Uniform: XGBoost +0.30 ± 0.24 m, RF +0.18 ± 0.24 m. Mixed: +1.23 ± 0.15 m, +1.39 ± 0.14 m. **Different training mix from the report** |
| `knn_uniform_nlos/…` | 5 seeds, k-NN through the follow-up conditions: elevation +3.34 m, azimuth +1.89 m |
| `no_interference/{uniform_nlos,mixed_propagation}/history_mechanism_followup_summary.json` | 20 seeds with `--no-interference` (SINR recomputed as SNR = the same simulation with the interfering BSs off). **Multi-antenna: h=0 error +0.6 to +1.0 m, history gain +0.3 to +0.4 m larger. Conclusions unchanged** |
| `naive_baseline/{uniform_nlos,mixed_propagation}/naive_position_baseline_summary.json` | `naive_position_baseline.py`, 20 seeds: always predict the mean training position. 35.27 m multi-antenna, 38.50 m single-antenna, 35.67 m overall |

### Reproducing

```bash
E=experiments/09_grid_localization/src/python/experiments_ablation
U=results/grid_localization/grid_25x25/sim_data_300users_2026-07-25_11-46-11
M=results/grid_localization/grid_25x25/sim_data_300users_mixed_2026-09-18_20-25-01
.venv/Scripts/python $E/history_mechanism_followup.py --data-dir $U            # ~30 min CPU
.venv/Scripts/python $E/history_mechanism_followup.py --data-dir $M            # ~27 min
.venv/Scripts/python $E/history_mechanism_followup.py --did <uniform summary.json> <mixed summary.json>
.venv/Scripts/python $E/history_mechanism_followup.py --data-dir $M --conditions rss_hist full snap_los rss_hist_los
.venv/Scripts/python $E/history_mechanism_followup.py --data-dir results/b6_los_blocked_los/sim_data_b6_2026-09-19_12-54-09 --b6
S="42 1 7 13 99 3 11 17 23 29"
.venv/Scripts/python $E/history_mechanism_followup.py --data-dir $U --seeds $S --aoa-noise-std 0 --aoa-quant-step 0.000001
.venv/Scripts/python $E/history_mechanism_followup.py --data-dir $U --seeds $S --aoa-noise-std 0 --aoa-quant-step 5
.venv/Scripts/python $E/history_mechanism_followup.py --data-dir $U --seeds $S --aoa-noise-std 4 --aoa-quant-step 0.000001
.venv/Scripts/python $E/history_mechanism_followup.py --data-dir $U --seeds $S --aoa-noise-std 8 --aoa-quant-step 5
for r in 0 0.5 0.9 0.99; do .venv/Scripts/python $E/history_mechanism_followup.py --data-dir $U --seeds $S --aoa-noise-corr $r --conditions rss_hist angle_hist full az_hist el_hist angle_mean; done
ALL="cnn gru cnn_attn mask_aware_cnn"
.venv/Scripts/python $E/history_mechanism_deep.py --data-dir $U --models $ALL --conditions snap rss_hist angle_hist angle_mean full
.venv/Scripts/python $E/history_mechanism_deep.py --data-dir $U --models $ALL --conditions snap full --aoa-noise-std 0 --aoa-quant-step 0.000001
.venv/Scripts/python $E/history_mechanism_deep.py --data-dir $U --models $ALL --conditions snap full --aoa-noise-corr 0.9
.venv/Scripts/python $E/history_mechanism_deep.py --data-dir $M --models $ALL --conditions snap rss_hist full
# neural runs: ~5 min per training alone at ~8% GPU use (CPU-bound batching); run several
# processes side by side, one or two models each - the output folder is named after the models
for h in 1 3 10 20; do .venv/Scripts/python $E/history_mechanism_followup.py --data-dir $U --seeds $S --history $h --conditions rss_hist angle_hist full el_hist az_hist angle_mean; done
.venv/Scripts/python $E/history_mechanism_followup.py --data-dir $U --single-ant-ratio 0.5 --conditions rss_hist angle_hist full
.venv/Scripts/python $E/history_mechanism_followup.py --data-dir $M --single-ant-ratio 0.5 --conditions rss_hist angle_hist full snap_los rss_hist_los
.venv/Scripts/python $E/history_mechanism_followup.py --data-dir $U --seeds 42 1 7 13 99 --models knn
.venv/Scripts/python $E/history_mechanism_followup.py --data-dir $U --no-interference --conditions pure_snap rss_hist angle_hist full
.venv/Scripts/python $E/history_mechanism_followup.py --data-dir $M --no-interference --conditions pure_snap rss_hist angle_hist full snap_los
.venv/Scripts/python $E/naive_position_baseline.py --data-dir $U
.venv/Scripts/python $E/naive_position_baseline.py --data-dir $M
```

## `superseded/` — kept for provenance, do not cite

| File | Why superseded |
| :--- | :--- |
| `rts_retune_all_models_PREFIX_BROKEN_DT.json` | Ran before the `delta_t` fix; its RTS figures (−28% to −48%) are artifacts |
| `diagnostic_BEST_user_119_ant2_PREFIX_BROKEN_DT.png` | The old Figure 5. Its smoothed track collapses to a stub and its RTS error sawtooths 0–30 m; regenerated by B4 |
| `diagnostic_WORST_user_250_ant1_PREFIX_BROKEN_DT.png` | The old Figure 6, same defect |
| `per_user_process_noise_narrow_grid.json` | Correct, but the swept grids were too narrow and the optima sat on a boundary. Replaced by the wide-grid run |

---

## The `delta_t` defect, in one paragraph

`DerivedCSI1DDataset` standardises `SIGNAL_COLS` in place, and `delta_t` is one of
those columns because it is a model input. The per-sample `delta_t` handed to the
Kalman/RTS smoother was read *after* that standardisation, so the smoother
received z-scores rather than seconds: 85.8% of values were negative and got
clamped to 0.01 s by `max(0.01, dt)`, destroying the state transition. Fixed in
commit `dee50dd`. **Only smoothing results are affected** — every raw MAE in every
file here is correct.

## Reproducing

```bash
# error decomposition into range vs bearing components
.venv/Scripts/python experiments/09_grid_localization/src/python/experiments_ablation/error_decomposition.py

# k-NN history sweep + RTS re-tune
.venv/Scripts/python experiments/09_grid_localization/src/python/experiments_ablation/knn_sweep_and_rts_retune.py

# per-depth XGBoost re-tune
.venv/Scripts/python experiments/09_grid_localization/src/python/experiments_ablation/xgb_per_h_retune.py

# cross-model RTS sweep
.venv/Scripts/python experiments/09_grid_localization/src/python/experiments_ablation/rts_retune_all_models.py

# global vs per-user process noise
.venv/Scripts/python experiments/09_grid_localization/src/python/experiments_ablation/per_user_process_noise.py
```

All of these require the simulation data under `results/grid_localization/grid_25x25/`,
which is gitignored — see `docs/Project_documentation/SHARING.md` for how to obtain it.

## controlled_grid_2026_10 — regenerated 15x15 controlled grid (2026-10-13)

Source: `results/controlled_grid_2026_10/{centre_bs,ne_bs}` (local, gitignored); data `sim_data_multi_user_2026-10-13_01-02-45` (centre) and `sim_data_ne_bs_2026-10-13_01-02-42` (NE), generated at 3.5 GHz with one uniform UMi NLOS scenario for every walk (generator commit `a86ae4a`). Pipeline: `multi_user_pipeline.py --sinr-dependent-aoa --models xgboost rf --history 3 --n-jobs 8`, all experiments, no tuned parameters. Each folder holds `results_summary.csv`, `per_user_breakdown.csv`, `per_cell_breakdown.csv`, `data_volume_sweep.csv`, `experiment_config.json`, `PIPELINE_REPORT.md` and the simulation's `data_generation_config.jsonc`. Backs technical_documentation.md §7.2–7.3 and report Section 5. Supersedes the 2026-06-12 results (data at 2.6 GHz, walk-start scenarios).

## device_generalization_2026_11 — absolute values against differences, unseen devices (2026-11-07/08)

Source: `results/device_generalization/<arm>/` (local, gitignored). Script `experiments_ablation/device_generalization.py`; each folder holds `device_generalization.csv` (per seed, model, representation, test condition and test group), `device_generalization_summary.csv` (mean and std over the five unseen-user splits, seeds 42–46) and `run_info.json` (data folder and arguments). Representations: `snap` (h = 0), `abs` (levels of the last h + 1 reports), `diff` (consecutive differences), `both`, `wnorm` (levels minus the window mean); h = 5. Test conditions perturb the RSS of test users only: constant offset with σ in {0, 3, 6, 10, 15, 20} dB, drift (6 dB offset plus a 0.1 dB/report random walk), quantization (6 dB offset, 2 dB steps). No static device features are given to the models.

- `macro_mixed*`: old 300-user mixed data (`sim_data_300users_mixed_2026-09-18_20-25-01`), where every user has its own channel realization.
- `shared*`: shared-environment data `sim_data_shared_devices_2026-11-07` from `run_shared_env_devices.m` (one environment for all users, shared seed 20261107, four device classes, IoT downsampled to 15 % of users).
- `seed2_*`: the same arms on a second shared environment, `sim_data_shared_devices_2026-11-07_seed2` (shared seed 20261108).
- Suffixes: `_class` trains on flagship and midtier only; `_aoa` adds AoA embeddings; `_gru` is the GRU sequence model, otherwise XGBoost and random forest; `_nocross` trains and tests only on windows inside one Voronoi zone; `_cross` reports the crossing and interior groups of the full-window model.

- `_aoa_drop`: with `--aoa-dropout 0.3`, the AoA embeddings of 30 % of training users are zeroed, as for a single-antenna device. This fixes the known issue below: IoT error with AoA falls from 51–69 m to 30–38 m.
- `_var1` to `_var4`: training-variety sweep with `--max-train-users 55` (equal training size); training classes midtier; + flagship; + vehicle; + IoT. Both GRU and XGBoost rows are in the files.
- `_h10`, `_h20`: history length 10 or 20 instead of 5 (`_h10_nocross` also drops windows that cross a Voronoi zone).
- `seed2_shared`, `seed2_shared_gru` (added 2026-11-16): all classes in training on the second shared environment, to give the separate-against-shared table a second environment.
- `macro_uniform*` (added 2026-11-16): old per-user uniform-NLOS campaign B data (`sim_data_300users_2026-07-25_11-46-11`), separate channel realization per user.
- `shared_uniform*` (added 2026-11-16): shared environment with uniform UMi NLOS in every cell, `sim_data_shared_devices_2026-11-16_uniform_nlos` (`SHARED_UNIFORM_SCENARIO = '3GPP_38.901_UMi_NLOS'`, shared seed 20261107, same users and devices as `shared*`). Pairs with `macro_uniform*` to separate the effect of the shared environment from that of mixed propagation.

Separate against shared environment, all classes in training, h = 5, no offset; h = 0 error in m and history gain (h = 0 error minus error with history) with 95 % t interval over the five splits:

| Propagation | Environment | Model | Devices | h = 0 | Levels | Differences | Both |
|---|---|---|---|---|---|---|---|
| Mixed | Separate | XGBoost | multi | 29.4 | 2.3 ± 0.6 | −3.3 ± 0.4 | 2.4 ± 0.6 |
| Mixed | Separate | XGBoost | single | 28.7 | 2.6 ± 0.5 | −2.9 ± 1.3 | 2.9 ± 0.6 |
| Mixed | Separate | GRU | multi | 28.3 | 1.8 ± 0.3 | −3.6 ± 0.6 | 2.1 ± 0.8 |
| Mixed | Separate | GRU | single | 27.8 | 2.3 ± 0.7 | −2.7 ± 1.3 | 2.9 ± 0.6 |
| Mixed | Shared (1) | XGBoost | multi | 30.6 | 3.9 ± 0.4 | −0.3 ± 0.5 | 4.6 ± 0.4 |
| Mixed | Shared (1) | XGBoost | single | 32.1 | 2.8 ± 1.1 | −0.2 ± 1.4 | 3.5 ± 0.8 |
| Mixed | Shared (1) | GRU | multi | 29.8 | 5.2 ± 0.7 | 6.8 ± 1.9 | 9.0 ± 1.3 |
| Mixed | Shared (1) | GRU | single | 32.1 | 3.6 ± 1.1 | 5.4 ± 3.7 | 7.2 ± 2.0 |
| Mixed | Shared (2) | XGBoost | multi | 31.4 | 4.1 ± 0.5 | 0.3 ± 0.6 | 5.8 ± 0.6 |
| Mixed | Shared (2) | XGBoost | single | 31.0 | 3.2 ± 1.0 | −0.6 ± 2.0 | 4.1 ± 1.3 |
| Mixed | Shared (2) | GRU | multi | 30.4 | 6.2 ± 1.1 | 6.5 ± 2.5 | 8.9 ± 1.8 |
| Mixed | Shared (2) | GRU | single | 30.7 | 3.9 ± 3.9 | 4.1 ± 4.9 | 5.7 ± 4.3 |
| Uniform NLOS | Separate | XGBoost | multi | 33.7 | 0.2 ± 0.3 | −2.0 ± 0.4 | 0.4 ± 0.3 |
| Uniform NLOS | Separate | XGBoost | single | 33.4 | −0.2 ± 0.6 | −2.3 ± 1.2 | −0.2 ± 0.7 |
| Uniform NLOS | Separate | GRU | multi | 33.6 | 0.3 ± 0.3 | −2.1 ± 0.4 | 0.2 ± 0.4 |
| Uniform NLOS | Separate | GRU | single | 33.5 | −0.2 ± 0.7 | −1.9 ± 1.3 | −0.0 ± 0.5 |
| Uniform NLOS | Shared | XGBoost | multi | 34.2 | 5.1 ± 0.5 | 1.1 ± 0.6 | 5.8 ± 0.5 |
| Uniform NLOS | Shared | XGBoost | single | 32.8 | 2.0 ± 2.0 | −0.7 ± 2.6 | 2.5 ± 2.0 |
| Uniform NLOS | Shared | GRU | multi | 32.6 | 7.4 ± 1.2 | 5.1 ± 2.0 | 10.1 ± 2.2 |
| Uniform NLOS | Shared | GRU | single | 33.1 | 3.8 ± 3.1 | 1.8 ± 4.3 | 5.9 ± 3.2 |

With separate realizations and uniform NLOS, history gives no gain for either model. With one shared environment, it gives 5–10 m for multi-antenna users. For single-antenna users, only the GRU with both representations has an interval clear of zero. `shared_uniform_class_gru_h20` (trained on phones, h = 20, no offset) gives on unseen classes: IoT levels 26.1, differences 23.8, both 22.5 m; vehicle 25.2, 21.0, 22.7 m. At a 20 dB offset, levels rise to 35.2 (IoT) and 39.2 m (vehicle), while differences stay unchanged.

`shared_class_xgbbig_h20`, `shared_uniform_class_xgbbig_h20` (added 2026-12-04): `device_generalization.py --class-split --train-classes flagship midtier --h 20 --models xgboost_big` (400 trees, depth 8, lr 0.05), first mixed and uniform-NLOS shared environments, five splits. Mean error (m), offset 0 dB (20 dB in brackets), snap / levels / differences / both:

| Environment | Class | Snap | Levels | Differences | Both |
|---|---|---|---|---|---|
| Mixed (1) | flagship (trained) | 29.9 | 22.6 (32.2) | 24.5 (24.5) | 21.8 (30.6) |
| Mixed (1) | mid-tier (trained) | 30.8 | 23.0 (34.3) | 25.0 (25.0) | 21.6 (31.9) |
| Mixed (1) | IoT (unseen) | 34.1 | 30.2 (39.0) | 25.1 (25.1) | 27.6 (34.2) |
| Mixed (1) | vehicle (unseen) | 32.8 | 30.4 (35.5) | 24.6 (24.6) | 27.9 (33.8) |
| Uniform NLOS | flagship (trained) | 33.5 | 23.1 (32.5) | 26.7 (26.7) | 22.4 (29.0) |
| Uniform NLOS | mid-tier (trained) | 34.8 | 24.2 (34.3) | 27.3 (27.3) | 22.7 (30.1) |
| Uniform NLOS | IoT (unseen) | 33.1 | 27.9 (33.9) | 27.8 (27.8) | 26.0 (29.2) |
| Uniform NLOS | vehicle (unseen) | 35.7 | 27.3 (37.0) | 27.2 (27.2) | 25.1 (32.8) |

With the differences the larger ensemble also locates the unseen classes as accurately as the trained phones, unchanged by the offset, but 4 to 6 m less accurately than the GRU (Table IX: mixed 20.2 / 18.4, uniform 23.8 / 21.0 m).

`seed2_shared_class_xgbbig_h20` (added 2026-12-05): same command on the second mixed environment (`sim_data_shared_devices_2026-11-07_seed2`). Snap / levels / differences / both at 0 dB (20 dB): flagship 29.9 / 22.5 (39.2) / 25.0 (25.0) / 21.2 (35.6); mid-tier 30.7 / 23.2 (39.9) / 24.7 (24.7) / 20.8 (36.0); IoT 34.0 / 28.3 (41.1) / 24.7 (24.7) / 26.3 (35.3); vehicle 35.8 / 30.4 (41.5) / 25.3 (25.3) / 28.2 (38.4). GRU (`seed2_shared_class_gru_h20`, differences): IoT 21.1, vehicle 20.3. Unseen class minus the mean of the two trained phone classes, differences, seed-paired 95 % t interval: Mixed 1 IoT +0.4 ± 4.5, vehicle −0.1 ± 2.6; Mixed 2 −0.2 ± 4.4, +0.4 ± 0.7; uniform NLOS +0.8 ± 4.5, +0.2 ± 2.5 m.

Known issue: in the `_class_aoa` arms the IoT group (single antenna, AoA masked to zero) has errors above the constant guess, because no training user has masked AoA (fixed by the `_aoa_drop` arms).

## valstop_2026_11 — macro-cell neural models with validation stopping (2026-11-30)

Source: `results/notebook_experiments/multi_user_poc/seed_repeats_all_models_2026-11-30_*_valstop_*` (local, gitignored). Script `experiments_ablation/seed_repeats_all_models.py --val-frac 0.1`: 10 % of the training users are held out by user (`RandomState(seed + 2000)`), early stopping uses their error, and the test users are only predicted once at the end. Before this rerun, `model_zoo.train_deep` stopped on the test-user error. Seeds 42, 1, 7, 13, 99; h = 0 and h = 5.

- `gru_uniform_nlos_summary.json`, `cnn_uniform_nlos_summary.json`: `sim_data_300users_2026-07-25_11-46-11` (uniform NLOS). The CNN file holds `cnn`, `mask_aware_cnn` and `cnn_attn`.
- `gru_mixed_summary.json`, `cnn_mixed_summary.json`: `sim_data_300users_mixed_2026-09-18_20-25-01` (mixed propagation).

These replace the neural rows of `ablations_2026_09/seed_repeats_all_models_summary.json` and `mixed_propagation_2026_09/seed_repeats_all_models_summary.json` in the report (Table `tab:history-gain`, the two gain figures). Effect: the h = 5 overall error rose by 0.26 to 0.53 m; the multi-antenna gain changed by at most 0.29 m (uniform: GRU 3.54 to 3.62, 1D-CNN 3.73 to 3.83, mask-aware 3.47 to 3.49, attention 4.06 to 3.77 m; mixed: GRU 3.53 to 3.76, 1D-CNN 3.65 to 3.65, mask-aware 3.50 to 3.49, attention 3.89 to 4.11 m). All single-antenna intervals still span zero.

Reproducing the report values: `paper/Transition_History/figure_scripts/history_gain_data.py --neural-uniform <ablations_2026_09 summary> valstop_2026_11/gru_uniform_nlos_summary.json valstop_2026_11/cnn_uniform_nlos_summary.json --neural-mixed <mixed_propagation_2026_09 summary> valstop_2026_11/gru_mixed_summary.json valstop_2026_11/cnn_mixed_summary.json`, then `fig_history_gain_ci.py data/history_gain_<set>.csv ../figures/<figure>.pdf --xlim -9 6`.

## valstop_2026_12 — Section VI neural results with validation stopping (2026-12-03)

Source: `results/notebook_experiments/multi_user_poc/history_mechanism_deep_*valstop_*` (local, gitignored). Script `experiments_ablation/history_mechanism_deep.py --models gru cnn cnn_attn mask_aware_cnn --val-frac 0.1`, seeds 42, 1, 7, 13, 99, h = 5, uniform NLOS (`sim_data_300users_2026-07-25_11-46-11`). Stopping as in `valstop_2026_11`. Each file holds all four models.

- `channels_uniform/`: conditions snap, rss_hist, angle_hist, angle_mean, full. Multi-antenna gain over snap: angle_hist 3.01 to 3.48 m, full 2.78 to 3.31 m, rss_hist -0.04 to +0.29 m (no interval clears zero).
- `rho0.9_uniform/`: 4° error with lag-1 correlation 0.9 (`--aoa-noise-corr 0.9`). Full-history gain 0.45 to 0.91 m (2.3 to 4.6 %); the mask-aware interval spans zero.
- `exact_aoa_uniform/`: `--aoa-noise-std 0 --aoa-quant-step 1e-6`. h = 0 error 1.99 to 3.33 m; history gain -0.71 to -1.11 m (all intervals clear zero).

These replace `followup_2026_10/neural_uniform_nlos`, `neural_corr_rho0.9` and `neural_exact_aoa` in Section VI and in Figure `fig_aoa_error_model` (panel b neural points, via `figure_scripts/make_figures_followup.py`). - `channels_mixed/`: mixed propagation (`sim_data_300users_mixed_2026-09-18_20-25-01`), conditions snap, rss_hist, full. Multi-antenna gain over snap: rss_hist 0.26 to 0.36 m (all intervals clear zero), full 2.73 to 3.20 m.

## classical_baseline_2026_12 — non-learned geometric and Kalman baselines (2026-12-03)

Source: `results/notebook_experiments/multi_user_poc/classical_baseline_ta39.04_*` (local, gitignored). Script `experiments_ablation/classical_baseline.py --ta-step 39.04`, 20 seeds, h = 5, the same unseen-user splits and windows as `history_mechanism_followup.py`; multi-antenna devices only (single-antenna devices report no angle).

- `geo_snap`: azimuth plus range from the elevation, r = (z_BS - h_UE) / tan(el), current report.
- `geo_mean`: the same from the window (circular mean of azimuth, mean of tan(el)).
- `ekf`: constant-velocity extended Kalman filter on azimuth and elevation; process noise tuned on 40 training users per seed.
- `*_ta`: timing advance (39.04 m steps) replaces the elevation as range source (classical E-CID), or is added to the EKF.

Uniform NLOS, multi-antenna MAE (m): geo_snap 33.37, geo_mean 24.70, ekf 28.20; with TA 12.05, 12.20, 14.05. The mixed-propagation file is identical, as it must be: these estimators use only the geometric angle with seeded noise and the TA, and both datasets share users, trajectories and noise seeds. For comparison, XGBoost (leakage_checks_2026_12/ta39_*): h=0 18.7 m, h=5 15.6 m; with TA 10.1 m and 9.5 m.

### valstop_2026_12 additions (2026-12-04)

- `rho0.5_uniform/`, `rho0.99_uniform/`: as `rho0.9_uniform/` with lag-1 correlation 0.5 and 0.99 (`--aoa-noise-corr`), conditions snap and full. Multi-antenna full-history gain, h = 0 error about 19.4 to 20.1 m: rho 0.5 GRU 2.11 ± 0.64, 1D-CNN 1.49 ± 0.27, attention 1.61 ± 0.30, mask-aware 1.55 ± 0.52 m (7.6 to 10.6 %); rho 0.99 GRU 1.01 ± 0.77, 1D-CNN 0.67 ± 0.43, attention 0.37 ± 0.92, mask-aware 0.29 ± 0.73 m (1.5 to 5.0 %; the attention and mask-aware intervals span zero).
- `moreseeds_uniform/`, `moreseeds_mixed/`: `seed_repeats_all_models.py --val-frac 0.1 --seeds 3 11 17 23 29 --models gru cnn cnn_attn mask_aware_cnn`, five further splits for the four neural models (to be pooled with `valstop_2026_11`, ten splits in total). Not yet used in the report.

## ta_2026_12 — synthetic timing advance (2026-12-04)

Source: `results/notebook_experiments/multi_user_poc/history_mechanism_followup_*` and `seed_repeats_all_models_*_valstop_ta39` of 2026-12-03 (local, gitignored). TA is the centre of the true 2D range's bin; NR at 30 kHz SCS gives 39.04 m steps. Two protocols:

1. `history_mechanism_followup.py` (XGBoost, RF, 20 seeds): TA for the current report only, so the gain measures the history of the channel alone. Conditions snap_ta / full_ta (main input) and snap_ta_clean / full_ta_clean (strict input: no delta_t, no first differences, no carrying height).
2. `seed_repeats_all_models.py --ta-step 39.04 --val-frac 0.1` (all models, five seeds 42, 1, 7, 13, 99, h = 0 and 5): TA is one more per-report channel, so the window also carries the TA of the previous reports.

Files:
- `ta9.76_{uniform,mixed}/`, `ta78.08_{uniform,mixed}/`: protocol 1, h = 5, `--ta-step 9.76` / `78.08`.
- `ta39_h10_{uniform,mixed}/`, `ta39_h20_{uniform,mixed}/`: protocol 1, `--history 10` / `20`, 39.04 m (h = 5 is `leakage_checks_2026_12/ta39_*`).
- `ta39_rho0.9_uniform/`: protocol 1, h = 5, angle error with lag-1 correlation 0.9.
- `neural_ta39_{uniform,mixed}/`: protocol 2.

Protocol 1, XGBoost, multi-antenna, seed-paired gain full_ta − snap_ta (strict input in brackets), 95 % t interval over 20 splits:

| TA step | h | Uniform h = 0 | Uniform gain | Mixed h = 0 | Mixed gain |
|---|---|---|---|---|---|
| none | 5 | 18.74 | 3.15 ± 0.12 | 17.48 | 2.75 ± 0.15 |
| 9.76 m | 5 | 5.57 | 0.27 ± 0.06 (1.16 ± 0.04) | 5.51 | 0.29 ± 0.05 (1.07 ± 0.04) |
| 39.04 m | 5 | 10.11 | 0.60 ± 0.04 (1.34 ± 0.04) | 9.91 | 0.61 ± 0.04 (1.23 ± 0.03) |
| 39.04 m | 10 | 10.13 | 0.69 ± 0.03 (1.37 ± 0.05) | 9.90 | 0.64 ± 0.05 (1.34 ± 0.02) |
| 39.04 m | 20 | 10.13 | 0.75 ± 0.07 (1.47 ± 0.03) | 9.92 | 0.72 ± 0.04 (1.38 ± 0.03) |
| 78.08 m | 5 | 13.53 | 1.12 ± 0.07 (1.81 ± 0.07) | 13.00 | 1.11 ± 0.04 (1.70 ± 0.05) |

Random Forest with TA in protocol 1 gains −0.03 to 0.07 m at 39.04 m and h = 5 and loses at 9.76 m and at 39.04 m with h = 10 or 20 (−0.4 to −1.6 m) with the main input, and gains −0.1 to 1.1 m with the strict input; at 78.08 m it gains 1.03 to 1.88 m. With rho = 0.9 and TA (uniform), XGBoost gains 0.11 ± 0.03 m (strict 0.21 ± 0.03).

Protocol 2, multi-antenna, h = 0 error and seed-paired gain h = 0 → h = 5 (five splits):

| Model | Uniform h = 0 | Uniform gain | Mixed h = 0 | Mixed gain |
|---|---|---|---|---|
| GRU | 11.01 | 1.96 ± 0.48 (17.8 %) | 10.59 | 1.89 ± 0.39 (17.8 %) |
| 1D-CNN | 11.80 | 2.53 ± 1.32 (21.4 %) | 11.27 | 2.50 ± 0.63 (22.2 %) |
| 1D-CNN + attention | 11.82 | 2.41 ± 0.52 (20.4 %) | 11.85 | 2.88 ± 0.48 (24.3 %) |
| k-NN | 14.75 | 0.69 ± 0.43 (4.7 %) | 13.06 | 0.61 ± 0.44 (4.7 %) |
| XGBoost | 10.30 | 1.65 ± 0.06 (16.0 %) | 10.09 | 1.61 ± 0.12 (15.9 %) |
| Random Forest | 10.30 | 1.68 ± 0.20 (16.3 %) | 9.96 | 1.61 ± 0.13 (16.1 %) |

Single-antenna intervals span zero except mixed XGBoost 1.61 ± 0.27 and RF 1.98 ± 0.54 m. The difference between the protocols (XGBoost 0.6 against 1.65 m) is the TA history: protocol 2 sees when the range crosses a TA bin.

### ta_2026_12 additions: TA with a measurement error (2026-12-04)

`ta39_err30x10_{uniform,mixed}/`: protocol 1, h = 5, 20 seeds, XGBoost and RF, conditions snap, full, snap_ta, full_ta, `--ta-step 39.04 --ta-nlos-excess 30 --ta-jitter 10` (source `history_mechanism_followup_ta39.04_taerr30x10j_*_2026-12-04_17-53-13` and `_18-16-34`). Before quantization the range gets an NLOS excess, exponential with mean 30 m (about 100 ns, the order of the UMi NLOS delay spread), on NLOS reports only (every report under uniform NLOS, the real LOS flag under mixed), and Gaussian jitter with sigma 10 m on every report, both independent per report and applied to training and test users. Multi-antenna, channel-history gain full_ta - snap_ta, 95 % t interval:

| Model | Uniform h = 0 (error-free TA) | Uniform gain (error-free) | Mixed h = 0 (error-free) | Mixed gain (error-free) |
|---|---|---|---|---|
| XGBoost | 15.08 (10.11) | 1.77 ± 0.10, 11.8 % (0.60) | 11.79 (9.91) | 0.93 ± 0.03, 7.9 % (0.61) |
| RF | 15.27 (10.21) | 1.28 ± 0.07, 8.4 % (−0.03) | 11.73 (9.87) | 0.38 ± 0.06, 3.3 % (0.07) |

All 20 splits positive. The snap and full conditions reproduce the leakage_checks values (18.74 / 15.59 and 17.48 / 14.74). With a TA error the channel history gains more than with the error-free TA, so the error-free TA was the favourable case for the single report.

`neural_ta39_err30x10_{uniform,mixed}/`: protocol 2 with the same TA error, `seed_repeats_all_models.py --models gru cnn cnn_attn knn xgboost random_forest --val-frac 0.1 --ta-step 39.04 --ta-nlos-excess 30 --ta-jitter 10`, five seeds (source `seed_repeats_all_models_2026-12-04_17-53-13_valstop_ta39_taerr30x10j` and `_19-00-01_…`). Multi-antenna h = 0 error and gain h = 0 → h = 5, 95 % t interval (error-free protocol 2 gain in brackets):

| Model | Uniform h = 0 | Uniform gain | Mixed h = 0 | Mixed gain |
|---|---|---|---|---|
| GRU | 16.06 | 5.37 ± 0.59, 33.4 % (17.8 %) | 12.55 | 3.80 ± 0.55, 30.3 % (17.8 %) |
| 1D-CNN | 16.23 | 4.88 ± 0.46, 30.0 % (21.4 %) | 13.19 | 3.90 ± 0.46, 29.5 % (22.2 %) |
| 1D-CNN + attention | 16.38 | 5.11 ± 0.66, 31.2 % (20.4 %) | 13.70 | 4.34 ± 0.29, 31.7 % (24.3 %) |
| k-NN | 19.58 | 3.44 ± 0.38, 17.6 % (4.7 %) | 15.05 | 1.95 ± 0.47, 12.9 % (4.7 %) |
| XGBoost | 15.20 | 4.64 ± 0.62, 30.5 % (16.0 %) | 11.90 | 3.09 ± 0.12, 25.9 % (15.9 %) |
| Random Forest | 15.36 | 4.38 ± 0.29, 28.5 % (16.3 %) | 11.86 | 2.92 ± 0.13, 24.6 % (16.1 %) |

Single-antenna gains (h = 0 error 25.7 to 41.8 m): intervals clear of zero for XGBoost 3.03 ± 1.85 / 3.46 ± 1.10, RF 2.58 ± 0.54 / 3.37 ± 0.44, attention 2.91 ± 1.65 / 2.00 ± 1.86 and, under mixed propagation, 1D-CNN 3.08 ± 1.73 m; the rest span zero. The TA error is independent per report, so history averages it as it averages an independent angle error; this is the optimistic case for history.

## estimated_aoa_2026_12 — channel-estimated uplink angle (2026-12-04)

Source: `results/notebook_experiments/multi_user_poc/history_mechanism_followup_aoaest_*` of 2026-12-03 (local, gitignored); estimates in `<dataset>/aoa_est_8x4/` and `aoa_est_8x4_c2/`. `src/matlab/runners/run_bs_aoa_from_dataset.m` replaces the angle of the existing macro-cell datasets (RSS, SINR, trajectories and devices unchanged): every user's walk is cut into chunks of 5 snapshots (20 m; `_c2`: 2 snapshots, 8 m), each a short QuaDRiGa track toward a BS carrying one 8x4 `3gpp-3d` panel at boresight −135° (the grid lies within ±45°); 300 chunks per layout share its spatially consistent maps. `estimate_bs_aoa.m`: complex Gaussian noise for a 23 dBm UE and a 5 dB BS noise figure over the full bandwidth, strongest panel, Bartlett beam scan on 32 subcarriers (4° grid, refined to 0.5°). `aoa_error_stats.json` holds the error statistics: azimuth absolute error median / p90 uniform NLOS 17.8° / 47.7°, mixed 1.5° / 40.6°; elevation median 2.1° / 0.2°; uplink SNR median 15.5 / 31.4 dB; azimuth error correlation at lag 1 / lag 4 (16 m) uniform 0.49 / 0.43 (c2: 0.50 / 0.45), mixed 0.44 / 0.30.

`history_mechanism_followup.py --aoa-source est_multi` (angle for multi-antenna devices only, as in the report) or `est_all` (all devices), 20 seeds, h = 5, no AoA noise model. Multi-antenna, h = 0 error and gain over snap:

| Run | Model | h = 0 | rss_hist | angle_hist | full |
|---|---|---|---|---|---|
| est_multi uniform | XGBoost | 33.47 | 0.24 ± 0.14 | 0.11 ± 0.14 | 0.21 ± 0.15 |
| est_multi uniform | RF | 33.32 | 0.29 ± 0.15 | −0.17 ± 0.16 | 0.41 ± 0.13 |
| est_multi_c2 uniform | XGBoost | 33.51 | 0.24 ± 0.16 | −0.03 ± 0.15 | 0.32 ± 0.17 |
| est_multi_c2 uniform | RF | 33.39 | 0.33 ± 0.16 | −0.30 ± 0.16 | 0.44 ± 0.14 |
| est_multi_c2 mixed | XGBoost | 9.82 | 0.20 ± 0.07 | 1.46 ± 0.08 | 1.46 ± 0.07 |
| est_multi_c2 mixed | RF | 7.99 | −0.40 ± 0.06 | 1.45 ± 0.11 | 1.20 ± 0.09 |
| est_multi mixed | XGBoost | 10.43 | 0.33 ± 0.07 | 1.30 ± 0.08 | 1.35 ± 0.08 |
| est_multi mixed | RF | 8.72 | −0.21 ± 0.06 | 1.33 ± 0.10 | 1.12 ± 0.08 |
| est_all mixed | XGBoost | 9.91 | 0.31 ± 0.05 | 1.39 ± 0.08 | 1.45 ± 0.07 |
| est_all mixed | RF | 8.53 | −0.08 ± 0.06 | 1.32 ± 0.09 | 1.21 ± 0.08 |

`est_all` uniform and `est_all_c2` uniform match `est_multi` within 0.1 m. With `est_all` under mixed propagation, single-antenna devices go from 30.6 m (no angle) to 11.3 m (XGBoost) and gain 1.78 ± 0.21 m from history. For comparison, the noise-model angle (4° independent + 5° codebook) gives h = 0 18.74 m (uniform) and 17.48 m (mixed), with full-history gains of 3.15 and 2.75 m.

### estimated_aoa_2026_12 additions: dense angle samples (2026-12-06)

`dense_d5/`: K = 5 estimated-angle samples per report (`run_bs_aoa_from_dataset.m` with `AOA_DENSE = 5`, `AOA_CHUNKS_PER_LAYOUT = 60`; estimates in `<dataset>/aoa_est_8x4_d5/`; mixed on 2026-12-05 17:55-18:47, uniform 21:41-00:50). The 4 extra samples lie evenly on the 4 m step from the previous report (0.8 m apart), the last at the report; all 25 positions of a 5-report chunk form one QuaDRiGa track, so the channel realization is new and the h = 0 errors differ slightly from `est_multi_*` (mixed XGBoost 10.60 against 10.43). RSS and SINR are not densified. `history_mechanism_followup.py --aoa-source est_multi --aoa-est-subdir aoa_est_8x4_d5`, 20 seeds, h = 5:

- `--aoa-est-dense last` (`*_last`): the sample at the report, as with one sample per report;
- `--aoa-est-dense mean` (`*_mean`): the circular mean of the 5 samples on the step into the report;
- `--aoa-est-dense raw` (`*_raw`): conditions `snap_raw` / `full_raw` add sin/cos azimuth and elevation of the 4 earlier samples of the current report (12 features) or of every report in the window (72); its `snap` / `full` equal the `last` run's to 1e-3 m.

`history_mechanism_deep.py --models gru --val-frac 0.1 --aoa-source est_multi --aoa-est-subdir aoa_est_8x4_d5 --dense-seq` (`*_gru_5seeds`, seeds 42 1 7 13 99): `snap` / `full` are the per-report window (6 steps); `snap_dense` keeps the 5 angle samples of the current report, `full_dense` is the dense window of 30 steps (angle channels per sample, the other channels repeated per report). Source folders `results/notebook_experiments/multi_user_poc/history_mechanism_followup_aoaest_multi_d5_[densemean_|denseraw_]<dataset>_*` and `history_mechanism_deep_aoaest_multi_d5_denseseq_valstop_<dataset>_gru_*` (mixed 2026-12-05_23-19-56, uniform 2026-12-06_00-53-27). The process exits with code 127 after saving; `main()` returns 0 and the code is 127 also without `--dense-seq`, so it comes from interpreter shutdown.

Multi-antenna, error (m) and change against the single-sample h = 0 error (m, negative = lower), seed-paired Student-t 95 %, splits better:

| Run | Model | h = 0 | mean of 5 | 5 raw | h = 5 | h = 5, mean of 5 | h = 5 + 5 raw |
|---|---|---|---|---|---|---|---|
| mixed | XGBoost | 10.60 | −0.43 ± 0.10 (18/20) | −1.65 ± 0.08 (20/20) | −1.38 ± 0.10 | −1.24 ± 0.12 | −2.00 ± 0.12 |
| mixed | RF | 8.86 | −0.09 ± 0.08 (12/20) | −1.97 ± 0.08 (20/20) | −1.11 ± 0.08 | −0.79 ± 0.10 | −1.84 ± 0.10 |
| mixed | GRU (20) | 9.06 | – | −1.62 ± 0.19 (20/20) | −1.60 ± 0.21 (20/20) | – | −2.26 ± 0.25 (20/20) |
| uniform | XGBoost | 33.48 | +0.03 ± 0.10 | +0.02 ± 0.10 | −0.19 ± 0.16 | −0.18 ± 0.20 | −0.20 ± 0.17 |
| uniform | RF | 33.39 | −0.02 ± 0.02 | −0.12 ± 0.04 (19/20) | −0.42 ± 0.14 | −0.42 ± 0.14 | −0.46 ± 0.13 |
| uniform | GRU (5) | 33.89 | – | +0.22 ± 0.20 | +0.06 ± 0.15 | – | +0.10 ± 0.35 |

Mixed GRU: 20 seeds = `mixed_gru_5seeds` (42 1 7 13 99, 2026-12-05_23-19-56; on these alone h = 0 9.36, `full_dense` −2.64 ± 0.92) + `mixed_gru_seeds15` (the other 15 tree seeds, `--seeds 3 11 ... 71`, 2026-12-06_09-12-30). Over the 20 seeds `full_dense` (6.80 m) is 0.23 ± 0.13 m below RF `full_raw` (17/20) and 0.10 ± 0.13 m below RF `snap_raw` (15/20), and 1.81 ± 0.15 m below XGBoost `full_raw`. Uniform GRU: five seeds only. `aoa_dense_error.json` (`src/python/experiments_ablation/aoa_dense_error.py`, multi-antenna users, pooled): single-sample azimuth error median / p90 mixed 1.5° / 41.4°, uniform 17.1° / 46.2°; error correlation between samples 1 / 2 / 3 / 4 apart (0.8-3.2 m) mixed 0.70 / 0.63 / 0.59 / 0.58, uniform 0.60 / 0.59 / 0.59 / 0.59; true azimuth change over a step median 1.42°, error of the measured change (last minus first sample) median 0.44° (p90 35.0°) mixed, 8.89° (p90 49.7°) uniform.

### estimated_aoa_2026_12 additions (2026-12-05)

- `est_multi_c2_mixed/`: mixed propagation with 2-snapshot (8 m) chunks (`run_bs_aoa_from_dataset.m` with `AOA_CHUNK = 2`, users 1-250 on 2026-12-05 01:04-10:07 and 251-300 rerun 10:27-11:09 after a license error; `history_mechanism_followup.py --aoa-source est_multi --aoa-est-subdir aoa_est_8x4_c2`, 20 seeds). Rows in the table above. Full-history gain by window type (XGBoost / RF): pure LOS 0.99 ± 0.08 (15.7 %) / 0.61 ± 0.12 (13.4 %), crossing 2.97 ± 0.18 (22.1 %) / 2.83 ± 0.13 (24.5 %), pure NLOS 2.17 ± 0.21 (9.7 %) / 2.31 ± 0.19 (11.4 %). With 5-snapshot chunks the gains were 1.35 / 1.12 m, so shorter chunks raise the gain by about 0.1 m.
- `aoa_error_by_los.json` (`src/python/experiments_ablation/aoa_est_error_by_los.py`, 5-snapshot chunks): azimuth error by real LOS state, lag correlations pooled over users. Mixed LOS: median 1.2°, p90 28.7°, lag-1 / lag-4 0.31 / 0.19; mixed NLOS: 27.6°, 52.3°, 0.42 / 0.29; uniform NLOS: 17.8°, 47.7°, 0.60 / 0.57 (the per-user mean in `aoa_error_stats.json` gives 0.49 / 0.43; the pooled value includes per-user bias).

### estimated_aoa_2026_12 additions (2026-12-04)

`est_multi_ta39_{uniform,mixed}`: `history_mechanism_followup.py --aoa-source est_multi --ta-step 39.04`, 20 seeds, h = 5 (source `history_mechanism_followup_aoaest_multi_*_2026-12-04_01-15-16` and `_01-45-54`). TA on the current report only (protocol 1), so the gain is channel history alone. Multi-antenna, seed-paired Student-t 95 %:

| Run | Model | h = 0, no TA | gain, no TA | h = 0, TA | gain, TA (splits > 0) | gain, TA, clean |
|---|---|---|---|---|---|---|
| uniform | XGBoost | 33.47 | 0.21 ± 0.15 | 26.08 | 0.03 ± 0.14 (12/20) | 0.16 ± 0.10 |
| uniform | RF | 33.32 | 0.41 ± 0.13 | 25.78 | −1.02 ± 0.16 (0/20) | −0.10 ± 0.14 |
| mixed | XGBoost | 10.43 | 1.35 ± 0.08 | 8.22 | 0.61 ± 0.05 (20/20) | 0.62 ± 0.07 |
| mixed | RF | 8.72 | 1.12 ± 0.08 | 6.70 | 0.28 ± 0.08 (20/20) | 0.68 ± 0.06 |

`neural_est_multi[_ta39]_{uniform,mixed}`: `seed_repeats_all_models.py --aoa-source est_multi [--ta-step 39.04] --val-frac 0.1`, five seeds, h = 0 against h = 5 (protocol 2: TA, when present, is a per-report channel in the window). Source `seed_repeats_all_models_2026-12-04_{01-13-50,02-15-17}_valstop_aoaest_multi` and `_{03-11-29,03-33-16}_valstop_aoaest_multi_ta39`. Multi-antenna h = 0 error (m) and gain (m, % of h = 0); the log prints the all-device gain instead:

| Model | uniform h = 0 | uniform gain | mixed h = 0 | mixed gain | uniform+TA h = 0 | uniform+TA gain | mixed+TA h = 0 | mixed+TA gain |
|---|---|---|---|---|---|---|---|---|
| GRU | 33.70 | −0.39 ± 0.67 | 9.35 | 2.07 ± 0.46 (22 %) | 25.79 | −0.13 ± 1.16 | 7.25 | 1.26 ± 0.21 (17 %) |
| CNN | 33.44 | −0.45 ± 1.26 | 10.70 | 2.68 ± 0.54 (25 %) | 26.38 | 0.26 ± 1.12 | 8.80 | 1.78 ± 0.57 (20 %) |
| Attention | 33.40 | −0.48 ± 1.43 | 11.42 | 3.45 ± 0.49 (30 %) | 26.28 | 0.70 ± 0.69 | 9.58 | 2.75 ± 0.37 (29 %) |
| k-NN | 40.14 | 1.20 ± 0.48 | 14.29 | −0.80 ± 0.18 | 31.24 | 0.04 ± 0.95 | 11.72 | −1.11 ± 0.42 |
| XGBoost | 33.39 | 0.22 ± 0.31 | 10.14 | 1.23 ± 0.17 (12 %) | 26.22 | 0.90 ± 0.14 (3 %) | 8.07 | 0.72 ± 0.14 (9 %) |
| RF | 33.16 | 0.29 ± 0.56 | 8.59 | 1.04 ± 0.15 (12 %) | 25.76 | 0.74 ± 0.36 (3 %) | 6.58 | 0.65 ± 0.14 (10 %) |

### valstop_2026_12 additions: history depth (2026-12-04)

`depths_{uniform,mixed}`: `seed_repeats_all_models.py --models gru cnn --depths 0 5 10 20 --val-frac 0.1`, five seeds, noise-model angle (source `seed_repeats_all_models_2026-12-03_22-55-32_valstop_depths` and `_23-59-17_valstop_depths`). Replaces the fixed-epoch depth curves of Appendix C. Multi-antenna gain over h = 0 (m):

| Run | Model | h = 0 | h = 5 | h = 10 | h = 20 |
|---|---|---|---|---|---|
| uniform | GRU | 19.63 | 3.62 ± 0.94 | 4.05 ± 1.38 | 4.38 ± 1.29 |
| uniform | CNN | 19.60 | 3.77 ± 1.19 | 3.43 ± 1.06 | 1.97 ± 0.88 |
| mixed | GRU | 18.36 | 3.76 ± 1.12 | 4.23 ± 1.37 | 4.20 ± 0.93 |
| mixed | CNN | 18.51 | 3.66 ± 0.91 | 3.85 ± 0.97 | 2.52 ± 0.53 |

### valstop_2026_12 additions: Appendix C depth curves (2026-12-15)

Review item 1.14.12 (rerun the Appendix C depth curves that stopped on test users). `seed_repeats_all_models.py --data-dir results/grid_localization/grid_25x25/sim_data_300users_2026-07-25_11-46-11 --depths 0 1 3 5 10 --seeds 42 1 7 13 99 --val-frac 0.1`, uniform NLOS, noise-model angle:

- `appc_depth_neural_uniform/`: `--models gru cnn cnn_attn mask_aware_cnn` (source `seed_repeats_all_models_2026-12-15_02-06-10_appC_depth_valstop_uniform`, 5147 s on CUDA).
- `appc_depth_trees_uniform/`: `--models knn random_forest xgboost` (source `seed_repeats_all_models_2026-12-15_03-34-20_appC_depth_trees_uniform`).

Read by `Transition_History/figure_scripts/history_by_group.py` of the revision (figure `fig_history_by_group`); it replaces the single-split figure built from `ablations_2026_09/history_sweep_all_models_summary.json` (seed 42, neural models stopped on test MAE). Multi-antenna gain over h = 0 (m), seed-paired mean ± 95 % Student-t half-width:

| Model | h = 0 | h = 1 | h = 3 | h = 5 | h = 10 |
|---|---|---|---|---|---|
| k-NN | 23.38 | 2.33 ± 0.26 | 3.66 ± 0.35 | 3.77 ± 0.47 | 2.73 ± 0.65 |
| Random Forest | 18.79 | 1.33 ± 0.10 | 2.41 ± 0.16 | 2.75 ± 0.18 | 2.81 ± 0.21 |
| XGBoost | 18.83 | 1.29 ± 0.20 | 2.63 ± 0.44 | 3.18 ± 0.53 | 3.56 ± 0.69 |
| GRU | 19.63 | 1.63 ± 0.47 | 3.03 ± 0.76 | 3.62 ± 0.94 | 4.05 ± 1.38 |
| 1D-CNN | 19.63 | 1.79 ± 0.57 | 3.17 ± 1.05 | 3.80 ± 1.18 | 3.34 ± 1.22 |
| Mask-aware 1D-CNN | 19.35 | 1.83 ± 0.41 | 2.91 ± 0.78 | 3.49 ± 1.23 | 3.36 ± 1.40 |
| 1D-CNN + attention | 19.76 | 1.70 ± 0.27 | 3.56 ± 0.80 | 3.89 ± 0.92 | 4.52 ± 1.27 |

The GRU values equal those of `depths_uniform` above (same seeds, deterministic); the 1D-CNN differs by up to 0.09 m. On seed 42 alone, the validation-stopped multi-antenna neural gains are within 0.9 m of the old test-stopped curves (single-antenna within 2.2 m). Single-antenna gains have intervals up to ±4.4 m (k-NN) and ±10.5 m (neural); only the mask-aware 1D-CNN at h = 1 (+0.42 ± 0.21 m) is clear of zero.

## confidence_radius_2026_12 — per-report confidence radius (R90) at h = 0 and h = 5 (2026-12-06)

`src/python/experiments_ablation/confidence_radius.py --model {xgboost,random_forest,gru} --seeds 42 1 7 13 99 --folds 3 --quantile 0.9`, macro cell, angle model (geometric + 4° noise + 5° codebook), h = 5. Files `{xgboost,random_forest,gru}_{uniform,mixed}.json`. Sources: `results/notebook_experiments/multi_user_poc/confidence_radius_q0.9_[random_forest_|gru_]<dataset>_<ts>` with ts 2026-12-06_14-57-23 (XGBoost), 15-50-11 (Random Forest), 16-23-53 (GRU; the 15-50-11 and 16-10-37 GRU folders are a failed run and a smoke test).

Method. The position model is trained on all training users with the report's settings, so its test errors are those of the report (XGBoost uniform multi h = 0 / h = 5: 18.89 / 15.65 m on these five splits, against 18.74 / 15.59 over 20). For the GRU, h = 0 is the h = 5 network given the current report in every slot (`history_mechanism_deep.conditioned(..., 'snap')`). Out-of-fold errors of the training users come from three folds split by user. Fixed radius: per device group, the conformal 90 % quantile of the out-of-fold errors. Adaptive radius: XGBoost `reg:quantileerror` (alpha 0.9, 100 trees, depth 4) of the out-of-fold error on the same features, scaled per group so that 90 % of the out-of-fold errors fall inside. Narrowing is seed-paired (h = 0 minus h = 5 mean radius), Student-t 95 %.

Multi-antenna, fixed radius (m), coverage on test users (%), five splits:

| Run | Model | MAE h0 / h5 | R90 h0 / h5 | coverage h0 / h5 (min split) | narrowing (splits > 0) | adaptive R90 h5, coverage | adaptive Spearman h0 / h5 |
|---|---|---|---|---|---|---|---|
| uniform | XGBoost | 18.89 / 15.65 | 36.06 / 30.12 | 90.5 / 90.6 (87.3) | 5.94 ± 0.37, 16.5 % (5/5) | 30.28, 91.1 | 0.12 / 0.17 |
| uniform | RF | 18.83 / 16.04 | 36.23 / 31.34 | 90.3 / 90.8 (87.5) | 4.89 ± 0.44, 13.5 % (5/5) | 31.74, 91.6 | 0.14 / 0.15 |
| uniform | GRU | 19.41 / 16.02 | 38.01 / 31.76 | 90.9 / 91.0 (90.1) | 6.25 ± 1.34, 16.4 % (5/5) | 31.96, 91.6 | 0.10 / 0.18 |
| mixed | XGBoost | 17.75 / 14.88 | 33.31 / 28.06 | 89.8 / 90.2 (88.4) | 5.25 ± 0.40, 15.8 % (5/5) | 27.82, 90.5 | 0.22 / 0.23 |
| mixed | RF | 17.26 / 14.89 | 33.06 / 28.59 | 90.3 / 90.6 (88.9) | 4.48 ± 0.37, 13.5 % (5/5) | 28.26, 90.7 | 0.20 / 0.21 |
| mixed | GRU | 17.88 / 14.71 | 34.73 / 28.90 | 90.5 / 90.7 (88.4) | 5.83 ± 0.72, 16.8 % (5/5) | 28.59, 90.8 | 0.20 / 0.21 |

Single-antenna, fixed radius: uniform XGBoost 56.66 / 56.96, −0.31 ± 2.00 (2/5), coverage 87.9 / 87.6; RF 55.99 / 56.91, −0.92 ± 2.46 (2/5), 84.7 / 86.6; GRU 58.55 / 60.36, −1.81 ± 1.72 (0/5), 85.3 / 84.3; mixed XGBoost 52.47 / 50.75, +1.72 ± 0.75 (5/5), 89.0 / 89.4; RF 52.16 / 52.54, −0.38 ± 1.21 (2/5), 88.4 / 91.4; GRU 55.36 / 55.16, +0.21 ± 2.79 (3/5), 86.4 / 85.6. Single splits reach 65 % coverage (GRU), since each split has few single-antenna test users.

Derived for the text: circle area at h = 5 is 25-31 % smaller (1 − (R_h5 / R_h0)², from the mean radii); relative mean-error reduction 13.7-17.7 % (from the mean MAEs); adaptive h = 5 mean radius within 0.40 m of the fixed one.

---

## `noise_floor_2026_12/` — macro-cell noise-floor check (read-through item 18)

The macro-cell runner (`run_multi_user_300_25x25.m`) used a fixed noise power of −104 dBm, the thermal noise of
10 MHz, while the band is 100 MHz. This check recomputes the stored SINR with −87 dBm (−174 + 80 dB + 7 dB noise
figure) from the stored RSS and SINR (I + N = P_sig / SINR, I = I + N − N_old) and reruns the tree ensembles.
Script: `src/python/experiments_ablation/noise_floor_check.py`. Twenty user splits, h = 0 and h = 5, seed-paired
differences with 95 % Student-t half-widths.

| File | Backs |
| :--- | :--- |
| `uniform/NOISE_FLOOR_REPORT.md`, `uniform/noise_floor_check_summary.json` | Uniform-NLOS realization (`sim_data_300users_2026-07-25_11-46-11`) |
| `mixed/NOISE_FLOOR_REPORT.md`, `mixed/noise_floor_check_summary.json` | Mixed realization (`sim_data_300users_mixed_2026-09-18_20-25-01`) |

Result: median SINR drop 0.08 dB (uniform) and 0.00 dB (mixed). Every change in the h = 0 error and in the
history gain is at most 0.10 m and inside its interval, for XGBoost and Random Forest, multi- and single-antenna
devices. The no-interferer SNR (Table XIX) uses the same −104 dBm as a constant offset and is unaffected.

## `report_quantization_2026_12/` — macro-cell check with NR report quantization (review item 1.9.8)

Script `experiments_ablation/report_quantization_check.py` (commits `5727627`, `2380edd`). RSS is rounded to 1 dB and
SINR to 0.5 dB, the TS 38.133 report steps (v19.6.0: SS-RSRP clause 10.1.6, SS-SINR clause 10.1.16.1); with `--clip`
the rounded values are also limited to the L3 reporting ranges, −156 to −31 dBm and −23 to 40 dB, so that a value
outside a range reports its edge. The derived channels are rebuilt from the quantized values. XGBoost and Random
Forest, h = 0 and h = 5, 20 unseen-user splits (`SEEDS_20`), seed-paired against the unquantized input on the same
splits. Commands (from the repository root, `S=experiments/09_grid_localization/src/python/experiments_ablation/report_quantization_check.py`):

```
.venv/Scripts/python $S --data-dir results/grid_localization/grid_25x25/sim_data_300users_2026-07-25_11-46-11 --tag uniform
.venv/Scripts/python $S --data-dir results/grid_localization/grid_25x25/sim_data_300users_mixed_2026-09-18_20-25-01 --tag mixed
.venv/Scripts/python $S --data-dir results/grid_localization/grid_25x25/sim_data_300users_2026-07-25_11-46-11 --clip --tag uniform_clip
.venv/Scripts/python $S --data-dir results/grid_localization/grid_25x25/sim_data_300users_mixed_2026-09-18_20-25-01 --clip --tag mixed_clip
```

| Folder | Source (`results/notebook_experiments/multi_user_poc/`) |
|---|---|
| `uniform/` | `report_quantization_check_2026-12-15_00-14-17_uniform` |
| `mixed/` | `report_quantization_check_2026-12-15_01-40-21_mixed` |
| `uniform_clip/` | `report_quantization_check_2026-12-15_09-34-41_uniform_clip` |
| `mixed_clip/` | `report_quantization_check_2026-12-15_09-50-06_mixed_clip` |

Each folder holds `REPORT_QUANTIZATION_REPORT.md` and `report_quantization_check_summary.json`. Share of macro-cell
values outside the reporting ranges (seed 42 load): SINR below −23 dB 8.0 % (uniform) and 4.3 % (mixed), above
40 dB 0.41 % and 0.05 %; RSS above −31 dBm 0.006 % and 0.08 %; none below −156 dBm.

Result: with rounding alone, every change in the h = 0 error and in the history gain is at most 0.28 m (XGBoost,
single-antenna, uniform; ± 0.54), and at most 0.04 m for multi-antenna devices. With rounding and range limits,
at most 0.20 m (same cell; ± 0.49), and at most 0.05 m for multi-antenna devices (XGBoost, uniform: h = 0
+0.05 ± 0.05, gain +0.05 ± 0.08).

## `table3_valsel_2026_12/` — Table III rows chosen by validation error (review item 1.10)

Scripts `experiments_ablation/grid_history_extended.py --val-select` and `experiments_ablation/regression25_sequence.py`
with tree models (commit `ac3cce1`). The validation block is the last 10 % of each user's training rows, the same
for every model and depth. Trees are refit on the training rows without that block and scored on it; the networks
already stop on it. Commands (from the repository root, `E=experiments/09_grid_localization/src/python/experiments_ablation`):

```
.venv/Scripts/python $E/regression25_sequence.py --data-dir results/grid_localization/grid_25x25/<set folder> \
    --out-dir results/table3_valsel_2026_12/r25_<set>_trees --models xgboost rf --history 0 3 7 15 --seeds 1 \
    --subsample 0.3 --n-jobs 6
.venv/Scripts/python $E/grid_history_extended.py --data-dir results/grid_localization/grid_15x15/<placement folder> \
    --out-dir results/table3_valsel_2026_12/grid_<placement>_mixed --models xgboost rf cnn gru \
    --depths 0 1 3 5 7 10 15 --cnn-seeds 3 --n-jobs 6 --val-select
```

| Folder | Data (`results/grid_localization/`) |
|---|---|
| `r25_umilos_trees/` | `grid_25x25/sim_data_ne_bs_2026-10-15_09-40-11` |
| `r25_nlos_trees/` | `grid_25x25/sim_data_ne_bs_2026-10-16_01-32-21` |
| `r25_mixed_trees/` | `grid_25x25/sim_data_ne_bs_2026-10-16_14-57-54` |
| `grid_centre_mixed/` | `grid_15x15/sim_data_multi_user_2026-10-13_11-23-48` |
| `grid_ne_mixed/` | `grid_15x15/sim_data_ne_bs_2026-10-13_11-23-43` |

Each folder holds the result CSV(s); the grid folders also hold `config.json`. Run logs stay local (`*.log` is
gitignored) next to the result folders in `results/table3_valsel_2026_12/`.

`select_by_validation.py` picks each Table III row by validation error: the h = 0 model with the lowest validation
error, and the (model, h > 0) pair with the lowest validation error, network errors averaged over seeds. It reports
the test error of the chosen pair (25×25 from `regression_25x25_2026_10/sequence_vs_trees`, grid trees from
`history_extended/`, grid networks from this folder). Output in `SELECTION.md`.

Result: in all 10 rows (3 sets × 2 inputs at 25×25, 2 placements × 2 inputs on the grid), validation picks the same
model and depth as the test error: Random Forest at h = 0 and the GRU at h = 15. The Table III values do not change.

## `table3_retune_2026_12/` — 25×25 tree models re-tuned at each history depth (review item 1.10)

Script `experiments_ablation/regression25_retune.py`: the macro-cell re-tune of Table XVIII (`xgb_per_h_retune.py`,
`rf_per_h_retune.py`) applied to the 25×25 runs, with the same search spaces and 20 Optuna TPE trials per
configuration. Each trial is fitted on the training rows minus the validation block (last 10 % of each user's
training rows) and scored on that block; the best parameters are refitted on all training rows and scored once on
the test rows. Random Forest is re-tuned at h = 0 and 3, XGBoost at h = 0, 3, 7 and 15; Random Forest at h = 7 and
15 was not re-tuned (one fit takes 3–6 min there, about 15 h for 20 trials over the three sets). Data as in
`table3_valsel_2026_12/` (UMi LOS `sim_data_ne_bs_2026-10-15_09-40-11`, NLOS `..._2026-10-16_01-32-21`, mixed
`..._2026-10-16_14-57-54`). Command per set and stage (from the repository root):

```
.venv/Scripts/python experiments/09_grid_localization/src/python/experiments_ablation/regression25_retune.py \
    --data-dir results/grid_localization/grid_25x25/<set folder> --out-dir results/table3_retune_2026_12/<set> \
    --models rf --history 0        # then --models xgboost --history 0 3 7 15, then --models rf --history 3
```

Each set folder holds `retune.csv` (validation and test error per configuration) and `best_params.json`.
`compare.py` picks every 25×25 Table III row by validation error with the h = 3 tuning and with the per-depth
tuning (networks unchanged); output in `COMPARE.md`.

Result: re-tuning chose deeper forests (maximum depth 22–28 against 15). Random Forest at h = 0 falls from 14.52 to
8.69 m in UMi LOS without AoA (median 1.68 m) and from 8.24 to 4.79 m with AoA; under NLOS and mixed propagation it
falls by 0.2–1.3 m. With per-depth tuning the history gain of the best model stays positive under NLOS
(+12.44 m without AoA, +7.46 m with) and mixed propagation (+6.63 m, +3.30 m), and becomes negative in UMi LOS
(−0.52 m without AoA, −1.16 m with; the best model with history is XGBoost at h = 3). The networks were not re-tuned.

## `data_checks_2026_12/` — step lengths, RSS changes and angle errors of the stored data (review items 1.9 and 1.14.6)

`checks_1_9.py` reads the stored simulation data (macro cell: `grid_25x25/sim_data_300users_2026-07-25_11-46-11`, uniform
NLOS, and `grid_25x25/sim_data_300users_mixed_2026-09-18_20-25-01`, mixed) and prints the grid cells closer than 10 m to
the center BS, the step lengths of the walks, the RSS change per step within and between regions, the RSS change by step
type, the azimuth range, and the error of the estimated angle by propagation state. Output in `checks_1_9_output.txt`.
