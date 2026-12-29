"""Retarget the local DAC replay, including a frame-aligned handoff to SMB."""
from pathlib import Path
import numpy as np
from stage import picture, PALETTE, E
from script import drop, F, shots, frame, at, FPS,LEAD
import mix
from script import DATA

def recorded(name):
    # Only the fixed inputs outside the audiovisual stream are stored.
    lines=(DATA/name).read_bytes().splitlines()
    return np.frombuffer(b"".join(line+b"\n" for line in lines),"u1").reshape(-1,32)

header=(DATA/"route.txt").read_bytes().splitlines()
slot=header.index(b"@frames")
header[slot:slot+1]=[b""]*3028
setup,ending=recorded("setup.txt"),recorded("ending.txt")
assert len(setup)==3258 and len(ending)==4140
# Rebuild the recorded timing grid from its periodic interval lengths.
cadence=np.array(list((DATA/"cadence.txt").read_text().strip()),dtype=int)
assert cadence.shape==(336,) and set(cadence)=={0,1}
starts=3352+np.r_[0,np.cumsum(261+np.resize(cadence,F-1))]
poll=starts[:,None]+2*np.arange(84)
stop=starts[-1]+181
step=np.full(stop-len(setup),168,dtype="i8")
step[starts-3259]=166
step[poll-3258]=108
step[poll-3257]=60
step[starts+167-3258]=62
step[starts+175-3258]=166
step[starts+180-3258]=170
cycles=104795232+np.r_[0,np.cumsum(step[:-1])]
blank=np.tile(np.frombuffer(b"e 000000000 . ........ ........\n","u1"),(len(cycles),1))
for j in range(9):
    blank[:,10-j]=48+(cycles//10**j)%10
events=np.concatenate([setup,blank,ending])
times=(events[:,2:11]-48)@(10**np.arange(8,-1,-1))
assert np.all(np.diff(times)>0)
glyph=np.frombuffer(b'RLDUTSBA',np.uint8)
pad=np.where(np.unpackbits(np.arange(256,dtype=np.uint8)[:,None],axis=1,bitorder='little'),glyph,46).astype('u1')
n,face=picture(0)
initial=n.tobytes()
oam=bytearray([248,0,0,0]*64)
oam[:42]=face
assert len(oam)==256 and len(initial)==1024 and len(PALETTE)==32
events[325:580,14:22]=pad[np.frombuffer(oam[:255][::-1],'u1')]
events[583,14:22]=pad[oam[-1]]
events[587:2667,14:22]=pad[np.frombuffer(initial*2+PALETTE,'u1')]
pages=[n.copy(),n.copy()]
shown=0
packets=np.empty((F,84),'u1')
# Each vertical strip writes 5 tiles. Paint only the invisible page, then swap.
def diff(screen,goal,dest):
    writes=[]
    for x in np.flatnonzero((goal!=screen).any(0)):
        y=0
        while y<32:
            if goal[y,x]==screen[y,x]:
                y+=1;continue
            y=min(y,27)
            addr=0x2000+dest*1024+y*32+int(x)
            writes.append([addr>>8,addr&255,*goal[y:y+5,x]])
            y+=5
    return writes
# Reserve time before each edit to load the new set completely offscreen.
# Addresses in the last two rows are attribute bytes. The last legal
# five-tile transfer begins in row 27, ending at or before $23ff / $27ff.
from functools import lru_cache
picture=lru_cache(maxsize=128)(picture)
cuts=[int(np.ceil((t+LEAD)*FPS)) for t,_ in shots[1:]]+[F]
first=0
schedule=[]
while first<F:
    dest=1-shown
    screen=pages[dest]
    cut=next(c for c in cuts if c>first)
    last=min(first+2,cut)
    while last<cut:
        goal,newface=picture(last)
        writes=diff(screen,goal,dest)
        if len(writes)<=6*(last-first):break
        last+=1
    if last<cut and cut-last<40:
        nextgoal=picture(cut)[0]
        if len(diff(pages[shown],nextgoal,shown))>6*(cut-last):last=cut
    if last==cut:
        goal,newface=picture(cut)
        writes=diff(screen,goal,dest)
        if len(writes)>6*(last-first):
            raise RuntimeError((first,last,len(writes),at(cut)))
    schedule.append((first,last,len(writes)))
    screen[:]=goal
    writes.extend([[0x20+4*dest,0,*goal[:5,0]]]*((last-first)*6-len(writes)))
    packets[first:last,:42]=np.array(writes,'u1').reshape(-1,42)
    for k in range(first,last):
        if k==last-1:shown=dest;face=newface
        moving=face
        if k<last-1 and at(k)[1]==at(first)[1]:
            candidate=picture(k)[1]
            if all(abs(candidate[b]-face[b])<=6 for b in (8,11,24,27)):
                moving=candidate
        packets[k,42:]=list(moving)
        packets[k,-1]=20+shown
    first=last
np.savetxt('schedule.txt',schedule,fmt='%d')
mix.arrange(events,poll,pad,packets)
assert np.array_equal(events[poll[:,::-1],23:31],pad[packets^192])
assert np.array_equal(events[stop:,14:],ending[:,14:])
early=[104140046,104169827,104199607,104229388,104259168,104288949,104318730,
       104348510,104378291,104408072,104437852,104467633,104497414,104527194,
       104556975,104586756,104616536,104646317,104676098,104705878,104735659,104765440]
bound=np.r_[early,(104825001+(np.arange(3519,18957-drop)-3520)*29780.5).astype('int64')]
for frame,j in enumerate(np.searchsorted(times+11,bound),3497):

    header[10+frame]=b'f . '+events[j,14:31].tobytes()
assert all(header) and len(header)==7879
header[9]=b'comment DO THE MARIO / SMB1'
with open('Do-the-Mario.rnm','wb') as f:
    f.write(b'\n'.join(header)+b'\n')
    events.tofile(f)
p=np.hstack([np.packbits(events[:,x:x+8]!=46,axis=1) for x in (14,23)])
def boundary(name):
    return bytes.fromhex((DATA/name).read_text())
pads=boundary("intro.txt")+p[:-1].tobytes()+boundary("outro.txt")
assert len(pads)==797316*2
Path('Do-the-Mario.pads').write_bytes(pads)
rev=bytes(int(f'{i:08b}'[::-1],2) for i in range(256))
Path('Do-the-Mario.r08').write_bytes(pads.translate(rev))
print(len(schedule),'swaps',len(events),'events',len(header)-10,'frames',len(pads)//2,'latches')

