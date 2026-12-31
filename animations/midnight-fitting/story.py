from pathlib import Path
import json
def split(l):
 h,t,c=l.split('|');a,k=h.split()
 return dict(a=a,k=k,t=t,c=c)
scripts=[[split(l) for l in s.strip().splitlines()] for s in Path('story.txt').read_text().split('#')]
ids=dict(A='JBFqnCBsd6RMkjVDRZzb',B='EXAVITQu4vr4xnSDxMaL',C='iP95p4xoKVk53GoZ742B',D='Xb7hH8MSUJpSbSDYk0k2',E='IKne3meq5aSn9XLyUdCD')
lengths=[74.4,122.7333333333,40.86666666667]
