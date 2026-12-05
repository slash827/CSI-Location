"""Azimuth error of the channel-estimated AoA, split by the real LOS state of each report.

Reads <dataset>/<subdir>/user<uid>_aoa_est.mat (written by run_bs_aoa_from_dataset.m) and the
real LOS flag from <dataset>/mat_files/user<uid>_ne_bs_25x25.mat. For each LOS state it reports
the median and 90th percentile of the absolute azimuth error, its mean, and its lag-1 and lag-4
correlation over pairs of reports of the same user that are both in that state, pooled over
users (so a per-user bias raises the pooled correlation). Datasets without an is_los field
count every report as NLOS.
"""
import argparse
import json
from pathlib import Path

import numpy as np
import scipy.io as sio


def load(dataset: Path, subdir: str, n_users: int):
    errs, los = [], []
    for u in range(1, n_users + 1):
        est_file = dataset / subdir / f'user{u}_aoa_est.mat'
        raw_file = dataset / 'mat_files' / f'user{u}_ne_bs_25x25.mat'
        if not est_file.exists():
            raise FileNotFoundError(f'Estimate not found: {est_file}')
        e = sio.loadmat(est_file, squeeze_me=True)
        m = sio.loadmat(raw_file, squeeze_me=True)
        err = ((np.atleast_1d(e['aoa_az_est']) - np.atleast_1d(e['aoa_az_geo']) + 180.0) % 360.0) - 180.0
        flag = np.atleast_1d(m['is_los']).astype(float) if 'is_los' in m else np.zeros(err.size)
        if flag.size != err.size:
            raise ValueError(f'user {u}: {flag.size} LOS flags for {err.size} estimates')
        errs.append(err)
        los.append(np.nan_to_num(flag) > 0.5)
    return errs, los


def stats(errs, los, state: bool):
    a = np.concatenate([e[l == state] for e, l in zip(errs, los)])
    if a.size == 0:
        return None
    out = {'n_reports': int(a.size),
           'az_abs_err_median_deg': float(np.median(np.abs(a))),
           'az_abs_err_p90_deg': float(np.percentile(np.abs(a), 90)),
           'az_err_mean_deg': float(a.mean())}
    for lag in (1, 4):
        x, y = [], []
        for e, l in zip(errs, los):
            ok = (l[:-lag] == state) & (l[lag:] == state)
            x.append(e[:-lag][ok])
            y.append(e[lag:][ok])
        out[f'az_err_lag{lag}_corr_pooled'] = float(np.corrcoef(np.concatenate(x), np.concatenate(y))[0, 1])
    return out


def main():
    parser = argparse.ArgumentParser(
        description='Azimuth error of the channel-estimated AoA by LOS state.',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""Examples:
  python aoa_est_error_by_los.py --data-dirs <mixed dataset> <uniform dataset> --out stats.json
  python aoa_est_error_by_los.py --data-dirs <dataset> --subdir aoa_est_8x4_c2 --out stats_c2.json""")
    parser.add_argument('--data-dirs', nargs='+', required=True)
    parser.add_argument('--subdir', default='aoa_est_8x4')
    parser.add_argument('--n-users', type=int, default=300)
    parser.add_argument('--out', required=True)
    args = parser.parse_args()

    result = {'note': 'Azimuth error of the channel-estimated AoA by real LOS state; lag correlations over '
                      'same-user report pairs both in that state, pooled over users. Datasets without '
                      'is_los count every report as NLOS.',
              'subdir': args.subdir, 'stats': {}}
    for d in args.data_dirs:
        dataset = Path(d)
        errs, los = load(dataset, args.subdir, args.n_users)
        result['stats'][dataset.name] = {'LOS': stats(errs, los, True), 'NLOS': stats(errs, los, False)}
        for k, v in result['stats'][dataset.name].items():
            if v:
                print(f"{dataset.name} {k}: n={v['n_reports']} median={v['az_abs_err_median_deg']:.1f} "
                      f"p90={v['az_abs_err_p90_deg']:.1f} lag1={v['az_err_lag1_corr_pooled']:.2f} "
                      f"lag4={v['az_err_lag4_corr_pooled']:.2f}")
    Path(args.out).write_text(json.dumps(result, indent=1))
    print(f'[OK] Saved: {args.out}')


if __name__ == '__main__':
    main()
