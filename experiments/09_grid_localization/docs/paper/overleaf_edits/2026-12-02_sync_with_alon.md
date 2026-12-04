# 2026-12-02: sync with Alon's Overleaf edits

Alon edited the report on Overleaf between 2026-11-28 and 2026-12-02 without updating the repository. The Overleaf source of 2026-12-02 (`docs/_local/overleaf/article_2.12.26/`, gitignored) was merged three-way with the repository: base = the 2026-11-28 upload (commit a88d68b), one side = Overleaf, other side = the repository (commits 5993b6f and af5b28d). The 2026-11-29 and 2026-11-30 upload sets had not reached Overleaf.

## Alon's edits (kept as written)

- Wording across all sections: "estimators" instead of "model families", serial (Oxford) commas, "channel history" in the abstract.
- Abstract: a separate-realization qualifier for single-antenna devices; a `\pending{}` sentence on the shared environment (his open item, shown in magenta).
- Introduction: ISAC sentence citing `liu2022isac`; a sentence introducing the shared-environment datasets; contributions (iv) and (v) merged into one.
- Blocked line of sight removed from the report (Section 5, the Appendix C figure, the abstract and Discussion mentions); Section 5.4 renamed "Changed Propagation and Interference".
- Section 8 renamed "The Limits of History"; the shared-environment text reframed as a second simulation design.
- Section 9: several inline numbers replaced by a pointer to a new appendix table, `tab:device-supp` (`tables/device_supplement.tex`, Appendix C "Heterogeneous and Unseen Devices"); the AoA paragraph moved to the end.
- Discussion, Limitations, Conclusion: reworded; the Conclusion now has two paragraphs.
- `main.tex`: `\sisetup{uncertainty-mode=separate}`; floats `[h]` in Sections 4 and 5.

## Conflicts and how they were resolved

| File | Resolution |
|---|---|
| `0_abstract.tex` | Alon's text, with the validation-stopping numbers (2.8 to 3.8 m, 15 to 20 %) |
| `5_results_consistent_gain.tex` | Alon's text and his removal of "the choice of model matters far less than the input"; new numbers (2.8 to 3.8 m, 15 to 20 %; within 0.7 m; mixed 2.4 to 4.1 m, within 0.5 m) |
| `8_results_no_gain.tex`, `13_conclusion.tex`, `12_limitations.tex` (angle paragraph) | Alon's text, 21 % changed to 20 % |
| `12_limitations.tex` | the repository's early-stopping paragraph (rerun) plus Alon's device paragraph |
| `A_reproducibility.tex`, `B_hyperparameters.tex` | the repository's additions (device-study seeds, held-out stopping, shared-environment GRU rows) in Alon's comma style |

## Added during the sync

- `reference.bib`: `liu2022isac` (F. Liu et al., IEEE JSAC 40(6), 2022; arXiv:2108.07165) was cited on Overleaf but missing from the bibliography.
- Every cell of `tables/device_supplement.tex` (18 rows) was checked against `results_of_record/device_generalization_2026_11/`; all match. The script named in Alon's source comment is not in the repository, so the comment now names the checked folders.

## Upload to Overleaf

Upload only the files that differ from Overleaf (overwrite): `0_abstract`, `4_experimental_setup`, `5_results_consistent_gain`, `7_results_mechanism`, `8_results_no_gain`, `12_limitations`, `13_conclusion`, `A_reproducibility`, `B_hyperparameters`, `C_supplementary`, `main` (.tex), `reference.bib`, `figures/fig_history_gain_ci.pdf`, `figures/fig_mixed_history_gain_ci.pdf`. The other files are already identical.
