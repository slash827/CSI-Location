"""Per-model history gain (h = 0 to h = 5) with 95 % Student-t intervals, in the style of the MATLAB
figures of the report. Replaces the earlier MATLAB figure script.

Usage:
  python fig_history_gain_ci.py data/history_gain_uniform.csv ../figures/fig_history_gain_ci.pdf --xlim -8 6
"""
import argparse
import csv

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402

BLUE, ORANGE = (0, 0.447, 0.741), (0.850, 0.325, 0.098)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0],
                                 formatter_class=argparse.RawDescriptionHelpFormatter,
                                 epilog=__doc__.split('Usage:')[1])
    ap.add_argument('csv_file')
    ap.add_argument('pdf_file')
    ap.add_argument('--xlim', type=float, nargs=2, default=[-8, 6])
    args = ap.parse_args()

    rows = list(csv.DictReader(open(args.csv_file)))
    models = list(dict.fromkeys(r['model'] for r in rows))
    n = len(models)
    plt.rcParams.update({'font.family': 'serif', 'font.serif': ['Times New Roman', 'DejaVu Serif'],
                         'mathtext.fontset': 'cm', 'font.size': 11})
    fig, ax = plt.subplots(figsize=(17 / 2.54, 8.5 / 2.54))
    handles = []
    for g, (group, color, marker, dy) in enumerate([('multi', BLUE, 'o', 0.17), ('single', ORANGE, 's', -0.17)]):
        sel = {r['model']: r for r in rows if r['group'] == group}
        ys = [n - i + dy for i in range(n)]
        xs = [float(sel[m]['gain_m']) for m in models]
        es = [float(sel[m]['t95_m']) for m in models]
        handles.append(ax.errorbar(xs, ys, xerr=es, fmt=marker, color=color, mfc=color, ms=7, lw=1.4,
                                   capsize=4, capthick=1.4))
    ax.axvline(0, color='k', lw=0.8)
    ax.set_yticks([n - i for i in range(n)])
    ax.set_yticklabels([m.replace('k-NN', '$k$-NN') for m in models])
    ax.set_ylim(0.4, n + 0.6)
    ax.set_xlim(*args.xlim)
    ax.grid(axis='x', alpha=0.15)
    for s in ('top', 'right'):
        ax.spines[s].set_visible(False)
    ax.tick_params(direction='out')
    ax.set_xlabel('Error reduction from history, $h=0$ to $h=5$ (m)', fontsize=12)
    ax.legend(handles, ['Multi-antenna devices', 'Single-antenna devices'], loc='lower center',
              bbox_to_anchor=(0.5, 1.02), ncol=2, frameon=False, fontsize=11)
    fig.tight_layout()
    fig.savefig(args.pdf_file)
    print(f'[OK] Figure saved to: {args.pdf_file}')


if __name__ == '__main__':
    main()
