"""Scenario-analysis layer only. Direct validation always executes unchanged team R.

No estimator, replacement forecast simulator, data refresh or draw filter lives here.
Linear paired differences are checked against the team's original future-path runs.
"""
from pathlib import Path
from datetime import datetime, timezone
from concurrent.futures import ThreadPoolExecutor
import argparse, json, os, shutil, subprocess, hashlib
import numpy as np
import pandas as pd

SIX=['BCPI_GROWTH','USDCAD','GDP_GROWTH','UNEMP','CPI_TOTAL','POLICY_RATE']
LABEL='Original team SBVAR estimator, with an additional posterior-export and scenario-analysis layer.'
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def write(p,x): Path(p).write_text(json.dumps(x,indent=2,allow_nan=False),encoding='utf-8')
def stamp(): return datetime.now(timezone.utc).isoformat()
def tolerance(a,b,c):
    return 1e-10+64*np.finfo(float).eps*np.maximum.reduce([np.ones_like(a),abs(a),abs(b),abs(c)])
def load_external(folder):
    m=pd.read_csv(folder/'metadata.csv').iloc[0]
    n,k,s,h=map(int,[m.N,m.A_columns,m.S,m.horizon])
    def read(name,shape): return np.fromfile(folder/(name+'.f64'),dtype='<f8').reshape(shape,order='F')
    return dict(A=read('A',(n,k,s)).transpose(2,0,1),fc=read('forecast',(n,h,s)).transpose(2,1,0),
        scale=read('scale',(n,)),mean=read('mean',(n,)),xsd=read('exogenous_scale',(1,))[0],
        future=read('exogenous_future',(h,1))[:,0])
def paired_difference(d,delta):
    # Subtract the identical two team forecast recursions: shocks/intercepts cancel.
    # This computes an audit quantity, not a substitute forecast implementation.
    n=6; p=8; result=np.zeros((d['A'].shape[0],len(delta),n))
    for h,value in enumerate(delta):
        result[:,h]=d['A'][:,:,-1]*(value/d['xsd'])
        for lag in range(1,min(p,h)+1):
            result[:,h]+=np.einsum('sij,sj->si',d['A'][:,:,(lag-1)*n:lag*n],result[:,h-lag])
    return result*d['scale']
def summary(draws,names,**tags):
    assert np.isfinite(draws).all(), 'No filtering or replacement of nonfinite draws is allowed'
    rows=[]
    for h in range(draws.shape[1]):
        for j,name in enumerate(names):
            x=draws[:,h,j]; q=np.quantile(x,[.05,.16,.5,.84,.95])
            rows.append(dict(tags,variable=name,horizon=h,q05=q[0],q16=q[1],median=q[2],q84=q[3],q95=q[4],
                mean=float(x.mean()),probability_positive=float((x>0).mean()),probability_negative=float((x<0).mean()),
                draws=len(x),units='100 log USD/CAD' if name=='USDCAD' else 'percentage points'))
    return rows

def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    for name in ['calibration','external_run','aggregate_innovations','weighted_innovations','output','repo']:
        p.add_argument('--'+name.replace('_','-'),required=True,type=Path)
    p.add_argument('--validated-direct-run',type=Path,help='Recheck and reuse completed original R runs; write analysis into a fresh output directory')
    p.add_argument('--point-bridge',action='store_true',help='Explicit presentation calibration, with one point per policy; not a screening interval')
    args=p.parse_args(argv); out=args.output.resolve();out.mkdir(parents=True,exist_ok=False)
    for name in ['inputs','code','tables','direct_R','figures']: (out/name).mkdir()
    calib=args.calibration.resolve(); old=args.external_run.resolve()
    source=old/'source_team/models/bsvars_fit.R'
    wrapper=args.repo/'tests/backtesting/ideas/etr_tariff_risk/engine/export_team_external.R'
    assert sha(source)=='c9c42c07ccbb5ebad02f6887cd8d9ec6370b2a09c9f6237278416a21cf694cd1'
    sources={str(f):sha(f) for f in (args.repo/'src/models').glob('*') if f.is_file()}
    sources[str(source)]=sha(source)
    write(out/'model_hashes_before.json',sources)
    shutil.copy2(source,out/'code/team_external_bsvars_fit.R');shutil.copy2(wrapper,out/'code/export_team_external.R')
    for name in ['calibrated_policy_inputs.csv','calibration_assumptions.json','legal_scope_codes.json','policy_basket_2026Q2_microdata.csv']:
        shutil.copy2(calib/name,out/'inputs'/name)
    cal=pd.read_csv(calib/'calibrated_policy_inputs.csv')
    bounds=['point'] if args.point_bridge else ['lower','upper']
    assert set(cal.coverage_bound)==set(bounds)
    env=os.environ.copy();env['TEAM_SBVAR_R']=str(out/'code/team_external_bsvars_fit.R')
    assert env.get('RSCRIPT') and Path(env['RSCRIPT']).is_file(),'Use project RSCRIPT configuration; do not install R'
    tasks=[];cache={}; paths={}
    for measure,oldkey,xname in [('aggregate','observed','ETR'),('weighted','weighted','WEIGHTED_ETR')]:
        shutil.copy2(old/'inputs'/f'panel_{oldkey}.csv',out/'inputs'/f'panel_{measure}.csv')
        for bound in bounds:
            for scenario in ['reference','escalation','de_escalation']:
                r=cal[(cal.measurement==measure)&(cal.coverage_bound==bound)&(cal.scenario==scenario)].iloc[0]
                future=np.r_[r.historical_2026Q2_ETR_pct,np.repeat(r.scenario_input_pct,9)]
                key=f'{measure}_{bound}_{scenario}';paths[key]=future
                path=out/'inputs'/f'path_{key}.csv';pd.DataFrame({xname:future}).to_csv(path,index=False)
                for seed in [1,2,3,4]: tasks.append((key,measure,oldkey,seed,path))
        for seed in [1,2,3,4]:cache[measure,seed]=load_external(old/'results'/f'{oldkey}_p8'/f'chain{seed}/export')
    def invoke(task):
        key,measure,oldkey,seed,path=task
        base=(args.validated_direct_run or out)/'direct_R'/key/f'chain{seed}'
        if args.validated_direct_run is None:base.mkdir(parents=True)
        flags='1,0,1,1,1,0,0'
        tail=[8,5000,1000,10,0,seed,flags,1,1,10,'none','0,0,0,0,0,0,1',path]
        reports=[]
        for mode in (['original','export'] if seed==1 else ['original']):
            folder=base/mode
            if args.validated_direct_run is not None:
                record=json.loads((folder/'invocation.json').read_text(encoding='utf-8'))
                assert record['returncode']==0
                command=record['command']
                assert command[4:-1]==list(map(str,tail[:-1]))
                assert sha(command[1])==sha(out/'code'/('team_external_bsvars_fit.R' if mode=='original' else 'export_team_external.R'))
                assert sha(command[2])==sha(out/'inputs'/f'panel_{measure}.csv')
                assert sha(command[-1])==sha(path)
                continue
            folder.mkdir()
            script=out/'code'/('team_external_bsvars_fit.R' if mode=='original' else 'export_team_external.R')
            command=[env['RSCRIPT'],str(script),str(out/'inputs'/f'panel_{measure}.csv'),str(folder),*map(str,tail)]
            started=stamp();proc=subprocess.run(command,capture_output=True,text=True,encoding='utf-8',errors='replace',env=env)
            (folder/'stdout.txt').write_text(proc.stdout,encoding='utf-8');(folder/'stderr.txt').write_text(proc.stderr,encoding='utf-8')
            write(folder/'invocation.json',dict(command=command,started_utc=started,finished_utc=stamp(),returncode=proc.returncode))
            if proc.returncode:raise RuntimeError(f'Team R failed: {folder}; settings not changed')
        d=cache[measure,seed]; oldfc=d['fc']*d['scale']+d['mean']
        expected=oldfc+paired_difference(d,paths[key]-d['future'])
        original=pd.read_csv(base/'original/forecast.csv');ratios=[]
        for row in original.itertuples():
            if row.variable not in SIX:continue
            v=expected[:,row.horizon-1,SIX.index(row.variable)]
            actual=np.array([row.mean,row.q05,row.q16,row.median,row.q84,row.q95])
            target=np.r_[v.mean(),np.quantile(v,[.05,.16,.5,.84,.95])]
            ratio=abs(actual-target)/tolerance(actual,target,target)
            ratios.extend(ratio)
        assert max(ratios)<=1,(key,seed,max(ratios))
        record=dict(case=key,chain=seed,original_R_returncode=0,original_summary_max_tolerance_ratio=float(max(ratios)))
        if seed==1:
            f=base/'export';assert (base/'original/forecast.csv').read_bytes()==(f/'forecast.csv').read_bytes()
            assert (f/'export_rng_unchanged.txt').read_text(encoding='utf-8').strip()=='TRUE'
            posterior={name:sha(f/name)==sha(old/'results'/f'{oldkey}_p8'/'chain1/export'/name)
                for name in ['A.f64','B.f64','all_retained_posterior.rds','forecast_end_rng.rds']}
            assert all(posterior.values()),posterior
            newd=load_external(f); actual=newd['fc']*newd['scale']+newd['mean']
            ratio=abs(actual-expected)/tolerance(actual,expected,expected-oldfc)
            assert np.all(ratio<=1),(key,float(ratio.max()))
            record.update(original_export_byte_identical=True,posterior_rng_exact=posterior,all_draw_forecast_max_tolerance_ratio=float(ratio.max()))
        print(stamp(),key,seed,'PASS',flush=True)
        return record
    # Independent runs in separate folders; every result is inspected, any failure aborts.
    with ThreadPoolExecutor(max_workers=4) as pool: checks=list(pool.map(invoke,tasks))
    write(out/'direct_R_validation.json',checks)
    records=[];diagnostics=[]
    for measure,oldkey in [('aggregate','observed'),('weighted','weighted')]:
        gate=json.loads((old/'results'/f'{oldkey}_p8'/'gate.json').read_text(encoding='utf-8'))
        assert gate['diagnostic_gate_passed']
        diagnostics.append(dict(method='external_p8',measurement=measure,configuration=f'{oldkey}_p8',**gate))
        for bound in bounds:
            reference=paths[f'{measure}_{bound}_reference']
            for scenario in ['escalation','de_escalation']:
                key=f'{measure}_{bound}_{scenario}';delta=paths[key]-reference
                chains=np.stack([paired_difference(cache[measure,s],delta) for s in [1,2,3,4]])
                np.savez_compressed(out/'tables'/f'external_draws_{key}.npz',effects=chains)
                tags=dict(method='external_p8',measurement=measure,coverage_bound=bound,scenario=scenario,configuration='main_p8')
                records+=summary(chains.reshape(-1,10,6),SIX,**tags)
                # Report FX in the model's finite native 100-log units; no exponentiation of unstable tail draws.
    source_dirs=[]
    # Select final prespecified fits using their gates, never response signs.
    for measure,root in [('aggregate',args.aggregate_innovations),('weighted',args.weighted_innovations)]:
        candidates=[root/'results']+sorted(root.glob('sampling_retry_*/results'))+sorted(root.glob('fixed_budget_followup_*/results'))
        selected={}
        for directory in candidates:
            if not directory.is_dir():continue
            for folder in sorted(directory.iterdir()):
                if not folder.is_dir() or not folder.name.startswith('seven_'):continue
                key=folder.name.removesuffix('_fixed_retry')
                if key.endswith('_exact_input'):continue
                gatefile=folder/'gate.json'
                if not gatefile.is_file():continue
                g=json.loads(gatefile.read_text(encoding='utf-8'))
                if g.get('diagnostic_gate_passed'):selected[key]=(folder,g)
        exact=root/'results/seven_main_p2_ETR_stationary_exact_input'
        if exact.is_dir():
            g=json.loads((exact/'gate.json').read_text(encoding='utf-8'))
            assert g['diagnostic_gate_passed']
            selected['seven_main_p2_ETR_stationary']=(exact,g)
        assert len(selected)==10,(measure,list(selected))
        assert sha(selected['seven_main_p2_ETR_randomwalk'][0]/'panel.csv')==sha(selected['seven_main_p2_ETR_stationary'][0]/'panel.csv'), 'Prior check must use byte-identical input panels'
        for key,(folder,gate) in selected.items():
            names=pd.read_csv(folder/'chain1/export/scaling.csv').variable.tolist()
            chains=np.stack([np.load(folder/f'chain{s}/export/analysis_draws.npz')['response'] for s in [1,2,3,4]])
            assert np.isfinite(chains).all() and np.max(abs(chains[:,:,0,names.index('ETR')]-1))<1e-12
            source_dirs.append(dict(measurement=measure,configuration=key,folder=str(folder),draws_sha256={str(s):sha(folder/f'chain{s}/export/analysis_draws.npz') for s in [1,2,3,4]}))
            diagnostics.append(dict(method='innovation',measurement=measure,configuration=key,**gate))
            for bound in bounds:
                for scenario in ['escalation','de_escalation']:
                    delta=float(cal[(cal.measurement==measure)&(cal.coverage_bound==bound)&(cal.scenario==scenario)].delta_relative_reference_pp.iloc[0])
                    response=chains*delta
                    assert np.max(abs(response[:,:,0,names.index('ETR')]-delta))<1e-11
                    pooled=response.reshape(-1,17,len(names))
                    tags=dict(method='innovation',measurement=measure,coverage_bound=bound,scenario=scenario,configuration=key)
                    records+=summary(pooled,names,**tags)
                    assert np.isfinite(pooled).all()
    pd.DataFrame(records).to_csv(out/'tables/policy_responses.csv',index=False)
    pd.DataFrame(diagnostics).to_csv(out/'tables/posterior_diagnostics.csv',index=False)
    write(out/'innovation_draw_sources.json',source_dirs)
    after={name:sha(name) for name in sources};assert after==sources
    write(out/'model_hashes_after.json',after)
    write(out/'completion.json',dict(status='PASS',completed_utc=stamp(),validated_original_R_runs=len(tasks),new_original_R_runs=len(tasks) if args.validated_direct_run is None else 0,export_original_pairs=6*len(bounds),
        direct_run_source=str(args.validated_direct_run or out),innovation_prior_input_panels_byte_identical=True,FX_units='100 log USD/CAD; all draws finite; no exponential conversion',chains=4,all_draws_kept=True,posterior_reused_without_new_fit_settings=True,calibration='BoC-inspired observable-component point bridge' if args.point_bridge else 'conditional HTS screening endpoints',
        original_code_unchanged=True,provenance=LABEL,scope='Appendix component stress test; not a complete 2026 policy forecast or causal tariff estimate'))
    print(out,flush=True)
if __name__=='__main__': main()
