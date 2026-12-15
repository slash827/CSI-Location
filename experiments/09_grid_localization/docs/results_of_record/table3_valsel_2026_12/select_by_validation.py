"""Table III rows chosen by validation error instead of test error (review item 1.10).

For each row, the single-report model is the one with the lowest validation error at h = 0, and the history
entry is the (model, h > 0) pair with the lowest validation error; network errors are averaged over seeds.
The row reports the test error of the chosen pair, and prints the current test-chosen row next to it.

Test errors: 25x25 networks and trees from regression_25x25_2026_10 (GRU h = 15 averaged over seeds 0-2, as
in make_tables.py; the tree refit in this folder supplies only the validation error); grid networks from this
folder; grid trees from history_extended/ (fitted on all training rows, as in Table III).

Run from the repository root:
    .venv/Scripts/python experiments/09_grid_localization/docs/results_of_record/table3_valsel_2026_12/select_by_validation.py
"""
from pathlib import Path

import numpy as np
import pandas as pd

REC = Path(__file__).resolve().parent.parent
HERE = REC / 'table3_valsel_2026_12'
SEQ = REC / 'regression_25x25_2026_10' / 'sequence_vs_trees'
MODELS = ['xgboost', 'rf', 'cnn', 'gru']


def pick(frame, err):
    """Return (single-report row, history row) with the lowest `err`."""
    return frame[frame.h == 0].sort_values(err).iloc[0], frame[frame.h > 0].sort_values(err).iloc[0]


def regression25():
    rec = pd.read_csv(SEQ / 'all_mae.csv')
    for s in ['umilos', 'nlos', 'mixed']:
        nets = pd.concat([pd.read_csv(SEQ / f'{s}_results_sequence.csv'),
                          pd.read_csv(SEQ / f'{s}_gru_h15_seeds12.csv')])
        trees = pd.read_csv(HERE / f'r25_{s}_trees' / 'results_sequence.csv')
        val = pd.concat([nets, trees]).groupby(['model', 'experiment', 'h'])[['mae_m', 'val_mae_m']].mean()
        seeds = pd.read_csv(SEQ / f'{s}_gru_h15_seeds12.csv')
        for exp in ['BASE', 'BASE_A']:
            v0, vh = pick(val.xs(exp, level=1).reset_index(), 'val_mae_m')
            cur = rec[(rec.set == s) & (rec.aoa == (exp == 'BASE_A'))].copy()
            gru15 = (cur.model == 'gru') & (cur.h == 15)
            cur.loc[gru15, 'mae_m'] = np.mean(cur[gru15].mae_m.tolist()
                                              + seeds[seeds.experiment == exp].mae_m.tolist())
            c0, ch = pick(cur, 'mae_m')

            def test(m, h):
                return cur[(cur.model == m) & (cur.h == h)].mae_m.iloc[0]

            yield ('25x25 ' + s, exp, v0.model, test(v0.model, 0), vh.model, int(vh.h), test(vh.model, vh.h),
                   c0.model, c0.mae_m, ch.model, int(ch.h), ch.mae_m)


def grid():
    for p in ['centre', 'ne']:
        new = pd.read_csv(HERE / f'grid_{p}_mixed' / 'history_extended.csv')
        old = pd.concat([pd.read_csv(REC / 'history_extended' / f'{p}_mixed' / 'history_extended.csv'),
                         pd.read_csv(REC / 'history_extended' / f'{p}_mixed_wmgru' / 'history_extended_wmgru.csv')])
        old = old[old.model.isin(MODELS)].groupby(['model', 'experiment', 'h'])['mae'].mean()
        val = new.groupby(['model', 'experiment', 'h'])[['val_mae', 'mae']].mean()
        for exp in ['BASE', 'BASE_A']:
            x = val.xs(exp, level=1).reset_index()

            def test(m, h):
                return old[(m, exp, h)] if m in ('xgboost', 'rf') else x[(x.model == m) & (x.h == h)].mae.iloc[0]

            v0, vh = pick(x, 'val_mae')
            c0, ch = pick(old.xs(exp, level=1).reset_index(), 'mae')
            yield ('grid ' + p, exp, v0.model, test(v0.model, 0), vh.model, int(vh.h), test(vh.model, vh.h),
                   c0.model, c0.mae, ch.model, int(ch.h), ch.mae)


def main():
    print('| Row | Exp | Val: h=0 | Val: history | Val gain | Current: h=0 | Current: history | Current gain |')
    print('|---|---|---|---|---|---|---|---|')
    for r in list(regression25()) + list(grid()):
        name, exp, m0, e0, mh, h, eh, c0, f0, ch, hc, fh = r
        print(f'| {name} | {exp} | {m0} {e0:.2f} | {mh} h={h} {eh:.2f} | {e0 - eh:.2f} ({100 * (1 - eh / e0):.0f} %) '
              f'| {c0} {f0:.2f} | {ch} h={hc} {fh:.2f} | {f0 - fh:.2f} ({100 * (1 - fh / f0):.0f} %) |')


if __name__ == '__main__':
    main()
