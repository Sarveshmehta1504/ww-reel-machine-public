from pathlib import Path
p=Path('finish.py');s=Path('../ww-2027-full24/finish.py').read_text().replace('Web-Wizard-2027-24fps','The-Missing-4000').replace('44.14','110.24').replace('45.45','111.44').replace('46.85','112.81').replace('48.08','114.04').replace('1057','2646').replace('1,1177','1,2761').replace('k==1136','k==2717').replace('cv2.convertScaleAbs(v,alpha=1.065,beta=-7)','cv2.convertScaleAbs(v,alpha=1.045,beta=-5)')
s=s[:s.index(' if f<66:')]+''' def title(t1,t2='',tone='#ffcf33'):
  h=191 if t2 else 112
  d.rounded_rectangle((104,119,976,119+h),radius=14,fill='#10131a')
  d.text((540,177),t1,font=font(58),fill='white',anchor='mm')
  if t2:d.text((540,258),t2,font=font(54),fill=tone,anchor='mm')
 if f<83:
  d.rounded_rectangle((83,99,997,303),radius=16,fill='#fffdf1')
  d.text((540,155),'4,000 GRAHAK',font=font(69),fill='#171419',anchor='mm')
  d.text((540,241),'GAYAB KAISE HUE?',font=font(64),fill='#ae1c14',anchor='mm')
 elif 9.26<=t<13.55 or 16.95<=t<19.55:
  title('10,000 CLICKS','6,000 VISITS' if t>=11.52 else 'KITNE VISITS?', '#71f3ba' if t>=11.52 else '#ffc423')
 elif 24.5<=t<31.88:title(f'{t-24.5:.1f} sec')
 elif 33.74<=t<34.5:title('2 CLICKS','0 VISITS','#ff8f71')
 elif 53.62<=t<57.86:title('24 MB VIDEO','AUTO-PLAY ON')
 elif 62.38<=t<63.53:title('CUSTOMER KA SAFAR')
 elif 65.55<=t<69.62:title(f'{t-65.5:.1f} sec')
 elif 78.14<=t<80.03:title('CLICK  ≠  VISIT')
 elif 91.61<=t<95.6:title('PHOTO FIRST','VIDEO ON PLAY','#71f3ba')
 elif 104.45<=t<106:title('CASE CLOSED')
''' +s[s.index(' for a,b,line in caps:'):]
s=s.replace('CLICK  ≠  VISIT','CLICK VS VISIT').replace('y=1400 if f<73 else 1450','y=1510 if f<83 else 1425').replace('y=1400 if f<66 else 1450','y=1510 if f<83 else 1425').replace('words=line.split();sz=68','words=line.split();sz=60').replace("stroke_width=8","stroke_width=6").replace(" for f in range(1,2761):"," for f in range(1,2761):")
s=s[:s.index(" if 'test' in sys.argv:")]+s[s.index(" cmd='ffmpeg"):]
s=s.replace("  for k in [f]:\n   im=final(src,k)\n   if k==2717:im.save('Web-Wizard-2027-Cover.jpg',quality=98)\n   proc.stdin.write(im.tobytes())","  im=final(src,f)\n  if f==2717:im.save('Web-Wizard-2027-Cover.jpg',quality=98)\n  proc.stdin.write(im.tobytes())")
p.write_text(s)
