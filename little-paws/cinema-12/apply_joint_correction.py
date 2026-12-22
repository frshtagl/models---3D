"""Apply the tested local corrective smooth to Cinema 10/11 reusable character. Blender 3.6.23."""
import bpy,sys,numpy as np,json
from pathlib import Path
s=bpy.context.scene
out=sys.argv[sys.argv.index('--')+1]
o=bpy.data.objects['Puppy_Body_Skin'];rig=bpy.data.objects['Little Paws | canine rig']
mesh=o.data
xyz=np.array([v.co[:] for v in mesh.vertices],dtype=np.float64)
N=len(xyz);x,y,z=xyz.T
edges=np.array([e.vertices[:] for e in mesh.edges]);a,b=edges.T
el=np.linalg.norm(xyz[a]-xyz[b],axis=1)
mesh.calc_loop_triangles();tri=np.array([t.vertices[:] for t in mesh.loop_triangles]);i,j,k=tri.T
def areas(C):return np.linalg.norm(np.cross(C[j]-C[i],C[k]-C[i]),axis=1)*.5
area=areas(xyz);assert min(area)>1e-10
def taper(v):
 v=np.clip(v,0,1)
 return v*v*(3-2*v)
# Smoothly localize to limbs, not central spine, muzzle join, or lower limb.
joint=np.maximum(np.exp(-((x-1.0)/.54)**2),np.exp(-((x+1.16)/.60)**2))
mask=taper((z-.58)/.42)*taper((1.74-x)/.30)*taper((x+1.85)/.25)*taper((2.75-z)/.38)*taper((np.abs(y)-.08)/.30)*joint
mask[mask<.001]=0
assert np.count_nonzero(mask)>500
locked=mask==0
group=o.vertex_groups.new(name='Cinema 12 • upper joint correction mask')
for v,w in enumerate(mask):
 if w>0:group.add([v],float(w),'REPLACE')
mod=o.modifiers.new('Cinema 12 • local joint corrective smooth','CORRECTIVE_SMOOTH')
mod.vertex_group=group.name;mod.rest_source='ORCO';mod.smooth_type='LENGTH_WEIGHTED';mod.use_pin_boundary=False;mod.use_only_smooth=False
bpy.context.view_layer.objects.active=o
while list(o.modifiers).index(mod)>1:bpy.ops.object.modifier_move_up(modifier=mod.name)
assert o.modifiers[0].type=='ARMATURE' and o.modifiers[1]==mod

mod.factor=.8;mod.iterations=24
o['Cinema 12 correction']='Masked corrective smooth after armature, before groom; original cage/deform and groom weights preserved.'
bpy.context.view_layer.update()
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(Path(out).resolve()),compress=True)
