"""Calculate reviewable outer enclosures; never start an R scenario run."""
import argparse
import importlib.util
import json
from pathlib import Path

REPO = Path(__file__).resolve().parents[4]


def calculate(support, boc=False):
    source = Path(__file__).parent/'engine/adapted_calibration.py'
    spec = importlib.util.spec_from_file_location('etr_adapted_calibration', source)
    module = importlib.util.module_from_spec(spec); spec.loader.exec_module(module)
    return (module.calculate_boc_bridge if boc else module.calculate)(REPO, support)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--support', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--boc-bridge', action='store_true', help='Human-authorized presentation method; explicit proxy assumptions, not interval identification')
    args = parser.parse_args()
    result = calculate(args.support, args.boc_bridge)
    args.output.mkdir(parents=True, exist_ok=False)
    for name, table in result.items():
        if name != 'reconciliation':
            table.to_csv(args.output/(name+'.csv'), index=False)
    status = dict(calibration_type='BOC_INSPIRED_OBSERVABLE_COMPONENT_BRIDGE' if args.boc_bridge else 'OUTER_ENCLOSURE_ONLY',
                  model_input_ready=bool(args.boc_bridge),
                  new_R_runs=0, endpoint_attainability_verified=False,
                  unresolved='Uses explicit empirical component/standard-rule assumptions; not exact entry-level policy reconstruction.' if args.boc_bridge else 'Entry-level legal support, collection and dated reference bridge not certified.',
                  reconciliation=result['reconciliation'])
    (args.output/'status.json').write_text(json.dumps(status,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(status,indent=2))


if __name__ == '__main__':
    main()
