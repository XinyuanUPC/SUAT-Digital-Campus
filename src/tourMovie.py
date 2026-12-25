for script in ['gl7.py','geometry7.py','setup7.py','tourLight.py','test7.py','tour.py','tourEnc.py']:
 exec(compile(open(script,encoding='utf-8-sig').read(),script,'exec'))
setup(1920,1080,2.,4)
cuts=set(shot_starts)
movie=Movie('SUAT_v10_Campus_Tour.mp4',W,H,fps)
start=time.time()
for k in range(frames):
 i,progress,t=timeline(k)
 eye,aim,lens=traj8(i,progress)
 movie.add(render(campus(*eye),campus(*aim),lens,t))
 if movie.index%300==0 or k in cuts:
  print('track',i+1,'frames',movie.index,'seconds',round(time.time()-start,2),flush=True)
assert movie.index==frames
movie.close()
