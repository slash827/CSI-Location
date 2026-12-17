"""25x25 Table III rows before and after re-tuning the tree models at each depth (review item 1.10).

Before: trees tuned once at h = 3 (regression_25x25_2026_10/sequence_vs_trees/all_mae.csv). After: Random Forest
re-tuned at h = 0 and 3, XGBoost at h = 0, 3, 7 and 15 (this folder; Random Forest at h = 7 and 15 keeps the
h = 3 tuning). Networks unchanged (GRU h = 15 averaged over seeds 0-2, as in make_tables.py). Rows are picked by
validation error as in table3_valsel_2026_12/select_by_validation.py and report the test error.

Run from the repository root:
    .venv/Scripts/python experiments/09_grid_localization/docs/results_of_record/table3_retune_2026_12/compare.py
"""
from pathlib import Path

import numpy as np
import pandas as pd

REC = Path(__file__).resolve().parent.parent
SEQ = REC / 'regression_25x25_2026_10' / 'sequence_vs_trees'
VAL = REC / 'table3_valsel_2026_12'
HERE = REC / 'table3_retune_2026_12'


def candidates(s, exp, retuned):
    """(model, h, val error, test error) for every candidate of one Table III row."""
    aoa = exp == 'BASE_A'
    rec = pd.read_csv(SEQ / 'all_mae.csv')
    rec = rec[(rec.set == s) & (rec.aoa == aoa)][['model', 'h', 'mae_m']]
    nets = pd.concat([pd.read_csv(SEQ / f'{s}_results_sequence.csv'), pd.read_csv(SEQ / f'{s}_gru_h15_seeds12.csv')])
    nets = nets[nets.experiment == exp].groupby(['model', 'h'])[['val_mae_m', 'mae_m']].mean().reset_index()
    trees = pd.read_csv(VAL / f'r25_{s}_trees' / 'results_sequence.csv')
    trees = trees[trees.experiment == exp][['model', 'h', 'val_mae_m']].merge(rec, on=['model', 'h'])
    c = pd.concat([nets, trees])
    if retuned:
        r = pd.read_csv(HERE / s / 'retune.csv')
        r = r[r.experiment == exp][['model', 'h', 'val_mae_m', 'mae_m']]
        keys = set(zip(r.model, r.h))
        c = pd.concat([c[[(m, h) not in keys for m, h in zip(c.model, c.h)]], r])
    return c


def main():
    print('| Set | Exp | Tuning | h=0 pick | History pick | Gain |')
    print('|---|---|---|---|---|---|')
    for s in ['umilos', 'nlos', 'mixed']:
        for exp in ['BASE', 'BASE_A']:
            for retuned in (False, True):
                c = candidates(s, exp, retuned)
                a = c[c.h == 0].sort_values('val_mae_m').iloc[0]
                b = c[c.h > 0].sort_values('val_mae_m').iloc[0]
                print(f"| {s} | {exp} | {'per depth' if retuned else 'h=3 once'} | {a.model} {a.mae_m:.2f} "
                      f"| {b.model} h={int(b.h)} {b.mae_m:.2f} | {a.mae_m - b.mae_m:+.2f} "
                      f"({100 * (1 - b.mae_m / a.mae_m):+.0f} %) |")


if __name__ == '__main__':
    main()
