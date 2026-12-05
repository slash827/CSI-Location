# Experiment 09: Task Tracker

Status as of 2026-12-04. The tracker for January to March 2026 (phases 1 to 6) is archived in `docs/archive/plans/TASKS_2026-01_to_2026-03.md`; the October controlled-grid plan is `docs/status/PLAN_AND_CHECKLIST.md`.

**Current goal:** the BIU version of the report "Using Channel History to Improve UE Localization Accuracy in Single-Base-Station 5G Networks" (`docs/paper/Transition_History/`), due 2026-12-07. Every number comes from `docs/results_of_record/` (see `MANIFEST.md`); every Overleaf change is logged in `docs/paper/overleaf_edits/`.

## Until 2026-12-07

- [x] Synthetic timing advance: protocol 1 (TA on the current report) and protocol 2 (TA as a per-report channel); 9.8 / 39 / 78 m steps; h = 10 and 20 (`results_of_record/ta_2026_12`). Report Section V-F.
- [x] Classical baseline: geometric estimator and constant-velocity EKF (`classical_baseline_2026_12`). Report Section V.
- [x] Channel-estimated uplink angle: 8x4 panel, Bartlett beam scan on the noisy uplink (`src/matlab/runners/run_bs_aoa_from_dataset.m`); trees, neural models, with and without TA, 20 m and 8 m chunks (`estimated_aoa_2026_12`). Report Sections IV-D and VIII-E.
- [x] Neural models with validation stopping: Section VI channel groups, correlated angle error (rho 0.5 / 0.9 / 0.99), exact angle, extra splits, depth sweep (`valstop_2026_12`). Report Section VII, Appendix C table `tab:supp-depth-valstop`.
- [x] Abstract, contributions, discussion and conclusion updated (commit `7b7dc09`).
- [x] Upload round 1 to Overleaf (10 files, list in `overleaf_edits/2026-12-04_biu_round1.md`), compile, check the PDF (2026-12-04: Overleaf source identical to the repository, snapshot `docs/_local/overleaf/article_4.12.26b`; 37 pages, no `??`, no `\pending`). The abstract is not compiled (`% \input{0_abstract}` in `main.tex`), so its new sentence is not in the PDF.
- [x] Gemini review round 3 answered: all eight new issues fixed; TA with a measurement error (protocols 1 and 2) and larger XGBoost on unseen classes run and written in; headline qualified (independent angle error). Change log `overleaf_edits/2026-12-04_biu_round2.md`; point-by-point status in the local review file `data/independent_reviewes/round_3.md`, section 4. Commits `1b6139d`, `416480b`, `20a0f5b`.
- [x] Upload round 2 to Overleaf (`docs/_local/uploads/upload_4.12.26b/`), compile; PDF sent to Gemini as review round 4.
- [x] Gemini review round 4 answered: matched neural reference, universality and TA wording, pure-NLOS window explanation (`aoa_est_error_by_los.py`), chunk scatterer fix, controlled-grid table `tab:cg-mae-aoa`; new runs: estimated angle with 8 m chunks under mixed propagation, larger XGBoost on unseen classes in Mixed 2. Change log `overleaf_edits/2026-12-05_biu_round3.md`; status in the local `data/independent_reviewes/round_4.md`, section 5. Commit `e125ae3`.
- [x] Upload round 3 to Overleaf (`docs/_local/uploads/upload_5.12.26/`, zip and PDF in the same folder). Check found two broken `\ref` (written as a carriage return followed by `ef`) in `5_results_consistent_gain.tex` and `C_supplementary.tex`; fixed in the repository.
- [ ] Upload the two corrected files (`docs/_local/uploads/upload_5.12.26b/`), compile, then send the PDF to Gemini with `data/independent_reviewes/round_5_prompt.md`.
- [ ] Author review: Section V-F wording (16 to 24 % with TA against 0.6 m from the channel history alone); placement of VIII-E; length of the new abstract sentence.
- [ ] 2026-12-05: figures, unused `figures/fig_blocked_by_width.pdf` (no longer referenced; archive it).
- [ ] 2026-12-06: full PDF check (numbers against `results_of_record`, no `??`, no `\pending`), independent review round 3, final upload.
- [ ] 2026-12-07: submit.

## Open, after the submission

- [ ] Decide whether the report criticises reference [16].
- [ ] Cosmetic LaTeX warnings: `hypcap=true ignored` for `\captionof` in Appendix C; underfull boxes in Table 1 (`4_experimental_setup.tex`).
- [ ] Matched device population for shared against separate environments.
- [ ] Larger XGBoost or temporal summary features for Section VIII-D.
- [ ] Measured AoA traces, to test the simulated angle estimate (conclusion follow-up).
- [ ] Variable step length or sampling rate, to separate the number of reports from the distance covered.
- [ ] A fully shared environment, including small-scale fading, and the same test on the controlled grid.
- [ ] External dataset with heterogeneous UE device classes (future work).
- [ ] Repository: archive the older studies (`experiments/07_*`, `experiments/08_*`, `ml_training/`) under an archive folder; refresh `docs/status/PLAN_AND_CHECKLIST.md` or archive it.

## Conventions

- Local-only material (Overleaf snapshots, upload staging, compiled PDFs, internal notes) lives in `docs/_local/`, which is gitignored. Each upload folder `docs/_local/uploads/upload_<d.m.yy>/` holds the changed files and, after compiling, the Overleaf source zip and PDF (`Transition_History.zip`, `Transition_History.pdf`); compare the zip with the repository before sending the PDF on. Each upload folder also gets a `CHANGES.md` that explains, section by section, what changed since the previous upload and why.
- Archive files instead of deleting them, unless they exceed 1 GB.
- Tests: `.venv/Scripts/python -m pytest experiments/09_grid_localization/src/python/tests/ -v` must pass before pipeline changes are committed.
