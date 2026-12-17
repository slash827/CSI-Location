"""
Re-tune the 25x25 tree models at each history depth (review item 1.10).

Question: the 25x25 trees use one parameter set, tuned at h = 3, at every depth. Does re-tuning at each depth
change the errors, and with them the best snapshot model and the history gain of Table III? This repeats, for the
25x25 runs, the macro-cell check of Table XVIII (xgb_per_h_retune.py, rf_per_h_retune.py), with the same search
spaces and number of trials.

Protocol: data, split and features as regression25_sequence.py (fixed 4 degree AoA noise, chronological 80/20
split per user, first 30 % of each user's training split). Tuning uses only the training rows: Optuna TPE, each
trial fitted on the training rows minus the validation block (last 10 % of each user's training rows) and scored
by the mean 3D error on that block. The best parameters are then refitted on all training rows and scored once on
the test rows, as the trees of record were. Results are saved after every configuration; a rerun skips the
configurations already in the CSV.

Usage (from the repository root):
    .venv/Scripts/python experiments/09_grid_localization/src/python/experiments_ablation/regression25_retune.py \\
        --data-dir results/grid_localization/grid_25x25/sim_data_ne_bs_2026-10-15_09-40-11 \\
        --out-dir results/table3_retune_2026_12/umilos --models xgboost --history 0 3 7 15
    ... --models rf --history 0 3      # Random Forest at the depths it is affordable
"""
import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[5]
sys.path.insert(0, str(PROJECT_ROOT / 'experiments' / '09_grid_localization' / 'src' / 'python'))

import pipelines.multi_user_pipeline_regression as reg  # noqa: E402

EXPERIMENTS = {'BASE': False, 'BASE_A': True}   # name -> include AoA
SEED = 42


def log(m):
    print(f'[{time.strftime("%H:%M:%S")}] {m}', flush=True)


def suggest_params(trial, kind):
    """Search spaces of the macro-cell re-tune (xgb_per_h_retune.py, rf_per_h_retune.py)."""
    if kind == 'xgboost':
        return dict(n_estimators=trial.suggest_int('n_estimators', 50, 600, step=50),
                    max_depth=trial.suggest_int('max_depth', 3, 12),
                    learning_rate=trial.suggest_float('learning_rate', 0.01, 0.3, log=True),
                    subsample=trial.suggest_float('subsample', 0.5, 1.0),
                    colsample_bytree=trial.suggest_float('colsample_bytree', 0.5, 1.0),
                    min_child_weight=trial.suggest_int('min_child_weight', 1, 20),
                    reg_lambda=trial.suggest_float('reg_lambda', 1e-3, 20.0, log=True),
                    reg_alpha=trial.suggest_float('reg_alpha', 1e-4, 5.0, log=True))
    if kind == 'rf':
        return dict(n_estimators=trial.suggest_int('n_estimators', 100, 400, step=50),
                    max_depth=trial.suggest_int('max_depth', 8, 32),
                    min_samples_leaf=trial.suggest_int('min_samples_leaf', 1, 20),
                    min_samples_split=trial.suggest_int('min_samples_split', 2, 20),
                    max_features=trial.suggest_categorical('max_features', ['sqrt', 0.5, 1.0]))
    raise ValueError(f'Unknown model: {kind}')


def make_model(kind, params, n_jobs):
    """The pipeline's model with `params` in place of the tuned set."""
    reg.TUNED_PARAMS.clear()
    reg.TUNED_PARAMS[kind] = dict(params, random_state=SEED)
    reg.N_JOBS = n_jobs
    return reg.get_model(kind)


def mean_error(model, X, Y):
    return float(np.linalg.norm(model.predict(X) - Y, axis=1).mean())


def main():
    ap = argparse.ArgumentParser(
        description='Re-tune the 25x25 tree models at each history depth on a validation block.',
        formatter_class=argparse.RawDescriptionHelpFormatter, epilog=__doc__.split('Usage')[1])
    ap.add_argument('--data-dir', required=True)
    ap.add_argument('--out-dir', required=True)
    ap.add_argument('--models', nargs='+', default=['xgboost'], choices=['xgboost', 'rf'])
    ap.add_argument('--history', nargs='+', type=int, default=[0, 3, 7, 15])
    ap.add_argument('--experiments', nargs='+', default=['BASE', 'BASE_A'], choices=list(EXPERIMENTS))
    ap.add_argument('--trials', type=int, default=20, help='Optuna trials per configuration (the macro check used 20)')
    ap.add_argument('--subsample', type=float, default=0.3)
    ap.add_argument('--n-jobs', type=int, default=6)
    args = ap.parse_args()

    import optuna
    optuna.logging.set_verbosity(optuna.logging.WARNING)

    data_dir, out = Path(args.data_dir), Path(args.out_dir)
    if not data_dir.exists():
        raise FileNotFoundError(f'Simulation data not found: {data_dir}')
    out.mkdir(parents=True, exist_ok=True)
    csv_path, params_path = out / 'retune.csv', out / 'best_params.json'
    rows = pd.read_csv(csv_path).to_dict('records') if csv_path.exists() else []
    best_params = json.loads(params_path.read_text()) if params_path.exists() else {}
    done = {(r['model'], r['experiment'], int(r['h'])) for r in rows}
    (out / 'config.json').write_text(json.dumps(vars(args), indent=2))

    df = reg.load_all_users(data_dir, sinr_dependent_aoa=False)
    bs_pos = np.array(reg._read_bs_position_3d(data_dir))
    delta = np.column_stack([df['x_pos'], df['y_pos'], df['ue_height']]) - bs_pos
    df['target_x'], df['target_y'], df['target_z'] = delta[:, 0], delta[:, 1], delta[:, 2]
    df = reg.make_split(df, test_ratio=0.2)
    keep = []
    for uid in df['user_id'].unique():
        tr = df[(df['user_id'] == uid) & (df['split'] == 'train')].sort_values('step_index')
        keep.append(tr.index[:int(len(tr) * args.subsample)])
    df = df.loc[np.concatenate(keep + [df[df['split'] == 'test'].index])].reset_index(drop=True)
    log(f'rows {len(df):,}; {args.trials} trials per configuration')

    targets = ['target_x', 'target_y', 'target_z']
    for kind in args.models:
        for h in args.history:
            for exp in args.experiments:
                if (kind, exp, h) in done:
                    log(f'{kind} {exp} h={h}: already in {csv_path.name}, skipped')
                    continue
                t0 = time.time()
                aoa = EXPERIMENTS[exp]
                feat = reg.build_history_features(df, h, include_aoa=aoa).sort_values(['user_id', 'step_index'])
                is_test = (feat['split'] == 'test').values
                tr_all = feat[~is_test]
                val_idx = np.concatenate([g.index[int(len(g) * 0.9):] for _, g in tr_all.groupby('user_id')])
                is_val = feat.index.isin(val_idx)
                is_fit = ~is_test & ~is_val
                X = feat[reg.get_feature_cols(h, include_aoa=aoa)].values.astype(np.float32)
                if kind == 'rf':   # as in the pipeline: RF gets zeros, XGBoost keeps NaN natively
                    X = np.nan_to_num(X, nan=0.0)
                Y = feat[targets].values.astype(np.float32)

                def objective(trial):
                    m = make_model(kind, suggest_params(trial, kind), args.n_jobs)
                    m.fit(X[is_fit], Y[is_fit])
                    return mean_error(m, X[is_val], Y[is_val])

                study = optuna.create_study(direction='minimize', sampler=optuna.samplers.TPESampler(seed=SEED))
                study.optimize(objective, n_trials=args.trials, show_progress_bar=False)
                m = make_model(kind, study.best_params, args.n_jobs)
                m.fit(X[~is_test], Y[~is_test])
                err = np.linalg.norm(m.predict(X[is_test]) - Y[is_test], axis=1)
                rows.append({'model': kind, 'experiment': exp, 'h': h, 'val_mae_m': round(study.best_value, 4),
                             'mae_m': round(float(err.mean()), 4), 'median_m': round(float(np.median(err)), 4),
                             'n_test': int(is_test.sum()), 'trials': args.trials,
                             'seconds': round(time.time() - t0, 1)})
                best_params[f'{kind}/{exp}/h{h}'] = study.best_params
                pd.DataFrame(rows).to_csv(csv_path, index=False)
                params_path.write_text(json.dumps(best_params, indent=2))
                log(f'{kind} {exp} h={h}: re-tuned MAE {err.mean():.3f} m (best val {study.best_value:.3f}, '
                    f'{time.time() - t0:.0f}s)')
    log(f'[OK] Results saved to: {csv_path}')


if __name__ == '__main__':
    main()
