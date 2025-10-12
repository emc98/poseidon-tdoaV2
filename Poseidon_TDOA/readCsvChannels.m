function data = readCsvChannels(path)
T = readtable(path);
% Try typical HSDC column names
cols = T.Properties.VariableNames;
mask = startsWith(lower(cols),'cha') | startsWith(lower(cols),'ch');
if ~any(mask)
    mask = ~strcmpi(cols,'sample'); % fallback: all numeric except 'Sample'
end
data = T{:,mask};
data = double(data);
end