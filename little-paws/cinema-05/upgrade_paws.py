"""Little Paws Cinema 05 — procedural macro paw leather and keratin claws.
Blender 3.6.23. Only named paw material datablocks and claw mesh objects change.
The sole cushions are deliberately NOT displaced or remodeled, preserving their
animated support surface at any paw roll angle. All textures are packed procedures.
Usage: blender -b cinema04.blend --python-exit-code 7 --python upgrade_paws.py -- output.blend
"""
import bpy,sys,math,numpy as np
from pathlib import Path
def rgb(h):
 a=[int(h[i:i+2],16)/255 for i in (0,2,4)]
 return tuple(v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4 for v in a)+(1,)
def begin(m):
 m.use_nodes=True;n=m.node_tree.nodes;n.clear();l=m.node_tree.links
 out=n.new('ShaderNodeOutputMaterial');out.location=(1060,30)
 b=n.new('ShaderNodeBsdfPrincipled');b.location=(785,20);l.new(b.outputs['BSDF'],out.inputs['Surface'])
 t=n.new('ShaderNodeTexCoord');t.location=(-1150,80)
 return n,l,b,t
def noise(n,name,scale,detail,x,y):
 o=n.new('ShaderNodeTexNoise');o.name=o.label=name;o.location=(x,y);o.inputs['Scale'].default_value=scale;o.inputs['Detail'].default_value=detail;return o
def ramp(n,name,stops,x,y):
 o=n.new('ShaderNodeValToRGB');o.name=o.label=name;o.location=(x,y);r=o.color_ramp
 r.elements.remove(r.elements[1]);r.elements[0].position,r.elements[0].color=stops[0]
 for pos,col in stops[1:]:r.elements.new(pos).color=col
 r.interpolation='EASE';return o
def mapr(n,name,min0,max0,minto,maxto,x,y):
 o=n.new('ShaderNodeMapRange');o.name=o.label=name;o.location=(x,y);o.clamp=True;o.interpolation_type='SMOOTHERSTEP'
 for k,v in [('From Min',min0),('From Max',max0),('To Min',minto),('To Max',maxto)]:o.inputs[k].default_value=v
 return o
def pad_material(m,digital):
 n,l,b,t=begin(m);t.label='Paw-local metric coordinates (1 BU = 100 mm)'
 # Macro pebbles at ~0.45 mm spacing, gently warped rather than rigid Voronoi tessellation.
 warp=noise(n,'Low-frequency irregular skin grain warp',38,2.2,-950,360);l.new(t.outputs['Object'],warp.inputs['Vector'])
 sc=n.new('ShaderNodeVectorMath');sc.operation='SCALE';sc.location=(-730,380);sc.inputs['Scale'].default_value=.0045;l.new(warp.outputs['Color'],sc.inputs[0])
 ad=n.new('ShaderNodeVectorMath');ad.operation='ADD';ad.location=(-530,350);l.new(t.outputs['Object'],ad.inputs[0]);l.new(sc.outputs['Vector'],ad.inputs[1])
 cells=n.new('ShaderNodeTexVoronoi');cells.name=cells.label='Rounded plantar papillae (~0.45 mm)';cells.feature='DISTANCE_TO_EDGE';cells.location=(-310,400);cells.inputs['Scale'].default_value=235 if digital else 210;l.new(ad.outputs[0],cells.inputs['Vector'])
 edges=mapr(n,'Rounded cell shoulders',.005,.25,0,1,-65,390);l.new(cells.outputs['Distance'],edges.inputs['Value'])
 fine=noise(n,'Fine corneum micro-roughness',690,2.3,-510,-300);l.new(t.outputs['Object'],fine.inputs['Vector'])
 b0=n.new('ShaderNodeBump');b0.name=b0.label='Fine micro-relief';b0.location=(245,-260);b0.inputs['Strength'].default_value=.22;b0.inputs['Distance'].default_value=.00034;l.new(fine.outputs['Fac'],b0.inputs['Height'])
 bump=n.new('ShaderNodeBump');bump.name=bump.label='Plantar skin cells (shader only)';bump.location=(500,-175);bump.inputs['Strength'].default_value=.37;bump.inputs['Distance'].default_value=.00080;l.new(edges.outputs[0],bump.inputs['Height']);l.new(b0.outputs['Normal'],bump.inputs['Normal']);l.new(bump.outputs['Normal'],b.inputs['Normal'])
 mott=noise(n,'Warm irregular pigmentation',24,3,-870,-30);l.new(t.outputs['Object'],mott.inputs['Vector'])
 palette= [('332727','5B4139','806359') if digital else ('282126','4B3634','6A5146')][0]
 pigment=ramp(n,'Deep cocoa and blush variation',[(.17,rgb(palette[0])),(.53,rgb(palette[1])),(.85,rgb(palette[2]))],-605,-40);l.new(mott.outputs['Fac'],pigment.inputs['Fac'])
 dark=ramp(n,'Slight darker valleys',[(0,(.77,.71,.68,1)),(1,(1.04,1.03,1.02,1))],155,400);l.new(edges.outputs[0],dark.inputs['Fac'])
 mul=n.new('ShaderNodeMixRGB');mul.blend_type='MULTIPLY';mul.location=(520,300);mul.inputs[0].default_value=.48;l.new(pigment.outputs[0],mul.inputs[1]);l.new(dark.outputs[0],mul.inputs[2]);l.new(mul.outputs[0],b.inputs['Base Color'])
 rr=mapr(n,'Dry valleys and satin contact papillae',0,1,.76,.53,305,100);l.new(edges.outputs[0],rr.inputs['Value']);l.new(rr.outputs[0],b.inputs['Roughness'])
 b.inputs['Specular'].default_value=.34;b.inputs['Subsurface'].default_value=.025;b.inputs['Subsurface Radius'].default_value=(.055,.025,.014)
 m.diffuse_color=rgb(palette[1]);m['Cinema_05']='Procedural plantar skin: about 0.45 mm cell relief, fine grain and color mottling; no actual displacement.'
def claw_material(m):
 n,l,b,t=begin(m)
 sep=n.new('ShaderNodeSeparateXYZ');sep.location=(-900,480);l.new(t.outputs['Generated'],sep.inputs[0])
 root=ramp(n,'Keratin root-to-tip color',[(0,rgb('59473D')),(.31,rgb('826650')),(.69,rgb('B59A7C')),(1,rgb('D8C5AB'))],-680,450);l.new(sep.outputs['X'],root.inputs['Fac'])
 scales=n.new('ShaderNodeVectorMath');scales.operation='MULTIPLY';scales.location=(-910,100);scales.inputs[1].default_value=(.25,80,82);l.new(t.outputs['Object'],scales.inputs[0])
 stria=noise(n,'Fine longitudinal horn striae',8,2.2,-650,120);l.new(scales.outputs[0],stria.inputs['Vector'])
 col=ramp(n,'Subtle horn streaks',[(.12,(.68,.59,.51,1)),(.9,(1.15,1.10,1.03,1))],-400,140);l.new(stria.outputs['Fac'],col.inputs['Fac'])
 mu=n.new('ShaderNodeMixRGB');mu.blend_type='MULTIPLY';mu.inputs[0].default_value=.4;mu.location=(75,335);l.new(root.outputs[0],mu.inputs[1]);l.new(col.outputs[0],mu.inputs[2]);l.new(mu.outputs[0],b.inputs['Base Color'])
 rr=mapr(n,'Natural enamel-like satin variation',.1,.9,.38,.54,50,60);l.new(stria.outputs['Fac'],rr.inputs['Value']);l.new(rr.outputs[0],b.inputs['Roughness'])
 micro=n.new('ShaderNodeBump');micro.name=micro.label='Lengthwise keratin microstriation';micro.location=(405,-180);micro.inputs['Strength'].default_value=.21;micro.inputs['Distance'].default_value=.00033;l.new(stria.outputs['Fac'],micro.inputs['Height']);l.new(micro.outputs[0],b.inputs['Normal'])
 b.inputs['Specular'].default_value=.42;b.inputs['Subsurface'].default_value=.045;b.inputs['Subsurface Radius'].default_value=(.045,.022,.012)
 m.diffuse_color=rgb('B59A7C');m['Cinema_05']='Original root-tip procedural keratin and longitudinal striae.'
def cubic(a,b,c,d,t):
 return .5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t*t*t)
def upgrade_claw(o):
 old=o.data; vs0=np.array([v.co[:] for v in old.vertices]);assert len(vs0)==108
 src=vs0.reshape(6,18,3);c=src.mean(axis=1);rad=np.stack([(src[:,:,1].max(axis=1)-src[:,:,1].min(axis=1))/2,(src[:,:,2].max(axis=1)-src[:,:,2].min(axis=1))/2],axis=1)
 # Sample the original six control sections with smooth, monotone longitudinal transitions.
 stations=np.hstack([c,rad]);rings=[]
 for j in range(5):
  p0,p1,p2,p3=stations[max(0,j-1)],stations[j],stations[j+1],stations[min(5,j+2)]
  for k in range(6):
   t=k/6;q=cubic(p0,p1,p2,p3,t);q[0]=p1[0]+(p2[0]-p1[0])*t
   q[3:]=np.maximum(q[3:],.0006);rings.append(q)
 rings.append(stations[-1])
 n=32;coords=[]
 for x,y,z,a,b in rings:
  # The dorsal horn is round, lower surface gently narrower; short tip stays within the original envelope.
  row=[]
  for i in range(n):
   th=math.tau*i/n;si=math.sin(th);co=math.cos(th);yy=y+a*co*(.93+.07*si)
   zz=z+b*si
   row.append([x,yy,zz])
  coords.extend(row)
 coords=np.array(coords);coords=np.minimum(np.maximum(coords,vs0.min(axis=0)),vs0.max(axis=0))
 faces=[tuple(reversed(range(n)))]
 for j in range(len(rings)-1):
  u=j*n;v=u+n
  faces.extend((u+i,u+(i+1)%n,v+(i+1)%n,v+i) for i in range(n))
 faces.append(tuple((len(rings)-1)*n+i for i in range(n)))
 new=bpy.data.meshes.new(o.name+' | refined quad keratin');new.from_pydata(coords.tolist(),[],faces);new.update()
 for m in old.materials:new.materials.append(m)
 for p in new.polygons:p.use_smooth=True
 assert len(o.vertex_groups)==1
 group=o.vertex_groups[0].name;o.data=new;o.vertex_groups.new(name=group).add(list(range(len(new.vertices))),1.0,'REPLACE')
 if old.users==0:bpy.data.meshes.remove(old)
 o['Cinema_05']='992 vertices with smoothly sampled ring transitions. Stayed inside prior claw envelope; unchanged origin/bone.'
 return len(coords)
if __name__=='__main__':
 p=bpy.data.materials
 pad_material(p['Little Paws | Warm mottled paw leather'],False)
 pad_material(p['Little Paws | Warm fine digital cushions'],True)
 claw_material(p['Little Paws | Short warm horn claws'])
 changed=[]
 for o in list(bpy.data.objects):
  if o.get('bind_role')=='claw':
   n=upgrade_claw(o);changed.append(o.name);assert n==992
 assert len(changed)==16
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(Path(sys.argv[-1]).resolve()),compress=True)
 print('Cinema 05: 16 claw meshes upgraded; 22 pads and all contact meshes unchanged; three procedural materials.')
