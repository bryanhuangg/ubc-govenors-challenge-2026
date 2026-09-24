# Frequentist VAR by least squares with the vars package, with a recursive
# (Cholesky) structural identification for the impulse responses. Called by
# svar.py.
#
#   Rscript svar_fit.R <panel.csv> <out_dir> <p> <horizon> <irf_horizon>
#
# Forecasts do not depend on the identification: an SVAR forecasts exactly
# like the reduced-form VAR it is built on. Identification only matters for
# irf.csv, written when irf_horizon > 0 (point responses to one-standard-
# deviation shocks in column order; no bands).
#
# Writes forecast.csv (variable, horizon, mean, median, q05, q16, q84, q95).
# mean = median = the point forecast; the quantiles come from the normal
# forecast-error bands vars::predict returns.

args <- commandArgs(trailingOnly = TRUE)
if (length(args) != 5) stop("expected 5 arguments, got ", length(args))
panel_csv <- args[1]; out_dir <- args[2]
p <- as.integer(args[3]); horizon <- as.integer(args[4]); irf_horizon <- as.integer(args[5])

suppressMessages(library(vars))
y <- as.matrix(read.csv(panel_csv, check.names = FALSE))
vars_ <- colnames(y); N <- ncol(y)

v <- VAR(y, p = p, type = "const")
rows <- list()
for (ci in c(0.68, 0.90)) {
  pr <- predict(v, n.ahead = horizon, ci = ci)
  for (i in seq_len(N)) {
    m <- pr$fcst[[vars_[i]]]
    for (h in seq_len(horizon)) {
      key <- paste(i, h)
      if (is.null(rows[[key]])) rows[[key]] <- data.frame(variable = vars_[i], horizon = h, mean = m[h, "fcst"], median = m[h, "fcst"])
      if (ci == 0.68) { rows[[key]]$q16 <- m[h, "lower"]; rows[[key]]$q84 <- m[h, "upper"] }
      else { rows[[key]]$q05 <- m[h, "lower"]; rows[[key]]$q95 <- m[h, "upper"] }
    }
  }
}
out <- do.call(rbind, rows)[, c("variable", "horizon", "mean", "median", "q05", "q16", "q84", "q95")]
write.csv(out, file.path(out_dir, "forecast.csv"), row.names = FALSE)

if (irf_horizon > 0) {
  Amat <- diag(N); Amat[lower.tri(Amat)] <- NA
  sv <- SVAR(v, Amat = Amat, estmethod = "direct")
  ir <- irf(sv, n.ahead = irf_horizon, boot = FALSE)
  rows <- list()
  for (j in seq_len(N)) {   # ir$irf[[shock]] is (h+1) x N, columns = responding variables
    m <- ir$irf[[vars_[j]]]
    for (i in seq_len(N)) for (h in 0:irf_horizon)
      rows[[length(rows) + 1]] <- data.frame(variable = vars_[i], shock = vars_[j], horizon = h, median = m[h + 1, i])
  }
  write.csv(do.call(rbind, rows), file.path(out_dir, "irf.csv"), row.names = FALSE)
}
