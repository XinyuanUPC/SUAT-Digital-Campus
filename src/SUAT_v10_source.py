import bpy as b, os
from math import *
from mathutils import Vector
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene
s.unit_settings.system='METRIC'
s.render.engine='CYCLES'
s.cycles.samples=4
s.cycles.max_bounces=2
s.cycles.use_denoising=True
s.render.resolution_percentage=100
s.render.resolution_x=1680
s.render.resolution_y=1120
s.world=b.data.worlds.new('Sky')
s.world.color=(.49,.64,.86)
bg=next(o for o in s.world.node_tree.nodes if o.type=='BACKGROUND')
bg.inputs[0].default_value=(.53,.66,.83,1)
bg.inputs[1].default_value=.73
s.cycles.max_bounces=3
s.view_settings.exposure=-.04
s.view_settings.view_transform='AgX'
s.view_settings.look='AgX - Medium High Contrast'
def group(n):
 global c
 c=b.data.collections.new(n)
 s.collection.children.link(c)
import random
random.seed(52)
def surf(name,col,rough=.6,metal=0,grain=0,glass=False):
 m=b.data.materials.new(name);m.use_nodes=True
 col=tuple((i/255)**2.2 for i in bytes.fromhex(col))
 m.diffuse_color=(*col,1);m.roughness=rough;m.metallic=metal
 nt=m.node_tree
 bs=next(x for x in nt.nodes if x.type=='BSDF_PRINCIPLED')
 bs.inputs['Base Color'].default_value=(*col,1)
 bs.inputs['Metallic'].default_value=metal
 bs.inputs['Roughness'].default_value=rough
 if glass:
  bs.inputs['Coat Weight'].default_value=.34
  bs.inputs['Coat Roughness'].default_value=.085
  bs.inputs['IOR'].default_value=1.49
 if grain:
  def node(typ,x,y):
   o=nt.nodes.new('ShaderNode'+typ);o.location=(bs.location.x+x,bs.location.y+y);return o
  tex=node('TexCoord',-850,0);n=node('TexNoise',-615,0);n.inputs['Scale'].default_value=grain;n.inputs['Detail'].default_value=2.0
  nt.links.new(tex.outputs['Object'],n.inputs['Vector'])
  cr=node('ValToRGB',-310,0)
  for el,j in zip(cr.color_ramp.elements,(.49,1.36) if m.name.startswith('场地') else (.82,1.16)):el.color=(*(v*j for v in col),1)
  nt.links.new(n.outputs['Fac'],cr.inputs[0]);nt.links.new(cr.outputs[0],bs.inputs['Base Color'])
  if grain>1:
   bp=node('Bump',-290,-320);bp.inputs['Strength'].default_value=.19;bp.inputs['Distance'].default_value=.016
   nt.links.new(n.outputs[0],bp.inputs['Height']);nt.links.new(bp.outputs[0],bs.inputs['Normal'])
 return m
W=surf('建筑 / 瓷白檐口','EDF0EF',.34,.18)
A=surf('建筑 / 银白铝板','CCD3D8',.36,.42,4)
D=surf('金属 / 深灰窗框','334047',.37,.47)
M=surf('玻璃 / 蓝灰幕墙','223B4B',.18,.26,glass=True)
glass=[surf('玻璃 / '+n,c,.15,.25,glass=True) for n,c in [('深海','1B3242'),('天青','385363'),('浅帘','77868C'),('石青','314B59'),('冷灰','526575')]]
con=surf('建筑 / 清水混凝土','B9B9B4',.77,0,6)
cer=surf('建筑 / 书院暖白板','E7E1D5',.49,.1,3)
fin=surf('金属 / 铝合金百叶','AEBBC1',.29,.59)
roof=surf('屋顶 / 防水面层','A6ACB0',.8,0,2)
pv=surf('屋顶 / 光伏板','243B55',.24,.44,glass=True)
steel=surf('连廊 / 炭灰钢板','495665',.36,.43)
P=surf('场地 / 花岗岩铺地','C7C2B7',.82,0,3)
G=surf('场地 / 草坪','91AE68',.96,0,.082)
F=surf('场地 / 屋顶绿化底色','779963',.9,0,.25)
R=surf('场地 / 沥青','535961',.9,0,6)
T=surf('运动 / 蓝色跑道','2262BA',.8)
L=surf('水体 / 明珠湖','326D70',.19,.18,2.8)
turf=surf('运动 / 草皮','428553',.82,0,.25)
courtmat=surf('运动 / 球场','43889E',.75)
rock=surf('场地 / 山坡','476441',.95,0,.076)
def choose(n,m):
 if n in ['屋面','看台顶棚','天窗肋','西馆檐口']:return W
 if n in ['下沉天窗','天窗','湖畔场馆大堂']:return glass[0]
 if n in ['体育馆','西侧场馆','综合基座','东端综合楼']:return M
 if n in ['桥柱','末端支座','柱帽','看台','支承','沿湖基台','校名景墙']:return con
 if n=='内场':return T
 if n=='顶盖':return pv
 if n in ['桥面','廊柱','看台顶棚桁架','入口柱']:return steel
 if n in ['综合楼竖梃','体育馆肋柱','体育馆水平遮阳']:return fin
 if n=='桥侧构件' and m==A:return glass[4]
 return m
def xy(x,y):return (1.34*(x-640),2.68*(360-y))
def solid(n,p,h,m=W,z=0):
 p=[xy(*v) for v in p];k=len(p)
 if sum(x*v-y*u for (x,y),(u,v) in zip(p,p[1:]+p[:1]))<0:p.reverse()
 X=sum(x for x,y in p)/k;Y=sum(y for x,y in p)/k
 d=b.data.meshes.new(n)
 d.from_pydata([(x-X,y-Y,t) for t in (0,h) for x,y in p],[],[tuple(reversed(range(k))),tuple(range(k,2*k))]+[(i,(i+1)%k,k+(i+1)%k,k+i) for i in range(k)])
 d.update();o=b.data.objects.new(n,d);c.objects.link(o);o.location=(X,Y,z);d.materials.append(choose(n,m))
 return o
def pt(q,u,v):return q[0]+u+v,q[1]+.5*(u-v)
def box(n,q,a,f,h,m=W,z=0):
 return solid(n,[pt(q,u,v) for u,v in [(0,0),(a,0),(a,f),(0,f)]],h,m,z)
routes=[]
def path(n,p,w,m=R,z=.11,h=.09):
 if m==R:routes.append((n,p,w));return
 z+=.00018*len(c.objects)
 for i,((x,y),(u,v)) in enumerate(zip(p,p[1:])):
  dx=u-x;dy=v-y;r=w/2.68/hypot(dx,dy*2);a=-2*dy*r;d=dx*r/2
  solid(n,[(x+a,y+d),(u+a,v+d),(u-a,v-d),(x-a,y-d)],h,m,z+i*.00031)
 for x,y in p[1:-1]:solid(n,[(x+w/2.68*cos(i*pi/10),y+w/5.36*sin(i*pi/10)) for i in range(20)],h,m,z-.006)
def mesh(n,V,Fc,ms,ids):
 d=b.data.meshes.new(n);d.from_pydata(V,[],Fc);d.update()
 for m in ms:d.materials.append(m)
 d.polygons.foreach_set('material_index',ids)
 o=b.data.objects.new(n,d);c.objects.link(o);return o
def batch(n,q):
 V=[];Fc=[];ids=[];ms=[W,M,A,D,P,F,T,R,L,G,fin,cer,roof,pv,steel,con,courtmat,azure,aqua,teak,red,gold,stone,purple,turf2,jade,leaf,cyan,mist,slate,rill,sand,warm,ivy]+glass
 def add(u,v,z,w,d,h,m=W):
  k=len(V)
  for t in [z,z+h]:
   for x,y in [(u,v),(u+w,v),(u+w,v+d),(u,v+d)]:
    V.append((1.34*(x+y),1.34*(y-x),t))
  Fc.extend([tuple(k+i for i in f) for f in [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]])
  if n=='球场与边线' and m==T:m=courtmat
  if n=='书院宿舍' and m==A:m=cer
  if n=='架空层与入口' and m==W:m=con
  if n=='天璇楼' and m==A:m=steel
  if n=='天枢公寓' and m==A:m=W
  if n=='学研高层' and m==A:m=fin
  ids.extend([ms.index(m)]*6)
 def finish():
  o=mesh(n,V,Fc,ms,ids);o.location=(*xy(*q),0);return o
 return add,finish
jade=surf('书院 / 果绿色装饰板','9CBE53',.44,.18)
leaf=surf('书院 / 立面绿植','547928',.84,0,3)
cyan=surf('天枢 / 蓝绿凹廊','079BB2',.5,.17)
mist=surf('天璇 / 反光镀膜','527890',.18,.36,glass=True)
slate=surf('天权 / 水平遮阳板','84939C',.44,.32)
rill=surf('场地 / 浅水滩','427E76',.26,.09,2.5)
sand=surf('场地 / 暖色栈道','B88D6E',.7,0,4)
warm=surf('场地 / 米白石材','DDD9CC',.83,0,3)
ivy=surf('植被 / 垂枝','728F31',.82,0,3)
roofcolor=roof
def building(n,q,w,d,z,N,f,style='lab',roof=True):
 B,end=batch(n,q);H=N*f;top=z+H
 if style=='tall':B(1.32,1.32,z,w-2.64,d-2.64,H,M)
 else:B(.11,.11,z,w-.22,d-.22,H,M)
 gap={'lab':2.1,'dorm':1.85,'tall':1.6,'tower':1.45,'hall':2.6,'merak':1.5}[style]
 for side,length in enumerate((w,d,w,d)):
  def put(x,y,l,r,a,h,m=W):
   if side==0:B(x,y,a,l,r,h,m)
   elif side==1:B(w-y-r,x,a,r,l,h,m)
   elif side==2:B(w-x-l,d-y-r,a,l,r,h,m)
   else:B(y,d-x-l,a,r,l,h,m)
  bays=max(2,round(length/gap));g=length/bays
  # Individual elevations. Facade depth is in local plan units.
  if style=='dorm' and ((side==0 and w>10) or (side==3 and w<10) or (side==1 and w<10) or (side==2 and w<10)):
   depth=.69 if side%2 else .34
   for j in range(bays):
    x=j*g
    if side==0 and abs(x+g*.5-length/2)<2.3:continue
    for i in range(N):
     level=z+i*f
     put(x,-depth,g,.1,level+.16,.18,W)
     put(x,-depth+.045,.07,depth+.04,level+.31,f-.34,A)
     put(x+.12,-.13,.052,.18,level+.32,f-.35,D)
     put(x+.2,-depth-.01,g-.23,.05,level+1.18,.08,fin)
     for k in range(1,7):put(x+.12+k*(g-.12)/7,-depth-.012,.018,.023,level+.3,.89,fin)
     if (j*3+i+side)%7 in (0,1,2):
      put(x+.11,-depth-.083,g-.24,.19,level+.31,.34,W)
      put(x+.13,-depth-.103,g-.29,.21,level+.64,.29,leaf)
      for k in range(3):
       h7=.24+.15*((i+k+j)%4)
       put(x+.2+k*.23,-depth-.12,.067,.071,level+.84-h7,h7,ivy)
     if (j+2*side)%5==1 and ((i//3+j)%2==1 or N==5):
      put(x+.11,-depth-.04,g*.59,.12,level+.32,f-.35,jade)
      for k in range(4):put(x+.12+g*k*.14,-depth-.06,.022,.055,level+.33,f-.38,leaf)
   for v7 in [.05,length-.1]:
    put(v7,-depth,.055,depth+.05,z,H,W)
   put(0,-depth,length,depth+.1,top-.18,.33,W)
   put(0,-.16,length,.19,top+.8,.08,A)
   for k in range(bays+1):put(k*g-.02,-.15,.04,.06,top+.83,.46,fin)
   put(0,-.15,length,.06,top+1.28,.06,fin)
  if style=='lab':
   # Screen the long side elevations with light ceramic panels and inset ribbon windows.
   if side%2:
    for i in range(N):
     ht=z+i*f
     put(.03,-.23,length-.06,.23,ht+.29,1.34,A)
     put(.03,-.23,length-.06,.23,ht+3.39,.86,A)
     for j in range(bays):
      x=g*j
      if j%6 in (0,5):
       put(x,-.245,g-.02,.2,ht+.3,3.85,W if j%6==0 else A)
      else:
       for a7 in [.22,.48,.74]:put(x+g*a7,-.125,.033,.23,ht+1.58,1.83,fin)
       put(x,-.22,g-.034,.16,ht+2.98,.055,fin)
      put(x+.01,-.26,.018,.03,ht+.3,3.92,slate)
   else:
    for j in range(1,bays*4):
     put(j*length/(bays*4),-.32,.056,.32,z+.28,H-.28,fin)
    for i in range(N):put(0,-.34,length,.33,z+i*f+.35,.16,W)
  if n=='临水连楼' and side==0:
   for j in range(round(length/.55)):
    put(j*.55,-.34,.062,.34,z,H,fin)
   put(0,-.36,length,.37,z,.25,A)
  if n=='公共建筑' and length>10:
   for j in range(1,round(length/.84)):
    put(j*.84,-.39,.047,.38,z,H,fin)
   for zz in (z,z+4,top):put(0,-.41,length,.65,zz,.16,W)
  if style=='tall':
   # deep three-level loggias staggered on opposite long elevations
   if side%2:
    g7=length/14
    for k in range(4):
     lift=z+3*f*k
     recess=3 if (k+side//2)%2==0 else 9
     for j in range(14):
      x=j*g7
      if j==recess:
       put(x,1.2,g7,.12,lift,3*f,cyan)
       for xx in [x,x+g7-.12]:put(xx,-.23,.12,1.49,lift,3*f,cyan)
       put(x,-.17,g7,1.44,lift+3*f-.2,.2,cyan)
       for ii in range(3):
        put(x,.02,g7,1.24,lift+ii*f,.18,cyan)
        put(x,.05,g7,.04,lift+ii*f+.2,.92,cyan)
        put(x,.02,g7,.07,lift+ii*f+1.11,.06,W)
        put(x+.38,.9,1.14,.1,lift+ii*f+.21,2.9,M)
      else:
       put(x,.022,g7,1.32,lift,f*3,glass[[2,3,1,2,4][(j+k)%5]])
       put(x,-.21,.12,.29,lift,f*3,W)
       put(x+g7*.62,-.12,.056,.2,lift,f*3,fin)
       for m7 in range(7):put(x+g7*(.68+m7*.045),-.156,.045,.14,lift,f*3,A)
       for ii in range(3):
        put(x,-.26,g7,.33,lift+ii*f,.28,W)
        put(x,-.14,g7,.23,lift+ii*f+.28,.58,A)
        put(x,-.1,g7*.64,.126,lift+ii*f+2.44,.075,fin)
        put(x+.13,-.1,.042,.135,lift+ii*f+.83,3.12,W)
        put(x+.87,-.14,.05,.18,lift+ii*f+.83,3.12,A)
   else:
    put(.01,.01,length-.02,1.31,z,H,M)
    for j in range(bays*2):put(j*g/2,-.36,.084,.32,z,H,A)
    for k in range(N):put(0,-.4,length,.3,z+k*f,.2,W)
   put(0,-.07,length,.21,top,.96,W)
   continue
  for j in range(bays+1):
   width=.12 if j%3 else .25
   if style=='tower':width=.42 if j%4==0 else .16
   if style=='lab' and (j==0 or j==bays):width=min(2.3,length*.21)
   if style=='tall' and side%2==0:width=.82 if j%3 else .46
   if style=='merak':width=.061
   if style=='hall':width=.105
   put(max(0,min(length-width,j*g-width*.5)),-.07,width,.215,z,H,A if j%3 else W)
   if style in ('lab','dorm','hall') and j<bays:put(j*g+g*.5,.062,.045,.06,z,H,D)
  for i in range(N):
   level=z+i*f
   deep=.64 if style=='dorm' and side%2 else .24
   put(0,-deep,length,deep+.16,level,.28,W)
   put(0,-.02,length,.15,level+.28,f*(.27 if style=='lab' else .17),A)
   if style=='dorm' and side%2:
    put(0,-.63,length,.065,level+.28,.73,D)
    put(0,-.65,length,.09,level+1.01,.09,W)
    for j in range(0,bays,2):put(g*j,-.63,.11,.62,level+.28,f-.28)
   if style=='tall' and i%3==0:put(0,-.18,length,.31,level+.24,.23)
   if style=='tower' and side%2:
    for j in range(i%3,bays,4):put(g*j,-.12,.65,.25,level+.1,f-.1,A)
  # Opaque coated panes approximate glazing without geometry behind the facade
  for i in range(N):
   level=z+i*f
   sill=.28+f*(.27 if style=='lab' else .17)
   for j in range(bays):
    pick=random.choices([0,1,2,3,4,5],[15,15,6,18,9,37])[0]
    if style=='merak':pick=random.choice([0,0,3,5])
    if style=='lab' and (j==0 or j==bays-1):continue
    if pick<5:put(j*g+.038,.088,g-.076,.032,level+sill,f-sill-.05,glass[pick])
    if style=='lab' and j%3==1:
     for r in range(3):put(j*g+.08,.012,g-.16,.068,level+f-.29-r*.16,.055,fin)
    if style=='dorm' and side%2:
     for r in range(1,5):put(j*g+r*g/5,-.647,.025,.035,level+.28,.75,fin)
   put(.02,.028,length-.04,.088,level+f-.84,.06,D)
   if style in ['lab','merak','tall','hall']:put(.02,-.16,length-.04,.27,level+sill-.08,.1,fin)
  if style=='lab':
   for x0 in [0,length-min(2.3,length*.21)]:
    for k in range(1,10):put(x0+k*min(2.3,length*.21)/10,-.109,.035,.07,z,H,fin)
  if style=='tower' and side%2==0:
   for k in range(1,bays,3):put(k*g-.11,-.23,.2,.35,z,H,W)
  if n=='学研楼平台' and side==2:
   xx=q[0]*.5+q[1];last=0
   for cx in ([580.5,559.5] if w==52 else [705.5,677,646]):
    stop=xx+w-cx
    put(last,-.09,stop-last-1.28,.21,top,.83,W)
    last=stop+1.28
   put(last,-.09,w-last,.21,top,.83,W)
  else:put(0,-.09,length,.21,top,.83,W)
 B(-.21,-.21,top-.24,w+.42,d+.42,.34)
 B(.16,.16,top+.1,w-.32,d-.32,.1,roofcolor)
 if roof and min(w,d)>6:
  for j in range(2):
   for k in range(4):
    B(.15*w+j*.37*w,.46*d+k*.038*d,top+.23,.33*w,.031*d,.105,pv)
  B(.23*w,.21*d,top+.2,w*.49,d*.24,2.4,A)
  B(.23*w-.1,.21*d-.1,top+2.6,w*.49+.2,d*.24+.2,.2)
  for i in range(4):
   B(w*.29+i*w*.11,d*.63,top+.2,w*.09,d*.15,.87,D)
   B(w*.29+i*w*.11,d*.63,top+1.07,w*.09,d*.15,.12,A)
 o=end();o['示意层数']=N;return o
def arcade(q,w,d,h):
 B,end=batch('架空层与入口',q)
 B(w*.19,d*.14,0,w*.62,d*.72,h-.3,M)
 for x in [1,w-1]:
  for i in range(ceil(d/4)):B(x,1+i*(d-2)/ceil(d/4),0,.5,.5,h)
 B(-.4,-.4,h-.39,w+.8,d+.8,.39)
 B(.18*w,-2.7,3.75,.64*w,3,.32)
 for j in range(7):B(.19*w+.102*w*j,.14*d-.08,.45,.07,.08,3.6,fin)
 end()
def smooth(p):
 return [((1-t)*x+t*u,(1-t)*y+t*v) for (x,y),(u,v) in zip(p,p[1:]+p[:1]) for t in (.17,.83)]
def court(q,w,d):
 B,end=batch('球场与边线',q);B(0,0,.03,w,d,.24,T)
 for x in [.6,w/2,w-.6]:B(x,.6,.27,.065,d-1.2,.04,W)
 for y in [.6,d-.6]:B(.6,y,.27,w-1.2,.065,.04,W)
 for x in [1,w-1]:
  B(x,d/2,0,.095,.095,3.6,W);B(x-.06,d/2-.51,3.1,.12,1,.8)
 for side in [-1,1]:
  xx=1 if side<0 else w-1
  u=xx if side<0 else xx-2.75
  for dy in [-1.25,1.25]:B(u,d/2+dy,.284,2.75,.07,.035,W)
  B(xx-side*2.75,d/2-1.25,.285,.062,2.56,.035,W)
  B(xx-.03,d/2-.56,3.25,.061,1.12,.74,W)
  ring('球篮',pt(q,xx-side*.22,d/2),.12,.03,3.34,red)
  ring('罚球线',pt(q,xx-side*2.75,d/2),.96,.057,.319,W)
  theta=pi if side>0 else 0
  ring('三分线',pt(q,xx-side*.28,d/2),3.13,.055,.324,W,theta-pi*.5,theta+pi*.5)
 ring('中场圆',pt(q,w/2,d/2),.85,.055,.325,W)
 end()
K=1.34*sqrt(2)
def uv(u,v):return (u+v,(u-v)*.5)
def uvp(ps):return [uv(*p) for p in ps]
def deck(n,ps,z,h,m):return solid(n,uvp(ps),h,m,z)
azure=surf('无边泳池 / 釉蓝','4DBDE2',.17,.11,2.45)
aqua=surf('无边泳池 / 溢流边','297FA4',.14,.24)
teak=surf('室外 / 防腐木','AC8466',.65,0,4)
red=surf('运动 / 朱红','D6573E',.54)
gold=surf('路面 / 黄线','DFB747',.59)
stone=surf('路面 / 透水砖','A6A39B',.85,0,4)
purple=surf('标志 / 深紫','573D82',.38,.1)
turf2=surf('运动 / 草皮浅纹','629A43',.92,0,.3)
def lettering6(n,txt,u,v,z,length,mat,flat=False,cn=False):
 global font6
 curve=b.data.curves.new(n,'FONT');curve.body=txt;curve.align_x='CENTER';curve.align_y='CENTER'
 if cn and font6:curve.font=font6
 curve.resolution_u=4;curve.extrude=.006
 obj=b.data.objects.new(n,curve);c.objects.link(obj)
 b.context.view_layer.update()
 m6=b.data.meshes.new_from_object(obj.evaluated_get(b.context.evaluated_depsgraph_get()))
 size=length/obj.dimensions.x
 b.data.objects.remove(obj,do_unlink=True);b.data.curves.remove(curve)
 obj=b.data.objects.new(n,m6);c.objects.link(obj)
 obj.scale=(size,)*3;obj.location=(*xy(*uv(u,v)),z)
 obj.rotation_euler=(0 if flat else pi/2,0,-pi/4)
 m6.materials.append(mat)
 return obj
font6=b.data.fonts.load('C:/Windows/Fonts/msyhbd.ttc') if os.path.isfile('C:/Windows/Fonts/msyhbd.ttc') else None
def ring(n,q,r,w,z,m,start=0,stop=tau):
 vv=[];faces=[]
 for i in range(65):
  a=start+i/64*(stop-start)
  for rr in (r,r+w):vv.append((*xy(*pt(q,rr*cos(a),rr*sin(a))),z))
  if i:faces.append((2*i-2,2*i-1,2*i+1,2*i))
 mesh(n,vv,faces,[m],[0]*64)
group('00  场地 · 湖岸')
edge=[(291,176),(320,142),(366,149),(415,149),(475,153),(503,157),(551,144),(617,169),(640,249),(708,237),(756,234),(818,280),(804,331),(853,350),(918,361),(968,414),(991,470),(969,537),(988,575),(929,658),(449,461),(454,405),(321,370),(310,341),(321,283)]
solid('校园基座',edge,7,G,-7)
def soften7(p,n=2,closed=False):
 for _ in range(n):
  p=([] if closed else [p[0]])+[(x*(1-t)+u*t,y*(1-t)+v*t) for (x,y),(u,v) in zip(p,p[1:]+(p[:1] if closed else [])) for t in (.20,.80)]+([] if closed else [p[-1]])
 return p
def strip7(name,points,width,z,mat,off=0,n=2,closed=False):
 p7=soften7(points,n,closed)
 vs=[];fs=[]
 for j,(x,y) in enumerate(p7):
  a7=p7[j-1] if j or closed else p7[0];b7=p7[(j+1)%len(p7)] if closed else p7[min(j+1,len(p7)-1)]
  t7=atan2(b7[1]-a7[1],b7[0]-a7[0])
  for delta in [off-width*.5,off+width*.5]:
   xx,yy=xy(*uv(x-sin(t7)*delta/K,y+cos(t7)*delta/K))
   vs.extend([(xx,yy,z-.145),(xx,yy,z)])
 for j in range(len(p7) if closed else len(p7)-1):
  a=j*4;d=(a+4)%len(vs)
  fs.extend([(a+1,d+1,d+3,a+3),(a,d,d+1,a+1),(a+2,a+3,d+3,d+2)])
 return mesh(name,vs,fs,[mat],[0]*len(fs))
# Rectification within the sports sector, using the four corners of the pitch
def ref7(x,y):return (546+(478-y)*54/164,-108+(799-x)*34/108)
south7=[(480,-68),(495,-65),(505,-64),(513,-63),(518,-62.3),(530,-61),(548,-62),(563,-61),(577,-66),(591,-67),(598,-65.5),(606,-65.9),(619,-69),(629,-67.6),(636,-62.9),(642,-63),(650,-67),(662,-69),(666,-67),(674,-66.5),(680,-68.8),(687,-67.6),(692,-69.5),(703,-71),(709,-77),(721,-78.2),(734,-79.4),(743,-81.8),(748,-79.5),(757,-78.1),(768,-80),(775,-87),(781,-90),(790,-85)]
north7=[(785,-66),(779,-61),(770,-61),(762,-63),(754,-67),(747,-67.6),(738,-65.2),(732,-66.6),(725,-62.7),(715,-64.6),(708,-65.3),(701,-62.4),(696,-60.8),(689,-60.2),(680,-56.4),(671,-58.3),(664,-55.3),(658,-55.7),(650,-54.1),(642,-54.6),(636,-53.7),(625,-47),(617.5,-32),(618.5,-14),(616,-10),(611,-12),(611,-26),(609,-37),(604,-51),(596,-54),(589,-54.4),(574,-51.8),(551,-50.2),(530,-47.7),(522,-48.6),(515,-51),(506,-52),(493,-49),(477,-43),(465,-24),(460,-30),(465,-58)]



shore7=soften7(north7+south7,2,True)
lake=uvp(shore7)
solid('中央湖',lake,.15,L)
walk7=[(580,-75.4),(592,-75.2),(606,-73.5),(615,-75.2),(622,-78.7),(628,-77.4),(636,-71.5),(640,-71),(646,-73),(651,-79),(663,-79),(669,-79.4),(692,-82.5),(708,-90.5),(736,-94.5),(768,-93.5),(778,-99),(793,-85),(788,-66),(780,-48),(764,-44),(747,-49),(734,-53),(726,-52),(718,-55),(703,-53),(686,-50),(678,-47),(662,-44),(645,-44.4),(634,-37),(627,-29),(625,-11),(617,-6),(606,-8),(605,-25),(601,-35),
(598,-41),(591,-45),(566,-45.5),(550,-44),(530,-39),(520,-38.7),(514,-45.3),(507,-46),(496,-41),(478,-37.5),(466,-21.5),(458,-29),(462.5,-60),(480,-73),(495,-73.5),(509,-71.6),(519,-71),(524,-70.6)]
strip7('滨水主步道',walk7,4.15,.278,P)
strip7('滨水压边',walk7,.24,.285,warm,2.02)
strip7('滨水内侧',walk7,.26,.286,stone,-2.02)
group('00B  山体 · 估算高程')
# in rotated local coordinates, a smooth monotonic ribbon beyond the built edge
V=[];Fc=[]
ridge=[(x+2*y,x-2*y) for x,y in edge[:17]]
ridge.sort()
def front(u):
 return max(v-abs(u-r)*.46 for r,v in ridge)
for i in range(201):
 U=566+7*i
 for k in range(31):
  t=k/30;v=front(U)-135+340*t-110*max(0,1-abs(U-800)/220)*max(0,1-t/.4)
  X=(U+v)*.5;Y=(U-v)*.25
  h=(52+18*sin(U*.022)+3*sin(U*.11+17*t)+11*cos(U*.013+5*t)+6*sin(U*.047+4*t)+4*cos(t*21+U*.035))*max(0,sin((t-.41)*4.8))**1.6
  V.append((*xy(X,Y),h*min(1,i/14,(200-i)/14)-.32))
  a=len(V)-1
  if i and k:Fc.append((a-32,a-1,a,a-31))
hill=mesh('后山 · 示意',V,Fc,[rock],[0]*len(Fc))
for f in hill.data.polygons:f.use_smooth=True
mod=hill.modifiers.new('山体厚度','SOLIDIFY');mod.thickness=5;mod.offset=-1
group('01  路网 · 入口')
import json
import base64,zlib
rd6=json.loads(zlib.decompress(base64.b64decode(
b'eNqkfQmO5LiS7IWiEtyXszz8+1/jm5mTyqqQU9mR84AZNLxIC6XExVfz//3vf//LsX2NXHN8/QlfoY8w/9/rfzmVr5bLLK8/5Wuk'
b'2iuFsX71nBtGxq8Ra83/D9IDQBxftbeaXvGrzDaiD2rz/aGj9jw4tNba5ofzc//qKYX4iuUrjlp9TE33hpb4FVoP+dW+Ug29fD59'
b'zBEjpnc8XnIhj7Pz/Mohp0bZjGUmF9Kmu0PzVwqt9Vf/irOU9un08DXGqBDWr5JKri4m57cUMT8UDM0B36BPjm14UfgD8TlSgjCM'
b'TGGc+ENnx9CE/xot1B8gJr5vFUbPc3Qf+Akif/XeJt5sjnjmnvsB2DDc0Xl8lYpvjtHlK9ur/BwitYhVE3PCe01z+MCCOAyeXwPS'
b'ZNI86yOEP3h+zTB61OCUbEl+BoEVVEaJ9mwNCPkALAx/NFYR/qVGSQOWwzOGOxrIacbG188XXlr/BUb7Ki2FoRXTZh/zgEyMAYyR'
b'43w1HH+xVy4C/GlfEX9ee9WOP6/3JGH6AuDESOzxFFI9zp+lYxFhxAuH56x1FB/0OL9izeOwyy/8uX0k7Q8HlPP9sZWgOUKIN5Rn'
b'SU8A3ligzhmqTq6Zi26IzwDwkiLPGWwjzI/FRxVAwzE5Bk8P4o6md4D3UUajsH+ViDNFQnzaELk7IcQB154AsN0G9i2FdWadvg6q'
b'Abhjx9fAcTN5VM6YS3sA6Hg1uaX0Gl95rlfQcSqn1soLb6A2E9WvhufD7+gyTeNhNs7k1Ht/cdlk7dIb4nHyCF888Cevo5yqD6jZ'
b'7sjClxs6r/zUPpw8uE2w214Zb7LotL4BcnLEfYkRAxvqzxhfEwc9x0IccNHjfPozsa5qrt2keO/46zIGQyGprf4AEr/6xIkAlIr1'
b'19I8YD+j4AatGVv2z8Tp0Vs+gi+Yw3jcJNgvFGN9JvuYn8P0gEcrFa9gUp2wY95FNxh/fAwBFypuNuh5feD8DLH+DofqRcC2B07X'
b'0TOP+AJ6nBFzlnx+BfxC+y0SLjec7cmQSsl//c3vv3AhuTOwQSNuFixZ/MXcWKn+gHSawa0esBEoT7iZ8CZ/eibsaBw4QqrQ7EIp'
b'z+8JLwcbv9j4FGZNPyFBUaw18a/Gdup4seOnZzrNqBzGVRNHx0eZff6EdJqBA6OEkE1eW/jx07kTcENj9ZbRbUKaqZXfAOF+wl/c'
b'9BdPaDmwTcoR/wkn6bzSN8Cpk7Hh6wn+AaaNyfE0j6B84Ks2uxI8dOlG/vhRcUu0qbc/BzZ8b+k3MFAFCkwGLjm8D9iNuh1d9AeY'
b'TiMkDJ50CdsEiDGf0J9gAt5lwUUNFByYIWnnueAPKG1CWwwwnzgeGzWNFA/gTyi4QHquoS2UsCwkD/wHmAA9x4RxhH7CNhB3dPuK'
b'taclbrHU9ARSYbqFvQZgO3Tp3hU6dMbVr8MFKx/LcSwx7qW6xsJ0jk8giYtBT0gQCFs+YT+hUOWCJWvSlKd2hgtuKIfxlQpT1M7r'
b'XzgHZDY8wBzGw16F3jtNnGobPzzNYTzur5pLtvF4Gb9DgWYdcPJTDB0Th0g5gBvKYXi7/lKuEmzB/jlKgZYAxW/wfKwwldOoJ2yi'
b'HIbjtI5NylGEHg6Vc/4CpXDxAIpiqHi0EMcJ/AklfmEzmY4AzRv/WU7ghnIYjzMW25uHI7TZmrLW0ccw/Lsn1B6Ox9fA9p0ndHMD'
b'4S+JgzCJZnQO5vJJOlfxTbG8cRrpbKDDCqcHD7sM5bTFRwhY5bCieTBC5a+4Qg64TxCZH2JESKGpBN3UDq4heGNp9DZ6jf7g13pO'
b'8VMAmHFJmjbedSjRxzRHpDvy7kf979NxQQ2orvjyvObx1p7coN5Y3nDQXvFTjS6zPp8B7mMhhJVeJp8144xpzwD3sRDGljQ0Lwvw'
b'Yf5tKGRQACv+KnybWMYPf8B97N1pfQZwPafAwksZtPFHmLqWoInh3gg416Cexvkw+eBLfUPUDe14SI/O1IHtK+8aboFRYtr+WHcw'
b'7jieGZBiYcRhfsnPIKj7YYNCSu9HKf0A/AiRQo9NDroZYj/gnhHko4RtJCnsqOTDbvej4yT03X4wHAO+23zFQOfJUjAOgwd9FlA7'
b'aVFBMbI/w0dw3IFQXHHyYLnBBqycFEwpzrQSKtSQpp2XHua7jsc7qAB0K0PVe1XaC3PyL8AJgV1OH3OBBtWqXuPAW6odv1SwWWqp'
b'e747dGJ5Q2l+YQ+01qqB4oPB+p4vPEmDOjQfQL35+FND7tz6MHrmsC8+6DoO0CGxdQON1lL939pezrs/shUoQHXIG5hgAGf5GGHQ'
b'h4pTHtdMnjk+zHd9lHdQ8xC67khqQ41+aZxt3CwLAAu3DI6E+RLaE4DrYryhmp/v5js0hyi0eCxZzm9lTcefQlddxtYPYz5Md1yU'
b'74jm6Ls79bAbYCjiQsDXwuU26B9qgLZ/ws6GPgi7CeYT9az1LwdPIFSFAusItyNeHqyKZclj+weI+BZqLbCZ5sDbyn//2/WDp2e5'
b'P/rysd38iYSpOAyqPCl0pFDNMjF+bHTe3vRDzXm5xnwU34PpYOvd+n6Gie0N640GIy1y/J+OKI4u2Tw6GF3xRtozjO998NC1gX3/'
b'AC1yQOqenfSQTlmBgyrVlCraaRm19hMITri5zPqEme2E/RNMnnK0Tbrs9H5d8B9QesT9bOMblk0/gP+A4vlBPHDCHBweJwcGY5FA'
b'tMHQHheIPxpSaCPQUDR6TDvRTyAnP8XJaYDDsCxwnOatLb3oOL4wVksnGcXckvMZ5jA+wyCq9vBTamt/gvG8Eg8uDCpoI6/RIdGQ'
b'2ijueL7JZLYnHiaP3p9gTvbeyX7jyghJo3FsYPUsm/QwvnL3V+2aRLc8Fu0TjGPaEYQmEWPEf2Kk+z8p/ligEVSsFGEHKF6h5TOI'
b'b0q60KZJy3xI8UX3hZ1qWJ6wCaCyv0yf14vC+wVCY+JHx/kQH2ZTze+9SuWuaRmiN8in+X/r+y6iTb4PPNgPzmxfSfb1Xty9MB2j'
b'FFw8ZbwUZ2ds+cJ1C7NIjvXc2vgUAf9Z+I2BAKw2dXF4uAbhjk74SAp+8HCEEveI4I3l/R2x4uimh9anxfwRQsDBHTrj4DiRLrvk'
b'DiuAu05/0v4HFMcBffDFSwUPs7227tjGvVKgeQU+Q7M/wke4WwVH80Hm1+C4MsryvR2HQuPDwoP5MLAR88N8d2il0j4rx8aS5E35'
b'aH5mjGkwl4F3wgHzPB8mCURQkSpOtBh00N1Bz9YP7oiAqzkSFMq/PX/iwsBzcyRuxTmfADpv1jZeldqvGdMO6oP9laF6FGibOH4i'
b'DMzkoz4ClIwLjgChdqVzOKiPAP/aZS6o5tNAh7FZXjjMscukWeMQk7GWX1QoVyR8MBcK1lwmKpSb5Rc8AEBFDlB0X/xwsLS6j3oG'
b'kKcqY8PQCU710kfdy6jBXMPlC9M5p7H2gWta+mYoTnD82sA9hf+aTDG88nLe5Ta65qjfg51YYJasLfL+FIbB879O3KP4r7D84zTy'
b'O64KOtJgduFuWsCwllMUcF233QkA71DWCObD+EjDRz0jTIUYB6UYnHBhRR9XloU7WNLJDUxLK2dLUvgQAtYv9H5AUFnoWa/YAzYM'
b'fzT08tToF23xujg+xMCNAQy+OVrsptZ5wILA4I6vlTU6mAkz6XHssnMr82PME3GHPQNg/Q+sWKzNRoOtLOPtBvuAgFUaOu2/yksx'
b'zwPsMwJeThECLts4fNwzAn0v0Jvna35h51gWlYNqHhlnLHPg8KpxoEGN7/k38yeG0ncxmBDrYh5n3zxHHuI1+zYSFzKumU4PE9Si'
b'0D6cfvMauZhP8+++sJMr6vBbji/Lf4C7i+noinKnOyO9L+fPzjx4h1YeLpXUlL89ebhrtzMKEGB5pFRitkzA9W9FftbcYPRCoUj/'
b'1flUYEhFZu1ACVipUifH1ALM9JzT8ul48JzfAWvM0Hw63X2hxR9/zHm+xwdPdG3PLDhmx1rmm/NQhlKgwOJGn/qHlHO1LJfCkAbz'
b'nf+MROUjmBOL/t0oq65xne0lfYSpMB/xbhi2guGVQj2BG8phOMytUhnQoz+grCSmT1FoMI/CF9OhRY1yxF4g/nDqMdhdGM7XWML4'
b'DUrlmSoHQ2fEt9R4Al8o/njHLfkM448/OD2PMKelQf2+UQniWw9mXD6smNN4f/ecYQ7jOx1KTRdfLT3M36H4e+mGbSDXLp5MyM1Q'
b'bHPqo/y4+497c02CHgH7I9N7jRusvwE6P/YDYMep3QJWVKaLoM7+N6D7YwfAifcJrb3SJRboioS+JL0F5kLvdDpPgAbT6zkYVnsy'
b'Kd/BTxhNoTCJMyyIE/QTCi+LvFJUsFhhJ7cT+HW5eOOZqJiXFDtEEcePUTzfvQ++UQ7DvcDAAcVx0dOea9AApJsyVzWlmsxWx0mA'
b'c6Fb/kvJKxPlgIEzJGUN1qE3wzxBn0EOcQUP20xe/8GVc1HoJ1ZOZjcP4vHvOQxnRHQ2y+xMUGxKj79BoeVDq1x/aIBykE7gBuOP'
b'ZwiftxjEld7m2OqvYBJrv0I1fzD0CvMIeOhmkR/GM+uk8nqPdNjwqPkVDLYJawgpjjBH7e5w0Q3mMJ6J4U2rprKoypLmHmAO4xu9'
b'GnpllaqXqdIfw4TJ9GtljQEGZ6UlsXrogjmNxyuDIsFXRoW31xl/AxOa0s2zwQAxncDlyKRXLtXGc5P1YK3Im9DwNVvr8qBg+ZdV'
b'UtaoQESteEjDbOsMf0DpoehQgpie2nIAf0LBHZdwU6sMIHzxojphW4jtHvCy6Bielt+O0pqzKkLwGPzJoD3MW7Gt93JG8WJsHviO'
b'1Hm/2hX81lkI3QoLzFK8Tw9zHI+jsQ2rjhg0iR5BaAj3nnSdxC+sBX2Lzqs40JpKDCuObvEDWniKgvK5Iz0H60n84SzCqKlKDONu'
b'BmWHHVEG3l3PgTnP9OvBdrHXAj1wJOUxR2mi0xJwcLji/GW8M3T5dcYjDLRYTLVPF7m8ZjuhG4w//hB7/BjGiVUe0C346IQTH4KP'
b'Q09j2cB4Uyvd8jicnuieljhCCc2PKP5w2tM9qt6EMc5sp/KnKCxEZV2JpfJCGZav2wU3GHd8ozoEe77a6UCbP/4Khkdo0QtrzBot'
b'8n656BbcdeKs56hsVehHmmKUF62vGPFpfMQm7oM/y3jbML/2GcYL2HI81h5G8YhgYWO36lAX/RGmsnBZf2tk+nkI6YT+COMHmz10'
b'RVtnwIGVGVtl+ERXB2V5cHfwLq4rUEwdG7pvfeGbhx1m9mYPZboVzcZxFH3Ep+kJKmCGjC6a6EJqtjvyLZx9nnwf6MfHvdkFxzK0'
b'E6Z+UkVpukKhiAGSeUrMQh1KHoY9h9WfiNkZYFvm/XE+VY2E+TjFbY3eMB+mN9WeVQqzffUbos12Bg5WFpREUYDdkx5mu0O7Xk7D'
b'0Nry+HA2X22AYcmXVEeOw4PUdKbyTdheL67tdcaVxkx0bNNXkaGm3ccLuvG1sxiwP0zGgZMnDqgXXbsrq+IGeJxeq74LFMGYeQPJ'
b'2XPHtMwEN/ruRdTxbxgasDoTjQxo5IZwGpuwBtqLnko+9ocAJmy4JBkICeYWdlDt+r2F2a1oDkcQ30Fg0vGUsoYLNrFYfFAjC1dp'
b'mTvfj+i/o2779hb8dgPaiYoYM+EbA3V1jCsf1x0L3Rfrj2OZrvUxACyoyrOxBellPujD/Fv03APd4Wh3aIByk19VHA7rtXwwHxsw'
b'Z3xtOvtnjc0HPQP4OQE3VDPwvPD/Pfb9EM8+AEyYiknR+7g+4SGg7s73cgpuoGYTerF3P56ud9Xqi7HyMvfve0MjAy5YZ9qxJa4X'
b'4M6nfZSZ+ZoYdrbIEq4GfI1JjasEJo0lewCyRnTGV+ktm3OlGh9GZ2zEMbERGWGXf/IRw80KOMbu6Tg05IbdnK/4vz8aL71o8Liy'
b'/j+CuEX6XdgNcB8KVYCW1OtPhUKaQ2+fAjBq1lXHE7/IdDQOsEcEN4HBgb08QY5bw3dTyHisxSLeMIr2svIGdx7URYXkjMQNM2gP'
b'EK7r4uznqORkKVJg+xd0/vU2DsMhLXUU6dODtsPyLTygeG6Rg5+DJQJFyjSlJe0kOH84pFCcpooGcUrOmJ5BHG8BUXAZciEvZ+1o'
b'M2//T241mvOxY5e2ZxjXQeFg7z8o5JiVNB1YAt/2X+T4LU6uBUduBELYhyPbW8Eb7/ZaaISXsuo9yyzaz+6DPIAfnB/4IWjHMZrh'
b'Dz09bG/OYXz+omamCnEcF93qMT6HcbwlB3SDOYw/+GJOML4ZfjSr6esvsdnogL9pZ3YezXAcJFoDWD51Ls/gEUakSLyyyOdSStj7'
b'K0Ot72Zr49JWgom7e88gLMyqmVcOySss4ddFfoTAFcuagUGzeTFw3YEfEDCPy1IR29r6qAfcBwj6ouQDGLSG8EoPwA8QZAFrdEAP'
b'8UEpWuIBy+/CQ48VwLA8Or6t1mpglGCSoQ62UFk6f2NdHIwzelXScrd4s7GdcehAb+dsaC72UDfI43TPPnIwT/M988zBNC+P47d5'
b'8PIc/CquPXW0kTKOsEZKrhFCjH8ZWc5Y/EZkERzMXvs7PpjfoHNi9xVV0c1s6Th3UJt/GDrpH4VOXnCA5M+mN1isFbNktg/c983F'
b'fJifud5IaobLoJoz8I55nk+Tm6xnXDFx1fPcQbeZjQWNVRRVPCH7pAXVOcaKZQRlofaFORnz5EAsip7P87tqCSoMZxYd2A17g3yY'
b'TRW1sVQh0SxX6scN0kIZN7OZxUWsV03QNujlDi1YMVNXsmd6kWan9/EA4Brod1CLyHi/hUuIysxr6E9VJcDh92UxMbuFVi9ztnZp'
b'7IDmKFMYB6jpwhiZBo/ixozhfGWMu2PxhXB9ApX3Uk39FwB3A/0G+jDf9RB4BjaUc+5qWHeFDlNbACzeGS3HVzbuUCs84xtmfh9j'
b'7H2VBrrTK8mt+FJJCVnt8R1MzYe21cgrxtJefG7pq9jb+IC1jxeLrrDm6xJiKULnobN+5uXaPALAHsTXVtVW0QdwUM8ATJcQ2xqW'
b'fcHfN31UAbhjoSNil0TRIibop58D0GCa04qImu3BO+jDfNhVs8B2YwgBh3V3Qc2SYl1Q5e3KcHpUkszgcRc6vVydd6Yu0j6V6tAT'
b'QfPs+WE+lOHOsgLeFlDNYvRBHwBwdPaCG4/qX1zG/R314S/AgsXVGF/iAU2l+6gG4I71fByfANz8IS6ozadukFkcStxuaqjvOjk5'
b'OBw5RyeVm1FnL2S1Swvi/dfOEPrqVtCcyZHTLOzNVCvo4LJBvmqMs/o/9/RsmTEh2k5KjjLCBe/nHjB8J9DJc3EY7TpwDhB3X8LZ'
b'7VDpA4pKSs6trZo/fzD/bOximuP0ImDZpDPESdn39Xe8TwwpytmEAbB5mA+jubOVYIbRWMGmUH6IQRNf7EWDNQrDzEQH2TSod+X+'
b'ZAR0MsnCmlTia9oxAm8k6ziYEKbQRzMej8N0R9M7am//YpoC5Y511LdP5t9VvaMC5/7U+196/HlHUeyZdWFMplTAtuSHLXmYHulI'
b'YwSw5OZDniZTb8Hmesk/mJOLd5yLew7qQbeF0EP0AI+TDyrvG6LprFRP6dnt0Clz8ZWjs8bjTnc0Vl/f8mbfdVsP0tQ1T7Pz9TWW'
b'bQd8syz9YZ1+/ljYrND9cHQVmr8zzyeAmxrnjnVRzwCuxnh+Ale7ZEZzfGmBr3V7AHB3CF93pXswUUWxQNlx3xxGF/433bSQ4v6R'
b'Lv+E4Y/GnxGipLgjW3rE8JRMV3GkC0Q09ZXBpP0m/LFk04GlwrF4zaqj+hRgQIMyYW+z+KgG8K6RcuhgUAIXCtRkvObqY56mHzTf'
b'd0yb7v1Sow7R7ZW2ZU4cf72TCkAqVK5G0ekrVudP6Ctn9NRKbwBG7P1aHO+/94zhL6V35P0lna/ufsn3F7Q31e3eOFwHtarKrbe2'
b'b7H7OLKLBWVU4BKsURfjYfJhZMZHUBoNVJKZPpuOgyNm3uqYAq1JzFIOph3J3lj3OPoEwD9Rb6jnz39Wzt+11K2c30ebndGLqewF'
b'91D/AQOLfWF0C5id1OI78BHC0aHPD3EKCHhxu6c4Ae8WEmspNpFhswqFVQNdeZ+kbZk4+OMpkvGE0mj7trmHr0CcB24oh/GNlZZ5'
b'hf9WaeHnKAPmkCgkKe7Qk9oB/Op34gwvDJ0FlbU0OpJSfEQ5DR9QDUZdoR98nFx+gUISPug5ybI4oTXLd+GCG4w/XoF+C3417MFU'
b'Un6G8cdjI8MIVexWqfDRwpFHGC+qew4BQ2EMwLXYLZSJjXIcDk00rYgurgFLW/4QhWVzlj3A4bGGfMK+gvTv8WWiBDKud4nFPb+i'
b'y3fwR5RDTNsB3/YuTgrVWXWmuls69yFk7AWYd7sdN/IMlbrlHO0V1GxEH95vPqIEOp2UjsC/dCWtedhPKIdl54A/oRw2pAe+kyC8'
b'BXZcMb0Oo0IupH0e30e4M/ywYI4op7PaCS8/HOGlNui7kTWITIJt4pMsLEmfsM1ftN6bTvXSODAlmCUilc0P0/ExoTfhlmPdo3m3'
b'75AP06GVNfrsSUacam8ups13h8JmYZXoixENU+o+mp6pVhsX8khG437HtPnuUDY2y0ZazAKn+jD/MDSwUP6VxFKXP5xesBjI1Ulh'
b'nhYyu2PunPf70DLo95UszlHiw3RnJGSsK+CD0nDJH85mBqElaX2RA7u6kDbdG+rkTbuzb9n3xyz9zA4ijJ7yeIrfSf7OUG4rlriy'
b'yAqfJj3Mp1aWZZVB1uznu2o/6ChLsLcPkKfpTGFPhUno9N0WoxS/QZ5nM+MwJpFrZFzPw4W0jHN3qJeq/8H0W1b/KVXff02VPrE+'
b'cTJFrOn29Oq8oe/f6DjdW19usr2/ZN+S6F/KgWeGxjBPaLNseaznmoIcxjy+23Gyl6f/Dmhz349ujsxfyliN8pPZ0fHBbBLqsVQ2'
b'konaPGp3yPN07365Qdp07zlvr+j08AeqJZc8iS4WFlOImmS2sLlbToMd8qQTgjf4yJ6E677ZWLyPsqvz3dGZtxoDQ1wdZDz6BYRL'
b'wZTI+8E0zcZK3po3hDvY5bY5QZx4bb4pb5ilHnIKzDYNlvLqofm/vHkV3kgbjvwO9zdoCD4ZxP3NHiEeOl8xk1ZKA3kCdmOtczus'
b'A8yxRdc7/NUzzPnVKey0anRHmA9PQxy1hOhQUAvJsHsuCp1lhifaZJit4L1YzIIjgS1i268a59Wb9wAwQiBdQSEVzaw+6hkgTkYq'
b'oVMHnMKmOjugNt8bWnjZcItatsX4cH7mtZSTiplwMvXkg24+2vvYwqQvZgjohsnx0/n0W+AuaEriy0Ztdge1+e7QyJYyGSP5StOH'
b'szPb/QR1iSWFQvEQd3vf+8CEs5ILfDA3N9bPJkfSZk/SbeVeD4AX/+qsrauZRZ3VLMBEmq7ECAMbgUbrh9FSwPFU1EcCN3nI2+Y6'
b'YnQmGwtjQC3JB+QnDJ6sRa16qVCUUQ7Iu7GvM5rNc3NTRR3D4cH8PB9jwJKoRS2DO5s2HZAvb5kzesoXOU0KhXM8Yrij6ftKnV74'
b'RKKlnuYvMKBrZvZ1oLSm5QxxkHeDDm80e4hK1VDqTrK3dMTwR9OROBRDt3a34xcY9PUWfkW6g3NZrsA78lXEE9k/gKx5LS+W+Che'
b'qEz23dZD2EKcMLWxAjDCqKlngAmtlntMgafZwzygngHonWGNG7OjsFqMyPKOanyB3lhmunS2+8RY3MojfQyQWfsT5ks0SCEVH3W3'
b'CHbGVhzFSo8SeZJxgh4AqA9kxqLJUgVjwtgJmfxQLdDYod7sFsFZ1gZLpsvi2j0MFUXuVNvgXGOon85niTMm8MRsbf0Bd9BHgJCg'
b'40a5THLxQXeX38RWHS+yMRep/rMzaVzhcV4fRpfZmeQVEmNrsew16M/GocraxxeXrXU/uCOeZ0/yqM8XM9EXBeUN0CY7A2k54jp8'
b'MdhfjWb0P09mikRgvmvGhN0X+R1wdeeAfqv8tAHbyJzj6rqbcBFWdecIvSxKvibiWnUAxpeCZVIfQRLDb/Qlz8ImbTmfsJ9A2Nmw'
b'Z2vzO0s8IS8Id3RmSlG3nr2sRii/AZl0c1IJ5OgS9h9zx77aEzvjRYFWjLOrq9P9Ysv7GGewt694RIhTYp5H/KWPn2ewq082OT5A'
b'yv8HpEI+BxkOcVMnur/wAxKNPQuKdeosiz3R/YUL6TQj9WLldZM0E3H8FokWX2T0X6RqYy0j9xcuC8ifMaBN0ickQwrHX04/ITHC'
b'OuIym+YoD7/9Wh2NY66LCgm3d20/IWHVNePLgwHW8JHmT890msFksmS/zaZd6+x4QjrNCLxeraMmPbq5j98iZShvtgIHySpNPfB/'
b'4WovfJpRW9VvDyYd9Pl/QIoWieCMDMOuHH/hCcl6GvWwmhcxEeP8A49A4poQVdpk8k9SJpkL/wTDapXWBt0+JG2awVqne+i7ta8z'
b'nK2EWqhG1UgG52g36ocoRcWaKtDE62ByYzyBP8CwIRFOwjCMtaqm0sYJ/QmGRGeJlRWqUsUpb2k0HvoDjLokZ/V4TFFZJnLQuOhP'
b'MCJ2KiMZDFR9qw300H+AiTGOaWKssnpE3y2V3PHSJPtYVF8wh8oTjNrtkp3CiLRwEKgsij2R2dWqWB0092Hf4jDCGp3pTXmGGazO'
b'HcmKm0cwl7GL/gjTlFU2F78W+SZP6AZzGF8ZNDKOUxa6GMvrA8xhPBNo6yrYhhltfZ8+Rsn069mrZMOmEOIB3FAOw1U0EFe3ZCgX'
b'vwJhA70mTyWTP7NliHjYhuIOL+rKXEiQx4A3zoKrzbOHchheGOXq1K6tAdVcNZqfonAdNcsG6l+jBpnuLvgjDHuVFaM5ZUarEZG6'
b'6AZzGA8zEqZEs7QEZrP9CoZ/eJnWu3nQMxuP6LsL8oSeW9QFGcpRWc7BpNxetr60IhM6JpnHZHl6s+RVA+AD5EFLkT/HGkdr2n1H'
b'fZivuBCdo6ziHysUeEfdXZSdwfSHsRcUQ8hMvUgfI0QenpWJNdAhaz/Bmtv4MJaM2uztgdM05vgpQCTZUxE9OhMorMfvHdUADmNr'
b'SPxoUNZmOT3WGYDl3nKSk+gnTx9zT38fyULBWZoSKGD6l/w8/T6WQtpCHJvwgeIPALex9HjM2eVkx7/mH57AH3uLfXwCQLJcmPJk'
b'6CDvzxhPsQ9v7D3QcgZwne2MzM4hJ3qP5jZmP7jMZGUMLCktl9bJV393wd8gzed896ub77tzW8tDnfGyrMiIybD8KWWuwi4tjxi+'
b'H/+OvH29nke2koGL2fIMINblEe+ki4701wfWsabWHzF8P+0d2bykN++rkRJBeSwiCmNXWmu1FEiyhUNeOYtzt+NyAVxH7x1104+V'
b'CD33VWhnt1VgTp8ZEyYhxA3XFlt5q8xSZTuuuK0gf+hQywb1U67UpFfJN+xeK8wh3V96AvUAmMI3oxL7GfbtRhWe6cGoyVizUh6r'
b'IfPtx3b/OQeisAYdS11Ns3oL8YC7vcp3D7TvFCbxDTcg6wjYt2cBeGPpboJWXSwpp4QnAN8B7Hp1Gflh32L6n+c2qg5jB/uydEZy'
b'6DxYrl4f4OauNQ80jMGE9amWkrsRDxTWpPo0XFi9n6d7XuEbpHV1vrtSsZwVvMaHrqP2RuX57ybLrOJg13ImHrW/2jr7Dli2d8P/'
b'sySOOmf6p9MEj5HMAOjE6TZC/fffAuxxVlQzkWUl7uDUoDIT6UFgVghe49Va5/F33rC8/tGnv/r+kpbz8u4vVi8VFtuodoDeKXz7'
b'1Qan0qPEzFM63nIY+Rnm4KR20L97P9/8JPQoFCyV5VJIo6YrycSauGp0mvFHGMd54oHvTsmOe2MwRzHJNUiPAvaCElU4GuCidsNo'
b'LK/N+XaC8d0eHvpuuOz4N0hGEgCfzKOQpsW0WEk5qhqWi8P7ajp1hPHdHh769hB4jomTh0Dso9KfMZrtWtvVdNkdzzJ8pbFQHPFd'
b'2hOM6zpY7ZJZFbdcAbDat7hlywfX6HqZsD7MwV/hoe92yZ5JdjKxsNGxVlcJRY19Pc1pvNKLrQCEzWy6NRo5wngGmKVDQBWl3UCa'
b'2mQ91pmiWFOkJhnVEGO/4BOIY+85wLtdMTQcXLND9auyEgYz7WNixh+Mbh0N5IzGsYyTgZwMbafXeLPJFwqFfejKKlnenDvkebpq'
b'rZimwMOirr/ohvk0/19d2MXc3ZbvQw/6tTPf03rPGjJjNOTLx7VGwoIr08UdzRVUa7Q2ynOW1TH5jOGNJmEI6fI5mikj6VcYCddn'
b'ld6Mxdv6AfkBg+yyOMOmpDnV1VX6jrwx/NFhdbbOtKV+hcFuetDyXxbqCMbw5yA/YFAPhG1gGIuc08HduUO3sUlHHBsrDnKH5GcA'
b'dzDXrHKLcQ1R7cgfQwTapb2TCJv8iuUAu/tYvxtUq7dEDswrCLikF5U5lBrcVbSbCEHH3ROEb785wGY63Syqk+3FrtfkhuTI0vPV'
b'G8ody2Mj4iQXSfNqc3sCIC8CFWGoDZP0JZuXV5mnfKxRF9HtDfUBgAmrJPAlIyjO7+yjPgDQO5KhO/FyKau51R31DECbcIwcSQgd'
b'V488B/XqjcWaENJfl9YXE5hrlB5sxZvYxsJykgz6Xrnah/37S5s9eoSAy5RpvN180KRxwpdtqk7OizmIeXtj/RBuiZ3o5M4PrA+o'
b'LGRmSXSJ0wV9+H2ePeROoD6SF9fSDfNir+5ZjKodb9uSdGhBw3xl5BVLZ6ZpPgCWZGAP8WrPbJw6vknUndGZPI7qjYKLHn9+esTw'
b'DXHMhHVCpY+mfDA13Ma2YWPxJUL8AeNunzvAu3U0+7HRxyfVbCWp4QSLKvOKUDUsE0ss0SSMVJfpThKSBwh2Z8aapP3IvDD2/faB'
b'd+vo+2BKYf0MK/ROxfIxPoQYLBUnI3QVO7f16HOAd/GDNxrSyooVmosRL718jqGGBySWYCEAjLGFcUe2bPrONUoTsPIIzj2unP7e'
b'5SNlTXAabcelYc5SMWcfM3JP/QTB/r/qs9xnzAfgZ4wZlxA3TBgH4AcIlrOMqnKWkI102IE154szlPb0IMllo56Y46fT6U/Bd3mx'
b'zeDqHnyDPM+OtGUbm0rz8mwuonmubv6ok+eqsTQVNqNKecZmlD2MxaqKrSp3EdZfegS4+aPcsS7qA4D3Bj55ANd19g66XW/O0EGi'
b'nKS0dpyK6Wn+zaNmfrLSoBq+qHamPn3Mx/l319075nY93leav37KaEGIjJqt2f7IKW76Ts5Rq1/6YLb75t4h95t3hnpvzp3O8F8K'
b'abnY+rR6oFWwxKzEAvWMTXb/7ewNNQTyDK2/wMr+u6Ot5/o7OwonlCCj4wtpN0k9j+eTq8ei3mTI/Xcw5NOQg4CvJKcQT+g/wcAg'
b'ZCixqR/UPIE/ojCoQx/n608njbHdFR74MwoT4xiy4fBi29fFvtqDY7nzSuxs9zXm1Qh8kAr49WdEuRAMZTBpVdHNwdOtlWeUGnhX'
b'VvXYJmfqOGBf3cG90Z3NVNUEW5zTJf0CBGrHnI0ts3tno7t+gl4g/nAWcoZmvcRjCrs5+Gcold5/cReQ7GKOEE/gV4txb7zjuH6G'
b'8ccf3OJHmMO6aPLQrR7zrYX2vFxO47l7VWLIsNX8HYa/id6hTdEZ5HZXUizzO/FnWm1ppk4WLC86jGBCNiFjXJ650vVy8J8herHU'
b'TBWDWxW2g/wEQqqrPEK2ztF5Waku9j6/3fFAJz+oiUcysoyPYWgJ5bGbXsNILCfwjeIPz1WJfgxkiEz/Fyjk/mOV70JZ9H8u+EYZ'
b'MOCj/UOFYb8fJnZZhIqqhLCagTvojzBUl1dPcdZQ9jhP6E8wXvDngH61MvfHe6GlI8zhi5xfsftHjayKfSUjdnZ8nX1eTo6o0MQI'
b'rOQfRqPOgJJqjEkDgye6vEUHGDqMFdNm9nrK9spc9CeYwso6aMzWwRWHR4kn9CcYWCs1JbVNZTuE0fMJ3OJlp+E9WZIeCQxxe9bf'
b'ocwwlRZHT2WwtFwX/AeUNsWrxv4Spa1+WA74MwpV2RUwJINQOoH/8F5wv6x4YbQMMBf7GaRAI80GUoORinnYDyBeAPSAveOih/Fe'
b'ePUIc9oypJjOKqKgYziu5l7HnXQaz2q3rD+VFFSp9fgrGNKAs45U4zNJjU/oV4MEZ3xkaL0avRN50oww+HMYHEVTWj855EZf/mAP'
b'3dyRh/G47UZmSiLHY6J5es8wh/F0Kcp9wmb0Oc5fgbCA2rJv6aqqSsJwoA3DH0zyoDCITKZyi/18CBF1/wtCEVNr0uggbxB3OKxa'
b'XCXThuNPtx3wgHIY3qDucXtVsiF161j5KUog75yO9AqrKRkLggtuMIfxEcqI0gXY945FP+k3MKErsh4NBjPtyPTQr0ZsSb5H9qcb'
b'eVr0p4kQTh9PbevaaqvFYqsqhjdWv8+6jL4jDDl2uqLlZC1M6YRtiRfkgek5WuIFTk+52phhUSJd/TjXxMZR4mpQR52nW9J4m9/5'
b'G0cYHpXZOrqFHPs8of8AM1OzNBCmKmaj+ffQH2EUGIrJxg/cyvWE/tPTlDCWGL9fj+g/vZuqJU8x/r3NE/pPX8qIZZgLE1oNR/Qn'
b'GC8z54C+YQ7jvbyfI8xpnbELmuw01j9CU235afk1VqkFNlgWDIZbLmtnnK3Y0zDjd7WToxYYhlp2BBbspvkMM6oa86yn5xPME7rB'
b'+OMHuc5D0CvDJVz671CcbCMffKcyucMPqUw+ipub9JDJVJk7YsZIo8tsFXs/jMeH3/0goafkH2AO45mF0nqz8Y3EM7+CwZ3XSNAh'
b'MQykMk/oBuOPV/8TJbqTHrlZI53PUUTZJrGK6Lr11nPAheIPb8x1mc1odU15r79BYfJBENNSy2qokE7glnDm5H6dM8WoxpSip4ms'
b'Wcp/0VY6oyO/JOtsIoPducf4AOIlkHE0M3ntBTDIUUvbBJSpi8ArJqZyhLULDjCHpDUPXGlXt1Qy5ocxV2JWEhCGYdTUlEXaDaQB'
b'xaYsD7O9hLV3RCMFLPQl98yUcOzkuMgPRxzsEAe9YPGKsvVQi0HdsUZa+Wb+bF6egZ3tSTYgUvI74nk2c3HGEMViwi6dLqRlm7mZ'
b'P14yTyAJOXn46C1ssX73xvGGZljYbECFt2iq0ifTVeKCxakkDivDvmPaOXzLDrISVVxzzKALWCJY53UpElUc/INp97u73QGhGTsA'
b'pPTYFzmzPdwHCD+b6Q68M4ne8oOOmUSHPB4vZcdNw2F2XWLnXGZrz60HHcZWerSyjcXRND4GYJkY44Xk2c2z+KDnPCD2Hc04KgiK'
b'E2jl4WBkS9hGGDnZuPQZIEIXq3wAnJfdB31IRNKBAL2xdOY+WM7HDfRhPvMv6Srk/DZL90EfAUZgX6siLqGWfdQHAPKkNmhCBYdO'
b'KzH5qI8A91SqG6jNv2VIHT4BO6RmZs5hYK/jahXpzndSsfwv4CddeZlUKosqSrmabScVukNxy2QoMZ3d8NgHpz3Nd8dSBRk4uTJL'
b'Miyv+yMAGgKBjgO22IOaN33Ubdg7Y9mKbYyqphpktvkUgAy3UKLUJIUdPpuPuo3521j2k5sRdws702ZrNXmaz6N1FJkuimHZR/Rz'
b'3E6ZaI58dSWMTDlTDMcIASjMIdGVL5LXEXfbv/eHsFOWOqSUMuaOw6Kdh8fwk+d2gz8nqQ5S/IF0R5TJQyma9P57TxhdJP9RUtyx'
b'V97mO/JO3MThzRAXMcK4mhV6z9F1EdvvkbowP2HgvyueOiszb+ZgvqjPnsNPG3SQn/4WuvBEbs55+M/5lDeYmea23x4Uvlwe0xff'
b'kR8wnGTHp/zFe1Kijeal25UkmLFh20pgZHJX1tja8+iPGG4O5B14HwSeE+/glKM2E/RxmxHFfTcddYcHpR/YcM7rDyCuq86cb9BX'
b'RU4hC3jxNTJDi9aS9cHBomg/objuQQfcYI7uxLt7sLIPU5E5RWHruwradyZapD4aWUNazageQBy3DWGgjY5pbMGd3oC5O1TEFotF'
b'DWBj5h9QMvk45AnvJFU0WnMX/BHm4HFy0A2G2u2Mi1ekYLnoZzsDLeZ2C2oFZS0j1bFDThjc/GwQtRTy03CmOYiMKnFd4nfmI8ph'
b'eFLvjlVTB+sqjN+gkBBcURaV1EGZO4I/wjg+twP6Lptwxx88eicY3/NxdGWwSr9ZkygSV8y+y4OO43El12IRKFw2KT7C0CdQ2HT6'
b'Dy203qzHKAMevfVVoxrn7skTzQWjTLBSyg8QOSsZgf6+Nq3A/w78BJGkNBcNxi5eTWruwHIRsdWLWlpUpnPk3Wi2s4Sf/Pc4yaUT'
b'qiMtrFk2CJ1xtc70ZkuGmzGqe2sZzUc8TS9dZx8OKn6ppOvsDmkepZuP6MGfRBqQwjypyCYQdbPhHcc7rqNHmMN4msZGkBereU1+'
b'BXPwbznou1dIl4oJ1QQLpK9WI6xTZqe+NGzvs+PExE3N9gWh7oRld7bn17ohPs3+1wN28muxR0pkIQAzbru16WWvjIL/x6es6w2e'
b'ftubrXY7Y7JjRQ1WxXlDPM/GJcMu8nQwGEH7De80t9A3M9jSmh/HmLPe8cyfdh9XaA7wsKDvzMj3//tURYmqcTXgOqwe3u6L4oz0'
b'vIj/ffa7v/HsRfT8ja4XUW29p+bjCliG62HsUBJWX0wZoT4BuGOpv1F7YA4+VmX+GIDBr2ovgMZm9FGtzQizaFhYyWYO1reYDVZy'
b'JK8Ce1U2a1UDFSUrWZ6nZ5+hnqc7p+cd8jTbO7rviHZQMbg5GXKh/WltwAqbfGF2fQ3Wwsy0OnixjUHUdpn5YTYOOZiV5CBXf28f'
b'8WE6s+uGcQ8lGDnFxdwduJyhUbES8iqn3K64wn+eri6HWU3FejMl5465IyHu0AY92YimoNuWh/nuUPZdI4VfZDZh6R9OL0w4Uj/I'
b'SsKrGV3M3cDrPpQGNqlgX/xJy3r7aPoQO1fTM4WafMwdu3GG0pMSrKVbxVIfD/PdoYMV3yyMZ61z/XS6e2rcMO2ieL9yT1ezd0Ud'
b'jifvyHF/3TlJ7HiBys0LbVbzNpTV2bXpdB5tqXuH6f6J9Q/kbsr0z1HAcWST4WWqfI0U2keTWZzPwnQ26wrrwW+Ax9neYfWOaJPd'
b'h7y9ocOT+6GpQ7ypsJqYzQNGrTsl4jS2ZRosrOpf/Wg+A2AJxMAZSkbMOZbif0M1AHcsqUrYxZopMlKNPp2OEwn2XJwi/U4e5sN0'
b'9s5mt0xaiWy75GOeAbSCozge2NvJeGzvqBaxzOQ9yLbr2ho65RcU4z73szATl02XmgTVKD9MxzGQColpKv1iRpZxg3ycjXWofRjT'
b'agh6g9R0b2jni+hRd3/MwzJG3OlOCJMpRkF9U9OL9DrFnL5d2hA0ildnsVxqDwCHcOkd1hKUvF+jGQTdM7/YV6rH9PAIjDwVUjg2'
b'ctCnuov12U++UFh7WnmuOJMZMlSYsO+cpMPYxDN79he9c1CQyy8AcmEBEJUuUl34qA8AbqT0hrrThp2xXqT0MN8bGlmRizO1Wp/b'
b'+Ol8WAgcSxlzyroPekUJ/42/ciypgti+mI6AWiy9+456BohaJrBgrMleOKA+AHix4juqNZRn6hf+dh7OUKhtxbJJcma7lxyZZW77'
b'gBVmzGJko+AZUn6YD82BHgA1tgxRmekO5sN8nnMR640rF5vKBzW/uhPS86JsbCI/E14QMctmcPFHQpUbOOn4S8UYN06zVeTVqwhy'
b'WRpt8+kWK4s1d+b19Op7w0RjhlRhircL4jb4HIu7he1OuMfBrGtrGlyjFc99BKFHa8rLlNSikh7whvBH425rNnrCyKsfY4zAsr1w'
b'hRrtrvKQDQM3S2ULJo6uUKvSGo1jOYndi6RN4wB8hqCUcc4i6Rj9gLsRIi0syBm/T6U+PcQb7BmB0jBVl0ICwGY8OQ8PcR/MwG2Z'
b'lUERHHBlGP/6EcIb7EeyPoS4h7184B36dQK0h5ArffOdaZEs/A27PPQwmqHTyvuSQcMENbr/gOGMdgKSTxjuaD/UecBQ1IwtrOmk'
b'Law1vsJ6747+s+v+jAEIUUgm5QKO+RRDOKHc45EH7I3iD3djnScUrrs+LFbCOr1m/FhMOK41rRAKjnytHjfg8gjD7Gcrk+H42cyO'
b'8tAN5jCeweFUVxQpDLMFP4dR2eVcDyli1hP6blnojmf4Y6jNC4NR2BXjGeY4HrribLszQA/9NzCFBnHQKsOKCFj46YS+uajd8SoQ'
b'b2t879bc+mMYZVWIN51i9miOJ3SD8ccXNWbW9yPnQzk/4+6D6A1nPFyMDwyTMxTff4FC8sVURRprvZDP4Bbdc6Lw55i9UYRYbSx0'
b'aFze37v7MJ558tmi83hzOf0KRg3JRGnaE0s1yzyh71Kn95wADo9fndwZFOONrTPCw34COWQh3LHtI01mRFqjiszCbJ3WbDnSo8mw'
b'EusPn8gdztsi5ZIsMSGmaLzwTyje+FNiwj3q/wR+WLuFHhLSQtq7jbWPJX57KY8gOCuLdUmLJMixJeRBP6L4+8IB39kw7sI9LkQs'
b'Z3uYwut8fl+d7nh/JZ5QzrfbLW/g6dI7RP39QD7Tq2ghcyyVlvGdDOCMLl96vEGaSmMQ+hSB9u5gpewgS1GtxcV9Rij8m/R7OCqt'
b'XMrBfcJIeLuzGwb0qTAPyNvj+U+uAp1rpEdgvp7iXeuSoTu9k/ORbY7CYvc+zIaVmKMc3zgVuw95nO4mVNwwbbrn2Tx5KxN06iZi'
b'rRy3enocW9W9u+Qa4qfTmRnE3vb8S/Edkge5Z3sDQ4H6Q+GEXdQ+mz10m2fFH8M4IB6nc0RjmgFrJJvpxzfIPfs+0vHy/vfZrCUP'
b'ihrP1bT85OO9OY7PHuZ/EG3H3PfzeefjpKWnASNDHi1eHvJ/98Hxq7l/uzvd3W/+d3Oc4Z6LmjLSL1SOa3EX97oj1by+2deIutsP'
b's5l9Pkser05HtcpEO2NnbVonD8gU4O1KcIUV/2Jmcg6ln+erSUaNr4GLfRg/s4N5nI4Pj2eHiCyXuQwX0pzrN4f30TX+jmm/7g31'
b'nt6dfvAAu25d16l6eNGshOgsFCEfYrCa7MPbv7lK6f9MUpab/J9NOga0DtLnpMSBE9Pnw3TXJfuOqeks1se+Je86O/aV5b9MZCeW'
b'nzFnYws5OyX90ZXF6828nSV16+14xHB8wL5fV/lt1hp8lt3+8DA28yTJGov9mT4HwFaHNv4yBvWefdD9Ev51+Z5dw4DHTufvzNb2'
b'z3tDG3vCrietKc6n+byvo71s9mzf7jTf4XzyLb/Llys7Wgk9wzpGs+z83DNEa4MOHp5ypcR4AH7G8FbTHXl/TOfDex+TVnblFd5I'
b'cLh4Pvyhtxf/MN8d637OA4D7Ehh8h72gKwZHjlBv29euE38kNLLCXIFRpqy8z2YnNQbl80QRd90Rn2azKx47F8EOUYjpjnicnVgP'
b'novduNkSRu6Q5+msEyH3HLVC3FPdx3yaTzofJi0ySaL5mPsa//d6Pl3jvFbYYJKQI+737o90Ht6fzhzCaUytOOjFUavXVEnoyazH'
b'VO1kxfVWKmx0aa6hb06PEwDutCZ9jSqKD/o4H2pRk1o4axnVBT3PL5XpLLChSew8rDG4A2pX8e2CPV7FOMBGiInFkQMq3lq77li6'
b'NjoGvzIjTd12zgHgfke7Y13UR4BM4gOVctbU2qdP4KkTd1Cbf9A8cDllykK2muzj/NPY2Wtjhelo1gP0U4CkznwsUV3tPh3UBwBv'
b'Gd1RzwDuOr6jbp3qdtzd99x5I7nzvUPwtJEPh4Z3jDkHiRtxPcdQvZDdsR7Sq7Q8VEkeCqBhunVVcAd8uvZQFX2Yf69Lv4NeBP53'
b'un+fwJ+dLENmwV7L1GtWYOA0ujIDncw+rGiLbTWW/wwDCsNQ+3GaI7jD+wF5Y/ijK/5eo9PG4s6/wWCbcBFdVgWIxgl5twF4a1Kw'
b'KPvZjc86KNR5sYu+Az9COC0RHGCjOXV/kAkDVbV4kLaccnt6DH90ZoJaZEWtoia5519hTNxCRhTeSli9Ge7ITxhqo8uCOEZgVldX'
b'D/mBpB1vKdPPy7G9thOuEE607d+M7p2vvMQa+Oar0dkefuH9WTan7BtX8olVGScR8EfXj4YSwl6/LgUzNbXUjE+d5T31EeI0mqe0'
b'saO32Pv4HEO8ASXbppOb4YC8MZyNe1h8d+QHDH87Hxef+4v++zg9x2G5+wv4fcEs2u4jyX2QqLfQoAmx9rJ+s+vbqkwdpuJILCnv'
b'/wXufcpf/8I7j9d2jQy3x++eBQ6P//k3qH9me3Xln84H3k/8++uJ3bjYTAqbrp3wHpn7T0znPv+/w38exTYOzUp8quzOaLoW5NjA'
b'0xpHkuQHalM1OVk9s+ifSRefdx3hIxKuR1GbDy4IS7z2f2EhnX6bzQbLlvdsJUSHZyKUlIVELyP9hbho0k55ZW6Jpby2urNgwxgm'
b'mpYsodxa8l4zhTXnzZObSdQCxYzCmmNdQjyXJfxWZpBsYSZlkvL+TS1jWm2ZJDaKLKpcaal0YMAoMGGKV67tKDY7h2p0ImQlisF+'
b'J3dLDRErUstxkhWpYbWXSziwlCScRuiAXd+th3a3LSoRzrduwjavLmothfGyI69+UzKlabI5droSWVUKhbVatoCxPLHMy4S7qzdO'
b'V4lYPny1+m7RyKDKYrwp6jFiA7fjQsJKbxKF0TrxMauqkrtEmUTF/mbJWjZZMoUHhhvrD4YKFJr5cSRMjPSqamFOE/IbYiHQjwSL'
b'yjQVCmFpNBMWFWJMRT9YZZRgelRzspmQRWsSxno1vB5qo5PHGLsLUsqqkmHPIpvLB46q9qPy2HZ7GLIHqLUPllG9hKIukrDapciD'
b'quPRJcTOKFsoumwJ87DfwXXRmJoX20XcISGPKQnzrHMJ8eGJiV/ECx5L2ANLWiisq4NTYxPzxmfH12G/5C0kmxJldbWrYvOGwuwu'
b'NiLFkbdnw5iMWcJ9q7E3bAlF7YOgY4c9neXmncKcUs2r9TaO1i4fBI49w+xVXJUvW4dpi9hSQLJmrcB7x6Zm0jQ11JS2qLBhDde6'
b'ZdPhLOCbHvQxQRuKactYTfAS74K1EhpKUaGBzxI0bWyTkT6dZ8bo1liDESmSc8IISyS57nYvMCOXBxCl2MP2R7PDBoxmLCpsAauM'
b'5Y9jB+HtsO1xnvvBsd7xEcjCFtr+mwOFrHbGFTN3q/Iw2OySLuY21oudk100KDPuLsqa1h5zF5f6R1miC4TCVMtuTYSVzZqkzGNm'
b'XsI+kj5Vo/22hFGBI35pfPO0VhT2JvY7u3AOY3CZykIhzyW5lEu9FiRWVFVXLvxM3e2bclW9XGOUcbXqouldbI+k1vrVewyfUQVr'
b'gd19rm1HdigKmQZ2tdSik5VCHPB7g+IwzibECql7c0f6r/hDua0XoiVrmKnYwcuzgfRXPBpyMDWEJwvZglW5VJcCiXNp1B7kie6h'
b'LSof9mGYWcd7xWE49pkY1mEOY9jyt3mi5jJ0bids0HIdxwnmsqj0jLFEh/lYp3nGITR370t2HhHmZlsq3GxRjHuKm+1bqOHvUGlH'
b'NA+ZhFjLusTYBnhclxhZBFoUd+ncQpaxS1isxl13YMWaU8kMzuR91xYxlfO6m4vLJzFTvNodiLvS7ggez3RcvJQ30+a+1AuOJAUL'
b'cXZc7gfYNVEaQb9+nVdMaMN6nLZ4CTMsVmMmTEsEy4BkhYpKtlV8gUOTQfNOyoHFDg67NiY2TWWVfFmk3iRU4iuqRQxoF3dfi2QU'
b'ZPcdC+NT2GAdimYQOoDVmUg4pglnssIBln6kVPjjZC8aW0ZfooTV2qEzHoqNymNjkDbZnohCvlcT9tVngNSubAxZxdeYrm5T1Dk6'
b'E6qpTBVrUSMxLrRsJu282gqR0ppeOhxobCJnp4DEMDWpDarVait/9bJabE4yOPJqckRHWp6mEefl0WYDMh73zHaiOhsWNvt7kh1U'
b'jYKYJbc6GQ12+KXNzWtg2NJcYvpHKJ1xnc509A6x4HeeKWW3bArkbKWKKXHvq7sVfVnN2jvhr13IlNKiNnFJezAdcZMeI7ZxSj18'
b'i0dNS2zKkZo1Fep/atZUcGV9i0lTtcQ9G0ZjjVNhqiRTvpOtgyUerLuWeKyGSniVXfQIfwa5BK2hwxLPssSwwhY2b2PVaExmxYVU'
b'LjEuxCzxxK1mJkwnmTq1qD9TPd/6vMT0JEII3GzfC0o8tmqqlkuOoXVu+YiWtIbPH8pcViBurzHUqIYw+BOuByyiedST4FYb+89p'
b'lZVS/HMaVnXf76Tjv6veSS/zeq/MkrL3ii89x/42cTBhid9msmL66iWG48TEGBDHtUhwxxUtkhJ6qnuhhSJPBlZaLj1+t8aqo9lq'
b'xRLv8VssVnOJjT7ErLfCloxc8VAf13Kl2FjXKIZuXS4LMPFF0QAcMX/bhZH2jMRt7M2kgo1qJj1bYddvsTJ3VJvR+tjGaB7q89ZY'
b'yZRb3OKaRPbFBO/vU4NGGyyV1UAnBTsfl3imvuTRbkrJBy7talYkLkZbE5LjmitLbp0NIeZ5XZQNKWWrSDHYcjMJSeBq9DVmjE4j'
b'I5cxahrLkkeVHlDepftJDJV2ZLM4saXtcDN5FaeTuqON76evuDqXHH92u+R0mvclH1bMZ5YrCeiW5TqsWajJyRe25PQTbDlvND2P'
b'vlVKlzxWpQVTXnNaljGV/6JWUJD3YmaJ5Hk28d4NI/tfz8NKGXVdYeUr1NR6iWOzP4vydWKwlFYpNhLT7q2XGCtkbvk6/5g61MbV'
b'l4qhjku+MloZyucRfsEwy2P96gj7V3Gq4QpZPwulcebrj0rrT63Quq9XzCasxV4lPkIaWz5gaS456yOuTw7DqkX7VG11PzWnBG7K'
b'9Qlx3tTLjTHsV5lOU/M1erKyba0/6P7XsmegMi4nSSzpWn9MHFhNdqCuxXUU8v7P+lBqg1dXN0PIWfeelzzWXQ3Xmjp4JWOF69Eo'
b'7SRupTcTV+yMvI0RtglN9u7xSdaZSvmI+1sxPdmCTWMonW+sZgzRStslzt16NJB2MZh/oNH70vevDuh/cYsZv6PYlOx2hdQ7D1bC'
b'0KKxLqMSjzhMGlYAoA+mc4a82kXEbnaixDhk1hPiUtwp/LwFeo3R2hbAOrWUZ7HUly0sRnQ4qBtQ9TNxyGVzbtOszVtsRXrku4au'
b'lpKJW7SYj8QxWUOESR+rZZKyfUJVx2uKU7BCbomLsbGyq8K0mCMZtmHHx9VVgVwDcYsHk16WOFrJCxPIe7YXiHOjJuNCo7i1tMVY'
b'URc9X9rEd7jL7a+RVCEKE5clpoes1NW0o3cLsFFcpXJJyuqtVTHAbtppNcOoq+hJ4jrLFq8XxSz9qOuKiffUKMsudoGiX6zYBZ+m'
b'75KnoWtJrHzdrFOVHrH83cSR7cauMqtuHH6DqYPGe8BseUbNVqESLtbdjgD7fSwxtCitBlw29EmHsU57s7kljSGurT9h1o3d0qBH'
b'kYGy6ghqfL7EM9ctLmmzAELn0sXA5+vW21TiOfN+bPz6VdlG5+3K/Y/FKgj0RwLlElsCu6qxmq5Y2f1WxE9xjFVFKxLXcJV04f+t'
b'0QnHfd7iYZSXFKd8FSL1RNeWxDAM565yokd7rvokJgypsIJKYdGr6uIusboiiq1djcSrbwVXCYwkrbQgR4tRjTAygEOz2lKD4dA3'
b'fWOHTlNtueKiXDUrjSdFLovsMYyytxNbIa/tRCa7sTbfxKdcZ0PYqdPcwTXtTifFLCkdDrCP1gaGCj6vc6THdTZAN129cUhKUNbZ'
b'lXHXtyXFGra2QdTbqD9Y+wydntYqj0lN8mhJChW8bWnWjaqGILWq3I7pasPWJaVrkVA6rdZOrUxM72UbliAl1PqbjPAtLGn1ZoHF'
b'oQ8zmeE489hiRe632Dq5MOmNlHBL3GPaYjyA6F8ltr0kzu/YlzThpJlLjCdVPyqJgw7zyhJ52fr6W8YwP6bEDOhssRkfVUZEVpUW'
b'w47QA+oWt1LbFhd7kGzdSeydcqnkSxykFlA85vpjWFZkP8j8nT1YxUZtS417uUw1zMtxle7okSXEzVWWsK8mFtZe1dRgZq03awAi'
b'cRzrRGwsqqSYdpm16KP11Y3c16RZGovEcexeKVgnOsyonOe0GLaiFOlFPjntCBELZOxmirHy1xK7RenUFrMxvQ+Wac9GItV2qKja'
b'jAs8W7Uxg5GQpmTxHzU+6VmnOBufQBVPl7gtIYzeTd8FDU7aEbko2UV6i/G/vsQ5xquPy1TxOP+UZja5SetY7Jq0+/J6G1AW9Ebp'
b'VUolXtI1mNJW9hvFKrbKUb6BYvRc5LPAebq+CpMpx/q0rckG46eFTiKHMBcH9bKl1tIUSGuBQXXMY9XYlVFtOVKdX+sctm+61vmo'
b'dS1oZkzkvYesA7N27bR4k/YhPf2r0VLI116GHt+2NParQRIslbUpoAmn60jBQljimuwv1wFkjg4+dKP2TXEnoZ8KNIeSdmRMUTpL'
b'2GJs1JVOknXFqI81U7WCXdEmDTw+JG26irHr8VBdScs8RyyDy6Q61CmMyYRZqU5VtPmJ6cZbmtpc0qzFjyPhi/xtdBXgtMuXrGgt'
b'8jYsNptcklkkBp28BWskg7aymhQyUQgiKxITqUqoa+bc0+n2SRKOeE2HlsijhcWkVbqPCel5pLBGfcmsMFBvRvc3rSmQCaV8FjH9'
b'7F/P5irJXHnS3k3I3iUUZrvfKYQSwh9KIiDZmHQzSgibtNlIU7K5BpicqGUkIZZwl3ClclHYauDIwFYCezY5o4Zk3fZZpkabWeHF'
b'i8WYNyVjItdL1aVy02elnOHVMBZR180lIVezCZPstIyFmqA7WDgIB++4hGM0E1oHtsza8wQjlMI5zVcoYVZ8i0Jre1TYzpwarlRn'
b'qzqkELbLbCY0Dhuc/qRWNyFj6XUJraCKsmIvnYWmzCWhEEq3rRgJ5yW0xcH80Mn+15zOyO0SQmljwqCExgarjk100zH7Vfa8Eds2'
b'UcFyF26CvwJ198XOxutr4/yCHtQ4jBkdeTPGYlsp0Ie13y8aWdqCEg7LZyf5Ks7jEi32aCnpYmSFZmlhxmJt6cTImqaFZehuLVvI'
b'kBnz6UOqm/g147mnEaqOvoUlskCFwhGN+84I5aKIT3OtF8tqT9hmJrSYmyhSJ5UUrth5cbSScsBkY8S2OQzlcNYmMOXJhEymlNB0'
b'Ft2C3PgvsnlVm81EycroGhdNbONin+R3xWJP0u95G4XOL8MqzFY2tTL2OWNRsDYsI07UgFD7kpLzg8wzkzHgNkRrHDddIDTfl6iu'
b'+iWqXfHOvruTkT+w0F3NjO1gvncJccBXCeNiUmSaT7SaudAWyTOFkbnKEvZvRtjAOKhaNoY0t1D9EyRcV60MraYqvLlWmZhf+zSZ'
b'tc6sYjHEQlKKLG7ieQlr0q90GJlzzZ6Mn1JIBeJ6HsVgmX4/F6con7yKLRI4wQ4A/t1UZsWbmKtdraWx5oo+KqaqWOCDL7wxZPpS'
b'k+iQNx+rciH4PDNdMmpIklkYR8SnRcFAfNx0caEmLHWKcN9eS4QMDi9REPet3uACqlEy80poedFTGxXW7lsUSb1O2UiXfoaDdGh5'
b'FZ1DkiUlE6g4YlMEQz9aKQJYJXXvlBZWiUsyJ7ZttJy0p8jY0faWhDEs4uMYs2lwQSHkrphoX9T+Og9weE2FP2eMfR0nkSl0OE1Y'
b'cNbXWQR9c/J8Wo49iSoPf5lMZZNud2Yg8rDDXz320UYV/CU3Sb7ovhnWfSmYrZdjpyL+dMkWiTcPz8DLfnJlt28ZwCWzcnodxzBp'
b'dEbXaofdOs3rSlaIdo3x2GfoWkIsirRvDZxsOrjZPWzsO4ceisgW1tV0ZvZYSamvIgpbm1kWuiLtzGK36Aevy0Qyzxc3b73uXyzK'
b'qbu2T2PuoZB0e1S/vhhR3bd/H0qdSux0f+keDC5G6QmWbCbdQY0/xPOTLlmXk7Oy3jXsybihWfSktBG7dbiSGMaRhhQtwkUFKw5u'
b'qz/cx62bfsd4L1eueh0lK12gfsdOlpbLHqzona9jdmmwOciJYl9c/nLq6ExLWTFASvGAKzA4GIG5WP9hZ+mNpmx9MCVjONNkxkjD'
b'svnGzCDl4ptKo7J53gV2yq16cJHiB1X/0C27y/Nn1yVOdqfeLt7QNk2ngRVad6lziqw5YyV8MsVZtcpizory7oW6GEbZ6q6JYZS9'
b'Cy8hG/FSuLQfcqEyB3CKy7Qst52ETLOiEIfWJl2l30BZTaz9HpcwV+U/Mea/p2d5vZkpVVK6uhRCFV2kr2H1WwgkQE3GOVtC+ktm'
b'wmmt2jc5bbceie0S8UakiEeqCs9Jg8a0L+s4aBFraJZ4s2HyZqM3f3UU0QmWySvArIq+GAQoxJVmUrwPAxAvJE8o1l1kK740Kc1z'
b'ScuW4YTidmduA26jsqV085sU1o+hMopPBgX6+YplCUvYB9cNpc18P42fbDLqSc89s0rqklJBniadbXUDCXRs8z6jx7JZppqko0dD'
b'GN2CUo3mPGwvvgSe9qFf0i5VVdJFm8sPN1jHmMWub343Ctfyo3Sk7emjN5jqc2RobmxHX1IKnEm7+fkyEw8yM3coxQm4iWKov8wt'
b'tcbIhZ3iUzVpi8vnW5RUuWSLTYk1KEOiMJfTntLKo92kVjdFWhdz9kZlc8exSZBak1pPaRi2hlkLlCtLeJMyQ81/Kak2m6R2/ZHm'
b'BzeqlCQWpY+QlxRvQDLoD+ajLNQ/Su72tnGX1PUEFXbyeC1as7j/Mtq1Jp3ZIj56AThOo/4ysqttOqBBvgJ7MbVdDnJmXthYLI7V'
b'apflKNK+M30oaa0CzB/210KDtTWX2PqDHmyuIywzO5ro6WQ9o6TYX8Y8otyVaAuceeZ7L0C7p5qpxNR07SX8McF2WFmmezN1XPvG'
b'jLOxtjOWsoiuC1NRFouFpKWaFCfhWAcCdJdm50EzBWEJlyyMi9V6qh8Ia3cXt5G1Zk2bFDvsM48OmGbZocuTG+h/5unGAHEKF000'
b'062UMGMJjU22jz7VZJL5+GY9iWaXFqa2XcKmcx3bfR2D9AL2KtIT6BehXsLZ87oW0r5A6ATtukBSr9f0NJrRmYSw7h9yOZUUl0p9'
b'MZdEZmhKmPYNoOh0lfaMm3Due67LzUwhduxm1SBPkFWn8aLeN2KXfcGMtmLRCd6dg31tqJFz6HWh0j0vYdDdva7jodsvcG9K9Vfr'
b'Mnv4EYwQ0YRKvCPZydWfjBHYrt1HIpA0v7vRQsttS2rpZnLi56R1Q/2zxG8pe3ua1BwvYomedHwz+MwozsUdzY49S6owSpcRVZM4'
b'ogvLvy8hr0sJ7adEeYF/6aS8YCf0i00an9+ES/nqytVl1+sRZH1+C+nNkTAb4waPskoSj5aVUT2XEOcUM+N4C9qp3k0Rx+IjuYal'
b'EfPHa2WGJUk41l8p0utAnZWULr2V/UIyS4D0p9fer4Anw71RL4+9G22sqirFFcNQxyIuVDpmF0UO79MytnRU8phRypSdcdFz4G7F'
b'ayE9RzcmRtX5kq7ppQTH0MeqyMV7wwpmRe6wziGsBa2KxGb58sKm18D0JM6N2EyDEjcxqTbFAJHHYjmgD5hhGeYYVsv2XvQCbRrX'
b'xKaXZZYFK9g40sLalDFzTNmb25UiDmMmDInDuM/F6sqCBVoXbEtKT/PulsrsG1anwpIxFhMRrlFFZ81rsaODQtgzvVgpbrbkQDkx'
b'cBLivfRk7dIp7KJ64cvChZN2n1NyFHA2e4nES0i9WcJsrSVpNUJ96/xxbHz7IQozC2QorJYFwWeHCp7EYMKSx90/FpdKUPNVtpXq'
b'SxgyealYjLROVwkTXcAUFuuMwDfXIrMYs1rjrvfBxvfMvMpyUdWxySmafUrs5F63rDLHgMKULyEbQOm4xyuu7aKKmCOa0FJe9NFh'
b'yXSRSkQLOEiIkXUJrSh3ikHE1OY59lKQAs/uU+SkMNWVSy5zwSYenqswnbI+hsksk1zrNfNeyWI7NT4KCjHLZFbvoMpn/E/F47jF'
b'6pap6SBlzdr2qXo9266AEmFr3SgAk/ZPqfkiwoHWNLXTsKuNgoTCzqwMCmNZ1dxDJcyZG5VMrhfjUKhQwCQcdgCxfLNVaMGN1kAz'
b'RgCW9dBGJbVezWV+V0cG8Q/q1Fh1covixarWUt8VpCTmt+Iy6CNX4dtkwNakCjyscjhsJ8sh3aeCyt6GIthKFDQXvxXDZTMfA2Nc'
b'qoWjP4iHoKoZlx5Pae3KplPpU1yp89wWKSrzbEpDDHWJsTRbNXGHxRh34Vwxt/rkSVLiBsFRomwBrq8VUp3c79g7zcQ4otdPFmr+'
b'CrhQbIq7Kgo6G7UyDjOUgvstF8shs3bWqSCMlsf6RVbszgt6BaYk3j+Yep57MBTFS0yiwiUO5vzTHxN63U+dQt/iPspYf3r7azTM'
b'AhEfihjG8q8kDitRSQXtYb8/6IyK1E0Wi485ruJgS1ijOO9vztoMEbby0zSr6DJpiWswD9T9fYuRxPLzWqxvCZWPpY9u+U9aC5kE'
b'fFbvWq10xKRcuZKmXe9acguWsRlyafGS9lV9mlLbJal4zWuFBvOSSVpUagkpLvGya4X5N9gmGasGSLaR2mnqui1jS6GWLiZumBKp'
b'XFsn2FBxoe9dxuCzSVcfF0nZjmBJ84h/lyNOpUMnsWr2q3yR3BYmbmllCrPpdGFxzB9SkI69amVCDbqvWPyC/+VL3DJj3xKvzMRQ'
b'upJmmsTkd+uXeIhjXeIaFghTVUSqOVSRE9MW0wwaJq4WK1SWb1Fwi04lXkXf0ralZaUys0CBrYjwqXmLxIVshYOMwUs8d7p2ouup'
b'Wh4zNOV8SUtRRjWZQuPKKm50FyrxSqto5QNTqoRvO5IsyZqeg6zAXbJ877rlOPXqls/9qhsPC9FBqNFfy9dzNP2FeAwY9itTUNUW'
b'mduVB1W2aIteR5oidVKialrfnG8a93TSK4UxuBLS+V1YXgFxYpCkzP1xO4t69LmoaYy9QmhBVa0QvIKYv8WsrTBxWn8ll1keyqNX'
b'3WZK/5YVk6s8kaemjv5PLS4z21haNktiicpVLd1kcfRVrNvWxcPGe8pP5qZstg6/q+YHq/sD/YrNsk/+KqhnkR1sR5j8fbWVU9Fs'
b'ScFyRehosR6zS661IHm2TriSM4IxTQ6bfyckq8Q0r/Gdx/olZ2dsyzdNwXx9Jk+W+EB5uvKgozKe5spP7fX7efjJ25LP0S554MnG'
b'24QWeE/f8qhkS8mZX2ByqhBBZM+DWR0zxi2vjNwseZn7d6mXRhHFDzXlqRcO6wS2uK5lB8W6V3X+hRX2xWzWb3lRHgWT/nv5/lUW'
b'3i6YxC90PQ0Xp8njmDsHOKxOanoLDPZfby2tZAq+nWCsivbWWskr2xd25SiXfFieIb9WjjtrnavfXPeiPVyHXOf5ZNmAmd8h10uO'
b'41SPT0NCL0dLlzUOjNa/WIPWVpkfi93YUoz1K8Nudyb2BxZI2VLe5XOBiiYTyiwLiKJCr/qLO8JqoyVrtMDl8Z+7OnVSv3zR+b8u'
b'Nso6K8AUEKhtle1hVOG4MNr6DcjYX0GyRVbS6L7BHnwxx8ucupJheUfJgt3UzEFlyIoqVrC/gqLCsJ28F6ae9CK3EUO2ijFuWWfW'
b'eKTn3u5SVmmMlJmsUNYnNhmL8CgzLwb2Hk34siqcVvY7pZU8fpLGbCUjnJ8quei5uIu9QhxTXEJsVojPmPdzFyomr2zEDutPpinR'
b'lLFwvSwWZvPlxzny9aIbFgkLRfYnIikwJTgWV2kmIzgkrGVrnbQXhvW4UOJRuzhepvJkKg+utDgyeH0HBodIKbPOekkxrRqZS2yX'
b'gj47g64ibeEBs5Vjq0eoLDGyU8GUYOOIUZ7vUjP4eurmlIDZtlVgqGqyBngEWNKXFGMVmdDGwNLaKvfijeFQKNnjUq3VfFwtLsal'
b'GWJJLo4ZtlLfj4CPxatXzPizXwbJVE4nOVxmv3DpW7Y/oq1QsV4OA/+S5hWRljQpi54vZ2tr7PYQeSjwPeIb7aHkqNtUORaptrGp'
b'G+8HzvQcL2nrNpZmVb0egZEZfctUL9WOGfDdpDH3N+oKWfysLMRxFBdN7F//qPgDNnkvaespqpftUmzps68bMJihxSjjpP+9270M'
b'MSxNpofSAMXJuK5k1oRVVjBAlemLV2b/Cz5x6QDj8+x/up6a3ffsWu6rRO2i2sBr5ZlCXvj577/AEsUaogM1jnzRg0BFZIUiFeze'
b'W/zm5lCyLcXZLCH7YZbhmT7Q5zUYVnizSiuc3ftgpse+m5pOozQsRhr51mlONWbArZNuKQ5MCB7QGwK1LEsv2//E4kMsKaroMOgW'
b'Jadqe1XyGlYVuSSJFriElsM0FHnGnauS1764tSiEpjhN2NfIKT+3psdhMWoJk/jJ5DIYm6mhkBSY5aRMlOlbyMNEwmJsEtM8BYzY'
b'UTddpnNRZWpZwm7bolqySrHcnXoROFSxCEuY7OStovVgEI6+H6tEkBDDpwnzolGgj4ysICS/rpbMJmFVNhH/dZ2NLEdgYyhVtoZL'
b'FpPybcawRtmcy+QtpiSEZJnfJqP9oNx7uw2T6t2bnatlWnKTSfnLlNZgxgOlrZZ1BON5NgBTsI1Oa5Zs74gZjqy5M84xujM3ORDf'
b'g0nrut0YvwkqnWXNbwjf/GT43nFJS7zY05qSMHXMVLOXk9jm57oGzFEp+jXmrUGoyIRkql2RTNa7eQArD2NlaZMAruR6SbGohqTk'
b'tOkLAfo9rT76v4pFqEyq1E5JrcRpmv9UD8uIuzU5NikVRQnz2H/AUPkmX0wYi0uJryDRBK6Kq9WL1ww2RpE0WJGYSM2okxupWbSa'
b'HEoH1Sn7uMsG5DIYodgyaG2LSPlTtILMIU4ZWZi0JNvKh9bipe+Li3dAba5r7ZfcjXZgZnPVcutky3kb08597bvC0EklXazlm3Pb'
b'tslceB4FsS+iP07Wng9sVHVRwNBlyFtnJZEMGZUMnVfqiHVVi3dV4XfWr9ttTCoAvHeSqxfaynFT13QR6rILA47VfAnJo6FCf6Mh'
b'YN8ukhyybVdZlZIU4uNEa+aFI0aXI6UzkvFd7blE2rXac6m5R/mm56CwVYabKWWBrUmZBc2/nasOBsv6MebkMstO0kWwNpShWfQI'
b'plbnhdDwfauk6pq6pb2tNc7cs+sZ2JNSzzCgAG8mG/pp+5KGsFkfYDOM/byWMClp7UtYLAlPTcoC2/1SmlsNW9qHMpgpXdygerlJ'
b'XebYFK2Pvpui4bSmh4bSuvgPinzT+jUS+1vapEmrWpEXHsJjf12oc1lft+BcH5cwk5yAVTfGAm3Csbta5nZNH2RAx4oJIa6GqYw0'
b'17WMuuViSgjzkzKclItoSaFlKAtVa2NB0uDgiqlFzvqyhNVo/0l3lPOeXivTNCSc469ueoERVnXTWzbjkoq9hR5T26iS0i6z5n1h'
b'ESlIKi4BRVUsc1mN/qaqY6mK8qjbXQGjEpey0sPKvKRlrLHZjBtK8Ybp15OKa7kiksrEkDSZLSuEoDQtUXnMuVsbxi6dXX9FWQ0P'
b'Cz9NM7W07I6j7NwHpW0xvk3zyg8GaadVDjHHLWZjBzVxucRWAD1IGAS7nxZsZVWNldANcbmoEDSyaV2zOh7FsnA5EoRH8VjEH4wf'
b'WjGEVP/dv5YerRn7bs1UbF+SCzVNq6CRHWaMopnrf7XyUQWK7W3eu02eMGhaJPi1x+aRX62EZjLLwyiBKG6hWQ0TDZZFucVGPng/'
b'ZYEYV5CkqscVRF18Y4TA6lRlbFBLoS2GtsKzYIltL1fFx6wqTH4HWx2yzcwLT/3EkqkoLaqWpZSEtGVL28jr4ZhwX9f7wJGmAvSu'
b'rNfFHsakAunAJl7tCZkUQ4+svdRUzZaQOCw3B4/GEfcOrG2M1TSrsj3RJa5jtbDi+s/r6+LckQ+Fn3daRN3EumpNHGy7MPsQ238t'
b'EWa475XDl1OWuFg4gOtsmCOe6wxnsD0gxWmqForisK65SK+2xWRI3BPbiJdYPBgSQ3sta8Wzf8pe8SYM4ptqKxAVd5NXScsKb1lg'
b'Q+0yY9ybbsa1mSWtu4nmXM07hroDilWlMLF/fLee7OKApXKQjDVRLSbpv1CLSagrhswTnoyrknbaeOvC4ouzsYPVO1vazXRMcnte'
b'CKQY0FjG276loS3hepV8hFi6dbmENVKv3peBCc8mNUJA/RHGCStf4BbFIvWPsrhY55hipwpgvAN6ODZ7EXW6tKSh7PA7TCuqejz+'
b'5lr1lIr1Tgdzict0moqMKfZEq6ZZCaykQ7WJktrCNIVXlA46jUxhllD+DROa14NUwaJIzRcHoWQrDMSTPW3STZi99HayL+FKlZa0'
b'mNHIpNllA4rio03jy2HXpi0sJO6SMNvHFZdnlx+d1DrB2mpKOrrsXLI+WO9dSmdp0Vg/2F86f0uLrWcsibzoXKeVHYuh9aJ4TXoA'
b'OTmx5+YOmzH1d8XjYv1LmneUDrfMJS6rjJOJyW1eYmg3KzBIg3kH2WCM1RVG7Lms90sdfuxQ6XI80tDKcimxJI+EKJvwF7eNeCwo'
b'jlY1Ylp+3NQIdb8gGm6iOpC4tfU5uogdq4mL1XFLmlsdW2oranD79xDXvVIs70xS8XhTyBKguiFi20Wm0JHyNjZKuaoLU1huVNog'
b'q8g303Fn3i2mlAar7WaoFX/q9eqgiK93lGq73j8J9nZMlZno69O2aqw8+rTLw2ViRQYkXiuZTA4xrLXRVxDcpDSmJC19L8TOtiRr'
b'cYVlvTKCLx88l6c1GBULbtBWJBlauihzcUOII6qoLq+tDaYruqnqS2EJbc88zCGo1pJ7e1eVkdJFl9M6o5gqoSCnjLBqCgGlTakE'
b'VbH9VbadC20y/HmvLioTlQDQU5x7kcheIcsC8iStFy1F43mkDNYOZ26LINOsUYqxOhflumWVRyFllixfmOuO84jtQBavjmSqTJPM'
b'6ht0tuO8fQ3xkfZLxviPZHlX9Wa6mEg2SLNt11VQdX9xf1rmPssv1OSVKYqtWbWZYspdbutiXo2sHj3MmsjUaaT2ZJZJJ8aeCyPq'
b'a26TL5lkisx/sIITWkpTaWdM9LVCp6BMuabintQs55elKV0F9pFcrvadKcQNapVOjLNYZUulrmz9OuhduoRSAUw456qBgfE7rYqo'
b'z7aLzagcNxO29UjSZbJ+qC1ag2K9yZQuCGHuVi/Guoqu6+mrLOpFlupgd3GNi6vRaqXYELPJlcnbwDI7WUvUcH3ayLEqcMhORbJ+'
b'YuKHVsWZSpCT1Y7GNK3sqIqtJKvSg3fvKpaazG3SxzDKvKIMGSqgYildRVVddKdsk8ISnLplzLCmbHWbLWqyO9WTjebJXLIsMk7I'
b'upWSFtWMY6WRPTM3KxGSTDaYAtEqieYniaLvY4nWKhqjbLArQlnJdJra6LqvCh23/bNMzVHT8XA98WTyBxsrGA2I/tpB+lCm+Fno'
b'Va9qKgdJpQSzXUJ9E6bh2c3DN43jgrxjvB7MhylhikvY7KDlh0pBFG8keVmLlF+PrAMmLFfNGHYy47VVuTS7pJ3xIRUO04+brmWi'
b'dlF8tRbQk5D2zRJa+RxXmXhxWb4z9kiyRAS63ym0aiQuUrZJ1iM1kk5u4VBZP4VrM9DHXNRdg06VXTnGw1XCcRWJqdFWViEirvdV'
b'Xso/mMFhelqD9YYslnCrPQdF2spnmZYwqONwldW/ZKvzXzbaYB4rsP8LVzLumlT2UcOEEMnMT6ojqZOckzmfc/YtY+RUMqvc43E2'
b'8afEl/G61C3DSaFjrxtfp6rTmFr2EkGM1YOpYm1oHF3LZZ+ilRVQiQky6ftkpd5vsn0AB6ZvJ9UVxiVLrEMymZWHSy2nus/8LaPf'
b'tIOfnH6D99IqNGZGIu7wF/NC0roMWMMaRHELvSTvq6qqF6yq+6y+OvFQiEOF5d1cfVlJ8tPOmzCTHfO6/0V2SHdQlwpBIQ4RnUFz'
b'tcDQwFFtaZdmFgaFM9siZj/cvmriuv00+3/s+rfCEyKITanovlt/IXlbKRTfi9WrMV87KgTLlJpufmdK8U65i1gxG8N6lwz8GhcV'
b'PXXTFgClbJa7pEZHykfAoagHE6l2vYRpPVdLayi5i4JO4aT0x7rr06vRrklqfg291sCum38Ywp1jv8HOiLSEK/dWrzUz6AIhsybT'
b'FiZRZFI5Mp4EkVmEqHOABeR7No6uoC81h6XESjikVfNeivESzmojC6vc9hMlu8AYz9gfv1N/4CqZi0KNSwe3iur15MruW6gaQF7i'
b'abVzVCFAZC0U76cgzVYyBTNMpiICRhxoOHM5tVXYJq/d1A00FnOQqOYZcOAtYlzfkuVU7GZZRSMknxKjM1bcmFfnU5ZoUGYRstUj'
b'NFMxmSvNevcNrX/JrI0Yy3CqusOV3aqHjHUvtYbTh1rte0hxC5nVO602P93GhavNz2CfIsqgws3dTE7VUkqBDWXLpBLqjF0pym0V'
b'e4gho/TdmpCERdGEtdgjit9jD2Vy1e5CyERBG7u4KtU2KJcFMFZVsKSldZNSrd9PgJWgqzIw/JN2Oz3GL6d1HoqWDjBYfhOthpO6'
b'xVx5412cGcujsv1DJjXKGOp80Tx3uleMIE+OXlNS6ZWBmaDUmMquS2U7LctyClZFSsLly6QnkGKRhi+vEes1+1weKbyran4gnoJN'
b'tDPNtOK8aIlx0KTlcBQf3CI7ZlXw8qTBsp47lIJjeOdHkchie9JYAFKMUyzC8jW3PwkIlrE36Na2SBrFc/ExibelLSm99tGkZXv6'
b'ylClf1ninsoWT+jNCwOvsm+QOZP5FlW7X7f9Az1muzjz6gyzxNu5SFbNdGHHud2n80LupWznabQcfntqcg7I88n4/n483HQ8iSTO'
b'rW3k0ljpIjGODHOIUlxqWl7V2svY4gDLIZuY9ckbm5y9SwwT1bzrpSsSN00Mw2mFaTqJ7nLe4r7oBplZJnoj8S1W0ywlzsGeu6o+'
b'ZWwQJiCuJykWUqZ4GrEtxe3qZyAqyrz+nB0pLaTFK+oTyiw43Glxf99F2UU/c7v+dLI+z/VlVnOwIs5K8xHreNxfhiXNa4XUakW8'
b'eoq+1gc7v/S1UHNYmXNkc7QkGBPXTaOK9dN2jDDvHL6aLTBqwisVEF+tbnbwqnqz5aFfLvCkw7qPLQ5xM4RDGavLI80Acb/E2dIV'
b'KV682LzBjPKzqb7OfIQSG5mrNINhDk2yR0Y18uL2b9GKASQOTa4sxWyjbRi6gZO9f+X0GHGSxFFJpBKv2uahjt32JBbHXwzfFOtd'
b'V3mqFoa6VZivWxmx9qIkznFucRz7QOyhy7fEAzHnOS+xDmsTrwBooHdJtoFO1TGXp5qlGmPFfMhpMi9pn3kRBe/6mUaHHjUoS22v'
b'+x5h3tKwywFHWl3SgldqBE51USaqf6p42tU/leHpdb0lkUUydmRKuK7GhuNPukHK8bpWzUiYwTwoupInuUXoWjJi/93tc5jMal11'
b'nbNgRUVqeSsHTLbnuJxNJ5ESQbZr2Zh9VZl2sRFJKWHN35Z18uqLMPdbdzHbBC/U6DFNn2kmMso904T0C9A7TRNirTtJ7NR6wip5'
b'TcZUNzXTTekiTk3WPSLJPWEliioq0pehlM3P9RKHlLa4KGJxkllJ4ZCbVARRZGUlKfBq2U0Ke5WGiHgxWKoWxdCpa7zEVpQUZdz1'
b'RQVLloG0xdF4VllcukrzomKS4gkVjUufG4NJc1tsUZwmBvhoNyz1Ags9S1zUiE/ial5kVhgyJ3xHn6CilyXeigHFizSl0Z3YZEhE'
b'poNn62slMT/yEjMPaYmZCFWMCC5fIgX0KErDdD6Jo3HzdbGgrD9FYh3LEn//3Fy0f8rPsyxoiYOxR2OL4dS3elt29mlGEq0Qdvn/'
b'bJ1Xsuw6rkQntO8NejP/iT2mAVTd/f5OrKOtkqFIkAQye5zkPbUlUXUoq/FC0EVc2iNCpu89r23aIBhICsM3Pjpsb0lW5ND0k8tA'
b'oK1xbQGqy1VLWAv78I3TsgMrIY24C3v7VDU9yIy1EMbk8z46QbNBzwuksESH1f6zKMoadC6GrGczfDtBGzNuD23cu55xodj/klz8'
b'63+kbivM3hR4aUcIePXGjhrr/jEBWC6ulaByKSrEAj4YjvTo0fzGhzmkEcvgjvhwYx7vbx/F34FX4B2/aOlBNIElQ5XFVFVVlW3k'
b'BWv7FrhDjkUNEfIRM868WDhBVcnXkHTVLPcXnpz+bCsWQHjM+7RXOf9LHkW8aIjcF5XG78JZemj1rjehTryZTyCsWBn4dSBzC1+n'
b'VhAr14H4ajtoo38pNTqm7jBB+EroGTMDl3cWrtJJhbWwTD/pkNQxny8jaOJmGWXkyiu9iviF08t4XvWQUKVuECCzfLEdk4FRYmR8'
b'TmKlIkpxumnTjY/k9dzXuGt7DLiWXkOIGg3QGLWwPhr+IsIs+VlWsx5bnxdxu1KVbVDjk0AC1d1Wt3TzGxElCgDcLStLLE2Cc7h4'
b'fKzofBRtAE9I/gYuNyrj3w1L0hlLlFsqBMAL+VvGSih/E19EMm3ndetzIm6tBvb0+XDlvn2tJ+mcO5uaNXIQ563OlRVs3AypXxIz'
b'54u0K98cer+3cdbTMFMczaLBwCzdJO4qCYUg9rjHQTuk/nrSWSNonx7BKSAibdrFzDapggwq4nCrkyvpVjsZ/MgoVsryCpU1QtcD'
b'uc/MYxgY/U9oo7y3xkB1qXzhWNnjRZcSuUakKlOVhT3uK81afMsvIFvWf0bLMH5xijoY9GNd2vQ4elpLpHEpnrPdxe1VySGdQiHd'
b'rm6ghEob8PsSmvuMrmkPT9ImR1dkg1sIHbRLZJX0U9suVspe1HU8LfHlILiYujtDshvCnz66H79J3mRlBy2svpUJEYupMahbqwr1'
b'iWvbH96hmMIM5ngkwz9JyZ01vid1/XJ2v3GPEIYIOj885bnBF3zYiPGC0b2dwFdTLWJLSg2ubDbj1y4slI1aCqbdkJ4aajfYq6tq'
b'UsfJycRr7MTHijmI42kKiea6Ye8X+BYOhygoKa1Fm19tsHNFP2ZFcfrWVHYNnCEctW2UnE1OW/DtDbsSLlZsMRyirHvxEzlYs6ru'
b'LXtT0R36EVSOuNeBVVb2UVUGBVBJqVIPVo+23HMhs6FGr1i4xsRT176jN+cGlTAS56LHRemaO3ls7sSQtQ4zVhi/Hm1Hsu+f7tAQ'
b'kt4VR9+6qiPsEF3i0YPZ1Byylr5InhvzZ+EXx3Bc5pXMUS2LvzXaLJZh9mnvh+LkG2LZBRF3hxiITnlmfKbVZY7EyMg1rpr1IRBY'
b'2KTV11ssdgV6urK7OFz2CCZ2Y7Uvg4mrWR9xlfg4laulEa7walSncRWkJCcukfRVunWdWFWzi8NjSCPUxFIwB95W7kIZ0GVuIUKj'
b'HZEiKRcMFDFlLPYu+4uuZJPHgO5wvZoh2ntoxxj+nBHntZZHl63ZAoLFo80hBJydK/OSgNGXNGkc0wR39500bO0PRdLIXrmmozi8'
b'ho9fHApdXEW8u3tOATo6A3Rk6EsmZsl/8orCRinpm5CJImLqEXTjehiKv3hoxrGvCbMSd1LKf0TY/ubRQ7R6kALtZ/tY7MZH4P/m'
b'TVsh/lwJL7OWAZc8XkA3VR0Z4jfta5Feqrgz8O+eI3Df/4reaLGYpxRuHYEOT3WQnjenjayQzH6TXixYYU5TWk7O0Ei7J0Dxgim3'
b'xO8GtJfEb4Dh8izTfZQmT9wV9gN3eWFx8kgpv38skVY/ej1HgDTvyQno/SZzRxpNxp4jvF49f7EdiZlrRjjyZoZKPzGtXN/dbCrw'
b'cTrgPMxF01RpJGxuAEmCCdWCkzoC+IBf+DyrJ9mjst4BHd3rcMeOiToKyhwpHzU5zvaxOSWM+Xu3kcHrcbsj5apXAPpm0LdGH4o4'
b'VPYGWLDU8jbc9yQtS9rUCxBLMXh2miMpLQtlfSq5ImbRgLHaLgTNC6fI3JRVlybIJTLRuy2J3qcCo1u5C5sYeQaJ70xZdSU4XaqA'
b'7XQ3kDMU6bS6Owsj/YNHMz3CrZkoaQsnBOhC+vZ60XIa8ZQOB6hUZqAE34bXWy8Hq5l4MDKQyZlyHZBU1nb4mLyph3JliL3QCTwk'
b'gn+h2C15/cVMOGWsXO4QK9ikXpHdDejrtxwN99fKPjyChnLylXmVAxr4B+/EDvGAZYEzmOzNtQSI6s0mJ7eBLsELPHWzzXZnWgwI'
b'CwBTu3pVi/PCdpMYKQV3xpb+GMu5t5ArHaYIl7XOCfHW5VO80JbF6JwYOeeFeBefGdZy19eBVeCq60B64Ui84vL69BNhnnvnaAWh'
b'1jvOTrzZWRBHNglVdtisK7eGpFItC0d2ZlTrU0EyHutq2uKhXadcw/Bq6uQcEu+mOScT7/f11QoINye5243kfQnhutO6xGtpRTCG'
b'PHDuvzaVnBTc39pUYjXtjAY/uFup767tdARpVCsmvq9xn/zulGSPtct+wpqkbHueQPJknxNfPzYr/YtVOjDoQt4cqfhDeNNahsgT'
b'cWylNQBiqBctySIFmKV5qrM/SA9RejU2yRitQ8G3KeVElOEmdX1dCANalYZcaerV8liW9g8mhsehC7s6D7Yfm21E040q/yrSiBP0'
b'w3eLqpxTvhKtxeUBULursoNkOivmDdtbZqCrsZgHCs2qDVZVKNegRmcwGRTuI110SJnnUIV/otskjafAJaMW1BU1HYXkLKhAtkmx'
b'HSvo4OIRrsEq4JD5OnaFon2D2Yse0LFB8XcUl2kgHf/60bywqMT9FuS8x/3e8LIdmzN/0naCvt/FK8YZ+vci3o2ZQoNgmL57HLra'
b'923XfD3UehhV+jUJIYnGpjAsvoaMlIU1HeiH3n3C6n28Brf/BoqBw1t1YFf+hTeDc7AZ7vGQLXyQ7XIOw96xqjSw8a39TeTDbGx7'
b'gkXNQ6NI9AsnB16QpEEBX5DxHgpqLCWnQF/XCVGcQQ8/3RBqIJB9C+m1NaQPKIjSQUBVpkAHG9W3f7Lj0BkrC4bgjo4i4DC0RXCK'
b'YhUWsLpKB/CNooIjIFTCmHAKb0LF/oQTBe9yfvXGPeJ9LH82+uzk1n/FhAtw32sJP2jjIQO6UvNfa26AE9uShPZgwnZmw3QCeqVv'
b'kNoB2QHQrel8e1m7yRQAmtKx7YW8LTpKnyX7FCjEvfDw8Ej4xYZs3JszywZ+3mHhN2hbHRsNFFVaE1IFhVAyOK9ls9K664ck10WI'
b'VC1B6cZdKrpVGSe8+XIPCPU2wd5CTA7qLHzp/Q250k5skAK+lOvrygyjmhwstCG3h008/jV6ZmqtV+o2aA+vS6i10/N7SbUJf45M'
b'z/VHJSrJ3RNu6g+iuFqSxvzx9uYegNOyLYQbCZadG0kzr71DKAT6uB4+CfE9ENrHhLe++9WrrDMe28T9oG78DQYjxPoKjKogl7hV'
b'386X9sIDqduv9jWExvdD6S7pcyL1YpzOc+JxRDOEgG1Hi3vvfkUrZtlY47lH7Buj2I+ytGfHt9LQ0+JbeVdb4vsbHWpZGES39hFZ'
b'Vte6Pt5dru21KUt72MX0vfZJiC0dwHPiQNjDbfdFNRhSp8maNgwPhXBhBolupyuqIKSdIuDQZJMdVFuVnVZvLnAFRNGpoPNfqFA6'
b'B9nrRWPXHvN0/bWkTphWw01WlBlbWJKy4zB0BiweBpCwOLFLMFgWrZ69Uahu8hZfF+kkm+Gk7cEMqBK99QsL9IBmGQlR28VeFD6I'
b'KyFKqAHf/yp02JLZ2I2Z99Myh3gcHYn3b9BRfhUq6way9ZjvwhkGGQwl/uj6V40qdQGhw1DV0MD6C73peyCn2A3ZNtrzQZWzzx4M'
b'mt9gL+5bwdjuMdWSyaWOg78qIJbD40dQ/s/U3qvkUsJKtQYkQpzvEuH6VmnX1+OvX6ervP0Xpcy45dcmlCSPuHrmzWB3X/m+I38c'
b'rip/lJ7Kn2kQmYYDxJKTEtibxPJZX/grh8wkCvv+DtUcXW/XD5OsEKe+YSfqWTu37pCDVZG7TklhT1Qp04/3W72fj0iHQvlz2Yiw'
b'MAxpFPec9p7Dlj58ty8+7rGH5aUBkf1MIeyWqFP8vtnikwj1FFTq1by/IasJW74XRfm9h4r3696hjwFN56vCt0UF2kPN6EZ94xr0'
b'VEpzQyrTe46NDonI0ZYCqtbQaelM15TGlTxtTSBflz0Y/vta8Zv2eKg1p19aVZj9bhxZppS0x1qmNrMbS9iqTgDRgWv6eqeqK7gh'
b'XA0KW3jTnqv1A8LBSAly4yZD7nZQa7xjXYGtlk4D3skadLKj68PkHVavyO9NzXDuj0tYg/Q2+DmAusgOS45I3EbNCF+rnjiEEjA1'
b'JkWOSOzwbPkW8R6dnYBrqEUX1iQrxHvgNh2va1kQHH81sAqCZ7BhuGGKOkI9L+TXh34/pPz1vJot7RePoFQ/0ouncw1ofkCrK7SE'
b'cHltlRUUakqvvdeEqCiuMq3wJTDL/Y1HyBWLRWvB1zUSSlcFLXlfOTs0u6uIIZ2GadvezsZeHNbAkJPTVPOzuKx02IiwazGDTew2'
b'k3UtjCNds6Hei8lVbhdQEu9bFkPvGbSAfVqR/P20pNxxKkjzsEzBbwQ7mm+mxK4QLyFzfZlEja6hOp1YcN5fuNk7HFkZwcZ5OfsG'
b'RnlDGumqXWWyEly5cGOuf9uqdNs0J8EDUlLx4kcn15D3fnQkYjjMWyvVgJVZ0xjoVlrVvPHeOcn8dBq9zGDyc/znUEKlDr0nzmR9'
b'yQitutHixydrGOigrPYJONANEHYbPyNqqSjsrzSHUBiLG3qjDe/8yOdu01ajytgp3g9hm35EtbV4bpsSgVhQ7JH/3Ck62AU1kPOx'
b'4zPg67XcqGA4Ws2h3llvTeZVbyDXq+RLR1ooxiVJl5C9mZzGKhT8R4sp0LisNFXr0YxQc8V2tOYKRhsTpinY7aNhha7VKIDZbsFv'
b'3Nq8xeYtfSonzCrWtDIKuKgeQMfbcpMhtxH/oHEAx6+ttFAUwiHqUNsSpSkIqXSaoNS+Nq23ijZSblIIzYta35p1b8hQP/wWa0/4'
b'njLh0MrRLtSgeY8J2oiOgMiQrkamgs2NVBB0sX+bMmXO8gBEgLupRmM9fQT+KI7k7+mC5FjwxgVC5W9tZvgg2WLSvWJGgvzEgAjY'
b'YzcQXx7NMzeVu0r8OJIb+OOQ/mm+9jdhGrz20z35Kfire3nnPXYADtqcyhVlWxrPnraDBS2lKqCAlcjrrdFTtFQBX9z+pqcMLR6Q'
b'aiM1fLX6NyuCpoMkLDbVZ+BQiymX/cIIJ9JjASMDZdCT771m1L4ffx+ACFAlHq8KM8I3VF+IumMy2wJufHOAQ5NuwA4pMehZOwGL'
b'TH+LAou4HmQ+HIjZ3+7UQECschI2x4ES55a12JKr5aaaMdQdaAEYp2Sp5qUUPnRM45RIRfmjarSspXg5SH3hdW9PG1nFBmsa3Hbv'
b'cddYwOPzgaSN/rrTWXfhmb95qnpJQpQzE+4aHW+BDfrf5F6XCzqwgABZNDwTbMzxTWpBBoo9EFSCTHws3ZSDAIVqTOUEnHSSg46g'
b'9IXJuPw35TKdB1KFmzKE1YpKaEpIwWBC6ckJ3IEfA+TWEX0lvFAg0AZqiVWn1t+V/EGJLnOvqb317h7wyHMSEP5dhK3XOPC14i4k'
b'CdrDMBCh2VLHH1OwIs1JQG04IMUbywEHF4R1zW1YsUFNuM+JI+k6SBYTRZQPv5GVrHthDe4UWGAiHCNkhcqEPe366oAJX3vQfWuj'
b'iexiYZEsFtZQS1OHnsWSTtqh/OSc768Hb2cmxP4JobUzusrU5p9UN3O1Ey4oYlolwfrlQtREwU4taIhdPF/cvzZNoJHR0Ij+uPun'
b'jAzCitZuqHIChGy89Ikpl8pWCKHITNhdXlFZ6McLun7mYHiugs73HzS0QUkTlidK/SDSVQCb/IOgWrZVNU7vkdT2g2VlFbRAOopl'
b'F8qSsbBZFdoKosyCUFs9F1JCsLT6azBd3FLnBGRlDaEV3xaVty6XeJDBVwO+cZQQq1MJJ8dr5BdOi9gOyrlQhu1NqFswKIgTHu0V'
b'Em50e1xBnZJCxdZuoSnUzP5IEr1IFa3MIJEQ4OLSQr+CI8/55sJFP/Taa/z6phMy4Atxp8Vd6RrMm7TcKdjhNB1QBU/Qj+10sOdN'
b'qpMgZAYs4fIpsYFC+zD+jvV7sXgG0XVekeqmAcek0c9kNWkPuCBeUalFO+LPDw0KYfNUih8x9A+gf1W5ZStphkWzEIyhg/ttK2FH'
b'TIQl6XgbB8tDXHxssh0kgjIIlynvGfHHjQ4RgLtZ8li2wcMLmifgmzXrnC+clEYg/NVLqzwnSupOQOQtK4S2eu2i1ARQ8a7spS/q'
b'1fxmW5OY1qY0PWIJcY3bvo0eUpiqKH8LSsUXVpJY8xjabCLrXPJAsYMEjZH9g8QyrLXJJZSMFaJclJO5APWoUePQXBFOglptMq0B'
b'3IN5ExKJkaQ92seMlBRsqwnuq2DJq0qXjXjBCEd4Sl7kYOsP4gw4Mq76cvkXdRjYMmm+6vczCAgxg0kJ54PH+cdSNWnL4LFuBs7U'
b'cR81IQqLCS0lCijDrRdotJWodbHW8oTQNODjL8p+F+y0L0N9jZRH2EawvYjXXK3sA7hlAIak/fgZTKN04PhaN4xXrqCy9wk7Rao7'
b'F4uzLXY1xeJUQTLWTgJebQEIyoAP+z8z2mfd7NLgdt/LBzu98rBe2eJ3UDetlf2u7HXBqXNOq0gRosnpOyrfnw9/cFu5vWR9aM75'
b'pv3ZwGvX14FSu+gAoIbNr/pFJdFTYGmCnSTq8LJPKdjqxa5/NMrF+tLDI9/L6SGTDZkgdfClnVDAxhqFurkXcUYXDZFO/bkFQwRR'
b'0iHYst+GKYJgm9lFrzvE6s0eGlYhhFPzGXXwGG0JT/74DpVP9PQ5FBRoUPrPc8yhGADg8SsfdOCaZjfYoh4oblYbioTzLMPac8Bq'
b'UM0ijJEAsOp+4knASntbh/TED2Ps0GBVq1sqDV761COPoQGj7/Fr2C1G5DesaKsLVkwtIf0fAR05LPbUg3qnL3ZtNWHR/lckGXLo'
b'bxNaCTQ+URdG46Qu06Y+WmqobjQyWXWtEZKbcAjcDNjGcQ0mljAQ+aM1QO86gib4u/6xbPmsDMTomq2QTcWaCNkg0cMyOkniM9yD'
b'Dtgf21Jx3gCkUqFZsKi84jCZSrsK0VGxnxEohRAES8+wFGklinQ/WFlIDthSqbOgpyN0ZhDhcUC9Zv5OgSGZoCZCCp6x2UVYvblE'
b'mZVNeDycCPLWXf2SQTpnCMyOmhm5L2y1GZ4M8csxtCotlZ6Qpy2444cwdRKEQF/CMfXnd9acYLwHrlsvre+EkIsVvDMnLRsvmK6F'
b'K/asUBTLOUKdUr8/rrzTJKGWnNe9x6h5x1on53DIohyarmmxS3B4sne0GUo4kTU1uYOzk8GVkmx+p+xbCxyrSRhBEDZ8hK3lKSsq'
b'pyaFDlpL+Dplwd7izyu0tTlRnbd8sECeB3CXOCecnw5ht4of4RxU+4ZMbx5ZKpQU6OQ+e6YoIP2fsJ3IUcBmBqfJ2BbSQyp0c7qY'
b'VN/b9esVUtuYfyITFYIwhFhyQVAOFaSlrhQQ0pcT8I0bMyDkwCv+HII9PSHqDgmXMlRaYTj8IDaDekvIug3C4zuCMjiKjCZH3J53'
b'1KAKPeUGnBP/geRk3PvCHNQOSkwwZIUt5D9PWCXRBn5Y8l7rQC+6onwlkpX6YitNfDGwyYCCmqU++WB2mqT90FtIiB94bYsw1CEn'
b'RWjjvdiGVZ/ymdo38GTmFOi5NQ/GJOTaqur0dOqB8bc8ute6O319sBoll7V1pEIt/KZHQ47euAXhw1VeHE1rjbsDL+oXLS6zzREG'
b'Q2+ARC2gS3zuh6nDR3yHzYug0Ua51c00pt4+LN8hYE3OaHV0mOXzz0YgvezxBLzRoQpvh8RISaC61j+bwuH7Bw9UoCAhraiK6mFq'
b'ffEklD+x6QAxLDyElZ8IRXrGTZ2Jz8dRonCl9hTx9SujXwGrcpBd617XGMEe8ZUwxcOHJc5wloK4Th898UblAulxgL8uS4nlZPV6'
b'Ub9JYrrIE0vtA3497A23kuzDDoacE1zh2W0FsbjWVWxElR5SCB4v8jpwKUjpq3E7bwrPZHBo8q4w5kIFL7OcYQjUqx8VpJ6xQaYH'
b'e8Lxi9ufaFR4ObCoyTfcsIyENzyKwnc1E+bBoJm835tfW5u4vI2ViJ82PCjseWj3+oObm/abuNqyCnjos1FVTP9wCdp9J/hqOp22'
b'8NVoWdRUYkegOzyymOlhuuIqWCUUdJ6Wp8BKpzzpkJWZXykSGKtxfrwIxk8LH4xhUxBipd0qiaonHqxypflitdER8Iuc5LEBq4/v'
b'3JWiaIu756t9WAqowPGLg0U77uVuWH0RY4tOeLpZNwpzF3d+SKb5cPHBkMsKh7Eq6XO47nbt0RA3JgABI2dohLkXFoiVSotNje7P'
b'V7yVGlwi2eTwwZm2kRqaa5nvGqZcc4eZ1sEbkrAGas6Vgx5cZlrIalAWB/laykM/2ArWLMt8JdaeADGctXh6zGWlTG8uyR3y2fL4'
b'Vlj1Db6KCl7NVXQHXjUwVrgEb9SOgg/2LufjtJIQX/HY6DRATZqjYraP05VIePoqsSNCjd960NrOSTyUxA08u88B1YLGjGDWsUtM'
b'UbwPpqSTa+mwVlpQdHG4BZz6cZhuJPe4hGcw2A1RmNWTXvHudGZkOqmKyudRASgKf7oS53U9dcblvNnGzLuqVYejvFPpC3w0rz/d'
b'8cia5EfIX2BJEVs84nriRVW4GOpFQQ8hX2w/Xe0JknJKulC7PJLehdrL+Wk467jhoP0punLDaauGudyoPa4GCu4ugENFr8cFyB1u'
b'VtjCgvXNAnZwGKJP8xm+Zwfp7RNZpixmRBIjo63FKom1hd+jjJcyKFZuDd06pgdj2rVPvSzMxuryfhwMU9uoO0oGJbBIzL0HK2F4'
b'arAaLj9+dlWtaxGzR6RgELaoU8MDSw8spUGd71LlOrHLsRfl1/mTuK4SP3nfbczEu7oau1A9VIbpHEv5ZCq6EJXOkUIgMGn4nVd5'
b'XAKjdKgGZspW4BZG6igVFG1nf67rZ8apX6PS/vqhvwR1kSqWQ537QkzhC2HlF8PQHStOQ/hNUGw/zm2mewI3V6cursjzSgaH75YY'
b'+XrCSxI3a6vEy6Wl8POogUMRAFiZgAv+kZ19HvVL+nAdeWMqygmskeIFLZD5lJQKVJdciAXMCj/Srm1zZggtK5Jgsuo9euCxjwvC'
b'IsN4ydaZnebCrO24BPzh4aJk1D9EdTSEniikQrxu1jufwpskni70Y+VAj/ogupkF7vJmBF6aExIXlRlD/kuKCqCYUhLjmtQBEneL'
b'KQG7DBG4UFOEuGudC7XeaK0+CeSqT+CeR2O/KMrLsU3dhZERdAK/ydwI7Aw4zD0Ov+132a8/1WPlTKWqGOYiOYYh60RKxJKe9mEu'
b'Jy+b+EUhVfg9PWUWMZDazecuTdNC4dtXYInc6Cf1goklSCl8403CFj3vxh6uCP+6NiSE2x2B5XpEvF3nzoAzH9TeayQt+bSbzJKx'
b'fry0cSt89aSI2/neTUssxS1iC9oJz3y/jNX5DqY6ZOF7VuKRrWH0knidPIltpYmdWAZ8yozXjsScxO0mnnlurFG4SUHB9STu0S7v'
b'C46yba/VfSXYAs0v4c0xfO9h7I7PqZTGuA2vzDmNpHLFIJUiG789bj8TD1xqYhlaEMuEmHirNhz47syCPHutFfiuPPfdza142ucC'
b'+BbrL8jdJE7yZn0tegFraIK2/K5nX86ahPDQrS6+PjYRIK6uGS9cGw7qp8o+T7K6wnPEOZy7uSmy1ywdAzfEFV3rlQosk+VkMMD+'
b'+UhUANH4/vr4a7kRrFVLrpADxbbwCQIwt0qMNoeTI442xaXhB6XH63h8a07r5GC4xxZFIu03dPLFcDBcWnxD5SuSS3khTJZvO/Cp'
b'GtuZyH6vC2KhOtMk2M8tUoZKxHY118qKClSxkDDkJgBhJpfmEdNsRFhLoCigezcj/wKIsWnVTri1D3fX4DGt90FctryLRau8Doh3'
b'izq+diQUiG/TdXzEjnFxdFTKbvk26gevgglRiaqQzhsFrWNI+xNKpEueNsRd3yOxXsLkKoJUSC53DFrScmdQeQfMJsfsrYeKJJcR'
b'uFP2jLgcVzY2JEvYuGE6H1xUdeHEkjkal34OwxJkSNHugZe8f4hlAPWmdZS+c01338qJEZZ3DbESWwdWM3qMp3hMN+mqLbByQaEp'
b'/oYGYqT9xoUAN/kNA1clMKGg9c2nGI+3CieeEuWvCByvsRMBB1fFaAeGotMLfZrAvQf1qjrkxVGNTMwaVhXnAm+1YGKVC0Lk+j0E'
b'XPYulJ4J6evNGhrS7r/fFPLEn/du0XTRm9SK+3BWVsU/8FBmvfH6sMXcS3qRVD5xF+AWVirPwMci8QXGfCuOnm4HxPSuF5YLDh/o'
b'ovgUH2gpH+Uig2hVbTTLsFTJClxDAx54JNXCK1+sfHqZCO66K+P14Z2t40UWNbCcg41v4C3pATQxvE4PpC9U3t3NFIos3c202t/g'
b'YjG6xydQrD/KDwYmaTZAsdMYPzo8Y310kHXd8eXOorphiCkX9xXIuVxStEWi4p7Rg0CwWhS7+Nk59aK+c2PTLYuMF+T2A7ujRW+4'
b'JfuG3rDoSbFLdcE+6jSU58heWepGFysKytZ4nzIENKqXN64ib1LKu3OGDV9FzVE7Tw3vZshl7qnMYdFhfWRkEFEEvFOHEX11w86E'
b'UsNEKUQLaBnyjhkPlW83u7yVEHk+opMTjo5mXylZy7rm/sGCRSxArSR1DGGN/p/Y5WCzEOPXxjIYKcijSG7QpRi7i3ZAIWSUzN1F'
b'adKjBhKKJvQdaCrFFCx0VGZmWg1YGDZj20YTRcNNMwKs58UPrUF3OfR5WhYSbHyiuF1pmMsyEyu5VAloLeGi4gUqduf1bb7WzOgS'
b'CWFrJNTCAJbnSjc8l8t/DGROQIiREh6YRRNeLvYdmIAfJaGTwbQUaDMUfJE98sX+pD/LNTShyUoWJspPt5mOhU4lmujtdHq6TqWP'
b'tGrZeS6IH9VmHru9AE4WygJKcRi693TAHczPCH+aN9afJqidwz6YJorkd+oMtJ4Q26uCp9qXAHsIytYqSqIQPDeg2GLOAhNAXuig'
b'gYGQBQKEemRYyKdf0JGhS7ALpz5uMOo5Hs1h4Y8DA+x0YihYIGE6jwxtwDqke8GmhO3p4oAq/AuJqpmssSYLChhS5AfjRh6K15Ud'
b'QLY66++K56j9Qo8KIzDWdVUDSTZU7DYVqROtzZ/FbEpuNAixsVZesaOuxDpB6D0Rajb9OiQNXMz1G0qwJhxMlwHUCsooTdaxLEl+'
b'o9pOiHQBwrm3vTq4k4OPZBZbddAVYDZB64IUCv6WqdLa3hKi+l9QXePAmmfFPhpLa7VeRNimsg+3Ve8H1ADfvfGHsOH2QWzxEapc'
b'F6N6h3DgH5I+VTlIpgw+JL60cE1BAgE+wReBKd4Be9OZBebJL5j8xMHCRAe5/RAQxvxHqQ9kNAkDK7MFg4iNjhvJLiQG6AasyG5W'
b'zmsfgqzCCLShQAh2ZVEE874Ck6BK59EVTIUzWCGYwxFC53vGtH0nWgUfnww16XkDNYMh16h17dwDhukkPe30kqFth93jPyi6STJo'
b'SNTPTFtNY7GiiaWh70pqoiX7JdTn3nAbKpBaZomVFOIFL4skkEDYw6nnteJ1XQBUR0Ik5xCqbGNgEl4hf4P6IS3gkbGOj0gTJ2gi'
b'H9jxYnlWcaCZCrlCs4V/C+9hqg4XWxhtSq9uFRQ1GwxBVrXbrnlJ/Rn3jZpNV9nu75nRMuzSaWv7eW9oNsB9696TujUVGd+IxLXz'
b'Q1YO3yll4+OdvgBhg82VmjedxV7Yra7RuJDXhQb8hoaVLWlhUAL7GlJH2lGhXepN9roKMm1VqhFiif6x10LDlghr2oNs2X2KSdeT'
b'zIbfYkOXUk7EzxV5Z3/IPpfmlljZQhGTQ2z6EullEBX+Jna+Vn6DSOWgxNOMk71PZg6zPF1DR6rT5d8yE1pp8DW+/YJNk0Kh8ESV'
b'jwl64iO6DQZnhXP7ngwF42CthycT1BE7mVRqxbqPuz9dGGJ5Vl7ckUwf8Atr1L2AwWIBzO7hYoOHHS3IDTqaMHdSux81etnS1MvC'
b'DXZnz82ytZU+kOzjue1AgYlptzTkNSFzjWGYdt45wLxOXCl/y15r1HmdTCt8Y9eKMbAjBv3jurXMa8iQ2gqmSSIHQbgmYx1bijRC'
b'2NiharyCRrA3Y8CHNZey98WQfgimmQmHY4xSCA12a2nchHU/Mgn7a9h+gQXYiwZbstU6WSvJXqNk1vVrgWn61B2STG01yhyqLzFt'
b'DIhhGZxMkbeNoFj9P0v7QpJLh6ftUZesIgMMS76qDnY4s7dYnA6W5TydK/PEtv7ycDbPgOlgsMfsRbNJsVPN5IQEhrkkWNP0Umwf'
b'M470jNTe01D4VjU6OvhD+j+1cOqJMJHiUKxX1UoOo0wITwC+UcImSjCbsdDI+woUbqt4ejARG+YnLeJjlThDn+lkZH0rx1dEdxGV'
b'L9qzIntRhZedmmI0P8coqJJ4wFKZbNHSBZUTmkZpe6pX1JhSQCdBhm9FORWcfDSKfyEPUdWugKfRWAQfys4pVis0yny/WJRIzcnY'
b'YZYV3r99njrdhanxj7DLF4ocr05/jobFX5m94CFBxqhxOvmm4poOHqj/Ub5wUapEbfKgjILKpoteyy4opSNBV+npLZpJiA1V8V77'
b'tK+COf5Q9fO7L63IFklxbkO7LMGpHv5ygFueue/F4tXzdyAzGqzz+RGeZLMNHTjlZ0/4focjO+Lra3iqYUerCjhQLIHV5Nq+I9dk'
b'/IDp4Ap2FBcMG0ivQotEFRWf4nJ7bh9jFAfs3l8qrLeuR7XPwzXwlCHpfBjnKI8CcGCPi+XUUlohg+IiIdymA97hamyVlhId6h2g'
b'CkB7QYUl1pRGwEC7WkJshwC+IOE7sqi4/H0QK845OwMLCsyf/G0kIOEThNBbQmbcVvmE5aUXZCwg+9/VrhgaoK79x5lvc+2/Hoyh'
b'UnMBkfnXEJnIJFcIaSCA0y+RRdSS3oAy9EmI1B7C7bfIUu33HrDUtLWIJsiCMbxjhXKLTkH8caQMSLMp4PyTnoQ2yvDnk9Uwix7a'
b'JyG0UQC7agxfjIkvzeXAqgEhoyYa6aiWKJgUv5Pkwhsota1CxUDYB5Fuq5ajr5jVkhzteoOCFEutotb/QK8Gt3mqUYxh4VjSzReP'
b'OZzkLCoKqujmSJtnyw+TMraW+bM2xihn1BFqvttdy7LVpMgZFLV0BfZFOnyEabQwlAsseqizwkQ5PZwGSU7OM5Hl5ho7UgUhpOpx'
b'oVJxVG4Bu6FlyXTQs1hJdT+5X8iJDHzMMC5b3p6ncXW5QeuMnfUGx43XgLGVr96RdFDySdTbcnC8p9clVagsfwH6Ot0VtIaySGMd'
b'KCgM10It5M0luVDD1C31cW9srL4GRJo2uAAdMOkR3VJSGfRbHKIYmkdQuCfJKcT7/YNFMbxdrLO1ZIMNBG/k6k0yZ4VCKkgI8fcO'
b'CDU5wmkvH54A8RxP8L4Kb/1pOqg7wMMIrfxauQqE8chuznwGi5MoPAMsV+WzheY3n6J3DvQeMHEnha19vMnVqXKDjTfvXEPE6k0v'
b'GumLG9VBNfisDdJDY+8VzfGi8gzNES4S3Q36fWioRkKDrrMFRRKTPwnlW+OTmmia+qQsdQn6huYQaNn5VQ+YOvlbX3oKopwDD45G'
b'37Go2SP1BNUUV0Cqmnz0LK+vQikY+xvbF4piYCXdfSVFLhepFXFN5wpaomdEKclRf1fr19+d6C73yiPRl6tjPSeOfC+nsPJmWOsQ'
b'vTqkfCZ79a3tAMBLf8HK5Zmeo4zqy7ziL1KW4f6G0YNkbcCmpRWNj2Wp5M1hqyDLVjFs7fsNrhTCAVw1zrnolMml1bhyQpXW1dLi'
b'r98ce2nI3Sd/HJZ/GnJ3z7hgNSoDImyt6zvyXMHXXEbCrbXeG+pSZFsHFk1iOGAfjdeQ4j8fG00wHyStthg/IKM34T5aZl42PCjU'
b'sYyYZH5hBXaMBUvGBVh9YDGlvcTEJvsZetbGKZHfKIGYYWEnwqLw7thZhpC15IA1ggWqNSjsOvnTr9vRIs3+QU2x3bupGpcD5xTB'
b'2Wc8M8gliSkvEQEfRif+ypsqlZuQ+mQUwY4Q8sKlW2tLljzqcP+Ssgym7zVCyIu0eMARsR0+javIEK5sJwPQqpvuKk4jQxmcmD00'
b'mBC6pRwExfeTkPMeQJuEICQ+nIkhyHbCCCG7RK4unJoRddH9QNAqwt8+poP58YXjKalzah5Xqx4QCtdGBPis9MPimt1dyJaU3h7M'
b'KcPlYmWhft3JKQO/5CLfyJxcTP9x/eYWyL/6hZ6uSD/nVH0Osw4u8vHKsca+PqgGtOjwrRRJK9X+MaF4aFVGFLnnop5MICd3VPbD'
b'EH+3YhopK+hJVS2PBJIXq+Hp4XUNK3iRVsrngao32nBDgtDgH041NYsWRCYzocogNu0wEMIf5Jxr5UrwhWxkqn/cWPZn0vehpZKk'
b'eghvM7RcDCKGC4sa2MI445jwNcIDWGHxFH9eUKd5GKBJGaaiiSGFGr/eteGGa28U8Dq0azqRXwrVysN7p9ixnx6LNjm23dvtC4LC'
b'8aqXUrdyDiB0/8IEvmvIGksVkBQbPaLw57KKDkpX3hc6+NVa+gWyz3BiBpy2ZqKNKU4AQ+yihWfCjXnagAGN9MI2Sz+w/dIxh6lW'
b'VUWCxHt3YEVPD1qnKHT4o6e1cg0lgIr3CVhkpwEFU9gEDijMHCu8EMIyknAeyYVhyay9Lw5jLXxtWsDxQkDBYolafModqrktd8AI'
b'F5JnqdVpnaXLPqMYzhNitmVhS7jR0miELmqhngShNm8AX1O+w0eqjV0IOSA5h/qfxUdiPXApJsBcK46skHQiXFqqpClkYaBASa4b'
b'AqwFq0uEp5yEE97NgJK3O1zTxD4x3CdLtavlwurbpIbqrctuw4dJMNKordr0JORYBNhU40I4C/VxsbU7QtIavk5UYL2WvAGkWnHn'
b'SFZC6BoS3ZfQItU0gUEWd8c9LpVqAnKJu1OfzNLZrFIqFD96U3xrx2KV1aJPrXZrN8MTAVt7nWsW0qLGyi7Eqv8mLEs1tz/ck2Pt'
b'aaEGf5iNduQx48/fh31WQiTuE7YdjqJQSeCvo2f44DTbPa4d+2q6Ia+iCiJYICzxONAmFtmw3yohhDUBuxxDCaHiRehtJ0GogAC6'
b'p6O+OERT+IKOXWMJ3xSR0I628gnfbAd7yXhcEBU8gFPJoYSoRyXsN1sMtqKOoLKeD3c6ETB0DnN2UT2arQnWPOdrukdwjZtNE500'
b'mUqnyPaYOtDOioK4Ry6fqB2gsb+p0UBjf6OuqogJ6+u3CFcy2GmRoT424RqU+36tNb8+lJd2dTK1ho04lCYo7FOrLOAJIUhMWEYI'
b'ZhdqSZMpqNYHvTf/urjET3BOfvrlRMczkRfFHgqKeCMZgkvC9h044CbbqLOykjXJB23LvhMWJGAxSWnu/Gtsdxr2UPB+87glvcql'
b'UFIQqYqCPbvH++JhQQ/g7DNhWSd44s8LRYz152skrCfOebLH3thuZ+9axk2I5iq4sxunwSPhGC3hjD+flknHAiu0LQBf5zwTQlmO'
b'0KMad2iQudAovF0/OLW6BjXubtgg60Y4PKYS1mq2cqxjYlBnxeLcCccSu6lTXrEVSfjC/5sQBeqEKSlOpzvI87f7DbNvaOcwi2lo'
b'HlmQaUghf6mMAkKLvRK+YGN7NH9x1cBo3vwiiGCQDYY0m4Dv9JsQzqIJi+KD5qURRhI0qkIkUaWSS0hfBkIPc3Jfh0I1C5TnB1Fy'
b'Tqi4nnFMw4aeNlBOMthskF1pIQIiHZkBT1EWqWB701dARHQWUoYvSIV4QYhDSd0aJgPwJx3IakZoddl5Q3sUhZJvoi1tGXbfE2mQ'
b'CMmKNNovVK5rLTp2dGk0g6Idq9QSC9U6tmK8Yu0p3VqkiQJat2s4+1VuNegbGfc0tbgX6KLxOc5btOhF2revbBQ1PVDs98rXGtsS'
b'cQZYBegatjOxLrrY27cKRndTMhXppnU6aJcKGyn3xEinFoxI+3EZ/l7yWSRt3U9nnzXjWBhtHJa4jiUpNtCOMkuwK8tXskPLV9R1'
b'V6nyk266+y2m2K2kKq9Rab8UuBDp7zNF71ExsigWfP+h6pfvDJqzlEn9Bxnn7xLbR/HWLq2aJT8ERcRRmZ6LJf3a8+AGqUtjrHW5'
b'PRx51Vwmr5yEsjoHlR2rqCzNb9P+vPG9Kme9jbF0d6OEq3fg26V1A0wtIuI3sa7RhMuLU330fZF74IYTqlwTMdEIfFrQPWec+n1+'
b'TPAFvkoNBO5vjryEMX+vxgt7zcJbC36kV5ZeoGP6++j0vBvG8/Y4GgPFNA6pKARjNhhE8elc/nCgSyenUuA1fY/cZ7w+yYuhTwu8'
b'Wr2Bp9stFY2WE3yLzVOIp5xKhW/iLWMqYZegQz/ssB+pMNV7z/jjV2nkhyL60orCaY6q3TjgasFR2KUNxPfmtchOkPh+1/K+zvr/'
b'4Bde9MTlw2XX79z5VF50GleyarmJ6437XEp7IW70PSbGpxdYqcKkM08NVbk4xzjzJm59B975Muvsch4bdHo8iZ0kDawyCzYUChCr'
b'7Hgq6iNGAYTx8IVQyPq4nSBF8nwN9sQ5uup2iGdZbj5vklHi1GusG3SMPHVr0z+4sRCfuJxo9ddqdPz6anOrp1J54Kmaa2L5fxNT'
b'HEd4atFLWGVZxJrRE6MC2LhZdY+4xk2+F33j6HqZrq1PWwkUwnTBFtZmAHuk6deO+ulZT2LWJ5DKkp0UIifG01J/xPLfIpbEMXFT'
b'yfblP3dPXEfPXq3nL9beow885ztJbfsGlnYG+1c4+7p/rdoLN64t8JZqHnA51Ud3J5gJ7x3U6oikc57o5vf+DlaB2P0sszFUYL7V'
b'YqiQ8IIxC3qI52mJ5894o45KOKm26zkKHYRFGsj8VZuOoOXn2ONBr6vCwfQGLDFCV3mqU0BTq56m55jOHqNxZZo7hl04HiWkySGp'
b'lSYxGGMOpNH8fOP2gUKuqIU7uZjXLKUx68roBW6X29TimYgHyuyOKE7rGVGU3aTpg93dHrTVbYoksKSU3QEdKhUlHdURxWil5nkH'
b'fT9BX18W9LVGfPKMoEarSVc1bBlWHZofRGCWJ1BJJIO4U/IElwXQXB08/aPXweE60vtXCBYBauxii46+TWc+3jsiZIQxyBfwQT1Z'
b'dK88dtMjmOuWo+exW+8dtEWE+6YVcYL3nD+6g0UcW253zNv2F/NWzIxErQnZvcciWve4Sf1kOxJUA0LcxdQ9NzbWWQIFCOvSjMWl'
b'4AK6+0+E7geL1jMymj9+Yb1ES6pKHg/aogtAfOcLs6uwaETzyEqIY4dMjxfzJT6YP8bsdMtfQX2IIlr7Ta7L3CnqglrzHvjMxNCR'
b'Nj5lB34ThB1Hn9CzgWMHC4OBq8p3jPlhEY8fTC1wYheVG1O/gHjM7ydh/y3cNR4Y7+Nz9zVTzOdNe9B1bYR6IaED8fRB7a/D78Q3'
b'T4yHTarhSnTRIZ6m8P18B6NNGstiVXpHL77CqbmpZv2roSqNa9x82YNe8FSdwjrb9b0T00YQGPbHwsioYMbaoQCDJcuAG5axhDUo'
b'C8+K4YO7Btp/MqZCEvGyJtjElhCf1KFc5qof5jsjHiEVhkpIiq0dajzvD6NQwzhksZD+ASldSFS54MaUT5s0JIhWZd3vEZ7dDZB4'
b'WIfrXXXx0RjZ55Di1oBB+IdZZEusZX3hTjEB4KMZiPBgbTXxseoR8KQXI4pby+9P0qJMWJ86lbWwVaXZXnOVrTF214TvSh2uFxQG'
b'dmWk8fLw2ea2ptqGjq0KJuHKPCwIs1XH2c3zAjvyVj0wtzvieXP2gjkI8GoWmVoIcdrx7czRPrxpTsrK3mNtMuBFO07g1t2M8S4X'
b'Y2LGV31+L76zW2UgtVsqx034CbOVYDL84VLVALMXQGstVCI6etUnMNJ11IhR7b2/r6wsfU5nKFFFeBTTXvyc6KBwtj7gu/weQSsn'
b'16AzxHeY+MJSuU0xzJvyXwupU6Jrfj0XbeY3CqTnT2eJZBXSMutHa9/C68qZTx0u0m+M+9pf9ywFPOAQBUSuORGKRlDyPrH++1//'
b'hxIoLPu2FwGc6xUrijhKeGyW4UUOSE3DaNCBiiYno+E8S/k9GPgrhBzPf/zXws7teIEqrOdC9gvVNmvVNJ1d1m4CZ0AlPkK8CRWG'
b'q1om7E1C9g/fvQXXdFZcbrJVMnUho0R+43ffxPAEfxcp/29Kh4QcGPltweeaH78zjl/KTSM/cKk136Xvj/OFgu8SUljEdwee6+dw'
b'Nk7yGLmCt+DnfJcvFzeoRr2Jcsvb3dBVCS7/DvPF2mLwoUT24CWOV/QtbE934DPK+DjHL3HF8OJTyzcbtjJyezXf18f3pjRKchin'
b'+nJeSLg+PNoMrHRucWu6gV8lHIovalKK35uX/0ar46fzgqj1nX/W5suBfc13fG83jp8y7jOvI46fcmMlR90eV2YKi87Wx+dOrrBS'
b'vAyJw3Hv/2vkbwLAFStyzcrIq+zmye3+bE4hDfG18vwVo6j5Vb2P+c7z3xmNnwWanNse2EjfEFJjbtvx+d+jqiN57Xn8+4xX8nLX'
b'Dq4kI/J1qm93HiXwC7/mE6c5Na9mDQnwlXQ0MJ4ljr6158nrYSAGvku+rMf3jZcC7+ma/H3Fvhq4aH3Hy6TZ/NzkNs1WsUpeZdWc'
b'1tzjVeHWTPEqXT1XHZV44xcKXvITKrLN4GlWC9U47CDUD8/98VVb8rrypt4nP+LJv3fWvod2d/Lyvan39cddDZvjid9T/HAwOct+'
b'BDp8PVpy/75QSK8ec2v+u6X1uP56S/+OX3UF3+XrlgfCSH9ZRaWx4l4aoQZpzQ4A2f7uj15X8/PhapJO3i3Myl5/76+fygYOgTqG'
b'5eRLRb7it8blwM28fXy0Hd1p2XmZsmZ0tzy/xwBNrRPd+/k+dEQAHuUgAvL1s4UBNPmc3/Eozg2L9iuNHneEvn6MZuu7/mnZjC27'
b'AosFFqZlPgxLKXsvCx9pzoLPN6dTIMAi1Rf0/2GrwpswZHhVYLeEbD7yQjvYKT3RIeg9BPLRg+CggUXWZFg+A/sMXg5TuaDDekdN'
b'hgQtqvv1ZA3VC5BxXfkbkHStZDdNBg4rsVGk95kRvECfF4xtpDyfbxaaez0ZijPAwjMF8ojz/iHXqikKItpC3bYXU1p8YAhFkyGN'
b'Bky5Y2Tz0HfkdQM77BfeDb33AXZm/GrHNOUvpJGCLfqYNFeIgr3o9d0F7IG1bEuECQ7RDcubyzSfzeS0mQx28GBtx50h5ULHrZrs'
b'jY9VrMcl3wP3cB33MRQ9ktlSY7HsmefD7leyq/N5ngo2qaoEpnFHDHlRm4aiNdj7BMiahN3IFnbNwOrK46j2sqlqlAgl6BsrNjd8'
b'M7DkClbrOjXZ1guvq6Tlz0G+IkTaZv4p5Vo28/7iMCRK4KkUl/WK7UrmfvcibH+x4vijX5h8PciwYg+2dSmcI+AukIdtnyLNG17I'
b'Blb1RPdgtNH/YA7efT6w9wGQaRpANrBuB+n6+I1BoUceN+WKRcZNhUbJqp6s8Se6krovxZzfuPwHHRk3KjLUexTKcZ9gWO37Q07V'
b'Ovm3qKgi0+z0hW/46rCW26dW34NW1viBTjmW8u+R6gF/d+2MERWWPL8mUuPmKrbl/mAqF1eIzSLoTkNrPx4VtmRAarHXCF7HoLMe'
b'1tP0IXDBCtfMnFVdB5oB5Kj/JDGTLYjecJuVBzf9oSr7DBj1za/hbjTc5iQjMmZogIVTDq1HD5rae1X+3UWbHaLbb35/2M2FQaAX'
b'lvntTl5KOyUtsS4szjfMFkeg18cs/umuLT7ndxPsWd47bvXrldjm277Z8a0z/LlEh9EhBcRPo6bLy+1Y8EWPvj/2wnH06Oivsgem'
b'nRsnODlAYNIKNvfJgeSgjgqjUjj1IH3/jSRgPSxV6JzTOFL97PjApfGN9nND/mzEcupCTYnoPN79g1USfKxId6wJw46QO2CTKlAr'
b'9oYmd5QBbWQtyAgOdLaShzZK9oDufRIiuxPw3Vzufb0WTnEg5lXe79jrKzioh80f43SO/hElLwFzY1BMwm5mCizs3opa6VBPoWOn'
b'crKUP9NU1l3Xx+YVIK/ukr3ZYku6GN9OZmfe3L/blEmbLBL7tgBf8HlE24xdxK6UjRcvermNcHHbErTZ7wb0cOcIIXtfkQWAMkJB'
b'O28CvtCBS+XYwLktDkW+3xatsanI8tdh2sqOHWbUJ+i6Ri8tdpI7PxHQWUem+rz+pfvYknupKPU4ATPBAWYQutx+YysGu8HIsxLd'
b'PTei7y3HtJSbVLtqyHa5M24CSfw67wvfc4e2S+tUNM/QvefAmrnyvYfNrRgWzZXYzO0wc9bjRan5l73hX6uZfYNUD2gMkO4v/aP7'
b'z9/Zb7YkbtOjHdxvy3dUN8QTCQdYV+RbANzuvknXcTta+ydphrqfk3mdM/dv7xg+dsijkxSuQ6LvF/JYSP+bntxggYQI2Biz5FeD'
b'hDjTSMLibsjxsfXk5u8qy2cddcygkzN4fGDn5Mc0mTwoOuK+JkSa/d2uvNZ3pd2HznFy32dyz5bOM7GyB4oBQLRlfwBRI/UdrwvO'
b'8+Iu1amdc9dJirJd0pUPAcrQ7r4sw0L6hozjTm3n7Q4OJO7qxvdjrNtnrzjP92M+QY9wW9c1dQJUGH8nWMXd6ij5xIayL0Br/c4w'
b'qy/39YPZPsa87kGhSvwdyw+SdPfvnW0ei3Hk9vZRnhd052bdegPNFW1ffsBrC1CDIx0fpSYIKay5P8oeH7TF0iqWduvWPiDrJbxF'
b'phVfLuxjW+PNIZB45f2p/M8XGb7PHPX1SDJf8Z9tyLmhsoRWv8PSRSoOssCj2LylIFHwYuW1c6nQOvL0WH/PGjuybzag3qXEf705'
b'Z52YnGxK8PK/8m7m5siITX7k+cU1TWRpG09vDABDCVu4xyYCtfP2usbj52gKQ4KO430B0HrtpHFd46THWrhfhQh+zHM/TLVT4rXz'
b'+sqmjD+w0mpEF3Q5RO/MyyvIkRd+HdZ3DgQzxrd8J3ljjLIN8aa/V1hGwP27zE/0ZmzlTblm+bly/R9qVRggjdbH11gqZfn5/+N7'
b'jghk9Suo+PnORAdT4rVXPjGIqyjpAvtGef0Iy/V8UcR3v5exqo8es/68Om7aATevxOhFww+YuJ6Tb3ShIl/4tvmDacJA/GaU3uig'
b'IyofJQQvulNQUHq1+dwrJ+y/2xkNEwjICrwhJCa1+V8NhfILm1bDBicwt3tPrNG8rGlVQQybxGI3jIsHegfCpXQLwvckhqBSwwmh'
b'CUO4m4psCK/+etu9GjdykI9Hw/eyd0Kkk8kFvgSEp0kTHDZIZu+4ruGNc6KtDEEpWgki89nw2OsPppf6824rZUK8fEF5zgGOoruE'
b'edhNCN8pwmqrQNb9HF+87a8JO3zGeJ077JnfqAdDM6SEaw5MCL1MQRX/ETLQp+u4CuwFbdt2ZLryegjMuiHixEdYP4gsbMKqbJbB'
b'PEwUvGJ4GPnn2ODUkfaLgMnikh8oFibkuyY4UbHP1YobPtCQLR6E1gEQRChPKAuAdzVYapRtZJWPBxl8hMVUskrIqj+WOg5Naglh'
b'F0/YbaVcuA1CKbe7nMlH+CbWgttrUoXqLdS6e9GeF6WYItFVoTrC57OwdJusxwoZ2HbVavOKBCDtJir/dyTDsEA2WsKxJZ930lGY'
b'PzkE91l5JDPfq1KqTkJqfAHWln/ObQTAtmr++ZuNGoa9Kmop9IhgH9+TYa+7UuTEi54seDz88WKneUHk712oGvoBo+6yUxATKcZ5'
b'HOw7Lx65nwXQ3VAcfM3Tzwx1nFBHupxm53FImQGLZCSxucn697MLu/yIqdWkhNYlKt/Fvc/ujxVl47sSKFSBlfwFLORR4utI+kWs'
b'XbEWfwpF/S11MC8+gs29rQ4Wp6uIEsCchLe0lk3BsCpBdbIzJNN1+0mEvQpqQGVi4muins6v8AMnLW2aOuACHVD4IO2eNpOeZvo6'
b'NP48dDLmdUBclqSvRc80dJYcYOfmHuh1wyGdAb2gAajNIjo/OrUXtMBUnPTNxuIK9mleEKi2ZBSlFQGpw+S2mV6qCcCLJ9SzkXL3'
b'ktTVFqB9+86wZ7OS9uUzLO1DkJbh8Hscd0+PNs3ZALvWqgBlewd6Rz6FN+o5+kY3q2MXN6l1WqgBfbQ7Jl/D68Oggzs5pNLjJO3M'
b'PiC1lzEoLVpJbfQD+kbok1Ttixo+LN8RdVrtYpXbzGOnqdPOQZvk2ESZiCVa4xpqW/Frkdwo59o2gra4C+TYm76W15PumlRNDzZU'
b'8AB6dNDUXbSzR8Bd9NxuOpOiNFiiGosGHkkpkkVa5K7KM2xm7Uy6DavPJV18mz3LZnkN/bL5UsJrJh10ESB1TipteWM+9x5ejztG'
b'Vkw3dRovn+S51/TMmu9iuam/2ef3hrgOIrjzxVNlWLTPeJAvCDyaaE4brbBJ5qz2hYx1fs23uaUX2cSqpXNXFlPKKxFnfhUoofEE'
b'dtz8MlvMgEvMdUFnKzr2dYXft00DK0DrvOrTjjkpirSj04IGv7qyGQnnjZ1K1zxzrha9rSwN0LPeGkPVew3uld2zLO75duo97tl6'
b'MpjYI666J3v0jT1gpRbOZEsDxA4LcbLJ4avIhUdsLA5z9pgVKxr6lD1FtDrVppEVnuPNRJUwBtJYzqZtMTT1qC/aMnxhTVylKcuM'
b'GABKaBywTy8ZgCDfn0P7m9d/MQ16OsIloR1C6nIqAtkJsdtAeJXvhjBrsd4Ik6frRcGpfSBFbkWWIYjxJisqIWLWXDfFcnS60GNf'
b'oK+MRSEZjS1iv5ghOznCVvTZKwzGiKFV4REm3m/+tQSrdNMYWq/RaYmMyooM1zskEwjltKvAHiMp4fnmBQNK6/pzzwsOM4IYw2PW'
b'kFMVCJ0Jak+DcxqkpQG+Kd5eOdHpVazL45nTJBhTAG4t3B5kPxakncKouKvxAsImyZbGKichfJNxQQj3G8JwmRAzloQoJyLsclOC'
b'3/flGjlg1ThJCCFJGCrfNNdm4vGLtibMaRNhigCEHYxwEIdsnOA8LfzH33Opi7C78p+mL/CxHvQcj1O+id0V7CXdy2EEyp9+QWf+'
b'OGrr3kX2/3BEh1EA4YumbVlNiD/nXlf+NjILyZr28V4oiBqh12ENKi2WkRCxyOD2ywcbDZCGxJcMO7Z4/xkTT/r2hPRgAZWkLuEp'
b'Aackm0gvCz1AtxJGQWGg2kjhnhpneCMEOnjQKV/xwe8SabWAW1MQ0PckpumVZOUZnX2yKPwqatB9KHY6WYZ/TLFk5mOvKntJG0OO'
b'R48FqkDnaEeXezFAB12seyBV0jApd1IAt2xd3qfNQrLNsfpNvfViQRcL2kjlLHkgSvv6zkr6PnFJXMhpACEwqA2JdF56z4I2Ld2I'
b'0ndFtI2gveexXuUghUCpad7vZqr6gEyJatN1v/c2U9X16tmwmJBUm+CiNMcgbW5hVNkcPu/QrocofbhF81VeeBTwRRyll4qWpCNP'
b'8EL6qxd8ds/XU6CzaFrzBJ0lfYAhjkFaEdaSzhJ3VgodbEFRypGUueyklllhg47WNJdscUgHc9JIfdpmpTVC2K0k7bqx2c/OD6LQ'
b'qRoU6URJS5ygjhHHwgXZH8+bDO2k1d/ZkcI+v8nmv6+trmRMhwOsN37pdUxLDxa6jDcp1DxE68jeA9kqomsmZCBIViVzA7hpdjzY'
b'abePHr/Egk0s0ypHmoEeevzA1gwlVUZKkT52X175EWWJpDq17GkqMlZE5679o2wGVIXTPTQ4NhwMeti5/PrkzuppQiUbC+IK2CfL'
b'9MKw6M+HtWkIEeACrp+/HtnN//w1QnQOCN8QhV1iw5PjSYcqOceTWnN8e/AaTr1VQuRuTVbo1u/PMaviwOUuvbGQ8E2UAO1vKoiE'
b'SsJvdJ0NLu4YC5c/d0LoPBCOuKH3hKaY/F/EsBtAJt06QlgKcWhuO6/yBf76a8id528j5ZBQDiBi8Bsik2ME4IGijSIIrV8IXvw1'
b'YMuHeZuCCpsuCs1xBe+NP0Y1bAes1mAQRK44oXSOFZNUQ1gRfYFKrYIqH2TwU+cbFRD8wCI04R5i+wudOrLcAK82lgmpGD2hFVH9'
b'2DbWACZ/fNQ68pQ0eiPE+iXXx5lCXmhBNGixLrEeUuSJkvqZMH2c5YCskR+/tPkM79tqH8WKBOi41o0ipTo5qIoPSc8whTpw+yj3'
b't6iSeL9jYTfxj4r9LXFFin6DVe3uu1kkgGiRtFleqLJUzT/m2pWjxH4stnSlKCVkqS/hzLNeVQlhr98OOKZYneoqkYsfu9DCFbUG'
b'hSiHcdC+84nBTsXH1u8ElzuSqnu3MFWTLgEpwqWTFBrnonL1AXU5LZMF3P2SsvdUCoE+6wLJHFrfgRatIIrGTbS7W1zD60F83rZV'
b'WkU6WvOx+/u1F5/HGaaydkS3rwFm1tcUrhOmRbM9Htvu1RmGCxp4x4cFnnyQo8exUHPvorY/IEUqoN7aHvnIhl9E+ODwtZ/lZt6a'
b'FutJFVaCDsewpN2N6YVxNyGVL9hypTdFCj17tf3pHRXRXuPrqdnyxhrx/fnZ8nebciXerMFCbqROSkA6UlDUY54oVZ4Jb3Op8gg1'
b'NVZtMLm5UhJi3Q+zzp1YoRPFfaU1MOkXLuE4YhZ6EsczrzMNdyemXiXOsd7MoZtu7xhVhsp0v+MizpIxeqVMC4sagF9Lq4GXakS4'
b'POoZL8XDBytZkCfz+qgZ+MgNdLHy4uso++CVbChF9HmyU5X8AvCJ8R6GV4caDpsX5VETM2+5MgLb1/71tPhWlkuF4FXRjXuRvyFw'
b'0+rpC015O5Q3oEq0QhTg06RzgooaCbIDQyZ6CyMRthnfim2Rfxokko/HZeBOp0ViaJoGntwHBn5/p69ysia23cBbA82kf/AN7K0y'
b'4KmVRmLknRmvAv04Y2vNcfWUX5awNlDOoi5h911CxbkZsxLB110cOHHRmcn4jRYu/Tt3p3Wq8Vp5Ja20wKpY5nVDDPnDQSUZJKqq'
b'OGHuxhuPeGfXhr64myuxBWGWTBqvoIsJQaJeCuJLOC2e35WAtV4Zy/yJj9bWiBvzooRbvrFiJ3c81XbiHMgPynfwtR3MjrrxPHnV'
b'h7LKxsraUrusN1qaRc+EC52WiZWLRdyldgG8VMUn3GgmS+xN78nd1RYnGUrXIy5H2kjc29r5Pc2umjbsIMXmMx12TnxPV7XQxKNE'
b'RQg0FWZgbpQbNy/tQEee01d8wqOvnR98l9QMseefwHVW9wOjShtWWDVAmzP5GhEaHGSuOpM9HNOTNsP3eiNGg83oMG6qqhCeKmMB'
b'ntaxRJDIbBZ0at0tm3SzJIh0lMQq2SVu2moTZrKhsMUnkXJ0Dou6uPPTNDYTb3ZHxOpfQDeHMNLleIaY83xhrYgTL8YuxF3pHcL8'
b'PoS9HlWZlk5r4YntobgbYKbyCUtEihhbph5ZltoC6dox3iwJmx/6V8gAfNJh9a4PU8CH2Eto9MBYrCUE7nX84B4DX/PsDL4sh4s6'
b'HDyXlmTokyFlk0lp7/lDa1CtV4nWGKvd9ETLCjoiMIB5mQODqv3WoCNo6Unpaks62vmhhhDCiuSZ92ixDTou3Rq90gxhROzhsMfq'
b'sfJQoX5O+kJW9UFvYv36P2YQUkHAk3TUClAtAvS2G8tjk3qNoFA22XGGSRUj0CLBE9HWT9BcaUCZxyJ931+Jyf9jGOdA981F9PdB'
b'8xoQJ6h0RbSMbmrh074onL/4GJrdpESZCE5aPMOB4gy8UhC5YQ3lBFVfDEpdRSZAQUa9rEgIfQ/zePsO1VYnaE+KYoBIEx0fPd4P'
b'S22lcugD4FRZ7RyDNcYp8yueJX2RvlN4p/p3072DaqO/URntKrNxSn1AUMlzgBYXaoOZkqa3ebsflOWNpOM79k1hRcNDS7RTAJDU'
b'u6uUh6micDmqSY+uC1tJN+CI07557coTvIh/mfaRJ1i7+dguvWvSXbrPa4Evmu3QBxxwxv45JSCr4cyLRVLbEN0tDx2VLY9UcQpo'
b'5I1DaKF7/xH08B5AZ4urff3lNrVtgOhlLvjgJCuu4SDjU3S7hIyUwSmp811AkXpJ2ot1k0i7r+G9nJlnWFzWBG3WDSTdnGEM1lzE'
b'/nBpfGeYzOw1PsrGBHp77rRXWrWzvLCtnXTsbSoHDO/KF533zNJ70sE8xsELz/Nin4Zwn9yqr4qyWGfoJBpSMeRCfX9O0UJS6ZWS'
b'3m6BIkyLzkf3Me1fCgEUSkSnZgOm1j1640hpHw0V0lBAIx0ePTD2xmfS1FdQ5Hi2+FKRYWThSlRNRLLMG2m69c8QXLcPj6DWQhVd'
b'1j9D1/NzjhlCbN1bp8SnWkTtzLbWh0OjEgLDsS2+ruqZIUIXmonCIRnZtahNeqw217lxMj5cEp8Rv7j2njWELmPPHtihKX0mUp8N'
b'mbMW9xslejrgcWboX9ZMQRrI9Uk5wRVZTMj9rJ/4YOKVaplntT4TjxHig0oqJc0fhLroSjpv/OAdN3GjhBV1Luv5ztxW8c28oK2k'
b'qlxrISKJPebMsnpTrcSfMh0Wfkxhv5gZC7tathKqbSfTG0YoOiKX/8t6KCEL2W3+Rjx8fajfqSWzIcYISUxsFUf2hir+iJHF8mHF'
b'08R1RG4W0nUsifkGpxlpHQsi74F3pjvNW6oFKl8ouRKH8OdysT7h3KMFPpmINeeMW18l8tFYXtp99I78H+K5kyrBrqlm1Q9khzYx'
b'cZk1cZwCW8xx5jbah9faiTXnQnx4S/Oc+oUeiuAp3Nsl80iL0x438z77eNaow0+8zopbf+Nizes7eXDLZLHZ4zFNi3DoMbm7QLG5'
b'S2n4pCVQQMGms+JoGKCJoqQ96L3nROObKYD4JvbbsqGso83WVOJY2MIHnSfOjPqpTyP4EwJd4xMJ3rsEfoFi9DjIn3Kv9Uankr1C'
b'aSOEbt8zjZOgGUaPsyXPRnzHCVnO2VtcCVZMokdsZ2dvBt0e49KSzhYd9lhfpzr7ii64rfx0V7wYdO+RdAVBKi5qaIjo4xf3HDmc'
b'F0cheXTYHGaanxMpVbeYRfMNVIWawhy+5vmgdf+GvWtFjzWpR5R+IoVOmZ4YbVspmViHWaRGayytJa11eGRfM2mnfg+DgJlBwHtP'
b'x1FAj6xOfinbMctaGXhtDn6AQ1JWpEvSgQhvzke1MrHk8RQB0laiJkKsK+cixomTVZpQ/uoy2iPlALzo3lQTNpVvdDqQx9W+OKaI'
b'nusitkdRVOBI9VizgOE2R9nFbYJ8afCa1LFvRtvi2D3ZUYKumIlgHlFdKIqiwJwzFE83IQA6YiJSDUtxuS+1kcc1dNcEo2opI0/U'
b'wseW+mViRyWFCIemSO8tUg0fxctw3ZQ9LxiWAHc2JTKo9IC9X6/JLomCZHr4vs4QCXWlxV8ysa1VMi0wyOsX6XTFnZ7Ipt1x6epV'
b'wDq95g93Vney0YXksjwYEDFjb75OtiYbe4l9x0HhEOwquYPswmEUz5zjOdAjcDZCZ/nDsHFM1sPZmLZBNGjWXEtMtsiPtUCnMX17'
b'S8ZfCNVdQvGXAzN8MfkKk0GGn8xPblJ/DxciEU0RTImJ6g2GxEKwfX29YIc2zo/ZZHpbTQ8+M2elFzWy0pDnk9bW8JEHqi73eHM0'
b'TOTu/EO0131cZ0eHs2HlXTbbA5ovr1sZrLeUffbSLtUftl+1xThggYV9TmQRvuNGTXi6mIqrwSZN4gFVlSHWZRE29FjgXk7Hmaq1'
b'ip0M+z6E7YMXWWt0UFMtmOA59lpT/gUgmr6chosk1AllcQqojS/ChUJnwCoxJMEh57lah53XOdHbNFtrVxl7gmcFHCPgHTI/hpzd'
b'B7EJLyhr+QLFAzl44qMaH9z69Qd7/PmdXbcJwayW8IVkhuzs4BAPAXU+JaiBtYTIkiFcN73kUT0sqOUGQibtESoHkXBseeS9KKzk'
b'n9PAhHBOvY79rzw+qcTr3wHbI+AI9ubgqpupyz8D2K5KcaqqRQbzszZzyLDCzRnroG0GO1QuxXDGM6DGuA6T9qCJqsdBLdDGA9H6'
b'+dcTKVKDZ3ynVzuaAzNbbpa+IEsR+ZgY56g43egkwduBJgWWzP5oIaqfJkPtFtjR2wFb2KrlB6WnSwkc5NnR57fF3164iYMteZGJ'
b'Vf3tm+XzQUDBsF1YQGGTuCbrWIME05ITGeoXJ+wPuNAohOkTmMqeyJAZChZPkAyqEmDaY39DPsQ9kDtLMZWbDJNcsNYDLbwRINUj'
b'kr2b1GGKSMjueC8eTNMNMRQxkLHrGbsgWwfFdAjaGYyIMRUWTN0RGOyHqA3N+E8Iuwdigz6CMAjR3SI5fX7s4G9PlVGu/nbzUjD0'
b'5E+8gHj/abG9+pLfyFvwG7N3dRu4DfgvkdVa87F0PnmUbMRThhoXfrfKNlwPvvBPq9LR9c6w4DuxnTijVXT4kmJYUq0ZGQsUBrxZ'
b'SrZG6NL/cZCb0ZSPNKDZ+HV1gFg7FFRRGb+E7c+oLI2rgsqXxFTozviOrvIacXctofLZoATS4xt8UT8ZtlDyw9QSPqACaX7CmOC+'
b'4IcWRDW/a84rCP2xH8pL8iohp9UCFn3r3lxj94HpEWDvyksF7DSKJNRKnrqp5lo8LzESoo5WKffufdhHIoMB40NXdj1h6TL9rF1z'
b'H/a7L6xnH0kTyui2B6JndJzl6nFoKJgaNGrtN2BBzTth2QHPpokx/vwbRLH6LCNRu5gT0h+OULYeMTbyz0t0soAFooOAZbQcwOdQ'
b'HeL71ZUjeKMzc2FK1nCc0PFmECdUZYSLYbWTQuR3RIwx67t0NFbpUJGhwgJzjtNHhCfwG/zDPqFEL8SwlAKmromhDTOumKTD1W4x'
b'VFTS0GWMCIug/86WqbiLCO+10zepZkB1oSR1lWkiAvX6H0RxMEpf1dIciVEcbBMp07srcZWFKNPOfIr/sGoGpixLRo7I0kasp5wB'
b'BZ3IoCLaEWDKCBLsOF6lXjRLC2Epv4NxynnSR4CR8+afzuIQlvWcmA/cjE1RIFop5QQZ0zzsDYQ8zvmSnEkgHQBiZfeOnHGMw1nI'
b'e67sRzsWXtEvomd5kVpPWCmLCI0wpVd3TLS1hcnYcJm9TxELZFiMKAyWCFV1iKmdjEwBYQnOUbtIp4LsFKY4YTIw4pTwz2V/0aGc'
b'FBCGwYwErNgpWMS6ljbI2mCKPgbpFadskznzCDfOSKY06X/hadMSMuBAYYZytggXfVPU1cWlY57Fri4soAjfgFEJ18k/74cS2JPr'
b'KHnpl6u42INVKRGfG6c6/zAlvcadv/ZfBHfJZ7S0DAcDWO1PvOeDWSP2kmELt5RSSHq4eEvfv9LdEKreL2bRLogkRZ256Kw5PTy6'
b'KiTWFi03kO5iCE0Jfl7o6kvTlLx0N/9DRxHvt6FsKtrxi2iXz3AkBCRKVwdSpTeRFjggk+5688JK+WiJm3hfAtafsJhQxzpJWXFA'
b'2ndStQEuPNT+0YT+TPAYG8W4YbQ4iibipBUtC7RrDYK0sA6Blo5KHjQt01SKNfpWDnel0IONnnBzRwib2CXaJuqNGyGmBvlV3akj'
b'q4T29FlRdghrXKqXEtRSEhbG1/e1SMIGMUzNpt08tK8lpVHCMlgcSVWB/POigkdkEuQlNe2UMAqr+QUyOwNM+U9i2rJFRcL3sR2q'
b'o0wsw4748aqNa/pC548jx3MJfl1P3bSMmFTOmwlZ+APY88HDP5uRBUpWf+AUPLIj0J839TOvB8u3QeNwspL32BmjYc4QF964tMuZ'
b'RR71RiUdBRWVhExYRfcmd0D3WkP9oFxfxS6rIOjwl3+9mw58EUH+zOZO7mBFXcBZaC5g1/SE/J1OydK459lYgtHpkdwSUsoJcGTP'
b'/EZxnbKdfLYTldOCIztHbIloVCgqlBT0+AFtsmhBLF/E4DNlQyvGtUVUKdwcP+5igkBnCu5ISOV9QFUgEp6u3xk1RjlAJQ8jo13L'
b'd7Q8f0E/hAERZNSwQa+Qf/svxtiSjDNEMezZicl4Hv+eldM3tYHXWBEIcE4CS2+xw26WUzAtJQhdFHYA7RPs9V+cbbmyQmyg+A/L'
b'UGWbXWTYzRQLFkI+MFnTYReFDwWzqD2UBCCGD4vsnGD0zgTTUoUYkk7FeNwL6hoFe5Hm1T9S6/8wtMP/YeuXbfi1vu+ef3ulC/Xa'
b'OU2PqNH4esad7PUQYoxMyF5ESEHhpjme2JzNrJtJow3jmE1OybCSQcZeEQyqvJNM3SdZrdaGtLs4GKzLyPLy4FCin5DxH9lGKiYD'
b'8pmnw2IgWZd3PXMvKGNcnQkqdHhndWkhjAyvEYXtmjQL9UY081yrb7VsVS+KzaYWO9MpuFU6TjaKvoVzeGtYTTVMS+KmFGhQL9uI'
b'aggFPek93haTqBqLw2v+2GJCOmlvceyioFKD4JFNYQm5pUsq4QtQFCNd0S0xIFGODqQz3ZJfQ2W67KWza9zE7lhJA+2ljTwDtHVF'
b'28ln8yYo2NNp1DBrugZosqLSBRRG0jfoQF9NqLRkQspAAEprh+z1Y8fwrh10060MdtHl+gJA59VDQCSTxx4oMZMOLbmY3qDSYQFt'
b'vC94hvW+zwexGkA6Z9xXaxPLaqAzfO1JWUihSUaetqnWBhPOtb5jaQRBqgHiFC5/N224leK8/gKVK4miV4Slw6UyxMz4JJ7KTyZm'
b'xhhx1IkJ7xr4KqkV0/oml8M5/o3rqFTb4d7rZAbsigKDpTCgSlbPzvBU921MG33zzeaKikqF1+NEVTjLKluTGS2AKBDezpdFip2y'
b'/Tc+Xw31h5lQXa4bqGvfJ9JoYUkSYvndluzvZWKtgk4CFXo4rtaFMol9SpF2XV18CrxG4ubSyUMLmGUcNT3EQ9vOwHfmubdqKy6z'
b'8AMeOJcbLu+LHZaGc7cdElfa7BWe8oQ9zMqNM98rQ4CLOn9t3wpPWRwCdxcvw9i5aneZumKzJe66EroZ5Q5dacqjBV5O5gTdMlc9'
b'lB42fe1DT+9AjnbXxEr+Bd41z/HCozjzdpgrPKtvHXFs4p4nQXnESWz3yYPknJ30KmsC2pgy4DWOqz7LhZrA93anpEMDenx43sBy'
b'QgfGYqhzLHp3lrRwq4Fd00dsm86L6e45H06q7UH94lFOASR+ZV1inEdfKVrpQW3lkdx0PzXuN/De32OtI/Lul1a4hEvP5H35BeqV'
b'1Uzev/n43tTUlwft28Dvcd4s5JBKtXHZgW+NB/L6qu3SDOQQZqMsLYoweosyaGhVcdJDPNsPjtKMd+Mt6Y7yib7zG4VMWpzhdDen'
b'Q4Eyl5kgByG/u0E1ZOE11/f9L1/0bne0r7eIoo/9Wmd+6G1E6c2e5eTRegPCfQV+cUR1QcnedSSdcYt79xPXN3eNgo19lEBJvO6J'
b'o6+WOIDfjH/wQrD+WWdLzPxD4TbjJ1/nWwO3vHUsJvSgiquJGz1OiPs+H0Zdq/GNHyzX1UUVzsDZ2RYILST2L2IvwGeoUS1KqCUY'
b'Yb9d9O5McyGeobUCzGQF45knqTfg/I6t+zvFZGT+ZhHYDdu8b4h8lpl4LkYpWK9WQiHP8W4lbnDd706oBia63SXscNsS7vFmC0RU'
b'9Aqvg1I+0FKqm+/rzcvJ55yfCxYs8+jBWIO4r3yzsyneoYvQDx67RTstbWcbWyuqk3LYBZbTJfFydfTgxCk+unFWnPr1D+fG56y5'
b'HXEdK3BxeRxwU4yFUqs3gY4RqbbSo4ND9nvgXkaNLuvcnnjv6MlGqElwVTu669NKHp1jEmSd1/1GMFn0smOuPyPYqoH77l8vGb01'
b'0irjB6f9mg+Tk/LyhkzBgF/kfb/Lq4Hb+blHZ3VhEBxfvwejKOFRMrB4EwT1y4e5Czef6riBVxvfq7klx3mFnuyd6tq+7FJ7nOMF'
b'1csD6fsK6sy2cFlyg6jl7JFBFZYqEFShxnarUoVYuWjEbvHMBmSSuoyxPl0giO9EwGYHj8N8q/R4e8G1bhJ4pOkOa3giRmwUPEaM'
b'2FpztdZgv9YDW2UNYWbhdiECzR2vl5gldsLq9CtFpNmgEKpOF+kQ0x6WeMjbBLjoZhDuLmXQih7VPV2W462ovj0auml/YM0eYlXO'
b'QsxaNnOg7+0elz291zjHh2sP7CJvbHW9yUd37H5dryq8gzquLZsJ1zEtmH6PxHIs47RA2W2YiMy9nKKOpK370R3Tk7tiNlUhWq6p'
b'zM15E3y3PBfaK2d+UGPyoVOpvZyOsVSncfNUCwF3Ue2peo4mfSrSw2k1heNLzEjvOvr7FxX0+Hskym1NSM/PVHkxeR90amAmVToz'
b'J6+7xQQaEwHNKFETsHMRYA/NHUvrOf2t9/rCSq15hneNnn2+ZrdzAaJtrqwghTNZwXo1NjNWrl30W7ACUfz5a8WEay2taZeSCIsK'
b'ZKckK1oLapbu1toNHGrAZADtdZ8rNnPdZ1AuA0w1mFxves8av1u9Cqs1qK3VlqLCBq9VcSEF5es/61w0kkrGFTIIYk7m0NxgkJwg'
b'00fClbkKexusjq89Y1GP9b7cNcpFPVT0M+fBKXhcS+ybq3qv+2oj1xextg2mr0XLkIfXUqdKfL00yXwJaIvfXML0vdlA28uf9E+B'
b'NCmXPyuly5j1cLr8NMygqob7adLM3twlOBwhuTsudTJh1Tlrd16rWwdiFPc4doGs9gy8l2I2rN7BIYFnRyF/61ymqZWuATiclJtu'
b'phwLgbtqWoS1cyZMi+/AQRc913yOPMXioCc6mRXwPjCMz/wwqhw9e+BKgSVjhkDAKEzewsgRSHyo7CqsfEdipDEYHyXuE0vJS1h7'
b'e8SdxqHE+34n6dxHFFYQSgypLOMl2yPhEedYSswDbVULcOjXnWotPOMmZ6yiQqX/Nj+oF7C2uLx6sjXMMvJmXmuqxuPILkSYKenC'
b'cmZ+Ifa/TV3p66Iom3eN3zvnWgKxgi7iXUrgriJ+4iWJBWINCYsZ3FuWfZ3uejXxV9JcZLlDDFeuUF7QJrbwmonXGsbv7TVXUS8n'
b'EhBDWTJwv0H3HEGHcnSEx7iBVfIJ/CII1Xg3xPmzJ1YVNbFGfOJRFGM0ijPmSfqVKyxVvW/cTWd/ImwpaOHD4Zq4/xyt0HezQ11x'
b'k/29nWm8lWq8kCo+9KBqJpaYckWCWBlzxF1LgcD2gxNWEXrljkpN2n1mWFe0j66gi2utoK+/Z2C06aSprRDiobcLjVv5wxqz6gvY'
b'+0mB4yQ1mwK8jXAw/GC6CkeI4Q0LDNccze2BB/JBbMYNe4C46rVYwcJBT6v3b4bPbEL4pyNVTSKNoLICPvSd0Jg1kdfGHbAD0zAp'
b'UYJi4lFJmXtNKuPFS9q8qg9aFhePQLVXtyADPGhYeVBHLKtx0LL9W1cbI2uilIPlBe+yZpUvMujri/DJHlSOaSq+EIWewrnCiw6W'
b'hTSEWckqvN2ygFl5TmyfHWOu6AnfOMnZ3HHHE36zXX9txAwnifdNfKpfx92q/TdlqwU+HtsXMpsP9u3xTt+34e+EmD0KF9eTaUGV'
b'IWKrH+XCM2l3T4XxUTa8rwnBz6D9f1gFw4GrMUQKf3BQpRos2llt2VLDKta7kVzILs0fGl0zjVcfOpo+6uW7QeproyeFArvO3bjQ'
b'yqNRxSUT0v+j67yyZcmxHDshj1zUYv4Ta27gkHYrsvOnKhLPLt0ExZEAMDtpODJoDv1Z8np5k8lsmzn1289xvF8SWgpaGFZNouFm'
b'uxu4uPICOPhNBdegMoELIH1jM58CnnHCC97ljj1tkAFvFzcCr2QlWsN1XzQrVS7U+WbBxfEyw332C1vubypIE3w3dK+nGEQCLXtc'
b'uNV+4SxBJMEz3BNgVSkIXQ4EgyK+q1OY8ETY8YIdkhJs8l/B1WkkqgZzXm+QiiUfsE9KwQ6IgDZXZxrVsWrY0VDBvdm2kaeU8wfP'
b'O/Rc70aqy8aLFBMsMRXwumh7D1OrMv6CuzW5Am7zwrN/6I4nX96NA70Dn72tPFSt1UWF7vsvnOOed3HXgx5Fmx6myjnJ8vrQFoYN'
b'3fnvuUe/plTdDgQZds4Qe4dKz/eWtGQERx9qvLx+r679vaXjilx7EeqL95OiYDLq/kpNm+MCXMOVnPSD87wG9Gz5zb0qKnLB5zx8'
b'g9R+ze0Qb46JuuIXUef45u+8Vu6u5t/T2thKowmmh+LBs/ULRyaXRboVICoZDs9I5Qquvho6q9Tekj6HTDWMQspd0scEk+cruH6D'
b'NAfjgYPq03C1LVpUojzfVuTtArinb4Oa7f5idzIOGNHZgCl+7A+es13YATbBySlo4P22LZIT9+JttnPBM6d4mJGcOxF8HrJd2Op4'
b'guvyF0MXzDXhhqWwHrAfRq07M4am67c/WMIBAdd94XOi5Av3/sGlP3ikB/d0P835SE5+AzcoLi9sC0B9U8Pf1xWn88Hamo1qVgqt'
b'YsAx7Kpuw94WjOp4XEpl7DtG/cDpR6ni/MgXHnNduDheZri2h7YL1upprWqo+sFOhgiuMfLQqVAMU9JRH9x2PAkURPfquWe5V3vf'
b'M1rzvGgc6cDj3R41NO3Brd6r844nZ9qou1Lv/xh+/cF9X7QrcS/0bBDxaUcIDQuu+06bYwTbOETHXbWrOqiG54HRoZUh2EbBktj9'
b'vmi3nKjgvN8Y0WRzPgkRJycclqo36oObji/BZigHrrs5p7XQNVIAwnBxCgHYSb4xeU92lJPYwWwqC64OV0hl2rbnlF6Ij+6pap53'
b'9dkh2oXvDVKNrx53EjOUsOwHS0gv4PSuhj8qYFS4Hqy6acPOCgzq1qdbwKW1tm13N/zM7voE/GBLMIwmFUkZeEiUJzMbDArMlxSU'
b's1qO4yfrlm0OSsWfm93O28AlkiFHwe91ZyuSbttgKuYkGBUb3bFuhAaTRYeH6BjU88/FyTJrg+BhDUYwShGnnvBsohAuNduN0SMi'
b'sJhv66ClW6pUQyTR0zAEyjX1wlnEfYZNojzcg69aEozW7JCgYO8ghuf+nqWkG4nPpjswLAKggP2TvA7aPWOQYDY3LI3EgL0v8E6L'
b'4+i8kWWtKcG1+U6AS33fpeYVX6CFmpDh/Z7Sfuj5tK2Ykk2kte2Cx7qeF+3pzg6K0LJnR8bTvnBPcssEx9ptYn5T2IUplpwiNbzu'
b'xDOBBLPUrMuepdllYIanMiSCw9+YIj+qsTCGy9aEzjliXZzzIBYX26EIXVhzpbnMYsj1cCJzqv/u7SDNYSh6xiMoKnj2uycQ0uh3'
b'GxrDDI5IypX5NriVLrodwNZuuPI9LclXtYCpYYiNdpT1bctnTcaxUUMbywdBqfnC30Fwrr3nA/Jd4x4yTaku4Blq4IJn90/SpBMT'
b'dalJ/o49m6WT47i8B+Oc7jj2kZv6HWS6CMHndm5hJA04hi480jVwRkvrswlcNwdcZ35WSB45Do5efWYKbooKCC5/rpami+E8P3to'
b'jRUWTk/9wf0zBct8Jh9k3xcd1hkMN3Ncc7Ktz3Gs+f5iqekZT7uKs8nG8WrX1MJSvfD8A4+a2ws6r2cGn6kWjsEKCkeM5mDMk/Ve'
b'1rzeRXatlf2Ftq71nle8KbbunMqDnacH7tcyU7nmfG5OHp8jN3e5nlL/nMHm2kwJ2fzxRVr4IskMXu8G0/X6du3ze5rrlRL1e7cd'
b'BQpyHa+FTZpC2TTBwbbq99pyeLybENr7Crlek2F/nsHOXiLJWkL3m60tzh5bEjtf8/2c9SmuPnvQmw8dGuKAi+Mzgvt+Vwf5kuKB'
b'WyxvimisMl5QcblwUbC7BQmLoAoUJJ0ryuYMlzUv7JItQi5EXLJjK+sGwOUh9XlR988oPmNHTPGZ1veLQWVxNguuK2Kh6TyN2ZcI'
b'8vQb3EohhWmYUo0bQCrdofgsYb/+YNcRTvEatBtAKiX72ZPKl/sHv8jpSDFIxgn9Iln5u29kOl7ca74olCgLInjW94upZZPduLT1'
b'3eCMmJXYeh4mLjdhY+/3iHv1G3asdYwHD5k/wNeE7zJ1mSNENIc1jIxmjCLQHsa3pDN1ChETpbTsochKglKVUgM9jnByUPb4m36h'
b'/WmAgOb6orLHL+SAJKy7wlwjVutEnFAzpyqsW8UvSFiXXMZF22BxCTWBnQLDSUTli6Wa+gsXF3meQvMNLI8Ud1CC3kSog72A9jkV'
b'mZ6i7ieEvJ0CFnqOuohXp/wC3sdkyH5habu12uiK15jdOwlYJZRzsLEiJClQb4A+7lJuzD1Zv57gOiV77YPbhXd66Y2eIgg96Yzu'
b'/YP7DdxTPhDwrOqyVpg/uXzMsBMtiv6nl38h1/zlCl5SALhe2JKVipi6U9L5hj7aB+8L19lvAgt/Y97MR3oPWcrLv5CrfLAJrIBb'
b'+F1kJ1IpkTYa1hcwuvNN+MzwxpTKmC02jOOO1JsxEyd6ZI1yffkQSsEiNdbdkih0pHKJzXN/Wa09ba9PdaDWm2LafnvKjLnvQMnC'
b'ogOLbW6FALxgFAED3mbNcTIzIiBZjRb7wnW86Fk1D7NgQgEBN5c6Kn2Kh214LDflOJFbI5SliMrL+opJT8nWIMhR6jiNl97NL0+6'
b'jpv30BY/KOLPXW52N8XtieSztQvHyZ7VVLL3u9ppXKo/+s0Qt+4NXvA1R6zPpTapxmw2B97aRLX1i4aLMjeGdcwCZ1PaCt5Ojxu2'
b'X2lYc6FXMaIJPmZmz+YpF1yXifSApysRqkq+2oWLRV4N5/7BRrs8pmEU8pHyYGdPDY994SwNBsNW7TTcygdv33aSwJiq07C63Mch'
b'eFpqwLACm4Kbq/iBzxRZFw6i7YA1Nv0qKUrZJfyrRW04qBkF13t1FntJwBaoFBzCCYKLJo/gutOFq7cuw2OVB+sk63DK1bTivnNx'
b'pl5w+VC3pgkNEm/BpoMDLnvVuL+zdysyLHgWNx9k8aztBwdvnhiBiq8mnFFc9J+Q/Gz5wdlV9clBtgsfq37c6eB6YsHVe4bmlEkM'
b'BBd1MgtONlAF5/Um5nFo/F5VG9Q8i89i9ywROtt8cB4BJ7OiCjbpeqD6BkJdHtk2zUt68qFOPU00o/4yhk3VAzymSCyBu3vyArYT'
b'Dex81rkDnCI94ljvZRuWCSR07Htxgw/UMDUR88Eu0wReQSi1TbU77eMjR/rB3XGCwbs2awgwpHsBJzeGGZ71we7kbBBuJm3EWYeo'
b'J6vh7nCKYL3WJupPF/IDFx+/hp0iFewEfkMyYnmDyVBQmne0kWU/46kvSQWe5vzo1DlkzdbsTmlzqOBVJg8C1WkOWgzO3LxMHAiV'
b'5yXGgNw50LNH5RgCSa7sIZYJbwQObbgG97uLacp/ccwHAw3wkk1meN8n4eSq8STFS8awegEM2+/idRyDxoIqhI7cs2tYVofQoLLh'
b'A4x2vwuUyvdNV5W7GV42Gfm4WMPDH/ecm28qbIsZC+7Wg9OcbE3kp0yzMuNqpGjdfwTcgpqGgubz68vzvW2XRBpW1b9hV35olTZH'
b'nlh42Ul0wY50CXWE33vLMDNlIuEWmzN9diF6Qv2sebe6KFRTuVf32LLZEsfdmxGn7G//3PfwSKGwJ7gH/WkWGW25e3OfOa4uJlEW'
b'uuqeF13vjFCXqtHhehwfNPfamvzNfVgFPy5wXe8gdJkYj7LmrO80LSXPC+vjHm8ZT2XelzTj0OTL5XpRd2vLAjC7vyyAs7dfMyJP'
b'1ZkajhN2ThVmLldMt2pnRTBKPIY7+U6rAez/iJu5IeQe6kPGykUtw2vU+pei+nG3mdAZ18KiPx8q6WbQ2kf9g/ZAZ/1GUNFTw7Sz'
b'tXbRAF1yFwNIYTF/Glu+heUbmy1EMIRW6YjarBsPVZmDUNuRQhFjFxrnSoCpBBhyBJXyepW1NImUuEy9uh+iBWr5adBl0RhpKDr3'
b'JHSpcFnorBeckiprkuuqb4Cp41to6LiBdok0ossVkjgCdcwIdTszKHtxFspI46HyfoTOpxaM6t8wGvQ6Qs9WvAJt+d7CmcLLN3YO'
b'31EfKuUtoevdWc9y60F3dBKBiqHR6H7axjn4akQEaakeoRLABJz73i6iAN0oJKMPNW0WaChWVDXfFF9LPD0/NGPQCi3vdlOryb+G'
b'jmx5aJKgK6hraZDSYP/1tXCGfSj8eUajZQF0DBY36MpPZJme0BFoyCSDuttaaGgFghYZS0bnenrOajcS6koXoyrWMzqv9jNNeH6K'
b'EiXTRhW5D7ReJYxvhB2afEJT3xeNpxjyB9a9s3jraCiO+x6gD7xoGTtGmC4GNSrqFaE2dkHbVCNgE3fMu7M2JZgk9Lu06zQSmGIX'
b'AS1xu7mEhiQoRfyBpicIgurznQ6h3kN+0+GGc0a0UIekyDzPVG+TQLrvpsnPZeq18n5KXNuSNQ5V8Iqt1nNM0j7fpduZCH4/eP0s'
b'SNLvJ4tiF32y4+HGq01j5+/z3pd4rNWn7b3rnXihuaHJdI7s+LzJ/BdCm/VXuYe53rUz3+UTHqiWRFYMVM9by12rySIUEuSt7a72'
b'47PH1E20YF10lVhUKTisQVtXVyM7A3bARadPFEdE7hJuZAiE0o6+346j5i/Q2e7mhNKfNydmwv0xtDi8kZX5ZzOVhIR28+95V0nJ'
b'v4Vm/N0Y9hC9EQdKZBeNruHzb4Zsh9DYzjm+0tuc9rHh2z3/UvuufWfl+k6fqd5unbbrHRPolPmoo7p7RzPUYv39pN4cskkCaVJt'
b'6i4JsTsiev0cf4A7RKXFegV/aRtizrt/Puk+FrjSG3PCFQdI69QIcGx6JJq02PMFG5LRv4aTGALLRbzE53sDRjuKwIHxBnjVCwEh'
b'HxV4Xq/pAqiJJB3ZaF9K64GFEmbAHtOikGvYWb9+PvS42PEBu7DzoUqAZN8m4Pn6b0iqurJAiA0uKL0AgT0eCHKo6QeCINBjFvkj'
b'AqmcHBfMdPYBrnjvqkfN3VhsI4Bov4LNUDctmAQEvw5YdjR2Fyk4+7cJTvYLDqh5AGdIXwJS9yawz1BBI/lGrUFjM3KhuUAV7QAe'
b'z6hesFIlABgNAAIh4AaEiHAF2DVnYa88x9e9ssO2KrCPUOzNZFWObQUYMVkJfcHP/qtZiaCnCTaxdqqsOE/jLCWbY26xKZ/1cJv8'
b'6PIP0PeeIaaiHK2gjxfkBgKxwAS6uF3ddjQd/woldmY1cgseqXWBPXRPN6KwSWCarnAzyG0KrNEjR8KbaqJM5VSKVjILQQpbjjtP'
b'OjIhpfxlAvFz7AdmiIoBzcRLc1nHJz/YsRoe7QxiDM2gi1TO7/5nQ0f2yzqFS7tgoTZcoLOPJtWegqzxJihTvGksGE3UmgMr58RT'
b'cIJbIJlsgS4IJRcu4jy85+qQp0ESogLNkDo7ZzJu+fm2o2W/H7GzUm8o0OQQAmc9mxlgdw+twEbHssAZVxaCqGc/Zr7kqD8E7Og7'
b'GXRpbrcCuWcWivYXzBj9gMnTADDJjhdoNlWBA7kRfn073SVQfW+AZ7n7ibLtJ8ASZVgCJ4G5qk3fOf2uSZh9ZfmwChsKWIoGK2Rl'
b'BwSSqjZw5YnARHrZJXs5/preM//1iF4ugdXvqIwodgTEThS4HGQ2yMQU6EY53VGmLr/iEzts30W7vbuxKMIGRLRaYGnfg0OtadAe'
b'vN5bIuXJG753WVTsZGg9iJpIbwZu2RdIY4Ow+9ioBa/tnaT298ejXLB9H0xKMoDbOWmDRG8E1m9iFYhhBb77gdHQv72jE02TDQKy'
b'mp8osUFSSAZd6Kq5Ov3jB0wfuEuATrNpqnc6gPihFs2uAmcNzLXRojHuXhOz7m9JLfhPDOa7euAFCTCqxL0i44Huu4TikRYRsOJO'
b'CYE9eU5jJ7S7yDtncRYTQ2yCkFhCvZqniPnenjMFXckG7018iSyLYd5+3rOBrPjj0d/GqKjsASGNetsq3hH76hjNfd+qhKAIqlAs'
b'E6dp1kRv9Vfc1JnvmXCcPR0UT8E2S4Hm3LocAlfdSyv5HMF68hU8HOc4O8dE8XE209wfiG0B6DCpQEL9YLvO9jC8smaZwX5B9Ncx'
b'v85i/bDpU7NHmgCQIk5duWtJH0g0VuD9lbNlNNluu1t5T6BsT0AKmy64kYUAXO6LNkjRfbNfeA/8Y9Wseq28B9L1YrD2a9YgjyiQ'
b'Uoj8QKr+BEaEBmvlXBhWXlsPLAULFzDsfNk1sGnJyoum/mKdWWPWwxB2/o//elpdxWALw/HMvguedx0GXXdQ2SCaOgLDd5GdNm3g'
b'Hm//PdDZlvyUXPjsQbxugbPV9cCZbWPCLnvBSsemQFdd25xMI7BniyIU9RNbSTh0ArGeDOZnynZYcATmfS1hkrfx584ICeSs1+/s'
b'YCERuOJ1bDc6ymYuCCgITO1awmcLKv7zMMhkhU9/i9bDR7Vp3rfBWecz4ndYx8GoKBDuNYPXFKb1j3gJYC15P3CkAC+yi034lsMR'
b'Ftg8syAmez7Jbv4VegD6A88mYnD265O0Yj8l59XLw9oKsN8/bliXTP/g0BaGf2EwvZ8+m8WyjzTGN+KEa1Tgu3CqDwYP61jGzxfD'
b'FDLozkiBK1w5qlA/sNuqH208B21i5wrMq90fN7WwwA/LdAPJEeypP5AchEBnTgHp19dtZjQwH0jBqUBv68vcjt2+6Q4+KYHd3kPa'
b'QfoCuBCClhdbZv5A31Iiu+Tmd8qfJEuypKakU05YkXhNoQLsYtRcg+1o5akEFeBjWdJ0mBdD2eVHjsLyQMIkLAVmX2hKE57qMypJ'
b'o8FL8vHEr8HcbCtsSruoh4qmIc5bywO9P+WE+Yllqr/r2pDc0ChR1ghWUEteajp9kDSOSI76wTJO81mtW9GY8TAqH8VlUdfFCqU5'
b'xMLDHBV2JuZPofT8/haeKbAZNRvCqFnaIq2YgZ11fr7RJgw72sPWEBRWtGwXWnnJxYbrYiw3YZaFE1anr1sOQBkbS1BwkAqiRm6r'
b'i6c8jBj45n2+OzH15cG6k1yBDWNet8J0GGVKitZsf0AJw+SgsDcIcRRgd3OCh0SdV6C3MIMQ3QGuYBk1uLPBMLRthAGVW3ljqOuP'
b'jzWa3nsdZO2yGoLeq0Ccshhc73VLHQ5sBwOmMFR9M9RRVrD3pyLsCFh8FBmsusdZTSegby81QcBzQO1vQsSQ3YXWAjf6UKqfXXde'
b'p5EtrLTKeh+CvmG935nLe5Vncxl+nGMfvx/HPowHz/Wb8XFli+Y2G2u+97yDfVQWtqSASLCFUS6we8zcRn6zObU7DxzJ9phtaL6M'
b'9V56Pv/rpwxxfgOeLyUsRQGzMHTM4D/ZbzqfVd9ZlWhuvHe2tlZbzlGZVK+vtPFS2t2WKF6dWpVRjaUtiJqkxXYXq5dIUq7NWl5v'
b'DyIVLI2G+vaR2iFE0NZS2ttJMYbXZeQTxMH8E3Hkur8wSY6DdT/ZonOvqiW9KEkdlKXSkVGVlpSWzl7CNj5gMhrUO7lkflzCluNF'
b'nC3rmEMtvrRBBI8F2sAQqNZfwFtmJxAZDoHWWwUkqyowiOWM8TaEeZ4AVgRnfjYBcv/A8xkE2voUiOSawN7cv2Mw+c+7lSENomUG'
b'+OhrBFb/+bZ1Y/B82kKVaP9zoUJYKh11ra1AIjSSJvhufRJyFWaWtrj1sxgAo5IpwNENmuB3FBriaejeSpG6brXwgbo2JhwkVxsW'
b'ZD3Otne+GpMnWkWMlmn07OkfSm2d0GBZDxSlMtDtVhjAhnAl4Dmr9/ux885LoNMVoFIdQIE+S9xh/AGJUAlcLhSWbAFtd6A4fg+k'
b'Isdgd98k/y3XO1vVIOWHIsIktLnKTuhAh1UoNf0XnUnPUN1HeNGFKLbQFdNC/w0ttNCd7qXHX92+MVqc90P7Ba0HJpCmf6OkCh7a'
b'43G7aT0FKhcg8EyNd+m5mRpof9eeM615gLP6Wn0oJrFRMxSDEhD2gxEoHA+lmlzoMhec0CUlOfkFnrMC4w6OA/GelkZ0Py7Vx/c7'
b'Yo34GXboDwmtcMUILVEoL5QEUI6cwb3bPRBoFFrd42+UYh+jJtwbZDoQZvlRAp1D0UOo+uID3f2iqJ4YbWZTEIo6Q6DjG2ENzdFG'
b'WGV+6BoxQr+db/Qt/aixf70SArdmktB9Udy0FWiJtjwKRdh2jEbPGujxCN+13kmFwrhgNF5jkylDDFnl/0EIJHTqQ4Cu9a7dSesU'
b'1H1ERnuugXr/oFSW5JHB0t4ARBXLRV9D3upZc6njP3hBCa1jBepotNDzoXxjKSpcjK577erRd4fZQrWp0OHomdGtJdmVjHJLAKpp'
b'5JBh0BuXigmUajuj+T6wrK7pGYL8UH/3e05wjxsd6kJLjU+RQm95RH2xX1lvfz4Fqq+BWvxcaBvDT3yswjdzkC/wi9xBpKPZUOKB'
b'MQhvy2pD2SbQ7r4Apfm2Z+PZ/r85Su1GoDm2TLH57EB732+t7jRjB+jRiK2VJru5SKr5ba+7KxgIWlv6VnD2Yl/lW7/iPhGYoxdR'
b'm1/bb29821WTZcd/VTslQo9d4wHOrHpbSKfHVChv9g5LA3/szi21u+vDMBFnwfFx7whQ7vkeYI+5e1spsTOlkPQVKMY7ocPZUlDC'
b'RiXOw/Y2+CTiKKEzzBahQ/szNUHRv1yydpPpgzrXOPuym1UCzfHG6N/BMuSkr9GzZfAc6oBl92u5NORri5jn8oPgxsYc2Tt916Ww'
b'W8J0SKpjvAZOfZYHPIxN4HCFUfwKmTv0rNaz9yZ1FxhnzYr3AkX5KIutXIvrLP80be45izOkZUeWTDoa3tGtb9eNVf+yWduy1Ov6'
b'Dgoz/hsdaYEW6AUj8iqRvG6lGWFSPBPFfpxSZp6rxRKu0WsiTrtpbVOasDVpINUn7yrXZ0RzNOCxZOUkzeBcFTiJgcgZy27jygqo'
b'Tl+ZzUA7THTRdGXPFvwSWMMJ7cHeI7CvLh/2mJ/xlERB0BCT9q1LBgbhchsfSW0tFxsP67Z9s6ycYeXcbGkPsUMWWYVijvIBb9B/'
b'fkH4JvtM0+A2h5jAYxd0g0GGU6ChW75yT7PEClTmW6CDjXBdus4tvtvFlhYrWLCCsI0lgi6ARH2Cn3MNf/TpEgRBRG3VgmLGCDDo'
b'VnwdGmwClbyVZUN5jt3vQqiNJZEVvLFPVhTy1IlB20i9WI8Lz0Zshx45+iajGXsieAKlOk/wCd5bOEHjz48xF39eQ7xCoIx2bKP0'
b'MDZtgSV4jAQ2bTBw/NjrLIo8IhNZYMQt73nmxaLzBqxRqweI6N4F69Y5pVLA99566PhChrEeCJ85YPfmJrCMAFtPH1gsRznaN+ZS'
b'ZijjlIdYDVj3z5Q9LwkqSzcknVd/k6BaPjkhg3OxbFnh9AdKxD6FhdyHZlUqVn4eu16aVrqb/SvXa2aiimDcUzoeuxI8WTPAELKp'
b'mmTrF3xN84GjRmhl1Mvf2sWlC5hGfVj1CoeKsLxFRqe2wJBrEZhDQTSZZyjW6HBkZocf4iXu0MrZ0fvDipc9WH0bhBEHBoR0mSoC'
b'bf4DVm3KScwi729r8SYGB9Hd7tTKIaHP4FMBG35nB/N+o81ONReAq69vB5ze15IFLrxXDm9WVvQ1lB3gOnO43n36+JQx4nUPBJa4'
b'n1rflRmuMkejXLFsUEUXgOVtyRkeIIF9vl1eDAcKcEWPKpzTe3qro8OlPrB5q4PH8105s2NZM333fibjbhHvs12ibWpY3JUUe39g'
b'82I821V5J9zZyIV1b2zGspVl2TruOXrm/PBfr6CCEXjXznI9vcCp3U7n43pXns3bu28IRQ214hEGFuNqL+2Bobregw1ZoExQzmuL'
b'PxhbllLv1Kw54DRXMMoeS0dCjZf5BhHtizrkJVTnK1iuH6SJBGhXYlHvlfXh6CGoQSpRFMWagZYPrZ43dGovH/BCNW+k7fw4ASa5'
b'jd/KSuXMDzxzXmB/DHPnvDvbI2Bdj6uNKHpgwQZGeTacPRB1QPT1wGM5GYwijSTFVsJ9NNLm/a6EUd9gMFko3I3FMkXs5LB5NqNi'
b'gCmaL+XCnPkAmCMYLpBjW2AzwUFWlcPZiaEwaZEqEHi8WWE52I6V+87CqsOHgY3A0hX7Wh39s64g7LhHzSTwLTAYHae6Vnsr/DlM'
b'V/OCKuQCXFax151nAlM0ZPTxwAS9u3hTgg48yeNOesGcAvdTwPLQBa6PbvDMBV4w1XVxCiQdsrsYdHcMM+bcHCeitBe2F8JSQLbE'
b'7EpB2jXF8SSrDlaDGAE0L50EhQDIpWIYg2LKzAY3LsOuanMxSrWRHkfWSbimiM5ZTHXCRWOLjcKGTH63dpaSXyBgSdTJAPbxwEpu'
b'BfCWbwHCSGTQlqGqCSm9rFKsHe9COMMNOrApcMLoXsWC7INQIB8fsDvOJtD1OBTPte82F+3BAu3wTOVcKUcjW2sBKGNwPwh0slyg'
b'VJGrssLtXYmpKsxExsJ2q/7r7AiMQSIlVXrL7bsSMqdKN5krUQ0e889gfQ8Ja/Gv6pvsP9AyVt6dT5TeBHa3FgZ45gLg3Wr056ro'
b'qsp99A+kak0eeLpvaBLeB5w3AyqQJGM1gXkL8HyAqT9HDaR8YGoGozTQpchJN1+m/WyBk5IawGH9CoGDunvA+h4IwQghQXEPpLQq'
b'YAoFAIGUooH1ch+xcOc/MW/sd49QXE6D803BItaWqsaY/q6UkohAn+0C1cAN2IN6p5lcNBs0bTVZoNrbctnmXi9tV9AvU71UD6by'
b'JgacsfjzlSPZBHjmSxMYtej6oURWCrC9V3lWCouCOEepfxbF9jua74sjcL7i66T3MhN5xOrqrjcva7x2hMHu6xhiyGPClCCpF0iI'
b'S5PwvXZKuWIGp/fjQ/xwVZXj78eHkf0uSqqaVMqmvKmyJYKuxfgm1bEJlxb92m+qwHGiAXdx+7tAqMsFthCsAJw0NngfeTOa/cz7'
b'yAx5BjbGosrSKW31eUEY4g2OcBPV/Hh+HdmPSx0EuAk9Aaq1WPutOmGPV66eyLxUOaC2VI6spZ5eSnPPWyoBn7vr0duagxaPMY5F'
b'LhbojKQUjgGjNwlxlSsruIdDCs1SclKeyVKdWG725dhJaoDM+FfO3Qsu7vHMXT0UK0aHi2Jby5Al5BCX4KVWHsHFu2ZrqhxW0z9V'
b'r8Vx7qbi+VovTGLZg4tURD34HNXZBdTHWCDroSZyLOXilBRwR/XAcO9NJ48G2abWEOEDHNsenVCM2u2yTm3PbMHbnbIJAR8LMZ9p'
b'/Z9jTUk7Lm21lPqJyIhbjFC8zRgwGl09o+6sF2OuMyuNLpouFhjByTJUZ4GQpFMfLuxtySscGKa/Cw+aRTw6C1UqlDl1td/rJs/h'
b'igY8LzK1Mzeyv16FSdGcAAlyHPPaa5BhPRwGKces8eCQjuk3VVCiSzEbNOcSNQlJqcGmw2IbLnQ0ukWafWKIakc2iApgNDAyLwPj'
b'/R9KPc+2rctRhCl5G+VQ1WeocsJFKCPhK/cSCBaXJSghyRlDQ6kg0tpNuY5WYRPpgR6FzurgGBQ6xX4EGhy5TSwQ1LhqgPNdYoIf'
b'X78s8ZpuqBbdLQdaq6Q0DlojityKZExo291DOpz5orgEQpuqiT0y8Ug12G6dZ91XE7HMw2i2zEdzPwrUKRv9CIe9m5tPqlFryHjg'
b'RP0P3WKbGmqX2h9nWMvzvFD6rofVgkFXU6cWxB/bDZSMgOx917VbLY0aOYtEWSRI9MU63wGaabc2Gh16x/TCEaI2QA3n9hOFJnXI'
b'mSuixsAcQhIGhCcwu/ZXKJlKocdXcs+/0jKULIjzqDlLDkpDbCgHMFaMrPpWSA1WV8OrbzmJZQKCpSYSmBLoEDX7arI39e5NIp08'
b'wLE0crzlNKMm5J9FXtzVYEKnKAaWSspkj7S0xXZ5QPowrVALmMTis/SYOZY2S3GqJw93jBp2XQyfiympqFhyqrgp4d/ZrZfISNoF'
b'q7pUlxrCV46BKxRw9GNPpI6CYyOJ+Rmuo0k/uzkzknL6bC8T6QAXFTPAkHYzl24JBzLwOdxl/Z03NEVxIYsH9LxhtmNx5ZsfoiXi'
b'YGK2wo+LFj6hZwM2upCfipGHKDPObIH/KDi7QTccYUaTbdBzThCloTN9EsgzTZnQRKxD6KAvxyN3VdUyhmtMzF7BplnZtCdSLmaw'
b'EdoloDKzokLSiWc7yNIYY4RCW5NHhitdUi5jq7XssmWc6byMKmZQN06ZlCZmYpvv7aJZhLWTgBq1Txp2qVGWvUy8sqYVELow9/6R'
b'KJprUCrTt4o4dMCS6cIWUPLdRpcOfI+cxV/JGERSp/y9c+7JVDp3J40Ei0eCngMyGSUoo4djhC26gkFUJsVGVKcEIaEb6GKO8xOC'
b'boww0LodgqlMqU5q8Z8uCUD5kqBE25fQ1lu4qFUEV7w6qEyWvVFA6W0bza5aqNPH7JkBHUnoWgNE4CdAnfEeF8boxPYEs1uyvubZ'
b'FCW7eb5JP1MhK6kCSOGgQXT09EGm6Gm3BzjWa2xDdaj9gA2uU9tmW07okJ5nZ5dx5rRO6vXUfyvD0JEv0PNSklFI/WKNDJTRpCzQ'
b'OF4d/QE9B+kyijykHmRM9b3x6qkeNJep0CLisE7KisPdI3epoJ0h6HPzuVwhY6PO/6Aygse6qOWUQYvllRhAfZ0aIO/YiCrCHUsW'
b'aeuKx+qpB01SIxmt7gI9Lj98J+r6H7BBtXZRdlyhTU3lGphZVsXbRpv0OS/0rUG3GOGaWgl1XlQkwM5uzs81WqnUwQI6EKITWqAf'
b'jZHV7r1MgJB8Kteu1Pp0LzBTbASKSHegyWn62ukBlxUqi3HffYhvKc4ik1IoMFLFgcgWQBfz2UL0ijvMbGLeqBhMwzsWaBJTPCiq'
b'1zEu1QYSH6j29331QYfMp0px+fbe1MmWkgP6xwGf3QNtFEAKPfOx2rCtjQDT1t1RseBDuWLCD1meldycO8mremrF84e7tkzAqxGm'
b'KNXOCMReYiZjqUMVfvAi5T99ElDVlAsN4odK2Xgh+/OP/FdFIs/hfmahWBsAdYB7YMoyV7dCfHGPeuVD1isbn6uzt9XkBzy0JNxW'
b'veCxDbfQY5yXFuOSY63rigfKwqnY7GffWKqJpPOiBlqRGDKaVwycxGfMAGx/NT4en6ybipjyj548sEolJapC/1JTDqRWaZ2LR3eo'
b'iGkHSj31NLrDtqgKTFl1t4hrVl9a3yYno1h1epl83WrKXVKQ9yawgay4qIqmXmJkjNVtHQPVmeliOjE1VVSEWP35q9o7TVPPKtX3'
b'dEjHVIJno3+7m5yDIkIuRIeDewoU3mGjyVXZtSZpoYmTjyD96oGu4OdGZhyHxiNroxKRE86PC7GE7ix+RpzlJs+9ko2ViAmm7nS7'
b'MWCXnZal4JhjfRQrYohlkzJbzzbQbSHaIrU/vSDqL5rpzl3OkgM9voycO0y2GQyFVdWV0gjacHB6uyliUZX3RJDZLFx8sTbFl042'
b'cTc/29mkg9UJmWIKMT2uZCWYhXS2TC/dosxSNeh9wh1p0D8RpHCOA5Dmfix3Qn93j886rrXGqf6UKw54jnCtLp5EtnEVMVnR6UMU'
b'wL/OlVu8I0z1XNaLZSQM8/ME3ErvEcmAs5l1QRw+3/AGWVKmHnm65sDBUg6MjwCh8w0zsAePZZgE2oun7Cn6KuXxV8RemrXOVdRt'
b'3jltlKZ2knRe/iIj0lwhIVZzv2GRc0Dp/o/dFpGYpgPjDJpkt15syQ5JkiW8Y2aRQY0fNfk+Igl7JDH2kHEpEZUoHMfH1yNt4bpx'
b'/pYi5fIj43iXrablPJ8piUx6x1TFTVo/jPIes6HJY+B2junir+mWrTPRE1txZOIIWUwV8BKeM3UbUEExiNdr0nziIAWOrh/l/+lB'
b'SJr82JjPh4w7pGCIOAp7uGWMWHnH8zqPTNBhxR0uiBEW2IzWZ/520zH9cyPLfLGTRiqeK7mHCIW044Lx2+gS+n6I/MGLS73XiDgK'
b'm//46chJMSm1dRHLJOBjp0pxZ1wwKttcqt7UXQL3iHh17eBG228GW/kaG1LDzQTOqYy1tclxRJ32zz1fFyIjDFTc7qONEc/tR8Cf'
b'+OaNu9DEh1RqmTfesam/lvRqjto4YiBw9yGzOoPvV9hZ6ki5Lophw2dYKjVDFzUSN4LYf34umzE2RHItcdy2LkSftORnCe+G05RE'
b'lCmx2Xsk0HVc2YHGy7MK64h+YvZblFZ/u+FHhz49zfKOuoRukrKK9Z5z55Ugrntmrbd7heihmVXNrK1W9ZbBEMsT1+clNT5l4ZfP'
b'j9icBktTd1ODpRWPDAZBnq9rFgdWKacmwt33DdN0SZblHw2K5pI63hnRDx65NzfIAI1V9SNnm/E+UvTRji8w1dW1nyN3trjEM6+o'
b'yRVWKXLH23YY+5xJvMTG7ZzNzLcNhoQDI066Sq4Dd/yFc85OpC7DO5la9mBn2tv3nmo8OC+HmqcSv0IAnt4aEWHV+CxbJe1kUtmZ'
b'RrjX57EqP72pzLyYQjGTysDwjMWXXH9mMn1+INxngPOY8zvcwKbOzyn50hLOGt1MnfH2nNerQ8EHbMdXblSK9u7ryo1P0iyL/uwk'
b'Ue0zp6DzdUagRaa4uVTYoCViaYbMZ8sdv0jdhsOVwILoagGKxgXsqgE1EqZ2fQaY+qom8ehrtUzKOCAx0/4Z346Y6FCXEOV5+XqW'
b'KoQS3eLnbWKa/cQ0eD2QoT7noo7DZVlSYR0uefU0eqmMrirferCVbIYBLboiVmQKPCDm4nQLlN80CHyo4iRs8zl2KLASDWnzOnvn'
b'9gZYZZFHAI/eJ+LxW+tg3vgkduWGj9JJgSL2/aoGRqiyIrg5JJ1N2xYVWZ6CzBXkfDYP5OjDnspigUUjD1GmnqlmX0oA5cDINY7X'
b'YekHJglBvnCLYE4DgmUq8Lb6K0Y4l9QQ8yTy7y/WECZGa/H4kjFpqMjYvAhIj0c4EBLg+EXosgWIoo5rmLaZ8vTHs7oJEumScAgn'
b'MQzXER3XwrOkS0+V3iA683Qw4L92V5edAyxfl7ZPtwKWcePXeKlYfr6jtOZ1XYfPf0qtTNNcTb4yXRYV/RkCz0m2Xeg6r4kDN0OL'
b'OrhjAzuwLhKb4QosBELrBVN36x+uoHZLMYF33yuqqOtzh4/j41HP21vXG07YqLp2q00G5/QYIf1WCzpYAFiQ58riYpmxdBRl6F01'
b'U0hv9+ssDqxsSpV2sZHbRI8+XB413Agq8Lgp+vOiT+JRu7ozXLvsdgnc3dmiUPlMdR9USu9jqKF9Qh1c+MC5RSFWl+a7g79J5UK6'
b'FjX3G3al7UEVVlTg37gtXAr6gjA9tgsWfawsjur5wvYkBVXTGQlEoGM9ukBrJme9VCzX1WNA3M3GdBZ1SlKZKS3MMSba8SL8wPmJ'
b'M6K5RtmFplAh1QArqiKAlDc4ns1ehFsnTTiIUm7we1T1/VC2EPmapNun0rsS9jE5cipi+Cn6qZgVAqlo5MrUR34pAPafriLd4OMA'
b'TFs11MTErGNC+B6Cj6Er52jzgZuq46baW8+qruCHXcXd1Ft/6W3nzmZ0JzZV96VXR/x3Gc7dRpEGmdZXZhA1Dmj0Iq03E5hL1G9d'
b'at+zIk3e7orry1S+k5WIGT26z4Epl44fLYiXxL03ehklGbYJFLrfVfBYJjzHMjXtD2y7awSRb32pP8MWDeZeqJaL0ZmF6f7DmQ+m'
b'JSY+1dv90Z4+tI4eT3R2CxO4K9MqJxoYlYcRL4ZEn6Ju5+NDhx/E6dIENw+8mKFMK0xbDXRxhncrQWOMinONBzpvPdKTHao/84dv'
b'rEufn0Lr2jEI247ebnNN7Ig76Y5Cd5Mm+iWyYm4MsSMqdlzMoJNn+7VEAWGdtoweZzhZoQCxUutjiKne0R7B1WoVwHgy8VpwG633'
b'cQztlFzACtxD0QA+43onBjUr4zJEX1Ori2klSJjZgMed621SKFKDaPrs8Ka8By7jMt6fyWwOZewCa/lxK9OK1oKX1dq26hNjI+2m'
b'w6pBQX/sbhPnd2/BgWaHbbv0bEaPBzrvolwYBdnQeaCTPb5oFlucuMTJenZHaTsmBysWeKq6Owd8PovZ8CcJydAYwHUW4foS4WWp'
b'cefIxA3f+RKLjb6oZMwlBIDmznRLTe/6dL5zFR1YCAB4NN8JNHQpjPrep07GuJczibXFCRYPLigEaAL1bj32UJHhDpg4TjyluHbj'
b'rczoFdH1Z/ezxAI1I8lCfQvf0uZHdymJ1j9wcnKWQUod90fJecRrIUVQPNFR1pkutgHOomIFPZu8JSOGvpxHgZw9ZB2AQ5ZlIUed'
b'7xIdSiCbobsrv6B3PvQpltEaNQvnfOPlenAkWNwyInh7Ki55MC3euczxon10qZ/VZOhkXiCb8/XHCk0XJuYRqMtbNESKt0JD3Y40'
b'TRfv1W7xD2fHiynHDqkijEUXsFXNeqZsShKyjI2kQg2Y9rS4cQ74OC6m+N9qDFNDgkFwUbYOGJZi05nr5foeVWW3HjwdP6UkeuV9'
b'Rx/SxdM/SGtL1kbHqzPpNtefTVROl+BR/KNsgLYDGeS8dFHvL1q3yDT7xagjYXT/Q28jZh1mg7Xu8Y7njFmHETMkJXBGb82MQ4K9'
b'blUVE37YcTopNlJUeerbaoyk6LEEKyYMllYD69gkY/ox6X1wVYDgrOy94L3uS0d1qnm2qMjXQaq+1I+q13JGz8GBANyXlUiBs60j'
b'DSIeCw0Ci0asIjYJy/ryD2ifW2CURII/KZUAjt31JdV5jyKqKWWoBC9/UeBjdMQGkNp/ZmiUhrgw0Nmed7vKpZaI7qhmTyUu+D1a'
b'UsqFi0iNBbOxeuRz5q3iuTJVUyhzrUuGYunInWJ1Wg+enisTptrhY3tLk7WHJt3ZOVqc/huZR5/czKcZIgZbr9zDSLfbh+jWB/Iw'
b'yFw4IyDYNteUHRB5yZ6sbbf8D8Vts8dJ4SS+ine5zpgsIuVucYs5ucFUcAiKTich4r2kpPh0tuwTlP0z1CFoLhzWjkphxyKdUsrV'
b'maLEx7+J+zhHCE1tMZDLwnXFkqoEJ/5Y1KUB99YCZqle9ZRj8Fm/y/3SV4Fl9J4D3u0WQG1tY3rSscSsbrmLehUMBSfPF6Q0zuGr'
b'nM+ABshclOhx0BYYYjDQOMfgVKzJhho4ub4WytpuvVhOpD4DHcVytkT8cqi1UBLv6YZSq1gnNPBiYZcUorM5tg9g3I2Q+D2Hmquu'
b'JA0hox2d4ZkeejYHK8SIfuw6VMi9DSWPjx1zvmukGJZORA/DTmF2q2OXqTJaajpZXUgXJnBRA4bQK0YnP2q1iW4WarlMHFVTWcFj'
b'ayoFa7iLKDwbHsPRw8ap6ZOPMWhDjsEJvKvYI3e1yLvghw2/J/kbXUW3jmouVQhrp0Tsbs0Hz2UVZ2o4Wo69vJ0Nsm+nbtCjGRaT'
b'BEb0uQR8nGn/qJsMdetE9PaD4bNZhmkUj8nCZr29m1MCsdxA16ScPbVTkk+q68HNCuPAbZkKkUEI9I0Y5Hz1OzoVKE1TFKrlHJNg'
b'qiBdNZ948j1WC3vkVAVJJl+V6gcnm63AfUaCpLHos3Iz5/8Q4HZpGDDKrAEXE1a3CVeCfYtGNqB/cK46/Ki+KDu8ojbZdcVdn/E/'
b'koO7baqqTu5ik/DqB68uBw343JfvhUNfxVYMQhl8jK6F3K1wSYjF1ojgbdPNwSxnUKiA2dJzyyqBSB9cpIcseF4r+pg5HMzyAKtU'
b'UT0LgLflSoGbJfia9hpvx1XB6Qefo0ZGd53B9+HRmZ9FS1Vpdb92lbxs7aRVBthFj8upvGGtz+liCBjohoeo8DTF2NAi+/IkU0RT'
b'gH0lV+W3pczm0MJoOvN13/SEjYum5rpskRuniFm1s3+sXnVGH59/Bg06MN320zDaTx6GCmDpsmSFAvaDETVpARMbi1QqMUcXW5PF'
b'rrYLUVhy0YDYM9Z6KA1MJeAapY5U5kAN7jEy3XYxuCUbdOvsAckhv06mxZp7wMla0WeLQvVEq1RR/fpgKheb4a4SL4+uQIacEWWf'
b'XfEmeHi2AFfTl59Jgx2nuUim/ByAI+Ayur5cUbxmzjf62T/Y2G5Vn69eHBSkZCMZDDTp1yTKW+MBm/g4lSCuO0XuQy+1ojlMG5c7'
b'IYQt6ETIY/qs5oFTovOE1RPSW1CwbiVGCVvGPjWU6Ybs8xhJ1YXpQxy2gwzlvB8IcduM8lwVVU0ODJXbrMTjDvu+ofgObS6puXNo'
b'jpiZiKSQzzrbkw8JzsaKGhtZqhHLVNoTVYnHYz6Mt6YRbCUzUVK0MoAhIEj+o1irnaUFLSo5oGINmqZsxVn4JFTSHtfwIwmGDrUY'
b'IpXXM4b0wxJlrS3BTnpzkQ4o3jEMNXE1Hnf5egZb3QnKnVDD5D8GYxmtJ+SChUpqayuF5IoyY13cbu1O+27ZySmwmz/BGBwV0La5'
b'/KUrAdvEV3n+JdeHDfFfyl5//gUqvKKxPB7NCneh8T2UHAp9yiWpicSLRYy9PUzprI4tFacEoeKkl3h8YMd8hVW6V8/AKXawLaZW'
b'YcVyP8ayR8zlJuI4Mo4dJHS6eq0psUdGkXJE95kGtnXbO5oV/Le7CntJcPKWm3rdJdM8zlRaoDSg27qbs5ZLv5tMuxxYq2L97LFf'
b'HDtblfECmwNUgqAeXp/C4kIhkxUJy4PXvbGp+XUWxW7PCDm3HWlBC+VgsZzHqyYNNU1bYFoCBIlK2B5LYnx80XkPbwy7TQez/L/1'
b'jD25qHzAtq7VdR5QdKU9yEkCq7pHxAVixKVyHN0PxZ9hblK+Yp7UyCyQ5T+Y7udsRPvDNEnIFsR5tMVPU/Q7wwWJWORbRVjk72Jn'
b'MzZMvZrXM6MpW9GEIGLloMJWt1vRiDLxDVEOJypXO5pT4TnRtuZQWBW0/HTyrn2HKkHKRl3mG9jQb+QUmNTRh4gZUw7vRFh29vf1'
b'JByHCNKtJlpHp43aXjyfGGhnxJ4D6+J1LGtfjUCanEwti6y4nUDSqVm5Z+q9a/iXB+vFDJCBiYOl6x6PATE/jD5m8ZfGvoi8/Kbh'
b'QJFLz1tjzTyTEZNMTYtD9xN9N4Ep0Xx+92YeJvXnNEvSle/i7I5THV+BVvfyMBNXdosE+0+nJ8mqN0ySJIYo2sub0jGWlR8fqwU2'
b'tZfooed4SIpbKV9Al92CZHZoGhiD5YYHSYFF6csSTe14UNLqW5BAxfOq9E47KlvvikjYWQ1a4/Dn1YdNJdYJWDrUxd9S1bdU6BWh'
b'eGiskraS1azxY8zLZ55NsUVsnoWml3qzIcKSlviqI/orEIWEz0vPPGq6cq47puycM7CuRarXtfp+UNIKR6wgYpFFInr6eOtGeaty'
b'01q5a1lMylj2W9y9Xx3eJV4JQuE3H9yrKMe00jYqWvrrqrmpt2iaK+W7tlbPcVPHS4HtpLnFurwxZNaUmZ5pCXeMdzELtcueNWpl'
b'xmNUnNnqJykRxQfbSROJ93vzdfgTSauUwyRH8qmJdUsF3IF1rTPdT3HprTEt201B21Oihp6fP95ojYZ+5BaZ71KIot5U1vb0KqHM'
b'DAKhKTnUdU0cEkFbpA8U2IyXHDrj6QbHDqxoVegGR0xYYxrwGAex8EbXRNwaMEe4nerNrT1twb0srKr41PUhIz0svt0WS6FvcejN'
b'6ndiz24czkl/vKcb+QPT6Xw26sD0p55x4YZ01WkmLbONfl2kfbAGNN7xxW7qCHXjoRtcDrQZ0zeWoNNNyEjjW9Ul3qYMTf1GiZRL'
b'1T6Q9TltBgVWRfWbyrz5AFny4tFGHnhHGoOH04WhA2pIk5U+cWP6U9el0GAXNyhbR6UuKbrDAtPCo9l5RFaICbf81+UPJp5vKHj8'
b'SQbRnR1ysYiLBDeiFPCeiqzJ0QYlJT1F8jBNS41x9YZv6Wplt9h2Bqmm1B0Px0A1Hf7gPpK6vcgq4emuC8NRHMmmZWUmDTIjX0Pv'
b'ZqRajjVMcFDRL/qgUjDDAsvWc1KlmW180MMBV7fzO30HcwtwKS0yUyN24PP/afHdkVEIvn/QntR2IvRsYR4D93IodEIQbLgZHxhW'
b'm0gpcJTfF04ViBp8SAcgZ+/RaQ7banmlR6pss/B0/MgRYfJjTJqfqUulx4k29QlGonU0h/R3hI+j6wr4GLZywYGrK8VHU/HWiPD+'
b'mW5Bd0nHYlOtwaTSr97ZtymhK46eq+1JLpzgLpHFrN6siJIrZubguToPnMalizCnCGP3cZ2V0WxKGp/J+hnHaKLbRVEyWq76JQVV'
b'RlGivMDJTv+QXoqEAxnkzIVY18dO433VuN59OT/BFEasgGHoFKwUhOPbMPcG+Y96n0vcCrXmKwan43B4cNp8fNoIppHYMMqgLQgP'
b'84jgeRHx1SVMzEi+GF0tCnpGUjAiO6beWgv+aCKGkQ0hdJPMTpn0ffyTkoLzxXrjN1wvEmm/cajIVOef1YpmVSPBc6nV3b1oZr5V'
b'f84oN7p/lsC6cNraE4DP2ZEfN3jtkWnBykntEkidL+FbJHKyHkciTBLxo8cRMTEl8HSmBeqvHifTUCuGJhFu5ejBqcja9/Q88Gom'
b'8BE8PD3HlkCVuaj0xnto1CM5UeO9UOjvWYQ8d33stJ2eUCcKOEU85aBpi7QCKtbJNFtNnOQzbuX4HS0Gz4zYrCu+VCJttix9UN+j'
b'mH38svTxfYv0Ypj3GdSBwEFMoUdTI2yhaN8U3+HZ+ExUWfQhPPQUEdIMYu7lZingkmqQlhZS1U570DLZI8YzrCOsApmhRphLQHvW'
b'pKXMSZbtR3eL2E3A6LmbxFYhjhxjnKP9brhSq5z3H2b5w067a6DDwm1DAcd6tdavzppgaPACXivO4EE1P4wkkfgp218IWM6w4PN9'
b'TDxGw5xCHL46x0QEXvEl2JLWfS1FbZf9DlMcuDlrLMTpnILKMS2K25TLvZdgM2YQSpgNj2e4jyqWgBr3jg6AXq9gh0IHp5m3LULO'
b'u7ZAjy0bHMH0Du897oOOKEznOO8ERgl5ImhrkVNgOIlLwDuY4In8tayoNMWXIW0CfJwZLZYs4oRwp7EKeu56JtUiOhkOfBZmCQ4Q'
b'+gqvxXEcKm0jWYTAcT5vaRXdQfbNhvAPyJoXk4CgWrqv4dK6uVSSTAsbBbhc6XJ9MGFHwGxLJeAeaSJwOLCKyTtGCIMCQwaRDc/s'
b'VndgVnE2vQaJ+3rh3Uz1gdr8W0gEZVfdQbwhfqiwc8yK+g/kdBw/1/yxGqPhM313wMiLZg9CFvDeu3iHuPetHhGzC4Lmxq2DducV'
b'QWFuyOLCIPBw7bBBDNjozFfswS3Y3CBp4Ry7C+gxe7PRYt2VofD24vZ2wyTyIupdOYRitLVrEMFmUvSDWRS11zTrUzYohXcr+Lk7'
b'Lom6VSm8O+ZxCTQPs1vQB9F2/Y4JBDgo/Y9GSm/7rm9Py6nhgTrdlhfOUXahlZJ84ZRaxGjZemdK8mrOsPNu0uwA/PX5FvPuuQic'
b'8iNn4j4y56oqUvgXelvfzqfy6KVU0OWYTkkhmfSJFeztwHeNjXEikAVCx2qMJWYxXUd9wN0tYZDUnZzZmGMXKrBKLjXH/4EUTEsc'
b'EbH9JJUI6uamjb3Aqn4aCyv2o3M7imdDEfgHk89Fs9w1xCh6rfJqIGq3oaR+RUVkzohhs4BZ0ClhJIT9dSwa/YgkwXyLVVzner6U'
b'YnsUJmiNgGiA24rwICL+B1saL93Dn+Qf+4zedfbSNFakVpXCjJNG9VbsEkLwP9jUD9fLhjOkbL3lnsFh3ON8HJawOvtFGh+keMxx'
b'AdM1LgqRQXWBrHlNQtidazc6w/ID0x/nbk/o7DcU72a/BtOyGKv6oEWk+b7D9pZEHk7+BCaX9JxSgXWeT7P/bGfWqzCm1zVvNy8O'
b'hPV9l+QDbBFNLRM98+rtD6YlUUIjNP5Ws79AkficplgBJZx6Q0vfr4Tzj4uGcnhXlsc6jsa8Vkoe0YlmP3ErxlNKHB5AS2sg+qu1'
b'u+21nLyx9SVoK79w3v54xxELQPfXTRHJAZC3Y4DIRZWHLemZnaMkMP52afrXdhtrR2IHhbkCJp3QLCEue2aQJHxrX0+y5tgCFKdj'
b'l4TEC2CGkh1QWoTXU0EjaPxKomvNFl+iPpB4PeAwnduQ4g+kuVuEmPVi9CkKHO1atIkSjzGkzVNrqA1AQkOdzE8SIBYdBVTuX+BZ'
b'hvfKc/tnA5QYzY1K6NJz8iLy2ZKFuwBnpnidKvbtZl/9ErsYwqHHyCh3S0FKQBrPbCOfp4au6fxVEdGE7k6DAu78VJWwVRDdU2KF'
b'ilTZ9tbvrU6J8aj3/x65SaoiRUx+UzuJB9hS76gilvIGAedPpuJThfL9XjiztGGpTL7MJ1wqWlbK26NgHOy4MUsUdDPdT92x+sf+'
b'VRz7bN5hZJzo6RDYnk0GFdl5WeNHRTrlxldNqNIwrDL1/QSXkqhlKs6Gm609/6gUAlyf/ysFQhQGlcq9Xi6x2PqjaH07Mop7miDb'
b'ETiDHV8WFiLDTWwY+U4ANDTRtOe03CE0IGoA9Bo5foO1OU1rGEmS9RxwK0CKVZuVzFe7p4/20bMs1Ms9TJ0M+xt6JgJ70DEnkSQh'
b'e7jVM3S9a5WKKXTYbyAqSSTwHFWEAKv51ofaU6AII3yYrjIWsUbqADrJVTfgAw7EafXnKup8fj/ppR9WZ4v5J6ql0YWVZk8DlrrG'
b'ougUF9WY/8zaY9sKhDUmzBcp0Z3TdyBz4OoUwEqvi8ARuzDdY0RVfkO6MOX+vrp8Ra7R8xuzc+r9RlW1Zo0/X2oSpk7mqg2pJ4vW'
b'NAhndrCPE2HASh7eG/YLHvRzMJ7fUnYoGLZFW3ROFcAakTDFE2htGxLhrJd7ulAIK5BEQYxK2QgCrTMa1SLEUES/CHhFOuSxUJg/'
b'k7q4L3n15ouAZTTM76DHGz++GBGkIF8nbDEIlKpqNEwa+owa59BUP1C/cY+BHrH++lhG904JMJ0jFiLis0+uS6x+3pepmnezwvIQ'
b'oxqSBgTwZq9X86GgVC6Q/GWM2jCIOB2L6uBGREc4e7PAcwOX2H1TmgW9Ma1rOUDKI4WV23HG30NKeo6vTsrJomfZBLxTYAn5FuIw'
b'51Q+V9LXtL19w+fWOvZWc0lNjMo70sGrrdaPypZYsTK1J9spy+x0SmNRnzwiENRF/1J/4oh79jGm/4BaZ2ujDu5zEb5WsLNQQgVE'
b'By2to8SzXfUKuOiC29omb9Dl/DlEreWnWmGXoACSkZ0Caw7CepGhnu1jE/dM90Ir2mztiDdkofYKNb6u6OmyR3KsA26K3dfEWYDn'
b'zKZrFmbsHBBsZOeJ8Hru0UeAKU/JlVB0dinvsZrhSAiW9PR8n2k+ddM7XB8JGmKDZ27mNzBc+eCSuo4FJKpyNY2KwjIeQQF8iQio'
b'zT7mlQ2kahQBmjfyme8ocMHbmVasmKXGElok1adUA1x9SdJzO5ceKCVdUwPU1+uEx5YRlP4Ra2jITYcfd6xl9T5Wum7a9e5oe6P5'
b'kaKdPO/jIWOcje70bnmLRYGRUekOESwF7LYkSwhQ93hsNXogJHFmVh01Pii9b2KjB52lfW59TrT1MpjrWrAmYV/l3jhE0o1SsPSL'
b'wRRicyRXBs0A/P3ZWVN/N7zIW/2oYzsnSroRRpgzltFq8lI5v8iyamTqKZ/7Cw2o0d5q+bz6Za01+Sb1BgbUYy8wuaOeVMka1imD'
b'HCy00rrE45iF8pxR6PPACfqVkLI778RnE2XB6g7LlhBPD60SpVfJ4IrUTCINvkJ9sOYXheQkLCFnRyXBuMpK1OqFyN3eV28Jmc8Q'
b'Rizv0lRLCCtSvvG5Q5PNTCJbZ+/M19HxYgBN1+WbxEuGhetQnboo6XaL0e3IpirKUPu2uFrfZscaEldaapdl6YWVK5EQ9QAXqIpb'
b'vfqQJYQFuxQDXi6mwAwi+BIzCIVk0KgFX/ATF90qGpeS0B0orTpL6ExvY5M8zJKIIDHnK8BHXGhJlWuy3zpQQ0fmsiId/C77hYQr'
b'frKuTfk5DOd/HYteMmSUA9+R1bPjnzs3FzJiEPiiOA56jHxPIAbonvNYlLV/WZJCJX6MEa8TlG4kj9FdBE+OYFq6tih8UK/a3WwW'
b'ilzii7mhhqIM9RBONYOjEiQLMScZGSqcEdEU2lP9JFhu86JZG1nxtLkhb8JDRUptbBF3ZGujFqFtpQgPjygAy+KtNlE8I0h21Lec'
b'bu5Shde9+Za7mUsMFr0Ldn3X5RIMOcZaPN3Z/l7Y5HjbkjrEsutRNzsWu0gTvVmmOLTZ5BacJEfL8blMTi9xm+MJjYCvmKSbgWgQ'
b'FryfOWmKXWKJ/ENvIWYiON0fbdej3vQ2dRK0wNC5PXgo6aSrOezj3mGhrHF5ucFO0Krm1iI2sciXYZGo1Mi3Uk1OLniqYcdPdMNb'
b'G/6+vvIdPMxz4CbWaQ/efUZvJ4nivSRcnAv31GPwXEt4bjMR0xctHRbP9IMKrepMKoophBZ7ypaSNkz57gcrK66r244g0MQHhVve'
b'/9CDEWqqQx+pA8EwhD7YfJOCzzluSQ0GUSIJuElpwy+9imRDN8lc7SGhUaUGWQ1PnGDBJKBTfsNE1FMEqoRufYsihde9F6Wme/Yw'
b'KYX6kjopRTaGgZzH0wpDImgYnmvWD97VKFVSceNk6ZQAFD4sID4mqTFlhoDTipAP8iIFg8JwZDQpDc2iVtUv7jcVJ9H/WvQWKTPY'
b'XhhTzbvVaGijoyBS59q6bRjVSrnCIrVmaT1bAiwOR2rzpET/T8GPHZFaIbUPz0jAkJ4L5nUu3UfChHXYehK9Xx47iRU53rfaCbMm'
b'UZJgwQjplISQKOhUTrbEnNixzJOL/z1VFNFLMcY5fIK3eMjbG+I9JACyXOE8xPZafefqYQi5FYSusrYcfvQa2lMikGvFj7YYfCYf'
b'D7oZCNVcmwfMew74fKx4oiy7QqNI2MAacmocxDMWXOe+dQsUV6vPuKi7stkaGJuYgsZW8Ktf8LyxapTafN83TjdHhIaYPY361j7M'
b'fd3Xm9jQi7+dLTEGp63WG47ybUvvEHtn+k6Al6g8i/g0LqX/GOIS9WzBhTTbsODjd3fDc4RaJClvM/0XdUs224XOhPcS8Fj3tUC7'
b'vtUMWLRZrdA8I72tvvGzTUPrawkv4CwCdsHTZhJjNDUJMoZ6ruLWIcRcppkgd+GmQuCBsRlwsZrcGFKvUDXPlpln/2cMkcE3w7Ve'
b'8i5OkRWiBpT9xloErVVlPuh3nqVT4oBCg33fW/HZLIIs97zKP1zBUDe2HHNl0beE9HxuFfJSSozDsz3cfD7EcrFTwIgw+04SZR4p'
b'xqAlJN75oC28KxUtLvzurWVAv+Lmqy1X3CeR2h2T6Uo4cV05B3xMK5ObELce10Sm2zK6mDlnW6RtlmijWsAr311eBf2PZqT7JUJ/'
b'0Oq4dCKXiwz9I1Q1Zlx+tdmGOH7MPiHdzVhHGNX7knX0HgHtgScx7xhpXI9v8aHzJfE4R5gDcOItsIxEBBa8nSswEZVys1gwRGgP'
b'UL3p74ibwYIJPUaKrC3N/yj9BjzdlIB41PkQ1SV7I1lcRKi2IZFgUEsSY7MtuC9TpXnuhBR8PPaA280OnsNp+OHhjFixPKeqFlbU'
b'8VFH9qm0Ye8EsUMZ5ioTXEYKuNaIFUIF3809A/XCiCTlFO1TCbjs/s44KpLr5WQ4u+m8Z0vFKDOMC93jfDpLuwcjQ7n6tBOWG1GU'
b'ApPAy++wGMcvCWqDc/zUe1j0PtaFd/Hagh9huTxtOVTUAz6rOQVMzWR8UpoPu+s/COLVsLapViruNJ3a2/fd5zEKLzxD5nWoB0Z1'
b'PjD8s/u8Tff86Yy6Pbg/VuxFZ58ZAa9YiZ3+gxkVgXRD7AufH7hwbte/YuUm7wtThHX7LuhCr2/AM6owBzLJTRMdA4GGywuvqEQT'
b'E8X+s0KzL5f077prrqEP66K44xM52DOsWhAVdOetlHt1UvOAB+nsc290zuWoxerZZv6Q0aMtB7jtOFz5vOs2hCOqfuEzr25d1CAk'
b'9EYvxU3Y5931EkU0/Gaq5cIh26sH7S7ckX58f5sLtEAXLje3NhRHiH7w0et7foWxD8qhW672W+EouGhoy+u/q++PIXL93nk95nRx'
b'g/fsJjzS9dsHl2D3u/pGsvZzMcxFno0vlL1FCW43fcM/9O32cXY386lomLhcRR9vb4VaprlfewRrneBthRrBPX0bOgQlyx3YZ6h1'
b'HxVjUN3d8Ab3J4rXoP+58F0VRRrJd4x6y3PQ0MuSfKEB+8yPel9Aj75/wa3dF4Ce5XBz94hOKw3SxVVs+Lbm6x920ZemcrLPN3cJ'
b'1c0L93rfwNkO3TqOWRoRXlHe6BMJva0tQ4oRpg84Pvmx3Np9Uho8sru1yQs9scDlAmrB4y2Ls+ZU0KhBxp+JvghuukP6zOL91AWH'
b'1GkMz7cAJlIBwDhCs90JsGLDrPaP2hudNGF1j3QJfS7/aNJRL3jue5PIKOhepIT9VgYKgT3g8WcHOD+q1Vi2fP77TbeXBuxqN8s7'
b'xGQgmwNYhG3xQF187x6jt/lnwgzVOhLUQjP1zUZ5KYKDO8NLXcEFomh8ljt6DdkpuMVgE47RVVSrIj3CjxSAhZWyllRlBMMEGDDU'
b'OSV6pGcEFcUaYc4bdVS/VQqT+mghJgYp97omUPA1KUzr9n4bTFPbcZHqrg1pdZoX1+ipa2V/t04ZjiolZqTFhS21lNQb8eJU4IBS'
b'k6s7soxtNRGeE+Mdn12FOCqz2JFTdzJRRTdnCwsMPmJUVtVO9kFb5KlVvQLXv7oFNoQ2ehyvtxCn5qjXEUaeRj23xvS3S1UzNF32'
b'Zz/k7R6qGgJcxlQJ1XKUzUxp7KkaBh7qD3OLSyWK88ydWyNz7G8HkYQtlZe1FscZxBFblSUNls4HuZTmfOVb7bNUdq2SHXqGV5hy'
b'1NLop+eo+8NUN9NG1NL4b1U1w8l8beCiwhl9Ajf8BaTrVhi5TQQ+Gm7XsFmFbTPp1mdQUyLjtxWlNMaqG26j8FSBtKXZ1a9avTEV'
b'g7WzycbqN3WQut/cKaiwIq6XmqBDy9qYf6P0/uKMe6nVuiu0/aKJe6k181jI4U0Jc+9w3YE1vSxhrpMzEn/p7ztRNpCAIZjlaj/E'
b'1FeT1NT/RC6pzCQq96+Rmu70/4/ckb6/6tfs2ONf9/QX8d8pqPg/ke+e0n89Xfqvpyv/9XTlv0dK699PBy3n/0RipD9/dZ9O8c1/'
b'/V36r7/L/+fv/i/y3VP999P9Qe7f9X8/3R/kjVQcw1RtxPHGVr+yx2KuxihUYDVkjzsUbuJf7k+pfoohiD+vOYpIEJun1emMKh+r'
b'XQH7LkEU75LrKdCfQ3r91PHQ5lObX+W4YEM1nPUGR4lgUmR9zObjFFnFUzk6om+AKQRJEf6gk4mSiVldkQpYOfcF7ssEMElFQ41C'
b'JUTb7ndnmpPiaRRnHNfRUrCkZJc0p8npOVTCnx//4By36tjJd/opc3Q8V/qSzr7m2WXe9CbwuP05lgG0CBONaLaTHaCq79VKdXWN'
b'WEOktFRyMcZ8C2uotIRgk7kkpgo2yPvRuhVJB4ELA0CaV+sNmn0uIRPdRggaZ3x6tATgjQvmecAKoz5gOa+hhsT12aLZNTPtUPvG'
b'ValUwv9fIsAPRWpK8CHjXLIAn7Y4bARn1EpDT14XHCqxJKDSI/ymZSYvBpKB7vS5wEJxopgjHCJgqq+Bjbn6axRW/PY81ADcb+Mn'
b'fgv/+qBoI+c7gNm0yk/8k2PfRZbPsjgLiMnqWlKBWKuACHHEe6XEfqpbn+jcHSCLhTULDPoHNgEE3X6Qi0KfdaOhx3WogGW8om0i'
b'd5nybpWb++8BpTmLMNw0x5lCjwnJka2P5ij4VhkbnOh83sviMMQqN6EIR+3uDgC7H3kxQoG12XInFIa5rqqREsV125NZ2E63jMzE'
b'snlTiXI+4LiHVYNhfyuNk24urJ7JNAHPr7YvdMisZvtfbX9xRoi5tipMyr0WJnTK2+FY795WFNbrcALyctoMS4DCB/Y6vcY3KkG9'
b'TMk3kp9p3REYDT9C6NkNSxgEXVXfFKNQHloDRdbKdStJut43kLaIQKrK5UwSx50WzRqEqFEvhXvxokkdyqBIcN60EkH54ToZ2Hmf'
b'5VPUeEDpSqH6NYyfsyiyy1zOGHaUKJuadERnl4F+ATfoO63vmm4pwtwqa3JVTZpRVwbaVOUiStNQgpcUJRnxg64SHYJwnuQtJvQh'
b'seT+0jh0PVXVxGCe7wi2FeoVfzlZUeqhUogRmsI+RpPvvNrtEY7feG3pqq4rleAgwFjDpi2t6XUSlaxhv0prkzSy6ONHvSjt1Flo'
b'T5ffU4b2eUKX4LQZhV+gDfkOobdLj566aa51PsIMX0wMdmJFl1rnXXJqzUIqEW1kGvN3JCnKotORQqAS9f6AlD4ApRu2Y1NLqgKC'
b'eu2WWU+l85VYIjsXvUlCm7xz4BFFnZPeLwhjDPcI3BoWOaxgqj88OL1fTbEy/oHinBUa42d/mDEMhFwahuYv66cVFQUWJ2GBddj6'
b'ampSYvTBJ01xk6k45jxplquRKSfk0Pa6MCUhcfVwCE2DZHHvFhU9XsaDSbdgjrQ1Hnzx2Sk4O1VqWR/LcKNOy3wQPPoMyW4qb5Qr'
b'0dWtRh/RROktzRb/0Gme1/XAqccw5wWHoHwVy49RKicverZpJ7kLWkFRKHWmH8tz3bToXKFwTkZzpLi+nk3nwSL8LpqGJVmffb4c'
b'YlYQOTzl2URCMOJmaAn2zUCJMP2pESJxxfw5xwl/+ePBz+cgomG1EAs+F4cRQDc7mXv/A/kC3Q3wGP6m5B2mzTNULkf2DECGauUP'
b'vtfmK5czuxREetziMT2b70X92XE5iqAP7W3FjVezyGiItsfNWT+TWEqgqcbQJBR8I1Tv1BaXp23P9GxZIvNuTi1jPz649XsnJLzC'
b'LlDsB9NG1y+X4xqNCpJEjZPnOeTQZazIW59Nez24YrEIniNc9vMfnOuuE+BUvPcC7AwtG1wJy3Gol8zfTfTA7cGl1Eihw+oVGwCJ'
b'3hz7iFiG42a2uLfjHmkZ1OyXwG08T86u7xNIhUVcm67M+1QzfZvxD6nFvUzILabS01t5I01yjpKtxBWw8pcP9spywXiQSk0SClvy'
b'7/zDeR1xM6QfRo1hSNtr8sO+eT75NNyjq8nwcnp+iwYxXvoiUDbicvjjdTOSt3U1Q1Jt5njwOTPjic6zeUkwBpRFhmEui2lOZrUp'
b'hUKVAyp6mtCCpYhc1EDqHR2zzhS+oM2qMEKbV22y8nhY09ukePEP584VPRB8VmqMYk144E5pZo56i1x3fnAV8byulhXg0RGkFVEl'
b'dQs7inakg9NUQEWnw4xbhLJ++mXR4t49szSE7w9jbMRkWZAqZK/ERLpJJ7BQugMCTa5eXijEnxN9R/3EdIOv4VWq4TMlov9lqd6h'
b'pPiHnsyaCjx3TzHMebfJw1Datm91RqG56MLb65Y2kXnbh5daOVQ9JEX7XDwK3XOO5Iraykf/ijcUMGe1YRUMpjtGiX4Q8DOJt6Xr'
b'kWPocXXkQ0BDPGvprqhlpS+XLqQc6DkMaqCtl/xGtpANivZtmAEWlP7nQKfJ9Xn0ndQ920XOUy5I2Eug+j88LoXbSp0ySbPdFNBj'
b'hbB3IPFxFvR906NJCxW9kTTf+29Fc1g+zQ0BLzUcKbe7teOtFVdnmkyNVu+9S91FKmtZ8A35mF5qRBJ1LGi7zDpcfR4gWwc+DXOz'
b'gaKCGui0giEoSfBsaffliAVopwLB6KTx7Y6c1KWDtHtK1mUCxT/vknHvVpEFPKs7GTxWQL9zlFrzGOB4P+Ob0udtXG13l4FrRjfV'
b'+CzV3V2QFFuXBPvZ+2I6I3g+Z6AtRVcyOD3PllU/B3ksRBoqWg50WC4AlLrAIrn2FNRpoLkqGQgKW2uMrLybBNvFjx+PrXo2MiQU'
b'S217TqBTrHqgJVmiFLRPlTwwAu0Xb2TYcSyUTuVji6uJXgVanTVc8rloxvtn0DBr8hrQrNZTofXdMomkJtjdbjv2mVVlZICOGFfc'
b'31zZ4MUoPUCosbNRKO/fuLWI3Vw6FKaCXyLfw3IlPbRcQifwmEjZ6DYX2koWcxka4Jy5b6ejyk5nNCocKd+LU5POLmBQDbC3nqXM'
b'x4MtIM94DNMrBJre2iNgicIWEuVkeu8QM4sAWKy0I/YyMaZjEMCDW1vsTqSNYBEUWvr8RqZlZ0minIaOO0adIkwHbWXPQAtlNhYd'
b'7ylOAw4JWFaFng2jv5EzM7YpkZTuCEk+hsAd31OyXxL7Juc2LkjPRYB99Tsl4PpWMh7S6+PA3qvHVgUE6HQcEbTTBIKI+Fxmx9Wl'
b'Z70GOvsbtjUJNTdxvO47wNnIU6AhrLVUYiYii6aU0+wXXVISEJpvhHqj96ZjoYora92rM72Q0gtvyXYSaHIKXuiy3wfNA7fsEY65'
b'GAbeVuRLxnYVPZ2tB9UdqehPNUdqW5nSTUoyTJs++L6o032Uw9Z2S2apF1pKPSrF6O4y0H7mRBZ67DDlbia0tt1lkJz/JhMVmkcJ'
b'1eqVoiRnojCzkutrOWa0qU9qhRpqfMhLz+ygjtAVhp2V0ITyDsR1Q5gaArUYmZqJ5CqtcyRpkQm8hXHskNkWY5V8sbjPVHF7wWZ9'
b'BGrgc8yMOUWgZR4qJ/ZluqLaUVXPgFbmduAaxvs2VIhA9bYZH4QmlQmQhZxRhDvV5GfGdBo7q2J3EyZNs+TwaVyACjbNqMN/uRaC'
b'vz/nu8q+RGgTDR8TgqqoYoQwMCL1oC3LSiI2m/O17+nRUpnF624TWlWSrOa7NcfzVsawPg2hgPqcFViDlGEmaupXMa2TZT3sGYEN'
b'wGTuFg6j23Y+IWEaJpIiSmmjWWWXlvWGe3fbCQAdKkXAYi1+FfhXSer0crnrfRXUOW4JJOHTuJwZsFVR64hAyubyaKqmbNLZbucj'
b'54vSUCqU1sbwfob43fDnlNJ2MgCQjyMwuTYNn5VQOYYJ4Sm/BiXOxZ0isth2ffulFAzHK7GgcJHVRUPZCCbccMgHcIjrDQvOSZsu'
b'pmM2zEl4+sY66LxSx9M/XVrT9QYAStemTwTUCQroWDoJ+X+6dC2vm49hPgSua0sQnzh7OvVWpEUcE+vmTu1gPaiLCUzUYwOwV1Kt'
b'Zf9e/V2dLVFCbe2GZWCwk8ci6aESYZazH8jPPpahY7ICuxnwaO1Vvlh/vVxHTLtIuoGkJvpgiXITYNClKMRMJmeSxJM+CmpqUHVL'
b'5/vYpvWCx+WXeHhR8M+DZjH8w8WeWvx8Fi0egtmZeHFEqzab2Y/MwwtgHWP9nIB4+y1oRSZq242+Xc4eq+EQSKsQlPwIf7nBVlg7'
b'9jFU8aGkpb+d+t0NvXMMyMfG8GnSbhwR4EOB+8fituyognuoZv1oUU5fwC8RXyX3VsNdOQ4upvvZi6lzcdGRMFg+JcTcfc5U8fMf'
b'twTTM/I+tYqKvP+wped75nGj4mJuajcIeQ6WM6/Ya9muLlgRzaZt9fz/e+uFbij9+aj9nrb0csDAwCYetOYCU5BdUMu6woevGI8/'
b'Cbrtet39SnPpTy2B7bn1U/2PW7Qay80FgMeYO4cnYDJhNr77QiLpJ605F8oATqYbvyTu1RtAPRsZvBY+xzTfq13LphtYfV0M/Uew'
b'45k6oMpfVymvEzFfUTZKFOMcD4gJJBXtjwhtdKmtcY42EwBwQp+bT4UB3nYF2EvVqHTVlmcdlbNisng9jol8DSkm6BJYLNY0SQP1'
b'5VHPif6BmZJIKxDWe2JLsnxo1J5jv1vqeD6nF9LMvUbkh4D98QoAqRUbYR6c9Vn155TY1LeWtvpSEDAMj11gPQcamBV0WLC0F9Ad'
b'2ouDsUCbQiw1h9YbvFxSia8T+NhbDmkBEjz8uXE1LCSis1TnHRBm9GuD9HRMaZljt9Va5r+KDWGDztcSVqktN8C5vD5QjQNFahfr'
b'Gugw8jb+/GwJ6xpufHU6TrHyzvpvYX9ApTgBa41gtyqCyDSpCbWEkYDUlH8e7snn92dIxH7FtX83JFEyVGEHTKtdX/m8nWOPSiX9'
b'+c80jCxhxMVjA7Xm50/9qyu2ejFoivul2KwHqurXhLma/4qwPn+z9MfU0z1zqjXUoyzz6SCgbCREXGiJRaX9mlMZuiceyPMDiP4Z'
b'iAfJiMSQjV302EyFsGYUUgA2GMwBU/OJQqU5qpW0mw53kwg7y1SsN+0lZSSdQEipiCvEUcapqPXZ9kQ1OH2iAA6aVIq4w7w/iCKT'
b'hSCV73CKONAWDj2/dQ6hSIoQjKAtoEiaMN4opRGUQRTY9cLeg4E1kcsoInh+oW/KH6hDKBL3tj0zoZnr5tIZls+dklAsotLBy5qB'
b'nXOQLRNPoK7xQvVLFnLllDVrC2ZWPd5Xh7WnrzCEAfk7gXE2DUmVNv44jVv5qLzAgOS0kkGJQKdzCHkAnhMkDI/N/jOh56FWbVxs'
b'wlkk+d19jTFeVKF1l47YvMLwIMlOKTCH7rjzkffcjj0pvm/zm+mLwM/PlqL64pvVOreXxI8zSfC8NNUx8EQz6oZTrY9KvyWLYsz4'
b'oFxwnog/PptoebbIeU7YebTqvGECQvCPsvQ0OcaUW0pxJTw654XlACuiuALHc1ortTrnQ/1oVidwGJvo+czcvbLU3t0qAdWz/UGk'
b'A/VaYMeCOtMRbND+e0/8s6n2/evSzrGTh0s7yG0r5TV9tEKx3ukr7XxRSykBnmV7XhTgWNejpD8646uKsmfEMUoFD+5nJ5H9TJPj'
b'ZGXR+JzjpqwLbrhAAedNy1RR/p8DSzqt/sxgBRIoMl8rjvvK4UtEBA5HtJguqKR6F3NRFOk7Z4y4qzR7br/pjLTgAet2gT7dpnRT'
b'nSvpQopUKS3yyOIIRIIodudND1qkBNLuL/pdxMDvGHqx4yHY4VBgVpc3860NIrIC56yKesZFinGKVJK2yn1OFI0uuDiLMKQqpZgG'
b'2efjQ3XD54bzg2fd0bJ5NvsoXl04l2NGjyfaFLoZocnpjIE6iQ88Cr3ODtmiq7SZh0jwKP02ih7PL25dlWmRcqL0wUp4S6K+o8b1'
b'Z4nlBztEp6u3+wQ1yJnn1XAWHbhHJ66g6D3/QEBTdwNcV4rr4YFQGAlzohanLrokDD44MlTkWG/1xaIssNYe/7CyK/AElzFimBkK'
b'B4szp+ToTu3bp4fRVQMeq0YV0YIZLat+XN2syf05q+yoc/Ew5d4jRCrdM6Dz2oVW51N3NMrmqM5dJk2b8aOlxb0AJ79zyD3tL66q'
b'guEecKruWgKuqfd4ypzvQl9VhXs1Gmj3iLFBS412W/RaNNOrmlP9+dUqWx68I+NGm2ZMFnom6JoyTBeub2VLASauHuveoTKbO8bu'
b'24VoGoTm/egHHvPO8ybd8x54ilsBHe5XT1IM9vTnNBnN362JXfHBM5d4TGphIh5KS8qIJBqqcpbeEdxXjh89L9fzXO0uZUdj8Tn0'
b'0wdvJfNF1rnmvXWqA6saSHCiWMZx/XkOt1t2KjLKCPj4tNZ675zQjpc2abxaaoB72fu+9q5gXwmJ9R4piQbhsWVQJSCby30FxyFZ'
b'IZl+PmPcC3QA6woZkOXK77Wf53stl9mO48Ipn+atVsvliB+lmmKOUE/o3YwawGfsFXrkbbUILTEJzsv29Sh9mm9hcZ42j47S53D1'
b'x9LZm6R3KOGDXEvMJNrWqgep6QpzMk/Jn9ZQvC6OJApO5ooGxu+NNVCnW7EoeRvWjwFGSzFUFeC5jMHRDo1RFAJvse7O8Xqlqsl5'
b'COV8tHhEkfJxgLeZlVrUdhlhl+wyXy2f2JMOayu6MLO26HLRGhIRUGA78cAIyXE4hpj02nlPpIYqj+ifPFuLF12BPyu3EFI+pqMT'
b'cZCimFacRtXtiKLQM7lDvvispvDw2CxLtrz6RALdjX/AaD2Hfu9crhRYuA3NOoJQIzQX2wDDZxqKwe1VQ7Nvn7eyrzLBXH4tOFnH'
b'7wuVhFQchwamAK5FR2RIXQIff69EoyS+ZX5H0fmaPUj72VJqHEWoyoTYALwb/lG86nT583dII3J1UqpVZPurh04OB+BaI4Xc77Gu'
b'4nLRAKTgsm/ZYcWlmEu5pPU5+puA0a5oIcurwl0bABT0zyAzP6u/3qMYqvpgPj8LWD9J7Iey+FDlzXvMgFECDFXeMt6WTitEdwPh'
b'UIpLUR/shZnE1y1R+ercDQH0lhQyV5bPjDWMMdYyOz+lNyvY1hdV491CAXCg9+l3Tt24c9OCo0ADA2iHjAls5M1khVydECcLOJd0'
b'X0sVJ2G2oO6gETaGOctZVAHApfYLH698Rh8mcagRcIHYPeB6uzkXofvs/txOprDGiyQVZFL8YzPn5tw1F0/VP3SVCjrnn6WpkaIL'
b'E0Xu/sY+R8QIld0h6htfP7o4Swy7tHBla7DMkMc9XkS9cOjaA491t1xV0IvNv4knJwxDYgTWCgA+E+COgl3gJswehhgFfNONjKDk'
b'zJ6hu+Gnc/9k2lGhomxE13RBSXebO2YpyWBdAcErjGLolEJHN6db+yZreUUjIyXqUVkAbE1T0Ox+cFC4Vro7MEd2YybwaC3vC+f8'
b'WejsP9PCuGhNjLieQE8NuIx5hymxiVaqBKqPIfFuWpEZGHXfN3oSS6XaJ0c1X9r/q+rNkizXdWXbDuXaxrpoy7PX/25cDndAM85f'
b'JkIToiiKROmOuJrWXJu4KU918VJaXuJhzqVDBZ/XISpGWhaU5D3TvpmO9h0nseBILJv1pIlHbYZ0FRUzCVVsGRFO4kAP0FY9Ishy'
b'VJJXNYtEk4IZF/Ho2lkkNaoK0ibmO7VfElcfITYWr8Urqbn4w1sTJ1on34IrPdUEAXCrokRdIa71au0jPrEnUE2n2LmVfJSX9ue2'
b'JqDaiavpohW/Z4nPSTVgRwXtA80VLcTPBdZ7M3jWV6kBcITKvKqQlnZUYlGHaTrmqoCd3RnVzTUdoyo4/u7ZnTJEKJBI6zYXnEqr'
b'rt5oXl7dPa2i0p4DhLf5hHSMnW7r89PUUYyKeb8AtBgttclRqhXd84jf8TtTvA0qcIQCLPek2ps7N8TPIqkpPiXcfUyRLrbW/6Dd'
b'7ma3OXb4sZUHMWJTQWD7GPKFJNIKexgh/EySvtf6GYkUmHack6HQsdd4E0KBKgWIFy9lhiTlHBsKsddws963zfrm5+VG3b8MkKra'
b'Y0JOWC5plszGHjaEiO0pBdLuzChseJ+T599geayDUcUVev4YE8L06Qo0zvBTyzsAh4QEg0YYJHjArneA5e+mtBK6kHSfz6AlKs/Z'
b'1cWzFs9HaFDwYUh7LHW3u2NFdsD7zHxylCJTwh2pYCz9NaoBqlh+SGGnJXLE44HHB9BzGD+d4iKXVwSiGtLnt02PYoLCH5r1QXH4'
b'kWuKLhhJh8Dtuoiuw6wAJUU018SzbjjsaoNTlRChL9hvfgf8hg7uP4JXkUFE+s56jFCiV22PGTZIGSp67cTAT8qKgMQ6eFQzcp3y'
b'SY4A5liQbxJOzNwYwI3q6mU8VaR9KgXcXTG3QlqLSjzQ8LzT34b6fFKOU7oNZhQ2Id2CNHhSWODyNHmnnd6qym5WxoyOgj1dsD1Z'
b'ftRFYkAoiWxiWbYBRb4geIIuw9TmWFfXJbNGsY5za0cc9Jp4dZ9kCEVhSYOQQYdT81q45XG5VeFrawYYw+FyWzHfzowU3OOKerFN'
b'3/t5Zhts4idX7jycpy2SU0tr5JmRDns+9Gk2UzYinVXOCdI678/ne1uiioQ57Uu9cfXzf0dIpxsPce3Oro4piN8thO+NOaKAF7h+'
b'gZN+7VEotxuvWhAX8pthcXBaESmVq9XSe+LxFgGKHhpkZKTmEuYenvcXkSne2tkLw9GVNa4DhrBH2PRdyYgbUrigQy2oXa6CqcI/'
b'XnH1cxdHSI+7+o4yxtqGKEM5Dn+S6j6qraMRfGTtGF8bkLD/ARGX70ipLnZNto/jYBiImVfRo03kLp5rCMBDv57Z7oGUSvClWoZl'
b'YAjFsNTBiXDvmsLnhClSg9sTy4ymMkfS+FZOrjI+Eu3PAZCbbvdRIal3/RbCKWTGoq6alU57beao359xzjdqwgBWVHr31CNST/C5'
b'sb0rByhZDx+jyw0Y+mntf4J9k6gmkU73Ih0hdWCoiSP4pGyA4PQPeGvTxEh23+GA7EAzkBrrxWelW2TnIVwpP7mKPdYIEcB6BC6z'
b'8BRvCK+q9xHSDvAFJPoRzO0Ij9zXLhoJ/skV6i0DDxyOEp7rYiOEhCj9832/cVaQ6MEcft9FkOtyWMMdZuEcJ4VUslRKF25Acih6'
b'2uAeQDhOJDARv2kHARoEKfc3IxyE6SUE3juEYoFR5cC5J2OyjWilCwJ6NB9iVmxYi8jp0gSQtsY7lpqy322bgh3hEchzM2VVClcD'
b'zZCfj5ljBXb3ucPKCVPam7HiN5nFwuasE0L1kpFbBKo6LSC6ZJTapM2oftZpEU92E/PlStu0uiSDIq8ZaWV1N7y5wu5/fmsKNxXj'
b'Eu617+/sulTIML5eS3pClERcZRffFvw5X2QznHJMPw0mlUGiX03H6aQ3VbU+710vw0ggCN+wtxSATbhDSEec0pPPzjh55QQnWUKK'
b'Yz7LAMNu/VOyasWwumiJuoSl/rzkTfkMX0g/n7s+5Gwh3P3LhYj5cI5/7IstlqZYop5FJa3DIEUSEkPz/euXYIAMwT+vGevjk5j0'
b'xeksSgeTMlLcV4TDxxLhj+cwHH7eV5sZE3mXNenseQICh/wOfY684mZdRIv0Q6fdbsUsbyFGvlmmpT2qnsmyHzDzuuDT2/jCQKyT'
b'LXFfPeM6RAHmP7UfnnAmyTmC2ILhemZEEUC2wqnn56TIv4HWt6J07Zw5KNJARyJXBWCRn0FP6bPpa/AgHgFgU3gxVCueZ1Pl9xwE'
b'g45PV9BX30bpYtIjGat6/scV78sZEQNaglmokr1D4OcnPOtrkQXmyXJMC/QBeFveMW3XHXDxTlcuns7dMfX4SM8yGyZv61/MjoYX'
b'ZZEJNLcwdOnx3QjfHt++0BzhgDGFdtlSBmOqEtP1ZCCQIhIwtsgsY5afSHe9I6JaOFv4F1NQi4fUcnknc17J3qh88zul2i95wd5V'
b'/01l67uzCICfQsWi+pdICWjf6boQ/OnMWkBF0xDSsHW+M2pA8/VP1IrugZYQWHCEUKLtPBCocdftn5WU+znV0rrV+UgiSHkc0Tei'
b'FWrsyIM8y+T5XWidEQUcQ5yrEyHIhZkaoUltkEUuoJx+tgnfa0f8ttUYARV8FF+6NDXC7mQcQYGgNHVmdgI8QFICaN1f+oAyBLrK'
b'da2tRkRCTUZUjG1B6uS9vXdGgMI3jBsp4aBoGfQ8pbY/zwWEoH/CzgpTFNk7kf4JZqvtNMtB8bz6fU/LECGZHuHm3fxK4XC9Tow2'
b'73VcTAULUKgWk9L/xOe651ARRT2DaGCFWSod5WRgfGMCJJrtG7oTDEi32mYEcpsJLVcClQCtBRrtfOLr+nbcnAxHwKX89sHry0+c'
b'GGJYXieUbDDzJF4qBe4Ww7W5P/FR22pRViwtIoA+38Gx/IcxttuqNpHWSKNWv98Uv/1vxNXP97d2lKhLBfGz5qMt9JDJmZEaxXbq'
b'fmuIh0GrERfTW5zj065aXHYELxGPQBAmozHSCz3iqZ7xB3YvjeY4e1yN/kv5qNYPCBLNuWjAadb8pD3yqyI2yt1C3Q2n5vUtB4O4'
b'BvYxnET6XsAVqdOvjtyiyUEkbu3G1VO0PFIOQC9FdP4DvE8aDOJyd+AWd9x/id2AtgPOuEd/krCC64znpJMg9vkLwc7scdu6cjRC'
b'6O4xSGqJ9VlfTprA7aU35fYUU3kfF9PEFMqP0lS+GtIUj4VKsXUDKvnNrj6Ay1NjmFn8dvL7ExugkaufB+rT5JKbZin7D28xKn55'
b'+TBBv7B4Xg9RYkLCIa7a0a3DkXRaLLOc/ApavJbQ3WuOZZrMJUCee9VKv/R0TsGZI36nSfnEa56YrAqBdWjHR7HvC8qzwWItlYsp'
b'ROhxtP6v2tWd0QE8pd71iSkOi6tLhN2veJR6olYDWqixqOniGCz4CJ70J66K3l8ZRPoqpMRk4xccsx3r/GIr9HVCORWTHgtdnzdw'
b'qOG01dyCxNRGglbDdPqJu7toryjNwoq5IpuZI/7wpqt5LFcMQaEGcA7NFuXAUV0P+sw2KInEzSS8V+yn4XVcIi5Fub5LNtBECVcF'
b'tA5koKXEGBG/dRFXnyiGtQ4n48DueUsz1vnUju55odw40pGIe5Q6UPBdW5oMcGoEJnZ7/x8pnsdrkVLSjJTcpjWl1DhNgMOV0YhL'
b'Nd08YneoXMowuzPDdAFOB1F8sXElEYO+H8qPGiKV66PNYigdKTWtOU2ngjqddL7ayKISrzNCTFNF6viNnOxMVRKAZg4Il+Pyt4lp'
b'wSAOMgvE7+xSa9UUKPz6Lr7OaJLgud8bJeKWGcBDS2lcPujhS7Gbua44TZy8UKPgaeO7+mrOJe75iZoHVw9KyeQysrzUnKr0lVoI'
b'jVzpq6dhXukhLDuvbm+NnlCiY/fTXgxFK6vbvJZXFbxz7BTPHGMRPUGlEgT4re/aozmUuP8GntkRQpZ7Ll9ODMFpNx6hlBHS45Ie'
b'UFif9VHXd/HRHCLeaWrxB+o1ldMTCXU/qQYzxjlAguepBni4lmKTqiF+bq7yMVKyzqd8raKPSKGXcePquUVPYGls57hsV7V7oLDu'
b'6/JsX61qRInPDqhgXX8MaM5og/vhyh2M5jFcjti6EMN2h5gk0Cr3u9oAr0oNrfUpb8a5AVZ1m6VSV795VhJQINc1H7+5VUjSkzes'
b'5lRBw3s9EePWH5rxoymcuA4yIn7Hxghk1ltM93jxD9/2h3L4w4p79X21MjMWl5vvcwmVRwk2+FV7rHLqJYcOC4n3uSGm0/6a4v1E'
b'r52vjqyjur9yQ+f6eW+kAK/7hpA+10V7q8hTWmw4IHkFrXwjsLPmd7XWiqSltU/33Co6IURTTSx7VdVvVGGJHT2VuDqlW3SEtvtd'
b'vTWJEo+zPuUUmgXvOy3eJ64nBTRCzCsPcevi/QG7q0f0zVdvQ0tQ5xiBCl3e3GJZxJmwcug0/bcUz3z8ctwKiTnf1veCqmBVQ9x/'
b'A3+OEPstR2tbsVWQ3NNBjM1m7DdpXmZmF8lby5l6c8z9pGCs+xv03iXY3btNeV191actzvf5rYd2ZTxftUB+S/MZ9CQYzHGx6+9F'
b'vmPsmN69772+NybTSdJW84XNKo4VsPX6/OZoFRFSIB0ZZNK67KpKBTtunJEvEczsN0XU5IVrKR1vwU9Le+4OS11CPTS032Q8RwLT'
b'44gf8puMs1QGLDjDlSO+Iin87+Bm/zbGQidESOf587Effb5HsOkn95ECiFNIR8ynuMiv4SLO3N8235yNPuK2q/fTPKvawNU5XL7d'
b'732IzLLoRfe3QfUmC1LSGuuFfBThSWlY4+7frt2BWwQxgkDGtw8PbZVI1/m21TVp/AEZAoj+fL7dBXAj6f4N+SwoKQGMuKee3ILp'
b'++qW7vWdBkc0Zf9tKi/ud9DgrHdLT1LEYd0VG1oLR2uVtByHUKqRvi+qnc/MVJ88BLjvXZ+wD8EDOdZQW2rGtgVkRWgN4x1QOyze'
b'KmpWYTgIMNx27XpeXZV0N/NtSzrUc0qQByDAz6xfWz75xE43HaCkV0XGdPDuMFLEZKo+54kxGKYOUmFUTTfvpb9APZbYEkQY6VYd'
b'vAvjXE1KI3JsSp0JBkLkZXE3deXEyCCdT/dsR5SWq9825atVaqEE5oS2b3+eTxdL1NTasrWN9G2gVdKPEB2XDdg7xrbkRo1w5EbH'
b'GJxLiE72+cguiR5uqtd533TibucAmkpAzFTchEHjq+tx9x/uJ13gVTgZd9tWl3SponAKVseHFRqEmUfrx/1S61e2BxGMOb/uZklv'
b'Mf7GiFolvMGtlTlpRLM1IukSpNUk1HZjHzoBvONBgJBnX5zYLF2kSJ8p6LT/FWtRtw7iXOnlT5iIET5rITM0VyFnPFEIqnekPYTR'
b'o4N7shidCVbPqOAGaYI5KSXA1owXwqqN6J8QetTQLnQRg4pJ+g5q64U1cUTs5Jn91AdM9khDMko6jlYxLzwpcgj7zKMADByiZbi2'
b'WQg9ihFN4S+6GgS8TwiCJX2H+8hAEMF+j4I6+xyzojVaWfSiBCaSgXvY39QkFGmRA6aKqAEmfLI9RkGxXotRPI9pZTRNZ041TsrN'
b'OhMh9xgRRfwDEZITJISH/ExKDwJhkxVAgWVPJPGz1R0gHBiqJKuj31swOce3o7FxRmSQ/EuXdNWItCI1y82k/aIkpBUgDnepzZ+W'
b'+ugXEIiDv0h2aht0xDPbOw79IPVEjY+JcmIUtFBHRmht9bxZxzGTy1kylbRxknbtrixboh/V9kZo8Hwx2Oe+UIkDucdYGT0TXYO+'
b'PdB6jJwo4VKoEWk1c9JRK+Eh7DGFDxG3Ix8v4xnpTZKtM0npqUhYzqo/4BmFWFPogI7lw4uw5RxOgdXEEDifBVAytZdkWQQ7oKah'
b'CBrEcYSpNW2UHNGvpLRCLo70mWquO2evfGbGlnRk9+CZ5m0BuUZQ0P5ODdDDukL6LDkNjc9CgBgTSJkSd+NbUS0i0js/+41ECe0f'
b'ZEjrd85PkTaQ9uy3fVZoUeKZg+20z5AltS3hs0TSL2lC5q7q9IRqVtcOZTKUYF0jTHKBQLwdpQsaUSIQnujpI9M+E86Dg7wcJULp'
b'yrjh6HLJivRqy4AbLM3gU6jTc9vhQnjplFKnZxRcXqekSDtiUjj5c0WQzU6iyoc+vzMZPieunKOlrLfylgAJ05ZZolv1ib/9ogtX'
b'ZOdJPynUd+PTbimrVKooV3O6707BHcXLFKyIgtJKVQxTlDOd3h4lE4KmartcgXVVfvk8ZbKwtP6sFIJ0ihDE7ZjTIugUXskS5NeJ'
b'E/6KwRRhiSMXFjQad7ewt0fI3u5GvplKvURBvOJRXJGgNV0Uh/sGXwZZ6W7hl7C8wfB7uvB9cxDHgHBQOV7dqdTgo+q9fR+tFwrC'
b'Bm4YyaIbvek4Q9Bbukt35alMx9hUO+9IfsCjIOXtzto2wwBIOKmkGHx9AfoEajac28pqVVdMiEiBzkbVjGcogTg9derq6O09yomv'
b'SNKbUrTbuBRH/IGb/C6ZNHd482s+t8GvG4yBoZTkDi0XtDVVY5ZISH6Ea2/kIpWDoJTdPfbnS0zMN0AJTw0PnKMYsKxDMhhzMzMe'
b'JlMcQ31rJ9Im1MD9U32r41GSHYIjNDuH+XwEnocnAHTKWzsnD+bnb1blkt+WOjJtI277IYyZnrmf99k954ee9Jux2cN50kEQkTfn'
b'XPJRa9ZV6/Ki1yAO9eeXv3dPKLCbYkVC9YIPYkLzO2MJPpLzGqIgzPN4EtZFxFkmGaGXZ9H+G4o0epYQLsB6BlpK8Ckc8b5gVChA'
b'PF0RuUWm+A5z0YSvyLipz3XpStig4nx/E867x51IOC4ShaUBx85xcErkAzmnMfwQlsBi29S6YN/pQDIbCsKn8738KdTcMF0g5BwQ'
b'GkyxF7rewSydHdmzrnzAgJbdIH7gtI/GWGTPC5Tofvm5Re8giH8YSdBP61JcSmzZ6SKymkKgyRCe60imfk7jCz9/TkEe0iR1C2WN'
b'GJzVbA7H5GvvgMPefCd+nsfvxJ4HIQ2nK4S70ggsO3ZkYYjcqjfIf4Y9cjcZQjhpEOKCfoex2s4JCZz1ndBD3eHtRnjyMJIFrbfa'
b'vr/zfS3qZnFTSAGlkH3hn9p4ojVbz0F/F57WTaZene5URiMGoaLnkb+An8WzWz4HD4bJIt8x1fvWUiYg3Smw7gzqsVsvs39BJbAj'
b'7SBxdfJGBN0q1rrUZs/ldAzlHQ47I109mUjfHpQhmyGKth0pkHcMqDTpUpPODmMxtXjtExcnb4AliIspshiZXNk71uwd4i2eM9Mr'
b'Xk0S97NihLVF4IYtBNSQoD+9LmmTmOphX63iSiun1nOof0HAvL4Yk3R/NKzs6xJfIaNGA+yu3nstjiSiqHhi3FM88NPiCSQCV2OL'
b'NhN84doN17ZJLPoWXz3dpmIdRc0uJHaBJw/ldGxUJRcgc42aFImLeSghc90+HO9UXLTGWGowOiEe5aOKBTUy1spUEiXk4Ax5MEdk'
b'MMHl+qbW8Zfp5pURFK/kfFLMLhFXC89eysFnO5EAHF9j2KUy5ZwR11MJ/hM7BHwF+uCwAUq2c2jwZZyeps3SY5fQ7krrfyEuNa5/'
b'EylP7EKrs8aNLuVOdUGKd+QLB01VQQxw2SrfrhR/gC/CoyGNdnaoqSNsT6JXs8fQSw3rb5umJOarCs5eyomiDXcNQVEboPMXkhyC'
b'h9GOPWOMiMf2CqBw2Gi0VtL8TjtdEJlf2iAnmXTwqrUpRqMioLjczXiXQGGmP/v/gijY0m0ARW31wVp4tzLqI/7QiV7qesAF4oPu'
b'KgOVGuKbz84NIl6oMz5xiw2nwxMY9aH3qE/eZMnqetVCPyI5LHF5NXqwpDW4nLGYjr8KVDicpN7yk6fMhdy2nF/PeQwFaV0hfrPj'
b'5S9usuX3JrbHleJTek8WYsHZWzk+d+wiilAVD+aqp3Ba/CbX6xymsjP98oHWCldDBGbu0L4i2Uxng6c+sWHIZvRoNKXnxCCBgdHy'
b'59OJDK1oo+v5xO/sjCetArS3duV63EZPuDZHg9G1R7Tdn+NOgUuVAOzz0Y0/jUVkcew6KluM/sWrFqfusQMqEXUk6jYUQp/E1bDE'
b'V8W67jw8apq0Y6bGwqpUn0iAvi2d64eLII7Q2hzjw9GcCq9ZbKx3xHBHRBt90P7o4lWV1pO05b5LwfVxz6iwR/fIodMH0KORvroG'
b'TFdvE91KfD/t1aiNUvLs+vFpfxcq9YT5CvJFXA9Dzg7xsx5yBgptOe5s383oMlLyXICb4pahaK4v3QzAIpqZWY4Q+TtJb8jesXiC'
b'FZh6mSxGuCaFl1iwvVnp8JxUM/qqwjAyBBS1N6X1YCB4p0cN8XsarXXEmEUhXtNUrFIy96+OYg0lptSp/j62GdfTzDRTHH4sZerb'
b'LSNL0bdUjsV+Qvq2vP0pf664EVkhtc709VUn6AnxczhzBigqbG49f17Rp70bjkLS7MLR5cWQDkvUGC1HTg7+uvX8jF5zuuoV8r7F'
b'2ysdcXXxkpTcTLwP4UYT7QOzdEcFCHQpIXkH8DOLaGH3q/7+dBc4gXC0FpcIS9dSgQR/nomajck335FjjO33Xpy3QSooADjsTlQ2'
b'UFjdLvWRkMeb1VvCKjZakW0Eq9eleFZkLAR4m/FYLz0a1wFeQcY4nYCUql1Lm0sgUdB7jfDuM1tvKubwkP1HpLPFty8wlr4j0BmZ'
b'TfXLiYliaotx0qd3BQ0c9QPvNSdC4F5YHEM9rzbQCNZ0FXkI3No9Tpe4zFsaUzjWogwJKVhf29Lngd/PMi/7FjeSsvN7dKrj5pwc'
b'6qOywSIATZ0ew53fO4z4QrhYGlpmw4mvPG1uOV0BzocUnjw3nc5jenS/5qO+V8qGo8pO9fPzumOUuqY48ekuPPQh/Kd/2WmStAx1'
b'ayqJtr/3L8JsYkB1/VbFVboa6UwKsStAFqUfadFqkcoRaqOYsZmU6XZidFzz3KhTLfZzoiqqLVTlSiv3c1DecxR3Lb4NN5wFMCjd'
b'nlhPHDeDVqjLZtOFDuPyNIrxywJ1HemXGcELwTt1f2I5xl1HCnz0sDTampDuoy2F0qiazpAAFLeFgkzPE/j5IapBJQvlyaSmrWwB'
b'bFPPZXJVpJviMktPmOUXG1ZFzCCJzqwcGcJyve5wHDd8qSlc0eh7rIatfca7aGyb+hufTRvujklw3PWIWxOK5T7JNKYy/xjaHun7'
b'KgRJJMfMX43cB0WqgSA/dpGv4IME0t7cUdI+H+0Zn9Ng4z2HQdXXDMTzg8kdUuoomnHQd9RRoKDIzEEB1C4xZKgUXKGsRI5ftTCP'
b'1M0sFPMIUGJY1Wo2Hzz5+ZlbR+lE8s1wKsSQDwffDhTzU7yTDaIvUeOM8eLM+FDjm9HKnxnjgtVBz74BXgR8k7VzV7j7Nkzobake'
b'Mkx3Lnu69B94J8PSO0oc0Rra49Kq5e0OUCDl0ltV/l0o3ZQATIcBkBZhZCF9S2+Gs/qeaLgztOwoQZmKhw5Dk1eVB3nImExGn1Hx'
b'k81gpHRuWgq4fxjHz+ww9sj/orcYIStOhYRiMdyfg71so6iB/aQj/d6kACnIN5eTYzvTsCs0Z0YpzVQ7VTeCOCVk8fYIhoa7zPFm'
b'k+ioMMelgpxzPrKPeldct4YtXVpIp7mpBI7SszSCGNe1t0VY343PklYl4kUCum+68m+L6OpxPeFpCwtWtDIYDVm8AJeiWsX4Pc3w'
b'LbwYziAjqVf6+yWdfG9ifxHK+QjhmoJ2ovTuUzu0+YNX/jZH2xaHfgSdrqQwVzhGgqZsAiY/we53DTLlvtsjVjHPwPvGKVuXVndy'
b'8FikWwSXzgmrMREvewt5Cu18GwoLIXTuW7joUMjGSEkVDsQYpdeHhrhRqzLObvWXsGaysX/ElxKKdq2rBDIWAfk8AcaCbB4YaFfQ'
b'PFuJdxrXb4ZRSFdxSgIP7GjWFN1g1Z1mT+YNublb9Uqg0hyXuSEsCk7I8xvhPZNlWOr73eFPHCx+4aoUIXSuL1zDPsyr/lXnTEpa'
b'tgxebPmSIZxN1Fsg6GIwsRDGyGlkdKbPbv1Rl+U/teh7TqkrusRa6THuPkORVUpnoNhwLhxZgTsdfPJ5vpgV8W0goahRaQ4S0GcF'
b'4vi/qgiBBrlMwLH/6duJCAtDw3fBxZ5Z0LWp5qN/t3/pcmRvYbx1Lxph23+KfahVjURIycAH+zIA5WskPjfhpivMNtqwDEGA7L2q'
b'Z1NQ9rkiniQGmEZz9HC/tH5a9cN1AqjvmRF4FEfC6Q8DnoVnknPhvsMuy27EVd/TidPBX9UmgIGnuURYkC+FPt/xPHDKqdyCi6xP'
b'ON1BSq9O0u2itybSavqKUjZJ8HFyJFeAonqNWkDt2lFGJHxczFr1QsYyvzSdv92nqg7j5iqroGLxa3CRUymIAZA+0c3YDUOm70Tg'
b'h3VHgb8/abxo4bzfMDuRPW/avdLgMXy7J5RZG/T3O29sk0StiO0ACX9iPilcoJjsn6qyur8o0hawbwkQvmZf91VPISQpjbajGXFU'
b'eoFZwM2NnXkYDuL5CEdQd3Cmv6/0CvucTrH12SxwLSyBl0/nlCQUyZawgqKWD4MMCkAhqvc7M4q9AdISzHm9n1ZyLXMJVrzc8OmI'
b'CT4PTbI6wzZWGeIWqDk2fnp/Ci8K2SjzTFdAVHTMCRP8fq4cGAJd6OHDeSaE61C/ASZ5xmzoj6H3l1bx9k0qIBjvexUu9zzOKUlY'
b'MYoQlhF+nLikgYzGlDAFj4QqpnMF7M8Dg8xCGNw9CuGRDUgxVPJ5/YkBSDCAJFQ5eDhqYk8AOp86jS8CqJ52ajywvoezRwRKLvUT'
b'bkl3ngnhAbYFBc9yHJ/fv6kcU09DD3rpWtSR1W6EvtZ1vM3yt7VFpAy0jm45YbPiIKcocssf+XZrEaBrLQhqnkfNdqsyYAXLhpm2'
b'Qg7juOR72p6EfwqmsxnAmFR+fOLmELVJeFrqF65oD8DMZY7wEH/4msNdw/T2qL809HQj41pcW4lA3+jp/r+/AGo5M9bXtkHFJZ/3'
b'3FD0NjN9ZU9OaKTneJ77cT95extdPC5OYN6B7/E6/HyEQ+QhRTnJCPFzdTwRzQDLzXIgN/7ITTR4QDqMkl9QGQRbvuMHNUeEfKt4'
b'FflqriV98qVwbMQr1Tn9k+8EG4Xz6uYd1Ew3Yqg9iBgp8xadYcKT9m+otHOOHXfoKqX6F3rkxDt+uiOsBjYqMbEWNyCU6CEZFiOe'
b'4Kkcfsl4yUNuOHimREZ+8jlLTF1p6cO+vwib8AQCatbEhNwNCU/+Jrv45QBP05fepsoITSpneYZ03/U9YdngNlf/hf8wApSaciX1'
b'tof8TWr/Iy8jHuG9svhqFLqafstHddb5moeiSCEvOaAhhKISA6VexZ8HsO61+2WqpLj+5M3fN+z2wrcO/TjRY8ZfSrOhbXnZfsmC'
b'EYkPBA/3vbJhOZQ9f+RX5h7yj4rsmXCEsbbSdoevztWU7xeXcHCNX+z+jVUnWos7UJkgsdTUEvHzmajYkBe/ifSOgzc0c0TIjzHj'
b'CLgDeGM5wZGb8fk2zKRk+TEYJdcL6TruIFCAHk9Qd/cUqa63jxgRX7W/gynMmWa83DvP+Im3Anu6fIzc6kQl4L0FprKAqgYDUhXw'
b'w3KyRn/kof6UGR/NUkmaXzEuy/q+AjiJp/2zI2jPGJDkZcYvnmUWX8dSyVgPwN+OO/vJxdMi+RDqddwBX2/VGNObuhJjoufj+hUv'
b'cZP5M1hpn0tecdY/+SgxoHoTs/V90HRnXsXUjyjXZwxJVVc7hkSp408ugCJfH6wHoaf5Hc9wQOMO1E9hyjvjsnJIW85x5mfWNvbW'
b'k0/M4xoZGpBK+k8emxRRrWQmhDRNhDTxF6jZ4w4QrY4bmvrtcSZvbRBeFhikI74bqoVKbFJQ2N2dzwD78JXPakjmXKjHxTrxC8h8'
b'R8p7NPchrwbWsJ5z/KJBqqrfl0AW6S3EFX+pI+wEyZsXgHp3ur9BPajxquk4cP7F4iMOWOTQhOS3cMyyO+MXva4YkrpPdgxpGibn'
b'iSkImSNuMPIwRbzbCBDqdzR8ZsU1J3sM9Nnj1SPChlmrxS/epLafHLLWuP6ZWL6xUqduRjsqBup5apKwn0aSPYDtxpAQ886dintz'
b'WkKOqdlWQmDPev/I/YV0tTelesLn3WlHoLlGjwFRSOJAENVw1zSOT84JXVukAPF//siPMcPF0Ro+LcmS/3XbIfZqNR5J2ywxoDfT'
b'sqkrzMXw5Q7LsQh/chMtIO9fC2utYmB26cRpqi+KO5DKiG+TAi3VXFV64Hbg+FIQvwz0ITlAiM3ygxWWN6A5IcC5o0DRwkjYb5Vl'
b'fjc9xyCv+t7cOy75BUgg5OCA/oYPCELic/f5+0UxW6rk2ynL6qY8pY/IWb4FbUMQOQdsjVzmKd/8kyC3ZU0N3rP1Z85osNKRtZzT'
b'5VaSv9NDcU/kxyDVemMXJ896av8/b/g5h8pnqu3pm1ICdWq1Q05+LO5Ar5J4SsldPpf3jE9+hCkqec3jQOAM+wT2dr12Py2vhi9Q'
b'fZ8jDZK/09r5VVCSWq5pULgCOBsvdc35+wrIIAak9nS0+ImBufeJSWKwGN1ccs6kHfJhL1Vq5rW5hJqb/a3AnhKLM9g4lSEnNjrk'
b'xY3pKsR3QkHytwnIyOV4dtmDxC0YO2nh4hHyBtOEmO6rf+7i/L57kr0n5KeNlvsHZ/o0EHdrDslKTuyxW15v+3a6Tmu5u/zxzMuO'
b'H5BfbNoQaIUBeCfl7zQs0YsPedhO+bMv3bnfRf3820onzKsG5BbFy7c1NlcXqKrMLv2T40saSYI6VQqjU87OFUDdJ0EO9QeKk5Y7'
b'8nGFeu7JAMndkPcT1sYVMa4GRHXu6Z+4b3tciMc++Q6OFq1D6l1xdJ8ecoP0GQxlAff55EVkj5LPFcY7rsXw8ary59b+3KA2H9Vk'
b'Fvvt3y/eJ65jC/l21Men3BH2Lr35vZVPTDRlRMv+Gfe7gQpitLCVQTU/uuRsBCHGcc1z9zYfNuCd9Rv2GLZTMVuscND6p5+ztrqJ'
b'vhvYIRW9wZ1AAO87rZ8j1sQQA9Efw2GhueAGNXPfnz0BPd0xfDfYeCftibXrSbBvQ9RITNFx4HoDdz0/+elGOy+qf0j9Ra28x+jb'
b'5zejRYdKDfkzmz9LqRxjzwtU2FSAkr8tqGXz/f6OYypcind94nc3jsWy9bVrjeLBzxJrhaI0SuhCflbY4luIsjqOgQZOCkyItkXh'
b'et2CPwjl+Ac67+V50mJSZmxQe6uH6xqz+4kjQrJxdXxKIK/ZFin78zlNhjgFVWTHYtkm+GiW99ZjhyKYbeRyYLtX7O1Iz3ESSX3a'
b'Pd8BMejmXb8K6CsiQpskrKptACAsK9bKVs+CvCoBtLY0h8XlOkPL2V8kapu2zPDdABH2z3CfdwYy+IVE2XKAFtxdL0O6p/S9d2s5'
b'CrN+w4dwVEsOfqlhNGSLiXCHfN/YnLbwxnV6q6l/RBCEwHlY/7AUnWSMeX8p1JcYfxwLraavQujXITDkd8c2RK3RHjp1BQNmLDH7'
b'PNMnB/KyZz7CEje1VjsYTqeEEbugp3ZJJgBRdcX2JHoNIaJfNXLf9YlV5y+xci2hn8A/HG3/ged0TzwyVH5NGDlXfRFlpVN4VZtC'
b'tfLp4QVB0gE/r8VjfwelOP20N5Eu33kIQP83Lk4qRaw0KlhM4U7hwKV08roTReLnuOLqXjFwlPbzjY8aiInerdxPaAq4IglRWeTK'
b'+cISV4GRAAN2nP1i79DBxgkEhebPsR+i8/tPJ02PIA2sa1uEVfJTTrga9IkvWVkKuJSwUWgqrwqfnAShj6iEIleCKaCkP89rxO4w'
b'RXxmWCJEHwwGJrc0z0wFJbRz4sWSCEjtnHxqjJVZb8Iu8nGgTQhTQB10GWuhpl2WGuIbJ6+bgDHRcQHG/LYc5aGF2n9E8RvTjrir'
b'cfs0R5kykPP2DLRUmcNfeKcN8Tkj7smqoUDRWjq+beiHAYW4dRYMm/xzKFZGoVoTZAdbM7mqT6wDCMrSU74Da6j7AieFDXjWX/Rr'
b'NpUv4S2UG5sudVb3E1M3lbG1e1PJ7a3n0KmeGmUaK6HVDJcMQSqyQyMGNDKDgAQKUUOOrsasI+6qwd9KXX9xJgqWhlbG1lNEYA1x'
b'JTOBGCfAi50aqirgG/iGdomDrQvmgiIiABrOZ6zR4CfMBWqdT+ogfqcgyQbJ98RWjrgpWsBm324cyuoRpL1GSk4mc94fcKlVl7dJ'
b'He3i50fcBMOyxQ0VH0A3fdeVGNi//omnoR46pca/IDHhNyXqNxHDiCx0LSo+0icVBmLGsmdbvpbClPpJ59QiAhI6s3DUHXI0q/qQ'
b'BHONswk80y47DPE4sTOSfNhCoJvmE54pXq6kmNri95cjMSPPFIIC+2tkPRYlk8UwDryrk8kQajEDQSHAwJwjWaofn6ri+yLPVXD+'
b'0TKPfTEzA7ONn06/0nXDlcSQDxvuYIyIMqCj3GjoL/K6QzmNusXd4yaqjWzQBsjD4jvCrQPcv+3or64jInBVJ3B1h/bbF+r+pabe'
b'rsrsUtp04xNFWoRARm3TO8e/fBWgy1cFlDB9thSLPFrSkVQm0BRQCq3KyqUwlJWLWkRBAcS3hWtTVBiBdQhP6uiZVaMAeIlKQ+G4'
b'T/kWEXAT9Qb4CnH5xgziOCaMz+5isaFyuwop2y/FR4migoBDO+TK1VJEZ8zkDoFKhmmLNbJE8qf86g0rQ6yBglyAtOFZ1PsTu5Bf'
b'tBwjc6MAL54jDgdo8lRhdf/n46zLwXOtkTAEFWdT4/V2hRX4hO3skSwLpKBQ+/89T4F9496sYPeoEe/tkixFtYw18w4YISNkaOlZ'
b'9SvE+3kucTWYS9KOli9bQh+2GWi4/G0DPWrsx546/hHP58REfGo3EyBIyW0tSu97ydc5zfbmCFilb0B2HeJ3rsq7PMr46zxDTV0t'
b'wncJh4wUkpMISwJoe76hj2lHBarv6TgEY3yHsueF8I/Dp3qisu7Ngn/3lqPkHR8jHpQmxvpp78XolhzQM3S8086TZZr1FLfn8mZ4'
b'jqB9qO7bQaynoassJFVXMFuCgW84A40aegmuWwyASDkpJsCfczhlhky19tQbc/i+ztjMmdx7VgYFyzDczRTSkRESiYUvA5Ahvn3t'
b'oA7c4KXnpK8ZOtqN81O6yxmh5NmWvcf7pBogeiZmN4E6ut85pefEDJluFZZ43xtXczr9VssycxzmSTfGNpfP4WCy3nhrO8RBeceH'
b'UMxRgIpnBahlAN0wvX+6JwvN189unxAtb5pNKSjc0BzhiKzvVnK757Kd151q2/np+ymnmSEeFASJE2qa8KsUPx3uDdAti0EjeeDr'
b'Cjh0DPVK+577xBGnBwW6mT9Q0eJiWM3iNJwo4uJQkj7/t8HdnMS/n7O6g+Tej9u/kT+npUTsl8qkXBVlmyMS8+x9OLmGaKtpSe/o'
b'leWveUSvyx4RW0IOKHjMLbnaEUuLVOWx7ncy7Pxa7jU65ibod3YuLfpKQ/szWeIY6keoO2wLECSOrSQG0rEuPuzi0NJh00k1uscS'
b'FvfpFuGuzvrG8BZ9KbHE0bCvGEBw6Zp7ulDBwWG991mWK6SQiHSpeJ/u3DEG2oyrNNyeFSncsDZBOi5qYrqmAx300E9pnvBkh/Sd'
b'2tJBst0Vb2h+U4RZB2p2TZRjNL/vAguLHOmVtY+KZz5VT1Ctpu1FemBR8bQ11/GjoB0FywhWiw0oFe+jXD1pzOMi+k4aXt+Ynd5z'
b'Qsja2H7q4j0QBauqYneB2dAii6aZK1rtOLEQ6YWO5f5jYuPH6wsp5uGQdFwnVtF8VbWIhve53N8sgx70xOovP/muoXOsks7pQEUn'
b'77b0CQGAc2z3IKWprfvxTgIb9ovddTUMNbLq7V1xWKkLhxbgu/2ergpt/BwrjJiuAhIFKgWFPvv55oLTwEN+5uEc8dR3t5ghMHB6'
b'SN922b2GnkM6cg2pnXmpxjEil0ifVTv90LBmtxhFu0pW8Uqp0gxp7b7XWsbJ5PfPKJSFPtVanoviUGROnI4Gp17bDQ2URlW/UVKb'
b'OROrSwfAagYR0NJ8VptnrSRurF50PdFLNWASCRUU111PTx/fFO9bQ8UZdeYCalMdnAsqr/F9ekfwFcPNUmXEy+OEEM0eE9Tc1Nvv'
b'RxzIYzenzbtKWJqH1gjyhuKr4nvmHnPVffGoWFWteEtkfzOE45kMfh3PV4gvj6iIeuIWCBZJ9zDFXUrpsBoivXNi7b8NvSKL1lfL'
b'VhHxzzbLi3+LPa+ajUg6WtphDZrlzP1dSOELhQlDmW8rpLYCpCiD3VhGiQ8AAoHfM4NdldrYbYRjXweMBSUc7c+gy/ucCG5NmzT6'
b'aaFYtkBMEvpEhvmmWMWYKlRBVtcns/kgEkysimM8rZD1mrIoP9NdiDH+E5ZsuTma5ltDEPY98XOtkMFAvnKEFGSLO6nfPy/lEHAW'
b'OIEPef2aUh0x4/zmob3t8h/1RzWGyG8xY/T1rD+TKJ4kLAhTjvvXQAsJD+bPuEG3BNjnKFLv3xJypJPp/wyRmKz43er3+mBIRrbb'
b'/tYNB/g/ffg2kfntxlPFPl2B/WApxtClH3l9CwcooH8KkJz+aXxmC7JSfo9SychTRjf+DFF7JqnpM78ZewfoQYYx8ck6FcRUIdZY'
b'EWJDX/OfaD8TvHUSb5+4ascwMLqUcouUOasi2XNmKnRV7/XG5LKN/YR/p3JjIFSZg99aIaUj2Zx/npyGLkhUgyDZv6axHWFPtHOJ'
b'34kg8b1h4suNp7QH4RvKNyVv9fwT0tTu3yJab0ORkE7qP0rJsUGk1Or83nAJmRPxFk0ReD3XJb5P9VryRGqqixDiWtkFWAWKZedy'
b'Leo+6cohwQE0Tgupi7orsTuzL6GAouQjBXSar1DcoE0ulq/rkApS4BZ9u2fu5d3wuocUD2A+QzreuebbwSX7U9xAN/lnaGRZrFz8'
b'DKZqFTdQdpHuQZc7oMvAbuYYBgCwuraC0/ApBjOtSf7OeC0adBw4j6Wj2xPkod9X1Y+Eq/SdincpxYo5+L3A1lSX9LZ8lCuvCWkH'
b'HMrS6/Dqcqadda8OrllX3k9JS9JTQG16L32evgL/9M9V1dk96QZeewwzGpLan4qWSAwzia+F+aVLTPt/qyF+/lIYWNINSYTVzOrg'
b'otQU+cZNRGy2vCQGmcLit3cqMSIlS5kpxPvUSAXpD8UtjJUQsbOtWwlEIVYgfvad/BSJDZ6AGryqm9qhbbIYi8CvctN2QHcTfyBI'
b'33QCbPOne7pIbboSGjUUK6+YgndU3biacqUT4izc4vK1hI3KGMcy3pTGWMVnjPhZgDfnC0ctriaO0eKe6yhyjXi/s2r/tAttkCEC'
b'PJ4TMN+hUy3ex3kqiYX13ERjOu5M3c+sipG8k+M353OrAKipYc8YslLSq98Ricd5b4rnN1nv/d8TysEtjJGsvSPCpD/06Tl3t/cO'
b'NaBgTYvZIVtqr6XF1WDN5quYU9DFaAdqc33agQrevr6bh1nKn915LH2b07eK3gHmxcU2Y7tKyp+vGOJnUgTys5RT/sUf2hfAk5pi'
b'5XQ0nO89A+MdF18SB6EcwK0YSlH9n5XT2ao+hAYfyS7xZYiERx24oinZ8e5AdRk567R+9hA3AYJZ3LL7VbdVc3cTYZ3pcyR1wVUL'
b'SPhcLs9fFa0QzOvvCMnFBTJWXA3f7W9e3lakpt1qbu1cGd21JIjpRMt19L7XG1cTIc2VDk5N3LSMJErRH5rAq5uOudPznUIDuCyu'
b'Ubwv8d09rgZrJ9c6CaAYy2y5GruSvEN0k1Dj6EHFAPlcJYS7GKZ4C8Hy1mC2dJIc4VvwPv+pSYh3SXh3kKBknrqxazc1+ZchiHPP'
b'LawIuwprWGnb/LhoLZ34Ea0gs0WAE63DBw/Z1Sm7gmvZLWHGxCBsoRTsAdFllsB/49eLkBu/JsDwGyo0UIcBVJUzbBFug2bI93za'
b'9/ir0nGns8l0y/z4bZmapwuvxzenBwBSVLIzr5jTBewcwtmcydWDDp3R7GEuG9REd0I87GBvg6qf1q5ORdXVrvk9E06Hd9J8TnLm'
b'nOTNNTh6n7TZ8dt3KI1ctlfYrHrOFuAIfiSgzTixl9sNPfN047KR00gfWivhV83yx3aC1qnCb7a9snMAFG+6Ja+3loN/pvJW894b'
b'cewawmG5evihLyaV0k1+NVHrrt9j4YRywF7nlxBiXKh3kM7OGlqfQdu1SoAiWr93/yw5UaWSW8wJeBNX1CdYgpheq4z6Z010d8Uv'
b'wqfsbnUk1uyH30KsBaMZBL1Z4qNfSurVf4Jcj1EpKXckO1SBSihIp6Vf97p3ziqBSRzrqf6HMFXATKVPEBjAM9sJre/9LWkF1D9v'
b'/zxg0/29w/f8tI4CSAwAfuiPEVSK1P/J8jIsIMJOlhUhR0Def1WS+YACnkTHQ0w2o/0TiLt5KTUrG/ud9tpAhNTDPh/KLIR9lxsv'
b'i9yAft6/zAxiAJwlBuw8fk9RaYOEsKgO0aN6Y2oS1igO4dfUXejXsLrv76Oa0DYbrNBwYN4TIUAHrXCaakUv+/kkx8yI59t6Ki2y'
b'fJpj/D4AzB7dip6tEYN6u3vRoKBkDhm1spJRRbhjoM8Bfie7Xl8fv6//HbGj+wWWTwH5LClYASePkM4yCc8wZzQ/b4OMFO/0rZ60'
b'i2mcOM9aAGu62/fYYrHcz6kRE1T/tJp3YAkPYOdMt3eCi9bxWUm/OX3GRtG9xl1xul01JzdxOJLuzJdS6NJaggOIPQ2rDE9LC6UH'
b'nJO2kIl/oaVS46C+uP9HHJLkR/JWz1JfEj5fJj5g2Q6ev8uX/O0AZDrFd1ld7KmpJkVrXkkXhWgC8a8RcrT1b1t8xrRfar/7U7oE'
b'wKn3WmdqHXS7iIXSvGN6VGqDRCJJ417u3wBn6aXisIdSas4IO/Bau1sINCniP4OuMpL9elR2O4SzupRIhwpAAmbmHBFkwhV7C11e'
b'9RAMwQk36o2w2pej5/yGlLqMI+fqORnaWdAANMnStc9qiZl9b456M7ZcdsftZv+l8qf3m3+uKzQFBlISwFvSWZzqQEMTwykaZimB'
b'6oyc9rQpufgU4urnVB/fDziDdAifo1Z9v2cM3rwfiF2+Hys0NYsFcPq56QzIcRinU9Jjcri15NIM+Z/HOEbIFj1hyDYx7G/Asg65'
b'23M3So6Mg6zq4vcNjh2zWcU/I7Kk2nc+2z4UeqNhZCOgBkYhK1LsvHSu2yDKg4bVjRKMtG96vzXc91/rpYiDMmg0wLt0v3l4lhoc'
b'5AJCcXhYfj/wAioWvTkNAjzBVKwnG5v5fVdUkd9jVf/0DhhJJH9POXuGA46iTYfM5v2WVb3HeumcuKF4RcSGYD5crKmYCoQjOUHO'
b'FtNW3vFzpYM9cYT0WSIYUlUnyjqh+X11ekk0T848INRmJfYCWeXHAPQSE+8KG76FJ3REpFPDWXm/8z5HPqKVEVffnt2oUvNs6fB5'
b'8PlWqpmmhsW0H+F/qNFwh3I2zptDeXt7iOfqgRbCH95J4fgGKebwStBSQW+XmDKJkeKu3gDE7zCv+aDPQtkt3K+PvnHT4jSFVNZg'
b'Rt/hUwsac88b4oh6I352wE2Pqh6f/6oM3KJ1RdyzQ1S3rdvRE46u8HlM7yEEKYp0bvg8iJ/TG1f3GT6PKs9NvFvVrvJTXrY4lxgj'
b'FsJMLe0IcapEBjSkdCFbCgbvCd3ULi2L30Ltf5R3wRNpAq5ZMDfpuWN2XMAdzrdeSvlmqxeTOkrHO3hjJGPeCOvqD9XUsMeYwjGL'
b'901FtTi9eCUEu94cVc01rG7Ea5a4GMzl8b3QO9QSyh/AUup5fd4zoS9C3NROx9Ut6ImkZBnsipppckE/7UXNa6h5NredMpLO88wQ'
b'YzXUFO9rjmGyzr2ncqUWJIWiJcwYMoajGNrK4F4xuasUkyCTE3MVI+IDpkVMAIHivPp8k3gEZZEjP8lIrHVm458hVhWJNQjcukHr'
b'JO4Ce+Pqevc3dKKj22JSG+envfpNA0Wy4rsgiaSOPsSjnG8RbVHsIF3b0CRSMWqJkRx6CT7dAJ43/4GgT64Ainp7zIspnSRNgmHV'
b'bdrGPcI9njESTMRgyXGtW9CpTLdtnSHTfBnU8FwjRktKu63ZW5Y7MqWgmjoJlJoEBUe+qroTpwg76gwdODXmdAHyd6W0GVmxfhXM'
b'0vw+lR4sKyPpUIZ6oLfBFZ8NbRDzQZuFGmxAKZ8Gc5ZmwGST1WXM0PwMwyBaOfDzfLTpF7dShYSUOOY4nk/J/JvsPRhbMa9bMeXM'
b'CThIpO84DHoakH2suBAqGUwo8QciJVz8Xtuqat2HAaQYiQ/puK7Do/bVfI1o2KpQw1vZ2SZ0aE3knJQcpK8RKsDEHVLxLJmait+2'
b'L0DBrnhHKn6GH4lzAWe2JHsvQ3UUS0V+tJ1Y8xJ1+9HV4HWl5rvUPo579Y5oS8EUW8Kposrz9p/mOQPvkDbdVAyJTZcKOM52SN/W'
b'u/zYbMepeAwhfWG5zzV/itdWD1FXwikmg6WvELMaiHbP+72Pt3oUb4J23m90VzqSM9qf3up2S2EuGrBEEyT2HAIo0A7HbFZw9z0/'
b'0NhIaqqC5TkGzTcUw8a1QkcLojwGQRFW0zDekjVvAFvFUrxZnKexNouQdVibcoGzy/FwVETsW2vWVN1slG/9bktvi9HtoCTXTBh7'
b'C2FXKhQp7DS/IdNvOaTiJPcGO2rFLmUYa5sihiEfEIz8PsqZKxYLZYLbs9nPt+BY91N5Bjm3NzVTXFQ9zddln0jfR1ui1rSbuRkN'
b'b8xUqgqSd/af5u0+XUIaUa+HjnEE/k+wKjwNPfcyyTktBu2u70tVURVRjdvmT/MRrLBCKPf7+jAXDJr5lnTP223hqOJCz77zbquo'
b'xgUf+h3QscVp3Z+A6ASmv8fV972KIcX7lJs6iLn4pb4X0nPuaduYupa0d//8z/XMYidLDWG4hUtL5zyx04BM3sAfTTqICIoGyaFC'
b'JWXLgwGxa/6UNhjgMa23QdBQCryQArLvvd6808Z8JKJaxy9KS6mAg+jJ0UXCZFClw74ejNVHyZXbxZFS4jWS+xo4nYNKneAYIfNV'
b'KPGH+GR/35sgq2iJ0WGwZHah9AyRwdh0myF02mco7a/vhFxFp9pqql41PzUBZlEJbqIFf1MkB2A35/czCi0R0q0upYCMfbcXY8Ws'
b'ykX07/nfvt0lfk9qNhmSayCBIMR39q2qKK09AdcA6QjfaXhEEQNvxP20VlhiRdJS7TNxbae+URwz13VaCDm0RSdz7ynfrTYhGY68'
b'N7gcKzd7Bss/WQCuxDhN0fN3uIkbzJitR6k64D0nH7NtcN1f4F9TVQhJ/6YRvNMKY6PaIz1K9BC9pB/YgL/I4LsRmw3MASfvLrwM'
b'kcwkRqTuP4u5Z3p1X9URm3zVmEYUWRwzccKTUpTa/t1dzDGkjcr8Ka3CqJ9K8pVcge+g2Brqui5SQ/i8oS6OnXeKjt/tKTABdPR9'
b'00EyyAiAIPgnur0gZcEB7vTdiYnFsCFHaKtU3k7VXsz93Z+UAow41Ah+WquQc6D/CMY1FFDFq9darqFREbZSvFSoqPnuP6iJoF+8'
b'hNuuAVxSMtPBIn1BePCTyApfyzuhagh3bV4pz6Xb3+1ppIE2sSQTom5PveoUPPJInc+Iuvp+RzRLIcT91zdxg8yImwNRSNtZMl4B'
b'z/WcQd2HNqYba+99nddsQpA65aNPaurVHdNuD+HziIkmY9ZEOA+Ooaa2Nmzw6XjuUdmdSw84kqahIiW21c9pMoIhiV5+mb6In5m/'
b'f+RHrbmUgEP+HUk9lNSj6mvEByTA1C3wRqmBwHel9km0XuI2MmPAHwBanFbzzPqT5Ep1uPAA6+26w0bi5SIIjLdntd/UXlwygZHV'
b'yhkfxRKeoQbpLsykWHwWkX0zNt25aoip4B/hyJRWkpLp7es3/b4A29HIzZPCTeuzRXeMheSxprcLGyTn5X3ldsyAjXW7vB7ITCEo'
b'KXQK/LQX1xKA7lHcBSQ1U4UHsMkNx80l3S6BoI03cBiko7lgoogO5X66y3QpAY//7OSRWqoLD8ABacaIkrh/k3WPYail5KheoqiF'
b'OtlOkdeVU068fwdT5bM8/YrotZzBbEWowTUQpQkwvqbybquxqLzj/hgzAfTXbYmTnVTSXHZQiJLdM1M8XAEBTklvpoxDxXW9RJGF'
b'/xGHiWtOUbUiCOrSQw2A4yF+FuP5bloMal7U+hKvX0bKjrFMIiOhfSrlCYgf/RFr5ZtbAWGDuPWdXyhHacz5OMHsulyYmrPFaH9D'
b'ry6kKETVbslHPcfg2IIy8InAAw2XHRQCdjuWlkHa4+pzyvnNC99Q8x/aLCUZSd/KUdlB4WStNylJaY2Mq5/tcfOTO8uVEYJ66RGy'
b'1B+KieuvyOFqLgyglWdMzJrfMoLsMa5+7//O1N6CWYboWULXC05T1VFM9LlBWbKEeD1VNP1GEjCfNKzK3YUMIyCOUfDcKBcVX0pe'
b'PsU61BDXHUTt3aQ6vll1ou6qadV4zhOjJehOYFbSJsy66K19akcVzDKR6RW8FV1cnM2K6b1ceTeucGn8PAaYVx9rrSaoeCMsP83v'
b'AGFFEYynSid0vPV8ffU8QTzE/bYiWloqwaHC2JaacAi7l/4Ruujk8RQTWbsf70QhKMGnfEtMPFucYBq1Na2PjWIYBRwNIIl8Q17D'
b'9fwdlLOZg8PIcqV4cThMz3F1AIgRN6iSeOajbqolTLH1U7xhr/Mw6vee1lbXIPmg6XC1pJWNFQ3VaQ79vqgxTkmiOe6PPsM7BVmM'
b'MlqqIFDhq7NWTNKuDnJ0lPZBvb51THRF30tNYivRiAp+UplN4xVCXVHNS0wqrdaP7e59Cc0V72eM/nHgjR118LQ45NsD5Fuf39Jm'
b'WHIyKP63dPYgR+sEV0W2oRTLDiRZtlkhc+tY3R9HkZhMMChIx8EdljQeArNU2nLN/CDvdqMARUh2BzS0Rb7uP+XX2p2f4obVKznt'
b'tsn5QYGzpW+qgrSICKspX8TaNENx5CBI89azz6e4qzecPOvYMzVQ6lglhVelpzQoX8R50xPTl57Go2tP4nsckXuqzhEXBKy3jBPC'
b'jWri5BYE4OFlBjOLS7+loNyQQoPxi5kel5vhyDlnhAYWyDFvcnHvp6TP0ZkewzKYpxQ7UCVYpKwNkuKtqRd09IkIK3UYWwQqkPuE'
b'fYDmM1v2PK/Qe4aaO+XLlvhCkKskXT3PM/hMpPeoPVxjdwGjpEDLeAzVWNjSQNGer92cuta8ZT+beIaysozyXoOzDvqhDekoadXp'
b'qvjy+qKrz8pkD+HamdQDZ4hYV1FXgbDYXJ4qEFFPN9/3tbc9VIty/EIgeaghnVXN8khXZus05i6zbZCUuBEphoBV5PJDXkYsAeZg'
b'qIUa16XcjCpfN/qKQCShk9EBeejW6O4Y8bZpphHGkzhEdv+kY4uah7RH8MUag7Wa3ud5Q0kGqv+V7tmAsiJUUADnyVjBjCkpvYUe'
b'RJu2vVG8toVAj9UfnDSFfU10OW/9+ui718DJIsB5p2ewflxBYJks563TgN8ooji6Ztx5bkrC3RVZPwqnd3JL1dunzQ2FsoGyOj5f'
b'sB/GVve4EEf3h1JNFdgwm8/9QNzAuWvKrGiP3vMHgr1YjZylZQSqKs/47G6L6+oBCYz9iOkrHWBz1Z/yZ7Ur9A0YXQ/QG1ltY3ng'
b'7yV9T/88eoVPMTQSdwszWVj86Hir+sMEwjrvYtdjM4uMqMS1iu2JI+MmXjLPP2UT9KkEQE3x8xiI+cH8hJ/90z4ntK//Ce0rMaiw'
b'iYsaXwHvSnxBYYA3rUG20OcR7RzLfhuc38X7PFbiRhS8fhYhq6K1ALPFyh9CcGWHf+p+T7TNX0SYO4Egikp7l1/GOj9cPvytcWqs'
b'i57wCxDWihBGx3yikYV7UiXeI0FD8beeqe4Rvm2pJR0PqEZ1e+U+i8ZnDNgExI69LlrAxggkc5nmCeSX70WYhBvxUhP7N+xzRX0n'
b'1YFggYPXhZnM5YQic3zv5FScHLMuEMjxYwlheRy1f+hORRwPxa/t7ZKBd8EUntFNZdXrDYAkwU7GwOvegT0kh10ICV1FQGf/QCPe'
b'85hEctBqOv6gRpSb1KIzgBaFYDFmkoLOnQtXAFDBrVpb6X/UV7V0iunz3EBaInS/BTIi7s5e84MRT3FLDtB37PZvON2YzrCOKhL9'
b'3eHZZDvoLt8BMb8R1WawwCvsg/49QZ1lBU1pWSdfOEgdu4S8tTXrb/7rNvcisFBr1O+F9W7yQeSztg9ZY25TKInzdQcwIyGWKu9U'
b'cprW/jzDm4Mk4ezfRkbBzvo4OBPkuKi/uMTlgEPe7xGm8RSvunLm+N2AbFrA/99aA+qtGKc6eTX7+ABJgihLbJ515R4/FYQ9Sf45'
b'5p9lVFQR67k4DupY0/t93OFtFoEmg7x9czeey/wtu3f+xlSvbE+2vMwR8PzQYIwEQ7l0pga/QKm5vpYQveN6AJHPp78ZEYKW59Z+'
b'uxrFDu0kw8D7+Penqa4RhARvqeX6WkLtnUk9cL6XfI+5FOE1IG355wbPkQw8/+A8lh5YdIJGYD0P5YN5gSt7J49AC9x21IyaPAvP'
b'E/qLLkMwLYDeR+vfy4Qq5SQA/B3fB/IcihsEDzdxkbj8fjNNdeWf7+AE5LYt0P4NtCcdQf1QBBHPZvBxyCtXIHqj5QbgCzbr2H/1'
b'91kDU/9N9P5wcDaICYG1D3LAd4dqlm+B/5f5fZdv/SVxK2Cu43eHTdouUPXbh4WDjyCCIk3Rrr/VtdcecX3vI8CquYPT1Eb5bz+4'
b'SBJ4ysQCVMm3vz74x+M9gULhtgJACFwOUzYih2hkJ4zk7sbhVsZz7/NDvGzVVNDkJvc+H/Dk3Yo3VTEF7sDzF+5M1WsmEUkqPuV0'
b'PsSIALb8ILppRzP8qqpvA/EZeWCOUqkbTLaGCj1yCvQIH2sDGBZ2hfTIp/x9hAEAa9xg7QRKZ/0bHZVi+LMCwAyMIGNwqEQ8ITjB'
b'DrlK0qLmnQHfoSbcl9NijkCEvR/KZ6vCsmmunPzQQvsy6S5F7DNxXwWXXGKc7wC59QfEPqpBI12Lfj/A9VWMLirM3zgdgacZMqWq'
b'yBJXThHVNlsgOmS7QQH83eDZHDlFMDuc/EUJQmVoG9uKU024QKXHnXtkNfXOat85R+WDuQKzZytlwVRfaMlSD4wdMVJoGGvKTzEI'
b'TsOr//BgscB8apJVZ7Z+d3hf4YmXuVcCEgoQUKSBtamMbnyrq23zBsK/s9NoBbjprh0jXfPD0eYvb5ee+U1BGPqt03o9R3zAgdUn'
b'Erfb48ZvhcdGDr6UuVu9fpPn2aD3Prv4cgB1SkU3vnGaPoBeSEXvJPZyIbSXOx7ATlNYaOhp9Xw42sDiqOUi1uONOdpqjq8hf/7Q'
b'b0GWUYXbzx3Iwn4LVcDOPBgFMj9033ZnvoOaGI/gu+9z4gfv+gTb7zC+5itodcVGS71nn/F1vBPht1MQEDZzNuOP6jMpuvmBLxyQ'
b'HD+pmvhip8Bhv60CXLpYXfujCDQ03jMrjISxe43tVN22wjBSHDIpiJawxBxafIdz++D1LgU2xkc59+MiqEeYNQ4Dj1ygVWWp/QZo'
b'xRwfcdAzJ49jhiugFKQD1A7Hkt/u2v4o56wxcAmQ0R8y4NwlMFVoTDgfMuD7aB0tnTX31ireFEXA6f/8me1VEYkbUeJT1v0e1Vhv'
b'ShwmNCIP+txTj/3tqwExTMl0F9mgSq5/XBnqgnYAeaj9IlAQyZuPBCBJfMFmdp4dynuAPdK86ULGJYDxe39DB4/Pymc4VmR/iwPA'
b'TdA338BXhiZpePg4mRS8cDB8zo+BgyR6cbRXZVmBowlz25vTCA2vD0aRiAxd5/+5t+LkQ9YmrkrzUX84wWq6FHUwa67dmBQm8aqW'
b'0WX5ielI2EmrhaqYWb8ZhGi5RlD8BzOtnvaxAyllzABdVlmLDiYFiHt87zzncoQYAsQaFh1p7LdyYomW8WG90p6xzvBth0qi4nup'
b'jtuzk2YgR4UESsQukaSflG5BOygevP8PDdbb9XYP3QnfyzSqRUrXl2SlUPGEgNFp5lh7fyN3lI+RcI79lL9xL08LJeTjW4jAjDnc'
b'HMArEp+ZI+8nuUuekrexVic+yPKm8oaHuPzmnmeaCKD0KwscWdHlFvYSz/nevkdeo5hHSvrMqDwIVz/lE//Iay4Yj6VltqJ1UbRH'
b'phTg6e7Qdc1tEXgBu6RkwZ9bVH/Rhn4z7vXs3v0FVbrx62HCi7ou+Tyn0G3m2FRSWCF+X1oEsmo2ndtKpk9I16/PNCBzDgaFIguU'
b'Dq8U46ZM1ZOe2zM2ZYfNcR9aSP/468SMPJpRPgdfrBst6l1n/cFRdqE0dVb0PZ8fOmYZjmZQRA6c5P///wDlPIr2')))
for polygons,n6,z6,m6 in zip(rd6,['连续人行道','机动车道','路缘','路边线','中线','过街斑马线'],[.198,.224,.256,.233,.239,.25],[stone,R,con,W,gold,W]):
 V=[];Fc=[]
 for poly in polygons:
  coords=[(*xy(*uv(*p)),z6) for p in poly]
  if sum(a0[0]*b0[1]-a0[1]*b0[0] for a0,b0 in zip(coords,coords[1:]+coords[:1]))<0:coords.reverse()
  Fc.append(tuple(range(len(V),len(V)+len(coords))));V.extend(coords)
 obj6=mesh(n6,V,Fc,[m6],[0]*len(Fc))
 obj6.data.validate()
 if n6 in ['路缘','连续人行道']:
  # vertical sides on exposed perimeter
  pass

path('沿街道路',[(314,161),(311,182.5),(335,286),(325,332),(333,361),(345,366),(463,397),(474,403),(465,443),(470,452),(924,645),(973,579),(971,565),(954,547),(981,486),(972,466),(902,388),(879,383),(841,391),(814,388),(785,356),(793,315),(787,290),(770,256),(747,247),(720,258),(628,290),(618,301),(570,276),(475,229),(448,227),(420,195),(397,193),(354,165),(314,161)],12)
path('组团道路',[(618,301),(701,342),(735,359),(783,361)],10)
path('东路',[(735,359),(793,445),(849,481),(889,513),(954,547)],11)
path('天枢支路',[(734,564),(826,513),(867,495),(980,476)],9)
path('天璇西路',[(655,531),(650,503),(655,486),(695,462),(739,433),(772,413)],9)
path('书院支路',[(793,445),(881,383)],6)
path('入口',[(501,466),(488,418),(534,396),(566.5,371.25)],8)
path('主广场',uvp([(789,-203),(772,-150),(756,-106),(738,-106),(708,-104),(686,-97),(672,-96),(672,-126),(670,-171),(665,-174)]),10,P,.13)
solid('入口广场',uvp([(757,-205),(811,-198),(799,-160),(783,-151),(753,-161)]),.26,P)
path('步道',uvp([(390,-60),(396,-16),(412,1),(434,-11),(462,-5),(489,-41)]),5,P,.26)
path('西路',uvp([(361,-31),(428,-45),(456,-61),(462,-109),(491,-129),(509,-146),(586,-146),(601,-131),(646,-115),(656,-87)]),6,P)
path('书院北径',uvp([(470,12),(485,14),(526,14),(561,29),(604,29)]),4,P,.28)
path('球场步道',uvp([(503,-174),(516,-176),(573,-176),(591,-164),(600,-132)]),4,P,.28)
path('入口园路',uvp([(803,-190),(806,-173),(798,-148),(796,-100),(791,-80)]),4,P,.28)

path('绿道',uvp([(880,-195),(870,-154),(890,-111),(910,-113),(909,-171),(899,-198)]),4,P)
group('02  摇光 · 双塔')
building('双塔基座',(319,180),25,26,0,2,5,'hall',False)
for x in [320,345]:
 building('摇光塔楼',(x,180),10.7,10.7,10,21,3.65,'tower')
p=[(375,243),(392,233),(411,235),(421,244),(394,258),(380,252)]
solid('西侧场馆',p,14,M)
for j in range(4):solid('西馆层板',p,.85,W,j*4.55)
path('西馆檐口',p+[p[0]],1.2,W,14,1)
group('03  开阳 · 体育场')
q=(438,327)
def oval(r):
 return [pt(q,(22 if i==0 else -22)+r*cos(t),r*sin(t)) for i in range(2) for t in [i*pi-pi/2+j*pi/40 for j in range(41)]]
solid('运动场平台',oval(26),.38,P)
solid('跑道',oval(24),.07,T,.38)
for j in range(1,9):
 solid('分道线',oval(24-j*.63+.085),.025,W,.44+j*.03)
 solid('跑道内圈',oval(24-j*.63),.025,T,.45+j*.03)
solid('内场',oval(18.8),.05,T,.70)
box('草坪',pt(q,-27,-17),54,34,.052,turf,.70)
for u,v,a,f in [(-27,-17,54,.17),(-27,17,54,.17),(-27,-17,.17,34),(27,-17,.17,34),(0,-17,.15,34),(-27,-9,8,.16),(-27,9,8,.16),(-19,-9,.16,18),(19,-9,8,.16),(19,9,8,.16),(19,-9,.16,18)]:box('球场线',pt(q,u,v),a,f,.04,W,.75)
for i in range(7):box('看台',pt(q,-26,-26-i*1.3),52,1.3,1.6+i*1.1)
for u in range(-24,26,8):box('支承',pt(q,u,-34),.8,.8,14)
B,end=batch('看台顶棚光伏阵列',q)
for u in range(-24,24,3):
 for v in range(-34,-25,2):B(u+.28,v,14.9,2.43,1.88,.11,pv)
end()
box('看台顶棚',pt(q,-26,-35),52,11,.85,W,14)
B,end=batch('看台顶棚桁架',q)
for u in range(-25,26,3):B(u,-35,14.85,.11,11,.46,A)
for i in range(7):
 for u in [-23,-14,-5,4,13]:B(u,-27.1-i*1.3,1.6+i*1.1,7.7,.52,.4,D)
end()
p=[(364,278),(398,264),(418,274),(391,286),(380,301),(366,301)]
solid('体育馆',p,16,D)
for i in range(5):path('体育馆水平遮阳',p+[p[0]],.85,W,3+i*3,.48)
solid('屋面',p,1,W,16)

for a,d in zip(p,p[1:]+p[:1]):
 for i in range(12):
  x,y=[u+(v-u)*i/12 for u,v in zip(a,d)];box('体育馆肋柱',(x-.25,y),.25,.25,16)
for i in range(3):
 for j in range(2):court(pt((349,344),i*16,j*9),15,8)

def college(x,y,w,d,h):
 q=(x-w,y-w*.5)
 box('书院平台',q,w,d,.56,P)
 box('庭院',pt(q,6,6),w-12,d-7,.58,F)
 for u,v,a,f in [(0,0,w,6),(0,6,6,d-6),(w-6,6,6,d-6)]:
  t=pt(q,u,v);arcade(t,a,f,4.5)
  building('书院宿舍',t,a,f,4.5,6 if h>=24 else 5,3.45,'dorm',False)
 box('入口连廊',pt(q,6,d-3),w-12,2.5,1,W,4)
 for u in (7,w-8):box('入口柱',pt(q,u,d-2),.4,.4,4)
 box('屋顶楼梯间',pt(q,2,1),4,3,2.4,A,5.5+(6 if h>=24 else 5)*3.45)
group('04  玉衡 · 书院')
for p in [(524,232,23,23,25),(560,217,22,23,24),(575,246,20,21,23)]:college(*p)
group('05  天权 · 书院与学研楼')
for p in [(704,319,24,24,25),(754,293,23,23,25),(747,337,22,22,24)]:college(*p)
def academic(q,w,d,heights):
 box('沿湖基台',pt(q,-1,-2),w+2,d+3,.65,P)
 building('学研楼平台',q,w,d,0,2,4.5,'hall',False)
 for i,h in enumerate(heights):
  a=i*(w-10)/2;length=d if i<2 else d*.78
  building('学研楼',pt(q,a,0),10,length,9,h,4.25)
  if i<2:
   box('院落绿顶',pt(q,a+11,7),(w-10)/2-12,d-10,.25,F,9.2)
   box('连桥',pt(q,a+10,8),(w-10)/2-10,2,.8,W,14)
 for u in [10,(w+10)/2]:building('临水连楼',pt(q,u,.35),(w-30)/2,4.6,9,2,4.25,'hall',False)
academic((506,291),52,40,[5,6,4])
academic((603,339),73,39,[3,6,5])
group('06  天玑 · 公共组团')
q=(499,435)
for u,v,a,f,h in [(0,0,17,41,10),(17,0,35,13,11),(17,32,36,10,12),(52,0,12,27,10)]:
 t=pt(q,u,v);arcade(t,a,f,4.5)
 building('公共建筑',t,a,f,4.5,2,4,'hall',False)
 box('屋面庭园',pt(t,1,1),a-2,f-2,.32,F,12.75)
 for j in range(2,int(a)-2,4):box('天窗',pt(t,j,2),1.6,2,.46,P,13.08)
box('中庭',pt(q,17,13),35,19,.4,L)
group('07  天璇 · 折角幕墙与绿坡')
K=1.34*sqrt(2)
def uv(u,v):return (u+v,(u-v)*.5)
def uvp(ps):return [uv(*p) for p in ps]
def deck(n,ps,z,h,m):return solid(n,uvp(ps),h,m,z)
def rod(n,a,b0,width,height,m):
 x,y=a[:2];u,v=b0[:2];r=.5*width/K/hypot(u-x,v-y);dx=-(v-y)*r;dy=(u-x)*r
 o=deck(n,[(x+dx,y+dy),(x-dx,y-dy),(u-dx,v-dy),(u+dx,v+dy)],a[2],height,m)
 if a[2]!=b0[2]:
  for i in (2,3,6,7):o.data.vertices[i].co.z+=b0[2]-a[2]
 return o
def prism(n,ps,z,z2,m):
 pts=[(*xy(*uv(x,y)),h) for (x,y),h in zip(ps,z)]
 k=len(ps);fs=[tuple(range(k))[::-1],tuple(range(k,2*k))]+[(i,(i+1)%k,k+(i+1)%k,k+i) for i in range(k)]
 return mesh(n,pts+[(x,y,h+z2) for x,y,h in pts],fs,[m],[0]*len(fs))
def border(n,p,z,w,h,m):
 for x0,x1 in zip(p,p[1:]+p[:1]):rod(n,(*x0,z),(*x1,z),w,h,m)
deep=surf('天璇 / 深色双银玻璃','163246',.14,.38,glass=True)
fog=surf('天璇 / 层间遮蔽','263947',.3,.42)
q0=(834,-98)
def towerpoly(i,scale=1):
 # Tapered plinth, bevelled lake elevation and open double-height screen at the crown
 f7=max(0,3-i)
 return [(834+x*scale,-98+y*scale) for x,y in [(-7,-12+1.27*f7),(-2,-18+1.27*f7),(6,-18+1.27*f7),(7,-13+1.27*f7),(7,14-.88*f7),(4,17-.88*f7),(-7,17-.88*f7),(-7,8)]]
skirt=[(815,-113),(829,-127),(846,-124),(854,-97),(845,-77),(826,-71),(816,-82)]
deck('天璇广场',[(812.5,-116),(830,-135),(851,-126),(857,-93),(845,-72),(822,-67),(812,-78)],0,.35,P)
deck('退进玻璃大堂',skirt,.35,5.75,deep)
deck('入口平台',skirt,6.1,.52,W)
border('裙房白色包边',skirt,5.2,.62,1.5,W)
for i in range(12):
 z=6.62+3.92*i; pp=towerpoly(i);env=towerpoly(i,1.025)
 core7=list(pp)
 if 3<=i<=5:core7=pp+[(827,-94),(828.65,-94),(828.65,-103),(827,-103)]
 if i>=9:
  core7=[(829.4,-110),(833,-114),(840,-114),(841,-111),(841,-88),(838,-85),(829.4,-85)]
 if i in (6,7,8):core7=[(827,-110),(832,-116),(840,-116),(841,-111),(841,-84),(838,-81),(830,-81),(830,-87),(827,-87)]
 deck('天璇 · 退台玻璃 %02d'%(i+1),core7,z,3.919,mist if i%3 else glass[1])
 deck('水平白铝板',core7,z,.37,W)
 deck('层间背衬',core7,z+.37,.37,glass[4])
 B,end=batch('天璇 · 外幕墙网格 %02d'%(i+1),uv(834,-98))
 for side,(aa,bb) in enumerate(zip(env,env[1:]+env[:1])):
  count=round(dist(aa,bb)*K/1.48)
  for j in range(count):
   x,y=[a0+(b0-a0)*j/count for a0,b0 in zip(aa,bb)]
   r=.059 if j%4 else .078
   if i>=9 and y>-87 and j%3:continue
   if i in (3,4,5) and side==7 and -103<y<-94:continue
   B(x-834-r/2,y+98-r/2,z,r,r,3.92,fin if j%3 else W)
  if side==7 and i in [3,4,5]:
   for y1,y2 in [(aa[1],-94),(-103,bb[1])]:rod('天璇分层',(*[aa[0],y1],z),(bb[0],y2,z),.42,.32,W)
  elif i<9 or side in (0,1,2,3):
   rod('天璇细挑檐',(*aa,z),(*bb,z),.39,.32,W)
 end()
 if i in [3,4,5]:
  # switchback exposed stair bay
  B,end=batch('天璇 · 外楼梯与平台',uv(827,-103))
  B(1.49,0,z,.12,9,3.92,mist)
  for k in range(1,6):B(-.24,1.5*k,z,.046,.05,3.92,fin)
  B(.09,0,z,1.35,1.15,.21,A);B(.09,7.83,z+1.96,1.35,1.17,.21,A)
  for k in range(12):
   for r in range(2):
    vv=1.15+(k if r==0 else 11-k)*6.68/12
    B(.08+r*.69,vv,z+k*1.96/12+1.96*r,.68,6.68/12,.21,W)
    B(.09+r*.69,vv,z+k*1.96/12+1.96*r,.026,.035,1.15,fin)
  for r in range(2):
   for dz in (0,1.11):
    rod('天璇梯段金属线',(827.09+r*.69,-101.85,z+dz+r*3.92),(827.09+r*.69,-95.17,z+dz+1.96),.12,.1 if dz else .28,W)
  end()
for y7 in [-94,-103]:box('中庭银框',uv(826.75,y7),.26,.14,11.76,A,18.38)
for z7 in [18.38,30.14]:box('中庭边框',uv(826.75,-103),.25,9.14,.32,W,z7)
# Slanted fascia along the upper two storeys
rod('冠部斜边',(826.8,-110,49.9),(826.8,-81,53.66),.38,.36,W)
for j in range(11):
 box('悬空天台竖框',uv(826.78,-110+j*2.86),.076,.081,11.72,fin,41.9)
deck('屋顶飞檐',towerpoly(4,1.045),53.66,.57,W)
deck('设备屋面',towerpoly(4,.97),54.23,.1,roofcolor)
B,end=batch('天璇 · 屋顶格栅与机房',uv(834,-98))
B(-3,-8,54.33,6,16,2.2,steel)
for i in range(30):B(-5.9,-13+i*.9,56.6,11.8,.117,.25,fin)
for i in (-5.6,5.6):
 B(i,-13,56.26,.22,26.3,.36,A)
 for j in range(-12,13,4):B(i,j,54.23,.19,.18,2.04,fin)
for j in range(16):B(-18.8,-109+98+j*1.5,.35,.25,.25,5.6,fin)
end()
for n,ps,h in [('南侧绿坡',[(824,-143),(839,-143),(845,-124),(826,-126)],[.54,.54,6.64,6.64]),('东侧绿顶',[(843,-117),(852,-102),(845,-80),(842,-87)],[6.64,6.64,6.64,6.64]),('滨湖绿顶',[(816,-110),(825,-113),(825,-77),(817,-84)],[6.64,6.64,6.64,6.64])]:
 prism(n,ps,h,.18,F)
 for j in range(4):rod('坡顶折线',(*ps[j],h[j]),(*ps[(j+1)%4],h[(j+1)%4]),.65,.55,W)
 for i,j in [(0,1),(1,2),(2,3),(3,0)]:
  if max(h[i],h[j])<1 or '绿顶' in n:continue
  vv=[(*xy(*uv(*ps[k])),z) for k,z in [(i,.1),(j,.1),(j,h[j]),(i,h[i])]]
  mesh('坡侧封板',vv,[(0,1,2,3)],[W],[0])
deck('屋顶花园',[(827,-125),(844,-123),(841,-117),(827,-117)],6.62,.15,F)
deck('屋顶花园',[(824,-79),(842,-79),(838,-76),(825,-73)],6.62,.15,F)
path('入口连接',uvp([(823,-151),(822,-132),(817,-116)]),5,P,.15,.23)
# entrance and sloped forecourt
path('入口步道',uvp([(779,-204),(779,-191),(779,-177),(777,-154)]),8,W,.36,.2)

box('门前铺面',uv(780,-195),18,10,.32,P)
group('08  天枢')
# 08 / metre coordinates on a local facade plane; all facade details are meshes.
al8=surf('天枢 / 珍珠灰铝板','D5D7D4',.41,.25,2.5)
mat8=surf('天枢 / 亚光窗间板','A9B4BA',.44,.24)
lvr8=surf('天枢 / 遮阳翼','E0E3E2',.32,.35)
gr8=surf('玻璃 / 天枢低铁灰','62808F',.17,.31,glass=True)
g28=surf('玻璃 / 天枢反射蓝','466475',.18,.34,glass=True)
g38=surf('玻璃 / 天枢百叶后衬','83959E',.21,.26,glass=True)
aqu8=surf('天枢 / 深青洞口','006982',.43,.16)
lime8=surf('书院 / 楼梯黄绿铝板','96CD23',.49,.14)
food8=surf('标志 / 食堂暖金','E79032',.33,.22)
for lit10 in food8.node_tree.nodes:
 if lit10.type=='BSDF_PRINCIPLED':
  lit10.inputs['Emission Color'].default_value=(1,.42,.076,1)
  lit10.inputs['Emission Strength'].default_value=.63
wine8=surf('标志 / 校徽紫','751576',.34,.08)
ink8=surf('标志 / 校名铸字','382D42',.37,.39)
roof8=surf('屋顶 / 光伏硅片','28354C',.25,.38,glass=True)
rail8=surf('连廊 / 浅银灰氟碳漆','B7C0C3',.45,.29)
sand8=surf('场地 / 米白廊面','DDC99E',.77,0,5.3)
ochre8=surf('屋顶 / 红景天','965949',.9,0,2)
class Parts:
 def __init__(self,n,u,v,ang=0):
  self.name=n;self.o=(*xy(*uv(u,v)),0);self.angle=ang-pi/4
  self.v=[];self.f=[];self.m=[];self.ids=[]
 def poly(self,vs,faces,m):
  k=len(self.v);self.v.extend(vs);self.f.extend([tuple(i+k for i in face) for face in faces])
  if m not in self.m:self.m.append(m)
  self.ids.extend([self.m.index(m)]*len(faces))
 def __call__(self,x,y,z,w,d,h,m=W,rise=0):
  self.poly([(x+i*w,y+j*d,z+dz+i*rise) for dz in (0,h) for i,j in ((0,0),(1,0),(1,1),(0,1))],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m)
 def disk(self,x,y,z,rx,ry,h,m,N=24):
  self.poly([(x+rx*cos(i*tau/N),y+ry*sin(i*tau/N),z+j) for j in [0,h] for i in range(N)],[tuple(reversed(range(N))),tuple(range(N,2*N))]+[(j,(j+1)%N,(j+1)%N+N,j+N) for j in range(N)],m)
 def done(self):
  o=mesh(self.name,self.v,self.f,self.m,self.ids);o.location=self.o;o.rotation_euler.z=self.angle
  return o
def fac8(n,x,y,w,d,i):
 return Parts(n,*[(x,y),(x+w,y),(x+w,y+d),(x,y+d)][i],i*pi/2)
def crown8(n,x,y,w,d,z):
 B=Parts(n,x,y)
 B(.08,.08,z,w-.16,d-.16,.16,roof)
 for a in [0,w-.18]:B(a,0,z,.18,d,1.04,W)
 for a in [0,d-.18]:B(0,a,z,w,.18,1.04,W)
 for a in (1.4,w-4.5):
  for k in range(10):
   B(a,d*.34+k*2.7,z+.16,3.1,2.37,1.04,al8)
   B.disk(a+1.55,d*.34+k*2.7+1.18,z+1.2,.94,.94,.08,D,12)
   for j in range(5):B(a+.77,d*.34+k*2.7+.82+j*.18,z+1.28,1.56,.035,.025,fin)
 B(w*.29,4,z+.16,w*.42,d-9,2.87,al8)
 B(w*.29-.16,3.84,z+3.03,w*.42+.32,d-8.68,.19,W)
 for a in [w*.29-.05,w*.71]:
  for j in range(8):B(a,9,z+.52+j*.27,.07,d-20,.15,slate)
 for a in range(16):
  for k in range(2):
   B(w*.33+k*w*.18,7+a*(d-14)/16,z+3.22,w*.16,(d-14)/16-.15,.14,pv)
 for k in [0,1]:B(w*.22+k*w*.56,3,z+.16,.14,d-6,1.08,fin)
 for j in range(4):B(1.75+j*1.23,5,z+.16,.8,1.45,1.55,fin)
 B.done()
# Paths traced from the public SUAT wordmark. The sign is extruded, no linked image.
glyph8=json.loads(zlib.decompress(base64.b64decode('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')))
def mark8(name,p,u,v,z,width,height,material,angle=0):
 cv=b.data.curves.new(name,'CURVE');cv.dimensions='2D';cv.resolution_u=1;cv.fill_mode='BOTH';cv.extrude=.022
 for ring8 in glyph8[p]:
  ss=cv.splines.new('POLY');ss.points.add(len(ring8)-1);ss.use_cyclic_u=True
  for pt8,(x,y) in zip(ss.points,ring8):
   pt8.co=((x/[416,112][p]-.5)*width,(.5-y/[84,108][p])*height,0,1)
 ob=b.data.objects.new(name,cv);c.objects.link(ob);b.context.view_layer.update()
 data=b.data.meshes.new_from_object(ob.evaluated_get(b.context.evaluated_depsgraph_get()))
 b.data.objects.remove(ob,do_unlink=True);b.data.curves.remove(cv)
 obj=b.data.objects.new(name,data);c.objects.link(obj);obj.location=(*xy(*uv(u,v)),z);obj.rotation_euler=(pi/2,0,angle-pi/4);data.materials.append(material)
 return obj
def glassdoor8(B,x,z,w,h):
 B(x-w/2-.22,-.34,z-.14,w+.44,.39,h+.45,steel)
 B(x-w/2,-.385,z,w,.055,h,g28)
 for i in range(5):B(x-w*.5+i*w*.25-.035,-.44,z,.07,.06,h,fin)
 B(x-w/2,-.44,z+h-.56,w,.065,.075,fin)
 for i in [-1,1]:B(x+i*.105,-.5,z+.87,.035,.08,.62,W)
 B(x-w/2,-.459,z+1.31,w,.03,.077,al8)


group('26  天枢 · 硕博公寓与食堂')
dorms8=[(881.5,-39.4,'天枢5'),(923.5,-39.4,'天枢4')]
for xx8,yy8,n8 in dorms8:
 w8=11*K;d8=43*K
 levels8=[.32,4.72]+[9.2+3.45*j for j in range(14)]
 top8=levels8[-1]
 B=Parts(n8+' · 楼身及幕墙背衬',xx8,yy8)
 B(2.98,.28,.32,w8-5.96,d8-.56,top8-.32,M)
 B(.22,.22,.24,w8-.44,d8-.44,.16,con)
 B.done()
 for side8 in (1,3):
  B=fac8(n8+' · 分格窗与三层凹廊 '+str(side8),xx8,yy8,11,43,side8)
  g8=d8/21
  for i8,(a8,b8) in enumerate(zip(levels8,levels8[1:])):
   h8=b8-a8
   for j8 in range(21):
    t8=g8*j8
    if j8 in ([4,12] if (i8//3+side8//2)%2 else [8,16]):
     B(t8,2.89,a8,g8,.15,h8,aqu8)
     B(t8+.44,2.82,a8+.18,g8-.88,.1,h8-.63,M)
     for v8 in (0,g8-.13):B(t8+v8,-.25,a8,.13,3.18,h8,cyan)
     B(t8+.13,.28,a8,g8-.26,2.64,.2,cyan)
     B(t8+.13,.35,a8+.2,g8-.26,.13,.74,aqu8)
     for l8 in range(3):B(t8+.12,.31,a8+.94+l8*.14,g8-.24,.09,.047,fin)
     if i8%3==0:B(t8,-.25,a8,g8,3.15,.18,cyan)
     if i8%3==2:B(t8,-.25,b8-.22,g8,3.15,.22,cyan)
     continue
    B(t8,.22,a8,g8,2.8,h8,al8)
    B(t8,-.25,a8,.11,.52,h8,W)
    B(t8,-.26,a8,g8,.49,.34,W)
    B(t8+.1,-.19,a8+.34,g8-.1,.45,.35,al8)
    B(t8+.18,.11,a8+.69,g8*.6,.15,h8-.94,[gr8,g28,gr8,g38,glass[4],g28][(i8*13+j8*7+i8*j8)%6])
    B(t8+.18,.055,b8-.67,g8*.6,.09,.065,D)
    B(t8+g8*.39,.03,a8+.69,.065,.12,h8-.94,fin)
    B(t8+g8*.66,-.21,a8+.32,.084,.46,h8-.32,W)
    B(t8+g8*.68,.015,a8+.4,g8*.315,.21,h8-.4,mat8)
    for l8 in range(6):B(t8+g8*(.69+.05*l8),-.24,a8+.34,.052,.28,h8-.34,lvr8)
    B(t8+.1,-.23,a8+1.16,g8*.62,.068,.063,fin)
    for l8 in range(10):B(t8+.24+l8*.223,-.21,a8+.68,.027,.034,.5,fin)
  B.done()
 for side8 in (0,2):
  B=fac8(n8+' · 端墙与竖向楼梯窗 '+str(side8),xx8,yy8,11,43,side8)
  ctr8=w8*.49
  B(0,0,.32,ctr8-1.04,.36,top8-.32,W)
  B(ctr8+1.04,0,.32,w8-ctr8-1.04,.36,top8-.32,W)
  for i8,(a8,b8) in enumerate(zip(levels8,levels8[1:])):
   B(ctr8-1.04,.25,a8,2.08,.14,b8-a8,M)
   B(ctr8-1.04,-.012,a8,2.08,.31,1.05,W)
   B(ctr8-1.04,-.01,b8-.45,2.08,.31,.45,W)
   B(ctr8-1.04,.12,b8-.98,2.08,.15,.065,fin)
   for l8 in range(4):B(ctr8-1.03,.026,a8+1.12+l8*.19,2.06,.074,.046,A)
  if not side8:
   glassdoor8(B,w8*.5,9.2,4.26,3.1);glassdoor8(B,w8*.5,.36,5.84,3.63)
   B(w8*.5-4.1,-4.63,4.08,8.2,4.7,.35,W)
   for l8 in (-3.7,3.7):B(w8*.5+l8,-4.17,.32,.22,.22,3.76,fin)
   B(w8*.5-2.3,-.115,13.57,4.6,.15,1.5,purple)
   lettering6(n8+' · 高架入口标识',n8,xx8+5.5,yy8-.079,14.32,3.35,W,cn=True)
  B.done()
 crown8(n8+' · 屋面风机、光伏及梯间',xx8,yy8,w8,d8,top8)
group('39  V10 · 八分饱食堂')
# Two lower levels and a dining level reached from the main walk
B=Parts('天枢5 · 食堂窗墙与绿化屋面',865,-39.4)
B(.45,.45,.29,16*K-.56,24*K-.9,13.39,M)
for zz10 in [.32,4.66,9.2]:
 for j10 in range(16):
  x10=.54+1.85*j10
  B(x10,.17,zz10,.088,.36,4.18,fin)
  B(x10,.13,zz10+3.07,1.85,.19,.088,A)
 for j10 in range(25):
  B(.16,.38+j10*1.8,zz10,.31,.092,4.24,fin)
  B(.13,.38+j10*1.8,zz10+3.07,.26,1.8,.09,A)
 B(-.07,0,zz10-.29,16.47*K,24*K,.29,W)
 if zz10<9:B(0,0,zz10,5.41,6.06,4.07,W)
B(0,0,13.39,16.4*K,24*K,1.28,W)
B(.3,.32,14.67,16.1*K,24*K-.65,.165,F)
for j10 in range(16):
 B(j10*1.87,.02,12.66,1.81,.32,.67,slate)
 for i10 in range(4):B(j10*1.87,-.13,12.7+i10*.174,1.83,.32,.055,A)
for j10 in range(2):
 B(-.58,-.72,8.58+4.76*j10,16.6*K,1.56,.32,W)
 B(-.62,-.73,8.53+4.76*j10,1.44,24*K,.37,W)
for i10 in range(4):
 for j10 in range(11):B(2.1+i10*2.45,5.25+j10*1.69,14.85,2.34,1.56,.19,pv)
for y10 in (1,24,40):B(8,y10,14.84,20,1.24,.086,P)
for x10 in (11,23):
 B(x10,26,14.84,3.4,6.21,1.08,A)
 for j10 in range(6):B(x10+.23,26.25+j10,15.92,2.94,.48,.07,slate)
glassdoor8(B,15.16,.32,5.7,3.46)
B.done()
B=Parts('八分饱 · 平层门厅与檐口',873,-39.4)
glassdoor8(B,0,9.20,4.18,3.13)
B(-3.6,-.85,13.14,7.2,1.17,1.49,steel)
B(-3.63,-.88,14.63,7.26,1.21,.12,fin)
for k10 in [-3.08,2.7]:B(k10,-.72,9.2,.38,1.27,4.19,W)
B(-3.2,-1.08,9.01,6.4,1.73,.19,P)
B.done()
lettering6('八分饱食堂 · 迎廊字','八分饱食堂',873,-39.89,13.87,5.26,food8,cn=True)
B=Parts('八分饱 · 门楣',873,-39.4)
B(-2.14,-.58,11.71,4.28,.12,.74,steel)
B.done()
lettering6('八分饱 · 门楣字','八分饱食堂',873,-39.715,12.073,2.94,food8,cn=True)
label8=lettering6('八分饱食堂 · 立面字','八分饱食堂',864.97,-19.1,14.03,7.4,food8,cn=True)
label8.rotation_euler.z-=pi/2



B=Parts('天枢 · 楼间铺地与树池',880.9,-38.4)
B(0,0,.055,54*K,11.9*K,.249,P)
B(11.6*K,11.9*K,.05,31*K,39*K,.24,P)
for i8 in range(11):B(12.3*K,24+i8*6.96,.29,29.1*K,.13,.024,stone)
for i8 in range(4):
 x8=28+i8*12
 B(x8,26,.29,1.06,66,.021,stone)
 for y8 in (32,54,76):
  B(x8-1.47,y8,.3,4,4,.34,W);B(x8-1.27,y8+.2,.64,3.6,3.6,.18,F)
  B(x8-1.1,y8+.46,.82,3.2,3.1,.51,ivy)
B.done()
group('08B  天枢 · 基座与运动场')


court(uv(848,-29.5),15,8);court(uv(848,-19.5),15,8)
p=[(820,540),(868,516),(955,555),(942,581),(920,592),(849,572)]
solid('综合基座',p,10,M)
B,end=batch('基座立面竖梃',(640,360))
for e0,e1 in zip(p,p[1:]+p[:1]):
 count=ceil(dist(xy(*e0),xy(*e1))/3.8)
 for j in range(count):
  xx,yy=[r+(t-r)*j/count for r,t in zip(e0,e1)]
  B((xx-640)/2+yy-360-.11,(xx-640)/2-yy+360-.11,0,.22,.22,10.5,fin)
end()
for z in [0,5,10]:solid('基座层板',p,.55,W,z)
group('27  天枢 · 学研楼与实验楼')
for xx8,n8 in [(953,'天枢3'),(978,'天枢2')]:
 yy8=-89.2
 B=Parts(n8+' · 双层幕墙内皮',xx8,yy8)
 B(.38,.38,10.55,20*K-.76,40*K-.76,46.75,M)
 B.done()
 for i8 in range(4):
  B=fac8(n8+' · 外层遮阳 '+str(i8),xx8,yy8,20,40,i8)
  long8=i8%2
  width8=K*(40 if long8 else 20)
  left8=0 if long8 else 6.28
  if left8:B(0,-.34,10.55,left8,.81,46.75,W)
  count8=32 if long8 else 14
  g8=(width8-left8)/count8
  for j8 in range(count8+1):
   x8=left8+j8*g8
   B(x8-.041,-.56,10.55,.082,.94,46.75,fin)
   if j8==count8:break
   for k8 in range(11):
    z8=10.55+k8*4.25
    core8=long8 and (j8<=4 or j8>=27)
    B(x8,-.14,z8,g8,.55,1.36 if k8<10 else .44,mat8 if k8%2 else fin)
    B(x8,.23,z8+.34,g8,.21,3.91,[gr8,g28,g38,gr8,glass[4]][(j8+k8//3)%5])
    if k8==10:continue
    if core8 and j8%4!=1:B(x8,-.15,z8+1.36,g8,.46,2.89,al8)
    else:
     B(x8+.49*g8,-.04,z8+1.36,.055,.32,2.89,A)
     for a8 in [2.17,3.47]:B(x8,-.18,z8+a8,g8,.43,.085,A)
     if j8%4==1 or not long8:
      for l8 in range(5):B(x8+.05,-.41,z8+1.62+l8*.52,g8-.1,.46,.094,lvr8)
     if long8 and j8%4==2:B(x8,-.21,z8+1.36,.58,.58,2.89,A)
  for k8 in range(12):B(left8,-.6,10.55+4.25*k8,width8-left8,.88,.175,A)
  B.done()
 crown8(n8+' · 设备检修带',xx8,yy8,20*K,40*K,57.3)
B=Parts('学研楼 · 低区机房百叶与紫色标带',950,-82,-pi/2)
for z8 in [.7,5.58]:
 B(0,-.225,z8,48*K,.59,3.91,mat8)
 for j8 in range(16):
  B(j8*5.57+1,-.325,z8+.48,3.66,.13,2.88,g28)
  for i8 in range(5):B(j8*5.57+1,-.4,z8+.61+i8*.5,3.66,.16,.075,A)
 B(0,-.49,z8+3.9,48*K,.76,.75,W)
 for j8 in range(3):B(j8*30+8,-.57,z8+3.86,11,.15,.83,purple)
B.done()
p=[(1022.5,-125.5),(1022,-84),(1036,-82),(1052.5,-107.5),(1051,-131)]
deck('天枢1 · 实验楼',p,10.55,22,al8)
for i8,(u8,v8) in enumerate(zip(p,p[1:]+p[:1])):
 # clockwise plan: use reversed edge so the fins point outside
 B=Parts('天枢1 · 铝板及格栅',*v8,atan2(u8[1]-v8[1],u8[0]-v8[0]))
 d8=dist(u8,v8)*K
 for k8 in range(6):B(0,-.25,10.55+k8*4.4,d8,.37,.18,W)
 if i8 in (2,4):
  B(.33,-.28,11.07,d8-.66,.29,20.86,slate)
  for j8 in range(int(d8/.39)):B(j8*.39,-.54,11.07,.126,.31,20.86,A)
 else:
  for k8 in range(4):
   for j8 in range(int(d8/5)):B(1.03+j8*5,-.085,11.77+k8*4.4,1.17,.19,2.45,g28)
 B.done()
deck('天枢1 · 屋面',p,32.73,.78,roof)
border('天枢1 · 压顶',p,33.51,.29,.65,W)
group('08C  天枢 · 设备与场地')


group('09  深理工环 · 主廊及支廊')
# Campus coordinates are in local 1.895 m increments.
stops=[(482.5,30,'玉衡西'),(523.5,41.5,'玉衡东'),(659,33,'天权西'),(699.5,36.5,'天权东')]
terraces=[(559.5,2,'西院一'),(580.5,2,'西院二'),(646,1.5,'东院一'),(677,1.5,'东院二'),(705.5,1.5,'东院三')]
# SUAT Loop 08. All distances along routes and between rails are in metres.
bh=2.35/K;half=3.5/K
line=[(482.5-bh,18),(708,18),(846,-44),(929+bh,-44)]
def skin(n,p,width,z,h,m):
 sides=[[],[]]
 for i,(x,y) in enumerate(p):
  def dr(a,b0):return Vector((a[1]-b0[1],b0[0]-a[0])).normalized()
  a=dr(p[max(0,i-1)],p[max(1,i)]);b0=dr(p[min(len(p)-2,i)],p[min(i+1,len(p)-1)])
  r=(a+b0)*width/(2*K*(1+a.dot(b0)))
  for sign,arr in zip([-1,1],sides):arr.append((x+sign*r.x,y+sign*r.y))
 deck(n,sides[0]+sides[1][::-1],z,h,m)
 return sides
rails=skin('主廊 · 通行面',line,7,8.48,.72,sand8)
def fence8(name,a,b0,z0=9.2,z1=9.2):
 length=dist(a,b0)*K
 if length<.01:return
 B=Parts(name,*a,atan2(b0[1]-a[1],b0[0]-a[0]))
 for h8,d8,w8,m8 in [(-.13,.29,.19,rail8),(.145,.052,.082,fin),(1.16,.08,.104,rail8)]:
  B(0,-w8/2,z0+h8,length,w8,d8,m8,z1-z0)
 num=ceil(length/.149)
 for j in range(num+1):
  x=j/num;B(length*x-.016,-.032,z0+(z1-z0)*x+.16,.036 if j%10 else .058,.064,1,rail8)
 B.done()
opal9=surf('玻璃 / 透光支廊顶','BDDBDA',.27,.19,glass=True)
def shelter8(name,a,b0,width,z1=9.2,main=False):
 length=dist(a,b0)*K;hw=width/2;rise=z1-9.2
 ang=atan2(b0[1]-a[1],b0[0]-a[0])
 B=Parts(name+' · 光伏顶与排水',*a,ang)
 nb=round(length/1.62);g=length/nb
 def along(y,z,w,h,m):B(0,y,z,length,w,h,m,rise)
 for dy in [-hw,hw-.14]:
  along(dy,12.7,.14,.49,W);along(dy,12.61,.14,.09,fin)
 for dy in [-hw+.16,hw-.38]:
  along(dy,9.201,.22,.014,steel)
  for k in range(3):along(dy+.03+k*.077,9.216,.022,.009,fin)
 for j in range(nb+1):
  lift=rise*j/nb
  B(j*g-.054,-hw,12.67+lift,.108,width,.4,rail8)
  if j==nb:break
  # Open joints admit slivers of sunlight between the PV laminates
  for i in range(4):
   y=-hw+i*width/4
   B(j*g+.026,y+.03,13.055+lift,g-.052,width/4-.06,.084,(roof8 if main else opal9),rise/nb)
   B(j*g-.02,y,13.14+lift,.04,width/4,.034,fin)
 for i in range(1,4):along(-hw+i*width/4-.038,12.823,.076,.343,rail8)
 for i in range(1,12):
  if i%3:along(-hw+i*width/12,13.139,.019,.009,slate)
 for j in range(nb):
  for k in range(1,4):
   t=(j+k*.25)/nb
   B(t*length,-hw,13.032+t*rise,.034,width,.024,A)
 for k in range(1,16):
  if k%4:along(-hw+k*width/16,13.038,.037,.019,fin)
 if main:
  along(-.073,13.155,.146,.026,fin)
  along(-1.45,9.201,1.31,.012,teak)
  along(-1.41,12.46,1.23,.3,rail8)
  along(-.193,12.425,.073,.06,W)
  for j in range(1,nb,3):
   x=j*g
   if a[1]==b0[1]:
    exits=([u for u,_,_ in stops+terraces] if a[1]==18 else [873,887,929,962])
    if any(abs((u-a[0])*K-x)<2.72 for u in exits):continue
   B(x-.29,-1.2,9.21,.58,.84,3.34,rail8)
   for z in (9.26,10.13,12.36):B(x-.305,-1.21,z,.61,.86,.054,slate)
   B(x-.095,-hw,12.49,.19,width,.21,fin)
   if j+3<nb and j%9!=1 and (a[1]!=b0[1] or all(abs((u-a[0])*K-x-1.77)>4.08 for u in exits)):
    for k in range(5):B(x+.32,-.91+k*.105,9.63,2.88,.095,.073,teak)
    for k in (.39,3.04):B(x+k,-.91,9.213,.098,.52,.424,steel)
 else:
  for j in range(1,nb,3):
   for dy in [-hw,hw-.18]:B(j*g,dy,9.2+rise*j/nb,.19,.18,3.55,rail8)
 B.done()
for i8,(a8,b8) in enumerate(zip(line,line[1:])):
 shelter8('主廊 %d'%(i8+1),a8,b8,7,main=True)
for i8,pts8 in enumerate(rails):
 for j8,(a8,b8) in enumerate(zip(pts8,pts8[1:])):
  cuts8=([u for u,v0,n in (terraces if not i8 else stops)] if not j8 else ([873,887,929] if i8 and j8==2 else []))
  tail8=a8
  for u8 in cuts8:
   fence8('主廊 · 竖杆护栏',tail8,(u8-bh,a8[1]));tail8=(u8+bh,a8[1])
  fence8('主廊 · 竖杆护栏',tail8,b8)


# Fill the two small outside mitres on the dogleg.
for j8 in (1,2):
 u8,v8=line[j8];dd8=atan2(-62,138)
 for sg8 in (-1,1):
  deck('转角屋面节点',[(u8,v8),(u8,v8+sg8*half),rails[(sg8+1)//2][j8],(u8-sg8*half*sin(dd8),v8+sg8*half*cos(dd8))],13.041,.117,roof8)
def spur(x,v0,v1,name,endz,door):
 rod(name+' · 接驳面',(x,v0,8.68),(x,v1,endz-.52),4.7,.52,sand8)
 shelter8(name,(x,v0),(x,v1),4.7,endz)
 for dx in [-bh,bh]:fence8(name+' · 栏杆',(x+dx,v0),(x+dx,v1),9.2,endz)
 if door:
  B=Parts(name+' · 入口门套',x,v1)
  B(-2.35,0,endz-.52,4.7,1.19,4.04,steel)
  glassdoor8(B,0,endz,3.84,3.12);B.done()
for x,vv,n in stops:spur(x,18+half,vv-.6,n,7.95,True)
spur(873,-44+half,-39.4,'八分饱 · 平层接廊',9.2,False)
group('31  V09 · 廊桥接驳与雨棚')
for x,vv,n in terraces:
 spur(x,18-half,vv,n,9.2,False)
 if x>600:continue
 # Sloped thresholds to raised planted courtyards
 rod(n+' · 庭院缓坡',(x,vv,9.06),(x,vv-5.8,9.42),4.68,.14,warm)
 B=Parts(n+' · 门廊',x,vv)
 for side9 in [-1,1]:
  B(2.19*side9-.092,-10.6,9.23,.184,10.62,.44,al8)
  for y9 in [-1,-5.3,-10.35]:
   B(2.17*side9-.09,y9,9.38,.18,.18,3.54,steel)
  B(2.26*side9-.1,-11,12.8,.2,11.04,.38,W)
 for j9 in range(10):
  B(-2.33,-11+1.1*j9,12.83,4.66,.082,.23,fin)
  B(-2.31,-10.94+1.1*j9,13.056,4.62,1.045,.076,gr8)
 B.done()
 # Canopy path links directly to existing raised garden
 strip7(n+' · 接驳铺面',[(x,vv-5.78),(x,vv-10.1)],4.58,9.56,warm)
for x,vv,n in stops:
 B=Parts(n+' · 入口宽框与雨篷',x,vv)
 for side9 in [-1,1]:
  B(2.5*side9-.19,-2,7.53,.38,2.9,4.46,W)
  B(2.53*side9-.25,-2.2,7.62,.5,2.38,.42,fin)
 B(-2.98,-3.25,11.98,5.96,4.1,.38,W)
 B(-2.89,-3.15,12.36,5.78,3.82,.09,fin)
 B(-2.3,-2.065,10.96,4.6,.15,.72,purple)
 B.done()
 lettering6(n+' · 入口字',n,x,vv-1.12,11.32,2.66,W,cn=True)
# Extension to north face of research podium. Open rail at both ends.
a9=929+bh
B=Parts('天枢 · 东折角与接合梁',a9,-44)
B(0,-3.5,8.48,(962-a9)*K+3.5,7,.72,sand8)
B((962-a9)*K-3.5,-3.5,13.09,7,7,.12,pv)
B.done()
shelter8('天枢 · 东接线',(a9,-44),(962+half,-44),7,main=True)
fence8('东折栏杆',(a9,-44+half),(962+half,-44+half))
fence8('东折栏杆',(a9,-44-half),(962-bh,-44-half))
fence8('东折端栏',(962+half,-44+half),(962+half,-44-half))
fence8('东折端栏',(962+half,-44-half),(962+bh,-44-half))
# Northern extension of existing plinth at the new tower position
group('38  V10 · 天枢3 临廊入口')
B=Parts('天枢3 · 门厅基座与层板',951.6,-81.98)
B(.35,0,.23,22.6*K-.7,32.75*K,8.61,glass[1])
B(1.4,0,9.2,20.7*K,32.8*K,1.35,slate)
for h10 in [.28,4.49,8.74]:B(0,0,h10,22.6*K,32.78*K,.46,W)
for j10 in range(34):
 for r10 in [.16,22.6*K-.31]:B(r10,j10*1.85,.29,.17,.12,8.59,fin)
for j10 in range(24):B(.34+j10*1.81,32.75*K,.28,.1,.11,8.64,fin)
for x10 in [.03,22.6*K-.16]:
 B(x10,0,9.2,.13,32.76*K,1.16,gr8);B(x10,0,10.36,.14,32.76*K,.07,fin)
B.done()
# connect high terrace behind the tower
B=Parts('天枢3 · 后场门阶',953,-89.2,pi)
for i10 in range(9):B(-25.2,-3.15+i10*.35,10.55,10.4,.35,.01,con)
B.done()
B=Parts('天枢2 · 门厅基座与层板',976.6,-81.98)
B(.35,0,.23,22.6*K-.7,32.75*K,8.61,glass[1])
B(1.4,0,9.2,20.7*K,32.8*K,1.35,slate)
for h10 in [.28,4.49,8.74]:B(0,0,h10,22.6*K,32.78*K,.46,W)
for j10 in range(34):
 for r10 in [.16,22.6*K-.31]:B(r10,j10*1.85,.29,.17,.12,8.59,fin)
for j10 in range(24):B(.34+j10*1.81,32.75*K,.28,.1,.11,8.64,fin)
for x10 in [.03,22.6*K-.16]:
 B(x10,0,9.2,.13,32.76*K,1.16,gr8);B(x10,0,10.36,.14,32.76*K,.07,fin)
B.done()
# connect high terrace behind the tower
B=Parts('天枢2 · 后场门阶',978,-89.2,pi)
for i10 in range(9):B(-25.2,-3.15+i10*.35,10.55,10.4,.35,.01,con)
B.done()

B=Parts('天枢 · 共享基座与侧庭',974.15,-82)
B(0,0,.21,2.5*K,32.7*K,9.93,slate)
B(0,0,10.14,2.5*K,32.7*K,.41,W)
B(0,32.65*K,10.55,2.5*K,.09,1.23,gr8)
B.done()
# ground road is diverted around the outside of the turn
detour10=[(941.6,-65.85),(946.9,-66.9),(947,-60),(947,-39),(950,-33),(958,-33),(977,-33),(1000,-33)]
for name10,w10,h10,m10,o10 in [('路肩',15.3,.194,stone,0),('绕行路面',11,.232,R,0),('中线',.095,.243,gold,0),('边线',.1,.249,W,-5.05),('边线',.1,.249,W,5.05),('侧石',.2,.267,con,-5.59),('侧石',.2,.267,con,5.59)]:
 strip7('天枢3 · '+name10,detour10,w10,h10,m10,o10,4)
for xx10 in [947]:
 B=Parts('过街线',xx10,-44)
 for j10 in range(13):B(-5+j10*.78,-1.46,.25,.38,2.92,.012,W)
 B.done()
# short, level connector from the outer edge
spur(962,-44-half,-48.74,'天枢3 · 转角短廊',9.2,False)
B=Parts('天枢3 · 入楼门框',962,-48.73,pi)
B(-3.13,-.02,9.15,6.26,1.52,4.94,steel)
B(-2.41,-.12,8.97,4.82,1.92,.23,P)
glassdoor8(B,0,9.2,4.24,3.18)
B(-3.22,-1.03,12.49,6.44,1.92,.39,W)
B(-2.68,-.29,12.94,5.36,.24,1.23,purple)
for r10 in [-3,2.54]:B(r10,-.67,9.18,.46,1.5,3.39,W)
B.done()
B=Parts('天枢3 · 门楣',962,-48.73,pi)
B(-2.17,-.58,11.72,4.34,.12,.7,purple)
B.done()
sign10=lettering6('天枢3 · 门楣字','天枢3',962,-48.414,12.056,1.83,W,cn=True)
sign10.rotation_euler.z+=pi
o10=lettering6('天枢3 · 入口标识','天枢3',962,-48.556,13.553,3.11,W,cn=True);o10.rotation_euler.z+=pi
# garden on freed portion of the podium
B=Parts('天枢2 · 台地庭院及林荫棚',979,-123)
for k10 in range(7):
 for j10 in range(2):
  u10=1+36*j10
  B(u10,k10*8.6,10.55,24,6.6,.27,W)
  B(u10+.26,k10*8.6+.28,10.82,23.48,6,.22,F)
  B(u10+.5,k10*8.6+.54,11.04,22.9,1.11,.26,leaf)
  for r10 in range(4):B(u10+1+r10*5.67,k10*8.6+2.11,11.04,4.85,3.45,.41,ivy)
for k10 in range(11):
 for u10 in [27,33]:B(u10,5.85*k10,10.55,.23,.24,3.35,fin)
 B(26.6,5.85*k10,13.9,7,.25,.29,W)
for k10 in range(19):B(26.6+k10*.38,-.4,14.19,.15,59.6,.26,teak)
B.done()
B=Parts('天枢3 · 台地西庭',953,-124)
for j10 in range(5):
 for x10 in [1,25]:
  B(x10,2+j10*11.5,10.55,11,9.6,.33,P)
  B(x10+.4,2.4+j10*11.5,10.88,10.2,8.8,.15,F)
  for k10 in range(3):B(x10+.86,3.1+j10*11.5+2.6*k10,11.03,9.23,1.59,.34,ivy if k10==2 else leaf)
B.done()



# West convex bend, splayed landing and stairs
west9=[(448,7),(476,18),(482.5-bh,18)]
r9=skin('玉衡 · 西折通行面',west9,7,8.48,.72,sand8)
for e9,f9 in zip(west9,west9[1:]):shelter8('玉衡 · 西向段',e9,f9,7,main=True)
for seq9 in r9:
 for e9,f9 in zip(seq9,seq9[1:]):fence8('玉衡 · 西向栏板',e9,f9)
B=Parts('西侧下行梯与平台',448,7,pi-.48)
B(-2,-3.5,8.48,7,7,.72,P)
B(-2,-3.5,12.82,7,7,.31,pv)
for k9 in [-3.4,3.29]:
 B(0,k9,9.2,5,.11,1.14,fin)
 B(4.6,k9,0,.18,.18,12.86,W)
for j9 in range(3):
 u9=5+j9*7.86;z9=9.2-j9*2.96
 for i9 in range(18):
  B(u9+.32*i9,-3.5,z9-(i9+1)*2.96/18-.21,.32,7,.21,con)
  B(u9+.32*i9,-3.5,z9-(i9+1)*2.96/18,.32,7,.028,warm)
 B(u9+5.76,-3.5,z9-3.21,2.1,7,.25,P)
 for side9 in [-3.4,0,3.4]:
  B(u9,side9,z9+1,5.76,.08,.085,steel,-2.96)
  B(u9+5.76,side9,z9-1.96,2.1,.08,.085,steel)
  for i9 in range(10):B(u9+.576*i9,side9,z9-.24-i9*.296,.06,.065,1.3,fin)
  if side9:B(u9+6,side9,0,.16,.16,z9+.76,W)
 B(u9,-3.5,z9+3.59,5.76,7,.31,pv,-2.96)
 B(u9+5.76,-3.5,z9+.63,2.1,7,.31,pv)
B.done()
strip7('西阶接线',[(435,13.8),(428,16),(417,13),(410,8),(412,1)],6.5,.32,P)
for x9,y9,z9 in [(450,7.79,8.48),(458,10.93,8.48),(466,14.07,8.48),(474,17.21,8.48),(942.25,-44,8.48),(953,-44,8.48),(962,-44,8.48)]:
 B=Parts('折廊支座',x9,y9)
 B(-.62,-.62,0,1.24,1.24,z9-.4,con);B(-1.97,-.74,z9-.4,3.94,1.48,.51,al8);B.done()
group('31B  V09 · 东廊与原桥墩')


# Flared white corners on the short glazed links
for x9,v9,n9 in terraces:
 for sign9 in [-1,1]:
  pts9=[(x9+sign9*(2.35+2.64*(1-cos(t9*pi/32)))/K,18-half-2.64*(1-sin(t9*pi/32))/K) for t9 in range(17)]
  deck('接廊 · 弧形挑板',pts9+[(pts9[0][0],18-half)],12.74,.31,W)
  strip7('接廊 · 弧形包边',pts9,.19,13.18,W,0,0)
if True:
 for x9,y9 in [(646,1.5),(677,1.5),(705.5,-7.08)]:
  B=Parts('天权 · 连廊入楼门套',x9,y9+.68,pi)
  glassdoor8(B,0,9.2,4.24,3.16)
  B(-2.72,-.03,9.16,5.44,1.73,3.84,steel)
  B(-2.8,-2.24,12.64,5.6,3.96,.42,W)
  for j9 in [-2.64,2.36]:B(j9,-.67,9.2,.28,.84,3.54,W)
  B.done()
  if x9>700:
   strip7('端翼门廊',[(x9,1.51),(x9,y9+1)],4.7,9.205,P,0,0)
   shelter8('端翼门廊',(x9,1.51),(x9,y9+1),4.7)


for x,vv,n in dorms8:
 spur(x+5.5,-44+half,vv,n,9.2,False)
 if vv<-39:continue
 B=Parts(n+' · 支廊桥墩',x+5.5,(vv-44+half)/2)
 B(-.59,-.59,.22,1.18,1.18,7.78,con);B(-2.17,-.69,8,4.34,1.38,.68,al8)
 B.done()


for aa,bb in zip(line,line[1:]):
 k=ceil(dist(aa,bb)/9)
 for j in range(k):
  x,vv=[v0+(v1-v0)*j/k for v0,v1 in zip(aa,bb)]
  if 715<x<735 or 793<x<806 or 819<x<829 or 833<x<843:continue
  x0,v0=x,vv
  if 599<x<610:x-=4;x0=x
  if 737<x<793:vv+=4.85
  if 799<x<802:x+=4
  if 824<x<826:x-=4;x0=x
  if (x,vv)!=(x0,v0):rod('桥墩悬臂',(x,vv,7.5),(x0,v0,7.5),1.38,.98,con)
  box('桥墩',uv(x-.38,vv-.38),.76,.76,8,con)
  box('柱帽',uv(x-.8,vv-.8),1.6,1.6,.48,W,8)
box('东端桥墩',uv(928.6,-44.4),.8,.8,8.48,con)
group('09B  滨水慢行桥')
# Plan anchors correspond to opposite landings on the vertical aerial
bridges7=[[(513,-64.8),(513.5,-61),(515,-55.5),(515,-49.5)],[(605,-67.6),(602,-63.5),(599.1,-61.3),(599.1,-59.4),(595,-52.5)],[(674.7,-68.2),(674.4,-65.2),(673.3,-64),(672.6,-60.7),(671,-56.7)],[(609,-31.6),(612,-32),(615,-34),(620,-33.9)],[(636,-64.6),(636.5,-61.4),(638,-56),(638.5,-52.2)]]



for ii,axes in enumerate(bridges7):
 width=[4.15,4.05,3.35,2.78,2.32][ii]
 strip7('慢行桥 '+str(ii+1),axes,width,.415,teak)
 for side in [-1,1]:
  strip7('桥面边带',axes,.25,.47,steel,side*(width/2-.1))
  strip7('桥扶手',axes,.112,1.52,teak,side*(width/2-.1))
  for k in range(3):strip7('桥横杆',axes,.042,.73+k*.245,fin,side*(width/2-.1))
 B,end=batch('慢行桥 · 立柱与下部结构',uv(0,0))
 pts7=soften7(axes,2)
 for a7,b7 in zip(pts7,pts7[1:]):
  dx=b7[0]-a7[0];dy=b7[1]-a7[1];ll=hypot(dx,dy)
  count=max(1,round(ll*K/1.75))
  for j in range(count):
   for d7 in (-1,1):
    rr=d7*(width*.5-.1)/(ll*K)
    B(a7[0]+dx*j/count-dy*rr-.025,a7[1]+dy*j/count+dx*rr-.025,.4,.05,.05,1.1,steel)
 end()
 for aa,bb in [(axes[0],axes[1]),(axes[-1],axes[-2])]:
  d7=(Vector(aa)-Vector(bb)).normalized()
  rod('桥头接坡',(*aa,.303),(*(Vector(aa)+d7*1.78),.165),width,.112,warm)
group('32  V09 · 桥台及岸线')
for i9,axes9 in enumerate(bridges7):
 w9=[4.15,4.05,3.35,2.78,2.32][i9]
 path9=soften7(axes9,2)
 strip7('钢箱梁',axes9,w9-.28,.325,steel)
 for side9 in [-1,1]:
  strip7('实木包边',axes9,.086,.457,teak,(w9/2-.35)*side9)
 for a9,b9 in zip(path9,path9[1:]):
  ll9=dist(a9,b9)*K
  B=Parts('横向桥面板',*a9,atan2(b9[1]-a9[1],b9[0]-a9[0]))
  ct9=ceil(ll9/.28)
  for k9 in range(ct9):B(ll9*k9/ct9,-w9*.48,.413,.013,w9*.96,.009,steel)
  B.done()
 for a9 in [axes9[0],axes9[-1]]:
  B=Parts('桥头铺装',*a9)
  B.disk(0,0,.05,3.83,3.83,.27,P,32);B.done()
 for a9 in path9[3:-2:5]:
  B=Parts('桥下双柱',*a9)
  for x9 in [-.6,.6]:B.disk(x9,0,-.11,.23,.23,.394,con,12)
  B.done()
for points10 in [[(513,-64.8),(512,-69),(513,-71)],[(515,-49.5),(515,-46),(514,-44)],[(605,-67.6),(606,-70),(607,-74)],[(595,-52.5),(591,-46),(588,-44)],[(674.7,-68.2),(676,-74),(674,-81),(674,-89),(674,-97)],[(671,-56.7),(669,-52),(670,-46),(675,-43)],[(609,-31.6),(605,-31),(603,-33)],[(620,-33.9),(625,-33),(630,-32)],[(636,-64.6),(635,-69),(633,-75)],[(638.5,-52.2),(639,-47),(642,-43)]]:
 strip7('短桥 · 岸坡接线',points10,3.82,.343,P,0,3)
# Low winding banks and tree-lined paths
strip7('湖畔 · 学研楼下步径',[(600,-43),(610,-47),(627,-42),(641,-50),(664,-49),(676,-53),(687,-54),(707,-60),(738,-59),(751,-61),(776,-54)],3.15,.294,P,0,3)
strip7('湖畔 · 亲水小径',[(646,-73),(667,-73),(675,-74),(691,-73),(700,-76),(707,-81),(731,-84),(741,-86),(753,-82),(770,-85),(781,-94)],3.46,.303,stone,0,3)
for q10 in [[(693,-73),(693,-84)],[(731,-84),(727,-95)],[(750,-83),(752,-95)],[(706,-59),(704,-52)],[(748,-60),(747,-49)],[(660,-49),(662,-44)]]:
 strip7('河岸小径接线',q10,2.85,.315,P)
for xx10,yy10 in [(697,-63.9),(731,-71.6),(772,-70.4)]:
 B=Parts('水面 · 涌泉与涟漪',xx10,yy10)
 for i10 in range(9):
  a10=i10*tau/9
  for j10 in range(8):
   r10=.48*j10/8
   B.disk(cos(a10)*r10,sin(a10)*r10,.145+.133*j10*(1 if i10%2 else .71),.098,.098,.148,opal9,7)
 for r10 in [1.15,1.95,2.53]:
  for j10 in range(45):
   a10=j10*tau/45
   B.disk(cos(a10)*r10,sin(a10)*r10,.15,.044,.053,.018,opal9,6)
 B.done()



# Boardwalk seats descending toward the water
for i9 in range(5):
 strip7('东庭临水坐阶',[(649,-43-i9*.42),(658,-42.85-i9*.42),(665,-43-i9*.42),(668,-43.15-i9*.42)],.87,1.11-i9*.18,con)
 strip7('木条坐面',[(649,-43-i9*.42),(658,-42.85-i9*.42),(665,-43-i9*.42),(668,-43.15-i9*.42)],.66,1.145-i9*.18,teak)
for j9 in [0,1]:
 xx9=741+13*j9
 strip7('湖东木台',[(xx9,-85),(xx9+3,-82),(xx9+13,-81)],4.31,.42,teak)
strip7('汀岸石边',shore7,.47,.184,con,0,0,True)


group('03B  开阳 · 75米无边泳池')
# Aerial straight edge on the track side, narrowing at the east end.
width6=12.5/K
u0=535;u1=u0+75/K;v0=-71.5;v1=v0+width6
poolpoly=[(u0,v0),(u1,v0),(u1,v0+1.7),(u1-10,v1),(u0,v1)]
deck('亲水平台',[(523,-74.8),(579,-74.8),(580,-72.6),(574.6,-69.3),(565,-64.35),(535,-64.35),(524,-66.9)],.05,.56,teak)
deck('泳池边沿',[(534.6,-72),(u1+.36,-72),(u1+.36,v0+1.92),(u1-9.9,v1+.4),(534.6,v1+.4)],.61,.115,W)
pool=deck('75 m · 无边泳池水面',poolpoly,.725,.058,azure)
pool['length_m']=75.;pool['width_estimate_m']=12.5
lettering6('池底校名','SUAT',548.6,-68.14,.80,21,W,True)
B,end=batch('池畔木栈道 · 溢水槽',uv(u0,v0))
B(0,width6-.07,.77,u1-u0-10,.12,.048,aqua)
for i in range(202):B(-9+.26*i,-3.22,.61,.022,2.62,.013,D)
for i in range(7):
 xx=1.5+5.65*i
 for x in (xx,xx+.36):
  B(x,-.77,.625,.037,.037,.95,fin);B(x,-.77,1.55,.037,.93,.045,fin);B(x,.12,.78,.037,.04,.8,fin)
 for j in range(3):B(xx,.12,.92+j*.23,.4,.045,.036,fin)
for i in range(9):
 xx=-2+5.1*i;B(xx,-2.92,.64,1.35,.49,.18,con);B(xx,-2.98,.82,1.42,.56,.06,W)
for i in range(5):B(-12-i*.32,-3.2,.02,.32,5,.59-i*.105,stone)
end()
for uu in (527,530.7):
 box('池畔花池',uv(uu,-71.0),3.25,4.54,.28,con,.61)
 box('池畔绿地',uv(uu+.13,-70.87),2.99,4.28,.04,F,.89)
for i in range(3):
 box('池畔坐阶',uv(576+i*.38,-73.9),.4,2.4,.61-i*.12,stone,.02)
for a6,d6 in [((525,-74),(525,-67.3)),((525,-67.3),(534,-65.4)),((576,-73),(579,-73))]:
 for z in (.74,1.61):rod('栏杆',(*a6,z),(*d6,z),.067,.085,fin)
 for j in range(10):
  box('栏柱',uv(*[x+(y-x)*j/9 for x,y in zip(a6,d6)]),.035,.035,1.08,fin,.61)
group('03C  开阳 · 田径与球场')
q=(438,327)
B,end=batch('球场草纹与禁区线',q)
for i in range(0,26,2):B(-27+i*54/26,-17,.75,54/26,34,.015,turf2)
for side in [-1,1]:
 x=side*26.96;lx=x if side<0 else x-3
 for j in (-5,5):B(lx,j,.766,3,.09,.027,W)
 B(x-3*side,-5,.766,.1,10,.026,W)
 for j in [-1.93,1.93]:
  B(x,j,.76,.07,.07,2.44,W)
  B(x+side*.98,j,.76,.045,.045,2.25,W)
  B(min(x,x+side*.98),j,3,.99,.05,.05,W)
 B(x,-1.93,3.2,.075,3.93,.077,W)
 for j in range(25):B(x+side*.98,-1.93+j*.16,.75,.011,.011,2.25,W)
 for j in range(12):B(x+side*.98,-1.93,.82+j*.19,.011,3.92,.014,W)
for i in [-1,1]:
 for j in [-1,1]:
  deck('弧区起跳面',[(546+i*29,-108+j*1),(546+i*29,-108+j*13),(546+i*37,-108+j*5),(546+i*37,-108+j*1)],.75,.02,stone)
for j in [-1,1]:
 for i in range(8):B(-20+1.36*i,j*(19.06+.63*i),.725,.1,.56,.03,W)
end()
ring('中圈',q,4.8,.085,.796,W)
ring('发球点',q,.01,.14,.798,W)
for k in (-1,1):
 ring('罚球弧',pt(q,21*k,0),4.76,.09,.799,W,-1.1 if k<0 else pi-1.1,1.1 if k<0 else pi+1.1)
B,end=batch('临湖副看台',q)
for j in range(5):
 B(-25,25+j*.68,.38,50,.68,.42+j*.43,con)
 for a in range(-24,24,6):B(a,25+j*.68,.8+j*.43,5.3,.37,.23,courtmat)
for a in range(-24,25,4):B(a,28.11,.38,.21,.21,6.32,fin)
B(-25,24.95,6.64,50,3.9,.31,A)
for i in range(52):B(-25+i*.96,24.96,6.95,.049,3.86,.085,W)
end()
for uu in (511,580):
 for vv in (-136,-83):
  B,end=batch('体育照明',uv(uu,vv));B(-.15,-.15,0,.3,.3,20,fin)
  B(-1.3,-.155,20,2.6,.31,1.7,D)
  for i in range(6):
   for j in (0,1):B(-1.24+i*.42,-.188,20.1+j*.79,.35,.387,.63,W)
  end()
group('16  摇光 · 入口庭园与双塔')
B,end=batch('双塔 · 设备格栅与竖框',uv(339.5,-20.5))
for x in [0.5,13]:
 for i in range(6):B(x+.5+1.8*i,x-.23,10,.2,.34,77.8,fin)
 for j in [0,1,2]:
  B(x+.5,x+.42+j*4.86,87.48,9.7,.13,1.95,D)
 for i in range(15):B(x+.46+i*.67,x+.4,89.43,.17,9.96,.26,A)
B(3,-3.4,4.8,18,3.5,.36,A)
for x in [4,10,15,20]:B(x,-2.9,.1,.27,.27,4.7,steel)
end()
deck('摇光前坪',[(342,-22),(356,-34),(370,-33),(370,-20),(342,-20)],.01,.24,P)
path('西广场接入',uvp([(366,-42),(366,-31),(375,-26),(384,-39),(390,-60)]),5,P,.18,.109)
path('摇光西路',uvp([(365,-23),(396,-16),(419,-10),(438,-18),(455,-22)]),4,P,.19,.11)
for i in range(3):
 box('休憩花台',uv(376+i*7,-21),5,2.4,.55,con)
 box('花台绿化',uv(376.12+i*7,-20.88),4.76,2.16,.26,F,.55)
# West venue
westp=[(375,243),(392,233),(411,235),(421,244),(394,258),(380,252)]
B,end=batch('西馆遮阳竖肋',uv(440,-45))
for aa,bb in zip(westp,westp[1:]+westp[:1]):
 count=ceil(dist(xy(*aa),xy(*bb))/1.8)
 for i in range(count):
  x6,y6=[a0+(a1-a0)*i/count for a0,a1 in zip(aa,bb)]
  B(x6*.5+y6-440-.055,x6*.5-y6+45-.055,.5,.11,.11,13.55,fin)
B(-4,-6,14.5,9,9,1.3,A)
for i in range(6):B(-3.6+i*1.35,-5.75,15.81,1.17,8.4,.12,pv)
end()
group('17  书院庭园和学研楼外部')
for i,(x,y,w6,d6,h6) in enumerate([(524,232,23,23,25),(560,217,22,22,24),(575,246,20,21,23),(704,319,24,24,25),(754,293,23,23,25),(747,337,22,22,24)]):
 q6=(x-w6,y-w6*.5)
 B,end=batch('书院 %02d · 内庭铺装及屋面'%(i+1),q6)
 z6=4.5+(6 if h6>=24 else 5)*3.45
 B(w6*.5-.72,6,.58,1.44,d6-6,.05,P)
 B(6,d6*.57,.58,w6-12,1.65,.06,P)
 for side in [0,w6-6]:
  for j in range(3):
   for k in range(5):
    B(side+.66+1.6*j,7+k*2.26,z6+.21,1.45,2,.11,pv)
  B(side+.97,d6-2.95,z6+.21,4.1,1.65,1.14,fin)
  for j in range(7):B(side+1.06+.56*j,d6-2.8,z6+1.35,.44,1.33,.1,D)
  B(side+.24,d6-.36,4.5,.12,.4,z6-4.5,A)
 for j in [6.3,w6-6.6]:
  B(j,7,.58,.31,d6-10,.39,teak)
 B(6,d6-3.1,5,w6-12,.07,.98,glass[1]);B(6,d6-.6,5,w6-12,.07,.98,glass[1])
 for j in range(7):B(w6*.5-1.4,-1.45-j*.24,.03,2.8,.24,.55-.072*j,stone)
 end()
for index,(x0,v0,w6,d6,hh) in enumerate([(544,-38,52,40,[5,6,4]),(640.5,-37.5,73,39,[3,6,5])]):
 B,end=batch('学研楼 · 通风百叶与天台细部',uv(x0,v0))
 for j,h6 in enumerate(hh):
  span=d6 if j<2 else d6*.78;x6=j*(w6-10)*.5;zt=9+h6*4.25
  for xx in [x6+.8,x6+8.25]:
   B(xx,1,zt+.2,.96,span-2,.145,A)
   for r in range(6):B(xx,1.2+r*(span-2)/6,zt+.345,.94,(span-2)/6-.38,.12,fin)
  for r in range(5):
   B(x6+2.56+r*1.06,span*.23,zt+2.82,.94,span*.19,.29,steel)
   B(x6+2.62+r*1.06,span*.235,zt+3.12,.83,span*.18,.07,A)
  for r in range(10):
   B(x6+.92+r*.91,-.22,.81,.09,.13,7.94,fin)
  B(x6+1,-2.15,4.1,8,2.3,.21,steel)
  for xx in [x6+1.3,x6+8.4]:B(xx,-1.83,0,.15,.15,4.1,fin)
  for r in range(4):B(x6+2.4,-2.32-r*.31,0,5.2,.31,.65-.12*r,P)
 for j in range(2):
  xx=11+j*(w6-10)/2
  for r in range(5):
   B(xx+.6,10+r*4.4,9.45,(w6-10)*.5-14,.74,.065,P)
 end()
 path('学研楼前步道',uvp([(x0-2,v0+7),(x0-2,v0-3.7),(x0+w6+2,v0-3.7),(x0+w6+2,v0+5)]),4.4,P,.14,.12)
group('18  天玑 · 入口广场')
# Paving, monument and forecourt
# Threshold contour segments on the original letter strokes as individual triangles.
def cast8(name,u,v,z,width,height,material):
 data=zlib.decompress(base64.b64decode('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'))
 B=Parts(name,u,v)
 def coord(x,y):
  return ((x/416-.5)*width,(.5-y/84)*height)
 def val(x,y):
  return data[y*416+x] if 0<=x<416 and 0<=y<84 else 0
 for j in range(-1,84):
  for i in range(-1,416):
   corners=[(x,y,val(x,y)) for x,y in [(i,j),(i,j+1),(i+1,j+1),(i+1,j)]]
   if max(k[2] for k in corners)<118:continue
   full=min(k[2] for k in corners)>117
   for tri in ([corners] if full else [corners[:3],corners[2:]+corners[:1]]):
    vtx=[];pairs=[]
    for a,d in zip(tri,tri[1:]+tri[:1]):
     if a[2]>=118:vtx.append(coord(*a[:2]))
     if (a[2]>=118)!=(d[2]>=118):
      t=(117.5-a[2])/(d[2]-a[2]);x,y=[aa+(dd-aa)*t for aa,dd in zip(a[:2],d[:2])];pairs.append(len(vtx));vtx.append(coord(x,y))
    k=len(vtx)
    if k<3:continue
    faces=[tuple(range(k)),tuple(reversed(range(k,k*2)))]
    if pairs:
     r,t=pairs
     if r+1!=t:r,t=t,r
     faces.append((r,k+r,k+t,t))
    B.poly([(x,depth,y+z) for depth in (-.035,.075) for x,y in vtx],faces,material)
 obj=B.done()
 import bmesh
 bm=bmesh.new();bm.from_mesh(obj.data);bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.00001);bm.to_mesh(obj.data);bm.free()
 return obj


# Gate and south elevation follow the university's Campus Life photograph
B=Parts('南入口 · 浅灰石材景墙',783.5,-184.5)
B(-.2,.06,.29,24.7,1.98,3.26,con)
for j8 in range(16):
 for k8 in range(2):B(-.21+1.545*j8,-.055,.31+1.623*k8,1.53,.15,1.61,al8)
B(-.24,-.07,3.55,24.86,2.16,.084,warm)
B(2.38,-.162,.65,2.6,.13,2.61,wine8)
B(-.45,-1.96,.33,25.25,1.86,.23,F)
B.done()
mark8('校徽 · 入口',1,783.5+3.68/K,-184.603,1.96,1.99,1.94,W)
cast8('校名 · 入口铸字',783.5+13.6/K,-184.558,1.96,14.86,2.37,ink8)
# Banner anchored to the flat southern facet of Tianxuan
B=Parts('天璇 · 南立面竖幅',836,-116.56)
B(-4.25,0,21.55,8.5,.14,19.58,purple)
for y8 in (21.51,41.14):B(-4.43,-.02,y8,8.86,.22,.1,fin)
for j8 in range(5):B(-4.18,.13,21.72+j8*4.77,8.36,1.34,.068,steel)
B.done()
mark8('天璇 · 校徽',1,836,-116.59,38.48,3.24,3.24,W)
for j8,t8 in enumerate('深圳理工大学'):lettering6('天璇 · 校名',t8,836.33,-116.594,35.13-j8*2.18,1.79,W,cn=True)
en8=lettering6('天璇 · 英文校名','SHENZHEN UNIVERSITY OF ADVANCED TECHNOLOGY',835.42,-116.595,29.68,12.56,W)
from mathutils import Euler,Matrix
en8.rotation_euler=(Euler((pi/2,0,-pi/4)).to_matrix()@Matrix.Rotation(-pi/2,3,'Z')).to_euler()
for u8,v8 in [(782,-179),(798,-181),(801,-186),(775,-190)]:
 B=Parts('主入口 · 灯旗',u8,v8)
 B.disk(0,0,.25,.08,.08,8.6,slate,12)
 B(0,0,5.12,1.09,.07,3.48,purple)
 for z8 in [5.1,8.61]:B(-.08,-.03,z8,1.28,.13,.056,A)
 B.done()
 mark8('灯旗 · 校徽',1,u8+.29,v8-.023,7.65,.75,.75,W)
 lettering6('灯旗 · SUAT','SUAT',u8+.29,v8-.024,6.51,.86,W)


B,end=batch('门前石材与旗台',uv(789,-184))
for xx in [-14,9]:
 for j in range(3):
  B(xx-.12*j,-4-.14*j,.26,4+.24*j,9+.28*j,.48-.12*j,con)
 B(xx+.25,-3.75,.74,3.5,8.5,.16,F)
for x6 in [-18,-16.6,-15.2]:
 B(x6,8,.26,.65,.65,.66,A)
 B(x6+.27,8.27,.92,.094,.094,11,fin)
for j in range(13):B(-8,-19+j*1.18,.312,16,.12,.045,stone)
end()
for xx in [712,727]:
 for j in range(3):
  box('天玑庭院步石',uv(xx+j*1.75,-171),1.6,4,.49,stone)
for j in range(2):
 B,end=batch('天玑 · 屋顶格架',uv(686+19*j,-184))
 for i in range(7):B(.6+i*1.5,1,13.02,.11,7.3,.26,A)
 end()
group('19  天璇和天枢 · 场地与门廊')
path('天璇东园',uvp([(850,-110),(861,-118),(881,-134),(903,-130),(914,-125),(927,-125)]),4,P,.21,.103)
path('天璇西侧',uvp([(816,-109),(815,-77),(822,-68),(840,-64),(859,-51)]),3,P,.22,.09)
for i in range(5):box('天璇门庭台阶',uv(816+i*.35,-112),.35,7,.13+i*.061,P)

strip7('天枢落客区',[(931,-78),(943,-87),(950,-88)],5,.282,P)
path('天枢环道',uvp([(931,-166),(955,-169),(1024,-166),(1043,-151),(1045,-128),(1042,-114)]),4,P,.17,.1)
strip7('公寓步行入口',[(913,-57),(916,-43),(927,-43),(947,-44)],4,.278,P)
strip7('天枢北侧步道',[(957,-49),(958,-36),(958,-22),(958,15)],4,.286,P)

group('20  入口、滨湖与场地补充')
# public entrance
B,end=batch('迎宾铺地和路桩',uv(789,-184))
for j in range(10):
 B(-30,-15+j*3.76,.26,18,.124,.032,stone)
for j in range(5):B(-31+j*4,-14,.263,.08,32,.03,stone)
for xx in [-23,-18,-12,-7,-3,2,7,11]:
 B(xx,-16,.26,.23,.23,.76,steel)
 B(xx,-16,.89,.25,.25,.08,W)
for xx in [-24,-16,11]:
 B(xx-2,1,.26,4,10,.44,con);B(xx-1.82,1.2,.7,3.64,9.6,.16,F)
for xx in [-17,-3,3]:
 B(xx,12,.26,2,.52,.51,teak)
end()
for j in range(4):
 box('引导铺装',uv(762+8*j,-164),5,2,.315,stone)
# Tianji courtyards and roof lights
B,end=batch('天玑采光格与屋顶步道',uv(684.5,-185.5))
for i in range(6):
 for j in range(8):
  B(2+2.13*i,10+3.29*j,13.07,1.87,2.95,.078,A)
  B(2.08+2.13*i,10.08+3.29*j,13.148,1.71,2.77,.039,glass[2] if (i+j)%3 else W)
for j in range(3):
 B(18,36+1.3*j,13.08,32,.92,.09,P)
for i in range(2):
 B(17,14+14*i,.4,35,1.8,.19,teak)
for i in range(7):
 B(17+5*i,14,.59,.11,.11,1.19,steel)
 B(17+5*i,15.8,.59,.11,.11,1.19,steel)
B(17,14,1.75,35,.08,.06,fin);B(17,15.8,1.75,35,.08,.06,fin)
end()
path('天玑入口前坪',uvp([(675,-173),(680,-189),(743,-189),(758,-181)]),6,P,.15,.092)
path('天玑侧径',uvp([(741,-189),(752,-172),(752,-144),(713,-138),(680,-140),(680,-185)]),4,P,.14,.097)
path('天玑门廊',uvp([(717,-189),(717,-198),(750,-198),(757,-192)]),4,P,.15,.09)
path('开阳球场支路',uvp([(525,-176),(515,-171),(515,-149),(525,-146)]),3.2,P,.141,.102)
path('书院侧径',uvp([(534,34),(548,53),(557,52),(574,40),(607,43)]),3.3,P,.142,.098)
path('天权侧径',uvp([(624,9),(630,32),(630,62),(641,78),(658,81)]),3,P,.16,.095)
path('天枢南引路',uvp([(1007,-166),(1008,-150),(1000,-148)]),5,P,.17,.096)
path('天枢东入口',uvp([(1043,-142),(1059,-134),(1072,-109)]),4,P,.14,.088)
path('天璇入口接驳',uvp([(810,-153),(825,-150),(852,-150),(871,-153)]),4,P,.142,.105)
# East office / podium access, perimeter frames, planted terraces
B,end=batch('东侧裙房入口、遮阳与设备屏',uv(990,-115))
for i in range(3):
 B(-2,-32-.32*i,0,13,.32,.46-i*.126,P)
B(-2,-34.4,4.52,13,6,.33,steel)
for xx in [-1.8,10.4]:B(xx,-34.2,0,.21,.21,4.53,fin)
for i in range(9):
 B(34+i*1.72,1,33.51,1.54,9,.2,pv)
for i in range(3):B(34+i*4.3,-9,33.51,3.45,5,1.34,fin)
end()
# changes of surface on access walkways
for i,(xx,yy) in enumerate([(390,-60),(478,11),(657,10),(894,-38),(803,-177),(602,-127),(938,-76),(516,-174)]):
 B,end=batch('导向牌 '+str(i+1),uv(xx,yy))
 B(-.29,-.09,.2,.58,.18,2.1,purple);B(-.36,-.12,2.28,.72,.24,.09,W)
 for j in range(3):B(-.2,-.098,1.42+j*.26,.4,.018,.046,W)
 end()
group('10B  书院庭院与步道')
for line5 in [[(478,11),(478,27),(500,27),(508,34),(538,34),(543,29)],[(501,28),(501,60),(480,60),(472,56)],[(509,13),(509,60),(499,69)],[(657,10),(657,29),(680,29),(681,68),(681,81),(656,81)],[(677,30),(698,30),(718,29),(719,10)],[(682,66),(706,66),(716,57),(718,29)],[(858,-42),(878,-42),(902,-42),(907,-5),(909,29)],[(847,-54),(867,-52),(900,-57),(910,-70),(910,-113)]]:
 path('院间步道',uvp(line5),3.2,P,.108,.09)
for xx,vv,n in stops:
 box('书院门前铺装',uv(xx-6,vv-4),12,4,.24,P)

group('28  书院 · 中庭外廊和楼梯')
# Open-sided galleries and split flights inside the outdoor courts.
for h8,(uu8,vv8,ww8,dd8,n8) in enumerate([(524,232,23,23,6),(560,217,22,23,6),(575,246,20,21,5),(704,319,24,24,6),(754,293,23,23,6),(747,337,22,22,6)]):
 x8=uu8*.5+vv8-ww8;y8=uu8*.5-vv8
 B=Parts(('玉衡' if h8<3 else '天权')+' · 庭院水平檐口 '+str(h8+1),x8,y8)
 for side8 in [6*K,(ww8-6)*K-2.45]:
  for j8 in range(n8+1):
   z8=4.5+3.45*j8
   B(side8,6*K,z8-.13,2.45,(dd8-6)*K,.41,W)
   if j8<n8:
    r8=side8+2.36 if side8<12 else side8+.04
    B(r8,6*K,z8+1.26,.084,(dd8-6)*K,.073,fin)
    for i8 in range(round((dd8-6)*K/.18)):
     B(r8,6*K+.18*i8,z8+.28,.034,.036,.99,fin)
   B(side8+.08,6*K,z8-.23,2.26,(dd8-6)*K,.09,slate)
 for j8 in range(4):
  xg8=6*K+2.15+j8*((ww8-12)*K-4.4)/3
  B(xg8,6*K,4.55,1.04,.56,n8*3.45,slate)
  for i8 in range(13*n8):B(xg8,6*K+.49,4.65+i8*3.45/13,1.04,.16,.083,fin)
 B.done()
 # Double return stair and rounded solid balustrades
 B=Parts('书院 · 果绿露天楼梯 '+str(h8+1),x8+ww8-6-2.15,y8+dd8-7.9)
 for j8 in range(n8):
  z8=4.54+j8*3.45;rise8=3.45 if j8 else 3.93
  for l8 in [0,1]:
   z1=z8-rise8*(1-l8*.5)
   for i8 in range(11):
    y9=(i8 if l8==0 else 10-i8)*.315
    B(-1.53+1.48*l8,y9,z1+rise8*(i8+1)/22-.18,1.48,.318,.18,lime8)
   yy9=3.465 if l8==0 else 0
   B.disk(-.047,yy9,z1+rise8/2-.22,1.5,1.46,.22,lime8)
   B(-.12,yy9-.57,z1+rise8/2-.22,2.2,1.16,.22,lime8)
   for i8 in range(18):
    def edge8(idx,r):
     t=idx*pi/18+pi*l8
     return (-.047+r*cos(t),yy9+r*sin(t))
    pts8=[edge8(idx,r) for idx,r in [(i8,1.5),(i8+1,1.5),(i8+1,1.405),(i8,1.405)]]
    B.poly([(*p,z1+rise8/2+z) for z in [-.21,1.05] for p in pts8],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],W)
   z9=z1+rise8*.5*l8
   B.poly([(x,y,z9+y/3.465*rise8*.5*(1-2*l8)+z) for z in [-.18,1.05] for x,y in [(-1.55+2.91*l8,0),(-1.43+2.91*l8,0),(-1.43+2.91*l8,3.465),(-1.55+2.91*l8,3.465)]],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],W if not l8 else lime8)
 B(-.25,-.18,.59,.42,3.78,n8*3.45+.49,lime8)
 B.done()

group('21  开阳 · 临湖铺装与园路')
# Pool-side path, bypass to the land side, and separate curved path at the east turn
sp7=[(486,-94),(495,-82),(506,-78.5),(515,-77),(523,-76.2),(568,-76.2),(582,-76.1),(590,-77.4),(596,-82),(600,-94),(601,-112),(592,-124),(588,-130)]
for off7 in [-1,1]:strip7('看台后场收边',sp7,.22,.342,warm,off7*1.96)
strip7('看台后场',sp7,3.82,.34,stone)
strip7('泳池西侧园路',[(515,-77),(520,-75.5),(523,-70),(522,-69.3),(519,-69.3)],3.25,.38,warm)
strip7('主场地东侧弧道',[(574,-135),(587,-133),(596,-125),(601,-115),(601,-98),(594,-87),(591,-83),(588,-81),(579,-80),(571,-79)],3.5,.405,sand)
# Faceted arts building, planted shoulders, arrival apron cut around the base
apron7=[(598,-89),(603,-84),(610,-81),(617,-80),(625,-81),(638,-72),(643,-73),(650,-82),(649,-100),(642,-114),(629,-120),(610,-118),(602,-112)]
deck('滨水艺术广场',apron7,.035,.273,warm)
for a7 in [[(602,-110),(618,-114),(630,-114),(614,-117),(604,-115)],[(639,-112),(641,-106),(645,-105),(643,-111)],[(602,-94),(603,-88),(612,-84),(614,-85)]]:
 deck('广场绿岛',a7,.31,.24,F)
strip7('场馆亲水木平台',[(605,-73.6),(615,-75.7),(622,-78.4),(629,-78.4),(636,-72.4),(641,-71.5),(646,-73.5),(651,-79.4),(659,-79.6)],5.4,.334,sand,0,3)
strip7('临水压顶',[(605,-73.6),(615,-75.7),(622,-78.4),(629,-78.4),(636,-72.4),(641,-71.5),(646,-73.5),(651,-79.4),(659,-79.6)],.34,.39,W,2.61,3)
strip7('场馆入口园路',[(586,-146),(603,-132),(610,-123),(613,-116),(616,-110)],5.2,.322,P)
strip7('场馆湖边接线',[(617,-81),(625,-81),(638,-73),(645,-75),(653,-85),(660,-87),(672,-126)],4.1,.347,stone)
strip7('开阳观赛道',[(599,-92),(604,-99),(610,-112),(622,-116),(631,-117),(643,-112),(650,-106),(656,-90),(653,-80)],3.18,.326,P)
# Shallow emergent beds on bends, separated from the clear water channel
for bank7 in [[(682,-68),(689,-66.9),(695,-69),(690,-67),(684,-67)],[(759,-78),(769,-79),(776,-86),(770,-77),(765,-76)],[(554,-61),(567,-61),(561,-60)]]:
 deck('沿岸浅水',soften7(bank7,2,True),.15,.014,rill)
# Waterfront steps at the avenue facing Tianxuan
for k in range(5):
 box('临水大台阶',uv(785.3+k*.77,-94),.775,14,.19+k*.112,warm)
strip7('天璇前坪过街段',[(789,-87),(796,-87),(805,-90),(813,-93)],5,.287,P)

# PV panels follow the two angled roof planes of the gym
shape7=[(364,278),(398,264),(418,274),(391,286),(380,301),(366,301)]
def in7(x,y,p):
 return sum(1 for (i,j),(k,l) in zip(p,p[1:]+p[:1]) if (j>y)!=(l>y) and x<i+(k-i)*(y-j)/(l-j))%2
B,end=batch('体育馆 · 光伏屋面',uv(0,0))
for u7 in range(448,489,2):
 for j in range(25):
  v7=-120+j*2.6
  if all(in7(*uv(u7+dx,v7+dy),shape7) for dx in (-.44,2.36) for dy in (-.44,2.89)):
   B(u7,v7,17.08,1.87,2.46,.115,pv)
   B(u7+.92,v7,17.196,.021,2.46,.025,fin)
end()
group('22  光伏廊顶与书院屋面')

for i,(x,y,w7,d7,h7) in enumerate([(524,232,23,23,25),(560,217,22,23,24),(575,246,20,21,23),(704,319,24,24,25),(754,293,23,23,25),(747,337,22,22,24)]):
 q7=(x-w7,y-w7*.5)
 B,end=batch('书院屋面 · 连续光伏和检修道',q7)
 z7=4.5+(6 if h7>=24 else 5)*3.45+.22
 for j in range(3):
  for m7 in range(int((w7-7)/1.08)):
   B(6.5+m7*1.08,.56+j*1.62,z7,1.02,1.54,.11,pv)
 for j in range(8):B(2.05+j*.49,1.24,z7+2.6,.34,2.43,.4,fin)
 B(6.3,6.5,.6,1.35,d7-10,.065,P)
 B(w7-7.5,6.5,.6,1.35,d7-10,.065,P)
 end()
group('23  学研平台 · 种植庭院')
for x7,y7,w7 in [(544,-38,52),(640.5,-37.5,73)]:
 for side in range(2):
  start=x7+10+side*(w7-10)/2;wid=(w7-30)/2
  B,end=batch('学研庭院 · 摆台和树池',uv(start,y7))
  for j in range(5):
   vv=11.4+4.4*j
   for xx in (1.5,wid-3.85):
    B(xx,vv,9.46,2.3,2.15,.32,warm)
    B(xx+.11,vv+.1,9.78,2.08,1.95,.28,F)
    for k in range(3):B(xx+.14+k*.67,vv+.17,10.06,.61,1.76,.25+.19*((j+k)%3),leaf if k%2 else ivy)
  end()
  strip7('平台种植庭院步径',[(start+wid*.5,y7+6),(start+wid*.5,y7+33)],2.7,9.548,warm,0,0)
# Grove and sinuous bypass between the eastern courts
grove7=[(859,-79),(863,-65),(876,-62),(894,-68),(906,-81),(903,-98),(888,-107),(873,-102),(864,-96)]
strip7('林间环形园路',grove7,3.22,.312,warm,0,3,True)
strip7('林下支径',[(854,-88),(874,-90),(887,-81),(899,-79),(910,-80)],2.5,.33,P)
strip7('林下支径',[(874,-129),(873,-103),(880,-93),(888,-84),(884,-71),(876,-62),(871,-52)],2.6,.323,sand)
for xx,vv in [(873,-90),(890,-82),(881,-94)]:
 deck('林下休憩点',[(xx+2.47*cos(k*pi/16),vv+2.47*sin(k*pi/16)) for k in range(32)],.03,.31,P)
 arc7=[(xx+2.07*cos(.8+k*.15),vv+2.07*sin(.8+k*.15)) for k in range(25)]
 for z7 in (.455,.58,.7):strip7('弧椅基座',arc7,.54,z7,con,0,0)
 strip7('弧椅',arc7,.66,.79,teak,0,0)
group('24  开阳 · 学研组团滨湖附翼')
# Low plinths and planted roofs visible beside the three research bars
for kk,(x7,y7,ww,dd) in enumerate([(522,-33,18,35)]):
 shape=[(x7,y7+5),(x7+4,y7),(x7+ww,y7),(x7+ww,y7+dd),(x7,y7+dd)]
 deck('附翼 · 檐下幕墙',shape,.18,8.69,M)
 for z7 in (.34,4.36,8.67):deck('附翼 · 白色檐口',shape,z7,.37,W)
 border('附翼 · 女儿墙',shape,8.99,.41,.63,A)
 B,end=batch('附翼 · 立面竖梃和屋顶种植带',uv(x7,y7))
 for i7 in range(1,dd-5):
  for x0 in [-.07,ww-.07]:B(x0,i7+4,.58,.15,.072,8.12,A)
 for j in range(4,ww):B(j,-.055,.55,.072,.14,8.19,fin)
 B(.65,5,9.05,ww-1.3,dd-6,.16,F)
 B(4.3,1.24,9.05,ww-5,4,.16,F)
 B(ww*.41,8,9.23,2.61,dd-13,.09,P)
 for j in range(3):
  B(ww*.32,6+j*(dd-6)/3,9.32,ww*.42,2.62,1.43,con)
  B(ww*.32-.06,5.92+j*(dd-6)/3,10.76,ww*.42+.12,2.75,.135,W)
  for m7 in range(6):B(ww*.32+.25+m7*ww*.06,6+j*(dd-6)/3,10.9,ww*.04,2.46,.08,fin)
 end()
strip7('玉衡门前林荫道',[(513,-45),(518,-37),(518,-16),(518,6),(524,13)],4.8,.333,P)
strip7('西侧步桥连接',[(515,-45.4),(522,-38),(531,-36),(539,-35),(542,-24),(542,4)],3.75,.32,stone)
strip7('书院环路接坡',[(473,26),(469,19),(470,11),(479,7),(497,8),(507,9),(518,8)],3.6,.31,warm)
strip7('东院门前交会',[(630,32),(636,25),(641,24),(656,25),(671,25),(682,29),(699,31),(715,27),(718,19)],3.7,.32,P)
strip7('体育馆外环',[(491,-129),(485,-119),(489,-105),(494,-89),(495,-81),(488,-73)],3.35,.29,P)
strip7('艺术广场接桥',[(606,-85),(606,-80),(608,-74)],4.1,.352,warm)
strip7('滨水漫道 · 木平台',[(526,-37),(533,-38),(541,-40),(550,-43.3),(571,-44),(590,-44),(598,-40),(599,-38)],2.21,.312,sand)
# Volumes and layered parapets of the covered podium court

# Sloped green shoulders flanking the tower portico
for tri7,ht7 in [([(813,-111),(816,-110),(816,-99),(813,-99)],[.49,5.1,6.56,.65]),([(813,-87),(816,-87),(821,-78),(818,-78)],[.6,6.5,6.53,.66])]:
 prism('迎湖斜坡',tri7,ht7,.19,F)
 for k in range(4):rod('斜坡白边',(*tri7[k],ht7[k]),(*tri7[(k+1)%4],ht7[(k+1)%4]),.43,.35,W)

group('25  天枢 · 台地花园和遮阳百叶')
B=Parts('天枢 · 台地圆形花池与连片绿屋面',958,-129)
B(0,-.53,10.55,47*K,3.86,.19,F)
for j8 in range(8):
 B(16.7*K,1.32+j8*9.16,10.55,6.5,8.36,.33,W)
 B(16.7*K+.16,1.5+j8*9.16,10.88,6.17,8.04,.27,F)
 for k8 in range(3):B(16.7*K+.39+1.91*k8,1.84+j8*9.16,11.15,1.62,7.35,.36+(k8%2)*.23,leaf)
B.done()
planter8=[(963,-132),(978,-136),(996,-143),(1026,-136),(1022,-128),(1009,-126),(975,-126)]
deck('天枢 · 草坡花园',planter8,10.55,.21,F)
B=Parts('天枢 · 水滴形种植岛和银边',980,-131)
for j8,(x8,y8,r8) in enumerate([(0,0,4),(6,-4,2.6),(12,-4,2.2),(18,-8,3.8),(23,-3,2.24),(30,-9,5.46),(39,-3,3.68),(47,-8,4.9),(55,-6,2.4),(63,-4,3.13),(68,0,2.5),(56,2,3.8)]):
 B.disk(x8,y8,10.76,r8,r8*.81,.22,W,32);B.disk(x8,y8,10.98,r8-.2,r8*.81-.19,.21,[ivy,leaf,ochre8][j8%3],32)
B.done()
for poly8 in [[(1024,-126),(1049,-132),(1027,-137)],[(950.6,-128),(957,-130),(952,-116)]]:
 deck('天枢 · 三角格栅',poly8,10.55,.18,slate)
 for j8 in range(15):
  a8,b8=[tuple(a+(b-a)*j8/15 for a,b in zip(v8,poly8[2])) for v8 in poly8[:2]]
  rod('三角格栅 · 平行肋',(*a8,10.73),(*b8,10.73),.14,.12,A)


ped7=[(950,-130),(950,-82),(1032.5,-77.5),(1052,-110),(1052,-132),(996.5,-147.5)]
for z7,h7,mat7 in [(10.55,.25,W),(11.48,.06,fin)]:
 for a9,b9 in zip(ped7,ped7[1:]+ped7[:1]):
  if a9==ped7[1]:
   for k9,l9 in [(950,951.6),(999.2,1032.5)]:rod('台地栏边', (k9,-82+(k9-950)*4.5/82.5,z7),(l9,-82+(l9-950)*4.5/82.5,z7),.16,h7,mat7)
  else:rod('台地栏边',(*a9,z7),(*b9,z7),.16,h7,mat7)
for aa,bb in zip(ped7,ped7[1:]+ped7[:1]):
 B,end=batch('天枢 · 护栏立杆',uv(*aa))
 count=ceil(dist(aa,bb)*K/1.7)
 for j in range(count):
  if aa==ped7[1] and 951.6<aa[0]+(bb[0]-aa[0])*j/count<999.2:continue
  B((bb[0]-aa[0])*j/count,(bb[1]-aa[1])*j/count,10.7,.039,.039,.8,fin)
 end()
# Secondary entrance patio
strip7('西馆连接段',[(494,-82),(488,-92),(484,-96),(479,-99)],3.42,.36,P)
strip7('运动场边路接线',[(571,-79),(578,-77.4),(580,-76.4)],3.3,.419,sand)
strip7('书院树阵联络',[(607,43),(616,41),(623,33),(630,32)],3.25,.305,P)
strip7('东侧林下联络',[(910,-80),(911,-95),(910,-113)],2.5,.331,P)
strip7('东庭联络',[(902,-39),(908,-45),(913,-57)],3.44,.346,P)
group('33  V09 · 学研楼折线幕墙与台基')
chalk9=surf('建筑 / 细砂白釉砖','E4E2D9',.63,.06,6)
dark9=surf('金属 / 钛灰竖片','737B80',.41,.52)
slab9=surf('建筑 / 洞石压顶','D2CAB6',.65,.06,4)
def ribbon9(points,z,h,dep,mat,name):
 for a,b0 in zip(points,points[1:]):rod(name,(*a,z),(*b0,z),dep,h,mat)
for x9,y9,w9,hh9 in [(544,-38,52,[5,6,4]),(640.5,-37.5,73,[3,6,5])]:
 # wrap the rectilinear podium with folded edges
 pts9=[(x9-1,y9+1),(x9+4,y9-2.38),(x9+w9*.53,y9-4.02),(x9+w9-3,y9-2.55),(x9+w9+.86,y9+1)]
 for z9 in [.48,4.69,9.12]:
  deck('分层挑台',pts9,z9-.31,.44,chalk9)
  ribbon9(pts9,z9-.52,.64,.35,W,'裙房折板')
  ribbon9(pts9,z9+.12,.06,.28,fin,'檐口滴水边')
 for a9,b9 in zip(pts9,pts9[1:]):
  B=Parts('台基 · 退进窗与种植带',*a9,atan2(b9[1]-a9[1],b9[0]-a9[0]))
  ll9=dist(a9,b9)*K
  for z9 in [.63,4.87]:
   B(0,.98,z9,ll9,.22,3.51,g28)
   for j9 in range(ceil(ll9/1.56)):
    u9=ll9*j9/ceil(ll9/1.56)
    B(u9,.77,z9,.094,.32,3.6,A)
   B(0,.75,z9+2.68,ll9,.29,.085,fin)
   for j9 in range(1,int(ll9/6)):
    B(6*j9,.15,z9,.47,.74,3.56,chalk9)
    if j9%3:
     B(6*j9-4,.14,z9,3.63,.52,.38,W);B(6*j9-3.94,.18,z9+.38,3.51,.46,.23,leaf)
  B.done()
 for j9,h9 in enumerate(hh9):
  tx9=x9+j9*(w9-10)*.5
  length9=(40 if x9==544 else 39)*(1 if j9<2 else .78)
  # side elevation: broad panels, inset ribbon glazing and equipment louvres
  for side9 in [1,3]:
   B=fac8('学研侧立面 · 釉面砖与通风窗',tx9,y9,10,length9,side9)
   span9=length9*K;g9=span9/9
   for k9 in range(h9):
    z9=9+4.25*k9
    B(0,-.81,z9,span9,.56,1.27,chalk9)
    B(0,-.81,z9+3.73,span9,.56,.52,chalk9)
    for r9 in range(9):
     q9=r9*g9
     B(q9,-.82,z9+1.26,.64,.48,2.49,chalk9)
     if r9 in [0,8,7]:
      B(q9+.61,-.65,z9+1.27,g9-.62,.36,2.47,mat8)
      for jj in range(14):B(q9+.62,-.78,z9+1.32+jj*.168,g9-.64,.19,.068,fin)
     else:
      B(q9+.61,-.62,z9+1.28,g9-.62,.19,2.46,[gr8,g28,glass[4]][(k9+r9)%3])
      for jj in range(1,6):B(q9+.63+(g9-.63)*jj/6,-.745,z9+1.26,.066,.16,2.48,fin)
      B(q9+.61,-.73,z9+2.97,g9-.63,.14,.06,A)
     B(q9,-.831,z9,.026,.03,4.25,mat8)
   B.done()
  B=Parts('屋顶 · 风管及机房格栅',tx9,y9)
  z9=9+h9*4.25+.2
  for k9 in range(6):
   t9=3+k9*3.31
   B(4.8,t9,z9,1.26,2.16,1.28,fin);B(4.95,t9+.09,z9+1.28,.96,1.92,.13,D)
   B.disk(5.42,t9+.77,z9+1.38,.37,.37,.78,A,14)
   B.disk(5.42,t9+.77,z9+2.16,.45,.45,.13,steel,14)
  B.done()
 # folded suspended screen with changes of depth and a deep opening below
 for j9 in [0,1]:
  x0=x9+(w9-10)*.5*j9;wid9=(w9-10)*.5+10
  line9=[(x0,y9-.66-j9*1.12),(x0+wid9*.68,y9-3.04-j9*.43),(x0+wid9,y9-1.91)]
  lo9=13.15 if j9==0 else 9.18
  hi9=21.78 if j9==0 else 17.59
  if not j9:line9[-1]=(x0+wid9-10,y9-2.74);line9[1]=(x0+wid9*.5,y9-3.04)
  for a9,b9 in zip(line9,line9[1:]):
   B=Parts('临水折面 · 铝翼与深窗',*a9,atan2(b9[1]-a9[1],b9[0]-a9[0]))
   ll9=dist(a9,b9)*K
   B(0,.39,lo9,ll9,.2,hi9-lo9,glass[4])
   for k9 in range(ceil(ll9/.61)):
    B(k9*ll9/ceil(ll9/.61),-.17,lo9,.105,.65,hi9-lo9,lvr8)
   for z9 in [lo9,hi9-.27]:
    B(0,-.2,z9,ll9,6.7,.29,W)
   B(0,.15,lo9+4.12,ll9,.4,.18,fin)
   B.done()
 # repeated upper recessed horizontal bays
 for j9,h9 in enumerate(hh9):
  B=Parts('学研 · 遮阳通风带',x9+j9*(w9-10)*.5,y9)
  for k9 in range(3 if j9==0 else 2,h9):
   z9=9+k9*4.25
   B(0,-.87,z9,10*K,.94,.91,chalk9)
   B(0,-.74,z9+.91,10*K,.63,3.32,g28)
   for m9 in range(20):B(m9*K*.5,-.84,z9+.9,.083,.16,3.33,A)
   for m9 in range(6):B(0,-1.04,z9+3.26+m9*.15,10*K,.42,.085,fin)
  if B.v:B.done()
# east corner building number
t9=lettering6('楼号 · 天权1-C','天权1-C',713.98,-35,10.05,4.1,steel,cn=True);t9.rotation_euler.z+=pi/2
group('40  V10 · 图书馆')
# local x across the east elevation, local y toward the track
milk10=surf('图书馆 / 乳白透光板','DFE5E7',.34,.17,3)
pearl10=surf('图书馆 / 雾银板','CED7DB',.39,.28,2)
glazing10=surf('玻璃 / 图书馆深窗','254050',.15,.34,glass=True)
sod10=surf('植被 / 屋顶缓坡','899953',.97,0,.91)
def library10():
 B=Parts('图书馆 · 草坡台基与挑空玻璃门厅',622,-96,pi/2)
 def slab(poly,z,h,m):
  n=len(poly)
  B.poly([(x,y,z+t) for t in [0,h] for x,y in poly],[tuple(reversed(range(n))),tuple(range(n,2*n))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],m)
 def quad(a,b,c,d,m):B.poly([a,b,c,d],[(0,1,2,3)],m)
 def glazing(x,y,z,w,h,n):
  B(x,y,z,w,.22,h,glazing10)
  for k in range(n+1):B(x+w*k/n-.044,y-.09,z,.088,.18,h,fin)
  for k in [1,2]:B(x,y-.064,z+h*k/3,w,.09,.061,A)
 slab([(-24,-14),(-17,-21),(16,-21),(23,-13),(23,12),(16,21),(-18,21),(-24,14)],.28,5.68,con)
 glazing(-16.8,-21.13,.35,33.6,5.23,23)
 slab([(-18,-10),(-11,-16),(14,-16),(18,-8),(18,12),(12,16),(-17,16)],5.85,5.23,glazing10)
 glazing(-10.96,-16.12,6,24.91,4.86,17)
 B(-16,-16.42,6.01,9.84,1.7,4.84,W)
 B(-5.6,-16.48,10.27,19.72,1.42,.64,slate)
 # green roof over low wing, two broad sloping planes
 for x0,x1,z0,z1 in [(-24,-10,4.82,6.18),(-10,7,6.18,6.42),(7,20,6.42,4.6)]:
  y0=-29.5 if x0==-24 else -31.5
  y1=-29.5 if x1==20 else -31.5
  quad((x0,y0,z0),(x1,y1,z1),(x1,-12,6.23),(x0,-12,6.23),sod10)
  quad((x0,y0,z0-.65),(x1,y1,z1-.65),(x1,y1,z1),(x0,y0,z0),W)
  quad((x0,y0,z0-.65),(x0,-12,5.53),(x1,-12,5.53),(x1,y1,z1-.65),con)
  for xx,yy,zz in [(x0,y0,z0),(x1,y1,z1)]:
   quad((xx,yy,zz),(xx,-12,6.23),(xx,-12,5.53),(xx,yy,zz-.65),W)
 # taper the structural fascia over the glazed base
 for x0,x1,z0,z1 in [(-24,-12,4.82,5.99),(-12,-10,5.99,6.18),(-10,7,6.18,6.42),(7,9.8,6.42,6.03),(9.8,20,6.03,4.6)]:
  quad((x0,-29.34,4.05 if x1<=-12 or x0>=9.8 else 4.98),(x1,-29.34,4.05 if x1<=-12 or x0>=9.8 else 4.98),(x1,-29.34,z1-.23),(x0,-29.34,z0-.23),W)
 glazing(-12,-29.1,.34,21.8,4.91,15)
 for xx,xe,zz in [(-24,-12,4.85),(9.8,20,4.28)]:
  B(xx,-29.28,.32,xe-xx,9,zz-.32,W)
 B(-12,-29.31,4.95,21.8,7.9,.48,W)
 B(-3.4,-30.6,3.65,6.8,1.74,.23,A)
 for j in [-2.83,0,2.83]:B(j,-29.31,.32,.12,.18,3.33,A)
 # paired steps flank the terrace
 for sign in [-1,1]:
  x=20 if sign>0 else -30
  for j in range(36):
   y=-31.7+j*.388
   B(x,y,.31,6,.389,.16*(j+1),P)
   B(x,y,.453+.16*j,6,.054,.024,W)
   if sign>0 and j%3==0:B(x+.22,y,.47+.16*j,3.96,.388,.15,F)
  B(x,-17.74,5.79,6,6.21,.28,P)
  for off in [0,5.8]:
   for j in range(37):B(x+off,-31.7+j*.388,.33+j*.16,.061,.067,1.16,fin)
   quad((x+off,-31.7,1.48),(x+off,-17.73,7.24),(x+off,-17.73,7.32),(x+off,-31.7,1.56),steel)
 B.done()
 B=Parts('图书馆 · 银白折面、错层转角玻璃与板缝',622,-96,pi/2)
 # corner window, chamfer, long east face and lake return
 plan=[(-22,-8),(-12.2,-20.7),(-.65,-20.7),(8.4,-17.4),(21.5,-17.4),(22,10),(12,19),(-14,19),(-22,12)]
 def ring(z,scale):return [(x*scale,y*scale,z) for x,y in plan]
 r0=ring(10.65,.93);r1=ring(14.45,1);r2=ring(22.28,1);r3=ring(24.48,1);r4=ring(37.68,1)
 r2[1]=(-12.2,-20.7,24.48);r2[2]=(-.65,-20.7,24.48)
 r1[1]=(-12.36,-21.93,14.45);r1[2]=(-.68,-21.93,14.45)
 r0[1]=(-12.36,-21.93,10.65);r0[2]=(-.68,-21.93,10.65)
 r0[4]=(21.5,-17.4,10.65)
 def blend(a,b,t):return tuple(q+(p-q)*t for q,p in zip(a,b))
 def panel(a,b,c,d,mat,num):
  dx,dy=b[0]-a[0],b[1]-a[1];ll=hypot(dx,dy)
  def push(p):return (p[0]+.024*dy/ll,p[1]-.024*dx/ll,p[2])
  for j in range(num):
   q=blend(a,b,j/num);r=blend(a,b,(j+1)/num)
   u=blend(d,c,j/num);v=blend(d,c,(j+1)/num)
   quad(q,r,v,u,mat)
   w=(.11 if mat==glazing10 else .034)/ll
   quad(push(q),push(blend(a,b,j/num+w)),push(blend(d,c,j/num+w)),push(u),fin if mat!=glazing10 else A)
  quad(push(a),push(b),push(blend(b,c,.015)),push(blend(a,d,.015)),W)
 for i in range(len(plan)):
  j=(i+1)%len(plan);count=ceil(dist(plan[i],plan[j])/1.31)
  panel(r0[i],r0[j],r1[j],r1[i],milk10,count)
  panel(r1[i],r1[j],r2[j],r2[i],pearl10 if i in [1,2,3] else milk10,count)
  for k in range(2):
   a,d=r2[i],r4[i];b,c=r2[j],r4[j]
   panel(blend(a,d,k*.5),blend(b,c,k*.5),blend(b,c,k*.5+.5),blend(a,d,k*.5+.5),glazing10 if i==1 else (W if i in (0,7,8) else milk10),count)
  B.poly([r0[j],r0[i],(0,0,10.65)],[(0,1,2)],slate)
  B.poly([r4[i],r4[j],(0,0,37.68)],[(0,1,2)],roof)
  quad(r4[i],r4[j],(*plan[j],38.27),(*plan[i],38.27),A)
  quad((*plan[i],38.27),(*plan[j],38.27),(plan[j][0]*.976,plan[j][1]*.976,38.27),(plan[i][0]*.976,plan[i][1]*.976,38.27),W)
 for z in [24.45,30.96,37.44]:B(-12.25,-20.97,z,11.65,.33,.18,A)
 for x in [-12.25,-.73]:B(x,-20.94,24.46,.12,.39,13.18,W)
 for x in [-11.07,-9.92,-8.77,-7.62,-6.47,-5.32,-4.17,-3.02,-1.87]:B(x,-20.88,24.47,.065,.23,13.15,fin)
 B(-7,-9,37.68,14,19,.36,steel)
 for j in range(10):
  for i in range(7):B(-6.9+1.98*i,-8.89+1.88*j,38.04,1.86,1.77,.09,g28)
 B.done()
library10()
strip7('图书馆 · 入口铺地',[(637,-96),(645,-96),(651,-98)],10.88,.34,P)



# north face of Tianji
B=Parts('天玑 · 错层露台与玻璃栏板',738,-143.5,pi)
for k9 in range(3):
 z9=4.47+4.03*k9
 B(0,-4.38,z9,29,5.6,.37,W)
 B(0,-4.36,z9+.37,29,.072,1.18,gr8)
 B(0,-4.42,z9+1.55,29,.14,.07,A)
 for j9 in range(20):B(1.5*j9,-4.42,z9+.37,.048,.083,1.2,W)
 B((0 if k9%2 else 26),-4.36,z9-3.64,3,4.51,3.66,chalk9)
B.done()
B=Parts('天权 · 临湖花池与室外梯',691,-42.13)
for j9 in range(2):
 x9=6.84*j9;z9=.32+j9*4.46
 for k9 in range(26):
  B(x9+k9*.27,-2.68,z9+.17154*k9,.274,3.1,.172,slab9)
  B(x9+k9*.27,-2.72,z9+.17154*k9+.16,.046,3.15,.015,W)
 for t9 in [-2.76,.28]:
  B(x9,t9,z9-.25,7.02,.15,.54,chalk9,4.46)
  B(x9,t9,z9+1.09,7.02,.085,.089,steel,4.46)
  for a9 in range(10):B(x9+a9*.702,t9,z9+.446*a9,.05,.05,1.16,fin)
B(13.86,-2.79,8.95,4.68,6.57,.31,W)
B(13.86,-2.79,9.26,4.68,.17,1.04,gr8)
B.done()
for x9,y9 in [(559.5,2),(580.5,2),(661.25,1.5),(692.75,1.5)]:
 B=Parts('平台 · 花池长凳',x9,y9)
 for j9 in range(4):
  for k9 in [-1,1]:
   t9=k9*4.64;v9=-12-10*j9
   B(t9-1,v9,9.31,2,4.48,.69,slab9)
   B(t9-.84,v9+.12,10,1.68,4.22,.32,leaf)
   B(t9-1.36,v9-.08,9.95,2.72,.48,.1,teak)
 B.done()

def walk(points,spacing,margin=0):
 for p0,p1 in zip(points,points[1:]):
  x,y=xy(*p0);xx,yy=xy(*p1);length=hypot(xx-x,yy-y)
  dx=(xx-x)/length;dy=(yy-y)/length
  k=int(length/spacing)
  for j in range(k):
   t=(j+.5)*length/k
   yield x+dx*t-dy*margin,y+dy*t+dx*margin,dx,dy,j
group('35  V09 · 滨水慢行与广场')
blue9=surf('场地 / 湖蓝慢行道','427BA1',.86,0,7)
ochre9=surf('场地 / 黄线','E7BA50',.72)
lane9=[(656,-91),(659,-86),(666,-87),(689,-89),(710,-97.5),(741,-99),(764,-98),(779,-105),(789,-109),(797,-120),(809,-120)]
for name9,width9,h9,m9,off9 in [('湖路',7.35,.355,R,0),('跑道',2.2,.368,blue9,2.48),('黄线',.135,.38,ochre9,1.38),('路缘',.28,.48,con,3.73),('内侧边线',.11,.39,W,-3.24),('外侧边线',.1,.39,W,3.39)]:
 strip7(name9,lane9,width9,h9,m9,off9,3)
for a9,b9,dx9,dy9,j9 in walk(uvp(soften7(lane9,3)),6,0):
 u9=(a9-b9)/2.68+680;v9=(a9+b9)/2.68-40
 B=Parts('慢行指引',u9,v9,atan2(dy9,dx9)+pi/4)
 B(-1,-1,.36,2,.095,.012,W)
 if j9%4==1:
  B(-.8,2.43,.37,1.38,.09,.012,W)
  for k9 in range(6):B(.59-.07*k9,2.43-.048*k9,.371,.08,.09+.096*k9,.015,W)
 B.done()
espl9=[(636,-102),(652,-98),(666,-96),(686,-97),(708,-104),(738,-106),(756,-106),(776,-115)]
strip7('艺文广场',espl9,10.4,.32,slab9)
for off9 in [-5,-3.8,0,3.8,5]:strip7('嵌石分缝',espl9,.075,.332,con,off9)
for a9,b9,dx9,dy9,j9 in walk(uvp(soften7(espl9)),2.4):
 B=Parts('横缝',(a9-b9)/2.68+680,(a9+b9)/2.68-40,atan2(dy9,dx9)+pi/4)
 B(0,-5,.322,.034,10,.008,con)
 if j9%9==3:
  B(-1,4.11,.32,2,.52,.34,con)
  for m9 in range(5):B(-1.05,4.08+m9*.117,.66,2.1,.102,.062,teak)
 B.done()
for ps9 in [[(732,-106),(732,-126),(727,-136),(727,-143)],[(756,-106),(763,-119),(772,-150)],[(680,-96),(673,-118),(672,-130)],[(740,-106),(741,-97),(741,-85)],[(765,-106),(766,-81)]]:
 strip7('园路衔接',ps9,4.9,.328,P)
for x9,y9 in [(741,-99),(766,-99),(674,-88)]:
 B=Parts('过街白纹',x9,y9)
 for j9 in range(9):B(-1.91,-3.44+j9*.79,.394,3.82,.39,.014,W)
 B.done()
group('36  V09 · 乔木缓丘')
hills9=[(697,-52,9,4,1.1),(731,-55,13,3.7,1.25),(724,-89,9,3,.87),(766,-87,5,2,.54),(741,-12,13,8,2.45),(763,-21,11,6,1.68),(819,-19,12,7,2.68),(712,-129,12,4,.68),(500,64,22,9,4.13),(663,69,24,8,4.85)]
for u9,v9,r9,d9,h9 in hills9:
 vs9=[(*xy(*uv(u9,v9)),h9)];fs9=[]
 for j9 in range(1,14):
  t9=j9/13
  for k9 in range(48):
   a9=k9*pi/24;l9=t9*(1+.071*sin(3*a9)+.052*cos(5*a9))
   vs9.append((*xy(*uv(u9+r9*l9*cos(a9),v9+d9*l9*sin(a9))),h9*(1-t9*t9)**2-.06))
   i9=1+48*(j9-1)+k9;m9=1+48*(j9-1)+(k9+1)%48
   fs9.append((0,i9,m9) if j9==1 else (i9-48,i9,m9,m9-48))
 o9=mesh('林下缓丘',vs9,fs9,[G],[0]*len(fs9))
 for f9 in o9.data.polygons:f9.use_smooth=True


group('37  V09 · 林缘砾石沟与步径')
shale9=surf('林下 / 砂砾','A09480',.96,0,7)
paver9=surf('林下 / 青砖','717A77',.92,0,8)
creek9=[(615,-7),(617,0),(621,5),(626,14),(633,19),(638,27),(640,34),(638,43),(641,55),(637,64),(632,70),(635,81)]
strip7('砾石沟床',creek9,5.85,.151,shale9,0,3)
strip7('暗色沟底',creek9,1.63,.16,paver9,0,3)
strip7('林缘石径',[(619,14),(628,22),(635,26),(635,42),(637,50),(633,62),(627,72),(629,81)],2.7,.279,paver9,0,3)
strip7('沿山步径',[(634,78),(646,76),(660,73),(680,69),(692,68),(712,65),(722,55),(723,37),(713,24)],2.4,.247,paver9,0,3)
for x9,y9 in [(640,33),(640,52),(634,73)]:
 B=Parts('砾石沟 · 木便桥',x9,y9)
 B(-9,-1.53,.38,18,3.06,.21,steel)
 for j9 in range(76):B(-9+j9*18/76,-1.61,.59,.226,3.22,.062,teak)
 for j9 in [-1.55,1.48]:
  B(-9,j9,1.54,18,.08,.085,teak)
  for i9 in range(13):B(-9+1.48*i9,j9,.59,.055,.055,.97,steel)
 for j9 in [0,1]:B(-12 if j9==0 else 9,-1.52,.16 if not j9 else .51,3,3.04,.14,teak,.35 if not j9 else -.35)
 B.done()
for x9 in [659,699.5]:
 v9=33 if x9==659 else 36.5
 B=Parts('书院 · 集散广场条石与树池',x9,v9)
 B(-19,-14,.05,38,14,.22,P)
 for j9 in range(9):
  for l9 in [-1,1]:
   B(4 if l9==1 else -18,-13.71+1.5*j9,.27,14,.15,.03,paver9)
 for j9 in [-15,13]:
  B(j9,-12,.25,2,9,.38,slab9);B(j9+.14,-11.86,.63,1.72,8.72,.28,leaf)
 B.done()
# stepped green borders around plant and access strips
for u9,v9,w9,d9,hh9 in [(640.5,-37.5,73,39,[3,6,5]),(544,-38,52,40,[5,6,4])]:
 for i9,f9 in enumerate(hh9):
  B=Parts('学研屋面 · 周边种植及检修带',u9+(w9-10)*.5*i9,v9)
  z9=9+4.25*f9+.46
  ll9=d9*K*(.78 if i9==2 else 1)
  for j9 in [2.9,14.31]:
   B(j9,3,z9,1.46,ll9-6,.13,F)
   for t9 in range(int((ll9-6)/3)):B(j9,3+t9*3,z9+.13,1.46,2.82,.17,leaf if t9%3 else ivy)
  B(3,ll9-4,z9,12,1.32,.23,F)
  B.done()

# scatter across the visible surface; reject road, water, building, bridge and field hits
from mathutils.bvhtree import BVHTree
import bmesh
random.seed(1705)
b.context.view_layer.update()
def surface_index():
 verts=[];faces=[];tags=[]
 for o in list(s.objects):
  if o.type!='MESH':continue
  offset=len(verts);mw=o.matrix_world
  verts.extend(mw@v.co for v in o.data.vertices)
  for f in o.data.polygons:
   if f.normal.z<.05:continue
   faces.append(tuple(offset+k for k in f.vertices))
   tags.append(o.name.split('.')[0])
 return BVHTree.FromPolygons(verts,faces),tags
surface,tags=surface_index()
def hit(x,y):
 p0,_,i,_=surface.ray_cast((x,y,160),(0,0,-1))
 return (tags[i],p0.z) if p0 else ('',0)
def good(x,y,r,ok):
 return all(hit(x+r*xx,y+r*yy)[0] in ok for xx,yy in [(0,0),(1,0),(-1,0),(0,1),(0,-1)])
grass={'校园基座'}
forest={'后山 · 示意'}
from collections import defaultdict
clusters=defaultdict(list); taken=defaultdict(list)
def accept(x,y,r):
 ix,iy=floor(x/14),floor(y/14)
 for ai in range(ix-1,ix+2):
  for aj in range(iy-1,iy+2):
   for xx,yy,rr in taken[ai,aj]:
    if (x-xx)**2+(y-yy)**2<(r+rr)**2:return False
 taken[ix,iy].append((x,y,r));return True
def addplant(kind,x,y,z,size):
 clusters[kind].append(((x,y,z),size))
def walk(points,spacing,margin=0):
 for p0,p1 in zip(points,points[1:]):
  x,y=xy(*p0);xx,yy=xy(*p1);length=hypot(xx-x,yy-y)
  dx=(xx-x)/length;dy=(yy-y)/length
  k=int(length/spacing)
  for j in range(k):
   t=(j+.5)*length/k
   yield x+dx*t-dy*margin,y+dy*t+dx*margin,dx,dy,j
lamps=[];benches=[]
def arcwalk7(points,gap,margin=0):
 carry=gap*.5;j=0
 for a7,b7 in zip(points,points[1:]):
  x,y=xy(*uv(*a7));xx,yy=xy(*uv(*b7));ll=hypot(xx-x,yy-y)
  if ll<1e-6:continue
  dx=(xx-x)/ll;dy=(yy-y)/ll
  while carry<ll:
   yield x+dx*carry-dy*margin,y+dy*carry+dx*margin,dx,dy,j
   j+=1;carry+=gap
  carry-=ll
for off7 in [-3.52,3.52]:
 for x,y,dx,dy,j in arcwalk7(soften7(walk7),9.5,off7):
  if j%4==1 and good(x,y,1.17,grass) and accept(x,y,1.58):benches.append((x,y,atan2(dy,dx)))
  elif good(x,y,1.14,grass) and accept(x,y,2.93):addplant('滨湖乔木',x,y,0,random.uniform(.52,.87))
  if j%3==0 and good(x,y,.43,grass):lamps.append((x,y,atan2(dy,dx)))
for x,y,dx,dy,j in arcwalk7(shore7+[shore7[0]],.95,.47):
 for jj in range(2):
  xx=x+random.uniform(-.78,.78);yy=y+random.uniform(-.78,.78)
  hit7,h7=hit(xx,yy)
  if hit7 in ['沿岸浅水','中央湖'] and sin(j*.086)+cos(j*.021)>.12:
   addplant('水生草',xx,yy,.09,random.uniform(.81,1.65))
  elif hit7=='校园基座' and sin(j*.061)>.24:addplant('灌丛',xx,yy,0,random.uniform(.48,1.03))
for ax,bx,ay,by,count in [(859,906,-111,-61,780),(593,650,-124,-78,410),(518,600,-47,-35,285),(642,715,-46,-37,350),(635,675,-124,-92,270),(505,513,-37,-10,98),(445,458,-96,-54,168),(738,789,-123,-60,225),(610,636,-26,0,130)]:
 for j in range(count):
  u7=random.uniform(ax,bx);v7=random.uniform(ay,by)
  xx,yy=xy(*uv(u7,v7));tag7,h7=hit(xx,yy)
  if tag7 in ['广场绿岛','校园基座']:
   if good(xx,yy,1.8,{tag7}) and accept(xx,yy,3.16):addplant('滨湖乔木',xx,yy,h7,random.uniform(.6,1.27))
   elif good(xx,yy,1.01,{tag7}) and random.random()<.33:addplant('灌丛',xx,yy,h7,random.uniform(.65,1.3))
for x,y,dx,dy,j in arcwalk7(soften7(grove7,3,True),3.3,3.5):
 if good(x,y,1,grass):addplant('灌丛',x,y,0,1.36)

for n,points,width in routes:
 for sign in (-1,1):
  for x,y,dx,dy,j in walk(points,11,width*.5*sign+5.9*sign):
   if good(x,y,3.25,grass) and accept(x,y,4.45):
    addplant('行道树',x,y,0,random.uniform(.77,1.08))
 for x,y,dx,dy,j in walk(points,30,width*.5+1.48):
  if good(x,y,.34,grass|{'连续人行道'}) and accept(x,y,.65):lamps.append((x,y,atan2(dy,dx)))
for sign in [-1,1]:
 for x,y,dx,dy,j in walk(lake+[lake[0]],7,sign*6):
  if hit(x,y)[0]!='校园基座':continue
  if j%3==0 and random.random()<.44 and good(x,y,1.5,grass) and accept(x,y,2):
   benches.append((x,y,atan2(dy,dx)))
  elif good(x,y,2.6,grass) and accept(x,y,3.1):addplant('滨湖乔木',x,y,0,random.uniform(.68,.98))
for x,y,dx,dy,j in walk(lake+[lake[0]],1.5,0):
 for sign in [-1,1]:
  xx=x-dy*sign*2.66;yy=y+dx*sign*2.66
  name,z=hit(xx,yy)
  if name=='中央湖' and random.random()<.65:
   addplant('驳岸石',xx,yy,z-.24,random.uniform(.46,1.13))
   if random.random()<.56:addplant('水生草',xx-dy*sign*.55,yy+dx*sign*.55,.1,random.uniform(.62,1.22))
  elif name=='校园基座' and random.random()<.47:
   addplant('灌丛',xx,yy,z,.64)
for i in range(8000):
 x,y=xy(random.uniform(291,991),random.uniform(145,656))
 if hit(x,y)[0]!='校园基座' or not good(x,y,5.3,grass):continue
 if sin(x*.055)+cos(y*.049)+sin((x+y)*.033)<-.6:continue
 # keep entrance and indoor circulation clear
 if accept(x,y,random.uniform(4.8,7.2)):
  addplant('疏林',x,y,0,random.uniform(.74,1.38))
  for j in range(random.randrange(5)):
   xx=x+random.uniform(-5,5);yy=y+random.uniform(-5,5)
   if good(xx,yy,1.2,grass):addplant('灌丛',xx,yy,0,random.uniform(.65,1.67))
for i in range(14600):
 uu=random.uniform(288,976);vv=front(2*uu)*.5+random.uniform(-76,103)
 x,y=xy(*uv(uu,vv));name,z=hit(x,y)
 if name not in forest or not good(x,y,3,forest) or not accept(x,y,2.91):continue
 addplant('山林',x,y,z-.6,random.uniform(.78,1.66))
for x,y in [(524,232),(560,217),(575,246),(704,319),(754,293),(747,337)]:
 for u0 in [-13,-8]:
  xx,yy=xy(*pt((x,y),u0,12))
  if hit(xx,yy)[0]=='庭院':addplant('滨湖乔木',xx,yy,.58,.54)
for i in range(360):
 xx,yy=xy(*uv(random.uniform(815,853),random.uniform(-142,-72)))
 name,z=hit(xx,yy)
 if name in ('屋顶花园','滨湖绿顶','东侧绿顶','南侧绿坡') and random.random()<.49:addplant('灌丛',xx,yy,z-.1,random.uniform(.46,.89))
def open9(p):
 x,y,z=p[0];u=(x-y)/2.68+680;v=(x+y)/2.68-40
 return not (678<u<728 and -136<v<-104)
for key9 in clusters:clusters[key9]=list(filter(open9,clusters[key9]))
random.seed(189)
for u9,v9,r9,d9,h9 in hills9+[(548,62,93,11,4),(695,62,65,14,4)]:
 for k9 in range(int(r9*d9*.61)):
  x9,y9=xy(*uv(u9+random.uniform(-r9,r9),v9+random.uniform(-d9,d9)))
  tag9,z9=hit(x9,y9)
  if tag9 not in ['林下缓丘','校园基座','后山 · 示意'] or not good(x9,y9,2.55,grass|forest|{'林下缓丘'}):continue
  sc9=random.uniform(.63,1.33)
  if not accept(x9,y9,sc9*2.33):continue
  addplant('山林' if v9>40 else '滨湖乔木',x9,y9,z9-.14,sc9)
  for l9 in range(4):
   a9=x9+random.uniform(-3,3);b9=y9+random.uniform(-3,3)
   if good(a9,b9,1.03,grass|forest|{'林下缓丘'}):addplant('灌丛',a9,b9,hit(a9,b9)[1]-.07,random.uniform(.61,1.48))
for off9 in [-6,6]:
 for x9,y9,*_ in walk(uvp(soften7(lane9)),9,off9):
  if good(x9,y9,1.3,grass) and accept(x9,y9,2.2):addplant('行道树',x9,y9,.01,random.uniform(.82,1.14))

for a9,b9,dx9,dy9,j9 in walk(uvp(soften7(creek9,2)),.49):
 for k9 in range(8):
  rr9=random.uniform(-3.02,3.02);x9=a9-dy9*rr9;y9=b9+dx9*rr9
  v9=(x9+y9)/2.68-40
  if 4.4<v9<13 or any(abs(v9-vv9)<1.04 for vv9 in (33,52,73)):continue
  tag9,z9=hit(x9,y9)
  if tag9 in ['砾石沟床','暗色沟底','校园基座'] or 14<v9<21:
   addplant('驳岸石',x9,y9,.14,random.uniform(.18,.69))
   if k9==1 and abs(rr9)>1.8:addplant('水生草',x9,y9,.1,.68)
 for sign9 in [-1,1]:
  x9=a9-dy9*4.1*sign9;y9=b9+dx9*4.1*sign9
  if good(x9,y9,1,grass):
   if j9%9==2 and accept(x9,y9,2.2):addplant('滨湖乔木',x9,y9,.01,.78)
   elif j9%3==0:addplant('灌丛',x9,y9,.04,random.uniform(.8,1.3))

for u10,v10 in [(661,-71),(683,-71),(700,-74.2),(707,-79),(719,-81),(735,-82.6),(746,-84),(685,-54),(701,-58.8),(714,-61),(748,-63)]:
 for k10 in range(3):
  x10,y10=xy(*uv(u10+1.57*k10,v10+.34*sin(k10)))
  if good(x10,y10,1,grass):
   addplant('灌丛',x10,y10,.03,1.11)
   if k10==1 and accept(x10,y10,1.92):addplant('滨湖乔木',x10,y10,.01,.64)
# Locally placed shade trees for the campus court, entrance and east lawn
for i8 in range(4):
 for j8 in range(3):
  a8,b8=xy(*uv(880.9+(28.53+12*i8)/K,-38.4+(34+22*j8)/K))
  addplant('行道树',a8,b8,.92,.58+.08*((i8+j8)%3))
for u8,v8,sc8 in [(781,-181,.95),(785,-180,1.23),(797,-175,.72),(800,-180,1.02),(799,-188,1.06),(773,-185,1.02),(860,-12,.9),(858,-8,.73),(861,-4,1.12),(869,-6,.82),(855,2,.73)]:
 a8,b8=xy(*uv(u8,v8))
 if hit(a8,b8)[1]<.6:addplant('滨湖乔木',a8,b8,.24,sc8)
for j8 in range(1200):
 u8=random.uniform(855,998);v8=random.uniform(-74,38)
 a8,b8=xy(*uv(u8,v8))
 if not good(a8,b8,2.9,grass) or not accept(a8,b8,3.67):continue
 addplant('行道树',a8,b8,.03,random.uniform(.65,1.22))
 for i8 in range(3):
  a9=a8+random.uniform(-3.2,3.2);b9=b8+random.uniform(-3.2,3.2)
  if good(a9,b9,1.13,grass):addplant('灌丛',a9,b9,.04,random.uniform(.78,1.4))
# Soft wooded ridge behind the east end, kept in a separate collection
group('30  校外 · 远山示意')
V8=[];F8=[];ID8=[]
mats8=[surf('植被 / 山色 %02d'%j,cl,.98,0,.35) for j,cl in enumerate(['385941','395D45','3A6048','3C6249','40644B'])]
bound8=[(x*.5+y,x*.5-y) for x,y in edge[13:20]]
for j8 in range(246):
 u8=778+j8*1.4
 start8=next(v+(u8-x)*(w-v)/(y-x) for (x,v),(y,w) in zip(bound8,bound8[1:]) if x<=u8<=y)-1.65
 for k8 in range(99):
  t8=k8/98;v8=start8+(278.-start8)*t8
  mix8=sin(pi*(t8**.82))**1.21*min(1,j8/67,(245-j8)/23)
  z8=mix8*(73+26*sin(u8*.033+2*t8)+14*sin(u8*.081+7*t8)+5*sin(v8*.27+u8*.19)+random.uniform(-3,3))-3
  z8=max(-.55,z8);V8.append((*xy(*uv(u8,v8)),z8))
  if j8 and k8:
   i8=len(V8)-1;F8.append((i8-100,i8-1,i8,i8-99))
   ID8.append(min(4,max(0,int(2+random.uniform(-1.8,1.8)+sin(u8*.3)*.82))))
  if k8>1 and k8%2==0 and j8%2==0 and z8>1 and random.random()<.46:
   a8,b8=xy(*uv(u8,v8));addplant('山林',a8,b8,z8-.68,random.uniform(.88,1.68))
hill8=mesh('校外 · 山脊',V8,F8,mats8,ID8)
for f8 in hill8.data.polygons:f8.use_smooth=True


def preserve9(item):
 (x,y,z),size=item
 u=(x-y)/2.68+680;v=(x+y)/2.68-40
 if 840<u<967 and abs(v+44)<4.8:return False
 if 705<u<847 and abs(v-18+(u-708)*62/138)<5.5:return False
 if 873<u<941 and -45<v<-35:return False
 if abs(u-962)<4.3 and -86<v<-42:return False
 if 633<u<693 and -113<v<-81:return False
 if 645<u<767 and -86<v<-57 and size>.78:return False
 if 866<u<879 and -45<v<-35:return False
 if 430<u<451 and 4<v<18:return False
 if 681<u<730 and -49<v<-41:return size<1.
 return True
for kind9 in ['行道树','疏林','滨湖乔木','山林']:clusters[kind9]=list(filter(preserve9,clusters[kind9]))
# geometry node instances: a small hidden source collection per vegetation type
wood=surf('树皮','594738',.88);granite=surf('湖岸 / 砾石','867D70',.83)
foliage=[surf('植被 / %02d'%i,col,.81) for i,col in enumerate(['234F36','36663B','648739','789B47','476F37','527F54','3E7747','749C53','355E48','88A854','9B653C','AF8053','477B60','A6B751'])]
bm=bmesh.new()
bmesh.ops.create_icosphere(bm,subdivisions=1,radius=1)
bm.verts.index_update();ico=[a0.co.copy() for a0 in bm.verts];tris=[tuple(a0.index for a0 in ff.verts) for ff in bm.faces];bm.free()
def prototype(kind,idx,library):
 V=[];fs=[];ids=[]
 def ball(center,scale,mat):
  k=len(V)
  for vv in ico:
   rr=random.uniform(.79,1.21)
   V.append(tuple(x+y*z*rr for x,y,z in zip(center,scale,vv)))
  fs.extend(tuple(k+i for i in tri) for tri in tris);ids.extend([mat]*len(tris))
 def trunk(a0,b0,r,r1):
  k=len(V)
  for q0,rad in [(a0,r),(b0,r1)]:
   V.extend((q0[0]+rad*cos(t*pi/3),q0[1]+rad*sin(t*pi/3),q0[2]) for t in range(6))
  for t in range(6):fs.append((k+t,k+(t+1)%6,k+6+(t+1)%6,k+t+6));ids.append(0)
 palette=random.choice([[2,3,5],[1,2,7],[3,4,10],[6,7,8],[5,7,9],[1,9,13]])
 if kind=='山林':palette=random.choice([[1,2,5],[2,7,9],[5,6,8],[1,9,13]])
 if kind=='灌丛':palette=random.choice([[3,4,8],[3,10,14],[1,5,6],[11,12,4]])
 if kind=='水生草':
  for j in range(20):
   a0=random.random()*tau;r=random.uniform(.06,.61);x,y=cos(a0)*r,sin(a0)*r;k=len(V)
   V.extend([(x-.05,y,0),(x+.035,y+.045,0),(x*1.7,y*1.7,random.uniform(.6,1.45))]);fs.append((k,k+1,k+2));ids.append(random.choice([3,4,14]))
 elif kind=='驳岸石':ball((0,0,.1),(.92,.69,.51),15)
 elif kind=='灌丛':
  for j in range(4):ball((cos(j*1.57)*.55,sin(j*1.57)*.53,.49),(.8,.72,.67),random.choice(palette))
 else:
  tall=kind=='山林';h=random.uniform(7.8,10.6);R0=random.uniform(2.6,3.75)
  trunk((0,0,-.4),(.15,0,h*.76),.23,.11)
  for j in range(7 if tall else 16):
   ang=j*2.4;rr=R0*(.68 if j<8 else .37);xc,yc=rr*cos(ang),rr*sin(ang);zc=h*(.56+.018*j)+.49*sin(ang*1.6)
   if not tall and j<5:trunk((0,0,h*.31),(xc,yc,zc),.095,.042)
   ball((xc,yc,zc),(R0*.51,R0*.47,1.29),random.choice(palette))
   if not tall:
    for k8 in range(3):
     a8=ang+(k8-1)*1.56
     ball((xc+1.26*cos(a8),yc+1.26*sin(a8),zc+random.uniform(-.9,.97)),(.73,.76,.71),random.choice(palette))
  ball((0,0,h*.93),(R0*.63,R0*.59,h*.139),palette[1])
 d=b.data.meshes.new(kind+str(idx));d.from_pydata(V,[],fs);d.update()
 for m in [wood]+foliage+[granite]:d.materials.append(m)
 d.polygons.foreach_set('material_index',ids)
 for f in d.polygons:f.use_smooth=kind not in ('驳岸石','水生草')
 ob=b.data.objects.new(d.name,d);library.objects.link(ob)
def scatter(kind,points):
 lib=b.data.collections.new('树种 · '+kind)
 for i in range(7 if kind not in ['水生草','驳岸石'] else 3):prototype(kind,i,lib)
 d=b.data.meshes.new(kind);d.from_pydata([p for p,r in points],[],[]);d.update()
 for key,values in [('size',[r for p,r in points]),('yaw',[random.random()*tau for _ in points])]:
  attr=d.attributes.new(key,'FLOAT','POINT');attr.data.foreach_set('value',values)
 o=b.data.objects.new(kind+' · %d'%len(points),d);c.objects.link(o)
 mod=o.modifiers.new('共享实例','NODES');ng=b.data.node_groups.new(kind,'GeometryNodeTree');mod.node_group=ng
 for io in ['INPUT','OUTPUT']:ng.interface.new_socket(name='Geometry',in_out=io,socket_type='NodeSocketGeometry')
 def node(typ,x,y):
  v=ng.nodes.new(typ);v.location=(x,y);return v
 link=ng.links.new
 inp=node('NodeGroupInput',-620,390);out=node('NodeGroupOutput',400,390)
 inst=node('GeometryNodeInstanceOnPoints',110,390)
 ci=node('GeometryNodeCollectionInfo',-410,150);ci.inputs[0].default_value=lib;ci.inputs['Separate Children'].default_value=True
 inst.inputs['Pick Instance'].default_value=True
 link(inp.outputs[0],inst.inputs['Points']);link(ci.outputs[0],inst.inputs['Instance']);link(inst.outputs[0],out.inputs[0])
 def attr(name,y):
  g=node('GeometryNodeInputNamedAttribute',-640,y);g.data_type='FLOAT';g.inputs['Name'].default_value=name;return g.outputs[0]
 comb=node('ShaderNodeCombineXYZ',-150,-90);link(attr('yaw',-100),comb.inputs[2])
 link(comb.outputs[0],inst.inputs['Rotation']);link(attr('size',-300),inst.inputs['Scale'])
 print(kind,len(points),flush=True)
for title,names in [('11  山体林带',['山林']),('12  校园植被',['行道树','滨湖乔木','疏林','灌丛']),('13  湖岸',['驳岸石','水生草'])]:
 group(title)
 for kind in names:scatter(kind,clusters[kind])
group('14  路灯与座椅')
timber=surf('座椅 / 木板','A86D41',.61)
lum=surf('灯罩','F5EED9',.3)
def furniture(n,poses):
 V=[];fs=[];ids=[]
 for x,y,ang in poses:
  dx,dy=cos(ang),sin(ang)
  def block(x0,y0,z,l,w,h,mat):
   k=len(V)
   for zz in (z,z+h):
    for xx,yy in [(x0,y0),(x0+l,y0),(x0+l,y0+w),(x0,y0+w)]:
     V.append((x+dx*xx-dy*yy,y+dy*xx+dx*yy,zz))
   fs.extend(tuple(k+i for i in f) for f in [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]);ids.extend([mat]*6)
  if n=='路灯':
   block(-.16,-.16,0,.32,.32,.43,0);block(-.078,-.078,.43,.156,.156,5.73,0)
   block(-.16,-1.55,6,.32,1.68,.14,0);block(-.125,-1.49,5.95,.25,.91,.05,2)
  else:
   for j in [-.85,.75]:block(j,-.29,0,.12,.58,.49,0);block(j,.21,.48,.12,.09,.44,0)
   for j in range(5):block(-1.15,-.32+j*.123,.48,2.3,.11,.053,1)
   for j in range(3):block(-1.15,.17,.59+.12*j,2.3,.05,.102,1)
 mesh(n,V,fs,[steel,timber,lum],ids)
furniture('路灯',lamps);furniture('湖边长椅',benches)
print('furniture',len(lamps),len(benches),flush=True)
group('10  视角')
b.ops.object.light_add(type='SUN',location=(0,0,1000))
sun=b.context.object;sun.rotation_euler=(.59,-.72,-.26);sun.data.energy=4.4;sun.data.angle=.125
def camera(n,vec,scale):
 data=b.data.cameras.new(n);o=b.data.objects.new(n,data);c.objects.link(o)
 data.type='ORTHO';data.ortho_scale=scale;data.clip_end=5000
 o.location=Vector(vec)+Vector((0,-94,12));o.rotation_euler=Vector(vec).to_track_quat('Z','Y').to_euler()
 return o
a=camera('01 鸟瞰',(-1300,-1500,1690),1730)
a.location+=Vector((55,74,0))
t=camera('02 俯视',(0,0,2000),1960)
t.location+=Vector((100,122,0))
t.rotation_euler=(0,0,-.72)
def close(n,center,angle,scale):
 cam=camera(n,angle,scale)
 cam.location=Vector(angle)+Vector((*xy(*center),16));return cam
u=close('03 湖区与书院',(582,299),(-530,-670,500),535)
v=close('04 天枢',(888,499),(-510,-1050,560),395)
w=close('05 开阳',(434,318),(-370,-560,490),350)
y=close('06 天权近景',(664,332),(-370,-620,240),216)
detail=close('07 学研楼外立面',(656,351),(-170,-610,140),108)
mer=close('08 天璇 · 滨湖视角',uv(834,-98),(-690,380,330),182)
mer.location.z+=5
corr=close('09 连廊 · 天权段',uv(680,18),(-310,-474,723),199)
ortho=close('10 连廊 · 俯视检查',uv(593,25),(0,0,1200),555)
ortho.rotation_euler=(0,0,-pi/4)
cam5=close('11 天璇 · 入园方向',uv(834,-98),(-720,-160,265),174)
cam5.location.z+=6
eye=close('12 支廊接驳',uv(659,20),(-693,242,264),91)
eye.location.z-=6
s.camera=a
s.render.resolution_y=940
for sc in b.data.screens:
 for ar in sc.areas:
  if ar.type=='VIEW_3D':
   sp=ar.spaces.active;sp.clip_end=6000;sp.overlay.show_overlays=False
   sp.region_3d.view_rotation=a.rotation_euler.to_quaternion()
   sp.region_3d.view_location=(0,-94,12);sp.region_3d.view_distance=1280;sp.region_3d.view_perspective='ORTHO'
   sp.shading.color_type='MATERIAL';sp.shading.show_cavity=True
b.ops.object.select_all(action='DESELECT')

s['说明']='V0.9 · 深圳理工大学光明主校区。基于实景及航拍的外观重建，无室内。地形、位置、楼层、开间、廊桥接口和设备均为估算。'
s['参考']='https://suat-sz.edu.cn/en/Campus_Life.htm'
s['版本']='5.1.1'
s.camera=a
s.render.resolution_x=1920;s.render.resolution_y=1080
s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=95
pools=close('13 临湖泳池',uv(544,-72),(-350,-450,660),137)
pools.location.z-=15
sport=close('14 运动区',uv(546,-105),(-410,-460,970),317)
sport.location.z-=12
west=close('15 摇光',uv(373,-22),(-250,-585,380),305)
west.location.z+=24
gate6=close('16 主入口',uv(777,-182),(-430,-510,250),155)
gate6.location.z-=10
col6=close('17 玉衡',uv(509,32),(-450,-545,450),230)
site6=close('18 天玑',uv(725,-167),(-430,-550,600),244)
east6=close('19 天枢',uv(968,-67),(-450,-560,525),471)
link6=close('20 天权',uv(668,-15),(-430,-535,360),283)
lake6=close('21 中部滨水区',uv(636,-75),(-450,-540,760),331)
a.data.ortho_scale=1620
s.camera=a
def view7(name,x,y,z,angle,el,scale):
 v=Vector((cos(angle-pi/4)*750,sin(angle-pi/4)*750,750*tan(min(el,1.29))))
 if el>1.56:v=Vector((0,0,900))
 obj=camera(name,v,scale);obj.location=v+Vector((*xy(*uv(x,y)),z))
 if el>1.56:obj.rotation_euler=(0,0,-pi/4)
 return obj
dorm7=view7('22 书院阳台',670,49,11,-2.17,.41,149)
east7=view7('23 天枢凹廊',963,-112,31,-2.82,.27,181)
mer7=view7('24 天璇临水立面',834,-98,25,2.86,.16,134)
water7=view7('25 临湖步桥',613,-73,2,-2.1,1.03,229)
plan7=view7('26 开阳岸线',555,-80,0,-1.5708,1.57079,414)
lab7=view7('27 学研临水界面',573,-19,13,-2.08,.42,211)
green7=view7('28 庭园',875,-94,3,-1.04,1.12,233)
pools=view7('29 泳池',552,-73,1,-1.87,.81,154)
main7=view7('30 中央湖',645,-57,8,-1.93,.61,562)
group('29  V08 · 实景复核机位')
def perspective8(name,eye,aim,lens):
 def world8(u,v,z):return Vector((*xy(*uv(u,v)),z))
 cam=camera(name,(1,0,0),128)
 cam.data.type='PERSP';cam.data.lens=lens;cam.data.clip_start=.2
 cam.location=world8(*eye);cam.rotation_euler=(world8(*aim)-cam.location).to_track_quat('-Z','Y').to_euler()
 return cam
shots8=[
 ('31 天枢全景',(823,-174,139),(933,-49,16),28),
 ('32 硕博公寓',(818,-27,18),(885,-7,23),34),
 ('33 风雨长廊',(857,-43.21,10.83),(884,-43.44,11.12),25),
 ('34 天枢4与天枢5',(900,-114,97),(907,-24,18),32),
 ('35 学研楼',(895,-149,34),(971,-108,26),33),
 ('36 主校门',(778,-208,5),(791,-180,7.8),31),
 ('37 书院中庭',(657,55.1,6.85),(659,41,11),20),
 ('38 天璇',(777,-168,29),(832,-102,22),40),
 ('39 主廊终点',(914,-60,23),(927,-37,11),42),
 ('40 中央湖',(548,-90,56),(636,-28,11),34),
 ('41 校园总览',(705,-704,788),(724,-49,4),26)]
cams8=[perspective8(*shot8) for shot8 in shots8]
hero=cams8[0]
shots9=[
 ('43 中央湖',(756,-121,88),(644,-53,6),32),
 ('44 天权',(737,-66,13),(692,-37,14),33),
 ('45 图书馆东面',(673,-89,14),(621,-97,18),34),
 ('46 滨湖慢行',(724,-105,6),(664,-94,5),32),
 ('47 水系',(637,-136,136),(610,-39,1),29),
 ('48 学研接廊',(678,25,39),(664,3,9),30),
 ('49 天枢东折',(989,-21,100),(944,-51,10),30),
 ('50 书院与后山',(536,-71,96),(586,28,12),33),('51 林缘接廊',(634,19,103),(652,20,1),28)]
cams9=[perspective8(*item9) for item9 in shots9]
shots10=[
 ('52 天璇高处',(809,-81,52),(647,-77,14),65),
 ('53 图书馆',(685,-85,17),(622,-96,18.8),43),
 ('54 湖岸与短桥',(738,-77,33),(658,-71,5),39),
 ('55 八分饱食堂',(872.73,-43.56,10.84),(873,-39.4,11.44),21),
 ('56 天枢东折短廊',(971,-15,48),(952,-45,10),39),
 ('57 天枢3 入口',(961.35,-43.31,10.85),(962,-48.9,11.31),21),
 ('58 湖畔俯瞰',(706,-135,106),(642,-60,8),32),
 ('59 天枢食堂与主廊',(853,-60,30),(876,-36,9.5),37)]
cams10=[perspective8(*item10) for item10 in shots10]

hero=cams10[0]
plan10=close('60 天璇后场 · 四楼排列',uv(910,-49),(0,0,1820),404)
plan10.rotation_euler=(0,0,pi/4)


s.camera=hero
s.render.resolution_x=1920;s.render.resolution_y=1080
s['天枢']='由西向东沿主廊分别接天枢5、天枢4。新廊面标高 9.2 m，与旧廊齐平。末端按用户反馈与官方航拍推估。'
s['影像依据']='https://www.suat-sz.edu.cn/info/1297/2143.htm'
s['校名字形']='https://suat-sz.edu.cn/en/images/logo.png'
s['视角']='31–41 为新增透视机位。原机位 23 对应位置现为学研楼。'
east7.name='23 天枢学研楼 · 西面'



s.cycles.samples=24
s.render.filepath='//SUAT_v09_render.png'
for scr in b.data.screens:
 for ar in scr.areas:
  if ar.type=='VIEW_3D':
   sp=ar.spaces.active;sp.shading.show_cavity=False
   sp.shading.light='STUDIO';sp.shading.show_specular_highlight=True
   sp.region_3d.view_location=(55,-20,12)
   sp.region_3d.view_distance=365;sp.region_3d.view_location=Vector((*xy(*uv(927,-51)),19));sp.region_3d.view_rotation=hero.rotation_euler.to_quaternion();sp.region_3d.view_perspective='CAMERA';sp.region_3d.view_camera_zoom=6
for o in s.objects:
 if o.type=='MESH' and len(o.data.materials)>1:
  ids=sorted({p.material_index for p in o.data.polygons})
  for j in reversed(range(len(o.data.materials))):
   if j not in ids:o.data.materials.pop(index=j)


b.context.preferences.filepaths.save_version=0
b.context.preferences.filepaths.file_preview_type='NONE'
c=next(c0 for c0 in b.data.collections if c0.name.startswith('09 '))



if font6:b.data.fonts.remove(font6)
s['泳池']='池长 75 m，最大宽度暂按 12.5 m，收边和配套设施按航拍估算。'
s['体育区参考']='https://4644469.s21i.faiusr.com/2/ABUIABACGAAgwJynwwYolpOd7AIwsAk4vww.jpg'
s['场地']='道路边界、标线、广场、景观及建筑细部为示意，未做测绘。'
s['参考图集']='https://www.pinsupinsheji.com/h-nd-2751.html'
s['定位方法']='开阳参考球场边角、泳池长边和桥头定位，其他区以图集目测。无测绘定位。'
sun.rotation_euler=Vector((-.91,-.25,1.02)).to_track_quat('Z','Y').to_euler()
sun.data.angle=.047
s.render.image_settings.file_format='PNG'
s['模型版本']='SUAT V10'
b.context.view_layer.update()

# SUAT 08 | seconds, eye and aim Bezier control points (campus u, v, metres), lens
shots=[[6, [[803, -82, 47], [776, -80, 40], [744, -76, 30]], [[646, -77, 14], [648, -73, 13]], 55], [5, [[748, -67, 12], [733, -67, 8], [717, -64, 6]], [[692, -35, 13], [686, -38, 15]], 33], [5, [[699, -86, 20], [687, -85, 17], [677, -87, 13]], [[622, -96, 17], [622, -96, 19]], 40], [5, [[724, -104.7, 5], [710, -104, 3.5], [696, -100, 3]], [[655, -96, 10], [634, -96, 14]], 30], [6, [[703, -107, 83], [675, -94, 72], [650, -78, 57]], [[644, -54, 2], [621, -55, 3]], 30], [6, [[639, 35, 91], [650, 29, 58], [662, 20, 34]], [[653, 11, 6], [665, 5, 8]], 29], [7, [[657, 55.1, 6.85], [658, 54.2, 7.36], [659.25, 53.4, 8.19]], [[659, 41, 11], [660, 41, 11.5], [661, 41, 12]], 20], [5, [[867, -43.2, 10.86], [872.81, -43.2, 10.86], [873, -43.25, 10.86], [873, -41.47, 10.86]], [[876, -40, 11.48], [873, -39.4, 11.61], [873, -39.4, 11.36]], 20], [5, [[970, -9, 56], [965, -22, 39], [961, -33, 24]], [[953, -46, 11], [962, -48, 11]], 31], [6, [[956, -43.2, 10.86], [960, -43.2, 10.86], [962, -43.2, 10.86], [962, -46.08, 10.86]], [[965, -45, 11.23], [962, -48.57, 11.4], [962, -48.57, 11.04]], 22], [7, [[849, -68, 43], [866, -66, 35], [896, -67, 31], [919, -59, 23]], [[874, -38, 11], [889, -39, 13], [929, -39, 11]], 32], [5, [[479, -160, 131], [509, -173, 102], [541, -156, 69]], [[546, -106, 3], [542, -99, 4], [550, -86, 4]], 31], [8, [[600, -149, 116], [642, -241, 246], [696, -525, 624], [705, -704, 788]], [[625, -49, 10], [658, -58, 8], [698, -47, 4], [724, -49, 4]], 26]]

def traj8(i,t):
 sec,p,q,l=shots[i]
 t=.56*t+.44*t*t*(3-2*t) if i<len(shots)-1 else t*1.9-t*t*.9
 def bez8(path):
  while len(path)>1:path=[[a*(1-t)+b*t for a,b in zip(u,v)] for u,v in zip(path,path[1:])]
  return path[0]
 return bez8(p),bez8(q),l



# Re-editable animated camera. Every frame sampled on the preview trajectory.
cam8=perspective8('42 V10 · 漫游动画',*traj8(0,0))
s.render.fps=30;s.render.fps_base=1;s.frame_start=1
frame8=1
for i8,(duration8,*_) in enumerate(shots):
 s.timeline_markers.new(['天璇远眺','天权','图书馆','沿湖慢行','短桥','天权平台','书院','八分饱食堂','天枢转角','天枢3入口','天枢公寓','开阳','校园'][i8]
,frame=frame8)
 for j8 in range(30*duration8):
  eye8,aim8,lens8=traj8(i8,(j8+.5)/(30*duration8))
  def world8(u,v,z):return Vector((*xy(*uv(u,v)),z))
  cam8.location=world8(*eye8);cam8.rotation_euler=(world8(*aim8)-cam8.location).to_track_quat('-Z','Y').to_euler()
  cam8.keyframe_insert('location',frame=frame8);cam8.keyframe_insert('rotation_euler',frame=frame8)
  if j8 in (0,30*duration8-1):
   cam8.data.lens=lens8;cam8.data.keyframe_insert('lens',frame=frame8)
  frame8+=1
s.frame_end=frame8-1;s.camera=cam8;s.frame_set(1)
s['漫游']='42 号相机，30 帧/秒，13 段镜头，时间轴标记镜头起点。预览采用独立实时光照，Cycles 材质渲染有差异。'


# Low-altitude daylight gradient in the native renderer
nt8=s.world.node_tree
def skyNode8(kind,x,y):
 n=nt8.nodes.new('ShaderNode'+kind);n.location=x,y
 return n
sc8=skyNode8('TexCoord',-1110,300)
xyz8=skyNode8('SeparateXYZ',-850,300)
nt8.links.new(sc8.outputs['Normal'],xyz8.inputs[0])
map8=skyNode8('MapRange',-640,300)
map8.inputs['From Min'].default_value=.07;map8.inputs['From Max'].default_value=-.43
nt8.links.new(xyz8.outputs['Z'],map8.inputs['Value'])
cs8=skyNode8('ValToRGB',-420,300)
cs8.color_ramp.elements[0].color=(1.28,1.51,1.72,1)
cs8.color_ramp.elements[1].color=(.128,.46,1.08,1)
nt8.links.new(map8.outputs['Result'],cs8.inputs[0])
lt8=skyNode8('LightPath',-500,-50)
mx8=skyNode8('MixRGB',-90,200)
mx8.inputs[1].default_value=(.48,.619,.855,1)
nt8.links.new(lt8.outputs['Is Camera Ray'],mx8.inputs[0]);nt8.links.new(cs8.outputs[0],mx8.inputs[2])
bg.location=(180,160);nt8.links.new(mx8.outputs[0],bg.inputs[0])
next(n for n in nt8.nodes if n.type=='OUTPUT_WORLD').location=(460,160)





s['依据']='沿用 V09 实拍和沙盘，补入天璇高处照片、127 图书馆实拍和用户标注。'
s['连廊']='天枢3与八分饱平层接主廊，入口均为9.20米。天枢2、3及公寓楼位和绕行车道为推估。'
s['版本说明']='V10 · 52–60 号机位检查比例。尺寸为模型估值。未建室内。'
