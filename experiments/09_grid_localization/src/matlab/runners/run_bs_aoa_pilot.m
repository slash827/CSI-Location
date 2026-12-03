%% Pilot for the channel-estimated uplink angle (3-sector BS array)
% Checks build_bs_sector_array + estimate_bs_aoa on short tracks before the
% 300-user runs:
%   1. the sign of the steering phase (the right sign gives small LOS errors),
%   2. the angle error under UMi LOS and NLOS against the geometric angle,
%   3. the runtime per snapshot.
% Run from src/matlab:  matlab -batch "run('runners/run_bs_aoa_pilot.m')"

if ~exist('SEG_EVERY', 'var'), SEG_EVERY = 0; end   % segment length in snapshots; 0 = one segment
clc;
script_dir     = fileparts(mfilename('fullpath'));
src_matlab_dir = fileparts(script_dir);
addpath(fullfile(src_matlab_dir, 'core'));
addpath(fullfile(src_matlab_dir, 'lib'));
ensure_quadriga();

center_freq = 3e9; bandwidth = 100e6; n_sc_aoa = 32;
lambda = 299792458 / center_freq;
P_UE_DBM = 23; NOISE_DBM = -174 + 10 * log10(bandwidth) + 5;      % 5 dB BS noise figure
noise_var = 10 ^ ((NOISE_DBM - P_UE_DBM) / 10);
bs_pos = [116; 116; 10];

BORESIGHTS = [0, 120, 240];   % pilot ring covers 360 deg
[arr, sec] = build_bs_sector_array(center_freq, 4, 8, BORESIGHTS);
fprintf('BS array: %d elements\n', arr.no_elements);

% a ring of positions around the BS at 30-150 m, 2 m steps (one user walking)
th = linspace(0, 2 * pi, 120)';
rr = linspace(30, 150, 120)';
pos = [bs_pos(1) + rr .* cos(th), bs_pos(2) + rr .* sin(th), 1.5 * ones(120, 1)];

for scen = {'3GPP_38.901_UMi_LOS', '3GPP_38.901_UMi_NLOS'}
    l = qd_layout; l.simpar.center_frequency = center_freq;
    l.no_tx = 1; l.tx_position = bs_pos; l.tx_array = arr;
    l.no_rx = 1; l.rx_array = qd_arrayant('omni');
    trk = qd_track('linear', 0, 0); trk.name = 'UE1';
    trk.positions = pos';
    if exist('SEG_EVERY', 'var') && SEG_EVERY > 0
        trk.segment_index = 1:SEG_EVERY:size(pos, 1);
        trk.scenario = repmat(scen, 1, numel(trk.segment_index));
    else
        trk.scenario = scen;
    end
    l.rx_track = trk;
    tic; ch = l.get_channels(); t_ch = toc;
    H = ch(1).fr(bandwidth, n_sc_aoa);
    if ndims(H) == 3, H = reshape(H, 1, size(H, 1), size(H, 2), size(H, 3)); end
    dx = bs_pos(1) - pos(:, 1); dy = bs_pos(2) - pos(:, 2);
    az_geo = atan2d(dx, dy); el_geo = atan2d(bs_pos(3) - pos(:, 3), hypot(dx, dy));
    for sgn = [1, -1]
        tic;
        e = estimate_bs_aoa(H, arr.element_position, sec, BORESIGHTS, lambda, noise_var, 7, sgn);
        t_est = toc;
        daz = mod(e.az - az_geo + 180, 360) - 180;
        del = e.el - el_geo;
        fprintf('seg %d | %s sign %+d | az err median %.1f deg, p90 %.1f | el err median %.1f, p90 %.1f | SNR median %.1f dB | channel %.1f s, estimate %.1f ms/snap\n', ...
            SEG_EVERY, scen{1}, sgn, median(abs(daz)), prctile(abs(daz), 90), median(abs(del)), prctile(abs(del), 90), ...
            median(e.snr_db), t_ch, 1000 * t_est / numel(th));
    end
end
