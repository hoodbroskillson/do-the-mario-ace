from stage import *
from capture import *
video=view('final')
schedule=np.loadtxt('schedule.txt',dtype=int)
count=0
for t,j in shots[:32]:
    k=0 if j==0 else math.ceil((t+LEAD)*FPS)
    n,o=picture(k)
    for s in cards[j]:
        glyphs=bytes(punct[c] if c in punct else int(c,36) for c in s.upper())
        assert any(glyphs in row.tobytes() for row in n[:30]),(j,s)
        count+=1
sheet('final',[3519+frame((starts[j]+16)/rate) for j in range(32)],4,out='Credits.png')
order=np.loadtxt('reel-frames.txt',dtype=int)
duration=round((seconds+.17+LEAD)*FPS)-frame(0)
assert np.array_equal(order[-duration:],np.arange(3519+frame(0),3519+frame(0)+duration))
print(count,'credit lines found. Consecutive frames at 1x:',duration)
