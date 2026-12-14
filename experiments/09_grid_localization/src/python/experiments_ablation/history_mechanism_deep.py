"""
History-mechanism diagnostic for the neural families.

history_mechanism_diagnostic.py answers "which channels carry the history
gain" for the classical models only. This runs the same question on the four
neural families, so the answer no longer has to be inferred for them. The AoA
impairment can be changed with the same options as
history_mechanism_followup.py, to test whether the neural gain is also the
averaging of per-report AoA error.

A network needs a fixed [13 x (h+1)] input, so a condition cannot drop
columns. Instead, every channel that is NOT allowed its history is held at its
current value across the whole window: it then carries no information about
earlier steps. All conditions share the same windows and the same users.

    condition    channels that keep their real h+1 steps
    snap         none (every channel constant at its current value)
    rss_hist     rss, sinr, d_rss, delta_t
    angle_hist   sin/cos az/el, d_az, delta_t
    ray_hist     ray_x, ray_y, d_ray_x, d_ray_y, delta_t
    angle_mean   none; the angle channels are constant at their window mean
    full         all

With --dense-seq (estimated angle with K samples per report, folder
aoa_est_8x4_d<K>), the window becomes a sequence of (h+1) x K steps: the angle
channels take each of the K samples on the step into a report, oldest first,
and the other channels repeat the report's value. Conditions then are

    snap         as above (the per-report window, every channel constant)
    full         as above (the per-report window, h+1 steps, sample at the report)
    snap_dense   dense window; only the angle channels of the current report's
                 K samples keep their real values, everything else is constant
    full_dense   dense window, all channels real

Protocol is train_deep from model_zoo. With --val-frac 0 (the original runs) the
checkpoint is selected on test MAE, identically for every condition; with
--val-frac > 0 it is selected on that share of the training users, held out by user.

Usage (from the repository root):
    E=experiments/09_grid_localization/src/python/experiments_ablation
    .venv/Scripts/python $E/history_mechanism_deep.py --data-dir <dataset>
"""
import argparse
import copy
import json
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import history_mechanism_diagnostic as D
from history_mechanism_diagnostic import ANGLE_SIDE, RAY_SIDE, RSS_SIDE, SIGNAL_COLS, TIME_SIDE
from history_mechanism_followup import keep_awake, paired, prepare_correlated

BASELINE = 'snap'
KEEP = {
    'snap': [],
    'rss_hist': RSS_SIDE + TIME_SIDE,
    'angle_hist': ANGLE_SIDE + TIME_SIDE,
    'ray_hist': RAY_SIDE + TIME_SIDE,
    'angle_mean': [],
    'full': SIGNAL_COLS,
}
DENSE_CONDITIONS = ('snap', 'full', 'snap_dense', 'full_dense')


def hold_current(seq, keep, mean_of=()):
    """Copy of a [n_channels, L] window with history removed from some channels.

    Channels in `keep` are untouched. Channels in `mean_of` become constant at
    their window mean. Every other channel becomes constant at its current
    (last) value.
    """
    out = seq.copy()
    for c in range(seq.shape[0]):
        # rows past SIGNAL_COLS are extra inputs (the mask-aware CNN's validity
        # flag); they are constant per user, so holding them changes nothing
        name = SIGNAL_COLS[c] if c < len(SIGNAL_COLS) else None
        if name in keep:
            continue
        out[c, :] = seq[c].mean() if name in mean_of else seq[c, -1]
    return out


def dense_dataset(base, df, h, dz, de):
    """Dense copy of `base`: [n_channels, (h+1) * K] windows built from the K angle samples.

    One shadow dataset per sample k (the angle replaced by sample k, derived
    features recomputed, normalised with base's statistics) gives the window
    of sample k; the K windows are interleaved so that time runs report by
    report and, within a report, from the oldest sample to the report itself.
    """
    from utils.csi_dataset import DerivedCSI1DDataset, build_derived_features
    stats = dict(sig_mean=base.sig_mean, sig_std=base.sig_std, stat_mean=base.stat_mean,
                 stat_std=base.stat_std, targ_mean=base.targ_mean, targ_std=base.targ_std,
                 speed_mean=base.speed_mean, speed_std=base.speed_std)
    seqs = []
    for cz, ce in zip(dz, de):
        d = df.copy()
        d['aoa_azimuth'], d['aoa_elevation'] = d[cz], d[ce]
        ds = DerivedCSI1DDataset(build_derived_features(d), h=h, **stats)
        if len(ds) != len(base) or any(a['user_id'] != b['user_id'] for a, b in zip(ds.samples, base.samples)):
            raise RuntimeError(f'dense window alignment broken for {cz}')
        seqs.append(np.stack([s['seq'] for s in ds.samples]))      # [n, C, L]
    dense = np.stack(seqs, axis=3)                                 # [n, C, L, K]
    dense = dense.reshape(dense.shape[0], dense.shape[1], -1)      # report-major, sample-minor
    new = copy.copy(base)
    new.samples = [{**s, 'seq': dense[i]} for i, s in enumerate(base.samples)]
    return new


def snap_dense(ds, K):
    """Dense windows held at the current value except the current report's K angle samples."""
    angle = [SIGNAL_COLS.index(c) for c in ANGLE_SIDE]
    new = copy.copy(ds)
    out = []
    for s in ds.samples:
        q = hold_current(s['seq'], [])
        q[angle, -K:] = s['seq'][angle, -K:]
        out.append({**s, 'seq': q})
    new.samples = out
    return new


def conditioned(ds, cond):
    """Shallow copy of a dataset whose windows are rewritten for one condition."""
    new = copy.copy(ds)
    mean_of = ANGLE_SIDE if cond == 'angle_mean' else ()
    new.samples = [{**s, 'seq': hold_current(s['seq'], KEEP[cond], mean_of)} for s in ds.samples]
    return new


def main():
    ap = argparse.ArgumentParser(
        description='Which channels carry the history gain, for the neural families.',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""Examples:
  python history_mechanism_deep.py --data-dir results/grid_localization/grid_25x25/sim_data_300users_2026-07-25_11-46-11
  python history_mechanism_deep.py --data-dir <dataset> --models cnn --seeds 42 --epochs 3
""")
    ap.add_argument('--data-dir', required=True, help='dataset folder; no glob')
    ap.add_argument('--seeds', type=int, nargs='+', default=[42, 1, 7, 13, 99])
    ap.add_argument('--models', nargs='+', default=['cnn', 'gru'],
                    choices=['cnn', 'gru', 'cnn_attn', 'mask_aware_cnn'])
    ap.add_argument('--conditions', nargs='+', default=list(KEEP), choices=list(KEEP))
    ap.add_argument('--history', type=int, default=5)
    ap.add_argument('--epochs', type=int, default=None)
    ap.add_argument('--aoa-noise-std', type=float, default=4.0,
                    help='Gaussian AoA error in degrees (default 4.0)')
    ap.add_argument('--aoa-quant-step', type=float, default=5.0,
                    help='AoA quantisation step in degrees (default 5.0); use a tiny value for none')
    ap.add_argument('--aoa-noise-corr', type=float, default=None,
                    help='lag-1 correlation of the AoA error along a walk (AR(1)); '
                         'omit for the original independent error')
    ap.add_argument('--aoa-source', choices=['geometric', 'est_multi', 'est_all'], default='geometric',
                    help='geometric angle + noise (default), or the channel-estimated uplink angle '
                         '(see history_mechanism_followup.py)')
    ap.add_argument('--aoa-est-subdir', default='aoa_est_8x4',
                    help='folder of the estimated angle inside the dataset (aoa_est_8x4_d<K> for K samples per report)')
    ap.add_argument('--dense-seq', action='store_true',
                    help='with a dense estimate: run snap / full / snap_dense / full_dense on (h+1) x K windows')
    ap.add_argument('--val-frac', type=float, default=0.0,
                    help='share of training users held out (by user) for early stopping; 0 = test users')
    args = ap.parse_args()

    keep_awake()
    import torch
    import model_zoo as Z
    from model_zoo import PROJECT_ROOT, log
    from pipelines.multi_user_pipeline_regression import _read_bs_position_3d
    from pipelines.multi_user_200_pipeline import make_unseen_user_split
    from utils import csi_dataset
    from utils.csi_dataset import load_and_prepare_data

    if list(csi_dataset.SIGNAL_COLS) != SIGNAL_COLS:
        raise RuntimeError(f'SIGNAL_COLS changed: {csi_dataset.SIGNAL_COLS}')
    data_dir = Path(args.data_dir)
    if not data_dir.is_absolute():
        data_dir = PROJECT_ROOT / data_dir
    if not data_dir.is_dir():
        raise SystemExit(f'dataset not found: {data_dir}')
    if args.dense_seq:
        if args.aoa_source == 'geometric':
            ap.error('--dense-seq needs an estimated angle (--aoa-source est_multi or est_all)')
        if set(args.models) & {'mask_aware_cnn', 'cnn_attn'}:
            ap.error('--dense-seq supports cnn and gru only')
        args.conditions = list(DENSE_CONDITIONS)
    if BASELINE not in args.conditions:
        args.conditions = [BASELINE] + args.conditions

    h = args.history
    epochs = args.epochs or Z.EPOCHS
    device = Z.get_device()
    run_ts = time.strftime('%Y-%m-%d_%H-%M-%S')
    aoa_tag = ('' if (args.aoa_noise_std, args.aoa_quant_step, args.aoa_noise_corr) == (4.0, 5.0, None)
               else f'aoa{args.aoa_noise_std:g}n{args.aoa_quant_step:g}q_')
    if args.aoa_noise_corr is not None:
        aoa_tag += f'rho{args.aoa_noise_corr:g}_'
    if args.aoa_source != 'geometric':
        aoa_tag = f'aoa{args.aoa_source}_' + (args.aoa_est_subdir.replace('aoa_est_8x4_', '') + '_'
                                              if args.aoa_est_subdir != 'aoa_est_8x4' else '')
        if args.dense_seq:
            aoa_tag += 'denseseq_'
    out_dir = (PROJECT_ROOT / 'results' / 'notebook_experiments' / 'multi_user_poc'
               / f'history_mechanism_deep_{aoa_tag}{"valstop_" if args.val_frac > 0 else ""}'
                 f'{data_dir.name}_{"-".join(args.models)}_{run_ts}')
    # exist_ok=False: two runs started in the same second must not share a folder
    out_dir.mkdir(parents=True, exist_ok=False)
    bs_pos = np.array(_read_bs_position_3d(data_dir))
    log(f'dataset={data_dir.name} | h={h} | seeds={args.seeds} | models={args.models} | device={device}')

    raw = {n: {c: [] for c in args.conditions} for n in args.models}
    t_start = time.time()
    for seed in args.seeds:
        if args.aoa_noise_corr is None:
            df, _, _ = load_and_prepare_data(data_dir, bs_pos, seed=seed,
                                             single_ant_ratio=Z.SINGLE_ANT_RATIO,
                                             aoa_noise_std_deg=args.aoa_noise_std,
                                             aoa_quant_step_deg=args.aoa_quant_step,
                                             aoa_source=args.aoa_source,
                                             aoa_est_subdir=args.aoa_est_subdir,
                                             aoa_est_dense='raw' if args.dense_seq else 'last')
        else:
            df = prepare_correlated(data_dir, bs_pos, seed, Z.SINGLE_ANT_RATIO,
                                    args.aoa_noise_std, args.aoa_quant_step, args.aoa_noise_corr)
        df, _, _ = make_unseen_user_split(df, Z.TRAIN_RATIO, seed)
        df_tr, df_te = df[df.split == 'train'], df[df.split == 'test']
        df_val = None
        if args.val_frac > 0:
            from seed_repeats_all_models import split_validation_users
            df_tr, df_val = split_validation_users(df_tr, args.val_frac, seed)
        # the mask-aware CNN reads one extra channel, so it gets its own datasets
        data, vdata = {}, {}
        for masked in sorted({n == 'mask_aware_cnn' for n in args.models}):
            if masked:
                with Z.signal_cols(SIGNAL_COLS + ['has_valid_aoa']):
                    data[masked] = Z.make_datasets(Z.apply_aoa_mask(df_tr), Z.apply_aoa_mask(df_te), h)
                    if df_val is not None:
                        vdata[masked] = Z.make_datasets(Z.apply_aoa_mask(df_tr), Z.apply_aoa_mask(df_val), h)[1]
            else:
                data[masked] = Z.make_datasets(df_tr, df_te, h)
                if df_val is not None:
                    vdata[masked] = Z.make_datasets(df_tr, df_val, h)[1]
        dense = {}
        if args.dense_seq:
            from utils.csi_dataset import dense_angle_cols
            dz, de = dense_angle_cols(df)
            K = len(dz)
            tr0, te0 = data[False]
            dense = {'tr': dense_dataset(tr0, df_tr, h, dz, de), 'te': dense_dataset(te0, df_te, h, dz, de)}
            if df_val is not None:
                dense['va'] = dense_dataset(vdata[False], df_val, h, dz, de)
        tr, te = next(iter(data.values()))
        ts, tm = tr.targ_std, tr.targ_mean
        _, Y, uid, _, ant = Z.flatten(te)
        true = Y * ts + tm
        log('=' * 84)
        log(f'SEED {seed}: {len(te):,} test windows')
        for cond in args.conditions:
            if cond in ('snap_dense', 'full_dense'):
                f = (lambda d: snap_dense(d, K)) if cond == 'snap_dense' else (lambda d: d)
                cond_data = {False: (f(dense['tr']), f(dense['te']))}
                cond_val = f(dense['va']) if 'va' in dense else None
            else:
                cond_data = {k: (conditioned(a, cond), conditioned(b, cond)) for k, (a, b) in data.items()}
                cond_val = None
            for name in args.models:
                t0 = time.time()
                tr_c, te_c = cond_data[name == 'mask_aware_cnn']
                torch.manual_seed(seed)
                np.random.seed(seed)
                net = Z.build_net(name, h)
                va_c = (cond_val if cond in ('snap_dense', 'full_dense') else
                        conditioned(vdata[name == 'mask_aware_cnn'], cond) if vdata else None)
                pred = Z.train_deep(net, tr_c, te_c, ts, tm, device, name=name, epochs=epochs,
                                    val_ds=va_c)
                groups, _ = D.per_group_metrics(pred, true, ant, uid)
                raw[name][cond].append({'seed': seed, 'elapsed_sec': round(time.time() - t0, 1),
                                        'groups': groups})
                log(f'  {name:<10}{cond:<12}| multi {groups["multi"]["mae"]:6.3f} '
                    f'single {groups["single"]["mae"]:6.3f} m | {time.time() - t0:.0f}s')

    summary = {}
    log('')
    log('=' * 84)
    log(f'SEED-PAIRED GAIN vs {BASELINE} (m, +ve = lower error), mean +/- Student-t 95%')
    log('=' * 84)
    for name in args.models:
        summary[name] = {}
        for cond in args.conditions:
            rec = {}
            for g in D.GROUPS:
                maes = [r['groups'][g]['mae'] for r in raw[name][cond]]
                rec[g] = {'mae_mean': float(np.mean(maes)),
                          'radial_mean': float(np.mean([r['groups'][g]['radial_mean'] for r in raw[name][cond]])),
                          'tangential_mean': float(np.mean([r['groups'][g]['tangential_mean'] for r in raw[name][cond]]))}
                if cond != BASELINE:
                    rec[g]['gain_vs_snap'] = paired([r['groups'][g]['mae'] for r in raw[name][BASELINE]], maes)
            summary[name][cond] = rec
            if cond != BASELINE:
                f = lambda g: (f'{g} {rec[g]["gain_vs_snap"]["gain_mean_m"]:+6.3f} +/- '
                               f'{rec[g]["gain_vs_snap"]["gain_t95_m"] or float("nan"):5.3f}')
                log(f'  {name:<10}{cond:<12}{f("multi")} | {f("single")}')

    results = {
        'meta': {'dataset': data_dir.name, 'val_frac': args.val_frac, 'h': h, 'seeds': args.seeds, 'models': args.models,
                 'conditions': {c: KEEP.get(c, 'dense window, see docstring') for c in args.conditions}, 'baseline': BASELINE,
                 'epochs': epochs, 'device': str(device),
                 'aoa_noise_std_deg': args.aoa_noise_std, 'aoa_quant_step_deg': args.aoa_quant_step,
                 'aoa_noise_lag1_corr': args.aoa_noise_corr,
                 'aoa_source': args.aoa_source, 'aoa_est_subdir': args.aoa_est_subdir,
                 'dense_seq': args.dense_seq,
                 'interval': 'Student-t 95% over seed-paired differences',
                 'protocol': 'macro-cell protocol: unseen-user split; channels without history are '
                             'held at their current value; early stopping on test MAE, as in model_zoo',
                 'wall_time_sec': round(time.time() - t_start, 1)},
        'summary': summary,
        'per_seed': raw,
    }
    out = out_dir / 'history_mechanism_deep_summary.json'
    out.write_text(json.dumps(results, indent=1), encoding='utf-8')
    log(f'saved -> {out}')
    return 0


if __name__ == '__main__':
    from clean_exit import exit_now
    exit_now(main())  # see clean_exit.py: cuDNN shutdown crash on Windows
