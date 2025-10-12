function x = multilaterationGN(hpos, tdoas, c, refIdx, iters, lambda)
% Robust Gauss–Newton with damping (Levenberg–Marquardt)
% hpos: [M x 3], tdoas: [M x 1] relative to refIdx
if nargin < 5 || isempty(iters),  iters  = 10;     end
if nargin < 6 || isempty(lambda), lambda = 1e-2;   end

hpos  = double(hpos);
tdoas = double(tdoas(:));

% --- Guards ---
if any(~isfinite(tdoas))
    x = [NaN NaN NaN]; return;
end
if size(hpos,1) < 4
    % For 2D you want >=3 (but 4+ gives robustness)
    warning('Few hydrophones: solution may be unstable.');
end

% --- Better initialization: array centroid (z=0) ---
x = mean(hpos,1);
x(3) = 0;

for k = 1:iters
    H = []; r = [];
    r0 = hpos(refIdx,:);
    d0 = norm(x - r0) + eps;

    for i = 1:size(hpos,1)
        if i == refIdx, continue; end
        ri = hpos(i,:);
        di = norm(x - ri) + eps;

        % model residual: (di - d0)/c - tdoa_i
        fi = (di - d0)/c - tdoas(i);
        % Jacobian row
        gi = ((x - ri)/di - (x - r0)/d0)/c;  % 1x3

        H = [H; gi];
        r = [r; -fi];
    end

    % Levenberg–Marquardt step: (H'H + λI) dx = H'r
    A  = H.'*H + lambda*eye(3);
    b  = H.'*r;

    % If still ill-conditioned, bump λ
    if rcond(A) < 1e-8
        A = A + (10*lambda)*eye(3);
    end

    dx = A \ b;
    if ~all(isfinite(dx)), break; end

    x = x + dx.';          % update
    if norm(dx) < 1e-6     % convergence
        break;
    end
end