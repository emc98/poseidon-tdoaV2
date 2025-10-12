function [data, meta] = simBlock(hpos, fs)
% Returns [N x M] block of synthetic ping data

M = size(hpos,1);
N = 8192;
f0 = 20000;           % 20 kHz tone burst
dur = 0.002;         % 2 ms ping
amp = 2000;
noise = 50;
c = 1500;

% Move a target in a small circle over time
tnow = tic; persistent t0; if isempty(t0), t0 = tnow; end
phi = mod(toc(t0), 10)/10 * 2*pi;
src = [0.15 + 0.05*cos(phi), 0.12 + 0.05*sin(phi), 0];

% Make base ping
ping = zeros(N,1);
L = round(dur*fs);
startIdx = floor(N/4);
w = 0.5 - 0.5*cos(2*pi*(0:L-1)'/max(L-1,1));
ping(startIdx+(0:L-1)) = amp * w .* sin(2*pi*f0*(0:L-1)'/fs);

% Build per-channel signals with propagation delay
data = zeros(N,M);
for i = 1:M
    d = norm(src - hpos(i,:));
    tau = d/c;
    sh = round(tau * fs); % integer-sample shift (simple)
    s = circshift(ping, sh);
    data(:,i) = s + noise*randn(N,1);
end

meta.source = 'SIMULATOR';
meta.fs = fs;
meta.src_xyz = src;
end