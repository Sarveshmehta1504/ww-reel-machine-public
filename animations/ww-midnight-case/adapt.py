from pathlib import Path
p=Path('cast.py');s=p.read_text().split('def build_cast')[0].replace('sheet_img =','samples[3]=np.array(json.load(open("points.json")))[0]\nwoman=S.B.images.load(str(ROOT/"Family.png"))\nsheet_img =').replace('tx.image = sheet_img','tx.image = woman if idx==3 else sheet_img').replace('((a + idx % 2) / 2.0, 1.0 - (b + idx // 2) / 2.0)','((a + (idx%2 if idx!=3 else 0))/2,1-(b+(idx//2 if idx!=3 else 0))/2)').replace('sub.render_levels = 2','sub.render_levels = 1').replace('0.236 / width','0.197 / width').replace('0.157 / jaw_h','0.133 / jaw_h').replace('0.016\n\n    base','0.016\n\n    base')
s=s.replace('0.197 / width','0.236 / width').replace('0.133 / jaw_h','0.157 / jaw_h')
s=s[:s.index('    # Keyframe per-frame')]+'''    for tag in ['Round','Spread','Seal','Frown','Arch','Look','Down','Sneer','Squint']:
        q=P.copy()
        mask=g(0,-.085,.056,.026)
        if tag=='Round':q[:,0]-=.43*px*mask;q[:,1]-=.009*mask
        if tag=='Spread':q[:,0]+=.18*px*mask;q[:,2]+=.003*mask
        if tag=='Seal':
            for a,b in zip(mt[1:-1],mb[1:-1]):
                q[a,2]=q[b,2]=.5*(pz[a]+pz[b])
            q[:,1]-=.002*mask
        if tag=='Frown':q[:,2]-=.011*g(.024,.045,.029,.026);q[:,0]-=.1*px*g(.026,.045,.022,.025)
        if tag=='Arch':q[:,2]+=.013*g(.05,.044,.037,.021)*(px>0)
        if tag=='Sneer':q[:,2]+=.009*g(.04,-.081,.023,.025)*(px<0)
        if tag in ['Look','Down','Squint']:
            for upper,lower in [(Ltop,Lbottom),(Rtop,Rbottom)]:
                for k in range(1,8):
                    for v in (upper[k],lower[k]):
                        if tag=='Look':q[v,0]+=.0056*sin(pi*k/8)
                        if tag=='Down':q[v,2]-=.004*sin(pi*k/8)
                    if tag=='Squint':q[lower[k],2]+=.005*sin(pi*k/8)
        sk=morph(tag,q)
        if tag=='Look':sk.slider_min=-1
    speak_sk.slider_max=1.55
    head.location.z=1.588
    head.scale=(.82,.86,.86) if idx!=3 else (.79,.81,.82)
    tooth=S.pivot(name+'_teeth',tuple(P[13]),head)
    for t in [-2.5,-1.5,-.5,.5,1.5,2.5]:
        S.box((t*.008,.00051*t*t-.001,-.0015),(.00796,.0028,.0055-abs(t)*.0005),msh.materials[2],.0009,tooth,(0,0,.105*t))
    if idx==3:
        locks=S.paint('Black silk','140f10',.49)
        S.oval((0,.115,.015),(.132,.107,.162),locks,head)
        S.oval((0,.229,-.012),(.103,.085,.103),locks,head)
        for side in [-1,1]:
            S.ring((side*.129,-.012,-.055),.014,.0027,S.paint('Gold','dea63d',.25,.5),head,S.X)
    # Hair
''' +s[s.index('    # 3D Groomed'):]
s=s.replace('curves.bevel_depth = 0.0020','curves.bevel_depth = 0.00136').replace('0.08, 0.08, 0.08','0.026, 0.019, 0.013').replace('0.20, 0.20, 0.19','0.09, 0.085, 0.07').replace('0.0022, frame_mat','0.0017, frame_mat').replace('0.025, 0.0017','0.031, 0.0017').replace('a * 0.043','a * 0.048').replace('sp.scale.y = 0.86','sp.scale.y = 0.89')
s=s.replace('    # Trousers','''    # Folded shirt collar and lapels
    def panel(pts,m):
        mesh=S.B.meshes.new('Tailoring');mesh.from_pydata(pts,[],[list(range(len(pts)))])
        mesh.materials.append(m);tail=S.obj(mesh,(0,0,0),actor)
        mod=tail.modifiers.new('Cloth thickness','SOLIDIFY');mod.thickness=.003
        mod=tail.modifiers.new('Trim','BEVEL');mod.width=.002;mod.segments=2
    if vest or tie:
        panel([(-.109,-.121,1.411),(.109,-.121,1.411),(0,-.17,1.173)],shirt_mat)
    if khaki or vest or tie:
        for side in [-1,1]:
            panel([(side*.076,-.045,1.453),(side*.127,-.115,1.392),(side*.073,-.156,1.315),(0,-.144,1.397)],shirt_mat)
            if tie:
                panel([(side*.115,-.121,1.4),(side*.178,-.13,1.324),(side*.125,-.151,1.311),(side*.151,-.153,1.28),(0,-.176,1.114)],S.paint('Lapel','383b43',.61))
    # Trousers''')
s=s.replace('        badge_mat =','        S.box((0,-.164,1.362),(.038,.018,.041),tie_mat,.008,actor)\n        badge_mat =')
p.write_text(s)
p=Path('stage.py');s=p.read_text().replace('0, 0, 1.15)), (40, (0, 0, 0.65)), (85, (0, 0, 0.12)), (140, (0, 0, 0.0)','0, -1.15, 0)), (40, (0, -.65, 0)), (80, (0, 0, 0)').replace('S.pin(stack, [(1, (1, 1, 1.05)), (86, (1, 1, 0.65)), (150, (1, 1, 0.45))])','S.pin(stack, [(1, (1,1,1.55)), (78, (1,1,.01))],prop="scale")').replace('(86, (0.32, 0.24, 0.006))])','(86, (0.32, 0.24, 0.006))],prop="scale")')
s=s[:s.index('    # Silver Laptop')]+s[s.index('    # Spinning'):]
s=s.split('def build_finale_stage')[0].replace('185, "fff1dc"','91, "fff1dc"').replace('115, "ffdca8"','68, "ffdca8"').replace('120, "ffe8c8"','60, "ffe8c8"').replace('1173','S.CLOSE-1').replace('1174','S.CLOSE').replace('655','S.ENTER-16').replace('685','S.ENTER').replace('745','S.ENTER+44')
p.write_text(s)
