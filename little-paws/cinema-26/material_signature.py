import bpy,json,sys
from pathlib import Path
# Compare all user-visible shader nodes, links, and ramp values of the two changed pad materials.
names=['Little Paws | Warm mottled paw leather','Little Paws | Warm fine digital cushions']
def val(v):
 try:return list(v)
 except TypeError:
  return v if isinstance(v,(str,int,float,bool)) else repr(v)
out={}
for n in names:
 m=bpy.data.materials[n];nodes=m.node_tree.nodes
 data={}
 for node in nodes:
  d={'type':node.type,'inputs':{i.identifier:val(i.default_value) for i in node.inputs if hasattr(i,'default_value')}}
  if node.type=='VALTORGB':d['ramp']=[(e.position,list(e.color)) for e in node.color_ramp.elements]
  data[node.name]=d
 out[n]={'nodes':data,'links':sorted((l.from_node.name,l.from_socket.identifier,l.to_node.name,l.to_socket.identifier) for l in m.node_tree.links)}
Path('qa/pad_material_'+sys.argv[-1]+'.json').write_text(json.dumps(out,sort_keys=True,indent=2))
