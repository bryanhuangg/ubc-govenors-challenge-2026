# Reduced-form Bayesian VAR with the BVAR package (Kuschnig and Vashold):
# Minnesota prior whose overall tightness lambda is estimated by
# Metropolis-Hastings inside the Gibbs sampler. Called by bvar.py.
#
#   Rscript bvar_fit.R <panel.csv> <out_dir> <p> <S> <burn> <horizon> <seed> <stationary>
#
# stationary   comma-separated 0/1 per column; 1 = own-lag prior mean of zero,
#              0 = random walk (BVAR's `b` argument to bv_minnesota)
#
# Writes forecast.csv (variable, horizon, mean, median, q05, q16, q84, q95).
# BVAR scales its prior by each series' AR residual variance, so no
# standardisation is needed here.

args <- commandArgs(trailingOnly = TRUE)
if (length(args) != 8) stop("expected 8 arguments, got ", length(args))
panel_csv <- args[1]; out_dir <- args[2]
p <- as.integer(args[3]); S <- as.integer(args[4]); burn <- as.integer(args[5])
horizon <- as.integer(args[6]); seed <- as.integer(args[7])
stationary <- as.integer(strsplit(args[8], ",")[[1]])

suppressMessages(library(BVAR))
y <- as.matrix(read.csv(panel_csv, check.names = FALSE))
vars <- colnames(y); N <- ncol(y)
if (length(stationary) != N) stop("stationary flags do not match the number of columns")

# Prior scale psi: BVAR sets it automatically from an ARIMA fit per series,
# which fails on short windows with many lags ("non-stationary AR part").
# Use the same quantity computed by least squares: the residual std of a
# univariate AR(p) with constant, floored so a flat series cannot give zero.
ar_resid_sd <- function(x, p) {
  n <- length(x); Y <- x[(p + 1):n]
  X <- cbind(1, sapply(1:p, function(j) x[(p + 1 - j):(n - j)]))
  r <- Y - X %*% qr.solve(X, Y)
  max(sqrt(sum(r^2) / max(length(r) - ncol(X), 1)), 1e-6 * max(abs(x), 1))
}
psi_mode <- apply(y, 2, ar_resid_sd, p = p)

set.seed(seed)
mn <- bv_minnesota(b = ifelse(stationary == 1L, 0, 1),
                   psi = bv_psi(mode = psi_mode, min = psi_mode / 100, max = psi_mode * 100))
run <- bvar(y, lags = p, n_draw = burn + S, n_burn = burn, priors = bv_priors(mn = mn), verbose = FALSE)
fc <- predict(run, horizon = horizon)$fcast  # draws x horizon x N

q <- function(x) c(mean = mean(x), median = median(x), q05 = quantile(x, .05, names = FALSE),
                   q16 = quantile(x, .16, names = FALSE), q84 = quantile(x, .84, names = FALSE),
                   q95 = quantile(x, .95, names = FALSE))
rows <- list()
for (i in seq_len(N)) for (h in seq_len(horizon))
  rows[[length(rows) + 1]] <- data.frame(variable = vars[i], horizon = h, t(q(fc[, h, i])))
write.csv(do.call(rbind, rows), file.path(out_dir, "forecast.csv"), row.names = FALSE)
