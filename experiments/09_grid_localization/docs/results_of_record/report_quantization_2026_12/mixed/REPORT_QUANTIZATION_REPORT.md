# Macro-cell report-quantization check

Dataset `sim_data_300users_mixed_2026-09-18_20-25-01`; RSS quantized to 1 dB and SINR to 0.5 dB, derived channels rebuilt; 20 user splits; seed-paired means with 95 % Student-t half-widths (m).

| Model | Devices | h=0 stored | h=0 quantized | Δ h=0 | Gain stored | Gain quantized | Δ gain |
|---|---|---|---|---|---|---|---|
| xgboost | multi | 17.41 | 17.41 | +0.00 ± 0.05 | +2.67 ± 0.12 | +2.69 ± 0.14 | +0.01 ± 0.05 |
| xgboost | single | 32.03 | 31.81 | -0.21 ± 0.21 | +1.27 ± 0.31 | +1.16 ± 0.32 | -0.11 ± 0.25 |
| random_forest | multi | 17.14 | 17.14 | +0.00 ± 0.01 | +2.35 ± 0.08 | +2.36 ± 0.08 | +0.01 ± 0.01 |
| random_forest | single | 31.54 | 31.52 | -0.02 ± 0.07 | +1.26 ± 0.37 | +1.15 ± 0.38 | -0.11 ± 0.08 |

Wall time 1125 s.