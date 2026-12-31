"""Sun Relay. Multiplane cel animation and optical effects, at 24 fps."""
import json,math,functools
from pathlib import Path
from math import sin,cos,pi,exp
import cv2 as cv
import numpy as np
from PIL import ImageFont,Image,ImageDraw

BASE=Path(__file__).resolve().parent
CUTS=json.loads((BASE/'cuts.json').read_text())
FPS=24
S=2
W,H=540*S,960*S
cv.setNumThreads(3)
def xy(x,y):return round(S*x),round(S*y)
def clamp(x):return min(1,max(0,x))
def smooth(x):
    x=clamp(x)
    return x*x*(3-2*x)
def blend(dst,src,mask):
    m=cv.cvtColor(mask,cv.COLOR_GRAY2BGR)
    return cv.add(cv.multiply(src,m,scale=1/255),cv.multiply(dst,255-m,scale=1/255))
@functools.lru_cache(None)
def art(n):
    file=BASE/('assets' if n in ('city','road','run') else 'cels')/(n+'.png')
    im=cv.imread(str(file),0 if n.startswith('mask') else 1)
    if im is None:raise FileNotFoundError(file)
    return im
def camera(im,x,y,z,theta=0):
    h,w=im.shape[:2]
    f=max(W/w,H/h)*z
    x=min(w-W/(2*f),max(W/(2*f),x*w))
    y=min(h-H/(2*f),max(H/(2*f),y*h))
    a=cv.getRotationMatrix2D((x,y),theta,f)
    a[:,2]+=(W/2-x,H/2-y)
    return cv.warpAffine(im,a,(W,H),borderMode=cv.BORDER_REFLECT_101),lambda u,v:tuple((a@np.array([u*w,v*h,1]))/S)
def line(dst,x,y,X,Y,color,width=1):
    cv.line(dst,xy(x,y),xy(X,Y),color,max(1,round(width*S)),cv.LINE_AA)
def box(dst,x,y,X,Y,c):cv.rectangle(dst,xy(x,y),xy(X,Y),c,-1)
def glow(dst,x,y,r,p=1,c=(40,143,255),ratio=1):
    # Small additive optical elements are rendered only within the affected rectangle.
    if p<.01:return
    x,y=xy(x,y)
    w,h=max(2,int(S*r)),max(2,int(S*r*ratio))
    x0,y0,x1,y1=max(0,x-w),max(0,y-h),min(W,x+w),min(H,y+h)
    if x0>=x1 or y0>=y1:return
    q=halo(c)
    patch=cv.resize(q,(2*w,2*h))[y0-y+h:y1-y+h,x0-x+w:x1-x+w]
    d=dst[y0:y1,x0:x1]
    cv.addWeighted(d,1,patch,p,0,dst=d)
@functools.lru_cache(None)
def halo(c):
    y,x=np.mgrid[-1:1:151j,-1:1:151j]
    return ((np.maximum(0,1-np.sqrt(x*x+y*y))**2.7)[:,:,None]*c).astype('uint8')
def flash(d,f,c=(228,248,255)):
    if f>.003:cv.addWeighted(d,1-clamp(f),np.full_like(d,c),clamp(f),0,dst=d)
def flare(d,x,y,p):
    glow(d,x,y,230,p)
    glow(d,x,y,98,p,(148,247,255))
    glow(d,x,y,470,p*.85,(87,179,255),.029)
    glow(d,x,y,368,p*.55,(78,111,255),.086)
    for i,r in [(-.32,13),(-.58,53),(-.67,28)]:
        glow(d,270+i*(x-270),480+i*(y-480),r,p*.6,(125,89,46))
rng=np.random.default_rng(55)
drops=rng.random((530,5)).tolist()
def rain(d,t,v=0,density=1):
    a=d.copy()
    for i,(u,w,z,l,b) in enumerate(drops[:int(490*density)]):
        speed=500+1200*z
        y=(w*1100+t*speed)%1100-80
        x=(u*850-(.23+v)*speed*t)%850-140
        h=6+l*36
        line(a,x,y,x-(.23+v)*h,y+h,(245,233,206),.36+.52*b)
    cv.addWeighted(d,.77,a,.23,0,dst=d)
def spark(d,x,y,t,r=1,count=50):
    for u,w,z,l,b in drops[:count]:
        a=(u+t*(.25+b*.63))%1
        phi=w*2*pi+a*.52
        s=(16+z*195)*r
        px=x+s*cos(phi)*a
        py=y+s*sin(phi)*a-a*a*132*r
        k=sin(pi*a)
        line(d,px,py,px-k*7*r*cos(phi),py-k*7*r*sin(phi)+5*k,(45,140+100*k,254),k*(.8+2*l))
        if l>.74:glow(d,px,py,14,k*.8)
def spray(d,x,y,t,f):
    for u,w,z,l,b in drops[:135]:
        a=(u+t*(1.4+2*b))%1
        X=x-(w*240+20)*a*f
        Y=y-z*290*a*(1-a)*f
        line(d,X,Y,X-8*l*f,Y+(2*a-1)*l*8*f,(178+73*l,147+90*l,117+94*l),.42+1.2*z)
def stripes(d,t,road,scale,off=0,limit=None):
    # Guard rail, lane markings and expansion joints in camera space.
    start=0 if limit is None else max(0,limit[0])
    end=540 if limit is None else min(540,limit[1])
    if end<=start:return
    def rect(x,y,X,Y,c):
        if x<end and X>start:box(d,max(x,start),y,min(X,end),Y,c)
    rect(start,road-31*scale,end,road+104*scale,(54,37,22))
    rect(start,road-31*scale,end,road-26*scale,(104,82,56))
    rect(start,road+104*scale,end,road+132*scale,(31,22,17))
    rect(start,road+117*scale,end,road+120*scale,(87,67,42))
    rect(start,road+132*scale,end,road+181*scale,(25,17,13))
    for i in range(66):
        u,w,z,b,l=drops[i]
        y=road+(-26+129*z)*scale
        x=(u*830-t*1070*scale*(.89+z*.2))%830-186
        rect(x,y,x+172*w,y+scale*(1.5+l*2),(65+b*53,43+b*45,23+52*b) if l<.82 else (48,64,100+115*w))
    for j in range(-1,9):
        x=((j*230-(t*1120)%230)*scale)+off
        rect(x,road+47*scale,x+110*scale,road+53*scale,(141,190,241))
        rect(x,road-117*scale,x+7*scale,road-30*scale,(37,26,17))
        rect(x+3*scale,road-117*scale,x+5*scale,road-30*scale,(166,119,78))
    for k in (55,81,112):
        rect(start,road-(k+6)*scale,end,road-k*scale,(40,27,21))
        rect(start,road-(k+7)*scale,end,road-(k+5)*scale,(157,131,85))
    if limit is None:rect(0,road+181*scale,540,960,(21,14,12))
def paste(d,img,x,y,scale,reflect=False,alpha=1):
    # x,y of sprite origin, in stage units
    w,h=xy(img.shape[1]*scale,img.shape[0]*scale)
    x,y=xy(x,y)
    X,Y=max(0,x),max(0,y)
    x1,y1=min(W,x+w),min(H,y+h)
    if x1<=X or y1<=Y:return
    p=cv.resize(img,(w,h),interpolation=cv.INTER_LINEAR)[Y-y:y1-y,X-x:x1-x]
    m=np.clip((211-p.min(axis=2).astype('int16'))*4,0,255).astype('uint8')
    if reflect:
        m=cv.convertScaleAbs(m,alpha=alpha)
        p=cv.blur(p,(27,5))
    dest=d[Y:y1,X:x1]
    dest[:]=blend(dest,p,m)
def bike(d,t,j,z,x,y,ground=True):
    im=art('bike'+str(j)).copy()
    if j>=5:
        im[:73,470:]=255
        im[:20,:]=255
        im[:48,:202]=255
    up=clamp((j-8)/4)
    X=x-375*z
    Y=y-532*z
    for cx,cy in [(140,430),(round(598-30*up),round(430-183*up))]:
        for k in range(9):
            theta=t*13+2*pi*k/9
            for r in [65,72]:
                cv.ellipse(im,(cx,cy),(r,r),0,math.degrees(theta),math.degrees(theta)+25,(72,90,103),2,cv.LINE_AA)
    if ground:
        cv.ellipse(d,xy(x,y),xy(308*z,17*z),0,0,360,(22,14,10),-1)
        mirror=cv.resize(im[:532][::-1],(768,199))
        paste(d,mirror,X,y,z,True,.43)
    paste(d,im,X,Y,z)
    glow(d,X+(569-115*up)*z,Y+(251-142*up)*z,146*z,.93)
    glow(d,X+(569-115*up)*z,Y+(251-142*up)*z,212*z,1.25,(116,205,255),.083)
    glow(d,X+68*z,Y+(315+57*up)*z,76*z,.88,(26,38,255))
    if ground:spray(d,X+125*z,y-4,t,z)
def tracking(n,t,a,u):
    jumping=n=='jump'
    close=n=='chase'
    k=.21+.26*u if n=='ride' else .49+.14*u if close else .674+.17*u if jumping else .49+.093*u
    d,_=camera(art('road'),k,.44,1.12 if not close else 1.58)
    if n=='run':
        d=cv.GaussianBlur(d,(21,9),5)
        # Lamp gallery windows with independently passing pillars.
        for i in range(4):
            x=(i*310-a*673)%1240-310
            box(d,x,0,x+26,960,(30,23,21))
            box(d,x+25,0,x+28,960,(71,105,147))
        for y in [101,142,701,737]:box(d,0,y,540,y+11,(24,18,13))
        box(d,0,752,540,960,(54,36,25))
        for i in range(13):
            x=(i*122-a*710)%1586-600
            line(d,x,754,x*2-270,960,(23,16,14),3)
        loc=[(0,0,590,500,305,390),(592,0,1040,500,205,292),(1080,0,1536,500,166,237),
             (0,508,586,1024,298,330),(605,508,1010,1024,163,238),(1040,508,1536,1024,210,294)]
        idx=int(a*12)%6
        x,y,X,Y,ctr,orb=loc[idx]
        im=art('run')[y:Y,x:X]
        z=.81+.28*smooth(u)+.43*smooth((u-.77)/.23)
        left=181+154*u-ctr*z
        top=781-485*z-12*cos(8*pi*a)+118*smooth((u-.55)/.45)
        paste(d,im,left,top,z)
        flare(d,left+orb*z,top+170*z,.46)
        for i in range(2):
            x=(i*1120-1430*a+863)%2240-150
            box(d,x,0,x+49,960,(23,15,10))
            box(d,x+49,0,x+53,960,(46,33,23))
        return d
    if jumping:
        q=clamp((a-.76)/3.35)
        z=.91-.42*sin(pi*q)
        x=185+188*u
        road=677+18*sin(q*pi)
        y=road-4*q*(1-q)*236+18*sin(19*(a-4.11))*exp(-7*abs(a-4.11))
        left=220-(a-.76)*600
        right=382+(4.11-a)*630
        stripes(d,t,road,.83,limit=(0,left))
        stripes(d,t,road,.83,limit=(right,540))
        j=round(8+4*smooth((a-.3)/.55)-4*smooth((a-2.4)/1.4))
        bike(d,t,j,z,x,y,q in (0,1))
        if a>4.1:spray(d,x+145,road,a,1.45)
        flash(d,.35*exp(-25*abs(a-4.1)))
    else:
        d=cv.blur(d,(11 if close else 5,1))
        z=1.37+.51*u if close else .61+.25*u*u
        road=730+65*u if close else 650+43*u
        stripes(d,t,road,z)
        j=round(4+4*smooth(u)) if close else round(8*smooth(a/1.47))
        x=252+94*u if not close else 151+126*u
        bike(d,t,j,z,x,road+2.5*sin(36*t))
        # Passing bridge trusses give a near wipe between cuts.
        for i in range(2):
            xx=(i*1620+1262-t*1780)%3240-330
            line(d,xx,0,xx-220,960,(29,21,14),37)
            line(d,xx+19,0,xx-201,960,(62,49,28),3)
        if close:glow(d,419,305,338,.32,(46,124,235))
    rain(d,t,1.8 if not jumping else .82,.56)
    return d

def sun(d,x,y,t,r,p):
    # Orbiting fragments and two curling solar prominences
    for k in range(3):
        points=[]
        for i in range(34):
            phi=t*(1.9+k*.18)+i*.054+2.09*k
            radius=r*(1+.3*sin(3*phi+4*t)+.075*sin(phi*11+2*t))
            points.append(xy(x+radius*cos(phi),y+radius*sin(phi)))
        cv.polylines(d,[np.int32(points)],False,(47,180+23*k,255),2,cv.LINE_AA)
    spark(d,x,y,t,r/82)
    flare(d,x,y,p)
def birds(d,t):
    for i,(u,v,w,l,b) in enumerate(drops[:11]):
        x=740+u*312-t*(128+68*v)
        y=170+w*160+51*sin(.81*t+u*4)-t*16
        r=4+11*l
        for f in [-1,1]:
            angle=sin(9*t+b*4)
            line(d,x,y,x+f*.48*r,y-.43*r,(52,48,64),r*.115)
            line(d,x+f*.48*r,y-.43*r,x+f*r,y+.47*r*angle,(52,48,64),r*.087)
def blink(im,pos,t):
    shut=max(0,1-abs(t-4.625)/.097)
    if not shut:return
    for u,v in [(.45,.443),(.705,.443)]:
        x,y=pos(u,v)
        r=abs(pos(u+.057,v)[0]-x)
        dy=shut*r*.53
        points=np.int32([xy(x+r*i/16,y+dy-r*(.42-.31*(i/16)**2)) for i in range(-16,17)])
        top=np.array([xy(x+r,y-r*.25),xy(x,y-r*.39),xy(x-r,y-r*.25)])
        cv.fillPoly(im,[np.vstack([points,top])],(54,87,146),cv.LINE_AA)
        cv.polylines(im,[points],False,(13,12,18),max(2,int(r*.15)),cv.LINE_AA)
@functools.lru_cache(None)
def typeplate():
    cached=BASE/'assets/title.png'
    if cached.is_file():return cv.imread(str(cached),cv.IMREAD_GRAYSCALE)
    p=Image.new('L',(W,H))
    draw=ImageDraw.Draw(p)
    for name,size,y,label in [('Baskerville',77,576,'SUN RELAY'),('Futura',12,646,'A   W E B   W I Z A R D   F I L M')]:
        font=ImageFont.truetype('/System/Library/Fonts/Supplemental/'+name+'.ttc',size*S)
        draw.text(xy(270,y),label,fill=255,font=font,anchor='mm')
    return np.asarray(p)
def render(t):
    i=max(k for k,c in enumerate(CUTS) if c[0]<=t)
    start,n,label,*args=CUTS[i]
    duration=(CUTS[i+1][0] if i+1<len(CUTS) else 45)-start
    a=t-start
    u=a/duration
    if not args:return tracking(n,t,a,u)
    x,y,z0,z1=args
    z=z0+(z1-z0)*(.55*u+.45*smooth(u))
    tilt=0
    if n=='start2':tilt=-12*smooth(u)
    if n=='start3':tilt=8*cos(pi*u)
    if n=='bridge2':tilt=5*(1-u)**2
    if n=='bridge0':tilt=sin(a*29)*.55
    if n=='end0':y+=.14*(1-u)
    if n=='end2':x-=.057*u
    if n=='bridge3':y+=.13*(1-u)
    if n=='road':x-=.13*(1-u)
    if n=='end3':x+=.09*(1-u)
    if n=='start1':x+=.027*(.5-u)
    if n in ('bridge2','start3','bridge0','start2'):
        x+=.003*sin(62*t)
        y+=.003*cos(43*t)
    im=art(n)
    d,pos=camera(im,x,y,z,tilt)
    if n in ('start1','start3','end0','end3','bridge2'):
        mask,_=camera(art('mask'+n),x,y,z,tilt)
        # Rain and windblown light behind foreground ink.
        far=d.copy()
        if n=='end3':
            glow(far,480,310,620,.54,(87,163,255))
            spark(far,310,640,t,2.5,86)
        else:
            rain(far,t,.63,.72)
            if n=='start3':
                for k,(r,b,v,_,_) in enumerate(drops[:195]):
                    angle=2*pi*r
                    s=120+((b+1.4*a)%1)**2*496
                    line(far,270+cos(angle)*s,380+sin(angle)*s,270+cos(angle)*(s+69*v),380+sin(angle)*(s+69*v),(150,126,90),.65)
        d=blend(far,d,mask)
    if n=='start0':sun(d,*pos(.512,.443),t,95*z,.36+.21*cos(t*8.5))
    if n=='road':flare(d,*pos(.869,.398),.78)
    if n=='start1':
        blink(d,pos,t)
        for v in [.45,.702]:glow(d,*pos(v,.445),37,.63*abs(sin(a*4)))
    if n=='start3':
        flare(d,*pos(.501,.43),1.17+sin(t*23)*.15)
        spray(d,*pos(.363,.838),t,1.43)
    if n=='bridge0':flare(d,*pos(.53,.724),.56)
    if n=='bridge1':flare(d,*pos(.653,.407),.51*(1-u))
    if n=='bridge2':
        spray(d,*pos(.32,.738),t,1.5*(1-u)**2)
        glow(d,*pos(.316,.57),141,.8+.2*sin(21*t),(28,53,255))
    if n=='end0':sun(d,*pos(.598,.354),t,72*z,.57+.19*sin(t*6))
    if n=='bridge3':sun(d,*pos(.628,.238),t,73*z,.46+.46*u)
    if n=='end1':
        X,Y=pos(.504,.475)
        sun(d,X,Y,t,29*z+u**3*142,.35+2*u**3)
        for j in range(4):
            r=28+((a*1.64+j/4)%1)**3*613
            cv.ellipse(d,xy(X,Y),xy(r*.87,r),0,0,360,(60,164,255),2,cv.LINE_AA)
        flash(d,u**16)
    if n=='end2':
        X,Y=pos(.621,.169)
        flare(d,X,Y,1.12+.23*sin(t*3))
        for j in range(2):
            phi=1.87*u-.82+j*pi
            cone=np.int32([xy(X,Y)]+[xy(X+1200*cos(phi+b),Y+1200*sin(phi+b)) for b in (-.111,.111)])
            m=d.copy()
            cv.fillConvexPoly(m,cone,(179,239,255),cv.LINE_AA)
            cv.addWeighted(m,.25,d,.75,0,dst=d)
        flash(d,exp(-a*3.8))
        birds(d,a+1)
    if n=='end3':
        glow(d,478,193,432,.5+.2*sin(t*2.3),(44,143,255))
        for j,(b,r,h,l,g) in enumerate(drops[:38]):
            glow(d,(b*696-126*a)%696-66,(1042*r-a*68)%1042,6+h*29,.6*l,(187,236,255))
    if n=='city':
        flare(d,*pos(.458,.32),.77)
        birds(d,a+1.2)
        k=smooth((u-.04)*4)
        if k>0:
            boxlayer=d.copy()
            box(boxlayer,0,0,540,960,(24,15,12))
            cv.addWeighted(boxlayer,.28*k,d,1-.28*k,0,dst=d)
            d=blend(d,np.full_like(d,(207,242,255)),cv.convertScaleAbs(typeplate(),alpha=k))
        flash(d,smooth((u-.82)/.18),(15,10,9))
    if t<24:rain(d,t,.29 if n in ('start3','bridge2') else 0,.54)
    for cue in [2.36,2.51,9.52,13.81,14.03,15.03,20.77]:
        flash(d,.46*exp(-24*abs(t-cue)),(255,234,214))
    return d
