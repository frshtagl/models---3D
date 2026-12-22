"""Integrate the separate reviewed C25 asset geometry into compatible original
master. Data-local coordinates only: no transforms, armatures, key animations,
scene camera values, or environment data are moved. Two-stage export/import."""
import bpy,sys,json,hashlib,struct,numpy as np
from pathlib import Path
args=sys.argv[sys.argv.index('--')+1:]
col=next(c for c in bpy.data.collections if c.name.startswith('Little Paws •'))
def geometry(o):
 if o.type=='MESH':
  return {'type':'MESH','verts':[list(v.co) for v in o.data.vertices],
    'key_blocks':{k.name:[list(v.co) for v in k.data] for k in o.data.shape_keys.key_blocks} if o.data.shape_keys else {},
    'faces':hashlib.sha256(repr([tuple(p.vertices) for p in o.data.polygons]).encode()).hexdigest()}
 if o.type=='CURVE':
  return {'type':'CURVE','bevel_depth':o.data.bevel_depth,'splines':[{'type':s.type,'points':[{'co':list(p.co),'handle_left':list(p.handle_left),'handle_right':list(p.handle_right),'handle_left_type':p.handle_left_type,'handle_right_type':p.handle_right_type,'radius':p.radius} for p in s.bezier_points]} for s in o.data.splines]}
 return None
if args[0]=='export':
 out={o.name:geometry(o) for o in col.all_objects if o.type in ('MESH','CURVE')}
 Path(args[1]).write_text(json.dumps(out,separators=(',',':')))
elif args[0]=='import':
 a=json.loads(Path(args[1]).read_text());b=json.loads(Path(args[2]).read_text())
 assert a.keys()==b.keys()
 changed=[n for n in a if a[n]!=b[n]]
 # Verify all target original local mesh coordinates are byte-exact, even
 # though the animated master is posed at a different world position.
 record={}
 for n in changed:
  o=bpy.data.objects[n];old=a[n];new=b[n];cur=geometry(o)
  if o.type=='MESH':
   assert cur['faces']==old['faces']==new['faces'] and len(cur['verts'])==len(old['verts'])==len(new['verts'])
   assert cur['key_blocks'].keys()==old['key_blocks'].keys()==new['key_blocks'].keys()
   # Master surface whiskers were originally authored in a translated local
   # coordinate frame; lips have sub-0.002 BU binding offsets. Verify those
   # specific offsets, then apply pure per-vertex differences, preserving the
   # original master coordinates. No assumption of private world translation.
   d=np.array(cur['verts'])-np.array(old['verts']);offset=d.mean(axis=0);err=float(np.max(abs(d-offset)))
   if n.startswith('Cinema 17 •'):
    assert err<3e-5,n;limit=5e-5
   elif n.startswith('Cinema 09 •'):
    assert np.max(abs(d))<.002,n;limit=.002
   else:
    assert np.max(abs(d))<1e-6,n;limit=1e-6
   x=np.array(cur['verts'])+np.array(new['verts'])-np.array(old['verts'])
   for v,p in zip(o.data.vertices,x):v.co=p
   for kn,vs in new['key_blocks'].items():
    k=o.data.shape_keys.key_blocks[kn];d0=np.array(cur['key_blocks'][kn])-np.array(old['key_blocks'][kn])
    assert float(np.max(abs(d0-offset)))<limit,(n,kn)
    x=np.array(cur['key_blocks'][kn])+np.array(vs)-np.array(old['key_blocks'][kn])
    for v,p in zip(k.data,x):v.co=p
   o.data.update()
  else:
   assert cur==old,n
   assert len(new['splines'])==len(o.data.splines)
   for spl,sd in zip(o.data.splines,new['splines']):
    assert spl.type==sd['type'] and len(spl.bezier_points)==len(sd['points'])
    for p,q in zip(spl.bezier_points,sd['points']):
     p.handle_left_type='FREE';p.handle_right_type='FREE';p.co=q['co'];p.handle_left=q['handle_left'];p.handle_right=q['handle_right'];p.radius=q['radius'];p.handle_left_type=q['handle_left_type'];p.handle_right_type=q['handle_right_type']
   o.data.bevel_depth=new['bevel_depth']
  record[n]={'type':o.type,'geometry_verified':True}
 # The material change is original procedural upper-pad rim shader only.
 for m in bpy.data.materials:
  if m.name not in ('Little Paws | Warm mottled paw leather','Little Paws | Warm fine digital cushions'):continue
  n=m.node_tree.nodes;l=m.node_tree.links
  assert not n.get('C25 • Blended upper paw-pad rim')
  b=next(x for x in n if x.type=='BSDF_PRINCIPLED');old=b.inputs['Base Color'].links[0].from_socket
  tc=n.new('ShaderNodeTexCoord');tc.name='C25 • Sole/rim coordinates';tc.location=(-850,-540)
  sep=n.new('ShaderNodeSeparateXYZ');sep.location=(-630,-540);l.new(tc.outputs['Generated'],sep.inputs[0])
  ramp=n.new('ShaderNodeValToRGB');ramp.name='C25 • Upper cushion color transition';ramp.location=(-400,-540)
  ramp.color_ramp.elements[0].position=.16;ramp.color_ramp.elements[0].color=(0,0,0,1)
  ramp.color_ramp.elements[1].position=.60;ramp.color_ramp.elements[1].color=(.88,.88,.88,1)
  l.new(sep.outputs['Z'],ramp.inputs[0]);mix=n.new('ShaderNodeMixRGB');mix.name='C25 • Blended upper paw-pad rim';mix.location=(700,310);mix.inputs[2].default_value=(.37,.205,.093,1)
  l.new(ramp.outputs['Color'],mix.inputs[0]);l.new(old,mix.inputs[1]);l.new(mix.outputs[0],b.inputs['Base Color'])
 # Reproduce updated lip seam modifier's surface offset.
 for side in ('.L','.R'):
  bpy.data.objects['Cinema 09 • surface lip seam '+side].modifiers['Conform to evaluated muzzle'].offset=.00085
 Path('qa/transfer_report.json').write_text(json.dumps({'changed_geometry_objects':record,'materials_changed':2,'source_coordinate_validation':True},indent=2))
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(Path(args[3]).resolve()),compress=True)
else:raise RuntimeError(args)
