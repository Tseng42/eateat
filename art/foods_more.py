"""其餘 16 種食物：blender -b --factory-startup -P art/foods_more.py -- draft|final [名字...]
工具、材質、燈光沿用 clay_sample.py 和 foods_sample.py；一律不加表情、不放餐具（使用者決定）。
輸出 {DRAFT}/{名字}_object.png（final 另有 _shadow.png）。"""
import os
_here = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(_here, 'clay_sample.py'), encoding='utf-8').read()
_tools, _rest = _src.split('# ---------- 扭蛋機 ----------')
_light = _rest[_rest.index('# ---------- 光、鏡頭、算圖'):_rest.index("shot('machine'")]
exec(_tools)
_fs = open(os.path.join(_here, 'foods_sample.py'), encoding='utf-8').read()
exec(_fs[_fs.index('for k, c, r in'):_fs.index('# ---------- 拉麵')])      # 前 4 種用過的材質和小工具

def mat(k, c, r=.4, sss=.1, bump=.2):
    if k not in M: M[k] = clay(k, c, r, sss, bump)
    return M[k]
for k, c, r in (('kraft', '#C9A06A', .6), ('bing', '#E2B470', .5), ('bing_top', '#C9873E', .45), ('youtiao', '#D69A3C', .35), ('white', '#FBF6EC', .35),
                ('milk', '#F3EAD6', .2), ('bun', '#E3A65A', .45), ('ham', '#F0A3A0', .35), ('eggwhite', '#FFF8EC', .3), ('tea_cup', '#CFA177', .3),
                ('purple', '#6B3F5E', .5), ('floss', '#B07A44', .6), ('wrap', '#F4EEE4', .25), ('porridge', '#EFE3C8', .25), ('sliced', '#D9A595', .35),
                ('scallop', '#B77834', .4), ('celery', '#7DBE4E', .4), ('toast', '#F2D9A6', .5), ('toast_crust', '#C98A45', .45), ('sausage', '#B0553A', .25),
                ('crepe', '#E8C27A', .4), ('egg_layer', '#F3C84A', .35), ('soy', '#3E2014', .12), ('box_wood', '#C99A64', .55), ('cutlet', '#8A4A22', .5),
                ('dried_tofu', '#7A4E2E', .35), ('mince', '#6E3A1C', .3), ('sprout', '#F5F0DC', .35), ('red_broth', '#6E3A1E', .07), ('beef', '#6B3820', .3),
                ('suancai', '#A7A84A', .4), ('lacquer', '#7A1E1E', .2), ('lacquer_rim', '#2B1A16', .25), ('gyu', '#9A6440', .3), ('onion', '#EFE0C0', .3),
                ('ginger_red', '#E0476A', .3), ('wood', '#A9764A', .55), ('stone', '#33302D', .7), ('carrot', '#E8833A', .4), ('spinach', '#3F7A34', .45),
                ('zucchini', '#B7CF7A', .4), ('gochu', '#C2311C', .25), ('pho_bowl', '#EADBC0', .4), ('pho_rim', '#8C5A3A', .4), ('clear_broth', '#E8C890', .1),
                ('rare', '#E2958A', .3), ('basil', '#3F8A3C', .4), ('lime', '#8CC63F', .35), ('lime_in', '#D9EFA0', .35), ('chili', '#D8301E', .3),
                ('sauce3', '#7A3E1A', .1), ('chicken3', '#8A4520', .15), ('garlic', '#F3E2B8', .35), ('ginger', '#E8C98A', .4), ('grill', '#9C7F66', .6),
                ('grill_dark', '#4A3F38', .5), ('coal', '#E2572B', .5), ('mesh', '#5A5550', .35), ('kalbi', '#B5584A', .3), ('fat_w', '#F4E4D8', .35),
                ('pepper', '#4E9A3A', .3), ('dry_noodle', '#D9B271', .35), ('choy2', '#4F8F3E', .4), ('spaghetti', '#F0C76A', .3), ('tomato_sauce', '#C8381E', .2), ('parm', '#FFF3D0', .5), ('lid', '#F3E3C8', .4)):
    mat(k, c, r)
steam_m = clay('steam', '#FFFBF4', .7, .3, .2)

def coll(name): return col(name)
def grains_at(c, n, cx, cy, R, h, z0, m=None, sx=1, sy=1):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=12, v_segments=8, radius=1)
    for v in bm.verts: v.co = Vector((v.co.x*.115, v.co.y*.05, v.co.z*.05))
    g = bpy.data.meshes.new('grain'); bm.to_mesh(g); bm.free(); g.materials.append(m or rice_m)
    for p in g.polygons: p.use_smooth = True
    for i in range(n):
        r, a = R*math.sqrt(random.random()), random.uniform(0, 6.283); x, y = r*math.cos(a), r*math.sin(a)
        o = bpy.data.objects.new('grain', g); c.objects.link(o)
        o.location = (cx+x*sx, cy+y*sy, z0+h*math.sqrt(max(0, 1-(x*x+y*y)/R/R)))
        o.rotation_euler = (random.uniform(-.4, .4), random.uniform(-.5, .5), random.uniform(0, 6.283))
RAMEN = [(.6, 0), (.66, .06), (.62, .16), (.95, .34), (1.25, .7), (1.4, 1.08), (1.45, 1.3), (1.42, 1.36), (1.34, 1.36), (1.3, 1.22), (1.16, .86), (.8, .55), (.1, .5)]
def bowl(c, m, sx=1, sz=1, rim=None, loc=(0, 0, 0), prof=RAMEN):
    b = lathe('bowl', [(r*sx, z*sz) for r, z in prof], m, c, loc)
    s = b.modifiers.new('s', 'SUBSURF'); s.levels = s.render_levels = 2; wobble(b, .045)
    top = max(z for _, z in prof)*sz; rr_ = max(r for r, _ in prof)*sx
    ring('rim', rr_-.04*sx, .07, rim or m, c, (loc[0], loc[1], loc[2]+top-.02))
    return b
def plate(c, m, R=1.55, loc=(0, 0, 0), sy=1, sx=1):
    k = R/1.55
    p = lathe('plate', [(.01, 0), (.9*k, 0), (.95*k, .05), (1.1*k, .12), (1.5*k, .18), (1.55*k, .22), (1.5*k, .25), (1.08*k, .17), (.9*k, .1), (.01, .1)], m, c, loc)
    p.scale = (sx, sy, 1); s = p.modifiers.new('s', 'SUBSURF'); s.levels = s.render_levels = 1
    return p
def child(e, o): o.parent = e; return o
def leaf(c, m, loc, s=.25, rz=None):
    return ball('leaf', s, m, c, loc, (1, .55, .2), (random.uniform(-.4, .4), random.uniform(-.4, .4), rz if rz is not None else random.uniform(0, 6.28)), .03)
def bits(c, n, m, cx, cy, R, z, size=.05, kind='box'):
    for i in range(n):
        r, a = R*math.sqrt(random.random()), random.uniform(0, 6.283)
        loc = (cx+r*math.cos(a), cy+r*math.sin(a), z+random.uniform(-.01, .02))
        if kind == 'box': box('bit', (size*1.4, size, size*.8), size*.3, m, c, loc, (0, 0, random.uniform(0, 6.28)), 0, 4)
        else: ball('bit', size, m, c, loc, (1, 1, .7))
def strands(c, n, m, cx, cy, R, z, r=.025, L=.35, head=None):
    for i in range(n):
        rr0, a = R*math.sqrt(random.random()), random.uniform(0, 6.283); x, y = cx+rr0*math.cos(a), cy+rr0*math.sin(a); d = random.uniform(0, 6.28)
        p0 = (x, y, z); p2 = (x+L*math.cos(d), y+L*math.sin(d), z+random.uniform(0, .06)); p1 = ((p0[0]+p2[0])/2, (p0[1]+p2[1])/2, z+.06)
        tube('strand', [p0, p1, p2], r, m, c)
        if head: ball('head', r*1.6, head, c, p0, (1, 1, .9))
def rot2(x, y, a): return x*math.cos(a)-y*math.sin(a), x*math.sin(a)+y*math.cos(a)

D = {}
# ---------- 豆漿燒餅：牛皮紙上的燒餅夾油條，旁邊一碗豆漿 ----------
c = D['shaobing'] = coll('shaobing')
box('paper', (2.7, 1.9, .03), .015, M['kraft'], c, (-.1, -.05, .015), (0, 0, .1), 0)
a = .12; cx, cy = -.35, -.2
box('bing_lo', (1.7, .8, .16), .07, M['bing'], c, (cx, cy, .12), (0, 0, a), .03)
for dy in (-.14, .14):
    pts = []
    for i in range(7):
        x = -1.2+i*.37; y = dy+.02*math.sin(i*1.7); X, Y = rot2(x, y, a); pts.append((cx+X, cy+Y, .27+.015*math.sin(i*2.1)))
    tube('youtiao', pts, .13, M['youtiao'], c)
box('bing_hi', (1.72, .82, .2), .09, M['bing_top'], c, (cx, cy, .44), (0, 0, a), .03)
for i in range(46):
    x, y = random.uniform(-.75, .75), random.uniform(-.32, .32); X, Y = rot2(x, y, a)
    ball('sesame', .035, M['cream'], c, (cx+X, cy+Y, .545), (1.5, .8, .5), (0, 0, random.uniform(0, 3.14)))
bowl(c, M['white'], .42, .42, M['blue'], (1.05, .62, 0))
ball('soymilk', .55, M['milk'], c, (1.05, .62, .48), (1, 1, .08))

# ---------- 西式早餐：台式漢堡＋封膜奶茶 ----------
c = D['western'] = coll('western')
X0, Y0 = -.35, -.1
lathe('bun_lo', [(.01, 0), (.62, 0), (.7, .05), (.73, .18), (.7, .22), (.01, .22)], M['bun'], c, (X0, Y0, 0))
ball('lettuce', .82, M['leaf'], c, (X0, Y0, .27), (1, 1, .06), wob=.1)
ball('ham', .75, M['ham'], c, (X0, Y0, .33), (1, 1, .05))
ball('egg_w', .8, M['eggwhite'], c, (X0+.05, Y0-.03, .39), (1, 1, .05), wob=.08)
ball('egg_y', .26, M['yolk'], c, (X0+.1, Y0-.55, .41), (1, 1, .3))
lathe('bun_hi', [(.01, 0), (.74, 0), (.77, .07), (.7, .28), (.48, .43), (.01, .48)], M['bun'], c, (X0, Y0, .43))
lathe('cup', [(.01, 0), (.36, 0), (.38, .03), (.5, 1.25), (.47, 1.27), (.01, 1.27)], M['tea_cup'], c, (.95, .55, 0))
ring('cup_rim', .49, .035, M['white'], c, (.95, .55, 1.27))
tube('straw', [(1.0, .58, 1.0), (1.06, .6, 1.5), (1.16, .64, 1.95)], .05, M['pink'], c)

# ---------- 飯糰：紫米飯糰，切口看得到油條和肉鬆，右半包著袋子 ----------
c = D['fantuan'] = coll('fantuan')
e = bpy.data.objects.new('fantuan', None); c.objects.link(e); e.location = (0, 0, .56); e.rotation_euler = (0, 0, 1.05)
lg = child(e, lathe('log', [(.01, -1.0), (.42, -1.0), (.5, -.93), (.55, -.6), (.56, 0), (.55, .6), (.45, .95), (.01, 1.05)], M['purple'], c, (0, 0, 0)))
lg.rotation_euler = (0, math.pi/2, 0); wobble(lg, .03)
ys = child(e, lathe('yt_face', [(.01, 0), (.2, 0), (.2, .02), (.01, .02)], M['youtiao'], c, (-1.01, 0, -.02))); ys.rotation_euler = (0, -math.pi/2, 0)
for i in range(16):
    a = i/16*6.283; child(e, ball('floss', .07, M['floss'], c, (-1.0, .32*math.cos(a), .32*math.sin(a)-.02), (.5, 1, 1), wob=.02))
for i in range(30):
    a = random.uniform(0, 6.283); r = random.uniform(.38, .5)
    child(e, ball('rice_dot', .028, rice_m, c, (-1.0, r*math.cos(a), r*math.sin(a)), (.4, 1.6, .9)))
wr = child(e, lathe('wrap', [(.01, .35), (.59, .35), (.6, .65), (.5, .97), (.01, 1.09)], M['wrap'], c, (0, 0, 0))); wr.rotation_euler = (0, math.pi/2, 0); wobble(wr, .07, .4)
child(e, ring('wrap_edge', .585, .035, M['wrap'], c, (.35, 0, 0), (0, math.pi/2, 0)))

# ---------- 鹹粥：白碗藍邊，肉片、香菇、油蔥、芹菜 ----------
c = D['zhou'] = coll('zhou')
bowl(c, M['white'], .95, .95, M['blue'])
ball('porridge', 1.27, M['porridge'], c, (0, 0, 1.03), (1, 1, .08), wob=.02)
grains_at(c, 80, 0, 0, 1.15, .05, 1.08)
for i in range(5):
    a = i*1.26+.3; box('pork_slice', (.48, .32, .06), .03, M['sliced'], c, (.55*math.cos(a), .55*math.sin(a), 1.14), (.15, .1, a), .01)
for i in range(5):
    a = i*1.26+.9; box('shiitake', (.4, .14, .08), .05, M['shroom'], c, (.62*math.cos(a), .6*math.sin(a), 1.13), (0, 0, a+1), .01)
bits(c, 26, M['scallop'], 0, 0, .7, 1.14, .035, 'ball'); bits(c, 42, M['celery'], 0, 0, .85, 1.15, .07)

# ---------- 早午餐：橢圓盤，荷包蛋、吐司、香腸、生菜、小番茄 ----------
c = D['brunch'] = coll('brunch')
plate(c, M['white'], 1.3, (0, 0, 0), .82, 1.2)
for (x, y, z, rz) in ((-.7, .25, .2, .25), (-.45, -.1, .34, -.25)):
    box('toast', (.95, .88, .14), .08, M['toast_crust'], c, (x, y, z), (0, 0, rz), .02)
    box('toast_in', (.8, .74, .03), .03, M['toast'], c, (x, y, z+.065), (0, 0, rz), .01)
ball('egg_w', .62, M['eggwhite'], c, (.45, .25, .16), (1.15, 1, .09), wob=.09); ball('egg_y', .25, M['yolk'], c, (.43, .2, .24), (1, 1, .65))
for x, y, rz in ((.4, -.42, .3), (.68, -.25, .15)):
    s = lathe('sausage', [(.01, -.42), (.12, -.41), (.16, -.34), (.16, .34), (.12, .41), (.01, .42)], M['sausage'], c, (x, y, .3)); s.rotation_euler = (math.pi/2, 0, rz+math.pi/2)
for i in range(7): leaf(c, M['leaf'], (-.25+random.uniform(-.25, .25), -.5+random.uniform(-.1, .1), .24+random.uniform(0, .12)), .32)
for x, y in ((-.02, -.6), (-.42, -.62)): ball('cherry', .18, M['tomato'], c, (x, y, .34))

# ---------- 蛋餅：紙盤上一排切段蛋餅，淋醬油膏 ----------
c = D['danbing'] = coll('danbing')
plate(c, M['white'], 1.45, (0, 0, 0), .78, 1.15)
for i in range(5):
    x = -.92+i*.46; y = .12 if i % 2 else -.1
    e = bpy.data.objects.new('piece', None); c.objects.link(e); e.location = (x, y, .38); e.rotation_euler = (math.pi/2, 0, .08*(i-2))
    child(e, lathe('crepe', [(.01, -.2), (.26, -.2), (.3, -.16), (.3, .16), (.26, .2), (.01, .2)], M['crepe'], c, (0, 0, 0)))
    child(e, lathe('egg_face', [(.01, .2), (.25, .2), (.25, .215), (.01, .215)], M['egg_layer'], c, (0, 0, 0)))
    child(e, ring('swirl', .14, .022, M['crepe'], c, (0, 0, .215)))
    bits(c, 4, M['green'], x, y, .14, .67, .045)
    child(e, ring('swirl2', .07, .02, M['crepe'], c, (.03, .02, .216)))
tube('soy', [(-1.15, -.05, .7), (-.7, .1, .72), (-.25, -.08, .71), (.2, .1, .72), (.65, -.06, .71), (1.1, .08, .69)], .04, M['soy'], c)

# ---------- 便當：排骨便當 ----------
c = D['bento'] = coll('bento')
W, Dp, Hh = 2.6, 1.8, .55
box('b_floor', (W, Dp, .1), .04, M['box_wood'], c, (0, 0, .05), wob=0)
for sx in (-1, 1): box('b_wall', (.1, Dp, Hh), .04, M['box_wood'], c, (sx*(W/2-.05), 0, Hh/2), wob=0)
for sy in (-1, 1): box('b_wall', (W, .1, Hh), .04, M['box_wood'], c, (0, sy*(Dp/2-.05), Hh/2), wob=0)
box('rice', (1.45, 1.58, .4), .08, rice_m, c, (-.52, 0, .28), wob=.02); grains_at(c, 120, -.52, 0, .75, .02, .48, sx=.95, sy=1.05)
box('cutlet', (1.3, .95, .13), .08, M['cutlet'], c, (-.48, .02, .58), (.1, -.06, .35), .08)
half_egg(c, (.72, .42, .52), (math.radians(-48), 0, math.radians(10)), .72)
for i in range(5): ball('cabbage', .3, M['cabbage'], c, (.55+random.uniform(-.25, .3), -.38+random.uniform(-.15, .15), .42+random.uniform(0, .08)), (1, .8, .3), (random.uniform(-.4, .4), 0, random.uniform(0, 6)), .05)
box('tofu_skin', (.5, .32, .14), .05, M['tofu_skin'], c, (.22, -.02, .5), (.2, 0, .5), .02)

# ---------- 麵店：乾麵＋一碟黑白切 ----------
c = D['mianguan'] = coll('mianguan')
bowl(c, M['white'], .8, .8, M['tomato'], (-.35, -.05, 0))
ball('noodle_base', 1.0, M['noodle'], c, (-.35, -.05, .9), (1, 1, .15))
ball('noodle_base2', .8, M['dry_noodle'], c, (-.35, -.05, .98), (1, 1, .22))
for i in range(22):
    y = -.72+i*.065; h = .2*math.sqrt(max(0, 1-((i-11)/12)**2))
    pts = [(-.35-.7+t*.175, -.05+y+.03*math.sin(t*2+i), .99+h*math.sin(math.pi*t/8)+.025*math.sin(t*3+i)) for t in range(9)]
    tube('noodle', pts, .038, M['dry_noodle'], c)
bits(c, 30, M['mince'], -.4, .05, .3, 1.2, .06, 'ball')
for x, rz in ((-.75, .3), (-.6, -.2)): ball('choy', .25, M['choy2'], c, (x, -.5, 1.12), (1, .5, .16), (math.radians(20), 0, rz), .04)
strands(c, 8, M['sprout'], -.35, -.05, .6, 1.08, .025, .3, M['yolk'])
scallions(c, 10, .22, 1.2, -.35)
plate(c, M['white'], .78, (1.2, .62, 0))
for i, (x, y) in enumerate(((1.0, .62), (1.22, .45))): box('dougan', (.42, .42, .12), .05, M['dried_tofu'], c, (x, y, .17+i*.05), (0, 0, .3+i*.5), .01)
half_egg(c, (1.4, .7, .32), (math.radians(-50), 0, math.radians(-15)), .55)

# ---------- 牛肉麵：紅燒湯、大塊牛腱、酸菜、小白菜 ----------
c = D['niurou'] = coll('niurou')
bowl(c, M['white'], 1.05, .9)
ball('broth', 1.38, M['red_broth'], c, (0, 0, 1.0), (1, 1, .08), wob=.02)
for i in range(6):
    y = -.5+i*.2; tube('noodle', [(-.9, y, 1.0), (-.3, y+.05, 1.04), (.3, y-.04, 1.0), (.8, y+.03, 1.03)], .045, M['noodle'], c)
for x, y, rz in ((-.42, .3, .3), (.12, .48, 1.1), (.5, .05, .6), (-.05, -.15, -.3)):
    box('beef', (.46, .38, .32), .1, M['beef'], c, (x, y, 1.12), (.1, -.1, rz), .06)
bits(c, 14, M['suancai'], -.55, -.4, .25, 1.12, .07)
for x, y, rz in ((.45, -.55, -.4), (.72, -.25, .2)):
    ball('choy', .3, M['leaf'], c, (x-.1, y, 1.1), (1, .55, .14), (math.radians(25), 0, rz), .05)
    box('choy_stem', (.45, .17, .09), .045, M['stem'], c, (x+.2, y-.08, 1.06), (math.radians(15), 0, rz), .01)
scallions(c, 12, .3, 1.16, -.2)

# ---------- 丼飯：牛丼，深紅漆碗 ----------
c = D['don'] = coll('don')
bowl(c, M['lacquer'], .92, 1.0, M['lacquer_rim'])
ball('rice_base', 1.2, rice_m, c, (0, 0, 1.12), (1, 1, .12))
for i in range(44):
    r, a = 1.0*math.sqrt(random.random()), random.uniform(0, 6.28)
    box('gyu', (.56, .38, .045), .02, M['gyu'], c, (r*math.cos(a)*.95, r*math.sin(a)*.95, 1.24+.2*(1-r)), (random.uniform(-.4, .4), random.uniform(-.3, .3), a), .09)
for i in range(7):
    a0 = random.uniform(0, 6.28); x, y = .55*math.cos(a0)-.1, .55*math.sin(a0)
    tube('onion', [(x-.15, y, 1.3), (x, y+.1, 1.36), (x+.16, y+.02, 1.3)], .035, M['onion'], c)
for i in range(10): box('beni', (.2, .04, .035), .015, M['ginger_red'], c, (.55+random.uniform(-.1, .1), -.5+random.uniform(-.1, .1), 1.32+random.uniform(0, .06)), (0, 0, random.uniform(0, 3)), 0, 4)
scallions(c, 10, .2, 1.46, -.15)

# ---------- 韓式料理：石鍋拌飯 ----------
c = D['bibim'] = coll('bibim')
lathe('board', [(.01, 0), (1.5, 0), (1.55, .05), (1.5, .12), (.01, .12)], M['wood'], c, (0, 0, 0))
pot = lathe('pot', [(.01, .12), (.92, .12), (1.08, .2), (1.24, .5), (1.3, .86), (1.26, .9), (1.17, .87), (1.12, .52), (.95, .36), (.01, .34)], M['stone'], c, (0, 0, 0))
s = pot.modifiers.new('s', 'SUBSURF'); s.levels = s.render_levels = 1; wobble(pot, .03)
ball('rice_base', 1.13, rice_m, c, (0, 0, .76), (1, 1, .1))
cuts = [('carrot', 'box'), ('spinach', 'ball'), ('sprout', 'strand'), ('shroom', 'box'), ('beef', 'ball'), ('zucchini', 'ball')]
for i, (m, kind) in enumerate(cuts):
    a = i/6*6.283+.3; cx, cy = .66*math.cos(a), .66*math.sin(a)
    if kind == 'strand': strands(c, 12, M['sprout'], cx, cy, .18, .86, .025, .26, M['yolk'])
    elif kind == 'box':
        for k in range(12): box(m, (.38, .08, .07), .02, M[m], c, (cx+random.uniform(-.15, .15), cy+random.uniform(-.15, .15), .87+random.uniform(0, .05)), (0, 0, a+random.uniform(-.4, .4)), 0, 4)
    else:
        for k in range(8): ball(m, .13, M[m], c, (cx+random.uniform(-.15, .15), cy+random.uniform(-.15, .15), .88), (1.2, 1, .55), wob=.02)
ball('egg_w', .42, M['eggwhite'], c, (0, 0, .93), (1, 1, .12), wob=.06); ball('egg_y', .19, M['yolk'], c, (0, -.02, .99), (1, 1, .7))
ball('gochu', .13, M['gochu'], c, (.28, .18, .95), (1, 1, .55))

# ---------- 越式河粉：清湯、河粉、生牛肉、九層塔、檸檬角、豆芽 ----------
c = D['pho'] = coll('pho')
PHO = [(.6, 0), (.66, .05), (.62, .14), (1.0, .3), (1.45, .65), (1.6, .95), (1.62, 1.08), (1.58, 1.12), (1.5, 1.1), (1.45, .98), (1.3, .65), (.9, .45), (.1, .42)]
bowl(c, M['pho_bowl'], 1, 1, M['pho_rim'], prof=PHO)
ball('broth', 1.48, M['clear_broth'], c, (0, 0, .94), (1, 1, .06))
for i in range(8):
    y = -.6+i*.17; tube('ricenoodle', [(-1.1, y, .95), (-.4, y+.06, 1.0), (.3, y-.05, .97), (1.0, y+.04, .96)], .045, M['white'], c)
for x, y, rz in ((-.1, -.2, .3), (.3, -.05, -.4), (.05, .25, .9), (-.4, .05, -.1)):
    box('rare', (.58, .36, .035), .015, M['rare'], c, (x, y, 1.02), (.08, -.06, rz), .04)
for i in range(6): leaf(c, M['basil'], (-.65+random.uniform(-.15, .15), .5+random.uniform(-.12, .12), 1.06), .2)
strands(c, 7, M['sprout'], .55, .55, .2, 1.03, .03, .32, M['yolk'])
for i in range(4): ring('chili', .05, .02, M['chili'], c, (.6+random.uniform(-.2, .2), -.45+random.uniform(-.1, .1), 1.03))
ball('lime', .32, M['lime'], c, (1.2, -.85, 1.15), (1, .45, .55), (0, 0, -.6)); ball('lime_in', .28, M['lime_in'], c, (1.17, -.9, 1.16), (1, .38, .5), (0, 0, -.6))

# ---------- 熱炒：三杯雞 ----------
c = D['sanbei'] = coll('sanbei')
plate(c, M['white'], 1.25, (0, 0, 0), .85, 1.15)
ball('sauce', .85, M['sauce3'], c, (0, 0, .12), (1.1, .8, .035))
for i in range(13):
    r, a = .75*math.sqrt(random.random()), random.uniform(0, 6.28)
    box('chicken', (.5, .42, .38), .14, M['chicken3'], c, (r*math.cos(a)*1.1, r*math.sin(a)*.8, .3+.3*(1-r/.75)), (random.uniform(-.5, .5), random.uniform(-.5, .5), a), .05)
for i in range(6): ball('garlic', .1, M['garlic'], c, (random.uniform(-.7, .7), random.uniform(-.45, .45), .5+random.uniform(0, .15)), (1, .7, .7), (0, 0, random.uniform(0, 3)))
for i in range(5): lathe('ginger', [(.01, 0), (.12, 0), (.12, .03), (.01, .03)], M['ginger'], c, (random.uniform(-.6, .6), random.uniform(-.4, .4), .55)).rotation_euler = (random.uniform(-.6, .6), random.uniform(-.6, .6), 0)
for i in range(10): leaf(c, M['basil'], (random.uniform(-.65, .65), random.uniform(-.45, .4), .58+random.uniform(0, .15)), .2)
for i in range(4): ring('chili', .05, .022, M['chili'], c, (random.uniform(-.6, .6), random.uniform(-.4, .4), .62))

# ---------- 燒肉：小炭爐＋烤網 ----------
c = D['yakiniku'] = coll('yakiniku')
g = lathe('grill', [(.01, 0), (1.0, 0), (1.08, .05), (1.12, .3), (1.15, .75), (1.18, .82), (1.12, .86), (1.05, .8), (.01, .8)], M['grill'], c, (0, 0, 0)); wobble(g, .03)
ring('grill_rim', 1.15, .05, M['grill_dark'], c, (0, 0, .85))
ball('coal_bed', 1.0, M['grill_dark'], c, (0, 0, .8), (1, 1, .05))
for i in range(14): ball('coal', .11, M['coal'] if i % 2 else M['grill_dark'], c, (random.uniform(-.7, .7), random.uniform(-.7, .7), .84), (1, 1, .7), wob=.02)
for k in range(-5, 6):
    t = k*.18; h = math.sqrt(max(0, 1.08**2-t*t))
    tube('mesh', [(t, -h, .92), (t, h, .92)], .02, M['mesh'], c); tube('mesh', [(-h, t, .93), (h, t, .93)], .02, M['mesh'], c)
for x, y, rz in ((-.4, .25, .3), (.25, .35, -.2), (-.1, -.3, .1)):
    box('kalbi', (.66, .42, .05), .02, M['kalbi'], c, (x, y, .98), (.03, 0, rz), .04)
    box('fat', (.64, .07, .055), .02, M['fat_w'], c, (x+.17*math.sin(rz), y-.17*math.cos(rz), .985), (.03, 0, rz), .02)
ring('onion_slice', .22, .05, M['onion'], c, (.55, -.35, .97))
ball('pepper', .22, M['pepper'], c, (.6, .05, .98), (1, .6, .25), (0, 0, .4))
for x, z, r in ((-.3, 1.45, .17), (-.15, 1.75, .13)): ball('steam', r, steam_m, c, (x, .1, z), wob=.04)

# ---------- 義大利麵：番茄紅醬，寬邊深盤 ----------
c = D['pasta'] = coll('pasta')
p = lathe('pasta_plate', [(.01, 0), (.7, 0), (.75, .05), (.9, .12), (1.1, .3), (1.6, .38), (1.65, .42), (1.6, .45), (1.08, .36), (.88, .2), (.01, .2)], M['white'], c, (0, 0, 0))
s = p.modifiers.new('s', 'SUBSURF'); s.levels = s.render_levels = 1
for k in range(9):
    ph = k/9*6.283; pts = []
    for t in range(22):
        r = .78-t*.032+.03*math.sin(t*1.3+k); a = ph+t*.75
        pts.append((r*math.cos(a), r*math.sin(a), .26+(.8-r)*.62+.03*math.sin(t*2+k)))
    tube('spaghetti', pts, .052, M['spaghetti'], c)
ball('sauce', .5, M['tomato_sauce'], c, (0, 0, .7), (1, 1, .16), wob=.1)
for i in range(5): ball('sauce_drop', .12, M['tomato_sauce'], c, (random.uniform(-.45, .45), random.uniform(-.45, .45), .62), (1, 1, .4))
leaf(c, M['basil'], (.12, -.05, .85), .2, .5); leaf(c, M['basil'], (-.05, .1, .86), .17, 2.2)
bits(c, 8, M['parm'], 0, 0, .35, .82, .04)

# ---------- 自訂：蓋著的碗，冒一縷煙 ----------
c = D['custom'] = coll('custom')
bowl(c, M['tea'], .85, .8, M['cream'])
ring('band', 1.08, .045, M['cream'], c, (0, 0, .62))
lathe('lid', [(1.3, 1.04), (1.34, 1.08), (1.28, 1.13), (1.0, 1.22), (.6, 1.29), (.01, 1.31)], mat('lid_dark', '#7A4E33', .4), c, (0, 0, 0))
lathe('knob', [(.01, 1.28), (.17, 1.28), (.22, 1.36), (.2, 1.43), (.01, 1.45)], M['cream'], c, (0, 0, 0))
for x, z, r in ((1.05, 1.3, .14), (1.12, 1.58, .11), (1.0, 1.82, .08)): ball('steam', r, steam_m, c, (x, -.2, z), wob=.04)

exec(_light)
TARGET = dict(shaobing=.4, western=.6, fantuan=.5, zhou=.9, brunch=.3, danbing=.35, bento=.4, mianguan=.65, niurou=.85, don=.9, bibim=.6,
              pho=.75, sanbei=.4, yakiniku=.75, pasta=.45, custom=1.0)
want = [a for a in sys.argv[sys.argv.index('--')+1:] if a in D] if '--' in sys.argv else []
def snap(name, z):
    for n, cc in D.items(): cc.hide_render = n != name
    for cc in (MACH, FOOD): cc.hide_render = True
    p = math.radians(50 if name in os.environ.get('HIGH', '').split(',') else 25)
    cam.location = Vector((0, 0, z))+11.5*Vector((0, -math.cos(p), math.sin(p)))
    cam.rotation_euler = (Vector((0, 0, z))-cam.location).to_track_quat('-Z', 'Y').to_euler()
    k = 1 if FINAL else .5; S.render.resolution_x = S.render.resolution_y = int(1200*k)
    for layer, hidden in (('object', True), ('shadow', False)) if FINAL else (('object', True),):
        floor.hide_render = hidden; S.cycles.samples = (1200 if hidden else 300) if FINAL else 48
        S.render.filepath = os.path.join(os.environ['DRAFT'], f'{name}_{layer}.png'); bpy.ops.render.render(write_still=True)
for n in (want or list(D)): snap(n, TARGET[n])
if FINAL and not want:
    for cc in D.values(): cc.hide_render = False
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'foods_more.blend'), compress=True)
