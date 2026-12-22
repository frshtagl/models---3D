"""Re-conform the original 7-wide lip ribbon to the updated muzzle; preserve morph followers."""
import bpy,sys,math
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
s=bpy.data.scenes['Cinema 08 | Cinematic Look Development'];bpy.context.window.scene=s
jaw=bpy.data.objects['Soft cream lip pads and lower muzzle'];keys=['Gentle smile','Relaxed muzzle','Cheek fullness']
def ss(t):
 t=max(0,min(1,t));return t*t*(3-2*t)
for state in ['Basis']+keys:
 for k in keys:jaw.data.shape_keys.key_blocks[k].value=1. if state==k else 0.
 bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
 tree=BVHTree.FromObject(jaw,dg);M=jaw.evaluated_get(dg).matrix_world;I=M.inverted()
 for side in ['.L','.R']:
  o=bpy.data.objects['Cinema 09 • surface lip seam '+side];P=o.matrix_world;Pi=P.inverted();k=o.data.shape_keys.key_blocks[state];N=len(k.data)//7
  base=[I@(P@k.data[i*7+3].co) for i in range(N)]
  # Gentle 5-tap smoothing, preserve endpoints.
  raw=[base[0]]+[sum((base[max(0,min(N-1,i+j))]*w for j,w in zip([-2,-1,0,1,2],[1/16,4/16,6/16,4/16,1/16])),Vector()) for i in range(1,N-1)]+[base[-1]]
  centers=[];norm=[]
  for pt in raw:
   p,n,*_=tree.find_nearest(pt);centers.append(p);norm.append(n)
  for i,(p,n) in enumerate(zip(centers,norm)):
   t=i/(N-1);a=(centers[min(N-1,i+1)]-centers[max(0,i-1)]).normalized();w=n.cross(a).normalized()
   half=.0036*(.62+.38*math.sin(math.pi*t)**.62)*(.12+.88*ss((1-t)/.16))
   for j in range(7):
    h,no,*_=tree.find_nearest(p+w*((j-3)/3)*half)
    k.data[i*7+j].co=Pi@(M@(h+no*.00085))
  o.modifiers['Conform to evaluated muzzle'].offset=.00085
for k in keys:jaw.data.shape_keys.key_blocks[k].value=0.
bpy.context.view_layer.update()
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(Path(sys.argv[-1]).resolve()),compress=True)
