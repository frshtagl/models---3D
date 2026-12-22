import bpy,numpy as np,json,sys,hashlib
from pathlib import Path
tag=sys.argv[-1];s=bpy.data.scenes['Cinema 08 | Cinematic Look Development'];bpy.context.window.scene=s
r=bpy.data.objects['Little Paws | canine rig'];o=bpy.data.objects['Puppy_Body_Skin'];m=o.modifiers['Cinema 12 • local joint corrective smooth']
N=len(o.data.vertices);xyz=np.asarray([v.co[:] for v in o.data.vertices],dtype=np.float64)
groups={g.name:np.asarray([next((w.weight for w in v.groups if w.group==g.index),0.) for v in o.data.vertices],dtype=np.float32) for g in o.vertex_groups}
data={'groups':{g:{'sha256':hashlib.sha256(v.tobytes()).hexdigest(),'nonzero':int(np.count_nonzero(v))} for g,v in groups.items()},'modifier':{'name':m.name,'group':m.vertex_group,'factor':m.factor,'iterations':m.iterations,'index':list(o.modifiers).index(m)},'vertices':N}
Path('qa/body_groups_'+tag+'.json').write_text(json.dumps(data,indent=2))
# Capture evaluated cage in all seven pose assets, independently reopened.
for mod in o.modifiers:
 if mod.type in ('PARTICLE_SYSTEM','SUBSURF'):mod.show_viewport=False
out={'rest':xyz}
for a in [a for a in bpy.data.actions if a.name.startswith('LP Pose | ')]:
 r.animation_data_create().action=a;s.frame_set(1);bpy.context.view_layer.update()
 ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get());v=np.empty(N*3,np.float32);ev.data.vertices.foreach_get('co',v);out[a.name]=v.reshape(N,3)
np.savez_compressed('qa/body_coords_'+tag+'.npz',**out,**{'mask':groups[m.vertex_group]})
