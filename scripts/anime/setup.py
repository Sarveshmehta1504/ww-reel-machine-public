"""Fetch the twelve upstream projects into Reel Machine's ignored creative stack."""
import os, concurrent.futures, json, subprocess, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
STACK = HERE.parents[1]/'tools/creative_stack'
PINS = json.loads((HERE/'revisions.json').read_text())
REPOS = json.loads((HERE/'repos.json').read_text())
def source(item):
    name, slug = item
    dst = STACK/name
    url = f'https://github.com/{slug}.git'
    if not dst.exists() and '--check' not in sys.argv:
        subprocess.run(['git','clone','--revision',PINS[name],'--depth','1','--no-tags',url,str(dst)],check=True,env=dict(os.environ,GIT_LFS_SKIP_SMUDGE='1'))
    def git(*args):
        return subprocess.check_output(['git','-C',str(dst),*args],text=True).strip()
    if git('remote','get-url','origin').removesuffix('.git').lower()!=url[:-4].lower():
        raise ValueError(f'Unexpected origin for {name}')
    if not (dst/'README.md').is_file():raise ValueError(f'{name} checkout incomplete')
    rev=git('rev-parse','HEAD')
    if rev!=PINS[name]: raise ValueError(f'{name} revision differs from tested release, preserving existing worktree')
    return rev
if __name__=='__main__':
    STACK.mkdir(parents=True,exist_ok=True)
    with concurrent.futures.ThreadPoolExecutor(4) as pool:
        results = {pool.submit(source,i):i[0] for i in REPOS.items()}
        revisions = {}
        for f in concurrent.futures.as_completed(results):
            name = results[f]
            if f.exception():
                print(name,f.exception(),flush=True)
            else:
                revisions[name]=f.result()
                print(name, f.result(),flush=True)
    if len(revisions)!=len(REPOS): sys.exit(1)
    (STACK/'anime-revisions.json').write_text(json.dumps(revisions,indent=2,sort_keys=True))
