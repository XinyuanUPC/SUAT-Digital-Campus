from tour import *
import math
from statistics import mean
def direction(i,t):
 p,q,l=traj8(i,t)
 v=[(b-a)*s for a,b,s in zip(p,q,[1.34*2**.5,1.34*2**.5,1])]
 return [x/math.hypot(*v) for x in v]
for i,(start,end) in enumerate(zip(shot_starts,shot_starts[1:]+(frames,))):
 a=[direction(i,timeline(k)[1]) for k in range(start,end)]
 speed=[math.degrees(math.acos(min(1,sum(p*q for p,q in zip(x,y)))))*fps for x,y in zip(a,a[1:])]
 print(i+1,'mean and peak angular rate, degrees/sec',round(mean(speed),2),round(max(speed),2))
 print('peak rate change per frame',max(abs(u-v) for u,v in zip(speed,speed[1:])))
