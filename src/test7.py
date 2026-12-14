import struct
def still(name,img):
 h,w=img.shape[:2]
 with open(name+'.bmp','wb') as f:
  f.write(struct.pack('<2sIHHIIiiHHIIiiII',b'BM',54+w*h*4,0,0,54,40,w,-h,1,32,0,w*h*4,2835,2835,0,0))
  f.write(img[:,:,[2,1,0,3]].tobytes())
def flight(shot,t):
 p,q,l=shot
 def path(arr):
  pts=np.array([campus(*a) for a in arr])
  while len(pts)>1:pts=pts[:-1]*(1.-t)+pts[1:]*t
  return pts[0]
 return path(p),path(q),l

