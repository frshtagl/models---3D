"""Transfer only verified original body masks from reusable C22 asset into the animated master.
Usage: blender -b asset.blend --python transfer_master_masks.py -- export weights.json
       blender -b master.blend --python transfer_master_masks.py -- import weights.json output.blend
No external assets or changes to animations, object transforms, scenes, lights, cameras."""
import bpy,sys,json,hashlib,struct
from pathlib import Path
o=bpy.data.objects['Puppy_Body_Skin']
names=['Cinema 21 • ventral junction correction mask','Continuous golden guard coat • length']
m=o.modifiers['Cinema 12 • local joint corrective smooth']
sha=hashlib.sha256(b''.join(struct.pack('<3f',*v.co) for v in o.data.vertices)).hexdigest()
args=sys.argv[sys.argv.index('--')+1:]
if args[0]=='export':
 data={'vertices':len(o.data.vertices),'mesh_coordinate_sha256':sha,'groups':{},'modifier':{'vertex_group':m.vertex_group,'factor':m.factor,'iterations':m.iterations}}
 for n in names:
  g=o.vertex_groups[n];data['groups'][n]=[[v.index,w.weight] for v in o.data.vertices for w in v.groups if w.group==g.index]
 Path(args[1]).write_text(json.dumps(data,separators=(',',':')))
elif args[0]=='import':
 data=json.loads(Path(args[1]).read_text())
 assert len(o.data.vertices)==data['vertices'] and data['mesh_coordinate_sha256']==sha
 assert names==list(data['groups'])
 for n,ww in data['groups'].items():
  g=o.vertex_groups.get(n) or o.vertex_groups.new(name=n);g.remove(list(range(len(o.data.vertices))))
  for i,w in ww:g.add([i],w,'REPLACE')
 for k,v in data['modifier'].items():setattr(m,k,v)
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(Path(args[2]).resolve()),compress=True)
else:raise RuntimeError(args)
