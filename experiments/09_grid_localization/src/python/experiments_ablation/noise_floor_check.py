"""
Noise-floor check for the macro cell (report Section III-A, Equation 8).

The macro-cell runner (src/matlab/runners/run_multi_user_300_25x25.m) computes
    SINR = P_sig / (P_IBS-1 + P_IBS-2 + P_noise),  P_noise = -104 dBm,
with P_sig and the interference taken as the mean channel power over the 100 MHz band
at a 30 dBm transmit power. -104 dBm is the thermal noise of a 10 MHz band; over
100 MHz with a 7 dB noise figure it is -174 + 80 + 7 = -87 dBm.

This script asks whether the history gain depends on that choice. It recomputes the
SINR feature from the stored data with a different noise floor and reruns the tree
ensembles at h = 0 and h = 5, seed-paired against the stored SINR on the same splits:

    P_sig     = 10^((RSS - antenna_gain_db) / 10)   [mW]   (the runner adds the gain to RSS only)
    I + N_old = P_sig / 10^(SINR / 10)
    I         = max(I + N_old - N_old, 0)
    SINR_new  = 10 log10(P_sig / (I + N_new))

RSS is unchanged by the noise floor, so only the 'sinr' channel differs between the arms.
Everything else follows seed_repeats_all_models.py (same loader, split, models, metrics).

Output: results/notebook_experiments/multi_user_poc/noise_floor_check_<time>[_<tag>]/
    noise_floor_check_summary.json  per-seed metrics, SINR statistics, paired summaries
    NOISE_FLOOR_REPORT.md           h = 0 error and history gain per arm, and their difference

Usage (from the repository root):
    .venv/Scripts/python experiments/09_grid_localization/src/python/experiments_ablation/noise_floor_check.py \\
        --data-dir results/grid_localization/grid_25x25/sim_data_300users_2026-07-25_11-46-11 --tag uniform
"""
import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parent))
import model_zoo as Z  # noqa: E402  (also puts src/python on the path)
from model_zoo import PROJECT_ROOT, log  # noqa: E402
from seed_repeats_all_models import run_one  # noqa: E402

from pipelines.multi_user_pipeline_regression import _read_bs_position_3d  # noqa: E402
from pipelines.multi_user_200_pipeline import make_unseen_user_split  # noqa: E402
from utils.csi_dataset import load_and_prepare_data  # noqa: E402

SEEDS_20 = [42, 1, 7, 13, 99, 3, 11, 17, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61, 67, 71]
STORED_NOISE_DBM = -104.0          # p_noise in run_multi_user_300_25x25.m
THERMAL_100MHZ_NF7_DBM = -87.0     # -174 dBm/Hz + 10 log10(100e6) + 7 dB


def resinr(df, old_dbm, new_dbm):
    """Return (new SINR in dB, statistics) for a different noise floor; see the module docstring."""
    p_sig = 10.0 ** ((df['rss'].to_numpy(np.float64) - df['antenna_gain_db'].to_numpy(np.float64)) / 10.0)
    i_plus_n = p_sig / 10.0 ** (df['sinr'].to_numpy(np.float64) / 10.0)
    n_old, n_new = 10.0 ** (old_dbm / 10.0), 10.0 ** (new_dbm / 10.0)
    interf = i_plus_n - n_old
    clipped = interf < 0
    interf = np.maximum(interf, 0.0)
    sinr_new = 10.0 * np.log10(np.maximum(p_sig, 1e-30) / (interf + n_new))
    ant = df['n_antennas'].to_numpy() > 1
    drop = df['sinr'].to_numpy(np.float64) - sinr_new
    st = {'rows': int(len(df)),
          'clipped_share': float(clipped.mean()),
          'noise_over_interference_median_db': float(np.median(10 * np.log10(n_new / np.maximum(interf, 1e-30)))),
          'sinr_old_median_db': float(np.median(df['sinr'])),
          'sinr_new_median_db': float(np.median(sinr_new)),
          'sinr_drop_median_db': float(np.median(drop)),
          'sinr_drop_p90_db': float(np.percentile(drop, 90)),
          'sinr_drop_max_db': float(drop.max()),
          'sinr_drop_median_multi_db': float(np.median(drop[ant])),
          'sinr_drop_median_single_db': float(np.median(drop[~ant])) if (~ant).any() else float('nan')}
    return sinr_new.astype(np.float32), st


def paired(a, b):
    """Mean of b - a over seeds with a 95 % Student-t half-width."""
    d = np.asarray(b, float) - np.asarray(a, float)
    hw = float(stats.t.ppf(0.975, len(d) - 1) * d.std(ddof=1) / np.sqrt(len(d))) if len(d) > 1 else float('nan')
    return {'mean': float(d.mean()), 'ci95': hw, 'n': int(len(d))}


def main():
    ap = argparse.ArgumentParser(
        description='Macro-cell noise-floor check: tree ensembles with the SINR recomputed for another noise floor.',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""Examples:
  # uniform NLOS and mixed realizations, 20 splits (about 1 h each)
  noise_floor_check.py --data-dir results/grid_localization/grid_25x25/sim_data_300users_2026-07-25_11-46-11 --tag uniform
  noise_floor_check.py --data-dir results/grid_localization/grid_25x25/sim_data_300users_mixed_2026-09-18_20-25-01 --tag mixed
  # SINR statistics only, no training
  noise_floor_check.py --data-dir <dir> --stats-only --seeds 42
""")
    ap.add_argument('--data-dir', required=True, help='macro-cell simulation folder relative to the repository root')
    ap.add_argument('--noise-dbm', type=float, default=THERMAL_100MHZ_NF7_DBM,
                    help='new noise floor in dBm (default -87: thermal noise of 100 MHz with a 7 dB noise figure)')
    ap.add_argument('--seeds', type=int, nargs='+', default=SEEDS_20)
    ap.add_argument('--depths', type=int, nargs='+', default=[0, 5])
    ap.add_argument('--models', nargs='+', default=['xgboost', 'random_forest'], choices=list(Z.ALL_MODELS))
    ap.add_argument('--epochs', type=int, default=Z.EPOCHS, help='only for neural models')
    ap.add_argument('--val-frac', type=float, default=0.1, help='held-out training users for neural early stopping')
    ap.add_argument('--stats-only', action='store_true', help='print the SINR statistics and stop')
    ap.add_argument('--tag', default='')
    args = ap.parse_args()

    data_dir = PROJECT_ROOT / args.data_dir
    if not data_dir.exists():
        raise FileNotFoundError(f'Simulation data not found: {data_dir}')
    bs_pos = np.array(_read_bs_position_3d(data_dir))
    device = Z.get_device()
    arms = {'stored': None, f'noise{args.noise_dbm:g}': args.noise_dbm}

    out_dir = None
    if not args.stats_only:
        out_dir = (PROJECT_ROOT / 'results' / 'notebook_experiments' / 'multi_user_poc'
                   / f'noise_floor_check_{time.strftime("%Y-%m-%d_%H-%M-%S")}{"_" + args.tag if args.tag else ""}')
        out_dir.mkdir(parents=True, exist_ok=True)
    log(f'data={data_dir.name} | noise {STORED_NOISE_DBM:g} -> {args.noise_dbm:g} dBm | seeds={args.seeds} | '
        f'depths={args.depths} | models={args.models}')

    runs, sinr_stats, t0 = [], {}, time.time()
    for seed in args.seeds:
        df, _, _ = load_and_prepare_data(data_dir, bs_pos, seed=seed, single_ant_ratio=Z.SINGLE_ANT_RATIO)
        new_sinr, st = resinr(df, STORED_NOISE_DBM, args.noise_dbm)
        sinr_stats[seed] = st
        log(f'seed {seed}: SINR median {st["sinr_old_median_db"]:.1f} -> {st["sinr_new_median_db"]:.1f} dB, '
            f'drop median {st["sinr_drop_median_db"]:.2f} / p90 {st["sinr_drop_p90_db"]:.2f} / max '
            f'{st["sinr_drop_max_db"]:.1f} dB, clipped {100 * st["clipped_share"]:.2f} %')
        if args.stats_only:
            continue
        df, _, test_uids = make_unseen_user_split(df, Z.TRAIN_RATIO, seed)
        for arm, noise in arms.items():
            d = df.copy()
            if noise is not None:
                d['sinr'] = resinr(d, STORED_NOISE_DBM, noise)[0]
            df_tr, df_te = d[d.split == 'train'], d[d.split == 'test']
            for h in args.depths:
                for name in args.models:
                    t1 = time.time()
                    m = run_one(name, df_tr, df_te, h, seed, device, args.epochs, args.val_frac)
                    m.update({'seed': seed, 'arm': arm, 'model': name, 'h': h})
                    runs.append(m)
                    log(f'  {arm:<10} h={h:<2} {name:<14} multi {m["multi_mae"]:6.2f}  single {m["single_mae"]:6.2f}'
                        f'  ({time.time() - t1:.0f}s)')
        # write after every seed, so a stopped run keeps its results
        json.dump({'meta': vars(args) | {'stored_noise_dbm': STORED_NOISE_DBM}, 'sinr_stats': sinr_stats,
                   'runs': runs}, open(out_dir / 'noise_floor_check_summary.json', 'w'), indent=1)
    if args.stats_only:
        return

    # Summaries: h = 0 error, history gain (h0 - h5) per arm, and new minus stored, seed-paired
    summary, lines = {}, ['# Macro-cell noise-floor check\n',
                          f'Dataset `{data_dir.name}`; SINR recomputed with {args.noise_dbm:g} dBm instead of '
                          f'{STORED_NOISE_DBM:g} dBm; {len(args.seeds)} user splits; seed-paired means with 95 % '
                          'Student-t half-widths (m).\n',
                          f'Median SINR drop over seeds: '
                          f'{np.median([s["sinr_drop_median_db"] for s in sinr_stats.values()]):.2f} dB '
                          f'(multi-antenna {np.median([s["sinr_drop_median_multi_db"] for s in sinr_stats.values()]):.2f}, '
                          f'single-antenna {np.median([s["sinr_drop_median_single_db"] for s in sinr_stats.values()]):.2f}).\n',
                          '| Model | Devices | h=0 stored | h=0 new | Δ h=0 | Gain stored | Gain new | Δ gain |',
                          '|---|---|---|---|---|---|---|---|']
    new_arm = f'noise{args.noise_dbm:g}'
    h_lo, h_hi = min(args.depths), max(args.depths)
    for name in args.models:
        for grp in ('multi', 'single'):
            key = f'{grp}_mae'

            def vals(arm, h):
                return [next(r[key] for r in runs if r['seed'] == s and r['arm'] == arm and r['model'] == name
                             and r['h'] == h) for s in args.seeds]
            e0s, e0n = vals('stored', h_lo), vals(new_arm, h_lo)
            gs = [a - b for a, b in zip(e0s, vals('stored', h_hi))]
            gn = [a - b for a, b in zip(e0n, vals(new_arm, h_hi))]
            s = {'h0_stored': float(np.mean(e0s)), 'h0_new': float(np.mean(e0n)), 'delta_h0': paired(e0s, e0n),
                 'gain_stored': paired(np.zeros(len(gs)), gs), 'gain_new': paired(np.zeros(len(gn)), gn),
                 'delta_gain': paired(gs, gn)}
            summary[f'{name}_{grp}'] = s
            f = lambda p: f'{p["mean"]:+.2f} ± {p["ci95"]:.2f}'  # noqa: E731
            lines.append(f'| {name} | {grp} | {s["h0_stored"]:.2f} | {s["h0_new"]:.2f} | {f(s["delta_h0"])} | '
                         f'{f(s["gain_stored"])} | {f(s["gain_new"])} | {f(s["delta_gain"])} |')
    lines.append(f'\nWall time {time.time() - t0:.0f} s.')
    json.dump({'meta': vars(args) | {'stored_noise_dbm': STORED_NOISE_DBM}, 'sinr_stats': sinr_stats,
               'summary': summary, 'runs': runs}, open(out_dir / 'noise_floor_check_summary.json', 'w'), indent=1)
    path = out_dir / 'NOISE_FLOOR_REPORT.md'
    path.write_text('\n'.join(lines), encoding='utf-8')
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')  # Windows console is cp1252; the report has Δ
    print('\n'.join(lines))
    print(f'[OK] Report saved to: {path}')


if __name__ == '__main__':
    main()
