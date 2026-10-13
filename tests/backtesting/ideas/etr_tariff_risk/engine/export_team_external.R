# Export only after the byte-identical team external-path script has completed.
team <- Sys.getenv("TEAM_SBVAR_R")
if (!file.exists(team)) stop("Pinned team script missing")
sys.source(team,envir=.GlobalEnv)
required <- c("post","A_draws","B_draws","fc","mu","sdv","vars","xvars","x_future","xmu","xsd","exog_fc")
if (!all(vapply(required,exists,logical(1),envir=.GlobalEnv,inherits=FALSE))) stop("Required surviving draws unavailable; no refit permitted")
rng <- .Random.seed
objects <- list(A=A_draws,B=B_draws,forecast=fc,mean=mu,scale=sdv,
    exogenous_future=x_future,exogenous_mean=xmu,exogenous_scale=xsd,exogenous_future_standardized=exog_fc)
for (nm in names(objects)) writeBin(as.double(objects[[nm]]),file.path(out_dir,paste0(nm,".f64")),size=8,endian="little")
saveRDS(post$posterior,file.path(out_dir,"all_retained_posterior.rds"),version=3)
saveRDS(rng,file.path(out_dir,"forecast_end_rng.rds"),version=3)
write.csv(data.frame(variable=vars,mean=mu,scale=sdv),file.path(out_dir,"scaling.csv"),row.names=FALSE)
write.csv(data.frame(variable=xvars,mean=xmu,scale=xsd),file.path(out_dir,"exogenous_scaling.csv"),row.names=FALSE)
write.csv(data.frame(N=N,A_columns=dim(A_draws)[2],S=S_draws,p=p,horizon=horizon,seed=seed,burn=burn,
    exogenous_columns=K,R=as.character(getRversion()),bsvars=as.character(packageVersion("bsvars"))),file.path(out_dir,"metadata.csv"),row.names=FALSE)
stopifnot(identical(rng,.Random.seed))
writeLines("TRUE",file.path(out_dir,"export_rng_unchanged.txt"))
