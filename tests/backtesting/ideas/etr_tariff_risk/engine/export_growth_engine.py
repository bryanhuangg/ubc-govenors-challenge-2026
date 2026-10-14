"""Run pinned team code; audit paired original forecast draws. No estimator implemented here."""
from pathlib import Path
from datetime import datetime,timezone
import json,os,subprocess,hashlib,shutil,traceback,sys
import numpy as np
import pandas as pd

RUN=Path(os.environ["ETR_RISK_RUN"]).resolve()
DESIGN=json.loads((RUN/'locked_design.json').read_text(encoding='utf-8'))
BEFORE=json.loads((RUN/'original_integrity_reference.json').read_text(encoding='utf-8'))
ROOT=Path(BEFORE['original_root'])
TEAM=RUN/'source_team/models/bsvars_fit.R';ORIGINAL=RUN/'source_original/models/bsvars_fit.R'
ENV=os.environ.copy();ENV.update(TEAM_SBVAR_R=str(TEAM))
if not ENV.get('RSCRIPT'):
    import importlib.util
    loader=importlib.util.spec_from_file_location('team_r_path',ROOT/'src/models/_r.py')
    plumbing=importlib.util.module_from_spec(loader);sys.modules[loader.name]=plumbing;loader.loader.exec_module(plumbing)
    ENV['RSCRIPT']=str(plumbing.rscript_path())
NAMES=DESIGN['configs'][0]['endog_order'];SCENARIOS=['reference','persistent_minus1pp','temporary_minus1pp']
def now():return datetime.now(timezone.utc).isoformat()
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def write(p,x):Path(p).write_text(json.dumps(x,indent=2,allow_nan=False),encoding='utf-8')
def log(*args):print(now(),*args,flush=True)
def integrity():
    assert all(sha(ROOT/p)==h for p,h in BEFORE['original_sha256'].items())
    assert sha(TEAM)==DESIGN['team_R_sha256'] and sha(ORIGINAL)==DESIGN['original_R_sha256']
    hashes=json.loads((RUN/'input_hashes.json').read_text(encoding='utf-8'));assert all(sha(RUN/'inputs'/p)==h for p,h in hashes.items())
    return dict(original_files_changed=[],team_R_sha256=sha(TEAM),original_R_sha256=sha(ORIGINAL),frozen_inputs_unchanged=True)
def invoke(script,args,folder):
    cmd=[ENV['RSCRIPT'],str(script),*map(str,args)]
    if folder.exists():
        record=json.loads((folder/'invocation.json').read_text(encoding='utf-8'))
        assert record['command']==cmd and record['returncode']==0, ('Cannot reuse',folder)
        if script.name in ('bsvars_fit.R','export_team_external.R'):
            assert (folder/'forecast.csv').is_file()
        if script.name=='export_team_external.R':
            assert (folder/'all_retained_posterior.rds').is_file() and (folder/'forecast_end_rng.rds').is_file()
        log('REUSE_COMPLETED_RUN',folder)
        return
    folder.mkdir(parents=True,exist_ok=False)
    started=now();proc=subprocess.run(cmd,capture_output=True,text=True,env=ENV)
    (folder/'stdout.txt').write_text(proc.stdout,encoding='utf-8');(folder/'stderr.txt').write_text(proc.stderr,encoding='utf-8')
    write(folder/'invocation.json',dict(command=cmd,started_utc=started,finished_utc=now(),returncode=proc.returncode))
    if proc.returncode:raise RuntimeError(str(folder)+'\n'+proc.stderr[-2500:])
def tail(c,seed):return [c['lags'],5000,1000,10,0,seed,c['stationary_flags'],1,1,10,'none',c['exogenous_flags']]
def decode(folder):
    m=pd.read_csv(folder/'metadata.csv').iloc[0];n,k,s,p,h=(int(m[x]) for x in ('N','A_columns','S','p','horizon'))
    assert n==6 and s==5000 and h==10 and k==n*p+2
    def read(name,shape):
        values=np.fromfile(folder/(name+'.f64'),dtype='<f8');assert values.size==np.prod(shape)
        return values.reshape(shape,order='F')
    d=dict(A=read('A',(n,k,s)).transpose(2,0,1),B=read('B',(n,n,s)).transpose(2,0,1),
      fc=read('forecast',(n,h,s)).transpose(2,1,0),mean=read('mean',(n,)),scale=read('scale',(n,)),
      xmu=read('exogenous_mean',(1,)),xsd=read('exogenous_scale',(1,)),xf=read('exogenous_future',(h,1)),
      xfstd=read('exogenous_future_standardized',(h,1)),p=p)
    assert all(np.isfinite(v).all() for v in d.values() if isinstance(v,np.ndarray))
    return d
def validate_summary(folder,d,xname):
    values=d['fc']*d['scale']+d['mean'];rows=pd.read_csv(folder/'forecast.csv');errors=[]
    for r in rows.itertuples():
        if r.variable==xname:
            errors.extend(abs(np.array([r.mean,r.median,r.q05,r.q16,r.q84,r.q95])-d['xf'][r.horizon-1,0]))
        else:
            x=values[:,r.horizon-1,NAMES.index(r.variable)]
            qs=np.quantile(x,[.05,.16,.5,.84,.95])
            errors.extend(abs(qs-np.array([r.q05,r.q16,r.median,r.q84,r.q95])));errors.append(abs(x.mean()-r.mean))
    error=float(max(errors));assert error<1e-10,error
    return values,error
def run_configuration(c):
    folder=RUN/'results'/c['key'];folder.mkdir(exist_ok=True)
    write(folder/'configuration.json',dict(c,draws=5000,burn=1000,seeds=[1,2,3,4]))
    chain_reports=[];all_effect=[];all_forecast=[]
    for seed in range(1,5):
        chain=folder/f'chain{seed}';chain.mkdir(exist_ok=True);data={};decoded={};checks=[]
        for scenario in SCENARIOS:
            original=chain/('original' if scenario=='reference' else scenario+'/original')
            export=chain/('export' if scenario=='reference' else scenario+'/export')
            if scenario!='reference':original.parent.mkdir(exist_ok=True)
            panel=RUN/'inputs'/f"panel_{c['measurement']}.csv"
            path=RUN/'inputs'/f"path_{c['measurement']}_{scenario}.csv"
            log(c['key'],'chain',seed,scenario,'original starts')
            invoke(TEAM,[panel,original,*tail(c,seed),path],original)
            invoke(RUN/'code/export_team_external.R',[panel,export,*tail(c,seed),path],export)
            assert (original/'forecast.csv').read_bytes()==(export/'forecast.csv').read_bytes()
            assert (export/'export_rng_unchanged.txt').read_text(encoding='utf-8').strip()=='TRUE'
            decoded[scenario]=decode(export)
            data[scenario],error=validate_summary(export,decoded[scenario],c['external_name'])
            checks.append(dict(scenario=scenario,original_export_byte_identical=True,forecast_sha256=sha(original/'forecast.csv'),forecast_summary_max_error=error))
            if scenario!='reference':
                for name in ('A.f64','B.f64','all_retained_posterior.rds','forecast_end_rng.rds'):
                    assert (chain/'export'/name).read_bytes()==(export/name).read_bytes(),(scenario,name)
        d=decoded['reference'];p=c['lags'];n=6;s=5000
        companion=np.zeros((s,n*p,n*p));companion[:,:n]=d['A'][:,:,:n*p]
        if p>1:companion[:,n:,:-n]=np.eye(n*(p-1))
        roots=np.abs(np.linalg.eigvals(companion)).max(axis=1)
        derived=[roots[:,None]];names=[dict(variable='companion_spectral_radius',expected_constant=0)]
        effects={};errors={};ratios={};old_failures={};path_errors={}
        for scenario in SCENARIOS[1:]:
            effects[scenario]=data[scenario]-data['reference']
            delta_x=decoded[scenario]['xfstd']-d['xfstd']
            check=np.zeros((s,10,n))
            for h in range(10):
                check[:,h]=d['A'][:,:,-1]*delta_x[h,0]
                for lag in range(1,min(p,h)+1):
                    check[:,h]+=np.einsum('sij,sj->si',d['A'][:,:,(lag-1)*n:lag*n],check[:,h-lag])
            check*=d['scale']
            absolute_error=np.abs(effects[scenario]-check)
            scale=np.maximum.reduce([np.ones_like(check),np.abs(data['reference']),np.abs(data[scenario]),np.abs(check)])
            bound=1e-10+64*np.finfo(np.float64).eps*scale
            error=float(absolute_error.max())
            ratios[scenario]=float(np.max(absolute_error/bound))
            old_failures[scenario]=int(np.sum(absolute_error>=1e-10))
            assert np.all(absolute_error<=bound),(error,ratios[scenario])
            errors[scenario]=error
            expected=-np.ones(10) if scenario=='persistent_minus1pp' else np.r_[-1.,np.zeros(9)]
            path_errors[scenario]=float(np.max(abs(decoded[scenario]['xf'][:,0]-d['xf'][:,0]-expected)))
            assert path_errors[scenario]<1e-12
            derived.append(effects[scenario].reshape(s,-1))
            names.extend(dict(variable=f'effect.{scenario}.h{h+1}.{v}',expected_constant=0) for h in range(10) for v in NAMES)
        np.concatenate(derived,axis=1).astype('<f8').ravel(order='F').tofile(chain/'export/derived.f64')
        np.savez_compressed(chain/'analysis_draws.npz',roots=roots,reference=data['reference'],**effects)
        pd.DataFrame(names).to_csv(folder/'derived_names.csv',index=False)
        chain_reports.append(dict(seed=seed,checks=checks,posterior_and_RNG_identical_across_paths=True,
            paired_effect_recursion_max_errors=errors,paired_effect_max_error_over_bound=ratios,quantities_failing_old_absolute_rule=old_failures,path_unit_max_errors=path_errors,
            unstable_fraction=float(np.mean(roots>=1)),root_median=float(np.median(roots)),root_q95=float(np.quantile(roots,.95))))
        write(folder/'chain_validation.json',chain_reports)
        all_effect.append(effects);all_forecast.append(data)
        log(c['key'],'chain',seed,'validated; unstable fraction',chain_reports[-1]['unstable_fraction'])
    log(c['key'],'four-chain diagnostics starts')
    invoke(RUN/'code/diagnose.R',[folder],folder/'diagnostic_logs')
    diag=pd.read_csv(folder/'mcmc_diagnostics.csv');free=diag[~diag.expected_constant]
    finite=np.isfinite(free[['rhat','ess_bulk','ess_tail','mcse_mean','mcse_q05','mcse_median','mcse_q95']]).all(axis=1)
    failures=free[(~finite)|(free.rhat>1.01)|(free.ess_bulk<400)|(free.ess_tail<400)]
    failures.to_csv(folder/'failed_mcmc_quantities.csv',index=False)
    result=dict(key=c['key'],diagnostic_gate_passed=failures.empty,max_rhat=float(free.rhat.max()),
        min_bulk_ess=float(free.ess_bulk.min()),min_tail_ess=float(free.ess_tail.min()),failed_quantities=len(failures),
        invalid_quantities=int((~finite).sum()),unstable_fraction=float(np.mean([r['unstable_fraction'] for r in chain_reports])),
        source_version=DESIGN['team_commit'],paired_intervals=True,all_original_export_outputs_byte_identical=True)
    rows=[];fcrows=[]
    for scenario in SCENARIOS:
        pooled=np.concatenate([d[scenario] for d in all_forecast])
        for h in range(10):
            for j,v in enumerate(NAMES):
                x=pooled[:,h,j];q=np.quantile(x,[.05,.16,.5,.84,.95])
                fcrows.append(dict(scenario=scenario,quarter=DESIGN['forecast_quarters'][h],variable=v,mean=float(x.mean()),
                    q05=q[0],q16=q[1],median=q[2],q84=q[3],q95=q[4],units='100 log USD/CAD' if v=='USDCAD' else 'percent'))
        if scenario=='reference':continue
        pooled=np.concatenate([d[scenario] for d in all_effect])
        for h in range(10):
            for j,v in enumerate(NAMES):
                x=pooled[:,h,j];q=np.quantile(x,[.05,.16,.5,.84,.95])
                rows.append(dict(scenario=scenario,quarter=DESIGN['forecast_quarters'][h],variable=v,mean=float(x.mean()),
                    q05=q[0],q16=q[1],median=q[2],q84=q[3],q95=q[4],probability_positive=float(np.mean(x>0)),
                    MCMC_gate_passed=failures.empty,units='100 log USD/CAD' if v=='USDCAD' else 'percentage points'))
    pd.DataFrame(rows).to_csv(folder/'paired_scenario_effects.csv',index=False)
    pd.DataFrame(fcrows).to_csv(folder/'forecast_summaries.csv',index=False)
    write(folder/'gate.json',result);integrity();log('GATE',result)
    return result
