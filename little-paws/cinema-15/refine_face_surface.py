"""Cinema 15 — original procedural short-coat surface transition; no new hair geometry.
The existing orbital clearance masks remain unchanged. The shader's coordinates
are generated from the undeformed mesh; only the cranium's skin material changes.
Usage: blender -b Cinema14.blend --python refine_face_surface.py -- output.blend
"""
import bpy,sys,json
from pathlib import Path
h=bpy.data.objects['Cranium • crown, brow, cheeks and nasal bridge']
m=h.data.materials[0];assert m.name=='LP | Warm gold head' and m.users==1
n=m.node_tree.nodes;l=m.node_tree.links;b=n.get('Principled BSDF')
base=tuple(b.inputs['Base Color'].default_value)
def node(t,name,loc):
 q=n.new(t);q.name=q.label=name;q.location=loc;return q
def mathnode(op,a,c,name,loc):
 q=node('ShaderNodeMath',name,loc);q.operation=op
 for i,v in enumerate((a,c)):
  if isinstance(v,(int,float)):q.inputs[i].default_value=v
  else:l.new(v,q.inputs[i])
 return q.outputs[0]
tex=node('ShaderNodeTexCoord','Coat coordinates | deformation stable',(-1200,300))
# Directional short-fiber impression, surface only (no displacement).
v=node('ShaderNodeVectorMath','Longitudinal fiber grain',(-980,490));v.operation='MULTIPLY';l.new(tex.outputs['Generated'],v.inputs[0]);v.inputs[1].default_value=(24,95,65)
noise=node('ShaderNodeTexNoise','Fine short-coat grain',(-765,490));l.new(v.outputs[0],noise.inputs['Vector']);noise.inputs['Scale'].default_value=3;noise.inputs['Detail'].default_value=2;noise.inputs['Roughness'].default_value=.65
r=node('ShaderNodeValToRGB','Golden fiber roots and highlights',(-515,490));l.new(noise.outputs['Fac'],r.inputs[0])
r.color_ramp.elements[0].position=.24;r.color_ramp.elements[0].color=(.31,.133,.041,1)
r.color_ramp.elements[1].position=.77;r.color_ramp.elements[1].color=(.57,.294,.109,1)
# Soft microgeometry at ~0.1 mm. No displacement or change to lid geometry.
bump=node('ShaderNodeBump','Fine follicle normal only',(-260,115));l.new(noise.outputs['Fac'],bump.inputs['Height']);bump.inputs['Strength'].default_value=.32;bump.inputs['Distance'].default_value=.0012
l.new(bump.outputs[0],b.inputs['Normal'])
# Smooth transition toward a subtly warmer, deeper orbital tone. Position here
# is an undeformed bound-box map, and absolute Y symmetry applies both sides.
sep=node('ShaderNodeSeparateXYZ','Face axes',(-975,-120));l.new(tex.outputs['Generated'],sep.inputs[0])
bounds=[tuple(v) for v in h.bound_box];lo=[min(p[i] for p in bounds) for i in range(3)];hi=[max(p[i] for p in bounds) for i in range(3)]
coords=[]
for i in range(3):
 coords.append(mathnode('MULTIPLY',sep.outputs[i],hi[i]-lo[i],f'Axis {i} extent',(-765,-130-i*180)))
 coords[i]=mathnode('ADD',coords[i],lo[i],f'Axis {i} offset',(-545,-130-i*180))
coords[1]=mathnode('ABSOLUTE',coords[1],0,'Bilateral coat transition',(-340,-310))
sq=[]
for i,(center,rad) in enumerate(zip((2.31,.385,2.76),(.255,.19,.23))):
 d=mathnode('SUBTRACT',coords[i],center,f'Orbit axis {i}',(-130,-120-i*180))
 d=mathnode('DIVIDE',d,rad,f'Orbit scale {i}',(70,-120-i*180))
 sq.append(mathnode('MULTIPLY',d,d,f'Orbit squared {i}',(270,-120-i*180)))
sw=mathnode('ADD',mathnode('ADD',sq[0],sq[1],'Orbit XY',(470,-185)),sq[2],'Orbital radial distance',(670,-185))
mr=node('ShaderNodeMapRange','Soft orbital pigment blend',(860,-185));l.new(sw,mr.inputs['Value']);mr.clamp=True;mr.interpolation_type='SMOOTHERSTEP';mr.inputs['From Min'].default_value=.1;mr.inputs['From Max'].default_value=2.0;mr.inputs['To Min'].default_value=.29;mr.inputs['To Max'].default_value=0
mix=node('ShaderNodeMixRGB','Gradual warm orbital pigmentation',(1100,310));mix.blend_type='MULTIPLY';l.new(mr.outputs[0],mix.inputs[0]);l.new(r.outputs[0],mix.inputs[1]);mix.inputs[2].default_value=(.70,.59,.46,1)
l.new(mix.outputs[0],b.inputs['Base Color'])
b.inputs['Roughness'].default_value=.65;b.inputs['Specular'].default_value=.32;b.inputs['Sheen'].default_value=.18
b.location=(1330,330);n.get('Material Output').location=(1600,330)
m['Cinema 15']='Fine longitudinal procedural follicle grain with softly graded bilateral warm orbital pigment; no physical displacement, no change to eye clearance.'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(Path(sys.argv[-1]).resolve()),compress=True)
