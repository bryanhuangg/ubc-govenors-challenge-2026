"""Execute the original R estimator and audit retained ETR innovation responses.

No estimation equations are implemented here. IRFs come directly from the
original team's compute_impulse_responses call and are normalized per draw.
"""
from pathlib import Path
from datetime import datetime,timezone
import os,sys,json,hashlib,subprocess,traceback,csv,itertools
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

RUN=Path(os.environ['ETR_EXTENSION_RUN']).resolve()
BEFORE=json.loads((RUN/'before.json').read_text(encoding='utf-8'))
ROOT=Path(BEFORE['original_root'])
ORIGINAL=RUN/'workspace/src/models/bsvars_fit.R'
ENV=os.environ.copy();ENV['TEAM_SBVAR_R']=str(ORIGINAL)
if not ENV.get('RSCRIPT'):
    import importlib.util
    loader=importlib.util.spec_from_file_location('extension_r_path',ROOT/'src/models/_r.py')
    plumbing=importlib.util.module_from_spec(loader);sys.modules[loader.name]=plumbing;loader.loader.exec_module(plumbing)
    ENV['RSCRIPT']=str(plumbing.rscript_path())
S_DRAWS=int(os.environ.get('ETR_EXTENSION_RETAINED','5000'))
BURN=int(os.environ.get('ETR_EXTENSION_BURN','1000'))
SIX=["BCPI_GROWTH","USDCAD","GDP_GROWTH","UNEMP","CPI_TOTAL","POLICY_RATE"]
ORDERS={"main":["BCPI_GROWTH","ETR",*SIX[1:]],"etr_first":["ETR",*SIX],
        "fx_before_etr":["BCPI_GROWTH","USDCAD","ETR",*SIX[2:]]}
STATIONARY={"BCPI_GROWTH","GDP_GROWTH","UNEMP","CPI_TOTAL"}
LABEL="exploratory ETR-augmented SBVAR"
PROVENANCE="Original team SBVAR estimator, with an additional posterior-export and scenario-analysis layer."

def now():return datetime.now(timezone.utc).isoformat()
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def write_json(p,x):Path(p).write_text(json.dumps(x,indent=2,allow_nan=False),encoding="utf-8")
def log(*x):print(now(),*x,flush=True)

def check_integrity():
    original=[p for p,h in BEFORE["original_sha256"].items() if not (ROOT/p).is_file() or sha(ROOT/p)!=h]
    copy=[p for p,h in BEFORE["original_sha256"].items() if p.startswith("src/models/") and sha(RUN/"workspace"/p)!=h]
    inputs=[p for p,h in BEFORE["inputs_sha256"].items() if sha(RUN/"inputs"/p)!=h]
    assert not original and not copy and not inputs,(original,copy,inputs)
    return dict(original_changed=original,copy_models_changed=copy,input_snapshots_changed=inputs,source_R_sha256=sha(ORIGINAL))

def invoke(script,args,folder):
    folder.mkdir(parents=True,exist_ok=True)
    cmd=[ENV["RSCRIPT"],str(script),*map(str,args)]
    started=now();proc=subprocess.run(cmd,capture_output=True,text=True,env=ENV)
    (folder/"stdout.txt").write_text(proc.stdout,encoding="utf-8")
    (folder/"stderr.txt").write_text(proc.stderr,encoding="utf-8")
    write_json(folder/"invocation.json",dict(command=cmd,returncode=proc.returncode,started_utc=started,finished_utc=now()))
    if proc.returncode:raise RuntimeError(f"R failed; no substitute or retry with changed settings: {folder}\n{proc.stderr[-3000:]}")

def decode(folder):
    m=pd.read_csv(folder/"metadata.csv").iloc[0];n,k,s,p=(int(m[x]) for x in ("N","K","S","p"))
    def read(name,shape):
        raw=np.fromfile(folder/(name+".f64"),dtype="<f8")
        assert raw.size==np.prod(shape),(name,raw.size,shape)
        return raw.reshape(shape,order="F")
    names=pd.read_csv(folder/"scaling.csv").variable.tolist()
    return dict(A=read("A",(n,k,s)).transpose(2,0,1),B=read("B",(n,n,s)).transpose(2,0,1),
                raw_irf=read("irf",(n,n,17,s)).transpose(3,2,0,1),
                forecast=read("forecast",(n,10,s)).transpose(2,1,0),
                mean=read("mean",(n,)),scale=read("scale",(n,)),names=names,n=n,s=s,p=p)

def process_chain(folder,names,p):
    d=decode(folder);assert d["names"]==names and d["s"]==S_DRAWS and d["p"]==p
    assert all(np.isfinite(d[x]).all() for x in ("A","B","raw_irf","forecast","scale"))
    # Verify original one-SD IRF and predictive summaries against the original CSVs.
    original_irf=pd.read_csv(folder/"irf.csv");irf_errors=[]
    for row in original_irf.itertuples():
        samples=d["raw_irf"][:,row.horizon,names.index(row.variable),names.index(row.shock)]*d["scale"][names.index(row.variable)]
        qs=np.quantile(samples,[.16,.5,.84])
        irf_errors.extend(abs(qs-np.array([row.q16,row.median,row.q84])))
    original_fc=pd.read_csv(folder/"forecast.csv");fc_errors=[]
    fc=d["forecast"]*d["scale"]+d["mean"]
    for row in original_fc.itertuples():
        x=fc[:,row.horizon-1,names.index(row.variable)]
        qs=np.quantile(x,[.05,.16,.5,.84,.95])
        fc_errors.extend(abs(qs-np.array([row.q05,row.q16,row.median,row.q84,row.q95])))
        fc_errors.append(abs(x.mean()-row.mean))
    assert max(irf_errors)<1e-10 and max(fc_errors)<1e-10
    n=d["n"]
    companion=np.zeros((S_DRAWS,n*p,n*p));companion[:,:n]=d["A"][:,:,:-1]
    if p>1:companion[:,n:,:-n]=np.eye(n*(p-1))
    roots=np.abs(np.linalg.eigvals(companion)).max(axis=1)
    derived=[roots[:,None]];derived_names=[dict(variable="companion_spectral_radius",expected_constant=0)]
    summary=dict(irf_summary_max_error=float(max(irf_errors)),forecast_summary_max_error=float(max(fc_errors)),
                 unstable_draw_fraction=float(np.mean(roots>=1)),root_median=float(np.median(roots)),root_q95=float(np.quantile(roots,.95)))
    response=None
    if "ETR" in names:
        j=names.index("ETR")
        raw=d["raw_irf"][:,:,:,j]*d["scale"][None,None,:]
        denominator=raw[:,0,j]
        if not np.isfinite(denominator).all() or np.any(np.abs(denominator)<1e-12):
            raise RuntimeError("ETR impact denominator is nonfinite/near zero; no draws discarded")
        response=raw/denominator[:,None,None]
        assert np.max(np.abs(response[:,0,j]-1))<1e-12 and np.isfinite(response).all()
        # Check the original impact matrix by its defining residual, without
        # introducing an independently re-inverted numerical initial condition.
        impact=d["raw_irf"][:,0]
        impact_residual=float(np.max(np.abs(np.einsum("sij,sjk->sik",d["B"],impact)-np.eye(n))))
        assert impact_residual<1e-10
        own=impact[:,j,j]*d["scale"][j]
        assert np.all(np.abs(own)>1e-12)
        shock_sd=1/own
        check_standard=np.zeros_like(response);check_standard[:,0]=impact[:,:,j]
        for h in range(1,17):
            for lag in range(1,min(p,h)+1):
                check_standard[:,h]+=np.einsum("sij,sj->si",d["A"][:,:,(lag-1)*n:lag*n],check_standard[:,h-lag])
        check=check_standard*d["scale"]/own[:,None,None]
        propagation_error=float(np.max(np.abs(response-check)))
        assert propagation_error<1e-10
        summary.update(original_impact_matrix_residual=impact_residual,
                       verification_method="Original B*impact identity and original-h0 lag propagation; unchanged absolute tolerance 1e-10")
        derived.extend([response.reshape(S_DRAWS,-1),shock_sd[:,None]])
        for h in range(17):
            for i,name in enumerate(names):
                derived_names.append(dict(variable=f"ETR_response.h{h}.{name}",expected_constant=int(h==0 and i<=j)))
        derived_names.append(dict(variable="ETR_innovation_size_in_structural_SD",expected_constant=0))
        summary.update(normalization_h0_max_error=float(np.max(np.abs(response[:,0,j]-1))),
                       min_abs_ETR_impact=float(np.min(np.abs(denominator))),
                       independent_irf_propagation_max_error=propagation_error,
                       shock_SD_q05=float(np.quantile(shock_sd,.05)),shock_SD_median=float(np.median(shock_sd)),
                       shock_SD_q95=float(np.quantile(shock_sd,.95)))
    matrix=np.concatenate(derived,axis=1)
    matrix.astype("<f8").ravel(order="F").tofile(folder/"derived.f64")
    np.savez_compressed(folder/"analysis_draws.npz",response=response if response is not None else np.empty(0),
                        roots=roots,A=d["A"],B=d["B"],forecast=fc)
    return summary,derived_names

def plot_diagnostics(folder,names):
    diag=pd.read_csv(folder/"mcmc_diagnostics.csv")
    free=diag[~diag.expected_constant]
    worst=free.sort_values("rhat",ascending=False).head(6).variable.tolist()
    # Plot response/root traces with actual chain order, plus slow A/B traces.
    available={}
    for seed in range(1,5):
        f=folder/f"chain{seed}/export"
        with np.load(f/"analysis_draws.npz") as z:
            for variable in worst:
                if variable.startswith("ETR_response."):
                    _,h,name=variable.split(".");v=z["response"][:,int(h[1:]),names.index(name)]
                elif variable=="companion_spectral_radius":v=z["roots"]
                elif variable.startswith("A[") or variable.startswith("B["):
                    i,j=[int(x)-1 for x in variable[2:-1].split(",")];v=z[variable[0]][:,i,j]
                else:continue
                available.setdefault(variable,[]).append(v.copy())
    if available:
        fig,axes=plt.subplots(len(available),1,figsize=(11,2.1*len(available)),squeeze=False,constrained_layout=True)
        for ax,(variable,chains) in zip(axes[:,0],available.items()):
            for seed,v in enumerate(chains,1):ax.plot(np.arange(1,S_DRAWS+1),v,lw=.35,alpha=.65,label=f"seed {seed}")
            ax.set_title(variable);ax.legend(ncol=4,fontsize=8);ax.set_xlabel("retained iteration (not thinned)")
        fig.suptitle("Slowest monitored traces — diagnostic, not evidence of convergence")
        fig.savefig(folder/"worst_traces.png",dpi=130);plt.close(fig)
    return diag

def summarize_responses(folder,names,gate_passed):
    if "ETR" not in names:return
    chains=[]
    for seed in range(1,5):
        with np.load(folder/f"chain{seed}/export/analysis_draws.npz") as z:chains.append(z["response"].copy())
    pooled=np.concatenate(chains,axis=0);records=[]
    for h in range(17):
        for i,name in enumerate(names):
            x=pooled[:,h,i];qs=np.quantile(x,[.05,.16,.5,.84,.95])
            records.append(dict(variable=name,horizon=h,q05=qs[0],q16=qs[1],median=qs[2],q84=qs[3],q95=qs[4],
                                probability_positive=float((x>0).mean()),probability_negative=float((x<0).mean()),
                                reliable_for_interpretation=gate_passed,units="100 log USD/CAD" if name=="USDCAD" else "percentage points"))
    pd.DataFrame(records).to_csv(folder/"ETR_innovation_responses.csv",index=False)
    # Exact transformation of each USD/CAD draw, then summarize.
    fx=100*np.expm1(pooled[:,:,names.index("USDCAD")]/100)
    fxrows=[]
    for h in range(17):
        q=np.quantile(fx[:,h],[.05,.16,.5,.84,.95]);fxrows.append(dict(horizon=h,q05=q[0],q16=q[1],median=q[2],q84=q[3],q95=q[4]))
    pd.DataFrame(fxrows).to_csv(folder/"USDCAD_percent_responses.csv",index=False)
    fig,axes=plt.subplots(2,4,figsize=(15,7),constrained_layout=True)
    for ax,name in zip(axes.flat,names):
        i=names.index(name);q=np.quantile(pooled[:,:,i],[.05,.16,.5,.84,.95],axis=0)
        ax.fill_between(range(17),q[0],q[4],alpha=.14,color="#22669b")
        ax.fill_between(range(17),q[1],q[3],alpha=.25,color="#22669b")
        ax.plot(range(17),q[2],color="#22669b");ax.axhline(0,color="grey",lw=.7)
        ax.set_title(name);ax.set_xlabel("quarters after innovation (h0 included)")
        ax.set_ylabel("100 log units" if name=="USDCAD" else "percentage points");ax.grid(alpha=.2)
    axes.flat[-1].axis("off")
    title="ETR innovation responses: +1pp at h0; 68%/90% parameter intervals"
    if not gate_passed:title+="\nCONVERGENCE GATE FAILED — provisional draws, no economic conclusion"
    fig.suptitle(title);fig.savefig(folder/"ETR_innovation_responses.png",dpi=140);plt.close(fig)

def run_configuration(panel,key,names,p,etr_stationary=False):
    folder=RUN/"results"/key;folder.mkdir(parents=True,exist_ok=False)
    panel_file=folder/"panel.csv";panel[names].to_csv(panel_file,index=False)
    stationary=STATIONARY|({"ETR"} if etr_stationary else set())
    flags=",".join("1" if name in stationary else "0" for name in names)
    write_json(folder/"configuration.json",dict(key=key,names=names,lags=p,ETR_stationary=etr_stationary,stationary_flags=flags,
        seeds=[1,2,3,4],draws=S_DRAWS,burn=BURN,panel_sha256=sha(panel_file),status="running"))
    checks=[]
    for seed in range(1,5):
        log(key,"chain",seed,"original R baseline starts")
        chain=folder/f"chain{seed}";original=chain/"original";export=chain/"export"
        tail=[p,S_DRAWS,BURN,10,16,seed,flags,1,1,10,"none"]
        invoke(ORIGINAL,[panel_file,original,*tail],original)
        log(key,"chain",seed,"post-original export starts")
        invoke(RUN/"code/export_original.R",[panel_file,export,*tail],export)
        matches={name:(original/name).read_bytes()==(export/name).read_bytes() for name in ("forecast.csv","irf.csv")}
        assert all(matches.values()),"Original/export baseline outputs differ; stop"
        assert (export/"export_rng_unchanged.txt").read_text().strip()=="TRUE"
        summary,derived_names=process_chain(export,names,p)
        checks.append(dict(seed=seed,byte_identical=matches,export_rng_unchanged=True,**summary))
        pd.DataFrame(derived_names).to_csv(folder/"derived_names.csv",index=False)
        write_json(folder/"chain_validation.json",checks)
        log(key,"chain",seed,"validated",summary)
    log(key,"four-chain diagnostics start")
    invoke(RUN/"code/diagnose.R",[folder],folder/"diagnostic_logs")
    diag=plot_diagnostics(folder,names)
    free=diag[~diag.expected_constant].copy()
    valid=np.isfinite(free[["rhat","ess_bulk","ess_tail","mcse_mean","mcse_q05","mcse_median","mcse_q95"]]).all(axis=1)
    failures=free[(~valid)|(free.rhat>1.01)|(free.ess_bulk<400)|(free.ess_tail<400)]
    failures.to_csv(folder/"failed_mcmc_quantities.csv",index=False)
    gate=bool(len(failures)==0)
    stability=pd.DataFrame([{k:v for k,v in row.items() if k in ("seed","unstable_draw_fraction","root_median","root_q95")} for row in checks])
    stability.to_csv(folder/"stability_by_chain.csv",index=False)
    result=dict(key=key,diagnostic_gate_passed=gate,nonconstant_quantities=len(free),failed_quantities=len(failures),
                max_rhat=float(free.rhat.max()),min_bulk_ess=float(free.ess_bulk.min()),min_tail_ess=float(free.ess_tail.min()),
                invalid_diagnostic_quantities=int((~valid).sum()),all_baseline_files_byte_identical=True,
                unstable_fraction_mean=float(stability.unstable_draw_fraction.mean()),
                failed_by_group=failures.variable.str.split(".",regex=False).str[0].value_counts().to_dict())
    write_json(folder/"gate.json",result)
    summarize_responses(folder,names,gate)
    check_integrity()
    log(key,"GATE",result)
    return result
