"""Timeline of the supplied file. Times are seconds after its first decoded sample."""
from pathlib import Path
import numpy as np, subprocess, math,bisect
FPS=39375000/655171
LEAD=.55
import os
DATA=Path(__file__).resolve().parents[1]/'data'
source=Path(os.environ['LOCAL_VIDEO'])
rom=Path(os.environ['LOCAL_ROM'])
def decode(rate,filter='anull'):
    return np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',str(source),'-vn','-map','0:a:0','-ac','1','-af',filter,'-ar',str(rate),'-f','f32le','-']),'<f4')
voice=decode(12000,'highpass=f=170,lowpass=f=4500')
seconds=len(voice)/12000
if not 45.0 <= seconds <= 45.3:
    raise SystemExit("Expected the 45.14 second closing credits edit.")
drop=12432
F=15437-drop
def frame(t):return round((t+LEAD)*FPS)
cards=[r.split('|') for r in (DATA/'credits.txt').read_text().splitlines()]
rate=30000/1001
starts=[0,66,126]+list(range(186,1173,34))+[1214,1255,1305]
shots=[(i/rate,j) for j,i in enumerate(starts)]
def at(k):
    t=k/FPS-LEAD
    return t,bisect.bisect_right(starts,max(0,t*rate+1e-7))-1
