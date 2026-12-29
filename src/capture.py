"""Convert the raw, unemphasized RatNES palette-index capture to video."""
import re,sys,subprocess
from pathlib import Path
import numpy as np
from PIL import Image
root=Path('.')
pal=np.loadtxt(Path(__file__).resolve().parents[1]/'data'/'palette.txt',dtype='u1')
assert pal.shape==(64,3)
def view(prefix):
    path=root/(prefix+'.idx')
    return np.memmap(path,dtype=np.uint8,mode='r',shape=(path.stat().st_size//61440,240,256))
def sheet(prefix,frames,cols,scale=1,out='check.png'):
    a=view(prefix)
    canvas=np.zeros(((len(frames)+cols-1)//cols*240,cols*256),np.uint8)
    for i,f in enumerate(frames):
        x=i%cols*256;y=i//cols*240
        canvas[y:y+240,x:x+256]=a[f]
    img=Image.fromarray(pal[canvas])
    img.resize((img.width*scale,img.height*scale),0).save(out)
def encode(prefix):
    v=view(prefix)
    from script import drop
    assert len(v)==20301-drop
    args=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','pal8','-video_size','256x240',
          '-framerate','39375000/655171','-i','-','-i',str(root/(prefix+'.wav')),'-vf','scale=1024:960:flags=neighbor,format=yuv420p',
          '-c:v','libx264','-preset','veryfast','-crf','15','-af','highpass=f=38,lowpass=f=9850,volume=6dB,alimiter=limit=0.96:latency=1',
          '-c:a','aac','-b:a','192k','-movflags','+faststart','Do-the-Mario-full.mp4']
    lut=np.zeros((256,4),"u1");lut[:64,:3]=pal[:,::-1];lut[:,3]=255
    with subprocess.Popen(args,stdin=subprocess.PIPE) as ff:
        for frame in v:ff.stdin.write(frame.tobytes()+lut.tobytes())
        ff.stdin.close()
        assert ff.wait()==0
if __name__=='__main__':encode(sys.argv[1])
