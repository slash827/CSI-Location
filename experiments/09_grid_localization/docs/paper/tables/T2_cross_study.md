**T2_cross_study.** Mean position error of the best model without and with history, against a constant guess of the mean training position (paper Table III). Grid and 25×25: model and depth with the lowest error on a validation block (last 10 % of each user's training reports), up to h = 15; 25×25 GRU at h = 15 a mean of three seeds, trees re-tuned at each depth (Random Forest up to h = 3). Macro cell: XGBoost at h = 0 and h = 5, 20 splits. TA: timing advance in 39 m steps; estimated: angle estimated from the channel. The paper table omits the model names.

| Study | Setting | AoA | Split | Selection | Snapshot (m) | History (m) | Constant (m) |
|---|---|---|---|---|---|---|---|
| 15×15 grid, mixed | BS at center | no | same users | validation | 5.21 (RF) | 1.24 (GRU, h = 15) | 10.9 |
| 15×15 grid, mixed | BS at center | yes | same users | validation | 1.25 (RF) | 0.60 (GRU, h = 15) | 10.9 |
| 15×15 grid, mixed | BS beyond corner | no | same users | validation | 4.93 (RF) | 1.42 (GRU, h = 15) | 10.9 |
| 15×15 grid, mixed | BS beyond corner | yes | same users | validation | 4.25 (RF) | 1.30 (GRU, h = 15) | 10.9 |
| 25×25 regression | UMi LOS | no | same users | validation | 8.7 (RF) | 9.2 (XGBoost, h = 3) | 37.3 |
| 25×25 regression | UMi LOS | yes | same users | validation | 4.8 (RF) | 6.0 (XGBoost, h = 3) | 37.3 |
| 25×25 regression | uniform NLOS | no | same users | validation | 29.2 (RF) | 16.7 (GRU, h = 15) | 37.3 |
| 25×25 regression | uniform NLOS | yes | same users | validation | 15.4 (RF) | 8.0 (GRU, h = 15) | 37.3 |
| 25×25 regression | mixed | no | same users | validation | 23.4 (RF) | 16.7 (GRU, h = 15) | 37.3 |
| 25×25 regression | mixed | yes | same users | validation | 12.0 (RF) | 8.7 (GRU, h = 15) | 37.3 |
| Macro cell, uniform NLOS | multi-antenna | yes | unseen | XGBoost, h = 5 | 18.7 | 15.6 | 35.3 |
|  | multi-antenna, TA | yes | unseen | XGBoost, h = 5 | 10.1 | 9.5 | 35.3 |
|  | multi-antenna | estimated | unseen | XGBoost, h = 5 | 33.5 | 33.3 | 35.3 |
|  | single-antenna | no | unseen | XGBoost, h = 5 | 36.3 | 36.5 | 38.5 |
| Macro cell, mixed | multi-antenna | yes | unseen | XGBoost, h = 5 | 17.5 | 14.7 | 35.3 |
|  | multi-antenna | estimated | unseen | XGBoost, h = 5 | 10.4 | 9.1 | 35.3 |
|  | single-antenna | no | unseen | XGBoost, h = 5 | 31.9 | 30.8 | 38.5 |
