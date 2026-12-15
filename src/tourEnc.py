import re,struct
P=ptr
from pathlib import Path
libdir=str(Path(b.app.binary_path).parent / 'blender.shared')
av=c.CDLL(libdir+r'\avcodec-61.dll');au=c.CDLL(libdir+r'\avutil-59.dll');sw=c.CDLL(libdir+r'\swscale-8.dll')
def call(lib,n,r,types,*a):return api(lib,n,r,*types)(*a)
def checked(n):
 if n<0:raise RuntimeError('avcode %d'%n)
 return n
class frame(c.Structure):
 _fields_=[('data',P*8),('strides',I*8),('ex',P),('w',I),('h',I),('nb',I),('fmt',I),('key',I),('type',I),('sar',I*2),('pts',c.c_int64)]
class packet(c.Structure):
 _fields_=[('buf',P),('pts',c.c_int64),('dts',c.c_int64),('data',P),('size',I),('idx',I),('flags',I)]
be=lambda *ns:struct.pack('>'+'I'*len(ns),*ns)
b2=lambda *ns:struct.pack('>'+'H'*len(ns),*ns)
def box(tag,data):return be(8+len(data))+tag.encode()+data
def mpfull(tag,data,v=0):return box(tag,be(v)+data)
class Movie:
 def __init__(self,path,w,h,fps):
  self.w=w;self.h=h;self.fps=fps;self.path=path;self.f=open(path,'wb');self.sizes=[];self.sync=[];self.index=0
  self.f.write(box('ftyp',b'isom'+be(512)+b'isomiso2avc1mp41'))
  self.begin=self.f.tell();self.f.write(bytes(65536));self.pos=self.f.tell();self.f.write(be(0)+b'mdat')
  co=call(av,'avcodec_find_encoder_by_name',P,[S],b'libx264')
  self.ctx=ctx=call(av,'avcodec_alloc_context3',P,[P],co)
  for key,val in [('video_size',f'{w}x{h}'),('pixel_format','yuv420p'),('time_base',f'1/{fps}'),('g','150'),('bf','0'),('threads','6'),('preset','veryfast'),('crf','17.5'),('x264-params',f'vbv-maxrate=40500:vbv-bufsize=54000:repeat-headers=1:annexb=1:bframes=0:fps={fps}/1:rc-lookahead=12:colorprim=bt709:transfer=bt709:colormatrix=bt709')]:
   n=call(au,'av_opt_set',I,[P,S,S,I],ctx,key.encode(),str(val).encode(),1)
   if n<0:print('option',key,n,flush=True)
   checked(n)
  checked(call(av,'avcodec_open2',I,[P,P,P],ctx,co,None))
  self.fr=fr=call(au,'av_frame_alloc',c.POINTER(frame),[])
  fr.contents.w=w;fr.contents.h=h;fr.contents.fmt=0
  checked(call(au,'av_frame_get_buffer',I,[P,I],fr,32))
  self.pk=call(av,'av_packet_alloc',c.POINTER(packet),[])
  self.sw=call(sw,'sws_getContext',P,[I,I,I,I,I,I,I,P,P,P],w,h,26,w,h,0,2,None,None,None)
  cf=call(sw,'sws_getCoefficients',P,[I],1)
  checked(call(sw,'sws_setColorspaceDetails',I,[P,P,I,P,I,I,I,I],self.sw,cf,1,cf,0,0,65536,65536))
 def add(self,im):
  f=self.fr
  checked(call(au,'av_frame_make_writable',I,[P],f))
  f.contents.type=1 if self.index in cuts else 0;f.contents.pts=self.index;self.index+=1
  checked(call(sw,'sws_scale',I,[P,P,P,I,I,P,P],self.sw,(P*4)(im.ctypes.data,0,0,0),(I*4)(self.w*4,0,0,0),0,self.h,f.contents.data,f.contents.strides))
  self.send(f)
 def send(self,f):
  checked(call(av,'avcodec_send_frame',I,[P,P],self.ctx,f))
  while True:
   err=call(av,'avcodec_receive_packet',I,[P,P],self.ctx,self.pk)
   if err in [-11,-541478725]:break
   checked(err)
   p=self.pk.contents;raw=c.string_at(p.data,p.size);call(av,'av_packet_unref',None,[P],self.pk)
   nals=re.split(b'\x00\x00\x00?\x01',raw)
   assert len(nals)>1
   start=self.f.tell()
   for nal in nals:
    if not nal:continue
    tp=nal[0]&31
    if tp==7:self.sps=nal;continue
    if tp==8:self.pps=nal;continue
    if tp==5:self.sync.append(len(self.sizes)+1)
    self.f.write(be(len(nal)));self.f.write(nal)
   self.sizes.append(self.f.tell()-start)
 def close(self):
  self.send(None);n=len(self.sizes);assert n==self.index
  end=self.f.tell();self.f.seek(self.pos);self.f.write(be(end-self.pos));self.f.seek(end)
  w,h=self.w,self.h;ts=30000;dur=int(n*ts/self.fps)
  mat=be(65536,0,0,0,65536,0,0,0,1073741824)
  mv=mpfull('mvhd',be(0,0,ts,dur,65536)+b2(256,0)+bytes(8)+mat+bytes(24)+be(2))
  tk=mpfull('tkhd',be(0,0,1,0,dur)+bytes(16)+mat+be(w<<16,h<<16),7)
  md=mpfull('mdhd',be(0,0,ts,dur)+b2(0x55c4,0))+mpfull('hdlr',be(0)+b'vide'+bytes(12)+b'Video\0')
  avcc=box('avcC',b'\x01'+self.sps[1:4]+b'\xff\xe1'+b2(len(self.sps))+self.sps+b'\x01'+b2(len(self.pps))+self.pps)
  avc=box('avc1',bytes(6)+b2(1)+bytes(16)+b2(w,h)+be(72<<16,72<<16,0)+b2(1)+bytes(32)+b2(24,65535)+avcc+box('colr',b'nclx'+b2(1,1,1)+bytes(1)))
  st=mpfull('stsd',be(1)+avc)+mpfull('stts',be(1,n,ts//self.fps))+mpfull('stss',be(len(self.sync),*self.sync))+mpfull('stsc',be(1,1,n,1))+mpfull('stsz',be(0,n,*self.sizes))+mpfull('stco',be(1,self.pos+8))
  head=mpfull('vmhd',bytes(8),1)+box('dinf',mpfull('dref',be(1)+mpfull('url ',b'',1)))
  self.f.seek(self.begin);self.f.write(box('moov',mv+box('trak',tk+box('mdia',md+box('minf',head+box('stbl',st))))))
  self.f.write(box('free',bytes(self.pos-self.f.tell()-8)))
  self.f.close();print('encoded',n,len(self.sync),end,flush=True)
