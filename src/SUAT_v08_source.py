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
   for cx in ([580,560] if w==52 else [694,659]):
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
south7=[(480,-71),(495,-71),(504,-71),(513,-68.5),(519,-68.4),(522,-67.4),(526,-67.4),(535,-65.3),(565,-65.3),(575,-70.4),(580,-73),(587,-74),(596,-73),(607,-71),(614,-73),(622,-76),(628,-74.7),(636,-69),(640,-68),(645,-70),(651,-77),(662,-76.5),(681,-77),(710,-95.5),(749,-99),(765,-121),(774,-120),(789,-86)]
north7=[(784.5,-66.5),(765,-28),(741.5,-13.5),(728,-11),(729.5,-39.5),(718.5,-46.5),(693,-46),(660,-46),(646,-47),(631,-40),(619,-28),(606,-11),(603,-4),(600.3,-4),(600.3,-25),(603,-36),(599,-43),(591,-48),(564,-48),(550,-47),(529,-42),(521,-41),(516,-45),(514,-48),(507,-49),(496,-44),(479,-40),(465,-24),(460,-30),(465,-58)]
shore7=soften7(north7+south7,2,True)
lake=uvp(shore7)
solid('中央湖',lake,.15,L)
walk7=[(580,-75.4),(592,-75.2),(606,-73.5),(615,-75.2),(622,-78.7),(628,-77.4),(636,-71.5),(640,-71),(646,-73),(651,-79),(663,-79),(681,-79.5),(710,-98),(748,-101),(763,-123),(775,-122),(790.7,-86),(786,-66),(767,-27),(741,-11),(726,-8),(727,-38),(718,-44),(662,-43.7),(645,-44.5),(632,-37),(618,-23),(608,-9),(605,-1),(598,-1),(598,-25),(601,-36),(598,-41),(591,-45),(566,-45.5),(550,-44),(530,-39),(520,-38.7),(514,-45.3),(507,-46),(496,-41),(478,-37.5),(466,-21.5),(458,-29),(462.5,-60),(480,-73),(495,-73.5),(509,-71.6),(519,-71),(524,-70.6)]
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
  h=(43+14*sin(U*.022)+11*cos(U*.013+5*t)+6*sin(U*.047+4*t)+4*cos(t*21+U*.035))*max(0,sin((t-.41)*4.8))**1.6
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
b'eNqkfQmO5LiS7IWiAtyXszz8+1/jm5mTyqqUU9mR84AZFLxJS4XExVfz//3vf//Lsb1Hrjm+/oR36CPM//f6X07l3XKZ5fWnvEeq'
b'vVIY67vn3DAyvkesNf8/SA8AcbxrbzW94rvMNqIPavP9oaP2PDi01trmh/Nzf/eUQnzF8o6jVh9T072hJb5D6yG/2jvV0Mvn08cc'
b'MWJ6x+MlF/I4O893Djk1ymYsM7mQNt0dmt8ptNZf/R1nKe3T6eE9xqgQ1ndJJVcXk/NbipgfCobmgG/QJ8c2vCj8QHyOlCAMI1MY'
b'J37o7Bia8K/RQv0BYuL7VmH0PEf3gZ8g8rv3NvFmc8Qz99wPwIbhjs7jXSq+OUaXd7ZX+TlEahGrJuaE95rm8IEFcRg83wPSZNI8'
b'6yOEP3i+Zxg9anBKtiQ/g8AKKqNEe7YGhHwAFoY/GqsI/6VGSQOWwzOGOxrIacbG188XXlr/BUZ7l5bC0Ipps495QCbGAMbIcb4a'
b'jr/YKxcBfto74ue1V+34eb0nCdMbgBMjscdTSPU4f5aORYQRLxyes9ZRfNDj/Io1j8Muv/Bz+0jaHw4o5/tjK0FzhBBvKM+SngC8'
b'sUCdM1SdXDMX3RCfAeAlRZ4z2EaYH4uPKoCGY3IMnh7EHU3vAO+jjEZhf5eIM0VCfNoQuTshxAHXngCw3Qb2LYV1Zp2+DqoBuGPH'
b'e+C4mTwqZ8ylPQB0vJrcUnqNd57rFXScyqm18sIbqM1E9d3wfPg7ukzTeJiNMzn13l9cNlm79IZ4nDzCmwf+5HWUU/UBNdsdWfhy'
b'Q+eVn9qHkwe3CXbbK+NNFp3WN0BOjrgvMWJgQ/0Z4z1x0HMsxAEXPc6nPxPrqubaTYr3jl+XMRgKSW31B5D47hMnAlAq1l9L84D9'
b'jIIbtGZs2T8Tp0dv+Qi+YA7jcZNgv1CM9ZnsY34O0wMerVS8gkl1wo55F91g/PExBFyouNmg5/WB8zPE+jscqhcB2x44XUfPPOIL'
b'6HFGzFny+Q74C+23SLjccLYnQyol//Wbv/+FC8mdgQ0acbNgyeIXc2Ol+gPSaQa3esBGoDzhZsKb/OmZsKNx4AipQrMLpTy/J7wc'
b'bPxi41OYNf2EBEWx1sRfje3U8WLHT890mlE5jKsmjo6PMvv8Cek0AwdGCSGbvLbw46dzJ+CGxuoto9uENFMrvwHC/YRf3PSLJ7Qc'
b'2CbliP+Ek3Re6Rvg1MnY8PUE/wDTxuR4mkdQPvBVm10JHrp0I3/8qLgl2tTbnwMbvrf0GxioAgUmA5cc3gfsRt2OLvoDTKcREgZP'
b'uoRtAsSYT+hPMAHvsuCiBgoOzJC081zwB5Q2oS0GmE8cj42aRooH8CcUXCA919AWSlgWkgf+A0yAnmPCOEI/YRuIO7q9Y+1piVss'
b'NT2BVJhuYa8B2A5duneFDp1x9etwwcrHchxLjHuprrEwneMTSOJi0BMSBMKWT9hPKFS5YMmaNOWpneGCG8phfKXCFLXz+hvngMyG'
b'B5jDeNir0HuniVNt44enOYzH/VVzyTYeL+N3KNCsA05+iqFj4hApB3BDOQxv1y/lKsEW7J+jFGgJUPwGz8cKUzmNesImymE4TuvY'
b'pBxF6OFQOecvUAoXD6AohopHC3GcwJ9Q4hubyXQEaN74ZzmBG8phPM5YbG8ejtBma8paRx/D8HdPqD0cj6+B7TtP6OYGwi+JgzCJ'
b'ZnQO5vJJOlfxTbG8cRrpbKDDCqcHD7sM5bTFRwhY5bCieTBC5a+4Qg64TxCZH2JESKGpBN3UDq4heGNp9DZ6jf7gr/Wc4qcAMOOS'
b'NG2861Cij2mOSHfk3Y/636fjghpQXfHlec3jrT25Qb2xvOGgveJPNbrM+nwGuI+FEFZ6mXzWjDOmPQPcx0IYW9LQvCzAh/m3oZBB'
b'Aaz4Vfg2sYwffsB97N1pfQZwPafAwksZtPFHmLqWoInh3gg416Cexvkw+eBL/YaoG9rxkB6dqQPbV9413AKjxLT9se5g3HE8MyDF'
b'wojD/JKfQVD3wwaFlN6PUvoB+BEihR6bHHQzxH7APSPIRwnbSFLYUcmH3e5Hx0nou/1gOAZ8t/mKgc6TpWAcBg/6LKB20qKCYmQ/'
b'w0dw3IFQXHHyYLnBBqycFEwpzrQSKtSQpp2XHua7jsc7qAB0K0PVe1XaC3PyF+CEwC6nj7lAg2pVr3HgLdWOv1SwWWqpe747dGJ5'
b'Q2l+YQ+01qqB4oPB+p4vPEmDOjQfQL35+Kkhd259GD1z2BcfdB0H6JDYuoFGa6n+39pezrs/shUoQHXIG5hgAGf5GGHQh4pTHtdM'
b'njk+zHd9lHdQ8xC67khqQ41+aZxt3CwLAAu3DI6E+RLaE4DrYryhmp/v5js0hyi0eCxZzm9lTcdPoasuY+uHMR+mOy7K74g2+e4R'
b'dPx82CA486A04Y7hdT+Xv8YfC/2gwCTClYg3BlNime8+hOcA5OiK3Vvl+qDng3qRiRsM/M7rlo6jOS9flo/iuxwdbP0a3zEwsR9h'
b'btHCowmN/9OZwtElmwsGo+sc22V8gvHdBR66dpxv0NOEBqQuxkmX5pTZNqgDTemOnaZMaz+B4Eiayw5PmNlO2D/B5CnP2KSPTe/X'
b'Bf8BpUdcqDa+QaHqB/AfUDzHhQdOmIOH4uRxYPAQiDYY6t4C8UdDCvUBKoVGj2lH8Ank5Fg4Wfk4vcoCx/Hb2lJkjuMLg6v0alGM'
b'86nOZ5jD+AwLptrDT+mZ/QnGcyM8+ByoUY28RodEy2ejuOP5JpMZi3iYPHp/gjkZaCeDiysjJI3GsYHVs4zIw/jK3V+1axL96Fi0'
b'TzCOLUYQ2jAM6v6Jkf76pIBhwRVesVKEHaAphZbPIL7t50Kb6it9P8UX/Q12qmF5QomHjv0yBVwvCu8XCI2ZGh3nQ3yYTb289yod'
b'uaZlOd4gn+b/raC7iDb5PvCg8Duzfa3WV1RxWcLWi9JI8ZTx0nSdseUdYoIdI094bm18ioB/Fn5jIACrTV0cHq5BuKMTPpKiFTwc'
b'oXU9InhjcTfFiBVHvzrUNC3mjxACDu7QGbjGiXQZEndYAdyV8JO6PqDpDShwL14qeJjtZnXHNu6VAlUp8Bma/Qgf4a7GH/V92UuD'
b'48ooy1l2HAoVDQsP+j7M+5of5rtDK7XsWTk2liT3x0fzM4NCg8kHvBMOmOf5sCEggopUcaLFoIPuDno2V3BHBFzNkaDQ1u35ExcG'
b'npsjcSvO+QTQebO28apUV836dVAfDCbY9bFANcXxE2ERJh/1EaBkXHAECLUr/8JBfQT415ByQTWfFjWsw/LCYY5dNvUNwpR1lV9U'
b'KFfoejB5CeZXJiqUm+XIOwBARQ5QdF/8cDCNuo96BpBrKWPD0GtN9dJH3cuowb7C5QtbN6ex9oFrC/p2I05w/LWBewr/mswJvBJp'
b'vsttdM1Rfw+GXam1rC3y/SkMg+d/nbhH8a+wHNq0yjuuCnq+YCfhblrAMG9TFHBdt90JAO9Q1gjmw/hIw0c9I0zFBAelGJxwYUUf'
b'V5aFO1jSyQ38B+ZOzpZV8CEEzFXo/YCgstCzXrEHbBj+aOjlqdGR2eJ1cXyIgRsDGHxzNLFNrfOABYHBHV8ra3QwE2bSRdgZAKCV'
b'iZ+dfdgzANb/wIrF2mw02Moy3m6wDwhYpaHT/qu8FPM8wD4j4OUUIeCyjcPHPSPQWQK9eb7mGzvH0p4cVHOhOGOZtIZXjQMNanzP'
b'v5k/MZTOhsEMVhfzOPvm6vEQr9m3kbiQcc10uoSgFoX24fSbm8fFfJp/d16dfEeHv+U4n/wHuPuEjr4jd7oz0vtyh19PV2CnewUG'
b'Ts9mKU6eNzVMSHt8V7o2lrcEhqJWKS6g1Hp5xOBSKTRZOq6KubLkHOQnjIkbOsvhBGNhIdxx93e8jx340UN/LfHSzv1TBB5XMeND'
b'cmwdPcwD7glBTjMoTH3o4BlUvA/A5gW7+9ieHXIzMb2To0sqc+WpnMZTdwlJPx3LIOffwtBDP204k3znCdxQCtR66DlT/yHlXC1Z'
b'p/BvMW37z0hUyYK59uimjrJ1G3ff3uhHmAqjegy+3w5zNIV6AjeUw3AYoaUyLkkvSVm5WJ+i0I0wCl9Mh245yhF7gfjDqd3hzMFw'
b'vsYSxm9QKm8auV06A9elxhP4QvHHO87aZxh//MEVfIQ5LQ1aPY2qId96MJP7YcWcxvu74AxzGN/pZmtSB2qxo+EXKP5eumE/gtAt'
b'U6nl/9EN3UL8YV8fYe5HlYv+AOOfmS64KT+4mWBK0hMY6IGFmih1DVZS7/S1T6ypYOYMB3d8RpOWcKmBR4ymkJ3EGYbTCfoJhfde'
b'Xqk0WI2h2Anuge/ggTueCZV5SbEFFBn9GMULWfjgG+Uw3IuHHFCcyATN2AbFRyo5c2pTqslcFNjq2Pjd8nRKXhkzBwwcEilrsE61'
b'GeYJ+gxyCKd42Gbp+w+u3JBC97hyR7s5To+/5zCckdvZLAM1QZ8rPf4GhQYfnRH6oSGNmU7gBuOPZ6oBrymIK53ssdVfwSTWqIVq'
b'bvCagzlCPHRzRBzGMzum8v6O9FPlpISvz2GwTVjrSHGEFW6Xg4tuMIfxTGBvWjWVxV+W3PcAcxjf6MzRK4NeWaJZEB/DhMk0cWW3'
b'ASbw0D6hC+Y0Hq8MmgJfGfX8Xmf8DUxoSovPBgPEdAKX/5bOyFQbz03WrbUiJ0rD16ROz/FY/mWVvjVqCFErHtIw2zrDH1B6KDqU'
b'IKaDuhzAn1Bw5SRcxSpXCDDJYjthW2TxHuezoCCelt+O0pqzKlfwGPyTQXsYJlxr672cUbzQoge+A5TeX+2K9usshPKEBWap6KeH'
b'OY7H0diGVXEMWnePILz/e0+6TuIba0HfovMqDjQME6Opo1vYhIatgr987kiHyXoSfziLRWqqEsOmnUFZbEeUgXfXc2BuNt2ZME7s'
b'tUDRG0n51lGq5rREIRyuOH8Z5g1d7qzxCAM1FVPt00Uur9lO6Abjjz+EXD+GcUK0B3SLuTpR1IeY69DTWNYy3tRKCz0OpwO+pyWO'
b'MZf8iOIPp/+4R9XFMLSb7VT+FIUFs6x/sZTjhpXcT+AG445vVIfaUBlQ52ECZeJXMDxCi15YY3Zrkd/ERbeYthNePgejqyJe0hSj'
b'nId9hcZP4yM2cacngfHJMsydf4bx4tQcj7WHUTwiWIDZrYrVRX+EqSyw1m+NTJMPIZ3QH2H8GLuHriDzDDiwMkPKjBrp6qAsD+4O'
b'3sV1xcepY0P3rS9887Cj697soYy8otk4jqKP+DQ9QQXMkLHaLLqQmu2O/BbFP0++D/TTArzZBccytBOmqFJFabpCoYgBkulZzJYd'
b'SnKG8YfVn4jZGVdc9vtxPlWNhPk4xW2N3jAfpjfVyFUKs331G6LNdgYOVkCURFGA3ZMeZrtDu15Ow9Da8vhwNl9tgGHJl1RHjsOD'
b'1HSmHE7YXi+u7XXGlcaMeWzTV5Ghpt3HC7rxtbNosT9MxoGTJw6oFz3aK5nkBnicXqu+CxTBmHkDyZtzx7SEDDfpwEskwH/D0IDV'
b'mWhkQCM3hNPYhDXQXnRF8rE/BDBhwyXJ+E8wb7iDatfvLbvAivtwBPEdBCZHTylrctL29hrUyMJVAufO9xMZvqNu+/YW83fj+ImK'
b'GDP2G+OTdYwrb9gdC90X649jmaX2MQAsqMqzsQXpZT7ow/xb0oAHuqPw7tAA5Sa/qrgm1mv5YD42YM742oxbzBqbD3oG8FMhbqhm'
b'4HlZD/eQ/0MY/wAwYSomJS3E9QkPeQTufC+V4gZqNqGXcuCnEehdtfpiikCZ++97QyNjR1hn2rElrhfgzqd9lBkJSoy2W0ANVwO+'
b'xqTGVQJz5ZI9ANktOsPK9JbNuVKiD6MzNuKY2IhMLMDntMV5xHCTIY4pC3QcGnLDbs5X2oM/Gi+9aPC4qhM+grglOLiwG+A+FKoA'
b'LanXnwqFNIfePgVgALCr3ohhvDbHAfaI4OZtOLCXJ8hxa/huChmPtVigH0bRXlbe4M6DuqjgneG2YQbtAcJ1XZz9HJXcMUUKbH9D'
b'519v4zAc0lJHkT49aDss38IDiucWOfg5WMpQpExTWtLO/fOHQwrFaaq4EafkjOkZxPEWEAWXIRfyctaONvP2/+RWozkfO3Zpe4Zx'
b'HRQO9v5BIcesXPHAUv22f5Hjtzi5Fhy5ER1hH45sbwVvvNtroRFeyqpLLbNoP7sP8gB+cH7gD0E7jtEMf+jpYXtzDuPzm5qZKtlx'
b'XHSrG/kcxvGWHNAN5jD+4Is5wfhm+NGspq+/xGajA37TTmg9muE4SLQGsHzqXJ7BI4zIm3hlkXemlLD3V4Za383WxqWtvBp3955B'
b'WEBWM68ckmxYnrOL/AiBK5alEoNm82IKuwM/IGAel6VCsrX1UQ+4DxD0RckHMGgN4ZUegB8gyFbW6IAe4q1StMQDlt+Fhx4rlWF5'
b'dHxbrdXAKMEkkx5sobJ0/sb6PRhn9Kqk5W7xZmM749CB3s7Z0FzsoW6Qx+mefeRgnuZ75pmDaV4ex2/z4OU5+FVce+poI2UcYY3U'
b'YSOEGP8yspyx+BuRxXowe+13fDC/QefE7iuq9pu5ifbxDmrzD0Mn/aPQyQsOkPzZ9AaLtWKWzPaB+765mA/zM9cbyddwGVRzBt4x'
b'z/NpcpOdjSsmrjKmO+g2s7GgsYqiakZkn7SgesxYsYygLNS+MCdjnhyIRdHzeX5XCUWF4cxaC7thb5APs6miNlZoJJrlyu24QVoo'
b'42Y2s6aKdbUJ2ga93KEFq+HqynFNL9IB9T4eAFwD/Q5qERnvb+ESojLzGvqpKoA4/H1ZTExfodVbSBSzbKsBzVGmMA5Q04UxMg0e'
b'xY2J0vlKlHfH4gvh+gQq76Wa+i8A7gb6DfRhvush8AxsKOfc1bDuCh2mtgBYszRajq9sHKdWb8c3zLRGxtj7qoh0p1eScPGlkrqy'
b'2uM7mJoPbauR/4wlyPjc0lext/EBax8v1pphzdclxFKEzkNn/czLtXkEgD2Ir61itaIP4KCeAZguIVY4LPuC3zd9VAG4Y6EjYpdE'
b'0Tcm6KefA9BgmtNqp5rtwTvow3zYVbPAdmMIAYd1d0HNkmJWUeXtynB6VJLM4HEXOr1cnXemLtI+lerQE0Hz7PlhPpThzmoK3hZQ'
b'zWL0QR8AcHT2ghuP6l9cxv0d9eEXYMHiaowv8ZWm0n1UA3DHej6OTwBu/hAX1OZTN8isiSVuNzXUd52cHByOnKOTquyosxey76UF'
b'8f2vnSH01a2OO5PLp1nYm6lW0MFlg7xrjLP6f+7p2TJjQrSdlBxlxBDen3vA8J1AJ8/FYbTrwDlA3H0JZ7dDpQ8oKr86t7ZKHf3B'
b'/NnYxTTH6UXAsklniJOy7+vveJ8YUpSUCQNg80UfRnNnK8EMo7GCTaH8EIMmvliWBkszhpmJDrJpUN+V+5MR0Ml4C2tSma1pxwi8'
b'kSxfYUKYQh/N+EYO0x1N76i9/YtpCpQ71lHfPpl/V/WOCpz7p77/0uOfdxTFnlkOx2RKBWxLftiSh+mRjjRGAJlJ70KeJlNvweZ6'
b'yT+Yk4t3nIt7DupBt4XQlTF7AzxOPqi83xBNZ6V6Ss9uh06Zi68cnTUed7qjsfr6ljf7rtt6kKaueZqdr6+xWj3gm2XpD+v088fC'
b'ZoXuh6Or0PydeT4B3NQ4d6yLegZwNcbzE7jaJdOf40sLfK3bA4C7Q/i6K92DiSqKBcqO++YwuvDfdNNCivtHuvwThj8aPyNESXFH'
b'tvSI4SmZruJIF4jo9CuDSftN+GPJ+gNLhWPxmlU+9inAgAZlwt5m8VEN4LtGyqGDQQlcKFCT8Zqrj3maftB8v2PadO8vNeoQ3V5p'
b'W+bE8a93MiBIhcrVqER9xer8CX3ljJ5a6Q3AiL1fi+P733vG8JfSd+T9JZ2v7n7J7y9ob6rbvXG4DmpVcV9vbd9i93FkQQvKqMAl'
b'WKMuxsPkw8iMj6A0GqgkM302HQdHzLzVMQVakxiwHEw7kr2x7nH0CYB/ot5Qz5//rJx/11K3cn4fbXZGL6ayF9xD/QcMLPaF0S1g'
b'dlKL78BHCEeHPj/EKSDgxe2e4gS8W0gApthEhs0qFFYNdOV9kq1m4uCPp0jGE0qj7dvmHr4CcR64oRzGNxaY5hX+61aZ+DnKgDkk'
b'qkuKO/SkdgC/+rI4wwtDZ0FlLY2OpBQfUU7DB1SDUVfoBx8nl1+gkCwQek6yLE5ozfJduOAG449XoN+CXw17MJWUn2H88djIMEIV'
b'u1UqfLRw5BHGi+qeQ8BQGANwLXYLZWKjHIdDE00rootrwNKWP0RhXZxlD3B4rCGfsK8g/ff4MlECmeG7xOLIX9HlO/gjyiGm7YBv'
b'excnheqsOlPdLZ37EDL2Asy7LZAbeYZK3XKO9gpqNn4T728+ogQ6nZSOwF+6ktY87CeUw7JzwJ9QDhvSA99JEN4CO66YXodRNhfS'
b'U4+vI9wZflgwR5TTWe2Elx+O8FIb9N3IGkQmwTbxXpYWlM/EZNNWm0710jgwJZglIr/ND9PxMaE34ZZj3aN5t++QD9OhlTWVf1Jv'
b'qr25mDbfHQqbJbNKlBENU+o+mp6pVhtn80hGN3/HtPnuUDZgy0auzAKn+jD/MDSwEv6VRM6XP5xesBjIKUphnhYyu2PunPf70DLo'
b'95UszlHiw3RnJGSsK+CD0nDJH85mBqElab3J1V1dSJvuDXXypt3Zt+z7Y5Z+ZqcTRk95PMWvJH9nKLcVS1xZZIVPkx7mUyvLssog'
b'a/bnu2o/6ChLsLcPkKfpTGFPhUno9N0Woz6/QZ5nM+MwJnGKZFzPw4W0jHN3qJeq/8H0W1b/KVXff02VPrE+cTJFrOn29Oq8od+/'
b'0XG6t77cZHt/yX5Lon8pB54ZGsM8oc2y5bGeawpyGPP4bsfJXp7+d0Cb+/3o5sj8VsZqlJ/Mjo4PZpNHkKWykYzZ5lG7Q56ne/fL'
b'DdKme895e0Wnhz8wTLmcUXSxsJhC3COzhU1ZcxrscEadELzBR9IoXPfNxuJ9lF2d747OvNUYGOLqINHTLyBc5qlEYg+maTZW8ta8'
b'IdzBd5qeJwh39IEA6IBxJ2U48jfc35Ah+GQP9zd3hHjowMVMWSkF5AHYDb7ObbkOMMdWYd/hr95lzl+dwk6rBneE+fA0xFFrig4F'
b'tJDdu+ei0Fhm+KFNhtEK3ovFJDgS2OLrfdc4rx7BB4ARAukICrlkZvVRzwBxMhIJnTnglDXV2AG1+d7QwsuEW9CyKcaH8zOvnZxU'
b'rISTpycfdNPs3scWJnUxA0A3SI6fzqdfAmd9U5JeNsa2O6jNd4dGtrbJGMlXmj6cndl2KKhbLSkSioe42wzfB2JvNy7wwdzbWD+b'
b'TG4Xem0Lq4YOgBet7Kytq6lGndUsvET2scQIAhuSRuvL0VKAul/Uz2KQGmbbVEeMzmRiYQyoHfmA/ITBk7OoZTAVhjLKAXk3GHZG'
b's4lvbqqYY7g7mB/nYwxYCrWodXFn86gD8uUNc0ZP+RqnSaFQjkcMdzR9W6nTy57IlNTT/AUGdMnM/hKU1rScHQ7ybhTijWYvU6kS'
b'Ss1J9paOGP5oOgqHYuTWdnf8AoO+3MKvSHdvLsvVd0e+inQieyiQDLDlRX4fReyUSSrceghbiBOmNlb4RRgt9QwwobVyjymwNHuY'
b'B9QzAL0vrGFj9hNWi/Fz3lGNus4by0yWzrajGItbeaSPATJre8J8ieYopOKj7lbFztiKo1jpTyJHMqrTAwD1gcxYM0wpGCXWbbkx'
b'uaFaILGH1ner4ixrgiXRZbP3+UPF/DvVvjjXGOqn81nCjAk8MVtbP+AO+ggQEnTYKJdILj7o7jac2DLkRZLpItV+kqBwKPzN68NY'
b'QDuTuEJi7CyWvQb92ThUWdv44rK1pg53xPPsSXr4+WKm+WLWvAHaZGcgLUNchy8G86vpn/95MlMgAvNZMybs/szfAVfTEWiyyj8b'
b'sH3M+a3uvwkXYVXTkdDL4tRr4uNVJ2J8KVge9REkMbxGX/EsbBana8rFfgJhh8Werd3wLPGEvCDc0ZkpQ916B7PaoPwGZNKNSSWQ'
b'o0vYP+aOfbVJdsaL4qwYJ1fnGt50dx/jDPYYFk8IcUrM84i/9PHzDHYXyibHB0j5/4BUyNcgwyFu7kP3L/yARGPOgl6dOsuiP3T/'
b'woV0mpF6sfK5SRqJOH6LROswMrov0rSxlpH7Fy4LyJ8xoE3S5yNDCsdfTj8hMYI64jKb5igPf/u1OivHXBfVEW7v2n5CwqprxocH'
b'A6zhI82fnuk0g8liyf42m4ets+MJ6TQj8Hq1zp702OY+fouUobzZChxkmzT1wP8LV5vj04zaqv72YFJBn/8HpGiRBs7IMOzK8S88'
b'IVmrph5WTyYmWpz/wCOQuCREhTaZ3JOUKebCP8GwGqW1QbcOSZlmsBbuHvpuMewMZ4ekFqpRMZKYOtqN+iFKUTGmCjDxOpi8GE/g'
b'DzDss4STMAxjpaqptHFCf4IhkVli5YSqUHHKW5qMh/4Ao27NWb0mU1QWiRw0LvoTjIibykgGA1Xfav889B9gYoxjmhirrB7Rd6co'
b'd7w0yT4WlRfMofIEo7a/ZJ8woiwcBCp7Ym9mNusqVufMfdi3OIywRmd6U55hBqtvR7Li5RHMJeyiP8I0ZY3NxZ9FPskTusEcxlcG'
b'hYzDlIUsxuL6AHMYzwTZugqyYUZbO6uPUTL9evYq2YcqhHgAN5TDcBUFxNW1GcrFr0ASjsomTyWTO7NlgHjYhuIOL+oOXUiAx4A2'
b'zoKr3bSHchheGMXq1K6tr9ZcNZifonAdNcv26e9Rg0x3F/wRhi3YitGY0n1tRKMuusEcxsOMhCnRLO2A2Wq/guEPL9N6SA96ZuMR'
b'fXdjntBzi7oxQzkqyzmYlLvLFpxWRELHJPOULA9vlrxy/H2APGgp8s+xhtGah99RH+Yr7kPnKKv0xwr13VF3N2dnMP1hbHHFEDFT'
b'K9LHCJGHZ2XiDHTI2k+w5jY+jG3BWpbgNI05fgoQSeZUxG/OBAnrNXxHNYDD2BoSPxqUtVlOj3UGYDm3nOQk8snTx9zTv49kIeAs'
b'TQkSMP1Lfp5+H0shbSGOTfhA8QeA21h6PObscrLjv+YfnsAfe4t9fAJAMlyY8mTgIK/PGE+xD2/sPdByBnCd7Yy8ziEneo/mNmab'
b'u8xkZAwsKS2X1slXf3fB3yDN53z3q5vvu3Nby0Od8bKsiIjJrvxTykyFXVoeMXw//h15+3o9j2wlwxaz4RlArMsj3kkHHemvD6xT'
b'Ta0/Yvh+2juyeUlv3lcjHYLyWEQEhldnZODkjSoVh7xyEufuMuYCuI7eO+qmFysReu6r0M5uq4CcPjMmREKIG64tNvJWmYXKLmNx'
b'W0H+0KGeC+rrXKlJr5Ju2L1WeEM6v/QE6gEwRW9GJe4zRNyNCjzTg1GTsWKlPFZj6Nsf2231HIjCGnMsdfUC69aqwMPdXuW7B9p3'
b'CpPYhhuQdQJsR7QAvLF0N0GrLpZ0U8ITgO8Adr26jPywETP9z3MbVYexg41VOiM5dB4sV68PcHPXmgcaxmDC+lSnzN1fCAprUv0Z'
b'Lqzez9M9r/ANcs+++WEd9yqpozAtNku2qHOunD5/sBSOSCufmRn4qekJw/W8qq0Iy1KUZU8/D97i6ghT6ZthjiZdWDmM/AxzcPc6'
b'6F/NoW8eB9rmBS99Gedp1HSlY1iXV41OM/4I47ghPPDdStlxFAxm8yU52WibY1WltCx/gIsEDaNH28QYRxjfgeCh747MjqeAtB0B'
b'8Mls8zQtOsSaw8ESiMV2fXWlOsL4DgQPfdvanol/srXF0ylNFKPZz7VdXZnd8SxYV0IIxRHfpT3BuEb46qfM+rFlVMP+3eKWLXNa'
b'o+tlDPowB8vfQ9/9lD3j5mSsFGYBhVVsUGNfT3Mar0RcK5Vgj5huLTmOMJ4pY4kFUOqogZPQNVkTdibz1RSpk0W1jtgv+ATiWE4O'
b'8O5nDF0BF9ZQpaf07cGc9JiYGwfzVUcD2ZVzmDgZyF7QdqKKN5vMmlB9hw7/kuUXuUOep6sqiQF/HhZ1/aIb5tP8f7VKF3O3Y74P'
b'PWiqznxPfzzrmox2kFk+Jp74/coZcUdzBdUarc/ynGW1VD5jeKNJrUFieY5m8kX6FUbKXXWDWrytH5AfMMjDijNsSppTXW2n78gb'
b'wx8dVuvrTKvkVxjsSwh9+WVBg2BceA7yAwY1KmjZhrFoLB3cnYVzG5t0xLHz4iDLRn4GcAdzzSoLF9dQ6JbN+hlEoIXXOymjyURY'
b'DrC70fV302R1YciBEfqAS3qRfkOzx11FC4QQdIE9QfiWkANsRsjNNjlZMWyLTRZFjiw9X12U3LE8NiJOctEZrz64JwAyCFClhNow'
b'SfSxGWyVw8nHGnVRwt5QHwCY+kmqW3Jn4vzOPuoDAP0MGboTL5ey2kDdUc8AtK7GyJHUyXG1i3NQry5SrJ4gUXRpfXFmuebdweq6'
b'iW0sbBDJoO+Vq9HWv39p8yyPEHCZMiG2mzeXhEf4sk11vHlx7DADbqw/hFtipwy58wMz6StLflk8XOJ0QR/+Ps8eJg5TH8mLleiG'
b'efE89yzu0Y63bekutEVhCDKGiaUDW9usaRYvYA/xas/srDq+6Mad0ZmMh+oigosePz89YvgmLWaWqgaPNIqDqeE2tg0biy8R4g8Y'
b'd0vXAd69pdm5jN4yqWYr3QsnWFRBVISqYTlN4lMmtaLaUHfSdTxAsH0z1iSL5JhhxcbgPvDuLX0fTCmsn2El0alYZsOHEINF1eRO'
b'ruKxtm52DvAuE/BGQ1pZ28FG1BEvvXyOodYApGBgyjyMsYVxR7a89M41ShOw8gjOPa48+N7lbWT1bBptR3jrEH8xO36RpeknCDYI'
b'ViPmPmM+AD9jzLiEuGHCOAA/QLDwY1QVfoRs9LwOrLkxnKG0pwfpIBv1xBw/nU7PBL7Liw35dl/c75Dn2ZG2bGPXaV6ezUU0H9DN'
b's3PyATUWccJmVNHL2Nyrh7FYVbFVZQHC+kuPADfPjjvWRX0A8N7AJw/gOqG+g24nljN0kFImKUEcp2J6mn/zTZnHqTSohi+qnalP'
b'H/Nx/t0J9h1zO/HuK81fP2W0IETGn9Zsf+QUi3snO6dV+nww231z3yH3m3eGem/OnV6ZADXMo0bu+p2WGyfX85+uooN8lR6lwGqi'
b'RrV37raoPgQrgMIwUrrUVoWQA7zfAXYN3RAsth7l2sEpzzRUZVSGseuxiXZo4kdQXdnWF3wMtZWtUJOTipJmqPmAvLpr3z2Mz/7I'
b'CS3OfmRIux/qeTxfvdopaimE3H8HQ+oMeTj4TXPa3Xzv6D/BwKJlVLGp9dM8gT+iML5TO8WdjMV22XngzyjMkWP0hsOLnT8u9tXq'
b'G/uVd3rn6hrzauo9yPr7+jOifCCGMpi/qkDn4PHcyjNKDbzsq/plkx51HLCvTt/e6M6+qWpoLXrpkn4BAr1pzsb2172zp10/QS8Q'
b'fzhrNkOzvuAxhd3o+zOUykCAaArIazFHiCfwq124N97xvD/D+OMPfv0jzGFdNLkYV7/41kJ7Xi6n8dy9qjZkBGv+DsPfRN+hTVMb'
b'pHFXfixTPfEzrYw0U6kMliIdhrXa5nNEhuiZNl2vCMUZohfL0lTdtxVcO8hPIGS1yiNkaxKdl5ntYu8aVXc80EkFauKRjBfjYxia'
b'cnns/tawcssJfKP4w3NVzh8jMeLN/wUKaf5Y0LtQFtOfC75RRgmiHcF/qCXn/TCxy6RVWCiE1ffbQX+Eob6/2oeznLLHeUJ/gvGi'
b'Vwf0q5zYH+/Fxo4why9yfsXujxpZxfnKS+xs7jr7vLw0UbGVEVi0P4wxnRExlRuT8QVPdLm7DjD0eCu8zUT2lO2VuehPMIVFdlD5'
b'rVkrDo8ST+hPMDC3akrqkMrOB6PnE7gF/E7De7J8PXIV4vasv0OZYSpDjq7WYBm6LvgPKG2KQo2tJEpbra8c8GcU6uIr4kmyoHQC'
b'/+G94H5ZAc9oyWAu9jNICTllA6nB+MM87AcQL4J7wN6B3cN4Lz58hDltGbJJZ9VT0LMdVx+v4046jWfhW9ZPJdsUzYlfwZDxmyWl'
b'Gp/JX3xCv3ohOOMjcwOqMTmREs24gT+HwVE0pfWTLm705dD20M2fehiP225kZidyPCa2/gxzGE+fqPw/7Duf4/wVCGupLRGXvraq'
b'ZBgH2jD8weQJCrQmI0nJLXj1IUTU/S8IhXytH6ODvEHc4TDLcZVMG46fbjvgAeUwvEHd4/aqJD7q1pzyU5RAijkd6TC2ZzJCBBfc'
b'YA7jI+1z5bKzbQBpfn4DE7pSA6LBYKYdmR761XMtyXnKVnQjTwtfNXG/6eOpQ11bHbRYd1VF5sZC+FmX0XeEIZ1OV7ifBIUpnbAt'
b'c4SULz1HyxzB6SkvAVNESmSsAueaiDlKXL3oqPN0yx9v8ysB5QjDozJb87aQY58n9B9gZmqWx8KsxWyM/h76I4wiWzHZ+IFbuZ7Q'
b'f3qaEsYS4+/XI/pP76ZqyVOM/97mCf2nL2V8NNbqvoYj+hOMl1p0QN8wh/Fe4tIR5rTO2PBMdhpLIaGptvy0/BoL1gJ7KQsGwy2t'
b'tTNQWOxpmPy7OsdRCwxD3TkCa3fTfIYZVT141tPzCeYJ3WD88YO05iHoleESLv13KE66lA++c7Hc4YdcLB/FTa56SMWqTH4xY6TR'
b'Zbbqvh/G48Pv1o/QU/IPMIfxTKNpvdn4Rg6aX8Hgzmvk6pAYBlKZJ3SD8cer1Yly3smE3KxnzucoYmeTWPV03droOeBC8Yc3JuvM'
b'Zgy6przX36AweyKIdKll9U5IJ3DLmHOS186pblRjStHTRJYv5b8YKp3RkV+SJTeR0frcY3wA8TLgOJpJvfYCGKWppW2uydTF2hUT'
b'c1HC2gUHmEPWnQeuvLFbLhwT3JjsMSu5BsMwFmrKGDsYZPzEpiwPs72Mu++Ixv9X6Evumdnh2Mlx8RyOONgMDnrBohBll6EWgxph'
b'jbQS5vzZvDwDm9iTd0D843fE82wmE40hNsWEXTpdSEuXc1OXvGykQL5xUu7RW9hi/WqD4w3NsLDZawpv0VSlT6ar2gWLU1koVpF9'
b'x7Rz+JbeZNWquOaYAhiwRLDO61Ikquj2BzPwdyO7A0IzogBI6bEvcmZ7uA8QfjrWHXinQn1LcDqmQh0SkbycIzePiOmBiU1yGZya'
b'Ww86jK30aGUbi6NpfAzAijEGPEmpm2fxQc+JTGwxmnFUEBQn0EokwsiWsI0wcrJH6TNAhC5W+QA4L7sP+pBJpQMBemPpTN6wpJUb'
b'6MN8JpDSVcj5bZbugz4CjMAWVkW0Qi37qA8ApERt0IQKDp1WYvJRHwHuuWA3UJt/S/E6fAI2Q81M/cPAXsfVFdKd7+SS+V/Azxrz'
b'UsFUIVWUMzbbzop0h+KWyVBiOhvfseVNe5rvjqUKMnByZVagWGL6RwA0BAIdB+ymBzVv+qjbsHfGsuvaGFX9M0hy8ykAyWyhRKkf'
b'Cpt5Nh91G/O3sWwdNyPuFjahzdZV8jSfR+soMl0Uw7KP6CfpnVLpHPlqQBiZM6cYjnEDUJhDoitffK4j7g5/3x/CTlnqkFLKmPwO'
b'i3YeHsPP/tu9/JysQEiZHkDkyUMpmvT+954wuvj8o6S4Y6/E0+/IO/MUhzdDXMQI4+pL6D1H10Vsf48shvkJA/+ueOqs1MKZLRfi'
b'w+fw8x4d5KffQheeeMw5D/+cT4mPmXl6++1B4cvlMf/yO/IDhpOt+ZSAec+qtNG8dLuyHDM2bFsZmMxOyxpbex79EcNN4rwD74PA'
b'c+IdnHLUZoI+bjPOuK/+ou7woPQDG855/QHEddWZ8w36qngqZAEv6kammNFaspY3WBTtJxTXPeiAG8zRnXh3D1a2XCoypyhsfRdE'
b'+85Ei9RH421Iq+/UA4jjtiEMtNExjTi40xswdzOK2GKxqAFszPwDSiY1hzzhnfyKxmDugj/CHDxODrrBULudcVGMFCwX/dnOQIu5'
b'3YK6Pll3SDXnkBMGNz97QS2F/DScaQ7ipUpcl/g78xHlMDypTccqCoR1FcZvUMj9rSiLagKhzB3BH2Ecn9sBfdd9uOMPHr0TjO/5'
b'OLoyWLDfrB8UOSxm3/VNx/G4kmuxCBQumxQfYegTKOwv/YcWWm/WTpQBj976KrKNc7ffieaCUSZYKeUHiJyVjEB/X5tW638HfoJI'
b'UpqLBmMXr340d2C5iNjVRd0rKtM58u4p21nNT6p7nOTSCdV8FtYse4HOuLpkerMlw80Y1ai1jOYjnqaXrrMPBxW/VNJ1doc0j9LN'
b'R/TgTyIjSGGeVGS/h7qJ8Y7jHdfRI8xhPE1j48qL1bwmv4I5+Lcc9N0WpEvFhGqCBdJXVxEWWrMpXxq299lcYuKmZqeCUHfGtTvb'
b'82vdEJ9m/+sBO/m12A4lspKBKcPdOvKyLUbB/+NT1vUGT3/bm63OOmOyOUUNVoZ6QzzPbswAbi86GIyr/YZ3mlvomxnsXs2PYyRa'
b'3/HMn3YfV2gO8LCg78x4+P/7VEWJqtE24DqsHt5ugeKM9LyI/332d3/j2Yvo+RtdL6I6eE/NxxWwDNfD2KEkrL5IM0J9AnDHUn+j'
b'9sAiAqzK/DEAg1/VXgCNzeijWkcRZtGwMpR9HaxFMXupZFw26cW2lM260kBFycr25+nZZ6jn6c7peYc8zfaO7juiHVQMbk6GXGh/'
b'Wsevwn5emF1fg8U8M61mXexoELVdZn6YjUMOZiXpyNXK20d8mM7sumE0RAlGTnExd7MtZ2hUrIQUyym3K67wn6eroWFW/7DeTMm5'
b'Y+5IiDu0QU82zinotuVhvjuULdbI5heZTVj6h9MLE47U+rGS+2pGF3P36roPpYFNVtgX/6RlvX00fYioq+mZQk0+5o7dOEPpSQnW'
b'va1iqY+H+e7QwZJ1VvazWLt+Ot09NW6YdlF8v3JPV7N3RR2OJ+/Icf+6c5LY8QKVmxfarOZtKKuJa9PpPNpS9w7T/RPrH8jdf+mf'
b'o4Dj2AuGl6nyNVJoH00muwAr69mXK6wHvwEeZ3uH1XdEm+w+5O0NHZ7cD00d4k0s81EfgVHrTok4jW2ZBgtpCVZrms8AWAIxcIaS'
b'HHOOpfjfUA3AHUuuFTasZoqMVKNPp+NEgj0Xp/i/k4f5MJ1tstkYk1YiOzD5mGcAreAokgo2dDJK2zuqRSwziRuy7bq2hk75BUW+'
b'z/0szMRl06UmQTXKD9NxDKRCZp1Kv5ixfdwgH2djHWofxrR6f94gNd0b2vkietTdH/OwjBF3uhPCZIpRUIvU9CI/UDGnb5c2BI3i'
b'1Vntl9oDwCFceoe1BCXvr9EMgu6ZX2wx1WN6eARGngrZHFlG11PdbANsHV8orD2tPFecyQwZKkzYd07SYWzimT37i945KMjlFwC5'
b'sACIShe5OnzUBwA3UnpD3WnDzlgvUnqY7w2NLCnGmVqtpW38dD4sBI6ljDll3Qe9ooT/xl85llxH7FRMR0Atlt59Rz0DRC0TWDDW'
b'Ty8cUB8AvFjxHdV6xzP1C7+dhzMUalux7Iec2fklR2aZ2z5ghRmzGNkTeIaUH+ZDc6AHQD0sQ1RmuoP5MJ/nXMR648rFpvJBza/u'
b'hPS8KBv7xc+EF0TMsilo/JFQ5QZOOv6lYpQhp9kq8upVXLms7bb5dIuVRaA783p6tcBhojFDqjDF2wVxG3yOxd3Cdifc42DWtTUN'
b'rtGK5z6C0KM15WVKalFJD3hD+KNxtzUbPWHk1Y8xRmDZXrhCjXZXeciGgZulshsTR1eoVWmNxrGcRE9G1qlxAD5DUMo4Z5F0jH7A'
b'3QiRFhbkjN+nUp8e4hvsGYHSMFWXQgbDZkQ/Dw9xH8zAbZmVQREccGUYFfsRwhvsR7I+hLiHvXzgHfp1ArSHkCt9851pkSz8Dbs8'
b'9DCaodPK+5JBwwQ1uv+A4Yx2ApJPGO5oP9R5wFDUjN2q6aQtrDW+wnrfHf1n1/0ZAxDiwEzKBRzzKYZwQrnHIw/YG8Uf7sY6Tyhc'
b'd31YrIR1es0IvphwXGtaIRQc+Vo9bsDlEYbZz1Ymw/GzmR3loRvMYTyDw6muKFIYZgt+DqOyy7keEkqGqbUe+u5e6I5n+GOo4wuD'
b'UdgV4xnmOB664my7SUAP/TcwhQZx0CrDighY+OmEvmmp3fEqEG9rfO/Wx/pjGGVViEKdYrZjjid0g/HHF/Vg1vcj50M5P+NuiegN'
b'ZzxcjA8MkzMU33+BQvbIVMV6a22Pz+AW3XOi8OeYvRGXWG0sdGhc3l+7+zCeefLZovN4czn9Cka9ycTJ2hNLNcs8oe9Sp+85ARwe'
b'353cGRTjja0zwsN+AjlkIdyx7SNNZkRaz4rMwmyd1uw+0qPJsBLrD5/IHc7bIuWSLDEhpmgU8U8o3vhTYsI96v8Efli7hR4S8lra'
b'u421jyX+9lIeQXBWFmuYFsnwY0vIg35E8feFA76zYdyFe1yIWM72MIXX+fy6Ot3x/ko8oZxvt1vewNOld4j6+4F8plfRQuZYKi3j'
b'KxnAGV3eerxBns1pt92HCLR3BytlB2mWai0u7jNC4W/S38NRaeVSDu4TRsLbnd0woE+FeUDeHs9/chXoXCM9AvP1FO9alwzd6Z2k'
b'lex4FBY9+WE2rMQc5fjGqdh9yON0N6HihmnTPc/myVuZoFM3MYPluNXT49iqRt4l1xA/nc7MILa55y/Fd0ge5J7tDQwF6g+FE3ZR'
b'+2z20G2eFX8M44B4nM4RjWkGrJFsph/fIPfs+0jHy/vfZ7OWPChqPFf/8pOP9+Y4PnuY/0G0HXPfz+edj5OWngaMDHm0eHnI/90H'
b'x6/m/nZ3urvf/O/mOMM9FzVlpF+oHNfiLu51R6qPfbOvEXW3H2Yz+3yWPF6djmqViXbGztq0ph6QKcDbleAKK/7FzOQcSj/PV7+M'
b'Gl8DF/swgmkH8zgdHx7PDhFpOnMZLqQ5128O76Nr/Dum/XVvqPf07vSDB9h167pO1cOLZiVEZ6EICR2D1WQf3v7NVUr/Z5Ky3OT/'
b'bNIxoHWQPiclDpyYPh+muy7Z75iazmJ97FsSx7N5X1n+y0R6ZfkZcza2kLNT0h9dWbzezNtZUrc2j0cMxwfs+3WV32ZdwmfZnRAP'
b'YzNPkqyx2J/pcwBsdWjjL6OA79kH3S/hX5fv2TUMeOx0/p3Z2v7z3tDG9rDrSWuK82k+7+toL5vt27c7zXc4n3zL3+XLlR2thJ5h'
b'HeOJdv7cM0Rrgw4ennKlxHgAfsbwVtMdeX9M58N7H5NWduUV3khwuHg+/KG3F/8w3x3rfs4DgPsSGHyHvaArBkeOUG/b164TfyQ0'
b'ssJcgVGmrLzPZif1COXzRBF33RGfZrNBHpsYwQ5RiOmOeJydWA+ei9242RJG7pDn6awTIfcctULcU93HfJpPOh8mLTJJovmY+xr/'
b'93o+XeO8VthrkpAj7vfuj3Qe3p/OHMJpVLM46EWyq9dUSejJrMdU7WTF9VYqbHRprqFvTo8TAO60Jn2NKooP+jgfalGTWjhrGdUF'
b'Pc8vlekssKHJTD2shZUDalfx7YI9XsU4wEaIicWRAyreWrvuWLo2Oga/MiNN3XbOAeB+R7tjXdRHgEziA5Vy1tTap0/gqRN3UJt/'
b'0DxwOWXKQraa7OP809jZa2OF6WjWDvRTgKQmfSxRXZ0/HdQHAG8Z3VHPAO46vqNunep23N333HkjufO9Q/C0kQ+HhneMOQeJG3E9'
b'x1C9kN2xHtKrtDxUSR4KoGG6dVVwB3y69lAVfZh/r0u/g14dCO79CvwOBGxqGTIL9lqmXrMCA6fRlRnoZPZhRVtsq8f8ZxhQGIY6'
b'kdMcwR3eD8gbwx9d8XuNThuLO/8Ggx3DRXRZFSAaJ+Tdx+Bbl4XVcyDEbPHdVOfFLvod+BHC6engABvNqfsHmTBQVYsHacspt6fH'
b'8EdnJqhFVtQqapJ7/hXGxC1kROGthNVc4o78hKGOuiyIYwRmNXj1kDfGd+p4e3u5Lr72XtsJ9wHhQFT/Hddo6t2xB556qle8+sgP'
b'H0Kcu1uoP/rOSP+E4Y/GWdDFtYfRsHHDLzAOfPl35M2h+40b+sQijZO34tV1MVGHEsLery7lNB85NeOPZzlTfYQ4jeatZGzwLfY+'
b'PscQT0LJdsjIrXJA3hjOQXXYbHfkBwz/+DpuNvcv+u/j9ByH7e1vWHeruAvJb6XwQNLvDyf1ZVNtKeNYxdpFPKG4XQrOXQeoXWd7'
b'UWVcBPun8f7DfApz6F7gsLdHcaVDLxQbLJtjmqYIObbjtL6dpCiC0ldNTk7SLPJqkt3nXQX5iITLXcTsg5/X0sb9v7CQTn+bvR7L'
b'lvdsBVCHZyKUVJ1EHym9nbgm007YZWaMJey2unN4wxgmmpbqocxgsnYzATfnzfKbSTOD84vCmmNdQjyXpStX5r9sYSbhk6oWTKlk'
b'UnCZpGWKLAldSbV0v8CkMWGKV6bwKDY7h2pkKORUisH+Tu6W2CJOp5bjJKdTSz2VSziwZiScRkeB5dWtGXi3DScRTqtuwjavJnYt'
b'hfGyA6x+EUqlabI5drIVOWHKS8e+5ToYRxWL1Ey425PjrJSIxc9Xz/IWjcqqLL4eNiwvxQZut4uElb4wCqM1QmROWCXzivKgiv1m'
b'yVo2WTJ1DWYnqyeGyitaWrcbhIlxatVczDnX5V0CFgK9YLAHTc+iEHZSM2FRGclU7IY1UgnHUTUXoQlZcidhrFfn7qEuRnmMsZtQ'
b'pawaH7aMsrl84KhaRaq+bXfnIfeBOithGdVLKOIlCatdcTyIOh5dQuyMsoUi+5YwD/s7OPwbEwtju2hHJBz4EhLmWecS4sMTE38R'
b'L3gsYQ8syKGwrgZajd3YG58dX4ftqreQXFCU1dUtjK0nCnPT2Ad2lrRnwxSOWcJ9R7E1bwlF3ZugKoQ9ncXyncKc0mqcw46QvFsi'
b't6rVlbEHOJk2X7YO0xaxIYJkzXqa945NzZRv6tcpbVFhux2udcsFxFnANz3oIav47WnLWAvxEmuEdXIaSrChe4IFdNrYJiP5O8+M'
b'0a0tCONppBaFCZlI0d2tFwnziXkAUYo9bD+a/UFg8mNRYQtYXS//OHYQ3g67Tue5HxzrHR+BHHKh7d8cKGStdp9l7p7rYbDXKB3k'
b'1hqJyQ6TPUAoM+YxyprWHjMva9zftCU6cChMtezOUFjZrKjKPGbmJewj6VM1Wp9LGBX24pfGN09rRWFvYr+zCeow/pmpHBqydJIJ'
b'utRrQWJFVTVFw5+pu3tWrqr2a4yRrk5pdBwU2yOptX61fsNnVLldYG+ia9uR24pCJrFdHc3oIqYQB/zeoDiMswmxQure3JHeN/6h'
b'3NYL0ZI1zFTs4OXZQPIuHg05dDsH2G0Quo7qrupSB3EuDSjH8qP30BYREbtIzKzjveIwHPtMDOswhylv2ec8UXMZOrcTNmi5juME'
b'Y19EgMa3osN8rNMcKpG0GLUeZd8UYW6uqMLNFsUXqKjfvoUafocKU6L59yTEWtYlxi7M47rEyIHQophX5xayCF/CYhX6ugMr1pwK'
b'fnAm77u2iGed191cTESJee7V7kDclXZH8Him2+WlrJ8296VecCQp1Imz43KeFJx90gj69dd5xYQ2rMVsi5cww942XsW0RNDzSbWo'
b'mGpbpSM4NBny7yRMWNzmsMpjYs9a1viXRUlOOii+olrE33YxD7ZIPkT2DrIkBAobbFuRJEIHsCoZCcc04UxW9sDClQSNsdK/YwkH'
b'ktETKmE1LZLRXGxUHhuDpM/2RBTyvZqwry4JJKZlX84qtsl09cqiztGZDk5lqliDHYlxoWUzyOfVFImE3PQx4kBjDz87BSSOQ9qg'
b'Ot228lcnrsVFJfMhrxZNdAPmaapvXv54SOlYYwxc6mxY2GyvSm5TtTlijt/qwzTYYJkeA14Dw5bmEtO7Q+mM63Smm3qIw7/zTCm7'
b'4VQg4yxVTIl7X7256Ilr1pwKv3YhU1oiKT4oLmkPphtx0t/FJlSphy/xqGmJTTlSq6lC/U+tpgqurC8xSbaWuGfDYKu7XJjoyYT1'
b'ZOtgiQerxiUeqx0UXmUXucOfQSZEa0exxLMscW/r+XQbq8JkMqcvpHKJcSFmiSduNWsd1UkFTy3qz1THuj4vMf2gEAI32/eCEo+t'
b'mqplwmNonVs+oqXc4fOHMldXNtxeY6jNDmHwE64HLCKp1JPgVhv757TKOi/+nIZV3fc76fh31TvpZV7vlTle9l7xpefY3yYOplvx'
b'20zWe1+d0HCcmBgD4rgWCe64okVSQk91L7RQ5JfASsulx6/GXnU0W61Y4j1+icXJLrGRn5j1VtgRkyse6uNarhQbZxzF0K3LZQEm'
b'vigagCPmL7swprHswjb2ZlK5STUDnZ3I65dYeUeqLGn9sozzUJe6xjqs3OIW1ySqMqanf50aNNpgqaz2PynY+bjEM/Ulj3ZTSj5w'
b'aVezInEx2pqQHNdcWXJrLAkxz+uiXE4pW0WKwZabSUj6WSPfMWN0GpW6jFHTWJY8qnCC8i7dT2KotCObxYktbYebyasYqdTbbXw9'
b'fcXVueT42e2S0+Xfl3xYKaJZrqTPW5brsF6tJifb2ZJjcZQt542m59G3SumSx6qkZsprTssypvJf1MgK8l7MLJE8zybWvmGtCtbz'
b'sM5HPWNYtws1tV7i2OxnUb5ODBYCK0FIYtq99RJjhcwtX+cfE5/auLpqMVBzyVc+LhMReIRfMMxRWX91hP1XcarhCll/FkrjzNeP'
b'SuunVmjd1ytmD9xirxIfIY0tH7A0l5zVHdcnh2HVon2qtprPmlMCN+X6hDhv6uXGGPZXmQxU8zV6si5vrT/o/teyZ5g1LicJHv5a'
b'f0x7WC2CoK7FdRTy/s/6UGriV1cvRshZtZ+XPNZdy9ea+o8l47Tr0Qj5JG6lNxNX7Iy8jRF2aU327vFJ1plK+Yj7WzG52kJlYygZ'
b'caxWEtEK8yXO3TpMkDQymH+g0fvS918d0P/iFjP6SLEp2e1KCOg8WAlDi6b1nVHA+8qkYYUv+mAyasir2UXsZidKjENmPSEuxV2A'
b'wFug1xit6QKsU0vYFsd+2cJiNI2DugFVPxOHXDZjOM3avMVWYki2buhqKZm4RYtYSRyTtXOY9JhaHiybP1Q1HKc4BStDl7gYlyx7'
b'QkyLmJIfHHZ8XD0hyJQQt3gwZWeJoxXsMP29Z3uBODdqMiY3iltLW4wVdZELpk3bh7vcfo2kCrCYuCwxPWSlrpYjvVt4kOIqlUtS'
b'1p6tegc2M0+rlUddJVsS11m2eL0o1hhEXVcsG6BGWXapDhT9YqU6+DR9F2wNXUviFOxmnapwisX7Jo5slnYViXVjIBxMfDTWBub6'
b'M+a3yqxwse5mCtjvY4mhRWk14LJhmCWMddqbzS1pDHFt/QmzbuyGDD2KypQ1U1Dj8yWeuW5xSZvDEDqXLgY+X7fOrBLPmfdj469f'
b'dXl03q7KhVis/kE/EiiX2NLvVUvWdMXK7jcKAopjrCq5kbiGqyAN/2+NTjju8xYPI+ykOOWrjKonurYkhmE4d40WrmC1QGN1FdOd'
b'VBZCpbDoVXUxr1hVFMXWbEfi1XWDqwRGklZakKPFiFI633e3pikR72H2TT7ZodNUW664KFfFTeNJkcuiqgyj7O3ETtRrO5GHb6zN'
b'N/Ep19kQduI3d3BNu0/L8sfrcEhhrA0MFXxe50iP62yAbro6+5BSoayzK7Mf9ZJiDVvTI+pt1B+s+YdOT2v0x5QsebQkhQretjTr'
b'RlU7k1pVLMhku2HrktK1SCidVimoRiym97KJTJASat1ZRvgSlrQ6y8Di0IeZzM+ceWyx8g622PrQMGWPhHZL3GPaYjyAyGsltr0k'
b'xvLYlzThpJlLjCdVNy2Jgw7zygJ/2fr6LWOYH1NinBd9i834qDIismrMGESEHlC3uJXatrjYg2TrrWLvlEslX+IgtYDiMdePYVGU'
b'/UFmH+3BKpVqW2rM0WWq3V+Oq/BIjywhbq6yhH214LDmsKYGM+e+WfsSieNYJ2JjSSjFtMuswSCtr27UxCbN0lgkjmN3esE60WFG'
b'5TynxQ8WpUgv6sxpR4g4LGM3U4x1y5aWLkKqtniZ6X2wOgG2Qam2Q0U0Z0zm2WqlGVqENCWL/6htS886xdm2Bap4usRtCWH0bvIx'
b'aHDSjsikyR7YW4z/9SXOMV5daKZK3/lTmtnkJq1jcYPS7svrbUBZ0BulVymVeEnXYEpb2W8Uq9jqXvkGipGLkY0D5+n6KkwFHevT'
b'tiYbjJ8WOokcwlwc1MuWWktTIK0FBtUxj1UhWEa15Uh1fq1z2L7pWuej1rWgme+R9x6y/tHatdPiTdqH9PSvNlEhX3sZenzb0tiv'
b'9k6wVNamgCacriMFC2GJa7JfrgPIHB186Ebtm+JOOkKVlw6lHMmYonSWsMXYqCsZJuuKURduJpoFu6JNGnh8SNp0FWPX46G6Uq55'
b'jlj+mUl1qFMYkwmzErWqSP8Tk6W3NLW5pFmLH0fCm+xzdBXgtMuXrGgt8jYsNptMmFkUDJ2sC2sk6TFlNSlkohBEViQmUpVQz8+5'
b'p9PtkyQc8ZoOLZFHC0thq3QfE9LzSGGN+pJZYaDejKxwWksjE0r5LOIp2n89m6skc+VJezchO69QmO1+pxBKCP9QEn3KxqSbUULY'
b'pM1GmpLNNcDUSi0jCbGEu4QrEY1Cpn1gZGAjhD2bjFdDsm77LFOjzaxP48VivKGSMQ3tpdpYuemzEubwahiLqOvmkpCr2YRJdlrG'
b'Qk3QHSwchIN3XMIxmgmtf1xm5XyCEUrhnOYrlDArvkWhNW0qbMZODVeqs9VMUgjbZTYTGgMPTn8Sw5uQsfS6hFYORlmxl84yWWaG'
b'UAil21aMhPMS2uJgdutk925OZ+R2CaG0Md1RQuOyVb8puumYuyt73mh5m4hsuQs3PWGBuvtiX+b1tXF+QQ9qHMb8jLz5brGtFOjD'
b'2u8XCS5tQQmHZeOTOhbncYkWe7SEevHJQrO0MGOxpnrik03TwjJ0t5YtZMiM1QAh1U1bm/Hc0+hgR9/CElleQ+GIxtxndHhRtK25'
b'1osjtidsMxNazE0Er5NKClfsvBhmSZhgsjFi2wyMcjhrE5jyZEKmgkpoOotuQW78F7nIqs1mmmdldI2LJrZxcWfyu2KxJ+n3vI1C'
b'55dhDWkrmxga+5yxKFgbls8nYkOofUmlBUHmmckYcBsiZY6b7BCa70tEXf0S1a54Z9+91ch+WOiuZr55MN+7hDjgq4Rx8UAyaSda'
b'xV9oi6Kawsg0Lwn7F59tYBxUDSdDmluo7g8SrqtWhlZTDeFcq0y8tX2azBp/VnEwYiEpwRc38byENemv9N7Xi2Dj7DJUI0oF4noe'
b'xWBZPDAXIyqfvIrrEjjBDgD+biqzYn3M1a7W0lgxRh8VU1Us8MEX3hgyfanFdcibTVa5EHyemS4ZNSTJLIwj2taiYCA+brqYXBOW'
b'OkW4b68lQv6JlwiU+1ZvcAHVKJl5JbS86KmNCmv3LYokjqdspEs/w0E6tLyKziHJkpIJVNqxCY6hH60UAaySundKC6tAJ5kT2zZa'
b'TtpT5Btpe0vCGBZtc4zZNLigEHJXTLSvxgQ6D3B4TYU/Z4x9HSeRCXE4TVgu19dZBH1z8nxajj2JKg9/mUxlU4ZDTck8svAqx9hH'
b'G1Xwl9wk+SIrZ1j3pWC2Xo6divjpki0Kch6egZc9Mxaty4TJAC6ZkQHoOIZJozO6Vjvs1mleV7JCtGuMxz5D1xJiUaR9a+Bk08HN'
b'3mdj3zn0UEQ24K6mM7NDTEp9lYDY2syy0BVpZw6+RT94XSZSkb64eet1/2JRTt21fRrvEIUkC6T69WZEdd/+fSh1Crd/i5fuweBi'
b'lJ5g+ZLSHdS2RCxF6ZJ1OTkrq3XDnowbmiVbShuxW4criWEcaUjRIlxUsOLgtvrDfdy66XeM93LlqlNTssIL6nfsw2mZ+MFK9vk6'
b'ZpcGm4OcKPbF5S+njs60lBUDpBQPuAKDgxGYq2cB7Cy90ZSti6dkDGeazPh0WPTfmBmkSgJTaVT0z7vATrlVzS5K/6DaJbplN7nA'
b'7LrEyU3V28V62qbpNLBC6y7UTpEVc6zjT6Y4q9JavF9R3r1QFz8qG/U18aOy8+IlZBthCpf2QyZX5gBOMbGW5baTkGlWFOLQ2pSx'
b'9Bsoq4mV6+MS5qr8J8b89/QsrzczpUpKV49FqKKLsjasbhGB9K3JGHNLSH/JTDit0fym1u3W4bFdIt6IFPFIVdk8SdyY9mX9Ei1i'
b'Dc0SbzZM3mz05q9+KDrBMlkRmFXRF/8BhbjSTIr3YQBiteQJxaqRbKWjJqV5LmnZMpxQ3O7MbcBtVLaUbn6TwvoxVEbxyf9AP1+x'
b'nF8J++C6obSZ76fxk01GPem5Z1ZJXVIqyNOks61eJoGObd5n9Fg2y1STdPRoCKNbUKrRnIftxZfA0z70S9qlqkq6SH/54QarMLN6'
b'A5jfjcK1/CgdaXv66A2m+hwZmhvb0ZeUAmfSbn6+zMSDzMwdSnECbpob6i9zS62tc2Gf+1RN2uLy+RYlVS7Z4oJiBc2QKMzltKe0'
b'8mg3qVV9kZTGnL1RudlxbAqn1qTWUxqGrWFWMuXKAuSkzFDzX0qqzSapXX8kKcKNKiWJJfUj5CXFG5AM+oP5KAv1j5K7vW3cJXU9'
b'QYWdPF6LlC3uX0a71qQzW8RHLwDHadQvIzfcJjMaZFuwF1Pb5SBn5oWNxeJYjYJZTCPtO9OHktYqwPxhvxYarK25xMYl9GBzHWGZ'
b'2dFETyerMSXF/jLeFOWuRFvgzBrfewHaPdVMJaamay/hxwTbYWWZ7s3Uce0bM87G2s5YyqLpLkxFWRwckpZqUpyEYx0I0F2anQfN'
b'FIQlXLIwLk7uqW4mrDxezEzWWDZtSu+wzzw6YJplhy5PbqD/macbA8QpXCTXTLdSwowlNDbZPvpU2NF9kVFZkz+zSwtT2y5h07mO'
b'7b6OQXoBexVlC/SLUC/h7HldC2lfIHSCdl0gqddrehrNyFhCWPcPmahKikulvnhXIjM0JUz7BlB0ukp7xk049z3X5WamEDt2c4KQ'
b'5chq63hR7xuxy75gRlux6ATvzsGuPNTIOfS6UOmelzDo7l7X8dDtF7g3pfqr8Zo9/AhG52hCJd6RquXqrsYIbNfuI41Jml+9dKHl'
b'tiW1dDM58XPSuqH+WeKXlJ1JTWqOF3FcTzq+GXxmFOdivma/oSVVGKXLiKpJDNeFxeuXkNelhPanRNiB/9JJ2ME+7hcXNj6/CZfy'
b'1ZWry57dI8j6/BLSmyNhNr4QHmWVFCQtK6N6LiHOKWbG8Ra0U72bIo7FR2oQSyPmH6+VGZakEFm/UpTdgTorCWl6K/uFZJaO6afX'
b'3q+AJ8O9US+PnSdtrGpCxXTDUMeiXVQ6ZhfBD+/TMrZ0VLKwUcqUnXGRi+BuxWshuUg3HklVKZNs6qUEx9DHqifGe8MKZj3xsL4n'
b'rGStisRm+fLCJgfB9CTGkNhMgxKzMolCxV+Rx+JooA+YYRnmGFbL9l7kCG0aU8Ymx2WWBevvONLC2pQxc0zZm9uVIgZmJgyJgbnP'
b'xUnLggVaF2yqSk/z7vXK7BvW1sKSMQ4W0cVRRWfFbrGjg0LYM71YIXG25EA5MXAS4r30ZM3eKewiquHLwoWTdpdWMixwNjuhxEtI'
b'vVnCbI0xaTVCfev849j49ocozCyAobBaFgSfHSp4Ev8KCzZ391tcKkGtY9kUqy9hyGTVYmnROl0lTHQBU1isrwPfXIvMYsxq7Lve'
b'B4SBmVdZLqo6NrVGs0+JndzrllXmGFCY8iVk+yod93jFtV1EF3NEE1rKiz46LJkuSoxoAQcJMbIuoZUUT/GfmNo8x14KUuDZO4uM'
b'Gqa6csllLtjEw3OV1VPWxzCZZZJrvWbeK1lcrcamQSFmmczqHVS3jf+p9B23WN0ytUykrFnTQdXeZ9sVUCJsrRuBYdL+KTVfND7Q'
b'mqZ2Gna1EahQ2JmVQWEsqxZ9qAA7c6OSh/biSwqsA5Rw2AHE4tNWoQU3WgPN+AxY1kMblcSANZf5VdsZxJ6oU2NVvS2CGqtBS/2q'
b'qSwxWKkY9JGrjG0yYGtSBR5WcRu2k+WQ7lNBRWxDEWwlCpqL30rbspmPgTEuVbbRH8RDULWJS4+ntHZl06n0Ka7UeW6LFJV5NqUh'
b'hrrEWJqtmrjDYoy7DK6YW33yJClxg+AoUbYA19cKqU7ud+ydZmIc0etPFmr+CrhQbIq7Kgo628wyDjOUgvslF0cjs3bWqSCMlsf6'
b'i6w3nhf0CkxJvP9g6nnuwVAULzFpFpc4mPNPPyb0up86hb7FfZSxfnr7azTMAtE2itbG8q8kDitRSeX4Yb8/6IyK1E2Wuo85rtJm'
b'S1ijOO9vztoM0c3y0zSr6DJpiWswD9T9fYtR3PLzWqxvCZWPpY9u+U9aC5n0gVa9Wq10xKRcuZKmXb1acguWsRlyafGS9lVLmlLb'
b'BaZ4zWuFBvOSSVpUOAkpLvGyK535G2yTjFUDJNtIzUB13ZaxpVBLF484TIlUrq0T+qrgXSUy3GUMPpt0daGRlM0UljSvfg+saMDC'
b'bxYVxhuPu1hqdEXDmeMBvTpfVcA8+FjSyTTrsSuGlebA8GqwuNeqcpzKsk6iGu2XmIQfJm5pJSCzE3dhzc0f8rKOvRlkmQ16xVhT'
b'g//lS9wyn1nilfAYSlcuTpOYpHf9Eg8Rz0tcwwJhBoyYRocKfWLaYlpXw8TVQpBKHi6KmdFXxRvuS9q2tKwMadY9sD8TVhAvp7iQ'
b'rR6RoX2J584CT/RoVUuPhgKeL2kpStQmfWpcycqNXkjlc2lxrjRjSpVHbied5W7TIZEVD0yWRl63HIdp3fK5X3XjGSSODHU/bPl6'
b'jqZfiMfoua0ERBVxZJ4CPP+yBXH0OtIU05XyX9P65nzTuP6TXilszJXnzu/Cqg2IE2MvZe6P21krpM9FBWbsFULDrGqF4BXE/CVm'
b'yYaJ0/qVXGZ5KD1f5aCrcCnuhMdORdXyF0yqd2pS28dc6432m5Z1shazJg0hbantY+6WIspUVtiPmi9h2WX3o+zKxKjKD+6ratnZ'
b'EhoTtAmtcouE6PgidpCMlVU5GVYNyrTm8cIcga9C3pKC5a/Q+WNde5dcC0nybL2FJWdUZZq8wZjMX3JLNOtqbV6+5Ow1bjmwKZj/'
b'0eTJkjEoT1dudlQW1lw5s71+PQ/XS1vyOdolDzxtecPRK9DTlzwqAVRy5jyYnGqNGAkop+YVt7wymrTkZe6/S105inp/qM1RvXBY'
b'u7DFda1ZKPu9qpcyLMM3M2y/5EW5HSxE6OXrr7IYeMFgE/R2PQ1Xtslxju685LB60+ktMAHhemtpJXjw7QTjqbS31kpeGciwdUe5'
b'5MNyH/m1ctyZ9Nw6Fk4QkeQ6ITsPN8tQzPwOuV5ynMV6fBo3ejlWxE+2F7KssC6urdJDFuCxSRtraoZpHCw2CCzaskW5S/oClV8m'
b'uVlmEkWFnv4X17bVa0vW6BVQFGLuitlJnffFgMS6bCnrrEpTkKK2VUqIUYXjwmjrb0DGjhWSLfoXcgfgMuLfGMMczZJheUfJgh0F'
b'zItlGI1qX7BfQVFhKFEeFVOZepEri2FkxT23rDOTPTKaYOcCK0dGykygKOsTm4yFgZSZZwV7j26FsqquVkY+pZXMiJLirJp9zU+V'
b'7P5c3MVeIc44LiG2f8RnzPu5C5WlVzbqiPWTad40ZVFcL4vF4nz5cY58veiGRcLilf2JSLNMydgnIUvPMymA2awo7YVhXUOUDNUu'
b'1pyp3J3Kqom0WDh49wcGrEjSsy4KSTGtGj1ObJfRgKOV5kUVy+DcNDjJaiQqy57sVDDF3Fh3lHu8VB++nrpZK2BKbrUc6qMsFB4B'
b'logmZV2FL7R7+jrfCWBMPBwKxX9c6r4ILtQ0ZFzaKpbkYu1hc/r9CPhYvGPUa2D2y0iayjMlK87sFy793fYj2gpf6+UwGUHSvKLk'
b'kiZl9vPljIu6pkFna/Ye8Y32ULL+bfIhi57b2NSNWQRneo6XtHUbS1OvXo+gG43fEvpfvKSqga5idOjpi3QD61s6M8MBq/AwVlHM'
b'T6tEYmTfzlUz7BjVnPT390sMy5bpqDR4cerFL3BYzM2qonCmbXTVzSe7HvsqerPiY64K7vkUWrvEYpkwcZ8XnUeNZY+GQde/eEvo'
b'SzfxTFv3zXOucis2pKyX1H65pKbCi2/HzFTWgYxFSzBpA7RFn5IXUxQ5gmDBmWWAzbpUCsbst7DYXTJVgZoWY8yYRgQnaZzKZaPU'
b'IhKTsYduBgfN67CYchQloGHYmMu3zseqfCouLR74VpukJ+hMdG4iuviiLurbYmHK8H41dCusnxtiuL4/jqqSlloT4/V6ofHsD9d2'
b'QSWD2Ik5KLKbel/KrWLbyqGmOJuBa1+f1ZWmHPWVnq26aZUTh1WhL0mid0NCyw8biupDd1A5cV+saxTiZ0wT9jVyKoag6XFY/F/C'
b'JOY6uWPGZsEopItmqS6TkPoW8lCUsBhTxzQvDKOhVNCXW6Ko6rcsYV9sU5YIVCwvql7kGFX80hImu0GqKFMY4KRfzao8JMTwacK8'
b'KCrof+ReIC16nUsxDiJ5V+pRT9eCZzUmG+jCjAuXLCblMo1hLdQ5l4lxTPcIybLqTUYjSnUNdqsncQk0ux/KtMQxk/IvU6ptt6St'
b'lnWV4Hk2ANPbjWhtlmzviNmjrGc0Njq6ijeNEt+DSeu6pRkbCypLZj11CF/MdfjecUlLvHj1mhJcdVxW80Uk9SGY6zozJ7CI+ZgT'
b'CKGiPpKpLkgyeUbMu1p5qSgDntSAJddLikU1JCVfUF8I2O00fWm4F4v+mVRps5Ja+dg037QeltkM1v7apFR4JTQTnj9gqDSWLyaM'
b'xTrFV5DoXqiKWdaL8Q6GVpE0WAGe6O5oWxjdXbR6J0oH1UL7uMsQ5jIYodgyaG2LJvO4tYIs2EAZ+aq0JNvKNdfipV+Ri3dA/a9r'
b'7ZfcjdJhZnODc+tkyycc0+4v7bvCsBStuGG5/Ny2bbLOgEdB7IsCkpO15wNbmF30OnTH8vZcCTpDljXTEip13boq8bsYDjq5AUyr'
b'IM0C3jtp9wsdBnHTAnVRLbM/B862fAnJUSISBaN4YEc30l+yoVtZVagU4uNEa/OGI0aXPKUzsheAGreJ3mw1blPbl/JFfUIhbgWq'
b'JKWqeNmkzDDnb+eqw6m8/hjznZnBKOkizhvKfi16BDMP8kJo+L5VUvXT3dLe1hpnXt/1DOxWqmcYUOQ3SxB94H1JQ9iMGrB9xn5e'
b'S0aVtPYlLJbgqPZ1gY2gKc2thi3tQ9nhlC7WWL3cpP6DbJfXR9/t8nBa001FaV3cEkV+f/01tnywlFSTVjWpLzyEx/66UEuzvm7B'
b'uT4uYSbxAyuajB/chGP3O83tmj7IjY8VE0JcrXSpFdS1jLrluUoIM5oynJSLxEphexjBVWtjQdJw4oqpRYGQsoTVGkKQSirnPR03'
b'P6/Hqnf+V5/FwOi1+iwu23dJxYxDb7RtVElpX1pbx7BIKiQVT4MiVpYVrhaQU5XHVKl51O1+kVFJYVmpd2Ve0jLW2GxGGqV4w9RA'
b'pKpbHo6kMpUkTWaTCyEoBU40KXPuppexy/bQryirFWbhp2mmXpfdi5Y9HaGgLm68aRGPwQD4tKos5g/GbLyxJi6X2IrLB8mYWlSJ'
b'Y2XFkpUnDqmqKrKNbGfYrEZKcUJcjgThUTwWqQpjs1ZoIhNmdzamW2/Gvpt2FduXZMlN06qTZE8a12zm+l9NnlTdY3ub926TOzBO'
b'UT/bY/PIr1aeNJlBY3RLFEO/tvowGl6LzowtnvB+ygIxHiZJVessiLq43AiB1amq46BmU1sMbYVnwRLbXq6KPVrFnfwntjpkY1qE'
b'g/qJJapRWlSJTCmpisuWtpHXw7GYoa73gSNNxf1dGcWLmY0JG1JETbwaVzLhiG5pe6mpmk0kcVjuGh6NI+4dWNsYq51aHeHarcyg'
b'Xc3NuP7z+ro4d+QL4uedlq1gYl21Jg62XZjZie2/lgirB/bK4cspS1ws1MJ1NizIwXWGM9gekOI0VWdGcVjXHG2fafEukiLFNuIl'
b'FseIxMHYULni2Vlnr3gTBnF5tRXki7v9r6RlhQ4taKRGqjHuTTfj2syS1t1eda62LkN9I8VYU1g0Mb6aknaxA1M5gKqXdvNR+mHU'
b'fJTklELmCU8uXklpre0Liy/Oxg5WRm1pNxM4yRF7IZC+QWMZy/yShraE61XyEWLp1v8U1ki9uqIGJpOb1MgW9SOMLVg+zS2KReof'
b'ZXEx+jF9UdXVeAf01GxmKOp0aUlD2akNMPao6vH4m2vVUypGQR3MJa4+F1NRR8X1aNU0Ky+WdKjuU1JbmKbwii5Dp5EpzBLKT2NC'
b'896QRFo0vPnid5Rshdh4sqdNT5oiez3RCA0rDV3SYmYsE5KtfGuKPqVN4yJiP68tLGYzk2TSPq5YT7uCCaQtCtZwVdLRZWySUWP5'
b'4RN9kS2aMc/O4/lLWuayeUtexLfTSrrFZXuR4SY9gJy12HNzhySZVr1inbH+Jc07Aopb5hKXVSLLpO82LzG0mxV0pQm/A5gwxuoK'
b'0fZc1vulDj92GHo5UGloZbnGWO5IsplNBY3bRhwhFEeryDEtP27aibpfEA03RVUkbm19ji7SzGriYjXykuZWx5baihrc/j3Eda8U'
b'y+mTVAzvFLK8qm6I2HYBL3SkvI2NUq7KTXp59k8Zq4A60wFpXjqm6warm2cYGz/1enVQxNc7wrFxvX+SF+54NbP816dt1RiP9GmX'
b'p87EinBIvFYyWTJiWGujrwQDk9KYkrT0vRA7G9Zsh8qyXpkdoVgCl6e1nhVfcNBWJNFcusiFcUOIf6uo5rGtDaYruqmizvw53J55'
b'mGNTTUf39q4q0aWrMad1RjENRQFkGWHVFAJKm9I0qvImls8lF9pk+HmvLpoYlVfQ4517kcheIUsu8iRlGi1F49CkDNYOZ26LINOs'
b'Ufq2elrlumWVRyFlVohQWEeA84iNYhZnkWSq+pPMakd0tuO8fQ1xvfZLxjiWZHlXTGd2CCSRI822XbNC1f3F/WlVESxtUftfpn+2'
b'ZpV8itd3ud+LeTWyujcxIyVTp5Hak1mCnhjXL8xWWHObfOIkqmRuiRXz0FKaSulj5N2KyIKyEJsKp1KzfGqW/XSRF0Ty5Np3phA3'
b'qFWRMV5kVUOVurJ1cqF36RJKBTDhnKu+CMbvtAqtPtsu5KNy3EzY1iNJl8n6Q21RRhTrWqdUTAhzt1o81qx0XU/vsmgtWQaF3cU1'
b'Lh5Mq0Njq9Qmpy5vA8uaZZ1Ww/VpI8eqbmIklW0ciIk/tKr5VN6drC43pmklXVVMMFlVNLx7VyHaZN6YPobRERZlH1EBFQPsKljr'
b'opJlAx2WN9UtY/Y6ZasPcVH75alufTRP5pJlEZ1C1q1Mt6geHyuNzKS5WfmVZLLBFI1XuTk/SRQ1IsvfVkEeZYP9MspKVNTUxhBE'
b'Vfy87T/LtCe1ow/XE08m1rDlhlGs6NcOUrMyfdJCyHpVU/ldKtOY7RLqmzDF0W4evmkcF+R04/VgPkwJU1zCZgctP1QKos8jgc5a'
b'pCLXz3JeiDnj+s5Z/uKqPKVNF8A4l4qy6cdN1zJRIzG+WgtMSkj7ZgmtNJGrTJzDLI0aeyQZOAJDDRRapRcXKRto65FasTQYCYco'
b'Eyhcm4E+5qK+K3Sq7Ko8Hq4SjqsATy3Ysoo8cb2v0l3+YAa56WkN1jW0WDKz9hwUaStNZm7GoI7DVVb/kq2ekNkomXmswP4vXMm4'
b'a1LZRw2zYiQzP6mOpE7iU+bTztm3jBFgyawqksfZxE+JL+PMqVuGk0LHXjcuVFX+MW3vJfIdq7VTNeDQOLqWyz5FK6vLErOE0tfJ'
b'Sr3fZPsADkyNT6rZjEuWWONlMiu9l1pOdZ+5cUZtagc/+RIH76VVxM1sT9zhLybHpHUZsD44iD4YekneV1VVl2BVTlrteuKhEIeK'
b'9ru5+rIKEKadN4GRpSVsOgn+0B3UpUJQiENEZ9BczVE0cFRb2qWZhUHhzLaI2Sm5r3rDbn+anWF2bWHhCRHEVFV0361fSE5cCsWl'
b'Y7WAzIWPCiUzr6ib35lSvFPuIlYjx7DeJQPYxvNFT920BUAp2ygvqVG98hFwKOrBRFheL2Faz9XSGkpeqKBTOCm1tO7a/2qUdpKa'
b'X0OvNbAf6x+G6ObYb7Azsi7hymvWa80MukDIjNS0hUn0o1SOjINCRCEh6hxgcf6ejaMr6EvNYenGEg5p1byXYryEs9rIwgrC/UTJ'
b'LjDGM/bH79QfuErmoqfj0sGtolpIubL7Fqq+kpd4Wo0+VWQRWWfG+ylIs5VMwQyTqUCDEQcazlxObRUNyms3dQONxcokGn8GHHiL'
b'GI+6ZDkVu1lWQQ6JvcSWzTSmefXEZfmL4nVGz2TdYzMVk7lS2HdH2fqXzBrMscSpqm9g2U2cyAb4UtNAfajV2In0wQwgxvLVAKrb'
b'uHA1gBrsYEUZVLi52wyqEk3pxaFsmVRCnbEr/butQhqxj5S+m1aSDCqasBZ7RHGn7KHMMNv9KZmEaWMXD6gaSuWyAMaquJa0tG5S'
b'qvX7CbASdFUGhn/SbrTIVLlpPamipTUMljZFq4+lbjFXTn4XH8nyqGz/kEmNjoc6XzTPne4VIx+Uo9eUVHplYCYoxaeyH1fZTsuy'
b'nIJVkZJw+TLpCaRYhOzLa8Ra2D6XRwrvqpofiKdgE6VPM604L8pnHDRpORzFtbeIpFlxvTxpsKznDqXgGN55XiQJ2Z40FtcU42uL'
b'sHzN7U9yh2XsDbq1LZJG8VxcV+LEaUtKr300admevjLEolCWuKeyxRN688LAq+wbZM5kvkXxItRt/0CP2S7OnJcjzcTbuUjG0nRh'
b'x7ndp/NC7qVs52m0+gh7arXtoeeT1G778XDT8SSSOLe2kUtjFZHEODLMIUpxqWl5VWsvY4sDLIdsYtZ+b2zyIS8xTFTzrpeuSNw0'
b'MQynFabpJBHMeYv7onJkhpyoo8RlWU2zlDgHe+6q2p+xQaCzrZ9D2pUtnkYaTHG7ekWI5jOvn7MjpYWUg0UdZJnNhzst7u+76NDo'
b'Z27XTyej9lxfZrWNK+IDNR+xjsf9ZVguvlZIrVYgrafoa32wR05fCzWHlQFIpkxL5jFx3RS1WD9txwjzzkWs2QKjJrxSGvHV6mZe'
b'r6rlWx765QJPOqz72OIQN/s6lLG6PNIMEPdLnC3tkuLFOc4bzOhUm2oXzUcosRHlSjMY5tAkM2dUizdu/xat0ELi0OTKUsw22oah'
b'GzjZ+1dukpFSSRyV1irxqhsf6uVuT2Jx/MWeTrHedZWnamGoE4j5upUWbC9K4hznFsexD8QeunxLPBBznvMS67A28QqABnqXZBvo'
b'VB1zeapZBjNWzId8MfOS9pkXCfOuTWp06FGDsrKBuu8R5l8NuxxwpNUlLVENxVjju+go1VlXHPjqrMvw9Lrekog4lVTUd+dVWNlJ'
b'V15IOV7XqhkJM5gHRVfyJG8LXUvWNGH3gR0mszpiXecsBlIBYN7KAQsZOC5n00mkRJBJXDZmXxW8XUxPUkpYT7llnT0LREb8pbuY'
b'bYIXatSjps80ExmdoWlC+gvQO00TIo8ACQLV1sOqpE3GlD21WU7pIqVN1pkjyT1h5Z8q2NKXoXQEy5P5/2ydV5LlOoxEN1T9gt7s'
b'f2PDNIBuzMxfx2mVrgxFgiSQuQ+Dtmr53deTqVzzcJmU4ltQvIXgss3cYQ/AshuKWpYzVFzKGuVZE6vgq3Jyty2zCwWHFrhKwxaF'
b'uy57rNyTpAYrJXL2jXMg+S+wdnEW1fWrRljEBdp6Jh60aCSeWkVG9SYS42P36YXowzgCA2AL0iwsJy5OJCpEZLscwIjxko2Rh2SM'
b'RKghkb2eiBt6QO0o5iOu0j3cVJjxrRCzWyb+fu5aUpF5hsrmJi5S5n6f2Ov1VcsM16QlAW5uYY8eJ3lPbUmwnlZ4oOgiLo0zIYH4'
b'ntc2bRBjJH0dgUJmbG9JsuXQDpbLQKCtcW0BitZVS1gL+/CN07IDmyaNuAt7+1SMPcjwtcjI5PM+OkGz+dELpLBEh9X+syh4G3Qu'
b'hqxnM3w7QRszhzHFW7JZWljM7erxEG1NKTIZszcFXtoRAl69saPGun9MAJYLlyVWXYqK3IAPhiM9ejS/8WEOacSyAiQ+3JjH+9tH'
b'8XfgFXjHL1rWEU1gyaxmMeVWFXsb+c3avgXukLpRQ4Q0x4wzL1aPULHzNSRdNaUUhCenP9tqEBB18z7tVe3Ckv8TLxoGAkWyA7tw'
b'lh46yOtNqBNv5hMIK1YGfh3I3MLXqRXEynUgvtoO2uhfSo2OqTtMEL4S0S5M6DyBT5fCbaEEQtIhGWk+X0bQxM0S1cj5V3oV8Qun'
b'l/G86iGh+N0g7mZpaHtpA6POyvicxEpFlJp306YbH8nrua9x1/YYcC29hsg3GqAx6ox9NDJghVn3tKwUPrY+L+J2pdjboHQo8Qkq'
b'561uWew3IkpwAbhbspdYeg/ncPH4WC37KNoAnpBTDlxuqA68G5ZcNpYotxQegBfyt4yVGP8mvohk2s7r1udE3FoN7Onz4cp9+1pP'
b'0jl3NjXrDyHOW50rK9i4GVIWJWbOF2lX3jy0lJHUTL32zQLtnZhlscRd5bYQG0darqNznC7prBG0T4/gFGeR7i9dGY8UVwbVhrjV'
b'yZV0K8kMfmQUgmWZiEpGoZmCPG/mMQyM/id0Z95bY6C6VIZxrJryoksJiCNSlWHNwh73lR4wvuUXkC1ra6NlGL84RR0M+rEu3X8c'
b'Pa3T0rgUz9nu4vaqpKZOoUhxVzdQQgEP+H0JzX1G17SHJ2mTo+uCuYTWZEC7BGxJPyXzYhXyRc3M0xJfDoKLqbsz5NAhquqj+/Gb'
b'5E1WdtDC6luZELGYGoPivapQn7i2/eEdajTMYI5HMvyTlDNa43tS1y9n9xv3CNGNoPPDU34mfMGHjRgvGN3bCXw11SK2XNfgymYz'
b'Pi7OI2Z+n+ipoSSEvbqqJnWcnEy8xk58rEaEOJ6Gm2iuG9aJgW/hcIhU9BdORptfbbBzRT9mtXZ6AlV2DZwhKNMfn957NGPo2xt2'
b'fFysPGM4RMn84idysGZV3Vv2ppp+9COogHGvAxuy7KOqzB+gQFOlzKwebbnnQmZDjV6xcI2Jp659R2/ODSphJM5Fj4sSPHfy2NyJ'
b'IWsdZqwwfj3ajmTfP92hISS9K46+dVVH2CFoxaMHs6k5ZC19kTw35s/CL47huMwrmaPacmBrtFmsRe3TvhrFyTfEsmIi7g4xEJ3y'
b'zPhMq2s9iZGRa1w160MgsLBJq6+3WEgM9HRld3G47BFM7MZKagYTV7M+4iphd6qCS39d4dWoTuMqSElOXCLpq3RrZrE6aBeHx5Cd'
b'qImlDg+8rYqGcqbL3EKERjsiRVIuGChiyljsXfYXXcmCkAHd4Xo1Q7T30I4xvE8jzmstjy5bswUEi0ebQwg4O1fmJa+jL2nSlKcJ'
b'7u47adjaH4qkkb1yTUdxeA2PxDgUmsOKeHf3nAJ0dAboyNBXtfmSt+cVhUVV0jchE0XE1CPoxvUwFH/x0IxjXxNmOfKkTcKIsP3N'
b'o4do9SAF2s/2sdiNj8D/zZu2Qvy5El5mLQMu+eeAbipmMsRv2tcivVTIZ+DfPUfgvv8VvdFiMU8p3DoCHZ7qID1vTpuEIZn9Jr1Y'
b'sMKcprScnKGRdk+A4gVTyorfDWgvid8Aw+VZpvsoTZ64K+wH7vIZ4+SRMon/LD9XP3o9R4Ds8ckJ6P0mcyqtCuw5wuvV8xffpERf'
b'AmeEI29mqIQV08r13c2muiGnA87DXDSklf7E5gaQ5K1Q9Tip0YAP+IXPs3qSPSrrHdDRvQ537JioozDOkfJRk+NsH5tTwpi/d5tE'
b'vB63O1KuegWgbwZ9a/ShiENlHYEFSy1vw9lQsr2kTb0AsSrIZqfxlNKyUJ6ouidiFg0Yq+1CLL5wisxNWXVpglwiE73bcvN9KjC6'
b'lbuwiZFnkPjOlKxXgtOlwtpO5wi5bpFOK+ezwNM/eDTTI9yaiZK2cJmA5qZvrxctpxFPaZyAqj4fKvtteL31crCaiQcjAxnIKdcB'
b'SWVth0fMm3ooV4bYC53AQwYDF2rosi5YzIRTxsrlDrGCTWpB2TmCnonL0XB/rezDI2ioUl8ZgzmggTfzTuwQD1j2QoPJ3lxLgGDh'
b'uznpDKNL8AJP3Wyz3ZkWA+oKwNQFX9XCx7A0JUZKwZ2xpT/Gcu4tpGCHKcJlrXNCGHf5FC+0ZVE9J0bOeSHexWeGbd/1dWAVuOo6'
b'kF44Eq+4vD79RJjn3jlaQQT3jrMTU2tEOLJJqGDEZl25NSQFcNljsjOjEqIKq/FYV9MWD61Q5ciGV1Mn55B4N805mXi/r69WQLg5'
b'yd1uJO9LCEej1iUMTJuHMeQvdP+zYeekmcHWphKrgmc0+MHdSn13bafbSqMSNPF9jfvkd6cke6xd9hO2L2XbTwZyMvuc+PqxWelf'
b'rNLYQRfy5kjFH8Kb1jJEnohjK20XEEO9aEn2M8AszZNewEF6iNKrsUnGaB3qyE0pJ6IMN6mZ7EIY0Ko05ErDtJbHUqJgMDE8Dl3Y'
b'1Xmw/ViYI5pudFBQkUacoB++W1TlnPKVaC0uD4DauZYdJNNZMW/Y3jIDXY3FPFC/Vo2zqkK5BjU6g8mgcHbpokOqR4cOBxPdJmk8'
b'BS4ZtaCuqOkoiGdBBbJNiq1uQQcXj3ANVliHhNqx4xatMcxe9ICODWrKo7hMA+n414/mhUUl7rcg5z3u94ZP8Nic+ZO2E/T9Ll4x'
b'ztC/F/FuzBRaCsN0FopQ4fVUe7/j9VCzYlSJ+CSE3BybwrCwHTJSFtZ0oM16t5LXGyuV37c7ULwdvrUDu/IvvBmcg2lLCbtVLzZ+'
b'kO1yDsPesao0sPGt/U3kw2xse4JFzUOjAPcLJwdekGRXAV+Q8R4KaiwlC0HP3AlloEF/RN0QaiCQfQtZuzWkvSiI0kFAVaZAYxzV'
b't3+yOtEZKwuG4DyPIuAwC0ZwimIVFrC6SgfwjaKCIyAU2JhwCt9Hxf6EE4X7ctX1xj3ifSx/NnoY5dZ/xYQLcN9reUToDiIDutJP'
b'QWtugBPbkoT2t8J2ZsN0Alqwb5DaAdkB0AnrfHtZu8lwAXrdse2FvC26dZ8laxqo773w8PBIePGGJN+bM0NuFXBYVA+6YccmDkWV'
b'1oRUcyGUFtBr2ay07vohSaERIlVLUJp8l2p5VaYUb77cA0IZT7C3EOqDygxfem8qzd+wfGCyHaAyw6jUB3tySBliE49/jZ6ZOvaV'
b'+hPaw+sSwe30U1+SrsKfI9Nz/VHlS1YChJvajiiullw0f7y9uQfgtPwM4UaCZedG0sxr7xA8gfawh09CfA+E9ojhre9+9SrrjMc2'
b'cT+oG3+DwQghxAITMEhRbtW386W98EDOAat9DaHx/VAWTdqnSL0Yp/OceBzRDCEO3NHi3rtf0YpZNtZ47hH7xij2o+Tv2fGtNPS0'
b'+Fbe1Zb4/kaHZBgG0a19RJbVta6Pd5dr63JK/h52MX2vfRJiSwfwnDgQ1nvbfVENhtRpsqYNw0ORYRhtotvpiioIaVUJODTZZAfV'
b'VmWn1ZsLXAFRdCro/Beqv85B9nrR2LXHPF1/LckWptVwkxVlxhbtpKQ7zLIBi4cBJCxO7BIMlkWrZ28UAZy8xddFOslmOGl7MAOq'
b'RG/9wgI9oFlGQtR2sReFx+RKiBJqwPe/Ch225EJ2Y+b9tIQkHkdH4v0bdJRfhcq6gWw95rtwhkEGs44/OipWo0rNRegwSEyCrL/Q'
b'm54ScuHdkMSj9SEUT/vswaCnDvbivhWM7R5TLRmI6jh41wJiOTx+BOX/TO29Si4lrFRrQCLE+S4RjnqVVog9/vp1usrbf1HKjFt+'
b'bUJJ8oirZ94MdveV7zvyx+FY80cJrfyZBgFvuGssuVSBvUksn/WtEuCghCcK+/4OlTJdb9cPk6wQp75hJ+pZO7fukINVkbtOuWZP'
b'VGmBgPdbvZ+PSIcmBHPZ5LEwDGkUTp329cOWPjzNLz7usYeluwGR/UyR8Zao01ig2T6VCPUUVEHWvL8hqwlbvhdF+b2HQvrr3qGP'
b'Ab3sq8K3RXXfQz3uRu3oGvRUyp5DhtR7jo3uk8jRlrqs1tBpl01HmsaVPG1NIF+XPRj++1pNndaDqDWnF11VmP1uHFmmtAvAWqY2'
b'sxtL2KpOANGBa/p6p6oruCEKDlpP2aY9V+sHRJmREuTGTYbc7aDWz8e6AlstXRy8kzXoEkhHjck7rF6R35t67Nwfl7AG6W3wygB1'
b'kR2WHJG4jZoRvlY9cUrbTDoKDeaIxA7PlicU79HZCbiGWnRhTfJIvAdu0/G6lsXW8VcDqyB4BhtmJqaoI9TzQn59eCPAJkHPC/kR'
b'QVFXoXd+p3MNaCxBGzG0hHDQbZUVFGpKr73XhKgorjIE8SUwy/2NR8gVi0Vrwdc1EkpXBS15X7lmNDvXiCGdhmnb3s7GXhzWwJCT'
b'01Tzs7isdNiIsGsxg03sNpN1LYwjXbOh3ovJVW4XUGnvW/ZN7xm0gH1a7f39tGTycSooELFMwW8EO5pvpsSuEC8hc32ZRI2uoTqd'
b'WHDeX7jZOxzZRMEiezn7BiaEQ/rzql1lshIcz3Bjrn/bqnTbNH7BA1JS8eJHJ0eW9350JGI4zFsrlZaVWdMY6FbaAL3x3jnJ/HQa'
b'feJgoHT851CZpca/J85kfclkrrrR4scnaxjoTq32CTjQDRB2m2ojaqko7K803lAYixt6ow3v/MhDcNOypMo0K94PYZt+RLW1eG6b'
b'UodYUOyR/9wpntgFNZDzseMz4Ou15qpguIXNod5Zb03GYG8g16vkS0daKMYlSZeQvZmcxqp93DoaSjoqR881FBoDouaK7WjNFYwW'
b'MUxTsJNKwwpdq1EAs92C37i1eYvNW/pUTphVrGllFHBRPYBuwuUmQ24j/kFTBo5fW2mhKIRD1KG2JUrDFVLpNEEFf23amhVtpNyk'
b'EPEXtXY4696QoX74Ldae8D1lwqGVo12oQfMeEzQeHQGRIV2NTAWbG6kg6GL/NuXWnOUBiAB3U43GXgUI/FEcyd/TBckN4o0LhMrf'
b'2szwQbLFpDPIjAT5iQERsMduIL48GpNuymeV+HEkN/DHm1XacO1vwjR47ad78lPwV/fyznvsABy0OZUryhI2nj0tHQtaSlVAAZuW'
b'11ujp2ipsL64/U2/HtpnINVGTgNq9W9WBE0HSVhsqs/A/RdTLnuxEUKsmDAyUAb9Dt9rRu378fcBiABVwvyqMCN8Q/WFYD4msy3g'
b'xjcHODTpBuyQEoNWuBOwyPS3KLCI60Hmw4FRwO1ODQTEKidhcxwo4XPZti05hm4qRUPdgfaKcUqWal7aDECPNU6JVJQ/KnLLtouX'
b'g9QXXvf2tJFVbLD9wW33HneNBTw+H0ja6K87XYsXnvmbp6qXJEQ5M+Gu0fEWWMz/Te51uaADCwiQRcMzwcYc36QWZKDYA0ElSPDH'
b'0k05CFCoxlROwEmXPughSmSZjMt/Uw7eeSAVzimnWK2ohKaEFAwmlJ6cwB14XUDKHtFXwgsFAm2gllh1av1dyR+08TL3mtpb7+4B'
b'j/w8AeGNRth6jQNfK+5CktI9DAMRmi11/DEFK9LOBNSGA1K8sRxwcEFY19yGFRvUhPucOJKOjmQxUUT58BtZyboX1uD8gQUmwjFC'
b'VqhMWP+urw6Y8LUH3bc2msguFhbJYmENtTR16Fks6aQdymjO+f568HZmQuyfEFo7o6tMbf5JPTRXO+EwI6ZVEqxfLkRNFB7VgobY'
b'xfPF/WvTBBoZDY3oj7t/ysggrGjthionQMjGS5+YcqlshRCy1ITd5RWVhX68oOtnDobnKuh8/0GzIJQ0YXmi1A8iXQWwyZsJqmVb'
b'VeP0dUltP9iBVkGLz6NYdqEsGQubVaGtIMosCLXVA81pLOb0vwZDyy2VUUBW1hBa8W1ReetyiQcZfDXgG0cJsTqVcHK8Rn7htBjv'
b'oJwLZdjehLoFg4w64amWwhy0oaBTLXIqh2ErNNya2R9JahipopUZJBICpPQkx2Wqaec531y46Idee41f33SZBnwh7rRILR2ZeZOW'
b'bQU7nKYDquAJOrj9NZqlm1QnQcgMWMLlU2IDhdZs/B3rEGPxDMrzvCLVTQOOSROlyWrSHnBBvKJSU3fEnx+aP8JCqxQ/YugfQP+q'
b'cstW0gyLRiwYQwf321bCjpgIS9LxNg6Wh7j42GTpSARlEC5T3jPijxvdNwB3s3SzLJmHFzRPwDdr1jlfOCmNQHjXl1Z5TpTUnYDI'
b'W1YIbRXeRakJoOJd2UvP2av5zba2Mm1jaSjFEuIat30b/bkwVVH+FhSXL2w6seYxtNlE1rnkgWIHCTMj+weJZVhrkwMrGStEuSgn'
b'wXfqaqPGobkinAS12mRaA7gH8yYkEiNJe7SPGSkp2DYe3FfBklet1pyFYgNMhoSn5EUOtv4gzoAj46ovl39Rh4Etk+arfj+DgBAz'
b'mJSiPnicfyxVk7YMHutm4Iz41a4QS7VsU9BSooAyM3uBRluJWhdrLU8ITQM+/qLsd8FOazjU10h5hG0E24t4zdXKPoBb5mpI2o+f'
b'wTRKB46vdcPU5goqe5+wU2y7c7E422JXUyyp439cOwl4tQUgKHND7P/MaJ91s0t7zbv08sFOH0KsV7b4HdRNa2W/K3tdcOqc0ypS'
b'hGhy+o7K9+fDH9xWbi9ZH5pzvml/NvDa9XWg1C46AKh686t+UUn0FFiaYCeJOrzsUwq2erHrH42SKsX8ZNAH9h5y35AJUgdf2gkl'
b'b6xRqJt7EWd00RDp1J9bMEQQJR2CLfttOEMItpld9LpDrN7soWHDQjg1n1EHj9GW8OSP71D5RE+fQ0GBBqX/PMccigEAHr/yQXez'
b'aXaDLeqB4ma1oUg4zzKsPQesBtUswhgJAKvuJ54EbMq3dUhP/DDGDg1Wtbql0jynTz3yGBow+h6/ht1iRH7Dira6YHPVEtJbE9CR'
b'w2JPPah3+mLXVhMW7X9FkiGH/jahlUBTGXVhNKXqMsTqo6WG6kYjkw3aGiG5CffFzYBtHNdgYgkDkT9aQx07Iyl45/6xbPmsDMTo'
b'SK6QTcWaCNkg0cMyOkn7M9yDDtgf21Jx3gCkUqFZsKi84jCZSrsK0VGxnxEohRAES8+wFGklinQ/WFlIDthSqbOgpyN0ZhDhcUC9'
b'Zv5OgdmboCZCCp6x2UVYvblEmZVNeDycCPLWXf2SQTpnCMyOmhm5L2y1GZ4M8csxtCotlZ6Qpy2444cwdRKEQF/CMfXnWFaJCcZ7'
b'4Lr10vpOCLlYwTtz0rLxgukIuWLPCkWxnCPUKRX/48o7TRJqyXnde4yad6x1cg6HLMqh6ZoWuwSHJ3tHm6GEE1lTkzs4OxkcP8nm'
b'd8q+tcCxmoQRBKFETthanrKicmpS6KC1hK9TFpTmOWCFtjYnqvOWDxbI8wDuEueEq9Yh7FbxI5yDat+Q6c0jS4WSAsKdMXumKCD9'
b'n7CdyFHAZganydgW0kMqdMq6mFTf2/XrFVLbmH8iExWCMIRYckFQDhWkpa4UENKXE/CNGzMg5MAr/hyCPT0h6g4JlzJUWmE4/CA2'
b'g3pLyLoNwuM7gjI4iowmR9yed9SgCj3ltJwT/4HkZNz7whxUOv/suFRhC/nPE35RFQk5VJGnrazNWShfiWSlvthKE18MbDLSoGap'
b'Tz6YnSZpP/QWkqgHXtsiDHXIpRLaeC+2YdWnPLz2DTyZOQV6tLso2ihPtZS5kHZFMFWX//lad6e5EVaj5GC3zrYoflN2xZBbOm5B'
b'mDZcNBKgRcjdgRf1ixaX2eYIl6U3QKIW0CU+98PU4SO+du2CWuag3OpmGlNvH5b5ErAmZ/R7Oszy+bcRSC8bXQFvdKjC2yExUhKo'
b'rvVvUzh8/+CBChQkpBVVUT1MrS+ehPInVv4nhhWJsPIToUjPuKkz8fk4ShSu1J4ivn5lNA1gVQ6ya93rGiPYI74Spnj4sMQZ9loQ'
b'1+mjJ96oXCA9DvDXZSmx7LxeL+o3STzwuIml9gHfIfaGW0n2YWtDzgmu8NRmFM/ywtpiN6400kLweJHXgUtBSl+N23lTeCaDQ5N3'
b'hTsZKniZ5Qxjo179qCD1jA0yPdgTtmfc/kSjwsuB1U6+4YZlJLzhURS+q5kwDwbN5P3e/NoaHT82ViJ+2vCgsOehle4Pbm7ab+La'
b'WuKhz0ZVMf3DJWj3neCr6bQbw1ejZVFTiR2B7jAKY6aH6YqrYJVQ0HlangIrnfL7Q1ZmfqVIYKzG+fEiGD8tzCiGHdyIlXarJKqe'
b'eLDKlcaW1YZNwP3a6OJ1c+s7dw0TjdW0SGUsBVTg+MXBoh33clczDuPTr/F0s24U5i7u/JBM8+HigyGXFTZrVdLncDTu2qMhbkwA'
b'oscLhHDCpAwLxEqlxaZG9+cr3koNLpFscvj5TNthDc21zHcNc7G5wxTs4A1JWAM158pBDy5TMGQ1KIuDfC3loR9sBWuWZb4S2xoG'
b'GA5hPD3mslKmN5fkDvlseXwrrPoGX0UFr+YqugOvGhgrHJg3akfBB3uX83FaSYiveGx0GqAmzVEx28fpriQ8fZXYEaHGbz1obeck'
b'HkriBp7d54BqQWNGMOvYJaYo3gdT0sm1dFgrLSi6ONwCTv04TDeSe1zCMxjshijM6kmveHc6MzKdVEXl86gAFIU/XYnzup4643Le'
b'bGPmXdWqw1HeqfQFPprXn+54ZE3yI+QvsKSILR5xPfGiKqwc9aKgh5Avtr/23dRA3sM52Z5eb8HKcai9nJ+Gs44bDtqfois3nLZq'
b'mOSN2uNqoODuAjhU9HpcgNzhZoUt7G3fLGAHh9n8NJ/h33aQ3j6RZcpiRiQxMtparJJYW/g9yngpg2Ll1tCtY3owBp9TLwuzsbq8'
b'Hwcz2jbqjpJBCSwSc+/BShieGqyGy4+fXVXrWsTsESkYhC3q1PDA0gNLaVDnu1S5Tuxy7EX5df4krqvET953GzPxrq7GLlQPlRk9'
b'x1I+mYouRKVzpBAITBpe8lVGn8AoHaqBmbIVuIVJPUoFRdvZn6P9mXHq16i0v37oL0FdpIrlUOe+EFP4Qlj5xetoxWkIvwmKrd25'
b'zXRP4Obq1MUVeV7J4PDdEiNfT3hJ4mZtlXi5tBR+HjVwKAIAKxNwwb61s8+jfkkfriNvTEU5gTVSvKAFMp+SUoHqkguxgFnhR9q1'
b'bc4MoWVFEkxWvUcPPPZxQVhkGC9ZZrPTXJi1HZeAPzxclIz6h6iOhtAThVSI181651N4k8TThX6sHOhRH0RXtsBdHpPAS3NC4qIy'
b'Y8h/SVEBFFNKYlyTOkDibjElYJchAhdqihB3rXOh1hut1SeBXPUJ3PNo7BdFeTm2qbswMoJO4DeZG4GdAYe5x+G3/S779ad6rJyp'
b'VBXDXCTHMGSdSIlY0tM+zOXkZRO/KKQKv6enzCIGUrv53K9tKY+ImIanwhK50U/qBRNLkFL4xpuE5XzejY1sEf51bUgItzsCy/WI'
b'eLvOnQFnPqi910ha8mk3GVFj/Xhp41b46kkRt/O9m5ZYilvEFrQTnvl+GavzHUx1yML3rMQjW8PoJfE6eRJbdhM7sQz4lBmvHYk5'
b'idtNPPPcWKNwk4KC60nco13eFxxl216r+0qwBZpfwptj+N4vrFf8OZXSGLfhlTmnkVSuGKRSZOO3x+1n4oFLTSxDC2I5MRNv1YYD'
b'351ZkGevtQLflee+u7kVT/tcAN9i/QW5m8RJ3qyvRS9gDU3Qlt/17MtZkxAeutXF18cmAsTVNeOFa8NB/VTZ50lWV3iOOIdzNzdF'
b'9pqlY+DquKJrvVKBZbKcDAbYPx+JCiAa318ffy03grVqyRVyoNgWPkEA5laJ0eZwcsTRprg0/KD0eB2Pb81pnRwM99iiSKT9hk6+'
b'GA6GS4tvqHxFcikvhMnybQc+VWM7E9lf96KCWKjONAn2c4uUoRKxHeO1sqICVSwkDLkJQJjJpXnENBsR1hIoCujezci/AGJsWrUT'
b'bu3D3TV4TOt9EJd95kxa5XVAvFvU8bUjoUB8m67jI3aMi6OjUhZTzSXBRyqI1KQSVSGdNwpax5D2J5RIlzxtiLu+R2K9hMlVBKmQ'
b'XO4YtKTlzqDyDphNtuFbDxVJLiNwp+wZcTmubGxIlrBxw3Q+uKjqwoklczQu/RyGJciQot0DL3n/EMsA6k3rKH3nmu6+lRMjLO8a'
b'YiW2Dqxm9BhP8Zhu0lVbYOWCQlP8DQ3ESPuNCwFu8k0GrkpgQkHrm08xHm/wAl8lyl8ROF5jJwIOrorRDgxFpxf6NIF7D+pVdciL'
b'oxqZmDWsKs4F3mrBxCoXhMj1ewg0Dy+Ungnp680aGtLuv98U8sSf927RdNGb1Ir7cIhWxT/wUGa98fqwxdxLepFUPnEX4BZWKs/A'
b'xyLxBcZ8K46ebgfEh9pixHLB4QNdFJ/iAy3lo1xkEK2qjWYZlipZgWtowDc6kAbVwitfrPyGmQjuuivj9eGdreNFFjWwHJCNb+At'
b'6QE0MbxOD6QvVN7dzRSKLN3NtNrf4GIxuscnUKw/yg8GJmk2QLHTGD86PGN9dJB13fHlzqK6YYgpF/cVyLlcUrRFouKe0YNAsFoU'
b'u/jZOfWivnNj0y2LjBfk9gO7o0VvuCX7ht6w6EmxS3XBPuo0lOfIXlnqRhcrCsrWeJ8yBDSqlzeuIm9Syrtzhg1fRc1RO08ND2rI'
b'Ze6pzGHRYX1kZBBRBLxThxF9dcPOhFLDRClEC2gZ8o4ZD5VvN7u8lRB5PqKTE46OZl8pWcu65v7BgkUsQK0kdQxhjf6f2OVgsxDj'
b'18YyGCnIo0hu0G0Zu4t2QCFklMzdRWnSowYSiib0HWgqxRSk/68y02rAwrAZ2zaaKBpumhFgPS9+aA26y6HP07KQYOMTxe1Kw1yW'
b'mVjJpUpAawkXFS9QsTuvb/O1ZkaXSAhbI6EWBrA8V7rhuVz+YyBzAkKMlPDA9JrwcrHvwMz8KAmdDKalQJuh4IvskS/2J/1ZrqEJ'
b'TVayMFF+us10LHQq0URvp9PTdSp9pFXLznNB/Kg289jtBXCyUBZQisPQvacD7mB+RvjTvLH+NEHtHPbBNFEkv1NnoPWE2F4VPNW+'
b'BNhDULZWURKF4LkBxRZzFpgA8kIHDQyELBAg1CPDQj79go4MXYJdOPVxg1HP8WgOC38cGHmnE0PBAgnTeWRoA9Yh3Qs2JWxPFwdU'
b'4V9IVM1kjTVZUMCQIj8YN/JQvK7sALLVWX9XPEftF3pUGIGxrqsaSLKhYrepSJ1obf4sZlNyo0GIjbXyih11JdYJQu+JULPp1yFp'
b'4GKu31CCNeFgugygVlBGabKOZUnyG9V2QqQLEM697dXBnRx8JLPYqoOuALMJWhekUPC3TJXW9pYQ1f+C6hoH1jwr9tFYWqv1IsI2'
b'lX24rXo/oAb47o0/hA23D2KLj1DluhjVO4QD/5D0qcpBMmXwIfGlhWsKEgjwCb4ITPEO2JvOLDBPfsHkrA4WJjrI7YeAMOY/Sn0g'
b'o0kYWJktGERsdNxIdiExQDdgRXazcl77EGQVRqANBUKwK4simPcVmARVOo+uYCqcwQrBHI4QOt8zpu070Sr4+GSoSc8bqBkMuUat'
b'a+ceMEwn6WmnlwxtO+we/0HRTZJBQ6J+ZtpqGosVTSwNfVdSEy3ZL6E+94bbUIHUMkuspBAveFkkgQTCHk49rxWv6wKgOhIiOYdQ'
b'ZRsDk/AK+RvUD2kBj4x1fESaOEET+cCOF8uzigPNVMgVmi38W3gPU3W42MJoU3p1q6Co2WAIsqrdds1L6s+4b9Rsusp2f8+MlmGX'
b'Tlvbz3tDswHuW/ee1K2pyPhGJK6dH7Jy+E4pGx/v9AUIG2yu1LzpLPbCbnWNxoW8LjTgNzSsbEkLgxLY15A60o4K7VJvstdVkGmr'
b'Uo0QS/SPvRYatkRY0x5ky+5TTLqeZDb8Fhu6lHIifq7IO/tD9rk0t8TKFoqYHGLTl0gvg6jwN7HztfIbRCoHJZ5mnOx9MnOY5eka'
b'OlKdLv+WmdBKg6/x7RdsmhQKhSeqfEzQEx/RbTA4K5zb92QoGAdrPTyZoI7YyaRSK9Z93P3pwhDLs/LijmT6gF9Yo+4FDBYLYHYP'
b'Fxs87GhBbtDRhLmT2v2o0cuWpl4WbrA7e26Wra30gWQfz20HCkxMu6UhrwmZawzDtPPOAeZ14kr5W/Zao87rZFrhG7tWjIEdMegf'
b'161lXkOG1FYwTRI5CMI1GevYUqQRwsYOVeMVNIK9GQM+rLmUvS+G9EMwzUw4HGOUQmiwW0vjJqz7kUnYX8P2CyzAXjTYkq3WyVpJ'
b'9hols65fC0zTp+6QZGqrUeZQfYlpY0AMy+BkirxtBMXq/1naF5JcOjxtj7pkFRlgWPJVdbDDmb3F4nSwLOfpXJkntvWXh7N5BkwH'
b'gz1mL5pNip1qJickMMwlwZqml2L7mHGkZ6T2nobCt6rR0cEf0v+phVNPhIkUh2K9qlZyGGVCeALwjRI2UYLZjIVG3legcFvF04OJ'
b'2DA/aREfq8QZ+kwnI+tbOb4iuouofNGeFdmLKrzs1BSj+TlGQZXEA5bKZIuWLqic0DRK21O9osaUAjoJMnwryqng5KNR/At5iKp2'
b'BTyNxiL4UHZOsVqhUeb7xaJEak7GDrOs8P7t89TpLkyNf4RdvlDkeHX6czQs/srsBQ8JMkaN08k3Fdd08ED9j/KFi1IlapMHZRRU'
b'Nl30WnZBKR0JukpPb9FMQmyoivfap30VzPGHqp/ffWlFtkiKcxvaZQlO9fCXA9zyzH0vFq+evwOZ0WCdz4/wJJtt6MApP3vC9zsc'
b'2RFfX8NTDTtaVcCBYgmsJtf2Hbkm4wdMB1ewo7hg2EB6FVokqqj4FJfbc/sYozhg9/5SYb11Pap9Hq6BpwxJ58M4R3kUgAN7XCyn'
b'ltIKGRQXCeE2HfAOV2OrtJToUO8AVQDaCyossaY0Agba1RJiOwTwBQnfkUXF5e+DWHHO2RlYUGD+5G8jAQmfIITeEjLjtsonLC+9'
b'IGMB2f+udsXQAHXtP858m2v/9WAMlZoLiMy/hshEJrlCSAMBnH6JLKKW9AaUoU9CpPYQbr9Flmq/94Clpq1FNEEWjOEdK5RbdAri'
b'jyNlQJpNAeef9CS0UYY/n6yGWfTQPgmhjQLYVWP4Ykx8aS4HVg0IGTXRSEe1RMGk+J0kF95AqW0VKgbCPoh0W7UcfcWsluRo1xsU'
b'pFhqFbX+B3o1uM1TjWIMC8eSbr54zOEkZ1FRUEU3R9o8W36YlLG1zJ+1MUY5o45Q893uWpatJkXOoKilK7Av0uEjTKOFoVxg0UOd'
b'FSbK6eE0SHJynoksN9fYkSoIIVWPC5WKo3IL2A0tS6aDnsVKqvvJ/UJOZOBjhnHZ8vY8javLDVpn7Kw3OG68BoytfPWOpIOST6Le'
b'loPjPb0uqUJl+QvQ1+muoDWURRrrQEFhuBZqIW8uyYUapm6pj3tjY/U1INK0wQXogEmP6JaSyqDf4hDF0DyCwj1JTiHe7x8siuHt'
b'Yp2tJRtsIHgjV2+SOSsUUkFCiL93QKjJEU57+fAEiOd4gvdVeOtP00HdAR5GaOXXylUgjEd2c+YzWJxE4RlguSqfLTS/+RS9c6D3'
b'gIk7KWzt402uTpUbbLx55xoiVm960Uhf3KgOqsFnbZAeGnuvaI4XlWdojnCR6G7Q70NDNRIadJ0tKJKY/Eko3xqf1ETT1CdlqUvQ'
b'NzSHQMvOr3rA1Mnf+tJTEOUceHA0+o5FzR6pJ6imuAJS1eSjZ3l9FUrB2N/YvlAUAyvp7ispcrlIrYhrOlfQEj0jSkmO+rtav/7u'
b'RHe5Vx6Jvlwd6zlx5Hs5hZU3w1qH6NUh5TPZq29tBwBe+gtWLs/0HGVUX+YVf5GyDPc3jB4kawM2La1ofCxLJW8OWwVZtopha99v'
b'cKUQDuCqcc5Fp0wurcaVE6q0rpYWf/3m2EtD7j7547D805C7e8YFq1EZEGFrXd+R5wq+5jISbq313lCXIts6sGgSwwH7aLyGFP/5'
b'2GiC+SBptcX4ARm9CffRMvOy4UGhjmXEJPMLK7BjLFgyLsDqA4sp7SUmNtnP0LM2Ton8RgnEDAs7ERaFd8fOMoSsJQesESxQrUFh'
b'18mfft2OFmn2D2qK7d5N1bgcOKcIzj7jmUEuSUx5iQj4MDrxV95UqdyE1CejCHaEkBcu3VpbsuRRh/uXlGUwfa8RQl6kxQOOiO3w'
b'aVxFhnBlOxmAVt10V3EaGcrgxOyhwYTQLeUgKL6fhJz3ANokBCHx4UwMQbYTRgjZJXJ14dSMqIvuB4JWEf72MR3Mjy8cT0mdU/O4'
b'WvWAULg2IsBnpR8W1+zuQrak9PZgThkuFysL9etOThn4JRf5RubkYvqP6ze3QP7VL/R0Rfo5p+pzmHVwkY9XjjX29UE1oEWHb6VI'
b'Wqn2jwnFQ6syosg9F/VkAjm5o7Ifhvi7FdNIWUFPqmp5JJC8WA1PD69rWMGLtFI+D1S90YYbEoQG/3CqqVm0IDKZCVUGsWmHgRD+'
b'IOdcK1eCL2QjU/3jxrI/k74PLZUk1UN4m6HlYhAxXFjUwBbGGceErxEewAqLp/jzgjrNwwBNyjAVTQwp1Pj1rg03XHujgNehXdOJ'
b'/FKoVh7eO8WO/fRYtMmx7d5uXxAUjle9lLqVcwCh+xcm8F1D1liqgKTY6BGFP5dVdFC68r7Qwa/W0i+QfYYTM+C0NRNtTHECGGIX'
b'LTwTbszTBgxopBe2WfqB7ZeOOUy1qioSJN67Ayt6etA6RaHDHz2tlWsoAVS8T8AiOw0omMImcEBh5ljhhRCWkYTzSC4MS2btfXEY'
b'a+Fr0wKOFwIKFkvU4lPuUM1tuQNGuJA8S61O6yxd9hnFcJ4Qsy0LW8KNlkYjdFEL9SQItXkD+JryHT5SbexCyAHJOdT/LD4S64FL'
b'MQHmWnFkhaQT4dJSJU0hCwMFSnLdEGAtWF0iPOUknPBuBpS83eGaJvaJ4T5Zql0tF1bfJjVUb112Gz5MgpFGbdWmJyHHIsCmGhfC'
b'WaiPi63dEZLW8HWiAuu15A0g1Yo7R7ISQteQ6L6EFqmmCQyyuDvucalUE5BL3J36ZJbOZpVSofjRm+JbOxarrBZ9arVbuxmeCNja'
b'61yzkBY1VnYhVv03YVmquf3hnhxrTws1+MNstCOPGX/+PuyzEiJxn7DtcBSFSgJ/HT3DB6fZ7nHt2FfTDXkVVRDBAmGJx4E2sciG'
b'/VYJIawJ2OUYSggVL0JvOwlCBQTQPR31xSGawhd07BpL+KaIhHa0lU/4ZjvYS8bjgqjgAZxKDiVEPSphv9lisBV1BJX1fLjTiYCh'
b'c5izi+rRbE2w5jlf0z2Ca9xsmuikyVQ6RbbH1IF2VhTEPXL5RO0Ajf1NjQYa+xt1VUVMWF+/RbiSwU6LDPWxCdeg3Pdrrfn1oby0'
b'q5OpNWzEoTRBYZ9aZQFPCEFiwjJCMLtQS5pMQbU+6L3518UlfoJz8tMvJzqeibwo9lBQxBvJEFwStu/AATfZRp2VlaxJPmhb9p2w'
b'IAGLSUpz519ju9Owh4L3m8ct6VUuhZKCSFUU7Nk93hcPC3oAZ58JyzrBE39eKGKsP18jYT1xzpM99sZ2O3vXMm5CNFfBnd04DR4J'
b'x2gJZ/z5tEw6FlihbQH4OueZEMpyhB7VuEODzIVG4e36wanVNahxd8MGWTfC4TGVsFazlWMdE4M6KxbnTjiW2E2d8oqtSMIX/t+E'
b'KFAnTElxOt1Bnr/db5h9QzuHWUxD88iCTEMK+UtlFBBa7JXwBRvbo/mLqwZG8+YXQQSDbDCk2QR8p9+EcBZNWBQfNC+NMJKgURUi'
b'iSqVXEL6MhB6mJP7OhSqWaA8P4iSc0LF9YxjGjb0tIFyksFmg+xKCxEQ6cgMeIqySAXbm74CIqKzkDJ8QSrEC0IcSurWMBmAP+lA'
b'VjNCq8vOG9qjKJR8E21py7D7nkiDREhWpNF+oXJda9Gxo0ujGRTtWKWWWKjWsRXjFWtP6dYiTRTQul3D2a9yq0HfyLinqcW9QBeN'
b'z3HeokUv0r59ZaOo6YFiv1e+1tiWiDPAKkDXsJ2JddHF3r5VMLqbkqlIN63TQbtU2Ei5J0Y6tWBE2o/L8PeSzyJp6346+6wZx8Jo'
b'47DEdSxJsYF2lFmCXVm+kh1avqKuu0qVn3TT3W8xxW4lVXmNSvulwIVIf58peo+KkUWx4PuPql++M2jOUib1HzLO3yW2j+KtXVo1'
b'S34IioijMj0XS/q158ENUpfGWOtyezjyqrlMXjkJZXUOKjtWUVma36b9eeN7Vc56G2Pp7kYJV+/At0vrBphaRMRvYl2jCZcXp/ro'
b'+yL3wA0nVLkmYqIR+LSge8449fv8mOALfJUaCNzfHHkJY/5ejRf2moW3FvxIryy9QMf099HpeTeM5+1xNAaKaRxSUQjGbDCI4tO5'
b'/OFAl05OpcBr+h65z3h9khdDnxZ4tXoDT7dbKhotJ/gWm6cQTzmVCt/EW8ZUwi5Bh37YYT9SYar3nvHHr9LID0X0pRWF0xxVu3HA'
b'1YKjsEsbiO/Na5GdIPH9ruV9nfX/wS+86InLh8uu37nzqbzoNK5k1XIT1xv3uZT2Qtzoe0yMTy+wUoVJZ54aqnJxjnHmTdz6Drzz'
b'ZdbZ5Tw26PR4EjtJGlhlFmwoFCBW2fFU1EeMAgjj4QuhkPVxO0GK5Pka7IlzdNXtEM+y3HzeJKPEqddYN+gYeerWpn9wYyE+cTnR'
b'6q/V6Pj11eZWT6XywFM118Ty/yamOI7w1KKXsMqyiDWjJ0YFsHGz6h5xjZt8L/rG0fUyXVufthIohOmCLazNAPZI068d9dOznsSs'
b'TyCVJTspRE6Mp6X+iOW/RSyJY+Kmku3Lf+6euI6evVrPX6y9Rx94zneS2vYNLO0M9q9w9nX/WrUXblxb4C3VPOByqo/uTjAT3juo'
b'1RFJ5zzRze/9HawCsftZZmOowHyrxVAh4QVjFvQQz9MSz5/xRh2VcFJt13MUOgiLNJD5qzYdQcvPsceDXleFg+kNWGKErvJUp4Cm'
b'Vj1NzzGdPUbjyjR3DLtwPEpIk0NSK01iMMYcSKP5+cbtA4VcUQt3cjGvWUpj1pXRC9wut6nFMxEPlNkdUZzWM6Iou0nTB7u7PWir'
b'2xRJYEkpuwM6VCpKOqojitFKzfMO+n6Cvr4s6GuN+OQZQY1Wk65q2DKsOjQ/iMAsT6CSSAZxp+QJLguguTp4+kevg8N1pPevECwC'
b'1NjFFh19m858vHdEyAhjkC/gg3qy6F557KZHMNctR89jt947aIsI900r4gTvOX90B4s4ttzumLftL+atmBmJWhOye49FtO5xk/rJ'
b'diSoBoS4i6l7bmysswQKENalGYtLwQV0958I3Q8WrWdkNH/8wnqJllSVPB60RReA+M4XZldh0YjmkZUQxw6ZHi/mS3wwf4zZ6Zyq'
b'UEF4D9WYVYwXlgy8HFE26pctyjohLVVwZZtap9adZD4KVaGQgBTSXNA0ojTXflP2Mvf4MPaUjM9MDHVq41N24Dft2HH0CZUc+ICw'
b'3Bi4qijImJ8r8fjBVBgndqm6MVURiMf8fhKm4sJdo4zxPj53XzMlgt5kCh3iRgAZwjyQZB9UFDv8+nzzxHiFpBoERRd952k13893'
b'MFq6sYxbpaL0ojacmlt1VtUaqv24xs2XPegwTy0rrN5d3zsxzQmBYaosjDwN5sEdyjpYCA24YXFMWEO98KwYlLgXoV0tY+ouES8r'
b'jU1sNPFJHYpwrvphvjPiEQJkqK+khNuhcvT+8GYDJA6xLSSVQKAXwlcu4zHl0yYNYaNVWU18hGd3AyQeVvd6V118NOKFOaTjNWA7'
b'/mGW7hJrs0C4U6IA+GheIzxYsU18rKUEPOnwiJLZ8vuTND4TVgdCvS5sgGkO2Vy7a4w9O+G7Ut3rhZqBXW9pvDwot7mt1Lahjqsy'
b'THg9D3/CW9Wh3TwvsCMb1sN9uyOeN+dEmNkAr2bpqoXAqR3fzhztw5uWp6wXPlY8A140+QRu3c0Y73Ix0mbU1uf34js7a4Znu6Ue'
b'3YRLMVsJptgfLlUNMHsBtNZCfaOjV30CIwlIjRg15Pv7ysrS53SG0l+ERzHtxc+Jvgxn6wO+y+8RtHLKDjpD0ofpNCzA25TYvCkq'
b'tpCQJbrm13PRvH6j7Hr+dJZIgSEts3609i28rvz+1OEiqce4r/11z9LVA66WzYWlJ1c14LU9QoS4Ut7ro9VjxJt1ozfbFJstLSlF'
b'6Eg9fmOQKTSu3yhz0R4y6GE6iqjKOzhMQbwTEFbpI+CAPqup1HI79SiloTbLaAkXPBMdc40WYmSoAVqrphXusqIUOMM88RGSUqh7'
b'XNXiZW9qtH/47i24Jtni8ritEs8LcSfyG7/7pqsn+Jvay5WcgiYhUkZ+W/C55sfvjOOXMubID7xzzXfp++NsEOC7hEAX8d2B5/o5'
b'nI2bPEa+4C34Od/ly1sOWlZv+t7ydjfUXoLLVcR8seIZfCi9PniJ4zUnELbTPPAZZXyc45+4ZhbiU4tKG2Y38qA139fH96bkTnLY'
b'ufpyXqC6PjzaDKwkc3ErzYFfpUGKLyplit+bl/9Gu+On80K79Z1/1ubLganOd3xvN46fshM0ryOOn/KIJUc1IdeLCkvh1sfnTq5g'
b'V7wMSdYxI+Fr5G9awnU0cs0VybGlWc3tSW1OeQ/xtfL8FaOw+VUVkvnO898ZjZ9lo5xxH5hb35B3Y8bd8fnfo6ojee15/PuMV/Jy'
b'1w6u1Cfydapvdx6VFQi/5hOnOTWvZg3JApb0WTCeJY6+tefJ62EgB75LvqzH942XAkfsmvx9xb4aeHt9x8s62vzc5LbyVglNXmXV'
b'TNvc413hhlHx2mF9fer8eOMXCl7yEyoy8+BpVgstO+xr1A/P/fFVW/K68qbeJz/iyb931r6Hdnfy8r2p9/XHXQ1b9onfU/xwMGXM'
b'fgTqgD1acv++UAjCHnM7Ebil9bj+ekv/jl91Bd/l65YHwlB/WUUFu+JesKEyas0OADUI7o9eV/Pz4WrpgLxbLpa9/t5fP5UNHLJ5'
b'DOvJl0qPxW+Ny4HHevv4aDu607LzMmUY6W55fo8BSl8nuvfzfeiIIDzKQZrk62cLA3DyOb/jUTIcxvFXykHuCH39GM3Wd/3TYh5b'
b'JgqWMCxMFn0YRld2hBY+UsIFn29OqFkqS2ffpOEPGyjeGiLDqwK7JcT8ka3awU7piQ5B7yHbjx4EBw0s/SbDLBbss505TDCDOuwd'
b'NRnSxqg52JM11FRAXHblb0BotpLdtD44rA9H6eBnkfAmCrxgbG7l+XyzUALsyVAyAhZOLhBtnPcPGWBNC8dEW6jbjGNKIRAMoWwy'
b'JPeAKaONbB66obxuYIcpxLuh9z7Azoxf7Zjm/IVgU7BFd5XmulWwF/2+u4BpsRaTiTBBIrphxHOZfLSZMjeTwaQerO24MySC6LhV'
b'k73xsYr1uOR74Gmu4z6GUkwyG30sFmPzfNiTS3Z1Ps9zwSa1nsA07oghW2vT5rQGe58AWZPcHNnCXh5YXXkcNWg2tZYSoTB+Yx3p'
b'hpsHFoLBal2nJtt64XWVNCI6yKKEdNzMP6WIzGY2YhyG9A08leJiY7FdydzvXoT9L1Ycf3QxU6BPhn0EsK1L4RwDd4HscLsnad7x'
b'Qjawqie6B6ON/gfL8u7zgb0PgEzSmmQDq4kQ1I/fGJSf5HFTXl1k3OpoFNLqyRp/oivV/FJi+o3Lf1C3caMiQxVKoUj4CYY1yD9k'
b'eq2Tf4s6LzLNbl/4hq8OK8x9ak8gaGXlIeiUjyr/HgkocJ3Xfh1RYSH2ayI1bq5is/APVndxhdjCgho2HADiUWGjCKQWO6DgdQz6'
b'/WGVTx8CF7xwzcyk1XWgGUAk+0/CN9mC6Fi3WQ9x07Wqss+AfeD8Gu5Gw21OfSJj3ghY+PfQEPWgqb1X5d9dNP8huv3m94c9ZtgW'
b'ermb3+7kpbRT0qjrwnh9wwJyBHp9zOKf7tric343wZ7lveNWv16Jbb7tmx3fOsOfS3QYHQJF/DRqes/cjmVo9Oj7Yy8cR4+O/ip7'
b'YJrMcYKTA8TGbGFhNnFyIDmo7sKoFP5BKCp4IwlYD6MX+vk0jlQ/+1Dwjnyj/dwQZRuxyLtQ6SI6j/ckYeAEdy3SHSvVMEnkvtyk'
b'NtWKHavJfW5A22sLMoIDna3koY1CQqB7n4TIOQV8N5c7cq+FU7KI2Z73O/b6Cg6qdPPHOJ2jq0XJS8DcGBSTsJv5Cwt7yqLWX9RT'
b'6Ng/nRQYyOSZddf1sXkFyPa7ZG+22JIuxreTOaM3dxU3xdsmS9e+jckXfB7RNmNvsyuR5MWLXq4jXNxMBW124QE93M9CyN5X5Cag'
b'uFHQfqCAL3TgAj62lW6LQ5GFuEVrbHWyKHeYtrJj3xtVE7qu0UuL/e3OTwR01pEJSK9/6T625A4vClBOwEy7gEWFLrff2CDCHjWy'
b'v0R3z+3xe8sxLeUm1V4fcnDujJtAaYHO+8L33DfuUmAVzTN074Swkq9872Fzg4ilfCW2mDsspvV4UQD/5ZT412rmBCEBBcoHpPtL'
b'Sun+83f2my2JyQNoB/fbiB7VDfFEGgTWJfkWALe7b9J13I7W/knloRrpZLbpzF3lO4aPHXIOJYUXkuj7hTwWhgSmJ7d9IGwCNsYs'
b'+dUgTc80UsO4m3J8bD25Jb3K8llHHTPo5AweH9g5+TFNpjSKjrivCelof7crr/Vdafehc5zcjZrcSaYfTizSgWIAEG3ZH0BqSX3H'
b'64LzvLhLdWrn3HWSopiYdOVDgF61uy+Lw5C+IeO4U9t5u4MDibu68f0Y1QTYK87z/ZhP0CPc1nVNnQB1z98JVnG3Oko+saGcENBa'
b'vzPM6st9/WC2jzGve1BoJX/H8oMk3f17Z5vHYhy5vX2U5wXduYW43kBzRduXtfDaAjTqSMdHqVRCCsPwj7LHB4Xwnox1qLAi+4fq'
b'OlzCurVlydIO77uxKJJahiwdKbaFKUhBvFg97Vzum+M79xs9p/bmMS7XOPvcHL6QH4AUwQ/DX0541rwWimgL99gpoOzeXtd4/BxN'
b'TUnQcbz4D1qvTTiuy6N0m4WbUgizx/RmJDGFUonXzusrmw4AwMrIEV2Q9BC9My+vIL1e+PUq3zkQcRjf8p3kDQRKVMSTnx8eAZ1W'
b'BjdSXBMxJInrh2nGIDy/o5t8k4D3OolhJBI4HioMhrblNFo/9nQhRl554Oq9hS43oEWlWhuKgvZZk8Y+RE9DpkfH+WjNMyiahJ/0'
b'WN5Fh3r1Tjrs9ITM3hX0BT1xrJ6RaD9xrIQs3puhXpPSfa9EZwXlH0M6gsK7vJv6yyLd9QTVqAJjrvdymi2o6vyhwRRHgFFL6p9c'
b'9jRck3ZnYzzqyJGesGwRkPzoTsJB8dlm86lcHMjzHgog06lP5tOkt/q8WM+8eb9NuQhv+NF7AOzVRjKwqswn3vt2qoqXRwAnfUzw'
b'aEux3yzrTJ2mgeq3fOksSjS99WtNy6Y/9bXO9jXJNU3r13ypcEpYvF/56KWcN2fRd+Vn+9rQct7SGV9HgemUmjqq4b6j6e5LvPbK'
b'LgHCQ2qo2P38uiwIiwpPTZnc26zqo8esP30Tt56Bm9cD1ZPBK5u4npNd1oJahXvJ5u4T9ovvuhvt9ZpWmMSQcCB2w1p7YKQgXEoI'
b'InzXMwRVvEAI1SLC3VQGRnj119v+6mhoBxmjiDKwUJsQCY+ESl0ChOtOExy28OZIua7hjXNiYjUEpbkmiNx8w2M3Stiy6s+7zb4J'
b'8QoE5YoIOIruEvZ2NyGc0QirzSxZmXZ88TZoJ+xwwuN17jAQn9wzRXxztR5CCEVXQZWnEnLSB3gkASFoY8EjW6D3mWEFBjJjfIT1'
b'g6gTIKzKtxrMFEZJNkKFkX+OzXIdaUcT2IAuOdZikcqfHOGEpgRXrm44lUNYexBaqUIQ0zrC6o4Aq0NHxqZVTjNkcLoWU1E1IetS'
b'WYw7tMBBeOsV7Db7LtwSo9jgXc41JdxVJdRvcLwBD3+ImWheoGS6TVcN9Qgn2kJxAbIeq6Vg23XVzatTgDREqfzfkQzRB9loCceW'
b'wONJz2v+5BDcZ+WRrM2oSvo7CalCB1hb/jm3lADbqvnnp1TDMABGtY8eUekeQMiQN1EpwzNjk79D14mw9Jp/PZBheqG7WbPrnZ2S'
b'rRix8jgYzF488p39NgY9sH5PDuuwASKbK49D+hVYpMuJzU3Wv59dyBjB/Oob4xe6Ak65vot7n90fax7HdyXQUAMr+QtY1KUI3ZE4'
b'kVi7Yi3+FJ4PW/p1XogGm3tbvy5O94b/Qi09D3FL+xqUtKuS/Cc7Q0Jyt59E2LeiSlmmzr4m6qWdFY71pKVNUwffoAMaNKTdSyik'
b'p5m+Do0/DyWXeT05Kkvi7KJnGjqPE7Bzoxf0uuGQzoBe3ALUxiG9SZ18Dlpge0/6BuK4gn2aF4eqTUNFaZZB6ilT20yA1mTwha3q'
b'2Ui5k03qeiDQvn1n2L9bSfvyGZb2pEjL8FRsHHdPjzbN3wG71i0BZcwIekc+hTfqeSaGblbHLiYs6LTQq/po9/xsDe8VgA7u6pFK'
b'MZa0MxOF1G7boDQRJrUVFegboU9StS+qTLHATNSJ34t1mDOPnaYujABtEgwUZVKfaI1rqG3Fr0X6rbyV2wja4i5QBWL6Wl5PumtS'
b'NT0YpcGl6lGskEp3+EL8AD/9aM+txzMpm4TlyrFoMZOUMm6kRf6/PMNmBtikH7b6XNLFt9mzsJvX0C+bL0XmZtJBnwtSZ03TODrm'
b'9u/h9bhjZFh1Uyea80mee03PrPkulpv6XOt7Q1wTE9z54qmDLdpnPMgXpB8tOkxbAbFJ5grHC+nr/Jpvc0svMjJWS+cOPZYXrmTG'
b'+VWgyMuLGePml9liNaTEugfobEXHvq7w+7Y5vwO0ErE+7VifgIxAdFpwiVBXNqMkorFT6VpzmAri2D/SdAM9660xVL3X4F7ZPcvi'
b'/n+nIumemZkMI+YBdm9OJ16YUzAEIU11JlsaIHaY3JNNDl9FPlFiY3GYswuyWNHQp0w8otWph466hRxvJurYMZDG1gaNtaH6SAXc'
b'luELqzYrbYNmxADQ6uOAfXrJAAQVKRzaz7hfTIOejnBJCoqQyrGKQHZC7DwRXuVOIsxarIjDFOZ6gXhqT1CRW5GpDWK8yZpfyOw1'
b'V/ZRMAFdNmBXggpjUYiaI13AL2bI8JCwFX32CoMxYmiHYITN/JsFLcEqZT+G1mt0mnaj9ifD9Q5RD0J5QSuwx0hKeL55wYAXgP7c'
b'84LD7DDG8N0zZc5KIMUnqP0tzmkuFNcefBOtvXKi06uYFqM0TYJ1CuDWIv5BJi1z6GGl3dV4AWHkZdNtFTwRzmsnblhLGMISnBAz'
b'loQoeCPs8vuCI/3lfglg1ThJCKlTWH7ftH9nEvuLtibskxNhigCE3azwuIewoeA8NlDnOtybMAN2a1PQlghO6yjb0+oy2ZtECXZt'
b'bRFWbN8APppHwu7kb3ZWD/eEiH4mStmKTdUJ8efc98zfrljzAGva032hIKrYXoc1qAVaRkLEIoNbcR9stOgakgcz7Nju/zcmnvTt'
b'CekSBCrRZ8JTAk6JipFeliKBbiUfg8Lit5HC3zfO8EYIdPCgk/MXwteYl+DWFAT0PYlperUWdUZnnywKR5UadB/K8U4KRRxTLL36'
b'2Kvac9LGkGNM1aOZztGOLvdigA66WJlDqgR0Uu6qAW4ZD71Pm6WOm2P1m3rrxYIullySyvv0QDb59Z2V9H3iEmGRFwZCYFBbZum8'
b'dEcGbVpAEaUzkGgbQXvPY73KQQoJXdO8382yhwEhHakn6H7vbaaqPNezYbkrqRIiRGnfQtrcwqgDO3zeoR0wUTrFi+arvHDR4Is4'
b'SjUWLUlHnuCF9Fcv+Oyer6dACdS05gk6i04BQ76FtCKsJZ0l7qwUeiyDotgoKesiSC0ExAYdrWkuGTeRDuYnkvq0zVqAhDAEStp1'
b'Y7OfnR9EoZc6aN3foa/H8AnqGHEsfLr98bzJ0E5a/Z0deUDwm2z++9rqSsbUSMB645dex7T0YKEcepNCb0a0juw9kLkkumZCBoJk'
b'VUJMgJt23IOddvvo8UssXeuXoFWeSQM99PiBrRlKTI+UMpLsvrzyI8oiXnVq2dNUZC+Jzl37R9kMqFuoe2jwFDkY9LCL/fXJnfX9'
b'hEo8F8QVsE+WLYth0Z8PqycRIsAFXD9/PbKb//lrhOgcEL4hChkDhifHkw7dfI4nteb41rFCLDj1VgmRxzdZQ16/P8esigOXu/TG'
b'Utc3UQK0A68gkmsJv9F1vsnR4Fi4/LkTQomEcMQNvSc0xeRQJIZNJzIpKxLC9IpDc9t5lS/w119DkD9/G+mnhPKoEYMjFpk8TQAP'
b'NJcUQWj9QvDirwFbPszbFFTYFlRojit4b/wx6rU7YLVKiCDqBgilxK2YpBrCLOsLVGoVVIErg58636iA4Acmtgn3ENtf6NSR8Qh4'
b'lWRASE3zCTWT6se2sQYw+eOj1pGnpBUhIdYvuT7OcoJCkyxYp2tXyhQ5w6R+JiwlYMEqVRzGL20+w/u22kexIgE6rpXNSKmfD6ry'
b'WNIzTKFf3T7KfVLqeN7vWBii/JMchUXYSNFvUHfBfTcLRripRNkFC2BVlj36x1wHdVTkgcWWrnS1hCxGJ5x51quKM+R92KPJFKtT'
b'XeWW8WMXas2iVkkR5TAO2nc+MRj++Nj6neByd1rKDJZOa1LOIEW4dJJChV9UvlOgLvhm4oi7X1L2nkon0WddIOpEc0bQohVE0biJ'
b'dneLa3g9iM/btsr0SEdrPnZ/v/bi8zjDVAaX6PY1wG79msIXxbRotsdj2706w3BxC+/4sASZD3L0OBZ+A13UBh2kSAvVW9sjH9nw'
b'iwinJr72s9zMW9NiPanCStDhGJa0uzG9MO4mpDYLW64U0UjhuKC2P72jItprfD01W95YI74/P1v+blPezJs1WGpwRMkaqRwdQVHb'
b'e6KYfia8zcX0I/T+WMHDRPdK0ZJ1P0wlBmKFTpSflhrGpKO9pA2JWTRMHM+8zrSExravnNRJ38yhm27vGFWGyvRn5CLOaivw5BIx'
b'8WtpNfBSvRCXRz3jpbz9YFUTcqZeHzUDH/nVLlbhfB1lH7ySDS2TPk92qhIIAT4x3sOS7VBlZPOiPGpi5i3fUOA9vJ+IL0wuo1tu'
b'Kt24FzlwAjetnr7QlLdDAQ7qmCtEAT5NSjyorpJlADCEzLcwkqKb8cW+LnyUUV7gcRm40wuUGKq7gSd3Y4Hf3+mrnKyvbjfw1kAz'
b'6XB9A3urDHhqpZEYOYjGq0Dh0NhqiFw95ZclrA2Us6ic2X2X0BlvxqxK8XUXB05cdGZhRqPJUP/O3Wnua7xWXkkrLbCq33ndkOv+'
b'cFCJWomqQlKYe+LGI97ZteU07uZKDkSY5bfGK+hicpiol4L4Ek6L53clsa5XRiEK4qO1NeLGHDnhlm+s0K9bT7WdOAdyxfIdfG0H'
b's6NuPE9e9aHwt7Ey+NQu642WZlk+4UIvcGLl5RF36bEAL1V0CjfaHRN703tyd7XFSYZSN4nLkXoX97Z2fk+zq74RO0ix+UwPqBPf'
b'01VdPfEoUR0E1Y8ZmBvlxs1LO3A64PQVn/Doa+cH3yWGROz5J3Cd1f3AqFIvFlY92OZMvkaEBo+jq85kD8f0pM3wvd6I0WCEO4yb'
b'KmyEp0qagKeVVhEkMmkKnVp3yybdLA8jHSWxyr+Jm7bahJl4Kmx5VOSzncMCP+78NI3NxJvdEbH6F9DNIYx0OZ4h5jxfWCvixIux'
b'C3FX+o0wvw9hr0dVlijQ/Br5NSXuBphpncKSOSPGlqlHlqW2QLp2jDdL0vuHDiuyqJ/0AL7rw5SYIvYSGl1aFutKgXsdP7jHwNc8'
b'O4Nz0OGiDgfPpSUZOrl0J09BfH7+0BpU61WiNcZqNz1R5xhB3zMCA9jrOTCo2m8NOoKWnpRJVaSjnR9qCKm2SJ55jxbboOPST9Qr'
b'zZDuxB4Oe6weKw+1sEB9Qh9xqQ96E+vX/zGblGoUnqQjnY7KI6BvahDLY5OKoqDQ3tlxhkmdLdAiSR7R1k/QXGlAyc8ifd9ficn/'
b'YxjnQPfNRfT3QfMaECeojEm0jG5qad6+aO2w+Bia/c5EWRRAWjzDgSYS3HwQuWEN5QRVXwxK5U8W+0Hov6xIDn4P83j7DpV3J2hP'
b'isKQSBkeHz3eD0v1r3LoVOG0ae0cgzXGKfMrpCZ9kb7Tuaf6d9O9g2qjv1G77yqhdUrJQlA5moCWv2qDWbOmt3m7H5SlrqTjO/ZN'
b'YUXD5U20U6KS1LurFDCqovDhqkmPrgtbSTfgiNO+ee3KE7yIf5n2kSdYu/nYLkV20l26z2sJOtpB0akecMb+OUVKq+HMi0XS4RDd'
b'LQ8dlS2PVHEKaNQQQLSje/8R9PAeQGeLq3395Ta1sYXoZRLm4CQrruH0yRoCzFBcTkjK4JTU+S6gyPAl7cXKXqTd1/BezswzLC5r'
b'gjYrW5JuzjAG629if7g0vjNMZvYaH2VjAr09d9pr76LHEhWiY29TebR4V77ovGeW3pMOZhMOXnieF/s0hPvkVn1VlMWaUyfRkIoh'
b'F+r7c8pqkkpRl/R2S2hhWnQ+uo9p/1IIoHYjOjUbMHXK5xtHSvto6OSGRh/p8OiBsTc+k6a+gjLcTlt9FBlGllZFBU0ky+x+uxX6'
b'EFy3D4+gVusVXVboQ9fzc44ZUoHdW6fEp1rm78y21odDRRUS2LEtvq5q2yGTGKqewiFq2rWoTXqsh9i5cTI+XBKfEb+49p41pFhj'
b'zx7YoSmdUFJBEPmrlp8cJXo64HFmKLTWTEEayPVJwcsVWUzI/ayfPGbilXquZ7U+E48R8phKKiXNH4T+7Uo6b/zgHTdxo8galVjr'
b'+c7cVvHNvKCtpO5hayFzij3mzLJ6U63En3ailGpIYRCaGQu7WlgVuoIn0xtGaI6iruPLeighXNptT0g8fH2o5aolsyHGCNFWbBVH'
b'9oaqP4mRxfJhxdPEdURuFtJ1LNr6BqcZaR0LNgSBd6Y7zVuqJVRfKLkShzTtsnAD4aRsnPDJRKw5Z9z6KpGPxlLj7qN35P8Qz51U'
b'CXZN9ct+IDvUs4nLrInjFNhijjO30T681k6sORezzUvznPqFHorgKS3dJURKE94eN/M++3jW0GRIvM6KW3/jYs3rO3lwy2Sx2eMx'
b'TQuy6DG5u4DwgMuq+KQlVkHxr7PiaFj0iULeIOi950TjmynR+Sb228K2rKnO1lTi2HZKNtR54syopftUrD+p2jU+Geu9S+AXKEaP'
b'g/wp91pvdCrZK5Q2Qor5PdM4CZph9DhbUn/Ed5wQjp29xZVgxSR6xHZ29mZl9ji6tKSzRYc91tepzr6iC24rP90VLwbdeyRdQdyM'
b'ixoaIvr4xT1HDufF0eoAHTaHmebnREoFN2bRfANVoeo1h695PmhlymF3ZdFj1fQRZcBIoVOmJ0bbVkom1mEWqdE6Sk9Iax0e2ddM'
b'2qnlxCBgZhBQIOQl2iOrk1/KdsyyVgZem4Mf4JAsGumSuCXCm/NRrUwsuZBFgLSVqIkQ68pbi3HiZMUuVOS6rCBJOQAv+ovVhE1F'
b'FB0xx4irfXFMET3XBY2PoqjAkeqxfgXDbY6yi9sE+dLghqpj34y2xbF7sqMEXTETwTyiumgYBaI5ZyiebkKidsREpBqW4tJvqneP'
b'a+iuCVbq0u6e0EWILfXLxI5KCkEWTZHeW6RfAwrZ4QsrA2kwLAHubEpkUGwCe79ek10SBcl0mX6dIRLqSou/ZGJbq2RaYJAbNdLp'
b'ijs9kU1D7tLVq4C9hzp4XDhtk40uJB/wwYCIGXvzdbI12dhL7DsOaplgV8kdZBceuFQknUaPwHsLneUPw8YxWQ/vbRpb0UJccy0x'
b'GXc/1gKdxvTtLaMJIRQRCsVfDszwxeR8TQajCDI/uUktR1yIZF5FMCUmqjcYEgvB9vX1gh0ajT9mG/RtZUY4IZ2VbunISkOeT5qv'
b'vzAKpkMormgyX4dC4brzD9Fe93GdHR3OhpV3GcEP6P+8bmWw9lYG70u7VH/YftUW44BJG/Y5kUX4jmOjEDxdTIX2YBOSxISqyhDr'
b'MrEbeiwDjo5Lvn9Yq9jJsO9D2D54kbVGjz9VZAmeYzdA5V8AounLC7tI5J9QJryA2vgiXCh6B6wSxhIc8kasVYtLo3Cit2kH2K4y'
b'9gTPCjhGwDtkz93u+oHYhBfc1fB1OLrO91GND279+oM9/vzOrtuEeFpL+EIyQ3Z2r30jpNNTgjJcS4gsGcLlF4TsviOfQFTg94BM'
b'2iNUDiLh2HJxfFFYyT+nxQ7hnHod+z+50FIr2r8DtkfAEezNwVU3U5d/BrBdleJUVYsM5mdt5pBhhZsz1kFjF3aoXIrhjGdA2XMd'
b'Ju1BX1ePg7qyjQei9fOvJ1KkBs/4Tq92NAdmttwsRTlgEcQ4R030Rq8T3g5KFbFk9keTW/00GWq3wI7eDtjCVi0/KD1dyiEhz45O'
b'1C3+9sLvHmzJLU+s6m/fLJ8PAp707cKkDJvENVnHGiSYlpzIUEU4ofLMhUYhTJ/AVPZEhsxQsHiCZFAYAdMe+xvyIfSC3FkK69xk'
b'mOSCtR5o4Y0ASXCJ7N2kDlNEQnbHe/Fgmm6IoYiBjF3P2AXZOiimQ9DOYESMqbBg6o7AYJBF9XLGf0LYPRAbdLqEhY3uFsnp82MH'
b'f3uqrJz1t5uXgqEnf+IFxPtPi+3Vl/xG3oLfmL2r28BtwCGMrNaaj6XzyaNkI54ylNnwu1XG9nrwhX9alY6ud4YF34ntxBmtosM5'
b'F8OSas3IWKCAEuFWsjXCOeGPg9yMpnykUs7Gr6sDxNqhoIrK+CVsf0YPlplQ+ZKYCt0Z39FVXiPuriVUPhtUYXp8gy/qJ8MWSn6Y'
b'WsIHVCDNTxgT3Bf80CSr5nfNeQWhP/ZDqVFeJaTVWsCib92ba+w+MD0C7F15qYCdVqaEWslTN9Vci+clRkIICSvl3r0P+0hkMGB8'
b'6MquJyxdtrS1a+7DfveF9ewjaZMa3fZA9IyOs1w9Dg0FU4NGrf0GLBBUICw74Nm02caff4MoVp9ldduk1URIB0NCGc/E2Mg/L9HJ'
b'AhbUzgOW0XIAn0N1iJAAzhG80Tu8MCVrOE7oeDOIE6oywsWw2kmp/Dsixpj1XToaqzTJyFBhgTnH6SPCEzhi/mGfUAIoYlhKAVPX'
b'xNCGGVdM0uFqtxgqKmk5NEaERXAoYMtU3EWE99rp7FUzoLpQFbvKNBGBv8IPolAcZdBqaY7EKBS3iZTp3ZW4ykKUae9IxX9YNQNT'
b'liUjR2RpI9ZTzoCCTmRQEe0IMGVVCnYcr1J7nKWFs2ncIOOU86TTBSPnzT+dxSEs6zkxH7gZm6JAtFLWC5K2edgbCHmc8yU5k0A6'
b'AITr7h054xiHs5D3XNmPdiy8ol9Ez/IitZ6wUiITenFKr+6YaGsLk7HhMnufIhbIsBhRGCwRquoQUztZ7QLCtJ6jdpGyAtkpTHHC'
b'ZGDEKeHwzP4CChU7ICytGQlYvVWwiHUtbZBBd5pwKYUSsE3mzCPcOCOZ0qT/g+tSS8iAY1LEIu4ba5Qturq4dMyz2NWFSRnhGzAq'
b'4Tr55/1QTp3qEfnr/XIVF3uwKiXic+NU5x9T0mvc+Wv/RXCXfEZLy3CwKNb+xHs+mDViLxnGhUsphaSHi7d0pizdDaHq/WIW7YJI'
b'UtSZi86a08Ojq0JibdFyA+kuhpAu4eeFrr40TclLd/M/9LzxfhvKpqIdv4h2+QxHolCi9B0hVXoTaYFHN+muNy+slI+WuIn3JWD9'
b'CYsJdayTlBUHpH0nVRvgwkPtH03ozwSPsVHYHVago2giTlrRskC71iBIC+sQaDqq5EHTMk0l4KJv5XBXCj3Y6Ak3d4SwiV2ibaLe'
b'uBFiapBf1Z06skp0UZ8VJaiwxqV6KUEtJWFhfH1fi+SMEMPUbNrNQ/taUp0lLIPFkVQVyD8vKnhEJkFeUtNOCaOwml8gszPAlP8k'
b'pi1bVCR8H9uhCM/EMuyIH6/auKZzef44cjyX4Nf11E37kUkVxZmQhT+APR88HN4ZWaBk9QdOwSNrC/15Uz/zerB8G7S2Jyt5j50x'
b'GuYMceGNS7ucWeRRkrnBUkTvOyETVtG9yb/SvdZQPyhfYrHLKgh6UOZf76YDX0SQP7O5kztYURdwFhpVoGN2ayXk73TK18Y9z8YS'
b'jE4X75aQsl6AI3vmN4rrlO3ks52onBYc2TliS0SjQlGhpKDHD+jURQti+SIGnynvAjGuLaJK4eb4cRcTBDpTcEdCujgAqgKR8HT9'
b'zqgxygEqefg/Cvhg+W5CgvAF/RCJRJCBXxeDFOD/YowtyThDFMOenRjd4Av+PSunb2oDr7EiEOCcBKbzYofdLKdgWkoQuijsAGKX'
b'Rfb6L862XFkhNlD8h2UoRj9gFxl2M4WjhZAPTNZ02EXhQ8Esag8lAYjhwyI7JxjdXcG0VCGGpFMxHndhNwHdTKR59Y/U+n8Y2uH/'
b'YeuXbTgKv++ef3uHTGHboC0X9Tpfz7iTvR5CjJEJ2YsIKS7dNMcTm7OZdTPp9WEcsw0vGVYyyNgrgkGheZKp+ySr1Tqhu8bvQoGZ'
b'atg1Lw9uN/oJWVOSbaRiMiCfeTosBpL1q+OQe0FJ6+pMUKHDO6tLC2FkeI0obNekWag3opnnWn2rZat6UWw2tdiZXtat0hO1UQAw'
b'vO1bw2qqYZpmN6VAg3rZRlRDKKiidtLFJKrG4vCaP7aYkE7aWxy7KHjVIHhk22JCbumSSvgCFMVIV3RLDEiUowPpTD9vGGZN0XtO'
b'3MTuWEkD7aWNPIMkr0DbyWfzJijY02nUwmu6BujzotIFFFbnN+hAX02otGRCykAASmuH7PVjx/CuHXTTTw+G5uX6AkDn1UNAJJPH'
b'Hqhykw4tuZjeoNJhAW28L7ja9b7PB7EaQDpn3FdrE8tqoFMLUqYspNAkI0/bVGuDCeda37E0BSHVAHEKl7+tR1aK8/oLVK4kkF8R'
b'lg6XyhAz45N4Kj+ZmBljxFEnJrxr4KukVkzrm3w4J1JndB2Vajvce53MgF1RYLAUBlRJLA4lWlLpuTFt9M03mysqKtV+jxNV4X2s'
b'bE1mtACiQHg7XxYpdsr23/h8NdQfZkJ1ObCgrl2ieoeZAyONE3qZkb+PtQq6SlTo4bhaF8okdtJF2nV18SnwGombSycP7YSWcdT0'
b'EA9tOwPfmefeqq24zMIP+KZvPeDyvthhaTh32yFxpc1e4SnX4sOs3DjzvTKHuKjz1/at8JQJJ3B38TKsx6t2l6krNlviriuhM1bu'
b'0JWmPFrg5WRO0C3730MZatPXPvT0DqSJd02s5F/gXfMcLzyKM2+HucKz+tYRxybueRKUR5zE9kc9SM7ZSa+yJqCTKoto47jqs1yo'
b'CXxvd0o69MDHh+cN3FdgLIY6x6J3Z0kLtxrYNX3ENpK9mO6e8+Gk2h7ULx7lFEDuWTY2xnn0laKVHtRWHslNf17jfgPv/T3WOiLv'
b'fmmFS7j0TN6Xo6VeWc3k/ZuP701NfXnQQQ78HufNQg4plhuXHfjWeCCvr9ouzUAOYTbK0qIIo7cog4ZWFSc9xLP94CjNeDfeku4o'
b'n+g7v1HIpMUZTndzOhQoc5kJchDyuxtUxhZec33f//JF73ZH+3qLKPrYr3Xmh95GlN7sWU4erTcg3FfgF0dUF5TsXUfSGbe4dz9x'
b'fXPXKNjYRwmUxOueOPpqiQP4zfgHLwTrn3W2xMw/FG4zfvJ1vjVwy1vHYkIPqriauNHvhrjv82HUtRrf+MFyXV1U4V2dnW2B0EJi'
b'/yL2AnyGGtWihFqCEfbbRe/ONBfiGVorwExWMJ55knoDzu/Yur9TTEbmbxaB3bDN+4aWbJmJ52KUgvVqJRTyHO9W4gbX/e6EamCi'
b'213CDuc14R5vtkBERa/wOijlAy2luvm+3rycfM75uWDBMo8ejDWI+8o3O5viHTpK/eCxW7TT0na2sbWiOimHXWB5sRIvV0cPTpzi'
b'oxtnxalf/3BufM6a2xHXsQIXl8cBN8VYKLV6E+gYkWorPTo4ZL8H7mXU6LLO7Yn3jp5shJoEV7Wju37jfB6dYxIkvtf9RjCZSLNj'
b'rj8jGJuOOvfdv14yemukVcYPTjuKHyYn5eUNGcQBv8j7fpdXA7fzc4/O6sIgOL5+D6ZhwqNkYPEmCOqXD3MXbj7VcQOvNr5Xc0uO'
b'8wo92TvVtX3ZpfY4xwuqlwfS9xXUmW3hsuQGUcvZI4MqLFUgqEKN7ValCrFy0Yjd4pkNyCR1maR9ukAQ34mAzW4uh/lW6ff3gmvd'
b'JPBIAybW8ESM+G7sKkZsrblaa7Bf64GtsoYws3C7EIHmjtdLzBI7YXX6lYLibFAIVaeLdIhpYEw85HMDXHQzCHeXMmhFj+qeLsvx'
b'VlTfHg3dtMKwZg+xKmchbC7LQdD3do/Lnt5rnOPDtQd2kTe2ut7kozt2v65XFd5BHdeWzYTrmBZMv0diuddxWqDsNkxE5l5OUUfS'
b'1v3ojunJXTGbqhCw11Tm5rwJHmyeC+2VMz+oMfnQqdReTsdYqtO4eaqFgLuo9lQ9R5M+FenhtJomAiVmpHcd/f2LCnr8PRLltiak'
b'52eqvJi8Dzo1MJMqnZmT191iAo2JgGaUqAnYuQhAq89GWe2c/tZ7fWGl1jzDu0bPPl+z27kA0TZXVpDCmaxgvRqbGSvXLvotWIEo'
b'/vy1YsK1lta0S0mERQWyU5IVrQU1K8Rr7QZuRWCyKPe6zxWbue4zKJcBphpMrje9Z43frV6F1RrU1mpLUWGD16q4kILy9Z91LpqK'
b'JeMKGQQxJ3NobjBITpDpI+HKXIXVEVbH156xqMd6X2mOx6IeKvqZ8+AUPK4l9s1Vvdd9tZHri1jbBtPXomXIw2t53+1a39Ik8yUg'
b'YX9zCdP3Zot3L3/SSwfSpFz+rJQuY9bD6fJWMYOqGu7nMSyobu4SHI6Q3B2XOpmw6py1O6/VrQMxinscu0D2fAbeSzEbVu/glsGz'
b'o5C/dS7T1EoHCRxOyk03U46FwF01LcLaOROmCX3goIv+ez5HnmJx0BOdzAp4HxjGZ34YVe6uPXClwJIxQyBgFCZvYeQIJD5UdhVW'
b'viMx0hiMjxL3iaXkJay9PeJOE1nifb+TdO4jCisIJYZUlvGSBZbwiHMsJeaBtqoFOPTrTrUWnnGTM1ZRKyRImh/UtCU96cnWMMvI'
b'm3mtqRqPI+sYYaakC8vl+4XY/zV1pa+LomzeNX7vnGsJxAq6iHcpgbuK+ImXJBaINSQsZnBv2Td2Oi3WxF9Jc5H9EjEc2kJ5QZvY'
b'wmsmXmsYv7fXXEW9nEhADGXJwP0G3XMEHcrRER7/Q9d5ZdmSYzd0Qrd60Zv5T0zcwCEjVS39SNV4kbxhaI4F2r6wWz6BjwXhHu+C'
b'nd/rg91FLdgnvuCWbGMUkTO+Qeq2QrBYvfd9mqr9xHBQQRteOq4F1z9X2/Sd2lDHfch6vk4PeLrUeFAq3vyi8issCVQRCcGumBNc'
b'HQoEDm1Aw25Cz8qo5IfWGPk8SiofOi5qmQnQs9/LMJpSVXUqRHDz14Xj1lrBAavrCzjySRe+g+Q3FdC54mK0gaobRwSjEwyMgpJ9'
b'e+BGPUgIu6/xPeEY6mDRoefo/fHwVU147g/fLpukEdSy0EvyJj6zOnVtyoAtBOTMRAmK45GFqvZaqEU4t9ASUX3QNBQ8AnWubkAD'
b'3CReuugjtmw9aJrxW9uJkdFp5VB7wbmtnq2RDXr2IpbsonPMrvjACl1JvsKxDkYQaRhWJ6vhGTMLWJ3ngkNzKWBF9AzvO8iayrjz'
b'ho+3G6tNsMxJwXM/eOX4HHu69z9QzVrgFWf7oLJ5kbfnm561EetEsHYUBdcf5oCqTMSSP1SBZ6E1dirOR0synymEnkH5v2A3DF84'
b'BwxJ4R/4oi41GJI2m5YoRzY4spEKZKcSC00KqgGP2nw19fs9fQ8ofm12UhjYPXZRoFVX08VlQVpgdtJwZNCf+rPk9fImk9k2c+q3'
b'n+N4vyS0FLQwrJpEw812N3Bx5QVw8JsKrkFlAhdA+sZmPgU844QXvMsde9ogA94ubgReyarEhuu+aFaqXKjzzYKL42WG++wXtvTj'
b'VJAm+G7oXk8xiHSA9rhwq/3CWeJYgme4J8CqUhC6HAgGRYhZpzDhibDjBTskJdjkv4Kr00hUDea83iAVSz5gn5SCHRABba7ONKpj'
b'1bCjoYJ7s20jTynnD5536LnejVSXjRcpJlhuLOB10fYeplZl/AV367MF3OaFZ//QHU++vBsHegc+e1t5qFqriwrd9184xz3v4q4H'
b'PYo2PUyVc5Ll9aEtDBu6899zj35NqbodCDLsnCH2DpWe7y1pyQiOPtR4ef1eXft7S8cVufYi1BfvJ0XBZNT9lZo2xwW4his56Qfn'
b'eQ3o2fKbe1VU5ILPefgGqf2a2yHkHRN1xS+izvHN33mt3F3Nv6e1sZVGE0wPxYNn6xeOTC6LdCtAVDIcnpHKFVx9NXRWqb0lfQ6Z'
b'ahiFlLukjwkmz1dw/QZpDsYDB9Wn4WpbtKhEeb6tyNsFcE/fBjXb/cXuZBwwAsQBU/zYHzxnu7ADbIKTU9DA+21bJCfuxdts54Jn'
b'TvEwIzl3Ivg8ZLuwlRIF1+Uvhkaca8IND8U+Dfth1LozY2i6fvuDJRwQcN0XPidKvnDvH1z6g0d6cE/305yP5OQ3cIPi8sK2ANQ3'
b'Nfx9XXE6H6yt2ahmpdAqBhzDruo27G3BqI7HpVTGvmPUD5x+lCrOj3zhMdeFi+Nlhmt7aLtgrZ7WqoaqH+xkiOAaIw+dCsUwJR31'
b'wW3Hk0BBdK+ee5Z7tfc9ozXPi8aRDjze7VFD0x7c6r0673hypo26K/X+j+HXH9z3RbsS90LPBhGfdoTotOC677Q5RrCNw4UlPe/x'
b'NTwPjA6tDME2CkAJe98j0NKygvN+Y0STzfkkRJyccFiq3qgPbjq+BJuhHLju5pzWQtdIAQjDxSkEYCf5xuQ92VFOYgezqSy4Olwh'
b'xXHbnlN6IT66p6p53tVnh2gXvjdINb563EnMUMKyHyyVxoDTuxr+qIBR4Xqw6qYNOyswqFufbgGX4tm23d3wM7vrE/CDLcEwmhRF'
b'ZeAhV5/MbDAoMF9S085qOY6frFu2OSgVf252O28Dl0iGHAW/152tCKttg6mYk2BUbHTHukeRUSVYdAzq+efiZBm8QfCwBiMYpYhT'
b'T3g2UQiXmu3G6BERWMy3ddDSLVurIZLoaRgC5Zp64SziPsMmUR7uwVctCUZrdkhQsHcQw3N/z1LSjcRn0x0YFgFQwP5JXgftnjFI'
b'MJsbltZmwN4XeKfFcXTeyLLWlODafCfApb7vUvOKL9BCTcjwfk9pP/R82lZMySbS2nbBY13Pi/Z0ZwdFaNmzI+NpX7gnuWWCY+02'
b'Mb8p7MIUS06RGl534plAgllq1mXP0uwyMMNTGRLB4W9MkR/VWBjDZWtC5xyxLs55EIuL7VCELqy50lxmMeR6OJE51X/3dpDmMBQ9'
b'4xEUFTz73RMIafS7DY1hBkck5cp8G9xKF90OYGs3XPmeluSrWsDUMMRGO8r6tuWzJuPYqKGN5YOg1Hzh7yA4197zAfmucQ+ZplQX'
b'8AxleMGz+ydp0omJutQkf8eezTLacVzeg3FOdxz7yE39DjJdhOBzO7cwkgYcQxce6Ro4o6X12QSumwOuMz8rJI8cB0evPjMFN0UF'
b'BJc/V0vTxXCenz20xgoLp6f+4P6ZgmU+kw+y74sO6wyGmzmuOdnW5zjWfH+x1PSMp13F2WTjeLVramGpXnj+gUfN7QWd1zODz1QL'
b'x2AFhSNGczDmyXova17vIrvWyv5CW9d6zyveFFt3TuXBztMD92uZqVxzPjcnj8+Rm7tcT6l/zmBzbaaEbP74Ii18kWQGr3eD6Xp9'
b'u/b5Pc31Son6vduOAgW5jtfCJk2hbJrgYFv1e205PN5NCO19hVyvybA/z2BnL5FkLaH7zdYWZ48tiZ2v+X7O+hRXnz3ozYcODXHA'
b'xfEZwX2/q4N8SfHALZY3RTRWGS+ouFy4KNjdgoRFUAUKks4VZXOGy5oXdskWIRciLtmxlXUD4PKQ+ryo+2cUn7EjpvhM6/vFoLI4'
b'mwXXFbHQdJ7G7EsEefoNbqWQwjRMqcYNIJXuUHyWsF9/sOsIp3gN2g0glZL97Enly/2DX+R0pBgk44R+kaz83TcyHS/uNV8USpQF'
b'ETzr+8XUssluXNr6bnBGzEpsPQ8Tl5uwsfd7xL36DTvWOsaDh8wf4GvCd5m6zBEimsMaRkYzRhFoD+Nb0pk6hYiJUlr2UGQlQalK'
b'qYEeRzg5KHv8Tb/Q/jRAQHN9UdnjF3JAEtZdYa4Rq3UiTqiZUxXWreIXJKxLLuOibbC4hJrAToHhJKLyxVJN/YWLizxPofkGlkeK'
b'OyhBbyLUwV5A+5yKTE9R9xNC3k4BCz1HXcSrU34B72MyZL+wtN1abXTFa8zunQS0jPHBxoqQpEC9Afq4S7kx9zOflFUoysTU9sHt'
b'wju99EZPEYSedEb3/sH9Bu4pHwh4VnVZK8yfXD5m2IkWRf/Ty7+Qa/5yBS8pAFwvbMlKRUzdKel8Qx/tg/eF6+w3gYW/MW/mI72H'
b'LOXlX8hVPtgEVsAt/C6yE6mUSBsN6wsY3fkmfGZ4Y0plzBYbxnFH6s2YiRM9ska5vnwIpWCRGutuSRQ6UrnE5rm/rNaettenOlDr'
b'TTFtvz1lxtx3oGRh0YHFNgerQ72wRaYFb7PmOJkZEZCsRot94Tpe9Kyah1lwHzdMRsPJTZROPGzDY7kpx4ncGqEsRVRe1ldMekq2'
b'BkGOUsdpvPRufnnSddy8h7b4QRF/7nKzuyluTySfrV04TvasppK939VO41L90W+GuHVv8IKvOWJ9LrVJNWazOfDWJqqtXzRclLkx'
b'rGMWOJvSVvB2etyw/UrDmgu9ihFN8DEzezZPueC6TKQHPF2JUFXy1S5cLPJqOPcPNtrlMQ2jkI+UBzt7anjsC2dpMBi2aqfhVj54'
b'+7aTBMZUnYbV5T4OwdNSA4YV2BTcXMUPfKbIunAQbQesselXSVHKLuFfLWrDQc0ouN6rs9hLArZApeAQThBcNHkE150uXL11GR6r'
b'PFgnWYdTrqYV952LM/WCy4e6NU1okHgLNh0ccNmrxv2dvVuRYcGzuPkgi2dtPzh488QIVHw14Yziov+E5GfLD86uqk8Osl34WPXj'
b'TgfXEwuu3jM0p0xiILiok1lwsoEqOK83MY9D4/eq2qDmWXwWu2eJ0Nnmg/MIOJkVVbBJ1wPVNxDq8si2aV7Skw916mmiGfWXMWyq'
b'HuAxRWIJ3N2TF7CdaGDns84d4BTpEcd6L9uwTCChY9+LG3yghqmJmA92mSbwCkKpbardaR8fOdIP7o4TDN61WUOAId0LOLkxzPCs'
b'D3YnZ4NwM2kjzjpEPVkNd4dTBOu1NlF/upAfuPj4NewUqWAn8BuSEcsbTIaC0ryjjSz7GU99SSrwNOdHp84ha7Zmd0qbQwWvMnkQ'
b'qE5z0GJw5uZl4kCoPC8xBuTOgZ49KscQSHJlD7FMeCNwaMM1uN9dTFP+i2M+GGiAl2wyw/s+CSdXjScpXjKG1Qtg2H4Xr+MYNBZU'
b'IXTknl3DsjqEBpUNH2C0+12gVL5vuqrczfCyycjHxRoe/rjn3HxTYVvMWHC3HpzmZGsiP2WalRlXI0Xr/iPgFtQ0FDSfX1+e7227'
b'JNKwqv4Nu/JDq7Q58sTCy06iC3akS6gj/N5bhpkpEwm32JzpswvRE+pnzbvVRaGayr26x5bNljju3ow4ZX/7576HRwqFPcE96E+z'
b'yGjL3Zv7zHF1MYmy0FX3vOh6Z4S6VI0O1+P4oLnX1uRv7sMq+HGB63oHocvEeJQ1Z32naSl5Xlgf93jLeCrzvqQZhyZfLteLultb'
b'FoDZ/WUBnL39mhF5qs7UcJywc6owc7liulU7K4JR4jHcyXdaDWD/R9zMDSH3UB8yVi5qGV6j1r8U1Y+7zYTOuBYW/flQSTeD1j7q'
b'H7QHOus3goqeGqadrbWLBuiSuxhACov509jyLSzf2GwhgiG0SkfUZt14qMochNqOFIoYu9A4VwJMJcCQI6iU16uspUmkxGXq1f0Q'
b'LVDLT4Mui8ZIQ9G5J6FLhctCZ73glFRZk1xXfQNMHd9CQ8cNtEukEV2ukMQRqGNGqNuZQdmLs1BGGg+V9yN0PrVgVP+G0aDXEXq2'
b'4hVoy/cWzhRevrFz+I76UClvCV3vznqWWw+6o5MIVAyNRvfTNs7BVyMiSEv1CJUAJuDc93YRBehGIRl9qGmzQEOxoqr5pvha4un5'
b'oRmDVmh5t5taTf41dGTLQ5MEXUFdS4OUBvuvr4Uz7EPhzzMaLQugY7C4QVd+Isv0hI5AQyYZ1N3WQkMrELTIWDI619NzVruRUFe6'
b'GFWxntF5tZ9pwvNTlCiZNqrIfaD1KmF8I+zQ5BOa+r5oPMWQP7DuncVbR0Nx3PcAfeBFy9gxwnQxqFFRrwi1sQvaphoBm7hj3p21'
b'KcEkod+lXaeRwBS7CGiJ280lNCRBKeIPND1BEFSf73QI9R7ymw43nDOihTokReZ5pnqbBNJ9N01+LlOvlfdT4tqWrHGogldstZ5j'
b'kvb5Lt3ORPD7wetnQZJ+P1kUu+iTHQ83Xm0aO3+f977EY60+be9d78QLzQ1NpnNkx+dN5r8Q2qy/yj3M9a6d+S6f8EC1JLJioHre'
b'Wu5aTRahkCBvbXe1H589pm6iBeuiq8SiSsFhDdq6uhrZGbADLjp9ojgicpdwI0MglHb0/XYcNX+BznY3J5T+vDkxE+6PocXhjazM'
b'P5upJCS0m3/Pu0pK/i004+/GsIfojThQIrtodA2ffzNkO4TGds7xld7mtI8N3+75l9p37Tsr13f6TPV267Rd75hAp8xHHdXdO5qh'
b'FuvvJ/XmkE0SSJNqU3dJiN0R0evn+APcISot1iv4S9sQc97980n3scCV3pgTrjhAWqdGgGPTI9GkxZ4v2JCM/jWcxBBYLuIlPt8b'
b'MNpRBA6MN8CrXggI+ajA83pNF0BNJOnIRvtSWg8slDAD9pgWhVzDzvr186HHxY4P2IWdD1UCJPs2Ac/Xf0NS1ZUFQmxwQekFCOzx'
b'QJBDTT8QBIEes8gfEUjl5LhgprMPcMV7Vz1q7sZiGwFE+xVshrppwSQg+HXAsqOxu0jB2b9NcLJfcEDNAzhD+hKQujeBfYYKGsk3'
b'ag0am5ELzQWqaAfweEb1gpUqAcBoABAIATcgRIQrwK45C3vlOb7ulR22VYF9hGJvJqtybCvAiMlK6At+9l/NSgQ9TbCJtVNlxXka'
b'ZynZHHOLTfmsh9vkR5d/gL73DDEV5WgFfbwgNxCIBSbQxe3qtqPp+FcosTOrkVvwSK0L7KF7uhGFTQLTdIWbQW5TYI0eORLeVBNl'
b'KqdStJJZCFLYctx50pEJKeUvE4ifYz8wQ1QMaCZemss6PvnBjtXwaGcQY2gGXaRyfvc/GzqyX9YpXNoFC7XhAp19NKn2FGSNN0GZ'
b'4k1jwWii1hxYOSeeghPcAslkC3RBKLlwEefhPVeHPA2SEBVohtTZOZNxy8+3HS37/YidlXpDgSaHEDjr2cwAu3toBTY6lgXOuLIQ'
b'RD37MfMlR/0hYEffyaBLc7sVyD2zULS/YMboB0yeBoBJdrxAs6kKHMiN8Ovb6S6B6nsDPMvdT5RtPwGWKMMSOAnMVW36zul3TcLs'
b'K8uHVdhQwFI0WCErOyCQVLWBK08EJtLLLtnL8df0nvmvR/RyCax+R2VEsSMgdqLA5SCzQSamQDfK6Y4ydfkVn9hh+y7a7d2NRRE2'
b'IKLVAkv7HhxqTYP24PXeEilP3vC9y6JiJ0PrQdREejNwy75AGhuE3cdGLXht7yS1vz8e5YLt+2BSkgHczkkbJHojsH4Tq0AMK/Dd'
b'D4yG/u0dnWiabBCQ1fxEiQ2SQjLoQlfN1ekfP2D6wF0CdJpNU73TAcQPtWh2FThrYK6NFo1x95qYdX9LasF/YjDf1QMvSIBRJe4V'
b'GQ903yUUj7SIgBV3SgjsyXMaO6HdRd45i7OYGGIThMQS6tU8Rcz39pwp6Eo2eG/iS2RZDPP2854NZMUfj/42RkVlDwhp1NtW8Y7Y'
b'V8do7vtWJQRFUIVimThNsyZ6q7/ips58z4Tj7OmgeAq2WQo059blELjqXlrJ5wjWk6/g4TjH2Tkmio+zmeb+QGwLQIdJBRLqB9t1'
b'tofhlTXLDPYLor+O+XUW64dNn5o90gSAFHHqyl1L+kCisQLvr5wto8l2293KewJlewJS2HTBjSwE4HJftEGK7pv9wnvgH6tm1Wvl'
b'PZCuF4O1X7MGeUSBlELkB1L1JzAiNFgr58Kw8tp6YClYuIBh58uugU1LVl409RfrzBqzHoaw83/819PqKgZbGI5n9l3wvOsw6LqD'
b'ygbR1BEYvovstGkD93j774HOtuSn5MJnD+J1C5ytrgfObBsTdtkLVjo2Bbrq2uZkGoE9WxShqJ/YSsKhE4j1ZDA/U7bDgiMw72sJ'
b'k7yNP3dGSCBnvX5nBwuJwBWvY7vRUTZzQUBBYGrXEj5bUPGfh0EmK3z6W7QePqpN874NzjqfEb/DOg5GRYFwrxm8pjCtf8RLAGvJ'
b'+4EjBXiRXWzCtxyOsMDmmQUx2fNJdvOv0APQH3g2EYOzX5+kFfspOa9eHtZWgP3+ccO6ZPoHh7Yw/AuD6f302SyWfaQxvhEnXKMC'
b'34VTfTB4WMcyfr4YppBBd0YKXOHKUYX6gd1W/WjjOWgTO1dgXu3+uKmFBX5YphtIjmBP/YHkIAQ6cwpIv75uM6OB+UAKTgV6W1/m'
b'duz2TXfwSQns9h7SDtIXwIUQtLzYMvMH+pYS2SU3v1P+JFmSJTUlnXLCisRrChVgF6PmGmxHK08lqAAfy5Kmw7wYyi4/chSWBxIm'
b'YSkw+0JTmvBUn1FJGg1eko8nfg3mZlthU9pFPVQ0DXHeWh7o/SknzE8sU/1d14bkhkaJskawglryUtPpg6RxRHLUD5Zxms9q3YrG'
b'jIdR+Sgui7ouVijNIRYe5qiwMzF/CqXn97fwTIHNqNkQRs3SFmnFDOys8/ONNmHY0R62hqCwomW70MpLLjZcF2O5CbMsnLA6fd1y'
b'AMrYWIKCg1QQNXJbXTzlYcTAN+/z3YmpLw/WneQKbBjzuhWmwyhTUrRm+wNKGCYHhb1BiKMAu5sTPCTqvAK9hRmE6A5wBcuowZ0N'
b'hqFtIwyo3MobQ11/fKzR9N7rIGuX1RD0XgXilMXgeq9b6nBgOxgwhaHqm6GOsoK9PxVhR8Dio8hg1T3OajoBfXupCQKeA2p/EyKG'
b'7C60FrjRh1L97LrzOo1sYaVV1vsQ9A3r/c5c3qs8m8vw4xz7+P049mE8eK7fjI8rWzS32Vjzvecd7KOysCUFRIItjHKB3WPmNvKb'
b'zandeeBItsdsQ/NlrPfS8/lfP2WI8xvwfClhKQqYhaFjBv/JftP5rPrOqkRz472ztbXaco7KpHp9pY2X0u62RPHq1KqMaixtQdQk'
b'Lba7WL1EknJt1vJ6exCpYGk01LeP1A4hgraW0t5OijG8LiOfIA7mn4gj1/2FSXIcrPvJFp17VS3pRUnqoCyVjoyqtKS0dPYStvEB'
b'k9Gg3skl8+MSthwv4mxZxxxq8aUNIngs0AaGQLX+At4yO4HIcAi03iogWVWBQSxnjLchzPMEsCI487MJkPsHns8g0NanQCTXBPbm'
b'/h2DyX/erQxpEC0zwEdfI7D6z7etG4Pn0xaqRPufCxXCUumoa20FEqGRNMF365OQqzCztMWtn8UAGJVMAY5u0AS/o9AQT0P3VorU'
b'dauFD9S1MeEgudqwIOtxtr3z1Zg80SpitEyjZ0//UGrrhAbLeqAolYFut8IANoQrAc9Zvd+PnXdeAp2uAJXqAAr0WeIO4w9IhErg'
b'cqGwZAtouwPF8XsgFTkGu/sm+W+53tmqBik/FBEmoc1VdkIHOqxCqem/6Ex6huo+wosuRLGFrpgW+m9ooYXudC89/ur2jdHivB/a'
b'L2g9MIE0/RslVfDQHo/bTespULkAgWdqvEvPzdRA+7v2nGnNA5zV1+pDMYmNmqEYlICwH4xA4Xgo1eRCl7nghC4pyckv8JwVGHdw'
b'HIj3tDSi+3GpPr7fEWvEz7BDf0hohStGaIlCeaEkgHLkDO7d7oFAo9DqHn+jFPsYNeHeINOBMMuPEugcih5C1Rcf6O4XRfXEaDOb'
b'glDUGQId3whraI42wirzQ9eIEfrtfKNv6UeN/euVELg1k4Tui+KmrUBLtOVRKMK2YzR61kCPR/iu9U4qFMYFo/Eam0wZYsgq/w9C'
b'IKFTHwJ0rXftTlqnoO4jMtpzDdT7B6WyJI8MlvYGIKpYLvoa8lbPmksd/8ELSmgdK1BHo4WeD+UbS1HhYnTda1ePvjvMFqpNhQ5H'
b'z4xuLcmuZJRbAlBNI4cMg964VEygVNsZzfeBZXVNzxDkh/q733OCe9zoUBdaanyKFHrLI+qL/cp6+/MpUH0N1OLnQtsYfuJjFb6Z'
b'g3yBX+QOIh3NhhIPjEF4W1YbyjaBdvcFKM23PRvP9v/NUWo3As2xZYrNZwfa+35rdacZO0CPRmytNNnNRVLNb3vdXcFA0NrSt4Kz'
b'F/sq3/oV94nAHL2I2vzafnvj266aLDv+q9opEXrsGg9wZtXbQjo9pkJ5s3dYGvhjd26p3V0fhok4C46Pe0eAcs/3AHvM3dtKiZ0p'
b'haSvQDHeCR3OloISNipxHra3wScRRwmdYbYIHdqfqQmK/uWStZtMH9S5xtmX3awSaI43Rv8OliEnfY2eLYPnUAcsu1/LpSFfW8Q8'
b'lx8ENzbmyN7puy6F3RKmQ1Id4zVw6rM84GFsAocrjOJXyNyhZ7WevTepu8A4a1a8FyjKR1ls5VpcZ/mnaXPPWZwhLTuyZNLR8I5u'
b'fbturPqXzdqWpV7Xd1CY8d/oSAu0QC8YkVeJ5HUrzQiT4pko9uOUMvNcLZZwjV4TcdpNa5vShK1JA6k+eVe5PiOaowGPJSsnaQbn'
b'qsBJDETOWHYbV1ZAdfrKbAbaYaKLpit7tuCXwBpOaA/2HoF9dfmwx/yMpyQKgoaYtG9dMjAIl9v4SGprudh4WLftm2XlDCvnZkt7'
b'iB2yyCoUc5QPeIP+8wvCN9lnmga3OcQEHrugGwwynAIN3fKVe5olVqAy3wIdbITr0nVu8d0utrRYwYIVhG0sEXQBJOoT/Jxr+KNP'
b'lyAIImqrFhQzRoBBt+Lr0GATqOStLBvKc+x+F0JtLIms4I19sqKQp04M2kbqxXpceDZiO/TI0TcZzdgTwRMo1XmCT/Dewgkaf36M'
b'ufjzGuIVAmW0Yxulh7FpCyzBYySwaYOB48deZ1HkEZnIAiNuec8zLxadN2CNWj1ARPcuWLfOKZUCvvfWQ8cXMoz1QPjMAbs3N4Fl'
b'BNh6+sBiOcrRvjGXMkMZpzzEasC6f6bseUlQWboh6bz6mwTV8skJGZyLZcsKpz9QIvYpLOQ+NKtSsfLz2PXStNLd7F+5XjMTVQTj'
b'ntLx2JXgyZoBhpBN1SRbv+Brmg8cNUIro17+1i4uXcA06sOqVzhUhOUtMjq1BYZci8AcCqLJPEOxRocjMzv8EC9xh1bOjt4fVrzs'
b'werbIIw4MCCky1QRaPMfsGpTTmIWeX9bizcxOIjudqdWDgl9Bp8K2PA7O5j3G212qrkAXH19O+D0vpYscOG9cnizsqKvoewA15nD'
b'9e7Tx6eMEa97ILDE/dT6rsxwlTka5Yplgyq6ACxvS87wAAns8+3yYjhQgCt6VOGc3tNbHR0u9YHNWx08nu/KmR3Lmum79zMZd4t4'
b'n+0SbVPD4q6k2PsDmxfj2a7KO+HORi6se2Mzlq0sy9Zxz9Ez54f/egUVjMC7dpbr6QVO7XY6H9e78mze3n1DKGqoFY8wsBhXe2kP'
b'DNX1HmzIAmWCcl5b/MHYspR6p2bNAae5glH2WDoSarzMN4hoX9QhL6E6X8Fy/SBNJEC7Eot6r6wPRw9BDVKJoijWDLR8aPW8oVN7'
b'+YAXqnkjbefHCTDJbfxWVipnfuCZ8wL7Y5g7593ZHgHrelxtRNEDCzYwyrPh7IGoA6KvBx7LyWAUaSQpthLuo5E273cljPoGg8lC'
b'4W4sliliJ4fNsxkVA0zRfCkX5swHwBzBcIEc2wKbCQ6yqhzOTgyFSYtUgcDjzQrLwXas3HcWVh0+DGwElq7Y1+ron3UFYcc9aiaB'
b'b4HB6DjVtdpb4c9hupoXVCEX4LKKve48E5iiIaOPBybo3cWbEnTgSR530gvmFLifApaHLnB9dINnLvCCqa6LUyDpkN3FoLtjmDHn'
b'5jgRpb2wvRCWArIlZlcK0q4pjidZdbAaxAigeekkKARALhXDGBRTZja4cRl2VZuLUaqN9DiyTsI1RXTOYqoTLhpbbBQ2ZPK7tbOU'
b'/AIBS6JOBrCPB1ZyK4C3fAsQRiKDtgxVTUjpZZVi7XgXwhlu0IFNgRNG9yoWZB+EAvn4gN1xNoGux6F4rn23uWgPFmiHZyrnSjka'
b'2VoLQBmD+0Ggk+UCpYpclRVu70pMVWEmMha2W/VfZ0dgDBIpqdJbbt+VkDlVuslciWrwmH8G63tIWIt/Vd9k/4GWsfLufKL0JrC7'
b'tTDAMxcA71ajP1dFV1Xuo38gVWvywNN9Q5PwPuC8GVCBJBmrCcxbgOcDTP05aiDlA1MzGKWBLkVOuvky7WcLnJTUAA7rVwgc1N0D'
b'1vdACEYICYp7IKVVAVMoAAikFA2sl/uIhTv/iXljv3uE4nIanG8KFrG2VDXG9HellEQE+mwXqAZuwB7UO83kotmgaavJAtXelss2'
b'93ppu4J+meqlejCVNzHgjMWfrxzJJsAzX5rAqEXXDyWyUoDtvcqzUlgUxDlK/bMott/RfF8cgfMVXye9l5nII1ZXd715WeO1Iwx2'
b'X8cQQx4TpgRJvUBCXJqE77VTyhUzOL0fH+KHq6ocfz8+jOx3UVLVpFI25U2VLRF0LcY3qY5NuLTo135TBY4TDbiL298FQl0usIVg'
b'BeCkscH7yJvR7GfeR2bIM7AxFlWWTmmrzwvCEG9whJuo5sfz68h+XOogwE3oCVCtxdpv1Ql7vHL1ROalygG1pXJkLfX0Upp73lIJ'
b'+Nxdj97WHLR4jHEscrFAZySlcAwYvUmIq1xZwT0cUmiWkpPyTJbqxHKzL8dOUgNkxr9y7l5wcY9n7uqhWDE6XBTbWoYsIYe4BC+1'
b'8ggu3jVbU+Wwmv6pei2OczcVz9d6YRLLHlykIurB56jOLqA+xgJZDzWRYykXp6SAO6oHhntvOnk0yDa1hggf4Nj26IRi1G6XdWp7'
b'Zgve7pRNCPhYiPlM6/8ca0racWmrpdRPREbcYoTibcaA0ejqGXVnvRhznVlpdNF0scAITpahOguEJJ36cGFvS17hwDD9XXjQLOLR'
b'WahSocypq/1eN3kOVzTgeZGpnbmR/fUqTIrmBEiQ45jXXoMM6+EwSDlmjQeHdEy/qYISXYrZoDmXqElISg02HRbbcKGj0S3S7BND'
b'VDuyQVQAo4GReRkY7/9Q6nm2bV2OIkzJ2yiHqj5DlRMuQhkJX7mXQLC4LEEJSc4YGkoFkdZuynW0CptID/QodFYHx6DQKfYj0ODI'
b'bWKBoMZVA5zvEhP8+Pplidd0Q7XobjnQWiWlcdAaUeRWJGNC2+4e0uHMF8UlENpUTeyRiUeqwXbrPOu+mohlHkazZT6a+1GgTtno'
b'Rzjs3dx8Uo1aQ8YDJ+p/6Bbb1FC71P44w1qe54XSdz2sFgy6mjq1IP7YbqBkBGTvu67damnUyFkkyiJBoi/W+Q7QTLu10ejQO6YX'
b'jhC1AWo4t58oNKlDzlwRNQbmEJIwIDyB2bW/QslUCj2+knv+lZahZEGcR81ZclAaYkM5gLFiZNW3QmqwuhpefctJLBMQLDWRwJRA'
b'h6jZV5O9qXdvEunkAY6lkeMtpxk1If8s8uKuBhM6RTGwVFIme6SlLbbLA9KHaYVawCQWn6XHzLG0WYpTPXm4Y9Sw62L4XExJRcWS'
b'U8VNCf/Obr1ERtIuWNWlutQQvnIMXKGAox97InUUHBtJzM9wHU362c2ZkZTTZ3uZSAe4qJgBhrSbuXRLOJCBz+Eu6++8oSmKC1k8'
b'oOcNsx2LK9/8EC0RBxOzFX5ctPAJPRuw0YX8VIw8RJlxZgv8R8HZDbrhCDOabIOec4IoDZ3pk0CeacqEJmIdQgd9OR65q6qWMVxj'
b'YvYKNs3Kpj2RcjGDjdAuAZWZFRWSTjzbQZbGGCMU2po8MlzpknIZW61lly3jTOdlVDGDunHKpDQxE9t8bxfNIqydBNSofdKwS42y'
b'7GXilTWtgNCFufePRNFcg1KZvlXEoQOWTBe2gJLvNrp04HvkLP5KxiCSOuXvnXNPptK5O2kkWDwS9ByQyShBGT0cI2zRFQyiMik2'
b'ojolCAndQBdznJ8QdGOEgdbtEExlSnVSi/90SQDKlwQl2r6Ett7CRa0iuOLVQWWy7I0CSm/baHbVQp0+Zs8M6EhC1xogAj8B6oz3'
b'uDBGJ7YnmN2S9TXPpijZzfNN+pkKWUkVQAoHDaKjpw8yRU+7PcCxXmMbqkPtB2xwndo223JCh/Q8O7uMM6d1Uq+n/lsZho58gZ6X'
b'koxC6hdrZKCMJmWBxvHq6A/oOUiXUeQh9SBjqu+NV0/1oLlMhRYRh3VSVhzuHrlLBe0MQZ+bz+UKGRt1/geVETzWRS2nDFosr8QA'
b'6uvUAHnHRlQR7liySFtXPFZPPWiSGslodRfocfnhO1HX/4ANqrWLsuMKbWoq18DMsireNtqkz3mhbw26xQjX1Eqo86IiAXZ2c36u'
b'0UqlDhbQgRCd0AL9aIysdu9lAoTkU7l2pdane4GZYiNQRLoDTU7T104PuKxQWYz77kN8S3EWmZRCgZEqDkS2ALqYzxaiV9xhZhPz'
b'RsVgGt6xQJOY4kFRvY5xqTaQ+EC1v++rDzpkPlWKy7f3pk62lBzQPw747B5oowBS6JmP1YZtbQSYtu6OigUfyhUTfsjyrOTm3Ele'
b'1VMrnj/ctWUCXo0wRal2RiD2EjMZSx2q8IMXKf/pk4CqplxoED9UysYL2Z9/5L8qEnkO9zMLxdoAqAPcA1OWuboV4ot71Csfsl7Z'
b'+Fydva0mP+ChJeG26gWPbbiFHuO8tBiXHGtdVzxQFk7FZj/7xlJNJJ0XNdCKxJDRvGLgJD5jBmD7q/Hx+GTdVMSUf/TkgVUqKVEV'
b'+peaciC1SutcPLpDRUw7UOqpp9EdtkVVYMqqu0Vcs/rS+jY5GcWq08vk61ZT7pKCvDeBDWTFRVU09RIjY6xu6xiozkwX04mpqaIi'
b'xOrPX9XeaZp6Vqm+p0M6phI8G/3b3eQcFBFyIToc3FOg8A4bTa7KrjVJC02cfATpVw90BT83MuM4NB5ZG5WInHB+XIgldGfxM+Is'
b'N3nulWysREwwdafbjQG77LQsBccc66NYEUMsm5TZeraBbgvRFqn96QVRf9FMd+5ylhzo8WXk3GGyzWAorKqulEbQhoPT200Ri6q8'
b'J4LMZuHii7UpvnSyibv52c4mHaxOyBRTiOlxJSvBLKSzZXrpFmWWqkHvE+5Ig/6JIIVzHIA092O5E/q7e3zWca01TvWnXHHAc4Rr'
b'dfEkso2riMmKTh+iAP51rtziHWGq57JeLCNhmJ8n4FZ6j0gGnM2sC+Lw+YY3yJIy9cjTNQcOlnJgfAQInW+YgT14LMMk0F48ZU/R'
b'VymPvyL20qx1rqJu885pozS1k6Tz8hcZkeYKCbGa+w2LnANK93/stojENB0YZ9Aku/ViS3ZIkizhHTOLDGr8qMn3EUnYI4mxh4xL'
b'iahE4Tg+vh5pC9eN87cUKZcfGce7bDUt5/lMSWTSO6YqbtL6YZT3mA1NHgO3c0wXf023bJ2JntiKIxNHyGKqgJfwnKnbgAqKQbxe'
b'k+YTBylwdP0o/08PQtLkx8Z8PmTcIQVDxFHYwy1jxMo7ntd5ZIIOK+5wQYywwGa0PvO3m47pnxtZ5oudNFLxXMk9RCikHReM30aX'
b'0PdD5A9eXOq9RsRR2PzHT0dOikmprYtYJgEfO1WKO+OCUdnmUvWm7hK4R8Srawc32n4z2MrX2JAabiZwTmWsrU2OI+q0f+75uhAZ'
b'YaDidh9tjHhuPwL+xDdv3IUmPqRSy7zxjk39taRXc9TGEQOBuw+Z1Rl8v8LOUkfKdVEMGz7DUqkZuqiRuBHE/vNz2YyxIZJrieO2'
b'dSH6pCU/S3g3nKYkokyJzd4jga7jyg40Xp5VWEf0E7PforT62w0/OvTpaZZ31CV0k5RVrPecO68Ecd0za73dK0QPzaxqZm21qrcM'
b'hlieuD4vqfEpC798fsTmNFiaupsaLK14ZDAI8nxdsziwSjk1Ee6+b5imS7Is/2hQNJfU8c6IfvDIvblBBmisqh8524z3kaKPdnyB'
b'qa6u/Ry5s8UlnnlFTa6wSpE73rbD2OdM4iU2budsZr5tMCQcGHHSVXIduOMvnHN2InUZ3snUsgc7096+91TjwXk51DyV+BUC8PTW'
b'iAirxmfZKmknk8rONMK9Po9V+elNZebFFIqZVAaGZyy+5Pozk+nzA+E+A5zHnN/hBjZ1fk7Jl5Zw1uhm6oy357xeHQo+YDu+cqNS'
b'tHdfV258kmZZ9GcniWqfOQWdrzMCLTLFzaXCBi0RSzNkPlvu+EXqNhyuBBZEVwtQNC5gVw2okTC16zPA1Fc1iUdfq2VSxgGJmfbP'
b'+HbERIe6hCjPy9ezVCGU6BY/bxPT7CemweuBDPU5F3UcLsuSCutwyaun0UtldFX51oOtZDMMaNEVsSJT4AExF6dboPymQeBDFSdh'
b'm8+xQ4GVaEib19k7tzfAKos8Anj0PhGP31oH88YnsSs3fJROChSx71c1MEKVFcHNIels2raoyPIUZK4g57N5IEcf9lQWCywaeYgy'
b'9Uw1+1ICKAdGrnG8Dks/MEkI8oVbBHMaECxTgbfVXzHCuaSGmCeRf3+xhjAxWovHl4xJQ0XG5kVAejzCgZAAxy9Cly1AFHVcw7TN'
b'lKc/ntVNkEiXhEM4iWG4jui4Fp4lXXqq9AbRmaeDAf+1u7rsHGD5urR9uhWwjBu/xkvF8vMdpTWv6zp8/lNqZZrmavKV6bKo6M8Q'
b'eE6y7ULXeU0cuBla1MEdG9iBdZHYDFdgIRBaL5i6W/9wBbVbigm8+15RRV2fO3wcH4963t663nDCRtW1W20yOKfHCOm3WtDBAsCC'
b'PFcWF8uMpaMoQ++qmUJ6u19ncWBlU6q0i43cJnr04fKo4UZQgcdN0Z8XfRKP2tWd4dplt0vg7s4WhcpnqvugUnofQw3tE+rgwgfO'
b'LQqxujTfHfxNKhfStai537ArbQ+qsKIC/8Zt4VLQF4TpsV2w6GNlcVTPF7YnKaiazkggAh3r0QVaMznrpWK5rh4D4m42prOoU5LK'
b'TGlhjjHRjhfhB85PnBHNNcouNIUKqQZYURUBpLzB8Wz2Itw6acJBlHKD36Oq74eyhcjXJN0+ld6VsI/JkVMRw0/RT8WsEEhFI1em'
b'PvJLAbD/dBXpBh8HYNqqoSYmZh0TwvcQfAxdOUebD9xUHTfV3npWdQU/7Crupt76S287dzajO7Gpui+9OuK/y3DuNoo0yLS+MoOo'
b'cUCjF2m9mcBcon7rUvueFWnydldcX6bynaxEzOjRfQ5MuXT8aEG8JO690csoybBNoND9roLHMuE5lqlpf2DbXSOIfOtL/Rm2aDD3'
b'QrVcjM4sTPcfznwwLTHxqd7uj/b0oXX0eKKzW5jAXZlWOdHAqDyMeDEk+hR1Ox8fOvwgTpcmuHngxQxlWmHaaqCLM7xbCRpjVJxr'
b'PNB565Ge7FD9mT98Y136/BRa145B2Hb0dptrYkfcSXcUups00S+RFXNjiB1RseNiBp08268lCgjrtGX0OMPJCgWIlVofQ0z1jvYI'
b'rlarAMaTideC22i9j2Nop+QCVuAeigbwGdc7MahZGZch+ppaXUwrQcLMBjzuXG+TQpEaRNNnhzflPXAZl/H+TGZzKGMXWMuPW5lW'
b'tBa8rNa2VZ8YG2k3HVYNCvpjd5s4v3sLDjQ7bNulZzN6PNB5F+XCKMiGzgOd7PFFs9jixCVO1rM7StsxOVixwFPV3Tng81nMhj9J'
b'SIbGAK6zCNeXCC9LjTtHJm74zpdYbPRFJWMuIQA0d6ZbanrXp/Odq+jAQgDAo/lOoKFLYdT3PnUyxr2cSawtTrB4cEEhQBOod+ux'
b'h4oMd8DEceIpxbUbb2VGr4iuP7ufJRaoGUkW6lv4ljY/uktJtP6Bk5OzDFLquD9KziNeCymC4omOss50sQ1wFhUr6NnkLRkx9OU8'
b'CuTsIesAHLIsCznqfJfoUALZDN1d+QW986FPsYzWqFk45xsv14MjweKWEcHbU3HJg2nxzmWOF+2jS/2sJkMn8wLZnK8/Vmi6MDGP'
b'QF3eoiFSvBUa6nakabp4r3aLfzg7Xkw5dkgVYSy6gK1q1jNlU5KQZWwkFWrAtKfFjXPAx3Exxf9WY5gaEgyCi7J1wLAUm85cL9f3'
b'qCq79eDp+Ckl0SvvO/qQLp7+QVpbsjY6Xp1Jt7n+bKJyugSP4h9lA7QdyCDnpYt6f9G6RabZL0YdCaP7H3obMeswG6x1j3c8Z8w6'
b'jJghKYEzemtmHBLsdauqmPDDjtNJsZGiylPfVmMkRY8lWDFhsLQaWMcmGdOPSe+DqwIEZ2XvBe91XzqqU82zRUW+DlL1pX5UvZYz'
b'eg4OBOC+rEQKnG0daRDxWGgQWDRiFbFJWNaXf0D73AKjJBL8SakEcOyuL6nOexRRTSlDJXj5iwIfoyM2gNT+M0OjNMSFgc72vNtV'
b'LrVEdEc1eypxwe/RklIuXERqLJiN1SOfM28Vz5WpmkKZa10yFEtH7hSr03rw9FyZMNUOH9tbmqw9NOnOztHi9N/IPPrkZj7NEDHY'
b'euUeRrrdPkS3PpCHQebCGQHBtrmm7IDIS/Zkbbvlfyhumz1OCifxVbzLdcZkESl3i1vMyQ2mgkNQdDoJEe8lJcWns2WfoOyfoQ5B'
b'c+GwdlQKOxbplFKuzhQlPv5N3Mc5Qmhqi4FcFq4rllQlOPHHoi4NuLcWMEv1qqccg8/6Xe6Xvgoso/cc8G63AGprG9OTjiVmdctd'
b'1KtgKDh5viClcQ5f5XwGNEDmokSPg7bAEIOBxjkGp2JNNtTAyfW1UNZ268VyIvUZ6CiWsyXil0OthZJ4TzeUWsU6oYEXC7ukEJ3N'
b'sX0A426ExO851Fx1JWkIGe3oDM/00LM5WCFG9GPXoULubSh5fOyY810jxbB0InoYdgqzWx27TJXRUtPJ6kK6MIGLGjCEXjE6+VGr'
b'TXSzUMtl4qiaygoeW1MpWMNdROHZ8BiOHjZOTZ98jEEbcgxO4F3FHrmrRd4FP2z4Pcnf6Cq6dVRzqUJYOyVid2s+eC6rOFPD0XLs'
b'5e1skH07dYMezbCYJDCizyXg40z7R91kqFsnorcfDJ/NMkyjeEwWNuvt3ZwSiOUGuibl7KmdknxSXQ9uVhgHbstUiAxCoG/EIOer'
b'39GpQGmaolAt55gEUwXpqvnEk++xWtgjpypIMvmqVD842WwF7jMSJI1Fn5WbOf+HALdLw4BRZg24mLC6TbgS7Fs0sgH9g3PV4Uf1'
b'RdnhFbXJrivu+oz/kRzcbVNVdXIXm4RXP3h1OWjA5758Lxz6KrZiEMrgY3Qt5G6FS0IstkYEb5tuDmY5g0IFzJaeW1YJRPrgIj1k'
b'wfNa0cfM4WCWB1iliupZALwtVwrcLMHXtNd4O64KTj/4HDUyuusMvg+PzvwsWqpKq/u1q+RlayetMsAuelxO5Q1rfU4XQ8BANzxE'
b'hacpxoYW2ZcnmSKaAuwruSq/LWU2hxZG05mv+6YnbFw0Nddli9w4Rcyqnf1j9aoz+vj8M2jQgem2n4bRfvIwVABLlyUrFLAfjKhJ'
b'C5jYWKRSiTm62JosdrVdiMKSiwbEnrHWQ2lgKgHXKHWkMgdqcI+R6baLwS3ZoFtnD0gO+XUyLdbcA07Wij5bFKonWqWK6tcHU7nY'
b'DHeVeHl0BTLkjCj77Io3wcOzBbiavvxMGuw4zUUy5ecAHAGX0fXliuI1c77Rz/7Bxnar+nz14qAgJRvJYKBJvyZR3hoP2MTHqQRx'
b'3SlyH3qpFc1h2rjcCSFsQSdCHtNnNQ+cEp0nrJ6Q3oKCdSsxStgy9qmhTDdkn8dIqi5MH+KwHWQo5/1AiNtmlOeqqGpyYKjcZiUe'
b'd9j3DcV3aHNJzZ1Dc8TMRCSFfNbZnnxIcDZW1NjIUo1YptKeqEo8HvNhvDWNYCuZiZKilQEMAUHyH8Va7SwtaFHJARVr0DRlK87C'
b'J6GS9riGH0kwdKjFEKm8njGkH5Yoa20JdtKbi3RA8Y5hqImr8bjL1zPY6k5Q7oQaJv8xGMtoPSEXLFRSW1spJFeUGevidmt32nfL'
b'Tk6B3fwJxuCogLbN5S9dCdgmvsrzL7k+bIj/Uvb68y9Q4RWN5fFoVrgLje+h5FDoUy5JTSReLGLs7WFKZ3VsqTglCBUnvcTjAzvm'
b'K6zSvXoGTrGDbTG1CiuW+zGWPWIuNxHHkXHsIKHT1WtNiT0yipQjus80sK3b3tGs4L/dVdhLgpO33NTrLpnmcabSAqUB3dbdnLVc'
b'+t1k2uXAWhXrZ4/94tjZqowX2BygEgT18PoUFhcKmaxIWB687o1Nza+zKHZ7Rsi57UgLWigHi+U8XjVpqGnaAtMSIEhUwvZYEuPj'
b'i857eGPYbTqY5f+tZ+zJReUDtnWtrvOAoivtQU4SWNU9Ii4QIy6V4+h+KP4Mc5PyFfOkRmaBLP/BdD9nI9ofpklCtiDOoy1+mqLf'
b'GS5IxCLfKsIifxc7m7Fh6tW8nhlN2YomBBErBxW2ut2KRpSJb4hyOFG52tGcCs+JtjWHwqqg5aeTd+07VAlSNuoy38CGfiOnwKSO'
b'PkTMmHJ4J8Kys7+vJ+E4RJBuNdE6Om3U9uL5xEA7I/YcWBevY1n7agTS5GRqWWTF7QSSTs3KPVPvXcO/PFgvZoAMTBwsXfd4DIj5'
b'YfQxi7809kXk5TcNB4pcet4aa+aZjJhkalocup/ouwlMiebzuzfzMKk/p1mSrnwXZ3ec6vgKtLqXh5m4slsk2H86PUlWvWGSJDFE'
b'0V7elI6xrPz4WC2wqb1EDz3HQ1LcSvkCuuwWJLND08AYLDc8SAosSl+WaGrHg5JW34IEKp5XpXfaUdl6V0TCzmrQGoc/rz5sKrFO'
b'wNKhLv6Wqr6lQq8IxUNjlbSVrGaNH2NePvNsii1i8yw0vdSbDRGWtMRXHdFfgSgkfF565lHTlXPdMWXnnIF1LVK9rtX3g5JWOGIF'
b'EYssEtHTx1s3yluVm9bKXctiUsay3+Lu/erwLvFKEAq/+eBeRTmmlbZR0dJfV81NvUXTXCnftbV6jps6XgpsJ80t1uWNIbOmzPRM'
b'S7hjvItZqF32rFErMx6j4sxWP0mJKD7YTppIvN+br8OfSFqlHCY5kk9NrFsq4A6sa53pfopLb41p2W4K2p4SNfT8/PFGazT0I7fI'
b'fJdCFPWmsranVwllZhAITcmhrmvikAjaIn2gwGa85NAZTzc4dmBFq0I3OGLCGtOAxziIhTe6JuLWgDnC7VRvbu1pC+5lYVXFp64P'
b'Gelh8e22WAp9i0NvVr8Te3bjcE764z3dyB+YTuezUQemP/WMCzekq04zaZlt9Osi7YM1oPGOL3ZTR6gbD93gcqDNmL6xBJ1uQkYa'
b'36ou8TZlaOo3SqRcqvaBrM9pMyiwKqrfVObNB8iSF4828sA70hg8nC4MHVBDmqz0iRvTn7ouhQa7uEHZOip1SdEdFpgWHs3OI7JC'
b'TLjlvy5/MPF8Q8HjTzKI7uyQi0VcJLgRpYD3VGRNjjYoKekpkodpWmqMqzd8S1cru8W2M0g1pe54OAaq6fAH95HU7UVWCU93XRiO'
b'4kg2LSszaZAZ+Rp6NyPVcqxhgoOKftEHlYIZFli2npMqzWzjgx4OuLqd3+k7mFuAS2mRmRqxA5//T4vvjoxC8P2D9qS2E6FnC/MY'
b'uJdDoROCYMPN+MCw2kRKgaP8vnCqQNTgQzoAOXuPTnPYVssrPVJlm4Wn40eOCJMfY9L8TF0qPU60qU8wEq2jOaS/I3wcXVfAx7CV'
b'Cw5cXSk+moq3RoT3z3QLuks6FptqDSaVfvXOvk0JXXH0XG1PcuEEd4ksZvVmRZRcMTMHz9V54DQuXYQ5RRi7j+usjGZT0vhM1s84'
b'RhPdLoqS0XLVLymoMooS5QVOdvqH9FIkHMggZy7Euj52Gu+rxvXuy/kJpjBiBQxDp2ClIBzfhrk3yH/U+1ziVqg1XzE4HYfDg9Pm'
b'49NGMI3EhlEGbUF4mEcEz4uIry5hYkbyxehqUdAzkoIR2TH11lrwRxMxjGwIoZtkdsqk7+OflBScL9Ybv+F6kUj7jUNFpjr/rFY0'
b'qxoJnkut7u5FM/Ot+nNGudH9swTWhdPWngB8zo78uMFrj0wLVk5ql0DqfAnfIpGT9TgSYZKIHz2OiIkpgaczLVB/9TiZhloxNIlw'
b'K0cPTkXWvqfngVczgY/g4ek5tgSqzEWlN95Dox7JiRrvhUJ/zyLkuetjp+30hDpRwCniKQdNW6QVULFOptlq4iSfcSvH72gxeGbE'
b'Zl3xpRJps2Xpg/oexezjl6WP71ukF8O8z6AOBA5iCj2aGmELRfum+A7PxmeiyqIP4aGniJBmEHMvN0sBl1SDtLSQqnbag5bJHjGe'
b'YR1hFcgMNcJcAtqzJi1lTrJsP7pbxG4CRs/dJLYKceQY4xztd8OVWuW8/zDLH3baXQMdFm4bCjjWq7V+ddYEQ4MX8FpxBg+q+WEk'
b'icRP2f5CwHKGBZ/vY+IxGuYU4vDVOSYi8IovwZa07msparvsd5jiwM1ZYyFO5xRUjmlR3KZc7r0EmzGDUMJseDzDfVSxBNS4d3QA'
b'9HoFOxQ6OM28bRFy3rUFemzZ4Aimd3jvcR90RGE6x3knMErIE0Fbi5wCw0lcAt7BBE/kr2VFpSm+DGkT4OPMaLFkESeEO41V0HPX'
b'M6kW0clw4LMwS3CA0Fd4LY7jUGkbySIEjvN5S6voDrJvNoR/QNa8mAQE1dJ9DZfWzaWSZFrYKMDlSpfrgwk7AmZbKgH3SBOBw4FV'
b'TN4xQhgUGDKIbHhmt7oDs4qz6TVI3NcL72aqD9Tm30IiKLvqDuIN8UOFnWNW1H8gp+P4ueaP1RgNn+m7A0ZeNHsQsoD33sU7xL1v'
b'9YiYXRA0N24dtDuvCApzQxYXBoGHa4cNYsBGZ75iD27B5gZJC+fYXUCP2ZuNFuuuDIW3F7e3GyaRF1HvyiEUo61dgwg2k6IfzKKo'
b'vaZZn7JBKbxbwc/dcUnUrUrh3TGPS6B5mN2CPoi263dMIMBB6X80Unrbd317Wk4ND9TptrxwjrILrZTkC6fUIkbL1jtTkldzhp13'
b'k2YH4K/Pt5h3z0XglB85E/eROVdVkcK/0Nv6dj6VRy+lgi7HdEoKyaRPrGBvB75rbIwTgSwQOlZjLDGL6TrqA+5uCYOk7uTMxhy7'
b'UIFVcqk5/g+kYFriiIjtJ6lEUDc3bewFVvXTWFixH53bUTwbisA/mHwumuWuIUbRa5VXA1G7DSX1Kyoic0YMmwXMgk4JIyHsr2PR'
b'6EckCeZbrOI61/OlFNujMEFrBEQD3FaEBxHxP9jSeOke/iT/2Gf0rrOXprEitaoUZpw0qrdilxCC/8GmfrheNpwhZest9wwO4x7n'
b'47CE1dkv0vggxWOOC5iucVGIDKoLZM1rEsLuXLvRGZYfmP44d3tCZ7+heDf7NZiWxVjVBy0izfcdtrck8nDyJzC5pOeUCqzzfJr9'
b'ZzuzXoUxva55u3lxIKzvuyQfYItoapnomVdvfzAtiRIaofG3mv0FisTnNMUKKOHUG1r6fiWcf1w0lMO7sjzWcTTmtVLyiE40+4lb'
b'MZ5S4vAAWloD0V+t3W2v5eSNrS9BW/mF8/bHO45YALq/bopIDoC8HQNELqo8bEnP7BwlgfG3S9O/tttYOxI7KMwVMOmEZglx2TOD'
b'JOFb+3qSNccWoDgduyQkXgAzlOyA0iK8ngoaQeNXEl1rtvgS9YHE6wGH6dyGFH8gzd0ixKwXo09R4GjXok2UeIwhbZ5aQ20AEhrq'
b'ZH6SALHoKKBy/wLPMrxXnts/G6DEaG5UQpeekxeRz5Ys3AU4M8XrVLFvN/vql9jFEA49Rka5WwpSAtJ4Zhv5PDV0TeeviogmdHca'
b'FHDnp6qErYLonhIrVKTKtrd+b3VKjEe9//fITVIVKWLym9pJPMCWekcVsZQ3CDh/MhWfKpTv98KZpQ1LZfJlPuFS0bJS3h4F42DH'
b'jVmioJvpfuqO1T/2r+LYZ/MOI+NET4fA9mwyqMjOyxo/KtIpN75qQpWGYZWp7ye4lEQtU3E23Gzt+UelEOD6/F8pEKIwqFTu9XKJ'
b'xdYfRevbkVHc0wTZjsAZ7PiysBAZbmLDyHcCoKGJpj2n5Q6hAVEDoNfI8RuszWlaw0iSrOeAWwFSrNqsZL7aPX20j55loV7uYepk'
b'2N/QMxHYg445iSQJ2cOtnqHrXatUTKHDfgNRSSKB56giBFjNtz7UngJFGOHDdJWxiDVSB9BJrroBH3AgTqs/V1Hn8/tJL/2wOlvM'
b'P1EtjS6sNHsasNQ1FkWnuKjG/GfWHttWIKwxYb5Iie6cvgOZA1enAFZ6XQSO2IXpHiOq8hvShSn399XlK3KNnt+YnVPvN6qqNWv8'
b'+VKTMHUyV21IPVm0pkE4s4N9nAgDVvLw3rBf8KCfg/H8lrJDwbAt2qJzqgDWiIQpnkBr25AIZ73c04VCWIEkCmJUykYQaJ3RqBYh'
b'hiL6RcAr0iGPhcL8mdTFfcmrN18ELKNhfgc93vjxxYggBfk6YYtBoFRVo2HS0GfUOIem+oH6jXsM9Ij118cyundKgOkcsRARn31y'
b'XWL1875M1bybFZaHGNWQNCCAN3u9mg8FpXKB5C9j1IZBxOlYVAc3IjrC2ZsFnhu4xO6b0izojWldywFSHims3I4z/h5S0nN8dVJO'
b'Fj3LJuCdAkvItxCHOafyuZK+pu3tGz631rG3mktqYlTekQ5ebbV+VLbEipWpPdlOWWanUxqL+uQRgaAu+pf6E0fcs48x/QfUOlsb'
b'dXCfi/C1gp2FEiogOmhpHSWe7apXwEUX3NY2eYMu588hai0/1Qq7BAWQjOwUWHMQ1osM9Wwfm7hnuhda0WZrR7whC7VXqPF1RU+X'
b'PZJjHXBT7L4mzgI8ZzZdszBj54BgIztPhNdzjz4CTHlKroSis0t5j9UMR0KwpKfn+0zzqZve4fpI0BAbPHMzv4HhygeX1HUsIFGV'
b'q2lUFJbxCArgS0RAbfYxr2wgVaMI0LyRz3xHgQvezrRixSw1ltAiqT6lGuDqS5Ke27n0QCnpmhqgvl4nPLaMoPSPWENDbjr8uGMt'
b'q/ex0nXTrndH2xvNjxTt5HkfDxnjbHSnd8tbLAqMjEp3iGApYLclWUKAusdjq9EDIYkzs+qo8UHpfRMbPegs7XPrc6Ktl8Fc14I1'
b'Cfsq98Yhkm6UgqVfDKYQmyO5MmgG4O/Pzpr6u+FF3upHHds5UdKNMMKcsYxWk5fK+UWWVSNTT/ncX2hAjfZWy+fVL2utyTepNzCg'
b'HnuByR31pErWsE4Z5GChldYlHscslOeMQp8HTtCvhJTdeSc+mygLVndYtoR4emiVKL1KBlekZhJp8BXqgzW/KCQnYQk5OyoJxlVW'
b'olYvRO72vnpLyHyGMGJ5l6ZaQliR8o3PHZpsZhLZOntnvo6OFwNoui7fJF4yLFyH6tRFSbdbjG5HNlVRhtq3xdX6NjvWkLjSUrss'
b'Sy+sXImEqAe4QFXc6tWHLCEs2KUY8HIxBWYQwZeYQSgkg0Yt+IKfuOhW0biUhO5AadVZQmd6G5vkYZZEBIk5XwE+4kJLqlyT/daB'
b'GjoylxXp4HfZLyRc8ZN1bcrPYTj/61j0kiGjHPiOrJ4d/9y5uZARg8AXxXHQY+R7AjFA95zHoqz9y5IUKvFjjHidoHQjeYzuInhy'
b'BNPStUXhg3rV7mazUOQSX8wNNRRlqIdwqhkclSBZiDnJyFDhjIim0J7qJ8FymxfN2siKp80NeRMeKlJqY4u4I1sbtQhtK0V4eEQB'
b'WBZvtYniGUGyo77ldHOXKrzuzbfczVxisOhdsOu7LpdgyDHW4unO9vfCJsfbltQhll2Putmx2EWa6M0yxaHNJrfgJDlajs9lcnqJ'
b'2xxPaAR8xSTdDESDsOD9zElT7BJL5B96CzETwen+aLse9aa3qZOgBYbO7cFDSSddzWEf9w4LZY3Lyw12glY1txaxiUW+DItEpUa+'
b'lWpycsFTDTt+ohve2vD39ZXv4GGeAzexTnvw7jN6O0kU7yXh4ly4px6D51rCc5uJmL5o6bB4ph9UaFVnUlFMIbTYU7aUtGHKdz9Y'
b'WXFd3XYEgSY+KNzy/ocejFBTHfpIHQiGIfTB5psUfM5xS2owiBJJwE1KG37pVSQbuknmag8JjSo1yGp44gQLJgGd8hsmop4iUCV0'
b'61sUKbzuvSg13bOHSSnUl9RJKbIxDOQ8nlYYEkHD8FyzfvCuRqmSihsnS6cEoPBhAfExSY0pMwScVoR8kBcpGBSGI6NJaWgWtap+'
b'cb+pOIn+16K3SJnB9sKYat6tRkMbHQWROtfWbcOoVsoVFqk1S+vZEmBxOFKbJyX6fwp+7IjUCql9eEYChvRcMK9z6T4SJqzD1pPo'
b'/fLYSazI8b7VTpg1iZIEC0ZIpySEREGncrIl5sSOZZ5c/O+pooheijHO4RO8xUPe3hDvIQGQ5QrnIbbX6jtXD0PIrSB0lbXl8KPX'
b'0J4SgVwrfrTF4DP5eNDNQKjm2jxg3nPA52PFE2XZFRpFwgbWkFPjIJ6x4Dr3rVuguFp9xkXdlc3WwNjEFDS2gl/9gueNVaPU5vu+'
b'cbo5IjTE7GnUt/Zh7uu+3sSGXvztbIkxOG213nCUb1t6h9g703cCvETlWcSncSn9xxCXqGcLLqTZhgUfv7sbniPUIkl5m+m/qFuy'
b'2S50JryXgMe6rwXa9a1mwKLNaoXmGelt9Y2fbRpaX0t4AWcRsAueNpMYo6lJkDHUcxW3DiHmMs0EuQs3FQIPjM2Ai9XkxpB6hap5'
b'tsw8+z9jiAy+Ga71kndxiqwQNaDsN9YiaK0q80G/8yydEgcUGuz73orPZhFkuedV/uEKhrqx5Zgri74lpOdzq5CXUmIcnu3h5vMh'
b'loudAkaE2XeSKPNIMQYtIfHOB23hXaloceF3by0D+hU3X2254j6J1O6YTFfCievKOeBjWpnchLj1uCYy3ZbRxcw52yJts0Qb1QJe'
b'+e7yKuh/NCPdLxH6g1bHpRO5XGToH6GqMePyq802xPFj9gnpbsY6wqjel6yj9whoDzyJecdI43p8iw+dL4nHOcIcgBNvgWUkIrDg'
b'7VyBiaiUm8WCIUJ7gOpNf0fcDBZM6DFSZG1p/kfpN+DppgTEo86HqC7ZG8niIkK1DYkEg1qSGJttwX2ZKs1zJ6Tg47EH3G528BxO'
b'ww8PZ8SK5TlVtbCijo86sk+lDXsniB3KMFeZ4DJSwLVGrBAq+G7uGagXRiQpp2ifSsBl93fGUZFcLyfD2U3nPVsqRplhXOge59NZ'
b'2j0YGcrVp52w3IiiFJgEXn6HxTh+SVAbnOOn3sOi97EuvIvXFvwIy+Vpy6GiHvBZzSlgaibjk9J82F3/QRCvhrVNtVJxp+nU3r7v'
b'Po9ReOEZMq9DPTCq84Hhn93nbbrnT2fU7cH9sWIvOvvMCHjFSuz0H8yoCKQbYl/4/MCFc7v+FSs3eV+YIqzbd0EXen0DnlGFOZBJ'
b'bproGAg0XF54RSWamCj2nxWafbmkf9ddcw19WBfFHZ/IwZ5h1YKooDtvpdyrk5oHPEhnn3ujcy5HLVbPNvOHjB5tOcBtx+HK5123'
b'IRxR9QufeXXrogYhoTd6KW7CPu+ulyii4TdTLRcO2V49aHfhjvTj+9tcoAW6cLm5taE4QvSDj17f8yuMfVAO3XK13wpHwUVDW17/'
b'XX1/DJHr987rMaeLG7xnN+GRrt8+uAS739U3krWfi2Eu8mx8oewtSnC76Rv+oW+3j7O7mU9Fw8TlKvp4eyvUMs392iNY6wRvK9QI'
b'7unb0CEoWe7APkOt+6gYg+ruhje4P1G8Bv3Phe+qKNJIvmPUW56Dhl6W5AsN2Gd+1PsCevT9C27tvgD0LIebu0d0WmmQLq5iw7c1'
b'X/+wi740lZN9vrlLqG5euNf7Bs526NZxzNKI8IryRp9I6G1tGVKMMH3A8cmP5dbuk9Lgkd2tTV7oiQUuF1ALHm9ZnDWngkYNMv5M'
b'9EVw0x3SZxbvpy44pE5jeL4FMJEKAMYRmu1OgBUbZrV/1N7opAmre6RL6HP5R5OOesFz35tERkH3IiXstzJQCOwBjz87wPlRrcay'
b'5fPfb7q9NGBXu1neISYD2RzAImyLB+rie/cYvc0/E2ao1pGgFpqpbzbKSxEc3Ble6gouEEXjs9zRa8hOwS0Gm3CMrqJaFekRfqQA'
b'LKyUtaQqIxgmwIChzinRIz0jqCjWCHPeqKP6rVKY1EcLMTFIudc1gYKvSWFat/fbYJrajotUd21Iq9O8uEZPXSv7u3XKcFQpMSMt'
b'LmyppaTeiBenAgeUmlzdkWVsq4nwnBjv+OwqxFGZxY6cupOJKro5W1hg8BGjsqp2sg/aIk+t6hW4/tUtsCG00eN4vYU4NUe9jjDy'
b'NOq5Naa/XaqaoemyP/shb/dQ1RDgMqZKqJajbGZKY0/VMPBQf5hbXCpRnGfu3BqZY387iCRsqbystTjOII7YqixpsHQ+yKU05yvf'
b'ap+lsmuV7NAzvMKUo5ZGPz1H3R+mupk2opbGf6uqGU7mawMXFc7oE7jhLyBdt8LIbSLw0XC7hs0qbJtJtz6DmhIZv60opTFW3XAb'
b'hacKpC3Nrn7V6o2pGKydTTZWv6mD1P3mTkGFFXG91AQdWtbG/Bul9xdn3Eut1l2h7RdN3EutmcdCDm9KmHuH6w6s6WUJc52ckfhL'
b'f9+JsoEEDMEsV/shpr6apKb+X+SSykyicv8aqelO/2/kjvT9Vb9mxx7/uqe/iP9OQcX/F/nuKf3X06X/erryX09X/nuktP79dNBy'
b'/r9IjPTnr+7TKb75r79L//V3+X/93f9Gvnuq/366P8j9u/7vp/uDvJGKY5iqjTje2OpX9ljM1RiFCqyG7HGHwk38y/0p1U8xBPHn'
b'NUcRCWLztDqdUeVjtStg3yWI4l1yPQX6c0ivnzoe2nxq86scF2yohrPe4CgRTIqsj9l8nCKreCpHR/QNMIUgKcIfdDJRMjGrK1IB'
b'K+e+wH2ZACapaKhRqIRo2/3uTHNSPI3ijOM6WgqWlOyS5jQ5PYdK+PPjH5zjVh07+U4/ZY6O50pf0tnXPLvMm94EHrc/xzKAFmGi'
b'Ec12sgNU9b1aqa6uEWuIlJZKLsaYb2ENlZYQbDKXxFTBBnk/Wrci6SBwYQBI82q9QbPPJWSi2whB44xPj5YAvHHBPA9YYdQHLOc1'
b'1JC4Pls0u2amHWrfuCqVSvj/SwT4oUhNCT5knEsW4NMWh43gjFpp6MnrgkMllgRUeoTftMzkxUAy0J0+F1goThRzhEMETPU1sDFX'
b'f43Cit+ehxqA+238xG/hXx8UbeR8BzCbVvmJf3Lsu8jyWRZnATFZXUsqEGsVECGOeK+U2E916xOduwNksbBmgUH/wCaAoNsPclHo'
b's2409LgOFbCMV7RN5C5T3q1yc/89oDRnEYab5jhT6DEhObL10RwF3ypjgxOdz3tZHIZY5SYU4ajd3QFg9yMvRiiwNlvuhMIw11U1'
b'UqK4bnsyC9vplpGZWDZvKlHOBxz3sGow7G+lcdLNhdUzmSbg+dX2hQ6Z1Wz/q+0vzggx11aFSbnXwoROeTsc693bisJ6HU5AXk6b'
b'YQlQ+MBep9f4RiWolyn5RvIzrTsCo+FHCD27YQmDoKvqm2IUykNroMhauW4lSdf7BtIWEUhVuZxJ4rjTolmDEDXqpXAvXjSpQxkU'
b'Cc6bViIoP1wnAzvvs3yKGg8oXSlUv4bxcxZFdpnLGcOOEmVTk47o7DLQL+AGfaf1XdMtRZhbZU2uqkkz6spAm6pcRGkaSvCSoiQj'
b'ftBVokMQzpO8xYQ+JJbcXxqHrqeqmhjM8x3BtkK94i8nK0o9VAoxQlPYx2jynVe7PcLxG68tXdV1pRIcBBhr2LSlNb1OopI17Fdp'
b'bZJGFn38qBelnToL7enye8rQPk/oEpw2o/ALtCHfIfR26dFTN821zkeY4YuJwU6s6FLrvEtOrVlIJaKNTGP+jiRFWXQ6UghUot4f'
b'kNIHoHTDdmxqSVVAUK/dMuupdL4SS2TnojdJaJN3DjyiqHPS+wVhjOEegVvDIocVTPWHB6f3qylWxj9QnLNCY/zsDzOGgZBLw9D8'
b'Zf20oqLA4iQssA5bX01NSow++KQpbjIVx5wnzXI1MuWEHNpeF6YkJK4eDqFpkCzu3aKix8t4MOkWzJG2xoMvPjsFZ6dKLetjGW7U'
b'aZkPgkefIdlN5Y1yJbq61egjmii9pdniHzrN87oeOPUY5rzgEJSvYvkxSuXkRc827SR3QSsoCqXO9GN5rpsWnSsUzslojhTX17Pp'
b'PFiE30XTsCTrs8+XQ8wKIoenPJtICEbcDC3BvhkoEaY/NUIkrpg/5zjhL388+PkcRDSsFmLB5+IwAuhmJ3PvfyBfoLsBHsPflLzD'
b'tHmGyuXIngHIUK38wffafOVyZpeCSI9bPKZn872oPzsuRxH0ob2tuPFqFhkN0fa4OetnEksJNNUYmoSCb4Tqndri8rTtmZ4tS2Te'
b'zall7McHt37vhIRX2AWK/WDa6PrlclyjUUGSqHHyPIccuowVeeuzaa8HVywWwXOEy37+g3PddQKcivdegJ2hZYMrYTkO9ZL5u4ke'
b'uD24lBopdFi9YgMg0ZtjHxHLcNzMFvd23CMtg5r9EriN58nZ9X0CqbCIa9OVeZ9qpm8z/iG1uJcJucVUenorb6RJzlGylbgCVv7y'
b'wV5ZLhgPUqlJQmFL/p1/OK8jbob0w6gxDGl7TX7YN88nn4Z7dDUZXk7Pb9EgxktfBMpGXA5/vG5G8rauZkiqzRwPPmdmPNF5Ni8J'
b'xoCyyDDMZTHNyaw2pVCockBFTxNasBSRixpIvaNj1pnCF7RZFUZo86pNVh4Pa3qbFC/+4dy5ogeCz0qNUawJD9wpzcxRb5Hrzg+u'
b'Ip7X1bICPDqCtCKqpG5hR9GOdHCaCqjodJhxi1DWT78sWty7Z5aG8P1hjI2YLAtSheyVmEg36QQWSndAoMnVywuF+HOi76ifmG7w'
b'NbxKNXymRPS/LNU7lBT/0JNZU4Hn7imGOe82eRhK2/atzig0F114e93SJjJv+/BSK4eqh6Ron4tHoXvOkVxRW/noX/GGAuasNqyC'
b'wXTHKNEPAn4m8bZ0PXIMPa6OfAhoiGct3RW1rPTl0oWUAz2HQQ209ZLfyBayQdG+DTPAgtL/HOg0uT6PvpO6Z7vIecoFCXsJVP+H'
b'x6VwW6lTJmm2mwJ6rBD2DiQ+zoK+b3o0aaGiN5Lme/+taA7Lp7kh4KWGI+V2t3a8teLqTJOp0eq9d6m7SGUtC74hH9NLjUiijgVt'
b'l1mHq88DZOvAp2FuNlBUUAOdVjAEJQmeLe2+HLEA7VQgGJ00vt2Rk7p0kHZPybpMoPjnXTLu3SqygGd1J4PHCuh3jlJrHgMc72d8'
b'U/q8javt7jJwzeimGp+lursLkmLrkmA/e19MZwTP5wy0pehKBqfn2bLq5yCPhUhDRcuBDssFgFIXWCTXnoI6DTRXJQNBYWuNkZV3'
b'k2C7+PHjsVXPRoaEYqltzwl0ilUPtCRLlIL2qZIHRqD94o0MO46F0ql8bHE10atAq7OGSz4XzXj/DBpmTV4DmtV6KrS+WyaR1AS7'
b'223HPrOqjAzQEeOK+5srG7wYpQcINXY2CuX9G7cWsZtLh8JU8Evke1iupIeWS+gEHhMpG93mQlvJYi5DA5wz9+10VNnpjEaFI+V7'
b'cWrS2QUMqgH21rOU+XiwBeQZj2F6hUDTW3sELFHYQqKcTO8dYmYRAIuVdsReJsZ0DAJ4cGuL3Ym0ESyCQkuf38i07CxJlNPQcceo'
b'U4TpoK3sGWihzMai4z3FacAhAcuq0LNh9DdyZsY2JZLSHSHJxxC443tK9kti3+TcxgXpuQiwr36nBFzfSsZDen0c2Hv12KqAAJ2O'
b'I4J2mkAQEZ/L7Li69KzXQGd/w7YmoeYmjtd9BzgbeQo0hLWWSsxEZNGUcpr9oktKAkLzjVBv9N50LFRxZa17daYXUnrhLdlOAk1O'
b'wQtd9vugeeCWPcIxF8PA24p8ydiuoqez9aC6IxX9qeZIbStTuklJhmnTB98XdbqPctjabsks9UJLqUelGN1dBtrPnMhCjx2m3M2E'
b'1ra7DJLz32SiQvMooVq9UpTkTBRmVnJ9LceMNvVJrVBDjQ956Zkd1BG6wrCzEppQ3oG4bghTQ6AWI1MzkVyldY4kLTKBtzCOHTLb'
b'YqySLxb3mSpuL9isj0ANfI6ZMacItMxD5cS+TFdUO6rqGdDK3A5cw3jfhgoRqN4244PQpDIBspAzinCnmvzMmE5jZ1XsbsKkaZYc'
b'Po0LUMGmGXX4L9dC8PfnfFfZlwhtouFjQlAVVYwQBkakHrRlWUnEZnO+9j09WiqzeN1tQqtKktV8t+Z43soY1qchFFCfswJrkDLM'
b'RE39KqZ1sqyHPSOwAZjM3cJhdNvOJyRMw0RSRCltNKvs0rLecO9uOwGgQ6UIWKzFrwL/KkmdXi53va+COsctgSR8GpczA7Yqah0R'
b'SNlcHk3VlE062+185HxRGkqF0toY3s8Qvxv+nFLaTgYA8nEEJtem4bMSKscwITzl16DEubhTRBbbrm+/lILheCUWFC6yumgoG8GE'
b'Gw75AA5xvWHBOWnTxXTMhjkJT99YB51X6nj6p0trut4AQOna9ImAOkEBHUsnIf9Pl67ldfMxzIfAdW0J4hNnT6feirSIY2Ld3Kkd'
b'rAd1MYGJemwA9kqqtezfq7+rsyVKqK3dsAwMdvJYJD1UIsxy9gP52ccydExWYDcDHq29yhfrr5friGkXSTeQ1EQfLFFuAgy6FIWY'
b'yeRMknjSR0FNDapu6Xwf27Re8Lj8Eg8vCv550CyGf7jYU4ufz6LFQzA7Ey+OaNVmM/uReXgBrGOsnxMQb78FrchEbbvRt8vZYzUc'
b'AmkVgpIf4S832Aprxz6GKj6UtPS3U7+7oXeOAfnYGD5N2o0jAnwocP9Y3JYdVXAP1awfLcrpC/gl4qvk3mq4K8fBxXQ/ezF1Li46'
b'EgbLp4SYu8+ZKn7+45Zgekbep1ZRkfcftvR8zzxuVFzMTe0GIc/BcuYVey3b1QUrotm0rZ7/f2+90A2lPx+139OWXg4YGNjEg9Zc'
b'YAqyC2pZV/jwFePxJ0G3Xa+7X2ku/aklsD23fqr/cYtWY7m5APAYc+fwBEwmzMZ3X0gk/aQ150IZwMl045fEvXoDqGcjg9fC55jm'
b'e7Vr2XQDq6+Lof8IdjxTB1T56yrldSLmK8pGiWKc4wExgaSi/RGhjS61Nc7RZgIATuhz86kwwNuuAHupGpWu2vKso3JWTBavxzGR'
b'ryHFBF0Ci8WaJmmgvjzqOdE/MFMSaQXCek9sSZYPjdpz7HdLHc/n9EKaudeI/BCwP14BILViI8yDsz6r/pwSm/rW0lZfCgKG4bEL'
b'rOdAA7OCDguW9gK6Q3txMBZoU4il5tB6g5dLKvF1Ah97yyEtQIKHPzeuhoVEdJbqvAPCjH5tkJ6OKS1z7LZay/xXsSFs0Plawiq1'
b'5QY4l9cHqnGgSO1iXQMdRt7Gn58tYV3Dja9OxylW3ln/LewPqBQnYK0R7FZFEJkmNaGWMBKQmvLPwz35/P4MidivuPbvhiRKhirs'
b'gGm16yuft3PsUamkP/+ZhpEljLh4bKDW/Pypf3XFVi8GTXG/FJv1QFX9mjBX818R1udvlv6YerpnTrWGepRlPh0ElI2EiAstsai0'
b'X3MqQ/fEA3l+ANE/A/EgGZEYsrGLHpupENaMQgrABoM5YGo+Uag0R7WSdtPhbhJhZ5mK9aa9pIykEwgpFXGFOMo4FbU+256oBqdP'
b'FMBBk0oRd5j3B1FkshCk8h1OEQfawqHnt84hFEkRghG0BRRJE8YbpTSCMogCu17YezCwJnIZRQTPL/RN+QN1CEXi3rZnJjRz3Vw6'
b'w/K5UxKKRVQ6eFkzsHMOsmXiCdQ1Xqh+yUKunLJmbcHMqsf76rD29BWGMCB/JzDOpiGp0sYfp3ErH5UXGJCcVjIoEeh0DiEPwHOC'
b'hOGx2X8m9DzUqo2LTTiLJL+7rzHGiyq07tIRm1cYHiTZKQXm0B13PvKe27EnxfdtfjN9Efj52VJUX3yzWuf2kvhxJgmel6Y6Bp5o'
b'Rt1wqvVR6bdkUYwZH5QLzhPxx2cTLc8WOc8JO49WnTdMQAj+UZaeJseYcksproRH57ywHGBFFFfgeE5rpVbnfKgfzeoEDmMTPZ+Z'
b'u1eW2rtbJaB6tj+IdKBeC+xYUGc6gg3af++JfzbVvn9d2jl28nBpB7ltpbymj1Yo1jt9pZ0vaiklwLNsz4sCHOt6lPRHZ3xVUfaM'
b'OEap4MH97CSyn2lynKwsGp9z3JR1wQ0XKOC8aZkqyv9zYEmn1Z8ZrEACReZrxXFfOXyJiMDhiBbTBZVU72IuiiJ954wRd5Vmz+03'
b'nZEWPGDdLtCn25RuqnMlXUiRKqVFHlkcgUgQxe686UGLlEDa/UW/ixj4HUMvdjwEOxwKzOryZr61QURW4JxVUc+4SDFOkUrSVrnP'
b'iaLRBRdnEYZUpRTTIPt8fKhu+NxwfvCsO1o2z2YfxasL53LM6PFEm0I3IzQ5nTFQJ/GBR6HX2SFbdJU28xAJHqXfRtHj+cWtqzIt'
b'Uk6UPlgJb0nUd9S4/iyx/GCH6HT1dp+gBjnzvBrOogP36MQVFL3nHwho6m6A60pxPTwQCiNhTtTi1EWXhMEHR4aKHOutvliUBdba'
b'4x9WdgWe4DJGDDND4WBx5pQc3al9+/QwumrAY9WoIlowo2XVj6ubNbk/Z5UddS4eptx7hEilewZ0XrvQ6nzqjkbZHNW5y6RpM360'
b'tLgX4OR3Drmn/cVVVTDcA07VXUvANfUeT5nzXeirqnCvRgPtHjE2aKnRbotei2Z6VXOqP79aZcuDd2TcaNOMyULPBF1ThunC9a1s'
b'KcDE1WPdO1Rmc8fYfbsQTYPQvB/9wGPeed6ke94DT3EroMP96kmKwZ7+nCaj+bs1sSs+eOYSj0ktTMRDaUkZkURDVc7SO4L7yvGj'
b'5+V6nqvdpexoLD6HfvrgrWS+yDrXvLdOdWBVAwlOFMs4rj/P4XbLTkVGGQEfn9Za750T2vHSJo1XSw1wL3vf194V7Cshsd4jJdEg'
b'PLYMqgRkc7mv4DgkKyTTz2eMe4EOYF0hA7Jc+b3283yv5TLbcVw45dO81Wq5HPGjVFPMEeoJvZtRA/iMvUKPvK0WoSUmwXnZvh6l'
b'T/MtLM7T5tFR+hyu/lg6e5P0DiV8kGuJmUTbWvUgNV1hTuYp+dMaitfFkUTByVzRwPi9sQbqdCsWJW/D+jHAaCmGqgI8lzE42qEx'
b'ikLgLdbdOV6vVDU5D6GcjxaPKFI+DvA2s1KL2i4j7JJd5qvlE3vSYW1FF2bWFl0uWkMiAgpsJx4YITkOxxCTXjvvidRQ5RH9k2dr'
b'8aIr8GflFkLKx3R0Ig5SFNOK06i6HVEUeiZ3yBef1RQeHptlyZZXn0igu/EPGK3n0O+dy5UCC7ehWUcQaoTmYhtg+ExDMbi9amj2'
b'7fNW9lUmmMuvBSfr+H2hkpCK49DAFMC16IgMqUvg4++VaJTEt8zvKDpfswdpP1tKjaMIVZkQG4B3wz/6P1W9WZLluq5s26FY21gX'
b'bXn2+t+Ny+EOaOb5y0RoQhRFkSjd8apL4uffoEbk6qJUq8D2zwyeHA7Ac1YJut9nXcXlggEogWU/qsOKRzGXlqD1NfqbEMNdMYKW'
b'V4W7NgAo6N8BZv6+/p5HMVD1gXz+PmDdktgPZfHBylvv2iGGCTBYedv6tnRaIaYbCJdSXIr6YC/sIrxukcp3524IoI+ikLmyfEas'
b'Qcc6x+j8lN6cQFs/VI1PEwWAgT6355y6ceemJY4CDQygGzQmoJEPgxVydYGcLMS1lZyWLkzCakLdRSNsqHmfs6ACELc+U/y88h19'
b'mMShVogbwO4h7tnNeQjdV/fnTjKFPSaSVJBB8Z/NXIdz11y8Vf8wVSronH8Vp0aJLkwYueen+x0RK1h2l6BvfP2awiyx2KWFp5qD'
b'ZQc97vMieoqD1x7xOrnlqoJeaP5DODlhGBIjMFcA4rcAUgt2gZswZxhiFPBtNzIiJWf2GboXfDr3T5YbFSrKRkwtF5h0r7FjjpIM'
b'5hWQ+IRRDJxS8OjWkrVvspZPNDJSoh6VBYjNaYq0uh8cKVgr0x2Yq7oxE/Eao94U1/qz0Nl/tolx4ZpYcT2Bnh7itnaqabGJdqoE'
b'uo8h4W6akRkx7L6f9iKUSrVPrm68NMTVtObaxE15qouX0vISD3MuHSr4vA5RMdKyoCTvmfbNdLTvOIkFR2LZrCdNPGozpKuomEmo'
b'YsuIcBIHeoC26hFBlqOSvKpZJJoUzLiIR9fOIqlRVZA2Md+p/ZK4+gixsXgtXknNxR/emjjROvkWXOmpJgiAWxUl6gpxrVdrH/GJ'
b'PYFqOsXOreSjvLQ/tzUB1U5cTRet+D1LfE6qATsqaB9ormghfi6w3pvBs75KDYAjVOZVhbS0oxKLOkzTMVcF7OzOqG6u6RhVwfF3'
b'z+6UIUKBRFq3ueBUWnX1RvPy6u5pFZX2HCC8zSekY+x0W5+fpo5iVMz7BaDFaKlNjlKt6J5H/I7fmeJtUIEjFGC5J9Xe3LkhfhZJ'
b'TfEp4e5jinSxtf4H7XY3u82xw4+tPIgRmwoC28eQLySRVtjDCOFnkvS91s9IpMC045wMhY69xpsQClQpQLx4KTMkKefYUIi9hpv1'
b'vm3WNz8vN+r+ZYBU1R4TcsJySbNkNvawIURsTymQdmdGYcP7nDz/BstjHYwqrtDzjzEhTJ+uQOMMP7W8A3BISDBohEGCB+x6B1j+'
b'bkoroQtJ9/kMWqLynF1dPGvxfIQGBR+GtMdSd7s7VmQHvM/MJ0cpMiXckQrG0l+jGqCK5YcUdloiRzweeHwAPYfx0ykucnlFIKoh'
b'fX7b9CgmKPyhWR8Uhx+5puiCkXQI3K6L6DrMClBSRHNNPOuGw642OFUJEfqC/eZ3wG/o4P4jeBUZRKTvrMcIJXrV9phhg5ShotdO'
b'DPykrAhIrINHNSPXKZ/kCGCOBfkm4cTMjQHcqK5exlNF2qdSwN0VcyuktajEAw3PO/1tqM8n5Til22BGYRPSLUiDJ4UFLk+Td9rp'
b'rarsZmXM6CjY0wXbk+VHXSQGhJLIJpZlG1DkC4In6DJMbY51dV0yaxTrOLd2xEGviVf3SYZQFJY0CBl0ODWvhVsel1sVvrZmgDEc'
b'LrcV8+3MSME9rqgX2/S9n2e2wSZ+cuXOw3naIjm1tEaeGemw50OfZjNlI9JZ5ZwgrfP+fL63JapImNO+1BtXP/93hHS68RDX7uzq'
b'mIL43UL43pgjCniB6xc46dcehXK78aoFcSG/GRYHpxWRUrlaLb0nHm8RoOihQUZGai5h7uF5fxGZ4q2dvTAcXVnjOmAIe4RN35WM'
b'uCGFCzrUgtrlKpgq/OMVVz93cYT0uKvvKGOsbYgylOPwJ6nuo9o6GsFH1o7xtQEJ+x8QcfmOlOpi12T7OA6GgZh5FT3aRO7iuYYA'
b'PPTrme0eSKkEX6plWAaGUAxLHZwI964pfE6YIjW4PbHMaCpzJI1v5eQq4yPR/hwAuel2HxWSetdvIZxCZizqqlnptNdmjvr9Ged8'
b'oyYMYEWld089IvUEnxvbu3KAkvXwMbrcgKGf1v5PsG8S1STS6V6kI6QODDVxBJ+UDRCc/oC3Nk2MZPcdDsgONAOpsV58VrpFdh7C'
b'lfKTq9hjjRABrEfgMgtP8YbwqnofIe0AX0CiH8HcjvDIfe2ikeBPrlBvGXjgcJTwXBcbISRE6Z/v+42zgkQP5vD7LoJcl8Ma7jAL'
b'5zgppJKlUrpwA5JD0dMG9wDCcSKBifhNOwjQIEi5vxnhIEwvIfDeIRQLjCoHzj0Zk21EK10Q0KP5ELNiw1pETpcmgLQ13rHUlP1u'
b'2xTsCI9Anpspq1K4GmiG/HzMHCuwu88dVk6Y0t6MFb/JLBY2Z50QqpeM3CJQ1WkB0SWj1CZtRvWzTot4spuYL1faptUlGRR5zUgr'
b'q7vhzRV2//NbU7ipGJdwr31/Z9elQobx9VrSE6Ik4iq7+Lbgz/kim+GUY/ppMKkMEv1qOk4nvamq9XnvehlGAkH4hr2lAGzCHUI6'
b'4pSefHbGySsnOMkSUhzzWQYYdutPyaoVw+qiJeoSlvrzkjflM3wh/Xzu+pCzhXD3Lxci5sM5/tgXWyxNsUQ9i0pah0GKJCSG5vvX'
b'L8EAGYJ/XjPWxycx6YvTWZQOJmWkuK8Ih48lwh/PYTj8vK82MybyLmvS2fMEBA75HfocecXNuogW6YdOu92KWd5CjHyzTEt7VD2T'
b'ZT9g5nXBp7fxhYFYJ1vivnrGdYgCzD+1H55wJsk5gtiC4XpmRBFAtsKp5+ekyL+B1reidO2cOSjSQEciVwVgkZ9BT+mz6WvwIB4B'
b'YFN4MVQrnmdT5fccBIOOT1fQV99G6WLSIxmrev7HFe/LGREDWoJZqJK9Q+DnJzzra5EF5slyTAv0AXhb3jFt1x1w8U5XLp7O3TH1'
b'+EjPMhsmb+tfzI6GF2WRCTS3MHTp8d0I3x7fvtAc4YAxhXbZUgZjqhLT9WQgkCISMLbILGOWn0h3vSOiWjhb+BdTUIuH1HJ5J3Ne'
b'yd6ofPM7pdovecHeVf+msvXdWQTAT6FiUf1LpAS073RdCP50Zi2gomkIadg63xk1oPn6E7Wie6AlBBYcIZRoOw8Eatx1+2cl5X5O'
b'tbRudT6SCFIeR/SNaIUaO/IgzzJ5fhdaZ0QBxxDn6kQIcmGmRmhSG2SRCyinn23C99oRv201RkAFH8WXLk2NsDsZR1AgKE2dmZ0A'
b'D5CUAFr3lz6gDIGucl1rqxGRUJMRFWNbkDp5b++dEaDwDeNGSjgoWgY9T6ntz3MBIehP2FlhiiJ7J9KfYLbaTrMcFM+r3/e0DBGS'
b'6RFu3s2vFA7X68Ro817HxVSwAIVqMSn9T3yuew4VUdQziAZWmKXSUU4GxjcmQKLZvqE7wYB0q21GILeZ0HIlUAnQWqDRzie+rm/H'
b'zclwBFzKbx+8vvzEiSGG5XVCyQYzT+KlUuBuMVyb+xMfta0WZcXSIgLo8x0cy38YY7utahNpjTRq9ftN8dv/Rlz9fH9rR4m6VBA/'
b'az7aQg+ZnBmpUWyn7reGeBi0GnExvcU5Pu2qxWVH8BLxCARhMhojvdAjnuoZf2D30miOs8fV6L+Uj2r9gCDRnIsGnGbNT9ojvypi'
b'o9wt1N1wal7fcjCIa2Afw0mk7wVckTr96sgtmhxE4tZuXD1FyyPlAPRSROc/wPukwSAudwduccf9l9gNaDvgjHv0JwkruM54TjoJ'
b'Yp+/EOzMHretK0cjhO4eg6SWWJ/15aQJ3F56U25PMZX3cTFNTKH8KE3lqyFN8VioFFs3oJLf7OoDuDw1hpnFbye/P7EBGrn6eaA+'
b'TS65aZay//AWo+KXlw8T9AuL5/UQJSYkHOKqHd06HEmnxTLLya+gxWsJ3b3mWKbJXALkuVet9EtP5xScOeJ3mpRPvOaJyaoQWId2'
b'fBT7vqA8GyzWUrmYQoQeR+v/ql3dGR3AU+pdn5jisLi6RNj9ikepJ2o1oIUai5oujsGCj+BJf+Kq6P2VQaSvQkpMNn7BMduxzi+2'
b'Ql8nlFMx6bHQ9XkDhxpOW80tSExtJGg1TKefuLuL9orSLKyYK7KZOeIPb7qax3LFEBRqAOfQbFEOHNX1oM9sg5JI3EzCe8V+Gl7H'
b'JeJSlOu7ZANNlHBVQOtABlpKjBHxWxdx9YliWOtwMg7snrc0Y51P7eieF8qNIx2JuEepAwXftaXJAKdGYGK39/+R4nm8FiklzUjJ'
b'bVpTSo3TBDhcGY24VNPNI3aHyqUMszszTBfgdBDFFxtXEjHo+6H8qCFSuT7aLIbSkVLTmtN0KqjTSeerjSwq8TojxDRVpI7fyMnO'
b'VCUBaOaAcDkuf5uYFgziILNA/M4utVZNgcKv7+LrjCYJnvu9USJumQE8tJTG5YMevhS7meuK08TJCzUKnja+q6/mXOKen6h5cPWg'
b'lEwuI8tLzalKX6mF0MiVvnoa5pUewrLz6vbW6AklOnY/7cVQtLK6zWt5VcE7x07xzDEW0RNUKkGA3/quPZpDiftv4JkdIWS55/Ll'
b'xBCcduMRShkhPS7pAYX1WR91fRcfzSHinaYWf6BeUzk9kVD3k2owY5wDJHieaoCHayk2qRri5+YqHyMl63zK1yr6iBR6GTeunlv0'
b'BJbGdo7LdlW7Bwrrvi7P9tWqRpT47IAK1vXHgOaMNrgfrtzBaB7D5YitCzFsd4hJAq1yv6sN8KrU0Fqf8macG2BVt1kqdfWbZyUB'
b'BXJd8/GbW4UkPXnDak4VNLzXEzFu/aEZP5rCiesgI+J3bIxAZr3FdI8X//BtfyiHP6y4V99XKzNjcbn5PpdQeZRgg1+1xyqnXnLo'
b'sJB4nxtiOu2vKd5P9Nr56sg6qvsrN3Sun/dGCvC6bwjpc120t4o8pcWGA5JX0Mo3AjtrfldrrUhaWvt0z62iE0I01cSyV1X9RhWW'
b'2NFTiatTukVHaLvf1VuTKPE461NOoVnwvtPifeJ6UkAjxLzyELcu3h+wu3pE33z1NrQEdY4RqNDlzS2WRZwJK4dO039L8czHL8et'
b'kJjzbX0vqApWNcT9N/DnCLHfcrS2FVsFyT0dxNhsxn6T5mVmdpG8tZypN8fcTwrGur9B712C3b3blNfVV33a4nyf33poV8bzVQvk'
b'tzSfQU+CwRwXu/5e5DvGjund+97re2MynSRtNV/YrOJYAVuvz2+OVhEhBdKRQSaty66qVLDjxhn5EsHMflNETV64ltLxFvy0tOfu'
b'sNQl1END+03GcyQwPY74Ib/JOEtlwIIzXDniK5LC/w5u9m9jLHRChHSefz72o8/3CDb95D5SAHEK6Yj5FBf5NVzEmfvb5puz0Ufc'
b'dvV+mmdVG7g6h8u3+70PkVkWvej+NqjeZEFKWmO9kI8iPCkNa9z927U7cIsgRhDI+Pbhoa0S6TrftromjT8gQwDRn8+3uwBuJN2/'
b'IZ8FJSWAEffUk1swfV/d0r2+0+CIpuy/TeXF/Q4anPVu6UmKOKy7YkNr4WitkpbjEEo10vdFtfOZmeqThwD3vesT9iF4IMcaakvN'
b'2LaArAitYbwDaofFW0XNKgwHAYbbrl3Pq6uS7ma+bUmHek4J8gAE+Jn1a8snn9jppgOU9KrImA7eHUaKmEzV5zwxBsPUQSqMqunm'
b'vfQXqMcSW4III92qg3dhnKtJaUSOTakzwUCIvCzupq6cGBmk8+me7YjScvXbpny1Si2UwJzQ9u3P8+liiZpaW7a2kb4NtEr6EaLj'
b'sgF7x9iW3KgRjtzoGINzCdHJPh/ZJdHDTfU675tO3O0cQFMJiJmKmzBofHU97v7D/aQLvAon427b6pIuVRROwer4sEKDMPNo/bhf'
b'av3K9iCCMefX3SzpLcbfGFGrhDe4tTInjWi2RiRdgrSahNpu7EMngHc8CBDy7IsTm6WLFOkzBZ32v2It6tZBnCu9/AkTMcJnLWSG'
b'5irkjCcKQfWOtIcwenRwTxajM8HqGRXcIE0wJ6UE2JrxQli1Ef0TQo8a2oUuYlAxSd9Bbb2wJo6InTyzn/qAyR5pSEZJx9Eq5oUn'
b'RQ5hn3kUgIFDtAzXNguhRzGiKfxFV4OA9wlBsKTvcB8ZCCLY71FQZ59jVrRGK4telMBEMnAP+5uahCItcsBUETXAhE+2xygo1msx'
b'iucxrYym6cypxkm5WWci5B4jooh/IEJygoTwkJ9J6UEgbLICKLDsiSR+troDhANDlWR19HsLJuf4djQ2zogMkn/pkq4akVakZrmZ'
b'tF+UhLQCxOEutfnTUh/9AgJx8BfJTm2Djnhme8ehH6SeqPExUU6MghbqyAitrZ436zhmcjlLppI2TtKu3ZVlS/Sj2t4IDZ4vBvvc'
b'FypxIPcYK6NnomvQtwdaj5ETJVwKNSKtZk46aiU8hD2m8CHiduTjZTwjvUmydSYpPRUJy1n1BzyjEGsKHdCxfHgRtpzDKbCaGALn'
b'swBKpvaSLItgB9Q0FEGDOI4wtaaNkiP6lZRWyMWRPlPNdefslc/M2JKO7B4807wtINcICtrfqQF6WFdInyWnofFZCBBjAilT4m58'
b'K6pFRHrnZ7+RKKH9gwxp/c75KdIG0p79ts8KLUo8c7Cd9hmypLYlfJZI+iVNyNxVnZ5QzeraoUyGEqxrhEkuEIi3o3RBI0oEwhM9'
b'fWTaZ8J5cJCXo0QoXRk3HF0uWZFebRlwg6UZfAp1em47XAgvnVLq9IyCy+uUFGlHTAonf64IstlJVPnQ53cmw+fElXO0lPVW3hIg'
b'YdoyS3SrPvG3X3Thiuw86SeF+m582i1llUoV5WpO990puKN4mYIVUVBaqYphinKm09ujZELQVG2XK7Cuyi+fp0wWltaflUKQThGC'
b'uB1zWgSdwitZgvw6ccJfMZgiLHHkwoJG4+4W9vYI2dvdyDdTqZcoiFc8iisStKaL4nDf4MsgK90t/BKWNxh+Txe+bw7iGBAOKser'
b'O5UafFS9t++j9UJB2MANI1l0ozcdZwh6S3fprjyV6RibaucdyQ94FKS83VnbZhgACSeVFIOvL0CfQM2Gc1tZreqKCREp0NmomvEM'
b'JRCnp05dHb29RznxFUl6U4p2G5fiiD9wk98lk+YOb37N5zb4dYMxMJSS3KHlgramaswSCcmPcO2NXKRyEJSyu8f+fImJ+QYo4anh'
b'gXMUA5Z1SAZjbmbGw2SKY6hv7UTahBq4P9W3Oh4l2SE4QrNzmM9H4Hl4AkCnvLVz8mB+/mZVLvltqSPTNuK2H8KY6Zn7eZ/dc37o'
b'Sb8Zmz2cJx0EEXlzziUftWZdtS4veg3iUH9++Xv3hAK7KVYkVC/4ICY0vzOW4CM5ryEKwjyPJ2FdRJxlkhF6eRbt31Ck0bOEcAHW'
b'M9BSgk/hiPcFo0IB4umKyC0yxXeYiyZ8RcZNfa5LV8IGFef7m3DePe5EwnGRKCwNOHaOg1MiH8g5jeGHsAQW26bWBftOB5LZUBA+'
b'ne/lT6HmhukCIeeA0GCKvdD1Dmbp7MiedeUDBrTsBvEDp300xiJ7XqBE98vPLXoHQfzDSIJ+WpfiUmLLTheR1RQCTYbwXEcy9XMa'
b'X/j5cwrykCapWyhrxOCsZnM4Jl97Bxz25jvx8zx+J/Y8CGk4XSHclUZg2bEjC0PkVr1B/hn2yN1kCOGkQYgL+h3GajsnJHDWd0IP'
b'dYe3G+HJw0gWtN5q+/7O97Wom8VNIQWUQvaFP7XxRGu2noP+Ljytm0y9Ot2pjEYMQkXPI38BP4tnt3wOHgyTRb5jqvetpUxAulNg'
b'3RnUY7deZv+CSmBH2kHi6uSNCLpVrHWpzZ7L6RjKOxx2Rrp6MpG+PShDNkMUbTtSIO8YUGnSpSadHcZiavHaJy5O3gBLEBdTZDEy'
b'ubJ3rNk7xFs8Z6ZXvJok7mfFCGuLwA1bCKghQX96XdImMdXDvlrFlVZOredQ/4KAeX0xJun+aFjZ1yW+QkaNBthdvfdaHElEUfHE'
b'uKd44KfFE0gErsYWbSb4wrUbrm2TWPQtvnq6TcU6ippdSOwCTx7K6dioSi5A5ho1KRIX81BC5rp9ON6puGiNsdRgdEI8ykcVC2pk'
b'rJWpJErIwRnyYI7IYILL9U2t4y/TzSsjKF7J+aSYXSKuFp69lIPPdiIBOL7GsEtlyjkjrqcS/Cd2CPgK9MFhA5Rs59Dgyzg9TZul'
b'xy6h3ZXWfyEuNa5/EylP7EKrs8aNLuVOdUGKd+QLB01VQQxw2SrfrhR/gC/CoyGNdnaoqSNsT6JXs8fQSw3rb5umJOarCs5eyomi'
b'DXcNQVEboPMXkhyCh9GOPWOMiMf2CqBw2Gi0VtL8TjtdEJlf2iAnmXTwqrUpRqMioLjczXiXQGGmP/v/gijY0m0ARW31wVp4tzLq'
b'I/7QiV7qesAF4oPuKgOVGuKbz84NIl6oMz5xiw2nwxMY9aH3qE/eZMnqetVCPyI5LHF5NXqwpDW4nLGYjr8KVDicpN7yk6fMhdy2'
b'nF/PeQwFaV0hfrPj5S9usuX3JrbHleJTek8WYsHZWzk+d+wiilAVD+aqp3Ba/CbX6xymsjP98oHWCldDBGbu0L4i2Uxng6c+sWHI'
b'ZvRoNKXnxCCBgdHy59OJDK1oo+v5xO/sjCetArS3duV63EZPuDZHg9G1R7Tdn+NOgUuVAOzz0Y0/jUVkcew6KluM/sWrFqfusQMq'
b'EXUk6jYUQp/E1bDEV8W67jw8apq0Y6bGwqpUn0iAvi2d64eLII7Q2hzjw9GcCq9ZbKx3xHBHRBt90P7o4lWV1pO05b5LwfVxz6iw'
b'R/fIodMH0KORvroGTFdvE91KfD/t1aiNUvLs+vFpfxcq9YT5CvJFXA9Dzg7xsx5yBgptOe5s383oMlLyXICb4pahaK4v3QzAIpqZ'
b'WY4Q+TtJb8jesXiCFZh6mSxGuCaFl1iwvVnp8JxUM/qqwjAyBBS1N6X1YCB4p0cN8XsarXXEmEUhXtNUrFIy96+OYg0lptSp/j62'
b'GdfTzDRTHH4sZerbLSNL0bdUjsV+Qvq2vP0pf664EVkhtc709VUn6AnxczhzBigqbG49f17Rp70bjkLS7MLR5cWQDkvUGC1HTg7+'
b'uvX8jF5zuuoV8r7F2ysdcXXxkpTcTLxfJc0FSH1V1efPjqLGYmGHCERC6pgKm5GwyAwQLOkWvsASt0KacxxXWzV30mHiDkkNu7A0'
b'/tAxBWl2fG2gVEu6VYeJ5pLcF/cqpFiMD96bkYsuweijI1GaTYlgqcoTkRLTkBQN2hGXg1S53W6Zddb8rETvWJLK2KCqsw0vEaLR'
b'R7HaJTZZf0+SKpQpOukV7t1VjFplPFyda1vSUa2jDPP4XcWo+/bMMVv9k1bhiV9zhIVmQgAxuHLOdxK+IVdfXKaTQBJOAn5QIT33'
b'wnqrGIA9b/Tj5Fm//qeiJq7d5m+wTAjhUCyZAvWCiHG0t3JpM7OypTIKpDaRobAtCiFzq7hm6LBUpAtIi1HT3pEBPLEgbGEOi6oA'
b'SWUTLDd/xp4NiMVRlmOpxUIqICL0EYewRkGMpNrHsbpapJGkQNaQTbQsw1hCTFlWvN2WaKFcB2hhp+vZL8h3qp1BeByWkmw1Q9Tv'
b'D1b/wg181IMsDVHYJen1O5rbiEcX6sdDi4EuLQ69WyoAAzHT9s/AxJtde8fVUdRF5u/cmGIQbU9KBWCIVDBl0lzEPuz7kQJNmx7S'
b'd1WjApw8VzgMuKVFXy/hP7OzXZxZwAx07XN5Vkqrmu5ABfmgDvBRKiRyUvHOLH8Iihv4M1VQxlsZ6RxpUJ29PyRkClMhZdNI1+wI'
b'kH8L8X/2Zr3UhqmLFjKecbwEp0xqkstY7nzwKR1iLFnqz/2cVfx8bYWYxAbrkfCKMhkAkmVu4ue/gJzSfDtycjWl3RsFsfEZVIV3'
b'CFBCXxMejzmtJX1j2pKeHa9UYH/K6iy5XqFZmLzaeCk9ydRpF4dENdHBOxz9fEiFxwKR6InyMrpb2qVIfdGrvXsKqyjBxXiU46WD'
b'QYxYvIJmUOxLo9x1lk24Xd7lkdI6YWlzHToKeq+RY1sncU4v5WFTTjjpphYGmBCx+o5sU5SXqGlZdEBTdp4PhN4VuXXqBdDttO2E'
b'sMgmPwQ84I+JiHlXpZ0YBtxoegmOD22Z9JLA2xRSABe3pfOkt06v0b7F3fyY3x6dmmlYg0PNrPYahWIsE34YfmNHJKWQs5OGliVJ'
b'BLmfNvf9r0BIRQpZqTv/31bdM7xCOXJXg37NUmc1Mc3rtn2KS2MZ0+J9aAb7T/9y5ErSMtQyr0qG/b1/UjB0u6smPaVXNUNIZ/I4'
b'XqFiabehT7ZFPl3QuWDf0tfepzEd0HFNNqZ24TCqCW2rwFvlg63cL0o0rxJfXSASEbEBCNg94vWEzT/oR71YfF0QXa4RpiOqaHNE'
b'+qWnCQURInST+DuhHJeg14m0v6XRW4oUk+mo8XvVjEgJxXZbKN6KdIPuUG2XyhA9mRQWly2WA4pqzXCNdFPha+mJ2MglkKBOEuCc'
b'Z5bvDQFqX7eZjxsBrSlw52g+r8YOZ6+BS7ypyXzs8GiHmcjcek5sKRQrhqX4BO1Rx/wiSN9XIVw4Rcf81SiGo3QhPBDHccorDDcx'
b'ZTS39bUvUHafK2PGh57DoPR2Bu3EIe4RUorZmskodhSzoaDI10QB/Fo/WzPaRJRN96sW8JwgJUQlEVkivNtaTalGOHV+Pu9RTQdF'
b'PxDbfAcI50dQSbxTY8QBsrPRBA/S5UlD3cemjHi+pLsGBsApRtkS+lgWMF+Rn9g7pMGwzjRMl2tPL01gYdo2Hd1muSg9Lq1a3m7D'
b'B9czQ4YqghJVAnVY07FYpEVAhUjf0psRMXxPNNyeX3bUAU4lpYb5IapqND1k/FZDgKkC1bEIpEUGKFIYViJC8WxGA0D9LwAeELLi'
b'VM0tKtnf6b/sKApF5GQ0871JoQJR9FNOju0ZoGogoEM+6hmnelq7aRyo402r+3wxS443+6VH1ZGu1+acs9901EDo4mECGqWFdJog'
b'UAhVPevTSDRch7zIrRp9QtKqaigxMe+b8dS3RXQBDZwIdwqQW9xeeG5ZQQahrfp1+T2IJC1CSZxBprOogKyEOzCPJu2KamKEELN1'
b'CdPgfGqHNn9II97maNPh0BSm05U6khXRKeEDN7FDnKBYvUb6M/jBEbVjmoKgDnZpdTsdj0XOW5wVnLAjrcO3kKcoJ7bxCBG+SZNd'
b'xi6Wx5EIqgdiIgNhBYqguqrsx3gr4bVExUf/2IclFPdlVx16LIIpi1KQLrQYuCVG+Ghb1U+gh9yMZVMzwCkJRrtTClOcr1V3mv1z'
b'CkTkq6JRoMGOvQ2ERRFihd9GhDBJ9S6BL+wI6uCKVYFbFcEkry9mzj7Mq/6VSE7qCreiDgRUSsbRN6lHMVGIRspCaHun6SmYPjtG'
b'R63uf8JJ6emzvQ93Guih+wxFVqlfhOfIBUnI3ns0ScQ8X+KAJCO4fBQKNludNLtC+/BXFabd4UbAgrT/9O1EmJuhEUAizjnT8d6U'
b'VAOi0L+aJWRvYbx1Ly738P2meNL2H6eNAX6QsS/DErFGkiQQ878CzqQX1jgwyN6rejYFtfcrgvqi4WogVAyDVuinVT9cJ9BScTo7'
b'wEkIpz8MyG5uIecJ8J/dqd1Ibr2nW3bB0rcVpfUSa8z8vNVnYz3flppW4yAge97z246hq6iulNhFb63+Yddtfz3IJlUWR47X/CVc'
b'cJf+tGtHLadAyjFr1ZAey/yC/PF2n6piuJurrAJNyK8Bp0+lwLbAvEdLeTcWpL4TIdDWHV1W/qQJZYps44bZiWz1YcAKQHG+3RPe'
b'wg0Fx503tkliIQTY4eU4MZ/4hVT0/qk0tvuLwi2EAlGsHDXBNa4au2GqavR+zvBNAWRgATd31+dhSKBLXBcj+JM4099XekVAQbvu'
b'+mwWCG+WGCSmE/sSiulQgG1RUI1BBg+raC36nZlK3KAZimui3k8rCe+5xO1QTH0oGR6aZHWGbaxa8C1mCWz8nUJyPIKXy2T/FRog'
b'4TIRM9zPlQPIpYvCYTjZj3AdiugghsjAOcE9ABjA62jfpIJE9L5XkSPM48S+hBWjCGEZ4cdNNUtcETts86BJqIpmtyH8PDAYhUSE'
b'0KMbCdmAmUh199efGKgwA1xY9eSEoyYKG/hLKJb70jACFqHQDut7OIVPtPpSxGZcECf7ER6ws1DwLMfxBV835btqLCPchdZa1Bbb'
b'buQfCIrwBVj+trZIVwCZ1C0nd1GcaRJPeflHvt3fCfJlC5aw51Gz3aoXQxmLYbrDkNe9Ld/T9iQkgNBNzkAnpvzuEzfnCc2E1lK/'
b'wJ17oBa/yWy+fgh1P9QMQzfQYKkm/9DTDU9ucW0lsi2jp/v//gKy8MyES9tmdpB83nND0dvM9JU9OfHpnuN57sf95O1tdPG4OIF5'
b'B77H6xzgERichxQ1fSPEz9XxRDSj3DfLiUz/Izfb6wFuNvougMYRd8SOH9QcEfKtDgLkq7mgn6CwcmKRNBJ8xU++E/EZ4sGbd1BH'
b'84ih9mDDpddGnLKJEd2/odJTP3bcoaue9S/0yIl3EmtHbgOAahITLW5APsdDMjZRPMFTOfyS8ZKH3HBApYmM/ORzlpi60tKHfX8R'
b'QOwJGOosTAy5u8KOQm3FLweMsK6QaVUtt5k9Lc+8GrHUxMashUBCNwL0+d8IZgBqRgUwEvI3qf0feRnxCO+VxVej0NX0Wz5qdsnX'
b'PBRFCnnJAQ3BxJUYKEWD/jzg1qjdL1N9HfUnb/6+Dydmj7QbkU4KMmf8pTQb2paX7ZcsLKf4QPBw3ysblsOb9o/8ytxD/vFBPhOO'
b'MNZW7cThq3NJ+/sFAXa3FJNf7t9YdaK1uMNyFiDU1BJJzJnUBDDIv4n0joM3NHNEyI+BO8l6gjpmuTI8mSRtw3R2lh8jAnO96Abi'
b'DkJm6fEEdXdPkZor+ogR8VX7O5gC/moGLb/zjJ94K7Cny8fIrU58Lt5boIsMvgCAeNWGNCwndf+PPNSfMuOjWaoL9ivGZVnfVwAx'
b'/LR/doSvHAOSvMz4xbPM4utYqtvtgbrecWc/uciyJB+iHog74OutGmN6U1diTDTeXb/iJYJIfwYr7XPJK876Jx8lBlRvAme/D5oW'
b'+avEJp1qQR7wfqDS1x1Dot78JxdKnK8P6pnQ0/yOZzigcQeKWDHlnfZeOaQt5ziT5GsbAPHJJ+ZxjTQ5cFH9J49NiqhW0sPCXClW'
b'sPjL2CfOZORl3NDUb48zeWuD8LLAIB3x3VCyWWKTgkf07nwGKOCvfFbj4udCPa6YjF/AqD5S3qPDGnl1Nsh6zvGLBi6wfl8Cqfy3'
b'EFf8pY6wEyRvXgBqoOz+BvWgJg2g7ctJcIuPiLiRw9WU38Ix1fmMX/S6YkhqAdwxpGmssicmIzhH3GDkYYp4txFMAO9o+MwKKklW'
b'7CLwApfqEWHDrNXiF29S208OY3Zc/0ws31j1K+4IPqrI7HlqUjU1Ded9QDyPISHmnbse4pI2thxTs63kIZj1/iP3F9LVY5rqCZ93'
b'136Ajzh6DIhqPgeCKEm+5tJ9ck7o2qIOA//nH/kxcYOIssOnJVnyv247xF6txiNpmyUG9GZaNnWFPh7S8mE5FuFPbrYb5P3DEajw'
b'0NNu3l0CQhYv7kAqI75NqmSVCa80Iu8AU6craRltSXLQaJvlByssb0CHWDAkRJW4hVE1tVUb/930HCNt63szgIfkFzSXkAPG/Bs+'
b'SDRJktDn7xfFlNWSb9eNVHdGK31E4UivroWXnAO2RkHJKd/8U6Vky5pC6Gfrz5zRoAaldGRO17xK/k4PxT2RHzMF6I1dnDzrqf3/'
b'vOHnHKqoRL2n35QSqFO/M3LyY3EHGkZFFk0ByXN5z/jkR8DOktc8DoSQs08QIDw75bZcc7saQ0ZF1o40SP5Oaxe5AFXXck1TcxDs'
b'BXipa87fV7B2K8FrMB0tfmK4RnxikhgsppiQnDNph3zYS5WaeW0uoeYmyADY08TizPhAed6JjQ55MTqIuqGcUJD8bQIycjmeXXsm'
b'cQvaZPpoeYS8wTQrscFNnrs4v++eipsT8tNGy/2DM32aDaE1h2QlJ/bYLa+3fTtdB9/DUCt45mXHD8gvNm0I9COCfpbydxqWAESB'
b'wXGn/NmXhk+hy+czfansg/7arAji2fq2xuYSL5X22qV/cnxJw/nQLEB3SsrZuYIt4STSrP5AhegyLAquUM89GTTPG/J+wtq4YifX'
b'gGiROP0T922PC/HYJ9/B0aJ1SL0rju7TQ26QPoOhLOA+n7yIcVfyucJ4x7UYPl7Vg/Im93eD2nxUk1nst3+/eJ+4ji3k21Efn3JH'
b'AOgApPRWPjHRlBG4KWfc7waqStTCVgZ1n/jF0kYQYhzXPHdv82ED6GS/YY9hOxVTdguMsn/6OWurkUy60XVS0RvcCRqGvtP6OaKu'
b'DTE8KTEcFpqrHlEz9/3ZE3CEHnMoAFB60p5Yu55kXDBOmMR0fgS5ApwD85OfbsqJoiK01F+Ep3BMgXB+M1p0qNSQP7P5s5TKMQGI'
b'kN3Nxyr524JaIqDs7zimzLB41yd+d+NYLFtfu9YoHvwssVaoDKaOOeRnhS2+Beut4xh89uQhfn/Y4tG+xkEZhHL8A5338jzp8ysz'
b'Nqi91Uh7TZzwxBEh2bg6PiWQ1+xNl/35nCbjTAPttGOxbLMsNct7VEjJwt2mj4A7YcXejvQcJ5EEltHzHRCDbt71q9AWIyK0ScKq'
b'5BEU2LJirWw1jsmrEkp2S3NYhNoztJz9RaK2uSPNoQAabP8MdwptQg6TveWg3RjiRIZ0T+l779ZyFGb9hg/rs5YcJH/DkPQWF9Xd'
b'SL5vbE5bpA86vYWsMiIIQuA8rH+o4k7Sdr2/FOpLTAKBhVbTVyH06xAY8rtjG6Lgcw+dusJiNKCjfZ7pkwN52TMfQZV3xjoCSO+U'
b'MGJVeue6eFD66ortSRxHoqW4QtO46xOr2Upi5VpCP4F/iDL/A1TvnnhkapqagMqu6qDKSqfwqjaFlpHTwwuCKQmSdIvH/g5KEatq'
b'b1JpZh4CFCWNi5NKJwHdYhZTuFM4cKlfv24HlPg5rri6VzRIpf184yMUB6J3K/cTOrOumJpUm75yvrDEVWAk1JYdZ78olHSwcQLB'
b'Y/xz7Ic4Vf/TSdMjSAP15RZroPyUE64GYB1LVpYCLiVsFJA9qsInJ5lAIiqhyJWwYuiryvMasdv8EZ8ZlgjRB9fAyS3NM1NBCe2c'
b'eLEkAlI7J5/QCWTWmzWRfByQPwJ2URtzxlooK5SlhvjGyWskBkx0XIAxvy1HeWhRpxzxrMe0I+5CzzjNUaYM5Lw9Ay1V5vAX3mlj'
b'SgflOUltpEDRWjq+beiHAYW4dRYMm/xw4auiUK0JN4mtmVzVJ9YBtFU9/B1YQy1wOClswLP+ol+zqXwJb6Hc2HSps7qfmLqpjK3d'
b'm0pubz2HTvXUKNOANa1muGQI15YdGvGt4VwPcA7UZIPDMWvMOuKuRqit1PUXZ6JgaWhlbD1FBNYQVzITiHECvNipoapCH4P0bZc4'
b'2LqwhigiAiXnfMYaXdYCvqHh5KQO4ncKkmzg1E9s5YibogVs9u3GoaxGbXocpeRkMuf9AZdadXmb1NEufn7ETVhYWwR98QF0cyhe'
b'icFe7Z94Gm+n0+/xCxITflOifhMxjMhC16LiI31SAdFmLHu25WspTKmfdE4tInD5MwsH1QDO4nI58Sao4qxBVSjQUiVVPumOAnHA'
b'U/w80iH4IK6GxS+TPCIRu1a+TviDFu/r6+fdsQVCnUTro6/uPSweiec8of3mQi9KIxzLV54YkrpSGEDSE4c/ZLHvPn6gGTaThIpI'
b'oOF9FF9yilSYyj24eqVNKUhc2bKI24zXKbFrb7X0IoorJfGQ459gp6C55X2wzQZ6vMQUrGyLx4mziHTPFvDqJEdzYrMkO+TalalD'
b'dX9ZKRPRTQEHcaJFnmlRpFqMXsTXcTL9tG5J4KDAwHRWaqltaqpu8ov1V7HYBFIMFt3MnNc2bQhtutd9xhKvpbqRqXLPb7WwERvH'
b'pijOEcrBpygGTTE/e+TfNvhVFt8RjjScNm0HrEgdEfOssnmqgUneTlz3Lxn41hmzSzHZjU0RaRHwJtVkz3L6MoRwDVyVrEJw3VL8'
b'7KNp6di/1UKpt2p9AVt/P6y5bt8BgXmH+LZwJotKUVhb0IOPnnlM+l60mocCoJ9ytlmR2OG53RG7P2TRQ807JE7Yz3NFgxDfVbra'
b'fklVikIVdh06k1auFgzALmDrISzl/DCI5orbVhntG3adyHKFNARX0fNh9id2/5rYqEZmo8EbPkfURbDDRk+LDYgul9rVXYLOVWRT'
b'eCPbNW3A8razR5ILkfRD7f/3fDN26nuzccujRvz2plUzjmiItUkbBiZ6BPPeF7lCvN93HVcDNSjtaPnyU8CPmHiNy8eJjIMwj7Xd'
b'IJ5LHSXiXW3m/ZGS21p0nPWSr3Oa5NQxx0q7nCxpxI0eCotrtIuipq4WAdNkAUAKt1cEgsFxP9/Q3zfm5ERT+G3HGJ8Z5Hkh4OaA'
b'tZ6orHuzz82QKih5B/aIB6V3v37aezGoMybRDB3PvvBkAQZigjnEbZaWAVHSJKG6b4cNn4auQpxUXYEqC+LZ4Zw/amihu+6sAxns'
b'pJiUSs7h1Kky1dFab8zh+zpjw2Vy71kZhi3DKG9TAH8GBib7sIy7ifj2tYMxd0MTkpO+Zuh4b639dJczQsmz5nuP90n9RbQKTsCb'
b'Q/ezDPScGH7TCBkS73vjauyB32pZJkzFIOymluDyORy+1xtvbYc4mF75EIqpeVBB/8YJ3WeF18gfJgvN189uLxwtb5rNpCu47Bzh'
b'iDz7VjlBz2U7rxu0tysC7qecHr54UICTTqhpgm1UxHq42UK3LMZK5oGvaw7RMQQR4nvuE0ecHhTGAv5ADZHLjzWL0yjaiIuDd/r8'
b'3wZ3cxL//ZzVFKuAyrj9G/lzE0tE26kFy1VRtqmRMYjfh5NriG7SlqzGXln+mke0eO4R5hByuDBibsmOj1haJIePdb+TYefXcq9B'
b'obean3YuLeAUQvszEuMY6kdgc9ctRGQcGTjSZ9xFy1IkwzrJXUML0Oc3jYzRBSjTWho9scTRsK+Ir3Cim1uZUcHBYb332fIrpHBn'
b'2eZ5n+7cMQbQNdxZdHvWAHHD2oRkrN6krulAB9Ax0ajVS80hv1M7usIorJyh+U2RmohwHhPcH83vuzjRW3TlX6HimU/VE1Sr2eqR'
b'HsjDPG3NnRMoaEfhSdIDIsFLxfuoOoLE8XHbQqfwQd+YwwznhJC14R6rW7wHomBV1UgvoIpa5C01c+VE61SBPzZ0LMNukI04Xl9I'
b'MQ/d0zWuU9lovqoTRcP7XO5vlgHNU9MS6Kf5rmExrpLO6dBQJ9O59AmB+3Zs9yCll7v78U7i+faL3XU1DOE36O1dUTeW6JF6K8/v'
b'6aq0yc+xwojpKtmxOe2Os/PNBadBdHtN97F3Z0xjhmjv6yFVS5l0lGOHHA1C8ViqKo1YMdJn1U4/dBuGs2QU7So9yCulLjaktfte'
b'axkemt8/o1AW+hSiSi6KQ1m/etaIK9Z2QwN+U/UbJZmcM7H6ct/cc+brzaX5rDbPWkm4dL3oeqI5bUCgFSooZ3RzGvx2OcV051nF'
b'c3RmLqA2BVywYLAc36d3hNo03J5WRrw8TgixyzJBzVgW/X58uTx2c6FCV9FQ89AaYfVQfNXuwNxjrhoOBhWrunNOHLczhOOZDH4d'
b'z1eIL484lFrBF8BNyXI0RdlNsbZwALxzYu2/Db0iC8QHy1YR3902uZl/iz2vKplI81raIcub0RdrEaVGlIIM1RpYIdUsS52A85NR'
b'VAVuTsDWzSAVpxp5G9jf14HeRNFM+2fQ5X1OhBOnTRr9tFCeXODjCn3igH5TrPJXOZXI6vpkNh/E/YxVcQwjGbJeUxYFf7oLUd0/'
b'QaiXm6NpvjW8mN8TP9cK2TMibRbqt+y/VA71+89LOYT4hcnjQ16/pjhKhHC/eWhvu/yj4qvGEPktZoy+nvXPJIoeEAtijvX9GkQ9'
b'waD9M25AnWnEPYoU+LcEeekd+z9DJAouWtP6vb5G4Iiy/ra/dcMB/qcP3yYyv914qtinKwIPlmIMEZcY61s4IOD9KSR1+qfxmS3I'
b'Svk9SiXiQOHi+GeI2jMpBjjzm7F3gB5kGBOfrFOzTd1njRXBj/uaf2K7TszySYZj4qodo5/pUgpcUuY8lmTPmamwNL7XG5PLNvYT'
b'/juVGwOhyhz81gpJNMnm/OfJaaGDO7zef6YIPBeEPUk+JH4ngsT3hokvN55iKoRvKN+UvNXzJ4DF3b9FtN6GIiEAIv8oJatJwKrV'
b'+b3hEjKXPlg0xVv5XJf4PtXdyhOpjTGCtmtl32UVFqSdy7WotKUPipQSiHAtpC6jr0RLTTqIAsrAjxQAsLJCcXufLyhhyNd1SAUp'
b'Hc2+3TP38m543UOKB+jWIR3vXPPtoFD/KW6Aev2ZEUAWKxc/g6laxQ1weaR7AO4C1wBo0zmGAe65rq3AE32KgQptkr8zXosGHe8D'
b'W106uj1BHvp9Vf1IuN5mnYr324Cs2K3mUjwFDrItH+XKa0LawUS09DqgvVzbwLpXz9ysK++nNDEJQRCmvZc+T1+pFjoWqyobn3TD'
b'KjGGiXwpppiKlkgMIZevhfCsSwzqTashfv5SGFjSDTeS1czqcK7UFPnGTfyjtrwkBpDJ4rd3KhUlJUu5QMT71Ei+6Q/FTaOVoLxj'
b'kVspWwE1IX72nfwUiY0ZhBq8qpvaYSu0GIvAr3LT6EE/GX8gLdJ0AiCmqaSFOGrPUUN5+IopeEfVjaspEDshzlI5Ll9LkOCMcSzD'
b'LGqMbzVei58FeHO+cNTiauIYLe65jnIFiPc7q/ZPu0B2GSJ8GzkB8x061eJ9nBmUWBQHTezd487U/cyqGMk7OX5zPrdKrppaJA2d'
b'LiW9+h2R6p33pnh+k0XI+YRy4HpjJGvviDDpD316zt1fv0MN4I/TYnbIltpraXE1EOv5KuZUyB3tIEyvTzsI+dvXk39P5c/uPJa+'
b'zelbRe8A8+Jim7FdJeXPVwzxMykCIEbKp4BqGsHaCOBJTbFyYt7ne8+wV8TFdxjsRjo29LdSXlRxaeX0Eqvzo0HDtUt8GeKeU8+z'
b'2Ll2vDvAzEbOOs22PcRNOJgWt+w31m3VTt/E02rWOEld4taCCSWXy/NXxaZX2Z7bt7gAhIyroXn/zcvbitQmrVPD0Ne63tU7iOn9'
b'y3X0vtcbVxMhzZUOPFvctIzkB9Mfmjgbmo45I2igBvbbZXGNdgmJ7+5xNRBzudZJucVYZsvV2JVWH2JZhhFODyri4+cqIdzF6Pxb'
b'wM23BqGzyxIQkmPR+U8VSLxLwruDlDDz1A3ZvumCuAxBVLNuGkbYVcrEStumhUdr6cSPaL6ZLQKcaB0+eMhnT9kVXMtuCSE0BmEL'
b'paA9iCW6BOwpv16E3Pg1AYbfUGE/PAygqoAElQNSGH7OOPPxV6XHUWdT3Sd0vi1T83Shs/rm9IC7jUp25hVzukBbRTibc+d60KEz'
b'mj3MhZqa6E6Ihx3sbVD109rVG6pK5jW/Z8Lp8E6az0mVAid5c9WT3ieNjfz2HUojl+0VJLmeswUchR8JRE9O7OUGT888CTE2cqAL'
b'Qmsl/KpZ/ki+0DpVas+2V3YOgHJZN0H21nLwz1Teapd8I45dQ/BjVw8/9MWkUvr3ryZq3fV7LJxQDtjr/BJCjAt1a9JLW0PrM2i7'
b'VgkIfOv37p8lJ4Zwsrk5AW/iijozC3nKXGUkRzXR3TXWCJ+yu9UDWhOBYAuoHWoCMHlmiY9+KalX/8Q0EqNSUu5Idqi7lVBIhku/'
b'7nXvnFUCkzjWUx0nYaoAFU5nJui3Z7YTWt/7W9IKl03e/nnAZrl9h+/5aR0FbDRwa9EfI6i0BfzJ8jIaLsJOXhshR0Def1XKJ8DC'
b'PQkKi1iIUH/iLjG6kGZlY7/T0BxAyHrY50OZfLfvcuNlkRvQz/uXmUEMb4HEcHzE70kfN7h3iyo/PaoqSDDqVaIch19T6aJfLyIX'
b'30f1Tre7jdFrFEzviQcwZSoWzTCml/18kmNC4PNtPZWmZD7NMX4fAGaPbkWX3IhBvd29aFBvTzghozpZMuo2dwz0OcDvZNfr6+P3'
b'9b8jdnS/wPIpIJ8lBStYVBDSyyfhoc41HqkNMlK803Zm2sW0qpxnLUCx0O17bJE3A38lAsT+aTXdzhICw86Zbu8EF5vxs5J+c/qM'
b'jaJ7jbvidLtqB2+iLibdmS+l0Be3BMAQexpWGZ6WFkoPFENtIRP/QkulxkFN5p/PUjnz2fJWz1JfEj5fJj5g2Q6ev6syh9wByHSK'
b'5rm6vFZTTYrWdMouw9EE4l8j5Gjr37b4jGm/1H73p3QJd1rv1WhVmhX6i0S+bLpNPSrVWOJOplUy92/wIvVScdhDKVV+hB14rd1N'
b'G5oU0X7C0hzJfj0qux3CWV28pUMF6AYTUo8IMuGKvYUur3oI+OGEG/VGWO3L0eV/Q0olzJFz9ZwM7SxoAAxm6dpntcTMvjdHhR9b'
b'LrvjNrzCUsHZ+82fKznN/ISUBPCWdBanOtDQROyNhllKkBkgpyFwSi4aobj6OdXH9wNAIh3C56hV3+8ZgzfvB1Cl78cKTc0iv51+'
b'bnoxchyGp5b0mBN1Lbk0Q/7nMXIUMvAKJdvEsL8Byzrkbs/dKDkyDrKqi983OHbMZhXtmjgCa9/5bPtQWo+Gka2XGhilw0ix89K5'
b'boMoDxpWNzg+0r7pttdw33+tlyIOCs/RAN3g/ebhWWrt2rk+Dg/L7wfQQeW5N6dBEDOYivVkKzm/74oq8nus6p/eARGX5O8pZ89w'
b'wFG06ZDZvN+yqvdYL70qNxSviNhs1SWdTzEVCEdygpwtpq284+dKB3viCOmzRDCkqk6UdULz++r0kmhXnXlAqLFNpD2yyo95VyQe'
b'KkqSDd/CEzrij6vhrLzfeZ8jH9HKiKtvz/5fqXm2dPg8+Hwr1UwzomPaj/A/1Nq5Qzkb582hvL09xHP1wGfhD++kcHyDFHN4JWip'
b'kJZITJnESHFXNwbid5jXfNBnoewW7tfHWrxpKpvChntHADVkNgmECL3nDXFEvRE/O+CmR1WPz3/VYm6xmSPu2ZOr29bt6AlHV/g8'
b'ZrUSZhdFOjd8HsTP6Y2r+wyfR7X+5puvahD6KS9bVIOMEQthppZ2hPFVIgMaUvq+LQV6/oRuapeWxW+h9n+UdwFCaQKuyZ836blj'
b'UnjgNM63Xkr5ZqsXcxlLBwCEFo95I6yrP1Qzoh9D6ccs3jcV1eL04pUQ7Hpz1JHXsLoRr1niYurtxvdC71ATLn8Avarn9XnPBBsJ'
b'cVMDI1e3YOWTEgN1Ih7kgn7ai9oFUfNsbjtlJJ3nmSHGaqgp3levv5B17j2VK7UgKcxkYcaQMRzFYGKGU4vJXUWt6ZIO140iPqCI'
b'xAQQKM6rzzeJR+AhOfIjUhLdlY3v5hCrisQavKXdMIESd8HrcXW9+xs60dFtMamN89Ne/aYBf1nxXZBEUg8l4lHOt4i2mOWQrm0w'
b'GKkYtcRIDt0bn254Ppr/QNAnVwBl1D3mxUyGkk6VvHIx0CYnlPMiYiSYiEEO51q3YBGbLgU9Q6b5MozkuSZKkJQGZ5OWLffASkE1'
b'YyC4QMmFgXxV9YNO8VTpW0YHTo2pzEC6XyltxrKsX824NL9PpQe52EgWsKGu8204y2dDm7tj0NiilibIOaY5DKQZDPUkMxszND/D'
b'MPjFDrR0oZnM4hkuJKTEMcfxfErmH2lLonLM61bMtHYCgBPpOw6DlQ0sJSsuhEoGE0r8oRtS9RTgYgWWAPFVMfYh0nFdh9eFnWop'
b'wUS2RryVnY1Zh2ZQzknJwVYboQIo+CEVz5Kpqfht+4Jw7Ip3pOJn+JE4F1RpC1cdzdRRLBX50ehjzZQ14D5xNQhpqfkuNezjXr0j'
b'2lJQ3JaQwajyvP2nec5AmKQxOhXD3dalAmrPHdK39S4/NttxKh5D2GpY7nPNn+K11bXVlXCKyWDpK8Sslq3d837v460exZugnfcb'
b'3ZWO5Iz2p7e6wVUol4aI0QSJNI4ASu0tZ7NCN+P5gb1NUjP0LM8xIPahGBLKFTpa8MMyCIqwmobxlqzpctgqluLNovqOtVmEZcTa'
b'lAucfaWHoyJi31qzw0OmZaPqxORMazE6egpqi5kw2hnCrlQoUkjZfkOmw3VIxUnKKXbUil3KMNY2MxpDPmBG+X2UM1csFsoEt2ez'
b'n2/Bse6n8gxybm9qprioepqvyz6Rvo+2RK2pUOyt+Y2ZSlUh0c/+07zdGU1II+r10AG28dTV6WnouSlxl/Qt6ru+L1VFVUQ1bps/'
b'zUdo+gqh3O/rw1wwTOlb0j1vt4Vciws9+867raIaF3zod0DHFqd1fwIUFXaaHlff9yqGFO9Tbuog5uKX+l5Iz7mnUWbqWtLe/fM/'
b'1zOLnSw1aOQWEjBYBcROgylgAzg16dkiKBrcvgqVlC0PBoy0+VP6vn6FiZ9dVzJ4C6CTArLvvd6808Z8JKJaxy9KS6mAg+hJTUnC'
b'ZFClw74+XVVylFy5XdRgJV4jua+B0zmo1AlqLTJfhaYK+L72970JJIwmJB0GS2YXSs8QB5pNtxlCp32G0v76TshVdKqtpupV81MT'
b'RBmV4OYX8jdFcuD9c/H7GYWWCMEHkFJg3b7bi6hpVuUi+vf8b9/uEr8nNYkayTWwVxDiO/tWFU+wegKueUEQvtPwiBkNuqT7aa2Q'
b'o4ubrNpn4tpOfaOo1a7rtBByaItF7d5TvlttQjIceW9wOVZu9gyWP1kArsQ4TdHzd7iJEtMouUepOgBVZxHO+Xd/wa1NVSEk66lG'
b'8E4rjI1qj/Qo0UP0kg5sQywjg+ZNJG4Q5py8uxBKjJGerF/cfxZTrvXqTjYWy8UyBvYuiiyOCaihBytKbf/uLsI00kZl/pRWUbNM'
b'JflKrsB3UGwNdV0XqSF83lAXtdw7Rcfv9hSYAPP6vung1mUEgD78iWU2uMhwgDudjiIgM1DLEb4tlbdTtRdzf/cnpQARHDWCn9Yq'
b'rCJYr4JoFAVU8eq1lmswWoStFC8VKmq++w9qIujQL+G2awCXlMx0sEhfEB78JLLC1/JOqBpC8O+1Up5Lt7/b00gDW3BJAmDdnnrV'
b'KUDqkTqfEXX1/Y5oT0OI+69v4gaHHzcHFJJGvyR6BBDtOYO6D41jN9be+zqvSfTgMsxHn9TUqzum3R7C5xETTcasiXAe1HpNjYTY'
b'4NPx3KOyO5cecCRNg3NKbKuf02QEMSDoCTJ9Ef/oD/SH5lICDvl3JPVQUo+qrxEfsBdTt+AypQbmhZXaJ9F6idvIjAF/ANpyWs2A'
b'4iS1DxceYL1dd9hIvFwEgfH2rPab2otLJjCyWjnjYxbEM9Qg3feazMLPIrJvxqY7Vw0xFfwjHJnSSjIRvn39pt8X8EYauenBuGl9'
b'tuiOsZA81vR2obHkvLyv3I4ZQL0GKNADmSALJYVOgZ/24loC8FSKu4CkZqrwABLV4bi5pNslEDROB/KFdDQXTBSxgN1Pd5kuJeDx'
b'n508Ukt14QHIK82oXBL3b7LuMfC3lBzVSxQ1rSfJN/K6csqJ9+8gaH6Wp18R3a0zCB0JNbgGojRB9NdU3m01FpV33B9R9N3DtyVO'
b'dlJJc9lBIUp2z0zxcAUEyDC9mSkVFdf1EkUW/seXKYpVRdWKQL9LDzVAvIf4WYznu2kxjHxR60u8fhkpO8YyiYyE9qmUJ7CJ9Ees'
b'lW9uBWgQ4tZ3fqEcpTHn4wSh+XJhas4Wo/0NvbqQgu7Bfks+6jmGIxd4hE8EHmi47KAQsNuxtAyLH1efU85vXviGmv/QZilJxP1W'
b'jsoOCidrvcnETTNqXP1sj5uf3FmujBC4To+Qpf5QuhkFxYlac2EAZj1jYtb8lhEcx3H1e/93pvYWhGpEz5IsQACmqo5ios8Npq4l'
b'jPFpSo9eAliVFmG5u3BABag0Cp4b5aLiS8nLp1iHGuK6TcguqgjTlbCvOlF31SZsBO2J0RIsXxAKahNmXfTWPrUjuFjodSw3KSh6'
b'MzEJNLs1MFcXDtB1HTWc2zMUd8oRTUtST/lpfgeIiIYovls7dbz1fH31PMG3x/22IlpaKkEdxtiWmnAIu5f+8Zjp5PEUE1m7H9NH'
b'ISjBp3xLTDxbnIAxtTWtj/9jGHcdDWC3fENew/X8HVy5mYPDyHKleHE4TM9xdQCICD4YAnnmo26qJRS39VO8l+mK8JK/97S2ugbJ'
b'B02HqyWt6mamM9BpDv2+qDFOSaI57o+wxDsFWYwyWqogUOGrs1ZM0q6efXSU9oHrvnUsRim+l5p8jmLPFuCnMpvBE9XpOzE1DY5A'
b'/Uhe35fQXPF+xugf9evYUQdPi0O+PWDV9fktbYYlJ4Pif0tnD07QTnBV9CZKsezA7mWbFRa6jtX9UfOJOwaDYqn5+3zEKYIPVdpy'
b'zfwg73ajAEVIdgc0tNVFbkZ+rd35KW5YvZLTbpssKxQ4W/qmKrj6iLCapUdkhTMURw6CNG89SfQEsI+68cmzjj1TA6WOVVKYbHpK'
b'g2RHVG89UZTpaTy69iSiyhGnteocp5i9vCPiT0IJLmlvzjGd8DKDC8el31JQbkghHvnFTI/LzYb6yjP+yAI5Er4T2nzMSJ+jMz2G'
b'ZfhUKXagSkBUWRskxVtTL7DuExFW6jDUgg5YxAn7QNRNs2XP8wq9Z6i5U75siS/kiExJ0V8852CQkd6j9nCN3QWMkgLm4zFUo49L'
b'A0V7vnZz6lrzlv1sqh/KyjLKew2HO+iHNoimpFWnq+LL64uuwok1fO1MsoczxCevqKtgb2wuTxWIqKeb7/va2x6qRTl+IdBq1JDO'
b'qmZ5pCuzdRpzl9k29sduJum66tCWlxFLgDkYaqHGdSk3o8rXjb6ibEmwanTAmb01ujtGvO0rYIGhq2FQ+6RjiwyJtEfQpBv1tppQ'
b'6XlDyYGt/5Xu2YAkJFRQAOfJWEEILSm9hR5Em7a9Uby2hYC91R+AN4V9TQRFb/366LvXUNWiHHqnZ/CsXIGOmZ7ordMAPCkilbrm'
b'OHpuSrk/3YQQl/6AhZGEiFCwT2mZ1GuH9I6t7nFhvO4PF5wqsGH+pPvB5oEs2JRZ0R695w92fLEaOUvLCBxbnvHZ3RbX1QOEGfsR'
b'01c6QEOrP+XPalfoG/i/HjBDstrG8sBLq9/TP49e4VMMjUQ6w0wW+wE63qr+UJiwzrsY99jMIiMqca3i1+LIuIlQzfNP2QR9KgFQ'
b'U/w8BmJ+cG3hZ/+0zym2SeGrJeoXNnFR4ytwafND8KB7XmuQLRQquRzLfhuc38X7PFbiRhS8fhYhq6K1gA/Gyh/CzGWHf+p+T7TN'
b'GEWYO4Egikp7l18GXJDjp3yMU2Nd9IRfgKddFDw65hP/LdyTKvEeCdOKv/VMdY/wbUstCZDAkarbK/dZND5jwCYgdux10QKoR7Ck'
b'y8RaYO18LwKO8ibxUhP7N+xzxfgq1YFggYPXhVLN5YQic3zv5FScHLOufGAnlRCWx1H7h6dVxKpR/NreLhl4F0zhGd3kYb3exDUh'
b'iRQDr3sH2pMcdiEkdBUBnf0DjYBg9AbP9vtQ/0GNKDcZtWdAWwrBYszkwp47F64gt4JSvLbS/1Ff1dIpgutzE9lla1kEAzchxvnJ'
b'rxHOryAyAsUDPd0o2pBtKxL93eHZZDtYnt8BMb8R1WZ4xivsg/49QZ1lBTt3WSdfOEgdu4S8tTXrb/7rNuUwQFxr1O+F9W7OXeSz'
b'tvNDrTFplajOdwDuEGKp8k4lp2ntn2d4c5Dc0/3byCjYWR/1dMJKF/UXl7gcOM77PcI0guVVV84cvxuQTQvChVtrgOsVI4MnnXQf'
b'HyBJUJOJxLqu3OOngrAnOa+TmdI3UEWs5+I4qGNN7/dxh7dZBJoM8vbN3Xgu87fs3vkbU72yPdnyMkcQIkA8MhIM5dKZGowOpeb6'
b'WsJQj+uBoD6f/mZECFqeW/vtahQ7tJOcDr0nIArW+BpBAfGW2vxAiMBJnkn2cL6XfI8phGGSIG35zw2eIxkMCqfsTz+8RUHcsJ6H'
b'8sG8PP+67mRuaIGUj5pRk9nieUL/ossQTAto/dH69zIhpzkJuX/H94E8h+IGpcZNJCouv99MU135z3dwAuTcFmj/BtqTAKJ+uI2I'
b'gVUKeoazAkMdLTcAX7BZx/5Xf581WAzeRO8PB2eDmBDsBiAHfHdgj026hTK/7/Ktv+QrBz53/O6wSdsFj0H7sHDwEUQJpSna9be6'
b'9tojru99BDw4d3Ca2rwK7QfQSQJPmVigQfn21we4ebwnUCjcVgAIgcthkkzkULvsBO7c3cjnynjufX4Yo29H1QomN7n3+aA+71a8'
b'qYqbcQeDgnBnql4ziUhS8Smn8yFGBJToB4pOO5oBb1V9GxjbyAPllUrdIHA3OOuRU6BH+HgywLCwK6RHPuXfRxhA3sYN1k5oeta/'
b'8Wgphj8rIOPACDIGh0rEE/QU7JCrJC1q3hnwHWrCfTkt5ggM3vvhqjZRz6KJyskPnxX+7m15wBEImP5ZCyXG+Q6QW3/Q96MaptO1'
b'6PeDuF/FeK5CWY7TEXiaIVOqip5y5RRVURpXq+ngLv5u8GyOnCK4NE7+orgnEE0k5HfK34HS4849spp6Z7XvnKMfKBqYPVspC6b6'
b'QgSXeuBIiZFCfFlTfopBcBpe/YfAiwXmU5OsOrP1u8P7Ck+8zL0SAlIQjKJprE1ldONbXW2bqRHGo51GK8BNd+0Y6Zofcjl/ebv0'
b'zG9qnADXZ53W6zniAw50RNHm3R43fis8NnLwpcyW6/V7av+HfsBnF18OoE6p6MY3TtMH0Aup6J3EXi6E9nLHA9hpCgsNPa2eD7kc'
b'WBy1XMR6vDFHW83xNeTPH/otyDKqmBK4A1nYb6EKSpsHo0Dmh6fc7sx3UBNVE0T9fU784F2f9AYdjt18Ba2u2Gip9+wzvo53Ivx2'
b'CgLCIjXX+KP6TIpufuDwNn/Q1aRq4oudguP9tgpw6WJ17Y+U0dB4z6wwEsbuNbZTddsKw0hxyCR9WsISc2jxHc7tg9e7FNgYH+Xc'
b'j/2hHmHWOAw8coFWlaX2G6AVc3xUTc+cPI4ZroBSkA5QOxxLfrtr+0c5Z42BSwDp/pAB5y6BqUJjwvmQAd9H62jprLm3VjHVKAJO'
b'/+fPbK+KSNyIEp+y7veoxnpT4jDBKKto5rfH/vbVAHWmZLqL3lEl1z92EnVBO4A81H4RuJPkzUcCkCS+YDMf0g7lPeA1ad50IeMS'
b'pPsH9VhVBHutPGEXyf4WB4CboG++ga8MTdLw8LFgKXjhYPicH+cJSfTiaK/KsgK5tIrpvkZoeH0wikRk6Dr/z70VJx+yNsNFigH8'
b'Q2ZW06Wp4WlGvTEpTOJVLaPL8hPTUYCVy0HVPus3g1Bb1wiK/4C91dM+diCljBlIlypr0cGkAHGP753nXI4QQzlZw6Ijjf1WTizR'
b'Mj50XdozlgEz6Qw2EbvE1XF7dtIM5KiQQIlYorZpzrGcBe2gePD+P8Rjb9fbPXQnYDLTqBYpXV+SB0TFE4Kip5lj7f2N3FE+RsI5'
b'9lP+xr08LZSQj28hAjPmcHMAr0h8Zo68n2SLeUrexlqd+CDLm8obHuLym3ueaWKuVuGc1ogut7CXeM739j3yGsU8UtJnRuVBuPop'
b'n/hHXnPBMS0tsxWti6I9MqVAfXeHrmtui8AL2CUlC/7covqLNvSbca9n9+4vqNLNGAD3YNR1yec5hW4zx6aSNAzx+9IikFWz6dxW'
b'Mn1Cun59pgGZczAoFFmgdHilGDdlqp703J6xKTtsjvvQQvqPv07MyKMZ5XPwxXPSot511h8cZRdKU2dF3/P5oWOW4WgGReTASf7/'
b'/w+lsjfl')))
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
path('主广场',uvp([(789,-203),(772,-150),(751,-119),(720,-106),(672,-126),(670,-171),(665,-174)]),10,P,.13)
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
# faceted lakeside building with recessed roof light
p=[(501,358.5),(523,347.5),(543,352.5),(544,365),(522,371)]
def shrink(p,t):return [(525+(x-525)*t,358.5+(y-358.5)*t) for x,y in p]
solid('湖畔场馆大堂',shrink(p,.8),5,M)
rings=[(shrink(p,.93),5),(p,13),(shrink(p,.95),25),(shrink(p,.51),25),(shrink(p,.51),20)]
V=[(*xy(x,y),z) for pp,z in rings for x,y in pp];Fc=[];ids=[]
for j in range(4):
 for i in range(5):
  a=j*5+i;d=j*5+(i+1)%5
  Fc.extend([(a,a+5,d+5),(a,d+5,d)]);ids.extend(([0,1] if j<2 else [0,0]) if j!=3 else [2,2])
mesh('折面外壳与采光井',V,Fc,[W,A,D],ids)
# Recessed entrance and folded metal seams
V=[];Fc=[]
for j in range(2):
 for i in range(5):
  for k in range(1,18):
   a=len(V)
   for r,t in [(j,k/18),(j+1,k/18),(j+1,k/18+.005),(j,k/18+.005)]:
    pp,z=rings[r];x,y=[u+(v-u)*t for u,v in zip(pp[i],pp[(i+1)%5])]
    V.append((*xy(525+(x-525)*1.003,358.5+(y-358.5)*1.003),z))
   Fc.append((a,a+1,a+2,a+3))
mesh('折面分缝',V,Fc,[D],[0]*len(Fc))
solid('下沉天窗',shrink(p,.513),.25,M,20)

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
dorms8=[(881.5,-26.5,'天枢5'),(923.5,-32.5,'天枢4')]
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
# Low dining pavilion west of the first slab
B=Parts('天枢5 · 食堂与绿化屋面',865,-38)
B(.6,.5,.32,16*K-.6,24*K-.8,7.66,M)
for i8 in range(16):B(i8*1.84+.65,.34,.38,.082,.21,6.49,fin)
for i8 in range(25):B(.46,.48+i8*1.81,.32,.18,.082,6.62,fin)
for z8 in (.32,3.68,6.86):
 B(0,0,z8,16.4*K,24*K,.22,W)
B(0,0,7.08,16.4*K,24*K,2.02,W)
B(0,0,.33,6.36,6.2,6.55,W)
B(.28,.28,9.1,16*K-.2,24*K-.56,.18,F)
for i8 in range(3):
 for j8 in range(9):B(2.1+i8*2.45,5.25+j8*1.69,9.28,2.34,1.56,.19,pv)
for y8 in (1,22,40):B(8,y8,9.28,20,1.24,.086,P)
for x8 in (11,23):
 B(x8,26,9.28,3.4,6.21,1.08,A)
 for j8 in range(6):B(x8+.23,26.25+j8,10.36,2.94,.48,.07,slate)
B(16*K,12*K,.31,.62,11*K,6.58,W)
B.done()
B=Parts('天枢5 · 食堂临园入口',865,-14,pi)
B(-16.4*K,0,.32,16.4*K,.37,6.55,W);B(-.3,0,.32,.3,6.5,6.55,W);B.done()
label8=lettering6('八分饱食堂 · 立面字','八分饱食堂',864.966,-19.1,8.07,7.9,food8,cn=True)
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
for xx8,n8 in [(953,'天枢3'),(987,'天枢2')]:
 yy8=-125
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
terraces=[(560,2,'西院一'),(580,2,'西院二'),(659,1.5,'东院一'),(694,1.5,'东院二')]
# SUAT Loop 08. All distances along routes and between rails are in metres.
bh=2.35/K;half=3.5/K
line=[(482.5-bh,18),(708,18),(816,-44),(929+bh,-44)]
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
   B(j*g+.026,y+.03,13.055+lift,g-.052,width/4-.06,.084,roof8,rise/nb)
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
  along(-1.45,9.201,1.31,.012,teak)
  along(-1.41,12.46,1.23,.3,rail8)
  along(-.193,12.425,.073,.06,W)
  for j in range(1,nb,3):
   x=j*g
   if a[1]==b0[1]:
    exits=([u for u,_,_ in stops+terraces] if a[1]==18 else [887,929])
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
  cuts8=([u for u,v0,n in (terraces if not i8 else stops)] if not j8 else ([887,929] if i8 and j8==2 else []))
  tail8=a8
  for u8 in cuts8:
   fence8('主廊 · 竖杆护栏',tail8,(u8-bh,a8[1]));tail8=(u8+bh,a8[1])
  fence8('主廊 · 竖杆护栏',tail8,b8)
fence8('天枢4 · 尽端护栏',rails[0][-1],rails[1][-1])
fence8('西端护栏',rails[0][0],rails[1][0])
# Fill the two small outside mitres on the dogleg.
for j8 in (1,2):
 u8,v8=line[j8];dd8=atan2(-62,108)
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
for x,vv,n in terraces:spur(x,18-half,vv+.16,n,9.2,False)
for x,vv,n in dorms8:
 spur(x+5.5,-44+half,vv,n,9.2,False)
 B=Parts(n+' · 支廊桥墩',x+5.5,(vv-44+half)/2)
 B(-.59,-.59,.22,1.18,1.18,7.78,con);B(-2.17,-.69,8,4.34,1.38,.68,al8)
 B.done()


for aa,bb in zip(line,line[1:]):
 k=ceil(dist(aa,bb)/9)
 for j in range(k):
  x,vv=[v0+(v1-v0)*j/k for v0,v1 in zip(aa,bb)]
  if 718<x<735 or 801<x<811 or 831<x<846:continue
  x0,v0=x,vv
  if 592<x<612:x-=6;x0=x
  if 737<x<755:vv-=4
  if 799<x<802:x+=4
  if 824<x<826:x-=4;x0=x
  if (x,vv)!=(x0,v0):rod('桥墩悬臂',(x,vv,7.5),(x0,v0,7.5),1.38,.98,con)
  box('桥墩',uv(x-.38,vv-.38),.76,.76,8,con)
  box('柱帽',uv(x-.8,vv-.8),1.6,1.6,.48,W,8)
box('东端桥墩',uv(928.6,-44.4),.8,.8,8.48,con)
group('09B  滨水慢行桥')
# Plan anchors correspond to opposite landings on the vertical aerial
bridges7=[[(515,-76),(515.6,-65.5),(514.4,-55),(514.4,-45.5)],[(606.7,-75.4),(606.8,-69),(606,-61),(603.6,-54),(601,-47),(599,-39.4)],[(649,-78),(649,-71),(652,-64),(657,-57),(660,-43)]]
for ii,axes in enumerate(bridges7):
 width=4.55 if ii==0 else 3.4
 strip7('慢行桥 '+str(ii+1),axes,width,.415,warm)
 for side in [-1,1]:
  strip7('桥面边带',axes,.25,.47,steel,side*(width/2-.1))
  strip7('桥扶手',axes,.112,1.52,teak,side*(width/2-.1))
  for k in range(3):strip7('桥横杆',axes,.042,.73+k*.245,fin,side*(width/2-.1))
 B,end=batch('慢行桥 · 立柱与下部结构',uv(0,0))
 pts7=soften7(axes)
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

path('天枢落客区',uvp([(931,-78),(943,-87),(955,-88),(965,-80),(966,-70)]),5,P,.185,.098)
path('天枢环道',uvp([(931,-166),(955,-169),(1024,-166),(1043,-151),(1045,-128),(1042,-114)]),4,P,.17,.1)
path('公寓步行入口',uvp([(913,-57),(916,-40),(927,-37),(952,-37),(958,-22),(958,15)]),4,P,.15,.12)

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
for i,(xx,yy) in enumerate([(390,-60),(478,11),(657,10),(887,-38),(803,-177),(602,-127),(938,-76),(516,-174)]):
 B,end=batch('导向牌 '+str(i+1),uv(xx,yy))
 B(-.29,-.09,.2,.58,.18,2.1,purple);B(-.36,-.12,2.28,.72,.24,.09,W)
 for j in range(3):B(-.2,-.098,1.42+j*.26,.4,.018,.046,W)
 end()
group('10B  书院庭院与步道')
for line5 in [[(478,11),(478,27),(500,27),(508,34),(538,34),(543,29)],[(501,28),(501,60),(480,60),(472,56)],[(509,13),(509,60),(499,69)],[(657,10),(657,29),(680,29),(681,68),(681,81),(656,81)],[(677,30),(698,30),(718,29),(719,10)],[(682,66),(706,66),(716,57),(718,29)],[(858,-42),(878,-38),(902,-38),(907,-5),(909,29)],[(847,-54),(867,-52),(900,-57),(910,-70),(910,-113)]]:
 path('院间步道',uvp(line5),3.2,P,.108,.09)
for xx,vv,n in stops:
 box('书院门前铺装',uv(xx-6,vv-4),12,4,.24,P)
for xx,vv,n in terraces:
 box('平台入口铺装',uv(xx-1.3,vv-3),2.6,2.6,.025,P,9.2)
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
for a7 in [[(602,-110),(618,-113),(630,-112),(614,-117),(604,-115)],[(634,-110),(644,-86),(645,-103),(640,-111)],[(602,-94),(603,-88),(612,-84),(614,-85)]]:
 deck('广场绿岛',a7,.31,.24,F)
strip7('场馆亲水木平台',[(605,-73.6),(615,-75.7),(622,-78.4),(629,-78.4),(636,-72.4),(641,-71.5),(646,-73.5),(651,-79.4),(659,-79.6)],5.4,.334,sand,0,3)
strip7('临水压顶',[(605,-73.6),(615,-75.7),(622,-78.4),(629,-78.4),(636,-72.4),(641,-71.5),(646,-73.5),(651,-79.4),(659,-79.6)],.34,.39,W,2.61,3)
strip7('场馆入口园路',[(586,-146),(603,-132),(610,-123),(613,-116),(616,-110)],5.2,.322,P)
strip7('场馆湖边接线',[(617,-81),(625,-81),(638,-73),(645,-75),(653,-85),(660,-87),(672,-126)],4.1,.347,stone)
strip7('开阳观赛道',[(599,-92),(604,-99),(610,-112),(622,-116),(631,-117),(643,-112),(650,-106),(656,-90),(653,-80)],3.18,.326,P)
# Shallow emergent beds on bends, separated from the clear water channel
for bank7 in [[(521,-62),(533,-64.9),(564,-64.9),(575,-69),(566,-63),(553,-62),(532,-61)],[(522,-41.5),(546,-46),(565,-48),(563,-51),(550,-51),(538,-48),(527,-46)],[(677,-77),(695,-87),(711,-95.5),(736,-97),(726,-93),(710,-91),(685,-77)],[(766,-117),(774,-119),(788,-86),(783,-84),(776,-99)]]:
 deck('沿岸浅水',soften7(bank7,2,True),.15,.014,rill)
# Waterfront steps at the avenue facing Tianxuan
for k in range(5):
 box('临水大台阶',uv(785.3+k*.77,-94),.775,14,.19+k*.112,warm)
strip7('天璇前坪过街段',[(789,-87),(796,-87),(805,-90),(813,-93)],5,.287,P)
# roof deck and recessed lantern at the waterfront pavilion
B,end=batch('艺文场馆 · 屋顶露台',uv(620.5,-96))
B(-5,-5,20.24,10,10,.21,teak)
B(-2,-4,20.48,5.8,6,2.1,glass[1])
for i in range(8):B(-2+i*.75,-4,22.59,.048,6,.058,A)
for i in range(9):B(-2,-4+i*.72,22.6,5.8,.054,.05,fin)
end()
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
 border('天枢 · 台地栏边',ped7,z7,.16,h7,mat7)
for aa,bb in zip(ped7,ped7[1:]+ped7[:1]):
 B,end=batch('天枢 · 护栏立杆',uv(*aa))
 count=ceil(dist(aa,bb)*K/1.7)
 for j in range(count):B((bb[0]-aa[0])*j/count,(bb[1]-aa[1])*j/count,10.7,.039,.039,.8,fin)
 end()
# Secondary entrance patio
strip7('西馆连接段',[(494,-82),(488,-92),(484,-96),(479,-99)],3.42,.36,P)
strip7('运动场边路接线',[(571,-79),(578,-77.4),(580,-76.4)],3.3,.419,sand)
strip7('书院树阵联络',[(607,43),(616,41),(623,33),(630,32)],3.25,.305,P)
strip7('东侧林下联络',[(910,-80),(911,-95),(910,-113)],2.5,.331,P)
strip7('东庭联络',[(902,-39),(908,-45),(913,-57)],3.44,.346,P)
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
   ang=j*2.4;rr=R0*(.68 if j<8 else .37);xc,yc=rr*cos(ang),rr*sin(ang);zc=h*(.57+.022*j)
   if not tall and j<5:trunk((0,0,h*.31),(xc,yc,zc),.095,.042)
   ball((xc,yc,zc),(R0*.47,R0*.47,1.57),random.choice(palette))
   if not tall:
    for k8 in range(3):
     a8=ang+(k8-1)*1.56
     ball((xc+1.26*cos(a8),yc+1.26*sin(a8),zc+random.uniform(-.9,.97)),(.81,.86,.96),random.choice(palette))
  ball((0,0,h*.93),(R0*.68,R0*.65,h*.173),palette[1])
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

s['说明']='V0.8 · 深圳理工大学光明主校区。基于实景及航拍的外观重建，无室内。地形、位置、楼层、开间、廊桥接口和设备均为估算。'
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
 ('33 风雨长廊',(847,-43.21,10.83),(884,-43.44,11.12),25),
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
s.camera=hero
s.render.resolution_x=1920;s.render.resolution_y=1080
s['天枢']='由西向东沿主廊分别接天枢5、天枢4。新廊面标高 9.2 m，与旧廊齐平。末端按用户反馈与官方航拍推估。'
s['影像依据']='https://www.suat-sz.edu.cn/info/1297/2143.htm'
s['校名字形']='https://suat-sz.edu.cn/en/images/logo.png'
s['视角']='31–41 为新增透视机位。原机位 23 对应位置现为学研楼。'
east7.name='23 天枢学研楼 · 西面'



s.cycles.samples=24
s.render.filepath='//SUAT_v08_render.png'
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
for xx,vv,nm in terraces:box(nm+' · 平接板',uv(xx-bh,vv-.16),2*bh,.32,.10,P,9.1)


if font6:b.data.fonts.remove(font6)
s['泳池']='池长 75 m，最大宽度暂按 12.5 m，收边和配套设施按航拍估算。'
s['体育区参考']='https://4644469.s21i.faiusr.com/2/ABUIABACGAAgwJynwwYolpOd7AIwsAk4vww.jpg'
s['场地']='道路边界、标线、广场、景观及建筑细部为示意，未做测绘。'
s['参考图集']='https://www.pinsupinsheji.com/h-nd-2751.html'
s['定位方法']='开阳参考球场边角、泳池长边和桥头定位，其他区以图集目测。无测绘定位。'
sun.rotation_euler=Vector((-.91,-.25,1.02)).to_track_quat('Z','Y').to_euler()
sun.data.angle=.047
s.render.image_settings.file_format='PNG'
s['模型版本']='SUAT v0.8'
b.context.view_layer.update()

# SUAT 08 | seconds, eye and aim Bezier control points (campus u, v, metres), lens
shots=[
[6,[[823,-174,139],[830,-148,120],[855,-123,95],[883,-110,80]],[[933,-49,16],[919,-38,14],[904,-26,16]],28],
[5,[[775,-213,6],[778,-209,5],[781,-206,4.8]],[[791,-180,8],[792,-179,7],[793,-180,6.7]],31],
[5,[[767,-145,43],[757,-119,36],[760,-91,25]],[[832,-98,21],[833,-98,23],[834,-98,24]],37],
[5,[[891,-135,70],[896,-151,59],[922,-164,43]],[[966,-107,24],[968,-109,24],[978,-105,27]],31],
[6,[[812,-35,26],[815,-32,20],[823,-23,17],[830,-15,17]],[[886,-10,21],[885,-8,23],[884,-5,24]],29],
[6,[[838,-43.2,10.88],[844,-43.2,10.84],[852,-43.2,10.85]],[[869,-42.3,11.45],[878,-42.8,11.33],[883,-43.2,11.2]],25],
[7,[[862,-66,32],[885,-69,29],[910,-62,25],[918,-55,20]],[[888,-37,12],[900,-35,12],[928,-37,12],[929,-34,11]],35],
[5,[[928.99,-43.55,10.86],[929,-41,10.86],[929,-36.35,10.86]],[[929,-32.48,11.7],[929,-32.48,11.17],[929,-32.49,10.91]],23],
[5,[[657,55.1,6.85],[658,54.2,7.36],[659.25,53.4,8.19]],[[659,41,11],[660,41,11.5],[661,41,12]],20],
[6,[[698,5,54],[659,-9,45],[618,-10,32]],[[659,45,13],[649,41,13],[654,35,12]],30],
[7,[[514,-57,28],[560,-56,16],[613,-59,12]],[[588,-56,10],[651,-57,10],[692,-65,12]],29],
[5,[[479,-160,131],[509,-173,102],[541,-156,69]],[[546,-106,3],[542,-99,4],[550,-86,4]],31],
[8,[[600,-149,116],[642,-241,246],[696,-525,624],[705,-704,788]],[[625,-49,10],[658,-58,8],[698,-47,4],[724,-49,4]],26]]
def traj8(i,t):
 sec,p,q,l=shots[i]
 t=.56*t+.44*t*t*(3-2*t) if i<len(shots)-1 else t*1.9-t*t*.9
 def bez8(path):
  while len(path)>1:path=[[a*(1-t)+b*t for a,b in zip(u,v)] for u,v in zip(path,path[1:])]
  return path[0]
 return bez8(p),bez8(q),l



# Re-editable animated camera. Every frame sampled on the preview trajectory.
cam8=perspective8('42 V08 · 漫游动画',*traj8(0,0))
s.render.fps=30;s.render.fps_base=1;s.frame_start=1
frame8=1
for i8,(duration8,*_) in enumerate(shots):
 s.timeline_markers.new(['天枢','南门','天璇','学研','硕博公寓','风雨长廊','两处接驳','天枢4','书院','玉衡与天权','中央湖','开阳','全景'][i8],frame=frame8)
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



