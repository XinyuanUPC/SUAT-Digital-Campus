# V10 campus tour | continuous Bezier tracks in plan coordinates
shots=[
[26,[(775,-213,6),(776,-205,13),(779,-164,86),(769,-114,108),(746,-75,97)],[(792,-180,7),(802,-149,16),(833,-92,23),(872,-53,15),(904,-35,10)],31],
[30,[(794,-86,62),(759,-80,39),(695,-69,16),(632,-63,26),(584,-60,48)],[(665,-63,9),(636,-58,9),(595,-49,12),(525,-39,8),(425,-49,25)],33],
[60,[(404,-155,123),(429,-155,110),(467,-142,79),(501,-113,56),(547,-46,58),(587,20,69),(626,39,73),(647,18,76),(673,-43,113),(698,-129,231),(712,-329,454),(722,-651,910),(722,-668,935)],[(509,-73,4),(543,-82,1),(562,-66,2),(598,-43,7),(636,10,14),(662,38,10),(694,53,10),(758,42,8),(805,7,12),(795,-12,11),(735,-46,5),(737,-51,6),(737,-51,6)],29]]
fps=60
frames=30*fps
shot_starts=(0,257,561)

def timeline(k):
 # Sample at the centre of each output frame. The lake starts at its first
 # camera position without a return to the apartments or a crossfade.
 if not 0 <= k < frames:
  raise IndexError(k)
 u=(k+.5)*77/frames
 if k<shot_starts[1]:
  i,t=0,4+u
 elif k<shot_starts[2]:
  i,t=1,25+(k-shot_starts[1]+.5)*12/(shot_starts[2]-shot_starts[1])
 else:
  i,t=2,37+u
 local=t-(0,25,54)[i]
 return i,local/shots[i][0],t

def traj8(i,t):
 sec,p,q,l=shots[i]
 import math
 if i==2:
  t=t-.017*math.sin(t*math.tau)
 else:t=t-.052*math.sin(t*math.tau)
 def bez(path):
  while len(path)>1:path=[[a*(1-t)+b*t for a,b in zip(u,v)] for u,v in zip(path,path[1:])]
  return path[0]
 return bez(p),bez(q),l
