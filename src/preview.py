"""Clean cuts of the emulator output. Only the captured WAV supplies sound."""
from capture import *
def cut(first,last,name):
    video=view('final')
    duration=(last-first)*655171/39375000
    args=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','pal8','-video_size','256x240',
          '-framerate','39375000/655171','-i','-','-ss',str(first*655171/39375000),'-i',str(root/'final.wav'),
          '-t',str(duration),'-vf','scale=1024:960:flags=neighbor,format=yuv420p',
          '-c:v','libx264','-preset','veryfast','-crf','14','-af',f'highpass=f=38,lowpass=f=9850,volume=6dB,alimiter=limit=0.96:latency=1,afade=t=out:st={duration-.22}:d=0.21',
          '-c:a','aac','-b:a','192k','-movflags','+faststart',name]
    lut=np.zeros((256,4),"u1");lut[:64,:3]=pal[:,::-1];lut[:,3]=255
    with subprocess.Popen(args,stdin=subprocess.PIPE) as ff:
        for frame in video[first:last]:ff.stdin.write(frame.tobytes()+lut.tobytes())
        ff.stdin.close()
        assert ff.wait()==0
if __name__=='__main__':
    from script import F,seconds,FPS,LEAD
    cut(3519,3519+round((seconds+LEAD+.30)*FPS),'Do-the-Mario.mp4')
    encode('final')

