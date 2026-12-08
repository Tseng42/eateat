"""遊樂園機台拆件：blender -b --factory-startup -P art/park_parts.py -- draft|final
同一個鏡頭分層算圖，裁切和壓縮在 cut_parts.py。"""
import os
_p = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'park_sample.py')
_s = open(_p, encoding='utf-8').read()
exec(_s[:_s.index("shot('machine_park'")])
import json
from bpy_extras.object_utils import world_to_camera_view as w2c
D = os.environ['DRAFT']; K = 1 if FINAL else .5
S.cycles.samples = 700 if FINAL else 64
def aim(target, dist, pitch, lens, res):
    p = math.radians(pitch)
    cam.location = Vector(target)+dist*Vector((0, -math.cos(p), math.sin(p)))
    cam.rotation_euler = (Vector(target)-cam.location).to_track_quat('-Z', 'Y').to_euler()
    cam.data.lens = lens; S.render.resolution_x, S.render.resolution_y = int(res[0]*K), int(res[1]*K); bpy.context.view_layer.update()
def snap(name): S.render.filepath = os.path.join(D, 'p_%s.png' % name); bpy.ops.render.render(write_still=True)
def kind(o):
    n = (o.parent or o).name
    if n == 'won': return 'won'
    if n[0] == 'e' and n[1:].isdigit(): return 'eggs'
    b = o.name.split('.')[0]
    return {'knob_bar': 'knob', 'globe': 'glass', 'globe_frame': 'glass', 'steam': 'steam', 'chute_frame': 'front', 'tray': 'front'}.get(b, 'cut' if b == 'cut' else 'body')
objs = list(MACH.objects); FOOD.hide_render = True
bp.inputs['Emission Strength'].default_value = 0
def layer(name, show, hold=(), shadow=False):
    for o in objs:
        k = kind(o); o.is_holdout = k in hold
        o.hide_render = k == 'cut' or not (k == show or k in hold)
    floor.hide_render = not shadow; snap(name)
aim((.42, 0, 3.82), 23, 9, 90, (1200, 1500))
def at(v): a = w2c(S, cam, Vector(v)); return [a.x, 1-a.y]
L = []
for x, y, z, r in LAMPS: a, c = at((x, y, z)), at((x+r, y, z)); L.append([*a, c[0]-a[0]])
info = dict(lamps=L, knob=at((-.74, -1.27, 1.36)), glass=[at((-1.4, -.6, 4.6)), at((1.4, -.6, 2.68))], hole=[at((.72-.53, -1.0, 2.06)), at((.72+.53, -1.0, .94))],
            won=at((.72, -.98, 1.34)), steam=at((2.48, 0, 2.75)), puff=[at((2.48+.3, 0, 2.9))[0]-at((2.48-.3, 0, 2.9))[0]])
json.dump(info, open(os.path.join(D, 'p_info.json'), 'w'))
layer('body', 'body')
for o in objs: o.is_holdout = False; o.hide_render = kind(o) in ('cut', 'steam')
floor.hide_render = False; snap('shadow')
layer('glass', 'glass', ('body',))
layer('front', 'front', ('body',))
layer('knob', 'knob')
# 單獨的蛋、半顆蛋、煙團
for o in objs: o.hide_render = True; o.is_holdout = False
floor.hide_render = True
X = col('x'); C = Vector((0, -1, 3.6))
aim(C, 6.5, 6, 300, (340, 340))
def clear():
    for o in list(X.objects): bpy.data.objects.remove(o)
def half(o, keep):
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index != keep], context='FACES'); bm.to_mesh(o.data); bm.free()
def egg(c, rot):
    MA = globals()['MACH']; globals()['MACH'] = X
    capsule('z', c, X, C, rot, .34); bpy.data.objects['z'].name = 'w'; dots('w', .34, .6); globals()['MACH'] = MA
for c in cs:
    egg(c, (-.6, .25, 0)); snap('egg_'+c); clear()
    egg(c, (-.12, 0, 0)); half([o for o in X.objects if '_shell' in o.name][0], 1); snap('low_'+c); clear()
egg('yolk', (-.12, 0, 0)); half([o for o in X.objects if '_shell' in o.name][0], 0)
for o in X.objects: o.hide_render = not '_shell' in o.name
snap('top'); clear()
for i in range(3):
    ball('puff', .32, M['steam'], X, C+Vector((0, i*.37, 0)), wob=.05); aim(C+Vector((0, i*.37, 0)), 6.5, 6, 300, (200, 200)); snap('puff%d' % i); clear()
