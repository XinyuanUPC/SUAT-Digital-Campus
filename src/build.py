import bpy as b
from pathlib import Path
source=Path('SUAT_v08_source.py').read_text(encoding='utf8')
exec(compile(source,'SUAT_v08_source.py','exec'))
t=b.data.texts.new('SUAT_source.py');t.write(source)
b.ops.wm.save_as_mainfile(filepath=str(Path('SUAT_v08.blend').resolve()),compress=True)
print('SAVED',len(s.objects),flush=True)
