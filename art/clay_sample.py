"""黏土打樣：blender -b --factory-startup -P art/clay_sample.py -- draft|final"""
import bpy, bmesh, math, random, sys, os
from mathutils import Vector, Euler
FINAL = sys.argv[-1] == 'final'
OUT = os.path.dirname(os.path.abspath(__file__))
random.seed(7)
bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene

def lin(h):
    c = [int(h[i:i+2], 16)/255 for i in (1, 3, 5)]
    return [(x/12.92 if x <= .04045 else ((x+.055)/1.055)**2.4) for x in c] + [1]

def clay(name, color, rough=.55, sss=.1, bump=.35):
    m = bpy.data.materials.new(name); m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    p = n['Principled BSDF']
    p.inputs['Base Color'].default_value = lin(color)
    p.inputs['Roughness'].default_value = rough
    p.inputs['Subsurface Weight'].default_value = sss
    p.inputs['Subsurface Radius'].default_value = (.2, .12, .08)
    p.inputs['Subsurface Scale'].default_value = .3
    if bump:
        tc = n.new('ShaderNodeTexCoord')
        big = n.new('ShaderNodeTexNoise'); big.inputs['Scale'].default_value = 3.2; big.inputs['Detail'].default_value = 3
        l.new(tc.outputs['Object'], big.inputs['Vector'])            # 只留手捏起伏，不做指紋（使用者決定）
        b1 = n.new('ShaderNodeBump'); b1.inputs['Strength'].default_value = bump; b1.inputs['Distance'].default_value = .18
        l.new(big.outputs['Fac'], b1.inputs['Height'])
        l.new(b1.outputs['Normal'], p.inputs['Normal'])
    return m

def jelly():
    m = bpy.data.materials.new('jelly'); m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    p = n['Principled BSDF']; p.inputs['Base Color'].default_value = lin('#FFF8EE'); p.inputs['Roughness'].default_value = .28
    t = n.new('ShaderNodeBsdfTransparent'); mix = n.new('ShaderNodeMixShader')
    lw = n.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = .35
    r = n.new('ShaderNodeMapRange'); r.inputs['To Min'].default_value = .1; r.inputs['To Max'].default_value = .8
    l.new(lw.outputs['Facing'], r.inputs['Value']); l.new(r.outputs['Result'], mix.inputs['Fac'])
    l.new(t.outputs[0], mix.inputs[1]); l.new(p.outputs[0], mix.inputs[2])
    l.new(mix.outputs[0], n['Material Output'].inputs['Surface'])
    return m

TEA, CREAM, COCOA = '#D9A273', '#FFF1DC', '#4A2C23'
M = {k: clay(k, c) for k, c in dict(tea=TEA, cream=CREAM, cocoa=COCOA, yolk='#F2B632', tomato='#E4572E', green='#5FA777', pink='#F29CA3', blue='#5B8DB8').items()}
M['leaf'] = clay('leaf', '#8CC56B', .4, .12, .2)
M['jelly'] = jelly()
M['rice'] = clay('rice', '#FFF6E6', .42, .15, 0)
M['pork'] = clay('pork', '#7A3A1C', .2, .08, .2)
M['fat'] = clay('fat', '#C98A55', .2, .15, .2)
M['sauce'] = clay('sauce', '#4E2412', .16, .05, .1)
M['egg'] = clay('egg', '#B9783F', .3, .12, .2)
M['pickle'] = clay('pickle', '#F6C21C', .35, .15, .25)

def col(name):
    c = bpy.data.collections.new(name); S.collection.children.link(c); return c
MACH, FOOD = col('machine'), col('food')
def add(me, name, mats, c, loc=(0, 0, 0), rot=(0, 0, 0)):
    o = bpy.data.objects.new(name, me); c.objects.link(o)
    o.location, o.rotation_euler = loc, rot
    for m in (mats if isinstance(mats, list) else [mats]): me.materials.append(m)
    for p in me.polygons: p.use_smooth = True
    return o
def wobble(o, amt, size=.9):
    t = bpy.data.textures.new('w', 'CLOUDS'); t.noise_scale = size; t.noise_depth = 1
    d = o.modifiers.new('wobble', 'DISPLACE'); d.texture = t; d.strength = amt; d.texture_coords = 'GLOBAL'; d.mid_level = .5
    return o
def box(name, size, r, mat, c, loc, rot=(0, 0, 0), wob=.06, seg=10):
    """圓角方塊：把球的頂點夾到內框，再往外推半徑"""
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=seg*8, v_segments=seg*4, radius=1)
    h = [max(s/2-r, 0) for s in size]
    for v in bm.verts:
        n = v.co.normalized()
        v.co = Vector(math.copysign(h[i], n[i])*min(1, abs(n[i])*9) + n[i]*r for i in range(3))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = add(me, name, mat, c, loc, rot)
    return wobble(o, wob) if wob else o
def ball(name, r, mats, c, loc, scale=(1, 1, 1), rot=(0, 0, 0), wob=0):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=48, v_segments=24, radius=r)
    if isinstance(mats, list):
        for f in bm.faces: f.material_index = 0 if f.calc_center_median().z > 0 else 1
    for v in bm.verts: v.co = Vector(a*b for a, b in zip(v.co, scale))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = add(me, name, mats, c, loc, rot)
    return wobble(o, wob, .5) if wob else o
def ring(name, R, r, mat, c, loc, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=72, minor_segments=16)
    o = bpy.context.object; me = o.data.copy(); bpy.data.objects.remove(o)
    return add(me, name, mat, c, loc, rot)
def tube(name, pts, r, mat, c):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = 6; cu.use_fill_caps = True
    s = cu.splines.new('BEZIER'); s.bezier_points.add(len(pts)-1)
    for b, p in zip(s.bezier_points, pts): b.co = p; b.handle_left_type = b.handle_right_type = 'AUTO'
    o = bpy.data.objects.new(name, cu); c.objects.link(o); cu.materials.append(mat); return o
def lathe(name, prof, mat, c, loc):
    bm = bmesh.new(); N = 96
    rows = [[bm.verts.new((r*math.cos(a), r*math.sin(a), z)) for a in (2*math.pi*i/N for i in range(N))] for r, z in prof]
    for A, B in zip(rows, rows[1:]):
        for i in range(N): bm.faces.new((A[i], A[(i+1) % N], B[(i+1) % N], B[i]))
    bm.faces.new(rows[0][::-1]); bm.faces.new(rows[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    return add(me, name, mat, c, loc)
def capsule(name, color, c, loc, rot, r):
    e = bpy.data.objects.new(name, None); c.objects.link(e); e.location, e.rotation_euler = loc, rot
    for o in (ball(name+'_shell', r, [M['cream'], M[color]], c, (0, 0, 0)), ring(name+'_seam', r*.985, r*.06, M['cream'], c, (0, 0, 0))): o.parent = e

def rr(w, h, r, k=8):
    out = []
    for cx, cz, a0 in ((w-r, h-r, 0), (-w+r, h-r, 90), (-w+r, -h+r, 180), (w-r, -h+r, 270)):
        out += [(cx+r*math.cos(math.radians(a0+90*i/k)), cz+r*math.sin(math.radians(a0+90*i/k))) for i in range(k+1)]
    return out
# ---------- 扭蛋機 ----------
body = box('body', (2.75, 2.0, 2.15), .52, M['tea'], MACH, (0, 0, 1.28), (0, 0, .015), 0, 26)
for v in body.data.vertices:                                      # 上窄下寬的胖梨形
    t = v.co.z/1.075
    v.co.x *= 1.1-.1*t-.14*t*t; v.co.y *= 1.05-.04*t-.07*t*t
cut = box('cut', (1.04, .9, 1.2), .24, M['cocoa'], MACH, (.6, -1.0, 1.2), wob=0)
b = body.modifiers.new('hole', 'BOOLEAN'); b.object = cut; b.solver = 'EXACT'
cut.hide_render = True
body.data.materials.append(M['cocoa'])
wobble(body, .05)
for x, y in ((-.8, -.5), (.8, -.5), (-.8, .5), (.8, .5)): ball('foot', .37, M['cocoa'], MACH, (x, y, .15), (1.1, 1, .5), wob=.04)
box('collar', (2.66, 2.0, .36), .18, M['cream'], MACH, (0, 0, 2.4), (0, 0, -.02), .05)
box('globe', (2.5, 1.86, 2.1), .9, M['jelly'], MACH, (0, 0, 3.4), wob=0, seg=14)
box('cap', (1.35, 1.0, .34), .16, M['cream'], MACH, (.02, 0, 4.42), (0, .02, .03), .05)
ball('cap_knob', .19, M['tea'], MACH, (.02, 0, 4.66), (1.15, 1, .8), wob=.03)
# 罩子的白色粗邊
g = tube('globe_frame', [(x, -.92, 3.42+z) for x, z in rr(1.02, .84, .72)], .085, M['cream'], MACH); g.data.splines[0].use_cyclic_u = True
# 擋板與外框
box('chute_back', (1.0, .1, 1.1), .05, M['cocoa'], MACH, (.6, -.6, 1.2), wob=0)
f = tube('chute_frame', [(.6+x, -1.05, 1.2+z) for x, z in rr(.53, .61, .24)], .075, M['cream'], MACH); f.data.splines[0].use_cyclic_u = True
# 擋板：上緣鉸鏈，往外翹 60 度
ft = math.radians(30); fd = Vector((0, -math.cos(ft), -math.sin(ft))); fh = Vector((.6, -1.08, 1.76))
box('flap', (.86, .46, .09), .045, M['tea'], MACH, fh+fd*.23, (ft, 0, 0), .015)
box('flap_lip', (.92, .13, .13), .06, M['cream'], MACH, fh+fd*.46, (ft, 0, 0), .015)
capsule('won', 'tomato', MACH, (.6, -1.0, .97), (-.5, .35, .3), .33)
# 把手
ring_rot = (math.radians(90), 0, 0)
ball('knob', .58, M['cream'], MACH, (-.66, -1.07, 1.3), (1, 1, .34), ring_rot, .03)
ring('knob_groove', .47, .035, M['tea'], MACH, (-.66, -1.18, 1.3), ring_rot)
box('knob_bar', (.84, .3, .27), .13, M['cocoa'], MACH, (-.66, -1.33, 1.3), (0, math.radians(-16), 0), .03)
# 蛋
cs = ['yolk', 'tomato', 'green', 'pink', 'blue']; k = 0
for row, (z, xs) in enumerate(((2.87, (-.56, .02, .58)), (3.36, (-.32, .28)), (3.74, (-.02,)))):
    for y in (-.34, .4):
        for x in xs:
            if row == 2 and y > 0: continue
            capsule('cap%d' % k, cs[(k*2+row) % 5], MACH, (x+random.uniform(-.05, .05), y, z), (random.uniform(-.75, -.2), random.uniform(-.45, .45), random.uniform(-.5, .5)), .31); k += 1

# ---------- 滷肉飯 ----------
prof = [(.62, 0), (.66, .05), (.64, .14), (.85, .26), (1.12, .52), (1.3, .86), (1.36, 1.1), (1.34, 1.17), (1.27, 1.17), (1.22, 1.08), (1.1, .8), (.8, .55), (.1, .5)]
bowl = lathe('bowl', prof, M['tomato'], FOOD, (0, 0, 0))
sub = bowl.modifiers.new('s', 'SUBSURF'); sub.levels = sub.render_levels = 2
wobble(bowl, .05)
ring('bowl_rim', 1.315, .075, M['cream'], FOOD, (0, 0, 1.15))
ball('rice_base', 1.2, M['rice'], FOOD, (0, 0, 1.0), (1, 1, .42))
def dome(x, y, k=1.0): return 1.0 + .5*math.sqrt(max(0, 1-(x*x+y*y)/1.48))*k
bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=10, radius=1)
for v in bm.verts: v.co = Vector((v.co.x*.115, v.co.y*.05, v.co.z*.05))
grain = bpy.data.meshes.new('grain'); bm.to_mesh(grain); bm.free(); grain.materials.append(M['rice'])
for p in grain.polygons: p.use_smooth = True
for i in range(620):
    r, a = 1.17*math.sqrt(random.random()), random.uniform(0, 6.283)
    x, y = r*math.cos(a), r*math.sin(a)
    o = bpy.data.objects.new('grain', grain); FOOD.objects.link(o); o.location = (x, y, dome(x, y)+random.uniform(-.02, .03))
    o.rotation_euler = (random.uniform(-.4, .4), random.uniform(-.5, .5), random.uniform(0, 6.283))
ball('sauce', .9, M['sauce'], FOOD, (-.1, -.02, 1.41), (1, .92, .2), wob=.16)
for i in range(130):
    r, a = .86*math.sqrt(random.random()), random.uniform(0, 6.283)
    x, y = -.1+r*math.cos(a), -.02+.92*r*math.sin(a)
    if (x-.66)**2+(y+.2)**2 < .2 or (x+.7)**2+(y+.62)**2 < .2: continue
    s = random.uniform(.13, .2)
    box('pork', (s*1.3, s, s*.85), s*.3, M['fat' if random.random() < .24 else 'pork'], FOOD, (x, y, 1.43+.19*math.sqrt(max(0, 1-r*r/.8))+random.uniform(0, .04)),
        [random.uniform(-.5, .5), random.uniform(-.5, .5), random.uniform(0, 6)], .0, 4)
# 半顆滷蛋、醃黃蘿蔔、蔥花
eg = Euler((math.radians(-42), math.radians(12), math.radians(14)))
egg_c = Vector((.66, -.2, 1.62))
ball('egg_out', .4, M['egg'], FOOD, egg_c, (1, .34, 1.12), eg)
up = eg.to_matrix() @ Vector((0, -1, 0))
ball('egg_white', .34, M['cream'], FOOD, egg_c+up*.085, (1, .2, 1.12), eg)
ball('egg_yolk', .2, M['yolk'], FOOD, egg_c+up*.125, (1, .3, 1), eg)
for x, y, z, rz in ((-.84, -.42, 1.5, -.75), (-.62, -.7, 1.46, -.35)):
    # 半月形厚片：小半圓外擴一圈，尖角和邊緣都是圓的
    bm = bmesh.new(); rows = []
    for j in range(17):
        t = math.pi*(j/16-.5); rho, h = .04+.05*math.cos(t), math.copysign(.03, t)+.05*math.sin(t)
        P = [((.285+rho)*math.cos(a), (.285+rho)*math.sin(a)) for a in (math.pi*i/40 for i in range(41))]
        P += [(sx*.285+rho*math.cos(a), rho*math.sin(a)) for sx, a0 in ((-1, math.pi), (1, 1.5*math.pi)) for a in (a0+math.pi/2*i/12 for i in range(1, 13)) if a < 2*math.pi-.01]
        rows.append([bm.verts.new((px, py, h)) for px, py in P])
    for A, B in zip(rows, rows[1:]):
        for i in range(len(A)): bm.faces.new((A[i], A[(i+1) % len(A)], B[(i+1) % len(A)], B[i]))
    bm.faces.new(rows[0][::-1]); bm.faces.new(rows[-1])
    me = bpy.data.meshes.new('pickle'); bm.to_mesh(me); bm.free()
    e = Euler((.75, -.1, rz)); back = e.to_matrix() @ Vector((0, 0, -.1 if rz < -.5 else 0))   # 後片往後退，免得穿過前片
    add(me, 'pickle', M['pickle'], FOOD, Vector((x, y, z))+back, e)
for i in range(22):
    r, a = .55*math.sqrt(random.random()), random.uniform(0, 6.283); k = random.uniform(.8, 1.25)
    o = lathe('scallion', [(.05, -.06), (.07, -.045), (.07, .045), (.055, .06), (.035, .06), (.03, .01)], M['leaf' if i % 3 == 0 else 'green'], FOOD,
              (-.2+r*math.cos(a), r*math.sin(a), 1.56+.19*math.sqrt(1-r*r/.8)))
    o.scale = (k, k, k*random.uniform(.7, 1.4)); o.rotation_euler = (random.uniform(-1.2, 1.2), random.uniform(-1.2, 1.2), 0)
# 食物一律不加表情（使用者決定）

# ---------- 光、鏡頭、算圖 ----------
bpy.ops.mesh.primitive_plane_add(size=60); floor = bpy.context.object; floor.is_shadow_catcher = True
def area(loc, target, size, power, color):
    L = bpy.data.lights.new('L', 'AREA'); L.size, L.energy, L.color = size, power, color
    o = bpy.data.objects.new('L', L); S.collection.objects.link(o); o.location = loc
    o.rotation_euler = (Vector(target)-Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
T = (0, 0, 2)
area((-6, -7, 9), T, 6, 730, (1, .95, .88)); area((8, -5, 4), T, 6, 210, (1, .93, .9)); area((3, 8, 8), T, 4, 430, (1, .97, .92))
w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs[0].default_value = (1, .95, .9, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .36
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); S.collection.objects.link(cam); S.camera = cam; cam.data.lens = 90
S.render.engine = 'CYCLES'; S.cycles.use_adaptive_sampling = False; S.cycles.samples = 1200 if FINAL else 96; S.cycles.use_denoising = True; S.cycles.transparent_max_bounces = 24
pr = bpy.context.preferences.addons['cycles'].preferences
for kind in ('OPTIX', 'CUDA'):
    try:
        pr.compute_device_type = kind; pr.get_devices()
        for d in pr.devices: d.use = d.type == kind
        if any(d.use for d in pr.devices): S.cycles.device = 'GPU'; print('DEVICE', kind); break
    except Exception as e: print(e)
S.render.film_transparent = True; S.view_settings.view_transform = 'Standard'
S.render.image_settings.file_format = 'PNG'; S.render.image_settings.color_mode = 'RGBA'
def shot(name, show, target, dist, pitch, yaw, res):
    for c in (MACH, FOOD): c.hide_render = c is not show
    p, y = math.radians(pitch), math.radians(yaw)
    cam.location = Vector(target)+dist*Vector((math.sin(y)*math.cos(p), -math.cos(y)*math.cos(p), math.sin(p)))
    cam.rotation_euler = (Vector(target)-cam.location).to_track_quat('-Z', 'Y').to_euler()
    k = 1 if FINAL else .5
    S.render.resolution_x, S.render.resolution_y = int(res[0]*k), int(res[1]*k)
    # 物件和影子分兩層：先只算物件，再連地板一起算
    for layer, hidden in (('object', True), ('shadow', False)):
        floor.hide_render = hidden
        S.cycles.samples = (1200 if hidden else 300) if FINAL else 96
        S.render.filepath = os.path.join(os.environ['DRAFT'], f'{name}_{layer}.png'); bpy.ops.render.render(write_still=True)
shot('machine', MACH, (0, 0, 2.4), 17.5, 12, 0, (1200, 1500))
shot('luroufan', FOOD, (0, 0, .95), 11.5, 25, 0, (1200, 1200))
if FINAL:
    for c in (MACH, FOOD): c.hide_render = False
    FOOD.hide_viewport = False
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'clay_sample.blend'), compress=True)
