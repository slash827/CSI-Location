# BIU report, 2026-12-06: second Gemini chat, review of upload 6.12.26d

Review file: `data/independent_reviewes/new_round3.md` (local, not tracked). Each point was checked against the text and the records; all were accepted except where noted.

| Review point | File | Change |
|---|---|---|
| III-G still calls the third output an uncertainty | `4_experimental_setup.tex` | "speed and a third, auxiliary output that is not used in evaluation", matching Appendix B. |
| VII-E (GRU gain 2.1 m, 22 %) against VII-F (1.60 m) unexplained | `8_results_no_gain.tex` | VII-F states that the GRU is the network of Table `tab:hyperparameters` with validation stopping (record meta: `val_frac` 0.1) and that its h = 0 is the matched reference (h = 5 network, current report in every slot), whereas VII-E measures against a separate h = 0 network on the earlier realization. Table IX caption says the same and that the mean of the samples was not tested for the GRU. |
| Section VII roadmap omits VII-F | `8_results_no_gain.tex` | Opening paragraph names both last subsections. |
| VII-F missing from Contributions and Conclusion | `1_introduction.tex`, `13_conclusion.tex` | Contribution (iii) and one Conclusion sentence (16 to 22 % for the tree ensembles from the samples against 12 to 13 % from five reports; GRU 25 % with both). |
| VII-D: GRU differences claim for single-antenna devices | `8_results_no_gain.tex` | Claim limited to multi-antenna devices; single-antenna intervals of the GRU given differences span zero in two of the three shared environments (Table VII: 4.1 ± 4.9, 1.8 ± 4.3). |
| IV-G adaptive-radius conclusion too general | `5_results_consistent_gain.tex`, `12_limitations.tex` | Scoped to the angle model; with the estimated angle (XGBoost 6.9 m in LOS windows against 22.2 m in pure NLOS, VII-E) a per-report radius may do better, not tested. Limitations say the per-report radius was tested with the angle model only. |
| Single-antenna under-coverage: second cause | `5_results_consistent_gain.tex` | Adds that one user's reports are correlated, so calibration and test rest on far fewer independent errors than reports. |
| Method differs from CV+ of Barber et al. | `5_results_consistent_gain.tex` | Calls it a simplified form of cross-validation conformal prediction, which combines the fold models instead of refitting one model, so its coverage has no finite-sample guarantee. |
| VII-F mechanism untested; outlier rejection as alternative | `8_results_no_gain.tex` | Names the alternative (a model given separate samples can disregard an outlier; one LOS azimuth estimate in ten is off by more than 28.7°) and the controls that would separate the two (median of the samples, shuffle of their order within the step). Controls not run. |
| Random Forest "Both" below "Samples" | `8_results_no_gain.tex` | Stated: for Random Forest, both give slightly less than the samples alone. |
| Mixed UK/US spelling | 4 files | metres, favourable, neighbours, modelling, modelled, travelled changed to US spelling in the text (comments untouched). |

Upload: `docs/_local/uploads/upload_6.12.26e/` (6 `.tex` files, with `CHANGES.md`).
