"""
Report-quantization check for the macro cell (review item 1.9.8).

The macro-cell RSS and SINR are used unquantized. NR reports RSRP in 1 dB steps and SINR in 0.5 dB steps
(TS 38.133). This script quantizes the stored RSS and SINR to those steps, rebuilds the derived channels that
depend on them (ray coordinates and the first differences, utils/csi_dataset.py::build_derived_features), and
reruns the tree ensembles at h = 0 and h = 5, seed-paired against the unquantized input on the same splits.
The angle model is unchanged (geometric angle, 4 deg noise, 5 deg quantization).
With --clip, the quantized values are also limited to the L3 reporting ranges (TS 38.133 v19.6.0: SS-RSRP
-156 to -31 dBm, cl. 10.1.6; SS-SINR -23 to 40 dB, cl. 10.1.16.1), so that values outside a range report its edge.

Everything else follows noise_floor_check.py (same loader, split, models, metrics, summary format).

Output: results/notebook_experiments/multi_user_poc/report_quantization_check_<time>[_<tag>]/
    report_quantization_check_summary.json  per-seed metrics and paired summaries
    REPORT_QUANTIZATION_REPORT.md           h = 0 error and history gain per arm, and their difference

Usage (from the repository root):
    .venv/Scripts/python experiments/09_grid_localization/src/python/experiments_ablation/report_quantization_check.py \\
        --data-dir results/grid_localization/grid_25x25/sim_data_300users_2026-07-25_11-46-11 --tag uniform
"""
import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import model_zoo as Z  # noqa: E402  (also puts src/python on the path)
from model_zoo import PROJECT_ROOT, log  # noqa: E402
from noise_floor_check import SEEDS_20, paired  # noqa: E402

RSS_STEP_DB = 1.0    # RSRP report resolution
SINR_STEP_DB = 0.5   # SINR report resolution
RSS_RANGE_DBM = (-156.0, -31.0)  # SS-RSRP L3 reporting range
SINR_RANGE_DB = (-23.0, 40.0)    # SS-SINR L3 reporting range


def quantize_reports(df, rss_step=RSS_STEP_DB, sinr_step=SINR_STEP_DB, clip=False):
    """Copy of df with RSS and SINR rounded to the report steps (and, with clip, limited to the reporting
    ranges) and the derived channels rebuilt."""
    from utils.csi_dataset import build_derived_features
    d = df.copy()
    rss = np.round(d['rss'].to_numpy(np.float64) / rss_step) * rss_step
    sinr = np.round(d['sinr'].to_numpy(np.float64) / sinr_step) * sinr_step
    if clip:
        rss, sinr = np.clip(rss, *RSS_RANGE_DBM), np.clip(sinr, *SINR_RANGE_DB)
    d['rss'], d['sinr'] = rss.astype(df['rss'].dtype), sinr.astype(df['sinr'].dtype)
    return build_derived_features(d)


def main():
    ap = argparse.ArgumentParser(
        description='Macro-cell check: tree ensembles with RSS and SINR quantized to the NR report steps.',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""Examples:
  # uniform NLOS and mixed realizations, 20 splits (about 1 h each)
  report_quantization_check.py --data-dir results/grid_localization/grid_25x25/sim_data_300users_2026-07-25_11-46-11 --tag uniform
  report_quantization_check.py --data-dir results/grid_localization/grid_25x25/sim_data_300users_mixed_2026-09-18_20-25-01 --tag mixed
  # quick test
  report_quantization_check.py --data-dir <dir> --seeds 42 --tag smoke
  # also limit to the reporting ranges (values outside report the range edge)
  report_quantization_check.py --data-dir <dir> --clip --tag uniform_clip
""")
    ap.add_argument('--data-dir', required=True, help='macro-cell simulation folder relative to the repository root')
    ap.add_argument('--rss-step', type=float, default=RSS_STEP_DB, help='RSS step in dB (default 1)')
    ap.add_argument('--sinr-step', type=float, default=SINR_STEP_DB, help='SINR step in dB (default 0.5)')
    ap.add_argument('--clip', action='store_true',
                    help='limit RSS to -156..-31 dBm and SINR to -23..40 dB (TS 38.133 L3 reporting ranges)')
    ap.add_argument('--seeds', type=int, nargs='+', default=SEEDS_20)
    ap.add_argument('--depths', type=int, nargs='+', default=[0, 5])
    ap.add_argument('--models', nargs='+', default=['xgboost', 'random_forest'], choices=list(Z.ALL_MODELS))
    ap.add_argument('--epochs', type=int, default=Z.EPOCHS, help='only for neural models')
    ap.add_argument('--val-frac', type=float, default=0.1, help='held-out training users for neural early stopping')
    ap.add_argument('--tag', default='')
    args = ap.parse_args()

    from seed_repeats_all_models import run_one
    from pipelines.multi_user_pipeline_regression import _read_bs_position_3d
    from pipelines.multi_user_200_pipeline import make_unseen_user_split
    from utils.csi_dataset import load_and_prepare_data

    data_dir = PROJECT_ROOT / args.data_dir
    if not data_dir.exists():
        raise FileNotFoundError(f'Simulation data not found: {data_dir}')
    bs_pos = np.array(_read_bs_position_3d(data_dir))
    device = Z.get_device()
    new_arm = f'quant{args.rss_step:g}_{args.sinr_step:g}' + ('_clip' if args.clip else '')
    out_dir = (PROJECT_ROOT / 'results' / 'notebook_experiments' / 'multi_user_poc'
               / f'report_quantization_check_{time.strftime("%Y-%m-%d_%H-%M-%S")}{"_" + args.tag if args.tag else ""}')
    out_dir.mkdir(parents=True, exist_ok=True)
    log(f'data={data_dir.name} | RSS step {args.rss_step:g} dB, SINR step {args.sinr_step:g} dB, clip={args.clip} | '
        f'seeds={args.seeds} | depths={args.depths} | models={args.models}')

    runs, t0 = [], time.time()
    for seed in args.seeds:
        df, _, _ = load_and_prepare_data(data_dir, bs_pos, seed=seed, single_ant_ratio=Z.SINGLE_ANT_RATIO)
        df, _, _ = make_unseen_user_split(df, Z.TRAIN_RATIO, seed)
        for arm in ('stored', new_arm):
            d = df if arm == 'stored' else quantize_reports(df, args.rss_step, args.sinr_step, args.clip)
            df_tr, df_te = d[d.split == 'train'], d[d.split == 'test']
            for h in args.depths:
                for name in args.models:
                    t1 = time.time()
                    m = run_one(name, df_tr, df_te, h, seed, device, args.epochs, args.val_frac)
                    m.update({'seed': seed, 'arm': arm, 'model': name, 'h': h})
                    runs.append(m)
                    log(f'  {arm:<12} h={h:<2} {name:<14} multi {m["multi_mae"]:6.2f}  single {m["single_mae"]:6.2f}'
                        f'  ({time.time() - t1:.0f}s)')
        json.dump({'meta': vars(args), 'runs': runs},
                  open(out_dir / 'report_quantization_check_summary.json', 'w'), indent=1)

    summary, lines = {}, ['# Macro-cell report-quantization check\n',
                          f'Dataset `{data_dir.name}`; RSS quantized to {args.rss_step:g} dB and SINR to '
                          f'{args.sinr_step:g} dB'
                          + (', limited to -156..-31 dBm and -23..40 dB (TS 38.133 reporting ranges)' if args.clip else '')
                          + f', derived channels rebuilt; {len(args.seeds)} user splits; '
                          'seed-paired means with 95 % Student-t half-widths (m).\n',
                          '| Model | Devices | h=0 stored | h=0 quantized | Δ h=0 | Gain stored | Gain quantized | Δ gain |',
                          '|---|---|---|---|---|---|---|---|']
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
    json.dump({'meta': vars(args), 'summary': summary, 'runs': runs},
              open(out_dir / 'report_quantization_check_summary.json', 'w'), indent=1)
    path = out_dir / 'REPORT_QUANTIZATION_REPORT.md'
    path.write_text('\n'.join(lines), encoding='utf-8')
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    print('\n'.join(lines))
    print(f'[OK] Report saved to: {path}')


if __name__ == '__main__':
    main()
