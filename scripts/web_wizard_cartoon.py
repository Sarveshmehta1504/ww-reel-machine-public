"""Project-local 2D/2.5D Web Wizard example. No external posting."""
import argparse,subprocess as sp,sys,os
from pathlib import Path
base=Path(__file__).resolve().parents[1]/'animations'/'samosa'
def run(*args):sp.run(args,cwd=base,check=True)
def py(name):run(sys.executable,name+'.py')
def cover():
    run('node','cover.mjs')
    run('node_modules/.bin/hyperframes','check','poster','--json','--budget','150s')
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('action',choices=['setup','preview','build','verify','parts','cover'])
    cmd=p.parse_args().action
    if cmd=='build':
        run('node','sync.mjs')
        py('rig');py('sound')
        run('node','render.mjs')
        run('ffmpeg','-v','error','-y','-i','Samosa.mp4','-c','copy','-movflags','+faststart','Web-Wizard-Samosa.mp4')
        py('verify');py('parts');cover()
    elif cmd=='preview':run('npm','test')
    elif cmd=='cover':cover()
    else:py(cmd)
if __name__=='__main__':main()
