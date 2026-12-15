for script in ['gl7.py','geometry7.py','setup7.py','tourLight.py','test7.py','tour.py','tourEnc.py']:
 exec(compile(open(script,encoding='utf-8-sig').read(),script,'exec'))
setup(1920,1080,2.,4)
cuts={0}
movie=Movie('SUAT_v10_Campus_Tour.mp4',W,H,fps)
start=time.time()
def sample(i,t):
 p,q,l=traj8(i,t);return campus(*p),campus(*q),l
def image_at(i,j,k):
 return render(*sample(i,(j+.5)/(shots[i][0]*fps)),(k+.5)/fps)
for i,(sec,p,q,l) in enumerate(shots):
 n=sec*fps
 for j in range(0 if i==0 else overlap,n):
  k=movie.index
  im=image_at(i,j,k)
  if i<len(shots)-1 and j>=n-overlap:
   u=j-(n-overlap)
   other=image_at(i+1,u,k)
   f=(u+.5)/overlap
   a=round(255*f*f*(3.-2.*f))
   im=((im.astype(np.uint16)*(255-a)+other.astype(np.uint16)*a+127)//255).astype(np.uint8)
  movie.add(im)
  if movie.index%300==0 or j+1==n:print('track',i+1,'frames',movie.index,'seconds',round(time.time()-start,2),'MB',round(movie.f.tell()*1.e-6,1),flush=True)
assert movie.index==6840
movie.close()
