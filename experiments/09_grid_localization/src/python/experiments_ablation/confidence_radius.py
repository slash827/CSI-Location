"""
Per-report confidence radius for macro-cell localization, and whether history narrows it.

The position model is XGBoost (default), Random Forest, or the GRU (--model), with the
report's settings; the radius model is always an XGBoost quantile regression on the
tabular features of the same window, so the radius method is the same for every model.

A position estimate is reported with a radius that should contain the true position in a
chosen share of reports (default 90 %, "R90"), as satellite positioning reports one. Two
radii are compared, each at h = 0 (current report) and h = 5 (the report's history), on
users never seen in training:

  fixed     one radius per device group (multi- / single-antenna): the 90th percentile of
            the out-of-fold errors of the training users (split conformal by user)
  adaptive  a per-report radius: an XGBoost quantile regression (alpha = 0.9) of the error
            on the same features, scaled by a factor calibrated on out-of-fold training
            users so that 90 % of their errors fall inside (normalized conformal)

Out-of-fold errors come from a K-fold split of the training users by user, so that the
calibration errors are those of users the position model has not seen, as at test time.
The position model is trained on all training users, exactly as in
history_mechanism_followup.py, so its errors match the report's.

Reported per seed and group: MAE, coverage (share of test reports inside the radius),
mean and median radius, and the Spearman correlation between radius and error (whether
the adaptive radius follows the error); seed-paired h = 0 against h = 5 at the end.

Usage (from the repository root):
    E=experiments/09_grid_localization/src/python/experiments_ablation
    .venv/Scripts/python $E/confidence_radius.py --data-dir <dataset>
    .venv/Scripts/python $E/confidence_radius.py --data-dir <dataset> --seeds 42 1 7 13 99
"""
import argparse
import copy
import json
import sys
import time
from pathlib import Path

import numpy as np
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parent))
from history_mechanism_followup import DEFAULT_SEEDS, build_condition, keep_awake, paired, t_ci

CONDITIONS = ('snap', 'full')          # h = 0 and h = 5, as in the report
GROUPS = ('all', 'multi', 'single')


def radius_model(seed, alpha):
    from xgboost import XGBRegressor
    return XGBRegressor(objective='reg:quantileerror', quantile_alpha=alpha, n_estimators=100,
                        max_depth=4, learning_rate=0.1, subsample=0.8, colsample_bytree=0.8,
                        random_state=seed, n_jobs=-1, tree_method='hist')


def user_folds(uids, k, seed):
    """Fold index per sample, assigning whole users to folds."""
    users = np.unique(uids)
    rng = np.random.default_rng([seed, 9091])
    perm = rng.permutation(users)
    fold_of = {u: i % k for i, u in enumerate(perm)}
    return np.array([fold_of[u] for u in uids])


def conformal_quantile(scores, q):
    """Finite-sample conformal quantile: the ceil((n+1) q)-th smallest score."""
    s = np.sort(np.asarray(scores))
    n = len(s)
    k = min(n - 1, int(np.ceil((n + 1) * q)) - 1)
    return float(s[k])


def subset(ds, mask):
    """Shallow copy of a dataset restricted to the samples in mask (same order as flatten)."""
    new = copy.copy(ds)
    new.samples = [ds.samples[i] for i in np.flatnonzero(mask)]
    return new


def make_fitter(Z, name, F_tr, Y_tr, F_te, ds_tr, ds_te, uid_tr, ts, tm, seed, device):
    """fit_predict(train_mask, pred_mask or None) -> positions in metres (None = test set)."""
    if name in ('xgboost', 'random_forest'):
        def fit_predict(train_mask, pred_mask):
            m = Z.build_classical(name, seed)
            m.fit(F_tr[train_mask], Y_tr[train_mask])
            X = F_te if pred_mask is None else F_tr[pred_mask]
            return m.predict(X) * ts + tm
        return fit_predict
    import torch

    def fit_predict(train_mask, pred_mask):
        # early stopping on 10 % of the fitting users, held out by user, as in the report
        users = np.unique(uid_tr[train_mask])
        rng = np.random.default_rng([seed, 4242, len(users)])
        val_users = set(rng.choice(users, size=max(1, len(users) // 10), replace=False))
        is_val = np.isin(uid_tr, list(val_users))
        fit, val = train_mask & ~is_val, train_mask & is_val
        if fit.sum() % Z.BATCH_SIZE == 1:     # a last batch of one breaks BatchNorm in training
            fit[np.flatnonzero(fit)[-1]] = False
        target = ds_te if pred_mask is None else subset(ds_tr, pred_mask)
        torch.manual_seed(seed)
        np.random.seed(seed)
        net = Z.build_net(name, HISTORY)
        return Z.train_deep(net, subset(ds_tr, fit), target, ts, tm, device, name=name,
                            val_ds=subset(ds_tr, val))
    return fit_predict


HISTORY = 5


def run_condition(Z, fit_predict, F_tr, Y_tr, uid_tr, ant_tr, F_te, Y_te, ant_te, ts, tm, seed, k_folds, q):
    """Position model, out-of-fold errors, fixed and adaptive radii; test metrics per group."""
    true_tr = Y_tr * ts + tm
    true_te = Y_te * ts + tm
    folds = user_folds(uid_tr, k_folds, seed)

    # out-of-fold position errors of the training users
    oof_err = np.empty(len(Y_tr))
    for f in range(k_folds):
        tr, va = folds != f, folds == f
        oof_err[va] = np.linalg.norm(fit_predict(tr, va) - true_tr[va], axis=1)

    # out-of-fold radius predictions, for the normalized-conformal factor
    oof_rad = np.empty(len(Y_tr))
    for f in range(k_folds):
        tr, va = folds != f, folds == f
        r = radius_model(seed, q)
        r.fit(F_tr[tr], oof_err[tr])
        oof_rad[va] = np.maximum(r.predict(F_tr[va]), 0.5)

    # final models on all training users
    err_te = np.linalg.norm(fit_predict(np.ones(len(Y_tr), bool), None) - true_te, axis=1)
    rad_model = radius_model(seed, q)
    rad_model.fit(F_tr, oof_err)

    gmask_tr = {'multi': ant_tr > 1, 'single': ant_tr == 1}
    gmask_te = {'all': np.ones(len(err_te), bool), 'multi': ant_te > 1, 'single': ant_te == 1}
    # fixed radius per device group (the antenna count is known to the network)
    fixed = np.empty(len(err_te))
    fixed_r = {}
    for g, mtr in gmask_tr.items():
        fixed_r[g] = conformal_quantile(oof_err[mtr], q)
        fixed[gmask_te[g]] = fixed_r[g]
    # adaptive radius, scaled per device group so that a share q of out-of-fold errors fall inside
    raw_te = np.maximum(rad_model.predict(F_te), 0.5)
    adaptive = np.empty(len(err_te))
    scale = {}
    for g, mtr in gmask_tr.items():
        scale[g] = conformal_quantile(oof_err[mtr] / oof_rad[mtr], q)
        adaptive[gmask_te[g]] = scale[g] * raw_te[gmask_te[g]]

    out = {'fixed_radius_m': fixed_r, 'adaptive_scale': scale, 'groups': {}}
    for g, m in gmask_te.items():
        if not m.any():
            continue
        e = err_te[m]
        rec = {'n': int(m.sum()), 'mae': float(e.mean()), 'p90_err': float(np.percentile(e, 90))}
        for name, rad in (('fixed', fixed[m]), ('adaptive', adaptive[m])):
            rec[name] = {'coverage': float(np.mean(e <= rad)),
                         'mean_radius': float(rad.mean()),
                         'median_radius': float(np.median(rad)),
                         'spearman_radius_error': (float(stats.spearmanr(rad, e)[0])
                                                   if np.ptp(rad) > 0 else None)}
        out['groups'][g] = rec
    return out


def main():
    ap = argparse.ArgumentParser(
        description='Per-report confidence radius (R90) at h = 0 and h = 5, XGBoost.',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""Examples:
  python confidence_radius.py --data-dir results/grid_localization/grid_25x25/sim_data_300users_2026-07-25_11-46-11
  python confidence_radius.py --data-dir <dataset> --seeds 42 1 7 13 99 --quantile 0.9
""")
    ap.add_argument('--data-dir', required=True, help='dataset folder; no glob')
    ap.add_argument('--seeds', type=int, nargs='+', default=DEFAULT_SEEDS)
    ap.add_argument('--model', choices=['xgboost', 'random_forest', 'gru'], default='xgboost',
                    help='position model (default xgboost); the radius model is always an XGBoost quantile regression')
    ap.add_argument('--history', type=int, default=5)
    ap.add_argument('--quantile', type=float, default=0.9, help='target coverage of the radius (default 0.9)')
    ap.add_argument('--folds', type=int, default=5, help='user folds for the out-of-fold errors (default 5)')
    ap.add_argument('--aoa-source', choices=['geometric', 'est_multi', 'est_all'], default='geometric',
                    help='angle as in history_mechanism_followup.py (default: geometric + 4 deg noise + 5 deg codebook)')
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
        raise SystemExit(f'dataset not found: {data_dir}')
    h = args.history
    global HISTORY
    HISTORY = h
    tag = ('' if args.model == 'xgboost' else f'{args.model}_') +           ('' if args.aoa_source == 'geometric' else f'aoa{args.aoa_source}_')
    run_ts = time.strftime('%Y-%m-%d_%H-%M-%S')
    out_dir = (PROJECT_ROOT / 'results' / 'notebook_experiments' / 'multi_user_poc'
               / f'confidence_radius_q{args.quantile:g}_{tag}{data_dir.name}_{run_ts}')
    out_dir.mkdir(parents=True, exist_ok=False)
    bs_pos = np.array(_read_bs_position_3d(data_dir))
    device = Z.get_device() if args.model == 'gru' else None
    log(f'dataset={data_dir.name} | model={args.model} | h={h} | {len(args.seeds)} seeds | q={args.quantile} | folds={args.folds}')

    per_seed = {c: [] for c in CONDITIONS}
    t0 = time.time()
    for seed in args.seeds:
        ts0 = time.time()
        df, _, _ = load_and_prepare_data(data_dir, bs_pos, seed=seed, single_ant_ratio=Z.SINGLE_ANT_RATIO,
                                         aoa_source=args.aoa_source)
        df, _, _ = make_unseen_user_split(df, Z.TRAIN_RATIO, seed)
        tr, te = Z.make_datasets(df[df.split == 'train'], df[df.split == 'test'], h)
        X_tr, Y_tr, uid_tr, _, ant_tr = Z.flatten(tr)
        X_te, Y_te, _, _, ant_te = Z.flatten(te)
        for cond in CONDITIONS:
            F_tr = build_condition(cond, X_tr, h, seed, 0)
            F_te = build_condition(cond, X_te, h, seed, 1)
            ds_tr = ds_te = None
            if args.model == 'gru':   # the window with history removed as in history_mechanism_deep.py
                from history_mechanism_deep import conditioned
                ds_tr, ds_te = conditioned(tr, cond), conditioned(te, cond)
            fp = make_fitter(Z, args.model, F_tr, Y_tr, F_te, ds_tr, ds_te, uid_tr,
                             tr.targ_std, tr.targ_mean, seed, device)
            res = run_condition(Z, fp, F_tr, Y_tr, uid_tr, ant_tr, F_te, Y_te, ant_te,
                                tr.targ_std, tr.targ_mean, seed, args.folds, args.quantile)
            per_seed[cond].append({'seed': seed, **res})
            g = res['groups']['multi']
            log(f'  seed {seed:3d} {cond:5s} multi MAE {g["mae"]:6.2f} | fixed R {g["fixed"]["mean_radius"]:6.2f} '
                f'cov {100 * g["fixed"]["coverage"]:5.1f} % | adaptive R {g["adaptive"]["mean_radius"]:6.2f} '
                f'cov {100 * g["adaptive"]["coverage"]:5.1f} % rho {g["adaptive"]["spearman_radius_error"]:.2f}')
        log(f'  seed {seed} done in {time.time() - ts0:.0f}s')

    summary = {}
    log('=' * 84)
    for g in GROUPS:
        summary[g] = {}
        for cond in CONDITIONS:
            recs = [r['groups'][g] for r in per_seed[cond] if g in r['groups']]
            summary[g][cond] = {
                'mae': t_ci([r['mae'] for r in recs])[0],
                **{f'{k}_{m}': t_ci([r[k][m] for r in recs])[0]
                   for k in ('fixed', 'adaptive') for m in ('coverage', 'mean_radius', 'median_radius')},
                'adaptive_spearman': t_ci([r['adaptive']['spearman_radius_error'] for r in recs])[0],
            }
        # seed-paired narrowing of the radius from h = 0 to h = 5 (positive = narrower with history)
        for k in ('fixed', 'adaptive'):
            base = [r['groups'][g][k]['mean_radius'] if g in r['groups'] else None for r in per_seed['snap']]
            hist = [r['groups'][g][k]['mean_radius'] if g in r['groups'] else None for r in per_seed['full']]
            summary[g][f'{k}_radius_narrowing'] = paired(base, hist)
        s = summary[g]
        log(f'{g:6s} h0: MAE {s["snap"]["mae"]:.2f}, fixed R {s["snap"]["fixed_mean_radius"]:.2f} '
            f'({100 * s["snap"]["fixed_coverage"]:.1f} %), adaptive R {s["snap"]["adaptive_mean_radius"]:.2f} '
            f'({100 * s["snap"]["adaptive_coverage"]:.1f} %) | h5: MAE {s["full"]["mae"]:.2f}, fixed R '
            f'{s["full"]["fixed_mean_radius"]:.2f} ({100 * s["full"]["fixed_coverage"]:.1f} %), adaptive R '
            f'{s["full"]["adaptive_mean_radius"]:.2f} ({100 * s["full"]["adaptive_coverage"]:.1f} %)')
        for k in ('fixed', 'adaptive'):
            p = s[f'{k}_radius_narrowing']
            if p:
                log(f'        {k} radius narrower with history by {p["gain_mean_m"]:+.2f} +/- '
                    f'{p["gain_t95_m"] or float("nan"):.2f} m ({p["n_positive"]}/{p["n_pairs"]} seeds)')

    results = {'meta': {'dataset': data_dir.name, 'h': h, 'seeds': args.seeds, 'quantile': args.quantile,
                        'folds': args.folds, 'aoa_source': args.aoa_source, 'model': f'{args.model} (report settings)',
                        'radius_model': 'XGBRegressor reg:quantileerror, 100 trees, depth 4, lr 0.1',
                        'conditions': {'snap': 'h = 0', 'full': f'h = {h}'},
                        'wall_time_sec': round(time.time() - t0, 1)},
               'summary': summary, 'per_seed': per_seed}
    out = out_dir / 'confidence_radius_summary.json'
    out.write_text(json.dumps(results, indent=1), encoding='utf-8')
    log(f'[OK] saved -> {out}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
