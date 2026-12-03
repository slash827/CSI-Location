"""Classical (non-learned) localization baselines for the macro cell.

The learned models of the report are compared here with geometric estimators
that use the same reports and the same test users:

  geo_snap    current azimuth and elevation; range from the elevation and the
              known BS and UE heights, r = (z_BS - h_UE) / tan(el)
  geo_mean    the same from the window of h+1 reports: circular mean of the
              azimuth, mean of tan(el) (averaging in tan space keeps the range
              finite when single elevations are quantized to zero)
  ekf         constant-velocity extended Kalman filter over the whole walk,
              measuring azimuth and elevation; its process noise is tuned on
              training users only. This is the causal tracking baseline.

With --ta-step a synthetic NR timing advance (bin centre of the true 2D range,
as in history_mechanism_followup.ta_of) replaces the elevation as the range
source (geo_snap_ta, geo_mean_ta) or is added to the EKF measurement (ekf_ta).
This is the classical enhanced cell ID method: angle plus timing advance.

Only multi-antenna devices are scored: single-antenna devices report no angle,
so a geometric estimator has no bearing for them.

Angle conventions of the datasets (checked against noise-free data):
  aoa_azimuth   = atan2d(-dx, -dy), (dx, dy) = UE - BS
  aoa_elevation = atan2d(z_BS - h_UE, r)

Test users, seeds and windows match history_mechanism_followup.py, so the
errors are paired with its XGBoost / Random Forest results per seed.

Examples:
  python classical_baseline.py --data-dir results/grid_localization/grid_25x25/sim_data_300users_2026-07-25_11-46-11
  python classical_baseline.py --data-dir <dir> --ta-step 39.04 --seeds 42 1 7
"""
import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from history_mechanism_followup import DEFAULT_SEEDS, keep_awake, t_ci, ta_of

R_MIN = 5.0                        # lower clip of range estimates (m)
R_MAX = 250.0                      # upper clip (m); reset per seed to the largest training-user range
V_MAX = 20.0                       # EKF speed limit (m/s); the fastest simulated users move at 15 m/s
Q_GRID = [1e-4, 3e-4, 1e-3, 3e-3, 0.01, 0.03, 0.1, 0.3, 1.0]   # EKF white-acceleration PSD candidates (m^2/s^3)
N_TUNE_USERS = 40                  # training users used to tune the EKF process noise


# ── geometry ──────────────────────────────────────────────────────────────────
def pos_from(az_deg, r):
    """Position relative to the BS from the dataset azimuth and a 2D range."""
    a = np.radians(az_deg)
    return np.column_stack([-r * np.sin(a), -r * np.cos(a)])


def range_from_tan(tan_el, dz):
    with np.errstate(divide='ignore', invalid='ignore'):
        r = dz / tan_el
    return np.clip(np.where(np.isfinite(r) & (r > 0), r, R_MAX), R_MIN, R_MAX)


def circ_mean_deg(a, axis=-1):
    s = np.sin(np.radians(a)).mean(axis=axis)
    c = np.cos(np.radians(a)).mean(axis=axis)
    return np.degrees(np.arctan2(s, c))


# ── extended Kalman filter ────────────────────────────────────────────────────
def run_ekf(az, el, dz, dt, q, sig_ang_deg, ta=None, sig_ta=None):
    """Constant-velocity EKF over one walk. Returns [n, 2] filtered positions.

    State (x, y, vx, vy) relative to the BS; measurements azimuth and
    elevation in radians, and optionally the timing-advance range in metres.
    """
    n = len(az)
    out = np.empty((n, 2))
    sa = np.radians(sig_ang_deg)
    r0 = range_from_tan(np.tan(np.radians(el[:1])), dz[:1]) if ta is None else ta[:1]
    x = np.r_[pos_from(az[:1], r0)[0], 0.0, 0.0]
    P = np.diag([60.0 ** 2, 60.0 ** 2, 5.0 ** 2, 5.0 ** 2])
    use_ta = ta is not None
    R = np.diag([sa ** 2, sa ** 2] + ([sig_ta ** 2] if use_ta else []))
    for k in range(n):
        if k > 0:
            t = max(float(dt[k]), 1e-3)
            F = np.eye(4); F[0, 2] = F[1, 3] = t
            Qb = q * np.array([[t ** 3 / 3, t ** 2 / 2], [t ** 2 / 2, t]])
            Q = np.zeros((4, 4))
            Q[np.ix_([0, 2], [0, 2])] = Qb
            Q[np.ix_([1, 3], [1, 3])] = Qb
            x = F @ x
            P = F @ P @ F.T + Q
        px, py = x[0], x[1]
        r2 = max(px * px + py * py, 1.0)
        r = np.sqrt(r2)
        # predicted measurements
        h_az = np.arctan2(-px, -py)
        h_el = np.arctan2(dz[k], r)
        # Jacobians
        d_az = np.array([py / r2, -px / r2])            # d atan2(-px,-py)
        g = -dz[k] / (r2 + dz[k] ** 2)                    # d atan2(dz, r) / dr
        d_el = g * np.array([px / r, py / r])
        rows = [d_az, d_el]
        z = [np.radians(az[k]), np.radians(el[k])]
        hz = [h_az, h_el]
        if use_ta:
            rows.append(np.array([px / r, py / r])); z.append(ta[k]); hz.append(r)
        H = np.zeros((len(rows), 4)); H[:, :2] = np.array(rows)
        y = np.array(z) - np.array(hz)
        y[0] = (y[0] + np.pi) % (2 * np.pi) - np.pi
        S = H @ P @ H.T + R
        K = P @ H.T @ np.linalg.inv(S)
        x = x + K @ y
        P = (np.eye(4) - K @ H) @ P
        # keep the state inside the cell: range clip and a speed limit
        rr = np.hypot(x[0], x[1])
        if rr > R_MAX or rr < R_MIN:
            x[:2] *= np.clip(rr, R_MIN, R_MAX) / max(rr, 1e-6)
        sp = np.hypot(x[2], x[3])
        if sp > V_MAX:
            x[2:] *= V_MAX / sp
        out[k] = x[:2]
    return out


# ── main ──────────────────────────────────────────────────────────────────────
def main():
    ap = argparse.ArgumentParser(
        description='Classical geometric and Kalman-filter baselines for the macro cell.',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""Examples:
  python classical_baseline.py --data-dir results/grid_localization/grid_25x25/sim_data_300users_2026-07-25_11-46-11
  python classical_baseline.py --data-dir <dir> --ta-step 39.04""")
    ap.add_argument('--data-dir', required=True)
    ap.add_argument('--seeds', type=int, nargs='+', default=DEFAULT_SEEDS)
    ap.add_argument('--history', type=int, default=5, help='window length h (reports before the current one)')
    ap.add_argument('--aoa-noise-std', type=float, default=4.0, help='AoA noise std (deg)')
    ap.add_argument('--aoa-quant-step', type=float, default=5.0, help='AoA quantization step (deg)')
    ap.add_argument('--ta-step', type=float, default=None,
                    help='timing-advance range step (m), e.g. 39.04 for NR at 30 kHz SCS; off by default')
    ap.add_argument('--single-ant-ratio', type=float, default=0.15)
    args = ap.parse_args()

    keep_awake()
    import model_zoo as Z
    from model_zoo import PROJECT_ROOT, log
    from pipelines.multi_user_pipeline_regression import _read_bs_position_3d
    from pipelines.multi_user_200_pipeline import make_unseen_user_split
    from utils.csi_dataset import load_and_prepare_data

    data_dir = Path(args.data_dir)
    if not data_dir.is_absolute():
        data_dir = PROJECT_ROOT / data_dir
    if not data_dir.is_dir():
        raise FileNotFoundError(f'Simulation data not found: {data_dir}')
    h = args.history
    bs = np.array(_read_bs_position_3d(data_dir))
    sig_ang = float(np.hypot(args.aoa_noise_std, args.aoa_quant_step / np.sqrt(12)))
    use_ta = args.ta_step is not None
    sig_ta = args.ta_step / np.sqrt(12) if use_ta else None
    methods = ['geo_snap', 'geo_mean', 'ekf'] + (['geo_snap_ta', 'geo_mean_ta', 'ekf_ta'] if use_ta else [])

    tag = ('' if (args.aoa_noise_std, args.aoa_quant_step) == (4.0, 5.0)
           else f'aoa{args.aoa_noise_std:g}n{args.aoa_quant_step:g}q_') + (f'ta{args.ta_step:g}_' if use_ta else '')
    out_dir = (PROJECT_ROOT / 'results' / 'notebook_experiments' / 'multi_user_poc'
               / f'classical_baseline_{tag}{data_dir.name}_{time.strftime("%Y-%m-%d_%H-%M-%S")}')
    out_dir.mkdir(parents=True, exist_ok=True)
    log(f'dataset={data_dir.name} | h={h} | {len(args.seeds)} seeds | sigma_angle={sig_ang:.2f} deg | ta={args.ta_step}')

    timing = {}
    per_seed = []
    for seed in args.seeds:
        t0 = time.time()
        df, _, _ = load_and_prepare_data(data_dir, bs, seed=seed, single_ant_ratio=args.single_ant_ratio,
                                         aoa_noise_std_deg=args.aoa_noise_std,
                                         aoa_quant_step_deg=args.aoa_quant_step)
        df, _, _ = make_unseen_user_split(df, Z.TRAIN_RATIO, seed)
        df = df[df.n_antennas > 1].sort_values(['user_id', 'step_index'])
        df = df.assign(dz=bs[2] - df.ue_height,
                       r_true=np.hypot(df.target_x, df.target_y))
        if use_ta:
            df['ta'] = ta_of(df.r_true.values, args.ta_step)
        global R_MAX
        R_MAX = float(df[df.split == 'train'].r_true.max())

        # tune the EKF process noise on training users only
        rng = np.random.RandomState(seed + 3000)
        tr_users = df[df.split == 'train'].user_id.unique()
        tune = rng.choice(tr_users, size=min(N_TUNE_USERS, len(tr_users)), replace=False)
        best_q = {}
        for name, with_ta in [('ekf', False)] + ([('ekf_ta', True)] if use_ta else []):
            scores = []
            for q in Q_GRID:
                errs = []
                for u in tune:
                    w = df[df.user_id == u]
                    est = run_ekf(w.aoa_azimuth.values, w.aoa_elevation.values, w.dz.values, w.delta_t.values,
                                  q, sig_ang, w.ta.values if with_ta else None, sig_ta)
                    errs.append(np.hypot(*(est - w[['target_x', 'target_y']].values).T)[h:])
                scores.append(np.concatenate(errs).mean())
            best_q[name] = Q_GRID[int(np.argmin(scores))]

        errs = {m: [] for m in methods}
        for u, w in df[df.split == 'test'].groupby('user_id'):
            if len(w) < h + 1:
                continue
            true = w[['target_x', 'target_y']].values[h:]
            az, el, dz = w.aoa_azimuth.values, w.aoa_elevation.values, w.dz.values
            az_win = np.lib.stride_tricks.sliding_window_view(az, h + 1)
            tan_win = np.tan(np.radians(np.lib.stride_tricks.sliding_window_view(el, h + 1)))
            est = {'geo_snap': pos_from(az[h:], range_from_tan(np.tan(np.radians(el[h:])), dz[h:])),
                   'geo_mean': pos_from(circ_mean_deg(az_win), range_from_tan(tan_win.mean(axis=1), dz[h:])),
                   'ekf': run_ekf(az, el, dz, w.delta_t.values, best_q['ekf'], sig_ang)[h:]}
            if use_ta:
                ta = w.ta.values
                est['geo_snap_ta'] = pos_from(az[h:], ta[h:])
                est['geo_mean_ta'] = pos_from(circ_mean_deg(az_win),
                                              np.lib.stride_tricks.sliding_window_view(ta, h + 1).mean(axis=1))
                est['ekf_ta'] = run_ekf(az, el, dz, w.delta_t.values, best_q['ekf_ta'], sig_ang, ta, sig_ta)[h:]
            for m in methods:
                errs[m].append(np.hypot(*(est[m] - true).T))
        rec = {'seed': seed, 'best_q': best_q, 'r_max': R_MAX,
               'n_test_users': int(df[df.split == 'test'].user_id.nunique()),
               'mae_multi': {m: float(np.concatenate(errs[m]).mean()) for m in methods}}
        per_seed.append(rec)
        timing[seed] = round(time.time() - t0, 1)
        log(f'seed {seed:>3} | ' + ' | '.join(f'{m} {v:6.2f}' for m, v in rec['mae_multi'].items())
            + f' | q={best_q} | {timing[seed]:.0f}s')

    summary = {}
    for m in methods:
        vals = [r['mae_multi'][m] for r in per_seed]
        mean, half, _ = t_ci(vals)
        summary[m] = {'mae_mean': mean, 'mae_t95': half, 'n_seeds': len(vals)}
    log('summary (multi-antenna MAE, m, 95 % Student-t):')
    for m, s in summary.items():
        log(f'  {m:<12} {s["mae_mean"]:6.2f} +/- {s["mae_t95"]:.2f}')
    meta = {'data_dir': str(data_dir), 'history': h, 'seeds': args.seeds, 'aoa_noise_std_deg': args.aoa_noise_std,
            'aoa_quant_step_deg': args.aoa_quant_step, 'ta_step_m': args.ta_step, 'sigma_angle_deg': sig_ang,
            'q_grid': Q_GRID, 'n_tune_users': N_TUNE_USERS, 'r_min_m': R_MIN, 'timing_sec': timing}
    out = out_dir / 'classical_baseline_summary.json'
    out.write_text(json.dumps({'meta': meta, 'summary': summary, 'per_seed': per_seed}, indent=2), encoding='utf-8')
    log(f'[OK] saved -> {out}')


if __name__ == '__main__':
    main()
