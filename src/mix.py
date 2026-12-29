"""Mix the supplied dialogue, music and effects for playback via the NES DAC."""
import numpy as np
from script import decode,FPS,LEAD

def levels(ticks):
    rate=88200
    # Downmix, remove subsonic rumble and filter above 9.7 kHz before sampling.
    x=decode(rate,'highpass=f=37,equalizer=f=3100:t=q:w=1.25:g=1.4,aresample=20000:resampler=soxr:precision=24,aresample=88200:resampler=soxr:precision=24')

    # Gentle gain control. Keep the source's fade to silence.
    window=882
    rms=np.sqrt(np.mean(np.pad(x,(0,-len(x)%window)).reshape(-1,window)**2,axis=1))
    w=np.hanning(39);env=np.convolve(rms,w/w.sum(),'same')
    mid=np.percentile(env[env>.01],52)
    gain=np.clip((mid/(env+1e-5))**.33,.8,1.42)
    sec=ticks.ravel()/(236250000/132)-LEAD
    q=sec*rate
    idx=np.clip(q.astype('int64'),0,len(x)-2)
    s=x[idx]+(x[idx+1]-x[idx])*(q-idx)
    s[(q<0)|(q>=len(x)-1)]=0
    s*=np.interp(sec,(np.arange(len(env))+.5)*.01,gain)
    s=np.tanh(s*(1.36/np.percentile(abs(s),99.92)))
    # Invert the NES's nonlinear TND mixer response at each DAC code.
    d=np.arange(128);table=d/(22638+100*d);table/=table[-1]
    target=(.5+.495*s)*np.minimum(1,np.maximum(0,(sec+.6)/.42))*np.minimum(1,np.maximum(0,(sec[-1]-sec)/.5))
    # Two passes of feedback move some rounding noise away from the voice.
    ideal=np.interp(target,table,d)
    a=np.rint(ideal).astype('i2')
    for _ in range(2):
        error=table[a]-target
        a=np.rint(np.interp(target-.5*np.r_[0.,error[:-1]],table,d)).astype('i2')
    print('Mix-to-DAC correlation',np.corrcoef(target[::10],table[a[::10]])[0,1])
    return a.astype('u1').reshape(-1,2)
def arrange(events,poll,pad,packets):
    # Use only the original two-samples-per-unit DAC routine, with no APU score.
    ends=poll[:,0]
    stop=ends[-1]+181
    pos=np.ones(stop,bool);pos[:3258]=False;pos[poll+1]=False
    pos=np.flatnonzero(pos)
    duration=np.full(stop,168,np.int32)
    duration[ends-1]=167;duration[ends+166]=169
    duration[ends+173]=167;duration[ends+179]=167;duration[ends+180]=170
    t=np.cumsum(duration[pos])-duration[pos]
    actual=(events[pos,2:11]-48)@(10**np.arange(8,-1,-1))
    assert np.abs(actual-actual[0]-(t&~1)).max()<=2
    ticks=np.stack((t+77,t+159),axis=1)
    ticks[np.searchsorted(pos,ends[:,None]+np.arange(168,180)),0]-=1
    samples=levels(ticks)
    p=np.zeros((stop,2),'u1')
    p[pos]=(samples^0x40)<<1
    p[poll+1,0]=p[poll,1]
    p[poll[:,::-1],1]=packets^192
    for x in (ends-1,ends+167,ends+173,ends+179,stop-1):p[x,0]|=1
    events[3258:stop,14:22]=pad[p[3258:,0]]
    events[3258:stop,23:31]=pad[p[3258:,1]]
    samples.tofile('dac.bin')
    print('Rendered',samples.size,'samples. Last cycle',t[-1]+159+int(actual[0])+4)
