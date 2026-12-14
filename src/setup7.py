def reg(name,ret,*args):globals()[name]=gl(name,ret,*args)
for line in """CreateShader u u
ShaderSource - uipp
CompileShader - u
GetShaderiv - uup
GetShaderInfoLog - uipp
CreateProgram u
AttachShader - uu
LinkProgram - u
GetProgramiv - uup
GetProgramInfoLog - uipp
UseProgram - u
GenBuffers - ip
BindBuffer - uu
BufferData - ulpu
VertexAttribPointer - uiuiip
EnableVertexAttribArray - u
GenVertexArrays - ip
BindVertexArray - u
GenFramebuffers - ip
BindFramebuffer - uu
FramebufferTexture2D - uuuui
CheckFramebufferStatus u u
GenTextures - ip
BindTexture - uu
ActiveTexture - u
TexImage2D - uiiiii uup
TexImage2DMultisample - uiu iii
TexParameteri - uui
DrawBuffer - u
ReadBuffer - u
BlitFramebuffer - iiiiiiiiuu
Clear - u
ClearColor - ffff
Enable - u
Disable - u
Viewport - iiii
DrawArrays - uii
MultiDrawArrays - uppi
GetUniformLocation i us
UniformMatrix4fv - iiip
Uniform3f - ifff
Uniform1i - ii
ReadPixels - iiiiuup
GetError u
Finish -
""".strip().splitlines():
 types={'u':U,'p':ptr,'i':I,'f':F,'s':S,'l':c.c_size_t,'-':None}
 name,args=line.split(' ',1);reg(name,*[types[a] for a in args.replace(' ','')])
def one(fun):
 x=U();fun(1,ref(x));return x.value
def program(v,f):
 p=CreateProgram()
 for k,src in [(35633,v),(35632,f)]:
  sh=CreateShader(k);txt=S(('#version 430 core\n'+src).encode())
  ShaderSource(sh,1,ref(txt),None);CompileShader(sh)
  ok=I();GetShaderiv(sh,35713,ref(ok))
  if not ok.value:
   buf=c.create_string_buffer(5000);GetShaderInfoLog(sh,5000,None,buf);raise RuntimeError(buf.value)
  AttachShader(p,sh)
 LinkProgram(p);ok=I();GetProgramiv(p,35714,ref(ok))
 if not ok.value:
  buf=c.create_string_buffer(5000);GetProgramInfoLog(p,5000,None,buf);raise RuntimeError(buf.value)
 return p
def uniform(p,n,m):UniformMatrix4fv(GetUniformLocation(p,n.encode()),1,1,np.ascontiguousarray(m,dtype='f').ctypes.data)
def vector(p,n,a):Uniform3f(GetUniformLocation(p,n.encode()),*a)
def tex(p,name,t,slot):
 ActiveTexture(33984+slot);BindTexture(3553,t);Uniform1i(GetUniformLocation(p,name.encode()),slot)
FB=36160;CA=36064;DA=36096;DEP=256;COL=16384
def surface(w,h,samples=1,shadow=False):
 f=one(GenFramebuffers);BindFramebuffer(FB,f)
 target=37120 if samples>1 else 3553
 ts=[]
 for depth in [False,True]:
  if shadow and not depth:
   ts.append(0);DrawBuffer(0);ReadBuffer(0);continue
  t=one(GenTextures);BindTexture(target,t)
  typ=0x8CAC if depth else 32856
  if samples>1:TexImage2DMultisample(target,samples,typ,w,h,1)
  else:
   TexImage2D(target,0,typ,w,h,0,6402 if depth else 6408,5126 if depth else 5121,None)
   for k in [10240,10241]:TexParameteri(3553,k,9728 if depth and not shadow else 9729)
   for k in [10242,10243]:TexParameteri(3553,k,33071)
   if shadow:TexParameteri(3553,34892,34894);TexParameteri(3553,34893,515)
  FramebufferTexture2D(FB,DA if depth else CA,target,t,0);ts.append(t)
 assert CheckFramebufferStatus(FB)==36053,(w,h,CheckFramebufferStatus(FB),GetError())
 return f,*ts
def unit(v):return v/np.linalg.norm(v)
def look(eye,focus):
 d=unit(focus-eye);r=unit(np.cross(d,[0.,0.,1.]));u=np.cross(r,d)
 out=np.eye(4);out[:3,:3]=np.array([r,u,-d]);out[:3,3]=-out[:3,:3]@eye
 return out
def perspective(lens,aspect):
 n=.68;f=5000;z=lens/18.
 return np.array([[z,0,0,0],[0,z*aspect,0,0],[0,0,(f+n)/(n-f),2*n*f/(n-f)],[0,0,-1,0]])
BindVertexArray(one(GenVertexArrays));BindBuffer(34962,one(GenBuffers))
BufferData(34962,V.nbytes,V.ctypes.data,35044)
for i,(n,kind,norm,offset) in enumerate([(3,5126,0,0),(3,5120,1,12),(4,5121,0,16)]):
 EnableVertexAttribArray(i);VertexAttribPointer(i,n,kind,norm,20,ptr(offset))
del V
centers=bb.mean(axis=1);radii=(bb[:,1]-bb[:,0])*.5
def draw(mat):
 planes=np.concatenate([mat[3:4]+mat[:3],mat[3:4]-mat[:3]])
 mask=np.all(centers@planes[:,:3].T+radii@np.abs(planes[:,:3].T)+planes[:,3]>-.2,axis=1)
 st=starts[mask];ct=counts[mask];MultiDrawArrays(4,st.ctypes.data,ct.ctypes.data,len(ct))

