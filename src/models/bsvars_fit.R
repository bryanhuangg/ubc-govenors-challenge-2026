# Estimate a structural BVAR with the bsvars package and write forecasts (and
# optionally impulse responses) to CSV. Called by bsvars.py; not meant to be
# run by hand, but you can:
#
#   Rscript bsvars_fit.R <panel.csv> <out_dir> <p> <S> <burn> <horizon> <irf_horizon> <seed> <stationary> <standardize> <shrink> <hyper_s_AA> <dummy_rows> <exogenous> <exo_path> [save_draws]
#
# panel.csv      one column per variable in structural order (first = ordered
#                first, lower-triangular identification), no date column;
#                exogenous columns may sit anywhere, they are split off
# stationary     comma-separated 0/1 per column; 1 = prior mean of zero on the
#                own lag, 0 = random-walk prior mean (bsvars' `stationary`);
#                ignored for exogenous columns
# standardize    1 = centre and scale each column inside this window before
#                estimating, then map forecasts and IRFs back to data units.
#                bsvars' prior precision is the same for every coefficient
#                whatever the regressor's scale, so on raw data (BCPI ~650,
#                rates ~2) the prior is flat for the large series and tight
#                on the constant; standardising makes it mean what it says.
# shrink         multiplies the prior precision on the autoregressive
#                coefficients (A_V_inv); 1 = bsvars default, 10 = ten times tighter
# hyper_s_AA     scale of the third-level hyperprior on the overall shrinkage of the
#                autoregressive coefficients; bsvars default 10, smaller = tighter
# irf_horizon    0 skips the impulse responses
# dummy_rows     comma-separated 1-based rows of panel.csv that each get a pulse
#                dummy (an exogenous 0/1 column, zero in the forecast), or "none"
# exogenous      comma-separated 0/1 per column; 1 = the column enters every
#                equation as a regressor (its current value; bsvars adds no
#                lags of it) and has no equation of its own: the X in SVAR-X
# exo_path       how the exogenous columns run over the forecast horizon:
#                "hold" keeps each at its last value, or a CSV path with
#                <horizon> rows and one column per exogenous variable, in
#                data units (a scenario path)
# save_draws     optional, default 0; 1 also writes draws.csv, every simulated
#                forecast path of the endogenous variables
#
# Writes forecast.csv (variable, horizon, mean, median, q05, q16, q84, q95)
# and, if asked, irf.csv (variable, shock, horizon, median, q16, q84) and
# draws.csv (draw, horizon, one column per endogenous variable), all in
# data units. Always writes stability.csv (draw, max_modulus): the largest
# eigenvalue modulus of each draw's companion matrix; below 1 is stable.

args <- commandArgs(trailingOnly = TRUE)
if (!length(args) %in% 15:16) stop("expected 15 or 16 arguments, got ", length(args))
panel_csv <- args[1]; out_dir <- args[2]
p <- as.integer(args[3]); S <- as.integer(args[4]); burn <- as.integer(args[5])
horizon <- as.integer(args[6]); irf_horizon <- as.integer(args[7]); seed <- as.integer(args[8])
stationary <- as.logical(as.integer(strsplit(args[9], ",")[[1]]))
standardize <- as.integer(args[10]) == 1L
shrink <- as.numeric(args[11]); hyper_s_AA <- as.numeric(args[12])
dummy_rows <- if (args[13] == "none") integer(0) else as.integer(strsplit(args[13], ",")[[1]])
exogenous <- as.logical(as.integer(strsplit(args[14], ",")[[1]]))
exo_path <- args[15]
save_draws <- length(args) == 16 && as.integer(args[16]) == 1L

suppressMessages(library(bsvars))
all_y <- as.matrix(read.csv(panel_csv, check.names = FALSE))
if (length(stationary) != ncol(all_y)) stop("stationary flags do not match the number of columns")
if (length(exogenous) != ncol(all_y)) stop("exogenous flags do not match the number of columns")
y <- all_y[, !exogenous, drop = FALSE]; x <- all_y[, exogenous, drop = FALSE]
stationary <- stationary[!exogenous]
vars <- colnames(y); N <- ncol(y); xvars <- colnames(x); K <- ncol(x)

mu <- if (standardize) colMeans(y) else rep(0, N)
sdv <- if (standardize) apply(y, 2, sd) else rep(1, N)
z <- sweep(sweep(y, 2, mu, "-"), 2, sdv, "/")
# Exogenous block: the named columns first, then the pulse dummies. exog_fc is the same block
# over the forecast horizon (the given path for the columns, zero for the dummies).
exog <- NULL; exog_fc <- NULL; x_future <- NULL
if (K > 0) {
  xmu <- if (standardize) colMeans(x) else rep(0, K)
  xsd <- if (standardize) apply(x, 2, sd) else rep(1, K)
  x_future <- if (exo_path == "hold") {
    matrix(x[nrow(x), ], horizon, K, byrow = TRUE)
  } else {
    as.matrix(read.csv(exo_path, check.names = FALSE))[, xvars, drop = FALSE]
  }
  if (nrow(x_future) != horizon) stop("exogenous path must have ", horizon, " rows")
  exog <- sweep(sweep(x, 2, xmu, "-"), 2, xsd, "/")
  exog_fc <- sweep(sweep(x_future, 2, xmu, "-"), 2, xsd, "/")
}
if (length(dummy_rows) > 0) {
  pulses <- matrix(0, nrow(y), length(dummy_rows))
  pulses[cbind(dummy_rows, seq_along(dummy_rows))] <- 1
  exog <- cbind(exog, pulses)
  exog_fc <- cbind(exog_fc, matrix(0, horizon, length(dummy_rows)))
}
set.seed(seed)
spec <- specify_bsvar$new(data = z, p = p, stationary = stationary, exogenous = exog)
if (shrink != 1) spec$prior$A_V_inv <- spec$prior$A_V_inv * shrink
if (hyper_s_AA != 10) spec$prior$hyper_s_AA <- hyper_s_AA
post <- estimate(spec, S = burn, show_progress = FALSE)
post <- estimate(post, S = S, show_progress = FALSE)

q <- function(x) c(mean = mean(x), median = median(x), q05 = quantile(x, .05, names = FALSE),
                   q16 = quantile(x, .16, names = FALSE), q84 = quantile(x, .84, names = FALSE),
                   q95 = quantile(x, .95, names = FALSE))

# bsvars::forecast() does not shift lags 2..p forward between horizons (it keeps them at the
# last observed values), so forecasts beyond one step are wrong whenever p > 1. Simulate here.
stopifnot(post$last_draw$get_normal())   # homoskedastic Gaussian shocks with unit variance
A_draws <- post$posterior$A; B_draws <- post$posterior$B; S_draws <- dim(A_draws)[3]
lag_x <- as.vector(t(z[nrow(z):(nrow(z) - p + 1), , drop = FALSE]))   # lag 1 block first
fc <- array(NA_real_, c(N, horizon, S_draws))   # N x horizon x S, standardised units
for (s in seq_len(S_draws)) {
  B_inv <- solve(B_draws[, , s]); x_lag <- lag_x
  for (h in seq_len(horizon)) {
    x_full <- c(x_lag, 1, if (is.null(exog_fc)) NULL else exog_fc[h, ])
    fc[, h, s] <- A_draws[, , s] %*% x_full + B_inv %*% rnorm(N)
    x_lag <- c(fc[, h, s], x_lag[seq_len(N * (p - 1))])
  }
}
# Stability: companion matrix of the lag coefficients, lag 1 block first.
companion <- diag(0, N * p)
if (p > 1) companion[(N + 1):(N * p), 1:(N * (p - 1))] <- diag(N * (p - 1))
max_mod <- vapply(seq_len(S_draws), function(s) {
  companion[1:N, ] <- A_draws[, 1:(N * p), s]
  max(Mod(eigen(companion, only.values = TRUE)$values))
}, numeric(1))
write.csv(data.frame(draw = seq_len(S_draws), max_modulus = max_mod), file.path(out_dir, "stability.csv"), row.names = FALSE)

rows <- list()
for (i in seq_len(N)) for (h in seq_len(horizon))
  rows[[length(rows) + 1]] <- data.frame(variable = vars[i], horizon = h, t(q(fc[i, h, ] * sdv[i] + mu[i])))
# Exogenous columns are reported as the path they were given, so every input column has rows.
for (j in seq_len(K)) for (h in seq_len(horizon))
  rows[[length(rows) + 1]] <- data.frame(variable = xvars[j], horizon = h, t(q(rep(x_future[h, j], 2))))
write.csv(do.call(rbind, rows), file.path(out_dir, "forecast.csv"), row.names = FALSE)

if (save_draws) {
  # fc[i, , ] is horizon x S, so as.vector runs over horizon fastest, then draw
  dr <- data.frame(draw = rep(seq_len(S_draws), each = horizon), horizon = rep(seq_len(horizon), times = S_draws))
  for (i in seq_len(N)) dr[[vars[i]]] <- as.vector(fc[i, , ]) * sdv[i] + mu[i]
  write.csv(dr, file.path(out_dir, "draws.csv"), row.names = FALSE)
}

if (irf_horizon > 0) {
  irf <- compute_impulse_responses(post, horizon = irf_horizon)  # N x N x (h+1) x S, [variable, shock, h, draw]
  rows <- list()
  for (i in seq_len(N)) for (j in seq_len(N)) for (h in 0:irf_horizon) {
    d <- irf[i, j, h + 1, ] * sdv[i]  # response of variable i in its own units
    rows[[length(rows) + 1]] <- data.frame(variable = vars[i], shock = vars[j], horizon = h,
                                           median = median(d), q16 = quantile(d, .16, names = FALSE),
                                           q84 = quantile(d, .84, names = FALSE))
  }
  write.csv(do.call(rbind, rows), file.path(out_dir, "irf.csv"), row.names = FALSE)
}
