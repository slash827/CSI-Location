function est = estimate_bs_aoa(H, elem_pos, sector_of_element, boresights, lambda, noise_var, rng_seed, phase_sign)
%ESTIMATE_BS_AOA Beam-scan estimate of the uplink angle at a sectorized BS.
%
%   est = estimate_bs_aoa(H, elem_pos, sector_of_element, boresights, lambda, noise_var, rng_seed, phase_sign)
%
%   The downlink channel from QuaDRiGa is used as the uplink channel by
%   reciprocity (an SRS received at the BS array). For each snapshot:
%     1. complex Gaussian noise of variance noise_var is added to every
%        coefficient (uplink thermal noise relative to the UE transmit power),
%     2. the panel with the largest received power is selected,
%     3. its spatial covariance R = sum over UE antennas and subcarriers of
%        h h^H is formed, and the Bartlett spectrum a^H R a is searched on a
%        coarse grid (4 deg) and then refined (0.5 deg) around the peak.
%
%   Inputs:
%     H                 [n_rx, n_tx, n_sc, n_snap] channel coefficients (ch.fr)
%     elem_pos          [3, n_tx] BS element positions in metres
%     sector_of_element [1, n_tx] panel index of every BS element
%     boresights        panel azimuths in degrees, as in build_bs_sector_array
%     lambda            wavelength in metres
%     noise_var         noise variance per coefficient (linear, channel units)
%     rng_seed          seed for the noise (reproducible per user)
%     phase_sign        +1 or -1: sign of the steering phase (checked against
%                       geometry in the pilot, run_bs_aoa_pilot.m: +1 is correct
%                       for QuaDRiGa 2.8.1)
%
%   Output struct (one entry per snapshot, column vectors):
%     az_q, el_q    estimated direction BS -> UE, QuaDRiGa convention (deg):
%                   azimuth from x counter-clockwise, elevation above horizon
%     az, el        the same in the dataset convention of the runners:
%                   az = atan2d(-ux, -uy), el = atan2d(-uz, hypot(ux, uy))
%     sector        selected panel
%     snr_db        mean per-coefficient SNR on the selected panel (dB)

if nargin < 8 || isempty(phase_sign), phase_sign = 1; end
[n_rx, n_tx, n_sc, n_snap] = size(H);
if numel(sector_of_element) ~= n_tx
    error('estimate_bs_aoa: %d BS elements in H, %d in sector_of_element', n_tx, numel(sector_of_element));
end
k = 2 * pi / lambda;
rs = RandStream('mt19937ar', 'Seed', rng_seed);
H = H + sqrt(noise_var / 2) * (randn(rs, size(H)) + 1i * randn(rs, size(H)));

n_sec = numel(boresights);
% coarse grid per panel: +-70 deg around boresight, elevation -60..+20 deg
el_c = -60:4:20;
grids = cell(1, n_sec);
for s = 1:n_sec
    az_c = boresights(s) + (-70:4:70);
    [AZ, EL] = meshgrid(az_c, el_c);
    grids{s} = [AZ(:), EL(:)];
end
idx_of = arrayfun(@(s) find(sector_of_element == s), 1:n_sec, 'UniformOutput', false);

est = struct('az_q', zeros(n_snap, 1), 'el_q', zeros(n_snap, 1), 'az', zeros(n_snap, 1), ...
             'el', zeros(n_snap, 1), 'sector', zeros(n_snap, 1), 'snr_db', zeros(n_snap, 1));
for t = 1:n_snap
    Ht = reshape(permute(H(:, :, :, t), [2, 1, 3]), n_tx, n_rx * n_sc);   % n_tx x (rx * sc)
    p_sec = cellfun(@(ix) sum(abs(Ht(ix, :)).^2, 'all'), idx_of);
    [~, s] = max(p_sec);
    ix = idx_of{s};
    Hs = Ht(ix, :);
    R = Hs * Hs';
    P = elem_pos(:, ix);

    g = grids{s};
    [~, j] = max(spectrum(R, P, g, k, phase_sign));
    [AZf, ELf] = meshgrid(g(j, 1) + (-4:0.5:4), g(j, 2) + (-4:0.5:4));
    gf = [AZf(:), ELf(:)];
    [~, j] = max(spectrum(R, P, gf, k, phase_sign));
    az_q = gf(j, 1); el_q = gf(j, 2);

    u = [cosd(el_q) * cosd(az_q); cosd(el_q) * sind(az_q); sind(el_q)];
    est.az_q(t) = wrapTo180local(az_q);
    est.el_q(t) = el_q;
    est.az(t) = atan2d(-u(1), -u(2));
    est.el(t) = atan2d(-u(3), hypot(u(1), u(2)));
    est.sector(t) = s;
    est.snr_db(t) = 10 * log10(max(mean(abs(Hs(:)).^2) / noise_var - 1, 1e-6));
end
end

function p = spectrum(R, P, g, k, sgn)
% Bartlett spectrum a^H R a for the directions in g = [az, el] (deg).
U = [cosd(g(:, 2)) .* cosd(g(:, 1)), cosd(g(:, 2)) .* sind(g(:, 1)), sind(g(:, 2))]';
A = exp(sgn * 1i * k * (P' * U));            % n_el x n_dir
p = real(sum(conj(A) .* (R * A), 1));
end

function a = wrapTo180local(a)
a = mod(a + 180, 360) - 180;
end
