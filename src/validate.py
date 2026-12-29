from pathlib import Path
from capture import view, sheet, root
from script import F, FPS, LEAD, shots, drop, decode, frame, seconds, at
from stage import picture, tiles
import numpy as np, filecmp
checks=[]
def ok(message):
    print('PASS',message)
    checks.append('PASS '+message)
for suffix in ('idx','wav','log','pads','apu'):
    assert filecmp.cmp(root/('final.'+suffix),root/('pads.'+suffix),shallow=False),suffix
v=view('final')
assert len(v)==20301-drop
ok(f'RatNES movie and two-port test have identical pixels, audio, logs and traces across {len(v):,} frames.')
pads=Path('Do-the-Mario.pads').read_bytes()
assert pads==(root/'final.pads').read_bytes()
assert pads.translate(bytes(int(f'{i:08b}'[::-1],2) for i in range(256)))==Path('Do-the-Mario.r08').read_bytes()
ok(f'Both controller formats agree on {len(pads)//2:,} latch pairs.')
dac=np.fromfile('dac.bin','u1')
apu=np.fromfile(root/'final.apu','u1').reshape(-1,2)[:len(dac)]
assert np.all(apu[:,0]==0x11) and np.array_equal(dac,apu[:,1]&127)
ok(f'All {len(dac):,} planned 7-bit levels reached $4011 in order.')
table=np.loadtxt('schedule.txt',dtype=int)
assert table[0,0]==0 and table[-1,1]==F and np.all(table[1:,0]==table[:-1,1])
assert np.all(table[:,2]<=6*(table[:,1]-table[:,0]))
ok(f'{len(table)} background swaps within the 30-tile per frame budget.')
from design import render,pal
import wave
BASE=3519
seen=set()

for j,(start,k,count) in enumerate(table[:-1]):
    expected=render(k)
    actual=pal[v[BASE+k]]
    if not np.array_equal(expected,actual):
        raise AssertionError((k,at(k),np.count_nonzero(actual!=expected)))
    seen.add(at(k)[1])

assert seen==set(tag for t,tag in shots)
for sec,j in shots[1:]:
    assert int(np.ceil((sec+LEAD)*FPS)) in table[:,1]
ok('All 32 credit cards and subsequent cuts scheduled on the first NES frame at or after the source cut.')

ok(f'All {len(seen)} staging cues present. All {len(table)-1:,} intermediate page swaps pixel-checked against the tile renderer.')
sheet('final',[BASE+frame(t) for t in [1,4.35,6.5,8,12,15,18,22,24.6,32,39.95,42.6]],4,out='Do-the-Mario.png')
with wave.open(str(root/'final.wav')) as w:
    assert w.getframerate()==48000 and w.getnchannels()==1
    pcm=np.frombuffer(w.readframes(w.getnframes()),'<i2').astype(float)
x=decode(48000).astype(float)
origin=round((104795236/(236250000/132)+LEAD)*48000)
stats=[]
for t in range(0,40,2):
    i=round(t*48000)
    z=x[i:i+48000].copy()
    q=pcm[origin+i-90:origin+i+48090]
    z-=z.mean()
    j=np.fft.irfft(np.fft.rfft(q,131072)*np.fft.rfft(z[::-1],131072))[47999:48180].argmax()
    c=np.corrcoef(z,q[j:j+48000])[0,1]
    stats.append((t,int(j)-90,c))
print(stats)
assert min(r[2] for r in stats)>.68
assert max(abs(r[1]) for r in stats)<24
ok('Matched audio waveform across 20 one-second windows from the dance. Maximum timing offset %.3f ms.'%(max(abs(r[1]) for r in stats)/48))
checks.append('NTSC Windows compatibility host only. Physical hardware untested.')
checks.append('At source second / timing offset in samples at 48 kHz / correlation')
checks.extend(f'{t}  {shift:+d}  {corr:.6f}' for t,shift,corr in stats)
Path('Checks.txt').write_text('\n'.join(checks)+'\n')
