import os,sys,ctypes as c,numpy as np,math,time
from ctypes import c_void_p as ptr,c_int as I,c_uint as U,c_float as F,c_char_p as S,byref as ref
w=c.windll; usr=w.user32; gd=w.gdi32; ogl=w.opengl32
def api(lib,n,r,*a):
 f=getattr(lib,n);f.argtypes=a;f.restype=r;return f
h=api(usr,'CreateWindowExW',ptr,U,c.c_wchar_p,c.c_wchar_p,U,I,I,I,I,ptr,ptr,ptr,ptr)(0,'STATIC','V07 render',0,0,0,4,4,None,None,None,None)
dc=api(usr,'GetDC',ptr,ptr)(h)
fmt=(c.c_ubyte*40)();fmt[0]=40;fmt[2]=1;fmt[4]=37;fmt[9]=32;fmt[23]=24
idx=api(gd,'ChoosePixelFormat',I,ptr,ptr)(dc,fmt)
assert api(gd,'SetPixelFormat',I,ptr,I,ptr)(dc,idx,fmt)
rc=api(ogl,'wglCreateContext',ptr,ptr)(dc)
assert api(ogl,'wglMakeCurrent',I,ptr,ptr)(dc,rc)
print(api(ogl,'glGetString',S,U)(7937),ogl.glGetString(7938),flush=True)
addr=api(ogl,'wglGetProcAddress',ptr,S)
def gl(n,r,*a):
 name='gl'+n
 if hasattr(ogl,name):return api(ogl,name,r,*a)
 fun=addr(name.encode());assert fun,name
 return c.WINFUNCTYPE(r,*a)(fun)

