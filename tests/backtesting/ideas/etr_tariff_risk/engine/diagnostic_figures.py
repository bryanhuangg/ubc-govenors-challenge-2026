"""Read posterior files for trace/rank displays, never estimate or modify samples."""
from pathlib import Path
import json, os, subprocess
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.stats import rankdata

RUN=Path(os.environ['ETR_RISK_RUN']).resolve()
OUT=RUN/'completed_supplement'
OUT.mkdir(exist_ok=True)
status=json.loads((RUN/'execution_status.json').read_text(encoding='utf-8'))
assert status['status']!='running'
design=json.loads((RUN/'locked_design.json').read_text(encoding='utf-8'))
source=(RUN/'code/diagnose.R').read_text(encoding='utf-8')
flatten=source[source.index('flatten <- function'):source.index('parameters <- lapply')]
r_source='''args <- commandArgs(trailingOnly=TRUE)
folder <- args[1]; destination <- args[2]; S <- 5000L
'''+flatten+'''
selected <- read.csv(file.path(destination,"selected_names.csv"),stringsAsFactors=FALSE)$variable
extra_names <- read.csv(file.path(folder,"derived_names.csv"),stringsAsFactors=FALSE)$variable
rows <- list()
for (chain in 1:4) {
  path <- file.path(folder,paste0("chain",chain),"export")
  pars <- flatten(readRDS(file.path(path,"all_retained_posterior.rds")))
  extra <- matrix(readBin(file.path(path,"derived.f64"),"double",n=S*length(extra_names),size=8,endian="little"),nrow=S)
  for (name in selected) {
    x <- if (name %in% names(pars)) pars[[name]] else extra[,match(name,extra_names)]
    stopifnot(length(x)==S,all(is.finite(x)))
    rows[[length(rows)+1]] <- data.frame(variable=name,chain=chain,iteration=1:S,value=x)
  }
}
write.csv(do.call(rbind,rows),file.path(destination,"trace_values_full.csv"),row.names=FALSE)
'''
rpath=RUN/'code/export_diagnostic_traces.R'
rpath.write_text(r_source,encoding='utf-8')
selected_records=[]
for c in design['configs']:
    folder=RUN/'results'/c['key']
    if not (folder/'gate.json').exists():continue
    diag=pd.read_csv(folder/'mcmc_diagnostics.csv');free=diag[~diag.expected_constant]
    k=6*c['lags']+2
    names=list(dict.fromkeys([free.sort_values('rhat',ascending=False).iloc[0].variable,
        free.sort_values('ess_bulk').iloc[0].variable,free.sort_values('ess_tail').iloc[0].variable,
        f'A[5,{k}]','companion_spectral_radius','effect.persistent_1pp.h10.CPI_TOTAL']))
    destination=OUT/c['key'];destination.mkdir(exist_ok=False)
    pd.DataFrame({'variable':names}).to_csv(destination/'selected_names.csv',index=False)
    proc=subprocess.run([r'D:\R-4.5.2\bin\Rscript.exe',str(rpath),str(folder),str(destination)],capture_output=True,text=True)
    (destination/'export_stdout.txt').write_text(proc.stdout,encoding='utf-8')
    (destination/'export_stderr.txt').write_text(proc.stderr,encoding='utf-8')
    assert proc.returncode==0,proc.stderr
    values=pd.read_csv(destination/'trace_values_full.csv')
    fig,axes=plt.subplots(len(names),2,figsize=(15,2.4*len(names)),squeeze=False,constrained_layout=True)
    for i,name in enumerate(names):
        x=values[values.variable==name].copy();ranks=rankdata(x.value)
        colors=['#21618c','#ba4a00','#148f77','#884ea0']
        for chain,color in zip((1,2,3,4),colors):
            y=x[x.chain==chain]
            # Display every tenth iteration only for legibility; all values remain in CSV and all diagnostics.
            axes[i,0].plot(y.iteration.iloc[::10],y.value.iloc[::10],color=color,lw=.45,alpha=.7,label=f'chain {chain}')
            axes[i,1].hist(ranks[x.chain.to_numpy()==chain],bins=np.linspace(.5,len(x)+.5,21),histtype='step',color=color,label=f'chain {chain}')
        row=free[free.variable==name].iloc[0]
        axes[i,0].set_title(f'{name} | Rhat {row.rhat:.4f}, bulk ESS {row.ess_bulk:.0f}, tail ESS {row.ess_tail:.0f}',fontsize=10)
        axes[i,0].set_xlabel('Retained iteration (display every tenth)')
        axes[i,1].set_title('Pooled rank distribution by chain',fontsize=10);axes[i,1].set_xlabel('Rank among all 20,000 retained draws')
        selected_records.append(dict(configuration=c['key'],**row.to_dict()))
    axes[0,0].legend(fontsize=7,ncol=4);fig.suptitle(c['key']+' | diagnostic-selected quantities and CPI coefficient/effect; no samples filtered')
    fig.savefig(OUT/('traces_'+c['key']+'.png'),dpi=130,bbox_inches='tight');plt.close(fig)
pd.DataFrame(selected_records).to_csv(OUT/'selected_trace_diagnostics.csv',index=False)
print(json.dumps(dict(configurations=len(status['completed']),selected_quantities=len(selected_records)),indent=2))
