"""Collect the per-model macro-cell history gain (h = 0 to h = 5) for the gain figures and Table C.

Sources (docs/results_of_record/):
  - XGBoost, Random Forest: followup_2026_10/<set>/history_mechanism_followup_summary.json (20 splits)
  - k-NN: <seed-repeat folder>/seed_repeats_all_models_summary.json (5 splits; no early stopping involved)
  - the four neural models: the seed-repeat run given with --neural-<set> (5 splits)

Writes figure_scripts/data/history_gain_<set>.csv (model, group, gain_m, t95_m, err_h0_m, n) for
fig_history_gain_ci.py, and prints the LaTeX rows of Table tab:history-gain.

Usage:
  python history_gain_data.py --neural-uniform <summary.json> --neural-mixed <summary.json>
"""
import argparse
import csv
import json
from pathlib import Path

import numpy as np
from scipy import stats

HERE = Path(__file__).resolve().parent
ROR = HERE.parents[2] / 'results_of_record'
ORDER = [('knn', 'k-NN'), ('random_forest', 'Random Forest'), ('xgboost', 'XGBoost'), ('gru', 'GRU'),
         ('cnn', '1D-CNN'), ('mask_aware_cnn', 'Mask-aware 1D-CNN'), ('cnn_attn', '1D-CNN + attention')]
SETS = {'uniform': ('uniform_nlos', 'ablations_2026_09'),
        'mixed': ('mixed_propagation', 'mixed_propagation_2026_09')}


def t95(x):
    x = np.asarray(x, float)
    return float(stats.t.ppf(0.975, len(x) - 1) * x.std(ddof=1) / np.sqrt(len(x)))


def paired(summary, model, group):
    """Seed-paired gain h0 - h5 for one group from a seed_repeats_all_models summary."""
    key = f'{group}_mae'
    a = {r['seed']: r[key] for r in summary['per_config'][f'{model}_h0']['runs']}
    b = {r['seed']: r[key] for r in summary['per_config'][f'{model}_h5']['runs']}
    g = [a[s] - b[s] for s in a if s in b]
    return float(np.mean(g)), t95(g), float(np.mean(list(a.values()))), len(g)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0],
                                 formatter_class=argparse.RawDescriptionHelpFormatter,
                                 epilog=__doc__.split('Usage:')[1])
    ap.add_argument('--neural-uniform', required=True, nargs='+',
                    help='one or more seed-repeat summaries; a model found in a later file replaces the earlier one')
    ap.add_argument('--neural-mixed', required=True, nargs='+')
    args = ap.parse_args()
    out = HERE / 'data'
    out.mkdir(exist_ok=True)
    for name, (follow, old) in SETS.items():
        neural = {'per_config': {}}
        for f in getattr(args, f'neural_{name}'):
            neural['per_config'].update(json.loads(Path(f).read_text())['per_config'])
        knn = json.loads((ROR / old / 'seed_repeats_all_models_summary.json').read_text())
        trees = json.loads((ROR / 'followup_2026_10' / follow / 'history_mechanism_followup_summary.json')
                           .read_text())['summary']
        rows = []
        for model, label in ORDER:
            for group in ('multi', 'single'):
                if model in ('xgboost', 'random_forest'):
                    g = trees[model]['full'][group]['gain_vs_snap']['all']
                    e0 = trees[model]['snap'][group]['mae_by_stratum']['all']['mean']
                    rows.append((label, group, g['gain_mean_m'], g['gain_t95_m'], e0, g['n_pairs']))
                else:
                    src = knn if model == 'knn' else neural
                    rows.append((label, group, *paired(src, model, group)))
        with open(out / f'history_gain_{name}.csv', 'w', newline='') as f:
            w = csv.writer(f)
            w.writerow(['model', 'group', 'gain_m', 't95_m', 'err_h0_m', 'n'])
            w.writerows(rows)
        print(f'% ---- {name}: {out / f"history_gain_{name}.csv"}')
        by = {(r[0], r[1]): r for r in rows}
        for _, label in ORDER:
            m, s = by[(label, 'multi')], by[(label, 'single')]
            print(f'{label} & \\SI{{{m[4]:.1f}}}{{\\meter}} & \\SI{{{m[2]:.2f} +- {m[3]:.2f}}}{{\\meter}} & '
                  f'\\SI{{{s[4]:.1f}}}{{\\meter}} & \\SI{{{s[2]:.2f} +- {s[3]:.2f}}}{{\\meter}} '
                  f'% {100 * m[2] / m[4]:.1f} % multi, n = {m[5]}')


if __name__ == '__main__':
    main()
