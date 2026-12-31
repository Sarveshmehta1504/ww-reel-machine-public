import asyncio,json
from pathlib import Path
import edge_tts
async def main():
    for n,line in enumerate(Path('voice.txt').read_text().strip().splitlines()):
        file=Path(f'take{n}.mp3')
        marks=file.with_suffix('.jsonl')
        if not file.exists() or file.stat().st_size<2000:
            for attempt in range(3):
                try:
                    await edge_tts.Communicate(line,'hi-IN-MadhurNeural',rate=['+4%','+8%','+7%','+8%','+7%','+9%','+0%','+6%'][n],pitch=['+9Hz','+1Hz','+3Hz','+1Hz','+6Hz','+3Hz','+12Hz','+0Hz'][n],boundary='WordBoundary').save(str(file),str(marks))
                    break
                except Exception as e:
                    print(type(e).__name__,flush=True)
                    await asyncio.sleep(1)
        words=[json.loads(a) for a in marks.read_text().splitlines()]
        print(n,[(m['text'],round(m['offset']/1e7,2)) for m in words],(words[-1]['offset']+words[-1]['duration'])/1e7,flush=True)
asyncio.run(main())
