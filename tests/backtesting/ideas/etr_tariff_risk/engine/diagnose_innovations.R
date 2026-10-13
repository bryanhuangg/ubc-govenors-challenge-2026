# Generic MCMC diagnostics only. This script never estimates an economic model.
args <- commandArgs(trailingOnly = TRUE)
folder <- args[1]
suppressPackageStartupMessages(library(posterior))
seeds <- 1:4
chain_dirs <- file.path(folder, paste0("chain", seeds), "export")
S <- as.integer(read.csv(file.path(folder,"chain1","export","metadata.csv"))$S[1])
flatten <- function(x, prefix = "") {
  if (is.list(x)) {
    out <- list()
    for (nm in names(x)) out <- c(out, flatten(x[[nm]], if (nzchar(prefix)) paste(prefix,nm,sep=".") else nm))
    return(out)
  }
  if (!is.numeric(x)) return(list())
  dimensions <- dim(x)
  if (is.null(dimensions)) {
    if (length(x) != S) return(list())
    out <- list(as.numeric(x));names(out) <- prefix;return(out)
  }
  if (tail(dimensions, 1) != S) return(list())
  count <- length(x) / S
  matrix_x <- matrix(x, nrow = count, ncol = S)
  subscripts <- arrayInd(seq_len(count), dimensions[-length(dimensions)])
  out <- lapply(seq_len(count), function(i) as.numeric(matrix_x[i,]))
  names(out) <- vapply(seq_len(count),function(i) paste0(prefix,"[",paste(subscripts[i,],collapse=","),"]"),character(1))
  out
}
parameters <- lapply(chain_dirs, function(path) flatten(readRDS(file.path(path,"all_retained_posterior.rds"))))
stopifnot(all(vapply(parameters, function(x) identical(names(x),names(parameters[[1]])),logical(1))))
extra_names <- read.csv(file.path(folder,"derived_names.csv"),stringsAsFactors=FALSE)
extra <- lapply(chain_dirs, function(path) {
  values <- readBin(file.path(path,"derived.f64"),"double",n=S*nrow(extra_names),size=8,endian="little")
  stopifnot(length(values)==S*nrow(extra_names))
  matrix(values,nrow=S,ncol=nrow(extra_names))
})
all_names <- c(names(parameters[[1]]),extra_names$variable)
rows <- vector("list",length(all_names))
for (i in seq_along(all_names)) {
  name <- all_names[i]
  if (i<=length(parameters[[1]])) {
    x <- do.call(cbind,lapply(parameters,function(p) p[[i]]))
    expected_constant <- (grepl("^B\\[[0-9]+,[0-9]+\\]$",name) && all(x==0)) ||
      (grepl("^lambda\\[",name) && all(x==1)) ||
      (grepl("^df\\[",name) && all(x==3))
  } else {
    j <- i-length(parameters[[1]])
    x <- do.call(cbind,lapply(extra,function(m) m[,j]))
    expected_constant <- extra_names$expected_constant[j] == 1
  }
  constant <- all(is.finite(x)) && all(x==x[1])
  if (expected_constant && !constant) stop(paste("Expected deterministic restriction varies:",name))
  if (expected_constant) {
    rows[[i]] <- data.frame(variable=name,expected_constant=TRUE,mean=mean(x),sd=0,
                            rhat=NA,ess_bulk=NA,ess_tail=NA,mcse_mean=NA,
                            mcse_q05=NA,mcse_median=NA,mcse_q95=NA)
  } else {
    qs <- mcse_quantile(x,probs=c(.05,.5,.95),names=FALSE)
    rows[[i]] <- data.frame(variable=name,expected_constant=FALSE,mean=mean(x),sd=sd(as.vector(x)),
                            rhat=rhat(x),ess_bulk=ess_bulk(x),ess_tail=ess_tail(x),mcse_mean=mcse_mean(x),
                            mcse_q05=qs[1],mcse_median=qs[2],mcse_q95=qs[3])
  }
}
write.csv(do.call(rbind,rows),file.path(folder,"mcmc_diagnostics.csv"),row.names=FALSE)
writeLines(capture.output(sessionInfo()),file.path(folder,"diagnostic_session_info.txt"))
writeLines(as.character(packageVersion("posterior")),file.path(folder,"posterior_version.txt"))
cat("Diagnosed",length(all_names),"quantities, including deterministic restrictions.\n")
