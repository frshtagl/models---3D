"""Cinema 16: deformation-stable, non-displacing eyelid texture continuity.
Apply to the guard-mask-refined Cinema15 file. No shape-key changes or new groom.
Upper eyelid skin only; shiny waterline, tearline and eyes stay untouched.
"""
import bpy,sys
from pathlib import Path
h=bpy.data.objects['Cranium • crown, brow, cheeks and nasal bridge']
bounds=[tuple(v) for v in h.bound_box]
lo=[min(p[i] for p in bounds) for i in range(3)];hi=[max(p[i] for p in bounds) for i in range(3)]
for side in ('.L','.R'):
 o=bpy.data.objects['Upper eyelid • Blink key '+side]
 a=o.data.attributes.new('Cinema 16 • rest coat coordinate','FLOAT_VECTOR','POINT')
 for v in o.data.vertices:
  p=o.matrix_local@v.co
  a.data[v.index].vector=tuple((p[i]-lo[i])/(hi[i]-lo[i]) for i in range(3))
m=bpy.data.materials['LP | Cinema eyelid skin'];assert m.users==2
n=m.node_tree.nodes;l=m.node_tree.links;b=n.get('Principled BSDF')
def node(t,name,loc):
 q=n.new(t);q.name=q.label=name;q.location=loc;return q
at=node('ShaderNodeAttribute','Undeformed facial texture coordinate',(-1120,-390));at.attribute_name='Cinema 16 • rest coat coordinate'
v=node('ShaderNodeVectorMath','Fine longitudinal lid grain',(-900,-390));v.operation='MULTIPLY';l.new(at.outputs['Vector'],v.inputs[0]);v.inputs[1].default_value=(24,95,65)
noise=node('ShaderNodeTexNoise','Short-coat skin microtexture',(-680,-390));l.new(v.outputs[0],noise.inputs['Vector']);noise.inputs['Scale'].default_value=3;noise.inputs['Detail'].default_value=2;noise.inputs['Roughness'].default_value=.65
r=node('ShaderNodeValToRGB','Matching golden eyelid pigment',(-460,-390));l.new(noise.outputs['Fac'],r.inputs[0])
r.color_ramp.elements[0].position=.24;r.color_ramp.elements[0].color=(.285,.121,.035,1)
r.color_ramp.elements[1].position=.77;r.color_ramp.elements[1].color=(.505,.247,.086,1)
mix=node('ShaderNodeMixRGB','Soft short-coat transition',(-200,-50));mix.blend_type='MIX';mix.inputs[0].default_value=.82
l.new(n.get('Mix (Legacy)').outputs[0],mix.inputs[1]);l.new(r.outputs[0],mix.inputs[2]);l.new(mix.outputs[0],b.inputs['Base Color'])
bump=node('ShaderNodeBump','Lid grain, normal only',(-220,-390));l.new(noise.outputs['Fac'],bump.inputs['Height']);bump.inputs['Strength'].default_value=.28;bump.inputs['Distance'].default_value=.0009;l.new(n.get('Bump').outputs['Normal'],bump.inputs['Normal']);l.new(bump.outputs[0],b.inputs['Normal'])
b.inputs['Roughness'].default_value=.61;b.inputs['Specular'].default_value=.36;b.inputs['Sheen'].default_value=.13
m['Cinema 16']='Original seam mask retained, with rest-coordinate surface grain. Separate wet waterline unmodified.'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(Path(sys.argv[-1]).resolve()),compress=True)
