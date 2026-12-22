import bpy,sys,json
from pathlib import Path
tag=sys.argv[-1];s=bpy.context.scene
names=['Pendant ear • groom surface .L','Pendant ear • groom surface .R','Upper eyelid • Blink key .L','Upper eyelid • Blink key .R']
book={}
for name in names:
 o=bpy.data.objects[name];k=o.data.shape_keys;a=k.animation_data.action if k.animation_data else None
 assert not a
 key=k.key_blocks['Flop_Tip' if name.startswith('Pendant') else 'Blink'];key.value=.75
 s.frame_set(1);bpy.context.view_layer.update();assert abs(key.value-.75)<1e-6
 key.value=0.;book[name]='manual slider unchanged on frame evaluation; old Action detached from reusable asset'
for name in ('Key.001Action','Key.003Action','KeyAction.001','Key.002Action.001'):
 a=bpy.data.actions[name];assert a.use_fake_user and a.fcurves
Path('qa/MANUAL_CONTROLS.json').write_text(json.dumps(book,indent=2))
print('All four library morph controls retain manually chosen values on frame evaluation; original actions preserved.')
