function tdoas = estimateTDOAs(data, fs, refIdx, maxTau)
% data: [N x M] samples by channels
% fs: sample rate
% refIdx: 1-based reference channel
% maxTau: +/- seconds window (optional)

if nargin < 4 || isempty(maxTau), maxTau = []; end
[N, M] = size(data);
tdoas = zeros(M,1);
for i = 1:M
    if i == refIdx, continue; end
    [tau, ~] = gcc_phat(data(:,i), data(:,refIdx), fs, maxTau);
    tdoas(i) = tau;
end
tdoas(refIdx) = 0;
end