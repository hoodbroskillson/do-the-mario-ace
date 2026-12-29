"""Reorder the captured performance for the hook. Only RatNES pixels and WAV."""
from capture import *
from script import FPS,frame,seconds,LEAD
V=view('final')
def dance(t):return 3519+frame(t)
# The opening shout, arm sweep and left/right cuts are from the same replay.
hook=[(0,39.10),(.35,22.42),(.69,7.84),(1.02,39.38),(1.36,4.86),(2.02,7.63),(2.69,23.40),(3.03,26.9),(3.36,30.55),(3.53,39.48)]
H=round(3.72*FPS)
order=[]
for (t,src),(end,_) in zip(hook,hook[1:]+[(3.72,0)]):
    order.extend(range(dance(src),dance(src)+round(end*FPS)-round(t*FPS)))
assert len(order)==H
run=list(range(175,1583,8))+list(range(2223,3327,8))+list(range(3327,3519,3))
order+=run
order+=list(range(dance(0),dance(seconds+.17)))
filters=[]
for i,(a,b,speed,level) in enumerate([(dance(3.46),dance(3.46)+H,1,1),(175,1583,8,.71),(2223,3327,8,.71),(3327,3519,3,.85),(dance(0),dance(seconds+.17),1,1)]):
    stretch={1:'',8:'atempo=2,atempo=2,atempo=2,',3:'atempo=1.5,atempo=2,'}[speed]
    dur=round(48000*(b-a)/speed/FPS)
    filters.append(f'[1:a]atrim=start_sample={round(a*48000/FPS)}:end_sample={round(b*48000/FPS)},asetpts=PTS-STARTPTS,{stretch}volume={level},apad=whole_len={dur},atrim=end_sample={dur},afade=t=in:d=.006,afade=t=out:st={dur/48000-.025}:d=0.024[a{i}]')
filters.append('[a0][a1][a2][a3][a4]concat=n=5:v=0:a=1,highpass=f=38,lowpass=f=9850,volume=6dB,alimiter=limit=0.96:latency=1[a]')
args=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','pal8','-video_size','256x240','-framerate','39375000/655171','-i','-','-i',str(root/'final.wav'),'-filter_complex',';'.join(filters).replace('d=.006','d=0.006'),'-map','0:v','-map','[a]','-vf','scale=1024:960:flags=neighbor,format=yuv420p','-c:v','libx264','-preset','veryfast','-crf','14','-c:a','aac','-b:a','192k','-movflags','+faststart','Do-the-Mario-Reel.mp4']
lut=np.zeros((256,4),'u1');lut[:64,:3]=pal[:,::-1];lut[:,3]=255
with subprocess.Popen(args,stdin=subprocess.PIPE) as ff:
    for k in order:ff.stdin.write(V[k].tobytes()+lut.tobytes())
    ff.stdin.close()
    assert ff.wait()==0
print(H/FPS,(H+len(run))/FPS,len(order)/FPS)
np.savetxt('reel-frames.txt',order,fmt='%d')
