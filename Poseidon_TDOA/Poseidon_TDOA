function Poseidon_TDOA
% POSEIDON TDOA MATLAB app
% - Radar-style display refreshing every 0.5 s
% - Modes: "simulate" or "files" (HSDC Pro .bin/.csv)
% - GCC-PHAT TDOA + Gauss-Newton multilateration

%% -------------------- USER SETTINGS --------------------
dataMode   = "simulate";                 % "simulate" or "files"
watchDir   = "C:\HSDC\captures";         % folder HSDC Pro writes to (only if dataMode="files")
fileGlob   = "*.bin";                    % "*.bin" or "*.csv" or "*.*" (files mode)
fs         = 80000;                      % sample rate (Hz)
nch        = 4;                          % number of channels in capture (.bin)
adcDtype   = "int16";                    % HSDC Pro export dtype for .bin
maxTau     = 0.010;                      % +/- tau limit (s) for GCC-PHAT search window (optional)
c_sound    = 1500.0;                     % m/s (adjust with temp/salinity later)
refIdx     = 1;                          % reference hydrophone index (1-based)
plotRange  = 2.0;                        % meters radius shown in radar plot
refreshSec = 0.5;                        % GUI update period (s)

% Hydrophone positions (meters) [M x 3]
hpos = [ 0.00  0.00  0.00;
         0.30  0.00  0.00;
         0.30  0.30  0.00;
         0.00  0.30  0.00 ];

%% -------------------- GUI --------------------
f = figure('Name','POSEIDON TDOA','NumberTitle','off','Color','w','Position',[100 100 800 650]);
ax = axes('Parent',f,'Position',[0.08 0.15 0.85 0.80]); hold(ax,'on'); axis(ax,'equal');
xlabel(ax,'X (m)'); ylabel(ax,'Y (m)'); title(ax,'Underwater TDOA Radar');
xlim(ax,[-plotRange plotRange]); ylim(ax,[-plotRange plotRange]);

% Range rings
th = linspace(0,2*pi,360);
for r = 0.5:0.5:plotRange
    plot(ax, r*cos(th), r*sin(th), ':', 'LineWidth', 0.75, 'Color',[0.7 0.7 0.7]);
end

% Hydrophones
hp = plot(ax, hpos(:,1), hpos(:,2), 'ks','MarkerFaceColor','k','MarkerSize',8);
text(ax, hpos(:,1)+0.03, hpos(:,2), compose('H%d', (1:size(hpos,1))'), 'Color','k');

% Target marker (updated each tick)
tgt = plot(ax, NaN, NaN, 'ro', 'MarkerFaceColor','r', 'MarkerSize',8);

% Status text
statusTxt = uicontrol('Style','text','Parent',f,'Units','normalized',...
    'Position',[0.08 0.02 0.84 0.08],'BackgroundColor','w','FontSize',10,...
    'HorizontalAlignment','left','String','Status: starting...');

%% -------------------- TIMER LOOP --------------------
t = timer('ExecutionMode','fixedRate','Period',refreshSec,'TimerFcn',@tick,'StartDelay',0.1);
cleanup = onCleanup(@cleanupTimer);
start(t);

    function tick(~,~)
        try
            % 1) Acquire data
            switch dataMode
                case "simulate"
                    [data, meta] = simBlock(hpos, fs);
                case "files"
                    [data, meta] = loadLatestBlock(watchDir, fileGlob, fs, nch, adcDtype);
                otherwise
                    error('Unknown dataMode: %s', dataMode);
            end

            if isempty(data)
                status('No data found. Waiting...');
                return;
            end

            % 2) Estimate TDOAs relative to refIdx
            tdoas = estimateTDOAs(data, fs, refIdx, maxTau);

            % 3) Solve position (2D from XY of hydrophones; Z fixed to 0 here)
            pos = multilaterationGN(hpos, tdoas, c_sound, refIdx);

            % 4) Update plot
            set(tgt,'XData',pos(1),'YData',pos(2));
            status(sprintf('File: %s | fs=%.0f Hz | TDOAs (ms): %s | Pos: [%.3f, %.3f, %.3f] m',...
                meta.source, fs, sprintf('%.3f ',1e3*tdoas(:)'), pos));

        catch e
            status(['Error: ' e.message]);
        end
    end

    function status(s)
        if isstruct(s)
            set(statusTxt,'String',sprintf('Status: %s',jsonencode(s)));
        else
            set(statusTxt,'String',['Status: ' s]);
        end
        drawnow limitrate;
    end
end