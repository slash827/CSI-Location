"""Checks of the stored simulation data (review item 1.9); output in checks_1_9_output.txt.
Run from the repository root:
    .venv/Scripts/python experiments/09_grid_localization/docs/results_of_record/data_checks_2026_12/checks_1_9.py

1.9.2  grid cells closer than 10 m to the centre BS
1.9.3  RSS change per step within a region and at region crossings (mixed macro-cell realization)
1.9.4  step lengths of the macro-cell walks, and delta_t x speed
1.9.6  error of the estimated angle by propagation state and true azimuth
1.14.6 RSS change per step by step type
2.9    azimuth range and largest step change (wrap-around)
"""
import glob
import json
import collections

import numpy as np
import scipy.io as sio

ROOT = 'results/grid_localization/grid_25x25/'
UNIFORM = ROOT + 'sim_data_300users_2026-07-25_11-46-11'
MIXED = ROOT + 'sim_data_300users_mixed_2026-09-18_20-25-01'


def users(d, fields):
    for f in sorted(glob.glob(d + '/mat_files/user*.mat')):
        yield sio.loadmat(f, variable_names=fields)


print('1.9.2 controlled grid, 15 x 15 cells of 2 m from (5, 5), BS at (19, 19)')
g = np.arange(15) * 2 + 5
X, Y = np.meshgrid(g, g)
d2 = np.hypot(X - 19, Y - 19)
print(f'  d2D < 10 m: {int((d2 < 10).sum())} of 225; d2D <= 10 m: {int((d2 <= 10).sum())}')

print('1.9.4 macro-cell step lengths (x_pos, y_pos are uint8: cast first)')
for d in (UNIFORM, MIXED):
    c, dt = collections.Counter(), collections.Counter()
    for m in users(d, ['x_pos', 'y_pos', 'delta_t', 'speed_ms']):
        x, y = m['x_pos'].ravel().astype(float), m['y_pos'].ravel().astype(float)
        c.update(np.round(np.hypot(np.diff(x), np.diff(y)), 2).tolist())
        dt.update(np.round(m['delta_t'].ravel().astype(float) * float(m['speed_ms'].ravel()[0]), 2).tolist())
    n = sum(c.values())
    mean = sum(k * v for k, v in c.items()) / n
    print(f'  {d.split("/")[-1]}: ' + ', '.join(f'{k} m {100 * v / n:.1f} %' for k, v in sorted(c.items()))
          + f'; mean step {mean:.2f} m; delta_t x speed values {dict(dt)}')

print('2.9 azimuth range (degrees) and largest change between consecutive reports')
for d in (UNIFORM, MIXED):
    a_all, mx = [], 0.0
    for m in users(d, ['aoa_az']):
        a = m['aoa_az'].ravel().astype(float)
        a_all.append(a)
        if len(a) > 1:
            mx = max(mx, float(np.abs(np.diff(a)).max()))
    a = np.concatenate(a_all)
    print(f'  {d.split("/")[-1]}: {a.min():.1f} to {a.max():.1f}, max step change {mx:.1f}')

print('1.9.3 RSS change per step by region transition, mixed realization')
cells = json.load(open(MIXED + '/simulation_config.json'))['voronoi_cells']
los = {i + 1: '_LOS' in c['scenario'] for i, c in enumerate(cells)}
cat = {k: [] for k in ('within a region', 'crossing, same state', 'LOS to NLOS', 'NLOS to LOS')}
for m in users(MIXED, ['rss', 'voronoi_cell_id']):
    r, v = m['rss'].ravel().astype(float), m['voronoi_cell_id'].ravel().astype(int)
    for k, dr in enumerate(np.diff(r)):
        a, b = v[k], v[k + 1]
        key = ('within a region' if a == b else 'crossing, same state' if los[a] == los[b]
               else 'LOS to NLOS' if los[a] else 'NLOS to LOS')
        cat[key].append(dr)
for k, x in cat.items():
    x = np.array(x)
    print(f'  {k:22s} n = {len(x):7d}  mean {x.mean():+6.2f} dB  sd {x.std():5.2f} dB  median |change| {np.median(np.abs(x)):5.2f} dB')

print('1.9.6 estimated angle (8 x 4 panel), mixed realization: azimuth error by propagation state and true azimuth')
rows = []
for f in sorted(glob.glob(MIXED + '/aoa_est_8x4/user*_aoa_est.mat')):
    uid = int(f.split('user')[-1].split('_')[0])
    e = sio.loadmat(f)
    v = sio.loadmat(f'{MIXED}/mat_files/user{uid}_ne_bs_25x25.mat', variable_names=['voronoi_cell_id'])
    v = v['voronoi_cell_id'].ravel().astype(int)
    n = min(len(v), len(e['aoa_az_est']))
    g = lambda k: e[k].ravel()[:n]
    rows.append(np.c_[(g('aoa_az_est') - g('aoa_az_geo') + 180) % 360 - 180, g('aoa_az_geo'), g('aoa_az_est'),
                      [los[k] for k in v[:n]], np.full(n, uid)])
D = np.vstack(rows)
for name, m in (('LOS', D[:, 3] == 1), ('NLOS', D[:, 3] == 0)):
    a = np.abs(D[m, 0])
    print(f'  {name}: n {m.sum()}, median {np.median(a):.2f}, P90 {np.percentile(a, 90):.1f}, P95 {np.percentile(a, 95):.1f} deg')
X = D[D[:, 3] == 1]
p90 = np.percentile(np.abs(X[:, 0]), 90)
tail = np.abs(X[:, 0]) > p90
for lo, hi in ((0, 20), (20, 35), (35, 55), (55, 70), (70, 90)):
    m = (X[:, 1] >= lo) & (X[:, 1] < hi)
    t = m & tail
    print(f'  true az {lo:2d}-{hi:2d}: n {m.sum():6d}, in LOS tail (> {p90:.1f}) {100 * tail[m].mean():5.1f} %, '
          f'mean signed error in tail {X[t, 0].mean():+.1f}, median estimate in tail {np.median(X[t, 2]):.1f}')
u_all = dict(zip(*np.unique(X[:, 4], return_counts=True)))
u_t, c_t = np.unique(X[tail, 4], return_counts=True)
print(f'  users with tail reports: {len(u_t)} of {len(u_all)}; largest tail share per user {max(c / u_all[u] for u, c in zip(u_t, c_t)):.2f}')

print('1.14.6 RSS change per step by step type, uniform NLOS realization')
dr, st = [], []
for m in users(UNIFORM, ['rss', 'x_pos', 'y_pos']):
    x, y = m['x_pos'].ravel().astype(float), m['y_pos'].ravel().astype(float)
    dr.append(np.diff(m['rss'].ravel().astype(float)))
    st.append(np.hypot(np.diff(x), np.diff(y)))
dr, st = np.concatenate(dr), np.concatenate(st)
for name, k in (('all', st >= 0), ('straight 4 m', np.isclose(st, 4)), ('diagonal', st > 5)):
    print(f'  {name:13s} n {k.sum():7d}  mean {dr[k].mean():+.2f} dB  sd {dr[k].std():.2f} dB')
