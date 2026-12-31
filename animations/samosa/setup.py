"""Local project setup. Do not modify system-wide skills or the existing default route."""
from pathlib import Path
import subprocess as sp,os,json
here=Path(__file__).resolve().parent
os.chdir(here)
root=here.parents[1]
sources={
'director':('doorlessai/stickman-video-director','a51dfdf12ddbdf48eae3a9bed0aaaccbf0b2bb88',['skills/directing-stickman-videos']),
'studio':('atharv01h/Stickman-Studio','93bbf3960042053b9078e9e59a3eeaa587d89209',['src/animation']),
'explainer':('i-amraj/free_stick_man_video_skill','e8660507960319a8c58495bde2e878cb7b71d5c9',['skills','harness']),
'character':('krishnagoswami52/stickman-skill','d3f9321971f81c36de1834503eb1e3c1747a61d8',['skills/stickman'])}
def run(*args,cwd=here):sp.run(args,cwd=cwd,check=True)
for slug,(repo,rev,paths) in sources.items():
    d=here/'vendor'/slug
    if not d.exists():
        d.mkdir(parents=True)
        run('git','init','-q',cwd=d)
        run('git','remote','add','origin','https://github.com/'+repo+'.git',cwd=d)
        run('git','fetch','--filter=blob:none','--depth=1','origin',rev,cwd=d)
        run('git','sparse-checkout','set',*paths,cwd=d)
        run('git','checkout','--detach',rev,cwd=d)
    assert sp.check_output(['git','rev-parse','HEAD'],cwd=d,text=True).strip()==rev
for name,slug in [('directing-stickman-videos','director'),('make-2d-video','explainer'),('stickman','character')]:
    d=here/'vendor'/slug/'skills'/name
    assert (d/'SKILL.md').is_file()
    if slug=='director':
        if not (d/'node_modules').exists():run('npm','ci','--ignore-scripts','--no-audit','--no-fund',cwd=d)
        run('npm','run','doctor',cwd=d)
    if (root/'reelmachine').is_dir():
        for folder in ['.agents/skills','.claude/skills']:
            dest=root/folder/name
            dest.parent.mkdir(parents=True,exist_ok=True)
            if not dest.is_symlink() and not dest.exists():dest.symlink_to(os.path.relpath(d,dest.parent),target_is_directory=True)
            if dest.resolve()!=d:print('Preserved existing skill',dest)
            else:print('Linked',dest)
if not (here/'node_modules').exists():run('npm','ci','--no-audit','--no-fund','--ignore-scripts')
run('node','sync.mjs')
run('python3','rig.py')
