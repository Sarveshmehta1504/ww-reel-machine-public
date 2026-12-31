from pathlib import Path
import json
def split(l):
 h,t,c=l.split('|');a,k=h.split()
 return dict(a=a,k=k,t=t,c=c)
scripts=[[split(l) for l in s.strip().splitlines()] for s in Path('story.txt').read_text().split('#')]
ids=dict(A='JBFqnCBsd6RMkjVDRZzb',B='iP95p4xoKVk53GoZ742B',C='iP95p4xoKVk53GoZ742B',D='nPczCjzI2devNBz1zQrb',E='IKne3meq5aSn9XLyUdCD')
lengths=[74.4,122.7333333333,40.86666666667]
