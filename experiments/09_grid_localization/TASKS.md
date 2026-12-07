# Experiment 09: Task Tracker

Status as of 2026-12-07. The tracker for January to March 2026 (phases 1 to 6) is archived in `docs/archive/plans/TASKS_2026-01_to_2026-03.md`; the October controlled-grid plan is `docs/status/PLAN_AND_CHECKLIST.md`.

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
- [x] Gemini reviews rounds 5 and 6 and two fresh-chat reviews answered; the last two say the report is ready (change logs `overleaf_edits/2026-12-05_biu_round4.md` to `round6.md`; uploads `upload_5.12.26b` to `upload_5.12.26e`). Larger XGBoost on unseen classes run in all three shared environments (Section VIII-D).
- [x] Dense angle samples (five per report): MATLAB `AOA_DENSE`, tree ensembles with the mean and with the raw samples (20 splits), GRU on the dense sequence (20 splits mixed, five uniform). New Section VII-F with Table VIII, one sentence each in IX and IX-A (`overleaf_edits/2026-12-06_dense_angle_samples.md`, records `estimated_aoa_2026_12/dense_d5`, commits `d52804e`, `f43f1f8`; upload `upload_6.12.26`, compiled and checked).
- [x] 2026-12-06: full number check (`docs/paper/number_check_2026-12-06.md`): all results tables recomputed from the records, every text number matched against its source comment; one correction in III-C (Δt range), upload `upload_6.12.26b`.
- [x] Uploads `upload_6.12.26b` (III-C fix) and `upload_6.12.26c` ("center" spelling, confidence-radius follow-up in X, auxiliary loss term in Appendix B) compiled; Overleaf source identical to the repository (19 files), PDF without `??`, broken `
ef` or `pending` (commit `d745388`).
- [x] Confidence radius (R90): `confidence_radius.py` with XGBoost, Random Forest and the GRU, five splits, uniform NLOS and mixed (`results_of_record/confidence_radius_2026_12`). Moved from future work to a new Section IV-G with Table `tab:confidence-radius`; contribution (i), Discussion, Limitations, Conclusion and abstract updated; four new references (`overleaf_edits/2026-12-06_confidence_radius.md`).
- [x] Upload `upload_6.12.26d` (6 `.tex` files and `reference.bib`), compiled 2026-12-06: Overleaf source identical to the repository (19 files); PDF 43 pages, IV-G with Table V on pages 18-19, four new references resolved, no `??`, `[?]`, broken `ef` or `pending`. Pushed through `b39c2b9`.
- [x] Second Gemini chat reviewed upload 6.12.26d (`data/independent_reviewes/new_round3.md`): all points answered in the text (III-G auxiliary output, VII-F GRU reference, VII roadmap, VII-F in contributions and conclusion, VII-D scope, IV-G scoping and calibration wording, US spelling); log `overleaf_edits/2026-12-06_gemini_new_round3.md`.
- [x] Upload `upload_6.12.26e` (6 `.tex` files), compiled 2026-12-07: Overleaf source identical to the repository (19 files); PDF 43 pages, all review fixes present, no `??`, `[?]`, broken `ef`, `pending` or UK spellings; superseded by `upload_7.12.26b`.
- [x] Proofreading pass, section by section, approved round by round (2026-12-07): wording, grammar and consistency fixes, 18 footnotes for telecom terms, an abbreviations page; no numbers changed (`overleaf_edits/2026-12-07_proofreading.md`).
- [x] Upload `upload_7.12.26` (15 files, including the new `abbreviations.tex` and `main.tex`), compiled 2026-12-07: Overleaf source identical to the repository (20 files; unused figure deleted there too); PDF 45 pages, abbreviations on page 4 and in the contents, footnotes in place, Tables I-XX unchanged, no `??`, `[?]`, broken `ef` or `pending`.
- [x] Second Gemini chat reviewed upload 7.12.26 (`new_round_4.md`): reference [14] TR 38.901, `API` capitals, dense-sample claim scoped (equal for the GRU), two-layer GRU and 30 samples in VII-F, Table VI kept in Section V; Table II caption already above (point rejected). Log `overleaf_edits/2026-12-07_gemini_new_round4.md`.
- [x] Upload `upload_7.12.26b` (4 `.tex` files and `reference.bib`), compiled 2026-12-07: Overleaf source identical to the repository (20 files); PDF 45 pages, Table VI ends Section V before the Section VI heading, references [14] and [19] fixed, scoped dense-sample wording present, no `??`, `[?]`, broken `ef` or `pending`; superseded by `upload_7.12.26c`.
- [x] Second Gemini chat, final verification of upload 7.12.26b (`new_round_5.md`, prompt and answer): no number or reference errors; three minor text fixes (Conclusion antecedent, controlled-grid range in III-B, history depth against report count in five places). Log `overleaf_edits/2026-12-07_gemini_new_round5.md`.
- [x] Upload `upload_7.12.26c` (5 `.tex` files), compiled 2026-12-07: Overleaf source identical to the repository (20 files); PDF 45 pages, Tables I-XX, all three fixes present, no `??`, `[?]`, broken `ef` or `pending`. This is the PDF to submit.
- [ ] Author review: Section IV-F wording (16 to 24 % with TA against 0.6 m from the channel history alone); placement of VII-E and VII-F; read VII-F once in the PDF.
- [x] Unused `figures/fig_blocked_by_width.pdf` (referenced by no `.tex` file) archived to `docs/archive/figures/report_unused_2026-12/` (2026-12-07); `make_figures_followup.py` still regenerates it. Deleted on Overleaf as well (2026-12-07).
- [ ] 2026-12-07: submit.

Confidence radius, open after the submission: single-antenna coverage below 90 % (more splits, or calibration per environment); a radius for the estimated angle and with TA, including whether a per-report radius helps there (LOS against NLOS).

Dense samples (VII-F), open: median of the five samples and a shuffle of their order within the step, to separate the rate-of-change explanation from outlier rejection.

## Open, after the submission

- [ ] Decide whether the report criticises reference [16].
- [ ] Cosmetic LaTeX warnings: `hypcap=true ignored` for `\captionof` in Appendix C; underfull boxes in Table 1 (`4_experimental_setup.tex`).
- [ ] Matched device population for shared against separate environments.
- [ ] Temporal summary features for the tree ensembles in Section VIII-D (the larger XGBoost is done).
- [ ] Dense angle samples: GRU under uniform NLOS has five splits only; a feature with only the within-step angle change, to test the explanation in VII-F; samples spaced in time rather than distance.
- [ ] `history_mechanism_deep.py` exits with code 127 after saving (also without `--dense-seq`; `main()` returns 0); find the cause at interpreter shutdown.
- [ ] Measured AoA traces, to test the simulated angle estimate (conclusion follow-up).
- [ ] Variable step length or sampling rate, to separate the number of reports from the distance covered.
- [ ] Hierarchical classifier on the 25x25 grid (conclusion follow-up): a block classifier (for instance 5x5 blocks of 5x5 cells) and a within-block classifier, with and without history, against regression on the same data and splits, scored by Euclidean error. Check the block-boundary errors (soft routing over the top blocks, or overlapping blocks), the quantization floor of predicting cell centers, and whether the gain comes from keeping ambiguous positions (range ring) as separate candidates.
- [ ] A fully shared environment, including small-scale fading, and the same test on the controlled grid.
- [ ] External dataset with heterogeneous UE device classes (future work).
- [ ] Repository: archive the older studies (`experiments/07_*`, `experiments/08_*`, `ml_training/`) under an archive folder; refresh `docs/status/PLAN_AND_CHECKLIST.md` or archive it.

## Conventions

- Local-only material (Overleaf snapshots, upload staging, compiled PDFs, internal notes) lives in `docs/_local/`, which is gitignored. Each upload folder `docs/_local/uploads/upload_<d.m.yy>/` holds the changed files and, after compiling, the Overleaf source zip and PDF (`Transition_History.zip`, `Transition_History.pdf`); compare the zip with the repository before sending the PDF on. Each upload folder also gets a `CHANGES.md` that explains, section by section, what changed since the previous upload and why.
- Archive files instead of deleting them, unless they exceed 1 GB.
- Tests: `.venv/Scripts/python -m pytest experiments/09_grid_localization/src/python/tests/ -v` must pass before pipeline changes are committed.
