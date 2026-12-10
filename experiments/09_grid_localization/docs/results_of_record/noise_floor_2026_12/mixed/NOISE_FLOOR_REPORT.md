# Macro-cell noise-floor check

Dataset `sim_data_300users_mixed_2026-09-18_20-25-01`; SINR recomputed with -87 dBm instead of -104 dBm; 20 user splits; seed-paired means with 95 % Student-t half-widths (m).

Median SINR drop over seeds: 0.00 dB (multi-antenna 0.00, single-antenna 0.00).

| Model | Devices | h=0 stored | h=0 new | Δ h=0 | Gain stored | Gain new | Δ gain |
|---|---|---|---|---|---|---|---|
| xgboost | multi | 17.41 | 17.44 | +0.03 ± 0.06 | +2.67 ± 0.12 | +2.70 ± 0.11 | +0.03 ± 0.07 |
| xgboost | single | 32.03 | 31.98 | -0.04 ± 0.19 | +1.27 ± 0.31 | +1.26 ± 0.28 | -0.01 ± 0.17 |
| random_forest | multi | 17.14 | 17.13 | -0.00 ± 0.01 | +2.35 ± 0.08 | +2.35 ± 0.08 | +0.00 ± 0.01 |
| random_forest | single | 31.54 | 31.59 | +0.05 ± 0.08 | +1.26 ± 0.37 | +1.29 ± 0.38 | +0.04 ± 0.09 |

Wall time 4297 s.