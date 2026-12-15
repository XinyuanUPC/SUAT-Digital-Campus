vs="""layout(location=0)in vec3 pos;layout(location=1)in vec3 norm;layout(location=2)in vec4 col;
out vec3 P,N;flat out vec4 C;uniform mat4 mvp;
void main(){P=pos;N=norm;C=col;gl_Position=mvp*vec4(pos,1);}
"""
sh=program(vs,"void main(){}")
scene=program(vs,"""in vec3 P,N;flat in vec4 C;out vec4 frag;
uniform mat4 sunVP,mvp;uniform vec3 toSun,eye;uniform sampler2DShadow shadowMap;uniform sampler2D reflected;uniform int mirror;uniform vec3 clock_s;
float hash(vec2 v){vec3 p=fract(vec3(v.xyx)*.1031);p+=dot(p,p.yzx+33.33);return fract((p.x+p.y)*p.z);}
float noise(vec2 v){vec2 i=floor(v),s=fract(v);s=s*s*(3.-2.*s);return mix(mix(hash(i),hash(i+vec2(1,0)),s.x),mix(hash(i+vec2(0,1)),hash(i+vec2(1)),s.x),s.y);}
float sunlight(vec3 n){
 vec3 s=(sunVP*vec4(P+n*.105+toSun*.065,1)).xyz*.5+.5;
 if(any(greaterThan(abs(s.xy-.5),vec2(.499))))return 1.;
 float l=0.;float r=.90/8192.;
 for(int i=-1;i<=1;i++)for(int j=-1;j<=1;j++)l+=texture(shadowMap,s+vec3(vec2(i,j)*r,0));
 return l/9.;
}
vec3 tone(vec3 z){z=z*.86;return sqrt(clamp((z*(1.75*z+.34))/(z*(1.82*z+.76)+.162),0.,1.));}
void main(){
 int mat=int(C.w+.5);
 if(mirror==1&&(P.z<.18||mat==1))discard;
 vec3 n=normalize(N);vec3 v=normalize(eye-P);
 if(dot(n,v)<0.&&mat!=4)n=-n;
 float sun=sunlight(n),nl=max(0.,dot(n,toSun));
 vec3 al=C.rgb/255.;al*=al;
 if(mat==4){al*=vec3(.76,.86,.81)*(.69+.36*noise(P.xy*3.71+P.z)+.23*noise(P.xz*11.)+.15*noise(P.yz*1.94));nl=mix(.44,nl,.68);}
 if(mat==5)al*=vec3(.84,.94,.88)*(.76+.25*noise(P.xy*.11)+.16*noise(P.xy*.77)+.12*noise(P.xy*3.1));
 if(mat==7)al*=.93+.11*noise(P.xy*1.3);
 vec3 sky=vec3(.193,.257,.341)*(.75+.25*n.z);
 vec3 direct=vec3(1.56,1.32,1.06)*nl*sun;
 vec3 color=al*(sky+direct+.044);
 if(mat==3||mat==6){
  vec3 rr=reflect(-v,n);
  float fres=pow(1.-abs(dot(v,n)),3.);
  color=al*(.55+direct*.23)+vec3(.53,.76,.97)*(.034+.22*fres)*smoothstep(-.13,.25,rr.z);
  color+=vec3(1.,.87,.71)*pow(max(0.,dot(rr,toSun)),96.)*.49*sun;
 }
 vec3 z=tone(color);
 if(mirror==0&&(mat==1||mat==2)){
  vec2 p=P.xy*vec2(.66,1.5);
  float dy=noise(p*2.+clock_s.x*vec2(.16,.23))+.5*noise(p*3.77-clock_s.x*vec2(.4,.18))+.32*noise(p*7.+clock_s.x*vec2(-.21,.27))-.91;
  vec4 pos=mvp*vec4(P,1);vec2 uv=pos.xy/pos.w*.5+.5;
  vec3 re=texture(reflected,uv+vec2(dy*.002,dy*.006)).rgb;
  float f=pow(1.-clamp(v.z,0.,1.),2.);
  if(mat==1)z=mix(vec3(.124,.426,.466)*(.69+.31*sun)+dy*.037,re,.22+f*.68);
  else z=z*(1.+dy*.094);
 }
 float dist=length(eye-P);float air=1.-exp(-.00018*max(dist-45.,0.));
 z=mix(z,vec3(.872,.91,.938),air);
 frag=vec4(z,1.);
}""")
post=program("""out vec2 uv;void main(){
uv=vec2((gl_VertexID<<1)&2,gl_VertexID&2);gl_Position=vec4(uv*2.-1.,0,1);}""","""in vec2 uv;out vec4 color;uniform sampler2D beauty,depth;uniform vec3 info;
float surf(vec2 q){return .68/max(texture(depth,q).r,.00001);}
void main(){
 vec2 q=vec2(uv.x,1.-uv.y);
 vec2 px=1./vec2(textureSize(beauty,0)); vec3 c=vec3(0.);
 for(int i=0;i<2;i++)for(int j=0;j<2;j++)c+=texture(beauty,q+(vec2(i,j)-.5)*.83*px).rgb*.25;
 float d=surf(q); float ao=0.;
 if(d<1800.){
 vec2 a=vec2(1,0);
 for(int k=0;k<8;k++){
  float r=1.7+min(36.,info.x*2.3/d)*(.22+.78*float(k%3)/2.);
  vec2 off=a*px*r;
  vec2 di=d-vec2(surf(q+off),surf(q-off));
  vec2 t=di/max(r*d/info.x,.01);
  vec2 fac=clamp(t,vec2(-1),vec2(1))*(1.-smoothstep(2.,14.,abs(di)));
  ao+=max(0.,fac.x+fac.y-.14);
  a=mat2(.36236,.93204,-.93204,.36236)*a;
 }}
 if(d>4000.) c=mix(vec3(.87,.912,.947),vec3(.376,.594,.799),smoothstep(-.11,.36,info.y+info.z*(.5-uv.y)));
 color=vec4((c*1.044-.026)*clamp(1.-ao*.057,.70,1.),1);
}""")
sunvec=unit(np.array([-.76,-.60,.93]))
light=np.diag([1/1060,1/762,-1/2200,1.])@look(sunvec*1040,np.zeros(3))
shadow=surface(8192,8192,shadow=True)
UseProgram(sh);uniform(sh,'mvp',light);Enable(2929);Viewport(0,0,8192,8192);Clear(DEP);draw(light)
print('shadow',GetError(),flush=True)
gl('ClipControl',None,U,U)(36001,37727)
gl('ClearDepth',None,c.c_double)(0.)
gl('DepthFunc',None,U)(516)
def setup(width,height,factor=1.5,aa=4):
 global W,H,X,Y,full,resolved,final,reflection
 W=width;H=height;X=int(W*factor);Y=int(H*factor)
 full=surface(X,Y,aa);resolved=surface(X,Y);final=surface(W,H);reflection=surface(W,H)
def render(eye,focus,lens,sec=0):
 proj=perspective(lens,W/H);proj[2]=[0,0,0,.68];M=proj@look(eye,focus)
 UseProgram(scene);vector(scene,'clock_s',[sec,0.,0.]);uniform(scene,'sunVP',light);vector(scene,'toSun',sunvec);tex(scene,'shadowMap',shadow[2],0)
 Enable(2929);ClearColor(.835,.89,.917,1.)
 for mir in (1,0):
  target=reflection if mir else full
  mat=M@np.diag([1,1,-1,1]) if mir else M
  if mir:mat[:,3]+=.30*M[:,2]
  BindFramebuffer(FB,target[0]);Viewport(0,0,W if mir else X,H if mir else Y)
  Clear(DEP|COL);uniform(scene,'mvp',mat);vector(scene,'eye',eye if not mir else [eye[0],eye[1],.30-eye[2]])
  Uniform1i(GetUniformLocation(scene,b'mirror'),mir);tex(scene,'reflected',0 if mir else reflection[1],1)
  draw(mat)
 BindFramebuffer(36009,resolved[0]);BlitFramebuffer(0,0,X,Y,0,0,X,Y,COL|DEP,9728)
 BindFramebuffer(FB,final[0]);Viewport(0,0,W,H);Disable(2929);UseProgram(post)
 tex(post,'beauty',resolved[1],1);tex(post,'depth',resolved[2],2);vector(post,'info',[X*lens/36.,float(unit(focus-eye)[2]),36./lens*H/W])
 DrawArrays(4,0,3);img=np.empty((H,W,4),np.uint8);ReadPixels(0,0,W,H,6408,5121,img.ctypes.data)
 err=GetError()
 if err:raise RuntimeError(err)
 return img
