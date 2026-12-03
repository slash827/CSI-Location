function [arr, sector_of_element] = build_bs_sector_array(center_freq, n_rows, n_cols, boresights)
%BUILD_BS_SECTOR_ARRAY Sectorized BS array for estimating the uplink angle.
%
%   [arr, sector_of_element] = build_bs_sector_array(center_freq, n_rows, n_cols, boresights)
%
%   Builds one 3GPP TR 36.873 panel (qd_arrayant '3gpp-3d', vertical
%   polarization, half-wavelength spacing) of n_rows x n_cols elements per
%   entry of boresights (azimuth in degrees, QuaDRiGa convention: from the
%   x axis, counter-clockwise), and appends them into one array object.
%   Default boresights = [0 120 240] (a full three-sector site); a single
%   value gives the one sector that serves a region.
%
%   Pattern and element positions are both rotated, so each panel is a
%   physically rotated copy. The panels share one phase centre (the BS
%   position); only phases within a panel are used for angle estimation.
%
%   Inputs:
%     center_freq  carrier frequency in Hz
%     n_rows       vertical elements per panel (default 4)
%     n_cols       horizontal elements per panel (default 8)
%     boresights   panel azimuths in degrees (default [0 120 240])
%
%   Outputs:
%     arr                qd_arrayant with numel(boresights) * n_rows * n_cols elements
%     sector_of_element  1 x no_elements vector of panel indices

if nargin < 2 || isempty(n_rows), n_rows = 4; end
if nargin < 3 || isempty(n_cols), n_cols = 8; end
if nargin < 4 || isempty(boresights), boresights = [0, 120, 240]; end

n_sec = numel(boresights);
n_per = n_rows * n_cols;
sector_of_element = zeros(1, n_sec * n_per);

for s = 1:n_sec
    panel = qd_arrayant('3gpp-3d', n_rows, n_cols, center_freq, 1, 0, 0.5);
    if boresights(s) ~= 0
        panel.rotate_pattern(boresights(s), 'z');
        c = cosd(boresights(s)); sn = sind(boresights(s));
        Rz = [c, -sn, 0; sn, c, 0; 0, 0, 1];
        panel.element_position = Rz * panel.element_position;
    end
    if s == 1
        arr = panel;
    else
        arr.append_array(panel);
    end
    sector_of_element((s - 1) * n_per + (1:n_per)) = s;
end
arr.name = sprintf('bs-%dsector-%dx%d', n_sec, n_rows, n_cols);
end
