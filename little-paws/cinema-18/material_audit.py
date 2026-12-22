import bpy,json,sys,hashlib
from pathlib import Path
def value(x):
 if isinstance(x,(str,float,int,bool)) or x is None:return x
 try:return [value(i) for i in x]
 except:return str(x)
def material(m):
 rec={'diffuse':list(m.diffuse_color),'nodes':{},'links':[],'properties':dict(m.items())}
 if not m.use_nodes:return rec
 for n in m.node_tree.nodes:
  x={'type':n.bl_idname,'inputs':{i.name:value(i.default_value) for i in n.inputs if hasattr(i,'default_value')},'attrs':{}}
  for k in ['operation','blend_type','feature','distance','voronoi_dimensions','noise_dimensions','attribute_name','layer_name','interpolation_type','parametrization']:
   if hasattr(n,k):x['attrs'][k]=value(getattr(n,k))
  if n.type=='VALTORGB':x['ramp']=[n.color_ramp.interpolation,[(e.position,list(e.color)) for e in n.color_ramp.elements]]
  rec['nodes'][n.name]=x
 rec['links']=sorted((l.from_node.name,l.from_socket.name,l.to_node.name,l.to_socket.name) for l in m.node_tree.links)
 return rec
out={m.name:material(m) for m in bpy.data.materials}
nose=bpy.data.objects['Dark sculpted canine nose leather']
out['_nose_material_indices']=[p.material_index for p in nose.data.polygons]
Path('qa/materials_'+sys.argv[-1]+'.json').write_text(json.dumps(out,indent=2,sort_keys=True,default=str))
