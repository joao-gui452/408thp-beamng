"""Package only game files and documentation; exclude editable/reference/studio assets."""
import json, zipfile, shutil, hashlib
from pathlib import Path
from beamng_assets import ROOT

report=json.loads((ROOT/'modelos_3d/validation_report.json').read_text())
if report['status']!='PASS':raise SystemExit('Run validate_p408.py and fix errors before packaging.')
for name in ('p408_2016_griffe_AT6','p408_2016_MT6','p408_2016_griffe_AT6_5pessoas'):
    shutil.copyfile(ROOT/'previews/frente.png',ROOT/'vehicles/vivace'/(name+'.png'))
dist=ROOT/'dist';dist.mkdir(exist_ok=True)
target=dist/'peugeot_408_thp_3d_experimental.zip'
with zipfile.ZipFile(target,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=8) as z:
    for path in sorted((ROOT/'vehicles').rglob('*')):
        if path.is_file() and path.suffix in {'.dae','.jbeam','.json','.pc','.png','.dds','.html','.lua'}:
            z.write(path,path.relative_to(ROOT).as_posix())
    for name in ('MODELOS_3D.md','LEIA-ME_408.md'):z.write(ROOT/name,name)
with zipfile.ZipFile(target) as z:
    assert z.testzip() is None
    assert all(not n.startswith(('_referencia_blender/','modelos_3d/','tools/','previews/')) for n in z.namelist())
    files=len(z.namelist())
sha=hashlib.sha256(target.read_bytes()).hexdigest()
(dist/'pacote.json').write_text(json.dumps({'file':target.name,'files':files,'bytes':target.stat().st_size,'sha256':sha,'in_game_tested':True},indent=2),encoding='utf-8')
print('PACKAGE_OK',files,'files',target.stat().st_size,'bytes',sha)
