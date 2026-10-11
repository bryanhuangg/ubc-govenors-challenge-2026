# Estimate the same bsvars model as bsvars_fit.R; export joint A/B draws.
# Simulation and reporting stay in Python. No bsvars::forecast() call.
args <- commandArgs(trailingOnly=TRUE)
if(length(args)!=7) stop("expected panel, out, p, draws, burn, seed, stationary")
options(digits=17)
suppressMessages(library(bsvars))
y <- as.matrix(read.csv(args[1],check.names=FALSE))
out <- args[2]; p <- as.integer(args[3]); S <- as.integer(args[4])
burn <- as.integer(args[5]); seed <- as.integer(args[6])
stationary <- as.logical(as.integer(strsplit(args[7],",")[[1]]))
stopifnot(length(stationary)==ncol(y),all(is.finite(y)),nrow(y)>p)
z <- scale(y,center=TRUE,scale=TRUE)
stopifnot(all(is.finite(z)))
set.seed(seed)
spec <- specify_bsvar$new(data=z,p=p,stationary=stationary)
post <- estimate(spec,S=burn,show_progress=FALSE)
post <- estimate(post,S=S,show_progress=FALSE)
stopifnot(post$last_draw$get_normal())
A <- post$posterior$A; B <- post$posterior$B
N <- ncol(y); K <- N*p+1L
stopifnot(identical(dim(A),c(N,K,S)))
write.table(t(matrix(A,N*K,S)),file.path(out,"A.csv"),sep=",",row.names=FALSE,col.names=FALSE)
Binv <- t(vapply(seq_len(S),function(s)as.vector(solve(B[,,s])),numeric(N*N)))
write.table(Binv,file.path(out,"Binv.csv"),sep=",",row.names=FALSE,col.names=FALSE)
write.csv(data.frame(bsvars_version=as.character(packageVersion("bsvars")),R_version=as.character(getRversion())),
          file.path(out,"versions.csv"),row.names=FALSE)
