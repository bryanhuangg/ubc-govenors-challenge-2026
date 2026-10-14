"""Public entry point for frozen 2026 tariff-component stress tests."""
from pathlib import Path
import argparse,base64,hashlib,importlib.util,json,sys,zlib
REPO=Path(__file__).resolve().parents[4]
DATA=REPO/'data/raw/etr_policy_components_2026-10-13'
COMMON=REPO/'data/raw/etr_tariff_risk_2026-10-13'
NOTEBOOK=REPO/'notebooks/2026-10-13_2026_tariff_component_risk.ipynb'
def load(name):
    spec=importlib.util.spec_from_file_location('policy_'+name,Path(__file__).parent/'engine'/(name+'.py'))
    mod=importlib.util.module_from_spec(spec);sys.modules[spec.name]=mod;spec.loader.exec_module(mod);return mod
def check():
    import pandas as pd
    hashes=json.loads((DATA/'sha256.json').read_text(encoding='utf-8'))
    for name,digest in hashes.items():
        assert hashlib.sha256((DATA/name).read_bytes()).hexdigest()==digest,name
    fresh,_=load('policy_calibration').calculate(DATA,COMMON)
    saved=pd.read_csv(DATA/'calibrated_policy_inputs.csv')
    pd.testing.assert_frame_equal(fresh,saved,check_exact=False,rtol=0,atol=1e-12)
    return dict(frozen_files=len(hashes),calibration_reproduced=True,downloads=False,estimation=False)
def replay():
    packet=json.loads(NOTEBOOK.read_text(encoding='utf-8'))['metadata']['policy_component_snapshot']
    raw=zlib.decompress(base64.b64decode(packet['payload']))
    assert hashlib.sha256(raw).hexdigest()==packet['sha256']
    root=REPO/'reports/etr_policy_components'/('reading_'+packet['sha256'][:16]);root.mkdir(parents=True,exist_ok=True)
    for relative,encoded in json.loads(raw).items():
        dest=(root/relative).resolve();assert dest.is_relative_to(root.resolve())
        content=base64.b64decode(encoded)
        if dest.exists():assert dest.read_bytes()==content
        else:dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(content)
    return root
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check',action='store_true');parser.add_argument('--read',action='store_true')
    parser.add_argument('--estimate',action='store_true');parser.add_argument('--calibrate',type=Path)
    args,extra=parser.parse_known_args()
    if args.estimate:load('policy_cases').main(extra);return
    if extra:parser.error('Unrecognized arguments')
    if args.calibrate:
        check();args.calibrate.mkdir(parents=True,exist_ok=False)
        table,basket=load('policy_calibration').calculate(DATA,COMMON)
        table.to_csv(args.calibrate/'calibrated_policy_inputs.csv',index=False)
        basket.to_csv(args.calibrate/'policy_basket_2026Q2_microdata.csv',index=False)
        for name in ['calibration_assumptions.json','legal_scope_codes.json']:
            (args.calibrate/name).write_bytes((DATA/name).read_bytes())
        print(args.calibrate)
    elif args.read:print(replay())
    else:print(json.dumps(check(),indent=2))
if __name__=='__main__':main()
