"""三種食物打樣：blender -b --factory-startup -P art/foods_sample.py -- draft|final
材質、造型工具和燈光沿用 clay_sample.py；食物一律不加表情（使用者決定）。"""
import os
_src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'clay_sample.py'), encoding='utf-8').read()
_tools, _rest = _src.split('# ---------- 扭蛋機 ----------')
_light = _rest[_rest.index('# ---------- 光、鏡頭、算圖'):_rest.index("shot('machine'")]
exec(_tools)
for k, c, r in (('indigo', '#5B8DB8', .5), ('broth', '#E3A65A', .18), ('noodle', '#F3D88C', .35), ('chashu', '#E7B49A', .3), ('crust', '#8C4A2A', .3),
                ('nori', '#2F3A2C', .45), ('menma', '#C79A55', .35), ('steel', '#C9C2B8', .3), ('soup', '#EBCB9E', .18), ('cabbage', '#D6E8A8', .45),
                ('pork', '#EDB3A8', .35), ('ball', '#C8B5A0', .4), ('tofu_skin', '#E2B66E', .35), ('leaf', '#5E9A4E', .45), ('celadon', '#A9CF8F', .5),
                ('tofu', '#F6EBD3', .4), ('shroom', '#6E4A32', .35), ('corn', '#EFCB5C', .35), ('stem', '#F1F3DA', .45)):
    M[k] = clay(k, c, r, .1, .2)
egg_m = clay('egg', '#B9783F', .3, .12, .2); rice_m = clay('rice', '#FFF6E6', .42, .15, 0); yolk_m = M['yolk']
def coll(name):
    c = col(name); return c
def grains(c, n, R, h, z0, w=1):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=12, v_segments=8, radius=1)
    for v in bm.verts: v.co = Vector((v.co.x*.115, v.co.y*.05, v.co.z*.05))
    g = bpy.data.meshes.new('grain'); bm.to_mesh(g); bm.free(); g.materials.append(rice_m)
    for p in g.polygons: p.use_smooth = True
    for i in range(n):
        r, a = R*math.sqrt(random.random()), random.uniform(0, 6.283); x, y = r*math.cos(a), r*math.sin(a)
        o = bpy.data.objects.new('grain', g); c.objects.link(o); o.location = (x, y, z0+h*math.sqrt(max(0, 1-(x*x+y*y)/R/R)))
        o.rotation_euler = (random.uniform(-.4, .4), random.uniform(-.5, .5), random.uniform(0, 6.283))
def half_egg(c, loc, eul, s=1):
    eg = Euler(eul); up = eg.to_matrix() @ Vector((0, -1, 0)); C = Vector(loc)
    ball('egg_out', .4*s, egg_m, c, C, (1, .34, 1.12), eg)
    ball('egg_white', .34*s, M['cream'], c, C+up*.085*s, (1, .2, 1.12), eg)
    ball('egg_yolk', .2*s, yolk_m, c, C+up*.125*s, (1, .3, 1), eg)
def roll(c, loc, rot, r, L, inner, outer):                    # 捲起來的肉片：圓柱加一圈外皮
    o = lathe('roll', [(.01, -L/2), (r*.85, -L/2), (r, -L/2+.03), (r, L/2-.03), (r*.85, L/2), (.01, L/2)], M[outer], c, loc); o.rotation_euler = rot
    i = lathe('roll_in', [(.01, -L/2-.01), (r*.75, -L/2-.01), (r*.75, L/2+.01), (.01, L/2+.01)], M[inner], c, (0, 0, 0)); i.parent = o
def scallions(c, n, R, z, cx=0):
    for i in range(n):
        r, a = R*math.sqrt(random.random()), random.uniform(0, 6.283); k = random.uniform(.8, 1.2)
        o = lathe('scallion', [(.05, -.06), (.07, -.045), (.07, .045), (.055, .06), (.035, .06), (.03, .01)], M['green'], c, (cx+r*math.cos(a), r*math.sin(a), z))
        o.scale = (k, k, k); o.rotation_euler = (random.uniform(-1.2, 1.2), random.uniform(-1.2, 1.2), 0)

# ---------- 拉麵：藍色深碗 ----------
R_ = coll('ramen')
b = lathe('bowl', [(.6, 0), (.66, .06), (.62, .16), (.95, .34), (1.25, .7), (1.4, 1.08), (1.45, 1.3), (1.42, 1.36), (1.34, 1.36), (1.3, 1.22), (1.16, .86), (.8, .55), (.1, .5)], M['indigo'], R_, (0, 0, 0))
sub = b.modifiers.new('s', 'SUBSURF'); sub.levels = sub.render_levels = 2; wobble(b, .05)
ring('rim', 1.41, .075, M['cream'], R_, (0, 0, 1.33))
ball('broth', 1.33, M['broth'], R_, (0, 0, 1.12), (1, 1, .1), wob=.02)
for i in range(11):                                             # 波浪麵條在湯面堆成一團，露出來才認得是麵
    y = -.2+i*.075; h = .17*math.sqrt(max(0, 1-((i-5)/6)**2))
    pts = [(-.95+t*.2, y+.045*math.sin(t*2.3+i), 1.17+h*math.sin(math.pi*t/8)+.035*math.sin(t*3.1+i*.9)) for t in range(9)]
    tube('noodle', pts, .05, M['noodle'], R_)
for j, (x, y, rz) in enumerate(((.42, .38, .4), (.7, .05, -.2))):
    roll(R_, (x, y, 1.27), (math.radians(78), 0, rz), .36, .1, 'chashu', 'crust')
half_egg(R_, (-.2, -.78, 1.36), (math.radians(-40), math.radians(10), math.radians(-20)), .95)
box('nori', (.62, .05, .78), .03, M['nori'], R_, (-.35, .78, 1.5), (math.radians(-14), 0, math.radians(8)), .01)
for i in range(4): box('menma', (.32, .09, .07), .03, M['menma'], R_, (.45+i*.05, -.62+i*.09, 1.22), (0, 0, .5+i*.25), .01)
scallions(R_, 14, .26, 1.24, .35)

# ---------- 火鍋：灰色雙耳鍋 ----------
H = coll('hotpot')
p = lathe('pot', [(.1, 0), (1.05, 0), (1.18, .08), (1.24, .3), (1.26, .9), (1.32, .97), (1.3, 1.02), (1.2, 1.0), (1.17, .92), (1.15, .3), (1.0, .18), (.1, .18)], M['steel'], H, (0, 0, 0))
sub = p.modifiers.new('s', 'SUBSURF'); sub.levels = sub.render_levels = 1; wobble(p, .04)
for s in (-1, 1): ring('handle', .2, .07, M['steel'], H, (s*1.38, 0, .82), (0, 0, 0)).scale = (1, 1.4, 1)
ball('soup', 1.17, M['soup'], H, (0, 0, .84), (1, 1, .08), wob=.02)
for x, y, rz in ((-.5, .42, .3), (-.72, -.05, 1.1)):
    o = ball('cabbage', .46, M['cabbage'], H, (x, y, .98), (1, .78, .1), (math.radians(28), 0, rz), .1)
    box('cabbage_rib', (.5, .16, .08), .04, M['stem'], H, (x+.12*math.cos(rz), y+.12*math.sin(rz), 1.02), (math.radians(20), 0, rz), .01)
for x, y, rz in ((.45, .5, .5), (.72, .12, -.2)): roll(H, (x, y, 1.0), (math.radians(78), 0, rz), .23, .4, 'cream', 'pork')
for x, y in ((.12, -.3), (-.3, -.55)): ball('meatball', .19, M['ball'], H, (x, y, .98), wob=.02)
cu = lathe('corn', [(.01, -.22), (.16, -.22), (.18, -.15), (.18, .15), (.16, .22), (.01, .22)], M['corn'], H, (-.62, -.32, 1.0)); cu.rotation_euler = (math.radians(70), 0, .6)
box('tofu_skin', (.5, .3, .1), .05, M['tofu_skin'], H, (.1, .3, 1.03), (math.radians(14), 0, .3), .02)
half_egg(H, (.6, -.12, 1.08), (math.radians(-55), 0, math.radians(-30)), .55)
for x, y, rz in ((-.08, .12, 1.0),): ball('crown_daisy', .26, M['leaf'], H, (x, y, 1.01), (1, .45, .18), (0, 0, rz), .06)
for x, z, r in ((-.2, 1.55, .2), (.05, 1.85, .16), (-.12, 2.15, .12)): ball('steam', r, clay('steam', '#FFFBF4', .7, .3, .2), H, (x, -.1, z), wob=.04)

# ---------- 蔬食：淺綠寬碗，不放蔥 ----------
V = coll('veg')
v = lathe('bowl', [(.5, 0), (.56, .05), (.52, .13), (1.0, .28), (1.4, .6), (1.52, .82), (1.49, .87), (1.41, .85), (1.3, .64), (.95, .4), (.1, .36)], M['celadon'], V, (0, 0, 0))
sub = v.modifiers.new('s', 'SUBSURF'); sub.levels = sub.render_levels = 2; wobble(v, .05)
ring('rim', 1.5, .07, M['cream'], V, (0, 0, .85))
ball('rice_base', 1.32, rice_m, V, (0, 0, .62), (1, 1, .26)); grains(V, 160, 1.3, .2, .7)
for i, (x, y) in enumerate(((-.55, .2), (-.25, .42), (-.62, -.15))): box('tofu', (.42, .42, .36), .07, M['tofu'], V, (x, y, 1.06), (0, 0, .3*i), .015)
for x, y in ((.15, .45), (.45, .15)):
    ball('shroom_cap', .32, M['shroom'], V, (x, y, 1.18), (1, 1, .55), (math.radians(30), 0, 0), .02)
for i in range(3): roll(V, (.6+i*.07, -.3+i*.15, 1.02), (0, math.radians(84), .4), .1, .62, 'corn', 'corn')
for x, y, rz in ((-.1, -.55, .2), (.15, -.65, -.3)):
    ball('choy', .36, M['leaf'], V, (x-.12, y, 1.05), (1, .55, .14), (math.radians(25), 0, rz), .05)
    box('choy_stem', (.55, .2, .1), .05, M['stem'], V, (x+.3, y-.1, 1.0), (math.radians(15), 0, rz), .01)
roll(V, (-.1, .05, 1.2), (math.radians(80), 0, -.6), .17, .45, 'cream', 'tofu_skin')
for x, y in ((.8, .45), (1.0, .12)): lathe('tomato', [(.01, -.05), (.3, -.05), (.32, 0), (.3, .05), (.01, .05)], M['tomato'], V, (x, y, 1.0)).rotation_euler = (math.radians(35), 0, 0)

exec(_light)
FOOD, MACH = R_, H                                              # shot() 只認這兩個名字，下面自己切換
cols = {'ramen': R_, 'hotpot': H, 'veg': V}
def snap(name, z):
    for n, c in cols.items(): c.hide_render = n != name
    p, y = math.radians(25), 0
    cam.location = Vector((0, 0, z))+11.5*Vector((0, -math.cos(p), math.sin(p)))
    cam.rotation_euler = (Vector((0, 0, z))-cam.location).to_track_quat('-Z', 'Y').to_euler()
    k = 1 if FINAL else .5; S.render.resolution_x = S.render.resolution_y = int(1200*k)
    for layer, hidden in (('object', True), ('shadow', False)):
        floor.hide_render = hidden; S.cycles.samples = (1200 if hidden else 300) if FINAL else 64
        S.render.filepath = os.path.join(os.environ['DRAFT'], f'{name}_{layer}.png'); bpy.ops.render.render(write_still=True)
snap('ramen', 1.0); snap('hotpot', .9); snap('veg', .75)
if FINAL:
    for c in cols.values(): c.hide_render = False
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'foods_sample.blend'), compress=True)
