from script import *
from PIL import Image
if __name__=="__main__":v=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',str(source),'-an','-vf','fps=30000/1001,scale=320:240','-frames:v','1214','-pix_fmt','rgb24','-f','rawvideo','-']),'u1').reshape(-1,240,320,3)
cuts=[0,66,126]+list(range(186,1173,34))+[1214]
# x, top, bottom in the supplied picture
boxes=[(230,32,224)]*3+[(157,62,207),(60,70,173),(60,70,173),(270,78,174),(270,78,179),(53,23,54),(53,23,54),(161,53,211),(161,53,211),(242,111,171),(242,111,171),(75,86,220),(75,86,224),(260,85,232),(257,91,236),(257,84,245),(210,25,77),(210,25,77),(57,71,234),(57,71,224),(293,94,120),(265,83,199),(265,82,199),(68,50,199),(68,50,199),(163,57,205),(163,54,206),(164,61,205),(242,28,181),(161,45,228)]
# Wrist positions in hundredths of body height relative to center/top.
# Codes describe the screen-left and screen-right hands independently.
hands={'d':(16,55),'h':(12,39),'c':(-3,30),'m':(0,19),'e':(12,13),'s':(40,35),'u':(24,8),'v':(38,10),'w':(44,23),'b':(17,26),'f':(7,43),'a':(46,30),'p':(46,17)}
keys="""0 hh 18 hh 28 fh 36 hf 45 hh 55 fh 62 hh 74 hf 81 hh 94 hc 101 hh 112 fh 125 hh
132 cm 138 cc 145 dh 151 mh 156 mh 161 ch 166 dh 171 dh 178 hc 184 ch 189 fh 198 hc 206 hh 215 ch
220 he 225 bh 229 hb 234 ss 239 sw 243 ss 247 hb 251 eu 257 eu 262 eb 267 dd 273 hc 280 hc 286 hd
288 hh 296 ch 300 md 305 hd 312 dc 318 dc 325 dh 331 hh 336 hd 341 bb 345 de 350 de 355 db
356 dh 364 dd 372 dh 380 hh 388 dh 397 ch 404 hh 409 cb 415 dh 423 hd 428 hd 434 ch 440 md 446 dd 452 dc 459 hc 465 hd 473 ch 479 hh 486 dh
492 hd 498 dd 504 hb 510 he 517 dc 524 hc 531 dd 538 ch 543 md 551 hh 558 dc 566 dc 573 dh 580 ch 586 hd 593 dc 600 dh 607 ch 614 hd 621 dh
628 dc 636 dc 642 dh 648 ch 656 hh 662 bh 666 hb 671 de 677 dh 682 bd 687 md 693 hd 698 db 703 dh 708 sd 713 md 717 ch 721 hd 726 dc
730 dc 737 dh 742 hh 747 hd 753 md 758 ch 763 hd 770 dc 776 dh 781 hh 786 hd 792 md 798 md 805 ch 811 dh 819 dc 826 hd 833 dh 839 ch 845 hd 852 dc 859 dh 867 hd 875 ch 881 dh 889 dc 896 hh
900 dh 907 dc 913 hd 919 db 926 dc 933 hh 939 ch 946 md 951 ch 957 dh 964 dc 970 dh 976 bh 983 md 989 md 994 hd 999 db 1005 dc 1012 dc 1018 hh 1025 ch 1031 md 1036 hd 1043 dc 1051 dh 1058 ch 1064 hh
1070 eu 1075 uu 1081 ee 1087 ee 1093 ee 1101 ee 1106 ee 1111 hh 1117 dh 1124 dh 1130 hh 1137 ch 1141 hh 1146 bv 1151 vv 1156 uv 1162 uw 1168 ws 1172 pw 1179 pw 1186 ww 1193 ss 1200 sa 1214 sa""".split()
if __name__=='__main__':
    if len(v)!=1214: raise SystemExit("Video ends before the last pose")
    poses=[]
    for j,(cx,top,bot) in enumerate(boxes):
        h=bot-top
        for i in range(cuts[j],cuts[j+1]):
            r,g,b=v[max(i,17)].astype('i2').transpose(2,0,1)
            red=(r>g*1.5+14)&(g<72)&(b<86)&(r>39)
            def points(x,y,w,d):
                l=max(0,int(x-w));u=max(0,int(y))
                yy,xx=np.where(red[u:int(y+d),l:int(x+w)])
                return xx+l,yy+u
            xx,yy=points(cx,top+h*.37,h*.14,h*.4)
            hip=np.clip(np.median(xx),cx-.045*h,cx+.045*h) if xx.size else cx
            xx,yy=points(cx,top-.07*h,.16*h,h*.20)
            head=np.clip(np.median(xx),cx-.125*h,cx+.125*h) if xx.size>3 else cx
            cap=np.clip(np.percentile(yy,10)-.025*h,top-.05*h,top+.055*h) if yy.size>3 else top
            pose=[head,cap,hip]
            for sign in [-1,1]:
                xx,yy=points(hip+sign*h*.115,top+.7*h,h*.109,h*.29)
                foot=hip+sign*h*.09
                floor=bot
                if len(xx)>6 and j not in [8,9,23]:
                    y=np.percentile(yy,95)
                    foot=np.median(xx[yy>=y-.055*h])
                    floor=np.clip(y+h*.075,bot-.18*h,bot+.06*h)
                pose.extend([foot,floor])
            poses.append(pose)
        a=np.array(poses[cuts[j]:])
        for k in range(len(a)):poses[cuts[j]+k]=np.median(a[max(0,k-2):k+3],0)
    np.savetxt('track.txt',poses,fmt='%.2f')
