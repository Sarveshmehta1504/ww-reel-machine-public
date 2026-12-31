import subprocess,json,pathlib,concurrent.futures
root=pathlib.Path(__file__).parent/'maps'
root.mkdir(exist_ok=True)
def get(url):
    return subprocess.check_output(['curl','--max-time','40','--retry','2','-fsSL','-A','ArkReel/1.0 (local 3d study)',url])
def asset(spec):
    name,label=spec
    data=json.loads(get('https://api.polyhaven.com/files/'+name))
    for key,tag in [('Diffuse',''),('nor_gl','N')]:
        job=data[key]['1k']['jpg']
        dst=root/(label+tag+'.jpg')
        if not dst.exists():
            b=get(job['url'])
            assert len(b)==job['size']
            dst.write_bytes(b)
        print(dst,flush=True)
with concurrent.futures.ThreadPoolExecutor(4) as pool:
    list(pool.map(asset,[('dirt_aerial_02','road'),('rocks_ground_05','cliff'),('sparse_grass','field'),('withered_grass','hay')]))
