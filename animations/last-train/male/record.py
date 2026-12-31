assert name in btn.inner_text()
assert 'सत्ताईस' in box.inner_text() and 'अरे भाई' in box.inner_text()
s.audio.clear()
p.get_by_role('button',name='Generate speech',exact=True).first.click()
for i in range(50):
 p.wait_for_timeout(1600)
 if s.audio and max(map(len,s.audio))>150000:
  Path('narration.mp3').write_bytes(max(s.audio,key=len))
  break
print(list(map(len,s.audio)))
status()
