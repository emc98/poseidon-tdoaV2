function data = readBinInterleaved(path, nch, adcDtype)
% Reads interleaved samples: [s0_ch1 s0_ch2 ... s0_chM, s1_ch1 ...]
fid = fopen(path, 'r');
assert(fid>0, 'Could not open %s', path);
cleanup = onCleanup(@() fclose(fid));

switch adcDtype
    case 'int16', dt = 'int16';
    case 'uint16', dt = 'uint16';
    otherwise, error('Unsupported dtype: %s', adcDtype);
end

raw = fread(fid, inf, [dt '=>double']);
if mod(numel(raw), nch) ~= 0
    error('File length %d not divisible by nch=%d', numel(raw), nch);
end
data = reshape(raw, [nch, numel(raw)/nch]).';
end