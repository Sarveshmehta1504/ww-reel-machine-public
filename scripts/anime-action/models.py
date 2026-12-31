"""Recreate optional local neural tools after setup.py. Does not edit other venvs."""
import hashlib, json, os, subprocess, tempfile, zipfile
from pathlib import Path
from setup import STACK
HERE=Path(__file__).resolve().parent
def checksum(src):
    with src.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()
def call(*cmd):
    subprocess.run(cmd,cwd=STACK,env=dict(os.environ,UV_CACHE_DIR=str(STACK/'uv-cache')),check=True)
def get(name,url,digest):
    dst=STACK/name
    dst.parent.mkdir(exist_ok=True,parents=True)
    if dst.exists():
        if checksum(dst)!=digest:raise ValueError(f'Unexpected local file {name}')
        return dst
    with tempfile.TemporaryDirectory(dir=STACK) as td:
        tmp=Path(td)/dst.name
        call('curl','-fsSL','-o',tmp,url)
        if checksum(tmp)!=digest:raise ValueError(f'Checksum failure for {name}')
        tmp.rename(dst)
    return dst
def install():
    py=STACK/'.anime/bin/python'
    if not py.exists():call('uv','venv','--python','3.12','.anime')
    call('uv','pip','install','--python',py,'-r',HERE/'models.lock')
    meta=json.loads((STACK/'Practical-RIFE/benchmarks/manifest426.json').read_text())['model']
    archive=get('rife426.zip','https://huggingface.co/{repo}/resolve/{revision}/{asset}'.format(**meta),meta['archive_sha256'])
    folder=STACK/'rife426'
    folder.mkdir(exist_ok=True)
    prefix=Path(meta['asset']).stem
    with zipfile.ZipFile(archive) as f:
        for name in ['flownet.pkl','RIFE_HDv3.py','IFNet_HDv3.py','refine.py']:
            rel=f'{prefix}/{name}'
            if not (folder/rel).exists():f.extract(rel,folder)
    if not (folder/'train_log').exists():(folder/'train_log').symlink_to(prefix,target_is_directory=True)
    get('isnetis.onnx','https://huggingface.co/skytnt/anime-seg/resolve/main/isnetis.onnx','f15622d853e8260172812b657053460e20806f04b9e05147d49af7bed31a6e99')
    get('ip-adapter_sd15.safetensors','https://huggingface.co/h94/IP-Adapter/resolve/018e402774aeeddd60609b4ecdb7e298259dc729/models/ip-adapter_sd15.safetensors','289b45f16d043d0bf542e45831f971dcdaabe18b656f11e86d9dfba7e9ee3369')
    encoder='https://huggingface.co/h94/IP-Adapter/resolve/018e402774aeeddd60609b4ecdb7e298259dc729/models/image_encoder/'
    get('clip-h/config.json',encoder+'config.json','625d37b31afbf2f0792a87846b3654ee23f20568409e35b78a1f795b04e1a7a1')
    get('clip-h/model.safetensors',encoder+'model.safetensors','6ca9667da1ca9e0b0f75e46bb030f7e011f44f86cbfb8d5a36590fcd7507b030')
    ltx=STACK/'.anime-ltx/bin/python'
    if not ltx.exists():call('uv','venv','--python','3.12','.anime-ltx')
    call('uv','pip','install','--python',ltx,'-r',HERE/'ltx.lock','LTX-Video[inference]==0.1.2')
    print('Model assets checked')
if __name__=='__main__': install()
