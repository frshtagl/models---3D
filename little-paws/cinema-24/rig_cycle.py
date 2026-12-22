"""Original procedural canine cycle solver on synthetic straight path. No garden data."""
import math,random,bpy
from bisect import bisect_left
from mathutils import Vector,Matrix,Quaternion
from math import sin,cos,pi,sqrt
V=Vector
def ss(v):
 v=max(0,min(1,v));return v*v*(3-2*v)
def add(a,b,w):return V(a).lerp(V(b),w)
def poly(p):return V(p)
jointbase={'F':[(1.12,.40,2.32),(.94,.43,1.58),(1.14,.43,.72),(1.24,.43,.23),(1.43,.43,.105)],
           'H':[(-1.23,.40,2.20),(-.96,.44,1.54),(-1.51,.43,.92),(-1.43,.43,.23),(-1.20,.43,.105)]}
tail=[(-1.53,0,2.28),(-1.91,0,2.34),(-2.29,0,2.44),(-2.65,0,2.61),(-2.96,0,2.72),(-3.20,0,2.69)]
torso=[('Pelvis',(-1.29,0,2.26),(-.53,0,2.32)),('Lumbar',(-.53,0,2.32),(.18,0,2.36)),('Thorax',(.18,0,2.36),(1.12,0,2.38)),('Neck',(1.12,0,2.38),(1.82,0,2.61)),('Head',(1.82,0,2.61),(2.88,0,2.77))]
anames={'F':['Shoulder','Forearm','Carpus','Fore paw'],'H':['Thigh','Crus','Hock','Hind paw']}
def coords(key,side):
 d=1 if side=='.L' else -1
 return [V((x,y*d,z)) for x,y,z in jointbase[key]]

# Synthetic defaults, overridden by the action builder.
def traj(t):return V((t,0,0))
def velo(t):return V((1,0,0))
def yaw(t):return 0.
def lift(t):return 0.
def turn(p,a):
 return V((p.x*cos(a)-p.y*sin(a),p.x*sin(a)+p.y*cos(a),p.z))
def two(a,end,l1,l2,pole):
 d=end-a;k=min(d.length,l1+l2-.014);k=max(k,abs(l1-l2)+.01);u=d.normalized()
 y=(pole-u*u.dot(pole)).normalized()
 m=(l1*l1-l2*l2+k*k)/(2*k);q=sqrt(max(0,l1*l1-m*m))
 return a+u*m+y*q,a+u*k
def phase_offset(speed,which):
 u=ss((speed-1.33)/1.40);r=ss((speed-2.8)/1.84)
 w,t,g=[(.25,0,.62),(.75,.5,.52),(0,.5,0),(.50,0,.11)][which]
 return (1-r)*((1-u)*w+u*t)+r*g
def contact_time(table,which,target):
 vals=table[which]
 k=bisect_left(vals,target)
 if k<=0:return table[4][0]
 if k>=len(vals):return table[4][-1]
 d=max(1e-7,vals[k]-vals[k-1]);u=(target-vals[k-1])/d
 return table[4][k-1]*(1-u)+table[4][k]*u
def setup_pose(rig,spec,time,phase,clips=False,contact_table=None):
 speed=velo(time).length; p=traj(time);a=yaw(time);j=lift(time)
 rate=.92+.46*min(speed,5);run=ss((speed-2.8)/1.84);trot=ss((speed-1.33)/1.40); move=ss(speed/.46)
 bob=move*(.057*sin(phase*4*pi)+.035*run*sin(phase*2*pi+.33))+(.021*sin(time*2.2))*(1-move)+j
 bank=0.
 from mathutils import Euler
 R=Euler((bank,-.058*run*sin(phase*2*pi),0),'XYZ').to_matrix()
 # Armature root motion lives on its object; poses resolve in current local coordinates.
 rig.location=p;rig.rotation_euler.z=a
 if clips:rig.location=(0,0,0);rig.rotation_euler.z=0
 mats={};actual={}
 def fit(n,h,t,rotation=None):
  pd,_,_,_=spec[n];rest=rig.data.bones[n].matrix_local
  b=rig.data.bones[n]
  base=(b.tail_local-b.head_local).normalized();diff=t-h;rot=rotation if rotation is not None else base.rotation_difference(diff.normalized()).to_matrix()
  mm=(rot@rest.to_3x3()).to_4x4()@Matrix.Diagonal((1.,diff.length/b.length,1.,1.))
  mm.translation=h
  basis=rest if not pd else mats[pd]@rig.data.bones[pd].matrix_local.inverted()@rest
  pb=rig.pose.bones[n]
  if pd:
   par_rest=rig.data.bones[pd].matrix_local
   if n.startswith(('Fore paw','Hind paw')):
    pb.matrix_basis=b.convert_local_to_pose(mm,rest,parent_matrix=actual[pd],parent_matrix_local=par_rest,invert=True)
   else:pb.matrix_basis=basis.inverted()@mm
   actual[n]=b.convert_local_to_pose(pb.matrix_basis,rest,parent_matrix=actual[pd],parent_matrix_local=par_rest)
  else:
   pb.matrix_basis=basis.inverted()@mm
   actual[n]=b.convert_local_to_pose(pb.matrix_basis,rest)
  mats[n]=mm
 fit('Root',V((0,0,0)),V((.82,0,0)))
 def xform(v):return R@V(v)+V((0,0,bob))
 sniff=0.
 fatigue=0.
 for n,h,t in torso:
  s0=xform(h);s1=xform(t)
  if n=='Pelvis':s1.z+=.047*run*sin(phase*2*pi)
  if n=='Lumbar':s0.z+=.047*run*sin(phase*2*pi);s1.z+=.053*run*sin(phase*2*pi+.30)
  if n=='Thorax':s0.z+=.053*run*sin(phase*2*pi+.30)
  if n=='Neck':s1.z-=.52*sniff+.075*move*sin(phase*2*pi+.58);s1.y+=.16*sniff
  if n=='Head':s0.z-=.52*sniff+.075*move*sin(phase*2*pi+.58);s0.y+=.16*sniff;s1.z-=1.02*sniff+.105*move*sin(phase*2*pi+.64);s1.y+=.40*sniff+.21*fatigue*sin((time-53)*1.1)
  fit(n,s0,s1)
 for k,typ,side,ow,ot,og in [(0,'F','.L',.25,0,.62),(1,'F','.R',.75,.5,.52),(2,'H','.L',0,.5,.0),(3,'H','.R',.50,0,.11)]:
  seq=coords(typ,side);ofs=phase_offset(speed,k)
  stride=phase+ofs;q=stride%1; stance=.72-.26*trot-.27*run
  tx=time-q/max(.92,rate);tz=tx+1/max(.92,rate)
  if contact_table and not clips:
   tx=contact_time(contact_table,k,math.floor(stride));tz=contact_time(contact_table,k,1+math.floor(stride))
  pl=seq[3].copy();pl.z=0
  def planted(u):
   v=velo(u).length;mv=ss(v/.46)
   lead=(.13+.49*ss((v-1.33)/1.40)+.20*ss((v-2.8)/1.84))*mv
   return traj(u)+turn(pl+V((lead,0,0)),yaw(u))
  w0=planted(tx);w1=planted(tz)
  swing=ss((q-stance)/(1-stance))
  wc=w0.lerp(w1,swing)
  h=(.22+.24*trot+.22*run)*sin(pi*swing)*move
  foot=turn(wc-p,-a) if not clips else pl+V(((.14+.52*trot+.24*run)-(q*speed)/max(.92,rate)+(speed/rate)*swing,0,0))*move
  foot.z=.23+h+j*.50
  if j>.015:foot.x+=(1 if typ=='H' else -1)*j*.27
  shoulder=(mats['Thorax' if typ=='F' else 'Pelvis']@rig.data.bones['Thorax' if typ=='F' else 'Pelvis'].matrix_local.inverted())@seq[0]
  carpus=foot+V(((seq[2].x-seq[3].x)*.80,seq[2].y-seq[3].y,(seq[2].z-seq[3].z)*.98))
  if typ=='H':carpus.x-=.13*j
  pole=V((-.98,0,-.1)) if typ=='F' else V((.98,0,-.10))
  knee,carpus=two(shoulder,carpus,(seq[1]-seq[0]).length,(seq[2]-seq[1]).length,pole)
  ankle_vec=foot-carpus
  # Keep planted foot coordinate, limit extreme flexions from numerical interpolation at turn boundaries.
  if ankle_vec.length>.89:foot=carpus+ankle_vec.normalized()*.89
  # Articulated swing only, so the support pads keep their flat contact during stance.
  pitch=.25*sin(2*pi*swing)*move+.15*j*(1 if typ=='F' else -1)
  sole_yaw=(1-swing)*yaw(tx)+swing*yaw(tz)-a
  paw_rot=Matrix.Rotation(sole_yaw,3,'Z')@Matrix.Rotation(pitch,3,'Y')
  toe=foot+paw_rot@(seq[4]-seq[3])
  for n,h,w in zip([x+side for x in anames[typ][:-1]],[shoulder,knee,carpus],[knee,carpus,foot]):fit(n,h,w)
  fit(anames[typ][-1]+side,foot,toe,rotation=paw_rot)
  g=foot+V((0,0,-.23));fit('Plant '+typ+side,g,g+V((.32,0,0)))
 tv=[]
 for k,v in enumerate(tail):
  q=xform(v);k0=k/(len(tail)-1)
  cadence=2*pi*phase
  q.y+=k0*(.36+.19*run)*sin(cadence-2.35*k0)+k0*k0*bank*2.25
  q.z+=k0*(.075*sin(2*pi*phase-2.18*k0)+.17*fatigue+.20*j)
  q.x-=.07*run*k0
  tv.append(q)
 for k,(h,t) in enumerate(zip(tv,tv[1:])):fit('Tail.%02d'%(k+1),h,t)
 for side,sg in [('.L',1),('.R',-1)]:
  n='Ear'+side;orig=rig.data.bones['Head'].matrix_local.inverted();d=mats['Head']@orig
  h,t=d@spec[n][1],d@spec[n][2]
  cycle=phase*2*pi+sg*.31; slower=(.04+.065*run)*move
  t.x-=.13*run+slower*sin(cycle-.50);t.y+=sg*(.058*move*sin(cycle-.96)+.06*j)
  t.z+=.082*j+slower*.40*cos(cycle-.65)
  fit(n,h,t)
  nt='EarTip'+side;bt=d@spec[nt][2]
  bt.x-=.26*run+.17*move*sin(cycle-1.37);bt.y+=sg*(.105*move*sin(cycle-1.72)+.15*j)
  bt.z+=.16*j+.060*move*cos(cycle-1.54)
  fit(nt,t,bt)
 return speed
