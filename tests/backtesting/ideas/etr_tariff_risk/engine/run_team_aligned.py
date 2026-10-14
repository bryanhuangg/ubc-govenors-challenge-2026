"""Team R estimation only; new orchestration and saved-output diagnostics."""
from pathlib import Path
import json,traceback
import numpy as np
import pandas as pd
import audit_engine as e

RUN=e.RUN
def control_args(panel,out,seed):
    return [panel,out,8,5000,1000,10,16,seed,'1,0,1,1,1,0',1,1,10,'none']
def export_control(args,folder):
    previous=e.ENV['TEAM_SBVAR_R'];e.ENV['TEAM_SBVAR_R']=str(e.ORIGINAL)
    try:e.invoke(RUN/'code/export_original_control.R',args,folder)
    finally:e.ENV['TEAM_SBVAR_R']=previous
def compare(old,new):
    for name in ('forecast.csv','irf.csv'):
        assert (old/name).read_bytes()==(new/name).read_bytes(),(old,new,name)
def team_no_x(panel,folder,seed):
    args=control_args(panel,folder,seed)
    e.invoke(e.TEAM,[*args,'0,0,0,0,0,0','hold'],folder)
def full_team_baseline():
    folder=RUN/'results/team_full_history_p8_seed1';folder.mkdir()
    panel=RUN/'inputs/team_full_history_panel.csv'
    original=folder/'original';export=folder/'export';team=folder/'team_no_exogenous'
    e.log('ORIGINAL_FULL_HISTORY_BASELINE',121,8,1)
    e.invoke(e.ORIGINAL,control_args(panel,original,1),original)
    export_control(control_args(panel,export,1),export)
    team_no_x(panel,team,1);compare(original,export);compare(original,team)
    e.write(folder/'validation.json',dict(original_export_forecast_IRF_byte_identical=True,
        original_team_extended_no_exogenous_byte_identical=True,quarters=121,start='1996Q2',end='2026Q2',lags=8,seed=1))
def matched_control():
    folder=RUN/'results/six_control_p8';folder.mkdir()
    e.write(folder/'configuration.json',dict(lags=8,draws=5000,burn=1000,seeds=[1,2,3,4],quarters=46))
    panel=RUN/'inputs/matched_six_panel.csv';rows=[];pooled=[]
    for seed in (1,2,3,4):
        chain=folder/f'chain{seed}';chain.mkdir()
        original=chain/'original';export=chain/'export'
        e.log('MATCHED_SIX_P8_CONTROL',seed)
        e.invoke(e.ORIGINAL,control_args(panel,original,seed),original)
        export_control(control_args(panel,export,seed),export);compare(original,export)
        if seed==1:
            team=chain/'team_no_exogenous';team_no_x(panel,team,seed);compare(original,team)
        m=pd.read_csv(export/'metadata.csv').iloc[0];assert int(m.K)==49 and int(m.S)==5000
        A=np.fromfile(export/'A.f64',dtype='<f8').reshape((6,49,5000),order='F').transpose(2,0,1)
        companion=np.zeros((5000,48,48));companion[:,:6]=A[:,:,:48];companion[:,6:,:-6]=np.eye(42)
        roots=np.abs(np.linalg.eigvals(companion)).max(axis=1)
        roots.astype('<f8').tofile(export/'derived.f64')
        values=np.fromfile(export/'forecast.f64',dtype='<f8').reshape((6,10,5000),order='F').transpose(2,1,0)
        scale=np.fromfile(export/'scale.f64',dtype='<f8');mean=np.fromfile(export/'mean.f64',dtype='<f8')
        values=values*scale+mean;pooled.append(values)
        np.savez_compressed(chain/'analysis_draws.npz',roots=roots,reference=values)
        rows.append(dict(seed=seed,original_export_byte_identical=True,RNG_unchanged=(export/'export_rng_unchanged.txt').read_text().strip()=='TRUE',
            unstable_fraction=float(np.mean(roots>=1))))
    pd.DataFrame([dict(variable='companion_spectral_radius',expected_constant=0)]).to_csv(folder/'derived_names.csv',index=False)
    e.write(folder/'chain_validation.json',rows)
    e.invoke(RUN/'code/diagnose.R',[folder],folder/'diagnostic_logs')
    diag=pd.read_csv(folder/'mcmc_diagnostics.csv');free=diag[~diag.expected_constant]
    finite=np.isfinite(free[['rhat','ess_bulk','ess_tail','mcse_mean','mcse_q05','mcse_median','mcse_q95']]).all(axis=1)
    failed=free[(~finite)|(free.rhat>1.01)|(free.ess_bulk<400)|(free.ess_tail<400)]
    failed.to_csv(folder/'failed_mcmc_quantities.csv',index=False)
    gate=dict(key='six_control_p8',diagnostic_gate_passed=failed.empty,max_rhat=float(free.rhat.max()),
        min_bulk_ess=float(free.ess_bulk.min()),min_tail_ess=float(free.ess_tail.min()),
        failed_quantities=len(failed),unstable_fraction=float(np.mean([r['unstable_fraction'] for r in rows])))
    e.write(folder/'gate.json',gate)
    pool=np.concatenate(pooled);fcrows=[]
    for h,quarter in enumerate(e.DESIGN['forecast_quarters']):
        for j,v in enumerate(e.NAMES):
            x=pool[:,h,j];q=np.quantile(x,[.05,.16,.5,.84,.95])
            fcrows.append(dict(quarter=quarter,variable=v,mean=x.mean(),q05=q[0],q16=q[1],median=q[2],q84=q[3],q95=q[4]))
    pd.DataFrame(fcrows).to_csv(folder/'forecast_summaries.csv',index=False)
    return gate
def execute():
    state=dict(status='running',started_utc=e.now(),completed=[],integrity_before=e.integrity(),
        remaining=['full_team_p8_seed1','six_control_p8','observed_p8','weighted_p8'])
    e.write(RUN/'execution_status.json',state)
    try:
        full_team_baseline();state['remaining'].remove('full_team_p8_seed1')
        result=matched_control();state['completed'].append(result);state['remaining'].remove('six_control_p8')
        e.write(RUN/'execution_status.json',state)
        if not result['diagnostic_gate_passed']:
            state['status']='stopped_matched_control_MCMC_gate_no_setting_adjustment'
            return
        for c in e.DESIGN['configs']:
            result=e.run_configuration(c);state['completed'].append(result);state['remaining'].remove(c['key'])
            e.write(RUN/'execution_status.json',state)
            if not result['diagnostic_gate_passed']:
                state['status']='stopped_p8_comparison_MCMC_gate_no_setting_adjustment'
                break
        else:state['status']='completed_team_aligned_p8_comparison'
    except Exception as exc:
        state.update(status='stopped_technical_validation_no_setting_adjustment',error_type=type(exc).__name__,error=str(exc));traceback.print_exc()
    finally:
        state['finished_utc']=e.now();state['integrity_after']=e.integrity()
        e.write(RUN/'execution_status.json',state);e.log('FINISH',state['status'])
if __name__=='__main__':execute()
