%% Channel-estimated uplink angle for an existing macro-cell dataset
% Adds an estimated uplink angle to a 300-user macro-cell dataset without
% regenerating it: RSS, SINR, trajectories and devices stay exactly as they
% are, so the angle source is the only difference between the two variants.
%
% Each user's walk is cut into chunks of AOA_CHUNK snapshots (5 x 4 m = 20 m).
% Every chunk becomes its own short QuaDRiGa track toward a serving BS that
% carries one 8x4 3GPP panel facing the grid (boresight -135 deg, i.e. SW; the
% grid lies within +-45 deg of it). Many chunks share one layout, so their
% large-scale parameters come from the same spatially consistent maps, and no
% segment merge is needed (a merged track with 20 m segments took hours per
% user). Scatterers are re-drawn per chunk, so the angle error decorrelates
% over about 20 m. The angle is estimated by estimate_bs_aoa (beam scan on
% the noisy uplink channel, UE at 23 dBm, BS noise figure 5 dB).
%
% Output: <data_dir>/aoa_est_8x4/user<uid>_aoa_est.mat with aoa_az_est,
% aoa_el_est, ul_snr_db (per snapshot) and the geometric aoa_az_geo,
% aoa_el_geo for every device, in the dataset's angle convention.
%
% Usage (from src/matlab):
%   matlab -batch "AOA_DATA_DIR='<dataset folder>'; run('runners/run_bs_aoa_from_dataset.m')"
%   optional: AOA_USERS = 1:100 (subset, for parallel processes); AOA_CHUNKS_PER_LAYOUT = 300;
%             AOA_CHUNK = 5 (snapshots per chunk; other values write to aoa_est_8x4_c<AOA_CHUNK>)
%             AOA_DENSE = 1 (angle samples per report; K > 1 places K - 1 extra samples, evenly
%             spaced, on the path from the previous report to this one, the last one at the
%             report itself, and writes aoa_est_8x4_d<K> with aoa_az_est_dense / aoa_el_est_dense
%             (n x K, oldest sample first); use about 300 / K chunks per layout to keep memory flat)

if ~exist('AOA_DATA_DIR', 'var'), error('Set AOA_DATA_DIR to the dataset folder.'); end
if ~exist('AOA_USERS', 'var'), AOA_USERS = []; end
if ~exist('AOA_CHUNKS_PER_LAYOUT', 'var'), AOA_CHUNKS_PER_LAYOUT = 300; end
if ~exist('AOA_CHUNK', 'var'), AOA_CHUNK = 5; end
if ~exist('AOA_DENSE', 'var'), AOA_DENSE = 1; end
K = AOA_DENSE;                   % angle samples per report
here = fileparts(mfilename('fullpath'));
addpath(fullfile(fileparts(here), 'lib'));
ensure_quadriga();

CHUNK = AOA_CHUNK;               % snapshots per chunk (default 5 x 4 m = 20 m)
BORESIGHT = -135;                % deg, QuaDRiGa azimuth convention
N_SC = 32;                       % subcarriers for the estimate
P_UE_DBM = 23; NF_DB = 5;        % UE (SRS) power, BS noise figure
bs_pos = [116; 116; 10];

cfg = jsondecode(fileread(fullfile(AOA_DATA_DIR, 'simulation_config.json')));
center_freq = cfg.center_frequency_ghz * 1e9;
bandwidth = cfg.bandwidth_mhz * 1e6;
uniform_scenario = cfg.quadriga_scenario;
lambda = 299792458 / center_freq;
noise_var = 10 ^ ((-174 + 10 * log10(bandwidth) + NF_DB - P_UE_DBM) / 10);
[arr, sec] = build_bs_sector_array(center_freq, 4, 8, BORESIGHT);

out_name = 'aoa_est_8x4';
if CHUNK ~= 5, out_name = sprintf('aoa_est_8x4_c%d', CHUNK); end
if K > 1, out_name = sprintf('%s_d%d', out_name, K); end
out_dir = fullfile(AOA_DATA_DIR, out_name);
if ~isfolder(out_dir), mkdir(out_dir); end
files = dir(fullfile(AOA_DATA_DIR, 'mat_files', 'user*_ne_bs_25x25.mat'));
uids = sort(cellfun(@(s) sscanf(s, 'user%d_'), {files.name}));
if ~isempty(AOA_USERS), uids = intersect(uids, AOA_USERS); end
fprintf('AoA estimation: %s | %d users | array %s | chunk %d | %d samples per report | %d chunks per layout\n', ...
        AOA_DATA_DIR, numel(uids), arr.name, CHUNK, K, AOA_CHUNKS_PER_LAYOUT);

% ── 1. chunk list over all users ──────────────────────────────────────────────
U = struct('uid', {}, 'n', {}, 'n_ant', {}, 'h', {}, 'x', {}, 'y', {}, 'scen', {});
C = zeros(0, 3);                 % [user index, first snapshot, length]
for i = 1:numel(uids)
    m = load(fullfile(AOA_DATA_DIR, 'mat_files', sprintf('user%d_ne_bs_25x25.mat', uids(i))));
    n = numel(m.x_pos);
    if isfield(m, 'voronoi_scenario')
        scen = cellstr(m.voronoi_scenario);
    else
        scen = repmat({uniform_scenario}, n, 1);
    end
    U(i) = struct('uid', uids(i), 'n', n, 'n_ant', m.device_profile.n_antennas, ...
                  'h', m.device_profile.ue_height, 'x', m.x_pos(:), 'y', m.y_pos(:), 'scen', {scen});
    st = (1:CHUNK:n)';
    C = [C; [repmat(i, numel(st), 1), st, min(CHUNK, n - st + 1)]];   %#ok<AGROW>
end
fprintf('%d chunks\n', size(C, 1));

az_est = arrayfun(@(u) zeros(u.n, K), U, 'UniformOutput', false);
el_est = az_est; snr = az_est;
frac = (K - 1:-1:0) / K;         % position of each sample on the step into the report (oldest first)

% ── 2. layouts of AOA_CHUNKS_PER_LAYOUT chunks ────────────────────────────────
t_all = tic;
n_layouts = ceil(size(C, 1) / AOA_CHUNKS_PER_LAYOUT);
for L = 1:n_layouts
    t_l = tic;
    rows = (L - 1) * AOA_CHUNKS_PER_LAYOUT + 1 : min(L * AOA_CHUNKS_PER_LAYOUT, size(C, 1));
    l = qd_layout;
    l.simpar.center_frequency = center_freq;
    l.simpar.show_progress_bars = 0;
    l.no_tx = 1; l.tx_position = bs_pos; l.tx_array = arr;
    l.no_rx = numel(rows);
    for r = 1:numel(rows)
        i = C(rows(r), 1); s0 = C(rows(r), 2); len = C(rows(r), 3);
        idx = s0:s0 + len - 1;
        a = qd_arrayant('omni');
        if U(i).n_ant > 1, a.no_elements = U(i).n_ant; end
        l.rx_array(r) = a;
        trk = qd_track('linear', 0, 0);
        trk.name = sprintf('U%dC%d', U(i).uid, s0);       % no underscore (QuaDRiGa name parsing)
        if K == 1
            trk.positions = [U(i).x(idx), U(i).y(idx), U(i).h * ones(len, 1)]';
        else
            % previous report position; the first report of a walk extrapolates backwards
            px = [2 * U(i).x(1) - U(i).x(min(2, U(i).n)); U(i).x(1:end - 1)];
            py = [2 * U(i).y(1) - U(i).y(min(2, U(i).n)); U(i).y(1:end - 1)];
            X = U(i).x(idx) - (U(i).x(idx) - px(idx)) * frac;     % len x K
            Y = U(i).y(idx) - (U(i).y(idx) - py(idx)) * frac;
            X = X'; Y = Y';                                       % K x len, so (:) is time order
            trk.positions = [X(:), Y(:), U(i).h * ones(len * K, 1)]';
        end
        trk.scenario = U(i).scen(s0);                      % scenario of the chunk's first snapshot
        l.rx_track(r) = trk;
    end
    ch = l.get_channels();
    for r = 1:numel(rows)
        i = C(rows(r), 1); s0 = C(rows(r), 2); len = C(rows(r), 3);
        if iscell(ch), c = ch{r}; else, c = ch(r); end
        H = c.fr(bandwidth, N_SC);
        H = reshape(H, U(i).n_ant, arr.no_elements, N_SC, []);
        e = estimate_bs_aoa(H(:, :, :, 1:len * K), arr.element_position, sec, BORESIGHT, ...
                            lambda, noise_var, 1e6 * U(i).uid + s0, 1);
        az_est{i}(s0:s0 + len - 1, :) = reshape(e.az, K, len)';
        el_est{i}(s0:s0 + len - 1, :) = reshape(e.el, K, len)';
        snr{i}(s0:s0 + len - 1, :) = reshape(e.snr_db, K, len)';
    end
    fprintf('layout %d/%d: %d chunks in %.0f s (elapsed %.1f min)\n', L, n_layouts, numel(rows), toc(t_l), toc(t_all) / 60);
end

% ── 3. save per user ──────────────────────────────────────────────────────────
for i = 1:numel(U)
    dx = bs_pos(1) - U(i).x; dy = bs_pos(2) - U(i).y;
    aoa_az_geo = atan2d(dx, dy);
    aoa_el_geo = atan2d(bs_pos(3) - U(i).h, max(hypot(dx, dy), 0.1));
    % the sample at the report position is the per-report estimate, as with K = 1
    aoa_az_est = az_est{i}(:, end); aoa_el_est = el_est{i}(:, end); ul_snr_db = snr{i}(:, end);
    vars = {'aoa_az_est', 'aoa_el_est', 'ul_snr_db', 'aoa_az_geo', 'aoa_el_geo'};
    if K > 1
        aoa_az_est_dense = az_est{i}; aoa_el_est_dense = el_est{i}; ul_snr_db_dense = snr{i};
        vars = [vars, {'aoa_az_est_dense', 'aoa_el_est_dense', 'ul_snr_db_dense'}];
    end
    save(fullfile(out_dir, sprintf('user%d_aoa_est.mat', U(i).uid)), vars{:});
end
info = struct('array', arr.name, 'boresight_deg', BORESIGHT, 'chunk_snapshots', CHUNK, ...
              'samples_per_report', K, ...
              'n_subcarriers', N_SC, 'ue_tx_power_dbm', P_UE_DBM, 'bs_noise_figure_db', NF_DB, ...
              'estimator', 'Bartlett beam scan, 4 deg coarse then 0.5 deg', 'users', uids(:)');
fid = fopen(fullfile(out_dir, sprintf('aoa_est_info_%d-%d.json', min(uids), max(uids))), 'w');
fprintf(fid, '%s', jsonencode(info)); fclose(fid);
fprintf('[OK] %d users saved to %s in %.1f min\n', numel(U), out_dir, toc(t_all) / 60);
