from studio import *
ids=json.loads(Path('ids.json').read_text())
r=api(2,'status',detailed=False)
for j in r['jobs']:
 if j['id'] in ids: print(j.get('note'),j.get('attempts'),j['status'],j.get('progress'),j.get('credits'),str(j.get('error'))[:250])
