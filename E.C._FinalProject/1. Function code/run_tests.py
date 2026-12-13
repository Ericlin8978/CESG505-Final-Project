"""Run each source file independently, recording PASS, FAIL or SKIP."""
import importlib.util
import subprocess
import sys
from pathlib import Path

CORE=['soil_layer','building_load','material_model','site_model','settlement_calculator','plot_data']
GUI=['qt_test','plotter','input_widget','main_widget','application_window','main']


def main():
    root=Path(__file__).resolve().parent
    passed=failed=skipped=0
    for name in CORE+GUI:
        if name in GUI and importlib.util.find_spec('PyQt6') is None:
            print(f'SKIP {name}: PyQt6 not installed',flush=True); skipped+=1; continue
        command=[sys.executable,str(root/(name+'.py'))]+(['--test'] if name=='main' else [])
        p=subprocess.run(command,cwd=root)
        if p.returncode: failed+=1
        else: passed+=1
    print(f'SUMMARY: {passed} modules passed, {failed} failed, {skipped} skipped',flush=True)
    return int(failed>0 or (skipped>0 and '--require-gui' in sys.argv))


if __name__=='__main__':
    sys.exit(main())
