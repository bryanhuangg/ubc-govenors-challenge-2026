# Estimate a structural BVAR with the bsvars package and write forecasts (and
# optionally impulse responses) to CSV. Called by bsvars.py; not meant to be
# run by hand, but you can:
#
#   Rscript bsvars_fit.R <panel.csv> <out_dir> <p> <S> <burn> <horizon> <irf_horizon> <seed> <stationary> <standardize> <shrink> <hyper_s_AA> <exogenous> <exo_path>
#
# panel.csv      one column per variable in structural order (first = ordered
#                first, lower-triangular identification), no date column;
#                exogenous columns may sit anywhere, they are split off
# stationary     comma-separated 0/1 per column; 1 = prior mean of zero on the
#                own lag, 0 = random-walk prior mean (bsvars' `stationary`);
#                ignored for exogenous columns
# exogenous      comma-separated 0/1 per column; 1 = the column enters every
#                equation as a regressor (its current value; bsvars adds no
#                lags of it) and has no equation of its own: the X in SVAR-X
# exo_path       how the exogenous columns run over the forecast horizon:
#                "hold" keeps each at its last value (a no-change path), or a
#                CSV path with <horizon> rows and one column per exogenous
#                variable, in data units (a scenario path)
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
#
# Writes forecast.csv (variable, horizon, mean, median, q05, q16, q84, q95)
# and, if asked, irf.csv (variable, shock, horizon, median, q16, q84), all in
# data units.

args <- commandArgs(trailingOnly = TRUE)
if (length(args) != 14) stop("expected 14 arguments, got ", length(args))
panel_csv <- args[1]; out_dir <- args[2]
p <- as.integer(args[3]); S <- as.integer(args[4]); burn <- as.integer(args[5])
horizon <- as.integer(args[6]); irf_horizon <- as.integer(args[7]); seed <- as.integer(args[8])
stationary <- as.logical(as.integer(strsplit(args[9], ",")[[1]]))
standardize <- as.integer(args[10]) == 1L
shrink <- as.numeric(args[11]); hyper_s_AA <- as.numeric(args[12])
exogenous <- as.logical(as.integer(strsplit(args[13], ",")[[1]]))
exo_path <- args[14]

suppressMessages(library(bsvars))
all_y <- as.matrix(read.csv(panel_csv, check.names = FALSE))
if (length(stationary) != ncol(all_y)) stop("stationary flags do not match the number of columns")
if (length(exogenous) != ncol(all_y)) stop("exogenous flags do not match the number of columns")
y <- all_y[, !exogenous, drop = FALSE]; x <- all_y[, exogenous, drop = FALSE]
stationary <- stationary[!exogenous]
vars <- colnames(y); N <- ncol(y); K <- ncol(x); xvars <- colnames(x)

mu <- if (standardize) colMeans(y) else rep(0, N)
sdv <- if (standardize) apply(y, 2, sd) else rep(1, N)
z <- sweep(sweep(y, 2, mu, "-"), 2, sdv, "/")
xmu <- if (standardize && K > 0) colMeans(x) else rep(0, K)
xsd <- if (standardize && K > 0) apply(x, 2, sd) else rep(1, K)
xz <- if (K > 0) sweep(sweep(x, 2, xmu, "-"), 2, xsd, "/") else NULL
# The exogenous path over the forecast horizon, in standardised units.
x_future <- NULL
if (K > 0) {
  x_future <- if (exo_path == "hold") {
    matrix(rep(xz[nrow(xz), ], each = horizon), nrow = horizon)
  } else {
    xf <- as.matrix(read.csv(exo_path, check.names = FALSE))[, xvars, drop = FALSE]
    if (nrow(xf) != horizon) stop("exogenous path must have ", horizon, " rows")
    sweep(sweep(xf, 2, xmu, "-"), 2, xsd, "/")
  }
}

set.seed(seed)
spec <- specify_bsvar$new(data = z, p = p, exogenous = xz, stationary = stationary)
if (shrink != 1) spec$prior$A_V_inv <- spec$prior$A_V_inv * shrink
if (hyper_s_AA != 10) spec$prior$hyper_s_AA <- hyper_s_AA
post <- estimate(spec, S = burn, show_progress = FALSE)
post <- estimate(post, S = S, show_progress = FALSE)

q <- function(x) c(mean = mean(x), median = median(x), q05 = quantile(x, .05, names = FALSE),
                   q16 = quantile(x, .16, names = FALSE), q84 = quantile(x, .84, names = FALSE),
                   q95 = quantile(x, .95, names = FALSE))

fc <- forecast(post, horizon = horizon, exogenous_forecast = x_future)$forecasts  # N x horizon x S, standardised units
rows <- list()
for (i in seq_len(N)) for (h in seq_len(horizon))
  rows[[length(rows) + 1]] <- data.frame(variable = vars[i], horizon = h, t(q(fc[i, h, ] * sdv[i] + mu[i])))
# Exogenous columns are reported as the path they were given, so every input column has rows.
if (K > 0) for (j in seq_len(K)) for (h in seq_len(horizon))
  rows[[length(rows) + 1]] <- data.frame(variable = xvars[j], horizon = h, t(q(rep(x_future[h, j] * xsd[j] + xmu[j], 2))))
write.csv(do.call(rbind, rows), file.path(out_dir, "forecast.csv"), row.names = FALSE)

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
