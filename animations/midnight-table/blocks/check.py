import json,sys
sys.path.insert(0,'../../..')
from reelmachine.config import load_settings,load_client
from reelmachine.quality import run_gate
r=run_gate('Booking-Preview.mp4',load_settings(),load_client('web-wizard'))
json.dump(r,open('check.json','w'),indent=2)
print(r['failed'],r['checks']['loudness'])
