"""Build the portable source kit from two explicitly enumerated project archives."""
import json,sys,subprocess
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
root=Path(__file__).resolve().parents[1]
dest=root/'scripts'/'window-seat'/'3D-Scene-Routes.zip'
def allowed(path):
    assert not path.is_absolute() and '..' not in path.parts
    assert all(not item.startswith('.') and 'session' not in item.lower() for item in path.parts)
    assert path.suffix not in {'.mp4','.mov','.zip'}
with ZipFile(dest,'w',ZIP_DEFLATED,compresslevel=4) as output:
    for name in ['scripts/scene_routes.py','scripts/package_scene_routes.py','scripts/SCENE_ROUTES.md','config/scene_routes.json','scripts/ark-v2/Compare.html','scripts/ark-v2/test-compare.mjs']:
        allowed(Path(name))
        if name == "config/scene_routes.json":
            # This archive ships only the two legacy web projects.
            catalog = json.loads((root/name).read_text())
            catalog['routes'] = [x for x in catalog['routes'] if x['id'] in ('R11','R12')]
            output.writestr('3D-Scene-Routes/'+name,json.dumps(catalog, indent=2))
            continue
        output.write(root/name,'3D-Scene-Routes/'+name)
    for project,filename in [('ark-v2','Churchill-ARK-v2-Source.zip'),('window-seat','Window-Seat-Source.zip')]:
        base=root/'scripts'/project
        subprocess.run([sys.executable,str(base/'archive.py')],check=True)
        with ZipFile(base/filename) as inner:
            for key in inner.namelist():
                allowed(Path(key))
                relative=Path(*Path(key).parts[1:])
                data=inner.read(key)
                assert data==(base/relative).read_bytes()
                output.writestr('3D-Scene-Routes/scripts/'+project+'/'+str(relative),data)
with ZipFile(dest) as combined:
    assert combined.testzip() is None
    assert len(combined.namelist())==len(set(combined.namelist()))
    for route in json.loads(combined.read('3D-Scene-Routes/config/scene_routes.json'))['routes']:
        data=json.loads(combined.read('3D-Scene-Routes/scripts/'+route['folder']+'/checks.json'))
        assert float(data['streams'][0]['duration'])==route['duration']
        if 'project' in data:assert data['project']['pass']
    print('Verified',len(combined.namelist()),'files in',dest.name)
