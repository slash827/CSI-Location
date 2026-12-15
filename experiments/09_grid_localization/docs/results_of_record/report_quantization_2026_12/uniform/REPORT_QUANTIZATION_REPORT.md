# Macro-cell report-quantization check

Dataset `sim_data_300users_2026-07-25_11-46-11`; RSS quantized to 1 dB and SINR to 0.5 dB, derived channels rebuilt; 20 user splits; seed-paired means with 95 % Student-t half-widths (m).

| Model | Devices | h=0 stored | h=0 quantized | Δ h=0 | Gain stored | Gain quantized | Δ gain |
|---|---|---|---|---|---|---|---|
| xgboost | multi | 18.73 | 18.69 | -0.04 ± 0.04 | +3.13 ± 0.13 | +3.09 ± 0.13 | -0.04 ± 0.06 |
| xgboost | single | 36.48 | 36.60 | +0.12 ± 0.40 | -0.03 ± 0.35 | +0.26 ± 0.50 | +0.28 ± 0.54 |
| random_forest | multi | 18.74 | 18.73 | -0.01 ± 0.01 | +2.73 ± 0.08 | +2.74 ± 0.08 | +0.01 ± 0.01 |
| random_forest | single | 36.80 | 36.87 | +0.07 ± 0.14 | +0.42 ± 0.40 | +0.40 ± 0.44 | -0.02 ± 0.20 |

Wall time 749 s.