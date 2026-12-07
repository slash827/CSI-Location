# BIU report, 2026-12-07: proofreading pass (upload 7.12.26)

A full proofreading pass, section by section, approved round by round. No numbers, results, or claims changed. Upload all 15 files; `abbreviations.tex` is new and `main.tex` now includes it. Optionally delete `figures/fig_blocked_by_width.pdf` on Overleaf (unused, archived in the repository).

## New
- **Abbreviations page** (`abbreviations.tex`, included from `main.tex` after the table of contents, listed in the contents): telecom and positioning terms only (3GPP, AoA, BS, CSI, IoT, ISAC, LOS/NLOS, MIMO, NR, OFDM, R90, RMa/UMi, RSRP, RSS, SINR, TA, TR/TS, UE).
- **18 footnotes** explaining telecom terms at first use: RSRP, timing advance, enhanced cell-ID, shadow fading (I); maximum-ratio combining, path-loss exponent (II); OFDM, MIMO, UMi/RMa, Voronoi zones, reciprocity, noise figure, Bartlett beam scan (III); extended Kalman filter, subcarrier spacing, geofence (IV); sounding reference signal (VII); noise floor (VIII).

## Changes by section

### I. Introduction (`1_introduction.tex`)
- LOS and NLOS defined at first use (contribution iii); TA defined in the Introduction.
- "underdetermined" spelled consistently; $h=0$ explained at first use in Related Work.
- Contributions set as a numbered list (i)–(iv); item (iii) split into two sentences.
- Organization paragraph mentions the TA and confidence-radius subsections.
- Smaller wording fixes ("carriers", "such as dense urban areas", "information that no single report contains", "a problem we refer to as", "tracking based on CSI", "related line of work", "our channel-history window", "These tracking works").

### II. System Model (`3_system_model.tex`)
- "i.e.,"; $H_i(f)$ defined; word subscripts upright ($\theta_{\mathrm{az}}$, $N_{\mathrm{ant}}$, $\mathbf{p}_{\mathrm{UE}}$, $P_{\mathrm{tx}}$).
- "a radial step" (the $1/r$ statement holds only along the range); $\sigma$ in dB; the RSS-range test points to VII-A.
- Classification scoring stated (exact-cell accuracy and distance between cells); "the UEs still walk from one grid point to the next".

### III. Experimental Setup (`4_experimental_setup.tex`)
- "six algorithmic paradigms" (Table III lists six, the text said five); "The exceptions are".
- "at a center frequency of 3.0 GHz and a bandwidth of 100 MHz"; elevation error per propagation setting; "This 85/15 mix" (was "The split"); comma in the history-depth sentence; colon list for the Voronoi regions; "northeast/southwest/southeast"; $\mathrm{SINR}_{\mathrm{dB}}$; LOS not redefined.
- Smaller wording fixes (BS height, reciprocity and noise sentence, "Because the first differences…", "predicts a continuous position").

### IV. Results: A Consistent Gain (`5_results_consistent_gain.tex`)
- TA not redefined in IV-F; "reference setting", "every setting"; serial comma in IV-G; IV-A row sentence fixed.
- IV-F second paragraph split in two, and the TA-error sentence rewritten for readability.
- Smaller fixes ("one ninth as many", appendix pointer, "with about twice the error", "provide the 20-split results", "by ten reports", semicolons in the section introduction).

### V. How Models Use the Window (`6_results_window.tex`)
- "propagation setting" (was "set"); 25×25 sentence split; comma before "and the GRU"; "as well as"; motion-model sentence.

### VI. What History Reads (`7_results_mechanism.tex`)
- Dangling modifier fixed ("When the 4° error is made…"); "its gain falling to 1.4 m"; neural-models sentence restructured; "behaves similarly"; "because it lets the model discount stale ones".

### VII. The Limits of History (`8_results_no_gain.tex`)
- "The last two subsections"; "Internet of Things"; "no gain whose interval clears zero"; VII-A and VII-E long sentences split; "of the same sign as"; "changes abruptly"; TA abbreviation; VII-F second paragraph split at the GRU.

### VIII. Heterogeneous and Unseen Devices (`9_results_devices.tex`)
- "the differences match both forms" (was "are level with"); \SI for 25.7 m; commas around the XGBoost clause; serial commas; VIII-D paragraph split.

### IX. Discussion and IX-A. Limitations (`11_discussion.tex`, `12_limitations.tex`)
- Discussion: the TA/estimated-angle sentence split into three; "Practical case" split into two paragraphs.
- Limitations: "Angle error and device mix" split into **Angle error**, **Range inputs**, and **Device mix**; TA abbreviation; two semicolon chains broken into sentences; subject-verb comma removed in "Early stopping"; serial comma in "Device heterogeneity".

### X. Conclusion (`13_conclusion.tex`)
- "This work has shown" (was "In conclusion, this work has shown"); long second sentence split; "with both, the GRU gains 25 %"; "a regression model averages".

### Appendices (`B_hyperparameters.tex`, `C_supplementary.tex`)
- Table XII caption covers both model groups; "Neural training" row separated by semicolons; C-3 "the neural models in it".

## Check after compiling
- Abbreviations page after the contents, listed in the contents; footnotes at the bottom of their pages.
- Table and figure numbers unchanged (the abbreviations table has no caption).
- No `??`, `[?]`, broken `ef`, or `pending`.
