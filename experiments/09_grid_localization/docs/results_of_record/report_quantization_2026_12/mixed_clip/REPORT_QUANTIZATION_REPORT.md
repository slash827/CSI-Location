# Macro-cell report-quantization check

Dataset `sim_data_300users_mixed_2026-09-18_20-25-01`; RSS quantized to 1 dB and SINR to 0.5 dB, limited to -156..-31 dBm and -23..40 dB (TS 38.133 reporting ranges), derived channels rebuilt; 20 user splits; seed-paired means with 95 % Student-t half-widths (m).

| Model | Devices | h=0 stored | h=0 quantized | Δ h=0 | Gain stored | Gain quantized | Δ gain |
|---|---|---|---|---|---|---|---|
| xgboost | multi | 17.41 | 17.44 | +0.02 ± 0.06 | +2.67 ± 0.12 | +2.71 ± 0.14 | +0.03 ± 0.07 |
| xgboost | single | 32.03 | 31.85 | -0.18 ± 0.23 | +1.27 ± 0.31 | +1.15 ± 0.29 | -0.12 ± 0.27 |
| random_forest | multi | 17.14 | 17.14 | +0.00 ± 0.01 | +2.35 ± 0.08 | +2.36 ± 0.08 | +0.01 ± 0.02 |
| random_forest | single | 31.54 | 31.54 | -0.01 ± 0.06 | +1.26 ± 0.37 | +1.17 ± 0.40 | -0.09 ± 0.08 |

Wall time 809 s.