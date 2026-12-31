from pathlib import Path
s=Path('../one-more/cast.py').read_text()
s=s.replace("b5aca1","49433f").replace("645850","211816").replace("244653","1f6961").replace('951929','b96656')
s=s.replace("if lady:h=.004*g(.049,-.015,.036,.023)+.74*h+.006*g(.067,-.055,.039,.036)","if lady:h=.008*g(.049,-.015,.038,.03)+.59*h+.009*g(.067,-.055,.047,.046)+.005*g(0,-.027,.016,.022)").replace('for j in range(4):h-=.000','for j in range(0):h-=.000')
s=s.replace('.169*np.exp','.088*np.exp').replace('(.858,.883,.847)','(1.18,1.21,1.11)').replace('(.026,.013,.012)','(.028,.014,.0145) if lady else (.026,.013,.012)').replace('(.0097,.003,.0097)','(.011,.003,.011)').replace('(.0058,.003,.006)','(.007,.003,.007)').replace('(-.133 if lady','(-.129 if lady').replace('range(0 if lady else 3)','range(0 if lady else 1)')
s=s.replace('x=u*(.036+.009*smile)','x=u*(.032+.008*smile) if lady else u*(.036+.009*smile)').replace('0043','0043')
s=s[:s.index("  else:\n   gem=pivot")]+s[s.index(" if not lady:\n  line([(-.011"):]
s=s[:s.index(" if lady:\n  # The veil")]+""" if lady:
  childbody(actor,head,skin)
  return actor,head
"""+s[s.index(" # Body with shaped"):]
s=s.replace('for j in range(642)','for j in range(379)').replace('for j in range(610)','for j in range(216)').replace(',.00131,head,5)',',.00152,head,4)')
s=s.replace('z=.116-.062','z=.116-.062')
s=s[:s.index("   for f in range(1,385,2):")]+s[s.index("   for f in range(1,385,2):"):].replace('release=ease(f,163 if a<0 else 170,191 if a<0 else 197)','release=.84*ease(f,187,214)*(1-ease(f,291,331))').replace('walk=ease(f,255,283)','walk=0').replace('if a>0:W=W.lerp(V((.647,.108,1.284)),ease(f,318,341))','if a>0:W=W.lerp(V((.33,-.353,1.56)),ease(f,224,247)*(1-ease(f,288,312)))')
Path('portraits.py').write_text(s)
