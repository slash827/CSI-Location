# Macro-cell report-quantization check

Dataset `sim_data_300users_2026-07-25_11-46-11`; RSS quantized to 1 dB and SINR to 0.5 dB, limited to -156..-31 dBm and -23..40 dB (TS 38.133 reporting ranges), derived channels rebuilt; 20 user splits; seed-paired means with 95 % Student-t half-widths (m).

| Model | Devices | h=0 stored | h=0 quantized | Δ h=0 | Gain stored | Gain quantized | Δ gain |
|---|---|---|---|---|---|---|---|
| xgboost | multi | 18.73 | 18.78 | +0.05 ± 0.05 | +3.13 ± 0.13 | +3.18 ± 0.12 | +0.05 ± 0.08 |
| xgboost | single | 36.48 | 36.67 | +0.19 ± 0.37 | -0.03 ± 0.35 | +0.18 ± 0.49 | +0.20 ± 0.49 |
| random_forest | multi | 18.74 | 18.74 | -0.00 ± 0.01 | +2.73 ± 0.08 | +2.74 ± 0.08 | +0.02 ± 0.01 |
| random_forest | single | 36.80 | 36.92 | +0.12 ± 0.19 | +0.42 ± 0.40 | +0.45 ± 0.42 | +0.03 ± 0.24 |

Wall time 922 s.