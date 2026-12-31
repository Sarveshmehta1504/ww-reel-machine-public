from pathlib import Path
import json
exec(Path('movie.py').read_text().split('if not Path')[0])
Path('shots.json').write_text(json.dumps(scenes))
src=Path.home()/'flow-mcp/dist'
f=(src/'flow.js').read_text().replace('from "./',f'from "{src.as_uri()}/').replace('page.keyboard.type(prompt.replace(/\\s*\\n+\\s*/g, " ").trim(), { delay: 8 })','page.keyboard.insertText(prompt.trim())').replace('page.keyboard.type(title, { delay: 8 })','page.keyboard.insertText(title)').replace('timeout: 5000','timeout: 45000').replace('timeout: 10000','timeout: 60000')
assert 'insertText(prompt.trim())' in f
f=f.replace('job.credits = await applySettings(page, job);','page.setDefaultTimeout(90000); job.credits = await applySettings(page, job);console.log("quote",job.credits);').replace('await start.click();','await start.click();console.log("started",new Date());')
Path('fast.mjs').write_text(f)
