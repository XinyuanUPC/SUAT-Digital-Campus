import ctypes as c,os,sys,struct,time
from tour import frames, fps, shot_starts
folder=os.environ['BLENDER_SHARED']
dll=os.add_dll_directory(folder)
P=c.c_void_p;I=c.c_int;S=c.c_char_p
def api(lib,n,r,*a):
 f=getattr(lib,n);f.argtypes=a;f.restype=r;return f
def lib(n):return c.CDLL(folder+'\\'+n+'.dll')
fmt=lib('avformat-61');av=lib('avcodec-61');au=lib('avutil-59');sw=lib('swscale-8')
class Context(c.Structure):
 _fields_=[('arr',P*5),('flags',I),('nb',I),('streams',c.POINTER(P))]
class Stream(c.Structure):
 _fields_=[('klass',P),('idx',I),('id',I),('par',P),('priv',P),('num',I),('den',I),('start',c.c_int64),('dur',c.c_int64),('count',c.c_int64)]
class Fr(c.Structure):
 _fields_=[('data',P*8),('stride',I*8),('ext',P),('w',I),('h',I),('nb',I),('fmt',I)]
ctx=P()
assert api(fmt,'avformat_open_input',I,P,S,P,P)(c.byref(ctx),sys.argv[1].encode(),None,None)==0
assert api(fmt,'avformat_find_stream_info',I,P,P)(ctx,None)>=0
api(fmt,'av_dump_format',None,P,I,S,I)(ctx,0,b'SUAT',0)
codec=P();assert api(fmt,'av_find_best_stream',I,P,I,I,I,P,I)(ctx,0,-1,-1,c.byref(codec),0)==0
info=c.cast(ctx,c.POINTER(Context)).contents
assert info.nb==1
st=c.cast(info.streams[0],c.POINTER(Stream)).contents
print('input',st.idx,st.count,st.dur,st.num,st.den,flush=True)
cc=api(av,'avcodec_alloc_context3',P,P)(codec)
assert api(av,'avcodec_parameters_to_context',I,P,P)(cc,st.par)==0
api(au,'av_opt_set',I,P,S,S,I)(cc,b'threads',b'4',0)
assert api(av,'avcodec_open2',I,P,P,P)(cc,codec,None)==0
pkt=api(av,'av_packet_alloc',P)()
fr=api(au,'av_frame_alloc',c.POINTER(Fr))()
read=api(fmt,'av_read_frame',I,P,P);send=api(av,'avcodec_send_packet',I,P,P);get=api(av,'avcodec_receive_frame',I,P,P)
unref=api(av,'av_packet_unref',None,P);scale=api(sw,'sws_scale',I,P,P,P,I,I,P,P)
n=0;wanted=set(map(int,sys.argv[2:]));import statistics
pw,ph=416,234
grid=c.create_string_buffer(pw*ph*4*len(wanted));indices={index:j for j,index in enumerate(sorted(wanted))}
low=255;high=0;values=[];previous=None;cuts=[];peak=[]

while True:
 result=read(ctx,pkt)
 assert send(cc,pkt if result>=0 else None)>=0
 unref(pkt)
 while True:
  err=get(cc,fr)
  if err in (-11,-541478725):break
  assert err==0,err
  f=fr.contents;assert f.w==1920 and f.h==1080
  line=c.string_at(f.data[0],f.stride[0]*f.h)[::7919]
  if previous is not None:
   change=sum(abs(i-j) for i,j in zip(line,previous))/len(line)
   peak.append((round(change,2),n))
  previous=line
  lum=sum(line)/len(line);values.append(lum)
  if n in wanted:
   w,h=pw,ph
   sc=api(sw,'sws_getContext',P,I,I,I,I,I,I,I,P,P,P)(f.w,f.h,f.fmt,w,h,28,32,None,None,None)
   buf=c.create_string_buffer(w*h*4);scale(sc,f.data,f.stride,0,f.h,(P*4)(c.addressof(buf),0,0,0),(I*4)(4*w,0,0,0))
   ix=indices[n];cols=3
   for row in range(h):
    c.memmove(c.addressof(grid)+4*((ix//cols*ph+row)*pw*cols+pw*(ix%cols)),c.addressof(buf)+row*w*4,w*4)
  n+=1
 if result<0:break
print('decoded',n,'mean frame change',statistics.mean(d for d,i in peak),'transition peaks',[max(d for d,i in peak if a-5<=i<=a+2) for a in shot_starts[1:]],flush=True)
assert n==st.count and abs(st.dur*st.num/st.den-n/fps)<.0001
print('sampled_luma_range',min(values),max(values),'strongest cuts',sorted(peak,reverse=True)[:15])
assert n==frames
w,h=pw*3,ph*len(wanted)//3
with open('tourQA.bmp','wb') as o:
 o.write(struct.pack('<2sIHHIIiiHHIIiiII',b'BM',54+w*h*4,0,0,54,40,w,-h,1,32,0,w*h*4,2835,2835,0,0))
 o.write(grid.raw)
