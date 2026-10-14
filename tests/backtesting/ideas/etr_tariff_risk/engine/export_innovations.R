# Posterior-only export. No estimator, prior, seed or forecasting substitutions.
team_path <- Sys.getenv("TEAM_SBVAR_R")
if (!file.exists(team_path)) stop("Original team R script missing")
sys.source(team_path, envir = .GlobalEnv)
if (!all(vapply(c("A_draws", "B_draws", "post", "irf", "fc", "mu", "sdv"),
                exists, logical(1), envir = .GlobalEnv, inherits = FALSE)))
  stop("Original required draws are unavailable; stop rather than refit")
export_rng <- .Random.seed
objects <- list(A = A_draws, B = B_draws, irf = irf, forecast = fc,
                mean = mu, scale = sdv, state = lag_x)
for (nm in names(objects))
  writeBin(as.double(objects[[nm]]), file.path(out_dir, paste0(nm, ".f64")),
           size = 8, endian = "little")
saveRDS(post$posterior, file.path(out_dir, "all_retained_posterior.rds"), version = 3)
saveRDS(objects, file.path(out_dir, "original_objects.rds"), version = 3)
write.csv(data.frame(variable = vars, mean = mu, scale = sdv),
          file.path(out_dir, "scaling.csv"), row.names = FALSE)
write.csv(data.frame(N = N, K = dim(A_draws)[2], S = S_draws, p = p,
                     horizon = horizon, irf_horizon = irf_horizon, seed = seed,
                     burn = burn, bsvars = as.character(packageVersion("bsvars")),
                     R = as.character(getRversion())),
          file.path(out_dir, "metadata.csv"), row.names = FALSE)
writeLines(capture.output(str(post$posterior)),file.path(out_dir,"posterior_structure.txt"))
writeLines(capture.output(str(spec$starting_values)),file.path(out_dir,"available_spec_starting_values.txt"))
stopifnot(identical(export_rng, .Random.seed))
writeLines("TRUE", file.path(out_dir, "export_rng_unchanged.txt"))
