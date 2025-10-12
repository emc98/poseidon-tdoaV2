function [tau, cc] = gcc_phat(x, y, fs, maxTau, interp)
% GCC-PHAT time delay estimation (MATLAB)
% x,y: column vectors
% fs: sample rate (Hz)
% maxTau: +/- limit (s) [optional]
% interp: zero-padding factor for finer timing [default 16]

if nargin < 5 || isempty(interp), interp = 16; end
x = x(:); y = y(:);
n = 2^nextpow2(length(x) + length(y));

X = fft(x, n);
Y = fft(y, n);
R = X .* conj(Y);
R = R ./ (abs(R) + 1e-12);
cc_full = ifft(R, n*interp, 'symmetric');

maxShift = floor((n*interp)/2);
if ~isempty(maxTau)
    maxShift = min(maxShift, floor(interp*fs*maxTau));
end
cc = [cc_full(end-maxShift+1:end); cc_full(1:maxShift+1)];

[~, idx] = max(abs(cc));
shift = idx - (maxShift+1);
tau = shift / (interp*fs);
end