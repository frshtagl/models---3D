"""Cinema 18: deformation-stable procedural canine rhinarium relief and dampness.
Original outer nose material only; no displacement, geometry edit or nostril change.
Blender 3.6.23. Usage: blender -b Cinema17.blend --python refine_nose_material.py -- output.blend
"""
import bpy,sys
from pathlib import Path
o=bpy.data.objects['Dark sculpted canine nose leather'];m=o.data.materials[0]
assert m.name=='LP | Pebbled natural nose' and m.users==1
n=m.node_tree.nodes;n.clear();l=m.node_tree.links
def node(t,name,at):
 q=n.new(t);q.name=q.label=name;q.location=at;return q
def noise(name,vec,scale,detail,rough,at):
 q=node('ShaderNodeTexNoise',name,at);l.new(vec,q.inputs['Vector']);q.inputs['Scale'].default_value=scale;q.inputs['Detail'].default_value=detail;q.inputs['Roughness'].default_value=rough;return q
def ramp(name,socket,points,at):
 q=node('ShaderNodeValToRGB',name,at);l.new(socket,q.inputs['Fac']);r=q.color_ramp
 r.elements.remove(r.elements[1]);r.elements[0].position,r.elements[0].color=points[0]
 for p,c in points[1:]:r.elements.new(p).color=c
 r.interpolation='EASE';return q.outputs[0]
def gray(x):return (x,x,x,1)
def vecmath(op,name,a,b,at):
 q=node('ShaderNodeVectorMath',name,at);q.operation=op;l.new(a,q.inputs[0])
 if isinstance(b,tuple):q.inputs[1].default_value=b
 else:l.new(b,q.inputs[1])
 return q.outputs[0]
tex=node('ShaderNodeTexCoord','Stable undeformed coordinates',(-1580,400))
bounds=[tuple(p) for p in o.bound_box];extent=tuple(max(p[i] for p in bounds)-min(p[i] for p in bounds) for i in range(3))
coord=vecmath('MULTIPLY','Nose dimensions in BU',tex.outputs['Generated'],extent,(-1370,400))
warp=noise('Organic low-frequency distortion',coord,49,2.0,.57,(-1160,560))
shift=vecmath('SUBTRACT','Centered distortion',warp.outputs['Color'],(.5,.5,.5),(-940,560))
shift=vecmath('MULTIPLY','Submillimetric distortion',shift,(.011,.011,.011),(-730,560))
organic=vecmath('ADD','Rounded irregular cell coordinates',coord,shift,(-510,560))
v=node('ShaderNodeTexVoronoi','Rhinarium lobule boundaries',(-270,560));v.voronoi_dimensions='3D';v.feature='DISTANCE_TO_EDGE';v.inputs['Scale'].default_value=120;v.inputs['Randomness'].default_value=.91;l.new(organic,v.inputs['Vector'])
relief=ramp('Soft shallow lobule valleys and rounded shoulders',v.outputs['Distance'],[(.015,gray(.12)),(.10,gray(.53)),(.26,gray(.92)),(.47,gray(1))],(-20,600))
# Independent finer pore grain softens the near-regular cell appearance;
# a broad slow noise controls subtle organic brown/charcoal color and moisture.
grain=noise('Fine tactile pore grain',coord,440,2.2,.64,(-270,250))
b1=node('ShaderNodeBump','Fine microtexture normal only',(220,280));l.new(grain.outputs['Fac'],b1.inputs['Height']);b1.inputs['Strength'].default_value=.16;b1.inputs['Distance'].default_value=.00055
b2=node('ShaderNodeBump','Shallow rounded lobules normal only',(450,540));l.new(relief,b2.inputs['Height']);l.new(b1.outputs['Normal'],b2.inputs['Normal']);b2.inputs['Strength'].default_value=.28;b2.inputs['Distance'].default_value=.00165
pig=noise('Slow irregular pigment and dampness',coord,15,3.0,.61,(-510,-100))
col=ramp('Warm charcoal nose pigment',pig.outputs['Fac'],[(.17,(.013,.008,.006,1)),(.50,(.027,.016,.012,1)),(.83,(.045,.029,.022,1))],(-20,-70))
valley=ramp('Very subtle valley pigment',v.outputs['Distance'],[(.015,gray(.79)),(.17,gray(.98)),(.36,gray(1))],(-20,-320))
mix=node('ShaderNodeMixRGB','Pigment modulation in shallow creases',(230,-40));mix.blend_type='MULTIPLY';mix.inputs[0].default_value=.54;l.new(col,mix.inputs[1]);l.new(valley,mix.inputs[2])
rough=ramp('Variable dry-to-damp roughness',pig.outputs['Fac'],[(.19,gray(.34)),(.48,gray(.43)),(.76,gray(.53))],(230,-260))
coat=ramp('Subtle moisture film on exposed leather',pig.outputs['Fac'],[(.20,gray(.29)),(.52,gray(.17)),(.80,gray(.09))],(230,-500))
b=node('ShaderNodeBsdfPrincipled','Damp nonmetallic canine nose',(710,320))
l.new(mix.outputs[0],b.inputs['Base Color']);l.new(rough,b.inputs['Roughness']);l.new(coat,b.inputs['Clearcoat']);l.new(b2.outputs[0],b.inputs['Normal']);l.new(b2.outputs[0],b.inputs['Clearcoat Normal'])
b.inputs['Metallic'].default_value=0;b.inputs['Specular'].default_value=.39;b.inputs['IOR'].default_value=1.44;b.inputs['Clearcoat Roughness'].default_value=.27
b.inputs['Subsurface'].default_value=.012;b.inputs['Subsurface Radius'].default_value=(.045,.021,.013);b.inputs['Subsurface Color'].default_value=(.027,.016,.012,1)
out=node('ShaderNodeOutputMaterial','Surface only, no displacement',(1050,320));l.new(b.outputs[0],out.inputs['Surface'])
m.diffuse_color=(.027,.016,.012,1);m['cinema_lookdev']='18: original stable generated space, rounded shallow warped lobules, fine pore grain, graded moisture. Normal-only.'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(Path(sys.argv[-1]).resolve()),compress=True)
