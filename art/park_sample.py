"""遊樂園機台打樣：blender -b --factory-startup -P art/park_sample.py -- draft|final
材質、造型工具和燈光沿用 clay_sample.py。"""
import os
_src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'clay_sample.py'), encoding='utf-8').read()
_tools, _rest = _src.split('# ---------- 扭蛋機 ----------')
_light = _rest[_rest.index('# ---------- 光、鏡頭、算圖'):_rest.index("shot('machine'")]
exec(_tools)

M['bamboo'] = clay('bamboo', '#E6BC78', .6); M['bamboo2'] = clay('bamboo2', '#C08A4A', .6)
M['steam'] = clay('steam', '#F3D9BC', .7, .3, .2)
sp_ = M['steam'].node_tree.nodes['Principled BSDF']; sp_.inputs['Emission Color'].default_value = (1, .93, .84, 1); sp_.inputs['Emission Strength'].default_value = .06
bulb = clay('bulb', '#FFDF8A', .3, 0, 0); bp = bulb.node_tree.nodes['Principled BSDF']
bp.inputs['Emission Color'].default_value = (1, .48, .08, 1); bp.inputs['Emission Strength'].default_value = .7
LAMPS = []
def lamp(x, y, z, r=.1):
    LAMPS.append((x, y-.07, z, r))
    ball('socket', r*1.35, M['cream'], MACH, (x, y, z), (1, .45, 1)); ball('bulb', r, bulb, MACH, (x, y-.07, z))
def slab(name, pts, th, bev, mat, loc):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '2D'; cu.fill_mode = 'BOTH'
    cu.extrude, cu.bevel_depth, cu.bevel_resolution = th/2, bev, 6
    sp = cu.splines.new('POLY'); sp.points.add(len(pts)-1); sp.use_cyclic_u = True
    for q, (x, z) in zip(sp.points, pts): q.co = (x, z, 0, 1)
    cu.materials.append(mat); o = bpy.data.objects.new(name, cu); MACH.objects.link(o)
    o.location = loc; o.rotation_euler = (math.radians(90), 0, 0); return o
def arc(a, b, t0, t1, n=40, low=-9): return [(a*math.cos(t), max(low, b*math.sin(t))) for t in (math.radians(t0+(t1-t0)*i/n) for i in range(n+1))]

def dots(name, er, ph):
    e = bpy.data.objects[name]
    for j in range(9):                                            # 彩色那半的圓點
        lat, a = (-.38, ph+6.283*j/5) if j < 5 else (-.95, ph+6.283*(j+.5)/4)
        n = Vector((math.cos(lat)*math.cos(a), math.cos(lat)*math.sin(a), math.sin(lat)))
        o = ball('dot', .055, M['cream'], MACH, n*er*.985, (1, 1, .3), n.to_track_quat('Z', 'Y').to_euler()); o.parent = e

# 底座、機身
box('base', (4.1, 2.5, .56), .2, M['tomato'], MACH, (0, 0, .32), (0, 0, .01), .05, 16)
box('plinth', (3.62, 2.2, .2), .1, M['cream'], MACH, (0, 0, .66), wob=.03)
for i in range(8): lamp(-1.57+i*.449, -1.27, .33)
body = box('body', (3.3, 2.0, 1.78), .36, M['tea'], MACH, (0, 0, 1.55), (0, 0, -.01), 0, 26)
cut = box('cut', (1.14, .9, 1.16), .28, M['cocoa'], MACH, (.72, -1.0, 1.5), wob=0); cut.hide_render = True
b = body.modifiers.new('hole', 'BOOLEAN'); b.object = cut; b.solver = 'EXACT'
body.data.materials.append(M['cocoa']); wobble(body, .05)
box('chute_back', (1.1, .1, 1.1), .05, M['cocoa'], MACH, (.72, -.6, 1.5), wob=0)
f = tube('chute_frame', [(.72+x, -1.02, 1.5+z) for x, z in rr(.58, .6, .3)], .085, M['cream'], MACH); f.data.splines[0].use_cyclic_u = True
box('tray', (1.36, .42, .2), .09, M['tomato'], MACH, (.72, -1.16, .94), wob=.03)
capsule('won', 'yolk', MACH, (.72, -.98, 1.34), (-.5, .3, .2), .35); dots('won', .35, .3)
# 大旋鈕和三顆按鈕
R = (math.radians(90), 0, 0)
ball('knob', .56, M['cream'], MACH, (-.74, -1.02, 1.36), (1, 1, .34), R, .03)
ring('knob_groove', .48, .05, M['tomato'], MACH, (-.74, -1.12, 1.36), R)
box('knob_bar', (.82, .28, .27), .13, M['cocoa'], MACH, (-.74, -1.27, 1.36), (0, math.radians(-16), 0), .03)
for x, c in ((-1.08, 'yolk'), (-.74, 'green'), (-.4, 'blue')): ball('button', .125, M[c], MACH, (x, -1.0, 2.16), (1, .6, 1), wob=.02)

# 透明箱和塞滿的蛋
box('shelf', (3.6, 2.24, .3), .14, M['cream'], MACH, (0, 0, 2.5), (0, 0, .012), .05)
box('globe', (3.2, 1.94, 2.2), .3, M['jelly'], MACH, (0, 0, 3.62), wob=0, seg=14)
g = tube('globe_frame', [(x, -.97, 3.68+z) for x, z in rr(1.5, 1.02, .3)], .09, M['cream'], MACH); g.data.splines[0].use_cyclic_u = True
er, N = .32, 28
P = [Vector((random.uniform(-1, 1), random.uniform(-.5, .5), 3+i*.22)) for i in range(N)]
for it in range(1500):
    for p in P: p.z -= .012
    for _ in range(6):
        for i in range(N):
            for j in range(i):
                d = P[i]-P[j]; L = d.length or 1e-6
                if L < 2*er: d *= (2*er-L)/L/2; P[i] += d; P[j] -= d
        for p in P: p.x = min(1.12, max(-1.12, p.x)); p.y = min(.5, max(-.5, p.y)); p.z = max(2.66+er, p.z)
print('EGGTOP', max(p.z for p in P)+er)
cs = ['yolk', 'tomato', 'green', 'pink', 'blue']
for i, p in enumerate(P):
    capsule('e%d' % i, cs[i % 5], MACH, p, (random.uniform(-1.1, -.35), random.uniform(-.6, .6), random.uniform(-.4, .4)), er); ph = random.uniform(0, 6.28)
    dots('e%d' % i, er, ph)

# 橫樑
box('beam', (3.7, 2.2, .56), .18, M['tomato'], MACH, (0, 0, 4.98), (0, 0, -.01), .05, 14)
for s in (-1, 1): box('beam_end', (.36, 2.3, .72), .16, M['yolk'], MACH, (s*1.86, 0, 4.98), wob=.03)
for x in (-1.2, -.6, 0, .6, 1.2): lamp(x, -1.1, 4.98)

# 飯碗招牌
Z, Y = 6.5, -.35
def soft(pts, n=5):                                              # 把尖角切圓
    for _ in range(n): pts = [q for a, c in zip(pts, pts[1:]+pts[:1]) for q in ((a[0]*.75+c[0]*.25, a[1]*.75+c[1]*.25), (a[0]*.25+c[0]*.75, a[1]*.25+c[1]*.75))]
    return pts
def side(w, dw, z, h, n=24): return [(w-dw*(i/n)**1.8, z-h*i/n) for i in range(n+1)]        # 寬口收腰的碗側
def mirror(r): return [(-x, z) for x, z in reversed(r)]                              # r 由上到下的右側，回傳左側由下到上
def bowl_shape(r): return r+mirror(r)
right = [(1.64, .13), (1.84, .14)]+side(1.76, .84, .02, 1.02)+[(.9, -1.1), (.96, -1.3), (.9, -1.36)]
outer = soft(arc(1.5, 1.02, 8, 172)+mirror(right)[::-1]+right[::-1])
slab('sign', outer, .3, .09, M['yolk'], (0, Y, Z))
slab('rice', arc(1.16, .74, 6, 174)+[(-1.16, 0), (1.16, 0)], .12, .07, M['rice'], (0, Y-.27, Z+.05))
slab('bowl', soft(bowl_shape([(1.3, .06), (1.44, .05)]+side(1.4, .82, -.02, .8)+[(.46, -.86), (.5, -.95), (.58, -1.06), (.5, -1.07)])), .16, .07, M['tomato'], (0, Y-.29, Z))
tube('bowl_line', [(-1.18, Y-.43, Z-.26), (0, Y-.43, Z-.3), (1.18, Y-.43, Z-.26)], .04, M['cream'], MACH)
tube('bowl_lip', [(-1.4, Y-.4, Z+.06), (0, Y-.42, Z+.05), (1.4, Y-.4, Z+.06)], .085, M['cream'], MACH)
bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=10, radius=1)
for v in bm.verts: v.co = Vector((v.co.x*.125, v.co.y*.045, v.co.z*.055))
gm = bpy.data.meshes.new('grain'); bm.to_mesh(gm); bm.free(); gm.materials.append(M['rice'])
for p in gm.polygons: p.use_smooth = True
for i in range(95):
    t, r = random.uniform(.12, math.pi-.12), math.sqrt(random.random())
    o = bpy.data.objects.new('g', gm); MACH.objects.link(o); o.location = (1.12*r*math.cos(t), Y-.4, Z+.12+.66*r*math.sin(t)); o.rotation_euler = (0, random.uniform(0, 6.28), 0)
def run(pts, n):
    L = [0]
    for a, c in zip(pts, pts[1:]): L.append(L[-1]+math.dist(a, c))
    for k in range(n):
        d = L[-1]*k/(n-1); i = min(range(len(L)), key=lambda q: abs(L[q]-d)); yield pts[i]
for x, z in run(arc(1.35, .88, 14, 166, 200), 11): lamp(x, Y-.24, Z+z, .085)
for s in (-1, 1):
    for x, z in run(side(1.64, .84, .05, .95), 5): lamp(s*x, Y-.24, Z+z, .085)

for x in (-1.18, 1.18): ball('line_end', .04, M['cream'], MACH, (x, Y-.43, Z-.26))
# 側架和蒸籠
# 從機身側面伸出的托架
box('mount', (.22, 1.2, .95), .1, M['tomato'], MACH, (1.72, 0, .98+.12), wob=.03)
box('side', (1.7, 1.5, .24), .11, M['cream'], MACH, (2.3, 0, 1.1), wob=.04)
for y in (-.5, .5): tube('brace', [(1.74, y, .82), (2.4, y, .68), (2.86, y, 1.02)], .12, M['tea'], MACH)
def tier(z, dx):
    lathe('tier', [(.1, 0), (.6, 0), (.65, .04), (.65, .38), (.61, .42), (.1, .42)], M['bamboo'], MACH, (2.4+dx, 0, z))
    for h in (.07, .35): ring('band', .65, .038, M['bamboo2'], MACH, (2.4+dx, 0, z+h))
tier(1.22, 0); tier(1.66, .03)
lid = lathe('lid', [(.1, 0), (.66, 0), (.69, .04), (.69, .12), (.62, .19), (.4, .27), (.15, .3), (.02, .3)], M['bamboo'], MACH, (2.5, 0, 2.2)); lid.rotation_euler = (0, math.radians(-13), 0)
lb = ring('lid_band', .69, .036, M['bamboo2'], MACH, (0, 0, .07)); lb.parent = lid
lk = ring('lid_knob', .1, .045, M['bamboo2'], MACH, (0, 0, .34), R); lk.parent = lid
for x, y, z, r in ((1.98, -.5, 2.17, .17), (2.36, -.62, 2.16, .12), (2.48, 0, 2.92, .3), (2.28, .05, 3.2, .16), (2.5, 0, 3.38, .22), (2.62, 0, 3.68, .15), (2.5, 0, 3.96, .11), (2.36, 0, 4.2, .075)):
    ball('steam', r, M['steam'], MACH, (x, y, z), wob=.04)

exec(_light.replace('T = (0, 0, 2)', 'T = (.3, 0, 3.6)'))
S.cycles.transparent_max_bounces = 32
shot('machine_park', MACH, (.42, 0, 3.82), 23, 9, 0, (1200, 1500))
if FINAL: bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'park_sample.blend'), compress=True)

# 燈在畫面上的位置，給 finish.py 畫光暈
import json
from bpy_extras.object_utils import world_to_camera_view as w2c
L = []
for x, y, z, r in LAMPS: a, c = w2c(S, cam, Vector((x, y, z))), w2c(S, cam, Vector((x+r, y, z))); L.append((a.x, 1-a.y, c.x-a.x))
json.dump(L, open(os.path.join(os.environ['DRAFT'], 'machine_park_lamps.json'), 'w'))
