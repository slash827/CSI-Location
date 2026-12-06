"""Azimuth error of the dense channel-estimated AoA (K samples per report).

Reads <dataset>/<subdir>/user<uid>_aoa_est.mat with aoa_az_est_dense (n x K, oldest sample
first; written by run_bs_aoa_from_dataset.m with AOA_DENSE = K) and the report positions from
<dataset>/mat_files/user<uid>_ne_bs_25x25.mat. The sample positions are rebuilt exactly as in
the runner (K evenly spaced points on the step from the previous report, the last at the report;
the first report of a walk extrapolates backwards), and the geometric azimuth of each is
atan2d(dx, dy) toward the BS, the dataset's convention.

Reported, pooled over the multi-antenna users of each dataset:
  - the median and 90th percentile of the absolute azimuth error of single samples;
  - the correlation of the error between samples 1 .. K-1 apart on the same step;
  - the error of the within-step change (last sample minus first), i.e. how well the
    angle change along a step is measured compared with the angle itself.
"""
import argparse
import json
from pathlib import Path

import numpy as np
import scipy.io as sio

BS_XY = (116.0, 116.0)


def wrap(a):
    return (a + 180.0) % 360.0 - 180.0


def user_errors(dataset: Path, subdir: str, uid: int):
    e = sio.loadmat(dataset / subdir / f'user{uid}_aoa_est.mat')
    m = sio.loadmat(dataset / 'mat_files' / f'user{uid}_ne_bs_25x25.mat', squeeze_me=True,
                    struct_as_record=False)
    if 'aoa_az_est_dense' not in e:
        raise ValueError(f'user {uid}: no dense estimate in {subdir}')
    if int(m['device_profile'].n_antennas) <= 1:
        return None
    est = e['aoa_az_est_dense']                                # n x K
    n, K = est.shape
    x, y = np.atleast_1d(m['x_pos']).astype(float), np.atleast_1d(m['y_pos']).astype(float)
    if x.size != n:
        raise ValueError(f'user {uid}: {x.size} positions for {n} estimates')
    px = np.r_[2 * x[0] - x[min(1, n - 1)], x[:-1]]
    py = np.r_[2 * y[0] - y[min(1, n - 1)], y[:-1]]
    frac = np.arange(K - 1, -1, -1) / K                        # oldest first, 0 at the report
    X = x[:, None] - (x - px)[:, None] * frac[None, :]
    Y = y[:, None] - (y - py)[:, None] * frac[None, :]
    geo = np.degrees(np.arctan2(BS_XY[0] - X, BS_XY[1] - Y))
    return wrap(est - geo), wrap(geo[:, -1] - geo[:, 0]), wrap(est[:, -1] - est[:, 0])


def summarise(dataset: Path, subdir: str, n_users: int):
    errs, dgeo, dest = [], [], []
    for u in range(1, n_users + 1):
        r = user_errors(dataset, subdir, u)
        if r is None:
            continue
        errs.append(r[0])
        dgeo.append(r[1])
        dest.append(r[2])
    E = np.concatenate(errs)                                   # reports x K
    K = E.shape[1]
    dg, de = np.concatenate(dgeo), np.concatenate(dest)
    out = {'n_users': len(errs), 'n_reports': int(E.shape[0]), 'samples_per_report': K,
           'az_abs_err_median_deg': float(np.median(np.abs(E))),
           'az_abs_err_p90_deg': float(np.percentile(np.abs(E), 90)),
           'az_err_corr_by_sample_lag': {}}
    for lag in range(1, K):
        a = E[:, :-lag].ravel()
        b = E[:, lag:].ravel()
        out['az_err_corr_by_sample_lag'][str(lag)] = float(np.corrcoef(a, b)[0, 1])
    d_err = wrap(de - dg)
    out['step_change_geo_abs_median_deg'] = float(np.median(np.abs(dg)))
    out['step_change_err_abs_median_deg'] = float(np.median(np.abs(d_err)))
    out['step_change_err_abs_p90_deg'] = float(np.percentile(np.abs(d_err), 90))
    return out


def main():
    parser = argparse.ArgumentParser(
        description='Azimuth error of the dense channel-estimated AoA.',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""Examples:
  python aoa_dense_error.py --data-dirs <mixed dataset> <uniform dataset> --out dense_error.json""")
    parser.add_argument('--data-dirs', nargs='+', required=True)
    parser.add_argument('--subdir', default='aoa_est_8x4_d5')
    parser.add_argument('--users', type=int, default=300)
    parser.add_argument('--out', required=True)
    args = parser.parse_args()
    res = {'subdir': args.subdir, 'datasets': {}}
    for d in args.data_dirs:
        p = Path(d)
        if not p.is_dir():
            raise FileNotFoundError(f'Dataset not found: {p}')
        res['datasets'][p.name] = summarise(p, args.subdir, args.users)
        print(p.name, json.dumps(res['datasets'][p.name], indent=1))
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out).write_text(json.dumps(res, indent=1), encoding='utf-8')
    print(f'[OK] saved {args.out}')


if __name__ == '__main__':
    main()
