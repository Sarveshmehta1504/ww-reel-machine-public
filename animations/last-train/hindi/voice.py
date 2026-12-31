import sys,pathlib
sys.path.insert(0,'../../..')
lines=['अरे भाई! नए साल में पूरा पुराना साल लेकर जाओगे?', 'तभी कुली ने पूछा, बस इतना सा बैग मिले, तो क्या रखोगे?', 'माँ की हँसी। दोस्तों की मस्ती। और वो पहली कमाई।', 'उसने यादें रख लीं। बोझ वहीं छोड़ दिया।', 'वेब विज़र्ड की तरफ़ से, नया साल दो हज़ार सत्ताईस मुबारक हो!']
if __name__=='__main__':
 import eleven_web
 try:
  s=eleven_web.get_session(account=3)
  for i,l in enumerate(lines):
   f=pathlib.Path(f'ayush{i}.mp3')
   if not f.exists():s.speak(l,f,'Ayush M')
   print(i,f.stat().st_size,flush=True)
 except Exception as e:print(type(e).__name__,str(e).split(':')[0][:60])
 finally:eleven_web.close_session()
