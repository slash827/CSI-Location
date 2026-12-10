# Macro-cell noise-floor check

Dataset `sim_data_300users_2026-07-25_11-46-11`; SINR recomputed with -87 dBm instead of -104 dBm; 20 user splits; seed-paired means with 95 % Student-t half-widths (m).

Median SINR drop over seeds: 0.08 dB (multi-antenna 0.08, single-antenna 0.06).

| Model | Devices | h=0 stored | h=0 new | Δ h=0 | Gain stored | Gain new | Δ gain |
|---|---|---|---|---|---|---|---|
| xgboost | multi | 18.73 | 18.76 | +0.03 ± 0.06 | +3.13 ± 0.13 | +3.14 ± 0.11 | +0.01 ± 0.08 |
| xgboost | single | 36.48 | 36.43 | -0.05 ± 0.36 | -0.03 ± 0.35 | +0.05 ± 0.35 | +0.08 ± 0.50 |
| random_forest | multi | 18.74 | 18.73 | -0.01 ± 0.01 | +2.73 ± 0.08 | +2.72 ± 0.08 | -0.01 ± 0.01 |
| random_forest | single | 36.80 | 36.72 | -0.08 ± 0.09 | +0.42 ± 0.40 | +0.32 ± 0.40 | -0.10 ± 0.14 |

Wall time 3918 s.