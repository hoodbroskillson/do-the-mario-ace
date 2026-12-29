"""Metasprites and scenery composed of tiles from both SMB pattern tables."""
from script import *
E,A,B,C=0x24,0x25,0x26,0x27
raw=rom.read_bytes()
data=np.unpackbits(np.frombuffer(raw[-8192:],'u1')).reshape(2,256,2,8,8)
tiles=data[:,:,0]+2*data[:,:,1]
assert np.array_equal(tiles[1,36:40],np.broadcast_to(np.arange(4)[:,None,None],(4,8,8)))
def giant(ids):
    return np.vstack([np.hstack(tiles[0,ids[j:j+2]]) for j in range(0,len(ids),2)])
man=giant([0,1,2,3,4,5])
small=giant([0x32,0x33,0x34,0x35])
cap=giant([0x76,0x77,0x78,0x79])
punct={' ':E,'.':0xaf,'-':0x28,'!':0x2b,'*':0x29}
from motion import boxes,hands,keys
from PIL import Image,ImageDraw
PALETTE=bytes.fromhex('0f 16 36 07  0f 30 17 06  0f 30 21 11  0f 28 37 17   0f 28 30 0f  0f 16 36 07  0f 28 16 30  0f 30 30 30')
track=np.loadtxt('track.txt')
times=list(map(int,keys[::2]))
wrists=np.array([[hands[c] for c in s] for s in keys[1::2]])
def picture(k):
    t,j=at(k)
    f=max(0,t*rate)
    i=min(1213,int(f))
    n=np.full((32,32),E,'u1')
    a=np.full((16,16),2,'u1')
    o=bytearray([248,0,0,0]*10+[248,0])
    def finish():
        n[30:]=sum(a[p::2,q::2]<<(4*p+2*q) for p in range(2) for q in range(2)).reshape(2,32)
        return n,o
    def line(s,x,y,p):
        l=max(0,min(32-len(s),x-len(s)//2))
        n[y,max(0,l-1):l+len(s)+1]=E
        n[y,l:l+len(s)]=[punct[c] if c in punct else int(c,36) for c in s.upper()]
        a[y//2,l//2:(l+len(s)+1)//2]=p
    if j>=33:
        if j==35:return finish()
        for z in range(29):
            x,y=(z*13)%30+1,(z*7+z*z//3)%26+2
            if y<8 or y>20:n[y,x]=0x29 if (k//9+z)%7==0 else 0xaf
        n[10,16]=0x29
        if j==34:
            for z,c in enumerate('DIC'):
                for r,s in zip(*np.where(tiles[1,int(c,36)])):
                    n[12+r,4+8*z+s]=A
        return finish()
    n[:18]=B
    a[9:15]=3;n[18:30]=B
    for x,y in [(1,1),(9,8),(16,5),(25,4)]:
        n[y,x:x+5]=[0xb8,0x4b,A,0x50,0xb9]
        n[y+1,x:x+5]=[0xbc,A,A,A,0xbd]
    # Sandstone spire, arch and distant landing ledge.
    for y in range(6,18):
        x=4+(y-6)//4
        n[y,x:8]=0x45 if y%3==0 else C
        a[y//2,x//2:4]=3
    for y in range(10,18):
        l=18+(y-10)//2
        n[y,l:24]=C
        a[y//2,l//2:12]=1
    n[10,18:24]=0x45; n[15:18,21:23]=E;n[14,22]=E
    n[15:18,28:32]=0x45;a[7:9,14:]=1
    for x,y in [(2,25),(4,26),(12,22),(26,24),(16,27),(9,19)]:n[y,x:x+2]=C
    cx,top,bot=boxes[j]
    h=bot-top
    hx,hy,bx,lx,ly,rx,ry=track[i]
    # Upper body turns and the two-step accents under the printed credits.
    turn=next(v for stop,v in [(25,1),(46,0),(61,1),(83,0),(107,1),(144,0),(179,1),(195,0),(213,1),(269,0),(330,1),(350,0),(423,1),(512,0),(568,1),(608,0),(644,1),(719,0),(742,1),(809,0),(839,1),(906,0),(940,1),(979,0),(1042,1),(1113,0),(1132,1),(1220,0)] if i<stop)
    if j in (8,9,23):
        x=round(bx*.8)-8;y=round(bot)-32
        if j==23:y=88
        ids=[0,1,2,3,4,5,6,7] if (i//6)%2 else [8,9,10,11,12,13,14,15]
        for z,tile in enumerate(ids):
            o[8+z*4:12+z*4]=bytes([y-1+8*(z//2),tile,1+turn*64,x+8*((z%2)^turn)])
    else:
        canvas=Image.new('L',(32,30))
        d=ImageDraw.Draw(canvas)
        def xy(x,y):return round(x/10-.5),round(y/8-.5)
        def stroke(x,y,u,v,w,c):
            d.line([xy(x,y),xy(u,v)],fill=c,width=max(1,round(w*h/9)))
        idx=max(0,bisect.bisect_right(times,f)-1)
        q=min(1,(f-times[idx])/(times[idx+1]-times[idx]))
        wrist=(wrists[idx]*(1-q)+wrists[idx+1]*q)*h/100
        for peak,s in [(292,1),(316,-1),(336,1),(345,1),(477,-1),(580,1),(615,-1),(642,-1),(668,-1),(675,1),(684,-1),(695,1),(747,-1),(909,1),(918,1),(933,-1),(941,-1),(973,1),(1005,-1),(1043,1),(1078,-1),(1096,1),(1124,1),(1149,-1)]:
            amp=max(0,1-abs(f-peak)/5)*h*.16
            if s==1:ry=min(ry,bot-amp)
            else:ly=min(ly,bot-amp)
        mid=(hx+bx)/2
        for sign,(u,v),fx,fy in zip([-1,1],wrist,[lx,rx],[ly,ry]):
            stroke(bx+sign*h*.053,hy+h*.54,fx,fy-h*.06,.133,1)
            stroke(fx-sign*h*.02,fy-h*.037,fx+sign*h*.058,fy-h*.037,.082,3)
            shoulder=mid+sign*h*.084
            elbow=mid+sign*max(h*.173,u*.62)
            ey=hy+h*.31+v*.25
            stroke(shoulder,hy+h*.3,elbow,ey,.094,2)
            stroke(elbow,ey,mid+sign*u,hy+v,.078,2)
            
        stroke(mid,hy+h*.28,bx,hy+h*.6,.235,1)
        stroke(mid,hy+h*.28,mid,hy+h*.43,.125,2)
        for s in (-1,1):
            stroke(mid+s*h*.073,hy+h*.29,bx+s*h*.073,hy+h*.49,.045,3)
        front=any(lo<=i<=hi for lo,hi in [(22,31),(42,49),(62,71),(81,85),(106,142),(181,193),(215,264),(287,302),(321,339),(428,489),(532,548),(571,585),(608,627),(649,666),(677,718),(741,765),(802,814),(835,846),(899,918),(940,956),(974,995),(1036,1111),(1127,1156)])
        if h>=130:
            pixels=['001111100','011121110','111111111','032323230','032222230','023333320','002222200'] if front else ['001111100','011112110','111111111','332232200','323222222','332233330','022222200']
        elif h>=85:
            pixels=['0111100','1111111','3232323','3222223','0233320','0022200'] if front else ['0111100','1111111','3323200','3222222','3233330','0222200']
        else:
            pixels=['01110','11111','32322','22330']
        head=Image.fromarray(np.array([list(r) for r in pixels],'u1')[:,::(-1 if turn else 1)])
        w,hh=head.size
        x=round(hx/10-w/2);y=round(hy/8)
        canvas.paste(head,(x,y),head.point(lambda v:255 if v else 0))
        for z,(sign,(u,v)) in enumerate(zip([-1,1],wrist)):
            px=round((mid+sign*u)*.8);py=round(hy+v)
            size=5 if h>125 else 2 if h>80 else 0
            for b in range(4 if size else 1):
                l=8+16*z+4*b
                o[l:l+4]=bytes([max(0,min(229,py-5+size*(b//2)-size//2)),0x75,3,max(0,min(248,px-4+size*(b%2)-size//2))])
        m=np.array(canvas);mask=m>0
        for dy,dx in ((-1,0),(1,0),(0,-1),(0,1)):
            yy,xx=np.where(mask);n[np.clip(yy+dy,0,29),np.clip(xx+dx,0,31)]=E
        n[:30][mask]=E+m[mask]
        a[:15][mask.reshape(15,2,16,2).any((1,3))]=0
        n[:30][(a[:15].repeat(2,0).repeat(2,1)==0)&~mask]=E
    if j<32:
        rows=cards[j]
        center=16 if j in (3,8,9,10,11,19,20,28,29,30) else 21 if cx<150 else 10
        gap=2 if len(rows)<=13 else 1
        start=15-(len(rows)-1)*gap//2
        for z,s in enumerate(rows):
            y=start+gap*z;x=center
            if j in (0,1,2):x=10;y=10+2*z
            if j==3:y=[1,3,4,27,28][z]
            if j==8:y=8+2*z
            if j in (10,11,28,29,30):y=z+1 if z<(len(rows)+1)//2 else 29-len(rows)+z
            if j in (12,13):y=1+z if z<5 else 16+2*(z-5);x=16 if z<5 else 10
            if j==13 and z==7:y=25;x=16
            if j in (19,20):y+=4
            if j==31:x=9;y=z+9 if z else 2;x=16 if not z else 9
            line(s,x,y,2 if s.isupper() else 3)
    return finish()
