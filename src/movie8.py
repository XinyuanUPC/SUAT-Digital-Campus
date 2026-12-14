for script in ['gl7.py','geometry7.py','setup7.py','light8.py','test7.py','flight8.py','finalEnc.py']:
 exec(compile(open(script,encoding='utf-8-sig').read(),script,'exec'))
setup(1920,1080,2.,4)
cuts=set(np.cumsum([0]+[p[0]*30 for p in shots]))
movie=Movie('SUAT_v08_Flight.mp4',W,H,30)
start=time.time()
def sample(i,t):
 p,q,l=traj8(i,t);return campus(*p),campus(*q),l
for i,(sec,p,q,l) in enumerate(shots):
 n=sec*30
 for j in range(n):
  im=render(*sample(i,(j+.5)/n))
  movie.add(im)
 print('shot',i+1,'frames',movie.index,'seconds',round(time.time()-start,2),'MB',round(movie.f.tell()*1.e-6,1),flush=True)
movie.close()

