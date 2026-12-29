from stage import *
from capture import pal,Image
def render(k):
    n,f=picture(k)
    oam=bytearray([248,0,0,0]*64)
    oam[:42]=f
    y,x=np.indices((30,32))
    a=n[30:].reshape(8,8)
    p=(a[y//4,x//4]>>(2*(x//2%2)+4*(y//2%2)))&3
    img=(tiles[1,n[:30]]+4*p[...,None,None]).transpose(0,2,1,3).reshape(240,256)
    for y,t,flags,x in reversed(np.frombuffer(oam,'u1').reshape(-1,4).tolist()):
        if y>230:continue
        v=tiles[0,t][::(-1 if flags&128 else 1),::(-1 if flags&64 else 1)]
        part=img[y+1:y+9,x:x+8];part[v!=0]=v[v!=0]+16+4*(flags&3)
    return pal[np.frombuffer(PALETTE,'u1')[img]]
