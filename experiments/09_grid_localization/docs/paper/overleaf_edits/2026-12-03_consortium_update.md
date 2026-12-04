# Overleaf update, 2026-12-03 (consortium version)

Overleaf source downloaded 2026-12-03 to `docs/_local/overleaf/article_3.12.26/`. It contained no new edits from Alon: the seven files that differed from the repository were exactly in their state at commit e4cd5f8. The second-round review fixes (commit 301d228) had never been uploaded; only `12_limitations.tex` had. The repository is therefore a superset of Overleaf, and every file listed below can be uploaded as it is.

## Files to upload

| File | Changes |
|---|---|
| `1_introduction.tex`, `5_results_consistent_gain.tex`, `8_results_no_gain.tex`, `13_conclusion.tex` | Second-round review fixes (301d228), not uploaded before |
| `4_experimental_setup.tex` | Second-round fixes; Section III-G: the Section VI neural results are no longer an exception to validation stopping (only the single-split depth curves of Appendix C still are) |
| `7_results_mechanism.tex` | Section VI neural numbers from the validation-stopping rerun (`results_of_record/valstop_2026_12`): angle history 3.0–3.5 m (was 3.0–3.4), RSS history at most 0.3 m and within split variation (was under 0.2), exact-angle h=0 error 1.6–3.3 m (was 1.6–3.2), neural share under correlated error 2–5 % (was 2–3 %) |
| `9_results_devices.tex` | Second-round fixes; Section VIII-D rewritten: a 400-tree XGBoost does gain from the differences (25.7 m against 31.0 m from a single report in Mixed 1), the GRU stays 1.4–2.3 m better with the differences alone; section intro softened |
| `11_discussion.tex` | Second-round fixes; differences sentence: the sequence model reads them best, a larger tree ensemble also uses them |
| `12_limitations.tex` | Random Forest added to the leakage sentence (3e1d171); timing-advance sentence (39 m steps: h=0 error 17–19 m to about 10 m, history then adds at most 0.6 m, or 1.1–1.3 m with the strict input); early-stopping paragraph: Section VI neural results rerun |
| `figures/fig_aoa_error_model.pdf` | Panel (b) neural points from the validation-stopping rerun |

## Not changed

The mixed-propagation neural rerun finished later the same morning and was added in the second upload (2026-12-03, below).

## Second upload, 2026-12-03 (late morning)

| File | Changes |
|---|---|
| `5_results_consistent_gain.tex` | New paragraph "A non-learned reference" in Section V-D: geometric angle-range estimator 33.4 m (single report), 24.7 m (window average), EKF 28.2 m; XGBoost 9 to 15 m better; with a 39 m timing advance 12.1 to 12.2 m against 10.1 and 9.5 m for XGBoost (`results_of_record/classical_baseline_2026_12`) |
| `7_results_mechanism.tex` | Mixed propagation, neural models with validation stopping: RSS history 0.3 to 0.4 m, full window 2.7 to 3.2 m (`results_of_record/valstop_2026_12/channels_mixed`) |
